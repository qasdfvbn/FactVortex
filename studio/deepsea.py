"""Deep-sea documentary scene modules (drawn in screen-centred coordinates, floor at y≈380).

Each function f(director, c, t, tl, d, m) draws one visual event; they are attached to
DocDirector as v_<name>. All are original procedural drawings based on the cited sources:
black-smoker vents with tube worms (Riftia), the hadal trench, amphipods and xenophyophores,
the hadal snailfish, a whale fall, pressure demonstrations, dragonfish red light, the vampire
squid's filaments, the dumbo octopus, sonar mapping and an ROV."""
import math
import random

import numpy as np
import skia

from .core import clamp, ease_out, glow_paint, mix, rgba, smooth

FLOOR = 380


def _p(**kw):
    return skia.Paint(AntiAlias=True, **kw)


def _floor(c, t, col=(28, 30, 40)):
    path = skia.Path()
    path.moveTo(-1100, 700); path.lineTo(-1100, FLOOR)
    for i in range(45):
        x = -1100 + i * 50
        path.lineTo(x, FLOOR + 10 * math.sin(i * 0.7) + 6 * math.sin(i * 2.1))
    path.lineTo(1100, 700); path.close()
    c.drawPath(path, _p(Shader=skia.GradientShader.MakeLinear([(0, FLOOR - 20), (0, 560)], [rgba(*col), rgba(4, 5, 9)])))


# ---------------------------------------------------------------- vents ---
def _chimney(c, t, x, base, h, w):
    rnd = random.Random(int(x))
    path = skia.Path()
    path.moveTo(x - w, base)
    for i in range(12):
        u = i / 11
        path.lineTo(x - w * (1 - 0.55 * u) + rnd.uniform(-8, 8), base - h * u)
    for i in range(12):
        u = 1 - i / 11
        path.lineTo(x + w * (1 - 0.55 * u) + rnd.uniform(-8, 8), base - h * u)
    path.close()
    c.drawPath(path, _p(Shader=skia.GradientShader.MakeLinear([(x - w, 0), (x + w, 0)],
                                                            [rgba(40, 34, 30), rgba(85, 70, 55), rgba(25, 20, 18)], [0, 0.4, 1])))
    for k in range(5):  # mineral ledges
        yy = base - h * (0.2 + 0.15 * k)
        c.drawOval(skia.Rect(x - w * 0.9, yy - 6, x + w * 0.9, yy + 6), _p(Color=rgba(110, 90, 60, 160)))
    c.drawCircle(x, base - h, w * 0.5, glow_paint(rgba(255, 120, 40, 150), w * 0.4))  # hot orifice glow
    # black smoke plume (billows rise, grow and drift)
    for i in range(26):
        u = ((t * 0.18 + i / 26) % 1.0)
        r = w * 0.35 + u * w * 2.4
        px = x + 50 * u * math.sin(i * 1.7) + 80 * u * u
        py = base - h - u * 520
        a = int(200 * (1 - u))
        c.drawCircle(px, py, r, glow_paint(rgba(int(20 + 30 * (1 - u)), 18, 16, a), r * 0.5))


def _tubeworms(c, t, x0, base, n=14, scale=1.0, seed=3):
    rnd = random.Random(seed)
    for i in range(n):
        x = x0 + rnd.uniform(-130, 130) * scale
        h = rnd.uniform(110, 230) * scale
        lean = rnd.uniform(-0.25, 0.25)
        top = (x + lean * h, base - h)
        c.drawLine(x, base, top[0], top[1], _p(Color=rgba(235, 230, 215), StrokeWidth=13 * scale,
                                               StrokeCap=skia.Paint.kRound_Cap))
        sway = 6 * math.sin(t * 1.3 + i)
        # red plume (gas exchange with blood haemoglobin)
        for k in range(7):
            a = math.radians(-90 + (k - 3) * 16)
            L = 34 * scale
            c.drawLine(top[0], top[1], top[0] + math.cos(a) * L + sway, top[1] + math.sin(a) * L,
                       _p(Color=rgba(220, 40, 50), StrokeWidth=6 * scale, StrokeCap=skia.Paint.kRound_Cap))


def v_vent(dd, c, t, tl, d, m):
    _floor(c, t)
    _chimney(c, t, -120, FLOOR + 10, 430, 70)
    _chimney(c, t, 330, FLOOR + 10, 260, 45)
    _tubeworms(c, t, -120, FLOOR + 6, 12, 0.8)
    _tubeworms(c, t, 330, FLOOR + 6, 8, 0.6, seed=8)
    _shrimp_swarm(c, t, -120, FLOOR - 140)


