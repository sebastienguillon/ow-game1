"""Streets that lead through the end of a bridge (`Passage`) or below another street (`Underpass`): the Quai de la Gare becomes the Quai d'Ivry below the Pont National, between two walls of limestone and under a flat ceiling.

The deck is the ground there (City.ground_height), and the street lies some 7 m below it, open at both ends. G.UNDER is for the quays between an abutment and the river, with
an arch of the bridge above them; here the bridge has nothing but ground, and the passage is cut into it.

- `G.UNDERPASSES` says where the walls are and the curbs, and how high the ceiling. Its streets are in G.under(), so that nobody takes the heights of their lanes from the deck.
- roads.py measures the width of a street in there between these curbs (`tarmac`), and paints its lines apart from those of the bridge (`low_lines`).
- `outer_bridges.THROUGH` names the streets that go on below a boulevard around La Défense and at Joinville, `underways.THROUGH` those in the city and nearer to it, one or several to a passage. All the rest follows from their lines and the walls of the boulevard:
  the shape, the sidewalks, the height of the floor (even between the streets outside, whatever number of them) and that of the ceiling (THICK below the street above).
- At the export `cut` opens the walls at both ends, and `build` draws the rest. The ground there gets the height of the street just outside (`Floor`), and so does the picture that the light works with (`light`).
"""
import collections
import functools

import numpy as np
import shapely
import shapely.ops
from scipy import ndimage, sparse
from scipy.sparse.linalg import spsolve
from scipy.spatial import cKDTree
from shapely.geometry import LineString, Polygon

import ground as G
import terrain as T
import underways

OUTSIDE = .25                   # m before the ends, where the height of the street is measured
WANDERS = .5                    # m that the survey's wall above an opening may lie beside our line: 12 cm left strips of it standing in the lanes at three places
EDGE = 1.5, 2.0                 # m before an opening and beside its ends, where the corners of the street below are looked at
ACROSS = 2.5                    # m before an opening, where nothing but roadway lies between the curbs
FLANK, SET_BACK = 5.0, .15      # m of front drawn to both sides of an opening, and how far behind the face of the walls there
STEP = 1.0                      # m between two rows of the floor and the walls
DIM, REACH = .62, 6.0           # how much daylight is left deep inside, and within how many metres of an end it fades
BESIDE = 2.0                    # m around a passage where the light knows the street in it instead of the ground above
PIER, PROUD = 1.7, .3           # the stones on both sides of an opening: how wide, and how far they stand out
PLINTH, LEDGE = (.9, .05), (.45, .12)           # the foot of the walls, and the ledge that carries the ceiling: height and depth
BEAM = (.5, .1)                 # over the opening of an Underpass: how high, and how far it stands out
THICK, HIGHEST, WALKS, CELL = .7, 6.0, 1.6, 2.0                # below a street: how thick it is, how high the ceiling may be, the width of the sidewalks beside the other one, and the size of the pieces
FIRM, BEFORE, FADE = 3.2, 7.0, 4.0               # m from the walls where the scan is right, and how far outside an opening the street is evened out, with its way back to the scan
SOFFIT = .35                    # the bridge's own cornice begins that far below its top (crossings.py)


def only_lines(g):
    return shapely.union_all([q for q in shapely.get_parts(shapely.line_merge(shapely.union_all([q for q in shapely.get_parts(shapely.get_parts(g)) if q.geom_type == "LineString"]))) if q.length > .02])


class Passage:
    """u: m from the first end, v: m from the first wall."""

    def __init__(self, bridge, streets, walls, curbs, ceiling):
        self.bridge, self.streets, self.ceiling = bridge, streets, ceiling
        at = lambda some: np.array([(652000 + x, 6861800 - z) for x, z in some], float)
        self.deck = LineString(G.BRIDGE_AXES[bridge]).buffer(G.BRIDGE_WIDTHS[bridge] / 2, cap_style="flat")
        (a, b), (c, _) = (at(w) for w in walls)
        self.along = (b - a) / np.hypot(*(b - a))
        across = np.array([-self.along[1], self.along[0]])
        self.across = across * np.sign((c - a) @ across)                          # to the other wall
        self.width = float((c - a) @ self.across)
        # Both walls are as long as the deck is wide there.
        cuts = [self.deck.intersection(LineString([p - self.along * 60, p + self.along * 60])) for p in (a, a + self.across * self.width)]
        ends = [sorted(((np.array(q) - a) @ self.along for q in (g.coords[0], g.coords[-1]))) for g in cuts]
        self.a, self.first, self.last = a, np.array([e[0] for e in ends]), np.array([e[1] for e in ends])
        self.curbs = [(lambda q: ((q - a) @ self.along, (q - a) @ self.across))(at(c)) for c in curbs]
        self.shape = Polygon([self.point(self.first[0], 0), self.point(self.first[1], self.width), self.point(self.last[1], self.width), self.point(self.last[0], 0)])
        rows = self.rows()
        self.road = Polygon([*(self.point(u, l) for u, l in zip(*self.line(rows, 0))), *(self.point(u, r) for u, r in reversed(list(zip(*self.line(rows, 1)))))])

    def point(self, u, v):
        return self.a + self.along * np.asarray(u)[..., None] + self.across * np.asarray(v)[..., None]

    def place(self, xy):
        q = np.asarray(xy, float) - self.a
        return q @ self.along, q @ self.across

    def end(self, k, v):
        """Where the passage begins (0) or ends (1), at a distance from its first wall."""
        a, b = (self.first, self.last)[k]
        return a + (b - a) * np.asarray(v) / self.width

    def curb(self, k, u):
        return np.interp(u, *self.curbs[k])

    def rows(self):
        """How far along the rows of the floor lie, as shares."""
        long = (self.last - self.first).mean()
        return np.linspace(0, 1, int(np.ceil(long / STEP)) + 1)

    def line(self, rows, k, off=0.0):
        """A curb: u and v at each row, moved to the other wall by `off`."""
        v = self.curb(k, self.first.mean() + (self.last - self.first).mean() * rows) + off
        return self.end(0, v) + (self.end(1, v) - self.end(0, v)) * rows, v


    def height(self, levels, xy):
        return Floor(self, levels).at(*self.place(xy))

    def triangles(self, levels, bake):
        return [(bake.quads(q), kind) for q, kind in strips(self, Floor(self, levels))]


