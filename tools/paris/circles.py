"""Large roundabouts with several lanes (a change to assets/paris/roads.bin, map.bin and the chunks there): the Place de l'Étoile and those in CIRCLES.

  python circles.py       (30 s; bake.py does it at the end of every bake, after side_lanes.py and before stops.py, merges.py, groups.py, lights.py and buses.py, which have to follow)

roads.py lays out and paints up to four lanes around such a place. But its streets lead into the outer lane only and out of it, so each of the others went around in a circle that nothing
is connected with, and was left out as an island. A single lane was left for twelve avenues. It also looks for curbs no more than 14 m away, and parked cars in the middle of a wider
roadway. Here such a place gets its lanes from its own shape:
  * lanes one beside the other, from the one there was towards the middle, where roads.py has painted them all along;
  * at every avenue a junction from before the first car leaves until the last one has come in. Whoever goes on stays in their lane;
  * the two outer lanes lead out, each to a lane of its own, and who drives too far inside for that changes over at the junctions;
  * the lanes of an avenue lead to the lanes of the circle in the same order, the right one to the outer one;
  * cars park along the curbs only, where nobody drives;
  * nobody walks across, so the stripes, stop lines and lights that roads.py put there go (repaint, unlit).
The Rond-Point des Champs-Élysées is no roundabout in spite of its name: the avenue leads straight across it. Its six junctions, with pieces of a lane 2 to 7 m long in between, become one (CROSSINGS).
A finished map stays as it is.
"""
import collections
import os
import sys

import numpy as np
import shapely

import extent
from packed import read

# line: the middle (x, z in the game), or both ends of the line that an oval lies around. curbs: how far from it the roadway begins and ends. apart: from lane to lane (m), as roads.lane_line
# has painted them. bends: how closely the lanes follow the one there was (waves around the circle). free: nobody on the circle waits at a light (lights.py), and nobody crosses it on foot.
# aside: places the lanes swing around: x, z, how far each lane moves outwards there, the outer one first, and over how many metres to both sides.
CIRCLES = {
    "Place de l'Étoile": dict(line=((-3707.0, -2180.6),), curbs=(46.0, 82.0), lanes=3, free=True),
    "Place de la Concorde": dict(line=((-1775.7, -1299.5), (-1828.6, -1188.4)), curbs=(17.5, 55.5), lanes=3, bends=6, free=True,
        aside=((-1758.0, -1250.5, (1.7, 1.7, -2.0), 30), (-1822.5, -1295.0, (1.9, 1.9, -.5), 30))),                                       # two refuges
    "Place de la Nation": dict(line=((3668.5, 703.9),), curbs=(60.0, 74.0), lanes=3, apart=3.3, free=True),
    "Porte Maillot": dict(line=((-4639.0, -2644.0),), curbs=(77.0, 93.0), lanes=3, apart=3.25, free=True),
    # The ends of parapets and railings of slip roads (ring_edges.py), and between the second and the third the ground falls off inside, beside the ring road's cutting.
    "Porte de Montreuil": dict(line=((4987.8, 82.8),), curbs=(51.5, 75.0), lanes=3, free=True,
        aside=((5026.9, 30.9, (-1.5, -1.5, -1.5), 28), (5041.7, 119.1, (-2.2, -1.3, -.1), 20), (5028.7, 133.3, (.6, 1.5, 2.5), 20), (4984.4, 147.7, (-1.3, -1.3, -1.3), 28), (4964.5, 22.1, (-2.2, -1.8, -1.4), 32))),
    # The tip of a sidewalk, and a railing.
    "Porte Dauphine": dict(line=((-5187.3, -1956.1),), curbs=(51.5, 69.0), lanes=3, apart=3.1, free=True, aside=((-5142.0, -1997.0, (-1.3, -1.3, -1.3), 32), (-5195.2, -2020.6, (-1.7, -1.7, -1.7), 36))),
    "Place du Maréchal Juin": dict(line=((-3530.8, -3420.6),), curbs=(39.5, 56.0), lanes=3, free=True),
}
# Places that count as one junction: middle, how far away its junctions may lie, and how far from it there are no dashes between lanes (m).
CROSSINGS = {"Rond-Point des Champs-Élysées": dict(middle=(-2606.4, -1638.6), reach=30.0, clear=24.0)}
EXITS = 2               # So many lanes lead out.
MARGIN = 9.8            # How long before an exit cars leave the circle, and after an entrance they are on it (m)...
SHORTEST = 7.3          # ...unless less than this is left of the lane between two junctions: a car has to fit there.
EDGE = 3.0              # The lanes of an avenue end so far outside the outer curb (m)...
ROOM = 9.0              # ...and at least so far from the outer lane, or cars could not turn into it.
CURB = 2.5              # Who parks along a curb is no further from it (m).
PARKED = 2.0            # No car is parked closer to a lane or a turn (m, from middle to middle).
CLEAR = 2.35            # as in roads.py
STRAIGHT, RIGHT, LEFT = range(3)                # ParisRoads.turn_kind
AHEAD = np.radians(60)  # Whoever turns by less than this goes straight on...
BACK = np.radians(122)  # ...and nobody turns by more than this: such a way leads over the corner of the sidewalk.
BESIDE = 1.1            # No wall is closer to the middle of a lane (m).
CHUNK = 200             # as in bake.py, like the next one
PAINT = 6, 9            # ASPHALT, MARKING
VECTORS = {"node": "vector3", "arm_a": "vector3", "arm_b": "vector3", "walk": "vector2"}


