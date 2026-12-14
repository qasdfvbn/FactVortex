"""Published content protection (PUBLISHED_CONTENT_PROTECTION.md).

No normal code path may delete a published video, hide it or change its privacy, and the
monitor/audit may only read. Performance (views, engagement, CTR), duplicates or a failed record
save never lead to anything but a human alert."""
import json
import re
from pathlib import Path

import yaml

from growth import video_audit as va

ROOT = Path(__file__).resolve().parent.parent
CODE_DIRS = ["yt", "social", "growth", "studio", "tools", ".github/workflows"]
CODE_EXT = {".py", ".js", ".sh", ".yml", ".yaml"}


def code_files():
    for d in CODE_DIRS:
        for f in (ROOT / d).rglob("*"):
            if f.suffix in CODE_EXT and f.is_file():
                yield f


FORBIDDEN = [
    (r"videos\(\)\s*\.\s*(delete|update)\b", "YouTube videos.delete/update"),
    (r"playlistItems\(\)\s*\.\s*(delete|update)\b", "removing from playlists"),
    (r"\bset_private\b|\bdelete_video\b|\bunpublish\b|\bhide_video\b", "delete/hide helper"),
    (r"requests\.delete\(|method\s*=\s*[\"']DELETE[\"']|-X\s*DELETE", "HTTP DELETE"),
    (r"[\"']unlisted[\"']", "unlisted privacy"),
]


def test_no_code_can_delete_or_hide_a_published_video():
    bad = []
    for f in code_files():
        text = f.read_text(errors="ignore")
        for pat, what in FORBIDDEN:
            if what == "unlisted privacy" and f.name == "video_audit.py":
                continue  # it only names the status it reads back from the API
            for m in re.finditer(pat, text):
                bad.append(f"{f.relative_to(ROOT)}: {what}: {m.group(0)}")
    assert not bad, "\n".join(bad)


def test_privacy_is_only_set_at_upload_time():
    hits = [str(f.relative_to(ROOT)) for f in code_files()
            if f.suffix == ".py" and "privacyStatus" in f.read_text(errors="ignore")
            and f.name != "video_audit.py"]
    assert hits == ["yt/upload.py"], hits
    up = (ROOT / "yt/upload.py").read_text()
    assert ".insert(" in up and ".update(" not in up.replace("body.update(", "")


def test_publishing_token_cannot_edit_or_delete():
    """youtube.upload + youtube.readonly cannot call videos.delete or videos.update; the full
    'youtube' or 'youtube.force-ssl' scopes could, so they are not requested."""
    from yt import upload
    assert set(upload.SCOPES) <= {"https://www.googleapis.com/auth/youtube.upload",
                                  "https://www.googleapis.com/auth/youtube.readonly"}


def test_release_asset_cleanup_is_not_platform_deletion():
    """The only 'delete' calls left remove our own GitHub release copies after publishing."""
    for f in ("social/publish.py", "yt/readystore.py"):
        t = (ROOT / f).read_text()
        for line in t.splitlines():
            if "delete" in line.lower() and "_gh(" in line:
                assert "delete-asset" in line, line


# ------------------------------------------------------------------ audit is read-only
class FakeService:
    """Answers list calls; any other method raises, so a write can never go unnoticed."""

    def __init__(self, items, channel):
        self.items, self.channel, self.called = items, channel, []

    def __getattr__(self, resource):
        svc = self

        class R:
            def list(self, **kw):
                svc.called.append(f"{resource}.list")

                class E:
                    def execute(_):
                        if resource == "videos":
                            ids = kw["id"].split(",")
                            return {"items": [svc.items[i] for i in ids if i in svc.items]}
                        if resource == "channels":
                            return {"items": [{"contentDetails": {"relatedPlaylists": {"uploads": "UU"}}}]}
                        return {"items": [{"contentDetails": {"videoId": v}} for v in svc.channel]}
                return E()

            def __getattr__(self, name):
                raise AssertionError(f"write call attempted: {resource}.{name}")
        return lambda: R()


def item(vid, privacy="public", views=0, likes=0, upload="processed", **cd):
    return {"id": vid, "snippet": {"title": vid, "publishedAt": "2026-12-12T00:00:00Z"},
            "status": {"privacyStatus": privacy, "uploadStatus": upload},
            "contentDetails": cd, "statistics": {"viewCount": str(views), "likeCount": str(likes)}}


def rec(*ids):
    return {v: {"content_id": f"c-{v}", "title": v, "recorded_status": "published", "sources": ["done"]}
            for v in ids}


def run(items, channel, recorded):
    svc = FakeService(items, channel)
    rep = va.audit(va.ReadOnlyYouTube(svc), "owner", recorded)
    assert set(svc.called) <= va.READ_METHODS
    assert all(r["action"] in va.ACTIONS for r in rep["rows"])
    return rep


def test_scenarios_never_delete_hide_or_reupload():
    items = {"zero": item("zero", views=0), "few": item("few", views=7),
             "quiet": item("quiet", views=40, likes=0), "dupA": item("dupA"), "dupB": item("dupB"),
             "noshelf": item("noshelf"), "priv": item("priv", privacy="private"),
             "orphan": item("orphan")}
    channel = ["zero", "few", "quiet", "dupA", "dupB", "priv", "orphan"]  # 'noshelf' not listed
    r = run(items, channel, rec("zero", "few", "quiet", "dupA", "dupB", "noshelf", "priv", "gone"))
    by = {x["video_id"]: x for x in r["rows"]}
    # weak performance and duplicates: nothing at all
    for v in ("zero", "few", "quiet", "dupA", "dupB"):
        assert by[v]["verified_status"] == "public" and by[v]["action"] == "none"
    # present via the API but missing from a channel list (Shorts shelf): reported, still public
    assert by["noshelf"]["verified_status"] == "public" and "not in the channel uploads" in by["noshelf"]["issue"]
    # private / gone: alert for a human only
    assert by["priv"]["action"] == "alert" and by["gone"]["verified_status"] == "unavailable"
    # uploaded but the record save failed: listed, not re-uploaded or removed
    assert r["on_channel_not_recorded"] == ["orphan"]
    assert r["counts"]["public"] == 6 and r["counts"]["private"] == 1 and r["counts"]["unavailable"] == 1


