#!/usr/bin/env python3
"""AC6: verify the hook and outro contract from video/props.json and script/copy.json.

Prints exactly `OK hook="#StoryTime Profe Oruga" at frame 0; outro logo=true` and exits 0
only if: the first scene starts at frame 0, the copy of the first AND the last scene carry
hashtag "#StoryTime" and name "Profe Oruga", and the last scene has logo == true.

Otherwise prints `SPEC_BAD <reason>` and exits 1.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any


def bad(reason: str) -> int:
    print(f"SPEC_BAD {reason}")
    return 1


def load_json(path: Path) -> Any | None:
    if not path.exists():
        return None
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError:
        return None


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", default=None, help="project root (default: this script's project)")
    args = parser.parse_args()

    root = Path(args.root).resolve() if args.root else Path(__file__).resolve().parent.parent
    props = load_json(root / "video" / "props.json")
    copy_doc = load_json(root / "script" / "copy.json")

    if props is None:
        return bad(f"{root / 'video' / 'props.json'} missing or not valid JSON")
    if copy_doc is None:
        return bad(f"{root / 'script' / 'copy.json'} missing or not valid JSON")

    scenes = props.get("scenes") or []
    if not scenes:
        return bad("video/props.json has no scenes")

    first, last = scenes[0], scenes[-1]
    if first.get("start") != 0:
        return bad(f"scenes[0].start is {first.get('start')!r}, expected 0")

    for which, sc in (("hook", first), ("outro", last)):
        lock = copy_doc.get(sc.get("id")) or {}
        if lock.get("hashtag") != "#StoryTime":
            return bad(f"copy.{sc.get('id')}.hashtag ({which}) is {lock.get('hashtag')!r}, expected '#StoryTime'")
        if lock.get("name") != "Profe Oruga":
            return bad(f"copy.{sc.get('id')}.name ({which}) is {lock.get('name')!r}, expected 'Profe Oruga'")
    hashtag, name = "#StoryTime", "Profe Oruga"

    if last.get("logo") is not True:
        return bad(f"last scene ({last.get('id')!r}) logo is {last.get('logo')!r}, expected true")

    print(f'OK hook="{hashtag} {name}" at frame 0; outro logo=true')
    return 0


if __name__ == "__main__":
    sys.exit(main())
