"""Content intelligence: verified idea pool, Viral Potential Score (100 pts) and hook generator.

Score parts (max): curiosity 20, hook 20, visual 15, audience interest 15, shareability 10,
originality 10, reliability 10.  Curiosity/hook/shareability are transparent text heuristics,
interest comes only from real Wikipedia pageviews (no data -> neutral and flagged),
reliability only from checking the fact's numbers against the source text.
Only ideas whose facts are verified are marked eligible; trends alone never make an idea eligible."""
import argparse
import json
import math
import re
import sys
from datetime import datetime, timezone
from pathlib import Path

from .catalog import CATEGORIES, SERIES
from .seeds import SEEDS
from .trends import Trends, by_category

ROOT = Path(__file__).resolve().parent.parent
STOP = {"the", "a", "an", "of", "and", "to", "in", "is", "are", "can", "on", "for", "it", "its",
        "that", "this", "with", "by", "as", "at", "be", "your", "you", "from", "than", "more", "about",
        "into", "their", "they", "have", "has", "was", "were", "or", "even", "so", "up", "after"}
GREETING = re.compile(r"\b(hi|hello|hey|welcome|guys|subscribe|channel|fact vortex)\b", re.I)
CLICKBAIT = re.compile(r"(you won'?t believe|shocking|insane|mind[- ]?blowing|nobody knows|"
                       r"they don'?t want you|secret (?:they|that)|gone wrong|!!)", re.I)
SUPER = re.compile(r"\b(fastest|slowest|oldest|longest|largest|biggest|smallest|deepest|coldest|"
                   r"hottest|only|never|first|most|least|longer|older|faster|bigger|colder|hotter)\b", re.I)
TWIST = re.compile(r"\b(but|than|not|actually|instead|even|without|back to life|forever|survive)\b", re.I)
RELATABLE = re.compile(r"\b(you|your|human|body|brain|earth|every|daily|morning|night|food|water)\b", re.I)
NUM = re.compile(r"(\d[\d,]*(?:\.\d+)?)")


def words(text):
    return {w for w in re.findall(r"[a-z0-9]+", text.lower()) if w not in STOP and len(w) > 2}


def numbers(text):
    out = []
    for n in NUM.findall(text):
        try:
            out.append(float(n.replace(",", "")))
        except ValueError:
            pass
    return out


# ---------------- fact verification ----------------
def verify(fact, source_text):
    """Every number in the fact must appear (±5%) in the source text and most key words must
    match. Returns (status, details). status: verified | needs_review | no_source."""
    if not source_text:
        return "no_source", "source text unavailable"
    src_nums = numbers(source_text)
    missing = [n for n in numbers(fact) if not any(abs(n - s) <= 0.05 * max(abs(n), 1) for s in src_nums)]
    fw, sw = words(fact), words(source_text)
    cover = len(fw & sw) / len(fw) if fw else 0
    if missing:
        return "needs_review", f"numbers not found in source: {', '.join(f'{m:g}' for m in missing)}"
    if cover < 0.5:
        return "needs_review", f"only {cover:.0%} of key words found in source"
    return "verified", f"{len(numbers(fact))} number(s) and {cover:.0%} key words match"


# ---------------- hooks ----------------
UNITS = r"(km/h|mph|meters?|metres?|kilometers?|km|centimeters?|cm|years?|degrees?|°C|%|hours?|days?|minutes?|" \
        r"tons?|tonnes?|kelvin|K|decibels?|watts?|kg|million|billion|trillion|times)"
FRAME = {"sounds", "fake", "here", "proof", "true", "real", "how", "why", "this", "that", "what"}


def _short(fact, n=12):
    """First sentence or clause of the fact if it fits in n words; None if it would need cutting
    (a hook is never cut mid-thought)."""
    for part in re.split(r"(?<=[.;:])\s", fact):
        part = part.strip().rstrip(".;:")
        if len(part.split()) <= n:
            return part
        return None
    return None


def sentence_case(title, fact):
    """'The Moon Is Moving Away' -> 'The Moon is moving away' (keeps words capitalised in the fact)."""
    keep = set(re.findall(r"\b[A-Z][\w'-]*", fact))
    w = title.split()
    return " ".join([w[0]] + [x if x in keep or x.isupper() else x.lower() for x in w[1:]])


def make_hooks(title, fact):
    """Several honest opening lines; each must be short and keep the fact's own key words."""
    s = _short(fact)
    title = sentence_case(title, fact)
    hooks = []
    if s:
        hooks += [s + ".", f"This sounds fake. {s}."]
    m = re.search(r"(\d[\d,]*(?:\.\d+)?)\s*" + UNITS + r"\b", re.split(r"(?<=[.!?])\s", fact)[0])
    if m:
        hooks.append(f"{m.group(1)} {m.group(2)}. {title}.")
    hooks.append(f"{title}.")
    seen, out = set(), []
    for h in hooks:
        if h.lower() not in seen:
            seen.add(h.lower())
            out.append({"text": h, **score_hook(h, fact)})
    return sorted(out, key=lambda h: -h["score"])