def paved(row, more):
    """What the streets of a row of outer_bridges.THROUGH need, and so much more on both sides."""
    return shapely.union_all([line.buffer(wide / 2 + .3 + more, cap_style="flat") for _, wide, line in row])


def walks_of(row):
    """How wide the sidewalks of this row are: WALKS, unless underways.py says otherwise."""
    return underways.WALKS.get(int(row[0][0][8:]), WALKS)


@functools.cache
def ways_through():
    """The streets of every Underpass with their sidewalks: no railing of a garden stands across them."""
    return shapely.union_all([paved(row, walks_of(row)) for row in G.outer_towns.THROUGH])


def on_grid(z, corner, xy):
    xy = np.asarray(xy, float)
    return ndimage.map_coordinates(z, [(xy[..., 1] - corner[1]) * 2, (xy[..., 0] - corner[0]) * 2], order=1, mode="nearest")


def even_out(area, upper, ground):
    """The floors of all Underpasses, each row of THROUGH at once with the street outside: {row: (heights on a grid of half a metre, its corner, the street outside that lies on it: Levels.at asks for that)}. Beside the boulevard's walls the scan has heights somewhere between both streets.
    So only what it has in the middle of the roadway and more than FIRM from the walls holds, and from there the floor spreads out as evenly as a sheet of rubber, through below and to both sides. `upper`, the heights of the streets, get it as far as BEFORE."""
    out = {}
    decks = G.outer_towns.CARRIED
    for k, row in enumerate(G.outer_towns.THROUGH):
        all_ = [v for v in every() if isinstance(v, Underpass) and v.row == k]
        open_ = shapely.union_all([v.openings for v in all_])
        room = paved(row, walks_of(row)).buffer(2).buffer(-2).intersection(open_.buffer(BEFORE + FADE)).union(shapely.union_all([v.shape for v in all_])) if all_ else Polygon()
        if room.is_empty or not shapely.box(*area).intersects(room):
            continue
        x0, y0 = np.floor(np.array(room.bounds[:2])) - 4
        nx, ny = (np.ceil(np.array(room.bounds[2:]) + 4 - (x0, y0)) * 2).astype(int)
        y, x = np.mgrid[:ny, :nx]
        x, y = x0 + x * .5 + .25, y0 + y * .5 + .25
        col, line = ((x - area[0]) * 2).astype(int), ((area[3] - y) * 2).astype(int)
        known = (col >= 0) & (line >= 0) & (col < upper.shape[1]) & (line < upper.shape[0])              # a sheet may see only a part
        col, line = col.clip(0, upper.shape[1] - 1), line.clip(0, upper.shape[0] - 1)
        on = shapely.contains_xy(room.buffer(.5), x, y)
        away = shapely.distance(shapely.points(x, y), decks)
        held = on & known & (away > FIRM) & shapely.contains_xy(paved(row, -1.0), x, y)
        scan = ndimage.median_filter(ground[line, col], 5)
        if not held.any():
            out[k] = np.full(on.shape, np.median(scan[known])), (x0 + .25, y0 + .25), Polygon()
            continue
        number = np.where(on, np.cumsum(on).reshape(on.shape) - 1, -1)
        pairs = np.concatenate([np.stack([number[:, :-1].ravel(), number[:, 1:].ravel()]), np.stack([number[:-1].ravel(), number[1:].ravel()])], axis=1)
        pairs = pairs[:, (pairs >= 0).all(axis=0)]
        i, j = np.concatenate([pairs, pairs[::-1]], axis=1)
        m, fixed, given = on.sum(), held[on], scan[on]
        free = ~fixed[i]
        A = sparse.csr_matrix((np.concatenate([-np.ones(free.sum()), np.where(fixed, 1.0, np.bincount(i[free], minlength=m))]), (np.concatenate([i[free], np.arange(m)]), np.concatenate([j[free], np.arange(m)]))), shape=(m, m))
        z = np.full(on.shape, np.nan)
        z[on] = spsolve(A, np.where(fixed, given, 0.0))
        z = z[tuple(ndimage.distance_transform_edt(np.isnan(z), return_distances=False, return_indices=True))]
        z = ndimage.gaussian_filter(z, 1.5)
        out[k] = z, (x0 + .25, y0 + .25), room.intersection(open_.buffer(BEFORE)).difference(decks).buffer(.02)
        # Outside, and over to what lies around.
        points = shapely.points(x, y)
        weight = known * np.clip((BEFORE + FADE - shapely.distance(points, open_)) / FADE, 0, 1) * np.clip(1 - shapely.distance(points, room) / 1.5, 0, 1) * (away > 0)
        upper[line[known], col[known]] += (weight * (z - upper[line, col]))[known].astype(upper.dtype)
    return out


