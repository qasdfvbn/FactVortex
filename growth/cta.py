"""Follower Conversion Engine: natural, honest end-of-video calls to action.

Every script ends with the same line ("Follow for one strange fact a day."). At render time that
one sentence is swapped for a variant chosen deterministically from the script id, so the
variants spread evenly across videos (a built-in A/B test where only the CTA changes). The
variant id is stored with the published script so the learning engine can compare follower
gain per variant once enough videos exist. Each variant is ONE sentence, so the shot timing,
which follows sentences, does not change. No fake urgency, no false promises."""
import hashlib
import re

STANDARD = "Follow for one strange fact a day."
GENERAL = {
    "control": STANDARD,
    "tomorrow": "Follow for tomorrow's strange fact.",
    "more_like": "Follow if you want more facts like this.",
    "sounds_fake": "Follow for more science that sounds fake but isn't.",
    "every_day": "Follow for a new science fact every day.",
    "comment": "Tell me in the comments if you already knew this.",
}
SERIES = {
    "animals": ("series_animals", "Follow for more animals that break the rules."),
    "space": ("series_space", "Follow for more space facts that sound fake."),
    "body": ("series_body", "Follow for more secrets of the human body."),
    "ocean": ("series_ocean", "Follow for more creatures of the deep ocean."),
}
SERIES_TAGS = {"animals": {"animals", "animal", "birds", "insects", "mammals", "wildlife"},
               "space": {"space", "astronomy", "planets", "nasa", "universe"},
               "body": {"human body", "body", "health", "biology", "brain", "anatomy"},
               "ocean": {"ocean", "sea", "marine", "deep sea", "fish"}}
_END = re.compile(re.escape(STANDARD) + r"\s*$")


def options(script):
    tags = {t.lower() for t in script.get("tags", [])}
    opts = dict(GENERAL)
    for key, tg in SERIES_TAGS.items():
        if tags & tg:
            vid, text = SERIES[key]
            opts[vid] = text
    return opts


def choose(script):
    opts = options(script)
    keys = sorted(opts)
    h = int(hashlib.sha256(script.get("id", "").encode()).hexdigest(), 16)
    k = keys[h % len(keys)]
    return k, opts[k]


def apply(script):
    """Return (script copy with the CTA swapped, variant id). Scripts that do not end with the
    standard line are returned unchanged with variant None."""
    import copy
    s = copy.deepcopy(script)
    vid, text = choose(script)
    if s.get("beats") and _END.search(s["beats"][-1].get("text", "")):
        s["beats"][-1]["text"] = _END.sub(text, s["beats"][-1]["text"])
    elif isinstance(s.get("narration"), str) and _END.search(s["narration"]):
        s["narration"] = _END.sub(text, s["narration"])
    else:
        return s, None
    s["cta_variant"] = vid
    return s, vid