def curve(p0, d0, p1, d1):
    """A smooth way from one lane to the next, as in roads.py."""
    far = np.hypot(*(p1 - p0))
    cross = d0[0] * d1[1] - d0[1] * d1[0]
    h0 = h1 = far * .4
    if abs(cross) > .2:
        w = p1 - p0
        u, v = (w[0] * d1[1] - w[1] * d1[0]) / cross, (w[0] * d0[1] - w[1] * d0[0]) / cross
        if 0 < u < far * 1.5 and 0 < -v < far * 1.5:
            h0, h1 = u * .62, -v * .62
    t = np.linspace(0, 1, max(int(far / 1.6), 6) + 1)[:, None]
    a, b = p0 + d0 * h0, p1 - d1 * h1
    return p0 * (1 - t) ** 3 + 3 * a * t * (1 - t) ** 2 + 3 * b * t ** 2 * (1 - t) + p1 * t ** 3


class Round:
    """Everything that is as far from a line: a circle, or an oval. Places on it are told by an angle that grows clockwise as seen from above, and by how far they are from the line.
    On the straight sides the angle grows by 1 for every `size` metres."""

    def __init__(self, line, size=1.0):
        self.a, self.b = np.array(line[0], float), np.array(line[-1], float)
        v = self.b - self.a
        self.long, self.size = np.hypot(*v), size
        self.way = v / self.long if self.long else np.array([1.0, 0.0])
        self.side = np.array([-self.way[1], self.way[0]])
        self.flat = self.long / size
        self.whole = 2 * np.pi + 2 * self.flat

    def far(self, q):
        return self.of(q)[1]

    def of(self, q):
        """The angles of places, and how far out they are."""
        q = np.asarray(q)[..., [0, -1]]
        t, y = (q - self.a) @ self.way, (q - self.a) @ self.side
        x = np.where(t > self.long, t - self.long, np.where(t < 0, t, 0))
        bow = np.arctan2(y, x)
        u = np.where(t > self.long, bow + np.pi / 2, np.where(t < 0, (bow - np.pi / 2) % (2 * np.pi) + np.pi + self.flat,
            np.where(y > 0, np.pi + (self.long - t) / self.size, 2 * np.pi + self.flat + t / self.size)))
        return u, np.hypot(x, y)

    def at(self, u, far):
        u = np.atleast_1d(u) % self.whole
        end, first, second = u < np.pi, u < np.pi + self.flat, u < 2 * np.pi + self.flat
        bow = np.where(end, u - np.pi / 2, np.where(first, np.pi / 2, np.where(second, u - self.flat - np.pi / 2, -np.pi / 2)))
        t = np.where(end, self.long, np.where(first, self.long - (u - np.pi) * self.size, np.where(second, 0, (u - 2 * np.pi - self.flat) * self.size)))
        return self.a + t[:, None] * self.way + far[:, None] * (np.cos(bow)[:, None] * self.way + np.sin(bow)[:, None] * self.side)

    def turned(self, x, y):
        """By how much angle x is ahead of y."""
        return (x - y + self.whole / 2) % self.whole - self.whole / 2


