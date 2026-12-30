"""The famous cafés and restaurants of 1984 for bake.py: Deux Magots, Flore, Lipp, Closerie des Lilas, Coupole, Maxim's and Fouquet's, each with the house it is in.

Their names are the real ones, in the letters that photos show (`lettering.py`). Ground plans and heights come from the register and the
laser scan, the fronts from photos. The Coupole is that of 1927, low and white: the offices above it are of 1987. `TERRACES` are the tables before them, for cafes.py.
Local coordinates (m): u points to the street, v to the left of whoever comes out of the door, z up.
"""
import math

import numpy as np
import shapely
from shapely.geometry import LineString, Point, Polygon, box

import fronts as FR
import lettering as LT
import mansions as HM
import palaces as PA
from churches import GOLD, SLATE, between
from fire_stations import GATE_GREEN, VINE
from fronts import CREAM, NEON, front, slab
from louvre import CLAY, PAINT
from mansions import FLAT, block, chimneys, hip, immeuble, mansard, whole_of
from metro_roofs import LAVA
from monuments import SCARLET
from monuments_west import PANE
from notre_dame import DARK, GLASS, IRON, LEAD, STONE, UP, WOOD, Frame
from towers import SMOKE
from villette import CANVAS

USES = (FR, HM, LT)


# --- What cafés are made of -----------------------------------------------------------------------------------------------------------------------------

def cloth(m, q, finish):
    """Four corners of cloth, seen from both sides."""
    q = np.array(q, float)
    n = np.cross(q[1] - q[0], q[2] - q[0])
    if np.linalg.norm(n) < 1e-6:
        n = np.cross(q[2] - q[0], q[3] - q[0])
    n = n / np.linalg.norm(n)
    m.quads(q[None], n[None], finish)
    m.quads(q[None, ::-1], -n[None], finish)


def outside(line, out):
    """A line of walls moved out to the right by so much, with mitred corners."""
    p = np.array(line, float)
    d = np.diff(p, axis=0)
    d /= np.hypot(*d.T)[:, None]
    n = np.column_stack([d[:, 1], -d[:, 0]])
    a, b = np.vstack([n[:1], n]), np.vstack([n, n[-1:]])
    mid = a + b
    return p + mid * (2 * out / (mid ** 2).sum(axis=1))[:, None]


def awning(m, line, y, out, drop, finish, edge=None, valance=.3, start=.05, box_=True):
    """A canopy of cloth along walls (the street on their right): from y at the wall down to y - drop at its edge, with a strip that hangs from it."""
    p, q = outside(line, start), outside(line, out)
    for a, b, c, d in zip(p[:-1], p[1:], q[1:], q[:-1]):
        cloth(m, [(*d, y - drop), (*c, y - drop), (*b, y), (*a, y)], finish)
        cloth(m, [(*d, y - drop - valance), (*c, y - drop - valance), (*c, y - drop), (*d, y - drop)], edge or finish)
        if box_:                                                  # the case it rolls into
            F, l = between(a, b)
            m.block(F, -l / 2, l / 2, y - .02, y + .2, 0, .16, edge or finish)
    for i in (0, -1):                                             # its ends hang down like the front
        cloth(m, [(*p[i], y - drop - valance), (*q[i], y - drop - valance), (*q[i], y - drop), (*p[i], y)], edge or finish)


