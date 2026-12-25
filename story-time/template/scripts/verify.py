#!/usr/bin/env python3
"""Run every acceptance check of the episode and print one line per AC with its raw output.
Exit 0 only when all are green. Read-only: it never generates, renders or spends anything.

  FORMAT   h264 at the episode's size        DURATION within episode.json duration_s
  AUDIO    aac, |video - audio| <= 0.5 s      LOUDNESS integrated -15.5 to -12.5 LUFS
  STEM     scripts/check_voice_stem.py        SPEC     scripts/check_spec.py
  CUES     scripts/check-cues.mjs             SPEND    scripts/spend.py
  MODELS   scripts/spend.py --models          VIDEO    scripts/check_video.py
  VOICE    every scene has a clean STT take   PODS     no pod named <out_name> alive (personal key)
"""
from __future__ import annotations

import json
import os
import re
import subprocess
import sys
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
from _ep import ROOT, RUNPOD_SCRIPTS, episode, load_json  # noqa: E402

PY = [sys.executable, "-B"]


def run(cmd: list[str], env: dict | None = None) -> tuple[int, str]:
    r = subprocess.run(cmd, capture_output=True, text=True, cwd=ROOT, env=env, encoding="utf-8", errors="replace")
    return r.returncode, (r.stdout + r.stderr).strip()


def probe(entries: str, stream: str | None = None) -> str:
    video = ROOT / "out" / f"{episode()['out_name']}.mp4"
    cmd = ["ffprobe", "-v", "error"] + (["-select_streams", stream] if stream else []) + \
          ["-show_entries", entries, "-of", "csv=p=0", str(video)]
    return run(cmd)[1]


def main() -> int:
    ep = episode()
    w, h = (1080, 1920) if ep.get("aspect", "9:16") == "9:16" else (1920, 1080)
    lo, hi = ep.get("duration_s", [38, 90])
    rows: list[tuple[str, bool, str]] = []

    fmt = probe("stream=codec_name,width,height", "v:0").strip(",")
    rows.append(("FORMAT", fmt == f"h264,{w},{h}", fmt))
    dur_s = probe("format=duration").strip(",")
    try:
        dur = float(dur_s)
        rows.append(("DURATION", lo <= dur <= hi, dur_s))
    except ValueError:
        rows.append(("DURATION", False, dur_s))
    streams = [l.strip(",").split(",") for l in probe("stream=codec_type,duration").splitlines() if l.strip()]
    sd = {s[0]: float(s[1]) for s in streams if len(s) >= 2 and re.match(r"^[\d.]+$", s[1])}
    acodec = probe("stream=codec_name", "a:0").strip(",")
    av_ok = acodec == "aac" and "video" in sd and "audio" in sd and abs(sd["video"] - sd["audio"]) <= 0.5
    rows.append(("AUDIO", av_ok, f"{acodec} {sd}"))
    video = ROOT / "out" / f"{ep['out_name']}.mp4"
    _, ebu = run(["ffmpeg", "-nostats", "-i", str(video), "-af", "ebur128", "-f", "null", "-"])
    lufs = [float(m) for m in re.findall(r"^\s+I:\s+(-?[\d.]+) LUFS", ebu, re.M)]
    rows.append(("LOUDNESS", bool(lufs) and -15.5 <= lufs[-1] <= -12.5, f"I={lufs[-1] if lufs else '?'} LUFS"))

    for name, cmd in (("STEM", PY + ["scripts/check_voice_stem.py"]), ("SPEC", PY + ["scripts/check_spec.py"]),
                      ("CUES", ["node", "scripts/check-cues.mjs"]), ("SPEND", PY + ["scripts/spend.py"]),
                      ("MODELS", PY + ["scripts/spend.py", "--models"]), ("VIDEO", PY + ["scripts/check_video.py"])):
        code, out = run(cmd)
        rows.append((name, code == 0, out.splitlines()[-1] if out else ""))

    words = load_json(ROOT / "script" / "words.json", {"scenes": []})
    scenes = json.loads((ROOT / "script" / "narration.json").read_text(encoding="utf-8"))["scenes"]
    voiced = {e["id"]: e for e in words["scenes"]}
    unclean = [s["id"] for s in scenes if s["id"] not in voiced or voiced[s["id"]].get("unclean")]
    rows.append(("VOICE", not unclean, f"clean {len(scenes) - len(unclean)}/{len(scenes)} {unclean or ''}"))

    env = {k: v for k, v in os.environ.items() if k != "RUNPOD_API_KEY"}
    env.setdefault("RUNPOD_KEY_FILE", "")  # set it to the file that holds your personal key
    code, out = run(PY + [str(RUNPOD_SCRIPTS / "pods.py"), "list"], env=env)
    alive = out.count(ep["out_name"])
    rows.append(("PODS", code == 0 and "clientBalance" in out and alive == 0, f"PODS_OK {alive}" if code == 0 else out[-200:]))

    for name, ok, out in rows:
        print(f"{'GREEN' if ok else 'RED  '} {name:<9} {out}")
    green = sum(ok for _, ok, _ in rows)
    print(f"VERIFY {green}/{len(rows)} green")
    return 0 if green == len(rows) else 1


if __name__ == "__main__":
    sys.exit(main())
