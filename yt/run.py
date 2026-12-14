"""Produce (and optionally upload) the next Short in content/queue.

  python -m yt.run                 # make the next video into output/<id>/
  python -m yt.run --upload        # ...and upload it (needs YT_* secrets)
  python -m yt.run --id 001-you-glow
  python -m yt.run --upload --platforms youtube,instagram,facebook
  python -m yt.run --dry-run       # render + check every platform, publish nothing

--platforms auto (default) = YouTube + the Meta platforms switched on in publishing.json.
Each platform is independent: a failure on one never blocks the others.
"""
import argparse
import json
import re
import os
import shutil
import time
from pathlib import Path

from . import metadata, realmedia, sound, tts, visuals
from .render import mix_audio, render_video
from .thumbnail import make_thumbnail

ROOT = Path(__file__).resolve().parent.parent
QUEUE, DONE, OUT = ROOT / "content/queue", ROOT / "content/done", ROOT / "output"
CINEMATIC, FAILED = ROOT / "content/cinematic", ROOT / "content/failed"


STOP = {"the", "a", "an", "is", "are", "of", "in", "on", "than", "and", "can", "your", "you", "it", "its",
        "this", "that", "with", "to", "for", "from", "be", "has", "have", "how", "why", "what", "3", "three",
        "as", "s", "their", "they", "hot", "hotter", "almost", "surface", "more", "times", "really", "actually"}


def _words(title):
    return {w for w in re.findall(r"[a-z0-9]+", title.lower()) if w not in STOP}


def is_repeat(path):
    """True when a script's topic is already published (same key words as a done title,
    or an explicit matching "topic" field)."""
    me = json.loads(path.read_text())
    mw, mt = _words(me.get("id", "")[4:]) | _words(me.get("title", "")), me.get("topic")
    for d in DONE.glob("*.json"):
        if d.name == path.name:
            continue
        o = json.loads(d.read_text())
        if mt and mt == o.get("topic"):
            return True
        sid, oid = _words(me.get("id", "")[4:]), _words(o.get("id", "")[4:])
        if len(sid & oid) >= 2 and len(sid & oid) / min(len(sid), len(oid)) >= 0.75:
            return True
        ow = _words(o.get("title", ""))
        if len(mw & ow) >= 2 and len(mw & ow) / min(len(mw), len(ow)) >= 0.6:
            return True
        # same fact under another title ("An Octopus Has 3 Hearts" / "The Animal With Three Hearts")
        a, b = _story_words(me), _story_words(o)
        if len(a) > 8 and len(b) > 8 and len(a & b) / min(len(a), len(b)) >= 0.45:
            return True
    return False


_SW = set("the a an of and to in is are it its that this for on with as at by be can you your from or more than "
          "about their they them has have was were but not one so which what how why just like even only into when "
          "would could there these those also some most".split())


def _story_words(script):
    """Content words of a script's narration (beats or narration field), CTA removed, plurals folded."""
    t = " ".join(b.get("text", "") for b in script.get("beats", []))
    n = script.get("narration")
    if isinstance(n, list):
        t += " " + " ".join(x if isinstance(x, str) else x.get("text", "") for x in n)
    elif isinstance(n, str):
        t += " " + n
    t = re.sub(r"(follow|subscribe)[^.]*\.", "", t.lower())
    return {w.rstrip("s") for w in re.findall(r"[a-z]{3,}", t) if w not in _SW}


def next_script(script_id=None):
    files = sorted(QUEUE.glob("*.json"))
    if not script_id:  # a topic with a cinematic version waits for it (unless that one failed)
        files = [f for f in files if not (CINEMATIC / f.name).exists()] or files
        for f in [f for f in files if is_repeat(f)]:
            park(f, "topic already published")
        files = [f for f in files if f.exists()]
    if script_id:
        files = [f for f in files if f.stem == script_id]
    if not files:
        raise SystemExit("Queue is empty — add scripts to content/queue/")
    return files[0]


