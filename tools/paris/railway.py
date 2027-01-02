"""Where the trains of the main lines run: assets/paris/railway.bin, for Railway and Terminus (scripts/rail/).

    python railway.py            (half a minute; every bake ends with it, after rails.py)

So far the Gare de Lyon and the line to the south-east, as far as the edge of the map. Everything in the station is measured along its own axes: u along the tracks from the front of the
building, v across them towards Rue de Chalon (`to`, `back`). They come from the station's building (monuments_east.py), and its tracks from a photo of the IGN of 1986.

A way leads from the buffers of a platform out to the edge of the map, in the middle of one track: the rails of a train that leaves, or of one that arrives. Both share the track
along their platform, point for point. In the throat of the station they are drawn by hand over that photo (`OUT`, `IN`), and from there on they follow the two tracks of the register.
Trains keep left, as everywhere in France but in the métro.

The heights come from the finished map, because a train must stand on what one sees: the ground, or the deck of a bridge (`Seen`). They are smoothed a little (`graded`), for a train shows every bump.
`in_the_way` looks for what of the map stands where a train passes: run `python railway.py check` after a bake.
"""
import json
import os
import sys

import numpy as np
import scipy.sparse as sp
import shapely
from scipy import ndimage
from scipy.sparse.linalg import spsolve

import catenary
import gare_de_lyon as GL
import packed
import railway_people as RP
import terminus_signs
import walks

ORIGIN = np.array([652000.0, 6861800.0])        # of the game, in Lambert 93
CHUNK = 200
CORNER = np.array([653979.3, 6860692.0])         # The corner of the station's building (PLACES in monuments_east.py), where u and v begin,
ANGLE = np.radians(320.3)                        # and the direction of its tracks, counted from the east.
ALONG = np.array([np.cos(ANGLE), np.sin(ANGLE)])
ACROSS = np.array([-np.sin(ANGLE), np.cos(ANGLE)])
STEP = 5.0                                       # From point to point of a way (m).
BUFFERS = 58.0                                   # There the tracks begin (u).
RAIL = 10.30                                     # The top of the rails in the station, as the game counts heights (m above the sea - 28),
LEVEL = 455.0                                    # as far as there.
TOP = .26                                        # Elsewhere they lie so high above the ground: their gravel must cover the painted one of the map,
BED = .17                                        # and the gravel so far below their top.
SLEEPERS = .6                                    # From one to the next (m).
BEYOND = 260.0                                   # A way goes on so far behind the edge of the map (m): a train has room there.
APART = 1.9                                      # From the middle of the line to that of each track, as in bake.station_tracks.

# The register's pieces of the line from the throat to the edge of the map, one after the other (their numbers in troncon_de_voie_ferree.json).
LINE = [386, 360, 496, 2482, 527, 2069, 2060, 2065, 2130, 1843, 1855, 1847, 1865, 1862, 1860, 1868, 1922, 1921]
# The way from the throat to where that line begins (u, v).
BEFORE = [(840, 118.7), (853, 122), (865, 123.9), (890, 131.7), (906, 136.8), (934, 144.9)]
# The tracks along the platforms and how the trains leave them, over the switches: points (u, v) in the middle of the track.
OUT = {
    "C": [(55, 76.3), (219, 74.8), (300, 74.5), (400, 74.4), (430, 74.8), (450, 75.7), (470, 77.0), (490, 78.4), (510, 80.4), (530, 82.6), (550, 84.0), (570, 84.7)],
    "E": [(55, 60.9), (219, 59.4), (300, 59.2), (380, 59.0), (400, 59.7), (420, 61), (440, 63), (450, 64.1), (460, 65.5), (475, 68.2), (490, 71), (510, 75), (530, 79.3), (550, 82.6), (570, 84.5)],
    "F": [(55, 51.7), (219, 50.2), (300, 50.0), (375, 49.9), (400, 51.3), (420, 53.6), (440, 56.8), (450, 58.8), (470, 63), (490, 67.4), (510, 72), (530, 76.8), (550, 81), (570, 84.0)]}
OUT_ON = [(590, 84.9), (620, 85.1), (650, 85.7), (677, 88.1), (703, 92.1), (729, 97.0), (747, 100.9), (767, 105), (790, 109.3), (811, 113.7)]
# Those who arrive come in on the other track, and go over to that of their platform at the last moment.
IN = {"C": [(490, 77.9), (510, 78.2), (530, 78.2), (550, 78.4)], "E": [(490, 70.1), (505, 72.4), (520, 75), (535, 77.2), (550, 78.3)], "F": [(490, 67.2), (505, 70.9), (520, 74.4), (535, 77), (550, 78.3)]}
IN_ON = [(575, 79.0), (600, 80.2), (630, 81.2), (658, 82.2), (690, 84.1), (729, 86.6), (760, 88.3), (780, 91.3), (800, 96.6), (823, 104.3)]
SHARED = 470.0                                   # As far as there both are the same (u),
JOINED = 600.0                                   # and from there on all those that leave, and all those that arrive.


# How high the ground lies under the line, by how far that is behind the throat (m, game): read off the finished map, where that is good. In between the scan has slopes up to the streets beside,
# whole streets across, and holes: there is a cutting with a wall on that side, and the streets pass above (`dig`).
PROFILE = [(0, 12.2), (80, 12.6), (160, 12.9), (240, 13.3), (330, 13.35), (400, 13.2), (440, 12.8), (480, 12.5), (560, 12.0), (640, 11.7), (720, 11.4), (880, 11.4), (960, 11.35), (1040, 11.05), (1120, 10.65), (1200, 10.25),
    (1280, 9.85), (1360, 9.35), (1440, 9.05), (1560, 9.05), (1680, 9.35), (1800, 9.6), (2000, 9.6), (2200, 9.65), (2400, 9.9), (2560, 10.05), (2720, 10.35), (2880, 10.6), (3040, 10.6), (3160, 10.65), (3280, 10.8), (3400, 11.05),
    (3480, 11.25), (3560, 11.35), (3900, 11.4), (3960, 11.15), (4080, 10.65), (4200, 10.2), (4280, 9.9), (4348, 9.7), (4700, 9.0)]
DECKS = [(238, 354), (3498, 3938)]               # There the map has bridges under the line.
OURS = [(634, 704)]                              # There it has a street across it and no bridge.
HALF = 4.7                                       # From the middle of the line to the walls of its cutting (m).
ROOM = 5.7                                       # From the rails to the ceiling where a street passes above,
SLAB = .6                                        # and how thick that is.


def to(p):
    """From Lambert 93 to the station's axes."""
    q = np.asarray(p, float)[..., :2] - CORNER
    return np.stack([q @ ALONG, q @ ACROSS], axis=-1)


def back(q):
    q = np.asarray(q, float)
    return CORNER + q[..., :1] * ALONG + q[..., 1:2] * ACROSS


def game(p, y):
    p = np.asarray(p, float)
    return np.stack([p[..., 0] - ORIGIN[0], np.broadcast_to(np.asarray(y, float), p.shape[:-1]), ORIGIN[1] - p[..., 1]], axis=-1)


# --- The line in the plan -----------------------------------------------------------------------

def register():
    """The pieces of LINE as one line."""
    with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "raw", "troncon_de_voie_ferree.json"), encoding="utf-8") as f:
        pieces = json.load(f)
    pieces = pieces["features"] if isinstance(pieces, dict) else pieces
    lines = []
    for i in LINE:
        g = pieces[i]["geometry"]
        lines.append(np.array(g["coordinates"] if g["type"] == "LineString" else g["coordinates"][0], float)[:, :2])
    out = lines[0]
    if min(np.hypot(*(out[0] - e)) for e in lines[1][[0, -1]]) < min(np.hypot(*(out[-1] - e)) for e in lines[1][[0, -1]]):
        out = out[::-1]
    for q in lines[1:]:
        if np.hypot(*(q[0] - out[-1])) > np.hypot(*(q[-1] - out[-1])):
            q = q[::-1]
        out = np.vstack([out, q[1:]])
    return out


