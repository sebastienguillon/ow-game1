"""Straightens the lanes and the white lines of the streets on the finished map (a change to roads.bin and to the chunks in assets/paris/).

  python straight.py   (a few minutes; bake.py does it at the end of every bake, after across.py and before clear_lanes.py and all that follow)

roads.py lays lanes and paint out in the middle between the curbs, which it measures every 2 m. Whatever is in the way of that measuring counts as a curb: the islands beside a bus lane or a row
of parked cars, a widened sidewalk, a bay. Where an island ends, the curb jumped back by up to 5 m, and all lines of the street swung over and back again (18% of them by more than 0.2 m within 50 m,
until 2026-12-31). Nobody paints a street like that: the paint runs straight on, past all islands.

  street    The lanes between two junctions move together, so they stay side by side. How they run is decided for the two outer ones, those between them follow.
  joint     Streets that go on straight behind a junction are worked out in one go, and what a car turns on its way across counts as well (LINK): until then the lines beyond a crossing often began
            a metre or more beside those before it.
  straight  Of all ways through a street the one that turns least, all its turns added up. A bend costs the same however one drives it, so nobody cuts a corner, but to swing out and back costs twice.
            At a street's end the way that it has there counts too (Street.ending), or the lines would run straight through every roundabout and leave its bends to the junctions.
            What it costs to lie elsewhere than before (DATA) keeps a line where it was as long as nothing speaks against it.
  room      No lane comes closer than CLEAR to a curb, a wall or a parked car, or closer than it was, and two streets on one roadway stay APART.
  paint     Every stroke moves as the lanes on both sides of it do, and lies on the triangles of its new place. Strokes in the middle of a lane go: there two streets ran into each other.

Only streets with paint change, and lanes keep their numbers. The turns at both ends follow. A finished map stays as it is.
"""
import collections
import concurrent.futures
import functools
import itertools
import os
import sys

import numpy as np
import shapely
from scipy import sparse
from scipy.ndimage import gaussian_filter1d, minimum_filter1d
from scipy.optimize import linprog

import across
import circles
import clear_lanes
from circles import PAINT, Network, thinned
from packed import read

CHUNK = 200
TILE = 1000                     # The streets of so large a square are done by one process (m).
STEP = 2.0                      # between two places where a street is looked at (m)
CLEAR = 1.2                     # from the middle of a lane to whatever stops a car (m)
APART = 2.8                     # from the middle of a lane to that of the street beside (m)
WIDE = 2.7                      # from lane to lane within a street, or as much as they had (m)
REACH = 4.0                     # So far to both sides one looks (m).
DATA, END = .0015, .06          # What it costs to lie 1 m elsewhere (rad per metre of the street), and to end there.
LINK, GAP = 1.1, 45.0           # What a turn within a junction counts, and how far apart the lanes on both sides of one may be (m).
ENDING, EVEN = (60, 40, 25), .08    # The way a street has at its end is read from so much of it (m), as soon as most of that lies this close to an even bend (m).
SOFT = 3.0                      # Its corners are rounded off over so many metres.
LEAST, WORTH = .1, .03          # A street stays as it is if no lane would move so far (m), or if they turn less by no more than this (rad).
WRONG = .25                     # Streets that turn so sharply that an axis can't describe their lanes stay as they are (m).
BESIDE, WIDER = 3.4, 6.0        # Paint goes with the lanes on both sides that are no further away (m); in wide streets with those that are, if the other one is about as far.
IN_LANE = .7                    # Paint closer than this to the middle of a lane is none that divides two (m).
TWIST = np.radians(15)          # No dash turns further than this.
THIN = .015, .03                # A lane that moved leaves out the points so close to a straight line, seen from above and in height (m): with one every STEP the whole map had 2.4 times as many.
DONE = "straight"               # A field of roads.bin that says so: a second time, a third of the lanes would move again, by .1 m and more.
PROUD = .012                    # Paint lies so far above the roadway (m).
UP = 256                        # The points of a chunk lie on a grid of 1/256 m.
STREET, SETTS = (6, 1), 4       # Asphalt with the style of a street, or gutters and lanes of cobbles, as in GROUND of bake.py.
YARD = .3172                    # Cobbles with a lighter tint than that of a lane belong to a court or a quay.


def along(q):
    return np.r_[0, np.cumsum(np.hypot(*np.diff(q, axis=0).T))]


def dense(q, step=.5):
    """A line (n, k) with a point every `step` metres."""
    s = along(q[:, :2])
    at = np.linspace(0, s[-1], max(int(s[-1] / step), 2) + 1)
    return np.column_stack([np.interp(at, s, q[:, k]) for k in range(q.shape[1])])


