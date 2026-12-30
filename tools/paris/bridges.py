"""What belongs to the bridges beyond their arches, for bake.py: rails, cornices, the heads of the piers, statues and lamps. crossings.py draws the decks and the arches, and leaves out
what stands in its table DRESSED, which is filled here.

Each bridge is a landmark with a line in STYLE. Where its parts are is asked of crossings.Layout, from the ground of the sheet that its middle lies in. So after a change to the ground of a
bridge delete raw/landmarks/bridge_*.pickle.
A side of a bridge has coordinates of its own (Side): x along it, seen from the water, o outwards from the edge of the deck, h above the sidewalk, which rises towards the middle.
"""
import math

import numpy as np
import shapely
from shapely.geometry import Point, Polygon, box

import churches_parish as CP
import crossings as X
import figures
import fronts as FR
import ground as G
import louvre as LV
import monuments_fountains as MF
import monuments_statues as MA
import palaces as PA
import pedestals as PD
import sculptures
import terrain as T
from churches import GOLD, round_top
from fronts import figure
from notre_dame import IRON, LEAD, STONE, UP, Frame, Model, disc
from monuments import limb
from palaces import VERDIGRIS

USES = (figures, FR, CP, X, PD)
CAST, BRONZE, GREY_GREEN, GREY, COPPER, SMOKE = PD.CAST, LV.BRONZE, 25, 16, 13, 15
REACH = 1500.0                     # beyond, the parapets are less than a pixel


# --- Along a side ------------------------------------------------------------------------------------------------------------------------------

def heights(levels, xy):
    """crossings.top_of for many points at once."""
    x, y = np.asarray(xy, float).T
    z, base = levels.at(np.full(len(x), T.DECK), x, y), levels.at(np.full(len(x), T.UPPER), x, y)
    return base + (z - base) * np.clip((np.abs(z - base) - .35) / .4, 0, 1) + T.STEP / 2


class Side:
    """One side of a bridge: 0 or 1. x runs from x0 to x1 above the river and what lies beside it, from e0 to e1 as far as the streets."""

    def __init__(self, L, s):
        a, b, mid = L.at(s, 0), L.at(s, 1), (L.at(1 - s, 0) + L.at(1 - s, 1)) / 2
        self.l = float(np.hypot(*(b - a)))
        d = (b - a) / self.l
        o = np.array([-d[1], d[0]])
        o = o if (a - mid) @ o > 0 else -o
        self.o, self.r = np.array([*o, 0]), np.cross(UP, [*o, 0])
        way = 1 if self.r[:2] @ d > 0 else -1
        self.c, self.x0, self.x1 = (a + b) / 2, -self.l / 2, self.l / 2
        x = lambda q: float((np.array(q) - self.c) @ self.r[:2])
        self.e0, self.e1 = sorted((x(L.edges[s].coords[0]), x(L.edges[s].coords[-1])))
        self.water = L.water
        t = [(p1, q0) for (_, p1), (q0, _) in zip(L.arches[:-1], L.arches[1:])]
        self.piers = sorted(way * ((p + q) / 2 - .5) * self.l for p, q in t)
        self.arches = sorted(tuple(sorted((way * (p - .5) * self.l, way * (q - .5) * self.l))) for p, q in L.arches)
        self.k = np.arange(self.e0 - 3, self.e1 + 3.5, .5)
        self.zs = heights(L.levels, self.c + self.k[:, None] * self.r[:2] - o * .5)
        mid = len(self.zs) // 2                                                                       # beyond the end of the deck the survey may have the bed of the canal
        for way_ in (range(mid + 1, len(self.zs)), range(mid - 1, -1, -1)):
            for i in way_:
                j = i - 1 if way_.step > 0 else i + 1
                if abs(self.zs[i] - self.zs[j]) > .35:
                    self.zs[i] = self.zs[j]
        self.zs = np.convolve(np.pad(self.zs, 2, mode="edge"), np.ones(5) / 5, mode="valid")

    def z(self, x):
        return np.interp(x, self.k, self.zs)

    def at(self, x, o=0.0, h=0.0, of=None):
        """Places. of: a height above the sea instead of that of the sidewalk."""
        x, o, h = np.broadcast_arrays(*(np.asarray(q, float) for q in (x, o, h)))
        p = self.c + x[..., None] * self.r[:2] + o[..., None] * self.o[:2]
        return np.concatenate([p, ((self.z(x) if of is None else of) + h)[..., None]], axis=-1)

    def board(self, x, o=0.0, h=None):
        """A board that looks at the water, with 0 at x. h: where its foot is above the sidewalk; None: heights above the sea."""
        p = self.at(x, o)
        return Frame((p[0], p[1], 0 if h is None else p[2] + h), self.o)

    def beam(self, m, x0, x1, profile, finish=STONE, step=4.0, ends=True):
        """A profile [(o, h)...], counterclockwise as one sees it with the water on the right, pulled along the deck."""
        n = max(int(math.ceil((x1 - x0) / step)), 1)
        x = np.linspace(x0, x1, n + 1)
        q = np.array(profile, float)
        a, b = q, np.roll(q, -1, axis=0)
        d = (b - a) / np.maximum(np.hypot(*(b - a).T), 1e-9)[:, None]
        nrm = d[:, 1:2] * self.o - d[:, :1] * UP
        for k in range(n):
            put = lambda u, s: self.at(np.full(len(s), u), s[:, 0], s[:, 1])
            m.quads(np.stack([put(x[k], a), put(x[k + 1], a), put(x[k + 1], b), put(x[k], b)], axis=1), nrm, finish)
        if ends:
            t = shapely.get_coordinates(shapely.get_parts(shapely.constrained_delaunay_triangles(Polygon(q)))).reshape(-1, 4, 2)[:, :3]
            for u, way in ((x0, -1), (x1, 1)):
                m.add(self.at(np.full(t.shape[:2], u), t[..., 0], t[..., 1]), np.tile(self.r * way, (len(t), 1)), finish)

    def bar(self, m, x0, x1, o0, o1, h0, h1, finish=STONE, step=4.0):
        self.beam(m, x0, x1, [(o1, h0), (o1, h1), (o0, h1), (o0, h0)], finish, step)

    def stamp(self, m, proto, xs, o=0.0, h=0.0, of=None, turn=0.0):
        """The same thing at many places. proto: from made(), which looks towards the water."""
        at = np.atleast_2d(self.at(np.asarray(xs, float), o, h, of))
        R = np.array([self.r, -self.o, UP])
        if turn:
            c, s = math.cos(turn), math.sin(turn)
            R = np.array([[c, s, 0], [-s, c, 0], [0, 0, 1]]) @ R
        for p, n, f in proto:
            q = (p.reshape(-1, 3) @ R)[None] + at[:, None]
            m.add(q.reshape(-1, 3, 3), np.tile((n.reshape(-1, 3) @ R).reshape(-1, 3, 3), (len(at), 1, 1)), f)


LOOK = Frame((0, 0, 0), (0, -1, 0))                                                    # what a stamp is drawn on


def made(draw):
    m = Model()
    draw(m, LOOK)
    out = {}
    for p, n, f in zip(m.p, m.n, m.f):
        out.setdefault(int(f[0]), []).append((p, n))
    return [(np.concatenate([p for p, _ in q]), np.concatenate([n for _, n in q]), f) for f, q in out.items()]


def whole(m, F, x0, x1, y0, y1, z0, z1, finish=STONE):
    """A block with its back (Model.block leaves that out, because it usually stands on a wall)."""
    m.block(F, x0, x1, y0, y1, z0, z1, finish)
    m.quads([F.at(np.array([[x1, y0], [x0, y0], [x0, y1], [x1, y1]]), z0)], [-F.n], finish)


def even(x0, x1, pitch):
    n = max(int(round((x1 - x0) / pitch)), 1)
    return x0 + (np.arange(n) + .5) * (x1 - x0) / n


# --- Rails ----------------------------------------------------------------------------------------------------------------------------------------

