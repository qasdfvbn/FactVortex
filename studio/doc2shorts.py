"""Documentary to Shorts engine: three different vertical Shorts from every published documentary.

  python -m studio.doc2shorts plan --doc 04-savanna-predators [--release 2026-12-12T20:34:00Z]

Short 1, "moment": the strongest action sequence of the film (a chase, an ambush, a kill).
Short 2, "fact":   the most surprising scientific finding, with the scenes that show it.
Short 3, "teaser": a trailer for the full film, one striking line per chapter.

Each Short is written as a normal real-footage Short script (beats with keywords and footage
searches), so it is rendered by the same engine as the daily Shorts: original source files at the
best available resolution (never the finished documentary with its burned-in subtitles), subject
tracking and auto reframing to 9:16, the documentary's grading, captions and Andrew's voice, QC.
Selection reads the documentary's narration, callouts and footage plan; the narration lines are
the film's own fact-checked sentences, only re-ordered so the strongest line comes first. The
last beat invites viewers to the full documentary; the description links to it where links work.

The three Shorts are extra to the five daily Shorts. Their release times (about 6, 18 and 36 hours
after the documentary) are moved to the nearest time that keeps clear of the regular Short slots
and of the documentary production window; the slot clock starts them like any other slot.
Settings: "doc_shorts" in schedule.json."""
import argparse
import datetime as dt
import hashlib
import json
import re
from pathlib import Path

from yt import docslots

ROOT = Path(__file__).resolve().parent.parent
DOCS, DONE = ROOT / "content/documentaries", ROOT / "content/done"
OUT = ROOT / "content/doc_shorts"

ACTION = re.compile(r"\b(chas\w*|charg\w*|sprint\w*|rush\w*|ambush\w*|stalk\w*|pounc\w*|kill\w*|hunt\w*|attack\w*|"
                    r"leap\w*|strik\w*|bite|bit|grip\w*|drag\w*|explosiv\w*|fight\w*|stol\w*|steal\w*|haul\w*|"
                    r"mob\w*|kick\w*|crack\w*|accelerat\w*|speed|fast\w*|creep\w*|surround\w*|flee\w*|escap\w*)\b", re.I)
SURPRISE = re.compile(r"\b(surpris\w*|revealed|found|discover\w*|even|only|never|unique|strongest|fastest|largest|"
                      r"longest|most|record\w*|actually|secret|vote|measured|million\w*|thousand\w*)\b", re.I)
SOMBRE = re.compile(r"\b(endangered|sadly|extinct\w*|disappear\w*|uncertain|decline\w*|threat\w*)\b", re.I)
FINDING = re.compile(r"\b(scientists|researchers|study|studies|revealed|discovered|surpris\w*|found that|vote\w*|"
                     r"unique|fingerprint|actually)\b", re.I)          # a research finding: the best "fact" material
NUMBER = re.compile(r"\d|\b(two|three|four|five|six|seven|eight|nine|ten|twenty|thirty|forty|fifty|hundred|"
                    r"thousand|million|quarter|third|half|dozen)\b", re.I)
PRONOUN = re.compile(r"^(they|it|its|their|this|these|those|he|she|his|her|them)\b", re.I)
CONNECTIVE = re.compile(r"^(and|but|so|yet|even then|then|also|still|today|sadly)\s*,?\s+", re.I)
SINGULAR_START = re.compile(r"^(it|its)\b", re.I)
LOOSE = re.compile(r"\b(it|its|they|their|them|this|these|those|he|she|his|her)\b", re.I)   # needs context
# openings that lean on what came before ("The strangest part is that...", "The same thing happened...")
LEAN = re.compile(r"^(the|this|that)\s+(strangest|strange|real|other|same|next|final|last|second|third)\b|"
                  r"^(and|but|so|yet|that|this|these|those|even)\b|^the \w+est( and \w+est)? (is|are|was|were)\b|\b(part|thing) is that\b|\b(how|why|this|that)[.?!]?$|"
                  r"\b(their|its) (secret|trick|answer)\b|\bthat (century|year|day|time|night|summer)\b|\bnot even\b", re.I)
GENERIC_TAGS = {"animals", "animal", "wildlife", "nature", "science", "earth", "facts", "shorts", "space", "ocean",
                "extreme nature", "animal facts", "animal survival", "natural phenomena"}
LEADIN = re.compile(r"^(the\s+(strangest|strange|surprising|amazing|astonishing|incredible|remarkable)\s+(part|thing)\s+is(\s+that)?|"
                    r"what'?s more|in fact|remarkably|amazingly|incredibly),?\s+", re.I)
LOOSE_SUBJ = re.compile(r"\b(it|they|them|this|these|those|he|she|him)\b", re.I)
TRAIL = {"a", "an", "the", "and", "or", "of", "in", "on", "to", "by", "for", "at", "as", "than", "with", "any",
         "its", "their", "more", "most", "from", "that", "which"}

CTAS = {
    "moment": ["Watch the full documentary on Fact Vortex.",
               "The full adventure awaits on Fact Vortex.",
               "Discover the full story on our YouTube channel."],
    "fact": ["Think that's incredible? Watch the full documentary.",
             "Discover the full story on our YouTube channel.",
             "Watch the complete film on Fact Vortex."],
    "teaser": ["Don't miss the full documentary on our YouTube channel.",
               "Watch the complete film on Fact Vortex.",
               "Watch the full documentary on Fact Vortex."],
}
KINDS = ("moment", "fact", "teaser")
DEFAULTS = {"enabled": True, "offsets_hours": [6, 18, 36], "min_gap_minutes": 75, "lead_minutes": 50,
            "min_words": 50, "max_words": 92}


def settings():
    try:
        sc = json.loads((ROOT / "schedule.json").read_text())
    except Exception:
        sc = {}
    return {**DEFAULTS, **(sc.get("doc_shorts") or {})}, sc


