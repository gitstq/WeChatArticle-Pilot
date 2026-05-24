# 🚀 WeChatArticle Pilot

<p align="center">
  <strong>Lightweight Terminal WeChat Official Account Article Batch Exporter</strong><br>
  轻量级终端微信公众号文章批量导出工具
</p>

<p align="center">
  <a href="#-项目介绍">简体中文</a> •
  <a href="#-簡介">繁體中文</a> •
  <a href="#-introduction">English</a>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.8+-blue.svg" alt="Python">
  <img src="https://img.shields.io/badge/License-MIT-green.svg" alt="License">
  <img src="https://img.shields.io/badge/Platform-Windows%20%7C%20macOS%20%7C%20Linux-lightgrey.svg" alt="Platform">
</p>

---

## 🌐 语言切换 / Language

- **[简体中文](#-项目介绍)**
- **[繁體中文](#-簡介)**
- **[English](#-introduction)**

---

<a name="zh-cn"></a>

## 🎉 项目介绍

**WeChatArticle Pilot** 是一款专为内容创作者、研究者和知识管理爱好者打造的轻量级终端工具，能够批量导出微信公众号文章并保存为多种格式。

### 💡 解决的痛点

- 微信公众号文章无法直接批量保存，内容归档困难
- 现有工具多为 Web 应用，依赖 Docker 或浏览器环境，部署复杂
- 缺少支持多格式输出、增量导出、去重检测的轻量级终端方案

### ✨ 自研差异化亮点

- **🪶 极致轻量**：纯 Python 实现，零 GUI 依赖，`pip install` 一键安装
- **⚡ 并发下载**：多线程并发导出，速度远超串行方案
- **🔄 智能去重**：自动记录导出历史，增量导出不重复
- **📄 多格式输出**：支持 Markdown / HTML / JSON / TXT 四种格式
- **🖼️ 图片本地化**：自动下载文章图片到本地，离线阅读无忧
- **🎯 多种搜索模式**：支持按公众号名称、关键词搜索、直接URL导出

---

<a name="zh-tw"></a>

## 🎉 簡介

**WeChatArticle Pilot** 是一款專為內容創作者、研究者和知識管理愛好者打造的輕量級終端工具，能夠批量匯出微信公眾號文章並儲存為多種格式。

### 💡 解決的痛點

- 微信公眾號文章無法直接批量儲存，內容歸檔困難
- 現有工具多為 Web 應用，依賴 Docker 或瀏覽器環境，部署複雜
- 缺少支援多格式輸出、增量匯出、去重檢測的輕量級終端方案

### ✨ 自研差異化亮點

- **🪶 極致輕量**：純 Python 實現，零 GUI 依賴，`pip install` 一鍵安裝
- **⚡ 並發下載**：多執行緒並發匯出，速度遠超序列方案
- **🔄 智慧去重**：自動記錄匯出歷史，增量匯出不重複
- **📄 多格式輸出**：支援 Markdown / HTML / JSON / TXT 四種格式
- **🖼️ 圖片本地化**：自動下載文章圖片到本地，離線閱讀無憂
- **🎯 多種搜尋模式**：支援按公眾號名稱、關鍵字搜尋、直接URL匯出

---

<a name="en"></a>

## 🎉 Introduction

**WeChatArticle Pilot** is a lightweight terminal tool designed for content creators, researchers, and knowledge management enthusiasts. It enables batch exporting of WeChat Official Account articles and saving them in multiple formats.

### 💡 Problems Solved

- WeChat Official Account articles cannot be easily batch-saved for archiving
- Existing tools are mostly web applications requiring Docker or browser environments
- Lack of lightweight terminal solutions with multi-format output, incremental export, and deduplication

### ✨ Key Features

- **🪶 Ultra Lightweight**: Pure Python implementation, zero GUI dependencies, one-command install via `pip install`
- **⚡ Concurrent Download**: Multi-threaded concurrent export for blazing-fast speed
- **🔄 Smart Deduplication**: Automatic export history tracking, incremental export without duplicates
- **📄 Multi-Format Output**: Supports Markdown / HTML / JSON / TXT formats
- **🖼️ Image Localization**: Automatically downloads article images for offline reading
- **🎯 Multiple Search Modes**: Search by account name, keyword, or direct URL export

---

## ✨ 核心特性 / Core Features

| Feature | Description |
|---------|-------------|
| 📡 **公众号搜索** | 按公众号名称搜索并批量导出文章 / Search & export by account name |
| 🔍 **关键词搜索** | 按关键词搜索相关文章并导出 / Search & export by keyword |
| 🔗 **URL直接导出** | 通过文章链接直接导出指定文章 / Export by direct article URL |
| 📄 **多格式输出** | Markdown / HTML / JSON / TXT 四种格式 / 4 output formats |
| ⚡ **并发下载** | 可配置并发数，高效批量导出 / Configurable concurrency |
| 🔄 **增量去重** | 自动跳过已导出文章 / Auto-skip already exported articles |
| 🖼️ **图片保存** | 自动下载文章图片到本地 / Auto-download images locally |
| 📊 **进度显示** | Rich 美化的实时进度条 / Beautiful real-time progress bar |
| ⚙️ **灵活配置** | 支持交互式配置和命令行参数 / Interactive config & CLI args |
| 📋 **导出历史** | 查看和管理导出记录 / View & manage export history |

---

## 🚀 快速开始 / Quick Start

### 📋 环境要求 / Requirements

- **Python** >= 3.8
- **pip** (Python package manager)
- **网络连接** (用于访问搜狗微信搜索 / Network access for Sogou WeChat search)

### 📦 安装 / Installation

```bash
# 从 PyPI 安装 (推荐) / Install from PyPI (Recommended)
pip install wechat-article-pilot

# 或从源码安装 / Or install from source
git clone https://github.com/gitstq/WeChatArticle-Pilot.git
cd WeChatArticle-Pilot
pip install -e .
```

### 🎯 基本使用 / Basic Usage

```bash
# 按公众号名称导出 / Export by account name
wechat-pilot account "公众号名称"

# 按关键词搜索导出 / Export by keyword search
wechat-pilot search "关键词"

# 通过URL直接导出 / Export by direct URL
wechat-pilot url https://mp.weixin.qq.com/s/xxxxx

# 指定输出格式和数量 / Specify format and count
wechat-pilot account "公众号名称" -f html -n 20 -o ./my_articles

# 查看帮助 / View help
wechat-pilot --help
wechat-pilot account --help
```

### ⚙️ 配置 / Configuration

```bash
# 交互式配置 / Interactive configuration
wechat-pilot config

# 查看导出历史 / View export history
wechat-pilot history

# 清除导出历史 / Clear export history
wechat-pilot clear-history
```

---

## 📖 详细使用指南 / Detailed Guide

### 📡 按公众号导出

```bash
# 导出某公众号最新10篇文章（默认）
wechat-pilot account "人民日报"

# 导出最新50篇文章，保存为HTML格式
wechat-pilot account "人民日报" -n 50 -f html

# 抓取3页搜索结果
wechat-pilot account "人民日报" -p 3 -n 30

# 自定义输出目录和并发数
wechat-pilot account "人民日报" -o ./articles -w 5
```

### 🔍 按关键词搜索

```bash
# 搜索包含"人工智能"的文章
wechat-pilot search "人工智能"

# 搜索并导出20篇，保存为JSON
wechat-pilot search "人工智能" -n 20 -f json
```

### 🔗 URL批量导出

```bash
# 导出单篇文章
wechat-pilot url https://mp.weixin.qq.com/s/xxxxx

# 批量导出多篇文章
wechat-pilot url URL1 URL2 URL3

# 指定账号标签用于归档
wechat-pilot url URL1 URL2 -a "我的收藏"
```

### 📄 输出格式说明

| 格式 | 说明 | 适用场景 |
|------|------|----------|
| **Markdown** (.md) | 保留标题层级、加粗、链接、图片、代码块 | 博客发布、笔记管理、Git仓库 |
| **HTML** (.html) | 独立完整网页，内联样式，可直接浏览 | 归档保存、本地阅读 |
| **JSON** (.json) | 结构化数据，包含标题、作者、日期、正文、图片列表 | 数据分析、二次开发 |
| **TXT** (.txt) | 纯文本，去除所有格式 | 全文搜索、快速预览 |

### ⚙️ 完整参数列表

```
通用参数 / Common Options:
  -f, --format      输出格式: markdown | html | json | txt (默认: markdown)
  -o, --output      输出目录 (默认: ./output)
  -w, --workers     并发下载数 (默认: 3)
  --no-images       跳过图片下载
  --no-dedup        禁用去重检查

account 命令额外参数:
  -n, --max-articles  最大导出文章数 (0=不限, 默认: 10)
  -p, --pages         搜索结果页数 (默认: 1)
```

---

## 💡 设计思路与迭代规划 / Design & Roadmap

### 🏗️ 设计理念

1. **极简主义**：只依赖 Python 标准库和少量成熟第三方库，拒绝臃肿
2. **终端优先**：CLI 界面，适合自动化脚本和 CI/CD 集成
3. **渐进增强**：核心功能零配置可用，高级功能按需开启

### 🔧 技术选型

| 组件 | 技术方案 | 原因 |
|------|----------|------|
| HTTP 客户端 | requests + urllib3 Retry | 成熟稳定，内置重试机制 |
| HTML 解析 | BeautifulSoup4 + lxml | 解析速度快，API 友好 |
| CLI 框架 | Click | Python 生态最成熟的 CLI 框架 |
| 终端美化 | Rich | 现代化进度条和表格展示 |
| 并发模型 | concurrent.futures | 标准库内置，无需额外依赖 |

### 🗺️ 后续迭代计划

- [ ] 🔄 支持断点续传，中断后可继续导出
- [ ] 📦 支持导出为 PDF 格式
- [ ] 🌐 支持 Docker 一键部署
- [ ] 📊 导出数据统计分析面板
- [ ] 🔐 支持 Cookie 认证访问受限文章
- [ ] 🌍 多语言搜索接口支持

---

## 📦 打包与部署 / Packaging & Deployment

### 从源码安装

```bash
git clone https://github.com/gitstq/WeChatArticle-Pilot.git
cd WeChatArticle-Pilot
pip install -e .

# 安装开发依赖
pip install -e ".[dev]"
```

### 运行测试

```bash
pytest tests/ -v
```

### 配置文件位置

| 文件 | 路径 | 说明 |
|------|------|------|
| 配置文件 | `~/.wechat-article-pilot/config.json` | 用户配置 |
| 历史记录 | `~/.wechat-article-pilot/history.json` | 导出历史 |

---

## 🤝 贡献指南 / Contributing

欢迎贡献代码、报告 Bug 或提出新功能建议！

1. **Fork** 本仓库
2. 创建特性分支：`git checkout -b feature/amazing-feature`
3. 提交更改：`git commit -m 'feat: add amazing feature'`
4. 推送分支：`git push origin feature/amazing-feature`
5. 提交 **Pull Request**

### 提交规范

遵循 Angular 提交规范：
- `feat:` 新增功能
- `fix:` 修复问题
- `docs:` 文档更新
- `refactor:` 代码重构
- `test:` 测试相关
- `chore:` 构建/工具相关

### Issue 反馈

请使用 [GitHub Issues](https://github.com/gitstq/WeChatArticle-Pilot/issues) 提交 Bug 报告或功能建议，请附上：
- 问题描述
- 复现步骤
- 期望行为
- 实际行为
- 环境信息（Python 版本、操作系统等）

---

## 📄 开源协议 / License

本项目基于 [MIT License](LICENSE) 开源。

```
MIT License

Copyright (c) 2025 gitstq

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction...
```

---

<p align="center">
  Made with ❤️ by <a href="https://github.com/gitstq">gitstq</a>
</p>
