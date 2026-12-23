#!/usr/bin/env python3
"""Arma el proyecto de HyperFrames del episodio: tomas, efectos, transiciones, subtitulos, tarjetas y audio.

  python3 montar.py episodio.json             escribe montaje/ (index.html editable)
  python3 montar.py episodio.json --render    ademas saca entrega/<titulo>.mp4
  python3 montar.py episodio.json --limpio    sin subtitulos, para doblar o traducir

Despues de generar, montaje/index.html se puede editar a mano o en HyperFrames Studio. Si vuelves a correr este
script se reescribe: los cambios de contenido van en episodio.json.
"""
import argparse
import html
import json
import os
import re
import shutil
import subprocess
import sys
import unicodedata
from pathlib import Path

from comun import cargar, corre, dialogos, exige_ffmpeg, sonda

VERSION = "0.10.62"


def enlaza(origen, destino):
    destino.parent.mkdir(parents=True, exist_ok=True)
    if destino.exists():
        destino.unlink()
    try:
        os.link(origen, destino)
    except OSError:
        shutil.copy2(origen, destino)


def busca_gsap(raiz):
    for b in (raiz, Path.cwd()):
        f = b / "node_modules/gsap/dist/gsap.min.js"
        if f.exists():
            return f
    sys.exit(f"Falta gsap. En {raiz}: npm install gsap")


def transicion(k, tipo, corte, W, H, p, foco=(.5, .5)):
    """HTML y animacion de una transicion centrada en el corte. Ninguna traslapa tomas: tapan el corte."""
    i = f"tr{k}"
    if tipo == "fundido":
        a, d = (0, .5) if corte == 0 else (corte - .3, .75)
        h = f'<div id="{i}" class="clip capa" data-start="{a:.3f}" data-duration="{d:.3f}" data-track-index="3"><div class="lleno" id="{i}x" style="background:{p["tinta"]}"></div></div>'
        if corte == 0:
            return h, f'tl.fromTo("#{i}x",{{opacity:1}},{{opacity:0,duration:.46,ease:"power1.in"}},0);'
        return h, (f'tl.fromTo("#{i}x",{{opacity:0}},{{opacity:1,duration:.27,ease:"power2.in"}},{a:.3f});'
                   f'tl.to("#{i}x",{{opacity:0,duration:.40,ease:"power1.in"}},{corte + .03:.3f});')
    if tipo == "blanco":
        h = f'<div id="{i}" class="clip capa" data-start="{corte:.3f}" data-duration="0.4" data-track-index="3"><div class="lleno" id="{i}x" style="background:{p["luz"]}"></div></div>'
        return h, f'tl.fromTo("#{i}x",{{opacity:1}},{{opacity:0,duration:.36,ease:"power2.out",immediateRender:false}},{corte:.3f});'
    if tipo == "iris":
        a, d = (0, .7) if corte == 0 else (corte - .42, 1.0)
        fx, fy = round(W * foco[0]), round(H * foco[1])
        R = round((max(fx, W - fx) ** 2 + max(fy, H - fy) ** 2) ** .5) + 10
        h = (f'<div id="{i}" class="clip capa" data-start="{a:.3f}" data-duration="{d:.3f}" data-track-index="3"><svg width="{W}" height="{H}" viewBox="0 0 {W} {H}">'
             f'<defs><mask id="{i}m"><rect width="{W}" height="{H}" fill="#fff"/><circle id="{i}x" cx="{fx}" cy="{fy}" r="{0 if corte == 0 else R}" fill="#000"/></mask></defs>'
             f'<rect width="{W}" height="{H}" fill="{p["tinta"]}" mask="url(#{i}m)"/></svg></div>')
        if corte == 0:
            return h, f'tl.to("#{i}x",{{attr:{{r:{R}}},duration:.62,ease:"power2.in"}},0);'
        return h, (f'tl.to("#{i}x",{{attr:{{r:0}},duration:.38,ease:"power2.out"}},{a:.3f});'
                   f'tl.to("#{i}x",{{attr:{{r:{R}}},duration:.50,ease:"power2.in"}},{corte + .04:.3f});')
    if tipo == "barrido":
        a = max(0, corte - .30)
        h = (f'<div id="{i}" class="clip capa" data-start="{a:.3f}" data-duration="0.700" data-track-index="3">'
             f'<div class="banda" id="{i}y" style="background:{p["acento"]}"></div><div class="banda" id="{i}x" style="background:{p["tinta"]}"></div></div>')
        return h, (f'tl.fromTo("#{i}y",{{xPercent:-130,skewX:-14}},{{xPercent:130,duration:.62,ease:"power1.inOut"}},{a:.3f});'
                   f'tl.fromTo("#{i}x",{{xPercent:-130,skewX:-14}},{{xPercent:130,duration:.60,ease:"power1.inOut"}},{a + .04:.3f});')
    return "", ""


