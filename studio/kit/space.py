"""Space: planets (procedural bands/continents, rings, atmosphere, terminator), stars,
supernova, neutron star / pulsar, size and mass comparisons."""
import math
import random

import skia

from . import bg, scene
from .base import P, blob, clamp, ease_out, glow, lin, mix, rad, shadow, smooth, smooth_path, text

PLANETS = {
    # base colour, band colours, atmosphere glow, rings
    "earth": dict(base=(40, 100, 200), atm=(120, 190, 255), land=(70, 150, 80)),
    "mars": dict(base=(200, 100, 60), bands=[(220, 130, 80), (170, 80, 50)], atm=(255, 160, 120)),
    "jupiter": dict(base=(210, 180, 150), bands=[(230, 210, 180), (180, 120, 80), (240, 225, 200), (160, 110, 80)], atm=(255, 220, 180), spot=True),
    "saturn": dict(base=(225, 200, 150), bands=[(240, 220, 170), (200, 170, 120)], atm=(255, 230, 180), rings=True),
    "neptune": dict(base=(50, 90, 220), bands=[(70, 120, 240), (40, 70, 190)], atm=(120, 170, 255)),
    "uranus": dict(base=(150, 215, 225), bands=[(170, 225, 230), (130, 200, 215)], atm=(180, 240, 255)),
    "venus": dict(base=(220, 190, 130), bands=[(235, 210, 150), (200, 165, 110)], atm=(255, 220, 160)),
    "moon": dict(base=(170, 170, 175), craters=True, atm=None),
    "neutron": dict(base=(200, 230, 255), atm=(150, 200, 255)),
}


def planet(c, x, y, r, T, kind="earth", light=(-0.6, -0.4), spin=0.15, a=255, tilt=-12):
    S = PLANETS[kind]
    if S.get("atm"):
        c.drawCircle(x, y, r * 1.25, rad((x, y), r * 1.25, [(*S["atm"], 0), (*S["atm"], 0), (*S["atm"], int(110 * a / 255)), (*S["atm"], 0)], [0, 0.78, 0.82, 1]))
    if S.get("rings"):
        _rings(c, x, y, r, tilt, back=True, a=a)
    c.save()
    c.clipPath(skia.Path.Circle(x, y, r), doAntiAlias=True)
    c.drawCircle(x, y, r, P(S["base"], a))
    off = T * spin * r
    if S.get("bands"):
        bands = S["bands"]
        for k in range(14):
            yy = y - r + (k + 0.5) * 2 * r / 14
            pts = [(x - r * 1.2 + 2.4 * r * j / 30, yy + r * 0.03 * math.sin(j * 0.9 + k * 2 + (off / r) * 3)) for j in range(31)]
            p = smooth_path(pts, False)
            c.drawPath(p, P(bands[k % len(bands)], a * 0.8, stroke=2 * r / 14 * (0.6 + 0.4 * math.sin(k * 1.7))))
        if S.get("spot"):
            sx = x + ((off * 0.6 + r * 0.3) % (2.6 * r)) - 1.3 * r
            c.drawOval(skia.Rect(sx - r * 0.22, y + r * 0.25, sx + r * 0.22, y + r * 0.4), P((200, 90, 60), a))
            c.drawOval(skia.Rect(sx - r * 0.14, y + r * 0.28, sx + r * 0.14, y + r * 0.37), P((220, 120, 80), a))
    if S.get("land"):
        rr = random.Random(11)
        for k in range(9):
            lx0, ly = rr.uniform(-1.4, 1.4), rr.uniform(-0.7, 0.7)
            lx = ((lx0 * r + off) % (2.8 * r)) - 1.4 * r
            c.drawPath(blob(x + lx, y + ly * r, r * rr.uniform(0.18, 0.4), r * rr.uniform(0.12, 0.3), 0.3, 0, n=14, seed=k), P(S["land"], a))
        for k in range(7):
            cx0, cy = rr.uniform(-1.4, 1.4), rr.uniform(-0.8, 0.8)
            cx = ((cx0 * r + off * 1.3) % (2.8 * r)) - 1.4 * r
            c.drawPath(blob(x + cx, y + cy * r, r * 0.3, r * 0.06, 0.3, T, n=12, seed=k + 20), P((255, 255, 255), a * 0.7))
        c.drawOval(skia.Rect(x - r * 0.5, y - r * 1.05, x + r * 0.5, y - r * 0.82), P((245, 250, 255), a * 0.9))
    if S.get("craters"):
        rr = random.Random(5)
        for k in range(16):
            cx = ((rr.uniform(-1.4, 1.4) * r + off) % (2.8 * r)) - 1.4 * r
            cy, cr = rr.uniform(-0.8, 0.8) * r, rr.uniform(0.05, 0.16) * r
            c.drawCircle(x + cx, y + cy, cr, P((140, 140, 145), a))
            c.drawCircle(x + cx + cr * 0.15, y + cy + cr * 0.15, cr * 0.8, P((120, 120, 128), a))
    # terminator (night side) + specular
    lx, ly = light
    c.drawCircle(x, y, r, rad((x + lx * r * 0.7, y + ly * r * 0.7), r * 2.0, [(0, 0, 0, 0), (0, 0, 0, 0), (0, 0, 10, int(235 * a / 255))], [0, 0.42, 0.75]))
    c.drawCircle(x + lx * r * 0.45, y + ly * r * 0.45, r * 0.6, rad((x + lx * r * 0.45, y + ly * r * 0.45), r * 0.6, [(255, 255, 255, int(60 * a / 255)), (255, 255, 255, 0)]))
    c.restore()
    if S.get("rings"):
        _rings(c, x, y, r, tilt, back=False, a=a)