class Underpass:
    """Streets below another one. Its shape is what they need, with a sidewalk on both sides, of the ground between the outer faces of the walls: whatever part of its outline lies on these is an opening."""

    def __init__(self, number, deck):
        self.row, self.deck = number, deck
        row = G.outer_towns.THROUGH[number]
        room = lambda more: paved(row, more)
        shape = room(walks_of(row)).buffer(2).buffer(-2).intersection(deck)
        shape = max(shapely.get_parts(shape), key=lambda g: g.area) if not shape.is_empty else Polygon()
        shape = Polygon(shape.exterior, [h for h in shape.interiors if Polygon(h).area > 6]) if not shape.is_empty else shape
        self.shape = G.snap(shape.simplify(.02)) if not shape.is_empty else shape
        self.streets = [name for name, _, line in row if line.intersection(self.shape).length > .5]
        # As wide as outside (ground.roadside). What is left of the sidewalks between two roadways is none.
        road = room(0).buffer(4).buffer(-4).intersection(self.shape)
        walks = [g for g in shapely.get_parts(self.shape.difference(road)) if g.area > 5]
        self.road = G.only_areas(G.snap(self.shape.difference(shapely.union_all(walks))))
        self.openings = only_lines(self.shape.exterior.intersection(deck.exterior.buffer(.03)))

    def beside_openings(self, far, longer=0.0):
        """The ground up to `far` metres from the openings on both sides, and so much longer than they are."""
        out = []
        for g in shapely.get_parts(self.openings):
            if g.length > 1:
                p = shapely.get_coordinates(g.simplify(.05))
                ahead = lambda a, b: (b - a) / np.hypot(*(b - a)) * longer
                out.append(LineString(np.concatenate([[p[0] + ahead(p[1], p[0])], p[1:-1], [p[-1] + ahead(p[-2], p[-1])]])).buffer(far, cap_style="flat", join_style="mitre"))
        return shapely.union_all(out)

    @functools.cached_property
    def pieces(self):
        """Triangles in the plan (n, 3, 2), which share all their corners, with their kinds."""
        x0, y0, x1, y1 = self.shape.bounds
        walk = self.shape.difference(self.road)
        curb = walk.intersection(self.road.buffer(T.CURB_WIDTH, join_style="mitre", mitre_limit=2))
        gutter = self.road.intersection(walk.buffer(T.GUTTER_WIDTH, join_style="mitre", mitre_limit=2))
        grid = [LineString([(x, y0 - 1), (x, y1 + 1)]) for x in np.arange(np.floor(x0), x1 + CELL, CELL)] + [LineString([(x0 - 1, y), (x1 + 1, y)]) for y in np.arange(np.floor(y0), y1 + CELL, CELL)]
        net = shapely.union_all([g.boundary for g in (self.shape, self.road, curb, gutter)] + [g.intersection(self.shape) for g in grid], grid_size=G.SNAP)
        faces = np.array([f for f in shapely.ops.polygonize(net) if self.shape.buffer(.01).contains(f.representative_point())], dtype=object)
        inside = shapely.point_on_surface(faces)
        kind = np.full(len(faces), G.SIDEWALK)
        for g, k in ((self.road, G.STREET), (curb, G.CURB), (gutter, G.GUTTER)):
            kind[shapely.within(inside, g)] = k
        t, of = T.triangles(faces)
        return t, kind[of]

    def floor(self, levels):
        """(heights on a grid of half a metre, its corner), worked out by `even_out` with the street outside."""
        if self.row not in levels.below:
            raise RuntimeError("the sheet around %d, %d was last made before underpass %d: bake.py ground for it too, a margin of 160 m counts" % (levels.x0, levels.y1, self.row))
        return levels.below[self.row][:2]

    def height(self, levels, xy):
        return on_grid(*self.floor(levels), xy)

    def above(self, levels, xy):
        """The street or the slab on top. Asked a little inside it: beside its walls its height is that of the parapet or of the street below."""
        xy = np.asarray(xy, float)
        inner = self.deck.buffer(-2.5)
        q = shapely.get_coordinates(shapely.shortest_line(shapely.points(xy.reshape(-1, 2)), inner)).reshape(-1, 2, 2)[:, 1]
        return levels.at(np.full(len(q), T.UPPER), *q.T).reshape(xy.shape[:-1])

    def ceiling(self, levels, xy):
        """Right below the street on top, but no higher than HIGHEST: the slab of La Défense lies 9 m above its streets."""
        return np.minimum(self.above(levels, xy) - THICK, self.height(levels, xy) + HIGHEST)

    def triangles(self, levels, bake):
        t, kind = self.pieces
        lift = np.where(np.isin(kind, (G.STREET, G.GUTTER)), -T.STEP / 2, T.STEP / 2)
        t = np.dstack([t, self.height(levels, t) + lift[:, None]])
        return [(t[kind == k], k) for k in np.unique(kind)]

    def edges(self, line):
        """The sides of the triangles that lie on a line: (n, 2, 2), the passage on their left."""
        t, _ = self.pieces
        e = np.concatenate([t[:, [0, 1]], t[:, [1, 2]], t[:, [2, 0]]])
        return e[shapely.within(shapely.linestrings(e), line.buffer(.02))]

    def draw(self, levels, bake, put):
        stone = ((.60 / 3, .575 / 3, .53 / 3, 0.0), (bake.CONCRETE, bake.SURFACE))
        beam, dark = ((.62 / 3, .59 / 3, .54 / 3, 0.0), (bake.CONCRETE, bake.SURFACE)), ((.40 / 3, .36 / 3, .31 / 3, 0.0), (bake.CONCRETE, bake.SURFACE))
        shade = lambda xy: shapely.distance(shapely.points(xy), self.openings)
        half = T.STEP / 2
        for p, kind in self.triangles(levels, bake):
            put(p, np.tile((0, 0, 1.0), (len(p), 1)), bake.finish_of(kind), shade)
        # A lip below the edge of the street outside: where the wall bends, the two don't meet to the centimetre.
        e = self.edges(self.openings)
        d = e[:, 1] - e[:, 0]
        away = np.column_stack([d[:, 1], -d[:, 0]]) / np.hypot(*d.T)[:, None] * WANDERS
        lip = np.stack([e[:, 0], e[:, 1], e[:, 1] + away, e[:, 0] + away], axis=1)
        put(bake.quads(np.dstack([lip, self.height(levels, lip) - half - .015])), np.tile((0, 0, 1.0), (2 * len(e), 1)), bake.finish_of(G.STREET), shade)
        lip_edge = lip[:, [3, 2]]
        t = self.pieces[0]
        put(np.dstack([t, self.ceiling(levels, t)]), np.tile((0, 0, -1.0), (len(t), 1)), dark, shade)

        def upright(e, low, high, look, shade=shade, side=1, off=0.0):
            """Walls on these sides, which face the passage (side 1) or away from it, `off` metres in front of them."""
            if not len(e):
                return
            d = e[:, 1] - e[:, 0]
            n = np.column_stack([-d[:, 1], d[:, 0]]) / np.hypot(*d.T)[:, None] * side
            a, b = e[:, 0] + n * off, e[:, 1] + n * off
            q = np.stack([np.column_stack([a, low[:, 0]]), np.column_stack([b, low[:, 1]]), np.column_stack([b, high[:, 1]]), np.column_stack([a, high[:, 0]])], axis=1)
            put(bake.quads(q), np.repeat(np.column_stack([n, np.zeros(len(n))]), 2, axis=0), look, shade)
        # Below the lip, and the ends of the sidewalks: the street outside can lie a few centimetres lower.
        z = self.height(levels, lip_edge)
        upright(lip_edge, z - half - .3, z - half - .015, bake.finish_of(G.CURB), shade, -1)
        z = self.height(levels, e)
        upright(e, z - half - .02, z + np.where(shapely.contains_xy(self.road.buffer(.02), *e.mean(axis=1).T), -half, half)[:, None], bake.finish_of(G.CURB), shade, -1)
        # The front of what carries the street above, to both sides of the opening: the walls outside don't always reach it, and one looked below the city there.
        front = only_lines(self.deck.exterior.intersection(self.openings.buffer(FLANK)).difference(self.openings.buffer(.03)))
        for g in shapely.get_parts(front):
            p = shapely.get_coordinates(g.segmentize(1.0))
            f = np.stack([p[:-1], p[1:]], axis=1)
            d = f[:, 1] - f[:, 0]
            left = (f.mean(axis=1) + np.column_stack([-d[:, 1], d[:, 0]]) / np.hypot(*d.T)[:, None] * .1)
            f = np.where(shapely.contains_xy(self.deck, *left.T)[:, None, None], f, f[:, ::-1])
            d = f[:, 1] - f[:, 0]
            n = np.column_stack([-d[:, 1], d[:, 0]]) / np.hypot(*d.T)[:, None]
            # It begins right at the corner of the opening, or one looks past it there.
            near = shapely.distance(shapely.points(f), self.openings) < .1
            corner = shapely.get_coordinates(shapely.shortest_line(self.openings, shapely.points(f.reshape(-1, 2)))).reshape(-1, 2, 2)[:, 0].reshape(f.shape)
            f = np.where(near[:, :, None], corner, f + n[:, None] * SET_BACK)
            upright(f, self.height(levels, f) - 1, self.above(levels, f) - .1, stone, None, -1)
        # The curbs, seen from the roadway. Then the walls, from the floor to the ceiling.
        e = self.edges(self.road.boundary)
        e = e[~shapely.within(shapely.linestrings(e), self.shape.boundary.buffer(.03))]
        if len(e):
            middle, d = e.mean(axis=1), e[:, 1] - e[:, 0]
            e = e[shapely.contains_xy(self.road, *(middle + np.column_stack([-d[:, 1], d[:, 0]]) / np.hypot(*d.T)[:, None] * .05).T)]
            z = self.height(levels, e)
            upright(e, z - half, z + half, bake.finish_of(G.CURB))
        # Whatever side is no opening: cut off at the openings first, the last piece before each was missing, and one looked below the city there.
        e = self.edges(self.shape.boundary)
        e = e[~shapely.within(shapely.linestrings(e), self.openings.buffer(.04))]
        upright(e, self.height(levels, e) - .2, self.ceiling(levels, e), stone)
        # The beam over each opening: a little proud of the wall, with an underside and both ends.
        e = self.edges(self.openings)
        top = self.ceiling(levels, e)
        upright(e, top - .02, top + BEAM[0], beam, None, -1, BEAM[1])
        d = e[:, 1] - e[:, 0]
        n = -np.column_stack([-d[:, 1], d[:, 0]]) / np.hypot(*d.T)[:, None]
        for z, up in ((top - .02, -1.0), (top + BEAM[0], 1.0)):
            a, b = (np.column_stack([e[:, k] + n * o, z[:, k]]) for k, o in ((0, BEAM[1]), (1, BEAM[1])))
            c, f = (np.column_stack([e[:, k] - n * .1, z[:, k]]) for k in (1, 0))
            put(bake.quads(np.stack([a, b, c, f], axis=1)), np.tile((0, 0, up), (2 * len(e), 1)), beam, None)
        ends = collections.Counter(tuple(np.round(q, 2)) for q in e.reshape(-1, 2))
        for k, (at, way) in enumerate((q, s) for a, b in e for q, s in ((a, -1), (b, 1))):
            if ends[tuple(np.round(at, 2))] == 1:
                i = k // 2
                out, z = at + n[i] * BEAM[1], top[i, k % 2]
                put(bake.quads(np.array([[(*at, z - .02), (*out, z - .02), (*out, z + BEAM[0]), (*at, z + BEAM[0])]])), np.tile((*(d[i] / np.hypot(*d[i]) * way), 0), (2, 1)), beam, None)


