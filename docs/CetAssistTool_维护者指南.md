# CetAssistTool 维护者指南

> 作者：CetXiyuan
> 文档生成日期：2025-05-11 / 更新：2026-06-29

---

## 1. 代码风格规范

### 1.1 命名规则

| 元素 | 规则 | 示例 |
|------|------|------|
| **类名** | PascalCase（大驼峰） | `MainWindow` |
| **成员变量** | `m_` 前缀 + camelCase | `m_clipboard` |
| **函数** | camelCase（首字母小写） | `modeChanged()` |
| **槽函数（UI 自动连接）** | `on_<控件名>_<信号名>()` | `on_clearButton_clicked()` |
| **静态函数** | camelCase | `setApplicationStartup()` |
| **宏/常量** | UPPER_SNAKE_CASE | `VER_MAJOR`, `APP_VERSION` |
| **UI 控件名** | camelCase | `textEdit`, `clearButton` |
| **文件名** | 小写（遵循 Qt 约定） | `mainwindow.h`, `main.cpp` |

### 1.2 缩进与格式

```cpp
// 缩进：4 个空格（非 Tab）
// 大括号：K&R 风格（左括号在行尾）

void MainWindow::modeChanged(QClipboard::Mode mode)
{
    if (m_clipboard->ownsClipboard())
        return;

    if (QClipboard::Clipboard != mode)
        return;

    QString text = m_clipboard->text(mode);
    if (!text.isEmpty() && text.length() < 1 * 1024 * 1024) {
        QString dataTime = tr("[%1]").arg(QDateTime::currentDateTime()
            .toString("yyyy-MM-ddThh:mm:ss"));
        ui->textEdit->moveCursor(QTextCursor::Start, QTextCursor::MoveAnchor);
        ui->textEdit->insertHtml(tr("<div><b>%1</b><br>").arg(dataTime));
        ui->textEdit->insertHtml(tr("<pre>%1</pre><br></div>").arg(text.toHtmlEscaped()));
    }
}
```

**要点**：
- 单行 if 体不加括号，多行加括号
- 指针/引用符号紧贴类型：`QClipboard *const m_clipboard`
- 构造初始化列表每个成员单独一行，以逗号开头（Qt 风格）：

```cpp
MainWindow::MainWindow(QWidget *parent)
    : QMainWindow(parent)
    , ui(new Ui::MainWindow)
    , m_clipboard(QApplication::clipboard())
```

### 1.3 注释风格

```cpp
// 单行注释：// 后空一格
// 调试代码：保留但注释掉，使用 //qDebug() 格式（无空格）

//qDebug() << "mode" << mode << "ownsClipboard" << m_clipboard->ownsClipboard();

/* 多行注释使用此风格 */
/* 支持程序支持高分辨率自动调整 */
```

**version.h 注释约定**：
- 每个宏定义上方使用 `/* 中文说明 */` 格式
- 版本编码说明使用多行注释块
- 文件头使用 `/** 测试使用 */` Doxygen 风格

### 1.4 include 顺序

```cpp
// 1. 自身头文件
#include "mainwindow.h"
#include "ui_mainwindow.h"
#include "version.h"

// 2. Qt 头文件
#include <QDateTime>
#include <QDebug>

// 3. 其他头文件
#include <QProcess>  // 注：当前未使用，建议在下次清理时移除此头文件
```

### 1.5 字符串处理

- 用户可见字符串必须用 `tr()` 包裹（国际化准备）
- 宏字符串直接使用：`tr(CETASSISTTOOL_VERSION)`
- 格式化使用 `QString::arg()`：`tr("[%1]").arg(dataTime)`

---

## 2. 版本控制工作流

### 2.1 分支策略

| 分支 | 用途 | 说明 |
|------|------|------|
| `master` | 当前主分支 | 开发与发布合并在此分支 |
| `main` | 备用主分支 | 备选主线 |

实际使用中提交直接在 `master` 分支进行。

### 2.2 Commit 消息格式

参考现有提交历史：

```
<类型>: <简短描述>

类型包括：
  Added:    新增功能/文件
  Updated:  更新已有功能
  Fixed:    修复 bug
  Changed:  变更现有行为
  Removed:  移除功能/文件
  Refactored: 重构
  Technical: 技术性变更（构建系统、依赖等）

示例：
  Added: 添加 .gitattributes 文件(git 属性文件)
  Updated: 更新剪贴板过滤逻辑
  Fixed: 修复高 DPI 下窗口显示异常
  Technical: 引入 CMake 编译方式支持
```

