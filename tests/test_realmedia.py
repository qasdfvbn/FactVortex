import json

import pytest

from yt import realmedia as rm


def test_license_filter_allows_only_pd_cc0_ccby():
    ok = ["Public domain", "CC0", "CC BY 4.0", "CC BY 2.0", "PD-USGov"]
    bad = ["CC BY-SA 4.0", "CC-BY-SA-3.0", "GFDL", "CC BY-NC 2.0", "CC BY-ND 4.0", ""]
    assert all(rm.license_ok(x) for x in ok)
    assert not any(rm.license_ok(x) for x in bad)


def test_title_filters():
    for t in ["Map of Mars.jpg", "Bubo bubo plate 12.jpg", "CT Head Injury Scan.jpg", "360-degree Panorama in 3-D",
              "Cladonema (10.3389-fmars.2022.891998) Figure 2.jpg", "Human brain in a vat.jpg"]:
        assert rm.BAD_TITLE.search(t), t
    for t in ["Fundus photograph of normal left eye.jpg", "Peregrine falcon in North Carolina.jpg", "Sunset in Mars Gale Crater"]:
        assert not rm.BAD_TITLE.search(t), t


def test_relevance():
    assert rm.relevant("Turritopsis dohrnii", "Turritopsisdohrnii.jpeg")
    assert rm.relevant("jellyfish aquarium", "Jellyfish at Ripley's.jpg")
    assert not rm.relevant("Mars globe Viking", "KSC-2012-3323", "ISU panel")


def test_credits():
    c = [{"page": "p1", "title": "Falcon", "author": "A. Person", "license": "CC BY 4.0", "source": "Wikimedia Commons"},
         {"page": "p1", "title": "Falcon", "author": "A. Person", "license": "CC BY 4.0", "source": "Wikimedia Commons"},
         {"page": "p2", "title": "Mars", "author": "NASA/JPL", "license": "NASA media (public domain)", "source": "NASA"}]
    long = rm.credit_lines(c)
    assert long.count("p1") == 1 and "A. Person" in long and "CC BY 4.0" in long
    short = rm.short_credits(c)
    assert "A. Person (CC BY 4.0)" in short and "NASA (public domain)" in short


def test_captions_carry_photo_credits():
    from social import captions
    s = {"title": "T", "description": "D.", "tags": ["falcon"], "_photo_credits": "Photos via NASA: NASA (public domain)"}
    assert captions.instagram(s).endswith("NASA (public domain)")
    assert "Photos via NASA" in captions.facebook(s)
    assert "Photos via" not in captions.instagram({"title": "T", "description": "D.", "tags": []})


def test_every_plan_matches_a_script():
    plan = json.loads(rm.PLAN.read_text())
    ids = {p.stem for p in (rm.ROOT / "content" / "queue").glob("*.json")} | \
          {p.stem for p in (rm.ROOT / "content" / "done").glob("*.json")}
    for k, qs in plan.items():
        if k.startswith("_"):
            continue
        assert k in ids, k
        assert len(qs) >= 4 and all(q.strip() for q in qs)


def test_alternation(tmp_path, monkeypatch):
    from yt import run
    done, queue, cin = tmp_path / "done", tmp_path / "queue", tmp_path / "cin"
    for d in (done, queue, cin):
        d.mkdir()
    monkeypatch.setattr(run, "DONE", done)
    monkeypatch.setattr(run, "QUEUE", queue)
    monkeypatch.setattr(run, "CINEMATIC", cin)
    (queue / "037-immortal-jellyfish.json").write_text(json.dumps({"id": "037-immortal-jellyfish", "title": "x", "beats": []}))
    (queue / "999-nothing.json").write_text(json.dumps({"id": "999-nothing", "title": "y", "beats": []}))
    assert run.last_format() == "cinematic"            # nothing recorded yet
    assert run.real_next().stem == "037-immortal-jellyfish"
    (done / "a.json").write_text(json.dumps({"id": "a", "beats": [{"text": "x"}]}))
    run.stamp_done(done / "a.json", "real")
    assert run.last_format() == "real"