def v_vent_close(dd, c, t, tl, d, m):
    _floor(c, t)
    _chimney(c, t, 0, FLOOR + 40, 700, 120)
    # heat shimmer + temperature callout
    a = smooth((tl - 0.6) / 0.6)
    c.drawLine(140, -300, 380, -380, _p(Color=rgba(255, 212, 0, int(255 * a)), StrokeWidth=3))
    c.drawString("> 400 °C", 390, -370, dd.f_big, _p(Color=rgba(255, 160, 60, int(255 * a))))
    c.drawString("does not boil: high pressure", 392, -325, dd.f_small, _p(Color=rgba(255, 255, 255, int(220 * a))))


def _shrimp_swarm(c, t, x0, y0):
    rnd = random.Random(4)
    for i in range(18):
        ang = rnd.uniform(0, 6.3) + t * rnd.uniform(0.2, 0.5)
        r = rnd.uniform(40, 150)
        x, y = x0 + math.cos(ang) * r, y0 + math.sin(ang) * r * 0.5
        c.save(); c.translate(x, y); c.rotate(math.degrees(ang) + 90)
        c.drawOval(skia.Rect(-10, -4, 10, 4), _p(Color=rgba(230, 210, 200, 220)))
        c.restore()


def v_tubeworms(dd, c, t, tl, d, m):
    _floor(c, t)
    _tubeworms(c, t, -250, FLOOR + 10, 16, 1.5, seed=5)
    # cutaway of one worm: trophosome packed with symbiotic bacteria
    a = smooth((tl - 1.5) / 0.8)
    if a > 0:
        cx, cy = 420, -40
        c.drawRoundRect(skia.Rect(cx - 70, cy - 230, cx + 70, cy + 230), 60, 60, _p(Color=rgba(235, 230, 215, int(230 * a))))
        c.drawRoundRect(skia.Rect(cx - 45, cy - 170, cx + 45, cy + 200), 40, 40, _p(Color=rgba(120, 60, 50, int(230 * a))))
        rnd = random.Random(2)
        for i in range(140):
            x, y = cx + rnd.uniform(-38, 38), cy + rnd.uniform(-160, 190)
            pulse = 0.5 + 0.5 * math.sin(t * 3 + i)
            c.drawCircle(x, y, 3.2, _p(Color=rgba(140, 255, 160, int(200 * a * (0.5 + 0.5 * pulse)))))
        for k in range(7):
            ang = math.radians(-90 + (k - 3) * 15)
            c.drawLine(cx, cy - 230, cx + math.cos(ang) * 80, cy - 230 + math.sin(ang) * 80,
                       _p(Color=rgba(220, 40, 50, int(255 * a)), StrokeWidth=9, StrokeCap=skia.Paint.kRound_Cap))
        c.drawString("NO MOUTH, NO GUT", cx + 110, cy - 120, dd.f_med, _p(Color=rgba(255, 255, 255, int(255 * a))))
        c.drawString("bacteria inside make food", cx + 110, cy - 80, dd.f_small, _p(Color=rgba(140, 255, 160, int(255 * a))))
        c.drawString("H₂S + O₂ + CO₂ → sugar", cx + 110, cy - 40, dd.f_small, _p(Color=rgba(255, 212, 0, int(255 * a))))


# --------------------------------------------------------------- hadal ---
def v_trench(dd, c, t, tl, d, m):
    """Descending between converging trench walls (walls scroll up = we sink)."""
    scroll = (t * 60) % 400
    for side in (-1, 1):
        path = skia.Path()
        path.moveTo(side * 1100, -700)
        for i in range(30):
            y = -700 + i * 50
            j = (y + scroll) / 400
            x = side * (360 - 120 * (y + 540) / 1080 + 50 * math.sin(j * 6.3 + side) + 25 * math.sin(j * 17))
            path.lineTo(x, y)
        path.lineTo(side * 1100, 800); path.close()
        c.drawPath(path, _p(Shader=skia.GradientShader.MakeLinear([(side * 200, 0), (side * 900, 0)],
                                                                [rgba(40, 46, 58), rgba(6, 8, 14)])))
    if dd.items[dd._item(t)]["depth"][1] > 10000:
        c.drawCircle(0, 300, 120, glow_paint(rgba(120, 200, 255, int(60 * smooth(tl / d))), 80))


