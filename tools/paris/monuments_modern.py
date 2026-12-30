"""Buildings of the 20th century for bake.py: Perret's Palais d'Iéna and the campus of Jussieu.

Ground plans and heights are those of the register and the laser scan, fronts are read from photos. Local coordinates (m): u and v as said for each building, z up from the ground.
"""
import math

import numpy as np
import shapely
from shapely.geometry import LineString, Point, Polygon, box

import fronts as FR
import louvre as LV
import monuments_west as MW
import palaces as PA
import villette as VI
from churches import BLUE, between
from fronts import front, letters, slab
from monuments import ROSE, SCARLET
from monuments_south import CONCRETE
from monuments_west import offices, shell
from notre_dame import DARK, GLASS, IRON, LEAD, STONE, UP, Frame
from palaces import FLAT
from towers import ALUMINIUM, SMOKE

USES = (FR, MW, VI)


# --- Palais d'Iéna, Perret 1937 -----------------------------------------------------------------------------------------------------------------------

def claustra(m, F, x0, x1, y0, y1, cell=.62, z=0.0, finish=CONCRETE):
    """A lattice of cast triangles, dark behind."""
    n, k = max(int(round((x1 - x0) / cell)), 1), max(int(round((y1 - y0) / cell)), 1)
    w, h, e = (x1 - x0) / n, (y1 - y0) / k, .055
    m.relief(F, box(x0, y0, x1, y1), z, z + .02, DARK, sides=False)
    q = []
    for j in range(k):
        y = y0 + j * h
        for i in range(n):                                                                  # a triangle on its tip in the middle of each cell, and the bars around it
            x = x0 + i * w
            a, b, c = (x + e, y + h - e), (x + w - e, y + h - e), (x + w / 2, y + e)
            q += [(a, c), (c, b)]
        q.append(((x0, y + h), (x1, y + h)))
    q += [((x0 + i * w, y0), (x0 + i * w, y1)) for i in range(n + 1)] + [((x0, y0), (x1, y0))]
    a, b = np.array([p for p, _ in q], float), np.array([p for _, p in q], float)
    d = (b - a) / np.hypot(*(b - a).T)[:, None]
    s = np.column_stack([-d[:, 1], d[:, 0]]) * e
    front_ = np.stack([a - s, b - s, b + s, a + s], axis=1)
    put = lambda c, t: F.at(c, np.full(c.shape[:2], t))
    m.quads(put(front_, z + .16), np.tile(F.n, (len(q), 1)), finish)
    for side in (-1, 1):                                                                     # their inner sides
        c = np.stack([a + s * side, b + s * side], axis=1)
        o = put(c, z + .02), put(c, z + .16)
        quad = np.stack([o[0][:, 0], o[0][:, 1], o[1][:, 1], o[1][:, 0]], axis=1)
        n_ = (s / e * side)[:, :1] * F.r + (s / e * side)[:, 1:] * UP
        m.quads(quad if side < 0 else quad[:, ::-1], n_, finish)


