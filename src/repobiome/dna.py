"""Deterministic, privacy-safe repository DNA extraction engine."""

from __future__ import annotations

import hashlib
import importlib
import json
import os
import re
import subprocess
import sys
from collections.abc import Sequence
from dataclasses import dataclass
from datetime import date, timedelta
from pathlib import Path
from typing import Any, Literal


def _loads_toml(raw: str) -> dict[str, Any]:
    module_name = "tomllib" if sys.version_info >= (3, 11) else "tomli"
    toml_mod = importlib.import_module(module_name)
    data = toml_mod.loads(raw)
    return data if isinstance(data, dict) else {}

SkyPhase = Literal[
    "midnight_nebula",
    "dawn_aurora",
    "solar_canopy",
    "twilight_ember",
]

SKY_PHASE_LABELS: dict[SkyPhase, str] = {
    "midnight_nebula": "Midnight Nebula",
    "dawn_aurora": "Dawn Aurora",
    "solar_canopy": "Solar Canopy",
    "twilight_ember": "Twilight Ember",
}

DEMO_ARCHETYPES: tuple[str, ...] = (
    "alchemist",
    "sentinel",
    "chronomancer",
    "polyglot",
)


@dataclass(frozen=True)
class LanguageSpec:
    """Visual and semantic metadata for a programming or markup language."""

    name: str
    color: str
    glow: str
    is_code: bool = True


@dataclass(frozen=True)
class LanguageStat:
    """Aggregated LOC and file count for a single detected language."""

    name: str
    color: str
    glow: str
    loc: int
    files: int
    share: float
    is_code: bool

    def to_dict(self) -> dict[str, Any]:
        """Serialize language statistics to a JSON-friendly dictionary."""
        return {
            "name": self.name,
            "color": self.color,
            "glow": self.glow,
            "loc": self.loc,
            "files": self.files,
            "share": round(self.share, 4),
            "is_code": self.is_code,
        }


@dataclass(frozen=True)
class GitTelemetry:
    """Anonymous aggregate Git history signals (never stores names or emails)."""

    is_git_repo: bool
    total_commits: int
    active_days: int
    contributors_count: int
    circadian_histogram: tuple[int, ...]
    daily_pulse_30d: tuple[int, ...]
    sky_phase: SkyPhase

    def to_dict(self) -> dict[str, Any]:
        """Serialize anonymous Git telemetry to a JSON-friendly dictionary."""
        return {
            "is_git_repo": self.is_git_repo,
            "total_commits": self.total_commits,
            "active_days": self.active_days,
            "contributors_count": self.contributors_count,
            "circadian_histogram": list(self.circadian_histogram),
            "daily_pulse_30d": list(self.daily_pulse_30d),
            "sky_phase": self.sky_phase,
            "sky_phase_label": SKY_PHASE_LABELS[self.sky_phase],
        }


@dataclass(frozen=True)
class RepoDNA:
    """Complete privacy-safe structural and temporal DNA of a repository."""

    repo_name: str
    total_loc: int
    source_loc: int
    test_loc: int
    doc_loc: int
    total_files: int
    test_files: int
    max_depth: int
    module_count: int
    test_to_source_ratio: float
    dependency_count: int
    manifest_found: bool
    is_zero_dep: bool
    languages: tuple[LanguageStat, ...]
    git: GitTelemetry
    dna_seed: str

    def to_dict(self) -> dict[str, Any]:
        """Serialize repository DNA to a JSON-friendly dictionary."""
        return {
            "repo_name": self.repo_name,
            "total_loc": self.total_loc,
            "source_loc": self.source_loc,
            "test_loc": self.test_loc,
            "doc_loc": self.doc_loc,
            "total_files": self.total_files,
            "test_files": self.test_files,
            "max_depth": self.max_depth,
            "module_count": self.module_count,
            "test_to_source_ratio": round(self.test_to_source_ratio, 4),
            "dependency_count": self.dependency_count,
            "manifest_found": self.manifest_found,
            "is_zero_dep": self.is_zero_dep,
            "languages": [lang.to_dict() for lang in self.languages],
            "git": self.git.to_dict(),
            "dna_seed": self.dna_seed,
        }


