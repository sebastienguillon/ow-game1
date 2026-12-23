"""Notre-Dame as it stood in 1984, with its lead roof and its spire, for bake.py.

Drawn here from its known proportions, on the ground plan of the survey. Local coordinates (m): u from the
west front towards the choir, v to the north, w up from the square.
"""
import numpy as np
import shapely
from shapely.geometry import LineString, Point, Polygon, box
from shapely.geometry.polygon import orient

ORIGIN = np.array([652238.21, 6861666.59])     # middle of the west front (Lambert 93)
AXIS = np.array([0.88921, -0.45750])
GROUND = 34.8                                   # level of the square (m above the sea)
STONE, LEAD, GLASS, WOOD, IRON, DARK = range(6)
UP = np.array([0.0, 0, 1])
PARTS = ("west", "nave", "transept", "choir", "spire")


class Frame:
    """A drawing board that stands somewhere: x to the right, y up, z out of it."""

    def __init__(self, o, n):
        self.o, self.n = np.array(o, float), np.array(n, float)
        self.r = np.cross(UP, self.n)

    def at(self, xy, z):
        xy = np.asarray(xy, float)
        return self.o + xy[..., :1] * self.r + xy[..., 1:2] * UP + np.asarray(z, float)[..., None] * self.n

    def moved(self, x=0.0, y=0.0, z=0.0):
        return Frame(self.at([x, y], z), self.n)

    def cut(self, x):
        """The board across this one, at x: its own x runs along our z."""
        f = Frame(self.at([x, 0], 0.0), self.r)
        f.r = self.n.copy()
        return f


