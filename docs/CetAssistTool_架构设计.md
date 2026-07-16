# CetAssistTool 架构设计

> 作者：CetXiyuan
> 文档生成日期：2025-05-11 / 更新：2026-07-16

---

## 1. 项目概述

CetAssistTool 是一款轻量级的 Windows 剪贴板历史记录工具。程序启动后自动最小化到系统托盘，持续监听系统剪贴板变化，将所有复制的文本内容按时间戳记录并显示在主界面中。

### 核心特性

| 特性 | 说明 |
|------|------|
| 单实例运行 | 通过 `QSharedMemory` 检测，防止多开 |
| 系统托盘 | 最小化到托盘，点击托盘图标可还原窗口 |
| 开机自启 | 自动写入注册表 `HKCU\...\Run` 实现开机自启动 |
| 剪贴板监听 | 实时监听 Clipboard 模式的文本复制 |
| 智能过滤 | 过滤自身复制操作、超大文本 (>1MB) |

---

## 2. 整体架构概览

### 2.1 Mermaid 架构图

```mermaid
graph TD
    A[Windows 剪贴板] -->|QClipboard::changed| B[MainWindow]
    B -->|过滤 & 格式化| C[QTextEdit 显示区]
    B -->|最小化| D[系统托盘 QSystemTrayIcon]
    D -->|Trigger 激活| B
    B -->|退出| E[QApplication::quit]
    F[QSharedMemory] -->|单实例检测| G[main 入口]
    G -->|开机自启| H[Windows 注册表 Run]
    G -->|初始化| B
```

### 2.2 分层架构图

```
┌─────────────────────────────────────────────────────────┐
│                      main.cpp                           │
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────────┐  │
│  │ 单实例检测  │  │ 开机自启动  │  │ 高 DPI 支持    │  │
│  │ QSharedMem  │  │ 注册表写入  │  │ AA_EnableHighDpi│  │
│  └─────────────┘  └─────────────┘  └─────────────────┘  │
└─────────────────────────┬───────────────────────────────┘
                          │
                          ▼
┌─────────────────────────────────────────────────────────┐
│                    MainWindow                           │
│  ┌─────────────────┐  ┌─────────────────────────────┐  │
│  │ 系统托盘管理    │  │ 剪贴板监听与记录           │  │
│  │ QSystemTrayIcon │  │ QClipboard::changed 信号    │  │
│  │ - 左键还原窗口  │  │ - 过滤自身复制             │  │
│  │ - 右键退出菜单  │  │ - 限制文本大小             │  │
│  └─────────────────┘  └─────────────────────────────┘  │
│                                                         │
│  ┌─────────────────────────────────────────────────────┤
│  │              UI 层 (mainwindow.ui)                  │
│  │  ┌─────────────────────────────────────────────┐   │
│  │  │ QTextEdit (只读) - 显示剪贴板历史           │   │
│  │  └─────────────────────────────────────────────┘   │
│  │  ┌─────────────┐  ┌───────────────────────────┐   │
│  │  │ 水平间隔器  │  │ QPushButton "清除"        │   │
│  │  └─────────────┘  └───────────────────────────┘   │
│  └─────────────────────────────────────────────────────┤
└─────────────────────────────────────────────────────────┘
                          │
                          ▼
┌─────────────────────────────────────────────────────────┐
│                    version.h                            │
│        版本信息单一来源 (VER_MAJOR/MINOR/MICRO)         │
│        发布日期编码 (CXYQK5152.CAST110.F622)            │
└─────────────────────────────────────────────────────────┘
```

### 2.3 架构风格

项目采用**单窗口应用架构**，核心逻辑集中在 `MainWindow` 类中。应用入口 `main.cpp` 负责任务：单实例检测、开机自启动注册、高 DPI 适配、本地编码设置、全局样式设置。

---

## 3. 文件结构

