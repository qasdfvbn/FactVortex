"""More rigged animals for the ocean scenes.

* FishSchool  - boids-style school; each fish has a swimming body wave (tail beat),
                optional photophores (lanternfish) and counterillumination belly lights
* Jellyfish   - bell contraction cycle (power stroke / recovery) + verlet-rope tentacles and
                oral arms with drag, so they trail and respond to the water; bioluminescence
* Anglerfish  - female deep-sea anglerfish: big jaw opening, needle teeth, esca (lure) with
                glowing symbiotic bacteria on an illicium that sways (FK), small fins
"""
import math
import random

import numpy as np
import skia

from .core import glow_paint, mix, rgba, smooth
from .rig import Rope, outline


def _poly(pts):
    p = skia.Path()
    p.moveTo(float(pts[0][0]), float(pts[0][1]))
    for q in pts[1:]:
        p.lineTo(float(q[0]), float(q[1]))
    p.close()
    return p


def fish_body(length, t, phase, beat=7.0, amp=0.12):
    """Centreline of a swimming fish (head at x=0, tail at -length) with a travelling wave."""
    s = np.linspace(0, 1, 16)
    x = -s * length
    y = amp * length * (s ** 2) * np.sin(beat * t - 5 * s + phase)
    pts = np.stack([x, y], 1)
    w = length * (0.28 * np.sin(np.pi * np.clip(s * 1.15, 0, 1)) ** 0.8 + 0.02)
    return pts, w


class FishSchool:
    def __init__(self, n=40, seed=2, center=(0, 0), spread=(900, 300), length=46,
                 color=(170, 200, 220), photophores=False, counter=False):
        rnd = random.Random(seed)
        self.f = [(rnd.uniform(-1, 1) * spread[0], rnd.gauss(0, spread[1] / 2), rnd.uniform(0.75, 1.25),
                   rnd.uniform(0, 6.3)) for _ in range(n)]
        self.center, self.length, self.color = center, length, color
        self.photo, self.counter = photophores, counter

    def draw(self, c, t, speed=140, direction=1, alpha=1.0, glow=0.0):
        cx, cy = self.center
        for x0, y0, z, ph in self.f:
            L = self.length * z
            x = cx + ((x0 + direction * speed * t * z) % 2400) - 1200
            y = cy + y0 + 30 * math.sin(t * 0.6 + ph) + 12 * math.sin(t * 1.7 + x0)
            pts, w = fish_body(L, t, ph)
            if direction < 0:
                pts = pts * np.array([-1, 1])
            pts = pts + np.array([x, y])
            poly = outline(pts, w)[0]
            col = mix(self.color, (20, 30, 50), 1 - min(1, z))
            body = skia.Paint(AntiAlias=True, Shader=skia.GradientShader.MakeLinear(
                [(x, y - L * 0.2), (x, y + L * 0.2)],
                [rgba(*mix(col, (255, 255, 255), 0.3), int(255 * alpha)), rgba(*mix(col, (0, 0, 0), 0.4), int(255 * alpha))]))
            c.drawPath(_poly(poly), body)
            tail = pts[-1]
            tp = skia.Path()
            tp.moveTo(float(pts[-3][0]), float(pts[-3][1]))
            tp.lineTo(float(tail[0] - direction * L * 0.22), float(tail[1] - L * 0.18))
            tp.lineTo(float(tail[0] - direction * L * 0.22), float(tail[1] + L * 0.18))
            tp.close()
            c.drawPath(tp, skia.Paint(AntiAlias=True, Color=rgba(*col, int(220 * alpha))))
            c.drawCircle(float(pts[1][0]), float(pts[1][1] - L * 0.04), L * 0.055,
                         skia.Paint(AntiAlias=True, Color=rgba(10, 10, 15, int(255 * alpha))))
            if self.photo or self.counter:
                for k in range(3, 12, 2):
                    q = pts[k]
                    gl = (0.5 + 0.5 * math.sin(t * 3 + ph + k)) if self.photo else 1.0
                    c.drawCircle(float(q[0]), float(q[1] + w[k] * 0.4), 2.6 * z,
                                 glow_paint(rgba(120, 200, 255, int((120 + 135 * gl) * max(glow, 0.4))), 3))


