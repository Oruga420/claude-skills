#!/usr/bin/env python3
"""Selector de Video Skill 2027: de seis respuestas a un equipo de skills, módulos y conectores.

Uso: python3 elegir.py --tipo promo --material web --look codigo --formato vertical-corto --audio musica
     python3 elegir.py ... --json      salida para leer desde código
     python3 elegir.py --tabla         escribe la tabla completa de rutas en Markdown
"""
from __future__ import annotations
import argparse, itertools, json, sys
from pathlib import Path

MOD = Path(__file__).resolve().parent.parent / "modulos"
TIPOS = ("serie", "explicar", "historia", "promo", "musical", "edicion", "tour")
MATERIALES = ("idea", "texto", "conversacion", "manga", "imagenes", "clips", "web", "cancion")
LOOKS = ("codigo", "ia", "anime", "3d", "datos", "mates")
FORMATOS = {"vertical-corto": ("1080x1920", "hasta 60 s", "short-form"),
            "vertical-largo": ("1080x1920", "1 a 3 min", "short-form"),
            "horizontal-corto": ("1920x1080", "hasta 60 s", None),
            "horizontal-largo": ("1920x1080", "1 a 3 min o más", "long-form")}
AUDIOS = ("voz", "personajes", "musica", "efectos", "nada")
GASTOS = ("nada", "poco", "libre")

HF = ["hyperframes-core", "hyperframes-animation"]
CLIPS_IA = ["seedance-2-5", "guias-creativas/video-gen-prompting"]
MOTOR_LOOK = {"codigo": HF + ["motion-graphics"], "3d": ["threejs-fundamentals", "threejs-animation", "threejs-lighting"],
              "datos": ["d3-viz", "guias-creativas/data-visualization"] + HF, "mates": ["manimgx", "manim-composer"],
              "ia": CLIPS_IA, "anime": []}
SKILLS = {"story-time": "la receta de tu serie, sin tus personajes originales: pide los assets antes de dibujarlos",
          "ruche": "módulos hyperframes-core y motion-graphics", "video-report-it": "módulos hyperframes-core y remotion-best-practices",
          "estudio-anime": "módulos svg-character-animation y character-rigging", "manga-a-anime": "clips con Higgsfield a partir de las viñetas",
          "create-character-sheet": "una hoja de personaje con el generador de imágenes", "create-location-sheet": "una hoja de locación con el generador de imágenes",
          "hallmark": "módulo visual-style"}


def elegir(tipo: str, material: list[str], look: str, formato: str, audio: list[str], gasto: str = "libre") -> dict:
    m, avisos, manda, apoyo, mods = set(material), [], None, [], []
    if gasto == "nada" and look == "ia":
        avisos.append("Pidió no gastar y los clips con IA cuestan: lo paso a dibujado en código.")
        look = "codigo"

    if tipo == "serie":
        manda = "story-time"
        mods += MOTOR_LOOK[look]
        if look == "anime":
            apoyo.append("estudio-anime")
        avisos.append("Oruga y Juka salen de los assets de story-time, nunca inventados.")
    elif tipo == "historia":
        if "manga" in m and gasto == "nada":
            mods += HF
            avisos.append("manga-a-anime gasta créditos: sin gasto, anima las viñetas en código con recortes, paneos y globos.")
        elif "manga" in m:
            manda = "manga-a-anime"
        elif look in ("anime", "codigo"):
            manda = "estudio-anime"
            mods += ["svg-character-animation", "character-rigging"] if look == "codigo" else []
        else:
            mods += MOTOR_LOOK[look]
        if look in ("ia", "anime") and "manga" not in m:
            apoyo += ["create-character-sheet", "create-location-sheet"]
        mods.append("guias-creativas/storytelling")
        if manda is None and look == "ia":
            mods.append("guias-creativas/cinematic")
    elif tipo == "explicar":
        if "conversacion" in m:
            manda = "ruche"
        elif "texto" in m:
            manda = "video-report-it"
        if look == "anime":
            apoyo.append("estudio-anime")
        # ruche y video-report-it ya traen su propio Remotion: solo se suma motor si el look pide otro.
        if manda is None or look not in ("codigo", "anime"):
            mods += MOTOR_LOOK[look]
        if manda is None:
            mods.append("guias-creativas/storytelling")
    elif tipo == "promo":
        if "cancion" in m:
            mods.append("music-to-video")
        if "web" in m:
            mods.append("website-to-video")
        mods += MOTOR_LOOK[look]
        if look == "anime":
            manda = "estudio-anime"
        elif look != "ia":
            apoyo.append("hallmark")
    elif tipo == "musical":
        mods += ["music-to-video"] + (MOTOR_LOOK[look] if look != "codigo" else HF)
        if look == "anime":
            apoyo.append("estudio-anime")
        if "cancion" not in m:
            avisos.append("No hay canción todavía: hazla en Suno antes de animar, porque el ritmo define los cortes.")
    elif tipo == "edicion":
        mods += ["video-understand", "video-edit", "ffmpeg"]
        if look != "ia":
            mods += {"codigo": HF, "anime": []}.get(look, MOTOR_LOOK[look])
        if "clips" not in m:
            avisos.append("Para editar hace falta el video: pídelo antes de empezar.")
    elif tipo == "tour":
        mods += ["playwright-recording" if "web" not in m else "website-to-video", "guias-creativas/screen-recording"] + HF

    if "clips" in m and tipo != "edicion":
        mods += ["video-understand", "ffmpeg"]
    if "imagenes" in m and look == "ia" and tipo != "historia":
        apoyo.append("create-character-sheet")
    guia = FORMATOS[formato][2]
    if guia and tipo not in ("musical",):
        mods.append(f"guias-creativas/{guia}")

    con, pago = [], []
    audio = [a for a in audio if a != "nada"]
    if gasto == "nada" and audio:
        avisos.append("Pidió no gastar: usa los efectos y la música incluidos, y pregunta si la voz sí se paga.")
    if "voz" in audio or "personajes" in audio:
        con.append("ElevenLabs"); pago.append("voz")
        mods.append("guias-creativas/voice-performance-director")
        mods.append("guias-creativas/subtitle-sync")
    if "musica" in audio and "cancion" not in m:
        con.append("Suno o ElevenLabs"); pago.append("música")
    if "efectos" in audio:
        con.append("ElevenLabs"); mods.append("guias-creativas/sound-design")
        avisos.append("Primero revisa los efectos gratis de modulos/hyperframes-media/assets/sfx y genera solo los que falten.")
    if look == "ia" or manda == "manga-a-anime":
        con.append("Higgsfield"); pago.append("clips de video")
    if apoyo and any(a.startswith("create-") for a in apoyo) or manda == "estudio-anime":
        con.append("Higgsfield"); pago.append("imágenes de referencia")
    if gasto == "nada":
        pago = [p for p in pago if p == "voz"]
    if manda == "video-report-it":
        avisos.append("Su render normal usa RunPod. Aquí se puede renderizar en el entorno; dilo en el plan.")
    if look == "3d":
        avisos.append("El 3D se dibuja sin tarjeta gráfica: escenas cortas y pocas luces.")

    u = lambda xs: list(dict.fromkeys(xs))
    tam, dur, _ = FORMATOS[formato]
    return {"manda": manda, "apoyo": [a for a in u(apoyo) if a != manda], "modulos": u(mods), "conectores": u(con),
            "gasta": u(pago), "tamano": tam, "duracion": dur, "avisos": avisos,
            "si_falta": {s: SKILLS[s] for s in u([manda] * bool(manda) + apoyo)}}