class Street:
    """The lanes between two junctions, each as its distance to the right of an axis, every STEP metres."""

    def __init__(self, lanes):
        """lanes: number -> places (x, z, height), all in the same direction."""
        d = {l: dense(q) for l, q in lanes.items()}
        # The axis is the longest lane without its corners, and goes on for 8 m beyond both ends.
        long = max(d.values(), key=len)[:, :2]
        n, pad = len(long), 24
        first, last = long[min(12, n - 1)] - long[0], long[-1] - long[max(n - 13, 0)]
        a = np.concatenate([long[0] + first / max(np.hypot(*first), .1) * np.arange(-pad, 0)[:, None] * .5, long, long[-1] + last / max(np.hypot(*last), .1) * np.arange(1, pad + 1)[:, None] * .5])
        a = gaussian_filter1d(a, 10, axis=0, mode="nearest")[pad - 16:n + pad + 16]
        s = along(a)
        self.s = np.linspace(0, s[-1], max(int(np.ceil(s[-1] / STEP)), 3) + 1)
        self.step = self.s[1]
        self.axis = np.column_stack([np.interp(self.s, s, a[:, k]) for k in (0, 1)])
        t = np.gradient(self.axis, axis=0)
        t /= np.maximum(np.hypot(*t.T), 1e-6)[:, None]
        self.right = np.column_stack([-t[:, 1], t[:, 0]])
        way = np.diff(self.axis, axis=0)
        way = np.arctan2(way[:, 1], way[:, 0])
        self.bend = (np.diff(way) + np.pi) % (2 * np.pi) - np.pi
        line, rows = shapely.LineString(self.axis), []
        for l, q in d.items():
            u = np.maximum.accumulate(shapely.line_locate_point(line, shapely.points(q[:, :2])))
            c, r = self.at(u, self.axis), self.at(u, self.right)
            off = ((q[:, :2] - c) * r).sum(axis=1)
            k = np.r_[True, np.diff(u) > 1e-6]
            rows.append((l, np.interp(self.s, u[k], off[k]), np.interp(self.s, u[k], q[k, 2]), u[0], u[-1], np.hypot(*(q[:, :2] - c - r * off[:, None]).T).max()))
        rows.sort(key=lambda row: np.median(row[1]))
        self.lanes = [row[0] for row in rows]
        self.x, self.y = (np.array([row[k] for row in rows]) for k in (1, 2))
        self.there = np.array([(self.s > a - STEP) & (self.s < b + STEP) for *_, a, b, _ in rows])
        self.wrong = max(row[5] for row in rows)
        # The places nearest to the ends of each lane.
        self.ends = np.array([[abs(self.s - e).argmin() for e in row[3:5]] for row in rows])
        self.outer = [0, len(rows) - 1] if len(rows) > 1 else [0]
        self.share = np.linspace(0, 1, len(rows)) if len(rows) > 1 else np.zeros(1)
        self.low, self.high = -REACH * np.ones_like(self.x), REACH * np.ones_like(self.x)

    def at(self, u, what):
        return np.column_stack([np.interp(u, self.s, what[:, k]) for k in (0, 1)])

    def places(self, x):
        return self.axis + self.right * x[:, None]

    def turns(self, x):
        """How much a line at these distances from the axis turns from place to place."""
        return self.bend + (x[2:] - 2 * x[1:-1] + x[:-2]) / self.step

    def restless(self, x):
        """How much it turns out and back again: nothing for a straight line, and nothing for an even bend (rad)."""
        t = self.turns(x)
        return abs(t).sum() - abs(t.sum())

    def soft(self, x):
        """The same line without corners."""
        p = self.places(x)
        n = min(12, len(p) - 1)
        q = np.concatenate([2 * p[0] - p[n:0:-1], p, 2 * p[-1] - p[-2:-n - 2:-1]])
        q = gaussian_filter1d(q, SOFT / self.step, axis=0)[n:n + len(p)]
        return ((q - self.axis) * self.right).sum(axis=1)

    def way_at(self, k, e, x):
        """Where a lane ends (e: 0 or 1), and which way it leads there."""
        i = self.ends[k, e]
        j = (i, i + 1) if e == 0 else (i - 1, i)
        p = self.axis[list(j)] + self.right[list(j)] * x[list(j), None]
        return p[e], np.arctan2(*(p[1] - p[0])[::-1])


    def ending(self, k, e):
        """Which way lane k of the street has at its end (e: 0 or 1), as far as an even bend tells, whatever it swings: the lines may leave that way no more than any other."""
        p = self.places(self.x[k])[self.there[k]]
        p = p[::-1] if e else p
        own = self.way_at(k, e, self.x[k])[1]
        for far in ENDING:
            q = p[:int(far / self.step) + 1] - p[0]
            if len(q) < 6:
                break
            d = q[-1] / max(np.hypot(*q[-1]), 1e-6)
            u, v = q @ d / far, q @ np.array([-d[1], d[0]])
            m, w = np.column_stack([np.ones(len(u)), u, u * u]), np.ones(len(u))
            for _ in range(12):                                                 # half of the places decide, not the mean of all
                a = (m * w[:, None]).T @ m + 1e-9 * np.eye(3)
                c = np.linalg.solve(a, (m * w[:, None]).T @ v)
                left = abs(v - m @ c)
                w = 1 / np.maximum(left, .02)
            if np.median(left) < EVEN:
                way = np.arctan2(d[1], d[0]) + np.arctan(c[1] / far) + (np.pi if e else 0)
                return (way - own + np.pi) % (2 * np.pi) - np.pi + own
        return own


def across_joint(a, i, xa, b, j, xb):
    """What a car turns at both ends of a junction, from lane i of a street to lane j of the next one, and how far it is across."""
    (p, d), (q, e) = a.way_at(i, 1, xa), b.way_at(j, 0, xb)
    far = max(np.hypot(*(q - p)), 1.0)
    chord = np.arctan2(*(q - p)[::-1]) if far > 1 else (d + e) / 2
    wrap = lambda v: (v + np.pi) % (2 * np.pi) - np.pi
    return wrap(chord - d), wrap(e - chord), far


