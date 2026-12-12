"""Koala, goldfish, Earth's motion, elephant rumbles, jellyfish."""
import math
import random

import skia

from . import bg, scene
from .base import P, blob, clamp, ease_out, fill_bg, glow, lin, mix, rad, shadow, smooth, smooth_path, text


def zzz(c, x, y, T, a=255):
    for k in range(3):
        ph = (T * 0.4 + k / 3) % 1
        text(c, "z", x + 40 * ph + k * 10, y - 160 * ph, 50 + 40 * ph, (255, 255, 255), a * (1 - ph))


def euca_leaf(c, x, y, s, rot, T, a=255, col=(120, 160, 140)):
    c.save(); c.translate(x, y); c.rotate(rot + 4 * math.sin(T + x)); c.scale(s, s)
    p = smooth_path([(0, 0), (60, -30), (200, -20), (300, 10), (200, 30), (60, 25)])
    c.drawPath(p, lin((0, -30), (0, 30), [mix(col, (255, 255, 255), 0.25), col, mix(col, (0, 0, 0), 0.3)], a=a))
    c.drawLine(0, 0, 290, 8, P(mix(col, (255, 255, 230), 0.4), a, stroke=3))
    c.restore()


def meter(c, x, y, w, frac, col, label, a=255):
    text(c, label, x, y - 20, 50, (255, 255, 255), a, center=False)
    c.drawRoundRect(skia.Rect(x, y, x + w, y + 46), 23, 23, P((255, 255, 255), 50 * a / 255))
    c.drawRoundRect(skia.Rect(x, y, x + max(46, w * frac), y + 46), 23, 23, P(col, a))


# ------------------------------------------------------------------ koala ---
@scene("animals.koala")
def koala_scene(ctx):
    """args: mode (sleep|eat|leaf|gut|champ)."""
    a = ctx.a
    c, T, u = ctx.c, ctx.T, ctx.u
    from .animals import quadruped
    mode = a("mode", "sleep")
    if mode == "leaf":
        bg.studio(ctx, (25, 45, 40), accent=(150, 230, 180))
        with ctx.layer(1.0):
            euca_leaf(c, -330, -150, 2.2, -10, T)
            e = smooth(clamp((u - 0.1) / 0.5))
            meter(c, -400, 300, 800, 0.15 * e + 0.02, (255, 120, 80), "NUTRIENTS", 255 * smooth(u / 0.2))
            if a("toxic", True):
                meter(c, -400, 470, 800, 0.55 * e + 0.02, (170, 90, 255), "TOUGH + TOXIC", 255 * smooth(clamp((u - 0.2) / 0.2)))
            ctx.anchor("leaf", 0, -200)
        return
    bg.sky(ctx, (70, 140, 200), (200, 225, 215), sun=(-330, -650, (255, 245, 220)), clouds=True)
    with ctx.layer(0.5):
        for k in range(8):
            euca_leaf(c, -600 + k * 170, -420 + 60 * (k % 3), 1.0, 160 + k * 25, T, a=200)
    with ctx.layer(1.0):
        # trunk + branch
        c.drawRect(skia.Rect(-520, -1000, -380, 1000), lin((-520, 0), (-380, 0), [(110, 100, 90), (160, 150, 135), (100, 90, 80)]))
        c.drawPath(smooth_path([(-400, 260), (0, 230), (500, 180)], False), P((140, 125, 110), 255, stroke=50))
        sleep = mode in ("sleep", "champ", "gut")
        head = quadruped(c, 0, 40, 1.15, T * (0.5 if sleep else 1), sp="koala", sleep=sleep, mouth=0.6 + 0.3 * math.sin(T * 6) if mode == "eat" else 0.3)
        ctx.anchor("koala", head[0], head[1] - 140)
        if sleep:
            zzz(c, head[0] + 60, head[1] - 140, T)
        if mode == "eat":
            for k in range(4):
                euca_leaf(c, head[0] + 90, head[1] + 20, 0.8, -60 + k * 20, T)
        if mode == "gut":
            e = smooth(clamp(u / 0.8))
            bx, by = -150, 520
            c.drawRoundRect(skia.Rect(bx, by, bx + 300, by + 130), 20, 20, P((255, 255, 255), 255, stroke=10))
            c.drawRect(skia.Rect(bx + 300, by + 40, bx + 325, by + 90), P((255, 255, 255)))
            lvl = 1 - 0.75 * e
            col = mix((255, 70, 70), (90, 230, 110), lvl)
            c.drawRoundRect(skia.Rect(bx + 15, by + 15, bx + 15 + 270 * lvl, by + 115), 10, 10, P(col))
            text(c, "DIGESTING...", 0, by + 210, 56, (255, 255, 255), 255)
        if mode == "champ":
            e = ease_out(clamp((u - 0.15) / 0.3), 3)
            c.save(); c.translate(0, 560); c.scale(e, e)
            c.drawPath(smooth_path([(-110, -150), (110, -150), (80, -10), (0, 40), (-80, -10)]), lin((0, -150), (0, 40), [(255, 230, 120), (210, 160, 30)]))
            for sx in (-1, 1):
                c.drawArc(skia.Rect(sx * 110 - 50, -140, sx * 110 + 50, -50), 90 if sx > 0 else -90, 180 * sx, False, P((230, 180, 40), 255, stroke=14))
            c.drawRect(skia.Rect(-25, 30, 25, 90), P((210, 160, 30))); c.drawRect(skia.Rect(-90, 90, 90, 130), P((140, 100, 40)))
            text(c, "20 H", 0, -55, 64, (120, 80, 0), 255)
            c.restore()


