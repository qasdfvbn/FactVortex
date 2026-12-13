"""Packaging (fact-vortex-marketing): title, hook, platform captions, hashtags, call to action,
pinned-comment suggestion and a packaging QA, saved next to the ORIGINAL metadata.

Nothing here publishes or changes what the publishing job sends. The live captions stay those of
social/captions.py and yt/metadata.py, because Instagram and Facebook find our own earlier post by
the caption's first line (dedupe_key): rewriting a caption automatically could post a video twice.
The optimized version is a proposal kept in content/marketing/<id>.json for the owner to adopt by
hand (edit the script's title/description), and the pinned comment is a suggestion with status
"pending": it is never posted automatically.

Rules: no clickbait (growth.ideas.CLICKBAIT), the title must promise what the video delivers,
numbers only when the script's sources back them, 3-5 topical hashtags.

  python -m growth.marketing all        packages for every queued/creative/doc-Short script
  python -m growth.marketing <script>   one script, printed
"""
import json
import re
import sys
from pathlib import Path

from .content_qc import check as content_check
from .ideas import CLICKBAIT, numbers, words

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "content" / "marketing"
SOURCES = [ROOT / "content/queue", ROOT / "content/creative"]
LIMITS = {"youtube_title": 70, "shorts_title_visible": 60, "ig_first_line": 125, "ig_hashtags": 5,
          "fb_hashtags": 3}


def _narration(s):
    return " ".join(b.get("text", "") for b in s.get("beats", [])) or s.get("narration", "")


def _first_sentence(text):
    return re.split(r"(?<=[.!?])\s+", text.strip())[0] if text.strip() else ""


def optimized_title(s):
    """A shorter, concrete title when the original is long or has no number the video states.
    Only built from the script's own words, so it can never promise more than the video."""
    title = s.get("title", "").strip()
    hook = _first_sentence(s["beats"][0]["text"]) if s.get("beats") else ""
    hook = hook.rstrip(".")
    backed = numbers(s.get("description", "") + " " + " ".join(map(str, s.get("sources", []))))
    hook_nums = [n for n in numbers(hook) if any(abs(n - b) <= 0.05 * max(1, n) for b in backed)]
    cand = title
    # the hook replaces the title only when it is a complete claim with a sourced number that fits
    usable = (hook_nums and len(hook.split()) >= 6 and 20 <= len(hook) <= LIMITS["shorts_title_visible"]
              and len(s["beats"][0]["text"].split(". ")) == 1)
    if usable and (len(title) > LIMITS["shorts_title_visible"] or not numbers(title)):
        cand = hook
    if cand != title:
        cand = cand[:1].upper() + cand[1:]
    if CLICKBAIT.search(cand):
        cand = title
    return cand


def hashtags(s, n):
    from social.captions import hashtags as topical
    return topical(s, n)


def pinned_comment(s):
    src = (s.get("sources") or [""])[0]
    src = re.split(r",| \(", src)[0].strip()
    q = s.get("question") or "Which fact should we explain next?"
    line = f"Source: {src}. " if src else ""
    return f"{line}{q}"


def qa(s, title, ig_caption):
    out = []

    def add(ok, name, detail):
        out.append({"check": name, "ok": bool(ok), "detail": detail})

    add(len(title) <= LIMITS["youtube_title"], "title_length", f"{len(title)} chars (YouTube max 100; aim <= 70)")
    add(len(title) <= LIMITS["shorts_title_visible"], "title_visible",
        f"{len(title)} chars (Shorts feed shows about {LIMITS['shorts_title_visible']})")
    add(not CLICKBAIT.search(title), "no_clickbait", "no hype words" if not CLICKBAIT.search(title)
        else f"clickbait: {CLICKBAIT.search(title).group(0)}")
    tw, nw = words(title), words(_narration(s))
    add(not tw or len(tw & nw) / len(tw) >= 0.5, "delivers_title", "the narration says what the title promises")
    backed = numbers(s.get("description", "") + " " + " ".join(map(str, s.get("sources", []))))
    loose = [n for n in numbers(title) if n >= 10 and not any(abs(n - b) <= 0.05 * n for b in backed)]
    add(not loose, "numbers_sourced", "every number in the title is in the sources" if not loose else f"unsourced: {loose}")
    first = ig_caption.splitlines()[0] if ig_caption else ""
    add(len(first) <= LIMITS["ig_first_line"], "ig_first_line", f"{len(first)} chars before 'more'")
    add(bool(s.get("sources")), "sources", f"{len(s.get('sources', []))} source(s)")
    rep = content_check(s)
    add(rep["ok"], "content_qc", "; ".join(i["detail"] for i in rep["issues"] if i["level"] == "fail") or "pass")
    return out


def package(s):
    from social import captions
    from yt import metadata
    meta = metadata.build(s)
    original = {"title": meta["title"], "description": meta["description"], "tags": meta["tags"],
                "instagram": captions.instagram(s), "facebook": captions.facebook(s)}
    title = optimized_title(s)
    opt_script = dict(s, title=title)
    optimized = {
        "title": title,
        "hook": s["beats"][0]["text"] if s.get("beats") else "",
        "instagram": captions.instagram(opt_script),
        "facebook": captions.facebook(opt_script),
        "hashtags": {"youtube": ["#shorts"] + hashtags(s, 3), "instagram": hashtags(s, LIMITS["ig_hashtags"]),
                     "facebook": hashtags(s, LIMITS["fb_hashtags"])},
        "cta": "Follow for one strange fact a day.",
    }
    checks = qa(s, title, optimized["instagram"])
    return {
        "id": s["id"], "format": s.get("format", "real"), "style": s.get("style"),
        "pattern_ids": s.get("pattern_ids", []),
        "original": original, "optimized": optimized,
        "changed": {k: original.get(k) != optimized.get(k) for k in ("title", "instagram", "facebook")},
        "pinned_comment": {"text": pinned_comment(s), "status": "pending",
                           "note": "suggestion only: the owner posts and pins it by hand"},
        "qa": checks, "qa_ok": all(c["ok"] for c in checks if c["check"] != "title_visible"),
        "applied": False,
    }


def scripts():
    for d in SOURCES:
        yield from sorted(d.glob("*.json"))
    yield from sorted((ROOT / "content/doc_shorts").glob("*/*.json"))


def write_all():
    OUT.mkdir(parents=True, exist_ok=True)
    n = bad = 0
    for p in scripts():
        if p.name == "schedule.json":
            continue
        try:
            s = json.loads(p.read_text())
            if not s.get("id") or not s.get("title"):
                continue
            pk = package(s)
        except Exception as exc:          # one odd script never stops the rest
            print(f"[marketing] {p.name}: skipped ({exc.__class__.__name__}: {exc})")
            continue
        (OUT / f"{s['id']}.json").write_text(json.dumps(pk, indent=1, ensure_ascii=False) + "\n")
        n += 1
        bad += not pk["qa_ok"]
    print(f"[marketing] {n} packages written to content/marketing ({bad} with a QA problem)")
    return n, bad


def main():
    arg = sys.argv[1] if len(sys.argv) > 1 else "all"
    if arg == "all":
        write_all()
        return
    print(json.dumps(package(json.loads(Path(arg).read_text())), indent=1, ensure_ascii=False))


if __name__ == "__main__":
    main()
