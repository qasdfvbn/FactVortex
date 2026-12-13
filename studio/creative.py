"""Creative-style Shorts: original code-drawn science explainers in six styles.

Styles (Fact Vortex's own specifications; written from scratch. Lemo-Opuscar was read for
inspiration only: its style docs are CC BY-NC 4.0 and are not copied here):
  whiteboard     progressive marker drawing on a white board, arrows, diagrams
  chalkboard     chalk on a dark slate, numbers and simple equations
  cutaway        line-art cross-sections (layers drawn to relative thickness)
  radar          detection display: sweeping arm, range rings, blips with distances
  scale          scale zoom: objects drawn to true ratio, the camera zooms across orders of magnitude
  investigation  real licensed footage stills (yt/realmedia, credited) with evidence tags

A script for this engine is a normal Short script plus, per beat, an optional "visual":
  {"type": "number",  "value": 18, "unit": "minutes", "label": "with no oxygen"}
  {"type": "compare", "items": [{"label": "Lion", "value": 114}, ...], "unit": "dB"}
  {"type": "scale",   "items": [{"label": "Earth", "size": 12742}, {"label": "Jupiter", "size": 139820}], "unit": "km"}
  {"type": "layers",  "items": [{"label": "Crust", "thickness": 35}, ...], "unit": "km", "shape": "disc|bands"}
  {"type": "steps",   "items": ["Sun heats water", "Vapour rises", "Clouds form"]}
  {"type": "sweep",   "items": [{"label": "Pod of whales", "distance": 6}], "range": 10, "unit": "km"}
  {"type": "title",   "text": "Glass frogs"}
Every number must come from the script's sources. Sizes are drawn to true ratio; when the
ratio is too large for one picture, the scale style zooms (true ratio kept) and the others say
"not to scale" on screen.

  python -m studio.creative <script.json> [--style whiteboard]     render to output/<id>/
"""
import argparse
import json
import math
import random
import subprocess
import sys
from pathlib import Path

import numpy as np
import skia

ROOT = Path(__file__).resolve().parent.parent
FONTS = ROOT / "assets" / "fonts"
W, H, FPS = 1080, 1920, 30
STYLES = ("whiteboard", "chalkboard", "cutaway", "radar", "scale", "investigation")


def rgb(h, a=255):
    h = h.lstrip("#")
    return skia.Color(int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), a)


# backgrounds stay above ffmpeg's black threshold (blackdetect pix_th 0.06 = luma 15)
THEMES = {
    "whiteboard": dict(bg="#f4f2ec", bg2="#e9e6dc", ink="#1d2430", accent="#d6452f", accent2="#2462c9",
                       fills=["#ffd27a", "#9fd3ff", "#ffb3a7", "#b9e8b0", "#d9c2ff"], head="Caveat.ttf",
                       body="Caveat.ttf", rough=1.6, grain=0, caption_bg="#1d2430", caption_fg="#ffffff",
                       caption_hi="#ffd27a"),
    "chalkboard": dict(bg="#2c3a34", bg2="#22302a", ink="#f2f0e6", accent="#ffd36b", accent2="#8fd3ff",
                       fills=["#ffd36b55", "#8fd3ff55", "#ff9f9f55", "#b8f0a455", "#e0c8ff55"], head="Caveat.ttf",
                       body="Caveat.ttf", rough=2.2, grain=26, caption_bg="#141c18", caption_fg="#f2f0e6",
                       caption_hi="#ffd36b"),
    "cutaway": dict(bg="#f3ead8", bg2="#e8dcc3", ink="#2a2118", accent="#c0392b", accent2="#1f6f8b",
                    fills=["#e8b04b", "#d9734e", "#a64b3c", "#6d3b2e", "#3f2a22", "#9cb7a6"], head="Anton-Regular.ttf",
                    body="Montserrat.ttf", rough=0, grain=10, caption_bg="#2a2118", caption_fg="#f3ead8",
                    caption_hi="#e8b04b"),
    "radar": dict(bg="#0f2a1c", bg2="#0a1f15", ink="#7dffb0", accent="#ffe066", accent2="#7dffb0",
                  fills=["#7dffb0", "#3fbf7f", "#ffd166", "#1f8f5a", "#b6ffd6"], head="ShareTechMono-Regular.ttf", body="ShareTechMono-Regular.ttf",
                  rough=0, grain=14, caption_bg="#06140d", caption_fg="#c8ffe0", caption_hi="#ffe066"),
    "scale": dict(bg="#18234a", bg2="#0f1733", ink="#eaf2ff", accent="#ffcc4d", accent2="#6fd3ff",
                  fills=["#6fd3ff", "#ffcc4d", "#ff8a65", "#9ccc65", "#ce93d8"], head="Anton-Regular.ttf",
                  body="Montserrat.ttf", rough=0, grain=0, caption_bg="#0b1128", caption_fg="#eaf2ff",
                  caption_hi="#ffcc4d"),
    "investigation": dict(bg="#1c2330", bg2="#121822", ink="#f1f1f1", accent="#ff4d4d", accent2="#ffd166",
                          fills=["#ff4d4d", "#ffd166", "#4dd0e1"], head="Anton-Regular.ttf", body="Montserrat.ttf",
                          rough=0, grain=8, caption_bg="#0d1117", caption_fg="#ffffff", caption_hi="#ffd166"),
}

