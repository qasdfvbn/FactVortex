"""Skia helpers, easing curves, keyframes and the virtual camera."""
import math

import numpy as np
import skia

from pathlib import Path

FONTS = Path(__file__).resolve().parent.parent / "assets" / "fonts"


def rgba(r, g, b, a=255):
    return skia.Color(int(r), int(g), int(b), int(max(0, min(255, a))))


def mix(c1, c2, u):
    return tuple(a + (b - a) * u for a, b in zip(c1, c2))


def clamp(x, a=0.0, b=1.0):
    return a if x < a else b if x > b else x


# ---------------------------------------------------------------- easing ---
def smooth(u):
    u = clamp(u)
    return u * u * (3 - 2 * u)


def smoother(u):
    u = clamp(u)
    return u * u * u * (u * (u * 6 - 15) + 10)


def ease_out(u, p=3):
    return 1 - (1 - clamp(u)) ** p


def ease_in(u, p=3):
    return clamp(u) ** p


def window(t, a, b, fade=0.4):
    """0 before a, ramps to 1 over `fade`, back to 0 at b."""
    return smooth((t - a) / fade) * smooth((b - t) / fade)


def heartbeat(phase):
    """Cardiac contraction curve for phase in [0,1): fast systole, slow relaxation."""
    p = phase % 1.0
    if p < 0.12:
        return math.sin(p / 0.12 * math.pi / 2)
    if p < 0.45:
        return math.cos((p - 0.12) / 0.33 * math.pi / 2) ** 2
    return 0.0


class Track:
    """Keyframed value with smooth (smootherstep) interpolation between keys."""

    def __init__(self, keys):
        self.keys = sorted(keys, key=lambda k: k[0])

    def __call__(self, t):
        ks = self.keys
        if t <= ks[0][0]:
            return ks[0][1]
        for (t0, v0), (t1, v1) in zip(ks, ks[1:]):
            if t <= t1:
                u = smoother((t - t0) / max(1e-6, t1 - t0))
                if isinstance(v0, tuple):
                    return tuple(a + (b - a) * u for a, b in zip(v0, v1))
                return v0 + (v1 - v0) * u
        return ks[-1][1]


class Camera:
    """2D camera: centre (x, y) in world units, zoom, roll in degrees. Screen = 1080 units wide
    at zoom 1 for portrait, scaled for other sizes. Layers can use a parallax factor."""

    def __init__(self, W, H):
        self.W, self.H = W, H
        self.base = min(W, H) / 1080
        self.x, self.y, self.zoom, self.roll = 0.0, 0.0, 1.0, 0.0

    def set(self, x, y, zoom=1.0, roll=0.0):
        self.x, self.y, self.zoom, self.roll = x, y, zoom, roll

    def apply(self, canvas, parallax=1.0):
        canvas.translate(self.W / 2, self.H / 2)
        z = self.base * (1 + (self.zoom - 1) * parallax)
        canvas.scale(z, z)
        if self.roll:
            canvas.rotate(self.roll * parallax)
        canvas.translate(-self.x * parallax, -self.y * parallax)


def font(name="Anton-Regular.ttf", size=60):
    tf = skia.Typeface.MakeFromFile(str(FONTS / name))
    return skia.Font(tf, size)


def surface(W, H):
    return skia.Surface(W, H)


def to_array(surf):
    """RGBA uint8 HxWx4 from a skia surface."""
    img = surf.makeImageSnapshot()
    return img.toarray(colorType=skia.kRGBA_8888_ColorType)


def blur_paint(sigma):
    p = skia.Paint()
    if sigma > 0.1:
        p.setImageFilter(skia.ImageFilters.Blur(sigma, sigma))
    return p


def glow_paint(color, sigma, style=skia.Paint.kFill_Style, width=0):
    p = skia.Paint(AntiAlias=True, Color=color, Style=style, StrokeWidth=width)
    p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, sigma))
    return p


def noise2(x, y, seed=0):
    """Cheap smooth value noise (deterministic), range ~[-1, 1]."""
    return (math.sin(x * 1.7 + seed * 3.1) * math.cos(y * 1.3 - seed) +
            math.sin(x * 0.63 - y * 0.91 + seed * 1.7)) * 0.5
