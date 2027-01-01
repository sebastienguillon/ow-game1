"""Third step of bake.py: roofs, party walls and the list of facades.

A roof is the building's outline cut along lines at a fixed distance from its free edges (street and court).
The height only depends on that distance: steep at first, then nearly flat, as Paris builds its attics.
Churches and towers without a model of their own get their naves, towers and domes from blocks.py.
Facades are only described here (where, how high, which style); the game builds their windows.
"""
import math

import numpy as np
import shapely
from shapely import STRtree
from shapely.geometry import LineString
from shapely.ops import polygonize

import blocks
import ground as G
from ground import SNAP
import terrain

# Styles of facades. Also in scripts/paris/paris_facades.gd.
OLD, RESTORATION, HAUSSMANN, MODERN, MONUMENT, INTERWAR = range(6)
# Roof finishes.
ZINC, SLATE, TILES, FLAT, STONE = range(5)
NOTHING = -1
NEW = 21.0               # m, no higher are houses that only today's register knows
TOWER = 34.0             # m from the ground to the edge of the roof
FLOOR = {OLD: 3.0, RESTORATION: 3.1, HAUSSMANN: 3.25, MODERN: 2.85, MONUMENT: 5.0, INTERWAR: 3.0}
GROUND_FLOOR = {OLD: 3.5, RESTORATION: 3.8, HAUSSMANN: 4.2, MODERN: 3.4, MONUMENT: 5.0, INTERWAR: 3.8}
LEDGE = 0.30                    # The gutter in front of the steep part.
STEEP = 1.5                     # The steep part ends this far from the wall.
SPECIAL = ("Eglise", "Chapelle", "Monument", "Tour, donjon")


def low_of(g, p, h):
    """Height of the ground at a building: the register does not know it for all."""
    if p["altitude_minimale_sol"]:
        return p["altitude_minimale_sol"]
    return float(np.percentile(h.at(h.ground, shapely.get_coordinates(g.buffer(1.5))), 10))


def year_of(p):
    return int(p["date_d_apparition"][:4]) if p.get("date_d_apparition") else 0


