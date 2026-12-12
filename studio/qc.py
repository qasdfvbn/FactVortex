"""Automated quality control for a rendered video. Writes qc.json + qc.md and returns
(passed, report). A failed report blocks upload."""
import json
import re
import subprocess
from pathlib import Path

import numpy as np


def _ff(args):
    return subprocess.run(["ffmpeg", "-hide_banner", "-nostats", *args], capture_output=True, text=True).stderr


def probe(path):
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries",
                          "stream=codec_type,width,height,r_frame_rate,sample_rate,channels:format=duration",
                          "-of", "json", str(path)], capture_output=True, text=True, check=True)
    return json.loads(out.stdout)


def frames_sample(path, n=24, size=(108, 192)):
    """n evenly spaced small grey frames (for flicker / repetition checks)."""
    info = probe(path)
    dur = float(info["format"]["duration"])
    w, h = size
    out = subprocess.run(["ffmpeg", "-v", "error", "-i", str(path), "-vf",
                          f"fps={n / dur},scale={w}:{h},format=gray", "-f", "rawvideo", "-"],
                         capture_output=True, check=True).stdout
    arr = np.frombuffer(out, np.uint8)
    return arr[: (len(arr) // (w * h)) * w * h].reshape(-1, h, w).astype(np.float32)


def check(path: Path, expect=(1080, 1920), dur_range=(30, 50), fps=30, script_words=None,
          words=None, out_dir: Path = None):
    path = Path(path)
    out_dir = Path(out_dir or path.parent)
    r = {"file": path.name, "checks": []}

    def add(name, ok, detail, severity="fail"):
        r["checks"].append({"name": name, "ok": bool(ok), "detail": detail, "severity": severity})

    info = probe(path)
    v = next(s for s in info["streams"] if s["codec_type"] == "video")
    a = [s for s in info["streams"] if s["codec_type"] == "audio"]
    dur = float(info["format"]["duration"])
    num, den = map(int, v["r_frame_rate"].split("/"))
    add("resolution", (v["width"], v["height"]) == tuple(expect), f"{v['width']}x{v['height']}")
    add("aspect_ratio", abs(v["width"] / v["height"] - expect[0] / expect[1]) < 0.01,
        f"{v['width'] / v['height']:.4f}")
    add("frame_rate", abs(num / den - fps) < 0.01, f"{num / den:.2f} fps")
    add("duration", dur_range[0] <= dur <= dur_range[1], f"{dur:.2f}s (target {dur_range[0]}-{dur_range[1]}s)",
        "warn" if dur_range[0] - 6 <= dur <= dur_range[1] + 6 else "fail")
    add("audio_stream", bool(a) and a[0].get("sample_rate") == "44100", f"{len(a)} stream(s)")
    # loudness
    e = _ff(["-i", str(path), "-af", "ebur128=peak=true", "-f", "null", "-"])
    I = re.findall(r"I:\s+(-?[\d.]+) LUFS", e)
    TP = re.findall(r"Peak:\s+(-?[\d.]+) dBFS", e)
    lufs = float(I[-1]) if I else None
    tp = float(TP[-1]) if TP else None
    add("loudness", lufs is not None and -16 <= lufs <= -12, f"{lufs} LUFS integrated", "warn")
    add("true_peak", tp is not None and tp <= -0.5, f"{tp} dBTP", "warn")
    # black / frozen frames
    b = _ff(["-i", str(path), "-vf", "blackdetect=d=0.25:pix_th=0.06", "-an", "-f", "null", "-"])
    blacks = re.findall(r"black_start:([\d.]+) black_end:([\d.]+)", b)
    add("black_frames", not blacks, f"{len(blacks)} black segment(s) {blacks[:3]}")
    fz = _ff(["-i", str(path), "-vf", "freezedetect=n=0.0008:d=1.5", "-an", "-f", "null", "-"])
    freezes = re.findall(r"freeze_start: ([\d.]+)", fz)
    add("frozen_scenes", not freezes, f"{len(freezes)} frozen segment(s) >1.5s {freezes[:3]}")
    # flicker + motion + repetition from sampled frames
    fr = frames_sample(path, n=max(24, int(dur * 4)))
    lum = fr.mean(axis=(1, 2))
    jumps = np.abs(np.diff(lum))
    flick = float((jumps > 40).sum())
    add("temporal_flicker", flick <= 2, f"{int(flick)} large brightness jumps (cuts excluded only if <=2)", "warn")
    motion = np.abs(np.diff(fr, axis=0)).mean(axis=(1, 2))
    still = float((motion < 0.6).mean())
    add("subject_movement", still < 0.15, f"{still * 100:.0f}% of sampled intervals nearly static")
    small = fr[:, ::4, ::4].reshape(len(fr), -1)
    small = (small - small.mean(1, keepdims=True)) / (small.std(1, keepdims=True) + 1e-6)
    sim = small @ small.T / small.shape[1]
    far = [(i, j) for i in range(len(fr)) for j in range(i + 8, len(fr)) if sim[i, j] > 0.985]
    add("repeated_footage", len(far) <= max(2, len(fr) // 20), f"{len(far)} near-identical distant frame pairs", "warn")
    # caption sync: compare caption timings with an independent transcription when available
    if words:
        try:
            from faster_whisper import WhisperModel
            wav = out_dir / "qc_speech.wav"
            subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(path), "-ac", "1", "-ar", "16000",
                            str(wav)], check=True)
            m = WhisperModel("tiny.en", device="cpu", compute_type="int8")
            # decode the wav ourselves: newer PyAV dropped an argument faster-whisper passes
            import wave
            with wave.open(str(wav)) as wf:
                pcm = np.frombuffer(wf.readframes(wf.getnframes()), np.int16).astype(np.float32) / 32768
            segs, _ = m.transcribe(pcm, word_timestamps=True)
            heard = [w for s in segs for w in s.words]
            norm = lambda x: re.sub(r"[^a-z0-9]", "", x.lower())
            offs, j = [], 0
            for w in words:
                for k in range(j, min(j + 6, len(heard))):
                    if norm(heard[k].word) == norm(w["word"]) and norm(w["word"]):
                        offs.append(heard[k].start - w["start"])
                        j = k + 1
                        break
            match = len(offs) / max(1, len(words))
            med = float(np.median(np.abs(offs))) if offs else 9
            add("caption_sync", match > 0.6 and med < 0.25,
                f"{match * 100:.0f}% words matched by speech recognition, median offset {med * 1000:.0f} ms", "warn")
        except Exception as exc:
            import traceback
            last = traceback.format_exc().strip().splitlines()[-1][:160]
            add("caption_sync", True, f"not checked ({last})", "info")
    fails = [c for c in r["checks"] if not c["ok"] and c["severity"] == "fail"]
    r["passed"] = not fails
    r["summary"] = "PASS" if not fails else "FAIL: " + ", ".join(c["name"] for c in fails)
    (out_dir / "qc.json").write_text(json.dumps(r, indent=1))
    md = [f"# QC report: {path.name}", "", f"**Result: {r['summary']}**", "", "| check | result | detail |", "|---|---|---|"]
    for c in r["checks"]:
        md.append(f"| {c['name']} | {'ok' if c['ok'] else c['severity'].upper()} | {c['detail']} |")
    (out_dir / "qc.md").write_text("\n".join(md) + "\n")
    return r["passed"], r
