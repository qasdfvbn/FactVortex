"""Read back published Reels from the platforms and check them (read-only).

  python -m social.verify --id 004-honey-never-spoils [--frames DIR]

Downloads the video the platform serves, ffprobes it (codec, size, fps, audio, duration),
saves a few frames for a visual check, and prints caption/description. Never prints tokens
or signed CDN URLs."""
import argparse
import json
import subprocess
import sys
import urllib.request
from pathlib import Path

from .graph import Graph, MetaError, redact
from .state import State


def _probe(path):
    r = subprocess.run(["ffprobe", "-v", "error", "-print_format", "json", "-show_streams", "-show_format",
                        str(path)], capture_output=True, text=True)
    d = json.loads(r.stdout or "{}")
    out = {"duration": round(float(d.get("format", {}).get("duration", 0)), 2)}
    for s in d.get("streams", []):
        if s["codec_type"] == "video":
            out.update(vcodec=s["codec_name"], size=f"{s['width']}x{s['height']}", fps=s.get("avg_frame_rate"),
                       vbitrate=s.get("bit_rate"))
        if s["codec_type"] == "audio":
            out.update(acodec=s["codec_name"], sample_rate=s.get("sample_rate"), channels=s.get("channels"))
    return out


def _download(url, dest):
    with urllib.request.urlopen(url, timeout=120) as r, open(dest, "wb") as f:
        f.write(r.read())
    return dest


def _frames(video, out_dir, tag):
    out_dir.mkdir(parents=True, exist_ok=True)
    dur = _probe(video).get("duration", 0)
    for k in (0.1, 0.5, 0.9):
        subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-ss", str(dur * k), "-i", str(video),
                        "-frames:v", "1", "-vf", "scale=540:-1", str(out_dir / f"{tag}_{int(k*100)}.jpg")])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--id", required=True)
    ap.add_argument("--frames", default="output/verify")
    a = ap.parse_args()
    g, st = Graph(), State()
    v = st.data["videos"].get(a.id)
    if not v:
        sys.exit(f"{a.id} not in publish_state.json")
    fr, ok = Path(a.frames), True
    for p in ("instagram", "facebook"):
        e = v["platforms"].get(p, {})
        print(f"\n== {p}: state={e.get('status')} post={e.get('post_id')} url={e.get('url')}")
        if e.get("status") != "published":
            ok = False
            continue
        try:
            if p == "instagram":
                m = g.get(e["post_id"], fields="id,media_type,media_product_type,caption,permalink,media_url,timestamp")
                print(f"   type={m.get('media_type')}/{m.get('media_product_type')} at {m.get('timestamp')}")
                print("   caption:\n" + "\n".join("     | " + l for l in (m.get("caption") or "").splitlines()))
                src = m.get("media_url")
                ok &= m.get("media_product_type") == "REELS"
            else:
                m = g.get(e["post_id"], fields="id,description,length,permalink_url,source,status,created_time")
                print(f"   length={m.get('length')}s status={(m.get('status') or {}).get('video_status')} at {m.get('created_time')}")
                print("   description:\n" + "\n".join("     | " + l for l in (m.get("description") or "").splitlines()))
                src = m.get("source")
            if src:
                fr.mkdir(parents=True, exist_ok=True)
                f = _download(src, fr / f"{p}.mp4")
                print(f"   served file: {_probe(f)}")
                _frames(f, fr, p)
            else:
                print("   (platform did not return a downloadable source URL)")
        except (MetaError, OSError) as exc:
            ok = False
            print(f"   ❌ {redact(exc)}")
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
