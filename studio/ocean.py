"""Underwater environments: depth-graded water, volumetric god rays, animated caustics,
marine snow at several depths (parallax + depth of field), swaying kelp, rocks, coral,
bubbles. `depth` 0 = sunlit shallows ... 1 = midnight zone (rays and caustics fade out)."""
import math
import random

import numpy as np
import skia

from .core import blur_paint, clamp, glow_paint, mix, rgba


SHALLOW_TOP, SHALLOW_BOT = (28, 128, 160), (6, 38, 70)
DEEP_TOP, DEEP_BOT = (3, 18, 40), (0, 3, 10)


class Ocean:
    def __init__(self, W, H, seed=1, floor_y=620.0, kelp=True):
        self.W, self.H = W, H
        rnd = random.Random(seed)
        self.rnd = rnd
        self.floor_y = floor_y
        # marine snow: (x, y, layer depth 0.2..1.6, phase)
        self.snow = [(rnd.uniform(-2400, 2400), rnd.uniform(-2600, 2600),
                      rnd.choice([0.25, 0.45, 0.7, 1.0, 1.0, 1.35]), rnd.uniform(0, 6.3))
                     for _ in range(260)]
        self.rocks = [(rnd.uniform(-1800, 1800), rnd.uniform(60, 220), rnd.uniform(0.6, 1.3))
                      for _ in range(14)]
        self.kelp = [(rnd.uniform(-1600, 1600), rnd.uniform(380, 900), rnd.uniform(0, 6.3),
                      rnd.choice([0.55, 0.8, 1.0])) for _ in range(22)] if kelp else []
        self.coral = [(rnd.uniform(-1500, 1500), rnd.uniform(40, 110),
                       rnd.choice([(255, 110, 120), (255, 170, 80), (180, 110, 255),
                                   (80, 200, 190)])) for _ in range(18)]
        self.bubbles = [(rnd.uniform(-900, 900), rnd.uniform(0, 3000), rnd.uniform(3, 11),
                         rnd.uniform(0, 6.3)) for _ in range(26)]
        gx, gy = np.meshgrid(np.linspace(0, 1, W // 6), np.linspace(0, 1, H // 6))
        self.gx, self.gy = gx * 9, gy * 9 * H / W

    # ----------------------------------------------------------- layers ---
    def backdrop(self, c, cam, t, depth=0.0, show_floor=True):
        W, H = self.W, self.H
        top = mix(SHALLOW_TOP, DEEP_TOP, depth)
        bot = mix(SHALLOW_BOT, DEEP_BOT, depth)
        # vertical gradient shifts slightly with camera height
        off = clamp(-cam.y / 4000, -0.3, 0.3)
        p = skia.Paint(Shader=skia.GradientShader.MakeLinear(
            [(0, H * (-0.1 + off)), (0, H * (1.1 + off))], [rgba(*top), rgba(*bot)]))
        c.drawRect(skia.Rect(0, 0, W, H), p)
        light = 1 - depth
        if light > 0.05:
            self._rays(c, cam, t, light)
            self._caustics(c, t, light * 0.3)
        # far silhouettes + floor (parallax)
        if show_floor:
            c.save(); cam.apply(c, 0.55)
            self._far_rocks(c, t, depth)
            c.restore()
        self._snow(c, cam, t, depth, far=True)
        if show_floor:
            c.save(); cam.apply(c, 1.0)
            self._floor(c, t, depth)
            c.restore()

    def foreground(self, c, cam, t, depth=0.0, bubbles=True):
        self._snow(c, cam, t, depth, far=False)
        if bubbles:
            c.save(); cam.apply(c, 1.15)
            for x, y0, r, ph in self.bubbles:
                y = (y0 - t * (90 + r * 12)) % 3000 - 1800
                xx = x + 14 * math.sin(t * 2.2 + ph)
                c.drawCircle(xx, y, r, skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style,
                                                  StrokeWidth=1.6, Color=rgba(210, 240, 255, 150)))
                c.drawCircle(xx - r * .3, y - r * .3, r * .28, skia.Paint(AntiAlias=True,
                             Color=rgba(255, 255, 255, 190)))
            c.restore()

    def _rays(self, c, cam, t, light):
        W, H = self.W, self.H
        c.save()
        c.translate(W / 2 - cam.x * 0.08, -H * 0.05)
        for i in range(7):
            a = math.radians(-24 + i * 8 + 3 * math.sin(t * 0.21 + i))
            w = W * (0.05 + 0.04 * (i % 3))
            alpha = int(46 * light * (0.6 + 0.4 * math.sin(t * 0.5 + i * 1.3)))
            path = skia.Path()
            L = H * 1.3
            path.moveTo(-w * 0.2, 0); path.lineTo(w * 0.2, 0)
            path.lineTo(math.sin(a) * L + w, math.cos(a) * L)
            path.lineTo(math.sin(a) * L - w, math.cos(a) * L)
            path.close()
            p = skia.Paint(AntiAlias=True, Shader=skia.GradientShader.MakeLinear(
                [(0, 0), (0, L)], [rgba(220, 245, 255, alpha), rgba(220, 245, 255, 0)]))
            p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, W * 0.02))
            c.drawPath(path, p)
        c.restore()

    def _caustics(self, c, t, strength):
        if strength < 0.03:
            return
        gx, gy = self.gx, self.gy
        v = (np.sin(gx * 2.1 + np.sin(gy * 1.7 + t * 0.9) * 1.6 + t * 0.7) +
             np.sin(gy * 2.3 + np.sin(gx * 1.9 - t * 0.8) * 1.5 - t * 0.6))
        lines = np.clip(1 - np.abs(v) * 1.4, 0, 1) ** 3
        fade = np.clip(0.55 - self.gy / self.gy.max(), 0, 1) ** 1.5 * 1.8
        a = (lines * fade * 255 * strength).astype(np.uint8)
        arr = np.dstack([a, a, a, a])  # premultiplied white
        img = skia.Image.fromarray(arr, colorType=skia.kRGBA_8888_ColorType)
        p = skia.Paint(BlendMode=skia.BlendMode.kPlus)
        c.drawImageRect(img, skia.Rect(0, 0, self.W, self.H),
                        skia.SamplingOptions(skia.FilterMode.kLinear), p)

    def _far_rocks(self, c, t, depth):
        col = mix((10, 60, 80), (2, 10, 22), depth)
        p = skia.Paint(AntiAlias=True, Color=rgba(*col, 200))
        p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 10))
        path = skia.Path()
        y0 = self.floor_y - 60
        path.moveTo(-3000, 3000); path.lineTo(-3000, y0)
        for i in range(61):
            x = -3000 + i * 100
            path.lineTo(x, y0 - 120 * abs(math.sin(i * 0.7)) - 60 * math.sin(i * 1.9))
        path.lineTo(3000, 3000); path.close()
        c.drawPath(path, p)

    def _floor(self, c, t, depth):
        fy = self.floor_y
        sand = mix((150, 140, 110), (30, 30, 40), depth)
        p = skia.Paint(AntiAlias=True, Shader=skia.GradientShader.MakeLinear(
            [(0, fy - 40), (0, fy + 500)], [rgba(*sand), rgba(*mix(sand, (5, 15, 30), 0.8))]))
        path = skia.Path()
        path.moveTo(-3000, 3000); path.lineTo(-3000, fy)
        for i in range(121):
            x = -3000 + i * 50
            path.lineTo(x, fy + 18 * math.sin(i * 0.43) + 9 * math.sin(i * 1.3))
        path.lineTo(3000, 3000); path.close()
        c.drawPath(path, p)
        for x, h, s in self.rocks:  # rocks with top light
            rp = skia.Paint(AntiAlias=True, Shader=skia.GradientShader.MakeLinear(
                [(x, fy - h), (x, fy + 20)],
                [rgba(*mix((90, 110, 115), (25, 30, 40), depth)), rgba(*mix((30, 40, 50), (5, 8, 14), depth))]))
            c.drawOval(skia.Rect(x - h * s, fy - h * 0.75, x + h * s, fy + h * 0.3), rp)
        for x, h, col in self.coral:
            cp = skia.Paint(AntiAlias=True, Color=rgba(*mix(col, (20, 25, 40), depth * 0.85)),
                            Style=skia.Paint.kStroke_Style, StrokeCap=skia.Paint.kRound_Cap,
                            StrokeWidth=9)
            for b in range(5):
                a = math.radians(-90 + (b - 2) * 22 + 4 * math.sin(t * 0.8 + x))
                c.drawLine(x, fy, x + math.cos(a) * h, fy + math.sin(a) * h, cp)
                c.drawCircle(x + math.cos(a) * h, fy + math.sin(a) * h, 9,
                             skia.Paint(AntiAlias=True, Color=cp.getColor()))
        for x, h, ph, z in self.kelp:  # kelp sways with the current
            col = mix((40, 120, 60), (8, 30, 25), depth)
            n = 14
            pts = []
            for i in range(n + 1):
                s = i / n
                sway = (24 + 50 * s) * math.sin(t * 0.9 + ph + s * 2.2) * s
                pts.append((x + sway, fy - h * s))
            path = skia.Path(); path.moveTo(*pts[0])
            for q in pts[1:]:
                path.lineTo(*q)
            c.drawPath(path, skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style,
                                        StrokeWidth=7 * z, Color=rgba(*col),
                                        StrokeCap=skia.Paint.kRound_Cap))
            for i in range(2, n, 2):
                px, py = pts[i]
                side = 1 if i % 4 else -1
                leaf = skia.Path()
                leaf.moveTo(px, py)
                lx = px + side * 46 * z
                leaf.quadTo(px + side * 30 * z, py - 30 * z, lx, py - 10 * z + 6 * math.sin(t + i))
                leaf.quadTo(px + side * 20 * z, py + 6, px, py)
                c.drawPath(leaf, skia.Paint(AntiAlias=True, Color=rgba(*col, 220)))

    def _snow(self, c, cam, t, depth, far):
        W, H = self.W, self.H
        col = (230, 240, 255) if depth < 0.6 else (190, 210, 255)
        for x, y, z, ph in self.snow:
            if (z < 1.0) != far:
                continue
            sx = (x - cam.x * z + 20 * math.sin(t * 0.3 + ph)) % 3200 - 1600
            sy = (y - cam.y * z + t * 14 * z) % 3600 - 1800
            px, py = W / 2 + sx * cam.base, H / 2 + sy * cam.base
            if not (-50 < px < W + 50 and -50 < py < H + 50):
                continue
            if z > 1.2:  # very close: big out-of-focus disc
                c.drawCircle(px, py, 10 * cam.base, glow_paint(rgba(*col, 50), 7))
            else:
                r = (1.2 + 2.2 * z) * cam.base
                c.drawCircle(px, py, r, skia.Paint(AntiAlias=True, Color=rgba(*col, int(70 + 110 * z))))
