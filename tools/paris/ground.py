"""First step of bake.py: the ground as closed surfaces, from the survey's lines.

Curbs, walls, quays and house outlines are cut at their crossings and closed into faces. Each face
then gets a kind (street, sidewalk, bridge, garden...). Coordinates are Lambert 93.
"""
import math
import time
from concurrent.futures import ThreadPoolExecutor

import numpy as np
import shapely
from scipy import ndimage
from scipy.interpolate import griddata
from scipy.spatial import cKDTree
from shapely import STRtree
from shapely.geometry import LineString, Point, Polygon, box
from shapely.ops import polygonize

import sources

STREET, SIDEWALK, COURT, GARDEN, QUAY, WALL, WATER, BRIDGE, BRIDGE_WALK, CURB, GUTTER, LANE, PATH, LAWN = range(14)     # LAWN: grass down by the river
HOUSE = -2                 # a building stands on this face
RIVER = 27.0               # level of the Seine (m above the sea)
SNAP = 0.01                # all points lie on this grid (m)


# Put up since 1984: a hut of the works on Notre-Dame, the pyramids in the Louvre's court, pavilions in the garden of Les Halles,
# a hall in the court of the Luxembourg.
LATER = {"BATIMENT" + n for n in ("0000002496152967", "0000002496153230", "0000000245184969", "0000000253248239", "0000000253248246", "0000000253248248",
    "0000000000161046", "0000000000161047", "0000000000161050", "0000000000161052", "0000002496153273", "0000002496153264", "0000002496153218")}
FOUNTAIN = Point(651076.0, 6861409.4).buffer(11.4)          # on the Place Saint-Sulpice: palaces.py builds it, people walk around it


# --- The streets of 1984 where they were rebuilt since ---------------------------------------------
# Through the Louvre a straight road led from gate to gate; the roundabout came in 1993. The street between the Tuileries
# and the Louvre was level; today it dives into a tunnel.
A0, A1 = np.array([651099.5, 6862468.0]), np.array([651217.0, 6862697.0])          # the middle of the road through the Louvre
ALONG = (A1 - A0) / np.hypot(*(A1 - A0))
ACROSS = np.array([ALONG[1], -ALONG[0]])
L0, L1 = np.array([650992.8, 6862849.0]), np.array([650854.6, 6862520.7])          # Avenue du General Lemonnier
at_carrousel = lambda along, across: tuple(np.round(A0 + ALONG * along + ACROSS * across, 2))
at_lemonnier = lambda along, across: tuple(np.round(L0 + (L1 - L0) / np.hypot(*(L1 - L0)) * along + np.array([(L1 - L0)[1], -(L1 - L0)[0]]) / np.hypot(*(L1 - L0)) * across, 2))
END = float(np.hypot(*(A1 - A0)))
# The ways through the buildings: from, to, width.
PASSAGES = [((651080, 6862446.5), (651091, 6862475), 6.2), ((651089.5, 6862443), (651101.5, 6862472), 6.2), ((651101, 6862440), (651111.5, 6862469.5), 6.0),
    ((651200.8, 6862697), (651216.5, 6862729), 4.7), ((651208.5, 6862692.5), (651224, 6862724.5), 4.7), ((651216.5, 6862688.5), (651232, 6862720.5), 4.7), ((651225.5, 6862686), (651240, 6862717), 4.7)]
REBUILT = ("Place du Carrousel", "Avenue du Général Lemonnier")            # these streets of the register...
GATES = [[p[0], p[1]] for p in PASSAGES]
OURS = [                                                                  # ...are replaced with: name, points, lanes, width, both ways?
    ("Place du Carrousel", [(651219.9, 6862735.1), *GATES[3][::-1], at_carrousel(END - 45, -6.4)], 1, 4.5, False),
    ("Place du Carrousel", [(651232.6, 6862728.9), *GATES[5][::-1], at_carrousel(END - 45, -6.4)], 1, 4.5, False),
    ("Place du Carrousel", [at_carrousel(END - 45, -6.4), at_carrousel(45, -6.4)], 3, 10.0, False),
    ("Place du Carrousel", [at_carrousel(45, -6.4), *GATES[0][::-1], (651079.3, 6862440.9)], 1, 5.0, False),
    ("Place du Carrousel", [at_carrousel(45, -6.4), *GATES[1][::-1], (651088.9, 6862437.6)], 1, 5.0, False),
    ("Place du Carrousel", [(651100.3, 6862433.5), *GATES[2], at_carrousel(45, 6.4)], 1, 5.0, False),
    ("Place du Carrousel", [at_carrousel(45, 6.4), at_carrousel(END - 45, 6.4)], 2, 10.0, False),
    ("Place du Carrousel", [at_carrousel(END - 45, 6.4), *GATES[6], (651241.7, 6862724.4)], 1, 4.5, False),
    ("Avenue du Général Lemonnier", [tuple(L0), tuple(L1)], 2, 10.0, True)]
