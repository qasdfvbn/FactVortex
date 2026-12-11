"""Procedurally rigged octopus (Octopus vulgaris-like), drawn with Skia.

Rig
  * mantle: deformable sac (breathing + jet contraction), head with two eyes
  * 8 arms: FK chains (28 bones each) driven by travelling waves with per-arm phase,
    curl and reach, so every arm moves independently; optional IK reach target
  * eyes: horizontal slit pupils (as in real octopuses), gaze target, blinks
  * swim gait: mantle contracts -> jet thrust -> arms stream behind; refill -> arms flare
Anatomy layer (x-ray, 0..1), simplified but anatomically ordered:
  * two gills (ctenidia) in the mantle cavity, a branchial heart at the base of each
  * one systemic heart between them, aorta to head and arms
  * circulation: body -> branchial hearts -> gills (oxygenated, blue) -> systemic heart -> body
  * nervous system: central brain ring between the eyes + axial nerve cord in each arm
"""
import math

import numpy as np
import skia

from .core import clamp, glow_paint, heartbeat, mix, rgba, smooth
from .rig import FKChain, outline

SKIN = (198, 82, 58)
SKIN_DARK = (120, 40, 34)
UNDER = (238, 176, 150)
SUCKER = (250, 214, 196)
RIM = (140, 215, 255)
DEOXY = (205, 205, 220)    # deoxygenated hemolymph: nearly colourless
OXY = (40, 130, 255)       # oxygenated hemocyanin: blue
NERVE = (255, 230, 120)

N_SEG = 28
ARM_LEN = 430.0


def _poly_path(pts):
    path = skia.Path()
    path.moveTo(*pts[0])
    for p in pts[1:]:
        path.lineTo(float(p[0]), float(p[1]))
    path.close()
    return path


def _line_path(pts):
    path = skia.Path()
    path.moveTo(float(pts[0][0]), float(pts[0][1]))
    for p in pts[1:]:
        path.lineTo(float(p[0]), float(p[1]))
    return path


def _bezier(p0, p1, p2, p3, n=24):
    s = np.linspace(0, 1, n)[:, None]
    p0, p1, p2, p3 = map(np.asarray, (p0, p1, p2, p3))
    return ((1 - s) ** 3) * p0 + 3 * ((1 - s) ** 2) * s * p1 + 3 * (1 - s) * s * s * p2 + s ** 3 * p3


def _along(path_pts, u):
    """Point at fraction u along a polyline."""
    d = np.linalg.norm(np.diff(path_pts, axis=0), axis=1)
    cum = np.concatenate([[0], np.cumsum(d)])
    L = u * cum[-1]
    i = int(np.searchsorted(cum, L) - 1)
    i = max(0, min(len(d) - 1, i))
    f = (L - cum[i]) / max(1e-6, d[i])
    return path_pts[i] + (path_pts[i + 1] - path_pts[i]) * f


