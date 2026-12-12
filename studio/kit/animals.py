"""Stylised, procedurally animated land animals (cute 'animated feature' look):
blinking eyes, breathing, secondary motion. Each character is a function of time."""
import math

import skia

from . import bg, scene
from .base import P, blob, clamp, eye, glow, lin, mix, rad, shadow, shaded_ellipse, smooth, smooth_path, text


# -------------------------------------------------------------------- bee ---
def bee(c, x, y, s, T, angle=0.0, gaze=(0.4, 0.1), flap=1.0, seed=0):
    c.save(); c.translate(x, y); c.rotate(angle); c.scale(s, s)
    bob = 6 * math.sin(T * 5 + seed)
    c.translate(0, bob)
    # wings (fast flap: draw 2 ghost positions for motion blur)
    for k, ph in enumerate((0, 0.5)):
        fa = math.sin(T * 60 * flap + ph * math.pi) if flap else 0.3
        for side in (-1, 1):
            c.save(); c.translate(-10 * side, -60); c.rotate(side * (20 + 35 * fa)); c.scale(1, 0.55 + 0.45 * abs(fa))
            c.drawOval(skia.Rect(-38, -110, 38, 0), P((220, 240, 255), 90 if k == 0 else 50))
            c.drawOval(skia.Rect(-38, -110, 38, 0), P((255, 255, 255), 120, stroke=2))
            c.restore()
    # body
    body = skia.Rect(-95, -60, 85, 60)
    c.save(); c.clipRRect(skia.RRect.MakeOval(body))
    c.drawOval(body, rad((-30, -30), 140, [(255, 225, 90), (245, 180, 20), (170, 100, 0)], [0, 0.55, 1]))
    for k in range(3):
        sx = -60 + k * 42
        c.drawRect(skia.Rect(sx, -70, sx + 20, 70), P((35, 25, 20), 235))
    c.restore()
    c.drawPath(smooth_path([(-92, -8), (-122, 0), (-92, 8)], False), P((40, 30, 20), 255, stroke=6))
    for k in range(3):  # legs
        lx = -30 + k * 30
        sw = 6 * math.sin(T * 4 + k)
        c.drawLine(lx, 52, lx - 8 + sw, 84, P((40, 30, 20), 255, stroke=5))
    # head
    c.drawCircle(95, -10, 58, rad((80, -30), 80, [(80, 60, 40), (35, 25, 20)]))
    eye(c, 112, -22, 26, T, gaze, seed=seed, iris=(40, 30, 20))
    c.drawArc(skia.Rect(100, 8, 140, 30), 20, 120, False, P((255, 200, 200), 255, stroke=4))
    for side in (-1, 1):
        sw = 6 * math.sin(T * 3 + side)
        c.drawPath(smooth_path([(85, -60), (75 + side * 18 + sw, -110), (60 + side * 30 + sw, -130)], False), P((35, 25, 20), 255, stroke=5))
        c.drawCircle(60 + side * 30 + sw, -130, 9, P((35, 25, 20)))
    c.restore()


@scene("animals.bee_meadow")
def bee_meadow(ctx):
    """Bee loops around the subject in a sunny meadow (args.jar: show honey jar)."""
    bg.meadow(ctx)
    c, T, u = ctx.c, ctx.T, ctx.u
    with ctx.layer(1.0):
        if ctx.a("jar", True):
            from .things import jar
            jar(c, 0, 400, 0.95, T, lid=1.0)
        a = T * 1.3
        x, y = 330 * math.sin(a), -150 + 150 * math.sin(2 * a)
        vx = math.cos(a)
        bee(c, x, y, 1.2, T, angle=10 * math.cos(2 * a), gaze=(0.5 if vx > 0 else -0.5, 0.2))
        ctx.anchor("bee", x, y - 60)


@scene("animals.bee_comb")
def bee_comb(ctx):
    """Close-up: bee on honeycomb fanning its wings."""
    from .micro import enzyme_peroxide  # noqa
    c, T = ctx.c, ctx.T
    bg.warm(ctx)
    with ctx.layer(0.8):
        for i in range(-5, 6):
            for j in range(-3, 9):
                x = i * 150 + (75 if j % 2 else 0)
                yy = j * 130
                pts = [(x + 82 * math.cos(k * math.pi / 3 + math.pi / 6), yy + 82 * math.sin(k * math.pi / 3 + math.pi / 6)) for k in range(6)]
                p = skia.Path(); p.addPoly([skia.Point(*q) for q in pts], True)
                c.drawPath(p, rad((x, yy), 90, [(255, 200, 60), (190, 110, 0)]))
                c.drawPath(p, P((255, 225, 130), 255, stroke=9))
    with ctx.layer(1.0):
        bee(c, -40, -120, 1.9, T, angle=-8, gaze=(0.3, 0.4))
        ctx.anchor("bee", 120, -180)