```
CetAssistTool/
├── CetAssistTool/
│   ├── main.cpp          # 应用入口，初始化逻辑
│   ├── mainwindow.h      # 主窗口头文件
│   ├── mainwindow.cpp    # 主窗口实现
│   ├── mainwindow.ui     # UI 布局文件
│   ├── version.h         # 版本信息定义
│   ├── app.rc            # Windows 资源文件
│   ├── images.qrc        # Qt 资源文件
│   ├── images/
│   │   ├── favorite.png  # 托盘图标 (16x16)
│   │   └── favorite.ico  # 应用图标
│   ├── CetAssistTool.pro # QMake 项目文件
│   └── CMakeLists.txt    # CMake 项目文件
│
├── CetAssistTool-Release/    # 发布目录 (windeployqt 输出)
│   ├── CetAssistTool.exe
│   ├── Qt5*.dll             # Qt 运行库
│   ├── platforms/           # 平台插件 (qwindows.dll)
│   ├── imageformats/        # 图像格式插件
│   └── styles/              # 样式插件
│
├── CetAssistTool-Setup/
│   ├── CetAssistTool.iss    # Inno Setup 安装脚本
│   ├── favorite.ico         # 安装程序图标
│   └── Output/              # 生成的安装包
│
└── docs/                    # 文档目录
    ├── CetAssistTool_架构设计.md
    ├── CetAssistTool_API参考.md
    ├── CetAssistTool_构建与运行指南.md
    ├── CetAssistTool_维护者指南.md
    └── html/                # HTML 渲染版
```

---

## 4. 模块划分与职责

| 模块 | 文件 | 职责 |
|------|------|------|
| **应用入口** | `main.cpp` | 单实例检测（QSharedMemory）、高 DPI 设置、开机自启注册表写入、样式工厂初始化 |
| **主窗口** | `mainwindow.h/cpp` | 剪贴板变化监听、文本过滤、HTML 格式化插入、系统托盘管理、用户交互 |
| **窗口布局** | `mainwindow.ui` | 定义 UI 控件布局：只读 QTextEdit + "清除"按钮 |
| **版本管理** | `version.h` | 所有版本号、产品信息、编译宏的集中定义 |
| **资源文件** | `images.qrc` | 嵌入应用图标（favorite.ico / favorite.png） |
| **Windows 资源** | `app.rc` | 定义 Windows 可执行文件的版本信息资源（VERSIONINFO） |
| **安装包** | `CetAssistTool.iss` | Inno Setup 安装程序脚本，定义打包参数和安装逻辑 |

---

## 5. 功能模块详解

### 5.1 应用初始化模块 (main.cpp)

**职责**：程序启动时的全局初始化

| 功能点 | 实现方式 | 代码位置 |
|--------|----------|----------|
| 单实例检测 | `QSharedMemory::attach()` | main.cpp:38-45 |
| 开机自启动 | 注册表 `HKCU\...\Run` | main.cpp:12-27 |
| 高 DPI 支持 | `Qt::AA_EnableHighDpiScaling` | main.cpp:32 |
| DPI 缩放策略 | `setHighDpiScaleFactorRoundingPolicy(PassThrough)` | main.cpp:33-34 |
| 本地编码设置 | `QTextCodec::setCodecForLocale(QTextCodec::codecForLocale())` | main.cpp:47 |
| 界面样式 | `QStyleFactory::create()` | main.cpp:48-49 |

**单实例检测逻辑**：

```cpp
QSharedMemory shared(QApplication::applicationName());
if (shared.attach()) {
    QMessageBox::warning(...);  // 提示已运行
    return 0;
}
shared.create(1);  // 创建共享内存标记
```

### 5.2 主窗口模块 (MainWindow)

**职责**：剪贴板监听、历史记录显示、系统托盘交互

#### 5.2.1 剪贴板监听

```cpp
// 监听剪贴板变化信号
connect(m_clipboard, &QClipboard::changed, this, &MainWindow::modeChanged);

void MainWindow::modeChanged(QClipboard::Mode mode) {
    // 过滤条件：
    // 1. ownsClipboard() - 跳过自身复制
    // 2. mode != Clipboard - 只处理 Clipboard 模式
    // 3. text.length() > 1MB - 跳过超大文本

    QString dataTime = QDateTime::currentDateTime()
        .toString("yyyy-MM-ddThh:mm:ss");
    ui->textEdit->insertHtml(...);  // 插入带时间戳的 HTML 格式
}
```

#### 5.2.2 系统托盘

```cpp
QSystemTrayIcon *trayIcon = new QSystemTrayIcon(
    QIcon(":images/favorite.png"), this);
QMenu *menu = new QMenu(this);
menu->addAction(tr("退出"), qApp, &QApplication::quit);

// 左键点击还原窗口（根据当前窗口状态选择恢复方式）
connect(trayIcon, &QSystemTrayIcon::activated, this,
    [=](QSystemTrayIcon::ActivationReason activationReason) {
    if (QSystemTrayIcon::Trigger == activationReason) {
        Qt::WindowStates states = windowState();
        if (states & Qt::WindowMaximized) {
            showMaximized();
        } else {
            showNormal();
        }
    }
});
```

#### 5.2.3 界面布局

