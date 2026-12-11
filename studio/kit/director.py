"""KitDirector: renders a kit storyboard (one scene spec per shot) into graded frames with
camera moves, motivated transitions, kinetic callouts, labels and karaoke captions."""
import math

import cv2
import numpy as np
import skia

from .. import ui
from ..core import clamp, ease_out, font, glow_paint, rgba, smooth, smoother, surface, to_array
from ..fx import Grade
from . import load_all
from .base import Ctx

TR = 0.45  # transition length (s)


def cam_move(spec, u, T, seed):
    """Camera (x, y, zoom, roll) for a named move at shot progress u."""
    mv = spec.get("cam", "push")
    z0 = spec.get("zoom", 1.0)
    x0, y0 = spec.get("focus", [0, 0])
    e = smoother(clamp(u))
    x, y, z, r = x0, y0, z0, 0.0
    if mv == "push":
        z = z0 * (1 + 0.13 * e)
    elif mv == "pull":
        z = z0 * (1.16 - 0.14 * e)
    elif mv == "pan_l":
        x = x0 + 90 - 180 * e
        z = z0 * 1.06
    elif mv == "pan_r":
        x = x0 - 90 + 180 * e
        z = z0 * 1.06
    elif mv == "rise":
        y = y0 + 140 - 220 * e
        z = z0 * 1.04
    elif mv == "fall":
        y = y0 - 140 + 220 * e
        z = z0 * 1.04
    elif mv == "orbit":
        r = -3 + 6 * e
        z = z0 * (1.02 + 0.08 * e)
    elif mv == "crash":  # fast push then settle (for punchlines)
        z = z0 * (1 + 0.22 * ease_out(clamp(u * 3), 3) - 0.06 * smooth(u))
    elif mv == "static":
        z = z0
    # subtle handheld drift keeps every frame alive
    x += 4 * math.sin(T * 0.7 + seed) + 2 * math.sin(T * 1.9 + seed * 2)
    y += 3 * math.sin(T * 0.53 + seed * 3)
    if spec.get("shake"):
        k = spec["shake"] * max(0, 1 - u * 3)
        x += k * 14 * math.sin(T * 47)
        y += k * 10 * math.sin(T * 39 + 1)
    return x, y, z, r