def _amphipod(c, x, y, s, t, ph):
    c.save(); c.translate(x, y); c.scale(s, s)
    for k in range(7):  # curved segmented body
        a = math.radians(-70 + k * 22)
        c.drawCircle(math.cos(a) * 26, math.sin(a) * 14, 9 - k * 0.6, _p(Color=rgba(240, 225, 210, 230)))
    for k in range(6):  # legs paddling
        lx = -18 + k * 7
        c.drawLine(lx, 8, lx + 6 * math.sin(t * 14 + k + ph), 22, _p(Color=rgba(240, 225, 210, 200), StrokeWidth=2))
    c.drawLine(26, -8, 46, -22 + 3 * math.sin(t * 6), _p(Color=rgba(240, 225, 210, 200), StrokeWidth=2))
    c.restore()


def v_amphipods(dd, c, t, tl, d, m):
    _floor(c, t, (34, 34, 42))
    rnd = random.Random(6)
    for i in range(9):  # xenophyophores: delicate single-celled shells
        x, s = rnd.uniform(-800, 800), rnd.uniform(20, 46)
        for k in range(9):
            a = k * 0.7
            c.drawOval(skia.Rect(x + math.cos(a) * s * 0.5 - s * 0.4, FLOOR - s - math.sin(a) * s * 0.4 - s * 0.3,
                                 x + math.cos(a) * s * 0.5 + s * 0.4, FLOOR - s - math.sin(a) * s * 0.4 + s * 0.3),
                       _p(Style=skia.Paint.kStroke_Style, StrokeWidth=2, Color=rgba(220, 210, 190, 170)))
    for i in range(16):
        ph = rnd.uniform(0, 6.3)
        x = (rnd.uniform(-900, 900) + t * 40 * rnd.choice([-1, 1])) % 1900 - 950
        y = FLOOR - 20 - rnd.uniform(0, 160) + 10 * math.sin(t * 2 + ph)
        _amphipod(c, x, y, rnd.uniform(0.6, 1.3), t, ph)


def v_snailfish(dd, c, t, tl, d, m):
    v_amphipods(dd, c, t, tl, d, m)
    # hadal snailfish: pale, translucent, tadpole-like, big head, gentle undulation
    x = -200 + 90 * smooth(tl / d) + 20 * math.sin(t * 0.7)
    y = FLOOR - 200 + 12 * math.sin(t * 1.1)
    n = 20
    pts = []
    for i in range(n):
        s = i / (n - 1)
        pts.append((x - s * 420, y + 26 * s * s * math.sin(t * 3 - s * 5)))
    w = [80 * (1 - s) ** 0.7 + 6 for s in np.linspace(0, 1, n)]
    path = skia.Path()
    path.moveTo(*pts[0])
    for (px, py), ww in zip(pts, w):
        path.lineTo(px, py - ww / 2)
    for (px, py), ww in zip(reversed(pts), reversed(w)):
        path.lineTo(px, py + ww / 2)
    path.close()
    c.drawPath(path, glow_paint(rgba(255, 210, 210, 60), 14))
    c.drawPath(path, _p(Shader=skia.GradientShader.MakeLinear([(x, y - 40), (x, y + 40)],
                                                            [rgba(255, 220, 215, 200), rgba(230, 170, 175, 150)])))
    c.drawCircle(x - 40, y - 12, 7, _p(Color=rgba(30, 30, 40)))
    # pectoral fin fluttering
    fin = skia.Path(); fin.moveTo(x - 70, y + 10)
    fin.quadTo(x - 110, y + 60 + 15 * math.sin(t * 5), x - 150, y + 30); fin.close()
    c.drawPath(fin, _p(Color=rgba(255, 215, 210, 140)))


