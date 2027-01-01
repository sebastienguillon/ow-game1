"""The ring road and its slip roads as roads one can drive on, all the way round: for ground.py, terrain.py, overpasses.py, roads.py and bake.py.

The register knows where they run, but its heights are up to 3 m off. Here every piece gets the height of the laser scan where the scan sees it: the ground in the open, the top of a
viaduct. Below a cover the road runs evenly from one mouth to the other. All pieces are solved together, so that they meet where they join. Whatever carries the road takes its height from here:
the ground in the open (`planes`), the decks (`decks`), and the floors of the tunnels, which this file draws (`build`).
"""
import collections
import copy
import functools
import hashlib
import os
import pickle
import sys

import numpy as np
import shapely
from scipy import ndimage, sparse
from scipy.sparse.linalg import spsolve
from scipy.spatial import cKDTree
from shapely.geometry import LineString, Point, Polygon, box

import sources

STEP = 2.0                      # between two heights along a road (m)
RING = ("Boulevard Périphérique Intérieur", "Boulevard Périphérique Extérieur")
LANE = 3.5
SHOULDER = 1.0                  # beside the outer lanes
TILES = (600, 400)              # where the files of the scan begin (m, of every 1000)
GROUND, DECK, UNDER, CLOSED = range(4)              # what carries the road. CLOSED: a tunnel without a mouth, which leads out of the map
# The Quai de Bercy between the motorway and the streets, below the bridges and the slip roads: ordinary streets in the register.
MORE = {"TRONROUT%016d" % n for n in (205656, 204889, 230033118, 230033124, 205657, 205660, 205638, 205639, 206229, 206228, 205652, 205636, 205662, 204885, 204884, 238903517)}
# Lanes added since: the fifth of the motorway through the Bois de Vincennes (2005), where they lay inside those of the other direction. A slip road at Auteuil has room for one.
LANES = {"TRONROUT0000000000207441": 4, "TRONROUT0000000247263472": 4, "TRONROUT0000000357552976": 1}
# The first metres of pieces that the register has on the ground, though the viaduct goes on: their embankment stood in the road below. Rue du Chemin de Fer, and a slip road beside Avenue Pierre de Coubertin.
ON_DECK = {"TRONROUT0000000000176946": 9.5, "TRONROUT0000000004412494": 8.0}
OPEN = {"TRONROUT0000000000206560", "TRONROUT0000000130877693"}               # below a cover of today, but an open ramp then


SHORT = {"TRONROUT0000000000182757"}                                         # begins on a viaduct that the register has on the ground: without the scan's heights it came out half a metre above the street

# Turns drawn by hand, in metres of the game's map: the last point is where the lane they lead to begins instead.
# By itself the one onto the slip road at the Porte Maillot swung out around the corner of a parapet and came back in a bend of 2 m, too tight for a car.
# The two in the Bois de Boulogne passed 1.3 m from the wall outside their bend, and nearly every car scraped along it.
EASED = [
    [(-4702.85, -2847.78), (-4704.2, -2848.0), (-4705.6, -2848.25), (-4707.0, -2847.75), (-4708.4, -2846.6), (-4709.6, -2845.0), (-4710.4, -2843.3)],
    [(-6179.25, -610.82), (-6176.87, -613.02), (-6174.56, -614.96), (-6172.29, -616.66), (-6170.09, -618.11), (-6167.95, -619.31), (-6165.88, -620.26), (-6163.87, -620.97), (-6161.92, -621.35), (-6160.08, -621.59), (-6158.29, -621.57), (-6156.60, -621.26),
     (-6155.03, -620.66), (-6153.61, -619.77), (-6152.35, -618.61), (-6151.20, -617.27), (-6150.06, -615.83), (-6148.93, -614.19), (-6147.90, -612.30), (-6146.96, -610.18), (-6145.97, -607.84), (-6144.78, -605.33), (-6143.83, -602.50)],
    [(-6181.40, -613.57), (-6179.12, -615.69), (-6176.89, -617.59), (-6174.70, -619.25), (-6172.56, -620.68), (-6170.48, -621.89), (-6168.45, -622.87), (-6166.48, -623.62), (-6164.56, -624.15), (-6162.71, -624.45), (-6160.92, -624.53), (-6159.20, -624.39),
     (-6157.54, -624.02), (-6155.96, -623.43), (-6154.44, -622.62), (-6153.05, -621.54), (-6151.87, -620.13), (-6150.89, -618.46), (-6149.92, -616.69), (-6148.85, -614.86), (-6147.85, -612.79), (-6146.94, -610.50), (-6145.99, -608.04), (-6144.79, -605.40),
     (-6143.83, -602.50)],
]


class Piece:
    """A piece of the register between two joints."""

    def __init__(self, ident, c, p):
        self.id, self.p, self.raw = ident, p, c
        self.line = LineString(c[:, :2])
        n = max(int(np.ceil(self.line.length / STEP)), 2)
        self.at = np.linspace(0, self.line.length, n + 1)
        self.xy = shapely.get_coordinates(shapely.line_interpolate_point(self.line, self.at))
        s = np.append(0, np.cumsum(np.hypot(*np.diff(c[:, :2], axis=0).T)))
        self.known = np.interp(self.at, s, c[:, 2])                     # the register's height
        d = np.gradient(self.xy, axis=0)
        self.way = d / np.hypot(*d.T)[:, None]
        self.left = np.column_stack([-self.way[:, 1], self.way[:, 0]])
        self.ring = p["cpx_toponyme_route_nommee"] in RING
        self.lanes = LANES.get(ident, int(p["nombre_de_voies"] or 1))
        self.half = max(self.lanes * LANE, p["largeur_de_chaussee"] or 0) / 2 + SHOULDER
        self.level = np.full(len(self.at), GROUND)
        self.gates = []                                                 # (number of the point, arch): where it goes through one
        self.knots = key(self.xy[0]), key(self.xy[-1])                  # where it begins and ends in the register

    def height(self, s):
        return np.interp(s, self.at, self.z)


STEP_OF = lambda v: v.at[-1] / (len(v.at) - 1)


key = lambda q: (round(float(q[0]), 1), round(float(q[1]), 1))


def scan(kind, xy):
    """The laser scan at these places."""
    out, tile = np.full(len(xy), np.nan), np.floor((xy - TILES) / 1000).astype(int) * 1000 + TILES
    for x, y in np.unique(tile, axis=0):
        s = (tile[:, 0] == x) & (tile[:, 1] == y)
        path = "%s/%s_%d_%d.bil" % (sources.RAW, kind, x, y)
        try:
            a = np.memmap(path, "<f4", "r").reshape(2000, 2000)
        except FileNotFoundError:
            continue
        out[s] = a[np.clip(((y + 1000 - xy[s, 1]) * 2).astype(int), 0, 1999), np.clip(((xy[s, 0] - x) * 2).astype(int), 0, 1999)]
    out[(out < -90) | (out > 9000)] = np.nan
    return out


def register(outline):
    """The motorways and slip roads that hang together with the ring road, a little further than the map."""
    import ground as G
    near = outline.buffer(900)
    shapely.prepare(near)
    sources.look_at([int(v) for v in near.bounds], 0)
    all_ = []
    for g, p in sources.layer("troncon_de_route"):
        if (p["nature"] in ("Type autoroutier", "Bretelle") or p["cleabs"] in MORE) and p["cleabs"] not in G.GONE and not p["fictif"] and near.intersects(shapely.force_2d(shapely.geometry.shape(g))):
            all_.append(Piece(p["cleabs"], shapely.get_coordinates(shapely.geometry.shape(g), include_z=True), p))
    at = collections.defaultdict(list)
    for k, v in enumerate(all_):
        for q in v.knots:
            at[q].append(k)
    seen = {k for k, v in enumerate(all_) if v.ring}
    todo = list(seen)
    while todo:
        v = all_[todo.pop()]
        for q in v.knots:
            for j in at[q]:
                if j not in seen:
                    seen.add(j)
                    todo.append(j)
    return [all_[k] for k in sorted(seen)]


def mouths():
    import ground as G
    return G.MOUTHS + G.ARCHES


def below(pieces):
    """The arches on the way: {piece: [(metres from its start, whether one comes out of the dark there, height of the road or None, number of the arch)]}."""
    tree = shapely.STRtree([v.line for v in pieces])
    seen, more = collections.defaultdict(list), []
    for m, (line, wide, _, floor) in enumerate(mouths()):
        a, b = (np.array(q) for q in (line.coords[0], line.coords[-1]))
        d = (b - a) / np.hypot(*(b - a))
        n, c = np.array([-d[1], d[0]]), (a + b) / 2                   # the road in the open lies on this side
        best, all_ = None, []
        for k in tree.query(Point(c), predicate="dwithin", distance=wide / 2 + 3):
            v = pieces[k]
            s = v.line.project(Point(c))
            i = min(int(round(s / STEP_OF(v))), len(v.at) - 1)
            slant, off = float(v.way[i] @ n), float(np.hypot(*(v.xy[i] - c)))
            if abs(slant) > .3 and (wide > 8 or off < 3.3):               # others are the ends of streets
                all_.append((off, k, s, slant > 0, m))
                off += 4 * (v.ring != (wide > 8))                         # the wide ones are the ring's, unless another road runs through the middle
                if best is None or off < best[0]:
                    best = off, k, s, slant > 0
        if best:
            seen[best[1]].append((best[2], best[3], floor, m))
            more += [q for q in all_ if q[1] != best[1] and wide > 8 and q[0] < wide / 2 - 1.5 and not pieces[q[1]].ring]
    for _, k, s, out, m in more:                                    # a slip road that leaves the ring in the dark or right behind goes through the same arch
        if pieces[k].p["position_par_rapport_au_sol"][0] == "-" and all(abs(s - q[0]) > 8 for q in seen[k]):
            seen[k].append((s, out, None, m))
    return seen


@functools.cache
def whole():
    """Worked out once (20 s) and kept in the work folder, until one of the tables changes."""
    import bake
    import ground as G
    state = hashlib.sha1(repr((bake.SHEETS, sorted(n for n in os.listdir(sources.RAW) if n.startswith("M")))).encode())
    for m in (sys.modules[__name__], G, G.west, G.south, G.north_east, G.woods, G.outer_towns, G.outer_towns.outer_bridges):
        with open(m.__file__, "rb") as f:
            state.update(f.read())
    path = os.path.join(sources.RAW, "ring.pickle")
    try:
        with open(path, "rb") as f:
            of, *found = pickle.load(f)
        if of == state.hexdigest():
            return met(found)
    except (OSError, EOFError):
        pass
    pieces = register(bake.OUTLINE)
    found = pieces, solve(pieces)
    with open(path + str(os.getpid()), "wb") as f:
        pickle.dump((state.hexdigest(), *found), f)
    os.replace(path + str(os.getpid()), path)
    return met(found)


def met(found):
    """Lets the slip roads begin and end at the height of the streets there (`meet_streets`): their own begins up to 0.7 m above or below, and cars ran against that step or fell off beside it."""
    path = os.path.join(sources.RAW, "ring_ends.pickle")
    if os.path.exists(path):
        with open(path, "rb") as f:
            heights_ = pickle.load(f)
        for v in found[0]:
            for e in (0, 1):
                if (v.id, e) in heights_:
                    off = heights_[v.id, e] + DROP - v.z[-e]
                    if .04 < abs(off) < 2.5:
                        away = v.at if e == 0 else v.at[-1] - v.at
                        u = np.clip(away / min(max(abs(off) / GENTLY, 8.0), v.at[-1]), 0, 1)
                        v.z = v.z + off * (1 - u * u * (3 - 2 * u))
    return found


def roads():
    """All pieces with their heights and what carries them."""
    return whole()[0]


def opened():
    """The arches of `mouths` that one drives through."""
    return whole()[1]


def straighten(pieces):
    """The register draws bends as corners. Rounds them, by a few decimetres: a car at 80 km/h would brake for each."""
    first, ends, index, bend = net(pieces)
    n, raw = first[-1], np.concatenate([v.xy for v in pieces])
    held_ = np.ones(n)
    for some in ends.values():
        if len(some) == 1:                                        # it meets a street here
            (k, e), = some
            held_[first[k + 1] - 1 if e else first[k]] = 1e5
    H = sparse.csr_matrix((held_, (np.arange(n), index)), (n, n))
    A = (H.T @ H + 150 * bend.T @ bend + sparse.diags(np.where(index == np.arange(n), 1e-9, 1.0))).tocsc()
    xy = np.column_stack([spsolve(A, H.T @ (held_ * raw[:, c]))[index] for c in (0, 1)])
    for k, v in enumerate(pieces):
        v.xy = xy[first[k]:first[k + 1]]
        v.line = LineString(v.xy)
        v.at = np.append(0, np.cumsum(np.hypot(*np.diff(v.xy, axis=0).T)))
        d = np.gradient(v.xy, axis=0)
        v.way = d / np.hypot(*d.T)[:, None]
        v.left = np.column_stack([-v.way[:, 1], v.way[:, 0]])


def net(pieces):
    """What the two equations have in common: where each piece begins in the list of all places, which ends meet, the place that stands for each, and the matrix of second differences."""
    first = np.cumsum([0] + [len(v.at) for v in pieces])
    n = first[-1]
    # The ends that meet are one.
    ends = collections.defaultdict(list)
    for k, v in enumerate(pieces):
        for e in (0, 1):
            ends[v.knots[e]].append((k, e))
    index = np.arange(n)
    for q, some in ends.items():
        i = [first[k + 1] - 1 if e else first[k] for k, e in some]
        index[i] = i[0]
    # Second differences along every piece, and across every joint to the piece that goes on straight.
    rows = [np.stack([np.arange(a, b - 2), np.arange(a + 1, b - 1), np.arange(a + 2, b)], axis=1) for a, b in zip(first[:-1], first[1:]) if b - a > 2]
    joints = []
    for some in ends.values():
        for a, (k, e) in enumerate(some):
            for l, f in some[a + 1:]:
                u, w = (pieces[m].way[-1 if g else 0] * (-1 if g else 1) for m, g in ((k, e), (l, f)))              # both away from the joint
                if u @ w < -.9:
                    joints.append([first[k + 1] - 2 if e else first[k] + 1, first[k + 1] - 1 if e else first[k], first[l + 1] - 2 if f else first[l] + 1])
    D = index[np.concatenate(rows + [np.array(joints).reshape(-1, 3)])]
    m = np.arange(len(D))
    bend = sparse.csr_matrix((np.tile([1.0, -2.0, 1.0], len(D)), (np.repeat(m, 3), D.ravel())), (len(D), n))
    return first, ends, index, bend


