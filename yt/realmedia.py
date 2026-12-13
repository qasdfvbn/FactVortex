"""Real photographs for a Short, free and properly licensed.

Sources (no API key, no cost):
  * NASA Image and Video Library (images-api.nasa.gov): NASA media is generally not
    copyrighted; the credit line given by NASA is kept.
  * Wikimedia Commons: only Public domain, CC0 and CC BY (no ShareAlike, no NC/ND), so the
    finished video carries no share-alike obligation. Author + licence go in the description.

Queries come from content/media_plan.json (hand-written per Short, one per shot), so the
pictures match the subject instead of guessing from generic keywords. A beat with many words
gets two shots, which gives the 2-3 s cut rhythm of real footage-based Shorts.
"""
import html
import json
import re
import time
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PLAN = ROOT / "content" / "media_plan.json"
UA = "FactVortex/1.0 (https://github.com/qasdfvbn/FactVortex; educational science shorts)"
COMMONS = "https://commons.wikimedia.org/w/api.php"
NASA = "https://images-api.nasa.gov/search"

OK_LICENSE = re.compile(r"^(public domain|pd[\s-]|pd$|cc0|cc[\s-]by[\s-]\d|cc[\s-]by \d|attribution$)", re.I)
BAD_LICENSE = re.compile(r"\b(sa|nc|nd|share ?alike|gfdl)\b", re.I)
# museum specimen photos: a catalogue number "(AM MA120955-1)" or a taxonomic authority "(Linnaeus, 1758)"
SPECIMEN = re.compile(r"\((?:AM|NHM|NHMUK|USNM|MCZ|FMNH|ROM|NMNH|MNHN|ZMB|RMNH|MVZ|CAS|LACM|YPM|AMNH)[ _:-]?[A-Z]*[ _:-]?\d+|"
                      r"\([A-Z][a-zé]+(?: (?:&|and|et) [A-Z][a-z]+)?,? 1[789]\d\d\)")
BAD_TITLE = re.compile(r"\b(maps?|diagrams?|charts?|graphs?|logos?|drawings?|illustrations?|sketch(es)?|stamps?|"
                       r"coins?|posters?|paintings?|engravings?|plates?|svg|icons?|screenshots?|text|scheme|"
                       r"schema|labels?|labell?ed|annotated|infographics?|cartoons?|clipart|book|page|"
                       r"lithograph|watercolou?r|art|museum|specimen|preserved|stuffed|taxidermy|"
                       r"figure|fig|panel|poster|slide|rambles|naturalist|journal|magazine|radar|false[- ]colou?r|"
                       r"topograph\w*|elevation|altimetr\w*|anaglyph|3-?d|stereo|mola|shaded relief|"
                       r"patient|ct|mri|scan|radiograph|surgery|autopsy|cadaver|vat|preservative|corpse|"
                       r"infographic|comparison|artist'?s? (concept|impression|rendering)|illustration|"
                       r"statues?|sculptures?|monument|bronze|skull|skeleton|hunter|trophy|zdf|terra x|still from|"
                       r"etching|woodcut|vintage|antique print|postcard|stamp)\b|10\.\d{4}", re.I)
BAD_CATS = re.compile(r"(Terra X|ZDF|Statues|Sculptures|Hunting trophies|Biodiversity Heritage Library|illustrations?\b|figures?\b|diagrams?\b|maps?\b|scans?\b|"
                      r"books?\b|plates?\b|drawings?\b|paintings?\b|text\b|Frontiers|PLOS|journal|taxidermy|specimens)", re.I)
EVENT = re.compile(r"\b(panel|ceremony|briefing|press conference|award|employees|memorial|reception|visit(s|ed)?|"
                   r"meeting|speaks|speech|lecture|exhibit|audience|students|workshop|mockup|model of)\b", re.I)
ZOO = re.compile(r"(\bzoos?\b|zoolog|tierpark|tiergarten|dierenpark|captiv|enclosure|safari park|wildlife park|"
                 r"\bpark zoo|menagerie|circus|sea ?world|marineland|loro parque|aquarium|oceanarium|burning man|shark island|"
                 r"harbou?r|iziko|jaws of|fisherm[ae]n|fishing|caught|\bcatch\b|market|dried|wind ?surf\w*|surf(er|ing)|"
                 r"kite|tourists?|sanctuary|rehabilitat|working with wildlife|breeding cent|wildlife cent|\bpet\b|disney|animal kingdom|feeding the|hand[- ]?fed|petting|"
                 r"\bstreets?\b|\bst\b|avenue|avenida|\broads?\b|highway|\bcity\b|downtown|traffic|scooter|\bcars?\b|"
                 r"\bbus\b|building|zebra crossings?|pedestrian|market|statues?|sculptures?|monuments?)", re.I)
NEGATIVE = {"lion": re.compile(r"sea ?lions?|lionfish|lion'?s mane|ant ?lion|lion dance|lion statue|tiger|lynx|lemur|puma|cougar", re.I),
            "dog": re.compile(r"\brose\b|flower|blossom|petal|shrub|domestic|\bpet\b|puppy|leash", re.I),
            "acacia": re.compile(r"flower|blossom|bloom|honey", re.I),
            "hyena": re.compile(r"tiger|lynx|lemur|striped hyena", re.I),
            "cheetah": re.compile(r"\bcar\b|aircraft|robot|tiger|lynx", re.I),
            "crocodile": re.compile(r"monitor|varanus|caiman|alligator", re.I),
            "leopard": re.compile(r"snow leopard|leopard seal|leopard gecko|clouded leopard|leopard shark|leopard (slug|frog|butterfly|moth|tortoise|cat)|\bslug\b|butterfly|\bfrog\b|tiger|lynx|lemur|tank|leopard [12]|panzer|bundeswehr", re.I),
            "buffalo": re.compile(r"buffalo,? (new york|ny)|bills|downtown|street|city|university|bison", re.I),
            "impala": re.compile(r"chevrolet|chevy|\bcar\b|impala hotel", re.I),
            "jaguar": re.compile(r"\bcar\b|\bxj|\bf-type|jaguar cars", re.I),
            "bee": re.compile(r"bee-?eaters?|beetles?|\bbeef\b", re.I),
            "penguin": re.compile(r"king penguin|angelfish|emperor fish", re.I)}
STOP = {"from", "with", "space", "nasa", "photo", "close", "view", "the", "and", "flight", "portrait"}


SUBJ_STOP = STOP | {"great", "african", "nile", "spotted", "male", "female", "adult", "wild", "young", "baby",
                    "video", "giant", "common", "black", "white", "golden", "little", "big", "mount"}


def relevant(query, *texts, strict=False) -> bool:
    """The query's subject word (its first meaningful word) appears in the title/description/
    categories, plus at least one other meaningful word if strict (videos)."""
    hay = " ".join(t or "" for t in texts).lower()
    squash = re.sub(r"[^a-z0-9]", "", hay)
    words = [w for w in re.findall(r"[a-z0-9]+", query.lower()) if len(w) > 2]
    toks = [w for w in words if len(w) > 3 and w not in STOP]
    subj = next((w for w in words if w not in SUBJ_STOP and len(w) > 2), None)
    def has(w):
        stems = {w, w[:-1] if w.endswith("s") else w, w[:-2] if w.endswith("es") else w}
        return any(x in hay or x in squash for x in stems)
    if subj and not has(subj):
        return False
    if strict and len(toks) > 1 and sum(has(w) for w in toks) < 2:
        return False
    return not toks or any(has(w) for w in toks)
