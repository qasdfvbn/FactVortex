"""Shared drawing helpers for kit scenes: context, paints, shading, eyes, particles."""
import math
import random

import numpy as np
import skia

from ..core import clamp, ease_out, font, glow_paint, mix, rgba, smooth, smoother  # noqa: F401

W0, H0 = 1080, 1920
LANDSCAPE_ZOOM = 1.25  # 16:9 documentaries: scene units visible ~ x ±1365, y ±770
LANDSCAPE_DY = 50      # ...centred 50 units low, so scene text near the bottom stays in frame


class Ctx:
    """What a scene receives. tl: local time, d: shot length, u: tl/d (0..1), T: film time."""

    def __init__(self, c, tl, d, T, args, seed, cam, W=W0, H=H0):
        self.c, self.tl, self.d, self.T = c, tl, d, T
        self.u = clamp(tl / max(d, 1e-3), 0, 1.2)
        self.args, self.seed, self.cam = args, seed, cam
        self.W, self.H = W, H
        self.anchors = {}

    def a(self, key, default=None):
        return self.args.get(key, default)

    def layer(self, parallax=1.0):
        return _Layer(self, parallax)

    def anchor(self, name, x, y):
        m = self.c.getTotalMatrix()
        self.anchors[name] = tuple(m.mapXY(x, y))

    def rng(self, k=0):
        return random.Random(self.seed * 1000 + k)


class _Layer:
    def __init__(self, ctx, parallax):
        self.ctx, self.p = ctx, parallax

    def __enter__(self):
        c = self.ctx.c
        c.save()
        cx, cy, z, roll = self.ctx.cam
        c.translate(self.ctx.W / 2, self.ctx.H / 2)
        k = self.ctx.W / W0 if self.ctx.H > self.ctx.W else self.ctx.H / H0 * LANDSCAPE_ZOOM
        zz = k * (1 + (z - 1) * self.p)
        c.scale(zz, zz)
        if roll:
            c.rotate(roll * self.p)
        c.translate(-cx * self.p, -cy * self.p - (LANDSCAPE_DY if self.ctx.W > self.ctx.H else 0))
        return c

    def __exit__(self, *a):
        self.ctx.c.restore()


# ------------------------------------------------------------------ paints ---
def P(color, a=255, aa=True, stroke=0, cap=None):
    p = skia.Paint(AntiAlias=aa, Color=rgba(*color[:3], int(clamp(a / 255) * 255)))
    if stroke:
        p.setStyle(skia.Paint.kStroke_Style)
        p.setStrokeWidth(stroke)
        p.setStrokeCap(cap or skia.Paint.kRound_Cap)
        p.setStrokeJoin(skia.Paint.kRound_Join)
    return p


def lin(p0, p1, colors, pos=None, a=255):
    sh = skia.GradientShader.MakeLinear([p0, p1], [rgba(*c[:3], c[3] if len(c) > 3 else a) for c in colors], pos)
    return skia.Paint(AntiAlias=True, Shader=sh)


def rad(center, r, colors, pos=None, a=255):
    sh = skia.GradientShader.MakeRadial(center, max(1e-3, r), [rgba(*c[:3], c[3] if len(c) > 3 else a) for c in colors], pos)
    return skia.Paint(AntiAlias=True, Shader=sh)


def glow(color, sigma, a=255):
    return glow_paint(rgba(*color[:3], int(a)), sigma)


def blurred(paint, sigma):
    paint.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, sigma))
    return paint


def fill_bg(c, top, bottom, mid=None):
    """Full-frame vertical gradient in screen space (call before any layer)."""
    m = c.getTotalMatrix()
    c.save()
    c.resetMatrix()
    cols = [top, mid, bottom] if mid else [top, bottom]
    c.drawPaint(lin((0, 0), (0, 1920 * m.getScaleY() if m.getScaleY() else 1920), cols))
    c.restore()


def path_poly(pts, close=True):
    p = skia.Path()
    p.moveTo(float(pts[0][0]), float(pts[0][1]))
    for q in pts[1:]:
        p.lineTo(float(q[0]), float(q[1]))
    if close:
        p.close()
    return p


def smooth_path(pts, close=True):
    """Catmull-Rom through points -> cubic path."""
    n = len(pts)
    p = skia.Path()
    p.moveTo(float(pts[0][0]), float(pts[0][1]))
    rng = range(n if close else n - 1)
    for i in rng:
        p0 = pts[(i - 1) % n] if close or i > 0 else pts[i]
        p1, p2 = pts[i], pts[(i + 1) % n]
        p3 = pts[(i + 2) % n] if close or i + 2 < n else pts[(i + 1) % n]
        c1 = (p1[0] + (p2[0] - p0[0]) / 6, p1[1] + (p2[1] - p0[1]) / 6)
        c2 = (p2[0] - (p3[0] - p1[0]) / 6, p2[1] - (p3[1] - p1[1]) / 6)
        p.cubicTo(float(c1[0]), float(c1[1]), float(c2[0]), float(c2[1]), float(p2[0]), float(p2[1]))
    if close:
        p.close()
    return p


def blob(cx, cy, rx, ry, wob=0.0, t=0.0, n=24, seed=0, rot=0.0):
    pts = []
    for i in range(n):
        a = 2 * math.pi * i / n
        r = 1 + wob * (math.sin(3 * a + t * 1.3 + seed) * 0.6 + math.sin(5 * a - t * 0.9 + seed * 2) * 0.4)
        x, y = math.cos(a) * rx * r, math.sin(a) * ry * r
        cr, sr = math.cos(rot), math.sin(rot)
        pts.append((cx + x * cr - y * sr, cy + x * sr + y * cr))
    return smooth_path(pts)