| 控件 | 类型 | 属性 |
|------|------|------|
| textEdit | QTextEdit | 只读，字体 Microsoft YaHei 9pt |
| clearButton | QPushButton | 点击清空 textEdit 内容 |
| menubar | QMenuBar | 空菜单栏（占位，无菜单项） |

---

## 6. 核心类/组件

### 6.1 MainWindow（主窗口类）

**文件**：`mainwindow.h` / `mainwindow.cpp`

**职责**：应用的主窗口，也是核心业务逻辑的唯一承载者。

**重要成员**：
- `Ui::MainWindow *ui` — Qt UI 指针，管理界面控件
- `QClipboard *const m_clipboard` — 剪贴板对象（常指针），在构造列表中初始化

**信号/槽连接**：

| 信号 | 发送者 | 槽/接收者 | 连接方式 |
|------|--------|-----------|----------|
| `QClipboard::changed(QClipboard::Mode)` | `m_clipboard` | `MainWindow::modeChanged` | `connect()` 直接连接 |
| `QSystemTrayIcon::activated(ActivationReason)` | `trayIcon` | Lambda 表达式 | `connect()` + Lambda |
| `QPushButton::clicked()` | `clearButton` | `MainWindow::on_clearButton_clicked` | 自动连接（命名约定） |
| `QAction::triggered()` | 托盘菜单"退出" | `QApplication::quit` | `connect()` 直接连接 |

**槽函数**：

| 槽函数 | 触发时机 | 功能描述 |
|--------|----------|----------|
| `modeChanged(QClipboard::Mode mode)` | QClipboard::changed 信号 | 过滤并记录剪贴板文本 |
| `on_clearButton_clicked()` | "清除"按钮 clicked() | 清空 QTextEdit 显示内容 |

**构造函数关键流程**：
1. `ui->setupUi(this)` — 加载 UI 布局
2. `setReadOnly(true)` — 文本框设为只读
3. `setFont("Microsoft YaHei", 9)` — 设置显示字体
4. `setWindowTitle(...)` — 标题包含版本号
5. `setQuitOnLastWindowClosed(false)` — 关闭窗口不退出程序
6. 连接 `QClipboard::changed` 信号
7. 创建系统托盘图标（右键菜单仅"退出"一项）
8. 初始状态最小化：`showMinimized()`

### 6.2 QClipboard（剪贴板对象）

**来源**：Qt 框架内置类 `QClipboard`

**职责**：提供系统剪贴板的访问接口。`MainWindow` 通过 `QApplication::clipboard()` 获取单例。

**使用的关键方法**：
- `ownsClipboard()` — 判断当前内容是否为自身应用设置
- `text(QClipboard::Mode)` — 获取指定模式的文本内容
- `changed(QClipboard::Mode)` — 剪贴板内容变化的信号

### 6.3 QSystemTrayIcon（系统托盘）

**来源**：Qt 框架内置类 `QSystemTrayIcon`

**职责**：在 Windows 任务栏通知区域显示应用图标，支持最小化到托盘。

**配置项**：
- 图标：`:images/favorite.png`（来自 qrc 资源）
- ToolTip：显示应用名和版本号
- 右键菜单：仅"退出"动作，连接 `qApp->quit()`
- 激活行为：`Trigger`（左键单击）时还原窗口

### 6.4 QSharedMemory（共享内存——单实例检测）

**来源**：Qt 框架内置类 `QSharedMemory`

**职责**：在 `main.cpp` 中用于确保同一时间只有一个程序实例运行。

```cpp
QSharedMemory shared(QApplication::applicationName());
if (shared.attach()) {  // 绑定成功 = 已有实例
    QMessageBox::warning(...);  // 提示用户
    return 0;
}
shared.create(1);  // 创建共享内存段
```

### 6.5 version.h 宏体系

**文件**：`version.h`

**职责**：集中管理所有版本号、产品名称、版权信息，通过预处理器宏在编译期展开。

**关键宏**：

| 宏名称 | 用途 | 示例值 |
|--------|------|--------|
| `VER_MAJOR` / `VER_MINOR` / `VER_MICRO` | 三阶版本号 | 1 / 1 / 2 |
| `IS_RELEASE_VERSION` | 控制是否为正式版 | 1 |
| `RELEASE_DATE` | 自定义编码的发布日期（随版本更新） | `(CXYQK5152.CAST110.XXXX)` |
| `APP_VERSION` | 版本字符串 | `1.1.2` |
| `COMPANY_NAME` | 公司/作者名 | `CetXiyuan` |
| `FILE_VERSION` | Windows 文件版本（数字） | `1,1,2` |
| `VERSION_CHECK(major, minor, micro)` | 版本号数值比较 | `((major<<16)\|(minor<<8)\|(micro<<0))` |