def tarjeta(k, c, plan, W, H):
    p, i, a, d = plan["paleta"], f"tj{k}", float(c["t"]), float(c["dur"])
    esc = min(W / 1920, H / 1080) if W >= H else W / 1080
    texto = c.get("texto") or (plan["titulo"] if c["tipo"] == "titulo" else "Continuará")
    sub = c.get("sub") or (f"Episodio {plan.get('episodio', 1)}" if c["tipo"] == "titulo" else "")
    # Las letras van agrupadas por palabra: un titulo largo baja de renglon sin partir palabras.
    letras = " ".join('<span class="w">' + "".join(f'<span class="l">{html.escape(x)}</span>' for x in w) + "</span>" for w in texto.split())
    larga, renglones = max(map(len, texto.split())), 1 if len(texto) <= 12 else 2 if W >= H else 3
    cuerpo = min(190 if c["tipo"] == "titulo" else 130, W / esc * .78 / (max(larga, len(texto) / renglones * 1.12) * .70))
    h = (f'<div id="{i}" class="clip capa tarjeta {c["tipo"]}" data-start="{a:.3f}" data-duration="{d:.3f}" data-track-index="4" data-layout-allow-overlap>'
         f'<div class="tj" id="{i}c"><div class="raya" id="{i}r" style="height:{12 * esc:.0f}px;background:{p["acento"]}"></div>'
         f'<div class="tt" id="{i}t" style="font-size:{cuerpo * esc:.0f}px;-webkit-text-stroke:{cuerpo * esc * .13:.0f}px {p["tinta"]}">{letras}</div>'
         + (f'<div class="ts" id="{i}s" style="font-size:{44 * esc:.0f}px;background:{p["tinta"]}">{html.escape(sub)}</div>' if sub else "") + "</div></div>")
    fin = a + d
    j = (f'tl.fromTo("#{i}r",{{scaleX:0}},{{scaleX:1,duration:.35,ease:"power4.out"}},{a:.3f});'
         f'tl.fromTo("#{i}t .l",{{yPercent:60,opacity:0,rotation:-8}},{{yPercent:0,opacity:1,rotation:0,duration:.34,ease:"back.out(2.2)",stagger:.028}},{a + .08:.3f});')
    if sub:
        j += f'tl.fromTo("#{i}s",{{opacity:0,x:-40}},{{opacity:1,x:0,duration:.3,ease:"power3.out"}},{a + .45:.3f});'
    if fin < plan["dur_total"] - .05:
        j += f'tl.to("#{i}c",{{opacity:0,x:{60 * esc:.0f},duration:.24,ease:"power2.in"}},{fin - .26:.3f});'
    return h, j