def evenly(p, step=STEP):
    d = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]
    k = np.r_[True, np.diff(d) > 1e-6]
    p, d = p[k], d[k]
    m = np.linspace(0, d[-1], int(round(d[-1] / step)) + 1)
    return np.column_stack([np.interp(m, d, p[:, 0]), np.interp(m, d, p[:, 1])])


def smooth(p, weight):
    """A line near these points that bends as evenly as it can. weight: of points, how much they hold it."""
    q = evenly(p)
    n = len(q)
    third = sp.diags([-1.0, 3.0, -3.0, 1.0], [0, 1, 2, 3], shape=(n - 3, n)) / STEP ** 3
    second = sp.diags([1.0, -2.0, 1.0], [0, 1, 2], shape=(n - 2, n)) / STEP ** 2
    w = sp.diags(np.broadcast_to(weight(q), n).astype(float))
    a = (w + 1.2e6 * (second.T @ second) + 3e7 * (third.T @ third)).tocsc()
    return np.column_stack([spsolve(a, w @ q[:, k]) for k in range(2)])


def beside(p, aside):
    t = np.gradient(p, axis=0)
    t /= np.linalg.norm(t, axis=1)[:, None]
    return p + np.column_stack([-t[:, 1], t[:, 0]]) * aside


def radius(p):
    a, b, c = p[:-2], p[1:-1], p[2:]
    double = np.abs((b - a)[:, 0] * (c - a)[:, 1] - (b - a)[:, 1] * (c - a)[:, 0])
    return np.hypot(*(a - b).T) * np.hypot(*(b - c).T) * np.hypot(*(a - c).T) / np.maximum(2 * double, 1e-9)


def middle_of(line):
    """The middle between the two tracks, behind the throat."""
    middle = evenly(np.vstack([back(BEFORE), line]))
    middle = smooth(middle, lambda q: np.full(len(q), 1.0))
    last = middle[-1] - middle[-8]
    return np.vstack([middle, middle[-1] + last / np.hypot(*last) * np.arange(1, 90)[:, None] * STEP])


def ways(middle, edge):
    """{(platform, 0 for the way out and 1 for the way in): points in Lambert 93, from the buffers on}. edge: the last place on the map (Y)."""
    tracks = [beside(middle, APART), beside(middle, -APART)]
    out, shared = {}, None
    for name in OUT:
        joined = lambda p: [p[to(p)[:, 0] > JOINED]] if name != "C" else []
        tail = lambda p, t: p if not t else np.vstack([p[to(p)[:, 0] < JOINED + 15], t[0][to(t[0])[:, 0] >= JOINED + 15]])
        drawn = joined(shared[0]) if shared else [back(OUT_ON), tracks[0][1:]]
        held = lambda q: np.where(to(q)[:, 0] < 415, 30.0, np.where((to(q)[:, 0] > JOINED) & (name != "C"), 1e5, 1.0))
        a = smooth(np.vstack([back(OUT[name]), *drawn]), held)
        a = tail(a, joined(shared[0]) if shared else [])
        head = a[to(a)[:, 0] < SHARED]
        drawn = joined(shared[1]) if shared else [back(IN_ON), tracks[1][3:]]
        b = smooth(np.vstack([head, back(IN[name]), *drawn]), lambda q: np.where((to(q)[:, 0] < SHARED - 20) | ((to(q)[:, 0] > JOINED) & (name != "C")), 1e5, 1.0))
        b = tail(b, joined(shared[1]) if shared else [])
        shared = shared or (a, b)
        k = np.flatnonzero(to(b)[:, 0] < SHARED - 25)[-1]
        b[:k] = a[:k]
        for way, p in enumerate((a, b)):
            u = to(p)[:, 0]
            p = p[u >= BUFFERS - STEP]
            # From the buffers on, a point every STEP metres.
            u = to(p)[:, 0]
            start = p[0] + (p[1] - p[0]) * (BUFFERS - u[0]) / (u[1] - u[0])
            p = evenly(np.vstack([start, p[u > BUFFERS + .01]]))
            over = np.flatnonzero(p[:, 1] < edge)
            out[name, way] = p[:min(len(p), over[0] + int(BEYOND / STEP))]
    return out


# --- Their heights ------------------------------------------------------------------------------

class Seen:
    """What the finished map has along a way: the triangles and the walls of the chunks beside it."""

    def __init__(self, folder):
        self.folder, self.chunks = folder, {}

    def chunk(self, i, j):
        if (i, j) not in self.chunks:
            path = os.path.join(self.folder, "chunk_%d_%d.bin" % (i, j))
            d = None
            if os.path.exists(path):
                d = packed.read(path)
                corner = np.array([i * CHUNK, 0.0, j * CHUNK])
                t = (d["v"].reshape(-1, 3).astype(float) + corner)[d["i"].reshape(-1, 3)]
                walls = d["walls"].reshape(-1, 8).astype(float)
                homes = d["homes"].reshape(-1, 12).astype(float)
                d = {"t": t, "ground": int(d["ground"]), "tree": shapely.STRtree(shapely.polygons(t[:, :, [0, 2]])), "walls": walls[:, :6] + np.r_[corner, corner],
                     "high": homes[walls[:, 7].astype(int), :2] if len(walls) else np.zeros((0, 2)), "hit": d["hit"].reshape(-1, 3, 3).astype(float) + corner}
            self.chunks[i, j] = d
        return self.chunks[i, j]

    def tops(self, p):
        """Of each place p (x, z), the heights of whatever looks up there."""
        out = [[] for _ in p]
        keys = np.floor(p / CHUNK).astype(int)
        for key in {tuple(k) for k in keys}:
            d = self.chunk(*key)
            if d is None:
                continue
            on = np.flatnonzero((keys == key).all(axis=1))
            at, k = d["tree"].query(shapely.points(p[on]), predicate="intersects")
            t = d["t"][k]
            n = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0])
            n /= np.maximum(np.linalg.norm(n, axis=1), 1e-9)[:, None]
            q = p[on][at]
            ok = np.abs(n[:, 1]) > .8
            y = t[:, 0, 1] - ((q[:, 0] - t[:, 0, 0]) * n[:, 0] + (q[:, 1] - t[:, 0, 2]) * n[:, 2]) / np.where(ok, n[:, 1], 1)
            for a, h, good in zip(on[at], y, ok):
                if good:
                    out[a].append(h)
        return out


def graded(y, held, reach):
    """Heights that change evenly. reach: over how many metres a bump is smoothed away."""
    n = len(y)
    second = sp.diags([1.0, -2.0, 1.0], [0, 1, 2], shape=(n - 2, n))
    w = sp.diags(held.astype(float))
    return spsolve((w + (reach / STEP / 2.2) ** 4 * (second.T @ second)).tocsc(), w @ y)


def level_at(m):
    """The top of the rails so far behind the throat (m)."""
    at, y = np.array(PROFILE).T
    even = np.arange(at[0], at[-1] + 1, STEP)
    return np.interp(m, even, graded(np.interp(even, at, y), np.ones(len(even)), 90)) + TOP


def plan(p):
    """From Lambert 93 to the game's x and z."""
    return np.column_stack([p[:, 0] - ORIGIN[0], ORIGIN[1] - p[:, 1]])


class Yard:
    """How high the gravel lies in the station and in its throat, where the ground of the map goes: level between the platforms, and up to that of the map at its end."""

    def __init__(self, ground, end):
        self.v = np.arange(40.0, 150, 2)
        y = ground.at(plan(back(np.column_stack([np.full(len(self.v), end + 3), self.v]))))
        self.y, self.end = ndimage.uniform_filter1d(ndimage.median_filter(y, 5, mode="nearest"), 7, mode="nearest") + TOP - BED, end

    def at(self, q):
        q = np.asarray(q, float)
        t = np.clip((q[..., 0] - LEVEL) / (self.end - LEVEL), 0, 1)
        t = t * t * (3 - 2 * t)
        return (RAIL - BED) * (1 - t) + np.interp(q[..., 1], self.v, self.y) * t


