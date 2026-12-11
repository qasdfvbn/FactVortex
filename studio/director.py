"""Turns a storyboard into frames: per-shot animation parameters, continuous camera moves,
motivated transitions, grading and on-screen graphics.

Shots in the same world (e.g. 'ocean') blend their parameters over 0.7 s, so the camera
and the character move continuously from one idea to the next (match moves). A change of
world (ocean <-> micro) uses a macro zoom: the outgoing shot pushes in and defocuses while
the next one resolves from a slight zoom."""
import math

import cv2
import numpy as np
import skia

from . import ui
from .core import Camera, clamp, ease_out, heartbeat, smooth, smoother, surface, to_array
from .fx import Grade
from .micro import Micro
from .ocean import Ocean
from .octopus import Octopus

BLEND = 0.7
XFADE = 0.5


def lerp(a, b, u):
    return a + (b - a) * u


# ------------------------------------------------------------------ shots ---
# Each returns a parameter dict for local time tl (0..d) and global time T.
def hook_emerge(tl, d, T):
    u = tl / d
    return dict(world="ocean", depth=lerp(0.7, 0.42, smooth(u)),
                cam=(lerp(90, 20, smooth(u)), lerp(-260, -170, smooth(u)), lerp(0.95, 1.12, smoother(u)), lerp(-2, 0, u)),
                ox=lerp(260, 10, ease_out(u, 2)), oy=lerp(-420, -150, ease_out(u, 2)),
                oscale=lerp(0.55, 1.05, ease_out(u, 2)), oangle=lerp(-38, -14, u), swimness=1.0,
                xray=0.22 + 0.06 * heartbeat(T * 0.9), highlight="all", nerves=0.0, energy=1.0,
                gaze=(-0.4, 0.3), dof=lerp(4, 0, smooth(u * 1.5)))


def hero_hover(tl, d, T):
    u = tl / d
    return dict(world="ocean", depth=0.32,
                cam=(lerp(-70, 60, smoother(u)), lerp(-150, -120, u), lerp(1.08, 1.2, smooth(u)), 0.0),
                ox=0.0, oy=-60 + 12 * math.sin(T * 1.1), oscale=1.25, oangle=4 * math.sin(T * 0.6),
                swimness=1 - smooth(tl / 1.0), xray=0.0, highlight=None, nerves=0.0, energy=1.0,
                gaze=(0.35 * math.sin(T * 0.8), 0.25), dof=0.0)


def xray_branchial(tl, d, T):
    u = tl / d
    return dict(world="ocean", depth=0.36,
                cam=(lerp(10, 0, u), lerp(-170, -215, smooth(u)), lerp(1.4, 1.75, smoother(u)), 0.0),
                ox=0.0, oy=-60 + 8 * math.sin(T * 1.1), oscale=1.25, oangle=0.0, swimness=0.0,
                xray=smooth(tl / 0.8), highlight="branchial", nerves=0.0, energy=0.55,
                gaze=(0, 0.2), dof=1.5, labels=[("gill_l", "GILL", -1, -110, None, 0.15),
                                                ("branch_r", "BRANCHIAL HEART", 1, 70, "x2 - one per gill", 0.35)])


def xray_systemic(tl, d, T):
    u = tl / d
    return dict(world="ocean", depth=0.36,
                cam=(0.0, lerp(-215, -120, smoother(u)), lerp(1.75, 1.45, smooth(u)), 0.0),
                ox=0.0, oy=-60 + 8 * math.sin(T * 1.1), oscale=1.25, oangle=0.0, swimness=0.0,
                xray=1.0, highlight="systemic", nerves=0.0, energy=0.7,
                gaze=(0, 0.2), dof=1.5, labels=[("systemic", "SYSTEMIC HEART", 1, -120, "blood -> whole body", 0.1)])


def blood_compare(tl, d, T):
    return dict(world="micro", scene="blood_compare")


def molecule_hemocyanin(tl, d, T):
    return dict(world="micro", scene="hemocyanin")