# ----------------------------------------------------------- quadrupeds ---
SPECIES = {
    # body colour, belly, size (rx, ry), head r, ear style, snout, legs (len, thick), tail
    "wombat": dict(col=(140, 105, 80), belly=(185, 150, 120), rx=220, ry=140, head=105, ear="round", snout=0.5, leg=(60, 40), tail=0),
    "koala": dict(col=(150, 150, 160), belly=(220, 220, 225), rx=170, ry=150, head=125, ear="fluffy", snout=0.6, leg=(70, 34), tail=0, nose=(45, 45, 50)),
    "cat": dict(col=(235, 150, 70), belly=(255, 225, 190), rx=200, ry=105, head=100, ear="pointy", snout=0.3, leg=(110, 26), tail=1.2),
    "rat": dict(col=(240, 240, 245), belly=(255, 255, 255), rx=170, ry=95, head=80, ear="round_big", snout=0.9, leg=(55, 20), tail=1.8, nose=(255, 150, 170)),
    "elephant": dict(col=(150, 150, 160), belly=(170, 170, 180), rx=260, ry=180, head=140, ear="elephant", snout=0.0, leg=(160, 62), tail=0.6, trunk=True),
    "sloth": dict(col=(160, 130, 95), belly=(200, 180, 140), rx=160, ry=120, head=95, ear="none", snout=0.2, leg=(150, 26), tail=0, mask=True),
    "otter": dict(col=(110, 75, 50), belly=(200, 170, 130), rx=230, ry=90, head=85, ear="tiny", snout=0.5, leg=(40, 26), tail=1.0),
    "platypus": dict(col=(120, 80, 50), belly=(150, 110, 80), rx=200, ry=85, head=75, ear="none", snout=0.0, leg=(35, 24), tail=0.8, bill=True),
}


