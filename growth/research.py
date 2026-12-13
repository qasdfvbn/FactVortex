"""Fact Vortex video research: learn general production patterns from public English-language
science videos, using permitted sources only.

What it reads (YouTube Data API, read-only, the analytics client's youtube.readonly scope):
  search.list (separate default bucket of 100 calls/day per project), videos.list and
  channels.list (1 unit each): title, publish date, duration, public view/like counts, tags,
  description (only derived features are stored: chapter timestamps, CTA words, length),
  channel size, thumbnail URL.
What it does NOT read: video frames, audio or transcripts of other creators' videos. The Data
API gives no permitted way to download another channel's media or captions (captions.download
needs the owner's permission), and downloading through other tools would break YouTube's
terms. Every analysis is therefore labelled "metadata-only" and makes no claim about visuals,
pacing inside the video, voice or music. Retention, CTR, watch time and revenue of other
channels are not public and are never estimated.

Ranking never uses raw views alone: views per day since publishing, compared within the same
format (Short <= 3 min vs long-form), plus views relative to the channel's subscriber count
(when public). A strong result is a case study, not proof that a technique caused it.

  python -m growth.research --out research/youtube-learning [--limit 30] [--dry-run]
"""
import argparse
import datetime as dt
import json
import math
import re
import statistics
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "research" / "youtube-learning"

# topics of the channel (English queries); each run takes a few, rotating by week number
TOPICS = [
    "strange animal facts", "wildlife behaviour science", "deep ocean creatures", "space discovery explained",
    "astronomy facts", "human body science explained", "physics explained simply", "earth science volcano",
    "extreme environments life", "unsolved science mysteries", "animated science explainer",
    "short science documentary",
]
# candidate channels (verified by channels.list title before use; a mismatch is recorded, not used)
CHANNELS = {
    "Veritasium": "UCHnyfMqiRRG1u-2MsSQLbXA", "Kurzgesagt – In a Nutshell": "UCsXVk37bltHxD1rDPwtNM8Q",
    "Mark Rober": "UCY1kMZp36IQSyNx_9h4mpCg", "SciShow": "UCZYTClx2T1of7BRZ86-8fow",
    "BBC Earth": "UCwmZiChSryoWQCZMIQezgTg", "National Geographic": "UCpVm7bg6pXKo1Pr6k5kxG9A",
    "PBS Eons": "UCzR-rom72PHN9Zg7RML9EbA", "TED-Ed": "UCsooa4yRKGN_zEE8iknghZA",
}
SEARCH_BUDGET = 8          # search.list calls per run (of the default 100/day)
LIMITATION = ("metadata-only: frames, audio and transcript of this video were not retrieved (no "
              "permitted API for another channel's media); no claim about visuals, pacing, voice or music")

QUESTION = re.compile(r"\?|^(why|how|what|who|where|when|is|are|can|does|do|could|would)\b", re.I)
NUMBER = re.compile(r"\d")
SUPERLATIVE = re.compile(r"\b(most|biggest|largest|smallest|fastest|deadliest|oldest|strangest|longest|"
                         r"hottest|coldest|only|first|last|ever)\b|\w+est\b", re.I)
YOU = re.compile(r"\b(you|your|you're)\b", re.I)
CURIOSITY = re.compile(r"\b(secret|mystery|mysterious|strange|weird|why|truth|really|actually|hidden|"
                       r"impossible|unexpected|nobody|no one)\b", re.I)
STAKES = re.compile(r"\b(dies?|death|deadly|danger|kill|survive|explode|destroy|end of)\b", re.I)
STORY = re.compile(r"\b(i |we |my |our )", re.I)
CTA = re.compile(r"\b(subscribe|follow|patreon|sponsor|link in|watch next|newsletter)\b", re.I)
CHAPTER = re.compile(r"^\s*(?:(\d{1,2}):)?(\d{1,2}):(\d{2})\b", re.M)
ISO = re.compile(r"P(?:(\d+)D)?T?(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?")


def seconds(iso):
    m = ISO.fullmatch(iso or "")
    if not m:
        return 0
    d, h, mi, s = (int(x or 0) for x in m.groups())
    return d * 86400 + h * 3600 + mi * 60 + s


def title_features(title):
    t = title or ""
    return {
        "question": bool(QUESTION.search(t)), "number": bool(NUMBER.search(t)),
        "superlative": bool(SUPERLATIVE.search(t)), "second_person": bool(YOU.search(t)),
        "curiosity_word": bool(CURIOSITY.search(t)), "stakes_word": bool(STAKES.search(t)),
        "first_person_story": bool(STORY.search(t + " ")), "all_caps_word": bool(re.search(r"\b[A-Z]{3,}\b", t)),
        "words": len(t.split()), "chars": len(t),
    }