def _rings(c, x, y, r, tilt, back, a=255):
    c.save(); c.translate(x, y); c.rotate(tilt)
    for k, (rr, col, w) in enumerate([(1.45, (220, 200, 160), 0.12), (1.7, (200, 180, 140), 0.18), (2.05, (180, 165, 130), 0.1)]):
        rect = skia.Rect(-r * rr, -r * rr * 0.22, r * rr, r * rr * 0.22)
        c.drawArc(rect, 180 if back else 0, 180, False, P(col, a * 0.85, stroke=r * w))
    c.restore()


def star(c, x, y, r, T, col=(255, 210, 120), a=255, flare=True):
    c.drawCircle(x, y, r * 3, rad((x, y), r * 3, [(*col, int(140 * a / 255)), (*col, 0)]))
    c.drawCircle(x, y, r, rad((x - r * 0.2, y - r * 0.2), r * 1.2, [(255, 255, 240, a), (*col, a), (*mix(col, (120, 30, 0), 0.4), a)], [0, 0.6, 1]))
    if flare:
        for k in range(10):  # boiling surface granules
            an = k * 0.63 + T * 0.2
            c.drawCircle(x + math.cos(an) * r * 0.55, y + math.sin(an * 1.3) * r * 0.5, r * 0.25, glow(mix(col, (255, 255, 255), 0.4), r * 0.1, 50 * a / 255))
        for k in range(4):  # prominences
            an = k * 1.57 + T * 0.1
            px, py = x + math.cos(an) * r, y + math.sin(an) * r
            c.drawArc(skia.Rect(px - r * 0.2, py - r * 0.2, px + r * 0.2, py + r * 0.2), math.degrees(an) - 90, 180, False, P(mix(col, (255, 100, 40), 0.5), a * 0.7, stroke=r * 0.04))


def neutron(c, x, y, r, T, beams=0.0, field=0.0, a=255, spin=6.0):
    """Neutron star: tiny blue-white sphere, optional magnetic field loops and lighthouse beams."""
    if field > 0:
        for k in range(6):
            s = 1.6 + k * 0.6
            c.save(); c.translate(x, y); c.rotate(20 * math.sin(T * spin * 0.05))
            for side in (-1, 1):
                c.drawOval(skia.Rect(side * r * s * 0.0 - (r * s if side < 0 else 0), -r * s * 0.9, (r * s if side > 0 else 0), r * s * 0.9),
                           P((150, 200, 255), 80 * field * a / 255, stroke=3))
            c.restore()
    if beams > 0:
        ang = T * spin * 57.3
        c.save(); c.translate(x, y); c.rotate(ang)
        for side in (-1, 1):
            p = skia.Path(); p.moveTo(0, 0); p.lineTo(-r * 0.9, side * 1400); p.lineTo(r * 0.9, side * 1400); p.close()
            c.drawPath(p, lin((0, 0), (0, side * 1400), [(200, 230, 255, int(200 * beams)), (120, 180, 255, 0)]))
        c.restore()
    c.drawCircle(x, y, r * 4, rad((x, y), r * 4, [(180, 220, 255, int(200 * a / 255)), (120, 170, 255, 0)]))
    c.drawCircle(x, y, r, rad((x - r * 0.3, y - r * 0.3), r * 1.3, [(255, 255, 255, a), (190, 225, 255, a), (90, 140, 230, a)], [0, 0.5, 1]))


