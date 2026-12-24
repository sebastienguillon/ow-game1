"""First step of bake.py: the ground as closed surfaces, from the survey's lines.

Curbs, walls, quays and house outlines are cut at their crossings and closed into faces. Each face
then gets a kind (street, sidewalk, bridge, garden...). Coordinates are Lambert 93.
"""
import math
import time

import numpy as np
import shapely
from scipy import ndimage
from scipy.spatial import cKDTree
from shapely import STRtree
from shapely.geometry import LineString, Point, Polygon, box
from shapely.ops import polygonize

import sources

STREET, SIDEWALK, COURT, GARDEN, QUAY, WALL, WATER, BRIDGE, BRIDGE_WALK, CURB, GUTTER, LANE, PATH, LAWN = range(14)     # LAWN: grass down by the river
HOUSE = -2                 # a building stands on this face
RIVER = 27.0               # level of the Seine (m above the sea)
SNAP = 0.01                # all points lie on this grid (m)


LATER = ("BATIMENT0000002496152967",)      # Buildings put up since 1984: a hut of the works on Notre-Dame.


def snap(g):
    return shapely.set_precision(g, SNAP)


class Heights:
    """The ground from the laser scan. deck: also with the bridges, but without the cars on them."""

    def __init__(self, area):
        self.x0, self.y1 = area[0], area[3]
        self.ground = np.nan_to_num(sources.heights("MNT", area), nan=RIVER)
        top = np.nan_to_num(sources.heights("MNS", area), nan=RIVER)
        self.top = top
        low = ndimage.percentile_filter(top[::2, ::2], 30, size=7)
        self.deck = ndimage.zoom(ndimage.gaussian_filter(low, 2.0), 2, order=1)

    def at(self, raster, xy):
        c = np.clip(((xy[:, 0] - self.x0) * 2).astype(int), 0, raster.shape[1] - 1)
        r = np.clip(((self.y1 - xy[:, 1]) * 2).astype(int), 0, raster.shape[0] - 1)
        return raster[r, c]


def survey_in(area, margin=30.0):
    """The survey's objects in and just around the area."""
    x0, y0, x1, y1 = area[0] - margin, area[1] - margin, area[2] + margin, area[3] + margin
    out = {}
    for kind, items in sources.survey().items():
        at = np.array([p[0] for p, _ in items])
        ok = (at[:, 0] > x0) & (at[:, 0] < x1) & (at[:, 1] > y0) & (at[:, 1] < y1)
        out[kind] = [items[i] for i in np.flatnonzero(ok)]
    return out


def houses(area, survey):
    """The buildings: [(Polygon, properties)], with their street sides moved onto the surveyed facades."""
    frame = box(*area)
    lines = [LineString(p) for p, _ in survey["Facade"] if len(p) > 1]
    tree = STRtree(lines)
    raw = []
    for g, p in sources.layer("batiment"):
        if p["cleabs"] in LATER:
            continue
        for poly in g["coordinates"]:
            x, y = poly[0][0][:2]
            if not (area[0] - 150 < x < area[2] + 150 and area[1] - 150 < y < area[3] + 150):
                continue
            rings = [np.round(np.array([q[:2] for q in r], float), 2) for r in poly]
            if len(rings[0]) >= 4:
                raw.append((rings, p))
    corners = np.unique(np.concatenate([r for rings, _ in raw for r in rings]), axis=0)
    points = shapely.points(corners)
    near, dist = tree.query_nearest(points, max_distance=2.2, return_distance=True, all_matches=False)
    moved = corners.copy()
    # A corner belongs on the corner of the facade line if there is one close by, else on the line.
    picked = np.array(lines, dtype=object)[near[1]]
    on_line = shapely.line_interpolate_point(picked, shapely.line_locate_point(picked, points[near[0]]))
    moved[near[0]] = shapely.get_coordinates(on_line)
    turn = _corners(survey["Facade"])
    if len(turn):
        d, i = cKDTree(turn).query(corners, distance_upper_bound=1.6)
        ok = np.isfinite(d)
        moved[ok] = turn[i[ok]]
    lookup = {(a[0], a[1]): b for a, b in zip(corners, moved)}
    out = []
    for rings, p in raw:
        new = [np.array([lookup[(x, y)] for x, y in r]) for r in rings]
        poly = Polygon(new[0], new[1:])
        if not poly.is_valid or poly.area < 1.0:
            poly = Polygon(rings[0], rings[1:]).buffer(0)
        poly = snap(poly)
        for part in getattr(poly, "geoms", [poly]):
            if part.geom_type == "Polygon" and part.area > 2.0:
                out.append((part, p))
    return clean([h for h in out if h[0].intersects(frame)])


