#!/usr/bin/env python3
"""Mix voice, music and SFX onto the silent Remotion render (SKILL.md step 7).

Inputs (relative to --root, default the project root):
  video/props.json                      scenes, holds, sfx, music (script/props-schema.md)
  video/public/voice|sfx|music.mp3       the media build_props.py copied in
  out/<out_name>.video.mp4               the silent render (video only, from the pod; out_name
                                         comes from episode.json)
  script/audio.json                      sfx_volume (uniform volume for every SFX hit)

Outputs:
  audio/voice_stem.wav   every scene's voice placed at (scene.start + scene.voiceOffset) / fps
                         seconds, padded with silence to totalFrames / fps. Read directly by
                         scripts/check_voice_stem.py (AC5).
  out/<out_name>.mp4     the silent render's video stream, copied, plus voice (1.0) + music
                         (looped, trimmed to the video length, 0.5 s fade in, 1.5 s fade out,
                         volume from props.json) + every SFX hit (volume from
                         script/audio.json sfx_volume), amix normalize=0, then
                         loudnorm I=-14:TP=-1.5:LRA=11, aac 192k. Audio is padded (never
                         -shortest) to the exact video duration.
"""
from __future__ import annotations

import argparse
import json
import subprocess
import sys
from pathlib import Path
from typing import Any

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
from _ep import out_name  # noqa: E402


def ffprobe_duration(path: Path) -> float:
    result = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(path)],
        capture_output=True, text=True, check=True,
    )
    return float(result.stdout.strip())


def run_ffmpeg(args: list[str]) -> None:
    result = subprocess.run(["ffmpeg", "-y", "-v", "error", *args], capture_output=True, text=True)
    if result.returncode != 0:
        sys.exit(f"mix.py FAILED: ffmpeg exited {result.returncode}\n{result.stderr}")


def require_file(path: Path, label: str) -> Path:
    if not path.exists():
        sys.exit(f"mix.py FAILED: {label} not found at {path}")
    return path


def build_voice_stem(props: dict[str, Any], public: Path, out_path: Path) -> None:
    fps = props["fps"]
    total_seconds = props["totalFrames"] / fps
    scenes = props["scenes"]

    inputs: list[str] = []
    chains: list[str] = []
    labels: list[str] = []
    for i, scene in enumerate(scenes):
        voice_path = require_file(public / scene["voice"], f"voice file for scene {scene['id']}")
        delay_ms = round((scene["start"] + scene["voiceOffset"]) / fps * 1000)
        label = f"v{i}"
        inputs += ["-i", str(voice_path)]
        chains.append(f"[{i}:a]aformat=sample_rates=48000:channel_layouts=stereo,adelay={delay_ms}:all=1[{label}]")
        labels.append(f"[{label}]")

    chains.append(
        "".join(labels) + f"amix=inputs={len(labels)}:normalize=0,"
        f"apad=whole_dur={total_seconds},atrim=0:{total_seconds},asetpts=PTS-STARTPTS[outa]"
    )
    filter_complex = ";".join(chains)

    out_path.parent.mkdir(parents=True, exist_ok=True)
    run_ffmpeg([*inputs, "-filter_complex", filter_complex, "-map", "[outa]",
                "-ar", "48000", "-ac", "2", str(out_path)])


def build_final_mix(props: dict[str, Any], root: Path, public: Path, video_path: Path,
                     voice_stem: Path, sfx_volume: float, out_path: Path) -> None:
    fps = props["fps"]
    total_seconds = props["totalFrames"] / fps
    video_duration = ffprobe_duration(video_path)

    music = props["music"]
    music_path = require_file(public / music["file"], "music file")
    music_volume = music["volume"]

    sfx_entries = props["sfx"]
    for entry in sfx_entries:
        require_file(public / entry["file"], f"sfx file {entry['id']}")

    # input 0: silent video, 1: voice stem, 2: music (looped), 3..: one input per sfx hit
    inputs = ["-i", str(video_path), "-i", str(voice_stem), "-stream_loop", "-1", "-i", str(music_path)]
    for entry in sfx_entries:
        inputs += ["-i", str(public / entry["file"])]

    chains = [
        "[1:a]aformat=sample_rates=48000:channel_layouts=stereo,volume=1.0[voice]",
        "[2:a]aformat=sample_rates=48000:channel_layouts=stereo,"
        f"atrim=0:{total_seconds},afade=t=in:st=0:d=0.5,"
        f"afade=t=out:st={max(total_seconds - 1.5, 0)}:d=1.5,volume={music_volume}[music]",
    ]
    mix_labels = ["[voice]", "[music]"]
    for i, entry in enumerate(sfx_entries):
        delay_ms = round(entry["frame"] / fps * 1000)
        label = f"sfx{i}"
        chains.append(
            f"[{3 + i}:a]aformat=sample_rates=48000:channel_layouts=stereo,"
            f"adelay={delay_ms}:all=1,volume={sfx_volume}[{label}]"
        )
        mix_labels.append(f"[{label}]")

    chains.append(
        "".join(mix_labels) + f"amix=inputs={len(mix_labels)}:normalize=0,"
        "apad,loudnorm=I=-14:TP=-1.5:LRA=11[outa]"
    )
    filter_complex = ";".join(chains)

    out_path.parent.mkdir(parents=True, exist_ok=True)
    run_ffmpeg([
        *inputs, "-filter_complex", filter_complex,
        "-map", "0:v", "-map", "[outa]",
        "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
        "-t", f"{video_duration}",
        str(out_path),
    ])


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", default=None, help="episode root (default: this script's episode)")
    args = parser.parse_args()

    root = Path(args.root).resolve() if args.root else Path(__file__).resolve().parent.parent
    props_path = require_file(root / "video" / "props.json", "video/props.json")
    props = json.loads(props_path.read_text(encoding="utf-8"))
    audio_json = json.loads((root / "script" / "audio.json").read_text(encoding="utf-8")) \
        if (root / "script" / "audio.json").exists() else {"sfx_volume": 0.5}
    sfx_volume = audio_json.get("sfx_volume", 0.5)

    public = root / "video" / "public"
    name = out_name(root)
    video_path = require_file(root / "out" / f"{name}.video.mp4", f"silent render out/{name}.video.mp4")

    voice_stem_path = root / "audio" / "voice_stem.wav"
    build_voice_stem(props, public, voice_stem_path)

    final_path = root / "out" / f"{name}.mp4"
    build_final_mix(props, root, public, video_path, voice_stem_path, sfx_volume, final_path)

    stem_duration = ffprobe_duration(voice_stem_path)
    final_duration = ffprobe_duration(final_path)
    print(f"voice_stem.wav duration={stem_duration:.3f}s")
    print(f"{name}.mp4 duration={final_duration:.3f}s")
    return 0


if __name__ == "__main__":
    sys.exit(main())
