"""Analyze Happy Wan clips before the edit.

Usage: python3 analyze_clips.py clips.json [language]
clips.json: [{"name": "c1", "url": "https://..."} or {"name": "c1", "file": "c1.mp4"}, ...]
language: whisper language code of the dialogue (default "ja").

For each clip prints and saves to analysis.json:
  dur      exact duration in seconds
  cuts     scene changes (select gt(scene,0.2)); take the one nearest the
           timestamp you asked for as the panel switch, extra ones are flashes
  segs     faster-whisper segments (VAD on) to time the subtitles; the kanji it
           writes are often homophone mistakes, so subtitle from the original line
  lufs     integrated loudness, to even out clip levels with gain_db
and writes <name>_sheet.jpg (6 frames) for a visual check.
"""
import json
import re
import subprocess
import sys

from faster_whisper import WhisperModel

clips = json.load(open(sys.argv[1]))
lang = sys.argv[2] if len(sys.argv) > 2 else "ja"
model = WhisperModel("small", device="cpu", compute_type="int8")
result = {}
for c in clips:
    fn = c.get("file") or c["name"] + ".mp4"
    if c.get("url"):
        subprocess.run(["curl", "-sf", "-o", fn, c["url"]], check=True)
    dur = float(subprocess.check_output(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=nw=1:nk=1", fn]).decode())
    err = subprocess.run(["ffmpeg", "-hide_banner", "-i", fn, "-vf", "select='gt(scene,0.2)',showinfo",
                          "-f", "null", "-"], capture_output=True, text=True).stderr
    cuts = [round(float(x), 2) for x in re.findall(r"pts_time:([0-9.]+)", err)]
    loud = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", fn, "-vn", "-af",
                           "loudnorm=print_format=json", "-f", "null", "-"], capture_output=True, text=True).stderr
    m = re.search(r'"input_i"\s*:\s*"(-?[0-9.]+|-inf)"', loud)
    lufs = float(m.group(1)) if m and m.group(1) != "-inf" else None
    wav = c["name"] + ".wav"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", fn, "-vn", "-ac", "1", "-ar", "16000", wav], check=True)
    segs, _ = model.transcribe(wav, language=lang, vad_filter=True)
    seglist = [{"s": round(s.start, 2), "e": round(s.end, 2), "t": s.text.strip()} for s in segs]
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", fn, "-vf",
                    f"fps=6/{dur:.3f},scale=320:-1,tile=6x1:padding=3", "-frames:v", "1",
                    c["name"] + "_sheet.jpg"], check=True)
    result[c["name"]] = {"file": fn, "dur": round(dur, 6), "cuts": cuts, "segs": seglist, "lufs": lufs}
    print(c["name"], json.dumps(result[c["name"]], ensure_ascii=False), flush=True)
json.dump(result, open("analysis.json", "w"), ensure_ascii=False, indent=1)