def nerve_network(tl, d, T):
    u = tl / d
    reach_t = smooth((tl - 0.6) / 1.4) * (1 - smooth((tl - d + 0.8) / 0.8))
    return dict(world="ocean", depth=0.4,
                cam=(lerp(-40, 40, smoother(u)), lerp(-30, -60, u), lerp(0.95, 1.05, smooth(u)), lerp(-1.5, 1.5, u)),
                ox=0.0, oy=-80 + 10 * math.sin(T * 1.1), oscale=1.05, oangle=3 * math.sin(T * 0.7),
                swimness=0.0, xray=0.55, highlight=None, nerves=smooth(tl / 0.7), energy=1.7,
                gaze=(0.6, 0.5), dof=0.0, reach=reach_t,
                labels=[("brain", "BRAIN", -1, -150, None, 0.1),
                        ("arm", "NERVE CORDS", 1, -330, "about 2/3 of neurons are in the arms", 0.3)])


def outro_wide(tl, d, T):
    u = tl / d
    return dict(world="ocean", depth=lerp(0.35, 0.7, smooth(u)),
                cam=(lerp(0, -60, u), lerp(-80, -420, smoother(u)), lerp(1.0, 0.82, smooth(u)), 0.0),
                ox=lerp(0, -330, ease_out(smooth((tl - 0.3) / d), 2)), oy=lerp(-60, -640, smooth((tl - 0.3) / d)),
                oscale=lerp(1.05, 0.6, smooth(u)), oangle=lerp(0, -40, smooth(u * 2)),
                swimness=smooth(tl / 0.6), xray=0.0, highlight=None, nerves=0.0, energy=1.0,
                gaze=(-0.5, -0.5), dof=0.0)


SHOTS = {f.__name__: f for f in (hook_emerge, hero_hover, xray_branchial, xray_systemic,
                                 blood_compare, molecule_hemocyanin, nerve_network, outro_wide)}
NUMERIC = ("depth", "ox", "oy", "oscale", "oangle", "swimness", "xray", "nerves", "energy", "dof", "reach")


def blend(p0, p1, u):
    out = dict(p1)
    for k in NUMERIC:
        if k in p0 or k in p1:
            out[k] = lerp(p0.get(k, 0.0) or 0.0, p1.get(k, 0.0) or 0.0, u)
    out["cam"] = tuple(lerp(a, b, u) for a, b in zip(p0["cam"], p1["cam"]))
    out["gaze"] = tuple(lerp(a, b, u) for a, b in zip(p0["gaze"], p1["gaze"]))
    if u < 0.5:  # highlight / labels switch half way
        out["highlight"] = p0.get("highlight")
        out["labels"] = p0.get("labels", [])
    return out