def construir(plan, raiz, con_subs):
    W, H, p = plan["ancho"], plan["alto"], {"tinta": "#1a1626", "luz": "#fff4de", "acento": "#ff5d73", **plan.get("paleta", {})}
    plan["paleta"] = p
    m, total = raiz / "montaje", plan["dur_total"]
    esc = min(W / 1920, H / 1080) if W >= H else W / 1080
    (m / "assets").mkdir(parents=True, exist_ok=True)
    enlaza(busca_gsap(raiz), m / "assets/gsap.min.js")
    cuerpo, js, faltan = [], [], []
    for k, t in enumerate(plan["tomas"]):
        f = raiz / "tomas" / f"{t['id']}.mp4"
        if f.exists():
            enlaza(f, m / "assets/tomas" / f.name)
            cuerpo.append(f'<video id="{t["id"]}" class="clip pleno" style="z-index:1" data-start="{t["inicio"]:.3f}" data-duration="{float(t["dur"]):.3f}" data-track-index="0" src="assets/tomas/{f.name}" muted playsinline></video>')
        else:
            faltan.append(f"toma {t['id']}")
            cuerpo.append(f'<div id="{t["id"]}" class="clip capa falta" style="z-index:1" data-start="{t["inicio"]:.3f}" data-duration="{float(t["dur"]):.3f}" data-track-index="0"><p>{t["id"]} · {html.escape(t.get("plano", ""))}</p><p>{html.escape(t.get("evento", ""))}</p></div>')
        for q, fx in enumerate(t.get("fx", []), 1):
            f = raiz / fx["archivo"] if fx.get("archivo") else raiz / "fx" / f"{t['id']}_{q}.webm"
            if not f.exists():
                faltan.append(f"efecto {f.name}")
                continue
            des = m / "assets/fx" / f.name
            enlaza(f, des)
            if not sonda(f)["dur"]:  # WebM de MediaRecorder (Mesh Avatar, por ejemplo): se reempaca para que tenga duracion
                des.unlink()
                corre(["ffmpeg", "-y", "-v", "error", "-i", f, "-c", "copy", des])
            d = min(float(fx.get("dur", 1e9)), float(t["dur"]) - float(fx.get("t", 0)), sonda(des)["dur"] or 1e9)
            mezcla = f";mix-blend-mode:{fx['mezcla']}" if fx.get("mezcla") else ""
            if fx.get("archivo"):  # capas propias (avatar, humo): enteras y apoyadas abajo, salvo que se pida otra cosa
                mezcla += f";object-fit:{fx.get('encaje', 'contain')};object-position:{fx.get('posicion', '50% 100%')}"
            cuerpo.append(f'<video id="{t["id"]}fx{q}" class="clip pleno" style="z-index:{1 + q}{mezcla}" data-start="{t["inicio"] + float(fx.get("t", 0)):.3f}" data-duration="{d:.3f}" data-track-index="{q}" src="assets/fx/{f.name}" muted playsinline></video>')
        h, j = transicion(k, t.get("entrada", "corte"), t["inicio"], W, H, p, t.get("foco", (.5, .5)))
        cuerpo.append(h)
        js.append(j)
    if plan.get("salida", "fundido") == "fundido":
        cuerpo.append(f'<div id="trfin" class="clip capa" style="z-index:40" data-start="{total - .7:.3f}" data-duration="0.7" data-track-index="3"><div class="lleno" id="trfinx" style="background:{p["tinta"]}"></div></div>')
        js.append(f'tl.fromTo("#trfinx",{{opacity:0}},{{opacity:1,duration:.6,ease:"power1.in"}},{total - .68:.3f});')
    for k, c in enumerate(plan.get("tarjetas", [])):
        h, j = tarjeta(k, c, plan, W, H)
        cuerpo.append(h)
        js.append(j)
    voces = [d for d in dialogos(plan, raiz) if (d.get("sub") or d["texto"]).strip()] if con_subs else []
    for k, d in enumerate(voces):
        a = max(0, d["abs"] - .04)
        z = min(d["abs"] + d["dur"] + .28, voces[k + 1]["abs"] - .05 if k + 1 < len(voces) and not voces[k + 1].get("encima") else 1e9, total)
        cuerpo.append(f'<div id="sub{k}" class="clip sub{" piensa" if d.get("piensa") else ""}" data-start="{a:.3f}" data-duration="{max(.3, z - a):.3f}" data-track-index="5" data-track-kind="captions"><span>{html.escape(d.get("sub") or d["texto"])}</span></div>')
    for k, n in enumerate(("voz", "musica", "sfx")):
        f = raiz / "audio/mezcla" / f"{n}.wav"
        if f.exists():
            enlaza(f, m / "assets/audio" / f.name)
            cuerpo.append(f'<audio id="{n}" class="clip" data-start="0" data-duration="{total:.3f}" data-track-index="{6 + k}" data-volume="1" src="assets/audio/{f.name}"></audio>')
        elif k == 0:
            faltan.append("audio/mezcla (corre audio.py)")
    css = f"""*{{margin:0;padding:0;box-sizing:border-box}}
html,body{{width:{W}px;height:{H}px;overflow:hidden;background:{p['tinta']}}}
#root{{position:relative;width:{W}px;height:{H}px;overflow:hidden;font-family:Montserrat,sans-serif}}
.pleno{{position:absolute;left:0;top:0;width:{W}px;height:{H}px;object-fit:cover}}
.capa{{position:absolute;inset:0;overflow:hidden;z-index:20}}
.lleno{{position:absolute;inset:0}}
.banda{{position:absolute;top:-5%;left:-22%;width:144%;height:110%}}
.falta{{background:{p['tinta']};color:{p['luz']};display:flex;flex-direction:column;align-items:center;justify-content:center;gap:{16 * esc:.0f}px;font-size:{44 * esc:.0f}px;font-weight:700;text-align:center;padding:10%}}
.tarjeta{{z-index:30;display:flex;align-items:{'flex-start' if W < H else 'center'};padding:{'22%' if W < H else '0'} 8% 0}}
.tarjeta.fin{{justify-content:flex-end;align-items:{'flex-start' if W < H else 'flex-end'};padding-bottom:{0 if W < H else 9}%}}
.tj{{display:flex;flex-direction:column;align-items:flex-start;gap:{10 * esc:.0f}px}}
.tarjeta.fin .tj{{align-items:flex-end}}
.raya{{width:42%;transform-origin:0 50%}}
.tt{{font-family:'Archivo Black',sans-serif;line-height:1;color:{p['luz']};paint-order:stroke fill;letter-spacing:-.01em;max-width:100%;padding:.08em .12em}}
.tarjeta.fin .tt{{text-align:right}}
.tt .w,.tt .l{{display:inline-block}}
.ts{{font-weight:700;color:{p['luz']};padding:.22em .7em .26em;margin-left:.3em}}
.sub{{position:absolute;left:10%;right:10%;bottom:{'17%' if W < H else '7%'};z-index:35;text-align:center}}
.sub span{{display:inline-block;font-weight:700;font-size:{(52 if W >= H else 60) * esc:.0f}px;line-height:1.18;color:#fff;-webkit-text-stroke:{9 * esc:.0f}px {p['tinta']};paint-order:stroke fill;text-wrap:balance}}
.piensa span{{font-style:italic;color:#d9e8ff}}"""
    salto = "\n      "
    doc = f"""<!doctype html>
<html lang="es">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width={W}, height={H}" />
    <title>{html.escape(plan['titulo'])}</title>
    <script src="assets/gsap.min.js"></script>
    <style>
{css}
    </style>
  </head>
  <body>
    <div id="root" data-composition-id="main" data-start="0" data-duration="{total:.3f}" data-width="{W}" data-height="{H}" data-fps="{plan['fps']}">
      {salto.join(x for x in cuerpo if x)}
    </div>
    <script>
      const tl = gsap.timeline({{ paused: true }});
      {salto.join(x for x in js if x)}
      window.__timelines = window.__timelines || {{}};
      window.__timelines["main"] = tl;
    </script>
  </body>
</html>
"""
    (m / "index.html").write_text(doc, encoding="utf-8")
    (m / "hyperframes.json").write_text(json.dumps({"paths": {"assets": "assets", "blocks": "compositions", "components": "compositions/components"}}), encoding="utf-8")
    (m / "package.json").write_text(json.dumps({"name": "montaje", "private": True, "type": "module"}), encoding="utf-8")
    return m, faltan


