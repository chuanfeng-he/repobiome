"""TrueColor ANSI and Unicode terminal terrarium + RPG Soul Card renderer."""

from __future__ import annotations

import hashlib
import os
from collections.abc import Sequence

from repobiome.dna import SKY_PHASE_LABELS, LanguageStat, RepoDNA, SkyPhase
from repobiome.rpg import RPGProfile, compute_rpg_profile
from repobiome.svg_terrarium import THEMES, ThemePalette

_SPARK_CHARS = "▁▂▃▄▅▆▇█"


def _should_use_color(no_color: bool | None) -> bool:
    """Determine whether TrueColor ANSI escape codes should be emitted."""
    if no_color is True:
        return False
    if no_color is False:
        return True
    if "NO_COLOR" in os.environ:
        return False
    return os.environ.get("TERM", "").lower() != "dumb"


def _hex_to_rgb(hex_color: str) -> tuple[int, int, int]:
    """Parse a `#RRGGBB` hex string into an `(r, g, b)` integer tuple."""
    cleaned = hex_color.lstrip("#")
    if len(cleaned) != 6:
        return (148, 163, 184)
    return (
        int(cleaned[0:2], 16),
        int(cleaned[2:4], 16),
        int(cleaned[4:6], 16),
    )


def _fg(hex_color: str, text: str, color_on: bool, *, bold: bool = False) -> str:
    """Wrap `text` in a 24-bit TrueColor foreground sequence if enabled."""
    if not color_on or not text:
        return text
    r, g, b = _hex_to_rgb(hex_color)
    prefix = "\x1b[1;" if bold else "\x1b["
    return f"{prefix}38;2;{r};{g};{b}m{text}\x1b[0m"


def _dim(text: str, color_on: bool) -> str:
    """Wrap `text` in a subtle slate foreground if color is enabled."""
    return _fg("#64748b", text, color_on)


def _fit(text: str, width: int) -> str:
    """Truncate or right-pad plain ASCII/BMP text to exact `width` cells."""
    if len(text) > width:
        return text[: max(0, width - 1)] + "…" if width >= 2 else text[:width]
    return text.ljust(width)


def _sparkline_24h(histogram: Sequence[int]) -> str:
    """Render a 24-character Unicode sparkline from a 24-hour histogram."""
    if not histogram or max(histogram) <= 0:
        return "·" * 24
    peak = max(histogram)
    chars: list[str] = []
    for hour in range(24):
        val = histogram[hour] if hour < len(histogram) else 0
        if val <= 0:
            chars.append("·")
        else:
            idx = min(
                len(_SPARK_CHARS) - 1,
                round((val / peak) * (len(_SPARK_CHARS) - 1)),
            )
            chars.append(_SPARK_CHARS[idx])
    return "".join(chars)


def _pick_canopy_colors(
    languages: Sequence[LanguageStat],
    count: int,
    fallback: str,
) -> list[str]:
    """Build a deterministic list of hex colors proportional to language shares."""
    if count <= 0:
        return []
    if not languages:
        return [fallback] * count
    top = list(languages[:5])
    total = sum(lang.loc for lang in top) or 1
    colors: list[str] = []
    for lang in top:
        slots = max(1, round((lang.loc / total) * count))
        colors.extend([lang.color] * slots)
    while len(colors) < count:
        colors.append(top[0].color)
    return colors[:count]


def _sky_glyph(phase: SkyPhase) -> str:
    if phase == "midnight_nebula":
        return "☾"
    if phase == "dawn_aurora":
        return "☼"
    if phase == "solar_canopy":
        return "☀"
    return "◐"


