"""Unit tests for the Meta publishing layer. No network: every HTTP call goes to a fake."""
import json
import shutil
import subprocess
from pathlib import Path

import pytest

from social import captions, facebook, instagram, media, publish
from social.graph import Graph, MetaError, classify, redact
from social.state import State

TOKEN = "EAAtesttoken1234567890abcdefghijklmnop"
SCRIPT = {"id": "999-test-fact", "title": "Honey Never Spoils",
          "description": "Edible honey was found in ancient Egyptian tombs. It has very little water. "
                         "Bees add an enzyme.\n\nAnimated diagrams are simplified.",
          "tags": ["honey", "bees", "ancient egypt", "science facts", "shorts"]}
HAS_FFMPEG = shutil.which("ffmpeg") is not None


class Fake:
    """Routes (method, url-substring) to queued responses and records every call."""

    def __init__(self, routes):
        self.routes, self.calls = routes, []

    def __call__(self, method, url, headers, body, timeout):
        self.calls.append((method, url, headers))
        # only debug_token needs the token as a query value (Meta's API); never anywhere else
        assert TOKEN not in url or "/debug_token?" in url, "token must never be in a URL"
        if body and method == "POST" and not url.startswith("https://rupload"):
            assert TOKEN.encode() not in body
            from urllib.parse import parse_qsl
            url = url + ("&" if "?" in url else "?") + "&".join(f"{k}=" for k, _ in parse_qsl(body.decode()))
        for (m, frag), resp in self.routes.items():
            if m == method and frag in url:
                r = resp.pop(0) if isinstance(resp, list) and len(resp) > 1 else (resp[0] if isinstance(resp, list) else resp)
                if isinstance(r, Exception):
                    raise r
                status, data = r
                return status, json.dumps(data).encode()
        if method == "GET" and ("/media?fields=id%2Ccaption" in url or "/video_reels?fields=id%2Cdescription" in url):
            return 200, json.dumps({"data": []}).encode()   # the look-before-posting check: nothing yet
        raise AssertionError(f"unexpected {method} {url}")

    def posts(self):
        return [c for c in self.calls if c[0] == "POST"]


def graph(routes):
    f = Fake(routes)
    return Graph(token=TOKEN, version="v24.0", transport=f, sleep=lambda s: None), f


@pytest.fixture
def env(monkeypatch, tmp_path):
    monkeypatch.setenv("META_ACCESS_TOKEN", TOKEN)
    monkeypatch.setenv("FACEBOOK_PAGE_ID", "111")
    monkeypatch.setenv("INSTAGRAM_ACCOUNT_ID", "222")
    monkeypatch.delenv("GH_TOKEN", raising=False)
    monkeypatch.setenv("GITHUB_STEP_SUMMARY", str(tmp_path / "summary.md"))
    return tmp_path


@pytest.fixture
def video(tmp_path):
    if not HAS_FFMPEG:
        pytest.skip("ffmpeg not installed")
    out = tmp_path / "video.mp4"
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-f", "lavfi", "-i", "testsrc=size=1080x1920:rate=30",
                    "-f", "lavfi", "-i", "sine=frequency=440:sample_rate=48000", "-t", "4",
                    "-c:v", "libx264", "-pix_fmt", "yuv420p", "-c:a", "aac", "-movflags", "+faststart",
                    str(out)], check=True)
    return out


TOKEN_OK = (200, {"data": {"is_valid": True, "type": "PAGE", "scopes": [
    "instagram_basic", "instagram_content_publish", "pages_read_engagement", "pages_manage_posts",
    "pages_show_list", "public_profile"], "expires_at": 0, "data_access_expires_at": 1999999999}})


def ok_routes():
    return {
        ("GET", "/debug_token"): [TOKEN_OK],
        ("GET", "/222/content_publishing_limit"): [(200, {"data": [{"quota_usage": 1, "config": {"quota_total": 100}}]})],
        ("POST", "/222/media_publish"): [(200, {"id": "IGMEDIA"})],
        ("POST", "/222/media"): [(200, {"id": "CONT", "uri": "https://rupload.facebook.com/ig-api-upload/v24.0/CONT"})],
        ("POST", "ig-api-upload"): [(200, {"success": True})],
        ("GET", "/CONT"): [(200, {"status_code": "IN_PROGRESS"}), (200, {"status_code": "FINISHED"})],
        ("GET", "/IGMEDIA"): [(200, {"id": "IGMEDIA", "permalink": "https://www.instagram.com/reel/abc/"})],
        ("POST", "/111/video_reels"): [(200, {"video_id": "FBV", "upload_url": "x"}), (200, {"success": True})],
        ("POST", "video-upload"): [(200, {"success": True})],
        ("GET", "/FBV?fields=status"): [(200, {"status": {"video_status": "processing", "publishing_phase": {"status": "not_started"}}}),
                                        (200, {"status": {"video_status": "ready", "publishing_phase": {"status": "complete"}}})],
        ("GET", "/FBV?fields=permalink_url"): [(200, {"permalink_url": "/reel/FBV"})],
    }


