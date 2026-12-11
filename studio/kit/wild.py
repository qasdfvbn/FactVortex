"""Small extreme creatures: tardigrade, phytoplankton, hummingbird, mantis shrimp."""
import math
import random

import skia

from . import bg, scene
from .base import P, blob, clamp, ease_out, eye, glow, lin, mix, rad, shadow, smooth, smooth_path, text


# ------------------------------------------------------------- tardigrade ---
def tardigrade(c, x, y, s, T, walk=1.0, tun=0.0, face=1, a=255, seed=0):
    """Chubby eight-legged water bear. tun: 0 active .. 1 dried barrel ('tun')."""
    c.save(); c.translate(x, y); c.scale(s * face, s)
    col = mix((214, 170, 140), (150, 120, 95), tun)
    sx = 1 - 0.35 * tun  # body shortens into a barrel
    breathe = 1 + 0.02 * math.sin(T * 2 + seed) * (1 - tun)
    # legs (behind body): 4 pairs, stubby with claws, retract when in tun
    for k in range(4):
        lx = (-150 + k * 100) * sx
        ph = T * 4 * walk + k * 1.6 + seed
        L = 70 * (1 - tun)
        if L < 4:
            continue
        sw = 18 * math.sin(ph) * walk
        c.drawPath(blob(lx + sw * 0.5, 70 + L * 0.5, 26, L * 0.6, 0.05, T, n=14, seed=k), P(mix(col, (0, 0, 0), 0.12), a))
        for cl in (-12, 0, 12):  # claws
            c.drawLine(lx + sw + cl * 0.5, 70 + L, lx + sw + cl, 70 + L + 18, P((90, 60, 40), a, stroke=4))
    # segmented body
    body = blob(0, 0, 210 * sx * breathe, 95 * breathe * (1 + 0.15 * tun), 0.03, T, n=30, seed=seed)
    c.drawPath(body, rad((-60, -50), 260, [mix(col, (255, 255, 255), 0.35), col, mix(col, (60, 30, 10), 0.35)], [0, 0.55, 1], a))
    for k in range(1, 5):  # segment creases
        ex = (-210 + k * 84) * sx
        c.drawArc(skia.Rect(ex - 30, -90, ex + 30, 90), -70, 140, False, P(mix(col, (60, 30, 10), 0.4), a * 0.6, stroke=4))
    # granular skin speckles
    r = random.Random(seed + 3)
    for _ in range(26):
        px, py = r.uniform(-180, 180) * sx, r.uniform(-70, 60)
        c.drawCircle(px, py, r.uniform(3, 7), P(mix(col, (255, 255, 255), 0.25), a * 0.5))
    # head with tube snout and tiny eye spots
    hx = 205 * sx
    c.drawPath(blob(hx, -5, 70 * (1 - 0.3 * tun), 62, 0.04, T, n=20, seed=seed + 1), rad((hx - 20, -30), 90, [mix(col, (255, 255, 255), 0.4), col], None, a))
    c.drawOval(skia.Rect(hx + 50, -20, hx + 92 - 20 * tun, 14), P(mix(col, (80, 40, 20), 0.3), a))
    c.drawCircle(hx + 88 - 20 * tun, -3, 8, P((80, 40, 30), a))
    if tun < 0.8:
        c.drawCircle(hx + 18, -28, 9, P((30, 20, 20), a))
        c.drawCircle(hx + 21, -31, 3, P((255, 255, 255), a))
    c.restore()


def _moss_bg(ctx, dry=0.0):
    c, T = ctx.c, ctx.T
    from .base import fill_bg
    fill_bg(c, mix((20, 70, 60), (90, 70, 40), dry), mix((5, 30, 30), (40, 30, 15), dry))
    with ctx.layer(0.4):
        r = random.Random(5)
        for k in range(14):  # out-of-focus moss leaves
            x, y = r.uniform(-700, 700), r.uniform(-1000, 1000)
            c.save(); c.translate(x, y); c.rotate(r.uniform(0, 360) + 5 * math.sin(T * 0.3 + k))
            c.drawOval(skia.Rect(-60, -260, 60, 260), glow(mix((60, 160, 90), (150, 120, 60), dry), 25, 90))
            c.restore()
        for k in range(30):  # water motes
            x = (r.uniform(-600, 600) + 15 * math.sin(T * 0.4 + k)) % 1200 - 600
            y = (r.uniform(-1000, 1000) - T * 12 * (1 - dry)) % 2000 - 1000
            c.drawCircle(x, y, r.uniform(3, 9), P((200, 255, 230), 60 * (1 - dry)))


