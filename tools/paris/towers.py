"""Free-standing landmarks for bake.py: the tower of 1889 on the Champ-de-Mars, the arch at the top of the
Champs-Elysees, the Rotonde de Chartres and the Naumachie in Parc Monceau, and Tour Montparnasse as they were in 1984.

Drawn here from their published sizes; places and directions are those of the survey. Local coordinates (m): x along a side, y
to the back, z up from the ground.
"""
import math

import numpy as np
import shapely
from shapely.geometry import LineString, Point, Polygon, box

import figures
import palaces as PA
from churches import GOLD, between, round_top
from notre_dame import DARK, GLASS, IRON, LEAD, STONE, UP, Frame, Model

BROWN = 13                                  # the paint of the tower
SMOKE, ALUMINIUM = 15, 16                  # smoked glass and the ribs between panes at Montparnasse
SIDES = [Frame((0, 0, 0), d) for d in ((0, -1, 0), (1, 0, 0), (0, 1, 0), (-1, 0, 0))]


# --- The tower ------------------------------------------------------------------------------------------

FIRST, SECOND, THIRD = 57.6, 115.7, 276.1                   # its floors
MERGE = 190.0                                               # here the four legs become one


def half(h):
    """From the middle to the outside, at a height."""
    return np.interp(h, [0, 15, 30, 45, 57.6, 75, 95, 115.7, 135, 160, 190, 230, 276.1], [62.3, 54.2, 46.4, 39.2, 33.6, 27.8, 22.8, 18.8, 15.9, 12.7, 9.9, 7.2, 5.0])


def leg(h):
    """How wide a leg is."""
    return np.interp(h, [0, 57.6, 115.7, MERGE], [24.6, 15.6, 10.6, 9.9])


class Bars:
    """Iron: straight members between points, as plain bars or as lattice beams."""

    def __init__(self, near):
        self.near = near
        self.bars, self.strips = [], []

    def bar(self, a, b, n, wide, thick=None):
        self.bars.append((*a, *b, *n, wide, thick or wide))

    def beam(self, a, b, n, wide):
        """A lattice beam that lies in the plane across n. From afar it is a plain one."""
        a, b, n = (np.asarray(q, float) for q in (a, b, n))
        if not self.near:
            self.bar(a, b, n, wide * .62, .4)
            return
        d = b - a
        l = np.linalg.norm(d)
        if l < .3:
            return
        s = np.cross(n, d / l)
        s *= wide / 2 / np.linalg.norm(s)
        self.bar(a + s, b + s, n, .13, .42)
        self.bar(a - s, b - s, n, .13, .42)
        k = max(int(round(l / wide / 1.35)), 1)
        t = np.linspace(0, 1, k + 1)[:, None]
        p, q = a + d * t[:-1], a + d * t[1:]
        for e in (1, -1):
            self.strips.append(np.concatenate([p + s * e, q - s * e, np.tile(n, (k, 1)), np.full((k, 1), .10)], axis=1))

    def into(self, m):
        r = np.array(self.bars, float)
        r = r[np.linalg.norm(r[:, 3:6] - r[:, :3], axis=1) > .05]
        a, b, n = r[:, :3], r[:, 3:6], r[:, 6:9]
        d = b - a
        d /= np.linalg.norm(d, axis=1)[:, None]
        n = n - (n * d).sum(axis=1)[:, None] * d
        n /= np.linalg.norm(n, axis=1)[:, None]
        s = np.cross(n, d)
        w, t = r[:, 9:10] / 2, r[:, 10:11] / 2
        for u, v, x, y in ((s, n, w, t), (-s, -n, w, t), (n, -s, t, w), (-n, s, t, w)):         # out of the side, along it
            m.quads(np.stack([a + u * x - v * y, a + u * x + v * y, b + u * x + v * y, b + u * x - v * y], axis=1)[:, ::-1], u, BROWN)
        if self.strips:
            r = np.concatenate(self.strips)
            a, b, n = r[:, :3], r[:, 3:6], r[:, 6:9]
            d = b - a
            s = np.cross(n, d)
            s *= r[:, 9:10] / np.linalg.norm(s, axis=1)[:, None]
            q = np.stack([a - s, a + s, b + s, b - s], axis=1)
            m.quads(q, n, BROWN)
            m.quads(q[:, ::-1], -n, BROWN)


def on(F, h, u, out=0.0):
    """A point of the outside of the tower: its side F, the height, how far from the middle of the side."""
    return F.at([u, h], half(h) + out)


def lean(F, h0, h1):
    """Out of a side that leans, between two heights."""
    n = F.n * (h1 - h0) + UP * (half(h0) - half(h1))
    return n / np.linalg.norm(n)


def panels():
    """The heights where the crossed beams meet."""
    low = [4.6, 17.0, 28.6, 39.2, 48.4, FIRST]
    middle = [FIRST, 72.5, 85.6, 97.4, 108.6, SECOND]
    high = [SECOND]
    while high[-1] < 262:
        h = high[-1]
        high.append(h + (leg(h) * .98 if h < MERGE - 6 else half(h) * 1.32))
    return low, middle, [*high[:-1], 268.0]


