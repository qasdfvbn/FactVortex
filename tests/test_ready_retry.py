import datetime as dt
import json
import tarfile
from pathlib import Path

import pytest
import yaml

from yt import readystore, upload

ROOT = Path(__file__).resolve().parent.parent
U = dt.timezone.utc


# ---------------------------------------------------------------- YouTube limits (official docs)
def test_limit_kinds_are_told_apart():
    class E(Exception):
        pass
    assert upload.limit_reason(E("reason: uploadRateLimitExceeded")) == "uploadRateLimitExceeded"
    assert upload.limit_reason(E("rateLimitExceeded")) == "rateLimitExceeded"
    assert upload.limit_reason(E("quotaExceeded")) == "quotaExceeded"
    assert upload.limit_reason(E("uploadLimitExceeded")) == "uploadLimitExceeded"
    assert upload.limit_reason(E("backendError")) is None


def test_retry_after_by_kind():
    now = dt.datetime(2026, 12, 14, 12, 0, tzinfo=U)            # 04:00 Pacific (PST)
    assert upload.retry_after("rateLimitExceeded", now) == now + dt.timedelta(minutes=15)
    assert upload.retry_after("uploadRateLimitExceeded", now) == now + dt.timedelta(minutes=15)
    # daily quota: after the next midnight Pacific (08:00 UTC in winter) + 15 min
    assert upload.retry_after("quotaExceeded", now) == dt.datetime(2026, 12, 15, 8, 15, tzinfo=U)
    assert upload.retry_after("uploadLimitExceeded", now) == now + dt.timedelta(hours=24)
    assert upload.retry_after(None, now) == now + dt.timedelta(minutes=30)


def test_no_fixed_upload_count_or_unit_cost_in_code():
    for f in ("yt/upload.py", "growth/inventory.py", "studio/doc2shorts.py"):
        text = (ROOT / f).read_text()
        assert "1,600" not in text and "1600 units" not in text


# ---------------------------------------------------------------- ready store
SCRIPT = {"id": "200-x", "title": "T", "beats": [{"text": "a"}], "media": ["q"], "thumbnail_text": ["A", "B"]}


def test_video_key_ignores_metadata_only():
    k = readystore.video_key(SCRIPT)
    assert readystore.video_key(dict(SCRIPT, title="Other", description="d", category="c",
                                     documentary={"url": "https://youtu.be/x"})) == k
    assert readystore.video_key(dict(SCRIPT, beats=[{"text": "b"}])) != k


@pytest.fixture
def store(tmp_path, monkeypatch):
    monkeypatch.setattr(readystore, "READY", tmp_path / "ready")
    assets = tmp_path / "assets"
    assets.mkdir()
    calls = []

    class R:
        def __init__(self, rc=0):
            self.returncode, self.stderr, self.stdout = rc, "", ""

    def gh(*args):
        calls.append(args)
        if args[:2] == ("release", "upload"):
            src, name = args[3].split("#")
            Path(assets / name).write_bytes(Path(src).read_bytes())
        if args[:2] == ("release", "download"):
            name, dest = args[4], args[6]
            if not (assets / name).exists():
                return R(1)
            Path(dest, name).write_bytes((assets / name).read_bytes())
        if args[:2] == ("release", "delete-asset"):
            (assets / args[3]).unlink(missing_ok=True)
        return R()
    monkeypatch.setattr(readystore, "_gh", gh)
    monkeypatch.setenv("GH_TOKEN", "x")
    out = tmp_path / "out"
    (out / "photos").mkdir(parents=True)
    for f in ("video.mp4", "thumbnail.png", "meta.json", "qc.md", "voice.engine", "voice.words.json"):
        (out / f).write_text("x")
    (out / "photos" / "credits.json").write_text("[]")
    return out, assets, calls