@functools.cache
def every():
    return [Passage(*p) for p in G.UNDERPASSES] + [v for row in range(len(G.outer_towns.THROUGH)) for deck in shapely.get_parts(G.outer_towns.CARRIED) if (v := Underpass(row, deck)).shape.area > 20 and v.streets]


@functools.cache
def decks():
    """What lies over an Underpass: there neither lines nor parked cars of the street below belong on the ground."""
    return shapely.union_all([v.shape.buffer(.1) for v in every() if isinstance(v, Underpass)])


def over_openings():
    """Where the walls of a boulevard stand above the openings of an Underpass: in the plan they lie across the street."""
    return shapely.union_all([v.openings.buffer(1.0, cap_style="flat") for v in every() if isinstance(v, Underpass)])


def of(p):
    """The passages that a street of the register leads through."""
    return [v for v in every() if p["cleabs"] in v.streets]


def tarmac(shape, p):
    """What is roadway for a street (roads.widths): in a passage what lies between its curbs, and not the bridge above it."""
    for v in of(p):
        shape = shape.difference(v.deck).union(v.road.buffer(.05, join_style="mitre"))
    return shape


def roadways():
    return shapely.union_all([v.road for v in every()])


class Floor:
    """The height of the street in a passage, from the streets before both ends."""

    def __init__(self, passage, levels):
        self.p, self.v = passage, np.arange(0.0, passage.width + .5, 1.0).clip(0, passage.width)
        self.z = []
        for k, sign in ((0, -1), (1, 1)):
            q = passage.point(passage.end(k, self.v) + sign * OUTSIDE, self.v)
            z = levels.at(np.full(len(q), T.UPPER), *q.T)
            # Beside the walls the scan has bits of them: no sidewalk lies more than a hand's breadth off the roadway beside it.
            near, far = (passage.curb(c, (passage.first, passage.last)[k].mean()) for c in (0, 1))
            road = (self.v > near) & (self.v < far)
            self.z.append(np.clip(z, z[road].min() - .08, z[road].max() + .08))

    def at(self, u, v):
        """Between roadway and sidewalk, like the heights of terrain.py."""
        a, b = self.p.end(0, v), self.p.end(1, v)
        f = np.clip((u - a) / (b - a), 0, 1)
        return np.interp(v, self.v, self.z[0]) * (1 - f) + np.interp(v, self.v, self.z[1]) * f


