import json

from growth import ideas
from growth.catalog import classify
from growth.trends import Trends

RSS = b"""<?xml version="1.0"?><rss xmlns:ht="https://trends.google.com/trending/rss"><channel>
<item><title>james webb telescope</title><ht:approx_traffic>50,000+</ht:approx_traffic>
<ht:news_item><ht:news_item_title>NASA telescope finds galaxy</ht:news_item_title></ht:news_item></item>
<item><title>football score</title><ht:approx_traffic>200,000+</ht:approx_traffic></item>
</channel></rss>"""


def fake_fetch(url):
    if "trends.google" in url:
        return RSS
    if "per-article" in url:
        return json.dumps({"items": [{"views": 100}] * 30 + [{"views": 300}] * 7}).encode()
    if "w/api.php" in url:
        return json.dumps({"query": {"pages": {"1": {"extract":
            "The peregrine falcon reaches over 320 km/h (200 mph) in its hunting dive, the fastest animal."}}}}).encode()
    if "/top/" in url:
        return json.dumps({"items": [{"articles": [{"article": a, "views": 9000} for a in
                ("Main_Page", "Anthony_Joshua", "Survivor_51", "Mariana_Trench", "Comet")]}]}).encode()
    if "page/summary/Survivor" in url:
        return json.dumps({"title": "Survivor 51", "description": "Season of American reality television series"}).encode()
    if "page/summary/Mariana" in url:
        return json.dumps({"title": "Mariana Trench", "description": "Deepest oceanic trench on Earth"}).encode()
    if "page/summary/Comet" in url:
        return json.dumps({"title": "Comet", "description": "Icy small Solar System body"}).encode()
    raise OSError("blocked in test")


def test_verify_numbers_and_words():
    src = "The peregrine falcon reaches over 320 km/h in its dive, making it the fastest animal on Earth."
    assert ideas.verify("A peregrine falcon dive can exceed 320 km/h, the fastest animal.", src)[0] == "verified"
    st, note = ideas.verify("A peregrine falcon dive can exceed 500 km/h.", src)
    assert st == "needs_review" and "500" in note
    assert ideas.verify("anything", "")[0] == "no_source"


def test_hooks_are_honest_and_short():
    hs = ideas.make_hooks("Peregrine Falcon Dive", "A diving peregrine falcon can exceed 300 km/h, the fastest animal on Earth.")
    assert hs and all("…" not in h["text"] for h in hs)
    assert any(h["text"].startswith("300 km/h.") for h in hs)
    assert ideas.score_hook("Hey guys, welcome back! Falcons are fast.", "falcons are fast")["score"] == 0
    assert ideas.score_hook("You won't believe this falcon.", "falcon dive")["score"] == 0
    # a hook that promises something the fact does not say is rejected
    assert ideas.score_hook("Aliens built the pyramids.", "A falcon dives at 300 km/h.")["score"] <= 2


def test_score_and_eligibility():
    idea = {"category": "animals", "title": "Peregrine Falcon Dive", "fact": "A diving peregrine falcon can exceed 300 km/h.",
            "verification": "verified"}
    r = ideas.score_idea(idea, {"avg7": 5000, "avg30_before": 2000, "momentum": 2.5}, existing=[])
    assert set(r["parts"]) == {"curiosity", "hook", "visual", "interest", "shareability", "originality", "reliability"}
    assert 0 < r["score"] <= 100 and r["parts"]["interest"] >= 12 and r["eligible"]
    r2 = ideas.score_idea({**idea, "verification": "needs_review"}, None, existing=[])
    assert not r2["eligible"] and "fact not verified" in r2["blocked_by"]
    dup = ideas.score_idea(idea, None, existing=[("done", "The Peregrine Falcon Dive", "075-peregrine-falcon-dive")])
    assert dup["parts"]["originality"] == 0 and not dup["eligible"]


def test_trends_parse_and_errors():
    t = Trends(fetch=fake_fetch)
    g = t.google_trends(geos=("US",))
    assert g[0]["query"] == "james webb telescope" and g[0]["traffic"] == 50000 and g[0]["category"] == "space"
    assert g[1]["category"] is None
    pv = t.pageviews("Peregrine falcon")
    assert pv["avg7"] == 300 and pv["momentum"] == 3.0
    assert t.science_news() == [] and any("feed" in e for e in t.errors)


def test_run_with_fake_sources(tmp_path):
    r = ideas.run(t=Trends(fetch=fake_fetch))
    falcon = next(i for i in r["ideas"] if i["title"] == "Peregrine Falcon Dive")
    assert falcon["verification"] == "verified"
    assert all(i["verification"] != "verified" for i in r["ideas"] if i["title"] == "Honey Never Spoils")
    assert r["queue_hook_audit"] and "Idea report" in ideas.report(r)


def test_wikipedia_top_keeps_only_science():
    top = Trends(fetch=fake_fetch).top_articles()
    assert [a["article"] for a in top] == ["Mariana Trench", "Comet"] and top[0]["category"] == "ocean"


def test_short_hook_penalised():
    assert ideas.score_hook("Dark matter.", "Most matter is invisible dark matter.")["score"] < 10


def test_classify():
    assert classify("Anthony Joshua") is None
    assert classify("Deep-sea octopus found") == "ocean"
    assert classify("stock market") is None
