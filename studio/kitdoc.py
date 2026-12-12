"""Kit documentary engine (1920x1080): long-form videos on ANY topic built from the same
scene library as the cinematic Shorts (studio/kit), so every topic gets animated scenes.

Script format (content/documentaries/*.json with "engine": "kit"):
  {"id", "title", "description", "tags", "sources", "thumbnail_text": [l1, l2], "thumb": [ci, pi],
   "chapters": [{"title", "ambience": "ocean|air|space|room",
                 "paragraphs": [{"text", "shots": [kit shot spec, ...]}]}]}
A paragraph's shots split its narration at sentence boundaries (one shot per sentence group).
Shot spec = the Shorts format: scene, args, cam, zoom, focus, grade, tr, callout, labels, badge.

  python -m studio.kitdoc content/documentaries/02-x.json [--seconds 60] [--upload]
"""
import argparse
import json
import subprocess
import time
from pathlib import Path

import numpy as np
import skia

from . import audio, qc, ui
from .core import clamp, ease_out, font, glow_paint, rgba
from .doc import CARD, build_timeline
from .kit.director import KitDirector

ROOT = Path(__file__).resolve().parent.parent
W, H, FPS = 1920, 1080, 30


def sentence_ends(words, start, end):
    """Times where sentences end inside [start, end) (from the TTS word timings)."""
    return [w["end"] for w in words if start <= w["start"] < end and w["word"].rstrip('"\'').endswith((".", "!", "?"))]


def storyboard(doc, items, words, chapters):
    """Expand paragraph items into timed kit shots."""
    shots = []
    for it in items:
        specs = it.get("shots") or [{"scene": "bg.studio"}]
        ends = sentence_ends(words, it["start"], it["end"])
        n = len(specs)
        # cut points: spread the shots over sentence boundaries (fall back to equal parts)
        if len(ends) >= n:
            cuts = [ends[round((i + 1) * len(ends) / n) - 1] for i in range(n - 1)]
        else:
            cuts = [it["start"] + (it["end"] - it["start"]) * (i + 1) / n for i in range(n - 1)]
        bounds = [it["start"]] + cuts + [it["end"]]
        for i, sp in enumerate(specs):
            shots.append({"start": round(bounds[i], 3), "end": round(bounds[i + 1], 3), "spec": sp,
                          "chapter": it["chapter"], "text": it["text"] if i == 0 else ""})
    # a chapter card shows the first shot of its chapter, starting under the card
    for ch in chapters:
        nxt = next((s for s in shots if s["start"] >= ch["end"] - 0.01), None)
        if nxt:
            nxt["start"] = ch["start"]
    for k in range(1, len(shots)):
        shots[k - 1]["end"] = shots[k]["start"]
    return shots


