# CetAssistTool 构建与运行指南

> 作者：CetXiyuan
> 文档生成日期：2025-05-11 / 更新：2026-06-29

---

## 1. 软件简介

CetAssistTool 是一款轻量级的 Windows 剪贴板历史记录工具。它能自动记录您在电脑上复制的所有文本内容，方便您回顾和查找之前复制过的信息。

**主要功能：**
- 自动监听并记录剪贴板文本
- 带时间戳的历史记录显示
- 系统托盘常驻，不影响正常工作
- 开机自动启动
- 单实例运行，防止重复打开

---

## 2. 环境要求

### 2.1 操作系统

| 系统 | 支持情况 |
|------|----------|
| Windows 10 / 11（64-bit） | 完全支持 |
| Windows 7 / 8 | 理论支持，未测试 |
| Linux / macOS | 不支持（代码使用了 Windows 注册表 API、app.rc 等 Windows 特有功能） |

### 2.2 硬件要求

| 项目 | 要求 |
|------|------|
| 架构 | 32位 / 64位均可 |
| 磁盘空间 | 约 50MB |

### 2.3 编译工具链

| 组件 | 要求版本 | 说明 |
|------|----------|------|
| **Qt** | 5.15.2 | 必须为 MinGW 32-bit 版本 |
| **编译器** | MinGW 8.1.0（随 Qt 5.15.2 分发） | 32-bit gcc/g++ |
| **Qt Creator** | 4.x / 5.x / 6.x+（可选） | 推荐使用 Qt 5.15.2 自带的版本 |
| **CMake** | >= 3.16（仅 CMake 构建需要） | 可选，QMake 是主要构建方式 |
| **Inno Setup** | 5.x / 6.x（仅打包需要） | 可选，仅制作安装包时需要 |

### 2.4 Qt 模块

| 模块 | 是否必须 | 用途 |
|------|----------|------|
| Qt5::Widgets | 必须 | GUI 框架（窗口、控件、托盘图标） |
| Qt5::Core | 必须 | 核心功能（共享内存、设置、日期时间） |
| Qt5::Gui | 必须 | 剪贴板、字体、图标 |

---

## 3. 安装指南

### 3.1 安装步骤

1. 双击运行安装程序 `CetAssistTool-Setup-Release-V1.1.2.exe`
2. 选择安装语言（简体中文 / English）
3. 安装程序将自动安装到 `D:\Program Files (x86)\CetXiyuan\CetAssistTool`
4. 安装完成后可选择是否创建桌面快捷方式
5. 点击"完成"结束安装

### 3.2 卸载方法

- 通过"控制面板 → 程序和功能"卸载
- 或运行安装目录下的卸载程序

---

## 4. 获取源代码

```shell
# 方式一：从 Git 仓库克隆
git clone <仓库地址> CetAssistTool
cd CetAssistTool

# 方式二：直接使用已有源码目录
# 项目根目录应包含以下结构：
#   CetAssistTool/
#     main.cpp
#     mainwindow.h
#     mainwindow.cpp
#     mainwindow.ui
#     version.h
#     CetAssistTool.pro
#     CMakeLists.txt
#     images.qrc
#     app.rc
#     images/
#       favorite.ico
#       favorite.png
```

---

## 5. 依赖安装

### 5.1 Windows 环境

**Qt 5.15.2 安装**：

1. 从 Qt 官方下载 Qt 5.15.2 for Windows（选择 MinGW 32-bit 组件）：
   - 在线安装器：https://www.qt.io/download-qt-installer
   - 安装时勾选：Qt 5.15.2 → MinGW 8.1.0 32-bit

2. 验证安装：

```shell
# 检查 qmake 版本
C:\Qt\5.15.2\mingw81_32\bin\qmake.exe --version

# 检查 gcc 版本
C:\Qt\Tools\mingw810_32\bin\gcc.exe --version
```

> 注意：Qt 库目录为 `mingw81_32`，工具链目录为 `mingw810_32`（多一个 0），两者不同但配套使用。

