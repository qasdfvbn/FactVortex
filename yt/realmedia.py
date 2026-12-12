"""Real photographs for a Short, free and properly licensed.

Sources (no API key, no cost):
  * NASA Image and Video Library (images-api.nasa.gov): NASA media is generally not
    copyrighted; the credit line given by NASA is kept.
  * Wikimedia Commons: only Public domain, CC0 and CC BY (no ShareAlike, no NC/ND), so the
    finished video carries no share-alike obligation. Author + licence go in the description.

Queries come from content/media_plan.json (hand-written per Short, one per shot), so the
pictures match the subject instead of guessing from generic keywords. A beat with many words
gets two shots, which gives the 2-3 s cut rhythm of real footage-based Shorts.
"""
import html
import json
import re
import time
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PLAN = ROOT / "content" / "media_plan.json"
UA = "FactVortex/1.0 (https://github.com/qasdfvbn/FactVortex; educational science shorts)"
COMMONS = "https://commons.wikimedia.org/w/api.php"
NASA = "https://images-api.nasa.gov/search"

OK_LICENSE = re.compile(r"^(public domain|pd[\s-]|pd$|cc0|cc[\s-]by[\s-]\d|cc[\s-]by \d|attribution$)", re.I)
BAD_LICENSE = re.compile(r"\b(sa|nc|nd|share ?alike|gfdl)\b", re.I)
BAD_TITLE = re.compile(r"\b(maps?|diagrams?|charts?|graphs?|logos?|drawings?|illustrations?|sketch(es)?|stamps?|"
                       r"coins?|posters?|paintings?|engravings?|plates?|svg|icons?|screenshots?|text|scheme|"
                       r"schema|labels?|labell?ed|annotated|infographics?|cartoons?|clipart|book|page|"
                       r"lithograph|watercolou?r|art|museum|specimen|preserved|stuffed|taxidermy)\b", re.I)
MIN_SIDE = 1000          # shorter side, px
SHOTS_LONG_BEAT = 12     # words: beats at least this long get two shots


def _get(url, tries=4):
    for k in range(tries):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA, "Api-User-Agent": UA})
            with urllib.request.urlopen(req, timeout=60) as r:
                return r.read()
        except Exception as exc:
            code = getattr(exc, "code", None)
            print(f"[media] {urllib.parse.urlsplit(url).netloc} attempt {k + 1}: {exc.__class__.__name__} {code or ''}")
            if code in (400, 403, 404):
                return None
            time.sleep(3 * (k + 1) * (4 if code == 429 else 1))
    return None


def _clean(s, n=80):
    s = re.sub(r"<[^>]+>", "", html.unescape(s or "")).strip()
    s = re.sub(r"\s+", " ", s)
    return s[:n]


def license_ok(short: str) -> bool:
    s = (short or "").strip()
    return bool(OK_LICENSE.search(s)) and not BAD_LICENSE.search(s.replace("CC BY", "").replace("cc-by", ""))


def commons(query, limit=25):
    """Candidate photos for a query, best-ranked first, already licence/size filtered."""
    params = {"action": "query", "format": "json", "generator": "search", "gsrnamespace": 6,
              "gsrsearch": f"{query} filetype:bitmap", "gsrlimit": limit, "prop": "imageinfo",
              "iiprop": "url|size|mime|extmetadata", "iiurlheight": 2400,
              "iiextmetadatafilter": "LicenseShortName|Artist|Credit|LicenseUrl|Categories"}
    raw = _get(COMMONS + "?" + urllib.parse.urlencode(params))
    time.sleep(1)  # polite: one request a second
    if not raw:
        return []
    pages = (json.loads(raw).get("query") or {}).get("pages") or {}
    out = []
    for p in sorted(pages.values(), key=lambda p: p.get("index", 99)):
        ii = (p.get("imageinfo") or [{}])[0]
        md = ii.get("extmetadata") or {}
        lic = (md.get("LicenseShortName") or {}).get("value", "")
        title = p.get("title", "")
        cats = (md.get("Categories") or {}).get("value", "")
        if ii.get("mime") != "image/jpeg" or min(ii.get("width", 0), ii.get("height", 0)) < MIN_SIDE:
            continue
        if not license_ok(lic) or BAD_TITLE.search(title) or re.search(r"(maps|diagrams|illustrations|drawings)\b", cats, re.I):
            continue
        out.append({"url": ii.get("thumburl") or ii["url"], "page": ii.get("descriptionurl", ""),
                    "title": title.replace("File:", ""), "author": _clean((md.get("Artist") or {}).get("value")) or "unknown",
                    "license": lic, "source": "Wikimedia Commons"})
    return out


