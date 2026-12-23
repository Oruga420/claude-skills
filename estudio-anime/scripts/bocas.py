#!/usr/bin/env python3
"""Saca la animacion de boca de una linea de voz, como en el anime: tres dibujos, a doses.

  python3 bocas.py audio/voz/t02_1.wav [--fps 24] [--cadencia 2]   ->  t02_1.bocas.json

Salida: {"paso": 0.0833, "bocas": [0, 1, 2, ...]} con 0 cerrada, 1 media, 2 abierta, un valor por dibujo.
Sirve para tomas dibujadas por codigo (claude-animation-base, p5, three-vrm):  boca = bocas[Math.floor(t / paso)] ?? 0
Mesh Avatar Studio y Wan S2V no lo necesitan: leen el audio directo.
"""
import argparse
import array
import json
import math
import subprocess
from pathlib import Path


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("audio", nargs="+")
    ap.add_argument("--fps", type=float, default=24)
    ap.add_argument("--cadencia", type=int, default=2)
    a = ap.parse_args()
    SR, paso = 16000, a.cadencia / a.fps
    for ruta in a.audio:
        crudo = subprocess.run(["ffmpeg", "-v", "error", "-i", ruta, "-af", "highpass=f=120,lowpass=f=4000", "-ac", "1",
                                "-ar", str(SR), "-f", "s16le", "-"], capture_output=True, check=True).stdout
        x = array.array("h", crudo[: len(crudo) // 2 * 2])
        n = int(SR * paso)
        e = [math.sqrt(sum(v * v for v in x[i:i + n]) / max(1, len(x[i:i + n]))) for i in range(0, len(x), n)]
        ref = sorted(e)[int(len(e) * .92)] or 1.0
        bocas = [0 if v < ref * .16 else 1 if v < ref * .55 else 2 for v in e]
        # Tres dibujos abiertos seguidos se leen como un bostezo: se mete uno a medias para que la boca "hable".
        for i in range(2, len(bocas)):
            if bocas[i] == bocas[i - 1] == bocas[i - 2] == 2:
                bocas[i] = 1
        bocas.append(0)
        fin = Path(ruta).with_suffix(".bocas.json")
        fin.write_text(json.dumps({"paso": round(paso, 6), "bocas": bocas}), encoding="utf-8")
        print(f"{fin}  {len(bocas)} dibujos: " + "".join(".oO"[b] for b in bocas))


if __name__ == "__main__":
    main()
