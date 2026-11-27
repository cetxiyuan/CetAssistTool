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

## HTML 文档要求

### 1. 样式统一
- **页面主体**：白色（`#ffffff`）或浅灰色背景（`#fafafa`），深色文字（`#1e2a3e` 或 `#3b3f46`），禁止深色或黑色背景。
- **代码块**：使用深色背景（推荐 `#1e1e1e`、`#282c34` 或 `#2d2d2d`），搭配语法高亮（关键字、字符串、注释、函数名等使用对比鲜明的亮色）。
- **表格、引用、列表**：保持浅色系，使用柔和的边框和底色（如 `#f6f8fa` 背景，`#e2e8f0` 边框）。
- 页面最大宽度 `1000px`，居中显示，移动端自适应；代码块支持横向滚动（`overflow-x: auto`）。

### 2. 语法高亮
- 必须支持至少以下语言：C、C++、Python、Bash、JavaScript、Markdown、JSON、YAML。
- 推荐使用 **highlight.js** 或 **Prism.js**，并加载对应语言插件。若使用纯 CSS 方案，需覆盖常见 token 类型。
- **重要**：highlight.js 的深色主题 CSS（如 `atom-one-dark`）会覆盖所有 `code` 元素的背景色，导致行内代码也变成深色背景。必须对行内代码加 `!important` 强制覆盖：
  ```css
  #doc-content code:not(pre code) {
    background: #f0f4f8 !important;
    color: #c7254e !important;
  }
  ```
- **重要**：highlight.js 无法识别的语言（如 `.pro`、`.iss` 等）不会着色，代码块文字会继承深色主题的暗色，在深色背景上看不清。必须为 `pre code` 设置默认浅色文字：
  ```css
  #doc-content pre code {
    color: #abb2bf;  /* 默认浅灰，hljs 着色后会覆盖此值 */
  }
  ```

### 3. 一键复制全文
- 每个 HTML 文档顶部或右上角有一个 **[Copy]** 按钮。
- 点击按钮复制**整个文档的正文纯文本**（不含按钮、页脚、YAML Frontmatter 等界面元素，但保留段落结构、列表符号、代码块内的缩进与换行）。
- 复制成功后显示短暂提示（如"✅ 已复制全文"），提示浮层需位于页面底部中央，2 秒后自动消失。

### 4. 代码块独立复制
- 每个 `<pre><code>` 代码块右上角增加一个小型"📋 复制"按钮。
- 点击仅复制该代码块内的文本内容，不影响其他内容。
- 如果无法为每个代码块生成独立按钮，则至少保证全文复制时代码块格式完整（不会丢失缩进或变成连续文本）。

### 5. 修复与优化
- 自动修复常见 Markdown 格式错误：
  - 标题 `#标题` → `# 标题`
  - 列表 `-条目` → `- 条目`
  - 代码块标记未闭合时补全
- 忽略 YAML Frontmatter（`--- ... ---` 块），不显示在正文中；但将其中的 `title` 字段值用于 HTML `<title>` 标签。
- 相对路径资源（如图片）需转换为有效路径，或将图片复制到输出目录并更新引用。
- 每页底部添加一行：`📄 文档转换 · 笔名 CetXiyuan`。

### 6. 输出格式与编码
- 使用 `UTF-8` 编码，文档类型为 `<!DOCTYPE html>`。
- **单个 `.md` 文件**：直接输出完整的 HTML 代码。
- **多个 `.md` 文件**：输出一个独立的 **Python 脚本**（依赖 `markdown` 和 `pygments` 或 `highlight.js` 的本地库），该脚本读取所有 `.md` 文件，按上述要求生成对应的 `.html` 文件。
- html文档统一保存到 `docs/html/` 目录下。
- 若 Markdown 中包含本地图片，脚本须将图片复制到 `docs/html/assets/` 并更新引用路径（保留相对目录结构）。

## 🔍 全量审核协议（DoD · 2026-11-27 定）

> **触发词**：用户说"**全量审核 / 全量检验 / 审核所有文档与代码 / 一次做完**"时，**严格按本协议执行**——用于终结"每次审核都能找到新问题"的循环。
> **机器检查脚本**：`python docs/doc_check.py`。**改完 代码/文档/版本/打包 任意一处必跑**，输出 `✅ 通过` 才算收尾。

### 0. 什么才算"问题"（有效问题定义 —— 收敛的根）

一条发现**必须同时满足 3 条**才算「问题」；否则归入「新决策」（单列，交用户拍板）或「🟢归档」：

1. **有基准**——它偏离了某条**已写明的规则/SSOT**（如 `version.h` 是版本唯一出处），不是"我觉得更好"；
2. **可复现**——换个人按同样步骤能重现。**能被脚本查的 → 必须写进 `docs/doc_check.py`**；写不进脚本、又不可复现的，不是问题；
3. **可收敛**——修好它**不会**引出"改了 A 没改 B"的同类偏差。

> ⚠️ **"是否最优 / 更优雅 / 该不该改名"不属于本协议**——风格偏好是**新决策**，不计入问题数、不影响收尾。

### 1. 三个铁律（比措辞重要）

1. **闭集维度**——审核维度**固定、封闭**（下表 5 项），**不新增视角**。表外发现 = 「新决策」，单列。
2. **先审后改**——第一轮**只产出问题清单**（文件:行号 + 现状 + 应为 + 严重度），**不改文件**；用户确认后再改。**不得边审边改**。
3. **问题沉淀为回归测试**——每发现一个**机器可查**的问题 → **写进 `docs/doc_check.py`**，同类问题**机器永久堵死**。