LANGUAGE_SPECS: dict[str, LanguageSpec] = {
    "Python": LanguageSpec("Python", "#38bdf8", "#7dd3fc", True),
    "TypeScript": LanguageSpec("TypeScript", "#60a5fa", "#93c5fd", True),
    "JavaScript": LanguageSpec("JavaScript", "#facc15", "#fde047", True),
    "Rust": LanguageSpec("Rust", "#fb923c", "#fdba74", True),
    "Go": LanguageSpec("Go", "#2dd4bf", "#5eead4", True),
    "C": LanguageSpec("C", "#94a3b8", "#cbd5e1", True),
    "C++": LanguageSpec("C++", "#f472b6", "#f9a8d4", True),
    "C#": LanguageSpec("C#", "#a78bfa", "#c4b5fd", True),
    "Java": LanguageSpec("Java", "#f87171", "#fca5a5", True),
    "Kotlin": LanguageSpec("Kotlin", "#c084fc", "#d8b4fe", True),
    "Swift": LanguageSpec("Swift", "#fb7185", "#fda4af", True),
    "Ruby": LanguageSpec("Ruby", "#e11d48", "#fb7185", True),
    "PHP": LanguageSpec("PHP", "#818cf8", "#a5b4fc", True),
    "Shell": LanguageSpec("Shell", "#4ade80", "#86efac", True),
    "Lua": LanguageSpec("Lua", "#3b82f6", "#60a5fa", True),
    "Zig": LanguageSpec("Zig", "#f59e0b", "#fcd34d", True),
    "Elixir": LanguageSpec("Elixir", "#d946ef", "#f0abfc", True),
    "Haskell": LanguageSpec("Haskell", "#a855f7", "#d8b4fe", True),
    "Scala": LanguageSpec("Scala", "#ef4444", "#fca5a5", True),
    "Dart": LanguageSpec("Dart", "#06b6d4", "#67e8f9", True),
    "R": LanguageSpec("R", "#38bdf8", "#bae6fd", True),
    "SQL": LanguageSpec("SQL", "#22d3ee", "#67e8f9", True),
    "HTML": LanguageSpec("HTML", "#f97316", "#fdba74", False),
    "CSS": LanguageSpec("CSS", "#ec4899", "#f9a8d4", False),
    "Vue/Svelte": LanguageSpec("Vue/Svelte", "#10b981", "#6ee7b7", True),
    "Markdown": LanguageSpec("Markdown", "#cbd5e1", "#f1f5f9", False),
    "Config": LanguageSpec("Config", "#64748b", "#94a3b8", False),
}

EXTENSION_TO_LANGUAGE: dict[str, str] = {
    ".py": "Python",
    ".pyi": "Python",
    ".ts": "TypeScript",
    ".tsx": "TypeScript",
    ".mts": "TypeScript",
    ".cts": "TypeScript",
    ".js": "JavaScript",
    ".jsx": "JavaScript",
    ".mjs": "JavaScript",
    ".cjs": "JavaScript",
    ".rs": "Rust",
    ".go": "Go",
    ".c": "C",
    ".h": "C",
    ".cpp": "C++",
    ".cc": "C++",
    ".cxx": "C++",
    ".hpp": "C++",
    ".hh": "C++",
    ".hxx": "C++",
    ".cs": "C#",
    ".java": "Java",
    ".kt": "Kotlin",
    ".kts": "Kotlin",
    ".swift": "Swift",
    ".rb": "Ruby",
    ".php": "PHP",
    ".sh": "Shell",
    ".bash": "Shell",
    ".zsh": "Shell",
    ".fish": "Shell",
    ".lua": "Lua",
    ".zig": "Zig",
    ".ex": "Elixir",
    ".exs": "Elixir",
    ".hs": "Haskell",
    ".scala": "Scala",
    ".dart": "Dart",
    ".r": "R",
    ".sql": "SQL",
    ".html": "HTML",
    ".htm": "HTML",
    ".css": "CSS",
    ".scss": "CSS",
    ".sass": "CSS",
    ".less": "CSS",
    ".vue": "Vue/Svelte",
    ".svelte": "Vue/Svelte",
    ".md": "Markdown",
    ".mdx": "Markdown",
    ".rst": "Markdown",
    ".toml": "Config",
    ".yaml": "Config",
    ".yml": "Config",
}

SPECIAL_FILENAME_TO_LANGUAGE: dict[str, str] = {
    "makefile": "Shell",
    "dockerfile": "Shell",
    "justfile": "Shell",
}

