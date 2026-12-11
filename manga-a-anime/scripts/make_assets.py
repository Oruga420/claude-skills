"""Build the still layers of the 9:16 split-screen edit (anime on top, manga page below).

Usage: python3 make_assets.py config.json

Writes into config["assets_dir"] (default "assets"):
  frame.png       background, title header, rounded hole where the anime plays, top chip
  lower_NN.png    one image per shot: the page with the active panel lit in gold,
                  the other panels of the same clip half lit, the rest dimmed,
                  the page chip and a progress bar with one segment per panel
  lower_end.png   state for the end card (a caption box lit, or the last page lit)
  lower.txt       concat list (image + duration) for build.py
  sub_NN.png      subtitles, balanced on up to two lines, inside the anime card
  subs.json       subtitle windows
  end.png         end card overlay (big title, small line, original caption, translation)
"""
import json
import os
import sys

from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H = 1080, 1920
ACC = (255, 197, 61)
ANIME = (24, 196, 1032, 580)          # x, y, w, h of the anime card
LOWER_Y = 812                         # top of the lower region
BOX = (24, 0, 1032, 1032)             # page box inside the lower region
LOWER_H = H - LOWER_Y

cfg = json.load(open(sys.argv[1]))
OUT = cfg.get("assets_dir", "assets")
os.makedirs(OUT, exist_ok=True)


def F(key, size):
    spec = cfg["fonts"][key]
    f = ImageFont.truetype(spec["path"], size, index=spec.get("index", 0))
    if spec.get("var"):
        try:
            f.set_variation_by_name(spec["var"])
        except Exception:
            pass
    return f


def bg_slice(y0, h):
    top, bot = (17, 19, 26), (6, 7, 10)
    im = Image.new("RGB", (W, h))
    d = ImageDraw.Draw(im)
    for i, y in enumerate(range(y0, y0 + h)):
        t = y / (H - 1)
        d.line([(0, i), (W, i)], fill=tuple(int(top[k] + (bot[k] - top[k]) * t) for k in range(3)))
    return im


def text_w(draw, s, font, spacing=0):
    if spacing == 0:
        return draw.textlength(s, font=font)
    return sum(draw.textlength(ch, font=font) for ch in s) + spacing * (len(s) - 1)


def draw_tracked(draw, xy, s, font, fill, spacing):
    x, y = xy
    for ch in s:
        draw.text((x, y), ch, font=font, fill=fill)
        x += draw.textlength(ch, font=font) + spacing


def chip(text, font, fg=(10, 10, 12), bg=(255, 255, 255), padx=14, pady=8):
    tmp = ImageDraw.Draw(Image.new("RGB", (1, 1)))
    l, t, r, b = tmp.textbbox((0, 0), text, font=font)
    w, h = int(r - l + 2 * padx), int(b - t + 2 * pady)
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, w - 1, h - 1], radius=8, fill=bg)
    d.text((padx - l, pady - t), text, font=font, fill=fg)
    return im


def rounded_mask(w, h, r):
    m = Image.new("L", (w, h), 0)
    ImageDraw.Draw(m).rounded_rectangle([0, 0, w - 1, h - 1], radius=r, fill=255)
    return m