def below(levels, xy, z, lift):
    """Puts the height of the street into z for the points that lie in a passage."""
    for v in every():
        here = shapely.contains_xy(v.shape.buffer(.3), *np.asarray(xy, float).T)
        if here.any():
            z[here] = v.height(levels, np.asarray(xy)[here]) + lift
    return z


def strips(v, floor):
    """The floor from the first wall to the second: [(quads (n, 4, 3), kind of ground)]."""
    rows, half = v.rows(), T.STEP / 2
    wall = lambda w: (lambda c: (v.end(0, c) + (v.end(1, c) - v.end(0, c)) * rows, c))(np.full(len(rows), w))
    inner = [v.line(rows, 0), v.line(rows, 1)]
    lanes = [(lambda s: (inner[0][0] + (inner[1][0] - inner[0][0]) * s, inner[0][1] + T.GUTTER_WIDTH + (inner[1][1] - inner[0][1] - 2 * T.GUTTER_WIDTH) * s))(s) for s in np.linspace(0, 1, 7)]
    on = lambda line, lift: np.column_stack([v.point(*line), floor.at(*line) + lift])
    return [(np.stack([a[:-1], a[1:], b[1:], b[:-1]], axis=1), kind) for a, b, kind in ((on(a, lift), on(b, lift), kind) for a, b, kind, lift in (
        (wall(0.0), v.line(rows, 0, -T.CURB_WIDTH), G.SIDEWALK, half), (v.line(rows, 0, -T.CURB_WIDTH), inner[0], G.CURB, half), (inner[0], lanes[0], G.GUTTER, -half),
        *((a, b, G.STREET, -half) for a, b in zip(lanes[:-1], lanes[1:])),
        (lanes[-1], inner[1], G.GUTTER, -half), (inner[1], v.line(rows, 1, T.CURB_WIDTH), G.CURB, half), (v.line(rows, 1, T.CURB_WIDTH), wall(v.width), G.SIDEWALK, half)))]


