"""Everyday-world scenes: Great Wall from orbit, swimming sloth, bananas, stomach lining, silent space."""
import math
import random

import skia

from . import bg, scene
from .base import P, blob, clamp, ease_out, fill_bg, glow, lin, mix, rad, shadow, smooth, smooth_path, text


def stamp(c, s, x, y, T, u, at=0.3, col=(255, 60, 60), size=120):
    """Rubber-stamp word that slams in."""
    p = clamp((u - at) / 0.08)
    if p <= 0:
        return
    k = 1 + 1.5 * (1 - ease_out(p, 3))
    c.save(); c.translate(x, y); c.rotate(-12); c.scale(k, k)
    from .base import font
    w = font("Anton-Regular.ttf", size).measureText(s)
    c.drawRoundRect(skia.Rect(-w / 2 - 30, -size * 0.95, w / 2 + 30, size * 0.3), 16, 16, P(col, 255 * p, stroke=10))
    text(c, s, 0, 0, size, col, 255 * p)
    c.restore()


# ------------------------------------------------------------- Great Wall ---
def hills(c, T, base=200, col=(110, 140, 80), seed=0, amp=160, a=255):
    r = random.Random(seed)
    pts = [(-900 + k * 120, base - r.uniform(0.3, 1) * amp) for k in range(17)]
    p = smooth_path(pts, False)
    p.lineTo(1100, 1200); p.lineTo(-900, 1200); p.close()
    c.drawPath(p, lin((0, base - amp), (0, base + 600), [mix(col, (255, 255, 255), 0.15), col, mix(col, (0, 0, 0), 0.4)], a=a))
    return pts


def wall_path(c, pts, width=26, col=(150, 140, 120), camo=0.0, land=(110, 140, 80), a=255):
    cc = mix(col, land, camo)
    pp = smooth_path([(x, y + 10) for x, y in pts], False)
    c.drawPath(pp, P(mix(cc, (0, 0, 0), 0.3), a, stroke=width + 8))
    c.drawPath(pp, P(cc, a, stroke=width))
    for k, (x, y) in enumerate(pts[1:-1:2]):  # watchtowers
        c.drawRect(skia.Rect(x - width * 0.9, y + 10 - width * 1.6, x + width * 0.9, y + 10), P(mix(cc, (0, 0, 0), 0.1), a))
        c.drawRect(skia.Rect(x - width * 0.9, y + 10 - width * 1.6, x + width * 0.9, y + 10 - width * 1.4), P(mix(cc, (0, 0, 0), 0.4), a))