class Jellyfish:
    def __init__(self, pos=(0, 0), size=120, n_tent=10, seed=1, color=(170, 140, 255)):
        self.pos = np.array(pos, float)
        self.size, self.color = size, color
        rnd = random.Random(seed)
        self.ropes = []
        for i in range(n_tent):
            u = i / (n_tent - 1) - 0.5
            anchor = self.pos + (u * size * 1.6, size * 0.2)
            self.ropes.append((u, Rope(anchor, 18, size * rnd.uniform(2.2, 3.4))))
        self.oral = [(u, Rope(self.pos + (u * size * 0.4, size * 0.2), 10, size * 1.6)) for u in (-0.6, 0.0, 0.6)]
        self.t_last = None
        self.vel = np.zeros(2)

    def place(self, pos):
        """Move the animal; teleports (scene changes) re-hang the tentacles straight down."""
        pos = np.array(pos, float)
        if np.linalg.norm(pos - self.pos) > self.size * 0.8 or self.t_last is None:
            self.pos = pos
            for group, w in ((self.ropes, 1.6), (self.oral, 0.4)):
                for k, (u, r) in enumerate(group):
                    a = self.pos + (u * self.size * w, self.size * 0.2)
                    for i in range(len(r.p)):
                        r.p[i] = a + (0, r.seg * i)
                    r.prev = r.p.copy()
            self.vel[:] = 0
        else:
            self.pos = self.pos * 0.9 + pos * 0.1  # gentle steering; swimming adds its own motion

    def step(self, t, current=(15, 0)):
        dt = 1 / 30 if self.t_last is None else max(1e-3, min(0.1, t - self.t_last))
        self.t_last = t
        ph = (t * 0.55) % 1.0  # one swim cycle ~1.8 s
        contract = smooth(ph / 0.3) if ph < 0.3 else 1 - smooth((ph - 0.3) / 0.7)
        thrust = 90 * (contract if ph < 0.3 else 0)
        self.vel = self.vel * 0.96 + np.array([0, -thrust]) * dt + np.array([0, 9]) * dt
        self.pos = self.pos + self.vel * dt * 6 + np.array(current) * dt * 0.2
        self.contract = contract
        rim = self.size * (1 - 0.28 * contract)
        for u, r in self.ropes:
            r.step(self.pos + (u * rim * 1.6, self.size * 0.15), dt, gravity=(0, 40),
                   current=np.array(current) * 3, drag=0.08)
        for u, r in self.oral:
            r.step(self.pos + (u * rim * 0.4, self.size * 0.2), dt, gravity=(0, 30), current=np.array(current) * 2, drag=0.1)

    def draw(self, c, t, alpha=1.0, glow=0.5, nerve=0.0):
        x, y = self.pos
        S = self.size
        ct = getattr(self, "contract", 0.0)
        rx, ry = S * (1 - 0.28 * ct), S * (0.75 + 0.25 * ct)
        col = self.color
        for u, r in self.ropes:
            p = skia.Path(); p.moveTo(*map(float, r.p[0]))
            for q in r.p[1:]:
                p.lineTo(float(q[0]), float(q[1]))
            c.drawPath(p, skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=2.2,
                                     Color=rgba(*mix(col, (255, 255, 255), 0.4), int(170 * alpha))))
        for u, r in self.oral:
            poly = outline(r.p, np.linspace(S * 0.16, 3, len(r.p)))[0]
            c.drawPath(_poly(poly), skia.Paint(AntiAlias=True, Color=rgba(*col, int(120 * alpha))))
        bell = skia.Path()
        bell.moveTo(x - rx, y + S * 0.2)
        bell.cubicTo(x - rx, y - ry * 1.1, x + rx, y - ry * 1.1, x + rx, y + S * 0.2)
        bell.cubicTo(x + rx * 0.6, y + S * 0.05, x - rx * 0.6, y + S * 0.05, x - rx, y + S * 0.2)
        bell.close()
        c.drawPath(bell, glow_paint(rgba(*col, int(90 * glow * alpha)), S * 0.25))
        c.drawPath(bell, skia.Paint(AntiAlias=True, Shader=skia.GradientShader.MakeRadial(
            (x, y - ry * 0.5), rx * 1.3, [rgba(255, 255, 255, int(140 * alpha)), rgba(*col, int(110 * alpha)),
                                           rgba(*col, int(40 * alpha))], [0, 0.5, 1])))
        c.drawPath(bell, skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=2.5,
                                    Color=rgba(255, 255, 255, int(150 * alpha))))
        # gonads / radial canals visible through the transparent bell
        for k in range(4):
            a = math.radians(-150 + k * 40)
            c.drawLine(x, y - ry * 0.25, x + math.cos(a) * rx * 0.8, y - ry * 0.25 + math.sin(a) * ry * 0.6,
                       skia.Paint(AntiAlias=True, StrokeWidth=2, Color=rgba(255, 255, 255, int(70 * alpha))))
        if nerve > 0.01:  # nerve net (no central brain) with a ring nerve at the bell margin
            rnd = random.Random(5)
            np_ = skia.Paint(AntiAlias=True, StrokeWidth=1.6, Color=rgba(255, 230, 120, int(200 * nerve)))
            pts = [(x + rnd.uniform(-0.85, 0.85) * rx, y + S * 0.15 - rnd.uniform(0, 1) * ry * 0.95) for _ in range(28)]
            for i, a in enumerate(pts):
                for b in pts[i + 1:i + 4]:
                    c.drawLine(a[0], a[1], b[0], b[1], np_)
            ring = skia.Path(); ring.addOval(skia.Rect(x - rx, y + S * 0.12, x + rx, y + S * 0.28))
            c.drawPath(ring, glow_paint(rgba(255, 230, 120, int(220 * nerve)), 4, skia.Paint.kStroke_Style, 4))
            for i in range(3):
                u = (t * 0.8 + i / 3) % 1
                a = pts[int(u * len(pts)) % len(pts)]
                c.drawCircle(a[0], a[1], 7, glow_paint(rgba(255, 255, 220, int(255 * nerve)), 5))


