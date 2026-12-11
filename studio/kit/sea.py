"""Sea life: cartoon shark, sea otters, kelp; uses bg.ocean / bg.surface_sea."""
import math
import random

import numpy as np
import skia

from . import bg, scene
from .base import P, blob, clamp, eye, glow, lin, mix, rad, shadow, smooth, smooth_path, text


def shark(c, x, y, L, T, face=1, a=255, smile=True, seed=0, ancient=False):
    """Side-view stylised shark; body bends with a travelling wave."""
    c.save(); c.translate(x, y); c.scale(face, 1)
    n = 24
    top, bot = [], []
    col = (110, 130, 150) if not ancient else (120, 110, 90)
    for i in range(n + 1):
        s = i / n  # 0 nose .. 1 tail base
        xx = L * 0.5 - s * L
        yy = 0.05 * L * s ** 2 * math.sin(T * 5 - s * 4 + seed)
        h = max(L * 0.035, L * 0.13 * (math.sin(math.pi * min(1, s * 1.05 + 0.02)) ** 0.7))
        top.append((xx, yy - h))
        bot.append((xx, yy + h * 0.85))
    tail_y = 0.05 * L * math.sin(T * 5 - 4 + seed)
    body = skia.Path(); body.moveTo(L * 0.56, 0)
    for q in top:
        body.lineTo(*q)
    body.lineTo(-L * 0.68, tail_y - L * 0.22)   # upper caudal lobe
    body.lineTo(-L * 0.56, tail_y)
    body.lineTo(-L * 0.64, tail_y + L * 0.13)   # lower lobe
    for q in reversed(bot):
        body.lineTo(*q)
    body.close()
    c.drawPath(body, lin((0, -L * 0.13), (0, L * 0.13), [mix(col, (255, 255, 255), 0.15), col, (235, 240, 245)], [0, 0.55, 0.62]))
    # dorsal + pectoral fins
    dx = -L * 0.02
    fin = skia.Path(); fin.moveTo(dx + L * 0.08, -L * 0.11); fin.quadTo(dx - L * 0.02, -L * 0.3, dx - L * 0.1, -L * 0.32); fin.lineTo(dx - L * 0.1, -L * 0.1); fin.close()
    c.drawPath(fin, P(mix(col, (0, 0, 0), 0.1), a))
    sw = 8 * math.sin(T * 5 + seed)
    pec = skia.Path(); pec.moveTo(L * 0.18, L * 0.07); pec.lineTo(L * 0.02, L * 0.25 + sw); pec.lineTo(L * 0.06, L * 0.08); pec.close()
    c.drawPath(pec, P(mix(col, (0, 0, 0), 0.2), a))
    for k in range(4):  # gill slits
        gx = L * 0.25 - k * L * 0.03
        c.drawLine(gx, -L * 0.04, gx - L * 0.01, L * 0.05, P(mix(col, (0, 0, 0), 0.35), a, stroke=L * 0.008))
    eye(c, L * 0.38, -L * 0.035, L * 0.035, T, (0.6, 0.0), seed=seed, iris=(30, 40, 60))
    if smile:
        c.drawArc(skia.Rect(L * 0.3, -L * 0.02, L * 0.52, L * 0.08), 10, 120, False, P((60, 30, 40), a, stroke=L * 0.012))
        for k in range(5):
            tx = L * 0.33 + k * L * 0.03
            tri = skia.Path(); tri.moveTo(tx, L * 0.05 + k * 0.002 * L); tri.lineTo(tx + L * 0.012, L * 0.075); tri.lineTo(tx + L * 0.024, L * 0.05); tri.close()
            c.drawPath(tri, P((255, 255, 255), a))
    c.restore()


@scene("sea.shark")
def shark_scene(ctx):
    """Shark cruising past (args: x0, x1, y, L, depth, ancient, school)."""
    a = ctx.a
    bg.ocean(ctx, a("depth", 0.3), floor=a("floor", True))
    c, T, u = ctx.c, ctx.T, ctx.u
    with ctx.layer(1.0):
        x = a("x0", -300) + (a("x1", 300) - a("x0", -300)) * smooth(u)
        y = a("y", -80) + 20 * math.sin(T * 0.8)
        face = 1 if a("x1", 300) >= a("x0", -300) else -1
        shark(c, x, y, a("L", 760), T, face=face, ancient=a("ancient", False))
        ctx.anchor("shark", x + face * a("L", 760) * 0.3, y - a("L", 760) * 0.1)
    bg.ocean(ctx, a("depth", 0.3), fg=True)


