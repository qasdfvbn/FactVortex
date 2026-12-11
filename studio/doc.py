"""Long-form documentary engine (1920x1080): per-chapter narration with chapter cards,
a continuous descent through ocean zones with a live depth meter, rigged animals,
bioluminescence, diagrams, music/ambience/sfx, chapter timestamps and QC.

  python -m studio.doc content/documentaries/01-deep-ocean.json [--seconds 60]
"""
import argparse
import json
import math
import random
import subprocess
import time
from pathlib import Path

import cv2
import numpy as np
import skia

from yt import tts

from . import audio, qc, ui
from .core import Camera, clamp, ease_out, font, glow_paint, mix, rgba, smooth, smoother, surface, to_array
from .creatures import Anglerfish, FishSchool, Jellyfish
from .fx import Grade
from .ocean import Ocean

ROOT = Path(__file__).resolve().parent.parent
W, H, FPS = 1920, 1080, 30
CARD = 2.8          # chapter title card length (s)
GAP = 0.35          # pause between paragraphs (s)

ZONES = [(0, "SUNLIGHT ZONE"), (200, "TWILIGHT ZONE"), (1000, "MIDNIGHT ZONE"),
         (4000, "ABYSSAL ZONE"), (6000, "HADAL ZONE")]
IMPLEMENTED = {"vent", "vent_close", "tubeworms", "trench", "amphipods", "snailfish", "whale_fall",
               "pressure", "pressure_cup", "dragonfish", "vampire_squid", "dumbo", "mapping", "rov",
               "surface_descent", "empty_dark", "descent", "fish_school", "biolum", "biolum_cloud",
               "jelly_and_angler", "angler", "jelly_close", "title", "sunlight_zone", "phytoplankton",
               "marine_snow", "migration", "counterillumination", "ascent", "big_eyes", "red_animals"}


def depth_light(m):
    """0 at surface -> 1 by ~1000 m (log scale), used for water colour / rays."""
    return clamp(math.log10(1 + m) / 3.0)


def zone(m):
    return [n for d, n in ZONES if m >= d][-1]


# ----------------------------------------------------------------- timeline ---
def build_timeline(doc, out: Path, voice, rate):
    """Narrate paragraph by paragraph; returns items, words (global times), chapters, audio."""
    parts, words, items, chapters = [], [], [], []
    t = 0.0
    for ci, ch in enumerate(doc["chapters"]):
        if ci > 0:
            chapters.append({"num": ci, "title": ch["title"], "start": round(t, 2), "end": round(t + CARD, 2)})
            t += CARD
        for pi, par in enumerate(ch["paragraphs"]):
            mp3 = out / "voice" / f"c{ci:02d}_p{pi:02d}.mp3"
            mp3.parent.mkdir(parents=True, exist_ok=True)
            ws, d, eng = tts.synthesize(par["text"], mp3, voice, rate)
            for w in ws:
                words.append({"word": w["word"], "start": w["start"] + t, "end": w["end"] + t})
            items.append({**par, "chapter": ci, "start": round(t, 3), "end": round(t + d + GAP, 3),
                          "speech": round(d, 3), "engine": eng})
            parts.append((mp3, t))
            t += d + GAP
    # place every paragraph at its exact start time (sample-accurate) in one track
    total = t + 1.5
    buf = np.zeros((int(total * 44100) + 44100, 2), np.float32)
    for mp3, start in parts:
        raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(mp3), "-f", "f32le", "-ar", "44100",
                              "-ac", "2", "-"], capture_output=True, check=True).stdout
        x = np.frombuffer(raw, np.float32).reshape(-1, 2)
        s = int(start * 44100)
        buf[s:s + len(x)] += x[: len(buf) - s]
    audio._write(out / "voice.wav", buf)
    for k, it in enumerate(items):  # each visual lasts until the next one starts
        it["end"] = items[k + 1]["start"] if k + 1 < len(items) else round(t + 1.5, 3)
    return items, words, chapters, t + 1.5


