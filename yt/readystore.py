"""Ready store: final renders that passed every check, kept until their slot.

A Short, a documentary or a documentary Short can be rendered days ahead (prerender.yml).
Its files are packed into one tar and kept as an asset of the GitHub release "ready-media"
(release assets do not expire, unlike workflow artifacts). The record content/ready/<id>.json
says what was checked, when, by which run, and which script it was made from.

At the slot the publishing job uses the stored copy instead of rendering again, but only if
  * the script still produces the same video (same narration, footage plan, thumbnail text:
    `video_key`; titles, descriptions, links and times may change and are rebuilt at publish);
  * the tar's sha256 matches the record (the file is exactly the one that was checked);
  * the record says QC PASS and natural voice.
Otherwise it renders as before. Nothing here publishes anything."""
import hashlib
import json
import os
import subprocess
import tarfile
import tempfile
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
READY = ROOT / "content" / "ready"
RELEASE = "ready-media"
# what changes the picture or the sound (everything else is metadata, rebuilt at publish time)
VIDEO_FIELDS = ("id", "beats", "media", "thumbnail_text", "shots", "ambience", "chapters", "engine",
                "series_style", "style")
FILES = {
    "short": ["video.mp4", "thumbnail.png", "meta.json", "qc.md", "qc.json", "voice.engine",
              "voice.words.json", "script.used.json", "photos/credits.json", "cover.png", "cover.json"],
    "creative": ["video.mp4", "thumbnail.png", "meta.json", "qc.md", "qc.json", "voice.engine",
                 "voice.words.json", "script.used.json", "photos/credits.json", "cover.png", "cover.json"],
    "doc-short": ["video.mp4", "thumbnail.png", "meta.json", "qc.md", "qc.json", "voice.engine",
                  "voice.words.json", "script.used.json", "photos/credits.json", "cover.png", "cover.json"],
    "documentary": ["video.mp4", "thumbnail.png", "meta.json", "qc.md", "manifest.json", "credits.json",
                    "chapters.txt"],
}


def video_key(script: dict) -> str:
    keep = {k: script.get(k) for k in VIDEO_FIELDS if k in script}
    return hashlib.sha256(json.dumps(keep, sort_keys=True, ensure_ascii=False).encode()).hexdigest()[:20]


def record_path(sid):
    return READY / f"{sid}.json"


def record(sid):
    p = record_path(sid)
    try:
        return json.loads(p.read_text()) if p.exists() else None
    except ValueError:
        return None


def is_ready(script: dict):
    """The record when a stored copy exists for exactly this video, else None."""
    r = record(script.get("id", ""))
    if r and r.get("video_key") == video_key(script) and r.get("qc") == "PASS" and r.get("asset"):
        return r
    return None


def _sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def _gh(*args):
    return subprocess.run(["gh", *args], capture_output=True, text=True)


def pack(out: Path, kind: str, dest: Path) -> Path:
    """One tar with the files a later publish needs (missing optional files are skipped)."""
    need = {"video.mp4", "thumbnail.png", "meta.json"}
    with tarfile.open(dest, "w") as t:
        for f in FILES[kind]:
            p = out / f
            if p.exists():
                t.add(p, arcname=f)
            elif f in need:
                raise FileNotFoundError(f"{f} missing in {out}")
    return dest


def store(script: dict, out: Path, kind: str, checks: dict, log=print):
    """Pack + upload as a release asset + write the record. Returns the record (not committed:
    the caller commits content/ready/)."""
    sid = script["id"]
    with tempfile.TemporaryDirectory() as tmp:
        tar = pack(out, kind, Path(tmp) / f"{sid}.tar")
        digest, size = _sha256(tar), tar.stat().st_size
        if _gh("release", "view", RELEASE).returncode != 0:
            _gh("release", "create", RELEASE, "--title", "Ready media (final renders that passed QC)",
                "--notes", "Final videos rendered ahead of their slot. Each asset is used once, at its slot, "
                "then deleted. Records: content/ready/.", "--prerelease")
        r = None
        for i in range(3):
            r = _gh("release", "upload", RELEASE, f"{tar}#{sid}.tar", "--clobber")
            if r.returncode == 0:
                break
            time.sleep(5 * (i + 1))
        if r.returncode:
            raise RuntimeError(f"could not store {sid}.tar: {r.stderr.strip()[:200]}")
    rec = {"id": sid, "kind": kind, "asset": f"{sid}.tar", "sha256": digest, "bytes": size,
           "video_key": video_key(script), "qc": "PASS",
           "rendered": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
           "run": os.environ.get("GITHUB_RUN_ID"), "checks": checks, "artifact": True}
    READY.mkdir(parents=True, exist_ok=True)
    record_path(sid).write_text(json.dumps(rec, indent=1, ensure_ascii=False) + "\n")
    log(f"[ready] {sid}: stored ({size / 1e6:.1f} MB, sha256 {digest[:12]})")
    return rec


def fetch(script: dict, dest: Path, log=print):
    """Download + verify + unpack the stored copy into dest. Returns dest or None (then the caller
    renders as usual)."""
    rec = is_ready(script)
    if not rec:
        return None
    dest.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        r = _gh("release", "download", RELEASE, "-p", rec["asset"], "-D", tmp, "--clobber")
        tar = Path(tmp) / rec["asset"]
        if r.returncode or not tar.exists():
            log(f"[ready] {script['id']}: stored copy not downloadable ({r.stderr.strip()[:120]}): rendering instead")
            return None
        if _sha256(tar) != rec["sha256"]:
            log(f"[ready] {script['id']}: checksum differs from the checked file: rendering instead")
            return None
        with tarfile.open(tar) as t:
            for m in t.getmembers():
                if m.name.startswith("/") or ".." in Path(m.name).parts or not (m.isfile() or m.isdir()):
                    log(f"[ready] {script['id']}: unexpected member {m.name!r}: rendering instead")
                    return None
            t.extractall(dest)
    log(f"[ready] {script['id']}: using the final copy rendered {rec['rendered']} (run {rec.get('run')})")
    return dest


def drop(sid, log=print):
    """After a successful publish: delete the asset and the record (the caller commits)."""
    rec = record(sid)
    if rec and os.environ.get("GH_TOKEN"):
        _gh("release", "delete-asset", RELEASE, rec["asset"], "-y")
    if record_path(sid).exists():
        record_path(sid).unlink()
        log(f"[ready] {sid}: published; stored copy removed")