def quadruped(c, x, y, s, T, sp="wombat", walk=0.0, face=1, gaze=(0.4, 0.2), look=0.0, mouth=0.3, seed=0, a=255, cube=None, sleep=False):
    """Side-view stylised mammal. walk: walk-cycle speed (0 idle). face: +1 right, -1 left."""
    S = SPECIES[sp]
    col, belly = S["col"], S["belly"]
    rx, ry, hr = S["rx"], S["ry"], S["head"]
    ll, lt = S["leg"]
    c.save(); c.translate(x, y); c.scale(s * face, s)
    breathe = 1 + 0.02 * math.sin(T * 2.2 + seed)
    bob = abs(math.sin(T * walk * 2)) * 8 if walk else 0
    shadow(c, 0, ll + ry * 0.55, rx * 1.1, 80)
    c.translate(0, -bob)
    # far legs
    for k, lx in enumerate((-rx * 0.55, rx * 0.5)):
        ph = T * walk * 4 + k * math.pi + math.pi / 2
        sw = 22 * math.sin(ph) if walk else 0
        c.drawRoundRect(skia.Rect(lx - lt / 2 + sw * 0.3, ry * 0.3, lx + lt / 2 + sw, ry * 0.4 + ll + bob), lt / 2, lt / 2, P(mix(col, (0, 0, 0), 0.35), a))
    if S.get("tail"):
        tl = S["tail"]
        pts = [(-rx * 0.9 - j * 40 * tl, -ry * 0.1 - 30 * math.sin(T * 2 + j * 0.6) * j / 4 - j * 6 * tl) for j in range(5)]
        c.drawPath(smooth_path(pts, False), P(mix(col, (0, 0, 0), 0.1), a, stroke=lt * 0.7 if sp != "rat" else 9))
    c.save(); c.scale(1, breathe)
    body = skia.Rect(-rx, -ry, rx, ry)
    c.drawOval(body, rad((-rx * 0.2, -ry * 0.6), rx * 1.4, [(*mix(col, (255, 255, 255), 0.25), a), (*col, a), (*mix(col, (0, 0, 0), 0.4), a)], [0, 0.55, 1]))
    c.save(); c.clipRRect(skia.RRect.MakeOval(body))
    c.drawOval(skia.Rect(-rx * 0.8, ry * 0.15, rx * 0.8, ry * 1.4), P(belly, a * 0.85))
    c.restore()
    c.restore()
    # near legs
    for k, lx in enumerate((-rx * 0.45, rx * 0.6)):
        ph = T * walk * 4 + k * math.pi
        sw = 22 * math.sin(ph) if walk else 0
        c.drawRoundRect(skia.Rect(lx - lt / 2 + sw * 0.3, ry * 0.3, lx + lt / 2 + sw, ry * 0.45 + ll + bob * 0.5), lt / 2, lt / 2, P(col, a))
        c.drawOval(skia.Rect(lx - lt * 0.6 + sw, ry * 0.35 + ll - 4 + bob * 0.5, lx + lt * 0.7 + sw, ry * 0.45 + ll + 12 + bob * 0.5), P(mix(col, (0, 0, 0), 0.3), a))
    # head
    hx, hy = rx * 0.95, -ry * 0.45 + 4 * math.sin(T * 1.1 + seed)
    c.save(); c.translate(hx, hy); c.rotate(look + 3 * math.sin(T * 0.9 + seed))
    ear = S["ear"]
    if ear in ("round", "round_big", "fluffy", "tiny"):
        er = {"round": 0.32, "round_big": 0.55, "fluffy": 0.6, "tiny": 0.18}[ear] * hr
        for k, ex in enumerate((-hr * 0.45, -hr * 0.05)):
            c.drawCircle(ex, -hr * 0.8, er, P(mix(col, (0, 0, 0), 0.15 * (1 - k)), a))
            c.drawCircle(ex, -hr * 0.8, er * 0.55, P(mix(belly, (255, 160, 170), 0.4 if ear != "fluffy" else 0.0), a))
            if ear == "fluffy":
                for j in range(8):
                    an = j * 0.8
                    c.drawCircle(ex + er * math.cos(an), -hr * 0.8 + er * math.sin(an), er * 0.3, P(mix(col, (255, 255, 255), 0.5), a))
    elif ear == "pointy":
        for ex in (-hr * 0.55, hr * 0.05):
            tri = skia.Path(); tri.moveTo(ex - 35, -hr * 0.6); tri.lineTo(ex + 5, -hr * 1.35); tri.lineTo(ex + 40, -hr * 0.6); tri.close()
            c.drawPath(tri, P(col, a))
    elif ear == "elephant":
        flap = 10 * math.sin(T * 1.6)
        c.drawPath(blob(-hr * 0.7, -hr * 0.1, hr * 0.75, hr * 0.95, 0.06, T, n=16, seed=2, rot=math.radians(flap)), P(mix(col, (0, 0, 0), 0.15), a))
        c.drawPath(blob(-hr * 0.7, -hr * 0.1, hr * 0.55, hr * 0.75, 0.06, T, n=16, seed=2, rot=math.radians(flap)), P(mix(col, (255, 170, 180), 0.25), a))
    c.drawCircle(0, 0, hr, rad((-hr * 0.3, -hr * 0.4), hr * 1.5, [(*mix(col, (255, 255, 255), 0.25), a), (*col, a), (*mix(col, (0, 0, 0), 0.35), a)], [0, 0.55, 1]))
    if S.get("mask"):
        c.drawOval(skia.Rect(-hr * 0.1, -hr * 0.45, hr * 0.95, hr * 0.15), P((70, 50, 35), a))
        c.drawOval(skia.Rect(-hr * 0.25, -hr * 0.6, hr * 0.9, hr * 0.45), P(mix(belly, (255, 255, 255), 0.3), a * 0.6))
    sn = S["snout"]
    if S.get("bill"):
        c.drawRoundRect(skia.Rect(hr * 0.4, -hr * 0.25, hr * 2.0, hr * 0.35), hr * 0.3, hr * 0.3, rad((hr, -hr * 0.2), hr * 1.4, [(90, 90, 95), (40, 40, 45)]))
    elif S.get("trunk"):
        pts = [(hr * 0.7, hr * 0.1)] + [(hr * 0.8 + j * 14, hr * 0.3 + j * 45 + 15 * math.sin(T * 1.5 - j * 0.6) * j / 5) for j in range(1, 7)]
        c.drawPath(smooth_path(pts, False), P(col, a, stroke=hr * 0.34))
    elif sn:
        c.drawOval(skia.Rect(hr * 0.35, -hr * 0.05, hr * (0.95 + sn * 0.5), hr * 0.55), P(mix(belly, (255, 255, 255), 0.1), a))
        nc = S.get("nose", (40, 30, 30))
        c.drawOval(skia.Rect(hr * (0.75 + sn * 0.45), -hr * 0.02, hr * (1.05 + sn * 0.5), hr * 0.22), P(nc, a))
        c.drawArc(skia.Rect(hr * 0.55, hr * 0.15, hr * (0.95 + sn * 0.3), hr * 0.5), 20, 120 * (0.3 + mouth), False, P((60, 30, 30), a, stroke=4))
    else:
        c.drawArc(skia.Rect(hr * 0.35, hr * 0.15, hr * 0.85, hr * 0.5), 20, 120, False, P((60, 30, 30), a, stroke=4))
    if sleep:
        c.drawArc(skia.Rect(hr * 0.15, -hr * 0.35, hr * 0.55, -hr * 0.05), 10, 160, False, P((40, 30, 30), a, stroke=hr * 0.06))
    else:
        eye(c, hr * 0.35, -hr * 0.2, hr * 0.24, T, gaze, seed=seed, iris=(50, 35, 25))
    c.drawCircle(hr * 0.15, hr * 0.25, hr * 0.13, glow((255, 120, 130), hr * 0.08, 90))
    c.restore()
    c.restore()
    return (x + hx * s * face, y + hy * s)


