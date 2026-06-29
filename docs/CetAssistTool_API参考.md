# CetAssistTool API 参考

> 作者：CetXiyuan
> 文档生成日期：2025-05-11 / 更新：2026-06-29

---

## 1. 概述

CetAssistTool 采用单窗口架构，公开 API 集中在 `MainWindow` 类和 `version.h` 宏定义中。本项目不导出动态库 API，以下为项目内可被引用的所有公开符号。

---

## 2. 全局函数

### 2.1 setApplicationStartup()

```cpp
static void setApplicationStartup(bool isAutoStart);
```

**文件**：`main.cpp`（文件作用域静态函数，仅 main.cpp 内部可见）

**用途**：向 Windows 注册表写入或删除开机自启动项。

**参数**：

| 参数 | 类型 | 说明 |
|------|------|------|
| `isAutoStart` | `bool` | `true` 时写入 `HKCU\Software\Microsoft\Windows\CurrentVersion\Run` 注册表键，`false` 时删除 |

**返回值**：无

**注册表路径**：`HKEY_CURRENT_USER\Software\Microsoft\Windows\CurrentVersion\Run`

**注意**：该函数为 `static` 文件作用域函数，仅供 `main()` 调用，不对外暴露。每次启动时强制写入（用于更新安装路径变更的情况）。

---

## 3. 核心类

### 3.1 MainWindow

**文件**：`mainwindow.h` / `mainwindow.cpp`

**基类**：`QMainWindow`

**用途**：应用程序主窗口，负责剪贴板监听、文本记录、系统托盘管理和用户交互。是项目中唯一的窗口类。

#### 3.1.1 构造函数

```cpp
MainWindow(QWidget *parent = nullptr);
```

**参数**：

| 参数 | 类型 | 说明 |
|------|------|------|
| `parent` | `QWidget*` | 父窗口指针，默认为 `nullptr` |

**初始化流程**：

1. 通过 `Ui::MainWindow` 加载 `mainwindow.ui` 界面
2. 获取全局剪贴板对象：`QApplication::clipboard()`
3. 设置 `QTextEdit` 为只读，字体为 "Microsoft YaHei" 9pt
4. 窗口标题设置为 `"CetAssistTool V<版本号> <发布日期编码>"`
5. 设置 `QApplication::setQuitOnLastWindowClosed(false)`（关闭窗口不退出程序）
6. 连接 `QClipboard::changed` 信号到 `modeChanged` 槽
7. 创建系统托盘图标及右键菜单
8. 初始状态最小化：`showMinimized()`

#### 3.1.2 析构函数

```cpp
~MainWindow();
```

释放 `Ui::MainWindow` 指针。`m_clipboard` 为指向 Qt 全局单例的常指针，无需手动释放。

#### 3.1.3 槽函数

##### modeChanged()

```cpp
private slots:
void modeChanged(QClipboard::Mode mode);
```

**触发时机**：`QClipboard::changed` 信号发出时自动调用。

**参数**：

| 参数 | 类型 | 说明 |
|------|------|------|
| `mode` | `QClipboard::Mode` | 发生变化的剪贴板模式（Clipboard / Selection / FindBuffer） |

**处理逻辑**：

1. **自身复制过滤**：如果 `m_clipboard->ownsClipboard()` 返回 `true`，直接返回
2. **模式过滤**：只处理 `QClipboard::Clipboard` 模式（Ctrl+C/Ctrl+V 使用的标准剪贴板）
3. **内容获取**：调用 `m_clipboard->text(mode)` 获取文本
4. **大小过滤**：跳过空文本或长度 >= 1MB（1048576 字节）的文本
5. **格式化插入**：生成带时间戳的 HTML 内容插入 `QTextEdit` 头部

**插入的 HTML 格式**：

```html
<div>
  <b>[yyyy-MM-ddThh:mm:ss]</b><br>
  <pre>（HTML 转义后的剪贴板文本）</pre><br>
</div>
```

**调试代码**（已注释）：

```cpp
//qDebug() << "mode" << mode << "ownsClipboard" << m_clipboard->ownsClipboard();
//qDebug() << "text" << text;
```

