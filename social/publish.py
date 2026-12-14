"""Publish one rendered Short to Instagram Reels and Facebook Reels, with persistent state.

  python -m social.publish --check                       # read-only connection/permission tests
  python -m social.publish --id ID --video V.mp4 --script S.json --dry-run
  python -m social.publish --id ID --video V.mp4 --script S.json --platforms instagram,facebook
  python -m social.publish --retry                       # retry failed platforms only

Never prints tokens. A platform counts as published only after the platform returns the post.
"""
import argparse
import json
import os
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

from . import captions, facebook, instagram, media
from .graph import Graph, MetaError, redact
from .state import State

ROOT = Path(__file__).resolve().parent.parent
META = ("instagram", "facebook")
REQUIRED_SCOPES = {
    "instagram": {"instagram_basic", "instagram_content_publish", "pages_read_engagement"},
    "facebook": {"pages_manage_posts", "pages_read_engagement", "pages_show_list"},
}
RELEASE = "media"
REAUTH = ("Meta token needs re-authorization: create a new long-lived Page access token "
          "(Graph API Explorer → Fact Vortex Publisher → Get Page Access Token) and update the "
          "GitHub secret META_ACCESS_TOKEN.")


def flags():
    p = json.loads((ROOT / "publishing.json").read_text())
    return {k: bool(p.get(k, False)) for k in META}


def ids():
    return os.environ.get("FACEBOOK_PAGE_ID", ""), os.environ.get("INSTAGRAM_ACCOUNT_ID", "")


def gh_out(*lines):
    """Append to the GitHub Job Summary (no secrets ever reach here: everything is redacted)."""
    path = os.environ.get("GITHUB_STEP_SUMMARY")
    if path:
        with open(path, "a") as f:
            f.write(redact("\n".join(lines)) + "\n")


def warn(msg):
    print(f"::warning::{redact(msg)}" if os.environ.get("GITHUB_ACTIONS") else f"WARNING: {redact(msg)}")


def _date(ts):
    if not ts:
        return "never"
    return datetime.fromtimestamp(ts, timezone.utc).strftime("%Y-%m-%d")


# ---------------------------------------------------------------- read-only checks
def check(g=None, out=print):
    """Tests 1-5: secrets present, connection, page, IG account, permissions. Publishes nothing."""
    rows, ok_all = [], True

    def row(name, ok, detail):
        nonlocal ok_all
        ok_all &= bool(ok)
        rows.append((name, ok, redact(detail)))
        out(f"{'✅' if ok else '❌'} {name}: {redact(detail)}")

    names = ("META_ACCESS_TOKEN", "FACEBOOK_PAGE_ID", "INSTAGRAM_ACCOUNT_ID")
    missing = [n for n in names if not os.environ.get(n)]
    row("1. Secrets present", not missing,
        "missing: " + ", ".join(missing) if missing else "all 3 set (values hidden)")
    if missing:
        return ok_all, rows
    g = g or Graph()
    page, ig = ids()
    try:
        me = g.get("me", fields="id,name")
        row("2. Meta connection", True, f"token works for {me.get('name')} ({me.get('id')}), Graph {g.version}")
    except MetaError as e:
        row("2. Meta connection", False, e.short() + (" — " + REAUTH if e.kind == "auth" else ""))
        return ok_all, rows
    try:
        p = g.get(page, fields="id,name,instagram_business_account")
        linked = (p.get("instagram_business_account") or {}).get("id")
        row("3. Facebook Page", p.get("id") == page, f"{p.get('name')} ({p.get('id')})"
            + (f", linked IG {linked}" if linked else ", no linked IG visible to this token"))
    except MetaError as e:
        linked = None
        row("3. Facebook Page", False, e.short())
    try:
        a = g.get(ig, fields="id,username,name")
        row("4. Instagram account", a.get("id") == ig,
            f"@{a.get('username')} ({a.get('id')})" + ("" if not linked or linked == ig
                                                       else f" — WARNING page links IG {linked}"))
    except MetaError as e:
        row("4. Instagram account", False, e.short())
    try:
        t = g.token_info()
        scopes = set(t["scopes"])
        lack = {p: sorted(s - scopes) for p, s in REQUIRED_SCOPES.items() if s - scopes}
        detail = (f"valid={t['valid']}, type={t['type']}, expires={_date(t['expires_at'])}, "
                  f"data access until {_date(t['data_access_expires_at'])}, scopes: {', '.join(sorted(scopes))}")
        if lack:
            detail += " — MISSING " + "; ".join(f"{p}: {', '.join(s)}" for p, s in lack.items())
        row("5. Token & publish permissions", t["valid"] and not lack, detail)
        if t["type"] and t["type"] != "PAGE":
            warn(f"META_ACCESS_TOKEN is a {t['type']} token; Facebook Reels need a Page token.")
        dae = t["data_access_expires_at"]
        if dae and dae - datetime.now(timezone.utc).timestamp() < 14 * 86400:
            warn(f"Meta data access expires {_date(dae)}. " + REAUTH)
        if not t["valid"]:
            warn(REAUTH)
    except MetaError as e:
        row("5. Token & publish permissions", False, e.short())
    try:
        used, total = instagram.publishing_limit(g, ig)
        row("5b. Instagram publishing quota", True, f"{used} used of {total} per 24 h")
    except MetaError as e:
        row("5b. Instagram publishing quota", False, e.short())
    gh_out("### Meta connection check", "", "| Test | Result | Detail |", "|---|---|---|",
           *[f"| {n} | {'✅' if ok else '❌'} | {d.replace('|', '/')} |" for n, ok, d in rows], "")
    return ok_all, rows