def cube(c, x, y, s, rot=0.0, col=(110, 75, 50), a=255):
    """Isometric-ish cube (wombat scat) with shading."""
    c.save(); c.translate(x, y); c.rotate(rot); c.scale(s, s)
    top = skia.Path(); top.addPoly([skia.Point(0, -40), skia.Point(40, -20), skia.Point(0, 0), skia.Point(-40, -20)], True)
    left = skia.Path(); left.addPoly([skia.Point(-40, -20), skia.Point(0, 0), skia.Point(0, 44), skia.Point(-40, 24)], True)
    right = skia.Path(); right.addPoly([skia.Point(40, -20), skia.Point(0, 0), skia.Point(0, 44), skia.Point(40, 24)], True)
    c.drawPath(top, P(mix(col, (255, 255, 255), 0.2), a))
    c.drawPath(left, P(col, a))
    c.drawPath(right, P(mix(col, (0, 0, 0), 0.35), a))
    c.restore()


def outback(ctx, night=False):
    if night:
        bg.sky(ctx, (10, 14, 40), (60, 50, 90), sun=(300, -620, (240, 240, 255)), clouds=False,
               hills=[((70, 50, 60), 350, 110, 0.3)], ground=((90, 70, 50), 560))
    else:
        bg.sky(ctx, (90, 160, 225), (250, 210, 160), sun=(-320, -560, (255, 220, 150)),
               hills=[((180, 110, 70), 330, 120, 0.3), ((150, 100, 60), 480, 80, 0.6)], ground=((190, 140, 90), 560))


@scene("animals.critter")
def critter(ctx):
    """One animal in its habitat. args: species, bg (outback|meadow|forest|studio|night), walk,
    x0->x1 (walks across), scale, cubes (n), rock."""
    a = ctx.a
    sp = a("species", "wombat")
    habitat = a("bg", "outback")
    if habitat == "outback":
        outback(ctx)
    elif habitat == "night":
        outback(ctx, True)
    elif habitat == "meadow":
        bg.meadow(ctx)
    elif habitat == "forest":
        bg.sky(ctx, (60, 120, 90), (170, 210, 170), clouds=False,
               hills=[((40, 90, 50), 300, 160, 0.3), ((30, 80, 40), 450, 90, 0.6)], ground=((70, 120, 50), 560))
    else:
        bg.studio(ctx, tuple(a("studio", (40, 30, 60))))
    c, T, u = ctx.c, ctx.T, ctx.u
    with ctx.layer(1.0):
        if a("rock"):
            rx, ry = a("rock")
            c.drawPath(blob(rx, ry, 200, 110, 0.06, 0, n=16, seed=4), rad((rx - 60, ry - 60), 260, [(170, 160, 150), (110, 100, 95), (60, 55, 50)], [0, 0.5, 1]))
            n = a("cubes", 0)
            for k in range(n):
                col_i, row = k % 3, k // 3
                appear = clamp((u - 0.2 - k * 0.12) / 0.15)
                if appear > 0:
                    cube(c, rx - 60 + col_i * 70 + row * 35, ry - 120 - row * 62 - (1 - smooth(appear)) * 200, 0.9, 0, a=255 * appear)
            ctx.anchor("rock", rx, ry - 150)
        x0, x1 = a("x0", 0), a("x1", 0)
        x = x0 + (x1 - x0) * smooth(u)
        walk = a("walk", 1.0 if x1 != x0 else 0.0)
        face = 1 if x1 >= x0 else -1
        face = a("face", face)
        hx, hy = quadruped(c, x, a("y", 330), a("scale", 1.3), T, sp, walk=walk, face=face,
                           gaze=tuple(a("gaze", (0.4, 0.2))), seed=ctx.seed)
        ctx.anchor("animal", x, a("y", 330) - 150)
        ctx.anchor("head", hx, hy - 60)
        if a("cube_drop"):
            ph = clamp((u - 0.4) / 0.4)
            if ph > 0:
                cx = x - face * 260 * a("scale", 1.3)
                cube(c, cx, a("y", 330) + 120 * ph ** 2 - 20, 0.9, 0, a=255)
                ctx.anchor("cube", cx, a("y", 330) - 30)