# There the survey does not count; the outlines of streets and sidewalks do.
SCRUBBED = [Polygon([at_carrousel(3, -40), at_carrousel(3, -16.5), at_carrousel(3, 16.5), at_carrousel(3, 60), at_carrousel(END / 2, 85), at_carrousel(END - 4, 17.5), at_carrousel(END - 2, -20), at_carrousel(END / 2, -45)]),
    Polygon([at_lemonnier(28, -13), at_lemonnier(344, -13), at_lemonnier(344, 13), at_lemonnier(28, 13)])]
PAVING = [Polygon([at_carrousel(3, -15.5), at_carrousel(3, 15.5), at_carrousel(30, 11.6), at_carrousel(END - 30, 11.6), at_carrousel(END - 2, 16.0), at_carrousel(END - 2, -16.5), at_carrousel(END - 30, -11.6), at_carrousel(30, -11.6)])
        .difference(Polygon([at_carrousel(38, -1.2), at_carrousel(38, 1.2), at_carrousel(END - 38, 1.2), at_carrousel(END - 38, -1.2)])),
    Polygon([at_lemonnier(28, -5.5), at_lemonnier(330, -5.5), at_lemonnier(345, -9), at_lemonnier(345, 9), at_lemonnier(330, 5.5), at_lemonnier(28, 5.5)])]


# And those for people only, into the Cour Carree.
FOOTWAYS = [((651440, 6862373), (651452, 6862410), 4.6), ((651500, 6862546), (651490, 6862515), 4.6), ((651556, 6862432), (651520, 6862445), 4.6), ((651383, 6862493), (651421, 6862480), 4.6)]
# Cobbled like a lane: the Louvre's courts, and what lies beside the road through them.
COBBLED = [Polygon([(651187, 6862497), (651372, 6862430), (651405, 6862530), (651390, 6862556), (651240, 6862622), (651212, 6862630), (651165, 6862600)]),
    Polygon([(651394, 6862426), (651506, 6862385), (651548, 6862499), (651434, 6862540)])]
# The stone bridge over the moat to the door in the middle of the colonnade, which the scan leaves out: from, to, width.
RAMPS = [((651566.5, 6862428.3), (651516.5, 6862445.6), 8.8), ((651554.0, 6862432.6), (651548.5, 6862434.5), 25.0)]
TUNNELS = box(651880, 6862440, 652260, 6862860)                          # the streets below Les Halles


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
        for g in SCRUBBED[1:]:
            self.level(g)
        for a, b, w in RAMPS:
            self.ramp(np.array(a), np.array(b), w)

    def ramp(self, a, b, w):
        """The ground rises evenly from a to b."""
        d = b - a
        x0, y0, x1, y1 = (int(v) for v in LineString([a, b]).buffer(w).bounds)
        c, r = slice((x0 - self.x0) * 2, (x1 - self.x0) * 2), slice((self.y1 - y1) * 2, (self.y1 - y0) * 2)
        if min(c.start, r.start) < 0 or c.stop > self.ground.shape[1] or r.stop > self.ground.shape[0]:
            return
        q = np.stack(np.meshgrid(np.arange(x0 + .25, x1, .5), np.arange(y1 - .25, y0, -.5)), axis=-1) - a
        along = q @ d / (d @ d)
        on = (along >= 0) & (along <= 1) & (np.abs(q @ np.array([d[1], -d[0]])) <= w / 2 * np.hypot(*d))
        ends = self.at(self.ground, np.array([a - d * .03, b + d * .03]))
        for raster in (self.ground, self.deck):
            raster[r, c][on] = ends[0] + (ends[1] - ends[0]) * along[on]

    def level(self, g):
        """The ground inside a polygon as if it had never been dug: from edge to edge."""
        x0, y0, x1, y1 = (int(v) for v in g.buffer(4).bounds)
        c, r = slice((x0 - self.x0) * 2, (x1 - self.x0) * 2), slice((self.y1 - y1) * 2, (self.y1 - y0) * 2)
        if min(c.start, r.start) < 0 or c.stop > self.ground.shape[1] or r.stop > self.ground.shape[0]:
            return
        X, Y = np.meshgrid(np.arange(x0 + .25, x1, .5), np.arange(y1 - .25, y0, -.5))
        inside = shapely.contains_xy(g, X, Y)
        edge = ndimage.binary_dilation(inside, iterations=3) & ~inside
        for a in (self.ground, self.deck):
            part = a[r, c]
            steady = ndimage.median_filter(part, 9)
            part[inside] = griddata((X[edge], Y[edge]), steady[edge], (X[inside], Y[inside]), method="linear", fill_value=float(np.median(steady[edge])))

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