# ------------------------------------------------------------------ text helpers ---
ABBREV = re.compile(r"(?:\b[A-Z]|\b(?:Dr|Mr|Mrs|Ms|St|Mt|vs|etc|U\.S|e\.g|i\.e))\.$")


def sentences(text):
    out = []
    for s in re.split(r"(?<=[.!?])\s+", text.strip()):
        if out and ABBREV.search(out[-1]):         # "T. rex", "Mt. Everest", "U.S. states"
            out[-1] += " " + s
        elif s.strip():
            out.append(s.strip())
    return out


def nwords(text):
    return len(text.split())


def subject(chapter_title, plural=True):
    """'The Wild Dog' -> 'Wild dogs' (plural) / 'The wild dog' (singular)."""
    t = re.sub(r"^the\s+", "", chapter_title.strip(), flags=re.I)
    t = t[0].upper() + t[1:].lower() if t else t
    if not plural:
        return "The " + t.lower()
    return plural_of(t)


IRREGULAR = {"ox": "oxen", "reindeer": "reindeer", "deer": "deer", "fish": "fish", "sheep": "sheep", "moose": "moose",
             "mouse": "mice", "goose": "geese", "wolf": "wolves", "octopus": "octopuses", "squid": "squid",
             "wildebeest": "wildebeest", "bison": "bison", "salmon": "salmon", "caribou": "caribou", "cuttlefish": "cuttlefish"}


def plural_of(noun):
    words = noun.split()
    last = words[-1]
    low = last.lower()
    if low in IRREGULAR:
        new = IRREGULAR[low]
        new = new[0].upper() + new[1:] if last[0].isupper() else new
    elif low.endswith(("s", "x", "z", "ch", "sh")):
        new = last + "es"
    elif low.endswith("y") and low[-2:-1] not in "aeiou":
        new = last[:-1] + "ies"
    else:
        new = last + "s"
    return " ".join(words[:-1] + [new])


TAGS = set()          # the current documentary's tags (set by plan())


def is_named(chapter_title):
    """A chapter about one kind of animal or thing ('The Polar Bear'), named in the film's tags,
    so a 'they' or 'it' in its sentences can be replaced by that name."""
    m = re.match(r"^the\s+(\w+(?:\s+\w+)?)$", (chapter_title or "").strip(), re.I)
    if not m:
        return False
    name = m.group(1).lower()
    if not TAGS:
        return True
    words = {w for t in TAGS for w in t.lower().split()}
    return any(name in t.lower() for t in TAGS) or name.split()[-1] in words


def stand_alone(sentence, chapter_title):
    """A sentence that can open a Short on its own: connective words dropped, a leading pronoun
    replaced by the chapter's subject ('They even vote.' -> 'Wild dogs even vote.')."""
    s = CONNECTIVE.sub("", sentence).strip()
    s = LEADIN.sub("", s).strip()
    s = s[0].upper() + s[1:] if s else s
    m = PRONOUN.match(s)
    named = is_named(chapter_title)
    if m and not named:
        return None                        # chapter is not a creature/object ("Why Predators Matter")
    if m and chapter_title:
        w = m.group(1).lower()
        if w in ("they", "them"):
            s = subject(chapter_title) + s[m.end():]
        elif w in ("it",):
            s = subject(chapter_title, plural=False) + s[m.end():]
        elif w in ("its", "their"):
            owner = subject(chapter_title, plural=w == "their")
            s = owner + ("'" if owner.endswith("s") else "'s") + s[m.end():]
        else:
            return None                    # "This", "These"...: needs the previous sentence
    return s


def loose(line):
    """True when a line leans on an earlier sentence (a pronoun after its first word)."""
    rest = " ".join(line.split()[1:])
    # possessives ("Some animals change their coats") point back inside the same sentence: fine
    return bool(LOOSE_SUBJ.search(rest) or re.search(r"\b(also|even more|even further|further|too|either|another)\b", line, re.I))


def about(line, chapter_title):
    """True when a line names its chapter's subject (so it makes sense on its own)."""
    words = [w for w in re.findall(r"[a-z]+", chapter_title.lower()) if len(w) > 3 and w not in TRAIL]
    if not words:
        return True
    low = line.lower()
    if any(w[:5] in low for w in words):
        return True
    # or it names one of the film's specific subjects (a tag such as "cuttlefish" or "stick insect")
    return any(re.search(r"\b" + re.escape(t.lower()) + r"(e?s)?\b", low) for t in TAGS
               if len(t) > 3 and t.lower() not in GENERIC_TAGS and "documentary" not in t.lower())


def keyword(callout, fallback=""):
    """On-screen keyword (<= 18 characters) from a paragraph callout."""
    if not callout:
        return fallback
    joined = " ".join(callout).strip()
    if len(joined) <= 18:
        return joined
    digit = [c for c in callout if re.search(r"\d", c)]
    pick = digit[0] if digit else max(callout, key=len)
    return pick if len(pick) <= 18 else pick[:18].rsplit(" ", 1)[0]


def queries(paragraph):
    return [re.sub(r"^video:\s*", "", q).strip() for q in paragraph.get("media", []) if q.strip()]


def title_case(text):
    small = {"a", "an", "the", "and", "or", "of", "in", "on", "to", "by", "for", "at", "as", "than"}
    ws = text.rstrip(".!?").split()
    return " ".join(w if (w.isupper() and len(w) > 1) or any(ch.isdigit() for ch in w)
                    else (w.lower() if i and w.lower() in small else w[0].upper() + w[1:])
                    for i, w in enumerate(ws))


