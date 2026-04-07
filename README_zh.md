# Control Hub Vortex Series (中文)

专为 Vortex Series 鼠标打造的超轻量、纯离线桌面客户端。本项目采用 Rust 构建，并直接调用系统自带的 Electron 引擎。通过高度优化的 Rust 后端在本地提供静态资源，避免了打包沉重的浏览器引擎。

## 功能特性
- 完全离线运行。
- 极低的内存与磁盘占用。
- 支持通过 Python 脚本自动化更新资源并重新编译。
- 自动绕过 WebHID 权限提示。

## 环境要求
- Arch Linux（或任何安装了系统级 `electron` 的 Linux 发行版）。
- Rust 工具链（推荐 Nightly 版本）。
- Python 3。

## 使用说明
1. 运行 `python3 update.py` 下载最新资源并编译 Rust 程序。
2. 运行 `./target/release/controlhub-vortexseries` 启动客户端。