MIN_SIDE = 1000          # shorter side, px
SHOTS_LONG_BEAT = 12     # words: beats at least this long get two shots


def _get(url, tries=4):
    for k in range(tries):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA, "Api-User-Agent": UA})
            with urllib.request.urlopen(req, timeout=60) as r:
                return r.read()
        except Exception as exc:
            code = getattr(exc, "code", None)
            print(f"[media] {urllib.parse.urlsplit(url).netloc} attempt {k + 1}: {exc.__class__.__name__} {code or ''}")
            if code in (400, 403, 404):
                return None
            time.sleep(3 * (k + 1) * (4 if code == 429 else 1))
    return None


def _clean(s, n=80):
    s = re.sub(r"<[^>]+>", "", html.unescape(s or "")).strip()
    s = re.sub(r"\s+", " ", s)
    return s[:n]


def license_ok(short: str) -> bool:
    s = (short or "").strip()
    return bool(OK_LICENSE.search(s)) and not BAD_LICENSE.search(s.replace("CC BY", "").replace("cc-by", ""))


def commons(query, limit=25, landscape=False, video=False):
    """Candidate photos (or videos) for a query, best-ranked first, already licence/size filtered."""
    params = {"action": "query", "format": "json", "generator": "search", "gsrnamespace": 6,
              "gsrsearch": f"{query} filetype:{'video' if video else 'bitmap'}", "gsrlimit": limit, "prop": "imageinfo",
              "iiprop": "url|size|mime|extmetadata",
              "iiextmetadatafilter": "LicenseShortName|Artist|Credit|LicenseUrl|Categories"}
    if not video:
        params["iiurlwidth" if landscape else "iiurlheight"] = 2560 if landscape else 2400
    if landscape and not video:
        params["iiprop"] += "|commonmetadata"   # camera EXIF: documentaries use real photographs only
    raw = _get(COMMONS + "?" + urllib.parse.urlencode(params))
    time.sleep(1)  # polite: one request a second
    if not raw:
        return []
    pages = (json.loads(raw).get("query") or {}).get("pages") or {}
    out = []
    for p in sorted(pages.values(), key=lambda p: p.get("index", 99)):
        ii = (p.get("imageinfo") or [{}])[0]
        md = ii.get("extmetadata") or {}
        lic = (md.get("LicenseShortName") or {}).get("value", "")
        title = p.get("title", "")
        cats = (md.get("Categories") or {}).get("value", "")
        w, h = ii.get("width", 0), ii.get("height", 0)
        if video:
            if not str(ii.get("mime", "")).startswith(("video/", "application/ogg")) or h < 700 or ii.get("size", 0) > 300e6:
                continue
        elif ii.get("mime") != "image/jpeg" or min(w, h) < MIN_SIDE:
            continue
        elif landscape and (w < 1600 or w / max(1, h) < 1.2 and w < 2400):
            continue
        if not license_ok(lic) or BAD_TITLE.search(title) or BAD_CATS.search(cats) or SPECIMEN.search(title):
            continue
        if not relevant(query, title, cats, strict=video):
            continue
        if landscape and not video:
            cm = {m.get("name"): m.get("value") for m in (ii.get("commonmetadata") or []) if isinstance(m, dict)}
            if not (cm.get("Make") or cm.get("Model")):
                continue
        if any(k in query.lower() and rx.search(title) and not rx.search(query) for k, rx in NEGATIVE.items()):
            continue
        if landscape and ZOO.search(title + " " + cats):   # documentaries: wild animals only
            continue
        if SHOW.search(title + " " + cats):                 # no marine-park shows anywhere
            continue
        if not species_ok(query, title + " " + cats):
            continue
        if video and landscape and w / max(1, h) < 1.3:
            continue
        if video and re.search(r"\b(animation|animated|visuali[sz]ation|simulation|rendering|render|concept|cgi|"
                               r"artist|illustration|model|3d|blender|game|gameplay|timelapse of map|tutorial)\b",
                               title + " " + cats, re.I):
            continue
        url = ii.get("thumburl") or ii["url"]
        if video:   # Commons' own transcode (smaller, plays everywhere); the original is the fallback
            name = ii["url"].rsplit("/", 1)[-1]
            url = (ii["url"].replace("/wikipedia/commons/", "/wikipedia/commons/transcoded/", 1)
                   + f"/{name}.{'1080p' if h >= 1080 else '720p'}.vp9.webm")
        out.append({"url": url, "orig": ii["url"] if video else None, "page": ii.get("descriptionurl", ""),
                    "kind": "video" if video else "photo",
                    "title": title.replace("File:", ""), "author": _clean((md.get("Artist") or {}).get("value")) or "unknown",
                    "license": lic, "source": "Wikimedia Commons"})
    return out


def nasa(query, limit=12, video=False):
    raw = _get(NASA + "?" + urllib.parse.urlencode({"q": query, "media_type": "video" if video else "image",
                                                    "page_size": limit}))
    if not raw:
        return []
    out = []
    for it in (json.loads(raw).get("collection") or {}).get("items", [])[:limit]:
        d = (it.get("data") or [{}])[0]
        title, desc = d.get("title", ""), d.get("description", "")
        if BAD_TITLE.search(title):
            continue
        if video and re.search(r"\b(animation|animated|visuali[sz]ation|simulation|rendering|concept|cgi|"
                               r"briefing|conference|interview|talk|update|explained|hangout|webinar)\b",
                               title + " " + desc[:300], re.I):
            continue
        if re.match(r"^(KSC|JSC|GRC|HQ|AFRC|LRC|LaRC|MSFC|ARC|GSFC|JPL|S\d{2})[-_ ]?\d{2,}", title) or EVENT.search(title + " " + desc[:400]):
            continue
        if not relevant(query, title, desc, " ".join(d.get("keywords") or [])):
            continue
        man = _get(it.get("href", ""))
        if not man:
            continue
        files = json.loads(man)
        if video:
            pick = next((f for f in files if f.endswith("~large.mp4")), None) or next((f for f in files if f.endswith("~orig.mp4")), None)
        else:
            pick = next((f for f in files if f.endswith("~large.jpg")), None) or next((f for f in files if f.endswith("~orig.jpg")), None)
        if not pick:
            continue
        credit = d.get("secondary_creator") or d.get("photographer") or ("NASA" + (f"/{d['center']}" if d.get("center") else ""))
        out.append({"url": pick.replace("http://", "https://"), "page": f"https://images.nasa.gov/details/{d.get('nasa_id', '')}",
                    "title": _clean(d.get("title"), 90), "author": _clean(credit), "license": "NASA media (public domain)",
                    "source": "NASA", "kind": "video" if video else "photo"})
    return out