# ---------------------------------------------------------------- media storage for retries
def _gh(*args):
    return subprocess.run(["gh", *args], capture_output=True, text=True)


def store_media(vid, video):
    """Keep the original MP4 as a release asset so a later run can retry Meta with the same file."""
    if not os.environ.get("GH_TOKEN"):
        return None
    if _gh("release", "view", RELEASE).returncode != 0:
        _gh("release", "create", RELEASE, "--title", "Rendered media (retry store)", "--notes",
            "Original MP4s kept until every platform has published them.", "--prerelease")
    name = f"{vid}.mp4"
    r = _gh("release", "upload", RELEASE, f"{video}#{name}", "--clobber")
    if r.returncode:
        warn(f"could not store {name} for retries: {r.stderr.strip()[:200]}")
        return None
    return name


def fetch_media(name, dest):
    r = _gh("release", "download", RELEASE, "-p", name, "-D", str(dest), "--clobber")
    return Path(dest) / name if r.returncode == 0 else None


def drop_media(name):
    if name and os.environ.get("GH_TOKEN"):
        _gh("release", "delete-asset", RELEASE, name, "-y")


# ---------------------------------------------------------------- publishing
def _caption(p, script):
    return captions.instagram(script) if p == "instagram" else captions.facebook(script)


def _verify_existing(g, p, script, entry):
    """Before a retry: did an earlier (uncertain) attempt actually publish?"""
    page, ig = ids()
    cap = entry.get("caption") or _caption(p, script)
    if p == "facebook" and entry.get("post_id") and facebook.video_status(g, entry["post_id"]):
        link = g.get(entry["post_id"], fields="permalink_url").get("permalink_url", "")
        return {"post_id": entry["post_id"],
                "url": ("https://www.facebook.com" + link) if link.startswith("/") else link}
    m = instagram.find_existing(g, ig, cap) if p == "instagram" else facebook.find_existing(g, page, cap)
    if m:
        url = m.get("permalink") or m.get("permalink_url") or ""
        return {"post_id": m["id"], "url": ("https://www.facebook.com" + url) if url.startswith("/") else url}
    return None


def shares_to_facebook():
    """publishing.json "instagram_shares_to_facebook": true when the Instagram account is set to
    share every Reel to the Facebook Page automatically (then the direct Facebook post is skipped)."""
    try:
        return bool(json.loads((ROOT / "publishing.json").read_text()).get("instagram_shares_to_facebook"))
    except Exception:
        return False