def growth_prepare(script):
    """Growth engine hooks before rendering: varied call to action + content QC report.
    Any error here falls back to the script unchanged, so publishing never depends on it."""
    try:
        from growth import cta, content_qc
        script, variant = cta.apply(script)
        if variant:
            print(f"[cta] variant {variant}: {cta.choose(script)[1]}")
        rep = content_qc.check(script)
        for i in rep["issues"]:
            print(f"[content-qc] {i['level']}: {i['check']} — {i['detail']}")
        return script, rep
    except Exception as exc:
        print(f"[growth] skipped ({exc.__class__.__name__}: {exc})")
        return script, {"ok": True, "issues": []}


def stamp_done(done_path: Path, fmt: str = None):
    """Record the CTA variant, format and time on the published script (for the learning engine)."""
    try:
        from growth import cta
        s = json.loads(done_path.read_text())
        _, variant = cta.apply(s)
        if variant:
            s["cta_variant"] = variant
        if fmt:
            s["format"] = fmt
        s["published_at"] = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
        done_path.write_text(json.dumps(s, indent=1, ensure_ascii=False))
    except Exception as exc:
        print(f"[cta] stamp skipped ({exc.__class__.__name__})")


def build_meta(script: dict, credits=None) -> dict:
    """Title, description, tags. Built from the script at publish time, so a copy rendered days
    ahead still gets today's links (e.g. a documentary published since)."""
    meta = metadata.build(script)
    if script.get("_real_media") and credits:
        meta["description"] = (meta["description"] + "\n\n" + realmedia.credit_lines(credits))[:4900]
    meta["description"] = metadata.finish_description(script, meta["description"])
    return meta


def from_ready(raw: dict):
    """(out, meta) from the ready store (final copy that passed QC), or None."""
    try:
        from . import readystore
        out = readystore.fetch(raw, OUT / raw["id"])
    except Exception as exc:          # the store is an optimisation: never a reason to miss a slot
        print(f"[ready] not used: {exc.__class__.__name__}: {exc}")
        return None
    if not out:
        return None
    used = json.loads((out / "script.used.json").read_text()) if (out / "script.used.json").exists() else raw
    # links and descriptions come from the current script (e.g. the documentary's URL)
    for k in ("documentary", "title", "description", "tags", "sources"):
        if k in raw:
            used[k] = raw[k]
    cred = out / "photos" / "credits.json"
    credits = json.loads(cred.read_text()) if cred.exists() else []
    meta = build_meta(used, credits)
    (out / "meta.json").write_text(json.dumps(meta, indent=1, ensure_ascii=False))
    return out, meta


def make(path: Path, require_real: bool = False):
    raw = json.loads(path.read_text())
    if os.environ.get("USE_READY", "1") != "0":
        got = from_ready(raw)
        if got:
            return got
    cfg = json.loads((ROOT / "config.json").read_text())
    script, rep = growth_prepare(raw)
    if not rep["ok"]:
        raise ContentRejected("; ".join(i["detail"] for i in rep["issues"] if i["level"] == "fail"))
    out = OUT / script["id"]
    out.mkdir(parents=True, exist_ok=True)

    text = " ".join(b["text"] for b in script["beats"])
    words, dur, engine = tts.synthesize(text, out / "voice.mp3", cfg["voice"], cfg["voice_rate"])
    print(f"[voice] {engine}, {dur:.1f}s, {len(words)} words")
    (out / "voice.engine").write_text(str(engine))

    sfx = sound.build_library(out / "sfx")
    sound.ambient_bed(out / "sfx" / "bed.wav", dur + 2, seed=len(script["id"]))

    from .render import map_beats
    starts = [b["start"] for b in map_beats(script["beats"], words)]
    mix_audio(out / "voice.mp3", out / "sfx" / "bed.wav", sfx, starts, out / "mix.m4a")

    scenes, credits = (None, [])
    if realmedia.plan_for(script):
        scenes, credits = realmedia.make_scenes(script, out / "photos")
        if scenes:
            script["_real_media"] = True
            nv = sum(str(x).endswith(".mp4") for sh in scenes for x in sh)
            print(f"[media] real footage: {sum(map(len, scenes))} shots ({nv} video clips), {len(credits)} credited")
    if not scenes and require_real:
        raise RealMediaUnavailable(script["id"])
    if not scenes:
        scenes = visuals.make_scenes(script, out / "scenes")
    palette = sum(map(ord, script["id"]))
    render_video(cfg, script, words, dur, out / "mix.m4a", out / "video.mp4", palette, scenes)
    make_thumbnail(script.get("thumbnail_text", ["FACT"]), out / "thumbnail.png")
    meta = build_meta(script, credits)
    (out / "meta.json").write_text(json.dumps(meta, indent=1, ensure_ascii=False))
    (out / "script.used.json").write_text(json.dumps(script, indent=1, ensure_ascii=False))
    print("[done]", out / "video.mp4")
    return out, meta


