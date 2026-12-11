"""Motion-graphics scenes: deep-time timelines, counters, comparisons."""
import math

import skia

from . import bg, scene
from .base import P, clamp, ease_out, glow, lin, mix, rad, smooth, smoother, text
from .icons import icon


def _bg(ctx, kind):
    if kind == "space":
        bg.space(ctx)
    elif kind == "warm":
        bg.warm(ctx)
    elif kind == "ocean":
        bg.ocean(ctx, 0.45, floor=False)
    else:
        bg.studio(ctx, (20, 30, 60))


@scene("graphics.timeline")
def timeline(ctx):
    """Horizontal deep-time axis. args:
       range [a, b] (years, negative = BC / ago), events [[value, label, icon]],
       view [[v0, v1] at start, [v0, v1] at end] (what part of the axis fills the screen),
       span [va, vb, text] (bracket that grows between two events), unit ('MYA' | 'YEAR'), bg."""
    a = ctx.a
    _bg(ctx, a("bg", "studio"))
    c, T, u = ctx.c, ctx.T, ctx.u
    (s0, e0), (s1, e1) = a("view", [a("range"), a("range")])
    e = smoother(clamp(u / 0.8))
    v0, v1 = s0 + (s1 - s0) * e, e0 + (e1 - e0) * e
    X0, X1 = -430, 430

    def X(v):
        return X0 + (v - v0) / (v1 - v0) * (X1 - X0)
    y = 60
    unit = a("unit", "YEAR")
    with ctx.layer(1.0):
        c.drawLine(-2000, y, 2000, y, P((255, 255, 255), 90, stroke=6))
        draw_on = smooth(u / 0.25)
        lo, hi = a("range")
        c.drawLine(max(-2000, X(lo)), y, min(2000, X(lo) + (X(hi) - X(lo)) * draw_on), y, P((0, 229, 255), 255, stroke=8))
        # ticks
        step = a("tick", 500)
        t0 = math.ceil(min(v0, v1) / step) * step
        v = t0
        while v <= max(v0, v1):
            x = X(v)
            if -560 < x < 560:
                c.drawLine(x, y - 14, x, y + 14, P((255, 255, 255), 120, stroke=3))
            v += step
        for k, ev in enumerate(a("events", [])):
            val, label, ic = ev[0], ev[1], ev[2] if len(ev) > 2 else None
            x = X(val)
            if not (-700 < x < 700):
                continue
            pop = ease_out(clamp((u - 0.1 - k * a("stagger", 0.12)) / 0.25), 3)
            if pop <= 0:
                continue
            c.drawCircle(x, y, 18 * pop, P((255, 212, 0)))
            c.drawCircle(x, y, 30 * pop, glow((255, 212, 0), 14, 150))
            up = k % 2 == 0 if a("alternate", True) else True
            iy = y - 230 if up else y + 250
            c.drawLine(x, y, x, iy + (90 if up else -90), P((255, 212, 0), 200 * pop, stroke=3))
            if ic:
                c.save(); c.translate(x, iy); c.scale(pop, pop)
                icon(c, ic, 0, 0, 95, T)
                c.restore()
            ty = iy - 120 if up else iy + 165
            text(c, label, x, ty, a("label_size", 52), (255, 255, 255), 255 * pop, glow_col=(0, 0, 0))
        sp = a("span")
        if sp:
            va, vb, txt = sp
            g = smooth(clamp((u - a("span_at", 0.35)) / 0.4))
            if g > 0:
                xa, xb = X(va), X(va) + (X(vb) - X(va)) * g
                yy = y + 120 if not a("span_up") else y - 420
                c.drawLine(xa, yy, xb, yy, P((255, 90, 120), 255, stroke=8))
                for xx in (xa, xb):
                    c.drawLine(xx, yy - 26, xx, yy + 26, P((255, 90, 120), 255, stroke=8))
                text(c, txt, (xa + xb) / 2, yy + 90, 70, (255, 255, 255), 255 * clamp((g - 0.5) * 2), glow_col=(255, 90, 120))
                ctx.anchor("span", (xa + xb) / 2, yy)


@scene("graphics.counter")
def counter(ctx):
    """Big number counting up with an icon pulse. args: to, prefix, suffix, label, icon, bg."""
    a = ctx.a
    _bg(ctx, a("bg", "studio"))
    c, T, u = ctx.c, ctx.T, ctx.u
    with ctx.layer(1.0):
        n = a("to", 100) * smooth(clamp(u / 0.7))
        fmt = a("fmt", "{:,.0f}")
        s = a("prefix", "") + fmt.format(n) + a("suffix", "")
        sc = 1 + 0.04 * math.sin(T * 6) * (1 - clamp(u / 0.7))
        c.save(); c.scale(sc, sc)
        text(c, s, 0, 60, a("size", 170), (255, 255, 255), 255, glow_col=tuple(a("glow", (0, 229, 255))))
        c.restore()
        if a("label"):
            text(c, a("label"), 0, 170, 60, (255, 212, 0), 255 * smooth(u / 0.3))
        if a("icon"):
            pul = 1 + 0.06 * math.sin(T * 4)
            icon(c, a("icon"), 0, -260, 150 * pul, T)


