"""Render the final 9:16 video from the clips and the layers of make_assets.py.

Usage: python3 build.py config.json

Uses config["clips"] (file, dur, gain_db), config["end"]["dur"], optional
config["music"] = {"file", "delay", "volume"}, config["assets_dir"] and
config["out"]. Renders the lower track (page states) first, then one ffmpeg
pass: anime card with rounded corners, page states, fading subtitles, a
frozen last frame under the end card, music ducked under the dialogue and
loudness normalized to -14 LUFS for social platforms.
Runs at about 0.65x real time on a standard Higgsfield sandbox: use
sandbox_exec with background:true (and size "xl") for anything over ~40 s.
"""
import json
import os
import subprocess
import sys

cfg = json.load(open(sys.argv[1]))
A = cfg.get("assets_dir", "assets")
OUT = cfg.get("out", "final.mp4")
clips = cfg["clips"]
END = cfg.get("end", {}).get("dur", 2.5)
durs = [c["dur"] for c in clips]
T = round(sum(durs) + END, 3)
endst = round(sum(durs), 3)
ANIME_X, ANIME_Y, ANIME_W, ANIME_H, LOWER_Y = 24, 196, 1032, 580, 812

lower = os.path.join(A, "lower.mp4")
subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", os.path.join(A, "lower.txt"),
                "-vf", "fps=24,format=yuv420p", "-c:v", "libx264", "-preset", "fast", "-crf", "14",
                "-t", str(T), lower], check=True)

subs = json.load(open(os.path.join(A, "subs.json")))
n = len(clips)
cmd = ["ffmpeg", "-y", "-v", "error", "-stats"]
for c in clips:
    cmd += ["-i", c["file"]]
i_frame, i_lower, i_end = n, n + 1, n + 2
cmd += ["-loop", "1", "-framerate", "24", "-i", os.path.join(A, "frame.png")]
cmd += ["-i", lower]
cmd += ["-loop", "1", "-framerate", "24", "-i", os.path.join(A, "end.png")]
music = cfg.get("music")
nxt = n + 3
if music:
    i_music = nxt
    cmd += ["-i", music["file"]]
    nxt += 1
i_sub0 = nxt
for s in subs:
    cmd += ["-loop", "1", "-framerate", "24", "-i", os.path.join(A, s["file"])]

fc = []
for i, c in enumerate(clips):
    d = c["dur"]
    g = c.get("gain_db", 0.0)
    fc.append(f"[{i}:v]scale={ANIME_W}:{ANIME_H}:flags=lanczos,setsar=1,fps=24,trim=duration={d},"
              f"setpts=PTS-STARTPTS,format=yuv420p[v{i}]")
    fc.append(f"[{i}:a]aresample=48000,aformat=sample_fmts=fltp:channel_layouts=stereo,atrim=duration={d},"
              f"apad=whole_dur={d},asetpts=PTS-STARTPTS,volume={g}dB,afade=t=in:d=0.02,"
              f"afade=t=out:st={d - 0.05:.3f}:d=0.05[a{i}]")
fc.append("".join(f"[v{i}][a{i}]" for i in range(n)) + f"concat=n={n}:v=1:a=1[vcat][acat]")
fc.append(f"[vcat]tpad=stop_mode=clone:stop_duration={END}[anim]")
fc.append(f"color=c=black:s=1080x1920:r=24:d={T}[base]")
fc.append(f"[base][anim]overlay={ANIME_X}:{ANIME_Y}:eof_action=repeat[b0]")
fc.append(f"[b0][{i_frame}:v]overlay=0:0[b1]")
fc.append(f"[b1][{i_lower}:v]overlay=0:{LOWER_Y}:eof_action=repeat[b2]")
last = "b2"
for j, s in enumerate(subs):
    a, b = s["start"], s["end"]
    fc.append(f"[{i_sub0 + j}:v]format=rgba,fade=t=in:st={a}:d=0.12:alpha=1,"
              f"fade=t=out:st={b - 0.12:.3f}:d=0.12:alpha=1[s{j}]")
    fc.append(f"[{last}][s{j}]overlay={ANIME_X}:{ANIME_Y}:enable='between(t,{a},{b})'[o{j}]")
    last = f"o{j}"
fc.append(f"[{i_end}:v]format=rgba,fade=t=in:st={endst}:d=0.45:alpha=1[endf]")
fc.append(f"[{last}][endf]overlay={ANIME_X}:{ANIME_Y}:enable='gte(t,{endst})',format=yuv420p[vout]")
if music:
    delay_ms = int(round(music.get("delay", 0) * 1000))
    fc.append(f"[acat]apad=pad_dur={END},asplit=2[dlg1][dlg2]")
    fc.append(f"[{i_music}:a]aresample=48000,aformat=sample_fmts=fltp:channel_layouts=stereo,"
              f"adelay={delay_ms}:all=1,volume={music.get('volume', 0.38)},"
              f"afade=t=out:st={T - 2.2:.3f}:d=2.2[mus]")
    fc.append("[mus][dlg1]sidechaincompress=threshold=0.03:ratio=5:attack=25:release=400[musd]")
    fc.append("[dlg2][musd]amix=inputs=2:normalize=0:duration=first,"
              "loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000[aout]")
else:
    fc.append(f"[acat]apad=pad_dur={END},loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000[aout]")

cmd += ["-filter_complex", ";".join(fc), "-map", "[vout]", "-map", "[aout]", "-t", str(T), "-r", "24",
        "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-profile:v", "high", "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", OUT]
subprocess.run(cmd, check=True)
print("DONE", OUT, T, "s")