class ContentRejected(Exception):
    """Content QC hard failure (no sources, clickbait, greeting hook): never published."""


def quality_gate(out: Path, words=None) -> bool:
    """Run the studio QC on a rendered Short; failed videos are never uploaded."""
    try:
        from studio import qc
    except Exception as exc:  # studio deps missing: keep publishing with the old checks
        print(f"[qc] skipped ({exc.__class__.__name__})")
        return True
    ok, rep = qc.check(out / "video.mp4", (1080, 1920), (8, 60), 30, words=words, out_dir=out)
    print("[qc]", rep["summary"])
    return ok


def park(path: Path, why: str):
    FAILED.mkdir(exist_ok=True)
    shutil.move(str(path), FAILED / path.name)
    print(f"[skip] {path.name} moved to content/failed: {why}")


class RealMediaUnavailable(Exception):
    """Not enough licensed real photos for this script: the slot goes to a cinematic Short."""


def last_format():
    """Format of the most recently published Short (scripts published before formats were
    recorded count as cinematic)."""
    best, fmt = "", "cinematic"
    for p in DONE.glob("*.json"):
        try:
            s = json.loads(p.read_text())
        except Exception:
            continue
        if s.get("published_at", "") > best:
            best, fmt = s["published_at"], s.get("format", "cinematic")
    return fmt


def real_next(skip=()):
    """Next queue script that has a real-footage media plan."""
    for f in sorted(QUEUE.glob("*.json")):
        if f.name in skip or is_repeat(f):
            continue
        if realmedia.plan_for(json.loads(f.read_text())):
            return f
    return None


def cinematic_next():
    done = {p.name for p in DONE.glob("*.json")}
    todo = [p for p in CINEMATIC.glob("*.json") if p.name not in done]
    for p in [p for p in todo if is_repeat(p)]:
        park(p, "topic already published")
        todo.remove(p)
    return min(todo, key=lambda p: (json.loads(p.read_text()).get("priority", 1), p.name), default=None)


def platforms(arg):
    if arg and arg != "auto":
        return [p.strip() for p in arg.split(",") if p.strip()]
    flags = json.loads((ROOT / "publishing.json").read_text())
    return ["youtube"] + [p for p in ("instagram", "facebook") if flags.get(p)]


def wait_for_slot(now=None, sleep=time.sleep):
    """Shorts are produced and checked ahead of their slot (the clock starts them early with
    SLOT_AT = the slot time, UTC ISO); the finished, QC-passed video waits here and is published
    on every platform at the slot. Without SLOT_AT, or when the slot has passed, publish at once.
    Returns the seconds waited."""
    import datetime as dt
    when = os.environ.get("SLOT_AT", "").strip()
    if not when:
        return 0.0
    try:
        t = dt.datetime.fromisoformat(when.replace("Z", "+00:00"))
    except ValueError:
        return 0.0
    if t.tzinfo is None:
        t = t.replace(tzinfo=dt.timezone.utc)
    now = now or dt.datetime.now(dt.timezone.utc)
    wait = (t - now).total_seconds()
    if wait <= 0:
        return 0.0
    wait = min(wait, 3 * 3600)
    print(f"[slot] ready ahead of time: publishing at {t:%H:%M} UTC (waiting {wait / 60:.0f} min)", flush=True)
    sleep(wait)
    return wait


