"""The monuments of the south for bake.py: the Palais omnisports at Bercy, the chapel of the Salpêtrière, the Observatoire, the lion and
Ledoux's two pavilions on Place Denfert-Rochereau, the churches Saint-Pierre de Montrouge, Notre-Dame de la Gare, Sainte-Anne de la
Butte-aux-Cailles, Saint-Lambert de Vaugirard and Notre-Dame de Bercy, the hall of the horse market in Rue Brancion, and the tower that
stands across Avenue Edison.

As in 1984: the Palais omnisports had just opened (February), with grass on all its sides and an open lattice of blue steel on top. Its ways in
have been rebuilt since; plain stairs of concrete stand for them.
Places, directions and ground plans are those of the survey and the laser scan.
Local coordinates (m): u along the building, for churches from the crossing to the front; v to its left, z up from the ground.
"""
import math

import numpy as np
import shapely
from shapely.geometry import Point, Polygon, box

import louvre as LV
import monuments as MO
import monuments_east as ME
import palaces as PA
import towers as TW
from churches import SLATE, TILE, between, column, pediment, plane, round_top, side, tent
from churches_east import parish
from churches_west import TRAVERTINE, tower
from louvre import BRONZE
from monuments import limb
from notre_dame import DARK, GLASS, IRON, LEAD, STONE, UP, WOOD, Frame, disc, wall

TURF, AZURE, CONCRETE = 21, 22, 23

LV.STYLES.update({
    # The Observatoire, 1667: no columns and no carving, only tall windows on two floors over a low one.
    "cassini": dict(pitch=6.2, floors=[(1.4, 3.0, "flat", "", 1, 1.7), (6.8, 5.6, "arch", "", 1, 2.1), (15.6, 6.6, "arch", "", 1, 2.1)], order=[],
        ledges=[(.0, .6, .2), (5.6, .5, .35), (14.0, .6, .4), (24.2, 1.6, .8)], rail=25.8),
    # Its side on the garden, where the ground is 4 m higher.
    "cassini_garden": dict(pitch=6.2, floors=[(6.0, 6.4, "arch", "", 1, 2.1), (15.6, 6.6, "arch", "", 1, 2.1)], order=[],
        ledges=[(4.3, .6, .2), (14.0, .6, .4), (24.2, 1.6, .8)], rail=25.8),
    # Ledoux's pavilions at the Barrière d'Enfer, 1787: rough stone below, a broad frieze above.
    "ledoux": dict(pitch=4.2, floors=[(1.2, 3.0, "arch", None, 1, 1.5), (7.0, 2.4, "flat", "flat", 1, 1.3)], order=[],
        ledges=[(.0, .7, .2), (5.6, .6, .4), (10.2, .4, .25), (12.2, 1.2, .9)], rail=None),
    "annex": dict(pitch=4.0, floors=[(1.1, 2.2, "flat", "", 1, 1.4), (4.4, 1.7, "flat", "", 1, 1.3)], order=[], ledges=[(3.7, .3, .15), (6.5, .7, .4)], rail=None)})


# --- Palais omnisports ----------------------------------------------------------------------------------------------------------

def octagon(a, b, c, d):
    """Eight corners: (a, b) next to the short sides across v, (c, d) next to those across u."""
    return np.array([(c, -d), (c, d), (a, b), (-a, b), (-c, d), (-c, -d), (-a, -b), (a, -b)], float)


FOOT = octagon(43, 79.5, 90.5, 29)            # where the grass begins, at the height of the ground
RIM = octagon(31, 56, 66, 19)                 # the upper edge of the grass
ROOF = octagon(28, 49, 58, 16)
GRASS_TOP, EDGE, PEAK = 23.5, 31.0, 33.9


def bars(m, a, b, half, finish):
    """Straight square tubes from a to b."""
    a, b = np.asarray(a, float).reshape(-1, 3), np.asarray(b, float).reshape(-1, 3)
    d = b - a
    d /= np.linalg.norm(d, axis=1)[:, None]
    e = np.cross(d, np.where(np.abs(d[:, 2:]) < .9, UP, np.array([1.0, 0, 0])))
    e /= np.linalg.norm(e, axis=1)[:, None]
    g = np.cross(d, e)
    for x, y in ((e, g), (g, -e), (-e, -g), (-g, e)):
        o, w = x * half, y * half
        m.quads(np.stack([a + o - w, a + o + w, b + o + w, b + o - w], axis=1), x, finish)


def slope(lower, z0, upper, z1, k, a, b, out=0.0):
    """A strip going up the side k between two octagons, from a to b (0 to 1 along it), raised by out."""
    n = (k + 1) % 8
    p = [lower[k] + (lower[n] - lower[k]) * a, lower[k] + (lower[n] - lower[k]) * b, upper[k] + (upper[n] - upper[k]) * b, upper[k] + (upper[n] - upper[k]) * a]
    q = np.array([(*p[0], z0), (*p[1], z0), (*p[2], z1), (*p[3], z1)])
    up = np.cross(q[1] - q[0], q[3] - q[0])
    up /= np.linalg.norm(up)
    return q + up * out, up