class Ground:
    """The height to stand on, as ParisMap.ground_height() has it."""

    def __init__(self, out):
        self.out, self.sheets = out, {}

    def __call__(self, x, z):
        w, h = extent.SHEET
        u, v = (x - extent.AREA[0] + 652000) * 2 - .5, (z - 6861800 + extent.AREA[3]) * 2 - .5
        i, j = int(u) // (w * 2), int(v) // (h * 2)
        if (i, j) not in self.sheets:
            self.sheets[i, j] = np.frombuffer(read(os.path.join(self.out, "ground_%d_%d.bin" % (i, j)))["ground"], "<i2").reshape(h * 2 + 1, w * 2 + 1)
        g = self.sheets[i, j]
        u, v = u - i * w * 2, v - j * h * 2
        a, b = int(u), int(v)
        u, v = u - a, v - b
        return ((g[b, a] * (1 - u) + g[b, a + 1] * u) * (1 - v) + (g[b + 1, a] * (1 - u) + g[b + 1, a + 1] * u) * v) * .01


def thinned(q, within):
    """The points of a way (x, height, z) that it needs: straight from one to the next, it passes the others within so many metres seen from above and in height. Seen from above alone, a lane went through the top of a rise and hung over dips."""
    keep, todo = {0, len(q) - 1}, [(0, len(q) - 1)]
    while todo:
        i, j = todo.pop()
        if j - i < 2:
            continue
        way, off = q[j] - q[i], q[i + 1:j] - q[i]
        t = np.clip(off[:, [0, 2]] @ way[[0, 2]] / max(way[[0, 2]] @ way[[0, 2]], 1e-9), 0, 1)
        off = abs(off - t[:, None] * way)
        worst = np.maximum(np.hypot(off[:, 0], off[:, 2]) / within[0], off[:, 1] / within[1])
        if worst.max() > 1:
            k = i + 1 + int(worst.argmax())
            keep.add(k)
            todo += [(i, k), (k, j)]
    return q[sorted(keep)]


class Network:
    """Lanes and turns of roads.bin as lists that can grow."""

    def __init__(self, r):
        cut = lambda points, at: [q.astype(float) for q in np.split(r[points].reshape(-1, 3), r[at][1:-1])]
        self.r = r
        self.lanes, self.turns = cut("lane_points", "lane_at"), cut("turn_points", "turn_at")
        self.against = [list(a) for a in np.split(r["against"], r["against_at"][1:-1])]
        self.start, self.end, self.speed, self.fast = (list(r[k]) for k in ("lane_from", "lane_to", "lane_speed", "lane_fast"))
        self.a, self.b, self.kind = (list(r[k]) for k in ("turn_from", "turn_to", "turn_kind"))
        self.node, self.arm = r["node"].reshape(-1, 3).copy(), r["arm_node"].copy()
        self.lights = r["node_lights"].copy()
        self.spaces, self.ways = r["spaces"].reshape(-1, 3), r["space_ways"].reshape(-1, 2)

    def lead(self, ways, solid):
        """Adds the ways through a junction: (from lane, to lane, kind, places)."""
        base = len(self.turns)
        for a, b, kind, q in ways:
            self.a.append(a), self.b.append(b), self.kind.append(kind), self.turns.append(solid(q)), self.against.append([])
        for i in range(base, len(self.turns)):
            for j in range(base, i):
                if self.a[i] != self.a[j] and self.clash(i, j):
                    self.against[i].append(j)
                    self.against[j].append(i)

    def clash(self, i, j):
        """Whether two cars on these turns, from different lanes, would touch: the rule of roads.py. Seen from above: given x, height and z, np.hypot takes the third for the place where its result goes, and says nothing."""
        q, p = (self.turns[t][:, [0, 2]] for t in (i, j))
        gap, clear = np.hypot(*(q[:, None] - p[None]).transpose(2, 0, 1)), CLEAR
        if self.end[self.a[i]] == self.end[self.a[j]]:              # side by side
            clear = min(clear, gap[0, 0] - .15)
        if self.start[self.b[i]] == self.start[self.b[j]]:
            clear = min(clear, gap[-1, -1] - .15)
        return self.b[i] == self.b[j] or gap.min() < clear

    def without_turns(self, nodes):
        """Takes away all ways through these junctions."""
        keep = [t for t in range(len(self.turns)) if self.arm[self.end[self.a[t]]] not in nodes]
        number = {t: i for i, t in enumerate(keep)}
        self.turns = [self.turns[t] for t in keep]
        self.against = [[number[u] for u in self.against[t]] for t in keep]
        self.a, self.b, self.kind = ([v[t] for t in keep] for v in (self.a, self.b, self.kind))

    def without_lanes(self, lanes):
        """Takes away lanes that no turn uses. Those behind them get other numbers."""
        keep = np.setdiff1d(np.arange(len(self.lanes)), lanes)
        number = np.full(len(self.lanes), -1)
        number[keep] = np.arange(len(keep))
        self.lanes, self.start, self.end, self.speed, self.fast = ([v[l] for l in keep] for v in (self.lanes, self.start, self.end, self.speed, self.fast))
        self.a, self.b = ([int(number[l]) for l in v] for v in (self.a, self.b))
        assert min(self.a + self.b) >= 0

    def packed(self):
        at = lambda items: ("int", np.r_[0, np.cumsum([len(i) for i in items])])
        whole = {k: v if isinstance(v, bytes) else (VECTORS.get(k, "int"), v) for k, v in self.r.items()}
        whole.update(node=("vector3", self.node), node_lights=("int", self.lights), arm_node=("int", self.arm), lane_at=at(self.lanes), lane_points=("vector3", np.round(np.concatenate(self.lanes), 2)), lane_from=("int", self.start), lane_to=("int", self.end),
            lane_speed=("float", self.speed), lane_fast=bytes(self.fast), turn_at=at(self.turns), turn_points=("vector3", np.round(np.concatenate(self.turns), 2)),
            turn_from=("int", self.a), turn_to=("int", self.b), turn_kind=("int", self.kind), against_at=at(self.against),
            against=("int", np.concatenate([np.array(a, int) for a in self.against])), spaces=("vector3", self.spaces), space_ways=("vector2", self.ways))
        return whole