@scene("space.planet")
def planet_scene(ctx):
    """args: kind, r, x, y, also (list of [kind, x, y, r]), sun (bool)."""
    a = ctx.a
    bg.space(ctx)
    c, T, u = ctx.c, ctx.T, ctx.u
    with ctx.layer(0.6):
        if a("sun"):
            star(c, -700, -700, 260, T)
        for k, ex in enumerate(a("also", [])):
            planet(c, ex[1], ex[2], ex[3], T, ex[0])
    with ctx.layer(1.0):
        r = a("r", 330)
        planet(c, a("x", 0), a("y", -40), r, T, a("kind", "earth"), spin=a("spin", 0.15))
        ctx.anchor("planet", a("x", 0) + r * 0.6, a("y", -40) - r * 0.6)


@scene("space.supernova")
def supernova(ctx):
    """A supergiant swells, collapses, explodes; a tiny neutron star is left at the centre."""
    bg.space(ctx)
    c, T, u = ctx.c, ctx.T, ctx.u
    with ctx.layer(1.0):
        if u < 0.45:
            pulse = 1 + 0.05 * math.sin(T * 7) + 0.25 * smooth(u / 0.45)
            if u > 0.36:
                pulse *= 1 - smooth((u - 0.36) / 0.09) * 0.85
            star(c, 0, -40, 300 * pulse, T, col=(255, 120, 60))
        else:
            q = (u - 0.45) / 0.55
            R = 1400 * ease_out(clamp(q), 2)
            c.drawCircle(0, -40, R, rad((0, -40), max(1, R), [(255, 255, 255, 0), (255, 200, 140, int(220 * (1 - q))), (255, 90, 60, 0)], [0.6, 0.85, 1]))
            c.drawRect(skia.Rect(-2000, -2000, 2000, 2000), P((255, 240, 220), 255 * max(0, 1 - q * 5)))
            rr = random.Random(3)
            for k in range(120):
                an = rr.uniform(0, 6.28)
                d = R * rr.uniform(0.5, 1.0)
                c.drawCircle(math.cos(an) * d, -40 + math.sin(an) * d, rr.uniform(3, 9), glow(mix((255, 160, 80), (140, 120, 255), rr.random()), 5, 220 * (1 - q)))
            neutron(c, 0, -40, 26, T, a=255 * clamp(q * 3))
            ctx.anchor("core", 0, -70)


@scene("space.mass_balance")
def mass_balance(ctx):
    """Cosmic balance: left pan the Sun, right pan a tiny neutron star; it tips to the star."""
    bg.space(ctx)
    c, T, u = ctx.c, ctx.T, ctx.u
    tip = 7 * smooth(clamp((u - 0.2) / 0.5)) + 1.5 * math.sin(T * 2) * (1 - smooth(u))
    with ctx.layer(1.0):
        c.drawRect(skia.Rect(-16, -120, 16, 520), lin((0, -120), (0, 520), [(220, 220, 235), (120, 120, 140)]))
        c.drawRect(skia.Rect(-160, 500, 160, 540), P((150, 150, 170)))
        c.save(); c.translate(0, -120); c.rotate(tip)
        c.drawRoundRect(skia.Rect(-360, -12, 360, 12), 12, 12, P((230, 230, 245)))
        for side, w in ((-1, "sun"), (1, "ns")):
            px = side * 330
            c.save(); c.translate(px, 0); c.rotate(-tip)
            c.drawLine(-110, 260, 0, 0, P((200, 200, 220), 255, stroke=4)); c.drawLine(110, 260, 0, 0, P((200, 200, 220), 255, stroke=4))
            c.drawArc(skia.Rect(-130, 220, 130, 300), 0, 180, True, P((200, 200, 220)))
            if w == "sun":
                star(c, 0, 120, 110, T, flare=False)
                ctx.anchor("sun", px, -120 + 60)
            else:
                neutron(c, 0, 230, 12, T)
                ctx.anchor("ns", px, -120 + 200)
            c.restore()
        c.restore()