class ShortDirector:
    def __init__(self, storyboard, words, W=1080, H=1920, fps=30, seed=1):
        self.sb, self.words = storyboard, words
        self.W, self.H, self.fps = W, H, fps
        self.cam = Camera(W, H)
        self.ocean = Ocean(W, H, seed=seed)
        self.oct = Octopus(seed=0.4)
        self.micro = Micro(W, H)
        self.grade = Grade(W, H)
        self.caps = ui.Captions(words, W, H)
        self.labels = {}
        self.duration = storyboard["duration"]
        self.shots = storyboard["shots"]

    def _shot_at(self, t):
        k = 0
        for i, s in enumerate(self.shots):
            if t >= s["start"]:
                k = i
        return k

    def params(self, k, t):
        s = self.shots[k]
        d = max(0.5, s["end"] - s["start"])
        fn = SHOTS.get(s["event"], hero_hover)
        return fn(clamp(t - s["start"], 0, d + 2), d, t)

    # ------------------------------------------------------------- worlds ---
    def _ocean(self, p, t):
        W, H = self.W, self.H
        s = surface(W, H)
        c = s.getCanvas()
        cx, cy, z, roll = p["cam"]
        self.cam.set(cx, cy, z, roll)
        self.ocean.backdrop(c, self.cam, t, p["depth"])
        if p.get("dof", 0) > 0.3:  # rack focus: defocus the environment behind the subject
            arr = to_array(s)
            arr = cv2.GaussianBlur(arr, (0, 0), p["dof"])
            s = skia.Surface(np.ascontiguousarray(arr))
            c = s.getCanvas()
        c.save()
        self.cam.apply(c)
        reach = None
        if p.get("reach", 0) > 0.01:  # IK: one arm reaches toward a shell on its own
            base = self.oct.arms(t, "hover", 0, None, 1.0, p["energy"])[4][-1]
            target = (150.0, 330.0)
            r = p["reach"]
            reach = (4, (base[0] + (target[0] - base[0]) * r, base[1] + (target[1] - base[1]) * r))
            self._shell(c, (0 + target[0] * p["oscale"], p["oy"] + target[1] * p["oscale"]))
        self.oct.draw(c, t, p["ox"], p["oy"], p["oscale"], p["oangle"], swim=t * 0.85,
                      swimness=p["swimness"], xray=p["xray"], nerves=p["nerves"],
                      highlight=p.get("highlight"), gaze=p["gaze"], energy=p["energy"], reach=reach)
        c.restore()
        self.ocean.foreground(c, self.cam, t, p["depth"])
        return to_array(s)

    def _shell(self, c, pos):
        x, y = pos
        p = skia.Path()
        p.moveTo(x - 40, y + 20); p.cubicTo(x - 40, y - 40, x + 40, y - 40, x + 40, y + 20); p.close()
        c.drawPath(p, skia.Paint(AntiAlias=True, Color=skia.Color(240, 220, 190)))
        for k in range(-3, 4):
            c.drawLine(x, y + 18, x + k * 12, y - 24, skia.Paint(AntiAlias=True, StrokeWidth=2, Color=skia.Color(200, 160, 120)))

    def _micro(self, p, t, k):
        s = surface(self.W, self.H)
        c = s.getCanvas()
        sh = self.shots[k]
        d = max(0.5, sh["end"] - sh["start"])
        tl = clamp(t - sh["start"], 0, d + 1)
        getattr(self.micro, p["scene"])(c, tl, d)
        return to_array(s)

    def _world(self, p, t, k):
        return self._ocean(p, t) if p["world"] == "ocean" else self._micro(p, t, k)

    # -------------------------------------------------------------- frame ---
    def frame(self, t, idx):
        k = self._shot_at(t)
        p = self.params(k, t)
        since = t - self.shots[k]["start"]
        prev = self.params(k - 1, t) if k > 0 else None
        if prev and since < BLEND and prev["world"] == p["world"] == "ocean":
            p = blend(prev, p, smoother(since / BLEND))
            arr = self._world(p, t, k)
        elif prev and since < XFADE and prev["world"] != p["world"]:
            u = smooth(since / XFADE)
            a = self._zoom(self._world(prev, t, k - 1), 1 + 0.5 * u, 6 * u)
            b = self._zoom(self._world(p, t, k), 1.25 - 0.25 * u, 6 * (1 - u))
            arr = cv2.addWeighted(a, 1 - u, b, u, 0)
        else:
            arr = self._world(p, t, k)
        preset = "micro" if p["world"] == "micro" else ("deep" if p.get("depth", 0) > 0.55 else "ocean")
        arr = self.grade.apply(np.ascontiguousarray(arr), idx, preset)
        s = skia.Surface(arr)
        c = s.getCanvas()
        self._graphics(c, p, t, k)
        return arr

    def _zoom(self, arr, z, blur):
        H, W = arr.shape[:2]
        if z != 1:
            M = cv2.getRotationMatrix2D((W / 2, H * 0.42), 0, z)
            arr = cv2.warpAffine(arr, M, (W, H), borderMode=cv2.BORDER_REFLECT)
        if blur > 0.3:
            arr = cv2.GaussianBlur(arr, (0, 0), blur)
        return arr

    def _graphics(self, c, p, t, k):
        sh = self.shots[k]
        since = t - sh["start"]
        d = max(0.5, sh["end"] - sh["start"])
        for (anchor, text, side, dy, sub, delay) in p.get("labels", []) or []:
            key = (k, text)
            lab = self.labels.get(key)
            if lab is None:
                lab = self.labels[key] = ui.Label(text, side, dy, sub=sub)
            prog = clamp((since - delay) / 1.0) * clamp((d + 0.2 - since) / 0.35)
            lab.draw(c, self.oct.anchors.get(anchor), prog, self.W)
        if p.get("world") == "micro" or p.get("xray", 0) > 0.5:
            ui.badge(c, "SIMPLIFIED DIAGRAM", 60, 110, 26, alpha=0.9)
        self.caps.draw(c, t)
        ui.progress_bar(c, self.W, t / self.duration)
        if t > 3:
            ui.watermark(c, self.W, self.H)
