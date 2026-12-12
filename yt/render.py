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
    """Give every beat a start time, aligning TTS words to beat text by characters."""
    def norm(x):
        return "".join(ch for ch in x.lower() if ch.isalnum())

    full, bounds = "", []
    for b in beats:
        bounds.append(len(full))
        full += norm(b["text"])
    # character offset of each spoken word inside the full normalised script
    offs, cur = [], 0
    for w in words:
        t = norm(w["word"])
        pos = full.find(t, cur) if t else -1
        if pos == -1 or pos - cur > 40:  # TTS spelled it differently: keep moving
            pos = cur
        offs.append(pos)
        cur = pos + len(t)
    out = []
    for k, start_char in enumerate(bounds):
        idx = next((i for i, o in enumerate(offs) if o >= start_char), len(words) - 1)
        out.append({"start": 0.0 if k == 0 else words[idx]["start"], "first": idx})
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


_VIG = {}


def _vignette(h, w):
    if (h, w) not in _VIG:
        import numpy as np
        yy, xx = np.mgrid[0:h, 0:w]
        r = ((xx - w / 2) / (w / 2)) ** 2 + ((yy - h * 0.45) / (h / 2)) ** 2
        _VIG[(h, w)] = (1 - 0.28 * np.clip(r - 0.35, 0, 1))[..., None].astype("float32")
    return _VIG[(h, w)]


def shot_levels(img):
    """Per-shot colour correction, measured once per shot (no flicker): black/white points per
    channel from robust percentiles, pulled only half way so the look stays natural."""
    import numpy as np
    a = np.asarray(img.convert("RGB").resize((160, 284))).reshape(-1, 3).astype(np.float32) / 255.0
    lo = np.percentile(a, 1.0, axis=0)
    hi = np.percentile(a, 99.3, axis=0)
    lo = np.minimum(lo, 0.25) * 0.5
    hi = 1 - (1 - np.maximum(hi, 0.6)) * 0.5
    return lo.astype(np.float32), hi.astype(np.float32)


def grade_photo(img, levels=None):
    """Filmic look for real footage: per-shot levels (colour correction), soft S-curve, a touch more
    saturation, cool shadows / warm highlights (subtle split toning) and a vignette."""
    import numpy as np
    a = np.asarray(img).astype(np.float32) / 255.0
    if levels is not None:
        lo, hi = levels
        a = (a - lo) / np.maximum(1e-3, hi - lo)
        np.clip(a, 0, 1, out=a)
    a = a * a * (3 - 2 * a) * 0.35 + a * 0.65           # soft S-curve
    lum = a.mean(2, keepdims=True)
    a = lum + (a - lum) * 1.08                          # +8% saturation
    sh = np.clip(0.5 - lum, 0, 0.5) * 0.06              # shadows: a hint of teal
    hl = np.clip(lum - 0.5, 0, 0.5) * 0.05              # highlights: a hint of warmth
    a[..., 0] += hl[..., 0] - sh[..., 0] * 0.6
    a[..., 2] += sh[..., 0] - hl[..., 0] * 0.6
    a *= _vignette(*a.shape[:2])
    return Image.fromarray((np.clip(a, 0, 1) * 255).astype("uint8"))