def side_by_side(pieces, first):
    """Where the lanes of two roads lie on each other or touch, beside a joint or where a third lane begins: (places of the one, of the other, how much this counts from 0 to 1)."""
    xy, way = np.concatenate([v.xy for v in pieces]), np.concatenate([v.way for v in pieces])
    of = np.repeat(np.arange(len(pieces)), np.diff(first))
    half = np.array([min(v.lanes * LANE / 2, v.half) for v in pieces])[of]
    i, j = cKDTree(xy).query_pairs(2 * half.max(), output_type="ndarray").T
    away = xy[j] - xy[i]
    ok = (of[i] != of[j]) & (np.abs((way[i] * way[j]).sum(axis=1)) > .9) & (np.abs((away * way[i]).sum(axis=1)) <= STEP * .51)
    i, j, away = i[ok], j[ok], away[ok]
    much = np.clip((half[i] + half[j] - np.hypot(*away.T)) / 1.5, 0, 1)
    return i[much > 0], j[much > 0], much[much > 0]


def solve(pieces):
    """Heights for all of them. Returns the arches that are open."""
    straighten(pieces)
    first, ends, index, bend = net(pieces)
    n = first[-1]
    # What the scan sees.
    xy, left = np.concatenate([v.xy for v in pieces]), np.concatenate([v.left for v in pieces])
    across = (-2.4, -1.2, 0.0, 1.2, 2.4)
    low, top = (np.nanmedian([scan(kind, xy + left * w) for w in across], axis=0) for kind in ("MNT", "MNS"))
    known = np.concatenate([v.known for v in pieces])
    pos = np.concatenate([np.full(len(v.at), int(v.p["position_par_rapport_au_sol"])) for v in pieces])
    # Where the register has a viaduct at street level.
    import ground as G
    pos[(pos == 0) & (shapely.contains_xy(G.west.VIADUCT, xy) | np.concatenate([np.full(len(v.at), int(v.id[8:]) in G.south.VIADUCT) for v in pieces]))] = 1
    pos[np.concatenate([v.at < ON_DECK.get(v.id, 0) for v in pieces])] = 1
    pos[np.concatenate([np.full(len(v.at), v.id in SHORT) for v in pieces]) & (known - low > 3)] = 1
    level = np.full(n, GROUND)
    height, sure = low.copy(), np.where(np.abs(top - low) < .5, 1.0, .1)
    high = pos > 0
    height[high], sure[high], level[high] = top[high], np.where(np.abs(top - low) < .5, 1.0, .7)[high], DECK
    slip = np.concatenate([np.full(len(v.at), v.p["nature"] == "Bretelle") for v in pieces])
    sure[(pos < 0) & ~(slip & (np.abs(low - known) < 1) & (np.abs(top - low) < .5))] *= .1               # the scan may have the cover
    sure[np.isnan(height)] = 0
    arches = below(pieces)
    fixed = []
    through = follow(pieces, first, ends, arches, level, sure, fixed)
    height[np.isnan(height)] = 0
    for i, floor in fixed:
        height[i], sure[i] = floor, 1.0
    # Below a roof that is younger than 1984 the scan has the roof.
    for region, floor in G.outer_towns.SLIPS:
        inside = shapely.contains_xy(region, xy)
        height[inside], sure[inside] = floor(*xy[inside].T), 1.0
    alone = sparse.diags(np.where(index == np.arange(n), 1e-9, 1.0))
    a, b, much = side_by_side(pieces, first)
    same = level[a] == level[b]
    a, b, much = a[same], b[same], much[same]
    z, near = None, np.ones(n)
    for stiff, limit in ((3e4, None), (3e4, 1.5), (1e4, 1.0), (3e3, .7), (1e3, .5), (1e3, .4), (1e3, .4)):
        w = sure * near
        H = sparse.csr_matrix((w, (np.arange(n), index)), (n, n))
        # Lanes beside each other are one surface, unless one of the two roads passes above the other.
        one = 2 * much * (0 if z is None else np.abs(z[a] - z[b]) < 2.6)
        E = sparse.csr_matrix((np.concatenate([one, -one]), (np.tile(np.arange(len(a)), 2), np.concatenate([index[a], index[b]]))), (len(a), n))
        z = spsolve((H.T @ H + E.T @ E + stiff * bend.T @ bend + alone).tocsc(), H.T @ (w * height))[index]
        off = np.abs(z - height)
        near = 1 / np.sqrt(np.maximum(off, .05)) if limit is None else np.clip(1 - (off / limit / 2) ** 2, .02, 1) if limit > 1 else np.where(off < limit * 2, np.clip(1 - (off / limit / 2) ** 2, 0, 1), .01)
    for k, v in enumerate(pieces):
        s = slice(first[k], first[k + 1])
        v.z, v.low, v.top, v.level, v.sure, v.fit = z[s], low[s], top[s], level[s].copy(), sure[s], near[s]
        if v.p["position_par_rapport_au_sol"][0] == "-" and v.id not in OPEN:
            dug = shapely.contains_xy(shapely.union_all(G.south.TRENCHES + G.north_east.TRENCHES + G.outer_towns.TRENCHES), v.xy)
            v.level[(v.level == GROUND) & ~dug & (np.abs(np.nan_to_num(v.low, nan=1e3) - v.z) > 1.5)] = CLOSED
            for a, b in runs(v.level == CLOSED):                    # a single place is a wall across the road or a sign, not a cover
                if b - a < 2:
                    v.level[a:b + 1] = GROUND
        # What the register has on the ground, but the scan far above it.
        for a, b in runs((v.level == GROUND) & (v.low < v.z - 1.5) & (np.abs(v.top - v.z) < .6)):
            if b - a > 2:
                v.level[a:b + 1] = DECK
    bridge(pieces)
    join(pieces)
    return through


def join(pieces):
    """A few metres of ground between two viaducts would rise as a hump under them: they are part of the viaduct."""
    at = collections.defaultdict(list)
    for v in pieces:
        for e in (0, 1):
            at[v.knots[e]].append((v, e))
    end = lambda v, e: v.level[-1 if e else 0]
    for v in pieces:
        for a, b in runs(v.level == GROUND):
            if b - a < 12:
                sides = [[v.level[a - 1]] if a else [end(w, e) for w, e in at[v.knots[0]] if w is not v], [v.level[b + 1]] if b < len(v.at) - 1 else [end(w, e) for w, e in at[v.knots[1]] if w is not v]]
                if all(DECK in q for q in sides):
                    v.level[a:b + 1] = DECK


def bridge(pieces):
    """Where two roads cross that both lie on the ground, the upper one is on a bridge. The scan often calls its deck the ground.
    Only their lanes count: a slip road that climbs along a wall beside the motorway lies on the ground."""
    parts = [(v, a, b, strip(v, a, b, v.lanes * LANE / 2 - .1)) for v in pieces for a, b in runs(v.level == GROUND) if b > a and v.p["position_par_rapport_au_sol"][0] != "-"]
    tree = shapely.STRtree([q[3] for q in parts])
    for i, j in zip(*tree.query(tree.geometries, predicate="intersects")):
        if i < j:
            (v, _, _, g), (w, _, _, h) = parts[i], parts[j]
            p = shapely.points(shapely.get_coordinates(shapely.segmentize(shapely.intersection(g, h), 3.0)))
            s, t = shapely.line_locate_point(v.line, p), shapely.line_locate_point(w.line, p)
            over = v.height(s) - w.height(t)
            for u, at, some in ((v, s, over > 1.5), (w, t, over < -1.5)):
                if some.any():
                    a, b = (int(q / STEP_OF(u)) for q in (max(at[some].min() - 5, 0), min(at[some].max() + 5, u.at[-1])))
                    u.level[a:b + 1] = np.where(u.level[a:b + 1] == GROUND, DECK, u.level[a:b + 1])


def follow(pieces, first, ends, arches, level, sure, fixed):
    """From every arch into the dark, until the arch where the road comes out again. Returns the arches that one drives through."""
    stops, through = {}, set()
    for k, some in arches.items():
        for s, out, floor, a in some:
            i = first[k] + int(round(s / STEP_OF(pieces[k])))
            stops.setdefault(k, []).append((i, out, a))
            pieces[k].gates.append((i - first[k], a))
            if floor is not None:
                fixed.append((i, floor))
    for k, some in arches.items():
        for s, out, floor, arch in some:
            step = -1 if out else 1                                 # which way it gets dark
            todo, seen, good = [(k, first[k] + int(round(s / STEP_OF(pieces[k]))), step, 0.0, ())], set(), False
            while todo:
                m, i, d, far, way = todo.pop()
                if (m, i, d) in seen or far > 700:
                    continue
                seen.add((m, i, d))
                mine = [q for q, o, _ in stops.get(m, ()) if (q - i) * d >= (0 if way else 1) and o == (d > 0)]
                last = min(mine, key=lambda q: (q - i) * d) if mine else first[m + 1] - 1 if d > 0 else first[m]
                if any(0 < (q - i) * d < (last - i) * d and o != (d > 0) for q, o, _ in stops.get(m, ())):
                    continue                                    # it is in the open already, and an arch is missing
                way += ((min(i, last), max(i, last)),)
                far += abs(last - i) * STEP
                if mine:
                    good = True
                    through |= {arch, *(a for q, _, a in stops[m] if q == last)}
                    for a, b in way:
                        level[a:b + 1] = UNDER
                        sure[a + 1:b] = 0
                    continue
                e = 1 if d > 0 else 0
                here = pieces[m].way[-1 if e else 0] * d
                for l, f in ends[pieces[m].knots[e]]:
                    if l != m and pieces[l].way[-1 if f else 0] @ here * (-1 if f else 1) > .5:
                        todo.append((l, first[l + 1] - 1 if f else first[l], -1 if f else 1, far, way))
            if not good:
                x, y = pieces[k].xy[int(round(s / STEP_OF(pieces[k])))]
                print("  WARNING: no way out of the tunnel at game position %.0f, %.0f (%s)" % (x - 652000, 6861800 - y, "ring" if pieces[k].ring else "slip road"))
    return through


# --- Heights beside the middle line -----------------------------------------------------------------

FACE = .42                      # from the middle of a wall with an arch to its outer face
HIGH = 5.0                      # the room above the road in a tunnel, and what must be left of it where the street above lies low
LOW = 3.7
BEFORE = 4.0                    # so far before the arch in our tables the wall of an opening may stand, and the ground is the road
OUTSIDE = 14.0                  # and so far the ground before it is made level with the road where it is a little off
ASTRIDE = 2.0                   # half the room that a car takes on its way from one road to the next
WEDGE = 1.2                     # half the width of what is levelled between two lanes
AT_LEAST = 1.1                  # from the middle of a car's way to a parapet
DROP = .07                      # the roadway lies so much below the height of the scan, as all streets do (terrain.RAISED)


GENTLY = .06                    # how steeply a slip road goes down or up to the street that it meets
PAST = 4.5                      # so far beyond its end a road still has a say (m)


class Field:
    """The height of some pieces at any place on them. Where two overlap, it goes over from one to the other."""

    def __init__(self, pieces, apart=1.2):
        self.pieces, self.apart = pieces, apart               # apart: two roads that differ by more have nothing to do with each other (m)
        self.tree = shapely.STRtree([v.line for v in pieces])

    def height(self, x, y, reach=1.5):
        """NAN beside the roads."""
        x, y = np.ravel(x), np.ravel(y)
        q = shapely.points(x, y)
        most = max(v.half for v in self.pieces) + reach
        i, j = self.tree.query(q, predicate="dwithin", distance=most)
        away, z, past, half = np.empty(len(i)), np.empty(len(i)), np.zeros(len(i)), np.array([v.half for v in self.pieces])[j]
        order = np.argsort(j, kind="stable")
        for some in np.split(order, np.flatnonzero(np.diff(j[order])) + 1) if len(order) else ():
            v = self.pieces[j[some[0]]]
            s = shapely.line_locate_point(v.line, q[i[some]])
            away[some], z[some] = shapely.distance(v.line, q[i[some]]), v.height(s)
            for at, to, end in ((0, 1, s <= 0), (-1, -2, s >= v.line.length)):                       # how far beyond its end, along it
                if end.any():
                    a, b = (np.array(v.line.coords[k])[:2] for k in (at, to))
                    past[some[end]] = np.maximum((np.column_stack([x, y])[i[some[end]]] - a) @ (a - b) / np.hypot(*(a - b)), 0)
        ok = away <= half + reach
        i, away, z, past, beyond = i[ok], away[ok], z[ok], past[ok], (away - np.array([min(v.lanes * LANE / 2, v.half) for v in self.pieces])[j])[ok]
        out = np.full(len(x), np.nan)
        if not len(i):
            return out
        # The nearest one leads: between two that lie side by side the middle between their lanes parts them. Another road above it or below has no say.
        # A road stops at its end: a ramp that ended 10 m before the viaduct had pulled a corner of its deck down onto the motorway.
        # (Not right behind its end: often it only goes on there in a tunnel, which is another part.)
        order = np.lexsort((np.maximum(beyond, past - PAST), i))
        i, beyond, z = i[order], beyond[order], z[order]
        first = np.append(True, i[1:] != i[:-1])
        lead = z[first][np.cumsum(first) - 1]
        w = np.where(np.abs(z - lead) < self.apart, 1 / (np.maximum(beyond, 0) + .3) ** 3, 0)           # on its own lanes a wide road isn't lifted by a narrow one beside it
        total, weight = np.bincount(i, w * z, len(x)), np.bincount(i, w, len(x))
        some = weight > 0
        out[some] = total[some] / weight[some]
        return out