IGNORED_DIRS: frozenset[str] = frozenset(
    {
        ".git",
        ".hg",
        ".svn",
        "node_modules",
        ".venv",
        "venv",
        "env",
        "__pycache__",
        ".mypy_cache",
        ".pytest_cache",
        ".ruff_cache",
        ".tox",
        ".nox",
        "dist",
        "build",
        "target",
        "vendor",
        ".next",
        ".nuxt",
        "coverage",
        "htmlcov",
        ".idea",
        ".vscode",
        ".cache",
        ".eggs",
    }
)

IGNORED_FILES: frozenset[str] = frozenset(
    {
        "package-lock.json",
        "pnpm-lock.yaml",
        "yarn.lock",
        "uv.lock",
        "poetry.lock",
        "cargo.lock",
        "gemfile.lock",
        "composer.lock",
    }
)

TEST_DIR_NAMES: frozenset[str] = frozenset(
    {"test", "tests", "__tests__", "spec", "specs"}
)

_MAX_FILE_BYTES = 2 * 1024 * 1024
_STDLIB_BACKPORT_PACKAGES: frozenset[str] = frozenset(
    {"tomli", "typing-extensions", "typing_extensions", "exceptiongroup"}
)


def classify_sky_phase(circadian_histogram: Sequence[int]) -> SkyPhase:
    """Classify a 24-hour commit histogram into one of four circadian biome skies."""
    if len(circadian_histogram) != 24 or sum(circadian_histogram) == 0:
        return "midnight_nebula"

    midnight = sum(circadian_histogram[h] for h in (22, 23, 0, 1, 2, 3, 4))
    dawn = sum(circadian_histogram[h] for h in range(5, 11))
    solar = sum(circadian_histogram[h] for h in range(11, 18))
    twilight = sum(circadian_histogram[h] for h in range(18, 22))

    buckets: tuple[tuple[int, SkyPhase], ...] = (
        (midnight, "midnight_nebula"),
        (dawn, "dawn_aurora"),
        (solar, "solar_canopy"),
        (twilight, "twilight_ember"),
    )
    best_count = -1
    best_phase: SkyPhase = "midnight_nebula"
    for count, phase in buckets:
        if count > best_count:
            best_count = count
            best_phase = phase
    return best_phase


def _sanitize_repo_name(raw_name: str) -> str:
    """Normalize repository display name without ever leaking directory hierarchy."""
    cleaned = raw_name.strip().replace("\\", "/").rstrip("/")
    if "/" in cleaned:
        cleaned = cleaned.rsplit("/", 1)[-1]
    cleaned = re.sub(r"[\x00-\x1f\x7f]+", "", cleaned)
    return cleaned or "unnamed-biome"


def _is_test_file(rel_parts: tuple[str, ...]) -> bool:
    """Determine whether a relative path belongs to automated test suites."""
    lowered_dirs = [part.lower() for part in rel_parts[:-1]]
    if any(part in TEST_DIR_NAMES for part in lowered_dirs):
        return True

    filename = rel_parts[-1]
    lower_name = filename.lower()
    if lower_name.startswith("test_") or lower_name == "conftest.py":
        return True
    test_suffixes = (
        "_test.py",
        "_test.go",
        "_test.rs",
        ".test.ts",
        ".spec.ts",
        ".test.tsx",
        ".spec.tsx",
        ".test.js",
        ".spec.js",
        ".test.jsx",
        ".spec.jsx",
        "_spec.rb",
    )
    if lower_name.endswith(test_suffixes):
        return True
    return filename.endswith(("Test.java", "Tests.java", "Test.kt", "Tests.cs"))


def _detect_language(filename: str) -> LanguageSpec | None:
    """Map a filename to its curated LanguageSpec if recognized."""
    lower_name = filename.lower()
    if lower_name in IGNORED_FILES:
        return None
    if lower_name in SPECIAL_FILENAME_TO_LANGUAGE:
        return LANGUAGE_SPECS[SPECIAL_FILENAME_TO_LANGUAGE[lower_name]]
    ext = Path(lower_name).suffix
    lang_key = EXTENSION_TO_LANGUAGE.get(ext)
    if lang_key is None:
        return None
    return LANGUAGE_SPECS[lang_key]


