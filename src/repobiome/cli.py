"""Command-line interface for repobiome."""

from __future__ import annotations

import argparse
import json
import sys
from collections.abc import Sequence
from dataclasses import replace
from pathlib import Path

from repobiome import __version__
from repobiome.dna import DEMO_ARCHETYPES, build_demo_dna, extract_repo_dna
from repobiome.rpg import compute_rpg_profile
from repobiome.svg_terrarium import THEME_NAMES, render_badge_svg, render_terrarium_svg
from repobiome.terminal_art import render_terminal_terrarium


def build_parser() -> argparse.ArgumentParser:
    """Create the argument parser for the `repobiome` CLI."""
    parser = argparse.ArgumentParser(
        prog="repobiome",
        description=(
            "Grow a living, CSS-animated SVG terrarium and RPG Codebase Soul Card "
            "from any Git repository's real DNA — 100% offline, zero dependencies."
        ),
    )
    parser.add_argument(
        "path",
        nargs="?",
        default=".",
        help="Path to the target repository directory (default: current directory).",
    )
    parser.add_argument(
        "--svg",
        metavar="OUTPUT.svg",
        help="Write the 860x440 CSS-animated SVG terrarium & Soul Card to this path.",
    )
    parser.add_argument(
        "--badge",
        metavar="BADGE.svg",
        help="Write a compact shields-style SVG Soul Badge to this path.",
    )
    parser.add_argument(
        "--json",
        dest="json_out",
        metavar="OUTPUT.json",
        help="Write privacy-safe DNA + RPG Soul Profile JSON report ('-' for stdout).",
    )
    parser.add_argument(
        "--theme",
        choices=THEME_NAMES,
        default="nebula",
        help="Visual biome color palette (default: nebula).",
    )
    parser.add_argument(
        "--seed",
        metavar="TEXT",
        help="Override deterministic visual genome seed.",
    )
    parser.add_argument(
        "--name",
        metavar="NAME",
        help="Override the repository display name shown on the Soul Card.",
    )
    parser.add_argument(
        "--demo",
        choices=DEMO_ARCHETYPES,
        help="Preview a built-in showcase biome archetype instead of scanning disk.",
    )
    parser.add_argument(
        "--no-color",
        action="store_true",
        help="Disable TrueColor ANSI sequences in terminal output.",
    )
    parser.add_argument(
        "-q",
        "--quiet",
        action="store_true",
        help="Suppress terminal terrarium display (useful in CI workflows).",
    )
    parser.add_argument(
        "-V",
        "--version",
        action="version",
        version=f"%(prog)s {__version__}",
    )
    return parser


def _write_text_atomic(target: Path, content: str) -> None:
    """Ensure parent directory exists and write UTF-8 text cleanly."""
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(content, encoding="utf-8")


def main(argv: Sequence[str] | None = None) -> int:
    """Run the `repobiome` CLI and return an exit status code."""
    parser = build_parser()
    args = parser.parse_args(list(argv) if argv is not None else None)

    try:
        if args.demo:
            dna = build_demo_dna(args.demo, seed_override=args.seed)
            if args.name:
                dna = replace(dna, repo_name=args.name.strip())
        else:
            dna = extract_repo_dna(
                args.path,
                repo_name=args.name,
                seed_override=args.seed,
            )
    except (FileNotFoundError, NotADirectoryError, ValueError) as exc:
        print(f"repobiome: error: {exc}", file=sys.stderr)
        return 2

    profile = compute_rpg_profile(dna)

    if args.svg:
        svg_text = render_terrarium_svg(dna, profile, theme=args.theme)
        _write_text_atomic(Path(args.svg), svg_text)

    if args.badge:
        badge_text = render_badge_svg(dna, profile, theme=args.theme)
        _write_text_atomic(Path(args.badge), badge_text)

    json_to_stdout = args.json_out == "-"
    if args.json_out:
        payload = {
            "version": __version__,
            "theme": args.theme,
            "dna": dna.to_dict(),
            "rpg": profile.to_dict(),
        }
        serialized = json.dumps(payload, indent=2) + "\n"
        if json_to_stdout:
            sys.stdout.write(serialized)
        else:
            _write_text_atomic(Path(args.json_out), serialized)

    if not args.quiet and not json_to_stdout:
        no_color_flag: bool | None = True if args.no_color else None
        art = render_terminal_terrarium(
            dna,
            profile,
            theme=args.theme,
            no_color=no_color_flag,
        )
        print(art)

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