class Model:
    def __init__(self):
        self.p, self.n, self.f, self.k = [], [], [], []
        self.part = 0

    def add(self, p, n, finish):
        p, n = np.asarray(p, float), np.asarray(n, float)
        if n.ndim == 2:
            n = np.repeat(n[:, None], 3, axis=1)
        self.p.append(p)
        self.n.append(n)
        self.f.append(np.full(len(p), finish))
        self.k.append(np.full(len(p), self.part))

    def quads(self, q, n, finish):
        q, n = np.asarray(q, float), np.asarray(n, float)
        if n.ndim == 2:
            n = np.repeat(n[:, None], 4, axis=1)
        self.add(np.concatenate([q[:, [0, 1, 2]], q[:, [0, 2, 3]]]), np.concatenate([n[:, [0, 1, 2]], n[:, [0, 2, 3]]]), finish)

    def relief(self, F, shape, z0, z1, finish=STONE, front=True, back=False, sides=True):
        """A flat shape, standing out of the board from z0 to z1."""
        for g in shapely.get_parts(shape):
            if g.geom_type != "Polygon" or g.area < 1e-4:
                continue
            g = orient(g, 1.0)
            t = shapely.get_parts(shapely.constrained_delaunay_triangles(g))
            t = shapely.get_coordinates(t).reshape(-1, 4, 2)[:, :3]
            if front:
                self.add(F.at(t, np.full(t.shape[:2], z1)), np.tile(F.n, (len(t), 1)), finish)
            if back:
                self.add(F.at(t, np.full(t.shape[:2], z0)), np.tile(-F.n, (len(t), 1)), finish)
            if sides:
                for ring in (g.exterior, *g.interiors):
                    c = np.array(ring.coords)
                    a, b = c[:-1], c[1:]
                    d = b - a
                    l = np.hypot(*d.T)
                    ok = l > 1e-5
                    a, b, d = a[ok], b[ok], d[ok] / l[ok][:, None]
                    n = d[:, 1:2] * F.r - d[:, :1] * UP
                    lo, hi = np.full(len(a), z0), np.full(len(a), z1)
                    self.quads(np.stack([F.at(a, lo), F.at(b, lo), F.at(b, hi), F.at(a, hi)], axis=1), n, finish)

    def block(self, F, x0, x1, y0, y1, z0, z1, finish=STONE):
        self.relief(F, box(x0, y0, x1, y1), z0, z1, finish)

    def ledge(self, F, x0, x1, y, high, z0, out, finish=STONE):
        """A moulding: slopes back under a flat top."""
        self.strip(F, x0, x1, [(z0, y), (z0 + out * 0.45, y + high * 0.25), (z0 + out, y + high * 0.7), (z0 + out, y + high), (z0 - 0.3, y + high * 1.15)], finish)

    def strip(self, F, x0, x1, profile, finish=STONE, ends=True):
        """A profile [(z, y)...] going up, pulled from x0 to x1."""
        q = np.array(profile, float)
        a, b = q[:-1], q[1:]
        d = (b - a) / np.hypot(*(b - a).T)[:, None]
        n = d[:, 1:2] * F.n - d[:, :1] * UP
        put = lambda x, s: F.at(np.column_stack([np.full(len(s), x), s[:, 1]]), s[:, 0])
        self.quads(np.stack([put(x0, a), put(x1, a), put(x1, b), put(x0, b)], axis=1), n, finish)
        if ends and len(q) > 2:
            for x, way in ((x0, -1), (x1, 1)):
                c = put(x, q)
                self.add(np.stack([np.repeat(c[:1], len(c) - 2, axis=0), c[1:-1], c[2:]], axis=1), np.tile(F.r * way, (len(c) - 2, 1)), finish)

    def lathe(self, at, profile, sides=8, finish=STONE, flat=False, turn=0.0, wide=(1.0, 1.0), along=None):
        """A turned shape around the vertical through `at`; profile: [(radius, height)...] going up."""
        pr = np.array(profile, float)
        a = turn + np.arange(sides + 1) * 2 * np.pi / sides
        e, g = (np.array([1.0, 0, 0]), np.array([0, 1.0, 0])) if along is None else (np.cross(UP, along), np.asarray(along, float))
        ring = np.cos(a)[:, None] * e * wide[0] + np.sin(a)[:, None] * g * wide[1]
        out = np.cos(a)[:, None] * e / wide[0] + np.sin(a)[:, None] * g / wide[1]
        out /= np.linalg.norm(out, axis=1)[:, None]
        p = np.asarray(at, float) + pr[:, None, :1] * ring[None] + pr[:, None, 1:2] * UP
        d = np.diff(pr, axis=0)
        l = np.maximum(np.hypot(*d.T), 1e-9)
        slope = np.column_stack([d[:, 1] / l, -d[:, 0] / l])               # outwards, up
        q = np.stack([p[:-1, :-1], p[:-1, 1:], p[1:, 1:], p[1:, :-1]], axis=2)
        if flat:
            m = out[:-1] + out[1:]
            m /= np.linalg.norm(m, axis=1)[:, None]
            n = np.repeat((slope[:, None, :1] * m[None] + slope[:, None, 1:2] * UP)[:, :, None], 4, axis=2)
        else:
            s = np.vstack([slope[:1], (slope[:-1] + slope[1:]) / 2, slope[-1:]])
            v = s[:, None, :1] * out[None] + s[:, None, 1:2] * UP
            v /= np.maximum(np.linalg.norm(v, axis=2, keepdims=True), 1e-6)
            n = np.stack([v[:-1, :-1], v[:-1, 1:], v[1:, 1:], v[1:, :-1]], axis=2)
        q, n = q.reshape(-1, 4, 3), n.reshape(-1, 4, 3)
        tri = np.concatenate([q[:, [0, 1, 2]], q[:, [0, 2, 3]]])
        tn = np.concatenate([n[:, [0, 1, 2]], n[:, [0, 2, 3]]])
        ok = np.linalg.norm(np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0]), axis=1) > 1e-7
        self.add(tri[ok], tn[ok], finish)

    def buds(self, at, size, finish=STONE):
        """Small carved things, too small to tell apart: leaves, animals, angels."""
        at = np.atleast_2d(at)
        s = np.broadcast_to(np.asarray(size, float), (len(at), 3))
        c = np.array([[1, 0, 0], [0, 1, 0], [-1, 0, 0], [0, -1, 0], [0, 0, 1], [0, 0, -1]], float)
        f = np.array([[0, 1, 4], [1, 2, 4], [2, 3, 4], [3, 0, 4], [1, 0, 5], [2, 1, 5], [3, 2, 5], [0, 3, 5]])
        p = at[:, None, None] + c[f][None] * s[:, None, None]
        n = c[f].mean(axis=1)[None] / s[:, None]
        n /= np.linalg.norm(n, axis=2, keepdims=True)
        self.add(p.reshape(-1, 3, 3), n.reshape(-1, 3), finish)

    def buds_along(self, a, b, step, size, finish=STONE):
        a, b = np.asarray(a, float), np.asarray(b, float)
        n = max(int(np.linalg.norm(b - a) / step), 1)
        self.buds(a + (b - a) * ((np.arange(n) + 0.5) / n)[:, None], size, finish)

    def saint(self, F, x, y, z, high, luck=0, crown=False):
        """A standing figure in a long robe, to be seen from close by."""
        #        height, width, depth, folds
        rings = np.array([(0, .135, .115, .16), (.03, .15, .125, .20), (.25, .125, .105, .18), (.42, .115, .095, .12), (.56, .105, .085, .05), (.68, .125, .085, .03),
            (.775, .135, .07, 0), (.815, .06, .05, 0), (.84, .042, .042, 0), (.87, .052, .055, 0), (.915, .057, .062, 0), (.955, .056, .058, 0)])
        if crown:
            rings = np.vstack([rings, [(.957, .068, .070, 0), (1.0, .074, .076, .12), (.985, .02, .02, 0)]])
        else:
            rings = np.vstack([rings, [(.985, .035, .036, 0), (1.0, .004, .004, 0)]])
        a = np.arange(13) * np.pi / 6
        fold = 1 + rings[:, 3:] * np.cos(a * (4 + luck % 2) + luck + rings[:, :1] * 3)
        lean = .012 * np.sin(rings[:, :1] * 4 + luck)
        px, pz = (rings[:, 1:2] * np.cos(a) * fold + lean) * high, rings[:, 2:3] * np.sin(a) * fold * high
        P = F.at(np.stack([x + px, np.broadcast_to(y + rings[:, :1] * high, px.shape)], axis=-1), z + pz)
        du = np.roll(P[:, :-1], -1, axis=1) - np.roll(P[:, :-1], 1, axis=1)
        dv = np.gradient(P[:, :-1], axis=0)
        n = np.cross(du, dv)
        n /= np.maximum(np.linalg.norm(n, axis=2, keepdims=True), 1e-9)
        n = np.concatenate([n, n[:, :1]], axis=1)
        middle = P[:, :-1].mean(axis=1, keepdims=True)
        if ((P - middle) * n).sum() < 0:
            n = -n
        put = lambda A: np.stack([A[:-1, :-1], A[:-1, 1:], A[1:, 1:], A[1:, :-1]], axis=2).reshape(-1, 4, 3)
        self.quads(put(P), put(n), STONE)
        # Arms in front of the body, a book or a sceptre in the hands, a beard.
        at = lambda ax, ay, az: F.at([x + ax * high, y + ay * high], z + az * high)
        for e in (-1, 1):
            self.buds(at(e * .118, .66, .02), np.array([.034, .034, .10]) * high)
            self.buds(at(e * .065, .575, .085), np.array([.035, .035, .028]) * high * 1.4)
        if crown or luck % 3 == 0:
            self.lathe(at(.10, .42, .12), np.array([(.011, 0), (.011, .42), (.028, .45), (.004, .50)]) * high, 5)
        else:
            self.block(F, x - .045 * high, x + .045 * high, y + .55 * high, y + .67 * high, z + .07 * high, z + .125 * high)
        self.buds(at(0, .855, .045), np.array([.036, .036, .05]) * high)

    def statue(self, F, x, y, z, high, finish=STONE):
        pr = np.array([(.17, 0), (.15, .10), (.125, .42), (.15, .62), (.17, .73), (.07, .81), (.08, .87), (.082, .93), (.05, .985), (0, 1)]) * high
        self.lathe(F.at([x, y], z), pr, 7, finish, wide=(1.0, 0.75), along=F.n)

    def pinnacle(self, at, wide, high, finish=STONE, body=0.4, turn=np.pi / 4):
        """A small square tower with a spire on it and leaves along its edges."""
        r = wide / np.sqrt(2)
        self.lathe(at, [(r, 0), (r, high * body), (r * 1.25, high * body + 0.12), (r * 1.25, high * body + 0.3), (r * 0.8, high * body + 0.35), (0.03, high)], 4, finish, True, turn)
        at = np.asarray(at, float)
        for a in turn + np.arange(4) * np.pi / 2:
            d = np.array([np.cos(a), np.sin(a), 0])
            self.buds_along(at + d * r * 0.85 + UP * (high * body + 0.5), at + d * 0.08 + UP * high * 0.95, max(high * 0.09, 0.45), wide * 0.13, finish)
        self.buds(at + UP * high, wide * 0.2, finish)

    def rail(self, F, x0, x1, y, high=1.15, z=0.0, thick=0.2, step=0.75):
        """A balustrade of small pointed arches."""
        n = max(int((x1 - x0) / step), 1)
        s = (x1 - x0) / n
        holes = [pointed(s * 0.62, high * 0.42, high * 0.68, x0 + (i + 0.5) * s, y + high * 0.12, 2) for i in range(n)]
        self.relief(F, box(x0, y, x1, y + high).difference(shapely.union_all(holes)), z - thick, z, back=True)
        self.block(F, x0, x1, y + high, y + high + 0.12, z - thick - 0.05, z + 0.05)


