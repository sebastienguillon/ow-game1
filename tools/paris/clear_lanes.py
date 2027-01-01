"""Keeps the lanes of ordinary streets clear of whatever stands on the finished map (a change to roads.bin in assets/paris/, and to a chunk with a wall nobody sees).

  python clear_lanes.py   (40 s; bake.py does it at the end of every bake, after straight.py and before walks.py, stops.py, merges.py, groups.py, lights.py, buses.py, street_list.py and
                          map_names.py, which have to follow)

roads.py lays the lanes out by the plan of the survey. What is built later it doesn't know: the parapets of viaducts and bridges, whose ends reach into the street, and the houses, which the
register lets a street pass under. A car that drives on rails goes through all of it, one with a body gets stuck.

  houses    A lane that leads through a house begins behind it, or goes, with those that lead nowhere without it.
  aside     A lane or a turn that something stands beside, or in, swings around it along the cheapest line (COSTS). The turns at its ends follow, and who was parked there leaves.
  swap      Where it can't because of the lane beside it, that one makes room.
  MOVED     Lanes that are led around something by hand: what lies further away than AROUND, or a drop, which is no obstacle that one could hit.
  ON_GROUND Which of those cross a slope and need new heights along the whole swing.
  GONE      Lanes that lead against something and have no way around it.
  BEGIN     Lanes that nobody turns into, and that begin badly: they begin a little further on.
  GHOSTS    Walls that stop a car, but that nobody sees.

The log names what is left ("SOMETHING STANDS BESIDE A LANE"). Two of those are ridges of a hand's breadth on a slope, which stop nobody. A finished map stays as it is, but for a few centimetres.
"""
import functools
import itertools
import os
import sys
from concurrent.futures import ThreadPoolExecutor

import numpy as np
import shapely
from scipy.ndimage import gaussian_filter1d
from scipy.spatial import cKDTree

import across
from circles import PARKED, RIGHT, Network, curve
from packed import read
from walks import Ground

CHUNK = 200
LEVELS = .3, .7, 1.1            # What a car hits stands so high above the lane (m).
TOUCHED = .95                   # Something so close to the middle of a lane touches a wide car (m)...
STUCK = .82                     # ...and so close a narrow one: the log names what is left of these.
SWING = 14.0                    # A lane begins to swing aside no sooner than so long before (m).
AROUND = 5.0                    # What may be in the way there: everything so close. A lane moves 1 m less at most (m).
APART = 2.4                     # Two lanes side by side are at least so far apart, or as far as they were (m).
CURB = .1                       # The roadway is no curb if it is less than this above the lane (m).
ROUNDS = 3                      # How often it looks at a lane.
SHORTEST = 12.0                 # What is left of a lane behind a house is worth something from this length on (m).
# What a metre costs that leads closer than .9 m to an obstacle (for each metre too close), closer than 1.25 m (squared), away from where the lane was (squared), with the middle over
# a sidewalk, over a step, with a wheel on a curb, and too close to the lane beside (squared); and how much a bend costs. So a car would rather climb a curb with a wheel than touch a wall.
COSTS = {"touched": 60, "close": 12, "far": .3, "sidewalk": 15, "step": 60, "curb": 2, "lane": 80, "bend": 10}
WALL, HOME, FOUNDATION = 8, 12, .7       # as in ParisFacades

