#!/usr/bin/env python3
"""Build video/props.json for this episode (script/props-schema.md).

Inputs (relative to --root, default the episode root):
  script/narration.json  scenes, narration, cues (first scene = hook, last scene = outro)
  script/words.json      {"scenes": [{"id", "words": [{"w","s","e"}], "duration"}]} (scripts/voice.py)
  script/timing.json     {<scene id>: <seconds>, ..., "total": <seconds>} (scripts/voice.py)
  script/copy.json       every on-screen string, embedded as-is under props["copy"]
  script/audio.json      music + sfx prompts, sfx_volume and the SFX placements:
                           "placements": [{"sfx": id, "scene": id, "cue": word [, "nth": n]}
                                          | {"sfx": id, "scene": id, "offset": frames}],
                           "whoosh_every_scene": sfx id (on every scene start but the first),
                           "riser_before_end": {"sfx": id, "frames": n}

Output: video/props.json plus copies of the media that already exist into video/public/
(voice/, sfx/, music.mp3, plates/, logo/).

Frame math: voiceOffset is 30 for the hook (first scene), 0 for every other scene. Scene
frames = voiceOffset + ceil(mp3 seconds * 30) + 18 tail frames; the outro (last scene) gets 60
extra hold frames. Holds: the hook gets [0, 30]; the outro gets [last word end, scene end].

Cue matching for SFX: exact case-preserving match first (so "Leads" and "LEAD" stay distinct),
then casefold, both moving forward with a per-scene cursor so repeated cues keep narration
order; "nth" picks an explicit occurrence instead.

Fails with exit 1 and a clear message if words or timing do not cover every scene.
"""
from __future__ import annotations

import argparse
import json
import math
import shutil
import string
import subprocess
import sys
from pathlib import Path
from typing import Any

FPS = 30
WIDTH = 1080
HEIGHT = 1920
TAIL_FRAMES = 18
HOOK_VOICE_OFFSET = 30
OUTRO_EXTRA_HOLD = 60
EXTRA_PUNCT = {"¿", "¡"}


def strip_punct(word: str) -> str:
    """Remove punctuation (ascii string.punctuation plus ¿ ¡) without touching case."""
    return "".join(ch for ch in word if ch not in string.punctuation and ch not in EXTRA_PUNCT)


def load_required(path: Path, label: str) -> Any:
    if not path.exists():
        sys.exit(f"build_props.py FAILED: {label} not found at {path}")
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        sys.exit(f"build_props.py FAILED: {label} at {path} is not valid JSON: {exc}")


def load_optional(path: Path, default: Any) -> Any:
    if path.exists():
        return json.loads(path.read_text(encoding="utf-8"))
    return default


def ffprobe_duration(path: Path) -> float | None:
    """Return a media file's duration in seconds via ffprobe, or None if unreadable."""
    try:
        result = subprocess.run(
            ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(path)],
            capture_output=True, text=True, check=True,
        )
        return float(result.stdout.strip())
    except (subprocess.CalledProcessError, ValueError, FileNotFoundError):
        return None


def find_cue_index(words: list[dict[str, Any]], cue: str, start: int) -> int:
    """Find the index of `cue` in `words`, preferring an exact (case-preserving) match
    forward from `start`, then a casefold match forward from `start`, then either match
    from the very beginning. Raises ValueError if the cue is nowhere in the list."""
    exact_target = strip_punct(cue)
    fold_target = exact_target.casefold()
    for lo in (start, 0):
        for i in range(lo, len(words)):
            if strip_punct(words[i]["w"]) == exact_target:
                return i
        for i in range(lo, len(words)):
            if strip_punct(words[i]["w"]).casefold() == fold_target:
                return i
    raise ValueError(f"cue word {cue!r} not found in its scene's words")


def word_frame(scene_start: int, voice_offset: int, word_seconds: float) -> int:
    return scene_start + voice_offset + round(word_seconds * FPS)