def pointed(w, spring, high, x=0.0, y=0.0, n=6):
    """A pointed arch, `high` in all, straight up to `spring`."""
    rise = high - spring
    R = w / 4 + rise * rise / w
    end = np.arctan2(rise, R - w / 2)
    a = np.linspace(0, end, n + 1)
    right = np.column_stack([w / 2 - R + R * np.cos(a), spring + R * np.sin(a)])
    right[-1] = (0, high)
    pts = np.vstack([[(-w / 2, 0), (w / 2, 0)], right, (right * [-1, 1])[::-1][1:]])
    return Polygon(pts + [x, y]).buffer(0)


def disc(x, y, r, n=4):
    return Point(x, y).buffer(r, quad_segs=n)


def petal(a, r0, r1, w0, w1, x, y, n=2):
    d = np.array([np.cos(a), np.sin(a)])
    return shapely.union(Point(d * r0 + [x, y]).buffer(w0 / 2, quad_segs=n), Point(d * r1 + [x, y]).buffer(w1 / 2, quad_segs=n)).convex_hull


def lights(w, spring, high, x, y, count=2, bar=0.16):
    """The glass between the bars of a window: `count` lancets with roses above."""
    whole = pointed(w, spring, high, x, y, 7).buffer(-bar)
    each = (w - bar * (count + 1)) / count
    top = spring * (0.90 if count == 2 else 0.86)
    out = [pointed(each, top - each * 0.35, top + each * 0.45, x + (i - (count - 1) / 2) * (each + bar), y + bar, 3) for i in range(count)]
    low = y + top + each * 0.45
    if count == 2:
        r = min(w * 0.25, (high + y - low) * 0.42)
        out.append(disc(x, low + r * 0.95, r))
    else:
        r = w * 0.17
        out += [disc(x - w * 0.19, low + r * 0.55, r * 0.95, 3), disc(x + w * 0.19, low + r * 0.55, r * 0.95, 3), disc(x, low + r * 2.25, r, 3)]
    return shapely.intersection(shapely.union_all(out), whole)


def rose(x, y, r, n=12):
    """The glass of a rose window: two rounds of petals around an eye."""
    out = [disc(x, y, r * 0.12)]
    out += [petal(a, r * .23, r * .47, r * .05, r * .17, x, y) for a in np.arange(n) * 2 * np.pi / n]
    out += [petal(a, r * .60, r * .80, r * .08, r * .155, x, y) for a in (np.arange(2 * n) + .5) * np.pi / n]
    out += [disc(*(np.array([x, y]) + r * .925 * np.array([np.cos(a), np.sin(a)])), r * .045, 2) for a in np.arange(2 * n) * np.pi / n]
    return shapely.union_all(out)


def window(m, F, z, w, spring, high, x, y, count=2, deep=0.55, frame=0.28):
    """What fills a hole of a wall: bars of stone, glass, and a moulding around it. Returns the hole."""
    hole = pointed(w, spring, high, x, y, 7)
    m.relief(F, hole.difference(lights(w, spring, high, x, y, count)), z - deep, z - deep + 0.18)
    m.relief(F, hole, z - deep, z - deep + 0.02, GLASS, sides=False)
    ring = hole.buffer(frame, join_style="mitre").difference(hole).intersection(box(x - w, y + spring * 0.55, x + w, y + high + 2))
    m.relief(F, ring, z, z + 0.16)
    return hole


def wall(m, F, z, shape, holes, deep=0.55, finish=STONE):
    """A wall with holes and their reveals."""
    m.relief(F, shape.difference(shapely.union_all(holes)) if holes else shape, z - deep, z, finish)


def gable(m, F, x, y, half, high, z, thick=0.35, eye=0.0, leaves=0.55, line=0.0):
    """A pointed gable with leaves on its slopes. line: only its two slopes, that wide."""
    t = Polygon([(x - half, y), (x + half, y), (x, y + high)])
    if line:
        t = t.difference(Polygon([(x - half + line, y - 1), (x + half - line, y - 1), (x + half - line, y), (x, y + high - line * high / half), (x - half + line, y)]))
    if eye:
        t = t.difference(disc(x, y + high * 0.33, eye))
    m.relief(F, t, z - thick, z, back=True)
    for s in (-1, 1):
        a, b = F.at([x + s * half, y], z - thick / 2), F.at([x, y + high], z - thick / 2)
        m.buds_along(a + UP * 0.12, b, leaves, 0.17)
    m.buds(F.at([x, y + high + 0.3], z - thick / 2), (0.22, 0.22, 0.45))


def portal(m, F, x, w, spring, high, z, orders, luck, lintel):
    """A deep door: arches in one another, statues on both sides, a carved field over two leaves. Returns the hole."""
    step, narrow = 0.55, 0.95 if w > 8 else 0.8
    shapes = [pointed(w - i * narrow, spring, high - i * narrow * 0.85, x, 0, 9) for i in range(orders + 1)]
    low = box(x - w, -1.5, x + w, 0)
    for i in range(orders):
        m.relief(F, shapes[i].difference(shapes[i + 1]), z - (i + 1) * step, z - i * step)
        c = np.array(shapes[i + 1].exterior.coords)
        c = c[c[:, 1] > spring * 1.02]
        c = c[np.argsort(c[:, 0])]
        l = LineString(c)
        n = int(l.length / 0.75)
        at = shapely.get_coordinates(l.interpolate((np.arange(n) + .5) / n, normalized=True))
        m.buds(F.at(at + (at - [x, spring]) * 0.035, np.full(n, z - i * step - 0.02)), (0.2, 0.2, 0.3))
        if i < orders - 1:
            for s in (-1, 1):
                sx = x + s * (w / 2 - (i + 0.62) * narrow)
                sz = z - (i + 0.55) * step
                m.lathe(F.at([sx, 0], sz), [(.42, 0), (.42, .3), (.34, .5), (.34, 1.9), (.44, 2.1), (.44, 2.3)], 6, turn=.4)
                m.saint(F, sx, 2.3, sz, 2.75, luck * 3 + i * 2 + s)
                m.lathe(F.at([sx, 0], sz), [(.24, 5.2), (.40, 5.28), (.40, 5.62), (.30, 5.68), (.30, 5.95), (.04, 6.45)], 6, STONE, True, .4)
        for s in (-1, 1):
            m.lathe(F.at([x + s * (w / 2 - i * narrow), 0], z - i * step), [(.17, 0), (.17, 1.7), (.09, 1.9), (.09, spring - .7), (.2, spring - .2), (.2, spring)], 6)
    inner, back = shapes[-1], z - orders * step
    iw = w - orders * narrow
    m.relief(F, inner.buffer(.3).intersection(box(x - w, lintel - .3, x + w, high + 1)), back - 0.4, back - 0.3)
    for k, (at, tall) in enumerate(((0.0, 1.0), (1.35, 1.25))):
        m.ledge(F, x - iw / 2, x + iw / 2, lintel + at, 0.22, back - 0.32, 0.22)
        n = int(iw / 0.62)
        for q in range(n):
            m.statue(F, x + (q - (n - 1) / 2) * 0.6, lintel + at + 0.24, back - 0.16, tall * (0.92 + 0.08 * ((q * 7 + luck) % 3)))
    for q, tall in ((0, 1.9), (-0.95, 1.4), (0.95, 1.4)):
        if inner.contains(Point(x + q, lintel + 2.9 + tall)):
            m.statue(F, x + q, lintel + 2.9, back - 0.12, tall)
    # Two leaves and the pillar between them.
    m.block(F, x - .38, x + .38, -1.5, lintel, back - .5, back + .15)
    m.saint(F, x, 1.6, back + .35, 2.8, 3)
    m.lathe(F.at([x, 0], back + .35), [(.4, -.5), (.4, 1.3), (.45, 1.6)], 6)
    m.block(F, x - iw / 2, x + iw / 2, -.5, lintel, back - .6, back - .5, WOOD)
    for s in (-1, 1):
        d = x + s * (iw / 4 + .19)
        for y in (0.9, 2.5, 4.1):
            if y < lintel - 0.8:
                curls = [LineString([(d - iw * .2, y), (d + iw * .2, y)]).buffer(.05)]
                curls += [disc(d + q * iw * .09, y + t * .33, .3, 3).difference(disc(d + q * iw * .09, y + t * .33, .24, 3)) for q in (-1.4, 0, 1.4) for t in (-1, 1)]
                m.relief(F, shapely.union_all(curls), back - .5, back - .47, IRON)
    return shapely.union(shapes[0], low.intersection(box(x - w / 2, -1.5, x + w / 2, 0)))


