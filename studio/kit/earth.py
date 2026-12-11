"""Earth science: mountains, tectonic plates, globe cutaways."""
import math
import random

import skia

from . import bg, scene
from .base import P, blob, clamp, glow, lin, mix, rad, smooth, smooth_path, text


def mountain(c, x, base, h, w, T, seed=1, snow=0.45, col=(110, 105, 120)):
    r = random.Random(seed)
    pts = [(x - w, base)]
    n = 14
    for k in range(1, n):
        t = k / n
        hh = h * (1 - abs(t - 0.5) * 2) ** 0.85 * r.uniform(0.85, 1.0)
        if k == n // 2:
            hh = h
        pts.append((x - w + 2 * w * t, base - hh))
    pts.append((x + w, base))
    p = skia.Path(); p.moveTo(*pts[0])
    for q in pts[1:]:
        p.lineTo(*q)
    p.close()
    c.drawPath(p, lin((x - w, 0), (x + w, 0), [mix(col, (255, 255, 255), 0.15), col, mix(col, (0, 0, 0), 0.45)], [0, 0.5, 0.52]))
    c.save(); c.clipPath(p, doAntiAlias=True)
    sl = base - h * (1 - snow)
    sp = skia.Path(); sp.moveTo(x - w, sl)
    for k in range(13):
        sp.lineTo(x - w + 2 * w * k / 12, sl + (30 if k % 2 else -10) + 10 * math.sin(k * 2.3))
    sp.lineTo(x + w, base - h * 2); sp.lineTo(x - w, base - h * 2); sp.close()
    c.drawPath(sp, lin((x - w, 0), (x + w, 0), [(255, 255, 255), (240, 245, 255), (170, 185, 210)], [0, 0.5, 0.52]))
    c.restore()
    return (x, base - h)


@scene("earth.everest")
def everest(ctx):
    """Himalaya range with Everest centre; args: grow (mm/yr ruler), survey (height readout), flag."""
    a = ctx.a
    bg.sky(ctx, (40, 100, 190), (180, 210, 240), sun=(-330, -650, (255, 250, 230)))
    c, T, u = ctx.c, ctx.T, ctx.u
    with ctx.layer(0.4):
        for k, (x, h) in enumerate(((-520, 520), (480, 600), (-180, 420), (300, 380))):
            mountain(c, x, 520, h, 380, T, seed=k + 5, col=(120, 125, 150), snow=0.5)
    with ctx.layer(1.0):
        g = a("grow", 0) * smooth(clamp((u - 0.2) / 0.6))
        peak = mountain(c, 0, 760, 940 + g, 640, T, seed=1)
        ctx.anchor("peak", *peak)
        for k in range(10):  # blowing summit snow plume
            ph = (T * 0.5 + k / 10) % 1
            c.drawCircle(peak[0] + 300 * ph, peak[1] + 10 - 40 * ph, 20 + 40 * ph, glow((255, 255, 255), 20, 120 * (1 - ph)))
        if a("grow"):
            x = peak[0] - 160
            c.drawLine(x, peak[1] + 120, x, peak[1] - 60 - g, P((255, 212, 0), 255, stroke=8))
            for k in range(6):
                c.drawLine(x - 18, peak[1] + 120 - k * 36, x + 18, peak[1] + 120 - k * 36, P((255, 212, 0), 255, stroke=5))
            for k in range(3):
                ph = (T * 0.8 + k / 3) % 1
                c.drawPath(smooth_path([(peak[0] - 20, peak[1] - 40 - ph * 80), (peak[0], peak[1] - 70 - ph * 80), (peak[0] + 20, peak[1] - 40 - ph * 80)], False), P((255, 212, 0), 255 * (1 - ph), stroke=8))
        if a("survey"):
            v = 8848.86 * smooth(clamp(u / 0.7))
            text(c, f"{v:,.2f} M", 0, 600, 120, (255, 255, 255), 255 * smooth(u / 0.2), glow_col=(0, 80, 160))
        if a("flag"):
            c.drawLine(peak[0], peak[1], peak[0], peak[1] - 120, P((80, 80, 90), 255, stroke=6))
            c.drawRect(skia.Rect(peak[0], peak[1] - 120, peak[0] + 90 + 6 * math.sin(T * 6), peak[1] - 70), P((255, 212, 0)))


@scene("earth.plates")
def plates(ctx):
    """Cutaway: the Indian plate pushes north into Asia; crust crumples into the Himalayas."""
    c, T, u = ctx.c, ctx.T, ctx.u
    bg.sky(ctx, (60, 120, 200), (200, 225, 245), clouds=False)
    push = smooth(clamp(u / 0.85)) * ctx.a("amount", 1.0) + ctx.a("start", 0.0)
    with ctx.layer(1.0):
        surf = 150
        c.drawRect(skia.Rect(-900, surf + 180, 900, 1600), lin((0, surf + 180), (0, 1200), [(200, 90, 40), (120, 30, 20)]))
        for k in range(6):  # mantle convection arrows
            y = surf + 380 + k * 90
            ph = (T * 0.3 + k / 6) % 1
            c.drawLine(-500 + ph * 300, y, -420 + ph * 300, y, P((255, 170, 100), 160, stroke=8))
        ix = -900 + 520 + 200 * push
        india = skia.Path(); india.moveTo(-900, surf); india.lineTo(ix, surf); india.lineTo(ix + 120, surf + 320); india.lineTo(-900, surf + 180); india.close()
        c.drawPath(india, lin((0, surf), (0, surf + 300), [(150, 120, 80), (110, 85, 60)]))
        text(c, "INDIA", -620 + 200 * push, surf + 110, 70, (255, 255, 255), 230)
        hh = 60 + 380 * push
        asia = [(ix - 10, surf)] + [(ix + 30 + k * 60, surf - hh * math.exp(-((k - 2.2) ** 2) / 3.2) * (0.85 + 0.15 * math.sin(k * 2.1))) for k in range(12)] + [(900, surf), (900, surf + 200), (ix + 100, surf + 200)]
        c.drawPath(smooth_path(asia), lin((0, surf - hh), (0, surf + 200), [(250, 250, 255), (170, 150, 120), (120, 100, 80)], [0, 0.25, 1]))
        text(c, "ASIA", 420, surf + 130, 70, (255, 255, 255), 230)
        for k in range(3):
            ph = (T * 0.8 + k / 3) % 1
            c.drawLine(-760 + ph * 120, surf - 120, -660 + ph * 120, surf - 120, P((255, 212, 0), 255 * (1 - ph), stroke=14))
            tri = skia.Path(); tri.moveTo(-650 + ph * 120, surf - 145); tri.lineTo(-610 + ph * 120, surf - 120); tri.lineTo(-650 + ph * 120, surf - 95); tri.close()
            c.drawPath(tri, P((255, 212, 0), 255 * (1 - ph)))
        ctx.anchor("himalaya", ix + 160, surf - hh)
        if ctx.a("years"):
            text(c, ctx.a("years"), 0, 640, 100, (255, 255, 255), 255 * smooth(u / 0.3), glow_col=(120, 60, 20))