def iena(m, plans):
    """A rotunda of columns that widen upwards, a square hall behind it and two wings along the avenues. u points to the Place d'Iéna, v to the left of whoever looks out of the door."""
    whole = shapely.union_all(list(plans.values()))
    c, r = np.array([1.3, 0.0]), 20.1
    round_ = Point(*c).buffer(r + .05, quad_segs=24)
    hall = box(-24.6, -16.2, 4.6, 16.2)
    body = whole.difference(round_).difference(hall).buffer(-.2).buffer(.2, join_style="mitre")
    top, cornice = 17.2, 13.3

    def wall_(a, b, over, high, n):
        l = float(np.hypot(*(b - a)))
        k = int(round(l / 2.95)) if l > 5 else 0
        glazed = [i for i in range(k) if i % 4 != 1]
        F, _ = between(a, b)
        front(m, a, b, dict(bays=k, rows=[*(dict(y=y, high=h, wide=2.0, fill="iron", frame=.14, only=glazed, deep=.3) for y, h in ((.9, 2.7), (4.9, 3.3), (9.3, 2.7))), dict(y=15.0, high=.85, wide=1.7, fill="iron", frame=.1, sill=False)],
            order=[(-.6, cornice, .62, .42, "strip")], ledges=[(cornice, .95, .85), (top - .55, .55, .6)], finish=ROSE, trim=CONCRETE), high, -4.5)
        m.relief(F, box(-l / 2, cornice - .75, l / 2, cornice), 0, .3, CONCRETE)
        m.relief(F, box(-l / 2, cornice + .9, l / 2, 14.7), 0, .06, CONCRETE)
        m.relief(F, box(-l / 2, -4.5, l / 2, .55), 0, .5, CONCRETE)
        for i in range(k):
            if i not in glazed:
                x = -l / 2 + (i + .5) * l / k
                claustra(m, F, x - .95, x + .95, .75, cornice - 1.0)

    def upper(a, b, over, high, n):                                                            # the hall above the roofs, with a band of small windows
        front(m, a, b, dict(pitch=2.7, rows=[dict(y=18.6, high=1.0, wide=1.6, fill="iron", frame=.1, sill=False)], order=[(17.0, 21.2, .4, .16, "strip")], ledges=[(high - .7, .7, .55)], finish=CONCRETE, trim=CONCRETE), high, 12.0 if over is None else over)

    shell(m, [(hall, 21.9, FLAT, upper), (body, top, FLAT, wall_)])
    for g in shapely.get_parts(hall.buffer(-2.2, join_style="mitre")):                         # fields of glass bricks on its roof
        for x in np.linspace(-19.5, -.5, 4):
            for y in np.linspace(-11, 11, 5):
                m.relief(Level(x, y, 21.9), box(-1.9, -1.8, 1.9, 1.8), 0, .35, SMOKE)
    # The rotunda: a wall set back behind twelve columns.
    n, step = 11, math.radians(17.8)
    at = lambda a, q: c + q * np.array([math.cos(a), math.sin(a)])
    for k in range(n):
        a0, a1 = (k - n / 2) * step, (k + 1 - n / 2) * step
        F, l = between(at(a0, 17.5), at(a1, 17.5))
        door = box(-1.6, 0, 1.6, 6.1)
        m.relief(F, box(-l / 2, -2.5, l / 2, 11.0).difference(door), -.3, 0, ROSE)
        m.relief(F, door, -.3, -.28, SMOKE, sides=False)
        VI.grid(m, F, -1.55, 1.55, 0, 6.05, 4, 4, .05, IRON, -.2)
        m.relief(F, box(-1.95, 0, 1.95, 9.35).difference(shapely.union_all([door, box(-1.6, 6.5, 1.6, 9.1)])), 0, .16, CONCRETE)
        m.relief(F, box(-1.6, 6.5, 1.6, 9.1), 0, .05, LV.PAINT)
        m.block(F, -l / 2, l / 2, 9.35, 9.6, 0, .2, CONCRETE)
        claustra(m, F, -l / 2, l / 2, 9.6, 10.7)
        m.block(F, -l / 2, -l / 2 + .3, 0, 9.4, 0, .16, CONCRETE)
        m.block(F, l / 2 - .3, l / 2, 0, 9.4, 0, .16, CONCRETE)
    for k in range(n + 1):
        p = at((k - n / 2) * step, 19.15)
        q = np.linspace(0, 2 * np.pi, 33)[:-1]
        flutes = np.where(np.arange(32) % 2, .93, 1.0)
        rings = [(np.column_stack([p[0] + rad * flutes * np.cos(q), p[1] + rad * flutes * np.sin(q)]), z) for rad, z in ((.43, -1.0), (.43, 0), (.62, 9.7), (.72, 10.75))]
        for (g0, z0), (g1, z1) in zip(rings[:-1], rings[1:]):
            i, j = np.arange(32), (np.arange(32) + 1) % 32
            pts = np.stack([np.column_stack([g0[i], np.full(32, z0)]), np.column_stack([g0[j], np.full(32, z0)]), np.column_stack([g1[j], np.full(32, z1)]), np.column_stack([g1[i], np.full(32, z1)])], axis=1)
            d = pts.mean(axis=1) - [*p, 0]
            m.quads(pts, np.column_stack([d[:, :2] / np.hypot(*d[:, :2].T)[:, None], np.full(32, -.03)]), CONCRETE)
    o = (*c, 0)
    m.lathe(o, [(17.4, 10.75), (19.65, 10.75), (19.7, 11.05), (19.9, 11.1), (19.9, 12.0), (20.2, 12.1), (20.7, 12.35), (20.75, 12.7), (20.0, 12.75), (20.0, 12.55), (15.6, 12.6)], 72, CONCRETE)
    m.lathe(o, [(15.6, 12.4), (15.6, 14.0), (16.1, 14.15), (16.2, 14.6), (15.5, 14.65), (15.4, 14.5), (14.8, 14.6)], 64, CONCRETE)
    m.lathe(o, [(14.9, 14.5), (5.4, 19.0), (5.4, 19.5), (0, 19.6)], 64, LEAD)
    for k in range(6):                                                                       # rings of glass bricks in the dome
        q = 13.6 - k * 1.45
        z = 14.5 + (14.9 - q) / 9.5 * 4.5
        m.lathe(o, [(q, z + .06), (q - .7, z + .06 + .7 / 9.5 * 4.5)], 64, SMOKE)
    text = "CONSEIL ECONOMIQUE ET SOCIAL"
    for k, ch in enumerate(text):                                                            # its name follows the curve of the beam
        a = (k - (len(text) - 1) / 2) * math.radians(2.35)
        d = np.array([math.cos(a), math.sin(a), 0])
        G = Frame((*(c + d[:2] * 19.9), 0), d)
        if ch != " ":
            letters(m, G, ch, 0, 11.25, .55, 0, .05, .12, IRON)
    flag(m, (c[0], c[1], 19.6), 8.0, (0, 1))
    for s in (-1, 1):
        flag(m, (31.0, s * 17.0, -1.5), 14.0, (0, 1), 1.0)
    floor = Point(*c).buffer(21.2, quad_segs=24).difference(box(-60, -60, -1.0, 60))
    slab(m, floor, .02, CONCRETE)
    m.lathe(o, [(21.2, -2.5), (21.2, .02)], 72, CONCRETE)
    return shapely.union_all([whole, round_]).buffer(.01).difference(box(0, -30, 60, 30).difference(Point(*c).buffer(17.6, quad_segs=16))).union(
        shapely.union_all([Point(*at((k - n / 2) * step, 19.15)).buffer(.55, quad_segs=2) for k in range(n + 1)]))


