"""What every kind of animal has: its parts, its joints, its colours and its ways of moving. One file per kind draws it."""
import numpy as np


class traced:
    """Turns the pixels of a photo from the side into metres: rows of a Sweep, and joints."""

    def __init__(self, scale, middle, ground, way):
        """Pixels per metre, the pixel of f = 0, that of the ground, and which way the animal on the photo looks (-1: to the left)."""
        self.s, self.m, self.g, self.w = scale, middle, ground, way

    def f(self, px):
        return (px - self.m) * self.w / self.s

    def y(self, py):
        return (self.g - py) / self.s

    def __call__(self, rows):
        return [(self.f(r[0]), self.y(r[1]), self.f(r[2]), self.y(r[3]), *r[4:]) for r in rows]

    def joints(self, table):
        """{name: (px, py[, x])} to {name: (x, y, z)}."""
        return {k: np.array([v[2] if len(v) > 2 else 0.0, self.y(v[1]), -self.f(v[0])]) for k, v in table.items()}


def cm(rows):
    """Rows of a Sweep in centimetres, the two edges with y upwards."""
    return [tuple(v / 100 for v in r[:5]) + (r[5] / 100,) + tuple(r[6:]) if len(r) > 5 else tuple(v / 100 for v in r) for r in rows]


def joints_cm(table):
    """{name: (f, y[, x])} in centimetres to {name: (x, y, z)} in metres."""
    return {k: np.array([v[2] if len(v) > 2 else 0.0, v[1], -v[0]]) / 100 for k, v in table.items()}


def tube_cm(rows):
    """Rows of a Tube in centimetres: (x, y, f, half a, half b)."""
    return [tuple(v / 100 for v in r) for r in rows]


# How a four-legged kind moves. Lengths in metres, angles in degrees.
WAYS = {
    "high": 1.0,                                               # at the shoulder
    "stride": 1.4, "duty": .64, "order": (0, .25), "lift": (.1, .08), "drop": .02, "bob": .008, "nod": 3.0, "sway": 1.0, "toe": 35.0, "run": 2.4, "quick": .36,
    "foot": .07, "roll": 24.0, "glide": (.2, .06),              # from the last joint to the toe, how far the foot rolls over it, how far shoulder and hip go along with the foot
    "bend_arm": (18, 22, -62), "bend_leg": (28, -24, 16),       # how the three upper bones turn while a foot is in the air
    "tail": 10.0, "ear": 12.0, "look": 38.0, "raise": 8.0,
    "neck": ("neck", "neck2", "head"), "muzzle": (1.0, 1.0), "food": (1.0, .04), "feed": (-40, -20, -20), "chew": 1.0, "bow": 0.0,
    # Lying down: how far the body sinks, how its legs would like to lie (angles of the four bones in the world), and how high their joints lie then.
    "lies": True, "lie_drop": .6, "lie_pitch": 0.0, "lie_roll": 0.0, "lie_neck": 5.0, "lie_head": -5.0, "lie_aside": 8.0, "lie_down": 4.0,
    "lie_arm": (-20, 80, -95, -100), "low_arm": (.05, .06, .05, .02), "lie_leg": (50, -55, 85, 80), "low_leg": (.08, .08, .05, .02)}


class Species:
    name = ""
    size = .02                      # how fine the skin is worked out (m)
    fine = .003                     # the smallest wrinkle (m)
    shade = .5                      # how far folds and legs keep the light away (m)
    triangles = (7000, 1800, 420)   # near, far, tiny
    parts, joints, dents = (), {}, ()
    ways = WAYS

    @classmethod
    def paint(cls, s):
        """The colour (as in a photo), how much it shines (0 to 1) and small forms (a function of places, in metres, or None) of the places in `s` (paint.Skin)."""
        return np.full((len(s.p), 3), .5), np.zeros(len(s.p)), None
