"""Cafés with a terrace, for bake.py: where the sidewalk before a shop front has room for tables and for people to walk by.

A café takes whole bays of a facade, as scripts/paris/paris_facades.gd counts them. Its tables stand in rows along the wall, both
chairs of each look at the street. The footpaths of roads.py go around them.
"""
import math

import numpy as np
import shapely
from scipy.spatial import cKDTree
from shapely.geometry import Point, Polygon

import buildings as BU
import ground as G

BAY = (2.35, 2.5, 2.75, 3.0, 4.2, 2.9)      # as in ParisFacades
NAMES = (4, 4, 4, 9, 9, 22, 22, 42, 42, 61, 18, 1)      # cells of ParisNames.SHOPS: café, brasserie, bistrot, restaurant, wine bar, tea room, tobacconist
APART = 42.0            # between two cafés (m)
PASS = 1.75             # room left for people to walk by
ROW = 1.32              # depth of a row of tables
SET = 1.42              # width of a table with its two chairs
AISLE = .72             # half the way to the café's door


def bays_of(a, b, home):
    """What ParisFacades.read() makes of a wall: number of bays, the door's bay, and whether there are shops."""
    a, b = np.round(a * 256) / 256, np.round(b * 256) / 256          # as bake.py writes them
    length = math.dist(a, b)
    if length < 1.7 or home["eave"] - home["base"] < 2.4:
        return 0, -1, False
    style, seed = home["style"], int(home["seed"])
    n = max(int(math.floor(length / BAY[style] + .5)), 1)
    shops = length > 3.4 and style != BU.MONUMENT and home["first"] > 3.0 and (seed * 7) % 10 < (4 if style == BU.MODERN else 7)
    return n, (seed * 13 + int(length)) % n if n > 1 else -1, shops


def ends_of(a, b):
    """A name for a wall that stays the same when others go."""
    return tuple(np.round([*a[:2], *b[:2]], 2).tolist())


def sites(r, b, levels, planted):
    """All places for a terrace in a sheet of the map: [(how nice, dict(ends, bay, bays, area: Polygon, p, along, out: its left end
    at the wall and directions, wide, deep, rows))]. ends: see ends_of()."""
    area, kinds = r["area"], levels.kind
    at = lambda q: kinds[np.clip(((area[3] - q[..., 1]) * 2).astype(int), 0, kinds.shape[0] - 1), np.clip(((q[..., 0] - area[0]) * 2).astype(int), 0, kinds.shape[1] - 1)]
    trees = cKDTree(planted[:, :2])
    B, A, C, who = b["buildings"], np.asarray(b["wall_a"])[:, :2], np.asarray(b["wall_b"])[:, :2], b["wall_of"]
    street = np.flatnonzero(np.asarray(b["wall_street"]) > 0)
    corners = cKDTree(np.concatenate([A[street], C[street]]))
    found = []
    for i in street:
        p, q = A[i], C[i]
        rng = np.random.default_rng([1984, int(p[0] * 10), int(p[1] * 10)])
        n, door, shops = bays_of(p, q, B[who[i]])
        if not shops:
            continue
        length = math.dist(p, q)
        d = (q - p) / length
        o = np.array([d[1], -d[0]])
        bay = length / n
        for first, last in ((0, door), (door + 1, n)) if door >= 0 else ((0, n),):
            most = max(int(13.0 / bay), 1)
            if last - first > most:
                # The end of a long front: at the corner, or away from the door.
                first, last = (last - most, last) if first > 0 or rng.random() < .5 else (first, first + most)
            wide = (last - first) * bay
            if wide < 3.6:
                continue
            u = np.arange(first * bay + .2, last * bay - .1, .4)
            v = np.arange(.75, 8.5, .25)
            ok = np.isin(at(p + d * u[:, None, None] + o * v[None, :, None]), (G.SIDEWALK, G.LANE)).all(axis=0)
            deep = .75 + .25 * (len(v) if ok.all() else int(np.argmin(ok))) - .25
            rows = min(int((deep - PASS) / ROW), 3)
            if rows < 1:
                continue
            reach = rows * ROW + .15
            left = p + d * first * bay
            shape = Polygon([left, left + d * wide, left + d * wide + o * reach, left + o * reach])
            if len(trees.query_ball_point(left + d * wide / 2 + o * reach / 2, 8)) and any(shape.distance(Point(t)) < .35 for t in planted[trees.query_ball_point(left + d * wide / 2 + o * reach / 2, 9), :2]):
                continue
            # Nicest at a corner, with much room, and seen from afar.
            open_ = np.isin(at(left + d * wide / 2 + o * np.arange(2, 30, 1.0)[:, None]), (G.SIDEWALK, G.STREET, G.LANE, G.GARDEN, G.GUTTER, G.CURB, G.BRIDGE, G.PATH, G.WATER, G.WALL)).sum()
            corner = min(math.dist(p, left), math.dist(q, left + d * wide)) < .3
            found.append((rows * .9 + wide * .08 + open_ * .05 + corner * 1.0 + rng.random() * 1.4, dict(ends=ends_of(p, q), bay=first, bays=last - first, p=left, along=d, out=o, wide=wide, deep=reach, rows=rows, area=shape)))
    return found