class ChannelCheckUnavailable(RuntimeError):
    """The channel's uploads could not be read, so a duplicate cannot be ruled out: do not upload
    now; the item goes to YouTube's retry queue, which checks the channel again first."""


def youtube_already(vid, title, recent=None, tries=3, wait=(5, 20)):
    """URL of this video when it is already on YouTube: the publishing record says so, or the
    channel's latest uploads hold the same title (a re-run after the record failed to save).
    Fails closed: when the channel cannot be read after `tries` attempts it raises
    ChannelCheckUnavailable instead of answering "not there" (record lost + API down must never
    become a second upload)."""
    try:
        from social.state import State
        st = State()
        if st.is_published(vid, "youtube"):
            return st.platform(vid, "youtube").get("url") or "(recorded)"
    except Exception:
        pass
    from .upload import recent_uploads, same_title
    last = None
    for n in range(tries):
        try:
            for yid, t in (recent if recent is not None else recent_uploads()):
                if same_title(t, title):
                    return f"https://youtu.be/{yid}"
            return None
        except (Exception, SystemExit) as exc:
            last = exc
            print(f"[youtube] recent-uploads check failed ({n + 1}/{tries}): {exc.__class__.__name__}")
            if n + 1 < tries:
                time.sleep(wait[min(n, len(wait) - 1)])
    raise ChannelCheckUnavailable(f"channel uploads unreadable: {last.__class__.__name__}")