# --- The west front and its towers ----------------------------------------------------------------

PIERS = ((-20.7, -18.0), (-8.6, -5.9), (5.9, 8.6), (18.0, 20.7))


def west(m):
    F = Frame((0.3, 0, 0), (-1, 0, 0))
    z = -1.7
    # Doors.
    doors = [portal(m, F, -13.3, 8.9, 6.2, 12.9, z, 5, 1, 5.2), portal(m, F, 0, 11.2, 6.6, 14.6, z, 6, 2, 5.6), portal(m, F, 13.3, 8.9, 6.2, 12.9, z, 5, 3, 5.2)]
    wall(m, F, z, box(-20.7, -1.5, 20.7, 15.8), doors, 0.3)
    gable(m, F, -13.3, 9.0, 4.6, 6.3, z + .25, .3, line=.4)
    for a, b in PIERS:
        m.block(F, a, b, -1.5, 15.8, z, 0)
        m.block(F, a - .1, b + .1, -1.5, 1.0, z, .12)
        c = (a + b) / 2
        hole = pointed(1.5, 3.4, 4.7, c, 5.2, 4)
        m.relief(F, hole.buffer(.16).difference(hole), 0, .16)
        gable(m, F, c, 9.9, 1.15, 1.9, .16, .2)
        m.saint(F, c, 5.2, .3, 3.1, 4)
        m.lathe(F.at([c, 4.3], .2), [(.1, 0), (.42, .7), (.42, .9)], 6)
        m.ledge(F, a, b, 12.6, .35, 0, .25)
    # The gallery of kings.
    m.ledge(F, -20.7, 20.7, 15.5, .7, -.3, .7)
    m.block(F, -20.7, 20.7, 16.2, 20.4, -1.75, -.95)
    n = 28
    s = 41.4 / n
    niches = [pointed(s * .74, 3.25, 3.75, -20.7 + (i + .5) * s, 16.2, 3) for i in range(n)]
    m.relief(F, box(-20.7, 19.0, 20.7, 20.4).difference(shapely.union_all(niches)), -.5, .1)
    for i in range(n + 1):
        m.lathe(F.at([-20.7 + i * s, 16.2], -.12), [(.16, 0), (.1, .2), (.1, 2.7), (.17, 2.95), (.17, 3.1)], 6)
        if i < n:
            m.lathe(F.at([-20.7 + (i + .5) * s, 16.2], -.45), [(.34, 0), (.34, .22)], 6)
            m.saint(F, -20.7 + (i + .5) * s, 16.4, -.45, 2.95 + .1 * ((i * 5) % 3), i * 7 % 11, True)
    m.ledge(F, -20.8, 20.8, 20.3, .55, -.2, .55)
    m.relief(F, box(-20.7, 0, 20.7, 1), 0, 0, front=False, sides=False)
    m.quads([F.at([[-20.7, 20.9], [20.7, 20.9], [20.7, 20.9], [-20.7, 20.9]], np.array([.2, .2, z, z]))], [UP], STONE)
    m.rail(F, -20.7, 20.7, 20.9, 1.2, .15)
    for x in (-1.5, 0, 1.5):
        m.saint(F, x, 20.9 if x else 21.4, -.35, 2.6 if x else 3.0, 1)
    for x in (-13.3, 13.3):
        m.saint(F, x, 20.9, -.4, 2.8, 2)
    # The rose and the windows beside it.
    eye = disc(0, 27.5, 4.85, 10)
    side = []
    for x in (-13.3, 13.3):
        for k in (-1, 1):
            side.append(window(m, F, z, 2.75, 5.8, 8.2, x + k * 2.15, 22.6, 1, .9, .3))
            for e in (-1.6, 1.6):
                m.lathe(F.at([x + k * 2.15 + e, 22.4], z + .12), [(.2, 0), (.12, .2), (.12, 5.5), (.24, 5.9), (.24, 6.1)], 6)
        big = pointed(8.9, 6.4, 10.9, x, 22.2, 9)
        m.relief(F, big.buffer(.3).difference(big).intersection(box(-30, 26, 30, 34)), z, z + .45)
        ring = disc(x, 30.6, 1.0, 5)
        side.append(ring)
        m.relief(F, ring, z - .4, z - .35)
        m.relief(F, ring.buffer(.25).difference(ring), z, z + .2)
    wall(m, F, z, box(-20.7, 20.4, 20.7, 34.0), [eye, *side], .9)
    m.relief(F, eye.difference(rose(0, 27.5, 4.8)), z - .7, z - .45)
    m.relief(F, eye, z - .72, z - .7, GLASS, sides=False)
    for r, out in ((4.85, .3), (5.25, .15)):
        m.relief(F, disc(0, 27.5, r + .28, 10).difference(disc(0, 27.5, r, 10)), z, z + out)
    m.relief(F, disc(0, 27.5, 5.95, 10).difference(disc(0, 27.5, 5.62, 10)).intersection(box(-6, 27.5, 6, 34)), z, z + .5)
    for x in (-5.78, 5.78):
        m.lathe(F.at([x, 21.5], z + .3), [(.25, 0), (.16, .3), (.16, 5.4), (.28, 5.8), (.28, 6.0)], 6)
    for a, b in PIERS:
        m.block(F, a, b, 20.4, 33.4, z, -.25)
        m.ledge(F, a, b, 28.4, .3, -.25, .2)
    m.ledge(F, -20.8, 20.8, 33.2, .8, -.35, .75)
    # The great gallery: thin columns under crossed arches, open to the sky in the middle.
    n = 36
    s = 41.0 / n
    x = -20.5 + (np.arange(n) + .5) * s
    holes = [pointed(s * .72, .6, 1.5, q, 39.6, 3) for q in x] + [disc(q + s / 2, 41.55, .2, 2) for q in x[:-1]]
    m.relief(F, box(-20.5, 39.6, 20.5, 42.2).difference(shapely.union_all(holes)), -.75, -.3, back=True)
    for i in range(n + 1):
        for d in (-.38, -.68):
            m.lathe(F.at([-20.5 + i * s, 34.0], d), [(.2, 0), (.2, .15), (.085, .3), (.085, 5.1), (.2, 5.5), (.2, 5.62)], 5)
    m.ledge(F, -20.9, 20.9, 42.1, 1.2, -.4, .8)
    m.buds_along(F.at([-20.8, 42.7], .3), F.at([20.8, 42.7], .3), .62, (.16, .2, .22))
    m.rail(F, -20.8, 20.8, 43.4, 1.3, .3)
    for x in (-20.6, -14, -7.2, 7.2, 14, 20.6):
        beast(m, F, x, 44.8, .2)
    for sy in (1, -1):
        tower(m, sy * 13.55)
        flank(m, sy)
    # Between the towers: a terrace, and the gable of the nave behind it.
    m.quads([[(2, -7, 33.9), (18.6, -7, 33.9), (18.6, 7, 33.9), (2, 7, 33.9)]], [UP], LEAD)
    m.block(Frame((18.6, 0, 0), (-1, 0, 0)), -7.2, 7.2, 20, 34, 0, .3)
    gable(m, Frame((18.6, 0, 0), (-1, 0, 0)), 0, 33.8, 7.6, 11.2, .3, .5, 1.3)


