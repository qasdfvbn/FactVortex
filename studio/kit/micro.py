"""Microscopic and molecular scenes (illustrative, always badged SIMPLIFIED DIAGRAM)."""
import math
import random

import skia

from . import bg, scene
from .base import P, blob, clamp, glow, lin, mix, rad, smooth, smooth_path, text


def hexring(c, x, y, r, rot, col, a=255, ox=True):
    pts = [(x + r * math.cos(rot + k * math.pi / 3), y + r * math.sin(rot + k * math.pi / 3)) for k in range(6)]
    p = skia.Path(); p.addPoly([skia.Point(*q) for q in pts], True)
    c.drawPath(p, P(col, a, stroke=r * 0.22))
    for q in pts:
        c.drawCircle(q[0], q[1], r * 0.2, P(mix(col, (255, 255, 255), 0.4), a))
    if ox:
        c.drawCircle(pts[0][0] + r * 0.5 * math.cos(rot), pts[0][1] + r * 0.5 * math.sin(rot), r * 0.26, P((235, 70, 60), a))


def water(c, x, y, r, rot, a=255, glow_=0.0):
    if glow_:
        c.drawCircle(x, y, r * 2.2, glow((90, 200, 255), r, 160 * glow_))
    for s in (-1, 1):
        hx, hy = x + r * 1.0 * math.cos(rot + s * 0.95), y + r * 1.0 * math.sin(rot + s * 0.95)
        c.drawLine(x, y, hx, hy, P((240, 240, 255), a, stroke=r * 0.35))
        c.drawCircle(hx, hy, r * 0.55, rad((hx - r * 0.2, hy - r * 0.2), r * 0.6, [(255, 255, 255, a), (190, 200, 220, a)]))
    c.drawCircle(x, y, r * 0.85, rad((x - r * 0.3, y - r * 0.3), r, [(255, 140, 130, a), (210, 40, 40, a)]))


class Field:
    def __init__(self, n, seed, area=(1300, 2100)):
        r = random.Random(seed)
        self.p = [(r.uniform(-0.5, 0.5) * area[0], r.uniform(-0.5, 0.5) * area[1], r.uniform(0, 6.28), r.uniform(0.6, 1.2)) for _ in range(n)]

    def pos(self, i, T, speed=6):
        x, y, ph, z = self.p[i]
        return x + 18 * math.sin(T * 0.3 * z + ph) + speed * T * z * math.cos(ph), y + 14 * math.cos(T * 0.25 * z + ph * 2), ph + T * 0.2 * z, z


_F = {}


def _field(k, n, seed):
    if k not in _F:
        _F[k] = Field(n, seed)
    return _F[k]


def honey_bg(ctx):
    c = ctx.c
    bg.fill_bg(c, (120, 60, 0), (60, 25, 0), mid=(170, 95, 10))
    with ctx.layer(0.3):
        c.drawCircle(0, -200, 1000, rad((0, -200), 1000, [(255, 200, 80, 120), (255, 160, 30, 0)]))


@scene("micro.honey_molecules")
def honey_molecules(ctx):
    """Packed sugar rings with only a few water molecules between them."""
    honey_bg(ctx)
    c, T, u = ctx.c, ctx.T, ctx.u
    f = _field("sugar", 90, 3)
    with ctx.layer(0.6):
        for i in range(0, 90, 2):
            x, y, rot, z = f.pos(i, T, 2)
            hexring(c, x * 1.2, y * 1.2, 30 * z, rot, (255, 200, 120), 90)
    with ctx.layer(1.0):
        for i in range(1, 90, 2):
            x, y, rot, z = f.pos(i, T, 3)
            hexring(c, x, y, 44 * z, rot, (255, 225, 150), 235)
        hl = smooth((u - 0.25) / 0.3)
        for k, (x, y) in enumerate([(-220, -120), (260, 160), (-60, 380), (150, -420)]):
            water(c, x + 10 * math.sin(T + k), y + 8 * math.cos(T * 1.3 + k), 26, T * 0.8 + k, 255, hl)
        hexring(c, -150 + 8 * math.sin(T * 0.7), 260 + 6 * math.cos(T * 0.6), 50, T * 0.2, (255, 235, 170), 255)
        ctx.anchor("sugar", -150 + 8 * math.sin(T * 0.7), 260 + 6 * math.cos(T * 0.6))
        ctx.anchor("water", -220 + 10 * math.sin(T), -120 + 8 * math.cos(T * 1.3))