_FONTS = {}


BOLD = {"Montserrat.ttf", "Caveat.ttf"}  # variable fonts render at their thinnest weight here


def font(name, size):
    key = (name, size)
    if key not in _FONTS:
        f = skia.Font(skia.Typeface.MakeFromFile(str(FONTS / name)), size)
        if name in BOLD:
            f.setEmbolden(True)  # synthetic bold: readable strokes without another font file
        _FONTS[key] = f
    return _FONTS[key]


def ease(x):
    x = max(0.0, min(1.0, x))
    return 1 - (1 - x) ** 3


def fmt(v):
    if isinstance(v, str):
        return v
    if abs(v) >= 1000:
        return f"{v:,.0f}"
    return f"{v:g}"


# ------------------------------------------------------------------ style choice ---
STYLE_FOR = {"layers": "cutaway", "scale": "scale", "sweep": "radar", "steps": "whiteboard",
             "number": "chalkboard", "compare": "chalkboard"}


def select_style(script, recent=()):
    """The script's own "style" wins. Otherwise the style that suits its visuals most, avoiding the
    style of the last two creative Shorts when another suitable one exists."""
    if script.get("style") in STYLES:
        return script["style"]
    votes = {}
    for b in script["beats"]:
        t = (b.get("visual") or {}).get("type")
        if t in STYLE_FOR:
            votes[STYLE_FOR[t]] = votes.get(STYLE_FOR[t], 0) + (2 if t in ("layers", "scale", "sweep") else 1)
    order = sorted(votes, key=lambda s: -votes[s]) or ["whiteboard"]
    fresh = [s for s in order if s not in list(recent)[-2:]]
    if fresh and votes.get(fresh[0], 0) >= votes.get(order[0], 0) - 1:
        return fresh[0]
    return order[0]


# ------------------------------------------------------------------ drawing kit ---
class Pen:
    def __init__(self, canvas, theme, seed=0):
        self.c, self.t = canvas, theme
        self.seed = seed

    def paint(self, color, width=6, fill=False, alpha=None):
        p = skia.Paint(AntiAlias=True, Color=rgb(color, alpha if alpha is not None else 255) if len(color) <= 7
                       else rgb(color[:7], int(color[7:9], 16)))
        p.setStyle(skia.Paint.kFill_Style if fill else skia.Paint.kStroke_Style)
        p.setStrokeWidth(width)
        p.setStrokeCap(skia.Paint.kRound_Cap)
        p.setStrokeJoin(skia.Paint.kRound_Join)
        if self.t["rough"] and not fill:
            p.setPathEffect(skia.DiscretePathEffect.Make(14, self.t["rough"], self.seed))
        return p

    def stroke(self, path, color, width=6, progress=1.0):
        """Draw a path as if by hand: only the first `progress` of its length."""
        if progress <= 0:
            return
        if progress < 1:
            meas = skia.PathMeasure(path, False)
            part = skia.Path()
            total, segs = 0.0, []
            while True:
                segs.append(meas.getLength())
                total += segs[-1]
                if not meas.nextContour():
                    break
            meas = skia.PathMeasure(path, False)
            left = total * progress
            for L in segs:
                meas.getSegment(0, min(L, left), part, True)
                left -= L
                if left <= 0 or not meas.nextContour():
                    break
            path = part
        self.c.drawPath(path, self.paint(color, width))
        if self.t["grain"] and self.t["rough"]:      # chalk: a second, grainier pass
            self.c.drawPath(path, self.paint(color, width * 0.5, alpha=110))

    def fill(self, path, color, alpha=None):
        self.c.drawPath(path, self.paint(color, fill=True, alpha=alpha))

    def text(self, s, x, y, size, color=None, face=None, align="center", progress=1.0):
        """Text written left to right (progress = share revealed)."""
        f = font(face or self.t["body"], size)
        w = f.measureText(s)
        x0 = x - w / 2 if align == "center" else (x - w if align == "right" else x)
        if progress < 1:
            self.c.save()
            self.c.clipRect(skia.Rect(x0 - 4, y - size * 1.2, x0 + w * max(0.0, progress) + 2, y + size * 0.5))
        p = skia.Paint(AntiAlias=True, Color=rgb(color or self.t["ink"]))
        self.c.drawString(s, x0, y, f, p)
        if progress < 1:
            self.c.restore()
        return w

    def fit(self, s, max_w, size, face=None):
        f = face or self.t["body"]
        while size > 26 and font(f, size).measureText(s) > max_w:
            size -= 2
        return size