def score_hook(hook, fact):
    """0-20. Rules: no greeting/logo/channel name, no clickbait, first sentence <= 8 words,
    and the hook must use the fact's own key words (the video then delivers that promise)."""
    notes = []
    first = re.split(r"(?<=[.?!])\s", hook)[0]
    nfirst = len(first.split())
    if GREETING.search(hook):
        return {"score": 0, "notes": ["greeting / channel name in hook"]}
    if CLICKBAIT.search(hook):
        return {"score": 0, "notes": ["clickbait wording"]}
    hw, fw = words(hook) - FRAME, words(fact)
    overlap = len(hw & fw) / len(hw) if hw else 0
    if "…" in hook or "..." in hook:
        return {"score": 0, "notes": ["cut-off sentence"]}
    if overlap < 0.4:
        return {"score": 2, "notes": ["promises something the fact does not say"]}
    if len(hook.split()) < 4:
        return {"score": 4, "notes": ["too short to make a promise"]}
    sc = 8
    sc += 4 if nfirst <= 8 else (2 if nfirst <= 12 else -2)
    if nfirst > 12:
        notes.append("first sentence too long")
    if NUM.search(hook):
        sc += 3
    if SUPER.search(hook) or TWIST.search(hook):
        sc += 3
    if hook.strip().endswith("?") or "?" in first:
        sc += 2
    return {"score": max(0, min(20, sc)), "notes": notes}


# ---------------- scoring ----------------
_SCENES = None


def scenes():
    global _SCENES
    if _SCENES is None:
        try:
            from studio.kit import SCENES, load_all
            load_all()
            _SCENES = list(SCENES)
        except Exception:
            _SCENES = []
    return _SCENES


def visual_score(cat, text):
    tw = words(text)
    hits = [s for s in scenes() if any(p in tw or p.rstrip("s") in tw for p in s.split(".")[1].split("_"))]
    if hits:
        return 15, hits[:3]
    doms = CATEGORIES.get(cat, {}).get("visual", [])
    if any(s.split(".")[0] in doms for s in scenes()):
        return 10, []
    return 6, []


def interest_score(pv):
    if not pv:
        return 7, "no pageview data (neutral)"
    s = min(12, round(3 * math.log10(max(pv["avg7"], 1))))  # 10/day≈3, 1k≈9, 10k≈12
    if pv.get("momentum") and pv["momentum"] >= 1.3:
        s += 3
    return min(15, s), f"{pv['avg7']}/day on Wikipedia, momentum x{pv.get('momentum')}"


def published_titles():
    out = []
    for d in ("done", "queue", "cinematic", "documentaries"):
        for f in (ROOT / "content" / d).glob("*.json"):
            try:
                j = json.loads(f.read_text())
            except Exception:
                continue
            out.append((d, j.get("title", ""), f.stem))
    return out


def originality(title, fact, existing):
    me = words(title) | words(fact)
    worst, match = 0.0, None
    for where, t, stem in existing:
        ow = words(t) | words(stem[4:].replace("-", " "))
        if len(me & ow) >= 2:
            r = len(me & ow) / min(len(words(title)) or 1, len(ow) or 1)
            if r > worst:
                worst, match = r, f"{where}/{stem}"
    if worst >= 0.75:
        return 0, match
    return (5, match) if worst >= 0.34 else (10, None)


def score_idea(idea, pv=None, existing=()):
    text = f"{idea['title']} {idea['fact']}"
    cur = 6 + (5 if SUPER.search(text) else 0) + (4 if TWIST.search(text) else 0) + (5 if NUM.search(idea["fact"]) else 0)
    hooks = make_hooks(idea["title"], idea["fact"])
    vis, vscenes = visual_score(idea["category"], text)
    inter, inote = interest_score(pv)
    share = 4 + (3 if RELATABLE.search(text) else 0) + (3 if SUPER.search(text) else 0)
    orig, dup = originality(idea["title"], idea["fact"], existing)
    rel = {"verified": 10, "needs_review": 3}.get(idea.get("verification"), 0)
    parts = {"curiosity": min(20, cur), "hook": hooks[0]["score"] if hooks else 0, "visual": vis,
             "interest": inter, "shareability": min(10, share), "originality": orig, "reliability": rel}
    eligible = idea.get("verification") == "verified" and orig > 0 and parts["hook"] >= 12
    why = []
    if idea.get("verification") != "verified":
        why.append("fact not verified")
    if orig == 0:
        why.append(f"too close to {dup}")
    if parts["hook"] < 12:
        why.append("no strong honest hook")
    return {**idea, "score": sum(parts.values()), "parts": parts, "hooks": hooks[:4],
            "scenes": vscenes, "interest_note": inote, "similar_to": dup,
            "series": SERIES.get(idea["category"]), "eligible": eligible, "blocked_by": why}