**Inno Setup 安装**（仅打包需要）：

1. 下载：https://jrsoftware.org/isdl.php
2. 安装后验证：开始菜单搜索 "Inno Setup Compiler"

### 5.2 无需额外三方库

本项目无第三方依赖，仅需 Qt 框架。安装 Qt 后即可编译。

---

## 6. 构建步骤

### 6.1 构建方式概览

| 方式 | 项目文件 | 要求 |
|------|----------|------|
| QMake | CetAssistTool.pro | Qt 5.15.2, C++11 |
| CMake | CMakeLists.txt | CMake >= 3.16, C++17 |

### 6.2 方式一：Qt Creator（推荐）

1. **打开项目**：
   - 启动 Qt Creator
   - 菜单 File → Open File or Project...
   - 选择 `CetAssistTool/CetAssistTool.pro`
   - 选择编译套件：Desktop Qt 5.15.2 MinGW 32-bit

2. **构建**：
   - 左下角选择构建配置：Release（发布）或 Debug（调试）
   - 菜单 Build → Build Project "CetAssistTool"
   - 或按快捷键 `Ctrl+B`

3. **输出位置**：
   - Release：`build-CetAssistTool-Desktop_Qt_5_15_2_MinGW_32_bit-Release/release/CetAssistTool.exe`
   - Debug：`build-CetAssistTool-Desktop_Qt_5_15_2_MinGW_32_bit-Debug/debug/CetAssistTool.exe`

### 6.3 方式二：命令行 QMake

```shell
# 进入项目目录
cd F:\sharefolder\cetqtlearn\CetAssistTool\CetAssistTool

# 设置环境变量（根据实际安装路径调整）
set QTDIR=C:\Qt\5.15.2\mingw81_32
set MINGWDIR=C:\Qt\Tools\mingw810_32
set PATH=%QTDIR%\bin;%MINGWDIR%\bin;%PATH%

# 创建构建目录
mkdir build-qmake-release
cd build-qmake-release

# QMake 生成 Makefile
qmake.exe ..\CetAssistTool.pro -spec win32-g++ "CONFIG+=release"

# 编译（-j8 使用 8 线程并行编译）
mingw32-make.exe -j8
```

### 6.4 方式三：命令行 CMake

```shell
# 进入项目目录
cd F:\sharefolder\cetqtlearn\CetAssistTool\CetAssistTool

# 设置环境变量
set QTDIR=C:\Qt\5.15.2\mingw81_32
set MINGWDIR=C:\Qt\Tools\mingw810_32
set PATH=%QTDIR%\bin;%MINGWDIR%\bin;%PATH%

# 创建构建目录
mkdir build-cmake-release
cd build-cmake-release

# CMake 配置
cmake .. -G "MinGW Makefiles" ^
  -DCMAKE_BUILD_TYPE=Release ^
  -DCMAKE_PREFIX_PATH=%QTDIR%

# 编译
mingw32-make.exe -j8
```

---

## 7. 运行方式

### 7.1 启动软件

安装后，软件会：
- 自动添加到开机自启动项
- 每次开机后自动运行并最小化到系统托盘

**手动启动：**
- 双击桌面快捷方式（若已创建）
- 或从开始菜单启动

### 7.2 直接运行

```shell
# Release 模式
.\release\CetAssistTool.exe

# Debug 模式（可在 Qt Creator 中 F5 启动调试）
.\debug\CetAssistTool.exe
```

### 7.3 windeployqt 部署（分发用）

发布给其他机器前，需要用 `windeployqt` 自动收集 Qt 运行依赖：

```shell
# 1. 创建发布目录
mkdir CetAssistTool-Release

# 2. 复制 exe
copy build-qmake-release\release\CetAssistTool.exe CetAssistTool-Release\

# 3. 部署依赖
cd CetAssistTool-Release
%QTDIR%\bin\windeployqt.exe CetAssistTool.exe

# 4. 此时目录中包含了所有必要的 DLL 和资源，可直接分发
```

部署后的目录结构：