@scene("space.city_scale")
def city_scale(ctx):
    """A neutron star hovering over a city skyline: about 20 km across."""
    bg.space(ctx)
    c, T, u = ctx.c, ctx.T, ctx.u
    with ctx.layer(1.0):
        r = random.Random(4)
        x = -700
        while x < 700:
            w, h = r.uniform(40, 90), r.uniform(120, 420)
            c.drawRect(skia.Rect(x, 700 - h, x + w, 1200), P((25, 30, 55)))
            for k in range(int(h / 40)):
                for j in range(int(w / 25)):
                    if r.random() < 0.4:
                        c.drawRect(skia.Rect(x + 6 + j * 25, 700 - h + 12 + k * 40, x + 18 + j * 25, 700 - h + 26 + k * 40), P((255, 220, 140), 200))
            x += w + 6
        R = 380
        neutron(c, 0, -60, R, T, a=255)
        ga = smooth(clamp((u - 0.2) / 0.3))
        c.drawLine(-R, 360, R, 360, P((255, 212, 0), 255 * ga, stroke=8))
        for xx in (-R, R):
            c.drawLine(xx, 330, xx, 390, P((255, 212, 0), 255 * ga, stroke=8))
        text(c, "~20 KM", 0, 470, 110, (255, 255, 255), 255 * ga, glow_col=(255, 180, 0))
        ctx.anchor("ns", 0, -60 - R)


def atom(c, x, y, s, T, collapse=0.0, seed=0):
    """Nucleus + orbiting electrons; collapse 0..1 pulls the electrons in and turns protons grey."""
    rr = random.Random(seed)
    for k in range(3):
        an = T * (2 + k) + k * 2.1 + seed
        orb = s * (1 - collapse) * (0.9 + k * 0.35) + s * 0.15
        c.drawOval(skia.Rect(x - orb, y - orb * 0.4, x + orb, y + orb * 0.4), P((120, 200, 255), 90 * (1 - collapse), stroke=2))
        ex, ey = x + orb * math.cos(an), y + orb * 0.4 * math.sin(an)
        if collapse < 0.95:
            c.drawCircle(ex, ey, s * 0.12, glow((90, 180, 255), s * 0.06, 255))
    for k in range(6):
        an = k * 1.05
        px, py = x + math.cos(an) * s * 0.17, y + math.sin(an) * s * 0.17
        col = (230, 80, 70) if k % 2 == 0 else (190, 190, 200)
        col = mix(col, (190, 190, 200), collapse)
        c.drawCircle(px, py, s * 0.15, rad((px - s * 0.05, py - s * 0.05), s * 0.2, [mix(col, (255, 255, 255), 0.4), col]))


@scene("space.atoms_crush")
def atoms_crush(ctx):
    bg.space(ctx, stars=False)
    c, T, u = ctx.c, ctx.T, ctx.u
    sq = smooth(clamp((u - 0.15) / 0.6))
    with ctx.layer(1.0):
        gap = 300 - 150 * sq
        for i in range(-2, 3):
            for j in range(-3, 4):
                atom(c, i * gap, -40 + j * gap, 125 * (1 - 0.3 * sq), T, sq, seed=i * 7 + j)
        wall = 640 - 260 * sq
        for side in (-1, 1):
            c.drawRect(skia.Rect(side * wall - (40 if side > 0 else -40) * 0 - 30, -900, side * wall + 30, 900), P((255, 120, 80), 160))
            for k in range(5):
                c.drawLine(side * (wall + 140), -300 + k * 150, side * (wall + 40), -300 + k * 150, P((255, 160, 120), 220, stroke=10))
        ctx.anchor("atom", 0, -40)
        text(c, "p + e  >  n", 0, 640, 90, (255, 255, 255), 255 * smooth((u - 0.5) / 0.2), glow_col=(120, 180, 255))


@scene("space.pulsar")
def pulsar(ctx):
    bg.space(ctx)
    c, T, u = ctx.c, ctx.T, ctx.u
    with ctx.layer(1.0):
        neutron(c, 0, -40, 70, T, beams=1.0, field=1.0, spin=ctx.a("spin", 9.0))
        n = int(716 * smooth(clamp(u / 0.6)))
        if ctx.a("counter", True):
            text(c, f"{n} SPINS / SECOND", 0, 600, 78, (255, 255, 255), 255 * smooth(u / 0.2), glow_col=(120, 180, 255))
        ctx.anchor("star", 0, -110)


