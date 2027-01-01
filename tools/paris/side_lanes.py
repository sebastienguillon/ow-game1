"""Lanes and whole streets that had been laid out, but that nobody could drive on (a change to assets/paris/roads.bin).

  python side_lanes.py    (four minutes; bake.py does it at the end of every bake, before circles.py, stops.py, merges.py, groups.py, lights.py and buses.py, which have to follow)

roads.py lets only the outermost lanes of a street turn left or right. That is right where the street goes on straight ahead, because cars side by side would cross each other's way. But where it
ends and one can only turn, the lanes in the middle had no way on, so without_dead_ends left them out, and then all those before them that led nowhere else: 34 km of painted lanes stood empty next
to others full of cars (Rue Scribe, Rue Auber, the Place de la République). A left turn leads into the left lane of a street only. If that was gone, whole streets lost their way out and went, too (Rue
Bargue, Rue Jean Goujon, Rue des Martyrs). Here they come back:
  * roads.py hands over the lanes it had to leave out (`lost`). On a map that comes without them, those beside another lane are found by their paint: a row of dashes with a lane on one of its sides only;
  * at every junction that such a lane leads to or comes from, the turns of its street are shared out again. Straight ahead every lane leads to its own. Where one can only turn, the lanes keep
    their order: the right one turns right, the left one turns left, and those between them go where there is a lane for them. Nobody crosses the way of the car beside, and
    where several lanes have to join fewer, each of these gets about as many cars;
  * where one-way streets lead around in a circle and the way out belongs to the lane beside, one more lane may take it (`reopen`);
  * a lane stays only if one gets there from the rest of the city and back again;
  * nobody parks in it.
It needs the map as it is before circles.py, which takes lanes away and adds its own.
"""
import collections
import concurrent.futures
import functools
import itertools
import os
import re
import sys

import numpy as np
import shapely
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from scipy.spatial import cKDTree

import circles
from circles import BACK as FURTHEST, CHUNK, CLEAR, LEFT, PAINT, RIGHT, STRAIGHT, thinned
from lights import CHOICE
from packed import read
from roads import ASIDE, TIGHT, curve, sharpest

BACK = 3                # ParisRoads.turn_kind
DASH = .12, 3.0         # The dashes between two lanes of one direction: how wide and how long (m). Those between two directions are wider.
EVERY = 8.0             # From one to the next (m).
ENOUGH = .5             # So much of a lane needs dashes beside it without a lane behind them.
BESIDE = .8, 3.7        # So far from its dashes a lane may lie (m): wide avenues have lanes of 6 m and more.
APART = 2.2             # No lane lies closer to another one (m).
PARKED = 2.0            # as in circles.py
CLOSE = .75             # No turn comes closer to a wall (m).
SHORT = .8              # A shorter lane (m) is left to the junction. roads.py leaves some of 1 m, and a street needs each of them to lead on.
STEP = .7               # A lane beside another one doesn't lie higher or lower than that by more (m), and no turn has a step like this: there is a wall, or the edge of a deck.
OFF = .25               # No more than this part of a turn leads over a sidewalk.
CURVES = 1.0, 1.3, .75, 1.65, .5                # Tried one after the other, as in roads.py.
FREE = 2                # ParisRoads.node_lights: the ring road
# Lanes that stay out, by a place on each (x, z in the game), because the traffic was worse with them (tests/flow.gd, eight runs each).
WORSE = [(-5470.5, 1518.6), (-5467.6, 1519.7)]          # The roundabout at the end of Rue Leblanc: both lead to its exit only, which has a single lane, and the queue closed the circle.
AT = 1.0                # So close to one of them they pass (m).
THIN = .03, .05         # A new lane leaves out the points that lie so close to a straight line, seen from above and in height (m).
GUTTER, LANE = (.283, .283, .29), (.317, .31, .3)       # Cobbles that belong to the roadway (bake.GROUND).


def dashes(path):
    """The dashes between lanes of one direction in a chunk: x, height, z, and the way they point (x, z)."""
    i, j = map(int, re.findall(r"-?\d+", os.path.basename(path)))
    d = read(path)
    t, u = d["i"].reshape(-1, 3), d["u"].reshape(-1, 2)
    paint = np.flatnonzero((u[t[:, 0]] == PAINT).all(axis=1) & (np.arange(len(t)) >= d["ground"])).reshape(-1, 2)
    q = d["v"].reshape(-1, 3)[np.column_stack([t[paint[:, 0]], t[paint[:, 1], 0]])].astype(float) + (i * CHUNK, 0, j * CHUNK)
    side = np.roll(q, -1, axis=1) - q
    long = np.hypot(side[..., 0], side[..., 2])
    k = np.flatnonzero((abs(long.min(axis=1) - DASH[0]) < .012) & (abs(long.max(axis=1) - DASH[1]) < .2))
    way = side[k, long[k].argmax(axis=1)][:, [0, 2]]
    return np.column_stack([q[k].mean(axis=1), way / np.maximum(np.hypot(*way.T), 1e-6)[:, None]])