def glazed(m, a, b, high, wood, low=-.6, foot=.62, pitch=1.25, band=.45, z=.06, door=(), glass=SMOKE, both=False):
    """A front of wood and glass from a to b: a panel below, panes between posts, narrow ones above, a board on top. door: places of doors (m from the middle)."""
    F, l = between(a, b)
    if l < .3:
        return F, l
    m.relief(F, box(-l / 2, low, l / 2, high), z - .03, z, glass, sides=False, back=both)
    m.block(F, -l / 2, l / 2, low, foot, z, z + .07, wood)
    m.block(F, -l / 2, l / 2, high - band, high, z, z + .10, wood)
    n = max(int(round(l / pitch)), 1)
    x = -l / 2 + np.arange(n + 1) * l / n
    posts = [(max(q - .05, -l / 2), foot, min(q + .05, l / 2), high - band) for q in x] + [(-l / 2, high - band - .62, l / 2, high - band - .54)]
    for q in posts:
        m.relief(F, box(*q), z, z + .05, wood)
    for d in door:                                                # double doors with glass down to the knee
        m.relief(F, box(d - .85, low, d + .85, 2.35), z + .07, z + .10, wood)
        for e in (-1, 1):
            m.relief(F, box(d + e * .42 - .33, .35, d + e * .42 + .33, 2.2), z + .10, z + .11, glass, sides=False)
            m.relief(F, box(d + e * .10 - .015, .9, d + e * .10 + .015, 1.3), z + .11, z + .15, GOLD)
    return F, l


def veranda(m, shape, high, wood, roof=LEAD, foot=.62, pitch=1.25, skip=None, door=(), glass=SMOKE):
    """A room of glass on the pavement. skip: walls that touch this are left out."""
    c = np.array(shapely.geometry.polygon.orient(shape, 1.0).exterior.coords)
    k = 0
    for a, b in zip(c[:-1], c[1:]):
        if skip is not None and skip.buffer(.35).contains(LineString([a, b])):
            continue
        glazed(m, a, b, high, wood, foot=foot, pitch=pitch, door=door if k == 0 and door else (), glass=glass, z=.0)
        k += 1
    slab(m, shape.buffer(.12, join_style="mitre"), high + .1, roof)
    slab(m, shape.buffer(.12, join_style="mitre"), high, PAINT, up=False)
    e = np.array(shapely.geometry.polygon.orient(shape.buffer(.12, join_style="mitre"), 1.0).exterior.coords)
    for a, b in zip(e[:-1], e[1:]):
        F, l = between(a, b)
        m.relief(F, box(-l / 2, high, l / 2, high + .1), -.1, 0, wood, sides=False)


def plants(m, line, y0, y1, out=.35, luck=0, step=.42, flowers=None):
    """Green that hangs over a ledge or grows in boxes, along walls."""
    rng = np.random.default_rng(1700 + luck)
    for a, b in zip(line[:-1], line[1:]):
        F, l = between(a, b)
        n = max(int(l / step), 1)
        for y in np.arange(y0, y1, step * .85):
            x = -l / 2 + (np.arange(n) + rng.random(n) * .8 + .1) * l / n
            s = rng.uniform(.22, .42, (n, 1)) * [1.0, 1.0, 1.15]
            m.buds(F.at(np.column_stack([x, y + rng.normal(0, .1, n)]), rng.uniform(.1, out, n)), s, VINE)
        if flowers is not None:
            k = max(int(l * 1.3), 1)
            m.buds(F.at(np.column_stack([rng.uniform(-l / 2, l / 2, k), rng.uniform(y0, y1, k)]), np.full(k, out + .24)), (.09, .09, .09), flowers)


def hedge(m, line, high=1.0, wide=.6, tub=GATE_GREEN, luck=0):
    """Bushes in long boxes, both sides of a line."""
    rng = np.random.default_rng(2600 + luck)
    for a, b in zip(line[:-1], line[1:]):
        a, b = np.array(a, float), np.array(b, float)
        l = float(np.hypot(*(b - a)))
        F, _ = between(a, b)
        for G in (F.moved(z=wide / 2), Frame(tuple(np.array(F.o) - np.array(F.n) * wide / 2), tuple(-np.array(F.n)))):
            m.relief(G, box(-l / 2, -.5, l / 2, .42), -.05, 0, tub)
        slab(m, LineString([a, b]).buffer(wide / 2, cap_style="flat"), .40, WOOD)
        n = max(int(l / .34), 1)
        for y in np.arange(.55, high, .3):
            for side in (-1, 1):
                t = (np.arange(n) + rng.random(n)) / n
                at = a + (b - a) * t[:, None] + np.array(F.n)[:2] * (side * wide * .24 + rng.normal(0, .05, n))[:, None]
                m.buds(np.column_stack([at, y + rng.normal(0, .06, n)]), rng.uniform(.2, .32, (n, 1)) * [1, 1, 1.0], VINE)