def ground(levels, area, bake):
    """The triangles of all floors, as bake.Tarmac wants them. Paint must lie on these: by the heights of Floor it sank into them."""
    all_ = [q for v in every() if v.shape.intersects(shapely.box(*area)) for q in v.triangles(levels, bake)]
    return dict(pos=np.concatenate([np.zeros((0, 3, 3)), *(q for q, _ in all_)]), kind=np.concatenate([np.zeros(0, int), *(np.full(len(q), kind) for q, kind in all_)]))


def light(base, levels, area):
    """The picture that the light works with (1 m per pixel) has the bank of the river below a bridge: something between deck and street, which put half a passage into the light of a tunnel."""
    x, y = np.meshgrid(area[0] + .5 + np.arange(base.shape[1]), area[3] - .5 - np.arange(base.shape[0]))
    for v in every():
        here = shapely.contains_xy(v.shape.buffer(BESIDE, join_style="mitre"), x, y)
        if here.any() and isinstance(v, Underpass):
            base[here] = v.height(levels, np.column_stack([x[here], y[here]]))
        elif here.any():
            u, w = v.place(np.column_stack([x[here], y[here]]))
            base[here] = Floor(v, levels).at(u, np.clip(w, 0, v.width))
    return base


def level_before(v, levels, pos, kinds, quads):
    """Right before an opening: a corner that took the height of the street on top, or the other way round, and what lies across the roadway (a curb, a strip of the river's quay).
    Returns the triangles and their kinds, the walls that close what opens between them and the rest, and which of the old walls stay."""
    quad, normal, kind = quads
    outside, half = v.beside_openings(*EDGE).difference(v.shape.buffer(-.04)), T.STEP / 2
    at = np.flatnonzero(shapely.contains_xy(outside, pos[:, :, 0], pos[:, :, 1]).any(axis=1))
    was, now, kinds = pos[at], pos[at].copy(), kinds.copy()
    here, floor = shapely.contains_xy(outside, was[:, :, 0], was[:, :, 1]), v.height(levels, was[:, :, :2])
    high = was[:, :, 2] > floor + 1
    one = high.sum(axis=1)[:, None]
    now[:, :, 2] = np.where(here & high & (one == 1), floor, now[:, :, 2])
    top = np.where(high, was[:, :, 2], -np.inf).max(axis=1)[:, None]
    now[:, :, 2] = np.where(here & ~high & (one == 2), top, now[:, :, 2])
    # Nothing but roadway where the cars come out.
    road = shapely.union_all([paved(G.outer_towns.THROUGH[v.row], -.3).intersection(v.beside_openings(ACROSS)).difference(v.shape)])
    middle = now.mean(axis=1)
    flat = shapely.contains_xy(road.buffer(.05), middle[:, 0], middle[:, 1]) & (now[:, :, 2] < floor + 1).all(axis=1) & ~np.isin(kinds[at], (G.STREET, G.WALL))
    flat |= (kinds[at] == G.QUAY) & here.any(axis=1) & (now[:, :, 2] < floor + 1).all(axis=1)
    now[flat, :, 2] = floor[flat] - half
    kinds[at[flat]] = G.STREET
    pos = pos.copy()
    pos[at] = now
    # What stands between two pieces there: as high as they differ now, and nothing where they are level. Curbs stood where they no longer are, and were missing where one piece had moved.
    near = np.flatnonzero(shapely.contains_xy(outside.buffer(1), pos[:, :, 0], pos[:, :, 1]).any(axis=1))
    sides = np.concatenate([pos[near][:, [k, (k + 1) % 3]] for k in range(3)])
    place = lambda e: [tuple(sorted(map(tuple, np.round(q[:, :2], 2).tolist()))) for q in e]
    pairs = collections.defaultdict(list)
    for q, e in zip(place(sides), sides):
        pairs[q].append(e if tuple(np.round(e[0, :2], 2)) == q[0] else e[::-1])
    touched = set(place(np.concatenate([now[(abs(now - was)[:, :, 2] > .004).any(axis=1)][:, [k, (k + 1) % 3]] for k in range(3)])))
    feet = place(quad[:, :2])
    stay = np.array([not (q in touched and len(pairs[q]) == 2 and np.ptp(z) < .5) for q, z in zip(feet, quad[:, :, 2])], bool)
    there = {q for q, keep in zip(feet, stay) if keep}
    # Walls beside the ramp whose foot took the height of the street on top: one looked below the city under them.
    feet_at = collections.defaultdict(list)
    for q, e in zip(feet, quad):
        e = e[np.lexsort((e[:, 2], e[:, 1], e[:, 0]))] if q in pairs else None
        if e is not None and tuple(np.round(e[0, :2], 2)) != tuple(np.round(e[2, :2], 2)):
            feet_at[q].append((e[0, 2], e[2, 2]))
    gate = paved(G.outer_towns.THROUGH[v.row], .1).buffer(2).buffer(-2).intersection(v.beside_openings(ACROSS).union(v.shape))
    free = lambda q: LineString(q).intersection(gate).length < min(.05, .3 * LineString(q).length)
    wall = []
    for q in there & set(pairs):
        if len(pairs[q]) == 2 and feet_at[q] and free(q):
            e, f = pairs[q]
            low, foot = np.minimum(e[:, 2], f[:, 2]), np.min(feet_at[q], axis=0)
            if (foot - low).max() > .05 and abs(low - v.height(levels, np.array(q))).max() < 1:
                wall.append([(*q[0], low[0]), (*q[1], low[1]), (*q[1], max(foot[1], low[1])), (*q[0], max(foot[0], low[0]))])
    for q in touched - there:
        if len(pairs[q]) == 2:
            e, f = pairs[q]
            low, top = np.minimum(e[:, 2], f[:, 2]), np.maximum(e[:, 2], f[:, 2])
            if (top - low).max() > .004 and ((top - low).max() < .5 or free(q)):
                wall.append([(*e[0, :2], low[0]), (*e[1, :2], low[1]), (*e[1, :2], top[1]), (*e[0, :2], top[0])])
    wall = np.reshape(wall, (-1, 4, 3)).astype(float)
    d = wall[:, 1, :2] - wall[:, 0, :2]
    n = np.column_stack([-d[:, 1], d[:, 0], np.zeros(len(d))]) / np.maximum(np.hypot(*d.T), 1e-6)[:, None]
    what = np.where(np.ptp(wall[:, :, 2], axis=1) < .3, G.CURB, G.WALL) if len(wall) else np.zeros(0, int)
    return pos, kinds, (np.concatenate([wall, wall[:, [1, 0, 3, 2]]]), np.concatenate([n, -n]).astype(normal.dtype), np.tile(what, 2).astype(kind.dtype)), stay


