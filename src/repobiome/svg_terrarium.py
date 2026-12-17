"""Procedural CSS-animated SVG terrarium and RPG Codebase Soul Card renderer."""

from __future__ import annotations

import hashlib
import html
import math
from collections.abc import Sequence
from dataclasses import dataclass

from repobiome.dna import SKY_PHASE_LABELS, LanguageStat, RepoDNA, SkyPhase
from repobiome.rpg import RPGProfile, compute_rpg_profile


@dataclass(frozen=True)
class ThemePalette:
    """Color tokens defining a visual terrarium theme."""

    name: str
    bg_start: str
    bg_end: str
    panel_fill: str
    panel_stroke: str
    sky_top: str
    sky_bottom: str
    soil_top: str
    soil_bottom: str
    trunk_dark: str
    trunk_light: str
    accent: str
    accent_secondary: str
    root_glow: str
    text_primary: str
    text_muted: str


THEMES: dict[str, ThemePalette] = {
    "nebula": ThemePalette(
        name="nebula",
        bg_start="#070b19",
        bg_end="#0f172a",
        panel_fill="#0b1124",
        panel_stroke="#38bdf8",
        sky_top="#090d24",
        sky_bottom="#172554",
        soil_top="#111827",
        soil_bottom="#050811",
        trunk_dark="#334155",
        trunk_light="#7dd3fc",
        accent="#38bdf8",
        accent_secondary="#c084fc",
        root_glow="#2dd4bf",
        text_primary="#f8fafc",
        text_muted="#94a3b8",
    ),
    "forest": ThemePalette(
        name="forest",
        bg_start="#04130e",
        bg_end="#0b221a",
        panel_fill="#071913",
        panel_stroke="#34d399",
        sky_top="#051b14",
        sky_bottom="#11382a",
        soil_top="#14261c",
        soil_bottom="#040c08",
        trunk_dark="#3f2e21",
        trunk_light="#6ee7b7",
        accent="#34d399",
        accent_secondary="#a3e635",
        root_glow="#4ade80",
        text_primary="#f0fdf4",
        text_muted="#86efac",
    ),
    "cyber": ThemePalette(
        name="cyber",
        bg_start="#090414",
        bg_end="#160b2e",
        panel_fill="#0d071c",
        panel_stroke="#f472b6",
        sky_top="#100626",
        sky_bottom="#2a104e",
        soil_top="#190e30",
        soil_bottom="#070310",
        trunk_dark="#3b1d5e",
        trunk_light="#22d3ee",
        accent="#22d3ee",
        accent_secondary="#f472b6",
        root_glow="#e879f9",
        text_primary="#fdf4ff",
        text_muted="#cbd5e1",
    ),
    "sakura": ThemePalette(
        name="sakura",
        bg_start="#140812",
        bg_end="#241023",
        panel_fill="#190b18",
        panel_stroke="#fb7185",
        sky_top="#1c0c1b",
        sky_bottom="#3b1736",
        soil_top="#241322",
        soil_bottom="#0b040a",
        trunk_dark="#4a2c35",
        trunk_light="#fda4af",
        accent="#fb7185",
        accent_secondary="#f9a8d4",
        root_glow="#f472b6",
        text_primary="#fff1f2",
        text_muted="#fecdd3",
    ),
}

THEME_NAMES: tuple[str, ...] = tuple(THEMES.keys())


class _SeededRng:
    """Deterministic SHA-256 stream PRNG so artwork is 100% reproducible across platforms."""

    def __init__(self, seed_hex: str) -> None:
        self._seed = seed_hex.encode("utf-8")
        self._counter = 0
        self._buffer = b""
        self._offset = 0

    def _next_u32(self) -> int:
        if self._offset + 4 > len(self._buffer):
            block = hashlib.sha256(
                self._seed + b":" + str(self._counter).encode("ascii")
            ).digest()
            self._counter += 1
            self._buffer = block
            self._offset = 0
        val = int.from_bytes(
            self._buffer[self._offset : self._offset + 4],
            byteorder="big",
        )
        self._offset += 4
        return val

    def uniform(self, low: float, high: float) -> float:
        """Return a deterministic float in [low, high]."""
        unit = self._next_u32() / 4294967295.0
        return low + (high - low) * unit

    def randint(self, low: int, high: int) -> int:
        """Return a deterministic integer in [low, high]."""
        if high <= low:
            return low
        span = high - low + 1
        return low + (self._next_u32() % span)


@dataclass(frozen=True)
class _BranchSegment:
    x1: float
    y1: float
    cx: float
    cy: float
    x2: float
    y2: float
    width: float
    depth: int


@dataclass(frozen=True)
class _LeafNode:
    x: float
    y: float
    radius: float
    angle_deg: float
    depth: int


def _esc(text: str) -> str:
    """XML-escape dynamic text safely."""
    return html.escape(text, quote=True)


def _truncate(text: str, max_chars: int) -> str:
    """Truncate text with an ellipsis if longer than max_chars."""
    if len(text) <= max_chars:
        return text
    return text[: max_chars - 1].rstrip() + "…"


