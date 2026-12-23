#!/usr/bin/env python3
"""Arma el audio del episodio en tres pistas ya colocadas en el tiempo: voz, musica y efectos.

  python3 audio.py episodio.json     ->  audio/mezcla/voz.wav, musica.wav, sfx.wav y mezcla.wav

La musica baja sola cuando alguien habla. Las tres pistas comparten la misma ganancia final, asi que
sumadas quedan en -14 LUFS (o en "lufs" del plan) sin pasar de -1.5 dBTP, y siguen siendo editables por separado.
"""
import argparse
import sys

from comun import cargar, corre, dialogos, exige_ffmpeg, sonoridad

FMT = "aformat=sample_rates=48000:channel_layouts=stereo:sample_fmts=fltp"


def pista(entradas, dur, fin, extra=""):
    """entradas: [(ruta, inicio_s, ganancia_db, duracion_max o None)]"""
    cmd = ["ffmpeg", "-y", "-v", "error", "-f", "lavfi", "-t", dur, "-i", "anullsrc=r=48000:cl=stereo"]
    g, nombres = [f"[0:a]{FMT}[base]"], "[base]"
    for k, (ruta, ini, db, tope) in enumerate(entradas, 1):
        cmd += ["-i", ruta]
        corte = f"atrim=duration={tope:.3f}," if tope else ""
        g.append(f"[{k}:a]{FMT},{corte}asetpts=PTS-STARTPTS,volume={db:.2f}dB,adelay={int(ini * 1000)}:all=1[a{k}]")
        nombres += f"[a{k}]"
    g.append(f"{nombres}amix=inputs={len(entradas) + 1}:normalize=0:duration=first{extra}[o]")
    corre(cmd + ["-filter_complex", ";".join(g), "-map", "[o]", "-c:a", "pcm_f32le", "-t", dur, fin])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("plan")
    a = ap.parse_args()
    exige_ffmpeg()
    plan, raiz = cargar(a.plan)
    dur, meta = plan["dur_total"], float(plan.get("lufs", -14))
    sal = raiz / "audio" / "mezcla"
    sal.mkdir(parents=True, exist_ok=True)

    voz, faltan = [], []
    for d in dialogos(plan, raiz):
        if not d["real"]:
            faltan.append(f"{d['toma']}: {d['texto'][:40]}")
            continue
        lufs, _ = sonoridad(d["ruta"])  # cada linea al mismo nivel: los motores de voz salen muy disparejos
        voz.append((d["ruta"], d["abs"], max(-20, min(20, -18 - lufs)) + float(d.get("db", 0)), None))
    sfx = []
    for t in plan["tomas"]:
        for s in t.get("sfx", []):
            f = raiz / s["archivo"]
            if f.exists():
                sfx.append((f, t["inicio"] + float(s.get("t", 0)), float(s.get("db", -4)), s.get("dur")))
            else:
                faltan.append(f"{t['id']}: {s['archivo']}")
    mus = []
    for m in plan.get("musica", []):
        f = raiz / m["archivo"]
        if f.exists():
            lufs, _ = sonoridad(f)
            mus.append((f, float(m.get("t", 0)), -21 - lufs + float(m.get("db", 0)), m.get("dur")))
        else:
            faltan.append(m["archivo"])
    if not (voz or sfx or mus):
        sys.exit("No hay ningun archivo de audio todavia. Falta: " + "; ".join(faltan))

    pista(voz, dur, sal / "_voz.wav")
    pista(sfx, dur, sal / "_sfx.wav")
    pista(mus, dur, sal / "_mus0.wav", f",afade=t=in:d=0.4,afade=t=out:st={max(0, dur - 1.6):.2f}:d=1.6")
    corre(["ffmpeg", "-y", "-v", "error", "-i", sal / "_mus0.wav", "-i", sal / "_voz.wav", "-filter_complex",
           "[0:a][1:a]sidechaincompress=threshold=0.02:ratio=5:attack=60:release=450:makeup=1[o]",
           "-map", "[o]", "-c:a", "pcm_f32le", sal / "_musica.wav"])
    corre(["ffmpeg", "-y", "-v", "error", "-i", sal / "_voz.wav", "-i", sal / "_musica.wav", "-i", sal / "_sfx.wav",
           "-filter_complex", "amix=inputs=3:normalize=0", "-c:a", "pcm_f32le", sal / "_suma.wav"])
    lufs, pico = sonoridad(sal / "_suma.wav")
    gan = min(meta - lufs, -1.5 - pico)
    for n in ("voz", "musica", "sfx", "suma"):
        corre(["ffmpeg", "-y", "-v", "error", "-i", sal / f"_{n}.wav", "-af", f"volume={gan:.2f}dB", "-c:a", "pcm_s16le",
               sal / ("mezcla.wav" if n == "suma" else f"{n}.wav")])
    for f in sal.glob("_*.wav"):
        f.unlink()
    lufs, pico = sonoridad(sal / "mezcla.wav")
    print(f"{len(voz)} lineas, {len(mus)} musicas, {len(sfx)} efectos  ->  audio/mezcla ({dur:g} s, {lufs:.1f} LUFS, pico {pico:.1f} dBTP)")
    if lufs < meta - 1:
        print(f"  Queda {meta - lufs:.1f} dB por debajo de la meta porque un golpe toca el techo: baja ese efecto con \"db\"")
    for f in faltan:
        print("  falta  " + f)
    return 1 if faltan else 0


if __name__ == "__main__":
    raise SystemExit(main())