def in_strips(shapes, field):
    """Cuts polygons along the edges of the lanes on them: between two roads side by side the height changes within a metre, and a triangle that reached from the middle of one to the other made a step across the lanes."""
    if len(field.pieces) < 2:
        return shapes
    lanes = np.array([v.line.buffer(min(v.lanes * LANE / 2, v.half), cap_style="flat") for v in field.pieces])
    tree, out = shapely.STRtree(lanes), []
    for g in shapes:
        near = tree.query(g, predicate="intersects")
        if len(near) < 2 and not (len(near) and len(tree.query(g, predicate="dwithin", distance=3.0)) > 1):
            out.append(g)
            continue
        for k in sorted(near):
            out += [q for q in shapely.get_parts(shapely.intersection(g, lanes[k])) if q.geom_type == "Polygon"]
            g = g.difference(lanes[k])
        out += [q for q in shapely.get_parts(g) if q.geom_type == "Polygon"]
    return out


def strip(v, a, b, half, before=0.0, after=0.0):
    """The roadway from sample a to sample b, longer by so many metres at the ends. half: one number, or one for each side of every sample."""
    xy, left = v.xy[a:b + 1], v.left[a:b + 1]
    if before:
        xy, left = np.vstack([xy[0] - v.way[a] * before, xy]), np.vstack([left[:1], left])
    if after:
        xy, left = np.vstack([xy, xy[-1] + v.way[b] * after]), np.vstack([left, left[-1:]])
    half = np.broadcast_to(half, (b - a + 1, 2))
    half = np.vstack([half[:1]] * bool(before) + [half] + [half[-1:]] * bool(after))
    l, r = xy + left * half[:, :1], xy - left * half[:, 1:]
    whole = shapely.Polygon(np.vstack([l, r[::-1]]))
    return whole if whole.is_valid else shapely.union_all([shapely.Polygon([l[k], l[k + 1], r[k + 1], r[k]]).buffer(.001) for k in range(len(xy) - 1)])


def runs(mask):
    return np.flatnonzero(np.diff(np.concatenate([[0], np.asarray(mask, int), [0]]))).reshape(-1, 2) - [0, 1]


class Part:
    """A piece between two of its points, for Field."""

    def __init__(self, v, a, b):
        self.line, self.half, self.at, self.z, self.level = LineString(v.xy[a:b + 1]), v.half, v.at[a:b + 1] - v.at[a], v.z[a:b + 1], v.level[a]
        self.lanes = v.lanes

    height = Piece.height


@functools.cache
def ground():
    """Where the ground itself carries the road: (STRtree of the outlines, Field). The roads above and below it have no say in its height."""
    parts = [(v, a, b) for v in roads() for a, b in runs(v.level == GROUND) if b > a]
    return shapely.STRtree([strip(v, a, b, v.half - .5) for v, a, b in parts]), Field([Part(*p) for p in parts], .5)


def covered(shape, x0, y1):
    """Which pixels of a raster with two per metre the ground of these roads takes."""
    tree, _ = ground()
    rows, cols = shape
    frame = box(x0, y1 - rows / 2, x0 + cols / 2, y1)
    there = tree.geometries[tree.query(frame, predicate="intersects")]
    on = np.zeros(shape, bool)
    for g in there:
        a, b, c, d = g.intersection(frame).bounds
        u0, u1, v0, v1 = max(int((a - x0) * 2) - 1, 0), min(int((c - x0) * 2) + 2, cols), max(int((y1 - d) * 2) - 1, 0), min(int((y1 - b) * 2) + 2, rows)
        X, Y = np.meshgrid(x0 + (np.arange(u0, u1) + .5) / 2, y1 - (np.arange(v0, v1) + .5) / 2)
        shapely.prepare(g)
        on[v0:v1, u0:u1] |= shapely.contains_xy(g, X, Y)
    return on


@functools.cache
def loose():
    """Where a road ends at a street or beyond the map."""
    ends = collections.Counter(q for v in roads() for q in v.knots)
    return shapely.multipoints([v.xy[-1 if e else 0] for v in roads() for e in (0, 1) if ends[v.knots[e]] == 1 and v.level[-1 if e else 0] == GROUND])


def lay(raster, x0, y1, others=(), ease=0.0):
    """Gives the ground its height in a raster with two pixels per metre. others: rasters that change in the same way. ease: how gently it goes over into the streets at the ends of the roads (m)."""
    r, c = np.nonzero(covered(raster.shape, x0, y1))
    if not len(r):
        return
    x, y = x0 + (c + .5) / 2, y1 - (r + .5) / 2
    z = ground()[1].height(x, y)
    ok = ~np.isnan(z)
    r, c, z = r[ok], c[ok], z[ok]
    w = np.clip(shapely.distance(shapely.points(x[ok], y[ok]), loose()) / ease, 0, 1) if ease else 1.0
    for a in (raster, *others):
        a[r, c] = a[r, c] + (z - a[r, c]) * w


def walls(r, known):
    """Walls that neither the survey nor our tables have: between two roads side by side of which one lies higher, and beside a road that is cut into the ground or stands on a bank.
    They stand where the ground of the sheet r is steepest. known: the lines of all other walls. Returns their outline."""
    x0, y1, h = r["area"][0], r["area"][3], r["h"].ground
    frame = box(*r["area"]).buffer(-3)
    on = covered(h.shape, x0, y1)

    def look(raster, xy):
        return raster[np.clip(((y1 - xy[..., 1]) * 2).astype(int), 0, h.shape[0] - 1), np.clip(((xy[..., 0] - x0) * 2).astype(int), 0, h.shape[1] - 1)]
    known = shapely.union_all(known)
    near, found = known.buffer(1.2), []
    way = shapely.union_all([tarmac(r["area"]).buffer(.5), *(l.buffer(p["largeur_de_chaussee"] / 2) for l, p, _ in r["lanes"] if p["nature"] not in ("Type autoroutier", "Bretelle") and p["largeur_de_chaussee"]
                                                                               and p["position_par_rapport_au_sol"] == "0")])              # a street on a bridge needs the wall below it
    for v in roads():
        if not v.line.intersects(frame):
            continue
        for a, b in runs(v.level == GROUND):
            if b - a < 4:
                continue
            first = v.lanes * LANE / 2 + .3
            offs = np.arange(first, max(v.half + 4.0, first + 3), .25)
            for side in (1, -1):
                at = lambda o: v.xy[a:b + 1, None] + v.left[a:b + 1, None] * side * np.reshape(o, (1, -1, 1))
                step = np.abs(look(h, at(offs + .75)) - look(h, at(offs - .75)))
                k = step.argmax(axis=1)
                there = at(offs + 1.0)[np.arange(len(k)), k]
                ok = step[np.arange(len(k)), k] > np.where(look(on, there), .45, 1.1)
                ok = ndimage.binary_opening(ndimage.binary_closing(np.pad(ok, 3), np.ones(5)), np.ones(4))[3:-3]
                for c, d in runs(ok):
                    o = ndimage.gaussian_filter1d(ndimage.median_filter(offs[k[c:d + 1]], 9, mode="nearest"), 1.5, mode="nearest")
                    c_, d_ = a + c, a + d
                    p = v.xy[c_:d_ + 1] + v.left[c_:d_ + 1] * side * o[:, None]
                    # On to the wall across the road, if one stands there.
                    p = np.vstack([p[:1] - v.way[c_] * 1.7, p, p[-1:] + v.way[d_] * 1.7])
                    if not known.dwithin(Point(p[0]), 1.7):
                        p = p[1:]
                    if not known.dwithin(Point(p[-1]), 1.7):
                        p = p[:-1]
                    line = LineString(p).intersection(frame).difference(way)
                    along = [g for g in shapely.get_parts(line.intersection(near)) if g.length > 3.5]        # there is one already
                    for g in shapely.get_parts(shapely.line_merge(line.difference(shapely.union_all(along).buffer(.01)) if along else line)):
                        if g.geom_type == "LineString" and g.length > 4:
                            g = g.simplify(.05)
                            found.append(g)
                            near = near.union(g.buffer(1.2))
    return shapely.union_all([g.buffer(.2, cap_style="flat", join_style="mitre") for g in found])


def known(area):
    """The outlines in which the scan is right, whatever lies around."""
    tree, _ = ground()
    return list(tree.geometries[tree.query(box(*area), predicate="intersects")])


# --- What carries the road elsewhere ----------------------------------------------------------------

@functools.cache
def turned(half=ASTRIDE):
    """The room that cars take on their way from one fast road to the next, or from a street onto a slip road: {piece: [outlines]}. In the register a slip road leads to the middle of the ring road, but cars change over earlier:
    without this room they hang over the edge of a viaduct there, or drive through the wall of a tunnel."""
    out, path = collections.defaultdict(list), os.path.join(sources.RAW, "ring_turns.pickle")
    if os.path.exists(path):
        with open(path, "rb") as f:
            for q, ids in pickle.load(f):
                for k in set(ids):
                    out[k].append(LineString(q).buffer(half, cap_style="flat"))
    return out


class Span:
    """Pieces of road that hang together on a viaduct, or in a tunnel."""

    def __init__(self, level):
        self.level, self.parts = level, []                   # parts: (piece, a, b)

    def done(self):
        self.pieces = list({id(v): v for v, _, _ in self.parts}.values())
        # Only as much of each piece as lies here, and a little more: further on, the same slip road may pass below this viaduct.
        more = 3 if self.level == DECK else 10
        parts = [Part(v, max(a - more, 0), min(b + more, len(v.at) - 1)) for v, a, b in self.parts]
        # Where it runs on over the ground of the next piece it lies as high as that, unless another part of the same viaduct passes above or below there.
        lonely = set()
        for v, a, b in self.parts:
            for k in (a, b):
                if k in (0, len(v.at) - 1) and not self.goes_on(v, k):
                    q = v.knots[int(k > 0)]
                    for w in roads():
                        if w is not v and q in w.knots and len(w.at) > 1:
                            e = min(8, len(w.at) - 1)
                            p = Part(w, 0, e) if w.knots[0] == q else Part(w, len(w.at) - 1 - e, len(w.at) - 1)
                            others = Field([o for o in parts[:len(self.parts)] if o.line.distance(p.line) < o.half + p.half and o is not parts[[id(u) for u, _, _ in self.parts].index(id(v))]] or parts[:1])
                            there = others.height(*np.array(p.line.coords)[:, :2].T, p.half)
                            if (np.abs(there - p.z) > 1.2).any():
                                lonely.add((id(v), k))
                            else:
                                parts.append(p)
        self.field = Field(parts)
        grow = 5.0 if self.level == DECK else 10.0
        some, self.faces, near, beyond = [], [], [], []
        from ring_edges import widths                               # here, because that file needs this one
        for v, a, b in self.parts:
            ends = [grow if v.level[k] == self.level and not self.goes_on(v, k) and (id(v), k) not in lonely else 0 for k in (a, b)]
            some.append(strip(v, a, b, v.half + .25 if self.level == UNDER else widths(v)[a:b + 1], *ends))
            near.append(strip(v, a, b, v.half + 5, *ends))
            # A tunnel ends at the outer face of the walls with its arches.
            # An arch at a joint can belong to the next piece.
            gates = [m for k, m in v.gates if min(abs(k - a), abs(k - b)) <= 1]
            for k in (a, b):
                if k in (0, len(v.at) - 1) and not self.goes_on(v, k):
                    q = v.knots[int(k > 0)]
                    gates += [m for w in roads() if w is not v and q in w.knots for e, m in w.gates if abs(e - (0 if w.knots[0] == q else len(w.at) - 1)) <= 2]
            for m in dict.fromkeys(gates) if self.level == UNDER else ():
                p, q = (np.array(c) for c in (mouths()[m][0].coords[0], mouths()[m][0].coords[-1]))
                d = (q - p) / np.hypot(*(q - p))
                n = np.array([-d[1], d[0]])
                p, q = p - d * 9 + n * FACE, q + d * 9 + n * FACE
                self.faces.append(LineString([p, q]))
                beyond.append(shapely.Polygon([p, q, q + n * 25, p + n * 25]))
                some[-1] = some[-1].difference(beyond[-1])
        beside = [g for v in self.pieces for g in turned().get(v.id, ())]
        if beside:
            some += [g for g in shapely.get_parts(shapely.union_all(beside).intersection(shapely.union_all(near)).difference(shapely.union_all(beyond))) if g.geom_type == "Polygon"]
        self.shape = shapely.union_all(some).buffer(.6, join_style="mitre").buffer(-.6, join_style="mitre").simplify(.03)
        self.shape = shapely.union_all([g for g in shapely.get_parts(self.shape) if g.area > 5])
        self.own = shapely.union_all([strip(v, a, b, v.half + 6) for v, a, b in self.parts])               # without what reaches out over the ground at its ends
        # The openings at its ends: [(from, to, the way out of it)].
        self.doors, outline = [], self.shape.boundary.buffer(.06)
        for face in {f.wkb: f for f in self.faces}.values():
            p, q = (np.array(c) for c in (face.coords[0], face.coords[-1]))
            n = np.array([p[1] - q[1], q[0] - p[0]]) / np.hypot(*(q - p))
            for g in shapely.get_parts(face.intersection(outline)):
                if g.length > 1 and not self.shape.intersects(Point(np.array(g.interpolate(.5, normalized=True).coords[0]) + n * .5)):
                    self.doors.append((np.array(g.coords[0]), np.array(g.coords[-1]), n))
        return self

    def goes_on(self, v, k):
        """Whether the span goes on in the next piece."""
        if 0 < k < len(v.at) - 1:
            return False
        q = v.knots[int(k > 0)]
        return any(w is not v and q in (w.knots[0] if a == 0 else None, w.knots[1] if b == len(w.at) - 1 else None) for w, a, b in self.parts)

    def height(self, x, y):
        """The surface of the road. Just above the ground where the two overlap."""
        z = self.field.height(x, y, 8.0)
        bad = np.isnan(z)
        if bad.any():
            raise ValueError("no height at %s" % np.column_stack([np.ravel(x), np.ravel(y)])[bad][:3])
        return z - DROP + .015


    def cover(self, levels, frame, others=()):
        """The ceiling: level across the road, HIGH above it or as much as the ground above leaves, or another tunnel that crosses above, but at least LOW. Right behind an opening the heights run down to the road: there it goes on as it is further in."""
        edge = shapely.union_all(self.faces) if self.faces else None
        parts = []
        for v, a, b in self.parts:
            p = Part(v, a, b)
            across = np.linspace(-v.half, v.half, 9)
            q = v.xy[a:b + 1, None] + v.left[a:b + 1, None] * across[None, :, None]
            above = levels.at(np.zeros(q.shape[0] * q.shape[1], int), *q.reshape(-1, 2).T)
            for o in others:
                on = shapely.contains_xy(o.shape, *q.reshape(-1, 2).T)
                if on.any():
                    z = o.field.height(*q.reshape(-1, 2)[on].T, 8.0)
                    above[on] = np.where(z > np.repeat(p.z, q.shape[1])[on] + 2.0, np.minimum(above[on], z), above[on])
            above = above.reshape(q.shape[:2])
            room = np.where(above > p.z[:, None] + 2.0, above - .6 - p.z[:, None], 1e3).min(axis=1)
            middle = shapely.points(v.xy[a:b + 1])
            good = shapely.intersects(frame, middle) & (room < 100)
            if edge is not None and (good & (shapely.distance(middle, edge) > 5)).any():
                good &= shapely.distance(middle, edge) > 5
            if good.any():
                k = np.arange(len(room))
                room = np.clip(np.interp(k, k[good], room[good]), LOW, HIGH)
                room = ndimage.gaussian_filter1d(ndimage.minimum_filter1d(room, 7, mode="nearest"), 2, mode="nearest")
            else:
                room = np.full(len(room), HIGH)
            p.z = p.z + room
            parts.append(p)
        self.sky, self.over = Field(parts), others

    def ceiling(self, x, y, floor):
        z = self.sky.height(x, y, 14.0)
        z = np.where(np.isnan(z), floor + LOW, np.maximum(z, floor + LOW - .3))
        # Another tunnel right above: its floor is the ceiling, however little room that leaves at the edge of the road.
        for o in self.over:
            on = np.flatnonzero(shapely.dwithin(o.shape, shapely.points(np.ravel(x), np.ravel(y)), .3))
            if len(on):
                top = o.field.height(np.ravel(x)[on], np.ravel(y)[on], 9.0) - DROP - .1
                z[on] = np.where(top > np.ravel(floor)[on] + 2.2, np.fmin(z[on], top), z[on])
        return z