```
CetAssistTool-Release/
├── CetAssistTool.exe
├── D3Dcompiler_47.dll
├── libEGL.dll
├── libGLESv2.dll
├── libgcc_s_dw2-1.dll
├── libstdc++-6.dll
├── libwinpthread-1.dll
├── opengl32sw.dll
├── Qt5Core.dll
├── Qt5Gui.dll
├── Qt5Network.dll
├── Qt5Svg.dll
├── Qt5Widgets.dll
├── libcrypto-1_1.dll
├── libssl-1_1.dll
├── imageformats/
│   ├── qgif.dll
│   ├── qico.dll
│   ├── qjpeg.dll
│   └── ...
├── iconengines/
│   └── qsvgicon.dll
├── platforms/
│   └── qwindows.dll
└── styles/
    └── qwindowsvistastyle.dll
```

### 7.4 制作安装包（Inno Setup）

```
1. Qt Creator 构建 Release 版本
2. windeployqt 部署 Qt 依赖到 CetAssistTool-Release/
3. 更新 version.h 版本号
4. 更新 CetAssistTool.iss 中的 MyAppVersion
5. Inno Setup 编译生成安装包
   输出: CetAssistTool-Setup-Release-V1.1.2.exe
```

具体步骤：

1. 确保已完成 `windeployqt` 部署
2. 更新 `CetAssistTool/version.h` 中的版本号
3. 同步更新 `CetAssistTool-Setup/CetAssistTool.iss` 中的：
   - `#define MyAppVersion` — 版本字符串
   - `#define MyVersionTip` — 版本类型（`Release` 或 `Patch`）
4. 检查 `.iss` 中的源路径是否正确指向当前机器上的 Release 目录
5. 用 Inno Setup Compiler 打开 `.iss` 文件，点击 Compile
6. 输出文件在 `CetAssistTool-Setup/Output/` 目录

---

## 8. 使用指南

### 8.1 界面说明

软件启动后会最小化到系统托盘（任务栏右下角），主界面如下：

```
┌─────────────────────────────────────────────────┐
│  CetAssistTool V1.1.2 (CXYQK5152.CAST110.F622) │
├─────────────────────────────────────────────────┤
│                                                 │
│  [2025-05-11T10:30:15]                          │
│  复制的文本内容...                              │
│                                                 │
│  [2025-05-11T10:25:08]                          │
│  之前复制的文本内容...                          │
│                                                 │
│  ...                                            │
│                                                 │
├─────────────────────────────────────────────────┤
│                                  [  清除  ]     │
└─────────────────────────────────────────────────┘
```

| 区域 | 说明 |
|------|------|
| 标题栏 | 显示软件版本和发布日期编码 |
| 文本区域 | 显示剪贴板历史记录，按时间倒序排列 |
| 清除按钮 | 点击清空所有历史记录 |

### 8.2 系统托盘操作

| 操作 | 方法 |
|------|------|
| 还原窗口 | 左键单击托盘图标 |
| 退出程序 | 右键单击托盘图标 → 选择"退出" |

### 8.3 使用流程

```
1. 正常使用电脑，复制文本（Ctrl+C）
     │
     ▼
2. CetAssistTool 自动记录复制内容
     │
     ▼
3. 点击托盘图标打开窗口查看历史
     │
     ▼
4. 在历史记录中找到需要的内容
     │
     ▼
5. 如需清空历史，点击"清除"按钮
```

---

## 9. 功能详解

### 9.1 自动记录

软件会自动监听以下复制操作：
- 在浏览器中复制网页文本
- 在文档中复制内容
- 在聊天软件中复制消息
- 其他任何 Ctrl+C 复制操作

**过滤规则：**
- 软件自身的复制操作不会记录（避免重复）
- 超过 1MB 的超大文本不会记录（保护内存）
- 仅记录文本类型，图片和文件路径不记录

### 9.2 时间戳格式

每条记录附带时间戳，格式为：

```
[2025-05-11T14:30:25]
```

便于追溯复制时间。

### 9.3 开机自启动

