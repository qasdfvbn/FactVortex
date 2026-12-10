"""Render a vertical Short from a script JSON + narration with word timings.

Visual layers per frame:
  space gradient + stars  →  slowly rotating vortex  →  beat keyword card
  →  karaoke captions (current word in yellow)  →  progress bar + watermark
Frames are piped as raw RGB into ffmpeg; audio is mixed separately.
"""
import json
import math
import random
import subprocess
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter

from . import brand
from .brand import CYAN, VIOLET, WHITE, YELLOW, NIGHT


def _hex(c):
    c = c.lstrip("#")
    return tuple(int(c[i:i + 2], 16) for i in (0, 2, 4))


# ---------------------------------------------------------------- timing ----
def map_beats(beats, words):
    """Give every beat a [start, end] using the TTS word timings."""
    def norm(s):
        return "".join(ch for ch in s.lower() if ch.isalnum())

    flat = [norm(w["word"]) for w in words]
    i = 0
    spans = []
    for b in beats:
        toks = [norm(t) for t in b["text"].split() if norm(t)]
        start_i = i
        for tok in toks:
            # advance to the next matching word (tolerates TTS tokenisation)
            j = i
            while j < len(flat) and not (flat[j] and (flat[j] in tok or tok in flat[j])):
                j += 1
            if j < len(flat):
                i = j + 1
        end_i = max(start_i, i - 1)
        spans.append((start_i, min(end_i, len(words) - 1)))
    out = []
    for k, (a, b) in enumerate(spans):
        start = words[a]["start"] if k else 0.0
        out.append({"start": start, "first": a, "last": b})
    return out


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


