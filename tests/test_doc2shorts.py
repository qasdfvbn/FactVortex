import datetime as dt
import json
from pathlib import Path

from studio import doc2shorts as d
from yt import metadata
from social import captions

ROOT = Path(__file__).resolve().parent.parent
SAVANNA = json.loads((ROOT / "content/documentaries/04-savanna-predators.json").read_text())
UTC = dt.timezone.utc


def scripts(doc=SAVANNA, vid="X-HKS5LLkxg"):
    return [d.to_script(doc, p, n, vid) for n, p in enumerate(d.plan(doc), start=1)]


def test_three_different_shorts():
    ss = scripts()
    assert [s["doc_short"]["kind"] for s in ss] == ["moment", "fact", "teaser"]
    assert len({s["id"] for s in ss}) == 3 and len({s["title"] for s in ss}) == 3
    hooks = [s["beats"][0]["text"] for s in ss]
    assert len(set(hooks)) == 3
    bodies = [{b["text"] for b in s["beats"][:-1]} for s in ss]
    assert not (bodies[0] & bodies[1]) and not (bodies[0] & bodies[2]) and not (bodies[1] & bodies[2])


def test_length_hook_and_cta():
    for s in scripts():
        words = sum(len(b["text"].split()) for b in s["beats"])
        assert 40 <= words <= 95, (s["id"], words)            # about 20-40 s of narration
        assert len(s["beats"][0]["text"].split()) <= 14
        assert s["beats"][-1]["text"] in sum(d.CTAS.values(), [])
        assert s["media"] and all(not q.startswith("video:") for q in s["media"])
        assert all(len(b["keyword"]) <= 18 for b in s["beats"])


def test_narration_comes_from_the_film():
    text = " ".join(p["text"] for c in SAVANNA["chapters"] for p in c["paragraphs"]).lower()
    for s in scripts():
        for b in s["beats"][1:-1]:
            if not b["text"].startswith("This is "):
                assert b["text"].lower().rstrip(".")[-30:] in text, b["text"]


def test_pronoun_hooks_get_their_subject():
    d.TAGS = set()
    assert d.stand_alone("They even vote.", "The Wild Dog") == "Wild dogs even vote."
    assert d.stand_alone("It hunts alone.", "The Leopard") == "The leopard hunts alone."
    assert d.stand_alone("They are not.", "The Prey Fights Back") is None
    assert d.stand_alone("This changes everything.", "The Lion") is None


def test_description_and_captions_link_the_real_film():
    s = scripts()[1]
    desc = metadata.finish_description(s, metadata.build(s)["description"] + "\n\nFootage & images: x")
    assert desc.rstrip().endswith("https://youtu.be/X-HKS5LLkxg")
    assert "Watch the full documentary" in desc
    assert "Full documentary:" not in desc                         # no second, guessed link
    ig, fb = captions.instagram(s), captions.facebook(s)
    assert "youtu.be" not in ig and "Kings of the Savanna" in ig    # no unclickable link on Instagram
    assert "https://youtu.be/X-HKS5LLkxg" in fb


def test_no_link_before_the_film_is_public():
    s = scripts(vid=None)[0]
    desc = metadata.finish_description(s, metadata.build(s)["description"])
    assert "youtu.be" not in desc and "Visit Fact Vortex on YouTube" in desc
    assert "youtu.be" not in captions.facebook(s)


