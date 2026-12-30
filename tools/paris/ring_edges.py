"""What parts the ring road, its slip roads and the motorways from the city, and the two directions from each other.

One rule for all of it, on the ground as on a viaduct: a concrete parapet runs along both edges of every carriageway (PARAPET high, THICK wide). Only where cars leave or join is there none.
Where the two directions lie less than NARROW apart, their two parapets are one block (`middle`): its sides go on from the sides of the parapets, so there is no change to be seen. Up to FILLED apart the space between them is closed. No guard rails.
Where the ground outside is about as high as the road a railing stands behind the parapet (`fences`): nobody gets onto the ring road on foot.

`draw` puts the parapets on the ground, overpasses.draw those of the viaducts (with `parapet`). `closed_to_walkers` says where no footpath may lead, `Room` which trees and lamps would reach into a road above them."""
import functools

import numpy as np
import shapely
from scipy import ndimage
from shapely.geometry import LineString, Point

import ring
from ring import DECK, DROP, GROUND, LANE, UNDER, roads, runs, strip

PARAPET, THICK = .95, .28
NARROW = 1.2                    # Span closes gaps up to this one, too
FILLED = 3.0                    # up to this gap a floor lies between the two parapets, a little below their top...
SHORT = 40.0                    # ...and up to twice that where it is wider for no more than so many metres
FENCE = 2.1                     # how high the railing stands above the road
HOLES = [(-4563, -3130)]       # game positions right above an opening where the street has a hole at the export: ground_at still sees the street
BIT = .5                        # `shored` looks at the walls of cuttings in pieces as long as this
HEADROOM = 3.4                  # from the ground to the top of a deck under which people may walk: the deck itself is 1.35 m thick


# --- Between the two directions ---------------------------------------------------------------------

@functools.cache
def between():
    """The line between two carriageways of opposite directions, every 2 m: [(x, y, height on both sides, gap between the parapets' outer faces, half the width of a block that fills it,
    whether a viaduct carries it, the way to the second side x, y, whether the two lie on one deck or in one tunnel, so that there is no gap)]. The gap is negative where the edges of the two overlap."""
    all_ = roads()
    tree, out = shapely.STRtree([v.line for v in all_]), []
    sense = [ring.way_of(v, False) for v in all_]
    lanes = [v.lanes * LANE / 2 for v in all_]
    taken = []                                                             # what the roads before have drawn from their side
    for i, v in enumerate(all_):
        if sense[i] == 0:
            continue
        q = shapely.points(v.xy)
        rows = np.full((len(q), 10), np.nan)
        near = [[] for _ in q]
        for k, j in zip(*tree.query(q, predicate="dwithin", distance=30.0)):
            if j != i:
                near[k].append(j)
        for k, some in enumerate(near):
            best = None
            for j in some:
                w = all_[j]
                if sense[j] == 0:
                    continue
                s = w.line.project(q[k])
                m = min(int(round(s / ring.STEP_OF(w))), len(w.at) - 1)
                if (w.way[m] @ v.way[k]) * sense[i] * sense[j] > -.7:
                    continue
                c = np.array(w.line.interpolate(s).coords[0])
                d = float(np.hypot(*(c - v.xy[k])))
                if (best is None or d - lanes[j] < best[0]) and abs(w.height(s) - v.z[k]) < 1.0:
                    best = d - lanes[j], j, m, c, d, float(w.height(s))
            if best is None:
                continue
            _, j, m, c, d, z = best
            room = d - lanes[i] - lanes[j]
            if room < -.9 or room > 14:
                continue                                                   # the lanes meet, or it is a road of its own
            u = (c - v.xy[k]) / max(d, 1e-6)
            own = _side(v, k, u)
            gap = d - own - _side(all_[j], m, -u)
            p = v.xy[k] + u * (own + gap / 2 if gap > 0 else lanes[i] + room / 2)
            if any(abs(float(all_[o].height(all_[o].line.project(Point(p)))) - v.z[k]) < 1.5 and all_[o].line.distance(Point(p)) < lanes[o] + .4 for o in some if o != j):
                continue                                                   # another road joins from the left: its last metres lie in between
            rows[k] = *p, v.z[k] - DROP, z - DROP, gap, min(THICK + max(gap, 0) / 2, max(room / 2 - .15, .12)), DECK in (v.level[k], all_[j].level[m]), *u, _joined(p, v.level[k], v.z[k])
        there = ~np.isnan(rows[:, 0])
        if taken and there.any():
            known = shapely.STRtree(taken)
            there[np.unique(known.query(shapely.points(np.nan_to_num(rows[:, :2])), predicate="dwithin", distance=.9)[0])] = False
        mine = [rows[a:b + 1] for a, b in runs(there) if b > a]
        # A hole of a few metres is only a joint in the register.
        for p in mine:
            taken.append(LineString(p[:, :2]))
        out += mine
    out = _chained(out)
    # A bit of another road that runs along a longer line, but on the far side of its parapet, laid a slab over the lane.
    lines = [LineString(p[:, :2]) for p in out]
    out = [p for p, l in zip(out, lines) if l.length > 12 or not any(o.length > 3 * l.length and shapely.distance(o, shapely.points(p[:, :2])).max() < 5 for o in lines)]
    for p in out:
        for c in range(6):
            p[1:-1, c] = ndimage.gaussian_filter1d(p[:, c], 1.5, mode="nearest")[1:-1]
    return out


def _joined(p, level, z):
    """Whether the floor of a viaduct or a tunnel goes on between its two carriageways here."""
    if level not in (DECK, UNDER):
        return False
    tree, all_ = ring._spans_at()
    return any(all_[k].level == level and abs(float(all_[k].field.height(*np.reshape(p, (2, 1)), 9.0)[0]) - z) < 1.5 for k in tree.query(Point(p), predicate="within"))


@functools.cache
def steps():
    """Where one road runs right beside a higher one on the ground: the same lines as `between`. Their outlines overlap, so neither has an edge of its own there."""
    all_ = roads()
    tree, out = shapely.STRtree([v.line for v in all_]), []
    sense = [ring.way_of(v, False) for v in all_]
    lanes = [v.lanes * LANE / 2 for v in all_]
    # As far as the wall of a tunnel, which begins at its opening.
    open_ = [ndimage.binary_dilation(v.level == GROUND, iterations=2) & ((v.level == GROUND) | (v.level == UNDER)) for v in all_]
    for i, v in enumerate(all_):
        q = shapely.points(v.xy)
        rows = {}
        for k, j in zip(*tree.query(q, predicate="dwithin", distance=30.0)):
            w = all_[j]
            if j <= i or not open_[i][k]:
                continue
            s = w.line.project(q[k])
            m = min(int(round(s / ring.STEP_OF(w))), len(w.at) - 1)
            c = np.array(w.line.interpolate(s).coords[0])
            d, z, along = float(np.hypot(*(c - v.xy[k]))), float(w.height(s)), float(w.way[m] @ v.way[k])
            room, gap = d - lanes[i] - lanes[j], d - v.half - w.half
            if not open_[j][m] or not .5 < abs(z - v.z[k]) < 9 or abs(along) < .5 or room < .4 or gap > NARROW or (along * sense[i] * sense[j] < -.7 and abs(z - v.z[k]) < 1.0):
                continue
            u = (c - v.xy[k]) / max(d, 1e-6)
            if j not in rows:
                rows[j] = np.full((len(q), 10), np.nan)
            mid, half = lanes[i] + room / 2, min(THICK + max(gap, 0) / 2, room / 2 - .1)
            if abs(z - v.z[k]) > 1.2 and gap > .2:
                # The parapet of the higher one, with a wall down to the lower one: as wide as the gap it was a slab beside that parapet.
                mid, half = v.half - THICK / 2 if v.z[k] > z else v.half + gap + THICK / 2, THICK / 2
            rows[j][k] = *(v.xy[k] + u * mid), v.z[k] - DROP, z - DROP, 0, half, 0, *u, 0
        for some in rows.values():
            for a, b in runs(~np.isnan(some[:, 0])):
                # Shorter ones stand in the way where one road leaves another. Beside the mouth of a tunnel they close a gap.
                if b - a > 3 or (b - a > 2 and any(_spans()[0][k].level == UNDER for k in _spans()[1].query(LineString(some[a:b + 1, :2]), predicate="dwithin", distance=6))):
                    out.append(some[a:b + 1])
    return _chained(out)