def solve(streets, links):
    """How far the lanes of streets one behind the other move to the right at every place. links: for each joint the pairs of lanes that go on into each other. None for those that need not move."""
    # What is looked for: how far the outer lanes of all streets move, and how much is turned where; all of it as two numbers, one for each side.
    size = [len(t.s) for t in streets]
    first = np.r_[0, np.cumsum([len(t.outer) * n for t, n in zip(streets, size)])]
    moved = first[-1]
    row, column, value, now, weight = [], [], [], [], []
    rows = 0
    for t, n, f in zip(streets, size, first):
        for m, k in enumerate(t.outer):
            i = np.arange(n - 2)
            row.append(np.repeat(rows + i, 3)), column.append((f + m * n + i[:, None] + (0, 1, 2)).ravel()), value.append(np.tile(np.array([1, -2, 1]) / t.step, n - 2))
            now.append(t.turns(t.x[k]))
            weight.append(np.ones(n - 2))
            rows += n - 2
    for at, pairs in enumerate(links):
        a, b = streets[at], streets[at + 1]
        for i, j in pairs:
            one, two, far = across_joint(a, i, a.x[i], b, j, b.x[j])
            # The place of a lane within its street is shared out between the two outer ones.
            def put(r, t, k, place, by):
                base, n = first[at + (t is b)], len(t.s)
                for m, part in enumerate((1 - t.share[k], t.share[k])[:len(t.outer)]):
                    if part:
                        row.append([r]), column.append([base + m * n + place]), value.append([by * part])
            u, v = a.ends[i, 1], b.ends[j, 0]
            put(rows, b, j, v, 1 / far), put(rows, a, i, u, -1 / far - 1 / a.step), put(rows, a, i, u - 1, 1 / a.step)
            put(rows + 1, b, j, v + 1, 1 / b.step), put(rows + 1, b, j, v, -1 / b.step - 1 / far), put(rows + 1, a, i, u, 1 / far)
            now.append([one, two])
            weight.append(np.full(2, LINK * 2 / len(pairs)))
            rows += 2
    # Where nothing goes on behind a street, its way there is one that it should keep, or a bend would cost nothing if it were left to the junction.
    for at, (t, n, f) in enumerate(zip(streets, size, first)):
        for e, open_ in ((0, at == 0 or not links[at - 1]), (1, at == len(streets) - 1 or not links[at])):
            if not open_:
                continue
            for m, k in enumerate(t.outer):
                i = t.ends[k, e]
                row.append([rows] * 2), column.append(f + m * n + np.array([i, i + 1] if e == 0 else [i - 1, i])), value.append(np.array([-1, 1]) / t.step)
                now.append([t.way_at(k, e, t.x[k])[1] - t.ending(k, e)])
                weight.append([1.0])
                rows += 1
    turn = sparse.csr_matrix((np.concatenate(value), (np.concatenate(row), np.concatenate(column))), shape=(rows, moved))
    now, weight = np.concatenate(now), np.concatenate(weight)
    # Those between the outer lanes have to keep clear, too, and all of them keep their distance.
    room, most = [], []
    cost, low, high = [], [], []
    for at, (t, n, f) in enumerate(zip(streets, size, first)):
        one = sparse.identity(n, format="csr")
        put = lambda a, b: sparse.hstack([sparse.csr_matrix((n, f)), a, b, sparse.csr_matrix((n, moved - f - 2 * n))])
        for k in range(1, len(t.x) - 1):
            both = put(one * (1 - t.share[k]), one * t.share[k])
            tight = (t.high[k] < REACH) | (t.low[k] > -REACH)
            room += [both.tocsr()[tight], -both.tocsr()[tight]]
            most += [t.high[k][tight], -t.low[k][tight]]
        if len(t.x) > 1:
            wide = t.x[-1] - t.x[0]
            room.append(put(one, -one))
            most.append(wide - np.minimum(wide, WIDE * (len(t.x) - 1)))
        for k in t.outer:
            c = np.where(t.there[k], DATA * t.step, 1e-5)
            c[t.ends[k, 0]] += END if at == 0 or not links[at - 1] else END / 3
            c[t.ends[k, 1]] += END if at == len(streets) - 1 or not links[at] else END / 3
            cost.append(c), low.append(t.low[k]), high.append(t.high[k])
    cost, low, high = map(np.concatenate, (cost, low, high))
    flip = sparse.identity(rows)
    more = {}
    if room:
        room = sparse.vstack(room)
        more = dict(A_ub=sparse.hstack([room, -room, sparse.csr_matrix((room.shape[0], 2 * rows))]).tocsr(), b_ub=np.concatenate(most))
    found = linprog(np.concatenate([cost, cost, weight, weight]), A_eq=sparse.hstack([turn, -turn, -flip, flip]).tocsr(), b_eq=-now, method="highs-ds",
        bounds=np.column_stack([np.zeros(2 * (moved + rows)), np.concatenate([high, -low, np.full(2 * rows, np.inf)])]), **more)
    if found.status:
        return [None] * len(streets)
    shift, out = found.x[:moved] - found.x[moved:2 * moved], []
    for t, n, f in zip(streets, size, first):
        z = np.array([t.soft(t.x[k] + shift[f + m * n:f + (m + 1) * n]) - t.x[k] for m, k in enumerate(t.outer)])
        out.append(None if abs(z[t.there[t.outer]]).max() < LEAST else z[0] * (1 - t.share[:, None]) + z[-1] * t.share[:, None])
    return out


def in_rows(lanes, streets, turns):
    """Puts streets one behind the other that go on straight behind a junction. streets: both ends -> lanes, and whether they lead from the first to the second.
    Returns rows of streets: for each its lanes, and whether they lead along the row, and for each joint the pairs of lanes that go on into each other."""
    of = {l: key for key, some in streets.items() for l, _ in some}
    ahead = {l: a for some in streets.values() for l, a in some}
    def end(q):
        s = along(q[:, :2])
        d = q[0, :2] - [np.interp(min(8, s[-1]), s, q[:, k]) for k in (0, 1)]
        return q[0, :2], d / max(np.hypot(*d), 1e-6)
    leaves, arrives = {l: end(lanes[l]) for l in of}, {l: end(lanes[l][::-1]) for l in of}
    # Both ends of a joint -> its pairs of lanes, with how far they miss each other. An end is a street, and whether it is the second end of it.
    joint = collections.defaultdict(list)
    for a, b in turns:
        if a in of and b in of and of[a] != of[b]:
            (p, d), (q, e) = arrives[a], leaves[b]
            gap = np.hypot(*(q - p))
            if d @ -e > .97 and gap < GAP and (gap < 2 or (q - p) @ (d - e) / 2 > .85 * gap):
                off = abs((q - p) @ np.array([-d[1], d[0]]))
                x, y = ((of[a], ahead[a]), a), ((of[b], not ahead[b]), b)
                x, y = sorted((x, y))
                joint[x[0], y[0]].append((off, x[1], y[1]))
    pairs = {}
    for ends, some in joint.items():
        used, kept = set(), []
        for off, a, b in sorted(some):
            if a not in used and b not in used:
                used |= {a, b}
                kept.append((a, b))
        pairs[ends] = kept, sum(off for off, *_ in some[:1])
    best = {}
    for (x, y), (kept, off) in pairs.items():
        for a, b in ((x, y), (y, x)):
            best[a] = max(best.get(a, ((0, 0), None)), ((len(kept), -off), b))
    next_ = {a: b for a, (_, b) in best.items() if best[b][1] == a}
    rows, seen = [], set()
    # Those without a street before them come first. What is left then goes around in a circle.
    for key, back in [*((key, e) for key in streets for e in (False, True) if (key, e) not in next_), *((key, False) for key in streets)]:
        if key in seen:
            continue
        row, links, at = [], [], (key, back)
        while at and at[0] not in seen:
            key, back = at                                                      # it begins at this end, the second one if `back`
            seen.add(key)
            if row:
                kept = pairs[min(last, at), max(last, at)][0]
                links.append(kept if last < at else [(b, a) for a, b in kept])
            row.append([(l, a != back) for l, a in streets[key]])
            last = key, not back
            at = next_.get(last)
        rows.append((row, links))
    return rows


