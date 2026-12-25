#!/usr/bin/env python3
"""AC5: verify audio/voice_stem.wav against video/props.json's timeline and holds.

Prints exactly `STEM_OK dur=<d> timeline=<t> silences=0` and exits 0 only if:
  - the file exists and ffprobe can read its duration,
  - |dur - totalFrames / fps| <= 1.0,
  - dur >= 30,
  - `ffmpeg ... silencedetect=n=-45dB:d=1.2 ... -f null -` exits 0, and
  - every silence it detects lies fully inside one of props.json's `holds` frame ranges.

Otherwise prints `STEM_BAD <reason>` and exits 1. Strict and simple: a silence that only
partially overlaps a hold still fails the check.
"""
from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from pathlib import Path


def bad(reason: str) -> int:
    print(f"STEM_BAD {reason}")
    return 1


def ffprobe_duration(path: Path) -> float | None:
    try:
        result = subprocess.run(
            ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(path)],
            capture_output=True, text=True, check=True,
        )
        return float(result.stdout.strip())
    except (subprocess.CalledProcessError, ValueError, FileNotFoundError):
        return None


SILENCE_START_RE = re.compile(r"silence_start:\s*(-?[0-9.]+)")
SILENCE_END_RE = re.compile(r"silence_end:\s*(-?[0-9.]+)")


def detect_silences(path: Path) -> tuple[int, list[tuple[float, float]]]:
    """Returns (ffmpeg exit code, [(start_s, end_s), ...])."""
    # silencedetect logs silence_start/silence_end at the INFO level, so this call must NOT
    # pass -v error (which would silently swallow every line this function needs to parse).
    result = subprocess.run(
        ["ffmpeg", "-nostats", "-i", str(path), "-af", "silencedetect=n=-45dB:d=1.2",
         "-f", "null", "-"],
        capture_output=True, text=True,
    )
    starts = [float(m.group(1)) for m in SILENCE_START_RE.finditer(result.stderr)]
    ends = [float(m.group(1)) for m in SILENCE_END_RE.finditer(result.stderr)]
    # silence_end only appears once the silence closes; a trailing silence with no
    # silence_end line runs to end of file, which an outside-the-holds check must catch.
    duration = ffprobe_duration(path) or 0.0
    while len(ends) < len(starts):
        ends.append(duration)
    return result.returncode, list(zip(starts, ends))


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", default=None, help="project root (default: this script's project)")
    parser.add_argument("--stem", default=None, help="override path to voice_stem.wav")
    parser.add_argument("--props", default=None, help="override path to video/props.json")
    args = parser.parse_args()

    root = Path(args.root).resolve() if args.root else Path(__file__).resolve().parent.parent
    stem_path = Path(args.stem) if args.stem else root / "audio" / "voice_stem.wav"
    props_path = Path(args.props) if args.props else root / "video" / "props.json"

    if not stem_path.exists():
        return bad(f"{stem_path} not found")
    if not props_path.exists():
        return bad(f"{props_path} not found")

    try:
        props = json.loads(props_path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        return bad(f"{props_path} is not valid JSON: {exc}")

    fps = props["fps"]
    total_frames = props["totalFrames"]
    holds = props.get("holds", [])
    timeline = total_frames / fps

    dur = ffprobe_duration(stem_path)
    if dur is None:
        return bad(f"ffprobe could not read {stem_path}")

    if abs(dur - timeline) > 1.0:
        return bad(f"duration {dur:.2f}s is more than 1.0s from the timeline {timeline:.2f}s")

    if dur < 30:
        return bad(f"duration {dur:.2f}s is under the 30s minimum")

    exit_code, silences = detect_silences(stem_path)
    if exit_code != 0:
        return bad(f"ffmpeg silencedetect exited {exit_code}")

    for start_s, end_s in silences:
        start_frame = round(start_s * fps)
        end_frame = round(end_s * fps)
        inside_a_hold = any(h[0] <= start_frame and end_frame <= h[1] for h in holds)
        if not inside_a_hold:
            return bad(f"silence outside holds: {start_s:.2f}s-{end_s:.2f}s")

    print(f"STEM_OK dur={dur:.2f} timeline={timeline:.2f} silences=0")
    return 0


if __name__ == "__main__":
    sys.exit(main())