### 2. 固定维度（5 项，逐项判定，不许跳项）

| # | 维度 | 判定内容 | 机器查 |
|---|------|----------|:------:|
| ① | **版本号全链路** | `version.h`（`VER_*` / `RELEASE_DATE` / `IS_RELEASE_VERSION`）== `.iss`（`MyAppVersion` / `MyVersionTip`）== `CetAssistTool-Setup/Output/` 最新安装包名 == 文档/changelog 版本（含编码注释自洽） | ✅ |
| ② | **文档↔源码** | `docs/*.md` 引用的代码 / 控件名 / 行为 == 实际 `mainwindow.cpp` / `mainwindow.ui` / `main.cpp` / `version.h`（引用的代码块逐段比对） | 🟡 半 |
| ③ | **构建双配置** | `CetAssistTool.pro`（C++11）↔ `CMakeLists.txt`（C++17）源文件集合、宏、链接库一致；改一处须同步另一处 | ✅ |
| ④ | **打包链路** | `.iss` 内绝对 `Source` / `MyAppIcon` 路径存在且指向 `CetAssistTool-Release/`；该目录含 exe + `platforms/qwindows.dll`；Output 命名 = `CetAssistTool-Setup-{Tip}-V{ver}` | ✅ |
| ⑤ | **md↔html 配对** | `docs/*.md` ↔ `docs/html/*.html` 一一对应；`convert_md_to_html.py` 的 `FILES` == 实际 md 集合；docs 内链、标题、旧版本号残留 | ✅ |

### 3. 输出格式（固定）

```
一、问题清单（🔴致命 / 🟡一般）—— 每条 = 文件:行号 + 现状 + 应为 + 严重度
二、需你决策（单列，不算"问题"）
三、🟢 归档（不影响收尾）
四、本轮沉淀进 doc_check.py 的检查项
五、收尾：问题条数 + 未闭环项 + `python docs/doc_check.py` 重跑结果
```

### 4. 收敛判据

- 改完 → **重跑同一 5 维**，直到**本轮零新增**；
- 若仍冒新项 → **必须写明"上一轮为什么漏"**，并把该项**补进 `docs/doc_check.py`**（机器化，杜绝复发）；
- **相对收敛的定义**：`doc_check.py` 能查的**永远为 0**；残留的只应是「脚本够不着的判断/决策类」（单列，交用户拍板）。

### 5. 🚫 禁止行为（专治"再找到新的"）

- ❌ **禁止对同一批"未改动"的代码/文档反复换方法深挖**——"这次又找到新的" = 上次没收敛，须补进脚本，而非再来一轮人眼审核；
- ❌ 禁止把**风格/命名/"更优写法"**当"问题"输出（它们是新决策）；
- ❌ 禁止边审边改（会制造"改了 A 没改 B"）;
- ❌ 禁止无证据臆测（如"这个函数可能没被调用"——要么用工具证明，要么不说）。

### ✅ 审定基线（2026-11-27 冻结）——"最终版"的可证判据

> **"最终版"定义**：`python docs/doc_check.py` 输出 **`✅ 通过`** → **无需重审**。
> 此后只会冒出两种东西：① **有文件被改**（→ 重跑 `doc_check.py` 自动核）；② **新决策**（不是问题，单列）。
> `version.h` / `app.rc` / `.iss` / `.pro` / `CMakeLists.txt` 等若**未改动**，其既定结论自动有效，不重复审。

| 维度 | 覆盖 | 状态 | 冻结日 |
|------|------|------|--------|
| ① 版本号全链路 | version.h = .iss = Output（1.1.2）| ✅ 已核 | 2026-11-27 |
| ② 文档↔源码 | `维护者指南 §1.2` 代码块 vs `mainwindow.cpp` 逐段一致 | ✅ 已核 | 2026-11-27 |
| ③ 构建双配置 | `.pro` 5 源文件全被 CMake GLOB 覆盖 | ✅ 已核 | 2026-11-27 |
| ④ 打包链路 | `.iss` 路径存在 + Release 完整 | ✅ 已核 | 2026-11-27 |
| ⑤ md↔html 配对 | 4 md ↔ 4 html，FILES 全含 | ✅ 已核 | 2026-11-27 |

**残留（决策类，非"问题"）**：无。
- `RELEASE_DATE` 值 `F622`（=2025-06-16）为作者**刻意设计**，正确勿改；编码方案（年份字母 A=2020…F=2025,G=2026；月份 1~9 数字/10月=A…；日=日+月）已由作者确认为有意设计（2026-11-27）。
- `version.h` 注释已于 2026-11-27 补全为完整编码说明（讲清方案 + 当前值 F622 + 历史示例 EB17=2024-11-06）。`EB17` 作为**已标注的历史示例**保留，列入 `doc_check.py` 白名单 `ALLOWED_CODE_EXAMPLES`，D 项对该已知项不报警。

**机器护栏（`docs/doc_check.py` 现覆盖）**：A 配对 · B FILES 清单 · C 版本全链路 · D 版本编码自洽 · E `.iss` 路径 · F Release 完整性 · G 构建双配置 · H 游离文件（信息性）。
