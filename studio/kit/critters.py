"""Immortal jellyfish life cycle, crows, geckos, wood frog, axolotl."""
import math
import random

import skia

from . import bg, scene
from .base import P, blob, clamp, ease_out, eye, fill_bg, glow, lin, mix, rad, shadow, smooth, smooth_path, text


def arrow(c, x0, y0, x1, y1, col=(255, 212, 0), a=255, w=8):
    c.drawLine(x0, y0, x1, y1, P(col, a, stroke=w))
    an = math.atan2(y1 - y0, x1 - x0)
    for s in (-1, 1):
        c.drawLine(x1, y1, x1 - 30 * math.cos(an + s * 0.5), y1 - 30 * math.sin(an + s * 0.5), P(col, a, stroke=w))


# ---------------------------------------------------- Turritopsis life cycle ---
def polyp(c, x, y, s, T, a=255, buds=0.0):
    c.save(); c.translate(x, y); c.scale(s, s)
    c.drawPath(smooth_path([(-14, 0), (-10, -120), (10, -120), (14, 0)]), P((235, 200, 220), a))
    for k in range(8):
        an = -math.pi / 2 + (k - 3.5) * 0.25
        L = 60 + 6 * math.sin(T * 2 + k)
        c.drawLine(0, -120, math.cos(an) * L, -120 + math.sin(an) * L, P((250, 220, 235), a, stroke=4))
    if buds > 0:
        for k in range(3):
            p = clamp(buds * 3 - k)
            if p > 0:
                from .life import jellyfish
                jellyfish(c, 60 + k * 70, -200 - 160 * p - k * 60, 0.18, T + k, a=a * p, col=(240, 170, 200))
    c.restore()