@scene("space.spoon")
def spoon(ctx):
    """A teaspoon of glowing neutron-star matter; a weight counter climbs to a billion tons.
    args.crush: the spoon drops and smashes through the floor."""
    bg.studio(ctx, (20, 26, 60), accent=(120, 180, 255))
    c, T, u = ctx.c, ctx.T, ctx.u
    crush = ctx.a("crush", False)
    with ctx.layer(1.0):
        y = -60 + 10 * math.sin(T * 1.5)
        if crush:
            y = -60 + 520 * clamp((u - 0.25) / 0.2) ** 2
        floor = 470
        if not crush or u < 0.45:
            c.drawRect(skia.Rect(-1800, floor, 1800, 1200), lin((0, floor), (0, 1200), [(70, 70, 90), (30, 30, 45)]))
        else:
            q = smooth(clamp((u - 0.45) / 0.3))
            rr = random.Random(2)
            for k in range(14):
                x0 = -700 + k * 100
                c.save(); c.translate(x0 + 50, floor + 200 * q * rr.uniform(0.3, 1)); c.rotate(rr.uniform(-30, 30) * q)
                c.drawRect(skia.Rect(-50, 0, 50, 700), P((60, 60, 80)))
                c.restore()
            for k in range(30):
                an = rr.uniform(3.4, 6.0)
                d = 500 * q * rr.uniform(0.3, 1)
                c.drawCircle(math.cos(an) * d, floor + math.sin(an) * d * 0.6, rr.uniform(5, 14), P((90, 90, 110), 255 * (1 - q)))
        c.save(); c.translate(0, y); c.rotate(-20)
        c.drawRoundRect(skia.Rect(-330, -16, 40, 16), 16, 16, lin((0, -16), (0, 16), [(240, 240, 250), (150, 150, 170)]))
        c.drawOval(skia.Rect(20, -80, 260, 80), lin((0, -80), (0, 80), [(245, 245, 255), (140, 140, 160)]))
        c.drawOval(skia.Rect(45, -55, 235, 30), rad((140, -20), 140, [(255, 255, 255), (170, 210, 255), (90, 140, 255)], [0, 0.4, 1]))
        c.drawCircle(140, -20, 150, glow((150, 200, 255), 50, 150 + 60 * math.sin(T * 4)))
        c.restore()
        ctx.anchor("spoon", 140, y - 60)
        if ctx.a("counter", True) and not crush:
            n = 1_000_000_000 * smooth(clamp((u - 0.1) / 0.7)) ** 3
            text(c, f"{n:,.0f} TONS", 0, 380, 84, (255, 255, 255), 255 * smooth(u / 0.2), glow_col=(120, 180, 255))


@scene("space.galaxy")
def galaxy(ctx):
    """Spiral galaxy (two arms of stars, glowing bulge) rotating slowly; args: counter, unit, sun (marker)."""
    a = ctx.a
    bg.space(ctx)
    c, T, u = ctx.c, ctx.T, ctx.u
    with ctx.layer(1.0):
        c.save(); c.translate(0, -40); c.scale(1, a("tilt", 0.55)); c.rotate(T * 3)
        r = random.Random(1)
        for k in range(1400):
            arm = k % 2
            t = r.random() ** 0.7
            ang = t * 4.2 + arm * math.pi + r.gauss(0, 0.25)
            rad_ = 40 + t * 520 + r.gauss(0, 18)
            x, y = math.cos(ang) * rad_, math.sin(ang) * rad_
            col = mix((180, 200, 255), (255, 220, 180), r.random())
            c.drawCircle(x, y, r.uniform(1.2, 3.6), P(col, 200 * (1 - t * 0.5)))
        c.drawCircle(0, 0, 200, rad((0, 0), 200, [(255, 240, 200, 255), (255, 200, 150, 120), (255, 180, 120, 0)]))
        for k in range(30):
            ang = k * 0.7
            rr = 120 + k * 14
            c.drawCircle(math.cos(ang) * rr, math.sin(ang) * rr, 60, glow((150, 100, 255), 40, 40))
        if a("sun"):
            ang = 3.3
            c.drawCircle(math.cos(ang) * 330, math.sin(ang) * 330, 10, glow((255, 230, 120), 6, 255))
        c.restore()
        if a("sun"):
            ang = 3.3 + math.radians(T * 3)
            ctx.anchor("sun", math.cos(ang) * 330, -40 + math.sin(ang) * 330 * a("tilt", 0.55))
        if a("counter"):
            lo = a("counter")
            n = lo * smooth(clamp(u / 0.6))
            text(c, a("fmt", "{:,.0f}").format(n), 0, 480, 110, (255, 255, 255), 255 * smooth(u / 0.2), glow_col=(120, 100, 255))
            if a("unit"):
                text(c, a("unit"), 0, 570, 54, (255, 212, 0), 255 * smooth(u / 0.2))


