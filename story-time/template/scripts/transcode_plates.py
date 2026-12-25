#!/usr/bin/env python3
"""Seedance returns HEVC; Remotion's OffthreadVideo on the pod wants h264. For every
assets/plates/<id>.mp4 that is not h264 yet: move the original to assets/plates/hevc/ and
write an h264 (crf 17, yuv420p, no audio) copy in its place. Idempotent.

Also extracts 3 stills per plate (10%, 50%, 90%) into out/stills/plates/ for the eye check:
re-roll a plate only for text, people, logos or an off-brief shot.
"""
from __future__ import annotations

import shutil
import subprocess
import sys
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
from _ep import ROOT, ffprobe_duration  # noqa: E402


def codec(path: Path) -> str:
    r = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                        "stream=codec_name", "-of", "csv=p=0", str(path)], capture_output=True, text=True)
    return r.stdout.strip().strip(",")


def main() -> int:
    plates = ROOT / "assets" / "plates"
    hevc = plates / "hevc"
    stills = ROOT / "out" / "stills" / "plates"
    stills.mkdir(parents=True, exist_ok=True)
    found = sorted(p for p in plates.glob("*.mp4") if p.is_file())
    if not found:
        print("no plates in assets/plates")
        return 1
    for p in found:
        c = codec(p)
        if c != "h264":
            hevc.mkdir(exist_ok=True)
            orig = hevc / p.name
            shutil.move(str(p), str(orig))
            r = subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(orig), "-an", "-c:v", "libx264",
                                "-crf", "17", "-preset", "medium", "-pix_fmt", "yuv420p", str(p)])
            if r.returncode != 0:
                shutil.move(str(orig), str(p))
                print(f"TRANSCODE_BAD {p.name}")
                return 1
        dur = ffprobe_duration(p) or 0.0
        for tag, frac in (("a", 0.1), ("b", 0.5), ("c", 0.9)):
            subprocess.run(["ffmpeg", "-y", "-v", "error", "-ss", f"{dur * frac:.2f}", "-i", str(p),
                            "-frames:v", "1", "-vf", "scale=540:-1", str(stills / f"{p.stem}_{tag}.jpg")])
        print(f"{p.name} {codec(p)} {dur:.2f}s (was {c}) stills: out/stills/plates/{p.stem}_[abc].jpg")
    return 0


if __name__ == "__main__":
    sys.exit(main())