def publish(out: Path, meta: dict, script_path: Path, plats, dry_run=False) -> bool:
    """Upload the one rendered MP4 everywhere. Returns True when YouTube is done (or not asked)."""
    from .upload import upload
    script = json.loads(script_path.read_text())
    vid, video = script["id"], out / "video.mp4"
    cred = out / "photos" / "credits.json"
    if cred.exists():
        script["_photo_credits"] = realmedia.short_credits(json.loads(cred.read_text()))
    results, yt_ok, queued_at, why = {}, True, None, None
    eng = out / "voice.engine"
    if not dry_run and eng.exists() and eng.read_text().strip() != "edge-tts":
        # robotic fallback narration is never published; the script stays queued for the next slot
        raise SystemExit("narration fell back to the robotic voice (edge-tts unreachable): not publishing")
    if not dry_run:
        wait_for_slot()
    prior, check_err = None, None
    if "youtube" in plats and not dry_run:
        try:
            prior = youtube_already(vid, meta["title"])
        except ChannelCheckUnavailable as exc:
            check_err = exc                      # handled below like a failed upload: queued, not uploaded
    if "youtube" in plats and not dry_run and prior:
        # a re-run, or a publish whose record was not saved: never upload the same video twice
        results["youtube"] = {"status": "published", "url": prior, "note": "already on YouTube (no duplicate)"}
        print(f"[youtube] already uploaded: {prior} (no duplicate)")
        try:
            from social.publish import record_youtube
            record_youtube(vid, meta["title"], url=prior)
        except Exception as exc:
            print(f"[state] not saved: {exc.__class__.__name__}")
    elif "youtube" in plats and not dry_run:
        try:
            if check_err:
                raise check_err
            yid = upload(video, meta, out / "thumbnail.png")
            url = f"https://youtu.be/{yid}"
            results["youtube"] = {"status": "published", "url": url}
        except Exception as exc:
            yt_ok, url = False, None
            from .upload import LIMIT_REASONS, limit_reason, retry_after
            why = limit_reason(exc)
            results["youtube"] = {"status": "failed", "error": f"{exc.__class__.__name__}: {why or exc}"}
            print(f"❌ [youtube] {exc.__class__.__name__}: {LIMIT_REASONS.get(why, exc)}")
            if not script.get("documentary"):
                # keep this Short in YouTube's own queue with the exact checked file; the slot moves on,
                # the other platforms are not touched, only YouTube is tried again (yt.ytretry)
                at = retry_after(why)
                if keep_for_retry(script_path, out):
                    yt_ok, queued_at = True, at
                    results["youtube"].update(status="queued", note=f"YouTube retry after {at:%Y-%m-%d %H:%M} UTC ({why or 'error'})")
                    print(f"::warning::{vid}: YouTube upload queued for {at:%Y-%m-%d %H:%M} UTC ({why or exc.__class__.__name__})")
            if (why or check_err) and script.get("documentary"):
                # a real YouTube limit: the YouTube part of this documentary Short moves to the next
                # free time (Instagram and Facebook go ahead now); the reason is logged
                try:
                    from studio.doc2shorts import reschedule_youtube
                    at = reschedule_youtube(vid, why)
                    print(f"[youtube] {why or 'channel check unavailable'}: YouTube part moved to {at:%Y-%m-%d %H:%M} UTC")
                    results["youtube"]["note"] = f"rescheduled to {at:%Y-%m-%d %H:%M} UTC ({why or 'channel check unavailable'})"
                except Exception as e2:
                    print(f"[youtube] could not reschedule: {e2.__class__.__name__}: {e2}")
        try:
            from social.publish import record_youtube
            q = results["youtube"].get("status") == "queued"
            record_youtube(vid, meta["title"], url=url, error=results["youtube"].get("error"),
                           retry_at=queued_at if q else None, reason=why if q else None, kind="short")
        except Exception as exc:
            print(f"[state] not saved: {exc.__class__.__name__}")
    elif "youtube" in plats:
        results["youtube"] = {"status": "dry-run", "note": "would upload to YouTube"}
    meta_plats = [p for p in plats if p in ("instagram", "facebook")]
    if meta_plats:
        try:
            from social.publish import after_render
            results.update(after_render(vid, video, script, meta_plats, dry_run=dry_run))
        except Exception as exc:  # Meta never breaks the YouTube pipeline
            print(f"❌ [meta] {exc.__class__.__name__}")
    try:
        from social.publish import summary
        summary(vid, meta["title"], results, dry_run)
    except Exception:
        pass
    if not dry_run and results and all(r.get("status") in ("published", "skipped") for r in results.values()):
        try:                                   # every platform has it: the stored copy is not needed
            from . import readystore
            readystore.drop(vid)
        except Exception:
            pass
    return yt_ok


def keep_for_retry(script_path: Path, out: Path) -> bool:
    """Make sure the exact checked file is kept (ready store) for a later YouTube-only retry."""
    try:
        from . import readystore
        raw = json.loads(script_path.read_text())
        if readystore.is_ready(raw):
            return True
        if not os.environ.get("GH_TOKEN"):
            return False
        kind = "doc-short" if raw.get("documentary") else "short"
        readystore.store(raw, out, kind, {"kept_for": "YouTube retry"})
        return True
    except Exception as exc:
        print(f"[youtube] could not keep the file for a retry: {exc.__class__.__name__}: {exc}")
        return False


def doc_short_gate(out: Path, script: dict, words=None) -> list:
    """Extra checks for a documentary Short: 20-40 s (18-45 s accepted), the call to the full film
    in the description with the film's real link when it is published, mostly moving footage."""
    import subprocess
    problems = []
    try:
        dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0",
                                    str(out / "video.mp4")], capture_output=True, text=True).stdout.strip())
    except ValueError:
        dur = 0.0
    if not 18 <= dur <= 45:
        problems.append(f"duration {dur:.1f}s outside 18-45 s")
    meta = json.loads((out / "meta.json").read_text())
    d = script.get("documentary") or {}
    if "Watch the full documentary" not in meta["description"]:
        problems.append("description lacks the call to watch the full documentary")
    if d.get("url") and d["url"] not in meta["description"]:
        problems.append("description lacks the documentary link")
    if d.get("url") and not re.fullmatch(r"https://youtu\.be/[A-Za-z0-9_-]{11}", d["url"]):
        problems.append(f"documentary link looks wrong: {d['url']}")
    cred = out / "photos" / "credits.json"
    if cred.exists():
        c = json.loads(cred.read_text())
        nv = sum(x.get("kind") == "video" for x in c)
        print(f"[doc-short] {dur:.1f}s, {nv}/{len(c)} credited sources are video")
        if any(not x.get("license") for x in c):
            problems.append("a source without a licence")
    for p in problems:
        print(f"[doc-short] FAIL: {p}")
    return problems