@scene("space.sun")
def sun_scene(ctx):
    """Close view of the Sun's boiling surface with an optional temperature readout."""
    a = ctx.a
    bg.space(ctx, stars=True)
    c, T, u = ctx.c, ctx.T, ctx.u
    with ctx.layer(1.0):
        star(c, 0, 150, a("r", 520), T, col=(255, 170, 60))
        rr = random.Random(4)
        for k in range(40):  # granulation cells
            an, d = rr.uniform(0, 6.28), rr.uniform(0, 470)
            x, y = math.cos(an) * d, 150 + math.sin(an) * d
            c.drawCircle(x, y, 40 + 10 * math.sin(T * 2 + k), glow((255, 230, 150), 18, 70 + 50 * math.sin(T * 3 + k)))
        ctx.anchor("sun", 200, -250)
        if a("temp"):
            n = a("temp") * smooth(clamp(u / 0.6))
            text(c, f"{n:,.0f}°C", 0, -300, 130, (255, 255, 255), 255 * smooth(u / 0.2), glow_col=(255, 120, 30))


@scene("space.saturn_bath")
def saturn_bath(ctx):
    """Saturn bobbing in a cosmic bathtub (a thought experiment)."""
    bg.space(ctx)
    c, T, u = ctx.c, ctx.T, ctx.u
    with ctx.layer(1.0):
        lvl = 180
        bob = 18 * math.sin(T * 1.3)
        planet(c, 0, lvl - 60 + bob, 300, T, "saturn", tilt=-14)
        c.save()
        tub = skia.Path(); tub.moveTo(-560, lvl - 30); tub.lineTo(560, lvl - 30); tub.cubicTo(560, 700, -560, 700, -560, lvl - 30); tub.close()
        c.drawPath(tub, lin((0, lvl), (0, 700), [(120, 190, 240, 200), (40, 100, 180, 230)]))
        c.restore()
        wv = [(-560 + 1120 * k / 40, lvl - 30 + 8 * math.sin(k * 0.6 + T * 2)) for k in range(41)]
        c.drawPath(smooth_path(wv, False), P((220, 240, 255), 220, stroke=8))
        c.drawRoundRect(skia.Rect(-600, lvl - 50, 600, lvl - 20), 15, 15, P((245, 245, 250)))
        rim = skia.Path(); rim.moveTo(-600, lvl - 35); rim.cubicTo(-600, 740, 600, 740, 600, lvl - 35)
        c.drawPath(rim, P((245, 245, 250), 255, stroke=26))
        for sx in (-380, 380):
            c.drawRoundRect(skia.Rect(sx - 30, 640, sx + 30, 760), 20, 20, P((220, 200, 120)))
        for k in range(6):
            ph = (T * 0.4 + k / 6) % 1
            c.drawCircle(-300 + k * 120, lvl - 40 - ph * 200, 14 + 10 * ph, P((255, 255, 255), 200 * (1 - ph), stroke=3))
        ctx.anchor("saturn", 0, lvl - 360 + bob)


@scene("space.saturn_fill")
def saturn_fill(ctx):
    """Saturn as a glass globe filling with tiny Earths (volume ~760 Earths)."""
    bg.space(ctx)
    c, T, u = ctx.c, ctx.T, ctx.u
    with ctx.layer(1.0):
        R = 420
        planet(c, 0, -20, R, T, "saturn", a=90)
        n = int(760 * smooth(clamp((u - 0.05) / 0.75)))
        r = random.Random(2)
        c.save(); c.clipPath(skia.Path.Circle(0, -20, R), doAntiAlias=True)
        cell = 2 * R / 28
        k = 0
        for j in range(28):
            for i in range(28):
                x, y = -R + (i + 0.5) * cell, R - 20 - (j + 0.5) * cell
                if (x) ** 2 + (y + 20) ** 2 < (R - 6) ** 2:
                    if k < n:
                        c.drawCircle(x, y, cell * 0.42, rad((x - 3, y - 3), cell * 0.5, [(120, 190, 255), (30, 90, 180)]))
                        c.drawCircle(x + 2, y, cell * 0.18, P((80, 170, 90)))
                    k += 1
        c.restore()
        text(c, f"{n} EARTHS", 0, 560, 100, (255, 255, 255), 255 * smooth(u / 0.2), glow_col=(60, 120, 255))


