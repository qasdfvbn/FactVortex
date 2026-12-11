"""Objects: honey jar / pot, spoon, clock, calendar, scale."""
import math
import random

import skia

from . import bg, scene
from .base import P, blob, clamp, glow, lin, mix, rad, shadow, smooth, smooth_path, text

HONEY = (235, 150, 20)


def jar(c, x, y, s, T, state="open", crystal=0.0, warm=0.0, lid=0.0, drip=True, ancient=False):
    """Glass honey jar (or clay pot when ancient). crystal 0..1 turns honey opaque/grainy."""
    shadow(c, x, y + 250 * s, 210 * s, 110)
    if ancient:
        body = smooth_path([(x - 120 * s, y - 200 * s), (x - 190 * s, y - 60 * s), (x - 200 * s, y + 120 * s),
                            (x - 120 * s, y + 245 * s), (x + 120 * s, y + 245 * s), (x + 200 * s, y + 120 * s),
                            (x + 190 * s, y - 60 * s), (x + 120 * s, y - 200 * s)])
        c.drawPath(body, rad((x - 70 * s, y - 60 * s), 330 * s, [(205, 130, 75), (160, 92, 50), (90, 50, 26)], [0, 0.5, 1]))
        for k in range(3):
            yy = y - 40 * s + k * 70 * s
            c.drawArc(skia.Rect(x - 196 * s, yy - 30 * s, x + 196 * s, yy + 30 * s), 0, 180, False, P((70, 38, 18), 200, stroke=5 * s))
        c.drawRect(skia.Rect(x - 120 * s, y - 250 * s, x + 120 * s, y - 196 * s), P((140, 80, 44)))
        c.drawOval(skia.Rect(x - 128 * s, y - 270 * s, x + 128 * s, y - 230 * s), P((110, 62, 32)))
        c.drawOval(skia.Rect(x - 100 * s, y - 262 * s, x + 100 * s, y - 238 * s), rad((x, y - 250 * s), 100 * s, [(255, 190, 60), (190, 110, 10)]))
        return
    w, h = 190 * s, 230 * s
    glass = skia.RRect.MakeRectXY(skia.Rect(x - w, y - h, x + w, y + h), 60 * s, 60 * s)
    hc = mix(HONEY, (255, 230, 170), crystal * 0.6)
    hc = mix(hc, (255, 190, 60), warm * 0.4)
    level = y - h * 0.62
    c.save()
    c.clipRRect(glass)
    c.drawRect(skia.Rect(x - w, level, x + w, y + h), rad((x - w * 0.3, level + h * 0.6), w * 1.6,
                                                         [(*mix(hc, (255, 255, 255), 0.35), 245), (*hc, 245), (*mix(hc, (60, 20, 0), 0.6), 250)], [0, 0.45, 1]))
    # honey surface wave
    c.drawPath(smooth_path([(x - w, level)] + [(x - w + 2 * w * k / 10, level + 4 * s * math.sin(T * 1.4 + k)) for k in range(11)] + [(x + w, level + 30 * s), (x - w, level + 30 * s)]),
               P(mix(hc, (255, 255, 255), 0.4), 200))
    if crystal > 0.01:
        r = random.Random(4)
        for k in range(int(260 * crystal)):
            px, py = r.uniform(x - w, x + w), r.uniform(level + 10 * s, y + h)
            c.drawRect(skia.Rect(px, py, px + r.uniform(4, 10) * s, py + r.uniform(4, 10) * s), P((255, 245, 215), 140 * crystal))
    # light caustic inside honey
    for k in range(5):
        a = T * 0.6 + k * 1.3
        c.drawCircle(x + math.sin(a) * w * 0.5, level + h * 0.6 + math.cos(a * 1.3) * h * 0.4, 60 * s, glow((255, 230, 140), 30 * s, 60 * (1 - crystal)))
    if warm > 0.01:
        c.drawRect(skia.Rect(x - w, y - h, x + w, y + h), rad((x, y + h), h * 2, [(255, 120, 40, int(120 * warm)), (255, 120, 40, 0)]))
    c.restore()
    c.drawRRect(glass, P((255, 255, 255), 70, stroke=6 * s))
    c.drawRoundRect(skia.Rect(x - w * 0.78, y - h * 0.85, x - w * 0.6, y + h * 0.6), 20 * s, 20 * s, P((255, 255, 255), 70))
    # neck + lid
    c.drawRect(skia.Rect(x - w * 0.8, y - h - 30 * s, x + w * 0.8, y - h + 4 * s), P((255, 255, 255), 50))
    if lid > 0:
        ly = y - h - 30 * s - (1 - lid) * 260 * s
        la = 255 * clamp(lid * 2)
        c.drawRoundRect(skia.Rect(x - w * 0.9, ly - 60 * s, x + w * 0.9, ly + 4 * s), 14 * s, 14 * s,
                        lin((0, ly - 60 * s), (0, ly), [(230, 190, 60, la), (150, 100, 20, la)]))
        for k in range(9):
            xx = x - w * 0.8 + k * w * 0.2
            c.drawLine(xx, ly - 54 * s, xx, ly - 4 * s, P((120, 80, 10), la * 0.5, stroke=3 * s))
    elif drip:
        # wooden dipper above, honey ribbon falling in
        dx, dy = x + 30 * s, y - h - 210 * s
        c.save(); c.translate(dx, dy); c.rotate(-18)
        c.drawRoundRect(skia.Rect(-14 * s, -260 * s, 14 * s, 0), 10 * s, 10 * s, P((150, 100, 50)))
        for k in range(6):
            c.drawOval(skia.Rect(-44 * s, -8 * s + k * 18 * s, 44 * s, 10 * s + k * 18 * s), P((170 - k * 6, 115, 60)))
        c.restore()
        top = dy + 110 * s
        wob = 6 * s * math.sin(T * 3)
        ribbon = smooth_path([(dx - 6 * s, top), (dx - 4 * s + wob, (top + level) / 2), (dx + 2 * s, level),
                              (dx + 10 * s, level), (dx + 6 * s + wob, (top + level) / 2), (dx + 10 * s, top)])
        c.drawPath(ribbon, lin((dx, top), (dx, level), [(255, 200, 60, 240), (220, 130, 10, 240)]))
        ph = (T * 0.9) % 1
        c.drawCircle(dx + 4 * s, level - 6 * s + 0 * ph, (10 + 10 * math.sin(ph * math.pi)) * s, P((255, 190, 50), 230))


