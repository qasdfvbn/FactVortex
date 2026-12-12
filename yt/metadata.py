"""Build final YouTube metadata (title, description with hashtags, tags) from a script."""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
GENERIC_TAGS = {"facts", "shorts", "science facts", "animal facts", "science", "nature", "fun facts", "did you know",
                "space facts", "documentary", "education", "wildlife", "animals"}


def related_documentary(script: dict, done=None):
    """The published documentary that shares the most specific tags with this Short, as
    (title, url), or None. Published documentaries carry their YouTube id in content/done/."""
    done = Path(done) if done else ROOT / "content" / "done"
    mine = {t.lower() for t in script.get("tags", [])} - GENERIC_TAGS
    best, score = None, 0
    for f in sorted(done.glob("*.json")):
        try:
            d = json.loads(f.read_text())
        except Exception:
            continue
        if not d.get("youtube_id") or "chapters" not in d:
            continue
        theirs = {t.lower() for t in d.get("tags", [])} - GENERIC_TAGS
        n = len(mine & theirs)
        if n > score:
            best, score = d, n
    if not best:
        return None
    return best["title"], f"https://youtu.be/{best['youtube_id']}"

MAX_TITLE = 100
MAX_DESC = 5000
MAX_TAG_CHARS = 480  # YouTube's limit is 500 incl. separators


def _hashtag(tag: str) -> str:
    return "#" + re.sub(r"[^0-9A-Za-z]", "", tag.title().replace(" ", "")) if tag else ""


def build(script: dict, channel: str = "Fact Vortex") -> dict:
    title = script["title"].strip()
    if len(title) > MAX_TITLE:
        title = title[:MAX_TITLE - 1].rstrip() + "…"

    tags, total = [], 0
    for t in script.get("tags", []):
        t = t.strip()
        if t and total + len(t) + 1 <= MAX_TAG_CHARS and t.lower() not in (x.lower() for x in tags):
            tags.append(t)
            total += len(t) + 1

    desc = script.get("description", "").strip()
    # hashtags: keep any already in the description, else generate from tags (max 5)
    if "#" not in desc:
        hs = ["#shorts"] + [_hashtag(t) for t in tags if t.lower() != "shorts"]
        hs = list(dict.fromkeys(h for h in hs if len(h) > 1))[:5]
        desc += "\n\n" + " ".join(hs)
    if "#shorts" not in desc.lower():
        desc += " #shorts"
    rel = None if script.get("documentary") else related_documentary(script)
    if rel:
        desc = f"Full documentary: {rel[0]} → {rel[1]}\n\n" + desc
    sources = script.get("sources", [])
    if sources and not any(s in desc for s in sources):
        desc += "\n\nSources:\n" + "\n".join(sources)
    return {"title": title, "description": desc[:MAX_DESC], "tags": tags}


def documentary_cta(script: dict) -> str:
    """Closing lines of a documentary Short's description: the film's name, and its real YouTube
    link when the film is published (never a made-up link)."""
    d = script.get("documentary") or {}
    if not d.get("title"):
        return ""
    lines = [f"🎬 Watch the full documentary: {d.get('short_title') or d['title']}."]
    if d.get("url"):
        lines.append(f"▶️ {d['url']}")
    else:
        lines.append("▶️ Visit Fact Vortex on YouTube to experience the complete story.")
    return "\n".join(lines)


def finish_description(script: dict, desc: str) -> str:
    """Documentary Shorts end with the call to watch the full film (after sources and credits)."""
    cta = documentary_cta(script)
    if not cta:
        return desc[:MAX_DESC]
    return desc[:MAX_DESC - len(cta) - 2].rstrip() + "\n\n" + cta