def beast(m, F, x, y, z):
    """A chimera, leaning over the edge."""
    for dx, dy, dz, s in ((0, .35, -.1, (.3, .3, .45)), (0, .85, .1, (.22, .26, .4)), (0, 1.2, .38, (.18, .24, .2)), (.22, .95, -.1, (.1, .3, .4)), (-.22, .95, -.1, (.1, .3, .4))):
        m.buds(F.at([x + dx, y + dy], z + dz), s)


def flank(m, side):
    """North and south side of the front, up to the gallery."""
    F = Frame((0, side * 20.4, 0), (0, side, 0))
    west_, east = (-.3, -18.6) if side > 0 else (.3, 18.6)
    a, b = min(west_, east), max(west_, east)
    c = (a + b) / 2
    holes = [window(m, F, 0, 2.6, 6.0, 8.6, c, 22.6, 2, .7), window(m, F, 0, 2.4, 5.0, 7.4, c, 4.0, 2, .7)]
    wall(m, F, 0, box(a, -1.5, b, 42.3), holes, .7)
    for q in ((a, a + 3.0), (b - 3.0, b)):
        m.block(F, *q, -1.5, 15.8, 0, 2.2)
        m.block(F, *q, 15.8, 33.4, 0, 1.5)
        m.ledge(F, *q, 15.4, .6, 1.4, 1.0)
    for y in (15.5, 20.3, 33.2):
        m.ledge(F, a, b, y, .6, 0, .55)
    n = 14
    s = (b - a - .4) / n
    x = a + .2 + (np.arange(n) + .5) * s
    m.relief(F, box(a, 39.6, b, 42.2).difference(shapely.union_all([pointed(s * .72, .6, 1.5, q, 39.6, 3) for q in x])), 0, .4)
    for q in np.append(x - s / 2, x[-1] + s / 2):
        m.lathe(F.at([q, 34.0], .25), [(.2, 0), (.09, .3), (.09, 5.1), (.2, 5.5), (.2, 5.62)], 5)
    m.ledge(F, a, b, 42.1, 1.2, .2, .8)
    m.rail(F, a, b, 43.4, 1.3, .8)


def tower(m, v):
    """The belfry on top of the front."""
    u0, u1, h = 2.2, 18.0, 6.95
    cu = (u0 + u1) / 2
    m.quads([[(u0 - 2, v - h - .4, 43.45), (u1 + .6, v - h - .4, 43.45), (u1 + .6, v + h + .4, 43.45), (u0 - 2, v + h + .4, 43.45)]], [UP], LEAD)
    for n in ((-1, 0, 0), (1, 0, 0), (0, 1, 0), (0, -1, 0)):
        n = np.array(n, float)
        deep = (u1 - u0) / 2 if n[0] else h
        half = h if n[0] else (u1 - u0) / 2
        F = Frame(np.array([cu, v, 0]) + n * deep, n)
        inside = abs(n[1]) and n[1] * v < 0
        m.block(F, -half, half, 33.9 if inside or n[0] < 0 else 42.0, 45.8, -.4, 0)
        holes = []
        for x in (-half * .37, half * .37):
            big = [pointed(half * .62 - i * .42, 11.6, 16.2 - i * .36, x, 46.9, 7) for i in range(4)]
            holes.append(big[0])
            for i in range(3):
                m.relief(F, big[i].difference(big[i + 1]), -.45 * (i + 1), -.45 * i)
                for e in (-1, 1):
                    m.lathe(F.at([x + e * (half * .31 - i * .21 - .1), 46.9], -.45 * i - .1), [(.17, 0), (.1, .3), (.1, 11.0), (.2, 11.5), (.2, 11.7)], 5)
            edge = big[0].buffer(.22).difference(big[0]).intersection(box(-20, 57, 20, 66))
            m.relief(F, edge, 0, .22)
            m.relief(F, big[3], -2.6, -2.5, DARK, sides=False)
            wide = half * .31 - .63
            for y in np.arange(47.3, 61.6, .95):
                if big[3].contains(box(x - wide * .7, y, x + wide * .7, y + .3)):
                    m.strip(F, x - wide, x + wide, [(-2.3, y + .75), (-1.45, y), (-1.45, y + .12), (-2.3, y + .87)], LEAD, False)
        wall(m, F, 0, box(-half, 45.8, half, 66.0), holes, .45)
        m.ledge(F, -half, half, 45.4, .5, 0, .4)
        # A pilaster between the openings, piers at the corners, leaves up their edges.
        m.block(F, -.55, .55, 45.8, 64.8, 0, .55)
        gable(m, F, 0, 62.6, .8, 2.2, .75, .3)
        for e in (-1, 1):
            m.block(F, e * half - 1.35, e * half + 1.35, 45.8, 59.5, -1, .95)
            m.block(F, e * half - 1.1, e * half + 1.1, 59.5, 66.0, -1, .6)
            m.ledge(F, e * half - 1.35, e * half + 1.35, 59.2, .4, .5, .55)
            for q in (-1.25, 1.25):
                m.buds_along(F.at([e * half + q, 46.5], .95), F.at([e * half + q, 59], .95), .75, (.16, .16, .22))
        m.ledge(F, -half - 1.1, half + 1.1, 65.8, 1.3, .5, .75)
        m.buds_along(F.at([-half - 1, 66.4], 1.0), F.at([half + 1, 66.4], 1.0), .62, (.18, .18, .24))
        m.rail(F, -half - 1.2, half + 1.2, 67.2, 1.4, 1.2)
        for e in (-1, 1):
            m.block(F, e * (half + .9) - .35, e * (half + .9) + .35, 67.2, 69.1, .55, 1.25)
            m.buds(F.at([e * (half + .9), 69.3], .9), .3)
    m.quads([[(u0 - 1.2, v - h - 1.2, 67.3), (u1 + 1.2, v - h - 1.2, 67.3), (u1 + 1.2, v + h + 1.2, 67.3), (u0 - 1.2, v + h + 1.2, 67.3)]], [UP], LEAD)
    m.lathe((u1 - 1.6, v + np.sign(v) * (h - 1.8), 67.3), [(1.3, 0), (1.3, 2.6), (1.45, 2.7), (.05, 4.4)], 8, STONE, True)


