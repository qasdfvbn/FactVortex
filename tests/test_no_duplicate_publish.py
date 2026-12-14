"""The same content is never published twice, even when two runs overlap or a record save fails.

Replays the 038 incident of 13 Dec 2026: run A published, its record reached main seconds before
run B started, run B checked out a stale commit (no record) and published again. Today four
independent layers stop that: (1) one concurrency group per queue/content, (2) a fresh checkout at
job start, (3) the publish record, (4) a check on the platform itself (YouTube latest uploads by
title; Instagram/Facebook latest posts by caption first line) right before uploading."""
import yaml
from pathlib import Path

import social.publish as sp
from social.state import State
from yt import run as runmod

ROOT = Path(__file__).resolve().parent.parent
SCRIPT = {"id": "038-crow-human-faces", "title": "Crows Remember Human Faces",
          "hook": "Crows remember your face for years.", "description": "d", "tags": ["crows"]}


def test_youtube_record_lost_but_upload_on_channel_is_not_repeated(monkeypatch):
    monkeypatch.setattr("social.state.State.__init__", lambda self, *a, **k: setattr(self, "data", {"videos": {}}))
    recent = [("DKttiksv_hk", "Crows Remember Human Faces")]   # run A's upload, no record anywhere
    assert runmod.youtube_already("038-crow-human-faces", "Crows Remember Human Faces", recent) \
        == "https://youtu.be/DKttiksv_hk"


def test_youtube_record_present_is_enough(tmp_path, monkeypatch):
    st = State(tmp_path / "s.json")
    st.video("038-crow-human-faces", title="Crows Remember Human Faces")
    st.mark("038-crow-human-faces", "youtube", "published", url="https://youtu.be/DKttiksv_hk")
    monkeypatch.setattr("social.state.State.__init__",
                        lambda self, *a, **k: setattr(self, "data", st.data))
    assert runmod.youtube_already("038-crow-human-faces", "x", recent=[]) == "https://youtu.be/DKttiksv_hk"


class FakeGraph:
    token = "t"

    def __init__(self, ig_posts, fb_posts):
        self.ig, self.fb = ig_posts, fb_posts

    def token_info(self):
        return {"valid": True}

    def get(self, path, **kw):
        if path.endswith("/media"):
            return {"data": self.ig}
        if path.endswith("/video_reels"):
            return {"data": self.fb}
        return {}


def test_meta_record_lost_but_post_on_platform_is_not_repeated(tmp_path, monkeypatch):
    monkeypatch.setenv("FACEBOOK_PAGE_ID", "P")
    monkeypatch.setenv("INSTAGRAM_ACCOUNT_ID", "I")
    monkeypatch.setattr(sp, "shares_to_facebook", lambda: False)
    monkeypatch.setattr(sp.media, "prepare", lambda v: (v, {"action": "original"}))
    monkeypatch.setattr(sp.media, "sha256", lambda v: "h")
    boom = lambda *a, **k: (_ for _ in ()).throw(AssertionError("posted twice"))
    monkeypatch.setattr(sp.instagram, "publish", boom)
    monkeypatch.setattr(sp.facebook, "publish", boom)
    ig_cap = sp._caption("instagram", SCRIPT)
    fb_cap = sp._caption("facebook", SCRIPT)
    g = FakeGraph([{"id": "18121603265122278", "caption": ig_cap, "permalink": "https://www.instagram.com/reel/Dg3nNN6uFr9/"}],
                  [{"id": "4315288725428287", "description": fb_cap, "permalink_url": "/reel/4315288725428287/"}])
    st = State(tmp_path / "s.json")                     # run B: the stale checkout has no record
    res = sp.publish_meta("038-crow-human-faces", tmp_path / "v.mp4", SCRIPT, state=st, g=g, log=lambda *a: None)
    assert res["instagram"]["status"] == "published" and "Dg3nNN6uFr9" in res["instagram"]["url"]
    assert res["facebook"]["status"] == "published" and "4315288725428287" in res["facebook"]["url"]


def test_meta_record_present_skips_without_asking_the_platform(tmp_path):
    st = State(tmp_path / "s.json")
    st.video("038-crow-human-faces", title="t")
    for p in ("instagram", "facebook"):
        st.mark("038-crow-human-faces", p, "published", url=p)
    res = sp.publish_meta("038-crow-human-faces", tmp_path / "v.mp4", SCRIPT, state=st,
                          g=FakeGraph([], []), log=lambda *a: None)
    assert all(r["status"] == "published" and "no duplicate" in r["note"] for r in res.values())


def _wf(name):
    return yaml.safe_load((ROOT / ".github/workflows" / f"{name}.yml").read_text())


def test_overlapping_runs_are_serialised_and_see_the_latest_records():
    mv = _wf("make-video")
    assert mv["concurrency"]["cancel-in-progress"] is False
    assert "inputs.id" in mv["concurrency"]["group"] and "'queue'" in mv["concurrency"]["group"]
    # a manual Meta publish of one video waits for any run of that same video
    mp = _wf("meta-publish")
    assert mp["concurrency"]["group"].startswith("publish-${{ inputs.id")   # same group as make-video --id
    for name in ("make-video", "make-documentary", "meta-publish"):
        for job in _wf(name)["jobs"].values():
            for step in job.get("steps", []):
                if str(step.get("uses", "")).startswith("actions/checkout"):
                    assert step["with"]["ref"]