class Ground(circles.Ground):
    """The finished chunks: what is roadway, and where walls stand."""

    def __init__(self, out):
        super().__init__(out)
        self.turns = {}                                         # those of lead()

    @functools.lru_cache(100)
    def chunk(self, i, j):
        path = os.path.join(self.out, "chunk_%d_%d.bin" % (i, j))
        if not os.path.exists(path):
            return None
        d = read(path)
        v, t, u, c = d["v"].reshape(-1, 3).astype(float) + (i * CHUNK, 0, j * CHUNK), d["i"].reshape(-1, 3)[:d["ground"]], d["u"].reshape(-1, 2), d["c"].reshape(-1, 4)[:, :3]
        first, p = t[:, 0], v[t]
        road = (u[first] == (PAINT[0], 1)).all(axis=1)
        for tint in (GUTTER, LANE):
            road |= (u[first] == (4, 0)).all(axis=1) & (abs(c[first] - tint).max(axis=1) < .006)
        walls = np.concatenate([p, d["hit"].reshape(-1, 3, 3).astype(float) + (i * CHUNK, 0, j * CHUNK)])
        n = np.cross(walls[:, 1] - walls[:, 0], walls[:, 2] - walls[:, 0])
        low, high = walls[..., 1].min(axis=1), walls[..., 1].max(axis=1)
        steep = (abs(n[:, 1]) < .5 * np.linalg.norm(n, axis=1)) & (high - low > .35)
        lines = shapely.linestrings(np.concatenate([walls[steep], walls[steep][:, :1]], axis=1)[..., [0, 2]])
        return shapely.STRtree(shapely.polygons(p[road][..., [0, 2]])), shapely.STRtree(lines), low[steep], high[steep]

    def around(self, q):
        """The chunks that a way touches."""
        low, high = np.floor((q.min(axis=0)[[0, -1]] - 2) / CHUNK).astype(int), np.floor((q.max(axis=0)[[0, -1]] + 2) / CHUNK).astype(int)
        return [c for i in range(low[0], high[0] + 1) for j in range(low[1], high[1] + 1) if (c := self.chunk(i, j))]

    def off_road(self, q):
        """The part of these places (x, z) that is no roadway."""
        on = np.zeros(len(q), bool)
        for road, *_ in self.around(q):
            on[road.query(shapely.points(q), predicate="intersects")[0]] = True
        return 1 - on.mean()

    def gap(self, q):
        """How close a way (x, y, z) comes to a wall that a car would hit, up to ASIDE."""
        line, best = shapely.LineString(q[:, [0, 2]]), ASIDE
        for _, walls, low, high in self.around(q):
            k = walls.query(line, predicate="dwithin", distance=ASIDE)
            if len(k):
                foot = shapely.get_coordinates(shapely.shortest_line(line, walls.geometries[k])).reshape(-1, 2, 2)
                y = q[np.argmin(np.hypot(*(q[None, :, [0, 2]] - foot[:, :1]).transpose(2, 0, 1)), axis=1), 1]
                hit = (low[k] < y + 1.4) & (high[k] > y + .3)
                if hit.any():
                    best = min(best, np.hypot(*(foot[hit, 0] - foot[hit, 1]).T).min())
        return best


def dense(q, every=1.0):
    """A line (x, y, z) with a point at least every metre, and how far along it they are."""
    d = np.r_[0, np.cumsum(np.hypot(*np.diff(q[:, [0, 2]], axis=0).T))]
    x = np.linspace(0, d[-1], max(int(np.ceil(d[-1] / every)), 1) + 1)
    return np.column_stack([np.interp(x, d, q[:, k]) for k in range(3)]), x


def along(q):
    """The way a line points at each of its places (x, z)."""
    d = np.gradient(q[:, [0, 2]], axis=0)
    return d / np.maximum(np.hypot(*d.T), 1e-6)[:, None]


def neighbours(paint, q, way, tree):
    """The nearest lanes to the left and to the right of every dash that lead the same way as it does, or straight against it: numbers of places q of the lanes, or -1."""
    beside, best = np.full((2, len(paint)), -1), np.full((2, len(paint)), BESIDE[1])
    for k, s in enumerate((1, -1)):
        left = np.column_stack([-paint[:, 4], paint[:, 3]]) * s
        for near in tree.query(paint[:, [0, 2]] + left * np.mean(BESIDE), k=12, distance_upper_bound=np.ptp(BESIDE) / 2 + .1)[1].T:
            ok = near < len(q)
            i = np.where(ok, near, 0)
            v = q[i] - paint[:, :3]
            off = v[:, 0] * left[:, 0] + v[:, 2] * left[:, 1]
            ok &= (abs((way[i] * paint[:, 3:]).sum(axis=1)) > .94) & (off > BESIDE[0]) & (off < best[k] - .1) & (abs(v[:, 1]) < 1.5)
            beside[k, ok], best[k, ok] = i[ok], off[ok]
    return beside


