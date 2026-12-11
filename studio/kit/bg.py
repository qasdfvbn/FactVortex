"""Animated backdrops shared by kit scenes. Each draws the full frame with parallax layers."""
import math
import random

import skia

from .base import Dust, P, blob, fill_bg, glow, lin, mix, rad, smooth_path

_DUST = {}


def _dust(key, **kw):
    if key not in _DUST:
        _DUST[key] = Dust(**kw)
    return _DUST[key]


def studio(ctx, col=(20, 30, 60), accent=(0, 229, 255), motes=True):
    """Dark graded studio: soft key pool of light, haze, floating bokeh."""
    c = ctx.c
    fill_bg(c, mix(col, (0, 0, 0), 0.55), mix(col, (0, 0, 0), 0.85), mid=col)
    with ctx.layer(0.3):
        c.drawCircle(0, -120, 900, rad((0, -120), 900, [(*mix(col, (255, 255, 255), 0.25), 150), (*col, 0)]))
        if motes:
            _dust(("studio", accent), n=26, seed=4, kind="bokeh", color=accent).draw(c, ctx.T, 0.8)
    with ctx.layer(0.7):
        if motes:
            _dust("smotes", n=70, seed=9, kind="dust").draw(c, ctx.T, 0.5)


def warm(ctx):
    studio(ctx, (90, 52, 14), (255, 190, 80))


def space(ctx, nebula=(90, 40, 160), nebula2=(20, 90, 170), stars=True):
    c = ctx.c
    fill_bg(c, (2, 3, 12), (6, 4, 18), mid=(4, 6, 22))
    with ctx.layer(0.15):
        T = ctx.T
        for k, (col, x, y, r) in enumerate([(nebula, -260, -380, 700), (nebula2, 320, 260, 760), (nebula, 120, 700, 520)]):
            c.drawPath(blob(x, y, r, r * 0.6, 0.25, T * 0.05, n=18, seed=k, rot=k),
                       rad((x, y), r, [(*col, 110), (*col, 40), (*col, 0)], [0, 0.5, 1]))
        if stars:
            _dust("stars_far", n=260, seed=1, kind="stars", area=(2600, 3400)).draw(c, T, 0.8, drift=(0, 0))
    with ctx.layer(0.45):
        if stars:
            _dust("stars_near", n=70, seed=2, kind="stars", area=(2200, 3000)).draw(c, ctx.T, 1.0, drift=(0, 0))


def sky(ctx, top=(40, 110, 200), bottom=(170, 215, 245), sun=None, clouds=True, ground=None, hills=None):
    c = ctx.c
    fill_bg(c, top, bottom)
    T = ctx.T
    with ctx.layer(0.1):
        if sun:
            x, y, col = sun
            c.drawCircle(x, y, 420, rad((x, y), 420, [(*col, 160), (*col, 0)]))
            c.drawCircle(x, y, 90, P(mix(col, (255, 255, 255), 0.6)))
    with ctx.layer(0.25):
        if clouds:
            r = random.Random(7)
            for k in range(6):
                x = ((r.uniform(-900, 900) + T * 12 * (1 + k % 3)) % 2400) - 1200
                y = r.uniform(-800, -150)
                s = r.uniform(0.7, 1.4)
                for j in range(5):
                    c.drawCircle(x + (j - 2) * 70 * s, y - (40 if j % 2 else 0) * s, (70 + 20 * (j % 2)) * s,
                                 P((255, 255, 255), 200))
    if hills:
        for i, (col, base, amp, par) in enumerate(hills):
            with ctx.layer(par):
                pts = [(-1400, 1400)] + [(-1400 + 2800 * k / 30, base - amp * (0.6 + 0.4 * math.sin(k * 0.7 + i * 2)) * math.sin(k * 0.35 + i))
                                         for k in range(31)] + [(1400, 1400)]
                c.drawPath(smooth_path(pts), lin((0, base - amp), (0, base + 600), [mix(col, (255, 255, 255), 0.1), mix(col, (0, 0, 0), 0.3)]))
    if ground:
        with ctx.layer(1.0):
            col, y = ground
            c.drawRect(skia.Rect(-2000, y, 2000, 3000), lin((0, y), (0, y + 900), [col, mix(col, (0, 0, 0), 0.5)]))


def meadow(ctx):
    sky(ctx, (70, 150, 230), (200, 230, 250), sun=(330, -620, (255, 230, 150)),
        hills=[((80, 150, 90), 380, 120, 0.3), ((60, 140, 60), 520, 90, 0.6)], ground=((70, 150, 50), 640))
    c = ctx.c
    with ctx.layer(1.0):
        r = random.Random(3)
        for k in range(26):
            x, y = r.uniform(-700, 700), r.uniform(650, 940)
            sw = 8 * math.sin(ctx.T * 1.5 + x * 0.01)
            c.drawLine(x, y, x + sw, y - 60, P((50, 120, 40), 255, stroke=5))
            col = [(255, 120, 160), (255, 220, 70), (250, 250, 255), (180, 120, 255)][k % 4]
            for j in range(5):
                a = j * 1.2566 + ctx.T * 0.2
                c.drawCircle(x + sw + 14 * math.cos(a), y - 60 + 14 * math.sin(a), 11, P(col))
            c.drawCircle(x + sw, y - 60, 8, P((255, 190, 40)))


