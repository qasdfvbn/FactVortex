"""YouTube: Data API v3 (public counters, works with the current token) and YouTube Analytics
API v2 (watch time, retention, geography... needs the yt-analytics.readonly scope).
A metric the API does not return is recorded as unavailable, never estimated."""
import json
import os
import urllib.parse
import urllib.request
from datetime import date

ANALYTICS_SCOPE = "https://www.googleapis.com/auth/yt-analytics.readonly"
VIDEO_METRICS = ["views", "engagedViews", "estimatedMinutesWatched", "averageViewDuration",
                 "averageViewPercentage", "likes", "comments", "shares", "subscribersGained",
                 "subscribersLost"]


# Analytics uses its OWN OAuth client (read-only scopes), never the publishing credentials.
SECRETS = ("YT_ANALYTICS_CLIENT_ID", "YT_ANALYTICS_CLIENT_SECRET", "YT_ANALYTICS_REFRESH_TOKEN")
CHANNEL_ID = os.environ.get("YT_CHANNEL_ID", "UCFZ1FbpH02mjXTMmGbLfNJQ")


def _creds():
    from google.oauth2.credentials import Credentials
    return Credentials(token=None, refresh_token=os.environ["YT_ANALYTICS_REFRESH_TOKEN"],
                       client_id=os.environ["YT_ANALYTICS_CLIENT_ID"],
                       client_secret=os.environ["YT_ANALYTICS_CLIENT_SECRET"],
                       token_uri="https://oauth2.googleapis.com/token")


def _err(exc):
    reason = getattr(exc, "reason", "") or ""
    status = getattr(getattr(exc, "resp", None), "status", "")
    return f"{exc.__class__.__name__} {status} {reason}".strip()[:200]


class YouTube:
    def __init__(self):
        from googleapiclient.discovery import build
        self.creds = _creds()
        self.data = build("youtube", "v3", credentials=self.creds, cache_discovery=False)
        self._an = None
        self.scopes = None

    def token_scopes(self):
        """Scopes granted to the refresh token (Google tokeninfo; the token is sent in the
        POST body, never printed)."""
        if self.scopes is None:
            import google_auth_httplib2
            import httplib2
            self.creds.refresh(google_auth_httplib2.Request(httplib2.Http()))
            body = urllib.parse.urlencode({"access_token": self.creds.token}).encode()
            with urllib.request.urlopen("https://oauth2.googleapis.com/tokeninfo", body, timeout=30) as r:
                self.scopes = set(json.loads(r.read()).get("scope", "").split())
        return self.scopes

    @property
    def analytics(self):
        if self._an is None:
            from googleapiclient.discovery import build
            self._an = build("youtubeAnalytics", "v2", credentials=self.creds, cache_discovery=False)
        return self._an

    def can_analytics(self):
        try:
            return ANALYTICS_SCOPE in self.token_scopes()
        except Exception:
            return False

    # ---- public counters (Data API) --------------------------------------------------------
    def stats(self, ids):
        out = {}
        for i in range(0, len(ids), 50):
            r = self.data.videos().list(part="statistics,contentDetails,snippet", id=",".join(ids[i:i + 50])).execute()
            for it in r.get("items", []):
                s = it.get("statistics", {})
                out[it["id"]] = {"views": int(s.get("viewCount", 0)), "likes": int(s.get("likeCount", 0)),
                                 "comments": int(s.get("commentCount", 0)),
                                 "duration": it["contentDetails"].get("duration"),
                                 "published_at": it["snippet"].get("publishedAt"),
                                 "title": it["snippet"].get("title")}
        return out

    def channel(self):
        it = self.data.channels().list(part="statistics,contentDetails", mine=True).execute()["items"][0]
        s = it["statistics"]
        return {"id": it["id"], "subscribers": int(s.get("subscriberCount", 0)), "views": int(s.get("viewCount", 0)),
                "videos": int(s.get("videoCount", 0)),
                "uploads": it["contentDetails"]["relatedPlaylists"]["uploads"]}

    def uploads(self, playlist, limit=200):
        vids, tok = [], None
        while len(vids) < limit:
            r = self.data.playlistItems().list(part="contentDetails", playlistId=playlist, maxResults=50,
                                               pageToken=tok).execute()
            vids += [(x["contentDetails"]["videoId"], x["contentDetails"].get("videoPublishedAt"))
                     for x in r.get("items", [])]
            tok = r.get("nextPageToken")
            if not tok:
                break
        return vids

    # ---- Analytics API ------------------------------------------------------------------
    def _query(self, start, metrics, dims=None, filters=None, sort=None, max_results=None):
        kw = dict(ids="channel==MINE", startDate=start, endDate=date.today().isoformat(),
                  metrics=",".join(metrics))
        if dims:
            kw["dimensions"] = dims
        if filters:
            kw["filters"] = filters
        if sort:
            kw["sort"] = sort
        if max_results:
            kw["maxResults"] = max_results
        r = self.analytics.reports().query(**kw).execute()
        cols = [h["name"] for h in r.get("columnHeaders", [])]
        return [dict(zip(cols, row)) for row in r.get("rows", [])]

    def video_analytics(self, vid, start):
        """Returns (metrics, unavailable). Analytics data lags by hours to ~2 days."""
        if not self.can_analytics():
            return {}, {"analytics": f"token lacks {ANALYTICS_SCOPE}"}
        got, missing = {}, {}
        try:
            rows = self._query(start, VIDEO_METRICS, filters=f"video=={vid}")
            got.update(rows[0] if rows else {})
            if not rows:
                missing["analytics"] = "no rows yet (YouTube Analytics lags behind real time)"
        except Exception as exc:  # one bad metric fails the whole query: ask one by one
            for m in VIDEO_METRICS:
                try:
                    rows = self._query(start, [m], filters=f"video=={vid}")
                    if rows:
                        got[m] = rows[0].get(m)
                except Exception as e:
                    missing[m] = _err(e)
            if not got and not missing:
                missing["analytics"] = _err(exc)
        try:
            ret = self._query(start, ["audienceWatchRatio", "relativeRetentionPerformance"],
                              dims="elapsedVideoTimeRatio", filters=f"video=={vid}")
            if ret:
                got["retention"] = [[r["elapsedVideoTimeRatio"], r["audienceWatchRatio"],
                                     r.get("relativeRetentionPerformance")] for r in ret]
                end = [r["audienceWatchRatio"] for r in ret if r["elapsedVideoTimeRatio"] >= 0.95]
                if end:
                    got["completion_ratio"] = round(sum(end) / len(end), 4)
        except Exception as e:
            missing["retention"] = _err(e)
        missing["viewed_vs_swiped"] = "not offered by the YouTube Analytics API (YouTube Studio only)"
        return got, missing

    def channel_analytics(self, start):
        if not self.can_analytics():
            return {}, {"analytics": f"token lacks {ANALYTICS_SCOPE}"}
        got, missing = {}, {}
        for key, args in {
            "geography": (["views", "estimatedMinutesWatched"], "country", "-views", 25),
            "traffic_sources": (["views", "estimatedMinutesWatched"], "insightTrafficSourceType", "-views", None),
            "daily": (["views", "estimatedMinutesWatched", "subscribersGained", "subscribersLost"], "day", "day", None),
        }.items():
            m, dims, sort, mx = args
            try:
                got[key] = self._query(start, m, dims=dims, sort=sort, max_results=mx)
            except Exception as e:
                missing[key] = _err(e)
        missing["active_hours"] = "not offered by the YouTube Analytics API (YouTube Studio only)"
        return got, missing
