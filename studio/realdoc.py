"""Real-footage documentary engine (1920x1080): every shot is real video or a real photograph,
matched sentence by sentence to the narration.

Footage sources (all free; licences recorded and credited):
  * NASA Image and Video Library: video and photos (NASA media, generally public domain)
  * Wikimedia Commons: video and photos, Public domain / CC0 / CC BY only (no ShareAlike/NC/ND)
  * Pexels video, only if the optional PEXELS_API_KEY secret exists (Pexels licence)

Script (content/documentaries/*.json, "engine": "real"):
  {"id", "title", "description", "tags", "sources", "thumbnail_text": [l1, l2], "thumb": [ci, pi],
   "chapters": [{"title", "ambience": "air|ocean|space|room", "fallback": [query, ...],
                 "paragraphs": [{"text", "media": [query, ...], "callout": [line1, line2]}]}]}
A paragraph's media queries become its shots, cut at sentence boundaries; long shots are split
so the picture changes every few seconds. Query prefixes:
  "video:lion stalking"   real video (Pexels if available, else Commons video), photo fallback
  "nasavideo:Saturn"      NASA video, NASA photo fallback
  "nasa:Saturn rings"     NASA photo
  "Panthera leo"          Commons photo

  python -m studio.realdoc content/documentaries/04-x.json [--seconds 60] [--upload]
"""
import argparse
import html
import json
import math
import subprocess
import time
from pathlib import Path

import numpy as np
import skia
from PIL import Image

from yt import realmedia as rm
from yt.render import grade_photo

from . import audio, qc, ui
from .core import clamp, ease_out, font, glow_paint, rgba
from .doc import CARD, build_timeline
from .kitdoc import ambience_track, sentence_ends

ROOT = Path(__file__).resolve().parent.parent
W, H, FPS = 1920, 1080, 30
MAX_SHOT = 6.5      # s: longer shots are split into several pictures
FADE = 0.6          # s: dissolve between shots
DOC_MIN_S, DOC_MAX_S = 480, 600   # full documentaries must run 8-10 minutes (QC fails outside, so nothing uploads)
MARGIN = 1.14       # photo pre-scale for the Ken Burns move


# ------------------------------------------------------------------ storyboard ---
def storyboard(doc, items, words, chapters):
    shots = []
    for it in items:
        qs = it.get("media") or doc["chapters"][it["chapter"]].get("fallback") or ["savanna"]
        ends = sentence_ends(words, it["start"], it["end"])
        n = len(qs)
        if len(ends) >= n:
            cuts = [ends[round((i + 1) * len(ends) / n) - 1] for i in range(n - 1)]
        else:
            cuts = [it["start"] + (it["end"] - it["start"]) * (i + 1) / n for i in range(n - 1)]
        bounds = [it["start"]] + cuts + [it["end"]]
        for i, q in enumerate(qs):
            a, b = bounds[i], bounds[i + 1]
            k = max(1, math.ceil((b - a) / MAX_SHOT))
            for j in range(k):
                shots.append({"start": round(a + (b - a) * j / k, 3), "end": round(a + (b - a) * (j + 1) / k, 3),
                              "query": q, "chapter": it["chapter"],
                              "callout": it.get("callout") if (i == 0 and j == 0) else None})
    for ch in chapters:  # the shot after a chapter card starts under the card
        nxt = next((s for s in shots if s["start"] >= ch["end"] - 0.01), None)
        if nxt:
            nxt["start"] = ch["start"]
    for k in range(1, len(shots)):
        shots[k - 1]["end"] = shots[k]["start"]
    return shots


# ---------------------------------------------------------------------- media ---

def near_black(img, frac=0.96):
    """True when ffmpeg blackdetect (pix_th 0.06, 98% of pixels) could call the picture black.
    Uses luma as the encoder sees it (BT.601), not the brightest channel: a dark-blue space shot
    has a bright-ish blue channel but almost no luma (documentary 13 failed QC on 14 Dec that way).
    The limits are a little stricter than blackdetect's (luma 15.3, 98%) so nothing slips through."""
    small = img[::8, ::8, :3].astype(np.float32)
    luma = small[..., 0] * 0.299 + small[..., 1] * 0.587 + small[..., 2] * 0.114
    return float((luma < 18).mean()) > frac


