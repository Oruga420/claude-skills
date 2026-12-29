#!/usr/bin/env python3
"""Jueces de video: prepara el material que ven y junta sus notas. Necesita ffmpeg y Pillow.

  python3 jueces.py preparar final.mp4 --guion guion.txt --salida jueces/ [--cada 2] [--foco 17-30]
  python3 jueces.py calificar jueces/            sale con 0 si pasa y con 1 si no

Cada juez deja su archivo juez-<nombre>.json en la carpeta, con la forma que trae su hoja.
"""
from __future__ import annotations
import argparse, json, re, subprocess, sys, tempfile
from pathlib import Path

MINIMO = 7.5
JUECES = {
    "visual": ("dirección visual", "Composición, calidad de la animación, legibilidad en un teléfono, textos tapados o cortados, "
               "continuidad de los personajes, escenas que parecen diapositivas."),
    "contenido": ("contenido", "Que se entienda a la primera, que los datos coincidan con las fuentes del guion, que la pantalla y la voz "
                  "digan lo mismo, que no prometa de más."),
    "publico": ("público", "Gancho de los primeros segundos, ritmo, partes que aburren, si dan ganas de llegar al final y de compartirlo."),
}
HOJA = """# Hoja del juez de {titulo}

No hiciste este video. Míralo como alguien que lo encuentra en su teléfono y sé exigente: 5 es un video correcto que se olvida, 7 es bueno, 9 es de los mejores que has visto.

**Qué miras:** {que}

**Material:** {hojas}. Se leen de izquierda a derecha y cada cuadro trae su segundo. {foco}{guion}
{medidas}

Solo ves cuadros y texto, no oyes el audio. Si algo depende de oírlo, ponlo en `sin_revisar` y no lo castigues.

Escribe `juez-{clave}.json` con esta forma. `gravedad` es `grave` (dato falso, personaje equivocado, texto ilegible, corte o desfase), `media` o `leve`. Cada problema lleva el segundo en que se ve y un arreglo concreto.

```json
{{"juez": "{clave}", "nota": 0.0, "lo_mejor": "", "problemas": [{{"segundo": 0.0, "gravedad": "leve", "que": "", "arreglo": ""}}], "sin_revisar": ""}}
```
"""


def corre(*a: str) -> str:
    r = subprocess.run(a, capture_output=True, text=True)
    if r.returncode and a[0] == "ffprobe":
        sys.exit(f"No pude abrir el video: {r.stderr.strip()[:200]}")
    return r.stdout + r.stderr