# --- Nave, choir and apse, one bay at a time ------------------------------------------------------

OUTER, PIER, UPPER, HIGH = 23.0, 24.4, 13.4, 7.5       # distance of the walls from the axis


def bay(m, F, half, first=False):
    """One bay seen from outside. F stands on the axis; half(z): half its width at the distance z."""
    luck = int(abs(F.o[0] * 7 + F.n[1] * 3)) % 5
    h = half(OUTER)
    w = min(2 * h - 1.9, 4.4)
    hole = window(m, F, OUTER, w, 4.2, 6.9, 0, 3.0, 3, .6)
    wall(m, F, OUTER, box(-h, -1.5, h, 11.3), [hole], .6)
    m.ledge(F, -h, h, 1.6, .4, OUTER, .3)
    gable(m, F, 0, 8.4, w * .5 + .35, 5.4, OUTER + .3, .25, .55)
    m.ledge(F, -h, h, 10.9, .5, OUTER, .4)
    m.rail(F, -h, h, 11.4, 1.1, OUTER + .25)
    ho, hi = half(OUTER), half(UPPER)
    q = lambda a, za, ya, b, zb, yb: [F.at([-a, ya], za), F.at([a, ya], za), F.at([b, yb], zb), F.at([-b, yb], zb)]
    m.quads([q(ho, OUTER, 11.3, hi, UPPER, 12.3)], [UP], LEAD)
    # The upper gallery and its roof.
    hole = window(m, F, UPPER, min(2 * hi - 1.6, 2.7), 3.6, 5.5, 0, 13.2, 2, .5)
    wall(m, F, UPPER, box(-hi, 11.8, hi, 19.8), [hole], .5)
    m.ledge(F, -hi, hi, 19.4, .55, UPPER, .45)
    hh = half(HIGH)
    n = UP * .87 + F.n * .49
    m.quads([q(hi, UPPER + .35, 19.95, hh, HIGH, 23.0)], [n], LEAD)
    # The high windows.
    ww = min(2 * hh - .9, 3.6)
    hole = window(m, F, HIGH, ww, 5.9, 8.3, 0, 23.7, 2 if ww > 2.2 else 1, .5)
    wall(m, F, HIGH, box(-hh, 22.6, hh, 33.4), [hole], .5)
    hc = half(HIGH + .45)
    m.ledge(F, -hc, hc, 32.8, .75, HIGH, .5)
    m.rail(F, -hc, hc, 33.6, 1.0, HIGH + .4)
    for x in ((-1, 1) if first else (1,)):
        buttress(m, F, half, x, luck)


def buttress(m, F, half, s, luck):
    """The pier between two bays, and the arch that leans from it on the high wall."""
    # Its own board: along the line between the bays.
    a, b = F.at([s * half(HIGH), 0], HIGH), F.at([s * half(OUTER), 0], OUTER)
    out = (b - a) / np.linalg.norm(b - a)
    stretch = (OUTER - HIGH) / np.linalg.norm(b - a)
    B = Frame(a - out * HIGH / stretch, out)
    k = 1 / stretch
    t = .62
    P0, P1 = (OUTER - 3.4) * k, PIER * k
    m.block(B, -t, t, -1.5, 13.2, P0, P1)
    m.block(B, -t - .12, t + .12, -1.5, 1.8, P0, P1 + .2)
    m.ledge(B, -t, t, 12.9, .5, P1 - .1, .35)
    m.block(B, -t * .9, t * .9, 13.2, 19.6, P0, P1 - .9)
    m.strip(B, -t * .9, t * .9, [(P1, 13.2), (P1 - .9, 14.8)])
    m.block(B, -t * .8, t * .8, 19.6, 21.2, P0 + .3, P1 - 1.5)
    gable(m, B, 0, 18.4, .85, 1.9, P1 - .8, .25)
    m.pinnacle(B.at([0, 20.6], P1 - 2.6), 1.15, 7.4)
    # A water spout.
    m.strip(B, -.14, .14, [(P1 - .9, 17.2), (P1 + 1.3, 17.7), (P1 + 1.3, 18.0), (P1 - .9, 17.75)])
    m.buds(B.at([0, 17.95], P1 + 1.4), (.2, .2, .24))
    # The flying arch, drawn on the board that runs along it.
    C = B.cut(0)
    x0, x1 = HIGH * k - .1, P0 + .3
    ang = np.linspace(0, np.pi / 2, 11)
    under = np.column_stack([x0 + (x1 - x0) * np.sin(ang), 15.2 + (28.6 - 15.2) * np.cos(ang) ** .85])
    arch = Polygon([(x0, 30.8), *map(tuple, under), (x1 + .4, 15.2), (x1 + .4, 20.4)]).buffer(0)
    m.relief(C, arch, -.38, .38, back=True)
    m.strip(B, -.5, .5, [(x1 + .4, 20.4), (x0, 30.8), (x0, 31.1)], ends=False)
    m.buds_along(B.at([0, 20.9], x1), B.at([0, 31.0], x0 + .3), .9, (.14, .14, .2))
    # Against the high wall and the upper gallery.
    m.block(B, -.45, .45, 22.0, 33.2, HIGH * k - .4, HIGH * k + .55)
    m.block(B, -.45, .45, 11.8, 20.6, UPPER * k - .4, UPPER * k + .9)
    m.pinnacle(B.at([0, 20.5], UPPER * k + .4), .75, 3.4)