def omnisports(m, plans):
    """Andrault, Parat and Guvan, 1984: a hill with a roof on it. Its corners are cut, so that it has eight sides."""
    for k in range(8):
        wide = np.hypot(*(FOOT[(k + 1) % 8] - FOOT[k]))
        gap = (7.5 if k % 2 else 9.5) / wide                      # half the width of the way in, as a part of the side
        for a, b in ((0, .5 - gap), (.5 + gap, 1)):
            q, up = slope(FOOT, -.6, RIM, GRASS_TOP, k, a, b)
            for i in range(4):                                        # in rows, so that its light changes a little from place to place
                f = [i / 4, (i + 1) / 4]
                l = [q[0] + (q[3] - q[0]) * t for t in f] + [q[1] + (q[2] - q[1]) * t for t in f]
                m.quads([[l[0], l[2], l[3], l[1]]], [up], TURF)
        # A stair in a trough of concrete, up to doors under the roof.
        n = (k + 1) % 8
        c = (FOOT[k] + FOOT[n]) / 2
        d = (FOOT[n] - FOOT[k]) / wide
        F = Frame((*c, 0), (d[1], -d[0], 0))
        w, deep = gap * wide, float((c - (RIM[k] + RIM[n]) / 2) @ F.n[:2])
        doors = 8.0
        for i in range(24):
            z = -(i + 1) * (deep * .55) / 24
            m.block(F, -w, w, -.6, doors * (i + 1) / 24, z, z + deep * .55 / 24 + .02, CONCRETE)
        m.block(F, -w, w, -.6, doors, -deep, -deep * .55, CONCRETE)
        for e in (-1, 1):
            y = lambda z: -.6 + (GRASS_TOP + .6) * (-z / deep)
            G = F.cut(e * w)
            m.relief(G, Polygon([(.6, -1.5), (.6, .6), (-deep, GRASS_TOP + .9), (-deep, -1.5)]), -.35, .35, CONCRETE, back=True)
        B = F.moved(z=-deep + .4)
        m.block(B, -w, w, doors, GRASS_TOP + 1.0, -.4, 0, CONCRETE)
        m.relief(B, box(-w + .6, doors + .1, w - .6, doors + 3.0), 0, .06, GLASS, sides=False)
        m.relief(B, box(-w + .6, doors + 5.0, w - .6, GRASS_TOP - 2.0), 0, .06, TW.SMOKE, sides=False)
        for x in np.arange(-w + .6, w - .4, (2 * w - 1.2) / max(round((2 * w - 1.2) / 2.4), 1)):
            m.block(B, x - .07, x + .07, doors, GRASS_TOP - 2.0, 0, .16, AZURE)
        # The band of glass that leans in between the grass and the roof.
        q, up = slope(RIM, GRASS_TOP + .4, ROOF, EDGE - .5, k, 0, 1)
        m.quads([q], [up], TW.SMOKE)
        l = np.hypot(*(RIM[n] - RIM[k]))
        t = np.linspace(0, 1, max(int(l / 2.6), 2) + 1)[:, None]
        bars(m, q[0] + (q[1] - q[0]) * t + up * .06, q[3] + (q[2] - q[3]) * t + up * .06, .09, AZURE)
        for f in (.33, .66):
            bars(m, q[0] + (q[3] - q[0]) * f + up * .06, q[1] + (q[2] - q[1]) * f + up * .06, .07, AZURE)
        q, up = slope(RIM * 1.02, GRASS_TOP - .9, RIM * .985, GRASS_TOP + .4, k, 0, 1)
        m.quads([q], [up], CONCRETE)
        # The lattice round the roof: two rails outside and one at its edge, with crosses in between.
        roof_edge = [np.array([*(ROOF[i] * 1.01), EDGE + 2.0]) for i in (k, n)]
        high = [np.array([*(ROOF[i] * 1.115), EDGE + 2.0]) for i in (k, n)]
        low = [np.array([*(ROOF[i] * 1.115), EDGE - 3.4]) for i in (k, n)]
        c = max(int(round(np.hypot(*(ROOF[n] - ROOF[k])) / 5.0)), 2)
        t = np.linspace(0, 1, c + 1)[:, None]
        E, H, L = (p[0] + (p[1] - p[0]) * t for p in (roof_edge, high, low))
        for p in (E, H, L):
            bars(m, p[:1], p[-1:], .17, AZURE)
        bars(m, E, H, .12, AZURE)
        bars(m, H, L, .12, AZURE)
        bars(m, np.where(np.arange(c)[:, None] % 2, H[:-1], L[:-1]), np.where(np.arange(c)[:, None] % 2, L[1:], H[1:]), .10, AZURE)
        bars(m, np.where(np.arange(c)[:, None] % 2, H[:-1], E[:-1]), np.where(np.arange(c)[:, None] % 2, E[1:], H[1:]), .08, AZURE)
        bars(m, L[::2], [(*(p[:2] / 1.10), EDGE - .6) for p in L[::2]], .08, AZURE)
        m.quads([[(*ROOF[k], EDGE - .6), (*ROOF[n], EDGE - .6), (*ROOF[n], EDGE + .7), (*ROOF[k], EDGE + .7)]], [np.array([d[1], -d[0], 0])], LEAD)
        m.add([[(*ROOF[k], EDGE + .7), (*ROOF[n], EDGE + .7), (0, 0, PEAK)]], [np.array([d[1] * .05, -d[0] * .05, 1.0])], LEAD)
    # The girders that carry the roof cross at the round towers and reach out over the grass at both ends.
    for e in (-1, 1):
        for x in (-20.0, 20.0):
            a, b = np.array([x * 1.45, e * 38.0, EDGE + 2.6]), np.array([x * .25, e * 67.0, EDGE - 2.0])
            for z in (0, -3.2):
                bars(m, a + UP * z, b + UP * z, .2, AZURE)
            t = np.linspace(0, 1, 9)[:, None]
            p, q = a + (b - a) * t, a + (b - a) * t - UP * 3.2
            bars(m, p, q, .1, AZURE)
            bars(m, p[:-1], q[1:], .1, AZURE)
    for x, y in ((59.2, 0), (-59.2, 0), (0, 59), (0, -59)):
        m.lathe((x, y, 0), [(3.2, -1.5), (3.2, 34.9), (2.7, 34.9), (2.7, 34.2), (0, 34.2)], 20, CONCRETE)
    # Windows in the roof.
    for x in np.arange(-3, 4) * 13.5:
        for y in np.arange(-2, 3) * 15.0 + (7.5 if round(x / 13.5) % 2 else 0):
            if Polygon(ROOF * .82).contains(Point(x, y)):
                z = PEAK - (PEAK - EDGE - .7) * max(abs(x) / 58, abs(y) / 49) - .1
                m.block(Frame((x, y, 0), (0, -1.0, 0)), -1.7, 1.7, z - .4, z + .5, -1.7, 1.7, TRAVERTINE)
                m.quads([[(x - 1.5, y - 1.5, z + .52), (x + 1.5, y - 1.5, z + .52), (x + 1.5, y + 1.5, z + .52), (x - 1.5, y + 1.5, z + .52)]], [UP], TW.SMOKE)
    return Polygon(FOOT)


