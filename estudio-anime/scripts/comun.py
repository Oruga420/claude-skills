"""Funciones compartidas por los scripts de estudio-anime. Solo biblioteca estandar + ffmpeg."""
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

AQUI = Path(__file__).resolve().parent


def repos():
    return {r["clave"]: r for r in json.loads((AQUI / "repos.json").read_text(encoding="utf-8"))["repos"]}


def cargar(ruta):
    """Lee episodio.json. Devuelve (plan, carpeta_del_proyecto)."""
    ruta = Path(ruta)
    if ruta.is_dir():
        ruta = ruta / "episodio.json"
    if not ruta.exists():
        sys.exit(f"No existe {ruta}")
    try:
        plan = json.loads(ruta.read_text(encoding="utf-8"))
    except json.JSONDecodeError as e:
        sys.exit(f"{ruta} no es JSON valido: {e}")
    t = 0.0
    for toma in plan.get("tomas", []):  # el inicio siempre se calcula: asi nadie lo desincroniza a mano
        toma["inicio"] = round(t, 4)
        t += float(toma["dur"])
    plan["dur_total"] = round(t, 4)
    return plan, ruta.resolve().parent


def corre(cmd, **kw):
    r = subprocess.run([str(c) for c in cmd], capture_output=True, text=True, **kw)
    if r.returncode != 0:
        sys.exit("Fallo: " + " ".join(str(c) for c in cmd)[:400] + "\n" + r.stderr[-1800:])
    return r


def exige_ffmpeg():
    for b in ("ffmpeg", "ffprobe"):
        if not shutil.which(b):
            sys.exit(f"Falta {b}. Instala FFmpeg y vuelve a intentar.")


def sonda(ruta):
    """dur, ancho, alto, fps, tiene_audio de un archivo de video o audio."""
    r = corre(["ffprobe", "-v", "error", "-show_entries",
               "format=duration:stream=codec_type,width,height,avg_frame_rate", "-of", "json", ruta])
    j = json.loads(r.stdout)
    crudo = j.get("format", {}).get("duration") or 0  # un WebM grabado por el navegador no trae duracion
    o = {"dur": 0.0 if crudo == "N/A" else float(crudo), "ancho": 0, "alto": 0, "fps": 0.0, "audio": False}
    for s in j.get("streams", []):
        if s["codec_type"] == "video" and not o["ancho"]:
            o["ancho"], o["alto"] = s.get("width", 0), s.get("height", 0)
            n, _, d = s.get("avg_frame_rate", "0/1").partition("/")
            o["fps"] = round(float(n) / float(d or 1), 3) if float(d or 1) else 0.0
        if s["codec_type"] == "audio":
            o["audio"] = True
    return o


def sonoridad(ruta):
    """(LUFS integrado, pico real en dBTP). -70 si el archivo es silencio."""
    r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(ruta), "-map", "0:a:0", "-af",
                        "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True)
    fin = r.stderr.rsplit("Summary:", 1)[-1]
    i = re.search(r"I:\s+(-?[\d.]+) LUFS", fin)
    p = re.search(r"Peak:\s+(-?[\d.]+|-inf) dBFS", fin)
    lufs = float(i.group(1)) if i else -70.0
    pico = float(p.group(1)) if p and p.group(1) != "-inf" else -70.0
    return lufs, pico


def dialogos(plan, raiz):
    """Todos los dialogos con tiempo absoluto. dur sale del audio si existe; si no, se estima por texto."""
    out = []
    for toma in plan["tomas"]:
        for k, d in enumerate(toma.get("dialogos", []), 1):
            f = raiz / d["archivo"] if d.get("archivo") else None
            real = bool(f and f.exists())
            dur = sonda(f)["dur"] if real else max(0.6, len(d["texto"]) / 15.0)
            out.append({**d, "toma": toma["id"], "n": k, "abs": round(toma["inicio"] + float(d.get("t", 0)), 4),
                        "dur": round(dur, 3), "real": real, "ruta": str(f) if real else None})
    return sorted(out, key=lambda x: x["abs"])