def arrow(x0, y0, x1, y1, head=26):
    p = skia.Path()
    p.moveTo(x0, y0)
    p.lineTo(x1, y1)
    a = math.atan2(y1 - y0, x1 - x0)
    for s in (-1, 1):
        p.moveTo(x1, y1)
        p.lineTo(x1 - head * math.cos(a + s * 0.45), y1 - head * math.sin(a + s * 0.45))
    return p


def rect_path(x, y, w, h, r=18):
    p = skia.Path()
    p.addRoundRect(skia.Rect(x, y, x + w, y + h), r, r)
    return p


def circle_path(cx, cy, r):
    p = skia.Path()
    p.addCircle(cx, cy, r)
    return p


# ------------------------------------------------------------------ primitives ---
# each draws inside the diagram box (x 90..990, y 520..1380) for a beat progress p in 0..1
BOX = (90, 520, 900, 860)


def draw_title(pen, v, p, t, style):
    x, y, w, h = BOX
    s = v.get("text", "")
    size = pen.fit(s, w - 40, 150, pen.t["head"])
    pen.text(s, W / 2, y + h / 2, size, face=pen.t["head"], progress=ease(p * 1.6))
    line = skia.Path()
    line.moveTo(W / 2 - w * 0.35, y + h / 2 + 50)
    line.quadTo(W / 2, y + h / 2 + 70, W / 2 + w * 0.35, y + h / 2 + 46)
    pen.stroke(line, pen.t["accent"], 10, ease((p - 0.3) * 2))


def draw_number(pen, v, p, t, style):
    x, y, w, h = BOX
    val = v.get("value", 0)
    shown = val
    if isinstance(val, (int, float)):
        k = ease(p * 1.8)
        shown = val * k
        shown = round(shown) if float(val).is_integer() else round(shown, 1)
    s = fmt(shown)
    size = pen.fit(s, w - 80, 300, pen.t["head"])
    cy = y + h * 0.45
    pen.text(s, W / 2, cy, size, color=pen.t["accent"], face=pen.t["head"])
    if v.get("unit"):
        pen.text(v["unit"], W / 2, cy + 120, pen.fit(v["unit"], w, 96), progress=ease((p - 0.2) * 2.5))
    if v.get("label"):
        pen.text(v["label"], W / 2, cy + 230, pen.fit(v["label"], w, 72), color=pen.t["accent2"],
                 progress=ease((p - 0.35) * 2.5))
    ring = skia.Path()
    ring.addOval(skia.Rect(W / 2 - w * 0.46, cy - size * 0.95, W / 2 + w * 0.46, cy + 280))
    pen.stroke(ring, pen.t["accent2"], 7, ease((p - 0.15) * 1.6))


def draw_compare(pen, v, p, t, style):
    x, y, w, h = BOX
    items = v.get("items", [])[:5]
    if not items:
        return
    vals = [float(i["value"]) for i in items]
    top = max(vals)
    log = top / max(1e-9, min(vals)) > 60
    n = len(items)
    row = min(170, h / n)
    y0 = y + (h - row * n) / 2
    for k, it in enumerate(items):
        q = ease((p - k * 0.12) * 2.2)
        yy = y0 + k * row
        pen.text(it["label"], x + 10, yy + 52, pen.fit(it["label"], w * 0.5, 56), align="left", progress=q)
        frac = (math.log10(vals[k]) / math.log10(top)) if log and vals[k] > 1 else vals[k] / top
        bw = (w - 250) * max(0.02, frac) * q  # room on the right for the value
        bar = rect_path(x + 10, yy + 70, max(8, bw), row * 0.38, 14)
        pen.fill(bar, pen.t["fills"][k % len(pen.t["fills"])])
        pen.stroke(bar, pen.t["ink"], 4, 1 if q >= 1 else q)
        lab = f"{fmt(it['value'])} {v.get('unit', '')}".strip()
        pen.text(lab, x + 24 + bw, yy + 70 + row * 0.3, 50, color=pen.t["accent"], align="left",
                 progress=ease((p - k * 0.12 - 0.25) * 3))
    if log:
        pen.text("log scale", W - x - 10, y + h + 10, 40, color=pen.t["accent2"], align="right")


