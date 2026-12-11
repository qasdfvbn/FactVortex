"""Check the rendered MP4 against the Reels spec; remux/transcode only when needed.

Target: MP4, H.264 (yuv420p), AAC, 1080x1920 (9:16), 30 fps, moov atom at the front.
A compliant file is used as-is (byte-identical to the YouTube upload)."""
import hashlib
import json
import struct
import subprocess
from pathlib import Path

SPEC = {"width": 1080, "height": 1920, "fps": 30.0, "vcodec": "h264", "acodec": "aac",
        "pix_fmt": "yuv420p", "min_s": 3.0, "max_s": 90.0, "max_mb": 300}


def sha256(path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def faststart(path) -> bool:
    """True when the moov atom comes before mdat (needed for streaming uploads)."""
    with open(path, "rb") as f:
        while True:
            head = f.read(8)
            if len(head) < 8:
                return False
            size, kind = struct.unpack(">I4s", head)
            if size == 1:
                size = struct.unpack(">Q", f.read(8))[0] - 8
            if kind == b"moov":
                return True
            if kind == b"mdat" or size < 8:
                return False
            f.seek(size - 8, 1)


def probe(path) -> dict:
    r = subprocess.run(["ffprobe", "-v", "error", "-print_format", "json", "-show_streams",
                        "-show_format", str(path)], capture_output=True, text=True, check=True)
    d = json.loads(r.stdout)
    v = next((s for s in d["streams"] if s["codec_type"] == "video"), {})
    a = next((s for s in d["streams"] if s["codec_type"] == "audio"), {})
    num, _, den = (v.get("avg_frame_rate") or "0/1").partition("/")
    return {"format": d["format"].get("format_name", ""), "duration": float(d["format"].get("duration", 0)),
            "size_mb": int(d["format"].get("size", 0)) / 1e6,
            "width": v.get("width"), "height": v.get("height"), "vcodec": v.get("codec_name"),
            "pix_fmt": v.get("pix_fmt"), "fps": float(num) / float(den or 1) if float(den or 1) else 0,
            "acodec": a.get("codec_name"), "sample_rate": int(a.get("sample_rate", 0) or 0),
            "faststart": faststart(path)}


def problems(info: dict) -> list:
    p = []
    if "mp4" not in info["format"]:
        p.append(f"container {info['format']}")
    if info["vcodec"] != SPEC["vcodec"]:
        p.append(f"video codec {info['vcodec']}")
    if info["pix_fmt"] != SPEC["pix_fmt"]:
        p.append(f"pixel format {info['pix_fmt']}")
    if (info["width"], info["height"]) != (SPEC["width"], SPEC["height"]):
        p.append(f"size {info['width']}x{info['height']}")
    if abs(info["fps"] - SPEC["fps"]) > 0.05:
        p.append(f"fps {info['fps']:.2f}")
    if info["acodec"] != SPEC["acodec"]:
        p.append(f"audio codec {info['acodec']}")
    if not info["faststart"]:
        p.append("moov atom not at start")
    return p


def fatal(info: dict) -> list:
    """Things a transcode cannot fix."""
    f = []
    if info["duration"] < SPEC["min_s"] or info["duration"] > SPEC["max_s"]:
        f.append(f"duration {info['duration']:.1f}s outside {SPEC['min_s']:.0f}-{SPEC['max_s']:.0f}s")
    if info["size_mb"] > SPEC["max_mb"]:
        f.append(f"file {info['size_mb']:.0f} MB > {SPEC['max_mb']} MB")
    return f


def prepare(video, workdir=None) -> tuple:
    """Returns (path_to_upload, report). Raises ValueError when the video can't be fixed."""
    video = Path(video)
    info = probe(video)
    bad = fatal(info)
    if bad:
        raise ValueError("video not publishable as a Reel: " + "; ".join(bad))
    issues = problems(info)
    if not issues:
        return video, {"action": "original", "info": info}
    out = Path(workdir or video.parent) / (video.stem + ".reels.mp4")
    only_atom = issues == ["moov atom not at start"]
    if only_atom:  # lossless: just move the index to the front
        cmd = ["-c", "copy"]
    else:
        W, H = SPEC["width"], SPEC["height"]
        cmd = ["-vf", f"scale={W}:{H}:force_original_aspect_ratio=decrease,pad={W}:{H}:(ow-iw)/2:(oh-ih)/2,"
                      f"fps={SPEC['fps']:.0f},format=yuv420p",
               "-c:v", "libx264", "-profile:v", "high", "-preset", "slow", "-crf", "17",
               "-c:a", "aac", "-b:a", "192k", "-ar", "48000"]
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", str(video), *cmd,
                    "-movflags", "+faststart", str(out)], check=True)
    after = probe(out)
    left = problems(after)
    if left:
        raise ValueError("transcode did not reach the Reels spec: " + "; ".join(left))
    return out, {"action": "remux" if only_atom else "transcode", "fixed": issues, "info": after}
