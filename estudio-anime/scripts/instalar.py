#!/usr/bin/env python3
"""Clona solo los repos que pide el episodio y dice como instalar cada uno.

  python3 instalar.py episodio.json                 los que usa el plan
  python3 instalar.py --solo ace-step cosyvoice     los que nombres
  python3 instalar.py --fijar ...                   en el commit verificado, para reproducir
  python3 instalar.py --ver ...                     no clona, solo lista los pasos

Los clones van a ~/estudio-anime/repos (o --destino). Los pesos de los modelos no se bajan aqui:
son decenas de GB y conviene confirmar el disco antes.
"""
import argparse
import subprocess
from pathlib import Path

from comun import cargar, repos


def usados(plan):
    s = {t["motor"] for t in plan["tomas"]} | {"hyperframes"}
    for t in plan["tomas"]:
        s |= set(t.get("apoyo", []))
        if t.get("fx"):
            s.add("p5js")
    s |= set(plan.get("apoyo", []))
    return s


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("plan", nargs="?")
    ap.add_argument("--solo", nargs="+", default=[])
    ap.add_argument("--destino", default=str(Path.home() / "estudio-anime" / "repos"))
    ap.add_argument("--fijar", action="store_true")
    ap.add_argument("--ver", action="store_true")
    a = ap.parse_args()
    R = repos()
    quiero = set(a.solo) or (usados(cargar(a.plan)[0]) if a.plan else ap.error("da un episodio.json o --solo"))
    raros = [q for q in quiero if q not in R and not q.startswith("externo:")]
    if raros:
        ap.error("no conozco: " + ", ".join(raros) + ". Validos: " + ", ".join(R))
    base = Path(a.destino)
    for r in sorted((R[q] for q in quiero if q in R), key=lambda x: x["n"]):
        print(f"\n## {r['nombre']}  ({r['licencia']}, uso comercial: {r['comercial']})")
        if r.get("aviso"):
            print("   Ojo: " + r["aviso"])
        carpeta = base / r["clave"]
        if r.get("sin_clonar"):
            print("   No hace falta clonarlo.")
        elif carpeta.exists():
            print(f"   Ya esta en {carpeta}")
        elif a.ver:
            print(f"   git clone --depth 1 {r.get('clonar_extra', '')} {r['url']} {carpeta}")
        else:
            base.mkdir(parents=True, exist_ok=True)
            extra = r.get("clonar_extra", "").split()
            prof = [] if a.fijar else ["--depth", "1"]
            ok = subprocess.run(["git", "clone", "-q", *prof, *extra, r["url"], str(carpeta)]).returncode == 0
            if ok and a.fijar:
                ok = subprocess.run(["git", "-C", str(carpeta), "checkout", "-q", r["commit"]]).returncode == 0
            print(f"   {'Clonado en' if ok else 'NO se pudo clonar en'} {carpeta}")
        for c in r["instalar"]:
            print("   $ " + c)
        for p in r.get("pesos", []):
            print("   pesos: " + p)


if __name__ == "__main__":
    main()
