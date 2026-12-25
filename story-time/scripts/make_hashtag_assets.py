#!/usr/bin/env python3
"""Genera los assets de hashtags de la serie y el sello "con Sesh".

Uso: python3 scripts/make_hashtag_assets.py   (desde la carpeta story-time)

- #StoryTime NO se regenera: su rotulación original vive en
  assets/references/hashtag-storytime-crop.png y se conserva intacta.
- Los demás hashtags son derivados nuevos con Caprasimo (OFL), la tipografía
  libre más cercana a la rotulación original. No son el raster histórico.
- Los lockups usan el logo original del Oruga recortado por encima de su
  rotulación (y < 580). El logo no se redibuja.
"""
import hashlib, json
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.varLib.instancer import instantiateVariableFont

ROOT = Path(__file__).resolve().parents[1]
A = ROOT / "assets"
OUT = A / "hashtags"
FONTS = A / "fonts"
SPEC = json.loads((OUT / "spec.json").read_text(encoding="utf-8"))
COL = {k: tuple(int(v[i:i + 2], 16) for i in (1, 3, 5)) for k, v in SPEC["colors"].items()}

def pil_font(name, size, weight=None):
    f = ImageFont.truetype(str(FONTS / SPEC["fonts"][name]["file"]), size)
    if weight:
        f.set_variation_by_axes([weight])
    return f

_tt = {}
def tt_font(name, weight=None):
    key = (name, weight)
    if key not in _tt:
        f = TTFont(str(FONTS / SPEC["fonts"][name]["file"]))
        if weight and "fvar" in f:
            f = instantiateVariableFont(f, {"wght": weight}, inplace=False)
        _tt[key] = f
    return _tt[key]

def svg_runs(runs, size, pad=0.12):
    """runs: [(text, font_name, weight, color_hex)] -> SVG string with outlined glyphs."""
    paths, x = [], 0.0
    asc, desc = 0.0, 0.0
    for text, fname, weight, col in runs:
        f = tt_font(fname, weight)
        upm = f["head"].unitsPerEm; s = size / upm
        cmap = f.getBestCmap(); gs = f.getGlyphSet(); hmtx = f["hmtx"]
        hh = f["hhea"]; asc = max(asc, hh.ascent * s); desc = max(desc, -hh.descent * s)
        d = []
        for ch in text:
            g = cmap.get(ord(ch))
            if g is None:
                continue
            pen = SVGPathPen(gs)
            gs[g].draw(TransformPen(pen, (s, 0, 0, -s, x, 0)))
            if pen.getCommands():
                d.append(pen.getCommands())
            x += hmtx[g][0] * s
        paths.append((" ".join(d), col))
        x += size * 0.18
    x -= size * 0.18
    p = size * pad; w = x + 2 * p; h = asc + desc + 2 * p
    body = "".join(f'<path fill="{c}" d="{d}"/>' for d, c in paths if d)
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{-p:.1f} {-(asc + p):.1f} {w:.1f} {h:.1f}" '
            f'width="{w:.0f}" height="{h:.0f}">{body}</svg>\n')

def png_runs(runs, size, pad=0.12, bg=None):
    fonts = [pil_font(fn, size, wt) for _, fn, wt, _ in runs]
    gap = int(size * 0.18)
    widths = [f.getlength(t) for (t, *_), f in zip(runs, fonts)]
    asc = max(f.getmetrics()[0] for f in fonts); desc = max(f.getmetrics()[1] for f in fonts)
    p = int(size * pad); W = int(sum(widths) + gap * (len(runs) - 1) + 2 * p); H = asc + desc + 2 * p
    im = Image.new("RGBA", (W, H), (bg + (255,)) if bg else (0, 0, 0, 0)); d = ImageDraw.Draw(im); x = p
    for (t, _, _, col), f, w in zip(runs, fonts, widths):
        d.text((x, p + asc), t, font=f, fill=col, anchor="ls"); x += w + gap
    box = im.getbbox() if not bg else None
    if box:
        im = im.crop((max(0, box[0] - p), max(0, box[1] - p), min(W, box[2] + p), min(H, box[3] + p)))
    return im

def hexc(name):
    return SPEC["colors"][name]

def sub_runs(sub):
    return [(sub, "montserrat", 900, hexc("orange"))]