---

## 7. 关键数据流

### 7.1 场景一：用户复制文本

```mermaid
sequenceDiagram
    participant User as 用户
    participant OS as Windows 剪贴板
    participant Clip as QClipboard
    participant MW as MainWindow
    participant Edit as QTextEdit

    User->>OS: Ctrl+C / 右键复制
    OS->>Clip: 内容更新
    Clip->>MW: signal: changed(mode)
    MW->>Clip: ownsClipboard()?
    alt 是自身复制
        MW-->>MW: return（跳过）
    else 是外部复制
        MW->>MW: mode == Clipboard?
        MW->>Clip: text(mode)
        alt 文本为空或 >= 1MB
            MW-->>MW: return（跳过）
        else 有效文本
            MW->>MW: 生成时间戳 [yyyy-MM-ddThh:mm:ss]
            MW->>MW: HTML 转义文本
            MW->>Edit: insertHtml（插入头部）
            Edit-->>User: 显示记录
        end
    end
```

**数据过滤规则**（`modeChanged` 中实现）：
1. `ownsClipboard()` 返回 true → 跳过（避免重复记录自身设置的内容）
2. `mode != QClipboard::Clipboard` → 跳过（只处理标准剪贴板模式）
3. `text.isEmpty()` 或 `text.length() >= 1MB` → 跳过（空文本或超大文本）
4. 通过过滤 → 以 `<div><b>时间戳</b><br><pre>文本</pre><br></div>` 格式插入 `QTextEdit` 头部

### 7.2 ASCII 数据流图

```
用户复制文本
    │
    ▼
系统剪贴板 (QClipboard)
    │
    ▼
changed 信号触发
    │
    ▼
MainWindow::modeChanged()
    │
    ├─► ownsClipboard()? ─► YES ─► 跳过 (自身复制)
    │
    ├─► mode == Clipboard? ─► NO ─► 跳过
    │
    ├─► text.length() >= 1MB? ─► YES ─► 跳过
    │
    ▼
生成时间戳 [yyyy-MM-ddThh:mm:ss]
    │
    ▼
insertHtml() 插入到 QTextEdit 头部
    │
    ▼
用户在界面查看历史记录
```

### 7.3 场景二：程序启动与单实例检测

```mermaid
sequenceDiagram
    participant User as 用户
    participant Main as main()
    participant SM as QSharedMemory
    participant Reg as Windows 注册表
    participant MW as MainWindow

    User->>Main: 双击启动
    Main->>Main: 设置高 DPI 属性
    Main->>QApp: 创建 QApplication
    Main->>SM: shared.attach()
    alt 已存在实例
        SM-->>Main: attach() = true
        Main->>User: QMessageBox 警告
        Main-->>Main: return 0
    else 首个实例
        SM-->>Main: attach() = false
        Main->>SM: create(1)
        Main->>Reg: 写入 HKCU\...\Run
        Main->>MW: 创建 MainWindow
        MW->>MW: 设置 UI + 托盘
        MW->>User: showMinimized()
    end
```

---

## 8. 依赖关系

### 8.1 Qt 模块依赖

| Qt 模块 | 用途 | 关键类 |
|---------|------|--------|
| Qt5::Widgets | GUI 框架 | QMainWindow, QTextEdit, QPushButton, QMenu, QSystemTrayIcon, QApplication |
| Qt5::Core（隐式） | 核心功能 | QSharedMemory, QSettings, QDateTime, QTextCodec, QDebug |
| Qt5::Gui（隐式） | 图形/剪贴板 | QClipboard, QFont, QIcon, QTextCursor |

### 8.2 外部三方库

无第三方库依赖。所有功能基于 Qt 框架和 Windows API 实现。

### 8.3 内部模块依赖关系

```
main.cpp ── mainwindow.h
 │            └── ui_mainwindow.h (由 mainwindow.ui 生成)
 ├── mainwindow.cpp ── version.h
 ├── app.rc ── version.h (通过 #include)
 └── images.qrc
```

- `main.cpp` 是唯一入口，链接所有模块
- `mainwindow.cpp` 包含 `mainwindow.h`、`ui_mainwindow.h` 和 `version.h`
- `mainwindow.h` 仅包含 Qt 头文件（QMainWindow、QClipboard、QSystemTrayIcon），不包含 `version.h`
- `app.rc` 通过 `#include "version.h"` 引用版本宏定义 Windows 版本资源

### 8.4 编译工具链

