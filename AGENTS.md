# AGENTS.md — `repobiome` Engineering Guide

## Overview

`repobiome` is a zero-dependency Python (`>=3.10`) CLI and library that extracts privacy-safe structural and temporal DNA from a Git repository to render a CSS-animated `860x440` SVG terrarium, compact SVG badge, JSON report, and TrueColor terminal RPG Codebase Soul Card.

## Architecture

- `pyproject.toml`: Package metadata, entry point (`repobiome = "repobiome.cli:main"`), Ruff, Mypy, and Pytest settings.
- `src/repobiome/dna.py`: Codebase walker, 25+ language breakdown, manifest dependency counter, and anonymous aggregate Git telemetry (`extract_repo_dna`, `build_demo_dna`).
- `src/repobiome/rpg.py`: Deterministic 5-attribute RPG Soul Profile, species/archetype classifier, and achievement engine (`compute_rpg_profile`).
- `src/repobiome/svg_terrarium.py`: SHA-256 seeded recursive vector botanical engine with pure CSS `@keyframes` animations (`render_terrarium_svg`, `render_badge_svg`).
- `src/repobiome/terminal_art.py`: TrueColor ANSI and Unicode box-drawing terminal terrarium renderer (`render_terminal_terrarium`, `NO_COLOR` compliant).
- `src/repobiome/cli.py`: CLI argument parser and atomic output writer (`main`).
- `action.yml`: Composite GitHub Action for automated `README.md` SVG updates.
- `tests/`: Unit and integration test suites (`tests/test_dna.py`, `tests/test_rpg.py`, `tests/test_svg_and_terminal.py`, `tests/test_cli.py`).

## Verification Commands

```bash
ruff check src tests
mypy --strict --python-version 3.10 -p repobiome
pytest -v
```

## Non-Negotiable Invariants

1. **Zero Runtime Dependencies**: Keep `pyproject.toml` free of third-party runtime packages on Python 3.11+ (`tomli` backport only for Python `<3.11`).
2. **Strict Privacy**: Never store or output Git author names, emails, commit messages, or absolute host paths in `RepoDNA`, JSON, terminal output, or SVGs.
3. **GitHub-Compatible SVGs**: Never emit `<script>` tags or external URLs inside generated SVGs; use pure XML and inline CSS `@keyframes` with `html.escape` on all dynamic strings.