def draw_scale(pen, v, p, t, style):
    """Circles at true ratio. When the smallest is tiny, the camera zooms into it (ratio kept)."""
    x, y, w, h = BOX
    items = sorted(v.get("items", [])[:4], key=lambda i: -float(i["size"]))
    if not items:
        return
    big = float(items[0]["size"])
    r_big = min(w, h) * 0.42
    ratio = big / float(items[-1]["size"])
    # zoom factor: 1 -> enough to show the smallest at ~90 px radius
    zmax = max(1.0, (90 / (r_big / ratio))) if ratio > 1 else 1.0
    zoom = math.exp(math.log(zmax) * ease((p - 0.35) / 0.55)) if style == "scale" else 1.0
    # layout: big circle centred left, the rest placed on its right edge baseline
    cx, cy = W / 2 - (r_big * 0.25 if len(items) > 1 else 0), y + h / 2
    centres, rx = [], cx + r_big
    for k, it in enumerate(items):
        r = r_big * float(it["size"]) / big
        if k == 0:
            centres.append((cx, cy, r))
        else:
            rx += 10 + r
            centres.append((rx, cy + r_big - r, r))
            rx += r
    fx, fy, _ = centres[-1]
    pen.c.save()
    pen.c.translate(fx, fy)
    pen.c.scale(zoom, zoom)
    pen.c.translate(-fx, -fy)
    for k, ((ccx, ccy, r), it) in enumerate(zip(centres, items)):
        q = ease((p - k * 0.1) * 2.4)
        circ = circle_path(ccx, ccy, max(r, 0.5))
        pen.fill(circ, pen.t["fills"][k % len(pen.t["fills"])], alpha=int(200 * q))
        pen.stroke(circ, pen.t["ink"], 4 / zoom, q)
    pen.c.restore()
    # labels in screen space (always readable)
    for k, ((ccx, ccy, r), it) in enumerate(zip(centres, items)):
        sx = fx + (ccx - fx) * zoom
        sy = fy + (ccy - fy) * zoom
        sr = r * zoom
        if sr < 6 or sx - sr > W or sx + sr < 0:
            continue
        lab = f"{it['label']}  {fmt(it['size'])} {v.get('unit', '')}".strip()
        q = ease((p - k * 0.1 - 0.1) * 2.5)
        room = W - 40 - (sx + sr + 16)
        if k > 0 and sr < 160:  # small object: label under it, below the big circle's baseline
            fs = pen.fit(lab, 520, 48)
            pen.text(lab, min(max(sx, 300), W - 300), sy + sr + 20 + fs, fs, progress=q)
            continue
        ly = max(y - 40, sy - sr - 30) if sr < 400 else y - 30
        pen.text(lab, min(max(sx, 320), W - 320), ly, pen.fit(lab, 560, 52), progress=q)
    if style != "scale" and ratio * r_big > 1e4:
        pen.text("not to scale", W - x, y + h + 10, 40, color=pen.t["accent2"], align="right")
    elif zoom > 1.5:
        pen.text(f"zoom x{zoom:,.0f}", x, y + h + 10, 44, color=pen.t["accent2"], align="left")


