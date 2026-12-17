"""Unit tests for repository DNA extraction, dependency analysis, and privacy guarantees."""

from __future__ import annotations

import json
import os
import subprocess
from pathlib import Path

import pytest

from repobiome.dna import (
    DEMO_ARCHETYPES,
    build_demo_dna,
    classify_sky_phase,
    extract_repo_dna,
)
from repobiome.svg_terrarium import render_badge_svg, render_terrarium_svg
from repobiome.terminal_art import render_terminal_terrarium


def test_extract_non_git_zero_dep_repo(tmp_path: Path) -> None:
    """Verify LOC, test symbiosis, zero-dep detection, and ignored directories."""
    repo = tmp_path / "sample-herbarium"
    (repo / "src" / "herbarium").mkdir(parents=True)
    (repo / "tests").mkdir()
    (repo / "node_modules" / "pkg").mkdir(parents=True)

    (repo / "pyproject.toml").write_text(
        '[project]\nname = "herbarium"\nversion = "0.1.0"\n'
        'dependencies = [\'tomli>=2.0.1; python_version < "3.11"\']\n',
        encoding="utf-8",
    )
    (repo / "src" / "herbarium" / "__init__.py").write_text(
        '"""Package init."""\n\nVERSION = "0.1.0"\n',
        encoding="utf-8",
    )
    (repo / "src" / "herbarium" / "engine.py").write_text(
        "\n".join(f"def step_{idx}() -> int:\n    return {idx}" for idx in range(15))
        + "\n",
        encoding="utf-8",
    )
    (repo / "src" / "herbarium" / "ui.ts").write_text(
        "export const label: string = 'canopy';\nexport function ping(): number { return 1; }\n",
        encoding="utf-8",
    )
    (repo / "tests" / "test_engine.py").write_text(
        "\n".join(f"def test_step_{idx}() -> None:\n    assert {idx} >= 0" for idx in range(10))
        + "\n",
        encoding="utf-8",
    )
    (repo / "README.md").write_text(
        "# Herbarium\n\nA living zero-dependency botanical test fixture.\n",
        encoding="utf-8",
    )
    # Ignored directory & binary file must never be counted.
    (repo / "node_modules" / "pkg" / "index.js").write_text(
        "console.log('ignored');\n" * 50,
        encoding="utf-8",
    )
    (repo / "src" / "herbarium" / "compiled.py").write_bytes(b"\x00\x01\x02binary")

    dna = extract_repo_dna(repo)

    assert dna.repo_name == "sample-herbarium"
    assert "/" not in dna.repo_name
    assert dna.is_zero_dep is True
    assert dna.dependency_count == 0
    assert dna.manifest_found is True
    assert dna.git.is_git_repo is False
    assert dna.git.total_commits == 0
    assert dna.source_loc == 34
    assert dna.test_loc == 20
    assert dna.doc_loc == 2
    assert dna.test_files == 1
    assert dna.test_to_source_ratio == pytest.approx(20 / 34)

    detected_names = {lang.name for lang in dna.languages}
    assert "Python" in detected_names
    assert "TypeScript" in detected_names
    assert "Markdown" in detected_names
    assert "JavaScript" not in detected_names


def test_detect_dependencies_across_ecosystems(tmp_path: Path) -> None:
    """Verify runtime dependency counting across pyproject, package.json, Cargo, and Go."""
    repo = tmp_path / "multi-manifest"
    repo.mkdir()
    (repo / "app.py").write_text("x = 1\n", encoding="utf-8")
    (repo / "pyproject.toml").write_text(
        '[project]\nname = "app"\ndependencies = ["httpx>=0.27", "pydantic>=2.0"]\n',
        encoding="utf-8",
    )
    (repo / "package.json").write_text(
        json.dumps(
            {
                "name": "web",
                "dependencies": {"react": "^19.0.0"},
                "devDependencies": {"vitest": "1.0"},
            }
        ),
        encoding="utf-8",
    )
    (repo / "Cargo.toml").write_text(
        '[package]\nname = "core"\n[dependencies]\nserde = "1.0"\n',
        encoding="utf-8",
    )
    (repo / "go.mod").write_text(
        "module example.com/mesh\n\ngo 1.22\n\nrequire (\n"
        "    golang.org/x/sync v0.7.0\n"
        "    golang.org/x/sys v0.20.0 // indirect\n"
        ")\n",
        encoding="utf-8",
    )

    dna = extract_repo_dna(repo)
    assert dna.manifest_found is True
    assert dna.dependency_count == 5
    assert dna.is_zero_dep is False