def _format_compact_int(value: int) -> str:
    """Format large counts compactly (e.g. 12450 -> 12.4k)."""
    if value >= 1_000_000:
        return f"{value / 1_000_000:.1f}M"
    if value >= 10_000:
        return f"{value / 1_000:.1f}k"
    return f"{value:,}"


def _allocate_language_colors(
    languages: Sequence[LanguageStat],
    slot_count: int,
    fallback_color: str,
    fallback_glow: str,
) -> list[tuple[str, str]]:
    """Distribute `slot_count` blossom colors proportionally to language LOC shares."""
    if slot_count <= 0:
        return []
    if not languages:
        return [(fallback_color, fallback_glow)] * slot_count

    top_langs = list(languages[:6])
    total_loc = sum(lang.loc for lang in top_langs)
    if total_loc <= 0:
        return [(fallback_color, fallback_glow)] * slot_count

    exact_quotas = [(lang.loc / total_loc) * slot_count for lang in top_langs]
    counts = [math.floor(q) for q in exact_quotas]
    remainder = slot_count - sum(counts)
    order = sorted(
        range(len(top_langs)),
        key=lambda idx: (exact_quotas[idx] - counts[idx], top_langs[idx].loc),
        reverse=True,
    )
    for idx in order[:remainder]:
        counts[idx] += 1

    palette: list[tuple[str, str]] = []
    for idx, count in enumerate(counts):
        lang = top_langs[idx]
        palette.extend([(lang.color, lang.glow)] * count)

    # Interleave deterministically so multi-language blossoms mingle across branches.
    interleaved: list[tuple[str, str]] = []
    step = 5 if len(palette) % 5 != 0 else 3
    if len(palette) > 1:
        visited: set[int] = set()
        pos = 0
        while len(interleaved) < len(palette):
            while pos in visited:
                pos = (pos + 1) % len(palette)
            visited.add(pos)
            interleaved.append(palette[pos])
            pos = (pos + step) % len(palette)
        return interleaved
    return palette


def _generate_tree_geometry(
    dna: RepoDNA,
    rng: _SeededRng,
) -> tuple[list[_BranchSegment], list[_LeafNode]]:
    """Procedurally grow an organic recursive botanical tree from RepoDNA."""
    branches: list[_BranchSegment] = []
    leaves: list[_LeafNode] = []

    max_depth = 5 if (dna.total_loc >= 900 or dna.module_count >= 5) else 4
    trunk_height = min(66.0, 48.0 + math.log1p(max(dna.total_loc, 25)) * 2.4)

    def grow(
        x: float,
        y: float,
        length: float,
        angle_deg: float,
        width: float,
        depth: int,
    ) -> None:
        rad = math.radians(angle_deg)
        nx = x + math.cos(rad) * length
        ny = y + math.sin(rad) * length

        # Clamp within the glass terrarium dome bounds.
        nx = max(56.0, min(404.0, nx))
        ny = max(72.0, min(302.0, ny))

        perp_rad = rad + math.pi / 2.0
        curve_bend = rng.uniform(-0.18, 0.18) * length
        cx = (x + nx) * 0.5 + math.cos(perp_rad) * curve_bend
        cy = (y + ny) * 0.5 + math.sin(perp_rad) * curve_bend

        branches.append(
            _BranchSegment(
                x1=x,
                y1=y,
                cx=cx,
                cy=cy,
                x2=nx,
                y2=ny,
                width=width,
                depth=depth,
            )
        )

        if depth >= max_depth - 1:
            leaf_r = (
                rng.uniform(4.8, 8.2)
                if depth == max_depth
                else rng.uniform(3.6, 5.8)
            )
            leaves.append(
                _LeafNode(
                    x=nx,
                    y=ny,
                    radius=leaf_r,
                    angle_deg=angle_deg,
                    depth=depth,
                )
            )

        if depth >= max_depth:
            return

        spread = rng.uniform(21.0, 31.0)
        decay_left = rng.uniform(0.71, 0.79)
        decay_right = rng.uniform(0.71, 0.79)
        tilt = rng.uniform(-4.5, 4.5)

        grow(
            nx,
            ny,
            length * decay_left,
            angle_deg - spread + tilt,
            max(1.0, width * 0.67),
            depth + 1,
        )
        grow(
            nx,
            ny,
            length * decay_right,
            angle_deg + spread + tilt,
            max(1.0, width * 0.67),
            depth + 1,
        )

        # Occasional central leader shoot for lush polyglot/modular canopies.
        can_sprout_leader = (
            depth in (1, 2)
            and (dna.module_count >= 7 or len(dna.languages) >= 3)
            and rng.uniform(0.0, 1.0) < 0.52
        )
        if can_sprout_leader:
            grow(
                nx,
                ny,
                length * rng.uniform(0.64, 0.74),
                angle_deg + rng.uniform(-7.5, 7.5),
                max(1.0, width * 0.60),
                depth + 1,
            )

    initial_lean = rng.uniform(-4.0, 4.0)
    grow(230.0, 304.0, trunk_height, -90.0 + initial_lean, 8.2, 1)
    return branches, leaves