### 2.3 标签管理

发布版本打标签：

```shell
# 打标签
git tag -a v1.1.2 -m "Release version 1.1.2"

# 推送标签
git push origin v1.1.2
```

---

## 3. 变更历史

所有重要的变更都记录在此。格式基于 [Keep a Changelog](https://keepachangelog.com/zh-CN/1.0.0/)，版本号遵循[语义化版本](https://semver.org/lang/zh-CN/)。

### [V1.1.2] - 2025-06-16

**Changed**
- 更新 SSL 相关的运行库

### [V1.1.1] - 2024-11-17

**Added**
- 支持高分辨率自动调整 (High DPI Scaling)
- 添加 .gitattributes 文件

**Changed**
- 迁移到 Qt 5.15.2 内核 (MinGW 81_32位编译器)
- 去除 Qt 5.15.2 下的编译警告

**Technical**
- 引入 CMake 编译方式支持
- CetAssistTool.pro 中添加 version.h 头文件

### [V1.1.0] - 2024-10-06

**Changed**
- 迁移到 Qt 5.15.2 内核 (MinGW 81_32位编译器)
- 更新版本管理系统

**Technical**
- 引入 CMake 构建支持

### [V1.0.3] - 2024

**Fixed**
- 更新 version.h 版本信息

### [V1.0.2] - 2024

**Added**
- 添加"清除"按钮功能，一键清空历史记录
- 添加大于 1MB 的文本数据过滤，避免内存占用过大

### [V1.0.1] - 2024（首次发布）

**Added**
- 系统托盘最小化功能
- 剪贴板文本自动监听与记录
- 开机自启动支持
- 单实例运行检测

### 版本标签对照

| 标签 | 提交 | 说明 |
|------|------|------|
| V1.0.1 | 903569f | 首次发布 |
| V1.0.2 | 813f99b | 添加清除功能 |
| V1.0.3 | f05dee8 | 版本信息更新 |
| V1.1.0 | 9d1d1fe | Qt 5.15.2迁移 |
| V1.1.1 | d4623c2 | 高 DPI 支持 |
| V1.1.2 | 0e00d5a | SSL 库更新 |

---

## 4. 测试方法

### 4.1 手动测试流程

| 步骤 | 操作 | 预期结果 |
|------|------|----------|
| 1. 程序启动 | 双击运行 CetAssistTool.exe | 程序最小化到系统托盘，无可见窗口 |
| 2. 还原窗口 | 左键单击托盘图标 | 窗口正常显示，标题包含版本号 |
| 3. 复制文本 | 在任意程序中选中文本并 Ctrl+C | 窗口中以 `[时间戳]` + 文本格式显示 |
| 4. 多次复制 | 连续复制多段不同文本 | 新记录出现在顶部，按时间倒序排列 |
| 5. 自身复制过滤 | 在 CetAssistTool 窗口中选择文本并 Ctrl+C | 不会重复记录 |
| 6. 大文本过滤 | 复制超过 1MB 的文本 | 不会记录（防止卡顿） |
| 7. 清除按钮 | 点击"清除"按钮 | QTextEdit 清空 |
| 8. 关闭窗口 | 点击窗口右上角 X | 窗口隐藏到托盘，程序不退出 |
| 9. 退出程序 | 右键托盘图标 → 退出 | 程序完全退出，托盘图标消失 |
| 10. 单实例检测 | 再次双击运行 exe | 弹出警告框 |
| 11. 开机自启 | 重启计算机 | 程序随系统自动启动 |

### 4.2 单实例检测测试

```shell
# 启动第一个实例
CetAssistTool.exe

# 尝试启动第二个实例（应弹出警告框）
CetAssistTool.exe
```

### 4.3 注册表自启验证

```shell
# 检查注册表键值
reg query "HKCU\Software\Microsoft\Windows\CurrentVersion\Run" | findstr CetAssistTool
```

### 4.4 单元测试

项目当前不包含单元测试框架。核心逻辑（`modeChanged` 中的过滤逻辑）适合添加单元测试，建议方向：

- 使用 Qt Test（`QTestLib`）框架
- 测试 `ownsClipboard()` 过滤：模拟剪贴板内容来自本程序
- 测试大小限制：构造不同大小的文本输入
- 测试 HTML 转义：验证 `toHtmlEscaped()` 对 `<`, `>`, `&` 的处理

---

## 5. 调试技巧

### 5.1 qDebug() 输出

代码中已预留调试输出行（被注释掉），取消注释即可启用：

```cpp
void MainWindow::modeChanged(QClipboard::Mode mode)
{
    qDebug() << "mode" << mode << "ownsClipboard" << m_clipboard->ownsClipboard();
    // ...
    qDebug() << "text" << text;
}
```

**查看调试输出**：

- **Qt Creator 运行**：输出显示在 "Application Output" 面板
- **命令行运行**：输出到控制台（需以 Debug 模式编译）
- **Release 模式**：默认不输出 qDebug，可通过以下方式启用：

```cpp
// main.cpp 开头添加（需要 #include <QFile>）
#include <QtDebug>
qInstallMessageHandler([](QtMsgType, const QMessageLogContext &, const QString &msg) {
    QFile f("CetAssistTool.log");
    f.open(QIODevice::Append);
    f.write(msg.toUtf8() + "\n");
});
```

### 5.2 日志输出到文件

```cpp
// 将下面的代码加到 QApplication a(argc, argv); 之后
// 需要 #include <QFile>、#include <QTextStream> 和 #include <QDateTime>
void myMessageOutput(QtMsgType type, const QMessageLogContext &context, const QString &msg)
{
    QString log = QString("[%1] %2")
        .arg(QDateTime::currentDateTime().toString("yyyy-MM-dd hh:mm:ss.zzz"))
        .arg(msg);
    QFile outFile(QApplication::applicationDirPath() + "/debug.log");
    outFile.open(QIODevice::Append | QIODevice::Text);
    QTextStream ts(&outFile);
    ts << log << "\n";
}
qInstallMessageHandler(myMessageOutput);
```

### 5.3 调试工具推荐

| 工具 | 用途 | 说明 |
|------|------|------|
| **Qt Creator 调试器** | 断点、变量查看 | F5 启动调试，F9 设断点，F10 单步跳过 |
| **DebugView (Sysinternals)** | 捕获 `OutputDebugString` 输出 | 适合 Release 模式调试 |
| **Process Explorer** | 查看进程 DLL 加载 | 诊断 DLL 缺失问题 |
| **虚拟剪贴板工具** | 模拟复制操作 | 编写脚本批量复制文本进行压力测试 |

### 5.4 常见调试场景

**场景一：剪贴板信号不触发**

```cpp
qDebug() << "modeChanged called, mode=" << mode;
// 检查信号是否正确连接
bool connected = connect(m_clipboard, &QClipboard::changed,
                         this, &MainWindow::modeChanged);
qDebug() << "signal connected:" << connected;
```

**场景二：文本被意外过滤**

```cpp
void MainWindow::modeChanged(QClipboard::Mode mode)
{
    qDebug() << "=== modeChanged ===";
    qDebug() << "ownsClipboard:" << m_clipboard->ownsClipboard();
    qDebug() << "mode:" << mode << "(Clipboard=" << QClipboard::Clipboard << ")";

    if (m_clipboard->ownsClipboard()) {
        qDebug() << "SKIP: owns clipboard";
        return;
    }
    if (QClipboard::Clipboard != mode) {
        qDebug() << "SKIP: not Clipboard mode";
        return;
    }
    QString text = m_clipboard->text(mode);
    qDebug() << "text length:" << text.length() << "isEmpty:" << text.isEmpty();
}
```

---

## 6. 发布流程

### 6.1 标准发布流程

```
步骤 1: 更新版本号
  ├─ 编辑 CetAssistTool/version.h
  │   ├─ 更新 VER_MAJOR / VER_MINOR / VER_MICRO
  │   ├─ 更新 RELEASE_DATE (如有需要)
  │   └─ 确认 IS_RELEASE_VERSION = 1
  └─ 编辑 CetAssistTool-Setup/CetAssistTool.iss
      └─ 更新 #define MyAppVersion

步骤 2: 编译
  └─ Qt Creator 中 Release 模式构建 (Ctrl+B)

步骤 3: 部署依赖
  ├─ 创建 CetAssistTool-Release/ 目录
  ├─ 复制 CetAssistTool.exe 到 Release 目录
  └─ 运行 windeployqt CetAssistTool.exe

步骤 4: 打包安装程序
  ├─ 检查 CetAssistTool.iss 中的源路径
  └─ Inno Setup Compiler 编译 .iss

步骤 5: 打标签
  ├─ git tag -a v1.1.2 -m "Release version 1.1.2"
  └─ git push origin v1.1.2

步骤 6: 提交版本变更
  ├─ git add CetAssistTool/version.h CetAssistTool-Setup/CetAssistTool.iss
  ├─ git commit -m "Updated: 发布版本 v1.1.2"
  └─ git push
```

### 6.2 补丁版发布

```cpp
// version.h 中设置
#define IS_RELEASE_VERSION      ( 0 )    // 标记为非正式版
#define PATCH_PACKET            "9201"   // 设置补丁包号（月+日+序号）
```

```iss
// CetAssistTool.iss 中修改
#define MyVersionTip "Patch"
```

### 6.3 windeployqt 命令参考

```shell
# 基本部署（仅收集依赖 DLL）
windeployqt CetAssistTool.exe

# 部署时不包含编译器运行时（如果目标机器已安装）
windeployqt --no-compiler-runtime CetAssistTool.exe

# 部署时包含调试信息
windeployqt --debug CetAssistTool.exe

# 强制重新部署所有文件（即使已存在）
windeployqt --force CetAssistTool.exe
```

### 6.4 发布清单检查

| 检查项 | 方法 |
|--------|------|
| 版本号一致 | 比对 version.h 中三阶版本号与 .iss 中的 MyAppVersion |
| 发布类型正确 | 确认 IS_RELEASE_VERSION 和 MyVersionTip 匹配 |
| Release 目录 DLL 完整 | 运行 `windeployqt --list` 检查缺少的库 |
| 安装包能正常安装 | 在干净虚拟机或另一台机器上测试安装 |
| 安装后程序能运行 | 启动 → 复制文本 → 验证记录 → 退出 |
| 图标正常显示 | 检查 exe 图标和托盘图标 |
| 单实例检测正常 | 启动两个实例验证警告框 |

---

## 7. 常见修改场景示例

### 7.1 如何修改文本大小限制

```cpp
// mainwindow.cpp modeChanged() 中修改

// 修改前：
if (!text.isEmpty() && text.length() < 1 * 1024 * 1024) {

// 修改后（512KB）：
if (!text.isEmpty() && text.length() < 512 * 1024) {

// 或者改为可配置宏（在 version.h 中定义）：
#define MAX_CLIPBOARD_TEXT_SIZE     (512 * 1024)

// mainwindow.cpp:
if (!text.isEmpty() && text.length() < MAX_CLIPBOARD_TEXT_SIZE) {
```

### 7.2 如何增加"开机自启"开关

**步骤 1**：在 `mainwindow.ui` 中添加一个 `QCheckBox`（通过 Qt Designer）。

**步骤 2**：在 `MainWindow` 中添加对应的槽函数：

```cpp
// mainwindow.h 中添加
private slots:
    void on_autoStartCheckBox_toggled(bool checked);

// mainwindow.cpp 中实现
#include <QSettings>
#include <QDir>

void MainWindow::on_autoStartCheckBox_toggled(bool checked)
{
    QString appName = QApplication::applicationName();
    QString appPath = QDir::toNativeSeparators(QApplication::applicationFilePath());
    QSettings settings(
        "HKEY_CURRENT_USER\\Software\\Microsoft\\Windows\\CurrentVersion\\Run",
        QSettings::NativeFormat);

    if (checked) {
        settings.setValue(appName, appPath);
    } else {
        settings.remove(appName);
    }
}
```

**步骤 3**：将 `main.cpp` 中的强制自启调用注释掉。

### 7.3 如何修改窗口默认大小

```xml
<!-- mainwindow.ui 中修改 geometry 属性 -->
<property name="geometry">
  <rect>
    <x>0</x>
    <y>0</y>
    <width>800</width>   <!-- 原 641 → 800 -->
    <height>400</height>  <!-- 原 277 → 400 -->
  </rect>
</property>
```

### 7.4 如何修改显示字体

```cpp
// mainwindow.cpp 构造函数中
// 修改前：
ui->textEdit->setFont(QFont("Microsoft YaHei", 9));

// 修改为等宽字体（更好的代码片段显示效果）：
ui->textEdit->setFont(QFont("Consolas", 10));

// 修改为系统默认等宽字体：
ui->textEdit->setFont(QFont("Courier New", 9));
```

### 7.5 如何修改时间戳格式

```cpp
// mainwindow.cpp modeChanged() 中修改 toString 格式

// 修改前（12小时制，hh）：
.toString("yyyy-MM-ddThh:mm:ss")

// 修改为 24 小时制：
.toString("yyyy-MM-dd HH:mm:ss")

// 修改为带毫秒：
.toString("yyyy-MM-dd HH:mm:ss.zzz")

// 修改为简洁格式：
.toString("MM-dd HH:mm:ss")
```

### 7.6 如何增加托盘菜单项

```cpp
// mainwindow.cpp 构造函数中，在现有托盘菜单代码后添加：

QMenu *menu = new QMenu(this);

// 新增：显示主窗口
menu->addAction(tr("显示主窗口"), this, [=]() {
    showNormal();
    activateWindow();
});

// 新增：清空记录
menu->addAction(tr("清空记录"), this, [=]() {
    ui->textEdit->clear();
});

menu->addSeparator();

// 原有：退出
menu->addAction(tr("退出"), qApp, &QApplication::quit);
```

### 7.7 如何修改记录插入位置

```cpp
// mainwindow.cpp modeChanged() 中

// 当前：插入到头部（最新的在上面）
ui->textEdit->moveCursor(QTextCursor::Start, QTextCursor::MoveAnchor);
ui->textEdit->insertHtml(...);

// 改为：追加到末尾（最新的在下面）
ui->textEdit->moveCursor(QTextCursor::End, QTextCursor::MoveAnchor);
ui->textEdit->insertHtml(...);
```

### 7.8 如何增加持久化存储

```cpp
// mainwindow.h 中添加
protected:
    void closeEvent(QCloseEvent *event) override;

// mainwindow.cpp 中实现
#include <QFile>
#include <QTextStream>

void MainWindow::closeEvent(QCloseEvent *event)
{
    QFile file(QApplication::applicationDirPath() + "/clipboard_history.html");
    if (file.open(QIODevice::WriteOnly | QIODevice::Text)) {
        QTextStream out(&file);
        out << ui->textEdit->toHtml();
    }
    QMainWindow::closeEvent(event);
}

// 构造函数中恢复
MainWindow::MainWindow(QWidget *parent) : ...
{
    // ... 原有初始化代码 ...
    QFile file(QApplication::applicationDirPath() + "/clipboard_history.html");
    if (file.open(QIODevice::ReadOnly | QIODevice::Text)) {
        ui->textEdit->setHtml(file.readAll());
    }
}
```

### 7.9 如何增加对图片剪贴板的支持

```cpp
// mainwindow.cpp modeChanged() 中，在文本处理之后添加：

const QMimeData *mimeData = m_clipboard->mimeData(mode);
if (mimeData && mimeData->hasImage()) {
    QImage image = qvariant_cast<QImage>(mimeData->imageData());
    if (!image.isNull()) {
        QTextCursor cursor = ui->textEdit->textCursor();
        cursor.movePosition(QTextCursor::Start);
        cursor.insertText(tr("[%1] 图片:\n")
            .arg(QDateTime::currentDateTime().toString("yyyy-MM-dd hh:mm:ss")));
        cursor.insertImage(QImage(image).scaledToWidth(400));
    }
}
```

### 7.10 如何生成 Patch 补丁包

1. 修改 `version.h`：
```cpp
#define IS_RELEASE_VERSION      ( 0 )    // 非正式版
#define PATCH_PACKET            "062901" // 日期+序号
```

2. 编译、部署（同标准流程）
3. 修改 `.iss`：
```iss
#define MyAppVersion "1.1.2.062901"
#define MyVersionTip "Patch"
```
4. 编译 Inno Setup 脚本

输出文件名：`CetAssistTool-Setup-Patch-V1.1.2.062901.exe`

---

*文档由 Claude Code 自动生成*
