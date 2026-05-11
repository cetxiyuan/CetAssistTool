# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

CetAssistTool 是一个 Windows 剪切板记录工具，基于 Qt 5.15.2 (MinGW 32-bit) 开发。程序启动后最小化到系统托盘，自动监听剪贴板变化并将文本内容按时间戳记录显示。

## Build System

项目同时支持两种构建方式：

**QMake (推荐，兼容旧版 Qt Creator)**
- 项目文件：`CetAssistTool/CetAssistTool.pro`
- 标准：C++11，Qt Widgets
- 在 Qt Creator 中打开 `.pro` 文件构建

**CMake**
- 项目文件：`CetAssistTool/CMakeLists.txt`
- 要求 CMake >= 3.16，C++17，Qt5::Widgets
- 构建目录约定：`CetAssistTool/build/build-CMake-CetAssistTool-Desktop_Qt_5_15_2_MinGW_32bit-Release/`

## Release & Packaging

打包安装程序使用 **Inno Setup**：
- 脚本：`CetAssistTool-Setup/CetAssistTool.iss`
- 输出目录：`CetAssistTool-Setup/Output/`
- 命名规则：`CetAssistTool-Setup-{MyVersionTip}-V{version}.exe`（`MyVersionTip` 默认为 `Release`）
- 打包前需先将编译产物（含 `windeployqt` 部署的 Qt 依赖）放入 `CetAssistTool-Release/` 目录
- `.iss` 中的源路径使用绝对路径硬编码，修改机器时需同步更新

## Version Management

版本号统一在 `CetAssistTool/version.h` 中定义：
- `VER_MAJOR` / `VER_MINOR` / `VER_MICRO` — 主/次/小版本号
- `IS_RELEASE_VERSION` — 控制正式版与补丁版的版本字符串格式
- `RELEASE_DATE` — 自定义编码格式，如 `CXYQK5152.CAST110.F622`：`CXYQK5152` = CetXiyuan QT Kernel 5.15.2，`CAST110` = CetAssistTool 序号，`F622` = 年份字母(A=20xx, F=25xx)+月份字母(A=10月,B=11月...)+日期偏移
- 发布新版本时需同步更新 `version.h` 和 `CetAssistTool-Setup/CetAssistTool.iss` 中的 `MyAppVersion`

## Architecture

单窗口应用，核心逻辑全部在 `MainWindow`：

- `main.cpp` — 应用入口，负责：单实例检测（`QSharedMemory`）、开机自启动写注册表（`HKCU\Software\Microsoft\Windows\CurrentVersion\Run`）、高 DPI 支持、样式设置
- `mainwindow.h/cpp` — 主窗口，监听 `QClipboard::changed` 信号；过滤条件：非 Clipboard 模式、`ownsClipboard()`（跳过自身复制）、超过 1MB 的文本；以带时间戳的 HTML 格式（`<pre>` 标签）插入到 `QTextEdit`（只读）头部
- `mainwindow.ui` — 界面布局：一个只读 `QTextEdit` + 底部"清除"按钮
- `version.h` — 所有版本、产品信息的单一来源
- `images.qrc` — 嵌入图标资源（`images/favorite.png`）

系统托盘图标点击（`Trigger`）时还原窗口；右键菜单仅有"退出"；`QApplication::setQuitOnLastWindowClosed(false)` 确保关闭窗口不退出程序。