def nombre(titulo):
    s = unicodedata.normalize("NFC", titulo)
    return re.sub(r"\s+", " ", re.sub(r"[^\w .\-]", " ", s)).strip() or "episodio"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("plan")
    ap.add_argument("--render", action="store_true")
    ap.add_argument("--limpio", action="store_true")
    ap.add_argument("--calidad", default="looks", choices=["draft", "looks", "delivery"])
    a = ap.parse_args()
    exige_ffmpeg()
    plan, raiz = cargar(a.plan)
    m, faltan = construir(plan, raiz, not a.limpio)
    print(f"{m / 'index.html'}  {plan['dur_total']:g} s, {len(plan['tomas'])} tomas")
    for f in faltan:
        print("  falta  " + f)
    npx = shutil.which("npx") or "npx"
    if not a.render:
        print(f"  revisar:  cd {m} && npx --yes hyperframes@{VERSION} check --json\n  mirar:    npx --yes hyperframes@{VERSION} preview --background")
        return 1 if faltan else 0
    if any(f.startswith("toma") for f in faltan):
        print("  Hay tomas sin hacer: el render lleva un letrero en su lugar (sirve de animatic).")
    (raiz / "entrega").mkdir(exist_ok=True)
    fin = raiz / "entrega" / f"{nombre(plan['titulo'])}{' sin subtitulos' if a.limpio else ''}{' animatic' if any(f.startswith('toma') for f in faltan) else ''}.mp4"
    r = subprocess.run([npx, "--yes", f"hyperframes@{VERSION}", "render", "--quality", a.calidad, "--fps", str(plan["fps"]), "-o", str(fin), "--quiet"], cwd=m)
    if r.returncode or not fin.exists():
        sys.exit("El render fallo. Corre `npx hyperframes check --json` en montaje/ y lee los errores.")
    print(f"{fin}  {fin.stat().st_size / 1e6:.1f} MB")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
