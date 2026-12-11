"""Small vector icons for timelines and infographics. icon(c, name, x, y, s, T, a)."""
import math

import skia

from .base import P, glow, lin, mix, rad, smooth_path


def _shark(c, s, T, a):
    from .sea import shark
    shark(c, 0, 0, s * 2.2, T, smile=False, a=a)


def _tree(c, s, T, a):
    c.drawRect(skia.Rect(-s * 0.1, -s * 0.1, s * 0.1, s * 0.9), P((110, 70, 40), a))
    for k, (dx, dy, r) in enumerate([(0, -0.55, 0.5), (-0.38, -0.2, 0.38), (0.38, -0.2, 0.38)]):
        c.drawCircle(dx * s + 4 * math.sin(T + k), dy * s, r * s, rad((dx * s - r * s * 0.3, dy * s - r * s * 0.4), r * s * 1.4, [(120, 210, 90, a), (40, 120, 50, a)]))


def _dino(c, s, T, a):
    col = (110, 170, 90)
    p = smooth_path([(-0.9 * s, 0.1 * s), (-0.3 * s, -0.25 * s), (0.2 * s, -0.3 * s), (0.45 * s, -0.75 * s), (0.75 * s, -0.8 * s),
                     (0.7 * s, -0.6 * s), (0.45 * s, -0.4 * s), (0.4 * s, 0.1 * s), (0.1 * s, 0.25 * s), (-0.5 * s, 0.25 * s)])
    c.drawPath(p, P(col, a))
    for lx in (-0.25, 0.2):
        c.drawRect(skia.Rect(lx * s, 0.1 * s, (lx + 0.15) * s, 0.8 * s), P(mix(col, (0, 0, 0), 0.2), a))
    c.drawCircle(0.62 * s, -0.7 * s, 0.05 * s, P((20, 20, 20), a))


def _flower(c, s, T, a):
    c.drawLine(0, 0, 0, s * 0.9, P((60, 140, 50), a, stroke=s * 0.08))
    for k in range(6):
        an = k * math.pi / 3 + T * 0.3
        c.drawCircle(math.cos(an) * s * 0.32, math.sin(an) * s * 0.32 - s * 0.1, s * 0.25, P((255, 120, 170), a))
    c.drawCircle(0, -s * 0.1, s * 0.2, P((255, 210, 60), a))


def _rings(c, s, T, a):
    c.save(); c.rotate(-18)
    c.drawArc(skia.Rect(-s, -s * 0.3, s, s * 0.3), 180, 180, False, P((230, 200, 150), a, stroke=s * 0.12))
    c.drawCircle(0, 0, s * 0.55, rad((-s * 0.2, -s * 0.2), s * 0.8, [(250, 220, 160, a), (190, 140, 80, a)]))
    c.drawArc(skia.Rect(-s, -s * 0.3, s, s * 0.3), 0, 180, False, P((230, 200, 150), a, stroke=s * 0.12))
    c.restore()


def _pyramid(c, s, T, a):
    p = skia.Path(); p.moveTo(-s, s * 0.6); p.lineTo(0, -s * 0.7); p.lineTo(s, s * 0.6); p.close()
    c.drawPath(p, P((225, 180, 110), a))
    q = skia.Path(); q.moveTo(0, -s * 0.7); q.lineTo(s, s * 0.6); q.lineTo(s * 0.25, s * 0.6); q.close()
    c.drawPath(q, P((170, 125, 70), a))