def test_release_times_avoid_regular_slots():
    sc = json.loads((ROOT / "schedule.json").read_text())
    cfg = {**d.DEFAULTS, **sc.get("doc_shorts", {})}
    rel = dt.datetime(2026, 12, 14, 20, 10, tzinfo=UTC)
    times = d.release_times(rel, sc, cfg, now=rel)
    assert len(times) == 3 and times == sorted(times)
    for t, h in zip(times, cfg["offsets_hours"]):
        # the code itself limits the move to -1 h .. +MAX_SHIFT_HOURS (4 h); measured worst case 3.75 h
        assert -1 <= (t - rel).total_seconds() / 3600 - h <= d.MAX_SHIFT_HOURS
    points, _ = d.busy_times(sc, times[1])
    for t in times:
        assert all(abs(t - p) >= dt.timedelta(minutes=cfg["min_gap_minutes"]) for p in d.busy_times(sc, t)[0])
    # already late: never scheduled in the past, and still a render's time ahead
    late = d.release_times(rel, sc, cfg, now=rel + dt.timedelta(hours=7))
    assert late[0] >= rel + dt.timedelta(hours=7, minutes=cfg["lead_minutes"])


def test_other_real_documentaries_plan_cleanly():
    for f in sorted((ROOT / "content/documentaries").glob("*.json")):
        doc = json.loads(f.read_text())
        if doc.get("engine") != "real":
            continue
        ss = scripts(doc)
        assert len(ss) == 3, f.name


def test_youtube_quota_day_keeps_room_for_regular_uploads():
    sc = json.loads((ROOT / "schedule.json").read_text())
    day = d.quota_day("2026-12-13T03:55:00Z")              # 19:55 Pacific on 12 Dec
    assert day == dt.date(2026, 12, 12)
    assert d.youtube_uploads(day, sc, []) == 6              # 5 Shorts + the 12 Dec documentary
    assert d.youtube_uploads(dt.date(2026, 12, 13), sc, []) == 5
    sched = [{"id": "x", "at": "2026-12-13T14:25:00Z", "platforms": "youtube,instagram,facebook"}]
    assert d.youtube_uploads(dt.date(2026, 12, 13), sc, sched) == 6


def test_plurals_and_possessives():
    d.TAGS = set()
    assert d.plural_of("Arctic fox") == "Arctic foxes" and d.plural_of("Musk ox") == "Musk oxen"
    assert d.stand_alone("Their eyes change colour.", "The Reindeer") == "Reindeer's eyes change colour."
    assert d.stand_alone("Their jaws crack bones.", "The Hyena") == "Hyenas' jaws crack bones."


def test_hooks_never_lean_on_context():
    d.TAGS = {"cuttlefish"}
    assert d.stand_alone("The strangest part is that cuttlefish appear to be colour-blind.", "The Colour Changers") \
        == "Cuttlefish appear to be colour-blind."
    for line in ["That cold, gloomy summer left a mark on literature.", "In 2022, scientists discovered their secret.",
                 "Krakatoa was not even the largest eruption of that century.", "In 2015, scientists discovered how."]:
        assert d.LEAN.search(line), line
    assert not d.loose("Some animals change their coats with the seasons.")
    assert d.loose("Sharks and penguins use it in the sea.")


def test_teaser_hook_only_from_a_parallel_callout():
    doc = json.load(open("content/documentaries/09-masters-of-disguise.json"))
    d.TAGS = set(doc["tags"])
    t = d.plan_teaser(doc, d.paragraphs(doc), d.settings()[0])
    assert t["beats"][0]["text"] == "In nature, being seen can mean being eaten."
    assert len(t["beats"]) >= 6


def test_title_drops_a_leading_clause():
    assert d.short_line("For all its size, Jupiter spins faster than any other planet.") \
        == "Jupiter Spins Faster than Any Other Planet"


def test_every_planned_short_is_long_enough():
    import glob
    for f in sorted(glob.glob("content/documentaries/0[4-9]-*.json")):
        doc = json.load(open(f))
        for n, p in enumerate(d.plan(doc), 1):
            s = d.to_script(doc, p, n, "AAAAAAAAAAA")
            assert sum(len(b["text"].split()) for b in s["beats"]) >= 50, (f, p["kind"])