@scene("sea.turritopsis")
def turritopsis(ctx):
    """args: mode (adult|cycle|revert|buds|danger|hourglass)."""
    a = ctx.a
    c, T, u = ctx.c, ctx.T, ctx.u
    from .life import jellyfish
    mode = a("mode", "adult")
    bg.ocean(ctx, 0.35, floor=mode in ("revert", "buds"))
    col = (240, 170, 200)
    with ctx.layer(1.0):
        if mode == "hourglass":
            e = smooth(clamp((u - 0.2) / 0.4))
            c.save(); c.translate(0, -60); c.rotate(180 * e)
            c.drawPath(smooth_path([(-160, -260), (160, -260), (20, 0), (160, 260), (-160, 260), (-20, 0)]), P((220, 240, 255), 90))
            c.drawPath(smooth_path([(-160, -260), (160, -260), (20, 0), (160, 260), (-160, 260), (-20, 0)]), P((220, 240, 255), 220, stroke=6))
            sand = 0.3 + 0.5 * u
            c.drawPath(smooth_path([(-120, 240), (120, 240), (0, 240 - 200 * sand)]), P((255, 210, 120)))
            c.restore()
            text(c, "?", 0, 600, 160, (255, 212, 0), 255 * smooth(u / 0.3))
            return
        if mode == "cycle":
            stages = [("POLYP", 0), ("YOUNG", 1), ("ADULT", 2)]
            R, cy = 300, -40
            for k, (lab, st) in enumerate(stages):
                an = -math.pi / 2 + k * 2 * math.pi / 3
                x, y = math.cos(an) * R, cy + math.sin(an) * R
                if st == 0:
                    polyp(c, x, y + 70, 0.9, T)
                else:
                    jellyfish(c, x, y, 0.25 + 0.15 * st, T + k, col=col)
                text(c, lab, x, y + 150, 50, (255, 255, 255), 255)
                ctx.anchor(lab.lower(), x, y - 60)
            e = smooth(clamp((u - 0.2) / 0.3))
            # the forward arrows, then a glowing reverse arrow from ADULT back to POLYP
            for k in range(2):
                a0, a1 = -math.pi / 2 + k * 2.09 + 0.45, -math.pi / 2 + (k + 1) * 2.09 - 0.45
                arrow(c, math.cos(a0) * R, cy + math.sin(a0) * R, math.cos(a1) * R, cy + math.sin(a1) * R, (255, 255, 255), 160)
            a0, a1 = -math.pi / 2 + 2 * 2.09 + 0.45, -math.pi / 2 + 3 * 2.09 - 0.45
            arrow(c, math.cos(a0) * R * e + 0, cy + math.sin(a0) * R, math.cos(a1) * R, cy + math.sin(a1) * R, (255, 212, 0), 255 * e, w=12)
            text(c, "REVERSE!", 0, 620, 100, (255, 212, 0), 255 * e, glow_col=(120, 60, 0))
            return
        if mode == "revert":
            e = smooth(clamp((u - 0.15) / 0.55))
            if e < 0.6:
                s = 0.9 * (1 - e / 0.6 * 0.8)
                jellyfish(c, 0, -60 + 300 * e, s, T, col=col, a=255 * (1 - max(0, e - 0.45) / 0.15))
            if e > 0.35:
                blobp = smooth(clamp((e - 0.35) / 0.3))
                c.drawPath(blob(0, 320, 70 * blobp + 10, 40 * blobp + 6, 0.2, T, n=16), P((240, 190, 215), 230))
            if e > 0.7:
                polyp(c, 0, 360, 1.6 * smooth(clamp((e - 0.7) / 0.3)), T)
            ctx.anchor("jelly", 60, 200)
            return
        if mode == "buds":
            for k in range(3):
                polyp(c, -250 + k * 250, 380, 1.3, T + k, buds=smooth(clamp((u - 0.1 - k * 0.1) / 0.6)))
            ctx.anchor("polyp", 0, 100)
            return
        if mode == "danger":
            jellyfish(c, -100, -40, 0.6, T, col=col)
            fx = 500 - 400 * smooth(clamp(u / 0.8))
            c.drawPath(smooth_path([(fx - 140, -40), (fx, -110), (fx + 120, -40), (fx, 30)]), P((90, 110, 140)))
            p = skia.Path(); p.moveTo(fx + 110, -40); p.lineTo(fx + 220, -110); p.lineTo(fx + 220, 30); p.close()
            c.drawPath(p, P((90, 110, 140)))
            c.drawCircle(fx - 80, -60, 12, P((255, 255, 255))); c.drawCircle(fx - 84, -60, 6, P((0, 0, 0)))
            ctx.anchor("fish", fx, -140)
            return
        jellyfish(c, 0, -40, 0.9, T, col=col)
        c.drawCircle(0, -80, 50, glow((255, 80, 90), 20, 200))  # its red core
        ctx.anchor("jelly", 100, -200)


# ------------------------------------------------------------------ crows ---
def crow(c, x, y, s, T, face=1, caw=0.0, a=255, head_tilt=0.0):
    c.save(); c.translate(x, y); c.scale(s * face, s)
    k = (30, 32, 40)
    tail = skia.Path(); tail.moveTo(-60, 0); tail.lineTo(-170, 60); tail.lineTo(-150, 90); tail.lineTo(-40, 30); tail.close()
    c.drawPath(tail, P(k, a))
    c.drawPath(blob(0, 0, 90, 60, 0.02, T, n=20), rad((-10, -30), 110, [(80, 85, 110, a), (*k, a)]))
    c.drawPath(smooth_path([(-60, -20), (40, -30), (20, 30), (-90, 30)]), P((45, 48, 65), a))  # wing
    c.drawLine(-10, 55, -15, 120, P((40, 40, 40), a, stroke=6)); c.drawLine(20, 55, 25, 120, P((40, 40, 40), a, stroke=6))
    c.save(); c.translate(80, -50); c.rotate(head_tilt + 5 * math.sin(T * 0.7))
    c.drawCircle(0, 0, 46, rad((-10, -15), 55, [(80, 85, 110, a), (*k, a)]))
    beak = skia.Path(); beak.moveTo(30, -12); beak.lineTo(100, 4 - caw * 8); beak.lineTo(30, 8); beak.close()
    c.drawPath(beak, P((25, 25, 30), a))
    if caw > 0:
        b2 = skia.Path(); b2.moveTo(30, 10); b2.lineTo(90, 30 * caw + 8); b2.lineTo(30, 18); b2.close()
        c.drawPath(b2, P((25, 25, 30), a))
    c.drawCircle(14, -10, 9, P((10, 10, 10), a)); c.drawCircle(17, -13, 3, P((255, 255, 255), a))
    c.restore()
    c.restore()


