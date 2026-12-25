"""Shared episode helpers: the episode root, episode.json and ffprobe.

Every script in scripts/ runs from the episode root (`python -B scripts/<x>.py`) and imports
this module from its own folder, so the episode can live anywhere.
"""
from __future__ import annotations

import json
import subprocess
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
RUCHE_SCRIPTS = Path.home() / ".claude" / "skills" / "ruche" / "scripts"
RUNPOD_SCRIPTS = Path.home() / ".claude" / "skills" / "train-anime-model" / "scripts"


def episode(root: Path = ROOT) -> dict[str, Any]:
    """episode.json of this episode (number, slug, out_name, spend cap, allowed models)."""
    path = root / "episode.json"
    if not path.exists():
        raise SystemExit(f"episode.json not found at {path}")
    return json.loads(path.read_text(encoding="utf-8"))


def out_name(root: Path = ROOT) -> str:
    return episode(root)["out_name"]


def load_json(path: Path, default: Any = None) -> Any:
    if path.exists():
        return json.loads(path.read_text(encoding="utf-8"))
    return default


def ffprobe_duration(path: Path) -> float | None:
    """Duration in seconds via ffprobe, or None if the file is missing or unreadable."""
    try:
        result = subprocess.run(
            ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(path)],
            capture_output=True, text=True, check=True,
        )
        return float(result.stdout.strip().strip(","))
    except (subprocess.CalledProcessError, ValueError, FileNotFoundError):
        return None