def with_passages(homes):
    """The openings through which streets lead under houses. What spans them has to be modelled."""
    ways = shapely.union_all([LineString([a, b]).buffer(w / 2, cap_style="flat") for a, b, w in PASSAGES + FOOTWAYS])
    out = []
    for g, p in homes:
        cut = snap(g.difference(ways)) if g.intersects(ways) else g
        out += [(q, p) for q in shapely.get_parts(cut) if q.geom_type == "Polygon" and q.area > 2]
    return out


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
    "PONT DE SULLY": 20.0, "PONT DES ARTS": 11.0, "PONT DU CARROUSEL": 33.0, "PONT ROYAL": 17.0}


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
        over = shapely.union_all(lines).intersection(water.buffer(3))          # the branches at the ends do not count
        for group in shapely.get_parts(shapely.union_all([l.buffer(4) for l in shapely.get_parts(over)])):
            c = shapely.get_coordinates(over.intersection(group))
            if len(c) < 2 or np.hypot(*np.ptp(c, axis=0)) < 8:
                continue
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
    homes = with_passages(without_huts(houses(area, survey)))
    built = shapely.union_all([g for g, p in homes if not p["construction_legere"]], grid_size=SNAP)
    tell(len(homes), "buildings")

    scrubbed = shapely.union_all(SCRUBBED + [Polygon(GARDENS[k]) for k in LAID_OUT_ANEW])

    def lines_of(kind):
        out = [LineString(p) for p, _ in survey.get(kind, []) if len(p) > 1 and frame.intersects(Point(p[0]))]
        return [q for l in out for q in (shapely.get_parts(l.difference(scrubbed)) if l.intersects(scrubbed) else [l]) if q.length > 0.05]
    curbs = []
    for l in above_ground(lines_of("LimiteVoirie"), homes):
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
    ours = SCRUBBED + [q for g in PAVING for q in (Polygon(g.exterior), *(Polygon(i) for i in g.interiors))] + [Polygon(GARDENS[k]) for k in OUTLINED]
    outline = [frame.exterior, built.boundary, water.boundary, Polygon(PAVED).exterior] + [g.exterior for g, _, _ in decks]
    outline += [g.exterior.intersection(frame) for g in ours if g.intersects(frame)] + [LineString(c) for c in CUTS]
    net = shapely.union_all([snap(l) for l in curbs + walls + quays + extra + outline], grid_size=SNAP)
    streets = [(l, p) for l, p in roads() if l.intersects(frame)]
    lanes = [(l, p, ok and not down_by_the_river(l, p, low)) for (l, p), ok in zip(streets, with_curbs(streets, survey))]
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


def above_ground(curbs, homes):
    """The survey also has the curbs of the streets below Les Halles. They run through houses, and so do lines that go on from them."""
    L = np.array(curbs, dtype=object)
    near = np.flatnonzero(shapely.intersects(L, TUNNELS))
    H = np.array([g.buffer(-0.5) for g, p in homes if not p["construction_legere"] and g.intersects(TUNNELS)], dtype=object)
    if not len(near) or not len(H):
        return curbs
    i, j = STRtree(L[near]).query(H, predicate="intersects")
    below = np.bincount(j, shapely.length(shapely.intersection(L[near[j]], H[i])), len(near)) > 1.0
    ends = [{tuple(np.round(l.coords[q], 1)) for q in (0, -1)} for l in L[near]]
    while True:
        known = set().union(*(e for e, b in zip(ends, below) if b))
        more = np.array([b or not known.isdisjoint(e) for e, b in zip(ends, below)])
        if (more == below).all():
            return list(np.delete(L, near[below]))
        below = more