def shaded_ellipse(c, cx, cy, rx, ry, col, light=(-0.4, -0.6), a=255, rim=None):
    """Ellipse with soft key light, core shadow and optional rim light (a lit 3D look)."""
    r = skia.Rect(cx - rx, cy - ry, cx + rx, cy + ry)
    hi = mix(col, (255, 255, 255), 0.35)
    lo = mix(col, (0, 0, 0), 0.45)
    c.drawOval(r, rad((cx + light[0] * rx * 0.6, cy + light[1] * ry * 0.6), max(rx, ry) * 1.5,
                      [(*hi, a), (*col, a), (*lo, a)], [0, 0.45, 1]))
    if rim:
        p = P(rim, a * 0.8, stroke=max(2, rx * 0.04))
        p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, max(1, rx * 0.02)))
        c.save()
        c.clipRect(skia.Rect(cx, cy - ry * 1.2, cx + rx * 1.2, cy + ry * 1.2))
        c.drawOval(skia.Rect(cx - rx * 0.98, cy - ry * 0.98, cx + rx * 0.98, cy + ry * 0.98), p)
        c.restore()


def shadow(c, cx, cy, rx, a=90):
    p = P((0, 0, 0), a)
    p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, rx * 0.25))
    c.drawOval(skia.Rect(cx - rx, cy - rx * 0.18, cx + rx, cy + rx * 0.18), p)


def blink(T, seed=0, period=3.7):
    ph = (T + seed * 1.37) % period
    return 1 - clamp(1 - abs(ph - 0.1) / 0.1) if ph < 0.2 else 1.0


def eye(c, x, y, r, T, gaze=(0.2, 0.1), seed=0, iris=(60, 40, 20), lid=None, a=255):
    """Big cartoon eye: white, iris, pupil, two speculars, blinking lid."""
    open_ = blink(T, seed)
    c.save()
    c.translate(x, y)
    c.scale(1, max(0.08, open_))
    c.drawCircle(0, 0, r, P((250, 250, 250), a))
    gx, gy = gaze[0] * r * 0.35, gaze[1] * r * 0.35
    c.drawCircle(gx, gy, r * 0.62, rad((gx - r * 0.2, gy - r * 0.2), r * 0.8, [(*mix(iris, (255, 255, 255), 0.3), a), (*iris, a)]))
    c.drawCircle(gx, gy, r * 0.36, P((10, 10, 14), a))
    c.drawCircle(gx - r * 0.2, gy - r * 0.25, r * 0.16, P((255, 255, 255), a))
    c.drawCircle(gx + r * 0.18, gy + r * 0.15, r * 0.07, P((255, 255, 255), a * 0.8))
    c.restore()
    if lid is not None:
        c.drawArc(skia.Rect(x - r * 1.05, y - r * 1.05, x + r * 1.05, y + r * 1.05), 200, 140, False,
                  P(lid, a, stroke=r * 0.18))


def text(c, s, x, y, size=60, color=(255, 255, 255), a=255, name="Anton-Regular.ttf", center=True, glow_col=None):
    f = font(name, size)
    w = f.measureText(s)
    xx = x - w / 2 if center else x
    if glow_col:
        c.drawString(s, xx, y, f, glow(glow_col, size * 0.15, a * 0.8))
    c.drawString(s, xx, y, f, P(color, a))
    return w


class Dust:
    """Floating motes / bokeh, parallax-layered. kind: dust, bokeh, snow, stars, embers."""

    def __init__(self, n=60, seed=0, area=(1400, 2300), kind="dust", color=(255, 255, 255)):
        r = random.Random(seed)
        self.p = [(r.uniform(-0.5, 0.5) * area[0], r.uniform(-0.5, 0.5) * area[1], r.uniform(0.3, 1.0),
                   r.uniform(0, 6.28)) for _ in range(n)]
        self.area, self.kind, self.color = area, kind, color

    def draw(self, c, T, a=1.0, drift=(8, -14)):
        Wa, Ha = self.area
        for x0, y0, z, ph in self.p:
            x = (x0 + drift[0] * T * z + 20 * math.sin(T * 0.4 + ph)) % Wa - Wa / 2
            y = (y0 + drift[1] * T * z) % Ha - Ha / 2
            if self.kind == "bokeh":
                rr = 18 + 40 * z
                c.drawCircle(x, y, rr, glow(self.color, rr * 0.5, 40 * a * z))
            elif self.kind == "stars":
                tw = 0.6 + 0.4 * math.sin(T * 2.5 + ph * 7)
                c.drawCircle(x, y, 1.2 + 2.2 * z, P(self.color, 255 * a * tw * z))
            elif self.kind == "embers":
                c.drawCircle(x, y, 2 + 3 * z, glow(self.color, 4, 200 * a * z))
            else:
                c.drawCircle(x, y, 1.5 + 2.5 * z, P(self.color, 110 * a * z))


def wave_pts(x0, x1, y, amp, k, T, speed=1.0, n=40):
    return [(x0 + (x1 - x0) * i / (n - 1), y + amp * math.sin(k * i / (n - 1) * 6.28 + T * speed)) for i in range(n)]


def arr(*a):
    return np.array(a, dtype=float)