def ruta(mod: str) -> Path:
    return MOD / f"{mod}.md" if mod.startswith("guias-creativas/") else MOD / mod / "GUIA.md"


def pinta(r: dict) -> str:
    o = [f"Manda: {r['manda'] or 'esta misma skill, con los módulos de abajo'}"]
    if r["apoyo"]: o.append("Apoyan: " + ", ".join(r["apoyo"]))
    o.append("Lee: " + ", ".join(str(ruta(x).relative_to(MOD.parent)) for x in r["modulos"]) if r["modulos"] else "Lee: nada más")
    llenos = [x for x in r["modulos"] if (MOD / x / "PAQUETE.txt").is_file()]
    if llenos: o.append("Abre completos: python3 scripts/modulo.py " + " ".join(llenos))
    o.append(f"Formato: {r['tamano']}, {r['duracion']}")
    o.append("Conectores: " + (", ".join(r["conectores"]) or "ninguno"))
    o.append("Gasta créditos: " + (", ".join(r["gasta"]) or "nada"))
    o += [f"Ojo: {a}" for a in r["avisos"]]
    o += [f"Si {s} no está guardada: {v}" for s, v in r["si_falta"].items()]
    return "\n".join(o)


def tabla() -> str:
    f = ["# Rutas", "", "Generada con `python3 scripts/elegir.py --tabla`. No la edites a mano.", "",
         "Audio y formato suman módulos encima de esta base. Si el material es mixto, corre el selector.", "",
         "| Tipo | Material | Look | Manda | Apoyan | Módulos base |", "|---|---|---|---|---|---|"]
    base = {"serie": ["idea"], "explicar": ["idea", "texto", "conversacion"], "historia": ["idea", "manga"], "promo": ["idea", "web", "cancion"],
            "musical": ["cancion"], "edicion": ["clips"], "tour": ["web", "idea"]}
    for t in TIPOS:
        for mat, l in itertools.product(base[t], LOOKS):
            r = elegir(t, [mat], l, "horizontal-corto", ["nada"])
            f.append(f"| {t} | {mat} | {l} | {r['manda'] or 'esta skill'} | {', '.join(r['apoyo']) or 'nadie'} | {', '.join(r['modulos']) or 'ninguno'} |")
    return "\n".join(f) + "\n"


def lista(txt: str, validos, campo: str) -> list[str]:
    xs = [x.strip().lower() for x in txt.split(",") if x.strip()]
    malos = [x for x in xs if x not in validos]
    if malos or not xs:
        sys.exit(f"--{campo}: no conozco {', '.join(malos) or 'un valor vacío'}. Usa: {', '.join(validos)}")
    return xs


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--tipo", choices=TIPOS, default="explicar"); p.add_argument("--material", default="idea")
    p.add_argument("--look", choices=LOOKS, default="codigo"); p.add_argument("--formato", choices=tuple(FORMATOS), default="vertical-corto")
    p.add_argument("--audio", default="voz,musica"); p.add_argument("--gasto", choices=GASTOS, default="libre")
    p.add_argument("--json", action="store_true"); p.add_argument("--tabla", action="store_true")
    a = p.parse_args()
    if a.tabla:
        print(tabla(), end=""); return
    r = elegir(a.tipo, lista(a.material, MATERIALES, "material"), a.look, a.formato, lista(a.audio, AUDIOS, "audio"), a.gasto)
    print(json.dumps(r, ensure_ascii=False, indent=2) if a.json else pinta(r))


if __name__ == "__main__":
    main()
