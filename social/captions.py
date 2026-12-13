"""Per-platform English captions built from the script / YouTube metadata."""
import re

IG_MAX, FB_MAX = 2200, 5000
HANDLE = "@fact.vortexofficial"
GENERIC = {"facts", "fact", "shorts", "science facts", "fun facts", "did you know"}


def _tag(t):
    return "#" + re.sub(r"[^0-9A-Za-z]", "", t.title()) if t else ""


def _first_sentences(text, n=2, limit=260):
    text = re.split(r"\n\s*\n", (text or "").strip())[0]
    parts = re.split(r"(?<=[.!?])\s+", text)
    out = " ".join(parts[:n]).strip()
    return out if len(out) <= limit else out[:limit].rsplit(" ", 1)[0] + "…"


def hashtags(script, n, base=()):
    topical = [t for t in script.get("tags", []) if t.lower() not in GENERIC]
    tags = [_tag(t) for t in topical] + list(base)
    return list(dict.fromkeys(t for t in tags if len(t) > 2))[:n]


def topic(script):
    t = next((t for t in script.get("tags", []) if t.lower() not in GENERIC), "")
    t = re.sub(r"\b(facts?|animals?)\b", "", t.lower()).strip()
    return t or "science"


def documentary_line(script, platform):
    """Call to watch the full film. Instagram captions cannot hold clickable links, so there the
    film is named and the channel pointed to; Facebook posts get the real YouTube link."""
    d = script.get("documentary") or {}
    if not d.get("title"):
        return ""
    name = d.get("short_title") or d["title"]
    if platform == "facebook" and d.get("url"):
        return f"🎬 Watch the full documentary “{name}” on YouTube:\n▶️ {d['url']}"
    return f"🎬 Watch the full documentary “{name}” on the Fact Vortex YouTube channel."


def instagram(script) -> str:
    hook = script["title"].strip()
    body = _first_sentences(script.get("description") or script.get("narration", ""))
    tags = hashtags(script, 6, ("#ScienceFacts", "#DidYouKnow"))
    cta = f"Follow {HANDLE} for one mind-blowing fact every day. Save this one for later."
    if script.get("documentary"):
        tags = hashtags(script, 6, ("#Documentary", "#FactVortex"))
        cta = documentary_line(script, "instagram") + f"\nFollow {HANDLE} for more."
    cred = f"\n\n{script['_photo_credits']}" if script.get("_photo_credits") else ""
    head = f"{hook} 🤯\n\n{body}\n\n{cta}\n\n{' '.join(tags)}"
    return (head[:IG_MAX - len(cred)] + cred)[:IG_MAX]


def facebook(script) -> str:
    title = script["title"].strip()
    body = _first_sentences(script.get("description") or script.get("narration", ""), 3, 400)
    q = script.get("question") or f"Had you heard this before? Which {topic(script)} fact should we cover next?"
    tags = hashtags(script, 3, ("#ScienceFacts",))
    cred = f"\n\n{script['_photo_credits']}" if script.get("_photo_credits") else ""
    if script.get("documentary"):
        tags = hashtags(script, 3, ("#Documentary",))
        return (f"{title}\n\n{body}\n\n{' '.join(tags)}\n\n{documentary_line(script, 'facebook')}" + cred)[:FB_MAX]
    return (f"{title}\n\n{body}\n\n{q}\n\n{' '.join(tags)}" + cred)[:FB_MAX]


def youtube(meta) -> dict:
    """YouTube keeps its existing SEO metadata (yt/metadata.py) unchanged."""
    return meta


def dedupe_key(caption: str) -> str:
    """Stable key to find our own post again: the first line, normalised."""
    first = caption.strip().splitlines()[0] if caption.strip() else ""
    return re.sub(r"[^a-z0-9]+", " ", first.lower()).strip()