def publish_meta(vid, video, script, platforms=META, dry_run=False, state=None, g=None,
                 log=print, title=None):
    """Publish one video to each platform independently. Returns {platform: result dict}."""
    state = state or State()
    g = g or Graph()
    page, ig = ids()
    res = {}
    if not dry_run:
        state.video(vid, title=title or script.get("title"))
    todo = [p for p in platforms if p in META]
    if not todo:
        return res
    for p in list(todo):
        if not dry_run and state.is_published(vid, p):
            e = state.platform(vid, p)
            res[p] = {"status": "published", "url": e.get("url"), "note": "already published (no duplicate)"}
            todo.remove(p)
    if not todo:
        return res
    missing = [n for n, v in (("META_ACCESS_TOKEN", g.token), ("FACEBOOK_PAGE_ID", page),
                              ("INSTAGRAM_ACCOUNT_ID", ig)) if not v]
    if missing:
        for p in todo:
            res[p] = {"status": "blocked", "error": "missing secrets: " + ", ".join(missing)}
            if not dry_run:
                state.mark(vid, p, "blocked", error=res[p]["error"])
        return res
    # token check once per run (a dead token is permanent: no retries, a clear warning)
    try:
        t = g.token_info()
        if not t["valid"]:
            raise MetaError(t.get("error") or "token is not valid", "auth")
    except MetaError as e:
        if e.kind == "auth":
            warn(REAUTH)
            for p in todo:
                res[p] = {"status": "blocked", "error": e.short() + " — re-authorization needed"}
                if not dry_run:
                    state.mark(vid, p, "blocked", error=res[p]["error"])
            return res
        log(f"   [meta] token check skipped: {e.short()}")
    # one prepared file for every platform (the original MP4 when it already meets the spec)
    try:
        up, rep = media.prepare(video)
        log(f"   [media] {rep['action']}" + (f" (fixed: {', '.join(rep.get('fixed', []))})" if rep.get("fixed") else ""))
    except (ValueError, OSError, subprocess.CalledProcessError) as e:
        for p in todo:
            res[p] = {"status": "blocked", "error": f"video: {e}"}
            if not dry_run:
                state.mark(vid, p, "blocked", error=res[p]["error"])
        return res
    if not dry_run:
        state.video(vid, sha256=media.sha256(video))

    for p in todo:
        cap = _caption(p, script)
        if dry_run:
            extra = ""
            if p == "instagram":
                try:
                    used, total = instagram.publishing_limit(g, ig)
                    extra = f", quota {used}/{total}"
                except MetaError as e:
                    extra = f", quota check failed: {e.short()}"
            res[p] = {"status": "dry-run", "note": f"would upload {Path(up).name} ({rep['action']}){extra}",
                      "caption": cap}
            log(f"   [{p}] DRY RUN — nothing published{extra}\n" + "\n".join("      | " + l for l in cap.splitlines()))
            continue
        entry = state.platform(vid, p)
        if p == "facebook" and shares_to_facebook():
            # Instagram is set to share each Reel to the Page itself: a direct post would be a duplicate
            state.mark(vid, p, "skipped", note="Instagram auto-shares Reels to Facebook (publishing.json)")
            res[p] = {"status": "skipped", "note": "Instagram auto-shares to Facebook: no direct post (no duplicate)"}
            log("[facebook] skipped: Instagram auto-shares Reels to the Page (no duplicate)")
            continue
        # always look on the platform first: a re-run, or a publish whose record was never saved,
        # finds the earlier post by its caption instead of posting the same video again
        try:
            found = _verify_existing(g, p, script, entry)
        except MetaError as e:
            # can't look on the platform: never post blind (the record may simply have been lost,
            # as in the 038 incident). "uncertain" goes to the retry queue, which looks again first.
            res[p] = {"status": "uncertain", "error": f"could not check the platform first: {e.short()}"}
            state.mark(vid, p, "uncertain", error=res[p]["error"])
            log(f"[{p}] {vid}: platform check unavailable; not posted now, retried after a fresh check")
            continue
        if found:
            state.mark(vid, p, "published", post_id=found["post_id"], url=found["url"],
                       note="found on platform after an earlier uncertain attempt")
            res[p] = {"status": "published", "url": found["url"], "note": "verified earlier attempt"}
            continue
        state.attempt(vid, p)
        state.mark(vid, p, "uploading", caption=cap)
        log(f"[{p}] publishing {vid}…")
        try:
            r = (instagram.publish(g, ig, up, cap, log=log) if p == "instagram"
                 else facebook.publish(g, page, up, cap, log=log))
        except MetaError as e:
            status = {"auth": "blocked", "permission": "blocked", "permanent": "blocked",
                      "uncertain": "uncertain"}.get(e.kind, "failed")
            pid = getattr(e, "video_id", None)
            state.mark(vid, p, status, error=e.short()[:300], post_id=pid)
            res[p] = {"status": status, "error": e.short()}
            log(f"❌ [{p}] {e.short()}")
            if e.kind == "auth":
                warn(REAUTH)
            continue
        except Exception as e:  # unexpected: keep the other platform going, but don't claim success
            state.mark(vid, p, "uncertain", error=redact(f"{e.__class__.__name__}: {e}")[:300])
            res[p] = {"status": "uncertain", "error": redact(f"{e.__class__.__name__}: {e}")}
            log(f"❌ [{p}] unexpected {res[p]['error']}")
            continue
        state.mark(vid, p, "published", post_id=r["post_id"], url=r["url"])
        res[p] = {"status": "published", "url": r["url"]}
        log(f"✅ [{p}] {r['url']}")
    return res


