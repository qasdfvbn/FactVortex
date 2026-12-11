"""Cinematic Short, end to end (each stage cached in output/<id>/ so a rerun resumes):

  python -m studio.make_short content/cinematic/035-octopus-three-hearts.json [--seconds N]

voice -> storyboard -> sound design -> frames (Skia) -> encode -> thumbnail -> QC -> manifest
"""
import argparse
import json
import platform
import subprocess
import sys
import time
from pathlib import Path

import numpy as np

from yt import tts

from . import audio, qc, storyboard
from .director import ShortDirector

ROOT = Path(__file__).resolve().parent.parent


def stage(manifest, name, fn):
    t0 = time.time()
    res = fn()
    manifest["stages"].append({"stage": name, "seconds": round(time.time() - t0, 1)})
    print(f"[{name}] {time.time() - t0:.1f}s", flush=True)
    return res


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("script")
    ap.add_argument("--seconds", type=float, default=None, help="render only the first N seconds")
    ap.add_argument("--voice", default="en-US-AndrewNeural")
    ap.add_argument("--rate", default="-12%")
    a = ap.parse_args()
    script = json.loads(Path(a.script).read_text())
    out = ROOT / "output" / script["id"]
    out.mkdir(parents=True, exist_ok=True)
    man = {"id": script["id"], "started": time.strftime("%Y-%m-%d %H:%M:%S"), "stages": [],
           "host": f"{platform.machine()} {platform.processor() or ''} cpus={__import__('os').cpu_count()}"}
    T0 = time.time()

    def voice():
        w, d, eng = tts.synthesize(script["narration"], out / "voice.mp3", a.voice, a.rate)
        man["voice_engine"] = eng
        return w, d
    words, dur = stage(man, "narration", voice)

    kit = "shots" in script
    sb = stage(man, "storyboard", lambda: (storyboard.build_kit if kit else storyboard.build)(script, words, dur))
    total = dur + 1.4
    sb["duration"] = round(total, 3)
    storyboard.save(sb, out / "storyboard.json")

    def sound():
        sfx = audio.library(out / "sfx")
        audio.score(out / "music.wav", total, seed=len(script["id"]))
        amb = script.get("ambience", "ocean" if not kit else "air")
        audio.ambience(out / "amb.wav", total, amb, seed=3)
        ev = [(s["at"], s["name"], s["vol"]) for sh in sb["shots"] for s in sh["sfx"]]
        ev += audio.heartbeat_events(sb["shots"]) if not kit else []
        man["sfx_events"] = len(ev)
        return audio.mix(out / "voice.mp3", out / "music.wav", out / "amb.wav", sfx, ev, out / "mix.m4a")
    stage(man, "sound_design", sound)

    W, H, fps = 1080, 1920, 30
    render_secs = min(total, a.seconds) if a.seconds else total

    def render():
        if kit:
            from .kit.director import KitDirector
            d = KitDirector(sb, words, W, H, fps)
        else:
            d = ShortDirector(sb, words, W, H, fps)
        n = int(render_secs * fps)
        cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgba",
               "-s", f"{W}x{H}", "-r", str(fps), "-i", "-", "-i", str(out / "mix.m4a"),
               "-t", f"{render_secs:.3f}", "-c:v", "libx264", "-preset", "medium", "-crf", "19",
               "-maxrate", "10M", "-bufsize", "20M", "-pix_fmt", "yuv420p", "-c:a", "copy", "-movflags", "+faststart", str(out / "video.mp4")]
        p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
        t0 = time.time()
        for i in range(n):
            p.stdin.write(d.frame(i / fps, i).tobytes())
            if i % (fps * 5) == 0:
                print(f"[render] {i / fps:.0f}s / {render_secs:.0f}s  ({(time.time() - t0) / max(1, i):.3f} s/frame)", flush=True)
        p.stdin.close()
        if p.wait():
            raise SystemExit("ffmpeg failed")
        man["frames"] = n
        man["sec_per_frame"] = round((time.time() - t0) / max(1, n), 3)
        return d
    d = stage(man, "render+encode", render)

    def thumb():
        from PIL import Image, ImageDraw
        from yt import brand
        if kit:
            k = script.get("thumb_shot", min(2, len(sb["shots"]) - 1))
            sh = sb["shots"][k]
            fr, _ = d.render_shot(k, sh["start"] + (sh["end"] - sh["start"]) * 0.6)
            fr = d.grade.apply(np.ascontiguousarray(fr), 0, sh["spec"].get("grade", "neutral"))
        else:
            k = next((i for i, s in enumerate(sb["shots"]) if s["event"] == "xray_systemic"), 0)
            t = (sb["shots"][k]["start"] + sb["shots"][k]["end"]) / 2
            fr = d._world(d.params(k, t), t, k)
            fr = d.grade.apply(np.ascontiguousarray(fr), 0, "ocean")
        im = Image.fromarray(fr[..., :3]).crop((0, 300, 1080, 300 + 1080 * 720 // 1280 * 2)).resize((1280, 720))
        im = im.convert("RGBA")
        f = brand.font("anton", 150)
        for i, wd in enumerate(script.get("thumbnail_text", [])[:2]):
            brand.text_with_glow(im, (60, 200 + i * 170), wd, f, (255, 212, 0) if i else (255, 255, 255),
                                 glow=(0, 229, 255), anchor="lm", blur=18, stroke=8, stroke_fill=(8, 8, 32))
        im.convert("RGB").save(out / "thumbnail.png")
    stage(man, "thumbnail", thumb)

    ok, rep = stage(man, "quality_control", lambda: qc.check(
        out / "video.mp4", (W, H), ((20, 59) if kit else (30, 50)) if not a.seconds else (1, 999), fps, words=words, out_dir=out))
    man["qc"] = rep["summary"]
    man["total_seconds"] = round(time.time() - T0, 1)
    man["tools"] = {"render": "skia-python (CPU raster)", "grade": "OpenCV/NumPy", "voice": man.get("voice_engine"),
                    "sound": "NumPy/SciPy synthesis + ffmpeg sidechain/loudnorm", "encode": "ffmpeg libx264",
                    "qc": "ffprobe, ebur128, blackdetect, freezedetect, faster-whisper"}
    man["licenses"] = {"fonts": "SIL OFL (Anton, Montserrat)", "music_sfx": "original, generated in code",
                       "visuals": "original procedural animation", "voice": "Microsoft Edge neural TTS"}
    (out / "manifest.json").write_text(json.dumps(man, indent=1))
    meta = {"title": script["title"], "description": script["description"] + "\n\nSources:\n" + "\n".join(script["sources"]) + "\n\n" + script.get("hashtags", "#shorts #science #facts"),
            "tags": script["tags"]}
    (out / "meta.json").write_text(json.dumps(meta, indent=1))
    print(json.dumps({"qc": rep["summary"], "total_s": man["total_seconds"]}))
    sys.exit(0 if ok else 2)


if __name__ == "__main__":
    main()