def pexels(query, limit=15):
    """Pexels stock video (free licence, no attribution required; credited anyway). Needs the
    optional PEXELS_API_KEY secret; without it this source is simply skipped."""
    import os
    key = os.environ.get("PEXELS_API_KEY")
    if not key:
        return []
    url = "https://api.pexels.com/videos/search?" + urllib.parse.urlencode(
        {"query": query, "orientation": "landscape", "size": "large", "per_page": limit})
    try:
        req = urllib.request.Request(url, headers={"Authorization": key, "User-Agent": UA})
        with urllib.request.urlopen(req, timeout=60) as r:
            data = json.loads(r.read())
    except Exception as exc:
        print(f"[media] pexels: {exc.__class__.__name__} {getattr(exc, 'code', '')}")
        return []
    out = []
    for v in data.get("videos", []):
        files = [f for f in v.get("video_files", []) if f.get("file_type") == "video/mp4" and (f.get("height") or 0) >= 1080]
        if not files or v.get("duration", 0) < 4:
            continue
        f = min(files, key=lambda f: abs((f.get("width") or 0) - 1920))
        who = (v.get("user") or {}).get("name", "Pexels")
        out.append({"url": f["link"], "page": v.get("url", ""), "title": query, "author": _clean(who),
                    "license": "Pexels licence", "source": "Pexels", "kind": "video"})
    return out


# ------------------------------------------------------------------ Pixabay ---
PIXABAY = "https://pixabay.com/api/videos/"
CACHE = ROOT / ".cache" / "pixabay"          # search results kept 24 h (Pixabay API rule)
BAD_TAGS = re.compile(r"\b(animation|animated|cartoon|anime|3d|render(ing)?|cgi|ai|ai[- ]generated|generated|"
                      r"artificial intelligence|midjourney|stable diffusion|illustration|motion graphics?|"
                      r"loop(able)?|vj|abstract|background|particles?|fractal|digital|virtual|game|toy|plush|"
                      r"zoo|captivity|captive|falconry|enclosure|cage|aquarium|exhibit|visitors?|hoop|training|tricks?|"
                      r"performance|show|dolphinarium|marine park|sea ?world|pool|fishing|fisherm[ae]n|caught|angling|"
                      r"surf(er|ing)|wind ?surf\w*|kite ?surf\w*|tourists?|circus|statue|sculpture|drawing|painting|"
                      r"food|seafood|cooking|cooked|kitchen|chef|recipe|ingredients?|grill(ed|ing)?|barbecue|bbq|skewers?|"
                      r"fried|boiling|saucepan|cutting board|knife|sashimi|sushi|dish|meal|cuisine|restaurant|pickled|"
                      r"rollmop|canned|fillet|frozen food|soap bubbles?|bird feeder|birdseed)\b", re.I)
LATIN = {"panthera leo": "lion", "acinonyx jubatus": "cheetah", "panthera pardus": "leopard",
         "crocuta crocuta": "hyena", "lycaon pictus": "african wild dog", "crocodylus niloticus": "crocodile",
         "syncerus caffer": "buffalo", "orcinus orca": "orca", "carcharodon carcharias": "white shark",
         "hydrurga leptonyx": "leopard seal", "physeter macrocephalus": "sperm whale",
         "megaptera novaeangliae": "humpback whale", "sphyrna": "hammerhead shark", "galeocerdo cuvier": "tiger shark",
         "falco peregrinus": "peregrine falcon", "tursiops truncatus": "bottlenose dolphin", "aurelia aurita": "jellyfish",
         "ambystoma mexicanum": "axolotl", "apis mellifera": "bee", "bubo bubo": "owl", "tyto alba": "barn owl",
         "aptenodytes forsteri": "emperor penguin", "ornithorhynchus anatinus": "platypus", "corvus": "crow",
         "furcifer pardalis": "chameleon", "rattus norvegicus": "rat", "felis catus": "cat"}
PLACES = re.compile(r"\b(serengeti|masai|maasai|mara|kruger|botswana|namibia|ngorongoro|kenya|tanzania|"
                    r"guadalupe|bahamas|galapagos|cocos|alaska|dominica|norway|antarctica|uganda|zambia)\b", re.I)
GENERIC = {"underwater", "flying", "flight", "hunting", "swimming", "close", "closeup", "macro", "ocean", "sea",
           "water", "aerial", "slow", "motion", "pride", "herd", "pack", "pod", "school", "group", "family", "cub",
           "cubs", "baby", "mother", "calf", "running", "eating", "drinking", "sleeping", "walking", "attack", "chase",
           "portrait", "face", "eye", "eyes", "head", "tail", "wings", "nest", "savanna", "grass", "river", "wild",
           "wildlife", "nature", "landscape", "sunset", "night", "jumping", "breaching", "feeding", "dive", "diving",
           "colony", "teeth", "jaws", "snow", "ice", "forest", "reef", "kill", "prey", "anatum", "chick", "chicks",
           "glowing", "glow", "dancing", "dance", "flowers", "flower", "hive", "honeycomb", "skin", "fin", "fins"}
TANK_OK = {"jellyfish", "fish", "octopus", "coral", "seahorse", "shrimp", "squid", "anemone", "starfish", "eel", "axolotl"}
_last_call = [0.0]
_warned = [False]


def _pixabay_query(term):
    t = term.lower()
    for k, v in LATIN.items():
        t = t.replace(k, v)
    t = PLACES.sub(" ", t)
    return re.sub(r"\s+", " ", re.sub(r"[^a-z0-9' ]", " ", t)).strip()


def _pixabay_search(q, portrait=False):
    import hashlib
    import os
    key = os.environ.get("PIXABAY_API_KEY", "").strip()
    if not key or not q:
        if not _warned[0]:
            print("[media] pixabay: PIXABAY_API_KEY not set, skipping real video")
            _warned[0] = True
        return []
    CACHE.mkdir(parents=True, exist_ok=True)
    cf = CACHE / (hashlib.sha1(f"{q}|{portrait}".encode()).hexdigest() + ".json")
    if cf.exists() and time.time() - cf.stat().st_mtime < 24 * 3600:
        return json.loads(cf.read_text())
    wait = 0.7 - (time.time() - _last_call[0])      # <= 100 requests a minute
    if wait > 0:
        time.sleep(wait)
    params = {"key": key, "q": q[:100], "video_type": "film", "safesearch": "true", "per_page": 30,
              "order": "popular", "min_width": 1280}
    hits = []
    for k in range(3):
        _last_call[0] = time.time()
        try:
            req = urllib.request.Request(PIXABAY + "?" + urllib.parse.urlencode(params), headers={"User-Agent": UA})
            with urllib.request.urlopen(req, timeout=60) as r:
                body = json.loads(r.read())
            hits = body.get("hits", [])
            print(f"[media] pixabay '{q}': {len(hits)} hits (of {body.get('totalHits', 0)})")
            break
        except Exception as exc:   # never print the URL: it carries the key
            code = getattr(exc, "code", None)
            print(f"[media] pixabay attempt {k + 1}: {exc.__class__.__name__} {code or ''}")
            if code in (400, 401, 403):
                return []
            time.sleep(10 * (k + 1) if code == 429 else 3)
    cf.write_text(json.dumps(hits))
    return hits