def globes(m, places, y, r=.17):
    for u, v in places:
        m.lathe((u, v, 0), [(0, y - r), (r * .8, y - r * .6), (r, y), (r * .8, y + r * .6), (0, y + r)], 8, PAINT)


def dome(m, u, v, r, foot, high, finish=SLATE):
    m.lathe((u, v, 0), [(r + .15, foot), (r, foot + .15), (r * .97, foot + high * .3), (r * .8, foot + high * .62), (r * .5, foot + high * .85), (r * .22, foot + high * .95), (r * .2, foot + high * 1.05), (0, foot + high * 1.35)], 16, finish)


def round_eye(m, F, x, y, r, z):
    m.relief(F, Point(x, y).buffer(r * 1.35, quad_segs=5).difference(Point(x, y).buffer(r, quad_segs=5)), z - .2, z + .12, STONE)
    m.relief(F, Point(x, y).buffer(r, quad_segs=5), z - .1, z, GLASS, sides=False)


# --- Saint-Germain-des-Prés -------------------------------------------------------------------------------------------------------------------------------

MAGOTS = immeuble((4.7, 7.9, 11.2, 14.3, 17.2), 20.0, pitch=2.9, rails=(1, -1), each=(0, 2, 3), crowns=(1, 2), rough=[(4.7, 7.5, .42)], dormers=dict(kind="stone", y=.3, wide=1.1, high=1.7, every=1, inner=True))


def magots(m, plans, site):
    whole = whole_of(plans)
    block(m, whole, site, MAGOTS, 20.0, mansard(20.0, 3.2, 1.4, .9, 4.2))
    chimneys(m, [(4, -8, (0, 1), 3.0), (4, 5, (0, 1), 3.0), (-9, -14, (1, 0), 2.6)], 22, 26.6)
    square, corner, street = (-6.0, -14.87), (12.89, -11.55), (14.82, -9.31)
    line = [square, corner, street, (14.72, 7.6)]
    for a, b, d in ((square, corner, (3.0,)), (corner, street, (0.0,)), (street, line[3], (-1.0,))):
        glazed(m, a, b, 4.2, WOOD, door=d)
    awning(m, line, 4.25, 3.6, 1.25, CANVAS, GATE_GREEN, .38)
    F, l = between(corner, street)
    m.block(F, -l / 2 - .5, l / 2 + .5, 4.65, 5.55, .1, .4, DARK)                                          # the board that carries the name
    plants(m, [square, corner, street, (14.72, 7.6)], 7.95, 8.1, .75, 1, .9)
    LT.word(m, F, "playfair", "LES DEUX MAGOTS", 0, 4.86, .5, .4, .06, PAINT, fit=l + .7)
    LT.on_edge(m, line, 3.6, 2.71, "playfair", (["LES DEUX MAGOTS"] * 2, "LES DEUX MAGOTS", ["LES DEUX MAGOTS"] * 2), .21, CREAM)
    return whole


FLORE = immeuble((4.6, 7.7, 11.0, 14.2, 17.4), 20.9, pitch=2.7, rails=(1, -1), each=(2, 3), crowns=(1, 2), dormers=dict(kind="zinc", y=.2, wide=1.1, high=1.5, inner=True))


def flore(m, plans, site):
    whole = whole_of(plans)
    block(m, whole, site, FLORE, 20.9, [(.35, 21.15), (1.5, 23.4), (6.5, 24.4)])
    chimneys(m, [(-4.5, 2.5, (0, 1), 2.4), (-9, 0, (0, 1), 2.6)], 23, 27.0)
    line = [(3.17, -7.25), (3.09, 6.13), (.79, 8.06), (-5.45, 7.06), (-8.6, 6.6)]
    for a, b, d in zip(line[:-1], line[1:], ((-3.0,), (0.0,), (), ())):
        glazed(m, a, b, 4.1, GATE_GREEN, door=d)
    awning(m, line, 4.15, 3.0, 1.0, CANVAS, PAINT, .4)
    plants(m, line, 4.75, 7.5, .5, 2, .46, SCARLET)
    F, l = between(line[1], line[2])
    m.block(F, -l / 2, l / 2, 4.6, 5.7, .5, .75, DARK)
    globes(m, [tuple(q) for q in outside(line, 1.6)[1:3]], 3.05)
    LT.word(m, F, "pacifico", "Café de Flore", 0, 4.95, .42, .75, .05, PAINT, fit=l - .3)
    LT.on_edge(m, line, 3.0, 2.86, "besley", (["CAFÉ DE FLORE"] * 2, "CAFÉ DE FLORE", "CAFÉ DE FLORE", None), .2, GATE_GREEN)
    return whole


