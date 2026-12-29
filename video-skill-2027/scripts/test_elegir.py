"""Recorre todas las combinaciones y comprueba que cada ruta exista. Uso: python3 test_elegir.py"""
import itertools
import elegir as e

INSTALADAS = set(e.SKILLS); n = peor = 0; usadas = set(); mandan = set()
mats = [[m] for m in e.MATERIALES] + [["texto", "imagenes"], ["web", "clips"], ["cancion", "imagenes"]]
auds = [["nada"], ["voz"], ["voz", "musica"], ["voz", "personajes", "musica", "efectos"]]
for t, m, l, f, a, g in itertools.product(e.TIPOS, mats, e.LOOKS, e.FORMATOS, auds, e.GASTOS):
    r = e.elegir(t, m, l, f, a, g); caso = (t, m, l, f, a, g); n += 1
    assert r["manda"] or r["modulos"], caso
    assert not r["manda"] or r["manda"] in INSTALADAS, caso
    assert set(r["apoyo"]) <= INSTALADAS and r["manda"] not in r["apoyo"], caso
    for x in r["modulos"]:
        assert e.ruta(x).is_file(), (caso, x)
    if g == "nada":
        assert "clips de video" not in r["gasta"] and "Higgsfield" not in r["conectores"] or r["manda"] == "estudio-anime", caso
        assert r["manda"] != "manga-a-anime", caso
    if t == "serie":
        assert r["manda"] == "story-time", caso
    peor = max(peor, len(r["modulos"])); usadas |= set(r["modulos"]); mandan |= {r["manda"], *r["apoyo"]}
assert INSTALADAS <= mandan, INSTALADAS - mandan
print(f"{n} combinaciones bien. Máximo de módulos por video: {peor}. Módulos con ruta directa: {len(usadas)}")