def cut(t, area, levels):
    """Opens the walls below the deck at both ends."""
    import ring
    quad, normal, kind = t["quad"], t["quad_normal"], t["quad_kind"]
    for v in every():
        if not v.shape.intersects(shapely.box(*area)):
            continue
        if isinstance(v, Underpass):
            quad, normal, kind = ring.opened_up(quad, normal, kind, v.beside_openings(WANDERS), lambda x, y: (np.full(len(x), -1e3), v.ceiling(levels, np.column_stack([x, y]))))
            # The corners of the boulevard's own walls, on their inner side: their feet took the height of the street below and hung down into it.
            over = v.shape.buffer(-.15)
            quad, normal, kind = ring.opened_up(quad, normal, kind, over, lambda x, y: (np.full(len(x), -1e3), v.ceiling(levels, np.column_stack([x, y]))))
            pos = t["pos"].copy()
            within = shapely.contains_xy(over, pos[:, :, 0], pos[:, :, 1]) | shapely.contains_xy(over, pos[:, :, 0].mean(axis=1), pos[:, :, 1].mean(axis=1))[:, None]
            at = np.flatnonzero(within.any(axis=1))
            high = v.above(levels, pos[at, :, :2])
            # A piece of the street outside that reaches in a little stays where it is.
            reach = (~shapely.contains_xy(v.shape.buffer(.03), pos[at, :, 0], pos[at, :, 1]) & (pos[at, :, 2] < v.height(levels, pos[at, :, :2]) + 1)).any(axis=1)
            low = within[at] & (pos[at, :, 2] < high - THICK) & ~(reach | (t["kind"][at] == G.QUAY))[:, None]
            pos[at, :, 2] = np.where(low, high, pos[at, :, 2])
            pos, kinds, more, low = level_before(v, levels, pos, t["kind"], (quad, normal, kind))
            quad, normal, kind = (np.concatenate([a[low], b]) for a, b in zip((quad, normal, kind), more))
            t = {**t, "pos": pos, "kind": kinds}
            continue
        for k in (0, 1):
            a, b = (v.point(v.end(k, w), w) for w in (.01, v.width - .01))
            quad, normal, kind = ring.opened_up(quad, normal, kind, LineString([a, b]).buffer(.4, cap_style="flat"), lambda x, y: (np.full(len(x), -1e3), np.full(len(x), v.ceiling)))
    return {**t, "quad": quad, "quad_normal": normal, "quad_kind": kind}