LIPP = dict(immeuble((4.4, 8.4, 11.6, 14.6), 17.6, pitch=1.9, wide=1.05, rails=(), each=(1, 2, 3), ground=None), rows=[dict(y=.0, high=3.6, wide=1.5, fill="door", only=[0]), dict(y=4.9, high=2.3, wide=1.1, only=[0]),
    *[dict(y=y, high=h, wide=1.05, rail=1, frame=.14) for y, h in ((8.7, 2.1), (11.8, 2.0), (14.8, 1.8))]], ledges=[(8.1, .3, .25), (11.35, .2, .12), (17.2, .4, .45)], dormers=dict(kind="zinc", y=.3, wide=1.1, high=1.6))


def lipp(m, plans, site):
    """Two storeys of dark red wood on a narrow house, and a room of glass before it."""
    glass = box(-2.28, -3.75, .2, 3.67)
    house = whole_of({k: g for k, g in plans.items() if g.area > 40})
    block(m, house, site, lambda p, n, l: LIPP if n[0] > .7 else HM.COURT, 17.6, [(.35, 17.85), (1.6, 21.2), (6.0, 23.9)], court=HM.COURT)
    chimneys(m, [(-8, 4.9, (1, 0), 2.6)], 22, 26.0)
    F, l = between((-2.28, -3.72), (-2.28, 3.68))
    m.relief(F, box(-l / 2, -1, l / 2, 8.05), .02, .16, CLAY)                                              # panels, pillars, four windows, a cornice
    for k in range(4):
        x = (k - 1.5) * 1.72
        m.relief(F, box(x - .55, 5.15, x + .55, 7.1), .16, .17, GLASS, sides=False)
        m.relief(F, box(x - .66, 5.04, x + .66, 7.21).difference(box(x - .55, 5.15, x + .55, 7.1)), .16, .23, CLAY)
        FR.flat_quads(m, F, [(x - .025, 5.15, x + .025, 7.1), (x - .55, 6.55, x + .55, 6.6)], .19, CLAY)
        cloth(m, F.at([[x - .56, 6.7], [x + .56, 6.7], [x + .56, 7.12], [x - .56, 7.12]], np.array([.62, .62, .2, .2])), LAVA)
    for x in np.arange(-2, 3) * 1.72:
        m.block(F, max(x - .16, -l / 2), min(x + .16, l / 2), 4.8, 7.45, .16, .28, CLAY)
    m.block(F, -l / 2, l / 2, 7.45, 8.05, .16, .34, CLAY)
    m.ledge(F, -l / 2, l / 2, 8.05, .22, .16, .4, CLAY)
    m.ledge(F, -l / 2, l / 2, 4.6, .2, .16, .3, CLAY)
    FR.dial(m, F, -1.72, 6.6, .3, .30, None, PAINT)
    m.lathe(F.at([1.72, 5.4], .34), [(0, 0), (.16, .15), (.2, .7), (.12, 1.1), (0, 1.25)], 8, GOLD)
    veranda(m, glass, 2.9, CLAY, LEAD, .85, 1.45, house, (0,))
    awning(m, [(-2.1, -3.95), (-2.1, 3.9)], 4.5, 3.4, 1.35, LAVA, PAINT, .42)
    LT.word(m, F, "jost", "BRASSERIE LIPP", 0, 7.56, .36, .34, .06, NEON, gap=.2)
    LT.on_edge(m, [(-2.1, -3.95), (-2.1, 3.9)], 3.4, 2.83, "archivo", (["BRASSERIE", "LIPP"],), .24, LAVA)
    return house.union(glass)


