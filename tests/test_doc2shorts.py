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
        assert abs((t - rel).total_seconds() / 3600 - h) <= 3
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
