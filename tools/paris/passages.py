"""Streets that lead through the end of a bridge: the Quai de la Gare becomes the Quai d'Ivry below the Pont National, between two walls of limestone and under a flat ceiling.

The deck is the ground there (City.ground_height), and the street lies some 7 m below it, open at both ends. G.UNDER is for the quays between an abutment and the river, with
an arch of the bridge above them; here the bridge has nothing but ground, and the passage is cut into it.

- `G.UNDERPASSES` says where the walls are and the curbs, and how high the ceiling. Its streets are in G.under(), so that nobody takes the heights of their lanes from the deck.
- roads.py measures the width of a street in there between these curbs (`tarmac`), and paints its lines apart from those of the bridge (`low_lines`).
- At the export `cut` opens the walls at both ends, and `build` draws the rest. The ground there gets the height of the street just outside (`Floor`), and so does the picture that the light works with (`light`).
"""
import functools

import numpy as np
import shapely
from shapely.geometry import LineString, Polygon

import ground as G
import terrain as T

OUTSIDE = .25                   # m before the ends, where the height of the street is measured
STEP = 1.0                      # m between two rows of the floor and the walls
DIM, REACH = .62, 6.0           # how much daylight is left deep inside, and within how many metres of an end it fades
BESIDE = 2.0                    # m around a passage where the light knows the street in it instead of the ground above
PIER, PROUD = 1.7, .3           # the stones on both sides of an opening: how wide, and how far they stand out
PLINTH, LEDGE = (.9, .05), (.45, .12)           # the foot of the walls, and the ledge that carries the ceiling: height and depth
SOFFIT = .35                    # the bridge's own cornice begins that far below its top (crossings.py)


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


@functools.cache
def every():
    return [Passage(*p) for p in G.UNDERPASSES]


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
            z[here] = Floor(v, levels).at(*v.place(np.asarray(xy)[here])) + lift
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
    all_ = [(bake.quads(q), kind) for v in every() if v.shape.intersects(shapely.box(*area)) for q, kind in strips(v, Floor(v, levels))]
    return dict(pos=np.concatenate([np.zeros((0, 3, 3)), *(q for q, _ in all_)]), kind=np.concatenate([np.zeros(0, int), *(np.full(len(q), kind) for q, kind in all_)]))


def light(base, levels, area):
    """The picture that the light works with (1 m per pixel) has the bank of the river below a bridge: something between deck and street, which put half a passage into the light of a tunnel."""
    x, y = np.meshgrid(area[0] + .5 + np.arange(base.shape[1]), area[3] - .5 - np.arange(base.shape[0]))
    for v in every():
        here = shapely.contains_xy(v.shape.buffer(BESIDE, join_style="mitre"), x, y)
        if here.any():
            u, w = v.place(np.column_stack([x[here], y[here]]))
            base[here] = Floor(v, levels).at(u, np.clip(w, 0, v.width))
    return base


def cut(t, area):
    """Opens the walls below the deck at both ends."""
    import ring
    quad, normal, kind = t["quad"], t["quad_normal"], t["quad_kind"]
    for v in every():
        if not v.shape.intersects(shapely.box(*area)):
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
        q = np.asarray(q, float).reshape(-1, 4, 3)
        p = bake.quads(q)
        color, finish = look
        color = np.tile(np.asarray(color, float), (len(p), 1))
        if inside is not None:
            u, w = inside.place(p[..., :2].mean(axis=1))
            away = np.minimum(u - inside.end(0, w), inside.end(1, w) - u).clip(0)
            color[:, :3] *= (DIM + (1 - DIM) * np.exp(-away / REACH))[:, None]
        n = np.cross(p[:, 1] - p[:, 0], p[:, 2] - p[:, 0])
        size = np.linalg.norm(n, axis=1)
        some = size > 1e-7
        p, n, color = p[some], n[some] / size[some][:, None], color[some]
        back = n @ np.asarray(facing, float) < 0
        n[back] *= -1
        p[~back] = p[~back][:, ::-1]                                              # clockwise from outside
        p, n = bake.to_game(p), np.column_stack([n[:, 0], n[:, 2], -n[:, 1]])
        out.add(p, np.repeat(n[:, None], 3, axis=1), color, finish, bake.chunk_of(p.mean(axis=1)[:, [0, 2]]))

    for v in every():
        if not v.shape.intersects(shapely.box(*r["area"])):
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
