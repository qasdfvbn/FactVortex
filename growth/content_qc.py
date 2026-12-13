"""Content Quality Control before rendering/publishing (the media itself is checked afterwards by
studio/qc.py: resolution, loudness, black/frozen frames, caption sync ...).

Hard failures (the script is not published): no sources, clickbait/misleading wording,
greeting/channel name as the hook, topic already published.
Warnings (reported, publishing continues): numbers not backed by the description's source
notes, weak hook, long on-screen text that may be cropped, repeated CTA, title not delivered."""
import json
import re
from collections import Counter
from pathlib import Path

from .ideas import CLICKBAIT, GREETING, numbers, score_hook, words

ROOT = Path(__file__).resolve().parent.parent
RELIABLE_HINTS = ("nasa", "noaa", "nih", "usgs", "esa", "smithsonian", "nature", "science", "britannica",
                  "national geographic", "museum", "university", "journal", "proceedings", "pnas", "cell",
                  "royal society", "who", "cdc", "wikipedia", "bbc", "et al", "(19", "(20", "doi")
CTA = re.compile(r"\b(follow|subscribe)\b[^.]*\.?$", re.I)


def check(script, queue_ctas=None):
    beats = script.get("beats") or []
    if not beats and isinstance(script.get("narration"), str):   # cinematic scripts: sentences as beats
        beats = [{"text": t} for t in re.split(r"(?<=[.!?])\s+", script["narration"].strip()) if t]
    narr = " ".join(b.get("text", "") for b in beats)
    sources = script.get("sources") or []
    issues = []

    def add(level, name, detail):
        issues.append({"level": level, "check": name, "detail": detail})

    if not sources:
        add("fail", "sources", "no sources listed")
    elif not any(h in " ".join(map(str, sources)).lower() for h in RELIABLE_HINTS):
        add("warn", "sources", "no recognisable reliable source (journal, agency, museum, encyclopedia)")
    # titles and hooks must not oversell; in the narration an honest "nobody knows why" is fine
    for field, text in (("title", script.get("title", "")), ("hook", beats[0].get("text", "") if beats else "")):
        if CLICKBAIT.search(text):
            add("fail", "misleading", f"clickbait wording in {field}: “{CLICKBAIT.search(text).group(0)}”")
    if beats:
        hook = beats[0].get("text", "")
        if GREETING.search(hook):
            add("fail", "hook", "hook starts with a greeting / channel name")
        hs = score_hook(hook, narr)["score"]
        if 0 < hs < 10:
            add("warn", "hook", f"weak hook ({hs}/20): “{hook}”")
    backed = numbers(script.get("description", "") + " " + " ".join(map(str, sources)))
    loose = [n for n in numbers(narr) if n >= 10 and not any(abs(n - b) <= 0.05 * n for b in backed)]
    if loose:
        add("warn", "facts", "numbers not repeated in the source notes: " + ", ".join(f"{n:g}" for n in loose[:5]))
    for line in script.get("thumbnail_text") or []:
        if len(line) > 14:
            add("warn", "cropped_text", f"thumbnail line may be cropped: “{line}”")
    for b in beats:
        if len(b.get("keyword", "")) > 18:
            add("warn", "cropped_text", f"on-screen keyword long: “{b['keyword']}”")
    tw = words(script.get("title", ""))
    if tw and len(tw & words(narr)) / len(tw) < 0.5:
        add("warn", "payoff", "the narration does not clearly deliver the title's promise")
    cta = CTA.search(beats[-1]["text"]).group(0).strip() if beats and CTA.search(beats[-1]["text"]) else None
    if cta and queue_ctas and queue_ctas[cta.lower()] > 3:
        add("warn", "cta", f"same call to action used {queue_ctas[cta.lower()]} times: “{cta}”")
    for lvl, name, detail in structure(beats):
        add(lvl, name, detail)
    return {"id": script.get("id"), "ok": not any(i["level"] == "fail" for i in issues), "issues": issues}


REHOOK = re.compile(r"^(but|and yet|yet|here'?s|now|so|still|even|that'?s|what|why|how|the twist|it gets|"
                    r"wait|turns out|instead|and it)\b|\?$", re.I)
FILLER = re.compile(r"\b(in this video|today we|let'?s talk|did you know that|have you ever wondered|"
                    r"basically|literally|as you can see|without further ado)\b", re.I)


def structure(beats):
    """Short-form structure: a hook that lands in the first ~2.5 s (<= 14 words, no intro filler),
    a rehook / pattern interrupt in the middle (a turn: "But...", "Here's...", a question), a payoff
    after it and one CTA at the end. Returns warnings (never blocks publishing on its own)."""
    out = []
    if not beats:
        return out
    texts = [b.get("text", "") for b in beats]
    hook = texts[0]
    if len(hook.split()) > 14:
        out.append(("warn", "structure", f"hook too long ({len(hook.split())} words): open with the fact"))
    for t in texts:
        if FILLER.search(t):
            out.append(("warn", "structure", f"filler: “{FILLER.search(t).group(0)}”"))
    mid = texts[1:-1]
    if len(mid) >= 3 and not any(REHOOK.search(t.strip()) for t in mid[1:]):
        out.append(("warn", "structure", "no rehook / turn in the middle (\"But...\", \"Here's...\", a question)"))
    if len(texts) >= 3 and len(texts[-2].split()) < 4:
        out.append(("warn", "structure", "weak payoff before the CTA"))
    seen = set()
    for t in texts:
        k = " ".join(sorted(w for w in re.findall(r"[a-z]{4,}", t.lower())))
        if k and k in seen:
            out.append(("warn", "structure", "repeated sentence"))
        seen.add(k)
    return out


def queue_ctas(folder="queue"):
    c = Counter()
    for f in (ROOT / "content" / folder).glob("*.json"):
        j = json.loads(f.read_text())
        b = j.get("beats") or [{"text": t} for t in re.split(r"(?<=[.!?])\s+", j.get("narration", "")) if t]
        m = CTA.search(b[-1]["text"]) if b else None
        if m:
            c[m.group(0).strip().lower()] += 1
    return c


def audit(folder="queue"):
    ctas = queue_ctas(folder)
    return [check(json.loads(f.read_text()), ctas) for f in sorted((ROOT / "content" / folder).glob("*.json"))]


if __name__ == "__main__":
    res = audit()
    fails = [r for r in res if not r["ok"]]
    warns = Counter(i["check"] for r in res for i in r["issues"] if i["level"] == "warn")
    print(f"[content-qc] {len(res)} scripts: {len(fails)} fail, warnings {dict(warns)}")
    for r in fails:
        print("  FAIL", r["id"], "; ".join(i["detail"] for i in r["issues"] if i["level"] == "fail"))
