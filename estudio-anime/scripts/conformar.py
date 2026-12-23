#!/usr/bin/env python3
"""Pasa las tomas crudas de cualquier motor al mismo idioma: tamano, fps, duracion, cadencia y fotografia.

  python3 conformar.py episodio.json              todas las que tengan archivo crudo
  python3 conformar.py episodio.json t02 t05      solo esas

Por toma se puede poner en episodio.json:
  cadencia  1 = todos los cuadros, 2 = "a doses" (12 dibujos por segundo), 3 = "a treses" (8 por segundo)
  desde     segundo del crudo donde empieza a leer
  ajuste    recortar (por defecto) | estirar (cambia la velocidad para llenar la toma)
  foto      sobrescribe la fotografia general solo en esa toma, o false para dejarla sin tocar
"""
import argparse

from comun import cargar, corre, exige_ffmpeg, sonda

# Ajuste de color por zona: sombras, medios y luces en rojo, verde y azul.
TINTES = {
    "calido": "rs=.02:bs=.03:rm=.03:bm=-.02:rh=.04:gh=.015:bh=-.05",
    "frio": "rs=-.03:bs=.07:rm=-.02:bm=.03:gh=.01:bh=.03",
    "atardecer": "rs=.04:gs=-.02:bs=.05:rm=.05:bm=-.01:rh=.07:gh=.01:bh=-.07",
    "noche": "rs=-.05:gs=-.01:bs=.09:rm=-.04:bm=.05:bh=.02",
}


def filtro(plan, toma, dur_cruda):
    W, H, fps, dur = plan["ancho"], plan["alto"], plan["fps"], float(toma["dur"])
    cad = int(toma.get("cadencia", 2))
    f = []
    if toma.get("ajuste") == "estirar" and dur_cruda > 0:
        f.append(f"setpts=PTS*{dur / dur_cruda:.6f}")
    f += [f"scale={W}:{H}:force_original_aspect_ratio=increase:flags=lanczos", f"crop={W}:{H}", "setsar=1"]
    if cad > 1:
        f.append(f"fps={fps}/{cad}:round=near")
    f += [f"fps={fps}", f"tpad=stop_mode=clone:stop_duration={dur}", f"trim=duration={dur}", "setpts=PTS-STARTPTS"]
    foto = toma.get("foto", plan.get("foto", {}))
    if not foto:
        return ",".join(f) + ",format=yuv420p[v]"
    # Fotografia (satsuei): el mismo brillo difuso, tinte, vineta y grano sobre todas las tomas es lo que
    # hace que un plano pintado por codigo y uno de un modelo de video parezcan de la misma serie.
    cadena = ",".join(f) + ",format=gbrp"
    b = float(foto.get("brillo", 0))
    if b > 0:
        cadena += (f",split[a][b];[b]scale={W // 4}:-2,gblur=sigma={W / 4 / 48:.2f},scale={W}:{H}:flags=bilinear,format=gbrp[c];"
                   f"[a][c]blend=all_mode=screen:all_opacity={b:g},eq=gamma={1 - b * .45:.3f}")
    if foto.get("tinte") in TINTES:
        cadena += ",colorbalance=" + TINTES[foto["tinte"]]
    if foto.get("vineta"):
        cadena += f",vignette=angle={float(foto['vineta']) * 2:.3f}"
    if foto.get("grano"):
        cadena += f",noise=alls={int(foto['grano'])}:allf=t"
    return cadena + ",format=yuv420p[v]"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("plan")
    ap.add_argument("ids", nargs="*")
    a = ap.parse_args()
    exige_ffmpeg()
    plan, raiz = cargar(a.plan)
    (raiz / "tomas").mkdir(exist_ok=True)
    faltan = []
    for t in plan["tomas"]:
        if a.ids and t["id"] not in a.ids:
            continue
        cruda = raiz / t.get("cruda", f"crudas/{t['id']}.mp4")
        if not cruda.exists():
            faltan.append(t["id"])
            continue
        s = sonda(cruda)
        desde, dur = float(t.get("desde", 0)), float(t["dur"])
        util = s["dur"] - desde
        fin = raiz / "tomas" / f"{t['id']}.mp4"
        corre(["ffmpeg", "-y", "-v", "error", "-ss", desde, "-i", cruda, "-filter_complex", "[0:v]" + filtro(plan, t, util),
               "-map", "[v]", "-an", "-c:v", "libx264", "-preset", "medium", "-crf", "14", "-g", plan["fps"],
               "-r", plan["fps"], "-t", dur, "-movflags", "+faststart", fin])
        nota = ""
        if t.get("ajuste") != "estirar" and dur - util > 0.35:
            nota = f"  OJO: faltan {dur - util:.2f} s de movimiento, el ultimo cuadro queda congelado"
        elif s["fps"] and abs(s["fps"] - 16) < .5 and int(t.get("cadencia", 2)) == 1:
            nota = "  OJO: 16 fps a 24 sin cadencia deja un paso irregular; usa cadencia 2 o pasa por Video2X"
        print(f"{t['id']}: {s['ancho']}x{s['alto']} a {s['fps']:g} fps, {s['dur']:.2f} s  ->  {fin.relative_to(raiz)} ({dur:g} s, cadencia {t.get('cadencia', 2)}){nota}")
    if faltan:
        print("Sin archivo crudo todavia: " + ", ".join(faltan))
    return 1 if faltan else 0


if __name__ == "__main__":
    raise SystemExit(main())