# --- Montparnasse -----------------------------------------------------------------------------------------------------------------------------------------

BOULEVARD = immeuble((4.5, 7.6, 10.7, 13.8, 16.9), 20.0, pitch=3.0, rails=(1, -1), each=(2, 3), dormers=dict(kind="zinc", y=.3, wide=1.1, high=1.6, inner=True))
COUPOLE = dict(pitch=3.5, rows=[dict(y=5.6, high=2.7, wide=2.9, fill="iron", frame=0, deep=.22)], ledges=[(4.9, .35, .25), (9.0, .4, .35)], order=[(5.3, 9.0, .5, .12, "strip")], finish=PAINT, trim=PAINT)


def coupole(m, plans, site):
    """The brasserie of 1927: two white storeys with a terrace on the roof, a long red canopy and a room of glass on the pavement; blocks of flats on both sides."""
    whole = whole_of({k: g for k, g in plans.items() if g.area > 300})
    middle = box(-24, -14.2, 0, 14.2)
    sides = whole.difference(middle)
    block(m, sides, site, lambda p, n, l: BOULEVARD if n[0] > .7 else HM.COURT, 20.0, mansard(20.0, 3.0, 1.3, .8, 4.0))
    chimneys(m, [(-8, 20, (1, 0), 3), (-8, -24, (1, 0), 3)], 22, 26.5)
    low = whole.intersection(middle)
    block(m, low, site, lambda p, n, l: COUPOLE if n[0] > .7 else HM.PLAIN, 9.4, FLAT)
    FR.railing(m, between((-4.4, -14.0), (-4.4, 14.0))[0], -13.9, 13.9, 9.45, 1.0, 0, 0, slab=False)
    glass = box(-4.1, -13.95, .2, 13.95)
    veranda(m, glass, 3.1, IRON, LEAD, .3, 1.5, whole, (0,))
    awning(m, [(-3.9, -14.0), (-3.9, 14.0)], 4.6, 5.0, 1.25, SCARLET, SCARLET, .4)
    F, l = between((-4.1, -14.1), (-4.1, 14.1))
    m.block(F, -l / 2, l / 2, 4.85, 5.35, .1, .5, SCARLET)
    for e in (-1, 1):                                                                                       # tubes of light along the board
        m.block(F, -l / 2 + .2, l / 2 - .2, 5.1 + e * .14 - .02, 5.1 + e * .14 + .02, .5, .54, NEON)
    LT.word(m, F, "pacifico", "La Coupole", 0, 5.66, .95, .42, .07, NEON, back=True)
    LT.on_edge(m, [(-3.9, -14.0), (-3.9, 14.0)], 5.0, 3.05, "jost", (["LA COUPOLE"] * 3,), .22, CREAM)
    return whole.union(glass)


LILAS = immeuble((4.6, 7.8, 11.0, 14.2, 17.4, 20.5), 23.6, pitch=2.9, rails=(1, 4), each=(2, 3, 5), crowns=(1, 2), rough=[(.2, 7.4, .46)], dormers=dict(kind="stone", y=.2, wide=1.1, high=1.6, inner=True))