def chapters(description, duration):
    """Chapter starts in seconds from the description's timestamps (creator-written chapters)."""
    starts = []
    for h, m, s in CHAPTER.findall(description or ""):
        starts.append(int(h or 0) * 3600 + int(m) * 60 + int(s))
    starts = sorted(set(starts))
    if len(starts) < 3 or starts[0] != 0:
        return None
    lens = [b - a for a, b in zip(starts, starts[1:] + [duration])]
    return {"count": len(starts), "mean_seconds": round(statistics.mean(lens)), "first_seconds": lens[0]}


def analyse(v, ch=None, now=None):
    """Structured, metadata-only analysis of one video (dict from videos.list)."""
    now = now or dt.datetime.now(dt.timezone.utc)
    sn, st, cd = v.get("snippet", {}), v.get("statistics", {}), v.get("contentDetails", {})
    dur = seconds(cd.get("duration"))
    pub = dt.datetime.fromisoformat(sn.get("publishedAt", now.isoformat()).replace("Z", "+00:00"))
    age = max(1.0, (now - pub).total_seconds() / 86400)
    views = int(st["viewCount"]) if "viewCount" in st else None
    likes = int(st["likeCount"]) if "likeCount" in st else None        # hidden on some videos: absent, not 0
    subs = int(ch["statistics"]["subscriberCount"]) if ch and not ch["statistics"].get("hiddenSubscriberCount") \
        and "subscriberCount" in ch.get("statistics", {}) else None
    desc = sn.get("description", "")
    return {
        "id": v["id"], "url": f"https://www.youtube.com/watch?v={v['id']}",
        "channel": sn.get("channelTitle"), "channel_id": sn.get("channelId"), "title": sn.get("title"),
        "published": sn.get("publishedAt"), "duration_s": dur,
        "format": "short" if dur <= 180 else "long",
        "views": views, "likes": likes, "age_days": round(age, 1),
        "views_per_day": round(views / age, 1) if views is not None else None,
        # per day too: total views per subscriber would favour old videos again
        "views_per_subscriber": round(views / age / subs * 1000, 3) if views is not None and subs else None,
        "like_rate": round(likes / views, 4) if likes is not None and views else None,
        "language": sn.get("defaultAudioLanguage") or sn.get("defaultLanguage"),
        "title_features": title_features(sn.get("title")),
        "chapters": chapters(desc, dur),
        "description_cta": sorted({m.lower() for m in CTA.findall(desc)}),
        "tags": (sn.get("tags") or [])[:12],
        "thumbnail": ((sn.get("thumbnails") or {}).get("high") or {}).get("url"),
        "analysis_level": "metadata-only", "limitations": LIMITATION,
    }


def english(a):
    lang = (a.get("language") or "en").lower()
    return lang.startswith("en") and not re.search(r"[؀-ۿЀ-ӿ぀-ヿ一-鿿]", a["title"] or "")


def rank(items):
    """Percentile of views/day inside each format, averaged with views/subscriber when known."""
    out = []
    for fmt in ("short", "long"):
        group = [a for a in items if a["format"] == fmt and a["views_per_day"] is not None]
        vpd = sorted(a["views_per_day"] for a in group)
        vps = sorted(a["views_per_subscriber"] for a in group if a["views_per_subscriber"] is not None)
        for a in group:
            p1 = vpd.index(a["views_per_day"]) / max(1, len(vpd) - 1)
            p2 = vps.index(a["views_per_subscriber"]) / max(1, len(vps) - 1) if a["views_per_subscriber"] is not None and vps else None
            a["score"] = round((p1 + p2) / 2 if p2 is not None else p1, 3)
            out.append(a)
    return sorted(out, key=lambda a: -a["score"])