def write_all():
    made = []
    def save_png(im, name):
        path = OUT / name; im.save(path, optimize=True); made.append(path)
    def save_svg(svg, name):
        path = OUT / name; path.write_text(svg, encoding="utf-8"); made.append(path)

    logo = Image.open(A / "references/oruga-logo-crop.png").convert("RGB")
    logo = logo.crop((0, 0, logo.width, SPEC["logo_crop_bottom"]))
    bg = tuple(logo.getpixel((5, 5)))

    for h in SPEC["hashtags"]:
        slug = h["slug"]
        if h.get("original_raster"):
            continue
        tag = [(h["text"], "caprasimo", None, hexc("ink"))]
        save_svg(svg_runs(tag, 200), f"{slug}.svg")
        save_png(png_runs([(t, f, w, COL["ink"]) for t, f, w, _ in tag], 240), f"{slug}.png")
        save_png(png_runs([(t, f, w, COL["cream"]) for t, f, w, _ in tag], 240), f"{slug}-blanco.png")
        # Lockup: logo original recortado + hashtag + subtítulo, sobre el beige del propio logo
        W = 1080; tag_im = png_runs([(t, f, w, COL["ink"]) for t, f, w, _ in tag], 150, pad=0.05)
        if tag_im.width > W - 80:
            tag_im = tag_im.resize((W - 80, int(tag_im.height * (W - 80) / tag_im.width)), Image.LANCZOS)
        sub_im = png_runs([(h["sub"], "montserrat", 900, COL["orange"])], 46, pad=0.05)
        lg = logo.resize((int(logo.width * 1.25), int(logo.height * 1.25)), Image.LANCZOS)
        Hh = 60 + lg.height + 10 + tag_im.height + 24 + sub_im.height + 80
        can = Image.new("RGB", (W, Hh), bg); can.paste(lg, ((W - lg.width) // 2, 60))
        y = 60 + lg.height + 10; can.paste(tag_im, ((W - tag_im.width) // 2, y), tag_im)
        y += tag_im.height + 24; can.paste(sub_im, ((W - sub_im.width) // 2, y), sub_im)
        save_png(can, f"{slug}-lockup.png")

    cs = SPEC["con_sesh"]
    inline = [("con", "montserrat", 800, hexc("orange")), ("Sesh", "caprasimo", None, hexc("ink"))]
    save_svg(svg_runs(inline, 200), "con-sesh.svg")
    save_png(png_runs([(t, f, w, COL["orange"] if i == 0 else COL["ink"]) for i, (t, f, w, _) in enumerate(inline)], 240), "con-sesh.png")
    save_png(png_runs([(t, f, w, COL["orange"] if i == 0 else COL["cream"]) for i, (t, f, w, _) in enumerate(inline)], 240), "con-sesh-blanco.png")
    save_svg(svg_runs(sub_runs(cs["caps"]), 120), "con-sesh-caps.svg")
    save_png(png_runs([(cs["caps"], "montserrat", 900, COL["orange"])], 120), "con-sesh-caps.png")
    # Badge en píldora
    inner = png_runs([(t, f, w, COL["orange"] if i == 1 else COL["cream"]) for i, (t, f, w, _) in enumerate(inline)], 120, pad=0.02)
    bw, bh = inner.width + 140, inner.height + 70
    badge = Image.new("RGBA", (bw, bh), (0, 0, 0, 0)); ImageDraw.Draw(badge).rounded_rectangle([0, 0, bw - 1, bh - 1], bh // 2, fill=COL["ink"] + (255,))
    badge.paste(inner, ((bw - inner.width) // 2, (bh - inner.height) // 2), inner); save_png(badge, "con-sesh-badge.png")
    return made

def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()

def update_manifest(made):
    mpath = A / "manifest.json"; m = json.loads(mpath.read_text(encoding="utf-8"))
    keep = [f for f in m["files"] if not f["path"].startswith(("hashtags/", "fonts/"))]
    extra = []
    for p in sorted(made + [OUT / "spec.json", OUT / "index.html"] + sorted(FONTS.iterdir())):
        rel = p.relative_to(A).as_posix()
        role = "font" if rel.startswith("fonts/") else ("brand" if "con-sesh" in rel else "hashtag")
        if rel.endswith(("spec.json", "index.html")):
            role = "reference"
        obs = {"font": "Tipografía libre (SIL OFL); licencia incluida en fonts/",
               "brand": "Sello 'con Sesh' derivado: Montserrat + Caprasimo; no es un logo histórico",
               "hashtag": "Hashtag derivado con Caprasimo; NO es el raster original de #StoryTime",
               "reference": "Especificación o índice de revisión de hashtags"}[role]
        if rel.endswith("-lockup.png"):
            obs = "Lockup: logo original del Oruga recortado (y<580, sin redibujar) + hashtag derivado + subtítulo"
        extra.append({"path": rel, "sha256": sha(p), "bytes": p.stat().st_size, "source": "scripts/make_hashtag_assets.py",
                      "source_seconds": None, "observations": obs, "role": role})
    for f in keep:
        if f["path"] == "index.html":
            f["sha256"] = sha(A / "index.html"); f["bytes"] = (A / "index.html").stat().st_size
    m["files"] = keep + extra
    mpath.write_text(json.dumps(m, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

if __name__ == "__main__":
    made = write_all()
    update_manifest(made)
    print("\n".join(p.relative_to(A).as_posix() for p in made))
