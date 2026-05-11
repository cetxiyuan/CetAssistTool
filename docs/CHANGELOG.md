# CHANGELOG

> CetAssistTool 版本变更历史
> 作者：CetXiyuan

所有重要的变更都将记录在此文件中。

格式基于 [Keep a Changelog](https://keepachangelog.com/zh-CN/1.0.0/)，
版本号遵循 [语义化版本](https://semver.org/lang/zh-CN/)。

---

## [V1.1.2] - 2025-06-22

### Changed
- 更新 SSL 相关的运行库

---

## [V1.1.1] - 2024-11-17

### Added
- 支持高分辨率自动调整 (High DPI Scaling)
- 添加 .gitattributes 文件

### Changed
- 迁移到 Qt 5.15.2 内核 (MinGW 81_32位编译器)
- 去除 Qt 5.15.2 下的编译警告

### Technical
- 引入 CMake 编译方式支持
- CetAssistTool.pro 中添加 version.h 头文件

---

## [V1.1.0] - 2024-10-06

### Changed
- 迁移到 Qt 5.15.2 内核 (MinGW 81_32位编译器)
- 更新版本管理系统

### Technical
- 引入 CMake 构建支持

---

## [V1.0.3] - 2024-xx-xx

### Fixed
- 更新 version.h 版本信息

> 注：具体发布日期未记录

---

## [v1.0.2] - 2024-xx-xx

### Added
- 添加「清除」按钮功能，一键清空历史记录
- 添加大于 1MB 的文本数据过滤，避免内存占用过大

> 注：具体发布日期未记录

---

## [v1.0.1] - 2024-xx-xx

### Added
- 首次发布版本
- 系统托盘最小化功能
- 剪贴板文本自动监听与记录
- 开机自启动支持
- 单实例运行检测

> 注：具体发布日期未记录

---

## 版本标签对照

| 标签 | 提交 | 说明 |
|------|------|------|
| v1.0.1 | 903569f | 首次发布 |
| v1.0.2 | 813f99b | 添加清除功能 |
| V1.0.3 | f05dee8 | 版本信息更新 |
| V1.1.0 | 9d1d1fe | Qt 5.15.2迁移 |
| V1.1.1 | d4623c2 | 高 DPI 支持 |
| V1.1.2 | 0e00d5a | SSL 库更新 |

---

*变更日志由 Claude Code 基于 Git 历史生成*