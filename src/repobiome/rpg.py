"""Deterministic Codebase RPG Soul Profile and achievement engine."""

from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Any

from repobiome.dna import RepoDNA


def _clamp99(value: float) -> int:
    """Clamp a floating-point score to the integer range [0, 99]."""
    return max(0, min(99, round(value)))


@dataclass(frozen=True)
class RPGAttributes:
    """Five normalized 0-99 RPG attributes summarizing codebase health and character."""

    vitality: int
    symbiosis: int
    purity: int
    arcana: int
    resilience: int

    def as_pairs(self) -> tuple[tuple[str, int], ...]:
        """Return ordered `(label, score)` pairs for rendering."""
        return (
            ("Vitality", self.vitality),
            ("Symbiosis", self.symbiosis),
            ("Purity", self.purity),
            ("Arcana", self.arcana),
            ("Resilience", self.resilience),
        )

    def to_dict(self) -> dict[str, int]:
        """Serialize attributes to a plain dictionary."""
        return {
            "vitality": self.vitality,
            "symbiosis": self.symbiosis,
            "purity": self.purity,
            "arcana": self.arcana,
            "resilience": self.resilience,
        }


@dataclass(frozen=True)
class Achievement:
    """An unlocked repository badge earned from empirical codebase signals."""

    key: str
    title: str
    description: str

    def to_dict(self) -> dict[str, str]:
        """Serialize achievement metadata to a dictionary."""
        return {
            "key": self.key,
            "title": self.title,
            "description": self.description,
        }


@dataclass(frozen=True)
class RPGProfile:
    """Complete deterministic RPG Soul Card profile computed from RepoDNA."""

    species: str
    archetype_title: str
    full_title: str
    soul_level: int
    rarity: str
    attributes: RPGAttributes
    achievements: tuple[Achievement, ...]

    def to_dict(self) -> dict[str, Any]:
        """Serialize the RPG profile to a JSON-friendly dictionary."""
        return {
            "species": self.species,
            "archetype_title": self.archetype_title,
            "full_title": self.full_title,
            "soul_level": self.soul_level,
            "rarity": self.rarity,
            "attributes": self.attributes.to_dict(),
            "achievements": [badge.to_dict() for badge in self.achievements],
        }


