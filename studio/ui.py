"""On-screen typography in Skia: karaoke captions, scientific labels with animated leader
lines, title cards and measurement graphics. Everything stays inside mobile-safe areas."""
import math

import skia

from .core import clamp, ease_out, font, glow_paint, rgba, smooth

YELLOW, WHITE, CYAN, NIGHT = (255, 212, 0), (255, 255, 255), (0, 229, 255), (8, 8, 32)


def caption_chunks(words, max_words=3):
    chunks, cur = [], []
    for idx, w in enumerate(words):
        cur.append(idx)
        if len(cur) >= max_words or w["word"].rstrip().endswith((".", ",", "!", "?", ":", ";")):
            chunks.append(cur)
            cur = []
    if cur:
        chunks.append(cur)
    return chunks


class Captions:
    def __init__(self, words, W, H, landscape=False):
        self.words, self.W, self.H = words, W, H
        self.land = landscape
        self.chunks = caption_chunks(words, 4 if landscape else 3)
        self.size = 64 if landscape else 104
        self.font = font("Anton-Regular.ttf", self.size)
        self.y = H * (0.88 if landscape else 0.70)

    def draw(self, c, t):
        wi = -1
        for k, w in enumerate(self.words):
            if t >= w["start"]:
                wi = k
        chunk = next((ch for ch in self.chunks if wi in ch), None)
        if chunk is None or t > self.words[chunk[-1]]["end"] + 0.5:
            return
        parts = [self.words[i]["word"].upper() for i in chunk]
        f = self.font
        widths = [f.measureText(p) for p in parts]
        space = f.measureText(" ") * 1.5
        total = sum(widths) + space * (len(parts) - 1)
        maxw = self.W * (0.80 if not self.land else 0.75)
        sc = min(1.0, maxw / total)
        x = self.W / 2 - total * sc / 2
        c.save()
        c.translate(x, self.y)
        c.scale(sc, sc)
        xx = 0
        since_chunk = t - self.words[chunk[0]]["start"]
        pop = 0.85 + 0.15 * ease_out(since_chunk / 0.18)
        for i, p, w in zip(chunk, parts, widths):
            active = i == wi
            c.save()
            c.translate(xx + w / 2, 0)
            s = pop * (1.04 if active else 1.0)
            c.scale(s, s)
            blob = skia.TextBlob(p, f)
            stroke = skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=self.size * 0.16,
                                Color=rgba(0, 0, 0, 235), StrokeJoin=skia.Paint.kRound_Join)
            c.drawTextBlob(blob, -w / 2, self.size * 0.36, stroke)
            col = YELLOW if active else WHITE
            c.drawTextBlob(blob, -w / 2, self.size * 0.36, skia.Paint(AntiAlias=True, Color=rgba(*col)))
            c.restore()
            xx += w + space
        c.restore()


class Label:
    """Leader line from an anchor point to a text box, drawn on over `dur` seconds."""

    def __init__(self, text, side=1, dy=-60, size=50, color=CYAN, sub=None):
        self.text, self.side, self.dy, self.color, self.sub = text, side, dy, color, sub
        self.f = font("Anton-Regular.ttf", size)
        self.fs = font("Montserrat.ttf", int(size * 0.6))

    def draw(self, c, anchor, progress, W):
        if progress <= 0 or anchor is None:
            return
        ax, ay = anchor
        p1 = smooth(progress / 0.45)
        p2 = smooth((progress - 0.35) / 0.4)
        ex = ax + self.side * 150
        ey = ay + self.dy
        tw = self.f.measureText(self.text)
        # keep the box on screen
        bx = ex if self.side > 0 else ex - tw - 36
        if bx + tw + 36 > W - 40:
            bx = W - 40 - tw - 36
        if bx < 40:
            bx = 40
        a = int(255 * clamp(progress * 3))
        c.drawCircle(ax, ay, 9, glow_paint(rgba(*self.color, a), 5))
        c.drawCircle(ax, ay, 5, skia.Paint(AntiAlias=True, Color=rgba(255, 255, 255, a)))
        mx, my = ax + (ex - ax) * p1, ay + (ey - ay) * p1
        c.drawLine(ax, ay, mx, my, skia.Paint(AntiAlias=True, StrokeWidth=3, Color=rgba(*self.color, a)))
        if p2 > 0:
            h = 70 if not self.sub else 108
            box = skia.Rect(bx, ey - 30, bx + (tw + 36) * p2, ey - 30 + h)
            c.drawRRect(skia.RRect.MakeRectXY(box, 10, 10), skia.Paint(AntiAlias=True, Color=rgba(*NIGHT, int(200 * p2))))
            c.drawRRect(skia.RRect.MakeRectXY(box, 10, 10), skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style,
                                                                     StrokeWidth=2.5, Color=rgba(*self.color, int(255 * p2))))
            c.save(); c.clipRect(box)
            c.drawString(self.text, bx + 18, ey + 20, self.f, skia.Paint(AntiAlias=True, Color=rgba(255, 255, 255, int(255 * p2))))
            if self.sub:
                c.drawString(self.sub, bx + 18, ey + 60, self.fs, skia.Paint(AntiAlias=True, Color=rgba(*self.color, int(255 * p2))))
            c.restore()


def watermark(c, W, H, landscape=False):
    f = font("Anton-Regular.ttf", 30 if landscape else 34)
    txt = "FACT VORTEX"
    w = f.measureText(txt)
    x, y = (W - w - 40, 52) if landscape else ((W - w) / 2, H - 150)
    c.drawString(txt, x, y, f, skia.Paint(AntiAlias=True, Color=rgba(255, 255, 255, 120)))


def badge(c, text, x, y, size=34, color=YELLOW, alpha=1.0):
    """Small tag such as 'ILLUSTRATION' / 'SIMPLIFIED DIAGRAM'."""
    f = font("Montserrat.ttf", size)
    w = f.measureText(text)
    a = int(255 * alpha)
    box = skia.Rect(x, y, x + w + 28, y + size * 1.55)
    c.drawRRect(skia.RRect.MakeRectXY(box, 8, 8), skia.Paint(AntiAlias=True, Color=rgba(*NIGHT, int(170 * alpha))))
    c.drawString(text, x + 14, y + size * 1.12, f, skia.Paint(AntiAlias=True, Color=rgba(*color, a)))


def progress_bar(c, W, p):
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect(60, 70, W - 60, 80), 5, 5), skia.Paint(AntiAlias=True, Color=rgba(255, 255, 255, 50)))
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect(60, 70, 60 + (W - 120) * clamp(p), 80), 5, 5), skia.Paint(AntiAlias=True, Color=rgba(*CYAN)))