def legs(b):
    low, middle, high = panels()
    for levels, column, wide in ((low, 1.1, 1.25), (middle, .9, 1.0), (high, .7, .7)):
        for h0, h1 in zip(levels[:-1], levels[1:]):
            c = np.interp((h0 + h1) / 2, [60, 276], [1.0, .75]) * column
            two = (h0 + h1) / 2 < MERGE
            for i, F in enumerate(SIDES):
                n = lean(F, h0, h1)
                G = SIDES[(i + 1) % 4]
                # The column at the right end of this side, and the ones between the legs.
                b.bar(on(F, h0, half(h0)), on(F, h1, half(h1)), F.n + G.n, c)
                if not two:
                    ends = [(-1, 1)]
                    b.bar(on(F, h0, 0), on(F, h1, 0), n, c * .6)
                else:
                    ends = [(-1, 0), (0, 1)]
                spans = []
                for h in (h0, h1):
                    w, t = half(h), leg(h)
                    spans.append([(-w, w)] if not two else [(-w, min(-w + t, 0)), (max(w - t, 0), w)])
                for k in range(len(ends)):
                    (a0, a1), (c0, c1) = spans[0][k], spans[1][k]
                    if two:
                        inner = (a1, c1) if k == 0 else (a0, c0)
                        b.bar(on(F, h0, inner[0]), on(F, h1, inner[1]), F.n, c)
                        # The sides of the leg that look at the other legs.
                        t0, t1 = leg(h0), leg(h1)
                        I = SIDES[(i + (1 if k == 0 else 3)) % 4]                    # out of that side
                        q = [on(F, h0, inner[0]), on(F, h0, inner[0], -t0), on(F, h1, inner[1], -t1), on(F, h1, inner[1])]
                        if k == 1:
                            b.bar(q[1], q[2], F.n, c)
                        b.beam(q[0], q[2], I.n, wide)
                        b.beam(q[1], q[3], I.n, wide)
                        b.beam(q[3], q[2], I.n, wide * .8)
                    b.beam(on(F, h0, a0), on(F, h1, c1), n, wide)
                    b.beam(on(F, h0, a1), on(F, h1, c0), n, wide)
                    b.beam(on(F, h1, c0), on(F, h1, c1), n, wide * .8)
                    if b.near and h1 < SECOND:                                       # a lighter cross in each half
                        mid = [(on(F, h0, a0) + on(F, h1, c0)) / 2, (on(F, h0, a1) + on(F, h1, c1)) / 2]
                        b.beam(mid[0], mid[1], n, wide * .5)
                if h0 > SECOND and two and half(h1) - leg(h1) > .8:                  # the legs hold each other
                    x = half(h1) - leg(h1)
                    b.beam(on(F, h1, -x), on(F, h1, x), F.n, wide)


def arches(b):
    """The four great arches below the first floor."""
    r0, r1, y = 37.0, 40.4, 2.2
    a = np.radians(np.linspace(12, 168, 53 if b.near else 27))
    for F in SIDES:
        for back in ((.5, -3.0) if b.near else (.5,)):
            q0, q1 = ([on(F, y + r * math.sin(t), r * math.cos(t), back) for t in a] for r in (r0, r1))
            for k in range(len(a) - 1):
                b.bar(q0[k], q0[k + 1], F.n, .5, .7)
                b.bar(q1[k], q1[k + 1], F.n, .4, .6)
                if back > 0:
                    b.beam(q0[k], q1[k + 1], F.n, .5) if k % 2 else b.beam(q1[k], q0[k + 1], F.n, .5)
                elif k % 2:
                    b.bar(q0[k], q0[k] + (F.n * 3.5), UP, .3)
            if back > 0:                                          # what stands on the arch
                for u in np.arange(-30, 30.1, 3.0):
                    h = y + math.sqrt(r1 * r1 - u * u)
                    if h < 46.5 and abs(u) < half(h) - leg(h) + 1:
                        b.bar(on(F, h, u, .4), on(F, 47.6, u, .4), F.n, .28, .4)


def girder(b, h0, h1, step, out):
    """The lattice below a floor, all round."""
    for F in SIDES:
        w0, w1 = half(h0), half(h1)
        n = max(int(round(2 * w0 / step)), 1)
        t = np.linspace(-1, 1, n + 1)
        for h, w in ((h0, w0), (h1, w1)):
            b.bar(on(F, h, -w, out), on(F, h, w, out), F.n, .7, .6)
        for p, q in zip(t[:-1], t[1:]):
            b.beam(on(F, h0, p * w0, out), on(F, h1, q * w1, out), F.n, .55)
            b.beam(on(F, h0, q * w0, out), on(F, h1, p * w1, out), F.n, .55)
            b.bar(on(F, h0, p * w0, out), on(F, h1, p * w1, out), F.n, .35)


def deck(m, b, h, w, hole, band, thick=.55, rail=1.15):
    """A floor with a hole in it, a solid band below its edge on brackets, and a railing."""
    slab = box(-w, -w, w, w).difference(box(-hole, -hole, hole, hole)) if hole else box(-w, -w, w, w)
    floor(m, slab, h - thick, h)
    for F in SIDES:
        inner = half(h - band) + .3
        m.strip(F, -w + .3, w - .3, [(inner, h - band), (w - 1.3, h - band + .3), (w - 1.0, h - .9), (w, h - .7), (w, h)], BROWN)
        for u in np.arange(-w + 1.2, w - .8, 1.95 if b.near else 5.85) if band > 1.5 else ():
            b.bar(F.at([u, h - band + .2], w - 1.3), F.at([u, h - .8], w - .2), F.n, .22, .5)
        if b.near:
            for k, y in enumerate((.15, .55, rail)):
                b.bar(F.at([-w, h + y], w - .1), F.at([w, h + y], w - .1), F.n, .07 if k < 2 else .11)
            for u in np.arange(-w, w + .1, 1.4):
                b.bar(F.at([u, h], w - .1), F.at([u, h + rail], w - .1), F.n, .06)
        else:
            m.block(F, -w, w, h, h + rail * .5, w - .15, w - .05, BROWN)


def floor(m, shape, z0, z1, finish=BROWN):
    """A flat plate."""
    t = shapely.get_coordinates(shapely.get_parts(shapely.constrained_delaunay_triangles(shape))).reshape(-1, 4, 2)[:, :3]
    a, b = t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]
    x = a[:, 0] * b[:, 1] - a[:, 1] * b[:, 0]
    t[x < 0] = t[x < 0][:, ::-1]
    for z, up in ((z0, -1.0), (z1, 1.0)):
        p = np.concatenate([t, np.full((*t.shape[:2], 1), z)], axis=2)
        m.add(p if up > 0 else p[:, ::-1], np.tile([0, 0, up], (len(p), 1)), finish)
    for g in shapely.get_parts(shapely.orient_polygons(shape)):
        for ring in (g.exterior, *g.interiors):
            c = np.array(ring.coords)
            for p, q in zip(c[:-1], c[1:]):
                n = np.array([q[1] - p[1], p[0] - q[0], 0]) / np.hypot(*(q - p))
                m.quads([[(*p, z0), (*q, z0), (*q, z1), (*p, z1)]], [n], finish)


