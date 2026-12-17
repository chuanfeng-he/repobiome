# Contributing to `repobiome`

Thank you for helping grow `repobiome`!

## Core Design Principles

1. **Zero Runtime Bloat**: Keep runtime dependencies empty on Python 3.11+ (`tomli` is permitted solely as a `python_version < "3.11"` backport for `tomllib`).
2. **Privacy First**: Never persist or render raw Git author names, email addresses, commit messages, or absolute host paths in `RepoDNA`, JSON reports, terminal cards, or SVGs.
3. **GitHub-Safe Animated SVGs**: Generated SVGs must remain 100% self-contained XML + CSS `@keyframes` with zero `<script>` tags or external font/image requests so they animate inside GitHub `README.md` `<img>` tags.
4. **Strict Typing & Determinism**: All procedural artwork must be deterministically seeded via SHA-256 so identical repository DNA produces byte-for-byte reproducible SVGs.

## Local Development Workflow

```bash
python -m pip install -e ".[dev]"
ruff check src tests
mypy --strict --python-version 3.10 -p repobiome
pytest -v
```

## Regenerating Showcase Assets

```bash
repobiome --demo alchemist --theme nebula --svg assets/demo.svg --badge assets/badge.svg --quiet
repobiome --demo sentinel --theme forest --svg assets/theme-forest.svg --quiet
repobiome --demo chronomancer --theme cyber --svg assets/theme-cyber.svg --quiet
repobiome --demo polyglot --theme sakura --svg assets/theme-sakura.svg --quiet
```
