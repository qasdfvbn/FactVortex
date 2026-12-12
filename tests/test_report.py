from datetime import datetime, timedelta, timezone

from growth import report

NOW = datetime(2026, 12, 14, 9, 0, tzinfo=timezone.utc)


def db_with(n_videos):
    vids = {}
    for i in range(n_videos):
        pub = (NOW - timedelta(days=3, hours=i)).strftime("%Y-%m-%dT%H:%M:%SZ")
        hour = ["00:40", "12:40", "15:40", "18:40", "21:40"][i % 5]
        pub = (NOW - timedelta(days=3)).strftime("%Y-%m-%dT") + hour + ":00Z"
        vids[f"{i:03d}-v"] = {"title": f"Video {i}", "features": {"topic": "space" if i % 2 else "animals", "series": None},
            "platforms": {
                "youtube": {"post_id": f"y{i}", "url": f"https://youtu.be/y{i}", "published_at": pub, "snapshots": [
                    {"label": "24h", "metrics": {"views": 100 + (50 if i % 2 else 0)}},
                    {"label": "48h", "metrics": {"views": 200 + i, "averageViewDuration": 20, "averageViewPercentage": 70}}]},
                "instagram": {"post_id": f"i{i}", "published_at": pub, "snapshots": [
                    {"label": "48h", "metrics": {"views": 30, "shares": 1, "saves": 2, "avg_watch_s": 9.4}}]},
                "facebook": {"post_id": f"f{i}", "published_at": pub, "snapshots": [
                    {"label": "48h", "metrics": {"fb_reels_total_plays": 5, "post_video_avg_time_watched": 5360}}]}}}
    ch = [{"at": (NOW - timedelta(days=d)).strftime("%Y-%m-%dT%H:%MZ"),
           "youtube": {"subscribers": 10 - d, "daily": [{"views": 10, "estimatedMinutesWatched": 60}] * 3,
                       "geography": [{"country": "US", "views": 50}]},
           "instagram": {"followers": 3}, "facebook": {"followers": 1}} for d in (8, 1, 0)]
    return {"videos": vids, "channel": ch, "last_check": {"at": "x", "rows": [["Meta", "token", True, "ok"]]}}


def test_small_sample_makes_no_recommendation():
    d = report.build(db_with(6), NOW)
    assert d["schedule"]["recommend"] is None and "غير كافية" in d["schedule"]["why"]
    assert not d["topics"]["enough"]
    assert d["totals"]["facebook"]["avg_watch_s"] == 5.36 and d["totals"]["instagram"]["saves"] == 12
    assert d["followers"]["youtube"] == {"now": 10, "d1": 1, "d7": 8}
    assert d["monetization"]["watch_hours_window"] == 3.0


def test_enough_data_gives_recommendation_only():
    d = report.build(db_with(40), NOW)
    assert d["topics"]["enough"] and d["topics"]["groups"][0]["group"] == "space"
    s = d["schedule"]
    assert s["recommend"] is None or "اقتراح فقط" in s["recommend"]


def test_arabic_reports():
    d = report.build(db_with(6), NOW)
    daily, weekly = report.arabic(d), report.arabic(d, weekly=True)
    assert "التقرير اليومي" in daily and "إنستغرام" in daily
    assert "خطة الأسبوع" in weekly and "تحقيق الدخل" in weekly and "20%" in weekly


def test_plan_reads_queue_without_changing_it():
    p = report.content_plan(now=NOW)
    assert p["slots"] and p["queue_left"] >= 0 and p["explore_share"] == 0.2
