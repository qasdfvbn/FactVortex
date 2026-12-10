"""Original sound design, synthesised in code (no samples, no licences, no Content ID).

- ambient_bed(): a soft evolving synth pad + gentle pulse, in a minor key.
- whoosh(), riser(), pop(): accents placed on cuts.
Everything is generated with numpy and written as 44.1 kHz WAV.
"""
import wave
from pathlib import Path

import numpy as np

SR = 44100


def _write(path: Path, x: np.ndarray):
    x = np.clip(x, -1, 1)
    if x.ndim == 1:
        x = np.stack([x, x], axis=1)
    data = (x * 32767).astype("<i2")
    with wave.open(str(path), "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(data.tobytes())


def _env(n, a=0.01, r=0.2):
    t = np.arange(n) / SR
    e = np.minimum(1, t / max(a, 1e-4))
    rel = np.clip((n / SR - t) / max(r, 1e-4), 0, 1)
    return e * rel


def ambient_bed(path: Path, seconds: float, seed: int = 0):
    rng = np.random.default_rng(seed)
    n = int(seconds * SR)
    t = np.arange(n) / SR
    # A-minor-ish progression of pad chords (Hz), each 4 s, slow crossfades
    chords = [[220.0, 261.63, 329.63], [174.61, 220.0, 261.63],
              [196.0, 246.94, 293.66], [164.81, 207.65, 246.94]]
    rng.shuffle(chords)
    out = np.zeros((n, 2))
    seg = 4.0
    for i in range(int(np.ceil(seconds / seg)) + 1):
        ch = chords[i % len(chords)]
        start = int(max(0, (i * seg - 1.0)) * SR)
        end = min(n, int((i + 1) * seg + 1.0) * SR)
        if start >= n:
            break
        tt = t[start:end] - t[start]
        win = np.sin(np.pi * np.clip(tt / (end - start) * SR, 0, 1)) ** 2
        for k, f in enumerate(ch):
            det = 1 + 0.003 * (k - 1)
            l = np.sin(2 * np.pi * f * det * tt) + 0.3 * np.sin(2 * np.pi * 2 * f * tt)
            r = np.sin(2 * np.pi * f / det * tt + 0.7) + 0.3 * np.sin(2 * np.pi * 2 * f * tt + 0.3)
            out[start:end, 0] += l * win * 0.12
            out[start:end, 1] += r * win * 0.12
    # soft sub pulse on every beat (100 bpm)
    beat = 60 / 100
    for b in np.arange(0, seconds, beat):
        s = int(b * SR)
        m = min(n - s, int(0.35 * SR))
        if m <= 0:
            break
        tt = np.arange(m) / SR
        k = np.sin(2 * np.pi * (55 + 40 * np.exp(-tt * 30)) * tt) * np.exp(-tt * 9) * 0.25
        out[s:s + m] += k[:, None]
    # shimmer: high sparkles
    for _ in range(int(seconds * 1.2)):
        s = int(rng.uniform(0, max(0.1, seconds - 1)) * SR)
        m = min(n - s, int(0.8 * SR))
        tt = np.arange(m) / SR
        f = rng.choice([1318.5, 1567.98, 1760.0, 2093.0])
        sp = np.sin(2 * np.pi * f * tt) * np.exp(-tt * 5) * 0.03
        pan = rng.uniform(0.2, 0.8)
        out[s:s + m, 0] += sp * (1 - pan)
        out[s:s + m, 1] += sp * pan
    fade = int(1.5 * SR)
    out[:fade] *= np.linspace(0, 1, fade)[:, None]
    out[-fade:] *= np.linspace(1, 0, fade)[:, None]
    out /= max(1e-6, np.abs(out).max()) / 0.8
    _write(path, out)


def whoosh(path: Path, seconds=0.45, seed=1):
    rng = np.random.default_rng(seed)
    n = int(seconds * SR)
    noise = rng.standard_normal(n)
    # sweep a one-pole low-pass upward then down
    t = np.linspace(0, 1, n)
    cutoff = 0.02 + 0.5 * np.sin(np.pi * t) ** 2
    y = np.zeros(n)
    acc = 0.0
    for i in range(n):
        acc += cutoff[i] * (noise[i] - acc)
        y[i] = acc
    y *= np.sin(np.pi * t) ** 1.5
    pan = np.clip(t, 0, 1)
    out = np.stack([y * (1 - pan * 0.7), y * (0.3 + pan * 0.7)], axis=1)
    out /= np.abs(out).max() / 0.6
    _write(path, out)


def riser(path: Path, seconds=1.2):
    n = int(seconds * SR)
    t = np.arange(n) / SR
    f = 200 * (8 ** (t / seconds))
    ph = 2 * np.pi * np.cumsum(f) / SR
    y = (np.sin(ph) + 0.4 * np.sin(2 * ph)) * (t / seconds) ** 2
    y *= _env(n, 0.05, 0.05)
    _write(path, y / np.abs(y).max() * 0.35)


def pop(path: Path, seconds=0.18):
    n = int(seconds * SR)
    t = np.arange(n) / SR
    y = np.sin(2 * np.pi * (900 - 500 * t / seconds) * t) * np.exp(-t * 28)
    _write(path, y * 0.5)


def build_library(folder: Path):
    folder.mkdir(parents=True, exist_ok=True)
    whoosh(folder / "whoosh.wav")
    riser(folder / "riser.wav")
    pop(folder / "pop.wav")
    return folder


if __name__ == "__main__":
    out = Path("output/sfx")
    build_library(out)
    ambient_bed(out / "bed.wav", 20)
    print("wrote", out)