软件安装后自动配置开机自启动，无需手动设置。

**注册表位置：**

```
HKEY_CURRENT_USER\Software\Microsoft\Windows\CurrentVersion\Run
```

---

## 10. 常见问题

### 10.1 编译错误

| 问题 | 原因 | 解决方案 |
|------|------|----------|
| `QClipboard` / `QApplication` 未定义 | .pro 中缺少 Qt 模块声明 | 确认 `.pro` 文件包含 `QT += widgets`，并重新运行 qmake |
| `cannot find -lQt5Widgets` | 链接器找不到 Qt 库 | 检查 `%QTDIR%\lib` 是否在 LIB 路径中 |
| `undefined reference to __imp_...` | 32/64 位不匹配 | 确保编译器和 Qt 库都是 MinGW 32-bit |
| `collect2.exe: error: ld returned 1` | MinGW 版本与 Qt 不匹配 | 使用 Qt 5.15.2 配套的 MinGW 8.1.0（路径 `C:\Qt\Tools\mingw810_32`） |

### 10.2 运行错误

| 问题 | 原因 | 解决方案 |
|------|------|----------|
| "应用程序无法正常启动(0xc000007b)" | 32/64 位 DLL 混用 | 确保系统 PATH 中没有其他版本的 Qt DLL；使用 `windeployqt` 部署 |
| 程序启动后立即退出 | 单实例检测触发（已有实例在运行） | 检查系统托盘是否有已有实例；或在任务管理器结束 CetAssistTool.exe |
| 剪贴板记录不工作 | 某些应用使用特殊剪贴板格式 | `modeChanged` 仅处理纯文本和 Clipboard 模式 |
| 窗口不显示 | 程序初始状态为最小化 | 单击系统托盘图标还原窗口 |

### 10.3 打包问题

| 问题 | 原因 | 解决方案 |
|------|------|----------|
| Inno Setup 编译报 "Source file not found" | `.iss` 中使用了绝对路径 | 更新 `.iss` 中 `[Files]` 段的 `Source` 路径为本机实际路径 |
| 安装后程序无法运行 | 缺少 Qt 运行时 DLL | 确保 `windeployqt` 完成后再打包 |
| 安装后图标不显示 | 图标文件未包含在安装包 | 检查 `.iss` 中的 `SetupIconFile` 路径 |

### 10.4 用户常见问题

**Q1: 为什么复制的内容没有出现在历史记录中？**

可能原因：
- 复制的是图片或文件，不是文本（软件仅记录文本）
- 复制的文本超过 1MB
- 复制操作来自软件自身（如点击"清除"后的某些操作）

**Q2: 软件启动时提示"程序已有实例运行"？**

说明 CetAssistTool 已经在后台运行。请查看系统托盘是否有图标，点击托盘图标还原窗口。

**Q3: 如何关闭软件但不卸载？**

右键点击系统托盘图标 → 选择"退出"。

**Q4: 如何暂时禁用开机自启动？**

1. 按 `Win+R` 打开运行对话框
2. 输入 `regedit` 打开注册表
3. 导航到 `HKEY_CURRENT_USER\Software\Microsoft\Windows\CurrentVersion\Run`
4. 删除 `CetAssistTool` 项

### 10.5 功能限制

| 限制 | 说明 |
|------|------|
| 仅记录文本 | 不支持图片、文件、HTML 格式剪贴板内容 |
| 大小上限 1MB | 超过 1MB 的文本内容被自动跳过 |
| 无持久化 | 退出程序后所有记录丢失（关闭窗口仅隐藏到托盘，不会丢失；通过托盘菜单退出才会清空历史） |
| 仅 Windows | 使用了 Windows 注册表 API 和 .rc 资源文件 |

---

## 11. 技术支持

| 项目 | 信息 |
|------|------|
| 作者 | CetXiyuan |
| 博客 | https://blog.csdn.net/xiyuan255 |
| 官网 | https://www.cetxiyuan.com/ |

---

*文档由 Claude Code 自动生成*
