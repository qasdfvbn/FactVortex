"""Fact Vortex brand kit: colours, fonts and the vortex artwork.

Run `python -m yt.brand` to (re)build the channel avatar and banner into
assets/brand/.
"""
import math
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parent.parent
FONTS = ROOT / "assets" / "fonts"
BRAND_DIR = ROOT / "assets" / "brand"

# Palette: deep-space night, electric cyan, violet, signal yellow.
NIGHT = (8, 8, 32)
INDIGO = (26, 12, 74)
VIOLET = (123, 47, 247)
CYAN = (0, 229, 255)
YELLOW = (255, 212, 0)
WHITE = (255, 255, 255)


def font(name: str, size: int, weight: str = "Black") -> ImageFont.FreeTypeFont:
    if name == "anton":
        return ImageFont.truetype(str(FONTS / "Anton-Regular.ttf"), size)
    f = ImageFont.truetype(str(FONTS / "Montserrat.ttf"), size)
    f.set_variation_by_name(weight)
    return f


def lerp(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(len(a)))


def radial_background(w, h, inner=INDIGO, outer=NIGHT, center=None):
    """Radial gradient, computed small then upscaled (fast and smooth)."""
    cx, cy = center or (w / 2, h / 2)
    sw, sh = max(1, w // 8), max(1, h // 8)
    small = Image.new("RGB", (sw, sh))
    px = small.load()
    maxd = math.hypot(max(cx, w - cx), max(cy, h - cy))
    for y in range(sh):
        for x in range(sw):
            d = math.hypot(x * 8 - cx, y * 8 - cy) / maxd
            px[x, y] = lerp(inner, outer, min(1.0, d ** 0.8))
    return small.resize((w, h), Image.BICUBIC)


def vortex_layer(size, radius, arms=4, turns=1.6, dot=14, rotation=0.0,
                 colors=(CYAN, VIOLET)):
    """Transparent RGBA layer with a glowing spiral vortex centred in it."""
    w, h = size
    layer = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    cx, cy = w / 2, h / 2
    steps = 240
    for arm in range(arms):
        base = rotation + arm * 2 * math.pi / arms
        for i in range(steps):
            t = i / steps                      # 0 = centre, 1 = rim
            r = radius * (0.12 + 0.88 * t)
            a = base + turns * 2 * math.pi * t
            x, y = cx + r * math.cos(a), cy + r * math.sin(a)
            s = dot * (0.25 + 0.95 * t)
            col = lerp(colors[0], colors[1], t)
            alpha = int(255 * (0.35 + 0.65 * (1 - abs(0.55 - t) / 0.55)))
            d.ellipse([x - s, y - s, x + s, y + s], fill=col + (max(40, alpha),))
    glow = layer.filter(ImageFilter.GaussianBlur(dot * 1.6))
    out = Image.alpha_composite(glow, glow)
    return Image.alpha_composite(out, layer)


def text_with_glow(img, xy, text, fnt, fill, glow=None, anchor="mm", blur=18,
                   stroke=0, stroke_fill=None):
    glow = glow or fill
    layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ImageDraw.Draw(layer).text(xy, text, font=fnt, fill=glow + (255,), anchor=anchor,
                               stroke_width=stroke + 4)
    layer = layer.filter(ImageFilter.GaussianBlur(blur))
    img.alpha_composite(layer)
    ImageDraw.Draw(img).text(xy, text, font=fnt, fill=fill, anchor=anchor,
                             stroke_width=stroke, stroke_fill=stroke_fill)


def make_avatar(path: Path, size=800):
    s = size * 2  # supersample
    img = radial_background(s, s).convert("RGBA")
    img.alpha_composite(vortex_layer((s, s), radius=s * 0.46, dot=s * 0.012))
    # dark core so the monogram reads at 48px
    core = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    ImageDraw.Draw(core).ellipse([s * .27, s * .27, s * .73, s * .73], fill=NIGHT + (235,))
    img.alpha_composite(core.filter(ImageFilter.GaussianBlur(s * 0.02)))
    f = font("anton", int(s * 0.36))
    text_with_glow(img, (s * 0.43, s * 0.5), "F", f, WHITE, glow=CYAN, blur=s * 0.015)
    text_with_glow(img, (s * 0.585, s * 0.5), "V", f, YELLOW, glow=YELLOW, blur=s * 0.015)
    img.resize((size, size), Image.LANCZOS).convert("RGB").save(path, quality=95)


def make_banner(path: Path):
    # 2560x1440; the area visible on every device is the centre 1546x423.
    W, H = 2560, 1440
    img = radial_background(W, H, center=(W / 2, H / 2)).convert("RGBA")
    # stars
    import random
    rnd = random.Random(7)
    d = ImageDraw.Draw(img)
    for _ in range(420):
        x, y, r = rnd.randrange(W), rnd.randrange(H), rnd.choice([1, 1, 1, 2, 2, 3])
        d.ellipse([x - r, y - r, x + r, y + r], fill=(255, 255, 255, rnd.randrange(60, 200)))
    # two vortices framing the safe area
    vl = vortex_layer((1000, 1000), radius=430, dot=11, rotation=0.6)
    vr = vortex_layer((1000, 1000), radius=430, dot=11, rotation=2.2, colors=(VIOLET, CYAN))
    img.alpha_composite(vl, (W // 2 - 1080 - 500, H // 2 - 500))
    img.alpha_composite(vr, (W // 2 + 1080 - 500, H // 2 - 500))
    # soft dark band behind the safe area keeps the title readable
    band = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(band).rounded_rectangle([W / 2 - 860, H / 2 - 260, W / 2 + 860, H / 2 + 260],
                                           radius=200, fill=NIGHT + (200,))
    img.alpha_composite(band.filter(ImageFilter.GaussianBlur(70)))
    # safe-area content
    title = font("anton", 190)
    tw = d.textlength("FACT ", font=title)
    vw = d.textlength("VORTEX", font=title)
    x0 = W / 2 - (tw + vw) / 2
    text_with_glow(img, (x0, H / 2 - 40), "FACT", title, WHITE, glow=CYAN, anchor="lm", blur=22)
    text_with_glow(img, (x0 + tw, H / 2 - 40), "VORTEX", title, YELLOW, anchor="lm", blur=22)
    sub = font("montserrat", 44, "Bold")
    ImageDraw.Draw(img).text((W / 2, H / 2 + 120), "MIND-BLOWING FACTS  •  NEW SHORTS DAILY",
                             font=sub, fill=(200, 235, 255), anchor="mm")
    img.convert("RGB").save(path, quality=95)


def main():
    BRAND_DIR.mkdir(parents=True, exist_ok=True)
    make_avatar(BRAND_DIR / "avatar.png")
    make_banner(BRAND_DIR / "banner.png")
    print("wrote", BRAND_DIR / "avatar.png", BRAND_DIR / "banner.png")


if __name__ == "__main__":
    main()