class Octopus:
    # organ positions in body space (origin between the eyes, mantle up = -y)
    GILL = [(-62, -128), (62, -128)]
    BRANCH = [(-50, -62), (50, -62)]
    SYSTEMIC = (0, -112)
    BRAIN = (0, 6)

    def __init__(self, seed=0):
        self.chain = FKChain(N_SEG, ARM_LEN)
        self.seed = seed
        self.phase = [i * 0.83 + seed for i in range(8)]
        # arm order back-to-front for drawing (outer arms sit further back)
        self.back = [0, 7, 1, 6]
        self.front = [2, 5, 3, 4]
        self.anchors = {}
        self._vessels = self._build_vessels()

    # ------------------------------------------------------------ vessels ---
    def _build_vessels(self):
        V = {}
        for s, side in ((0, -1), (1, 1)):
            bx, by = self.BRANCH[s]
            gx, gy = self.GILL[s]
            # vena cava: from the arm crown up to each branchial heart
            V[f"cava{s}"] = _bezier((0, 70), (0, 20), (side * 30, -30), (bx, by))
            # afferent: branchial heart -> along the gill to its tip
            V[f"aff{s}"] = _bezier((bx, by), (gx + side * 20, gy + 40), (gx + side * 14, gy - 20),
                                   (gx, gy - 58))
            # efferent: gill tip -> systemic heart (now oxygenated)
            V[f"eff{s}"] = _bezier((gx, gy - 58), (gx - side * 10, gy - 70),
                                   (side * 26, self.SYSTEMIC[1] - 30), self.SYSTEMIC)
        # aorta: systemic heart -> down through the head -> arm crown
        V["aorta"] = _bezier(self.SYSTEMIC, (0, -70), (8, 10), (0, 72))
        V["head_aorta"] = _bezier(self.SYSTEMIC, (0, -150), (-20, -190), (-10, -230))
        return V

    # --------------------------------------------------------------- pose ---
    def arms(self, t, mode="hover", swim=0.0, reach=None, spread=1.0, energy=1.0):
        """Return 8 arrays of joint positions in body space."""
        out = []
        jet = 0.5 + 0.5 * math.sin(swim * 2 * math.pi) if mode == "swim" else 0.0
        for i in range(8):
            k = i - 3.5
            ph = self.phase[i]
            if mode == "swim":  # arms stream behind (+y), flaring on refill
                base = math.pi / 2 + k * (0.05 + 0.10 * (1 - jet)) * spread
                amp = 0.05 + 0.03 * energy
                curl = 0.0
            else:  # hover / crawl: arms fan out and curl
                base = math.pi / 2 + k * 0.30 * spread
                amp = (0.06 + 0.03 * math.sin(t * 0.7 + ph)) * energy
                curl = (0.07 + 0.05 * math.sin(t * 0.45 + ph * 1.7)) * (1 if k > 0 else -1)
            curv = np.empty(N_SEG)
            for j in range(N_SEG):
                s = j / N_SEG
                wave = amp * (0.35 + s * 1.3) * math.sin(6.0 * s - t * (2.6 if mode == "swim" else 1.5) + ph)
                curv[j] = wave + curl * s ** 2.5
            root = (k * 15, 62 + abs(k) * -3)
            pts = self.chain.solve(root, base, curv)
            if reach is not None and reach[0] == i:
                from .rig import fabrik
                pts = fabrik(pts, reach[1])
            out.append(pts)
        return out

    # --------------------------------------------------------------- draw ---
    def draw(self, c, t, x, y, scale=1.0, angle=0.0, mode="hover", swim=0.0, xray=0.0,
             nerves=0.0, highlight=None, gaze=(0, 0), beat_rate=0.9, reach=None,
             spread=1.0, color_shift=0.0, labels=True, energy=1.0, swimness=None):
        """Draw at world (x, y). angle in degrees (0 = mantle up). highlight in
        {None, 'branchial', 'systemic', 'all'}. Records screen anchors for labels."""
        self._roll = angle
        c.save()
        c.translate(x, y)
        c.rotate(angle)
        c.scale(scale, scale)
        if swimness is None:
            swimness = 1.0 if mode == "swim" else 0.0
        jet = (0.5 + 0.5 * math.sin(swim * 2 * math.pi)) * swimness
        breath = math.sin(t * 2 * math.pi / 3.0)
        if swimness <= 0.001:
            arms = self.arms(t, "hover", swim, reach, spread, energy)
        elif swimness >= 0.999:
            arms = self.arms(t, "swim", swim, reach, spread, energy)
        else:  # blend the two gaits joint-by-joint
            a0 = self.arms(t, "hover", swim, reach, spread, energy)
            a1 = self.arms(t, "swim", swim, reach, spread, energy)
            arms = [h * (1 - swimness) + w * swimness for h, w in zip(a0, a1)]
        skin_a = 1.0 - 0.78 * xray
        skin = mix(SKIN, (120, 70, 160), color_shift)
        for i in self.back:
            self._arm(c, arms[i], skin_a, back=True, skin=skin)
        self._web(c, arms, skin_a, skin)
        self._mantle(c, t, breath, jet, skin_a, xray, skin)
        if xray > 0.01:
            self._anatomy(c, t, xray, highlight, beat_rate)
        if nerves > 0.01:
            self._nerves(c, t, arms, nerves)
        for i in self.front:
            self._arm(c, arms[i], skin_a, back=False, skin=skin)
            if xray > 0.01:
                self._arm_vessel(c, arms[i], t, xray)
            if nerves > 0.01:
                self._arm_nerve(c, arms[i], t, nerves, i)
        self._head(c, t, skin_a, xray, gaze, skin)
        # anchors for labels (screen space)
        m = c.getTotalMatrix()
        for name, (px, py) in (("gill_l", self.GILL[0]), ("gill_r", self.GILL[1]),
                               ("branch_l", self.BRANCH[0]), ("branch_r", self.BRANCH[1]),
                               ("systemic", self.SYSTEMIC), ("brain", self.BRAIN),
                               ("arm", tuple(arms[3][14])), ("eye", (55, -4))):
            q = m.mapXY(px, py)
            self.anchors[name] = (q.x(), q.y())
        c.restore()

    def _web(self, c, arms, a, skin):
        """Interbrachial web: the membrane joining the arm bases."""
        path = skia.Path()
        order = list(range(8))
        k = 7
        path.moveTo(float(arms[0][0][0]), float(arms[0][0][1]))
        for i in order:
            p = arms[i][k]
            path.lineTo(float(p[0]), float(p[1]))
            if i < 7:
                q = (arms[i][k] + arms[i + 1][k]) / 2
                mid = (arms[i][2] + arms[i + 1][2]) / 2
                path.quadTo(float(mid[0]), float(mid[1]), float(arms[i + 1][k][0]), float(arms[i + 1][k][1]))
        path.lineTo(float(arms[7][0][0]), float(arms[7][0][1]))
        path.close()
        c.drawPath(path, skia.Paint(AntiAlias=True, Color=rgba(*mix(skin, SKIN_DARK, 0.25), int(235 * a))))

    def _arm(self, c, pts, alpha, back, skin):
        s = np.linspace(0, 1, len(pts))
        widths = 40 * (1 - s) ** 0.85 + 3
        poly, left, right, nrm = outline(pts, widths)
        col = mix(skin, SKIN_DARK, 0.35 if back else 0.0)
        a = int(255 * alpha)
        p = skia.Paint(AntiAlias=True, Color=rgba(*col, a))
        c.drawPath(_poly_path(poly), p)
        # underside strip + suckers (inner side faces the body's midline)
        under = pts - nrm * (np.asarray(widths)[:, None] * 0.22)
        uw = widths * 0.45
        upoly = outline(under, uw)[0]
        c.drawPath(_poly_path(upoly), skia.Paint(AntiAlias=True, Color=rgba(*mix(UNDER, col, 0.3 if back else 0), a)))
        sp = skia.Paint(AntiAlias=True, Color=rgba(*SUCKER, a))
        ring = skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=1.4,
                          Color=rgba(*mix(SKIN_DARK, UNDER, 0.4), a))
        for j in range(1, len(pts) - 2, 1):
            r = widths[j] * 0.17
            if r < 1.2:
                break
            q = under[j] - nrm[j] * widths[j] * 0.1
            c.drawCircle(float(q[0]), float(q[1]), float(r), sp)
            c.drawCircle(float(q[0]), float(q[1]), float(r), ring)
        # rim light on the outer edge
        rp = skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=2.2,
                        Color=rgba(*RIM, int((70 if not back else 30) * alpha + 150 * (1 - alpha))))
        c.drawPath(_line_path(left), rp)

    def _mantle_path(self, breath, jet):
        rx = 118 * (1 + 0.035 * breath) * (1 - 0.13 * jet)
        ry = 165 * (1 + 0.02 * breath) * (1 + 0.06 * jet)
        cy = -150
        path = skia.Path()
        path.moveTo(-96, -40)
        path.cubicTo(-rx * 1.15, cy + 40, -rx * 0.95, cy - ry * 0.95, 0, cy - ry)
        path.cubicTo(rx * 0.95, cy - ry * 0.95, rx * 1.15, cy + 40, 96, -40)
        path.cubicTo(60, 10, -60, 10, -96, -40)
        path.close()
        return path

    def _mantle(self, c, t, breath, jet, a, xray, skin):
        path = self._mantle_path(breath, jet)
        alpha = int(255 * a)
        shader = skia.GradientShader.MakeRadial(
            (-40, -230), 260, [rgba(*mix(skin, (255, 190, 160), 0.35), alpha),
                               rgba(*skin, alpha), rgba(*SKIN_DARK, alpha)], [0, 0.55, 1])
        c.drawPath(path, skia.Paint(AntiAlias=True, Shader=shader))
        # mottled skin texture (fixed to the body, so it deforms with it)
        sp = skia.Paint(AntiAlias=True, Color=rgba(*SKIN_DARK, int(90 * a)))
        c.save(); c.clipPath(path, doAntiAlias=True)
        for i in range(46):
            u, v = math.sin(i * 12.9898) * 43758.5453 % 1, math.sin(i * 78.233) * 12345.678 % 1
            c.drawCircle(-110 + u * 220, -310 + v * 280, 5 + (i % 4) * 2.5, sp)
        c.restore()
        if xray > 0.01:  # x-ray: glowing fresnel edge
            c.drawPath(path, glow_paint(rgba(120, 220, 255, int(200 * xray)), 6,
                                        skia.Paint.kStroke_Style, 5))
            c.drawPath(path, skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style,
                                        StrokeWidth=2, Color=rgba(200, 245, 255, int(220 * xray))))
        else:
            c.drawPath(path, skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style,
                                        StrokeWidth=3, Color=rgba(*RIM, 70)))

    def _head(self, c, t, a, xray, gaze, skin):
        alpha = int(255 * a)
        head = skia.Rect(-108, -62, 108, 78)
        c.drawOval(head, skia.Paint(AntiAlias=True, Shader=skia.GradientShader.MakeRadial(
            (-20, -30), 150, [rgba(*mix(skin, (255, 200, 170), 0.3), alpha), rgba(*skin, alpha),
                              rgba(*SKIN_DARK, alpha)], [0, 0.6, 1])))
        blink_t = (t + self.seed * 1.3) % 3.7
        lid = smooth(1 - abs(blink_t - 0.12) / 0.12) if blink_t < 0.24 else 0.0
        for side in (-1, 1):
            ex, ey = side * 58, -6
            c.drawCircle(ex, ey - 4, 33, skia.Paint(AntiAlias=True, Color=rgba(*mix(skin, (255, 210, 180), 0.2), alpha)))
            c.drawCircle(ex, ey, 24, skia.Paint(AntiAlias=True, Color=rgba(238, 210, 120, max(alpha, 160))))
            gx, gy = clamp(gaze[0], -1, 1) * 7, clamp(gaze[1], -1, 1) * 5
            pup = skia.RRect.MakeRectXY(skia.Rect(ex + gx - 15, ey + gy - 4.5, ex + gx + 15, ey + gy + 4.5), 4.5, 4.5)
            c.save(); c.rotate(-self._roll, ex + gx, ey + gy)  # pupil stays level with the horizon
            c.drawRRect(pup, skia.Paint(AntiAlias=True, Color=rgba(15, 10, 12, max(alpha, 200))))
            c.restore()
            c.drawCircle(ex - 8, ey - 9, 4.5, skia.Paint(AntiAlias=True, Color=rgba(255, 255, 255, 220)))
            if lid > 0.01:
                lp = skia.Path()
                lp.addArc(skia.Rect(ex - 27, ey - 27, ex + 27, ey + 27), 180, 180)
                c.save(); c.clipRect(skia.Rect(ex - 30, ey - 30, ex + 30, ey - 27 + 54 * lid))
                c.drawCircle(ex, ey, 27, skia.Paint(AntiAlias=True, Color=rgba(*skin, 255)))
                c.restore()
        # siphon (funnel) on the side of the head
        sp = skia.Path()
        sp.moveTo(92, 20); sp.cubicTo(120, 30, 128, 52, 118, 70); sp.lineTo(104, 64)
        sp.cubicTo(110, 50, 102, 38, 86, 34); sp.close()
        c.drawPath(sp, skia.Paint(AntiAlias=True, Color=rgba(*SKIN_DARK, alpha)))

    def _flow(self, c, pts, t, col0, col1, speed=0.5, n=9, r=4.5, alpha=1.0, offset=0.0):
        for k in range(n):
            u = (t * speed + k / n + offset) % 1.0
            q = _along(pts, u)
            col = mix(col0, col1, u)
            c.drawCircle(float(q[0]), float(q[1]), r, glow_paint(rgba(*col, int(120 * alpha)), 3))
            c.drawCircle(float(q[0]), float(q[1]), r * 0.6, skia.Paint(AntiAlias=True, Color=rgba(*col, int(255 * alpha))))

    def _vessel(self, c, pts, col, width, alpha):
        c.drawPath(_line_path(pts), skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style,
                                               StrokeWidth=width, StrokeCap=skia.Paint.kRound_Cap,
                                               Color=rgba(*col, int(150 * alpha))))

    def _anatomy(self, c, t, xr, highlight, rate):
        V = self._vessels
        # vessels first
        for s in (0, 1):
            self._vessel(c, V[f"cava{s}"], DEOXY, 7, xr)
            self._vessel(c, V[f"aff{s}"], DEOXY, 6, xr)
            self._vessel(c, V[f"eff{s}"], OXY, 7, xr)
        self._vessel(c, V["aorta"], OXY, 9, xr)
        self._vessel(c, V["head_aorta"], OXY, 6, xr)
        # gills: feathery ctenidia
        for s, (gx, gy) in enumerate(self.GILL):
            side = -1 if s == 0 else 1
            c.save(); c.translate(gx, gy); c.rotate(side * 12)
            gp = skia.Paint(AntiAlias=True, Color=rgba(255, 150, 170, int(150 * xr)))
            c.drawOval(skia.Rect(-20, -62, 20, 62), gp)
            lp = skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=2,
                            Color=rgba(255, 220, 230, int(200 * xr)))
            for k in range(-55, 56, 9):
                w = 19 * math.sqrt(max(0, 1 - (k / 62) ** 2))
                c.drawLine(-w, k, w, k + 4, lp)
            c.restore()
        # hearts beat; highlighted ones glow
        ph = t * rate
        for s, (bx, by) in enumerate(self.BRANCH):
            hb = heartbeat(ph + 0.08)
            hl = highlight in ("branchial", "all")
            self._heart(c, bx, by, 15 * (1 + 0.22 * hb), (120, 160, 255), xr, hl, hb)
        hb = heartbeat(ph)
        hl = highlight in ("systemic", "all")
        sx, sy = self.SYSTEMIC
        self._heart(c, sx, sy, 22 * (1 + 0.25 * hb), (70, 140, 255), xr, hl, hb)
        # circulation particles
        sp = 0.35 + 0.25 * heartbeat(ph)
        for s in (0, 1):
            self._flow(c, V[f"cava{s}"], t, DEOXY, DEOXY, sp, 6, 4, xr, s * 0.5)
            self._flow(c, V[f"aff{s}"], t, DEOXY, (120, 170, 255), sp, 7, 4, xr, s * 0.3)
            self._flow(c, V[f"eff{s}"], t, OXY, OXY, sp, 7, 4.5, xr)
        self._flow(c, V["aorta"], t, OXY, OXY, sp * 1.3, 8, 5, xr)
        self._flow(c, V["head_aorta"], t, OXY, OXY, sp, 5, 4, xr)

    def _heart(self, c, x, y, r, col, xr, hl, hb):
        if hl:
            c.drawCircle(x, y, r * 2.2, glow_paint(rgba(*col, int(150 * xr * (0.6 + 0.4 * hb))), r))
        shader = skia.GradientShader.MakeRadial((x - r * .35, y - r * .35), r * 1.3,
                                                [rgba(220, 235, 255, int(255 * xr)),
                                                 rgba(*col, int(255 * xr)),
                                                 rgba(20, 50, 140, int(255 * xr))], [0, 0.5, 1])
        c.drawCircle(x, y, r, skia.Paint(AntiAlias=True, Shader=shader))
        if hl:
            c.drawCircle(x, y, r + 3, skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style,
                                                 StrokeWidth=3, Color=rgba(255, 255, 255, int(230 * xr))))

    def _arm_vessel(self, c, pts, t, xr):
        mid = pts[:: 2]
        self._vessel(c, mid, OXY, 3, xr * 0.8)
        self._flow(c, mid, t, OXY, OXY, 0.35, 5, 3, xr * 0.8)

    def _nerves(self, c, t, arms, nv):
        bx, by = self.BRAIN
        c.drawOval(skia.Rect(bx - 46, by - 22, bx + 46, by + 22),
                   glow_paint(rgba(*NERVE, int(120 * nv)), 10))
        c.drawOval(skia.Rect(bx - 40, by - 18, bx + 40, by + 18),
                   skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=9,
                              Color=rgba(*NERVE, int(230 * nv))))
        for i in self.back:
            self._arm_nerve(c, arms[i], t, nv * 0.6, i)

    def _arm_nerve(self, c, pts, t, nv, i):
        p = skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=3.2,
                       Color=rgba(*NERVE, int(200 * nv)), StrokeCap=skia.Paint.kRound_Cap)
        c.drawPath(_line_path(pts[:-2]), p)
        # ganglia along the cord + signals racing toward the tip
        for j in range(2, len(pts) - 3, 4):
            c.drawCircle(float(pts[j][0]), float(pts[j][1]), 3.5, skia.Paint(AntiAlias=True, Color=rgba(*NERVE, int(220 * nv))))
        for k in range(2):
            u = (t * 0.7 + k * 0.5 + i * 0.13) % 1.0
            q = _along(pts[:-2], u)
            c.drawCircle(float(q[0]), float(q[1]), 9, glow_paint(rgba(255, 255, 220, int(255 * nv)), 6))