def missing_platforms(vid, plats):
    """Meta platforms asked for that the publishing state does not show as published/skipped."""
    from social.state import State
    st = State()
    out = []
    for p in plats:
        if p == "youtube":
            continue
        e = (st.data["videos"].get(vid) or {}).get("platforms", {}).get(p, {})
        if e.get("status") not in ("published", "skipped"):
            out.append(p)
    return out


def run_script(path: Path, plats, live, yt_done, dry_run):
    """One named script file (documentary Shorts): real footage only, QC, then publish once."""
    script = json.loads(path.read_text())
    doc = script.get("documentary") or {}
    if doc.get("id") and live:
        # a documentary Short invites viewers to the full film: never before the film is public
        rec = DONE / f"{doc['id']}.json"
        d = json.loads(rec.read_text()) if rec.exists() else {}
        public = (d.get("release") or {}).get("public_at")
        if not d.get("youtube_id") or (public and public > time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())):
            from studio.doc2shorts import postpone
            at = postpone(script["id"])
            print(f"::warning::{doc['id']} is not public yet: {script['id']} moved to "
                  f"{at:%Y-%m-%d %H:%M} UTC (all platforms)" if at else f"[doc-short] {doc['id']} not public yet")
            return
        if not doc.get("url"):                 # the film's real link for the description
            doc.update(youtube_id=d["youtube_id"], url=f"https://youtu.be/{d['youtube_id']}")
            path.write_text(json.dumps(script, indent=1, ensure_ascii=False) + "\n")
    if (DONE / path.name).exists():
        left = missing_platforms(script.get("id", path.stem), plats)
        if "youtube" in plats or not left:
            print(f"[script] {path.name} is already published: nothing to do (no duplicates)")
            return
        # finish only the platforms that never got it (e.g. an Instagram upload that failed);
        # each one still looks on the platform first, so nothing is posted twice
        print(f"[script] {path.name} is published; finishing only: {', '.join(left)}")
        plats, yt_done = left, False
    out, meta = make(path, require_real=True)
    words = json.loads((out / "voice.words.json").read_text()) if (out / "voice.words.json").exists() else None
    ok = quality_gate(out, words)
    if script.get("documentary"):
        ok = not doc_short_gate(out, script, words) and ok
    if not ok:
        raise SystemExit("QC failed: not publishing")
    if live or dry_run:
        done = publish(out, meta, path, plats, dry_run)
        if live and done and not (DONE / path.name).exists():   # YouTube done: never again
            shutil.copy(str(path), DONE / path.name)
            stamp_done(DONE / path.name, script.get("format", "real"))
        if yt_done and not done:
            raise SystemExit("YouTube upload failed (other platforms ran independently)")


def creative_turn() -> bool:
    """This Short slot belongs to the creative engine (schedule.json "creative", from activate_at)."""
    if os.environ.get("CREATIVE", "1") == "0":
        return False
    from .creative_slots import slot_is_creative
    return slot_is_creative(os.environ.get("SLOT_AT", ""))


def recent_styles(n=2):
    """Styles of the last creative Shorts published (newest first), so the selector varies them."""
    got = []
    for p in DONE.glob("c*.json"):
        try:
            s = json.loads(p.read_text())
        except ValueError:
            continue
        if s.get("format") == "creative" and s.get("style"):
            got.append((s.get("published_at", ""), s["style"]))
    return [st for _, st in sorted(got, reverse=True)[:n]]


