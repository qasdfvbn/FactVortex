"""History: Giza desert and pyramid construction, a stylised Egyptian queen, Moon landing,
landmarks. Characters are generic stylisations, not portraits."""
import math
import random

import skia

from . import bg, scene
from .base import P, blob, clamp, eye, glow, lin, mix, rad, shadow, smooth, smooth_path, text


def desert(ctx, sunset=False):
    if sunset:
        bg.sky(ctx, (60, 50, 120), (255, 160, 90), sun=(260, -300, (255, 200, 120)), clouds=False,
               hills=[((200, 130, 80), 360, 70, 0.3)], ground=((220, 160, 95), 520))
    else:
        bg.sky(ctx, (60, 140, 220), (240, 220, 170), sun=(-320, -620, (255, 240, 200)), clouds=False,
               hills=[((225, 180, 120), 360, 70, 0.3)], ground=((230, 185, 120), 520))


def pyramid(c, x, y, w, h, built=1.0, weathered=0.0, T=0.0, casing=True):
    """Pyramid rising course by course (built 0..1). Smooth white casing when new; stepped and
    sand-coloured when weathered."""
    n = 18
    rows = int(n * built + 0.999)
    for r in range(rows):
        frac = 1 if r < int(n * built) else (n * built) % 1
        y0 = y - r * h / n
        hw = w / 2 * (1 - r / n)
        hw2 = w / 2 * (1 - (r + 1) / n)
        p = skia.Path()
        p.moveTo(x - hw, y0); p.lineTo(x + hw, y0); p.lineTo(x + hw2, y0 - h / n * frac); p.lineTo(x - hw2, y0 - h / n * frac); p.close()
        new = mix((245, 235, 215), (225, 180, 115), weathered)
        c.drawPath(p, lin((x - hw, 0), (x + hw, 0), [mix(new, (255, 255, 255), 0.1), new, mix(new, (120, 80, 40), 0.45)], [0, 0.55, 0.56]))
        if weathered > 0.3 or not casing:
            c.drawLine(x - hw, y0, x + hw, y0, P((140, 100, 60), 160 * weathered, stroke=3))
    if weathered > 0:
        r = random.Random(3)
        for k in range(30):
            px, py = x + r.uniform(-w * 0.35, w * 0.35), y - r.uniform(0, h * 0.5)
            if abs(px - x) < (w / 2) * (1 - (y - py) / h):
                c.drawCircle(px, py, r.uniform(4, 10), P((150, 110, 60), 120 * weathered))
    if built < 1:  # blocks hauled up a ramp
        top = int(n * built)
        ry = y - top * h / n
        rx = x - w / 2 * (1 - top / n)
        c.drawLine(x - w * 0.8, y, rx, ry, P((190, 150, 100), 255, stroke=26))
        for k in range(3):
            f = ((T * 0.25) + k / 3) % 1
            bx, by = x - w * 0.8 + (rx - x + w * 0.8) * f, y + (ry - y) * f
            c.drawRect(skia.Rect(bx - 22, by - 44, bx + 22, by - 12), P((240, 225, 200)))


