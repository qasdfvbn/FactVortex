"""Scene kit: a library of reusable, procedurally animated cinematic scenes for Shorts.

A cinematic script lists one shot per narration sentence:

    {"scene": "space.neutron_star", "cam": "push", "grade": "space",
     "args": {...}, "callout": ["1 TEASPOON", "1 BILLION TONS"], "labels": [...]}

Scenes draw in a portrait design space centred on (0, 0): x in [-540, 540],
y in [-960, 960] (1080x1920). The director applies the camera move, transitions,
grading, captions and graphics. Every scene animates continuously from the shot's local
time, so nothing on screen is a still image.
"""
SCENES = {}


def scene(name):
    def deco(fn):
        SCENES[name] = fn
        return fn
    return deco


def load_all():
    from . import (animals, earth, graphics, history, micro, nature, sea, space, life, things, wild, world)  # noqa: F401
    return SCENES
