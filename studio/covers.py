"""Cover engine (fact-vortex-cover-engine): a vertical cover (1080x1920) for every Short and the
existing landscape thumbnail (1280x720, yt/thumbnail.py) for documentaries.

The vertical cover is a real frame of the video (the hook moment), darkened, with the script's
thumbnail words set large inside the area every platform keeps visible: Instagram's profile grid
crops a Reel to its centre (about 1080x1440), so all text sits between y=420 and y=1500.

What each platform lets us set (checked against the official APIs, see docs/COVERS.md):
  YouTube   thumbnails.set works for long videos (channel must be verified); for Shorts the API
            call may succeed but the Shorts feed shows a frame YouTube picks, so it is never
            reported as applied unless videos.list shows a custom thumbnail.
  Instagram Reels accept cover_url (a public image URL) or thumb_offset (ms into the video). We do
            not host images publicly, so the cover is stored and its frame time recorded as
            thumb_offset_ms for a manual or later use; nothing is sent automatically.
  Facebook  the Reels publishing path we use has no cover parameter: not applied.

  python -m studio.covers <output-dir>    makes <output-dir>/cover.png and prints its check
"""
import json
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parent.parent
FONTS = ROOT / "assets" / "fonts"
W, H = 1080, 1920
SAFE = (60, 420, W - 60, 1500)          # x0, y0, x1, y1: visible in every platform crop
ACCENT = (255, 204, 77)


def frame_at(video: Path, t: float) -> Image.Image:
    raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{t:.2f}", "-i", str(video), "-frames:v", "1",
                          "-vf", f"scale={W}:{H}", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
                         capture_output=True, check=True).stdout
    return Image.frombytes("RGB", (W, H), raw[: W * H * 3])


def hook_time(out: Path) -> float:
    """The end of the hook sentence (first beat), where the picture shows the subject."""
    try:
        words = json.loads((out / "voice.words.json").read_text())
        for w in words:
            if w["word"].rstrip().endswith((".", "!", "?")):
                return max(0.6, float(w["end"]) - 0.4)
    except (OSError, ValueError, KeyError):
        pass
    return 1.5


def _fit(draw, text, max_w, size, face="Anton-Regular.ttf"):
    while size > 40:
        f = ImageFont.truetype(str(FONTS / face), size)
        if draw.textlength(text, font=f) <= max_w:
            return f
        size -= 6
    return ImageFont.truetype(str(FONTS / face), size)


def vertical(out: Path, script: dict) -> dict:
    out = Path(out)
    t = hook_time(out)
    img = frame_at(out / "video.mp4", t) if (out / "video.mp4").exists() else Image.new("RGB", (W, H), (24, 35, 74))
    img = img.filter(ImageFilter.GaussianBlur(1.2))
    shade = Image.new("L", (W, H))
    sd = ImageDraw.Draw(shade)
    for y in range(H):                      # darker in the text band, so words read on any frame
        mid = abs(y - (SAFE[1] + SAFE[3]) / 2) / (H / 2)
        sd.line([(0, y), (W, y)], fill=int(170 - 90 * min(1.0, mid)))
    img = Image.composite(Image.new("RGB", (W, H), (8, 10, 16)), img, shade)
    d = ImageDraw.Draw(img)
    lines = [str(x).upper() for x in (script.get("thumbnail_text") or [script.get("title", "")])][:3]
    y = SAFE[1] + 160
    for k, line in enumerate(lines):
        f = _fit(d, line, SAFE[2] - SAFE[0], 210 if k == 0 else 170)
        w = d.textlength(line, font=f)
        col = ACCENT if k == len(lines) - 1 and len(lines) > 1 else (255, 255, 255)
        d.text(((W - w) / 2, y), line, font=f, fill=col, stroke_width=6, stroke_fill=(0, 0, 0))
        y += f.size + 30
    brand = ImageFont.truetype(str(FONTS / "Anton-Regular.ttf"), 44)
    d.text(((W - d.textlength("FACT VORTEX", font=brand)) / 2, SAFE[3] - 70), "FACT VORTEX", font=brand,
           fill=(255, 255, 255))
    img.save(out / "cover.png")
    rep = check(out / "cover.png", lines)
    rep["thumb_offset_ms"] = int(t * 1000)
    (out / "cover.json").write_text(json.dumps(rep, indent=1))
    return rep


def check(path: Path, lines=()) -> dict:
    """Cover QA: right size, not black, text band readable (contrast between text and background)."""
    im = np.asarray(Image.open(path).convert("L"), np.float32)
    band = im[SAFE[1]:SAFE[3], SAFE[0]:SAFE[2]]
    bright = float(np.percentile(band, 99))
    base = float(np.median(band))
    checks = {
        "size": im.shape == (H, W),
        "not_black": float(im.mean()) > 15,
        "text_contrast": (bright + 5) / (base + 5) >= 3.0,
        "has_text": bool(lines),
    }
    return {"ok": all(checks.values()), "checks": checks, "median_luma": round(base, 1), "text_luma": round(bright, 1)}


def main():
    out = Path(sys.argv[1])
    sp = out / "script.used.json"
    script = json.loads(sp.read_text()) if sp.exists() else {}
    print(json.dumps(vertical(out, script), indent=1))


if __name__ == "__main__":
    main()