@scene("sea.extinctions")
def extinctions(ctx):
    """Shark keeps swimming while five extinction events flash past (impact, ice, fire)."""
    c, T, u = ctx.c, ctx.T, ctx.u
    bg.ocean(ctx, 0.35, floor=False)
    n = 5
    k = min(n - 1, int(u * n * 0.999))
    ph = (u * n) % 1
    flash = max(0, 1 - ph * 3)
    cols = [(255, 120, 60), (150, 220, 255), (255, 80, 40), (255, 200, 120), (255, 140, 60)]
    with ctx.layer(0.3):
        if k == n - 1:  # the asteroid that ended the dinosaurs, seen from below the surface
            ax, ay = 300 - 500 * ph, -900 + 500 * ph
            c.drawCircle(ax, ay, 40, glow((255, 200, 120), 20, 255))
            c.drawLine(ax, ay, ax + 300, ay - 300, P((255, 200, 140), 160, stroke=20))
        c.drawRect(skia.Rect(-2000, -2000, 2000, 2000), P(cols[k], 200 * flash))
    with ctx.layer(1.0):
        shark(c, -40 + 30 * math.sin(T * 0.5), 60, 640, T)
        for j in range(n):
            on = j < k or (j == k and ph > 0.15)
            x = -360 + j * 180
            c.drawCircle(x, 480, 62, P((0, 0, 0), 150))
            c.drawCircle(x, 480, 62, P((255, 255, 255), 200 if on else 60, stroke=5))
            if on:
                text(c, str(j + 1), x, 512, 84, (255, 212, 0))
        ctx.anchor("count", -360 + k * 180, 420)


# ------------------------------------------------------------------ otters ---
def otter_back(c, x, y, s, T, face=1, asleep=True, paw=None, seed=0, a=255, kelp=False):
    """Sea otter floating on its back. paw: world point the front paw reaches to (hand-holding)."""
    col, cream = (115, 80, 55), (225, 205, 175)
    c.save(); c.translate(x, y + 6 * s * math.sin(T * 1.2 + seed)); c.scale(s * face, s)
    c.rotate(3 * math.sin(T * 0.9 + seed))
    c.drawOval(skia.Rect(-210, -60, 160, 60), rad((-20, -40), 260, [mix(col, (255, 255, 255), 0.2), col, mix(col, (0, 0, 0), 0.4)], [0, 0.5, 1]))
    c.drawOval(skia.Rect(-150, -60, 120, 0), P(mix(col, (255, 255, 255), 0.25), a * 0.7))
    tail = smooth_path([(-200, 0), (-290, -20 + 8 * math.sin(T * 2 + seed)), (-340, -40 + 12 * math.sin(T * 2 + seed))], False)
    c.drawPath(tail, P(col, a, stroke=34))
    for fx in (-180, -120):  # feet sticking up
        c.drawOval(skia.Rect(fx - 26, -98, fx + 26, -48), P(mix(col, (0, 0, 0), 0.25), a))
    # head (face up/forward)
    c.drawCircle(185, -40, 78, rad((170, -70), 110, [cream, mix(cream, col, 0.4)]))
    for ex in (138, 222):
        c.drawCircle(ex, -105, 18, P(mix(col, (0, 0, 0), 0.2), a))
    if asleep:
        for ex in (165, 215):
            c.drawArc(skia.Rect(ex - 14, -60, ex + 14, -38), 20, 140, False, P((40, 30, 25), a, stroke=5))
    else:
        eye(c, 165, -52, 13, T, (0.3, -0.3), seed=seed, iris=(30, 20, 15))
        eye(c, 215, -52, 13, T, (0.3, -0.3), seed=seed, iris=(30, 20, 15))
    c.drawOval(skia.Rect(178, -28, 206, -10), P((40, 30, 30), a))
    for k in (-1, 1):
        c.drawLine(192 + 10 * k, -16, 192 + 60 * k, -26 + 6 * k, P((255, 255, 255), a * 0.7, stroke=2))
    # front paws on chest (or reaching)
    if paw is None:
        c.drawCircle(60, -62, 26, P(mix(col, (0, 0, 0), 0.2), a))
        c.drawCircle(95, -66, 26, P(mix(col, (0, 0, 0), 0.2), a))
    c.restore()
    if paw is not None:
        sx, sy = x + face * 80 * s, y - 60 * s
        c.drawPath(smooth_path([(sx, sy), ((sx + paw[0]) / 2, min(sy, paw[1]) - 40 * s), paw], False), P(mix(col, (0, 0, 0), 0.2), a, stroke=30 * s))
        c.drawCircle(paw[0], paw[1], 24 * s, P(mix(col, (0, 0, 0), 0.25), a))
    if kelp:
        for k in range(3):
            xx = x - 120 * s + k * 110 * s
            c.drawPath(smooth_path([(xx - 40 * s, y - 70 * s), (xx, y + 40 * s), (xx + 40 * s, y - 70 * s)], False), P((70, 130, 50), a, stroke=18 * s))