def _count_nonempty_lines(file_path: Path) -> int | None:
    """Count non-empty text lines, returning None if binary or unreadable."""
    try:
        size = file_path.stat().st_size
        if size > _MAX_FILE_BYTES:
            return None
        raw = file_path.read_bytes()
    except OSError:
        return None

    if b"\x00" in raw[:4096]:
        return None

    text = raw.decode("utf-8", errors="replace")
    return sum(1 for line in text.splitlines() if line.strip())


def _is_legacy_python_backport(requirement: str) -> bool:
    """Return True if a PEP 508 string is purely a Python <3.11 stdlib polyfill."""
    if ";" not in requirement:
        return False
    pkg_part, marker_part = requirement.split(";", 1)
    pkg_match = re.match(r"^\s*([A-Za-z0-9_.-]+)", pkg_part)
    if pkg_match is None:
        return False
    pkg_name = pkg_match.group(1).lower()
    if pkg_name not in _STDLIB_BACKPORT_PACKAGES:
        return False
    return bool(re.search(r"python_version\s*<\s*['\"]3\.1[01]['\"]", marker_part))


def _detect_dependencies(root: Path) -> tuple[int, bool]:
    """Inspect standard project manifests and return (runtime_dep_count, manifest_found)."""
    total_deps = 0
    found = False

    pyproject_path = root / "pyproject.toml"
    if pyproject_path.is_file():
        try:
            data = _loads_toml(pyproject_path.read_text(encoding="utf-8"))
            found = True
            project_section = data.get("project")
            if isinstance(project_section, dict):
                deps = project_section.get("dependencies", [])
                if isinstance(deps, list):
                    for item in deps:
                        is_valid_dep = (
                            isinstance(item, str)
                            and bool(item.strip())
                            and not _is_legacy_python_backport(item)
                        )
                        if is_valid_dep:
                            total_deps += 1
            tool_section = data.get("tool")
            if isinstance(tool_section, dict):
                poetry_section = tool_section.get("poetry")
                if isinstance(poetry_section, dict):
                    poetry_deps = poetry_section.get("dependencies")
                    if isinstance(poetry_deps, dict):
                        total_deps += sum(
                            1 for key in poetry_deps if str(key).lower() != "python"
                        )
        except (OSError, ValueError):
            pass

    package_json_path = root / "package.json"
    if package_json_path.is_file():
        try:
            pkg_data = json.loads(package_json_path.read_text(encoding="utf-8"))
            if isinstance(pkg_data, dict):
                found = True
                js_deps = pkg_data.get("dependencies")
                if isinstance(js_deps, dict):
                    total_deps += len(js_deps)
        except (OSError, ValueError):
            pass

    cargo_path = root / "Cargo.toml"
    if cargo_path.is_file():
        try:
            cargo_data = _loads_toml(cargo_path.read_text(encoding="utf-8"))
            found = True
            cargo_deps = cargo_data.get("dependencies")
            if isinstance(cargo_deps, dict):
                total_deps += len(cargo_deps)
        except (OSError, ValueError):
            pass

    gomod_path = root / "go.mod"
    if gomod_path.is_file():
        try:
            gomod_text = gomod_path.read_text(encoding="utf-8")
            found = True
            in_block = False
            for raw_line in gomod_text.splitlines():
                line = raw_line.split("//", 1)[0].strip()
                if not line:
                    continue
                if line.startswith("require ("):
                    in_block = True
                    continue
                if in_block and line == ")":
                    in_block = False
                    continue
                is_require = in_block or (
                    line.startswith("require ") and "(" not in line
                )
                if is_require and "// indirect" not in raw_line:
                    total_deps += 1
        except OSError:
            pass

    req_path = root / "requirements.txt"
    if not pyproject_path.is_file() and req_path.is_file():
        try:
            req_lines = req_path.read_text(encoding="utf-8").splitlines()
            found = True
            for raw_line in req_lines:
                stripped = raw_line.strip()
                if stripped and not stripped.startswith(("#", "-")):
                    total_deps += 1
        except OSError:
            pass

    return total_deps, found


