"""The park of La Villette for bake.py: the science museum, the Géode before it, the Grande Halle with the fountain of the lions, and the Zénith.

The slaughterhouses closed in 1974. In 1984 their hall of cattle had just been restored, the Zénith had opened that January, and the museum and the
Géode were being finished: here both stand complete, without the moat around the museum, because our ground has a single level.
Places, directions and heights are those of the register and the laser scan.
Local coordinates (m): u along the building, v to the left of it, z up from the ground.
"""
import math

import numpy as np
import shapely
from shapely.geometry import Point, Polygon, box

import louvre as LV
import palaces as PA
import towers as TW
from churches import between, plane
from louvre import BRONZE, PAINT
from monuments import SCARLET, limb
from monuments_south import AZURE, CONCRETE, bars
from monuments_west import PANE
from notre_dame import DARK, GLASS, LEAD, STONE, UP, Frame
from towers import ALUMINIUM, SMOKE

STEEL, CANVAS = 26, 27                                 # polished like a mirror; the grey skin of a tent


def grid(m, F, x0, x1, y0, y1, nx, ny, half, finish, z=0.0, skip=()):
    """Bars across a board, nx and ny fields. skip: "left", "right", "low" or "top" for edges that belong to a neighbour."""
    xs = [x for i, x in enumerate(np.linspace(x0, x1, nx + 1)) if not (i == 0 and "left" in skip or i == nx and "right" in skip)]
    ys = [y for i, y in enumerate(np.linspace(y0, y1, ny + 1)) if not (i == 0 and "low" in skip or i == ny and "top" in skip)]
    a = F.at([(x, y0) for x in xs] + [(x0, y) for y in ys], np.full(len(xs) + len(ys), z))
    b = F.at([(x, y1) for x in xs] + [(x1, y) for y in ys], np.full(len(xs) + len(ys), z))
    bars(m, a, b, half, finish)


def lattice(m, F, x0, x1, y0, y1, n, chord, web, finish, z=0.0, cross=False):
    """A girder: two rails, posts, and a slanted bar in each of its n fields (two of them with cross)."""
    x = np.linspace(x0, x1, n + 1)
    at = lambda x, y: F.at(np.column_stack([x, np.broadcast_to(y, x.shape)]), np.full(len(x), z))
    bars(m, at(x[[0, 0]], np.array([y0, y1])), at(x[[-1, -1]], np.array([y0, y1])), chord, finish)
    bars(m, at(x, y0), at(x, y1), web, finish)
    up = np.arange(n) % 2 == 0
    bars(m, at(x[:-1], np.where(up, y0, y1)), at(x[1:], np.where(up, y1, y0)), web, finish)
    if cross:
        bars(m, at(x[:-1], np.where(up, y1, y0)), at(x[1:], np.where(up, y0, y1)), web, finish)


# --- The science museum ----------------------------------------------------------------------------------------------------------

DEEP, ROOF = -10.0, 32.9                               # its walls reach down to the bottom of the slope towards the Géode


def pier(m, shape, top, finish=CONCRETE):
    """A tower of large grey slabs with open joints."""
    z = np.arange(DEEP, top - 1.0, 3.6)
    TW.floor(m, shape.buffer(-.12, join_style="mitre"), DEEP, top - .2, DARK)
    for a in z:
        TW.floor(m, shape, a, min(a + 3.5, top) if a + 5 < top else top, finish)
        if a + 5 >= top:
            break