def without_huts(homes):
    """Without kiosks, sheds and pedestals: free-standing things too small for a house. Our own street furniture takes their place."""
    p = np.array([g for g, _ in homes], dtype=object)
    tree = shapely.STRtree(p)
    a, b = tree.query(p, predicate="dwithin", distance=0.5)
    near = set(a[a != b].tolist())
    return [h for i, h in enumerate(homes) if i in near or h[0].area > (10 if h[1]["nature"] in ("Eglise", "Chapelle", "Monument", "Tour, donjon") else 30)]


def clean(homes, tolerance=0.5):
    """The same footprints without overlaps, slits and tiny corners. Neighbours share their party wall exactly."""
    net = shapely.union_all([g.boundary for g, _ in homes], grid_size=SNAP)
    pieces = np.array([f for f in polygonize(net) if f.area > 0.001], dtype=object)
    polys = np.array([g for g, _ in homes], dtype=object)
    owner = np.full(len(pieces), -1)
    a, b = STRtree(polys).query(shapely.point_on_surface(pieces), predicate="within")
    # Where two overlap, the bigger one wins.
    order = np.argsort(shapely.area(polys[b]))
    owner[a[order]] = b[order]
    # Slits between two houses go to the house they share the longest wall with.
    thin = 2 * shapely.area(pieces) / shapely.length(pieces) < 0.35
    loose = np.flatnonzero(thin | (shapely.area(pieces) < 2.0))
    i, j = STRtree(pieces).query(pieces[loose], predicate="touches")
    shared = shapely.length(shapely.intersection(shapely.boundary(pieces[loose[i]]), shapely.boundary(pieces[j])))
    best = {}
    for k, o, l in zip(loose[i], j, shared):
        if owner[o] >= 0 and not (thin[o] and len(best) and o in best) and l > best.get(k, (0.3, 0))[0]:
            best[k] = (l, owner[o])
    for k, (_, o) in best.items():
        owner[k] = o
    pieces, owner = pieces[owner >= 0], owner[owner >= 0]
    whole, who = [], []
    for o in np.unique(owner):
        for part in shapely.get_parts(shapely.union_all(pieces[owner == o], grid_size=SNAP)):
            if part.geom_type == "Polygon" and part.area > 3.0:
                whole.append(part)
                who.append(o)
    whole = shapely.coverage_simplify(np.array(whole, dtype=object), tolerance)
    return [(shapely.set_precision(g, SNAP), homes[o][1]) for g, o in zip(whole, who) if g.is_valid and g.area > 3.0]


def _corners(facades):
    """Where the facade lines turn by more than 25 degrees."""
    out = []
    for p, _ in facades:
        if len(p) > 2:
            a = np.diff(p, axis=0)
            l = np.hypot(a[:, 0], a[:, 1])
            for k in range(len(a) - 1):
                if l[k] > 0.8 and l[k + 1] > 0.8 and np.dot(a[k], a[k + 1]) < 0.9 * l[k] * l[k + 1]:
                    out.append(p[k + 1])
    return np.array(out).reshape(-1, 2)


