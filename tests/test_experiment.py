from datetime import datetime, timezone

from growth import collect, experiment as ex

SCHED = {"documentary_experiment": {"end": "2027-01-10", "decide_after": "2027-01-17", "slots": [
    {"arm": "A", "doc": "content/documentaries/06-x.json"}, {"arm": "B", "doc": "content/documentaries/05-y.json"}]}}
DOCS = {"06-x", "05-y"}


def snap(label, **m):
    return {"label": label, "metrics": m}


def db():
    yt = lambda v: {"snapshots": [snap("24h", views=v, estimatedMinutesWatched=v * 2, averageViewDuration=300,
                                        averageViewPercentage=40, subscribersGained=1),
                                   snap("72h", views=v * 2), snap("7d", views=v * 3)]}
    return {"videos": {
        "06-x": {"platforms": {"youtube": yt(100)}},
        "05-y": {"platforms": {"youtube": yt(50)}},
        "200-short": {"platforms": {"youtube": yt(1000),
                                    "instagram": {"snapshots": [snap("24h", views=9, avg_watch_s=7.5,
                                                                     ig_reels_video_view_total_time=120000)]},
                                    "facebook": {"snapshots": [snap("24h", fb_reels_total_plays=4,
                                                                    post_video_avg_time_watched=5000)]}}},
        "x-moment": {"features": {"doc_kind": "moment", "documentary": "06-x"},
                     "platforms": {"youtube": yt(10)}}}}


def test_72h_snapshot_is_taken():
    assert ("72h", 72) in collect.SNAPS
    pr = {"published_at": "2026-12-01T00:00:00Z", "snapshots": [{"label": l} for l in ("1h", "6h", "24h", "48h")]}
    label, missed = collect.due(pr, datetime(2026, 12, 4, 1, tzinfo=timezone.utc))
    assert label == "72h" and missed == []


def test_like_for_like_groups_and_arms():
    rs = ex.readings(db(), SCHED, DOCS)
    kinds = {(r["id"], r["platform"]): (r["kind"], r["arm"]) for r in rs}
    assert kinds[("06-x", "youtube")] == ("documentary", "A")
    assert kinds[("05-y", "youtube")] == ("documentary", "B")
    assert kinds[("200-short", "instagram")] == ("short", None)
    assert kinds[("x-moment", "youtube")] == ("doc_short", None)
    d = ex.build(db(), datetime(2026, 12, 20, tzinfo=timezone.utc), SCHED, DOCS)
    # documentaries never mixed with Shorts; each platform on its own; each arm on its own
    doc = d["compare"]["documentary/youtube"]
    assert doc["A"]["24h"]["views"] == (100, 1) and doc["B"]["7d"]["views"] == (150, 1)
    assert d["compare"]["short/youtube"]["all"]["24h"]["views"] == (1000, 1)
    assert d["compare"]["doc_short/youtube"]["all"]["72h"]["views"] == (20, 1)
    assert d["compare"]["short/instagram"]["all"]["24h"]["watch_min"] == (2.0, 1)
    assert d["compare"]["short/facebook"]["all"]["24h"]["avg_view_s"] == (5.0, 1)
    assert "documentary/instagram" not in d["compare"]


def test_no_decision_during_experiment_and_extension_when_thin():
    during = ex.build(db(), datetime(2026, 12, 20, tzinfo=timezone.utc), SCHED, DOCS)["experiment"]
    assert not during["over"] and "لا يتغير أي موعد" in during["verdict"]
    after = ex.build(db(), datetime(2027, 1, 18, tzinfo=timezone.utc), SCHED, DOCS)["experiment"]
    assert after["over"] and not after["enough"] and "تمديد" in after["verdict"]


def test_missing_metrics_are_named_not_guessed():
    d = ex.build(db(), datetime(2026, 12, 20, tzinfo=timezone.utc), SCHED, DOCS)
    assert any("CTR" in m and "Reporting API" in m and "ليس صفرًا" in m for m in d["missing"]["youtube"])
    # instagram has no retention %: stays None instead of being estimated
    assert d["compare"]["short/instagram"]["all"]["24h"]["retention_pct"] == (None, 0)
    text = ex.arabic(d)
    assert "impressions" in text and "23:10" in text


def test_public_summary_has_counts_only():
    d = ex.build(db(), datetime(2026, 12, 20, tzinfo=timezone.utc), SCHED, DOCS)
    s = ex.public_summary(d)
    assert "1000" not in s and "views" not in s