def _chained(lines):
    """Joins lines of `between` where one goes on within a few metres of the end of another, and not back."""
    lines = [p for p in lines]
    while True:
        ends = [(k, e, p[-1 if e else 0, :2], (lambda d: d / max(np.hypot(*d), 1e-6))(p[-1, :2] - p[-min(len(p), 4), :2] if e else p[0, :2] - p[min(len(p), 4) - 1, :2])) for k, p in enumerate(lines) for e in (0, 1)]
        pairs = []
        tree = shapely.STRtree([Point(q) for _, _, q, _ in ends])
        for i, j in zip(*tree.query(tree.geometries, predicate="dwithin", distance=12.0)):
            (k, e, p, u), (l, f, q, v) = ends[i], ends[j]
            far = np.hypot(*(q - p))
            if k < l and u @ v < -.8 and (far < .5 or (q - p) @ u / far > (.8 if far < 5 else .97) or far < 2 and (q - p) @ u > -.5):
                pairs.append((far, k, e, l, f))
        if not pairs:
            return lines
        used, new = set(), []
        for _, k, e, l, f in sorted(pairs):
            if k in used or l in used:
                continue
            used |= {k, l}
            p, q = lines[k] if e else lines[k][::-1], lines[l][::-1] if f else lines[l]
            p, q = p.copy(), q.copy()
            if (p[-1, 7:9] @ q[0, 7:9]) < 0:                               # the first side of one is the second of the other
                q = q[:, [0, 1, 3, 2, 4, 5, 6, 7, 8, 9]]
                q[:, 7:9] *= -1
            if np.hypot(*(q[0, :2] - p[-1, :2])) < .6 and len(q) > 2:
                q = q[1:]
            new.append(np.vstack([p, q]))
        lines = [p for k, p in enumerate(lines) if k not in used] + new


def middle(area, B, O, driven):
    """Draws the block between two carriageways that lie close together. driven: from ring.driven."""
    here = shapely.box(*area).buffer(4)
    for p in between() + steps():
        if not shapely.box(*p[:, :2].min(axis=0), *p[:, :2].max(axis=0)).intersects(here):
            continue
        solid = (p[:, 4] < NARROW) | (p[:, 9] > 0)
        # Not where cars cross over.
        for k in np.flatnonzero(solid):
            e = p[k, 7:9] * p[k, 5]
            solid[k] = not here.contains(Point(p[k, :2])) or not (driven(p[k, :2] - e, p[k, :2] + e, p[k, 2]) or driven(p[k, :2] - e, p[k, :2] + e, p[k, 3]))
        far = np.hypot(*np.diff(p[:, :2], axis=0).T)
        cut = [k for k in range(len(far)) if _jumps(far[k], p[k + 1, 2] - p[k, 2]) or _jumps(far[k], p[k + 1, 3] - p[k, 3])]
        for a, b in [(c, d) for a, b in runs(solid) for c, d in zip([a] + [k + 1 for k in cut if a <= k < b], [k for k in cut if a <= k < b] + [b])]:
            if b <= a:
                continue
            q = p[a:b + 1]
            d = np.gradient(q[:, :2], axis=0)
            side = np.column_stack([-d[:, 1], d[:, 0]]) / np.maximum(np.hypot(*d.T), 1e-6)[:, None]
            side *= np.sign((side * q[:, 7:9]).sum(axis=1))[:, None]                                   # from the first carriageway to the second
            half, top = q[:, 5:6], q[:, 2:4].max(axis=1) + PARAPET
            edges = q[:, :2] - side * half, q[:, :2] + side * half
            for k in range(len(q) - 1):
                if not here.contains(Point(q[k, :2])):
                    continue
                n = np.array([*(side[k] + side[k + 1]), 0])
                n /= max(np.hypot(*n[:2]), 1e-6)
                for e, z, m in ((edges[0], q[:, 2], -n), (edges[1], q[:, 3], n)):
                    B.upright(e[k:k + 2], z[k:k + 2] - .4, top[k:k + 2], m, O.CONCRETE, stops=True)
                B.flat(edges[0][k:k + 2], edges[1][k:k + 2], top[k:k + 2], O.CONCRETE)
            for k, way in ((0, -1), (-1, 1)):
                if here.contains(Point(q[k, :2])):
                    n = d[k] / max(np.hypot(*d[k]), 1e-6) * way
                    B.upright(np.array([edges[0][k], edges[1][k]]), q[k, 2:4] - .4, top[[k, k]], np.array([*n, 0]), O.CONCRETE, stops=True)
        for a, b in runs((p[:, 4] >= NARROW) & (p[:, 9] == 0) & _filled(p) & (p[:, 6] > 0)):
            q = p[max(a - 1, 0):b + 2]
            side = q[:, 7:9] / np.maximum(np.hypot(*q[:, 7:9].T), 1e-6)[:, None]
            far, top = np.maximum(q[:, 4:5], 0) / 2 + .02, q[:, 2:4].min(axis=1) + PARAPET - .15
            for k in range(len(q) - 1):
                if here.contains(Point(q[k, :2])):
                    B.flat((q[:, :2] - side * far)[k:k + 2], (q[:, :2] + side * far)[k:k + 2], top[k:k + 2], O.CONCRETE)


def _filled(p):
    """Where a line of `between` has a floor between the parapets."""
    wide = p[:, 4] >= FILLED
    for a, b in runs(wide):
        if (b - a) * ring.STEP < SHORT and p[a:b + 1, 4].max() < 2 * FILLED:
            wide[a:b + 1] = False
    return ~wide