@pytest.mark.parametrize(
    ("active_hour", "expected_phase"),
    [
        (23, "midnight_nebula"),
        (2, "midnight_nebula"),
        (7, "dawn_aurora"),
        (14, "solar_canopy"),
        (20, "twilight_ember"),
    ],
)
def test_classify_sky_phase_buckets(active_hour: int, expected_phase: str) -> None:
    """Verify circadian commit histogram maps to the four canonical biome sky phases."""
    hist = [0] * 24
    hist[active_hour] = 12
    assert classify_sky_phase(hist) == expected_phase


def test_git_telemetry_extraction_and_strict_anonymity(tmp_path: Path) -> None:
    """Verify git history parsing counts anonymous contributors without leaking identities."""
    repo = tmp_path / "secret-garden"
    repo.mkdir()
    (repo / "garden.py").write_text("def bloom() -> str:\n    return 'ok'\n", encoding="utf-8")

    subprocess.run(["git", "-C", str(repo), "init", "-q"], check=True)

    commits = [
        ("Synthetic One", "synth-alpha@example.invalid", "2026-03-10T23:15:00+00:00", "init"),
        ("Synthetic Two", "synth-beta@example.invalid", "2026-03-11T01:40:00+00:00", "grow"),
        ("Synthetic One", "SYNTH-ALPHA@example.invalid", "2026-03-12T22:05:00+00:00", "prune"),
    ]
    for idx, (author_name, author_email, iso_date, msg) in enumerate(commits):
        (repo / "garden.py").write_text(
            f"def bloom() -> int:\n    return {idx}\n",
            encoding="utf-8",
        )
        subprocess.run(["git", "-C", str(repo), "add", "garden.py"], check=True)
        env = {
            **os.environ,
            "GIT_AUTHOR_DATE": iso_date,
            "GIT_COMMITTER_DATE": iso_date,
        }
        subprocess.run(
            [
                "git",
                "-C",
                str(repo),
                "-c",
                f"user.name={author_name}",
                "-c",
                f"user.email={author_email}",
                "commit",
                "-q",
                "-m",
                msg,
            ],
            env=env,
            check=True,
        )

    dna = extract_repo_dna(repo)
    assert dna.git.is_git_repo is True
    assert dna.git.total_commits == 3
    assert dna.git.active_days == 3
    assert dna.git.contributors_count == 2
    assert dna.git.sky_phase == "midnight_nebula"
    assert sum(dna.git.daily_pulse_30d) == 3

    # Guarantee zero identity or filesystem path leakage across all outputs!
    outputs = [
        json.dumps(dna.to_dict()),
        render_terrarium_svg(dna),
        render_badge_svg(dna),
        render_terminal_terrarium(dna, no_color=True),
    ]
    forbidden_substrings = (
        "synth-alpha",
        "synth-beta",
        "Synthetic One",
        "Synthetic Two",
        "example.invalid",
        str(tmp_path),
    )
    for rendered in outputs:
        for forbidden in forbidden_substrings:
            assert forbidden not in rendered


def test_dna_seed_determinism_and_override(tmp_path: Path) -> None:
    """Verify DNA seeds are deterministic and respond cleanly to explicit seed overrides."""
    repo = tmp_path / "bonsai"
    repo.mkdir()
    (repo / "main.rs").write_text("fn main() {}\n", encoding="utf-8")

    dna_a = extract_repo_dna(repo)
    dna_b = extract_repo_dna(repo)
    dna_seeded = extract_repo_dna(repo, seed_override="cosmic-lotus")

    assert dna_a.dna_seed == dna_b.dna_seed
    assert len(dna_a.dna_seed) == 64
    assert dna_seeded.dna_seed != dna_a.dna_seed


def test_demo_presets_and_invalid_archetype() -> None:
    """Verify all built-in showcase archetypes construct valid RepoDNA."""
    for name in DEMO_ARCHETYPES:
        demo = build_demo_dna(name)
        assert demo.total_loc > 0
        assert len(demo.languages) >= 3
        assert len(demo.git.circadian_histogram) == 24
        assert len(demo.git.daily_pulse_30d) == 30

    with pytest.raises(ValueError, match="Unknown demo archetype"):
        build_demo_dna("necromancer")


def test_extract_missing_or_file_path_errors(tmp_path: Path) -> None:
    """Verify clear exceptions when scanning nonexistent paths or plain files."""
    with pytest.raises(FileNotFoundError):
        extract_repo_dna(tmp_path / "does-not-exist")

    plain_file = tmp_path / "note.txt"
    plain_file.write_text("hello\n", encoding="utf-8")
    with pytest.raises(NotADirectoryError):
        extract_repo_dna(plain_file)