def _compute_attributes(dna: RepoDNA) -> RPGAttributes:
    """Compute the 5 normalized 0-99 RPG attributes from repository DNA."""
    if dna.total_loc == 0 and not dna.git.is_git_repo:
        return RPGAttributes(
            vitality=5,
            symbiosis=0,
            purity=50 if dna.is_zero_dep else 35,
            arcana=5,
            resilience=10 if dna.manifest_found else 5,
        )

    # 1. Vitality: activity, momentum, and living codebase mass.
    if dna.git.is_git_repo:
        commit_score = min(44.0, math.log1p(dna.git.total_commits) * 8.2)
        pulse_days = sum(1 for count in dna.git.daily_pulse_30d if count > 0)
        pulse_total = sum(dna.git.daily_pulse_30d)
        pulse_score = min(
            30.0,
            pulse_days * 1.35 + math.log1p(pulse_total) * 3.6,
        )
        mass_score = min(25.0, math.log1p(dna.total_loc) * 3.1)
        vitality = _clamp99(commit_score + pulse_score + mass_score)
    else:
        vitality = _clamp99(
            18.0
            + min(48.0, math.log1p(dna.total_loc) * 5.6)
            + min(18.0, dna.total_files * 0.9)
        )

    # 2. Symbiosis: test-to-source ratio and documentation harmony.
    ratio = dna.test_to_source_ratio
    test_score = min(74.0, (1.0 - math.exp(-2.8 * ratio)) * 78.0)
    if dna.test_files >= 3:
        test_score = min(76.0, test_score + 5.0)
    doc_ratio = dna.doc_loc / max(dna.source_loc, 100)
    doc_score = min(23.0, math.log1p(dna.doc_loc) * 2.8 + min(8.0, doc_ratio * 24.0))
    symbiosis = _clamp99(test_score + doc_score)

    # 3. Purity: zero/low dependency discipline and structural ergonomics.
    if dna.is_zero_dep:
        dep_score = 72.0
    else:
        dep_score = max(14.0, 62.0 - math.log1p(dna.dependency_count) * 14.5)

    if 2 <= dna.max_depth <= 6:
        depth_bonus = 16.0
    elif dna.max_depth == 1:
        depth_bonus = 9.0
    else:
        depth_bonus = max(4.0, 16.0 - abs(dna.max_depth - 6) * 2.0)

    avg_loc = dna.total_loc / max(dna.total_files, 1)
    ergonomics_bonus = 11.0 if 25.0 <= avg_loc <= 420.0 else 6.0
    purity = _clamp99(dep_score + depth_bonus + ergonomics_bonus)

    # 4. Arcana: architectural depth, modular richness, and language mastery.
    depth_score = min(28.0, dna.max_depth * 5.2)
    module_score = min(38.0, math.log1p(dna.module_count) * 13.5)
    significant_code_langs = [
        lang for lang in dna.languages if lang.is_code and lang.share >= 0.04
    ]
    lang_mastery = min(
        33.0,
        len(significant_code_langs) * 8.5 + math.log1p(dna.source_loc) * 2.6,
    )
    arcana = _clamp99(depth_score + module_score + lang_mastery)

    # 5. Resilience: test fortification, active longevity, and manifest maturity.
    test_fort = min(38.0, math.log1p(dna.test_loc) * 5.4)
    if dna.git.is_git_repo:
        history_fort = min(34.0, math.log1p(dna.git.active_days) * 7.8)
        team_fort = min(14.0, math.log1p(dna.git.contributors_count) * 7.5)
    else:
        history_fort = min(20.0, math.log1p(dna.module_count) * 7.0)
        team_fort = 6.0
    manifest_fort = 13.0 if dna.manifest_found else 4.0
    resilience = _clamp99(test_fort + history_fort + team_fort + manifest_fort)

    return RPGAttributes(
        vitality=vitality,
        symbiosis=symbiosis,
        purity=purity,
        arcana=arcana,
        resilience=resilience,
    )


def _select_species_and_archetype(
    dna: RepoDNA,
    attrs: RPGAttributes,
) -> tuple[str, str]:
    """Assign an evocative botanical species and RPG class title."""
    polyglot_langs = [
        lang for lang in dna.languages if lang.is_code and lang.share >= 0.08
    ]
    top_share = dna.languages[0].share if dna.languages else 1.0

    if len(polyglot_langs) >= 4 or (len(polyglot_langs) >= 3 and top_share < 0.58):
        return ("Coral Reef", "Polyglot Weaver")
    if dna.is_zero_dep and dna.source_loc > 0 and attrs.purity >= 85:
        return ("Bioluminescent Mycelium", "Zero-Dep Alchemist")
    if dna.test_to_source_ratio >= 0.50 and attrs.symbiosis >= 75:
        return ("Ironwood Sequoia", "Test-Forged Sentinel")
    if (
        dna.git.is_git_repo
        and dna.git.sky_phase == "midnight_nebula"
        and dna.git.total_commits >= 12
    ):
        return ("Astral Bonsai", "Midnight Chronomancer")
    if (
        dna.git.is_git_repo
        and dna.git.sky_phase == "dawn_aurora"
        and dna.git.total_commits >= 10
    ):
        return ("Aurora Fern", "Dawn Pathfinder")
    if (
        dna.git.is_git_repo
        and dna.git.sky_phase == "twilight_ember"
        and attrs.vitality >= 60
    ):
        return ("Cinder Willow", "Twilight Forgemaster")
    if attrs.arcana >= 68:
        return ("Sunlit Banyan", "Canopy Architect")
    return ("Crystalline Moss", "Verdant Seedling")