def _build_bonsai_canvas(
    dna: RepoDNA,
    palette: ThemePalette,
    color_on: bool,
) -> list[str]:
    """Build 14 inner rows (each 28 visible columns) of procedural terminal bonsai art."""
    width = 28
    digest = hashlib.sha256(dna.dna_seed.encode("utf-8")).digest()
    glyphs = ("✿", "❀", "✦", "❖", "●")
    g0 = glyphs[digest[0] % len(glyphs)]
    g1 = glyphs[digest[1] % len(glyphs)]
    g2 = glyphs[digest[2] % len(glyphs)]

    sky_icon = _sky_glyph(dna.git.sky_phase)
    # Plain 28-char templates (exact length 28) before coloring tokens.
    canopy_templates = [
        f"  ·   ✦       {sky_icon}        ·    ",
        f"      ·   ╭──{g0}──╮   ✦       ",
        f"   ✦    ╭─┤ {g1} {g0} ├─╮     ·   ",
        f"      ╭─┤ {g0} ❖ {g2} {g1} ├─╮       ",
        f"    ╭─┤ {g2} {g1} ✿ ❀ {g0} {g2} ├─╮  ✦  ",
        f"    ╰─┬─┤ {g0} ╲│╱ {g1} ├─┬─╯     ",
        "      · ╰───╲║╱───╯   ·     ",
        "             ║║             ",
        "           ╭─╨╨─╮           ",
        "═══════════╧════╧═══════════",
    ]

    # Subterranean root rows scale dynamically with test_to_source_ratio!
    ratio = dna.test_to_source_ratio
    if ratio >= 0.45:
        root_templates = [
            "       ╭───╱─┼─╲───╮        ",
            "     ╭─┴─╮╱  │  ╲╭─┴─╮      ",
            "     ·  ✦   ╱ ╲   ✦  ·      ",
        ]
    elif ratio >= 0.15:
        root_templates = [
            "         ╭─╱─┼─╲─╮          ",
            "        ╱   │   ╲          ",
            "            · ✦             ",
        ]
    else:
        root_templates = [
            "            ╷ ╷             ",
            "                            ",
            "                            ",
        ]

    dep_tag = "0-DEP" if dna.is_zero_dep else f"{dna.dependency_count}DEP"
    hud_plain = _fit(
        f" {dna.total_loc} LOC · {dna.total_files}F · {dep_tag}",
        width,
    )

    all_plain = [*canopy_templates, *root_templates, hud_plain]
    foliage_colors = _pick_canopy_colors(dna.languages, 24, palette.accent)
    color_cursor = 0

    rendered_rows: list[str] = []
    for row_idx, plain_row in enumerate(all_plain):
        exact = plain_row[:width].ljust(width)
        if not color_on:
            rendered_rows.append(exact)
            continue

        if row_idx == len(all_plain) - 1:
            rendered_rows.append(_fg(palette.text_muted, exact, color_on))
            continue

        if row_idx == 9:
            rendered_rows.append(_fg(palette.accent, exact, color_on))
            continue

        if row_idx >= 10:
            rendered_rows.append(_fg(palette.root_glow, exact, color_on))
            continue

        styled_chars: list[str] = []
        for ch in exact:
            if ch in ("✿", "❀", "❖", "●", "╭", "╮", "├", "┤", "─", "┬", "╰", "╯"):
                col = foliage_colors[color_cursor % len(foliage_colors)]
                color_cursor += 1
                styled_chars.append(_fg(col, ch, color_on, bold=ch in ("✿", "❀", "❖")))
            elif ch in ("║", "╨", "╲", "╱", "│"):
                styled_chars.append(_fg(palette.trunk_light, ch, color_on))
            elif ch in ("☾", "☼", "☀", "◐", "✦"):
                styled_chars.append(_fg(palette.accent_secondary, ch, color_on, bold=True))
            elif ch == "·":
                styled_chars.append(_dim(ch, color_on))
            else:
                styled_chars.append(ch)
        rendered_rows.append("".join(styled_chars))

    return rendered_rows