def parking(spaces, ways):
    """Leave a gap in the row of parked cars on Boulevard Ney eastbound. Where the curb steps in, parking around the bend makes both lanes swerve."""
    x, _, z = spaces.T
    keep = ~((x > -460) & (x < -436) & (z > -4820) & (z < -4816))
    return spaces[keep], ways[keep]


@functools.lru_cache(1)
def network(out):
    """What every process needs to know of all lanes: their places (x, z, height), all pieces of lanes, the lanes as lines, and the parking spaces."""
    r = read(os.path.join(out, "roads.bin"))
    lanes = [q.astype(float)[:, [0, 2, 1]] for q in np.split(r["lane_points"].reshape(-1, 3), r["lane_at"][1:-1])]
    line = np.array([shapely.LineString(q[:, :2]) if len(q) > 1 else shapely.LineString() for q in lanes], dtype=object)
    p = np.concatenate(lanes)
    of = np.repeat(np.arange(len(lanes)), [len(q) for q in lanes])
    on = np.flatnonzero(of[1:] == of[:-1])
    pieces = np.stack([p[on], p[on + 1]], axis=1)
    spaces, ways = parking(r["spaces"].reshape(-1, 3), r["space_ways"].reshape(-1, 2))
    return lanes, pieces, of[on], shapely.STRtree(shapely.linestrings(pieces[:, :, :2])), line, spaces.astype(float), ways.astype(float)


def ordinary(out):
    """All streets that may change, in rows: none of the ring road, of the large roundabouts, and where somebody has moved a lane by hand."""
    lanes, _, _, _, line, *_ = network(out)
    r = read(os.path.join(out, "roads.bin"))
    fast = np.frombuffer(bytes(r["lane_fast"]), "u1") > 0
    fixed = {int(l) for c in circles.CIRCLES.values() for l in circles.around(r, c["line"], c["curbs"])}
    # What was moved by hand stays there: no curb says why.
    held = [np.array(place) for some in clear_lanes.MOVED.values() for place, *_ in some] + [np.array(p) for places in (*clear_lanes.GONE.values(), *clear_lanes.BEGIN.values()) for p in places] \
        + [np.array(place) for g in across.GATES.values() for place, *_ in g["lanes"]]
    for place in held:
        fixed |= set(np.flatnonzero(shapely.distance(line, shapely.Point(place)) < 5).tolist())
    streets = collections.defaultdict(list)
    for l, (a, b) in enumerate(zip(r["lane_from"].tolist(), r["lane_to"].tolist())):
        if not fast[l] and len(lanes[l]) > 1:
            streets[min(a, b), max(a, b)].append((l, a < b))
    streets = {key: some for key, some in sorted(streets.items()) if not any(l in fixed for l, _ in some)}
    return in_rows(lanes, streets, zip(r["turn_from"].tolist(), r["turn_to"].tolist()))


@functools.lru_cache(24)
def surface(out, i, j):
    """The triangles of the ground in a chunk, and which of them are roadway."""
    path = os.path.join(out, "chunk_%d_%d.bin" % (i, j))
    if not os.path.exists(path):
        return np.empty((0, 3, 3)), np.zeros(0, bool)
    d = read(path)
    t = d["i"].reshape(-1, 3)[:d["ground"]]
    (layer, style), tint = d["u"].reshape(-1, 2)[t[:, 0]].T, d["c"].reshape(-1, 4)[t[:, 0], 0]
    return d["v"].reshape(-1, 3)[t].astype(float) + (i * CHUNK, 0, j * CHUNK), (layer == STREET[0]) & (style == STREET[1]) | (layer == SETTS) & (style == 0) & (tint < YARD)


def strokes(d, i, j):
    """The paint of a chunk: for each stroke its two triangles, and its four corners."""
    t, u = d["i"][1].reshape(-1, 3), d["u"][1].reshape(-1, 2)
    paint = np.flatnonzero((u[t[:, 0]] == PAINT).all(axis=1) & (np.arange(len(t)) >= d["ground"])).reshape(-1, 2)
    if (t[paint[:, 0]][:, [0, 2]] != t[paint[:, 1]][:, [1, 2]]).any():
        raise RuntimeError("chunk %d, %d: the paint does not lie there in strokes of two triangles" % (i, j))
    corners = np.column_stack([t[paint[:, 0]], t[paint[:, 1], 0]])
    return paint, corners, d["v"][1].reshape(-1, 3)[corners].astype(float) + (i * CHUNK, 0, j * CHUNK)


def undone(d, name):
    """A chunk with its paint where it lay before this script moved it, or d itself if it never did."""
    if "paint_at" not in d:
        return d
    n, *some = d["paint_at"][1]
    corners = strokes(d, 0, 0)[1]
    if len(corners) != n:
        raise RuntimeError("%s: its paint has changed since straight.py moved it. Write its sheet again (bake.py export)" % name)
    v = d["v"][1].reshape(-1, 3).astype(float).copy()
    v[corners[some]] += np.frombuffer(d["paint_was"], "<i2").reshape(-1, 4, 3) / UP
    return {**{k: w for k, w in d.items() if k not in ("paint_at", "paint_was")}, "v": ("vector3", v)}