class KitDoc(KitDirector):
    def __init__(self, sb, words, chapters):
        super().__init__(sb, words, W=W, H=H, fps=FPS)
        self.caps = ui.Captions(words, W, H, landscape=True)
        # kit scenes keep the band at +384 scene units free for captions (Shorts layout):
        # put landscape captions in the same band so they never cover scene text
        from .kit.base import H0, LANDSCAPE_DY, LANDSCAPE_ZOOM
        # minus 56 px: at this size the caption's baseline must clear readouts that start just
        # below the band (checklists, big counters) — seen in the doc02 test render
        self.caps.y = H / 2 + (384 - LANDSCAPE_DY) * H / H0 * LANDSCAPE_ZOOM - 56 * H / 1080
        self.chapters = chapters
        self.fc1 = font("Anton-Regular.ttf", 78)
        self.fc2 = font("Anton-Regular.ttf", 62)
        self.f_card = font("Anton-Regular.ttf", 110)
        self.f_small = font("Montserrat.ttf", 28)

    def _callout(self, c, lines, since, d):
        """Landscape callout: upper-left, two lines, never over the captions."""
        if not lines:
            return
        a = ease_out(clamp((since - 0.3) / 0.35), 3) * clamp((d + 0.15 - since) / 0.3)
        if a <= 0:
            return
        for i, (ln, f, col) in enumerate(zip(lines[:2], (self.fc1, self.fc2), ((255, 255, 255), (255, 212, 0)))):
            e = ease_out(clamp((since - 0.3 - i * 0.12) / 0.35), 2)
            x, y = 80 - 40 * (1 - e), 150 + i * 82
            blob = skia.TextBlob(ln, f)
            c.drawTextBlob(blob, x, y, glow_paint(rgba(0, 0, 0, int(190 * a)), 12))
            c.drawTextBlob(blob, x, y, skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=10,
                                                  Color=rgba(8, 8, 32, int(230 * a)), StrokeJoin=skia.Paint.kRound_Join))
            c.drawTextBlob(blob, x, y, skia.Paint(AntiAlias=True, Color=rgba(*col, int(255 * a))))

    def _card(self, c, t, card):
        u = (t - card["start"]) / CARD
        a = min(1, u * 5, (1 - u) * 5)
        e = ease_out(min(1, u * 3))
        c.drawRect(skia.Rect(0, 0, W, H), skia.Paint(Color=rgba(4, 4, 20, int(150 * a))))
        num = f"CHAPTER {card['num']}"
        w = self.f_small.measureText(num)
        c.drawString(num, W / 2 - w / 2, H * 0.40 - 20 * (1 - e), self.f_small,
                     skia.Paint(AntiAlias=True, Color=rgba(0, 229, 255, int(255 * a))))
        title = card["title"].upper()
        tw = self.f_card.measureText(title)
        sc = min(1, W * 0.85 / tw)
        c.save(); c.translate(W / 2 - tw * sc / 2 - 50 * (1 - e), H * 0.55); c.scale(sc, sc)
        c.drawString(title, 0, 0, self.f_card, glow_paint(rgba(255, 212, 0, int(140 * a)), 14))
        c.drawString(title, 0, 0, self.f_card, skia.Paint(AntiAlias=True, Color=rgba(255, 255, 255, int(255 * a))))
        c.restore()
        lw = W * 0.25 * e
        c.drawRect(skia.Rect(W / 2 - lw / 2, H * 0.60, W / 2 + lw / 2, H * 0.60 + 5),
                   skia.Paint(Color=rgba(123, 47, 247, int(255 * a))))

    def _graphics(self, c, t, k, anchors):
        card = next((ch for ch in self.chapters if ch["start"] <= t < ch["end"]), None)
        if card:
            self._card(c, t, card)
            return
        sh = self.shots[k]
        spec, since = sh["spec"], t - sh["start"]
        d = max(0.5, sh["end"] - sh["start"])
        self._callout(c, spec.get("callout"), since, d)
        for j, lab in enumerate(spec.get("labels", [])):
            L = self.labels.get((k, j)) or self.labels.setdefault((k, j), ui.Label(
                lab["text"], lab.get("side", 1), lab.get("dy", -60), sub=lab.get("sub")))
            at = lab["at"]
            pos = anchors.get(at) if isinstance(at, str) else (W / 2 + at[0], H / 2 + at[1])
            if pos:
                L.draw(c, pos, clamp((since - lab.get("delay", 0.3)) / 1.0) * clamp((d + 0.2 - since) / 0.35), W)
        if spec.get("badge"):
            ui.badge(c, spec["badge"], 60, H - 200, 24, alpha=0.9)
        self.caps.draw(c, t)
        if t > 3:
            ui.watermark(c, W, H, landscape=True)