def nasa(query, limit=12):
    raw = _get(NASA + "?" + urllib.parse.urlencode({"q": query, "media_type": "image", "page_size": limit}))
    if not raw:
        return []
    out = []
    for it in (json.loads(raw).get("collection") or {}).get("items", [])[:limit]:
        d = (it.get("data") or [{}])[0]
        man = _get(it.get("href", ""))
        if not man:
            continue
        files = json.loads(man)
        pick = next((f for f in files if f.endswith("~orig.jpg")), None) or next((f for f in files if f.endswith("~large.jpg")), None)
        if not pick:
            continue
        credit = d.get("secondary_creator") or d.get("photographer") or ("NASA" + (f"/{d['center']}" if d.get("center") else ""))
        out.append({"url": pick.replace("http://", "https://"), "page": f"https://images.nasa.gov/details/{d.get('nasa_id', '')}",
                    "title": _clean(d.get("title"), 90), "author": _clean(credit), "license": "NASA media (public domain)",
                    "source": "NASA"})
    return out


def _download(c, dest: Path) -> bool:
    data = _get(c["url"])
    if not data or data[:3] != b"\xff\xd8\xff":
        return False
    try:
        from PIL import Image
        import io
        im = Image.open(io.BytesIO(data))
        if min(im.size) < MIN_SIDE * 0.9 or im.mode not in ("RGB", "L", "CMYK"):
            return False
        im.convert("RGB").save(dest, quality=93)
    except Exception:
        return False
    return True


def shots_for(script) -> list:
    """Number of shots per beat."""
    return [2 if len(b["text"].split()) >= SHOTS_LONG_BEAT else 1 for b in script["beats"]]


def plan_for(script):
    plan = json.loads(PLAN.read_text()) if PLAN.exists() else {}
    return plan.get(script["id"]) or script.get("media")


def make_scenes(script, folder: Path):
    """Returns (per-beat list of image paths, credits). Falls back to [] for a beat if nothing found."""
    queries = plan_for(script)
    if not queries:
        return None, []
    folder.mkdir(parents=True, exist_ok=True)
    counts = shots_for(script)
    need = sum(counts)
    pools, used, picked, credits = {}, set(), [], []
    # round-robin across queries so consecutive shots differ, each query's best results first
    rounds = 0
    while len(picked) < need and rounds < 4:
        progress = False
        for q in queries:
            if len(picked) >= need:
                break
            if q not in pools:
                pools[q] = nasa(q[5:].strip()) if q.startswith("nasa:") else commons(q)
                print(f"[media] '{q}': {len(pools[q])} usable")
            while pools[q]:
                c = pools[q].pop(0)
                if c["url"] in used:
                    continue
                used.add(c["url"])
                dest = folder / f"shot_{len(picked):02d}.jpg"
                if _download(c, dest):
                    picked.append(dest)
                    credits.append(dict(c, query=q, file=dest.name))
                    progress = True
                    break
        rounds += 1
        if not progress:
            break
    if len(picked) < max(3, need // 2):
        print(f"[media] only {len(picked)}/{need} photos; not enough for a real-media Short")
        return None, credits
    # spread what we have across the beats (repeat from the start if short)
    out, i = [], 0
    for n in counts:
        out.append([picked[(i + j) % len(picked)] for j in range(n)])
        i += n
    (folder / "credits.json").write_text(json.dumps(credits, indent=1, ensure_ascii=False))
    return out, credits


def credit_lines(credits) -> str:
    seen, lines = set(), []
    for c in credits:
        if c["page"] in seen:
            continue
        seen.add(c["page"])
        lines.append(f"• {c['title'][:70]} by {c['author'][:60]} ({c['license']}, {c['source']}) {c['page']}")
    return "Images:\n" + "\n".join(lines) if lines else ""


def short_credits(credits, limit=900) -> str:
    """One compact line for Instagram/Facebook captions (author + licence + where)."""
    seen, parts = set(), []
    for c in credits:
        if c["page"] in seen:
            continue
        seen.add(c["page"])
        who = "NASA" if c["source"] == "NASA" and c["author"].startswith("NASA") else c["author"][:40]
        lic = "public domain" if c["source"] == "NASA" else c["license"]
        parts.append(f"{who} ({lic})")
    parts = list(dict.fromkeys(parts))
    srcs = " & ".join(sorted({c["source"] for c in credits}))
    line = f"Photos via {srcs}: " + "; ".join(parts)
    return line if len(line) <= limit else line[:limit].rsplit(";", 1)[0] + "; full credits on YouTube"