def build(r, levels, bake, out):
    """The floor, the walls and the ceiling, and what stands around both openings."""
    from crossings import top_of
    stone, pale = ((.60 / 3, .575 / 3, .53 / 3, 0.0), (bake.LIMESTONE, bake.SURFACE)), ((.66 / 3, .64 / 3, .60 / 3, 0.0), (bake.LIMESTONE, bake.SURFACE))
    concrete, dark = ((.62 / 3, .59 / 3, .54 / 3, 0.0), (bake.CONCRETE, bake.SURFACE)), ((.40 / 3, .36 / 3, .31 / 3, 0.0), (bake.CONCRETE, bake.SURFACE))

    def put(q, facing, look, inside=None):
        """Quads (n, 4, 3), turned so that one bumps into them from the side they face."""
        p = bake.quads(np.asarray(q, float).reshape(-1, 4, 3))

        def away(xy):
            u, w = inside.place(xy)
            return np.minimum(u - inside.end(0, w), inside.end(1, w) - u).clip(0)
        faces(p, np.tile(np.asarray(facing, float), (len(p), 1)), look, away if inside is not None else None)

    def faces(p, facing, look, shade=None):
        """Triangles, turned towards `facing`, one direction each. shade: how far in a place lies."""
        color, finish = look
        color = np.tile(np.asarray(color, float), (len(p), 1))
        if shade is not None:
            away = shade(p[..., :2].mean(axis=1))
            color[:, :3] *= (DIM + (1 - DIM) * np.exp(-away / REACH))[:, None]
        n = np.cross(p[:, 1] - p[:, 0], p[:, 2] - p[:, 0])
        size = np.linalg.norm(n, axis=1)
        some = size > 1e-7
        p, n, color = p[some], n[some] / size[some][:, None], color[some]
        back = (n * facing[some]).sum(axis=1) < 0
        n[back] *= -1
        p[~back] = p[~back][:, ::-1]                                              # clockwise from outside
        p, n = bake.to_game(p), np.column_stack([n[:, 0], n[:, 2], -n[:, 1]])
        out.add(p, np.repeat(n[:, None], 3, axis=1), color, finish, bake.chunk_of(p.mean(axis=1)[:, [0, 2]]))

    for v in every():
        if not v.shape.intersects(shapely.box(*r["area"])):
            continue
        if isinstance(v, Underpass):
            v.draw(levels, bake, faces)
            continue
        floor, rows = Floor(v, levels), v.rows()
        half = T.STEP / 2
        wall = lambda w: (lambda c: (v.end(0, c) + (v.end(1, c) - v.end(0, c)) * rows, c))(np.full(len(rows), w))
        on = lambda line, lift: np.column_stack([v.point(*line), floor.at(*line) + lift])
        between = lambda a, b: np.stack([a[:-1], a[1:], b[1:], b[:-1]], axis=1)
        for q, kind in strips(v, floor):
            put(q, (0, 0, 1), bake.finish_of(kind), v)
        over = np.append(v.across, 0)                             # from the first wall to the second
        for line, way in ((v.line(rows, 0), over), (v.line(rows, 1), -over)):
            put(between(on(line, -half), on(line, half)), way, bake.finish_of(G.CURB), v)
        # The walls, with a plinth of concrete and a ledge below the ceiling.
        level = lambda line, z: np.column_stack([v.point(*line), np.full(len(rows), z)])
        for w, way in ((0.0, 1), (v.width, -1)):
            line = lambda proud: wall(w + way * proud)
            foot, top = on(line(0), half - .1), v.ceiling - LEDGE[0]
            put(between(foot, level(line(0), v.ceiling)), over * way, stone, v)
            put(between(on(line(PLINTH[1]), half - .1), on(line(PLINTH[1]), half + PLINTH[0])), over * way, concrete, v)
            put(between(on(line(PLINTH[1]), half + PLINTH[0]), on(line(0), half + PLINTH[0])), (0, 0, 1), concrete, v)
            put(between(level(line(LEDGE[1]), top), level(line(LEDGE[1]), v.ceiling)), over * way, concrete, v)
            put(between(level(line(LEDGE[1]), top), level(line(0), top)), (0, 0, -1), concrete, v)
        for a, b in ((0, .25), (.25, .5), (.5, .75), (.75, 1)):
            put(between(level(wall(v.width * a), v.ceiling), level(wall(v.width * b), v.ceiling)), (0, 0, -1), dark, v)
        # Outside: the beam that carries the edge of the deck, between two piers.
        for k, sign in ((0, -1), (1, 1)):
            out_ = np.append(v.along * sign, 0)
            edge = lambda w, proud: v.point(v.end(k, w) + sign * proud, w)
            high = [top_of(levels, edge(w, -.5)) - SOFFIT for w in (0, v.width)]
            spot = lambda w, proud, z: (*edge(w, proud), z)
            cap = lambda w: float(np.interp(w, (0, v.width), high))
            put([[spot(0, .09, v.ceiling), spot(v.width, .09, v.ceiling), spot(v.width, .09, high[1]), spot(0, .09, high[0])]], out_, concrete)
            put([[spot(0, .09, v.ceiling), spot(v.width, .09, v.ceiling), spot(v.width, -.05, v.ceiling), spot(0, -.05, v.ceiling)]], (0, 0, -1), concrete)
            for w0, w1 in ((-PIER, 0.0), (v.width, v.width + PIER)):
                ground = [levels.at(np.full(1, l), *np.reshape(edge(w, .7), (2, 1)))[0] for w in (w0 + .2, w1 - .2) for l in (T.UPPER, T.LOW)]
                base = max(min(ground), floor.z[k].min() - 6) - .4
                top = [cap(w0) + .02, cap(w1) + .02]
                put([[spot(w0, PROUD, base), spot(w1, PROUD, base), spot(w1, PROUD, top[1]), spot(w0, PROUD, top[0])]], out_, pale)
                put([[spot(w0, PROUD, top[0]), spot(w1, PROUD, top[1]), spot(w1, 0, top[1]), spot(w0, 0, top[0])]], (0, 0, 1), pale)
                for w, z, way in ((w0, top[0], -over), (w1, top[1], over)):
                    put([[spot(w, 0, base), spot(w, PROUD, base), spot(w, PROUD, z), spot(w, 0, z)]], way, pale)