def closerie(m, plans, site):
    """A house at a corner, with glass rooms and terraces under green canopies behind tall hedges. The west end of the terrace and its name are those of 1983."""
    house = max((shapely.make_valid(g) for g in plans.values()), key=lambda g: g.area)
    glass = [g for g in plans.values() if g.area < 100]
    whole = whole_of({0: house})
    block(m, whole, site, LILAS, 23.6, mansard(23.6, 2.8, 1.3, 1.0, 4.5))
    chimneys(m, [(-6, 6, (0, 1), 3), (2, 6, (0, 1), 3)], 26, 30.5)
    for k, g in enumerate(glass):
        veranda(m, g.simplify(.3).difference(whole).buffer(0), 2.75, GATE_GREEN, GATE_GREEN, .55, 1.2, whole, ())
    south, corner, east = [(-9.6, -3.35), (6.98, -3.60)], [(6.98, -3.60), (8.48, -1.20)], [(8.48, -1.20), (1.2, 12.6)]
    awning(m, [south[0], south[1], east[0], east[1]], 4.4, 4.9, 1.55, GATE_GREEN, GATE_GREEN, .3)
    side = (south[0], (south[0][0], south[0][1] - 4.9))                                                     # the end of the terrace, as a photo of 1983 shows it: canvas with the name, a row of small panes, a panel below
    F, l = between(*side)
    m.block(F, -l / 2, l / 2, -.4, 1.72, -.08, .02, GATE_GREEN)
    m.relief(F, Polygon([(-l / 2, 2.28), (l / 2, 2.28), (l / 2, 2.87), (-l / 2, 4.42)]), .0, .06, GATE_GREEN, back=True)
    m.block(F, -l / 2, l / 2, 2.26, 2.31, -.02, .08, CREAM)
    m.relief(F, box(-l / 2, 1.72, l / 2, 2.28), -.06, -.04, CREAM, sides=False, back=True)                   # curtains behind them
    for k in range(6):
        x = -l / 2 + .06 + k * (l - .12) / 5
        m.block(F, x - .06, x + .06, 1.72, 2.28, -.08, .02, GATE_GREEN)
    LT.word(m, F, "norican", "La", .15, 2.98, .3, .06, .02, PAINT)
    LT.word(m, F, "norican", "Closerie des Lilas", .1, 2.5, .3, .06, .02, PAINT, fit=3.6)
    F, l = between(*corner)
    glazed(m, *corner, 3.6, WOOD, door=(0,))
    m.block(F, -1.9, 1.9, 4.5, 4.62, 0, 1.8, IRON)                                                          # a small roof of iron and glass over the door
    edge = outside([south[0], south[1], east[0], east[1]], 7.4)
    gap = lambda a, b, s, t: [tuple(np.array(a) + (np.array(b) - a) * s), tuple(np.array(a) + (np.array(b) - a) * t)]
    hedge(m, gap(edge[0], edge[1], .02, .93), 1.75, .8, luck=1)
    hedge(m, gap(edge[2], edge[3], .10, .96), 1.75, .8, luck=2)
    LT.on_edge(m, [south[0], south[1], east[0], east[1]], 4.9, 2.62, "playfair", ("LA CLOSERIE DES LILAS", None, "LA CLOSERIE DES LILAS"), .17, CREAM)
    for e in (-1, 1):                                                                                       # two white ovals above that roof
        m.relief(F, shapely.affinity.scale(Point(e * 1.15, 5.15).buffer(.45, quad_segs=6), 1.55, 1), 1.2, 1.28, PAINT, back=True)
        for y, t in ((5.22, "La Closerie"), (4.92, "des Lilas")):
            LT.word(m, F, "norican", t, e * 1.15, y, .17, 1.28, .01, GATE_GREEN, sides=False)
    for u, v in (gap(edge[0], edge[1], .5, .93)[1], gap(edge[2], edge[3], .10, .5)[0]):
        m.lathe((u, v, 0), [(.09, -.4), (.05, .3), (.04, 2.3), (.10, 2.4), (.2, 2.55), (.22, 2.7), (.15, 2.85), (0, 2.9)], 8, PAINT)
    return shapely.union_all([whole, *glass, LineString(side).buffer(.12, cap_style="flat"), *(LineString(gap(*q)).buffer(.4, cap_style="flat") for q in ((edge[0], edge[1], .02, .93), (edge[2], edge[3], .10, .96)))])


# --- The west -----------------------------------------------------------------------------------------------------------------------------------------------

GABRIEL = dict(pitch=3.0, rows=[dict(y=4.6, high=1.9, wide=1.3), dict(y=7.6, high=3.4, wide=1.35, crown="flat", rail=2, out=.6), dict(y=12.4, high=2.6, wide=1.3, rail=1), dict(y=16.3, high=1.9, wide=1.25)],
    ledges=[(4.1, .3, .25), (7.2, .35, .55), (11.7, .3, .2), (15.5, .4, .45), (19.6, .4, .4)], rough=[(4.4, 7.1, .45)], dormers=dict(kind="zinc", y=.1, wide=1.1, high=1.4, inner=True))