def close_gaps(lines, others, reach):
    """Joins loose ends of the curb lines to the nearest line or house, up to `reach` away.

    Ends that point at each other go first: that is a curb with a piece missing."""
    ends = {}
    for k, l in enumerate(lines):
        c = np.asarray(l.coords)
        if math.dist(c[0], c[-1]) > 0.01:
            for q, before in ((c[0], c[1]), (c[-1], c[-2])):
                ends.setdefault((round(q[0], 2), round(q[1], 2)), []).append((k, q, before))
    everything = np.array(list(lines) + list(others), dtype=object)
    tree = STRtree(everything)
    loose = []
    for (k, q, before), in (v for v in ends.values() if len(v) == 1):
        pt = Point(q)
        if not any(j != k for j in tree.query(pt, predicate="dwithin", distance=0.03)):
            d = q - before
            loose.append((k, q, d / max(np.hypot(*d), 1e-6)))
    extra, done = [], set()
    if not loose:
        return extra
    at = np.array([q for _, q, _ in loose])
    pairs = []
    for i, j in cKDTree(at).query_pairs(reach * 1.6):
        gap = at[j] - at[i]
        l = np.hypot(*gap)
        if l > 0.02 and np.dot(gap / l, loose[i][2]) > 0.55 and np.dot(-gap / l, loose[j][2]) > 0.55:
            pairs.append((l, i, j))
    for l, i, j in sorted(pairs):
        if i not in done and j not in done:
            done |= {i, j}
            extra.append(LineString([at[i], at[j]]))
    for i, (k, q, d) in enumerate(loose):
        if i in done:
            continue
        pt, best = Point(q), None
        for j in tree.query(pt, predicate="dwithin", distance=reach):
            l = everything[j]
            if j == k:
                # Its own line: only the far end, to close a loop.
                c = l.coords
                far = c[-1] if math.dist(c[0], q) < 0.02 else c[0]
                to, dist = Point(far), math.dist(far, q)
                if l.length < 3 * dist:
                    continue
            else:
                to = l.interpolate(l.project(pt)) if l.geom_type == "LineString" else shapely.shortest_line(pt, l).coords[1]
                to = Point(to)
                dist = to.distance(pt)
            # Going on in the same direction is more likely than turning back.
            turn = np.dot((np.array(to.coords[0]) - q) / max(dist, 1e-6), d)
            cost = dist * (1.6 - 0.6 * turn)
            if dist <= reach and (best is None or cost < best[0]):
                best = (cost, to)
        if best and best[1].distance(pt) > 0.005:
            extra.append(LineString([pt, best[1]]))
    return extra


# Real widths of the bridges, parapet to parapet (m); the laser scan is too vague at the water's edge.
BRIDGE_WIDTHS = {"PONT AU CHANGE": 30.0, "PONT NEUF": 20.5, "PONT NOTRE-DAME": 20.0, "PONT LOUIS-PHILIPPE": 15.2,
    "PONT SAINT-LOUIS": 16.0, "PETIT PONT CARDINAL LUSTIGER": 20.0, "PONT AU DOUBLE": 20.0, "PONT SAINT-MICHEL": 30.0,
    "PONT DE L'ARCHEVECHE": 17.0, "PONT D'ARCOLE": 20.0, "PONT DE LA TOURNELLE": 23.0, "PONT MARIE": 22.6,
    "PONT DE SULLY": 20.0, "PONT DES ARTS": 11.0}


def bridges(water, h):
    """The bridges' decks: [(Polygon, center line, name)], from bank to bank, over the low quays too."""
    pieces = {}
    for l, p in roads(0.0, True):
        name = p["nom_collaboratif_gauche"]
        if name in BRIDGE_WIDTHS and l.intersection(water).length > 8:
            pieces.setdefault(name, []).append(l)
    out = []
    for name, lines in pieces.items():
        # Pont Neuf is two bridges, with the tip of the island in between.
        for group in shapely.get_parts(shapely.union_all([l.buffer(4) for l in lines])):
            c = shapely.get_coordinates([l for l in lines if l.intersects(group)])
            far = np.unravel_index(np.argmax(np.hypot(*(c[:, None] - c[None]).transpose(2, 0, 1))), (len(c), len(c)))
            a, b = c[far[0]], c[far[1]]
            d = (b - a) / math.dist(a, b)
            n = np.array([-d[1], d[0]])
            middle = (a + b) / 2

            def end(off, sign):
                """Along the bridge until the ground comes up to the deck: at the wall of the bank."""
                v = np.arange(4, math.dist(a, b) / 2 + 40, 0.25)
                q = middle + n * off + d * sign * v[:, None]
                down = h.at(h.deck, q) - h.at(h.ground, q) < 2.2
                return q[np.argmax(down)] if down.any() else q[-1]
            offs = np.linspace(-0.5, 0.5, 5) * BRIDGE_WIDTHS[name]
            ends = [np.array([end(o, s) for o in offs]) for s in (-1, 1)]
            for e in ends:
                # A straight end, square or slanted as the bank is.
                k = np.polyfit(offs, (e - middle) @ d, 1)
                e[:] = middle + n * offs[:, None] + d * np.polyval(k, offs)[:, None]
            poly = Polygon([ends[0][0], ends[0][-1], ends[1][-1], ends[1][0]])
            out.append((snap(poly), LineString([ends[0][2], ends[1][2]]), name))
    return out


