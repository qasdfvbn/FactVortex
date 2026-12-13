"""Documentary release times: one source of truth for the slot clock, the inventory, the
documentary-Shorts planner and the tests. Standard library only (the slot clock runs it bare).

Base rule (schedule.json): every `documentary_every_days` days from `documentary_anchor`, at
`documentary_utc`. The timing experiment (`documentary_experiment`) replaces single releases:
each entry names the base release it replaces (`night_of`, the Amman evening of that base date)
and the exact UTC release. All times are stored in UTC; Amman times are only for people.

Midnight: the 03:10 Amman release of the night of 14 Dec is on 15 Dec in Amman AND in UTC
(00:10 UTC, Amman is UTC+3), so `night_of` and the release date differ by one day there.
"""
import datetime as dt

try:
    from zoneinfo import ZoneInfo
    AMMAN = ZoneInfo("Asia/Amman")
except Exception:                                  # no tz database: Jordan is UTC+3 all year since 2022
    AMMAN = dt.timezone(dt.timedelta(hours=3), "Asia/Amman")

U = dt.timezone.utc


def _utc(s):
    t = dt.datetime.fromisoformat(str(s).replace("Z", "+00:00"))
    return (t if t.tzinfo else t.replace(tzinfo=U)).astimezone(U)


def amman(t):
    return t.astimezone(AMMAN)


def experiment(sc):
    e = sc.get("documentary_experiment") or {}
    return e if e.get("slots") else {}


def releases(sc, start, end):
    """[{"at": utc datetime, "night_of": date, "arm": "A"/"B"/None, "doc": path or None}] for every
    documentary release with start <= at < end (start/end: UTC datetimes), sorted."""
    h, m = map(int, sc.get("documentary_utc", "20:10").split(":"))
    every = int(sc.get("documentary_every_days", 2))
    anchor = dt.date.fromisoformat(sc.get("documentary_anchor", "2026-12-12"))
    exp = {dt.date.fromisoformat(s["night_of"]): s for s in experiment(sc).get("slots", [])}
    out = []
    day = (start - dt.timedelta(days=2)).date()
    while day <= (end + dt.timedelta(days=1)).date():
        if every > 0 and day >= anchor and (day - anchor).days % every == 0:
            s = exp.get(day)
            if s:
                out.append({"at": _utc(s["release_utc"]), "night_of": day, "arm": s.get("arm"),
                            "doc": s.get("doc")})
            else:
                out.append({"at": dt.datetime(day.year, day.month, day.day, h, m, tzinfo=U),
                            "night_of": day, "arm": None, "doc": None})
        day += dt.timedelta(days=1)
    return sorted((r for r in out if start <= r["at"] < end), key=lambda r: r["at"])


def check(sc):
    """Problems in the experiment plan (empty list = fine): each slot must replace a base release,
    its release must be the stated Amman time on the right Amman date, and no two releases may
    be closer than 36 h."""
    bad = []
    e = experiment(sc)
    every = int(sc.get("documentary_every_days", 2))
    anchor = dt.date.fromisoformat(sc.get("documentary_anchor", "2026-12-12"))
    times = e.get("arms", {})
    for s in e.get("slots", []):
        night = dt.date.fromisoformat(s["night_of"])
        if every <= 0 or night < anchor or (night - anchor).days % every:
            bad.append(f"{s['night_of']}: not a documentary day")
        loc = amman(_utc(s["release_utc"]))
        want = times.get(s.get("arm"), {})
        if want:
            hh, mm = map(int, want["amman"].split(":"))
            date = night + dt.timedelta(days=int(want.get("next_day", 0)))
            if (loc.date(), loc.hour, loc.minute) != (date, hh, mm):
                bad.append(f"{s['night_of']}: {s['release_utc']} is {loc:%Y-%m-%d %H:%M} Amman, "
                           f"expected {date} {want['amman']}")
        if s.get("amman") and s["amman"] != f"{loc:%Y-%m-%d %H:%M}":
            bad.append(f"{s['night_of']}: label {s['amman']} != {loc:%Y-%m-%d %H:%M}")
    if e:
        first = min(dt.date.fromisoformat(s["night_of"]) for s in e["slots"])
        last = max(dt.date.fromisoformat(s["night_of"]) for s in e["slots"])
        rs = releases(sc, dt.datetime(first.year, first.month, first.day, tzinfo=U) - dt.timedelta(days=3),
                      dt.datetime(last.year, last.month, last.day, tzinfo=U) + dt.timedelta(days=2))
        for a, b in zip(rs, rs[1:]):
            if b["at"] - a["at"] < dt.timedelta(hours=36):
                bad.append(f"releases {a['at']:%Y-%m-%d %H:%M} and {b['at']:%Y-%m-%d %H:%M} UTC are too close")
    return bad


def table(sc, start, end):
    """Plain-text plan for people, in Amman time."""
    rows = []
    for r in releases(sc, start, end):
        loc = amman(r["at"])
        rows.append(f"{loc:%a %Y-%m-%d %H:%M} Amman  ({r['at']:%Y-%m-%d %H:%M} UTC)  "
                    f"arm {r['arm'] or '-'}  {r['doc'] or 'next in order'}")
    return "\n".join(rows)


def next_doc(sc, now, exists, done):
    """The film of the next documentary release that names one (exists(path) and not done(path)),
    else None (= next in file order)."""
    for r in releases(sc, now - dt.timedelta(hours=1), now + dt.timedelta(days=4)):
        if r["doc"]:
            return r["doc"] if exists(r["doc"]) and not done(r["doc"]) else None
        return None
    return None


if __name__ == "__main__":
    import json
    import os
    import sys
    sc = json.load(open("schedule.json"))
    if sys.argv[1:] == ["--next"]:
        print(next_doc(sc, dt.datetime.now(U), os.path.exists,
                       lambda p: os.path.exists("content/done/" + os.path.basename(p))) or "")
        sys.exit(0)
    problems = check(sc)
    now = dt.datetime.now(U)
    print(table(sc, now - dt.timedelta(days=1), now + dt.timedelta(days=int(sys.argv[1]) if len(sys.argv) > 1 else 30)))
    if problems:
        print("\n".join(problems))
        sys.exit(1)