##### on_clearButton_clicked()

```cpp
private slots:
void on_clearButton_clicked();
```

**触发时机**：用户点击 UI 中的"清除"按钮（`clearButton`）时，利用 Qt 自动信号槽连接（`on_<objectName>_<signalName>()` 命名约定）。

**功能**：调用 `ui->textEdit->clear()` 清空所有剪贴板历史记录。

#### 3.1.4 私有成员变量

| 成员 | 类型 | 说明 |
|------|------|------|
| `ui` | `Ui::MainWindow *` | Qt UI 对象指针，管理界面控件生命周期 |
| `m_clipboard` | `QClipboard *const` | 指向全局剪贴板单例的常指针，在构造列表中初始化 |

#### 3.1.5 信号/槽连接汇总

| 信号 | 发送者 | 槽/接收者 | 连接方式 |
|------|--------|-----------|----------|
| `QClipboard::changed(QClipboard::Mode)` | `m_clipboard` | `MainWindow::modeChanged` | `connect()` 直接连接 |
| `QSystemTrayIcon::activated(ActivationReason)` | `trayIcon` | Lambda 表达式 | `connect()` + Lambda |
| `QPushButton::clicked()` | `clearButton` | `MainWindow::on_clearButton_clicked` | 自动连接（命名约定） |
| `QAction::triggered()` | 托盘菜单"退出" | `QApplication::quit` | `connect()` 直接连接 |

---

### 3.2 Ui::MainWindow

**来源**：Qt UIC 工具从 `mainwindow.ui` 自动生成。

**用途**：管理 UI 控件的创建和布局。

**主要控件**：

| 控件名 | 类型 | 说明 |
|--------|------|------|
| `centralwidget` | `QWidget` | 中央窗口部件 |
| `textEdit` | `QTextEdit` | 只读文本显示区，字体 Microsoft YaHei 9pt |
| `clearButton` | `QPushButton` | "清除"按钮，清空 textEdit 内容 |
| `menubar` | `QMenuBar` | 空菜单栏（仅占位，无菜单项） |
| `horizontalSpacer` | `QSpacerItem` | 水平弹簧，将"清除"按钮推到右下角 |

**布局结构**：

```
QMainWindow
└── centralwidget (QWidget, QGridLayout)
    ├── [row=0, col=0, colspan=2] textEdit (QTextEdit)
    ├── [row=1, col=0] horizontalSpacer
    └── [row=1, col=1] clearButton (QPushButton)
```

---

## 4. 全局宏定义（version.h）

### 4.1 版本号宏

| 宏 | 类型/值 | 说明 |
|----|---------|------|
| `VER_MAJOR` | `1` | 主版本号 |
| `VER_MINOR` | `1` | 次版本号 |
| `VER_MICRO` | `2` | 修订版本号 |
| `IS_RELEASE_VERSION` | `1` | 正式版标志（非 0 为正式版） |

### 4.2 版本字符串宏

| 宏 | 示例值 | 说明 |
|----|--------|------|
| `APP_VERSION` | `"1.1.2"` | 三阶版本字符串。正式版为 `"1.1.2"`；补丁版为 `"1.1.2.9201"`（附加补丁包号） |
| `TIP_VERSION` | `"(CXYQK5152.CAST110.F622)"` | 发布日期编码。正式版（`IS_RELEASE_VERSION=1`）为日期编码；补丁版（`IS_RELEASE_VERSION=0`）为 `"日期编码 Patch-补丁号"` |
| `VERSION_CHECK(major, minor, micro)` | `((major<<16)\|(minor<<8)\|(micro<<0))` | 版本号数值比较宏 |
| `VERSION_STRING(major, minor, micro)` | `"1.1.2"` | 将三数字转为点分版本字符串 |
| `DIRECT_STRING(major, minor, micro)` | `"112"` | 将三数字直接拼接 |

### 4.3 产品信息宏