def edges(polygons):
    """Every side of the polygons as a line, and the number of its polygon."""
    ring, of = shapely.get_rings(polygons, return_index=True)
    p, at = shapely.get_coordinates(ring, return_index=True)
    same = at[1:] == at[:-1]
    return shapely.linestrings(np.stack([p[:-1][same], p[1:][same]], axis=1)), of[at[:-1][same]]


def open_streets(F, kinds, r):
    """No wall stands across a street, on its roadway or before a bridge."""
    kinds = kinds.copy()
    roads = np.array([l for l, p, _ in r["lanes"] if (p.get("position_par_rapport_au_sol") or "0") in ("0", "1")], dtype=object)
    walls = np.flatnonzero((kinds == WALL) & (shapely.area(F) < 40))
    W = F[walls]
    crossed = np.zeros(len(W), bool)
    i, j = STRtree(roads).query(W, predicate="intersects")
    crossed[i[shapely.length(shapely.intersection(W[i], roads[j])) > 0.15]] = True

    mine, of = edges(W)

    def beside(those):
        """The share of each wall's outline that touches them."""
        its = edges(F[np.isin(kinds, those)])[0]
        i, j = STRtree(its).query(mine, predicate="dwithin", distance=0.06)
        part = shapely.length(shapely.intersection(mine[i], shapely.buffer(its[j], 0.06, quad_segs=2)))
        part = np.minimum(np.bincount(i, part, len(mine)), shapely.length(mine))
        return np.bincount(of, part, len(W)) / shapely.length(W)
    road = beside((STREET, BRIDGE))
    walk = beside((SIDEWALK, COURT, LANE, BRIDGE_WALK))
    bridges = shapely.union_all([g for g, _, _ in r["decks"]])
    mouth = (shapely.distance(W, bridges) < 3.0) & (shapely.length(W) < 30.0)      # not the parapets of the quays
    open_ = crossed | (road > 0.7) | mouth & (road + walk > 0.8)
    on = shapely.within(shapely.point_on_surface(W), bridges)
    drive = crossed | (road >= walk)
    kinds[walls[open_]] = np.where(on, np.where(drive, BRIDGE, BRIDGE_WALK), np.where(drive, STREET, SIDEWALK))[open_]
    return kinds


def on_cores(work, those):
    """[work(a) for a in those] on several cores: shapely lets the others run while it calculates."""
    with ThreadPoolExecutor(6) as pool:
        return list(pool.map(work, those))


def outline(mask, area):
    """The pixels of a mask (50 cm) as smooth polygons."""

    def rows(first):
        out = []
        for i in first + np.flatnonzero(mask[first:first + 100].any(axis=1)):
            edge = np.flatnonzero(np.diff(np.concatenate([[0], mask[i].astype(np.int8), [0]])))
            y = area[3] - i * 0.5
            out += [box(area[0] + a * 0.5, y - 0.5, area[0] + b * 0.5, y) for a, b in zip(edge[::2], edge[1::2])]
        return shapely.union_all(out, grid_size=0.1)
    return shapely.union_all(on_cores(rows, range(0, len(mask), 100)), grid_size=0.1).buffer(0.6).buffer(-1.2).buffer(0.6).simplify(0.9)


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
    out, like = [], {}
    for g, p in sources.layer("troncon_de_route"):
        name = p["nom_voie_ban_gauche"]
        if name in REBUILT:
            like[name] = p
            continue
        if p["nature"].startswith(("Route", "Rond", "Bretelle") + (("Sentier",) if walks else ())) and not p["fictif"]:
            if p["position_par_rapport_au_sol"] in ("0", "1", "2") and (p["largeur_de_chaussee"] or 0) >= min_width:
                out.append((LineString([q[:2] for q in g["coordinates"]]), p))
    for name, points, lanes, width, both in OURS:
        out.append((LineString(points), {**like[name], "nombre_de_voies": lanes, "largeur_de_chaussee": width, "sens_de_circulation": "Double sens" if both else "Sens direct",
            "acces_vehicule_leger": "Libre", "importance": "4", "position_par_rapport_au_sol": "0", "ours": True}))
    return out