def build(area, log=print):
    t0 = time.time()
    tell = lambda *a: log("  %5.1f s" % (time.time() - t0), *a)
    frame = box(*area)
    survey = survey_in(area)
    h = Heights(area)
    tell("heights")
    homes = without_huts(houses(area, survey))
    built = shapely.union_all([g for g, p in homes if not p["construction_legere"]], grid_size=SNAP)
    tell(len(homes), "buildings")

    def lines_of(kind):
        return [LineString(p) for p, _ in survey.get(kind, []) if len(p) > 1 and frame.intersects(Point(p[0]))]
    curbs = []
    for l in lines_of("LimiteVoirie"):
        c = l.coords
        # Tree pits and other small loops are not part of the street's shape.
        if math.dist(c[0], c[-1]) < 0.05 and Polygon(c).area < 5.0 if len(c) > 3 else l.length < 0.6:
            continue
        curbs.append(l.simplify(0.03))
    walls = [l.simplify(0.02) for l in lines_of("Mur")]
    quays = [l.simplify(0.05) for l in lines_of("QuaiFluvioMaritime")]
    rings = [LineString(r.coords) for g in shapely.get_parts(built) for r in [g.exterior, *g.interiors]]
    extra = close_gaps(curbs, walls + rings, 6.0)
    tell(len(curbs), "curbs,", len(walls), "walls,", len(extra), "gaps closed")

    water = shapely.union_all([Polygon([q[:2] for q in poly[0]], [[q[:2] for q in r] for r in poly[1:]]).buffer(0)
        for g, p in sources.layer("surface_hydrographique") if p["nature"] in ("Ecoulement naturel", "Canal")
        for poly in g["coordinates"]]).intersection(frame)
    low = low_quays(water, h, area)
    crossed = shapely.union_all([water, low]).buffer(2.5)
    decks = [(max(shapely.get_parts(g.intersection(crossed)), key=lambda q: q.area), line, name) for g, line, name in bridges(water, h) if g.intersects(frame)]
    tell(len(decks), "bridges")
    outline = [frame.exterior, built.boundary, water.boundary, Polygon(PAVED).exterior] + [g.exterior for g, _, _ in decks]
    net = shapely.union_all([snap(l) for l in curbs + walls + quays + extra + outline], grid_size=SNAP)
    streets = [(l, p) for l, p in roads() if l.intersects(frame)]
    lanes = [(l, p, ok) for (l, p), ok in zip(streets, with_curbs(streets, survey))]
    faces = [f for f in polygonize(net) if f.area > 0.02]
    r = dict(area=area, survey=survey, extra=extra, homes=homes, built=built, water=water, h=h, decks=decks, lanes=lanes, low=low)
    kinds = classify(faces, r)
    tell(len(faces), "faces")
    # Where the survey has no curb, sidewalk and street are still one: part them by the width of the street.
    cut = add_curbs(faces, kinds, r, curbs + extra)
    net = shapely.union_all([net] + [snap(g.boundary) for g in cut], grid_size=SNAP)
    faces = [f for f in polygonize(net) if f.area > 0.02]
    kinds = classify(faces, r, cut)
    tell(len(faces), "faces with", len(cut), "sidewalks made up")
    faces, kinds = river_edge(faces, kinds, r)
    tell(len(faces), "faces with the low quays")
    r.update(faces=faces, kinds=open_streets(np.array(faces, dtype=object), kinds, r))
    return r