def around(r, line, curbs):
    """The lanes that lead around a circle, from junction to junction."""
    points, at = r["lane_points"].reshape(-1, 3), r["lane_at"]
    shape = Round(line, sum(curbs) / 2)
    u, far = shape.of(points)
    first, last = at[:-1], at[1:] - 1
    inside = (np.minimum.reduceat(far, first) > curbs[0]) & (np.maximum.reduceat(far, first) < curbs[1])
    long = np.hypot(*(points[last] - points[first])[:, [0, 2]].T)
    return np.flatnonzero(inside & (abs(far[first] - far[last]) < 6) & (shape.turned(u[first], u[last]) * shape.size > .7 * long))


def entrances(r):
    """The junctions of the circles where nobody waits, in the finished map -> their streets that belong to the circle."""
    out = collections.defaultdict(set)
    for c in CIRCLES.values():
        if c.get("free"):
            for l in around(r, c["line"], c["curbs"]):
                for arm in (r["lane_from"][l], r["lane_to"][l]):
                    out[r["arm_node"][arm]].add(arm)
    return out


def build(net, height, name, line, curbs, lanes, apart=3.6, bends=3, free=False, aside=(), log=print):
    """Gives one circle its lanes. height: Ground."""
    ring = around(net.r, line, curbs)
    ends, starts = {net.arm[net.end[l]]: l for l in ring}, {net.arm[net.start[l]]: l for l in ring}
    if len(ring) == lanes * len(ends) and lanes > 1:
        log("  %s has its lanes already" % name)
        return False
    if len(ring) < 3 or not len(ring) == len(ends) == len(starts) or set(ends) != set(starts):
        raise RuntimeError("%s: %d lanes at %d junctions do not make a circle" % (name, len(ring), len(ends)))
    # A smooth line through the lane there is: how far out it is at every angle. Cars go around with falling angles.
    q = np.concatenate([net.lanes[l] for l in ring])
    size = float(np.median(Round(line).far(q)))
    shape = Round(line, size)
    angle, radius, turned = lambda q: shape.of(q)[0], shape.far, shape.turned
    waves = lambda a: np.column_stack([np.ones_like(a)] + [f(k * a * 2 * np.pi / shape.whole) for k in range(1, bends + 1) for f in (np.cos, np.sin)])
    fit = np.linalg.lstsq(waves(angle(q)), radius(q), rcond=None)[0]

    def on(a, k):
        """The places at angles a in lane k, which may lie between two lanes."""
        a = np.atleast_1d(a)
        far = waves(a) @ fit - apart * k
        for x, z, by, over in aside:
            near = np.clip(turned(a, angle(np.array([x, z]))) * size / over, -1, 1)
            far = far + np.interp(k, range(lanes), by) * np.cos(near * np.pi / 2) ** 2
        return shape.at(a, far)

    def ahead(a, k):
        d = (on(a - .002, k) - on(a + .002, k))[0]
        return d / np.hypot(*d)
    solid = lambda q: np.column_stack([q[:, 0], [height(x, z) for x, z in q], q[:, 1]])
    # The avenues. Their lanes end at the edge of the circle: some of them led right into it.
    come, go = collections.defaultdict(list), collections.defaultdict(list)
    for l in np.setdiff1d(np.arange(len(net.lanes)), ring):
        for n, some, back in ((net.arm[net.end[l]], come, -1), (net.arm[net.start[l]], go, 1)):
            if n not in ends:
                continue
            q = net.lanes[l][::back]
            far = radius(q)
            edge = max(curbs[1] + EDGE, (waves(np.atleast_1d(angle(q[0]))) @ fit)[0] + ROOM)
            if far[0] < edge:
                k = int(np.argmax(far > edge))
                if k == 0:
                    raise RuntimeError("%s: a lane ends on the circle, at %.0f, %.0f" % (name, *q[0][[0, 2]]))
                q = np.concatenate([[q[k - 1] + (q[k] - q[k - 1]) * (edge - far[k - 1]) / (far[k] - far[k - 1])], q[k:]])
                net.lanes[l] = q[::back]
            d = (q[0] - q[min(2, len(q) - 1)])[[0, 2]]
            some[n].append((float(angle(q[0])), l, q[0][[0, 2]], d / np.hypot(*d)))            # d: towards the circle
    # From where to where every junction reaches.
    nodes = sorted(ends, key=lambda n: -angle(net.node[n]))
    following = dict(zip(nodes, nodes[1:] + nodes[:1]))
    margin, few = MARGIN / size, 2.4 / size
    zone = {}
    for n in nodes:
        m = angle(net.node[n])
        here = [turned(x[0], m) for x in come[n] + go[n]] or [0.0]
        zone[n] = [m + max(here) + (margin if go[n] else few), m + min(here) - (margin if come[n] else few)]
        go[n].sort(key=lambda x: -turned(x[0], m))                  # the right lane first
        come[n].sort(key=lambda x: turned(x[0], m))
    for a, b in following.items():
        if starts[a] != ends[b]:
            raise RuntimeError("%s: the lane from junction %d does not lead to %d" % (name, a, b))
        short = SHORTEST / size - turned(zone[a][1], zone[b][0])
        if short > 0:
            zone[a][1] += short / 2
            zone[b][0] -= short / 2
    # The lanes between them...
    lane = {}
    for a, b in following.items():
        l, first = starts[a], zone[a][1]
        x = np.linspace(first, first - turned(first, zone[b][0]), max(int(turned(first, zone[b][0]) * curbs[1] / 4), 2) + 1)
        for k in range(lanes):
            if k == 0:
                net.lanes[l] = solid(on(x, 0))
            else:
                net.lanes.append(solid(on(x, k)))
                for v in (net.start, net.end, net.speed, net.fast):
                    v.append(v[l])
            lane[a, "out", k] = lane[b, "in", k] = l if k == 0 else len(net.lanes) - 1
    # ...and the ways through.
    net.without_turns(ends)
    made = []
    for n in nodes:
        first, last = zone[n][0], zone[n][0] - turned(*zone[n])
        x = np.linspace(first, last, max(int((first - last) * curbs[1] / 2), 6) + 1)
        u = np.linspace(0, 1, len(x))
        after = following[n]
        while not (come[after] or go[after]):                                      # a joint without a street, where nobody changes over
            after = following[after]
        leads = min(EXITS, lanes, len(go[after]) or EXITS)                         # so many lanes lead out at the next junction
        ways = [(lane[n, "in", k], lane[n, "out", k], STRAIGHT, on(x, k)) for k in range(lanes)]
        if come[n] or go[n]:                                                       # elsewhere nobody has to wait for anybody
            ways += [(lane[n, "in", k], lane[n, "out", k - 1], RIGHT, on(x, k - u * u * (3 - 2 * u))) for k in range(leads, lanes)]
        for k, (_, l, p, d) in enumerate(go[n][:min(EXITS, lanes)]):
            ways.append((lane[n, "in", k], l, RIGHT, curve(on(first, k)[0], ahead(first, k), p, -d)))
        for k, (_, l, p, d) in enumerate(come[n]):
            k = min(k, lanes - 1)
            ways.append((l, lane[n, "out", k], RIGHT, curve(p, d, on(last, k)[0], ahead(last, k))))
        net.lead(ways, solid)
        made += [q for *_, q in ways]
    # Cars parked in the roadway, or where somebody drives now.
    far = radius(net.spaces)
    here = np.flatnonzero((far > curbs[0] - 1) & (far < curbs[1] + 25))
    driven = shapely.MultiLineString(made + [net.lanes[l][:, [0, 2]] for l in set(lane.values())])
    away = shapely.distance(driven, shapely.points(net.spaces[here][:, [0, 2]])) < PARKED
    away |= (far[here] > curbs[0] + CURB) & (far[here] < curbs[1] - CURB)
    parked = np.zeros(len(far), bool)
    parked[here[away]] = True
    net.spaces, net.ways = net.spaces[~parked], net.ways[~parked]
    log("  %s: %d lanes at %d junctions, %d parking spaces in the roadway taken away" % (name, lanes, len(nodes), parked.sum()))
    return True