def metal(m, a, b, top=ROOF, girder=True):
    """A piece of front: glass at the foot, sheets of metal with two rows of windows, and on top the blue girders that carry the roof."""
    F, l = between(a, b)
    x, high = l / 2, 24.0 if girder else top
    n = max(int(round(l / 8.1)), 1)
    m.strip(F, -x, x, [(0, DEEP), (0, .5), (-1.4, .5), (-1.4, 6.2), (0, 6.2)], CONCRETE, ends=False)
    m.relief(F, box(-x, .5, x, 6.2), -1.4, -1.36, SMOKE, sides=False)
    grid(m, F, -x, x, .5, 6.2, 2 * n, 2, .07, ALUMINIUM, -1.3)
    rows = [(6.2, 11.0, ALUMINIUM), (11.0, 12.7, SMOKE), (12.7, 17.6, ALUMINIUM), (17.6, 19.3, SMOKE), (19.3, high, ALUMINIUM)]
    for y0, y1, finish in rows:
        if y0 < high:
            z = -.12 if finish == SMOKE else 0
            m.relief(F, box(-x, y0, x, min(y1, high)), z - .2, z, finish, sides=finish == ALUMINIUM)
    for i in range(3 * n):                                         # the joints between the sheets
        q = -x + (i + .5) * l / (3 * n)
        m.block(F, q - .05, q + .05, 6.2, high, 0, .1, PAINT)
    if girder:
        m.relief(F, box(-x, 24.0, x, 32.0), -2.2, -2.15, SMOKE, sides=False)
        m.quads([F.at(np.array([(-x, 24.0), (x, 24.0), (x, 24.0), (-x, 24.0)]), np.array([0, 0, -2.2, -2.2]))], [UP], LEAD)
        lattice(m, F, -x, x, 24.5, 31.5, 2 * n, .34, .2, AZURE, -.2)
        m.block(F, -x, x, 31.9, top, -2.2, .2, ALUMINIUM)
    else:
        m.block(F, -x, x, top - .8, top, -.3, .15, ALUMINIUM)


def greenhouse(m, u):
    """A box of glass 32 m wide and high as the building beside it, on the side of the sun."""
    x0, x1, v0, v1, z0, z1 = u - 16.2, u + 16.2, -69.0, -52.0, .9, 26.0
    shape = box(x0, v0, x1, v1)
    TW.floor(m, shape.buffer(-.5), DEEP, z0, CONCRETE)
    for a, b, n in (((x0, v0), (x1, v0), 4), ((x1, v0), (x1, v1), 2), ((x0, v1), (x0, v0), 2)):
        F, l = between(a, b)
        m.relief(F, box(-l / 2, z0, l / 2, z1), -.05, 0, PANE, sides=False)
        grid(m, F, -l / 2, l / 2, z0, z1, n * 4, 12, .045, ALUMINIUM, .03)
        grid(m, F, -l / 2, l / 2, z0, z1, n, 3, .13, PAINT, .08)
    TW.floor(m, shape, z1 - .05, z1 + .05, PANE)
    p = [(x, y, z1 + .1) for x in np.linspace(x0, x1, 9) for y in (v0, v1)]
    bars(m, p[::2], p[1::2], .09, PAINT)
    for x in (x0 - 3.1, x1 + 3.1):                                  # stairs in round towers of steel
        m.lathe((x, -53.4, 0), [(2.5, DEEP), (2.5, 21.5), (0, 21.6)], 20, ALUMINIUM)
        for z in (7.0, 14.0, 21.0):
            m.lathe((x, -53.4, 0), [(2.56, z), (2.56, z + .25)], 20, PAINT)