def heights(p, middle, seen, ground, yard):
    """The top of the rails along a way."""
    u = to(p)[:, 0]
    low = np.where(u < yard.end, yard.at(to(p)) + BED, ground.at(plan(p)) + TOP)
    line = shapely.LineString(middle)
    m = shapely.line_locate_point(line, shapely.points(p))
    before = m < 60
    y = np.where(u < LEVEL, RAIL, np.where(before, low, level_at(m)))
    return graded(y, np.where(u < LEVEL, 50.0, 1.0), 40), m


def in_the_way(p, y, seen, half=1.55, low=.35, high=3.75):
    """What stands where a train passes: [(m along the way, what, from which height to which above the rails)]."""
    q = np.column_stack([p[:, 0] - ORIGIN[0], ORIGIN[1] - p[:, 1]])
    out = []
    for k in range(len(q) - 1):
        box = shapely.LineString(q[k:k + 2]).buffer(half, cap_style="flat")
        for key in {tuple(np.floor(a / CHUNK).astype(int)) for a in shapely.get_coordinates(box)}:
            d = seen.chunk(*key)
            if d is None:
                continue
            for what, t in (("seen", d["t"][d["tree"].query(box, predicate="intersects")]), ("solid", d["hit"])):
                if what == "solid":
                    near = (t[:, :, 0].max(axis=1) > box.bounds[0]) & (t[:, :, 0].min(axis=1) < box.bounds[2]) & (t[:, :, 2].max(axis=1) > box.bounds[1]) & (t[:, :, 2].min(axis=1) < box.bounds[3])
                    t = t[near]
                    t = t[[shapely.LineString(a[[0, 1, 2, 0]][:, [0, 2]]).intersects(box) for a in t]] if len(t) else t
                h = t[:, :, 1] - y[k]
                bad = (h.max(axis=1) > low) & (h.min(axis=1) < high)
                if bad.any():
                    out.append((k * STEP, what, float(h[bad].min()), float(h[bad].max()), int(bad.sum())))
            for w, (base, eave) in zip(d["walls"], d["high"]):
                if min(w[0], w[3]) < box.bounds[2] and max(w[0], w[3]) > box.bounds[0] and min(w[2], w[5]) < box.bounds[3] and max(w[2], w[5]) > box.bounds[1]:
                    if min(w[1], w[4]) - .7 < y[k] + high and eave > y[k] + low and shapely.LineString([w[[0, 2]], w[[3, 5]]]).intersects(box):
                        out.append((k * STEP, "house", base - y[k], eave - y[k], 1))
    return out


# --- What changes on the map --------------------------------------------------------------------

GRAVEL, STEEL, CONCRETE, STONE = ((.33, .265, .205, 0.0), (9, 0)), ((.27, .25, .22, 0.0), (.4, 3)), ((.235, .225, .21, 0.0), (7, 0)), ((.20, .18, .15, 0.0), (0, 0))         # colour, and the surface as in paris.gdshader
RUST = ((.060, .042, .034, 0.0), (.6, 3))


def by_chunk(t, n):
    """Cuts triangles along the edges of the chunks, if they reach over one."""
    for axis in (0, 2):
        low, high = np.floor((t[:, :, axis].min(axis=1) + .02) / CHUNK), np.floor((t[:, :, axis].max(axis=1) - .02) / CHUNK)
        over = high > low
        parts, looks = [t[~over]], [n[~over]]
        for a, m, i in zip(t[over], n[over], low[over]):
            edge = (i + 1) * CHUNK
            for side in (1, -1):
                d = side * (edge - a[:, axis])
                out = []
                for k in range(3):
                    p, q, dp, dq = a[k], a[(k + 1) % 3], d[k], d[(k + 1) % 3]
                    if dp >= 0:
                        out.append(p)
                    if dp * dq < 0:
                        out.append(p + (q - p) * dp / (dp - dq))
                for k in range(1, len(out) - 1):
                    parts.append(np.array([[out[0], out[k], out[k + 1]]]))
                    looks.append(m[None])
        t, n = np.concatenate(parts), np.concatenate(looks)
    return t, n


