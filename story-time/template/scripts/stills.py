#!/usr/bin/env python3
"""Human visual gate: stills of the final video at 0.6 s, every scene's midpoint and the last
second, written to out/stills/final/ (540 px wide). Look at EVERY one with Read and write a
one-line verdict per still in logs/run.md. Uses ffmpeg only: never Remotion on the laptop.

usage: python -B scripts/stills.py [--file out/<out_name>.mp4]
"""
from __future__ import annotations

import argparse
import json
import subprocess
import sys
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
from _ep import ROOT, ffprobe_duration, out_name  # noqa: E402


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--file", default=None)
    args = ap.parse_args()
    video = Path(args.file) if args.file else ROOT / "out" / f"{out_name()}.mp4"
    dur = ffprobe_duration(video)
    if dur is None:
        print(f"STILLS_BAD cannot read {video}")
        return 1
    props = json.loads((ROOT / "video" / "props.json").read_text(encoding="utf-8"))
    fps = props["fps"]
    marks = [("open", 0.6)]
    marks += [(s["id"], (s["start"] + s["frames"] / 2) / fps) for s in props["scenes"]]
    marks += [("last", max(0.0, dur - 0.5))]
    dest = ROOT / "out" / "stills" / "final"
    dest.mkdir(parents=True, exist_ok=True)
    for i, (tag, t) in enumerate(marks):
        out = dest / f"{i:02d}_{tag}_{t:05.2f}s.jpg"
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-ss", f"{t:.2f}", "-i", str(video),
                        "-frames:v", "1", "-vf", "scale=540:-1", str(out)], check=True)
        print(out.relative_to(ROOT).as_posix())
    return 0


if __name__ == "__main__":
    sys.exit(main())
