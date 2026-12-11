"""Cut manga panels out of their pages with polygon masks.

Usage: python3 crop_panels.py config.json OUT_DIR

Reads config["pages"] = [{"id": "p1", "path": "p1.jpg", "panels": [["p1a", [[x, y], ...]], ...]}].
Writes OUT_DIR/<panel>.jpg: paper white outside the polygon (so a slanted
neighbour never leaks in), a 14 px margin, upscaled so the long side is at
least 1280 px, which gives the edit and video models enough detail.
"""
import json
import os
import sys

from PIL import Image, ImageDraw

PAPER = (250, 250, 247)
PAD = 14
MIN_LONG = 1280

cfg = json.load(open(sys.argv[1]))
out_dir = sys.argv[2]
os.makedirs(out_dir, exist_ok=True)

for pg in cfg["pages"]:
    page = Image.open(pg["path"]).convert("RGB")
    for name, poly in pg["panels"]:
        xs = [p[0] for p in poly]
        ys = [p[1] for p in poly]
        x0, y0, x1, y1 = min(xs), min(ys), max(xs), max(ys)
        crop = page.crop((x0, y0, x1, y1))
        mask = Image.new("L", crop.size, 0)
        ImageDraw.Draw(mask).polygon([(x - x0, y - y0) for x, y in poly], fill=255)
        cut = Image.composite(crop, Image.new("RGB", crop.size, PAPER), mask)
        canvas = Image.new("RGB", (cut.width + 2 * PAD, cut.height + 2 * PAD), PAPER)
        canvas.paste(cut, (PAD, PAD))
        long_side = max(canvas.size)
        if long_side < MIN_LONG:
            s = MIN_LONG / long_side
            canvas = canvas.resize((round(canvas.width * s), round(canvas.height * s)), Image.LANCZOS)
        path = os.path.join(out_dir, f"{name}.jpg")
        canvas.save(path, quality=95)
        print(name, canvas.size, path)