class Level(Frame):
    """A board that lies on a roof, face up."""
    def __init__(self, x, y, z):
        self.o, self.n, self.r = np.array([x, y, z], float), np.array([0, 0, 1.0]), np.array([1.0, 0, 0])

    def at(self, xy, z):
        xy = np.asarray(xy, float)
        return self.o + xy[..., :1] * self.r + xy[..., 1:2] * np.array([0, 1.0, 0]) + np.asarray(z, float)[..., None] * self.n


def flag(m, at, high, along, size=1.4):
    """The tricolour on a white pole, hanging in soft folds."""
    at, d = np.array(at, float), np.array([*along, 0], float) / math.hypot(*along)
    m.lathe(at, [(.09, 0), (.05, high), (.09, high + .02), (0, high + .14)], 6, LV.PAINT)
    w, h = 1.5 * size, size
    n = np.cross(UP, d)
    for k, tone in enumerate((BLUE, LV.PAINT, SCARLET)):
        x = np.linspace(k / 3, (k + 1) / 3, 4) * w
        fold = .12 * np.sin(x * 4.2)
        p = at + UP * (high - .1) + x[:, None] * d + fold[:, None] * n - UP * (x[:, None] * .35)
        q = p - UP * h
        quads_ = np.stack([q[:-1], q[1:], p[1:], p[:-1]], axis=1)
        m.quads(quads_, np.tile(-n, (3, 1)), tone)
        m.quads(quads_[:, ::-1], np.tile(n, (3, 1)), tone)


# --- Jussieu, Albert 1964-1972 ---------------------------------------------------------------------------------------------------------------------------

U = [-209.2 + 63 * k for k in range(6)]                                                      # the middles of the bars both ways, with a round staircase where they cross
V = [47.0 - 51 * k for k in range(5)]
HALF = 9.0
MISSING = {("u", 1, 3), ("u", 2, 3), ("v", 2, 2), ("v", 2, 3), ("u", 3, 0), ("u", 4, 0), ("v", 4, 0), ("v", 5, 0), ("u", 4, 1), ("u", 4, 2), ("v", 5, 1), ("v", 5, 2)}     # never built: the court of the tower and the corner in the east
OPEN = {("u", 2, 2), ("u", 3, 2), ("u", 1, 4), ("u", 2, 4), ("u", 3, 4), ("v", 1, 2), ("v", 1, 3), ("v", 3, 2), ("v", 3, 3), ("v", 4, 2), ("u", 3, 3)}   # on the raised yard: one walks between their pillars
SLAB, ROOF = 7.4, 26.2