def test_every_upload_path_checks_the_platform_first():
    for f, needle in (("yt/run.py", "youtube_already(vid"), ("yt/ytretry.py", "youtube_already(vid"),
                      ("studio/publish_ready.py", "youtube_already(doc"), ("social/publish.py", "_verify_existing(g, p")):
        assert needle in (ROOT / f).read_text(), f


def test_youtube_check_fails_closed_when_channel_unreadable(monkeypatch):
    """Record lost AND the channel cannot be read: never answer "not there" (that would upload a
    second copy). Three tries, then ChannelCheckUnavailable."""
    import pytest
    import yt.upload as up
    monkeypatch.setattr("social.state.State.__init__", lambda self, *a, **k: setattr(self, "data", {"videos": {}}))
    monkeypatch.setattr(runmod.time, "sleep", lambda s: None)
    calls = []

    def down():
        calls.append(1)
        raise ConnectionError("api down")
    monkeypatch.setattr(up, "recent_uploads", down)
    with pytest.raises(runmod.ChannelCheckUnavailable):
        runmod.youtube_already("038-crow-human-faces", "Crows Remember Human Faces")
    assert len(calls) == 3
    flaky = iter([ConnectionError("blip"), [("DKttiksv_hk", "Crows Remember Human Faces")]])

    def once():
        v = next(flaky)
        if isinstance(v, Exception):
            raise v
        return v
    monkeypatch.setattr(up, "recent_uploads", once)          # a passing blip: answered on try 2
    assert runmod.youtube_already("038-crow-human-faces", "Crows Remember Human Faces") == "https://youtu.be/DKttiksv_hk"


def test_documentary_not_uploaded_when_channel_unreadable(tmp_path, monkeypatch):
    import json
    import studio.publish_ready as prd
    import yt.upload as up
    from yt import readystore
    doc = tmp_path / "05-planets.json"; doc.write_text(json.dumps({"id": "05-planets", "title": "Planets"}))
    d = tmp_path / "out"; d.mkdir(); (d / "meta.json").write_text(json.dumps({"title": "Planets"}))

    def unreadable(*a, **k):
        raise runmod.ChannelCheckUnavailable("channel uploads unreadable")
    uploads, queued = [], []
    monkeypatch.setattr(runmod, "youtube_already", unreadable)
    monkeypatch.setattr(up, "upload", lambda *a, **k: uploads.append(1) or "NEW")
    monkeypatch.setattr(readystore, "is_ready", lambda doc: True)
    monkeypatch.setattr(sp, "record_youtube", lambda *a, **k: queued.append(k))
    assert prd.upload_documentary(doc, d, log=lambda *a: None) is None
    assert uploads == [] and queued and queued[0]["retry_at"]      # queued for a later, checked try


def test_retry_queue_leaves_item_queued_when_channel_unreadable(tmp_path, monkeypatch):
    import json
    from yt import ytretry
    import yt.upload as up
    st = State(tmp_path / "s.json")
    st.video("038-crow-human-faces", title="Crows Remember Human Faces")
    st.mark("038-crow-human-faces", "youtube", "queued", retry_at="2026-12-13T00:00:00Z")
    script = tmp_path / "038.json"; script.write_text(json.dumps(SCRIPT))
    monkeypatch.setattr(sp, "script_path_for", lambda vid: script)

    def unreadable(*a, **k):
        raise runmod.ChannelCheckUnavailable("channel uploads unreadable")
    uploads = []
    monkeypatch.setattr(runmod, "youtube_already", unreadable)
    monkeypatch.setattr(up, "upload", lambda *a, **k: uploads.append(1) or "NEW")
    monkeypatch.setattr(runmod, "from_ready", lambda raw: (tmp_path, {"title": "x"}))
    import datetime as dt
    ytretry.run(log=lambda *a: None, now=dt.datetime(2026, 12, 14, tzinfo=dt.timezone.utc), state=st)
    assert uploads == []
    assert st.platform("038-crow-human-faces", "youtube").get("status") == "queued"


def test_every_upload_path_handles_an_unreadable_channel():
    for f in ("yt/run.py", "yt/ytretry.py", "studio/publish_ready.py"):
        assert "except ChannelCheckUnavailable" in (ROOT / f).read_text(), f


def test_meta_not_posted_when_platform_check_fails_and_record_lost(tmp_path, monkeypatch):
    """Record lost AND the Graph API read fails: no blind post. The item is marked uncertain, which
    the retry queue picks up and checks again before posting."""
    from social.graph import MetaError
    monkeypatch.setenv("FACEBOOK_PAGE_ID", "P")
    monkeypatch.setenv("INSTAGRAM_ACCOUNT_ID", "I")
    monkeypatch.setattr(sp, "shares_to_facebook", lambda: False)
    monkeypatch.setattr(sp.media, "prepare", lambda v: (v, {"action": "original"}))
    monkeypatch.setattr(sp.media, "sha256", lambda v: "h")
    boom = lambda *a, **k: (_ for _ in ()).throw(AssertionError("posted without a platform check"))
    monkeypatch.setattr(sp.instagram, "publish", boom)
    monkeypatch.setattr(sp.facebook, "publish", boom)

    class DownGraph(FakeGraph):
        def get(self, path, **kw):
            raise MetaError("Graph API read failed", "transient")
    st = State(tmp_path / "s.json")
    res = sp.publish_meta("038-crow-human-faces", tmp_path / "v.mp4", SCRIPT, state=st,
                          g=DownGraph([], []), log=lambda *a: None)
    assert {r["status"] for r in res.values()} == {"uncertain"}
    assert "038-crow-human-faces" in str(list(st.retryable()))      # picked up by the retry queue