# ---------------------------------------------------------------- security
def test_redact_hides_tokens(env):
    s = redact(f"https://x/?access_token={TOKEN}&a=1 Authorization: OAuth {TOKEN} {TOKEN}")
    assert TOKEN not in s and "access_token=***" in s


def test_token_only_in_header(env):
    g, f = graph({("GET", "/me"): [(200, {"id": "1", "name": "Fact Vortex"})]})
    g.get("me", fields="id,name")
    method, url, headers = f.calls[0]
    assert TOKEN not in url and headers["Authorization"] == f"OAuth {TOKEN}"


# ---------------------------------------------------------------- errors / retries
def test_classify():
    assert classify(400, {"error": {"code": 190, "message": "expired"}}).kind == "auth"
    assert classify(400, {"error": {"code": 10}}).kind == "permission"
    assert classify(400, {"error": {"code": 4}}).kind == "rate"
    assert classify(400, {"error": {"code": 9, "error_subcode": 2207042}}).kind == "rate"
    assert classify(500, {"error": {"code": 1}}).kind == "transient"
    assert classify(400, {"error": {"code": 100}}).kind == "permanent"
    assert classify(503, None).kind == "transient"


def test_retries_transient_then_succeeds(env):
    g, f = graph({("GET", "/me"): [(500, {"error": {"code": 2, "is_transient": True}}), (200, {"id": "1"})]})
    assert g.get("me")["id"] == "1" and len(f.calls) == 2


def test_timeout_is_retried(env):
    g, f = graph({("GET", "/me"): [TimeoutError("slow"), (200, {"id": "1"})]})
    assert g.get("me")["id"] == "1"


def test_permanent_error_not_retried(env):
    g, f = graph({("GET", "/me"): [(400, {"error": {"code": 190, "message": f"bad {TOKEN}"}})]})
    with pytest.raises(MetaError) as e:
        g.get("me")
    assert e.value.kind == "auth" and len(f.calls) == 1 and TOKEN not in str(e.value)


def test_retries_are_bounded(env):
    g, f = graph({("GET", "/me"): [(500, {"error": {"code": 1}})]})
    with pytest.raises(MetaError):
        g.get("me")
    assert len(f.calls) == g.retries + 1


# ---------------------------------------------------------------- captions
def test_captions_per_platform():
    ig, fb = captions.instagram(SCRIPT), captions.facebook(SCRIPT)
    assert ig.startswith("Honey Never Spoils") and "@fact.vortexofficial" in ig and "#Honey" in ig
    assert "#Shorts" not in ig and len(ig) <= 2200
    assert "?" in fb and "#Honey" in fb and "Which honey fact" in fb
    assert "wombat fact should" in captions.facebook({**SCRIPT, "tags": ["wombat facts", "animal facts"]})
    assert not any(b in fb.lower() for b in ("like if", "share if", "tag a friend", "comment yes"))
    assert captions.dedupe_key(ig) == captions.dedupe_key("honey never spoils 🤯\nother")


# ---------------------------------------------------------------- media
def test_media_compliant_original_kept(video):
    up, rep = media.prepare(video)
    assert up == video and rep["action"] == "original"


def test_media_wrong_size_transcoded(tmp_path):
    if not HAS_FFMPEG:
        pytest.skip("ffmpeg not installed")
    v = tmp_path / "wide.mp4"
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-f", "lavfi", "-i", "testsrc=size=1280x720:rate=25",
                    "-f", "lavfi", "-i", "sine", "-t", "4", "-c:v", "libx264", "-c:a", "aac", str(v)], check=True)
    up, rep = media.prepare(v)
    info = media.probe(up)
    assert rep["action"] == "transcode" and (info["width"], info["height"]) == (1080, 1920)
    assert abs(info["fps"] - 30) < 0.05 and info["faststart"] and info["acodec"] == "aac"