def person(c, x, y, s, T, mask=False, a=255, shirt=(70, 120, 200)):
    c.save(); c.translate(x, y); c.scale(s, s)
    c.drawRoundRect(skia.Rect(-80, 0, 80, 300), 60, 60, P(shirt, a))
    c.drawCircle(0, -70, 70, P((240, 200, 170), a))
    c.drawPath(smooth_path([(-72, -80), (-60, -140), (0, -160), (60, -140), (72, -80), (40, -120), (-40, -120)]), P((80, 50, 30), a))
    if mask:
        c.drawRoundRect(skia.Rect(-75, -120, 75, 0), 40, 40, P((200, 60, 60), a))
        c.drawCircle(-25, -70, 12, P((0, 0, 0), a)); c.drawCircle(25, -70, 12, P((0, 0, 0), a))
    else:
        c.drawCircle(-24, -75, 7, P((40, 30, 30), a)); c.drawCircle(24, -75, 7, P((40, 30, 30), a))
        c.drawArc(skia.Rect(-25, -55, 25, -30), 20, 140, False, P((120, 60, 50), a, stroke=4))
    c.restore()


@scene("animals.crow")
def crow_scene(ctx):
    """args: mode (watch|scan|mob|spread|years)."""
    a = ctx.a
    c, T, u = ctx.c, ctx.T, ctx.u
    mode = a("mode", "watch")
    bg.sky(ctx, (120, 160, 200), (220, 225, 230), sun=(-330, -650, (255, 245, 220)), clouds=True, ground=((90, 130, 80), 640))
    with ctx.layer(1.0):
        c.drawLine(-700, -180, 700, -230, P((40, 40, 45), 255, stroke=5))
        if mode in ("watch", "scan"):
            crow(c, -60, -290, 1.3, T, head_tilt=-10 if mode == "scan" else 0)
            ctx.anchor("crow", 50, -420)
            person(c, 230, 300, 1.1, T)
            if mode == "scan":
                e = smooth(clamp((u - 0.1) / 0.3))
                bx, by = 230, 223
                L = 120
                for sx, sy in ((-1, -1), (1, -1), (-1, 1), (1, 1)):
                    cx, cy = bx + sx * L, by + sy * L
                    c.drawLine(cx, cy, cx - sx * 40, cy, P((0, 229, 255), 255 * e, stroke=6))
                    c.drawLine(cx, cy, cx, cy - sy * 40, P((0, 229, 255), 255 * e, stroke=6))
                yy = by - L + 2 * L * ((T * 0.8) % 1)
                c.drawLine(bx - L, yy, bx + L, yy, P((0, 229, 255), 160 * e, stroke=3))
                text(c, "MATCH", bx, by + L + 70, 60, (0, 229, 255), 255 * smooth(clamp((u - 0.45) / 0.1)))
                ctx.anchor("face", bx, by - L)
            return
        if mode == "mob":
            person(c, 0, 330, 1.1, T, mask=True)
            for k in range(5):
                an = -math.pi / 2 + (k - 2) * 0.55 + 0.1 * math.sin(T + k)
                x, y = math.cos(an) * 360, 150 + math.sin(an) * 360
                crow(c, x, y, 0.6, T + k, face=1 if x < 0 else -1, caw=0.6 + 0.4 * math.sin(T * 9 + k))
            ctx.anchor("person", 0, 140)
            text(c, "DANGER", 0, 700, 70, (255, 90, 90), 255 * smooth(u / 0.3))
            return
        if mode == "spread":
            pts = [(-300, -300), (250, -330), (-350, 120), (300, 80), (0, -60), (-60, 420), (330, 450)]
            e = smooth(clamp(u / 0.8))
            for i, (x, y) in enumerate(pts):
                crow(c, x, y, 0.5, T + i, face=1 if x < 0 else -1)
            for i in range(1, len(pts)):
                p = clamp(e * (len(pts) - 1) - (i - 1))
                if p <= 0:
                    continue
                x0, y0 = pts[(i - 1) // 2 * 2 if i > 1 else 0]
                x1, y1 = pts[i]
                c.drawLine(x0 + 40, y0 - 40, x0 + 40 + (x1 - x0) * p, y0 - 40 + (y1 - y0) * p, P((255, 212, 0), 220, stroke=5))
                if p >= 1:
                    c.drawCircle(x1 + 40, y1 - 90, 24, glow((255, 212, 0), 10, 220))
                    text(c, "!", x1 + 40, y1 - 72, 44, (40, 30, 0), 255)
            ctx.anchor("crow", pts[4][0] + 40, pts[4][1] - 60)
            return
        crow(c, 0, -290, 1.3, T)
        e = smooth(clamp(u / 0.7))
        yrs = 1 + int(4 * e)
        text(c, f"{yrs}+ YEARS", 0, 600, 120, (255, 255, 255), 255, glow_col=(0, 0, 0))
        ctx.anchor("crow", 100, -420)


# ------------------------------------------------------------------ gecko ---
def gecko(c, x, y, s, T, walk=1.0, face=1, a=255, rot=0.0):
    c.save(); c.translate(x, y); c.rotate(rot); c.scale(s * face, s)
    col = (120, 200, 90)
    for k, (lx, side) in enumerate(((-90, -1), (-90, 1), (70, -1), (70, 1))):
        ph = T * 6 * walk + k * math.pi / 2 + (math.pi if side > 0 else 0)
        fx, fy = lx + 25 * math.sin(ph), side * 95
        c.drawLine(lx, side * 20, fx, fy, P(mix(col, (0, 0, 0), 0.15), a, stroke=16))
        for t in range(5):
            an = math.radians(-60 + t * 30) * side + (math.pi / 2 * side)
            tx, ty = fx + math.cos(an) * 28, fy + math.sin(an) * 28
            c.drawLine(fx, fy, tx, ty, P(mix(col, (0, 0, 0), 0.15), a, stroke=6))
            c.drawCircle(tx, ty, 8, P(mix(col, (255, 255, 200), 0.3), a))
    tail = [(-140 - j * 40, 30 * math.sin(T * 3 - j * 0.6) * j / 5) for j in range(7)]
    c.drawPath(smooth_path([(-120, 0)] + tail, False), P(col, a, stroke=34))
    c.drawPath(blob(0, 0, 150, 42, 0.02, T, n=22), rad((0, -20), 160, [mix(col, (255, 255, 200), 0.4) + (a,), col + (a,), mix(col, (0, 60, 20), 0.4) + (a,)], [0, 0.5, 1]))
    for k in range(6):
        c.drawCircle(-100 + k * 40, 0, 7, P((230, 160, 60), a))
    c.drawPath(blob(170, 0, 60, 46, 0.02, T, n=18, seed=2), rad((165, -15), 70, [mix(col, (255, 255, 200), 0.4) + (a,), col + (a,)], [0, 1]))
    for sy in (-1, 1):
        c.drawCircle(185, sy * 30, 16, P((255, 200, 60), a)); c.drawLine(185, sy * 30 - 12, 185, sy * 30 + 12, P((20, 20, 20), a, stroke=5))
    c.restore()


@scene("animals.gecko")
def gecko_scene(ctx):
    """args: mode (ceiling|toe|setae|weak|strong)."""
    a = ctx.a
    c, T, u = ctx.c, ctx.T, ctx.u
    mode = a("mode", "ceiling")
    if mode == "ceiling":
        fill_bg(c, (60, 50, 70), (30, 25, 35))
        with ctx.layer(1.0):
            c.drawRect(skia.Rect(-1800, -1000, 1800, -260), lin((0, -1000), (0, -260), [(230, 225, 215), (200, 195, 185)]))
            c.drawRect(skia.Rect(-1800, -270, 1800, -250), P((170, 165, 155)))
            c.drawLine(300, -250, 300, -60, P((60, 60, 60), 255, stroke=4))  # lamp
            c.drawCircle(300, -30, 40, glow((255, 230, 160), 25, 255))
            x = -380 + 600 * u
            c.save(); c.scale(1, -1)
            gecko(c, x, 160, 1.1, T, walk=1.0)
            c.restore()
            ctx.anchor("gecko", x + 150, -100)
        return
    if mode == "toe":
        bg.studio(ctx, (20, 40, 30), accent=(150, 255, 150))
        with ctx.layer(1.0):
            c.drawPath(blob(0, -40, 300, 220, 0.03, T, n=26), rad((-60, -120), 340, [(170, 230, 130), (90, 170, 70), (50, 110, 40)], [0, 0.6, 1]))
            for k in range(9):  # lamellae ridges
                yy = -200 + k * 40
                w = 260 * math.sqrt(max(0, 1 - ((yy + 40) / 230) ** 2))
                c.drawArc(skia.Rect(-w, yy - 30, w, yy + 30), 20, 140, False, P((230, 250, 200), 200, stroke=8))
            e = smooth(clamp((u - 0.3) / 0.3))
            c.drawCircle(0, 0, 80, P((255, 255, 255), 230 * e, stroke=8))
            ctx.anchor("toe", 0, -80)
        return
    bg.studio(ctx, (10, 25, 40), accent=(0, 229, 255))
    with ctx.layer(1.0):
        wall = -420
        c.drawRect(skia.Rect(-1800, -1100, 1800, wall), lin((0, -900), (0, wall), [(120, 130, 150), (170, 180, 200)]))
        r = random.Random(3)
        n = 1 if mode == "weak" else (40 if mode == "setae" else 60)
        for k in range(n):
            x0 = 0 if n == 1 else -480 + k * 960 / (n - 1)
            pts = [(x0 + 10 * math.sin(k + j), 300 - j * 110) for j in range(7)]
            pts[-1] = (pts[-1][0], wall + 20)
            c.drawPath(smooth_path(pts, False), P((170, 240, 150), 230, stroke=10 if n == 1 else 5))
            for b in range(5):  # spatula tips
                c.drawCircle(pts[-1][0] - 12 + b * 6, wall + 6, 5, P((220, 255, 200), 230))
            if mode != "setae" or k % 4 == 0:
                tw = 0.5 + 0.5 * math.sin(T * 5 + k)
                c.drawCircle(pts[-1][0], wall + 2, 10, glow((0, 229, 255), 6, 200 * tw))
        e = smooth(clamp((u - 0.2) / 0.4))
        if mode == "weak":
            arrow(c, 0, wall + 140, 0, wall + 140 - 60 * e, (0, 229, 255), 255)
            text(c, "TINY FORCE", 0, 560, 90, (255, 255, 255), 255 * e, glow_col=(0, 120, 200))
        elif mode == "strong":
            for k in range(8):
                arrow(c, -420 + k * 120, wall + 200, -420 + k * 120, wall + 200 - 110 * e, (0, 229, 255), 230)
            text(c, "x MILLIONS", 0, 560, 100, (255, 255, 255), 255 * e, glow_col=(0, 120, 200))
        else:
            text(c, "MILLIONS OF HAIRS", 0, 560, 80, (255, 255, 255), 255 * e, glow_col=(0, 120, 200))
        ctx.anchor("tip", 0, wall + 30)


# --------------------------------------------------------------- wood frog ---
def frog(c, x, y, s, T, a=255, ice=0.0, hop=0.0, sleep=False):
    c.save(); c.translate(x, y - 120 * math.sin(math.pi * hop)); c.scale(s, s)
    col = mix((170, 120, 70), (170, 200, 230), ice * 0.7)
    for side in (-1, 1):
        c.drawPath(blob(side * 110, 60, 70, 45, 0.04, T, n=14, seed=3 + side), P(mix(col, (0, 0, 0), 0.2), a))
    c.drawPath(blob(0, 0, 150, 100, 0.02, T * (1 - ice), n=24), rad((-30, -50), 180, [mix(col, (255, 255, 255), 0.35) + (a,), col + (a,), mix(col, (40, 20, 0), 0.45) + (a,)], [0, 0.55, 1]))
    c.drawOval(skia.Rect(-110, -40, 110, 90), P(mix((240, 225, 200), (220, 235, 250), ice), a * 0.6))
    c.drawPath(smooth_path([(-120, -50), (-40, -60), (20, -40), (-60, -20)]), P((70, 45, 30), a * 0.8))  # dark mask
    for side in (-1, 1):
        ex = side * 60
        c.drawCircle(ex, -85, 36, P(col, a))
        if sleep or ice > 0.5:
            c.drawArc(skia.Rect(ex - 20, -95, ex + 20, -75), 10, 160, False, P((40, 30, 30), a, stroke=5))
        else:
            c.drawCircle(ex, -85, 22, P((250, 250, 240), a)); c.drawCircle(ex + 4, -85, 12, P((20, 20, 20), a))
    c.drawArc(skia.Rect(-70, -40, 70, 20), 20, 140, False, P((80, 40, 30), a, stroke=5))
    if ice > 0:
        r = random.Random(2)
        for k in range(18):
            ix, iy = r.uniform(-140, 140), r.uniform(-90, 90)
            c.save(); c.translate(ix, iy); c.rotate(r.uniform(0, 60))
            for j in range(3):
                c.rotate(60)
                c.drawLine(-14, 0, 14, 0, P((255, 255, 255), 220 * ice, stroke=3))
            c.restore()
        c.drawPath(blob(0, 0, 175, 125, 0.08, 0, n=10, seed=9), P((200, 230, 255), 90 * ice))
        c.drawPath(blob(0, 0, 175, 125, 0.08, 0, n=10, seed=9), P((240, 250, 255), 200 * ice, stroke=4))
    c.restore()


@scene("animals.frog")
def frog_scene(ctx):
    """args: mode (freeze|stopped|glucose|thaw|winter)."""
    a = ctx.a
    c, T, u = ctx.c, ctx.T, ctx.u
    mode = a("mode", "freeze")
    if mode == "glucose":
        bg.studio(ctx, (15, 30, 50), accent=(150, 220, 255))
        with ctx.layer(1.0):
            r = random.Random(4)
            for k in range(6):
                x, y = -320 + (k % 3) * 320, -200 + (k // 3) * 380
                c.drawPath(blob(x, y, 130, 120, 0.06, T * 0.3, n=20, seed=k), rad((x - 30, y - 30), 160, [(255, 210, 200), (220, 130, 130)]))
                c.drawCircle(x, y, 30, P((160, 60, 90)))
                for j in range(8):  # glucose hexagons around and inside
                    an = j * 0.785 + T * 0.4
                    gx, gy = x + math.cos(an) * 85, y + math.sin(an) * 75
                    from .micro import hexring
                    hexring(c, gx, gy, 14, T, (255, 220, 80))
            for k in range(14):  # ice crystals kept outside
                x = r.uniform(-520, 520); y = r.uniform(-700, 650)
                c.save(); c.translate(x, y); c.rotate(T * 10 + k * 20)
                for j in range(3):
                    c.rotate(60); c.drawLine(-22, 0, 22, 0, P((220, 240, 255), 220, stroke=4))
                c.restore()
            text(c, "GLUCOSE", 0, 600, 90, (255, 220, 80), 255 * smooth(u / 0.3), glow_col=(120, 80, 0))
            ctx.anchor("cell", 0, -330)
        return
    winter = mode in ("freeze", "stopped", "winter")
    if winter:
        bg.sky(ctx, (150, 170, 200), (225, 235, 245), sun=(-320, -650, (255, 255, 250)), clouds=False, ground=((235, 240, 250), 420))
    else:
        bg.sky(ctx, (90, 160, 220), (210, 230, 210), sun=(-320, -650, (255, 245, 220)), clouds=True, ground=((110, 160, 80), 420))
    with ctx.layer(1.0):
        ice = 1.0
        hop = 0.0
        if mode == "freeze":
            ice = smooth(clamp((u - 0.1) / 0.5))
        elif mode == "thaw":
            ice = 1 - smooth(clamp((u - 0.05) / 0.4))
            if u > 0.55:
                hop = clamp(((u - 0.55) * 3) % 1)
        frog(c, 0 + (200 * clamp((u - 0.55) / 0.45) if mode == "thaw" else 0), 300, 1.3, T, ice=ice, hop=hop, sleep=mode == "winter")
        ctx.anchor("frog", 120, 120)
        if winter:
            r = random.Random(3)
            for k in range(60):
                x = (r.uniform(-700, 700) + 20 * math.sin(T + k)) % 1400 - 700
                y = (r.uniform(-1000, 1000) + T * 80 * r.uniform(0.5, 1.2)) % 2000 - 1000
                c.drawCircle(x, y, r.uniform(3, 7), P((255, 255, 255), 220))
        if mode == "stopped":
            from .sea import heart_shape
            heart_shape(c, -300, 600, 50, (170, 170, 200), 255)
            c.drawLine(-200, 600, 400, 600, P((150, 255, 200), 255, stroke=6))
            text(c, "0 BPM", 300, 700, 70, (255, 255, 255), 255)
        if mode == "thaw" and u > 0.4:
            from .sea import heart_shape
            k = 1 + 0.25 * math.exp(-((T * 1.2) % 1) * 8)
            heart_shape(c, -330, 620, 46 * k, (255, 80, 100), 255)


# ---------------------------------------------------------------- axolotl ---
def axolotl(c, x, y, s, T, a=255, limb=1.0, face=1, glow_stump=0.0):
    c.save(); c.translate(x, y); c.scale(s * face, s)
    col = (255, 175, 190)
    tail = [(-150 - j * 45, 30 * math.sin(T * 2 - j * 0.6) * j / 6) for j in range(7)]
    c.drawPath(smooth_path([(-120, 0)] + tail, False), P(mix(col, (255, 255, 255), 0.2), a * 0.8, stroke=50))
    legs = [(-90, 1, 1.0), (80, 1, limb), (-90, -1, 1.0), (80, -1, 1.0)]
    for lx, side, L in legs:
        if side < 0:
            continue
        ph = T * 2 + lx
        ex, ey = lx + 10 * math.sin(ph), 40 + 70 * L
        if L > 0.02:
            c.drawLine(lx, 40, ex, ey, P(mix(col, (200, 100, 120), 0.2), a, stroke=22))
            for t in range(4):
                c.drawLine(ex, ey, ex - 18 + t * 12, ey + 22 * L, P(mix(col, (200, 100, 120), 0.2), a, stroke=7))
        if L < 1 and glow_stump > 0:
            c.drawCircle(lx, 45, 30, glow((150, 255, 220), 14, 230 * glow_stump))
    c.drawPath(blob(0, 0, 150, 60, 0.02, T, n=22), rad((0, -25), 170, [mix(col, (255, 255, 255), 0.45) + (a,), col + (a,), mix(col, (180, 70, 100), 0.4) + (a,)], [0, 0.55, 1]))
    c.drawPath(blob(160, -10, 85, 65, 0.02, T, n=20, seed=3), rad((150, -30), 100, [mix(col, (255, 255, 255), 0.45) + (a,), col + (a,)], [0, 1]))
    for k in range(3):  # feathery gills
        for side in (-1, 1):
            base = (130, -50 + side * 10)
            an = math.radians(-140 + k * 25 + 6 * math.sin(T * 2 + k)) if side < 0 else math.radians(-120 + k * 25 + 6 * math.sin(T * 2 + k))
            tip = (base[0] + math.cos(an) * 110, base[1] + math.sin(an) * 110)
            c.drawLine(*base, *tip, P((230, 80, 120), a, stroke=12))
            for j in range(5):
                q = (base[0] + (tip[0] - base[0]) * j / 5, base[1] + (tip[1] - base[1]) * j / 5)
                c.drawLine(*q, q[0] - 14, q[1] - 14, P((240, 110, 150), a, stroke=4))
    c.drawCircle(200, -30, 10, P((30, 20, 30), a))
    c.drawArc(skia.Rect(185, 0, 245, 30), 10, 150, False, P((160, 60, 90), a, stroke=5))
    c.restore()


@scene("animals.axolotl")
def axolotl_scene(ctx):
    """args: mode (swim|regrow|blastema|lab)."""
    a = ctx.a
    c, T, u = ctx.c, ctx.T, ctx.u
    mode = a("mode", "swim")
    if mode == "blastema":
        bg.studio(ctx, (20, 30, 45), accent=(150, 255, 220))
        with ctx.layer(1.0):
            c.drawRoundRect(skia.Rect(-600, -160, 0, 160), 80, 80, rad((-300, -60), 500, [(255, 200, 210), (220, 140, 160)]))
            e = smooth(clamp(u / 0.7))
            r = random.Random(5)
            for k in range(70):
                tx, ty = r.uniform(30, 160), r.uniform(-130, 130)
                sx, sy = r.uniform(-500, -80), r.uniform(-140, 140)
                x, y = sx + (tx - sx) * e, sy + (ty - sy) * e
                c.drawCircle(x, y, 16, rad((x - 4, y - 4), 18, [(200, 255, 230), (90, 200, 170)]))
            c.drawCircle(95, 0, 170, glow((150, 255, 220), 50, 120 * e))
            ctx.anchor("blastema", 95, -150)
            text(c, "BLASTEMA", 0, 560, 100, (150, 255, 220), 255 * e, glow_col=(0, 100, 80))
        return
    if mode == "lab":
        bg.studio(ctx, (20, 25, 40), accent=(0, 229, 255))
        with ctx.layer(1.0):
            c.drawRoundRect(skia.Rect(-420, 0, 420, 420), 30, 30, P((200, 230, 255), 60))
            c.drawRoundRect(skia.Rect(-420, 0, 420, 420), 30, 30, P((200, 230, 255), 160, stroke=6))
            axolotl(c, -40 + 60 * math.sin(T * 0.4), 220, 0.9, T)
            # microscope
            c.drawRoundRect(skia.Rect(250, -520, 330, -150), 30, 30, P((230, 230, 235)))
            c.drawRect(skia.Rect(240, -170, 340, -110), P((60, 60, 70)))
            c.drawLine(290, -520, 340, -600, P((230, 230, 235), 255, stroke=40))
            c.drawCircle(290, -90, 30, glow((0, 229, 255), 20, 200))
            ctx.anchor("axo", 100, 120)
        return
    bg.ocean(ctx, 0.3, floor=True)
    with ctx.layer(1.0):
        limb = 1.0
        gs = 0.0
        if mode == "regrow":
            limb = smooth(clamp((u - 0.15) / 0.7))
            gs = 1 - limb
        x = -40 + 30 * math.sin(T * 0.4)
        axolotl(c, x, 60, 1.6, T, limb=limb, glow_stump=gs)
        ctx.anchor("axo", x + 250, -80)
        ctx.anchor("limb", x + 130, 200)