def queen(c, x, y, s, T, gaze=(0.3, 0.0), a=255, smile=0.5):
    """Stylised Egyptian queen (front view, big eyes, gold headdress with a cobra crest)."""
    c.save(); c.translate(x, y + 4 * math.sin(T * 1.5)); c.scale(s, s)
    skin, hair, gold = (198, 146, 104), (25, 22, 38), (240, 190, 60)
    c.drawPath(smooth_path([(-200, -150), (0, -290), (200, -150), (230, 220), (120, 260), (-120, 260), (-230, 220)]), P(hair, a))
    c.drawPath(smooth_path([(-150, 210), (0, 170), (150, 210), (260, 380), (-260, 380)]), lin((0, 200), (0, 380), [(255, 255, 255), (220, 220, 230)]))
    for k in range(4):  # broad collar
        c.drawArc(skia.Rect(-170 + k * 8, 150 + k * 22, 170 - k * 8, 290 + k * 22), 20, 140, False,
                  P([(240, 190, 60), (40, 120, 200), (200, 60, 60), (240, 190, 60)][k], a, stroke=16))
    c.drawRect(skia.Rect(-55, 100, 55, 190), P(mix(skin, (0, 0, 0), 0.15), a))
    c.drawOval(skia.Rect(-150, -170, 150, 170), rad((-50, -70), 260, [mix(skin, (255, 255, 255), 0.2), skin, mix(skin, (0, 0, 0), 0.25)], [0, 0.6, 1]))
    c.drawRect(skia.Rect(-165, -175, 165, -120), lin((0, -175), (0, -120), [(255, 220, 110), gold, (170, 120, 30)]))
    for k in range(-4, 5):
        c.drawLine(k * 36, -172, k * 36, -124, P((140, 90, 20), a, stroke=4))
    c.drawPath(smooth_path([(-18, -130), (-22, -210), (0, -250), (22, -210), (18, -130)]), P(gold, a))
    c.drawCircle(0, -230, 14, glow((80, 200, 255), 8, a))
    for ex in (-62, 62):
        eye(c, ex, -30, 34, T, gaze, seed=1, iris=(70, 45, 25))
        c.drawLine(ex + (40 if ex > 0 else -40), -30, ex + (80 if ex > 0 else -80), -44, P(hair, a, stroke=9))
        c.drawArc(skia.Rect(ex - 40, -80, ex + 40, -48), 200, 140, False, P(hair, a, stroke=8))
    c.drawArc(skia.Rect(-35, 60, 35, 60 + 30 * smile + 6), 10, 160, False, P((150, 60, 60), a, stroke=7))
    for ex in (-95, 95):
        c.drawCircle(ex, 40, 26, glow((255, 120, 120), 16, 70))
    c.restore()


@scene("history.pyramid")
def pyramid_scene(ctx):
    """Giza: the Great Pyramid rising (args.build: [b0, b1], weathered, sunset, queen)."""
    a = ctx.a
    desert(ctx, a("sunset", False))
    c, T, u = ctx.c, ctx.T, ctx.u
    b0, b1 = a("build", [1, 1])
    built = b0 + (b1 - b0) * smooth(clamp(u / 0.85))
    with ctx.layer(0.6):
        for dx, s in ((-420, 0.45), (380, 0.55)):
            pyramid(c, dx, 530, 520 * s * 1.6, 330 * s * 1.6, 1, max(0.6, a("weathered", 0)), T)
    with ctx.layer(1.0):
        pyramid(c, a("px", 0), 600, 900, 580, built, a("weathered", 0), T)
        ctx.anchor("pyramid", a("px", 0), 600 - 580 * built)
        if a("queen"):
            queen(c, -250, 330, 0.95, T, gaze=(-0.6, -0.3))
            ctx.anchor("queen", -250, 160)
        r = random.Random(2)
        for k in range(40):  # wind-blown sand
            x = ((r.uniform(-800, 800) + T * 220 * r.uniform(0.6, 1.4)) % 1800) - 900
            yy = r.uniform(450, 900)
            c.drawLine(x, yy, x + 30, yy, P((255, 230, 180), 90, stroke=3))


@scene("history.queen")
def queen_scene(ctx):
    a = ctx.a
    desert(ctx, True)
    c, T, u = ctx.c, ctx.T, ctx.u
    with ctx.layer(0.6):
        pyramid(c, 330, 560, 520, 340, 1, 0.8, T)
    with ctx.layer(1.0):
        queen(c, -40, 80, 1.35, T, gaze=tuple(a("gaze", (0.25, 0.05))))
        ctx.anchor("queen", 120, -260)
        if a("year"):
            text(c, a("year"), 0, 600, 120, (255, 230, 170), 255 * smooth(u / 0.3), glow_col=(255, 140, 40))


