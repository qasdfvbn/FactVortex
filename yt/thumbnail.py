"""1280x720 thumbnail: vortex, max three words, high contrast at feed size."""
from pathlib import Path

from PIL import Image, ImageDraw

from . import brand
from .brand import CYAN, NIGHT, WHITE, YELLOW


def make_thumbnail(words, out: Path, accent_index=-1):
    W, H = 1280, 720
    s = 2
    img = brand.radial_background(W * s, H * s, center=(W * s * 0.72, H * s / 2)).convert("RGBA")
    v = brand.vortex_layer((1500, 1500), radius=700, dot=15)
    img.alpha_composite(v, (int(W * s * 0.72) - 750, H * s // 2 - 750))
    d = ImageDraw.Draw(img)
    words = [w.upper() for w in words][:3]
    size = 300
    f = brand.font("anton", size)
    while max(d.textlength(w, font=f) for w in words) > W * s * 0.62 and size > 120:
        size -= 10
        f = brand.font("anton", size)
    lh = size * 1.02
    y0 = H * s / 2 - lh * (len(words) - 1) / 2
    for i, w in enumerate(words):
        col = YELLOW if (i == (accent_index % len(words))) else WHITE
        brand.text_with_glow(img, (90, y0 + i * lh), w, f, col, glow=CYAN if col == WHITE else YELLOW,
                             anchor="lm", blur=24, stroke=8, stroke_fill=NIGHT)
    img.resize((W, H), Image.LANCZOS).convert("RGB").save(out, quality=92)
    return out
