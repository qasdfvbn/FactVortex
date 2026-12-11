"""Microscopic / molecular scenes.

* blood_compare: human blood (hemoglobin, iron, red) vs octopus blood (hemocyanin, copper,
  blue when oxygenated, nearly colourless without oxygen).
* hemocyanin: macro->micro: hemolymph stream, a hemocyanin particle (molluscan hemocyanin is
  a large cylindrical multi-subunit protein), then its active site: two copper ions bind one
  O2 molecule between them, and the complex turns blue. Stylised, labelled as a diagram.
"""
import math
import random

import skia

from .core import clamp, ease_out, font, glow_paint, mix, rgba, smooth

OXY = (40, 130, 255)
CLEAR = (215, 215, 228)
RED = (200, 20, 35)
CU = (196, 120, 60)
O = (235, 60, 60)


class Micro:
    def __init__(self, W, H, seed=3):
        self.W, self.H = W, H
        rnd = random.Random(seed)
        self.parts = [(rnd.uniform(0, W), rnd.uniform(0, H), rnd.uniform(0.3, 1.4), rnd.uniform(0, 6.3))
                      for _ in range(70)]
        self.f = font("Anton-Regular.ttf", 46)
        self.fs = font("Montserrat.ttf", 32)

    def _plasma(self, c, t, col=(10, 25, 70)):
        W, H = self.W, self.H
        c.drawRect(skia.Rect(0, 0, W, H), skia.Paint(Shader=skia.GradientShader.MakeRadial(
            (W / 2, H * 0.42), H * 0.75, [rgba(*mix(col, (60, 90, 160), 0.5)), rgba(*col), rgba(2, 4, 14)], [0, 0.5, 1])))
        for x, y, z, ph in self.parts:  # drifting particles in the fluid, depth-blurred
            xx = (x + t * 40 * z) % (W + 100) - 50
            yy = y + 12 * math.sin(t + ph)
            if z > 1.1:
                c.drawCircle(xx, yy, 14 * z, glow_paint(rgba(120, 170, 255, 40), 10))
            else:
                c.drawCircle(xx, yy, 3 + 4 * z, skia.Paint(AntiAlias=True, Color=rgba(150, 190, 255, int(60 + 80 * z))))

    def blood_compare(self, c, t, dur):
        W, H = self.W, self.H
        self._plasma(c, t, (14, 16, 40))
        u = t / max(0.1, dur)
        for k, (col, title, sub, sub2) in enumerate((
                (RED, "HUMAN", "Hemoglobin", "iron (Fe)"),
                (OXY, "OCTOPUS", "Hemocyanin", "copper (Cu)"))):
            appear = ease_out((t - k * 0.45) / 0.6)
            if appear <= 0:
                continue
            cx = W * (0.3 if k == 0 else 0.7)
            cy = H * 0.40 + 30 * (1 - appear)
            r = 150 * (0.6 + 0.4 * appear)
            # a droplet shape
            p = skia.Path()
            p.moveTo(cx, cy - r * 1.45)
            p.cubicTo(cx + r * 0.25, cy - r * 0.9, cx + r, cy - r * 0.2, cx + r, cy + r * 0.25)
            p.cubicTo(cx + r, cy + r * 0.85, cx + r * 0.55, cy + r * 1.1, cx, cy + r * 1.1)
            p.cubicTo(cx - r * 0.55, cy + r * 1.1, cx - r, cy + r * 0.85, cx - r, cy + r * 0.25)
            p.cubicTo(cx - r, cy - r * 0.2, cx - r * 0.25, cy - r * 0.9, cx, cy - r * 1.45)
            a = int(255 * appear)
            c.drawPath(p, glow_paint(rgba(*col, int(120 * appear)), 30))
            c.drawPath(p, skia.Paint(AntiAlias=True, Shader=skia.GradientShader.MakeRadial(
                (cx - r * 0.35, cy - r * 0.2), r * 1.4,
                [rgba(*mix(col, (255, 255, 255), 0.55), a), rgba(*col, a), rgba(*mix(col, (0, 0, 0), 0.5), a)], [0, 0.45, 1])))
            c.drawCircle(cx - r * 0.38, cy - r * 0.1, r * 0.16, skia.Paint(AntiAlias=True, Color=rgba(255, 255, 255, int(150 * appear))))
            for txt, fnt, yy, cl in ((title, self.f, cy + r * 1.55, (255, 255, 255)),
                                     (sub, self.fs, cy + r * 1.55 + 50, (200, 220, 255)),
                                     (sub2, self.fs, cy + r * 1.55 + 92, (255, 212, 0))):
                w = fnt.measureText(txt)
                c.drawString(txt, cx - w / 2, yy, fnt, skia.Paint(AntiAlias=True, Color=rgba(*cl, a)))
        # the octopus side gets the highlight once both are shown
        if u > 0.55:
            a = smooth((u - 0.55) / 0.2)
            cx, cy = W * 0.7, H * 0.40
            c.drawCircle(cx, cy + 10, 250, skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style,
                                                      StrokeWidth=5, Color=rgba(255, 212, 0, int(230 * a))))

    def hemocyanin(self, c, t, dur):
        """0-35%: zoom into a hemocyanin particle; 35-100%: Cu2-O2 binding turns it blue."""
        W, H = self.W, self.H
        u = t / max(0.1, dur)
        bind = smooth((u - 0.45) / 0.3)
        col_now = mix(CLEAR, OXY, bind)
        self._plasma(c, t, mix((18, 18, 30), (8, 22, 70), bind))
        z = 1 + 2.2 * smooth(u / 0.4)
        cx, cy = W / 2, H * 0.42
        c.save()
        c.translate(cx, cy)
        c.scale(z, z)
        # cylindrical decamer seen end-on: ring of 10 subunits around a hollow core
        rot = t * 6
        for i in range(10):
            a = math.radians(i * 36 + rot)
            x, y = math.cos(a) * 120, math.sin(a) * 120 * 0.92
            sub = skia.GradientShader.MakeRadial((x - 18, y - 18), 70,
                                                 [rgba(*mix(col_now, (255, 255, 255), 0.5)), rgba(*col_now),
                                                  rgba(*mix(col_now, (0, 0, 20), 0.6))], [0, 0.5, 1])
            c.drawCircle(x, y, 52, skia.Paint(AntiAlias=True, Shader=sub))
        c.drawCircle(0, 0, 60, skia.Paint(AntiAlias=True, Color=rgba(4, 8, 24, 210)))
        c.restore()
        # active site inset (appears as we zoom in)
        ins = smooth((u - 0.32) / 0.15)
        if ins > 0:
            ax, ay = W / 2, H * 0.40
            R = 230 * ins
            c.drawCircle(ax, ay, R + 6, glow_paint(rgba(*col_now, int(140 * ins)), 24))
            c.drawCircle(ax, ay, R, skia.Paint(AntiAlias=True, Color=rgba(6, 10, 30, int(235 * ins))))
            c.drawCircle(ax, ay, R, skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=4,
                                               Color=rgba(255, 255, 255, int(200 * ins))))
            c.save(); c.clipPath(skia.Path().addCircle(ax, ay, R), doAntiAlias=True)
            # protein backbone hints (histidines holding each copper)
            hp = skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=6,
                            Color=rgba(120, 140, 200, int(160 * ins)), StrokeCap=skia.Paint.kRound_Cap)
            for side in (-1, 1):
                for k in range(3):
                    a = math.radians(90 * side + (k - 1) * 40 + 180 * (side < 0))
                    c.drawLine(ax + side * 70, ay, ax + side * 70 + math.cos(a) * 110, ay + math.sin(a) * 110, hp)
            # O2 arrives and settles between the two coppers
            arrive = smooth((u - 0.42) / 0.28)
            ox, oy = ax + (1 - arrive) * 260, ay - (1 - arrive) * 200
            for side in (-1, 1):
                c.drawCircle(ax + side * 70, ay, 38 * ins, glow_paint(rgba(*CU, int(120 * ins)), 12))
                c.drawCircle(ax + side * 70, ay, 34 * ins, skia.Paint(AntiAlias=True, Shader=skia.GradientShader.MakeRadial(
                    (ax + side * 70 - 10, ay - 10), 40, [rgba(250, 200, 150), rgba(*CU), rgba(90, 50, 20)], [0, 0.5, 1])))
            for d in (-1, 1):
                c.drawCircle(ox + d * 22, oy, 24 * ins, skia.Paint(AntiAlias=True, Shader=skia.GradientShader.MakeRadial(
                    (ox + d * 22 - 7, oy - 7), 30, [rgba(255, 190, 190), rgba(*O), rgba(110, 10, 10)], [0, 0.5, 1])))
            if bind > 0.05:
                bp = skia.Paint(AntiAlias=True, StrokeWidth=5, Color=rgba(140, 200, 255, int(255 * bind)))
                for side in (-1, 1):
                    c.drawLine(ax + side * 70 - side * 30, ay, ox + side * 6, oy, bp)
                c.drawCircle(ax, ay, 170, glow_paint(rgba(*OXY, int(90 * bind)), 40))
            c.restore()
            a = int(255 * ins)
            for txt, x, y in (("Cu", ax - 70, ay + 80), ("Cu", ax + 70, ay + 80), ("O₂", ox, oy - 40)):
                w = self.f.measureText(txt)
                c.drawString(txt, x - w / 2, y, self.f, skia.Paint(AntiAlias=True, Color=rgba(255, 255, 255, a)))
            title = "HEMOCYANIN + O₂  →  BLUE"
            w = self.f.measureText(title)
            c.drawString(title, W / 2 - w / 2, ay - R - 40, self.f, skia.Paint(AntiAlias=True, Color=rgba(255, 212, 0, a)))