def bars_():
    """{(way, i, j): rectangle} of the bars, and {(i, j)} of the crossings that touch one."""
    out = {("u", i, j): box(U[i] + HALF, V[j] - HALF, U[i + 1] - HALF, V[j] + HALF) for i in range(5) for j in range(5)}
    out |= {("v", i, j): box(U[i] - HALF, V[j + 1] + HALF, U[i] + HALF, V[j] - HALF) for i in range(6) for j in range(4)}
    out = {k: g for k, g in out.items() if k not in MISSING}
    nodes = {q for w, i, j in out for q in (((i, j), (i + 1, j)) if w == "u" else ((i, j), (i, j + 1)))}
    return out, nodes


def jussieu(m, plans):
    """The grid of steel bars on pillars, their round staircases, the tower in the middle and the long bars along the quay and Rue Cuvier. u to the south-east, along the quay; v to the north-east."""
    bars, nodes = bars_()
    squares = {(i, j): box(U[i] - HALF, V[j] - HALF, U[i] + HALF, V[j] + HALF) for i, j in nodes}
    grid = shapely.union_all([*bars.values(), *squares.values()]).buffer(.01, join_style="mitre").buffer(-.01, join_style="mitre")
    closed = [g for k, g in bars.items() if k not in OPEN]
    shut = shapely.union_all([*closed, *(g for (i, j), g in squares.items() if not any(k in OPEN for k in (("u", i, j), ("u", i - 1, j), ("v", i, j), ("v", i, j - 1))))]).buffer(.01, join_style="mitre")
    LV.flat(m, grid, ROOF + .3)
    slab(m, grid, SLAB, CONCRETE, up=False)
    cuts_u, cuts_v = sorted([u + e * HALF for u in U for e in (-1, 1)]), sorted([v + e * HALF for v in V for e in (-1, 1)])
    for g in shapely.get_parts(shapely.geometry.MultiPolygon([grid]) if grid.geom_type == "Polygon" else grid):
        g = shapely.geometry.polygon.orient(g, 1.0)
        for ring in (g.exterior, *g.interiors):
            c = np.array(ring.simplify(.05).coords)
            for a, b in zip(c[:-1], c[1:]):
                l = np.hypot(*(b - a))
                if l < 1:
                    continue
                d = (b - a) / l
                axis = 0 if abs(d[0]) > .5 else 1
                t = sorted({0.0, l, *(abs(q - a[axis]) for q in (cuts_u if axis == 0 else cuts_v) if min(a[axis], b[axis]) + 1 < q < max(a[axis], b[axis]) - 1)})
                for t0, t1 in zip(t[:-1], t[1:]):
                    side(m, a + d * t0, a + d * t1, shut)
    for (w, i, j), g in bars.items():                                                        # pillars, and what stands on the roofs
        x0, y0, x1, y1 = g.bounds
        long_ = np.linspace(3.5, 41.5 if w == "u" else 29.5, 6 if w == "u" else 5)
        if (w, i, j) in OPEN:
            for t in long_:
                for e in (-1, 1):
                    m.lathe((x0 + t, (y0 + y1) / 2 + e * 6.9, 0) if w == "u" else ((x0 + x1) / 2 + e * 6.9, y0 + t, 0), [(.36, -.5), (.36, SLAB)], 10, CONCRETE)
        for q in (.27, .7):
            c = (x0 + (x1 - x0) * q, (y0 + y1) / 2 + 2) if w == "u" else ((x0 + x1) / 2 - 2, y0 + (y1 - y0) * q)
            f = box(c[0] - (5 if w == "u" else 2), c[1] - (2 if w == "u" else 5), c[0] + (5 if w == "u" else 2), c[1] + (2 if w == "u" else 5))
            shell(m, [(f, ROOF + 2.2, FLAT, lambda a, b, over, top, n: MW.blank(m, a, b, ROOF, top, LEAD, 0))])
    for i, j in nodes:
        o = (U[i], V[j], 0)
        m.lathe(o, [(6.0, -1.0), (6.0, 30.3), (5.8, 30.4), (5.8, 30.2), (0, 30.25)], 28, CONCRETE)
        for z in np.arange(27.5, 30, 1.1):
            m.lathe(o, [(6.03, z), (6.03, z + .35)], 28, SMOKE)
    tower(m)
    # The bars of 1960 along the quay and Rue Cuvier, white and with rows of windows.
    long_bars = [(plans[k], h) for k, h in (("0000000241932708", 31.4), ("0000000241938182", 31.4), ("0000000241932707", 31.4)) if k in plans]
    both = shapely.union_all([g for g, _ in long_bars]).buffer(.3, join_style="mitre").buffer(-.3, join_style="mitre")
    def white(a, b, over, top, n):
        l = float(np.hypot(*(b - a)))
        if over is not None:
            offices(m, a, b, over + .5, top, 3.4, 2.4, .9, LV.PAINT, SMOKE, .1, LV.PAINT)
        elif l < 11.5:                                                                        # its narrow ends are walls
            front(m, a, b, dict(bays=1 if l > 4 else 0, rows=[dict(y=y, high=1.4, wide=1.0, fill="iron", sill=False, frame=.05) for y in np.arange(1.2, 28, 3.72)], finish=LV.PAINT, trim=LV.PAINT), top, -1.5)
        else:
            offices(m, a, b, -1.5, top, 3.72, 1.55, 1.25, LV.PAINT, SMOKE, .22, LV.PAINT)
    core = shapely.union_all([box(-119, 137.0, 140, 148.5), box(146, -50, 156, 100)]).intersection(both)
    shell(m, [(core, 34.6, FLAT, white), (both.difference(core), 31.2, FLAT, white)])
    # Lecture halls in the courts: low, with flat roofs.
    halls = [(k, h) for k, h in (("0000002496152794", 4.4), ("0000002496152809", 6.6), ("0000002496152830", 5.4), ("0000002496152882", 3.9), ("0000002496152910", 6.8), ("0000002496152937", 6.8), ("0000000253243656", 7.0)) if k in plans]
    for k, h in halls:
        g = plans[k].minimum_rotated_rectangle.buffer(-.2, join_style="mitre")
        if h < 5 and abs(g.centroid.x - 11) < 3:
            h += 3.6                                                                          # this one stands on the raised yard
        shell(m, [(g, h, FLAT, lambda a, b, over, top, n: front(m, a, b, dict(pitch=2.4, rows=[dict(y=top - 1.7, high=.9, wide=1.9, fill="iron", sill=False, frame=.05)], ledges=[(top - .45, .45, .2)], finish=CONCRETE, trim=CONCRETE), top, -1.5))])
    dome = plans.get("0000002496152869")
    if dome is not None:
        c = dome.centroid.coords[0]
        m.lathe((*c, 0), [(9.8, -1), (9.8, 3.6), (10.1, 3.7), (10.1, 4.2), (9.6, 4.25), (1.5, 8.6), (0, 8.7)], 32, CONCRETE)
    stands = [shut, both, Point(U[2], V[3]).buffer(8.3, quad_segs=1), *[plans[k] for k, _ in halls], *([dome] if dome is not None else [])]
    stands += [Point(U[i], V[j]).buffer(6.05, quad_segs=5) for i, j in nodes]
    for (w, i, j), g in bars.items():
        if (w, i, j) in OPEN:
            x0, y0, x1, y1 = g.bounds
            for t in np.linspace(3.5, 41.5 if w == "u" else 29.5, 6 if w == "u" else 5):
                stands += [box(*(np.array(p) - .33), *(np.array(p) + .33)) for e in (-1, 1) for p in [(x0 + t, (y0 + y1) / 2 + e * 6.9) if w == "u" else ((x0 + x1) / 2 + e * 6.9, y0 + t)]]
    return shapely.union_all(stands).buffer(.01)