def ambience_track(doc, items, chapters, total, out: Path):
    """One ambience per chapter (ocean / air / space / room), joined with short crossfades."""
    from scipy.io import wavfile
    starts = [0.0] + [ch["start"] for ch in chapters] + [total]
    parts = []
    for ci, ch in enumerate(doc["chapters"]):
        seg = max(1.0, starts[ci + 1] - starts[ci])
        p = out / f"amb_{ci:02d}.wav"
        audio.ambience(p, seg + 1.0, ch.get("ambience", "air"), seed=ci + 3)
        sr, x = wavfile.read(p)
        x = x.astype(np.float32) / (32768.0 if x.dtype == np.int16 else 1.0)
        parts.append((sr, x))
    sr = parts[0][0]
    xf = int(0.8 * sr)
    acc = parts[0][1]
    for _, x in parts[1:]:
        fade = np.linspace(0, 1, xf)[:, None]
        cut = len(acc) - xf
        acc = np.concatenate([acc[:cut], acc[cut:] * (1 - fade) + x[:xf] * fade, x[xf:]])
    acc = acc[: int(total * sr)]
    wavfile.write(out / "amb.wav", sr, (np.clip(acc, -1, 1) * 32767).astype(np.int16))
    return out / "amb.wav"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("doc")
    ap.add_argument("--seconds", type=float)
    ap.add_argument("--voice", default="en-US-AndrewNeural")
    ap.add_argument("--rate", default="-2%")
    ap.add_argument("--upload", action="store_true")
    a = ap.parse_args()
    doc = json.loads(Path(a.doc).read_text())
    out = ROOT / "output" / doc["id"]
    out.mkdir(parents=True, exist_ok=True)
    man, T0 = {"id": doc["id"], "engine": "kit", "stages": []}, time.time()
    t0 = time.time()
    items, words, chapters, total = build_timeline(doc, out, a.voice, a.rate)
    man["stages"].append({"stage": "narration", "seconds": round(time.time() - t0, 1)})
    man["narration_minutes"] = round(total / 60, 2)
    shots = storyboard(doc, items, words, chapters)
    sb = {"id": doc["id"], "duration": round(total, 2), "chapters": chapters, "shots": shots}
    (out / "storyboard.json").write_text(json.dumps(sb, indent=1, ensure_ascii=False))
    ts = ["0:00 " + doc["chapters"][0]["title"]] + [
        f"{int(ch['start'] // 60)}:{int(ch['start'] % 60):02d} {ch['title']}" for ch in chapters]
    (out / "chapters.txt").write_text("\n".join(ts) + "\n")
    t0 = time.time()
    sfx = audio.library(out / "sfx")
    audio.score(out / "music.wav", total, seed=len(doc["id"]), bpm=64)
    ambience_track(doc, items, chapters, total, out)
    ev = [(ch["start"], "whoosh", 0.35) for ch in chapters] + [(ch["start"] + 0.3, "impact", 0.28) for ch in chapters]
    ev += [(s["start"] + 0.3, "pop", 0.18) for s in shots if s["spec"].get("callout")]
    audio.mix(out / "voice.wav", out / "music.wav", out / "amb.wav", sfx, ev, out / "mix.m4a", music_gain=0.24)
    man["stages"].append({"stage": "sound_design", "seconds": round(time.time() - t0, 1)})
    secs = min(total, a.seconds) if a.seconds else total
    d = KitDoc(sb, words, chapters)
    n = int(secs * FPS)
    name = "sample.mp4" if a.seconds else "video.mp4"
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{W}x{H}",
                          "-r", str(FPS), "-i", "-", "-i", str(out / "mix.m4a"), "-t", f"{secs:.3f}", "-c:v", "libx264",
                          "-preset", "medium", "-crf", "20", "-maxrate", "10M", "-bufsize", "20M", "-pix_fmt", "yuv420p",
                          "-c:a", "copy", "-movflags", "+faststart", str(out / name)], stdin=subprocess.PIPE)
    t0 = time.time()
    for i in range(n):
        p.stdin.write(d.frame(i / FPS, i).tobytes())
        if i % (FPS * 20) == 0:
            print(f"[render] {i / FPS:.0f}s/{secs:.0f}s ({(time.time() - t0) / max(1, i):.3f} s/frame)", flush=True)
    p.stdin.close()
    if p.wait():
        raise SystemExit("ffmpeg failed")
    man["stages"].append({"stage": "render+encode", "seconds": round(time.time() - t0, 1)})
    ok, rep = qc.check(out / name, (W, H), (480, 600) if not a.seconds else (1, 999), FPS,
                       words=[w for w in words if w["end"] < secs], out_dir=out)
    man["qc"] = rep["summary"]
    man["total_seconds"] = round(time.time() - T0, 1)
    (out / "manifest.json").write_text(json.dumps(man, indent=1))
    from PIL import Image
    from yt import brand
    ci, pi = doc.get("thumb", [1, 0])
    it = next((x for x in items if x["chapter"] == ci), items[0])
    it = [x for x in items if x["chapter"] == ci][min(pi, len([x for x in items if x["chapter"] == ci]) - 1)] if it else it
    fr = d.frame(min(it["start"] + 2.5, total - 1), 0)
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
        from yt.upload import upload
        upload(out / name, meta, out / "thumbnail.png")
        done = ROOT / "content" / "done"
        done.mkdir(exist_ok=True)
        (done / Path(a.doc).name).write_text(Path(a.doc).read_text())
    print(json.dumps({"qc": rep["summary"], "minutes": man["narration_minutes"], "total_s": man["total_seconds"]}))


if __name__ == "__main__":
    main()
