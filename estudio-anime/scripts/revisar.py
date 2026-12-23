#!/usr/bin/env python3
"""Revisa el MP4 terminado contra el plan y deja la evidencia en revision/.

  python3 revisar.py episodio.json entrega/titulo.mp4

Saca hoja.jpg (tres cuadros por toma), cortes.jpg (los cuadros alrededor de cada corte), efectos.jpg (el arranque y
la mitad de cada efecto, que es donde fallan) y un informe de duracion,
tamano, sonoridad, cuadros negros y congelados. Las imagenes hay que abrirlas y mirarlas: los numeros no ven dibujos feos.
"""
import argparse
import math
import re
import subprocess
from pathlib import Path

from comun import cargar, corre, exige_ffmpeg, sonda, sonoridad


def hoja(video, tiempos, cols, ancho, fin):
    """Un cuadro por tiempo, en rejilla. Busca con -ss antes de -i: rapido aunque el video sea largo."""
    tmp = fin.parent / "_c"
    tmp.mkdir(exist_ok=True)
    for i, (t, txt) in enumerate(tiempos):
        corre(["ffmpeg", "-y", "-v", "error", "-ss", f"{max(0, t):.3f}", "-i", video, "-frames:v", 1, "-vf", f"scale={ancho}:-2,pad=iw+6:ih+6:3:3:black", "-q:v", 3, tmp / f"{i:03d}.jpg"])
    n = len(tiempos)
    corre(["ffmpeg", "-y", "-v", "error", "-framerate", 1, "-i", tmp / "%03d.jpg", "-vf", f"tile={cols}x{math.ceil(n / cols)}", "-frames:v", 1, "-q:v", 3, fin])
    for f in tmp.iterdir():
        f.unlink()
    tmp.rmdir()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("plan")
    ap.add_argument("video")
    a = ap.parse_args()
    exige_ffmpeg()
    plan, raiz = cargar(a.plan)
    v, rev = Path(a.video), raiz / "revision"
    rev.mkdir(exist_ok=True)
    s, mal = sonda(v), []
    if abs(s["dur"] - plan["dur_total"]) > 0.1:
        mal.append(f"dura {s['dur']:.2f} s y el plan dice {plan['dur_total']:g}")
    if (s["ancho"], s["alto"]) != (plan["ancho"], plan["alto"]) and s["ancho"] * plan["alto"] != s["alto"] * plan["ancho"]:
        mal.append(f"mide {s['ancho']}x{s['alto']} y el plan dice {plan['ancho']}x{plan['alto']}")
    if abs(s["fps"] - plan["fps"]) > .01:
        mal.append(f"va a {s['fps']:g} fps y el plan dice {plan['fps']}")
    if s["audio"]:
        lufs, pico = sonoridad(v)
        print(f"Sonoridad {lufs:.1f} LUFS, pico {pico:.1f} dBTP")
        if abs(lufs - float(plan.get("lufs", -14))) > 1.5:
            mal.append(f"sonoridad de {lufs:.1f} LUFS, lejos de {plan.get('lufs', -14)}")
        if pico > -0.8:
            mal.append(f"pico de {pico:.1f} dBTP: puede tronar al subirlo")
    else:
        mal.append("no tiene audio")
    r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(v), "-vf", "scale=480:-2,blackdetect=d=0.25:pix_th=0.06,freezedetect=n=0.0008:d=1.0", "-an", "-f", "null", "-"], capture_output=True, text=True).stderr
    for x, d in re.findall(r"black_start:([\d.]+).*?black_duration:([\d.]+)", r):
        if float(x) > .3 and float(x) + float(d) < s["dur"] - .1:
            mal.append(f"negro de {float(d):.2f} s en {float(x):.2f}")
    for x, d in zip(re.findall(r"freeze_start: ([\d.]+)", r), re.findall(r"freeze_duration: ([\d.]+)", r)):
        mal.append(f"imagen congelada {float(d):.2f} s desde {float(x):.2f}. Si es una pausa dramatica, dale vida: parpadeo, aire en el pelo o avance de camara")
    ts, cs, es = [], [], []
    for t in plan["tomas"]:
        i, d = t["inicio"], float(t["dur"])
        ts += [(i + d * f, t["id"]) for f in (.12, .5, .88)]
        for f in t.get("fx", []):
            a0, n = i + float(f.get("t", 0)), min(float(f.get("dur", 9)), d - float(f.get("t", 0)))
            es += [(a0 + .5 / plan["fps"], t["id"]), (a0 + n * .35, t["id"]), (a0 + n * .7, t["id"])]
        if i:
            cs += [(i + q / plan["fps"], t["id"]) for q in (-8, -4, -1.5, .5, 3, 7)]
    ancho = 420 if s["ancho"] >= s["alto"] else 240
    hoja(v, ts, 6 if len(plan["tomas"]) > 1 else 3, ancho, rev / "hoja.jpg")
    if cs:
        hoja(v, cs, 6, ancho, rev / "cortes.jpg")
    if es:
        hoja(v, es, 6, ancho, rev / "efectos.jpg")
    print(f"{s['ancho']}x{s['alto']} a {s['fps']:g} fps, {s['dur']:.2f} s\n{rev / 'hoja.jpg'}" + (f"\n{rev / 'cortes.jpg'}" if cs else "") + (f"\n{rev / 'efectos.jpg'}" if es else ""))
    for x in mal:
        print("REVISAR  " + x)
    print("Sin problemas medibles. Falta mirar las hojas." if not mal else f"{len(mal)} cosas por revisar")
    return 1 if mal else 0


if __name__ == "__main__":
    raise SystemExit(main())