def science(m, plans):
    """Fainsilber's museum in the unfinished auction hall of the slaughterhouses. u to the north-east, the Géode to the south of it (v < 0)."""
    u0, u1, v0, v1 = -130.5, 127.5, -49.5, 50.5
    way_in = box(-45.0, v0 - 1, -27.0, -38.0)
    body = box(u0, v0, u1, v1).difference(way_in)
    piers = [box(u - 4.5, s * 51.5 - 3.2, u + 4.5, s * 51.5 + 3.2) for u in (-131.0, -65.0, 0.0, 65.0, 128.0) for s in (-1, 1)]
    piers += [box(u - 4.6, v - 1.9, u + 4.6, v + 1.9) for u in (-135.0, 132.0) for v in (-18.0, 18.0)]
    for p in piers:
        pier(m, p, 33.6)
    solid = shapely.union_all(piers)
    c = [(u0, v0), (-45, v0), (-45, -38), (-27, -38), (-27, v0), (u1, v0), (u1, v1), (u0, v1), (u0, v0)]
    for a, b in zip(c[:-1], c[1:]):
        for g in shapely.get_parts(shapely.LineString([a, b]).difference(solid)):
            p, q = g.coords[0], g.coords[-1]
            if g.length < 1:
                continue
            if -46 < p[0] < -26 and -46 < q[0] < -26:                       # the entrance: glass from the ground to the roof
                F, l = between(p, q)
                m.relief(F, box(-l / 2, DEEP, l / 2, 28.0), -.1, 0, SMOKE, sides=False)
                grid(m, F, -l / 2, l / 2, .0, 28.0, max(int(l / 3), 1), 9, .08, PAINT, .05)
                m.block(F, -l / 2, l / 2, 28.0, ROOF, -.3, 0, ALUMINIUM)
            else:
                metal(m, p, q)
    # Between the piers at both ends stand lower blocks.
    for s, x0, x1 in ((-1, -137.5, u0), (1, u1, 134.5)):
        for y0, y1 in ((-46.5, -20.0), (-16.0, 16.0), (20.0, 46.5)):
            a, b = ((x0, y1), (x0, y0)) if s < 0 else ((x1, y0), (x1, y1))
            metal(m, a, b, 17.5, False)
            TW.floor(m, box(x0, y0, x1, y1), 17.3, 17.5, LEAD)
    LV.flat(m, body, ROOF, LEAD)
    for u in (30.0, 97.0, -101.0):
        greenhouse(m, u)
    # Two white domes that turn with the sun, on a square foot, and the machines of the roof.
    TW.floor(m, box(-63.5, -16.0, -6.0, 19.0), ROOF, ROOF + 1.6, CONCRETE)
    for u in (-50.0, -20.0):
        t = np.linspace(0, math.pi / 2, 9)
        m.lathe((u, 1.8, ROOF + 1.6), [(10.4, 0), (10.4, 1.2), (10.0, 1.2), *((10.0 * math.cos(a), 1.2 + 7.9 * math.sin(a)) for a in t)], 32, PAINT)
    for x0, y0, x1, y1, h in ((69, -3, 76, 6, 4.0), (79, 5, 90, 13, 3.2), (97, -13, 108, 0, 3.6), (78, -46, 96, -20, 2.4), (98, 33, 106, 38, 3.0)):
        TW.floor(m, box(x0, y0, x1, y1), ROOF, ROOF + h, ALUMINIUM)
    # The bridge to the entrance.
    TW.floor(m, box(-41.0, -72.0, -31.0, -38.0), -.35, .06, CONCRETE)
    for s in (-1, 1):
        F = Frame((-36.0, 0, 0), (-1, 0, 0)).moved(z=s * 5.0)
        grid(m, F, 38.0, 72.0, .06, 1.1, 17, 2, .03, ALUMINIUM)
    return shapely.union_all([body, solid, way_in, box(-137.5, -46.5, 134.5, 46.5), *(box(u - 16.2, -69, u + 16.2, -49) for u in (30.0, 97.0, -101.0))]).buffer(.05).buffer(-.05)


# --- The Géode ------------------------------------------------------------------------------------------------------------------------

def sphere(n):
    """The corners of a ball of triangles, all nearly the same: each side of an icosahedron in n x n. Radius 1."""
    g = (1 + 5 ** .5) / 2
    v = np.array([(-1, g, 0), (1, g, 0), (-1, -g, 0), (1, -g, 0), (0, -1, g), (0, 1, g), (0, -1, -g), (0, 1, -g), (g, 0, -1), (g, 0, 1), (-g, 0, -1), (-g, 0, 1)])
    f = [(0, 11, 5), (0, 5, 1), (0, 1, 7), (0, 7, 10), (0, 10, 11), (1, 5, 9), (5, 11, 4), (11, 10, 2), (10, 7, 6), (7, 1, 8),
        (3, 9, 4), (3, 4, 2), (3, 2, 6), (3, 6, 8), (3, 8, 9), (4, 9, 5), (2, 4, 11), (6, 2, 10), (8, 6, 7), (9, 8, 1)]
    out = []
    for a, b, c in (v[list(q)] for q in f):
        p = lambda i, j: a + (b - a) * i / n + (c - a) * j / n
        out += [[p(i, j), p(i + 1, j), p(i, j + 1)] for i in range(n) for j in range(n - i)]
        out += [[p(i + 1, j), p(i + 1, j + 1), p(i, j + 1)] for i in range(n - 1) for j in range(n - 1 - i)]
    out = np.array(out)
    return out / np.linalg.norm(out, axis=2, keepdims=True)