# --- The Salpêtrière --------------------------------------------------------------------------------------------------

def salpetriere(m, plans):
    """Libéral Bruant, 1677: a Greek cross with a chapel in each corner around an octagon, so that every kind of inmate had a place of its own."""
    t, end, eave, ridge = 7.1, 36.6, 14.4, 21.3
    look = dict(sill=6.4, arched=True, ledges=((eave - .8, .9, .55), (4.6, .4, .25), (.0, .9, .2)))
    for turn in range(4):
        c, s = ((1, 0), (0, 1), (-1, 0), (0, -1))[turn]
        at = lambda u, v: (u * c - v * s, u * s + v * c)
        far = 34.9 if turn == 1 else end
        side(m, at(24.4, -t), at(far, -t), eave, 6.0, win=(2.0, 3.4, 5.0), **look)
        side(m, at(far, t), at(24.4, t), eave, 6.0, win=(2.0, 3.4, 5.0), **look)
        F, w = between(at(far, -t), at(far, t))
        door, light = round_top(2.6, 5.0, 0, -.4), round_top(2.8, 5.4, 0, 7.0)
        if turn == 1:                                             # here the chapel touches the hospital
            wall(m, F, 0, box(-t, -1.5, t, eave), [], .5)
        else:
            m.relief(F, door, -.6, -.55, DARK, sides=False)
            m.relief(F, light, -.5, -.45, GLASS, sides=False)
            for q in (door, light):
                m.relief(F, q.buffer(.35, join_style="mitre").difference(q).intersection(box(-9, 0, 9, 30)), 0, .16)
            wall(m, F, 0, box(-t, -1.5, t, eave), [door, light], .5)
            for y, high, out in ((6.0, .5, .35), (eave - .8, .9, .55)):
                m.ledge(F, -t - .2, t + .2, y, high, 0, out)
            for e in (-1, 1):
                LV.pilaster(m, F, e * (t - .7), 1.2, 0, eave - .9, .2)
        tent(m, at(8.0, 0), at(far, 0), t + .5, eave + .1, ridge, SLATE, 0 if turn == 1 else 5.5)
        # The chapel in the corner to the left of this arm.
        ring = [at(24.4, 7.0), at(24.4, 17.1), at(17.3, 24.1), at(7.1, 24.1)]
        for a, b in zip(ring[:-1], ring[1:]):
            side(m, a, b, eave, 9.5, win=(2.2, 3.6, 5.4), **look)
        o = at(15.4, 15.2)
        m.lathe((*o, 0), [(10.2, eave), (10.2, eave + .25), (9.6, eave + .3), (.5, 20.6), (.12, 21.0), (.05, 22.4), (0, 22.4)], 8, SLATE, True, math.pi / 8)
    # The octagon in the middle, its dome and the lantern.
    r, foot, top = 11.6, 14.0, 30.0
    c = [(r * math.cos(a), r * math.sin(a)) for a in np.arange(8) * math.pi / 4 + math.pi / 8]
    for k in range(8):
        F, l = between(c[k], c[(k + 1) % 8])
        hole = round_top(3.0, 6.6, 0, 21.4)
        m.relief(F, hole, -.5, -.45, GLASS, sides=False)
        m.relief(F, hole.buffer(.4, join_style="mitre").difference(hole), 0, .18)
        for x in (-.5, .5):
            m.block(F, x - .05, x + .05, 21.4, 27.4, -.44, -.36, TRAVERTINE)
        for y in np.arange(22.4, 27.5, 1.1):
            m.block(F, -1.5, 1.5, y - .04, y + .04, -.44, -.36, TRAVERTINE)
        wall(m, F, 0, box(-l / 2, foot, l / 2, top), [hole], .5)
        for e in (-1, 1):
            LV.pilaster(m, F, e * (l / 2 - .65), 1.0, foot, top - 1.2, .22)
        m.ledge(F, -l / 2 - .3, l / 2 + .3, top - 1.2, 1.3, 0, .8)
    a = np.radians(np.linspace(0, 74, 9))
    line = np.column_stack([(r + .3) * np.cos(a), top + .1 + 12.2 * np.sin(a)])
    m.lathe((0, 0, 0), [tuple(q) for q in line], 8, SLATE, True, math.pi / 8)
    PA.along(m, (0, 0, 0), line, 8, .22, .14, LEAD, math.pi / 8)
    for k in range(4):                                       # dormers low on the dome
        d = np.array([math.cos(k * math.pi / 2), math.sin(k * math.pi / 2), 0])
        T = Frame(d * 9.6, d)
        m.relief(T, round_top(2.0, 3.0, 0, top + 1.0), -2.4, .3, LEAD)
        m.relief(T, round_top(1.2, 2.2, 0, top + 1.3), .3, .34, GLASS, sides=False)
    PA.lantern(m, (0, 0, 0), 2.1, line[-1][1], 9.4, LEAD, LEAD)
    return shapely.union_all(list(plans.values()))