def lamps(area, ways):
    """ways: the lines of all lanes. The masts between the two directions, 30 m apart, but none under a bridge: [(place, height, a way across the road)], each for one side."""
    out = []
    for p in between():
        d = np.gradient(p[:, :2], axis=0)
        filled = _filled(p)
        for i in range(5, len(p) - 2, 15):
            q = p[i, :2]
            if not (area[0] < q[0] < area[2] and area[1] < q[1] < area[3]) or p[i, 4] > 7:
                continue
            way = d[i] / max(np.hypot(*d[i]), 1e-6)
            side = np.array([-way[1], way[0]])
            side *= np.sign(side @ p[i, 7:9])
            around = q + np.array([0 * way, way * 2.5, -way * 2.5, side * 2.5, side * -2.5, way * 6, -way * 6])
            z = p[i, 2:4].mean()
            if np.nanmedian(ring.scan("MNS", around)) < z + 3 and np.nanmedian(ring.scan("MNT", around)) < z + 2:           # in a tunnel the ground lies above
                # Between two viaducts there is nothing to stand on: one on each parapet.
                off = p[i, 4] / 2 + THICK / 2 if p[i, 6] and not filled[i] else 0
                if p[i, 5] > .2 and not any(len(ways.query(Point(c), predicate="dwithin", distance=1.95)) for c in (q - side * off, q + side * off)):
                    out += [(q - side * off, z, -side), (q + side * off, z, side)]
    return out


# --- Along the edges --------------------------------------------------------------------------------

def _jumps(far, rise):
    """Steeper than any road: the two ends took their heights from different roads, and what is drawn between them stands across the lower one."""
    return abs(rise) > .3 * far + .1


def parapet(B, O, some, low, least=0.0, beside=None):
    """Draws parapets. some: [(a, b, their two heights, the way out)] of the edge of a road, `low` below which they begin (a number, or a function of the two points and the way out).
    Chains shorter than `least` are left out, unless they go on from a block (`beside`). Remembers them for `fences`."""
    some = [(a, b, z, n) for a, b, z, n in some if not _jumps(np.hypot(*(b - a)), z[1] - z[0])]
    key = lambda q: (round(float(q[0]) * 10), round(float(q[1]) * 10))
    at = {}
    for i, (a, b, _, _) in enumerate(some):
        for q in (a, b):
            at.setdefault(key(q), []).append(i)
    if least:
        of = np.arange(len(some))

        def root(i):
            while of[i] != i:
                i = of[i]
            return i
        for those in at.values():
            for i in those[1:]:
                of[root(i)] = root(those[0])
        of = np.array([root(i) for i in range(len(some))], int)
        long = np.bincount(of, [np.hypot(*(b - a)) for a, b, _, _ in some], len(some)) if len(some) else np.zeros(0)
        on = {of[i] for i, (a, b, _, _) in enumerate(some) if beside is not None and beside.distance(LineString([a, b])) < .3}
        keep = [i for i in range(len(some)) if long[of[i]] >= (1.2 if of[i] in on else least)]
        return parapet(B, O, [some[i] for i in keep], low)
    def back(i, q):
        # Two that meet at an angle share a mitre, or there is a slit between them.
        those, n = at[key(q)], some[i][3]
        if len(those) == 2:
            o = some[those[0] if those[1] == i else those[1]][3]
            if n @ o > -.6:
                return (n + o) / (1 + n @ o) * THICK
        return n * THICK
    for i, (a, b, z, n) in enumerate(some):
        p, m = np.array([a, b]), np.array([*n, 0])
        foot = low(p, n, z) if callable(low) else z - low
        inner = p - np.array([back(i, a), back(i, b)])
        B.upright(p, foot, z + PARAPET, m, O.CONCRETE, stops=True)
        B.upright(inner, z - .1, z + PARAPET, -m, O.CONCRETE, stops=True)
        B.flat(p, inner, z + PARAPET, O.CONCRETE)
        way = (b - a) / max(np.hypot(*(b - a)), 1e-6)
        for q, h, w, f in ((a, z[0], -way, foot[0]), (b, z[1], way, foot[1])):
            if len(at[key(q)]) == 1:                                       # it ends here: nobody looks into it
                B.upright(np.array([q, q - n * THICK]), np.array([f, h - .1]), np.full(2, h + PARAPET), np.array([*w, 0]), O.CONCRETE, stops=True)
        B.edges.append((a, b, z, n))


def _along(v, e):
    """How far each sample of a road is from its end e."""
    far = np.append(0, np.cumsum(np.hypot(*np.diff(v.xy, axis=0).T)))
    return far if e == 0 else far[-1] - far


@functools.cache
def _widths():
    """{id of a road: how far its edges are from its middle line at every sample, left and right}. The register's roads change their width at a joint from one metre to the next, and the parapet stood out into
    the shoulder there: the wider one gets narrower over its last metres."""
    all_ = [v for v in roads() if len(v.xy) > 2]
    out = {v.id: np.full((len(v.xy), 2), float(v.half)) for v in all_}
    ends = [(v, e) for v in all_ for e in (0, -1)]
    tree = shapely.STRtree([Point(v.xy[e]) for v, e in ends])
    for v, e in ends:
        if v.level[e] == UNDER or v.level[e] == ring.CLOSED:
            continue
        q, way, left = v.xy[e], v.way[e], v.left[e]
        # The others that meet it there and lead on in line with it, seen from the end of this one.
        on = [ends[k] for k in tree.query(Point(q), predicate="dwithin", distance=8.0)]
        on = [(w, f) for w, f in on if w is not v and w.level[f] == v.level[e] and abs(w.way[f] @ way) > .9 and abs((w.xy[f] - q) @ way) < 1.0
              and ((w.xy[f] - w.xy[1 if f == 0 else -2]) @ way) * ((q - v.xy[1 if e == 0 else -2]) @ way) < 0]
        if not on:
            continue
        for side, sign in ((0, 1), (1, -1)):
            reach, w, f = max((((w.xy[f] - q) @ left * sign + w.half, w, f) for w, f in on), key=lambda o: o[0])
            goal = max(reach, v.lanes * LANE / 2 + .45)
            if .15 < v.half - goal < 3.6:
                far = _along(v, e)
                out[v.id][:, side] = np.minimum(out[v.id][:, side], goal + (v.half - goal) * np.clip(far / 14, 0, 1))
            # Its own lanes need more than the next road has: that one begins as wide and gets narrower from there.
            if .15 < min(goal, v.half) - reach < 3.6:
                far, more = _along(w, f), min(goal, v.half) - reach
                k = np.flatnonzero(far < 20)
                turned = sign if w.left[f] @ left > 0 else -sign
                wide = w.half + more * (1 - far[k] / 20)
                edge = w.xy[k] + w.left[k] * (turned * (wide + .5))[:, None]
                # The other direction may be too close for that.
                against = [strip(o, i, j, o.half) for o in all_ if o is not v and o is not w for near in [np.hypot(*(o.xy - w.xy[f]).T) < 60] if near.any()
                           for i, j in runs(near & (o.way @ w.way[f] < -.5)) if j > i]
                free = not against or not shapely.contains_xy(shapely.union_all(against), *edge.T).any()
                if free and np.isin(w.level[k], (GROUND, DECK)).all():
                    out[w.id][k, 0 if turned > 0 else 1] = np.maximum(out[w.id][k, 0 if turned > 0 else 1], wide)
    return out


def widths(v):
    """How far the edges of a road are from its middle line at every sample, left and right."""
    w = _widths().get(v.id)
    return np.full((len(v.xy), 2), float(v.half)) if w is None else w


def _strip(v, a, b):
    """ring.strip with these widths."""
    return strip(v, a, b, widths(v)[a:b + 1])


def _side(v, k, u):
    """How far the edge of a road is from its middle line at sample k, on the side that u points to."""
    return float(widths(v)[k, 0 if v.left[k] @ u > 0 else 1])