@functools.cache
def spans():
    """All viaducts and tunnels."""
    out = []
    for level in (DECK, UNDER):
        parts = [(v, a, b) for v in roads() for a, b in runs(v.level == level) if b > a]
        shapes = [strip(v, a, b, v.half) for v, a, b in parts]
        tree = shapely.STRtree(shapes)
        # Those that touch at the same height hang together, but not two that cross.
        group = list(range(len(parts)))

        def find(i):
            while group[i] != i:
                i = group[i]
            return i
        apart = set()
        near = [(i, j) for i, j in zip(*tree.query(shapes, predicate="intersects")) if i < j]
        joined = []
        for i, j in near:
            (v, a, b), (w, c, d) = parts[i], parts[j]
            both = shapely.intersection(shapes[i], shapes[j])
            p = shapely.get_coordinates(shapely.segmentize(both, 6.0))
            zv, zw = (u.height(shapely.line_locate_point(u.line, shapely.points(p))) for u in (v, w))
            off = np.abs(zv - zw)
            if off.max() > 1.5:
                apart.add((i, j))
            elif both.area > .5 or {v.knots[int(k > 0)] for k in (a, b)} & {w.knots[int(k > 0)] for k in (c, d)}:
                joined.append((off.max(), i, j))
        for _, i, j in sorted(joined):
            i, j = find(i), find(j)
            if i != j and not any({find(a), find(b)} == {i, j} for a, b in apart):
                group[j] = i
        for i in sorted({find(i) for i in range(len(parts))}):
            s = Span(level)
            s.parts = [p for k, p in enumerate(parts) if find(k) == i]
            out.append(s.done())
    return out


def decks():
    """For overpasses.py: the viaducts."""
    return [s for s in spans() if s.level == DECK]


@functools.cache
def above_the_ground():
    """The outlines of all roads in the open and on viaducts. No house stands in them."""
    return [strip(v, a, b, v.half + (.6 if v.level[a] == DECK else .3)) for v in roads() for level in (GROUND, DECK) for a, b in runs(v.level == level) if b > a]


def above_tunnels(b, area):
    """The houses of a sheet (buildings.py). Where one stands above a tunnel its walls end at the ceiling: the scan has the floor of the cutting there, and a wall that went down to it stood in the road."""
    foot = {k: b[k].copy() for k in ("wall_za", "wall_zb")}
    walls = shapely.linestrings(np.stack([b["wall_a"], b["wall_b"]], axis=1))
    for s in tunnels(area):
        k = np.flatnonzero(shapely.covers(s.shape.buffer(.3), walls))
        for name, end in (("wall_za", "wall_a"), ("wall_zb", "wall_b")) if len(k) else ():
            x, y = b[end][k].T
            z = s.field.height(x, y, 14.0) - DROP
            foot[name][k] = np.fmax(foot[name][k], s.ceiling(x, y, z))
    return {**b, **foot}


_fitted = {}


def tunnels(area):
    """Those of a sheet, once `fit_all` has moved their ends to the walls that stand there."""
    frame = box(*area)
    return _fitted[tuple(area)] if tuple(area) in _fitted else [s for s in spans() if s.level == UNDER and s.shape.intersects(frame)]


def one_line(doors):
    """Several arches of our tables can be parts of the same opening."""
    out = list(doors)
    again = True
    while again:
        again = False
        for i in range(len(out)):
            for k in range(i):
                (a, b, n), (c, d, m) = out[i], out[k]
                way = np.array([m[1], -m[0]])
                u = np.array([0, (d - c) @ way, (a - c) @ way, (b - c) @ way])
                if n @ m > .99 and abs((a - c) @ m) < .6 and abs((b - c) @ m) < .6 and max(min(u[:2]), min(u[2:])) - min(max(u[:2]), max(u[2:])) < .6:
                    ends = [c + way * u.min(), c + way * u.max()]
                    out[k] = (*(ends if u[1] > 0 else ends[::-1]), m)
                    del out[i]
                    again = True
                    break
            if again:
                break
    return out


def posts(doors):
    """Where two openings side by side don't quite meet, a post of a few centimetres would stand in the middle of the road: [the gap between them]."""
    ends = [(k, p) for k, d in enumerate(doors) for p in d[:2]]
    return [LineString([p, q]) for i, (k, p) in enumerate(ends) for l, q in ends[i + 1:] if k != l and .005 < np.hypot(*(p - q)) < .6]


@functools.cache
def in_lane():
    """What cars take of the roads on the ground and on viaducts: narrower than the roads, whose edges can lie under a wall, but with their ways from one road to the next. (STRtree, [Part])"""
    parts, out = [(v, a, b) for v in roads() for k in (GROUND, DECK) for a, b in runs(v.level == k) if b > a], []
    plain, fields = [strip(v, a, b, min(v.lanes * LANE / 2 + .2, v.half)) for v, a, b in parts], [Part(*p) for p in parts]
    tree = shapely.STRtree(plain)
    for k, (v, a, b) in enumerate(parts):
        out.append(plain[k])
        if v.level[a] == GROUND and v.id in turned(1.4):
            more = shapely.union_all(turned(1.4)[v.id]).intersection(strip(v, a, b, v.half + 5, 6, 6)).difference(plain[k])            # a little beyond its ends, where the next road is not one of ours
            for j in tree.query(more.buffer(3), predicate="intersects") if not more.is_empty else ():
                if parts[j][0].level[parts[j][1]] == DECK:                                  # a viaduct that the road goes on over carries the cars itself
                    w, c, d = parts[j]
                    more = more.difference(strip(w, c, d, w.half + .1))
                    continue
                q = shapely.centroid(more.intersection(plain[j]))                          # not where another road passes above or below
                if j != k and not q.is_empty and abs(float(fields[j].height(fields[j].line.project(q))) - float(fields[k].height(fields[k].line.project(q)))) > .5:
                    more = more.difference(plain[j].buffer(.7))
            out[-1] = shapely.union_all([out[-1], *[g for g in shapely.get_parts(more) if g.geom_type == "Polygon" and g.area > 1]])
    return shapely.STRtree(out), fields


def level_with(tree, parts, region, z):
    """Those of the roads that cross a region as high as z there: another one may pass above it or below."""
    out = []
    for k in tree.query(region, predicate="intersects"):
        q = shapely.line_locate_point(parts[k].line, shapely.centroid(shapely.intersection(tree.geometries[k], region)))
        if abs(float(parts[k].height(q)) - z) < 2:
            out.append(tree.geometries[k])
    return out


def fit_all(t, area, levels):
    """Moves the openings of all tunnels of a sheet from the arches of our tables to the outermost wall that the ground has there (up to BEFORE further out), and works out the ceilings."""
    _fitted.clear()
    out, frame = [], box(*area)
    quad = t["quad"]
    lines, foot, top = shapely.linestrings(quad[:, :2, :2]), quad[:, :2, 2].min(axis=1), quad[:, 2:, 2].max(axis=1)
    tree, all_ = shapely.STRtree(lines), tunnels(area)
    for s in all_:
        s = copy.copy(s)
        more, less, doors = [], [], []
        for a, b, n in one_line(s.doors):
            k0 = k1 = 0.0
            if LineString([a, b]).within(frame):
                floor = float(np.nanmedian(np.append(s.field.height(*np.array([a, b, (a + b) / 2]).T, 6.0), np.nan)))
                i = tree.query(LineString([a, b]).buffer(BEFORE + 1), predicate="intersects")
                i = i[(top[i] > floor + LOW + 1) & (foot[i] < floor + LOW - .7)]
                found = []
                for u in np.linspace(.06, .94, 12):
                    p = a + (b - a) * u
                    hit = shapely.get_coordinates(shapely.intersection(lines[i], LineString([p - n, p + n * BEFORE])))
                    if len(hit):
                        found.append((u, ((hit - p) @ n).max()))
                if len(found) >= 5:
                    f = np.array(found)
                    best = None
                    for i0 in range(len(f)):
                        for i1 in range(i0 + 1, len(f)):
                            slope = (f[i1, 1] - f[i0, 1]) / (f[i1, 0] - f[i0, 0])
                            off = f[:, 1] - f[i0, 1] - slope * (f[:, 0] - f[i0, 0])
                            score = (np.abs(off) < .3).sum() - 1e-3 * np.abs(off).clip(0, 1).sum()
                            if best is None or score > best[0]:
                                best = score, slope, f[i0, 1] - slope * f[i0, 0] + off[np.abs(off) < .3].max() + .04
                    k0, k1 = (float(np.clip(best[2] + best[1] * u, -.9, BEFORE + .3)) for u in (0, 1))
            c, d = a + n * k0, b + n * k1
            more.append(shapely.MultiPoint([a - n * .5, b - n * .5, d, c]).convex_hull if max(k0, k1) > .02 else Polygon())
            less.append(Polygon([c, d, b + n * 6, a + n * 6]).buffer(0) if min(k0, k1) < -.02 else Polygon())
            m = np.array([c[1] - d[1], d[0] - c[0]]) / np.hypot(*(d - c))
            doors.append((c, d, m if m @ n > 0 else -m))
        s.shape = shapely.union_all([s.shape, *more]).buffer(.03, join_style="mitre").buffer(-.03, join_style="mitre").difference(shapely.union_all(less))
        s.shape = shapely.union_all([g for g in shapely.get_parts(s.shape) if g.geom_type == "Polygon" and g.area > 5])
        s.doors, s.faces = doors, [LineString([c, d]) for c, d, _ in doors]
        s.cover(levels, frame, [o for o in all_ if o.pieces is not s.pieces and o.shape.intersects(s.shape)])
        out.append(s)
    _fitted[tuple(area)] = out


@functools.cache
def held():
    """The walls with the arches that one drives through. ground.open_streets would clear them away: they stand between two roadways."""
    import ground as G
    arches = shapely.union_all([mouths()[m][0] for m in opened()])
    return shapely.union_all([l.buffer(.45, cap_style="flat", join_style="mitre") for l in G.RETAINING if l.dwithin(arches, .3)])


@functools.cache
def _tarmac():
    pieces = roads()
    return shapely.STRtree([strip(v, a, b, max(v.half - 1.6, 1.9)) for v in pieces for a, b in runs(v.level == GROUND) if b > a])


def tarmac(area):
    """What must be roadway in the open: outlines without the edges."""
    tree = _tarmac()
    return shapely.union_all(tree.geometries[tree.query(box(*area), predicate="intersects")]).intersection(box(*area))


def clear(faces, kinds, r):
    """Whatever the survey has across the road (walls, curbs, islands) goes."""
    import ground as G
    way = tarmac(r["area"])
    if way.is_empty:
        return kinds
    shapely.prepare(way)
    inside = shapely.point_on_surface(faces)
    on = shapely.within(inside, way) & ~shapely.within(inside, held()) & ~np.isin(kinds, (G.HOUSE, G.WATER, G.BRIDGE))
    return np.where(on, G.STREET, kinds)


def check(area, levels, log):
    """Where the finished ground is not at the height of the road."""
    tree, field = ground()
    for g in tree.geometries[tree.query(box(*area), predicate="intersects")]:
        a, b, c, d = g.buffer(-1.2).intersection(box(*area).buffer(-1)).bounds
        if np.isnan(a):
            continue
        X, Y = (v.ravel() for v in np.meshgrid(np.arange(a, c), np.arange(b, d)))
        on = shapely.contains_xy(g.buffer(-1.2), X, Y)
        X, Y = X[on], Y[on]
        off = levels.at(np.zeros(len(X), int), X, Y) - field.height(X, Y)
        bad = np.abs(off) > .4
        if bad.sum() > 3:
            m = np.abs(np.where(bad, off, 0)).argmax()
            log("  WARNING: %d m2 of a road off its height, by %.1f m at game position %.0f, %.0f" % (bad.sum(), off[m], X[m] - 652000, 6861800 - Y[m]))


