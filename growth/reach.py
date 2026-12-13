"""YouTube thumbnail impressions + impressions CTR from the YouTube Reporting API
(report type channel_reach_basic_a1). The Analytics API does not return these two metrics.

How the Reporting API works (bulk reports, not queries):
  * a reporting job is created once per report type (jobs.create); YouTube then writes one
    report per day; reports are downloaded later (jobs.reports.list + the report's downloadUrl);
  * reports arrive with a delay (typically a day or two), so the newest days are simply absent;
  * a day / video missing from the downloaded reports is recorded as missing, never as 0.
The read-only scope yt-analytics.readonly (our Analytics client) is enough; nothing is published.

Stored in the encrypted db as db["reach"] = {"job": {...}, "days": {video_id: {date: {"impressions",
"ctr"}}}, "covered": [first_date, last_date], "fetched": [report ids]}."""
import csv
import io
import json
import urllib.request

REPORT_TYPE = "channel_reach_basic_a1"
IMPRESSIONS, CTR = "video_thumbnail_impressions", "video_thumbnail_impressions_ctr"
JOB_NAME = "factvortex-reach"


def service(creds):
    from googleapiclient.discovery import build
    return build("youtubereporting", "v1", credentials=creds, cache_discovery=False)


def report_types(svc):
    out, token = [], None
    while True:
        r = svc.reportTypes().list(**({"pageToken": token} if token else {})).execute()
        out += [t["id"] for t in r.get("reportTypes", [])]
        token = r.get("nextPageToken")
        if not token:
            return out


def find_job(svc):
    r = svc.jobs().list().execute()
    return next((j for j in r.get("jobs", []) if j.get("reportTypeId") == REPORT_TYPE), None)


def ensure_job(svc, create=True):
    """(job, created). Creating a job only asks YouTube to start writing the daily report."""
    job = find_job(svc)
    if job or not create:
        return job, False
    job = svc.jobs().create(body={"reportTypeId": REPORT_TYPE, "name": JOB_NAME}).execute()
    return job, True


def parse(text):
    """{video_id: {date: {"impressions": int, "ctr": float}}} summed over the report's other
    dimensions (impressions add up; CTR is impression-weighted). Rows without the metric are skipped."""
    acc = {}
    for row in csv.DictReader(io.StringIO(text)):
        vid, day = row.get("video_id"), row.get("date")
        imp, ctr = row.get(IMPRESSIONS), row.get(CTR)
        if not vid or not day or imp in (None, ""):
            continue
        try:
            imp = int(float(imp))
            ctr = float(ctr) if ctr not in (None, "") else None
        except ValueError:
            continue
        d = acc.setdefault(vid, {}).setdefault(day, {"impressions": 0, "_clicks": 0.0, "_ctr_imp": 0})
        d["impressions"] += imp
        if ctr is not None:
            d["_clicks"] += imp * ctr
            d["_ctr_imp"] += imp
    out = {}
    for vid, days in acc.items():
        for day, d in days.items():
            ctr = round(d["_clicks"] / d["_ctr_imp"], 6) if d["_ctr_imp"] else None
            out.setdefault(vid, {})[f"{day[:4]}-{day[4:6]}-{day[6:]}" if len(day) == 8 else day] = \
                {"impressions": d["impressions"], "ctr": ctr}
    return out


def download(creds, url):
    import google_auth_httplib2
    import httplib2
    if not creds.valid:
        creds.refresh(google_auth_httplib2.Request(httplib2.Http()))
    req = urllib.request.Request(url, headers={"Authorization": f"Bearer {creds.token}"})
    with urllib.request.urlopen(req, timeout=120) as r:
        return r.read().decode("utf-8", "replace")


def update(db, creds, svc=None, log=print, create=True):
    """Fetch every new daily report into db["reach"]. Returns a short public status line."""
    svc = svc or service(creds)
    reach = db.setdefault("reach", {"days": {}, "fetched": []})
    job, created = ensure_job(svc, create)
    if not job:
        reach["status"] = "no reporting job"
        return "[reach] no reporting job for channel_reach_basic_a1"
    reach["job"] = {"id": job["id"], "created": job.get("createTime")}
    if created:
        reach["status"] = "job created: the first daily reports appear after YouTube generates them"
        return f"[reach] reporting job created ({job.get('createTime')}); reports are generated daily by YouTube"
    reports, token = [], None
    while True:
        kw = {"jobId": job["id"]}
        if token:
            kw["pageToken"] = token
        r = svc.jobs().reports().list(**kw).execute()
        reports += r.get("reports", [])
        token = r.get("nextPageToken")
        if not token:
            break
    new = [x for x in reports if x["id"] not in reach["fetched"]]
    # oldest generated first: a backfill report (same day, generated later) replaces the earlier data
    for rep in sorted(new, key=lambda x: (x.get("createTime", ""), x.get("startTime", ""))):
        data = parse(download(creds, rep["downloadUrl"]))
        for vid, days in data.items():
            reach["days"].setdefault(vid, {}).update(days)
        reach["fetched"].append(rep["id"])
    days = sorted({d for v in reach["days"].values() for d in v})
    reach["covered"] = [days[0], days[-1]] if days else None
    reach["status"] = "ok" if days else "job exists; no report generated yet"
    return (f"[reach] reports: {len(reports)} available, {len(new)} new; days covered: "
            f"{reach['covered'][0] + ' .. ' + reach['covered'][1] if days else 'none yet'}")