def thought(c, x, y, T, txt="?", a=255):
    for k, (dx, dy, r) in enumerate([(0, 0, 14), (30, -50, 22)]):
        c.drawCircle(x + dx, y + dy, r, P((255, 255, 255), a * 0.9))
    bx, by = x + 90, y - 150
    c.drawPath(blob(bx, by, 110, 80, 0.08, T * 2, n=16, seed=1), P((255, 255, 255), a * 0.95))
    for k, ch in enumerate(txt):
        jump = 10 * math.sin(T * 5 + k)
        text(c, ch, bx - (len(txt) - 1) * 35 + k * 70, by + 30 + jump, 90, (60, 60, 90), a)


@scene("animals.critter_think")
def critter_think(ctx):
    critter(ctx)
    with ctx.layer(1.0):
        hx, hy = ctx.anchors["head"]
        m = ctx.c.getTotalMatrix()
        inv = skia.Matrix()
        m.invert(inv)
        x, y = inv.mapXY(hx, hy)
        thought(ctx.c, x + 20, y - 60, ctx.T, ctx.a("thought", "???"), 255 * clamp(ctx.u * 4))


def gut_path(t, x0=-560, x1=560, y=0):
    return [(x0 + (x1 - x0) * k / 40, y + 60 * math.sin(k / 40 * 6.28 * 0.8 + 0.6)) for k in range(41)]


@scene("animals.intestine")
def intestine(ctx):
    """Cut-away gut tube. Stiff (teal) and flexible (pink) wall regions contract with a
    travelling wave; in 'squeeze' mode a drying mass is shaped into a cube at the corners."""
    bg.studio(ctx, (50, 20, 30), accent=(255, 140, 150))
    c, T, u = ctx.c, ctx.T, ctx.u
    mode = ctx.a("mode", "walls")
    with ctx.layer(1.0):
        R = 190
        segs = 8
        # wall displacement: flexible regions move much more than stiff regions
        def wall(xx, side):
            k = int((xx + 560) / 1120 * segs) % 2  # 0 stiff, 1 flexible
            amp = 18 if k == 0 else 70
            return side * (R - amp * (0.5 + 0.5 * math.sin(xx * 0.012 - T * 3.0))), k
        top, bot = [], []
        for i in range(81):
            xx = -560 + 1120 * i / 80
            top.append((xx, wall(xx, -1)[0]))
            bot.append((xx, wall(xx, 1)[0]))
        lumen = path_poly_ = skia.Path()
        lumen.moveTo(*top[0])
        for q in top[1:]:
            lumen.lineTo(*q)
        for q in reversed(bot):
            lumen.lineTo(*q)
        lumen.close()
        c.drawRect(skia.Rect(-1800, -R - 90, 1800, R + 90), lin((0, -R - 90), (0, R + 90), [(170, 60, 80), (120, 30, 50), (170, 60, 80)]))
        c.drawPath(lumen, rad((0, 0), 600, [(70, 20, 35), (40, 10, 20)]))
        for i in range(segs):
            xa = -560 + 1120 * i / segs
            xb = xa + 1120 / segs
            col = (60, 200, 210) if i % 2 == 0 else (255, 120, 160)
            for side in (-1, 1):
                pts = [(xx, wall(xx, side)[0]) for xx in [xa + (xb - xa) * j / 10 for j in range(11)]]
                p = skia.Path(); p.moveTo(*pts[0])
                for q in pts[1:]:
                    p.lineTo(*q)
                c.drawPath(p, P(col, 255, stroke=16 if i % 2 == 0 else 9))
                c.drawPath(p, glow(col, 8, 120))
        ctx.anchor("stiff", -560 + 1120 * 2.5 / segs, -R + 10)
        ctx.anchor("flex", -560 + 1120 * 3.5 / segs, R - 40)
        if mode == "squeeze":
            px = -420 + 760 * smooth(u)
            n = 2 + 7 * smooth(u)  # superellipse exponent: round -> square corners
            dry = smooth(u)
            r = 120 - 20 * dry
            pts = []
            for k in range(48):
                an = 2 * math.pi * k / 48
                ca, sa = math.cos(an), math.sin(an)
                pts.append((px + r * math.copysign(abs(ca) ** (2 / n), ca), 8 * math.sin(T * 3) + r * math.copysign(abs(sa) ** (2 / n), sa)))
            col = mix((150, 105, 60), (100, 70, 45), dry)
            c.drawPath(smooth_path(pts), rad((px - 40, -40), r * 2, [mix(col, (255, 255, 255), 0.25), col, mix(col, (0, 0, 0), 0.4)], [0, 0.6, 1]))
            for k in range(int(6 * (1 - dry)) + 1):  # moisture leaving
                ph = (T * 0.8 + k / 6) % 1
                c.drawCircle(px - 60 + k * 25, -r - ph * 90, 8, P((140, 200, 255), 200 * (1 - ph) * (1 - dry * 0.7)))
            ctx.anchor("poop", px, -r)