def fit(pos, kind, some, region, to, shut, paint=None, field=None):
    """Splits the triangles `some` along the outline of `region` and gives those inside the heights to(x, y, z), and the kind `paint`. Returns (pos, kind) with the pieces instead of them, and the upright quads that
    close the steps along the outline, except beside the lines `shut`."""
    import ground as G
    tri, of_kind = pos[some], kind[some]
    flat = shapely.polygons(tri[..., :2])
    keep = np.ones(len(pos), bool)
    keep[some] = False
    # The plane of each: z = a x + b y + c, from its first corner.
    o, u, v = tri[:, 0], tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0]
    area = u[:, 0] * v[:, 1] - u[:, 1] * v[:, 0]
    ga, gb = (u[:, 2] * v[:, 1] - v[:, 2] * u[:, 1]) / area, (u[:, 0] * v[:, 2] - v[:, 0] * u[:, 2]) / area
    height = lambda k, xy: o[k, 2] + ga[k] * (xy[..., 0] - o[k, 0]) + gb[k] * (xy[..., 1] - o[k, 1])
    tops, kinds, quads_ = [pos[keep]], [kind[keep]], []
    for shape, inside in ((shapely.intersection(flat, region), True), (shapely.difference(flat, region), False)):
        parts, k = shapely.get_parts(shape, return_index=True)
        if inside and field is not None:
            some = [in_strips([g], field) if g.geom_type == "Polygon" else [] for g in parts]
            parts, k = np.array([g for q in some for g in q], dtype=object), np.repeat(k, [len(q) for q in some])
        good = (shapely.get_dimensions(parts) == 2) & (shapely.area(parts) > 1e-4)
        parts, k = parts[good], k[good]
        if not len(parts):
            continue
        pieces, m = shapely.get_parts(shapely.constrained_delaunay_triangles(parts), return_index=True)
        xy = shapely.get_coordinates(shapely.orient_polygons(pieces)).reshape(-1, 4, 2)[:, :3]
        z = height(k[m][:, None], xy)
        if inside:
            z = to(xy[..., 0].ravel(), xy[..., 1].ravel(), z.ravel()).reshape(-1, 3)
        tops.append(np.dstack([xy, z]))
        kinds.append(of_kind[k[m]] if paint is None or not inside else np.full(len(m), paint, of_kind.dtype))
        if inside:
            lines, m = shapely.get_parts(shapely.intersection(shapely.boundary(parts), region.boundary), return_index=True)
            line = (shapely.get_dimensions(lines) == 1) & (shapely.length(lines) > .02)
            for g, w in zip(lines[line], k[m[line]]):
                c = shapely.get_coordinates(g)
                before = height(np.full(len(c), w), c)
                after = to(c[:, 0], c[:, 1], before)
                for a, b, za, zb, ya, yb in zip(c[:-1], c[1:], before[:-1], before[1:], after[:-1], after[1:]):
                    long = np.hypot(*(b - a))
                    if long < .02 or max(abs(ya - za), abs(yb - zb)) < .04 or shut is not None and shut.dwithin(Point((a + b) / 2), .08):
                        continue
                    left = region.contains(Point((a + b) / 2 + np.array([a[1] - b[1], b[0] - a[0]]) / long * .02))              # the region lies on the left of a -> b
                    if left != (ya + yb > za + zb):                          # the strip faces right, to the lower side
                        a, b, za, zb, ya, yb = b, a, zb, za, yb, ya
                    quads_.append([[*a, min(za, ya)], [*b, min(zb, yb)], [*b, max(zb, yb)], [*a, max(za, ya)]])
    q = np.array(quads_).reshape(-1, 4, 3)
    return np.concatenate(tops), np.concatenate(kinds), q


def standing(q):
    """The normals of upright quads: they face right."""
    d = q[:, 1, :2] - q[:, 0, :2]
    return np.column_stack([d[:, 1], -d[:, 0], np.zeros(len(d))]) / np.maximum(np.hypot(*d.T), 1e-6)[:, None]


def touching(pos, region):
    """The triangles that share some ground with a region."""
    if region.is_empty:
        return np.zeros(0, int)
    a, b, c, d = region.bounds
    i = np.flatnonzero((pos[..., 0].max(axis=1) > a) & (pos[..., 0].min(axis=1) < c) & (pos[..., 1].max(axis=1) > b) & (pos[..., 1].min(axis=1) < d))
    p = pos[i][..., :2]
    i = i[np.abs(np.linalg.det(p[:, 1:] - p[:, :1])) > 2e-4]
    shapely.prepare(region)
    i = i[shapely.intersects(region, shapely.polygons(pos[i][..., :2]))]
    return i[shapely.area(shapely.intersection(region, shapely.polygons(pos[i][..., :2]))) > 1e-3]


def level_off(pos, kind, s, levels, log):
    """The ground above a tunnel must not slope down into it: what does so goes up to the cover, and what lies about as high as the road goes below it. Returns the triangles, their kinds and
    new upright quads."""
    import ground as G
    edge = shapely.union_all(s.faces) if s.faces else None

    def road(x, y):
        z = s.field.height(x, y, 30.0)
        return np.where(np.isnan(z), np.nanmedian(z), z) - DROP

    def up(x, y, z):
        f = road(x, y)
        return np.maximum(z, s.ceiling(x, y, f) + .1)
    steps = np.zeros((0, 4, 3))
    i = touching(pos, s.shape)
    if len(i):
        z, floor = pos[i][..., 2], road(*pos[i][..., :2].reshape(-1, 2).T).reshape(-1, 3)
        slopes = (z > floor + .4).any(axis=1) & (z.min(axis=1) < floor.min(axis=1) + HIGH + 1)
        p, inside = pos[i].reshape(-1, 3), np.repeat(slopes & np.isin(kind[i], (G.STREET, G.SIDEWALK, G.LANE)), 3)
        p = p[inside & shapely.contains_xy(s.shape, p[:, 0], p[:, 1]) & (p[:, 2] > floor.ravel() + 2.2)]
        if edge is not None and len(p):                  # right behind an opening the heights run down to the road; further in this is a street that lies too low above it
            p = p[shapely.distance(shapely.points(p[:, :2]), edge) > 5]
        rise = up(*p.T) - p[:, 2] if len(p) else np.zeros(1)
        if rise.max() > .3:
            log("  WARNING: a street above a tunnel raised by %.1f m at game position %.0f, %.0f" % (rise.max(), p[rise.argmax(), 0] - 652000, 6861800 - p[rise.argmax(), 1]))
        if slopes.any():
            pos, kind, steps = fit(pos, kind, i[slopes], s.shape, up, edge)
    i = touching(pos, s.shape)
    if len(i):
        z, floor = pos[i][..., 2], road(*pos[i][..., :2].reshape(-1, 2).T).reshape(-1, 3)
        low = (z > floor - .03).any(axis=1) & (z < floor + .4).all(axis=1)
        if low.any():
            pos, kind, _ = fit(pos, kind, i[low], s.shape, lambda x, y, z: np.minimum(z, road(x, y) - .06), edge)
    return pos, kind, steps


def lowered(pos, kind, s, frame):
    """What lies a little higher than a viaduct that runs beside it at the same height goes below its road. Returns the triangles, their kinds and new upright quads."""
    region = s.shape.intersection(frame.buffer(-.01))
    under = lambda x, y: np.where(np.isnan(z := s.field.height(x, y, 8.0)), 1e3, z) - DROP - .06
    i = touching(pos, region)
    if not len(i):
        return pos, kind, np.zeros((0, 4, 3))
    # How far each sticks out within the viaduct: a triangle may reach far beyond it.
    tri = pos[i]
    c, k = shapely.get_coordinates(shapely.intersection(shapely.polygons(tri[..., :2]), region), return_index=True)
    o, n = tri[:, 0], np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])
    off = o[k, 2] - (n[k, 0] * (c[:, 0] - o[k, 0]) + n[k, 1] * (c[:, 1] - o[k, 1])) / n[k, 2] - under(*c.T)
    most = np.full(len(i), -1e3)
    np.maximum.at(most, k, off)
    i = i[(most > .05) & (most < 2.5)]
    if not len(i):
        return pos, kind, np.zeros((0, 4, 3))
    return fit(pos, kind, i, region, lambda x, y, z: np.minimum(z, under(x, y)), None)


def surface(every, above):
    """The height of the ground where the roads lie on it, as a function of places. Before an opening it goes over into that of the tunnel's floor, but not on the roads `above` (a region)."""
    field = ground()[1]
    shapely.prepare(above)

    def at(x, y):
        x, y = np.ravel(x), np.ravel(y)
        z, p = field.height(x, y, 2.0), np.column_stack([x, y])
        for s in every:
            for a, b, n in s.doors:
                long = np.hypot(*(b - a))
                d = (b - a) / long
                u, v = (p - a) @ d, (p - a) @ n
                k = np.flatnonzero((u > -.5) & (u < long + .5) & (v > -1) & (v < 7))
                if len(k):
                    q = a + d * np.clip(u[k], 0, long)[:, None]
                    own, next_ = s.field.height(*q.T, 8.0), field.height(*(q + n * .6).T, 2.0)
                    aside = ((u[k] < 0) | (u[k] > long)) & (np.abs(z[k] - own) > .5)                # right beside it, on another road
                    own = np.where(aside, np.nan, own)
                    apart = own - next_
                    other = np.abs(z[k] - own) > 2                                       # the height of another road
                    fade = np.where((np.abs(apart) < 1) & ~other, z[k] + apart * np.clip((7 - v[k]) / 6, 0, 1), np.where(v[k] < BEFORE, own, z[k]))
                    fade = np.where(shapely.contains_xy(above, x[k], y[k]) & other, z[k], fade)
                    z[k] = np.where(np.isnan(own), z[k], np.where(np.isnan(fade), own, fade))
        lost = np.isnan(z)
        if lost.any():
            z[lost] = field.height(x[lost], y[lost], 14.0)
        return np.where(np.isnan(z), np.nanmedian(z) if (~np.isnan(z)).any() else 0, z) - DROP
    return at


def apart(frame, every, front):
    """The lanes on the ground, and the places front(door) before all openings. Where a road lies beside a much lower one, a strip between them stays free: no triangle may reach across the step. Returns both,
    and what the higher ones take beside an opening."""
    tree, parts = in_lane()
    mine = [k for k in tree.query(frame, predicate="intersects") if parts[k].level == GROUND]
    lanes = {k: tree.geometries[k] for k in mine}
    near = shapely.STRtree([lanes[k] for k in mine])
    for i, j in zip(*near.query(near.geometries, predicate="dwithin", distance=.7)):
        if i < j:
            k, l = mine[i], mine[j]
            both = shapely.intersection(tree.geometries[k].buffer(.8), tree.geometries[l].buffer(.8)).intersection(frame)
            if both.is_empty:
                continue
            # Bit by bit: over some hundred metres side by side now one is higher, now the other.
            x0, y0, x1, y1 = both.bounds
            cells = np.array([box(x, y, x + 8, y + 8) for x in np.arange(x0, x1, 8) for y in np.arange(y0, y1, 8)])
            bits = shapely.intersection(cells, both)
            q = shapely.centroid(bits)
            some = ~shapely.is_empty(q)
            step = parts[k].height(shapely.line_locate_point(parts[k].line, q[some])) - parts[l].height(shapely.line_locate_point(parts[l].line, q[some]))
            for low, high, where in ((l, k, step > .5), (k, l, step < -.5)):
                if where.any():
                    lanes[low] = lanes[low].difference(tree.geometries[high].buffer(.7).intersection(shapely.union_all(cells[some][where])))
    fronts, above = [], []
    for s in every:
        for d in s.doors:
            g, floor = front(d), float(np.nanmedian(np.append(s.field.height(*np.array([d[0], d[1], (d[0] + d[1]) / 2]).T, 8.0), np.nan)))
            same = level_with(tree, parts, g.buffer(.8), floor)
            more = [tree.geometries[k] for k in tree.query(g.buffer(.8), predicate="intersects") if parts[k].level == GROUND and not any(tree.geometries[k] is o for o in same)]
            fronts.append(g.difference(shapely.union_all(more).buffer(.7)))
            above += more
    return list(lanes.values()), fronts, shapely.union_all(above).buffer(.35)


def smooth(pos, kind, region, at, shut, most=1e3, paint=None, field=None, edge=None, least=-1e3, also=None):
    """Where the ground of a region is not as high as `at` says, it gets that height, unless it lies more than `most` above or `least` below. also(kinds): what is
    painted anew whatever its height. shut: lines without a step. edge: the edge of the sheet,
    where every bit counts, or two sheets decide differently. Returns the triangles, their kinds and the upright quads around it."""
    i = touching(pos, region)
    if not len(i):
        return pos, kind, np.zeros((0, 4, 3))
    tri = pos[i]
    flat = shapely.polygons(tri[..., :2])
    # Every metre along their sides: a long triangle from one carriageway to the other had its corners right, and a step of 20 cm in the middle of a lane between them.
    c, k = shapely.get_coordinates(shapely.segmentize(shapely.intersection(flat, region), 1.0), return_index=True)
    o, u, v = tri[:, 0], tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0]
    n = np.cross(u, v)
    off = o[k, 2] - (n[k, 0] * (c[:, 0] - o[k, 0]) + n[k, 1] * (c[:, 1] - o[k, 1])) / n[k, 2] - at(*c.T)
    much, above = np.zeros(len(i)), np.full(len(i), -1e3)
    np.maximum.at(much, k, np.abs(off))
    np.maximum.at(above, k, off)
    # With every triangle that is off those beside it that are a little off, or there would be a crack between them.
    corner = np.unique(np.round(tri[..., :2] * 50).astype(np.int64).reshape(-1, 2), axis=0, return_inverse=True)[1].reshape(-1, 3)
    wrong = much > .12
    if also is not None:
        wrong |= also(kind[i])
    if edge is not None:
        wrong |= (much > .02) & shapely.intersects(edge, flat)
    while True:
        on = np.zeros(corner.max() + 1, bool)
        on[corner[wrong]] = True
        more = (much > .02) & on[corner].any(axis=1) & ~wrong
        if not more.any():
            break
        wrong |= more
    wrong &= (above < most) & (above > least)
    if not wrong.any():
        return pos, kind, np.zeros((0, 4, 3))
    return fit(pos, kind, i[wrong], region, lambda x, y, z: at(x, y), shut, paint, field)