@scene("earth.wall")
def great_wall(ctx):
    """args: mode (scenic|long|width|camo), stamp (text)."""
    a = ctx.a
    c, T, u = ctx.c, ctx.T, ctx.u
    mode = a("mode", "scenic")
    bg.sky(ctx, (90, 150, 210), (220, 225, 210), sun=(320, -640, (255, 245, 220)), clouds=True)
    land = (110, 140, 80)
    with ctx.layer(0.4):
        hills(c, T, base=60, col=(120, 150, 150), seed=3, amp=200)
    with ctx.layer(1.0):
        if mode == "width":
            # close-up of the walkway with a person for scale
            c.drawRect(skia.Rect(-1800, 220, 1800, 1200), P(mix(land, (0, 0, 0), 0.2)))
            p = skia.Path(); p.moveTo(-60, -150); p.lineTo(60, -150); p.lineTo(420, 900); p.lineTo(-420, 900); p.close()
            c.drawPath(p, lin((0, -150), (0, 900), [(170, 160, 140), (130, 120, 100)]))
            for k in range(14):  # paving lines
                yy = -150 + (k / 13) ** 1.6 * 1050
                ww = 60 + (yy + 150) / 1050 * 360
                c.drawLine(-ww, yy, ww, yy, P((110, 100, 85), 140, stroke=2))
            for side in (-1, 1):  # crenellated parapets
                p2 = skia.Path(); p2.moveTo(side * 60, -150); p2.lineTo(side * 75, -200); p2.lineTo(side * 520, 900); p2.lineTo(side * 420, 900); p2.close()
                c.drawPath(p2, P((150, 140, 120)))
            e = smooth(clamp((u - 0.15) / 0.3))
            y = 520
            c.drawLine(-300 * e, y, 300 * e, y, P((255, 212, 0), 255, stroke=8))
            for xx in (-300, 300):
                c.drawLine(xx * e, y - 25, xx * e, y + 25, P((255, 212, 0), 255 * e, stroke=6))
            text(c, "~6 M WIDE", 0, y + 120, 100, (255, 255, 255), 255 * e, glow_col=(0, 0, 0))
            # tiny person for scale
            c.drawCircle(150, 300, 16, P((40, 40, 60))); c.drawRoundRect(skia.Rect(136, 318, 164, 380), 10, 10, P((200, 60, 60)))
            ctx.anchor("wall", 0, 100)
            return
        camo = smooth(clamp((u - 0.2) / 0.5)) if mode == "camo" else 0.0
        pts = hills(c, T, base=420, col=land, seed=7, amp=320)
        shift = -600 * u if mode == "long" else 0
        c.save(); c.translate(shift, 0)
        if mode == "long":
            ext = [(x + 1920, y) for x, y in pts]
            hills_ext = [(x + 1920, y) for x, y in pts]
            p = smooth_path(hills_ext, False); p.lineTo(3100, 1200); p.lineTo(1000, 1200); p.close()
            c.drawPath(p, P(land))
            wall_path(c, pts + ext, camo=camo, land=land)
        else:
            wall_path(c, pts, camo=camo, land=land)
        c.restore()
        ctx.anchor("wall", pts[8][0] + shift, pts[8][1] - 40)
        if mode == "long":
            km = 21196 * smooth(clamp(u / 0.8))
            text(c, f"{km:,.0f} KM", 0, 620, 110, (255, 255, 255), 255 * smooth(u / 0.2), glow_col=(0, 0, 0))
            text(c, "ALL SECTIONS (2012 SURVEY)", 0, 700, 44, (255, 230, 150), 255 * smooth(u / 0.3))
        if a("stamp"):
            stamp(c, a("stamp"), 0, 620, T, u, at=0.35)