def _render_roots_svg(
    dna: RepoDNA,
    rng: _SeededRng,
    palette: ThemePalette,
) -> str:
    """Render subterranean glowing root tendrils scaled by test-to-source ratio."""
    # Scale root vitality between 0.16 (minimal sprouts) and 1.0 (deep mycelial network).
    symbiosis_factor = min(1.0, 0.18 + dna.test_to_source_ratio * 1.25)
    strand_count = 4 + round(symbiosis_factor * 7)
    max_reach = 18.0 + symbiosis_factor * 56.0

    paths: list[str] = []
    nodes: list[str] = []

    for idx in range(strand_count):
        t = (idx / max(strand_count - 1, 1)) * 2.0 - 1.0
        angle_deg = 90.0 + t * (58.0 + rng.uniform(-6.0, 6.0))
        rad = math.radians(angle_deg)
        reach = max_reach * rng.uniform(0.65, 1.0)

        mid_x = 230.0 + math.cos(rad) * (reach * 0.52) + rng.uniform(-14.0, 14.0)
        mid_y = 305.0 + math.sin(rad) * (reach * 0.52)
        end_x = max(46.0, min(414.0, 230.0 + math.cos(rad) * reach * 1.35))
        end_y = min(382.0, 305.0 + abs(math.sin(rad)) * reach)

        stroke_w = 1.1 + (1.0 - abs(t) * 0.5) * 1.5 * symbiosis_factor
        opacity = 0.30 + 0.52 * symbiosis_factor
        paths.append(
            f'<path d="M 230 305 Q {mid_x:.1f} {mid_y:.1f} {end_x:.1f} {end_y:.1f}" '
            f'fill="none" stroke="{palette.root_glow}" stroke-width="{stroke_w:.2f}" '
            f'stroke-linecap="round" stroke-opacity="{opacity:.2f}" />'
        )

        # Secondary capillary rootlet + bioluminescent nutrient node.
        if symbiosis_factor >= 0.38:
            fork_x = max(44.0, min(416.0, end_x + rng.uniform(-22.0, 22.0)))
            fork_y = min(384.0, end_y + rng.uniform(6.0, 15.0))
            paths.append(
                f'<path d="M {mid_x:.1f} {mid_y:.1f} Q {end_x:.1f} {mid_y + 10:.1f} '
                f'{fork_x:.1f} {fork_y:.1f}" fill="none" stroke="{palette.accent}" '
                f'stroke-width="0.9" stroke-linecap="round" stroke-opacity="{opacity * 0.7:.2f}" />'
            )
            delay = (idx * 0.37) % 3.2
            nodes.append(
                f'<circle cx="{end_x:.1f}" cy="{end_y:.1f}" r="{1.6 + symbiosis_factor * 1.3:.1f}" '
                f'fill="{palette.root_glow}" class="root-node" '
                f'style="animation-delay:{delay:.2f}s" />'
            )

    return "\n      ".join([*paths, *nodes])


def _render_celestial_backdrop(
    sky_phase: SkyPhase,
    rng: _SeededRng,
    palette: ThemePalette,
) -> str:
    """Render twinkling starfield and circadian celestial body inside the dome."""
    elements: list[str] = []

    star_count = 24 if sky_phase in ("midnight_nebula", "twilight_ember") else 14
    for idx in range(star_count):
        sx = rng.uniform(34.0, 424.0)
        sy = rng.uniform(56.0, 248.0)
        sr = rng.uniform(0.8, 1.9)
        delay = (idx * 0.29) % 3.6
        elements.append(
            f'<circle cx="{sx:.1f}" cy="{sy:.1f}" r="{sr:.2f}" '
            f'fill="#f8fafc" class="star-twinkle" style="animation-delay:{delay:.2f}s" />'
        )

    if sky_phase == "midnight_nebula":
        elements.append(
            f'<circle cx="364" cy="104" r="34" fill="{palette.accent_secondary}" '
            f'fill-opacity="0.12" class="halo-pulse" />'
        )
        elements.append(
            '<path d="M 372 84 A 18 18 0 1 0 384 116 A 14 14 0 1 1 372 84 Z" '
            'fill="#e2e8f0" fill-opacity="0.92" />'
        )
    elif sky_phase == "dawn_aurora":
        elements.append(
            f'<path d="M 36 132 Q 138 88 236 118 T 426 98" fill="none" '
            f'stroke="{palette.accent}" stroke-width="14" stroke-linecap="round" '
            f'stroke-opacity="0.14" class="halo-pulse" />'
        )
        elements.append(
            f'<path d="M 48 150 Q 152 108 248 134 T 418 116" fill="none" '
            f'stroke="{palette.accent_secondary}" stroke-width="9" stroke-linecap="round" '
            f'stroke-opacity="0.14" class="halo-pulse" style="animation-delay:1.4s" />'
        )
        elements.append(
            '<circle cx="362" cy="112" r="15" fill="#fde68a" fill-opacity="0.82" />'
        )
    elif sky_phase == "solar_canopy":
        elements.append(
            '<circle cx="364" cy="102" r="32" fill="#facc15" '
            'fill-opacity="0.14" class="halo-pulse" />'
        )
        elements.append(
            '<circle cx="364" cy="102" r="21" fill="none" stroke="#fde047" '
            'stroke-width="1.2" stroke-opacity="0.38" stroke-dasharray="4 4" />'
        )
        elements.append(
            '<circle cx="364" cy="102" r="13" fill="#fef08a" fill-opacity="0.92" />'
        )
    else:  # twilight_ember
        elements.append(
            '<circle cx="362" cy="108" r="34" fill="#fb923c" '
            'fill-opacity="0.15" class="halo-pulse" />'
        )
        elements.append(
            '<circle cx="362" cy="108" r="16" fill="#fdba74" fill-opacity="0.88" />'
        )
        elements.append(
            f'<circle cx="342" cy="94" r="6" fill="{palette.accent_secondary}" '
            f'fill-opacity="0.78" />'
        )

    # Distant atmospheric horizon ridge silhouettes.
    elements.append(
        f'<path d="M 18 304 Q 96 266 178 286 T 346 274 T 442 298 L 442 308 L 18 308 Z" '
        f'fill="{palette.soil_top}" fill-opacity="0.45" />'
    )
    return "\n      ".join(elements)