def open_streets(F, kinds, r):
    """No wall stands across a street, on its roadway or before a bridge."""
    kinds = kinds.copy()
    roads = np.array([l for l, p, _ in r["lanes"] if (p.get("position_par_rapport_au_sol") or "0") in ("0", "1")], dtype=object)
    walls = np.flatnonzero((kinds == WALL) & (shapely.area(F) < 40))
    W = F[walls]
    crossed = np.zeros(len(W), bool)
    i, j = STRtree(roads).query(W, predicate="intersects")
    crossed[i[shapely.length(shapely.intersection(W[i], roads[j])) > 0.15]] = True

    def beside(those):
        """The share of each wall's outline that touches them."""
        near = shapely.union_all(F[np.isin(kinds, those)], grid_size=SNAP).buffer(0.06)
        shapely.prepare(near)
        return shapely.length(shapely.intersection(shapely.boundary(W), near)) / shapely.length(W)
    road = beside((STREET, BRIDGE))
    walk = beside((SIDEWALK, COURT, LANE, BRIDGE_WALK))
    bridges = shapely.union_all([g for g, _, _ in r["decks"]])
    mouth = (shapely.distance(W, bridges) < 3.0) & (shapely.length(W) < 30.0)      # not the parapets of the quays
    open_ = crossed | (road > 0.7) | mouth & (road + walk > 0.8)
    on = shapely.within(shapely.point_on_surface(W), bridges)
    drive = crossed | (road >= walk)
    kinds[walls[open_]] = np.where(on, np.where(drive, BRIDGE, BRIDGE_WALK), np.where(drive, STREET, SIDEWALK))[open_]
    return kinds


def outline(mask, area):
    """The pixels of a mask (50 cm) as smooth polygons."""
    rows = []
    for i in np.flatnonzero(mask.any(axis=1)):
        edge = np.flatnonzero(np.diff(np.concatenate([[0], mask[i].astype(np.int8), [0]])))
        y = area[3] - i * 0.5
        rows += [box(area[0] + a * 0.5, y - 0.5, area[0] + b * 0.5, y) for a, b in zip(edge[::2], edge[1::2])]
    return shapely.union_all(rows, grid_size=0.1).buffer(0.6).buffer(-1.2).buffer(0.6).simplify(0.9)


def by_the_water(water, area):
    """Two masks: within 25 m of the water, and the water."""
    wet = paint(shapely.get_parts(water), range(shapely.get_num_geometries(water)), area) >= 0
    return ndimage.distance_transform_edt(~wet) < 50, wet


def low_quays(water, h, area):
    """The banks down by the river, from the laser scan."""
    bank, wet = by_the_water(water, area)
    low = outline(bank & ~wet & (h.ground < RIVER + 4.5), area)
    low = shapely.union_all([g for g in shapely.get_parts(low) if g.area > 25])
    return low.union(low.buffer(2.0).intersection(water.buffer(2.0)))             # down to the water


def river_edge(faces, kinds, r):
    """Tells the low quays by the water from the street above, where the survey has no line between them, and puts a
    parapet along every edge that people could fall from."""
    h, area, water = r["h"], r["area"], r["water"]
    low, bank = r["low"], by_the_water(water, area)[0]
    drop = ndimage.maximum_filter(h.ground, 9) - ndimage.minimum_filter(h.ground, 9)
    steep = outline(ndimage.binary_dilation(bank & (drop > 2.2), iterations=2), area)
    F = np.array(faces, dtype=object)
    under = shapely.union_all([low, water, *F[kinds == QUAY]], grid_size=SNAP)
    edge = under.buffer(0.45, join_style="mitre", mitre_limit=2).intersection(steep)
    keep_off = [g.buffer(0.3) for g, _, _ in r["decks"]] + [g.buffer(0.7) for g in F[(kinds == WALL) & (shapely.intersects(F, steep)) & ~shapely.intersects(F, low)]]
    edge = edge.difference(shapely.union_all(keep_off))
    shapely.prepare(low), shapely.prepare(edge)
    open_ = np.isin(kinds, (SIDEWALK, COURT, GARDEN, LANE))
    touched = (open_ | (kinds == WALL)) & (shapely.intersects(F, low) | open_ & shapely.intersects(F, edge))
    out, out_kinds = list(F[~touched]), list(kinds[~touched])

    def put(g, kind):
        for q in shapely.get_parts(shapely.get_parts(g)):
            if q.geom_type == "Polygon" and q.area > 0.02:
                out.append(q)
                out_kinds.append(kind)
    for f, k in zip(F[touched], kinds[touched]):
        put(shapely.intersection(f, low, grid_size=SNAP), QUAY)
        f = shapely.difference(f, low, grid_size=SNAP)
        if k != WALL:
            put(shapely.intersection(f, edge, grid_size=SNAP), WALL)
            f = shapely.difference(f, edge, grid_size=SNAP)
        put(f, k)
    return out, np.array(out_kinds)


