#!/usr/bin/env python3
"""Mira la maquina y dice que repos caben en ella.

  python3 doctor.py                    tabla legible
  python3 doctor.py --json maquina.json   ademas guarda el resultado para plan.py
  python3 doctor.py --vram 8              simula otra GPU (en GB) sin estar en esa maquina
"""
import argparse
import json
import os
import platform
import re
import shutil
import subprocess
from pathlib import Path

from comun import repos


def salida(cmd):
    try:
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=25)
        return (r.stdout or r.stderr).strip()
    except Exception:
        return ""


def chrome():
    for v in ("CHROME_PATH", "PUPPETEER_EXECUTABLE_PATH"):
        if os.environ.get(v) and Path(os.environ[v]).exists():
            return os.environ[v]
    for n in ("google-chrome", "google-chrome-stable", "chromium", "chromium-browser", "chrome", "msedge"):
        if shutil.which(n):
            return shutil.which(n)
    for p in (r"C:\Program Files\Google\Chrome\Application\chrome.exe",
              r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
              "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"):
        if Path(p).exists():
            return p
    return None


def maquina(vram=None):
    so = {"Linux": "linux", "Windows": "windows", "Darwin": "mac"}.get(platform.system(), "linux")
    gpu, gb = None, 0.0
    q = salida(["nvidia-smi", "--query-gpu=name,memory.total", "--format=csv,noheader,nounits"])
    filas = [f.rsplit(",", 1) for f in q.splitlines() if re.search(r",\s*\d+$", f)]
    if filas:
        nombre, mem = max(filas, key=lambda f: float(f[1]))
        gpu, gb = nombre.strip(), round(float(mem) / 1024, 1)
    if vram is not None:
        gpu, gb = (f"simulada de {vram:g} GB" if vram else None), float(vram)
    nodo = re.search(r"v?(\d+)\.(\d+)", salida(["node", "--version"]) or "")
    return {
        "so": so, "gpu": gpu, "vram_gb": gb, "cpu_nucleos": os.cpu_count(),
        "disco_libre_gb": round(shutil.disk_usage(Path.home()).free / 1e9),
        "node": f"{nodo.group(1)}.{nodo.group(2)}" if nodo else None,
        "ffmpeg": bool(shutil.which("ffmpeg") and shutil.which("ffprobe")),
        "chrome": chrome(), "git": bool(shutil.which("git")),
        "conda": bool(shutil.which("conda") or shutil.which("mamba")), "uv": bool(shutil.which("uv")),
        "docker": bool(shutil.which("docker")),
    }


def veredicto(r, m):
    """listo | justo | externo, y el porque."""
    if m["so"] not in r["so"]:
        return "externo", "no corre en " + m["so"]
    v = r["vram_min_gb"]
    if v == 0 and not r.get("necesita_gpu"):
        return "listo", r["nota_hw"]
    if not m["gpu"]:
        if r.get("cpu"):
            return "justo", "sin GPU NVIDIA: corre en CPU o MPS, mas lento"
        return "externo", "pide GPU y aqui no hay"
    if v is None:
        return "justo", r["nota_hw"]
    # Las tarjetas de "8 GB" reportan 7.6 a 8.0: se compara con un poco de margen.
    if m["vram_gb"] + 0.6 < v:
        return "externo", f"pide {v} GB y hay {m['vram_gb']:g}"
    return ("listo" if m["vram_gb"] >= v * 1.5 or r.get("necesita_gpu") else "justo"), r["nota_hw"]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--json")
    ap.add_argument("--vram", type=float)
    a = ap.parse_args()
    m = maquina(a.vram)
    print(f"Sistema {m['so']}, {m['cpu_nucleos']} nucleos, {m['disco_libre_gb']} GB libres")
    print(f"GPU     {m['gpu'] or 'ninguna NVIDIA'}" + (f" ({m['vram_gb']:g} GB)" if m["gpu"] else ""))
    falta = [n for n, ok in (("Node 22.19+", m["node"] and tuple(map(int, m["node"].split("."))) >= (22, 19)),
                             ("FFmpeg", m["ffmpeg"]), ("Chrome", m["chrome"]), ("git", m["git"])) if not ok]
    print("Base    " + ("completa" if not falta else "FALTA: " + ", ".join(falta)))
    res = {}
    print()
    for r in repos().values():
        e, por = veredicto(r, m)
        res[r["clave"]] = {"estado": e, "por": por, "externo": r.get("externo")}
        print(f"{r['n']:>2} {e:<8} {r['clave']:<22} {por}")
        if e == "externo" and r.get("externo"):
            print(f"{'':12}{'':<22} en su lugar: {r['externo']}")
    n = [x["estado"] for x in res.values()]
    print(f"\n{n.count('listo')} listos, {n.count('justo')} justos, {n.count('externo')} por fuera")
    if a.json:
        Path(a.json).write_text(json.dumps({"maquina": m, "repos": res}, ensure_ascii=False, indent=2), encoding="utf-8")
    return 1 if falta else 0


if __name__ == "__main__":
    raise SystemExit(main())
