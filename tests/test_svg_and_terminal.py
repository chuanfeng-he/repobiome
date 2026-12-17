"""Tests for CSS-animated SVG terrarium generation and TrueColor terminal rendering."""

from __future__ import annotations

import xml.etree.ElementTree as ET
from dataclasses import replace

import pytest

from repobiome.dna import DEMO_ARCHETYPES, build_demo_dna
from repobiome.rpg import compute_rpg_profile
from repobiome.svg_terrarium import (
    THEME_NAMES,
    render_badge_svg,
    render_terrarium_svg,
)
from repobiome.terminal_art import render_terminal_terrarium


@pytest.mark.parametrize("theme", THEME_NAMES)
@pytest.mark.parametrize("archetype", DEMO_ARCHETYPES)
def test_svg_valid_xml_pure_css_animations(theme: str, archetype: str) -> None:
    """Verify every theme x archetype combination renders valid, script-free animated SVG."""
    dna = build_demo_dna(archetype)
    profile = compute_rpg_profile(dna)
    svg = render_terrarium_svg(dna, profile, theme=theme)

    assert "<script" not in svg.lower()
    assert "@keyframes canopySway" in svg
    assert "@keyframes floatGlow" in svg
    assert 'width="860"' in svg
    assert 'height="440"' in svg

    root = ET.fromstring(svg)
    assert root.tag.endswith("svg")


def test_svg_xml_escapes_special_characters_in_repo_name() -> None:
    """Verify untrusted repository names cannot inject arbitrary XML/script tags."""
    base_dna = build_demo_dna("alchemist")
    tricky_dna = replace(base_dna, repo_name='lab<script>&"quote"')

    svg = render_terrarium_svg(tricky_dna)
    badge = render_badge_svg(tricky_dna)

    assert "<script>" not in svg
    ET.fromstring(svg)
    ET.fromstring(badge)


def test_svg_deterministic_reproducibility() -> None:
    """Verify identical RepoDNA inputs always produce byte-for-byte identical SVGs."""
    dna = build_demo_dna("polyglot")
    first = render_terrarium_svg(dna, theme="cyber")
    second = render_terrarium_svg(dna, theme="cyber")
    assert first == second


def test_svg_unknown_theme_raises_value_error() -> None:
    """Verify invalid theme names raise a clear ValueError."""
    dna = build_demo_dna("alchemist")
    with pytest.raises(ValueError, match="Unknown theme"):
        render_terrarium_svg(dna, theme="volcano")


def test_terminal_terrarium_color_and_no_color_alignment(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Verify TrueColor mode emits ANSI RGB codes while NO_COLOR keeps exact box widths."""
    dna = build_demo_dna("sentinel")

    colored = render_terminal_terrarium(dna, no_color=False)
    assert "\x1b[38;2;" in colored

    plain = render_terminal_terrarium(dna, no_color=True)
    assert "\x1b[" not in plain
    lines = plain.splitlines()
    assert len(lines) == 16
    widths = {len(line) for line in lines}
    assert len(widths) == 1

    monkeypatch.setenv("NO_COLOR", "1")
    env_plain = render_terminal_terrarium(dna, no_color=None)
    assert "\x1b[" not in env_plain