def geode(m, plans):
    """A ball of 6,433 triangles of polished steel over a pool, 36 m across."""
    r, h = 18.0, 9.2
    s = sphere(18)
    s = s[s[..., 2].min(axis=1) > -(h + 1.5) / r]
    flat = np.cross(s[:, 1] - s[:, 0], s[:, 2] - s[:, 0])
    flat /= np.linalg.norm(flat, axis=1)[:, None]
    flat *= np.sign((flat * s.mean(axis=1)).sum(axis=1))[:, None]
    n = s * .8 + flat[:, None] * .2                                    # a hint of its plates in the mirror
    m.add(s * r + [0, 0, h], n / np.linalg.norm(n, axis=2, keepdims=True), STEEL)
    ring = lambda a, b: Point(0, 0).buffer(b, quad_segs=12).difference(Point(0, 0).buffer(a, quad_segs=12))
    TW.floor(m, ring(14.0, 20.6), -.4, .12, GLASS)                             # water, dark as glass
    TW.floor(m, ring(20.5, 21.4), -6.0, .55, CONCRETE)
    return Point(0, 0).buffer(21.4, quad_segs=12)


# --- The Grande Halle and its fountain ---------------------------------------------------------------------------------------------

EAVES = ((45.2, 6.6), (16.6, 12.2), (16.6, 14.0), (7.0, 17.2), (7.0, 18.6), (0.0, 19.8))    # half of its section: distance from the middle, height