def _fallback_git_telemetry(seed_key: str) -> GitTelemetry:
    """Return clean zeroed GitTelemetry when directory has no Git history."""
    digest = hashlib.sha256(seed_key.encode("utf-8")).digest()
    phases: tuple[SkyPhase, ...] = (
        "midnight_nebula",
        "dawn_aurora",
        "solar_canopy",
        "twilight_ember",
    )
    chosen_phase = phases[digest[0] % len(phases)]
    return GitTelemetry(
        is_git_repo=False,
        total_commits=0,
        active_days=0,
        contributors_count=0,
        circadian_histogram=(0,) * 24,
        daily_pulse_30d=(0,) * 30,
        sky_phase=chosen_phase,
    )


def _extract_git_telemetry(root: Path, seed_key: str) -> GitTelemetry:
    """Extract anonymous aggregate commit rhythms from local `.git` metadata."""
    if not (root / ".git").exists():
        return _fallback_git_telemetry(seed_key)

    try:
        proc = subprocess.run(
            [
                "git",
                "-C",
                str(root),
                "log",
                "--no-color",
                "-n",
                "5000",
                "--date=format:%H|%Y-%m-%d",
                "--format=%ae%x09%ad",
            ],
            capture_output=True,
            text=True,
            timeout=5,
            check=False,
        )
    except (OSError, subprocess.SubprocessError):
        return _fallback_git_telemetry(seed_key)

    if proc.returncode != 0 or not proc.stdout.strip():
        return _fallback_git_telemetry(seed_key)

    hours = [0] * 24
    day_counts: dict[date, int] = {}
    anon_authors: set[bytes] = set()
    total_commits = 0

    for line in proc.stdout.splitlines():
        if "\t" not in line:
            continue
        raw_identity, raw_date = line.split("\t", 1)
        if "|" not in raw_date:
            continue
        hour_str, day_str = raw_date.strip().split("|", 1)
        try:
            hour_val = int(hour_str)
            day_val = date.fromisoformat(day_str)
        except ValueError:
            continue
        if not (0 <= hour_val <= 23):
            continue

        total_commits += 1
        hours[hour_val] += 1
        day_counts[day_val] = day_counts.get(day_val, 0) + 1

        normalized_id = raw_identity.strip().lower()
        if normalized_id:
            # Immediately one-way hash identity in memory and discard raw text.
            anon_authors.add(
                hashlib.sha256(normalized_id.encode("utf-8")).digest()[:12]
            )

    if total_commits == 0 or not day_counts:
        return _fallback_git_telemetry(seed_key)

    latest_day = max(day_counts)
    start_day = latest_day - timedelta(days=29)
    pulse_30d = tuple(
        day_counts.get(start_day + timedelta(days=offset), 0) for offset in range(30)
    )
    histogram = tuple(hours)

    return GitTelemetry(
        is_git_repo=True,
        total_commits=total_commits,
        active_days=len(day_counts),
        contributors_count=max(1, len(anon_authors)),
        circadian_histogram=histogram,
        daily_pulse_30d=pulse_30d,
        sky_phase=classify_sky_phase(histogram),
    )


def compute_dna_seed(
    repo_name: str,
    total_loc: int,
    languages: Sequence[LanguageStat],
    sky_phase: SkyPhase,
    seed_override: str | None = None,
) -> str:
    """Compute a deterministic 64-char SHA-256 visual genome digest."""
    if seed_override is not None and seed_override.strip():
        payload = f"override:{seed_override.strip()}:{repo_name}:{sky_phase}"
    else:
        lang_sig = ",".join(f"{lang.name}:{lang.loc}" for lang in languages[:8])
        payload = f"dna:{repo_name}:{total_loc}:{lang_sig}:{sky_phase}"
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()