def hall(m, x0, x1, y0, y1, z, high):
    """A low building on a floor: windows between iron posts, a flat roof that stands out."""
    s = box(x0, y0, x1, y1)
    c = np.array(shapely.geometry.polygon.orient(s, 1.0).exterior.coords)
    for p, q in zip(c[:-1], c[1:]):
        F, w = between(p, q)
        n = max(int(w / 2.6), 1)
        m.block(F, -w / 2, w / 2, z, z + .9, -.3, 0, BROWN)
        m.block(F, -w / 2, w / 2, z + .9, z + high - .8, -.4, -.2, GLASS)
        for k in range(n + 1):
            u = -w / 2 + k * w / n
            m.block(F, max(u - .12, -w / 2), min(u + .12, w / 2), z + .9, z + high - .8, -.3, .02, BROWN)
        m.block(F, -w / 2, w / 2, z + high - .8, z + high - .3, -.4, 0, BROWN)
    floor(m, s.buffer(.7, join_style="mitre"), z + high - .3, z + high)


def summit(m, b):
    """The third floor with its glazed gallery, the arches with the lantern, and the aerials as they were from 1957 on."""
    r = math.sqrt(2)
    turn = math.pi / 4
    m.lathe((0, 0, 0), [(half(266) * r, 266.0), (6.4 * r, 271.0), (8.6 * r, 274.6), (8.6 * r, 275.6)], 4, BROWN, True, turn)
    floor(m, box(-9.2, -9.2, 9.2, 9.2), 275.6, THIRD)
    for F in SIDES:
        m.block(F, -8.7, 8.7, THIRD, THIRD + 1.0, 8.3, 8.7, BROWN)
        m.block(F, -8.5, 8.5, THIRD + 1.0, THIRD + 2.9, 8.2, 8.4, GLASS)
        for u in np.arange(-8.5, 8.6, 1.7):
            m.block(F, u - .1, u + .1, THIRD + 1.0, THIRD + 2.9, 8.3, 8.6, BROWN)
        m.block(F, -8.7, 8.7, THIRD + 2.9, THIRD + 3.4, 8.2, 8.9, BROWN)
        for y in (4.4, 5.4, 6.2):
            b.bar(F.at([-8.4, THIRD + y], 8.4), F.at([8.4, THIRD + y], 8.4), F.n, .08)
        for u in np.arange(-8.4, 8.5, 2.1 if not b.near else 1.05):
            b.bar(F.at([u, THIRD + 3.4], 8.4), F.at([u, THIRD + 6.2], 8.4), F.n, .08)
    floor(m, box(-8.8, -8.8, 8.8, 8.8), THIRD + 3.3, THIRD + 3.6)
    hall(m, -4.2, 4.2, -4.2, 4.2, THIRD + 3.6, 3.6)
    top = THIRD + 7.2
    # Four curved ribs carry the lantern.
    t = np.linspace(0, 1, 9)
    line = np.column_stack([5.0 * np.cos(t * 1.25) ** .8 + .2, top + 11.5 * np.sin(t * math.pi / 2)])
    for a in np.arange(4) * math.pi / 2 + turn:
        d = np.array([math.cos(a), math.sin(a), 0])
        side = np.cross(UP, d)
        for p, q in zip(line[:-1], line[1:]):
            b.beam(d * p[0] + UP * p[1], d * q[0] + UP * q[1], side, .8)
    z = top + 11.0
    m.lathe((0, 0, 0), [(2.4, z - .4), (2.5, z), (1.5, z + .1), (1.5, z + 3.0), (1.9, z + 3.2), (1.3, z + 4.2), (.5, z + 5.0)], 12, BROWN)
    m.lathe((0, 0, 0), [(1.52, z + .9), (1.52, z + 2.5)], 12, GLASS)
    z += 5.0
    m.lathe((0, 0, 0), [(.8, z), (.8, 304.0), (.45, 304.2), (.45, 312.0), (.22, 312.2), (.16, 320.7), (0, 320.8)], 8, BROWN)
    for y in np.arange(z + .8, 303.5, 1.5):                       # aerials on all four sides
        for F in SIDES:
            m.block(F, -.75, .75, y, y + 1.1, .9, 1.05, BROWN)
    for y in np.arange(305.0, 311.6, 1.1):
        for F in SIDES:
            m.block(F, -.45, .45, y, y + .7, .55, .65, BROWN)


def lifts(b):
    """The guides of the lift between the second floor and the top, and the inclined tracks inside the legs."""
    q = [(x, y) for x, y in ((-2.2, -2.2), (2.2, -2.2), (2.2, 2.2), (-2.2, 2.2))]
    for x, y in q:
        b.bar((x, y, SECOND), (x, y, 274.0), (1, 0, 0), .34)
    for h in np.arange(SECOND + 6, 270, 8.0 if b.near else 24.0):
        for (x0, y0), (x1, y1) in zip(q, q[1:] + q[:1]):
            b.bar((x0, y0, h), (x1, y1, h), (0, 0, 1), .22)
    for i, F in enumerate(SIDES):
        for e in (-1.6, 1.6):
            mid = lambda h: on(F, h, half(h) - leg(h) / 2, -leg(h) / 2) + np.cross(UP, F.n + SIDES[(i + 1) % 4].n) * e / math.sqrt(2)
            for h0, h1 in ((3.0, 30.0), (30.0, FIRST), (FIRST, 85.0), (85.0, SECOND)):
                b.bar(mid(h0), mid(h1), F.n, .45, .7)


def masonry(m):
    """The feet: a low wall round each, and a slanted block below each column. Returns where they stand."""
    out = []
    for sx in (-1, 1):
        for sy in (-1, 1):
            o, i = 62.9, 36.9
            ring = box(min(sx * o, sx * i), min(sy * o, sy * i), max(sx * o, sx * i), max(sy * o, sy * i))
            out.append(ring)
            floor(m, ring, -2.0, 1.5, STONE)
            floor(m, ring.buffer(.12, join_style="mitre"), 1.5, 1.8, STONE)
            for x in (o - 3.4, i + 3.4):
                for y in (o - 3.4, i + 3.4):
                    # Leans with the column that stands on it.
                    p = np.array([(-2.9, -2.9), (2.9, -2.9), (2.9, 2.9), (-2.9, 2.9)])
                    a = np.column_stack([p + [sx * x, sy * y], np.full(4, 1.8)])
                    c = np.column_stack([p * .62 + [sx * (x - 1.3), sy * (y - 1.3)], np.full(4, 4.9)])
                    for k in range(4):
                        e = (k + 1) % 4
                        f = np.array([a[k], a[e], c[e], c[k]])
                        n = np.cross(f[1] - f[0], f[3] - f[0])
                        m.quads([f], [n / np.linalg.norm(n)], STONE)
                    m.quads([c], [UP], STONE)
    return shapely.union_all(out)