PARTS = {"feet", "foot", "tube", "toe", "toes", "pads", "claw", "claws", "beak", "bill", "leg", "legs", "neck", "nose",
         "mouth", "gills", "gill", "shell", "scales", "feathers", "feather", "fur", "paw", "paws", "horn", "horns",
         "tusk", "tusks", "tongue", "teeth", "tooth", "jaw", "whiskers", "spines", "tentacles", "suckers", "body",
         "tide", "pool", "pools", "rock", "rocks", "shore", "beach", "coast", "sand", "seabed", "bottom", "surface",
         "flow", "eruption", "comb", "grove", "crater", "field", "plains", "close", "up", "timelapse", "time", "lapse", "footage", "shot", "view", "4k", "hd"}


ANIMALS = set("""owl owls falcon falcons hawk eagle eagles kestrel tern terns gull gulls albatross penguin penguins
flamingo flamingos hummingbird hummingbirds crow crows raven parrot parrots heron ostrich emu cassowary pigeon
duck grebe lyrebird woodpecker vulture shark sharks whale whales dolphin dolphins orca orcas seal seals sealion
walrus otter otters turtle turtles tortoise crocodile crocodiles alligator lizard gecko chameleon iguana snake
python cobra frog frogs toad axolotl salamander newt fish starfish seastar jellyfish octopus squid cuttlefish crab
lobster shrimp krill coral urchin ray manta eel seahorse lion lions lioness tiger leopard cheetah jaguar puma
lynx hyena hyenas dog dogs wolf wolves fox elephant elephants giraffe giraffes zebra zebras hippo hippopotamus
rhino rhinoceros buffalo wildebeest gazelle antelope impala deer moose bear bears panda koala kangaroo wombat
sloth sloths monkey gorilla chimpanzee orangutan bat bats rat rats mouse squirrel beaver platypus camel horse
butterfly butterflies moth bee bees wasp ant ants beetle spider tardigrade worm snail""".split())


def _subject_core(words):
    """(subject word, words that must all be in the tags).

    When the query names an animal, the animal is the subject: "great horned owl" -> owl (not
    "horned": no horned rhinos, poppies or grebes); the naming word right before it is kept for
    species precision ("horned owl", "emperor penguin", but just "elephant" for "african elephant").
    Otherwise the first meaningful word is the subject, with the second for precision."""
    joined = " ".join(words)
    for key, val in SPECIES.items():      # compound names: "tiger shark", "leopard seal", "white shark"
        if re.search(rf"\b{re.escape(key)}s?\b", joined):
            vw = val.split()
            return vw[-1], [w for w in vw if w not in ("african", "great", "common")] or vw[-1:]
    for k, w in enumerate(words):
        if w in ANIMALS:
            core = [w]
            prev = words[k - 1] if k else ""
            if prev and prev not in STOP and prev not in SUBJ_STOP and prev not in GENERIC and len(prev) > 2:
                core = [prev, w]
            return w, core
    subj = next((w for w in words if w not in SUBJ_STOP and len(w) > 2), words[0] if words else "")
    # species precision: "emperor penguin" needs both words (no king penguins, no emperor angelfish),
    # "peregrine falcon" both (no kestrels or eagles); "jellyfish underwater" just the animal
    core = [w for w in words if w not in STOP and len(w) > 2][:2]
    if len(core) == 2 and core[1] in GENERIC:
        core = core[:1]
    return subj, core


SPECIES = {"great white shark": "white shark", "white shark": "white shark", "tiger shark": "tiger shark",
           "hammerhead": "hammerhead shark", "whale shark": "whale shark", "humpback": "humpback whale",
           "sperm whale": "sperm whale", "blue whale": "blue whale", "killer whale": "orca", "leopard seal": "leopard seal",
           "elephant seal": "elephant seal", "fur seal": "fur seal", "emperor penguin": "emperor penguin",
           "king penguin": "king penguin", "peregrine": "peregrine falcon", "bottlenose": "bottlenose dolphin",
           "wild dog": "african wild dog", "painted dog": "african wild dog", "snow leopard": "snow leopard",
           "polar bear": "polar bear", "brown bear": "brown bear", "grizzly": "grizzly bear", "giant squid": "giant squid",
           "manta": "manta ray", "sea otter": "sea otter", "sea turtle": "sea turtle", "green turtle": "sea turtle",
           "sea star": "starfish", "seastar": "starfish", "bubble net": "humpback whale", "sea lion": "sea lion",
           "water bear": "tardigrade", "reef shark": "reef shark", "blue shark": "blue shark",
           "whitetip": "whitetip shark", "lemon shark": "lemon shark", "bull shark": "bull shark",
           "electric eel": "electric eel", "mantis shrimp": "mantis shrimp", "pistol shrimp": "pistol shrimp"}


SHOW = re.compile(r"sea ?world|marineland|loro parque|dolphinarium|circus|\bshow\b", re.I)


def species_ok(query, hay):
    """A two-word species ("tiger shark", "white shark", "emperor penguin") must be named as such
    (or by its scientific name): no sand tiger shark for a great white, no reef shark at Tiger Beach."""
    sp = subject_of(query)
    if " " not in sp:
        return True
    h = hay.lower()
    if sp in h or sp.replace(" ", "") in h.replace(" ", ""):
        return True
    return any(k in h for k, v in LATIN.items() if v == sp)


def subject_of(term):
    """The animal/subject a query is about ("lions feeding" -> "lions", "Lycaon pictus pack" ->
    "african wild dog"): shots fall back to other real clips of the same subject before a photo."""
    t = term.lower()
    for k, v in SPECIES.items():          # a two-word species keeps both words (no tiger shark for a white shark)
        if k in t:
            return v
    for k, v in LATIN.items():            # a scientific name means exactly that species
        if k in t:
            return v
    subj, _ = _subject_core(_pixabay_query(term).split())
    return subj


def checkable_subject(query):
    """The animal a shot must visibly show (for the frame check), or None for non-animal subjects."""
    if query.startswith("nasa:"):
        return None
    sp = subject_of(query)
    last = sp.split()[-1] if sp else ""
    if sp in SPECIES.values() or last in ANIMALS:
        return sp[:-1] if sp.endswith("s") and sp[:-1] in ANIMALS else sp
    return None


def blocked_clips():
    """Clip ids rejected after a visual review (wrong subject in frame, burned-in logos...), never used again.
    content/footage_blocklist.json: {"pixabay": {"<id>": "reason"}, "urls": {"<url>": "reason"}}."""
    try:
        b = json.loads((ROOT / "content" / "footage_blocklist.json").read_text())
    except (OSError, ValueError):
        return set(), set()
    return {str(k) for k in b.get("pixabay", {})}, set(b.get("urls", {}))