# --------------------------------------------------------------- whale ---
def v_whale_fall(dd, c, t, tl, d, m):
    _floor(c, t)
    ox, oy = -100, FLOOR - 20
    bone = _p(Color=rgba(225, 220, 200))
    for i in range(26):  # vertebrae
        x = ox + i * 32 - 300
        c.drawRoundRect(skia.Rect(x - 12, oy - 22 - 4 * math.sin(i * 0.3), x + 12, oy - 4), 5, 5, bone)
    for i in range(12):  # ribs
        x = ox - 240 + i * 30
        r = skia.Path(); r.moveTo(x, oy - 22)
        r.quadTo(x + 40, oy - 160 + i * 4, x + 60, oy - 4)
        c.drawPath(r, _p(Style=skia.Paint.kStroke_Style, StrokeWidth=7, Color=rgba(225, 220, 200)))
    c.drawOval(skia.Rect(ox - 560, oy - 70, ox - 300, oy), bone)  # skull
    # bacterial mats + scavengers (hagfish, crabs)
    rnd = random.Random(1)
    for i in range(10):
        x = ox - 500 + i * 90
        c.drawOval(skia.Rect(x - 50, FLOOR - 6, x + 50, FLOOR + 10), _p(Color=rgba(250, 250, 240, 90)))
    for i in range(6):
        ph = rnd.uniform(0, 6.3)
        x = ox - 400 + rnd.uniform(0, 800)
        y = oy - 60 - rnd.uniform(0, 80)
        p = skia.Path(); p.moveTo(x, y)
        for k in range(1, 14):
            p.lineTo(x + k * 12, y + 8 * math.sin(t * 4 + k * 0.7 + ph))
        c.drawPath(p, _p(Style=skia.Paint.kStroke_Style, StrokeWidth=9, Color=rgba(170, 120, 130),
                         StrokeCap=skia.Paint.kRound_Cap))
    for i in range(4):
        x = ox - 300 + i * 180 + 20 * math.sin(t * 0.8 + i)
        c.drawOval(skia.Rect(x - 18, FLOOR - 22, x + 18, FLOOR - 4), _p(Color=rgba(200, 90, 60)))
        for k in (-1, 1):
            c.drawLine(x + k * 14, FLOOR - 12, x + k * 30, FLOOR - 2 + 3 * math.sin(t * 8 + i), _p(Color=rgba(200, 90, 60), StrokeWidth=3))


# ------------------------------------------------------------ pressure ---
def v_pressure(dd, c, t, tl, d, m):
    atm = 1 + m / 10
    # column of 10 m slices stacking on a cube; arrows squeeze it
    h = 520
    c.drawRect(skia.Rect(-640, -h / 2, -560, h / 2), _p(Color=rgba(40, 120, 200, 120)))
    n = int(clamp(m / 4300) * 40)
    for i in range(n):
        y = h / 2 - (i + 1) * (h / 40)
        c.drawRect(skia.Rect(-640, y, -560, y + h / 40 - 2), _p(Color=rgba(80, 170, 255, 200)))
    c.drawString("each band = 10 m of water = +1 atm", -660, h / 2 + 50, dd.f_small, _p(Color=rgba(255, 255, 255, 210)))
    s = 140
    c.drawRect(skia.Rect(-s, -s, s, s), _p(Style=skia.Paint.kStroke_Style, StrokeWidth=4, Color=rgba(255, 255, 255, 200)))
    for k in range(4):
        a = k * math.pi / 2
        ux, uy = math.cos(a), math.sin(a)
        L = 60 + 10 * math.sin(t * 4)
        x0, y0 = ux * (s + 30 + L), uy * (s + 30 + L)
        x1, y1 = ux * (s + 20), uy * (s + 20)
        c.drawLine(x0, y0, x1, y1, _p(StrokeWidth=10, Color=rgba(255, 212, 0), StrokeCap=skia.Paint.kRound_Cap))
    txt = f"{atm:,.0f} atm"
    w = dd.f_big.measureText(txt)
    c.drawString(txt, -w / 2, 22, dd.f_big, _p(Color=rgba(255, 255, 255)))


def v_pressure_cup(dd, c, t, tl, d, m):
    u = smooth(clamp((tl - 1.0) / max(1.0, d - 2.5)))
    for k, (x, shrink, label) in enumerate(((-300, 0.0, "SURFACE"), (300, u, "AFTER 4,000 m"))):
        sc = 1 - 0.55 * shrink
        top, bot = 150 * sc, 105 * sc
        hgt = 300 * sc
        path = skia.Path()
        path.moveTo(x - top, 120 - hgt); path.lineTo(x + top, 120 - hgt)
        path.lineTo(x + bot, 120); path.lineTo(x - bot, 120); path.close()
        c.drawPath(path, _p(Shader=skia.GradientShader.MakeLinear([(x - top, 0), (x + top, 0)],
                                                                [rgba(210, 210, 205), rgba(255, 255, 250), rgba(200, 200, 195)])))
        c.drawRect(skia.Rect(x - top * 1.05, 120 - hgt - 14 * sc, x + top * 1.05, 120 - hgt), _p(Color=rgba(240, 240, 235)))
        w = dd.f_med.measureText(label)
        c.drawString(label, x - w / 2, 200, dd.f_med, _p(Color=rgba(255, 212, 0)))