def window(db, video_id, published_at, days):
    """Impressions + CTR over the first `days` report days from the publish date (inclusive).
    None when the reports do not cover the whole window yet (never a partial number as final)."""
    reach = (db.get("reach") or {})
    cov = reach.get("covered")
    per = (reach.get("days") or {}).get(video_id)
    if not cov or not published_at:
        return None
    from datetime import datetime, timedelta
    # report days run 00:00-23:59 Pacific Standard Time (UTC-8), per the Reporting API docs
    pub = datetime.fromisoformat(str(published_at).replace("Z", "+00:00"))
    start = (pub - timedelta(hours=8)).date()
    end = start + timedelta(days=days - 1)
    if end.isoformat() > cov[1] or start.isoformat() < cov[0]:
        return None                       # not (fully) covered by the downloaded reports yet
    rows = [v for d, v in (per or {}).items() if start.isoformat() <= d <= end.isoformat()]
    if not rows:
        return None                       # covered days but no row: YouTube reported nothing
    imp = sum(r["impressions"] for r in rows)
    w = [(r["impressions"], r["ctr"]) for r in rows if r.get("ctr") is not None]
    ctr = round(sum(i * c for i, c in w) / sum(i for i, _ in w), 6) if w and sum(i for i, _ in w) else None
    return {"impressions": imp, "ctr": ctr}


def check(creds, log=print):
    """Read-only capability check for the capabilities workflow (prints names only, no numbers)."""
    svc = service(creds)
    types = report_types(svc)
    log(f"[reach] report types visible to this token: {len(types)}; "
        f"{REPORT_TYPE} {'AVAILABLE' if REPORT_TYPE in types else 'NOT listed'}")
    job = find_job(svc)
    log(f"[reach] existing job for {REPORT_TYPE}: {'yes, created ' + str(job.get('createTime')) if job else 'none'}")
    return types, job


if __name__ == "__main__":   # python -m growth.reach --check [--create]
    import sys
    from .yt_source import _creds
    c = _creds()
    types, job = check(c)
    if "--create" in sys.argv and REPORT_TYPE in types and not job:
        job, _ = ensure_job(service(c), True)
        print(f"[reach] job created: {json.dumps({k: job.get(k) for k in ('reportTypeId', 'createTime')})}")


def summary(db, titles=None, now=None):
    """For the (encrypted) dashboard: status, coverage and the delay, per-video impressions and
    impression-weighted CTR over the covered days. Days not yet reported stay absent (never 0)."""
    import datetime as dt
    now = now or dt.datetime.now(dt.timezone.utc)
    reach = db.get("reach") or {}
    titles = titles or {}
    job = reach.get("job") or {}
    cov = reach.get("covered")
    if not job:
        state = "لا توجد مهمة تقرير بعد"
    elif not cov:
        ready_at = ""
        if job.get("created"):
            c = dt.datetime.fromisoformat(job["created"].replace("Z", "+00:00")[:26].rstrip("Z") + ("" if "+" in job["created"] else "+00:00"))
            ready_at = f"؛ أول التقارير متوقعة خلال 48 ساعة من إنشاء المهمة ({(c + dt.timedelta(hours=48)):%Y-%m-%d %H:%M} UTC تقريباً)"
        state = "بانتظار أول تقرير من YouTube" + ready_at
    else:
        state = (f"مغطى من {cov[0]} إلى {cov[1]} (كل يوم من 00:00 إلى 23:59 بتوقيت المحيط الهادئ القياسي، UTC-8). "
                 "الأيام الأحدث لم يصدر تقريرها بعد (تأخير يوم إلى يومين عادة)")
    rows = []
    for vid, days in (reach.get("days") or {}).items():
        imp = sum(x.get("impressions") or 0 for x in days.values())
        w = sum((x.get("impressions") or 0) * (x.get("ctr") or 0) for x in days.values() if x.get("ctr") is not None)
        rows.append({"video": titles.get(vid, vid), "impressions": imp,
                     "ctr": round(w / imp, 2) if imp else None, "days": len(days),
                     "from": min(days), "to": max(days)})
    rows.sort(key=lambda r: -r["impressions"])
    return {"status": reach.get("status"), "state": state, "covered": cov,
            "job_created": job.get("created"), "videos": rows[:40]}
