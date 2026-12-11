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


def bolt_points(seed, x0, y0, x1, y1, depth=5, rough=0.35):
    r = random.Random(seed)
    pts = [(x0, y0), (x1, y1)]
    branches = []
    for d in range(depth):
        new = [pts[0]]
        for (ax, ay), (bx, by) in zip(pts, pts[1:]):
            L = math.hypot(bx - ax, by - ay)
            mx = (ax + bx) / 2 + r.uniform(-1, 1) * L * rough
            my = (ay + by) / 2 + r.uniform(-0.2, 0.2) * L * rough
            new += [(mx, my), (bx, by)]
            if d < 3 and r.random() < 0.25:
                branches.append(((mx, my), (mx + r.uniform(-1, 1) * L, my + L * r.uniform(0.4, 0.9))))
        pts = new
    return pts, branches


def draw_bolt(c, seed, x0, y0, x1, y1, a=255, width=10):
    pts, br = bolt_points(seed, x0, y0, x1, y1)
    path = skia.Path(); path.moveTo(*pts[0])
    for q in pts[1:]:
        path.lineTo(*q)
    c.drawPath(path, glow((160, 180, 255), width * 3, a))
    c.drawPath(path, P((230, 235, 255), a, stroke=width))
    c.drawPath(path, P((255, 255, 255), a, stroke=width * 0.4))
    for (s, e) in br:
        bp, _ = bolt_points(seed + int(s[0]), s[0], s[1], e[0], e[1], depth=4)
        p2 = skia.Path(); p2.moveTo(*bp[0])
        for q in bp[1:]:
            p2.lineTo(*q)
        c.drawPath(p2, P((210, 220, 255), a * 0.8, stroke=width * 0.4))


def storm(ctx, flash):
    c, T = ctx.c, ctx.T
    bg.fill_bg(c, mix((20, 22, 40), (180, 180, 230), flash), mix((40, 40, 60), (120, 120, 160), flash))
    with ctx.layer(0.3):
        r = random.Random(9)
        for k in range(18):
            x = ((r.uniform(-900, 900) + T * 15) % 2000) - 1000
            y = r.uniform(-900, -350)
            rr = r.uniform(120, 260)
            c.drawCircle(x, y, rr, P(mix((50, 52, 75), (210, 210, 240), flash), 240))
    with ctx.layer(0.8):
        pts = [(-1400, 1400)] + [(-1400 + 2800 * k / 30, 650 + 60 * math.sin(k * 0.9)) for k in range(31)] + [(1400, 1400)]
        c.drawPath(smooth_path(pts), P(mix((15, 20, 25), (60, 70, 90), flash)))


@scene("nature.lightning")
def lightning(ctx):
    """args: thermo (compare to the Sun), shock (air explodes outward), thunder (sound waves)."""
    a = ctx.a
    c, T, u = ctx.c, ctx.T, ctx.u
    period = a("period", 1.6)
    ph = (ctx.tl % period) / period
    k = int(ctx.tl / period)
    flash = max(0.0, 1 - ph * 5) if ph < 0.3 else 0.0
    storm(ctx, flash * 0.8)
    with ctx.layer(1.0):
        if ph < 0.35:
            draw_bolt(c, k * 13 + ctx.seed, -40 + 120 * math.sin(k), -760, 60, 640, 255 * (1 - ph / 0.35))
        if a("shock"):
            for j in range(4):
                R = 80 + (ph + j * 0.25) % 1 * 700
                c.drawCircle(0, 0, R, P((200, 210, 255), 200 * (1 - R / 780), stroke=10))
        if a("thunder"):
            for j in range(5):
                R = ((ctx.tl * 0.6 + j * 0.2) % 1) * 900
                c.drawArc(skia.Rect(-R, -R + 300, R, R + 300), 200, 140, False, P((255, 255, 255), 180 * (1 - R / 900), stroke=12))
            from .animals import quadruped  # small house + listener silhouette
            c.drawRect(skia.Rect(250, 520, 450, 680), P((30, 30, 40)))
            tri = skia.Path(); tri.moveTo(230, 520); tri.lineTo(350, 430); tri.lineTo(470, 520); tri.close()
            c.drawPath(tri, P((30, 30, 40)))
            c.drawRect(skia.Rect(320, 560, 370, 610), P((255, 220, 120), 230))
        if a("thermo"):
            for i, (lab, val, col, x) in enumerate((("SUN", 5500, (255, 190, 80), -220), ("LIGHTNING", 30000, (170, 190, 255), 220))):
                h = 900 * val / 30000 * smooth(clamp((u - 0.1 - i * 0.2) / 0.5))
                c.drawRoundRect(skia.Rect(x - 50, 600 - 900, x + 50, 600), 50, 50, P((255, 255, 255), 50))
                c.drawRoundRect(skia.Rect(x - 36, 600 - h, x + 36, 600), 36, 36, P(col, 255))
                c.drawCircle(x, 640, 70, P(col, 255))
                text(c, lab, x, 770, 52, (255, 255, 255), 255)
                text(c, f"{int(val * smooth(clamp((u - 0.1 - i * 0.2) / 0.5))):,}°C", x, 560 - h, 56, (255, 255, 255), 255, glow_col=col)
        ctx.anchor("bolt", 40, -100)


