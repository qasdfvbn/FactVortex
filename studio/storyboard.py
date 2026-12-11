"""Script understanding -> structured, timed storyboard JSON.

For every sentence we extract subjects/animals, anatomy, objects, locations, scientific
concepts, actions, numbers and tone, then choose a visual event that shows *that* sentence.
Events come from the subject's rig library (e.g. the octopus rig can do an x-ray reveal of
its hearts); sentences no rig can show honestly fall back to an illustrated scene
('ai_scene') rendered by the 2.5D image pipeline. Nothing is chosen at random.
"""
import json
import re
from pathlib import Path

LEX = {
    "animals": "octopus jellyfish crow gecko frog axolotl eel chameleon lyrebird shark whale "
               "dolphin otter bee butterfly hummingbird sloth koala elephant goldfish tardigrade "
               "shrimp wombat flamingo fish anglerfish squid owl bat platypus penguin falcon "
               "rat cat starfish",
    "anatomy": "heart hearts gill gills blood brain neuron neurons nervous arm arms tentacle "
               "tentacles bone bones cell cells dna eye eyes skin stomach lungs toe toes feet "
               "muscle nerve nerves optic retina",
    "concepts": "oxygen copper protein hemocyanin hemoglobin iron electricity gravity time "
                "relativity pressure temperature light energy molecule regenerate aging "
                "magnetic photosynthesis evolution",
    "locations": "ocean sea reef deep space planet forest desert antarctica arctic lab cave "
                 "mars venus moon sun earth",
    "actions": "swim swims pump pumps beat beats sends glow climb run freeze regrow spin orbit "
               "transform detect remember mimic grow pulse",
}
TONE = [("hook", r"^(imagine|what if|this|there'?s|you)"), ("surprise", r"even stranger|but|yet|actually"),
        ("payoff", r"practically|so |that means|in other words")]


def _words(s):
    return re.findall(r"[a-z0-9']+", s.lower())


def analyze(sentence):
    w = set(_words(sentence))
    out = {k: sorted(w & set(v.split())) for k, v in LEX.items()}
    out["numbers"] = re.findall(r"\d[\d,\.]*", sentence)
    out["tone"] = next((name for name, rx in TONE if re.search(rx, sentence.lower())), "explain")
    return out


def sentences(text):
    """Sentences; long ones are split at a contrasting clause so each idea gets its shot."""
    out = []
    for p in re.split(r"(?<=[.!?])\s+", text.strip()):
        if len(p.split()) > 10:
            m = re.search(r",\s+(?=(while|whereas|but|so)\b)", p)
            if m:
                out += [p[:m.start() + 1], p[m.end():]]
                continue
        if p:
            out.append(p)
    return out


# ------------------------------------------------------------- rig rules ---
# (event, required words (any), camera, lighting, sfx, labels)
RIGS = {
    "octopus": [
        ("molecule_hemocyanin", {"copper", "protein", "hemocyanin"}, "macro_push", "micro",
         [("whoosh", 0.0, 0.5), ("blip", 0.45, 0.4)], ["Cu", "O2"]),
        ("blood_compare", {"red"}, "static_lockoff", "micro", [("pop", 0.1, 0.4), ("pop", 0.55, 0.4)], ["HUMAN", "OCTOPUS"]),
        ("nerve_network", {"nervous", "neuron", "neurons", "brain", "nerves"}, "slow_orbit", "ocean",
         [("riser", 0.0, 0.35)], ["BRAIN", "NERVE CORD"]),
        ("xray_branchial", {"gills", "gill", "two"}, "dolly_in", "ocean",
         [("impact", 0.0, 0.45), ("heartbeat", 0.2, 0.7)], ["GILL", "BRANCHIAL HEART"]),
        ("xray_systemic", {"third", "body"}, "tilt_follow_flow", "ocean",
         [("heartbeat", 0.0, 0.8)], ["SYSTEMIC HEART"]),
        ("outro_wide", {"alien", "oceans", "ocean"}, "crane_up_pullback", "deep", [("whoosh", 0.1, 0.35)], []),
        ("hook_emerge", {"imagine"}, "dolly_in_establishing", "deep", [("riser", 0.0, 0.4)], []),
        ("hero_hover", {"octopus"}, "tracking_parallax", "ocean", [("blip", 0.1, 0.3)], []),
    ],
}


def choose(rig, sentence, idx, n):
    w = set(_words(sentence))
    rules = RIGS.get(rig, [])
    if idx == 0:
        for r in rules:
            if r[0] == "hook_emerge":
                return r
    if idx == n - 1:
        for r in rules:
            if r[0] == "outro_wide":
                return r
    for r in rules:
        if r[0] in ("hook_emerge", "outro_wide"):
            continue
        if w & r[1]:
            return r
    return ("ai_scene", set(), "ken_burns", "neutral", [], [])


def align(sents, words, duration):
    """Start/end time of each sentence from TTS word timings (character alignment)."""
    def norm(x):
        return "".join(ch for ch in x.lower() if ch.isalnum())
    full, bounds = "", []
    for s in sents:
        bounds.append(len(full))
        full += norm(s)
    offs, cur = [], 0
    for w in words:
        t = norm(w["word"])
        pos = full.find(t, cur) if t else -1
        if pos == -1 or pos - cur > 40:
            pos = cur
        offs.append(pos)
        cur = pos + len(t)
    starts = []
    for k, b in enumerate(bounds):
        i = next((i for i, o in enumerate(offs) if o >= b), len(words) - 1)
        starts.append(0.0 if k == 0 else words[i]["start"] - 0.15)
    ends = starts[1:] + [duration + 0.8]
    return list(zip(starts, ends))


