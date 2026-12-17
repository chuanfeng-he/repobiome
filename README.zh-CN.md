<div align="center">

# 🌿 repobiome

**从任意 Git 代码仓库的真实基因（DNA）生长出一座纯 CSS 动画驱动的微景观生态瓶（SVG Terrarium）与 RPG 代码灵魂卡 —— 100% 离线运行，零外部运行时依赖。**

[![CI](https://github.com/chuanfeng-he/repobiome/actions/workflows/ci.yml/badge.svg)](https://github.com/chuanfeng-he/repobiome/actions/workflows/ci.yml)
[![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-38bdf8.svg)](https://www.python.org/)
[![Zero Dependencies](https://img.shields.io/badge/dependencies-0-34d399.svg)](#隐私安全与零依赖设计)
[![License: MIT](https://img.shields.io/badge/license-MIT-a78bfa.svg)](LICENSE)
![Soul Badge](assets/badge.svg)

**[English](README.md) · [简体中文](README.zh-CN.md)**

<br />

<img src="assets/demo.svg" width="860" alt="repobiome 纯 CSS 动画 SVG 代码微景观与 RPG 灵魂卡" />

*上方随风摇曳的分形枝干、按语言比例绽放的发光花簇、地下测试共生根系、闪烁星空与萤火虫全部由 `repobiome` 通过纯内联 CSS `@keyframes` 程序化生成（零 `<script>` 标签，在 GitHub `README.md` 中原生实时播放动画！）。*

</div>

---

## ✨ 为什么选择 `repobiome`？

冰冷的徽章和代码行数统计表无法传达一个代码库的**生命力与工程气质**。`repobiome` 在本地毫秒级提取仓库的结构与时间节律 DNA，为你生成：

1. **会呼吸的 `860×440` 纯 CSS 动画 SVG 玻璃生态瓶**：
   - **真实语言比例花冠**：递归贝塞尔分形树枝按照仓库中 25+ 种编程语言的真实代码行数比例绽放对应色彩的生物发光花叶。
   - **地下测试共生根系**：土壤下方的荧光菌丝根网与营养节点随 `测试代码 / 业务源码` 行数比动态向深处延展——测试越扎实，根系越繁茂明亮。
   - **昼夜节律天穹（Circadian Sky）**：统计 24 小时提交时间分布，将生态瓶天穹演化为 **午夜星云（Midnight Nebula）**、**破晓极光（Dawn Aurora）**、**烈日林冠（Solar Canopy）** 或 **暮光余烬（Twilight Ember）**。
   - **100% 确定性生成 & GitHub 原生兼容**：基于 SHA-256 哈希种子复现，纯 XML + CSS `@keyframes`（支持 `prefers-reduced-motion`，零 JavaScript、零外部网络请求）。
2. **RPG 代码灵魂卡（Codebase Soul Card）**：
   - 计算五维 `0–99` 核心属性（**Vitality 活力**、**Symbiosis 共生**、**Purity 纯净**、**Arcana 奥术**、**Resilience 韧性**）、灵魂等级（`LV.01–99`）、稀有度品阶、专属物种与职业头衔（如 *Zero-Dep Alchemist*、*Test-Forged Sentinel*、*Midnight Chronomancer*、*Polyglot Weaver*）以及已解锁成就徽章。
3. **终端真彩色微景观（TrueColor Terminal Terrarium）**：
   - 在任意目录运行 `uvx repobiome`，即可在终端并排渲染出 24-bit 彩色 Unicode 盆景与 RPG 属性面板（完整兼容 `NO_COLOR`）。

---

## 🚀 一行命令快速开始

使用 [`uv`](https://docs.astral.sh/uv/) 或 `pipx` 无需全局安装即可秒级体验：

```bash
# 在终端直接打印当前仓库的微景观盆景与 RPG 灵魂卡
uvx repobiome

# 导出可嵌入 GitHub README 的动态 SVG 生态瓶与迷你徽章
uvx repobiome . --svg assets/biome.svg --badge assets/badge.svg --theme nebula

# 无需仓库，立即预览内置的经典职业生态瓶
uvx repobiome --demo chronomancer --theme cyber
```

也可以使用 `pip` 安装：

```bash
pip install repobiome
repobiome . --svg biome.svg
```

---

## 🎨 四大视觉主题与职业画廊

通过 `--theme nebula | forest | cyber | sakura` 一键切换微景观色盘：

| **`--theme nebula`** (*Zero-Dep Alchemist*) | **`--theme forest`** (*Test-Forged Sentinel*) |
| :---: | :---: |
| <img src="assets/demo.svg" width="420" alt="Nebula 主题生态瓶" /> | <img src="assets/theme-forest.svg" width="420" alt="Forest 主题生态瓶" /> |
| **`--theme cyber`** (*Midnight Chronomancer*) | **`--theme sakura`** (*Polyglot Weaver*) |
| <img src="assets/theme-cyber.svg" width="420" alt="Cyber 主题生态瓶" /> | <img src="assets/theme-sakura.svg" width="420" alt="Sakura 主题生态瓶" /> |

---

## 🤖 使用 GitHub Actions 自动更新 `README.md`

在项目或个人主页 `README.md` 中插入 `<img src="assets/biome.svg" width="860" alt="Codebase Terrarium" />`，并添加 `.github/workflows/repobiome.yml`，即可在每次推送代码时自动演进你的生态瓶：

```yaml
name: Grow RepoBiome Terrarium

on:
  push:
    branches: ["main"]
  workflow_dispatch:

permissions:
  contents: write

jobs:
  terrarium:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
        with:
          fetch-depth: 0

      - name: Grow living SVG terrarium
        uses: chuanfeng-he/repobiome@v0.1.0
        with:
          svg: assets/biome.svg
          badge: assets/badge.svg
          theme: nebula

      - name: Commit updated biome SVG
        run: |
          if [ -n "$(git status --porcelain assets/biome.svg assets/badge.svg)" ]; then
            git config user.name "github-actions[bot]"
            git config user.email "41898282+github-actions[bot]@users.noreply.github.com"
            git add assets/biome.svg assets/badge.svg
            git commit -m "chore(biome): refresh living codebase terrarium"
            git push
          fi
```

---

## 🧬 RPG 属性机制与植物形态映射

| RPG 属性 | 仓库实测信号来源 | 生态瓶视觉映射 |
| :--- | :--- | :--- |
| **Vitality（活力）** | 历史提交总量、近 30 天活跃脉冲天数与代码体量 | 树干高度、冠幅丰满度与 30 天脉搏折线 |
| **Symbiosis（共生）** | 测试代码与源码行数比（`tests/`、`test_*`）及文档丰富度 | 地下荧光根系的深度、分叉密度与脉动营养节点 |
| **Purity（纯净）** | 零/低运行时依赖数量（自动解析 `pyproject.toml`、`package.json`、`Cargo.toml`、`go.mod`）与模块整洁度 | 解锁 *Zero-Dep Alchemist* 职业与 `Zero-Dep Purist` 成就 |
| **Arcana（奥术）** | 目录架构深度、独立模块数量与多语言协同度 | 递归分形树枝层级与多色花簇交织比例 |
| **Resilience（韧性）** | 测试防线规模、跨天持续工程投入与工程清单完备度 | 综合决定灵魂等级（`LV.01–99`）与稀有度（`UNCOMMON` → `MYTHIC`） |

---

## 🔒 隐私安全与零依赖设计

- **零外部运行时依赖**：在 Python 3.11+ 上完全基于标准库构建（仅在 Python 3.10 下按条件引入标准库 `tomllib` 的轻量回移植包 `tomli`）。
- **零个人信息（PII）泄露**：扫描 `.git` 历史时，提交者标识仅在内存中进行单向 SHA-256 哈希以统计匿名贡献者人数并立即丢弃。作者姓名、邮箱、提交说明以及宿主机本地路径**绝不会**出现在生成的 SVG、JSON 报告或终端卡片中。
- **100% 离线运行**：无任何遥测请求、无外部字体或脚本依赖。

---

## 📄 开源协议

本项目基于 [MIT License](LICENSE) 开源发布。