def _render_fireflies(
    rng: _SeededRng,
    blossom_colors: Sequence[tuple[str, str]],
    palette: ThemePalette,
) -> str:
    """Render drifting bioluminescent fireflies with pure CSS float animations."""
    spores: list[str] = []
    for idx in range(14):
        fx = rng.uniform(46.0, 412.0)
        fy = rng.uniform(96.0, 292.0)
        fr = rng.uniform(1.4, 2.7)
        color = (
            blossom_colors[idx % len(blossom_colors)][1]
            if blossom_colors
            else palette.accent
        )
        delay = (idx * 0.43) % 4.5
        dur = 4.2 + (idx % 4) * 0.85
        spores.append(
            f'<circle cx="{fx:.1f}" cy="{fy:.1f}" r="{fr:.2f}" fill="{color}" '
            f'class="firefly" style="animation-delay:{delay:.2f}s;animation-duration:{dur:.2f}s" />'
        )
    return "\n      ".join(spores)


def _render_circadian_bars(
    histogram: Sequence[int],
    palette: ThemePalette,
) -> str:
    """Render 24-hour circadian commit waveform inside x=474..648, y=308..340."""
    bars: list[str] = []
    peak = max(histogram) if histogram and max(histogram) > 0 else 0
    x_start = 474.0
    y_bottom = 340.0
    max_h = 28.0
    step = 7.25
    bar_w = 4.8

    for hour in range(24):
        val = histogram[hour] if hour < len(histogram) else 0
        if peak > 0 and val > 0:
            height = max(4.0, (val / peak) * max_h)
            fill = palette.accent if val >= peak * 0.55 else palette.accent_secondary
            opacity = 0.92 if val >= peak * 0.55 else 0.65
        else:
            height = 2.5
            fill = "#475569"
            opacity = 0.35
        bx = x_start + hour * step
        by = y_bottom - height
        bars.append(
            f'<rect x="{bx:.1f}" y="{by:.1f}" width="{bar_w:.1f}" '
            f'height="{height:.1f}" rx="1.8" fill="{fill}" fill-opacity="{opacity:.2f}" />'
        )
    return "\n    ".join(bars)


def _render_pulse_sparkline(
    pulse_30d: Sequence[int],
    is_git_repo: bool,
    palette: ThemePalette,
) -> str:
    """Render 30-day commit momentum sparkline inside x=664..824, y=308..340."""
    x_start = 664.0
    width = 160.0
    y_bottom = 340.0
    max_h = 26.0

    points: list[tuple[float, float]] = []
    peak = max(pulse_30d) if pulse_30d and max(pulse_30d) > 0 else 0
    count = len(pulse_30d) if pulse_30d else 30

    for idx in range(count):
        px = x_start + (idx / max(count - 1, 1)) * width
        if is_git_repo and peak > 0:
            ratio = pulse_30d[idx] / peak
            py = y_bottom - 2.0 - ratio * max_h
        else:
            # Calm harmonic wave when scanning an uninitialized directory snapshot.
            wave = 0.35 + 0.25 * math.sin(idx * 0.45)
            py = y_bottom - 2.0 - wave * (max_h * 0.5)
        points.append((px, py))

    poly_pts = " ".join(f"{px:.1f},{py:.1f}" for px, py in points)
    area_pts = (
        f"{x_start:.1f},{y_bottom:.1f} "
        + poly_pts
        + f" {x_start + width:.1f},{y_bottom:.1f}"
    )
    last_x, last_y = points[-1]
    return (
        f'<polygon points="{area_pts}" fill="{palette.accent}" fill-opacity="0.14" />\n'
        f'    <polyline points="{poly_pts}" fill="none" stroke="{palette.accent}" '
        f'stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" />\n'
        f'    <circle cx="{last_x:.1f}" cy="{last_y:.1f}" r="2.8" '
        f'fill="{palette.accent}" class="halo-pulse" />'
    )