@scene("earth.orbit_view")
def orbit_view(ctx):
    """Earth through a spacecraft window. args: search (magnifier + '?'), astronaut, night (city lights)."""
    a = ctx.a
    c, T, u = ctx.c, ctx.T, ctx.u
    night = a("night", False)
    fill_bg(c, (2, 3, 10), (5, 8, 20))
    from .space import planet
    with ctx.layer(0.35):
        r = random.Random(3)
        for k in range(90):
            c.drawCircle(r.uniform(-700, 700), r.uniform(-1000, 1000), r.uniform(1, 2.5), P((255, 255, 255), 150))
    with ctx.layer(0.6):
        if night:
            c.drawCircle(0, 900, 900, rad((0, 900), 950, [(10, 20, 50), (5, 10, 30), (60, 120, 255, 0)], [0, 0.94, 1]))
            c.drawCircle(0, 900, 930, P((80, 150, 255), 120, stroke=10))
            rr = random.Random(9)
            clusters = [(rr.uniform(-500, 500), rr.uniform(80, 700)) for _ in range(9)]
            for cx, cy in clusters:
                for j in range(40):
                    x, y = cx + rr.gauss(0, 45), cy + rr.gauss(0, 30)
                    fl = 0.7 + 0.3 * math.sin(T * 3 + j)
                    c.drawCircle(x, y, rr.uniform(1.5, 4), P((255, 210, 120), 230 * fl))
                c.drawCircle(cx, cy, 70, glow((255, 190, 90), 30, 90))
            ctx.anchor("city", clusters[0][0], clusters[0][1])
        else:
            planet(c, 0, 1000, 1000, T * 0.3, "earth", light=(-0.3, -0.8))
            ctx.anchor("earth", 0, 150)
    with ctx.layer(1.0):
        # window frame (rounded square porthole)
        fr = skia.Path(); fr.addRect(skia.Rect(-1200, -1600, 1200, 1600))
        hole = skia.Path(); hole.addRoundRect(skia.Rect(-470, -560, 470, 760), 160, 160)
        frame = skia.Op(fr, hole, skia.PathOp.kDifference_PathOp)
        c.drawPath(frame, lin((0, -900), (0, 900), [(70, 75, 85), (40, 42, 50), (25, 26, 32)]))
        c.drawRoundRect(skia.Rect(-470, -560, 470, 760), 160, 160, P((130, 135, 150), 255, stroke=14))
        for bx, by in ((-500, -600), (500, -600), (-500, 800), (500, 800)):
            c.drawCircle(bx * 0.97, by * 0.97, 14, P((120, 120, 130)))
        c.drawLine(-380, -500, -200, -540, P((255, 255, 255), 60, stroke=8))  # glass glint
        if a("search"):
            e = smooth(clamp((u - 0.1) / 0.3))
            mx, my = -120 + 220 * math.sin(T * 0.7), 300 + 80 * math.cos(T * 0.9)
            c.drawCircle(mx, my, 110, P((255, 255, 255), 230 * e, stroke=12))
            c.drawLine(mx + 78, my + 78, mx + 170, my + 170, P((255, 255, 255), 230 * e, stroke=20))
            text(c, "?", mx, my + 45, 130, (255, 212, 0), 255 * e)
        if a("astronaut"):
            # helmet silhouette at the window, from behind
            x0 = 260
            c.drawCircle(x0, 720, 190, rad((x0 - 50, 660), 220, [(240, 240, 245), (170, 170, 185)]))
            c.drawRoundRect(skia.Rect(x0 - 300, 820, x0 + 300, 1300), 120, 120, lin((0, 820), (0, 1300), [(235, 235, 240), (150, 150, 165)]))
            c.drawRect(skia.Rect(x0 - 90, 870, x0 - 20, 920), P((200, 40, 40)))
            ctx.anchor("astro", x0, 540)