@scene("graphics.ratio")
def ratio(ctx):
    """One icon equals N other icons, popping in one by one. args: one, many, n, bg, label."""
    a = ctx.a
    _bg(ctx, a("bg", "studio"))
    c, T, u = ctx.c, ctx.T, ctx.u
    with ctx.layer(1.0):
        icon(c, a("one", "star"), 0, -330, 150, T)
        text(c, "=", 0, -110, 150, (255, 212, 0), 255 * smooth(u / 0.2))
        n = a("n", 7)
        for k in range(n):
            p = ease_out(clamp((u - 0.15 - k * 0.07) / 0.15), 3)
            if p <= 0:
                continue
            col, row = k % 4, k // 4
            x = (col - 1.5) * 230 + (115 if row and n - 4 < 4 else 0)
            y = 120 + row * 260
            c.save(); c.translate(x, y); c.scale(p, p)
            icon(c, a("many", "tree"), 0, 0, 110, T)
            c.restore()
        if a("label"):
            text(c, a("label"), 0, 700, 64, (255, 255, 255), 255 * smooth((u - 0.5) / 0.2))


@scene("graphics.pie")
def pie(ctx):
    """Donut chart that sweeps in. args: slices [[fraction, label, [r,g,b]]], bg, center (big text)."""
    a = ctx.a
    _bg(ctx, a("bg", "studio"))
    c, T, u = ctx.c, ctx.T, ctx.u
    with ctx.layer(1.0):
        R, y0 = 330, -60
        start = -90.0
        e = smooth(clamp(u / 0.6))
        for k, (fr, lab, col) in enumerate(a("slices", [[0.5, "A", [0, 150, 255]], [0.5, "B", [80, 200, 90]]])):
            sweep = 360 * fr * e
            rect = skia.Rect(-R, y0 - R, R, y0 + R)
            pp = P(tuple(col), 255, stroke=150, cap=skia.Paint.kButt_Cap)
            c.drawArc(rect, start, sweep, False, pp)
            mid = math.radians(start + 360 * fr / 2)
            lx, ly = math.cos(mid) * R, y0 + math.sin(mid) * R + 20
            text(c, lab, lx, ly, 56, (255, 255, 255), 255 * smooth(clamp((u - 0.4) / 0.2)))
            ctx.anchor(f"slice{k}", math.cos(mid) * R, y0 + math.sin(mid) * R)
            start += 360 * fr
        if a("center"):
            text(c, a("center"), 0, y0 + 45, 130, (255, 255, 255), 255 * e, glow_col=(0, 150, 255))


@scene("graphics.bars")
def bars(ctx):
    """Horizontal bars growing to their values. args: bars [[label, value, [r,g,b]]], max, fmt, bg."""
    a = ctx.a
    _bg(ctx, a("bg", "studio"))
    c, T, u = ctx.c, ctx.T, ctx.u
    items = a("bars", [])
    vmax = a("max", max(b[1] for b in items) if items else 1)
    with ctx.layer(1.0):
        n = len(items)
        for k, (lab, v, col) in enumerate(items):
            y = -250 + k * 300 - (n - 2) * 120
            e = smooth(clamp((u - 0.1 - k * 0.15) / 0.4))
            w = 820 * (v / vmax) * e
            text(c, lab, -420, y - 40, 60, (255, 255, 255), 255, center=False)
            c.drawRoundRect(skia.Rect(-420, y, 400, y + 90), 20, 20, P((255, 255, 255), 30))
            c.drawRoundRect(skia.Rect(-420, y, -420 + max(w, 1), y + 90), 20, 20, P(tuple(col), 240))
            c.drawRoundRect(skia.Rect(-420, y, -420 + max(w, 1), y + 90), 20, 20, glow(tuple(col), 12, 90))
            lab_v = a("fmt", "{:,.0f}").format(round(v * e))
            from .base import font
            tw = font("Anton-Regular.ttf", 72).measureText(lab_v)
            if w > tw + 60:
                text(c, lab_v, -420 + w - 25 - tw, y + 70, 72, (255, 255, 255), 255 * e, center=False)
            else:
                text(c, lab_v, -420 + w + 25, y + 70, 72, (255, 255, 255), 255 * e, center=False)
            ctx.anchor(f"bar{k}", -420 + w, y)