| 宏 | 示例值 | 说明 |
|----|--------|------|
| `APP_NAME` | `"CetAssistTool"` | 应用名称 |
| `COMPANY_NAME` | `"CetXiyuan"` | 公司/作者名称 |
| `FILE_DESCRIPTION` | `"CetAssistTool based on Qt 5.15.2 (MinGW, 32 bit)"` | 文件描述 |
| `LEGAL_COPYRIGHT` | `"Copyright 2008-2035 The CetXiyuan Ltd. All rights reserved."` | 版权声明 |
| `PRODUCT_NAME` | `"CetAssistTool110"` | 产品名称（含大版本号） |
| `ORGANIZATION_DOMAIN` | `"https://www.cetxiyuan.com/"` | 组织域名 |
| `RELEASE_DATE` | `"(CXYQK5152.CAST110.F622)"` | 发布日期编码 |
| `PATCH_PACKET` | `"9201"` | 补丁包号（月+日+序号） |
| `PRODUCT_ICON` | `"images/favorite.ico"` | 图标路径 |

### 4.4 Windows 版本资源宏

| 宏 | 类型 | 说明 |
|----|------|------|
| `FILE_VERSION` | `1,1,2` | Windows 文件版本（逗号分隔数字） |
| `PRODUCT_VERSION` | `1,1,2` | Windows 产品版本 |
| `FILE_VERSION_STR` | `"1.1.2"` | 文件版本字符串 |
| `PRODUCT_VERSION_STR` | `"1.1.2"` | 产品版本字符串 |
| `ORIGINAL_NAME` | `"CetAssistTool.exe"` | 原始文件名 |

### 4.5 RELEASE_DATE 编码规则

格式：`(CXYQK5152.CAST110.XXXX)`

| 部分 | 含义 |
|------|------|
| `CXYQK5152` | CetXiyuan Qt Kernel 5.15.2 |
| `CAST110` | CetAssistTool 产品序号 110 |
| `XXXX`（如 `F622`） | 年份字母 + 月份 + 日期偏移 |

**编码规则详解：**

- **年份**：A=2020年, B=2021年, C=2022年, D=2023年, E=2024年, F=2025年, 以此类推
- **月份**：1~9月直接用数字，10月=A, 11月=B, 12月=C
- **日期**：数值减去月份值。如 F622 → 22-6=16，表示6月16日（月份6月直接使用数字6）

**示例**：

| 编码 | 含义 |
|------|------|
| `F622` | 2025年6月16日 (22-6=16) |
| `EB17` | 2024年11月6日 (17-11=6) |

---

## 5. 重要枚举（Qt 框架内置）

### 5.1 QClipboard::Mode

| 值 | 说明 | 项目使用情况 |
|----|------|-------------|
| `QClipboard::Clipboard` | 标准剪贴板（Ctrl+C/V） | **仅处理此模式** |
| `QClipboard::Selection` | X11 选择剪贴板 | 忽略 |
| `QClipboard::FindBuffer` | X11 查找缓冲区 | 忽略 |

### 5.2 QSystemTrayIcon::ActivationReason

| 值 | 说明 | 项目使用情况 |
|----|------|-------------|
| `QSystemTrayIcon::Trigger` | 左键单击托盘图标 | **仅响应此激活方式**，用于还原窗口 |
| `QSystemTrayIcon::DoubleClick` | 双击托盘图标 | 未处理 |
| `QSystemTrayIcon::MiddleClick` | 中键点击 | 未处理 |
| `QSystemTrayIcon::Context` | 右键菜单请求 | 自动弹出菜单 |

---

## 6. 资源文件

### 6.1 images.qrc

```xml
<RCC>
    <qresource prefix="/">
        <file>images/favorite.ico</file>
        <file>images/favorite.png</file>
    </qresource>
</RCC>
```

| 资源路径 | 物理文件 | 用途 |
|----------|----------|------|
| `:/images/favorite.png` | `CetAssistTool/images/favorite.png` | 系统托盘图标 (16x16) |
| `:/images/favorite.ico` | `CetAssistTool/images/favorite.ico` | 应用图标（.rc 文件引用） |

---

*文档由 Claude Code 自动生成*