# ------------------------------------------------------------- animals ---
def v_dragonfish(dd, c, t, tl, d, m):
    x, y = -150 + 30 * math.sin(t * 0.4), 0
    n = 24
    pts = [(x - i * 22, y + 14 * (i / n) ** 2 * math.sin(t * 3 - i * 0.3)) for i in range(n)]
    path = skia.Path(); path.moveTo(*pts[0])
    for i, (px, py) in enumerate(pts):
        path.lineTo(px, py - 26 * (1 - i / n) - 4)
    for i, (px, py) in reversed(list(enumerate(pts))):
        path.lineTo(px, py + 26 * (1 - i / n) + 4)
    path.close()
    c.drawPath(path, _p(Color=rgba(18, 16, 22)))
    c.drawPath(path, _p(Style=skia.Paint.kStroke_Style, StrokeWidth=2, Color=rgba(80, 80, 110, 160)))
    # red searchlight from the suborbital photophore
    beam = skia.Path(); beam.moveTo(x + 10, y + 6); beam.lineTo(x + 700, y - 120); beam.lineTo(x + 700, y + 160); beam.close()
    on = 0.7 + 0.3 * math.sin(t * 1.5)
    c.drawPath(beam, _p(Shader=skia.GradientShader.MakeLinear([(x, 0), (x + 700, 0)], [rgba(255, 30, 30, int(110 * on)), rgba(255, 30, 30, 0)])))
    c.drawCircle(x + 6, y + 6, 9, glow_paint(rgba(255, 40, 40, 255), 6))
    c.drawCircle(x - 30, y + 14, 6, glow_paint(rgba(80, 160, 255, 220), 5))
    # prey only visible in the red beam
    for i in range(5):
        px, py = x + 350 + i * 60, y - 20 + 30 * math.sin(i + t)
        c.drawOval(skia.Rect(px - 14, py - 6, px + 14, py + 6), _p(Color=rgba(200, 40, 40, int(220 * on))))
    c.drawString("RED LIGHT", x + 420, y - 170, dd.f_med, _p(Color=rgba(255, 80, 80)))
    c.drawString("invisible to most deep-sea eyes", x + 420, y - 135, dd.f_small, _p(Color=rgba(255, 255, 255, 210)))


def v_vampire_squid(dd, c, t, tl, d, m):
    x, y = -60, -40
    # webbed cloak of 8 arms
    web = skia.Path()
    web.moveTo(x - 120, y)
    for k in range(9):
        a = math.radians(200 - k * 27.5)
        r = 150 + 15 * math.sin(t * 1.3 + k)
        web.lineTo(x + math.cos(a) * r, y + 40 + abs(math.sin(a)) * r * 0.9)
    web.lineTo(x + 120, y); web.close()
    c.drawPath(web, _p(Color=rgba(110, 20, 30, 230)))
    c.drawOval(skia.Rect(x - 95, y - 190, x + 95, y + 30), _p(Shader=skia.GradientShader.MakeRadial(
        (x - 20, y - 100), 160, [rgba(170, 40, 50), rgba(90, 10, 20)])))
    for s in (-1, 1):  # fins + large blue eyes
        c.drawOval(skia.Rect(x + s * 70 - 30, y - 170, x + s * 70 + 30, y - 120), _p(Color=rgba(130, 25, 35)))
        c.drawCircle(x + s * 46, y - 40, 22, _p(Color=rgba(140, 200, 255)))
        c.drawCircle(x + s * 46, y - 40, 10, _p(Color=rgba(10, 20, 40)))
    # two long retractile filaments collecting marine snow
    for s in (-1, 1):
        p = skia.Path(); p.moveTo(x + s * 20, y + 60)
        for k in range(1, 30):
            p.lineTo(x + s * (20 + k * 18), y + 60 + k * 6 + 14 * math.sin(t * 1.2 + k * 0.4))
        c.drawPath(p, _p(Style=skia.Paint.kStroke_Style, StrokeWidth=2.5, Color=rgba(255, 240, 230, 200)))
        for k in range(5, 30, 6):
            c.drawCircle(x + s * (20 + k * 18), y + 60 + k * 6 + 14 * math.sin(t * 1.2 + k * 0.4), 4, _p(Color=rgba(240, 240, 255, 220)))


