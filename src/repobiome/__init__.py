"""repobiome — Living CSS-animated SVG terrariums & RPG Soul Cards from Git DNA."""

from __future__ import annotations

__version__ = "0.1.0"

from repobiome.dna import (
    DEMO_ARCHETYPES,
    SKY_PHASE_LABELS,
    GitTelemetry,
    LanguageStat,
    RepoDNA,
    SkyPhase,
    build_demo_dna,
    classify_sky_phase,
    extract_repo_dna,
)
from repobiome.rpg import (
    Achievement,
    RPGAttributes,
    RPGProfile,
    compute_rpg_profile,
)
from repobiome.svg_terrarium import (
    THEME_NAMES,
    THEMES,
    ThemePalette,
    render_badge_svg,
    render_terrarium_svg,
)
from repobiome.terminal_art import render_terminal_terrarium

__all__ = [
    "Achievement",
    "DEMO_ARCHETYPES",
    "GitTelemetry",
    "LanguageStat",
    "RPGAttributes",
    "RPGProfile",
    "RepoDNA",
    "SKY_PHASE_LABELS",
    "SkyPhase",
    "THEMES",
    "THEME_NAMES",
    "ThemePalette",
    "__version__",
    "build_demo_dna",
    "classify_sky_phase",
    "compute_rpg_profile",
    "extract_repo_dna",
    "render_badge_svg",
    "render_terminal_terrarium",
    "render_terrarium_svg",
]