def make_creative(path: Path):
    """(out, meta) for a creative Short: the ready copy when there is one, else render now."""
    raw = json.loads(path.read_text())
    if os.environ.get("USE_READY", "1") != "0":
        got = from_ready(raw)
        if got:
            return got
    from studio import creative
    return creative.make(path, raw.get("style"), recent_styles())


def run_creative(plats, live, yt_done, dry_run) -> bool:
    """Publish the next creative Short in this slot. False = nothing published: the caller makes
    the real-footage Short instead, so the creative engine can never leave a slot empty."""
    from .creative_slots import queue
    for path, raw in queue()[:2]:
        if is_repeat(path):
            print(f"[creative] {path.stem}: topic already published, skipped")
            continue
        try:
            out, meta = make_creative(path)
        except ContentRejected as exc:
            print(f"::warning::[creative] {path.stem}: content QC failed ({exc}); trying the next one")
            continue
        except Exception as exc:          # engine error: the real Short takes the slot
            print(f"::warning::[creative] {path.stem}: render failed ({exc.__class__.__name__}: {exc}); "
                  "falling back to a real-footage Short")
            return False
        words = json.loads((out / "voice.words.json").read_text()) if (out / "voice.words.json").exists() else None
        if not quality_gate(out, words):
            print(f"::warning::[creative] {path.stem}: QC failed; falling back to a real-footage Short")
            return False
        eng = (out / "voice.engine").read_text().strip() if (out / "voice.engine").exists() else ""
        if live and eng != "edge-tts":
            print(f"::warning::[creative] {path.stem}: fallback voice; it stays queued, real Short instead")
            return False
        if not (live or dry_run):
            return True
        ok = publish(out, meta, path, plats, dry_run)
        if yt_done and ok:
            shutil.copy(str(path), DONE / path.name)
            stamp_done(DONE / path.name, "creative")
            try:
                rec = json.loads((DONE / path.name).read_text())
                used = json.loads((out / "meta.json").read_text())
                rec["style"] = used.get("style") or raw.get("style")
                (DONE / path.name).write_text(json.dumps(rec, indent=1, ensure_ascii=False))
            except (OSError, ValueError):
                pass
        if yt_done and not ok:
            raise SystemExit("YouTube upload failed (other platforms ran independently)")
        return True
    print("[creative] no creative script ready: real-footage Short in this slot")
    return False


