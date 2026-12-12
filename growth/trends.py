"""Trend discovery from official / public sources only (no scraping of other creators).

Sources (all free, no key):
  * Google Trends daily trending searches RSS  https://trends.google.com/trending/rss?geo=XX
  * Wikimedia REST API: per-article pageviews (audience interest) and daily top articles
  * Wikipedia page summaries (used by ideas.py to check facts)
  * Science news RSS: NASA, ScienceDaily, phys.org (topic signals only; text is never reused)
Every fetch failure is recorded in `errors` instead of being guessed around."""
import json
import time
import urllib.error
import re
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from datetime import date, timedelta

from .catalog import CATEGORIES, NOT_SCIENCE, classify

UA = {"User-Agent": "FactVortexTrends/1.0 (https://github.com/qasdfvbn/FactVortex; science shorts research) python-urllib",
      "Api-User-Agent": "FactVortexTrends/1.0 (https://github.com/qasdfvbn/FactVortex)"}
GEOS = ("US", "GB", "CA", "AU")
FEEDS = {
    "nasa": "https://www.nasa.gov/news-release/feed/",
    "sciencedaily": "https://www.sciencedaily.com/rss/top/science.xml",
    "physorg": "https://phys.org/rss-feed/",
}
WIKI = "https://en.wikipedia.org/api/rest_v1"
PV = "https://wikimedia.org/api/rest_v1/metrics/pageviews"


class Trends:
    def __init__(self, fetch=None):
        self._fetch = fetch or self._http
        self.errors = []

    _last = 0.0

    @classmethod
    def _http(cls, url, timeout=20):
        """Polite client: at most ~1 request/second to Wikimedia, honours 429 Retry-After."""
        for attempt in range(4):
            if "wiki" in url:
                wait = cls._last + 1.0 - time.time()
                if wait > 0:
                    time.sleep(wait)
                cls._last = time.time()
            try:
                with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=timeout) as r:
                    return r.read()
            except urllib.error.HTTPError as e:
                if e.code != 429 or attempt == 3:
                    raise
                time.sleep(min(60, int(e.headers.get("Retry-After") or 0) or 5 * 2 ** attempt))

    def get(self, url, label):
        try:
            return self._fetch(url)
        except Exception as e:  # network / HTTP errors are reported, never invented around
            self.errors.append(f"{label}: {type(e).__name__} {str(e)[:120]}")
            return None

    # ---------- Google Trends ----------
    def google_trends(self, geos=GEOS):
        out = []
        for geo in geos:
            raw = self.get(f"https://trends.google.com/trending/rss?geo={geo}", f"google-trends {geo}")
            if not raw:
                continue
            try:
                root = ET.fromstring(raw)
            except ET.ParseError as e:
                self.errors.append(f"google-trends {geo}: bad XML {e}")
                continue
            for it in root.iter("item"):
                title = (it.findtext("title") or "").strip()
                traffic = next((c.text for c in it if c.tag.endswith("approx_traffic")), "") or ""
                news = " ".join((c.findtext("{*}news_item_title") or "") for c in it if c.tag.endswith("news_item"))
                cat = classify(f"{title} {news}")
                out.append({"source": "google_trends", "geo": geo, "query": title,
                            "traffic": int(re.sub(r"\D", "", traffic) or 0), "category": cat,
                            "context": news[:300]})
        return out

    # ---------- science news (signals) ----------
    def science_news(self):
        out = []
        for name, url in FEEDS.items():
            raw = self.get(url, f"feed {name}")
            if not raw:
                continue
            try:
                root = ET.fromstring(raw)
            except ET.ParseError as e:
                self.errors.append(f"feed {name}: bad XML {e}")
                continue
            for it in list(root.iter("item"))[:40]:
                title = (it.findtext("title") or "").strip()
                link = (it.findtext("link") or "").strip()
                cat = classify(title + " " + (it.findtext("description") or "")[:300])
                if cat:
                    out.append({"source": name, "title": title, "link": link, "category": cat})
        return out

    # ---------- Wikipedia ----------
    def pageviews(self, article, days=60):
        """Daily human pageviews; returns {"avg7", "avg30_before", "momentum"} or None."""
        end = date.today() - timedelta(days=1)
        start = end - timedelta(days=days)
        t = urllib.parse.quote(article.replace(" ", "_"), safe="")
        raw = self.get(f"{PV}/per-article/en.wikipedia/all-access/user/{t}/daily/"
                       f"{start:%Y%m%d}00/{end:%Y%m%d}00", f"pageviews {article}")
        if not raw:
            return None
        items = [i["views"] for i in json.loads(raw).get("items", [])]
        if len(items) < 14:
            return None
        last7 = sum(items[-7:]) / 7
        before = items[-37:-7] or items[:-7]
        base = sum(before) / len(before)
        return {"avg7": round(last7), "avg30_before": round(base),
                "momentum": round(last7 / base, 2) if base else None}

    def top_articles(self, day=None, limit=200):
        day = day or date.today() - timedelta(days=1)
        raw = self.get(f"{PV}/top/en.wikipedia/all-access/{day:%Y/%m/%d}", "pageviews top")
        if not raw:
            return []
        arts = json.loads(raw)["items"][0]["articles"][:limit]
        skip = ("Main_Page", "Special:", "Wikipedia:", "Portal:", "File:", "Help:")
        out = []
        for a in arts:
            name = a["article"]
            if name.startswith(skip):
                continue
            if NOT_SCIENCE.search(name.replace("_", " ")):
                continue
            out.append({"source": "wikipedia_top", "article": name.replace("_", " "), "views": a["views"]})
        # keep only articles whose own Wikipedia description is about science/nature/history
        keep = []
        for a in out[:60]:
            d = self.summary(a["article"]) or {}
            desc = d.get("description") or ""
            if not desc or NOT_SCIENCE.search(desc) or re.search(r"\b(born|died)\b|\(\d{4}", desc):
                continue
            cat = classify(f"{a['article']} {desc}")
            if cat:
                keep.append({**a, "description": desc, "category": cat})
        return keep

    def summary(self, article):
        t = urllib.parse.quote(article.replace(" ", "_"), safe="")
        raw = self.get(f"{WIKI}/page/summary/{t}", f"summary {article}")
        if not raw:
            return None
        d = json.loads(raw)
        return {"title": d.get("title"), "extract": d.get("extract", ""), "description": d.get("description", ""),
                "url": d.get("content_urls", {}).get("desktop", {}).get("page")}

    def extract(self, article, chars=6000):
        """Longer plain-text intro sections (more numbers to verify against than the summary)."""
        q = urllib.parse.urlencode({"action": "query", "prop": "extracts", "explaintext": 1,
                                    "exchars": chars, "titles": article, "format": "json",
                                    "redirects": 1})
        raw = self.get(f"https://en.wikipedia.org/w/api.php?{q}", f"extract {article}")
        if not raw:
            return ""
        pages = json.loads(raw).get("query", {}).get("pages", {})
        return " ".join(p.get("extract", "") for p in pages.values())


def by_category(items):
    out = {k: [] for k in CATEGORIES}
    for i in items:
        if i.get("category"):
            out[i["category"]].append(i)
    return out