class KitDirector:
    def __init__(self, storyboard, words, W=1080, H=1920, fps=30):
        self.scenes = load_all()
        self.sb, self.words, self.W, self.H, self.fps = storyboard, words, W, H, fps
        self.shots = storyboard["shots"]
        self.duration = storyboard["duration"]
        self.grade = Grade(W, H)
        self.caps = ui.Captions(words, W, H)
        self.labels = {}
        self.fc1 = font("Anton-Regular.ttf", 122)
        self.fc2 = font("Anton-Regular.ttf", 100)
        for s in self.shots:
            if s["spec"]["scene"] not in self.scenes:
                raise KeyError(f"unknown scene {s['spec']['scene']}")

    def _shot_at(self, t):
        k = 0
        for i, s in enumerate(self.shots):
            if t >= s["start"]:
                k = i
        return k

    def render_shot(self, k, t):
        sh = self.shots[k]
        spec = sh["spec"]
        d = max(0.5, sh["end"] - sh["start"])
        tl = t - sh["start"] + spec.get("t0", 0.0)
        cam = cam_move(spec, (t - sh["start"]) / d, t, k)
        s = surface(self.W, self.H)
        c = s.getCanvas()
        ctx = Ctx(c, tl, d, t, spec.get("args", {}), seed=k + 1, cam=cam, W=self.W, H=self.H)
        self.scenes[spec["scene"]](ctx)
        return to_array(s), ctx.anchors

    @staticmethod
    def _zoom(a, z, blur, dx=0):
        H, W = a.shape[:2]
        if z != 1 or dx:
            M = cv2.getRotationMatrix2D((W / 2, H * 0.45), 0, z)
            M[0, 2] += dx
            a = cv2.warpAffine(a, M, (W, H), borderMode=cv2.BORDER_REFLECT)
        if blur > 0.3:
            a = cv2.GaussianBlur(a, (0, 0), blur)
        return a

    def frame(self, t, idx):
        k = self._shot_at(t)
        since = t - self.shots[k]["start"]
        arr, anchors = self.render_shot(k, t)
        tr = self.shots[k]["spec"].get("tr", "dissolve")
        if k > 0 and since < TR and tr != "cut":
            u = smooth(since / TR)
            prev, _ = self.render_shot(k - 1, t)
            if tr == "zoom":
                a = self._zoom(prev, 1 + 0.6 * u, 8 * u)
                b = self._zoom(arr, 1.3 - 0.3 * u, 8 * (1 - u))
            elif tr == "whip":
                a = self._zoom(prev, 1.0, 0, dx=-self.W * 0.6 * u)
                b = self._zoom(arr, 1.0, 0, dx=self.W * 0.6 * (1 - u))
                k_ = int(1 + 40 * math.sin(math.pi * u))
                a = cv2.blur(a, (k_, 1)); b = cv2.blur(b, (k_, 1))
            else:  # dissolve with a gentle push
                a = self._zoom(prev, 1 + 0.05 * u, 0)
                b = self._zoom(arr, 1.04 - 0.04 * u, 0)
            arr = cv2.addWeighted(a, 1 - u, b, u, 0)
        preset = self.shots[k]["spec"].get("grade", "neutral")
        arr = self.grade.apply(np.ascontiguousarray(arr), idx, preset)
        s = skia.Surface(arr)
        self._graphics(s.getCanvas(), t, k, anchors)
        return arr

    def _callout(self, c, lines, since, d):
        if not lines:
            return
        a_in = ease_out(clamp((since - 0.12) / 0.35), 3)
        a_out = clamp((d + 0.15 - since) / 0.3)
        a = a_in * a_out
        if a <= 0:
            return
        y = 330
        for i, (ln, f, col) in enumerate(zip(lines[:2], (self.fc1, self.fc2), ((255, 255, 255), (255, 212, 0)))):
            w = f.measureText(ln)
            sc = min(1.0, (self.W - 120) / w) * (0.7 + 0.3 * ease_out(clamp((since - 0.12 - i * 0.12) / 0.3), 2))
            c.save()
            c.translate(self.W / 2, y + i * 118)
            c.scale(sc, sc)
            blob = skia.TextBlob(ln, f)
            c.drawTextBlob(blob, -w / 2, 0, glow_paint(rgba(0, 0, 0, int(200 * a)), 14))
            stroke = skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=14,
                                Color=rgba(8, 8, 32, int(235 * a)), StrokeJoin=skia.Paint.kRound_Join)
            c.drawTextBlob(blob, -w / 2, 0, stroke)
            c.drawTextBlob(blob, -w / 2, 0, skia.Paint(AntiAlias=True, Color=rgba(*col, int(255 * a))))
            c.restore()

    def _graphics(self, c, t, k, anchors):
        sh = self.shots[k]
        spec = sh["spec"]
        since = t - sh["start"]
        d = max(0.5, sh["end"] - sh["start"])
        # the hook: the first shot's callout is fully on screen from the very first frame
        self._callout(c, spec.get("callout"), since + (0.8 if k == 0 else 0.0), d + (0.8 if k == 0 else 0.0))
        for j, lab in enumerate(spec.get("labels", [])):
            key = (k, j)
            L = self.labels.get(key)
            if L is None:
                L = self.labels[key] = ui.Label(lab["text"], lab.get("side", 1), lab.get("dy", -60), sub=lab.get("sub"))
            at = lab["at"]
            pos = anchors.get(at) if isinstance(at, str) else (self.W / 2 + at[0], self.H / 2 + at[1])
            prog = clamp((since - lab.get("delay", 0.3)) / 1.0) * clamp((d + 0.2 - since) / 0.35)
            L.draw(c, pos, prog, self.W)
        if spec.get("badge"):
            ui.badge(c, spec["badge"], 60, 110, 26, alpha=0.9)
        self.caps.draw(c, t)
        ui.progress_bar(c, self.W, t / self.duration)
        if t > 3:
            ui.watermark(c, self.W, self.H)