def eiffel(m, plans):
    near = m.part == 0
    b = Bars(near)
    legs(b)
    arches(b)
    girder(b, 47.8, 52.6, 5.2 if near else 7.5, .4)
    girder(b, 108.8, 112.2, 4.0 if near else 6.0, .3)
    girder(b, MERGE + 4, MERGE + 6.4, 3.0, .1)
    lifts(b)
    deck(m, b, FIRST, 35.35, 13.0, 4.6)
    deck(m, b, SECOND, 20.5, 3.6, 3.2)
    deck(m, b, SECOND + 4.6, 15.5, 3.6, 1.0)
    deck(m, b, MERGE + 7.0, half(MERGE + 7) + 1.6, 2.4, .8)
    for x0, x1, y0, y1 in ((-14, 14, 17.5, 29.5), (-14, 14, -29.5, -17.5), (17.5, 29.5, -14, 14)):         # restaurants and halls
        hall(m, x0, x1, y0, y1, FIRST, 6.2)
    for x0, x1, y0, y1 in ((-11, 11, 10.5, 15.5), (-11, 11, -15.5, -10.5), (10.5, 15.5, -9, 9), (-15.5, -10.5, -9, 9)):
        hall(m, x0, x1, y0, y1, SECOND, 4.0)
    summit(m, b)
    b.into(m)
    return masonry(m)


# --- The arch -------------------------------------------------------------------------------------------

def tunnel(m, F, w, spring, z0, z1, ribs=0, n=16):
    """The round ceiling of a passage that comes out of the board F, from z0 to z1. With ribs: square sunk panels."""
    r = w / 2
    a = np.linspace(0, math.pi, n + 1)
    c = np.column_stack([r * np.cos(a), spring + r * np.sin(a)])
    d = -np.column_stack([np.cos(a), np.sin(a)])
    v = d[:, :1] * F.r + d[:, 1:] * UP
    flat = lambda k, z: F.at(c[k], np.full(len(k), z))
    i, j = np.arange(n), np.arange(1, n + 1)
    m.quads(np.stack([flat(i, z1), flat(j, z1), flat(j, z0), flat(i, z0)], axis=1), np.stack([v[i], v[j], v[j], v[i]], axis=1), STONE)
    if not ribs:
        return
    q = c + d * .28
    for z in np.linspace(z0 + .35, z1 - .35, ribs):
        for k in range(n):
            f = lambda pts, e: F.at(pts, np.full(len(pts), z + e))
            s = np.array([q[k], q[k + 1]])
            m.quads([[*f(s, .35), *f(s[::-1], -.35)]], [v[k]], STONE)
            for e, way in ((.35, 1), (-.35, -1)):
                m.quads([[*f(np.array([c[k], c[k + 1]]), e), *f(s[::-1], e)][::way]], [F.n * way], STONE)
    for k in range(0, n + 1, 2):
        t = np.array([-math.sin(a[k]), math.cos(a[k])]) * .3
        p, u = [q[k] - t, q[k] + t], [c[k] - t, c[k] + t]
        g = lambda xy, z: F.at(np.array([xy]), np.array([z]))[0]
        m.quads([[g(p[0], z1), g(p[1], z1), g(p[1], z0), g(p[0], z0)]], [v[k]], STONE)
        for e in (0, 1):
            w_ = (t[0] * F.r + t[1] * UP) * (1 if e else -1) / .3
            f = [g(p[e], z1), g(u[e], z1), g(u[e], z0), g(p[e], z0)]
            m.quads([f if e else f[::-1]], [w_], STONE)


def body(r, x, y, high, z, wings=False, lean=None):
    """A figure in motion as round limbs: rows of x, y at both ends, radius at both ends, how far it stands out."""
    lean = r.uniform(-.22, .22) if lean is None else lean
    hip, neck = np.array([lean * .35, .50]), np.array([lean, .82])
    limbs = [(neck + [lean * .15, .115], neck + [lean * .15, .125], .062, .055, .06), (hip, neck - [0, .06], .105, .13, .02), (neck, neck + [lean * .1, .07], .04, .04, .03)]
    step = r.uniform(.05, .2) * r.choice([-1, 1])
    for e in (-1, 1):
        foot = np.array([lean * .1 + e * abs(step) + .02 * e, .02])
        knee = (hip + foot) / 2 + [step * .4, .02]
        limbs += [(hip + [e * .04, 0], knee, .08, .06, .02 + .02 * e * np.sign(step)), (knee, foot, .058, .035, .02)]
        up = r.uniform(-1.2, 1.5)                                # an arm that hangs, points or is raised
        elbow = neck + [e * .13, -.04] + .17 * np.array([e * math.cos(up), math.sin(up)])
        hand = elbow + .16 * np.array([e * math.cos(up + r.uniform(-.2, 1.2)), math.sin(up + r.uniform(-.2, 1.2))])
        limbs += [(neck + [e * .1, -.04], elbow, .05, .04, .05), (elbow, hand, .038, .028, .07)]
        if e > 0 and r.random() < .4:                            # a spear or a flag
            limbs.append((hand + [-.05, -.5], hand + [.08, .45], .012, .012, .09))
        if wings:
            for k in range(6):
                t = .35 + k * .19
                limbs.append((neck + [e * .06, -.02 - k * .015], neck + [e * (.62 - k * .06) * math.cos(t - .75), (.62 - k * .06) * math.sin(1.15 - t) + .05], .05, .03, .0 - .006 * k))
    sway = r.uniform(-.25, .25)
    limbs.append((neck - [0, .1], np.array([sway, .12]), .10, .16, -.05))                  # the cloak behind
    return [(x + a[0] * high, y + a[1] * high, x + b[0] * high, y + b[1] * high, p * high, q * high, z + o * high) for a, b, p, q, o in limbs]


