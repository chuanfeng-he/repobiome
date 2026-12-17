"""Unit tests for the Codebase RPG Soul Profile engine."""

from __future__ import annotations

from pathlib import Path

from repobiome.dna import DEMO_ARCHETYPES, build_demo_dna, extract_repo_dna
from repobiome.rpg import compute_rpg_profile


def test_rpg_attributes_bounded_0_to_99() -> None:
    """Verify all 5 RPG attributes and soul level remain strictly within valid bounds."""
    for archetype in DEMO_ARCHETYPES:
        dna = build_demo_dna(archetype)
        profile = compute_rpg_profile(dna)
        assert 1 <= profile.soul_level <= 99
        for _, score in profile.attributes.as_pairs():
            assert 0 <= score <= 99
        assert 1 <= len(profile.achievements) <= 4


def test_demo_archetypes_unlock_expected_titles_and_badges() -> None:
    """Verify each showcase demo DNA maps to its signature RPG class and achievement."""
    alchemist = compute_rpg_profile(build_demo_dna("alchemist"))
    assert alchemist.archetype_title == "Zero-Dep Alchemist"
    assert any(b.key == "zero_dep_purist" for b in alchemist.achievements)

    sentinel = compute_rpg_profile(build_demo_dna("sentinel"))
    assert sentinel.archetype_title == "Test-Forged Sentinel"
    assert any(b.key == "deep_roots" for b in sentinel.achievements)

    chrono = compute_rpg_profile(build_demo_dna("chronomancer"))
    assert chrono.archetype_title == "Midnight Chronomancer"
    assert any(b.key == "night_owl_forge" for b in chrono.achievements)

    polyglot = compute_rpg_profile(build_demo_dna("polyglot"))
    assert polyglot.archetype_title == "Polyglot Weaver"
    assert any(b.key == "polyglot_canopy" for b in polyglot.achievements)


def test_empty_directory_produces_graceful_seedling_profile(tmp_path: Path) -> None:
    """Verify an empty directory yields a clean starter RPG Soul Card without errors."""
    empty_dir = tmp_path / "fresh-sprout"
    empty_dir.mkdir()

    dna = extract_repo_dna(empty_dir)
    profile = compute_rpg_profile(dna)

    assert dna.total_loc == 0
    assert profile.soul_level >= 1
    assert profile.achievements[0].key == "first_sprout"
    serialized = profile.to_dict()
    assert serialized["species"] == profile.species
    assert len(serialized["attributes"]) == 5