# --------------------------------------------------------------- goldfish ---
def goldfish(c, x, y, s, T, face=1, a=255):
    c.save(); c.translate(x, y); c.scale(s * face, s)
    sw = math.sin(T * 5)
    col = (255, 140, 40)
    tail = skia.Path(); tail.moveTo(-70, 0); tail.cubicTo(-150, -80 + sw * 20, -190, -40, -160, 0); tail.cubicTo(-190, 40, -150, 80 + sw * 20, -70, 0)
    c.drawPath(tail, P(mix(col, (255, 220, 160), 0.4), a * 0.85))
    c.drawPath(blob(0, 0, 90, 58, 0.02, T, n=22), rad((20, -25), 110, [(255, 210, 120, a), (*col, a), (200, 80, 20, a)], [0, 0.5, 1]))
    c.drawPath(smooth_path([(-10, -50), (30, -95 + sw * 6), (50, -45)]), P(mix(col, (255, 220, 160), 0.4), a * 0.85))
    c.drawCircle(52, -14, 15, P((255, 255, 255), a)); c.drawCircle(56, -14, 8, P((20, 20, 30), a))
    c.drawArc(skia.Rect(70, 5, 90, 20), 90, 120, False, P((150, 60, 20), a, stroke=3))
    c.restore()


@scene("sea.goldfish")
def goldfish_scene(ctx):
    """args: mode (bowl|months|lever|maze|bell|face), stamp."""
    a = ctx.a
    c, T, u = ctx.c, ctx.T, ctx.u
    mode = a("mode", "bowl")
    fill_bg(c, (40, 70, 110), (15, 25, 45))
    with ctx.layer(1.0):
        # bowl
        R, cy = 380, 0
        c.drawCircle(0, cy, R, rad((-120, cy - 150), R * 1.3, [(150, 210, 240, 90), (60, 140, 200, 60)]))
        c.drawCircle(0, cy, R, P((220, 240, 255), 160, stroke=8))
        c.drawRect(skia.Rect(-R * 0.8, cy + R * 0.85, R * 0.8, cy + R * 1.05), P((30, 40, 60)))
        for k in range(6):
            c.drawCircle(-200 + k * 80, cy + R * 0.75, 30, P([(220, 120, 80), (240, 220, 120), (120, 200, 140)][k % 3]))
        if mode == "maze":
            for x0, y0, x1, y1 in ((-250, -120, 100, -120), (-100, 0, 260, 0), (-250, 120, 100, 120), (100, -120, 100, -40)):
                c.drawLine(x0, y0, x1, y1, P((120, 230, 255), 220, stroke=14))
            path = [(-260, -200), (200, -200), (200, -60), (-200, -60), (-200, 60), (220, 60), (220, 180)]
            seg = u * (len(path) - 1)
            i = min(int(seg), len(path) - 2); f = seg - i
            fx = path[i][0] + (path[i + 1][0] - path[i][0]) * f
            fy = path[i][1] + (path[i + 1][1] - path[i][1]) * f
            goldfish(c, fx, fy, 0.55, T, face=1 if path[i + 1][0] >= path[i][0] else -1)
            c.drawCircle(220, 220, 18, P((180, 120, 60)))
            ctx.anchor("fish", fx, fy - 60)
            return
        fx = 140 * math.sin(T * 0.6)
        fy = -30 + 30 * math.sin(T * 0.9)
        face = 1 if math.cos(T * 0.6) > 0 else -1
        if mode == "lever":
            c.drawRect(skia.Rect(150, -380, 180, -120), P((200, 200, 210)))
            press = (T * 0.5) % 1 < 0.3
            c.drawCircle(165, -120 + (15 if press else 0), 30, P((255, 80, 80)))
            fx, fy, face = 60 + (40 if press else 0), -120, 1
            for k in range(5):
                ph = ((T * 0.5) % 1)
                c.drawCircle(-60 + k * 30, -330 + ph * 400, 10, P((180, 120, 60), 255 * (1 - ph)))
        if mode == "bell":
            ring = (T * 0.7) % 1
            bx, by = -330, -300
            c.drawPath(smooth_path([(bx - 60, by + 50), (bx - 45, by - 30), (bx, by - 60), (bx + 45, by - 30), (bx + 60, by + 50)]), P((255, 200, 60)))
            for k in range(3):
                rr = 60 + ring * 200 + k * 40
                c.drawArc(skia.Rect(bx - rr, by - rr, bx + rr, by + rr), -10, 80, False, P((255, 255, 255), 200 * (1 - ring), stroke=5))
            fx, fy, face = -80, -200 + 30 * math.sin(T * 2), -1
        if mode == "face":
            px = 560 - 160 * smooth(clamp(u / 0.4))
            c.drawCircle(px, -80, 230, rad((px - 60, -150), 260, [(250, 210, 180), (210, 160, 130)]))
            c.drawCircle(px - 90, -120, 18, P((40, 30, 30)))
            c.drawArc(skia.Rect(px - 150, -60, px - 40, 20), 30, 110, False, P((120, 60, 50), 255, stroke=8))
            fx, fy, face = 190, -100, 1
            if u > 0.4:
                from .sea import heart_shape
                heart_shape(c, 190, -230 - 30 * ((T * 0.8) % 1), 30, (255, 80, 110), 255 * (1 - (T * 0.8) % 1))
        goldfish(c, fx, fy, 0.9, T, face=face)
        ctx.anchor("fish", fx, fy - 80)
        if mode == "months":
            e = smooth(clamp(u / 0.8))
            m = int(1 + 4 * e)
            c.drawRoundRect(skia.Rect(-170, 470, 170, 720), 20, 20, P((255, 255, 255)))
            c.drawRect(skia.Rect(-170, 470, 170, 540), P((230, 60, 60)))
            text(c, f"{m} MONTH" + ("S" if m > 1 else ""), 0, 660, 70, (30, 30, 40), 255)
        if a("stamp"):
            from .world import stamp
            stamp(c, a("stamp"), 0, 600, T, u, at=0.35)