def tomb(ctx, torch=(-330, -260)):
    """Torch-lit stone chamber with carved glyph bands and drifting dust in the light."""
    c = ctx.c
    T = ctx.T
    fl = 0.85 + 0.1 * math.sin(T * 13) + 0.05 * math.sin(T * 29 + 1)
    fill_bg(c, (22, 14, 8), (10, 6, 4), mid=(40, 26, 14))
    with ctx.layer(0.4):
        stone = (120, 88, 56)
        for row in range(-6, 7):
            y = row * 170
            off = 120 if row % 2 else 0
            for col in range(-5, 6):
                x = col * 260 + off
                c.drawRect(skia.Rect(x - 124, y - 80, x + 124, y + 80), P(mix(stone, (0, 0, 0), 0.25 + 0.1 * ((row * 7 + col * 3) % 3)), 255))
        r = random.Random(5)
        for band_y in (-560, 420):
            c.drawRect(skia.Rect(-1500, band_y - 70, 1500, band_y + 70), P((150, 110, 60)))
            for k in range(-14, 15):
                x = k * 95
                g = r.randrange(4)
                gc = P((70, 45, 25), 255, stroke=7)
                if g == 0:  # eye
                    c.drawOval(skia.Rect(x - 30, band_y - 18, x + 30, band_y + 12), gc)
                    c.drawCircle(x, band_y - 3, 9, P((70, 45, 25)))
                elif g == 1:  # ankh-ish
                    c.drawOval(skia.Rect(x - 14, band_y - 48, x + 14, band_y - 14), gc)
                    c.drawLine(x, band_y - 14, x, band_y + 44, gc)
                    c.drawLine(x - 24, band_y, x + 24, band_y, gc)
                elif g == 2:  # bird
                    c.drawLine(x - 28, band_y + 30, x + 10, band_y - 10, gc)
                    c.drawCircle(x + 16, band_y - 22, 12, gc)
                    c.drawLine(x - 10, band_y + 6, x + 22, band_y + 36, gc)
                else:  # wave
                    for j in range(3):
                        c.drawLine(x - 30, band_y - 24 + j * 22, x + 30, band_y - 24 + j * 22, gc)
    with ctx.layer(0.6):
        tx, ty = torch
        c.drawRect(skia.Rect(-3000, -3000, 3000, 3000), rad((tx, ty), 1100 * fl, [(255, 170, 70, 0), (0, 0, 0, 140)], [0.2, 1]))
        c.drawCircle(tx, ty, 520 * fl, rad((tx, ty), 520 * fl, [(255, 170, 70, 120), (255, 120, 40, 0)]))
        c.drawRect(skia.Rect(tx - 12, ty, tx + 12, ty + 160), P((70, 40, 20)))
        for k in range(3):
            h = 70 + 18 * math.sin(T * (9 + k * 3) + k)
            c.drawPath(blob(tx, ty - h * 0.4, 26 - k * 6, h * 0.6, 0.15, T * 8, n=14, seed=k),
                       glow([(255, 120, 30), (255, 190, 70), (255, 240, 200)][k], 6, 230))
        _dust("tomb", n=90, seed=12, kind="embers", color=(255, 200, 120), area=(1600, 2200)).draw(c, T, 0.5, drift=(6, -10))


_OCEAN = {}


def ocean(ctx, depth=0.3, floor=True, fg=False):
    """Reuses the documentary ocean (god rays, caustics, snow, kelp) under the kit camera."""
    from ..core import Camera
    from ..ocean import Ocean
    key = (ctx.W, ctx.H, floor)
    if key not in _OCEAN:
        _OCEAN[key] = (Ocean(ctx.W, ctx.H, seed=3, kelp=floor), Camera(ctx.W, ctx.H))
    oc, cam = _OCEAN[key]
    cam.set(*ctx.cam)
    if fg:
        oc.foreground(ctx.c, cam, ctx.T, depth)
    else:
        oc.backdrop(ctx.c, cam, ctx.T, depth, show_floor=floor)


def surface_sea(ctx, top=(255, 170, 110), bottom=(120, 90, 160), water=(30, 90, 130), level=0, sun=(-250, -500)):
    """Sky + sun over a gently rolling sea surface at y=level; underwater below."""
    c, T = ctx.c, ctx.T
    fill_bg(c, top, bottom)
    with ctx.layer(0.15):
        x, y = sun
        c.drawCircle(x, y, 500, rad((x, y), 500, [(255, 230, 180, 170), (255, 200, 150, 0)]))
        c.drawCircle(x, y, 95, P((255, 245, 220)))
    with ctx.layer(0.5):
        pts = [(-1500, level + 40)] + [(-1500 + 3000 * k / 60, level + 10 * math.sin(k * 0.6 + T * 1.2)) for k in range(61)] + [(1500, 2500), (-1500, 2500)]
        c.drawPath(smooth_path(pts[1:-2], False), P((255, 255, 255), 0))
        p = skia.Path(); p.moveTo(-1500, 2500)
        for q in pts[1:-2]:
            p.lineTo(*q)
        p.lineTo(1500, 2500); p.close()
        c.drawPath(p, lin((0, level), (0, level + 900), [mix(water, (255, 255, 255), 0.2), water, mix(water, (0, 0, 0), 0.6)]))
        for k in range(6):  # light shafts under the surface
            sx0 = -500 + k * 200 + 40 * math.sin(T * 0.3 + k)
            sh = skia.Path(); sh.moveTo(sx0, level + 20); sh.lineTo(sx0 + 90, level + 20); sh.lineTo(sx0 + 260, level + 1300); sh.lineTo(sx0 + 80, level + 1300); sh.close()
            c.drawPath(sh, lin((0, level), (0, level + 1300), [(255, 255, 255, 22), (255, 255, 255, 0)]))
        for k in range(14):  # sun glints
            gx = x + ((k * 97 + T * 40) % 600) - 300
            c.drawLine(gx, level + 20 + k * 9, gx + 50, level + 20 + k * 9, P((255, 240, 200), 140 * (0.5 + 0.5 * math.sin(T * 3 + k)), stroke=4))
