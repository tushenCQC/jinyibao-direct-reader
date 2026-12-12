import csv
import json
import os
import queue
import subprocess
import threading
import tkinter as tk
from contextlib import contextmanager, suppress
from pathlib import Path
from tempfile import NamedTemporaryFile
from tkinter import filedialog, messagebox, ttk
from uuid import uuid4
import xml.etree.ElementTree as ET


def parse_cards(xml):
    root = ET.fromstring(xml)
    cards = []
    entries = []
    parents = {child: parent for parent in root.iter() for child in parent}
    anchors = [n for n in root.iter('node')
               if (n.get('text') or n.get('content-desc') or '').strip().startswith('剂型')]
    if not anchors:
        raise ValueError('没有读取到药品卡片。请在 MuMu 的津医保中打开药品查询结果页，等待加载完成后重试。')
    parsed = {}
    for node in root.iter('node'):
        if node.get('clickable') != 'true':
            continue
        values = [(n.get('text') or n.get('content-desc') or '').strip()
                  for n in node.iter('node')]
        values = [v for v in values if v]
        if (len(values) == 7 and values[3].startswith('剂型')
                and values[4].startswith('包装') and values[5].startswith('规格')):
            dose = next(n for n in node.iter('node')
                        if (n.get('text') or n.get('content-desc') or '').strip().startswith('剂型'))
            parsed[dose] = (values[1], values[6])
    for index, anchor in enumerate(anchors, 1):
        if anchor in parsed:
            card = parsed[anchor]
            cards.append(card)
            entries.append({'index': index, 'card': card})
        else:
            # Show the nearest card's available text without guessing its fields.
            node = anchor
            while node in parents and node.get('clickable') != 'true':
                node = parents[node]
            nested_anchors = sum(n in anchors for n in node.iter('node'))
            if nested_anchors != 1:
                node = anchor
            values = [(n.get('text') or n.get('content-desc') or '').strip()
                      for n in node.iter('node')]
            snippet = ' / '.join(v for v in values if v and v != 'AHsI4R0r+zAhAAAAAElFTkSuQmCC')[:500]
            entries.append({'index': index, 'warning': snippet or '无可用文字'})
    return {'cards': cards, 'entries': entries, 'expected': len(anchors)}


@contextmanager
def atomic_text(path, encoding):
    path = Path(path)
    temp = NamedTemporaryFile(mode='w', dir=path.parent, suffix='.tmp',
                              encoding=encoding, newline='', delete=False)
    try:
        with temp:
            yield temp
        os.replace(temp.name, path)
    except BaseException:
        with suppress(OSError):
            os.unlink(temp.name)
        raise


def export_csv(path, cards):
    with atomic_text(path, 'utf-8-sig') as f:
        writer = csv.writer(f)
        writer.writerow(['药品', '公司'])
        writer.writerows(cards)


def settings_path():
    base = Path(os.environ.get('LOCALAPPDATA', ''))
    if base.is_absolute():
        return base / 'JinYiBaoDirectReader' / 'settings.json'
    return None


def device_index(index):
    value = str(index)
    if not value.isascii() or not value.isdecimal():
        raise ValueError('设备编号必须是非负整数。')
    return str(int(value))


def valid_settings(adb, index):
    if not isinstance(adb, str) or not isinstance(index, str):
        return False
    device_index(index)
    path = Path(adb)
    return (path.is_absolute() and not path.drive.startswith('\\\\')
            and path.name.lower() == 'adb.exe' and path.is_file()
            and path.with_name('MuMuManager.exe').is_file())


def load_settings():
    path = settings_path()
    if path:
        with suppress(OSError, ValueError, RecursionError):
            data = json.loads(path.read_text(encoding='utf-8'))
            if isinstance(data, dict) and valid_settings(data.get('adb'), data.get('index')):
                return data['adb'], data['index']
    return '', '0'


def save_settings(adb, index):
    path = settings_path()
    if path:
        with suppress(OSError, ValueError):
            if valid_settings(adb, index):
                path.parent.mkdir(parents=True, exist_ok=True)
                with atomic_text(path, 'utf-8') as f:
                    json.dump({'adb': adb, 'index': index}, f, ensure_ascii=False)
                return True
    return False


