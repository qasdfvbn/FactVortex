"""Original sound design synthesised with numpy (no licensing risk):
underwater ambience, cinematic score bed, heartbeats, whoosh/riser/impact/blip/pop,
then an ffmpeg mix: narration on top, music ducked under the voice (sidechain),
loudness normalised to -14 LUFS / -1.5 dBTP."""
import subprocess
import wave
from pathlib import Path

import numpy as np

SR = 44100


def _write(path, x):
    x = np.clip(x, -1, 1)
    if x.ndim == 1:
        x = np.stack([x, x], 1)
    with wave.open(str(path), "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((x * 32767).astype(np.int16).tobytes())
    return path


def _lp(x, cutoff):
    """One-pole low-pass (vectorised via IIR in a loop-free way using cumulative filter)."""
    from scipy.signal import butter, sosfilt
    sos = butter(2, cutoff / (SR / 2), output="sos")
    return sosfilt(sos, x, axis=0)


def _hp(x, cutoff):
    from scipy.signal import butter, sosfilt
    sos = butter(2, cutoff / (SR / 2), btype="high", output="sos")
    return sosfilt(sos, x, axis=0)


def underwater(path, seconds, seed=0, depth=0.5):
    rng = np.random.default_rng(seed)
    n = int(seconds * SR)
    t = np.arange(n) / SR
    noise = rng.normal(0, 1, (n, 2))
    rumble = _lp(noise, 180 - 100 * depth) * 2.2
    swell = 0.6 + 0.4 * np.sin(2 * np.pi * t / 7.3)[:, None]
    x = rumble * swell
    # sparse bubble blips: short rising sine chirps
    for _ in range(int(seconds * 0.8)):
        s = int(rng.uniform(0, max(1, n - SR // 4)))
        L = int(SR * rng.uniform(0.03, 0.08))
        tt = np.arange(L) / SR
        f = rng.uniform(500, 1400)
        ch = np.sin(2 * np.pi * (f * tt + 3000 * tt * tt)) * np.exp(-tt * 60) * rng.uniform(0.05, 0.15)
        x[s:s + L, int(rng.integers(0, 2))] += ch
    return _write(path, x / (np.abs(x).max() + 1e-9) * 0.5)


def ambience(path, seconds, kind="ocean", seed=0):
    """Bed under the score: ocean (underwater), air (soft wind), space (deep drone), room."""
    if kind == "ocean":
        return underwater(path, seconds, seed)
    rng = np.random.default_rng(seed)
    n = int(seconds * SR)
    t = np.arange(n) / SR
    noise = rng.normal(0, 1, (n, 2))
    if kind == "space":
        x = _lp(noise, 90) * 3 + 0.25 * np.sin(2 * np.pi * 41 * t)[:, None] * (0.6 + 0.4 * np.sin(2 * np.pi * t / 9))[:, None]
    elif kind == "room":
        x = _lp(noise, 300) * 1.2
    else:  # air: band-limited wind that swells
        x = _hp(_lp(noise, 900), 120) * (0.5 + 0.5 * np.sin(2 * np.pi * t[:, None] / 6.1 + np.array([0, 1.3])[None, :]) ** 2)
    return _write(path, x / (np.abs(x).max() + 1e-9) * 0.45)


def score(path, seconds, seed=0, mood="wonder", bpm=72):
    """Slow evolving pad (minor 9th voicings) + soft sub pulse + sparkle arpeggio."""
    rng = np.random.default_rng(seed)
    n = int(seconds * SR)
    t = np.arange(n) / SR
    roots = [50, 46, 43, 48] if mood != "tense" else [45, 46, 45, 41]   # MIDI: D, A#, G, C
    chord = [0, 3, 7, 10, 14]
    bar = 60 / bpm * 4
    out = np.zeros((n, 2))
    for i in range(int(seconds / bar) + 1):
        a, b = int(i * bar * SR), min(n, int((i + 1) * bar * SR) + SR)
        if a >= n:
            break
        tt = t[a:b] - t[a]
        env = np.minimum(1, tt / 1.6) * np.minimum(1, (b - a) / SR - tt) ** 0.5
        root = roots[i % len(roots)]
        for k, iv in enumerate(chord):
            f = 440 * 2 ** ((root + iv - 69 + (12 if k > 2 else 0)) / 12)
            for det, ch in ((-0.15, 0), (0.15, 1)):
                v = (np.sin(2 * np.pi * (f + det) * tt) + 0.3 * np.sin(4 * np.pi * (f + det) * tt)) * 0.06
                out[a:b, ch] += v * env
        # sub pulse on beats
        for beat in range(4):
            s = a + int(beat * bar / 4 * SR)
            L = int(0.5 * SR)
            if s + L < n:
                tb = np.arange(L) / SR
                out[s:s + L] += (np.sin(2 * np.pi * 440 * 2 ** ((root - 24 - 69) / 12) * tb) * np.exp(-tb * 6) * 0.12)[:, None]
        # sparkle arpeggio (sparse, high)
        for s8 in range(8):
            if rng.random() < 0.45:
                s = a + int(s8 * bar / 8 * SR)
                L = int(0.6 * SR)
                if s + L < n:
                    f = 440 * 2 ** ((root + 24 + chord[rng.integers(0, 5)] - 69) / 12)
                    tb = np.arange(L) / SR
                    out[s:s + L, int(rng.integers(0, 2))] += np.sin(2 * np.pi * f * tb) * np.exp(-tb * 5) * 0.035
    out = _lp(out, 5000)
    fade = np.minimum(1, t / 1.5) * np.minimum(1, (seconds - t) / 2.0)
    return _write(path, out * fade[:, None] / (np.abs(out).max() + 1e-9) * 0.7)


def heartbeat(path):
    """One 'lub-dub' (two low thumps)."""
    L = int(0.6 * SR)
    t = np.arange(L) / SR
    x = np.zeros(L)
    for off, f, amp in ((0.0, 55, 1.0), (0.22, 48, 0.7)):
        tt = np.clip(t - off, 0, None)
        x += np.where(t >= off, np.sin(2 * np.pi * f * tt * (1 - 0.3 * tt)) * np.exp(-tt * 18) * amp, 0)
    return _write(path, _lp(x, 300) * 0.9)


def impact(path):
    L = int(1.2 * SR)
    t = np.arange(L) / SR
    rng = np.random.default_rng(4)
    x = np.sin(2 * np.pi * 42 * t) * np.exp(-t * 4) + _lp(rng.normal(0, 1, L), 900) * np.exp(-t * 9) * 0.4
    return _write(path, x / np.abs(x).max() * 0.8)


def blip(path):
    L = int(0.25 * SR)
    t = np.arange(L) / SR
    x = np.sin(2 * np.pi * (1200 * t + 900 * t * t)) * np.exp(-t * 22) * 0.4
    x += np.sin(2 * np.pi * 1800 * t) * np.exp(-t * 30) * 0.2
    return _write(path, x)


def whoosh(path, seconds=0.7, seed=2):
    rng = np.random.default_rng(seed)
    L = int(seconds * SR)
    t = np.arange(L) / SR
    env = np.sin(np.pi * t / seconds) ** 2
    x = _lp(rng.normal(0, 1, (L, 2)), 1600) * env[:, None]
    pan = np.linspace(0, 1, L)
    x[:, 0] *= 1 - pan * 0.6
    x[:, 1] *= 0.4 + pan * 0.6
    return _write(path, x / np.abs(x).max() * 0.6)


def riser(path, seconds=1.6):
    L = int(seconds * SR)
    t = np.arange(L) / SR
    f = 200 + 900 * (t / seconds) ** 2
    rng = np.random.default_rng(9)
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) * 0.25 + _hp(rng.normal(0, 1, L), 2500) * 0.15
    return _write(path, x * (t / seconds) ** 1.5)


def pop(path):
    L = int(0.2 * SR)
    t = np.arange(L) / SR
    return _write(path, np.sin(2 * np.pi * (600 - 300 * t) * t) * np.exp(-t * 30) * 0.5)


LIB = {"heartbeat": heartbeat, "impact": impact, "blip": blip, "whoosh": whoosh,
       "riser": riser, "pop": pop}


def library(folder: Path):
    folder.mkdir(parents=True, exist_ok=True)
    for name, fn in LIB.items():
        p = folder / f"{name}.wav"
        if not p.exists():
            fn(p)
    return folder


def heartbeat_events(shots, rate=0.9):
    """Heartbeat sounds locked to the visual heart contraction (phase 0 = systole) for the
    shots where the hearts are on screen."""
    ev = []
    for s in shots:
        if s["event"] in ("xray_branchial", "xray_systemic"):
            k = int(s["start"] * rate) + 1
            while k / rate < s["end"]:
                ev.append((k / rate - 0.02, "heartbeat", 0.55))
                k += 1
    return ev


VOICE_CHAIN = ("highpass=f=75,equalizer=f=250:t=q:w=1.2:g=-2.5,equalizer=f=3200:t=q:w=1.0:g=3,"
               "acompressor=threshold=0.1:ratio=2.5:attack=8:release=120:makeup=1.4")
# the beds lose their rumble and step aside in the band the words live in (1-4 kHz)
BED_CHAIN = "highpass=f=110,equalizer=f=2400:t=q:w=1.2:g=-5"
DUCK = "sidechaincompress=threshold=0.015:ratio=10:attack=15:release=400"


def mix(voice: Path, music: Path, amb: Path, sfx_dir: Path, events, out: Path,
        music_gain=0.32, amb_gain=0.14):
    """voice (cleaned) + music and ambience ducked under it + timed sfx -> AAC, -14 LUFS."""
    inputs = ["-i", str(voice), "-i", str(music), "-i", str(amb)]
    fl = [f"[0:a]{VOICE_CHAIN},asplit=3[v][vk][vk2]",
          f"[1:a]volume={music_gain},{BED_CHAIN}[m]", f"[2:a]volume={amb_gain},{BED_CHAIN}[a]",
          f"[m][vk]{DUCK}[md]", f"[a][vk2]{DUCK}[amb]"]
    labels = ["[v]", "[md]", "[amb]"]
    for k, (at, name, vol) in enumerate(events, start=3):
        inputs += ["-i", str(sfx_dir / f"{name}.wav")]
        ms = max(0, int(at * 1000))
        fl.append(f"[{k}:a]adelay={ms}|{ms},volume={vol}[s{k}]")
        labels.append(f"[s{k}]")
    fl.append("".join(labels) + f"amix=inputs={len(labels)}:duration=longest:normalize=0[out]")
    raw = Path(out).with_suffix(".premix.wav")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", *inputs, "-filter_complex", ";".join(fl),
                    "-map", "[out]", "-ar", "44100", str(raw)], check=True)
    return loudnorm(raw, out)


def loudnorm(src, out, I=-14.0, TP=-1.5, LRA=11):
    """Two-pass EBU R128 normalisation (accurate on short clips, unlike a single pass)."""
    import json as _json
    import re as _re
    r = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(src), "-af",
                        f"loudnorm=I={I}:TP={TP}:LRA={LRA}:print_format=json", "-f", "null", "-"],
                       capture_output=True, text=True)
    m = _json.loads(_re.search(r"\{[^{}]*\}", r.stderr[r.stderr.rfind("[Parsed_loudnorm"):]).group(0))
    af = (f"loudnorm=I={I}:TP={TP}:LRA={LRA}:measured_I={m['input_i']}:measured_TP={m['input_tp']}:"
          f"measured_LRA={m['input_lra']}:measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(src), "-af", af, "-ar", "44100",
                    "-c:a", "aac", "-b:a", "192k", str(out)], check=True)
    return out
