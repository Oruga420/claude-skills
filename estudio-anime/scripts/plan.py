#!/usr/bin/env python3
"""Crea y revisa episodio.json, la hoja de exposicion de la que salen todas las piezas.

  python3 plan.py nuevo carpeta "Titulo"        crea la carpeta del episodio con una plantilla
  python3 plan.py revisar episodio.json [--maquina maquina.json]

Sale con codigo 1 si hay errores. Los avisos no detienen: son decisiones de direccion que conviene mirar.
"""
import argparse
import json
import sys
from pathlib import Path

from comun import cargar, dialogos, repos

PLANTILLA = {
    "titulo": "", "episodio": 1, "fps": 24, "ancho": 1920, "alto": 1080, "comercial": True,
    "paleta": {"tinta": "#1a1626", "luz": "#fff4de", "acento": "#ff5d73"},
    "foto": {"brillo": 0.16, "tinte": "calido", "grano": 4, "vineta": 0.18},
    "personajes": [{"id": "heroe", "hoja": "assets/personajes/heroe_hoja.png", "descripcion": "",
                    "voz": {"ref": "assets/voces/heroe.wav", "ref_texto": "lo que dice la muestra, palabra por palabra"}}],
    "tomas": [{
        "id": "t01", "dur": 4.0, "motor": "claude-animation-base", "plano": "general",
        "evento": "que cambia entre el primer y el ultimo cuadro",
        "lecturas": [{"t": 0.4, "dur": 1.4, "que": "lo primero que el publico debe entender"}],
        "camara": "avance lento", "entrada": "fundido", "cadencia": 2, "cruda": "crudas/t01.mp4",
        "fx": [{"tipo": "petalos", "t": 0, "dur": 4.0, "intensidad": 0.5}],
        "dialogos": [{"personaje": "heroe", "t": 2.0, "texto": "", "emocion": "", "archivo": "audio/voz/t01_1.wav"}],
        "sfx": []}],
    "tarjetas": [{"tipo": "titulo", "t": 0.8, "dur": 2.4}],
    "musica": [{"archivo": "audio/musica/fondo.mp3", "t": 0}],
}
ENTRADAS = {"corte", "fundido", "blanco", "iris", "barrido"}
PLANOS = {"general", "entero", "medio", "corto", "detalle", "subjetivo", "inserto"}