def command(args):
    result = subprocess.run(args, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                            timeout=45, creationflags=0x08000000)
    return result.returncode, result.stdout.decode('utf-8', 'replace'), result.stderr.decode('utf-8', 'replace')


def read_device(adb, index):
    adb = Path(adb)
    if adb.name.lower() != 'adb.exe' or not adb.is_file():
        raise ValueError('找不到 adb.exe，请点击“选择 adb.exe”，选择 MuMu 安装目录 nx_main 内的 adb.exe。')
    manager = adb.with_name('MuMuManager.exe')
    if not manager.is_file():
        raise ValueError('同目录未找到 MuMuManager.exe，请选择 MuMu 的 nx_main 目录中的 adb.exe。')
    code, out, err = command([str(manager), 'info', '-v', device_index(index)])
    info = json.loads(out)
    if info.get('error_code') or not info.get('is_android_started'):
        raise ValueError('指定的 MuMu 设备尚未启动，请确认设备编号并启动设备。')
    port = int(info['adb_port'])
    serial = f'127.0.0.1:{port}'
    command([str(adb), 'connect', serial])
    code, out, err = command([str(adb), '-s', serial, 'get-state'])
    if code or out.strip() != 'device':
        raise ValueError('ADB 未连接成功，请确认 MuMu 设置中 ADB 调试为“开启本地连接”。\n' + err)
    remote = f'/sdcard/Download/jyb-reader-{uuid4().hex}.xml'
    shell = [str(adb), '-s', serial, 'shell']
    try:
        # MuMu can return 1 on a successful dump. Only read this attempt's file.
        command([*shell, 'uiautomator', 'dump', remote])
        code, xml, err = command([*shell, 'cat', remote])
        if code or '<hierarchy' not in xml:
            raise ValueError('页面结构读取失败，请保持结果页打开后重试。\n' + err)
        return parse_cards(xml)
    finally:
        with suppress(OSError, subprocess.SubprocessError):
            command([*shell, 'rm', '-f', remote])