@scene("things.honey_jar")
def honey_jar(ctx):
    a = ctx.a
    bgk = a("bg", "warm")
    {"warm": bg.warm, "tomb": bg.tomb, "meadow": bg.meadow}[bgk](ctx)
    c = ctx.c
    u, T = ctx.u, ctx.T
    state = a("state", "open")
    with ctx.layer(1.0):
        crystal = warm = 0.0
        lid = 0.0
        if state == "sealed":
            lid = smooth(u / 0.35)
        elif state == "crystal":
            crystal = smooth(u / 0.4) * (1 - smooth((u - 0.55) / 0.4))
            warm = smooth((u - 0.45) / 0.3) * (1 - smooth((u - 0.9) / 0.2))
            lid = 1.0
        if state == "sealed" and u > 0.2:  # time passes: calendar pages fly off behind the jar
            for k in range(8):
                ph = (u * 3 + k / 8) % 1
                x = -460 + 920 * ph
                yy = 120 - 170 * math.sin(ph * math.pi)
                al = 230 * math.sin(ph * math.pi) * clamp((u - 0.2) * 5)
                c.save(); c.translate(x, yy); c.rotate(ph * 300 - 150)
                c.drawRect(skia.Rect(-60, -70, 60, 70), P((245, 240, 230), al))
                c.drawRect(skia.Rect(-60, -70, 60, -40), P((210, 60, 50), al))
                c.restore()
        if state == "crystal":  # warm water bath (fades in), with steam
            wa = smooth((u - 0.35) / 0.25)
            if wa > 0.01:
                bowl = skia.Path()
                bowl.moveTo(-430, 180); bowl.cubicTo(-430, 470, 430, 470, 430, 180); bowl.close()
                c.drawPath(bowl, lin((0, 180), (0, 420), [(150, 200, 240, 200 * wa), (40, 90, 160, 230 * wa)]))
                c.drawOval(skia.Rect(-430, 160, 430, 200), P((200, 230, 255), 200 * wa))
                for k in range(7):
                    ph = (T * 0.35 + k / 7) % 1
                    c.drawCircle(-330 + k * 110 + 25 * math.sin(T + k), 150 - ph * 420, 26 + 34 * ph, glow((255, 255, 255), 22, 110 * (1 - ph) * wa))
        jar(c, 0, 40, a("scale", 1.25), T, crystal=crystal, warm=warm, lid=lid, drip=state == "open",
            ancient=a("ancient", False))
        ctx.anchor("jar", 150, -80)
        if state == "sealed":
            yrs = int(round(3000 * smooth(clamp((u - 0.25) / 0.6)), -1))
            text(c, f"{yrs:,} YEARS", 0, 520, 90, (255, 230, 170), 255 * clamp((u - 0.2) * 5), glow_col=(255, 150, 30))