def side(m, a, b, shut):
    """One side of a bar or of a crossing: five floors behind a screen of posts, over pillars. shut: where the two floors below are closed with glass."""
    F, l = between(a, b)
    grey = VI.CANVAS
    if shut.buffer(-.3).intersects(Point(*(F.at([0, 0], -1.0)[:2]))):
        m.relief(F, box(-l / 2, -1.5, l / 2, SLAB), -.82, -.8, SMOKE, sides=False)
        m.block(F, -l / 2, l / 2, -1.5, .5, -.9, -.6, CONCRETE)
        m.block(F, -l / 2, l / 2, 3.5, 3.95, -.9, -.15, CONCRETE)
        k = max(int(l / 2.5), 1)
        for x in np.linspace(-l / 2, l / 2, k + 1)[1:-1]:
            m.block(F, x - .04, x + .04, .5, SLAB, -.8, -.68, ALUMINIUM)
        for x in np.linspace(-l / 2 + 3.5, l / 2 - 3.5, 6 if l > 40 else 5 if l > 20 else 3):
            m.lathe(F.at([x, 0], -.45), [(.33, -1.5), (.33, SLAB)], 8, CONCRETE)
    m.quads([F.at(np.array([[-l / 2, SLAB], [l / 2, SLAB], [l / 2, SLAB], [-l / 2, SLAB]]), np.array([0, 0, -.9, -.9]))], [-UP], CONCRETE)
    offices(m, a, b, SLAB, ROOF, 3.76, 1.5, 1.3, LV.PAINT, SMOKE, .28, grey)
    m.block(F, -l / 2, l / 2, SLAB - .02, SLAB + .5, 0, .3, grey)
    for e in (-1, 1):                                                                        # a joint of concrete where bar and crossing meet
        m.block(F, *sorted((e * l / 2, e * (l / 2 - .35))), SLAB, ROOF + .7, 0, .34, CONCRETE)


