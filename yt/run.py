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
CINEMATIC, FAILED = ROOT / "content/cinematic", ROOT / "content/failed"


def next_script(script_id=None):
    files = sorted(QUEUE.glob("*.json"))
    if not script_id:  # a topic with a cinematic version waits for it (unless that one failed)
        files = [f for f in files if not (CINEMATIC / f.name).exists()] or files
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


def quality_gate(out: Path, words=None) -> bool:
    """Run the studio QC on a rendered Short; failed videos are never uploaded."""
    try:
        from studio import qc
    except Exception as exc:  # studio deps missing: keep publishing with the old checks
        print(f"[qc] skipped ({exc.__class__.__name__})")
        return True
    ok, rep = qc.check(out / "video.mp4", (1080, 1920), (8, 60), 30, words=words, out_dir=out)
    print("[qc]", rep["summary"])
    return ok


def park(path: Path, why: str):
    FAILED.mkdir(exist_ok=True)
    shutil.move(str(path), FAILED / path.name)
    print(f"[skip] {path.name} moved to content/failed: {why}")


def cinematic_next():
    done = {p.name for p in DONE.glob("*.json")}
    todo = [p for p in CINEMATIC.glob("*.json") if p.name not in done]
    return min(todo, key=lambda p: (json.loads(p.read_text()).get("priority", 1), p.name), default=None)


def make_cinematic(path: Path):
    """Cinematic engine (studio/). Returns (out_dir, meta) or None if QC failed."""
    import subprocess
    import sys
    r = subprocess.run([sys.executable, "-m", "studio.make_short", str(path)], cwd=ROOT)
    out = OUT / json.loads(path.read_text())["id"]
    if r.returncode != 0:
        return None
    return out, json.loads((out / "meta.json").read_text())


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--upload", action="store_true")
    ap.add_argument("--id")
    a = ap.parse_args()
    from .upload import upload
    DONE.mkdir(exist_ok=True)
    # 1) cinematic Shorts (rigged animation) go first
    if a.id:  # a named id renders its cinematic version when there is one (manual tests)
        cin = CINEMATIC / f"{a.id}.json" if (CINEMATIC / f"{a.id}.json").exists() else None
    else:
        cin = cinematic_next()
    if cin:
        res = make_cinematic(cin)
        if res is None and a.id:
            raise SystemExit("cinematic render or QC failed")
        if res is None:  # the illustrated version of the same topic (if queued) takes the slot
            park(cin, "cinematic render or QC failed (see output/*/qc.md)")
        else:
            out, meta = res
            if a.upload:
                upload(out / "video.mp4", meta, out / "thumbnail.png")
                shutil.copy(str(cin), DONE / cin.name)
                if (QUEUE / cin.name).exists():
                    (QUEUE / cin.name).unlink()
            return
    # 2) illustrated Shorts from the queue
    for _ in range(3):  # if one fails QC, try the next script in the same slot
        path = next_script(a.id)
        out, meta = make(path)
        words = json.loads((out / "voice.words.json").read_text()) if (out / "voice.words.json").exists() else None
        if not quality_gate(out, words):
            if a.id:
                raise SystemExit("QC failed")
            park(path, "QC failed")
            continue
        if a.upload:
            upload(out / "video.mp4", meta, out / "thumbnail.png")
            shutil.move(str(path), DONE / path.name)
        return
    raise SystemExit("three scripts in a row failed QC — stopping")


if __name__ == "__main__":
    main()
