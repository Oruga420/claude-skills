"""Helpers to map manga panels as polygons.

grid  : python3 panel_grid.py grid page1.jpg [page2.jpg ...]
        Writes grid_<page>.jpg with a labeled pixel grid, to read panel corners.
check : python3 panel_grid.py check config.json
        Writes check_panels.jpg with every polygon from config["pages"] drawn
        over its page, to confirm the cut before spending credits.
"""
import json
import os
import sys

from PIL import Image, ImageDraw, ImageFont

FONT_CANDIDATES = [
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    "/usr/share/fonts/truetype/higgsfield/Montserrat-ExtraBold.ttf",
    "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
]


def font(size):
    for path in FONT_CANDIDATES:
        try:
            return ImageFont.truetype(path, size)
        except Exception:
            continue
    return ImageFont.load_default()


def grid(paths):
    for path in paths:
        im = Image.open(path).convert("RGB")
        w, h = im.size
        step = max(32, int(round(min(w, h) / 16 / 32.0)) * 32)
        d = ImageDraw.Draw(im)
        f = font(max(14, step // 3))
        for k, v in enumerate(range(0, max(w, h), step)):
            major = k % 2 == 0
            col = (255, 0, 0) if major else (0, 160, 255)
            if v < w:
                d.line([(v, 0), (v, h - 1)], fill=col, width=1)
            if v < h:
                d.line([(0, v), (w - 1, v)], fill=col, width=1)
            if major:
                if v < w:
                    d.text((v + 2, 2), str(v), fill=(255, 0, 0), font=f)
                if v < h:
                    d.text((2, v + 2), str(v), fill=(255, 0, 0), font=f)
        out = "grid_" + os.path.splitext(os.path.basename(path))[0] + ".jpg"
        im.save(out, quality=85)
        print(out, im.size, "step", step)


def check(cfg_path):
    cfg = json.load(open(cfg_path))
    cols = [(255, 0, 0), (0, 170, 255), (0, 200, 0), (255, 140, 0), (200, 0, 255), (0, 200, 200)]
    tiles = []
    for pg in cfg["pages"]:
        im = Image.open(pg["path"]).convert("RGB")
        d = ImageDraw.Draw(im)
        f = font(max(18, im.width // 40))
        for i, (name, poly) in enumerate(pg["panels"]):
            pts = [tuple(p) for p in poly]
            c = cols[i % len(cols)]
            d.line(pts + [pts[0]], fill=c, width=4)
            d.text((pts[0][0] + 8, pts[0][1] + 6), name, fill=c, font=f)
        im.thumbnail((700, 700))
        tiles.append(im)
    sheet = Image.new("RGB", (sum(t.width for t in tiles) + 10 * (len(tiles) - 1), max(t.height for t in tiles)), "white")
    x = 0
    for t in tiles:
        sheet.paste(t, (x, 0))
        x += t.width + 10
    sheet.save("check_panels.jpg", quality=85)
    print("check_panels.jpg", sheet.size)


if __name__ == "__main__":
    if len(sys.argv) < 3 or sys.argv[1] not in ("grid", "check"):
        sys.exit(__doc__)
    grid(sys.argv[2:]) if sys.argv[1] == "grid" else check(sys.argv[2])