# -------------------------------------------------------------- butterfly ---
def butterfly(c, x, y, s, T, flap=1.0, angle=0.0, col=(255, 140, 30), col2=(30, 20, 20), seed=0, sensors=0.0, a=255):
    """Top-down-ish monarch-style butterfly. flap 0..1 speed; sensors: glowing taste receptors on feet."""
    c.save(); c.translate(x, y); c.rotate(angle); c.scale(s, s)
    ph = math.sin(T * 14 * flap + seed) if flap else 0.85
    sx = 0.25 + 0.75 * abs(ph)
    for side in (-1, 1):
        c.save(); c.scale(side * sx, 1)
        for (rx, ry, oy, ang) in ((150, 110, -60, -20), (110, 90, 60, 25)):
            c.save(); c.translate(0, oy); c.rotate(ang)
            wing = skia.Rect(0, -ry, rx * 1.6, ry)
            c.drawOval(wing, rad((rx * 0.5, 0), rx * 1.3, [(*mix(col, (255, 255, 255), 0.25), a), (*col, a), (*mix(col, (120, 40, 0), 0.4), a)], [0, 0.6, 1]))
            c.drawOval(wing, P(col2, a, stroke=14))
            for k in range(3):
                c.drawLine(rx * 0.2, 0, rx * (0.9 + k * 0.25), (k - 1) * ry * 0.55, P(col2, a, stroke=6))
            for k in range(6):
                an = -1.2 + k * 0.48
                c.drawCircle(rx * 0.8 + math.cos(an) * rx * 0.72, math.sin(an) * ry * 0.82, 7, P((255, 255, 255), a))
            c.restore()
        c.restore()
    c.drawRoundRect(skia.Rect(-14, -110, 14, 120), 14, 14, P((40, 30, 30), a))
    c.drawCircle(0, -125, 22, P((40, 30, 30), a))
    for side in (-1, 1):
        c.drawPath(smooth_path([(side * 6, -140), (side * 30, -210), (side * 50, -250)], False), P((40, 30, 30), a, stroke=4))
        c.drawCircle(side * 50, -250, 7, P((40, 30, 30), a))
        for k in range(3):  # legs
            ly = -60 + k * 45
            fx, fy = side * 70, ly + 30 + 6 * math.sin(T * 3 + k)
            c.drawLine(side * 10, ly, fx, fy, P((40, 30, 30), a, stroke=5))
            if sensors > 0:
                c.drawCircle(fx, fy, 16, glow((0, 255, 180), 10, 255 * sensors * (0.6 + 0.4 * math.sin(T * 6 + k))))
                c.drawCircle(fx, fy, 7, P((200, 255, 230), 255 * sensors))
    c.restore()