def down_by_the_river(l, p, low):
    """The service roads of the low quays; only the Voie Pompidou was a street for cars there."""
    return p["acces_vehicule_leger"] != "Libre" and p["nom_voie_ban_gauche"] not in (None, "Voie Georges Pompidou") and l.intersection(low.buffer(1.0)).length > 0.5 * l.length


def with_curbs(streets, survey):
    """False for the streets that belong to people on foot, level from wall to wall."""
    lines = np.array([l for l, _ in streets], dtype=object)
    curbs = np.array([LineString(q) for q, _ in survey["LimiteVoirie"] if len(q) > 1], dtype=object)
    around = shapely.buffer(lines, [max(6.5, (p["largeur_de_chaussee"] or 0) / 2 + 2.5) for _, p in streets], cap_style="flat")
    a, b = STRtree(curbs).query(around, predicate="intersects")
    shapely.prepare(around)
    length = np.bincount(a, shapely.length(shapely.intersection(curbs[b], around[a])), len(lines))
    need = np.array([0.6 if p["acces_vehicule_leger"] == "Libre" else 1.1 for _, p in streets])
    main = np.array([bool(p.get("ours")) or p["acces_vehicule_leger"] == "Libre" and int(p["importance"]) <= 4 and (p["largeur_de_chaussee"] or 0) >= 9 for _, p in streets])
    return main | (length > need * shapely.length(lines))


