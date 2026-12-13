"""Does a clip really show the animal the narration names? (the cheetah clip that showed a warthog)

A free CLIP model (Xenova/clip-vit-base-patch32, quantized ONNX, ~150 MB, CPU via onnxruntime;
downloaded once from Hugging Face and cached) scores each checked frame against "a photo of a
<animal>" and a list of look-alikes and empty scenes. A frame passes when the named animal is the
best label or has at least MIN_PROB; a clip passes only when every checked frame passes.

Only animal subjects are checked (abstract subjects such as "pressure" cannot be judged this way).
When the model cannot be loaded the check says so and does not block (the review blocklist and
the tag checks still apply): it never claims a check that did not run.
"""
import os
import urllib.request
from pathlib import Path

import numpy as np

REPO = "https://huggingface.co/Xenova/clip-vit-base-patch32/resolve/main/"
FILES = {"vision": "onnx/vision_model_quantized.onnx", "text": "onnx/text_model_quantized.onnx",
         "tokenizer": "tokenizer.json"}
CACHE = Path(os.environ.get("SHOTCHECK_CACHE", Path.home() / ".cache" / "shotcheck"))
MIN_PROB = 0.25
MEAN = np.array([0.48145466, 0.4578275, 0.40821073], dtype=np.float32)
STD = np.array([0.26862954, 0.26130258, 0.27577711], dtype=np.float32)
OTHERS = ["warthog", "antelope", "gazelle", "lion", "cheetah", "leopard", "hyena", "zebra", "elephant",
          "giraffe", "buffalo", "crocodile", "lizard", "snake", "bird", "eagle", "owl", "penguin", "fish",
          "shark", "dolphin", "whale", "seal", "turtle", "octopus", "jellyfish", "insect", "spider",
          "dog", "cat", "cow", "horse", "deer", "bear", "monkey", "rodent", "person"]
SCENES = ["an empty landscape with no animals", "a dry riverbed", "muddy water", "grass and trees",
          "the sky", "text and logos on a screen"]
BIRDS = {"falcon", "hawk", "kestrel", "parrot", "crow", "raven", "flamingo", "hummingbird", "lyrebird",
         "albatross", "pelican", "heron", "stork", "vulture", "woodpecker", "ostrich", "emu", "puffin"}
SAME = {"cheetah": {"cheetah"}, "lion": {"lion"}, "crocodile": {"crocodile", "alligator"},
        "seal": {"seal", "sea lion"}, "owl": {"owl", "bird"}, "eagle": {"eagle", "bird"},
        "penguin": {"penguin", "bird"}, "shark": {"shark", "fish"}}

_model = None


def _fetch(name):
    dest = CACHE / FILES[name].replace("/", "_")
    if not dest.exists():
        CACHE.mkdir(parents=True, exist_ok=True)
        tmp = dest.with_suffix(".part")
        req = urllib.request.Request(REPO + FILES[name], headers={"User-Agent": "FactVortex-shotcheck/1.0"})
        with urllib.request.urlopen(req, timeout=300) as r, open(tmp, "wb") as f:
            while chunk := r.read(1 << 20):
                f.write(chunk)
        tmp.rename(dest)
    return dest


def load():
    """(vision session, text session, tokenizer) or raises."""
    global _model
    if _model is None:
        import onnxruntime as ort
        from tokenizers import Tokenizer
        opts = ort.SessionOptions()
        opts.log_severity_level = 3
        _model = (ort.InferenceSession(str(_fetch("vision")), opts, providers=["CPUExecutionProvider"]),
                  ort.InferenceSession(str(_fetch("text")), opts, providers=["CPUExecutionProvider"]),
                  Tokenizer.from_file(str(_fetch("tokenizer"))), {})
    return _model


def _pixels(img):
    from PIL import Image
    im = (img if isinstance(img, Image.Image) else Image.open(img)).convert("RGB")
    w, h = im.size
    s = 224 / min(w, h)
    im = im.resize((max(224, round(w * s)), max(224, round(h * s))), Image.BICUBIC)
    w, h = im.size
    l, t = (w - 224) // 2, (h - 224) // 2
    a = (np.asarray(im.crop((l, t, l + 224, t + 224)), dtype=np.float32) / 255 - MEAN) / STD
    return a.transpose(2, 0, 1)[None]


def _out(sess, feeds, want):
    names = [o.name for o in sess.get_outputs()]
    res = sess.run(None, feeds)
    k = next((i for i, n in enumerate(names) if want in n), 0)
    v = res[k][0] if res[k].ndim == 2 else res[k][0].mean(0)
    return v / np.linalg.norm(v)


def _text(label):
    vis, txt, tok, cache = load()
    if label not in cache:
        ids = np.array([tok.encode(f"a photo of {label}").ids], dtype=np.int64)
        feeds = {}
        for i in txt.get_inputs():
            feeds[i.name] = ids if "input_ids" in i.name else np.ones_like(ids)
        cache[label] = _out(txt, feeds, "text_embeds")
    return cache[label]


def _image(img):
    vis = load()[0]
    return _out(vis, {vis.get_inputs()[0].name: _pixels(img)}, "image_embeds")


def labels_for(subject):
    same = set(SAME.get(subject, {subject}))
    # "bottlenose dolphin" is a dolphin: a generic label inside the name must not compete with it
    same |= {o for o in OTHERS if o in subject.split()}
    if any(w in subject.split() for w in BIRDS):
        same.add("bird")
    return [f"a {subject}"] + [f"a {o}" for o in OTHERS if o not in same and o != subject] + SCENES


def frame_scores(img, subject):
    """{label: probability} for one frame."""
    labels = labels_for(subject)
    im = _image(img)
    logits = np.array([100.0 * float(im @ _text(l)) for l in labels])
    p = np.exp(logits - logits.max())
    p /= p.sum()
    return dict(zip(labels, p))


def check(frames, subject):
    """(ok, reason). ok is None when the check could not run (model unavailable)."""
    try:
        load()
    except Exception as exc:
        return None, f"shot check unavailable ({exc.__class__.__name__})"
    passes, notes = 0, []
    for f in frames:
        sc = frame_scores(f, subject)
        best = max(sc, key=sc.get)
        mine = sc[f"a {subject}"]
        ok = bool(best == f"a {subject}" or mine >= MIN_PROB)
        passes += ok
        notes.append(f"{subject} {mine:.2f}" + ("" if ok else f" < {best[2:] if best.startswith('a ') else best} {sc[best]:.2f}"))
    # every checked frame must show the animal (a clip that wanders off it, like the crocodile clip
    # whose middle showed only the riverbed, is not used)
    return bool(frames) and passes == len(frames), "; ".join(notes)


if __name__ == "__main__":
    import sys
    subject, *imgs = sys.argv[1:]
    print(check(imgs, subject))