def extract_repo_dna(
    path: str | Path,
    *,
    repo_name: str | None = None,
    seed_override: str | None = None,
) -> RepoDNA:
    """Walk a repository directory and extract its privacy-safe structural DNA."""
    root = Path(path).resolve()
    if not root.exists():
        raise FileNotFoundError(f"Target repository path does not exist: {path}")
    if not root.is_dir():
        raise NotADirectoryError(f"Target repository path is not a directory: {path}")

    safe_name = _sanitize_repo_name(repo_name if repo_name else root.name)

    lang_loc: dict[str, int] = {}
    lang_files: dict[str, int] = {}
    total_loc = 0
    source_loc = 0
    test_loc = 0
    doc_loc = 0
    total_files = 0
    test_files = 0
    max_depth = 0
    code_modules: set[str] = set()

    for current_dir, dirnames, filenames in os.walk(root, topdown=True):
        dirnames[:] = sorted(
            d
            for d in dirnames
            if d not in IGNORED_DIRS
            and not d.endswith(".egg-info")
            and not d.startswith(".git")
        )

        rel_dir = Path(current_dir).relative_to(root)
        dir_parts = rel_dir.parts

        for filename in sorted(filenames):
            spec = _detect_language(filename)
            if spec is None:
                continue

            file_path = Path(current_dir) / filename
            if file_path.is_symlink():
                continue

            loc = _count_nonempty_lines(file_path)
            if loc is None:
                continue

            rel_parts = (*dir_parts, filename)
            depth = len(rel_parts)
            if depth > max_depth:
                max_depth = depth

            total_files += 1
            total_loc += loc
            lang_loc[spec.name] = lang_loc.get(spec.name, 0) + loc
            lang_files[spec.name] = lang_files.get(spec.name, 0) + 1

            is_test = _is_test_file(rel_parts)
            if spec.name == "Markdown":
                doc_loc += loc
            elif is_test and spec.is_code:
                test_files += 1
                test_loc += loc
            elif spec.is_code:
                source_loc += loc
                stem = Path(filename).stem
                if stem != "__init__":
                    module_key = "/".join((*dir_parts, stem))
                elif dir_parts:
                    module_key = "/".join(dir_parts)
                else:
                    module_key = stem
                code_modules.add(module_key)

    sorted_langs = sorted(
        lang_loc.items(),
        key=lambda item: (-item[1], item[0]),
    )
    denom = max(total_loc, 1)
    language_stats = tuple(
        LanguageStat(
            name=name,
            color=LANGUAGE_SPECS[name].color,
            glow=LANGUAGE_SPECS[name].glow,
            loc=loc_val,
            files=lang_files[name],
            share=loc_val / denom,
            is_code=LANGUAGE_SPECS[name].is_code,
        )
        for name, loc_val in sorted_langs
        if loc_val > 0
    )

    test_ratio = test_loc / max(source_loc, 1) if source_loc > 0 else 0.0
    dep_count, manifest_found = _detect_dependencies(root)
    is_zero_dep = dep_count == 0 and (manifest_found or source_loc > 0)

    git_telemetry = _extract_git_telemetry(root, seed_override or safe_name)
    dna_seed = compute_dna_seed(
        safe_name,
        total_loc,
        language_stats,
        git_telemetry.sky_phase,
        seed_override=seed_override,
    )

    return RepoDNA(
        repo_name=safe_name,
        total_loc=total_loc,
        source_loc=source_loc,
        test_loc=test_loc,
        doc_loc=doc_loc,
        total_files=total_files,
        test_files=test_files,
        max_depth=max_depth,
        module_count=len(code_modules),
        test_to_source_ratio=test_ratio,
        dependency_count=dep_count,
        manifest_found=manifest_found,
        is_zero_dep=is_zero_dep,
        languages=language_stats,
        git=git_telemetry,
        dna_seed=dna_seed,
    )