def record_youtube(vid, title, url=None, error=None, state=None, retry_at=None, reason=None, kind=None,
                   **extra):
    """YouTube result in the per-platform record. A failure with retry_at is kept in YouTube's own
    queue ("queued"): only YouTube is tried again later, the other platforms are not touched."""
    state = state or State()
    state.video(vid, title=title)
    if url:
        state.attempt(vid, "youtube")
        return state.mark(vid, "youtube", "published", url=url, post_id=url.rsplit("/", 1)[-1], **extra)
    state.attempt(vid, "youtube")
    if retry_at:
        return state.mark(vid, "youtube", "queued", error=redact(error or "unknown")[:300], reason=reason,
                          kind=kind, retry_after=retry_at.strftime("%Y-%m-%dT%H:%M:%SZ"), **extra)
    return state.mark(vid, "youtube", "failed", error=redact(error or "unknown")[:300])


def summary(vid, title, results, dry_run=False):
    icon = {"published": "✅", "dry-run": "🧪", "skipped": "⏭️", "failed": "🔁", "uncertain": "❓", "blocked": "⛔"}
    lines = [f"### {'🧪 Dry run — ' if dry_run else ''}{title} (`{vid}`)", "",
             "| Platform | Status | Link / reason |", "|---|---|---|"]
    for p, r in results.items():
        info = r.get("url") or r.get("error") or r.get("note") or ""
        lines.append(f"| {p} | {icon.get(r['status'], '')} {r['status']} | {str(info).replace('|', '/')} |")
    gh_out(*lines, "")


def retry(platforms=META, log=print, g=None, state=None, workdir="output/retry"):
    """Retry only the failed platforms of earlier videos, with the stored original MP4."""
    state = state or State()
    pairs = list(state.retryable(platforms))
    if not pairs:
        log("[retry] nothing to retry")
        return {}
    out = {}
    for vid in dict.fromkeys(v for v, _ in pairs):
        v = state.data["videos"][vid]
        plats = [p for x, p in pairs if x == vid]
        script = _script_for(vid)
        if not script:
            log(f"[retry] {vid}: script not found, skipped")
            continue
        Path(workdir).mkdir(parents=True, exist_ok=True)
        video = fetch_media(v.get("media"), workdir) if v.get("media") else None
        if not video:
            log(f"[retry] {vid}: stored MP4 not available, skipped")
            continue
        out[vid] = publish_meta(vid, video, script, plats, state=state, g=g, log=log)
        summary(vid, v.get("title", vid), out[vid])
        cleanup(vid, state)
    return out


def cleanup(vid, state):
    v = state.data["videos"].get(vid, {})
    done = all(v["platforms"][p]["status"] in ("published", "skipped") for p in META)
    if done and v.get("media"):
        drop_media(v["media"])
        v.pop("media")
        state.save()


def script_path_for(vid):
    for d in ("content/done", "content/cinematic", "content/queue", "content/documentaries"):
        f = ROOT / d / f"{vid}.json"
        if f.exists():
            return f
    hit = sorted((ROOT / "content/doc_shorts").glob(f"*/{vid}.json"))
    return hit[0] if hit else None


def _script_for(vid):
    f = script_path_for(vid)
    return json.loads(f.read_text()) if f else None


def after_render(vid, video, script, platforms, dry_run=False, log=print):
    """Called by yt/run.py after the YouTube step: Meta platforms, each on its own."""
    plats = [p for p in platforms if p in META]
    if not plats:
        return {}
    state = State()
    try:
        res = publish_meta(vid, video, script, plats, dry_run=dry_run, state=state, log=log)
    except Exception as e:  # never let Meta break the YouTube pipeline
        log(f"❌ [meta] unexpected: {redact(e)}")
        res = {p: {"status": "uncertain", "error": redact(e)} for p in plats}
    if not dry_run and any(r["status"] in ("failed", "uncertain") for r in res.values()):
        name = store_media(vid, video)
        if name:
            state.video(vid, media=name)
            state.save()
    return res


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--retry", action="store_true")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--id")
    ap.add_argument("--video")
    ap.add_argument("--script")
    ap.add_argument("--platforms", default="instagram,facebook")
    a = ap.parse_args()
    plats = [p.strip() for p in a.platforms.split(",") if p.strip() in META]
    if a.check:
        ok, _ = check()
        sys.exit(0 if ok else 1)
    if a.retry:
        retry(plats)
        return
    script = json.loads(Path(a.script).read_text())
    vid = a.id or script["id"]
    res = after_render(vid, a.video, script, plats, dry_run=a.dry_run)
    summary(vid, script.get("title", vid), res, a.dry_run)
    bad = [p for p, r in res.items() if r["status"] not in ("published", "dry-run")]
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