class Changes:
    """What the game does to the chunks when it reads them (Railway.stand_in), by chunk: `holes` in the ground, what of the rest goes (`clear`), and what is added."""

    def __init__(self):
        self.seen, self.hits, self.holes, self.clears, self.sleepers = {}, {}, {}, {}, {}

    def quads(self, q, n, look, solid=False, seen=True):
        """q: (n, 4, 3) in Lambert 93 with the game's heights, counterclockwise as one looks at them; n: where each looks, or None."""
        q = np.asarray(q, float).reshape(-1, 4, 3)
        if not len(q):
            return
        t = np.concatenate([q[:, [0, 1, 2]], q[:, [0, 2, 3]]])
        self.triangles(t, None if n is None else np.concatenate([np.broadcast_to(n, (len(q), 3))] * 2), look, solid, seen)

    def triangles(self, t, n, look, solid=False, seen=True):
        t = game(t[..., :2], t[..., 2])
        across = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0])
        size = np.linalg.norm(across, axis=1)
        ok = size > 1e-6
        t, across = t[ok], across[ok] / size[ok][:, None]
        # Godot wants them clockwise, seen from the side where they show.
        if n is not None:
            n = np.asarray(n, float)[ok]
            n = np.stack([n[:, 0], n[:, 2], -n[:, 1]], axis=-1)
            turn = (across * n).sum(axis=1) > 0
            t[turn] = t[turn][:, ::-1]
        else:
            n = across
            t = t[:, ::-1]
        t, n = by_chunk(t, n)
        keys = np.floor(t.mean(axis=1)[:, [0, 2]] / CHUNK).astype(int)
        for key in {tuple(k) for k in keys}:
            on = (keys == key).all(axis=1)
            corner = np.array([key[0] * CHUNK, 0, key[1] * CHUNK])
            if seen:
                self.seen.setdefault(key, []).append((t[on] - corner, np.repeat(n[on][:, None], 3, axis=1), look))
            if solid:
                self.hits.setdefault(key, []).append(t[on] - corner)

    def box(self, to_, corners, low, high, kind=0):
        """A convex piece (Lambert 93) from one height to another. kind, of what goes: 0 whatever stands there, 1 painted tracks only, 2 houses, trees and things on the ground, 3 what is solid, cut off along the edges."""
        q = plan(np.asarray(corners, float))
        for i in range(int(q[:, 0].min() // CHUNK), int(q[:, 0].max() // CHUNK) + 1):
            for j in range(int(q[:, 1].min() // CHUNK), int(q[:, 1].max() // CHUNK) + 1):
                to_.setdefault((i, j), []).append(np.r_[kind, low, high, (q - [i * CHUNK, j * CHUNK]).ravel()])

    def hole(self, corners, low, high):
        self.box(self.holes, corners, low, high)

    def clear(self, corners, low, high, kind=0):
        self.box(self.clears, corners, low, high, kind)

    def reach(self, seen):
        """A large solid triangle belongs to one chunk and can lie in the next: what is solid goes out of that one's file, too."""
        for (i, j), rows in list(self.clears.items()):
            for row in rows:
                if row[0] != 3 or abs(row[3:]).max() > 2 * CHUNK:
                    continue
                q = row[3:].reshape(4, 2) + [i * CHUNK, j * CHUNK]
                for a in range(i - 1, i + 2):
                    for b in range(j - 1, j + 2):
                        d = seen.chunk(a, b)
                        new = np.r_[row[:3], (q - [a * CHUNK, b * CHUNK]).ravel()]
                        if d is None or any(np.array_equal(new, o) for o in self.clears.get((a, b), [])):
                            continue
                        t = d["hit"]
                        lo, hi = t.min(axis=1), t.max(axis=1)
                        if ((lo[:, 0] < q[:, 0].max()) & (hi[:, 0] > q[:, 0].min()) & (lo[:, 2] < q[:, 1].max()) & (hi[:, 2] > q[:, 1].min()) & (lo[:, 1] < row[2]) & (hi[:, 1] > row[1])).any():
                            self.clears.setdefault((a, b), []).append(new)

    def lay_sleepers(self, p, y):
        """What lies across below the rails: where each is, and its direction. The game draws those near the player."""
        far = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]
        s = np.arange(.3, far[-1], SLEEPERS)
        q = np.column_stack([np.interp(s, far, p[:, 0]), np.interp(s, far, p[:, 1])])
        k = np.clip(np.searchsorted(far, s) - 1, 0, len(p) - 2)
        d = (p[1:] - p[:-1])[k]
        at = game(q, np.interp(s, far, y) - BED)
        rows = np.column_stack([at, np.arctan2(-d[:, 1], d[:, 0])])
        keys = np.floor(at[:, [0, 2]] / CHUNK).astype(int)
        for key in {tuple(k) for k in keys}:
            self.sleepers.setdefault(key, []).append(rows[(keys == key).all(axis=1)] - [key[0] * CHUNK, 0, key[1] * CHUNK, 0])

    def packed(self):
        out = {}
        for key in {*self.seen, *self.hits, *self.holes, *self.clears, *self.sleepers}:
            parts = self.seen.get(key, [])
            d = {}
            if parts:
                t = np.concatenate([p for p, _, _ in parts]).reshape(-1, 3)
                n = np.concatenate([q for _, q, _ in parts]).reshape(-1, 3)
                c = np.concatenate([np.tile(look[0], (len(p) * 3, 1)) for p, _, look in parts])
                u = np.concatenate([np.tile(np.array(look[1], float), (len(p) * 3, 1)) for p, _, look in parts])
                same, index = np.unique(np.round(np.column_stack([t, n, c, u]), 4), axis=0, return_inverse=True)
                d |= {"v": ("vector3", same[:, :3]), "n": ("vector3", same[:, 3:6]), "c": ("color", same[:, 6:10]), "u": ("vector2", same[:, 10:12]), "i": ("int", index.reshape(-1))}
            if key in self.hits:
                d["hit"] = ("vector3", np.concatenate(self.hits[key]).reshape(-1, 3))
            for name, table in (("holes", self.holes), ("clear", self.clears), ("sleepers", self.sleepers)):
                if key in table:
                    d[name] = ("float", np.concatenate(table[key]))
            out["%d_%d" % key] = d
        return out


def rails_on(to_, p, y, bed=None):
    """Two rails on a track. bed: half the width of the gravel below, or None if something else lies there."""
    to_.lay_sleepers(p, y)
    left = beside(p, 1.0) - p
    for side in (-1, 1):
        a, b = p + left * (side * .7525 - .036), p + left * (side * .7525 + .036)
        for s, t, hs, ht, look in ((a, b, 0, 0, STEEL), (a + left * .018, a, -.14, 0, RUST), (b, b - left * .018, 0, -.14, RUST)):
            q = np.stack([np.column_stack([s[:-1], y[:-1] + hs]), np.column_stack([s[1:], y[1:] + hs]), np.column_stack([t[1:], y[1:] + ht]), np.column_stack([t[:-1], y[:-1] + ht])], axis=1)
            to_.quads(q, None, look)
    if bed:
        a, b = p - left * bed, p + left * bed
        to_.quads(np.stack([np.column_stack([a[:-1], y[:-1] - BED]), np.column_stack([a[1:], y[1:] - BED]), np.column_stack([b[1:], y[1:] - BED]), np.column_stack([b[:-1], y[:-1] - BED])], axis=1), [0, 0, 1], GRAVEL, solid=True)


def along_ground(a, b, seen, ground):
    """The ground of the finished map along a straight line from a to b (Lambert 93): [(place, height, place, height)] in pieces, the highest where there are several."""
    line = shapely.LineString([game(a, 0)[[0, 2]], game(b, 0)[[0, 2]]])
    long = line.length
    cuts = []
    for key in {tuple(np.floor(q / CHUNK).astype(int)) for q in shapely.get_coordinates(line)}:
        d = seen.chunk(*key)
        if d is None:
            continue
        k = d["tree"].query(line, predicate="intersects")
        for t in d["t"][k[k < d["ground"]]]:
            n = np.cross(t[1] - t[0], t[2] - t[0])
            if abs(n[1]) < 1e-3 * np.linalg.norm(n):
                continue
            part = shapely.Polygon(t[:, [0, 2]]).intersection(line)
            if part.geom_type == "LineString" and part.length > .005:
                q = shapely.get_coordinates(part)[[0, -1]]
                h = t[0, 1] - ((q[:, 0] - t[0, 0]) * n[0] + (q[:, 1] - t[0, 2]) * n[2]) / n[1]
                m = shapely.line_locate_point(line, shapely.points(q)) / long
                cuts.append((m[0], h[0], m[1], h[1]) if m[0] < m[1] else (m[1], h[1], m[0], h[0]))
    return sorted(cuts)


def wall_to_ground(to_, a, b, foot_a, foot_b, seen, ground, inwards, most=1e9, least=-1e9):
    """A wall along the edge of a cutting, from its floor up to the ground beside it, or down to that. least: ground below that height is a street under a bridge."""
    for m0, h0, m1, h1 in along_ground(a, b, seen, ground):
        if min(h0, h1) < least:
            continue
        p, q = a + (b - a) * m0, a + (b - a) * m1
        f0, f1 = foot_a + (foot_b - foot_a) * m0, foot_a + (foot_b - foot_a) * m1
        h0, h1 = min(h0, f0 + most), min(h1, f1 + most)
        pieces = [(p, q, f0, f1, h0, h1)]
        if (h0 - f0) * (h1 - f1) < 0:
            # Somewhere the ground is as high as the floor.
            k = (h0 - f0) / (h0 - f0 - h1 + f1)
            r, f, h = p + (q - p) * k, f0 + (f1 - f0) * k, h0 + (h1 - h0) * k
            pieces = [(p, r, f0, f, h0, h), (r, q, f, f1, h, h1)]
        for p, q, f0, f1, h0, h1 in pieces:
            up = h0 + h1 > f0 + f1 + .02
            quad = [[*p, f0], [*q, f1], [*q, h1], [*p, h0]] if up else [[*p, h0 - .3], [*q, h1 - .3], [*q, f1], [*p, f0]]
            to_.quads([quad], inwards if up else -np.asarray(inwards), CONCRETE, solid=up)


def dig(to_, middle, edge, seen, ground, log):
    """The line behind the throat: its floor, the walls of its cutting, the ceilings below the streets that pass above."""
    m = np.arange(len(middle)) * STEP
    last = np.flatnonzero(middle[:, 1] < edge)[0] + 1
    y = level_at(m)
    left = beside(middle, 1.0) - middle
    a, b = middle - left * HALF, middle + left * HALF                 # right and left
    q = lambda p: np.column_stack([p[:, 0] - ORIGIN[0], ORIGIN[1] - p[:, 1]])
    on = lambda table, x: any(s <= x <= e for s, e in table)
    # Under which streets? Where the ground is higher than the ceiling.
    fine = np.arange(0, m[last], 1.0)
    at = np.column_stack([np.interp(fine, m, middle[:, k]) for k in range(2)])
    above = ground.at(q(at)) > np.interp(fine, m, y) + ROOM + SLAB
    above = ndimage.binary_closing(np.pad(above, 40), iterations=12)[40:-40]
    edges = np.flatnonzero(np.diff(np.r_[False, above, False].astype(int)))
    under = [(fine[s], fine[min(e, len(fine) - 1)]) for s, e in edges.reshape(-1, 2) if e - s > 6]
    log("  below streets: " + ", ".join("%d to %d m" % u for u in under))
    # New points where a ceiling begins and ends.
    stops = np.unique(np.r_[m[:last + 1], [x for u in under for x in u], [x for u in DECKS + OURS for x in u]])
    stops = stops[np.r_[True, np.diff(stops) > .05]]
    take = lambda x, v: np.column_stack([np.interp(x, m, v[:, k]) for k in range(v.shape[1])])
    a, b, c, y = take(stops, a), take(stops, b), take(stops, middle), np.interp(stops, m, y)
    dz = lambda p, h: np.column_stack([p, h])
    for k in range(len(stops) - 1):
        x = (stops[k] + stops[k + 1]) / 2
        i, j = k, k + 1
        floor = [dz(a[[i, j]], y[[i, j]] - BED), dz(b[[i, j]], y[[i, j]] - BED)]
        side = (b[i] - a[i]) / np.linalg.norm(b[i] - a[i])
        inwards = np.array([*side, 0.0])                      # on the right edge; the other way round on the left one
        to_.quads([[floor[0][0], floor[0][1], floor[1][1], floor[1][0]]], [0, 0, 1], GRAVEL, solid=True)
        low = y[i] - 4
        if on(DECKS, x):
            for p, s in ((0, -1), (1, 1)):
                to_.quads([[floor[p][0] - [0, 0, .25], floor[p][1] - [0, 0, .25], floor[p][1], floor[p][0]]], inwards * s, CONCRETE)
            continue
        covered = on(under, x)
        corners = [a[i], a[j], b[j], b[i]]
        if on(OURS, x):
            for p, s in ((0, -1), (1, 1)):                     # a girder along each side, as high as a parapet
                e = floor[p] + np.array([*side, 0.0]) * .35 * s
                top, foot = floor[p][:, 2] + 1.15, floor[p][:, 2] - 1.0
                for r, n, way in ((floor[p], inwards * -s, 1), (e, inwards * s, 1)):
                    to_.quads([[dz(r[:, :2], foot)[0], dz(r[:, :2], foot)[1], dz(r[:, :2], top)[1], dz(r[:, :2], top)[0]]], n, STONE, solid=True)
                to_.quads([[dz(floor[p][:, :2], top)[0], dz(floor[p][:, :2], top)[1], dz(e[:, :2], top)[1], dz(e[:, :2], top)[0]]], [0, 0, 1], STONE, solid=True)
            f = [g - [0, 0, 1.0] for g in floor]
            to_.quads([[f[0][0], f[0][1], f[1][1], f[1][0]]], [0, 0, -1], STONE)
            continue
        top = y[i] + ROOM + SLAB if covered else 1e3
        to_.hole(corners, -50, min(top, y[j] + ROOM + SLAB) if covered else top)
        to_.clear(corners, low, y[i] + (ROOM if covered else 30))
        to_.clear(corners, low, y[i] + (ROOM if covered else 30), 3)
        wall_to_ground(to_, a[i], a[j], floor[0][0, 2], floor[0][1, 2], seen, ground, inwards, ROOM + BED + SLAB if covered else 1e9)
        wall_to_ground(to_, b[i], b[j], floor[1][0, 2], floor[1][1, 2], seen, ground, -inwards, ROOM + BED + SLAB if covered else 1e9)
        if covered:
            up = [dz(a[[i, j]], y[[i, j]] + ROOM), dz(b[[i, j]], y[[i, j]] + ROOM)]
            to_.quads([[up[0][0], up[0][1], up[1][1], up[1][0]]], [0, 0, -1], CONCRETE, solid=True)
            t = [g + [0, 0, SLAB] for g in up]
            to_.quads([[t[0][0], t[0][1], t[1][1], t[1][0]]], [0, 0, 1], CONCRETE, solid=True)
            for p, s in ((0, -1), (1, 1)):
                to_.quads([[up[p][0], up[p][1], t[p][1], t[p][0]]], inwards * s, CONCRETE)
            for end, e, n in ((min(under, key=lambda u: abs(u[0] - stops[i]))[0], i, -1), (min(under, key=lambda u: abs(u[1] - stops[j]))[1], j, 1)):
                if abs(stops[e] - end) < .01:
                    d = (c[j] - c[i]) / np.linalg.norm(c[j] - c[i]) * n
                    face = [dz(a[e:e + 1], y[e] + ROOM)[0], dz(b[e:e + 1], y[e] + ROOM)[0]]
                    to_.quads([[face[0], face[1], face[1] + [0, 0, SLAB], face[0] + [0, 0, SLAB]]], [*d, 0], CONCRETE, solid=True)
                    wall_to_ground(to_, a[e], b[e], y[e] + ROOM + SLAB, y[e] + ROOM + SLAB, seen, ground, [*d, 0])



# --- The station ------------------------------------------------------------------------------------------------------------

UNDER = (345.0, 460.0)                           # There Rue de Rambouillet passes below the tracks: the ground of the map goes only down to its ceiling (u),
CEILING = 9.7                                    # which lies lower than this.


def area():
    """Where the ground of the map goes, as convex pieces in the station's axes: [four corners], along the tracks."""
    low, high = np.array(GL.LOWER, float), np.array(GL.UPPER, float)
    cuts = np.unique(np.r_[low[:, 0], high[:, 0], np.arange(20, GL.END, 20)])
    out = []
    for a, b in zip(cuts[:-1], cuts[1:]):
        if b - a > .05:
            e = 1e-4
            v = [np.interp(a + e, *low.T), np.interp(b - e, *low.T), np.interp(b - e, *high.T), np.interp(a + e, *high.T)]
            out.append(np.array([(a, v[0]), (b, v[1]), (b, v[2]), (a, v[3])]))
    return out


def station(to_, m, floor, tracks, all_, seen, ground, yard, log):
    """The ground of the Gare de Lyon: what of the map goes, its gravel and its tracks, and what of the station is solid."""
    pieces = area()
    for q in pieces:
        a, b = q[0, 0], q[1, 0]
        p = back(q)
        to_.hole(p, CEILING if a >= UNDER[0] and a < UNDER[1] else -50, 60)
        if a >= GL.SHED[1] - 6.1:
            to_.clear(p, 9.0, 60)
            to_.clear(p, 9.0, 60, 2)
            to_.clear(p, CEILING, 60, 3) if a > GL.SHED[1] else None
    # The shell of the building: the open doors of its front, and the end of the sheds.
    for k in GL.OPEN:
        v0, v1 = GL.DOORS[k]
        to_.clear(back([(-6.7, v0), (-5.3, v0), (-5.3, v1), (-6.7, v1)]), GL.STREET - .35, 14.6, 3)
    for k in range(4):                                           # in pieces no longer than a chunk
        v0, v1 = (GL.WALLS[0] + (GL.WALLS[1] - GL.WALLS[0]) * x / 4 for x in (k, k + 1))
        to_.clear(back([(209.0, v0), (210.8, v0), (210.8, v1), (209.0, v1)]), 8, GL.FLOOR + 6.8, 3)
    whole = shapely.union_all([shapely.Polygon(q) for q in pieces])
    bed = whole.difference(shapely.box(-10, -20, GL.HEAD - .2, 200)).difference(floor.buffer(-.05))
    tiles = [shapely.box(u, v, u + 8, v + 12) for u in np.arange(56, GL.END + 8, 8) for v in np.arange(-6, 150, 12)]
    t = []
    for g in tiles:
        for part in shapely.get_parts(bed.intersection(g)):
            if part.geom_type == "Polygon" and part.area > 1e-4:
                t.append(shapely.get_coordinates(shapely.get_parts(shapely.constrained_delaunay_triangles(part))).reshape(-1, 4, 2)[:, :3])
    t = np.concatenate(t)
    h = yard.at(t)
    to_.triangles(np.dstack([back(t.reshape(-1, 2)).reshape(t.shape), h]), np.tile([0.0, 0, 1], (len(t), 1)), GRAVEL, solid=True)
    # Its edge, up or down to the ground beside it.
    low, high = np.array(GL.LOWER, float), np.array(GL.UPPER, float)
    for line, s, start in ((low, 1, 211.5), (high, -1, 205.5)):
        line = np.array([q for q in line if q[0] > start])
        line = np.vstack([[start, line[0, 1]], line])
        for a, b in zip(line[:-1], line[1:]):
            n = max(int((b[0] - a[0]) // 8), 1)
            for k in range(n):
                p, q = a + (b - a) * k / n, a + (b - a) * (k + 1) / n
                if abs(q[0] - p[0]) < .05:
                    continue
                d = ALONG * (q[0] - p[0]) + ACROSS * (q[1] - p[1])
                inwards = np.array([-d[1], d[0], 0]) * s / np.hypot(*d)
                out = ACROSS * -s * .06                          # Just outside: along the edge itself it would meet the ground that goes.
                wall_to_ground(to_, back(p) + out, back(q) + out, *yard.at(np.array([p, q])), seen, ground, inwards, least=8.9 if UNDER[0] < p[0] < UNDER[1] else -1e9)
    across = np.linspace(low[-1, 1], high[-1, 1], 12)
    for a, b in zip(across[:-1], across[1:]):
        p, q = np.array([GL.END, a]), np.array([GL.END, b])
        wall_to_ground(to_, back(p) + ALONG * .06, back(q) + ALONG * .06, *yard.at(np.array([p, q])), seen, ground, [*-ALONG, 0])
    # The tracks.
    laid = 0
    for name, q in tracks.items():
        if name in "CEF":
            continue
        q = q[q[:, 0] <= GL.END + .01]
        rails_on(to_, back(q), yard.at(q) + BED)
        laid += len(q) * 2
    for name in "CEF":
        for way in (0, 1):
            p, y = all_[name, way]
            u = to(p)[:, 0]
            k = (u < JOINED + 20) & (u > (0 if way == 0 else SHARED - 30))
            last = np.flatnonzero(k)[-1]
            k[min(last + 1, len(k) - 1)] = True
            rails_on(to_, p[k], y[k])
    # What the station itself has of walls and floors.
    hard = np.concatenate(m.solid)
    hard = hard.reshape(-1, 3, 3)
    to_.triangles(np.dstack([back(hard[:, :, :2].reshape(-1, 2)).reshape(len(hard), 3, 2), hard[:, :, 2]]), None, GRAVEL, solid=True, seen=False)
    log("  the station: %d triangles of gravel, %d m of track, %d solid" % (len(t), laid, len(hard)))


def along_the_ground(to_, p, y):
    """A way between the throat and the line behind it: gravel and rails on the ground of the map, whose painted tracks go."""
    u = to(p)[:, 0]
    k = np.flatnonzero((u > GL.END - STEP) & (shapely.line_locate_point(shapely.LineString(to_.middle), shapely.points(p)) <= STEP))
    k = np.r_[k, k[-1] + 1]
    rails_on(to_, p[k], y[k], 1.75)
    left = beside(p, 1.9) - p
    for i, j in zip(k[:-1], k[1:]):
        h = (y[i] + y[j]) / 2
        to_.clear([p[i] - left[i], p[j] - left[j], p[j] + left[j], p[i] + left[i]], h - .8, h + .3, 1)
    # The sides of its gravel.
    left = beside(p, 1.0) - p
    for s in (-1, 1):
        a, b = p[k] + left[k] * s * 1.75, p[k] + left[k] * s * 2.1
        ha, hb = y[k] - BED, y[k] - BED - .35
        q = np.stack([np.column_stack([a[:-1], ha[:-1]]), np.column_stack([a[1:], ha[1:]]), np.column_stack([b[1:], hb[1:]]), np.column_stack([b[:-1], hb[:-1]])], axis=1)
        to_.quads(q, [*(ACROSS * s * .7), .7], GRAVEL, solid=True)


def on_the_line(to_, ways_, edge):
    """The rails behind the throat, in the cutting that `dig` makes."""
    for p, y in ways_:
        m = shapely.line_locate_point(shapely.LineString(to_.middle), shapely.points(p))
        k = np.flatnonzero((m > .01) & (p[:, 1] > edge - STEP))
        rails_on(to_, p[k], y[k])


# --- The wires ------------------------------------------------------------------------------------------------------------------

BESIDE = 46.0                                    # Other tracks get wires, too, if they lie this near (m).
GANTRY = ((.030, .037, .033, 0.0), (.55, 3))


def neighbours(all_, middle, edge, ground):
    """The other tracks with wires beside the line, as the register has them: {name: (u, v, rails)}. What lies on our own goes."""
    with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "raw", "troncon_de_voie_ferree.json"), encoding="utf-8") as f:
        pieces = json.load(f)
    pieces = pieces["features"] if isinstance(pieces, dict) else pieces
    own = shapely.union_all([shapely.LineString(all_["C", way][0]) for way in (0, 1)])
    shapely.prepare(own)
    out = {}
    for i, f in enumerate(pieces):
        p = f["properties"]
        if i in LINE or not p["electrifie"] or p["position_par_rapport_au_sol"] not in ("0", "1") or p["nature"] == "Tramway" or p["etat_de_l_objet"] != "En service":
            continue
        g = f["geometry"]
        q = np.array(g["coordinates"] if g["type"] == "LineString" else g["coordinates"][0], float)[:, :2]
        if shapely.LineString(q).distance(own) > BESIDE:
            continue
        q = evenly(q)
        if len(q) < 4:
            continue
        for k, aside in enumerate((-APART, APART) if p["nombre_de_voies"] == 2 else (0.0,)):
            t = beside(q, aside) if aside else q
            u = to(t)[:, 0]
            off = shapely.distance(own, shapely.points(t))
            ok = (u > 560) & (t[:, 1] > edge) & (off > 2.4) & (off < BESIDE)
            h = ground.at(plan(t))
            ok &= ~np.isnan(h)
            # Only where the ground is as even as tracks are: elsewhere it is a street above them.
            level = ndimage.median_filter(h, 9, mode="nearest")
            ok &= np.abs(h - level) < .8
            for n, run in enumerate(np.split(np.arange(len(t)), np.flatnonzero(np.diff(ok.astype(int))) + 1)):
                if ok[run[0]] and len(run) > 4:
                    out["%d %d %d" % (i, k, n)] = np.column_stack([to(t[run]), ndimage.uniform_filter1d(level[run], 5, mode="nearest") + .10])
    return out


def electric(changes, m, tracks, parts, all_, middle, edge, ground, yard, log):
    """Gantries, masts and wires over the tracks of the station and the line. Returns the wires: (from, to, how thick), in the station's axes."""
    wired, ours = {}, []
    for name, q in tracks.items():
        if name not in "CEF":
            q = q[q[:, 0] <= GL.END]
            wired[name] = np.column_stack([q[:, :2], yard.at(q) + BED])
    for (name, way), (p, y) in all_.items():
        q = np.column_stack([to(p), y])
        k = (q[:, 0] > (0 if way == 0 else SHARED - 20)) & ((name == "C") | (q[:, 0] < JOINED - 8)) & (p[:, 1] > edge - 130)
        wired["%s %d" % (name, way)] = q[k]
        if name == "C":
            ours.append("%s %d" % (name, way))
    wired |= neighbours(all_, middle, edge, ground)

    def covered(p):
        return (p[:, 0] > GL.END + 5) & (np.nan_to_num(ground.at(plan(back(p))), nan=-99) > p[:, 2] + 4)

    def base(p):
        q = np.array([p[:2]])
        if p[0] < GL.END:
            return float(yard.at(q)[0]) - .1
        return None

    supports, moved = catenary.station(m, None, wired, parts, base)
    here = len(supports)
    a, b = (np.column_stack([to(all_["C", way][0]), all_["C", way][1]]) for way in (0, 1))
    n = min(len(a), len(b))
    axis = (a[:n] + b[:n]) / 2
    axis = axis[axis[:, 0] > 590]
    far = np.r_[0, np.cumsum(np.hypot(*np.diff(axis[:, :2], axis=0).T))]
    left = np.gradient(axis[:, :2], axis=0)
    left = np.column_stack([-left[:, 1], left[:, 0]]) / np.hypot(*left.T)[:, None]
    sides = np.array([ground.at(plan(back(axis[:, :2] + left * s))) for s in (-7.5, 7.5)])
    cut = ndimage.maximum_filter1d((np.nan_to_num(sides, nan=-99) > axis[:, 2] + 1.0).any(axis=0), 3)

    def room(s):
        return HALF if cut[int(np.clip(round(float(np.interp(s, far, np.arange(len(far))))), 0, len(cut) - 1))] else 1e3

    last = np.flatnonzero(back(axis)[:, 1] < edge)
    supports += catenary.along_the_line(axis[:last[0] + 2] if len(last) else axis, wired, ours, 40.0, room, base, covered)
    yonder = GL.Work()
    foot = lambda p: base(p) if base(p) is not None else foot_of(p)

    def foot_of(p):
        k = np.hypot(*(axis[:, :2] - p[:2]).T).argmin()
        rail, h = axis[k, 2], float(np.nan_to_num(ground.at(plan(back(np.array([p[:2]]))))[0], nan=-99))
        return min(rail - BED, h) - .2 if h > rail - 3 else rail - .7

    zone = lambda u: "mid" if u < 330 else "out" if u < 470 else "far"
    wires = catenary.Wires()
    hung, posts = catenary.draw(wires, supports, wired, foot, covered, lambda s: (m, zone(s.posts[0][0])) if s.kind != "line" else (yonder, "line"))
    for (_, near), parts_ in yonder.pieces.items():
        if near:
            continue
        p, n = (np.concatenate([x[i] for x in parts_]) for i in (0, 1))
        n = n.mean(axis=1)
        n = np.column_stack([np.outer(n[:, 0], ALONG) + np.outer(n[:, 1], ACROSS), n[:, 2]])
        changes.triangles(np.dstack([back(p[:, :, :2].reshape(-1, 2)).reshape(len(p), 3, 2), p[:, :, 2]]), n, GANTRY)
    hard = np.concatenate(yonder.solid)
    changes.triangles(np.dstack([back(hard[:, :, :2].reshape(-1, 2)).reshape(len(hard), 3, 2), hard[:, :, 2]]), None, GANTRY, solid=True, seen=False)
    log("  wires: %d supports in the station (%d posts moved off a track) and %d beyond, %d posts, %d spans over %d tracks" % (here, moved, len(supports) - here, posts, hung, len(wired)))
    return wires.all(), wired, supports


def wires_by_chunk(w):
    """For RailwayWires: {chunk: one piece after the other, as a MultiMesh keeps them}: from the corner of the chunk. Each is a transform whose x leads from one end to the other; y says how thick it is."""
    a, b = (game(back(w[:, k:k + 2]), w[:, k + 2]) for k in (0, 3))
    keys = np.floor((a + b)[:, [0, 2]] / 2 / CHUNK).astype(int)
    out = {}
    for key in sorted({tuple(k) for k in keys}):
        on = (keys == key).all(axis=1)
        from_ = a[on] - np.array([key[0] * CHUNK, 0, key[1] * CHUNK])
        rows = np.zeros((on.sum(), 3, 4))
        rows[:, :, 0] = (b - a)[on]
        rows[:, 0, 1] = w[on, 6]
        rows[:, :, 3] = from_
        out["%d_%d" % key] = ("float", rows.ravel())
    return out


# --- The timetable ------------------------------------------------------------------------------------------------------------

CYCLE = 900.0                                    # After so many seconds everything begins again.
# When the train of each platform stands still at the buffers, and when it leaves (s). A departure crosses the way of those who arrive: three minutes must lie between them.
TIMES = {"C": (30, 750), "E": (330, 150), "F": (630, 450)}
STOP = 4.0                                       # It stops so far before the buffers (m).
# What the boards say: where each goes, its number, and the places where it stops. The TGV of the summer of 1984 went to all of these.
TRAINS = [("LYON PART-DIEU", 617, "sans arrêt"), ("GENÈVE", 923, "Mâcon, Bourg, Bellegarde"), ("MARSEILLE ST-CHARLES", 813, "Valence, Avignon"), ("BESANÇON", 741, "Dijon, Dole"), ("ST-ÉTIENNE", 651, "Lyon Part-Dieu"),
    ("MONTPELLIER", 875, "Valence, Nîmes"), ("LAUSANNE", 21, "Dijon, Dole, Vallorbe"), ("LYON PERRACHE", 625, "Le Creusot, Lyon Part-Dieu"), ("GRENOBLE", 711, "Lyon Part-Dieu"), ("CHALON-SUR-SAÔNE", 755, "Dijon, Beaune")]

# The trains that wait at the other platforms: so many carriages, how many of them are of the first class (those at the buffers, or those at the far end if the number is negative), and the last two figures of the number of the
# locomotive at the far end, or 0 for none. Which trains stood where in 1984 is in no source: photos of 1985 show BB 7200 and BB 22200 with Corail carriages on both sides of the station.
STANDING = {"M": (7, 2, 4), "K": (10, -3, 92), "I": (9, 3, 36), "G": (8, 2, 0), "1": (8, -2, 65), "5": (6, 2, 0), "9": (9, -3, 17), "13": (7, 2, 48)}
CARRIAGE, LOCOMOTIVE = (26.40, 9.153), (17.48, 4.847)      # From buffer to buffer, and from the middle to a bogie (tools/blender/corail.py).


def standing(tracks):
    """Of each car of these trains: its model (0 locomotive, 1 carriage), its class or number, and the places of its two bogies on the rails, the one at its front first. See StandingTrains."""
    rows = []
    for name, (many, firsts, number) in STANDING.items():
        line, s = shapely.LineString(tracks[name]), STOP
        for k in range(many + (number > 0)):
            pulls = k == many
            long, pivot = LOCOMOTIVE if pulls else CARRIAGE
            ends = [line.interpolate(s + long / 2 + way * pivot) for way in (1, -1)]
            if not pulls and k % 2:
                ends = ends[::-1]
            first = k < firsts or k >= many + min(firsts, 0) if firsts < 0 else k < firsts
            p = game(back([(e.x, e.y) for e in ends]), RAIL)
            rows.append([0 if pulls else 1, number if pulls else 1 if first else 2, *p[0], *p[1]])
            s += long
    return np.array(rows)


def light_at(p, n, lamps):
    """How much light of the lamps falls on each corner."""
    out = np.zeros(len(p))
    for i in range(0, len(p), 20000):
        d = lamps[None, :, :3] - p[i:i + 20000, None]
        far = (d ** 2).sum(axis=2)
        cos = np.clip((d * n[i:i + 20000, None]).sum(axis=2) / np.sqrt(far), 0, 1)
        out[i:i + 20000] = ((.25 + .75 * cos) * lamps[None, :, 3] * np.exp(-far / 1600) / (far + 6)).sum(axis=1)
    return out


def finer(p, n, uv, f, most, which):
    """Cuts large triangles, so that the light of the lamps has corners to fall on."""
    while True:
        side = np.linalg.norm(p - np.roll(p, -1, axis=1), axis=2)
        long = (side.max(axis=1) > most) & (np.linalg.norm(np.cross(p[:, 1] - p[:, 0], p[:, 2] - p[:, 0]), axis=1) > .9 * side.max(axis=1)) & which(f)          # no bars
        if not long.any():
            return p, n, uv, f
        rest = [x[~long] for x in (p, n, uv, f)]
        k = side[long].argmax(axis=1)
        r = np.arange(len(k))
        cut = []
        for x in (p[long], n[long], uv[long]):
            a, b, c = x[r, k], x[r, (k + 1) % 3], x[r, (k + 2) % 3]
            mid = (a + b) / 2
            cut.append(np.concatenate([np.stack([a, mid, c], axis=1), np.stack([mid, b, c], axis=1)]))
        p, n, uv, f = (np.concatenate([x, y]) for x, y in zip(rest, [*cut, np.concatenate([f[long], f[long]])]))


def pieces_of(m):
    """The pieces of the station as the game wants them: places from the station's corner, and for each corner its finish and how much light of the lamps falls there."""
    lamps = np.array(m.lamps, float)
    fine = np.isin(np.arange(len(GL.LOOKS)), [k for k, _, part, _ in GL.LOOKS.values() if part < 12 or part == GL.PLAIN])
    out = {}
    for (zone, near), parts in m.pieces.items():
        p, n, uv, f = (np.concatenate([x[i] for x in parts]) for i in range(4))
        if not near:
            p, n, uv, f = finer(p, n, uv, f, 4.5, lambda f: fine[f])
        p, n, uv = p.reshape(-1, 3), n.reshape(-1, 3), uv.reshape(-1, 2)
        n = n / np.maximum(np.linalg.norm(n, axis=1), 1e-9)[:, None]
        light = light_at(p, n, lamps)
        q = np.column_stack([p, n, uv, np.repeat(f, 3), light])
        same, first, index = np.unique(np.round(q, 3), axis=0, return_index=True, return_inverse=True)
        t = index.reshape(-1, 3)
        # Clockwise, as Godot wants them.
        t = t[:, [0, 2, 1]]
        t = t[(t[:, 0] != t[:, 1]) & (t[:, 1] != t[:, 2]) & (t[:, 0] != t[:, 2])]
        q = q[first]
        world = game(back(q[:, :2]), q[:, 2]) - HERE
        turn = ALONG[0] * q[:, 3] + ACROSS[0] * q[:, 4], ALONG[1] * q[:, 3] + ACROSS[1] * q[:, 4]
        out["%s %d" % (zone, near)] = {"v": ("vector3", world), "n": ("vector3", np.column_stack([turn[0], q[:, 5], -turn[1]])), "uv": ("vector2", q[:, 6:8]), "uv2": ("vector2", q[:, 8:10]), "i": ("int", t.reshape(-1))}
    return out


HERE = game(back([GL.HEAD, 41.0]), 0.0)          # What the places in station_lyon.bin are counted from.


def people(folder, m, floor, tracks, log):
    """Where people walk in the station, for RailwayGround.lay_paths and .settle: see railway_people.py."""
    roads, plan_ = packed.read(os.path.join(folder, "roads.bin")), packed.read(os.path.join(folder, "map.bin"))
    walk, old = np.asarray(roads["walk"], float).reshape(-1, 2), np.asarray(roads["links"]).reshape(-1, 3)
    near = np.flatnonzero(np.hypot(*(walk - plan(back([300.0, 60.0])[None])[0]).T) < 700)
    at = np.full((len(walk), 2), -1e6)
    at[near] = to(np.column_stack([walk[near, 0] + ORIGIN[0], ORIGIN[1] - walk[near, 1]]))
    gone, before = RP.old_paths(at, old)
    if len(before) != 1:
        raise SystemExit("%d footpaths run before the front of the station instead of one" % len(before))
    points, links, doors, front, left_out, used = RP.walkways(m, tracks, STOP, {"C": -1, "E": -1, "F": 1})
    a, b, _ = old[before[0]]
    if at[a, 1] > at[b, 1]:
        a, b = b, a
    own = -1 - links
    links = np.vstack([own, [[a, -1 - front[0]], [-1 - front[-1], b]]])
    gone = np.r_[gone, before]
    names = list(OUT)
    # How high the rails lie before each door.
    rows = [[names.index(name), n, *game(back([u, v]), RAIL), (ALONG * x + ACROSS * y)[0], -(ALONG * x + ACROSS * y)[1]] for name, n, u, v, x, y in doors]
    levels = RP.heights(GL.platforms(tracks), floor, lambda q: plan(back(q)), np.array([plan_["x"], plan_["z"]], float).ravel())
    log("  people: %d points, %d links (%d through something solid), %d doors, %d footpaths of today gone" % (used, len(links), left_out, len(doors), len(gone)))
    return {"walk": ("vector2", plan(back(points))), "links": ("int", links.ravel()), "gone": ("int", np.column_stack([gone, old[gone, :2]]).ravel()), "train_doors": ("float", np.array(rows).ravel()), "levels": ("int", levels.ravel())}


def make(folder, log=print):
    """Writes both files."""
    edge = 6861800 - 4800
    line = register()
    middle = middle_of(line)
    seen, ground = Seen(folder), walks.Ground(folder)
    yard = Yard(ground, GL.END)
    all_ = {k: (p, heights(p, middle, seen, ground, yard)[0]) for k, p in ways(middle, edge).items()}
    m, floor, tracks, parts = GL.build(terminus_signs.cell, {k: to(all_[k, 0][0]) for k in "CEF"})
    changes = Changes()
    changes.middle = middle
    wires = electric(changes, m, tracks, parts, all_, middle, edge, ground, yard, log)[0]
    station(changes, m, floor, tracks, all_, seen, ground, yard, log)
    for way in (0, 1):
        along_the_ground(changes, *all_["C", way])
    dig(changes, middle, edge, seen, ground, log)
    on_the_line(changes, [all_["C", way] for way in (0, 1)], edge)
    changes.reach(seen)
    chunks = {k: packed.variant(v) for k, v in changes.packed().items()}
    import zlib
    chunks = {k: b"".join([len(v).to_bytes(4, "little"), zlib.compress(v, 9)]) for k, v in chunks.items()}
    rows, first = [], [0]
    for name in OUT:
        for way in (0, 1):
            p, y = all_[name, way]
            rows.append(game(p, y))
            first.append(first[-1] + len(p))
    data = {"names": " ".join(OUT), "points": ("vector3", np.concatenate(rows)), "first": ("int", first), "step": ("float", [STEP]), "edge": ("float", [ORIGIN[1] - edge]),
            "times": ("float", [CYCLE, STOP, *[t for name in OUT for t in TIMES[name]]]), "trains": "|".join("%s;%d;%s" % t for t in TRAINS), "chunks": chunks, "wires": wires_by_chunk(wires),
            "standing": ("float", standing(tracks).ravel()),
            "station": ("vector3", [HERE, game(back([0.0, 0.0]), 0.0), [ALONG[0], 0, -ALONG[1]], [ACROSS[0], 0, -ACROSS[1]]]), "doors": ("float", [x for k in GL.OPEN for x in GL.DOORS[k]])}
    data |= people(folder, m, floor, tracks, log)
    size = packed.save(os.path.join(folder, "railway.bin"), packed.variant(data))
    log("  railway.bin: %d chunks, %.1f MB" % (len(chunks), size / 1e6))
    looks = sorted(GL.LOOKS.values())
    lamps = np.array(m.lamps, float)
    data = {"here": ("vector3", [HERE]), "axes": ("vector3", [[ALONG[0], 0, -ALONG[1]], [ACROSS[0], 0, -ACROSS[1]]]), "pieces": pieces_of(m), "looks": ("color", [[*c, kind] for _, c, _, kind in looks]), "parts": ("int", [part for _, _, part, _ in looks]),
            "lamps": ("vector3", game(back(lamps[:, :2]), lamps[:, 2])), "bright": ("float", lamps[:, 3]),
            "boards": ("vector3", [game(back([GL.DEPARTS, c]), GL.FLOOR + 6.3) for c in GL.HALVES])}
    size = packed.save(os.path.join(folder, "station_lyon.bin"), packed.variant(data))
    log("  station_lyon.bin: %d triangles, %d points, %.1f MB" % (sum(len(v["i"][1]) // 3 for v in data["pieces"].values()), sum(len(v["v"][1]) for v in data["pieces"].values()), size / 1e6))
    return all_, middle, seen, changes


if __name__ == "__main__":
    folder = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "assets", "paris")
    all_, middle, seen, changes = make(folder)
    for (name, way), (p, y) in all_.items():
        print(name, ("out", "in")[way], "%d m, tightest bend %d m, steepest %.1f%%" % (len(p) * STEP, radius(p).min(), np.abs(np.diff(y)).max() / STEP * 100))
        if "check" in sys.argv:
            u = to(p)[:, 0]
            for row in in_the_way(p, y, seen):
                k = int(row[0] / STEP)
                if u[k] > GL.END and shapely.line_locate_point(shapely.LineString(middle), shapely.points(p[k])) < 60:
                    print("   %6.0f m (%.0f, %.0f) %s from %.2f to %.2f, %d" % (row[0], *plan(p[k:k + 1])[0], *row[1:]))