def make_cinematic(path: Path):
    """Cinematic engine (studio/). Returns (out_dir, meta) or None if QC failed."""
    import subprocess
    import sys
    script, rep = growth_prepare(json.loads(path.read_text()))
    if not rep["ok"]:
        print("[content-qc] rejected:", "; ".join(i["detail"] for i in rep["issues"] if i["level"] == "fail"))
        return None
    out = OUT / script["id"]
    out.mkdir(parents=True, exist_ok=True)
    run_path = out / "script.json"          # the rendered copy (with the chosen CTA)
    run_path.write_text(json.dumps(script, indent=1, ensure_ascii=False))
    r = subprocess.run([sys.executable, "-m", "studio.make_short", str(run_path)], cwd=ROOT)
    if r.returncode != 0:
        return None
    return out, json.loads((out / "meta.json").read_text())


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--upload", action="store_true")
    ap.add_argument("--id")
    ap.add_argument("--platforms", default="auto", help="auto | comma list of youtube,instagram,facebook")
    ap.add_argument("--dry-run", action="store_true", help="render and check, publish nothing")
    ap.add_argument("--script", help="render (and publish) this script file, e.g. a documentary Short")
    a = ap.parse_args()
    plats = platforms(a.platforms)
    live = a.upload and not a.dry_run
    yt_done = live and "youtube" in plats   # the script counts as done only after YouTube
    DONE.mkdir(exist_ok=True)
    if a.script:
        return run_script(Path(a.script), plats, live, yt_done, a.dry_run)
    # 0) every Short is a real-footage mini documentary. A script that cannot be made (no accurate
    #    footage, QC fail) is parked and the next real script is tried; the animated engine is only an
    #    emergency fallback so a slot is never left empty.
    # creative slots (schedule.json "creative"): whiteboard / radar / scale ... explainers.
    # Any failure there falls through to the real-footage Short below.
    if not a.id and creative_turn():
        print("[creative] creative slot")
        if run_creative(plats, live, yt_done, a.dry_run):
            return
    tried, skip = 0, set()
    while not a.id and os.environ.get("REAL_MEDIA", "1") != "0" and tried < 3:
        path = real_next(skip)
        if not path:
            break
        tried += 1
        skip.add(path.name)
        try:
            out, meta = make(path, require_real=True)
            words = json.loads((out / "voice.words.json").read_text()) if (out / "voice.words.json").exists() else None
            if quality_gate(out, words):
                if live or a.dry_run:
                    ok = publish(out, meta, path, plats, a.dry_run)
                    if yt_done and ok:
                        shutil.move(str(path), DONE / path.name)
                        stamp_done(DONE / path.name, "real")
                    if yt_done and not ok:
                        raise SystemExit("YouTube upload failed (other platforms ran independently)")
                return
            park(path, "QC failed (real-footage render)")
            print(f"[real] {path.stem}: QC failed, trying the next real script")
        except ContentRejected as exc:
            park(path, f"content QC failed: {exc}")
        except RealMediaUnavailable:
            print(f"[real] {path.stem}: not enough accurate footage, trying the next real script")
        if a.dry_run:
            break
    if not a.id and tried:
        print("[real] no real-footage Short could be made: emergency fallback to the animated engine")
    # 1) cinematic Shorts (rigged animation) go first
    if a.id:  # a named id renders its cinematic version when there is one (manual tests)
        cin = CINEMATIC / f"{a.id}.json" if (CINEMATIC / f"{a.id}.json").exists() else None
    else:
        cin = cinematic_next()
    if cin:
        res = make_cinematic(cin)
        if res is None and a.id:
            raise SystemExit("cinematic render or QC failed")
        if res is None:  # the illustrated version of the same topic (if queued) takes the slot
            park(cin, "cinematic render or QC failed (see output/*/qc.md)")
        else:
            out, meta = res
            if live or a.dry_run:
                ok = publish(out, meta, cin, plats, a.dry_run)
                if yt_done and ok:
                    shutil.copy(str(cin), DONE / cin.name)
                    stamp_done(DONE / cin.name, "cinematic")
                    if (QUEUE / cin.name).exists():
                        (QUEUE / cin.name).unlink()
                if yt_done and not ok:
                    raise SystemExit("YouTube upload failed (other platforms ran independently)")
            return
    # 2) illustrated Shorts from the queue
    for _ in range(3):  # if one fails QC, try the next script in the same slot
        path = next_script(a.id)
        try:
            out, meta = make(path)
        except ContentRejected as exc:
            if a.id:
                raise SystemExit(f"content QC failed: {exc}")
            park(path, f"content QC failed: {exc}")
            continue
        words = json.loads((out / "voice.words.json").read_text()) if (out / "voice.words.json").exists() else None
        if not quality_gate(out, words):
            if a.id:
                raise SystemExit("QC failed")
            park(path, "QC failed")
            continue
        if live or a.dry_run:
            ok = publish(out, meta, path, plats, a.dry_run)
            if yt_done and ok:
                shutil.move(str(path), DONE / path.name)
                stamp_done(DONE / path.name, "real" if (out / "photos" / "credits.json").exists() else "illustrated")
            if yt_done and not ok:
                raise SystemExit("YouTube upload failed (other platforms ran independently)")
        return
    raise SystemExit("three scripts in a row failed QC — stopping")


if __name__ == "__main__":
    main()