def between_posts(S, x0, x1, posts, wide):
    q = [x0, *[p for v in sorted(posts) if x0 + 1 < v < x1 - 1 for p in (v - wide / 2, v + wide / 2)], x1]
    return [(a, b) for a, b in zip(q[::2], q[1::2]) if b - a > .3]


def solid_rail(m, S, x0, x1, finish=STONE):
    S.beam(m, x0, x1, [(.06, -.02), (.06, .10), (.02, .14), (.02, .82), (.12, .88), (.12, .97), (-.12, 1.02), (-.38, .97), (-.38, .88), (-.28, .82), (-.28, -.02)], finish)


def balusters(m, S, x0, x1, finish=STONE, pitch=.36, r=.095, posts=(), wide=.75, square=False):
    for a, b in between_posts(S, x0, x1, posts, wide):
        S.bar(m, a, b, -.30, .06, -.02, .17, finish)
        S.beam(m, a, b, [(.06, .80), (.12, .86), (.12, .96), (-.12, 1.0), (-.36, .96), (-.36, .86), (-.30, .80)], finish)
        k = [(r * 1.05, .02), (r * .7, .09), (r * 1.25, .24), (r * .55, .48), (r * 1.05, .60)]
        S.stamp(m, made(lambda m_, F: m_.lathe((0, 0, 0), k, 4 if square else 6, finish)), even(a, b, pitch), -.12, .17)
    for v in posts:
        if x0 + 1 < v < x1 - 1:
            S.bar(m, v - wide / 2, v + wide / 2, -.36, .12, -.02, .98, finish)
            S.bar(m, v - wide / 2 - .06, v + wide / 2 + .06, -.42, .18, .95, 1.10, finish)


def openwork(m, S, x0, x1, finish=STONE, posts=(), wide=.8, high=.98):
    """A stone parapet with round holes that touch each other: that of the Pont Louis-Philippe and the Pont au Change."""
    for a, b in between_posts(S, x0, x1, posts, wide):
        n = max(int((b - a) / .62), 1)
        w = (b - a) / n

        def one(m_, F):
            hole = shapely.union_all([Point(s * w * .16, .48 + t * w * .16).buffer(w * .19, quad_segs=3) for s in (-1, 1) for t in (-1, 1)])
            m_.relief(F, box(-w / 2, 0, w / 2, .84).difference(hole), -.22, 0, finish, back=True)
        S.stamp(m, made(one), even(a, b, w), 0.0, 0.0)
        S.beam(m, a, b, [(.08, .82), (.12, .88), (.12, .97), (-.12, 1.0), (-.36, .97), (-.36, .88), (-.30, .82)], finish)
    for v in posts:
        if x0 + 1 < v < x1 - 1:
            S.bar(m, v - wide / 2, v + wide / 2, -.38, .14, -.02, 1.08, finish)


def iron_rail(m, S, x0, x1, kind="bars", finish=IRON, high=1.02, pitch=2.0):
    """Iron: bars; crosses; hoops (small arches, those of the 19th century); tubes (four thin lines, those of the 1950s and later)."""
    S.bar(m, x0, x1, -.10, .02, high - .05, high, finish)
    S.bar(m, x0, x1, -.07, -.01, .10, .14, finish)
    both = lambda m_, F, q: m_.relief(F, q, -.05, -.02, finish, back=True, sides=False)
    xs = even(x0, x1, pitch)
    w = (x1 - x0) / len(xs)
    from shapely.geometry import LineString
    line = lambda *p: LineString(p).buffer(.016, cap_style="flat", quad_segs=1)

    def one(m_, F):
        m_.block(F, -w / 2 - .03, -w / 2 + .03, 0, high, -.08, 0, finish)
        x = np.linspace(-w / 2, w / 2, int(round(w / .125)) + 1)[1:-1]
        if kind == "bars":
            q = shapely.union_all([box(v - .012, .12, v + .012, high - .04) for v in x])
        elif kind == "slats":
            q = shapely.union_all([box(v - .045, .12, v + .045, high - .04) for v in even(-w / 2, w / 2, .25)])
        elif kind == "tubes":
            q = shapely.union_all([box(-w / 2, y, w / 2, y + .035) for y in (.32, .50, .68, .84)])
        elif kind == "cross":
            v = np.linspace(-w / 2, w / 2, int(round(w / .5)) + 1)
            q = shapely.union_all([*[line((a, .14), (b, high - .24)) for a, b in zip(v[:-1], v[1:])], *[line((b, .14), (a, high - .24)) for a, b in zip(v[:-1], v[1:])], box(-w / 2, high - .24, w / 2, high - .20),
                *[Point((a + b) / 2 + s * (b - a) / 4, high - .12).buffer(.07, quad_segs=3).difference(Point((a + b) / 2 + s * (b - a) / 4, high - .12).buffer(.045, quad_segs=3)) for a, b in zip(v[:-1], v[1:]) for s in (-1, 1)]])
        else:
            v = np.linspace(-w / 2, w / 2, int(round(w / .33)) + 1)
            q = shapely.union_all([*[round_top(b - a + .016, high - .22, (a + b) / 2, .14, 4).boundary.buffer(.014, quad_segs=1) for a, b in zip(v[:-1], v[1:])], *[Point(a, .30).buffer(.055, quad_segs=2) for a in v[1:-1]], box(-w / 2, high - .10, w / 2, high - .07)])
        both(m_, F, q)
    S.stamp(m, made(one), xs, 0.0, 0.0)


def cast_rail(m, S, x0, x1, posts, finish=LV.PAINT):
    """The Pont Alexandre III: slim balusters of cast iron, painted like stone, between the feet of the lamps (street_things.py puts them there)."""
    balusters(m, S, x0, x1, finish, .30, .085, posts, .62)


# --- Below the edge --------------------------------------------------------------------------------------------------------------------------------

def cornice(m, S, x0, x1, out=.42, high=.42, finish=STONE, blocks=0.0):
    S.beam(m, x0, x1, [(.02, -high - .12), (out * .35, -high), (out * .45, -high * .72), (out, -high * .45), (out, -.06), (out * .9, .0), (.02, .02)], finish)
    if blocks:
        S.stamp(m, made(lambda m_, F: m_.block(F, -blocks * .24, blocks * .24, -high * .95, -high * .45, 0, out * .86, finish)), even(x0, x1, blocks), 0.0, 0.0)


def mask(luck, finish=STONE):
    """A face from the woods, on the end of a bracket: no two of the Pont Neuf's 381 are alike, here there are six."""
    g = np.random.default_rng(luck)
    j = lambda a=.02: g.uniform(-a, a)

    def draw(m, F):
        # The bracket: a scroll from the wall up to the cornice.
        m.strip(F, -.17, .17, [(.02, -.72), (.16, -.70), (.22, -.60), (.20, -.46), (.34, -.34), (.56, -.22), (.62, -.08), (.62, .0), (.02, .0)], finish)
        c = np.array([0, -.98])
        w = .19 + j(.015)
        b = lambda x, y, z, *s: m.buds(F.at([[x, c[1] + y]], [z]), s, finish)
        b(0, .02, .10, w, .17, .27)                                                      # the head
        b(0, .12, .20, w * .85, .06, .06 + j(.01))                                        # brows, eyes, nose, cheeks
        for s in (-1, 1):
            b(s * .075, .045, .245, .040, .02, .028)
            b(s * .10, -.04, .21, .06, .05, .055)
            b(s * (w + .02), .02, .08, .035, .05, .09)
        b(0, .0, .29, .035, .05, .085)
        b(0, -.105, .235, .075 + j(.02), .03, .035)                                       # the mouth, open
        if luck % 3:
            for x in (-.1, -.035, .035, .1):
                b(x, -.23 - .05 * (abs(x) < .05), .16, .045, .06, .11 + j(.02))           # a beard
        else:
            b(0, -.19, .18, .07, .06, .06)
        for k in np.linspace(-1, 1, 5 if luck % 2 else 7):                                # leaves or hair
            b(k * w, .26 - .10 * k * k, .12, .055, .07, .09)
        if luck % 4 == 1:
            for s in (-1, 1):
                b(s * .15, .33, .12, .035, .035, .12)                                     # horns
    return made(draw)