# Lanes led aside by hand: a place on the lane, how far to the right there (m), over how many metres to both sides, and how many of them all the way.
MOVED = {
    "Porte de Gentilly, the tip of an island": [((469.5, 4689.6), -2.6, 9.0, 1.0)],
    "Rue des Arbustes, trees": [((-2611.0, 2921.0), 2.8, 26.0, 13.0)],
    "Quai du Maréchal Joffre, Courbevoie: a pier of the railway bridge": [((-5040.5, -5215.6), 3.0, 14.0, 0.0), ((-5040.5, -5212.6), 2.6, 14.0, 0.0)],
    "Avenue de la Porte des Lilas, the end of a parapet": [((4603.1, -2526.0), 1.0, 14.0, 3.0)],
    "Rue du Père Talvas, the tip of an island": [((-5691.8, -5564.4), -1.7, 10.0, 1.0)],
    "Avenue des Canadiens, a drop beside a lane": [((8064.5, 4210.2), -0.5, 45.0, 32.0)],
    "Place de la Porte de Montreuil, the corner of the deck": [((5029.7, 130.3), 0.5, 14.0, 3.0)],
    "Avenue du Tremblay, the gap between the two decks of the road below": [((8719.6, 3235.5), -0.35, 12.0, 2.0)],
    "Avenue de la Porte du Pré-Saint-Gervais, the end of a curb": [((4114.2, -2753.0), 0.35, 14.0, 6.0)],
}
# Here the whole swing, including the turns at its ends, lies on the ground, with no deck above or below it.
ON_GROUND = {"Rue des Arbustes, trees"}
# Lanes that lead against something without a way around, or into the open, by a place on them.
GONE = {
    "a street below the end of a bridge, Porte de la Chapelle": ((1051.3, -5021.0), (1053.0, -5031.0)),
}
# Lanes that nobody turns into, by the place where they begin instead.
BEGIN = {
    "beside the expressway at the Pont de Saint-Cloud: a step along the lane": ((-5565.6, 2116.65),),
}
# Walls that nobody sees, by a box around them: x, height, z of two corners.
GHOSTS = {
    "a barrier of the road below, in the loop at the Porte des Lilas": ((4989.5, 59.3, -1377.0), (4989.9, 61.6, -1361.3)),
}


@functools.lru_cache(200)
def upright(out, i, j):
    """The triangles of a chunk that are steep and solid, and which of them belong to houses."""
    d = read(os.path.join(out, "chunk_%d_%d.bin" % (i, j)))
    t = [d["v"].reshape(-1, 3)[d["i"].reshape(-1, 3)[:d["ground"]]].astype(float), d["hit"].reshape(-1, 3, 3).astype(float)]
    w, h = d["walls"].reshape(-1, WALL).astype(float), d["homes"].reshape(-1, HOME).astype(float)
    if len(w):
        a, b, low = w[:, :3].copy(), w[:, 3:6].copy(), np.minimum(w[:, 1], w[:, 4]) - FOUNDATION
        up = np.zeros_like(a)
        up[:, 1] = np.maximum(h[w[:, 7].astype(int), 1] - low, 3.0)
        a[:, 1] = b[:, 1] = low
        t += [np.stack([a, b + up, b], axis=1), np.stack([a, a + up, b + up], axis=1)]
    house = np.repeat([False, True], [len(t[0]) + len(t[1]), 2 * len(w)])
    t = np.concatenate(t) + (i * CHUNK, 0, j * CHUNK)
    n = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0])
    size = np.linalg.norm(n, axis=1)
    high = size / np.maximum(np.hypot(*(np.roll(t, -1, axis=1) - t)[:, :, [0, 2]].transpose(2, 0, 1)).max(axis=1), 1e-6)       # on average: a curb down a steep street is none
    s = (abs(n[:, 1]) < .75 * size) & (np.ptp(t[:, :, 1], axis=1) > .2) & (high > .18)
    for a, b in GHOSTS.values():
        s &= ~((t > a) & (t < b)).all(axis=(1, 2))
    return t[s], house[s]


def sliced(t, p, q):
    """Where triangles (n × 3 places) cut the LEVELS above pieces of a way (from p to q): which of them, and both ends seen from above."""
    d = (q - p)[:, [0, 2]]
    u = np.clip(np.einsum("nkj,nj->nk", t[:, :, [0, 2]] - p[:, None, [0, 2]], d) / np.maximum((d ** 2).sum(axis=1), 1e-9)[:, None], 0, 1)
    over = t[:, :, 1] - p[:, 1, None] - (q - p)[:, 1, None] * u
    which, ends = [], []
    for level in LEVELS:
        r = over - level
        cut = (r > 0) != (r[:, [1, 2, 0]] > 0)                      # the sides of the triangle: two of them, or none
        k = np.flatnonzero(cut.any(axis=1))
        with np.errstate(divide="ignore", invalid="ignore"):
            at = t[k] + (t[k][:, [1, 2, 0]] - t[k]) * (r[k] / (r[k] - r[k][:, [1, 2, 0]]))[:, :, None]
        which.append(k)
        ends.append(at[cut[k]].reshape(-1, 2, 3)[:, :, [0, 2]])
    return np.concatenate(which), np.concatenate(ends)


