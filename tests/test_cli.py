"""End-to-end CLI integration tests for repobiome."""

from __future__ import annotations

import json
import xml.etree.ElementTree as ET
from pathlib import Path

import pytest

from repobiome.cli import main


def test_cli_generates_svg_badge_and_json_artifacts(tmp_path: Path) -> None:
    """Verify `repobiome PATH --svg --badge --json --quiet` writes valid artifacts."""
    repo = tmp_path / "aurora-kit"
    (repo / "src").mkdir(parents=True)
    (repo / "tests").mkdir()
    (repo / "pyproject.toml").write_text(
        '[project]\nname = "aurora-kit"\nversion = "0.1.0"\ndependencies = []\n',
        encoding="utf-8",
    )
    (repo / "src" / "core.py").write_text(
        "def pulse(value: int) -> int:\n    return value * 2\n",
        encoding="utf-8",
    )
    (repo / "tests" / "test_core.py").write_text(
        "def test_pulse() -> None:\n    assert 2 * 2 == 4\n",
        encoding="utf-8",
    )

    svg_out = tmp_path / "out" / "biome.svg"
    badge_out = tmp_path / "out" / "badge.svg"
    json_out = tmp_path / "out" / "report.json"

    code = main(
        [
            str(repo),
            "--svg",
            str(svg_out),
            "--badge",
            str(badge_out),
            "--json",
            str(json_out),
            "--theme",
            "forest",
            "--quiet",
        ]
    )
    assert code == 0
    assert svg_out.is_file()
    assert badge_out.is_file()
    assert json_out.is_file()

    ET.fromstring(svg_out.read_text(encoding="utf-8"))
    ET.fromstring(badge_out.read_text(encoding="utf-8"))

    report = json.loads(json_out.read_text(encoding="utf-8"))
    assert report["theme"] == "forest"
    assert report["dna"]["repo_name"] == "aurora-kit"
    assert report["dna"]["is_zero_dep"] is True
    assert "soul_level" in report["rpg"]


def test_cli_demo_mode_terminal_output(capsys: pytest.CaptureFixture[str]) -> None:
    """Verify `--demo` and `--name` render the terminal terrarium and Soul Card."""
    code = main(["--demo", "chronomancer", "--name", "nebula-forge", "--no-color"])
    assert code == 0
    captured = capsys.readouterr()
    assert "nebula-forge" in captured.out
    assert "Midnight Chronomancer" in captured.out
    assert "\x1b[" not in captured.out


def test_cli_json_to_stdout(capsys: pytest.CaptureFixture[str]) -> None:
    """Verify `--json -` writes clean machine-readable JSON to stdout."""
    code = main(["--demo", "polyglot", "--json", "-"])
    assert code == 0
    captured = capsys.readouterr()
    parsed = json.loads(captured.out)
    assert parsed["dna"]["repo_name"] == "coral-mesh"
    assert parsed["rpg"]["archetype_title"] == "Polyglot Weaver"


def test_cli_missing_directory_returns_code_2(
    tmp_path: Path,
    capsys: pytest.CaptureFixture[str],
) -> None:
    """Verify missing input directories exit with status code 2 and stderr message."""
    code = main([str(tmp_path / "missing-biome")])
    assert code == 2
    captured = capsys.readouterr()
    assert "error:" in captured.err


def test_self_scan_repobiome_project_root(tmp_path: Path) -> None:
    """Dogfood repobiome on its own source tree and verify zero-dep alchemist profile."""
    project_root = Path(__file__).resolve().parents[1]
    svg_out = tmp_path / "self.svg"
    json_out = tmp_path / "self.json"

    code = main(
        [
            str(project_root),
            "--svg",
            str(svg_out),
            "--json",
            str(json_out),
            "--quiet",
        ]
    )
    assert code == 0
    ET.fromstring(svg_out.read_text(encoding="utf-8"))

    report = json.loads(json_out.read_text(encoding="utf-8"))
    assert report["dna"]["repo_name"] == "repobiome"
    assert report["dna"]["is_zero_dep"] is True
    assert report["dna"]["languages"][0]["name"] == "Python"
    assert report["rpg"]["archetype_title"] == "Zero-Dep Alchemist"