def test_store_fetch_drop(store, tmp_path):
    out, assets, calls = store
    rec = readystore.store(SCRIPT, out, "short", {"studio_qc": "PASS"})
    assert rec["qc"] == "PASS" and (assets / "200-x.tar").exists()
    assert readystore.is_ready(SCRIPT) and not readystore.is_ready(dict(SCRIPT, beats=[{"text": "z"}]))
    got = readystore.fetch(SCRIPT, tmp_path / "use")
    assert got and (got / "video.mp4").exists() and (got / "photos" / "credits.json").exists()
    readystore.drop("200-x")
    assert not readystore.is_ready(SCRIPT) and not (assets / "200-x.tar").exists()


def test_tampered_copy_is_not_used(store, tmp_path):
    out, assets, calls = store
    readystore.store(SCRIPT, out, "short", {})
    with tarfile.open(assets / "200-x.tar", "a") as t:
        t.add(out / "qc.md", arcname="extra.md")
    assert readystore.fetch(SCRIPT, tmp_path / "use") is None   # checksum differs: render instead


# ---------------------------------------------------------------- YouTube's own queue
def test_record_youtube_queued_and_due(tmp_path):
    from social.publish import record_youtube
    from social.state import State
    st = State(tmp_path / "s.json")
    at = dt.datetime(2026, 12, 15, 8, 15, tzinfo=U)
    record_youtube("200-x", "T", error="HttpError: quotaExceeded", state=st, retry_at=at,
                   reason="quotaExceeded", kind="short")
    e = st.platform("200-x", "youtube")
    assert e["status"] == "queued" and e["retry_after"] == "2026-12-15T08:15:00Z"
    assert list(st.youtube_due("2026-12-15T08:00:00Z")) == []
    assert [v for v, _ in st.youtube_due("2026-12-15T08:20:00Z")] == ["200-x"]


def test_youtube_retry_uploads_youtube_only(tmp_path, monkeypatch):
    from social.state import State
    from yt import run as runmod, ytretry
    import social.publish as sp
    st = State(tmp_path / "s.json")
    st.video("200-x", title="T")
    st.mark("200-x", "instagram", "published", url="ig")
    st.mark("200-x", "youtube", "queued", retry_after="2026-12-15T08:15:00Z", kind="short")
    path = tmp_path / "200-x.json"
    path.write_text(json.dumps(SCRIPT))
    monkeypatch.setattr(sp, "script_path_for", lambda vid: path)
    monkeypatch.setattr(runmod, "youtube_already", lambda vid, title, recent=None: None)
    folder = tmp_path / "f"
    folder.mkdir()
    monkeypatch.setattr(runmod, "from_ready", lambda raw: (folder, {"title": "T"}))
    ups = []
    monkeypatch.setattr(upload, "upload", lambda v, m, t: ups.append(v) or "YTID")
    monkeypatch.setattr(readystore, "drop", lambda sid, log=print: None)
    res = ytretry.run(log=lambda *a: None, now=dt.datetime(2026, 12, 15, 9, tzinfo=U), state=st)
    assert res == {"200-x": "https://youtu.be/YTID"} and len(ups) == 1
    assert st.platform("200-x", "youtube")["status"] == "published"
    assert st.platform("200-x", "instagram")["url"] == "ig"           # untouched


def test_youtube_retry_records_an_earlier_upload_instead_of_repeating(tmp_path, monkeypatch):
    from social.state import State
    from yt import run as runmod, ytretry
    import social.publish as sp
    st = State(tmp_path / "s.json")
    st.video("200-x", title="T")
    st.mark("200-x", "youtube", "queued", retry_after="2026-12-15T08:15:00Z", kind="short")
    path = tmp_path / "200-x.json"
    path.write_text(json.dumps(SCRIPT))
    monkeypatch.setattr(sp, "script_path_for", lambda vid: path)
    monkeypatch.setattr(runmod, "youtube_already", lambda vid, title, recent=None: "https://youtu.be/OLD")
    monkeypatch.setattr(upload, "upload", lambda *a: (_ for _ in ()).throw(AssertionError("no upload")))
    monkeypatch.setattr(readystore, "drop", lambda sid, log=print: None)
    ytretry.run(log=lambda *a: None, now=dt.datetime(2026, 12, 15, 9, tzinfo=U), state=st)
    assert st.platform("200-x", "youtube")["url"] == "https://youtu.be/OLD"