def build_scenes(narration_scenes: list[dict[str, Any]], words_by_id: dict[str, list[dict[str, Any]]],
                  timing: dict[str, float]) -> tuple[list[dict[str, Any]], list[list[int]]]:
    scenes: list[dict[str, Any]] = []
    holds: list[list[int]] = []
    cursor = 0
    last_index = len(narration_scenes) - 1

    for idx, scene in enumerate(narration_scenes):
        sid = scene["id"]
        if sid not in timing:
            sys.exit(f"build_props.py FAILED: script/timing.json has no entry for scene {sid!r}")
        if sid not in words_by_id:
            sys.exit(f"build_props.py FAILED: script/words.json has no words for scene {sid!r}")

        duration = timing[sid]
        is_hook = idx == 0
        voice_offset = HOOK_VOICE_OFFSET if is_hook else 0
        voice_frames = math.ceil(duration * FPS)
        frames = voice_offset + voice_frames + TAIL_FRAMES
        is_outro = idx == last_index
        if is_outro:
            frames += OUTRO_EXTRA_HOLD

        scenes.append({
            "id": sid,
            "kind": scene.get("kind", ""),
            "start": cursor,
            "frames": frames,
            "voice": f"voice/{sid}.mp3",
            "voiceOffset": voice_offset,
            "words": words_by_id[sid],
            "plate": f"plates/{scene['plate']}.mp4" if scene.get("plate") else None,
            "plateRate": 1.0,
            "logo": is_outro,
        })

        if is_hook:
            holds.append([0, HOOK_VOICE_OFFSET])
        if is_outro:
            # The outro logo hold is everything from the START of the last spoken word: the
            # silence after it is intended. Not the word's end: ElevenLabs puts the end of the
            # final token (with its period) up to 0.2 s after the voice is audibly gone, and
            # silencedetect then reports silence before the hold (ep 02: 5 frames).
            last_start = max((w["s"] for w in words_by_id[sid]), default=voice_frames / FPS)
            hold_start = cursor + voice_offset + int(math.floor(last_start * FPS))
            holds.append([hold_start, cursor + frames])

        cursor += frames

    return scenes, holds


def build_sfx(scenes: list[dict[str, Any]], words_by_id: dict[str, list[dict[str, Any]]],
              total_frames: int, audio_doc: dict[str, Any]) -> list[dict[str, Any]]:
    scene_by_id = {s["id"]: s for s in scenes}
    cursors: dict[str, int] = {}
    sfx: list[dict[str, Any]] = []

    for rule in audio_doc.get("placements", []):
        sfx_id, scene_id = rule["sfx"], rule["scene"]
        if scene_id not in scene_by_id:
            sys.exit(f"build_props.py FAILED: placement for {sfx_id!r} names unknown scene {scene_id!r}")
        scene = scene_by_id[scene_id]
        if "offset" in rule:
            frame = scene["start"] + int(rule["offset"])
        else:
            words = words_by_id[scene_id]
            try:
                if "nth" in rule:
                    hits = [i for i, w in enumerate(words)
                            if strip_punct(w["w"]).casefold() == strip_punct(rule["cue"]).casefold()]
                    idx = hits[int(rule["nth"])]
                else:
                    idx = find_cue_index(words, rule["cue"], cursors.get(scene_id, 0))
            except (ValueError, IndexError):
                sys.exit(f"build_props.py FAILED: cue {rule['cue']!r} not spoken in scene {scene_id}")
            cursors[scene_id] = idx + 1
            frame = word_frame(scene["start"], scene["voiceOffset"], words[idx]["s"])
        sfx.append({"id": sfx_id, "frame": frame, "file": f"sfx/{sfx_id}.mp3"})

    riser = audio_doc.get("riser_before_end")
    if riser:
        sfx.append({"id": riser["sfx"], "frame": max(0, total_frames - int(riser["frames"])),
                    "file": f"sfx/{riser['sfx']}.mp3"})

    whoosh = audio_doc.get("whoosh_every_scene")
    if whoosh:
        for scene in scenes[1:]:
            sfx.append({"id": whoosh, "frame": scene["start"], "file": f"sfx/{whoosh}.mp3"})

    sfx.sort(key=lambda entry: entry["frame"])
    return sfx