def _crown(c, s, T, a):
    """Egyptian queen: face profile with gold headdress."""
    c.drawCircle(0, 0, s * 0.55, P((200, 150, 110), a))
    c.drawPath(smooth_path([(-s * 0.6, -s * 0.2), (0, -s * 0.75), (s * 0.6, -s * 0.2), (s * 0.7, s * 0.7), (-s * 0.7, s * 0.7)]), P((25, 25, 40), a))
    c.drawCircle(0, s * 0.05, s * 0.45, P((205, 155, 115), a))
    c.drawRect(skia.Rect(-s * 0.55, -s * 0.5, s * 0.55, -s * 0.32), P((240, 190, 60), a))
    c.drawCircle(0, -s * 0.6, s * 0.12, glow((255, 220, 90), s * 0.05, a))
    for ex in (-0.18, 0.18):
        c.drawOval(skia.Rect((ex - 0.1) * s, -s * 0.05, (ex + 0.1) * s, s * 0.05), P((30, 30, 40), a))
        c.drawLine((ex + 0.1) * s, 0, (ex + 0.2) * s, -s * 0.03, P((30, 30, 40), a, stroke=s * 0.03))


def _rocket(c, s, T, a):
    """Lunar lander."""
    c.drawRect(skia.Rect(-s * 0.45, -s * 0.2, s * 0.45, s * 0.3), P((230, 190, 70), a))
    c.drawPath(smooth_path([(-s * 0.35, -s * 0.2), (-s * 0.25, -s * 0.65), (s * 0.25, -s * 0.65), (s * 0.35, -s * 0.2)]), P((210, 210, 220), a))
    for sx in (-1, 1):
        c.drawLine(sx * s * 0.4, s * 0.3, sx * s * 0.8, s * 0.8, P((180, 180, 190), a, stroke=s * 0.07))
    c.drawCircle(0, -s * 0.42, s * 0.1, P((40, 60, 90), a))


def _skull(c, s, T, a):
    c.drawCircle(0, -s * 0.1, s * 0.5, P((235, 230, 215), a))
    c.drawRect(skia.Rect(-s * 0.3, s * 0.2, s * 0.3, s * 0.55), P((235, 230, 215), a))
    for ex in (-0.2, 0.2):
        c.drawCircle(ex * s, -s * 0.08, s * 0.13, P((30, 30, 30), a))


def _star(c, s, T, a):
    c.drawCircle(0, 0, s * 0.9, glow((255, 220, 120), s * 0.4, a * 0.6))
    c.drawCircle(0, 0, s * 0.45, P((255, 245, 200), a))


def _you(c, s, T, a):
    c.drawCircle(0, -s * 0.45, s * 0.25, P((255, 255, 255), a))
    c.drawRoundRect(skia.Rect(-s * 0.3, -s * 0.15, s * 0.3, s * 0.7), s * 0.2, s * 0.2, P((255, 255, 255), a))


def _college(c, s, T, a):
    c.drawRect(skia.Rect(-s * 0.8, -s * 0.3, s * 0.8, s * 0.6), P((225, 200, 150), a))
    c.drawRect(skia.Rect(-s * 0.2, -s * 0.8, s * 0.2, s * 0.6), P((235, 210, 160), a))
    for sx in (-0.8, 0.8):
        sp = skia.Path(); sp.moveTo((sx - 0.15) * s, -s * 0.3); sp.lineTo(sx * s, -s * 0.8); sp.lineTo((sx + 0.15) * s, -s * 0.3); sp.close()
        c.drawPath(sp, P((150, 130, 100), a))
    sp = skia.Path(); sp.moveTo(-s * 0.25, -s * 0.8); sp.lineTo(0, -s * 1.15); sp.lineTo(s * 0.25, -s * 0.8); sp.close()
    c.drawPath(sp, P((150, 130, 100), a))
    for k in (-0.55, 0.55):
        c.drawRect(skia.Rect((k - 0.08) * s, -s * 0.1, (k + 0.08) * s, s * 0.25), P((70, 80, 110), a))


ICONS = {"college": _college, "shark": _shark, "tree": _tree, "dino": _dino, "flower": _flower, "rings": _rings, "pyramid": _pyramid,
         "cleopatra": _crown, "lander": _rocket, "skull": _skull, "star": _star, "you": _you}


def icon(c, name, x, y, s, T=0.0, a=255):
    c.save(); c.translate(x, y)
    ICONS[name](c, s, T, a)
    c.restore()