def test_media_too_short_rejected(tmp_path):
    if not HAS_FFMPEG:
        pytest.skip("ffmpeg not installed")
    v = tmp_path / "short.mp4"
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-f", "lavfi", "-i", "testsrc=size=1080x1920:rate=30",
                    "-t", "1", "-c:v", "libx264", str(v)], check=True)
    with pytest.raises(ValueError):
        media.prepare(v)


# ---------------------------------------------------------------- publishing flows
def test_both_platforms_publish(env, video):
    g, f = graph(ok_routes())
    st = State(env / "state.json")
    res = publish.publish_meta("999-test-fact", video, SCRIPT, state=st, g=g, log=lambda *a: None)
    assert res["instagram"] == {"status": "published", "url": "https://www.instagram.com/reel/abc/"}
    assert res["facebook"]["url"] == "https://www.facebook.com/reel/FBV"
    saved = json.loads((env / "state.json").read_text())["videos"]["999-test-fact"]
    assert saved["platforms"]["instagram"]["post_id"] == "IGMEDIA" and saved["sha256"]
    assert saved["platforms"]["facebook"]["status"] == "published"


def test_duplicate_prevented(env, video):
    g, f = graph(ok_routes())
    st = State(env / "state.json")
    publish.publish_meta("999-test-fact", video, SCRIPT, state=st, g=g, log=lambda *a: None)
    n = len(f.posts())
    res = publish.publish_meta("999-test-fact", video, SCRIPT, state=st, g=g, log=lambda *a: None)
    assert len(f.posts()) == n and "already published" in res["instagram"]["note"]


def test_one_platform_failing_does_not_stop_other(env, video):
    r = ok_routes()
    r[("POST", "/222/media")] = [(400, {"error": {"code": 100, "message": "Invalid parameter"}})]
    g, f = graph(r)
    st = State(env / "state.json")
    res = publish.publish_meta("999-test-fact", video, SCRIPT, state=st, g=g, log=lambda *a: None)
    assert res["instagram"]["status"] == "blocked" and res["facebook"]["status"] == "published"
    assert list(st.retryable()) == []  # permanent: no endless retries


def test_transient_failure_is_retried_later_only_for_that_platform(env, video):
    r = ok_routes()
    r[("POST", "/222/media")] = [(503, {"error": {"code": 2, "is_transient": True}})]
    g, f = graph(r)
    st = State(env / "state.json")
    publish.publish_meta("999-test-fact", video, SCRIPT, state=st, g=g, log=lambda *a: None)
    assert list(st.retryable()) == [("999-test-fact", "instagram")]
    # next run: IG works, FB must not be posted again
    g2, f2 = graph(ok_routes() | {("GET", "/222/media?"): [(200, {"data": []})]})
    res = publish.publish_meta("999-test-fact", video, SCRIPT, ["instagram", "facebook"], state=st, g=g2,
                               log=lambda *a: None)
    assert res["instagram"]["status"] == "published"
    assert not any("/video_reels" in c[1] for c in f2.posts())


def test_uncertain_is_verified_before_retry(env, video):
    st = State(env / "state.json")
    st.video("999-test-fact", title="x")
    st.attempt("999-test-fact", "instagram")
    st.mark("999-test-fact", "instagram", "uncertain", caption=captions.instagram(SCRIPT))
    r = ok_routes()
    r[("GET", "/222/media?")] = [(200, {"data": [{"id": "OLD", "caption": captions.instagram(SCRIPT),
                                                  "permalink": "https://www.instagram.com/reel/old/"}]})]
    g, f = graph(r)
    res = publish.publish_meta("999-test-fact", video, SCRIPT, ["instagram"], state=st, g=g, log=lambda *a: None)
    assert res["instagram"]["url"].endswith("/old/") and not f.posts()


def test_expired_token_blocks_without_retry(env, video):
    g, f = graph({("GET", "/debug_token"): [(200, {"data": {"is_valid": False, "error": {"message": "expired"}}})]})
    st = State(env / "state.json")
    res = publish.publish_meta("999-test-fact", video, SCRIPT, state=st, g=g, log=lambda *a: None)
    assert {r["status"] for r in res.values()} == {"blocked"} and not f.posts()
    assert "re-authorization" in res["instagram"]["error"] and list(st.retryable()) == []


def test_dry_run_publishes_nothing(env, video):
    g, f = graph(ok_routes())
    st = State(env / "state.json")
    res = publish.publish_meta("999-test-fact", video, SCRIPT, dry_run=True, state=st, g=g, log=lambda *a: None)
    assert {r["status"] for r in res.values()} == {"dry-run"}
    assert f.posts() == [] and not (env / "state.json").exists()