def draw_layers(pen, v, p, t, style):
    x, y, w, h = BOX
    items = v.get("items", [])[:6]
    if not items:
        return
    total = sum(float(i["thickness"]) for i in items)
    if v.get("shape", "disc") == "bands":
        yy = y + 20
        for k, it in enumerate(items):
            q = ease((p - k * 0.1) * 2.2)
            hh = max(40, (h - 40) * float(it["thickness"]) / total)
            band = skia.Path()
            band.addRect(skia.Rect(x + 140, yy, x + 140 + (w - 420) * q, yy + hh))
            pen.fill(band, pen.t["fills"][k % len(pen.t["fills"])])
            pen.stroke(band, pen.t["ink"], 3, q)
            pen.text(it["label"], x + w - 260, yy + hh / 2 + 18, pen.fit(it["label"], 270, 48), align="left", progress=q)
            yy += hh
        return
    # disc: a cutaway quarter of a sphere, layers from the outside in, true relative thickness
    R = min(w * 0.36, h * 0.45)
    cx, cy = x + 10 + R, y + h * 0.5
    r = R
    labels = []
    for k, it in enumerate(items):
        q = ease((p - k * 0.1) * 2.2)
        th = R * float(it["thickness"]) / total
        disc = skia.Path()
        disc.addCircle(cx, cy, r)
        pen.fill(disc, pen.t["fills"][k % len(pen.t["fills"])], alpha=int(255 * q))
        pen.stroke(disc, pen.t["ink"], 3, q)
        # leader line to the label at the layer's middle radius
        mid = r - th / 2
        ang = 0.2 + k * 0.22  # lower-right: the visible part of the cutaway
        lx, ly = cx + mid * math.cos(ang), cy + mid * math.sin(ang)
        labels.append((k, it, lx, ly))
        r -= th
    # the cut: a quarter removed to show the inside
    cut = skia.Path()
    cut.moveTo(cx, cy)
    cut.lineTo(cx + R + 4, cy)
    cut.lineTo(cx + R + 4, cy - R - 4)
    cut.lineTo(cx, cy - R - 4)
    cut.close()
    pen.c.save()
    pen.c.clipPath(cut)
    pen.c.clear(rgb(pen.t["bg"]))
    pen.c.restore()
    edge = skia.Path()
    edge.moveTo(cx + R, cy)
    edge.lineTo(cx, cy)
    edge.lineTo(cx, cy - R)
    pen.stroke(edge, pen.t["ink"], 4, ease(p * 2))
    # labels last, so the cut never erases them; they sit right of the disc, top to bottom
    tx = cx + R + 40
    for k, it, lx, ly in labels:
        ty = cy + 60 + k * (R - 40) / max(1, len(labels))
        ld = skia.Path()
        ld.moveTo(lx, ly)
        ld.lineTo(tx - 10, ty - 14)
        pen.stroke(ld, pen.t["ink"], 2.5, ease((p - k * 0.1 - 0.15) * 2.5))
        lab = it["label"] + (f" ({fmt(it['thickness'])} {v.get('unit')})" if v.get("show_values") else "")
        pen.text(lab, tx, ty, pen.fit(lab, W - 30 - tx, 42), align="left", progress=ease((p - k * 0.1 - 0.2) * 2.5))


def draw_steps(pen, v, p, t, style):
    x, y, w, h = BOX
    items = v.get("items", [])[:4]
    n = len(items)
    if not n:
        return
    bh = min(170, (h - (n - 1) * 70) / n)
    yy = y + (h - (n * bh + (n - 1) * 70)) / 2
    for k, s in enumerate(items):
        q = ease((p - k * 0.2) * 2.6)
        box = rect_path(x + 60, yy, w - 120, bh, 26)
        pen.fill(box, pen.t["fills"][k % len(pen.t["fills"])], alpha=int(170 * q))
        pen.stroke(box, pen.t["ink"], 6, q)
        pen.text(s, W / 2, yy + bh / 2 + 22, pen.fit(s, w - 180, 64), progress=ease((p - k * 0.2 - 0.08) * 3))
        if k < n - 1:
            pen.stroke(arrow(W / 2, yy + bh + 8, W / 2, yy + bh + 62), pen.t["accent"], 7,
                       ease((p - k * 0.2 - 0.15) * 3))
        yy += bh + 70


def draw_sweep(pen, v, p, t, style):
    x, y, w, h = BOX
    R = min(w, h) * 0.46
    cx, cy = W / 2, y + h / 2
    rng = float(v.get("range") or max(float(i["distance"]) for i in v.get("items", [{"distance": 1}])) * 1.2)
    ink = pen.t["ink"]
    for k in range(1, 5):
        pen.stroke(circle_path(cx, cy, R * k / 4), ink, 2.5, ease(p * 3))
        pen.text(f"{fmt(round(rng * k / 4, 1))} {v.get('unit', '')}".strip(), cx + 8, cy - R * k / 4 + 34, 30,
                 color=ink, align="left")
    cross = skia.Path()
    cross.moveTo(cx - R, cy); cross.lineTo(cx + R, cy); cross.moveTo(cx, cy - R); cross.lineTo(cx, cy + R)
    pen.stroke(cross, ink, 1.5, 1)
    ang = (t * 2.2) % (2 * math.pi)                   # the arm keeps sweeping (never a frozen frame)
    for j in range(18):                                  # fading trail
        a = ang - j * 0.03
        tr = skia.Path(); tr.moveTo(cx, cy); tr.lineTo(cx + R * math.cos(a), cy + R * math.sin(a))
        pen.c.drawPath(tr, pen.paint(ink, 5, alpha=max(0, 200 - j * 11)))
    for k, it in enumerate(v.get("items", [])[:5]):
        d = float(it["distance"]) / rng * R
        a = -2.2 + k * 1.35
        bx, by = cx + d * math.cos(a), cy + d * math.sin(a)
        if p < 0.15 + k * 0.15:
            continue
        pulse = 0.5 + 0.5 * math.sin(t * 6 + k)
        pen.fill(circle_path(bx, by, 14 + 6 * pulse), pen.t["accent"])
        lab = f"{it['label']}: {fmt(it['distance'])} {v.get('unit', '')}".strip()
        pen.text(lab, min(max(bx, 230), W - 230), by - 34, pen.fit(lab, 420, 40), color=pen.t["accent"])


