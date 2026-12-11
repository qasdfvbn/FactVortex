"""Film finishing on RGBA frames (numpy/OpenCV): filmic tone curve, split-tone grade,
restrained bloom, vignette, grain, plus depth-of-field helpers."""
import cv2
import numpy as np


def _filmic_lut(lift=0.02, gain=1.0, contrast=1.12, tint=(0, 0, 0), sat=1.0):
    x = np.linspace(0, 1, 256)
    y = x * gain
    y = 0.5 + (y - 0.5) * contrast           # contrast around mid grey
    y = y / (1 + 0.18 * y)                    # gentle highlight shoulder
    y = (y - y.min()) / (y.max() - y.min())
    y = lift + (1 - lift) * y
    luts = []
    for ch in range(3):
        # split toning: shadows toward teal, highlights toward warm
        shadow = (1 - x) ** 2 * tint[ch] * 0.06
        luts.append(np.clip((y + shadow) * 255, 0, 255).astype(np.uint8))
    return luts


class Grade:
    PRESETS = {
        "ocean": dict(lift=0.03, contrast=1.10, tint=(-0.6, 0.25, 0.55)),
        "deep": dict(lift=0.015, contrast=1.18, tint=(-0.5, 0.0, 0.7)),
        "space": dict(lift=0.01, contrast=1.15, tint=(-0.2, -0.2, 0.6)),
        "micro": dict(lift=0.02, contrast=1.08, tint=(0.1, -0.2, 0.5)),
        "warm": dict(lift=0.02, contrast=1.08, tint=(0.5, 0.15, -0.4)),
        "neutral": dict(lift=0.02, contrast=1.06, tint=(0, 0, 0)),
    }

    def __init__(self, W, H, seed=5):
        self.W, self.H = W, H
        self.luts = {k: _filmic_lut(**v) for k, v in self.PRESETS.items()}
        yy, xx = np.mgrid[0:H // 4, 0:W // 4]
        nx, ny = (xx / (W // 4) - 0.5) * 2, (yy / (H // 4) - 0.5) * 2
        v = 1 - np.clip((np.sqrt(nx ** 2 * 0.9 + ny ** 2 * 0.55) - 0.6) / 0.9, 0, 1) ** 1.8 * 0.55
        self.vig = cv2.resize(v.astype(np.float32), (W, H))[..., None]
        rng = np.random.default_rng(seed)
        self.grain = [rng.normal(0, 3.2, (H // 2, W // 2)).astype(np.float32) for _ in range(6)]

    def apply(self, rgba, frame_idx, preset="ocean", bloom=0.35):
        rgb = rgba[..., :3]
        lut = self.luts.get(preset, self.luts["neutral"])
        out = np.dstack([cv2.LUT(rgb[..., i], lut[i]) for i in range(3)]).astype(np.float32)
        if bloom > 0:
            small = cv2.resize(out, (self.W // 4, self.H // 4), interpolation=cv2.INTER_AREA)
            bright = np.clip(small - 170, 0, None)
            bright = cv2.GaussianBlur(bright, (0, 0), 9)
            out += cv2.resize(bright, (self.W, self.H)) * bloom
        out *= self.vig
        g = cv2.resize(self.grain[frame_idx % len(self.grain)], (self.W, self.H),
                       interpolation=cv2.INTER_NEAREST)
        out += g[..., None]
        res = np.empty_like(rgba)
        res[..., :3] = np.clip(out, 0, 255).astype(np.uint8)
        res[..., 3] = 255
        return res


def dof(rgba, sigma):
    """Uniform defocus for a background plate (rack focus)."""
    if sigma < 0.3:
        return rgba
    return cv2.GaussianBlur(rgba, (0, 0), sigma)
