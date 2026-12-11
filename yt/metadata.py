"""Build final YouTube metadata (title, description with hashtags, tags) from a script."""
import re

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
    sources = script.get("sources", [])
    if sources and not any(s in desc for s in sources):
        desc += "\n\nSources:\n" + "\n".join(sources)
    return {"title": title, "description": desc[:MAX_DESC], "tags": tags}