def pixabay(term, portrait=False, limit=12):
    """Real (non-animated) Pixabay video clips for a query, HD/4K, subject-checked against tags.
    Pixabay content licence: free for commercial use, no attribution required (credited anyway)."""
    q = _pixabay_query(term)
    words = q.split()
    hits = []
    # full query first, then shorter ones (subject first) while results are thin
    for n in range(len(words), 0, -1):
        hits = _pixabay_search(" ".join(words[:n]), portrait)
        if len(hits) >= 3 or n == 1:
            break
    subj, core = _subject_core(words)
    out, why = [], {}
    block_ids, _ = blocked_clips()

    def rej(r):
        why[r] = why.get(r, 0) + 1

    for h in hits:
        tags = h.get("tags", "")
        if str(h.get("id", "")) in block_ids:
            rej("reviewed-out")
            continue
        if h.get("type", "film") != "film":
            rej("type:" + str(h.get("type")))
            continue
        m = BAD_TAGS.search(tags)
        if m and portrait and m.group(0).lower() == "aquarium" and subj in TANK_OK:
            m = None          # Shorts: a real filmed jellyfish/fish tank is fine; documentaries stay wild-only
        if m:
            rej("tag:" + m.group(0).lower())
            continue
        # isGRated means "suitable for all ages" (keep); only an explicit AI flag rejects
        if any(h.get(k) is True for k in ("isAiGenerated", "is_ai_generated", "ai_generated", "aiGenerated")):
            rej("ai")
            continue
        # Pixabay orders tags by relevance: the subject must be one of the first three, so a clip of
        # an eagle that merely lists "falcon" further down is not used for a falcon
        tl = [t.strip() for t in tags.split(",")]
        head = ", ".join(tl[:4])
        # the clip's main subject (Pixabay's first tags) must be the animal itself: rules out
        # "slug, leopard slug", "butterfly, leopard butterfly", "leopard, cheetah, lion, tiger" for lions
        noun = (core or [subj])[-1]
        if (subj and not relevant(subj, head)) or not all(relevant(w, head) for w in core) \
                or (noun and not relevant(noun, ", ".join(tl[:2]))):
            rej("subject")
            continue
        neg = next((rx for k, rx in NEGATIVE.items() if k in q), None)
        if neg and neg.search(tags):
            rej("negative")
            continue
        if (h.get("duration") or 0) < 4:
            rej("short")
            continue
        vs = h.get("videos") or {}
        cands = [v for v in vs.values() if v.get("url") and (v.get("height") or 0) >= 1080]
        if not cands:
            rej("<1080p")
            continue
        # 4K when the file is a reasonable size (portrait Shorts crop a lot, so they gain most), else 1080p
        cap = 120e6 if portrait else 90e6
        big = [v for v in cands if (v.get("height") or 0) >= 2000 and 0 < (v.get("size") or 0) <= cap]
        hd = [v for v in cands if (v.get("height") or 0) < 2000]
        pick = (big or hd or [min(cands, key=lambda v: v.get("size") or 1e12)])[0] if portrait else \
               (hd or big or [min(cands, key=lambda v: v.get("size") or 1e12)])[0]
        if (pick.get("size") or 0) > 200e6:
            continue
        out.append({"url": pick["url"], "page": h.get("pageURL", ""), "title": tags[:90] or q,
                    "author": _clean(h.get("user") or "Pixabay"), "license": "Pixabay Content License",
                    "source": "Pixabay", "kind": "video", "height": pick.get("height"),
                    "duration_hint": h.get("duration")})
        if len(out) >= limit:
            break
    if hits:
        print(f"[media] pixabay '{q}': kept {len(out)}/{len(hits)} (subject '{' '.join(core) or subj}'; rejected {why})")
    return out


def _focus_crop_land(im):
    """Crop a tall photo to 16:9 around its most salient row band."""
    import numpy as np
    from PIL import ImageFilter
    w, h = im.size
    ch = int(w * 9 / 16)
    if ch >= h:
        return im
    sh = 160
    small = im.resize((max(1, int(w * sh / h)), sh))
    a = np.asarray(small).astype(np.float32)
    bg = np.asarray(small.filter(ImageFilter.GaussianBlur(25))).astype(np.float32)
    sal = np.abs(a - a.reshape(-1, 3).mean(0)).sum(2) * 0.5 + np.abs(a - bg).sum(2)
    row = sal.sum(1)
    win = max(1, int(ch * sh / h))
    y0 = int(np.argmax(np.convolve(row, np.ones(win), "valid")) * h / sh)
    y0 = min(max(0, y0), h - ch)
    return im.crop((0, y0, w, y0 + ch))


def _stream(url, dest: Path, cap=220e6) -> bool:
    for k in range(3):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA, "Api-User-Agent": UA})
            with urllib.request.urlopen(req, timeout=120) as r, open(dest, "wb") as f:
                size = int(r.headers.get("Content-Length") or 0)
                if size > cap:             # decided from the header: no time spent on a file we would drop
                    raise ValueError(f"file too large ({size / 1e6:.0f} MB)")
                n = 0
                while True:
                    b = r.read(1 << 20)
                    if not b:
                        break
                    n += len(b)
                    if n > cap:
                        raise ValueError("file too large")
                    f.write(b)
            return True
        except Exception as exc:
            print(f"[media] download attempt {k + 1}: {exc.__class__.__name__} {getattr(exc, 'code', '') or ''}")
            dest.unlink(missing_ok=True)
            if isinstance(exc, ValueError):
                return False
            time.sleep(3 * (k + 1))
    return False