def audit_queue(limit=None):
    """Score the opening line of every queued script (report only; scripts are not modified)."""
    out = []
    for f in sorted((ROOT / "content/queue").glob("*.json"))[:limit]:
        j = json.loads(f.read_text())
        beats = j.get("beats") or []
        if not beats:
            continue
        hook = beats[0]["text"]
        body = " ".join(b["text"] for b in beats)
        s = score_hook(hook, body)
        better = make_hooks(j["title"], " ".join(b["text"] for b in beats[:2]))[0]
        out.append({"id": j["id"], "hook": hook, "score": s["score"], "notes": s["notes"],
                    "suggestion": better["text"] if better["score"] > s["score"] + 2 else None})
    return out


def run(t=None, live=True):
    t = t or Trends()
    existing = published_titles()
    trends = {"google": [], "news": [], "wiki_top": []}
    if live:
        trends["google"] = t.google_trends()
        trends["news"] = t.science_news()
        trends["wiki_top"] = t.top_articles()
    ideas = []
    for cat, title, fact, article in SEEDS:
        idea = {"category": cat, "title": title, "fact": fact, "source": article, "origin": "evergreen"}
        pv = None
        if live:
            src = t.extract(article) or (t.summary(article) or {}).get("extract", "")
            idea["verification"], idea["verification_note"] = verify(fact, src)
            idea["source_url"] = f"https://en.wikipedia.org/wiki/{article.replace(' ', '_')}"
            pv = t.pageviews(article)
        else:
            idea["verification"], idea["verification_note"] = "no_source", "offline run"
        ideas.append(score_idea(idea, pv, existing))
    # Trending items are research leads only: a human/script writer must turn them into a
    # checked fact before they can become a video.
    leads = sorted(trends["wiki_top"], key=lambda x: -x["views"])[:25] + trends["news"][:40] + \
        [g for g in trends["google"] if g["category"]][:25]
    ideas.sort(key=lambda i: (-i["eligible"], -i["score"]))
    return {"generated": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%MZ"),
            "ideas": ideas, "leads": leads,
            "leads_by_category": {k: len(v) for k, v in by_category(leads).items()},
            "queue_hook_audit": audit_queue(), "errors": t.errors,
            # reachable = the request worked (a source can be reachable and still give no science topic)
            "sources_ok": {"google_trends": live and not any(e.startswith("google-trends") for e in t.errors),
                           "science_news": live and not any(e.startswith("feed") for e in t.errors),
                           "wikipedia": live and not any(e.startswith(("pageviews", "summary", "extract")) for e in t.errors)}}


def report(r):
    el = [i for i in r["ideas"] if i["eligible"]]
    L = [f"# Idea report — {r['generated']}", "",
         f"Ideas scored: {len(r['ideas'])} · eligible (verified + original + strong hook): {len(el)}",
         f"Sources reachable: {', '.join(k for k, v in r['sources_ok'].items() if v) or 'none'}", "",
         "## Top eligible ideas", "", "| Score | Category | Idea | Best hook | Interest |", "|---|---|---|---|---|"]
    for i in el[:15]:
        L.append(f"| {i['score']} | {CATEGORIES[i['category']]['name']} | {i['title']} | {i['hooks'][0]['text']} | {i['interest_note']} |")
    L += ["", "## Not eligible (and why)", ""]
    for i in [i for i in r["ideas"] if not i["eligible"]]:
        L.append(f"- **{i['title']}** ({i['score']}): {'; '.join(i['blocked_by'])} — {i.get('verification_note', '')}")
    L += ["", "## Trending leads (need research before use)", ""]
    for l in r["leads"][:30]:
        name = l.get("article") or l.get("title") or l.get("query")
        L.append(f"- [{l['source']}] {name} → {l['category']}")
    weak = [a for a in r["queue_hook_audit"] if a["score"] < 10]
    L += ["", f"## Queue hook audit: {len(weak)} weak of {len(r['queue_hook_audit'])}", ""]
    for a in weak[:30]:
        L.append(f"- {a['id']} ({a['score']}): “{a['hook']}” {('→ “' + a['suggestion'] + '”') if a['suggestion'] else ''} {'; '.join(a['notes'])}")
    if r["errors"]:
        L += ["", "## Source errors", ""] + [f"- {e}" for e in r["errors"][:30]]
    return "\n".join(L) + "\n"


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=str(ROOT / "content/ideas"))
    ap.add_argument("--offline", action="store_true")
    a = ap.parse_args(argv)
    r = run(live=not a.offline)
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    (out / "ideas.json").write_text(json.dumps(r, indent=1, ensure_ascii=False))
    (out / "REPORT.md").write_text(report(r))
    el = sum(i["eligible"] for i in r["ideas"])
    print(f"[ideas] {len(r['ideas'])} scored, {el} eligible, {len(r['leads'])} trend leads, "
          f"{len(r['errors'])} source errors, sources {r['sources_ok']}")
    for e in r["errors"][:8]:
        print("  [source error]", e)


if __name__ == "__main__":
    sys.exit(main())
