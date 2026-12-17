"""Allow `python -m repobiome` execution."""

from __future__ import annotations

from repobiome.cli import main

if __name__ == "__main__":
    raise SystemExit(main())
