"""Produce (and optionally upload) the next Short in content/queue.

  python -m yt.run                 # make the next video into output/<id>/
  python -m yt.run --upload        # ...and upload it (needs YT_* secrets)
  python -m yt.run --id 001-you-glow
"""
import argparse
import json
import os
import shutil
from pathlib import Path

from . import metadata, sound, tts, visuals
from .render import mix_audio, render_video
from .thumbnail import make_thumbnail

ROOT = Path(__file__).resolve().parent.parent
QUEUE, DONE, OUT = ROOT / "content/queue", ROOT / "content/done", ROOT / "output"


def next_script(script_id=None):
    files = sorted(QUEUE.glob("*.json"))
    if script_id:
        files = [f for f in files if f.stem == script_id]
    if not files:
        raise SystemExit("Queue is empty — add scripts to content/queue/")
    return files[0]


def make(path: Path):
    cfg = json.loads((ROOT / "config.json").read_text())
    script = json.loads(path.read_text())
    out = OUT / script["id"]
    out.mkdir(parents=True, exist_ok=True)

    text = " ".join(b["text"] for b in script["beats"])
    words, dur, engine = tts.synthesize(text, out / "voice.mp3", cfg["voice"], cfg["voice_rate"])
    print(f"[voice] {engine}, {dur:.1f}s, {len(words)} words")

    sfx = sound.build_library(out / "sfx")
    sound.ambient_bed(out / "sfx" / "bed.wav", dur + 2, seed=len(script["id"]))

    from .render import map_beats
    starts = [b["start"] for b in map_beats(script["beats"], words)]
    mix_audio(out / "voice.mp3", out / "sfx" / "bed.wav", sfx, starts, out / "mix.m4a")

    scenes = visuals.make_scenes(script, out / "scenes")
    palette = sum(map(ord, script["id"]))
    render_video(cfg, script, words, dur, out / "mix.m4a", out / "video.mp4", palette, scenes)
    make_thumbnail(script.get("thumbnail_text", ["FACT"]), out / "thumbnail.png")
    meta = metadata.build(script)
    (out / "meta.json").write_text(json.dumps(meta, indent=1, ensure_ascii=False))
    print("[done]", out / "video.mp4")
    return out, meta


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--upload", action="store_true")
    ap.add_argument("--id")
    a = ap.parse_args()
    path = next_script(a.id)
    out, meta = make(path)
    if a.upload:
        from .upload import upload
        upload(out / "video.mp4", meta, out / "thumbnail.png")
        DONE.mkdir(exist_ok=True)
        shutil.move(str(path), DONE / path.name)


if __name__ == "__main__":
    main()