@scene("space.composition")
def composition(ctx):
    """Inside Saturn: hydrogen and helium atoms (the lightest elements)."""
    bg.space(ctx, nebula=(150, 120, 70), nebula2=(120, 90, 50))
    c, T, u = ctx.c, ctx.T, ctx.u
    with ctx.layer(1.0):
        r = random.Random(5)
        for k in range(26):
            he = k % 4 == 0
            x, y = r.uniform(-480, 480), r.uniform(-560, 560)
            x += 30 * math.sin(T * 0.7 + k)
            y += 30 * math.cos(T * 0.6 + k * 2)
            R = 70 if he else 50
            c.drawCircle(x, y, R * 1.8, P((255, 255, 255), 40, stroke=2))
            ang = T * 3 + k
            for e in range(2 if he else 1):
                c.drawCircle(x + R * 1.8 * math.cos(ang + e * math.pi), y + R * 1.8 * math.sin(ang + e * math.pi), 9, glow((120, 200, 255), 5, 255))
            c.drawCircle(x, y, R * 0.5, rad((x - 6, y - 6), R * 0.6, [(255, 200, 150), (230, 90, 70)] if not he else [(255, 240, 160), (230, 180, 60)]))
            text(c, "He" if he else "H", x, y + R * 0.2, int(R * 0.6), (40, 20, 20), 255)
            if k == 1:
                ctx.anchor("h", x, y - R)
            if k == 0:
                ctx.anchor("he", x, y - R)


@scene("space.density_bars")
def density_bars(ctx):
    bg.space(ctx)
    c, T, u = ctx.c, ctx.T, ctx.u
    items = ctx.a("items", [["WATER", 1.0, [80, 160, 255]], ["SATURN", 0.69, [230, 200, 140]], ["EARTH", 5.51, [80, 170, 120]]])
    mx = max(v for _, v, _ in items)
    with ctx.layer(1.0):
        for k, (lab, v, col) in enumerate(items):
            x = -300 + k * 300
            h = 900 * min(v, 2.0) / 2.0 * smooth(clamp((u - 0.1 - k * 0.12) / 0.4))
            c.drawRoundRect(skia.Rect(x - 90, 520 - h, x + 90, 520), 20, 20, P(tuple(col)))
            text(c, lab, x, 600, 54, (255, 255, 255), 255)
            text(c, f"{v:g} g/cm³", x, 500 - h, 48, (255, 255, 255), 255 * clamp(h / 50))
        c.drawLine(-520, 520 - 450, 520, 520 - 450, P((120, 180, 255), 200, stroke=4))
        text(c, "FLOATS BELOW THIS LINE", 0, 520 - 470, 38, (120, 180, 255), 220, name="Montserrat.ttf")