def carving(m, F, x0, x1, y0, y1, limbs, step, low=0.0):
    """Stone figures carved out of the board F: a surface over a grid, cut off where nothing stands out."""
    X, Y = np.meshgrid(np.arange(x0, x1 + step / 2, step), np.arange(y0, y1 + step / 2, step))
    H = np.full(X.shape, -1.0)
    for ax, ay, bx, by, p, q, z in limbs:
        dx, dy = bx - ax, by - ay
        t = np.clip(((X - ax) * dx + (Y - ay) * dy) / max(dx * dx + dy * dy, 1e-9), 0, 1)
        d = np.hypot(X - ax - t * dx, Y - ay - t * dy)
        rad = p + (q - p) * t
        fold = rad * .09 * np.sin((X * dy - Y * dx) / max(math.hypot(dx, dy), .1) * 5.5 / p) if .3 < p < 1.2 else 0
        H = np.where(d < rad, np.maximum(H, z + np.sqrt(np.maximum(rad * rad - d * d, 0)) + fold), H)
    solid = H > low
    H = np.maximum(H, low)
    gy, gx = np.gradient(H, step)
    N = -gx[..., None] * F.r - gy[..., None] * UP + F.n
    N /= np.linalg.norm(N, axis=2, keepdims=True)
    P = F.at(np.stack([X, Y], axis=-1), H)
    four = lambda A: np.stack([A[:-1, :-1], A[:-1, 1:], A[1:, 1:], A[1:, :-1]], axis=2)
    ok = four(solid).any(axis=2)
    m.quads(four(P)[ok], four(N)[ok], STONE)


# The four great groups of the Arc de Triomphe: who, how far to the right and up from the middle of the foot, how far in front, how tall, turned, tilted, mirrored. The first two of each are drawn in full.
GROUPS = {
    # Rude's Departure of 1792: the winged spirit of war cries out above the volunteers, a bearded chief and a youth in front.
    "departure": (("archangel", .35, 5.2, 1.3, 5.0, -18, 14, True), ("coat_worker", .1, .3, 2.1, 6.2, -20, 4, False), ("youth", -1.55, .0, 2.25, 5.5, 25, 0, False), ("hercules", 1.95, .1, 1.9, 5.8, -30, 0, True), ("push", -2.95, .2, 1.4, 5.4, 60, 6, False),
                  ("genius", 3.0, .0, 1.5, 4.6, -40, 0, True), ("knight", -2.2, 1.7, .5, 5.4, 25, 0, True), ("soldier", 1.2, 2.0, .6, 5.6, -20, 0, False), ("sabre", 2.7, 1.8, .4, 5.0, -15, 0, False), ("marshal", -.7, 2.2, .5, 5.4, 10, 0, False)),
    # Cortot's Triumph of 1810: Victory crowns the emperor, a city kneels before him, Fame flies above.
    "triumph": (("angel_trumpet", .0, 6.3, .7, 4.4, 10, -10, False), ("coat_wide", .2, .6, 1.9, 7.2, 0, 0, False), ("gown_raise", 2.2, .5, 1.6, 6.9, -35, -4, True), ("mourn_kneel", -1.9, .1, 2.3, 6.2, 50, 0, False), ("gown_step", -2.6, 1.2, .9, 6.2, 45, 0, False),
                ("seated_gown", 2.9, .0, 2.2, 4.6, -40, 0, True), ("youth", -1.3, 2.2, .3, 5.6, 25, 0, False), ("putto", -3.1, .0, 2.4, 4.8, 30, 0, False), ("knight", 1.4, 2.4, .1, 5.0, -10, 0, False)),
    # Etex's Resistance of 1814: a warrior between the father who holds his knees and the wife with a dead child; the spirit of the future above.
    "resistance": (("genius", -.2, 6.4, .9, 4.6, 0, 10, False), ("youth", .0, .5, 2.1, 7.0, 0, 0, False), ("mourn_kneel", -2.0, .1, 2.3, 5.8, 50, 0, False), ("mourn_bend", 2.1, .3, 1.9, 6.4, -40, 0, True), ("ride_marshal", .7, 2.0, -.3, 4.4, 50, 0, False),
                   ("seated_nude", 2.9, .0, 2.4, 4.4, -40, 0, True), ("saint", -2.9, .8, .9, 5.4, 40, 0, False), ("archangel", .6, 5.0, .2, 4.2, 0, -8, True)),
    # Etex's Peace of 1815: the warrior puts his sword away between a woman with children and a man who tames a bull; Minerva above.
    "peace": (("athena", .0, 4.7, .4, 4.6, 0, 0, False), ("marshal", .1, .4, 2.0, 6.9, 0, 0, False), ("seated_gown", -2.3, .1, 2.2, 5.8, 35, 0, False), ("putto", -1.0, .0, 2.8, 4.8, 20, 0, False), ("groom", 2.7, .3, 1.7, 5.4, -30, 0, True),
              ("lion_lie", 2.0, .0, 2.3, 4.2, 35, 0, False), ("gown_rest", -3.0, 1.0, .8, 5.8, 35, 0, False), ("thinker", 2.4, 2.0, .3, 5.2, -20, 0, False), ("putto", -3.4, .0, 2.4, 4.4, 40, 0, False)),
    # The groups of the Opera, a third as large.
    "dance": (("groom", .0, 2.2, .6, 7.0, 0, 0, False), ("caryatid", -1.6, .0, 1.8, 6.0, 35, -6, False), ("nymph_globe", 1.7, .0, 1.8, 6.0, -35, 6, False), ("gown_raise", -2.9, .6, .4, 5.6, 60, -6, False), ("gown_step", 2.9, .6, .4, 5.6, -60, 6, True), ("putto", .0, .0, 2.6, 4.6, 0, 0, False)),
    "poetry": (("angel", .0, 2.6, .2, 6.2, 0, 0, False), ("youth", -1.7, .0, 1.7, 6.0, 25, 0, False), ("gown_rest", 1.7, .0, 1.7, 6.0, -25, 0, False), ("nymph_urn", -.1, .4, 1.0, 6.4, 0, 0, False)),
    "music": (("archangel", .0, 3.0, .2, 5.4, 0, 0, False), ("seated_nude", -1.9, .0, 1.8, 6.2, 25, 0, False), ("seated_gown", 1.9, .0, 1.8, 6.2, -25, 0, True), ("gown_raise", .0, .5, 1.1, 6.6, 0, 0, False)),
    # Three for other houses, 11 m high as well: Art, Science and the like among their pupils.
    0: (("angel", .0, 3.4, .2, 6.0, 0, 0, False), ("seated_robe", .0, .4, 1.9, 7.0, 0, 0, False), ("youth", -2.7, .0, 1.5, 5.6, 35, 0, False), ("gown_step", 2.7, .0, 1.5, 5.6, -35, 0, True), ("putto", -1.5, .0, 2.6, 4.8, 15, 0, False), ("putto", 1.6, .0, 2.6, 4.8, -15, 0, True)),
    1: (("gown_raise", .0, 3.0, .6, 7.0, 0, 0, False), ("seated_gown", -1.8, .3, 1.9, 6.0, 25, 0, False), ("seated_nude", 1.9, .3, 1.9, 6.0, -25, 0, True), ("genius", -2.9, .0, 1.4, 4.6, 40, 0, False), ("putto", .1, .0, 2.7, 5.0, 0, 0, False), ("hercules", 2.9, .4, .8, 5.6, -30, 0, True)),
    2: (("victory", .0, 3.8, .2, 5.4, 0, 0, False), ("queen", .0, .5, 1.9, 6.8, 0, 0, False), ("nymph_urn", -2.4, .0, 1.6, 5.8, 30, 0, False), ("youth", 2.4, .0, 1.6, 5.8, -30, 0, True), ("mourn_kneel", -1.2, .0, 2.7, 4.6, 30, 0, False), ("putto", 1.4, .0, 2.7, 4.6, -20, 0, True)),
}