# --------------------------------------------------------------- drawing ----
class VideoShot:
    """Real video clip for one shot, decoded sequentially and graded like the photos.

    Portrait framing follows the tracked subject: the sidecar (written by realmedia.shot_meta)
    carries a crop path [[t, x_frac], ...] sampled over the clip, and every frame is cut at the
    interpolated position, so a running animal stays inside the 9:16 frame. Clips without a clear
    subject show the whole frame over a blurred copy (fit). High-frame-rate clips play in slow motion.
    """

    def __init__(self, path, W, H, fps):
        import json as _json
        self.path, self.W, self.H, self.fps = str(path), W, H, fps
        try:
            meta = _json.loads(Path(self.path + ".json").read_text())
        except Exception:
            meta = {}
        cx = meta.get("cx")
        self.cx = float(cx) if cx is not None else 0.5 - W / H * 9 / 32
        self.start = float(meta.get("start", 0.0))
        self.fit = bool(meta.get("fit", False))
        self.speed = float(meta.get("speed", 1.0)) or 1.0
        self.track = meta.get("track") if not self.fit else None
        self.aspect = float(meta.get("aspect") or 0)
        self.proc, self.n, self.img = None, -1, None
        self.x0, self.rw = 0, W
        self.levels = None

    def _x_at(self, ts):
        """Left edge (fraction of the width) of the crop at source time ts (seconds after start)."""
        tr = self.track
        if not tr:
            return self.cx
        if ts <= tr[0][0]:
            return tr[0][1]
        for (t0, x0), (t1, x1) in zip(tr, tr[1:]):
            if ts <= t1:
                u = (ts - t0) / max(1e-6, t1 - t0)
                u = u * u * (3 - 2 * u)
                return x0 + (x1 - x0) * u
        return tr[-1][1]

    def _open(self):
        W, H = self.W, self.H
        slow = f"setpts=PTS/{self.speed:.3f}," if self.speed < 0.999 else ""
        if self.fit:   # whole frame, slightly enlarged, over a blurred full-bleed copy of itself
            vf = (f"{slow}split[a][b];[a]scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},"
                  f"boxblur=24:2,eq=brightness=-0.08[bg];[b]scale={int(W * 1.18)}:-2:flags=lanczos,"
                  f"crop='min(iw,{W})':ih[fg];[bg][fg]overlay=(W-w)/2:(H-h)/2-{H // 20},fps={self.fps}")
        elif self.track and self.aspect:
            sw = max(W, int(round(self.aspect * H / 2)) * 2)        # source width once scaled to H
            xs = [x for _, x in self.track]
            self.x0 = max(0, min(sw - W, int(min(xs) * sw)))
            self.rw = min(sw - self.x0, int(max(xs) * sw) - self.x0 + W)
            self.rw = max(W, self.rw - self.rw % 2)
            self.sw = sw
            vf = f"{slow}scale={sw}:{H}:flags=lanczos,crop={self.rw}:{H}:{self.x0}:0,fps={self.fps}"
        else:
            self.track = None
            vf = (f"{slow}scale={W}:{H}:force_original_aspect_ratio=increase:flags=lanczos,"
                  f"crop={W}:{H}:'max(0,min(iw-{W},iw*{self.cx:.4f}))':0,fps={self.fps}")
        self.proc = subprocess.Popen(["ffmpeg", "-v", "error", "-stream_loop", "-1", "-ss", f"{self.start:.2f}",
                                      "-i", self.path, "-vf", vf, "-an", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
                                     stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)

    def at(self, t_local):
        want = max(0, int(round(t_local * self.fps)))
        if self.proc is None:
            self._open()
        fw = self.rw if self.track else self.W
        while self.n < want:
            buf = self.proc.stdout.read(fw * self.H * 3)
            if len(buf) < fw * self.H * 3:
                break
            self.n += 1
            if self.n >= want:
                im = Image.frombytes("RGB", (fw, self.H), buf)
                if self.track:
                    x = int(round(self._x_at(self.n / self.fps * self.speed) * self.sw)) - self.x0
                    x = max(0, min(fw - self.W, x))
                    im = im.crop((x, 0, x + self.W, self.H))
                if self.levels is None:
                    self.levels = shot_levels(im)
                self.img = grade_photo(im, self.levels)
        if self.img is None:
            self.img = Image.new("RGB", (self.W, self.H))
        return self.img.convert("RGBA")

    def close(self):
        if self.proc:
            self.proc.kill()
            self.proc = None


class Renderer:
    def __init__(self, cfg, script, words, duration, palette_idx=0, scenes=None):
        self.W, self.H, self.fps = cfg["width"], cfg["height"], cfg["fps"]
        self.script, self.words, self.duration = script, words, duration
        pal = cfg["palettes"][palette_idx % len(cfg["palettes"])]
        self.bg = self._background(_hex(pal[1]), _hex(pal[0]))
        # The vortex has 4-fold symmetry: cache one 90° turn at half resolution.
        half = brand.vortex_layer((1300, 1300), radius=620, dot=12).resize((650, 650),
                                                                          Image.LANCZOS)
        self.vortex_frames = [half.rotate(-a, resample=Image.BICUBIC) for a in range(0, 90, 2)]
        self._kw_cache = {}
        self._first = None
        self._imp = {}
        self.beats = map_beats(script["beats"], words)
        ends = [b["start"] for b in self.beats[1:]] + [duration + 0.6]
        for b, e in zip(self.beats, ends):
            b["end"] = e
        # scene images (one or more shots per beat), pre-scaled with 20% margin for the Ken Burns move
        self.photo = bool(script.get("_real_media"))
        self.scenes = []
        for item in (scenes or [None] * len(self.beats)):
            paths = item if isinstance(item, (list, tuple)) else [item]
            imgs = [im for im in (self._load_scene(p) for p in paths if p) if im is not None]
            self.scenes.append(imgs or None)
        self.has_scenes = any(self.scenes)
        shade = Image.new("L", (1, self.H))
        for y in range(self.H):
            u = y / self.H
            a = 0 if u < 0.5 else int(215 * ((u - 0.5) / 0.5) ** 1.3)
            a = max(a, int(120 * max(0, 0.16 - u) / 0.16))
            shade.putpixel((0, y), a)
        self.shade = Image.new("RGBA", (self.W, self.H), (0, 0, 0, 0))
        self.shade.putalpha(shade.resize((self.W, self.H)))
        self.chunks = caption_chunks(words)
        self.f_cap = brand.font("anton", 118)  # static font: strokes render cleanly
        self.f_key = brand.font("anton", 210)
        self.f_small = brand.font("montserrat", 34, "Bold")
        self.f_mark = brand.font("anton", 40)
        rnd = random.Random(script.get("id", "x"))
        self.particles = [(rnd.uniform(0, self.W), rnd.uniform(0, self.H),
                           rnd.uniform(1, 3.5), rnd.uniform(10, 45)) for _ in range(90)]

    def _load_scene(self, path):
        if str(path).endswith(".mp4"):
            return VideoShot(path, self.W, self.H, self.fps)
        try:
            src = Image.open(path).convert("RGB")
        except Exception:
            return None
        bw, bh = int(self.W * 1.2), int(self.H * 1.2)
        sc = max(bw / src.width, bh / src.height)
        src = src.resize((int(src.width * sc) + 1, int(src.height * sc) + 1), Image.LANCZOS)
        l, t = (src.width - bw) // 2, (src.height - bh) // 2
        img = src.crop((l, t, l + bw, t + bh))
        if self.photo:
            img = grade_photo(img, shot_levels(img))
        return img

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

    def _shot(self, k, t):
        """(beat k shot index, shot start, shot end) at time t."""
        b = self.beats[k]
        n = len(self.scenes[k])
        span = (b["end"] - b["start"]) / n
        j = min(n - 1, max(0, int((t - b["start"]) / max(0.01, span))))
        return j, b["start"] + j * span, b["start"] + (j + 1) * span

    def _scene_frame(self, k, t, j=None):
        """Ken Burns move inside the shot: alternate zoom-in / zoom-out and pan direction."""
        if j is None:
            j, s0, s1 = self._shot(k, t)
        else:
            b = self.beats[k]
            span = (b["end"] - b["start"]) / len(self.scenes[k])
            s0, s1 = b["start"] + j * span, b["start"] + (j + 1) * span
        u = min(1.0, max(0.0, (t - s0) / max(0.5, s1 - s0)))
        u = u * u * (3 - 2 * u)  # smoothstep
        idx = k * 2 + j
        zin = idx % 2 == 0
        amp = 0.12 if self.photo else 0.16
        s = 1.0 + amp * ((1 - u) if zin else u)  # crop factor 1+amp -> 1.0 (zoom in)
        src = self.scenes[k][j]
        if isinstance(src, VideoShot):    # real moving footage: no Ken Burns, the camera moves itself
            return src.at(t - s0)
        cw, ch = src.width / 1.2 * s, src.height / 1.2 * s
        dx = (src.width - cw) * (0.5 + (0.35 if idx % 4 < 2 else -0.35) * (u - 0.5))
        dy = (src.height - ch) * (0.5 + 0.25 * (0.5 - u))
        return src.resize((self.W, self.H), Image.BILINEAR,
                          box=(dx, dy, dx + cw, dy + ch)).convert("RGBA")

    def frame(self, t):
        W, H = self.W, self.H
        k0 = self._beat_at(t)
        if self.has_scenes and self.scenes[k0] is not None:
            for old in self.scenes[:max(0, k0 - 1)]:      # free finished clip decoders
                for sc in old or []:
                    if isinstance(sc, VideoShot):
                        sc.close()
            j, s0, _ = self._shot(k0, t)
            img = self._scene_frame(k0, t, j)
            since0 = t - s0
            if self.photo:
                img = self._cinematic(img, k0, j, t, since0)
            else:
                fade = 0.3
                prev = None
                if since0 < fade:
                    if j > 0:
                        prev = self._scene_frame(k0, t, j - 1)
                    elif k0 > 0 and self.scenes[k0 - 1] is not None:
                        prev = self._scene_frame(k0 - 1, t, len(self.scenes[k0 - 1]) - 1)
                if prev is not None:
                    img = Image.blend(prev, img, since0 / fade)
            img.alpha_composite(self.shade)
            if not self.photo and k0 > 0 and j == 0 and since0 < 0.12:  # quick flash on the cut
                img = Image.blend(img, Image.new("RGBA", (W, H), (255, 255, 255, 255)),
                                  0.35 * (1 - since0 / 0.12))
            d = ImageDraw.Draw(img)
            return self._overlay(img, d, t, scene_mode=True)
        img = self.bg.copy()
        d = ImageDraw.Draw(img)
        # drifting particles
        for x, y, r, v in self.particles:
            yy = (y - v * t) % H
            d.ellipse([x - r, yy - r, x + r, yy + r], fill=(255, 255, 255, 120))
        # rotating vortex, gently breathing
        k = self._beat_at(t)
        scale = 1.0 + 0.04 * math.sin(t * 1.3)
        vx = self.vortex_frames[int(t * 22 / 2) % len(self.vortex_frames)]
        s = int(1300 * scale)
        vx = vx.resize((s, s), Image.BILINEAR)
        img.alpha_composite(vx, (W // 2 - s // 2, int(H * 0.40) - s // 2))
        return self._overlay(img, d, t, scene_mode=False)

    def _important(self, i):
        """Words worth highlighting: numbers and units, and the words of the beat's keyword."""
        import re as _re
        if i in self._imp:
            return self._imp[i]
        w = _re.sub(r"[^\w%]", "", self.words[i]["word"]).lower()
        kws = set()
        for b in self.script["beats"]:
            kws |= {_re.sub(r"[^\w%]", "", x).lower() for x in str(b.get("keyword", "")).split()}
        imp = bool(w) and (any(ch.isdigit() for ch in w) or (w in kws and len(w) > 2) or
                           w in {"million", "billion", "thousand", "percent", "%", "km", "mph", "kph", "times"})
        self._imp[i] = imp
        return imp

    def _fact_card(self, img, kw, since, k):
        """Science overlay, clearly distinct from the footage: a dark glass card with a cyan rule
        and a small FACT label that slides in; a number in the keyword counts up."""
        import re as _re
        W, H = self.W, self.H
        u = min(1.0, since / 0.35)
        ease = 1 - (1 - u) ** 3
        m = _re.search(r"\d[\d,.]*", kw)
        shown = kw
        if m and since < 0.9:                       # count up to the stated number
            raw = m.group(0)
            try:
                val = float(raw.replace(",", ""))
                frac = min(1.0, since / 0.9)
                cur = val * (1 - (1 - frac) ** 3)
                txt = (f"{cur:,.0f}" if "," in raw else f"{cur:.0f}") if "." not in raw else f"{cur:.{len(raw.split('.')[1])}f}"
                shown = kw[:m.start()] + txt + kw[m.end():]
            except ValueError:
                pass
        f = self.f_key.font_variant(size=96)
        tmp = ImageDraw.Draw(img)
        while tmp.textlength(kw, font=f) > W * 0.74 and f.size > 56:
            f = f.font_variant(size=f.size - 6)
        tw = tmp.textlength(kw, font=f)
        cw_, ch_ = int(tw + 110), int(f.size * 1.25 + 70)
        card = Image.new("RGBA", (cw_, ch_), (0, 0, 0, 0))
        cd = ImageDraw.Draw(card)
        cd.rounded_rectangle([0, 0, cw_ - 1, ch_ - 1], radius=26, fill=(8, 14, 28, 175),
                             outline=(255, 255, 255, 60), width=2)
        cd.rectangle([0, 22, 9, ch_ - 22], fill=CYAN + (255,))
        cd.text((40, 18), "FACT", font=self.f_small.font_variant(size=26), fill=CYAN + (255,))
        col = YELLOW if m else WHITE
        cd.text((40, 52), shown, font=f, fill=col + (255,) if len(col) == 3 else col)
        x = int((W - cw_) / 2 - (1 - ease) * 120)
        a = card
        if ease < 1:
            al = a.getchannel("A").point(lambda v: int(v * ease))
            a = a.copy()
            a.putalpha(al)
        img.alpha_composite(a, (max(0, x), int(H * 0.115)))

    def _punch(self, img, amount):
        """Zoom into the centre by `amount` (0.05 = 5%)."""
        if amount <= 0.002:
            return img
        W, H = self.W, self.H
        cw, ch = W / (1 + amount), H / (1 + amount)
        return img.resize((W, H), Image.BILINEAR, box=((W - cw) / 2, (H - ch) / 2, (W + cw) / 2, (H + ch) / 2))

    def _cinematic(self, img, k0, j, t, since0):
        """Editing for real footage, like a short documentary:
        - hard cuts between shots of one beat (the footage moves by itself);
        - on a new beat, a short dissolve and a gentle 5% push-in that settles in 0.35 s;
        - the opening frame starts 10% in and settles, so the first second already moves;
        - the last half second dissolves into the opening frame, so the Short loops seamlessly."""
        if t < 0.7:
            u = t / 0.7
            img = self._punch(img, 0.10 * (1 - u * u * (3 - 2 * u)))
            if self._first is None and t < 0.5 / self.fps:
                self._first = img.copy()
        elif j == 0 and k0 > 0 and since0 < 0.35:
            u = since0 / 0.35
            img = self._punch(img, 0.05 * (1 - u * u * (3 - 2 * u)))
            if since0 < 0.16 and self.scenes[k0 - 1] is not None:
                prev = self._scene_frame(k0 - 1, t, len(self.scenes[k0 - 1]) - 1)
                img = Image.blend(prev, img, since0 / 0.16)
        end = self.duration + 0.6
        if self._first is not None and t > end - 0.5:
            img = Image.blend(img, self._first, min(1.0, (t - (end - 0.5)) / 0.5))
        return img

    def _overlay(self, img, d, t, scene_mode):
        W, H = self.W, self.H
        k = self._beat_at(t)
        since = t - self.beats[k]["start"]
        # keyword card (pops in at each beat)
        kw = self.script["beats"][k].get("keyword", "")
        if kw and self.photo and scene_mode:
            self._fact_card(img, kw, since, k)
        elif kw:
            pop = min(1.0, since / 0.25)
            ease = 1 - (1 - pop) ** 3
            base = 135 if scene_mode else 210
            size = int(base * (0.6 + 0.4 * ease))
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
            ky = H * (0.115 if scene_mode else 0.40)
            img.alpha_composite(sprite, (int(W / 2 - sprite.width / 2),
                                         int(ky - sprite.height / 2)))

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
            y = H * (0.74 if scene_mode else 0.70)
            for i, p, w in zip(chunk, parts, widths):
                active = i == wi
                if self.photo and active:          # modern karaoke: the spoken word on a brand box
                    pad = 18
                    d.rounded_rectangle([x - pad, y - fcap.size * 0.62, x + w + pad, y + fcap.size * 0.58],
                                        radius=22, fill=CYAN + (235,))
                    d.text((x, y), p, font=fcap, fill=NIGHT, anchor="lm")
                else:
                    fill = YELLOW if (active or (self.photo and self._important(i))) else WHITE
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
                 palette_idx=0, scenes=None):
    r = Renderer(cfg, script, words, duration, palette_idx, scenes)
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
    from studio.audio import BED_CHAIN, DUCK, VOICE_CHAIN
    filters = [f"[0:a]{VOICE_CHAIN},asplit=2[v][vk]",
               f"[1:a]volume={bed_gain:.3f},{BED_CHAIN}[b0]", f"[b0][vk]{DUCK}[bed]"]
    labels = ["[v]", "[bed]"]
    for k, s in enumerate(beat_starts[1:], start=2):
        inputs += ["-i", str(sfx_dir / "whoosh.wav")]
        ms = max(0, int((s - 0.2) * 1000))
        filters.append(f"[{k}:a]adelay={ms}|{ms},volume=0.35[s{k}]")
        labels.append(f"[s{k}]")
    filters.append("".join(labels) + f"amix=inputs={len(labels)}:duration=first:normalize=0,"
                   "loudnorm=I=-14:TP=-1.5:LRA=11[out]")
    cmd = ["ffmpeg", "-y", "-loglevel", "error", *inputs,
           "-filter_complex", ";".join(filters), "-map", "[out]", "-ar", "44100", str(out)]
    subprocess.run(cmd, check=True)