def maxims(m, plans, site):
    """A house of 1760 on Rue Royale, with a front of dark carved wood of 1899 under a red canopy."""
    whole = whole_of({k: g for k, g in plans.items() if not k.endswith("9091")})                         # that one is only the canopy
    block(m, whole, site, lambda p, n, l: GABRIEL if n[0] > .7 else HM.COURT, 20.0, [(.35, 20.25), (2.4, 22.2), (6.0, 22.6)],
        [(box(-23.5, -6.2, -15.5, 1.5), 13.4, FLAT, HM.COURT)])
    chimneys(m, [(-7, 5.4, (1, 0), 3), (-10, -5.6, (1, 0), 3)], 21, 25)
    a, b = (-.02, -5.9), (.05, 5.9)
    F, l = glazed(m, a, b, 3.95, WOOD, foot=.8, pitch=1.9, band=.75, door=(0,))
    for k in range(7):                                                                                     # posts like stems, that carry a carved board
        x = -l / 2 + .14 + k * (l - .28) / 6
        if abs(x) < 1.0:
            continue
        m.lathe(F.at([x, 0], .16), [(.16, -.4), (.16, .5), (.08, .8), (.07, 2.6), (.14, 3.0), (.2, 3.25)], 8, WOOD)
    m.buds_along(F.at([-l / 2 + .2, 3.6], .2), F.at([l / 2 - .2, 3.6], .2), .45, (.2, .12, .13), GOLD)
    m.block(F, -l / 2, l / 2, 3.95, 4.1, .05, .45, WOOD)
    awning(m, [(.06, -5.9), (.12, 5.9)], 3.75, 1.7, .85, SCARLET, SCARLET, .45, .2)
    LT.on_edge(m, [(.06, -5.9), (.12, 5.9)], 1.7, 2.53, "niconne", ("Maxim's",), .3, GOLD, gap=.1)
    for x in (-3.8, 3.8):                                                                                  # and what else the wood says
        LT.word(m, F, "jost", "MAXIM'S", x, 2.62, .15, .17, .01, GOLD, sides=False)
    return whole


FOUQUETS = immeuble((4.4, 7.7, 11.2, 14.5, 17.4), 20.2, pitch=3.0, rails=(1, -1), each=(2, 3), crowns=(1, 2), rough=[(4.2, 7.3, .5)], dormers=dict(kind="round", y=.3, wide=1.2, high=1.8, inner=True))