def render_terrarium_svg(
    dna: RepoDNA,
    profile: RPGProfile | None = None,
    *,
    theme: str = "nebula",
) -> str:
    """Render a self-contained 860x440 CSS-animated SVG terrarium and RPG Soul Card."""
    theme_key = theme.strip().lower()
    if theme_key not in THEMES:
        valid = ", ".join(THEME_NAMES)
        raise ValueError(f"Unknown theme '{theme}'. Choose from: {valid}")

    palette = THEMES[theme_key]
    soul = profile if profile is not None else compute_rpg_profile(dna)
    rng = _SeededRng(f"{dna.dna_seed}:{theme_key}")

    branches, leaves = _generate_tree_geometry(dna, rng)
    blossom_colors = _allocate_language_colors(
        dna.languages,
        len(leaves),
        palette.accent,
        palette.accent_secondary,
    )

    lower_branches_svg: list[str] = []
    upper_fronds_svg: list[str] = []
    for seg in branches:
        path_el = (
            f'<path d="M {seg.x1:.1f} {seg.y1:.1f} Q {seg.cx:.1f} {seg.cy:.1f} '
            f'{seg.x2:.1f} {seg.y2:.1f}" fill="none" stroke="url(#trunkGrad)" '
            f'stroke-width="{seg.width:.2f}" stroke-linecap="round" />'
        )
        if seg.depth <= 3:
            lower_branches_svg.append(path_el)
        else:
            upper_fronds_svg.append(path_el)

    blossoms_svg: list[str] = []
    for idx, leaf in enumerate(leaves):
        primary_col, glow_col = blossom_colors[idx % len(blossom_colors)]
        rad = math.radians(leaf.angle_deg)
        tip_x = leaf.x + math.cos(rad) * (leaf.radius * 1.45)
        tip_y = leaf.y + math.sin(rad) * (leaf.radius * 1.45)
        left_x = leaf.x + math.cos(rad - 1.1) * (leaf.radius * 0.75)
        left_y = leaf.y + math.sin(rad - 1.1) * (leaf.radius * 0.75)
        right_x = leaf.x + math.cos(rad + 1.1) * (leaf.radius * 0.75)
        right_y = leaf.y + math.sin(rad + 1.1) * (leaf.radius * 0.75)

        blossoms_svg.append(
            f'<circle cx="{leaf.x:.1f}" cy="{leaf.y:.1f}" r="{leaf.radius * 1.35:.1f}" '
            f'fill="{glow_col}" fill-opacity="0.18" />'
        )
        blossoms_svg.append(
            f'<path d="M {leaf.x:.1f} {leaf.y:.1f} Q {left_x:.1f} {left_y:.1f} '
            f'{tip_x:.1f} {tip_y:.1f} Q {right_x:.1f} {right_y:.1f} {leaf.x:.1f} {leaf.y:.1f} Z" '
            f'fill="{primary_col}" fill-opacity="0.88" />'
        )
        if idx % 3 == 0:
            blossoms_svg.append(
                f'<circle cx="{tip_x:.1f}" cy="{tip_y:.1f}" r="1.5" '
                f'fill="#ffffff" fill-opacity="0.82" />'
            )

    celestial_svg = _render_celestial_backdrop(dna.git.sky_phase, rng, palette)
    roots_svg = _render_roots_svg(dna, rng, palette)
    fireflies_svg = _render_fireflies(rng, blossom_colors, palette)

    sky_label = SKY_PHASE_LABELS[dna.git.sky_phase].upper()
    short_dna = dna.dna_seed[:6]
    dep_badge = "0 · ZERO-DEP" if dna.is_zero_dep else f"{dna.dependency_count} DEPS"
    test_pct = min(999, round(dna.test_to_source_ratio * 100))
    hud_line = (
        f"{_format_compact_int(dna.total_loc)} LOC  ·  "
        f"{dna.total_files} FILES  ·  "
        f"TESTS {test_pct}%  ·  "
        f"{dep_badge}"
    )

    # Attribute progress bars on the RPG Soul Card.
    stat_colors = (
        "#38bdf8",  # Vitality
        "#34d399",  # Symbiosis
        "#a78bfa",  # Purity
        "#f472b6",  # Arcana
        "#fbbf24",  # Resilience
    )
    attr_rows_svg: list[str] = []
    for idx, (label, score) in enumerate(soul.attributes.as_pairs()):
        row_y = 127 + idx * 21
        bar_y = row_y - 8
        fill_w = max(6.0, (score / 99.0) * 230.0)
        bar_color = stat_colors[idx % len(stat_colors)]
        attr_rows_svg.append(
            f'<text x="474" y="{row_y}" fill="#cbd5e1" font-size="11.5" '
            f'font-weight="500">{_esc(label)}</text>\n'
            f'    <rect x="556" y="{bar_y}" width="230" height="8" rx="4" '
            f'fill="#ffffff" fill-opacity="0.08" />\n'
            f'    <rect x="556" y="{bar_y}" width="{fill_w:.1f}" height="8" rx="4" '
            f'fill="{bar_color}" class="stat-bar" />\n'
            f'    <text x="824" y="{row_y}" text-anchor="end" fill="{palette.text_primary}" '
            f'font-family="ui-monospace, SFMono-Regular, Menlo, Consolas, monospace" '
            f'font-size="11.5" font-weight="700">{score:02d}</text>'
        )

    # Language species pills + proportional spectrum bar.
    top_langs = dna.languages[:4]
    lang_pills_svg: list[str] = []
    if top_langs:
        pill_x = 474.0
        for lang in top_langs:
            pct_str = f"{round(lang.share * 100)}%"
            label_text = f"{_truncate(lang.name, 10)} {pct_str}"
            pill_w = min(92.0, max(66.0, len(label_text) * 5.8 + 20.0))
            if pill_x + pill_w > 826.0:
                break
            lang_pills_svg.append(
                f'<rect x="{pill_x:.1f}" y="247" width="{pill_w:.1f}" height="20" rx="10" '
                f'fill="#ffffff" fill-opacity="0.06" '
                f'stroke="{lang.color}" stroke-opacity="0.38" />\n'
                f'    <circle cx="{pill_x + 10:.1f}" cy="257" r="3.5" fill="{lang.color}" />\n'
                f'    <text x="{pill_x + 18:.1f}" y="260.5" fill="#e2e8f0" '
                f'font-size="9.8" font-weight="600">{_esc(label_text)}</text>'
            )
            pill_x += pill_w + 6.0
    else:
        lang_pills_svg.append(
            '<text x="474" y="261" fill="#94a3b8" font-size="10.5">'
            "Dormant seedbed (no tracked source files yet)</text>"
        )

    spectrum_svg: list[str] = []
    spec_x = 474.0
    spec_total_w = 350.0
    for lang in dna.languages[:6]:
        seg_w = max(2.0, lang.share * spec_total_w)
        if spec_x + seg_w > 824.0:
            seg_w = max(0.0, 824.0 - spec_x)
        if seg_w > 0.5:
            spectrum_svg.append(
                f'<rect x="{spec_x:.1f}" y="274" width="{seg_w:.1f}" height="4" '
                f'fill="{lang.color}" />'
            )
            spec_x += seg_w

    git_summary = (
        f"{_format_compact_int(dna.git.total_commits)} COMMITS · "
        f"{dna.git.contributors_count} {'SOUL' if dna.git.contributors_count == 1 else 'SOULS'}"
        if dna.git.is_git_repo
        else "OFFLINE SNAPSHOT"
    )

    circadian_svg = _render_circadian_bars(dna.git.circadian_histogram, palette)
    pulse_svg = _render_pulse_sparkline(
        dna.git.daily_pulse_30d,
        dna.git.is_git_repo,
        palette,
    )

    # Up to 4 unlocked achievement chips in a clean 2x2 grid.
    badge_chips_svg: list[str] = []
    for idx, badge in enumerate(soul.achievements[:4]):
        col = idx % 2
        row = idx // 2
        cx = 474 + col * 178
        cy = 372 + row * 23
        chip_label = _truncate(badge.title, 22)
        badge_chips_svg.append(
            f'<rect x="{cx}" y="{cy}" width="172" height="19" rx="9.5" '
            f'fill="{palette.accent}" fill-opacity="0.10" '
            f'stroke="{palette.accent}" stroke-opacity="0.34" />\n'
            f'    <text x="{cx + 10}" y="{cy + 13}" fill="{palette.text_primary}" '
            f'font-size="10" font-weight="600">✦ {_esc(chip_label)}</text>'
        )

    safe_repo_title = _esc(_truncate(dna.repo_name, 24))
    safe_full_title = _esc(_truncate(soul.full_title, 44))
    title_desc = _esc(f"{dna.repo_name} — {soul.full_title} (Lv.{soul.soul_level})")

    sans_stack = (
        '-apple-system, BlinkMacSystemFont, "Segoe UI", Inter, Roboto, '
        "Helvetica, Arial, sans-serif"
    )

    return f"""<svg xmlns="http://www.w3.org/2000/svg"
  width="860" height="440" viewBox="0 0 860 440"
  role="img" aria-label="{title_desc}">
  <title>{title_desc}</title>
  <defs>
    <linearGradient id="bgGrad" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="{palette.bg_start}" />
      <stop offset="100%" stop-color="{palette.bg_end}" />
    </linearGradient>
    <linearGradient id="skyGrad" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="{palette.sky_top}" />
      <stop offset="100%" stop-color="{palette.sky_bottom}" />
    </linearGradient>
    <linearGradient id="soilGrad" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="{palette.soil_top}" />
      <stop offset="100%" stop-color="{palette.soil_bottom}" />
    </linearGradient>
    <linearGradient id="trunkGrad" x1="0" y1="1" x2="0" y2="0">
      <stop offset="0%" stop-color="{palette.trunk_dark}" />
      <stop offset="100%" stop-color="{palette.trunk_light}" />
    </linearGradient>
    <radialGradient id="canopyGlow" cx="50%" cy="45%" r="50%">
      <stop offset="0%" stop-color="{palette.accent}" stop-opacity="0.18" />
      <stop offset="100%" stop-color="{palette.accent}" stop-opacity="0" />
    </radialGradient>
    <clipPath id="domeClip">
      <rect x="18" y="18" width="424" height="404" rx="16" />
    </clipPath>
    <clipPath id="spectrumClip">
      <rect x="474" y="274" width="350" height="4" rx="2" />
    </clipPath>
    <style>
      .biome-root {{
        font-family: {sans_stack};
      }}
      .mono {{
        font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace;
      }}
      .tree-canopy {{
        transform-origin: 230px 304px;
        animation: canopySway 7.2s ease-in-out infinite;
      }}
      .upper-fronds {{
        transform-origin: 230px 210px;
        animation: frondSway 5.4s ease-in-out infinite;
      }}
      .firefly {{
        animation: floatGlow 4.8s ease-in-out infinite;
      }}
      .star-twinkle {{
        animation: twinkle 3.6s ease-in-out infinite;
      }}
      .root-node {{
        animation: rootPulse 3.2s ease-in-out infinite;
      }}
      .halo-pulse {{
        animation: haloPulse 4.5s ease-in-out infinite;
      }}
      .stat-bar {{
        animation: barShimmer 3.8s ease-in-out infinite;
      }}
      @keyframes canopySway {{
        0%, 100% {{ transform: rotate(-1.25deg); }}
        50% {{ transform: rotate(1.25deg); }}
      }}
      @keyframes frondSway {{
        0%, 100% {{ transform: rotate(0.9deg); }}
        50% {{ transform: rotate(-1.1deg); }}
      }}
      @keyframes floatGlow {{
        0%, 100% {{ transform: translate(0px, 0px); opacity: 0.28; }}
        50% {{ transform: translate(3px, -13px); opacity: 0.95; }}
      }}
      @keyframes twinkle {{
        0%, 100% {{ opacity: 0.22; }}
        50% {{ opacity: 0.92; }}
      }}
      @keyframes rootPulse {{
        0%, 100% {{ opacity: 0.35; }}
        50% {{ opacity: 0.96; }}
      }}
      @keyframes haloPulse {{
        0%, 100% {{ opacity: 0.55; }}
        50% {{ opacity: 0.95; }}
      }}
      @keyframes barShimmer {{
        0%, 100% {{ opacity: 0.88; }}
        50% {{ opacity: 1; }}
      }}
      @media (prefers-reduced-motion: reduce) {{
        .tree-canopy, .upper-fronds, .firefly, .star-twinkle,
        .root-node, .halo-pulse, .stat-bar {{
          animation: none;
        }}
      }}
    </style>
  </defs>

  <g class="biome-root">
    <!-- Outer Dark-Glass Frame -->
    <rect x="1" y="1" width="858" height="438" rx="20" fill="url(#bgGrad)"
      stroke="{palette.panel_stroke}" stroke-opacity="0.28" stroke-width="1.2" />

    <!-- Left Chamber: Living Botanical Terrarium -->
    <g clip-path="url(#domeClip)">
      <rect x="18" y="18" width="424" height="404" rx="16" fill="url(#skyGrad)" />
      <circle cx="230" cy="195" r="155" fill="url(#canopyGlow)" />

      <!-- Celestial Sky & Stars -->
      {celestial_svg}

      <!-- Subterranean Soil Strata -->
      <path d="M 18 306 Q 128 296 230 303 T 442 306 L 442 422 L 18 422 Z"
        fill="url(#soilGrad)" />
      <path d="M 18 306 Q 128 296 230 303 T 442 306" fill="none"
        stroke="{palette.accent}" stroke-opacity="0.45" stroke-width="1.3" />

      <!-- Bioluminescent Mycelial Root Network (Test Symbiosis) -->
      {roots_svg}

      <!-- Procedural Recursive Botanical Canopy -->
      <g class="tree-canopy">
        {"".join(lower_branches_svg)}
        <g class="upper-fronds">
          {"".join(upper_fronds_svg)}
          {"".join(blossoms_svg)}
        </g>
      </g>

      <!-- Drifting Bioluminescent Fireflies -->
      {fireflies_svg}
    </g>

    <!-- Terrarium Glass Rim & HUD Overlays -->
    <rect x="18" y="18" width="424" height="404" rx="16" fill="none"
      stroke="{palette.panel_stroke}" stroke-opacity="0.24" stroke-width="1.1" />

    <rect x="30" y="30" width="174" height="22" rx="11" fill="#050814"
      fill-opacity="0.62" stroke="{palette.accent}" stroke-opacity="0.32" />
    <circle cx="43" cy="41" r="3.5" fill="{palette.accent}" class="halo-pulse" />
    <text x="53" y="44.5" fill="#e2e8f0" font-size="9.5"
      font-weight="700" letter-spacing="0.7">SKY · {_esc(sky_label)}</text>

    <rect x="330" y="30" width="100" height="22" rx="11" fill="#050814"
      fill-opacity="0.62" stroke="#ffffff" stroke-opacity="0.14" />
    <text x="380" y="44.5" text-anchor="middle" fill="{palette.text_muted}"
      class="mono" font-size="9.5" font-weight="600">DNA #{_esc(short_dna)}</text>

    <rect x="30" y="388" width="400" height="23" rx="8" fill="#050814"
      fill-opacity="0.70" stroke="#ffffff" stroke-opacity="0.12" />
    <text x="230" y="403" text-anchor="middle" fill="#cbd5e1"
      class="mono" font-size="9.6" font-weight="600">{_esc(hud_line)}</text>

    <!-- Right Chamber: RPG Codebase Soul Card -->
    <rect x="456" y="18" width="386" height="404" rx="16" fill="{palette.panel_fill}"
      fill-opacity="0.86" stroke="{palette.panel_stroke}"
      stroke-opacity="0.22" stroke-width="1.1" />

    <text x="474" y="46" fill="{palette.text_muted}" font-size="9.5"
      font-weight="700" letter-spacing="1.4">REPOBIOME // SOUL CARD</text>
    <rect x="704" y="32" width="120" height="22" rx="11" fill="{palette.accent}"
      fill-opacity="0.14" stroke="{palette.accent}" stroke-opacity="0.45" />
    <text x="764" y="46.5" text-anchor="middle" fill="{palette.accent}"
      class="mono" font-size="10"
      font-weight="700">LV.{soul.soul_level:02d} · {_esc(soul.rarity)}</text>

    <text x="474" y="74" fill="{palette.text_primary}"
      font-size="21" font-weight="800">{safe_repo_title}</text>
    <text x="474" y="94" fill="{palette.accent}"
      font-size="12" font-weight="600">✦ {safe_full_title}</text>

    <line x1="474" y1="106" x2="824" y2="106" stroke="#ffffff" stroke-opacity="0.09" />

    <!-- 5 RPG Soul Attributes -->
    {"".join(attr_rows_svg)}

    <line x1="474" y1="224" x2="824" y2="224" stroke="#ffffff" stroke-opacity="0.09" />

    <!-- Dominant Flora (Language Breakdown) -->
    <text x="474" y="239" fill="{palette.text_muted}" font-size="9.2"
      font-weight="700" letter-spacing="1.0">DOMINANT FLORA</text>
    <text x="824" y="239" text-anchor="end" fill="{palette.text_muted}"
      class="mono" font-size="9.2" font-weight="600">{_esc(git_summary)}</text>

    {"".join(lang_pills_svg)}
    <g clip-path="url(#spectrumClip)">
      <rect x="474" y="274" width="350" height="4" fill="#ffffff" fill-opacity="0.07" />
      {"".join(spectrum_svg)}
    </g>

    <!-- 24h Circadian Commit Waveform & 30d Momentum Sparkline -->
    <text x="474" y="299" fill="{palette.text_muted}" font-size="9.2"
      font-weight="700" letter-spacing="0.9">24H CIRCADIAN RHYTHM</text>
    <text x="664" y="299" fill="{palette.text_muted}" font-size="9.2"
      font-weight="700" letter-spacing="0.9">30D PULSE</text>

    {circadian_svg}
    {pulse_svg}

    <line x1="474" y1="351" x2="824" y2="351" stroke="#ffffff" stroke-opacity="0.09" />

    <!-- Unlocked Achievement Badges -->
    <text x="474" y="365" fill="{palette.text_muted}" font-size="9.2"
      font-weight="700" letter-spacing="1.0">UNLOCKED ACHIEVEMENTS</text>
    {"".join(badge_chips_svg)}
  </g>
</svg>
"""


