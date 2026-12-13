"""Publish a documentary that was already rendered and QC-checked ahead of time (the daily
pre-test), instead of rendering it again.

  python -m studio.publish_ready content/documentaries/04-x.json <folder with the pre-test files>

The copy is used only if everything checks out: QC report PASS, natural voice everywhere
(manifest voice_fallback_paragraphs == 0), the video really is 480-600 s at 1920x1080, and
meta/thumbnail/credits are present. Exit code 3 means "not usable" (nothing was uploaded: the
caller renders the film normally). Once the upload has started, any failure is a plain error,
so a caller never uploads a second copy.
"""
import json
import subprocess
import sys
from pathlib import Path

from .realdoc import DOC_MAX_S, DOC_MIN_S, credits_html

ROOT = Path(__file__).resolve().parent.parent
NOT_USABLE = 3


def usable(doc: dict, d: Path):
    """(ok, reason) for a pre-rendered documentary folder."""
    for f in ("video.mp4", "qc.md", "manifest.json", "meta.json", "thumbnail.png", "credits.json"):
        if not (d / f).exists():
            return False, f"missing {f}"
    if "**Result: PASS**" not in (d / "qc.md").read_text():
        return False, "QC report is not PASS"
    man = json.loads((d / "manifest.json").read_text())
    if man.get("id") != doc["id"]:
        return False, f"pre-test was for {man.get('id')}, not {doc['id']}"
    if man.get("voice_fallback_paragraphs", 1):
        return False, "narration used the robotic fallback voice"
    pr = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                         "stream=width,height:format=duration", "-of", "json", str(d / "video.mp4")],
                        capture_output=True, text=True)
    info = json.loads(pr.stdout or "{}")
    st = (info.get("streams") or [{}])[0]
    dur = float((info.get("format") or {}).get("duration") or 0)
    if (st.get("width"), st.get("height")) != (1920, 1080):
        return False, f"video is {st.get('width')}x{st.get('height')}"
    if not DOC_MIN_S <= dur <= DOC_MAX_S:
        return False, f"video is {dur:.0f}s (needs {DOC_MIN_S}-{DOC_MAX_S}s)"
    return True, f"QC PASS, {dur:.0f}s, natural voice"


def main():
    doc_path, d = Path(sys.argv[1]), Path(sys.argv[2])
    doc = json.loads(doc_path.read_text())
    ok, why = usable(doc, d) if d.exists() else (False, "no pre-rendered copy")
    print(f"[ready] {doc['id']}: {'using the pre-rendered copy' if ok else 'not usable'} ({why})", flush=True)
    if not ok:
        sys.exit(NOT_USABLE)
    page = ROOT / "docs" / "credits" / f"{doc['id']}.html"
    page.parent.mkdir(parents=True, exist_ok=True)
    page.write_text(credits_html(doc, json.loads((d / "credits.json").read_text())))
    from yt.upload import upload
    vid = upload(d / "video.mp4", json.loads((d / "meta.json").read_text()), d / "thumbnail.png")
    done = ROOT / "content" / "done"
    done.mkdir(exist_ok=True)
    (done / doc_path.name).write_text(json.dumps(dict(doc, youtube_id=vid), indent=1, ensure_ascii=False) + "\n")


if __name__ == "__main__":
    main()
