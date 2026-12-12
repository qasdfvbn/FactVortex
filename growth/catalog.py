"""Channel identity: the 14 content categories, keywords that map news/trends to them, and the
kit scene domains each can be animated with (visual potential)."""

CATEGORIES = {
    "strange_science": {"name": "Strange Science Facts", "kw": ["strange", "weird", "bizarre", "physics", "chemistry", "scientists"], "visual": ["micro", "graphics", "things"]},
    "animals": {"name": "Amazing Animals", "kw": ["animal", "species", "bird", "insect", "mammal", "reptile", "frog", "spider", "bee", "ant", "wolf", "elephant", "crow", "lizard"], "visual": ["animals", "nature"]},
    "space": {"name": "Space Mysteries", "kw": ["nasa", "planet", "star", "galaxy", "black hole", "asteroid", "comet", "moon", "mars", "jupiter", "saturn", "telescope", "webb", "nebula", "universe", "cosmic"], "visual": ["space"]},
    "human_body": {"name": "Human Body", "kw": ["body", "heart", "blood", "cell", "bone", "skin", "gut", "immune", "dna", "muscle", "sleep"], "visual": ["micro", "animals"]},
    "ocean": {"name": "Ocean Mysteries", "kw": ["ocean", "oceanic", "trench", "sea", "deep-sea", "whale", "shark", "octopus", "squid", "coral", "reef", "jellyfish", "marine"], "visual": ["sea"]},
    "psychology": {"name": "Psychology", "kw": ["psychology", "behavior", "behaviour", "memory", "emotion", "habit", "bias"], "visual": ["graphics", "animals"]},
    "brain": {"name": "Brain Facts", "kw": ["brain", "neuron", "neuro*", "dream", "consciousness"], "visual": ["micro", "graphics"]},
    "history": {"name": "Weird History", "kw": ["history", "ancient", "medieval", "empire", "pharaoh", "roman", "viking", "war"], "visual": ["history", "graphics"]},
    "technology": {"name": "Technology", "kw": ["robot", "artificial intelligence", "AI", "computer", "chip", "quantum", "battery", "engineer", "invention"], "visual": ["graphics", "things"]},
    "ancient": {"name": "Ancient Discoveries", "kw": ["archaeolog*", "fossil", "tomb", "excavat*", "dinosaur", "prehistor*", "neanderthal"], "visual": ["history", "graphics"]},
    "extreme_nature": {"name": "Extreme Nature", "kw": ["volcano", "earthquake", "lightning", "storm", "hurricane", "glacier", "desert", "tornado", "everest"], "visual": ["nature", "earth"]},
    "mysteries": {"name": "Scientific Mysteries", "kw": ["mystery", "unexplained", "unknown", "puzzle", "discover"], "visual": ["space", "sea", "graphics"]},
    "survival": {"name": "Incredible Survival Abilities", "kw": ["surviv*", "extreme", "toughest", "resilien*", "hibernat*", "regenerat*"], "visual": ["micro", "animals", "sea"]},
    "never_knew": {"name": "Things You Never Knew", "kw": ["everyday", "food", "household", "you never"], "visual": ["things", "graphics"]},
}

# Content series (Phase 4 gives each its own look); listed here so ideas can be tagged.
SERIES = {
    "animals": "Animals That Break the Rules", "space": "Space Facts That Sound Fake",
    "human_body": "Secrets of the Human Body", "ocean": "Creatures of the Deep Ocean",
    "strange_science": "Science Facts You Were Never Taught", "survival": "Impossible Survival",
    "mysteries": "Mysteries Scientists Are Still Solving", "extreme_nature": "Strange Things About Planet Earth",
}

# Domains we accept as sources for verification (official, academic, museum, encyclopedic).
RELIABLE = ("nasa.gov", "noaa.gov", "nih.gov", "usgs.gov", "esa.int", "si.edu", "smithsonianmag.com",
            "nature.com", "science.org", "nhm.ac.uk", "britannica.com", "nationalgeographic.com",
            "amnh.org", "nps.gov", "who.int", "cdc.gov", "nasa.gov", "pnas.org", "cell.com",
            "royalsocietypublishing.org", "wikipedia.org")


import re as _re

_PAT = {}


def _pattern(kw):
    if kw not in _PAT:
        if kw.endswith("*"):
            _PAT[kw] = _re.compile(r"\b" + _re.escape(kw[:-1]) + r"\w*", _re.I)
        elif kw.isupper():   # acronyms are case-sensitive (AI, DNA ...)
            _PAT[kw] = _re.compile(r"\b" + kw + r"\b")
        else:                # whole word, plural allowed: 'ant' never matches 'Anthony'
            _PAT[kw] = _re.compile(r"\b" + _re.escape(kw) + r"(?:s|es)?\b", _re.I)
    return _PAT[kw]


NOT_SCIENCE = _re.compile(r"\b(film|movie|series|season|episode|album|song|singer|rapper|actor|actress|"
                          r"footballer|cricketer|player|boxer|wrestler|politician|election|awards?|band|"
                          r"television|tv|murder|killing|shooting|businessman|investor|company|video game|"
                          r"franchise|sitcom|reality|celebrity|musician|comedian|footballer)\b", _re.I)


def classify(text):
    scores = {k: sum(len(_pattern(w).findall(text)) for w in v["kw"]) for k, v in CATEGORIES.items()}
    best = max(scores, key=scores.get)
    return best if scores[best] else None