def apply_plate_rates(scenes: list[dict[str, Any]], root: Path) -> None:
    for scene in scenes:
        if not scene["plate"]:
            continue
        plate_path = root / "assets" / "plates" / Path(scene["plate"]).name
        duration = ffprobe_duration(plate_path)
        if duration is None:
            scene["plateRate"] = 1.0
            continue
        scene_seconds = scene["frames"] / FPS
        scene["plateRate"] = min(1.0, duration / scene_seconds) if scene_seconds > 0 else 1.0


def copy_media(scenes: list[dict[str, Any]], sfx: list[dict[str, Any]], root: Path, public: Path) -> None:
    def copy_if_exists(src: Path, dst: Path) -> None:
        if src.exists():
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(src, dst)
        else:
            print(f"build_props.py: note, media not found yet: {src}", file=sys.stderr)

    for scene in scenes:
        copy_if_exists(root / "audio" / "voice" / f"{scene['id']}.mp3", public / "voice" / f"{scene['id']}.mp3")
        if scene["plate"]:
            name = Path(scene["plate"]).name
            copy_if_exists(root / "assets" / "plates" / name, public / "plates" / name)

    seen_sfx_files: set[str] = set()
    for entry in sfx:
        if entry["file"] in seen_sfx_files:
            continue
        seen_sfx_files.add(entry["file"])
        name = Path(entry["file"]).name
        copy_if_exists(root / "audio" / "sfx" / name, public / "sfx" / name)

    copy_if_exists(root / "audio" / "music.mp3", public / "music.mp3")
    for name in ("logo.png", "logo.svg", "logo-mask.png"):
        copy_if_exists(root / "assets" / "logo" / name, public / "logo" / name)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", default=None, help="episode root (default: this script's episode)")
    args = parser.parse_args()

    root = Path(args.root).resolve() if args.root else Path(__file__).resolve().parent.parent

    narration = load_required(root / "script" / "narration.json", "script/narration.json")
    words_doc = load_required(root / "script" / "words.json", "script/words.json")
    timing = load_required(root / "script" / "timing.json", "script/timing.json")
    copy_doc = load_optional(root / "script" / "copy.json", {})
    audio_doc = load_optional(root / "script" / "audio.json", {"music": {"file": "music.mp3", "volume": 0.12}})

    narration_scenes = narration["scenes"]
    words_by_id = {entry["id"]: entry["words"] for entry in words_doc.get("scenes", [])}

    scenes, holds = build_scenes(narration_scenes, words_by_id, timing)
    total_frames = sum(s["frames"] for s in scenes)
    sfx = build_sfx(scenes, words_by_id, total_frames, audio_doc)
    apply_plate_rates(scenes, root)

    public = root / "video" / "public"
    copy_media(scenes, sfx, root, public)

    props = {
        "fps": FPS,
        "width": WIDTH,
        "height": HEIGHT,
        "totalFrames": total_frames,
        "scenes": scenes,
        "holds": holds,
        "sfx": sfx,
        "music": {
            "file": "music.mp3",
            "volume": audio_doc.get("music", {}).get("volume", 0.12),
        },
        "copy": copy_doc,
    }

    out_path = root / "video" / "props.json"
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(props, ensure_ascii=False, indent=2), encoding="utf-8")
    # root.tsx parses src/sample-props.json at load time as the composition default, so it must
    # match this episode's copy shape too: keep it identical to the real props.
    (out_path.parent / "src" / "sample-props.json").write_text(
        json.dumps(props, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"wrote {out_path} ({total_frames} frames, {len(scenes)} scenes, {len(sfx)} sfx)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