def cross(net, height, name, middle, reach, clear, log=print):
    """Makes one junction of several."""
    near = np.flatnonzero(np.hypot(*(net.node[:, [0, 2]] - middle).T) < reach)
    off, to = net.arm[net.start], net.arm[net.end]
    nodes = np.intersect1d(near, np.r_[off, to])
    if len(nodes) == 1:
        log("  %s is one junction already" % name)
        return False
    inner = np.flatnonzero(np.isin(off, nodes) & np.isin(to, nodes))
    come, go = collections.defaultdict(list), collections.defaultdict(list)
    for l in np.setdiff1d(np.flatnonzero(np.isin(off, nodes) | np.isin(to, nodes)), inner):
        q = net.lanes[l][:, [0, 2]]
        if to[l] in nodes:
            come[net.end[l]].append((l, q[-1], (q[-1] - q[-2]) / np.hypot(*(q[-1] - q[-2]))))
        else:
            go[net.start[l]].append((l, q[0], (q[1] - q[0]) / np.hypot(*(q[1] - q[0]))))
    for some in (*come.values(), *go.values()):
        first, way = some[0][1], some[0][2]
        some.sort(key=lambda x: (x[1] - first) @ (way[1], -way[0]))                    # the right lane first (z points south)
    net.arm[[*come, *go]] = nodes[0]
    net.node[nodes[0]] = middle[0], height(*middle), middle[1]
    ways = []
    for a, some in come.items():
        n = len(some)
        turn = lambda b: turned_by(some[0][2], go[b][0][2])        # to the right
        others = sorted((b for b in go if b != a and abs(turn(b)) < BACK), key=lambda b: abs(turn(b)))
        ahead = others[0] if abs(turn(others[0])) < AHEAD else None
        for b in others:
            for k, (l, p, d) in enumerate(some):
                m = len(go[b])
                if b == ahead:                                     # everybody; whoever drives on the left has the choice of what is left over
                    chosen = [min(k, m - 1)] if k < n - 1 else range(min(k, m - 1), m)
                else:
                    chosen = [0] if turn(b) > 0 and k == 0 else [m - 1] if turn(b) < 0 and k == n - 1 else []
                kind = STRAIGHT if b == ahead else RIGHT if turn(b) > 0 else LEFT
                ways += [(l, go[b][i][0], kind, curve(p, d, *go[b][i][1:])) for i in chosen]
    net.without_turns(nodes)
    net.lead(ways, lambda q: np.column_stack([q[:, 0], [height(x, z) for x, z in q], q[:, 1]]))
    net.without_lanes(inner)
    net.lights[nodes[1:]] = 0
    log("  %s: one junction instead of %d, with %d ways across" % (name, len(nodes), len(ways)))
    return True