def fouquets(m, plans, site):
    """The corner of the Avenue George V: red canopies around both fronts, hedges, and a small dome on the corner."""
    wall = [(-1.40, -20.80), (-1.81, 9.29), (-5.72, 11.68), (-26.38, -.42)]
    whole = whole_of({k: g for k, g in plans.items() if g.area > 300})
    whole = whole.difference(Polygon([wall[1], (-1.0, 14), (-6, 14), wall[2]]))
    whole = max(shapely.get_parts(whole), key=lambda g: g.area)
    block(m, whole, site, FOUQUETS, 20.2, mansard(20.2, 3.3, 1.4, 1.1, 4.4))
    F, l = between(wall[1], wall[2])
    c = np.array(F.at([0, 0], -2.4))
    dome(m, c[0], c[1], 2.3, 22.6, 2.6)
    round_eye(m, F, 0, 22.6, .55, -.5)
    chimneys(m, [(-7, -8, (1, 0), 3), (-14, 3.5, (0, 1), 2.6)], 23.5, 27.5)
    a = [(-1.60, -7.0), wall[1], wall[2], (-24.4, .74)]
    glass = [q for q in outside(a, 2.7)]
    for p, q, d in zip(glass[:-1], glass[1:], ((), (0,), ())):
        glazed(m, p, q, 2.65, WOOD, door=d, foot=.5, band=.3, z=0)
        glazed(m, q, p, 2.65, WOOD, foot=.5, band=.3, z=-.02)
    for p, q in ((a[0], glass[0]), (glass[-1], a[-1])):
        glazed(m, p, q, 2.65, WOOD, foot=.5, band=.3, z=0)
    room = Polygon([*a, *glass[::-1]])
    awning(m, a, 4.05, 5.0, 1.25, SCARLET, SCARLET, .38)
    F, _ = between(a[0], a[1])
    m.block(F, -8.1, 8.1, 4.1, 4.5, .05, .3, GOLD)
    LT.word(m, F, "pacifico", "Fouquet's", 1.5, 4.78, .75, .32, .06, GOLD)
    G, _ = between(a[1], a[2])
    LT.word(m, G, "pacifico", "Fouquet's", 0, 4.6, .55, .12, .06, GOLD)
    LT.on_edge(m, a, 5.0, 2.51, "playfair", (["FOUQUET'S", "FOUQUET'S"], "FOUQUET'S", ["FOUQUET'S"] * 3), .21, CREAM)
    rim = outside(a, 4.6)
    part = lambda p, q, s, t: [tuple(p + (q - p) * s), tuple(p + (q - p) * t)]
    boxes = [part(rim[0], rim[1], .02, .94), part(rim[2], rim[3], .06, .97)]
    for k, h in enumerate(boxes):
        hedge(m, h, .95, .55, PAINT, 5 + k)
    return shapely.union_all([whole, room.buffer(0), *(LineString(h).buffer(.3, cap_style="flat") for h in boxes)])


#       place, direction of u, height of its ground, ids of the houses it replaces
PLACES = {
    "magots": (651060.0, 6861775.0, -111.0, 35.9, ("0000000241936798",)), "flore": (651027.0, 6861775.0, -110.0, 36.0, ("0000000241935884", "0000000241935887")),
    "lipp": (651017.0, 6861736.0, 69.0, 36.76, ("0000000241935908", "0000000241935907")),
    "coupole": (650685.5, 6860465.5, 63.0, 51.7, ("0000000241929383", "0000000241928216")),
    "closerie": (651266.0, 6860212.0, -26.0, 56.4, ("0000000241929641", "0000000241929642", "0000000241929646")),
    "maxims": (650282.0, 6863245.0, -26.0, 33.07, ("0000000245199094", "0000000245199091")), "fouquets": (648750.0, 6863718.0, 63.0, 44.6, ("0000000245167385", "0000000245167116"))}

#           café, the wall behind the tables (from left to right for whoever looks at it, in the axes above), rows of tables, colour (ParisDetail.CAFES)
TERRACES = [("magots", (14.80, -8.6), (14.72, 7.3), 2, 1), ("magots", (-5.5, -14.78), (12.4, -11.64), 2, 1), ("flore", (3.17, -7.0), (3.09, 5.7), 2, 1), ("coupole", (.3, -13.5), (.3, 13.5), 1, 0),
    ("fouquets", (1.12, -6.6), (.95, 8.4), 1, 0), ("closerie", (-5.6, -7.4), (6.4, -7.6), 1, 1)]


def terraces():
    """Their tables and guests, as cafes.py describes a terrace. `ends` is None: no shop front of the game belongs to them."""
    import cafes as CF
    out = []
    for name, p, q, rows, color in TERRACES:
        x, y, a = PLACES[name][:3]
        a = np.radians(a)
        p, q = (np.array([x + u * np.cos(a) - v * np.sin(a), y + u * np.sin(a) + v * np.cos(a)]) for u, v in (p, q))
        wide, deep = math.dist(p, q), rows * CF.ROW + .15
        d = (q - p) / wide
        o = np.array([d[1], -d[0]])
        out.append(dict(ends=None, bay=0, bays=0, p=p, along=d, out=o, wide=wide, deep=deep, rows=rows, area=Polygon([p, q, q + o * deep, p + o * deep]), name=0, color=color))
    return out


def build(name, homes, survey, part=None):
    return HM.sited(PLACES[name], globals()[name], homes, survey, part)