@functools.cache
def _pieces():
    """[(outline, ring.Part with its heights)] of all that lies on the ground, a sample further where a viaduct or a tunnel goes on."""
    out = []
    for v in roads():
        for a, b in runs(v.level == GROUND):
            if b <= a:
                continue
            # The walls of a tunnel begin at its opening, which often stands askew.
            a, b = (a - (4 if a > 4 and v.level[a - 4] == UNDER else 1) if a else a), (b + (4 if b + 4 < len(v.at) and v.level[b + 4] == UNDER else 1) if b < len(v.at) - 1 else b)
            shape = _strip(v, a, b)
            beside = ring.turned().get(v.id)
            if beside:
                shape = shape.union(shapely.union_all(beside).intersection(strip(v, a, b, v.half + 5)))
            out.append((shape, ring.Part(v, a, b)))
    return out


@functools.cache
def _tree():
    return shapely.STRtree([g for g, _ in _pieces()])


def _height(part, q):
    return float(part.height(part.line.project(Point(q))))


@functools.cache
def _clashes():
    """Where a road runs beside or across another one that lies higher or lower: no single outline goes around both there, as beside the mouths of tunnels."""
    pieces, tree, out = _pieces(), _tree(), []
    for i, j in zip(*tree.query(tree.geometries, predicate="dwithin", distance=NARROW)):
        if i == j:
            continue
        part, other = pieces[i][1], pieces[j][1]
        c = np.array(part.line.coords)[:, :2]
        far = shapely.distance(shapely.points(c), pieces[j][0]) > part.half + NARROW + 1
        for a, b in runs(np.array([not f and abs(_height(other, q) - _height(part, q)) > 1.2 for f, q in zip(far, c)])):
            line = LineString(c[max(a - 1, 0):b + 2])
            out.append(line.buffer(part.half + NARROW, cap_style="square").intersection(pieces[j][0].buffer(NARROW + .3)))
    return shapely.union_all(out)


@functools.cache
def _spans():
    return ring.spans(), shapely.STRtree([s.shape for s in ring.spans()])


def goes_on(q, z, but=None, ground=True):
    """Whether the road goes on at this place, at about this height: on the ground, or on or in another span than `but`. Then no parapet stands before it."""
    m = Point(q)
    x, y = np.reshape(q, (2, 1))
    spans, tree = _spans()
    if any(spans[k] is not but and abs(float(spans[k].height(x, y)[0]) - z) < 1.2 for k in tree.query(m, predicate="intersects")):
        return True
    return ground and any(abs(_height(_pieces()[k][1], q) - z) < 1.2 for k in _tree().query(m, predicate="intersects"))


def stretches(a, b, left_out):
    """The parts of an edge that get a parapet: [(from, to)]. left_out(from, to) judges a piece by its middle, so where the answer changes along the edge it is asked again every metre."""
    n = max(int(np.ceil(np.hypot(*(b - a)))), 1)
    at = [a + (b - a) * k / n for k in range(n + 1)]
    kept = [not left_out(p, q) for p, q in zip(at[:-1], at[1:])]
    return [(at[i], at[j + 1]) for i, j in runs(np.array(kept))]


def floors(area, shape, B, O):
    """What lies between two carriageways on the ground whose parapets are too far apart for a single block, a little below their tops. shape: the outline of the roads."""
    here = shapely.box(*area)
    # The outline of the roads ends at the mouth of a tunnel, and the floor would reach out over the lanes there.
    tree, _ = ring.in_lane()
    roads_ = shapely.union_all([shape.buffer(.02 - THICK), *[s.shape.buffer(.3) for s in ring.spans() if s.level == UNDER and s.shape.intersects(here)],
                                shapely.union_all(tree.geometries[tree.query(here, predicate="intersects")]).buffer(.3)])
    for p in between():
        if not shapely.box(*p[:, :2].min(axis=0), *p[:, :2].max(axis=0)).intersects(here):
            continue
        line = LineString(p[:, :2])
        for a, b in runs((p[:, 4] >= NARROW) & (p[:, 9] == 0) & _filled(p) & (p[:, 6] == 0)):
            a, b = max(a - 1, 0), min(b + 1, len(p) - 1)
            if b <= a:
                continue
            g = LineString(p[a:b + 1, :2]).buffer(p[a:b + 1, 4].max() / 2 + 2, cap_style="flat").difference(roads_).intersection(here)
            on = np.append(0, np.cumsum(np.hypot(*np.diff(p[:, :2], axis=0).T)))
            for part in shapely.get_parts(g):
                if part.geom_type != "Polygon" or part.distance(line) > .1:
                    continue
                c = shapely.get_coordinates(shapely.constrained_delaunay_triangles(shapely.segmentize(part, 6.0))).reshape(-1, 4, 2)[:, :3]
                z = np.interp(shapely.line_locate_point(line, shapely.points(c.reshape(-1, 2))), on, p[:, 2:4].min(axis=1)).reshape(-1, 3) + PARAPET - .15
                B.add(np.dstack([c, z]), np.array([0, 0, 1.0]), O.CONCRETE)


def draw(area, levels, network, B, O):
    """The parapets on the ground of a sheet, and the blocks between the directions."""
    frame = B.frame
    driven = ring.driven(network["lanes"], network["turns"], frame.buffer(5))
    middle(area, B, O, driven)
    near = _tree().query(frame.buffer(30), predicate="intersects")
    if not len(near):
        return
    pieces = [_pieces()[k] for k in near]
    shape = shapely.union_all([g for g, _ in pieces]).buffer(NARROW / 2, join_style="mitre").buffer(-NARROW / 2, join_style="mitre").simplify(.03)
    shapely.prepare(shape)
    floors(area, shape, B, O)
    away = []
    ends = [Point(q).buffer(10) for q in shapely.get_coordinates(ring.loose()) if frame.buffer(30).contains(Point(q))]
    # Whatever else drives in here: the streets that a slip road meets.
    lines = [LineString(np.asarray(w["points"])[:, :2]) for k in ("lanes", "turns") for w in network[k] if "pieces" not in w and len(w["points"]) > 1]
    lines = np.array(lines, dtype=object)
    lines = lines[shapely.intersects(lines, shape.intersection(frame.buffer(5)).buffer(-.6))]
    away += [g.buffer(1.7) for g in shapely.get_parts(shapely.intersection(lines, shape.buffer(.5)))] + ends
    away = shapely.union_all(away)
    decks = [s for s in ring.decks() if s.shape.intersects(frame)]
    field, some = ring.ground()[1], []
    zone = _clashes().intersection(frame.buffer(30))
    blocks = shapely.union_all([LineString(p[:, :2]).buffer(.9, cap_style="flat") for p in steps() if len(p) > 1 and shapely.box(*p[:, :2].min(axis=0), *p[:, :2].max(axis=0)).intersects(frame)])

    def along(lines, height, alone):
        for g in shapely.get_parts(lines):
            if g.geom_type != "LineString" or not g.intersects(frame):
                continue
            c = shapely.get_coordinates(shapely.segmentize(g, 4.0))
            for a, b in zip(c[:-1], c[1:]):
                long = np.hypot(*(b - a))
                if long < .05:
                    continue
                n = np.array([b[1] - a[1], a[0] - b[0]]) / long                                        # the road lies on the left

                def left_out(p, q):
                    m = (p + q) / 2
                    z = float(height(m[None])[0])
                    return (np.isnan(z) or not frame.intersects(Point(m)) or driven(p - n * THICK, q - n * THICK, z) or driven(p, q, z) or goes_on(m + n * .5, z, ground=alone)
                            or any(s.shape.contains(Point(m)) and s.own.contains(Point(m)) and abs(float(s.height(*m[:, None])[0]) - z) < 1.2 for s in decks))
                for p, q in stretches(a, b, left_out):
                    z = height(np.array([p, q]))
                    if not np.isnan(z).any():
                        some.append((p, q, z, n))
    along(shapely.orient_polygons(shape).boundary.difference(away).difference(zone), lambda q: field.height(*q.T, 7.0) - DROP, False)
    if not zone.is_empty:
        for g, part in pieces:
            along(shapely.orient_polygons(g).boundary.intersection(zone).difference(away).difference(blocks), lambda q: np.array([_height(part, p) for p in q]) - DROP, True)
    ground = lambda q: levels.at(np.zeros(len(q), int), q[:, 0], q[:, 1])
    parapet(B, O, some, lambda p, n, z: np.clip(ground(p + n * .6) - .4, z - 2.5, z - .3), least=5.0, beside=blocks)


