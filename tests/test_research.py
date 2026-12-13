"""Video research: metadata-only, age-normalised, English, no invented metrics."""
import datetime as dt
import json

from growth import research as r

NOW = dt.datetime(2026, 12, 14, tzinfo=dt.timezone.utc)


def vid(i, title, days, views, dur, ch="C1", likes=True, lang="en", desc=""):
    st = {"viewCount": str(views)}
    if likes:
        st["likeCount"] = str(views // 50)
    return {"id": f"v{i}", "snippet": {"title": title, "channelId": ch, "channelTitle": ch, "defaultAudioLanguage": lang,
                                        "publishedAt": (NOW - dt.timedelta(days=days)).strftime("%Y-%m-%dT%H:%M:%SZ"),
                                        "description": desc, "thumbnails": {"high": {"url": "https://i.ytimg.com/x.jpg"}}},
            "statistics": st, "contentDetails": {"duration": dur}}


class Fake:
    def __init__(self, vids, chans):
        self.v, self.c, self.search_calls = vids, chans, 0
    def search(self, q, d, after):
        self.search_calls += 1; return [v["id"] for v in self.v]
    def channel_videos(self, cid, after):
        self.search_calls += 1; return []
    def videos(self, ids):
        return [v for v in self.v if v["id"] in ids]
    def channels(self, ids):
        return {k: v for k, v in self.c.items() if k in ids}


def chan(name, subs):
    return {"snippet": {"title": name}, "statistics": {"subscriberCount": str(subs)}}


def test_old_big_video_does_not_outrank_young_fast_one():
    a = r.analyse(vid(1, "Old classic", 2000, 10_000_000, "PT40S"), chan("C1", 1_000_000), NOW)
    b = r.analyse(vid(2, "Why do cats purr?", 10, 1_000_000, "PT45S"), chan("C1", 1_000_000), NOW)
    ranked = r.rank([a, b])
    assert ranked[0]["id"] == "v2"                     # 100k/day beats 5k/day despite 10x fewer views
    assert b["title_features"]["question"] and b["format"] == "short"


def test_hidden_likes_are_missing_not_zero_and_limits_are_stated():
    a = r.analyse(vid(1, "x", 5, 1000, "PT10M", likes=False), None, NOW)
    assert a["likes"] is None and a["like_rate"] is None and a["views_per_subscriber"] is None
    assert a["analysis_level"] == "metadata-only" and "not retrieved" in a["limitations"]
    assert "retention" not in json.dumps(a) and "ctr" not in json.dumps(a).lower()


def test_chapters_from_description():
    a = r.analyse(vid(1, "x", 5, 1000, "PT10M", desc="0:00 Intro\n1:30 Part one\n4:00 Part two\n8:00 End"), None, NOW)
    assert a["chapters"] == {"count": 4, "mean_seconds": 150, "first_seconds": 90}


def test_run_writes_report_english_only_and_skips_unverified_channels(tmp_path):
    vids = [vid(i, f"The strangest animal number {i}", 30 + i, 100000 * (i + 1), "PT50S" if i % 2 else "PT12M",
                ch=f"C{i % 3}") for i in range(12)]
    vids.append(vid(99, "Видео на русском", 5, 9_000_000, "PT50S", lang="ru"))
    chans = {f"C{i}": chan(f"C{i}", 500000) for i in range(3)}
    chans["UCHnyfMqiRRG1u-2MsSQLbXA"] = chan("Not Veritasium", 1)
    chosen, pat = r.run(Fake(vids, chans), tmp_path, limit=9, now=NOW, log=lambda *a: None)
    assert "v99" not in {a["id"] for a in chosen} and len(chosen) == 9
    data = json.loads(next(tmp_path.glob("*-W*/videos.json")).read_text())
    assert any("Veritasium" in n for n in data["notes"])
    rep = next(tmp_path.glob("*-W*/REPORT.md")).read_text()
    assert "metadata-only" in rep and (tmp_path / "patterns.json").exists()
    assert data["search_calls"] <= r.SEARCH_BUDGET