def select(ranked, limit):
    """A mix: strongest per format, no more than 3 per channel, at least a third Shorts."""
    pick, per = [], Counter()
    for fmt_share in (("short", limit // 3), ("long", limit // 3)):
        fmt, n = fmt_share
        for a in ranked:
            if len([x for x in pick if x["format"] == fmt]) >= n:
                break
            if a["format"] == fmt and per[a["channel_id"]] < 3 and a not in pick:
                pick.append(a); per[a["channel_id"]] += 1
    for a in ranked:
        if len(pick) >= limit:
            break
        if a not in pick and per[a["channel_id"]] < 3:
            pick.append(a); per[a["channel_id"]] += 1
    return pick


def patterns(items):
    """How often each title feature appears in the top third vs the rest (per format). A higher
    share in the top third is a hint worth testing, never proof."""
    res = {}
    for fmt in ("short", "long"):
        g = sorted([a for a in items if a["format"] == fmt and "score" in a], key=lambda a: -a["score"])
        if len(g) < 6:
            continue
        top, rest = g[:len(g) // 3], g[len(g) // 3:]
        feats = [k for k, v in g[0]["title_features"].items() if isinstance(v, bool)]
        res[fmt] = {"n": len(g), "features": {
            k: {"top_share": round(sum(a["title_features"][k] for a in top) / len(top), 2),
                "rest_share": round(sum(a["title_features"][k] for a in rest) / len(rest), 2)} for k in feats},
            "median_title_words_top": statistics.median(a["title_features"]["words"] for a in top),
            "median_duration_s_top": statistics.median(a["duration_s"] for a in top)}
        ch = [a["chapters"] for a in g if a["chapters"]]
        if ch:
            res[fmt]["chapters"] = {"videos_with_chapters": len(ch),
                                    "median_chapter_seconds": statistics.median(c["mean_seconds"] for c in ch),
                                    "median_first_chapter_seconds": statistics.median(c["first_seconds"] for c in ch)}
    return res


# general principle -> original Fact Vortex application (proposals; nothing is applied automatically)
APPLICATIONS = {
    "question": "Open with a question the narration answers by the reveal (our hook check already requires the payoff).",
    "number": "Put one concrete, sourced number in the title or first line (count-up card on screen).",
    "superlative": "Use a superlative only when a source supports it ('largest known'), never as decoration.",
    "second_person": "Relate the fact to the viewer's body or day ('your heart', 'your phone') where it is true.",
    "curiosity_word": "Name the mystery in the first line, resolve it before the CTA (no unresolved bait).",
    "stakes_word": "Show real stakes (survival, danger) only when the science involves them.",
    "first_person_story": "Not applicable to our narrator format; keep third-person explanation.",
    "all_caps_word": "Keep caps for the 2-4 word thumbnail text only.",
}


class Client:
    def __init__(self):
        from googleapiclient.discovery import build
        from .yt_source import _creds
        self.yt = build("youtube", "v3", credentials=_creds(), cache_discovery=False)
        self.search_calls = 0

    def search(self, q, duration, after):
        self.search_calls += 1
        r = self.yt.search().list(part="id", q=q, type="video", maxResults=15, order="viewCount",
                                  relevanceLanguage="en", regionCode="US", videoDuration=duration,
                                  publishedAfter=after, safeSearch="strict").execute()
        return [i["id"]["videoId"] for i in r.get("items", [])]

    def videos(self, ids):
        out = []
        for i in range(0, len(ids), 50):
            out += self.yt.videos().list(part="snippet,statistics,contentDetails", id=",".join(ids[i:i + 50])).execute().get("items", [])
        return out

    def channels(self, ids):
        out = {}
        for i in range(0, len(ids), 50):
            for c in self.yt.channels().list(part="snippet,statistics", id=",".join(ids[i:i + 50])).execute().get("items", []):
                out[c["id"]] = c
        return out

    def channel_videos(self, cid, after):
        self.search_calls += 1
        r = self.yt.search().list(part="id", channelId=cid, type="video", maxResults=10, order="viewCount",
                                  publishedAfter=after).execute()
        return [i["id"]["videoId"] for i in r.get("items", [])]


def run(client, out=OUT, limit=30, now=None, log=print):
    now = now or dt.datetime.now(dt.timezone.utc)
    week = now.isocalendar()
    after = (now - dt.timedelta(days=730)).strftime("%Y-%m-%dT%H:%M:%SZ")
    topics = [TOPICS[(week[1] * 3 + i) % len(TOPICS)] for i in range(3)]
    ids, notes = [], []
    # verified candidate channels: one per week in rotation (titles must match)
    chans = client.channels(list(CHANNELS.values()))
    verified = {n: cid for n, cid in CHANNELS.items() if cid in chans and chans[cid]["snippet"]["title"] == n}
    for n in CHANNELS:
        if n not in verified:
            notes.append(f"channel '{n}': id not verified by channels.list (title differs or not found); not used")
    vlist = sorted(verified)
    for n in [vlist[(week[1] + i) % len(vlist)] for i in range(2)] if vlist else []:
        if client.search_calls < SEARCH_BUDGET:
            ids += client.channel_videos(verified[n], after)
    for q in topics:
        for duration in ("short", "medium"):
            if client.search_calls < SEARCH_BUDGET:
                ids += client.search(q, duration, after)
    ids = list(dict.fromkeys(ids))
    vids = client.videos(ids)
    chans.update(client.channels(sorted({v["snippet"]["channelId"] for v in vids} - set(chans))))
    items = [analyse(v, chans.get(v["snippet"]["channelId"]), now) for v in vids]
    items = [a for a in items if english(a) and a["duration_s"] >= 15]
    ranked = rank(items)
    chosen = select(ranked, limit)
    pat = patterns(ranked)
    tag = f"{week[0]}-W{week[1]:02d}"
    folder = Path(out) / tag
    folder.mkdir(parents=True, exist_ok=True)
    (folder / "videos.json").write_text(json.dumps({
        "generated": now.strftime("%Y-%m-%dT%H:%MZ"), "topics": topics, "search_calls": client.search_calls,
        "candidates": len(items), "studied": chosen, "notes": notes, "patterns": pat,
        "method": "YouTube Data API metadata only; ranking = views/day percentile within format, with views per "
                  "subscriber when public. Correlation only."}, indent=1, ensure_ascii=False) + "\n")
    (folder / "REPORT.md").write_text(report(tag, topics, items, chosen, pat, notes))
    update_library(Path(out))
    log(f"[research] {tag}: {len(items)} English candidates, {len(chosen)} studied, {client.search_calls} search calls")
    return chosen, pat


def report(tag, topics, items, chosen, pat, notes):
    L = [f"# Video research {tag}", "", f"Topics: {', '.join(topics)}. Candidates (English, public metadata): "
         f"{len(items)}. Studied: {len(chosen)}.", "", f"**Analysis level: {LIMITATION}.**", "",
         "| Score | Format | Channel | Title | Views/day | Views/day per 1k subs | Duration | Chapters | Title features |",
         "|---|---|---|---|---|---|---|---|---|"]
    for a in chosen:
        tf = ", ".join(k for k, v in a["title_features"].items() if v is True) or "—"
        ch = f"{a['chapters']['count']} (~{a['chapters']['mean_seconds']} s)" if a["chapters"] else "—"
        L.append(f"| {a['score']} | {a['format']} | {a['channel']} | [{a['title']}]({a['url']}) | "
                 f"{a['views_per_day']} | {a['views_per_subscriber'] if a['views_per_subscriber'] is not None else 'n/a'} | "
                 f"{a['duration_s']} s | {ch} | {tf} |")
    L += ["", "## Title patterns: share in the top third vs the rest (hint, not cause)", ""]
    for fmt, p in pat.items():
        L.append(f"### {fmt} (n={p['n']}; median title {p['median_title_words_top']} words, median duration "
                 f"{p['median_duration_s_top']} s in the top third)")
        for k, v in p["features"].items():
            if v["top_share"] - v["rest_share"] >= 0.15:
                L.append(f"- **{k}**: {v['top_share']:.0%} vs {v['rest_share']:.0%}. Original use: {APPLICATIONS.get(k, '')}")
        if p.get("chapters"):
            c = p["chapters"]
            L.append(f"- chapters (creator-written, {c['videos_with_chapters']} videos): median chapter "
                     f"{c['median_chapter_seconds']} s, first chapter {c['median_first_chapter_seconds']} s")
        L.append("")
    if notes:
        L += ["## Notes", ""] + [f"- {n}" for n in notes]
    L += ["", "Nothing here is copied into scripts: only general patterns, applied to our own sourced facts.", ""]
    return "\n".join(L)


def update_library(out):
    """Pattern counts over every research week (research/youtube-learning/patterns.json)."""
    weeks = sorted(p for p in out.glob("*-W*/videos.json"))
    agg = {}
    for w in weeks:
        for fmt, p in json.loads(w.read_text()).get("patterns", {}).items():
            a = agg.setdefault(fmt, {"weeks": 0, "features": {}})
            a["weeks"] += 1
            for k, v in p["features"].items():
                f = a["features"].setdefault(k, {"top": [], "rest": []})
                f["top"].append(v["top_share"]); f["rest"].append(v["rest_share"])
    summary = {fmt: {"weeks": a["weeks"], "features": {k: {
        "top_share_mean": round(statistics.mean(v["top"]), 2), "rest_share_mean": round(statistics.mean(v["rest"]), 2)}
        for k, v in a["features"].items()}} for fmt, a in agg.items()}
    (out / "patterns.json").write_text(json.dumps(summary, indent=1) + "\n")
    return summary


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=str(OUT))
    ap.add_argument("--limit", type=int, default=30)
    a = ap.parse_args(argv)
    try:
        client = Client()
    except Exception as exc:
        print(f"[research] not run: {exc.__class__.__name__} (credentials). Publishing is not affected.")
        return
    try:
        run(client, a.out, a.limit)
    except Exception as exc:
        msg = str(exc)
        print(f"[research] stopped: {exc.__class__.__name__}: {msg[:200]}. Publishing is not affected.")


if __name__ == "__main__":
    main()