def _frame_stats(path):
    """Cartoon / flat-graphics score from a full-resolution frame (no resizing, which would smooth
    away camera noise). Near-black water/space is ignored. Animation has large perfectly flat fills
    AND very few colours; camera footage (even of open sky or dark sea) fails at least one of them.
    Returns True when the frame looks like flat graphics."""
    import numpy as np
    from PIL import Image
    im = Image.open(path).convert("RGB")
    w, h = im.size
    cw, ch = min(w, 960), min(h, 540)
    im = im.crop(((w - cw) // 2, (h - ch) // 2, (w + cw) // 2, (h + ch) // 2))
    rgb = np.asarray(im).astype(np.int16)
    g = rgb.mean(2)
    lit = g[:-1, :-1] > 25
    if lit.mean() < 0.15:
        return False                      # mostly dark (night sky, deep water): nothing to judge
    d = np.abs(np.diff(g, axis=1))[:-1, :] + np.abs(np.diff(g, axis=0))[:, :-1]
    flat = float((d[lit] == 0).mean())
    q = (rgb[..., 0] // 16 << 8) | (rgb[..., 1] // 16 << 4) | (rgb[..., 2] // 16)
    counts = np.sort(np.bincount(q.ravel().astype(np.int64), minlength=4096))[::-1]
    colours = int(np.searchsorted(np.cumsum(counts), 0.95 * counts.sum()) + 1)
    return flat > 0.8 and colours < 40


def _dark_fraction(im):
    """Share of near-black pixels (what ffmpeg's blackdetect counts as black)."""
    import numpy as np
    a = np.asarray(im.convert("L").resize((320, 180)))
    return float((a < 16).mean())


def download_video(c, dest: Path, min_seconds=3.0) -> bool:
    """Fetch a clip, check it decodes (>= 720p, long enough) and that sample frames are clean real
    footage (no readable text/watermarks, not flat cartoon graphics)."""
    import subprocess
    if c.get("url") in blocked_clips()[1] or c.get("page") in blocked_clips()[1]:
        return False
    raw = dest.with_suffix(".src")
    if not _stream(c["url"], raw, cap=150e6) and not (c.get("orig") and _stream(c["orig"], raw, cap=150e6)):
        return False
    try:
        pr = json.loads(subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                                        "stream=width,height,r_frame_rate:format=duration", "-of", "json", str(raw)],
                                       capture_output=True, text=True, timeout=60).stdout or "{}")
        st = (pr.get("streams") or [{}])[0]
        dur = float((pr.get("format") or {}).get("duration") or 0)
        if (st.get("height") or 0) < 700 or dur < min_seconds:
            print(f"[media] skip clip {c['title'][:40]}: {st.get('height')}p {dur:.1f}s")
            raw.unlink()
            return False
        from PIL import Image
        why, dark, ims = "", {}, []
        for i, at in enumerate((0.2, 0.5, 0.8)):
            frame = dest.with_suffix(f".probe{i}.jpg")
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{dur * at:.2f}", "-i", str(raw), "-frames:v", "1",
                            "-vf", "scale=1280:-2", str(frame)], timeout=60)
            if not frame.exists():
                why = "no frame"
                break
            im = Image.open(frame).convert("RGB")
            ims.append(im)
            dark[at] = _dark_fraction(im)
            why = _looks_bad(im) or ("flat graphics (cartoon/animation)" if _frame_stats(frame) else "")
            if i == 1 and not why:
                c["probe"] = str(frame)       # middle frame kept for the subject-aware crop
            else:
                frame.unlink(missing_ok=True)
            if why:
                break
        if not why and (min(dark.values()) > 0.95 or max(dark.values()) > 0.985):
            # all dark, or a moment that is black on screen (documentary 05 QC of 13 Dec: 1.3 s black)
            why = "almost entirely black"
        if not why and c.get("_subject"):
            # the frames must show the animal the narration names (a cheetah clip showing a warthog)
            from . import shotcheck
            ok, note = shotcheck.check(ims, c["_subject"])
            print(f"[shotcheck] {c['title'][:40]}: {'pass' if ok else 'not checked' if ok is None else 'FAIL'} ({note})")
            if ok is False:
                why = f"does not show a {c['_subject']} ({note})"
        if why:
            print(f"[media] skip clip {c['title'][:40]}: {why}")
            raw.unlink()
            Path(c.pop("probe", "") or "/nonexistent").unlink(missing_ok=True)
            return False
        raw.rename(dest)
        # brightest checked moment: shots start around it (no black lead-ins or empty starfields)
        c["best_at"] = min(dark, key=lambda k: (dark[k] > 0.85, abs(k - 0.5)))
        c["duration"] = dur
        c["width"], c["height"] = st.get("width"), st.get("height")
        try:
            num, den = (st.get("r_frame_rate") or "30/1").split("/")
            c["fps"] = float(num) / float(den or 1)
        except Exception:
            c["fps"] = 30.0
        return True
    except Exception as exc:
        print(f"[media] skip clip {c['title'][:40]}: {exc.__class__.__name__}")
        raw.unlink(missing_ok=True)
        return False


def crop_info(probe):
    """Portrait framing for a landscape clip: crop around the subject when one band clearly holds
    it, otherwise show the whole frame over a blurred copy (small or moving subjects stay visible)."""
    try:
        from PIL import Image
        im = Image.open(probe).convert("RGB")
        _focus_x.peak = 0.0
        x = _focus_x(im) / im.width
        return {"cx": x, "fit": _focus_x.peak < 1.6}
    except Exception:
        return {"cx": None, "fit": True}


SLOW_FPS = 47.0      # clips shot at 50/60 fps play in smooth slow motion
SLOW_SPEED = 0.6


def _clarity(path):
    try:
        m = json.loads(Path(str(path) + ".json").read_text())
        return -1.0 if m.get("fit") else float(m.get("clarity", 0)) * (1.15 if m.get("speed", 1) < 1 else 1.0)
    except Exception:
        return -1.0


def strongest_first(picked, shot_queries):
    """The opening shot is the clearest real video of the main subject (clear subject band; slow
    motion counts extra), so the first second is strong. Only the first query's subject qualifies,
    so the hook never shows something the narration is not talking about."""
    if not picked:
        return picked
    subj = subject_of(shot_queries[0]) if shot_queries else None
    same = [i for i, p in enumerate(picked[:8]) if p.suffix == ".mp4" and
            (i == 0 or (subj and subject_of(shot_queries[i]) == subj))]
    if not same:
        return picked
    best = max(same, key=lambda i: _clarity(picked[i]))
    if best and _clarity(picked[best]) > _clarity(picked[0]) + 0.15:
        picked = list(picked)
        picked[0], picked[best] = picked[best], picked[0]
    return picked


def shot_meta(c, dest, start=None, length=6.0):
    """Sidecar for a portrait video shot: where to start, playback speed and the tracked crop path."""
    d = c.get("duration") or 0
    if start is None:   # around the checked frame where the subject was seen
        at = c.get("best_at", 0.5)
        start = max(0.0, min(d * at - 1.5, d - 5))
    speed = SLOW_SPEED if (c.get("fps") or 30) >= SLOW_FPS else 1.0
    tr = track(dest, start, min(length, max(1.0, d - start)))
    return {"start": round(start, 2), "speed": speed, "aspect": round((c.get("width") or 16) / (c.get("height") or 9), 4),
            "cx": tr["track"][0][1] if tr["track"] else None, **tr}


def track(path, start, length, aspect=9 / 16, fps=4.0):
    """Smart subject tracking for portrait reframing of a landscape clip.

    Samples the stretch [start, start+length] at `fps`, scores every column by saliency (colour
    contrast and edges) plus local motion (frame difference minus the global camera motion), finds
    the best 9:16 band in each sample and smooths the band position into a camera path with a
    limited pan speed. Returns {"track": [[t, x_frac], ...], "fit": bool, "clarity": float}:
    x_frac is the band's left edge as a fraction of the width; fit=True only when no band clearly
    holds the subject (then the whole frame is shown over a blurred copy).
    """
    import subprocess
    import numpy as np
    from scipy.ndimage import gaussian_filter, median_filter
    sw = 192
    try:
        pr = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                             "stream=width,height", "-of", "csv=p=0", str(path)], capture_output=True, text=True,
                            timeout=30).stdout.strip().split(",")
        w0, h0 = int(pr[0]), int(pr[1])
        sh = max(2, int(round(h0 * sw / w0 / 2)) * 2)
        raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{max(0.0, start):.2f}", "-t", f"{length:.2f}",
                              "-i", str(path), "-vf", f"fps={fps},scale={sw}:{sh}", "-f", "rawvideo",
                              "-pix_fmt", "rgb24", "-"], capture_output=True, timeout=120).stdout
    except Exception:
        return {"track": None, "fit": True, "clarity": 0.0}
    n = len(raw) // (sw * sh * 3)
    if n < 1:
        return {"track": None, "fit": True, "clarity": 0.0}
    fr = np.frombuffer(raw[: n * sw * sh * 3], np.uint8).reshape(n, sh, sw, 3).astype(np.float32)
    cw = h0 * aspect * sw / w0                       # portrait band width in sample px
    win = max(1, min(sw, int(round(cw))))
    if win >= sw:
        return {"track": [[0.0, 0.0]], "fit": False, "clarity": 9.0}
    ysm = np.linspace(0.7, 1.0, sh)[:, None]        # captions sit low: lower rows count a little less
    xs, peaks = [], []
    prev = None
    for k in range(n):
        a = fr[k]
        bg = gaussian_filter(a, (8, 8, 0))
        sal = np.abs(a - a.reshape(-1, 3).mean(0)).sum(2) * 0.5 + np.abs(a - bg).sum(2)
        g = a.mean(2)
        edges = np.hypot(np.diff(g, axis=1, append=g[:, -1:]), np.diff(g, axis=0, append=g[-1:]))
        sal = sal + edges * 1.5
        col = (sal * ysm).sum(0)
        col = col / (col.mean() + 1e-6)
        if prev is not None:
            mot = np.abs(g - prev)
            mot = np.clip(mot - np.median(mot), 0, None)       # remove global change (camera pan, flicker)
            mc = (mot * ysm).sum(0)
            if mc.sum() > 1e-3:
                col = col + 2.0 * mc / (mc.mean() + 1e-6)      # the moving animal wins over busy background
        prev = g
        sums = np.convolve(col, np.ones(win), "valid")
        xs.append(float(np.argmax(sums)))
        peaks.append(float(sums.max() / (sums.mean() + 1e-6)))
    xs = np.array(xs)
    if len(xs) >= 3:
        xs = median_filter(xs, size=3, mode="nearest")           # ignore one-sample jumps
    # camera path: critically damped follow with a pan-speed limit (no jitter, no whip pans)
    vmax = 0.12 * sw / fps                                     # at most 12% of the width per second
    path_, x = [], xs[0]
    for xt in xs:
        x = x + float(np.clip(0.5 * (xt - x), -vmax, vmax))
        path_.append(x)
    clarity = float(np.median(peaks))
    track_ = [[round(k / fps, 2), round(min(max(0.0, px), sw - win) / sw, 4)] for k, px in enumerate(path_)]
    return {"track": track_, "fit": clarity < 1.08, "clarity": round(clarity, 2)}