def tower(m):
    """The central tower: 90 m of aluminium and glass on a base set back. It stands at an angle to the grid."""
    o, half, low, top = np.array([U[2] + .1, V[3] - .3]), 11.0, 12.0, 88.6
    c = [o + half * 1.4142 * np.array([math.cos(a), math.sin(a)]) for a in np.arange(4) * np.pi / 2]
    shape = Polygon(c)
    inner = Polygon([o + 7.8 * 1.4142 * np.array([math.cos(a), math.sin(a)]) for a in np.arange(4) * np.pi / 2])
    slab(m, shape, low, CONCRETE, up=False)
    shell(m, [(inner, low, FLAT, lambda a, b, over, t, n: MW.blank(m, a, b, 3.0, t, CONCRETE, 0))])
    for a, b in zip(c, c[1:] + c[:1]):
        offices(m, a, b, low, top, 3.33, 1.22, .8, MW.PANE, SMOKE, .14, ALUMINIUM)
        F, l = between(a, b)
        for x in np.linspace(-l / 2 + 1.2, l / 2 - 1.2, 5):
            m.block(F, x - .45, x + .45, 3.0, low, -1.4, -.5, CONCRETE)
        m.block(F, -l / 2, l / 2, low - .3, low + .6, 0, .2, ALUMINIUM)
        m.relief(F, box(-l / 2, top + .7, l / 2, top + 4.2), -.6, -.5, ALUMINIUM)
        for x in np.arange(-l / 2 + .4, l / 2, .8):
            m.block(F, x - .05, x + .05, top + .7, top + 4.2, -.5, -.3, VI.CANVAS)
        m.block(F, -.3 - l / 2, l / 2 + .3, top + 4.1, top + 4.5, -.7, .05, ALUMINIUM)
    LV.flat(m, shape, top + 4.2)
    shell(m, [(Polygon([o + 5.0 * np.array(q) for q in ((1, 0), (0, 1), (-1, 0), (0, -1))]), top + 6.5, FLAT, lambda a, b, over, t, n: MW.blank(m, a, b, top + 4, t, ALUMINIUM, 0))])
    m.lathe((*o, top + 6.4), [(.25, 0), (.12, 5.0), (.03, 9.0)], 6, LV.PAINT)


#       place, direction of u, height of its ground, ids of the houses it replaces
PLACES = {
    "iena": (648092.9, 6862892.4, 37.8, 49.4, ("0000000245171443",)),
    "jussieu": (652836.0, 6860965.0, -46.2, 33.9, ("0000000241932202", "0000000241932549", "0000000241932550", "0000000241932551", "0000000241932552", "0000000241932553", "0000000241932554", "0000000241932556", "0000000241938182", "0000000241938183",
        "0000000241932707", "0000000241932708", "0000000356564021", "0000000356564080", "0000000356564110", "0000000253243656", "0000002496152794", "0000002496152809", "0000002496152830", "0000002496152869", "0000002496152882", "0000002496152910", "0000002496152937",
        "0000002496152867", "0000000316905338"))}


def build(name, homes, survey, part=None):
    return PA.placed(PLACES[name], globals()[name], homes, survey, part)