def cut(t, area, levels, log=print, core=None):
    """Opens the walls where a tunnel begins, and clears the roads on the ground of what is not as high as they are. t: the triangles of terrain.build. core: the sheet without its margin."""
    quad, normal, kind = t["quad"], t["quad_normal"], t["quad_kind"]
    pos, of_pos = t["pos"], t["kind"]
    import ground as G
    frame, edge = box(*area), box(*core).boundary.buffer(1.5) if core else None
    fit_all(t, area, levels)
    every = tunnels(area)
    everywhere = lambda x, y: (np.full(len(x), -1e3), np.full(len(x), 1e3))
    new, way = [], []

    def add(q, n):
        new.append(np.reshape(q, (-1, 4, 3)))
        way.append(n)
    for s in every:
        pos, of_pos, q = level_off(pos, of_pos, s, levels, log)
        add(q, standing(q))
    for s in spans():
        if s.level == DECK and s.shape.intersects(frame):
            pos, of_pos, q = lowered(pos, of_pos, s, frame)
            add(q, standing(q))
    inside = shapely.union_all([s.shape for s in every])
    doors = [d for s in every for d in s.doors]
    shut = shapely.union_all([LineString([a, b]) for a, b, _ in doors])
    box_ = lambda a, b, n, more, v0, v1: (lambda d: Polygon([a - d * more + n * v0, b + d * more + n * v0, b + d * more + n * v1, a - d * more + n * v1]))((b - a) / np.hypot(*(b - a)))
    whole_ = lambda g: shapely.union_all([p for p in shapely.get_parts(g.buffer(.3, join_style="mitre").buffer(-.3, join_style="mitre").difference(inside.buffer(.002))) if p.geom_type == "Polygon" and p.area > .2])
    # Where cars drive everything goes. Beside them, before the openings, only what is about as low as the road.
    lanes, fronts, above = apart(frame, every, lambda d: box_(*d, -.3, 0, BEFORE))
    # An opening that stands askew leaves a wedge of the outer lane between its front and the road on the ground, which begins square to the lanes.
    for s in every:
        ahead = shapely.union_all([box_(*d, 0, BEFORE - .5, OUTSIDE) for d in s.doors])
        lanes += [g for v, a, b in s.parts for g in [strip(v, a, b, v.lanes * LANE / 2 + .3).intersection(ahead).difference(above)] if g.area > .05]
    at, lanes = surface(every, above), whole_(shapely.union_all([*shapely.intersection(lanes, frame), *fronts]))
    gaps = shapely.union_all([g.buffer(.6) for g in posts(doors)])
    if not gaps.is_empty:
        lanes = lanes.union(lanes.union(inside).buffer(.3, join_style="mitre").buffer(-.3, join_style="mitre").intersection(gaps).difference(inside.buffer(.002)))
    tree = ground()[0]
    yard = shapely.union_all([box_(*d, 2, .5, OUTSIDE) for d in doors])
    yard = whole_(shapely.union_all(shapely.intersection(tree.geometries[tree.query(yard, predicate="intersects")], yard))).difference(lanes) if doors else yard
    # A splinter of a slope between two lanes of the same height would stand there like a row of slabs.
    for g in shapely.get_parts(lanes.buffer(WEDGE, join_style="mitre").buffer(-WEDGE, join_style="mitre").difference(lanes.buffer(.01)).difference(inside.buffer(.1)).intersection(frame)):
        if g.geom_type == "Polygon" and g.area > .02:
            # Bit by bit: along a slope the heights differ by more, and what lies between two roads of different heights stays.
            x0, y0, x1, y1 = g.bounds
            for c in shapely.intersection(g, np.array([box(x, y, x + 4, y + 4) for x in np.arange(x0, x1, 4) for y in np.arange(y0, y1, 4)])):
                if c.area > .01 and np.ptp(at(*shapely.get_coordinates(shapely.segmentize(c, 1.0)).T)) < .45:
                    lanes = lanes.union(c.buffer(.02, join_style="mitre"))
    if not lanes.is_empty:
        here = copy.copy(ground()[1])
        here.pieces = [v for v in here.pieces if v.line.intersects(frame)]
        quad, normal, kind = opened_up(quad, normal, kind, lanes.buffer(-.05), everywhere)
        pos, of_pos, q = smooth(pos, of_pos, lanes, at, shut, paint=G.STREET, field=here, edge=edge)
        add(q, standing(q))
    if not yard.is_empty:
        small = quad[:, 2:, 2].max(axis=1) - quad[:, :2, 2].min(axis=1) < .8
        rest = opened_up(quad[small], normal[small], kind[small], yard.buffer(-.05), everywhere)
        quad, normal, kind = (np.concatenate([q[~small], r]) for q, r in zip((quad, normal, kind), rest))
        pos, of_pos, q = smooth(pos, of_pos, yard, at, shut, 1.5, edge=edge)
        add(q, standing(q))
    # Where a wall stood there is no ground.
    for d in doors:
        wide = box_(*d, 1.6, -.5, OUTSIDE).difference(inside)
        i = touching(pos, wide)
        bare = wide.difference(shapely.union_all(shapely.polygons(pos[i][..., :2]), grid_size=.001)).buffer(-.004).buffer(.03, join_style="mitre") if len(i) else Polygon()
        bare = [g for g in shapely.get_parts(bare) if g.geom_type == "Polygon" and g.area > .01]
        if bare:
            c = shapely.get_coordinates(shapely.get_parts(shapely.constrained_delaunay_triangles(np.array(bare, dtype=object)))).reshape(-1, 4, 2)[:, :3]
            turn = np.linalg.det(c[:, 1:] - c[:, :1]) < 0
            c[turn] = c[turn][:, ::-1]
            pos, of_pos = np.concatenate([pos, np.dstack([c, at(*c.reshape(-1, 2).T).reshape(-1, 3)])]), np.concatenate([of_pos, np.full(len(c), G.STREET, of_pos.dtype)])
    fronts = [box_(*d, 0, -.6, 4) for d in doors]
    for s in every:
        def room(x, y):
            f = s.field.height(x, y, 14.0)
            f = np.where(np.isnan(f), np.nanmedian(f), f) - DROP
            return f - 1.0, s.ceiling(x, y, f + DROP)
        before = quad
        # Along its sides the wall between a tunnel and the road beside it stays: the tunnel's own is seen from inside only.
        sides = s.shape.boundary.buffer(.35).difference(shapely.union_all([LineString([a, b]).buffer(.8) for a, b, _ in s.doors]))
        quad, normal, kind = opened_up(quad, normal, kind, s.shape.buffer(.05, join_style="mitre"), room, sides)
        taken = shapely.union_all([*[o.shape.buffer(.1 if o is not s else .02) for o in every], *fronts])
        for a, b, n in s.doors:
            q = np.array(frame_of(s, a, b, n, before, taken, levels)).reshape(-1, 4, 3)
            add(q, np.tile([*n, 0.0], (len(q), 1)))
    # Splinters of walls, too narrow to be seen, stop a car as well.
    middle = quad[:, :2, :2].mean(axis=1)
    thin = np.flatnonzero(np.hypot(*(quad[:, 1, :2] - quad[:, 0, :2]).T) < .06)
    away = np.zeros(len(quad), bool)
    for region, height in ((lanes, at), *((s.shape, lambda x, y, s=s: s.field.height(x, y, 14.0) - DROP) for s in every)):
        some = thin[shapely.contains_xy(region, *middle[thin].T)] if len(thin) and not region.is_empty else thin[:0]
        if len(some):
            floor = height(*middle[some].T)
            away[some[(quad[some, :2, 2].min(axis=1) < floor + LOW - .5) & (quad[some, 2:, 2].max(axis=1) > floor + .1)]] = True
    quad, normal, kind = quad[~away], normal[~away], kind[~away]
    # So do splinters of the ground that hang down from a street to the road before an opening.
    e = pos[:, [1, 2, 0]] - pos
    up = np.cross(e[:, 0], e[:, 1])
    wide = np.abs(up[:, 2]) / np.maximum(np.hypot(e[..., 0], e[..., 1]).max(axis=1), 1e-9)
    # The thinnest have no area to speak of, and any normal: what counts is how they climb along their length, and whether they rise out of the road. A few millimetres wide, they threw a car 1.6 m up.
    i = np.flatnonzero((wide < .08) & (np.abs(up[:, 2]) < .6 * np.linalg.norm(up, axis=1)) | (wide < .02) & (np.ptp(pos[..., 2], axis=1) > .12 * np.hypot(e[..., 0], e[..., 1]).max(axis=1)))
    k = np.flatnonzero(wide < .02)
    if len(k) and not lanes.is_empty:
        k = k[shapely.intersects(lanes.buffer(.1), shapely.linestrings(pos[k][:, [0, 1, 2, 0], :2]))]                # some lie right on the line of an opening
        if len(k):
            i = np.union1d(i, k[(np.abs(pos[k][..., 2] - at(*pos[k][..., :2].reshape(-1, 2).T).reshape(-1, 3)) > .03).any(axis=1)])
    region = shapely.union_all([lanes, *[s.shape for s in every], *fronts]).buffer(.1)
    shapely.prepare(region)
    i = i[shapely.intersects(region, shapely.linestrings(pos[i][:, [0, 1, 2, 0], :2]))]
    pos, of_pos = np.delete(pos, i, axis=0), np.delete(of_pos, i)
    # And bits of either between a road and the tunnel right beside it, or between two openings: up to 20 cm wide, in the middle of the road.
    # A wall under a viaduct ends below its road, and doesn't stick out of it like a curb.
    ends = lambda q: q[:, :2, :2].mean(axis=1)
    for s in spans():
        if s.level == DECK and s.shape.intersects(frame):
            for q in (quad, *new):
                k = np.flatnonzero(shapely.contains_xy(s.shape.buffer(-.25), *ends(q).T)) if len(q) else ()
                if len(k):
                    z = np.stack([s.height(*q[k, c, :2].T) for c in (2, 3)], axis=1)
                    over = q[k][:, 2:, 2] - z
                    out = (over > .03).any(axis=1) & (over < 1.2).all(axis=1)
                    q[k[out], 2:, 2] = np.minimum(q[k[out], 2:, 2], z[out] - .1)
                    q[k[out], :2, 2] = np.minimum(q[k[out], :2, 2], z[out][:, ::-1] - .1)
    if new:
        new, way = np.concatenate(new), np.concatenate(way)
        region = shapely.union_all([lanes, *[s.shape for s in every], *fronts]).buffer(.1).buffer(-.4)
        shapely.prepare(region)

        def floor(xy):
            z = at(*xy.T)
            for s in every:
                on = shapely.contains_xy(s.shape.buffer(.3), *xy.T)
                if on.any():
                    z[on] = np.fmin(np.nan_to_num(z[on], nan=1e3), s.field.height(*xy[on].T, 14.0) - DROP)
            return z
        some = np.flatnonzero(np.hypot(*(new[:, 1, :2] - new[:, 0, :2]).T) < .2)
        some = some[shapely.contains_xy(region, *new[some, :2, :2].mean(axis=1).T)]
        if len(some):
            z = floor(new[some, :2, :2].mean(axis=1))
            some = some[(new[some, :2, 2].min(axis=1) < z + LOW - .5) & (new[some, 2:, 2].max(axis=1) > z + .1)]
            new, way = np.delete(new, some, axis=0), np.delete(way, some, axis=0)
        some = np.flatnonzero(np.abs(np.linalg.det(pos[:, 1:, :2] - pos[:, :1, :2])) < .1)
        some = some[shapely.contains_xy(region, *pos[some][..., :2].mean(axis=1).T)]
        if len(some):
            z = floor(pos[some][..., :2].mean(axis=1))
            some = some[(pos[some][..., 2].min(axis=1) > z + .25) & (pos[some][..., 2].min(axis=1) < z + LOW - .5)]
            pos, of_pos = np.delete(pos, some, axis=0), np.delete(of_pos, some)
        # A triangle from the road up to the street over an opening stands across the lanes as a ramp. Lying down, it closes the road.
        e = np.cross(pos[:, 1] - pos[:, 0], pos[:, 2] - pos[:, 0])
        some = np.flatnonzero((np.ptp(pos[..., 2], axis=1) > 1.0) & (np.abs(e[:, 2]) < .5 * np.linalg.norm(e, axis=1)))
        some = some[shapely.contains_xy(region, *pos[some][..., :2].mean(axis=1).T)]
        if len(some):
            z = floor(pos[some][..., :2].reshape(-1, 2)).reshape(-1, 3)
            some, z = (v[np.abs(pos[some][..., 2] - z).min(axis=1) < .3] for v in (some, z))             # one of its corners lies on the road
            pos[some, :, 2] = z
        quad, normal, kind = np.concatenate([quad, new]), np.concatenate([normal, way]), np.append(kind, np.full(len(new), G.WALL))
    return {**t, "quad": quad, "quad_normal": normal, "quad_kind": kind, "pos": pos, "kind": of_pos}