def crop_x(probe):
    """Left edge (fraction of the width) of the most salient portrait band of a clip's middle frame."""
    try:
        from PIL import Image
        im = Image.open(probe).convert("RGB")
        return _focus_x(im) / im.width
    except Exception:
        return None


def _focus_crop(im):
    """Crop a landscape photo to portrait around its most salient column band (the subject)."""
    w, h = im.size
    cw = int(h * 9 / 16)
    if cw >= w:
        return im
    x0 = _focus_x(im)
    return im.crop((x0, 0, x0 + cw, h))


def _focus_x(im):
    """Left edge (px) of the most salient 9:16 column band."""
    import numpy as np
    from PIL import ImageFilter
    w, h = im.size
    cw = int(h * 9 / 16)
    if cw >= w:
        return 0
    sw = 160
    small = im.resize((sw, max(1, int(h * sw / w))))
    a = np.asarray(small).astype(np.float32)
    bg = np.asarray(small.filter(ImageFilter.GaussianBlur(25))).astype(np.float32)
    sal = np.abs(a - a.reshape(-1, 3).mean(0)).sum(2) * 0.5 + np.abs(a - bg).sum(2)
    g = np.asarray(small.convert("L").filter(ImageFilter.FIND_EDGES)).astype(np.float32)
    sal = sal + g * 1.5
    ysm = np.linspace(0.6, 1.0, sal.shape[0])[:, None]   # lower rows slightly less important (captions sit there)
    col = (sal * ysm).sum(0)
    win = max(1, int(cw * sw / w))
    sums = np.convolve(col, np.ones(win), "valid")
    x0 = int(np.argmax(sums) * w / sw)
    _focus_x.peak = float(sums.max() / max(1e-6, sums.mean()))   # how clearly one band holds the subject
    return min(max(0, x0), w - cw)


def _has_text(im) -> bool:
    """OCR check (tesseract, when installed): labelled figures, infographics and screenshots
    carry several clearly readable words; real photos almost never do."""
    import shutil
    import subprocess
    import tempfile
    if not shutil.which("tesseract"):
        return False
    with tempfile.NamedTemporaryFile(suffix=".png") as f:
        sm = im.copy()
        sm.thumbnail((1600, 1600))
        sm.convert("L").save(f.name)
        try:
            tsv = subprocess.run(["tesseract", f.name, "stdout", "--psm", "11", "tsv"], capture_output=True,
                                 text=True, timeout=60).stdout
        except Exception:
            return False
    words = panels = 0
    for line in tsv.splitlines()[1:]:
        c = line.split("\t")
        if len(c) == 12 and c[11].strip():
            try:
                conf = float(c[10])
            except ValueError:
                continue
            tok = c[11].strip()
            if conf >= 85 and re.fullmatch(r"\(?[A-Za-z]{1,3}\)|[A-Za-z]\)", tok):
                panels += 1          # (A) (ii) b) : figure panel labels
            elif conf >= 85 and len(re.sub(r"[^A-Za-z0-9]", "", tok)) >= 3:
                words += 1
    return words >= 3 or panels >= 2


def _saturation(im) -> float:
    import numpy as np
    a = np.asarray(im.resize((120, max(1, int(im.height * 120 / im.width))))).astype(np.int16)
    return float((a.max(2) - a.min(2)).mean())


def _looks_bad(im) -> str:
    """Pixel checks: padded grayscale strips (raw orbital swaths) and near-empty frames."""
    import numpy as np
    a = np.asarray(im.resize((200, max(1, int(im.height * 200 / im.width))))).astype(np.int16)
    black = (a.max(2) <= 12)
    sat = (a.max(2) - a.min(2)).mean()
    if (a.min(2) >= 235).mean() > 0.3:
        return "white background (mosaic/scan)"
    if black.mean() > 0.15 and sat < 6:
        ys, xs = np.where(~black)
        if len(xs):
            bw, bh = xs.max() - xs.min() + 1, ys.max() - ys.min() + 1
            fill = (~black).sum() / (bw * bh)
            if not (0.75 < bw / bh < 1.33 and fill > 0.7):   # a round body (Moon, planet) is fine
                return "padded grayscale strip"
    if a.std() < 12:
        return "flat"
    if _has_text(im):
        return "readable text (figure/infographic/screenshot)"
    return ""


def _download(c, dest: Path, landscape=False) -> bool:
    if c.get("url") in blocked_clips()[1] or c.get("page") in blocked_clips()[1]:
        return False
    data = _get(c["url"])
    if not data or data[:3] != b"\xff\xd8\xff":
        return False
    try:
        from PIL import Image
        import io
        Image.MAX_IMAGE_PIXELS = 400_000_000  # large NASA/Commons originals are legitimate
        im = Image.open(io.BytesIO(data))
        if min(im.size) < MIN_SIDE * 0.9 or im.mode not in ("RGB", "L", "CMYK"):
            return False
        im = im.convert("RGB")
        why = _looks_bad(im)
        if not why and c.get("source") == "Wikimedia Commons" and _saturation(im) < 14:
            why = "monochrome (old print / scan)"
        if why:
            print(f"[media] skip {c['title'][:50]}: {why}")
            return False
        if landscape and im.width < 1600:
            return False
        if landscape and _dark_fraction(im) > 0.93:   # a speck on black reads as a black frame on screen
            print(f"[media] skip {c['title'][:50]}: almost entirely black")
            return False
        out = _focus_crop_land(im) if landscape else _focus_crop(im)
        if _dark_fraction(out) > 0.93:   # the crop kept the black sky around a small planet
            print(f"[media] skip {c['title'][:50]}: almost entirely black after cropping")
            return False
        out.save(dest, quality=93)
    except Exception as exc:
        print(f"[media] skip {c['title'][:50]}: {exc.__class__.__name__}")
        return False
    return True