def lintels(area, levels, network, B, O):
    """A parapet over every mouth of a tunnel. The survey's own wall stands there, but opening the tunnel left it with slits and hollow ends: this one goes around it."""
    frame = shapely.box(*area)
    spans = [s for s in ring.tunnels(area) if s.doors]
    if not spans:
        return
    driven = ring.driven(network["lanes"], network["turns"], frame.buffer(30))
    lines = [LineString(np.asarray(w["points"])[:, :2]) for k in ("lanes", "turns") for w in network[k] if "pieces" not in w and len(w["points"]) > 1]
    lines = np.array(lines, dtype=object)
    lines = shapely.STRtree(lines[shapely.intersects(lines, frame.buffer(30))])
    for s in spans:
        for a, b, n in s.doors:
            d = (b - a) / np.hypot(*(b - a))
            a, b = a - d * .3, b + d * .3
            m = max(int(round(np.hypot(*(b - a)))), 1)
            p = a + (b - a) * np.linspace(0, 1, m + 1)[:, None]
            f = s.field.height(*np.clip(p, np.minimum(a, b) + .3 * np.abs(d), np.maximum(a, b) - .3 * np.abs(d)).T, 14.0)
            low = np.asarray(s.ceiling(*p.T, np.where(np.isnan(f), np.nanmedian(f), f)), float)
            street = np.median([levels.at(np.zeros(m + 1, int), *(p - n * v).T) for v in (1.2, 1.8, 2.6)], axis=0)
            # A few metres without a street behind: there the scan saw the road below.
            known = street > low + .2
            far = np.abs(np.subtract.outer(np.arange(m + 1), np.arange(m + 1))) * np.hypot(*(b - a)) / m
            level = ndimage.median_filter(street, 5, mode="nearest")
            known &= street > (level - .1 * far).max(axis=1) - .35
            if known.mean() < .35:
                continue
            street = ndimage.median_filter(np.interp(np.arange(m + 1), np.flatnonzero(known), street[known]), 5, mode="nearest")
            # Straight from one high place to the next: every dip of the ground behind it showed in the top edge.
            at_ = np.arange(m + 1.0)
            hull = [0]
            for k in range(1, m + 1):
                while len(hull) > 1 and (street[hull[-1]] - street[hull[-2]]) * (k - hull[-2]) <= (street[k] - street[hull[-2]]) * (hull[-1] - hull[-2]):
                    hull.pop()
                hull.append(k)
            top = np.interp(at_, hull, street[hull]) + PARAPET + .12
            deep = np.zeros(m)
            for k in range(m):
                if (street[k:k + 2] < low[k:k + 2] - .3).any() or (street[k:k + 2] > low[k:k + 2] + 9).any():
                    continue
                for back in (.95, .6, .3):
                    here = shapely.Polygon([p[k] + n * .1, p[k + 1] + n * .1, p[k + 1] - n * back, p[k] - n * back])
                    if not len(lines.query(here, predicate="dwithin", distance=1.25)) and not any(driven(p[k] - n * v, p[k + 1] - n * v, float(street[k])) for v in (-.1, back)):
                        deep[k] = back
                        break
            for i, j in runs(deep > 0):
                for k in range(i, j + 1):
                    u, h, z = p[k:k + 2], top[k:k + 2], low[k:k + 2]
                    foot = np.minimum(street[k:k + 2] - .3, h - .5)
                    B.upright(u + n * .1, z, h, np.array([*n, 0]), O.CONCRETE, stops=True)
                    B.upright(u - n * deep[k], foot, h, np.array([*-n, 0]), O.CONCRETE, stops=True)
                    B.flat(u + n * .1, u - n * deep[k], h, O.CONCRETE)
                    B.flat(u + n * .1, u, z, O.CONCRETE, up=-1)
                    for e, way, open_ in ((0, -d, k == i or deep[k - 1] != deep[k]), (1, d, k == j or deep[min(k + 1, m - 1)] != deep[k])):
                        if open_:
                            B.upright(np.array([u[e] + n * .1, u[e] - n * deep[k]]), np.array([z[e], foot[e]]), h[[e, e]], np.array([*way, 0]), O.CONCRETE, stops=True)


