#!/usr/bin/env python3
"""AC13: verify the final render is a complete, readable, non-black h264 video.

Prints exactly `VIDEO_OK frames=<n> expected=<e> black=0` and exits 0 only if:
  - ffprobe can `-count_frames` the video stream and it is h264,
  - that frame count is within 3 of `format duration * 30`,
  - `ffmpeg -xerror -vf blackdetect=d=1.0:pic_th=0.98:pix_th=0.05 -an -f null -` exits 0 and
    logs no `black_start`.

Otherwise prints `VIDEO_BAD <reason>` and exits 1. Catches a truncated, unreadable or
non-h264 file, a failing ffmpeg pass, or any black segment.
"""
from __future__ import annotations

import argparse
import subprocess
import sys
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
from _ep import out_name  # noqa: E402

FPS = 30


def bad(reason: str) -> int:
    print(f"VIDEO_BAD {reason}")
    return 1


def ffprobe_video_stream(path: Path) -> tuple[str, int] | None:
    """Returns (codec_name, nb_read_frames) or None if unreadable."""
    try:
        result = subprocess.run(
            ["ffprobe", "-v", "error", "-select_streams", "v:0", "-count_frames",
             "-show_entries", "stream=codec_name,nb_read_frames", "-of", "csv=p=0", str(path)],
            capture_output=True, text=True, check=True,
        )
        line = result.stdout.strip().splitlines()[0]
        codec_name, nb_read_frames = [p for p in line.split(",") if p][:2]
        return codec_name, int(nb_read_frames)
    except (subprocess.CalledProcessError, ValueError, IndexError, FileNotFoundError):
        return None


def ffprobe_duration(path: Path) -> float | None:
    try:
        result = subprocess.run(
            ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(path)],
            capture_output=True, text=True, check=True,
        )
        return float(result.stdout.strip())
    except (subprocess.CalledProcessError, ValueError, FileNotFoundError):
        return None


def blackdetect_clean(path: Path) -> tuple[bool, str]:
    """Returns (clean, reason_if_not). blackdetect logs at INFO level, so this call must
    NOT pass -v error or -loglevel error, or every black_start line goes missing."""
    result = subprocess.run(
        ["ffmpeg", "-xerror", "-nostats", "-i", str(path),
         "-vf", "blackdetect=d=1.0:pic_th=0.98:pix_th=0.05", "-an", "-f", "null", "-"],
        capture_output=True, text=True,
    )
    if result.returncode != 0:
        return False, f"ffmpeg -xerror blackdetect exited {result.returncode}"
    for line in result.stderr.splitlines():
        if "black_start" in line:
            return False, f"black segment detected ({line.strip()})"
    return True, ""


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", default=None, help="project root (default: this script's project)")
    parser.add_argument("--file", default=None, help="video to check (default: out/<out_name>.mp4)")
    args = parser.parse_args()

    root = Path(args.root).resolve() if args.root else Path(__file__).resolve().parent.parent
    path = Path(args.file) if args.file else root / "out" / f"{out_name(root)}.mp4"

    if not path.exists():
        return bad(f"{path} not found")

    stream_info = ffprobe_video_stream(path)
    if stream_info is None:
        return bad(f"ffprobe could not read the video stream of {path}")
    codec_name, nb_read_frames = stream_info

    if codec_name != "h264":
        return bad(f"codec is {codec_name!r}, not h264")

    duration = ffprobe_duration(path)
    if duration is None:
        return bad(f"ffprobe could not read the container duration of {path}")

    expected = duration * FPS
    if abs(nb_read_frames - expected) > 3:
        return bad(f"frame count {nb_read_frames} is more than 3 frames from expected {expected:.1f}")

    clean, reason = blackdetect_clean(path)
    if not clean:
        return bad(reason)

    print(f"VIDEO_OK frames={nb_read_frames} expected={round(expected)} black=0")
    return 0


if __name__ == "__main__":
    sys.exit(main())