@scene("space.light_travel")
def light_travel(ctx):
    """Sunlight crossing to Earth. args: mode (travel|vanish|stars|ghost|gaze), clock (show m:ss timer)."""
    a = ctx.a
    c, T, u = ctx.c, ctx.T, ctx.u
    mode = a("mode", "travel")
    if mode == "gaze":
        bg.sky(ctx, (5, 8, 30), (30, 35, 80), sun=None, clouds=False)
        with ctx.layer(0.3):
            r = random.Random(7)
            for k in range(160):
                x, y = r.uniform(-700, 700), r.uniform(-1000, 300)
                tw = 0.6 + 0.4 * math.sin(T * r.uniform(1, 3) + k)
                c.drawCircle(x, y, r.uniform(1.5, 4.5), P((255, 255, 240), 255 * tw))
            c.drawPath(smooth_path([(-800, 250), (-500, -150), (0, -500), (500, -250), (800, 150)], False), glow((180, 160, 255), 60, 60))
        with ctx.layer(1.0):
            c.drawPath(smooth_path([(-700, 620), (-300, 560), (100, 600), (700, 540), (700, 1100), (-700, 1100)]), P((10, 12, 25)))
            # stargazer silhouette sitting on a hill, head tilted up
            x0, y0 = 80, 560
            c.drawCircle(x0, y0 - 190, 36, P((10, 12, 25)))
            c.drawPath(smooth_path([(x0 - 40, y0 - 150), (x0 + 40, y0 - 150), (x0 + 60, y0 - 10), (x0 - 70, y0 - 10)]), P((10, 12, 25)))
            c.drawLine(x0 + 30, y0 - 120, x0 + 110, y0 - 40, P((10, 12, 25), stroke=26))
            ctx.anchor("you", x0, y0 - 240)
        return
    bg.space(ctx)
    if mode in ("stars", "ghost"):
        with ctx.layer(1.0):
            r = random.Random(11)
            items = [(-330, -350, "8 LIGHT-YEARS"), (280, -150, "640 LIGHT-YEARS"), (-200, 200, "2,500 LIGHT-YEARS"), (300, 420, "4 LIGHT-YEARS")]
            for k, (x, y, lab) in enumerate(items):
                gone = mode == "ghost" and k == 1
                fade = 1 - smooth(clamp((u - 0.45) / 0.3)) if gone else 1
                if gone and fade < 0.6:  # the star itself is already gone; only its old light keeps arriving
                    c.drawCircle(x, y, 60, P((255, 255, 255), 120 * (1 - fade), stroke=3))
                    text(c, "GONE?", x, y + 120, 54, (255, 120, 120), 255 * (1 - fade))
                star(c, x, y, 26, T + k, col=[(200, 220, 255), (255, 140, 90), (255, 230, 170), (255, 210, 120)][k], a=255 * fade, flare=False)
                if mode == "stars":
                    e = smooth(clamp((u - 0.1 - k * 0.12) / 0.2))
                    text(c, lab, x, y + 90, 44, (255, 255, 255), 255 * e)
                    for j in range(3):  # light pulses travelling toward the viewer (screen centre bottom)
                        ph = (T * 0.4 + j / 3 + k * 0.2) % 1
                        px, py = x + (0 - x) * ph, y + (900 - y) * ph
                        c.drawCircle(px, py, 6 + 10 * ph, glow((255, 250, 220), 6, 200 * (1 - ph)))
            for k in range(60):
                x, y = r.uniform(-540, 540), r.uniform(-960, 960)
                c.drawCircle(x, y, r.uniform(1, 3), P((255, 255, 255), 120))
            ctx.anchor("gone", 280, -210)
        return
    with ctx.layer(1.0):
        sx, sy, ex, ey = -200, -380, 200, 300
        vanish = mode == "vanish"
        sun_a = 255
        if vanish:
            sun_a = 255 * (1 - smooth(clamp((u - 0.12) / 0.08)))
        if sun_a > 1:
            star(c, sx, sy, 170, T, col=(255, 190, 80), a=sun_a)
        # light front
        prog = smooth(clamp(u / 0.85))
        if vanish:
            # the last light already on its way keeps arriving; darkness follows behind it
            tail = clamp((u - 0.2) / 0.75)
            c.drawLine(sx + (ex - sx) * tail, sy + (ey - sy) * tail, ex, ey, P((255, 230, 150), 120, stroke=18))
            lit = 1 if tail < 0.97 else 0.15
        else:
            px, py = sx + (ex - sx) * prog, sy + (ey - sy) * prog
            c.drawLine(sx, sy, px, py, P((255, 230, 150), 120, stroke=18))
            c.drawCircle(px, py, 30, glow((255, 250, 220), 14, 255))
            lit = 1
        planet(c, ex, ey, 110, T, "earth", light=(-0.4, -0.7))
        if lit < 1:
            c.drawCircle(ex, ey, 112, P((0, 0, 10), 180))
        ctx.anchor("earth", ex - 60, ey - 120)
        ctx.anchor("sun", sx + 120, sy - 100)
        if a("clock", True):
            secs = 500 * (prog if not vanish else clamp((u - 0.2) / 0.75))
            text(c, f"{int(secs // 60)} MIN {int(secs % 60):02d} S", 0, 620, 96, (255, 255, 255), 255, glow_col=(255, 160, 40))
