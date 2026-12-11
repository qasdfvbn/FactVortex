"""Scene images for each beat, generated for free with Pollinations (FLUX), no API key.

Every beat gets an illustration built from one shared style + the video's recurring
character + the beat's scene, with one seed per video so the character stays consistent.
If the service is unreachable the renderer falls back to the branded vortex background.
"""
import hashlib
import time
import urllib.parse
import urllib.request
from pathlib import Path

STYLE = ("vibrant 3D Pixar-style animated movie still, cute expressive cartoon characters, "
         "cinematic lighting, rich saturated colors, depth of field, highly detailed, "
         "vertical 9:16 composition, subject centered in upper half, "
         "no text, no letters, no words, no watermark, no logo")

URL = "https://image.pollinations.ai/prompt/{prompt}?width=1080&height=1920&seed={seed}&nologo=true&model=flux"


def prompt_for(script: dict, beat: dict) -> str:
    parts = [STYLE]
    if script.get("character"):
        parts.append("Main character: " + script["character"])
    parts.append("Scene: " + beat.get("scene", beat["text"]))
    return ". ".join(parts)


def fetch(prompt: str, seed: int, dest: Path, tries: int = 5) -> bool:
    url = URL.format(prompt=urllib.parse.quote(prompt[:900]), seed=seed)
    for attempt in range(tries):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "FactVortexUploader/1.0"})
            with urllib.request.urlopen(req, timeout=120) as r:
                data = r.read()
            if len(data) > 20000 and data[:3] in (b"\xff\xd8\xff", b"\x89PN"):
                dest.write_bytes(data)
                return True
            print(f"[visuals] unexpected response ({len(data)} bytes)")
        except Exception as exc:
            code = getattr(exc, "code", "")
            print(f"[visuals] attempt {attempt + 1} failed: {exc.__class__.__name__} {code}")
        time.sleep(20 * (attempt + 1))
    return False


def make_scenes(script: dict, folder: Path) -> list:
    """Return one image path (or None) per beat."""
    folder.mkdir(parents=True, exist_ok=True)
    seed = int(hashlib.sha1(script["id"].encode()).hexdigest()[:6], 16)
    paths = []
    for i, beat in enumerate(script["beats"]):
        dest = folder / f"scene_{i:02d}.jpg"
        ok = dest.exists() or fetch(prompt_for(script, beat), seed + i, dest)
        print(f"[visuals] beat {i + 1}: {'ok' if ok else 'fallback'}")
        paths.append(dest if ok else None)
        time.sleep(16)  # free tier: about one request every 15 s
    return paths