def moon_ground(ctx):
    bg.space(ctx, stars=True)
    c, T = ctx.c, ctx.T
    with ctx.layer(0.2):
        c.drawCircle(300, -520, 120, rad((260, -560), 160, [(120, 180, 255), (30, 80, 170), (10, 30, 80)], [0, 0.6, 1]))
        c.drawPath(blob(290, -540, 60, 30, 0.2, 0, n=12, seed=3), P((80, 170, 90), 200))
        c.drawCircle(300, -520, 140, glow((120, 180, 255), 20, 90))
    with ctx.layer(1.0):
        pts = [(-1400 + 2800 * k / 40, 360 + 25 * math.sin(k * 0.8) + 15 * math.sin(k * 2.3)) for k in range(41)]
        p = skia.Path(); p.moveTo(-1400, 1600)
        for q in pts:
            p.lineTo(*q)
        p.lineTo(1400, 1600); p.close()
        c.drawPath(p, lin((0, 340), (0, 1100), [(175, 175, 180), (90, 90, 100)]))
        r = random.Random(8)
        for k in range(14):
            x, y, rr = r.uniform(-700, 700), r.uniform(440, 950), r.uniform(20, 70)
            c.drawOval(skia.Rect(x - rr, y - rr * 0.3, x + rr, y + rr * 0.3), P((120, 120, 128)))
            c.drawOval(skia.Rect(x - rr * 0.8, y - rr * 0.22, x + rr * 0.8, y + rr * 0.2), P((150, 150, 158)))


def astronaut(c, x, y, s, T, plant=1.0, a=255):
    c.save(); c.translate(x, y + 6 * abs(math.sin(T * 1.6))); c.scale(s, s)
    white, grey = (240, 240, 245), (170, 170, 180)
    c.drawRoundRect(skia.Rect(-95, -30, -60, 70), 20, 20, P(grey, a))  # backpack
    c.drawRoundRect(skia.Rect(-60, -40, 60, 120), 40, 40, P(white, a))
    for lx in (-35, 35):
        c.drawRoundRect(skia.Rect(lx - 24, 100, lx + 24, 210), 20, 20, P(white, a))
        c.drawRoundRect(skia.Rect(lx - 30, 190, lx + 30, 220), 12, 12, P(grey, a))
    c.drawCircle(0, -95, 70, P(white, a))
    c.drawOval(skia.Rect(-20, -140, 62, -60), lin((0, -140), (0, -60), [(255, 210, 120), (200, 120, 40)]))
    c.drawOval(skia.Rect(0, -130, 30, -110), P((255, 255, 255), 150))
    c.save(); c.translate(50, -10); c.rotate(-60 + 50 * plant)
    c.drawRoundRect(skia.Rect(-18, 0, 18, 110), 18, 18, P(white, a))
    c.restore()
    c.restore()


@scene("history.moon_landing")
def moon_landing(ctx):
    a = ctx.a
    moon_ground(ctx)
    c, T, u = ctx.c, ctx.T, ctx.u
    with ctx.layer(1.0):
        from .icons import icon
        icon(c, "lander", 260, 230, 230, T)
        plant = smooth(clamp((u - 0.2) / 0.4))
        fx, fy = -120, 420 - 300 * plant
        c.drawLine(fx, 420, fx, fy, P((200, 200, 210), 255, stroke=10))
        if plant > 0.3:
            w = 170 * smooth((plant - 0.3) / 0.7)
            for k in range(6):
                c.drawRect(skia.Rect(fx, fy + k * 18, fx + w, fy + k * 18 + 18), P((200, 50, 50) if k % 2 == 0 else (245, 245, 245)))
            c.drawRect(skia.Rect(fx, fy, fx + w * 0.4, fy + 54), P((40, 60, 150)))
        astronaut(c, -300, 180, 1.25, T, plant)
        r = random.Random(1)
        for k in range(8):  # slow lunar dust
            ph = (T * 0.4 + k / 8) % 1
            c.drawCircle(-300 + r.uniform(-60, 60), 440 - 90 * math.sin(ph * math.pi), 6, P((200, 200, 205), 160 * (1 - ph)))
        ctx.anchor("flag", fx + 80, fy)
        if a("year"):
            text(c, a("year"), 0, 600, 130, (255, 255, 255), 255 * smooth(u / 0.3), glow_col=(0, 229, 255))