# --- The Observatoire ----------------------------------------------------------------------------------------------

def observatoire(m, plans):
    """Perrault, 1672: a plain block turned to the south, without iron or wood, on the meridian of Paris. The white dome came in the 1840s.
    u to the south, v to the east."""
    whole = surveyed = shapely.union_all(list(plans.values()))
    towers = [whole.intersection(box(11.5, -30, 30, -12.4)), whole.intersection(box(11.5, 12.6, 30, 30))]
    north = whole.intersection(box(-20, -10, -4.35, 10))
    main = PA.less(whole, [*towers, north]).buffer(-.05).buffer(.05, join_style="mitre")
    kind = lambda p, n, court: "cassini_garden" if n[0] > .3 or p[0] > 10 else "cassini"
    PA.house(m, [(main, 25.8, PA.FLAT, kind), (north, 25.8, PA.FLAT, kind), *((t, 25.8, PA.FLAT, kind) for t in towers)])
    o = towers[1].centroid
    at = (o.x, o.y, 0)
    m.lathe(at, [(5.9, 25.8), (5.9, 28.2), (6.15, 28.3), (6.15, 28.7), (5.9, 28.8)], 32, TRAVERTINE)
    end = PA.dome(m, at, 5.9, 28.8, 5.2, 16, TRAVERTINE, 89, 32, TRAVERTINE)
    m.lathe(at, [(end[0], end[1]), (0, end[1] + .1)], 16, TRAVERTINE)
    for s in (-1, 1):                                             # the shutters of the slit
        a = np.radians(np.linspace(2, 100, 14))
        line = np.column_stack([6.0 * np.cos(a), 28.8 + 5.3 * np.sin(a)])
        p = np.array([(at[0] + x, at[1] + s * .8, z) for x, z in line])
        bars(m, p[:-1], p[1:], .12, LEAD)
    m.lathe((3.0, 1.0, 0), [(2.4, 25.8), (2.4, 27.0), (2.3, 27.6), (1.7, 28.4), (.8, 28.9), (0, 29.0)], 20, TRAVERTINE)
    m.block(Frame((12.0, -3.0, 0), (1.0, 0, 0)), -2.0, 2.0, 25.8, 28.0, -1.6, 1.6)
    return surveyed


# --- Place Denfert-Rochereau ------------------------------------------------------------------------------------------

def lion(m, plans):
    """Bartholdi's lion of Belfort at a third of its size, in beaten copper, 1880. u: from its tail to its head."""
    F = Frame((0, 0, 0), (0, -1.0, 0))
    m.relief(F, box(-5.6, -1.0, 5.6, .5), -3.2, 3.2, back=True)
    m.relief(F, box(-5.1, .5, 5.1, 2.4), -2.7, 2.7, back=True)
    for k in range(4):
        n = ((0, -1.0), (1.0, 0), (0, 1.0), (-1.0, 0))[k]
        w, d = (2.7, 5.1) if k % 2 else (5.1, 2.7)
        m.ledge(Frame((0, 0, 0), (*n, 0)), -w - .1, w + .1, 2.1, .4, d, .3)
    m.relief(F, box(-4.4, 2.4, 4.4, 2.75), -1.5, 1.5, BRONZE, back=True)
    z = 2.75
    limb(m, [(-3.3, 0, z + .75), (-2.5, 0, z + 1.15), (-1.2, 0, z + 1.35), (.2, 0, z + 1.75), (1.4, 0, z + 2.2), (2.2, 0, z + 2.7)], (.75, 1.12, 1.0, 1.02, 1.2, .95), BRONZE, 14)
    for s in (-1, 1):
        limb(m, [(-2.9, s * .85, z + .95), (-2.1, s * 1.05, z + .85), (-1.3, s * 1.1, z + .5)], (.75, .72, .45), BRONZE, 10)             # thighs
        limb(m, [(-2.6, s * 1.15, z + .25), (-1.5, s * 1.2, z + .22), (-.7, s * 1.2, z + .2)], (.3, .24, .26), BRONZE)
        limb(m, [(1.5, s * .72, z + 2.0), (1.85, s * .8, z + 1.3), (2.05, s * .8, z + .6), (2.2, s * .8, z + .2)], (.56, .42, .3, .28), BRONZE, 10)      # forelegs
        limb(m, [(2.1, s * .8, z + .2), (2.6, s * .8, z + .2), (2.95, s * .8, z + .16)], (.27, .32, .24), BRONZE)
    limb(m, [(-3.7, .1, z + .8), (-4.0, .7, z + .4), (-3.3, 1.4, z + .2), (-2.2, 1.7, z + .15)], (.2, .16, .15, .24), BRONZE)
    # The mane in three tiers of locks, the face before it turned a little to its right.
    for x, high, r, n in ((1.75, 2.35, 1.12, 14), (2.05, 2.85, 1.0, 13), (2.3, 3.25, .8, 11)):
        c = np.array([x, 0, z + high])
        limb(m, [c + (-.5, 0, .1), c, c + (.42, 0, -.12)], (r * .7, r, r * .72), BRONZE, 14)
        for a in np.arange(n) * 2 * math.pi / n:
            m.buds(c + (.12, r * .93 * math.sin(a), r * .93 * math.cos(a)), (.24, .26, .42), BRONZE)
    limb(m, [(2.35, -.05, z + 3.3), (2.85, -.15, z + 3.3), (3.2, -.25, z + 3.1), (3.5, -.33, z + 3.0)], (.62, .56, .4, .3), BRONZE, 12)
    m.buds([(3.0, .1, z + 3.52), (3.05, -.5, z + 3.52), (3.72, -.38, z + 3.1), (3.3, -.28, z + 2.68)], (.2, .16, .12), BRONZE)          # brows, nose and jaw
    m.buds([(2.4, .5, z + 3.95), (2.4, -.6, z + 3.95)], (.14, .2, .26), BRONZE)
    limb(m, [(2.2, -1.6, z + .1), (3.4, 1.4, z + .14)], (.09, .06), BRONZE)                                                                  # the arrow under its paw
    return Polygon([(-5.7, -3.3), (5.7, -3.3), (5.7, 3.3), (-5.7, 3.3)])


