# 津医保直接读取工具 v1.2.1 · Jin Yi Bao Direct Reader

[中文](#中文) · [English](#english)

## 下载 / Download

**Windows x64 · 自带 Python 运行库 / Python runtime included**

[下载 v1.2.1 EXE / Download the v1.2.1 EXE](https://github.com/tushenCQC/jinyibao-direct-reader/releases/download/v1.2.1/jinyibao-direct-reader-v1.2.1-windows-x64.exe) · [发布说明 / Release notes](https://github.com/tushenCQC/jinyibao-direct-reader/releases/tag/v1.2.1)

在 Windows 上双击 EXE。读取药品结果需要本机 MuMu 模拟器和津医保 App。 Double-click the EXE on Windows. Reading drug results requires a local MuMu emulator with Jin Yi Bao installed.

## 运行截图 / Screenshots

![读取结果、重复卡片和未解析提示 / Parsed results, retained duplicates, and a parsing warning](https://github.com/tushenCQC/jinyibao-direct-reader/releases/download/v1.2.1/jinyibao-03-results.png)

| 待读取 / Ready to read | 正在读取 / Reading results |
| --- | --- |
| ![等待选择本机 ADB / Ready to select a local ADB executable](https://github.com/tushenCQC/jinyibao-direct-reader/releases/download/v1.2.1/jinyibao-01-ready.png) | ![正在从 MuMu 读取当前页面 / Reading the current page from MuMu](https://github.com/tushenCQC/jinyibao-direct-reader/releases/download/v1.2.1/jinyibao-02-reading.png) |

截图使用演示数据。 Screenshots use demonstration data.

## 中文

这是一个 Windows 小工具，从 MuMu 模拟器中津医保已经加载的药品查询结果读取药品和公司名称，并导出 UTF-8 CSV。每张解析成功的卡片对应一行，重复项保留。

### 安装和使用

1. 准备好 Windows 和已安装津医保的 MuMu 模拟器。下载上方 EXE 后双击运行。
2. 在 MuMu 的开发者选项里开启 ADB 的「本地连接」。在津医保 App 内登录并通过「医保三目查询」打开药品结果列表，等结果加载。
3. 在工具中点击「选择 adb.exe」，选中 MuMu 安装目录 `nx_main` 下的 `adb.exe`。同一个文件夹需含 `MuMuManager.exe`。填入 MuMu 设备编号，例如 `0`。
4. 点击「一键读取当前结果」，检查预览，再点击「导出 CSV」。CSV 两列为「药品」和「公司」。

工具读取模拟器当前已加载的页面结构，请在模拟器中加载更多结果后再读取。未能解析的卡片在预览中标红，CSV 只包含成功读取的行。每次成功读取会替换预览。

### 设置与数据

工具在本机记住有效的 ADB 路径和设备编号。每次读取都在模拟器中使用独立的临时页面文件，读取结束后尝试清理该文件。导出时先写完临时 CSV，再替换目标文件。如果表格正被其他程序占用，请关闭表格后重新导出。

从源码运行时，安装带 Tkinter 的 Python 3.10 或更高版本，在仓库目录执行 `py app.py`。

源码采用 [MIT 许可证](LICENSE)。

## English

This Windows utility reads drug names and company names from the Jin Yi Bao drug results loaded in the MuMu Android emulator. It exports a UTF-8 CSV with one row per parsed card and keeps duplicate rows.

### Install and use

1. On Windows, install Jin Yi Bao in the MuMu emulator. Download and double-click the EXE above.
2. In MuMu's developer settings, enable ADB for local connections. Sign in within the Jin Yi Bao app, open the drug results under **医保三目查询**, and wait for the results to load.
3. Click **选择 adb.exe** (Select adb.exe) and select `adb.exe` in MuMu's `nx_main` folder. That folder must also contain `MuMuManager.exe`. Enter the MuMu instance number, such as `0`.
4. Click **一键读取当前结果** (Read current results), check the preview, and select **导出 CSV** (Export CSV). The two CSV columns are drug and company.

The reader processes the page content already loaded in the emulator. Load any additional results in the app before reading again. Cards that fail to parse appear in red in the preview. The CSV includes successfully parsed cards, and each successful read replaces the preview.

### Settings and data

The reader remembers the valid ADB path and instance number on your PC. Each read uses a unique temporary file in the emulator and attempts to remove it afterward. The reader writes the entire CSV to a temporary file before replacing the destination. If another program has the CSV open, close it and retry the export.

To run from source, install Python 3.10 or later with Tkinter and run `py app.py` from the repository folder.

The source code is available under the [MIT License](LICENSE).

## 源码导读 / Source guide

- `read_device` 读取本机 MuMu 的页面结构。 `read_device` reads the UI structure from the local MuMu emulator.
- `parse_cards` 解析药品卡片，`export_csv` 导出药品和公司两列。 `parse_cards` parses the drug cards, and `export_csv` writes the drug and company columns. [app.py](app.py)

工具可直接读取纯文本索引，查找说明、安装包和源码入口。 Tools can read the plain-text index for documentation, downloads, and source files. [llms.txt](https://raw.githubusercontent.com/tushenCQC/jinyibao-direct-reader/main/llms.txt)