def find(net, height, paint, skip, log=print):
    """The painted lanes that are missing: [((the arm where it starts, the one where it ends, speed), places)]. skip: lanes that somebody else takes care of."""
    out = []
    lines = [dense(q) for q in net.lanes]
    for _ in range(3):                                          # The two in the middle of a street with four: one lies beside a lane that comes back itself.
        of = np.repeat(np.arange(len(lines)), [len(q) for q, _ in lines])
        q, way, t = np.concatenate([q for q, _ in lines]), np.concatenate([along(q) for q, _ in lines]), np.concatenate([x for _, x in lines])
        tree = cKDTree(q[:, [0, 2]])
        beside = neighbours(paint, q, way, tree)
        alone = collections.defaultdict(list)
        for a, b, d in zip(*beside, paint):
            i = max(a, b)
            if min(a, b) < 0 <= i:
                v = d[[0, 2]] - q[i, [0, 2]]
                alone[of[i], way[i, 0] * v[1] - way[i, 1] * v[0] > 0].append((t[i], abs(way[i, 0] * v[1] - way[i, 1] * v[0])))
        new = []
        for (l, right), some in sorted(alone.items()):
            if l < len(net.lanes) and (net.fast[l] or l in skip):
                continue
            p, x = lines[l]
            at, off = np.array(sorted(some)).T
            if len(at) * EVERY < ENOUGH * x[-1]:
                continue
            # As far from the dashes as the other one usually is: that one may swing aside for something on its own side.
            by = (np.interp(x, at, off) + np.median(off)) * (1 if right else -1)
            by = np.convolve(np.pad(by, 3, mode="edge"), np.ones(7) / 7, "valid")
            d = along(p)
            at = p[:, [0, 2]] + np.column_stack([-d[:, 1], d[:, 0]]) * by[:, None]
            own = np.array([height(*a) - height(*b) if abs(height(*b) - y) < .5 else 0 for a, b, y in zip(at, p[:, [0, 2]], p[:, 1])])
            if (abs(own) > STEP).any():
                continue
            new.append((l, np.column_stack([at[:, 0], p[:, 1] + own, at[:, 1]])))
        # The same lane may have been found from both sides.
        count = len(lines)
        for l, p in new:
            i = tree.query_ball_point(p[:, [0, 2]], APART)
            ends = min(2, (len(p) - 1) // 2)                    # There the lanes of a junction may come together.
            if any(abs(q[k, 1] - a[1]) < 1.5 for a, some in [*zip(p, i)][ends:len(p) - ends] for k in some):
                continue
            if any(np.median(shapely.distance(shapely.points(p[:, [0, 2]]), shapely.LineString(o[:, [0, 2]]))) < APART and abs(o[0, 1] - p[0, 1]) < 3 for _, o in out[len(out) - (len(lines) - count):]):
                continue
            out.append((l if l < len(net.lanes) else out[l - len(net.lanes)][0], p))
            lines.append(dense(p))
        if len(lines) == count:
            break
    return [((net.start[l], net.end[l], net.speed[l]), p) for l, p in between(net, out)]


def between(net, lost):
    """Those that have lanes that were there on both sides share out the room between these evenly: beside each other in a bend, two of them once lay across each other."""
    streets = collections.defaultdict(list)
    for i, (l, _) in enumerate(lost):
        streets[net.start[l], net.end[l]].append(i)
    old = collections.defaultdict(list)
    for l, key in enumerate(zip(net.start, net.end)):
        if key in streets:
            old[key].append(l)
    lost = list(lost)
    for key, new in streets.items():
        q = {**{l: net.lanes[l] for l in old[key]}, **{-1 - i: lost[i][1] for i in new}}
        middle = {k: dense(v)[0][[0, len(dense(v)[0]) // 2]] for k, v in q.items()}
        first = q[old[key][0]]
        p, d = dense(first)[0], along(dense(first)[0])
        m = len(p) // 2
        order = sorted(q, key=lambda k: (middle[k][1][[0, 2]] - p[m, [0, 2]]) @ (-d[m, 1], d[m, 0]), reverse=True)        # the right one first
        at = [i for i, k in enumerate(order) if k >= 0]
        for a, b in zip(at[:-1], at[1:]):
            for i in range(a + 1, b):
                x = np.linspace(0, 1, max(len(p), 3))
                sides = [np.column_stack([np.interp(x * w[-1], w, v[:, k]) for k in range(3)]) for v, w in (dense(q[order[a]]), dense(q[order[b]]))]
                lost[-1 - order[i]] = lost[-1 - order[i]][0], sides[0] + (sides[1] - sides[0]) * (i - a) / (b - a)
    return lost


class Junctions:
    """Which lanes come to every junction and lead away from it, in their order: the right one first."""

    def __init__(self, net):
        self.net = net
        self.into, self.out = collections.defaultdict(list), collections.defaultdict(list)
        for l in range(len(net.lanes)):
            self.into[net.end[l]].append(l)
            self.out[net.start[l]].append(l)
        for some, k in ((self.into, -1), (self.out, 0)):
            for lanes in some.values():
                if len(lanes) > 1:
                    p, d = self.at(lanes[0], k)
                    lanes.sort(key=lambda l: (self.at(l, k)[0] - p) @ (d[1], -d[0]))

    def at(self, l, k):
        """Where a lane starts (0) or ends (-1), and where it points there."""
        q = self.net.lanes[l][:, [0, 2]]
        d = q[1] - q[0] if k == 0 else q[-1] - q[-2]
        return q[k], d / np.hypot(*d)


def merged(loads, m):
    """Which of m lanes each of several lanes side by side joins, so that the fullest gets as few cars as possible. loads: how many cars come on each. They keep their order."""
    n = len(loads)
    if n <= m:
        return list(range(n))
    best = None
    for cuts in itertools.combinations(range(1, n), m - 1):
        parts = [0, *cuts, n]
        most = max(sum(loads[i:j]) for i, j in zip(parts, parts[1:]))
        if best is None or most < best[0] - 1e-6:
            best = most, parts
    return [k for k, (i, j) in enumerate(zip(best[1], best[1][1:])) for _ in range(i, j)]


def share_out(n, ways):
    """Which lanes of a street go where. n: how many arrive, ways: {arm: (kind, by how much one turns to the right, how many lanes lead away, how many take it now)}.
    [(lane, arm, lane there)], the right lane is 0."""
    ahead = [b for b, w in ways.items() if w[0] == STRAIGHT]
    out = []
    if ahead:
        main = min(ahead, key=lambda b: (-ways[b][3], abs(ways[b][1])))
        m = ways[main][2]
        aside = [(0, b, 0) if w[1] > ways[main][1] else (n - 1, b, w[2] - 1) for b, w in ways.items() if b != main]
        # Of the cars in the outer lanes some turn off.
        loads = [CHOICE[STRAIGHT] / (CHOICE[STRAIGHT] + sum(CHOICE[ways[b][0]] for i, b, _ in aside if i == k)) for k in range(n)]
        out += [(k, main, i) for k, first in enumerate(merged(loads, m)) for i in ([first] if k < n - 1 or m <= n else range(k, m))]
        return out + aside
    right, left = (sorted((b for b, w in ways.items() if (w[1] > 0) == s), key=lambda b: abs(ways[b][1])) for s in (True, False))
    out += [(0, b, 0) for b in right[1:]] + [(n - 1, b, ways[b][2] - 1) for b in left[1:]]
    # The lanes that go to the first street on the right, and to the first on the left, both from the outside inwards.
    some = [0] if right else [], [n - 1] if left else []
    for k in range(n):
        can = []
        if right and k > 0 and (k < n - 1 or not left):
            can.append((0, k, ways[right[0]][2]))
        if left and k < n - 1 and (k > 0 or not right):
            can.append((1, n - 1 - k, ways[left[0]][2]))
        fits = [w for w in can if w[1] < w[2]]
        # No lane left for it on either side: it goes where there is more room.
        for side, _, _ in fits or sorted(can, key=lambda w: -w[2])[:1]:
            some[side].append(k)
    for side, streets in enumerate((right, left)):
        if not streets:
            continue
        lanes, m = sorted(some[side], reverse=side == 1), ways[streets[0]][2]
        ways_of = [sum(k in s for s in some) + (len(right) - 1) * (k == 0 and bool(right)) + (len(left) - 1) * (k == n - 1 and bool(left)) for k in lanes]
        out += [(k, streets[0], i if side == 0 else m - 1 - i) for k, i in zip(lanes, merged([1 / w for w in ways_of], m))]
    return out


def lead(net, here, height, l, m):
    """The places of a turn from lane l to lane m, or None if a car can't drive there."""
    key = net.lanes[l][-12:].tobytes(), net.lanes[m][:12].tobytes()             # make() asks for the same one several times.
    if key not in height.turns:
        height.turns[key] = drawn(net, here, height, l, m)
    return height.turns[key]


def drawn(net, here, height, l, m):
    (p0, d), (p1, e), best = here.at(l, -1), here.at(m, 0), None
    for reach in CURVES:
        q = curve(p0, d, p1, e, reach)
        q3 = np.column_stack([q[:, 0], [height(x, z) for x, z in q], q[:, 1]])
        off, gap = height.off_road(q), height.gap(q3)
        if (abs(np.diff(q3[:, 1])) > .3 * np.hypot(*np.diff(q, axis=0).T) + STEP).any():
            continue
        if best is None or gap > best[0] and off < best[1] + .05:
            best = gap, off, q3
        if gap >= ASIDE:
            break
    if best is None or best[1] > OFF or best[0] < CLOSE or sharpest(np.concatenate([net.lanes[l][-12:], best[2], net.lanes[m][:12]])[:, [0, 2]]) > TIGHT:
        return None
    return best[2]


def connect(net, height, new, log=print):
    """Gives the new lanes (numbers) their turns, and shares out those of the streets around them."""
    here, new = Junctions(net), set(new)
    nodes = {net.arm[net.start[l]] for l in new}
    arms = {net.end[l] for l in new} | {a for a in here.into if net.arm[a] in nodes}
    now, leaving = collections.defaultdict(list), collections.defaultdict(list)
    for t, a in enumerate(net.a):
        now[net.end[a]].append(t)
    for b in here.out:
        leaving[net.arm[b]].append(b)
    gone, more, refused = set(), {}, 0                          # more: {(from, to): (kind, places)}
    for a in sorted(arms):
        lanes, old = here.into[a], now[a]
        if any(net.fast[net.a[t]] or net.fast[net.b[t]] for t in old) or net.lights[net.arm[a]] == FREE:
            continue                                            # Slip roads have heights of their own, from ring.py.
        d0 = here.at(lanes[0], -1)[1]
        turn = lambda b: circles.turned_by(d0, here.at(here.out[b][0], 0)[1])
        ways = {}
        for t in old:
            b = net.start[net.b[t]]
            if net.kind[t] != BACK:
                ways.setdefault(b, [net.kind[t], turn(b), len(here.out[b]), set()])[3].add(net.a[t])
        # Whoever comes from the right turns into the left lane of a street: where that was missing, nobody came from there.
        # And a street that comes back as a whole has no turns yet.
        for b in leaving[net.arm[a]]:
            if b not in ways and b != a and (new.intersection(here.out[b]) or not old) and abs(turn(b)) < FURTHEST:
                ways[b] = [STRAIGHT if abs(turn(b)) < circles.AHEAD else RIGHT if turn(b) > 0 else LEFT, turn(b), len(here.out[b]), set()]
        have, kept, begun = {(net.a[t], net.b[t]): t for t in old}, set(), set()
        for k, b, i in share_out(len(lanes), {b: (*w[:3], len(w[3])) for b, w in ways.items()}):
            l, m = lanes[k], here.out[b][i]
            if (l, m) in have:
                kept.add(have[l, m])
            elif (q := lead(net, here, height, l, m)) is not None:
                more[l, m] = ways[b][0], q
                begun.add((l, b))
            else:
                refused += 1
        # What the new order has no use for goes, if the lane has another way on and the street another way in.
        starts, ends = {l for l, _ in begun} | {net.a[t] for t in kept}, {b for _, b in begun} | {net.start[net.b[t]] for t in kept}
        gone |= {t for t in old if t not in kept and net.kind[t] != BACK and net.a[t] in starts and net.start[net.b[t]] in ends}
    # But not the only one into a lane that was there before.
    left = collections.Counter(net.b[t] for t in range(len(net.b)) if t not in gone) + collections.Counter(m for _, m in more)
    gone = {t for t in gone if left[net.b[t]]}
    # A lane that nobody gets to: whoever turns into the one beside it has the choice.
    into = collections.defaultdict(list)
    for n in nodes:
        for a in here.into:
            if net.arm[a] == n:
                for t in now[a]:
                    if t not in gone:
                        into[net.b[t]].append((net.a[t], net.kind[t]))
    for (l, m), (kind, _) in more.items():
        into[m].append((l, kind))
    chosen = 0
    for b in sorted({net.start[l] for l in new}):
        lanes = here.out[b]
        for i in sorted(range(len(lanes)), key=lambda i: min([abs(i - k) for k, m in enumerate(lanes) if into[m]], default=0)):
            fed = [k for k, m in enumerate(lanes) if into[m]]
            if lanes[i] not in new or into[lanes[i]] or not fed:
                continue
            k = min(fed, key=lambda k: abs(k - i))
            # Of the lanes of a street that turn in there, the one on this side: the others would cross its way.
            for l, kind in sorted(into[lanes[k]], key=lambda w: here.into[net.end[w[0]]].index(w[0]) * (1 if i < k else -1)):
                if kind != BACK and not net.fast[l] and (q := lead(net, here, height, l, lanes[i])) is not None:
                    more[l, lanes[i]] = kind, q
                    into[lanes[i]].append((l, kind))
                    chosen += 1
                    break
    # Where some of the old order had to stay, a new turn may still cross the way of the car beside.
    begin = collections.defaultdict(list)
    for a in sorted(arms):
        for t in now[a]:
            if t not in gone:
                begin[a].append((net.a[t], net.b[t], net.turns[t], False))
    for (l, m), (_, q) in more.items():
        begin[net.end[l]].append((l, m, q, True))
    crossed = 0
    for some in begin.values():
        lines = [shapely.LineString(w[2][:, [0, 2]]) for w in some]
        for i, (l, m, _, new_) in enumerate(some):
            if new_ and any(k != i and w[0] != l and w[1] != m and (not w[3] or (w[0], w[1]) in more) and lines[i].crosses(lines[k]) for k, w in enumerate(some)) \
                    and any(k != i and w[0] == l and (not w[3] or (w[0], w[1]) in more) for k, w in enumerate(some)):
                del more[l, m]
                crossed += 1
    replace(net, gone, [(*lm, *w) for lm, w in more.items()])
    log("  %d turns more, %d of them for a choice of lanes, %d fewer, %d refused, %d across the way of others" % (len(more), chosen, len(gone), refused, crossed))


def replace(net, gone, more):
    """Takes turns away (numbers) and adds others (from, to, kind, places)."""
    keep = [t for t in range(len(net.turns)) if t not in gone]
    number = {t: i for i, t in enumerate(keep)}
    net.turns = [net.turns[t] for t in keep]
    net.against = [[number[u] for u in net.against[t] if u in number] for t in keep]
    net.a, net.b, net.kind = ([v[t] for t in keep] for v in (net.a, net.b, net.kind))
    at = collections.defaultdict(list)
    nodes = {net.arm[net.end[a]] for a, *_ in more}
    for t, a in enumerate(net.a):
        if net.arm[net.end[a]] in nodes:
            at[net.arm[net.end[a]]].append(t)
    for a, b, kind, q in more:
        n, t = net.arm[net.end[a]], len(net.turns)
        net.a.append(a), net.b.append(b), net.kind.append(kind), net.turns.append(q), net.against.append([])
        for u in at[n]:
            c, d = net.a[u], net.b[u]
            if a == c:
                continue
            gap, clear = np.hypot(*(q[:, None, [0, 2]] - net.turns[u][None][..., [0, 2]]).transpose(2, 0, 1)), CLEAR
            if net.end[a] == net.end[c]:                        # side by side
                clear = min(clear, gap[0, 0] - .15)
            if net.start[b] == net.start[d]:
                clear = min(clear, gap[-1, -1] - .15)
            if b == d or gap.min() < clear:
                net.against[t].append(u)
                net.against[u].append(t)
        at[n].append(t)


def dropped(roads, log=print):
    """What roads.py found no way on for: [(the arm where a lane starts, the arm where it ends, speed, places (x, z) in the game)]. roads: what roads.build returns."""
    if "lost" not in roads:
        log("  THE STEP ROADS IS OLDER THAN side_lanes.py: whole streets without traffic stay empty until it runs again")
    return [(l["start"], l["end"], l["speed"], np.asarray(l["points"])[:, :2] * (1, -1) + (-652000, 6861800)) for l in roads.get("lost", ()) if not l["under"]]


def given_up(net, height, lost, log=print):
    """Those of the lanes in `lost` that are not there and have room, as entries like those of find()."""
    out, up = [], (1, 3, 1)                                                                 # one on a bridge is no neighbour
    tree = cKDTree(np.concatenate([dense(q)[0] for q in net.lanes]) * up)
    cells = collections.defaultdict(list)                                                   # places of those that were taken, in squares of 4 m
    for a, b, speed, q in sorted(lost, key=lambda w: -shapely.LineString(w[3]).length):
        if shapely.LineString(q).length < SHORT:
            continue
        p = dense(np.column_stack([q[:, 0], [height(x, z) for x, z in q], q[:, 1]]))[0]
        p[:, 1] = [height(x, z) for x, _, z in p]
        if height.off_road(p[:, [0, 2]]) > .1 or (abs(np.diff(p[:, 1])) > .3 + STEP).any():
            continue
        gap = tree.query(p * up)[0]
        for k, w in enumerate(p):
            i, j = (w[[0, 2]] // 4).astype(int)
            near = [o for x in (-1, 0, 1) for z in (-1, 0, 1) for o in cells.get((i + x, j + z), ())]
            if near:
                gap[k] = min(gap[k], np.linalg.norm((np.array(near) - w) * up, axis=1).min())
        if (gap < APART * .9).mean() > .1:
            continue
        for w in p:
            cells[tuple((w[[0, 2]] // 4).astype(int))].append(w)
        out.append(((a, b, speed), p))
    log("  %d of %d lanes that roads.py left out have room (%.1f km)" % (len(out), len(lost), sum(shapely.LineString(q[:, [0, 2]]).length for _, q in out) / 1000))
    return out


def reached(net, old, around, here=None, any_=False):
    """Which lanes one gets to from the rest of the city, and from which ones one gets back there. The new ones begin at the number `old`. around: the lanes of the circles of circles.py, which will lead to and from
    every lane there. At the edge of the map a street begins or ends without a junction. any_: count a street as such a one if any of its lanes that were there before does. In many streets nobody turns into some of
    the lanes: cars only appear there, out of sight."""
    count, start, end = len(net.lanes), np.array(net.start), np.array(net.end)
    here, pairs = here or Junctions(net), [*zip(net.a, net.b)]
    circle = {net.arm[end[l]]: l for l in around}
    pairs += [(circle[net.arm[a]], l) for a, lanes in here.out.items() if net.arm[a] in circle for l in lanes[:circles.EXITS]]
    graph = coo_matrix((np.ones(len(pairs)), np.array(pairs).T), (count, count)).tocsr()
    group = connected_components(graph, True, "strong")[1]
    home = group == np.bincount(group).argmax()
    out, into = np.diff(graph.indptr) > 0, np.bincount(graph.indices, minlength=count) > 0

    def spread(g, some, arm):
        new = np.flatnonzero(home | (np.isin(arm, arm[:old][~some[:old]]) & ~some if any_ else np.isin(arm, arm[:old]) & ~np.isin(arm, arm[some])))
        seen = np.zeros(count, bool)
        while len(new):
            seen[new] = True
            new = np.unique(g[new].indices)
            new = new[~seen[new]]
        return seen
    return spread(graph, into, start), spread(graph.T.tocsr(), out, end)


def reopen(net, height, old, around, before, log=print):
    """Where the lanes that come back are a trap, or nobody gets to them, one more lane may turn there although that is for the lane beside it: like `reconnected` in roads.py. Rue des Martyrs and Rue Yvonne Le Tac
    lead around in a circle, and the way out belonged to the other lane. The lanes `before` were there already and had traffic: they must not lose it. Those beside the new ones get a way in as well."""
    tried, count = set(), 0
    here = Junctions(net)
    beside = np.isin(net.start, net.start[old:]) & np.isin(net.end, net.end[old:])
    beside[:old] |= before
    leaving, arriving = collections.defaultdict(list), collections.defaultdict(list)
    for a, lanes in here.into.items():
        arriving[net.arm[a]].append(lanes)
    for a, lanes in here.out.items():
        leaving[net.arm[a]].append(lanes)
    while True:
        there, back = reached(net, old, around, here)
        ways, best = {}, {}                                     # ways: {street: the streets it leads to, with the kind of the turn}
        for a, b, kind in zip(net.a, net.b, net.kind):
            ways.setdefault(net.end[a], {}).setdefault(net.start[b], kind)
        lost = np.flatnonzero((there != back) & beside)
        if not len(lost):
            break
        number = {l: i for i, l in enumerate(lost)}
        pairs = np.array([(number[a], number[b]) for a, b in zip(net.a, net.b) if a in number and b in number], int).reshape(-1, 2)
        graph = coo_matrix((np.ones(len(pairs)), pairs.T), (len(lost), len(lost)))
        part = connected_components(graph, True, "strong")[1]
        onward = collections.defaultdict(set)                   # what lies behind each of these places, on the way out or on the way back to where one could come from
        for a, b in part[pairs]:
            if a != b:
                onward[a, True].add((b, True)), onward[b, False].add((a, False))
        for l in lost:
            out = there[l]                                      # one gets there, but not back
            others = leaving[net.arm[net.end[l]]] if out else arriving[net.arm[net.start[l]]]
            for lanes in others:
                for m in lanes:
                    a, b = (l, m) if out else (m, l)
                    if not (back[m] if out else there[m]) or (a, b) in tried or net.fast[m] or net.end[a] == net.start[b]:
                        continue
                    angle = circles.turned_by(here.at(a, -1)[1], here.at(b, 0)[1])
                    if abs(angle) >= FURTHEST or (net.lanes[a][-1] == net.lanes[b][0]).all():
                        continue
                    row, there_ = here.into[net.end[a]], here.out[net.start[b]]
                    # The right lane turns right into the right one, the left one left into the left one: how far is it from that?
                    i, j = row.index(a), there_.index(b)
                    off = i + j if angle > 0 else len(row) - 1 - i + len(there_) - 1 - j
                    known = net.start[b] in ways.get(net.end[a], {})
                    entry = (not known, off, abs(angle)), a, b, STRAIGHT if abs(angle) < circles.AHEAD else RIGHT if angle > 0 else LEFT
                    k = part[number[l]], bool(out)
                    if k not in best or entry < best[k]:
                        best[k] = entry
        more, chosen = [], set()
        for k in best:                                          # The last place where something can be done: whatever comes before it is helped as well.
            todo, seen = [k], {k}
            while todo:
                new_ = onward[todo.pop()] - seen
                seen |= new_
                todo += new_
            if len(seen & best.keys()) == 1:
                chosen.add(best[k])
        for _, a, b, kind in sorted(chosen):
            tried.add((a, b))
            if (q := lead(net, here, height, a, b)) is not None:
                more.append((a, b, kind, q))
        replace(net, set(), more)
        count += len(more)
        if not best:
            break
    log("  %d turns from or to a lane that should not take them, as the only way" % count)


def villette(net, height, log=print):
    """Southbound at the Porte de la Villette. The right lane can go straight as well as turn onto the slip road.
    Three junctions later it feeds the service road, whose second lane used to be reached only by a U-turn across the median.
    Identify the two missing connections by the ends of the lanes, since a bake renumbers them."""
    ends, starts = (np.array([q[i] for q in net.lanes])[:, [0, 2]] for i in (-1, 0))
    here, more = Junctions(net), []
    for before, after, kind in [((3052.6, -5094.8), (3061.3, -5080.7), STRAIGHT),
                                ((3101.3, -5006.3), (3078.9, -4973.7), RIGHT)]:
        d, e = np.hypot(*(ends - before).T), np.hypot(*(starts - after).T)
        a, b = d.argmin(), e.argmin()
        if max(d[a], e[b]) > 1.5 or net.arm[net.end[a]] != net.arm[net.start[b]]:
            log("  Porte de la Villette: NO MATCH for the way from %s to %s" % (before, after))
        elif b not in net.b:
            q = lead(net, here, height, a, b)
            if q is None:
                log("  Porte de la Villette: NO CLEAR WAY from %s to %s" % (before, after))
            else:
                more.append((a, b, kind, q))
    if more:
        replace(net, set(), more)
        log("  %d ways into the southbound lanes at the Porte de la Villette" % len(more))
    return len(more)


def painted(out):
    """The dashes of the whole map."""
    chunks = [os.path.join(out, f) for f in sorted(os.listdir(out)) if f.startswith("chunk_")]
    with concurrent.futures.ThreadPoolExecutor(min(os.cpu_count(), 8)) as pool:
        return np.concatenate(list(pool.map(dashes, chunks)))


def add(net, lost):
    """Appends lanes: entries like those of find()."""
    for (a, b, speed), q in lost:
        net.lanes.append(thinned(q, THIN))
        net.start.append(a), net.end.append(b), net.speed.append(speed), net.fast.append(0)


def make(out, write, log=print, lost=()):
    """Reads the finished map in the folder `out` and writes roads.bin again. lost: what dropped() returns."""
    r = read(os.path.join(out, "roads.bin"))
    height = Ground(out)
    round_ = {l for c in circles.CIRCLES.values() for l in circles.around(r, c["line"], c["curbs"])}
    net = circles.Network(r)
    before = np.logical_and(*reached(net, len(net.lanes), round_))
    used = {*net.start, *net.end}

    def ours(some):                                             # Not those of the large roundabouts, which are painted with four lanes in some places: circles.py lays out its own.
        on = lambda q: any(circles.Round(c["line"]).far(q[[0, -1]]).max() < c["curbs"][1] + circles.EDGE for c in circles.CIRCLES.values())
        return [w for w in some if not on(w[1])]
    lost = ours(given_up(net, height, lost, log))
    add(net, lost)
    lost += ours(find(net, height, painted(out), round_, log))
    worse = [any(shapely.LineString(q[:, [0, 2]]).distance(shapely.Point(p)) < AT for p in WORSE) for _, q in lost]
    lost = [w for w, bad in zip(lost, worse) if not bad]
    log("  %d lanes stay out, because the traffic was worse with them" % sum(worse))
    long = lambda some: sum(shapely.LineString(q[:, [0, 2]]).length for _, q in some) / 1000
    empty = lambda some: [w for w in some if w[0][0] not in used and w[0][1] not in used]             # in streets that have no lane at all
    log("  %d lanes without traffic (%.1f km), %d of them in streets that have no other (%.1f km)" % (len(lost), long(lost), len(empty(lost)), long(empty(lost))))
    while lost:
        net = circles.Network(r)
        old = len(net.lanes)
        add(net, lost)
        connect(net, height, list(range(old, len(net.lanes))), log)
        reopen(net, height, old, round_, before, log)
        good = np.logical_and(*reached(net, old, round_, any_=True))[old:]
        log("  %d of them lead somewhere" % good.sum())
        if good.all():
            break
        # The streets that lead nowhere go first: what was shared out to them may have been the only way on for a lane beside others.
        whole = np.array([a not in used and b not in used for (a, b, _), _ in lost])
        if (whole & ~good).any():
            good |= ~whole
        lost = [w for w, ok in zip(lost, good) if ok]
    if not lost:
        net = circles.Network(r)
        if villette(net, height, log):
            write("roads.bin", net.packed())
        return
    villette(net, height, log)
    there, back = reached(net, old, round_)
    log("  %d lanes that had traffic before are cut off; nobody turns into %d of the new ones, and cars only appear there" % ((before & ~(there & back)[:old]).sum(), (~there[old:]).sum()))
    driven = shapely.STRtree(shapely.linestrings([q[i:i + 2, [0, 2]] for q in net.lanes[old:] + [net.turns[t] for t in range(len(net.turns)) if net.a[t] >= old or net.b[t] >= old] for i in range(len(q) - 1)]))
    parked = np.unique(driven.query(shapely.points(net.spaces[:, [0, 2]]), predicate="dwithin", distance=PARKED)[0])
    net.spaces, net.ways = np.delete(net.spaces, parked, axis=0), np.delete(net.ways, parked, axis=0)
    log("  %d lanes come back (%.1f km), %d of them in streets that had none (%.1f km), %d turns instead of %d, %d parking spaces in the roadway taken away"
        % (len(lost), long(lost), len(empty(lost)), long(empty(lost)), len(net.turns), len(r["turn_from"]), len(parked)))
    write("roads.bin", net.packed())


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    import bake
    # What the last bake on this computer left behind, if this is still its map.
    made = bake.load("roads") if os.path.exists(bake.path_of("roads")) else {"arms": ()}
    same = len(made["arms"]) == len(read(os.path.join(bake.OUT, "roads.bin"))["arm_node"])
    make(bake.OUT, bake.write, lost=dropped(made) if same else ())
    bake.written()