def render_badge_svg(
    dna: RepoDNA,
    profile: RPGProfile | None = None,
    *,
    theme: str = "nebula",
) -> str:
    """Render a compact shields-style animated SVG badge for README headers."""
    theme_key = theme.strip().lower()
    palette = THEMES.get(theme_key, THEMES["nebula"])
    soul = profile if profile is not None else compute_rpg_profile(dna)

    right_text = f"Lv.{soul.soul_level:02d} {soul.archetype_title}"
    left_w = 84
    right_w = max(130, round(len(right_text) * 6.5 + 22))
    total_w = left_w + right_w
    safe_right = _esc(right_text)
    mid_x = left_w + right_w // 2

    return f"""<svg xmlns="http://www.w3.org/2000/svg"
  width="{total_w}" height="20" viewBox="0 0 {total_w} 20"
  role="img" aria-label="repobiome: {safe_right}">
  <title>repobiome: {safe_right}</title>
  <rect width="{total_w}" height="20" rx="4" fill="{palette.bg_end}" />
  <rect x="{left_w}" width="{right_w}" height="20" rx="4" fill="{palette.panel_fill}" />
  <rect x="{left_w}" width="4" height="20" fill="{palette.panel_fill}" />
  <rect x="0.5" y="0.5" width="{total_w - 1}" height="19" rx="3.5" fill="none"
    stroke="{palette.accent}" stroke-opacity="0.4" />
  <circle cx="11" cy="10" r="3" fill="{palette.accent}" />
  <g fill="#f8fafc"
    font-family="-apple-system,BlinkMacSystemFont,'Segoe UI',Roboto,sans-serif"
    font-size="11">
    <text x="19" y="14" font-weight="600">repobiome</text>
    <text x="{mid_x}" y="14" text-anchor="middle"
      fill="{palette.accent}" font-weight="700">{safe_right}</text>
  </g>
</svg>
"""