WORDS_PER_SHOT = 6.5   # ~2.4 s of narration at ~2.7 words/s: a new shot every 1.5-3 s


def shots_for(script) -> list:
    """Number of shots per beat: the cut follows the narration, one shot per ~2.4 s (1 to 3 per beat)."""
    return [max(1, min(3, round(len(b["text"].split()) / WORDS_PER_SHOT))) for b in script["beats"]]


SPACE = re.compile(r"\b(outer space|nasa|planets?|mars|martian|venus|jupiter|saturn|uranus|neptune|pluto|lunar|"
                   r"solar system|galax(y|ies)|nebula|astronom\w*|black hole|comet|asteroid|cosmos|"
                   r"olympus mons|tharsis|spacecraft|orbit\w*|hubble|webb|apollo|iss|astronaut)\b", re.I)


def plan_for(script):
    plan = json.loads(PLAN.read_text()) if PLAN.exists() else {}
    return plan.get(script["id"]) or script.get("media")


def make_scenes(script, folder: Path):
    """Returns (per-beat list of image paths, credits). Falls back to [] for a beat if nothing found."""
    queries = plan_for(script)
    if not queries:
        return None, []
    folder.mkdir(parents=True, exist_ok=True)
    counts = shots_for(script)
    need = sum(counts)
    pools, used, picked, credits = {}, set(), [], []
    # space topics take NASA footage (and Commons photos) only: stock sites mix in renders and
    # namesakes (a castle on Greece's Mount Olympus for "Olympus Mons")
    space = (sum(q.startswith("nasa:") for q in queries) * 2 >= len(queries)
             or bool({"space", "space facts", "astronomy", "planets", "solar system"} & set(script.get("tags", []))))
    def pool(q):
        if q not in pools:
            # real moving footage first (NASA for space, Pixabay HD/4K film for nature), then photos;
            # other real clips of the same animal come before any photo
            if q.startswith("nasa:"):
                pools[q] = nasa(q[5:].strip(), video=True) + nasa(q[5:].strip())
            elif space or SPACE.search(q):
                pools[q] = nasa(q, video=True) + commons(q, limit=15, video=True) + commons(q)
            else:
                own = pixabay(q, portrait=True)
                subj = subject_of(q)
                more = [c for c in (pixabay(subj, portrait=True, limit=20) if subj and subj != _pixabay_query(q) else [])
                        if c["url"] not in {o["url"] for o in own}]
                pools[q] = own + more + commons(q, limit=15, video=True) + commons(q)
            print(f"[media] '{q}': {len(pools[q])} usable ({sum(c.get('kind') == 'video' for c in pools[q])} video)")
        return pools[q]

    picks = []      # (n-th pick of its query, query index, path, credit)
    taken = {}

    def take(qi, q, want_video):
        for c in list(pool(q)):
            if c["url"] in used:
                pool(q).remove(c)
                continue
            if (c.get("kind") == "video") != want_video:
                continue
            pool(q).remove(c)
            used.add(c["url"])
            n = len(picks)
            if want_video:
                dest = folder / f"shot_{n:02d}.mp4"
                c["_subject"] = checkable_subject(q)
                ok = download_video(c, dest, min_seconds=4.0)
                if ok:
                    dest.with_name(dest.name + ".json").write_text(json.dumps(shot_meta(c, dest)))
            else:
                dest = folder / f"shot_{n:02d}.jpg"
                ok = _download(c, dest)
            if ok:
                picks.append((taken.get(qi, 0), qi, dest, dict(c, query=q, file=dest.name)))
                taken[qi] = taken.get(qi, 0) + 1
                return True
        return False

    # pass 1: real video, round-robin across queries; pass 2: photos for what is still missing
    for want_video in (True, False):
        for _ in range(6):
            progress = False
            for qi, q in enumerate(queries):
                if len(picks) >= need:
                    break
                progress |= take(qi, q, want_video)
            if not progress or len(picks) >= need:
                break
    # still short: a second, later stretch of a long clip (never placed next to its first use)
    for n0, qi, dest, cr in list(picks):
        if len(picks) >= need:
            break
        if dest.suffix == ".mp4" and (cr.get("duration") or 0) >= 12:
            alt = dest.with_name(dest.stem + "b.mp4")
            if not alt.exists():
                alt.symlink_to(dest.name)
            meta = json.loads(dest.with_name(dest.name + ".json").read_text())
            st = round(max(0.0, meta.get("start", 0) - 5) if meta.get("start", 0) >= 6
                       else min(cr["duration"] - 4, meta.get("start", 0) + 5), 2)
            alt.with_name(alt.name + ".json").write_text(json.dumps(shot_meta(cr, dest, start=st)))
            picks.append((99, qi, alt, None))
    picks.sort(key=lambda x: (x[0], x[1]))       # query order within each round, as the script runs
    picked = [p[2] for p in picks]
    credits = [p[3] for p in picks if p[3]]
    picked = strongest_first(picked, [queries[p[1]] for p in picks])
    if len(picked) < max(4, len(counts) - 1):
        print(f"[media] only {len(picked)}/{need} shots; not enough for a real-media Short")
        return None, credits
    # not enough unique photos: drop second shots first, then reuse (never back to back)
    while sum(counts) > len(picked) and max(counts) > 1:
        k = len(counts) - 1 - counts[::-1].index(max(counts))
        counts[k] -= 1
    out, i = [], 0
    for n in counts:
        shots = []
        for _ in range(n):
            shots.append(picked[i % len(picked)])
            i += 1
        out.append(shots)
    (folder / "credits.json").write_text(json.dumps(credits, indent=1, ensure_ascii=False))
    return out, credits


def credit_lines(credits) -> str:
    seen, lines = set(), []
    for c in credits:
        if c["page"] in seen:
            continue
        seen.add(c["page"])
        lines.append(f"• {c['title'][:70]} by {c['author'][:60]} ({c['license']}, {c['source']}) {c['page']}")
    return "Footage & images:\n" + "\n".join(lines) if lines else ""


def short_credits(credits, limit=900) -> str:
    """One compact line for Instagram/Facebook captions (author + licence + where)."""
    seen, parts = set(), []
    for c in credits:
        if c["page"] in seen:
            continue
        seen.add(c["page"])
        who = "NASA" if c["source"] == "NASA" and c["author"].startswith("NASA") else c["author"][:40]
        lic = "public domain" if c["source"] == "NASA" else c["license"]
        parts.append(f"{who} ({lic})")
    parts = list(dict.fromkeys(parts))
    srcs = " & ".join(sorted({c["source"] for c in credits}))
    line = f"Photos via {srcs}: " + "; ".join(parts)
    return line if len(line) <= limit else line[:limit].rsplit(";", 1)[0] + "; full credits on YouTube"