def cleared(t, area, core, log=print):
    """Makes one roadway of all that lies between the parapets: the survey still had low walls, curbs, gutters and bits of sidewalk beside the lanes. t: the triangles of terrain.build, core: the sheet without its margin."""
    import ground as G
    frame = shapely.box(*area)
    near = _tree().query(frame, predicate="intersects")
    if not len(near):
        return t
    pieces = [_pieces()[k] for k in near]
    zone = _clashes().intersection(frame.buffer(30))
    ends = [Point(q).buffer(10) for q in shapely.get_coordinates(ring.loose()) if frame.buffer(30).contains(Point(q))]
    out = shapely.union_all([*[s.shape.buffer(.35) for s in ring.spans() if s.level == UNDER and s.shape.intersects(frame)], *ends])
    gaps = [LineString(p[k:k + 2, :2]).buffer(p[k:k + 2, 4].min() / 2 + .1) for p in between() if shapely.box(*p[:, :2].min(axis=0), *p[:, :2].max(axis=0)).intersects(frame)
            for k in np.flatnonzero(_filled(p)[:-1] & (p[:-1, 9] == 0) & (p[:-1, 6] == 0) & (p[:-1, 4] > 0))]
    whole = shapely.union_all([g for g, _ in pieces] + gaps).buffer(NARROW / 2, join_style="mitre").buffer(-NARROW / 2, join_style="mitre")
    field = ring.ground()[1]

    def at(x, y):
        z = field.height(x, y, 7.0)
        z[np.isnan(z)] = field.height(x[np.isnan(z)], y[np.isnan(z)], 14.0)
        return z - DROP
    todo = [(whole.difference(zone), at)]
    if not zone.is_empty:
        for g, part in pieces:
            mine = g.intersection(zone)
            if not mine.is_empty:
                # What a road of another height takes there is not its own.
                q = np.array(shapely.point_on_surface(mine).coords[0])
                others = [o.buffer(.7) for o, p in pieces if p is not part and o.intersects(mine) and abs(_height(p, q) - _height(part, q)) > .5]
                todo.append((mine.difference(shapely.union_all(others)), lambda x, y, part=part: part.height(shapely.line_locate_point(part.line, shapely.points(x, y))) - DROP))
    # ring.cut has made the lanes themselves as high as they should be. A triangle that reached from there to the edge of a lower road beside it took its height, and the whole lane leant over.
    tree, parts = ring.in_lane()
    lanes = shapely.union_all([tree.geometries[k] for k in tree.query(frame, predicate="intersects") if parts[k].level == GROUND])
    quad, normal, kind, pos, of_pos = t["quad"], t["quad_normal"], t["quad_kind"], t["pos"], t["kind"]
    shapely.prepare(lanes)

    def meeting(height):
        """The same heights, but those of the lanes along their edge, where they are only a little different: a step of 3 cm there showed as a dark line."""
        def even(x, y):
            z = np.array(height(x, y), float)
            k = np.flatnonzero(shapely.dwithin(lanes, shapely.points(x, y), .06))
            if len(k):
                lane = at(x[k], y[k])
                z[k] = np.where(np.abs(lane - z[k]) < .2, lane, z[k])
            return z
        return even
    before, edge = len(quad), shapely.box(*core).boundary.buffer(1.5)
    inside, done = whole.buffer(-.03).difference(out).intersection(frame), shapely.Polygon()
    for region, height in todo:
        # They share their borders: hairlines left between two of them stood along the parapet like scraps of a curb.
        region = region.buffer(.15, join_style="mitre").buffer(-.15, join_style="mitre").intersection(inside).difference(done)
        region = shapely.union_all([g for g in shapely.get_parts(region) if g.geom_type == "Polygon" and g.area > .02])
        done = done.union(region)
        if region.is_empty:
            continue
        # Only what is low: the wall of a cutting holds up the road above.
        shapely.prepare(region)
        k = np.flatnonzero(shapely.intersects(region, shapely.linestrings(quad[:, :2, :2])))
        # The wing of a tunnel's mouth below stops under this road, and doesn't look out of it.
        quad = quad.copy()
        for c in (2, 3):
            i = k[shapely.contains_xy(region.buffer(.8), *quad[k, c, :2].T)]
            if len(i):
                z = height(*quad[i, c, :2].T)
                i, z = (v[(quad[i, c, 2] > z - .04) & (quad[i, c, 2] < z + .6) & (quad[i, 3 - c, 2] < z - 1.5)] for v in (i, z))
                quad[i, c, 2] = z - .05
        z = height(*quad[k, :2, :2].mean(axis=1).T)
        k = k[(quad[k, 2:, 2].max(axis=1) < z + 2.0) & (quad[k, :2, 2].min(axis=1) > z - 1.0)]
        rest = np.ones(len(quad), bool)
        rest[k] = False
        low = ring.opened_up(quad[k], normal[k], kind[k], region, lambda x, y: (np.full(len(x), -1e3), np.full(len(x), 1e3)))
        beside = region.difference(lanes).buffer(-.02).buffer(.02, join_style="mitre")
        pos, of_pos, q = ring.smooth(pos, of_pos, beside, meeting(height), None, 2.0, paint=G.STREET, edge=edge, least=-1.5, also=lambda kinds: np.ones(len(kinds), bool))         # all of it, however little it is off
        # Splinters, too small to be cut.
        k = np.flatnonzero(~np.isin(of_pos, (G.STREET, G.LANE, G.BRIDGE)))
        k = k[shapely.contains_xy(region, *pos[k][..., :2].mean(axis=1).T)]
        near_ = np.abs(pos[k][..., 2].mean(axis=1) - height(*pos[k][..., :2].mean(axis=1).T)) < .4 if len(k) else k
        of_pos = of_pos.copy()
        of_pos[k[near_] if len(k) else k] = G.STREET
        quad, normal, kind = (np.concatenate(v) for v in ((quad[rest], low[0], q), (normal[rest], low[1], ring.standing(q)), (kind[rest], low[2], np.full(len(q), G.CURB, kind.dtype))))
    # Where two of them meet, each has closed the step up to what the other one had still to level.
    if not done.is_empty:
        middle_ = done.buffer(.02).buffer(-.05)
        k = np.flatnonzero((kind == G.CURB) & (np.ptp(quad[..., 2], axis=1) < .6))
        k = k[shapely.contains_xy(middle_, *quad[k, :2, :2].mean(axis=1).T)] if len(k) else k
        quad, normal, kind = (np.delete(v, k, axis=0) for v in (quad, normal, kind))
    log("  between the parapets of the ring road %d upright pieces became %d" % (before, len(quad)))
    return {**t, "quad": quad, "quad_normal": normal, "quad_kind": kind, "pos": pos, "kind": of_pos}