# ------------------------------------------------------------------ sloth ---
@scene("animals.sloth")
def sloth_scene(ctx):
    """args: mode (hang|swim|dive|race), timer (dive: minutes counter to 40)."""
    a = ctx.a
    c, T, u = ctx.c, ctx.T, ctx.u
    from .animals import quadruped
    mode = a("mode", "swim")
    if mode == "hang":
        bg.sky(ctx, (60, 120, 90), (170, 210, 160), sun=(-300, -650, (255, 250, 220)), clouds=False)
        with ctx.layer(0.4):
            for k in range(6):
                c.drawCircle(-500 + k * 200, -700 + 60 * (k % 2), 220, glow((40, 110, 60), 40, 200))
        with ctx.layer(1.0):
            c.drawLine(-700, -260, 700, -300, P((90, 60, 35), 255, stroke=40))
            c.save(); c.translate(0, -120); c.rotate(180 + 3 * math.sin(T * 0.6)); c.scale(-1, 1)
            quadruped(c, 0, 0, 1.4, T * 0.4, sp="sloth", walk=0.0, gaze=(0.0, 0.3))
            c.restore()
            ctx.anchor("sloth", 120, -40)
        return
    if mode == "race":
        # split screen: top land (slow), bottom water (fast)
        with ctx.layer(1.0):
            fill_bg(c, (110, 170, 230), (30, 90, 140))
            c.drawRect(skia.Rect(-1800, -200, 1800, -20), P((120, 160, 80)))
            x1 = -380 + 200 * u
            quadruped(c, x1, -180, 0.8, T * 0.5, sp="sloth", walk=0.3)
            text(c, "LAND", -380, -420, 70, (255, 255, 255), 255)
            c.drawRect(skia.Rect(-1800, 40, 1800, 1000), lin((0, 40), (0, 1000), [(40, 140, 190), (10, 50, 90)]))
            x2 = -380 + 600 * u
            quadruped(c, x2, 230 + 8 * math.sin(T * 3), 0.8, T * 1.5, sp="sloth", walk=2.0)
            for k in range(6):
                c.drawLine(x2 - 200 - k * 40, 200 + k * 12, x2 - 150 - k * 40, 200 + k * 12, P((255, 255, 255), 120, stroke=4))
            text(c, "WATER  x3", -300, 620, 80, (255, 255, 255), 255 * smooth(u / 0.2), glow_col=(0, 120, 200))
            ctx.anchor("sloth", x2 + 120, 120)
        return
    if mode == "dive":
        bg.ocean(ctx, 0.2, floor=False)
        with ctx.layer(1.0):
            y = 40 + 20 * math.sin(T * 0.8)
            c.save(); c.translate(0, y); c.rotate(-6)
            quadruped(c, 0, 0, 1.3, T * 0.6, sp="sloth", walk=0.5, gaze=(0.5, 0.0))
            c.restore()
            for k in range(5):
                ph = (T * 0.15 + k / 5) % 1
                c.drawCircle(160 + 15 * math.sin(T + k), y - 150 - ph * 700, 8 + 6 * k % 3, P((220, 240, 255), 200 * (1 - ph), stroke=3))
            ctx.anchor("sloth", 150, y - 140)
            if a("timer"):
                m = 40 * smooth(clamp(u / 0.85))
                text(c, f"{int(m):02d}:{int((m % 1) * 60):02d}", 0, 600, 140, (255, 255, 255), 255, glow_col=(0, 150, 255))
                text(c, "MINUTES", 0, 680, 50, (0, 229, 255), 255)
        return
    # swim at the surface
    bg.surface_sea(ctx, top=(120, 190, 240), bottom=(210, 235, 250), water=(30, 120, 150), level=0, sun=(-300, -600))
    with ctx.layer(1.0):
        x = -200 + 300 * u
        quadruped(c, x, 40 + 10 * math.sin(T * 2), 1.2, T * 1.2, sp="sloth", walk=1.6)
        c.drawRect(skia.Rect(-1800, 40, 1800, 1100), lin((0, 40), (0, 900), [(40, 140, 170, 200), (10, 60, 90, 240)]))
        for k in range(8):
            ph = (T * 0.8 + k / 8) % 1
            c.drawArc(skia.Rect(x - 200 - 300 * ph, 20, x + 200 + 300 * ph, 70), 180, 180, False, P((255, 255, 255), 150 * (1 - ph), stroke=4))
        ctx.anchor("sloth", x + 150, -150)


# ----------------------------------------------------------------- banana ---
def banana(c, x, y, s, rot, T, a=255, glow_=0.0, peel=0.0):
    c.save(); c.translate(x, y); c.rotate(rot); c.scale(s, s)
    if glow_ > 0:
        c.drawCircle(0, 0, 230, glow((120, 255, 120), 50, 110 * glow_ * a / 255))
    outer = smooth_path([(-200, -40), (-80, 60), (80, 60), (200, -40), (215, -60), (80, 20), (-80, 20), (-205, -55)])
    c.drawPath(outer, lin((0, -60), (0, 60), [(255, 235, 90, a), (245, 200, 40, a), (190, 140, 20, a)]))
    c.drawLine(-80, 35, 80, 35, P((200, 150, 20), a * 0.5, stroke=3))
    c.drawPath(smooth_path([(195, -40), (230, -75), (215, -82)], False), P((90, 70, 30), a, stroke=12))
    c.drawCircle(-205, -50, 9, P((60, 40, 20), a))
    c.restore()