def roads(min_width=2.5, walks=False):
    """Center lines of the streets that cars used in 1984, tunnels aside: [(LineString, properties)].

    Many of them are closed to cars today. Everything wide enough to drive counts as a street here."""
    out = []
    for g, p in sources.layer("troncon_de_route"):
        if p["nature"].startswith(("Route", "Rond", "Bretelle") + (("Sentier",) if walks else ())) and not p["fictif"]:
            if p["position_par_rapport_au_sol"] in ("0", "1", "2") and (p["largeur_de_chaussee"] or 0) >= min_width:
                out.append((LineString([q[:2] for q in g["coordinates"]]), p))
    return out


def with_curbs(streets, survey):
    """False for the streets that belong to people on foot, level from wall to wall."""
    lines = np.array([l for l, _ in streets], dtype=object)
    curbs = np.array([LineString(q) for q, _ in survey["LimiteVoirie"] if len(q) > 1], dtype=object)
    around = shapely.buffer(lines, 6.5, cap_style="flat")
    a, b = STRtree(curbs).query(around, predicate="intersects")
    shapely.prepare(around)
    length = np.bincount(a, shapely.length(shapely.intersection(curbs[b], around[a])), len(lines))
    need = np.array([0.6 if p["acces_vehicule_leger"] == "Libre" else 1.1 for _, p in streets])
    return length > need * shapely.length(lines)


def add_curbs(faces, kinds, r, curbs):
    """Sidewalks for the street faces that reach the houses: what lies beyond the width of the street."""
    built = r["built"]
    near_house = built.buffer(0.1)
    shapely.prepare(near_house)
    road = shapely.union_all([l.buffer(max(p["largeur_de_chaussee"], 3.0) / 2 + 0.4) for l, p, ok in r["lanes"] if ok])
    road = road.buffer(4).buffer(-4)                   # round corners at the crossings
    tree = STRtree(np.array(curbs, dtype=object))
    out = []
    for f, k in zip(faces, kinds):
        if k != STREET or f.boundary.intersection(near_house).length < 5:
            continue
        lines = shapely.union_all(tree.geometries[tree.query(f, predicate="intersects")])
        rest = f.difference(road).difference(lines.buffer(0.35, quad_segs=2))
        for part in shapely.get_parts(rest.buffer(-0.6)):
            if part.is_empty:
                continue
            part = part.buffer(0.97, join_style="mitre", mitre_limit=2).intersection(f)
            if part.boundary.intersection(near_house).length > 1.5:
                out.append(part.difference(road).simplify(0.05))
    return [g for g in out if not g.is_empty]


def paint(F, order, area, scale=2):
    """A picture of the area with the number of the face at every pixel."""
    from PIL import Image, ImageDraw
    x0, y0, x1, y1 = area
    im = Image.new("I", ((x1 - x0) * scale, (y1 - y0) * scale), -1)
    d = ImageDraw.Draw(im)
    for k in order:
        c = shapely.get_coordinates(shapely.get_exterior_ring(F[k]))
        d.polygon(((c - (x0, y1)) * (scale, -scale)).ravel().tolist(), fill=int(k))
    return np.array(im)


def levels(F, size, area, raster, fallback):
    """The middle height of each face."""
    # Big faces first: the ones in their holes come on top.
    label = paint(F, np.argsort(-shapely.area(shapely.envelope(F))), area)
    out = np.array(ndimage.median(raster, label, np.arange(len(F))))
    seen = np.bincount(label[label >= 0], minlength=len(F)) > 3
    return np.where(seen, out, fallback)