def shored(t, area, levels, network, log=print):
    """Closes the walls of the cuttings where the ground beside a road is higher and nothing holds it up: ring.cut takes out whatever stands in a road, and a wall that wanders over its edge was left
    in tatters, with a view under the city. t: the triangles of terrain.build."""
    import ground as G
    frame = shapely.box(*area)
    near = _tree().query(frame, predicate="intersects")
    places = []
    for k in near:
        g, part = _pieces()[k]
        for ring_ in shapely.get_parts(shapely.orient_polygons(g).boundary):
            c = shapely.get_coordinates(shapely.segmentize(ring_, BIT))
            a, b = c[:-1], c[1:]
            long = np.hypot(*(b - a).T)
            ok = (long > .02) & shapely.contains_xy(frame, *((a + b) / 2).T)
            a, b, n = a[ok], b[ok], (np.column_stack([b[:, 1] - a[:, 1], a[:, 0] - b[:, 0]]) / np.maximum(long, 1e-6)[:, None])[ok]
            if len(a):
                # Along its sides only, not across it at its ends.
                on = shapely.line_locate_point(part.line, shapely.points((a + b) / 2))
                u, v = (shapely.get_coordinates(shapely.line_interpolate_point(part.line, np.clip(on + e, 0, part.line.length))) for e in (-1, 1))
                ok = np.abs(((v - u) * n).sum(axis=1)) < .5 * np.maximum(np.hypot(*(v - u).T), 1e-6)
                a, b, n = a[ok], b[ok], n[ok]
            if len(a):
                za, zb = (np.array([_height(part, q) for q in e]) - DROP for e in (a, b))
                places.append(np.column_stack([a, b, n, za, zb]))
    if not places:
        return t
    p = np.concatenate(places)
    m, n, z = (p[:, :2] + p[:, 2:4]) / 2, p[:, 4:6], p[:, 6:8].mean(axis=1)
    up = np.min([levels.at(np.zeros(len(p), int), *(m + n * v).T) for v in (.9, 1.6)], axis=0)
    some = np.flatnonzero(up - z > 1.0)
    some = some[[not goes_on(m[k] + n[k] * .5, z[k]) for k in some]] if len(some) else some
    if not len(some):
        return t
    # What closes the drop there, seen from the road.
    q = t["quad"]
    tri, facing = np.concatenate([q[:, [0, 1, 2]], q[:, [0, 2, 3]], t["pos"]]), np.concatenate([t["quad_normal"][:, :2], t["quad_normal"][:, :2], np.full((len(t["pos"]), 2), np.nan)])
    low, high = tri.min(axis=1), tri.max(axis=1)
    tri, facing, low, high = (v[(high - low)[:, 2] > .3] for v in (tri, facing, low, high))
    tree = shapely.STRtree(shapely.box(*low[:, :2].T, *high[:, :2].T))
    rays = shapely.linestrings(np.stack([m[some] - n[some] * .8, m[some] + n[some] * 2.0], axis=1))
    i, j = tree.query(rays, predicate="intersects")
    toward = np.isnan(facing[j, 0]) | ((facing[j] * n[some[i]]).sum(axis=1) < .1)
    i, j = i[toward], j[toward]
    open_ = np.zeros(len(some), bool)
    for f in (.15, .35, .55, .75, .92):
        o = np.column_stack([m[some] - n[some] * .8, z[some] + f * (up - z)[some]])[i]
        d = np.column_stack([n[some] * 2.8, np.zeros(len(some))])[i]
        v0, e1, e2 = tri[j, 0], tri[j, 1] - tri[j, 0], tri[j, 2] - tri[j, 0]
        h = np.cross(d, e2)
        det = (e1 * h).sum(axis=1)
        det = np.where(np.abs(det) < 1e-9, np.nan, det)
        u = ((o - v0) * h).sum(axis=1) / det
        w = np.cross(o - v0, e1)
        v, s = (d * w).sum(axis=1) / det, (e2 * w).sum(axis=1) / det
        hit = (u > -.02) & (v > -.02) & (u + v < 1.02) & (s >= 0) & (s <= 1)
        open_ |= np.bincount(i[hit], minlength=len(some)) == 0
    # 2 m behind the wall on both sides: one looks past its end. Holes that lie close together get one wall: patches between the remains of the old one looked like a row of slabs.
    holes = np.zeros(len(p) + 60, bool)
    holes[(some[open_][:, None] + 30 + np.arange(-4, 5)).ravel()] = True
    open_ = ndimage.binary_closing(holes, np.ones(25))[some + 30]
    k = some[open_]
    if not len(k):
        return t
    # A tunnel has walls of its own, and nothing may reach up into a road above. Never where cars drive, on whatever road.
    spans, spots = _spans()[1], shapely.linestrings(np.stack([p[k, :2], p[k, 2:4]], axis=1))
    ways = [LineString(np.asarray(w["points"])[:, :2]) for u in ("lanes", "turns") for w in network[u] if len(w["points"]) > 1]
    ways = np.array(ways, dtype=object)
    ways = ways[shapely.intersects(ways, frame.buffer(5))]
    bad = np.zeros(len(k), bool)
    bad[spans.query(spots, predicate="dwithin", distance=.6)[0]] = True
    bad[shapely.STRtree(ways).query(spots, predicate="dwithin", distance=1.6)[0]] = True
    k = k[~bad]
    driven = ring.driven(network["lanes"], network["turns"], frame.buffer(5))
    k = np.array([i for i in k if not (driven(p[i, :2], p[i, 2:4], z[i]) or driven(p[i, :2] - n[i] * 1.5, p[i, 2:4] - n[i] * 1.5, z[i]) and driven(p[i, :2] + n[i] * .5, p[i, 2:4] + n[i] * .5, z[i]))], int)
    if not len(k):
        return t
    log("  %.0f m of walls closed beside the ring road" % np.hypot(*(p[k, 2:4] - p[k, :2]).T).sum())
    a, b = p[k, :2], p[k, 2:4]
    top = [levels.at(np.zeros(len(k), int), *(e + n[k] * 1.2).T) for e in (a, b)]
    top = [np.where(np.isnan(h) | (h < up[k] - .5), up[k], h) for h in top]
    new = np.stack([np.column_stack([b, p[k, 7] - .5]), np.column_stack([a, p[k, 6] - .5]), np.column_stack([a, top[0]]), np.column_stack([b, top[1]])], axis=1)
    # What is left of the old one before it goes.
    front = shapely.union_all([shapely.Polygon([a[i] - n[k[i]] * .03, b[i] - n[k[i]] * .03, b[i] - n[k[i]] * .9, a[i] - n[k[i]] * .9]) for i in range(len(k))])
    front = front.buffer(.05, join_style="mitre").buffer(-.05, join_style="mitre")
    foot = shapely.STRtree(shapely.linestrings(np.stack([a, b], axis=1)))
    height = lambda x, y: z[k][foot.nearest(shapely.points(x, y))]
    shapely.prepare(front)
    j = np.flatnonzero(shapely.intersects(front, shapely.linestrings(q[:, :2, :2])))
    j = j[q[j, 2:, 2].max(axis=1) > height(*q[j, :2, :2].mean(axis=1).T) + .3] if len(j) else j
    kept = np.ones(len(q), bool)
    kept[j] = False
    rest = ring.opened_up(q[j], t["quad_normal"][j], t["quad_kind"][j], front, lambda x, y: (np.full(len(x), -1e3), np.full(len(x), 1e3))) if len(j) else (q[j], t["quad_normal"][j], t["quad_kind"][j])
    j = np.flatnonzero((t["kind"] == G.WALL) & shapely.contains_xy(front.buffer(.1), *t["pos"].mean(axis=1)[:, :2].T))
    j = j[(t["pos"][j, :, 2].min(axis=1) > height(*t["pos"][j].mean(axis=1)[:, :2].T) + .5) & np.all([shapely.contains_xy(front.buffer(.15), *t["pos"][j, c, :2].T) for c in range(3)], axis=0)] if len(j) else j
    t = {**t, "pos": np.delete(t["pos"], j, axis=0), "kind": np.delete(t["kind"], j), "quad_normal": np.concatenate([t["quad_normal"][kept], rest[1]]), "quad_kind": np.concatenate([t["quad_kind"][kept], rest[2]])}
    q = np.concatenate([q[kept], rest[0]])
    # And the floor up to there, a hair below the road.
    dry = np.array([not driven(p[i, :2] - n[i] * .6, p[i, 2:4] - n[i] * .6, z[i]) for i in k])                      # where cars drive that close there is a floor
    c, d = a - n[k] * 1.5, b - n[k] * 1.5
    floor = np.stack([np.column_stack([e, h - .02]) for e, h in ((a, p[k, 6]), (b, p[k, 7]), (d, p[k, 7]), (c, p[k, 6]))], axis=1)[dry][:, [[0, 1, 2], [0, 2, 3]]].reshape(-1, 3, 3)
    turn = np.linalg.det(floor[:, 1:, :2] - floor[:, :1, :2]) < 0
    floor[turn] = floor[turn][:, ::-1]
    t = {**t, "pos": np.concatenate([t["pos"], floor]), "kind": np.concatenate([t["kind"], np.full(len(floor), G.STREET, t["kind"].dtype)])}
    return {**t, "quad": np.concatenate([q, new]), "quad_normal": np.concatenate([t["quad_normal"], ring.standing(new)]), "quad_kind": np.append(t["quad_kind"], np.full(len(new), G.WALL, t["quad_kind"].dtype))}


