#!/usr/bin/env python3
"""Scaffold a new #StoryTime episode from the skill template.

usage: python -B new_episode.py --number 2 --slug black-october --title "Black October"
       [--project ~/Desktop/Orugas-sesh-storytime]

Creates <project>/episodes/epNN-<slug>/ (refuses if it exists), copies template/ into it,
writes episode.json (out_name storytime-epNN) and copies the series logo
(<project>/assets/logo/logo.png, logo.svg, logo-mask.png) into the episode's assets/logo/.
Spends nothing and renders nothing.
"""
from __future__ import annotations

import argparse
import json
import re
import shutil
import sys
from pathlib import Path

SKILL = Path(__file__).resolve().parent.parent
TEMPLATE = SKILL / "template"
DEFAULT_PROJECT = Path.home() / "Desktop" / "Orugas-sesh-storytime"
LOGO_FILES = ("logo.png", "logo.svg", "logo-mask.png")


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--number", type=int, required=True)
    ap.add_argument("--slug", required=True, help="lowercase kebab-case, e.g. black-october")
    ap.add_argument("--title", required=True)
    ap.add_argument("--project", default=str(DEFAULT_PROJECT))
    args = ap.parse_args()

    if not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", args.slug):
        print("slug must be lowercase kebab-case", file=sys.stderr)
        return 1
    project = Path(args.project)
    if not project.is_dir():
        print(f"project folder not found: {project}", file=sys.stderr)
        return 1
    nn = f"{args.number:02d}"
    dest = project / "episodes" / f"ep{nn}-{args.slug}"
    if dest.exists():
        print(f"REFUSED: {dest} already exists", file=sys.stderr)
        return 1

    shutil.copytree(TEMPLATE, dest, ignore=shutil.ignore_patterns("node_modules", "__pycache__", "out", "public"))
    for sub in ("out", "video/public", "assets/plates", "audio", "logs", "sources"):
        (dest / sub).mkdir(parents=True, exist_ok=True)

    ep = json.loads((dest / "episode.json").read_text(encoding="utf-8"))
    ep.update({"number": args.number, "slug": args.slug, "title": args.title, "out_name": f"storytime-ep{nn}"})
    (dest / "episode.json").write_text(json.dumps(ep, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    copy = json.loads((dest / "script" / "copy.json").read_text(encoding="utf-8"))
    copy["plate"] = f"STORYTIME · EP {nn}"
    (dest / "script" / "copy.json").write_text(json.dumps(copy, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    missing = []
    for name in LOGO_FILES:
        src = project / "assets" / "logo" / name
        if src.exists():
            shutil.copy2(src, dest / "assets" / "logo" / name)
        else:
            missing.append(name)

    print(f"EPISODE_OK {dest}")
    if missing:
        print(f"note: series logo files missing in {project / 'assets' / 'logo'}: {missing}")
    print("next: save the brief verbatim to sources/brief.md, then `cd video && npm install` (typecheck only)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