def leaf(c, x, y, s, rot, T, col=(70, 160, 60), bite=0.0):
    c.save(); c.translate(x, y); c.rotate(rot + 3 * math.sin(T * 1.2 + x)); c.scale(s, s)
    p = skia.Path(); p.moveTo(0, 0); p.cubicTo(120, -120, 320, -80, 400, 0); p.cubicTo(320, 80, 120, 120, 0, 0)
    c.drawPath(p, lin((0, -80), (0, 80), [mix(col, (255, 255, 255), 0.25), col, mix(col, (0, 0, 0), 0.3)]))
    c.drawLine(0, 0, 390, 0, P(mix(col, (255, 255, 255), 0.4), 255, stroke=6))
    for k in range(1, 6):
        xx = k * 62
        c.drawLine(xx, 0, xx + 50, -55 + k * 3, P(mix(col, (255, 255, 255), 0.3), 200, stroke=3))
        c.drawLine(xx, 0, xx + 50, 55 - k * 3, P(mix(col, (255, 255, 255), 0.3), 200, stroke=3))
    if bite > 0:
        for k in range(int(5 * bite) + 1):
            c.drawCircle(400 - k * 50 * bite, -20 + 15 * (k % 2), 45, P((0, 0, 0), 255, ))
    c.restore()


def caterpillar(c, x, y, s, T, a=255):
    c.save(); c.translate(x, y); c.scale(s, s)
    for k in range(9, -1, -1):
        hump = 18 * max(0, math.sin(T * 4 - k * 0.7))
        cx = -k * 38
        col = [(250, 250, 250), (30, 30, 30), (255, 210, 40)][k % 3]
        c.drawCircle(cx, -hump, 30, rad((cx - 8, -hump - 10), 38, [mix(col, (255, 255, 255), 0.3), col]))
    eye(c, 14, -12, 9, T, (0.5, 0.0), seed=3)
    c.drawLine(8, -30, 18, -60, P((30, 30, 30), a, stroke=4))
    c.drawLine(-8, -30, -12, -60, P((30, 30, 30), a, stroke=4))
    c.restore()


@scene("animals.butterfly")
def butterfly_scene(ctx):
    """args: mode = fly | land | feet | eggs | hatch; bg meadow."""
    a = ctx.a
    mode = a("mode", "fly")
    if mode == "feet":
        bg.studio(ctx, (20, 50, 40), accent=(0, 255, 180))
    else:
        bg.meadow(ctx)
    c, T, u = ctx.c, ctx.T, ctx.u
    with ctx.layer(1.0):
        if mode == "fly":
            x, y = 300 * math.sin(T * 0.7), -150 + 120 * math.sin(T * 1.3)
            butterfly(c, x, y, 1.1, T, angle=15 * math.cos(T * 0.7))
            ctx.anchor("bf", x, y - 150)
        elif mode in ("land", "eggs", "hatch"):
            leaf(c, -320, 200, 1.6, -8, T)
            leaf(c, -200, 420, 1.1, 20, T, col=(60, 140, 50))
            land = smooth(clamp(u / 0.45))
            x = 160 + (1 - land) * 360
            y = 60 - (1 - land) * 600
            if mode != "hatch":
                butterfly(c, x, y, 0.9, T, flap=1.0 - 0.85 * land, angle=-10 + 20 * (1 - land), sensors=land if mode == "land" else 0.4)
                ctx.anchor("feet", x + 60, y + 40)
            if mode == "eggs":
                for k in range(5):
                    ap = clamp((u - 0.4 - k * 0.1) / 0.1)
                    if ap > 0:
                        ex, ey = 40 + k * 46, 200 + 8 * (k % 2)
                        c.drawOval(skia.Rect(ex - 12, ey - 18 * ap, ex + 12, ey + 4), rad((ex - 4, ey - 8), 18, [(255, 250, 220), (230, 210, 150)]))
                ctx.anchor("eggs", 120, 190)
            if mode == "hatch":
                caterpillar(c, 120 + 60 * smooth(u), 170, 1.1, T)
                ctx.anchor("cat", 120 + 60 * smooth(u), 120)
        elif mode == "feet":
            butterfly(c, 0, -60, 2.2, T, flap=0.0, sensors=1.0)
            ctx.anchor("feet", 154, -60 + 2.2 * 35)