def loggia(m, a, b, top):
    """The end of a pavilion: three arches on columns of round and square drums."""
    F, l = between(a, b)
    w, s = l / 2, min(l / 3.35, 3.7)
    arches = [round_top(s * .74, 4.5 + s * .37, k * s, -.2) for k in (-1, 0, 1)]
    windows = [box(k * s - .6, 7.0, k * s + .6, 9.4) for k in (-1, 0, 1)]
    for q in arches:
        m.relief(F, q, -1.6, -1.55, DARK, sides=False)
        m.relief(F, q.buffer(.45, join_style="mitre").difference(q.buffer(.02)).intersection(box(-w, 4.2, w, 8)), 0, .18)
    for q in windows:
        m.relief(F, q, -.35, -.3, GLASS, sides=False)
        m.relief(F, q.buffer(.2, join_style="mitre").difference(q), 0, .12)
    wall(m, F, 0, box(-w, -1.5, w, top), arches + windows, .6)
    for k in (-1.5, -.5, .5, 1.5):
        at = F.at([k * s, 0], -.1)
        column(m, at, .34, 4.3)
        for y in np.arange(.5, 3.8, 1.1):
            m.block(F, k * s - .5, k * s + .5, y, y + .5, -.55, .45)
    for y, high, out in ((0, .3, .3), (5.9, .5, .4), (10.2, .4, .25), (12.2, 1.2, .9)):
        m.ledge(F, -w - out * .4, w + out * .4, y, high, 0, out)
    # Figures dancing hand in hand under the cornice.
    for x in np.arange(-w + .8, w - .5, 1.05):
        m.saint(F, x, 10.7, .0, 1.4, int(x * 7) % 5)


def pavilion(m, shape, rest):
    top = 13.4
    PA.house(m, [(shape, top, [(3.0, 14.1), (6.0, 15.0)], lambda p, n, court: None if abs(n[1]) > .8 else "ledoux")] + ([(rest, 7.2, [(1.5, 7.9)], lambda p, n, court: "annex")] if rest is not None else []))
    x0, y0, x1, y1 = shape.bounds
    loggia(m, (x0, y0), (x1, y0), top)
    loggia(m, (x1, y1), (x0, y1), top)


def denfert(m, plans):
    """The pavilion on the east side of the road, by the way down to the catacombs. v to the north-east, along the road."""
    pavilion(m, box(-6.25, -8.6, 6.25, 8.6), None)
    return shapely.union_all([*plans.values(), box(-6.25, -8.6, 6.25, 8.6)])


def denfert_west(m, plans):
    """Its twin across the road, with the low offices that grew round it."""
    whole = shapely.union_all(list(plans.values()))
    x0, y0, x1, y1 = whole.bounds
    mine = box(x1 - 12.5, y0, x1, y0 + 17.2)
    pavilion(m, mine, PA.less(whole, [mine]))
    return whole.union(mine)


# --- Churches ---------------------------------------------------------------------------------------------------------

