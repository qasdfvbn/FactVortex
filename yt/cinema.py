"""Film-style motion for still scene illustrations (2.5D animation).

Every scene image is split into two layers:
  * the subject (the character / animal), cut out with a free local model (rembg)
  * the background, with the subject's area filled in (OpenCV inpainting)
The renderer then moves them separately: the camera dollies through the background
while the character breathes, bobs, sways, pops in and reacts to the narration, with
parallax between the layers. On top go theme particles (bubbles, stars, snow, embers,
fireflies, dust), foreground bokeh, light rays, camera shake, film grain and vignette.
Everything here runs locally and for free; if the cut-out model is missing the scene
still animates as a single layer.
"""
import math
import random

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

_SESSION = None


def _session():
    global _SESSION
    if _SESSION is None:
        from rembg import new_session
        _SESSION = new_session("isnet-general-use")
    return _SESSION


def cover(img: Image.Image, w: int, h: int) -> Image.Image:
    sc = max(w / img.width, h / img.height)
    img = img.resize((int(img.width * sc) + 1, int(img.height * sc) + 1), Image.LANCZOS)
    l, t = (img.width - w) // 2, (img.height - h) // 2
    return img.crop((l, t, l + w, t + h))


def split_layers(src: Image.Image):
    """Return (background RGB, subject sprite RGBA, sprite box) or (src, None, None)."""
    try:
        from rembg import remove
        import cv2
    except Exception:
        return src, None, None
    try:
        small = src.copy()
        small.thumbnail((768, 768))
        mask = remove(small, session=_session(), only_mask=True).resize(src.size, Image.BILINEAR)
    except Exception as exc:
        print(f"[cinema] cut-out failed ({exc.__class__.__name__}); single layer")
        return src, None, None
    m = np.asarray(mask, dtype=np.float32) / 255.0
    m = np.clip((m - 0.35) / 0.35, 0, 1)  # crisp but soft edge
    frac = float((m > 0.5).mean())
    if not 0.03 < frac < 0.55:  # nothing found, or the "subject" is the whole picture
        return src, None, None
    # fill the hole behind the subject (done small, it's mostly covered anyway)
    hole = (m > 0.05).astype(np.uint8) * 255
    k = max(3, src.width // 60)
    hole = cv2.dilate(hole, np.ones((k, k), np.uint8))
    s = 4
    sm = cv2.resize(np.asarray(src), (src.width // s, src.height // s), interpolation=cv2.INTER_AREA)
    hm = cv2.resize(hole, (src.width // s, src.height // s), interpolation=cv2.INTER_NEAREST)
    filled = cv2.inpaint(sm, hm, 9, cv2.INPAINT_TELEA)
    filled = cv2.GaussianBlur(filled, (0, 0), 3)
    filled = cv2.resize(filled, src.size, interpolation=cv2.INTER_CUBIC)
    a = (cv2.GaussianBlur(hole, (0, 0), k / 2).astype(np.float32) / 255.0)[..., None]
    bg = (np.asarray(src, dtype=np.float32) * (1 - a) + filled * a).astype(np.uint8)
    sprite = src.convert("RGBA")
    sprite.putalpha(Image.fromarray((m * 255).astype(np.uint8)))
    box = sprite.getbbox()
    if not box:
        return src, None, None
    return Image.fromarray(bg), sprite.crop(box), box


# ------------------------------------------------------------------ themes ---
THEMES = {
    "bubbles": "ocean sea underwater fish whale shark octopus jellyfish coral reef shrimp eel "
               "water dolphin otter axolotl swim deep trench diver submarine starfish penguin",
    "stars": "space planet star sun moon mars venus saturn jupiter neptune uranus galaxy orbit "
             "astronaut black hole nebula rocket satellite universe cosmic telescope exoplanet",
    "snow": "snow ice frozen winter antarctica cold glacier freeze polar arctic",
    "embers": "fire hot lava volcano lightning heat burning molten flame spark electric eel",
    "fireflies": "forest tree plant jungle garden flower leaf fungal roots night firefly bamboo",
}


def theme_for(text: str) -> str:
    t = text.lower()
    best, score = "dust", 0
    for name, words in THEMES.items():
        s = sum(1 for w in words.split() if w in t)
        if s > score:
            best, score = name, s
    return best


def _soft_dot(r, color, alpha=255, hard=0.45):
    size = r * 2 + 2
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.ellipse([1, 1, size - 2, size - 2], fill=color + (alpha,))
    return img.filter(ImageFilter.GaussianBlur(max(0.6, r * (1 - hard))))


def _bubble(r):
    size = r * 2 + 4
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.ellipse([2, 2, size - 3, size - 3], outline=(220, 245, 255, 170), width=max(2, r // 6),
              fill=(180, 230, 255, 35))
    d.ellipse([r * 0.55, r * 0.45, r * 0.95, r * 0.85], fill=(255, 255, 255, 200))
    return img.filter(ImageFilter.GaussianBlur(0.8))


class Atmosphere:
    """Particles + foreground bokeh for one theme, deterministic per seed."""

    def __init__(self, theme, W, H, seed=0):
        self.theme, self.W, self.H = theme, W, H
        rnd = random.Random(seed)
        sc = W / 1080
        n = {"bubbles": 34, "stars": 120, "snow": 90, "embers": 60, "fireflies": 40,
             "dust": 60}[theme]
        self.p = [(rnd.uniform(0, W), rnd.uniform(0, H), rnd.uniform(0.5, 1.0),
                   rnd.uniform(0, 6.28)) for _ in range(n)]
        if theme == "bubbles":
            self.sprites = [_bubble(int(r * sc)) for r in (8, 12, 18, 26)]
        elif theme == "stars":
            self.sprites = [_soft_dot(int(r * sc) + 1, (255, 255, 255), 255, 0.6) for r in (1, 2, 3)]
        elif theme == "snow":
            self.sprites = [_soft_dot(int(r * sc) + 1, (255, 255, 255), 230) for r in (3, 5, 8)]
        elif theme == "embers":
            self.sprites = [_soft_dot(int(r * sc) + 1, (255, 150, 40), 255, 0.3) for r in (3, 5, 7)]
        elif theme == "fireflies":
            self.sprites = [_soft_dot(int(r * sc) + 1, (210, 255, 120), 255, 0.2) for r in (5, 8, 11)]
        else:
            self.sprites = [_soft_dot(int(r * sc) + 1, (255, 235, 200), 150, 0.2) for r in (2, 4, 6)]
        # a few big blurred discs in front of everything (shallow depth of field)
        self.bokeh = [(rnd.uniform(0, W), rnd.uniform(0, H), rnd.uniform(0.6, 1.0))
                      for _ in range(5)]
        tint = {"bubbles": (150, 220, 255), "stars": (170, 150, 255), "snow": (230, 240, 255),
                "embers": (255, 160, 80), "fireflies": (200, 255, 150)}.get(theme, (255, 220, 170))
        self.bokeh_sprite = _soft_dot(int(70 * sc), tint, 60, 0.0)
        self.shoot = rnd.uniform(0, 20)

    def draw(self, img: Image.Image, t: float, cam_dx=0.0):
        W, H = self.W, self.H
        th = self.theme
        for i, (x, y, z, ph) in enumerate(self.p):
            spr = self.sprites[min(len(self.sprites) - 1, int(z * len(self.sprites) * 0.999))]
            sp = 60 * z * W / 1080
            if th == "bubbles":
                xx, yy = x + 18 * math.sin(t * 1.7 + ph), y - sp * 1.6 * t
            elif th == "snow":
                xx, yy = x + 30 * math.sin(t * 0.8 + ph), y + sp * 1.3 * t
            elif th == "embers":
                xx, yy = x + 25 * math.sin(t * 1.1 + ph), y - sp * 1.2 * t
            elif th == "fireflies":
                xx, yy = x + 60 * math.sin(t * 0.5 + ph), y + 40 * math.cos(t * 0.37 + ph * 2)
            elif th == "stars":
                xx, yy = x, y
            else:
                xx, yy = x + 20 * math.sin(t * 0.4 + ph), y - sp * 0.35 * t
            xx = (xx - cam_dx * z * 1.5) % W
            yy = yy % H
            if th in ("stars", "fireflies"):  # twinkle / glow pulse
                if (math.sin(t * (2.0 + z * 3) + ph * 5) + 1) / 2 < 0.3:
                    continue
            img.alpha_composite(spr, (int(xx), int(yy)))
        if th == "stars":  # an occasional shooting star
            c = (t + self.shoot) % 7.0
            if c < 0.6:
                d = ImageDraw.Draw(img)
                x0, y0 = W * (0.9 - c * 1.2), H * (0.08 + c * 0.25)
                for k in range(12):
                    a = int(220 * (1 - k / 12))
                    d.line([x0 + k * 14, y0 - k * 6, x0 + (k + 1) * 14, y0 - (k + 1) * 6],
                           fill=(255, 255, 255, a), width=max(1, int(4 * (1 - k / 12))))
        for x, y, z in self.bokeh:
            xx = (x - cam_dx * 3.0 * z + 25 * math.sin(t * 0.3 + x)) % (W + 300) - 150
            yy = (y + 15 * math.cos(t * 0.25 + y)) % H
            img.alpha_composite(self.bokeh_sprite, (int(xx), int(yy)))


def light_rays(W, H, color=(255, 245, 210)):
    """Wide texture of soft diagonal god rays; the renderer slides a W-wide window over it."""
    w2 = int(W * 1.6)
    small = Image.new("L", (w2 // 4, H // 4), 0)
    d = ImageDraw.Draw(small)
    rnd = random.Random(7)
    for _ in range(9):
        x = rnd.uniform(0, w2 / 4)
        wdt = rnd.uniform(8, 28) * W / 1080
        d.polygon([(x, 0), (x + wdt, 0), (x + wdt * 3 - H / 10, H / 4), (x - H / 10, H / 4)],
                  fill=int(rnd.uniform(40, 80)))
    small = small.filter(ImageFilter.GaussianBlur(6))
    fade = Image.linear_gradient("L").resize((w2 // 4, H // 4)).point(lambda v: 255 - v)
    small = Image.fromarray((np.asarray(small, np.float32) *
                             (np.asarray(fade, np.float32) / 255) ** 1.5).astype(np.uint8))
    tex = Image.new("RGBA", (w2, H), color + (0,))
    tex.putalpha(small.resize((w2, H), Image.BILINEAR))
    return tex


def grain_frames(W, H, n=4, strength=14, seed=3):
    rnd = np.random.default_rng(seed)
    out = []
    for _ in range(n):
        g = rnd.integers(0, 255, (H // 2, W // 2), dtype=np.uint8)
        a = Image.fromarray(np.full((H // 2, W // 2), strength, np.uint8))
        im = Image.merge("RGBA", [Image.fromarray(g)] * 3 + [a]).resize((W, H), Image.NEAREST)
        out.append(im)
    return out


def vignette_shade(W, H, caption_band=True, landscape=False):
    """Edge vignette + dark band behind captions, as one RGBA overlay."""
    sw, sh = W // 8, H // 8
    yy, xx = np.mgrid[0:sh, 0:sw]
    nx, ny = (xx / sw - 0.5) * 2, (yy / sh - 0.5) * 2
    v = np.clip((np.sqrt(nx ** 2 * 0.8 + ny ** 2 * 0.6) - 0.55) / 0.75, 0, 1) ** 1.6 * 170
    u = yy / sh
    if caption_band:
        lo = 0.62 if landscape else 0.5
        band = np.where(u < lo, 0, 210 * ((u - lo) / (1 - lo)) ** 1.3)
        top = 120 * np.clip((0.16 - u) / 0.16, 0, 1) if not landscape else 0 * u
        v = np.maximum(v, np.maximum(band, top))
    a = Image.fromarray(np.clip(v, 0, 255).astype(np.uint8)).resize((W, H), Image.BILINEAR)
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    img.putalpha(a)
    return img
