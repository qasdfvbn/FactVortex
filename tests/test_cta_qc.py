import json
from pathlib import Path

from growth import content_qc, cta

ROOT = Path(__file__).resolve().parent.parent


def test_cta_swaps_one_sentence_only():
    s = json.loads((ROOT / "content/queue/079-shorter-days.json").read_text())
    new, v = cta.apply(s)
    assert v in cta.options(s)
    assert new["beats"][-1]["text"].endswith(cta.options(s)[v])
    assert new["beats"][:-1] == s["beats"][:-1]
    assert cta.apply(s)[1] == v                     # deterministic
    for text in cta.options(s).values():           # one sentence each: shot timing unchanged
        assert text.count(".") == 1 and text.endswith(".")


def test_cinematic_narration_and_untouched_scripts():
    n = {"id": "x", "narration": "A fact. Follow for one strange fact a day.", "tags": ["space"]}
    new, v = cta.apply(n)
    assert v and new["narration"].startswith("A fact. ") and new["narration"].count(".") == 2
    other = {"id": "y", "narration": "A fact without the line."}
    assert cta.apply(other) == (other, None)


def test_variants_spread_over_queue():
    seen = {cta.apply(json.loads(f.read_text()))[1] for f in (ROOT / "content/queue").glob("*.json")}
    assert len(seen) >= 5


def test_content_qc_rules():
    base = {"id": "t", "title": "Honey Never Spoils", "sources": ["Smithsonian Magazine (2013)"],
            "description": "Honey found in tombs 3000 years old.",
            "beats": [{"text": "Honey never spoils.", "keyword": "HONEY"},
                      {"text": "Jars 3000 years old were still edible honey. Follow for one strange fact a day.", "keyword": "3000 YEARS"}]}
    assert content_qc.check(base)["ok"]
    assert not content_qc.check({**base, "sources": []})["ok"]
    bad = {**base, "beats": [{"text": "Hey guys, welcome back!"}] + base["beats"]}
    assert not content_qc.check(bad)["ok"]
    assert not content_qc.check({**base, "title": "You won't believe this honey"})["ok"]
    # an honest statement of uncertainty in the narration is allowed
    ok = {**base, "beats": base["beats"] + [{"text": "Nobody knows exactly why."}]}
    assert content_qc.check(ok)["ok"]


def test_whole_queue_passes_hard_checks():
    assert [r["id"] for r in content_qc.audit() if not r["ok"]] == []