def montrouge(m, plans):
    """Saint-Pierre de Montrouge, Vaudremer, 1872: a Roman basilica with a tall tower over the door, where two avenues part."""
    out = parish(m, plans, 6.8, -8.0, 48.0, (6.8, -20.6, 20.1), 10.0, 11.8, 18.2, 22.4, [(53.0, 0.0, 4.9, 43.0, 58.0, 33.0, -1.5, (3, 5.4))],
        finish=TILE, aisles=(1.5, 3.2, 3.6), lights_=(1.5, 3.4), pitch=5.3, flyers=False, doors=(3.4, 6.2), eye=1.8)
    lights = lambda k: [round_top(1.5, 3.6, x, 22.6) for x in (-3.6, 0, 3.6)]
    tower(m, 0, 0, 7.0, 16.0, 27.4, lights, ((21.4, .4, .3), (26.6, .8, .5)), .5, .2)
    m.lathe((0, 0, 0), [(10.4, 27.4), (10.3, 27.6), (.1, 32.2), (0, 32.3)], 4, TILE, True, math.pi / 4)
    return out


def gare(m, plans):
    """Notre-Dame de la Gare, Naissant, 1864: white, alone in the middle of its square."""
    return parish(m, plans, 6.0, -15.4, 32.7, (.01, -1.0, 1.0), 9.6, 12.0, 17.0, 21.0, [(29.4, 0.4, 3.5, 25.0, 37.0, 18.0, -1.5, (1, 5.0))], cover=LEAD,
        aisles=(1.5, 3.8, 3.2), lights_=(1.4, 3.2), pitch=4.9, flyers=False, doors=(2.6, 5.2), eye=1.7,
        body=box(-60, -11.9, 60, 11.9), sacristy=[(box(-6.2, 11.9, 9, 22), 5.6, 7.8), (box(-6.2, -22, 9, -11.4), 5.6, 7.8)])


def anne(m, plans):
    """Sainte-Anne de la Butte-aux-Cailles, 1912: Byzantine, with a dome over the crossing and two more on its towers, paid for by a maker of chocolate."""
    out = parish(m, plans, 6.4, -12.0, 36.6, (6.2, -17.9, 18.3), 11.0, 16.4, 23.6, 28.0, [], aisles=(1.6, 4.6, 3.2), lights_=(1.6, 3.4), pitch=5.6, flyers=False,
        body=box(-17.6, -40, 60, 40), doors=(3.4, 6.6), eye=2.5)
    for v in (-8.0, 8.4):
        tower(m, 33.0, v, 3.3, -1.5, 31.0, lambda k: [round_top(1.1, 5.0, x, 24.0) for x in (-1.2, 1.2)], ((11.0, .4, .3), (22.4, .5, .35), (30.2, .9, .6)), .6, .25)
        at = (33.0, v, 0)
        m.lathe(at, [(3.1, 31.0), (3.1, 34.0), (3.4, 34.3), (3.4, 34.7)], 8, STONE, True, math.pi / 8)
        for k in range(8):
            d = np.array([math.cos(k * math.pi / 4), math.sin(k * math.pi / 4), 0])
            m.relief(Frame(np.array(at) + d * 2.88, d), round_top(1.0, 2.3, 0, 31.3), 0, .04, DARK, sides=False)
        end = PA.dome(m, at, 3.1, 34.7, 4.6, 8, STONE, 80, 16, STONE)
        PA.lantern(m, at, .7, end[1], 3.6, STONE, LEAD)
    at = (0, 0, 0)
    m.lathe(at, [(7.0, 26.0), (6.0, 28.6), (5.6, 28.8), (5.6, 33.4), (6.1, 33.8), (6.1, 34.3)], 16, STONE, True)
    for k in range(16):
        a = (k + .5) * math.pi / 8
        d = np.array([math.cos(a), math.sin(a), 0])
        m.relief(Frame(d * 5.52, d), round_top(1.1, 3.4, 0, 29.4), 0, .05, GLASS, sides=False)
    end = PA.dome(m, at, 5.7, 34.3, 5.2, 16, LEAD, 80, 32, LEAD)
    PA.lantern(m, at, 1.0, end[1], 3.2, STONE, LEAD)
    return out


def lambert(m, plans):
    """Saint-Lambert de Vaugirard, Naissant, 1856, for the village that became part of Paris four years later."""
    return parish(m, plans, 5.0, -11.0, 31.4, (4.4, -12.9, 12.8), 9.0, 11.2, 16.4, 20.6, [(30.2, -.7, 3.3, 27.0, 39.5, 19.6, -1.5, (2, 5.0))],
        aisles=(1.5, 3.4, 2.8), lights_=(1.4, 3.0), pitch=4.9, flyers=False, doors=(2.4, 4.8), eye=1.5, nave=TILE)