def test_real_schedule_arms_cover_the_planned_films():
    a = ex.arms(ex.load_schedule())
    assert a["05-planets-real-footage"] == "B" and list(a.values()).count("A") == 7 == list(a.values()).count("B")


def test_72h_late_is_marked_missed_not_read():
    pr = {"published_at": "2026-12-01T00:00:00Z", "snapshots": [{"label": l} for l in ("1h", "6h", "24h", "48h")]}
    assert collect.due(pr, datetime(2026, 12, 5, 6, tzinfo=timezone.utc)) == (None, ["72h"])
    pr["snapshots"].append({"label": "72h", "missed": True})
    assert collect.due(pr, datetime(2026, 12, 8, 1, tzinfo=timezone.utc)) == ("7d", [])


def test_both_times_explicit():
    at = datetime(2026, 12, 15, 0, 10, tzinfo=timezone.utc)
    assert ex.both_times(at) == "الثلاثاء 15 ديسمبر 2026، 03:10 بالأردن = الثلاثاء 15 ديسمبر 2026، 00:10 UTC"
    at = datetime(2026, 12, 16, 20, 10, tzinfo=timezone.utc)
    assert ex.both_times(at).startswith("الأربعاء 16 ديسمبر 2026، 23:10 بالأردن")


def test_late_film_is_not_counted_on_its_arm():
    sched = {"documentary_experiment": {"decide_after": "2027-01-17", "end": "2027-01-10", "slots": [
        {"arm": "A", "doc": "content/documentaries/06-x.json", "release_utc": "2026-12-16T20:10:00Z"},
        {"arm": "B", "doc": "content/documentaries/05-y.json", "release_utc": "2026-12-15T00:10:00Z"}]}}
    d = db()
    d["videos"]["06-x"]["platforms"]["youtube"]["public_at"] = "2026-12-16T20:10:00Z"      # on time
    d["videos"]["05-y"]["platforms"]["youtube"]["public_at"] = "2026-12-15T01:40:00Z"      # 90 min late
    e = ex.build(d, datetime(2026, 12, 20, tzinfo=timezone.utc), sched, DOCS)
    doc = e["compare"]["documentary/youtube"]
    assert "A" in doc and "B" not in doc and "late" in doc
    assert e["experiment"]["late"][0]["id"] == "05-y" and e["experiment"]["late"][0]["late_min"] == 90
    assert "متأخرة" in ex.arabic(e)


def test_reach_parse_and_window_never_zero_fill():
    from growth import reach
    csv_text = ("date,channel_id,video_id,video_thumbnail_impressions,video_thumbnail_impressions_ctr\n"
                "20261215,C,V1,1000,0.05\n20261215,C,V1,1000,0.03\n20261216,C,V1,500,0.02\n")
    p = reach.parse(csv_text)
    assert p["V1"]["2026-12-15"] == {"impressions": 2000, "ctr": 0.04}
    db_ = {"reach": {"days": p, "covered": ["2026-12-15", "2026-12-16"]}}
    # published 15 Dec 01:00 UTC = 14 Dec Pacific: window starts before the covered days -> None
    assert reach.window(db_, "V1", "2026-12-15T01:00:00Z", 1) is None
    assert reach.window(db_, "V1", "2026-12-15T12:00:00Z", 1) == {"impressions": 2000, "ctr": 0.04}
    assert reach.window(db_, "V1", "2026-12-15T12:00:00Z", 3) is None          # 17 Dec not covered yet
    assert reach.window(db_, "V2", "2026-12-15T12:00:00Z", 1) is None          # no row: absent, not 0


def test_reach_summary_waits_and_never_zero():
    from growth import reach
    s = reach.summary({"reach": {"job": {"id": "j", "created": "2026-12-13T18:49:30.349642Z"}, "days": {}}})
    assert "بانتظار" in s["state"] and "2026-12-15" in s["state"] and s["videos"] == []
    db = {"reach": {"job": {"id": "j"}, "covered": ["2026-12-10", "2026-12-12"], "days": {
        "abc": {"2026-12-10": {"impressions": 100, "ctr": 5.0}, "2026-12-11": {"impressions": 300, "ctr": 1.0}}}}}
    s = reach.summary(db, {"abc": "Lions"})
    assert s["videos"][0] == {"video": "Lions", "impressions": 400, "ctr": 2.0, "days": 2,
                              "from": "2026-12-10", "to": "2026-12-11"}
    assert "2026-12-10" in s["state"]
