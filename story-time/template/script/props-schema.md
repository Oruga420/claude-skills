# video/props.json schema (shared contract between the Remotion project and scripts/mix.py)

Written by `scripts/build_props.py` from `script/narration.json`, `script/words.json`,
`script/timing.json`, `script/copy.json` and `script/audio.json`. Consumed by the Remotion
composition (as input props) and by `scripts/mix.py`, `scripts/check_spec.py`,
`scripts/check_voice_stem.py`.

```json
{
  "fps": 30, "width": 1080, "height": 1920,
  "totalFrames": 1350,
  "scenes": [
    {
      "id": "s1", "kind": "hook",
      "start": 0, "frames": 105,
      "voice": "voice/s1.mp3", "voiceOffset": 12,
      "words": [{"w": "Hashtag", "s": 0.05, "e": 0.41}],
      "plate": null, "plateRate": 1.0,
      "logo": true
    }
  ],
  "holds": [[0, 12]],
  "sfx": [{"id": "impact", "frame": 10, "file": "sfx/impact.mp3"}],
  "music": {"file": "music.mp3", "volume": 0.12},
  "copy": {}
}
```

Rules:
- `start` and `frames` are integers (30 fps). Scene i+1 starts at scene i start + frames.
- `voiceOffset` = frames from the scene start to the first voice sample. Scene `frames` =
  voiceOffset + ceil(mp3 seconds * 30) + 18 tail frames (hook and outro add their hold).
- `words[].s/e` are seconds relative to the scene's voice start (as ElevenLabs returns them).
- `holds` = frame ranges with no narration on purpose (hook lead-in, outro logo hold). AC5
  excludes silences inside them.
- `sfx[].frame` is absolute. `file` paths are relative to `video/public/`.
- The last scene has `"logo": true`; scene `s1` must start at frame 0.
- Media files live in `video/public/` (`voice/`, `sfx/`, `plates/`, `logo/`, `music.mp3`).
