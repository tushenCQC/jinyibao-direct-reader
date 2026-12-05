# 津医保直接读取工具 v1.1 · Jin Yi Bao Direct Reader

[中文](#中文) · [English](#english)

## 下载 / Download

**Windows x64 · 自带 Python 运行库 / Python runtime included**

[下载 v1.1 EXE / Download the v1.1 EXE](https://github.com/tushenCQC/jinyibao-direct-reader/releases/download/v1.1/jinyibao-direct-reader-v1.1-windows-x64.exe) · [发布说明 / Release notes](https://github.com/tushenCQC/jinyibao-direct-reader/releases/tag/v1.1)

在 Windows 上双击 EXE。读取药品结果需要本机 MuMu 模拟器和津医保 App。 Double-click the EXE on Windows. Reading drug results requires a local MuMu emulator with Jin Yi Bao installed.

## 运行截图 / Screenshots

![读取结果、重复卡片和未解析提示 / Parsed results, retained duplicates, and a parsing warning](https://github.com/tushenCQC/jinyibao-direct-reader/releases/download/v1.1/jinyibao-03-results.png)

| 待读取 / Ready to read | 正在读取 / Reading results |
| --- | --- |
| ![等待选择本机 ADB / Ready to select a local ADB executable](https://github.com/tushenCQC/jinyibao-direct-reader/releases/download/v1.1/jinyibao-01-ready.png) | ![正在从 MuMu 读取当前页面 / Reading the current page from MuMu](https://github.com/tushenCQC/jinyibao-direct-reader/releases/download/v1.1/jinyibao-02-reading.png) |

截图使用演示数据。 Screenshots use demonstration data.

## 中文

这是一个 Windows 小工具，从 MuMu 模拟器中津医保已经加载的药品查询结果读取药品和公司名称，并导出 UTF-8 CSV。每张解析成功的卡片对应一行，重复项保留。

程序原文件名是 `津医保直接读取工具_v1.1`。该源码含 2026 年 10 月 14 日的更新，窗口标题显示 v1.2。

### 安装和使用

1. 准备 Windows、含 Tkinter 的 Python 3.10 或更高版本，以及已安装津医保的 MuMu 模拟器。程序使用 Python 标准库。
2. 在 MuMu 的开发者选项里开启 ADB 的「本地连接」。在津医保 App 内登录并通过「医保三目查询」打开药品结果列表，等结果加载。
3. 在本仓库目录运行 `py app.py`。在工具中点击「选择 adb.exe」，选中 MuMu 安装目录 `nx_main` 下的 `adb.exe`。同一个文件夹需含 `MuMuManager.exe`。填入 MuMu 设备编号，例如 `0`。
4. 点击「一键读取当前结果」，检查预览，再点击「导出 CSV」。CSV 两列为「药品」和「公司」。

工具读取模拟器当前已加载的页面结构，请在模拟器中加载更多结果后再读取。未能解析的卡片在预览中标红，CSV 只包含成功读取的行。每次成功读取会替换预览。

登录在津医保 App 内完成。工具通过本机 ADB 连接读取页面。读取过程会在模拟器的 Download 目录生成页面结构文件。

源码采用 [MIT 许可证](LICENSE)。

## English

This Windows utility reads drug names and company names from the Jin Yi Bao drug results loaded in the MuMu Android emulator. It exports a UTF-8 CSV with one row per parsed card and keeps duplicate rows.

The app was distributed as `津医保直接读取工具_v1.1`. This source includes the October 14, 2026 update, which displays v1.2 in the window title.

### Install and use

1. You need Windows, Python 3.10 or later with Tkinter, and the Jin Yi Bao app installed in MuMu. The reader uses the Python standard library.
2. In MuMu's developer settings, enable ADB for local connections. Sign in within the Jin Yi Bao app, open the drug results under **医保三目查询**, and wait for the results to load.
3. Run `py app.py` from this repository. Click **选择 adb.exe** (Select adb.exe) and select `adb.exe` in MuMu's `nx_main` folder. That folder must also contain `MuMuManager.exe`. Enter the MuMu instance number, such as `0`.
4. Click **一键读取当前结果** (Read current results), check the preview, and select **导出 CSV** (Export CSV). The two CSV columns are drug and company.

The reader processes the page content already loaded in the emulator. Load any additional results in the app before reading again. Cards that fail to parse appear in red in the preview. The CSV includes successfully parsed cards, and each successful read replaces the preview.

Sign-in happens inside the Jin Yi Bao app. The reader uses the local ADB connection and writes the UI structure to a file in the emulator's Download folder during a read.

The source code is available under the [MIT License](LICENSE).

## 源码导读 / Source guide

- `read_device` 读取本机 MuMu 的页面结构。 `read_device` reads the UI structure from the local MuMu emulator.
- `parse_cards` 解析药品卡片，`export_csv` 导出药品和公司两列。 `parse_cards` parses the drug cards, and `export_csv` writes the drug and company columns. [app.py](app.py)

工具可直接读取纯文本索引，查找说明、安装包和源码入口。 Tools can read the plain-text index for documentation, downloads, and source files. [llms.txt](https://raw.githubusercontent.com/tushenCQC/jinyibao-direct-reader/main/llms.txt)