@scene("things.honey_pot_tomb")
def honey_pot_tomb(ctx):
    bg.tomb(ctx)
    c = ctx.c
    u, T = ctx.u, ctx.T
    with ctx.layer(1.0):
        for k, (x, s) in enumerate(((-260, 0.7), (250, 0.8))):
            from .things import jar as _j
            _j(c, x, 260, s, T, ancient=True)
        jar(c, 0, 210, 1.05, T, ancient=True)
        ctx.anchor("pot", 0, -40)
        # archaeologist's flashlight sweeping
        ang = -40 + 50 * smooth(u)
        c.save(); c.rotate(ang)
        beam = skia.Path(); beam.moveTo(0, -1300); beam.lineTo(-230, 300); beam.lineTo(230, 300); beam.close()
        c.restore()
        bx = 600 * math.sin(math.radians(ang)) * 0.4
        c.drawCircle(bx, 150, 380, rad((bx, 150), 380, [(255, 250, 220, 90), (255, 250, 220, 0)]))


def _proj(p, rx, ry, f=900):
    x, y, z = p
    cy, sy = math.cos(ry), math.sin(ry)
    x, z = x * cy + z * sy, -x * sy + z * cy
    cx, sx = math.cos(rx), math.sin(rx)
    y, z = y * cx - z * sx, y * sx + z * cx
    k = f / (f + z)
    return x * k, y * k, z


def solid_cube(c, x, y, size, rx, ry, col, a=255, round_=0.0):
    """Shaded 3D cube (painter's algorithm, lambert lighting)."""
    h = size / 2
    V = [(sx * h, sy * h, sz * h) for sx in (-1, 1) for sy in (-1, 1) for sz in (-1, 1)]
    F = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
    PV = [_proj(v, rx, ry) for v in V]
    L = (-0.4, -0.7, -0.6)
    faces = []
    for f in F:
        pts = [PV[i] for i in f]
        a0, a1, a2 = pts[0], pts[1], pts[2]
        nx = (a1[1] - a0[1]) * (a2[2] - a0[2]) - (a1[2] - a0[2]) * (a2[1] - a0[1])
        ny = (a1[2] - a0[2]) * (a2[0] - a0[0]) - (a1[0] - a0[0]) * (a2[2] - a0[2])
        nz = (a1[0] - a0[0]) * (a2[1] - a0[1]) - (a1[1] - a0[1]) * (a2[0] - a0[0])
        n = math.sqrt(nx * nx + ny * ny + nz * nz) or 1
        cz = sum(p[2] for p in pts) / 4
        if nz > 0:
            nx, ny, nz = -nx, -ny, -nz
        lam = max(0.0, (nx * L[0] + ny * L[1] + nz * L[2]) / n)
        faces.append((cz, pts, lam))
    for _, pts, lam in sorted(faces, key=lambda q: -q[0])[3:]:
        p = skia.Path(); p.addPoly([skia.Point(x + q[0], y + q[1]) for q in pts], True)
        cc = mix(mix(col, (0, 0, 0), 0.4), mix(col, (255, 255, 255), 0.25), lam)
        paint = P(cc, a)
        if round_:
            paint.setPathEffect(skia.CornerPathEffect.Make(size * round_))
        c.drawPath(p, paint)


@scene("things.cube_spin")
def cube_spin(ctx):
    """Hero object spinning on a lit pedestal (args.col, args.size)."""
    bg.studio(ctx, tuple(ctx.a("studio", (60, 40, 30))), accent=(255, 200, 120))
    c, T, u = ctx.c, ctx.T, ctx.u
    with ctx.layer(1.0):
        c.drawOval(skia.Rect(-330, 330, 330, 420), rad((0, 375), 330, [(255, 230, 190, 120), (255, 230, 190, 0)]))
        sz = ctx.a("size", 300)
        yy = -20 + 18 * math.sin(T * 1.6)
        shadow(c, 0, 380, 170 - 10 * math.sin(T * 1.6), 120)
        solid_cube(c, 0, yy, sz, 0.5 + 0.1 * math.sin(T * 0.7), T * 0.9, tuple(ctx.a("col", (120, 82, 55))), round_=0.08)
        ctx.anchor("obj", 0, yy - sz * 0.6)
        for k in range(6):
            an = T * 1.5 + k * 1.05
            r = 280 + 30 * math.sin(T * 2 + k)
            c.drawCircle(r * math.cos(an), yy + r * 0.5 * math.sin(an), 6, glow((255, 240, 200), 5, 200 * (0.5 + 0.5 * math.sin(T * 4 + k))))