@scene("things.banana")
def banana_scene(ctx):
    """args: mode (hero|atom|pile|body|eat), meter (geiger needle)."""
    a = ctx.a
    c, T, u = ctx.c, ctx.T, ctx.u
    mode = a("mode", "hero")
    if mode == "atom":
        bg.studio(ctx, (15, 25, 20), accent=(120, 255, 120))
        with ctx.layer(1.0):
            r = random.Random(4)
            for k in range(40):
                x, y = r.uniform(-480, 480), r.uniform(-450, 550)
                hot = k == 17
                rr = 34 if not hot else 52
                c.drawCircle(x, y, rr, rad((x - 8, y - 8), rr * 1.3, [(200, 170, 255), (110, 70, 200)] if not hot else [(200, 255, 200), (60, 200, 90)]))
                text(c, "K" if not hot else "K-40", x, y + 12, 30 if not hot else 26, (255, 255, 255), 230)
                if hot:
                    ctx.anchor("k40", x, y - 50)
                    for j in range(3):
                        ph = (T * 0.7 + j / 3) % 1
                        c.drawCircle(x, y, 60 + 380 * ph, P((140, 255, 140), 200 * (1 - ph), stroke=5))
                    zx = x + 500 * ((T * 0.9) % 1); zy = y - 300 * ((T * 0.9) % 1)
                    c.drawCircle(zx, zy, 10, glow((200, 255, 200), 6, 255))
            text(c, "1 IN ~8,500 IS K-40", 0, 630, 64, (160, 255, 160), 255 * smooth(u / 0.3))
        return
    if mode == "body":
        bg.studio(ctx, (20, 20, 35), accent=(120, 255, 120))
        with ctx.layer(1.0):
            e = smooth(clamp(u / 0.5))
            c.drawCircle(0, -330, 110, glow((120, 255, 140), 30, 100 * e))
            c.drawCircle(0, -330, 95, P((70, 75, 100)))
            body = smooth_path([(-170, -200), (170, -200), (220, 250), (130, 260), (110, 650), (-110, 650), (-130, 260), (-220, 250)])
            c.drawPath(body, glow((120, 255, 140), 40, 90 * e))
            c.drawPath(body, P((70, 75, 100)))
            r = random.Random(2)
            for k in range(26):
                x, y = r.uniform(-150, 150), r.uniform(-180, 600)
                tw = 0.5 + 0.5 * math.sin(T * 4 + k * 1.7)
                c.drawCircle(x, y, 5, glow((160, 255, 170), 5, 255 * tw * e))
            ctx.anchor("you", 120, -400)
        return
    bg.warm(ctx)
    with ctx.layer(1.0):
        if mode == "pile":
            n = int(220 * smooth(clamp(u / 0.8)))
            r = random.Random(1)
            for k in range(n):
                x, y = r.uniform(-520, 520), 640 - (k / 220) ** 0.7 * 900 + r.uniform(-50, 50)
                banana(c, x, y, 0.45, r.uniform(-40, 40), T)
            m = 10 * smooth(clamp(u / 0.8))
            text(c, f"{m:,.1f} MILLION", 0, -280, 110, (255, 255, 255), 255 * smooth(u / 0.2), glow_col=(120, 60, 0))
            text(c, "BANANAS AT ONCE", 0, -190, 56, (255, 230, 150), 255 * smooth(u / 0.3))
            return
        g = 0.5 + 0.5 * math.sin(T * 3) if a("glow", True) else 0.0
        banana(c, 0, 0, 1.6, -10 + 4 * math.sin(T * 0.8), T, glow_=g * smooth(u / 0.3))
        ctx.anchor("banana", 120, -110)
        if a("meter"):
            cx, cy = 0, 520
            c.drawRoundRect(skia.Rect(cx - 240, cy - 160, cx + 240, cy + 70), 30, 30, P((40, 40, 45)))
            c.drawArc(skia.Rect(cx - 170, cy - 120, cx + 170, cy + 220), 200, 140, False, P((200, 200, 200), 255, stroke=6))
            c.drawArc(skia.Rect(cx - 170, cy - 120, cx + 170, cy + 220), 200, 22, False, P((90, 220, 90), 255, stroke=14))
            ang = math.radians(205 + 8 + 4 * math.sin(T * 9) * (1 if (T * 3) % 1 < 0.2 else 0.2))
            c.drawLine(cx, cy + 50, cx + math.cos(ang) * 160, cy + 50 + math.sin(ang) * 160, P((255, 70, 60), 255, stroke=6))
            text(c, "TINY", cx, cy + 40, 44, (150, 255, 150), 255)
        if mode == "eat":
            text(c, "SAFE TO EAT", 0, 560, 110, (255, 255, 255), 255 * smooth(clamp((u - 0.2) / 0.2)), glow_col=(0, 160, 60))