def choose(found, log):
    """The nicest of the places of all sheets, not too close to each other, with name and color."""
    out, near = [], {}
    for _, c in sorted(found, key=lambda f: (-f[0], f[1]["ends"])):
        m = np.array(c["area"].centroid.coords[0])
        i, j = int(m[0] // APART), int(m[1] // APART)
        if any(math.dist(m, e) < APART for u in (-1, 0, 1) for v in (-1, 0, 1) for e in near.get((i + u, j + v), ())):
            continue
        near.setdefault((i, j), []).append(m)
        # Each draws its own: from one sequence for all of them, a single place more or less gave every cafe behind it another name, and all sheets had to be published again.
        rng = np.random.default_rng([1984, int(m[0]), int(m[1])])
        c["name"], c["color"] = int(rng.choice(NAMES)), int(rng.integers(0, 5))
        out.append(c)
    log("  %d cafés with a terrace, of %d places for one" % (len(out), len(found)))
    return out


SEAT = (.34, .30, .22)      # a chair of the model "cafe" in street_things.py: beside and behind the middle, and how far it turns to the table


def furnish(cafes, put, height, in_lane):
    """Tables, hedges at both ends, the menu, light. put(kind, place, direction, room, number...). Nothing stands
    where in_lane(place, size) says that a car would hit it. Returns the guests on the chairs: x, y, height of the ground, angle as in street_things.place(), a number for who it is and how they sit."""
    guests = []
    for c in cafes:
        rng = np.random.default_rng([5, int(c["p"][0] * 10), int(c["p"][1] * 10)])
        p, d, o = c["p"], c["along"], c["out"]
        middle = c["wide"] / 2
        busy = rng.uniform(.4, .9)
        for k in range(c["rows"]):
            v = .22 + (k + .5) * ROW
            for lo, hi in ((.42, middle - AISLE), (middle + AISLE, c["wide"] - .42)):
                n = int((hi - lo) / SET)
                for j in range(n):
                    q = p + d * (lo + (hi - lo) * (j + .5) / n) + o * v
                    room = not in_lane(q, .5)
                    if room:
                        put("cafe", q, o, 0, c["color"])
                    first = rng.random() < busy
                    for s, there in ((-1, first), (1, rng.random() < (.75 if first else busy * .3))):
                        if there and room:
                            seat, way = q + d * s * SEAT[0] - o * SEAT[1], o - d * s * SEAT[2]
                            guests.append((*seat, height(seat), math.atan2(way[1], way[0]), int(rng.integers(0, 1000))))
        for u in (.17, c["wide"] - .17):
            for v in np.arange(.6, c["deep"] - .3, 1.02):
                q, plant = p + d * u + o * v, float(rng.integers(0, 6))
                if not in_lane(q, .3):
                    put("planter", q, d if u < 1 else -d, 0)
                    put("shrub", q, o, 0, plant, .52, z=height(q) + .40)
        put("menu", p + d * (middle - AISLE - .05) + o * (c["deep"] + .12), o, 0)
        lights = max(int(c["wide"] / 5 + .5), 1)
        for k in range(lights):
            put("cafe_light", p + d * c["wide"] * (k + .5) / lights + o * c["deep"] * .4, o, 0)
    return guests