MASKS = []


def masks(m, S, x0, x1, pitch=1.6, first=0):
    if not MASKS:
        MASKS.extend(mask(k) for k in range(6))
    xs = even(x0, x1, pitch)
    for k in range(6):
        sel = xs[(np.arange(len(xs)) * 5 + first + np.arange(len(xs)) // 4) % 6 == k]
        if len(sel):
            S.stamp(m, MASKS[k], sel, 0.0, -.40)


# --- The heads of the piers ----------------------------------------------------------------------------------------------------------------------------

def half_round(m, F, r, profile, finish=STONE, sides=16, stretch=1.0):
    """Half a turned shape in front of a board: profile [(radius, height)]."""
    a = np.linspace(0, math.pi, sides + 1)
    pr = np.array(profile, float)
    P = lambda q: F.at(np.column_stack([q[0] * np.cos(a), np.full(len(a), q[1])]), q[0] * np.sin(a) * stretch)
    N = np.cos(a)[:, None] * F.r + np.sin(a)[:, None] * F.n
    for p, q in zip(pr[:-1], pr[1:]):
        d = q - p
        l = np.hypot(*d)
        if l < 1e-6:
            continue
        n = N * d[1] / l - UP * d[0] / l
        A, B = P(p), P(q)
        m.quads(np.stack([A[:-1], A[1:], B[1:], B[:-1]], axis=1), np.stack([n[:-1], n[1:], n[1:], n[:-1]], axis=1), finish)


def round_head(m, S, x, w, top=3.6, finish=STONE, out=1.0):
    """The usual one: half a drum up to the high water, with a cap of stone."""
    F, r = S.board(x, .02), w / 2 + .12
    y = S.water
    half_round(m, F, r, [(r + .25, y - 1.8), (r + .25, y + .3), (r, y + .5), (r, y + top - .5), (r + .18, y + top - .35), (r + .18, y + top), (r * .8, y + top + .55), (r * .35, y + top + 1.0), (0, y + top + 1.15)], finish, stretch=out)


def column_head(m, S, x, w):
    """The Pont de la Concorde: a fat column that carries the cornice."""
    F, r, y = S.board(x, .02), w / 2 - .05, S.water
    top = float(S.z(x)) - .55
    half_round(m, F, r, [(r + .55, y - 1.8), (r + .55, y + .8), (r + .25, y + .95), (r + .32, y + 1.25), (r + .05, y + 1.45), (r, y + 1.6), (r, y + 2.6), (r * .92, top - 1.0), (r * .99, top - .95), (r * .99, top - .82), (r * .92, top - .78),
        (r * .92, top - .55), (r * 1.1, top - .30), (r * 1.16, top - .2)], sides=20)
    m.block(F, -r * 1.25, r * 1.25, top - .22, top + .15, -.2, r * 1.25)


def pointed_head(m, S, x, w, top=3.6, cap=1.5):
    """A sharp edge against the current, with a pyramid on it."""
    F, y = S.board(x, .02), S.water
    tip = w * .66
    for s in (-1, 1):
        for h0, h1, k in ((y - 1.8, y + .35, 1.12), (y + .35, y + top, 1.0), (y + top, y + top + .28, 1.08)):
            c = F.at(np.array([[s * w / 2 * k, h0], [0, h0], [0, h1], [s * w / 2 * k, h1]]), np.array([0, tip * k, tip * k, 0]))
            n = (F.r * s * tip + F.n * w / 2) / math.hypot(tip, w / 2)
            m.quads([c if s < 0 else c[::-1]], [n], STONE)
        for h, k0, k1 in ((y + .35, 1.12, 1.0), (y + top + .28, 1.08, .92)):
            c = F.at(np.array([[s * w / 2 * k0, h], [0, h], [0, h], [s * w / 2 * k1, h]]), np.array([0, tip * k0, tip * k1, 0]))
            m.quads([c], [UP], STONE)
        c = F.at(np.array([[s * w / 2 * .92, y + top + .28], [0, y + top + .28], [0, y + top + .28 + cap]]), np.array([0, tip * .92, 0]))
        n = np.cross(c[1] - c[0], c[2] - c[0])
        n *= np.sign(n @ (F.n + UP)) / np.linalg.norm(n)
        m.add([c], [n], STONE)


def bay(m, S, x, w, floors):
    """The Pont Neuf: half a tower on each pier that carries a round bay with a bench."""
    F, r, y = S.board(x, .02), w / 2 + .55, S.water
    z = float(S.z(x))
    half_round(m, F, r, [(w / 2 + .5, y - 1.8), (w / 2 + .5, y + .5), (w / 2 + .1, y + .8), (w / 2 + .1, y + 2.6), (w / 2 + .4, y + 2.9), (w / 2 + .4, y + 3.15), (w / 2 + .1, y + 3.3), (w / 2 + .1, z - 3.0), (r, z - 2.5), (r, z - .5)], sides=18)
    a = np.linspace(0, math.pi, 19)
    half_round(m, F, r, [(r, z - .52), (r + .22, z - .42), (r + .28, z - .30), (r + .62, z - .18), (r + .62, z + .04), (r + .10, z + .08), (r + .10, z + .82), (r + .20, z + .88), (r + .20, z + .98), (r - .06, z + 1.03), (r - .30, z + .98)], sides=18)
    ring = lambda q, h: F.at(np.column_stack([q * np.cos(a), np.full(len(a), h)]), q * np.sin(a))
    inner = -(np.cos(a)[:, None] * F.r + np.sin(a)[:, None] * F.n)
    A, B = ring(r - .28, z - .02), ring(r - .28, z + .98)
    m.quads(np.stack([A[1:], A[:-1], B[:-1], B[1:]], axis=1), np.stack([inner[1:], inner[:-1], inner[:-1], inner[1:]], axis=1), STONE)
    A, B = ring(r - .30, z + .42), ring(r - .78, z + .42)                                                # the bench
    m.quads(np.stack([A[:-1], A[1:], B[1:], B[:-1]], axis=1), np.tile(UP, (len(a) - 1, 1)), STONE)
    C = ring(r - .74, z - .02)
    m.quads(np.stack([C[1:], C[:-1], B[:-1], B[1:]], axis=1), np.stack([inner[1:], inner[:-1], inner[:-1], inner[1:]], axis=1), STONE)
    c = ring(r - .28, z + .015)
    middle = F.at([0, z + .015], -.5)
    t = np.stack([np.tile(middle, (len(a) - 1, 1)), c[:-1], c[1:]], axis=1)
    m.add(t, np.tile(UP, (len(t), 1)), STONE)
    floors.append(np.concatenate([t, t[:, 2:]], axis=1))
    low, high = ring(r - .05, z - .2), ring(r - .05, z + 1.0)
    floors.append(np.stack([low[:-1], low[1:], high[1:], high[:-1]], axis=1))
    if not MASKS:
        MASKS.extend(mask(k) for k in range(6))
    for k, t in enumerate(np.linspace(.22, math.pi - .22, 5)):                                           # masks go around it
        d = F.r * math.cos(t) + F.n * math.sin(t)
        p = F.at([0, z - .40], 0) + d * r
        R = np.array([np.cross(UP, d), -d, UP])
        for q, n, f in MASKS[(int(abs(x)) + k * 5) % 6]:
            m.add((q.reshape(-1, 3) @ R + p).reshape(-1, 3, 3), (n.reshape(-1, 3) @ R).reshape(-1, 3, 3), f)
    for s in (-1, 1):                                                                                      # a lamp on both corners
        lamp(m, F.at([s * (r + .15), z + 1.0], .1), 2.9)
        m.block(F, s * (r + .15) - .3, s * (r + .15) + .3, z - .02, z + 1.02, -.4, .3)


def lamp(m, at, high=3.0, arms=0, finish=CAST):
    """A lamp of the city with a lantern of four panes. Its light at night is only its own: that of the street comes from street_things.py."""
    k = high / 3.0
    m.lathe(at, [(.20 * k, 0), (.20 * k, .14 * k), (.13 * k, .22 * k), (.15 * k, .5 * k), (.07 * k, .62 * k), (.055 * k, 1.5 * k), (.09 * k, 1.56 * k), (.05 * k, 1.64 * k), (.045 * k, 2.15 * k), (.10 * k, 2.22 * k), (.12 * k, 2.28 * k)], 8, finish)
    at = np.array(at, float)
    heads = [np.zeros(3)] if not arms else [np.array([math.cos(a), math.sin(a), -.35]) * [.62 * k, .62 * k, k] for a in np.arange(arms) * 2 * math.pi / arms] + [np.array([0, 0, .25 * k])]
    for h in heads:
        p = at + UP * 2.28 * k + h
        m.lathe(p, [(.10 * k, 0), (.20 * k, .42 * k)], 6, MF.LANTERN, True)
        m.lathe(p, [(.23 * k, .42 * k), (.15 * k, .56 * k), (.05 * k, .62 * k), (.05 * k, .70 * k), (0, .74 * k)], 6, finish)
        if arms and np.hypot(*h[:2]) > .1:
            limb(m, [at + UP * 1.7 * k, at + UP * 1.62 * k + h * [.6, .6, 0], p - UP * .22 * k, p], [.04 * k, .035 * k, .03 * k, .06 * k], finish, 5)


def wreath(m, S, x, r, h, inside="N", finish=STONE):
    """A round wreath on the wall over a pier with a letter, an eagle or a rose in it. h: how far its middle lies below the sidewalk."""
    F = S.board(x, .03, -h)
    t = np.linspace(0, 2 * math.pi, 25)
    limb(m, F.at(np.column_stack([r * np.cos(t), r * np.sin(t)]), np.full(25, .05)), np.full(25, r * .11), finish, 5)
    a = np.arange(30) * 2 * math.pi / 30
    m.buds(F.at(np.column_stack([r * np.cos(a), r * np.sin(a)]), np.full(30, .06)), (r * .15, r * .13, r * .15), finish)
    m.buds(F.at([[-.25 * r, -1.12 * r], [.25 * r, -1.12 * r], [-.42 * r, -1.35 * r], [.42 * r, -1.35 * r]], [.05] * 4), (r * .14, r * .08, r * .22), finish)
    if inside == "N":
        q = shapely.union_all([box(-.46 * r, -.5 * r, -.26 * r, .5 * r), box(.26 * r, -.5 * r, .46 * r, .5 * r), Polygon([(-.46 * r, .5 * r), (-.2 * r, .5 * r), (.46 * r, -.5 * r), (.2 * r, -.5 * r)])])
        m.relief(F, q, 0, .12, finish)
        m.buds(F.at([[k * r * .28, r * 1.22 + (.12 * r if k == 0 else 0)] for k in (-1, 0, 1)], [.06] * 3), (r * .14, r * .08, r * .2), finish)              # its crown
        m.block(F, -.45 * r, .45 * r, r * 1.0, r * 1.14, 0, .14, finish)
    elif inside == "eagle":                                                                                  # that of the Empire: its wings hang down, and it stands on a thunderbolt
        half = [(0, .42), (.14, .40), (.30, .62), (.50, .68), (.66, .50), (.74, .16), (.80, -.52), (.64, -.34), (.60, -.62), (.48, -.36), (.42, -.58), (.30, -.30), (.24, -.44), (.18, -.70), (0, -.62)]
        m.relief(F, Polygon([(x * r, y * r) for x, y in half] + [(-x * r, y * r) for x, y in half[::-1]]).buffer(0), 0, .13, finish)
        for e in (-1, 1):
            limb(m, F.at(np.array([[e * .12, .34], [e * .28, .56], [e * .50, .62], [e * .64, .44], [e * .72, .10]]) * r, np.full(5, .14)), np.array([.10, .13, .13, .11, .06]) * r, finish, 5)
            for x0, x1, y0, y1 in ((.34, .32, .45, -.26), (.48, .48, .45, -.32), (.60, .62, .36, -.36), (.70, .76, .1, -.44)):
                limb(m, F.at(np.array([[e * x0, y0], [e * x1, y1]]) * r, [.14, .14]), np.array([.06, .045]) * r, finish, 4)
        m.buds(F.at(np.array([[0, .02], [0, .56], [.12, .64]]) * r, [.16, .20, .24]), np.array([[.24, .18, .50], [.13, .13, .20], [.13, .09, .07]]) * r, finish)
        limb(m, F.at(np.array([[-.62, -.80], [0, -.74], [.62, -.80]]) * r, [.12, .16, .12]), np.array([.05, .13, .05]) * r, finish, 5)
    else:
        for k in range(8):
            m.relief(F, Point(r * .43 * math.cos(k * math.pi / 4), r * .43 * math.sin(k * math.pi / 4)).buffer(r * .19, 3), 0, .12, finish)
        m.relief(F, Point(0, 0).buffer(r * .24, 3), 0, .2, finish)


# --- Bridges with something of their own -----------------------------------------------------------------------------------------------------------------------

def alexandre(m, L, sides, solid):
    """Garlands of bronze below the edge, a shield between two river women in the middle of both sides, four great lamps with children and four lions."""
    P = LV.PAINT
    for S in sides:
        a, b = -53.5, 53.5                                                                              # the arch of 1900; ours reaches over both quays
        S.beam(m, S.x0, S.x1, [(.02, -.62), (.12, -.55), (.16, -.34), (.40, -.22), (.42, -.06), (.36, .0), (.02, .0)], P)
        xs = np.linspace(a, b, 25)
        for x0, x1 in zip(xs[:-1], xs[1:]):
            if abs(x0 + x1) < 8:
                continue
            t = np.linspace(0, 1, 9)
            limb(m, S.at(x0 + (x1 - x0) * t, .24, -.68 - 1.0 * np.sin(t * math.pi)), .07 + .15 * np.sin(t * math.pi) ** .7, BRONZE, 6)
            for t in (.3, .5, .7):
                m.buds(S.at(x0 + (x1 - x0) * t, .38, -.72 - 1.0 * math.sin(t * math.pi)), (.24, .2, .2), BRONZE)

        def shell(m_, F):
            m_.buds(F.at([[0, -.56], [0, -.80], [-.2, -.50], [.2, -.50]], [.2] * 4), ((.26, .18, .24), (.17, .15, .2), (.16, .12, .16), (.16, .12, .16)), BRONZE)
            limb(m_, F.at([[0, -.8], [.02, -1.2], [0, -1.7]], [.2, .22, .2]), (.12, .10, .03), BRONZE, 5)
            m_.buds(F.at([0, -.42], .3), (.10, .08, .10), GOLD)
        S.stamp(m, made(shell), [x for x in xs if abs(x) > 3.6], .0, .0)
        # The middle: the arms of Paris (the other side has those of Saint Petersburg), and a nymph leaning on each side.
        F = S.board(0, .1, 0)
        q = Polygon([(-1.05, 1.0), (1.05, 1.0), (1.05, -.3), (.7, -1.0), (0, -1.6), (-.7, -1.0), (-1.05, -.3)])
        m.relief(F, q, 0, .5, BRONZE)
        m.relief(F, q.difference(q.buffer(-.16)), .5, .62, BRONZE)
        m.relief(F, box(-.7, -.55, .7, -.25).union(box(-.1, -.3, .1, .6)), .5, .60, BRONZE)
        for k in (-1, 0, 1):
            m.block(F, k * .62 - .24, k * .62 + .24, 1.0, 1.42 + .25 * (k == 0), .05, .5, BRONZE)
        for s in (-1, 1):
            figure(m, F, s * 2.55, -1.75, .55, 2.9, "river_woman", BRONZE, whole=True, flip=s > 0)
            t = np.linspace(0, 1, 9)
            limb(m, F.at(np.column_stack([s * (.6 + 4.6 * t), -1.75 - .35 * np.sin(t * 5)]), .55 - .3 * t), .34 - .2 * t, BRONZE, 6)
            limb(m, F.at(np.column_stack([s * (.9 + 3.2 * t), -2.0 - .25 * np.cos(t * 6)]), np.full(9, .75)), .20 - .12 * t, BRONZE, 5)
        for s in (-1, 1):
            great_lamp(m, S, s * 57.0)
            x = s * 63.6
            F = S.board(x, -.2, 0)
            G_ = Frame(F.at([0, 0], 0), F.r * s)
            block_with(m, G_, .85, 1.5, 1.35)
            figure(m, G_, -.1, 1.35, 0, 2.0, "lion_walk", STONE, whole=True)
            figure(m, G_, .55, 1.35, .75, 2.5, "putto", STONE, whole=True)


def great_lamp(m, S, x):
    """By Gauquie, 1900: four children dance around the foot of a column with five lanterns. Its block goes on down as the head of the arch."""
    F = S.board(x, -.3, 0)
    whole(m, F, -1.5, 1.5, S.water - 1.6 - float(S.z(x)), .6, -1.25, 1.25)
    whole(m, F, -1.3, 1.3, .6, 1.75, -1.05, 1.05)
    for n, w, z in ((F.n, 1.3, 1.05), (F.r, 1.05, 1.3), (-F.n, 1.3, 1.05), (-F.r, 1.05, 1.3)):
        H = Frame(F.at([0, 0], 0), n)
        m.ledge(H, -w, w, 1.52, .3, z, .22)
        m.ledge(H, -w - .2, w + .2, .42, .24, z + .2, .08)
        m.ledge(H, -w - .2, w + .2, -.12, .14, z + .2, .08)
    at = F.at([0, 1.8], 0)
    B = BRONZE
    m.lathe(at, [(1.0, 0), (1.0, .1), (.8, .2), (.5, .45), (.36, .8), (.27, 1.2), (.24, 2.3), (.38, 2.42), (.40, 2.6), (.30, 2.75), (.20, 2.85), (.16, 3.7), (.30, 3.85), (.14, 3.95)], 12, B)
    for k in range(4):
        d = F.n * math.cos(k * math.pi / 2 + .5) + F.r * math.sin(k * math.pi / 2 + .5)
        H = Frame(at + d * .72, d)
        figure(m, H, 0, .16, 0, 3.1, "putto", B, whole=True, flip=k % 2 == 0)
        b = k * math.pi / 2 + .5
        t = np.linspace(0, math.pi / 2, 7)
        limb(m, at + np.outer(np.cos(b + t), F.n) * .95 + np.outer(np.sin(b + t), F.r) * .95 + np.outer(1.15 - .5 * np.sin(2 * t), UP), .05 + .07 * np.sin(2 * t), B, 5)
        m.buds(at + d * .9 + UP * .15, (.4, .4, .22), B)
    for k in range(5):
        d = F.n * math.cos(k * math.pi / 2) + F.r * math.sin(k * math.pi / 2) if k < 4 else np.zeros(3)
        p = at + d * 1.0 + UP * (3.45 if k < 4 else 3.95)
        if k < 4:
            limb(m, [at + UP * 2.7 + d * .15, at + d * .5 + UP * 2.62, at + d * .92 + UP * 2.85, at + d * 1.05 + UP * 3.2, p], [.10, .09, .08, .07, .12], B, 6)
            limb(m, [at + UP * 2.9 + d * .1, at + d * .35 + UP * 3.2, at + d * .22 + UP * 3.6], [.06, .05, .02], B, 5)
        w = 1.0 if k < 4 else 1.5
        m.lathe(p, [(.12 * w, 0), (.25 * w, .22 * w), (.29 * w, .42 * w), (.24 * w, .62 * w)], 8, MF.LANTERN)
        m.lathe(p, [(.13 * w, -.05), (.14 * w, .04)], 8, B)
        m.lathe(p + UP * .60 * w, [(.29 * w, 0), (.27 * w, .07), (.13 * w, .2 * w), (.05, .3 * w), (.07, .38 * w), (0, .5 * w)], 8, B)


def iena(m, L, sides, solid):
    """Four horsemen on tall blocks at its ends: a Gaul, a Roman, a Greek and an Arab, who lead their horses."""
    for i, S in enumerate(sides):
        for s in (-1, 1):
            x = (S.x1 + 2.2) if s > 0 else (S.x0 - 2.2)
            F = Frame(S.at(x, -.4) * [1, 1, 0] + UP * float(S.z(x)), S.r * s)
            block_with(m, F, 1.35, 2.3, 3.4)
            figure(m, F, -.15, 3.4, .1, 3.1, "horse_walk", STONE, whole=True, flip=(i + (s > 0)) % 2 == 0)
            figure(m, F, .85, 3.4, .75, 2.7, ("soldier", "knight", "youth", "groom")[i * 2 + (s > 0)], STONE, whole=True)


def block_with(m, F, half, deep, high, low=-3.0, finish=STONE):
    """A block for a statue: F looks where the statue does."""
    whole(m, F, -half, half, low, high, -deep, deep, finish)
    for n, w, z in ((F.n, half, deep), (-F.n, half, deep), (F.r, deep, half), (-F.r, deep, half)):
        H = Frame(F.at([0, 0], 0), n)
        m.ledge(H, -w - .05, w + .05, high - .35, .35, z, .22, finish)
        m.ledge(H, -w - .05, w + .05, 0, .45, z, .16, finish)
        q = box(-w + .3, .8, w - .3, high - .7)
        if q.area > .5 and q.bounds[2] > q.bounds[0]:
            m.relief(H, q.difference(q.buffer(-.08, join_style="mitre")), z, z + .05, finish)


def carrousel(m, L, sides, solid):
    """Petitot's four seated figures of 1846, taken over from the bridge before, and Subes's lamps that rise at night."""
    for i, S in enumerate(sides):
        for s in (-1, 1):
            x = (S.x1 + .6) if s > 0 else (S.x0 - .6)
            F = Frame(S.at(x, -.9) * [1, 1, 0] + UP * float(S.z(x)), S.r * s)
            block_with(m, F, 1.35, 1.6, 3.6)
            figure(m, F, 0, 3.6, .1, 5.0, ("seated_gown", "seated_robe", "seated_gown", "seated_robe")[i * 2 + (s > 0)], STONE, whole=True, flip=i == 1)
            q = x - s * 7.0
            at = S.at(q, -.9)
            m.lathe(at, [(.75, 0), (.75, .5), (.45, .8), (.32, 1.4), (.30, 6.8), (.36, 7.0), (.22, 7.1), (.20, 11.8)], 12, CAST)
            m.lathe(at + UP * 11.8, [(.22, 0), (.5, .3), (.55, 1.6), (.42, 1.9)], 10, MF.LANTERN)
            m.lathe(at + UP * 13.7, [(.5, 0), (.3, .25), (0, .6)], 10, CAST)


def mirabeau(m, L, sides, solid):
    """Injalbert's four figures of bronze, 1895: Paris, Commerce, Shipping and Plenty, each at the bow of a boat."""
    for i, S in enumerate(sides):
        for k, x in enumerate(S.piers):
            y = S.water
            F = S.board(x, .02)
            w = L.pier * .55
            a = np.linspace(0, 1, 9)
            half = w * (1 - a ** 2.2)                                                                    # the bow
            out = 5.2 * a
            for s in (-1, 1):
                rows = [F.at(np.column_stack([s * half * f, np.full(9, h)]), out * g) for h, f, g in ((y - 1.6, .55, .8), (y + 1.2, .85, .95), (y + 2.6, 1.0, 1.0))]
                for A, B in zip(rows[:-1], rows[1:]):
                    q = np.stack([A[:-1], A[1:], B[1:], B[:-1]], axis=1)
                    n = np.cross(q[:, 1] - q[:, 0], q[:, 3] - q[:, 0])
                    n *= np.sign(n @ F.r * s)[:, None] / np.linalg.norm(n, axis=1)[:, None]
                    m.quads(q, n, STONE)
                top = rows[-1]
                for d0, d1, h in ((.0, .18, .0),):
                    c = top + F.r * s * .1
                    m.quads(np.stack([c[:-1], c[1:], c[1:] + UP * .35, c[:-1] + UP * .35], axis=1), np.tile(F.r * s, (8, 1)), VERDIGRIS)
            deck = F.at(np.concatenate([np.column_stack([-half, np.full(9, y + 2.6)]), np.column_stack([half, np.full(9, y + 2.6)])[::-1]]), np.concatenate([out, out[::-1]]))
            m.add(np.stack([np.repeat(deck[:1], 16, axis=0), deck[1:-1], deck[2:]], axis=1), np.tile(UP, (16, 1)), STONE)
            m.buds(F.at([[0, y + 2.9], [0, y + 3.4], [0, y + 2.4]], [4.9, 5.2, 5.1]), ((.35, .5, .5), (.25, .3, .35), (.3, .35, .4)), VERDIGRIS)
            if k == 0:
                figure(m, F, 0, y + 2.6, 2.4, 4.4, ("gown_raise", "victory")[i], VERDIGRIS, whole=True)
            else:
                figure(m, F, 0, y + 2.6, 2.2, 3.9, ("nymph_urn", "seated_raise")[i], VERDIGRIS, whole=True)


def invalides(m, L, sides, solid):
    """A Victory on the middle pier of both sides, 1856, and arms on the others."""
    for i, S in enumerate(sides):
        mid = min(S.piers, key=abs)
        for x in S.piers:
            F = S.board(x, .02)
            top, y = float(S.z(x)), S.water
            if x == mid:
                m.block(F, -1.1, 1.1, y + 3.8, y + 5.0, 0, 1.6)
                figure(m, F, 0, y + 5.0, .8, max(top - y - 4.6, 3.0), "victory", STONE, whole=True, flip=i == 1)
            else:
                m.block(F, -1.0, 1.0, y + 3.8, y + 4.5, 0, 1.2)
                FR.trophy(m, F, 0, y + 4.5, .4, max(top - y - 5.2, 2.0))


def hakeim(m, L, sides, solid):
    """Wederkinch's boatmen and smiths on the piers; slender columns in pairs below the metro, a lamp in every bay; and Coutan's gate of stone on the island that the trains pass over (1905)."""
    G_ = GREY_GREEN
    for i, S in enumerate(sides):
        for k, x in enumerate(S.piers[:2] + S.piers[-2:]):
            F, y = S.board(x, .02), S.water
            half_round(m, F, 1.9, [(2.2, y - 1.8), (2.2, y + .4), (1.9, y + .6), (1.9, y + 1.9), (2.1, y + 2.0), (2.1, y + 2.35), (0, y + 2.5)], stretch=1.1)
            top = float(S.z(x)) - .02
            q = Polygon([(-1.7, y + 2.3), (1.7, y + 2.3), (3.2, top), (-3.2, top)])
            m.relief(F, q, -.2, .10, G_)
            shield = Polygon([(-.75, y + 5.1), (.75, y + 5.1), (.8, y + 4.0), (.45, y + 3.0), (0, y + 2.6), (-.45, y + 3.0), (-.8, y + 4.0)])
            m.relief(F, shield, .1, .85, G_)
            m.relief(F, shield.difference(shield.buffer(-.14)), .85, .95, G_)
            for u in (-1, 0, 1):
                m.block(F, u * .45 - .18, u * .45 + .18, y + 5.1, y + 5.5 + .2 * (u == 0), .15, .8, G_)
            for e, who in ((-1, "atlas"), (1, "push" if (i + k) % 2 else "coat_worker")):
                figure(m, F, e * 1.45, y + 2.55, .75, 3.0, who, G_, whole=True, flip=e < 0)
            t = np.linspace(0, 1, 8)
            for e in (-1, 1):                                                                            # ropes and leaves around their feet
                limb(m, F.at(np.column_stack([e * (.4 + 3.0 * t), y + 2.75 + .25 * np.sin(t * 6)]), .8 - .5 * t), .30 - .18 * t, G_, 5)
    # Below the metro.
    import metro as MT
    line = next(l for l in MT.LINES if l.bare)
    if line.tracks is None:
        line.read()
    T_ = next(t for t in line.tracks if t.bare)
    A, B = sides
    gate = T_.path.project(Point((A.c + B.c) / 2 + A.r[:2] * np.mean(A.piers[2:4])))
    deck = lambda s: float(heights(L.levels, T_.at([s], 0, 0)[:, :2])[0])

    def column(m_, F):                                                                                     # hangs down from the girder: 0 is its top
        m_.lathe((0, 0, -4.9), [(.36, 0), (.36, .35), (.28, .42), (.27, .95), (.32, 1.0), (.19, 1.1), (.155, 3.6), (.21, 3.66), (.21, 3.75), (.16, 3.8), (.20, 4.2), (.34, 4.5), (.38, 4.6), (.38, 4.9)], 8, G_)
        for e in (-1, 1):
            t = np.linspace(0, math.pi / 2, 6)
            c = np.column_stack([e * (.12 + 1.25 * (1 - np.cos(t))), -1.15 + 1.1 * np.sin(t)])
            rib = np.concatenate([c, [[e * 1.37, -.0], [e * .1, -.0]]])
            m_.relief(F, Polygon(rib).difference(Polygon(rib).buffer(-.10)), -.05, .05, G_, back=True)
            m_.relief(F, Polygon(rib).buffer(-.08), -.012, .012, G_, back=True, sides=False)
    proto = made(column)
    lantern = made(lambda m_, F: (m_.lathe((0, 0, -1.9), [(0, 0), (.13, .05), (.24, .5), (.26, .56)], 6, MF.LANTERN, True), m_.lathe((0, 0, -1.34), [(.28, 0), (.12, .2), (.03, .3), (.03, 1.34)], 6, G_, True)))
    places = [s for s in np.arange(T_.bare[0], T_.bare[1] + .1, 6.0) if abs(s - gate) > 8.5]
    for s in places:
        c = T_.at([s, s + .1], 0, 0)[:, :2]
        d = np.append((c[1] - c[0]) / .1, 0)
        R = np.array([d, np.cross(UP, d), UP])
        for side in (-1, 1):
            p = T_.at([s], side * 3.15, -1.12)[0]
            for q, n, f in proto:
                m.add((q.reshape(-1, 3) @ R + p).reshape(-1, 3, 3), (n.reshape(-1, 3) @ R).reshape(-1, 3, 3), f)
            foot = float(heights(L.levels, p[None, :2])[0])
            F = Frame((*p[:2], 0), np.cross(UP, d) * side)
            low = p[2] - 4.9
            if low > foot - .1:
                for a in (0, 1):
                    m.block(Frame((*p[:2], 0), F.n * (1 - 2 * a)), -.4, .4, foot - .2, low + .05, -.4, .4, G_)
            w = .3
            box_ = [F.at(np.array([[a, foot - .3], [b, foot - .3], [b, foot + 1.6], [a, foot + 1.6]]), z) for a, b, z in ((-w, w, w), (w, -w, -w))]
            side_ = [np.stack([a, b, c_, e_]) for a, b, c_, e_ in ((box_[0][1], box_[1][0], box_[1][3], box_[0][2]), (box_[1][1], box_[0][0], box_[0][3], box_[1][2]))]
            solid.append(np.stack([*box_, *side_]))
        p = T_.at([s + 3], 0, -1.12)[0]
        if abs(s + 3 - gate) > 8:
            for q, n, f in lantern:
                m.add((q.reshape(-1, 3) @ R + p).reshape(-1, 3, 3), (n.reshape(-1, 3) @ R).reshape(-1, 3, 3), f)
    # The gate.
    o = T_.at([gate], 0, 0)[0]
    c = T_.at([gate - 1, gate + 1], 0, 0)[:, :2]
    d = np.append((c[1] - c[0]) / 2, 0)
    d /= np.linalg.norm(d)
    left, z0, top = np.cross(UP, d), deck(gate) - .3, o[2] + 1.0
    foot = Frame((*o[:2], 0), left)
    for n, half, z, w in ((left, 6.9, 4.75, 6.6), (-left, 6.9, 4.75, 6.6), (d, 4.75, 6.9, 5.2), (-d, 4.75, 6.9, 5.2)):
        F = Frame((*o[:2], 0), n)
        hole = round_top(w, top - 2.2 - z0, 0, z0 - .5, 10)
        shape = box(-half, z0, half, top)
        m.relief(F, shape.difference(hole), z - 1.35, z, back=True)
        m.relief(F, hole.buffer(.55).difference(hole).intersection(box(-9, z0 + .1, 9, top - .4)), z, z + .12)
        for y in np.arange(z0 + 1.2, top - 1.6, .62):                                                        # rusticated corners
            for e in (-1, 1):
                m.block(F, *sorted((e * half, e * (half - .9))), y, y + .52, z, z + .10)
        m.ledge(F, -half, half, z0 + .3, .8, z, .22)
        m.ledge(F, -half, half, top - 1.0, .5, z, .55)
        m.block(F, -half - .1, half + .1, top - .5, top + .55, z - .5, z + .1)
        m.ledge(F, -half - .1, half + .1, top + .4, .25, z + .1, .12)
        m.relief(F, Polygon([(-.35, top - 2.2), (.35, top - 2.2), (.5, top - .9), (-.5, top - .9)]), z, z + .45)
        if half > 5:
            for e in (-1, 1):
                m.block(F, e * 5.2 - .7, e * 5.2 + .7, z0 + 1.5, z0 + 1.9, z, z + .8)
                figure(m, F, e * 5.2, z0 + 1.9, z + .35, 2.9, ("gown_raise", "gown_rest", "gown_step", "gown_raise")[(e > 0) + 2 * (n @ left > 0)], STONE, whole=True, flip=e > 0)
            FR.trophy(m, F, 0, top + .55, z - .3, 1.5)
    for x in (-1, 1):                                                                                      # what one bumps into: its four feet
        for y in (-1, 1):
            q = [foot.at([x * a, z0], y * b) for a, b in ((3.3, 2.6), (6.9, 2.6), (6.9, 4.75), (3.3, 4.75))]
            solid.append(np.array([[q[k], q[(k + 1) % 4], q[(k + 1) % 4] + UP * 4, q[k] + UP * 4] for k in range(4)]))


SPECIAL = {"PONT ALEXANDRE III": alexandre, "Pont d'Iéna": iena, "PONT DU CARROUSEL": carrousel, "PONT MIRABEAU": mirabeau, "PONT DES INVALIDES": invalides, "PONT DE BIR-HAKEIM": hakeim}

# rail: solid, balusters, openwork, cast, or iron: bars, cross, hoops, tubes. edge: None, plain, blocks (small ones under the cornice), masks. head: None (the usual one of crossings.py), round, pointed, column,
# bay. sign: N, eagle or rose in a wreath above the piers.
STYLE = {
    "PONT DE LA CONCORDE": dict(rail="balusters", edge="blocks", head="column"), "PONT NEUF": dict(rail="solid", edge="masks", head="bay"),
    "PONT ALEXANDRE III": dict(rail="cast", color=GREY), "PONT DE BIR-HAKEIM": dict(rail="slats", color=GREY_GREEN, head="none"),
    "Pont d'Iéna": dict(rail="solid", edge="plain", head="round", sign="eagle"), "PONT DU CARROUSEL": dict(rail="solid", edge="plain", head="round"),
    "PONT ROYAL": dict(rail="solid", edge="plain", head="pointed"), "PONT AU CHANGE": dict(rail="openwork", edge="blocks", head="round", sign="N"),
    "PONT SAINT-MICHEL": dict(rail="openwork", edge="blocks", head="round", sign="N"), "PONT MARIE": dict(rail="solid", edge="plain", head="pointed", niche=True),
    "PONT LOUIS-PHILIPPE": dict(rail="openwork", edge="blocks", head="round", sign="rose"), "PONT DE LA TOURNELLE": dict(rail="solid", edge="plain", head="round"),
    "PONT D'AUSTERLITZ": dict(rail="solid", edge="blocks", head="round"), "PONT DE BERCY": dict(rail="solid", edge="plain", head="round"),
    "PONT DE TOLBIAC": dict(rail="solid", edge="plain", head="round"), "PONT NATIONAL": dict(rail="solid", edge="blocks", head="round"),
    "PETIT PONT CARDINAL LUSTIGER": dict(rail="solid", edge="plain"), "PONT DES INVALIDES": dict(rail="balusters", edge="blocks", head="round"),
    "PONT MIRABEAU": dict(rail="hoops", color=GREY_GREEN), "PONT DE SULLY": dict(rail="hoops", head="round", color=GREY), "PONT NOTRE-DAME": dict(rail="hoops", head="round", color=GREY_GREEN), "PONT D'ARCOLE": dict(rail="cross", color=GREY_GREEN),
    "PONT AU DOUBLE": dict(rail="hoops", color=COPPER), "PONT SAINT-LOUIS": dict(rail="tubes", color=GREY), "PONT DE L'ARCHEVECHE": dict(rail="cross", edge="plain", head="round"), "PONT DES ARTS": dict(rail="cross", head="round", color=SMOKE),
    "PONT DE L'ALMA": dict(rail="tubes", head="none", color=GREY_GREEN), "PLE DEBILLY": dict(rail="hoops", color=BRONZE), "PLE LEOPOLD SEDAR SENGHOR": dict(rail="tubes", color=GREY), "PONT DE GRENELLE-CADETS DE SAUMUR": dict(rail="tubes", color=GREY),
    "PONT DU GARIGLIANO": dict(rail="tubes", color=GREY), "PONT D'ISSY LES MOULINEAUX": dict(rail="tubes", color=GREY), "PONT DE COURBEVOIE": dict(rail="tubes"), "PONT MARECHAL JUIN": dict(rail="tubes"),
    "PONT DE LEVALLOIS": dict(rail="tubes"), "PONT D'ASNIERES": dict(rail="tubes"), "pont de Conflans aval": dict(rail="tubes"), "pont de Conflans amont": dict(rail="tubes"), "PONT D'IVRY": dict(rail="tubes"),
    "PONT DE CHARENTON": dict(rail="tubes"), "passerelle d'Ivry": dict(rail="bars"), "passerelle de Charenton": dict(rail="bars"), "PLE D'ALFORTVILLE": dict(rail="bars"),
    "PONT MORLAND": dict(rail="hoops"), "VOI MAZAS": dict(rail="bars"), "PONT MARIA CASARES": dict(rail="cross"), "pont Hélène Duc": dict(rail="cross"), "pont bernadette lafont": dict(rail="cross"),
    "PLE ARLETTY": dict(rail="cross"), "passerelle Michèle Morgan": dict(rail="cross"), "PLE EMMANUELLE RIVA": dict(rail="cross"), "passerelle Maria Schneider": dict(rail="cross"),
    "passerelle Jane Birkin": dict(rail="cross"), "passerelle Jim Morrison": dict(rail="cross"), "pont Maria Pacôme": dict(rail="hoops"), "R DE CRIMEE": dict(rail="bars"), "R DE L'OURCQ": dict(rail="hoops"),
    "passerelle de la Moselle": dict(rail="cross"), "passerelle de Crimée": dict(rail="cross"), "Boulevard Macdonald, canal Saint-Denis": dict(rail="bars"), "AV CORENTIN CARIOU": dict(rail="bars"),
    "Boulevard Macdonald, canal de l'Ourcq": dict(rail="bars"), "Avenue du Général Leclerc, Pantin": dict(rail="bars"), "PONT DELIZY": dict(rail="tubes")}
X.DRESSED.update({name: "r" + "p" * bool(s.get("head")) for name, s in STYLE.items()})
X.TINTS.update({name: s["color"] for name, s in STYLE.items() if "color" in s})
# Where the bridges without a line of their own in ground.BRIDGE_AXES are, and the second arms (x, z of the game).
HERE = {"PONT DU CARROUSEL": [(-943, -552)], "PONT AU CHANGE": [(71, -248)], "PONT NEUF": [(-364, -236), (-285, -375)], "PONT NOTRE-DAME": [(205, -188)], "PONT MARIE": [(847, 187)], "PONT SAINT-LOUIS": [(507, 192)],
    "PETIT PONT CARDINAL LUSTIGER": [(81, 129)], "PONT AU DOUBLE": [(191, 206)], "PONT SAINT-MICHEL": [(-89, 40)], "PONT D'ARCOLE": [(350, -114)], "PONT DE SULLY": [(887, 527), (1085, 437)]}
SHORT = {}                                                                              # landmark: (name of the bridge, its middle)


def _name(name):
    import unicodedata
    flat = "".join(c if c.isalnum() else "_" for c in unicodedata.normalize("NFD", name.lower()) if unicodedata.category(c) != "Mn")
    for q in ("pont_de_la_", "pont_de_l_", "pont_des_", "pont_du_", "pont_de_", "pont_d_", "pont_", "ple_", "passerelle_"):
        if flat.startswith(q) and len(flat) > len(q) + 2:
            flat = ("foot_" if q in ("ple_", "passerelle_") else "") + flat[len(q):]
            break
    return "bridge_" + "_".join(flat.split("_")[:3]).strip("_")


def _places():
    out = {}
    for name in STYLE:
        spots = [(652000 + x, 6861800 - z) for x, z in HERE[name]] if name in HERE else [tuple(np.mean(G.BRIDGE_AXES[name], axis=0))] if name in G.BRIDGE_AXES else []
        for k, (x, y) in enumerate(spots):
            key = _name(name) + ("" if k == 0 else "_%d" % (k + 1))
            if key in out:                                                              # Boulevard Macdonald crosses two canals
                key += "_" + _name(name.split(" ")[-1])[7:]
            assert key not in out, key
            SHORT[key] = (name, (x, y))
            a, b = G.BRIDGE_AXES[name] if name in G.BRIDGE_AXES else ((x, y), (x + 1, y))
            out[key] = (x, y, math.degrees(math.atan2(b[1] - a[1], b[0] - a[0])) + 90, 28.0, ())
    return out


PLACES = _places()


def layout(name):
    """Of the sheet that its middle lies in, or None where the map ends."""
    import bake as K
    deck, (x, y) = SHORT[name]
    sheet = int((x - K.AREA[0]) // K.SHEET[0]), int((K.AREA[3] - y) // K.SHEET[1])
    r = K.load("ground", *sheet)
    mine = [q for q in r["decks"] if q[2] == deck]
    if not mine:
        return None
    L = X.Layout(r, K.load("levels", *sheet), *min(mine, key=lambda q: q[1].distance(Point(x, y))))
    L.crossed = shapely.union_all([X.over_what(r), r["low"]])
    return L if L.sides else None


def beside(L, S, x0, x1):
    """The pieces between x0 and x1 where the bridge needs a parapet: not where the ground goes on beside it at the same height (the terrace on the island below the Pont de Bir-Hakeim)."""
    x = np.arange(x0 + .25, x1, .5)
    level = np.ones(len(x), bool)
    for o in (1.2, 2.5):
        q = S.at(x, o)[:, :2]
        level &= ~shapely.contains_xy(L.crossed, *q.T) & (np.abs(S.z(x) - T.STEP / 2 - L.levels.at(np.full(len(x), T.UPPER), *q.T)) < .5)
    e = np.flatnonzero(np.diff(np.concatenate([[0], (~level).astype(int), [0]])))
    pieces = [(x0 + a * .5, min(x0 + b * .5, x1)) for a, b in zip(e[::2], e[1::2])]
    return [(a if a > x0 + 1 else x0, b if b < x1 - 1 else x1) for a, b in pieces if b - a > 1.5]


def draw(m, L, solid):
    style = STYLE[L.name]
    sides = [Side(L, s) for s in (0, 1)]
    rail = style["rail"]
    for S in sides:
        x0, x1 = S.x0, S.x1
        w = L.pier
        gaps = [(x0, x1)]
        if style.get("head") == "bay":                                                               # the parapet is open where the bays are
            r = w / 2 + .55
            q = [x0, *[v for p in S.piers for v in (p - r, p + r)], x1]
            gaps = list(zip(q[::2], q[1::2]))
        gaps = [q for a, b in gaps for q in beside(L, S, a, b)]
        posts = [*S.piers, *([p for a, b in S.arches for p in np.linspace(a, b, max(int((b - a) / 9), 1) + 1)[1:-1]] if rail in ("balusters", "openwork") else ())]
        for a, b in gaps:
            if rail == "solid":
                solid_rail(m, S, a, b)
            elif rail == "balusters":
                balusters(m, S, a, b, posts=posts, wide=1.0)
            elif rail == "openwork":
                openwork(m, S, a, b, posts=posts)
            elif rail == "cast":
                cast_rail(m, S, a, b, [p for p in np.linspace(a + 3, b - 3, 14)])
            else:
                iron_rail(m, S, a, b, rail, style.get("color", IRON))
            n = max(int((b - a) / 6), 1)
            x = np.linspace(a, b, n + 1)
            low, high = S.at(x, -.12, -.3), S.at(x, -.12, 1.0)
            solid.append(np.stack([low[:-1], low[1:], high[1:], high[:-1]], axis=1))
        edge = style.get("edge")
        if edge == "masks":
            for a, b in gaps:
                cornice(m, S, a, b, .62, .44)
                masks(m, S, a, b, 1.6, int(a) % 6)
        elif edge:
            cornice(m, S, x0, x1, .45 if edge == "blocks" else .30, .42, blocks=.85 if edge == "blocks" else 0)
        for p in S.piers:
            head = style.get("head")
            if head == "bay":
                bay(m, S, p, w, solid)
            elif head == "column":
                column_head(m, S, p, w)
            elif head == "round":
                round_head(m, S, p, w)
            elif head == "pointed":
                pointed_head(m, S, p, w)
            room = float(S.z(p)) - .6 - (S.water + 4.9)
            if style.get("sign") and room > 1.2:
                r = min(room * .36, w * .42, 1.35)
                wreath(m, S, p, r, .6 + room * .47, style["sign"])
            if style.get("niche") and room > 1.6:
                F = S.board(p, .03)
                y, h, k = S.water + 5.3, min(room - .7, 3.4), min(w * .42, 1.5)
                q = round_top(k, h, 0, y, 5)
                m.relief(F, box(-k / 2 - .75, y - .2, k / 2 + .75, y + h + .15).difference(q), 0, .46)
                m.relief(F, q.buffer(.16).difference(q).intersection(box(-9, y, 9, y + 99)), .46, .54)
                for s in (-1, 1):
                    m.block(F, s * (k / 2 + .5) - .16, s * (k / 2 + .5) + .16, y - .2, y + h, .46, .62)
                m.ledge(F, -k / 2 - .8, k / 2 + .8, y - .45, .28, 0, .66)
                LV.head(m, F.moved(z=.46), "gable", 0, y + h + .1, k + .9, 0)
    if L.name in SPECIAL:
        SPECIAL[L.name](m, L, sides, solid)


def drawn(name):
    L = layout(name)
    m, solid = Model(), []
    if L is not None:
        draw(m, L, solid)
    return m, solid


def build(name, homes, survey, part=0):
    m, _ = drawn(name)
    p, n, f = (np.concatenate(q) for q in (m.p, m.n, m.f))
    ok = np.linalg.norm(np.cross(p[:, 1] - p[:, 0], p[:, 2] - p[:, 0]), axis=1) > 1e-7
    return p[ok], n[ok], f[ok], Polygon(), []


def walks(name):
    """What stops people and cars: the rails, as plain walls, and the floors of the bays."""
    return np.concatenate(drawn(name)[1])