# ---------------------------------------------------------------- stomach ---
@scene("micro.stomach")
def stomach_scene(ctx):
    """args: mode (acid|mucus|renew|organ)."""
    a = ctx.a
    c, T, u = ctx.c, ctx.T, ctx.u
    mode = a("mode", "mucus")
    if mode == "organ":
        bg.studio(ctx, (40, 15, 25), accent=(255, 120, 140))
        with ctx.layer(1.0):
            br = 1 + 0.03 * math.sin(T * 1.5)
            pts = [(-150, -420), (-60, -460), (40, -380), (60, -200), (220, -120), (330, 60), (300, 260), (120, 330), (-120, 260), (-250, 60), (-200, -200)]
            p = smooth_path([(x * br, y * br) for x, y in pts])
            c.drawPath(p, rad((0, -100), 520, [(255, 170, 170), (220, 90, 110), (130, 40, 60)], [0, 0.6, 1]))
            for k in range(7):
                c.drawPath(smooth_path([(-180 + k * 60, -150 + k * 20), (-120 + k * 60, 0), (-160 + k * 60, 180)], False), P((170, 60, 80), 120, stroke=6))
            e = smooth(clamp((u - 0.2) / 0.4)) if a("renew", True) else 0.0
            c.drawPath(p, glow((120, 255, 200), 25, 160 * e * (0.6 + 0.4 * math.sin(T * 3))))
            text(c, "NEW LINING", 0, 560, 100, (255, 255, 255), 255 * e, glow_col=(0, 160, 120))
            ctx.anchor("stomach", 200, -200)
        return
    bg.studio(ctx, (30, 15, 20), accent=(255, 200, 80))
    with ctx.layer(1.0):
        # acid pool (top), mucus gel, cell lining (bottom)
        acid_y, mucus_y = -120 if mode != "acid" else 200, 160
        c.drawRect(skia.Rect(-1800, -1100, 1800, acid_y + 40), lin((0, -900), (0, acid_y), [(60, 70, 20), (150, 180, 40)]))
        r = random.Random(5)
        for k in range(40):
            ph = (T * 0.4 + r.random()) % 1
            x = r.uniform(-520, 520)
            c.drawCircle(x, acid_y - ph * 900, r.uniform(6, 16), P((220, 255, 120), 180 * (1 - ph), stroke=3))
        text(c, "ACID  pH 1-2", -250, acid_y - 60, 56, (230, 255, 140), 255, center=False) if mode != "acid" else None
        if mode == "acid":
            e = smooth(clamp((u - 0.1) / 0.7))
            # a nail slowly dissolving
            L = 520 * (1 - 0.45 * e)
            c.save(); c.translate(-L / 2, -220); c.rotate(-15)
            c.drawRoundRect(skia.Rect(0, -16, L, 16), 8, 8, lin((0, -16), (0, 16), [(220, 225, 235), (120, 125, 135)]))
            c.drawRect(skia.Rect(-30, -40, 0, 40), P((150, 155, 165)))
            for k in range(int(12 * e)):
                c.drawCircle(L - 20 + r.uniform(-10, 30), r.uniform(-30, 30), r.uniform(5, 12), P((240, 255, 180), 200, stroke=3))
            c.restore()
            ctx.anchor("nail", 0, -300)
            return
        wob = [(x, mucus_y - 230 + 18 * math.sin(T * 1.5 + x * 0.01)) for x in range(-700, 701, 70)]
        p = smooth_path(wob, False); p.lineTo(700, mucus_y + 40); p.lineTo(-700, mucus_y + 40); p.close()
        c.drawPath(p, lin((0, mucus_y - 250), (0, mucus_y), [(200, 230, 255, 200), (150, 200, 240, 230)]))
        text(c, "MUCUS SHIELD", 0, mucus_y - 70, 64, (20, 60, 100), 255)
        ctx.anchor("mucus", 200, mucus_y - 200)
        # cell lining
        n = 9
        cw = 1300 / n
        shift = (u * 1.5 * cw) if mode == "renew" else 0
        for k in range(-1, n + 1):
            x = -650 + k * cw + (shift % cw)
            age = ((k * 0.37 + (u * 1.5 if mode == "renew" else 0)) % 1)
            col = mix((255, 150, 170), (190, 110, 120), age if mode == "renew" else 0.2)
            c.drawRoundRect(skia.Rect(x + 6, mucus_y + 40, x + cw - 6, mucus_y + 380), 30, 30, rad((x + cw / 2 - 20, mucus_y + 120), cw, [mix(col, (255, 255, 255), 0.3), col]))
            c.drawCircle(x + cw / 2, mucus_y + 250, 26, P((140, 60, 100)))
            if mode == "renew" and age < 0.15:
                c.drawRoundRect(skia.Rect(x + 6, mucus_y + 40, x + cw - 6, mucus_y + 380), 30, 30, glow((150, 255, 200), 14, 200 * (1 - age / 0.15)))
        if mode == "renew":
            text(c, "REPLACED EVERY FEW DAYS", 0, 640, 60, (255, 255, 255), 255 * smooth(u / 0.3), glow_col=(0, 140, 100))
        ctx.anchor("cells", 250, mucus_y + 60)