class Anglerfish:
    def __init__(self, pos=(0, 0), size=220):
        self.pos, self.size = np.array(pos, float), size

    def draw(self, c, t, alpha=1.0, lure=1.0, mouth=0.0, reveal=1.0):
        x, y = self.pos
        S = self.size
        a = int(255 * alpha * reveal)
        jaw = 0.15 + 0.5 * mouth
        # body: dark, rounded, with fins
        body = skia.Path()
        body.moveTo(x + S * 0.55, y - S * 0.1)
        body.cubicTo(x + S * 0.4, y - S * 0.65, x - S * 0.6, y - S * 0.6, x - S * 0.85, y - S * 0.05)
        body.lineTo(x - S * 1.25, y - S * 0.35 + 0.06 * S * math.sin(t * 4))
        body.lineTo(x - S * 1.2, y + S * 0.3 + 0.06 * S * math.sin(t * 4))
        body.lineTo(x - S * 0.85, y + S * 0.08)
        body.cubicTo(x - S * 0.6, y + S * 0.6, x + S * 0.3, y + S * 0.65, x + S * 0.55, y + S * 0.2 + jaw * S * 0.4)
        body.close()
        c.drawPath(body, skia.Paint(AntiAlias=True, Shader=skia.GradientShader.MakeRadial(
            (x, y - S * 0.2), S * 1.2, [rgba(70, 60, 70, a), rgba(30, 24, 32, a), rgba(8, 6, 10, a)], [0, 0.6, 1])))
        # mouth + needle teeth
        mp = skia.Path()
        mp.moveTo(x + S * 0.58, y - S * 0.08)
        mp.lineTo(x + S * 0.12, y + S * 0.08)
        mp.lineTo(x + S * 0.58, y + S * 0.18 + jaw * S * 0.4)
        mp.close()
        c.drawPath(mp, skia.Paint(AntiAlias=True, Color=rgba(5, 2, 6, a)))
        tp = skia.Paint(AntiAlias=True, Color=rgba(230, 230, 220, a))
        for k in range(6):
            u = k / 5
            bx = x + S * (0.56 - 0.38 * u)
            for top in (True, False):
                by = (y - S * 0.08 + (S * 0.16) * u) if top else (y + S * 0.18 + jaw * S * 0.4 - (S * 0.1 + jaw * S * 0.4) * u)
                d = 1 if top else -1
                th = skia.Path(); th.moveTo(bx - 4, by); th.lineTo(bx + 4, by); th.lineTo(bx + 1, by + d * S * 0.09); th.close()
                c.drawPath(th, tp)
        # eye (small)
        c.drawCircle(x + S * 0.25, y - S * 0.25, S * 0.045, skia.Paint(AntiAlias=True, Color=rgba(180, 200, 210, a)))
        # illicium: FK chain swaying, lure at its tip
        base = np.array([x + S * 0.2, y - S * 0.52])
        ang = -math.pi / 2 + 0.6
        pts = [base]
        for j in range(10):
            ang += 0.09 + 0.05 * math.sin(t * 1.4 - j * 0.4)
            pts.append(pts[-1] + np.array([math.cos(ang), math.sin(ang)]) * S * 0.07)
        p = skia.Path(); p.moveTo(*map(float, pts[0]))
        for q in pts[1:]:
            p.lineTo(float(q[0]), float(q[1]))
        c.drawPath(p, skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=3, Color=rgba(60, 50, 60, a)))
        lx, ly = pts[-1]
        pulse = 0.75 + 0.25 * math.sin(t * 2.3)
        c.drawCircle(float(lx), float(ly), S * 0.5 * lure, glow_paint(rgba(120, 220, 255, int(60 * lure * pulse * alpha)), S * 0.25))
        c.drawCircle(float(lx), float(ly), S * 0.12, glow_paint(rgba(160, 240, 255, int(200 * lure * pulse * alpha)), S * 0.06))
        c.drawCircle(float(lx), float(ly), S * 0.05, skia.Paint(AntiAlias=True, Color=rgba(235, 255, 255, int(255 * lure * alpha))))
        self.lure = (float(lx), float(ly))