# ------------------------------------------------------------ Earth speed ---
@scene("space.earth_orbit")
def earth_orbit(ctx):
    """args: mode (orbit|spin|galaxy), readout (format with {n}), to."""
    a = ctx.a
    c, T, u = ctx.c, ctx.T, ctx.u
    from .space import planet, star
    mode = a("mode", "orbit")
    bg.space(ctx)
    with ctx.layer(1.0):
        if mode == "orbit":
            star(c, 0, -120, 120, T, col=(255, 190, 80))
            c.drawOval(skia.Rect(-430, -330, 430, 90), P((255, 255, 255), 50, stroke=3))
            th = T * 0.5
            ex, ey = math.cos(th) * 430, -120 + math.sin(th) * 210
            for k in range(14):  # motion trail
                t2 = th - k * 0.05
                c.drawCircle(math.cos(t2) * 430, -120 + math.sin(t2) * 210, 40 - k * 2, P((120, 180, 255), 120 * (1 - k / 14)))
            planet(c, ex, ey, 50, T, "earth")
            ctx.anchor("earth", ex, ey - 60)
        elif mode == "spin":
            planet(c, 0, -60, 340, T, "earth", spin=0.6)
            c.drawLine(-340, -60, 340, -60, P((255, 212, 0), 200, stroke=4))
            ph = (T * 0.3) % 1
            mx = -340 + 680 * ph
            c.drawCircle(mx, -60, 14, glow((255, 230, 120), 6, 255 * math.sin(math.pi * ph)))
            ctx.anchor("equator", 250, -60)
        else:  # galaxy: our Sun riding around the galactic centre
            c.save(); c.translate(0, -80); c.scale(1, 0.5)
            r = random.Random(4)
            for j in range(900):
                arm = j % 2
                d = r.uniform(30, 480)
                an = arm * math.pi + d / 110 + T * 0.05 + r.gauss(0, 0.25)
                c.drawCircle(math.cos(an) * d, math.sin(an) * d, r.uniform(1, 3), P((210, 200, 255), 200))
            c.drawCircle(0, 0, 90, glow((255, 230, 200), 40, 220))
            an = 2.2 + T * 0.12
            sx, sy = math.cos(an) * 330, math.sin(an) * 330
            c.drawCircle(sx, sy, 22, glow((255, 220, 100), 10, 255))
            c.restore()
            ctx.anchor("sun", sx, -80 + sy * 0.5 - 20)
        if a("readout"):
            n = a("to", 107000) * smooth(clamp(u / 0.7))
            text(c, a("readout").format(n=n), 0, 600, 110, (255, 255, 255), 255 * smooth(u / 0.2), glow_col=(0, 150, 255))