# ---------------------------------------------------------------- concurrency
LIVE = ("make-video", "make-documentary", "retry-publish")


def wf(name):
    return yaml.safe_load((ROOT / ".github/workflows" / f"{name}.yml").read_text())


def test_live_runs_are_never_cancelled_and_share_no_group_with_tests():
    groups = {}
    for f in (ROOT / ".github/workflows").glob("*.yml"):
        c = yaml.safe_load(f.read_text()).get("concurrency")
        if c:
            groups[f.stem] = c
    for n in LIVE:
        assert groups[n]["cancel-in-progress"] is False
    live = {groups[n]["group"] for n in LIVE}
    for n, c in groups.items():
        if n not in LIVE:
            assert c["group"] not in live, n
    assert "publish-doc-" in groups["make-documentary"]["group"]
    assert groups["make-video"]["group"] != groups["make-documentary"]["group"]


def test_prerender_publishes_nothing():
    text = (ROOT / ".github/workflows/prerender.yml").read_text()
    assert "--upload" not in text and "YT_REFRESH_TOKEN" not in text and "META_ACCESS_TOKEN" not in text


# ---------------------------------------------------------------- documentary Shorts
def test_planned_doc_short_keeps_its_narration_when_the_film_is_published(tmp_path, monkeypatch):
    from studio import doc2shorts as d
    (tmp_path / "out").mkdir()
    (tmp_path / "schedule.json").write_text((ROOT / "schedule.json").read_text())
    monkeypatch.setattr(d, "OUT", tmp_path / "out")
    monkeypatch.setattr(d, "ROOT", tmp_path)
    monkeypatch.setattr(d, "DONE", tmp_path / "done")
    rel = "2026-12-15T00:10:00Z"
    first = d.write("05-planets-real-footage", rel, now=dt.datetime(2026, 12, 13, tzinfo=U))
    f = tmp_path / "out" / "05-planets-real-footage" / f"{first[0]['id']}.json"
    s = json.loads(f.read_text())
    s["beats"][0]["text"] = "Edited and rendered ahead."
    f.write_text(json.dumps(s))
    d.write("05-planets-real-footage", rel, video_id="ABCDEFGHIJK", now=dt.datetime(2026, 12, 13, tzinfo=U))
    s2 = json.loads(f.read_text())
    assert s2["beats"][0]["text"] == "Edited and rendered ahead."
    assert s2["documentary"]["url"] == "https://youtu.be/ABCDEFGHIJK"


def test_doc_short_waits_for_its_film(tmp_path, monkeypatch):
    from studio import doc2shorts as d
    from yt import run
    monkeypatch.setattr(d, "OUT", tmp_path)
    (tmp_path / "schedule.json").write_text(json.dumps([{"id": "d05-1-x", "at": "2026-12-15T06:10:00Z"}]))
    monkeypatch.setattr(run, "DONE", tmp_path / "done")
    p = tmp_path / "d05-1-x.json"
    p.write_text(json.dumps({"id": "d05-1-x", "documentary": {"id": "05-planets-real-footage"}}))
    made = []
    monkeypatch.setattr(run, "make", lambda *a, **k: made.append(1))
    run.run_script(p, ["youtube", "instagram", "facebook"], True, True, False)
    assert made == []
    e = json.loads((tmp_path / "schedule.json").read_text())[0]
    assert e["at"] > "2026-12-15T06:10:00Z" and e["log"][0]["event"] == "postponed"