def opened_up(quad, normal, kind, hole, room, but=None):
    """Takes the part between two heights, room(x, y), out of all upright quads inside a hole. but: those that lie wholly in there stay."""
    if hole.is_empty:
        return quad, normal, kind
    shapely.prepare(hole)
    lines = shapely.linestrings(quad[:, :2, :2])
    near = np.flatnonzero(shapely.intersects(lines, hole))
    if but is not None:
        near = near[~shapely.covers(but, lines[near])]
    keep, new, of = np.ones(len(quad), bool), [], []
    for k in near:
        w = quad[k]
        a, b = w[0, :2], w[1, :2]
        long = np.hypot(*(b - a))
        inside = sorted(tuple(np.sort([np.dot(np.array(c) - a, b - a) / max(long, 1e-9) ** 2 for c in (g.coords[0], g.coords[-1])])) for g in shapely.get_parts(lines[k].intersection(hole)) if g.geom_type == "LineString")
        if not inside:
            continue
        keep[k] = False
        at = lambda u: np.array([w[0] + (w[1] - w[0]) * u, w[3] + (w[2] - w[3]) * u])             # its foot and its top there
        u = 0.0
        for u0, u1 in [*inside, (1.0, None)]:
            if (u0 - u) * long > .06:                  # what is narrower can't be seen, but it stops a car
                (p, p_), (r, r_) = at(u), at(u0)
                new.append([p, r, r_, p_])
                of.append(k)
            if u1 is None:
                break
            (p, p_), (r, r_) = at(u0), at(u1)
            low, high = room(*np.array([p[:2], r[:2]]).T)
            for z0, z1, z2, z3 in ((p[2], r[2], min(r_[2], low[1]), min(p_[2], low[0])), (max(p[2], high[0]), max(r[2], high[1]), r_[2], p_[2])):
                if z2 > z1 + .01 or z3 > z0 + .01:
                    new.append([[*p[:2], z0], [*r[:2], z1], [*r[:2], max(z2, z1)], [*p[:2], max(z3, z0)]])
                    of.append(k)
            u = u1
    new = np.array(new, float).reshape(-1, 4, 3)
    return np.concatenate([quad[keep], new]), np.concatenate([normal[keep], normal[of]]), np.concatenate([kind[keep], kind[of]])


def frame_of(s, a, b, n, quad, taken_, levels):
    """What is missing around an opening: the wall above it where the ground has none, and wings beside it, so that nobody looks into the earth between the tunnel and the walls of the cutting."""
    d = (b - a) / np.hypot(*(b - a))
    out = []
    lines = shapely.linestrings(quad[:, :2, :2])
    near = np.flatnonzero(shapely.dwithin(lines, LineString([a, b]), 2.5))
    floor = lambda p: float(np.nan_to_num(s.field.height(*np.reshape(p, (-1, 2)).T, 14.0), nan=np.nanmedian(s.field.height(*np.array([a, b, (a + b) / 2]).T, 14.0)))[0]) - DROP
    u = np.linspace(0, 1, max(int(np.hypot(*(b - a)) / .25), 2) + 1)
    p = a + (b - a) * u[:, None]
    top = [float(s.ceiling(*np.reshape(q, (-1, 2)).T, np.array([floor(q) + DROP]))[0]) for q in p]
    street = np.array([levels.at(np.zeros(len(p), int), *(p - n * v).T) for v in (.8, 1.6, 2.4)])
    street = np.where(street > np.array(top) - .5, street, np.nan)
    over = np.nanmax(np.vstack([street, np.array(top) + .1]), axis=0) + .9
    for i in range(len(u) - 1):
        c = (p[i] + p[i + 1]) / 2
        hit = near[shapely.intersects(lines[near], LineString([c - n * 1.6, c + n * .3]))]
        if not (quad[hit, 2:, 2].max(axis=1) > max(top[i], top[i + 1]) + .4).any():
            out.append([[*p[i], top[i]], [*p[i + 1], top[i + 1]], [*p[i + 1], over[i + 1]], [*p[i], over[i]]])
    for e, way in ((a, -d), (b, d)):
        wing = LineString([e, e + way * 2.5])
        taken = [taken_] + [g.buffer(-.1) for g in level_with(*in_lane(), wing, floor(e))]
        for g in shapely.get_parts(wing.difference(shapely.union_all(taken))):
            if g.geom_type != "LineString" or g.length < .1 or g.distance(Point(e)) > .2:
                continue
            q = np.array(sorted((np.array(c) for c in (g.coords[0], g.coords[-1])), key=lambda c: (c - e) @ d))
            f = [floor(c) for c in q]
            z = [float(levels.at(np.zeros(1, int), *np.reshape(c - n * .8, (-1, 2)).T)[0]) for c in q]
            high = [h if h > f_ + 1 else max(top[0 if e is a else -1] + .5, f_) for h, f_ in zip(z, f)]
            out.append([[*q[0], f[0] - .5], [*q[1], f[1] - .5], [*q[1], high[1]], [*q[0], high[0]]])
    # They face the open: seen from there, from the left to the right.
    return [w if (np.array(w[1][:2]) - np.array(w[0][:2])) @ np.array([-n[1], n[0]]) > 0 else [w[1], w[0], w[3], w[2]] for w in out]


def build(area, levels, B, overpasses):
    """The floors, walls and covers of the tunnels. B: overpasses.Builder."""
    O, CELL = overpasses, overpasses.CELL / 2                      # smaller squares: between two roads side by side the floor bends within a few metres
    open_ = ground()[1]
    for s in tunnels(area):
        shape = s.shape.intersection(B.frame.buffer(CELL))
        if shape.is_empty:
            continue
        x0, y0, x1, y1 = shape.bounds
        cells = np.array([box(x, y, x + CELL, y + CELL) for x in np.arange(np.floor(x0 / CELL) * CELL, x1, CELL) for y in np.arange(np.floor(y0 / CELL) * CELL, y1, CELL)])
        for g in in_strips([g for g in shapely.get_parts(shapely.intersection(cells[shapely.intersects(cells, shape)], shape)) if g.geom_type == "Polygon"], s.field):
            if g.geom_type != "Polygon" or g.area < .01:
                continue
            p = shapely.get_coordinates(shapely.get_parts(shapely.constrained_delaunay_triangles(g))).reshape(-1, 4, 2)[:, :3]
            z = s.height(*p.reshape(-1, 2).T)
            B.add(np.dstack([p, z.reshape(-1, 3)]), np.array([0, 0, 1.0]), O.ROAD, stops=True)
            B.add(np.dstack([p, s.ceiling(*p.reshape(-1, 2).T, z - .015).reshape(-1, 3)]), np.array([0, 0, -1.0]), O.CONCRETE, stops=True)
        faces = shapely.union_all([g.buffer(.1, cap_style="flat") for g in s.faces] + [g.buffer(.12) for g in posts(s.doors)])
        for g in shapely.get_parts(shapely.orient_polygons(s.shape)):
            for ring in (g.exterior, *g.interiors):
                for side in shapely.get_parts(LineString(ring.coords).difference(faces)):
                    c = shapely.get_coordinates(shapely.segmentize(side, 4.0))
                    for a, b in zip(c[:-1], c[1:]):
                        if np.hypot(*(b - a)) < .01 or not B.frame.intersects(Point(a)) and not B.frame.intersects(Point(b)):
                            continue
                        p = np.array([a, b])
                        n = np.array([a[1] - b[1], b[0] - a[0], 0]) / np.hypot(*(b - a))               # into the tunnel, which lies on the left
                        z = s.height(*p.T)
                        top = s.ceiling(*p.T, z - .015)
                        B.upright(p, z - .3, top, n, O.CONCRETE, stops=True)
                        # A road in the open right beside it: from there one would look through the back of this wall, and drive through it.
                        beside = open_.height(*((a + b) / 2 - n[:2])[:, None], 1.5)[0]
                        if abs(beside - z.mean()) < 4:
                            B.upright(p, np.minimum(z, beside) - .3, top + .2, -n, O.CONCRETE, stops=True)


# --- Lanes, for roads.py ----------------------------------------------------------------------------

SPEED = 22.0, 14.0              # on the ring road and the motorways, on a slip road (m/s)
STRAIGHT, RIGHT, LEFT, BACK = range(4)          # as in roads.py


def way_of(v, turned):
    """1: one drives along its line, -1: against it, 0: both."""
    return {"Double sens": 0, "Sens inverse": -1}.get(v.p["sens_de_circulation"], 1) * (-1 if turned else 1)