def lift(img):
    """Last resort for a picture that stays black: raise its floor so the screen is never black."""
    return np.clip(img.astype(np.float32) * 1.6 + 42, 0, 255).astype(np.uint8)


def push_in(img, scale):
    """Centre crop by `scale` (>1) resized back to full size: a slow zoom on a held picture."""
    h, w = img.shape[:2]
    scale = min(scale, 1.6)
    cw, ch = int(w / scale), int(h / scale)
    x, y = (w - cw) // 2, (h - ch) // 2
    return np.asarray(Image.fromarray(img[y:y + ch, x:x + cw]).resize((w, h), Image.BILINEAR))

class Footage:
    """Finds and downloads one distinct real clip/photo per shot."""

    def __init__(self, folder: Path):
        self.folder = folder
        folder.mkdir(parents=True, exist_ok=True)
        self.pools, self.used, self.credits = {}, set(), []
        self.spare = {}   # query -> [[path, duration, next_offset]]: unused stretches of long clips
        self.prev = None  # file of the previous shot (never cut from a clip to the same clip)

    def _pool(self, q):
        if q in self.pools:
            return self.pools[q]
        kind, term = "photo", q
        for pre in ("subj:", "video:", "nasavideo:", "nasa:"):
            if q.startswith(pre):
                kind, term = pre[:-1], q[len(pre):].strip()
        if kind == "subj":
            # any real clip of the same animal (videos only: the shot's own query supplies photos)
            pool = rm.pixabay(term, limit=30)
        elif kind in ("nasavideo", "nasa"):
            # space: NASA's own footage first, then NASA stills
            pool = rm.nasa(term, video=True) + rm.nasa(term)
        else:
            # animals / nature / oceans: real Pixabay film clips (HD/4K) first, Commons camera photos
            # as the fallback (Commons video proved unreliable: cities, zoos, unrelated clips)
            pool = rm.pixabay(term) + rm.commons(term, limit=15, landscape=True, video=True) + rm.commons(term, landscape=True)
        print(f"[footage] '{q}': {len(pool)} candidates ({sum(c.get('kind') == 'video' for c in pool)} video)", flush=True)
        self.pools[q] = pool
        return pool

    @staticmethod
    def subject(q):
        """'subj:<animal>' key for a plain/video query; None for space (NASA) queries."""
        if q.startswith(("nasa:", "nasavideo:")):
            return None
        if q.startswith("subj:"):
            return q
        term = q[6:].strip() if q.startswith("video:") else q
        s = rm.subject_of(term)
        return f"subj:{s}" if s else None

    def _spare(self, q, need):
        # a long real clip covers up to 3 (never adjacent) shots about the same subject, each from
        # a fresh stretch of it, so the film stays moving without visibly repeating
        for seg in self.spare.get(self.subject(q) or q, []):
            path, dur, off, uses = seg
            if path != self.prev and uses < 3 and dur - off >= need + FADE:
                seg[2], seg[3] = off + need + FADE + 0.5, uses + 1
                self.prev = path
                return {"path": path, "kind": "video", "duration": dur, "start": off}
        return None

    def take(self, q, idx, need=5.0, video_only=False):
        """Moving footage first: a fresh clip, then an unused stretch of a clip already downloaded
        for the same query; photos only when video_only is False."""
        pool = self._pool(q)
        tries = 0
        for c in list(pool):
            if c["url"] in self.used:
                pool.remove(c)
                continue
            if video_only and c.get("kind") != "video":
                continue
            if c.get("kind") == "video" and tries >= 4:   # each failed clip is a full download: cap it
                continue
            pool.remove(c)
            self.used.add(c["url"])
            if c.get("kind") == "video":
                dest = self.folder / f"shot_{idx:03d}.vid"
                ok = rm.download_video(c, dest)
                tries += 0 if ok else 1
            else:
                dest = self.folder / f"shot_{idx:03d}.jpg"
                ok = rm._download(c, dest, landscape=True)
            if not ok:
                continue
            self.credits.append(dict(c, query=q, file=dest.name))
            start = None
            if c.get("kind") == "video":
                d = c.get("duration") or 0
                # around the brightest verified moment (NASA clips often open on black or titles)
                start = max(0.0, min(d * c.get("best_at", 0.1) - need / 2, d - need - FADE))
                if d - (start + need + FADE) >= 3:
                    self.spare.setdefault(self.subject(q) or q, []).append([str(dest), d, start + need + FADE + 0.5, 1])
            self.prev = str(dest)
            return {"path": str(dest), "kind": c.get("kind", "photo"), "duration": c.get("duration"), "start": start}
        return self._spare(q, need) if video_only else None

    def fill(self, shots, doc):
        for i, sh in enumerate(shots):
            ch = doc["chapters"][sh["chapter"]]
            tries = [sh["query"]] + [p for par in ch["paragraphs"] for p in par.get("media", [])] + ch.get("fallback", [])
            # the shot's own subject (moving footage, then a still of it) before the rest of the
            # paragraph/chapter's subjects, so the picture always matches the words spoken over it
            others = [q for q in dict.fromkeys(tries) if q != sh["query"]]
            own = sh["query"]
            subj = [self.subject(own)] if self.subject(own) else []
            order = ([(own, True)] + [(q, True) for q in subj] + [(own, False)] +
                     [(q, True) for q in others] + [(q, False) for q in others])
            got = None
            for q, video_only in order:
                got = self.take(q, i, sh["end"] - sh["start"], video_only)
                if got:
                    break
            sh["media"] = got
            if not got:
                print(f"[footage] shot {i}: nothing found for '{sh['query']}'", flush=True)
        # a shot with nothing extends the previous shot (one longer move instead of a cut to the
        # same picture); a leading gap takes the first picture found
        missing = sum(1 for sh in shots if not sh["media"])
        first = next((s["media"] for s in shots if s["media"]), None)
        merged = []
        for sh in shots:
            if sh["media"] or not merged:
                if not sh["media"]:
                    sh["media"] = first
                merged.append(sh)
            else:
                merged[-1]["end"] = sh["end"]
        shots[:] = merged
        return missing