@scene("micro.tardigrade")
def tardigrade_scene(ctx):
    """args: bg (moss|space|needle), mode (walk|tun|revive|babies), size (show < 1 MM bar)."""
    a = ctx.a
    c, T, u = ctx.c, ctx.T, ctx.u
    kind, mode = a("bg", "moss"), a("mode", "walk")
    tun = 0.0
    if mode == "tun":
        tun = smooth(clamp((u - 0.15) / 0.5))
    elif mode == "revive":
        tun = 1 - smooth(clamp((u - 0.2) / 0.5))
    if kind == "space":
        bg.space(ctx)
        from .space import planet
        with ctx.layer(0.3):
            planet(c, 0, 1250, 900, T, "earth")
    elif kind == "needle":
        bg.studio(ctx, (25, 30, 45))
    else:
        _moss_bg(ctx, dry=tun if mode in ("tun", "revive") else 0.0)
    with ctx.layer(1.0):
        if kind == "space":
            ang = 8 * math.sin(T * 0.4)
            c.save(); c.rotate(ang)
            tardigrade(c, 0, -60 + 20 * math.sin(T * 0.7), 1.1, T, walk=0.6, tun=0.0)
            c.restore()
            ctx.anchor("bear", 120, -150)
        elif kind == "needle":
            # steel needle tip from the right; a microscopic bear on its point
            p = skia.Path(); p.moveTo(-60, 160); p.lineTo(900, 60); p.lineTo(900, 260); p.close()
            c.drawPath(p, lin((0, 60), (0, 260), [(240, 245, 255), (150, 160, 175), (70, 75, 90)]))
            z = 1 - 0.85 * smooth(clamp((u - 0.25) / 0.5))  # zoom out: bear shrinks to a speck
            tardigrade(c, -60 + 40 * (1 - z), 160 - 120 * z, 0.9 * z + 0.06, T, walk=0.5)
            ctx.anchor("bear", -40, 120 - 120 * z)
        else:
            x = -40 + (60 * math.sin(T * 0.3) if mode != "walk" else -200 + 260 * u)
            tardigrade(c, x, 40, 1.25, T, walk=1.0 if mode == "walk" else 0.2, tun=tun)
            ctx.anchor("bear", x + 120, -90)
            if mode == "babies":
                for k in range(3):
                    p = ease_out(clamp((u - 0.2 - k * 0.15) / 0.2), 3)
                    if p > 0:
                        bx, by = -260 + k * 230, 360 + 20 * math.sin(T + k)
                        tardigrade(c, bx, by, 0.35 * p, T + k, walk=1.0, seed=k + 1)
                for k in range(5):
                    ex, ey = 260 + (k % 3) * 46, 330 + (k // 3) * 46
                    c.drawCircle(ex, ey, 20, rad((ex - 6, ey - 6), 26, [(255, 250, 230), (220, 200, 150)]))
            if a("size"):
                e = smooth(clamp((u - 0.25) / 0.3))
                c.drawLine(-260, 330, -260 + 520 * e, 330, P((255, 212, 0), 255, stroke=8))
                for xx in (-260, 260):
                    c.drawLine(xx, 305, xx, 355, P((255, 212, 0), 255 * e, stroke=6))
                text(c, "< 1 MM", 0, 610, 110, (255, 255, 255), 255 * e, glow_col=(0, 150, 120))


@scene("space.capsule_orbit")
def capsule_orbit(ctx):
    """A small research capsule circling Earth, a year tag. args: year, open (lid opens to space)."""
    a = ctx.a
    bg.space(ctx)
    c, T, u = ctx.c, ctx.T, ctx.u
    from .space import planet
    with ctx.layer(0.5):
        planet(c, 0, 900, 820, T, "earth")
    with ctx.layer(1.0):
        th = -2.3 + 1.6 * u
        x, y = math.cos(th) * 430, 900 + math.sin(th) * 1180
        y = max(-420, y)
        c.drawPath(smooth_path([(math.cos(-2.6 + k * 0.1) * 430, 900 + math.sin(-2.6 + k * 0.1) * 1180) for k in range(22)], False),
                   P((255, 255, 255), 50, stroke=3))
        c.save(); c.translate(x, y); c.rotate(math.degrees(th) + 90)
        c.drawOval(skia.Rect(-70, -55, 70, 55), lin((0, -55), (0, 55), [(240, 240, 235), (150, 150, 160)]))
        for side in (-1, 1):  # solar panels
            c.drawRect(skia.Rect(side * 75, -22, side * 210, 22), lin((0, -22), (0, 22), [(60, 100, 200), (20, 40, 110)]))
            for k in range(4):
                c.drawLine(side * (75 + k * 34), -22, side * (75 + k * 34), 22, P((180, 200, 255), 120, stroke=2))
        if a("open"):
            lid = smooth(clamp((u - 0.3) / 0.3))
            c.save(); c.translate(-70, -55); c.rotate(-70 * lid)
            c.drawRect(skia.Rect(0, -10, 140, 0), P((200, 200, 205)))
            c.restore()
            for k in range(4):
                c.drawCircle(-40 + k * 26, -40 - 30 * lid, 7, P((214, 170, 140), 255 * lid))
        c.restore()
        ctx.anchor("capsule", x, y - 60)
        if a("year"):
            text(c, str(a("year")), 0, 600, 150, (255, 255, 255), 255 * smooth(u / 0.2), glow_col=(0, 150, 255))


# ---------------------------------------------------------- phytoplankton ---
def diatom(c, x, y, r, rot, T, kind=0, col=(110, 220, 140), a=255, glow_=0.0):
    c.save(); c.translate(x, y); c.rotate(rot)
    if glow_ > 0:
        c.drawCircle(0, 0, r * 1.8, glow(col, r * 0.5, 120 * glow_ * a / 255))
    if kind == 0:  # pill-shaped diatom with striations
        c.drawRoundRect(skia.Rect(-r, -r * 0.35, r, r * 0.35), r * 0.35, r * 0.35, rad((-r * 0.3, -r * 0.2), r, [mix(col, (255, 255, 255), 0.5), col], None, a * 0.85))
        for k in range(9):
            xx = -r * 0.8 + k * r * 0.2
            c.drawLine(xx, -r * 0.3, xx, r * 0.3, P(mix(col, (0, 60, 30), 0.4), a * 0.5, stroke=2))
    elif kind == 1:  # round centric diatom
        c.drawCircle(0, 0, r * 0.6, rad((-r * 0.2, -r * 0.2), r * 0.7, [mix(col, (255, 255, 255), 0.5), col], None, a * 0.85))
        for k in range(12):
            an = k * math.pi / 6
            c.drawLine(math.cos(an) * r * 0.15, math.sin(an) * r * 0.15, math.cos(an) * r * 0.55, math.sin(an) * r * 0.55, P(mix(col, (0, 60, 30), 0.4), a * 0.5, stroke=2))
    else:  # chain of cells
        for k in range(4):
            c.drawCircle(-r * 0.75 + k * r * 0.5, 0, r * 0.26, rad((-r * 0.75 + k * r * 0.5 - 4, -4), r * 0.3, [mix(col, (255, 255, 255), 0.5), col], None, a * 0.85))
    c.restore()


@scene("sea.phytoplankton")
def phytoplankton(ctx):
    """Drifting microscopic algae. args: sun (rays + glow), o2 (rising O2 bubbles), n, macro, fish."""
    a = ctx.a
    c, T, u = ctx.c, ctx.T, ctx.u
    bg.ocean(ctx, 0.12, floor=False)
    sun = a("sun", False)
    macro = a("macro", False)
    with ctx.layer(0.7):
        if sun:
            e = smooth(clamp(u / 0.4))
            for k in range(5):
                sx0 = -500 + k * 240
                p = skia.Path(); p.moveTo(sx0, -1100); p.lineTo(sx0 + 120, -1100); p.lineTo(sx0 + 380, 900); p.lineTo(sx0 + 180, 900); p.close()
                c.drawPath(p, lin((0, -1100), (0, 900), [(255, 250, 200, int(90 * e)), (255, 250, 200, 0)]))
        if a("fish"):
            fx = 700 - 1500 * u
            c.drawPath(smooth_path([(fx - 90, -450), (fx, -500), (fx + 80, -450), (fx, -400)]), P((90, 120, 150), 200))
            c.drawPath(path3(fx + 80, -450), P((90, 120, 150), 200))
    with ctx.layer(1.0):
        r = random.Random(8)
        n = a("n", 26)
        for k in range(n):
            x = (r.uniform(-650, 650) + 25 * math.sin(T * 0.3 + k)) % 1300 - 650
            y = (r.uniform(-900, 900) - T * 8) % 1800 - 900
            if macro:
                x, y = x * 0.6, y * 0.6
            rr = r.uniform(40, 90) * (1.9 if macro else 1)
            diatom(c, x, y, rr, r.uniform(0, 360) + T * r.uniform(-8, 8), T, kind=k % 3,
                   col=[(110, 220, 140), (180, 210, 90), (90, 200, 170)][k % 3], glow_=(smooth(clamp(u / 0.4)) if sun else 0.0))
            if a("o2") and k % 2 == 0:
                for j in range(3):
                    ph = (T * 0.25 + j / 3 + k * 0.13) % 1
                    bx, by = x + 18 * math.sin(T * 2 + j + k), y - 40 - ph * 380
                    br = 10 + 6 * j
                    c.drawCircle(bx, by, br, P((220, 245, 255), 220 * (1 - ph), stroke=3))
                    if j == 2 and ph < 0.6:
                        text(c, "O2", bx, by - br - 12, 34, (220, 245, 255), 220 * (1 - ph / 0.6))
        ctx.anchor("cell", 0, -40)


def path3(x, y):
    p = skia.Path(); p.moveTo(x, y); p.lineTo(x + 60, y - 40); p.lineTo(x + 60, y + 40); p.close()
    return p


@scene("sea.prochloro")
def prochloro(ctx):
    """A swarm of tiny Prochlorococcus cells vs a rainforest, each puffing O2. args: swarm."""
    a = ctx.a
    bg.studio(ctx, (10, 40, 50), accent=(0, 255, 160))
    c, T, u = ctx.c, ctx.T, ctx.u
    from .icons import icon
    with ctx.layer(1.0):
        # rainforest (top) as a row of trees
        for k in range(5):
            icon(c, "tree", -400 + k * 200, -300 + 10 * math.sin(T + k), 150, T)
        c.drawLine(-480, -110, 480, -110, P((255, 255, 255), 40, stroke=3))
        text(c, "RAINFORESTS", 0, -60, 54, (140, 230, 140), 255, glow_col=(0, 80, 30))
        # swarm (bottom): thousands of glowing specks
        e = smooth(clamp(u / 0.5))
        r = random.Random(2)
        for k in range(int(900 * e) + 1):
            x = r.uniform(-500, 500) + 6 * math.sin(T * 1.5 + k)
            y = r.uniform(140, 560) + 6 * math.cos(T * 1.3 + k * 0.7)
            c.drawCircle(x, y, r.uniform(2.5, 5), P((90, 255, 190), r.uniform(120, 230)))
        c.drawCircle(0, 350, 260, glow((60, 255, 170), 80, 40 * e))
        text(c, "PROCHLOROCOCCUS", 0, 650, 54, (90, 255, 190), 255 * e, glow_col=(0, 80, 60))
        ctx.anchor("swarm", 0, 200)


# -------------------------------------------------------------- hummingbird ---
def hummingbird(c, x, y, s, T, face=1, flap=1.0, heart=0.0, bpm=1200, a=255, sleep=0.0, tilt=0.0):
    c.save(); c.translate(x, y); c.scale(s * face, s); c.rotate(tilt)
    green, throat = (40, 170, 110), (230, 40, 90)
    # wing blur (fast) or crisp wing (slow-mo)
    w = math.sin(T * 2 * math.pi * (80 if flap >= 1 else 6 * flap + 0.01))
    if flap >= 1:
        for side in (-1, 1):
            p = skia.Path(); p.moveTo(-10, -20); p.lineTo(-160, side * 150 - 20); p.lineTo(60, side * 160 - 20); p.close()
            c.drawPath(p, glow((200, 235, 255), 10, 70 * a / 255))
    elif sleep < 0.5:
        ang = 60 * w
        c.save(); c.translate(0, -20); c.rotate(-ang)
        c.drawPath(smooth_path([(0, 0), (-70, -120), (-20, -170), (40, -60)]), lin((0, 0), (0, -170), [(120, 170, 160, a), (220, 240, 235, a)]))
        c.restore()
    # tail
    c.drawPath(path_tail(), P(mix(green, (0, 0, 0), 0.35), a))
    # body
    c.drawPath(blob(0, 0, 95, 52, 0.02, T, n=24), rad((-20, -30), 120, [mix(green, (255, 255, 255), 0.4), green, mix(green, (0, 30, 20), 0.5)], [0, 0.5, 1], a))
    c.drawPath(blob(55, 20, 40, 30, 0.02, T, n=16, seed=2), rad((50, 10), 50, [mix(throat, (255, 255, 255), 0.3), throat], None, a))
    c.drawPath(blob(0, 30, 70, 25, 0.02, T, n=16, seed=3), P((235, 240, 230), a * 0.85))
    # head + long beak
    c.drawCircle(80, -35, 38, rad((70, -50), 45, [mix(green, (255, 255, 255), 0.35), green], None, a))
    c.drawPath(path_beak(), P((40, 35, 30), a))
    if sleep > 0.5:
        c.drawArc(skia.Rect(84, -50, 104, -34), 0, 180, False, P((20, 20, 20), a, stroke=4))
    else:
        c.drawCircle(94, -42, 9, P((15, 15, 20), a)); c.drawCircle(97, -45, 3, P((255, 255, 255), a))
    if heart > 0:
        hb = (T * bpm / 60) % 1
        k = 1 + 0.35 * math.exp(-hb * 8)
        from .sea import heart_shape
        c.save(); c.translate(25, 5); c.scale(0.45 * k, 0.45 * k)
        c.drawCircle(0, 0, 70, glow((255, 60, 80), 20, 160 * heart))
        heart_shape(c, 0, 0, 60, (255, 70, 90), 255 * heart)
        c.restore()
    c.restore()


def path_tail():
    p = skia.Path(); p.moveTo(-80, 0); p.lineTo(-190, -30); p.lineTo(-200, 20); p.lineTo(-180, 40); p.lineTo(-75, 25); p.close()
    return p


def path_beak():
    p = skia.Path(); p.moveTo(110, -42); p.lineTo(250, -30); p.lineTo(112, -26); p.close()
    return p


def trumpet_flower(c, x, y, s, T, col=(255, 80, 60), a=255):
    c.save(); c.translate(x, y); c.scale(s, s); c.rotate(4 * math.sin(T * 0.8))
    c.drawLine(0, 0, 40, 400, P((60, 130, 60), a, stroke=10))
    p = skia.Path(); p.moveTo(0, 0); p.lineTo(-140, -50); p.lineTo(-150, 50); p.close()
    c.drawPath(p, lin((0, 0), (-150, 0), [mix(col, (120, 0, 20), 0.3), col], a=a))
    for k in range(3):
        c.drawOval(skia.Rect(-175, -70 + k * 45, -125, -20 + k * 45), P(mix(col, (255, 220, 200), 0.2), a))
    c.restore()


@scene("animals.hummingbird")
def hummingbird_scene(ctx):
    """args: mode (hover|wings|feed|torpor|backward), heart, bpm, readout."""
    a = ctx.a
    c, T, u = ctx.c, ctx.T, ctx.u
    mode = a("mode", "hover")
    night = mode == "torpor"
    if night:
        bg.sky(ctx, (10, 15, 45), (40, 40, 90), sun=(300, -620, (240, 240, 255)), clouds=False)
    else:
        bg.sky(ctx, (60, 150, 220), (200, 230, 210), sun=(-350, -650, (255, 245, 220)), clouds=True,
               ground=((70, 140, 70), 700))
    with ctx.layer(1.0):
        bpm = a("bpm", 1200)
        if mode == "torpor":
            sl = smooth(clamp((u - 0.1) / 0.5))
            bpm = int(1200 - (1200 - a("low", 50)) * sl)
            c.drawLine(-500, 130, 500, 110, P((90, 60, 40), 255, stroke=16))  # branch
            hummingbird(c, 0, 50, 1.4, T, flap=0, heart=1.0, bpm=bpm, sleep=sl)
            r = random.Random(1)
            for k in range(30):
                c.drawCircle(r.uniform(-540, 540), r.uniform(-960, -200), r.uniform(2, 4), P((255, 255, 255), 150 + 100 * math.sin(T * 2 + k)))
            text(c, f"{bpm:,} BPM", 0, 600, 120, (255, 255, 255), 255, glow_col=(255, 60, 90))
            ctx.anchor("bird", 60, -30)
            return
        if mode == "feed":
            trumpet_flower(c, 320, -40, 1.2, T)
            bx = 40 + 6 * math.sin(T * 3)
            hummingbird(c, bx, -30 + 8 * math.sin(T * 5), 1.3, T, heart=a("heart", 0.0), bpm=bpm)
            e = smooth(clamp(u / 0.8))
            c.drawRoundRect(skia.Rect(-300, 560, 300, 610), 25, 25, P((255, 255, 255), 60))
            fill = 0.25 + 0.6 * (0.5 + 0.5 * math.sin(T * 2.5))
            c.drawRoundRect(skia.Rect(-300, 560, -300 + 600 * fill, 610), 25, 25, P((255, 200, 0), 230))
            text(c, "ENERGY", 0, 680, 54, (255, 255, 255), 255 * e)
            ctx.anchor("bird", bx + 60, -90)
            return
        if mode == "backward":
            bx = 250 - 500 * smooth(clamp(u / 0.9))
            hummingbird(c, bx, -40 + 10 * math.sin(T * 4), 1.3, T, tilt=-8)
            e = smooth(clamp((u - 0.1) / 0.3))
            for k in range(3):
                ax = bx - 260 - k * 60
                c.drawPath(path_poly_arrow(ax, 220), P((255, 212, 0), 255 * e * (1 - k * 0.3)))
            ctx.anchor("bird", bx + 60, -100)
            return
        slow = mode == "wings"
        hummingbird(c, 0, -40 + 15 * math.sin(T * 2), 1.6, T * (0.08 if slow else 1), flap=0.9 if slow else 1.0,
                    heart=a("heart", 0.0), bpm=bpm)
        ctx.anchor("bird", 80, -130)
        if a("readout"):
            e = smooth(clamp(u / 0.6))
            text(c, a("readout").format(n=int(a("to", 1200) * e)), 0, 600, 120, (255, 255, 255), 255 * smooth(u / 0.2), glow_col=(255, 60, 90))


def path_poly_arrow(x, y):
    p = skia.Path(); p.moveTo(x, y); p.lineTo(x + 50, y - 40); p.lineTo(x + 50, y - 15); p.lineTo(x + 110, y - 15)
    p.lineTo(x + 110, y + 15); p.lineTo(x + 50, y + 15); p.lineTo(x + 50, y + 40); p.close()
    return p


# ------------------------------------------------------------ mantis shrimp ---
MANTIS = [(40, 160, 120), (240, 120, 40), (60, 120, 220), (230, 60, 90)]


def mantis(c, x, y, s, T, punch=0.0, face=1, a=255):
    """Colourful mantis shrimp, side view; punch 0 cocked .. 1 club fully extended."""
    c.save(); c.translate(x, y); c.scale(s * face, s)
    for k in range(7):  # segmented abdomen, rainbow
        sx = -40 - k * 55
        col = mix(MANTIS[0], MANTIS[1], k / 6)
        c.drawOval(skia.Rect(sx - 40, -45 + k * 3, sx + 40, 45 - k * 3), rad((sx - 10, -20), 60, [mix(col, (255, 255, 255), 0.35), col, mix(col, (0, 0, 0), 0.35)], [0, 0.6, 1], a))
    for side in (-1, 1):  # tail fan
        c.drawPath(path_poly_tail(-420, side), P(MANTIS[2], a))
    c.drawPath(blob(40, 0, 90, 55, 0.02, T, n=20), rad((20, -25), 110, [mix(MANTIS[0], (255, 255, 255), 0.4), MANTIS[0], mix(MANTIS[0], (0, 0, 0), 0.3)], [0, 0.6, 1], a))
    for k in range(4):  # little legs
        lx = -20 - k * 50
        c.drawLine(lx, 40, lx - 10 + 6 * math.sin(T * 6 + k), 80, P(MANTIS[3], a, stroke=6))
    # raptorial club: upper arm fixed, forearm swings forward on punch
    ex, ey = 110, 30
    c.drawLine(80, 20, ex, ey, P(MANTIS[3], a, stroke=22))
    ang = -150 + 150 * ease_out(punch, 4)
    c.save(); c.translate(ex, ey); c.rotate(ang)
    c.drawLine(0, 0, 110, 0, P(MANTIS[3], a, stroke=20))
    c.drawCircle(120, 0, 26, rad((112, -8), 30, [(255, 230, 220, a), MANTIS[3] + (a,), (120, 20, 40, a)], [0, 0.5, 1]))
    c.restore()
    # stalked eyes with banded midline
    for k, (dx, dy) in enumerate(((95, -95), (130, -85))):
        sw = 8 * math.sin(T * 1.3 + k * 2)
        c.drawLine(100, -40, dx + sw, dy, P(MANTIS[1], a, stroke=10))
        c.drawOval(skia.Rect(dx + sw - 22, dy - 18, dx + sw + 22, dy + 18), rad((dx + sw - 6, dy - 6), 26, [(140, 220, 200, a), (40, 110, 100, a)]))
        c.drawLine(dx + sw - 20, dy, dx + sw + 20, dy, P((20, 30, 30), a, stroke=4))
    c.drawLine(130, -10, 220, -60 + 10 * math.sin(T * 3), P((255, 180, 120), a, stroke=3))  # antenna
    c.restore()
    return (x + (ex + 120 * math.cos(math.radians(ang))) * s * face, y + (ey + 120 * math.sin(math.radians(ang))) * s)


def path_poly_tail(x, side):
    p = skia.Path(); p.moveTo(x + 40, 0); p.lineTo(x - 40, side * 70); p.lineTo(x - 70, side * 20); p.close()
    return p


def snail_shell(c, x, y, r, T, crack=0.0, a=255):
    p = skia.Path()
    for i in range(120):
        th = i / 119 * 4.2 * math.pi
        rr = r * (0.12 + 0.88 * i / 119)
        q = (x + math.cos(th) * rr, y + math.sin(th) * rr * 0.9)
        (p.moveTo if i == 0 else p.lineTo)(*q)
    c.drawCircle(x, y, r, rad((x - r * 0.3, y - r * 0.4), r * 1.2, [(250, 230, 190, a), (200, 150, 90, a), (120, 80, 50, a)], [0, 0.6, 1]))
    c.drawPath(p, P((120, 70, 40), a, stroke=6))
    if crack > 0:
        r2 = random.Random(4)
        for k in range(7):
            an = r2.uniform(0, 6.28)
            pts = [(x, y)]
            for j in range(4):
                an += r2.uniform(-0.4, 0.4)
                d = r * (j + 1) / 4 * crack * 1.1
                pts.append((x + math.cos(an) * d, y + math.sin(an) * d))
            pp = skia.Path(); pp.moveTo(*pts[0])
            for q in pts[1:]:
                pp.lineTo(*q)
            c.drawPath(pp, P((40, 20, 10), a, stroke=5))


@scene("sea.mantis_shrimp")
def mantis_scene(ctx):
    """args: punch_at, target (none|snail|glass), bubble, speed (motion lines), x, eye (macro eye bands)."""
    a = ctx.a
    c, T, u = ctx.c, ctx.T, ctx.u
    if a("eye"):
        bg.studio(ctx, (10, 20, 30))
        with ctx.layer(1.0):
            e = smooth(clamp(u / 0.5))
            c.drawOval(skia.Rect(-380, -300, 380, 300), rad((-120, -120), 520, [(150, 230, 210), (40, 120, 110), (10, 50, 50)], [0, 0.6, 1]))
            cols = [(255, 0, 60), (255, 120, 0), (255, 220, 0), (120, 255, 60), (0, 220, 160), (0, 160, 255), (80, 80, 255), (190, 80, 255)]
            n = a("bands", 12)
            for k in range(n):
                p = clamp(e * n - k)
                if p <= 0:
                    continue
                yy = -110 + k * 220 / (n - 1)
                col = cols[k % len(cols)]
                c.drawLine(-360 * p, yy, 360 * p, yy, P(col, 230, stroke=10))
                c.drawLine(-360 * p, yy, 360 * p, yy, glow(col, 8, 120))
            for k in range(300):  # facets
                rr = random.Random(k)
                fx, fy = rr.uniform(-360, 360), rr.uniform(-280, 280)
                if (fx / 380) ** 2 + (fy / 300) ** 2 < 1 and abs(fy) > 130:
                    c.drawCircle(fx, fy, 10, P((255, 255, 255), 25, stroke=2))
            ctx.anchor("eye", 200, -200)
            text(c, f"{int(n * e)}", 0, 600, 160, (255, 255, 255), 255 * e, glow_col=(0, 200, 255))
            text(c, "TYPES OF COLOR RECEPTORS", 0, 690, 48, (0, 229, 255), 255 * e)
        return
    bg.ocean(ctx, 0.25, floor=True)
    pa = a("punch_at", 0.4)
    punch = smooth(clamp((u - pa) / 0.03)) if u < pa + 0.35 else 1 - smooth(clamp((u - pa - 0.35) / 0.2))
    with ctx.layer(1.0):
        tx = a("x", -160)
        tip = mantis(c, tx, 120, 0.9, T, punch=punch)
        ctx.anchor("club", tip[0], tip[1] - 40)
        q = clamp((u - pa) / 0.4)
        target = a("target", "none")
        hx = tip[0] + 30
        if target == "snail":
            snail_shell(c, 330, 150, 110, T, crack=smooth(clamp(q * 3)) if u > pa else 0.0)
            ctx.anchor("shell", 330, 60)
            hx = 230
        elif target == "glass":
            c.drawRect(skia.Rect(300, -900, 330, 900), P((200, 230, 255), 70))
            if u > pa:
                cr = smooth(clamp(q * 3))
                r2 = random.Random(9)
                for k in range(10):
                    an = r2.uniform(-1.5, 1.5) + math.pi * (k % 2)
                    c.drawLine(315, 120, 315 + math.cos(an) * 30, 120 + math.sin(an) * 420 * cr, P((255, 255, 255), 200, stroke=3))
            ctx.anchor("shell", 315, 0)
            hx = 300
        if a("speed") and 0 < u - pa < 0.25:
            for k in range(8):
                yy = tip[1] - 60 + k * 16
                c.drawLine(tip[0] - 260, yy, tip[0] - 40, yy, P((255, 255, 255), 160 * (1 - (u - pa) / 0.25), stroke=4))
        if a("bubble", True) and u > pa:
            R = 60 * math.sin(math.pi * clamp(q * 1.6)) if q < 0.62 else 0
            if R > 0:
                c.drawCircle(hx, tip[1], R, P((220, 240, 255), 220, stroke=5))
            else:
                f = max(0, 1 - (q - 0.62) * 5)
                c.drawCircle(hx, tip[1], 70, glow((255, 250, 220), 30, 255 * f))
                for k in range(3):
                    RR = (q - 0.62) * 1400 + k * 60
                    c.drawCircle(hx, tip[1], RR, P((255, 255, 255), 200 * max(0, 1 - RR / 650), stroke=6))
            ctx.anchor("bubble", hx, tip[1] - 80)