def bercy(m, plans):
    """Notre-Dame de Bercy on Place Lachambeaudie: a Roman basilica with the porch of a temple, alone in the middle of its square."""
    h, w, front, back, high, ridge = 4.6, 9.05, 27.0, -12.2, 14.6, 17.5
    crown = ((high - .6, .6, .4),)
    for s in (-1, 1):
        turn = lambda a, b: (a, b) if s > 0 else (b, a)
        # The nave above its aisles, the choir above the two sacristies.
        side(m, *turn((front, s * h), (4.85, s * h)), high, 4.4, low=8.4, win=(1.5, 1.6, 2.4), sill=10.7, arched=True, ledges=crown)
        side(m, *turn((-4.85, s * h), (back, s * h)), high, 4.0, low=7.8, win=(1.4, 1.6, 2.4), sill=10.7, arched=True, ledges=crown)
        side(m, *turn((front, s * w), (4.85, s * w)), 8.4, 4.4, win=(1.7, 2.6, 3.7), sill=2.9, arched=True, ledges=((0, .5, .15), (7.8, .6, .35)))
        plane(m, [(front, s * (w + .3), 8.4), (4.85, s * (w + .3), 8.4), (4.85, s * h, 10.2), (front, s * h, 10.2)], LEAD)
        # The arms of the cross: each one ends in a gable over a tall window.
        F = Frame((0, s * 9.15, 0), (0, s, 0))
        q = round_top(2.4, 6.0, 0, 5.6)
        m.relief(F, q, -.5, -.45, GLASS, sides=False)
        m.relief(F, q.buffer(.3, join_style="mitre").difference(q), 0, .14)
        wall(m, F, 0, box(-4.85, -1.5, 4.85, high), [q], .5)
        m.ledge(F, -4.95, 4.95, high - .6, .6, 0, .4)
        pediment(m, F, 0, high, 5.2, 2.6, .1)
        for u in (4.85, -4.85):
            side(m, *((u, a) for a in ((s * h, s * 9.15) if u * s > 0 else (s * 9.15, s * h))), high, 5, ledges=crown)
        # The sacristies.
        side(m, *turn((-4.85, s * 8.6), (-10.6, s * 8.6)), 7.6, 3.0, win=(1.2, 1.6, 2.0), sill=2.0, ledges=((7.1, .5, .3),))
        side(m, *((-10.6, a) for a in ((s * 8.6, s * h) if s > 0 else (s * h, s * 8.6))), 7.6, 5, ledges=((7.1, .5, .3),))
        plane(m, [(-4.85, s * 8.8, 7.6), (-10.8, s * 8.8, 7.6), (-10.8, s * h, 9.0), (-4.85, s * h, 9.0)], LEAD)
        m.relief(Frame((-10.6, 0, 0), (-1, 0, 0)), Polygon([(-s * 8.6, 7.5), (-s * h, 7.5), (-s * h, 8.95)]), -.2, 0)
    side(m, (back, h), (back, -h), high, 9.2, ledges=crown)
    pediment(m, Frame((back, 0, 0), (-1, 0, 0)), 0, high, 5.0, ridge - high, .1)
    tent(m, (back, 0), (front, 0), h + .4, high, ridge, LEAD)
    tent(m, (0, -9.2), (0, 9.2), 5.2, high, ridge - .3, LEAD)
    # A little belfry over the choir.
    at = (-9.2, 0, 0)
    m.lathe(at, [(2.1, 15.0), (2.1, 18.6), (2.4, 18.8), (2.4, 19.1), (.1, 21.2), (0, 21.3)], 4, LEAD, True, math.pi / 4)
    for k in range(4):
        d = (math.cos(k * math.pi / 2), math.sin(k * math.pi / 2), 0)
        m.relief(Frame(np.array(at) + np.array(d) * 1.485, d), round_top(1.1, 1.9, 0, 16.4), 0, .03, DARK, sides=False)
    m.block(Frame(at, (1, 0, 0)), -.05, .05, 21.2, 22.7, -.05, .05, IRON)
    m.block(Frame(at, (1, 0, 0)), -.4, .4, 22.0, 22.1, -.05, .05, IRON)
    # The front: a round window in the gable, behind four columns.
    F = Frame((front, 0, 0), (1, 0, 0))
    door, eye = box(-1.3, 0, 1.3, 5.0), disc(0, 12.6, 1.0, 8)
    m.relief(F, door, -.5, -.42, WOOD, sides=False)
    m.relief(F, door.buffer(.35, join_style="mitre").difference(door).intersection(box(-3, 0, 3, 9)), 0, .2)
    m.relief(F, eye, -.5, -.45, GLASS, sides=False)
    m.relief(F, disc(0, 12.6, 1.35, 8).difference(eye), 0, .16)
    wall(m, F, 0, box(-h, -1.5, h, high), [door, eye], .5)
    m.ledge(F, -h - .1, h + .1, high - .6, .6, 0, .4)
    pediment(m, F, 0, high, h + .5, ridge - high + .1, .1)
    for s in (-1, 1):
        x0, x1 = sorted((s * h, s * w))
        q = round_top(1.5, 3.4, s * 6.8, 2.9)
        m.relief(F, q, -.4, -.35, GLASS, sides=False)
        wall(m, F, 0, Polygon([(x0, -1.5), (x1, -1.5), (x1, 8.4 if s > 0 else 10.2), (x0, 10.2 if s > 0 else 8.4)]), [q], .4)
        m.ledge(F, x0, x1, 7.8, .6, 0, .35)
    for i in range(3):
        m.block(F, -5.0 - (2 - i) * .35, 5.0 + (2 - i) * .35, -.6, .15 * (i + 1), -.1, 3.1 + (2 - i) * .35)
    for x in (-3.9, -1.3, 1.3, 3.9):
        column(m, F.at([x, .45], 2.35), .47, 7.4)
    m.block(F, -4.6, 4.6, 7.85, 9.3, -.2, 2.85)
    m.relief(Frame((front, 0, 7.84), (0, 0, -1)), box(-3, -4.6, 3, 4.6).intersection(box(-2.85, -4.6, 2.85, 4.6)), -.02, 0, sides=False)
    m.ledge(F, -4.7, 4.7, 8.9, .4, 2.85, .3)
    pediment(m, F, 0, 9.3, 4.95, 2.0, 2.85, 3.0)
    return shapely.union_all(list(plans.values())).difference(box(front, -6, front + 9, 6))


