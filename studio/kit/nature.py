"""Nature: cumulus clouds (volumetric-looking puffs), droplets, thermals, trees, lightning."""
import math
import random

import skia

from . import bg, scene
from .base import P, blob, clamp, ease_out, glow, lin, mix, rad, smooth, smooth_path, text


def cumulus(c, x, y, w, T, seed=0, a=255, shape=None, morph=0.0):
    """Puffy cloud from shaded spheres. shape: optional list of (dx, dy, r) target puffs
    (e.g. an elephant silhouette) blended in by morph."""
    r = random.Random(seed)
    base = []
    for k in range(26):
        t = k / 25
        dx = (t - 0.5) * w * 0.9 + r.uniform(-30, 30)
        top = math.sin(t * math.pi) ** 0.8
        dy = -top * w * 0.25 * r.uniform(0.6, 1.1)
        rr = w * (0.1 + 0.08 * top) * r.uniform(0.8, 1.2)
        base.append((dx, dy, rr))
    for k in range(10):
        base.append(((r.random() - 0.5) * w * 0.8, w * 0.02, w * 0.1))
    puffs = base
    if shape:
        puffs = []
        for i, b in enumerate(base):
            s = shape[i % len(shape)]
            puffs.append(tuple(b[j] + (s[j] * w / 600 - b[j]) * morph for j in range(3)))
    # shadow layer then lit layer: gives a sense of volume
    for dx, dy, rr in puffs:
        bx = x + dx + 6 * math.sin(T * 0.3 + dx * 0.01)
        by = y + dy + 4 * math.sin(T * 0.25 + dy * 0.02)
        c.drawCircle(bx + rr * 0.08, by + rr * 0.15, rr, P((170, 185, 210), a))
    for dx, dy, rr in puffs:
        bx = x + dx + 6 * math.sin(T * 0.3 + dx * 0.01)
        by = y + dy + 4 * math.sin(T * 0.25 + dy * 0.02)
        c.drawCircle(bx, by, rr * 0.92, rad((bx - rr * 0.35, by - rr * 0.45), rr * 1.3, [(255, 255, 255, a), (245, 248, 255, a), (205, 215, 235, a)], [0, 0.5, 1]))
    c.drawRect(skia.Rect(x - w * 0.5, y + w * 0.02, x + w * 0.5, y + w * 0.12), P((190, 200, 225), a * 0.0))


ELEPHANT = [  # right-facing elephant made of puffs (x, y, r) in a 600-wide frame
    (-150, -30, 100), (-50, -60, 110), (60, -50, 105), (-100, 40, 95), (20, 40, 100), (110, 20, 90), (-20, -10, 110),
    (-180, 20, 80), (150, -40, 80), (0, -90, 80), (-110, -80, 70), (90, -100, 60),
    (200, -90, 85), (235, -40, 62), (165, -60, 72), (175, -110, 50),
    (285, -10, 38), (305, 40, 32), (312, 90, 27), (302, 135, 23), (285, 170, 20),
    (120, 120, 44), (120, 180, 40), (55, 120, 44), (55, 180, 40), (-120, 120, 46), (-120, 180, 42), (-185, 110, 44), (-185, 175, 40),
    (-245, -20, 22), (-268, 12, 16), (-40, 70, 90), (70, 75, 80), (-160, 70, 70), (130, 60, 70), (40, -20, 100)]