def build_demo_dna(
    archetype: str = "alchemist",
    *,
    seed_override: str | None = None,
) -> RepoDNA:
    """Build a curated, deterministic demo RepoDNA preset for instant previewing."""
    key = archetype.strip().lower()
    if key not in DEMO_ARCHETYPES:
        valid = ", ".join(DEMO_ARCHETYPES)
        raise ValueError(f"Unknown demo archetype '{archetype}'. Choose from: {valid}")

    if key == "alchemist":
        repo_name = "repobiome"
        raw_langs = [
            ("Python", 1840, 8),
            ("Markdown", 320, 5),
            ("Config", 110, 4),
            ("Shell", 65, 2),
        ]
        hours = (
            6, 4, 2, 1, 0, 1, 3, 5, 8, 12, 16, 14,
            11, 15, 18, 17, 14, 12, 19, 24, 29, 34, 28, 15,
        )
        pulse = (
            1, 0, 2, 3, 1, 0, 4, 5, 2, 3, 6, 4, 2, 1, 5,
            7, 4, 3, 6, 8, 5, 4, 9, 6, 7, 11, 8, 10, 12, 14,
        )
        source_loc, test_loc, doc_loc = 1265, 640, 320
        dep_count, is_zero_dep = 0, True
        commits, active_days, contributors = 148, 42, 4
        max_depth, module_count = 4, 9
    elif key == "sentinel":
        repo_name = "ironwood-core"
        raw_langs = [
            ("Rust", 4620, 24),
            ("Python", 980, 9),
            ("Shell", 210, 4),
            ("Markdown", 540, 6),
        ]
        hours = (
            1, 0, 0, 0, 1, 4, 9, 16, 24, 31, 35, 38,
            34, 41, 39, 36, 28, 19, 11, 7, 4, 2, 1, 1,
        )
        pulse = (
            4, 5, 6, 3, 7, 8, 5, 6, 9, 7, 8, 10, 6, 5, 8,
            9, 11, 7, 8, 10, 12, 9, 8, 11, 13, 10, 9, 12, 14, 11,
        )
        source_loc, test_loc, doc_loc = 3310, 2500, 540
        dep_count, is_zero_dep = 2, False
        commits, active_days, contributors = 382, 96, 7
        max_depth, module_count = 5, 18
    elif key == "chronomancer":
        repo_name = "astral-engine"
        raw_langs = [
            ("TypeScript", 3180, 19),
            ("Rust", 1420, 8),
            ("CSS", 460, 5),
            ("Markdown", 290, 3),
        ]
        hours = (
            38, 42, 31, 19, 9, 2, 0, 0, 1, 3, 5, 7,
            8, 9, 11, 10, 12, 14, 18, 25, 33, 44, 49, 45,
        )
        pulse = (
            0, 2, 5, 8, 1, 0, 0, 4, 9, 12, 3, 0, 6, 11, 14,
            2, 0, 7, 13, 15, 4, 1, 8, 16, 19, 5, 2, 11, 18, 22,
        )
        source_loc, test_loc, doc_loc = 3240, 1360, 290
        dep_count, is_zero_dep = 3, False
        commits, active_days, contributors = 435, 78, 3
        max_depth, module_count = 5, 16
    else:  # polyglot
        repo_name = "coral-mesh"
        raw_langs = [
            ("Go", 2150, 14),
            ("TypeScript", 1890, 15),
            ("Python", 1540, 11),
            ("Rust", 1280, 8),
            ("SQL", 520, 5),
            ("Markdown", 480, 6),
        ]
        hours = (
            4, 2, 1, 1, 2, 6, 11, 15, 18, 21, 22, 20,
            19, 23, 25, 27, 29, 32, 38, 42, 39, 31, 16, 8,
        )
        pulse = (
            6, 8, 7, 9, 11, 8, 5, 10, 12, 14, 9, 7, 11, 15, 13,
            10, 8, 14, 16, 12, 11, 9, 15, 18, 14, 13, 17, 19, 16, 21,
        )
        source_loc, test_loc, doc_loc = 4920, 2460, 480
        dep_count, is_zero_dep = 4, False
        commits, active_days, contributors = 452, 114, 12
        max_depth, module_count = 6, 26

    total_loc = sum(item[1] for item in raw_langs)
    total_files = sum(item[2] for item in raw_langs)
    languages = tuple(
        LanguageStat(
            name=name,
            color=LANGUAGE_SPECS[name].color,
            glow=LANGUAGE_SPECS[name].glow,
            loc=loc_val,
            files=f_cnt,
            share=loc_val / total_loc,
            is_code=LANGUAGE_SPECS[name].is_code,
        )
        for name, loc_val, f_cnt in raw_langs
    )
    sky_phase = classify_sky_phase(hours)
    git = GitTelemetry(
        is_git_repo=True,
        total_commits=commits,
        active_days=active_days,
        contributors_count=contributors,
        circadian_histogram=hours,
        daily_pulse_30d=pulse,
        sky_phase=sky_phase,
    )
    dna_seed = compute_dna_seed(
        repo_name,
        total_loc,
        languages,
        sky_phase,
        seed_override=seed_override,
    )
    return RepoDNA(
        repo_name=repo_name,
        total_loc=total_loc,
        source_loc=source_loc,
        test_loc=test_loc,
        doc_loc=doc_loc,
        total_files=total_files,
        test_files=max(2, total_files // 3),
        max_depth=max_depth,
        module_count=module_count,
        test_to_source_ratio=test_loc / max(source_loc, 1),
        dependency_count=dep_count,
        manifest_found=True,
        is_zero_dep=is_zero_dep,
        languages=languages,
        git=git,
        dna_seed=dna_seed,
    )