def group(m, F, x, y, kind, version="light"):
    """People of stone in front of each other, on a block 11 m high: x and y are the middle of its foot."""
    row = GROUPS[kind if kind in GROUPS else int(kind) % 3]
    rock = [(-3.5, 0), (3.5, 0), (3.2, 3.0), (2.4, 5.6), (1.3, 7.6), (-1.2, 7.8), (-2.6, 5.4), (-3.3, 2.8)]
    back = Polygon([(x + a, y + b) for a, b in rock])
    m.relief(F, back, 0, .75)
    m.relief(F, Polygon([(x + a * .96, y + min(b, 2.6)) for a, b in ((-3.4, 0), (3.4, 0), (3.0, 1.5), (1.0, 2.4), (-1.2, 2.2), (-3.0, 1.4))]), .7, 1.5)
    m.block(F, x - 3.7, x + 3.7, y - .3, y + .12, 0, 3.0)
    for k, (name, dx, up, z, high, turn, tilt, flip) in enumerate(row):
        figures.put(m, F, name, x + dx, y + up, z, high, STONE, turn=turn, tilt=tilt, flip=flip, version="whole" if version == "whole" and k < 3 else "light", behind=-.05)


def frieze(m, F, x0, x1, y0, y1, deep, step, luck, cast=None, version=None):
    """A long relief full of people. step: how fine it is, from .13 on for those one never sees from close by."""
    figures.relief(m, F, x0, x1, y0, y1, STONE, luck, cast or ("battle" if (y1 - y0) > 3.9 else "march" if luck % 2 else "fable"), version=version or ("tiny" if step < .13 or y1 - y0 > 2.6 else "mote"))