def describe(homes, r, log):
    """Per building: heights and style."""
    h = r["h"]
    out = []
    # What was built since 1984 looks like the older houses around it: something like them stood there.
    old = [(g, p) for g, p in homes if 0 < year_of(p) < 1984 and p["nature"] not in SPECIAL]
    older = STRtree([g for g, _ in old])
    known = [(g, p["hauteur"]) for g, p in homes if (p.get("hauteur") or 0) > 3 and p.get("altitude_minimale_toit") and g.area > 60]
    around = STRtree([g for g, _ in known])

    def usual(g):
        near = around.query(g, predicate="dwithin", distance=30)
        return min(float(np.median([known[k][1] for k in near])), 18.0) if len(near) else 0
    for g, p in homes:
        # The same luck in whichever sheet of the map the house is looked at.
        rng = np.random.default_rng([1984, *(int(v) for v in g.representative_point().coords[0])])
        year = year_of(p)
        if year >= 1984 and old:
            near = older.query(g, predicate="dwithin", distance=30)
            years = sorted(year_of(old[k][1]) for k in near if old[k][0].area > 60)
            year = years[len(years) // 2] if years else 1970
        inner = g.buffer(-0.8)
        x0, y0, x1, y1 = g.bounds
        X, Y = np.meshgrid(np.arange(x0 + 0.25, x1, 0.5), np.arange(y0 + 0.25, y1, 0.5))
        m = shapely.contains_xy(inner if inner.area > 4 else g, X, Y)
        q = np.column_stack([X[m], Y[m]])
        z = h.at(h.top, q) if len(q) else np.array([low_of(g, p, h) + 6.0])
        low, high = np.percentile(z, [12, 92])
        ground = low_of(g, p, h)
        eave = p.get("altitude_minimale_toit") or 0
        # The register's gutter height, unless the laser scan clearly disagrees.
        if not (low - 6 < eave < high + 1.0) or eave < ground + 2:
            eave = low
        # A court or a building site within the outline, or a house newer than the scan: it came out as a slab.
        if eave < ground + 2.5 and g.area > 40 and not str(p.get("cleabs")).startswith("FORMER"):
            covered, tall = z[z > ground + 2.5], p.get("hauteur")
            if tall is None:
                tall = np.percentile(covered, 20) - ground if len(covered) > .35 * len(z) else usual(g) if str(p.get("date_creation")) > "2016" else 0
            if tall > 3:
                eave = ground + (tall if year_of(p) and year_of(p) < 1984 else min(tall, NEW))
                high = max(high, eave + 2)
        # So many old towers carry a date around 1991 or 2002 that only the later ones count as new.
        if (year_of(p) or int(str(p.get("date_creation") or 0)[:4]) - 9) >= 2003 and eave > ground + 28 and int(str(p.get("cleabs"))[8:] if str(p.get("cleabs")).startswith("BATIMENT") else 0) not in G.outer_towns.TOWERS:
            eave = ground + 28
            high = eave + 2
        lower = next((v for k, v in G.outer_towns.TOWERS.items() if v and p.get("cleabs") == "BATIMENT%016d" % k), None)
        if lower:
            eave, high = ground + lower, ground + lower + 2
        rise = float(np.clip(high - eave, 0, 9))
        special = p["nature"] in SPECIAL and g.area > 60        # not fountains and statues
        public = p["usage_1"] in ("Commercial et services", "Religieux") and g.area > 900
        if p["nature"] in SPECIAL:
            style = MONUMENT
        elif year >= 1945 or year_of(p) >= 1984 and high - ground > 33:
            style = MODERN
        elif year >= 1915:
            style = INTERWAR
        elif not year and high - ground > 33:
            style = MODERN                     # a tower, for offices too
        elif public:
            style = MONUMENT
        elif year >= 1850:
            style = HAUSSMANN
        elif year >= 1800:
            style = RESTORATION
        elif year:
            style = OLD
        elif g.area > 4000 and high - ground < 12:
            style = MODERN                     # the slab under some towers
        else:
            style = [OLD, RESTORATION, HAUSSMANN][int(rng.integers(3))]
        code = (p.get("materiaux_de_la_toiture") or "")[:1]
        roof = {"1": TILES, "2": SLATE, "3": ZINC, "4": FLAT}.get(code, SLATE if special else ZINC)
        if rise < 1.0 or style == MODERN and rise < 2.5 or style == MONUMENT and g.area < 60:
            roof = FLAT
        elif roof == FLAT:
            roof = ZINC
        home = dict(poly=g, year=year, eave=float(eave), rise=rise, style=style, roof=roof, special=special, seed=int(rng.integers(1, 250)), name=p.get("nature"), low=ground)
        if special:
            home["eave"], home["shape"], stack = blocks.blocks(g, h, float(eave))
            home["rise"], home["blocks"] = home["shape"][-1][1], blocks.triangles(stack)
        out.append(home)
    return out


TOWER_OF_1200 = shapely.Point(653062.8, 6861693.7).buffer(2.9)          # the survey draws a tower of the city wall (small_sights.py) as part of the house behind it


def cut_away(B, frame):
    """The houses without the strips that belong to the fronts of monuments_squares.py: what lies behind keeps its height and its style."""
    import monuments_squares
    strips = [g for g in (*monuments_squares.strips(), TOWER_OF_1200) if g.intersects(frame)]
    if not strips:
        return B
    zone = shapely.union_all(strips)
    out = []
    for home in B:
        if home["special"] or not home["poly"].intersects(zone):
            out.append(home)
            continue
        out += [{**home, "poly": shapely.set_precision(g, 0)} for g in shapely.get_parts(shapely.difference(home["poly"], zone, grid_size=SNAP)) if g.geom_type == "Polygon" and g.area > 3]
    return out


def shape_of(b):
    """The roof as (distance from the wall, height above the eave) points; between them it is straight."""
    if b["special"]:
        return b["shape"]
    if b["roof"] == FLAT:
        return [(0.0, 0.0)]
    far, rise = b["far"], b["rise"]
    if b["style"] in (HAUSSMANN, RESTORATION, INTERWAR, MONUMENT) and rise > 2.2 and far > STEEP + 0.5:
        steep = min(rise * 0.8, 3.0)
        top = min(rise, steep + (far - STEEP) * 0.45)
        return [(0.0, 0.0), (LEDGE, 0.05), (STEEP, steep), (max(far * 0.96, STEEP + 0.4), top)]
    top = min(rise, far * 1.0)
    return [(0.0, 0.0), (max(far * 0.96, 0.3), top)]


def build(r, levels, log=print):
    homes = [(g, p) for g, p in r["homes"] if not p["construction_legere"]]
    frame = shapely.box(*r["area"])
    # Without the grid of ground.py, which is lost on the disk: the same roofs from whichever step the bake starts.
    homes = [(shapely.set_precision(g, 0), p) for g, p in homes if frame.contains(g.representative_point())]
    B = cut_away(describe(homes, r, log), frame)
    P = np.array([b["poly"] for b in B], dtype=object)
    log("  %d buildings" % len(B))

    # Every edge once, with the building on either side.
    F = shapely.orient_polygons(P)
    ring, of = shapely.get_rings(F, return_index=True)
    pts, at = shapely.get_coordinates(ring, return_index=True)
    same = at[1:] == at[:-1]
    a, b, own = np.round(pts[:-1][same], 2), np.round(pts[1:][same], 2), of[at[:-1][same]]
    key = lambda u, v: [tuple(w) for w in np.round(np.column_stack([u, v]) * 100).astype(np.int64).tolist()]
    other = {k: i for i, k in enumerate(key(b, a))}
    beside = np.array([own[other[k]] if k in other else NOTHING for k in key(a, b)])

    # A tower has windows above the low house beside it, and so has every modern building above the slab it stands on. An ordinary house has a bare wall there.
    eave, top = np.array([h["eave"] for h in B]), np.array([h["eave"] + h["rise"] for h in B])
    low, modern = np.array([h["low"] for h in B]), np.array([h["style"] == MODERN and not h["special"] for h in B])
    seen = (beside != NOTHING) & modern[own] & (eave[own] - top[beside] > 9) & ((eave[own] - low[own] > TOWER) | (top[beside] - low[beside] < 9))
    above = {(own[i], beside[i]) for i in np.flatnonzero(seen)}
    seen |= beside == NOTHING

    free = {}
    for i in np.flatnonzero(beside == NOTHING):
        free.setdefault(own[i], []).append(LineString([a[i], b[i]]))
    for i, home in enumerate(B):
        home["free"] = shapely.union_all(free[i]) if i in free else None
        g = home["poly"]
        if home["special"]:
            home["free"] = shapely.boundary(g)          # a church keeps the shape of its roof between houses, too
        if home["free"] is None:
            home["far"] = 0.0
            home["roof"] = FLAT
        else:
            # The point furthest from any free edge, among a few hundred.
            x0, y0, x1, y1 = g.bounds
            s = max(math.sqrt((x1 - x0) * (y1 - y0) / 300), 0.4)
            X, Y = np.meshgrid(np.arange(x0, x1, s), np.arange(y0, y1, s))
            m = shapely.contains_xy(g, X, Y)
            q = np.vstack([np.column_stack([X[m], Y[m]]), shapely.get_coordinates(g)])
            home["far"] = float(shapely.distance(shapely.points(q), home["free"]).max())
        home["shape"] = shape_of(home)

    # Cut the outlines along the lines where the slope changes.
    cuts = [shapely.boundary(g) for g in P]
    for home in B:
        g, line = home["poly"], home["free"]
        if line is None:
            continue
        at_ = [0.3] if home["roof"] == FLAT and not home["special"] else [d for d, _ in home["shape"][1:]]
        if home["roof"] != FLAT and not home["special"] and at_[-1] > 6:
            at_ += list(np.linspace(at_[-2] if len(at_) > 1 else 0, at_[-1], int(at_[-1] // 4) + 1)[1:-1])
        for d in at_:
            inner = g.difference(line.buffer(d, quad_segs=2, cap_style="flat" if d < 0.5 else "round"))
            inner = shapely.simplify(inner, 0.04)
            if inner.area > 0.3:
                cuts.append(inner.boundary)
    net = shapely.union_all(cuts, grid_size=SNAP)
    pieces = np.array([f for f in polygonize(net) if f.area > 0.002], dtype=object)
    i, j = STRtree(P).query(shapely.point_on_surface(pieces), predicate="within")
    owner = np.full(len(pieces), -1)
    owner[i] = j
    pieces, owner = shapely.orient_polygons(pieces[owner >= 0]), owner[owner >= 0]
    # Flat roofs have a parapet around them.
    rim = np.zeros(len(pieces), bool)
    middle = shapely.point_on_surface(pieces)
    for k, o in enumerate(owner):
        if B[o]["roof"] == FLAT and B[o]["free"] is not None and not B[o]["special"]:
            rim[k] = shapely.distance(middle[k], B[o]["free"]) < 0.3
    log("  %d pieces of roof" % len(pieces))

    lines = np.array([b_["free"] if b_["free"] is not None else shapely.Point(0, 0) for b_ in B], dtype=object)
    eave = np.array([b_["eave"] for b_ in B])

    def heights(xy, piece):
        o = owner[piece]
        d = shapely.distance(shapely.points(xy), lines[o])
        z = eave[o].copy()
        for k in np.unique(o):
            s = o == k
            if B[k]["special"] or B[k]["roof"] != FLAT:
                u, v = zip(*B[k]["shape"])
                z[s] += np.interp(d[s], u, v)
        return z + np.where(rim[piece], 0.8, 0.0)

    c, of = terrain.triangles(pieces)
    xy = c.reshape(-1, 2)
    pos = np.column_stack([xy, heights(xy, np.repeat(of, 3))]).reshape(-1, 3, 3)
    stacks = [(i, home["blocks"]) for i, home in enumerate(B) if home["special"]]           # naves, towers, domes
    pos = np.concatenate([pos, *(q for _, q in stacks)])
    roof_of = np.concatenate([owner[of], *(np.full(len(q), i) for i, q in stacks)]).astype(int)
    log("  %d triangles of roof" % len(pos))

    # Upright strips between roofs: party walls that stand out, and the inside of parapets.
    ring, piece = shapely.get_rings(pieces, return_index=True)
    pts, at = shapely.get_coordinates(ring, return_index=True)
    same = at[1:] == at[:-1]
    p, q, f = np.round(pts[:-1][same], 2), np.round(pts[1:][same], 2), piece[at[:-1][same]]
    zp, zq = heights(p, f), heights(q, f)
    other = {k: i for i, k in enumerate(key(q, p))}
    strips, strip_of = [], []
    shared = []                # the whole wall between two houses: shows when a landmark takes the place of one of them
    for i, k in enumerate(key(p, q)):
        j = other.get(k)
        if j is None:
            continue
        o, o2 = owner[f[i]], owner[f[j]]
        if (o, o2) in above:
            continue
        if o != o2:
            foot = B[o]["low"] - 1.0
            shared.append((o, o2, *p[i], foot, *q[i], foot, *q[i], zq[i], *p[i], zp[i]))
        lp, lq = zq[j], zp[j]
        if zp[i] - lp > 0.02 or zq[i] - lq > 0.02:
            strips.append((*p[i], min(lp, zp[i]), *q[i], min(lq, zq[i]), zq[i], zp[i]))
            strip_of.append(owner[f[i]])
    strips, shared = np.array(strips), np.array(shared)
    A, C = strips[:, :3], strips[:, 3:6]
    quad = np.stack([A, C, np.column_stack([C[:, :2], strips[:, 6]]), np.column_stack([A[:, :2], strips[:, 7]])], axis=1)
    log("  %d party walls" % len(quad))

    # The facades: free edges in line with each other make one wall.
    walls = []
    ends = {}
    for i in np.flatnonzero(seen):
        ends[own[i], tuple(a[i])] = i
    used = set()
    direction = lambda i: (b[i] - a[i]) / max(math.dist(a[i], b[i]), 1e-6)
    before = {(own[i], tuple(b[i])): i for i in np.flatnonzero(seen)}
    for i in np.flatnonzero(seen):
        if i in used:
            continue
        # Back to the start of this straight run, then forward.
        first = i
        while True:
            j = before.get((own[i], tuple(a[first])))
            if j is None or j == i or np.dot(direction(j), direction(i)) < 0.9975:
                break
            first = j
        run, last = [first], first
        while True:
            j = ends.get((own[i], tuple(b[last])))
            if j is None or j == first or np.dot(direction(j), direction(first)) < 0.9975:
                break
            run.append(j)
            last = j
        used.update(run)
        walls.append((a[first], b[last], own[i]))
    A = np.array([w[0] for w in walls])
    C = np.array([w[1] for w in walls])
    who = np.array([w[2] for w in walls])
    d = C - A
    length = np.hypot(d[:, 0], d[:, 1])
    ok = length > 0.05
    A, C, who, d, length = A[ok], C[ok], who[ok], d[ok], length[ok]
    # The building lies to the left of A -> C, so the outside is to the right.
    n = np.column_stack([d[:, 1], -d[:, 0]]) / length[:, None]

    def outside(q, reach=0.8):
        """Ground height next to the wall: of the nearest of the grounds, the quays included."""
        w = q + n * reach
        x, y = w[:, 0], w[:, 1]
        row = np.clip(((levels.y1 - y) * 2).astype(int), 0, levels.kind.shape[0] - 1)
        col = np.clip(((x - levels.x0) * 2).astype(int), 0, levels.kind.shape[1] - 1)
        kind = levels.kind[row, col]
        return levels.at(np.where(kind == G.QUAY, terrain.LOW, terrain.UPPER), x, y) + terrain.STEP / 2, kind
    za, _ = outside(A)
    zb, _ = outside(C)
    _, kind = outside((A + C) / 2, 1.5)
    street = np.isin(kind, (G.STREET, G.SIDEWALK, G.LANE, G.QUAY, G.BRIDGE_WALK, G.GUTTER))
    # Floors are level: they start at the height of the street in the middle of the longest facade on it.
    for i, home in enumerate(B):
        mine = np.flatnonzero(who == i)
        main = mine[street[mine]] if street[mine].any() else mine
        if len(main):
            k = main[np.argmax(length[main])]
            home["base"] = float((za[k] + zb[k]) / 2)
        else:
            home["base"] = home["low"]
        total = home["eave"] - home["base"]
        s = home["style"]
        first = min(GROUND_FLOOR[s], max(total, 2.5))
        upper = max(int(round((total - first) / FLOOR[s])), 0)
        if upper and s != MONUMENT:
            # Share out what is left over.
            each = (total - first) / upper
            grow = np.clip(each / FLOOR[s], 0.92, 1.08)
            first = total - upper * FLOOR[s] * grow
            first = float(np.clip(first, 2.9, 5.2))
        if G.south.NO_SHOPS.contains(home["poly"].centroid):
            first = min(first, 2.95)                         # ParisFacades makes shops only of what is higher than 3 m
        home["first"], home["floors"] = first, upper
        home["each"] = (total - first) / upper if upper else 0.0
    log("  %d facades, %d on the street" % (len(A), street.sum()))
    return dict(buildings=B, pos=pos, roof_of=roof_of, quad=quad, quad_of=np.array(strip_of), shared=shared[:, 2:].reshape(-1, 4, 3), shared_by=shared[:, :2].astype(int),
        wall_a=A, wall_b=C, wall_of=who, wall_za=za, wall_zb=zb, wall_street=street, wall_kind=kind,
        party=[(a[i], b[i], own[i], beside[i]) for i in np.flatnonzero(beside > own) if not {(own[i], beside[i]), (beside[i], own[i])} & above])


def chimneys(B, party):
    """Chimney stacks on the walls between two houses: center x, y, direction x, y, half length, half width, foot, top,
    a random number, building."""
    rng = np.random.default_rng(1984)
    shared = {}
    for p, q, i, j in party:
        shared.setdefault((i, j), []).append(LineString([p, q]))
    out = []
    for (i, j), lines in shared.items():
        if any(B[k]["special"] or B[k]["style"] in (MODERN, MONUMENT) for k in (i, j)):
            continue
        for line in shapely.get_parts(shapely.line_merge(shapely.union_all(lines))):
            line = shapely.simplify(line, 0.3)
            p = shapely.get_coordinates(line)
            for a, b in zip(p[:-1], p[1:]):
                l = math.dist(a, b)
                if l < 3.5:
                    continue
                n = 1 if l < 9 else 2 if l < 17 else 3
                for k in range(n):
                    half = min(rng.uniform(0.9, 2.1), l / n * 0.38)
                    d = (b - a) / l
                    m = a + d * l * (k + 0.5 + rng.uniform(-0.12, 0.12)) / n
                    ends = shapely.points([m - d * half, m, m + d * half])
                    z = np.array([B[h]["eave"] + (np.interp(shapely.distance(ends, B[h]["free"]), *zip(*B[h]["shape"])) if B[h]["free"] is not None else np.zeros(3))
                        for h in (i, j)])
                    out.append((*m, *d, half, rng.uniform(0.2, 0.3), z.min() - 0.3, z.max() + rng.uniform(0.9, 1.7), rng.uniform(), i))
    return np.array(out)