def college(c, x, y, s, T, a=255):
    """Gothic college quad: hall with pointed windows, spires and a gate tower."""
    c.save(); c.translate(x, y); c.scale(s, s)
    stone, dark = (225, 200, 150), (170, 145, 100)
    c.drawRect(skia.Rect(-420, -260, 420, 0), lin((0, -260), (0, 0), [stone, dark]))
    for k in range(-3, 4):
        wx = k * 115
        win = skia.Path(); win.moveTo(wx - 30, -40); win.lineTo(wx - 30, -170); win.quadTo(wx, -230, wx + 30, -170); win.lineTo(wx + 30, -40); win.close()
        glow_on = 0.5 + 0.5 * math.sin(T * 0.8 + k)
        c.drawPath(win, P(mix((60, 70, 100), (255, 210, 130), glow_on * 0.6), a))
    for k in range(-4, 5):  # battlements
        c.drawRect(skia.Rect(k * 95 - 25, -300, k * 95 + 25, -260), P(stone, a))
    for sx in (-420, 420):
        c.drawRect(skia.Rect(sx - 50, -430, sx + 50, 0), lin((0, -430), (0, 0), [stone, dark]))
        sp = skia.Path(); sp.moveTo(sx - 55, -430); sp.lineTo(sx, -620); sp.lineTo(sx + 55, -430); sp.close()
        c.drawPath(sp, P((150, 130, 100), a))
    c.drawRect(skia.Rect(-90, -560, 90, 0), lin((0, -560), (0, 0), [mix(stone, (255, 255, 255), 0.1), dark]))
    door = skia.Path(); door.moveTo(-50, 0); door.lineTo(-50, -110); door.quadTo(0, -170, 50, -110); door.lineTo(50, 0); door.close()
    c.drawPath(door, P((70, 45, 30), a))
    c.drawCircle(0, -420, 48, P((250, 245, 230), a))
    c.drawLine(0, -420, 22 * math.cos(T * 0.5), -420 + 22 * math.sin(T * 0.5), P((40, 40, 40), a, stroke=5))
    for k in range(4):
        sp = skia.Path(); sp.moveTo(-90 + k * 60, -560); sp.lineTo(-60 + k * 60, -660); sp.lineTo(-30 + k * 60, -560); sp.close()
        c.drawPath(sp, P((150, 130, 100), a))
    c.restore()


def scholar(c, x, y, s, T, seed=0, a=255):
    c.save(); c.translate(x, y + 3 * math.sin(T * 2 + seed)); c.scale(s, s)
    c.drawPath(smooth_path([(-40, 0), (-30, -120), (30, -120), (40, 0)]), P((40, 30, 60), a))
    c.drawCircle(0, -150, 34, P((230, 190, 160), a))
    c.drawRect(skia.Rect(-38, -190, 38, -175), P((30, 30, 40), a))
    c.drawRect(skia.Rect(-20, -95, 40, -60), P((200, 60, 50), a))
    c.drawLine(10, -95, 10, -60, P((250, 230, 200), a, stroke=3))
    c.restore()


@scene("history.oxford")
def oxford(ctx):
    a = ctx.a
    bg.sky(ctx, (110, 150, 200), (230, 220, 200), sun=(-330, -600, (255, 240, 210)),
           hills=[((110, 140, 100), 400, 50, 0.3)], ground=((100, 140, 80), 560))
    c, T, u = ctx.c, ctx.T, ctx.u
    with ctx.layer(1.0):
        college(c, 0, 560, 1.05, T)
        for k in range(4):
            scholar(c, -330 + k * 210 + 20 * math.sin(T * 0.5 + k), 760, 0.9, T, seed=k)
        ctx.anchor("college", 0, -40)
        if a("year"):
            text(c, a("year"), 0, -330, 120, (255, 255, 255), 255 * smooth(u / 0.3), glow_col=(60, 60, 120))