def beside(out, ways, far, chunks=None):
    """What stands closer than `far` to some ways (number -> places): for each its number, both ends of the obstacle, how far it is, and whether it is a house."""
    numbers = list(ways)
    p, q = (np.concatenate([ways[w][k] for w in numbers]) for k in (slice(None, -1), slice(1, None)))
    of = np.repeat(numbers, [len(ways[w]) - 1 for w in numbers])
    line = shapely.linestrings(np.stack([p, q], axis=1)[:, :, [0, 2]])
    tree = shapely.STRtree(line)
    cell = lambda x, z: np.unique(np.floor((p[:, 0] + x) / CHUNK).astype(int) * 1000 + np.floor((p[:, 2] + z) / CHUNK).astype(int) + 500)
    here = sorted({n for x, z in itertools.product((-far - 1, far + 1), repeat=2) for n in cell(x, z).tolist()})
    here = [(n // 1000, n % 1000 - 500) for n in here]

    def look(at):
        if not os.path.exists(os.path.join(out, "chunk_%d_%d.bin" % (*at,))):
            return None
        t, house = upright(out, *at)
        k, s = tree.query(shapely.linestrings(np.concatenate([t, t[:, :1]], axis=1)[:, :, [0, 2]]), predicate="dwithin", distance=far)
        which, ends = sliced(t[k], p[s], q[s])
        k, s = k[which], s[which]
        gap = shapely.distance(line[s], shapely.linestrings(ends))
        ok = gap < far
        return of[s[ok]], ends[ok], gap[ok], house[k[ok]]

    with ThreadPoolExecutor(os.cpu_count()) as pool:
        found = [f for f in pool.map(look, here) if f is not None]
    return [np.concatenate(part) for part in zip(*found)]


def along(way):
    """How far each point of a way is from its start, seen from above."""
    return np.r_[0, np.cumsum(np.hypot(*np.diff(way[:, [0, 2]], axis=0).T))]


def right_of(way, s):
    """The direction to the right of a way at these places."""
    long = along(way)
    k = np.clip(np.searchsorted(long, s, side="right") - 1, 0, len(way) - 2)
    # Between the middles of its pieces the direction turns evenly, or a bend would tear the lane apart.
    d = np.diff(way[:, [0, 2]], axis=0) / np.maximum(np.diff(long), 1e-6)[:, None]
    middle = (long[1:] + long[:-1]) / 2
    e = np.column_stack([np.interp(s, middle, d[:, j]) for j in (0, 1)]) if len(d) > 1 else d[k]
    e /= np.maximum(np.hypot(*e.T), 1e-6)[:, None]
    return np.column_stack([-e[:, 1], e[:, 0]])


def measured(way, places):
    """Of places beside a way: how far along it, and how far to the right."""
    p, q = way[:-1, [0, 2]], way[1:, [0, 2]]
    d = q - p
    u = np.clip(((places[:, None] - p) * d).sum(axis=2) / np.maximum((d ** 2).sum(axis=1), 1e-9), 0, 1)
    off = places[:, None] - p - u[:, :, None] * d
    k = np.argmin((off ** 2).sum(axis=2), axis=1)
    i = np.arange(len(places))
    long = along(way)
    side = d[k, 0] * off[i, k, 1] - d[k, 1] * off[i, k, 0]
    return long[k] + u[i, k] * np.diff(long)[k], np.copysign(np.hypot(*off[i, k].T), side)


def closest(way, places):
    return shapely.distance(shapely.LineString(way[:, [0, 2]]), shapely.MultiPoint(places)) if len(places) else AROUND


class Lanes:
    """The network while it changes."""

    def __init__(self, net, out):
        self.net, self.ground = net, Ground(out)
        self.n = len(net.lanes)
        self.before = {}
        self.into, self.from_ = {}, {}
        for t, (a, b) in enumerate(zip(net.a, net.b)):
            self.from_.setdefault(a, []).append(t)
            self.into.setdefault(b, []).append(t)
        self.middle = np.array([q[len(q) // 2] for q in net.lanes])
        self.reach = np.array([np.hypot(*(q[:, [0, 2]] - m[[0, 2]]).T).max() for q, m in zip(net.lanes, self.middle)])

    def way(self, w):
        """Lanes first, then turns, numbered in one row."""
        return self.net.lanes[w] if w < self.n else self.net.turns[w - self.n]

    def at(self, place):
        """The lane nearest to a place, how far along it that is, and how far to its right."""
        q = np.array(place, float)
        l = min(np.flatnonzero(np.hypot(*(self.middle[:, [0, 2]] - q).T) < self.reach + 5), key=lambda l: shapely.distance(shapely.LineString(self.net.lanes[l][:, [0, 2]]), shapely.Point(q)))
        s, t = measured(self.net.lanes[l], q[None])
        return l, s[0], t[0]

    def put(self, w, places):
        self.before.setdefault(w, self.way(w))
        if w < self.n:
            self.net.lanes[w] = places
        else:
            self.net.turns[w - self.n] = places

    def ordinary(self):
        fast = np.array(self.net.fast) != 0
        a, b = np.array(self.net.a), np.array(self.net.b)
        return [*np.flatnonzero(~fast), *(np.flatnonzero(~(fast[a] | fast[b])) + self.n)]

    def shifted(self, way, s, off):
        """A way moved to the right by `off` at the places `s`, evenly in between."""
        long = along(way)
        k = np.flatnonzero(abs(off) > .01)
        if not len(k):
            return way
        at = np.unique(np.round(np.r_[long, np.arange(max(s[k[0]] - 1, 0), min(s[k[-1]] + 1, long[-1]), 1.0)], 3))
        at = at[np.r_[True, np.diff(at) > .15]]
        at[-1] = long[-1]
        o = np.interp(at, s, off, 0 if s[0] > 0 else None, 0 if s[-1] < long[-1] - .01 else None)
        p = np.column_stack([np.interp(at, long, way[:, k]) for k in range(3)])
        q = p.copy()
        q[:, [0, 2]] += right_of(way, at) * o[:, None]
        # On the ground the new place has a height of its own. A deck has none that we know: there the old one stays.
        old, new = self.ground.at(p[:, [0, 2]]), self.ground.at(q[:, [0, 2]])
        k = (abs(o) > .01) & (abs(old - p[:, 1]) < .3) & (abs(new - old) < .3)
        q[k, 1] += (new - old)[k]
        return q

    def beside(self, w, p, but=None):
        """The lanes near a way, and how close they may come to each place on it (at most as close as they are)."""
        m = p.mean(axis=0)
        some = []
        for l in np.flatnonzero(np.hypot(*(self.middle - m)[:, [0, 2]].T) < self.reach + np.hypot(*(p - m)[:, [0, 2]].T).max() + 2 * AROUND):
            q = self.net.lanes[l]
            if l not in (w, but) and abs(q[:, 1] - m[1]).min() < 2.5 and len(q) > 1:
                line = shapely.LineString(q[:, [0, 2]])
                was = shapely.distance(line, shapely.points(p[:, [0, 2]]))
                if was.min() < AROUND + APART:
                    some.append((line, np.minimum(was, APART) - .05))
        return some

    def aside(self, w, places, near=None, but=None, room=()):
        """The cheapest of all lines beside a way (COSTS), around the obstacles at these places or, with `near`, close to that place. but: a lane that will make room, room: lines to keep away from,
        instead of the lanes there are if it is None. Returns the way, and how close the obstacles are."""
        way = self.way(w)
        s, t = measured(way, places)
        long = along(way)
        here = s[abs(t) < TOUCHED] if near is None else measured(way, near)[0]
        first, last = max(here.min() - SWING, 0), min(here.max() + SWING, long[-1])
        at = np.linspace(first, last, max(int(np.ceil((last - first) / .5)), 4) + 1)
        step = at[1] - at[0]
        p = np.column_stack([np.interp(at, long, way[:, k]) for k in range(3)])
        side = right_of(way, at)
        off = np.linspace(1 - AROUND, AROUND - 1, 81)
        q = (p[:, None, [0, 2]] + side[:, None] * off[:, None]).reshape(-1, 2)
        gap = cKDTree(places).query(q)[0]
        cost = COSTS["touched"] * np.maximum(.9 - gap, 0) + COSTS["close"] * np.maximum(1.25 - gap, 0) ** 2 + COSTS["far"] * np.tile(off, len(at)) ** 2
        # The ground: whether the middle leaves the roadway, or the wheels climb a curb. The heights on a deck are not known.
        height, y = self.ground.at(q), np.repeat(p[:, 1], len(off))
        known = np.repeat(abs(self.ground.at(p[:, [0, 2]]) - p[:, 1]) < .4, len(off))
        up = abs(height - y) - .04 * abs(np.tile(off, len(at)))
        ground = COSTS["sidewalk"] * (up > CURB) + COSTS["step"] * ~(up < .35)
        for wheel in (-.75, .75):
            up = self.ground.at(q + np.repeat(side, len(off), axis=0) * wheel) - height
            ground = ground + COSTS["curb"] * (up > CURB) + COSTS["step"] * ~((up < .22) & (up > -.25))
        cost += np.where(known, ground, 0)
        if w < self.n and room is not None:
            for line, least in [*self.beside(w, p, but), *((line, np.full(len(p), APART)) for line in room)]:
                cost += COSTS["lane"] * np.maximum(np.repeat(least, len(off)) - shapely.distance(line, shapely.points(q)), 0) ** 2
        # The cheapest line from place to place, in steps of 5 cm.
        cost = step * cost.reshape(len(at), -1)
        fine = np.linspace(off[0], off[-1], 2 * len(off) - 1)
        cost = np.array([np.interp(fine, off, c) for c in cost])
        zero = len(fine) // 2
        fixed = np.full(len(fine), 1e6)
        fixed[zero] = 0
        most = 3 if w < self.n else 5
        bend = COSTS["bend"] * (np.arange(-most, most + 1) * (fine[1] - fine[0])) ** 2 / step
        sum_, back = cost[0] + (0 if first == 0 and w < self.n else fixed), []
        for c in cost[1:]:
            wide = np.pad(sum_, most, constant_values=1e9)
            all_ = np.array([wide[k:k + len(fine)] + bend[k] for k in range(2 * most + 1)])
            best = all_.argmin(axis=0)
            back.append(best - most)
            sum_ = all_[best, np.arange(len(fine))] + c
        k = np.argmin(sum_ + (0 if last == long[-1] and w < self.n else fixed))
        line = [k]
        for best in back[::-1]:
            line.append(line[-1] + best[line[-1]])
        o = gaussian_filter1d(fine[line[::-1]], 1 / step, mode="nearest")
        if w >= self.n or first > 0:
            o *= np.clip((at - first) / 1.5, 0, 1)
        if w >= self.n or last < long[-1]:
            o *= np.clip((last - at) / 1.5, 0, 1)
        q = self.shifted(way, at, o)
        return q, closest(q, places)

    def swap(self, w, places, find):
        """Two lanes side by side: the one next to an obstacle goes where it would if it were alone, the other makes room for it. find: the obstacles beside a lane. Returns whether it helped."""
        way = self.way(w)
        want, best = self.aside(w, places, room=None)
        line, bad = shapely.LineString(want[:, [0, 2]]), places[np.argmin(shapely.distance(shapely.LineString(way[:, [0, 2]]), shapely.points(places)))]
        for l in np.flatnonzero(np.hypot(*(self.middle[:, [0, 2]] - bad).T) < self.reach + 2 * APART):
            old = self.net.lanes[l]
            if l == w or self.net.fast[l] or shapely.distance(shapely.LineString(old[:, [0, 2]]), shapely.Point(bad)) > 2 * APART + 1 or abs(old[:, 1] - way[:, 1].mean()).min() > 2.5:
                continue
            others = find(l)
            q, now = self.aside(l, others, near=bad[None], but=w, room=[line])
            if now < min(closest(old, others), .95) - .02:
                continue
            self.net.lanes[l] = q
            mine, then = self.aside(w, places)
            self.net.lanes[l] = old
            if then > closest(way, places) + .05:
                self.follow(l, q)
                self.follow(w, mine)
                return True
        return False

    def follow(self, w, q):
        """Puts a way in its new place, and the turns at its ends with it."""
        way = self.way(w)
        self.put(w, q)
        if w >= self.n:
            return
        for turns, end in ((self.into.get(w, ()), 0), (self.from_.get(w, ()), -1)):
            d = q[end] - way[end]
            if np.hypot(*d[[0, 2]]) < .01:
                continue
            for t in turns:
                p = self.net.turns[t].copy()
                long = along(p)
                far = long[-1] - long if end == 0 else long           # from the lane that moved
                share = np.cos(np.clip(far / min(SWING, long[-1]), 0, 1) * np.pi / 2) ** 2
                self.put(self.n + t, p + d * share[:, None])

    def bend(self, start, d, end, e):
        """A turn laid on the ground, with the exact heights of its two ends."""
        unit = lambda v: v / np.hypot(*v)
        q = curve(start[[0, 2]], unit(d), end[[0, 2]], unit(e))
        bend = np.column_stack([q[:, 0], self.ground.at(q), q[:, 1]])
        bend[0], bend[-1] = start, end
        return bend

    def pont_neuf(self):
        """From Quai du Louvre the right lane ended 1.5 m beyond the way onto the bridge. Its turn doubled back on itself.
        Give the bend the last metres of the quay and the first metres of the short lane to the next junction."""
        l, s, off = self.at((-257.5, -452.0))
        turns = self.from_.get(l, ())
        right = [t for t in turns if self.net.kind[t] == RIGHT]
        lane = self.net.lanes[l]
        at = along(lane)
        if abs(off) > .6 or len(right) != 1 or at[-1] - s < 3:
            return
        t = right[0]
        m = self.net.b[t]
        onto = self.net.lanes[m]
        if len(self.into[m]) != 1 or np.hypot(*(onto[0, [0, 2]] - (-252.8, -449.5))) > 1:
            return
        p = np.array([np.interp(s, at, v) for v in lane.T])
        before = np.vstack([lane[at < s - .3], p])
        distances = along(onto)
        after = np.vstack([[np.interp(3.8, distances, v) for v in onto.T], onto[distances > 4.1]])
        if len(before) < 2 or len(after) < 2:
            return
        self.put(l, before)
        self.put(m, after)
        for u in turns:
            if u != t:              # Whoever goes straight on follows the same line as before.
                self.put(self.n + u, np.vstack([p, lane[(at > s + .3) & (at < at[-1])], self.net.turns[u]]))
        a, b = before[-2:, [0, 2]], after[:2, [0, 2]]
        self.put(self.n + t, self.bend(before[-1], a[1] - a[0], after[0], b[1] - b[0]))

    def maubeuge(self):
        """At Rue Choron the two short lanes on the way into Rue de Maubeuge crossed each other.
        The turn looped 12 m out into oncoming traffic. Fit one bend between the neighbouring junctions."""
        l, _, off = self.at((-231.0, -2533.3))
        turns = self.from_.get(l, ())
        if abs(off) > .5 or len(turns) != 1 or self.net.kind[turns[0]] != RIGHT:
            return
        t = turns[0]
        m = self.net.b[t]
        before, after = self.net.lanes[l], self.net.lanes[m]
        if len(self.into[m]) != 1 or np.hypot(*(after[-1, [0, 2]] - (-233.23, -2527.55))) > .5 or along(self.net.turns[t])[-1] < 15:
            return
        a, b = before[:2, [0, 2]], after[-2:, [0, 2]]
        bend = self.bend(before[0], a[1] - a[0], after[-1], b[1] - b[0])
        self.put(l, bend[:2])
        self.put(self.n + t, bend[1:-1])
        self.put(m, bend[-2:])

    def settle(self):
        """On a steep slope shifted() can keep the old height at one point and take the new one at the next. Lay the whole swing on the ground, also on a finished map."""
        for name in ON_GROUND:
            for place, far, over, _ in MOVED[name]:
                l, _, off = self.at(place)
                if abs(off + far) > .5:
                    continue
                turns = [*self.into.get(l, ()), *self.from_.get(l, ())]
                for w in [l, *(self.n + t for t in turns)]:
                    q = self.way(w).copy()
                    p = np.round(q[:, [0, 2]], 2)                         # where the points will lie in roads.bin
                    near = np.hypot(*(p - place).T) <= over
                    if near.any():
                        q[near, 1] = self.ground.at(p[near])
                        self.put(w, q)

    def changed(self):
        """The ways that lie elsewhere now."""
        return [w for w in self.before if len(self.before[w]) != len(self.way(w)) or abs(self.before[w] - self.way(w)).max() > .005]

    def agree(self, changed):
        """Who crosses whose way now, and who is parked in it. Returns how many pairs of turns are in each other's way or no longer, and how many parking spaces had to go."""
        net, pairs = self.net, 0
        at_node = {}
        for t in range(len(net.turns)):
            at_node.setdefault(net.arm[net.end[net.a[t]]], []).append(t)
        for turns in at_node.values():                                          # all of them: those of a map baked with the wrong distance (`clash`) too
            for t, u in itertools.combinations(turns, 2):
                if net.a[u] != net.a[t] and net.clash(t, u) != (u in net.against[t]):
                    pairs += 1
                    for one, other in ((t, u), (u, t)):
                        (net.against[one].remove if other in net.against[one] else net.against[one].append)(other)
        tree, full = cKDTree(net.spaces[:, [0, 2]]), set()
        for w in changed:
            q, was = self.way(w), self.before[w]
            near = sorted({k for some in tree.query_ball_point(q[:, [0, 2]], 6) for k in some if abs(net.spaces[k, 1] - q[:, 1].mean()) < 4})
            if near:
                p = shapely.points(net.spaces[near][:, [0, 2]])
                is_, was = (shapely.distance(p, shapely.LineString(x[:, [0, 2]])) for x in (q, was))
                full |= {near[k] for k in np.flatnonzero((is_ < PARKED) & (was >= PARKED))}
        keep = np.setdiff1d(np.arange(len(net.spaces)), list(full))
        net.spaces, net.ways = net.spaces[keep], net.ways[keep]
        return pairs, len(full)


def later(net, l, s):
    """Lets a lane begin `s` metres further on."""
    q, long = net.lanes[l], along(net.lanes[l])
    net.lanes[l] = np.concatenate([[[np.interp(s, long, q[:, k]) for k in range(3)]], q[long > s + .3]])


def houses(net, found):
    """Cuts lanes off at the houses they lead through. Returns the lanes that go, and those that begin somewhere else."""
    of, ends, gap, house = (f[(found[0] < len(net.lanes)) & (found[2] < .05)] for f in found)
    gone, begin = [], {}
    for l in np.unique(of[house]):
        s = measured(net.lanes[l], ends[house & (of == l)].reshape(-1, 2))[0]
        if along(net.lanes[l])[-1] - s.max() < SHORTEST:
            gone.append(l)
        else:
            begin[l] = s.max() + 2.0
    # A lane that nobody turns into may also begin behind anything else that stands at its start: it lay in a garden, or in a parapet.
    fed = set(net.b)
    for l in np.unique(of[~house]):
        if l not in fed and l not in gone and l not in begin:
            long = along(net.lanes[l])[-1]
            s = measured(net.lanes[l], ends[~house & (of == l)].reshape(-1, 2))[0]
            s = s[s < long / 2]
            if len(s) and long - s.max() > SHORTEST:
                begin[l] = s.max() + 1.5
    for l, s in begin.items():
        later(net, l, s)
    return gone, list(begin)


def without(net, lanes, turns):
    """Takes lanes and turns out of the network, and every lane that leads nowhere without them. Those behind them get other numbers."""
    lanes, turns = set(lanes), set(turns)
    led = set(net.a)
    while True:
        turns |= {t for t, (a, b) in enumerate(zip(net.a, net.b)) if a in lanes or b in lanes}
        lead = {a for t, a in enumerate(net.a) if t not in turns}
        more = led - lead - lanes
        if not more:
            break
        lanes |= more
    keep = [t for t in range(len(net.turns)) if t not in turns]
    number = {t: i for i, t in enumerate(keep)}
    net.turns = [net.turns[t] for t in keep]
    net.against = [[number[u] for u in net.against[t] if u in number] for t in keep]
    net.a, net.b, net.kind = ([v[t] for t in keep] for v in (net.a, net.b, net.kind))
    if lanes:
        net.without_lanes(sorted(lanes))
    return lanes


def ghosts(out, write, log):
    """Takes walls away that stop a car and that nobody sees."""
    for name, (a, b) in GHOSTS.items():
        i, j = (int(np.floor(a[k] / CHUNK)) for k in (0, 2))
        file = "chunk_%d_%d.bin" % (i, j)
        d = read(os.path.join(out, file), kinds=True)
        t = d["hit"][1].reshape(-1, 3, 3)
        q = t + (i * CHUNK, 0, j * CHUNK)
        inside = ((q > a) & (q < b)).all(axis=(1, 2))
        if inside.any():
            d["hit"] = "vector3", t[~inside]
            write(file, d)
            log("  %s: %d triangles taken away" % (name, inside.sum()))


def spread(ends):
    """Places on obstacles, a hand's breadth apart."""
    if not len(ends):
        return np.empty((0, 2))
    a, b = ends[:, 0], ends[:, 1]
    n = np.maximum(np.ceil(np.hypot(*(b - a).T) / .2), 1).astype(int)
    k = np.repeat(np.arange(len(a)), n + 1)
    u = np.concatenate([np.linspace(0, 1, m + 1) for m in n])
    q = np.round((a[k] + (b - a)[k] * u[:, None]) * 100).astype(np.int64) + (1 << 30)
    q = np.unique(q[:, 0] << 32 | q[:, 1])                          # as one number each: ten times as fast as np.unique with an axis
    return (np.column_stack([q >> 32, q & 0xffffffff]) - (1 << 30)) / 100


def make(out, write, log=print):
    """Changes the finished map in the folder `out`."""
    ghosts(out, write, log)
    net = Network(read(os.path.join(out, "roads.bin")))
    lanes = Lanes(net, out)
    lanes.pont_neuf()
    lanes.maubeuge()
    for name, some in MOVED.items():
        # Moved once, one lane can lie where the other one was, so all of them count: until 2026-12-31 it went on into the other one if this ran again.
        found = [lanes.at(place) for place, *_ in some]
        if all(abs(t) < min(.5, abs(far) / 2) for (_, _, t), (_, far, *_) in zip(found, some)):
            for (l, s, _), (_, far, over, all_) in zip(found, some):
                long = along(net.lanes[l])[-1]
                at = np.linspace(0, long, int(long / .5) + 2)
                lanes.follow(l, lanes.shifted(net.lanes[l], at, far * np.cos(np.clip((abs(at - s) - all_) / (over - all_), 0, 1) * np.pi / 2) ** 2))
        elif min(abs(t + far) for (_, _, t), (_, far, *_) in zip(found, some)) > .5:
            log("  %s: NO LANE at %.1f, %.1f" % (name, *some[0][0]))
    found = beside(out, {w: lanes.way(w) for w in lanes.ordinary() if len(lanes.way(w)) > 1}, TOUCHED)
    gone, begin = houses(net, found)
    gone += [l for places in GONE.values() for l, _, t in map(lanes.at, places) if abs(t) < .5 and l not in gone]
    for places in BEGIN.values():
        for l, s, t in map(lanes.at, places):
            if abs(t) < .5 and s > 1 and l not in net.b:
                later(net, l, s)
                begin.append(l)
    cut = {t for t, b in enumerate(net.b) if b in begin}
    lost = {*gone, *(t + lanes.n for t in cut), *(t + lanes.n for t in range(len(net.turns)) if net.a[t] in gone or net.b[t] in gone)}
    # Lanes first, then turns: those that something stood beside, and those that follow a lane. Then once more what is still too close, because the lane beside it may have made room.
    touched = set(found[0].tolist()) - lost
    close = {w: 0 for w in touched}
    for turn in range(2 * ROUNDS):
        some = [w for w in close if (w >= lanes.n) == (turn % 2 == 1)]
        if turn == 1:
            some = [w for w in touched | set(lanes.before) if w >= lanes.n and w not in lost]
        some = sorted(some, key=lambda w: (*(lanes.way(w)[0, [0, 2]] // 1000), w))
        if not some:
            continue
        of, ends, gap, _ = beside(out, {w: lanes.way(w) for w in some}, AROUND)
        for w in some:
            close.pop(w, None)
            if (of == w).any() and gap[of == w].min() < TOUCHED:
                places, way = spread(ends[of == w]), lanes.way(w)
                q, now = lanes.aside(w, places)
                if now > closest(way, places) + .05:
                    lanes.follow(w, q)
                if now < TOUCHED - .05 and w < lanes.n:
                    lanes.swap(w, places, lambda l: spread(beside(out, {l: lanes.way(l)}, AROUND)[1]))
                now = closest(lanes.way(w), places)
                if now < TOUCHED - .05:
                    x, z = places[np.argmin(shapely.distance(shapely.LineString(lanes.way(w)[:, [0, 2]]), shapely.points(places)))]
                    close[w] = now, x, z
    stuck = ["%.0f, %.0f (%.2f)" % (x, z, now) for now, x, z in close.values() if now < STUCK]
    lanes.settle()
    ramps = across.settle(net, out)
    changed = lanes.changed()
    pairs, full = lanes.agree(changed)
    if changed:
        log("  %d lanes and turns led around obstacles or laid back on the ground, %d parking spaces taken away" % (len(changed), full))
    if gone or begin:
        places = ["%.0f, %.0f" % (*net.lanes[l][0][[0, 2]],) for l in gone]
        away = without(net, gone, cut)
        log("  %d lanes begin behind a house, a wall or a step, %d are gone with those that led there (%s)" % (len(begin), len(away), "  ".join(places)))
    if stuck:
        log("  SOMETHING STANDS BESIDE A LANE without room to go around, near %s" % "  ".join(stuck))
    if pairs:
        log("  %d pairs of turns are in each other's way now, or no longer" % pairs)
    if changed or gone or begin or ramps or pairs:
        write("roads.bin", net.packed())


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    import bake
    make(bake.OUT, bake.write)
    bake.written()