NUMS = {"zero": 0, "one": 1, "two": 2, "three": 3, "four": 4, "five": 5, "six": 6, "seven": 7, "eight": 8, "nine": 9,
        "ten": 10, "eleven": 11, "twelve": 12, "thirteen": 13, "fourteen": 14, "fifteen": 15, "sixteen": 16,
        "seventeen": 17, "eighteen": 18, "nineteen": 19, "twenty": 20, "thirty": 30, "forty": 40, "fifty": 50,
        "sixty": 60, "seventy": 70, "eighty": 80, "ninety": 90}
SCALE = {"hundred": 100, "thousand": 1000, "million": 10 ** 6, "billion": 10 ** 9, "trillion": 10 ** 12}


def digits(text):
    """'six hundred and thirty thousand years' -> '630,000 years' (titles only; the narration keeps
    the words the voice reads)."""
    words = text.split(" ")
    out, i = [], 0
    while i < len(words):
        j, total, cur, seen = i, 0, 0, False
        while j < len(words):
            w = words[j].lower().strip(",")
            if w in NUMS:
                cur += NUMS[w]
            elif w in SCALE and seen:
                if SCALE[w] == 100:
                    cur *= 100
                else:
                    total += cur * SCALE[w]
                    cur = 0
            elif w == "and" and seen and j + 1 < len(words) and words[j + 1].lower() in NUMS:
                pass
            else:
                break
            seen = True
            j += 1
        val = total + cur
        if seen and val >= 10 and j - i >= 2:
            big = next(((n, d) for n, d in (("trillion", 10 ** 12), ("billion", 10 ** 9), ("million", 10 ** 6))
                        if val >= d and val % (d // 10) == 0), None)
            num = f"{val / big[1]:g} {big[0].capitalize()}" if big else f"{val:,}"   # 86 Billion, 1.5 Million
            out.append(num + ("," if words[j - 1].endswith(",") else ""))
            i = j
        else:
            out.append(words[i])
            i += 1
    return " ".join(out)


def short_line(sentence, limit=75, callout=None):
    """A title from a narration line: the whole line when short, else its first clause, else the
    paragraph's callout; never cut in the middle of a phrase."""
    t = digits(sentence.rstrip(".!?"))
    lead = re.match(r"^(for all [^,]{1,30}|despite [^,]{1,40}|like [^,]{1,30}|in fact|today|instead),\s+(.+)$", t, re.I)
    if lead and nwords(lead.group(2)) >= 4:      # "For all its size, Jupiter spins..." -> "Jupiter spins..."
        t = lead.group(2)[0].upper() + lead.group(2)[1:]
    if len(t) <= limit:
        return title_case(t)
    parts = re.split(r",\s+|:\s+|;\s+", t)
    if len(parts) > 1 and re.match(r"^(in|on|at|for|when|after|before|during|by|from|until|since)\b", parts[0], re.I):
        rest = ", ".join(parts[1:])
        if len(rest) <= limit:
            return title_case(rest[0].upper() + rest[1:])
    first = parts[0]
    if 4 <= nwords(first) and len(first) <= limit:
        return title_case(first)
    if callout and len(" ".join(callout).split()) >= 2:
        return title_case(" ".join(c.capitalize() for c in callout).replace("~", "About "))
    ws = t.split()
    while len(" ".join(ws)) > limit:
        ws.pop()
    while ws and ws[-1].lower() in TRAIL:
        ws.pop()
    return title_case(" ".join(ws))


def pick_cta(doc_id, kind):
    opts = CTAS[kind]
    return opts[int(hashlib.sha256(f"{doc_id}:{kind}".encode()).hexdigest(), 16) % len(opts)]


# ------------------------------------------------------------------ footage ---
_SUPPLY = {}


def video_supply(qs):
    """Distinct real video clips the Shorts engine can find for these searches (Pixabay, same
    filters as the render), or None when no API key is set (selection then ignores footage)."""
    import os
    if not os.environ.get("PIXABAY_API_KEY") or not qs:
        return None
    if all(str(q).startswith("nasa:") for q in qs):
        return None        # NASA's library is this film's real footage (the moment Short of film 05 passed with it)
    qs = [q for q in qs if not str(q).startswith("nasa:")]
    key = tuple(sorted(set(qs)))
    if key not in _SUPPLY:
        urls = set()
        try:
            from yt.realmedia import pixabay
            for q in key:
                urls |= {c["url"] for c in pixabay(q, portrait=True, limit=20) if c.get("kind") == "video"}
        except Exception as exc:
            print(f"[doc-shorts] footage check skipped ({exc.__class__.__name__})")
            return None
        _SUPPLY[key] = len(urls)
        print(f"[doc-shorts] footage {len(urls):2d} clips for {', '.join(key)[:90]}")
    return _SUPPLY[key]


def enough_footage(paras, need):
    n = video_supply([q for p in paras for q in (queries(p["p"]) or p["fallback"])])
    return n is None or n >= need


# ------------------------------------------------------------------ selection ---
def paragraphs(doc):
    out = []
    for ci, ch in enumerate(doc["chapters"]):
        for pi, p in enumerate(ch["paragraphs"]):
            t = p["text"]
            out.append({"ci": ci, "pi": pi, "chapter": ch["title"], "text": t, "p": p,
                        "fallback": [q for q in ch.get("fallback", []) if isinstance(q, str)],
                        "action": len(ACTION.findall(t)) / max(1, nwords(t)) * 100,
                        "surprise": (len(SURPRISE.findall(t)) + 1.5 * len(NUMBER.findall(t)) +
                                     2.5 * len(FINDING.findall(t))) / max(1, nwords(t)) * 100})
    return out


def _hook(cands, chapter, score, firsts=None):
    """Best opening line: short (<= 14 words), stands alone, highest score. A sentence from the
    middle of a paragraph only when it names its own subject (it may lean on 'the gas' or 'the
    fountain' of the sentence before)."""
    best = None
    for s in cands:
        h = stand_alone(s, chapter)
        if firsts is not None and s not in firsts and not (PRONOUN.match(CONNECTIVE.sub("", s)) and is_named(chapter)):
            continue
        if not h or nwords(h) > 14 or nwords(h) < 3 or loose(h) or LEAN.search(h) or not about(h, chapter):
            continue
        sc = score(h) - 0.05 * nwords(h)
        if best is None or sc > best[0]:
            best = (sc, h, s)
    return best


def _fit(beats, lo, hi):
    """Drop middle beats (never the hook or the last line) until the narration fits."""
    while sum(nwords(b["text"]) for b in beats) > hi and len(beats) > 3:
        beats.pop(-2)
    return beats


def _beat(text, para, kw=""):
    return {"text": text, "keyword": kw, "_media": (queries(para["p"]) or para["fallback"]) if para else []}


def plan_moment(doc, paras, cfg):
    """Short 1: the strongest action run (1-3 paragraphs of one chapter)."""
    runs = []
    for i, a in enumerate(paras):
        if a["ci"] == 0 or a["ci"] == len(doc["chapters"]) - 1:
            continue                           # intro / conclusion are not scenes
        run = []
        for b in paras[i:i + 3]:
            if b["ci"] != a["ci"]:
                break
            run.append(b)
            words = sum(nwords(x["text"]) for x in run)
            sc = sum(x["action"] * nwords(x["text"]) for x in run) / words - 0.04 * abs(words - 72)
            if cfg["min_words"] - 4 <= words <= cfg["max_words"] + 25:
                runs.append((sc, list(run)))
    score = lambda h: len(ACTION.findall(h)) * 2 + len(SURPRISE.findall(h))
    for sc, run in sorted(runs, key=lambda r: -r[0]):
        first = sentences(run[0]["text"])[0]
        if PRONOUN.match(CONNECTIVE.sub("", first)) and not stand_alone(first, run[0]["chapter"]):
            continue                           # the scene starts mid-story ("It can change...")
        sents = [(s, x) for x in run for s in sentences(x["text"])]
        hook = _hook([s for s, _ in sents], run[0]["chapter"], score, {sentences(x["text"])[0] for x in run})
        if hook and enough_footage(run, 6):     # a strong stand-alone opening and real footage
            break
    else:
        return None
    beats, used = [], set()
    if hook:
        para = next(x for s, x in sents if s == hook[2])
        beats.append(_beat(hook[1], para, keyword(para["p"].get("callout"))))
        used.add(hook[2])
        if para is not run[0]:                 # the hook's paragraph first, then the story onwards
            ps = sentences(para["text"])
            k = run.index(para)
            ok = lambda x: not (PRONOUN.match(CONNECTIVE.sub("", sentences(x["text"])[0]))
                                and not stand_alone(sentences(x["text"])[0], x["chapter"]))
            sents = [(s, para) for s in ps[ps.index(hook[2]) + 1:]] + \
                    [(s, x) for x in run[k + 1:] for s in sentences(x["text"])]
            # still short: the chapter's next paragraphs keep the story in order; earlier ones last
            nxt = paras[paras.index(run[-1]) + 1:]
            for x in nxt:
                if nwords(hook[1]) + sum(nwords(s) for s, _ in sents) >= cfg["min_words"]:
                    break
                if x["ci"] != para["ci"] or not ok(x):
                    break
                sents += [(s, x) for s in sentences(x["text"])]
            if nwords(hook[1]) + sum(nwords(s) for s, _ in sents) < cfg["min_words"]:
                sents += [(s, x) for x in run[:k] if ok(x) for s in sentences(x["text"])]
    shown = {b["keyword"] for b in beats}
    for k, (s, x) in enumerate(sents):
        if s in used:
            continue
        if not beats:                          # the run's first line must stand alone too
            s = stand_alone(s, x["chapter"]) or s
        kw = keyword(x["p"].get("callout")) if s == sentences(x["text"])[0] else ""
        kw = "" if kw in shown else kw
        shown.add(kw)
        beats.append(_beat(s, x, kw))
    return {"kind": "moment", "beats": beats, "chapters": sorted({x["ci"] for x in run}), "paras": run}


def plan_fact(doc, paras, cfg, avoid_chapters=()):
    """Short 2: the most surprising finding (plus the next paragraph for context if short).
    When no finding has 5 matching clips, a second pass accepts 2 (the chapter's fallback footage
    fills the rest), so every film gets its 3 Shorts."""
    return _plan_fact(doc, paras, cfg, avoid_chapters, 5) or _plan_fact(doc, paras, cfg, avoid_chapters, 2)


def _plan_fact(doc, paras, cfg, avoid_chapters, need):
    last = len(doc["chapters"]) - 1
    cands = [p for p in paras if p["ci"] not in avoid_chapters and 0 < p["ci"] < last]
    for p in sorted(cands, key=lambda p: -p["surprise"]):
        if not enough_footage([p], need):
            continue                           # the finding must be shown in real moving footage
        hook = _hook(sentences(p["text"]), p["chapter"],
                     lambda h: len(SURPRISE.findall(h)) * 2 + len(NUMBER.findall(h)) * 2, {sentences(p["text"])[0]})
        if not hook:
            continue
        beats = [_beat(hook[1], p, keyword(p["p"].get("callout")))]
        rest = [s for s in sentences(p["text"]) if s != hook[2]]
        idx = paras.index(p)
        nxt = paras[idx + 1] if idx + 1 < len(paras) and paras[idx + 1]["ci"] == p["ci"] else None
        prv = paras[idx - 1] if idx > 0 and paras[idx - 1]["ci"] == p["ci"] else None
        body = [(s, p) for s in rest]
        words = nwords(hook[1]) + sum(nwords(s) for s, _ in body)
        if words < cfg["min_words"] - 8 and nxt:          # the hook named the subject: pronouns are clear
            body += [(s, nxt) for s in sentences(nxt["text"])]
            words += nwords(nxt["text"])
        if words < cfg["min_words"] - 8 and prv and not PRONOUN.match(sentences(prv["text"])[0]):
            body += [(s, prv) for s in sentences(prv["text"])]
            words += nwords(prv["text"])
        if words < cfg["min_words"] - 12:
            continue                           # too thin for a Short on its own: try the next finding
        for s, x in body:
            beats.append(_beat(s, x, keyword(x["p"].get("callout")) if x is not p and s == sentences(x["text"])[0] else ""))
        return {"kind": "fact", "beats": beats, "chapters": [p["ci"]], "paras": [p]}
    return None


def plan_teaser(doc, paras, cfg, avoid=()):
    """Short 3: a trailer. Hook from the opening callout, one striking line per chapter, the title."""
    intro = [p for p in paras if p["ci"] == 0]
    hook_para = next((p for p in intro if p["p"].get("callout")), intro[0] if intro else paras[0])
    co = hook_para["p"].get("callout")
    # a parallel callout ("Six hunters. / Six strategies.") makes a trailer hook; "Now you / see me" does not
    if co and len(co) == 2 and all(len(c.split()) >= 2 and not re.search(r"[\d%]", c) for c in co) \
            and co[0].split()[0].lower() == co[1].split()[0].lower():
        hook = " ".join(c.strip().capitalize() + "." for c in co)
    else:                                  # the film's first short, stand-alone line
        firsts = [sentences(p["text"])[0] for p in (intro or [hook_para])]
        opening = firsts + [s for p in (intro or [hook_para]) for s in sentences(p["text"]) if s not in firsts]
        hook = next((s for s in opening if 4 <= nwords(s) <= 14 and not loose(s) and not LEAN.search(s)), opening[0])
    beats = [_beat(hook, hook_para, keyword(co, ""))]
    lines = []
    last = len(doc["chapters"]) - 1
    chosen = _chosen_teaser_lines(doc, paras, avoid)
    if chosen:                             # lines picked by hand from the film's own narration
        for h, p in chosen:
            beats.append(_beat(h, p, keyword(p["p"].get("callout"))))
        short_title = doc["title"].split(":")[0].strip()
        beats.append(_beat(f"This is {short_title}.", hook_para,
                           short_title.upper() if len(short_title) <= 18 else "NOW ON FACT VORTEX"))
        return {"kind": "teaser", "beats": beats, "chapters": sorted({p["ci"] for _, p in chosen}), "paras": []}
    # strict footage first; a trailer that would run under the minimum length (the 05/06 teasers
    # of 13 Dec: 9.5 s and 14.7 s) relaxes it to one clip per line
    for need, max_w in ((3, 14), (3, 18), (3, 22), (1, 18), (1, 22)):
        lines = _teaser_lines(paras, last, avoid, max_w, need)
        if nwords(hook) + sum(nwords(h) for _, h, _ in lines[:5]) + 6 >= cfg["min_words"]:
            break
    lines = sorted(sorted(lines, key=lambda b: -b[0])[:5], key=lambda b: b[2]["ci"])
    for _, h, p in lines:
        beats.append(_beat(h, p, keyword(p["p"].get("callout"))))
    short_title = doc["title"].split(":")[0].strip()
    beats.append(_beat(f"This is {short_title}.", hook_para,
                       short_title.upper() if len(short_title) <= 18 else "NOW ON FACT VORTEX"))
    return {"kind": "teaser", "beats": beats, "chapters": sorted({p["ci"] for _, _, p in lines}), "paras": []}


def _chosen_teaser_lines(doc, paras, avoid):
    """doc["teaser_lines"]: sentences copied from the narration (so voice and footage match their
    chapter). Used only when every line is found and none repeats the other two Shorts."""
    want = doc.get("teaser_lines") or []
    out = []
    for line in want:
        hit = next(((s, p) for p in paras for s in sentences(p["text"]) if s == line), None)
        if not hit:
            print(f"[doc-shorts] teaser line not in the narration, ignored list: {line[:50]}")
            return []
        if hit[0] not in avoid:            # a line already used by the other two Shorts is skipped
            out.append(hit)
    return out if len(out) >= 4 else []


def _teaser_lines(paras, last, avoid, max_w, need=3):
    """One striking stand-alone line per chapter (its best opening sentence)."""
    lines = []
    for ci in range(1, last):
        best = None
        for p in [p for p in paras if p["ci"] == ci]:
            for s in sentences(p["text"]):
                if s in avoid:
                    continue
                h = stand_alone(s, p["chapter"])
                if not h or not 5 <= nwords(h) <= max_w or loose(h) or LEAN.search(h):
                    continue
                if not enough_footage([p], need):
                    continue
                if s != sentences(p["text"])[0] and not (PRONOUN.match(CONNECTIVE.sub("", s)) and is_named(p["chapter"])):
                    continue
                sc = len(ACTION.findall(h)) * 1.5 + len(SURPRISE.findall(h)) + len(NUMBER.findall(h)) - 0.04 * nwords(h)
                if best is None or sc > best[0]:
                    best = (sc, h, p)
        if best:
            lines.append(best)
    return lines


# ------------------------------------------------------------------ scripts ---
def to_script(doc, plan, n, video_id=None):
    cfg, _ = settings()
    kind = plan["kind"]
    beats = [dict(b) for b in plan["beats"]]
    cta = pick_cta(doc["id"], kind)
    beats = _fit(beats, cfg["min_words"], cfg["max_words"] - nwords(cta))
    if "?" in cta and SOMBRE.search(beats[-1]["text"]):      # no "incredible?" after sad news
        cta = "Watch the complete film on Fact Vortex."
    beats.append({"text": cta, "keyword": "FULL DOCUMENTARY",
                  "_media": beats[0]["_media"]})            # ends on the opening scene: seamless loop
    # footage searches in narration order, one per shot (the engine takes them round-robin)
    from yt.realmedia import WORDS_PER_SHOT
    media = []
    for b in beats:
        k = max(1, min(3, round(nwords(b["text"]) / WORDS_PER_SHOT)))
        qs = b.pop("_media") or media[-1:]
        if not qs:
            raise ValueError("documentary has no footage plan (real-footage documentaries only)")
        for j in range(k):
            media.append(qs[(len(media) + j) % len(qs)] if len(qs) > 1 else qs[0])
    hook = beats[0]["text"]
    short_title = doc["title"].split(":")[0].strip()
    if kind == "teaser":
        title = f"{short_title} | Documentary Teaser"
    elif kind == "moment" and plan.get("paras") and re.match(r"^the\s+\w+(\s+\w+)?$", plan["paras"][0]["chapter"], re.I) \
            and re.search(r"\bhunt", " ".join(b["text"] for b in beats), re.I):
        title = title_case(f"How {subject(plan['paras'][0]['chapter'])} Really Hunt")
    else:
        hook_para = (plan.get("paras") or [None])[0]
        title = short_line(hook, callout=hook_para["p"].get("callout") if hook_para else None)
    url = f"https://youtu.be/{video_id}" if video_id else None
    sid = f"d{doc['id'][:2]}-{n}-{kind}-{re.sub(r'^[0-9]+-', '', doc['id'])}"
    narr = " ".join(b["text"] for b in beats).lower()
    named = [t for t in doc.get("tags", []) if "documentary" not in t.lower() and (t.lower().rstrip("s") in narr or re.search(r"\b" + re.escape(t.lower().split()[-1].rstrip("s")), narr))]
    tags = list(dict.fromkeys(named + [t for t in doc.get("tags", [])][:10] + ["documentary", "shorts"]))
    hashtags = " ".join(dict.fromkeys(["#" + re.sub(r"[^0-9A-Za-z]", "", t.title()) for t in tags[:4]] +
                                      ["#Documentary", "#FactVortex", "#Shorts"]))
    body = beats[1:-1]
    fact = next((b["text"] for b in body if FINDING.search(b["text"])), None) or \
        next((b["text"] for b in body if NUMBER.search(b["text"])), body[0]["text"] if body else "")
    opener = {"moment": f"{hook} A scene from our documentary {short_title}.",
              "fact": f"{hook} Here is what scientists found.",
              "teaser": f"{doc['description'].split('. ')[0].rstrip('.')}."}[kind]
    desc = f"{opener}\n\n{fact}\n\n{hashtags}"
    kw = [k for b in beats if (k := b.get("keyword")) and k != "FULL DOCUMENTARY"]
    thumb = (kw[0] if kw else short_title.upper()).split()
    return {
        "id": sid,
        "title": title,
        "thumbnail_text": [" ".join(thumb[:2]), " ".join(thumb[2:4])] if len(thumb) > 2 else [" ".join(thumb), ""],
        "beats": beats,
        "description": desc,
        "tags": tags,
        "sources": doc.get("sources", [])[:6],
        "media": media,
        "documentary": {"id": doc["id"], "title": doc["title"], "short_title": short_title,
                        "youtube_id": video_id, "url": url},
        "doc_short": {"kind": kind, "n": n, "chapters": plan["chapters"]},
        "format": "doc-short",
    }


def plan(doc):
    global TAGS
    TAGS = set(doc.get("tags", []))
    cfg, _ = settings()
    paras = paragraphs(doc)
    s1 = plan_moment(doc, paras, cfg)
    s2 = plan_fact(doc, paras, cfg, avoid_chapters=s1["chapters"] if s1 else ())
    used = {s for p in (s1, s2) if p for b in p["beats"] for s in [b["text"]]}
    used |= {s for p in (s1, s2) if p for x in p["paras"] for s in sentences(x["text"])}
    s3 = plan_teaser(doc, paras, cfg, avoid=used)
    return [p for p in (s1, s2, s3) if p]


# ------------------------------------------------------------------ schedule ---
def _parse(t):
    t = dt.datetime.fromisoformat(str(t).replace("Z", "+00:00"))
    return t if t.tzinfo else t.replace(tzinfo=dt.timezone.utc)


MAX_SHIFT_HOURS = 4     # a documentary Short never moves more than 4 h from its planned offset


def busy_times(sc, around):
    """Regular Short slots and documentary production windows near `around` (UTC datetimes)."""
    shorts = [tuple(map(int, x.split(":"))) for x in sc.get("shorts_utc", ["00:40", "02:40", "15:40", "18:40", "22:40"])]
    lead = int(sc.get("documentary_lead_minutes", 240))
    points, windows = [], []
    for d in range(-1, 4):
        day = (around + dt.timedelta(days=d)).date()
        for h, m in shorts:
            points.append(dt.datetime(day.year, day.month, day.day, h, m, tzinfo=dt.timezone.utc))
    start = around - dt.timedelta(days=1)
    for r in docslots.releases(sc, dt.datetime(start.year, start.month, start.day, tzinfo=dt.timezone.utc),
                               around + dt.timedelta(days=4)):
        rel = r["at"]
        windows.append((rel - dt.timedelta(minutes=lead + 30), rel - dt.timedelta(minutes=lead - 90)))
    return points, windows


def release_times(release, sc=None, cfg=None, now=None):
    """Release time of each Short: ~offset hours after the film, moved to the nearest free time
    (>= min_gap_minutes from every regular Short slot and from each other, outside documentary
    production, and late enough to render first)."""
    cfg = cfg or settings()[0]
    sc = sc if sc is not None else settings()[1]
    release = _parse(release)
    now = now or dt.datetime.now(dt.timezone.utc)
    earliest = now + dt.timedelta(minutes=cfg["lead_minutes"] + 20)
    out = []
    for h in cfg["offsets_hours"]:
        target = release + dt.timedelta(hours=h)
        target = target.replace(second=0, microsecond=0)
        # nearest free time within MAX_SHIFT_HOURS; only a day with no such time looks up to 12 h
        out.append(free_time(target, sc, cfg, out, earliest)
                   or free_time(target, sc, cfg, out, earliest, max_hours=12) or target)
    return out


def free_time(target, sc, cfg, taken=(), earliest=None, max_hours=None):
    """The nearest time to `target` (5-minute grid, within +-MAX_SHIFT_HOURS, never more than 1 h
    early) that is >= min_gap_minutes from every regular Short slot and from `taken`, and outside
    documentary production. None when there is none."""
    gap = dt.timedelta(minutes=cfg["min_gap_minutes"])
    points, windows = busy_times(sc, target)
    for step in range(0, (max_hours or MAX_SHIFT_HOURS) * 12 + 1):   # 5-minute steps, nearest first
        for sign in (1, -1):
            c = target + sign * dt.timedelta(minutes=5 * step)
            c = c - dt.timedelta(minutes=c.minute % 5)
            if (earliest and c < earliest) or c < target - dt.timedelta(hours=1):
                continue
            if any(abs(c - p) < gap for p in list(points) + list(taken)):
                continue
            if any(a - dt.timedelta(minutes=cfg["lead_minutes"]) <= c <= b for a, b in windows):
                continue
            return c
    return None


def reschedule_youtube(sid, reason, now=None):
    """A real YouTube limit stopped the upload of documentary Short `sid`: move its YouTube part to
    the first free time after the limit lifts (rate limit: 15 min; daily API quota: midnight
    Pacific; the channel's own upload limit: 24 h later), keep Instagram/Facebook as they are, log the reason
    in the schedule. Returns the new UTC time."""
    cfg, sc = settings()
    now = now or dt.datetime.now(dt.timezone.utc)
    sched_path = OUT / "schedule.json"
    sched = json.loads(sched_path.read_text()) if sched_path.exists() else []
    from yt.upload import retry_after      # rate limit: minutes; daily quota: after midnight PT;
    after = retry_after(reason, now)        # the channel's own upload limit: 24 h
    taken = [_parse(e["at"]) for e in sched if e.get("id") != sid]
    at = None
    for h in range(0, 48, 6):                       # first free time from the reset on
        at = free_time(after + dt.timedelta(hours=h + 1), sc, cfg, taken, after)
        if at:
            break
    at = at or after
    entry = next((e for e in sched if e.get("id") == sid), None)
    if entry is None:
        raise KeyError(f"{sid} is not in {sched_path.name}")
    entry.setdefault("log", []).append({"at": now.strftime("%Y-%m-%dT%H:%MZ"), "event": "youtube limit",
                                        "reason": reason, "moved_from": entry["at"],
                                        "to": at.strftime("%Y-%m-%dT%H:%M:%SZ")})
    entry["at"], entry["platforms"] = at.strftime("%Y-%m-%dT%H:%M:%SZ"), "youtube"
    sched.sort(key=lambda e: e["at"])
    sched_path.write_text(json.dumps(sched, indent=1) + "\n")
    return at


def postpone(sid, hours=6, reason="documentary not public yet", now=None):
    """Move a documentary Short (all platforms) `hours` later: its film is not public yet."""
    now = now or dt.datetime.now(dt.timezone.utc)
    sched_path = OUT / "schedule.json"
    sched = json.loads(sched_path.read_text()) if sched_path.exists() else []
    entry = next((e for e in sched if e.get("id") == sid), None)
    if entry is None:
        return None
    at = max(_parse(entry["at"]), now) + dt.timedelta(hours=hours)
    entry.setdefault("log", []).append({"at": now.strftime("%Y-%m-%dT%H:%MZ"), "event": "postponed",
                                        "reason": reason, "moved_from": entry["at"],
                                        "to": at.strftime("%Y-%m-%dT%H:%M:%SZ")})
    entry["at"] = at.strftime("%Y-%m-%dT%H:%M:%SZ")
    sched.sort(key=lambda e: e["at"])
    sched_path.write_text(json.dumps(sched, indent=1) + "\n")
    return at


def quota_day(t):
    """YouTube's daily API quota resets at midnight Pacific time (08:00 UTC; 07:00 in summer:
    the earlier hour is used so a count never spills into the wrong day)."""
    return (_parse(t) - dt.timedelta(hours=8)).date()


def youtube_uploads(day, sc, sched, skip_id=None):
    """Planned YouTube uploads on one quota day: regular Shorts, the documentary (uploaded
    documentary_lead_minutes before its release) and documentary Shorts already given YouTube."""
    start = dt.datetime(day.year, day.month, day.day, 8, tzinfo=dt.timezone.utc)
    points, _ = busy_times(sc, start + dt.timedelta(hours=12))
    n = sum(1 for p in points if quota_day(p) == day)
    lead = int(sc.get("documentary_lead_minutes", 240))
    for r in docslots.releases(sc, start - dt.timedelta(days=1), start + dt.timedelta(days=2)):
        n += quota_day(r["at"] - dt.timedelta(minutes=lead)) == day
    n += sum(1 for e in sched if e.get("id") != skip_id and "youtube" in e.get("platforms", "youtube")
             and quota_day(e["at"]) == day)
    return n


def write(doc_id, release, video_id=None, now=None):
    cfg, sc = settings()
    doc = json.loads((DOCS / f"{doc_id}.json").read_text())
    if video_id is None:
        rec = DONE / f"{doc_id}.json"
        if rec.exists():
            video_id = json.loads(rec.read_text()).get("youtube_id")
    plans = plan(doc)
    times = release_times(release, sc, cfg, now)
    folder = OUT / doc_id
    folder.mkdir(parents=True, exist_ok=True)
    sched_path = OUT / "schedule.json"
    sched = json.loads(sched_path.read_text()) if sched_path.exists() else []
    written = []
    for n, (p, at) in enumerate(zip(plans, times), start=1):
        s = to_script(doc, p, n, video_id)
        path = folder / f"{s['id']}.json"
        if (DONE / path.name).exists():
            print(f"[doc-shorts] {s['id']}: already published, kept as is")
            continue
        if path.exists():
            # planned (and maybe rendered) ahead: keep its narration and footage plan, so the checked
            # copy stays valid; only the film's link and the release time are brought up to date
            old = json.loads(path.read_text())
            old["documentary"].update({k: v for k, v in s["documentary"].items() if v is not None})
            s = old
        s["publish_at"] = at.strftime("%Y-%m-%dT%H:%M:%SZ")
        # every documentary Short goes to all three platforms. A real YouTube limit error at upload
        # time moves only its YouTube part (reschedule_youtube); no fixed daily count is assumed
        sched = [e for e in sched if e["id"] != s["id"]]
        plats = "youtube,instagram,facebook"
        s["platforms"] = plats
        path.write_text(json.dumps(s, indent=1, ensure_ascii=False) + "\n")
        sched.append({"id": s["id"], "script": str(path.relative_to(ROOT)), "at": s["publish_at"],
                      "doc": doc_id, "kind": p["kind"], "platforms": plats})
        written.append(s)
        words = sum(nwords(b["text"]) for b in s["beats"])
        print(f"[doc-shorts] {n} {p['kind']:7s} {s['publish_at']}  {words} words  {plats:26s} “{s['title']}”")
    # a film planned again (e.g. a missing fact Short added) numbers its Shorts afresh: a planned
    # script left from the old numbering would repeat a Short, so it is removed unless it was
    # already published or has a stored final copy
    keep = {s["id"] for s in written}
    for f in folder.glob("*.json"):
        if f.stem not in keep and not (DONE / f.name).exists() and not (ROOT / "content/ready" / f.name).exists():
            print(f"[doc-shorts] {f.stem}: replaced by the new plan of this film")
            f.unlink()
            sched = [e for e in sched if e["id"] != f.stem]
    sched.sort(key=lambda e: e["at"])
    sched_path.write_text(json.dumps(sched, indent=1) + "\n")
    return written


def films_in(sc, start, end):
    """[(doc_id, release)] for every documentary release in [start, end): the film named by the
    experiment slot, else the next real film in file order that is not named elsewhere."""
    named = {Path(s["doc"]).stem for s in (sc.get("documentary_experiment") or {}).get("slots", []) if s.get("doc")}
    rest = [f.stem for f in sorted(DOCS.glob("*.json"))
            if f.stem not in named and not (DONE / f.name).exists()
            and json.loads(f.read_text()).get("engine") == "real"]
    out = []
    for r in docslots.releases(sc, start, end):
        if r["doc"]:
            out.append((Path(r["doc"]).stem, r["at"]))
        elif rest:
            out.append((rest.pop(0), r["at"]))
    return out


def _incomplete(doc_id, cfg):
    """A film's Shorts need writing again when fewer than 3 exist, or a planned one (never
    published, no stored final copy) is too short to pass the 18 s minimum. Those are removed
    (script and schedule entry); good scripts are kept by write()."""
    folder = OUT / doc_id
    have = sorted(folder.glob("*.json"))
    bad = [f for f in have if not (DONE / f.name).exists() and not (ROOT / "content/ready" / f.name).exists()
           and sum(nwords(b["text"]) for b in json.loads(f.read_text())["beats"]) < cfg["min_words"] - 10]
    kinds = [f.stem.split("-")[2] if f.stem.count("-") >= 2 else f.stem for f in have]
    if not bad and len(have) >= 3 and len(kinds) == len(set(kinds)):
        return False
    sched_path = OUT / "schedule.json"
    if bad and sched_path.exists():
        gone = {f.stem for f in bad}
        sched = [e for e in json.loads(sched_path.read_text()) if e["id"] not in gone]
        sched_path.write_text(json.dumps(sched, indent=1) + "\n")
    for f in bad:
        print(f"[doc-shorts] {f.stem}: too short to pass review, written again")
        f.unlink()
    return True


def prepare(days=30, now=None):
    """Write the three Shorts of every film released in the next `days` days (scripts only; they are
    published after their film is public, and rendered ahead by yt.prerender)."""
    cfg, sc = settings()
    now = now or dt.datetime.now(dt.timezone.utc)
    n = 0
    for doc_id, rel in films_in(sc, now - dt.timedelta(hours=2), now + dt.timedelta(days=days)):
        if (DONE / f"{doc_id}.json").exists() or (OUT / doc_id).exists() and not _incomplete(doc_id, cfg):
            continue
        print(f"[doc-shorts] {doc_id}: film at {rel:%Y-%m-%d %H:%M} UTC")
        n += len(write(doc_id, rel.strftime("%Y-%m-%dT%H:%M:%SZ"), now=now))
    return n


def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    pr = sub.add_parser("prepare")
    pr.add_argument("--days", type=int, default=30)
    p = sub.add_parser("plan")
    p.add_argument("--doc", required=True)
    p.add_argument("--release", help="documentary release time, UTC ISO (default: now)")
    p.add_argument("--video-id")
    a = ap.parse_args()
    cfg, _ = settings()
    if not cfg.get("enabled", True):
        print("[doc-shorts] disabled in schedule.json")
        return
    if a.cmd == "prepare":
        print(f"[doc-shorts] {prepare(a.days)} documentary Short scripts written")
        return
    rel = a.release or dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    write(a.doc, rel, a.video_id)


if __name__ == "__main__":
    main()