# ------------------------------------------------------------------ director ---
class DocDirector:
    def __init__(self, doc, items, words, chapters, duration):
        self.doc, self.items, self.words, self.chapters = doc, items, words, chapters
        self.duration = duration
        self.cam = Camera(W, H)
        self.ocean = Ocean(W, H, seed=11, kelp=False)
        self.grade = Grade(W, H)
        self.caps = ui.Captions(words, W, H, landscape=True)
        self.school = FishSchool(n=34, seed=4, spread=(1100, 320), length=58, color=(190, 210, 225))
        self.near = FishSchool(n=7, seed=14, spread=(1200, 260), length=150, color=(150, 185, 210))
        self.lantern = FishSchool(n=26, seed=6, spread=(1100, 300), length=40, color=(70, 80, 100), photophores=True)
        self.hatchet = FishSchool(n=16, seed=8, spread=(900, 220), length=50, color=(170, 175, 190), counter=True)
        self.jelly = Jellyfish((0, 0), 120, seed=2, color=(170, 140, 255))
        self.jelly2 = Jellyfish((0, 0), 80, seed=3, color=(120, 220, 255))
        self.angler = Anglerfish((0, 0), 230)
        rnd = random.Random(9)
        self.flashes = [(rnd.uniform(-900, 900), rnd.uniform(-480, 480), rnd.uniform(0, 8), rnd.choice(
            [(80, 200, 255), (120, 255, 200), (160, 140, 255)])) for _ in range(40)]
        self.phyto = [(rnd.uniform(-1000, 1000), rnd.uniform(-560, 560), rnd.uniform(0.5, 1.5), rnd.uniform(0, 6.3))
                      for _ in range(90)]
        self.f_big = font("Anton-Regular.ttf", 64)
        self.f_med = font("Anton-Regular.ttf", 34)
        self.f_small = font("Montserrat.ttf", 26)
        self.labels = {}
        self.f_card = font("Anton-Regular.ttf", 110)
        self.f_title = font("Anton-Regular.ttf", 96)

    def _item(self, t):
        k = 0
        for i, it in enumerate(self.items):
            if t >= it["start"]:
                k = i
        return k

    def _depth(self, t):
        k = self._item(t)
        it = self.items[k]
        u = clamp((t - it["start"]) / max(0.5, it["end"] - it["start"]))
        a, b = it["depth"]
        m = a + (b - a) * smoother(u)
        # smooth hand-over between paragraphs that start at different depths
        if k > 0:
            pa, pb = self.items[k - 1]["depth"]
            since = t - it["start"]
            if since < 1.2 and abs(pb - a) > 1:
                m = pb + (m - pb) * smoother(since / 1.2)
        return m

    def frame(self, t, idx):
        k = self._item(t)
        it = self.items[k]
        m = self._depth(t)
        dl = depth_light(m)
        tl = t - it["start"]
        d = max(0.5, it["end"] - it["start"])
        s = surface(W, H)
        c = s.getCanvas()
        # camera: slow drift + gentle push; world y follows depth for particle parallax
        self.cam.set(60 * math.sin(t * 0.07), m * 2.0, 1.0 + 0.05 * smooth(tl / d), 0.6 * math.sin(t * 0.05))
        floor = it["visual"] in ("whale_fall", "vent", "vent_close", "tubeworms", "amphipods", "trench")
        self.ocean.floor_y = self.cam.y + 380
        self.ocean.backdrop(c, self.cam, t, dl, show_floor=False)  # deep-sea modules draw their own floor
        if m < 40:
            self._surface(c, t, m)
        c.save()
        c.translate(W / 2, H / 2)
        getattr(self, "v_" + it["visual"], self.v_generic)(c, t, tl, d, m)
        c.restore()
        self.ocean.foreground(c, self.cam, t, dl, bubbles=m < 60)
        arr = to_array(s)
        # chapter card: blur + dim the picture underneath
        card = next((ch for ch in self.chapters if ch["start"] <= t < ch["end"]), None)
        if card:
            u = (t - card["start"]) / CARD
            amt = min(1, u * 5, (1 - u) * 5)
            arr = cv2.addWeighted(arr, 1 - amt, cv2.GaussianBlur(arr, (0, 0), 12), amt, 0)
        arr = self.grade.apply(np.ascontiguousarray(arr), idx, "deep" if dl > 0.6 else "ocean", bloom=0.45)
        s = skia.Surface(arr)
        c = s.getCanvas()
        if card:
            self._card(c, t, card)
        else:
            self.caps.draw(c, t)
            if it.get("label"):
                self._lower_third(c, it["label"], tl)
        self._depth_meter(c, m, t)
        ui.watermark(c, W, H, landscape=True)
        return arr

    # ---------------------------------------------------------------- UI ---
    def _depth_meter(self, c, m, t):
        x, y0, y1 = W - 170, 150, H - 220
        c.drawLine(x, y0, x, y1, skia.Paint(AntiAlias=True, StrokeWidth=3, Color=rgba(255, 255, 255, 90)))
        scale = lambda d: y0 + (y1 - y0) * math.log10(1 + d) / math.log10(11001)
        for d, name in ZONES + [(11000, "")]:
            yy = scale(d)
            c.drawLine(x - 14, yy, x, yy, skia.Paint(AntiAlias=True, StrokeWidth=3, Color=rgba(255, 255, 255, 140)))
            if name:
                c.drawString(f"{d:,} m", x + 14, yy + 9, self.f_small, skia.Paint(AntiAlias=True, Color=rgba(255, 255, 255, 120)))
        yy = scale(m)
        c.drawCircle(x, yy, 12, glow_paint(rgba(0, 229, 255, 200), 6))
        c.drawCircle(x, yy, 7, skia.Paint(AntiAlias=True, Color=rgba(255, 255, 255)))
        txt = f"{int(round(m)):,} m"
        w = self.f_med.measureText(txt)
        c.drawString(txt, x - w - 26, yy + 12, self.f_med, skia.Paint(AntiAlias=True, Color=rgba(255, 212, 0)))
        z = zone(m)
        wz = self.f_small.measureText(z)
        c.drawString(z, x - wz - 26, yy + 44, self.f_small, skia.Paint(AntiAlias=True, Color=rgba(0, 229, 255)))

    def _lower_third(self, c, text, tl):
        a = clamp((tl - 0.4) / 0.4) * clamp((6.0 - tl) / 0.5)
        if a <= 0:
            return
        w = self.f_med.measureText(text)
        x, y = 70, 80
        c.drawRect(skia.Rect(x, y, x + 8, y + 58), skia.Paint(Color=rgba(255, 212, 0, int(255 * a))))
        c.drawRect(skia.Rect(x + 8, y, x + 8 + (w + 40) * ease_out(a), y + 58), skia.Paint(Color=rgba(8, 8, 32, int(180 * a))))
        c.save(); c.clipRect(skia.Rect(x + 8, y, x + 8 + (w + 40) * ease_out(a), y + 58))
        c.drawString(text, x + 28, y + 42, self.f_med, skia.Paint(AntiAlias=True, Color=rgba(255, 255, 255, int(255 * a))))
        c.restore()

    def _card(self, c, t, card):
        u = (t - card["start"]) / CARD
        a = min(1, u * 5, (1 - u) * 5)
        e = ease_out(min(1, u * 3))
        num = f"CHAPTER {card['num']}"
        w = self.f_small.measureText(num)
        c.drawString(num, W / 2 - w / 2, H * 0.40 - 20 * (1 - e), self.f_small, skia.Paint(AntiAlias=True, Color=rgba(0, 229, 255, int(255 * a))))
        title = card["title"].upper()
        f = self.f_card
        tw = f.measureText(title)
        sc = min(1, W * 0.85 / tw)
        c.save(); c.translate(W / 2 - tw * sc / 2 - 50 * (1 - e), H * 0.55); c.scale(sc, sc)
        c.drawString(title, 0, 0, f, glow_paint(rgba(255, 212, 0, int(140 * a)), 14))
        c.drawString(title, 0, 0, f, skia.Paint(AntiAlias=True, Color=rgba(255, 255, 255, int(255 * a))))
        c.restore()
        lw = W * 0.25 * e
        c.drawRect(skia.Rect(W / 2 - lw / 2, H * 0.60, W / 2 + lw / 2, H * 0.60 + 5), skia.Paint(Color=rgba(123, 47, 247, int(255 * a))))

    # ------------------------------------------------------------ visuals ---
    def _surface(self, c, t, m):
        """Looking up at the sea surface from just below: bright rippling band + Snell's window glow."""
        a = clamp(1 - m / 40)
        top = H * (0.18 - m / 200)
        p = skia.Path()
        p.moveTo(0, -10)
        for i in range(0, W + 41, 40):
            p.lineTo(i, top + 10 * math.sin(i * 0.02 + t * 1.5) + 6 * math.sin(i * 0.05 - t * 2))
        p.lineTo(W, -10); p.close()
        c.drawPath(p, skia.Paint(AntiAlias=True, Shader=skia.GradientShader.MakeLinear(
            [(0, top - 120), (0, top + 20)], [rgba(255, 255, 255, int(200 * a)), rgba(150, 220, 255, int(140 * a))])))
        c.drawCircle(W * 0.5, top - 40, 260, glow_paint(rgba(255, 255, 230, int(120 * a)), 120))

    def v_generic(self, c, t, tl, d, m):
        """Modules not built yet fall back to the open-water descent with zone-typical life."""
        self.v_descent(c, t, tl, d, m)

    def v_descent(self, c, t, tl, d, m):
        if m < 250:
            self.school.draw(c, t, 120, 1, alpha=0.8)
        elif m < 1100:
            self.lantern.draw(c, t, 60, -1, alpha=0.9, glow=1.0)
        self._flashes(c, t, max(0, (m - 300) / 700) * 0.5)

    v_surface_descent = v_descent
    v_ascent = v_descent

    def v_empty_dark(self, c, t, tl, d, m):
        pass  # deliberately empty: only marine snow and darkness

    def v_marine_snow(self, c, t, tl, d, m):
        rnd = random.Random(3)
        for i in range(120):
            x = rnd.uniform(-960, 960) + 8 * math.sin(t + i)
            y = (rnd.uniform(-540, 540) + t * 25 * rnd.uniform(0.5, 1.5)) % 1080 - 540
            c.drawCircle(x, y, rnd.uniform(1.5, 4), skia.Paint(AntiAlias=True, Color=rgba(230, 235, 255, 150)))

    def v_fish_school(self, c, t, tl, d, m):
        if m < 250:
            self.school.draw(c, t, 160, 1, alpha=ease_out(tl / 1.0))
            self.near.draw(c, t, 240, 1, alpha=ease_out(tl / 1.0))
        else:
            self.lantern.draw(c, t, 90, -1, alpha=ease_out(tl / 1.0), glow=1.0)

    def _flashes(self, c, t, amount):
        if amount <= 0:
            return
        for x, y, ph, col in self.flashes:
            v = math.sin(t * 1.3 + ph * 2.1)
            if v > 0.6:
                a = (v - 0.6) / 0.4 * amount
                c.drawCircle(x, y, 26, glow_paint(rgba(*col, int(200 * a)), 18))
                c.drawCircle(x, y, 5, skia.Paint(AntiAlias=True, Color=rgba(255, 255, 255, int(255 * a))))

    def v_biolum(self, c, t, tl, d, m):
        self._flashes(c, t, smooth(tl / 1.0))
        self.jelly2.place((-420.0 + 20 * math.sin(t * 0.3), 60.0))
        self.jelly2.step(t)
        self.jelly2.draw(c, t, alpha=0.9, glow=1.0)

    def v_biolum_cloud(self, c, t, tl, d, m):
        self.v_biolum(c, t, tl, d, m)
        u = clamp((tl - 1.0) / 2.5)
        if u > 0:
            rnd = random.Random(7)
            for i in range(60):
                ang, r = rnd.uniform(0, 6.3), rnd.uniform(0, 1) * 260 * ease_out(u)
                c.drawCircle(250 + math.cos(ang) * r, -40 + math.sin(ang) * r * 0.7, 10 + 10 * u,
                             glow_paint(rgba(90, 210, 255, int(160 * (1 - u * 0.6))), 14))

    def v_jelly_close(self, c, t, tl, d, m):
        self.jelly.size = 170
        self.jelly.place((0.0, 40.0 + 20 * math.sin(t * 0.4)))
        self.jelly.step(t)
        self.jelly.draw(c, t, alpha=1.0, glow=0.8)

    def v_angler(self, c, t, tl, d, m):
        self.angler.pos = np.array([120.0, 40.0])
        rv = smooth((tl - 0.3) / 2.0)
        self.angler.draw(c, t, alpha=1.0, lure=1.0, mouth=0.5 + 0.5 * math.sin(tl * 0.9) if tl > 3 else 0.0, reveal=0.25 + 0.75 * rv)

    def v_jelly_and_angler(self, c, t, tl, d, m):
        self.jelly.size = 120
        self.jelly.place((-430.0, 20.0 + 20 * math.sin(t * 0.4)))
        self.jelly.step(t)
        self.jelly.draw(c, t, alpha=1.0, glow=0.7)
        self.angler.pos = np.array([380.0, 60.0])
        rv = smooth((tl - 1.2) / 1.8)
        if rv > 0:
            self.angler.draw(c, t, alpha=rv, lure=1.0, mouth=0.3 * rv, reveal=rv)

    def v_title(self, c, t, tl, d, m):
        self.v_jelly_close(c, t, tl, d, m)
        a = smooth((tl - 0.4) / 0.8) * clamp((d - tl) / 0.6)
        title = self.doc["title"].upper()
        tw = self.f_title.measureText(title)
        sc = min(1, W * 0.86 / tw)
        c.save(); c.translate(-tw * sc / 2, -260); c.scale(sc, sc)
        c.drawString(title, 0, 0, self.f_title, glow_paint(rgba(0, 229, 255, int(130 * a)), 16))
        c.drawString(title, 0, 0, self.f_title, skia.Paint(AntiAlias=True, Color=rgba(255, 255, 255, int(255 * a))))
        c.restore()

    def v_sunlight_zone(self, c, t, tl, d, m):
        self.school.draw(c, t, 150, 1, alpha=1.0)
        self.near.draw(c, t, 230, 1, alpha=1.0)

    def v_phytoplankton(self, c, t, tl, d, m):
        """Macro view: diatoms (glass-walled chains/discs) and dinoflagellates drifting in light."""
        z = 1 + 0.6 * smooth(tl / d)
        for x, y, s, ph in self.phyto:
            xx, yy = x * z + 25 * math.sin(t * 0.4 + ph), y * z + 20 * math.cos(t * 0.3 + ph)
            r = 9 * s * z
            col = (120, 220, 130) if ph < 3 else (200, 230, 120)
            if ph < 2:  # chain diatom
                for k in range(4):
                    c.drawRoundRect(skia.Rect(xx + k * r * 1.6, yy - r * 0.6, xx + k * r * 1.6 + r * 1.4, yy + r * 0.6), r * 0.4, r * 0.4,
                                    skia.Paint(AntiAlias=True, Color=rgba(*col, 150)))
            else:
                c.drawCircle(xx, yy, r, skia.Paint(AntiAlias=True, Color=rgba(*col, 130)))
                c.drawCircle(xx, yy, r, skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=1.5,
                                                   Color=rgba(230, 255, 230, 180)))
        # oxygen bubbles rising (photosynthesis)
        for i in range(14):
            y = (300 - (t * 60 + i * 70) % 700)
            c.drawCircle(-500 + i * 75, y, 6, skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=2,
                                                         Color=rgba(230, 250, 255, 170)))
        c.drawString("O₂", -505, -380, self.f_med, skia.Paint(AntiAlias=True, Color=rgba(255, 255, 255, 200)))

    def v_migration(self, c, t, tl, d, m):
        rnd = random.Random(12)
        for i in range(160):
            x = rnd.uniform(-900, 900)
            y = (rnd.uniform(-540, 540) - t * 70 * rnd.uniform(0.6, 1.3)) % 1080 - 540
            c.drawOval(skia.Rect(x - 3, y - 9, x + 3, y + 9), skia.Paint(AntiAlias=True, Color=rgba(200, 220, 240, 170)))
        # arrow + day/night tag
        a = smooth(tl / 1.0)
        p = skia.Paint(AntiAlias=True, StrokeWidth=8, Color=rgba(255, 212, 0, int(220 * a)), StrokeCap=skia.Paint.kRound_Cap)
        c.drawLine(-760, 300, -760, -300, p)
        c.drawLine(-760, -300, -790, -250, p); c.drawLine(-760, -300, -730, -250, p)
        c.drawString("NIGHT: UP", -730, -300, self.f_med, skia.Paint(AntiAlias=True, Color=rgba(255, 255, 255, int(230 * a))))

    def v_counterillumination(self, c, t, tl, d, m):
        self.hatchet.draw(c, t, 50, 1, alpha=1.0, glow=1.0)

    def v_big_eyes(self, c, t, tl, d, m):
        self.lantern.draw(c, t, 40, -1, alpha=1.0, glow=1.0)

    def v_red_animals(self, c, t, tl, d, m):
        self.v_jelly_close(c, t, tl, d, m)