@scene("history.tenochtitlan")
def tenochtitlan(ctx):
    """Island city on a lake: twin-temple pyramid, causeways, canoes."""
    a = ctx.a
    bg.sky(ctx, (90, 160, 220), (240, 225, 190), sun=(330, -620, (255, 240, 200)),
           hills=[((110, 130, 140), 180, 140, 0.2), ((90, 120, 110), 280, 80, 0.35)], ground=((70, 140, 170), 300))
    c, T, u = ctx.c, ctx.T, ctx.u
    rise = smooth(clamp(u / 0.6)) if a("build", True) else 1.0
    with ctx.layer(1.0):
        c.drawOval(skia.Rect(-520, 360, 520, 640), P((215, 195, 150)))
        c.drawRect(skia.Rect(-900, 485, -500, 510), P((200, 180, 140)))
        c.drawRect(skia.Rect(500, 485, 900, 510), P((200, 180, 140)))
        r = random.Random(2)
        for k in range(16):  # houses
            hx, hy = r.uniform(-450, 450), r.uniform(430, 580)
            if abs(hx) < 200 and hy < 520:
                continue
            c.drawRect(skia.Rect(hx - 28, hy - 30 * rise, hx + 28, hy), P((235, 225, 200)))
            c.drawRect(skia.Rect(hx - 30, hy - 34 * rise, hx + 30, hy - 26 * rise), P((190, 120, 80)))
        # stepped twin-temple pyramid
        for k in range(6):
            w = 330 - k * 45
            yy = 470 - k * 55 * rise
            c.drawRect(skia.Rect(-w, yy - 55 * rise, w, yy), lin((0, yy - 55), (0, yy), [(235, 220, 190), (190, 170, 135)]))
        c.drawRect(skia.Rect(-40, 470 - 330 * rise, 40, 470), P((200, 180, 140)))
        top = 470 - 330 * rise
        for sx, col in ((-75, (60, 110, 200)), (75, (200, 60, 50))):
            c.drawRect(skia.Rect(sx - 55, top - 110 * rise, sx + 55, top), P((240, 235, 220)))
            c.drawRect(skia.Rect(sx - 60, top - 140 * rise, sx + 60, top - 105 * rise), P(col))
        for k in range(3):  # canoes
            x = ((T * 40 + k * 400) % 1600) - 800
            c.drawOval(skia.Rect(x - 50, 680 + k * 40, x + 50, 700 + k * 40), P((120, 80, 50)))
        ctx.anchor("temple", 0, top - 140)
        if a("year"):
            text(c, a("year"), 0, -330, 120, (255, 255, 255), 255 * smooth(u / 0.3), glow_col=(60, 60, 120))