def v_dumbo(dd, c, t, tl, d, m):
    x, y = 20 * math.sin(t * 0.5), -60 + 20 * math.sin(t * 0.8)
    flap = math.sin(t * 2.4)
    for s in (-1, 1):  # ear-like fins flapping
        c.save(); c.translate(x + s * 95, y - 120); c.rotate(s * (20 + 25 * flap))
        c.drawOval(skia.Rect(-55, -28, 55, 28), _p(Color=rgba(240, 170, 160)))
        c.restore()
    web = skia.Path(); web.moveTo(x - 110, y)
    for k in range(9):
        a = math.radians(180 - k * 22.5)
        r = 170 + 20 * math.sin(t * 1.5 + k) - 30 * flap
        web.lineTo(x + math.cos(a) * r, y + 30 + abs(math.sin(a)) * r * 0.8)
    web.lineTo(x + 110, y); web.close()
    c.drawPath(web, _p(Color=rgba(230, 150, 150, 220)))
    c.drawOval(skia.Rect(x - 110, y - 190, x + 110, y + 40), _p(Shader=skia.GradientShader.MakeRadial(
        (x - 30, y - 110), 170, [rgba(255, 210, 200), rgba(230, 150, 145)])))
    for s in (-1, 1):
        c.drawCircle(x + s * 45, y - 40, 14, _p(Color=rgba(20, 15, 20)))


# ------------------------------------------------------- exploration ---
def v_mapping(dd, c, t, tl, d, m):
    u = smooth(tl / d)
    # seafloor relief as a coloured wireframe, revealed by a sonar fan
    rows, cols = 14, 40
    reveal = -900 + 1800 * u
    for r in range(rows):
        pts = []
        for k in range(cols + 1):
            x = -900 + k * 45
            z = r / rows
            hgt = 120 * math.sin(k * 0.3 + r * 0.5) + 60 * math.sin(k * 0.9 - r)
            pts.append((x, 120 + z * 260 - hgt * (0.4 + z * 0.6)))
        p = skia.Path(); p.moveTo(*pts[0])
        for q in pts[1:]:
            p.lineTo(*q)
        c.save(); c.clipRect(skia.Rect(-1000, -600, reveal, 600))
        col = mix((255, 120, 60), (60, 120, 255), r / rows)
        c.drawPath(p, _p(Style=skia.Paint.kStroke_Style, StrokeWidth=2, Color=rgba(*col, 220)))
        c.restore()
    # ship + sonar fan
    sx = reveal
    c.drawRect(skia.Rect(sx - 60, -420, sx + 60, -395), _p(Color=rgba(220, 220, 230)))
    fan = skia.Path(); fan.moveTo(sx, -395); fan.lineTo(sx - 160, 200); fan.lineTo(sx + 160, 200); fan.close()
    c.drawPath(fan, _p(Color=rgba(120, 220, 255, 40)))
    c.drawString("~25% OF THE SEA FLOOR MAPPED IN HIGH DETAIL", -560, -470, dd.f_med, _p(Color=rgba(255, 212, 0)))


def v_rov(dd, c, t, tl, d, m):
    x, y = -250 + 120 * smooth(tl / d), -80 + 10 * math.sin(t)
    c.drawLine(x, y - 70, x - 200, -600, _p(Style=skia.Paint.kStroke_Style, StrokeWidth=4, Color=rgba(255, 200, 40)))
    c.drawRoundRect(skia.Rect(x - 110, y - 70, x + 110, y + 60), 12, 12, _p(Color=rgba(240, 190, 40)))
    c.drawRect(skia.Rect(x - 110, y + 20, x + 110, y + 60), _p(Color=rgba(60, 60, 70)))
    for s in (-1, 1):  # lights with beams
        lx = x + 110
        beam = skia.Path(); beam.moveTo(lx, y - 30 + s * 20); beam.lineTo(lx + 700, y - 200 + s * 160); beam.lineTo(lx + 700, y + 40 + s * 160); beam.close()
        c.drawPath(beam, _p(Shader=skia.GradientShader.MakeLinear([(lx, 0), (lx + 700, 0)], [rgba(255, 255, 230, 90), rgba(255, 255, 230, 0)])))
        c.drawCircle(lx, y - 30 + s * 20, 10, glow_paint(rgba(255, 255, 230, 255), 6))
    dd.jelly2.place((x + 520, y - 40))
    dd.jelly2.step(t)
    dd.jelly2.draw(c, t, alpha=0.9, glow=0.6)


def attach(cls):
    for name, fn in list(globals().items()):
        if name.startswith("v_"):
            setattr(cls, name, (lambda f: lambda self, c, t, tl, d, m: f(self, c, t, tl, d, m))(fn))
    return cls