def halle(m, plans):
    """Mérindol's hall of the cattle market, 1867: 241 x 90 m of iron, glazed at the sides when it was restored. u away from Avenue Jean-Jaurès."""
    e, skew = 120.8, .018                                 # half its length; its ends are not quite square
    for s in (-1, 1):
        for (a, h0), (b, h1) in zip(EAVES[:-1], EAVES[1:]):
            if a == b:                                             # upright: panes between two roofs
                F = Frame((0, s * a, 0), (0, s, 0))
                m.relief(F, box(-e, h0 - .1, e, h1), -.05, 0, SMOKE, sides=False)
                x = np.arange(-e + 2, e, 4.0)
                bars(m, F.at(np.column_stack([x, np.full(len(x), h0)]), np.full(len(x), .06)), F.at(np.column_stack([x, np.full(len(x), h1)]), np.full(len(x), .06)), .07, PAINT)
                continue
            plane(m, [(-e, s * a, h0), (e, s * a, h0), (e, s * b, h1), (-e, s * b, h1)], LEAD)
            m.quads([[(-e, s * a, h0 - .22), (e, s * a, h0 - .22), (e, s * b, h1 - .22), (-e, s * b, h1 - .22)]], [-UP], PAINT)      # seen from below
        # Its edge, on a girder and on columns of cast iron, and the wall of glass behind them.
        F = Frame((0, s * 45.2, 0), (0, s, 0))
        m.block(F, -e, e, 6.25, 6.75, -.25, .15, PAINT)
        x = np.arange(-e + 4.4, e, 8.0)
        for q in x:
            m.lathe((q, s * 44.6, 0), [(.32, -1.0), (.32, .5), (.2, .8), (.17, 5.2), (.34, 5.5), (.34, 5.7)], 8, PAINT)
        lattice(m, F, -e, e, 5.6, 6.3, 60, .06, .035, PAINT, -.6, True)
        for k in (-1, 1):
            put = lambda dx, y: F.at(np.column_stack([x + k * dx, np.full(len(x), y)]), np.full(len(x), -.6))
            bars(m, put(.2, 4.6), put(1.5, 5.6), .06, PAINT)
        W = Frame((0, s * 39.0, 0), (0, s, 0))
        m.block(W, -e, e, -1.0, .6, -.2, 0, CONCRETE)
        m.relief(W, box(-e, .6, e, 7.7), -.1, -.05, SMOKE, sides=False)
        grid(m, W, -e, e, .6, 7.6, 60, 3, .05, PAINT)
        # Skylights that look like saw teeth, one in every second bay.
        for u in np.arange(-109.0, 112.0, 10.15):
            z = lambda v: 6.6 + (45.2 - v) / 28.6 * 5.6
            c = [(u - 2.6, 34.8), (u + 2.6, 34.8), (u + 2.6, 24.8), (u - 2.6, 24.8)]
            top = [(x_, s * v, z(v) + (1.35 if v > 30 else .15)) for x_, v in c]
            low = [(x_, s * v, z(v) - .1) for x_, v in c]
            plane(m, top, PANE)
            for i in range(4):
                a, b = low[i], low[(i + 1) % 4]
                n = np.array([(0, s, 0), (1, 0, 0), (0, -s, 0), (-1, 0, 0)][i], float)
                m.quads([[a, b, top[(i + 1) % 4], top[i]]], [n], LEAD)
    # Its two ends: a gable in three steps, glass behind a girder that follows the roof.
    under = Polygon([(v, h) for v, h in EAVES] + [(-v, h) for v, h in EAVES[::-1]] + [(-45.2, -1.0), (45.2, -1.0)])
    for w in (-1, 1):
        F = Frame((w * e, 0, 0), (w, 0, 0))
        m.relief(F, under.intersection(box(-39, -1, 39, 30)), -4.05, -4.0, SMOKE, sides=False)
        for x in np.arange(-36.0, 37.0, 4.0):
            top = float(np.interp(abs(x), [q[0] for q in EAVES[::-1]], [q[1] for q in EAVES[::-1]]))
            m.block(F, x - .07, x + .07, -1, top - .3, -4.0, -3.85, PAINT)
        for y in (3.4, 6.6, 9.8, 13.0, 16.2):
            line = shapely.LineString([(-39, y), (39, y)]).intersection(under.buffer(-.3))
            if not line.is_empty:
                m.block(F, line.bounds[0], line.bounds[2], y - .06, y + .06, -4.0, -3.88, PAINT)
        posts = (45.0, 37.0, 29.0, 21.6, 16.6, 8.0)
        for s in (-1, 1):
            for v in posts:
                top = float(np.interp(v, [q[0] for q in EAVES[::-1]], [q[1] for q in EAVES[::-1]]))
                m.lathe(F.at([s * v, 0], -.5), [(.42, -1.0), (.42, .6), (.26, 1.0), (.22, top - 2.2), (.42, top - 1.9), (.42, top - 1.7)], 8, PAINT)
            for (a, h0), (b, h1) in zip(EAVES[:-1], EAVES[1:]):
                n = max(int(round(math.dist((a, h0), (b, h1)) / 2.0)), 1)
                t = np.linspace(0, 1, n + 1)
                q = np.column_stack([s * (a + (b - a) * t), h0 + (h1 - h0) * t])
                hi, lo = F.at(q - [0, .15], np.full(n + 1, -.2)), F.at(q - [0, 1.7], np.full(n + 1, -.2))
                bars(m, hi[:-1], hi[1:], .16, PAINT)
                if a != b:
                    bars(m, lo[:-1], lo[1:], .13, PAINT)
                    bars(m, hi, lo, .06, PAINT)
                    bars(m, hi[:-1], lo[1:], .06, PAINT)
                    bars(m, lo[:-1], hi[1:], .06, PAINT)
    for p in m.p:
        p[..., 0] -= skew * p[..., 1]
    return Polygon([(u - skew * v, v) for u, v in ((-e, -45.2), (e, -45.2), (e, 45.2), (-e, 45.2))])