def eiffel(c, x, base, h, T, heat=0.0, lean=0.0, a=255, snow=0.0):
    """Lattice tower (four tapered legs, platforms, criss-cross bracing). heat tints it warm."""
    col = mix((120, 90, 60), (255, 140, 60), heat * 0.6)
    pt = P(col, a, stroke=7)
    thin = P(col, a * 0.8, stroke=3)

    def half(yfrac):  # half-width at a height fraction (concave profile)
        return 300 * (1 - yfrac) ** 2.2 + 14

    def X(yf, side):
        return x + side * half(yf) + lean * yf * yf * 40
    levels = [0, 0.12, 0.3, 0.55, 0.85, 1.0]
    for side in (-1, 1):
        pts = [(X(yf / 40, side), base - h * yf / 40) for yf in range(41)]
        c.drawPath(smooth_path(pts, False), P(col, a, stroke=12))
    for i in range(len(levels) - 1):
        y0, y1 = levels[i], levels[i + 1]
        for k in range(6):
            ya = y0 + (y1 - y0) * k / 6
            yb = y0 + (y1 - y0) * (k + 1) / 6
            c.drawLine(X(ya, -1), base - h * ya, X(yb, 1), base - h * yb, thin)
            c.drawLine(X(ya, 1), base - h * ya, X(yb, -1), base - h * yb, thin)
    for yf, wpad in ((0.12, 40), (0.3, 24), (0.75, 12)):
        y = base - h * yf
        c.drawRect(skia.Rect(X(yf, -1) - wpad, y - 16, X(yf, 1) + wpad, y + 6), P(mix(col, (0, 0, 0), 0.2), a))
    arch = skia.Path(); arch.moveTo(X(0, -1) + 40, base); arch.quadTo(x, base - h * 0.2, X(0, 1) - 40, base)
    c.drawPath(arch, pt)
    c.drawLine(X(1, 0) + lean * 40, base - h, X(1, 0) + lean * 40, base - h - 60, P(col, a, stroke=6))
    if heat > 0:
        c.drawPath(smooth_path([(X(yf / 20, 1), base - h * yf / 20) for yf in range(21)], False), glow((255, 120, 40), 20, 160 * heat))
    if snow > 0:
        for yf in (0.12, 0.3, 0.75):
            y = base - h * yf
            c.drawRect(skia.Rect(X(yf, -1) - 30, y - 26, X(yf, 1) + 30, y - 14), P((255, 255, 255), 255 * snow))
    return (X(1, 0) + lean * 40, base - h - 60)


@scene("history.eiffel")
def eiffel_scene(ctx):
    """args: grow (cm, exaggerated on screen), heat, lean, winter, ruler."""
    a = ctx.a
    winter = a("winter", False)
    if winter:
        bg.sky(ctx, (120, 140, 170), (210, 220, 235), clouds=True, ground=((235, 240, 250), 720))
    else:
        bg.sky(ctx, (60, 140, 230), (190, 225, 250), sun=(-380, -620, (255, 240, 180)), ground=((110, 150, 80), 720))
    c, T, u = ctx.c, ctx.T, ctx.u
    e = smooth(clamp((u - 0.15) / 0.6))
    heat = a("heat", 0.0) * e
    grow = a("grow", 0) * e
    if winter:
        grow = -a("grow", 60) * e
    with ctx.layer(1.0):
        top = eiffel(c, 0, 720, 1000 + grow, T, heat=heat, lean=a("lean", 0) * e, snow=1.0 if winter else 0.0)
        ctx.anchor("top", *top)
        if a("ruler"):
            ry0, ry1 = top[1] + 60, top[1] + 60 - grow
            c.drawLine(220, 720 - 1000 - 60, 220, ry1, P((255, 212, 0), 255, stroke=8))
            c.drawLine(190, 720 - 1000 - 60, 250, 720 - 1000 - 60, P((255, 212, 0), 255, stroke=6))
            c.drawLine(190, ry1, 250, ry1, P((255, 212, 0), 255, stroke=6))
            text(c, f"+{int(15 * e)} CM", 330, ry1 + 130, 64, (255, 255, 255), 255 * e, glow_col=(255, 120, 0))
        if winter:
            r = random.Random(3)
            for k in range(70):
                x = (r.uniform(-700, 700) + 20 * math.sin(T + k)) % 1400 - 700
                y = (r.uniform(-1000, 1000) + T * 90 * r.uniform(0.5, 1.2)) % 2000 - 1000
                c.drawCircle(x, y, r.uniform(3, 7), P((255, 255, 255), 220))
        if a("lean"):
            c.drawCircle(-380, -620, 90, glow((255, 200, 80), 40, 120))
            for k in range(5):
                ph = (T * 0.6 + k / 5) % 1
                c.drawLine(-330 + ph * 200, -560 + ph * 300 + k * 30, -290 + ph * 200, -540 + ph * 300 + k * 30, P((255, 200, 80), 200 * (1 - ph), stroke=6))