def _undone(job):
    out, names = job
    found = ((name, d, undone(d, name)) for name in names for d in [read(os.path.join(out, name), kinds=True)])
    return [(name, new) for name, d, new in found if new is not d]


def undo(out, write, log=print):
    """Puts the paint back where it was. A bake of a few sheets makes all lanes anew, but leaves the chunks of the others as they are: moved once more with their lanes, their lines would stray twice as far to the other side."""
    names = sorted(f for f in os.listdir(out) if f.startswith("chunk_") and f.endswith(".bin"))
    count = 0
    with concurrent.futures.ProcessPoolExecutor(int(os.environ.get("BAKE_SHEETS", 3))) as pool:
        for found in pool.map(_undone, [(out, names[k:k + 100]) for k in range(0, len(names), 100)]):
            for name, d in found:
                write(name, d)
                count += 1
    if count:
        log("  the white lines of %d chunks lie where they were before straight.py" % count)


def kinds(q):
    """Which strokes are dashes between lanes, which belong to a line where one stops at the lights, and which way each points. Those of the ring road are wider, and none of our business."""
    side = np.roll(q, -1, axis=1) - q
    far = np.linalg.norm(side, axis=2)
    most, least = far.max(axis=1), far.min(axis=1)
    way = side[np.arange(len(q)), far.argmax(axis=1)][:, [0, 2]]
    return (abs(most - 3.05) < .25) & (least < .146), (most < .7) & (least < .2), way / np.maximum(np.hypot(*way.T), 1e-6)[:, None]


def obstacles(out, chunks, spaces, ways):
    """What stops a car, as pieces of line with their heights: ground that is no roadway, whatever stands on it, and parked cars."""
    some = []
    for i, j in chunks:
        t, street = surface(out, i, j)
        if len(t):
            t = np.concatenate([t[~street], clear_lanes.upright(out, i, j)[0]])
            some.append(np.stack([t, np.roll(t, -1, axis=1)], axis=2).reshape(-1, 2, 3))
    long, side = (np.column_stack([a, np.zeros(len(ways)), b]) for a, b in ((ways[:, 0] * 2.3, ways[:, 1] * 2.3), (-ways[:, 1] * .9, ways[:, 0] * .9)))
    car = np.stack([spaces + long + side, spaces - long + side, spaces - long - side, spaces + long - side], axis=1)
    some.append(np.stack([car, np.roll(car, -1, axis=1)], axis=2).reshape(-1, 2, 3))
    some = np.concatenate(some)
    return some[np.hypot(*(some[:, 0] - some[:, 1])[:, [0, 2]].T) > .02]


def hits(p, d, y, tree, a, b):
    """Where rays from places p in directions d (REACH long) meet pieces of line from a to b (x, z, height): which ray, which piece, and how far away."""
    i, j = tree.query(shapely.linestrings(np.stack([p, p + d * REACH], axis=1)), predicate="intersects")
    u, w, v = (b - a)[j], a[j, :2] - p[i], d[i]
    k = v[:, 0] * u[:, 1] - v[:, 1] * u[:, 0]
    k[abs(k) < 1e-9] = 1e-9
    far = (w[:, 0] * u[:, 1] - w[:, 1] * u[:, 0]) / k
    over = a[j, 2] + u[:, 2] * np.clip((w[:, 0] * v[:, 1] - w[:, 1] * v[:, 0]) / k, 0, 1) - y[i]
    ok = (over > -.6) & (over < 1.4) & (far > -1e-6)
    return i[ok], j[ok], far[ok]


def rooms(out, streets, walls):
    """Works out how far each lane may move to both sides at every place."""
    lanes, pieces, of, near, *_ = network(out)
    p, d, y = np.concatenate([s.places(x) for s in streets for x in s.x]), np.concatenate([s.right for s in streets for _ in s.x]), np.concatenate([s.y.ravel() for s in streets])
    number = np.repeat(np.arange(len(streets)), [s.x.size for s in streets])
    mine = np.full(len(lanes), -1)
    for n, s in enumerate(streets):
        mine[s.lanes] = n
    tree = shapely.STRtree(shapely.linestrings(walls[:, :, [0, 2]]))
    a, b = walls[:, 0][:, [0, 2, 1]], walls[:, 1][:, [0, 2, 1]]
    room = []
    for side in (-1, 1):
        least = np.full(len(p), REACH)
        i, _, far = hits(p, d * side, y, tree, a, b)
        np.minimum.at(least, i, np.maximum(far - CLEAR, 0))
        # Each of two streets side by side gets half of what there is between them.
        i, j, far = hits(p, d * side, y, near, pieces[:, 0], pieces[:, 1])
        way = pieces[j, 1, :2] - pieces[j, 0, :2]
        beside = (abs((way * d[i]).sum(axis=1)) < .7 * np.hypot(*way.T)) & (mine[of[j]] != number[i])
        np.minimum.at(least, i[beside], np.maximum(far[beside] - APART, 0) / 2)
        room.append(least)
    n = 0
    for s in streets:
        for k in range(len(s.x)):
            left, right = (np.where(s.there[k], r[n:n + len(s.s)], REACH) for r in room)
            s.low[k], s.high[k] = -minimum_filter1d(left, 3, mode="nearest"), minimum_filter1d(right, 3, mode="nearest")
            n += len(s.s)