# --------------------------------------------------------------- flamingo ---
def flamingo(c, x, y, s, T, col=(255, 120, 150), one_leg=1.0, face=1, seed=0, a=255, feed=0.0):
    c.save(); c.translate(x, y); c.scale(s * face, s)
    sway = 4 * math.sin(T * 1.2 + seed)
    leg = (230, 120, 140) if col[1] < 200 else (200, 160, 160)
    # legs: standing leg + tucked leg (one_leg=1) or both down
    c.drawLine(0, 0, sway * 0.3, 330, P(leg, a, stroke=10))
    c.drawLine(sway * 0.3, 330, 30 + sway * 0.3, 340, P(leg, a, stroke=10))
    if one_leg < 1:
        c.drawLine(20, 0, 40, 330 * (1 - one_leg) + 90 * one_leg, P(leg, a, stroke=10))
    else:
        c.drawPath(smooth_path([(15, 0), (60, 80), (10, 120)], False), P(leg, a, stroke=10))
    # body
    c.drawOval(skia.Rect(-120 + sway, -120, 110 + sway, 20), rad((-20 + sway, -90), 200, [mix(col, (255, 255, 255), 0.3), col, mix(col, (60, 0, 20), 0.35)], [0, 0.6, 1]))
    c.drawPath(smooth_path([(-120 + sway, -60), (-175 + sway, -40), (-120 + sway, -20)], False), P(mix(col, (0, 0, 0), 0.4), a, stroke=12))
    # S-neck down to feeding when feed=1
    hx = 70 + sway + 60 * feed
    hy = -330 + 420 * feed
    neck = smooth_path([(80 + sway, -80), (150 + sway, -160 + 60 * feed), (40 + sway, -230 + 150 * feed), (hx, hy)], False)
    c.drawPath(neck, P(col, a, stroke=24))
    c.drawCircle(hx, hy, 30, P(col, a))
    beak = skia.Path(); beak.moveTo(hx + 20, hy - 10); beak.cubicTo(hx + 90, hy - 10, hx + 90, hy + 30, hx + 60, hy + 60); beak.lineTo(hx + 40, hy + 20); beak.close()
    c.drawPath(beak, P((245, 230, 220), a))
    c.drawCircle(hx + 66, hy + 46, 12, P((30, 30, 30), a))
    eye(c, hx + 6, hy - 6, 8, T, (0.5, 0.0), seed=seed, iris=(230, 180, 40))
    c.restore()


@scene("animals.flamingo")
def flamingo_scene(ctx):
    """Lagoon. args: n, col, fade (pink->white over the shot), grey (chick), one_leg, feed, sleep."""
    a = ctx.a
    bg.sky(ctx, (255, 170, 150), (255, 220, 190), sun=(250, -500, (255, 240, 210)), clouds=True,
           hills=[((150, 140, 160), 300, 60, 0.3)], ground=((120, 170, 190), 360))
    c, T, u = ctx.c, ctx.T, ctx.u
    with ctx.layer(1.0):
        for k in range(8):  # ripples
            yy = 420 + k * 70
            c.drawLine(-700, yy, 700, yy + 10 * math.sin(T + k), P((255, 255, 255), 50, stroke=3))
        col = tuple(a("col", (255, 120, 150)))
        if a("fade"):
            col = mix((255, 110, 150), (245, 235, 235), smooth(clamp((u - 0.1) / 0.7)))
        n = a("n", 1)
        if a("grey"):
            # fluffy grey chick next to a pink parent
            flamingo(c, 220, 60, 1.0, T, col=(255, 120, 150), one_leg=0.0, face=-1)
            for k in range(14):
                an = k * 0.45
                c.drawCircle(-160 + 60 * math.cos(an), 200 + 45 * math.sin(an), 45, P((170, 170, 175)))
            c.drawCircle(-90, 120, 45, P((180, 180, 185)))
            eye(c, -78, 112, 11, T, (0.5, -0.2), seed=2)
            c.drawPath(smooth_path([(-55, 120), (-20, 130), (-40, 150)], False), P((60, 60, 60), 255, stroke=10))
            c.drawLine(-180, 250, -180, 380, P((120, 120, 120), 255, stroke=8))
            c.drawLine(-140, 250, -140, 380, P((120, 120, 120), 255, stroke=8))
            ctx.anchor("chick", -160, 130)
            return
        positions = [(0, 80, 1.15)] if n == 1 else [(-300 + (k % 4) * 200 + (k // 4) * 90, -20 + (k // 4) * 130, 0.55 + 0.1 * (k // 4)) for k in range(n)]
        for k, (x, y, s) in enumerate(positions):
            flamingo(c, x + 8 * math.sin(T * 0.5 + k), y, s, T, col=col, one_leg=a("one_leg", 1.0), face=1 if k % 3 else -1, seed=k, feed=a("feed", 0.0) * (0.5 + 0.5 * math.sin(T * 1.5 + k)))
        ctx.anchor("bird", positions[0][0], positions[0][1] - 300 * positions[0][2])
        if a("sleep"):
            text(c, "z", -170, -420 - 20 * math.sin(T * 2), 80, (255, 255, 255), 230, glow_col=(120, 80, 160))
            text(c, "z", -230, -500 - 20 * math.sin(T * 2 + 1), 60, (255, 255, 255), 200, glow_col=(120, 80, 160))