def brancion(m, plans):
    """The hall of the horse market, 1907: thirteen roofs across it on thin iron columns, one step lower each, as the street goes down. The slaughterhouses
    beside it had just made way for the park."""
    n, half, long = 13, 13.0, 126.1
    s = long / n
    feet = []
    down = lambda q, finish: m.quads([q], [-UP], finish)
    for i in range(n + 1):
        u = -long / 2 + i * s
        z = -u / 15
        for v in (-12.7, -4.3, 4.3, 12.7):
            m.lathe((u, v, z), [(.26, -.6), (.26, .35), (.13, .5), (.10, 3.7), (.22, 4.1), (.22, 4.4)], 8, IRON)
            feet.append(box(u - .22, v - .22, u + .22, v + .22))
        m.block(Frame((u, 0, z), (1, 0, 0)), -half, half, 4.05, 4.45, -.08, .08, IRON)
        m.block(Frame((u, 0, z), (-1, 0, 0)), -half, half, 4.05, 4.45, -.08, .08, IRON)
        if i == n:
            break
        a, b, c = u, u + s / 2, u + s
        z = -b / 15
        # Tiles on the side of the sun, glass and zinc towards the north.
        for x0, z0, x1, z1, finish in ((a, 4.4, b, 6.5, TILE), (b, 6.5, c, 4.4, LEAD)):
            q = [(x0, -half - .4, z + z0), (x1, -half - .4, z + z1), (x1, half + .4, z + z1), (x0, half + .4, z + z0)]
            plane(m, q, finish)
            down([(*p[:2], p[2] - .08) for p in q], WOOD if finish == TILE else LEAD)
        for e in (-1, 1):
            F = Frame((b, e * half, z), (0, e, 0))
            t = Polygon([(-s / 2, 4.4), (s / 2, 4.4), (0, 6.5)])
            glass = t.buffer(-.22, join_style="mitre")
            m.relief(F, t.difference(glass), -.06, .06, IRON, back=True)
            m.relief(F, glass, -.02, .02, GLASS, back=True, sides=False)
            for x in (-2.4, -1.2, 0, 1.2, 2.4):
                m.block(F, x - .04, x + .04, 4.4, 6.5 - abs(x) * 4.2 / s, -.05, .05, IRON)
            m.block(F, -s / 2, s / 2, 4.05, 4.45, -.08, .08, IRON)
            m.block(Frame((b, e * half, z), (0, -e, 0)), -s / 2, s / 2, 4.05, 4.45, -.08, .08, IRON)
    return shapely.union_all(feet)


def edison(m, plans):
    """Eighteen floors of flats with a street through them. u along the street; its neighbours close both sides."""
    low, top, w = 5.4, 60.4, 11.4
    floors = 18
    each = (top - 1.2 - low - .6) / floors
    for e in (-1, 1):
        F = Frame((e * 7.0, 0, 0), (e, 0, 0))
        m.relief(F, box(-w, low, w, top), -7.0, 0, CONCRETE)
        for k in range(floors):
            y = low + .6 + k * each
            m.block(F, -w, w, y - .28, y, 0, .10, CONCRETE)
            for x in np.arange(-9.6, 9.7, 3.2):
                q = box(x - .85, y + .75, x + .85, y + each - .55)
                m.relief(F, q, 0, .03, GLASS, sides=False)
                m.relief(F, q.buffer(.09, join_style="mitre").difference(q), 0, .08, STONE)
                m.block(F, x - .03, x + .03, y + .75, y + each - .55, .03, .07, STONE)
        m.block(F, -w, w, top - .3, top + .5, -.3, .12, CONCRETE)
        # Two walls that carry it, right and left of the street.
        for s in (-1, 1):
            m.block(F, *sorted((s * w, s * (w - .9))), -1.0, low, -7.0, -.2, CONCRETE)
    return Polygon()


#         middle (Lambert 93), direction of u (degrees from the east), level of the ground, houses of the survey they replace
PLACES = {
    "omnisports": (654386.48, 6860017.99, 39.0, 33.0, ("0000000000169320",)),
    "salpetriere": (653329.0, 6860065.0, 25.6, 37.6, ("0000000241933019",)),
    "observatoire": (651300.0, 6859815.0, -90.0, 60.6, ("0000000241913483",)),
    "lion": (651000.3, 6859571.4, -120.0, 62.9, ("0000000241905384",)),
    "denfert": (650993.95, 6859516.3, -30.0, 62.8, ("0000000241905498",)),
    "denfert_west": (650955.0, 6859538.0, -30.0, 62.8, ("0000000241905418",)),
    "montrouge": (650600.58, 6858973.31, -98.0, 65.4, ("0000000241915029", "0000000241915030")),
    "gare": (653633.2, 6859042.0, 131.0, 51.3, ("0000000241915941",)),
    "anne": (652280.0, 6858659.5, -59.8, 53.0, ("0000000241911191", "0000000241911192", "0000000241911194")),
    "lambert": (648495.5, 6860184.75, -53.7, 40.2, ("0000000241920600",)),
    "bercy": (655028.3, 6859766.4, 219.5, 33.6, ("0000000240739768",)),
    "brancion": (648765.4, 6859234.1, 68.25, 58.6, ("0000000241902647", "0000000241902597")),
    "edison": (652847.9, 6859072.1, 26.9, 58.5, ())}


def build(name, homes, survey, part=0):
    return PA.placed(PLACES[name], globals()[name], homes, survey, part)