def arc(m, plans):
    W, D, H = 22.41, 11.10, 49.54                    # half its width, half its depth, its height
    w, spring, s, side_spring = 14.62, 21.88, 8.44, 14.46
    faces = [Frame((0, 0, 0), d).moved(z=e) for d, e in (((0, -1, 0), D), ((0, 1, 0), D), ((1, 0, 0), W), ((-1, 0, 0), W))]
    long, short = faces[:2], faces[2:]
    hole, low = round_top(w, spring + w / 2, 0, -2, 14), round_top(s, side_spring + s / 2, 0, -2, 10)
    for F in long:
        m.relief(F, box(-W, -2, W, 36.2).difference(hole), -1, 0, sides=False)
        m.relief(F, hole.buffer(1.0, join_style="mitre").difference(hole).intersection(box(-9, 21.9, 9, 40)), 0, .28)
        m.block(F, -.9, .9, spring + w / 2 - .1, 31.4, 0, .7)
    for F in short:
        m.relief(F, box(-D, -2, D, 36.2).difference(low), -1, 0, sides=False)
        m.relief(F, low.buffer(.7, join_style="mitre").difference(low).intersection(box(-9, 14.5, 9, 30)), 0, .22)
        m.block(F, -.6, .6, side_spring + s / 2 - .1, 20.0, 0, .5)
    # The passages.
    for d in ((1, 0, 0), (-1, 0, 0)):
        F = Frame((-w / 2 * d[0], 0, 0), d)
        m.relief(F, box(-D, -2, D, spring).difference(low), -1, 0, sides=False)
        m.ledge(F, -D, D, 20.2, 1.4, 0, .45)
        m.block(F, -D, -s / 2 - .01, -2, 1.4, 0, .3)
        m.block(F, s / 2 + .01, D, -2, 1.4, 0, .3)
        for e in (-1, 1):
            m.relief(F, box(e * 7.7 - 2.3, 4.5, e * 7.7 + 2.3, 18.5), 0, .05)
            for y in np.arange(5.2, 18, .52):                      # rows of names, too small to read
                m.block(F, e * 7.7 - 1.9, e * 7.7 + 1.9, y, y + .2, .05, .075)
    for d in ((0, 1, 0), (0, -1, 0)):
        F = Frame((0, -s / 2 * d[1], 0), d)
        for x0, x1 in ((-W, -w / 2), (w / 2, W)):
            m.relief(F, box(x0, -2, x1, side_spring), -1, 0, sides=False)
            m.ledge(F, x0, x1, 13.4, .9, 0, .3)
            m.block(F, x0, x1, -2, 1.4, 0, .25)
    tunnel(m, long[0], w, spring, -2 * D, 0, 9, 18)
    for F in short:
        tunnel(m, F, s, side_spring, -(W - w / 2), 0, 4, 12)
    # Outside, from the ground up.
    for k, F in enumerate(faces):
        half_ = W if k < 2 else D
        open_ = w / 2 if k < 2 else s / 2
        for x0, x1 in ((-half_, -open_), (open_, half_)):
            m.strip(F, x0 - (.5 if x0 < -half_ + .1 else 0), x1 + (.5 if x1 > half_ - .1 else 0), [(.5, -2), (.5, 1.5), (.25, 1.8), (.25, 4.4), (0, 4.7)])
            if k < 2:
                m.ledge(F, x0, x1, 20.2, 1.3, 0, .55)
        # Beam, frieze of figures, cornice on brackets.
        m.ledge(F, -half_, half_, 31.2, .9, 0, .35)
        m.relief(F, box(-half_, 32.1, half_, 33.0), 0, .15)
        frieze(m, F, -half_ + .1, half_ - .1, 33.05, 35.2, .12, .13, k, "march")
        m.strip(F, -half_ - 1.5, half_ + 1.5, [(0, 35.2), (.5, 35.4), (.6, 36.0), (1.6, 36.3), (1.7, 37.0), (1.5, 37.2), (-.6, 37.3)])
        n = int(half_ * 2 / 1.0)
        for x in (np.arange(n) + .5) * 2 * half_ / n - half_:
            m.block(F, x - .22, x + .22, 35.45, 36.05, .5, 1.35)
        # The storey above, with shields between flat pillars.
        a, back = half_ - .8, -.8
        m.relief(F, box(-a, 37.2, a, 46.4), back - 1, back, sides=False)
        m.ledge(F, -a, a, 37.2, 1.0, back, .3)
        n = 11 if k < 2 else 5
        for i in range(n):
            x = -a + (i + .5) * 2 * a / n
            shield(m, F, x, 41.6, back)
        for i in range(n + 1):
            x = min(max(-a + i * 2 * a / n, -a + .45), a - .45)
            m.block(F, x - .45, x + .45, 38.4, 45.2, back, back + .28)
        m.strip(F, -a - .7, a + .7, [(back, 45.2), (back + .3, 45.4), (back + .7, 46.0), (back + .75, 46.5), (back - .5, 46.6)])
        # The parapet with its palm leaves.
        m.relief(F, box(-a, 46.5, a, 48.6), back - .8, back - .1)
        n = int(2 * a / 1.25)
        for i in range(n):
            x = -a + (i + .5) * 2 * a / n
            m.relief(F, Polygon([(x - .42, 48.6), (x + .42, 48.6), (x + .5, 49.1), (x + .25, 49.45), (x, H), (x - .25, 49.45), (x - .5, 49.1)]), back - .45, back - .15, back=True)
            m.buds(F.at([x, 47.5], back - .1), np.array([.3, .3, .5]))
    floor(m, box(-W - .2, -D - .2, W + .2, D + .2), 36.9, 37.15, STONE)
    floor(m, box(-W + 1.5, -D + 1.5, W - 1.5, D - 1.5), 46.2, 46.6, STONE)
    for F in SIDES:                                               # the inner side of the parapet
        half_, d = (W - 1.7, D - 1.7) if abs(F.n[1]) > .5 else (D - 1.7, W - 1.7)
        m.relief(Frame(F.n * d, -F.n), box(-half_, 46.5, half_, 48.6), -.1, 0, sides=False)
    hall(m, -4, 4, -3, 3, 46.6, 2.4)
    # Sculpture: the four groups, a relief above each, winged figures beside the arch.
    for i, F in enumerate(long):
        for e in (-1, 1):
            x = e * (w / 2 + (W - w / 2) / 2)
            group(m, F, x, 6.4, ((("triumph", "departure"), ("peace", "resistance"))[i][e > 0]), "whole")
            m.block(F, x - 3.9, x + 3.9, -2, 4.8, 0, 2.9)
            m.relief(F, box(x - 4.6, 23.2, x + 4.6, 28.0), 0, .2)
            m.relief(F, box(x - 4.9, 22.9, x + 4.9, 28.3).difference(box(x - 4.6, 23.2, x + 4.6, 28.0)), 0, .4)
            frieze(m, F.moved(z=.2), x - 4.5, x + 4.5, 23.3, 27.9, .25, .15, i * 2 + e + 21, "battle")
            figures.put(m, F, "victory" if i else "angel_trumpet", e * 6.9, 25.2, .85, 4.4, STONE, turn=-e * 20, tilt=-e * 40, flip=e > 0, version="light", behind=0.0)                # Fame, along the arch
    for i, F in enumerate(short):
        m.relief(F, box(-9.4, 23.2, 9.4, 28.0), 0, .2)
        m.relief(F, box(-9.7, 22.9, 9.7, 28.3).difference(box(-9.4, 23.2, 9.4, 28.0)), 0, .4)
        frieze(m, F.moved(z=.2), -9.3, 9.3, 23.3, 27.9, .25, .15, i + 50, "battle")
    # The tomb below the arch, with its flame, and the bollards with chains around.
    U = Frame((0, 0, 0), (0, -1, 0))
    floor(m, box(-1.1, -7.4, 1.1, -5.2), 0, .16, DARK)
    m.lathe((0, -6.2, .16), [(.75, 0), (.7, .1), (.25, .14), (.2, .05)], 14, GOLD)
    m.buds((0, -6.2, .45), np.array([.12, .12, .34]), GOLD)
    return shapely.union_all([box(x0, y0, x1, y1) for x0, x1 in ((-W, -w / 2), (w / 2, W)) for y0, y1 in ((-D, -s / 2), (s / 2, D))]).buffer(.4, join_style="mitre")


def shield(m, F, x, y, z):
    """A round shield with a name on it."""
    disc = Point(x, y).buffer(1.2, 6)
    m.relief(F, disc, z, z + .18)
    m.relief(F, disc.difference(Point(x, y).buffer(.95, 6)), z + .18, z + .3)
    m.block(F, x - .7, x + .7, y - .12, y + .12, z + .18, z + .24)


# --- Tour Montparnasse ----------------------------------------------------------------------------------