def straightened(out, rows):
    """For the lanes of these rows of streets (in_rows) that move: number -> how far along it, and which way it goes there (x, z). And how many streets have paint, and how many are too crooked."""
    lanes, *_, line, spaces, ways = network(out)
    box = lambda q, far: {(int(i), int(j)) for i, j in np.unique(np.floor(np.concatenate([q[:, :2] + (x, z) for x in (-far, far) for z in (-far, far)]) / CHUNK).astype(int), axis=0)}
    # Only streets with paint beside their lanes.
    chunks = set().union(*(box(lanes[l], BESIDE) for streets, _ in rows for street in streets for l, _ in street))
    paint = []
    for i, j in sorted(chunks):
        path = os.path.join(out, "chunk_%d_%d.bin" % (i, j))
        if os.path.exists(path):
            q = strokes(undone(read(path, kinds=True), path), i, j)[2]
            if len(q):
                paint.append(q[kinds(q)[0]].mean(axis=1))
    if not paint:
        return {}, 0, 0
    tree = shapely.STRtree(shapely.points(np.concatenate(paint)[:, [0, 2]]))
    todo, painted, crooked = [], 0, 0
    for streets, joints in rows:
        row, links = [], []
        for street, link in zip(streets, [[], *joints]):
            t = None
            if len(tree.query([line[l] for l, _ in street], predicate="dwithin", distance=2.6)[0]):
                painted += 1
                t = Street({l: lanes[l] if ahead else lanes[l][::-1] for l, ahead in street})
                if t.wrong > WRONG:
                    crooked += 1
                    t = None
            if row and t:
                a, b = ({l: k for k, l in enumerate(v.lanes)} for v in (row[-1], t))
                links.append([(a[i], b[j]) for i, j in link])
                row.append(t)
            elif t:
                row.append(t)
            elif row:
                todo.append((row, links))
                row, links = [], []
        if row:
            todo.append((row, links))
    todo = [(row, links) for row, links in todo if max(t.restless(t.x[k]) for t in row for k in t.outer) > WORTH
        or any(abs(v) > WORTH for a, b, pairs in zip(row, row[1:], links) for i, j in pairs for v in across_joint(a, i, a.x[i], b, j, b.x[j])[:2])]
    if not todo:
        return {}, painted, crooked
    all_ = [t for row, _ in todo for t in row]
    chunks = set().union(*(box(lanes[l], REACH) for t in all_ for l in t.lanes))
    q = np.concatenate([lanes[l][:, :2] for t in all_ for l in t.lanes])
    here = ((spaces[:, [0, 2]] > q.min(axis=0) - 8) & (spaces[:, [0, 2]] < q.max(axis=0) + 8)).all(axis=1)
    rooms(out, all_, obstacles(out, sorted(chunks), spaces[here], ways[here]))
    moved = {}
    for row, links in todo:
        for t, z in zip(row, solve(row, links)):
            if z is None:
                continue
            for k, l in enumerate(t.lanes):
                # From the axis back to the lane itself, which keeps whatever it does within a STEP.
                q = lanes[l][:, :2]
                long = along(q)
                at = np.unique(np.r_[long, np.arange(0, long[-1], STEP)])
                u = shapely.line_locate_point(shapely.LineString(t.axis), shapely.points(np.column_stack([np.interp(at, long, q[:, c]) for c in (0, 1)])))
                moved[l] = at, t.at(u, t.right) * np.interp(u, t.s, z[k])[:, None]
    return moved, painted, crooked


def _straightened(job):
    return straightened(*job)


def heights(out, i, j, q, y):
    """How high the roadway lies at places q (x, z) in or beside a chunk, on the triangle that comes nearest to the height y. NAN where there is none."""
    t = [surface(out, i + a, j + b) for a, b in itertools.product((-1, 0, 1), repeat=2)]
    t = np.concatenate([t_[street] for t_, street in t])
    low, high = q.min(axis=0) - 1, q.max(axis=0) + 1
    t = t[((t[:, :, [0, 2]].max(axis=1) > low) & (t[:, :, [0, 2]].min(axis=1) < high)).all(axis=1)]
    out_ = np.full(len(q), np.nan)
    if not len(t):
        return out_
    a, b, c = t[:, 0], t[:, 1], t[:, 2]
    k = (b[:, 2] - c[:, 2]) * (a[:, 0] - c[:, 0]) + (c[:, 0] - b[:, 0]) * (a[:, 2] - c[:, 2])
    t, a, b, c, k = (v[abs(k) > 1e-6] for v in (t, a, b, c, k))
    n, m = shapely.STRtree(shapely.polygons(t[:, :, [0, 2]])).query(shapely.points(q), predicate="dwithin", distance=.004)
    x, z = q[n].T
    u = ((b[m, 2] - c[m, 2]) * (x - c[m, 0]) + (c[m, 0] - b[m, 0]) * (z - c[m, 2])) / k[m]
    v = ((c[m, 2] - a[m, 2]) * (x - c[m, 0]) + (a[m, 0] - c[m, 0]) * (z - c[m, 2])) / k[m]
    h = u * a[m, 1] + v * b[m, 1] + (1 - u - v) * c[m, 1]
    order = np.argsort(-abs(h - y[n]), kind="stable")                           # the nearest comes last, and stays
    out_[n[order]] = h[order]
    return out_