@scene("nature.cloud")
def cloud(ctx):
    """args: counter (lbs/kg), morph (to elephant), droplets, thermals, grid (km cube), w."""
    a = ctx.a
    bg.sky(ctx, (40, 120, 220), (180, 220, 250), sun=(-330, -650, (255, 245, 210)), clouds=False,
           hills=[((80, 150, 90), 640, 80, 0.4)] if a("hills", True) else None)
    c, T, u = ctx.c, ctx.T, ctx.u
    with ctx.layer(0.4):
        cumulus(c, -380, -560, 300, T, seed=3, a=200)
        cumulus(c, 420, -380, 260, T, seed=4, a=200)
    with ctx.layer(1.0):
        w = a("w", 760)
        y = a("y", -120)
        if a("thermals"):
            for k in range(7):
                ph = (T * 0.35 + k / 7) % 1
                x0 = -360 + k * 120
                pts = [(x0 + 25 * math.sin(j * 0.9 + T * 2 + k), 700 - j * 90 - ph * 90) for j in range(7)]
                c.drawPath(smooth_path(pts, False), P((255, 170, 90), 130 * (1 - ph * 0.5), stroke=10))
                c.drawPath(smooth_path(pts, False), glow((255, 150, 80), 10, 70))
                tip = pts[-1]
                c.drawPath(smooth_path([(tip[0] - 24, tip[1] + 30), tip, (tip[0] + 24, tip[1] + 30)], False), P((255, 170, 90), 200, stroke=10))
        morph = smooth(clamp((u - 0.15) / 0.6)) if a("morph") else 0.0
        cumulus(c, 0, y, w, T, seed=1, shape=ELEPHANT if a("morph") else None, morph=morph)
        ctx.anchor("cloud", 0, y - w * 0.2)
        if a("grid"):
            g = smooth(clamp((u - 0.1) / 0.4))
            s = w * 0.55
            for k in range(5):
                xx = -s + 2 * s * k / 4
                c.drawLine(xx, y - s * 0.8, xx, y - s * 0.8 + 2 * s * 0.8 * g, P((0, 229, 255), 180, stroke=3))
                yy = y - s * 0.8 + 2 * s * 0.8 * k / 4
                c.drawLine(-s, yy, -s + 2 * s * g, yy, P((0, 229, 255), 180, stroke=3))
            text(c, "1 KM", 0, y + s * 0.8 + 80, 70, (255, 255, 255), 255 * g, glow_col=(0, 120, 200))
        if a("droplets"):
            for k in range(60):
                rr = random.Random(k)
                ph = (T * 0.5 + rr.random()) % 1
                x = rr.uniform(-w * 0.4, w * 0.4)
                c.drawPath(blob(x, y + 40 + ph * 700, 9, 13, 0, 0, n=10), P((120, 190, 255), 220 * (1 - ph)))
        if a("counter"):
            n = a("counter") * smooth(clamp((u - 0.1) / 0.6))
            text(c, f"{n:,.0f} {a('unit', 'LB')}", 0, 380, 96, (255, 255, 255), 255 * smooth(u / 0.2), glow_col=(20, 60, 140))


@scene("nature.droplet_macro")
def droplet_macro(ctx):
    """Inside the cloud: tiny droplets far apart, drifting in rising air."""
    c, T, u = ctx.c, ctx.T, ctx.u
    bg.fill_bg(c, (190, 205, 225), (230, 236, 245))
    with ctx.layer(1.0):
        r = random.Random(7)
        for k in range(46):
            x, y = r.uniform(-560, 560), r.uniform(-900, 900)
            y = ((y - T * 40 * r.uniform(0.5, 1.2)) + 900) % 1800 - 900
            rr = r.uniform(14, 30)
            c.drawCircle(x, y, rr, rad((x - rr * 0.3, y - rr * 0.4), rr * 1.3, [(255, 255, 255), (150, 200, 245), (70, 130, 210)], [0, 0.5, 1]))
        for k in range(4):
            ph = (T * 0.3 + k / 4) % 1
            c.drawLine(-430 + k * 290, 800 - ph * 600, -430 + k * 290, 620 - ph * 600, P((255, 160, 80), 200 * (1 - ph), stroke=12))
        ctx.anchor("drop", 0, 0)


def mini_elephant(c, x, y, s, T, seed=0):
    from .animals import quadruped
    quadruped(c, x, y, s, T, "elephant", walk=0.0, face=1, seed=seed)


@scene("nature.elephant_herd")
def elephant_herd(ctx):
    """A hundred elephants (10x10) on a savanna, vs the cloud above."""
    bg.sky(ctx, (60, 140, 220), (250, 220, 170), sun=(300, -650, (255, 240, 200)), clouds=False,
           hills=[((200, 170, 100), 200, 60, 0.3)], ground=((210, 180, 110), 120))
    c, T, u = ctx.c, ctx.T, ctx.u
    with ctx.layer(0.7):
        cumulus(c, 0, -300, 560, T, seed=1)
        ctx.anchor("cloud", 0, -420)
    with ctx.layer(1.0):
        n = int(100 * smooth(clamp((u - 0.05) / 0.6)))
        for k in range(n):
            i, j = k % 10, k // 10
            sc = 0.12 + j * 0.018
            x = (i - 4.5) * (100 + j * 12) + (j % 2) * 30
            y = 300 + j * 56
            mini_elephant(c, x, y, sc, T, seed=k)
        text(c, f"x{n}", 380, 900, 90, (255, 255, 255), 255, glow_col=(0, 0, 0))