def classify(faces, r, cut=()):
    """What each face is, in this order of certainty. cut: sidewalks that the survey does not have."""
    n = len(faces)
    survey, water, h = r["survey"], r["water"], r["h"]
    F = np.array(faces, dtype=object)
    tree = STRtree(F)
    kinds = np.full(n, -1)
    inside = shapely.point_on_surface(F)
    xy = shapely.get_coordinates(inside)
    area = shapely.area(F)
    # Thickness of a face: long thin ones between two lines of a wall are the wall itself.
    thick = 2 * area / np.maximum(shapely.length(F), 0.01)

    solid = np.array([g for g, p in r["homes"] if not p["construction_legere"]], dtype=object)
    kinds[STRtree(solid).query(inside, predicate="within")[0]] = HOUSE
    ground = levels(F, area, r["area"], h.ground, h.at(h.ground, xy))
    wet = shapely.within(inside, water)
    on_bridge = np.zeros(n, bool)
    if r["decks"]:
        on_bridge[STRtree([g for g, _, _ in r["decks"]]).query(inside, predicate="within")[0]] = True
    kinds[wet & (ground < RIVER + 0.9) & ~on_bridge] = WATER
    made = np.zeros(n, bool)
    if len(cut):
        made[STRtree(list(cut)).query(inside, predicate="within")[0]] = True

    # Streets: center lines run along the middle of these faces for much of their length.
    L = np.array([l for l, _, _ in r["lanes"]] or [LineString()], dtype=object)
    line, face = tree.query(L, predicate="intersects")
    used = np.unique(face)
    inner = np.empty(n, dtype=object)
    inner[used] = shapely.buffer(F[used], -1.0, quad_segs=1)
    length = shapely.length(shapely.intersection(inner[face], L[line]))
    curbed = np.array([ok for _, _, ok in r["lanes"]] or [False])[line]
    with_curbs = np.bincount(face[curbed], length[curbed], n)
    without = np.bincount(face[~curbed], length[~curbed], n)
    half = 0.5 * shapely.length(F)
    free = (kinds == -1) & ~made
    kinds[free & (with_curbs > 0.2 * half) & (with_curbs > 3.0) & (with_curbs > 0.5 * without)] = STREET
    kinds[(kinds == -1) & ~made & (without > 0.2 * half) & (without > 3.0)] = LANE
    kinds[on_bridge & (kinds == STREET)] = BRIDGE
    kinds[on_bridge & (kinds != BRIDGE)] = BRIDGE_WALK

    walls = np.array([LineString(p) for p, _ in survey["Mur"] if len(p) > 1], dtype=object)
    wall_tree = STRtree(walls)
    for k in np.flatnonzero((thick < 0.75) & (kinds == -1) & ~made):
        ring = F[k].exterior
        near = wall_tree.query(ring, predicate="dwithin", distance=0.05)
        if len(near) and shapely.union_all(walls[near]).buffer(0.06).intersection(ring).length > 0.6 * ring.length:
            kinds[k] = WALL
    # Faces that touch a street or its sidewalks belong to the open city; the rest are courts.
    a, b = tree.query(F, predicate="touches")
    shared = shapely.length(shapely.intersection(shapely.boundary(F[a]), shapely.boundary(F[b])))
    ok = shared > 0.3
    a, b, shared = a[ok], b[ok], shared[ok]
    # The low quays: down by the water.
    low = np.isin(kinds, (-1, LANE, STREET)) & (ground < RIVER + 4.0) & ~wet
    quay = np.zeros(n, bool)
    quay[b[np.isin(kinds[a], (WATER, BRIDGE_WALK, BRIDGE))]] = True
    for _ in range(4):
        quay &= low
        quay[b[quay[a]]] = True
    kinds[quay & low] = QUAY
    open_ = np.isin(kinds, (STREET, LANE)) | made
    for _ in range(3):
        reach = np.zeros(n, bool)
        reach[b[open_[a]]] = True
        open_ |= reach & (kinds == -1)
    kinds[(kinds == -1) & open_] = SIDEWALK
    kinds[kinds == -1] = COURT
    for g in GARDENS.values():
        g = Polygon(g)
        kinds[np.isin(kinds, (COURT, SIDEWALK)) & shapely.within(inside, g) & (area > 12) & (thick > 0.8)] = GARDEN
    kinds[np.isin(kinds, (COURT, GARDEN)) & shapely.within(inside, Polygon(PAVED))] = SIDEWALK
    # In 1984 the square in front of Notre-Dame was open and flat.
    kinds[np.isin(kinds, (COURT, WALL, HOUSE)) & shapely.within(inside, Polygon(PARVIS))] = SIDEWALK
    # Slivers left over from the cutting go with their biggest neighbour.
    first = {}
    for i, j, l in sorted(zip(a, b, shared), key=lambda v: v[2]):
        if kinds[j] != HOUSE:
            first[i] = j
    for k in np.flatnonzero((thick < 0.12) & (kinds != WALL) & (kinds != HOUSE)):
        if k in first:
            kinds[k] = kinds[first[k]]
    return kinds