def cold_open(shots, span=5.0):
    """The first ~5 seconds become a fast teaser: three of the film's strongest real clips (one per
    chapter, from a later stretch than the one used in that chapter) under the opening title."""
    first = [s for s in shots if s["start"] < span]
    if not first:
        return
    end = first[-1]["end"]
    picks, seen = [], set()
    for s in shots:
        m = s["media"]
        if s["chapter"] < 1 or s["chapter"] in seen or not m or m["kind"] != "video":
            continue
        d, st = m.get("duration") or 0, m.get("start") or 0
        alt = st + (s["end"] - s["start"]) + 1.0             # a stretch after the one the chapter shows
        if d - alt < 3:
            continue
        picks.append({"start": 0, "end": 0, "query": s["query"], "chapter": 0, "callout": None,
                      "media": dict(m, start=alt)})
        seen.add(s["chapter"])
        if len(picks) == 3:
            break
    if len(picks) < 2:
        return
    step = end / len(picks)
    for k, p in enumerate(picks):
        p["start"], p["end"] = round(k * step, 3), round((k + 1) * step, 3)
    shots[:len(first)] = picks


# ------------------------------------------------------------------- director ---
class Clip:
    """Sequential frame reader for one video shot (looped if shorter than the shot)."""

    def __init__(self, path, start_at, seconds):
        vf = (f"scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},fps={FPS}")
        self.p = subprocess.Popen(["ffmpeg", "-v", "error", "-stream_loop", "-1", "-ss", f"{start_at:.2f}", "-i", path,
                                   "-t", f"{seconds + 1:.2f}", "-vf", vf, "-an", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
                                  stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
        self.last = None

    def next(self):
        buf = self.p.stdout.read(W * H * 3)
        if len(buf) == W * H * 3:
            self.last = np.frombuffer(buf, np.uint8).reshape(H, W, 3)
        return self.last

    def close(self):
        try:
            self.p.kill()
        except Exception:
            pass


class RealDoc:
    def __init__(self, doc, shots, words, chapters, total):
        self.doc, self.shots, self.chapters, self.total = doc, shots, chapters, total
        self.caps = ui.Captions(words, W, H, landscape=True)
        self.caps.y = H * 0.905
        self.photos, self.clips, self.frames, self.last_frame = {}, {}, {}, {}
        self.fc1 = font("Anton-Regular.ttf", 72)
        self.fc2 = font("Anton-Regular.ttf", 56)
        self.f_card = font("Anton-Regular.ttf", 110)
        self.f_title = font("Anton-Regular.ttf", 120)
        self.f_small = font("Montserrat.ttf", 28)
        # soft vignette + bottom shade for subtitles (precomputed RGBA)
        yy, xx = np.mgrid[0:H, 0:W]
        r = ((xx - W / 2) / (W / 2)) ** 2 + ((yy - H / 2) / (H / 2)) ** 2
        a = np.clip((r - 0.55) * 0.35, 0, 0.45) + np.clip((yy / H - 0.72) / 0.28, 0, 1) ** 1.6 * 0.55
        sh = np.zeros((H, W, 4), np.uint8)
        sh[..., 3] = (np.clip(a, 0, 0.8) * 255).astype(np.uint8)
        self.shade = skia.Image.fromarray(sh)

    def _photo(self, k):
        if k not in self.photos:
            im = Image.open(self.shots[k]["media"]["path"]).convert("RGB")
            bw, bh = int(W * MARGIN), int(H * MARGIN)
            sc = max(bw / im.width, bh / im.height)
            im = im.resize((int(im.width * sc) + 1, int(im.height * sc) + 1), Image.LANCZOS)
            l, t = (im.width - bw) // 2, (im.height - bh) // 2
            self.photos[k] = grade_photo(im.crop((l, t, l + bw, t + bh)))
            for old in [j for j in self.photos if j < k - 2]:
                del self.photos[old]
        return self.photos[k]

    def _shot_frame(self, k, t):
        sh = self.shots[k]
        m = sh["media"]
        if m["kind"] == "hold":
            return self._shot_frame(k - 1, t)
        if m["kind"] == "video":
            key = (k, m["path"])
            if key not in self.clips:
                dur = sh["end"] - sh["start"] + FADE
                src = m.get("duration") or dur
                start = m["start"] if m.get("start") is not None else (
                    max(0.0, min(src * 0.15, src - dur)) if src > dur else 0.0)
                self.clips[key] = Clip(m["path"], start, dur)
                for old in [x for x in self.clips if x[0] < k - 1]:
                    self.clips.pop(old).close()
            # one frame per output frame while the shot is visible
            fk = (k, round(t * FPS))
            if fk not in self.frames:
                self.frames = {x: v for x, v in self.frames.items() if x[0] >= k - 1 and x[1] >= round(t * FPS) - 1}
                self.frames[fk] = self.clips[key].next()
            fr = self.frames[fk]
            if fr is not None:
                self.last_frame[key] = fr
                return fr
            # the clip ended before the shot did: hold its last frame (a black frame here failed the
            # QC of documentary 05 on 13 Dec: 1.3 s black at 6:08)
            if key in self.last_frame:
                return self.last_frame[key]
            if k > 0:                   # the clip gave no frame at all: keep the previous shot on screen
                print(f"[realdoc] shot {k}: clip {Path(m['path']).name} gave no frames; previous shot held")
                m["kind"] = "hold"
                return self._shot_frame(k - 1, t)
            return np.zeros((H, W, 3), np.uint8)
        src = self._photo(k)
        u = clamp((t - sh["start"]) / max(0.5, sh["end"] - sh["start"] + FADE))
        zin = k % 2 == 0
        s = 1.0 + (MARGIN - 1) * 0.9 * ((1 - u) if zin else u)
        cw, ch = src.width / MARGIN * s, src.height / MARGIN * s
        side = 1 if k % 4 < 2 else -1
        dx = (src.width - cw) * (0.5 + side * 0.4 * (u - 0.5))
        dy = (src.height - ch) * (0.5 + 0.2 * (0.5 - u))
        return np.asarray(src.resize((W, H), Image.BILINEAR, box=(dx, dy, dx + cw, dy + ch)))

    def _no_black(self, img):
        """A clip that goes dark mid-shot (documentary 05 failed QC twice on 13 Dec: black at
        6:08-6:10 although every checked moment of its clips was lit) is replaced by the last lit
        picture with a slow push-in, so the screen is never black and never frozen."""
        if near_black(img):
            if getattr(self, "last_lit", None) is not None:
                self.held = getattr(self, "held", 0) + 1
                if self.held == 1:
                    print("[realdoc] dark frames in a clip: last lit picture held with a push-in")
                return push_in(self.last_lit, 1 + 0.003 * self.held)
            return img
        self.last_lit, self.held = img, 0
        return img

    def _shot_at(self, t):
        k = 0
        for i, s in enumerate(self.shots):
            if t >= s["start"]:
                k = i
        return k

    def _compose(self, img, t, k):
        arr = np.empty((H, W, 4), np.uint8)
        arr[..., :3] = img
        arr[..., 3] = 255
        surf = skia.Surface(arr)
        c = surf.getCanvas()
        c.drawImage(self.shade, 0, 0)
        self._graphics(c, t, k)
        surf.flushAndSubmit()
        return arr

    def frame(self, t):
        k = self._shot_at(t)
        img = self._shot_frame(k, t)
        since = t - self.shots[k]["start"]
        if k > 0 and since < FADE:
            prev = self._shot_frame(k - 1, t)
            a = ease_out(since / FADE, 2)
            img = (prev.astype(np.float32) * (1 - a) + img.astype(np.float32) * a).astype(np.uint8)
        # the check runs on the finished frame: the vignette, subtitle shade and chapter-card dimming
        # can turn a dim but lit picture black (documentary 13, 14 Dec), so the raw picture is not enough
        arr = self._compose(img, t, k)
        if not near_black(arr[..., :3]):
            self.last_lit, self.held = img, 0
            return arr
        if getattr(self, "last_lit", None) is not None:
            self.held = getattr(self, "held", 0) + 1
            if self.held == 1:
                print(f"[realdoc] dark frames at {t:.1f}s: last lit picture held with a push-in", flush=True)
            img = push_in(self.last_lit, 1 + 0.003 * self.held)
            arr = self._compose(img, t, k)
        if near_black(arr[..., :3]):
            arr = self._compose(lift(img), t, k)
        return arr

    # ------------------------------------------------------------- overlays ---
    def _callout(self, c, lines, since, d):
        a = ease_out(clamp((since - 0.4) / 0.4), 3) * clamp((min(d, 6) + 0.2 - since) / 0.4)
        if a <= 0 or not lines:
            return
        for i, (ln, f, col) in enumerate(zip(lines[:2], (self.fc1, self.fc2), ((255, 255, 255), (255, 212, 0)))):
            if not ln.strip():
                continue
            e = ease_out(clamp((since - 0.4 - i * 0.12) / 0.4), 2)
            x, y = 90 - 40 * (1 - e), 150 + i * 78
            blob = skia.TextBlob(ln.upper(), f)
            c.drawTextBlob(blob, x, y, glow_paint(rgba(0, 0, 0, int(200 * a)), 12))
            c.drawTextBlob(blob, x, y, skia.Paint(AntiAlias=True, Color=rgba(*col, int(255 * a))))
        c.drawRect(skia.Rect(90 - 40 * (1 - a), 172 + 78, 90 + 220 * a, 177 + 78),
                   skia.Paint(Color=rgba(0, 229, 255, int(220 * a))))

    def _card(self, c, t, card):
        u = (t - card["start"]) / CARD
        a = min(1, u * 5, (1 - u) * 5)
        e = ease_out(min(1, u * 3))
        c.drawRect(skia.Rect(0, 0, W, H), skia.Paint(Color=rgba(0, 0, 0, int(120 * a))))
        num = f"CHAPTER {card['num']}"
        w = self.f_small.measureText(num)
        c.drawString(num, W / 2 - w / 2, H * 0.42 - 20 * (1 - e), self.f_small,
                     skia.Paint(AntiAlias=True, Color=rgba(0, 229, 255, int(255 * a))))
        title = card["title"].upper()
        tw = self.f_card.measureText(title)
        sc = min(1, W * 0.85 / tw)
        c.save(); c.translate(W / 2 - tw * sc / 2, H * 0.56); c.scale(sc, sc)
        c.drawString(title, 0, 0, self.f_card, glow_paint(rgba(0, 0, 0, int(200 * a)), 16))
        c.drawString(title, 0, 0, self.f_card, skia.Paint(AntiAlias=True, Color=rgba(255, 255, 255, int(255 * a))))
        c.restore()
        lw = W * 0.22 * e
        c.drawRect(skia.Rect(W / 2 - lw / 2, H * 0.60, W / 2 + lw / 2, H * 0.60 + 4),
                   skia.Paint(Color=rgba(255, 212, 0, int(255 * a))))

    def _opening(self, c, t):
        a = clamp(t / 0.8) * clamp((5.0 - t) / 0.8)
        if a <= 0:
            return
        title = self.doc["title"].upper()
        tw = self.f_title.measureText(title)
        sc = min(1, W * 0.86 / tw)
        c.save(); c.translate(W / 2 - tw * sc / 2, H * 0.50); c.scale(sc, sc)
        c.drawString(title, 0, 0, self.f_title, glow_paint(rgba(0, 0, 0, int(220 * a)), 18))
        c.drawString(title, 0, 0, self.f_title, skia.Paint(AntiAlias=True, Color=rgba(255, 255, 255, int(255 * a))))
        c.restore()
        sub = "A FACT VORTEX DOCUMENTARY"
        w = self.f_small.measureText(sub)
        c.drawString(sub, W / 2 - w / 2, H * 0.50 + 70, self.f_small,
                     skia.Paint(AntiAlias=True, Color=rgba(255, 212, 0, int(255 * a))))

    def _graphics(self, c, t, k):
        card = next((ch for ch in self.chapters if ch["start"] <= t < ch["end"]), None)
        if card:
            self._card(c, t, card)
            return
        if t < 5.0:
            self._opening(c, t)
        sh = self.shots[k]
        if sh.get("callout"):
            self._callout(c, sh["callout"], t - sh["start"], sh["end"] - sh["start"])
        self.caps.draw(c, t)
        if t > 5:
            ui.watermark(c, W, H, landscape=True)


# ---------------------------------------------------------------------- credits ---
def credits_html(doc, credits):
    rows = []
    seen = set()
    for c in credits:
        if c["page"] in seen:
            continue
        seen.add(c["page"])
        rows.append(f"<li><a href=\"{html.escape(c['page'])}\">{html.escape(c['title'][:90])}</a> — "
                    f"{html.escape(c['author'][:80])} ({html.escape(c['license'])}, {html.escape(c['source'])})</li>")
    return ("<!DOCTYPE html><html lang=\"en\"><head><meta charset=\"utf-8\"><title>Credits: "
            f"{html.escape(doc['title'])}</title><meta name=\"viewport\" content=\"width=device-width\"></head>"
            f"<body style=\"font-family:sans-serif;max-width:900px;margin:2em auto;padding:0 1em\">"
            f"<h1>Footage and photo credits</h1><h2>{html.escape(doc['title'])}</h2>"
            "<p>Every clip and photo in this Fact Vortex documentary is real footage used under its licence: "
            "NASA media (public domain), Wikimedia Commons (Public domain, CC0 or CC BY; edited: cropped, "
            "colour-graded and animated) and Pexels (Pexels licence).</p>"
            f"<ol>{''.join(rows)}</ol></body></html>")


def credit_summary(credits, url, limit=1400):
    by = {}
    for c in credits:
        by.setdefault((c["source"], c["license"]), set()).add(c["author"][:40])
    parts = [f"{src} ({lic}): " + ", ".join(sorted(a)[:12]) for (src, lic), a in sorted(by.items())]
    txt = "Real footage & photos: " + "; ".join(parts)
    if len(txt) > limit:
        txt = txt[:limit].rsplit(",", 1)[0] + " and others"
    return txt + f"\nFull credits and licences: {url}"


# ------------------------------------------------------------------------- main ---
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("doc")
    ap.add_argument("--seconds", type=float)
    ap.add_argument("--voice", default="en-US-AndrewNeural")
    ap.add_argument("--rate", default="-4%")
    ap.add_argument("--upload", action="store_true")
    a = ap.parse_args()
    doc = json.loads(Path(a.doc).read_text())
    out = ROOT / "output" / doc["id"]
    out.mkdir(parents=True, exist_ok=True)
    man, T0 = {"id": doc["id"], "engine": "real", "stages": []}, time.time()

    t0 = time.time()
    items, words, chapters, total = build_timeline(doc, out, a.voice, a.rate)
    robot = sum(1 for it in items if it.get("engine") != "edge-tts")
    man["voice_fallback_paragraphs"] = robot
    man["stages"].append({"stage": "narration", "seconds": round(time.time() - t0, 1)})
    man["narration_minutes"] = round(total / 60, 2)
    shots = storyboard(doc, items, words, chapters)
    if a.seconds:
        shots = [s for s in shots if s["start"] < a.seconds]

    t0 = time.time()
    fx = Footage(out / "footage")
    missing = fx.fill(shots, doc)
    cold_open(shots)
    vids = sum(1 for s in shots if s["media"] and s["media"]["kind"] == "video")
    vsec = sum(s["end"] - s["start"] for s in shots if s["media"] and s["media"]["kind"] == "video")
    tsec = sum(s["end"] - s["start"] for s in shots) or 1
    man["footage"] = {"shots": len(shots), "video_shots": vids, "photo_shots": len(shots) - vids,
                      "video_pct_shots": round(100 * vids / max(1, len(shots)), 1),
                      "video_pct_screen_time": round(100 * vsec / tsec, 1),
                      "unique": len(fx.credits), "missing": missing,
                      "sources": dict(__import__("collections").Counter(c.get("source", "?") for c in fx.credits))}
    man["stages"].append({"stage": "footage", "seconds": round(time.time() - t0, 1)})
    print(f"[footage] {len(shots)} shots, {vids} video, {len(fx.credits)} unique, {missing} reused", flush=True)
    if not fx.credits:
        raise SystemExit("no footage found")
    (out / "credits.json").write_text(json.dumps(fx.credits, indent=1, ensure_ascii=False))
    sb = {"id": doc["id"], "duration": round(total, 2), "chapters": chapters,
          "shots": [{k: v for k, v in s.items()} for s in shots]}
    (out / "storyboard.json").write_text(json.dumps(sb, indent=1, ensure_ascii=False))
    ts = ["0:00 " + doc["chapters"][0]["title"]] + [
        f"{int(ch['start'] // 60)}:{int(ch['start'] % 60):02d} {ch['title']}" for ch in chapters]
    (out / "chapters.txt").write_text("\n".join(ts) + "\n")

    t0 = time.time()
    sfx = audio.library(out / "sfx")
    audio.score(out / "music.wav", total, seed=len(doc["id"]), bpm=64)
    ambience_track(doc, items, chapters, total, out)
    ev = [(ch["start"], "whoosh", 0.3) for ch in chapters] + [(ch["start"] + 0.3, "impact", 0.22) for ch in chapters]
    audio.mix(out / "voice.wav", out / "music.wav", out / "amb.wav", sfx, ev, out / "mix.m4a", music_gain=0.22)
    man["stages"].append({"stage": "sound_design", "seconds": round(time.time() - t0, 1)})

    secs = min(total, a.seconds) if a.seconds else total
    d = RealDoc(doc, shots, words, chapters, total)
    n = int(secs * FPS)
    name = "sample.mp4" if a.seconds else "video.mp4"
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{W}x{H}",
                          "-r", str(FPS), "-i", "-", "-i", str(out / "mix.m4a"), "-t", f"{secs:.3f}", "-c:v", "libx264",
                          "-preset", "medium", "-crf", "19", "-maxrate", "12M", "-bufsize", "24M", "-pix_fmt", "yuv420p",
                          "-c:a", "copy", "-movflags", "+faststart", str(out / name)], stdin=subprocess.PIPE)
    t0 = time.time()
    for i in range(n):
        p.stdin.write(d.frame(i / FPS).tobytes())
        if i % (FPS * 30) == 0:
            print(f"[render] {i / FPS:.0f}s/{secs:.0f}s ({(time.time() - t0) / max(1, i):.3f} s/frame)", flush=True)
    p.stdin.close()
    if p.wait():
        raise SystemExit("ffmpeg failed")
    man["stages"].append({"stage": "render+encode", "seconds": round(time.time() - t0, 1)})

    ok, rep = qc.check(out / name, (W, H), (DOC_MIN_S, DOC_MAX_S) if not a.seconds else (1, 999), FPS,
                       words=[w for w in words if w["end"] < secs], out_dir=out)
    man["qc"] = rep["summary"]
    man["total_seconds"] = round(time.time() - T0, 1)
    (out / "manifest.json").write_text(json.dumps(man, indent=1))

    # thumbnail: a frame from the chosen paragraph, with two lines of text
    from yt import brand
    ci, pi = doc.get("thumb", [0, 0])
    pars = [x for x in items if x["chapter"] == ci] or items
    it = pars[min(pi, len(pars) - 1)]
    k = next((i for i, s in enumerate(shots) if s["start"] >= it["start"] - 0.01), 0)
    # prefer a photo (sharpest, best composed) from that paragraph onward, in the same chapter
    cand = [s for s in shots[k:] if s["chapter"] == shots[min(k, len(shots) - 1)]["chapter"]
            and s["media"] and s["media"]["kind"] == "photo"]
    sh = cand[0] if cand else shots[min(k, len(shots) - 1)]
    tt = min(sh["start"] + 1.0, secs - 0.1)
    d2 = RealDoc(doc, shots, [], [], total)
    fr = d2._shot_frame(shots.index(sh), tt)
    im = Image.fromarray(fr).resize((1280, 720)).convert("RGBA")
    f = brand.font("anton", 130)
    for i, wd in enumerate(doc.get("thumbnail_text", [])[:2]):
        brand.text_with_glow(im, (60, 190 + i * 150), wd, f, (255, 212, 0) if i else (255, 255, 255),
                             glow=(0, 0, 0), anchor="lm", blur=18, stroke=8, stroke_fill=(8, 8, 8))
    im.convert("RGB").save(out / "thumbnail.png")

    url = f"https://qasdfvbn.github.io/FactVortex/credits/{doc['id']}.html"
    page = ROOT / "docs" / "credits" / f"{doc['id']}.html"
    page.parent.mkdir(parents=True, exist_ok=True)
    page.write_text(credits_html(doc, fx.credits))
    desc = (doc["description"] + "\n\nChapters:\n" + (out / "chapters.txt").read_text() +
            "\nSources:\n" + "\n".join(doc["sources"]) + "\n\n" + credit_summary(fx.credits, url) +
            "\n\nFact Vortex: science documentaries and daily facts.")
    meta = {"title": doc["title"], "description": desc[:4950], "tags": doc["tags"]}
    (out / "meta.json").write_text(json.dumps(meta, indent=1, ensure_ascii=False))
    if a.upload:
        if a.seconds:
            raise SystemExit("refusing to upload a partial render")
        if not ok:
            raise SystemExit(f"QC failed, not uploading: {rep['summary']}")
        if man.get("voice_fallback_paragraphs"):
            raise SystemExit(f"{man['voice_fallback_paragraphs']} paragraph(s) used the robotic fallback voice: not uploading")
        from .publish_ready import upload_documentary
        upload_documentary(Path(a.doc), out)   # done record (Shorts link to it) or YouTube's queue
    print(json.dumps({"qc": rep["summary"], "minutes": man["narration_minutes"], "footage": man["footage"],
                      "total_s": man["total_seconds"]}))


if __name__ == "__main__":
    main()