def _unlock_achievements(dna: RepoDNA, attrs: RPGAttributes) -> tuple[Achievement, ...]:
    """Evaluate achievement criteria and return up to 4 top unlocked badges."""
    unlocked: list[Achievement] = []

    if dna.is_zero_dep and dna.source_loc > 0:
        unlocked.append(
            Achievement(
                key="zero_dep_purist",
                title="Zero-Dep Purist",
                description="Runs with zero external runtime package bloat.",
            )
        )

    if dna.test_to_source_ratio >= 0.35 and dna.test_loc >= 50:
        unlocked.append(
            Achievement(
                key="deep_roots",
                title="Deep Roots (Tests)",
                description="Strong subterranean test-to-source symbiosis.",
            )
        )

    code_langs = [lang for lang in dna.languages if lang.is_code and lang.share >= 0.05]
    if len(code_langs) >= 3:
        unlocked.append(
            Achievement(
                key="polyglot_canopy",
                title="Polyglot Canopy",
                description="Harmonizes three or more programming languages.",
            )
        )

    if dna.git.is_git_repo and dna.git.total_commits >= 5:
        if dna.git.sky_phase == "midnight_nebula":
            unlocked.append(
                Achievement(
                    key="night_owl_forge",
                    title="Night Owl Forge",
                    description="Forged predominantly beneath midnight skies.",
                )
            )
        elif dna.git.sky_phase == "dawn_aurora":
            unlocked.append(
                Achievement(
                    key="dawn_chorus",
                    title="Dawn Chorus",
                    description="Crafted during crisp early-morning aurora hours.",
                )
            )
        elif dna.git.sky_phase == "twilight_ember":
            unlocked.append(
                Achievement(
                    key="twilight_anvil",
                    title="Twilight Anvil",
                    description="Tempered during golden dusk and evening sessions.",
                )
            )
        else:
            unlocked.append(
                Achievement(
                    key="solar_weaver",
                    title="Solar Weaver",
                    description="Sustained by steady daylight engineering rhythm.",
                )
            )

    if dna.doc_loc >= 120:
        unlocked.append(
            Achievement(
                key="lorekeeper",
                title="Lorekeeper",
                description="Rich documentation illuminates the biome.",
            )
        )

    if dna.module_count >= 6:
        unlocked.append(
            Achievement(
                key="modular_guild",
                title="Modular Guild",
                description="Clean multi-module architectural canopy.",
            )
        )

    if dna.git.total_commits >= 150 or dna.total_loc >= 4000:
        unlocked.append(
            Achievement(
                key="ancient_heartwood",
                title="Ancient Heartwood",
                description="Enduring codebase mass and commit rings.",
            )
        )

    if not unlocked:
        unlocked.append(
            Achievement(
                key="first_sprout",
                title="First Sprout",
                description="A fresh biome ready to grow its canopy.",
            )
        )
        if attrs.purity >= 50:
            unlocked.append(
                Achievement(
                    key="clean_soil",
                    title="Clean Soil",
                    description="Lightweight foundation free of clutter.",
                )
            )

    return tuple(unlocked[:4])


def _compute_level_and_rarity(attrs: RPGAttributes) -> tuple[int, str]:
    """Derive overall Soul Level (1-99) and Rarity Tier from the 5 RPG attributes."""
    weighted = (
        attrs.vitality * 0.20
        + attrs.symbiosis * 0.24
        + attrs.purity * 0.20
        + attrs.arcana * 0.18
        + attrs.resilience * 0.18
    )
    peak_bonus = max(
        attrs.vitality,
        attrs.symbiosis,
        attrs.purity,
        attrs.arcana,
        attrs.resilience,
    ) * 0.08
    level = max(1, min(99, round(weighted + peak_bonus)))

    if level >= 85:
        rarity = "MYTHIC"
    elif level >= 72:
        rarity = "LEGENDARY"
    elif level >= 58:
        rarity = "EPIC"
    elif level >= 42:
        rarity = "RARE"
    else:
        rarity = "UNCOMMON"

    return level, rarity


def compute_rpg_profile(dna: RepoDNA) -> RPGProfile:
    """Compute a deterministic RPG Soul Card profile from extracted RepoDNA."""
    attrs = _compute_attributes(dna)
    species, archetype = _select_species_and_archetype(dna, attrs)
    achievements = _unlock_achievements(dna, attrs)
    level, rarity = _compute_level_and_rarity(attrs)

    return RPGProfile(
        species=species,
        archetype_title=archetype,
        full_title=f"{species} · {archetype}",
        soul_level=level,
        rarity=rarity,
        attributes=attrs,
        achievements=achievements,
    )