def repainted(out, i, j, near):
    """A chunk with its paint in the new places, and how many strokes moved and went. near: the lanes around it, each with its old places (x, z), how far along they are, and the way that each goes."""
    name = "chunk_%d_%d.bin" % (i, j)
    here = read(os.path.join(out, name), kinds=True)
    d = undone(here, name)
    paint, corners, q = strokes(d, i, j)
    if not len(q):
        return None
    dash, stop, way = kinds(q)
    line = shapely.linestrings(np.concatenate([p for p, _, _ in near]), indices=np.repeat(np.arange(len(near)), [len(p) for p, _, _ in near]))
    new_line = shapely.linestrings(np.concatenate([p + go for p, _, go in near]), indices=np.repeat(np.arange(len(near)), [len(p) for p, _, _ in near]))
    # One row of numbers for all lanes: how far along, 1e5 more for each lane.
    row = np.concatenate([s + 1e5 * k for k, (_, s, _) in enumerate(near)])
    place, go = np.concatenate([p for p, _, _ in near]), np.concatenate([g for _, _, g in near])
    off = np.zeros((len(q), 4, 2))
    seen = np.zeros(len(q), bool)
    # Beyond its end a lane goes on for the paint that has nothing else beside it: many end before the painted line does.
    def longer(p, far):
        a, b = p[0] - p[1], p[-1] - p[-2]
        return np.concatenate([[p[0] + a / max(np.hypot(*a), 1e-6) * far], p, [p[-1] + b / max(np.hypot(*b), 1e-6) * far]])
    ends = np.array([shapely.LineString(longer(p, 14.0)) for p, _, _ in near], dtype=object)
    for lines in (line, ends):
        some = np.flatnonzero(dash | stop) if lines is line else np.flatnonzero(dash & ~seen)
        if not len(some):
            continue
        # Two places on every stroke, at both ends of a dash.
        c = q[some][:, :, [0, 2]]
        two = np.stack([c.mean(axis=1) + way[some] * f for f in (-1.5, 1.5)], axis=1)
        two = np.where(dash[some][:, None, None], two, c.mean(axis=1)[:, None])
        pts = shapely.points(two.reshape(-1, 2))
        n, k = shapely.STRtree(lines).query(pts, predicate="dwithin", distance=WIDER)
        s = shapely.line_locate_point(line[k], pts[n])
        length = np.array([at[-1] for _, at, _ in near])
        ahead = np.column_stack([np.interp(np.minimum(s + .3, length[k]) + 1e5 * k, row, place[:, a]) - np.interp(np.maximum(s - .3, 0) + 1e5 * k, row, place[:, a]) for a in (0, 1)])
        ahead /= np.maximum(np.hypot(*ahead.T), 1e-6)[:, None]
        w = way[some][n // 2]
        with_ = abs((ahead * w).sum(axis=1))
        ok = np.where(dash[some][n // 2], with_ > .9, with_ < .5)
        n, k, s, ahead = n[ok], k[ok], s[ok], ahead[ok]
        v = shapely.get_coordinates(pts)[n] - np.column_stack([np.interp(s + 1e5 * k, row, place[:, a]) for a in (0, 1)])
        # The same side for all lanes, whichever way they lead.
        across_ = np.where(dash[some][n // 2][:, None], np.column_stack([-way[some][n // 2][:, 1], way[some][n // 2][:, 0]]), way[some][n // 2])
        beside = (v * across_).sum(axis=1)
        g = np.column_stack([np.interp(s + 1e5 * k, row, go[:, a]) for a in (0, 1)])
        best = np.full((2, len(pts)), np.inf)
        goes = np.zeros((2, len(pts), 2))
        for side, on in enumerate((beside <= 0, beside > 0)):
            o = np.flatnonzero(on)
            o = o[np.argsort(-abs(beside[o]), kind="stable")]
            best[side, n[o]], goes[side, n[o]] = np.maximum(abs(beside[o]), .01), g[o]
        a, b = best
        have = best < np.maximum(BESIDE, np.where(np.isfinite(best[::-1]), np.minimum(1.3 * best[::-1], WIDER), 0))
        with np.errstate(invalid="ignore"):
            mix = np.where((have[0] & have[1])[:, None], (goes[0] * b[:, None] + goes[1] * a[:, None]) / (a + b)[:, None], np.where(have[0][:, None], goes[0], goes[1]))
        mix[~have.any(axis=0)] = 0
        mix = mix.reshape(-1, 2, 2)
        # A stop line slides along itself, or it would come out ragged where the street crosses it at an angle.
        along_ = (mix * way[some][:, None]).sum(axis=2)
        far = (mix ** 2).sum(axis=2)
        slide = np.where(abs(along_) > .5 * np.sqrt(far), far / np.where(abs(along_) < 1e-6, 1, along_), along_)[:, :, None] * way[some][:, None]
        mix = np.where(dash[some][:, None, None], mix, slide)
        # Each corner goes with the end of the stroke that it is at.
        u = ((c - two[:, :1]) * way[some][:, None]).sum(axis=2) / 3
        u = np.where(dash[some][:, None], np.clip(u, 0, 1), 0)[:, :, None]
        off[some] = mix[:, :1] * (1 - u) + mix[:, 1:] * u
        seen[some] = have.any(axis=0).reshape(-1, 2).any(axis=1)
    # A dash whose ends go with different lanes would come out twisted: it keeps its shape, and goes with the mean of both.
    long = (q[:, 2] + q[:, 3] - q[:, 0] - q[:, 1])[:, [0, 2]] / 2
    after = long + (off[:, 2] + off[:, 3] - off[:, 0] - off[:, 1]) / 2
    was, is_ = np.hypot(*long.T), np.hypot(*after.T)
    twisted = dash & ((abs(is_ - was) > .1) | ((long * after).sum(axis=1) < np.cos(TWIST) * was * is_))
    off[twisted] = off[twisted].mean(axis=1)[:, None]
    new = q.copy()
    new[:, :, [0, 2]] += off
    moved = np.hypot(*off.transpose(2, 0, 1)).max(axis=1) > .005
    if moved.any():
        m = np.flatnonzero(moved)
        old, now = (heights(out, i, j, w[m][:, :, [0, 2]].reshape(-1, 2), q[m][:, :, 1].ravel() - PROUD).reshape(-1, 4) for w in (q, new))
        fits = (abs(now - q[m][:, :, 1] + PROUD) < .4).all(axis=1) & (abs(old - q[m][:, :, 1] + PROUD) < .1).all(axis=1)
        new[m[fits], :, 1] = now[fits] + PROUD
        # Where the roadway bulges between its corners, a stroke lies higher.
        a, b, lift = new[m[fits]], np.roll(new[m[fits]], -1, axis=1), 0
        for f in (.25, .5, .75):
            p = a * (1 - f) + b * f
            g = heights(out, i, j, p[:, :, [0, 2]].reshape(-1, 2), p[:, :, 1].ravel() - PROUD).reshape(-1, 4)
            lift = np.maximum(lift, np.where(abs(g - p[:, :, 1]) < .2, g - p[:, :, 1], -1).max(axis=1) + PROUD / 2)
        new[m[fits], :, 1] += np.clip(lift, 0, .03)[:, None]
        new[m[~fits]] = q[m[~fits]]                                             # no roadway there that we know
        moved[m[~fits]] = False
    # Dashes along the middle of a lane.
    gone = np.zeros(len(q), bool)
    some = np.flatnonzero(dash)
    if len(some):
        mid = new[some][:, :, [0, 2]].mean(axis=1)
        n, k = shapely.STRtree(new_line).query(shapely.points(mid), predicate="dwithin", distance=IN_LANE)
        s = shapely.line_locate_point(new_line[k], shapely.points(mid[n]))
        a, b = (shapely.get_coordinates(shapely.line_interpolate_point(new_line[k], np.clip(s + e, 0, shapely.length(new_line[k])))) for e in (-1.0, 1.0))
        e = (b - a) / np.maximum(np.hypot(*(b - a).T), 1e-6)[:, None]
        gone[some[n[abs((e * way[some[n]]).sum(axis=1)) > .95]]] = True
    if not moved.any() and not gone.any():
        return None if d is here else (name, d, 0, 0)
    v = d["v"][1].reshape(-1, 3).astype(float).copy()
    m = np.flatnonzero(moved)
    if len(m):
        used = np.bincount(d["i"][1], minlength=len(v))
        if (used[corners[m][:, [0, 2]]] != 2).any() or (used[corners[m][:, [1, 3]]] != 1).any():
            raise RuntimeError("%s: two strokes of paint share a corner" % name)
        v[corners[m]] = np.round((new[m] - (i * CHUNK, 0, j * CHUNK)) * UP) / UP
        # For undone(): how many strokes there are, which of them moved, and how far each corner of theirs came.
        m = np.flatnonzero(moved & ~gone)
        back = np.round((q[m] - (i * CHUNK, 0, j * CHUNK) - v[corners[m]]) * UP)
        d["paint_at"] = "int", np.r_[len(q) - gone.sum(), (np.cumsum(~gone) - 1)[m]]
        d["paint_was"] = back.astype("<i2").tobytes()
        d["v"] = "vector3", v
    if gone.any():
        kept, index = np.unique(np.delete(d["i"][1].reshape(-1, 3), paint[gone].ravel(), axis=0), return_inverse=True)
        for k, width in (("v", 3), ("n", 3), ("c", 4), ("u", 2)):
            d[k] = d[k][0], d[k][1].reshape(-1, width)[kept]
        d["i"] = "int", index.reshape(-1)
    return name, d, int(moved.sum()), int(gone.sum())


def _repainted(job):
    out, some = job
    return [found for found in (repainted(out, *one) for one in some) if found]


def make(out, write, log=print):
    """Changes the finished map in the folder `out`."""
    out = os.path.abspath(out)
    if DONE in read(os.path.join(out, "roads.bin")):
        log("  the white lines run straight on already")
        return {}
    old, rows = network(out)[0], ordinary(out)
    tiles = collections.defaultdict(list)
    for row, links in rows:
        q = old[row[len(row) // 2][0][0]]
        tiles[tuple((q[len(q) // 2, :2] // TILE).tolist())].append((row, links))
    at_once = int(os.environ.get("BAKE_SHEETS", 3))
    with concurrent.futures.ProcessPoolExecutor(at_once) as pool:
        moved, painted, crooked = {}, 0, 0
        for some, n, k in pool.map(_straightened, [(out, tiles[t]) for t in sorted(tiles, key=lambda t: -sum(len(row) for row, _ in tiles[t]))]):
            moved.update(some)
            painted += n
            crooked += k
        net = Network(read(os.path.join(out, "roads.bin")))
        parked = len(net.spaces)
        net.spaces, net.ways = parking(net.spaces, net.ways)
        lanes = clear_lanes.Lanes(net, out)
        for l in sorted(moved):
            at, go = moved[l]
            way = net.lanes[l]
            p = np.column_stack([np.interp(at, along(way[:, [0, 2]]), way[:, k]) for k in range(3)])
            q = p.copy()
            q[:, [0, 2]] += go
            # On the ground the new place has a height of its own. A deck has none that we know: there the old one stays.
            was, is_ = lanes.ground.at(p[:, [0, 2]]), lanes.ground.at(q[:, [0, 2]])
            k = (abs(was - p[:, 1]) < .3) & (abs(is_ - was) < .3)
            q[k, 1] += (is_ - was)[k]
            lanes.follow(l, thinned(q, THIN))
        # The paint, with all lanes around it: those that stay hold theirs.
        near = collections.defaultdict(set)
        for l in range(len(old)):
            if len(old[l]) > 1:
                for i, j in np.unique(np.floor(np.concatenate([old[l][:, :2] + (x, z) for x in (-20, 20) for z in (-20, 20)]) / CHUNK).astype(int), axis=0).tolist():
                    near[i, j].add(l)
        def lane(l):
            q = old[l][:, :2]
            if l not in moved:
                return q, along(q), np.zeros_like(q)
            at, go = moved[l]
            return np.column_stack([np.interp(at, along(q), q[:, k]) for k in (0, 1)]), at, go
        jobs = [(*at, [lane(l) for l in sorted(near[at])]) for at in sorted(near) if os.path.exists(os.path.join(out, "chunk_%d_%d.bin" % at))]
        count = np.zeros(3, int)
        for found in pool.map(_repainted, [(out, jobs[k:k + 24]) for k in range(0, len(jobs), 24)]):
            for name, d, *n in found:
                write(name, d)
                count += 1, *n
    across.settle(net, out)
    changed = lanes.changed()
    lanes.agree(changed)
    full = parked - len(net.spaces)
    write("roads.bin", {**net.packed(), DONE: b"\1"})
    log("  %d lanes lie straighter, of %d streets with paint, and %d turns follow them; %d parking spaces taken away; %d streets are too crooked for it" % (len(moved), painted, sum(w >= lanes.n for w in changed), full, crooked))
    log("  %d strokes of paint moved in %d chunks, %d taken away that lay in the middle of a lane" % (count[1], count[0], count[2]))
    return moved


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    import bake
    make(bake.OUT, bake.write)
    bake.written()