def useless(r):
    """The crosswalks (numbers of arms) of the finished map where nobody walks or stops any more: across the circles that are free, and those of junctions that became one crossing."""
    used = np.unique(np.r_[r["lane_from"], r["lane_to"]])
    gone = [list(arms) for arms in entrances(r).values()]
    for c in CROSSINGS.values():
        near = np.flatnonzero(np.hypot(*(r["node"].reshape(-1, 3)[r["arm_node"]][:, [0, 2]] - c["middle"]).T) < c["reach"])
        gone.append(np.setdiff1d(near, used))
    return np.unique(np.concatenate(gone).astype(int))


def square(m, far):
    """The chunks no further than this from a place."""
    return [(i, j) for i in range(int((m[0] - far) // CHUNK), int((m[0] + far) // CHUNK) + 1) for j in range(int((m[1] - far) // CHUNK), int((m[1] + far) // CHUNK) + 1)]


def narrow(r, out, log=print):
    """Warns of walls beside the lanes of the circles, or in their way: the parapets of ring_edges.py know only the lanes of roads.py. The remedy is a line in `aside`."""
    for name, c in CIRCLES.items():
        ring = around(r, c["line"], c["curbs"])
        nodes = r["arm_node"][r["lane_to"][ring]]
        turns = np.flatnonzero(np.isin(r["arm_node"][r["lane_to"][r["turn_from"]]], nodes))
        ways = [r[k + "_points"].reshape(-1, 3)[r[k + "_at"][i]:r[k + "_at"][i + 1]].astype(float) for k, some in (("lane", ring), ("turn", turns)) for i in some]
        q = np.concatenate(ways)[:, [0, 2]]
        walls = []
        for i, j in square((q.min(axis=0) + q.max(axis=0)) / 2, np.ptp(q, axis=0).max() / 2 + 5):
            path = os.path.join(out, "chunk_%d_%d.bin" % (i, j))
            if os.path.exists(path):
                d = read(path)
                walls.append(np.concatenate([d["v"].reshape(-1, 3)[d["i"].reshape(-1, 3)[:d["ground"]]], d["hit"].reshape(-1, 3, 3)]).astype(float) + (i * CHUNK, 0, j * CHUNK))
        walls = np.concatenate(walls)
        n = np.cross(walls[:, 1] - walls[:, 0], walls[:, 2] - walls[:, 0])
        low, high = walls[..., 1].min(axis=1), walls[..., 1].max(axis=1)
        steep = (abs(n[:, 1]) < .5 * np.linalg.norm(n, axis=1)) & (high - low > .35)
        low, high, flat = low[steep], high[steep], walls[steep][..., [0, 2]]
        tree = shapely.STRtree(shapely.linestrings(np.concatenate([flat, flat[:, :1]], axis=1)))
        found = {}
        for w in ways:
            line = shapely.LineString(w[:, [0, 2]])
            for k in tree.query(line, predicate="dwithin", distance=BESIDE):
                x, z = shapely.get_coordinates(shapely.shortest_line(line, tree.geometries[k]))[1]
                y = w[np.argmin(np.hypot(*(w[:, [0, 2]] - (x, z)).T)), 1]
                if low[k] < y + 1.4 and high[k] > y + .3:
                    at, gap = (int(x // 4 * 4), int(z // 4 * 4)), line.distance(tree.geometries[k])
                    found[at] = min(found.get(at, 9), gap)
        if found:
            log("  %s: WALLS BESIDE OR IN ITS LANES, near %s" % (name, ", ".join("%d, %d (%.1f m)" % (*at, gap) for at, gap in sorted(found.items(), key=lambda f: f[1])[:8])))


def repaint(r, gone, out, write, log=print):
    """Takes the paint of these crosswalks and their stop lines off the roadway, and the dashes between lanes in the middle of a crossing. Every stroke is two triangles in a chunk."""
    a, b = (r[k].reshape(-1, 3)[:, [0, 2]].astype(float) for k in ("arm_a", "arm_b"))
    places = [(np.array(c["middle"]), c["clear"]) for c in CROSSINGS.values()]
    long = np.hypot(*(b - a)[gone].T)
    way = (b - a)[gone] / long[:, None]
    middle = (a + b)[gone] / 2
    chunks = {at for m, far in [*zip(middle, long / 2 + 5), *places] for at in square(m, far)}
    strokes = 0
    for i, j in sorted(chunks):
        name = "chunk_%d_%d.bin" % (i, j)
        if not os.path.exists(os.path.join(out, name)):
            continue
        d = read(os.path.join(out, name), kinds=True)
        t, u = d["i"][1].reshape(-1, 3), d["u"][1].reshape(-1, 2)
        paint = np.flatnonzero((u[t[:, 0]] == PAINT).all(axis=1) & (np.arange(len(t)) >= d["ground"]))
        if not len(paint):
            continue
        paint = paint.reshape(-1, 2)
        if (t[paint[:, 0]][:, [0, 2]] != t[paint[:, 1]][:, [1, 2]]).any():
            raise RuntimeError("%s: the paint does not lie there in strokes of two triangles" % name)
        q = d["v"][1].reshape(-1, 3)[np.column_stack([t[paint[:, 0]], t[paint[:, 1], 0]])][:, :, [0, 2]].astype(float) + (i * CHUNK, j * CHUNK)
        side = np.roll(q, -1, axis=1) - q
        far = np.hypot(*side.transpose(2, 0, 1))
        most = far.max(axis=1)
        dash = (far.min(axis=1) < .3) & (most > 2)                             # between two lanes: they stay on the circles
        toward = side[np.arange(len(q)), far.argmax(axis=1)] / most[:, None]
        # Where strokes lie as seen from the crosswalks, along each and beside it, and which way they point: stripes across it, the strokes of a stop line along it, 3 m before the middle of the
        # stripes. An avenue has a crosswalk of its own, which can touch that of the circle.
        v = q.mean(axis=1)[:, None] - middle
        along, beside = abs(toward @ way.T), abs(v[..., 0] * way[:, 1] - v[..., 1] * way[:, 0])
        off = ((abs((v * way).sum(axis=2)) < long / 2 + .5) & (beside < 3.6) & np.where(most[:, None] > 2, along < .2, along > .9)).any(axis=1) & ~dash
        for p, far in places:
            off |= dash & (np.hypot(*(q.mean(axis=1) - p).T) < far)
        if not off.any():
            continue
        kept, new = np.unique(np.delete(t, paint[off].ravel(), axis=0), return_inverse=True)
        for k, width in (("v", 3), ("n", 3), ("c", 4), ("u", 2)):
            d[k] = d[k][0], d[k][1].reshape(-1, width)[kept]
        d["i"] = "int", new.reshape(-1)
        write(name, d)
        strokes += off.sum()
    log("  %d strokes of paint taken off the roadway" % strokes)


def unlit(r, gone, out, write, log=print):
    """Takes the traffic lights of these crosswalks away. Those of a junction that became part of a crossing change with it."""
    m = read(os.path.join(out, "map.bin"), kinds=True)
    posts = m["signals"][1].reshape(-1, 6)
    a, b = (r[k].reshape(-1, 3)[:, [0, 2]].astype(float) for k in ("arm_a", "arm_b"))
    faces = np.arctan2(-(a - b)[:, 1], (a - b)[:, 0])
    node, used = r["node"].reshape(-1, 3), np.unique(r["arm_node"][np.r_[r["lane_from"], r["lane_to"]]])
    ends = shapely.multipoints(np.stack([a, b], axis=1))
    keep, of = np.ones(len(posts), bool), posts[:, 4].copy()
    for k in np.flatnonzero(shapely.distance(shapely.multipoints(np.concatenate([a[gone], b[gone]])), shapely.points(posts[:, [0, 2]])) < 6):
        # As in lights.py: a post stands at one corner of its street and looks along it.
        x, _, z, way, *_ = posts[k]
        keep[k] = np.argmin(shapely.distance(ends, shapely.Point(x, z)) + 50 * (1 - np.sin(faces - way))) not in gone
    for c in CROSSINGS.values():
        near = np.flatnonzero(np.hypot(*(node[:, [0, 2]] - c["middle"]).T) < c["reach"])
        of[np.isin(of, near)] = np.intersect1d(near, used)[0]
    if keep.all() and (of == posts[:, 4]).all():
        return
    m["signals"] = "float", np.column_stack([posts[:, :4], of, posts[:, 5]])[keep]
    write("map.bin", m)
    log("  %d traffic lights taken away" % (~keep).sum())


def turned_by(d, e):
    """By how much direction e is to the right of d (x east, z south)."""
    return np.arctan2(d[0] * e[1] - d[1] * e[0], d @ e)


def make(out, write, log=print):
    """Reads the finished map in the folder `out` and writes roads.bin again, map.bin and the chunks with other paint."""
    net = Network(read(os.path.join(out, "roads.bin")))
    height = Ground(out)
    changed = any([build(net, height, name, log=log, **c) for name, c in CIRCLES.items()] + [cross(net, height, name, log=log, **c) for name, c in CROSSINGS.items()])
    whole = net.packed()
    r = {k: v if isinstance(v, bytes) else np.asarray(v[1]).ravel() for k, v in whole.items()}
    gone, links = useless(r), r["links"].reshape(-1, 3)
    repaint(r, gone, out, write, log)
    unlit(r, gone, out, write, log)
    crossed = np.isin(links[:, 2], gone)
    if changed or crossed.any():
        whole["links"] = "int", links[~crossed]
        write("roads.bin", whole)
    narrow(r, out, log)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    import bake
    make(bake.OUT, bake.write)
    bake.written()