class App:
    def __init__(self, root):
        self.root, self.cards, self.events = root, [], queue.Queue()
        root.title('津医保直接读取工具 v1.2.1 · 每张卡片保留一行')
        root.geometry('850x620')
        root.minsize(700, 450)
        frame = ttk.Frame(root, padding=16)
        frame.pack(fill='both', expand=True)
        ttk.Label(frame, text='津医保药品结果读取', font=('Microsoft YaHei UI', 19, 'bold')).pack(anchor='w')
        ttk.Label(frame, text='先在 MuMu 中查询药品并打开结果列表，再点击读取。相同药品、相同企业也全部保留。').pack(anchor='w', pady=8)
        settings = ttk.Frame(frame)
        settings.pack(fill='x')
        self.saved = load_settings()
        self.adb = tk.StringVar(value=self.saved[0])
        ttk.Entry(settings, textvariable=self.adb).pack(side='left', fill='x', expand=True)
        ttk.Button(settings, text='选择 adb.exe', command=self.choose).pack(side='left', padx=5)
        ttk.Label(settings, text='设备编号').pack(side='left')
        self.index = tk.StringVar(value=self.saved[1])
        ttk.Entry(settings, textvariable=self.index, width=4).pack(side='left', padx=5)
        self.start = tk.Button(frame, text='一键读取当前结果', font=('Microsoft YaHei UI', 17, 'bold'),
                               bg='#1671df', fg='white', pady=12, command=self.read)
        self.start.pack(fill='x', pady=14)
        self.status = tk.StringVar(value='等待读取 · 0 张卡片')
        self.status_label = ttk.Label(frame, textvariable=self.status)
        self.status_label.pack(anchor='w')
        controls = ttk.Frame(frame)
        controls.pack(fill='x', pady=8)
        self.save = ttk.Button(controls, text='导出 CSV', command=self.export, state='disabled')
        self.save.pack(side='left')
        self.clear_button = ttk.Button(controls, text='清除数据', command=self.clear)
        self.clear_button.pack(side='left', padx=8)
        ttk.Label(frame, text='每次读取替换预览；保留重复项；读取当前已加载页面，不自动滚动。').pack(anchor='w', pady=4)
        preview_frame = ttk.Frame(frame)
        preview_frame.pack(fill='both', expand=True, pady=8)
        self.preview = tk.Text(preview_frame, height=5, bg='#121820', fg='#e8edf4', font=('Microsoft YaHei UI', 11), wrap='word', state='disabled')
        scrollbar = ttk.Scrollbar(preview_frame, orient='vertical', command=self.preview.yview)
        scrollbar.pack(side='right', fill='y')
        self.preview.config(yscrollcommand=scrollbar.set)
        self.preview.tag_configure('warning', foreground='#ff8585')
        self.preview.pack(side='left', fill='both', expand=True)
        root.protocol('WM_DELETE_WINDOW', self.close)
        root.after(100, self.poll)

    def remember_settings(self):
        current = self.adb.get(), self.index.get()
        if current != self.saved and save_settings(*current):
            self.saved = current

    def close(self):
        self.remember_settings()
        self.root.destroy()

    def choose(self):
        path = filedialog.askopenfilename(title='选择 MuMu nx_main 目录中的 adb.exe', filetypes=[('ADB', 'adb.exe')])
        if path:
            self.adb.set(path)
            self.remember_settings()

    def read(self):
        self.remember_settings()
        adb, index, events = self.adb.get(), self.index.get(), self.events
        self.start.config(state='disabled')
        self.save.config(state='disabled')
        self.clear_button.config(state='disabled')
        self.status.set('正在读取，请保持津医保结果页打开……')
        self.status_label.config(foreground='')
        def worker():
            try:
                events.put(('ok', read_device(adb, index)))
            except Exception as e:
                events.put(('error', str(e)))
        # Let an in-flight read finish its cleanup even if the window closes.
        threading.Thread(target=worker).start()

    def poll(self):
        try:
            kind, data = self.events.get_nowait()
            self.start.config(state='normal')
            self.clear_button.config(state='normal')
            if kind == 'ok':
                self.cards = data['cards']
                missing = data['expected'] - len(self.cards)
                self.preview.config(state='normal')
                self.preview.delete('1.0', 'end')
                if missing:
                    self.preview.insert('end', f'注意：{missing} 张未解析，已用红字标出；导出仅包含成功读取的 {len(self.cards)} 张。\n\n', 'warning')
                for entry in data['entries']:
                    if 'card' in entry:
                        d, c = entry['card']
                        self.preview.insert('end', f"{entry['index']}. {d} - {c}\n")
                    else:
                        self.preview.insert('end', f"{entry['index']}. 【未解析，请人工核对，不导出】{entry['warning']}\n", 'warning')
                self.preview.config(state='disabled')
                self.preview.yview_moveto(0)
                self.status.set(f"发现 {data['expected']} 张 · 已读取 {len(self.cards)} 张，可导出 · 未解析 {missing} 张" if self.cards else f"发现 {data['expected']} 张 · 已读取 0 张 · 未解析 {missing} 张，请核对红字")
                self.status_label.config(foreground='#b42318' if missing else '')
            else:
                self.status.set(f'读取失败 · 保留上次 {len(self.cards)} 张卡片')
                self.status_label.config(foreground='#b42318')
                messagebox.showerror('读取失败', data)
            self.save.config(state='normal' if self.cards else 'disabled')
        except queue.Empty:
            pass
        self.root.after(100, self.poll)

    def clear(self):
        self.cards = []
        self.preview.config(state='normal')
        self.preview.delete('1.0', 'end')
        self.preview.config(state='disabled')
        self.save.config(state='disabled')
        self.status.set('已清除 · 0 张卡片')
        self.status_label.config(foreground='')

    def export(self):
        path = filedialog.asksaveasfilename(defaultextension='.csv', initialfile='津医保药品卡片.csv', filetypes=[('CSV', '*.csv')])
        if path:
            try:
                export_csv(path, self.cards)
                messagebox.showinfo('导出成功', f'已导出 {len(self.cards)} 张卡片，每张一行，未去重。')
            except (OSError, csv.Error, UnicodeError) as e:
                messagebox.showerror('导出失败', str(e))


if __name__ == '__main__':
    root = tk.Tk()
    App(root)
    root.mainloop()