def tree(c, x, y, s, T, seed=0, col=(60, 140, 60), a=255, fall=0.0):
    r = random.Random(seed)
    c.save(); c.translate(x, y); c.rotate(85 * fall * fall); c.scale(s, s)
    sway = 3 * math.sin(T * 1.1 + seed)
    c.drawRect(skia.Rect(-14, -160, 14, 0), P((100, 65, 40), a))
    kind = seed % 3
    if kind == 0:  # conifer
        for k in range(4):
            w = 110 - k * 22
            tri = skia.Path(); tri.moveTo(-w + sway, -100 - k * 70); tri.lineTo(sway * 1.5, -230 - k * 70); tri.lineTo(w + sway, -100 - k * 70); tri.close()
            c.drawPath(tri, P(mix(col, (0, 40, 20), 0.3 - k * 0.05), a))
    else:
        for k in range(5):
            dx, dy = r.uniform(-70, 70), r.uniform(-300, -180)
            rr = r.uniform(60, 95)
            c.drawCircle(dx + sway, dy, rr, rad((dx - 20 + sway, dy - 30), rr * 1.4, [mix(col, (255, 255, 255), 0.2), col, mix(col, (0, 0, 0), 0.3)]))
    c.restore()


@scene("nature.forest")
def forest(ctx):
    """Rolling forest; args: counter (number), unit, chop (trees fall, counter drops)."""
    a = ctx.a
    bg.sky(ctx, (90, 160, 230), (210, 235, 250), sun=(330, -620, (255, 245, 210)),
           hills=[((80, 140, 90), 120, 90, 0.2)], ground=((60, 120, 50), 400))
    c, T, u = ctx.c, ctx.T, ctx.u
    with ctx.layer(0.5):
        for k in range(30):
            tree(c, -900 + k * 62, 220 + (k % 3) * 20, 0.35, T, seed=k + 50, col=(50, 110, 60))
    with ctx.layer(1.0):
        grow = smooth(clamp(u / 0.4)) if a("grow", True) else 1.0
        for row in range(4):
            for k in range(9):
                idx = row * 9 + k
                x = -560 + k * 140 + (row % 2) * 70
                y = 420 + row * 140
                fall = 0.0
                if a("chop") and idx % 3 == 0:
                    fall = smooth(clamp((u - 0.2 - (idx % 7) * 0.06) / 0.3))
                tree(c, x, y, (0.6 + row * 0.15) * grow, T, seed=idx, fall=fall)
        if a("counter"):
            n = a("counter") * smooth(clamp(u / 0.6))
            text(c, a("fmt", "{:,.0f}").format(n), 0, -190, 110, (255, 255, 255), 255 * smooth(u / 0.2), glow_col=(20, 80, 30))
            if a("unit"):
                text(c, a("unit"), 0, -105, 56, (255, 212, 0), 255 * smooth(u / 0.2))
        ctx.anchor("tree", 0, 200)
