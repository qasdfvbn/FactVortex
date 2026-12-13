"""Print the paragraphs of public documentation pages that mention given keywords (used in CI,
where developers.google.com is reachable). Usage: python tools/docs_extract.py URL kw1 kw2 ..."""
import re
import sys
import urllib.request
from html.parser import HTMLParser


class Text(HTMLParser):
    BLOCK = {"p", "li", "td", "th", "h1", "h2", "h3", "h4", "pre", "tr", "dt", "dd"}

    def __init__(self):
        super().__init__()
        self.parts, self.cur, self.skip = [], [], 0

    def handle_starttag(self, tag, attrs):
        if tag in ("script", "style", "nav"):
            self.skip += 1
        if tag in self.BLOCK:
            self.flush()

    def handle_endtag(self, tag):
        if tag in ("script", "style", "nav"):
            self.skip -= 1
        if tag in self.BLOCK:
            self.flush()

    def handle_data(self, d):
        if not self.skip:
            self.cur.append(d)

    def flush(self):
        t = re.sub(r"\s+", " ", "".join(self.cur)).strip()
        if t:
            self.parts.append(t)
        self.cur = []


url, kws = sys.argv[1], [k.lower() for k in sys.argv[2:]]
req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (docs check)"})
html = urllib.request.urlopen(req, timeout=60).read().decode("utf-8", "replace")
p = Text()
p.feed(html)
p.flush()
print(f"===== {url}")
seen = set()
for t in p.parts:
    if any(k in t.lower() for k in kws) and t not in seen and len(t) < 1500:
        seen.add(t)
        print("-", t)