PRIMS = {"title": draw_title, "number": draw_number, "compare": draw_compare, "scale": draw_scale,
         "layers": draw_layers, "steps": draw_steps, "sweep": draw_sweep}


# ------------------------------------------------------------------ the film ---
class Film:
    def __init__(self, script, words, duration, style, backdrops=None):
        from yt.render import caption_chunks, map_beats
        self.s, self.words, self.dur, self.style = script, words, duration, style
        self.t = THEMES[style]
        starts = [b["start"] for b in map_beats(script["beats"], words)] if words else \
            [duration * k / len(script["beats"]) for k in range(len(script["beats"]))]
        self.beats = [dict(b, start=st, end=(starts[k + 1] if k + 1 < len(starts) else duration))
                      for k, (b, st) in enumerate(zip(script["beats"], starts))]
        self.chunks = caption_chunks(words, 3) if words else []
        self.backdrops = backdrops or {}
        rnd = random.Random(len(script["id"]))
        self.stars = [(rnd.uniform(0, W), rnd.uniform(0, H), rnd.uniform(1, 3.2), rnd.uniform(0, 6)) for _ in range(160)]
        self.grain = self._grain(rnd) if self.t["grain"] else None
        self.surf = skia.Surface(W, H)

    def _grain(self, rnd):
        a = np.zeros((H // 4, W // 4, 4), np.uint8)
        noise = np.random.default_rng(rnd.randint(0, 1 << 30)).integers(0, self.t["grain"], (H // 4, W // 4))
        a[..., 0] = a[..., 1] = a[..., 2] = 255
        a[..., 3] = noise
        return skia.Image.fromarray(a, colorType=skia.kRGBA_8888_ColorType)

    def background(self, c, t):
        th = self.t
        top, bot = rgb(th["bg"]), rgb(th["bg2"])
        shader = skia.GradientShader.MakeLinear([skia.Point(0, 0), skia.Point(0, H)], [top, bot])
        c.drawPaint(skia.Paint(Shader=shader))
        # every background moves a little (drifting stars, dust, a sliding grid, a scan band)
        if self.style in ("scale", "chalkboard", "investigation"):
            col = (255, 255, 255) if self.style != "chalkboard" else (242, 240, 230)
            for sx, sy, r, ph in self.stars:
                x = (sx + t * (8 + 10 * r)) % W
                y = (sy - t * (5 + 4 * r)) % H
                a = int((60 if self.style != "scale" else 120) * (1 + 0.8 * math.sin(t * 1.5 + ph)))
                c.drawCircle(x, y, r * 0.8, skia.Paint(AntiAlias=True, Color=skia.Color(*col, max(0, min(255, a)))))
        if self.style in ("whiteboard", "cutaway"):  # faint grid sliding sideways
            p = skia.Paint(Color=rgb("#d8d4c8" if self.style == "whiteboard" else "#e2d3b5"), StrokeWidth=2)
            off = (t * 30) % 90
            for gx in range(-90, W + 90, 90):
                c.drawLine(gx + off, 0, gx + off, H, p)
            if self.style == "cutaway":
                for gy in range(-90, H + 90, 90):
                    c.drawLine(0, gy + off, W, gy + off, p)
        if self.style == "radar":
            p = skia.Paint(Color=rgb("#1d4a32"), StrokeWidth=1.2)
            for gy in range(0, H, 6):              # scan lines
                c.drawLine(0, gy, W, gy, p)
            band = (t * 260) % (H + 400) - 200     # a scan band rolling down the screen
            sh = skia.GradientShader.MakeLinear([skia.Point(0, band - 160), skia.Point(0, band + 160)],
                                                [skia.Color(125, 255, 176, 0), skia.Color(125, 255, 176, 34),
                                                 skia.Color(125, 255, 176, 0)])
            c.drawRect(skia.Rect(0, band - 160, W, band + 160), skia.Paint(Shader=sh))
        if self.grain is not None:
            c.drawImageRect(self.grain, skia.Rect(0, 0, W, H))

    def beat_at(self, t):
        k = 0
        for i, b in enumerate(self.beats):
            if t >= b["start"]:
                k = i
        return k

    def frame(self, t):
        c = self.surf.getCanvas()
        self.background(c, t)
        k = self.beat_at(t)
        b = self.beats[k]
        span = max(0.6, b["end"] - b["start"])
        p = (t - b["start"]) / span
        if self.style == "investigation":
            self.backdrop(c, k, p)
        pen = Pen(c, self.t, seed=k * 7 + 3)
        # camera: a slow push-in plus a gentle sway, so the picture is never still and feels filmed
        c.save()
        drift = 1.0 + 0.10 * (0.5 - 0.5 * math.cos(math.pi * min(1.0, p)))
        c.translate(W / 2 + 26 * math.sin(t * 0.7), 950 + 18 * math.sin(t * 0.5 + 1.0))
        c.scale(drift, drift)
        c.translate(-W / 2, -950)
        vis = b.get("visual") or {"type": "title", "text": b.get("keyword") or ""}
        if self.style == "investigation" and vis.get("type") == "title":
            vis = dict(vis, tag=f"EVIDENCE {k + 1:02d}")
        PRIMS.get(vis.get("type"), draw_title)(pen, vis, min(1.0, p), t, self.style)
        c.restore()
        self.header(c, pen, b, k, p)
        self.captions(c, t)
        self.brand(c)
        return self.surf.makeImageSnapshot().toarray(colorType=skia.kRGBA_8888_ColorType)

    def backdrop(self, c, k, p):
        img = self.backdrops.get(k)
        if img is None:
            return
        s = max(W / img.width(), H / img.height()) * (1.06 + 0.06 * p)
        w, h = img.width() * s, img.height() * s
        c.drawImageRect(img, skia.Rect((W - w) / 2, (H - h) / 2, (W + w) / 2, (H + h) / 2))
        c.drawPaint(skia.Paint(Color=skia.Color(10, 14, 22, 150)))
        # evidence frame
        fr = rect_path(70, 470, W - 140, 960, 6)
        c.drawPath(fr, Pen(c, self.t).paint(self.t["accent"], 5))
        Pen(c, self.t).text(f"EVIDENCE {k + 1:02d}", 110, 455, 46, color=self.t["accent"], align="left")

    def header(self, c, pen, b, k, p):
        kw = (b.get("keyword") or "").upper()
        if not kw:
            return
        size = pen.fit(kw, W - 160, 92, self.t["head"])
        pen.text(kw, W / 2, 330, size, color=self.t["accent"], face=self.t["head"], progress=ease(p * 3))

    def captions(self, c, t):
        if not self.chunks:
            return
        idx = next((i for i, w in enumerate(self.words) if w["start"] <= t < w.get("end", w["start"] + 0.4)), None)
        if idx is None:
            idx = max((i for i, w in enumerate(self.words) if w["start"] <= t), default=None)
        if idx is None:
            return
        chunk = next((ch for ch in self.chunks if idx in ch), None)
        if not chunk:
            return
        f = font("Montserrat.ttf", 66)
        parts = [self.words[i]["word"].strip() for i in chunk]
        widths = [f.measureText(s + " ") for s in parts]
        total = sum(widths)
        x = (W - total) / 2
        y = 1600
        bg = rect_path(x - 30, y - 70, total + 60, 100, 26)
        c.drawPath(bg, skia.Paint(AntiAlias=True, Color=rgb(self.t["caption_bg"], 215)))
        for i, s, wd in zip(chunk, parts, widths):
            col = self.t["caption_hi"] if i == idx else self.t["caption_fg"]
            c.drawString(s, x, y, f, skia.Paint(AntiAlias=True, Color=rgb(col)))
            x += wd

    def brand(self, c):
        f = font("Anton-Regular.ttf", 38)
        c.drawString("FACT VORTEX", 60, 120, f, skia.Paint(AntiAlias=True, Color=rgb(self.t["ink"], 170)))


def load_backdrops(script, folder):
    """Investigation style: one licensed real image per beat (photos or a frame of a clip)."""
    from yt import realmedia
    scenes, credits = realmedia.make_scenes(script, folder)
    out = {}
    for k, shots in enumerate(scenes or []):
        for f in shots:
            f = Path(f)
            if f.suffix == ".mp4":
                jpg = f.with_suffix(".still.jpg")
                subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", "1", "-i", str(f), "-frames:v", "1", str(jpg)])
                f = jpg
            if f.exists():
                out[k] = skia.Image.open(str(f))
                break
    return out, credits


def render(script, words, duration, audio, out_path, style, backdrops=None):
    film = Film(script, words, duration, style, backdrops)
    n = int(math.ceil((duration + 0.6) * FPS))
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{W}x{H}",
           "-r", str(FPS), "-i", "-", "-i", str(audio), "-af", "apad", "-c:v", "libx264", "-preset", "medium",
           "-crf", "19", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-shortest",
           "-movflags", "+faststart", str(out_path)]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for i in range(n):
        proc.stdin.write(film.frame(i / FPS).tobytes())
    proc.stdin.close()
    if proc.wait() != 0:
        raise RuntimeError("ffmpeg failed")
    return film


def check_visuals(script):
    """Problems that would put something wrong on screen (empty items, missing numbers)."""
    bad = []
    for k, b in enumerate(script["beats"]):
        v = b.get("visual")
        if not v:
            continue
        t = v.get("type")
        if t not in PRIMS:
            bad.append(f"beat {k + 1}: unknown visual {t}")
            continue
        need = {"compare": "value", "scale": "size", "layers": "thickness", "sweep": "distance"}.get(t)
        if need:
            items = v.get("items") or []
            if len(items) < (2 if t in ("compare", "scale") else 1):
                bad.append(f"beat {k + 1}: {t} needs more items")
            for it in items:
                try:
                    if float(it[need]) <= 0:
                        bad.append(f"beat {k + 1}: {it.get('label')} {need} must be > 0")
                except (KeyError, TypeError, ValueError):
                    bad.append(f"beat {k + 1}: {it.get('label')} has no numeric {need}")
        if t == "number" and v.get("value") in (None, ""):
            bad.append(f"beat {k + 1}: number without value")
        if t == "steps" and len(v.get("items") or []) < 2:
            bad.append(f"beat {k + 1}: steps need 2+ items")
    return bad


def make(path: Path, style=None, recent=()):
    """Render a creative Short into output/<id>/ (same files as the real-footage engine)."""
    from yt import sound, tts
    from yt.render import map_beats, mix_audio
    from yt.run import ContentRejected, OUT, build_meta, growth_prepare
    from yt.thumbnail import make_thumbnail
    raw = json.loads(Path(path).read_text())
    problems = check_visuals(raw)
    if problems:
        raise ContentRejected("; ".join(problems))
    script, rep = growth_prepare(raw)
    if not rep["ok"]:
        raise ContentRejected("; ".join(i["detail"] for i in rep["issues"] if i["level"] == "fail"))
    style = style or select_style(script, recent)
    cfg = json.loads((ROOT / "config.json").read_text())
    out = OUT / script["id"]
    out.mkdir(parents=True, exist_ok=True)
    text = " ".join(b["text"] for b in script["beats"])
    words, dur, engine = tts.synthesize(text, out / "voice.mp3", cfg["voice"], cfg["voice_rate"])
    print(f"[voice] {engine}, {dur:.1f}s, {len(words)} words")
    (out / "voice.engine").write_text(str(engine))
    (out / "voice.words.json").write_text(json.dumps(words))
    sfx = sound.build_library(out / "sfx")
    sound.ambient_bed(out / "sfx" / "bed.wav", dur + 2, seed=len(script["id"]))
    starts = [b["start"] for b in map_beats(script["beats"], words)]
    mix_audio(out / "voice.mp3", out / "sfx" / "bed.wav", sfx, starts, out / "mix.m4a")
    backdrops, credits = ({}, [])
    if style == "investigation":
        backdrops, credits = load_backdrops(script, out / "photos")
        if len(backdrops) < max(2, len(script["beats"]) // 2):
            print("[creative] investigation: not enough licensed footage, using the cutaway-free whiteboard style")
            style, backdrops, credits = "whiteboard", {}, []
        else:
            (out / "photos").mkdir(exist_ok=True)
            (out / "photos" / "credits.json").write_text(json.dumps(credits, indent=1))
    render(script, words, dur, out / "mix.m4a", out / "video.mp4", style, backdrops)
    make_thumbnail(script.get("thumbnail_text", ["FACT"]), out / "thumbnail.png")
    try:                                   # vertical cover (stored; never blocks the video)
        from studio.covers import vertical
        vertical(out, script)
    except Exception as exc:
        print(f"[cover] skipped ({exc.__class__.__name__}: {exc})")
    script["style"] = style
    meta = build_meta(script, credits)
    meta["style"] = style
    (out / "meta.json").write_text(json.dumps(meta, indent=1, ensure_ascii=False))
    (out / "script.used.json").write_text(json.dumps(script, indent=1, ensure_ascii=False))
    print(f"[creative] {script['id']}: style {style}, {dur:.1f}s -> {out / 'video.mp4'}")
    return out, meta


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("script")
    ap.add_argument("--style", choices=STYLES)
    a = ap.parse_args()
    make(Path(a.script), a.style)


if __name__ == "__main__":
    sys.exit(main())