class Road:
    """Some pieces in a row as roads.py wants its streets (roads.Street)."""
    fast = True

    def __init__(self, row, line, knots):
        v = row[0][0]
        self.pieces, self.ring, self.line, self.p, self.knots = [w for w, _ in row], v.ring, line, v.p, knots
        self.name = "Boulevard Périphérique" if v.ring else ""
        self.major = True
        self.speed = SPEED[v.p["nature"] != "Type autoroutier"]
        self.ends, self.cut, self.mouth, self.partner = [None, None], [0.0, 0.0], [0.0, 0.0], [None, None]
        self.at = np.linspace(0, line.length, max(int(line.length / 2), 2) + 1)
        n, way = v.lanes, way_of(*row[0])
        self.lanes = [[max(n // 2, 1)] * 2, [n, 0], [0, n]][way]
        self.width = sum(self.lanes) * LANE
        self.l = self.r = np.full(len(self.at), self.width / 2)
        self.wide, self.parking, self.beside = np.zeros(len(self.at), bool), [0, 0], np.ones(len(self.at))

    def side(self, e):
        """The road as seen from its end e: a line that leads away from it."""
        return self.line if e == 0 else shapely.reverse(self.line)


def on_it(line):
    """Whether this street of the register ends on the ring road itself: a gate for its own workers, closed to all others."""
    return any(knot in joints() for knot in (key(line.coords[0]), key(line.coords[-1])))


@functools.cache
def joints():
    return {q for v in roads() if v.ring for q in v.knots}


def rows(pieces, taken, long=450.0):
    """Pieces that are one road in truth: the register cuts it at every bridge and border, and pieces of 5 m leave no room for a lane.
    taken: the ends of all other streets. Returns [[(piece, whether it runs the other way)]]."""
    at = {}
    for v in pieces:
        for e in (0, 1):
            at.setdefault(v.knots[e], []).append((v, e))
    out, done = [], set()

    def grow(row, length):
        """Goes on from the end of the row."""
        while True:
            v, turned = row[-1]
            here = v.knots[0 if turned else 1]
            others = [(w, e) for w, e in at[here] if w is not v]
            if len(at[here]) != 2 or not others or here in taken:
                return length
            w, e = others[0]
            if id(w) in done or w.ring != v.ring or w.lanes != v.lanes or way_of(w, e == 1) != way_of(v, turned) or min(length, w.line.length) > 60 and length + w.line.length > long:
                return length
            done.add(id(w))
            row.append((w, e == 1))
            length += w.line.length
    for v in pieces:
        if id(v) in done:
            continue
        done.add(id(v))
        row = [(v, False)]
        length = grow(row, v.line.length)
        back = [(w, not t) for w, t in reversed(row)]
        grow(back, length)
        out.append([(w, not t) for w, t in reversed(back)])
    return out


def network(frame, taken=()):
    """All pieces that lead somewhere, as streets."""
    out = []
    for row in rows([v for v in roads() if (v.level == CLOSED).sum() * STEP <= 12], taken):
        q = [np.asarray(v.line.coords)[::-1 if t else 1] for v, t in row]
        line = LineString(np.concatenate([q[0], *(c[1:] for c in q[1:])]))
        ends = [row[0][0].knots[1 if row[0][1] else 0], row[-1][0].knots[0 if row[-1][1] else 1]]
        for g in shapely.get_parts(line.intersection(frame)):
            if g.geom_type == "LineString" and g.length > 4:
                c = np.asarray(g.coords)
                out.append(Road(row, g, tuple(ends[e] if np.hypot(*(c[-e] - line.coords[-e])) < .01 else key(c[-e]) for e in (0, 1))))
    return out


def cuts(ends):
    """How far from a junction of fast roads alone the lanes of each end. ends: [(road, 0 or 1)].
    A slip road begins where it has a roadway of its own: its line in the register runs on to the middle of the ring road."""
    far = [6.0] * len(ends)
    lines_ = [s.side(e) for s, e in ends]
    way = []
    for l in lines_:
        q = np.array(l.interpolate(min(25.0, l.length)).coords[0]) - l.coords[0]
        way.append(q / max(np.hypot(*q), 1e-6))
    more = sorted({s.width for s, _ in ends})
    for a, (s, _) in enumerate(ends):
        if len(ends) > 1 and len(more) > 1:
            far[a] = 22.0
        for b, (t, _) in enumerate(ends):
            if a == b or way[a] @ way[b] < .7 or (s.width, -a) > (t.width, -b):
                continue
            # The narrower one leaves the other.
            at = np.arange(4.0, lines_[a].length, 3.0)
            free = shapely.distance(shapely.line_interpolate_point(lines_[a], at), lines_[b]) > (s.width + t.width) / 2 - .5
            far[a] = max(far[a], float(at[np.argmax(free)]) if free.any() else lines_[a].length)
    return [min(q, s.line.length * .8) for q, (s, _) in zip(far, ends)]


def turns(arms_in, arms_out):
    """Which lane leads on into which one, at a junction of fast roads alone. arms_*: [(lanes from right to left, road, point where they end or begin, direction of travel there)].
    Returns [(lane, lane, whether it gives way)]."""
    out = []
    if not arms_in or not arms_out:
        return out
    middle = np.mean([p for _, _, p, _ in (*arms_in, *arms_out)], axis=0)
    ahead = np.sum([d for *_, d in (*arms_in, *arms_out)], axis=0)
    across = np.array([ahead[1], -ahead[0]]) / max(np.hypot(*ahead), 1e-6)                    # to the right
    order = lambda arms: [(n, road) for lanes, road, _, _ in sorted(arms, key=lambda a: -((a[2] - middle) @ across)) for n in lanes]
    a, b = order(arms_in), order(arms_out)
    extra = len(a) - len(b)
    if extra >= 0:                                    # lanes end on the right
        pairs = [(i, max(i - extra, 0)) for i in range(len(a))]
    else:                                             # new ones begin there
        pairs = [(max(k + extra, 0), k) for k in range(len(b))]
    # Every lane of the ring road leads on along it: some would only lead to an exit, and nobody could drive all around.
    along = [k for k in range(len(b)) if b[k][1].ring]
    left = [k for k in range(len(b)) if along and k > along[-1]]
    if left and all(road.ring for _, road in a):              # an exit on the left takes its lanes from there
        pairs = [(0, k) for k in range(along[0])] + [(min(j, len(a) - 1), k) for j, k in enumerate(along)] + [(max(len(a) - len(left) + j, 0), k) for j, k in enumerate(left)]
    for i in range(len(a)):
        to = [k for q, k in pairs if q == i] or [i]
        if along and a[i][1].ring and not set(to) & set(along):
            pairs.append((i, min(along, key=lambda k: abs(k - to[0]))))
    for i, k in pairs:
        rivals = [q for q, w in pairs if w == k and q != i]
        yields = any((a[q][1].ring, a[q][1].width, q) > (a[i][1].ring, a[i][1].width, i) for q in rivals)
        out.append((a[i][0], b[k][0], yields))
    return out


def pieces_of(turn, lanes):
    """The pieces of a turn between two fast lanes, also at a junction with other streets. None if one of them is an ordinary street."""
    a, b = lanes[turn["start"]], lanes[turn["end"]]
    return turn.get("pieces") or ([*a["pieces"], *b["pieces"]] if "pieces" in a and "pieces" in b else None)


def leads_to(turn, lanes):
    """The pieces of the slip road that a turn leads to from an ordinary street, or comes from. None if it is no such turn."""
    a, b = lanes[turn["start"]], lanes[turn["end"]]
    return None if ("pieces" in a) == ("pieces" in b) else (a if "pieces" in a else b)["pieces"]


def onto(way, z):
    """The heights z of the points of a turn between a street and a slip road ("pieces"), made right where it lies on the slip road's viaduct or in its tunnel already."""
    xy, mine, z = np.asarray(way["points"])[:, :2], {v.id for v in way["pieces"]}, z.copy()
    tree, found = _spans_at()
    # How high the slip road is at the street. The viaduct it leads to can pass right above the turn: at two places five turns ran 8 m up in the air.
    level = min(((np.hypot(*(xy - v.xy[-e]).T).min(), v.z[-e]) for v in way["pieces"] for e in (0, 1)), key=lambda a: a[0])[1]
    for k in np.unique(tree.query(shapely.points(xy), predicate="intersects")[1]):
        if mine & {v.id for v in found[k].pieces}:
            on = np.flatnonzero(shapely.contains_xy(found[k].shape, *xy.T))
            there = found[k].height(*xy[on].T)
            there = np.where((z[on] > there) & (z[on] < there + .6), z[on], there)               # the street still covers the first metres of the viaduct
            ok = np.abs(there - level) < 2.0
            z[on[ok]] = there[ok]
    return z


def meet_streets(lanes, turns, height, log=print):
    """Saves for `met` how high the streets lie where they meet the end of a slip road. height(points): the finished ground."""
    at = collections.defaultdict(list)
    for v in roads():
        for e in (0, 1):
            at[v.knots[e]].append((v, e))
    ends = {(v.id, e): v for some in at.values() if len(some) == 1 for v, e in some}
    names, places = [], []
    for t in turns:
        some = leads_to(t, lanes)
        if not some:
            continue
        out = "pieces" in lanes[t["end"]]                              # onto the slip road
        q = np.asarray(t["points"])[::1 if out else -1, :2]                      # from the street
        own = {v.id for v in some}
        near = [(np.hypot(*(ends[k].xy[-k[1]] - q[-1])), k) for k in ends if k[0] in own]
        if not near or min(near)[0] > 40:
            continue
        k = min(near)[1]
        on = np.flatnonzero(shapely.contains_xy(strip(ends[k], 0, len(ends[k].at) - 1, ends[k].half + .3), *q.T))
        if not len(on) or on[0] > 0:
            names.append(k)
            places.append(q[on[0] - 1 if len(on) else -1])                                  # the last place before it, not one where the turn swings out of it again
    if not places:
        return
    z, found = height(np.array(places)), collections.defaultdict(list)
    for k, h in zip(names, z):
        if not np.isnan(h):
            found[k].append(float(h))
    found = {k: float(np.median(h)) for k, h in found.items()}
    off = {k: h + DROP - ends[k].z[-k[1]] for k, h in found.items()}
    log("  %d slip roads begin or end at a street, %d of them more than 0.2 m above or below it" % (len(found), sum(abs(o) > .2 for o in off.values())))
    for k, o in off.items():
        if abs(o) >= 2.5:
            log("  WARNING: a slip road ends %.1f m off the street at game position %.0f, %.0f" % (o, ends[k].xy[-k[1]][0] - 652000, 6861800 - ends[k].xy[-k[1]][1]))
    path = os.path.join(sources.RAW, "ring_ends.pickle")
    with open(path + ".part", "wb") as f:
        pickle.dump(found, f)
    os.replace(path + ".part", path)
    return off


def ease(lanes, turns, log=print):
    """Puts the turns of EASED in the place of those that roads.py worked out."""
    for line in EASED:
        q = np.array(line) * [1, -1] + [652000, 6861800]
        off = [np.hypot(*(np.asarray(t["points"])[0, :2] - q[0])) + np.hypot(*(np.asarray(t["points"])[-1, :2] - q[-1])) if "pieces" in lanes[t["end"]] else np.inf for t in turns]
        k = int(np.argmin(off))
        if off[k] > 4.0:
            log("  WARNING: no turn at game position %.0f, %.0f to ease" % line[0])
            continue
        turns[k]["points"] = q
        to = lanes[turns[k]["end"]]
        to["points"] = np.concatenate([q[-1:], np.asarray(to["points"])[1:, :2]])


def keep(lanes, turns):
    """Saves for `turned` how cars get from one fast road to the next, or from a street onto a slip road (roads.py)."""
    path = os.path.join(sources.RAW, "ring_turns.pickle")
    with open(path + ".part", "wb") as f:
        pickle.dump([(np.asarray(w["points"])[:, :2], [v.id for v in some]) for w in turns if (some := pieces_of(w, lanes) or leads_to(w, lanes))], f)
    os.replace(path + ".part", path)


def heights(ways):
    """The height of the road at the points of fast lanes and turns: for the places where it is not the ground."""
    # Two roads one above the other: only the pieces that a way belongs to have a say. Where they lie on a viaduct or in a tunnel with others beside them, its surface counts.
    out, (tree, found) = [], _spans_at()
    for w in ways:
        xy = np.asarray(w["points"])[:, :2]
        z = Field(w["pieces"]).height(*xy.T, 30.0) - DROP + .015
        mine = {v.id for v in w["pieces"]}
        for k in np.unique(tree.query(shapely.points(xy), predicate="intersects")[1]):
            if mine & {v.id for v in found[k].pieces}:
                on = np.flatnonzero(shapely.contains_xy(found[k].shape, *xy.T))
                there = found[k].field.height(*xy[on].T, 8.0) - DROP + .015
                on, there = on[~np.isnan(there)], there[~np.isnan(there)]
                z[on] = np.where(np.abs(there - z[on]) < 1.2, there, z[on])
        out.append(z)
    return out


def driven(lanes, turns, frame):
    """A function that tells whether cars drive across the line from a to b at the height z, or closer than AT_LEAST to it."""
    ways = [w for w in lanes if "pieces" in w] + [{**w, "pieces": some} for w in turns if (some := pieces_of(w, lanes) or leads_to(w, lanes))]
    ways = [w for w in ways if len(w["points"]) > 1]
    lines = [LineString(np.asarray(w["points"])[:, :2]) for w in ways]
    near = np.flatnonzero(shapely.intersects(np.array(lines, dtype=object), frame)) if lines else []
    ways, lines = [ways[k] for k in near], [lines[k] for k in near]
    tree, z_of = shapely.STRtree(lines), heights(ways)

    def crossed(a, b, z):
        edge = LineString([a, b])
        for k in tree.query(edge, predicate="dwithin", distance=AT_LEAST):
            q = np.asarray(ways[k]["points"])[:, :2]
            s = lines[k].project(shapely.get_point(shapely.shortest_line(lines[k], edge), 0))
            if abs(np.interp(s, np.append(0, np.cumsum(np.hypot(*np.diff(q, axis=0).T))), z_of[k]) - z) < 1.2:
                return True
        return False
    return crossed


@functools.cache
def _spans_at():
    return shapely.STRtree([s.shape for s in spans()]), spans()


def right(ways, z):
    """The heights z of the ground at the points of fast lanes and turns, made right where a deck or the floor of a tunnel carries the road. On the ground the ground is right: there it may lie
    on a bridge over a cutting, or beside a street that is a little higher."""
    out = []
    for w, there in zip(ways, z):
        road, q = heights([w])[0], shapely.points(np.asarray(w["points"])[:, :2])
        near = np.argmin([shapely.distance(v.line, q) for v in w["pieces"]], axis=0)
        s = np.array([shapely.line_locate_point(w["pieces"][k].line, p) for k, p in zip(near, q)])
        lies = np.array([w["pieces"][k].level[min(int(round(u / STEP_OF(w["pieces"][k]))), len(w["pieces"][k].at) - 1)] == GROUND for k, u in zip(near, s)])
        out.append(np.where(lies & (np.abs(road - there) < .5), there, road))
    return out


def in_the_open(ways):
    """The lines of these lanes and turns, as far as they lie on the ground, and a little further: what stands above a tunnel or below a viaduct is in nobody's way."""
    out = []
    tree, _ = ground()
    for w in ways:
        if len(w["points"]) < 2:
            continue
        line = LineString(np.asarray(w["points"])[:, :2])
        if "pieces" not in w:
            out.append(line)
            continue
        some = tree.geometries[tree.query(line, predicate="intersects")]
        if len(some):
            out += [g for g in shapely.get_parts(line.intersection(shapely.union_all(some).buffer(8))) if g.geom_type == "LineString" and g.length > .5]
    return out


def takes(shape):
    """Whether the ring road lies in this place, on the ground or on a viaduct."""
    tree, _ = ground()
    some, all_ = _spans_at()
    return bool(len(tree.query(shape, predicate="intersects"))) or any(all_[k].level == DECK for k in some.query(shape, predicate="intersects"))


def on_the_plan(area):
    """Its outlines for the map: [(shape, how bright)], the tunnels first and the viaducts last."""
    frame = box(*area)
    tree, _ = ground()
    some = [(s.shape, .62 if s.level == UNDER else 1.0, s.level == DECK) for s in spans() if s.shape.intersects(frame)]
    return [(g, bright) for g, bright, deck in some if not deck] + [(g, 1.0) for g in tree.geometries[tree.query(frame, predicate="intersects")]] + [(g, bright) for g, bright, deck in some if deck]


def lines(streets, lanes, turns):
    """The white paint of the ring road and its slip roads: [(quads (n, 4, 2), pieces)]. Dashes of 3 m between the lanes, one every 13 m, and a line along both edges,
    which stops on the right where other lanes join or leave."""
    out = []

    def along(points):
        """A lane every 2 m or so."""
        line = LineString(np.asarray(points)[:, :2])
        return line, np.linspace(0, 1, max(int(line.length / 2), 2) + 1)

    def paint(q, wide, dash, gap, pieces):
        line = LineString(q)
        if gap:
            u = np.arange(gap / 2, line.length - dash, dash + gap)
        else:
            n = max(int(np.ceil(line.length / dash)), 1)
            u, dash = np.arange(n) * line.length / n, line.length / n
        if len(u):
            a, b = (shapely.get_coordinates(shapely.line_interpolate_point(line, w)) for w in (u, u + dash))
            d = (b - a) / np.maximum(np.hypot(*(b - a).T), 1e-6)[:, None]
            side = np.column_stack([-d[:, 1], d[:, 0]]) * wide / 2
            out.append((np.stack([a - side, b - side, b + side, a + side], axis=1), pieces))

    def between(v, w, pieces):
        (a, f), (b, _) = along(v), along(w)
        paint(sum(shapely.get_coordinates(shapely.line_interpolate_point(l, f, normalized=True)) for l in (a, b)) / 2, .15, 3.0, 10.0, pieces)

    def edge(v, side, pieces):
        """side: 1 on the left, -1 on the right."""
        line, f = along(v)
        q = shapely.get_coordinates(shapely.line_interpolate_point(line, f, normalized=True))
        d = np.gradient(q, axis=0)
        d /= np.maximum(np.hypot(*d.T), 1e-6)[:, None]
        paint(q + np.column_stack([-d[:, 1], d[:, 0]]) * side * (LANE / 2 + .2), .2, 6.0, 0, pieces)

    rows_ = collections.defaultdict(dict)
    for i, l in enumerate(lanes):
        if "pieces" in l:
            rows_[l["street"], l["way"]][l["k"]] = i
    for row in rows_.values():
        order = [lanes[row[k]] for k in sorted(row)]
        for v, w in zip(order, order[1:]):
            between(v["points"], w["points"], v["pieces"])
        edge(order[0]["points"], -1, order[0]["pieces"])
        edge(order[-1]["points"], 1, order[-1]["pieces"])
    # Across the junctions the paint goes on between those who stay side by side.
    at = {}
    for t in turns:
        if "pieces" in t:
            at.setdefault(t["node"], []).append(t)
    for some in at.values():
        ways = {(t["start"], t["end"]): t for t in some}
        alone = len({lanes[t["start"]]["street"] for t in some} | {lanes[t["end"]]["street"] for t in some}) == 2
        for t in some:
            a, b = lanes[t["start"]], lanes[t["end"]]
            if t["kind"] != STRAIGHT:
                continue
            next_ = ways.get((rows_[a["street"], a["way"]].get(a["k"] + 1), rows_[b["street"], b["way"]].get(b["k"] + 1)))
            if next_:
                between(t["points"], next_["points"], t["pieces"])
            elif a["k"] == a["n"] - 1 and b["k"] == b["n"] - 1 and a["pieces"][0].ring == b["pieces"][0].ring:
                edge(t["points"], 1, t["pieces"])
            if alone and a["k"] == b["k"] == 0:
                edge(t["points"], -1, t["pieces"])
    return out