def fences(edges, stand, area, kinds, paths, G, looked_up):
    """The railings behind the parapets, where one could climb over from outside: [(a, height, b, height, how high it is)]. edges: what `parapet` drew, stand: the heights to stand on, paths: lines that people walk on."""
    if not edges:
        return np.zeros((0, 7))
    a, b, z, n = (np.array(v) for v in zip(*edges))
    middle_ = (a + b) / 2
    at = lambda q: (np.clip(((area[3] - q[:, 1]) * 2).astype(int), 0, kinds.shape[0] - 1), np.clip(((q[:, 0] - area[0]) * 2).astype(int), 0, kinds.shape[1] - 1))
    ok = np.ones(len(a), bool)
    for off in (.9, 1.8, 2.7, 4.0, 5.5):
        q = middle_ + n * off
        h = looked_up(stand, area, q)
        ok &= (np.abs(h - z.mean(axis=1)) < 1.6) & ~np.isin(kinds[at(q)], (G.HOUSE, G.WATER, G.WALL))
        # Neither between two carriageways nor on the island before a slip road.
        ok &= ~shapely.contains_xy(_corridor(), *q.T)
        for s in ring.decks():
            if s.shape.intersects(shapely.box(*area)):
                ok &= ~shapely.contains_xy(s.shape, *q.T)
    ok &= ~_inside_medians(middle_ + n * 1.5)
    ways = shapely.linestrings(np.stack([a + n * .12, b + n * .12], axis=1))
    ok[np.unique(shapely.STRtree(paths).query(ways, predicate="dwithin", distance=.5)[0])] = False
    # A few metres of it help nobody.
    long, of = np.hypot(*(b - a).T), {}
    for i in np.flatnonzero(ok):
        for q in (a[i], b[i]):
            of.setdefault((round(q[0] * 10), round(q[1] * 10)), []).append(i)
    group = {i: {i} for i in np.flatnonzero(ok)}
    for some in of.values():
        for i in some[1:]:
            if group[i] is not group[some[0]]:
                group[some[0]] |= group[i]
                for j in group[i]:
                    group[j] = group[some[0]]
    out = []
    for i in np.flatnonzero(ok):
        if long[list(group[i])].sum() < 12:
            continue
        p, q = a[i] + n[i] * .12, b[i] + n[i] * .12
        foot = np.clip(looked_up(stand, area, np.array([p, q]) + n[i] * .5), z[i] - 1.6, z[i] + PARAPET - .1)              # at the end of a viaduct one of them can lie on the road below
        out.append((*p, foot[0], *q, foot[1], float((z[i] + FENCE - foot).max())))
    return np.array(out, float).reshape(-1, 7)


def _inside_medians(q):
    on = np.zeros(len(q), bool)
    lines = [LineString(p[:, :2]) for p in between()]
    k = shapely.STRtree(lines).query(shapely.points(q), predicate="dwithin", distance=4.0)
    for i, j in k.T:
        p = between()[j]
        m = np.argmin(np.hypot(*(p[:, :2] - q[i]).T))
        on[i] |= np.hypot(*(p[m, :2] - q[i])) < p[m, 4] / 2 + .5
    return on


# --- What stays out ---------------------------------------------------------------------------------

@functools.cache
def _corridor():
    """The roads on the ground with everything between them, but not the streets that cross above or below."""
    def closed(level):
        shapes = [strip(v, a, b, v.half + .3) for v in roads() for a, b in runs(v.level == level) if b > a]
        return shapely.union_all(shapes).buffer(9, join_style="mitre", mitre_limit=1.5).buffer(-9, join_style="mitre", mitre_limit=1.5)
    return shapely.union_all([closed(GROUND).difference(shapely.union_all([closed(DECK), closed(UNDER)]).buffer(1)), *(strip(v, max(a - 1, 0), min(b + 1, len(v.at) - 1), v.half + .3) for v in roads() for a, b in runs(v.level == GROUND))])


def closed_to_walkers(height, log=print):
    """Where nobody walks: on the roads themselves, and below a viaduct or above a tunnel where that leaves no room to stand. height: that of the ground at places (n, 2)."""
    # A tunnel: up to where the ground stops, which can be further out than its opening.
    places = [(DECK, s.shape, s.field) for s in ring.decks()] + [(UNDER, strip(v, a, b, v.half + .5), ring.Field([ring.Part(v, a, b)])) for v in roads() for a, b in runs(v.level == UNDER) if b > a]
    cells = []
    for level, shape, field in places:
        x0, y0, x1, y1 = shape.bounds
        X, Y = np.meshgrid(np.arange(np.floor(x0 / 2) * 2, x1, 2.0) + 1, np.arange(np.floor(y0 / 2) * 2, y1, 2.0) + 1)
        q = np.column_stack([X.ravel(), Y.ravel()])
        cells.append((level, field, q[shapely.dwithin(shape, shapely.points(q), 1.0)]))
    ground = height(np.concatenate([q for _, _, q in cells]))
    low, k = [], 0
    for level, field, q in cells:
        z = field.height(*q.T, 9.0) - DROP
        up = z - ground[k:k + len(q)]
        bad = (up < HEADROOM) & (up > -2.5) if level == DECK else (up < 2.5) & (up > -3.2)               # a tunnel, right behind its opening
        k += len(q)
        low += [shapely.box(x - 1, y - 1, x + 1, y + 1) for x, y in q[bad]]
    out = shapely.union_all([_corridor().difference(ring.loose().buffer(14)), shapely.union_all(low).buffer(.5, join_style="mitre"), *(Point(652000 + x, 6861800 - y).buffer(4) for x, y in HOLES)])
    log("  closed to people: %.0f ha of the ring road and its slip roads, %.1f ha of them at a low viaduct" % (out.area / 1e4, len(low) * 4 / 1e4))
    return out


class Room:
    """The room that belongs to the roads on decks and to those on the ground of a sheet."""

    def __init__(self, decks):
        self.decks = [(d.shape, d.height) for d in decks]
        self.ground = _corridor()
        shapely.prepare(self.ground)

    def taken(self, q, foot, top, wide):
        """Whether something at the places q (n, 2), from the heights foot to top and `wide` around its middle, stands in that room."""
        q, foot, top, wide = np.asarray(q, float).reshape(-1, 2), np.asarray(foot, float), np.asarray(top, float), np.broadcast_to(wide, len(q))
        out = shapely.contains_xy(self.ground, *q.T)
        p = shapely.points(q)
        for shape, height in self.decks:
            i = np.flatnonzero(~out & shapely.dwithin(shape, p, np.maximum(wide, .01)))
            if not len(i):
                continue
            at = shapely.get_coordinates(shapely.shortest_line(shape, p[i]))[::2]
            z = height(*at.T)
            out[i] = (top[i] > z - 1.4) & (foot[i] < z + 1.0)
        return out

    def trees(self, planted):
        """Which trees reach into it. planted: (x, y, foot, height, width of the crown, ...)."""
        q, foot, tall, half = planted[:, :2], planted[:, 2], planted[:, 3], planted[:, 4] / 2
        out = self.taken(q, foot, foot + tall, half * 1.1 + .2)
        # Beside a road on the ground a crown may reach over it as high as a lorry, but not lower: on a slope below the road it would lie on the lanes.
        p = shapely.points(q)
        i, k = _tree().query(p, predicate="dwithin", distance=np.maximum(half * 1.1 - .4, .9))
        if len(i):
            at = shapely.get_coordinates(shapely.shortest_line(_tree().geometries[k], p[i]))[::2]
            z = ring.ground()[1].height(*at.T, 7.0)
            out[i[(foot[i] + .35 * tall[i] < z + 4.5) & (foot[i] + tall[i] > z - .5)]] = True
        return out