def lions(m, plans):
    """Girard's fountain of 1811 from the Château d'Eau, moved here in 1867: bowls of iron above one another, and eight lions that spit water."""
    ring = lambda a, b: Point(0, 0).buffer(b, quad_segs=12).difference(Point(0, 0).buffer(a, quad_segs=12)) if a else Point(0, 0).buffer(b, quad_segs=12)
    m.lathe((0, 0, 0), [(14.4, -1.0), (14.4, .55), (14.1, .7), (13.5, .7), (13.4, .3)], 48, STONE)
    TW.floor(m, ring(0, 13.5), .1, .32, GLASS)
    m.lathe((0, 0, 0), [(6.4, .2), (6.4, 1.1), (6.1, 1.25), (4.6, 1.25), (4.6, 1.9), (2.4, 2.0), (1.0, 2.6), (.9, 3.2)], 32, STONE)
    for r, z in ((3.0, 3.6), (2.1, 4.9), (1.2, 6.0)):                     # three bowls
        m.lathe((0, 0, z), [(.45, -.9), (.55, -.35), (r * .8, .0), (r, .28), (r, .40), (r * .94, .36), (r * .5, .16), (.4, .12)], 24, BRONZE)
    m.lathe((0, 0, 0), [(.5, 2.4), (.42, 6.1), (.2, 6.3), (.12, 6.8), (0, 6.9)], 10, BRONZE)
    for k in range(4):
        a = k * math.pi / 2 + math.pi / 4
        F = Frame((9.3 * math.cos(a), 9.3 * math.sin(a), 0), (math.cos(a), math.sin(a), 0))
        m.block(F, -2.0, 2.0, .2, 1.5, -1.7, 1.7)
        for x in (-1.0, 1.0):                                              # a pair of them on each block, lying with their heads up
            at = lambda pts: F.at(np.array(pts, float)[:, :2] + [x, 1.5], np.array(pts, float)[:, 2])
            limb(m, at([(0, .42, -1.4), (0, .52, -.6), (0, .55, .3), (0, .8, .8)]), (.36, .44, .42, .36), BRONZE, 9)
            limb(m, at([(0, .95, .7), (0, 1.25, .95), (0, 1.3, 1.3)]), (.5, .46, .2), BRONZE, 9)
            for e in (-1, 1):
                limb(m, at([(e * .28, .4, .5), (e * .3, .14, .9), (e * .3, .12, 1.5)]), (.16, .13, .1), BRONZE, 6)
                limb(m, at([(e * .34, .45, -1.2), (e * .42, .2, -.8), (e * .4, .12, -.3)]), (.22, .16, .1), BRONZE, 6)
    return Point(0, 0).buffer(14.4, quad_segs=12)


# --- The Zénith ----------------------------------------------------------------------------------------------------------------------

