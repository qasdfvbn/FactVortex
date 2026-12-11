"""Instagram and Facebook insights through the Graph API (same client as publishing).
Metrics that need permissions the token lacks are reported as unavailable with the reason."""
from social.graph import Graph, MetaError

IG_MEDIA_METRICS = ["views", "reach", "likes", "comments", "shares", "saved", "total_interactions",
                    "ig_reels_avg_watch_time", "ig_reels_video_view_total_time"]
FB_REEL_METRICS = ["blue_reels_play_count", "fb_reels_total_plays", "fb_reels_replay_count",
                   "post_impressions_unique", "post_video_avg_time_watched", "post_video_view_time",
                   "post_video_followers", "post_video_social_actions"]


def _values(rows):
    out = {}
    for r in rows:
        vals = r.get("values") or []
        v = vals[0].get("value") if vals else (r.get("total_value") or {}).get("value")
        out[r["name"]] = v
    return out


def insights(g: Graph, path, metrics, **extra):
    """Ask for all metrics at once; if Meta rejects the set, ask one by one."""
    got, missing = {}, {}
    try:
        got = _values(g.get(path, metric=",".join(metrics), **extra).get("data", []))
        for m in metrics:
            if m not in got:
                missing[m] = "not returned"
    except MetaError as e:
        if e.kind in ("auth", "permission") and e.code != 100:
            return {}, {m: e.short() for m in metrics}
        for m in metrics:
            try:
                got.update(_values(g.get(path, metric=m, **extra).get("data", [])))
            except MetaError as e2:
                missing[m] = e2.short()
    return got, missing


class Instagram:
    def __init__(self, g, ig_id):
        self.g, self.ig = g, ig_id

    def media(self, mid):
        got, missing = {}, {}
        try:
            m = self.g.get(mid, fields="like_count,comments_count,timestamp,media_product_type")
            got.update(likes=m.get("like_count"), comments=m.get("comments_count"), published_at=m.get("timestamp"))
        except MetaError as e:
            missing["fields"] = e.short()
        ins, miss = insights(self.g, f"{mid}/insights", IG_MEDIA_METRICS)
        got.update({("saves" if k == "saved" else k): v for k, v in ins.items()})
        missing.update(miss)
        if "ig_reels_avg_watch_time" in got and got["ig_reels_avg_watch_time"] is not None:
            got["avg_watch_s"] = round(got.pop("ig_reels_avg_watch_time") / 1000, 2)   # ms -> s
        return got, missing

    def account(self):
        got, missing = {}, {}
        try:
            a = self.g.get(self.ig, fields="followers_count,follows_count,media_count")
            got.update(followers=a.get("followers_count"), media=a.get("media_count"))
        except MetaError as e:
            missing["fields"] = e.short()
        for key, metric, extra in (
            ("geography", "follower_demographics", {"period": "lifetime", "metric_type": "total_value",
                                                    "breakdown": "country"}),
            ("active_hours", "online_followers", {"period": "lifetime"}),
            ("daily", "reach,views,follows_and_unfollows,profile_views", {"period": "day", "metric_type": "total_value"}),
        ):
            try:
                got[key] = self.g.get(f"{self.ig}/insights", metric=metric, **extra).get("data", [])
            except MetaError as e:
                missing[key] = e.short()
        return got, missing


class Facebook:
    def __init__(self, g, page_id):
        self.g, self.page = g, page_id

    def reel(self, vid):
        got, missing = {}, {}
        try:
            v = self.g.get(vid, fields="likes.summary(true).limit(0),comments.summary(true).limit(0),length,created_time")
            got.update(likes=(v.get("likes") or {}).get("summary", {}).get("total_count"),
                       comments=(v.get("comments") or {}).get("summary", {}).get("total_count"),
                       length=v.get("length"), published_at=v.get("created_time"))
        except MetaError as e:
            missing["fields"] = e.short()
        ins, miss = insights(self.g, f"{vid}/video_insights", FB_REEL_METRICS)
        got.update(ins)
        missing.update(miss)
        return got, missing

    def page_info(self):
        got, missing = {}, {}
        try:
            p = self.g.get(self.page, fields="followers_count,fan_count")
            got.update(followers=p.get("followers_count"), fans=p.get("fan_count"))
        except MetaError as e:
            missing["fields"] = e.short()
        try:
            got["daily"] = self.g.get(f"{self.page}/insights", metric="page_follows,page_impressions_unique,page_video_views",
                                      period="day").get("data", [])
        except MetaError as e:
            missing["daily"] = e.short()
        return got, missing
