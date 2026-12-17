<div align="center">

# 🌿 repobiome

**Grow a living, CSS-animated SVG terrarium and RPG Codebase Soul Card from any Git repository's real DNA — 100% offline, zero dependencies.**

[![CI](https://github.com/chuanfeng-he/repobiome/actions/workflows/ci.yml/badge.svg)](https://github.com/chuanfeng-he/repobiome/actions/workflows/ci.yml)
[![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-38bdf8.svg)](https://www.python.org/)
[![Zero Dependencies](https://img.shields.io/badge/dependencies-0-34d399.svg)](#privacy--zero-dependency-design)
[![License: MIT](https://img.shields.io/badge/license-MIT-a78bfa.svg)](LICENSE)
![Soul Badge](assets/badge.svg)

**[English](README.md) · [简体中文](README.zh-CN.md)**

<br />

<img src="assets/demo.svg" width="860" alt="repobiome live CSS-animated SVG terrarium and RPG Codebase Soul Card" />

*Every swaying branch, language-colored blossom, subterranean test root, twinkling star, and RPG stat above was procedurally grown by `repobiome` using pure inline CSS `@keyframes` (zero JavaScript — animates natively inside GitHub `README.md`!).*

</div>

---

## ✨ Why `repobiome`?

Static shields and lines-of-code tables don't capture the **living character** of a codebase. `repobiome` reads your repository's real structural and temporal DNA offline in milliseconds and grows:

1. **A Living CSS-Animated `860×440` SVG Terrarium**:
   - **Language-Proportional Canopy**: Recursive Bezier branches bloom with bioluminescent foliage colored in exact proportion to your repository's 25+ detected languages.
   - **Test-Symbiosis Root Network**: Subterranean mycelial roots and pulsing nutrient nodes grow deeper and brighter as your `test / source` LOC ratio increases.
   - **Circadian Biome Sky**: Your 24-hour Git commit rhythm shapes the celestial sky into **Midnight Nebula** (`22:00–04:59`), **Dawn Aurora** (`05:00–10:59`), **Solar Canopy** (`11:00–17:59`), or **Twilight Ember** (`18:00–21:59`).
   - **100% Deterministic & GitHub-Safe**: Seeded with SHA-256 and animated exclusively via CSS `@keyframes` (`prefers-reduced-motion` aware, zero `<script>` tags, zero external network assets).
2. **An RPG Codebase Soul Card**:
   - Computes 5 normalized `0–99` attributes (**Vitality**, **Symbiosis**, **Purity**, **Arcana**, **Resilience**), overall **Soul Level (`LV.01–99`)**, **Rarity Tier**, an evocative **Species & RPG Archetype** (*Bioluminescent Mycelium · Zero-Dep Alchemist*, *Ironwood Sequoia · Test-Forged Sentinel*, *Astral Bonsai · Midnight Chronomancer*, *Coral Reef · Polyglot Weaver*), and unlocked **Achievement Badges**.
3. **Instant TrueColor Terminal Bonsai**:
   - Run `uvx repobiome` inside any project directory to print a crisp side-by-side Unicode bonsai terrarium and RPG Soul Card right in your terminal (`NO_COLOR` compliant).

---

## 🚀 1-Line Quickstart

Run instantly without installing anything permanently via [`uv`](https://docs.astral.sh/uv/) or `pipx`:

```bash
# Print TrueColor terminal terrarium + RPG Soul Card for the current repo
uvx repobiome

# Export a live CSS-animated SVG terrarium and compact README Soul Badge
uvx repobiome . --svg assets/biome.svg --badge assets/badge.svg --theme nebula

# Preview showcase RPG archetypes instantly without a repo
uvx repobiome --demo chronomancer --theme cyber
```

Or install with `pip`:

```bash
pip install repobiome
repobiome . --svg biome.svg
```

### Terminal Output Preview

```text
╭─ TERRARIUM ──────────────────╮  ╭─ CODEBASE SOUL CARD ───────────────────────────╮
│   ·   ✦       ◐        ·     │  │ repobiome                         LV.98 MYTHIC │
│       ·   ╭──✿──╮   ✦        │  │ ✦ Bioluminescent Mycelium · Zero-Dep Alchemist │
│    ✦    ╭─┤ ✿ ✿ ├─╮     ·    │  │ ────────────────────────────────────────────── │
│       ╭─┤ ✿ ❖ ● ✿ ├─╮        │  │ Vitality     █████████████████████████░  95    │
│     ╭─┤ ● ✿ ✿ ❀ ✿ ● ├─╮  ✦   │  │ Symbiosis    ███████████████████████░░░  86    │
│     ╰─┬─┤ ✿ ╲│╱ ✿ ├─┬─╯      │  │ Purity       ██████████████████████████  99    │
│       · ╰───╲║╱───╯   ·      │  │ Arcana       █████████████████████░░░░░  79    │
│              ║║              │  │ Resilience   ███████████████████████░░░  89    │
│            ╭─╨╨─╮            │  │ ────────────────────────────────────────────── │
│ ═══════════╧════╧═══════════ │  │ ● Python 79%  ● Markdown 14%  ● Config 5%      │
│        ╭───╱─┼─╲───╮         │  │ Sky: Twilight Ember (148 commits · 4 souls)    │
│      ╭─┴─╮╱  │  ╲╭─┴─╮       │  │ 24h [▂▂▁▁·▁▂▂▃▃▄▄▃▄▅▅▄▃▅▆▇█▇▄]  Tests:  51%    │
│      ·  ✦   ╱ ╲   ✦  ·       │  │ ✦ Zero-Dep Purist  ✦ Deep Roots (Tests)        │
│  2335 LOC · 19F · 0-DEP      │  │ ✦ Twilight Anvil  ✦ Lorekeeper                 │
╰──────────────────────────────╯  ╰────────────────────────────────────────────────╯
```

---

## 🎨 Visual Theme & Archetype Gallery

Switch palettes effortlessly with `--theme nebula | forest | cyber | sakura`:

| **`--theme nebula`** (*Zero-Dep Alchemist*) | **`--theme forest`** (*Test-Forged Sentinel*) |
| :---: | :---: |
| <img src="assets/demo.svg" width="420" alt="Nebula theme terrarium" /> | <img src="assets/theme-forest.svg" width="420" alt="Forest theme terrarium" /> |
| **`--theme cyber`** (*Midnight Chronomancer*) | **`--theme sakura`** (*Polyglot Weaver*) |
| <img src="assets/theme-cyber.svg" width="420" alt="Cyber theme terrarium" /> | <img src="assets/theme-sakura.svg" width="420" alt="Sakura theme terrarium" /> |

---

## 🤖 Auto-Update Your `README.md` with GitHub Actions

Embed `<img src="assets/biome.svg" width="860" alt="Codebase Terrarium" />` in your project or profile `README.md`, then drop `.github/workflows/repobiome.yml` into your repository so your terrarium evolves automatically on every push:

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

## 🧬 RPG Soul Mechanics & Botanical Mapping

| RPG Attribute | Empirical Repository Signals | Visual Effect in Terrarium |
| :--- | :--- | :--- |
| **Vitality** (`0–99`) | Commit history volume, 30-day active pulse days, and living LOC scale | Canopy height, lushness, and 30-day momentum sparkline |
| **Symbiosis** (`0–99`) | Test-to-source LOC ratio (`tests/` & `test_*`) + Markdown documentation | Depth, strand density, and pulsing nutrient nodes of underground roots |
| **Purity** (`0–99`) | Zero/low runtime dependency count (`pyproject.toml`, `package.json`, `Cargo.toml`, `go.mod`) & clean module ergonomics | Unlocks *Zero-Dep Alchemist* class & `Zero-Dep Purist` badge |
| **Arcana** (`0–99`) | Directory tree depth, distinct module count, and multi-language synergy | Recursive fractal branching tiers and intermingled blossom palette |
| **Resilience** (`0–99`) | Automated test volume, multi-day engineering consistency, and manifest maturity | Overall Soul Level (`LV.01–99`) and Rarity Tier (`UNCOMMON` → `MYTHIC`) |

### Circadian Sky Phases

- 🌙 **Midnight Nebula (`22:00–04:59`)**: Crescent moon, dense twinkling starfield, and violet-cyan nebula halo.
- 🌅 **Dawn Aurora (`05:00–10:59`)**: Shimmering aurora ribbons above a rising morning orb.
- ☀️ **Solar Canopy (`11:00–17:59`)**: Radiant golden solar corona rings and warm daylight canopy glow.
- 🔥 **Twilight Ember (`18:00–21:59`)**: Binary dusk sun and amber-magenta horizon embers.

---

## 🛠️ CLI Reference & Python API

```text
usage: repobiome [-h] [--svg OUTPUT.svg] [--badge BADGE.svg] [--json OUTPUT.json]
                 [--theme {nebula,forest,cyber,sakura}] [--seed TEXT] [--name NAME]
                 [--demo {alchemist,sentinel,chronomancer,polyglot}]
                 [--no-color] [-q] [-V]
                 [path]
```

You can also embed `repobiome` directly in Python (`>=3.10`, strictly typed with `py.typed`):

```python
from repobiome import compute_rpg_profile, extract_repo_dna, render_terrarium_svg

dna = extract_repo_dna(".")
profile = compute_rpg_profile(dna)
svg_markup = render_terrarium_svg(dna, profile, theme="cyber")
```

---

## 🔒 Privacy & Zero-Dependency Design

- **Zero External Runtime Dependencies**: Built purely on the Python standard library (`tomli` is included solely as a conditional backport for Python `3.10` where stdlib `tomllib` is not yet built in).
- **Zero PII Leakage**: Git author identifiers are one-way SHA-256 hashed in memory solely to count anonymous contributors and immediately discarded. Author names, email addresses, commit messages, and local workstation paths are **never** written to SVGs, JSON exports, or terminal cards.
- **100% Offline**: No telemetry, no external fonts, no CDN scripts.

---

## 📄 License

Released under the [MIT License](LICENSE).