def bacterium(c, x, y, L, rot, T, shrivel=0.0, a=255, col=(120, 220, 120)):
    c.save(); c.translate(x, y); c.rotate(math.degrees(rot))
    w = L * 0.32 * (1 - 0.45 * shrivel)
    Lx = L * (1 - 0.2 * shrivel)
    body = blob(0, 0, Lx / 2, w, 0.05 + 0.25 * shrivel, T * 2, n=20, seed=int(L))
    colr = mix(col, (90, 70, 30), shrivel)
    c.drawPath(body, rad((-Lx * 0.1, -w * 0.4), Lx, [(*mix(colr, (255, 255, 255), 0.4), a), (*colr, a), (*mix(colr, (0, 0, 0), 0.5), a)], [0, 0.5, 1]))
    c.drawPath(body, P(mix(colr, (255, 255, 255), 0.6), a * 0.6, stroke=3))
    for k in range(3):  # flagella
        pts = [(-Lx / 2 - j * 14, (k - 1) * w * 0.5 + 10 * math.sin(T * 12 * (1 - shrivel) - j * 0.8 + k)) for j in range(8)]
        c.drawPath(smooth_path(pts, False), P(colr, a * (1 - shrivel), stroke=3))
    c.restore()


@scene("micro.bacteria_dry")
def bacteria_dry(ctx):
    """Bacteria swim into honey; water is pulled out of them (osmosis) and they shrivel."""
    honey_bg(ctx)
    c, T, u = ctx.c, ctx.T, ctx.u
    f = _field("sugar2", 50, 5)
    with ctx.layer(0.6):
        for i in range(50):
            x, y, rot, z = f.pos(i, T, 2)
            hexring(c, x, y, 26 * z, rot, (255, 210, 130), 80, ox=False)
    with ctx.layer(1.0):
        r = random.Random(2)
        for k in range(5):
            y0 = -420 + k * 210 + r.uniform(-40, 40)
            start = r.uniform(0, 0.25)
            prog = clamp((u - start) / 0.5)
            x = -700 + 650 * smooth(prog) + r.uniform(-80, 80)
            sh = smooth((u - start - 0.35) / 0.4)
            bacterium(c, x, y0 + 12 * math.sin(T * 2 + k), 150, 0.1 * math.sin(T + k), T, sh)
            if 0.05 < sh < 0.98:
                for j in range(3):
                    ph = (T * 0.9 + j / 3 + k * 0.2) % 1
                    water(c, x + 60 + ph * 160, y0 - 30 + j * 30 - ph * 40, 13, T + j, 255 * (1 - ph))
            if k == 2:
                ctx.anchor("bact", x, y0)


@scene("micro.enzyme_peroxide")
def enzyme_peroxide(ctx):
    """Honeycomb + glucose oxidase enzyme turning glucose into H2O2 bubbles."""
    c, T, u = ctx.c, ctx.T, ctx.u
    honey_bg(ctx)
    with ctx.layer(0.5):
        for i in range(-6, 7):
            for j in range(-8, 9):
                x = i * 150 + (75 if j % 2 else 0)
                y = j * 130
                pts = [(x + 82 * math.cos(k * math.pi / 3 + math.pi / 6), y + 82 * math.sin(k * math.pi / 3 + math.pi / 6)) for k in range(6)]
                p = skia.Path(); p.addPoly([skia.Point(*q) for q in pts], True)
                c.drawPath(p, rad((x, y), 90, [(255, 190, 50, 120), (180, 100, 0, 160)]))
                c.drawPath(p, P((255, 220, 120), 160, stroke=8))
    with ctx.layer(1.0):
        # enzyme: a big folded protein blob with a pocket
        ex, ey = 0, -40
        c.drawPath(blob(ex, ey, 230, 190, 0.08, T, n=26, seed=3), rad((ex - 60, ey - 60), 300, [(160, 230, 255), (60, 140, 220), (20, 60, 140)], [0, 0.5, 1]))
        c.drawPath(blob(ex + 150, ey, 70, 60, 0.05, T, n=14, seed=8), P((30, 30, 60), 230))
        ctx.anchor("enzyme", ex - 80, ey - 120)
        for k in range(6):
            ph = (T * 0.45 + k / 6) % 1
            if ph < 0.5:  # glucose drifting into the pocket
                x = 520 - 370 * (ph / 0.5)
                hexring(c, x, ey - 40 + 60 * math.sin(k * 2), 34, T + k, (255, 230, 160), 255 * min(1, ph * 6))
            else:  # H2O2 bubbles out
                q = (ph - 0.5) / 0.5
                x, y = 160 + 60 * math.sin(k * 3) + q * 120, ey - 120 - q * 520
                c.drawCircle(x, y, 26 + 14 * q, glow((180, 240, 255), 12, 120 * (1 - q)))
                c.drawCircle(x, y, 22 + 10 * q, P((230, 250, 255), 220 * (1 - q), stroke=4))
                text(c, "H2O2", x, y + 10, 26, (255, 255, 255), 255 * (1 - q), name="Montserrat.ttf")
        ctx.anchor("bubble", 250, ey - 330)