PARVIS = [(652143, 6861732), (652237, 6861690), (652217, 6861652), (652203, 6861613), (652190, 6861622), (652160, 6861640), (652132, 6861683), (652123, 6861693)]
# Stone all around Notre-Dame, without a line in the survey.
PAVED = [(652211, 6861645), (652241, 6861629), (652244, 6861633), (652281, 6861613), (652298, 6861604), (652327, 6861592), (652342, 6861591), (652355, 6861597), (652363, 6861605), (652367, 6861620), (652364, 6861631), (652385, 6861660), (652246, 6861713)]
# Parks and squares with lawns: rough outlines, the faces inside them count. See parks.py for what is in them.
GARDENS = {
    "notre_dame": [(652258, 6861590), (652290, 6861520), (652440, 6861470), (652470, 6861500), (652440, 6861600), (652375, 6861632), (652372, 6861590), (652262, 6861612)],
    "viviani": [(652062, 6861492), (652150, 6861492), (652165, 6861560), (652130, 6861592), (652085, 6861590), (652060, 6861560)],
    "cluny": [(651800, 6861372), (651915, 6861330), (651925, 6861420), (651800, 6861455)],
    "vert_galant": [(651535, 6862085), (651590, 6862075), (651625, 6862110), (651560, 6862170)],
    "saint_jacques": [(652150, 6862150), (652225, 6862130), (652260, 6862235), (652155, 6862235)],
    "luxembourg": [(651395, 6860990), (651592, 6860990), (651570, 6861050), (651505, 6861165), (651440, 6861212), (651395, 6861222)],
    "ecoles": [(651925, 6861210), (651980, 6861210), (651980, 6861250), (651925, 6861250)],
    "ile_de_france": [(652440, 6861490), (652490, 6861480), (652490, 6861560), (652450, 6861560)],
    "tino_rossi": [(652408, 6861362), (652530, 6861362), (652530, 6861455), (652408, 6861455)]}


COLORS = {-2: (205, 190, 175), STREET: (70, 70, 80), SIDEWALK: (240, 220, 120), COURT: (225, 235, 225), GARDEN: (90, 170, 80),
    QUAY: (190, 120, 60), WALL: (200, 0, 200), LANE: (150, 110, 90), WATER: (90, 150, 230), BRIDGE: (170, 60, 60), BRIDGE_WALK: (250, 140, 140), PATH: (225, 205, 150), LAWN: (60, 140, 60)}


def draw(r, where, scale, path):
    from PIL import Image, ImageDraw
    x0, y0, x1, y1 = where
    size = (int((x1 - x0) * scale), int((y1 - y0) * scale))
    im = Image.new("RGB", size, "white")
    d = ImageDraw.Draw(im)
    to = lambda c: [((x - x0) * scale, (y1 - y) * scale) for x, y in c]
    view = box(*where)
    for f, k in zip(r["faces"], r["kinds"]):
        if f.intersects(view):
            for part in shapely.get_parts(shapely.constrained_delaunay_triangles(f)):
                d.polygon(to(part.exterior.coords), fill=COLORS[k])
    for f in r["faces"]:
        for ring in [f.exterior, *f.interiors]:
            d.line(to(ring.coords), fill=(0, 0, 0))
    for l, p, ok in r["lanes"]:
        d.line(to(l.coords), fill=(255, 0, 0) if ok else (0, 160, 0), width=1)
    im.save(path)


if __name__ == "__main__":
    import sys
    r = build(tuple(int(v) for v in sys.argv[2].split(",")))
    draw(r, r["area"], 1.5, sys.argv[1])