def test_read_only_wrapper_refuses_writes():
    yt = va.ReadOnlyYouTube(FakeService({}, []))
    try:
        yt._list("videos.delete")
    except AssertionError:
        pass
    else:
        raise AssertionError("delete was not refused")
    assert set(va.ACTIONS) == {"none", "alert"}
    for status in ("public", "private", "unlisted", "restricted", "processing", "unavailable", "unverifiable"):
        assert va.decide(status) in va.ACTIONS


def test_api_failure_is_unverifiable_not_deleted():
    class Broken:
        def __getattr__(self, _):
            raise RuntimeError("quota")
    rep = va.audit(va.ReadOnlyYouTube(Broken()), "owner", rec("a"))
    assert rep["rows"][0]["verified_status"] == "unverifiable" and rep["rows"][0]["action"] == "alert"


def test_restrictions_are_classified_not_guessed():
    assert va.classify(item("r", upload="rejected"))[0] == "restricted"
    assert va.classify(item("a", contentRating={"ytRating": "ytAgeRestricted"}))[0] == "restricted"
    assert va.classify(item("u", privacy="unlisted"))[0] == "unlisted"
    assert va.classify(None, "public")[0] == "unavailable"


def test_ledger_and_records_are_audited():
    r = va.recorded()
    led = json.loads((ROOT / "content/audit/youtube_ledger.json").read_text())
    for u in led["uploads"]:
        assert u["video_id"] in r


# ------------------------------------------------------------------ workflows
def test_monitor_workflow_is_read_only_and_independent():
    w = yaml.safe_load((ROOT / ".github/workflows/video-monitor.yml").read_text())
    assert w["permissions"] == {"contents": "read", "issues": "write"}
    text = (ROOT / ".github/workflows/video-monitor.yml").read_text()
    for secret in ("YT_REFRESH_TOKEN", "YT_CLIENT_SECRET", "META_ACCESS_TOKEN"):
        assert secret not in text
    assert w["concurrency"]["group"] == "video-monitor"
    assert "yt.run" not in text and "social.publish" not in text and "save_state" not in text


def test_publishing_runs_check_out_the_branch_now_not_the_dispatch_commit():
    """Root cause of the 038 duplicate: a queued run checked out the commit of its dispatch and
    did not see the record the previous run had just saved."""
    for name in ("make-video.yml", "make-documentary.yml", "meta-publish.yml"):
        w = yaml.safe_load((ROOT / ".github/workflows" / name).read_text())
        for job in w["jobs"].values():
            for step in job.get("steps", []):
                if str(step.get("uses", "")).startswith("actions/checkout"):
                    assert step.get("with", {}).get("ref"), f"{name}: checkout without a branch ref"


def test_documentary_never_shows_black_mid_film():
    """Documentary 05 QC (13 Dec): a clip went dark mid-shot. Dark frames are replaced by the last
    lit picture with a push-in (moving, so the freeze check stays happy)."""
    import numpy as np
    from studio.realdoc import RealDoc, near_black
    d = RealDoc.__new__(RealDoc)
    lit = np.full((1080, 1920, 3), 90, np.uint8)
    black = np.zeros_like(lit)
    assert d._no_black(black) is black                      # nothing lit yet: left as is
    assert d._no_black(lit) is lit
    a, b = d._no_black(black), d._no_black(black)
    assert not near_black(a) and not near_black(b)
    planet = black.copy(); planet[300:780, 700:1220] = 200  # a planet on space is not "black"
    assert not near_black(planet)


def test_finished_frame_never_black_after_shade_and_chapter_card():
    """Documentary 13 (14 Dec): dim dark-blue space shots passed the raw-picture check but went
    black once the vignette / subtitle shade / chapter-card dimming were drawn. The check now
    runs on the finished frame, with luma as the encoder sees it."""
    import numpy as np
    from studio.realdoc import RealDoc, near_black, H, W
    space = np.zeros((H, W, 3), np.uint8); space[..., 2] = 40; space[..., 1] = 8   # dark blue
    assert near_black(space)                       # luma ~9: blackdetect would call it black
    lit = np.full((H, W, 3), 90, np.uint8)
    shots = [{"start": 0.0, "end": 10.0, "media": None}, {"start": 10.0, "end": 20.0, "media": None}]
    chapters = [{"start": 12.0, "end": 15.0, "num": 1, "title": "The far side"}]
    d = RealDoc({"title": "The Moon"}, shots, [], chapters, 20.0)
    d._shot_frame = lambda k, t: lit if k == 0 else space
    for t in (6.0, 11.0, 13.0, 16.0, 19.9):        # lit, then dark shot, during and after a card
        assert not near_black(d.frame(t)[..., :3]), t
    d2 = RealDoc({"title": "The Moon"}, shots, [], chapters, 20.0)
    d2._shot_frame = lambda k, t: space            # dark from the first frame: nothing to hold
    assert not near_black(d2.frame(13.0)[..., :3])