def body(m):
    m.part = 1
    up = 5.5
    for side in (1, -1):
        for i in range(8):
            bay(m, Frame((18.6 + (i + .5) * up, 0, 0), (0, side, 0)), lambda z: up / 2, i == (0 if side < 0 else 7))
    m.part = 3
    up = 6.2
    for side in (1, -1):
        for i in range(5):
            bay(m, Frame((80.7 + (i + .5) * up, 0, 0), (0, side, 0)), lambda z: up / 2, i == (4 if side > 0 else 0))
    n = 9
    for i in range(n):
        a = np.pi / 2 - (i + .5) * np.pi / n
        bay(m, Frame((APSE, 0, 0), (np.cos(a), np.sin(a), 0)), lambda z: np.tan(np.pi / n / 2) * z, False)
    roof(m)


APSE = 111.7
EAVE, RIDGE, HALF = 33.5, 44.2, 7.6
CROSS = 71.65                                      # middle of the transept


def roof(m):
    r = np.array([HALF, RIDGE - EAVE])
    n = np.array([r[1], r[0]]) / np.hypot(*r)
    crest = lambda F, a, b: m.relief(F, box(a, RIDGE - .05, b, RIDGE + .75).difference(shapely.union_all([pointed(.4, .3, .55, q, RIDGE + .1, 2) for q in np.arange(a + .4, b - .2, .62)])), -.05, .05, LEAD, back=True)
    for part, a, b in ((1, 18.4, CROSS), (3, CROSS, APSE)):
        m.part = part
        for s in (1, -1):
            m.quads([[(a, s * HALF, EAVE), (b, s * HALF, EAVE), (b, 0, RIDGE), (a, 0, RIDGE)]], [(0, s * n[0], n[1])], LEAD)
        crest(Frame((0, 0, 0), (0, -1, 0)), a, b)
    # Around the apse.
    a = np.linspace(np.pi / 2, -np.pi / 2, 10)
    for p, q in zip(a[:-1], a[1:]):
        c = (p + q) / 2
        k = HALF / np.cos((p - q) / 2)
        m.add([[(APSE + k * np.cos(p), k * np.sin(p), EAVE), (APSE + k * np.cos(q), k * np.sin(q), EAVE), (APSE, 0, RIDGE)]], [(np.cos(c) * n[0], np.sin(c) * n[0], n[1])], LEAD)
    m.part = 2
    for s in (1, -1):
        m.quads([[(CROSS + s * HALF, y, EAVE), (CROSS + s * HALF, -y, EAVE), (CROSS, -y, RIDGE), (CROSS, y, RIDGE)] for y in (24.6,)], [(s * n[0], 0, n[1])], LEAD)
    crest(Frame((CROSS, 0, 0), (1, 0, 0)), -24.4, 24.4)


# --- The transept, its two roses, and the spire ---------------------------------------------------

def transept(m):
    m.part = 2
    half, far = 7.4, 25.0
    for side in (1, -1):
        F = Frame((CROSS, 0, 0), (0, side, 0))
        door = portal(m, F, 0, 6.6, 4.6, 9.2, far, 4, side + 4, 4.1)
        shape = box(-half, -1.5, half, 34.0)
        lancets = [pointed(.68, 3.6, 4.5, (i - 7.5) * .86, 14.9, 3) for i in range(16)]
        big = disc(0, 27.0, 6.45, 12)
        corners = [disc(e * 5.75, y, .75, 3) for e in (-1, 1) for y in (21.35, 32.75)]
        wall(m, F, far, shape, [door, *lancets, big, *corners], .55)
        m.relief(F, shapely.union_all([*lancets, big, *corners]), far - .56, far - .54, GLASS, sides=False)
        m.relief(F, big.difference(rose(0, 27.0, 6.4, 12)), far - .54, far - .3)
        for r in (6.45, 6.85):
            m.relief(F, disc(0, 27, r + .2, 12).difference(disc(0, 27, r, 12)), far, far + (.3 if r < 6.5 else .15))
        gable(m, F, 0, 7.0, 4.1, 7.6, far + .35, .3, line=.45)
        for e in (-1, 1):
            blind = pointed(1.7, 5.2, 7.2, e * 5.6, 1.2, 5)
            m.relief(F, blind.buffer(.2).difference(blind), far, far + .22)
            gable(m, F, e * 5.6, 7.9, 1.25, 3.2, far + .25, .2)
            m.saint(F, e * 5.6, 2.6, far + .15, 2.9, 5)
        for y in (13.9, 19.9, 33.6):
            m.ledge(F, -half, half, y, .6, far, .5)
        m.rail(F, -half, half, 14.5, .9, far + .45)
        m.rail(F, -half, half, 34.2, 1.1, far + .45)
        gable(m, F, 0, 34.0, 7.5, 12.0, far - .6, .6, 1.9, .7)
        m.relief(F, disc(0, 37.96, 1.95), far - 1.15, far - 1.1, GLASS, sides=False)
        m.relief(F, disc(0, 37.96, 1.95).difference(rose(0, 37.96, 1.95, 6)), far - 1.05, far - .8)
        m.statue(F, 0, 46.1, far - .9, 2.4)
        for e in (-1, 1):
            # Turrets at the corners.
            m.block(F, e * 8.5 - 1.25, e * 8.5 + 1.25, -1.5, 33.6, far - 3.2, far + .9)
            m.block(F, e * 8.5 - 1.4, e * 8.5 + 1.4, -1.5, 12.5, far - 3.2, far + 1.7)
            for y in (12.3, 20.0, 27.0, 33.3):
                m.ledge(F, e * 8.5 - 1.3, e * 8.5 + 1.3, y, .5, far + .9, .4)
            gable(m, F, e * 8.5, 12.8, 1.5, 3.4, far + 1.6, .3)
            at = F.at([e * 8.5, 33.8], far - 1.1)
            for a in np.arange(8) * np.pi / 4 + .39:
                m.lathe(at + 1.15 * np.array([np.cos(a), np.sin(a), 0]), [(.16, 0), (.16, 4.4)], 5)
            m.lathe(at, [(.75, 0), (.75, 4.4), (1.45, 4.5), (1.45, 4.9), (1.1, 5.0), (.05, 12.0)], 8, STONE, True, .39)
            for a in np.arange(8) * np.pi / 4 + .39:
                d = np.array([np.cos(a), np.sin(a), 0])
                m.buds_along(at + d * 1.05 + UP * 5.2, at + d * .1 + UP * 11.8, .8, .14)
            # The long walls of the arms, over the aisles.
            S = Frame((CROSS + e * half, 0, 0), (e, 0, 0))
            sx = -e * side                                          # its x runs along v
            sx = side * float(np.sign(S.r[1]))
            holes = [window(m, S, 0, 3.4, 5.9, 8.3, sx * q, 23.7, 2, .5) for q in (11.3, 17.2)]
            lo, hi = sorted((sx * 7.0, sx * 24.9))
            wall(m, S, 0, box(lo, 11.0, hi, 33.6), holes, .5)
            lo, hi = sorted((sx * 21.8, sx * 24.9))
            m.block(S, lo, hi, -1.5, 14, -.5, 0)
            lo, hi = sorted((sx * 7.8, sx * 24.9))
            m.ledge(S, lo, hi, 32.8, .75, 0, .5)
            m.rail(S, lo, hi, 33.6, 1.0, .4)
            m.block(S, *sorted((sx * 14.0, sx * 14.9)), 12.0, 33.2, 0, .9)


