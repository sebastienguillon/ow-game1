"""Where the railway and the ring road pass over the streets, for bake.py: decks of steel or concrete, their abutments and pillars.

Places, tracks and heights are those of the register; the railway's heights are corrected with the laser scan, which knows the ground
beside each bridge. The terrain slopes down to the streets there, so a deck goes on for some meters on both sides and stands on walls.
Nothing drives up there. All heights in meters above the sea; everything is cut along fixed lines, so that two sheets agree on it.
Also the arches at which streets end below another one (G.MOUTHS) or in the wall of a bridge (G.ARCHES)."""
import sys

import numpy as np
import shapely
from scipy import ndimage
from shapely.geometry import LineString, Point, box

import former
import ground as G
import ring
import ring_edges
import sources
import terrain as T

STEEL, STONE, BALLAST, RAIL, CONCRETE, TARMAC, DARK, ROAD, ZINC = range(9)    # ROAD: tarmac like that of the streets, not a plain colour. ZINC: guard rails
COLORS = np.array([(.075, .092, .088), (.36, .34, .30), (.12, .105, .092), (.27, .25, .22), (.40, .395, .375), (.060, .060, .062), (.010, .010, .011), (.060, .060, .062), (.30, .31, .32)])
CELL = 8.0                       # the decks are cut into squares
APPROACH = 16.0                  # how far a railway deck goes on into the embankment
UNDER = 1.35                     # from the rails to the underside
LOW = 2.8                        # what is lower above open ground gets walls
OPEN = (G.STREET, G.CURB, G.GUTTER, G.LANE, G.BRIDGE, G.BRIDGE_WALK, G.WATER, G.QUAY)
WALK = 3.4                       # the sidewalk under a bridge: the survey often draws the whole embankment as one
TOO_HIGH = box(655150, 6859760, 655240, 6859910)          # a track that crosses the others inside the yard of Bercy
found = None


def whole_map():
    import bake                 # which imports this file
    return bake.OUTLINE


class Deck:
    """The bridges that lie side by side. lines: [(coordinates with heights, half width)]."""

    def __init__(self, lines, road, pillars=False):
        self.lines, self.road, self.pillars = lines, road, pillars
        shape = shapely.union_all([LineString(c[:, :2]).buffer(w, cap_style="flat", join_style="mitre", mitre_limit=2) for c, w in lines])
        if not road:
            shape = shape.buffer(1.5, join_style="mitre").buffer(-1.5, join_style="mitre")       # no gaps of a hand's breadth
            shape = shapely.union_all([shapely.Polygon(g.exterior, [i for i in g.interiors if shapely.Polygon(i).area > 150]) for g in shapely.get_parts(shape)])
        self.shape = shape.simplify(.05).intersection(whole_map())

    def across(self, a, b):
        """Whether an edge from a to b is where the deck ends, not its side."""
        q = Point((a + b) / 2)
        l = min((LineString(c[:, :2]) for c, _ in self.lines), key=q.distance)
        s = np.clip(l.project(q), .5, l.length - .5)
        u, v = (np.array(l.interpolate(s + e).coords[0]) for e in (-.5, .5))
        return abs(np.dot(v - u, b - a)) < .6 * np.hypot(*(b - a))

    def height(self, x, y):
        """In between tracks of different heights, something in between."""
        total, weight = np.zeros(len(x)), np.zeros(len(x))
        q = shapely.points(x, y)
        for c, _ in self.lines:
            l = LineString(c[:, :2])
            s = np.append(0, np.cumsum(np.hypot(*np.diff(c[:, :2], axis=0).T)))
            w = 1 / (shapely.distance(q, l) + .4) ** 2
            total += w * np.interp(shapely.line_locate_point(l, q), s, c[:, 2])
            weight += w
        return total / weight