# --------------------------------------------------------------- drawing ----
class Renderer:
    def __init__(self, cfg, script, words, duration, palette_idx=0):
        self.W, self.H, self.fps = cfg["width"], cfg["height"], cfg["fps"]
        self.script, self.words, self.duration = script, words, duration
        pal = cfg["palettes"][palette_idx % len(cfg["palettes"])]
        self.bg = self._background(_hex(pal[1]), _hex(pal[0]))
        # The vortex has 4-fold symmetry: cache one 90° turn at half resolution.
        half = brand.vortex_layer((1300, 1300), radius=620, dot=12).resize((650, 650),
                                                                          Image.LANCZOS)
        self.vortex_frames = [half.rotate(-a, resample=Image.BICUBIC) for a in range(0, 90, 2)]
        self._kw_cache = {}
        self.beats = map_beats(script["beats"], words)
        self.chunks = caption_chunks(words)
        self.f_cap = brand.font("anton", 118)  # static font: strokes render cleanly
        self.f_key = brand.font("anton", 210)
        self.f_small = brand.font("montserrat", 34, "Bold")
        self.f_mark = brand.font("anton", 40)
        rnd = random.Random(script.get("id", "x"))
        self.particles = [(rnd.uniform(0, self.W), rnd.uniform(0, self.H),
                           rnd.uniform(1, 3.5), rnd.uniform(10, 45)) for _ in range(90)]

    def _background(self, inner, outer):
        return brand.radial_background(self.W, self.H, inner=inner, outer=outer,
                                       center=(self.W / 2, self.H * 0.42)).convert("RGBA")

    def _beat_at(self, t):
        cur = 0
        for k, b in enumerate(self.beats):
            if t >= b["start"]:
                cur = k
        return cur

    def _word_at(self, t):
        cur = -1
        for k, w in enumerate(self.words):
            if t >= w["start"]:
                cur = k
        return cur

    def frame(self, t):
        W, H = self.W, self.H
        img = self.bg.copy()
        d = ImageDraw.Draw(img)
        # drifting particles
        for x, y, r, v in self.particles:
            yy = (y - v * t) % H
            d.ellipse([x - r, yy - r, x + r, yy + r], fill=(255, 255, 255, 120))
        # rotating vortex, gently breathing
        k = self._beat_at(t)
        beat = self.beats[k]
        since = t - beat["start"]
        scale = 1.0 + 0.04 * math.sin(t * 1.3)
        vx = self.vortex_frames[int(t * 22 / 2) % len(self.vortex_frames)]
        s = int(1300 * scale)
        vx = vx.resize((s, s), Image.BILINEAR)
        img.alpha_composite(vx, (W // 2 - s // 2, int(H * 0.40) - s // 2))

        # keyword card (pops in at each beat)
        kw = self.script["beats"][k].get("keyword", "")
        if kw:
            pop = min(1.0, since / 0.25)
            ease = 1 - (1 - pop) ** 3
            size = int(210 * (0.6 + 0.4 * ease))
            f = self.f_key.font_variant(size=size)
            # fit width
            while d.textlength(kw, font=f) > W * 0.86 and size > 80:
                size -= 8
                f = self.f_key.font_variant(size=size)
            col = YELLOW if k % 2 == 0 else CYAN
            key = (kw, size, col)
            sprite = self._kw_cache.get(key)
            if sprite is None:
                sw = int(d.textlength(kw, font=f)) + 160
                sh = int(size * 1.5) + 160
                sprite = Image.new("RGBA", (sw, sh), (0, 0, 0, 0))
                brand.text_with_glow(sprite, (sw / 2, sh / 2), kw, f, col, blur=20,
                                     stroke=6, stroke_fill=NIGHT)
                self._kw_cache[key] = sprite
            img.alpha_composite(sprite, (int(W / 2 - sprite.width / 2),
                                         int(H * 0.40 - sprite.height / 2)))

        # captions (karaoke)
        wi = self._word_at(t)
        chunk = next((c for c in self.chunks if wi in c), None)
        if chunk is not None:
            parts = [self.words[i]["word"].upper() for i in chunk]
            space = d.textlength(" ", font=self.f_cap)
            widths = [d.textlength(p, font=self.f_cap) for p in parts]
            total = sum(widths) + space * (len(parts) - 1)
            fcap = self.f_cap
            if total > W * 0.9:
                fcap = self.f_cap.font_variant(size=int(118 * W * 0.9 / total))
                widths = [d.textlength(p, font=fcap) for p in parts]
                space = d.textlength(" ", font=fcap)
                total = sum(widths) + space * (len(parts) - 1)
            x = W / 2 - total / 2
            y = H * 0.70
            for i, p, w in zip(chunk, parts, widths):
                active = i == wi
                fill = YELLOW if active else WHITE
                d.text((x, y), p, font=fcap, fill=fill, anchor="lm",
                       stroke_width=9, stroke_fill=(0, 0, 0))
                x += w + space

        # progress bar + watermark
        p = min(1.0, t / self.duration)
        d.rounded_rectangle([60, 70, W - 60, 82], radius=6, fill=(255, 255, 255, 50))
        d.rounded_rectangle([60, 70, 60 + (W - 120) * p, 82], radius=6, fill=CYAN + (255,))
        d.text((W / 2, H - 170), "FACT VORTEX", font=self.f_mark, fill=(255, 255, 255, 150),
               anchor="mm")
        return img.convert("RGB")


def render_video(cfg, script, words, duration, audio_path: Path, out_path: Path,
                 palette_idx=0):
    r = Renderer(cfg, script, words, duration, palette_idx)
    W, H, fps = r.W, r.H, r.fps
    n = int(math.ceil((duration + 0.6) * fps))
    cmd = ["ffmpeg", "-y", "-loglevel", "error",
           "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(fps), "-i", "-",
           "-i", str(audio_path), "-af", "apad",
           "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-pix_fmt", "yuv420p",
           "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart",
           str(out_path)]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for i in range(n):
        proc.stdin.write(r.frame(i / fps).tobytes())
    proc.stdin.close()
    if proc.wait() != 0:
        raise RuntimeError("ffmpeg failed")
    return r


def mix_audio(voice: Path, bed: Path, sfx_dir: Path, beat_starts, out: Path, bed_gain=0.12):
    """voice + music bed + whoosh on every beat change, loudness-normalised to -14 LUFS."""
    inputs = ["-i", str(voice), "-i", str(bed)]
    filters = ["[1:a]volume=%.3f[bed]" % bed_gain]
    labels = ["[0:a]", "[bed]"]
    for k, s in enumerate(beat_starts[1:], start=2):
        inputs += ["-i", str(sfx_dir / "whoosh.wav")]
        ms = max(0, int((s - 0.2) * 1000))
        filters.append(f"[{k}:a]adelay={ms}|{ms},volume=0.5[s{k}]")
        labels.append(f"[s{k}]")
    filters.append("".join(labels) + f"amix=inputs={len(labels)}:duration=first:normalize=0,"
                   "loudnorm=I=-14:TP=-1.5:LRA=11[out]")
    cmd = ["ffmpeg", "-y", "-loglevel", "error", *inputs,
           "-filter_complex", ";".join(filters), "-map", "[out]", "-ar", "44100", str(out)]
    subprocess.run(cmd, check=True)