@scene("micro.pigment")
def pigment(ctx):
    """Brine shrimp and algae carrying orange carotenoid pigment that flows into a feather."""
    c, T, u = ctx.c, ctx.T, ctx.u
    bg.fill_bg(c, (40, 90, 110), (15, 40, 60))
    with ctx.layer(0.6):
        r = random.Random(3)
        for k in range(26):  # algae cells
            x, y = r.uniform(-600, 600), r.uniform(-900, 900)
            x += 20 * math.sin(T * 0.5 + k)
            c.drawCircle(x, y, r.uniform(18, 34), rad((x - 6, y - 6), 40, [(255, 170, 80), (200, 90, 40)]))
    with ctx.layer(1.0):
        for k in range(3):  # brine shrimp
            x = -380 + k * 170 + 30 * math.sin(T + k)
            y = -260 + k * 140
            c.save(); c.translate(x, y); c.rotate(-20 + 10 * math.sin(T * 2 + k))
            for j in range(8):
                c.drawCircle(-j * 22, 0, 22 - j * 1.8, P((240, 110, 70), 230))
                c.drawLine(-j * 22, 0, -j * 22 - 6, 30 + 8 * math.sin(T * 9 + j), P((250, 150, 110), 200, stroke=4))
            c.drawCircle(14, -6, 7, P((20, 20, 20)))
            c.restore()
        # feather on the right, gradually turning pink as pigment arrives
        fill = smooth(clamp((u - 0.2) / 0.6))
        fx, fy = 300, 250
        col = mix((240, 240, 240), (255, 110, 150), fill)
        c.drawLine(fx - 60, fy + 260, fx + 40, fy - 300, P((240, 230, 230), 255, stroke=6))
        for j in range(22):
            t = j / 21
            px, py = fx - 60 + 100 * t, fy + 260 - 560 * t
            L = 160 * math.sin(math.pi * min(1, t * 1.1 + 0.05))
            for side in (-1, 1):
                c.drawLine(px, py, px + side * L, py - 40 + 5 * math.sin(T * 2 + j), P(col, 230, stroke=8))
        for k in range(14):  # pigment particles streaming into the feather
            ph = (T * 0.4 + k / 14) % 1
            x = -300 + (fx + 300) * ph
            y = -200 + (fy - 100 + 200) * ph + 60 * math.sin(ph * 6 + k)
            c.drawCircle(x, y, 9, glow((255, 120, 40), 6, 230))
        ctx.anchor("feather", fx + 60, fy - 200)
        ctx.anchor("shrimp", -380, -260)


@scene("micro.atoms_heat")
def atoms_heat(ctx):
    """Iron lattice: as heat rises, atoms jiggle harder and the lattice spacing grows."""
    c, T, u = ctx.c, ctx.T, ctx.u
    heat = smooth(clamp((u - 0.1) / 0.6))
    bg.fill_bg(c, mix((20, 25, 45), (70, 30, 20), heat), mix((10, 12, 25), (30, 10, 8), heat))
    with ctx.layer(1.0):
        gap = 150 * (1 + 0.18 * heat)
        amp = 4 + 22 * heat
        r = random.Random(1)
        for i in range(-4, 5):
            for j in range(-6, 7):
                ph = r.uniform(0, 6.28)
                x = i * gap + amp * math.sin(T * 13 + ph)
                y = j * gap + amp * math.cos(T * 11 + ph * 1.7)
                col = mix((170, 175, 190), (255, 150, 70), heat)
                c.drawCircle(x, y, 46, rad((x - 14, y - 14), 60, [mix(col, (255, 255, 255), 0.4), col, mix(col, (0, 0, 0), 0.4)], [0, 0.5, 1]))
                if heat > 0.3:
                    c.drawCircle(x, y, 60, glow((255, 120, 40), 18, 90 * heat))
        c.drawLine(-gap * 0.5, 0, gap * 0.5, 0, P((0, 229, 255), 255, stroke=6))
        ctx.anchor("gap", 0, -10)
        text(c, "Fe", 0, -gap * 3 - 70, 70, (255, 255, 255), 200)