def spire(m):
    m.part = 4
    c = np.array([CROSS, 0, 0.0])
    t = np.pi / 8
    m.lathe(c, [(4.6, 38.5), (4.4, 44.6), (4.7, 44.8), (4.7, 45.3), (3.6, 45.5), (3.4, 47.6), (3.7, 47.8), (3.7, 48.2)], 8, LEAD, True, t)
    for low, r, high in ((48.2, 3.0, 6.6), (56.0, 2.45, 6.2)):
        m.lathe(c, [(r * .55, low), (r * .5, low + high)], 8, LEAD, True, t)
        m.lathe(c, [(r + .15, low + high), (r + .45, low + high + .25), (r + .45, low + high + .6), (r * .8, low + high + 1.2)], 8, LEAD, True, t)
        for i in range(8):
            a = t + i * np.pi / 4
            d = np.array([np.cos(a), np.sin(a), 0])
            m.lathe(c + d * r, [(.3, low), (.17, low + .4), (.17, low + high - .6), (.32, low + high)], 6, LEAD)
            m.pinnacle(c + d * (r + .3) + UP * (low + high + .4), .4, 3.0, LEAD, .3)
            b = a + np.pi / 8
            n = np.array([np.cos(b), np.sin(b), 0])
            F = Frame(c + n * r * np.cos(np.pi / 8), n)
            wide = r * 2 * np.sin(np.pi / 8)
            m.relief(F, box(-wide / 2, low + high - 2.2, wide / 2, low + high).difference(pointed(wide * .74, .4, 1.8, 0, low + high - 2.3, 4)), -.12, .12, LEAD, back=True)
            gable(m, F, 0, low + high - .3, wide * .5, 2.3, .35, .12, .22, .4)
            m.rail(F, -wide / 2, wide / 2, low, .8, .1, .1, .4)
    prof = [(2.0, 63.2), (1.75, 65.5), (.16, 91.0), (.3, 91.3), (.3, 91.7), (.07, 92.0), (.06, 95.4)]
    m.lathe(c, prof, 8, LEAD, True, t)
    for i in range(8):
        a = t + i * np.pi / 4
        d = np.array([np.cos(a), np.sin(a), 0])
        m.buds_along(c + d * 1.78 + UP * 65.6, c + d * .2 + UP * 90.5, .85, (.17, .17, .22), LEAD)
    F = Frame(c, (-1, 0, 0))
    m.block(F, -.9, .9, 93.2, 93.4, -.07, .07, LEAD)
    m.buds(c + UP * 95.7, (.45, .12, .35), LEAD)
    # Saints step down the four valleys of the roof.
    for a in np.arange(4) * np.pi / 2 + np.pi / 4:
        d = np.array([np.cos(a), np.sin(a), 0])
        for k in range(4):
            at = c + d * (5.0 + k * 1.75) + UP * (43.6 - k * 2.1)
            m.lathe(at - UP * 3, [(.75, 0), (.75, 3.0)], 4, LEAD, True, a)
            m.lathe(at, np.array([(.17, 0), (.15, .1), (.125, .42), (.17, .73), (.07, .81), (.082, .93), (0, 1)]) * 3.0, 6, LEAD)


def build():
    """Triangles (Lambert 93, m above the sea), their normals, finishes and parts."""
    m = Model()
    west(m)
    body(m)
    transept(m)
    spire(m)
    p, n, f, k = (np.concatenate(a) for a in (m.p, m.n, m.f, m.k))
    ok = np.linalg.norm(np.cross(p[:, 1] - p[:, 0], p[:, 2] - p[:, 0]), axis=1) > 1e-7
    p, n, f, k = p[ok], n[ok], f[ok], k[ok]
    p[..., 1] += np.maximum(p[..., 0] - 20, 0) * 0.0135            # the choir does not quite follow the nave
    side = np.array([-AXIS[1], AXIS[0]])
    turn = np.array([[*AXIS, 0], [*side, 0], [0, 0, 1]])
    return p @ turn + [*ORIGIN, GROUND], n @ turn, f, k


def outline():
    """What nobody can walk through (Lambert 93): the doors are niches."""
    c = [(0.3, 20.7), (0.3, -20.7), (0, -22.6), (18.6, -22.6), (18.6, -PIER), (62.6, -PIER), (62.6, -26.7), (80.7, -26.7), (80.7, -PIER), (APSE, -PIER)]
    c += [(APSE + PIER * np.sin(a), -PIER * np.cos(a)) for a in np.linspace(0, np.pi, 13)[1:-1]]
    c += [(APSE, PIER), (80.7, PIER), (80.7, 26.7), (62.6, 26.7), (62.6, PIER), (18.6, PIER), (18.6, 22.6), (0, 22.6)]
    g = Polygon(c)
    for v, w in ((0, 9.0), (13.3, 6.8), (-13.3, 6.8)):
        g = g.difference(Polygon([(-1, v - w / 2), (1.9, v - w / 2), (4.8, v - 2.6), (4.8, v + 2.6), (1.9, v + w / 2), (-1, v + w / 2)]))
    q = shapely.get_coordinates(orient(g, 1.0).exterior)
    q[:, 1] += np.maximum(q[:, 0] - 20, 0) * 0.0135
    return Polygon(ORIGIN + q[:, :1] * AXIS + q[:, 1:] * np.array([-AXIS[1], AXIS[0]]))


if __name__ == "__main__":
    import time
    t0 = time.time()
    p, n, f, k = build()
    print("%d triangles in %.1f s" % (len(p), time.time() - t0), {PARTS[i]: int((k == i).sum()) for i in range(5)}, "top", p[..., 2].max() - GROUND)