# ------------------------------------------------------------ space sound ---
@scene("space.silence")
def silence(ctx):
    """args: mode (boom|air|vacuum|radio|movie|quiet)."""
    a = ctx.a
    c, T, u = ctx.c, ctx.T, ctx.u
    mode = a("mode", "boom")
    from .space import star
    if mode in ("air", "vacuum"):
        bg.studio(ctx, (15, 25, 45) if mode == "air" else (5, 5, 12))
        with ctx.layer(1.0):
            # speaker on the left, ear on the right, molecules in between
            c.drawRoundRect(skia.Rect(-500, -170, -360, 170), 20, 20, P((60, 60, 70)))
            c.drawCircle(-430, 0, 50 + 6 * math.sin(T * 20), P((30, 30, 35)))
            r = random.Random(3)
            n = 160 if mode == "air" else 0
            for k in range(n):
                x0, y0 = r.uniform(-330, 330), r.uniform(-330, 330)
                ph = T * 2.2 - (x0 + 330) / 120
                dx = 14 * math.sin(ph)
                dens = 0.5 + 0.5 * math.cos(ph)
                c.drawCircle(x0 + dx, y0, 9, P((120, 200, 255), 120 + 120 * dens))
            if mode == "air":
                for k in range(4):
                    ph = ((T * 0.6 + k / 4) % 1)
                    xx = -330 + 660 * ph
                    c.drawArc(skia.Rect(xx - 120, -200, xx + 120, 200), -50, 100, False, P((255, 255, 255), 160 * (1 - ph), stroke=5))
            else:
                text(c, "NO MOLECULES", 0, -10, 70, (150, 150, 170), 255 * smooth(u / 0.3))
                text(c, "NO SOUND", 0, 80, 90, (255, 90, 90), 255 * smooth(clamp((u - 0.2) / 0.2)))
            # ear
            c.drawPath(smooth_path([(400, -150), (480, -120), (500, 0), (450, 120), (390, 150), (420, 40), (400, -60)]), P((230, 180, 150)))
            ctx.anchor("ear", 440, -160)
        return
    bg.space(ctx)
    with ctx.layer(1.0):
        if mode == "boom":
            ex = smooth(clamp((u - 0.15) / 0.5))
            star(c, 0, -150, 120 + 260 * ex, T, col=(255, 200, 140), a=255 * (1 - 0.5 * ex))
            for k in range(4):
                RR = 200 + ex * (500 + k * 120)
                c.drawCircle(0, -150, RR, P((255, 200, 150), 160 * (1 - ex) * (1 - k * 0.2), stroke=10))
            # muted speaker icon
            c.drawRect(skia.Rect(-80, 480, -30, 560), P((255, 255, 255)))
            p = skia.Path(); p.moveTo(-30, 480); p.lineTo(30, 430); p.lineTo(30, 610); p.lineTo(-30, 560); p.close()
            c.drawPath(p, P((255, 255, 255)))
            c.drawLine(70, 470, 160, 580, P((255, 80, 80), 255, stroke=12)); c.drawLine(160, 470, 70, 580, P((255, 80, 80), 255, stroke=12))
            ctx.anchor("star", 120, -300)
        elif mode == "radio":
            from .history import astronaut
            astronaut(c, -280, 280, 1.0, T, plant=0.0)
            astronaut(c, 280, 280, 1.0, T + 1.3, plant=0.0)
            for k in range(5):
                ph = (T * 0.7 + k / 5) % 1
                xx = -200 + 400 * ph
                c.drawArc(skia.Rect(xx - 60, -40, xx + 60, 120), -40, 80, False, P((0, 229, 255), 220 * (1 - abs(ph - 0.5) * 2), stroke=6))
            text(c, "RADIO WAVES", 0, -200, 70, (0, 229, 255), 255 * smooth(u / 0.3))
            ctx.anchor("radio", 0, 0)
        elif mode == "movie":
            for side in (-1, 1):
                x = side * (300 - 40 * math.sin(T * 0.8))
                c.save(); c.translate(x, -50 + side * 120); c.scale(-side, 1)
                c.drawPath(smooth_path([(-120, 0), (0, -40), (120, 0), (0, 40)]), P((180, 190, 210)))
                c.drawPath(smooth_path([(-40, -30), (-110, -90), (-80, -10)]), P((120, 130, 150)))
                c.restore()
            for k in range(3):
                ph = (T * 1.5 + k / 3) % 1
                c.drawLine(-260 + 520 * ph, -80, -200 + 520 * ph, -40, P((255, 60, 60), 255, stroke=8))
            bx = 120
            boom = (T * 0.6) % 1
            c.drawCircle(bx, 120, 60 + 180 * boom, glow((255, 160, 60), 30, 255 * (1 - boom)))
            text(c, "BOOM!", bx, 140 + 0, 110, (255, 220, 120), 255 * (1 - boom))
            stamp(c, "FAKE", 0, 560, T, u, at=0.25)
        else:  # quiet universe
            for k in range(3):
                gx, gy = [(-250, -300), (220, 100), (-120, 400)][k]
                c.save(); c.translate(gx, gy); c.rotate(T * 3 + k * 40)
                for j in range(160):
                    rr = random.Random(j + k * 1000)
                    an, d = rr.uniform(0, 6.28), rr.uniform(0, 1) ** 2 * 180
                    c.drawCircle(math.cos(an + d / 60) * d, math.sin(an + d / 60) * d * 0.5, rr.uniform(1, 3), P((220, 220, 255), 200))
                c.drawCircle(0, 0, 30, glow((255, 230, 200), 20, 200))
                c.restore()
            text(c, "...", 0, 600, 140, (255, 255, 255), 200)
