"""Text-to-speech with per-word timings.

Primary engine: edge-tts (free Microsoft neural voices, no API key).
Fallback: espeak-ng (offline, robotic) with estimated word timings, so the
pipeline can still be tested on machines that cannot reach the edge-tts server.
"""
import asyncio
import time
import json
import re
import shutil
import subprocess
from pathlib import Path


def _probe_duration(path: Path) -> float:
    out = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration",
         "-of", "default=nw=1:nk=1", str(path)],
        capture_output=True, text=True, check=True,
    )
    return float(out.stdout.strip())


async def _edge(text: str, voice: str, rate: str, audio_path: Path):
    import edge_tts

    comm = edge_tts.Communicate(text, voice, rate=rate, boundary="WordBoundary")
    words = []
    with open(audio_path, "wb") as f:
        async for chunk in comm.stream():
            if chunk["type"] == "audio":
                f.write(chunk["data"])
            elif chunk["type"] == "WordBoundary":
                start = chunk["offset"] / 1e7
                words.append({"word": chunk["text"], "start": start,
                              "end": start + chunk["duration"] / 1e7})
    return words


def _espeak(text: str, audio_path: Path):
    wav = audio_path.with_suffix(".wav")
    subprocess.run(["espeak-ng", "-v", "en-us", "-s", "165", "-w", str(wav), text],
                   check=True)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(wav),
                    "-b:a", "160k", str(audio_path)], check=True)
    wav.unlink()
    total = _probe_duration(audio_path)
    tokens = text.split()
    # Spread time by character weight (+ pauses after punctuation).
    weights = [len(t) + 2 + (4 if re.search(r"[.!?]$", t) else 2 if t.endswith(",") else 0)
               for t in tokens]
    scale = total / sum(weights)
    words, t = [], 0.0
    for tok, w in zip(tokens, weights):
        d = w * scale
        words.append({"word": tok, "start": t, "end": t + d * 0.85})
        t += d
    return words


def attach_punctuation(words, text):
    """edge-tts word boundaries drop punctuation; copy it back from the script text."""
    def norm(x):
        return "".join(ch for ch in x.lower() if ch.isalnum())

    tokens = text.split()
    ti = 0
    for w in words:
        nw = norm(w["word"])
        j = ti
        while j < len(tokens) and j < ti + 4 and nw and nw not in norm(tokens[j]):
            j += 1
        if j < len(tokens) and j < ti + 4:
            tok = tokens[j]
            if norm(tok).endswith(nw) and tok[-1] in ".,!?;:" and not w["word"].endswith(tok[-1]):
                w["word"] += tok[-1]
            ti = j + 1 if norm(tok).endswith(nw) else j
    return words


_EDGE_DOWN = [False]


def synthesize(text: str, audio_path: Path, voice: str, rate: str = "+0%"):
    """Write narration to audio_path (mp3); return (words, duration, engine)."""
    audio_path = Path(audio_path)
    engine = "edge-tts"
    try:
        # the neural voice is retried with back-off: a dropped connection is usually momentary
        waits = (0,) if _EDGE_DOWN[0] else (0, 3, 8, 20, 45)   # once it is clearly down, don't keep waiting
        for k, wait in enumerate(waits):
            time.sleep(wait)
            try:
                words = asyncio.run(_edge(text, voice, rate, audio_path))
                if not words or audio_path.stat().st_size == 0:
                    raise RuntimeError("edge-tts returned no audio")
                break
            except Exception as exc:
                print(f"[tts] edge-tts attempt {k + 1} failed ({exc.__class__.__name__})")
                if k == len(waits) - 1:
                    _EDGE_DOWN[0] = True
                    raise
    except Exception as exc:  # network blocked, service change, ...
        if not shutil.which("espeak-ng"):
            raise
        print(f"[tts] edge-tts failed ({exc.__class__.__name__}); using espeak-ng fallback")
        engine = "espeak-ng"
        words = _espeak(text, audio_path)
    audio_path.with_suffix(".engine").write_text(engine)   # publishers refuse the robotic fallback
    words = attach_punctuation(words, text)
    duration = _probe_duration(audio_path)
    audio_path.with_suffix(".words.json").write_text(json.dumps(words, indent=1))
    return words, duration, engine