def nuevo(carpeta, titulo):
    c = Path(carpeta)
    if (c / "episodio.json").exists():
        sys.exit("Ya hay un episodio.json ahi; no lo toco.")
    for s in ("assets/personajes", "assets/fondos", "assets/voces", "crudas", "tomas", "fx", "audio/voz", "audio/musica",
              "audio/sfx", "montaje", "revision", "entrega"):
        (c / s).mkdir(parents=True, exist_ok=True)
    (c / "episodio.json").write_text(json.dumps({**PLANTILLA, "titulo": titulo}, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Listo: {c / 'episodio.json'}")


def revisar(ruta, maq):
    plan, raiz = cargar(ruta)
    R, err, avi = repos(), [], []
    estados = json.loads(Path(maq).read_text(encoding="utf-8"))["repos"] if maq else {}
    ids = [t["id"] for t in plan["tomas"]]
    for i in {i for i in ids if ids.count(i) > 1}:
        err.append(f"id repetido: {i}")
    pers = {p["id"] for p in plan.get("personajes", [])}
    voces = dialogos(plan, raiz)
    seguidas = 1
    for k, t in enumerate(plan["tomas"]):
        q, dur = t["id"], float(t["dur"])
        m = t.get("motor", "")
        if m not in R and not m.startswith("externo:"):
            err.append(f"{q}: motor desconocido '{m}'")
        r = R.get(m, {})
        if estados.get(m, {}).get("estado") == "externo":
            avi.append(f"{q}: {m} no cabe en esta maquina ({estados[m]['por']}). Opcion: {estados[m]['externo'] or 'otro motor'}")
        if r.get("clip_max_s") and dur > r["clip_max_s"]:
            err.append(f"{q}: dura {dur:g} s y {m} da {r['clip_max_s']:g} s por clip. Parte la toma o usa framepack")
        if plan.get("comercial") and r.get("comercial") == "condicionado":
            avi.append(f"{q}: {m} tiene condiciones para uso comercial. {r.get('aviso', '')}")
        if t.get("entrada", "corte") not in ENTRADAS:
            err.append(f"{q}: entrada '{t['entrada']}' no existe. Usa {', '.join(sorted(ENTRADAS))}")
        if t.get("plano") not in PLANOS:
            avi.append(f"{q}: plano '{t.get('plano')}' fuera de la lista ({', '.join(sorted(PLANOS))})")
        if not str(t.get("evento", "")).strip():
            err.append(f"{q}: no tiene evento. Si nada cambia en la toma, sobra")
        fin = 0.0
        lect = sorted(t.get("lecturas", []), key=lambda x: x["t"])
        if not lect:
            avi.append(f"{q}: sin lecturas. No hay forma de saber si la duracion alcanza")
        for L in lect:
            if L["dur"] < 0.5:
                avi.append(f"{q}: la lectura '{L['que'][:40]}' dura {L['dur']:g} s; con menos de 0.5 s no se entiende")
            if L["t"] < fin - 1e-6:
                avi.append(f"{q}: la lectura '{L['que'][:40]}' empieza antes de que acabe la anterior")
            fin = L["t"] + L["dur"]
        if fin > dur + 1e-6:
            err.append(f"{q}: las lecturas acaban en {fin:g} s y la toma dura {dur:g} s")
        elif lect and dur - fin > 2.0:
            avi.append(f"{q}: {dur - fin:.1f} s sin nada nuevo que leer al final")
        if k and t.get("plano") == plan["tomas"][k - 1].get("plano"):
            seguidas += 1
            if seguidas == 3:
                avi.append(f"{q}: tercer plano '{t['plano']}' seguido. Cambia el tamano para que el corte se sienta")
        else:
            seguidas = 1
    for a, b in zip(voces, voces[1:]):
        if a["abs"] + a["dur"] > b["abs"] + 0.05 and not b.get("encima"):
            err.append(f"{b['toma']}: '{b['texto'][:30]}' pisa la linea anterior. Muevela o pon \"encima\": true")
    porid = {t["id"]: t for t in plan["tomas"]}
    for d in voces:
        t = porid[d["toma"]]
        if d.get("personaje") not in pers:
            err.append(f"{d['toma']}: el personaje '{d.get('personaje')}' no esta en personajes")
        sobra = d["abs"] + d["dur"] - (t["inicio"] + float(t["dur"]))
        if sobra > 0.05 and not d.get("puente"):
            err.append(f"{d['toma']}: '{d['texto'][:30]}' se sale {sobra:.2f} s de la toma"
                       + ("" if d["real"] else " (estimado)") + ". Alarga la toma o pon \"puente\": true si cruza el corte a proposito")
        if len(d["texto"]) / max(d["dur"], .01) > 21:
            avi.append(f"{d['toma']}: subtitulo muy rapido de leer ({len(d['texto']) / d['dur']:.0f} caracteres por segundo)")
    for c in plan.get("tarjetas", []):
        if c["t"] + c["dur"] > plan["dur_total"] + .01:
            err.append(f"tarjeta '{c['tipo']}': acaba en {c['t'] + c['dur']:g} s y el episodio dura {plan['dur_total']:g}")
        if c["dur"] < 1.5:
            avi.append(f"tarjeta '{c['tipo']}': {c['dur']:g} s es poco para leerla; dale 2 o mas")
        if c["tipo"] == "fin" and any(d["abs"] < c["t"] + c["dur"] and d["abs"] + d["dur"] > c["t"] for d in voces):
            avi.append("la tarjeta final cae encima de un subtitulo")
    print(f"{plan['titulo']}  {plan['ancho']}x{plan['alto']} a {plan['fps']} fps, {plan['dur_total']:g} s, {len(ids)} tomas\n")
    for t in plan["tomas"]:
        print(f"{t['inicio']:7.2f} {t['id']:<6} {float(t['dur']):5.2f} s  {t.get('plano', ''):<9} {t.get('motor', ''):<22} {t.get('evento', '')[:60]}")
    print()
    for e in err:
        print("ERROR  " + e)
    for v in avi:
        print("aviso  " + v)
    print(f"\n{len(err)} errores, {len(avi)} avisos")
    return 1 if err else 0


def main():
    ap = argparse.ArgumentParser()
    s = ap.add_subparsers(dest="que", required=True)
    n = s.add_parser("nuevo")
    n.add_argument("carpeta")
    n.add_argument("titulo")
    r = s.add_parser("revisar")
    r.add_argument("plan")
    r.add_argument("--maquina")
    a = ap.parse_args()
    if a.que == "nuevo":
        nuevo(a.carpeta, a.titulo)
        return 0
    return revisar(a.plan, a.maquina)


if __name__ == "__main__":
    raise SystemExit(main())