def _build_soul_card_rows(
    dna: RepoDNA,
    soul: RPGProfile,
    palette: ThemePalette,
    color_on: bool,
) -> list[str]:
    """Build 14 inner rows (each 46 visible columns) of the RPG Codebase Soul Card."""
    width = 46
    rows: list[str] = []

    # Row 0: Repo title + Level/Rarity
    lvl_tag = f"LV.{soul.soul_level:02d} {soul.rarity}"
    name_budget = max(10, width - len(lvl_tag) - 1)
    left_name = _fit(dna.repo_name, name_budget)
    row0 = (
        _fg(palette.text_primary, left_name, color_on, bold=True)
        + " "
        + _fg(palette.accent, lvl_tag, color_on, bold=True)
    )
    rows.append(row0)

    # Row 1: Species & Archetype title
    title_plain = _fit(f"✦ {soul.full_title}", width)
    rows.append(_fg(palette.accent_secondary, title_plain, color_on))

    # Row 2: Divider
    rows.append(_dim("─" * width, color_on))

    # Rows 3..7: 5 RPG attribute progress bars (width = 11 + 1 + 20 + 1 + 2 + 11 = 46)
    bar_colors = ("#38bdf8", "#34d399", "#a78bfa", "#f472b6", "#fbbf24")
    bar_len = 26
    for idx, (label, score) in enumerate(soul.attributes.as_pairs()):
        lbl_cell = _fit(label, 11)
        filled = max(1, round((score / 99.0) * bar_len)) if score > 0 else 0
        empty = bar_len - filled
        bar_col = bar_colors[idx % len(bar_colors)]
        bar_str = _fg(bar_col, "█" * filled, color_on) + _dim("░" * empty, color_on)
        score_str = _fg(palette.text_primary, f"{score:02d}", color_on, bold=True)
        # 11 + 2 + 26 + 2 + 2 + 3 = 46 exact visible columns
        rows.append(f"{lbl_cell}  {bar_str}  {score_str}   ")

    # Row 8: Divider
    rows.append(_dim("─" * width, color_on))

    # Row 9: Top languages summary
    if dna.languages:
        parts_plain: list[str] = []
        parts_styled: list[str] = []
        used = 0
        for lang in dna.languages[:3]:
            chunk = f"● {lang.name} {round(lang.share * 100)}%"
            sep = "  " if parts_plain else ""
            if used + len(sep) + len(chunk) > width:
                break
            parts_plain.append(sep + chunk)
            parts_styled.append(
                sep
                + _fg(lang.color, "●", color_on)
                + " "
                + _fg(palette.text_primary, f"{lang.name} {round(lang.share * 100)}%", color_on)
            )
            used += len(sep) + len(chunk)
        pad = " " * max(0, width - used)
        rows.append("".join(parts_styled) + pad)
    else:
        rows.append(_dim(_fit("Dormant biome (0 tracked files)", width), color_on))

    # Row 10: Sky phase & commit summary
    sky_name = SKY_PHASE_LABELS[dna.git.sky_phase]
    git_tag = (
        f"{dna.git.total_commits} commits · {dna.git.contributors_count} souls"
        if dna.git.is_git_repo
        else "local snapshot"
    )
    sky_line = _fit(f"Sky: {sky_name} ({git_tag})", width)
    rows.append(_fg(palette.text_muted, sky_line, color_on))

    # Row 11: 24h circadian sparkline (exact 46 cols: "24h [" + 24 + "]  Test/Src: " + 7)
    spark = _sparkline_24h(dna.git.circadian_histogram)
    ratio_pct = f"{min(999, round(dna.test_to_source_ratio * 100)):3d}%"
    prefix_11 = "24h ["
    mid_11 = "]  Tests:"
    suffix_11 = f" {ratio_pct}"
    rem_11 = max(0, width - (len(prefix_11) + 24 + len(mid_11) + len(suffix_11)))
    rows.append(
        _dim(prefix_11, color_on)
        + _fg(palette.accent, spark, color_on)
        + _dim(mid_11, color_on)
        + _fg(palette.root_glow, suffix_11, color_on, bold=True)
        + (" " * rem_11)
    )

    # Rows 12..13: Unlocked achievements (up to 4 badges across 2 lines)
    badges = [b.title for b in soul.achievements[:4]]
    line_a = "  ".join(f"✦ {title}" for title in badges[:2])
    line_b = "  ".join(f"✦ {title}" for title in badges[2:4])
    rows.append(_fg(palette.accent, _fit(line_a, width), color_on))
    rows.append(_fg(palette.accent, _fit(line_b, width), color_on))

    return rows


def render_terminal_terrarium(
    dna: RepoDNA,
    profile: RPGProfile | None = None,
    *,
    theme: str = "nebula",
    no_color: bool | None = None,
) -> str:
    """Render a side-by-side TrueColor Unicode Terrarium and RPG Soul Card."""
    theme_key = theme.strip().lower()
    palette = THEMES.get(theme_key, THEMES["nebula"])
    soul = profile if profile is not None else compute_rpg_profile(dna)
    color_on = _should_use_color(no_color)

    left_rows = _build_bonsai_canvas(dna, palette, color_on)
    right_rows = _build_soul_card_rows(dna, soul, palette, color_on)

    left_w = 28
    right_w = 46
    b_col = palette.panel_stroke

    def border(ch: str) -> str:
        return _fg(b_col, ch, color_on)

    top_line = (
        border(f"╭─ TERRARIUM {'─' * (left_w - 11)}─╮")
        + "  "
        + border(f"╭─ CODEBASE SOUL CARD {'─' * (right_w - 20)}─╮")
    )
    bottom_line = (
        border(f"╰─{'─' * left_w}─╯")
        + "  "
        + border(f"╰─{'─' * right_w}─╯")
    )

    lines = [top_line]
    row_count = max(len(left_rows), len(right_rows))
    for idx in range(row_count):
        l_cell = left_rows[idx] if idx < len(left_rows) else (" " * left_w)
        r_cell = right_rows[idx] if idx < len(right_rows) else (" " * right_w)
        lines.append(
            f"{border('│')} {l_cell} {border('│')}  {border('│')} {r_cell} {border('│')}"
        )
    lines.append(bottom_line)
    return "\n".join(lines)