@scene("sea.otters")
def otters(ctx):
    """Otters asleep on the surface. args: n (1..6), hold (hand-holding pair), drift (pull apart
    unless holding), kelp (wrap + anchored kelp underwater), raft (wide group)."""
    a = ctx.a
    bg.surface_sea(ctx, top=tuple(a("sky", (255, 160, 120))), bottom=tuple(a("sky2", (130, 110, 180))), level=120)
    c, T, u = ctx.c, ctx.T, ctx.u
    with ctx.layer(1.0):
        if a("kelp"):
            for k in range(-3, 4):
                x0 = k * 170
                pts = [(x0 + 30 * math.sin(T * 0.8 + j * 0.5 + k), 1100 - j * 140) for j in range(8)] + [(x0 * 0.3, 170)]
                c.drawPath(smooth_path(pts, False), P((60, 120, 50), 230, stroke=14))
                for j in range(1, 7):
                    q = pts[j]
                    c.drawOval(skia.Rect(q[0], q[1] - 18, q[0] + 70, q[1] + 18), P((80, 150, 60), 200))
        n = a("n", 2)
        if a("raft"):
            r = random.Random(4)
            for k in range(n):
                otter_back(c, -380 + (k % 4) * 260 + r.uniform(-30, 30), 40 + (k // 4) * 160 + r.uniform(-20, 20), 0.55, T, face=1 if k % 2 else -1, seed=k)
            ctx.anchor("raft", 0, -40)
        elif n == 1:
            otter_back(c, -20, 110, 1.3, T, asleep=not a("awake", False), kelp=a("kelp", False))
            ctx.anchor("otter", 200, 20)
        else:
            gap = 0
            if a("drift"):
                gap = 220 * smooth(u)
            y = 110
            ox1, ox2 = -230 - (0 if a("hold", True) else gap), 230 + (0 if a("hold", True) else gap)
            otter_back(c, ox1, y, 0.85, T, face=1, seed=1)
            otter_back(c, ox2, y + 20, 0.85, T, face=-1, seed=2, paw=None)
            if a("hold", True):
                mid = ((ox1 + ox2) / 2, y - 120 + 6 * math.sin(T))
                for sx in (ox1 + 80 * 0.85, ox2 - 80 * 0.85):
                    c.drawPath(smooth_path([(sx, y - 50), ((sx + mid[0]) / 2, y - 150), mid], False), P((95, 65, 45), 255, stroke=24))
                c.drawCircle(mid[0], mid[1], 26, P((90, 60, 42)))
                c.drawCircle(mid[0], mid[1] - 60, 26, glow((255, 120, 150), 14, 200 * (0.6 + 0.4 * math.sin(T * 3))))
                ctx.anchor("paws", mid[0], mid[1])
            else:
                for k in range(3):
                    ax = ox1 - 120 - k * 40
                    c.drawLine(ax, y + 160 + k * 30, ax - 80, y + 160 + k * 30, P((255, 255, 255), 120, stroke=5))
                    c.drawLine(ox2 + 120 + k * 40, y + 160 + k * 30, ox2 + 200 + k * 40, y + 160 + k * 30, P((255, 255, 255), 120, stroke=5))


@scene("sea.fur_macro")
def fur_macro(ctx):
    """Extreme close-up of dense otter fur; a square-inch frame fills with a counter."""
    c, T, u = ctx.c, ctx.T, ctx.u
    bg.fill_bg(c, (70, 45, 30), (30, 18, 10))
    with ctx.layer(1.0):
        r = random.Random(1)
        for k in range(900):
            x, y = r.uniform(-700, 700), r.uniform(-900, 900)
            L = r.uniform(60, 140)
            sway = 20 * math.sin(T * 1.3 + x * 0.01 + y * 0.004)
            col = mix((150, 105, 70), (230, 200, 160), r.random() * 0.6)
            c.drawLine(x, y, x + sway + L * 0.2, y - L, P(col, 200, stroke=3))
        f = smooth(u / 0.5)
        sq = 330
        c.drawRect(skia.Rect(-sq, -sq, sq, sq), P((0, 229, 255), 255 * f, stroke=8))
        c.drawRect(skia.Rect(-sq, -sq, sq, sq), P((0, 0, 0), 70 * f))
        n = int(1_000_000 * smooth(clamp((u - 0.1) / 0.7)))
        text(c, f"{n:,}", 0, 40, 130, (255, 255, 255), 255 * f, glow_col=(0, 229, 255))
        text(c, "HAIRS PER SQUARE INCH", 0, 120, 48, (255, 212, 0), 255 * f)
