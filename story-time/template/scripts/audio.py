#!/usr/bin/env python3
"""Generate background music and SFX via ElevenLabs (SKILL.md step 5).

Costs ElevenLabs characters. Run with `python -B`; do not call this without
explicit approval. Only `--help` is safe to run without spending anything.
"""
from __future__ import annotations

import argparse
import json
import subprocess
import sys
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
ELEVEN_SKILL_DIR = Path.home() / ".claude" / "skills" / "ruche" / "scripts"
DEFAULT_HOLDS = 2.5 + 3.0  # hook hold + outro hold, seconds

sys.dont_write_bytecode = True
if str(ELEVEN_SKILL_DIR) not in sys.path:
    sys.path.insert(0, str(ELEVEN_SKILL_DIR))

import eleven  # noqa: E402  (sys.path must be set up first)


def ffprobe_duration(path: Path) -> float:
    """Return the duration of an audio file in seconds, via ffprobe."""
    result = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(path)],
        capture_output=True, text=True, check=True,
    )
    return float(result.stdout.strip())


def report(path: Path) -> None:
    duration = ffprobe_duration(path)
    print(f"{path.relative_to(ROOT).as_posix()} {duration:.2f}")


def generate_music(audio_spec: dict[str, Any], total_voice: float, holds: float,
                    key: str, force: bool) -> bool:
    """Generate audio/music.mp3. Returns True on success (or already skipped)."""
    dest = ROOT / "audio" / "music.mp3"
    if dest.exists() and not force:
        print(f"skip {dest.relative_to(ROOT).as_posix()} (exists, use --force)")
        report(dest)
        return True

    prompt = audio_spec["music"]["prompt"]
    seconds = total_voice + holds + 2
    try:
        eleven.music(prompt, seconds, dest, key)
    except Exception as exc:
        print(f"audio.py FAILED music: {exc}", file=sys.stderr)
        return False
    report(dest)
    return True


def generate_sfx(audio_spec: dict[str, Any], key: str, force: bool) -> bool:
    """Generate every audio/sfx/<id>.mp3. Returns True only if all succeeded."""
    sfx_dir = ROOT / "audio" / "sfx"
    sfx_dir.mkdir(parents=True, exist_ok=True)
    ok = True
    for item in audio_spec.get("sfx", []):
        dest = sfx_dir / f"{item['id']}.mp3"
        if dest.exists() and not force:
            print(f"skip {dest.relative_to(ROOT).as_posix()} (exists, use --force)")
            report(dest)
            continue
        try:
            eleven.sfx(item["prompt"], dest, key, seconds=item.get("seconds", 2.0))
        except Exception as exc:
            print(f"audio.py FAILED sfx {item['id']}: {exc}", file=sys.stderr)
            ok = False
            continue
        report(dest)
    return ok


def main() -> int:
    parser = argparse.ArgumentParser(description="Generate ElevenLabs music and SFX for this episode.")
    parser.add_argument("--force", action="store_true", help="regenerate even if the file already exists")
    args = parser.parse_args()

    (ROOT / "audio").mkdir(parents=True, exist_ok=True)

    audio_spec = json.loads((ROOT / "script" / "audio.json").read_text(encoding="utf-8"))
    timing_path = ROOT / "script" / "timing.json"
    if not timing_path.exists():
        print("script/timing.json missing, run scripts/voice.py first", file=sys.stderr)
        return 1
    timing = json.loads(timing_path.read_text(encoding="utf-8"))

    total_voice = timing.get("total")
    if total_voice is None:
        print("script/timing.json has no 'total' key", file=sys.stderr)
        return 1
    holds = timing.get("holds", DEFAULT_HOLDS)

    key = eleven.resolve_key()
    if not key:
        print("ELEVENLABS_API_KEY not found (env or talk2me/.env)", file=sys.stderr)
        return 1

    music_ok = generate_music(audio_spec, total_voice, holds, key, args.force)
    sfx_ok = generate_sfx(audio_spec, key, args.force)

    return 0 if (music_ok and sfx_ok) else 1


if __name__ == "__main__":
    sys.exit(main())