class Viaduct(Deck):
    """The same for the ring road: ring.py knows its heights."""
    road, pillars = True, False

    def __init__(self, span):
        self.lines = [(np.column_stack([v.xy, v.z])[max(a - 2, 0):b + 3], v.half) for v, a, b in span.parts]
        self.span, self.shape, self.height, self.own, self.field = span, span.shape, span.height, span.own, span.field


def beside(end, before):
    """The height of the ground on the line that ends here, 3 to 12 m further on."""
    d = (end - before)[:2] / np.hypot(*(end - before)[:2])
    return float(np.median(scanned(end[:2] + d * np.array([3.0, 6.0, 9.0, 12.0])[:, None])))


def scanned(q, kind="MNT"):
    """The heights of the ground at these places, or of whatever stands on it (MNS)."""
    area = (*(int(v) for v in q.min(axis=0) - 4), *(int(v) for v in q.max(axis=0) + 4))
    h = sources.heights(kind, area)
    k = h.shape[0] / (area[3] - area[1])
    return ndimage.map_coordinates(np.nan_to_num(h), [(area[3] - q[:, 1]) * k - .5, (q[:, 0] - area[0]) * k - .5], order=1, mode="nearest")


def on_top(c, ends):
    """The deck where the scan saw it from above, or None. The register's heights are often those of the street below, or 5 m off over hundreds of metres. ends: where other decks begin.
    The scan sees trains and trees too: it only counts if it meets the ground, or the next deck, at both ends. One will do if the deck is level: the embankment may be gone on the other side."""
    l = LineString(c[:, :2])
    a, b = c[0, :2], c[-1, :2]
    u, v = (np.array(l.interpolate(t).coords[0]) for t in (min(8, l.length / 2), max(l.length - 8, l.length / 2)))
    u, v = (a - u) / np.hypot(*(a - u)), (b - v) / np.hypot(*(b - v))
    s = np.linspace(-24, l.length + 24, int((l.length + 48) // 3) + 1)
    q = np.array([a - u * t if t < 0 else b + v * (t - l.length) if t > l.length else l.interpolate(t).coords[0] for t in s])
    d = np.gradient(q, axis=0)
    left = np.column_stack([-d[:, 1], d[:, 0]]) / np.hypot(*d.T)[:, None]
    top = ndimage.gaussian_filter1d(ndimage.median_filter(np.median([scanned(q + left * w, "MNS") for w in (-1.2, 0, 1.2)], axis=0), 9, mode="nearest"), 1.5, mode="nearest")
    ground = scanned(q)
    meets = [np.median(np.abs(top - ground)[beyond]) < .5 or sum(np.hypot(*(ends - p).T) < 3) > 1 for p, beyond in ((a, (s < -3) & (s > -16)), (b, (s > l.length + 3) & (s < l.length + 16)))]
    on = (s >= 0) & (s <= l.length)
    if not all(meets) and not (any(meets) and np.ptp(top[on]) < .6) or np.abs(np.diff(top) / np.diff(s))[on[1:] & on[:-1]].max(initial=0) > .08:
        return None
    here = np.unique(np.concatenate([shapely.line_locate_point(l, shapely.points(c[:, :2])), np.arange(0, l.length, 12.0)]))
    return np.column_stack([shapely.get_coordinates(shapely.line_interpolate_point(l, here)), np.interp(here, s, top)])


def landed(roads):
    """The decks of roads, each one longer where it stops in the air: until the embankment is as high as it is."""
    lines = [LineString(c[:, :2]) for c, _ in roads]
    out = []
    for i, (c, w) in enumerate(roads):
        ends = []
        for a, b in ((0, 1), (-1, -2)):
            if any(l.distance(Point(c[a, :2])) < 3 for j, l in enumerate(lines) if j != i):
                continue                                                     # there the next one begins
            d = c[a] - c[b]
            d /= np.hypot(*d[:2])
            s = np.arange(2.0, 21.0)
            z = scanned(c[a, :2] + d[:2] * s[:, None])
            up = c[a, 2] + np.clip(d[2], -.04, .04) * s
            there = np.flatnonzero(z > up - .25)
            k = there[0] if len(there) else int(np.argmax(z - up))
            ends.append((a, np.array([*(c[a, :2] + d[:2] * s[k]), min(z[k], up[k] + .3) if len(there) else up[k]])))
        for a, p in ends:
            c = np.vstack([p, c]) if a == 0 else np.vstack([c, p])
        out.append((c, w))
    return out


def read():
    """All decks of the map, the same for every sheet."""
    area = whole_map()
    sources.look_at(area.bounds, 0)
    tracks, roads = [], []
    for g, p in sources.layer("troncon_de_voie_ferree"):
        c = shapely.get_coordinates(shapely.geometry.shape(g), include_z=True)
        # In the south the metro too: line 13 beside the railway, line 8 over the Marne. metro.py draws the others.
        if p["position_par_rapport_au_sol"] == "1" and p["nature"] in ("LGV", "Voie ferrée principale", "Voie de service", "Sans objet", *(("Métro",) if c[0, 1] < 6858600 else ())):
            l = LineString(c[:, :2])
            if c[:, 2].min() > 0 and not l.intersects(TOO_HIGH) and area.contains(l.centroid) and not former.AREA.contains(l.centroid):
                tracks.append((c, {1: 2.15, 2: 4.0}.get(p["nombre_de_voies"] or 1, 6.0)))
    mine = {v.id for v in ring.roads()}
    for g, p in sources.layer("troncon_de_route"):
        if p["cleabs"] in G.GONE or p["cleabs"] in mine or p["cleabs"] in G.outer_towns.AS_STREETS and p["cleabs"] in G.UNNAMED:          # that of a bridge of the Seine is in ground.py
            continue
        up = int(p["cleabs"][8:]) in G.south.VIADUCT
        if (p["position_par_rapport_au_sol"] in ("1", "2") or up) and p["nature"] in ("Type autoroutier", "Bretelle"):
            c = shapely.get_coordinates(shapely.geometry.shape(g), include_z=True)
            new = c[0, 1] > 6865800 or c[0, 0] > 655600
            if LineString(c[:, :2]).intersects(area) and (c[0, 1] < 6860200 or new) and (new or up or p["position_par_rapport_au_sol"] == "1" or LineString(c[:, :2]).intersects(G.west.VIADUCT)):
                roads.append((c, (p["largeur_de_chaussee"] or 7) / 2 + .8))
    ends = np.array([c[k, :2] for c, _ in tracks + roads for k in (0, -1)])
    tracks, roads = ([(seen if (seen := on_top(c, ends)) is not None else c, w) for c, w in some] for some in (tracks, roads))
    longer = []
    for c, w in tracks:
        c = c.copy()
        ends = []
        for a, b in ((0, 1), (-1, -2)):
            real = beside(c[a], c[b])
            d = (c[a] - c[b])[:2]
            if abs(real - c[a, 2]) < 2.3:
                c[a, 2] = real
            ends.append(np.array([*(c[a, :2] + d / np.hypot(*d) * APPROACH), c[a, 2]]))
        longer.append((np.vstack([ends[0], c, ends[1]]), w))
    # Decks that touch are one.
    shapes = [LineString(c[:, :2]).buffer(w + 1.5) for c, w in longer]
    groups = []
    for whole in shapely.get_parts(shapely.union_all(shapes)):
        groups.append(Deck([t for t, s in zip(longer, shapes) if s.intersects(whole)], False))
    # And of small streets over others.
    over = [(np.array([[*a, z], [*b, z]]), w / 2) for a, b, w, z in G.north_east.OVER + G.south.OVER + G.outer_towns.OVER]
    return groups + [Viaduct(s) for s in ring.decks()] + [Deck([r], True, pillars) for some, pillars in ((roads, True), (over, False)) for r in landed(some)]


def decks(area):
    """Those that touch this sheet with its margin."""
    global found
    if found is None:
        found = read()
        sources.look_at(area)
    return [d for d in found if d.shape.intersects(box(*area))]


def build(mine, r, levels, network, bake, out, far):
    """Draw what lies in this sheet. Returns the triangles that stop the player."""
    frame = box(*mine)
    near = frame.buffer(25)
    todo = [d for d in decks(r["area"]) if d.shape.intersects(near)]
    B = Builder(near, bake)
    for k, (line, *more) in enumerate(G.MOUTHS + G.ARCHES):
        if line.intersects(near) and k not in ring.opened():
            mouth(line, *more, B)
    ring.build(r["area"], levels, B, sys.modules[__name__])
    ring_edges.draw(r["area"], levels, network, B, sys.modules[__name__])
    ring_edges.lintels(r["area"], levels, network, B, sys.modules[__name__])
    r["ring_edges"] = B.edges
    if not todo:
        return B.finish(out, far)
    kinds = np.asarray(r["kinds"])
    faces = np.array(r["faces"], dtype=object)
    faces, kinds = faces[np.isin(kinds, OPEN)], kinds[np.isin(kinds, OPEN)]
    tree = shapely.STRtree(faces)
    driven = ring.driven(network["lanes"], network["turns"], near) if any(isinstance(d, Viaduct) for d in todo) else None
    for deck in todo:
        there = tree.query(deck.shape, predicate="intersects")
        ways = shapely.union_all(faces[there])
        draw(deck, ways.buffer(WALK), levels, B, [d for d in todo if d.road and d is not deck], [(shapely.union_all(faces[there][np.isin(kinds[there], some)]), level) for some, level in (((G.STREET, G.LANE), T.UPPER), (G.BRIDGE, T.DECK))], driven)
    pillars([d for d in todo if d.pillars], near, r, levels, network, B)
    return B.finish(out, far)


def mouth(line, wide, high, floor, B):
    """The dark arch of a street under another one, on the wall G.RETAINED: on the left side of a line, its middle in the middle."""
    a, b = np.array(line.coords[0]), np.array(line.coords[-1])
    d = (b - a) / np.hypot(*(b - a))
    n = np.array([-d[1], d[0]])
    o = (a + b) / 2 + n * .42
    x = np.linspace(-1, 1, 13)
    arch = lambda w, h, rise: np.column_stack([x * w / 2, h - rise * x ** 2])
    inner, outer = arch(wide, high, 1.5), arch(wide + 1.3, high + .6, 1.6)
    put = lambda q, out: np.column_stack([o + d * q[:, :1] + n * out, floor + q[:, 1]])
    n3 = np.array([*n, 0.0])
    p, q, r = put(inner, .04), put(outer, .14), put(inner, .14)
    foot = lambda v: np.column_stack([v[:, :2], np.full(len(v), floor - .5)])
    strip = lambda u, v: np.concatenate([np.stack([u[:-1], u[1:], v[1:]], axis=1), np.stack([u[:-1], v[1:], v[:-1]], axis=1)])
    B.add(strip(foot(p), p), n3, DARK)
    B.add(strip(r, q), n3, STONE)
    for k, s in ((0, -1), (-1, 1)):
        for u, v in ((r[k], q[k]),):
            c = np.array([[*u[:2], floor - .5], [*v[:2], floor - .5], v, u])
            B.add(c[[[0, 1, 2], [0, 2, 3]]], n3, STONE)


def draw(deck, ways, levels, B, others, roadway, driven=None):
    """roadway: [(where cars drive, which level of the ground that is)]. driven: says whether they cross a line on a viaduct at some height."""
    x0, y0, x1, y1 = deck.shape.bounds
    shape = deck.shape.intersection(B.frame.buffer(CELL))
    if shape.is_empty:
        return
    ground = lambda p: levels.at(np.zeros(len(p), int), p[:, 0], p[:, 1])
    size = CELL / 2 if isinstance(deck, Viaduct) else CELL             # between two roads side by side a viaduct bends within a few metres
    cells = [box(x, y, x + size, y + size) for x in np.arange(np.floor(x0 / size) * size, x1, size) for y in np.arange(np.floor(y0 / size) * size, y1, size)]
    cells = np.array(cells)[shapely.intersects(cells, shape)]
    if deck.road:
        # Open below wherever there is room to walk.
        c = shapely.get_coordinates(shapely.centroid(shapely.intersection(cells, shape)))
        closed = shapely.union_all(cells[(deck.height(*c.T) - ground(c) < LOW)]).difference(ways)
    else:
        closed = shape.difference(ways)
        closed = shapely.union_all([g for g in shapely.get_parts(closed) if g.geom_type == "Polygon" and g.area > 6])
    solid = shape.intersection(closed).buffer(0)
    over = shape.difference(closed.buffer(.01)).buffer(0)
    top, below = (ROAD, CONCRETE) if deck.road else (BALLAST, STEEL)
    for cell in cells:
        for part, up, finish, drop in ((shape, 1, top, 0), (over, -1, below, UNDER)):
            bits = shapely.get_parts(part.intersection(cell))
            for g in ring.in_strips([g for g in bits if g.geom_type == "Polygon"], deck.field) if isinstance(deck, Viaduct) else bits:
                if g.geom_type == "Polygon" and g.area > .02:
                    t = shapely.get_coordinates(shapely.get_parts(shapely.constrained_delaunay_triangles(g))).reshape(-1, 4, 2)[:, :3]
                    z = deck.height(*t.reshape(-1, 2).T).reshape(-1, 3) - drop
                    B.add(np.dstack([t, z]), np.array([0, 0, float(up)]), finish, stops=up > 0)
    # Walls down to the ground, against the streets and along the sides.
    def edges(line):
        for g in shapely.get_parts(line):
            if g.geom_type == "LineString" and g.length > .05:
                c = shapely.get_coordinates(shapely.segmentize(g, 4.0))
                yield from zip(c[:-1], c[1:])
    for g in shapely.get_parts(solid):
        if g.geom_type != "Polygon":
            continue
        for a, b in edges(shapely.orient_polygons(g).boundary):
            p = np.array([a, b])
            n = np.array([b[1] - a[1], a[0] - b[0], 0]) / max(np.hypot(*(b - a)), 1e-6)
            z = deck.height(*p.T)
            foot = np.minimum(ground(p), ground(p + n[:2] * .6)) - .7
            if (foot > z).all():
                continue                                                   # where a viaduct begins the ground can still lie above it: that was a wall across its lanes, upside down
            B.upright(p, np.minimum(foot, z), z, n, CONCRETE if deck.road else STONE, stops=True)
            if not (deck.road and deck.across(a, b)):
                B.upright(p + n[:2] * .12, z - .45, z + .12, n, CONCRETE, detail=True)
    joins = lambda p, h, on=(T.UPPER, T.DECK): any(level in on and some.contains(Point(p)) and abs(float(levels.at(np.array([level]), p[:1], p[1:])[0]) - h) < .4 for some, level in roadway)
    # The girders at the sides.
    sides = shape.boundary.intersection(deck.shape.boundary.buffer(.01))
    along = []
    for a, b in edges(sides if deck.road else sides.intersection(over.buffer(.02))):
        middle = (a + b) / 2
        if isinstance(deck, Viaduct):
            o = np.array([b[1] - a[1], a[0] - b[0]]) / max(np.hypot(*(b - a)), 1e-6)
            o = -o if deck.shape.contains(Point(middle + o * .05)) else o

            def left_out(p, q):
                m = (p + q) / 2
                h = float(deck.height(*m[:, None])[0])
                return not deck.own.contains(Point(m)) or joins(m + o * .6, h, (T.DECK,)) or driven and driven(p, q, h) or ring_edges.goes_on(m + o * .5, h, deck.span) or any(
                    not isinstance(d, Viaduct) and d.shape.contains(Point(m)) and abs(float(d.height(*m[:, None])[0]) - h) < 1.2 for d in others)
            along += [(p, q, deck.height(*np.array([p, q]).T), o) for p, q in ring_edges.stretches(a, b, left_out)]
            continue
        if deck.across(a, b) or deck.road and any(o.shape.contains(Point(middle)) and abs(o.height(*middle[:, None])[0] - deck.height(*middle[:, None])[0]) < 1.2 for o in others):
            continue
        d = (b - a) / max(np.hypot(*(b - a)), 1e-6)
        n = np.array([d[1], -d[0], 0])
        if deck.shape.contains(Point((a + b) / 2 + n[:2] * .05)):
            n = -n
        p = np.array([a, b])
        z = deck.height(*p.T)
        o = n[:2]
        if deck.road:
            # Where a slip road has come down onto a street or a bridge it needs no parapet: seven lanes had one across them at the Pont de Sèvres.
            level = lambda p, q: joins((p + q) / 2 + o * .6, float(deck.height(*((p + q) / 2)[:, None])[0]))
            along += [(p, q, deck.height(*np.array([p, q]).T), o) for p, q in ring_edges.stretches(a, b, level)]
            continue
        B.upright(p, z - UNDER, z + .75, n, STEEL)
        B.upright(p - o * .12, z, z + .75, -n, STEEL)
        B.flat(p + o * .16, p - o * .24, z + .75, STEEL)
        B.upright(p + o * .16, z + .62, z + .75, n, STEEL)
        B.upright(p + o * .16, z - UNDER, z - UNDER + .13, n, STEEL, detail=True)
        B.flat(p + o * .16, p, z - UNDER + .13, STEEL, detail=True)
        for f in np.arange(.5, np.hypot(*(b - a)), 1.5):
            q = np.array([a + d * (f - .05), a + d * (f + .05)])
            zq = deck.height(*q.T)
            B.upright(q + o * .14, zq - UNDER, zq + .65, n, RAIL, detail=True)
    if deck.road:
        ring_edges.parapet(B, sys.modules[__name__], along, UNDER)
        return
    for c, w in deck.lines:
        line = LineString(c[:, :2])
        tracks = {2.15: (0.0,), 4.0: (-1.9, 1.9)}.get(w, (-3.8, 0.0, 3.8))
        for t in tracks:
            for side in (-.75, .75):
                rail = line.offset_curve(t + side) if t + side else line
                for a, b in edges(rail.intersection(shape)):
                    d = (b - a) / max(np.hypot(*(b - a)), 1e-6)
                    n = np.array([d[1], -d[0]])
                    p = np.array([a, b])
                    z = deck.height(*p.T) + .12
                    B.flat(p + n * .05, p - n * .05, z, RAIL, detail=True)
                    B.upright(p + n * .05, z - .12, z, np.array([*n, 0]), RAIL, detail=True)
                    B.upright(p - n * .05, z - .12, z, -np.array([*n, 0]), RAIL, detail=True)
                    if over.contains(Point((a + b) / 2)):                  # the beam under it
                        z = z - .12 - UNDER
                        for s in (-.15, .15):
                            B.upright(p + n * s, z - .5, z, np.array([*(n * np.sign(s)), 0]), STEEL, detail=True)
                        B.flat(p + n * .15, p - n * .15, z - .5, STEEL, detail=True, up=-1)


def pillars(decks, frame, r, levels, network, B):
    """Walls across the ring road's axis, every 22 m, out of the way of lanes and footpaths."""
    lanes = np.array([LineString(l["points"]) for k in ("lanes", "turns") for l in network[k]], dtype=object)
    lanes = shapely.STRtree(lanes[shapely.intersects(lanes, frame)])
    paths = shapely.linestrings(network["paths"][network["links"][:, :2]])
    paths = shapely.STRtree(paths[shapely.intersects(paths, frame)])
    for deck in decks:
        (c, w), = deck.lines
        line = LineString(c[:, :2])
        for s in np.arange(11.0, line.length - 4, 22.0):
            for t in s + np.array([0, 3, -3, 6, -6, 9, -9]):
                if not 1 < t < line.length - 1:
                    continue
                a, b = (np.array(line.interpolate(t + e).coords[0]) for e in (-.5, .5))
                d = (b - a) / np.hypot(*(b - a))
                o, n = (a + b) / 2, np.array([-d[1], d[0]])
                if not frame.contains(Point(o)) or not deck.shape.contains(Point(o)):
                    break
                foot = np.array([o + d * u + n * v for u, v in ((-.55, -w * .62), (.55, -w * .62), (.55, w * .62), (-.55, w * .62))])
                plan = shapely.Polygon(foot)
                if lanes.query(plan, predicate="dwithin", distance=1.7).size or paths.query(plan, predicate="dwithin", distance=.7).size:
                    continue
                z0 = levels.at(np.zeros(4, int), *foot.T).min() - .8
                z1 = deck.height(*o[:, None])[0] - UNDER + .3
                if z1 - z0 < 2.6:
                    break
                for i in range(4):
                    p = np.array([foot[i], foot[(i + 1) % 4]])
                    m = np.array([p[1, 1] - p[0, 1], p[0, 0] - p[1, 0], 0]) / np.hypot(*(p[1] - p[0]))
                    B.upright(p, np.full(2, z0), np.full(2, z1), m, CONCRETE, stops=True)
                break


class Builder:
    def __init__(self, frame, bake):
        self.frame, self.bake = frame, bake
        self.p, self.n, self.f, self.d, self.s = [], [], [], [], []
        self.edges = []                                          # the parapets of the ring road and other roads, for ring_edges.fences

    def add(self, p, n, finish, detail=False, stops=False):
        p = np.asarray(p, float)
        self.p.append(p)
        self.n.append(np.broadcast_to(n, (len(p), 3)))
        for l, v in ((self.f, finish), (self.d, detail), (self.s, stops)):
            l.append(np.full(len(p), v))

    def upright(self, p, low, high, n, finish, detail=False, stops=False):
        q = np.array([[*p[0], low[0]], [*p[1], low[1]], [*p[1], high[1]], [*p[0], high[0]]])
        self.add(q[[[0, 1, 2], [0, 2, 3]]], n, finish, detail, stops)

    def flat(self, p, q, z, finish, detail=False, up=1):
        c = np.array([[*p[0], z[0]], [*p[1], z[1]], [*q[1], z[1]], [*q[0], z[0]]])
        self.add(c[[[0, 1, 2], [0, 2, 3]]], np.array([0, 0, float(up)]), finish, detail)

    def finish(self, out, far):
        if not self.p:
            return np.empty((0, 3, 3))
        p, n, f, d, s = (np.concatenate(v) for v in (self.p, self.n, self.f, self.d, self.s))
        ok = shapely.contains_xy(self.frame, p[:, :, :2].mean(axis=1))
        p, n, f, d, s = p[ok], n[ok], f[ok], d[ok], s[ok]
        # Clockwise from outside.
        turned = np.einsum("ij,ij->i", np.cross(p[:, 1] - p[:, 0], p[:, 2] - p[:, 0]), n) > 0
        p[turned] = p[turned][:, ::-1]
        g = self.bake.to_game(p)
        n = np.repeat(np.column_stack([n[:, 0], n[:, 2], -n[:, 1]])[:, None], 3, axis=1)
        colors = np.column_stack([COLORS[f], np.zeros(len(f))])
        keys = self.bake.chunk_of(g.mean(axis=1)[:, [0, 2]])
        road = f == ROAD
        for some, look, finish in ((~road, colors, (.8, self.bake.PAINTED)), (road, *self.bake.finish_of(G.STREET))):
            if some.any():
                out.add(g[some], n[some], look[some] if look is colors else look, finish, keys[some])
        far.add(g[~d], n[~d], colors[~d], (.8, self.bake.PAINTED), keys[~d])
        return g[s]