# --------------------------------------------------------- elephant rumble ---
@scene("animals.elephant_rumble")
def elephant_rumble(ctx):
    """args: mode (rumble|far|foot|storm)."""
    a = ctx.a
    c, T, u = ctx.c, ctx.T, ctx.u
    from .animals import quadruped
    mode = a("mode", "rumble")
    bg.sky(ctx, (230, 160, 90), (250, 210, 150), sun=(260, -560, (255, 240, 200)), clouds=False)
    ground = 180
    with ctx.layer(1.0):
        # ground cross-section
        c.drawRect(skia.Rect(-1800, ground, 1800, 1200), lin((0, ground), (0, 1100), [(170, 120, 70), (110, 70, 40), (70, 45, 30)]))
        c.drawRect(skia.Rect(-1800, ground - 10, 1800, ground + 14), P((190, 160, 90)))

        def waves(x0, n=4, col=(255, 230, 120), spd=0.5, reach=900):
            for k in range(n):
                ph = (T * spd + k / n) % 1
                rr = 40 + reach * ph
                c.drawArc(skia.Rect(x0 - rr, ground - rr * 0.35, x0 + rr, ground + rr * 0.35), 0, 180, False, P(col, 230 * (1 - ph), stroke=6))
        if mode == "foot":
            c.drawRoundRect(skia.Rect(-300, -700, 300, ground + 5), 120, 120, lin((-300, 0), (300, 0), [(130, 130, 140), (170, 170, 180), (120, 120, 130)]))
            for k in range(5):
                c.drawOval(skia.Rect(-260 + k * 110, ground - 60, -200 + k * 110, ground + 5), P((220, 215, 200)))
            r = random.Random(6)
            for k in range(14):
                x, y = r.uniform(-230, 230), r.uniform(ground - 220, ground - 40)
                c.drawCircle(x, y, 14, glow((255, 220, 120), 8, 160 + 90 * math.sin(T * 5 + k)))
            waves(600, spd=0.6, reach=700)
            ctx.anchor("sensors", 150, ground - 150)
            return
        if mode == "storm":
            from .nature import draw_bolt
            c.drawCircle(300, -300, 200, glow((70, 70, 90), 60, 230))
            if (T * 0.7) % 1 < 0.12:
                draw_bolt(c, int(T), 300, -250, 340, ground, a=255, width=8)
            waves(340, spd=0.35, reach=1100, col=(200, 220, 255))
            quadruped(c, -180, ground - 217, 0.9, T, sp="elephant", face=1, look=-6)
            ctx.anchor("storm", 420, -400)
            return
        x1 = -160 if mode == "rumble" else -330
        sc = 0.9 if mode == "rumble" else 0.55
        quadruped(c, x1, ground - 241 * sc, sc, T, sp="elephant", face=1, mouth=0.6)
        waves(x1 + 60)
        ctx.anchor("elephant", x1 + 120, -260)
        if mode == "far":
            quadruped(c, 370, ground - 133, 0.55, T + 2, sp="elephant", face=-1, look=8)
            e = smooth(clamp((u - 0.3) / 0.3))
            c.drawCircle(400, ground - 330, 50, glow((255, 230, 120), 20, 200 * e * (0.6 + 0.4 * math.sin(T * 6))))
            c.drawLine(-380, 600, 380, 600, P((255, 255, 255), 230, stroke=6))
            text(c, "KILOMETERS", 0, 700, 80, (255, 255, 255), 255, glow_col=(80, 40, 0))


