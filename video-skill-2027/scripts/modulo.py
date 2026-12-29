#!/usr/bin/env python3
"""Abre módulos completos: junta GUIA.md, PAQUETE.txt y los archivos sueltos en su estructura original.

Uso: python3 modulo.py hyperframes-core gsap-core        abre en ./modulos-abiertos/
     python3 modulo.py hyperframes-core --en otra/ruta
     python3 modulo.py hyperframes-core --lista           solo dice qué trae
"""
from __future__ import annotations
import argparse, shutil, sys
from pathlib import Path

MOD = Path(__file__).resolve().parent.parent / "modulos"
MARCA = b"=====VS2027 "
# Efectos idénticos en dos módulos: se guardan una vez y se copian al abrir.
COMPARTE = {"website-to-video": ("hyperframes-media/assets/sfx", "assets/sfx")}


def leer(paquete: Path):
    d = paquete.read_bytes(); i = 0
    while i < len(d):
        if not d.startswith(MARCA, i):
            sys.exit(f"{paquete}: paquete dañado en el byte {i}")
        fin = d.index(b"=====\n", i + len(MARCA)); largo, ruta = d[i + len(MARCA):fin].decode().split(" ", 1)
        a = fin + 6; b = a + int(largo); yield ruta, d[a:b]; i = b + 1


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("modulos", nargs="+"); p.add_argument("--en", default="modulos-abiertos"); p.add_argument("--lista", action="store_true")
    a = p.parse_args()
    for m in a.modulos:
        src = MOD / m
        if not (src / "GUIA.md").is_file():
            sys.exit(f"No existe el módulo {m}. Mira references/modulos.md")
        paq = src / "PAQUETE.txt"; textos = list(leer(paq)) if paq.is_file() else []
        sueltos = [(f, f.relative_to(src)) for f in src.rglob("*") if f.is_file() and f != paq]
        if m in COMPARTE:
            de, a_ = COMPARTE[m]; sueltos += [(f, Path(a_) / f.name) for f in sorted((MOD / de).glob("*.mp3"))]
        if a.lista:
            print(m); [print("  " + r) for r in sorted([str(r) for _, r in sueltos] + [r for r, _ in textos])]; continue
        out = Path(a.en) / m; raiz = out.resolve()
        for f, r in sueltos:
            d = out / r; d.parent.mkdir(parents=True, exist_ok=True); shutil.copyfile(f, d)
        for r, c in textos:
            d = out / r
            if raiz not in d.resolve().parents:
                sys.exit(f"Ruta no permitida en {m}: {r}")
            d.parent.mkdir(parents=True, exist_ok=True); d.write_bytes(c)
        print(out / "GUIA.md")


if __name__ == "__main__":
    main()