def montparnasse(m, s):
    """Two shallow bows meeting at pinched ends. The lift core and the landing pad rise above the office floors."""
    # From the plan and the laser scan. The ground-floor lobby is recessed behind the supporting piers.
    half = [(-31, -13), (-23, -15.8), (-15.5, -17.9), (-7.8, -19.1), (0, -19.5),
            (7.8, -19.1), (15.5, -17.9), (23, -15.8), (31, -13), (26.5, -2)]
    plan = Polygon(half + [(-x, -y) for x, y in half])
    near = m.part == 0
    floor(m, plan, 6.4, 7.1, IRON)
    floor(m, plan, 199.5, 202, IRON)
    floor(m, plan.buffer(-2), 201.9, 206, SMOKE)
    floor(m, box(-21, -11, 21, 11), 205.9, 208.7, IRON)
    floor(m, Point(0, 0).buffer(11, 8), 208.7, 209, LEAD)
    if near:
        for x in (-19, 19):
            m.lathe((x, 0, 208.7), [(.19, 0), (.19, 2.2), (.07, 2.2), (.07, 3.8), (0, 3.8)], 6, ALUMINIUM)
    piers = []
    ring = np.array(plan.exterior.coords)
    for i, (p, q) in enumerate(zip(ring, ring[1:])):
        F, w = between(p, q)
        a = w / 2
        end = i % len(half) >= 8
        # The blind service strips at both ends break up the windows. The continuous bands between storeys
        # share their edges with the panes, so they don't flicker in distant views.
        if near and not end:
            levels = np.linspace(7.1, 199.5, 57)
            for h, top in zip(levels, levels[1:]):
                m.strip(F, -a, a, [(0, h), (0, h + 1.28)], IRON)
                m.strip(F, -a, a, [(0, h + 1.28), (0, top)], SMOKE)
            for x in np.linspace(-a, a, 6)[:-1]:
                m.block(F, x - .065, x + .065, 7, 200, -.06, .16, ALUMINIUM)
        else:
            m.strip(F, -a, a, [(0, 7.1), (0, 199.5)], IRON if end else SMOKE)
        piers.append(Polygon([F.at([u, 0], v)[:2] for u, v in ((-a, -1.25), (-a + .85, -1.25), (-a + .85, .08), (-a, .08))]))
        if near:
            m.block(F, -a, -a + .85, -6, 6.5, -1.25, .08, IRON)
            for x in np.linspace(-a, a, 5)[1:-1]:
                m.block(F, x - .06, x + .06, -.5, 6.5, -1.15, -.96, ALUMINIUM)
            m.block(F, -a, a, 3.7, 3.95, -1.2, -.8, ALUMINIUM)
    lobby = plan.buffer(-1.1, join_style="mitre")
    floor(m, lobby, -6, 6.5, GLASS)
    return shapely.union_all([lobby, *piers])


# --- Parc Monceau ---------------------------------------------------------------------------------------

def rotonde(m, s):
    """Ledoux's toll pavilion on the boulevard de Courcelles. The two paths into the park run either side of the steps."""
    zero = (0, 0, 0)
    m.lathe(zero, [(7.85, -1.5), (7.85, .23), (7.55, .23), (7.55, .43), (7.25, .43), (7.25, .63), (0, .63)], 40, STONE, True)
    m.lathe(zero, [(4.94, .6), (4.94, 10.3)], 32)
    # Sixteen Doric columns and the heavy entablature with the terrace behind it.
    for i in range(16):
        a = i * math.pi / 8
        m.lathe((6.72 * math.cos(a), 6.72 * math.sin(a), 0),
                [(.5, .61), (.5, .88), (.43, .96), (.36, 5.94), (.47, 6.06), (.54, 6.26), (.54, 6.44)], 10)
        F = Frame(zero, (math.cos(a + math.pi / 16), math.sin(a + math.pi / 16), 0))
        bottom = .65 if i % 4 == 0 else 1.56
        m.block(F, -.65, .65, bottom, 5.12, 4.83, 4.97, DARK)
        m.block(F, -.54, .54, bottom + .12, 5, 4.94, 5.0, GLASS)
        m.block(F, -.04, .04, bottom, 5, 4.98, 5.03, IRON)
        if i % 2 == 0:
            m.block(F, -.77, .77, 8.19, 9.84, 4.81, 5.01, GLASS)
            m.block(F, -.04, .04, 8.19, 9.84, 4.98, 5.06, IRON)
            m.block(F, -.9, .9, 8.04, 8.19, 4.8, 5.16)
    m.lathe(zero, [(4.9, 6.39), (7.25, 6.39), (7.25, 7.24), (7.69, 7.43), (7.69, 7.65), (4.9, 7.65)], 40, STONE, True)
    m.lathe(zero, [(4.92, 10), (5.25, 10.23), (5.25, 10.57), (4.93, 10.57)], 32, STONE, True)
    m.lathe(zero, [(5, 10.55), (4.86, 11.6), (4.35, 12.75), (3.4, 13.82), (2.18, 14.72), (.8, 15.26), (0, 15.36)], 32, LEAD)
    m.lathe(zero, [(.45, 15.1), (.45, 15.56), (.17, 15.68), (.14, 16.02), (0, 16.17)], 10, IRON)
    return Point(0, 0).buffer(7.45, quad_segs=8)


def naumachie(m, s):
    """The ruined colonnade around the rounded end of the pond. Its base sits just outside the stone rim."""
    angles = np.radians(np.linspace(-62, 115, 28))
    arc = np.column_stack([np.cos(angles), np.sin(angles)]) * 13.35
    base = LineString(arc).buffer(.48, cap_style="square", join_style="mitre")
    floor(m, base, -1.6, .38, STONE)
    for i, (x, y) in enumerate(arc):
        shaft = [(.37, .36), (.37, .61), (.3, .7), (.25, 4.85), (.32, 5.13), (.45, 5.27), (.45, 5.47)]
        if i in (0, 19, 27):
            shaft = shaft[:3] + [(.27, 1.85), (0, 1.96)]
        m.lathe((x, y, 0), shaft, 8, STONE)
    for section in (arc[1:19], arc[20:27]):
        lintel = LineString(section)
        floor(m, lintel.buffer(.39, cap_style="square", join_style="mitre"), 5.46, 5.98, STONE)
        floor(m, lintel.buffer(.49, cap_style="square", join_style="mitre"), 5.98, 6.12, STONE)
    return base


# --- All of them ----------------------------------------------------------------------------------------

#         middle, direction of the front (degrees from the east), level of the ground, houses of the survey they replace
PLACES = {
    "rotonde": (649328.54, 6864692.24, 0, 44.32, ("0000000245173441",)),
    "naumachie": (649456.3, 6864680.54, 0, 45.37, ()),
    "eiffel": (648237.8, 6862255.5, 45.0, 33.9, ()),
    "montparnasse": (650237.9, 6860443.05, 49.4, 52.0, ("0000000241929410",)),
    "arc": (648292.45, 6863980.55, 63.4, 58.7, ())}
SIMPLE = {"eiffel": 420.0, "montparnasse": 550.0}


def build(name, homes, survey, part=0):
    """part 1: the simple version."""
    return PA.placed(PLACES[name], globals()[name], homes, survey, part)