# -------------------------------------------------------------- jellyfish ---
def jellyfish(c, x, y, s, T, a=255, nerves=0.0, eyes=0.0, col=(190, 140, 255)):
    c.save(); c.translate(x, y); c.scale(s, s)
    pulse = 0.5 + 0.5 * math.sin(T * 2.4)
    w, h = 200 * (1 - 0.15 * pulse), 150 * (1 + 0.1 * pulse)
    for k in range(9):  # tentacles
        tx = -w * 0.8 + k * w * 0.2
        pts = [(tx + 25 * math.sin(T * 1.5 + j * 0.7 + k) * j / 6, 20 + j * 70) for j in range(8)]
        c.drawPath(smooth_path(pts, False), P(mix(col, (255, 255, 255), 0.4), a * 0.6, stroke=4))
    for k in range(4):  # oral arms
        tx = -40 + k * 27
        pts = [(tx + 30 * math.sin(T + j * 0.5 + k) * j / 5, 10 + j * 50) for j in range(6)]
        c.drawPath(smooth_path(pts, False), P(mix(col, (255, 120, 200), 0.3), a * 0.7, stroke=14))
    bell = skia.Path(); bell.moveTo(-w, 20)
    bell.cubicTo(-w, -h * 1.2, w, -h * 1.2, w, 20)
    for k in range(8, -1, -1):
        bell.lineTo(-w + 2 * w * k / 8, 20 + (12 if k % 2 else 0))
    bell.close()
    c.drawPath(bell, glow(col, 30, 90 * a / 255))
    c.drawPath(bell, rad((-40, -h * 0.6), w * 1.5, [(*mix(col, (255, 255, 255), 0.6), int(a * 0.85)), (*col, int(a * 0.55)), (*mix(col, (40, 0, 80), 0.3), int(a * 0.4))], [0, 0.5, 1]))
    if nerves > 0:
        r = random.Random(3)
        nodes = [(r.uniform(-w * 0.8, w * 0.8), r.uniform(-h * 0.8, 5)) for _ in range(26)]
        for i, (x1, y1) in enumerate(nodes):
            for x2, y2 in nodes[i + 1:i + 4]:
                c.drawLine(x1, y1, x2, y2, P((140, 255, 255), 200 * nerves * (0.5 + 0.5 * math.sin(T * 6 + i)), stroke=3))
            c.drawCircle(x1, y1, 6, glow((180, 255, 255), 4, 255 * nerves))
    if eyes > 0:
        for k in range(8):
            ex = -w * 0.95 + k * w * 0.27
            c.drawCircle(ex, 22, 9, glow((255, 240, 120), 6, 255 * eyes))
    c.restore()


@scene("sea.jellyfish")
def jellyfish_scene(ctx):
    """args: mode (swim|xray|nerves|light|swarm)."""
    a = ctx.a
    c, T, u = ctx.c, ctx.T, ctx.u
    mode = a("mode", "swim")
    bg.ocean(ctx, 0.5 if mode != "light" else 0.15, floor=False)
    with ctx.layer(1.0):
        if mode == "swarm":
            r = random.Random(2)
            for k in range(9):
                x = r.uniform(-450, 450)
                y = (r.uniform(-900, 700) - T * 30 * r.uniform(0.5, 1)) % 1700 - 900
                jellyfish(c, x, y, r.uniform(0.35, 0.7), T + k, col=[(190, 140, 255), (255, 150, 200), (140, 200, 255)][k % 3])
            return
        y = -80 - 60 * ((math.sin(T * 2.4 - 1) + 1) / 2) - 40 * u if mode == "swim" else -80 + 10 * math.sin(T)
        if mode == "light":
            for k in range(5):
                sx0 = -500 + k * 240
                p = skia.Path(); p.moveTo(sx0, -1100); p.lineTo(sx0 + 120, -1100); p.lineTo(sx0 + 380, 900); p.lineTo(sx0 + 180, 900); p.close()
                c.drawPath(p, lin((0, -1100), (0, 900), [(255, 250, 200, 100), (255, 250, 200, 0)]))
        jellyfish(c, 0, y, 1.3, T, nerves=smooth(clamp((u - 0.15) / 0.3)) if mode == "nerves" else 0.0,
                  eyes=smooth(clamp((u - 0.2) / 0.3)) if mode == "light" else 0.0)
        ctx.anchor("jelly", 120, y - 180)
        ctx.anchor("rim", -200, y + 40)
        if mode == "xray":
            for k, lab in enumerate(("NO BRAIN", "NO HEART", "NO BONES")):
                e = smooth(clamp((u - 0.15 - k * 0.18) / 0.15))
                yy = 440 + k * 95
                text(c, lab, -60, yy, 72, (255, 255, 255), 255 * e, center=False)
                c.drawLine(-140, yy - 50, -90, yy - 5, P((255, 80, 80), 255 * e, stroke=10))
                c.drawLine(-90, yy - 50, -140, yy - 5, P((255, 80, 80), 255 * e, stroke=10))