def hoja(video: str, tiempos: list[float], ancho: int, alto: int, cols: int, destino: Path) -> None:
    from PIL import Image, ImageDraw, ImageFont
    fuente = ImageFont.load_default(size=16)
    filas = -(-len(tiempos) // cols)
    lienzo = Image.new("RGB", (cols * (ancho + 6), filas * (alto + 26)), "white")
    d = ImageDraw.Draw(lienzo)
    with tempfile.TemporaryDirectory() as tmp:
        for i, t in enumerate(tiempos):
            f = Path(tmp) / f"{i}.png"
            corre("ffmpeg", "-v", "error", "-y", "-ss", f"{t:.3f}", "-i", video, "-frames:v", "1", "-vf", f"scale={ancho}:{alto}", str(f))
            x, y = (i % cols) * (ancho + 6), (i // cols) * (alto + 26)
            d.text((x + 4, y + 2), f"{t:.1f} s", fill="black", font=fuente)
            if f.is_file():
                lienzo.paste(Image.open(f).convert("RGB"), (x, y + 22))
    for calidad in (84, 72, 60, 48):  # muchas herramientas no muestran imágenes de más de medio mega
        lienzo.save(destino, quality=calidad)
        if destino.stat().st_size < 480_000:
            break


def preparar(a: argparse.Namespace) -> int:
    sal = Path(a.salida); sal.mkdir(parents=True, exist_ok=True)
    info = json.loads(corre("ffprobe", "-v", "error", "-show_entries", "format=duration:stream=codec_type,width,height", "-of", "json", a.video))
    v = next(s for s in info["streams"] if s["codec_type"] == "video"); dur = float(info["format"]["duration"])
    audio = any(s["codec_type"] == "audio" for s in info["streams"]); vertical = v["height"] >= v["width"]
    ancho = 250 if vertical else 480; alto = round(ancho * v["height"] / v["width"] / 2) * 2; cols = 6 if vertical else 3; por = cols * (3 if vertical else 5)
    cada = a.cada or max(0.5, min(2.0, dur / 90)); ts = [round(min(k * cada + cada / 2, dur - 0.05), 2) for k in range(max(1, int(dur / cada)))]
    nombres = []
    for k in range(0, len(ts), por):
        nombres.append(f"hoja-{k // por + 1:02d}.jpg"); hoja(a.video, ts[k:k + por], ancho, alto, cols, sal / nombres[-1])
    foco = ""
    if a.foco:
        x, y = (float(n) for n in a.foco.split("-")); hoja(a.video, [x + (y - x) * (k + .5) / por for k in range(por)], ancho, alto, cols, sal / "foco.jpg")
        foco = f"`foco.jpg` muestra más seguido del segundo {x:g} al {y:g}. "
    med = [f"{v['width']}x{v['height']}, {dur:.1f} s"]
    if audio:
        s = corre("ffmpeg", "-hide_banner", "-nostats", "-i", a.video, "-map", "0:a:0", "-af", "ebur128=peak=true,silencedetect=n=-45dB:d=0.8", "-f", "null", "-")
        lufs, pico = re.findall(r"I:\s+(-?[\d.]+) LUFS", s), re.findall(r"Peak:\s+(-?[\d.]+) dBFS", s)
        med.append(f"volumen {lufs[-1] if lufs else '?'} LUFS, pico {pico[-1] if pico else '?'} dBFS, silencios largos: {', '.join(re.findall(r'silence_start: ([\d.]+)', s)) or 'ninguno'}")
    else:
        med.append("sin pista de audio")
    n = corre("ffmpeg", "-hide_banner", "-nostats", "-i", a.video, "-vf", "scale=160:-2,blackdetect=d=0.2:pix_th=0.06", "-an", "-f", "null", "-")
    med.append("cuadros negros: " + (", ".join(re.findall(r"black_start:([\d.]+)", n)) or "ninguno"))
    guion = ""
    if a.guion:
        (sal / "guion.txt").write_text(Path(a.guion).read_text(encoding="utf-8"), encoding="utf-8"); guion = "`guion.txt` trae lo que dice la voz y las fuentes."
    for clave, (titulo, que) in JUECES.items():
        (sal / f"juez-{clave}.md").write_text(HOJA.format(clave=clave, titulo=titulo, que=que, hojas=", ".join(f"`{x}`" for x in nombres), foco=foco, guion=guion,
                                                          medidas="\n**Medidas:** " + "; ".join(med) + "."), encoding="utf-8")
    print(f"{len(nombres)} hojas con {len(ts)} cuadros en {sal}\n" + "\n".join(med)); return 0


def calificar(a: argparse.Namespace) -> int:
    fs = sorted(Path(a.carpeta).glob("juez-*.json"))
    if len(fs) < 2:
        sys.exit("Faltan notas: hacen falta por lo menos dos jueces.")
    notas, todos = [], []
    for f in fs:
        d = json.loads(f.read_text(encoding="utf-8")); nota = float(d["nota"])
        if not 0 <= nota <= 10:
            sys.exit(f"{f.name}: la nota va de 0 a 10.")
        notas.append(nota); todos += [(("grave", "media", "leve").index(p["gravedad"]), float(p["segundo"]), d["juez"], p) for p in d.get("problemas", [])]
        print(f"{d['juez']:<10} {nota:.1f}  {d.get('lo_mejor', '')}")
    prom, graves = sum(notas) / len(notas), sum(p[0] == 0 for p in todos); pasa = prom >= MINIMO and not graves
    print(f"\nPromedio {prom:.2f}, problemas graves: {graves}. {'PASA' if pasa else 'NO PASA'}\n")
    for g, s, j, p in sorted(todos, key=lambda x: x[:2]):
        print(f"[{p['gravedad']}] {s:.1f} s ({j}) {p['que']} -> {p['arreglo']}")
    return 0 if pasa else 1


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); sp = ap.add_subparsers(dest="c", required=True)
    p = sp.add_parser("preparar"); p.add_argument("video"); p.add_argument("--guion"); p.add_argument("--salida", default="jueces"); p.add_argument("--cada", type=float); p.add_argument("--foco"); p.set_defaults(f=preparar)
    p = sp.add_parser("calificar"); p.add_argument("carpeta"); p.set_defaults(f=calificar)
    a = ap.parse_args(); sys.exit(a.f(a))