def shadow_layer(size, box, radius, blur=18, alpha=170):
    sh = Image.new("RGBA", size, (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle(box, radius=radius, fill=(0, 0, 0, alpha))
    return sh.filter(ImageFilter.GaussianBlur(blur))


def wrap(draw, s, font, maxw):
    """One line if it fits, else the two-line split with the most even widths."""
    if draw.textlength(s, font=font) <= maxw:
        return [s]
    words = s.split(" ")
    best = None
    for i in range(1, len(words)):
        a, b = " ".join(words[:i]), " ".join(words[i:])
        wa, wb = draw.textlength(a, font=font), draw.textlength(b, font=font)
        if wa <= maxw and wb <= maxw and (best is None or max(wa, wb) < best[0]):
            best = (max(wa, wb), [a, b])
    if best:
        return best[1]
    out, cur = [], ""
    for w_ in words:
        test = (cur + " " + w_).strip()
        if draw.textlength(test, font=font) <= maxw or not cur:
            cur = test
        else:
            out.append(cur)
            cur = w_
    out.append(cur)
    return out


# ---------- frame.png ----------
ax, ay, aw, ah = ANIME
frame = bg_slice(0, H).convert("RGBA")
frame.alpha_composite(shadow_layer((W, H), [ax, ay + 10, ax + aw, ay + ah + 10], 22))
d = ImageDraw.Draw(frame)
if cfg.get("title_jp"):
    ft = F("serif_jp", 54)
    d.text(((W - d.textlength(cfg["title_jp"], font=ft)) / 2, 34), cfg["title_jp"], font=ft, fill=(245, 245, 240))
if cfg.get("title_es"):
    fs = F("latin", 21)
    draw_tracked(d, ((W - text_w(d, cfg["title_es"], fs, 3)) / 2, 128), cfg["title_es"], fs, ACC, 3)
d.line([(W / 2 - 200, 166), (W / 2 + 200, 166)], fill=(60, 64, 74), width=2)
hole = Image.new("L", (W, H), 255)
hole.paste(Image.new("L", (aw, ah), 0), (ax, ay), rounded_mask(aw, ah, 22))
frame.putalpha(Image.composite(frame.getchannel("A"), Image.new("L", (W, H), 0), hole))
d = ImageDraw.Draw(frame)
d.rounded_rectangle([ax - 1, ay - 1, ax + aw, ay + ah], radius=23, outline=(52, 57, 68), width=2)
if cfg.get("chip_top"):
    c = chip(cfg["chip_top"], F("latin", 20))
    frame.alpha_composite(c, (ax + aw - c.width - 16, ay + 16))
frame.save(os.path.join(OUT, "frame.png"))

# ---------- pages, polygons, panel order ----------
bx, by, bw, bh = BOX
pages, polys, order, page_no = {}, {}, [], {}
for n, pg in enumerate(cfg["pages"], start=1):
    im = Image.open(pg["path"]).convert("RGB")
    s = min(bw / im.width, bh / im.height)
    pw, ph = round(im.width * s), round(im.height * s)
    px, py = bx + (bw - pw) // 2, by + (bh - ph) // 2
    pages[pg["id"]] = (im.resize((pw, ph), Image.LANCZOS), px, py, s)
    page_no[pg["id"]] = n
    for name, poly in pg["panels"]:
        polys[name] = (pg["id"], [(x * s, y * s) for x, y in poly])
        order.append(name)
N = len(order)
lower_bg = bg_slice(LOWER_Y, LOWER_H)
fchip, flab = F("latin", 20), F("latin", 19)


def outline(layer, pts, color, width):
    ImageDraw.Draw(layer).line(pts + [pts[0], pts[1]], fill=color, width=width, joint="curve")


def lower_state(page_id, active=None, partners=(), box=None, all_done=False):
    img, px, py, s = pages[page_id]
    pg = img.copy()
    if active is not None or box is not None:
        dim = Image.new("L", pg.size, int(255 * 0.70))
        dd = ImageDraw.Draw(dim)
        for p in partners:
            dd.polygon(polys[p][1], fill=int(255 * 0.40))
        if active is not None:
            dd.polygon(polys[active][1], fill=0)
        if box is not None:
            dd.rectangle([v * s for v in box], fill=0)
        pg = Image.composite(Image.new("RGB", pg.size, (0, 0, 0)), pg, dim)
        glow = Image.new("RGBA", pg.size, (0, 0, 0, 0))
        crisp = Image.new("RGBA", pg.size, (0, 0, 0, 0))
        for p in partners:
            outline(crisp, polys[p][1], ACC + (130,), 2)
        targets = []
        if active is not None:
            targets.append(polys[active][1])
        if box is not None:
            x0, y0, x1, y1 = [v * s for v in box]
            targets.append([(x0, y0), (x1, y0), (x1, y1), (x0, y1)])
        for pts in targets:
            outline(glow, pts, ACC + (255,), 14)
            outline(crisp, pts, ACC + (255,), 6)
        pgr = pg.convert("RGBA")
        pgr.alpha_composite(glow.filter(ImageFilter.GaussianBlur(10)))
        pgr.alpha_composite(crisp)
        pg = pgr.convert("RGB")
    im = lower_bg.copy().convert("RGBA")
    im.alpha_composite(shadow_layer(im.size, [px, py + 10, px + pg.width, py + pg.height + 10], 18))
    im.paste(pg, (px, py), rounded_mask(pg.width, pg.height, 18))
    dd = ImageDraw.Draw(im)
    dd.rounded_rectangle([px - 1, py - 1, px + pg.width, py + pg.height], radius=19, outline=(52, 57, 68), width=2)
    if cfg.get("chip_page"):
        c = chip(cfg["chip_page"].format(n=page_no[page_id], total=len(pages)), fchip)
        im.alpha_composite(c, (px + 16, py + 16))
    y = by + bh + 26
    idx = order.index(active) if active in order else N - 1
    if all_done:
        label = cfg.get("progress_done", "PANELES {n}/{n}").format(n=N)
    else:
        label = cfg.get("progress_label", "PANEL {i:02d}/{n}").format(i=idx + 1, n=N)
    dd.text((bx, y - 6), label, font=flab, fill=ACC)
    x0, gap = bx + 214, 8 if N <= 16 else 4
    segw = (bx + bw - x0 - gap * (N - 1)) / N
    for i, name in enumerate(order):
        if all_done or name == active:
            col = ACC
        elif name in partners:
            col = (150, 120, 50)
        elif i < idx:
            col = (112, 118, 130)
        else:
            col = (44, 48, 57)
        xs = x0 + i * (segw + gap)
        dd.rounded_rectangle([xs, y, xs + segw, y + 7], radius=3, fill=col)
    return im.convert("RGB")


# ---------- one lower state per shot ----------
lines, k = [], 0
for clip in cfg["clips"]:
    panels, cuts, dur = clip["panels"], clip.get("cuts", []), clip["dur"]
    if len(cuts) != len(panels) - 1:
        sys.exit(f"clip {clip.get('file')}: needs {len(panels) - 1} cut(s), got {len(cuts)}")
    bounds = [0.0] + list(cuts) + [dur]
    page_id = polys[panels[0]][0]
    for i, active in enumerate(panels):
        fn = f"lower_{k:02d}.png"
        partners = [p for p in panels if p != active]
        lower_state(page_id, active, partners).save(os.path.join(OUT, fn))
        lines.append(f"file '{fn}'\nduration {bounds[i + 1] - bounds[i]:.6f}")
        k += 1
end = cfg.get("end", {})
end_page = end.get("page") or cfg["pages"][-1]["id"]
lower_state(end_page, None, (), box=end.get("box"), all_done=True).save(os.path.join(OUT, "lower_end.png"))
lines.append(f"file 'lower_end.png'\nduration {end.get('dur', 2.5):.6f}")
lines.append("file 'lower_end.png'")
open(os.path.join(OUT, "lower.txt"), "w").write("\n".join(lines) + "\n")

# ---------- subtitles ----------
fsub = F("sans_jp", 42)
meta = []
for i, s in enumerate(cfg.get("subs", [])):
    im = Image.new("RGBA", (aw, ah), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    ls = wrap(d, s["text"], fsub, 940)
    lh = 54
    y0 = ah - 34 - lh * len(ls)
    fill = (214, 236, 255) if s.get("style") == "inner" else (255, 255, 255)
    sh = Image.new("RGBA", (aw, ah), (0, 0, 0, 0))
    sd = ImageDraw.Draw(sh)
    for j, ln in enumerate(ls):
        x = (aw - d.textlength(ln, font=fsub)) / 2
        sd.text((x, y0 + j * lh + 4), ln, font=fsub, fill=(0, 0, 0, 200), stroke_width=7, stroke_fill=(0, 0, 0, 200))
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(5)))
    d = ImageDraw.Draw(im)
    for j, ln in enumerate(ls):
        x = (aw - d.textlength(ln, font=fsub)) / 2
        d.text((x, y0 + j * lh), ln, font=fsub, fill=fill, stroke_width=6, stroke_fill=(0, 0, 0))
    fn = f"sub_{i:02d}.png"
    im.save(os.path.join(OUT, fn))
    meta.append({"file": fn, "start": s["start"], "end": s["end"]})
json.dump(meta, open(os.path.join(OUT, "subs.json"), "w"), indent=1)

# ---------- end card ----------
card = Image.new("RGBA", (aw, ah), (0, 0, 0, 0))
veil = Image.new("L", (aw, ah), 0)
vd = ImageDraw.Draw(veil)
for y in range(ah):
    vd.line([(0, y), (aw, y)], fill=int(120 + 90 * (y / ah)))
card.paste((4, 5, 8, 255), (0, 0, aw, ah), veil)
d = ImageDraw.Draw(card)
if end.get("big"):
    fbig = F("serif_jp_black", 112)
    d.text(((aw - d.textlength(end["big"], font=fbig)) / 2, 70), end["big"], font=fbig, fill=(250, 248, 240))
if end.get("small"):
    fc_ = F("latin", 24)
    draw_tracked(d, ((aw - text_w(d, end["small"], fc_, 8)) / 2, 228), end["small"], fc_, ACC, 8)
    d.line([(aw / 2 - 150, 276), (aw / 2 + 150, 276)], fill=ACC, width=2)
if end.get("jp"):
    fjp = F("serif_jp", 34)
    d.text(((aw - d.textlength(end["jp"], font=fjp)) / 2, 318), end["jp"], font=fjp, fill=(225, 225, 220))
if end.get("es"):
    fes = F("sans_jp", 32)
    for j, ln in enumerate(wrap(d, end["es"], fes, 900)):
        d.text(((aw - d.textlength(ln, font=fes)) / 2, 386 + j * 46), ln, font=fes, fill=(255, 255, 255))
card.save(os.path.join(OUT, "end.png"))
print("assets ok:", k, "shots,", len(meta), "subtitles,", N, "panels")