def add_curbs(faces, kinds, r, curbs):
    """Sidewalks for the street faces that reach the houses or the river: what lies beyond the width of the street."""
    solid = STRtree(shapely.buffer(np.concatenate([shapely.get_parts(r["built"]), shapely.get_parts(r["water"])]), 0.1))
    beside = lambda line: shapely.length(shapely.intersection(line, shapely.union_all(solid.geometries[solid.query(line)])))
    road = shapely.union_all([l.buffer(max(p["largeur_de_chaussee"], 3.0) / 2 + 0.4) for l, p, ok in r["lanes"] if ok])
    road = road.buffer(4).buffer(-4)                   # round corners at the crossings
    tree = STRtree(np.array(curbs, dtype=object))
    tree.query(road), solid.query(road)                # builds them, before several cores ask

    def walk(job):
        f, part = job
        part = part.buffer(0.97, join_style="mitre", mitre_limit=2).intersection(f)
        if part.is_empty or beside(part.boundary) < 1.5:
            return None
        return part.difference(shapely.clip_by_rect(road, *part.buffer(1.0).bounds)).simplify(0.05)
    jobs = []
    for f in (f for f, k in zip(faces, kinds) if k == STREET):
        if beside(f.boundary) >= 5:
            lines = shapely.union_all(tree.geometries[tree.query(f, predicate="intersects")])
            rest = f.difference(road).difference(lines.buffer(0.35, quad_segs=2))
            for part in shapely.get_parts(rest.buffer(-0.6)):
                if not part.is_empty:
                    # Only the piece of the street around it: the streets of a whole quarter are one face.
                    jobs.append((shapely.clip_by_rect(f, *part.buffer(3.0).bounds), part))
    return [g for g in on_cores(walk, jobs) if g is not None and not g.is_empty]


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
    wall_tree.query(Point(0, 0))                       # builds it, before several cores ask

    def is_wall(k):
        ring = F[k].exterior
        near = wall_tree.query(ring, predicate="dwithin", distance=0.05)
        return len(near) > 0 and shapely.union_all(walls[near]).buffer(0.06).intersection(ring).length > 0.6 * ring.length
    thin = np.flatnonzero((thick < 0.75) & (kinds == -1) & ~made)
    kinds[thin[np.array(on_cores(is_wall, thin), bool)]] = WALL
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
    for name in LAID_OUT_ANEW:
        kinds[(kinds != HOUSE) & shapely.within(inside, Polygon(GARDENS[name]))] = COURT
    paving = shapely.union_all(PAVING)
    kinds[(kinds != HOUSE) & shapely.within(inside, paving)] = STREET
    kinds[(kinds != HOUSE) & ~shapely.within(inside, paving) & shapely.within(inside, shapely.union_all(SCRUBBED))] = SIDEWALK
    kinds[np.isin(kinds, (COURT, SIDEWALK)) & shapely.within(inside, shapely.union_all(COBBLED))] = LANE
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
    "luxembourg": [(651012, 6860990), (651012, 6861160), (651022, 6861180), (651113, 6861202), (651113, 6861137), (651195, 6861117), (651195, 6861165), (651296, 6861165), (651318, 6861148), (651318, 6861080),
        (651395, 6861080), (651414, 6861080), (651414, 6861222), (651420, 6861222), (651440, 6861212), (651505, 6861165), (651570, 6861050), (651592, 6860990)],
    "tuileries": [(650590, 6863045), (650702, 6862989), (650792, 6862944), (650860, 6862911), (650944, 6862869), at_lemonnier(20, 14.5), at_lemonnier(300, 14.5), (650846, 6862553), (650779, 6862584), (650590, 6862674)],
    "carrousel_north": [(650991, 6862782), (650944, 6862683), (651024, 6862648), (651080, 6862648), (651100, 6862638), (651120, 6862648), (651150, 6862690), (651130, 6862716), (651080, 6862741)],
    "carrousel_south": [(650935, 6862669), (650897, 6862590), (650910, 6862571), (650990, 6862540), (651055, 6862530), (651075, 6862515), (651085, 6862536), (651068, 6862572), (651030, 6862598), (651012, 6862635)],
    "palais_royal": [(651335, 6862852), (651440, 6862852), (651500, 6863010), (651360, 6863010)],
    "halles": [(651752, 6862826), (651800, 6862802), (651868, 6862774), (651915, 6862766), (651985, 6862768), (652048, 6862720), (652020, 6862592), (651972, 6862600), (651925, 6862614), (651905, 6862640),
        (651848, 6862661), (651790, 6862686), (651768, 6862700), (651822, 6862725), (651828, 6862765), (651800, 6862785), (651752, 6862796)],
    "oratoire_west": [(651428, 6862601), (651440, 6862602), (651494, 6862580), (651497, 6862558), (651490, 6862549), (651425, 6862574)],
    "oratoire_east": [(651517, 6862560), (651528, 6862561), (651552, 6862546), (651540, 6862538), (651518, 6862545)],
    "colonnade_north": [(651582, 6862536), (651604, 6862527), (651577, 6862441), (651560, 6862446), (651573, 6862480), (651583, 6862520)],
    "colonnade_south": [(651553, 6862420), (651566, 6862417), (651536, 6862332), (651490, 6862351), (651491, 6862358), (651521, 6862351)],
    "infante_west": [(651346, 6862367), (651364, 6862403), (651424, 6862383), (651414, 6862353)],
    "infante_east": [(651450, 6862374), (651487, 6862362), (651486, 6862346), (651446, 6862353)],
    "laurent_prache": [(651102, 6861789), (651108, 6861803), (651140, 6861797), (651136, 6861783), (651121, 6861780)],
    "desruelles": [(651118, 6861746), (651121, 6861738), (651160, 6861724), (651214, 6861707), (651222, 6861745), (651206, 6861734), (651160, 6861742), (651130, 6861749)],
    "ecoles": [(651925, 6861210), (651980, 6861210), (651980, 6861250), (651925, 6861250)],
    "ile_de_france": [(652440, 6861490), (652490, 6861480), (652490, 6861560), (652450, 6861560)],
    "tino_rossi": [(652408, 6861362), (652530, 6861362), (652530, 6861455), (652408, 6861455)]}
OUTLINED = ("tuileries", "carrousel_north", "carrousel_south", "halles", "oratoire_west", "oratoire_east", "colonnade_north", "colonnade_south", "infante_west", "infante_east",
    "laurent_prache", "desruelles")       # exactly so, the survey has no line there
LAID_OUT_ANEW = ("halles",)                                                   # and nothing that the survey has in it counts
# Between the Luxembourg garden and the Senate.
CUTS = [[(651113, 6861202), (651113, 6861137), (651195, 6861117), (651195, 6861165), (651296, 6861165), (651318, 6861148), (651322, 6861080)], [(651405, 6861085), (651414, 6861085), (651414, 6861226)]]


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