def build(script, words, duration, rig=None):
    text = script.get("narration") or " ".join(b["text"] for b in script["beats"])
    sents = sentences(text)
    rig = rig or script.get("rig")
    timing = align(sents, words, duration)
    shots, prev = [], None
    for i, (s, (a, b)) in enumerate(zip(sents, timing)):
        if prev and s.lower().startswith("follow"):  # CTA: extend the closing shot
            prev["end"] = round(b, 3)
            prev["narration"] += " " + s
            continue
        n_eff = len(sents) - (1 if sents[-1].lower().startswith("follow") else 0)
        ev, _, cam, light, sfx, labels = choose(rig, s, i, n_eff)
        if prev and prev["event"] == ev and ev == "hero_hover":  # avoid repeating a shot
            ev = "xray_branchial" if "heart" in s.lower() else ev
        shot = {"index": i, "start": round(a, 3), "end": round(b, 3), "narration": s,
                "entities": analyze(s), "event": ev, "camera": cam, "lighting": light,
                "subject": rig, "subject_motion": MOTION.get(ev, "idle"),
                "sfx": [{"name": n, "at": round(a + o * (b - a), 3), "vol": v} for n, o, v in sfx],
                "labels": labels, "transition_in": "cut" if i == 0 else TRANS.get(ev, "match_move"),
                "continuity": f"{rig}: same colours, proportions and environment as previous shot" if rig else ""}
        shots.append(shot)
        prev = shot
    return {"id": script["id"], "title": script.get("title"), "duration": round(duration, 3),
            "subject": rig, "shots": shots}


MOTION = {
    "hook_emerge": "jet-propulsion swim toward camera; mantle contracts, arms stream behind",
    "hero_hover": "settles into hover; 8 arms wave independently; eyes blink and track camera",
    "xray_branchial": "skin turns translucent; gills and two branchial hearts beat; blood flows to gills",
    "xray_systemic": "systemic heart contracts; blue blood flows through the aorta into the arms",
    "blood_compare": "two blood droplets appear: red (iron) vs blue (copper)",
    "molecule_hemocyanin": "zoom to hemocyanin; O2 binds between two copper ions; colour turns blue",
    "nerve_network": "nerve cords light up along all arms; one arm reaches with IK independently",
    "outro_wide": "returns to full colour and swims away into the deep",
}
TRANS = {"blood_compare": "macro_zoom", "molecule_hemocyanin": "match_scale", "nerve_network": "macro_return",
         "outro_wide": "match_move"}


def save(sb, path: Path):
    path.write_text(json.dumps(sb, indent=1, ensure_ascii=False))
    return path


def shot_groups(specs):
    """Specs with "join": true share the previous spec's sentence (its time is split)."""
    groups = []
    for spec in specs:
        if spec.get("join") and groups:
            groups[-1].append(spec)
        else:
            groups.append([spec])
    return groups


def build_kit(script, words, duration):
    """Kit scripts carry authored shots per narration sentence (the CTA extends the last).
    Timing still comes from the voice; sound effects follow the cuts and callouts."""
    sents = sentences(script["narration"])
    timing = align(sents, words, duration)
    groups = shot_groups(script["shots"])
    n_need = len([s for s in sents if not s.lower().startswith("follow")])
    if len(groups) != n_need:
        raise ValueError(f"{script['id']}: {len(groups)} shot groups for {n_need} sentences: {sents}")
    shots = []
    for i, (s, (a, b)) in enumerate(zip(sents, timing)):
        if shots and (s.lower().startswith("follow") or i >= len(groups)):
            shots[-1]["end"] = round(b, 3)
            shots[-1]["narration"] += " " + s
            continue
        g = groups[i]
        for j, spec in enumerate(g):
            sa, sb = a + (b - a) * j / len(g), a + (b - a) * (j + 1) / len(g)
            k = len(shots)
            sfx = [] if k == 0 else [("whoosh", sa - 0.1, 0.22)]
            if k == 0:
                sfx.append(("riser", 0.0, 0.3))
            if spec.get("callout"):
                sfx.append(("pop", sa + 0.15, 0.3))
            for name, frac, vol in spec.get("sfx", []):
                sfx.append((name, sa + frac * (sb - sa), vol))
            shots.append({"index": k, "start": round(sa, 3), "end": round(sb, 3), "narration": s if j == 0 else "",
                          "entities": analyze(s), "event": spec["scene"], "camera": spec.get("cam", "push"),
                          "lighting": spec.get("grade", "neutral"), "transition_in": "cut" if k == 0 else spec.get("tr", "dissolve"),
                          "spec": spec, "sfx": [{"name": n, "at": round(max(0, at), 3), "vol": v} for n, at, v in sfx]})
    return {"id": script["id"], "title": script.get("title"), "duration": round(duration, 3),
            "subject": "kit", "shots": shots}