def test_same_fact_under_another_title_is_a_repeat(tmp_path, monkeypatch):
    import shutil
    from yt import run
    done = tmp_path / "done"; done.mkdir()
    shutil.copy("content/done/002-octopus-hearts.json", done)
    monkeypatch.setattr(run, "DONE", done)
    assert run.is_repeat(Path("content/done/035-octopus-three-hearts.json"))
    for f in ["content/queue/092-sea-otter-fur.json", "content/queue/099-jellyfish-older-dinosaurs.json"]:
        shutil.copy("content/done/009-sea-otters-hands.json", done)
        shutil.copy("content/done/036-jellyfish-no-brain.json", done)
        assert not run.is_repeat(Path(f)), f


def test_thin_footage_still_gives_three_full_length_shorts(monkeypatch):
    """13 Dec: in CI the footage check left films 05/08 without a fact Short and the 05/06
    teasers at 9.5 s and 14.7 s. A relaxed second pass keeps all three at full length."""
    import json
    monkeypatch.setattr(d, "video_supply", lambda qs: 2 * len(qs) if len(qs) > 3 else 2)  # one paragraph: 2 clips
    cfg = d.settings()[0]
    for f in ("05-planets-real-footage", "06-ocean-apex-predators", "08-volcanoes-earth-on-fire"):
        doc = json.loads((d.DOCS / f"{f}.json").read_text())
        ps = d.plan(doc)
        assert [p["kind"] for p in ps] == ["moment", "fact", "teaser"], f
        teaser = ps[2]
        assert sum(d.nwords(b["text"]) for b in teaser["beats"]) >= cfg["min_words"] - 10, f


def test_short_planned_teaser_is_written_again(tmp_path, monkeypatch):
    import json
    out = tmp_path / "doc_shorts"; (out / "05-x").mkdir(parents=True)
    monkeypatch.setattr(d, "OUT", out); monkeypatch.setattr(d, "DONE", tmp_path / "done")
    monkeypatch.setattr(d, "ROOT", tmp_path)
    good = {"beats": [{"text": "word " * 60}]}
    (out / "05-x/d05-1-moment-x.json").write_text(json.dumps(good))
    (out / "05-x/d05-2-teaser-x.json").write_text(json.dumps({"beats": [{"text": "too short " * 10}]}))
    (out / "schedule.json").write_text(json.dumps([{"id": "d05-1-moment-x"}, {"id": "d05-2-teaser-x"}]))
    cfg = d.settings()[0]
    assert d._incomplete("05-x", cfg)
    assert not (out / "05-x/d05-2-teaser-x.json").exists()
    assert (out / "05-x/d05-1-moment-x.json").exists()
    assert [e["id"] for e in json.loads((out / "schedule.json").read_text())] == ["d05-1-moment-x"]
    (out / "05-x/d05-2-fact-x.json").write_text(json.dumps(good))
    (out / "05-x/d05-3-teaser-x.json").write_text(json.dumps(good))
    assert not d._incomplete("05-x", cfg)


def test_nasa_material_counts_as_footage(monkeypatch):
    monkeypatch.setenv("PIXABAY_API_KEY", "x")
    assert d.video_supply(["nasa:Jupiter Juno", "nasa:Saturn Cassini"]) is None    # never "0 clips"


def test_replanned_film_keeps_one_short_per_kind(tmp_path, monkeypatch):
    import json
    out = tmp_path / "doc_shorts"; (out / "08-v").mkdir(parents=True)
    monkeypatch.setattr(d, "OUT", out); monkeypatch.setattr(d, "DONE", tmp_path / "done")
    monkeypatch.setattr(d, "ROOT", tmp_path)
    good = json.dumps({"beats": [{"text": "word " * 60}]})
    for n in ("d08-1-moment-v", "d08-2-fact-v", "d08-2-teaser-v", "d08-3-teaser-v"):
        (out / f"08-v/{n}.json").write_text(good)
    assert d._incomplete("08-v", d.settings()[0])           # two teasers: planned again