def zenith(m, plans):
    """Chaix and Morel, January 1984: a light hall under a tent of 25 cushions, with a wall of red lattice before the doors (u < 0)."""
    e, high = 37.6, 16.2
    line = np.array([-e, -20.3, -6.8, 6.8, 20.3, e])
    n = 6
    t = np.linspace(-1, 1, n + 1)

    def rise(a, b):                                                          # the height over a cushion, -1 to 1 each way
        return high + 1.1 + 2.0 * (1 - np.maximum(np.abs(a), np.abs(b))) ** .85

    def patch(P, up):
        """A curved piece with soft light on it: points (rows, columns, 3)."""
        du, dv = np.gradient(P, axis=1), np.gradient(P, axis=0)
        N = np.cross(du, dv)
        N /= np.linalg.norm(N, axis=2, keepdims=True)
        N *= np.sign((N * up).sum(axis=2, keepdims=True).mean())
        q = lambda A: np.stack([A[:-1, :-1], A[:-1, 1:], A[1:, 1:], A[1:, :-1]], axis=2).reshape(-1, 4, 3)
        m.quads(q(P), q(N), CANVAS)

    A, B = np.meshgrid(t, t)
    for i in range(5):
        for j in range(5):
            u = (line[i] + line[i + 1]) / 2 + A * (line[i + 1] - line[i]) / 2
            v = (line[j] + line[j + 1]) / 2 + B * (line[j + 1] - line[j]) / 2
            h = rise(A, B)
            for edge in ((i == 0) & (A < -.99), (i == 4) & (A > .99), (j == 0) & (B < -.99), (j == 4) & (B > .99)):         # down to the walls
                h = np.where(edge, high, h)
            patch(np.stack([u, v, h], axis=2), UP)
            if i < 4 and j < 4:
                m.buds((line[i + 1], line[j + 1], high + 1.5), (.45, .45, .75), SCARLET)
    # The walls bulge between posts.
    s = np.linspace(0, 1, 5)
    for k in range(4):
        a = k * math.pi / 2
        F = Frame((e * math.cos(a), e * math.sin(a), 0), (round(math.cos(a)), round(math.sin(a)), 0))
        for i in range(5):
            x, y = np.meshgrid(line[i] + (t + 1) / 2 * (line[i + 1] - line[i]), high * s)
            out = .9 * (1 - ((x - x.mean()) / (np.ptp(x) / 2)) ** 2) * np.sin(math.pi * y / high * .8 + .35) + 1.4 * (1 - y / high)
            patch(F.at(np.stack([x, y], axis=2), out), F.n)
        for x in line:
            limb(m, F.at(np.array([(x, 0), (x, high * .5), (x, high + .6)]), np.array([1.5, .9, .15])), (.16, .16, .13), ALUMINIUM, 6)
        m.block(F, -e - 1.3, e + 1.3, -1.0, .5, -2.0, 1.55, CONCRETE)
    # Doors and a low porch in front.
    F = Frame((-e - 1.6, 0, 0), (-1, 0, 0))
    m.block(F, -21.0, 21.0, -.5, 3.6, -1.0, 6.0, SMOKE)
    m.block(F, -21.3, 21.3, 3.6, 4.2, -1.0, 6.4, ALUMINIUM)
    grid(m, F, -21.0, 21.0, .1, 3.6, 21, 1, .05, ALUMINIUM, 6.03)
    # The red lattice stands across it, a little askew.
    G, l = between((-50.2, 25.0), (-43.4, -25.0))
    for z in (0, -1.6):
        lattice(m, G, -l / 2, l / 2, 9.6, 12.4, 18, .12, .07, SCARLET, z)
    x = np.linspace(-l / 2, l / 2, 7)
    for h in (9.6, 12.4):
        bars(m, G.at(np.column_stack([np.linspace(-l / 2, l / 2, 19), np.full(19, h)]), np.zeros(19)), G.at(np.column_stack([np.linspace(-l / 2, l / 2, 19), np.full(19, h)]), np.full(19, -1.6)), .06, SCARLET)
    for z in (0, -1.6):
        bars(m, G.at(np.column_stack([x, np.full(7, -.5)]), np.full(7, z)), G.at(np.column_stack([x, np.full(7, 9.6)]), np.full(7, z)), .13, SCARLET)
    foot = shapely.LineString([G.at([-l / 2, 0], -.8)[:2], G.at([l / 2, 0], -.8)[:2]]).buffer(1.0, cap_style="flat")
    return shapely.union_all([box(-e - 1.6, -e - 1.6, e + 1.6, e + 1.6), box(-e - 7.7, -21.0, -e, 21.0), foot])


# --- Where they stand -----------------------------------------------------------------------------------------------------------------------------

# Place (Lambert 93), direction of u in degrees, height of the ground, numbers of the buildings in the register.
PLACES = {
    "science": (655129.6, 6866360.4, 36.5, 51.0, ("0000000245179066", "0000000245179063", "0000000245179064")),
    "geode": (655178.5, 6866236.1, 0.0, 51.9, ("0000000245181632",)),
    "halle": (655332.3, 6865828.0, 125.1, 52.4, ("0000000240771658",)),
    "lions": (655438.0, 6865677.0, 125.1, 52.2, ()),
    "zenith": (655511.8, 6866194.5, 36.9, 52.6, ("0000000000150829",))}


def build(name, homes, survey, part=0):
    return PA.placed(PLACES[name], globals()[name], homes, survey, part)