from . import deepsea  # noqa: E402
deepsea.attach(DocDirector)


# ------------------------------------------------------------------ main ---
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("doc")
    ap.add_argument("--seconds", type=float)
    ap.add_argument("--voice", default="en-US-AndrewNeural")
    ap.add_argument("--rate", default="-4%")
    ap.add_argument("--upload", action="store_true", help="publish if QC passes and every visual module exists")
    a = ap.parse_args()
    doc = json.loads(Path(a.doc).read_text())
    out = ROOT / "output" / doc["id"]
    out.mkdir(parents=True, exist_ok=True)
    man = {"id": doc["id"], "stages": []}
    T0 = time.time()
    t0 = time.time()
    items, words, chapters, total = build_timeline(doc, out, a.voice, a.rate)
    man["stages"].append({"stage": "narration", "seconds": round(time.time() - t0, 1)})
    man["narration_minutes"] = round(total / 60, 2)
    man["words"] = sum(len(p["text"].split()) for ch in doc["chapters"] for p in ch["paragraphs"])
    sb = {"id": doc["id"], "duration": round(total, 2), "chapters": chapters,
          "shots": [{k: it[k] for k in ("chapter", "start", "end", "text", "visual", "depth")} |
                    {"module": "ready" if it["visual"] in IMPLEMENTED else "fallback:descent",
                     "label": it.get("label")} for it in items]}
    (out / "storyboard.json").write_text(json.dumps(sb, indent=1, ensure_ascii=False))
    # chapter timestamps for the description (YouTube: first at 0:00)
    ts = ["0:00 " + doc["chapters"][0]["title"]] + [
        f"{int(ch['start'] // 60)}:{int(ch['start'] % 60):02d} {ch['title']}" for ch in chapters]
    (out / "chapters.txt").write_text("\n".join(ts) + "\n")
    t0 = time.time()
    sfx = audio.library(out / "sfx")
    audio.score(out / "music.wav", total, seed=7, bpm=60)
    audio.underwater(out / "amb.wav", total, seed=5, depth=0.7)
    ev = [(ch["start"], "whoosh", 0.35) for ch in chapters] + [(ch["start"] + 0.3, "impact", 0.3) for ch in chapters]
    audio.mix(out / "voice.wav", out / "music.wav", out / "amb.wav", sfx, ev, out / "mix.m4a", music_gain=0.28)
    man["stages"].append({"stage": "sound_design", "seconds": round(time.time() - t0, 1)})
    secs = min(total, a.seconds) if a.seconds else total
    d = DocDirector(doc, items, words, chapters, total)
    n = int(secs * FPS)
    name = "sample.mp4" if a.seconds else "video.mp4"
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{W}x{H}",
           "-r", str(FPS), "-i", "-", "-i", str(out / "mix.m4a"), "-t", f"{secs:.3f}", "-c:v", "libx264",
           "-preset", "medium", "-crf", "20", "-maxrate", "10M", "-bufsize", "20M", "-pix_fmt", "yuv420p", "-c:a", "copy", "-movflags", "+faststart",
           str(out / name)]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    t0 = time.time()
    for i in range(n):
        p.stdin.write(d.frame(i / FPS, i).tobytes())
        if i % (FPS * 10) == 0:
            print(f"[render] {i / FPS:.0f}s/{secs:.0f}s ({(time.time() - t0) / max(1, i):.3f} s/frame)", flush=True)
    p.stdin.close()
    if p.wait():
        raise SystemExit("ffmpeg failed")
    man["stages"].append({"stage": "render+encode", "seconds": round(time.time() - t0, 1)})
    man["sec_per_frame"] = round((time.time() - t0) / max(1, n), 3)
    ok, rep = qc.check(out / name, (W, H), (480, 600) if not a.seconds else (1, 999), FPS, words=[w for w in words if w["end"] < secs], out_dir=out)
    man["qc"] = rep["summary"]
    man["total_seconds"] = round(time.time() - T0, 1)
    man["modules_missing"] = sorted({s["visual"] for s in sb["shots"] if s["module"] != "ready"})
    (out / "manifest.json").write_text(json.dumps(man, indent=1))
    # thumbnail from the most striking moment (first chapter after the title)
    from PIL import Image
    from yt import brand
    k = next((i for i, it in enumerate(items) if it["visual"] in ("angler", "jelly_and_angler")), 0)
    tt = items[k]["start"] + 3.5
    fr = d.frame(tt, 0)
    im = Image.fromarray(fr[..., :3]).resize((1280, 720)).convert("RGBA")
    f = brand.font("anton", 130)
    for i, wd in enumerate(doc.get("thumbnail_text", [])[:2]):
        brand.text_with_glow(im, (60, 190 + i * 150), wd, f, (255, 212, 0) if i else (255, 255, 255),
                             glow=(0, 229, 255), anchor="lm", blur=18, stroke=8, stroke_fill=(8, 8, 32))
    im.convert("RGB").save(out / "thumbnail.png")
    desc = (doc["description"] + "\n\nChapters:\n" + (out / "chapters.txt").read_text() +
            "\nSources:\n" + "\n".join(doc["sources"]) + "\n\nFact Vortex: science documentaries and daily facts.")
    meta = {"title": doc["title"], "description": desc[:5000], "tags": doc["tags"]}
    (out / "meta.json").write_text(json.dumps(meta, indent=1, ensure_ascii=False))
    if a.upload:
        if a.seconds:
            raise SystemExit("refusing to upload a partial render")
        if not ok:
            raise SystemExit(f"QC failed, not uploading: {rep['summary']}")
        if man["modules_missing"]:
            raise SystemExit(f"visual modules missing, not uploading: {man['modules_missing']}")
        from yt.upload import upload
        upload(out / name, meta, out / "thumbnail.png")
        done = ROOT / "content" / "done"
        done.mkdir(exist_ok=True)
        (done / Path(a.doc).name).write_text(Path(a.doc).read_text())
    print(json.dumps({"qc": rep["summary"], "minutes": man["narration_minutes"], "total_s": man["total_seconds"]}))


if __name__ == "__main__":
    main()