| 工具 | 版本/说明 |
|------|-----------|
| Qt | 5.15.2 |
| 编译器 | MinGW 32-bit (gcc) |
| 构建系统 | QMake（主要）/ CMake 3.16+（备选） |
| 安装包工具 | Inno Setup |
| Qt 部署工具 | windeployqt |
| 平台限制 | 仅 Windows |

---

## 9. 设计决策与取舍

### 9.1 单窗口胖逻辑 vs. 多类拆分

**决策**：将所有核心逻辑集中在 `MainWindow` 中，不拆分为独立的 ClipboardManager、LogFormatter 等类。

**理由**：
- 项目功能简单（监听 → 过滤 → 显示），拆分过多类反而增加认知负担
- 总代码量约 160 行，单文件维护比多文件跳转更高效
- 所有逻辑共享同一个 `m_clipboard` 引用和 UI 状态，无需跨类传递数据

**代价**：若未来增加持久化存储、搜索过滤等功能，`MainWindow` 会快速膨胀，届时需要重构拆分。

### 9.2 程序只最小化不退出

**决策**：`QApplication::setQuitOnLastWindowClosed(false)` + 关闭窗口时仅隐藏，真正退出需通过托盘右键菜单"退出"。

**理由**：
- 剪贴板监控工具的特性决定了用户希望它一直在后台运行
- 关闭窗口应理解为"隐藏到托盘继续工作"而非"退出"
- 防止用户误关窗口后丢失剪贴板记录

### 9.3 文本大小限制 1MB

**决策**：`modeChanged` 中跳过 `text.length() >= 1 * 1024 * 1024` 的内容。

**理由**：
- 复制大文件内容（如日志文件）会导致界面卡顿和内存占用激增
- QTextEdit 渲染大量 HTML 内容性能较差

### 9.4 使用 QSharedMemory 做单实例检测

**决策**：不使用 QtSingleApplication 等三方库，直接使用 `QSharedMemory` 实现。

**理由**：Qt 内置，零依赖，实现仅需 6 行代码，跨进程共享内存的 attach/detach 机制天然适合单实例检测。

### 9.5 开机自启通过注册表实现

**决策**：直接写 `HKCU\Software\Microsoft\Windows\CurrentVersion\Run` 注册表键值，不提供 UI 开关。

**理由**：剪贴板工具用户一般期望开机即用，减少 UI 复杂度。

---

## 10. 技术选型

| 技术点 | 选择 | 原因 |
|--------|------|------|
| GUI 框架 | Qt 5.15.2 Widgets | 跨平台、成熟稳定 |
| 编译器 | MinGW 32-bit | Qt 默认配套，免 MSVC 运行时 |
| 单实例 | QSharedMemory | Qt 内置，简单可靠 |
| 自启动 | 注册表 Run 键 | Windows 标准方式 |
| 安装包 | Inno Setup | 免费、脚本灵活、支持自定义 |

---

## 11. 扩展点

### 11.1 可扩展的功能方向

| 扩展方向 | 涉及文件 | 建议方案 |
|----------|----------|----------|
| **增加持久化存储** | mainwindow.h/cpp | 新增 `StorageManager` 类，定时将 QTextEdit 内容写入本地 SQLite/文本文件 |
| **增加搜索功能** | mainwindow.ui + mainwindow.h/cpp | 在 UI 上方添加 QLineEdit 搜索框，实时过滤 QTextEdit 中的内容 |
| **增加剪贴板类型支持** | mainwindow.cpp `modeChanged` | 当前仅支持文本，可扩展支持图片（`image()`）、HTML（`html()`） |
| **增加快捷键** | mainwindow.cpp | 添加全局热键（如 Ctrl+Shift+V）快速显示/隐藏窗口 |
| **增加"开机自启"开关** | main.cpp `setApplicationStartup` | 在托盘菜单或设置对话框中添加自启动开关 |
| **增加导出功能** | mainwindow.h/cpp | 将剪贴板历史导出为 .txt / .html / .csv 文件 |
| **增加分类标签** | mainwindow.h/cpp | 支持为记录添加标签分类 |
| **增加快捷键清空** | mainwindow.cpp | 响应全局快捷键一键清空历史记录 |

### 11.2 未来扩展建议汇总

1. **数据持久化**：当前历史记录仅保存在内存，可增加 SQLite 存储
2. **搜索功能**：支持按关键词搜索历史记录
3. **分类标签**：支持为记录添加标签分类
4. **快捷键**：支持全局快捷键唤醒窗口
5. **多格式支持**：扩展支持图片、文件路径等非文本内容

---

*文档由 Claude Code 自动生成*