def test_ig_container_error_is_permanent(env, video):
    r = ok_routes()
    r[("GET", "/CONT")] = [(200, {"status_code": "ERROR", "status": "Error: unsupported video"})]
    g, f = graph(r)
    with pytest.raises(MetaError) as e:
        instagram.publish(g, "222", video, "cap", log=lambda *a: None, sleep=lambda s: None)
    assert e.value.kind == "permanent"
    assert not any("media_publish" in c[1] for c in f.posts())


def test_fb_processing_timeout_is_uncertain(env, video):
    r = ok_routes()
    r[("GET", "/FBV?fields=status")] = [(200, {"status": {"video_status": "processing"}})]
    g, f = graph(r)
    t = iter(range(0, 100000, 1000))
    with pytest.raises(MetaError) as e:
        facebook.publish(g, "111", video, "d", log=lambda *a: None, sleep=lambda s: None, clock=lambda: next(t))
    assert e.value.kind == "uncertain" and e.value.video_id == "FBV"


def test_check_reports_without_publishing(env):
    g, f = graph({("GET", "/me"): [(200, {"id": "111", "name": "Fact Vortex"})],
                  ("GET", "/111?"): [(200, {"id": "111", "name": "Fact Vortex", "instagram_business_account": {"id": "222"}})],
                  ("GET", "/222?"): [(200, {"id": "222", "username": "fact.vortexofficial"})],
                  ("GET", "/debug_token"): [TOKEN_OK],
                  ("GET", "/222/content_publishing_limit"): [(200, {"data": [{"quota_usage": 0, "config": {"quota_total": 100}}]})]})
    ok, rows = publish.check(g, out=lambda *a: None)
    assert ok and len(rows) == 6 and not f.posts()
    assert TOKEN not in (env / "summary.md").read_text()


def test_check_missing_secret(env, monkeypatch):
    monkeypatch.delenv("INSTAGRAM_ACCOUNT_ID")
    ok, rows = publish.check(out=lambda *a: None)
    assert not ok and "INSTAGRAM_ACCOUNT_ID" in rows[0][2]


# ---------------------------------------------------------------- YouTube stays independent
def test_youtube_still_ok_when_meta_fails(env, video, monkeypatch):
    import yt.run as run
    import yt.upload as up
    import social.state as sstate
    monkeypatch.setattr(sstate, "PATH", env / "state.json")
    monkeypatch.setattr(up, "upload", lambda *a, **k: "YTID")
    monkeypatch.setattr(up, "recent_uploads", lambda *a, **k: [])   # channel read OK, not there yet
    def boom(*a, **k):
        raise RuntimeError("meta down")
    monkeypatch.setattr(publish, "publish_meta", boom)
    sp = env / "999-test-fact.json"
    sp.write_text(json.dumps(SCRIPT))
    out = video.parent
    ok = run.publish(out, {"title": SCRIPT["title"]}, sp, ["youtube", "instagram", "facebook"])
    assert ok
    st = json.loads((env / "state.json").read_text())["videos"]["999-test-fact"]["platforms"]
    assert st["youtube"]["status"] == "published" and st["youtube"]["url"] == "https://youtu.be/YTID"


def test_platforms_auto_follows_publishing_json():
    import yt.run as run
    flags = json.loads(Path("publishing.json").read_text())
    expect = ["youtube"] + [p for p in ("instagram", "facebook") if flags.get(p)]
    assert run.platforms("auto") == expect
    assert run.platforms("instagram") == ["instagram"]


def test_ig_upload_400_keeps_the_reason_and_is_retried_later(env, video):
    r = ok_routes()
    r[("POST", "ig-api-upload")] = [(400, {"debug_info": {"retriable": False, "type": "ProcessingFailedError",
                                                          "message": "Request processing failed"}})]
    g, f = graph(r)
    st = State(env / "state.json")
    res = publish.publish_meta("999-test-fact", video, SCRIPT, state=st, g=g, log=lambda *a: None)
    assert "ProcessingFailedError" in res["instagram"]["error"]       # the real reason, not just "HTTP 400"
    assert res["instagram"]["status"] == "failed" and res["facebook"]["status"] == "published"
    assert list(st.retryable()) == [("999-test-fact", "instagram")]  # nothing was published: safe to retry
    assert not any("media_publish" in c[1] for c in f.posts())


def test_non_json_error_body_is_kept_short():
    from social.graph import classify
    e = classify(400, {"raw": "Bad Request: file_size header mismatch"})
    assert "file_size" in str(e) and e.kind == "permanent"
