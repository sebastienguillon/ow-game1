"""Museums and libraries for bake.py: the Hôtel Biron (Rodin), the old national library on Rue de Richelieu, the library and the pavilion of the Arsenal, the Arts et Métiers, Galliera, the Orangerie, the Jeu de Paume,
Guimet, Jacquemart-André, Nissim de Camondo, Cernuschi, and in the Jardin des Plantes the galleries of evolution, palaeontology and mineralogy with the glasshouses.

Ground plans from the register, heights from the laser scan, storeys and bays from photos. Local coordinates (m): u points out of the front named in PLACES, v to the left of whoever comes out of it, z up.
"""
import numpy as np
import shapely
from shapely.geometry import LineString, Point, Polygon, box

import fronts as FR
import latin as LQ
import louvre as LV
import mansions as HM
import marais as MZ
import ministries as MY
from churches import GOLD, SLATE, between, column, pediment, plane, round_top
from fronts import figure, front, gable_roof, grille, portico, slab, steep, trophy
from latin import pointed, tracery
from louvre import balustrade
from mansions import COURT, FLAT, PLAIN, block, chimneys, hip, mansard, whole_of
from marais import turret
from ministries import DRAWN
from monuments_east import BRICK
from monuments_south import AZURE
from monuments_west import PANE, RESEDA
from notre_dame import DARK, GLASS, IRON, LEAD, STONE, UP, WOOD, Frame
from towers import BROWN

USES = (FR, HM, MZ, MY, LQ)
arr = lambda *q: np.array(q, float)


def dome(m, at, r, high, finish=SLATE, sides=16, lantern=1.0, n=7, ribs=0):
    """A round roof like half an egg, with a lantern on top."""
    t = np.linspace(0, np.pi / 2 - .22, n)
    m.lathe(at, [(r * np.cos(q), high * np.sin(q)) for q in t], sides, finish)
    y, k = high * np.sin(t[-1]), r * np.cos(t[-1])
    c = arr(*at) + [0, 0, y]
    if lantern:
        s = lantern
        m.lathe(c, [(k + .1, 0), (k + .1, .3 * s), (.62 * s, .35 * s), (.62 * s, 1.7 * s), (.85 * s, 1.75 * s), (.85 * s, 2.0 * s), (.5 * s, 2.5 * s), (.12 * s, 2.9 * s), (.06 * s, 4.2 * s), (0, 4.3 * s)], 10, LEAD)
    for a in np.arange(ribs) * 2 * np.pi / max(ribs, 1):
        d = arr(np.cos(a), np.sin(a), 0)
        s = arr(-d[1], d[0], 0) * .11
        p = np.array([arr(*at) + d * (r * np.cos(q) + .1) + UP * high * np.sin(q) for q in t])
        m.quads(np.stack([p[:-1] - s, p[:-1] + s, p[1:] + s, p[1:] - s], axis=1), np.tile(d * .7 + UP * .7, (n - 1, 1)), LEAD)


# --- The Hôtel Biron --------------------------------------------------------------------------------------------------------------------------------

BIRON = dict(pitch=3.0, rows=[dict(y=1.3, high=3.7, wide=1.55, top="seg", fill="fine", crown="key"), dict(y=6.9, high=3.3, wide=1.5, top="seg", fill="fine", crown="mask")], ledges=[(5.75, .3, .22), (11.6, .65, .6)], rough=[(.3, 5.6, 1.1)], order=[(-.5, 11.5, .8, .12, "strip")])


def biron(m, plans, site):
    whole = whole_of(plans, .3)
    ends = [(box(-30, a, 6, b), 12.2, mansard(12.2, 4.4, 1.7, .9, 4.2), dict(BIRON, dormers=dict(kind="eye", y=.7, wide=.85, z=-.5, every=2, inner=True))) for a, b in ((-20, -8.75), (14.72, 26))]
    mid = dict(BIRON, bays=3, order=(), rows=[dict(BIRON["rows"][0], y=.9, high=4.1, top="arch"), dict(BIRON["rows"][1], rail=1, out=.55)])
    block(m, whole, site, lambda p, n, l: mid if abs(n[0]) > .8 and -3 < p[1] < 8.6 and 9 < l < 11.5 else BIRON, 12.2, hip(12.2, 18.4, 10.2), ends, court=None)
    for a, b in (((.2, -1.95), (.05, 8.5)), ((-21.2, 7.7), (-21.0, -2.9))):
        F, l = between(a, b)
        pediment(m, F, 0, 12.2, l / 2 + .1, 2.5, .25, 1.2)
        m.buds(F.at([[0, 13.1], [-1.1, 12.85], [1.1, 12.85], [-2.3, 12.65], [2.3, 12.65]], np.full(5, .2)), (.6, .25, .4), STONE)
        for k in range(5):
            m.block(F, -l / 2 - .3 * k, l / 2 + .3 * k, -.6, .9 - k * .18, 0, 1.6 + .36 * k)
    chimneys(m, [(-15.5, -12, (1, 0), 2.0), (-15.5, 19, (1, 0), 2.0), (-14, 9, (0, 1), 2.0), (-14, -4, (0, 1), 2.0)], 15.0, 20.4)
    return whole


# --- The old national library ------------------------------------------------------------------------------------------------------------------------

READERS = dict(pitch=4.75, rows=[dict(y=.9, high=4.1, wide=2.1, top="arch", fill="fine", crown="key"), dict(y=7.3, high=4.3, wide=2.2, fill="cross", crown="flat"), dict(y=13.9, high=1.9, wide=1.8)],
    order=[(6.5, 13.0, .8, .28, "flat")], ledges=[(5.75, .5, .4), (13.0, .4, .35), (16.9, .8, .8)], rough=[(.3, 5.6, .55)], dormers=dict(kind="stone", y=.4, wide=1.1, high=1.4, z=-.4, every=2, inner=True))
COLBERT = dict(pitch=3.9, rows=[dict(y=.9, high=3.2, wide=1.5, fill="cross"), dict(y=5.9, high=3.2, wide=1.5, fill="cross", crown="flat")], ledges=[(5.0, .3, .22), (10.5, .6, .55)], finish=BRICK, chains=.38, quoins=.8, base=.9, dormers=dict(kind="stone", y=.4, wide=1.2, high=1.6, z=-.3, every=2, inner=True))


def richelieu(m, plans, site):
    """The library of kings, which had nearly all books of France until 1998: Robert de Cotte's and Labrouste's wings around the court on Rue de Richelieu (-u), the reading room of 1868 at the corner, the oval one of 1936, and
    the Hôtel Tubeuf of 1635 in brick and stone on Rue des Petits-Champs (-v)."""
    whole = whole_of(plans, .4)
    room, oval = box(-89.5, -141, -46.5, -95.5), box(-45.5, -44, -5.5, 16)
    egg = shapely.affinity.scale(Point(-25.5, -16).buffer(1, quad_segs=6), 11.5, 19.5)
    parts = [(room, 21.6, FLAT, dict(pitch=8.6, rows=[dict(y=18.0, high=2.6, wide=5.6, top="arch", fill="iron")], ledges=[(21.0, .5, .4)])), (box(-90.5, -95.4, -46.5, -52.3), 17.6, FLAT, None), (box(-83.2, -52.2, -53.6, -39.0), 9.4, FLAT, dict(READERS, order=(), rough=(), dormers=None, ledges=[(5.75, .5, .4), (8.8, .5, .45)], rows=READERS["rows"][:1])),
        (box(-36.4, -160, 3, -106), 11.2, hip(11.2, 16.4, 5), COLBERT), (oval, 17.4, FLAT, None), (box(-46.4, -145, -36.4, -52), 14.6, hip(14.6, 17.4, 4.6), dict(READERS, dormers=None, order=(), rows=[READERS["rows"][0], dict(READERS["rows"][1], high=4.6)], ledges=[(5.75, .5, .4), (14.0, .6, .6)]))]
    front_ = dict(READERS, dormers=None)
    block(m, whole, site, lambda p, n, l: front_ if p[0] < -92 or p[0] > -3 else READERS, 17.8, hip(17.8, 21.6, 5), parts, court=dict(READERS, rough=()))
    steep(m, room.buffer(-1.5), 21.6, 26.4, 8, 0, LEAD)
    for u in (-79, -68, -57):                                                                              # the round skylights of the nine domes
        for v in (-130, -118, -106):
            m.lathe((u, v, 25.0), [(2.6, 0), (2.6, 1.2), (1.8, 1.9), (0, 2.3)], 14, PANE)
    p = np.array(egg.exterior.coords)[:-1][::-1]
    for a, b in zip(p, np.roll(p, -1, axis=0)):
        FR.front(m, b, a, dict(bays=1, rows=[dict(y=18.0, high=2.6, wide=2.4, fill="iron", frame=0)], ledges=[(21.2, .4, .3)]), 21.6, 17.4)
    steep(m, egg, 21.6, 25.6, 7.5, 0, PANE, over=.2)
    slab(m, egg.buffer(-7), 25.6, PANE)
    # the middle of the front in the court, with its gable
    F, l = between((-53.4, 9.5), (-82.3, 9.6))
    pediment(m, F, 0, 17.6, 7.4, 2.7, .4, 1.4)
    for k, x in enumerate((-3.0, 0, 3.0)):
        figure(m, F, x, 17.9, .45, 1.8 if x else 2.0, "seated_robe", luck=k, flip=x > 0)
    # the round corner of Rue de Richelieu and Rue des Petits-Champs
    c = (-90.6, -147.5)
    for k in range(16):
        a, b = (arr(c[0] + 4.9 * np.cos(t), c[1] + 4.9 * np.sin(t)) for t in (k * np.pi / 8, (k + 1) * np.pi / 8))
        if not whole.buffer(-1.4).contains(Point((a + b) / 2)):
            front(m, a, b, dict(bays=1, rows=[dict(y=.9, high=4.1, wide=1.2, top="arch", fill="fine"), dict(y=7.3, high=4.3, wide=1.2, fill="fine"), dict(y=13.9, high=1.9, wide=1.1)], ledges=READERS["ledges"], order=[(6.5, 13.0, .4, .2, "strip")]), 17.8)
    dome(m, (*c, 17.8), 4.9, 6.2, SLATE, 16, 1.0, ribs=8)
    chimneys(m, [(-88, v, (0, 1), 2.6) for v in (-42, -14, 14)] + [(-49, v, (0, 1), 2.6) for v in (-38, 4)] + [(-20, -110, (0, 1), 2.4), (-20, -150, (0, 1), 2.4)], 19, 24)
    return whole.union(Point(c).buffer(4.9))


# --- The Arsenal -----------------------------------------------------------------------------------------------------------------------------------

SULLY = dict(pitch=4.0, rows=[dict(y=1.0, high=3.2, wide=1.5), dict(y=6.0, high=3.1, wide=1.5, crown="flat"), dict(y=10.9, high=2.4, wide=1.45)], ledges=[(5.1, .35, .25), (10.3, .25, .18), (13.9, .7, .65)], rough=[(.3, 5.0, .55)], quoins=.7, dormers=dict(kind="stone", y=.35, wide=1.2, high=1.7, z=-.3, every=1, inner=True))


def arsenal(m, plans, site):
    """What is left of the arsenal of the grand master of the artillery: a library since 1797. Its narrow end (+v) is the front one knows."""
    whole = whole_of(plans, .4)
    end = dict(SULLY, bays=3, rows=[dict(SULLY["rows"][0], only=[0, 2]), *SULLY["rows"][1:]])
    block(m, whole, site, lambda p, n, l: end if n[1] > .8 and p[1] > 50 else SULLY, 14.6, mansard(14.6, 3.0, 1.5, .9, 5), court=None, gates=[((0, -20), 2.4, 3.6, "door"), ((0, 20), 2.4, 3.6, "door")])
    F, l = between((4.1, 55.0), (-10.7, 54.9))
    m.relief(F, box(-.95, 0, .95, 3.3), .02, .1, WOOD)
    for e in (-1, 1):
        LV.pilaster(m, F, e * 1.45, .5, 0, 3.6, .22)
    m.ledge(F, -2.1, 2.1, 3.7, .5, 0, .5)
    trophy(m, F, 0, 4.2, .3, 1.3)
    chimneys(m, [(-9, v, (1, 0), 2.6) for v in (-38, -23, -8, 7, 22, 38)], 16.6, 20.6)
    return whole


def pavarsenal(m, plans, site):
    """A hall of 1879 with a private collection behind its great arch; the city's archives had it in 1984."""
    whole = whole_of(plans, .4)
    hall = box(-30, -12.2, .2, 12.2)
    side = dict(pitch=5.0, rows=[dict(y=6.4, high=3.4, wide=3.0, top="seg", fill="iron")], ledges=[(10.7, .5, .45)])
    block(m, whole, site, lambda p, n, l: None if n[0] > .8 and p[0] > -1 else side, 11.4, FLAT, [(box(-40, -14, -30, 13), 16.5, hip(16.5, 19, 4), SULLY), (box(-40, 11.9, -18, 22), 8.0, FLAT, None)], court=side)
    gable_roof(m, (-30, 0), (-.4, 0), 12.0, 11.5, 15.2, LEAD, over=.2)
    steep(m, box(-28, -2.6, -3, 2.6), 14.6, 15.9, 1.6, 0, PANE)
    F, l = between((0, -12.0), (0, 12.0))
    big = round_top(9.6, 10.2, 0, -1.5, 14).union(box(-4.8, -1.5, 4.8, 1))
    doors = [round_top(1.7, 3.3, x, 0, 5).union(box(x - .85, -1.5, x + .85, .1)) for x in (-9.0, 9.0)]
    wall = Polygon([(-12, -1.5), (12, -1.5), (12, 10.8), (9.6, 10.8), (6.2, 13.7), (1.8, 15.6), (-1.8, 15.6), (-6.2, 13.7), (-9.6, 10.8), (-12, 10.8)])
    m.relief(F, wall.difference(shapely.union_all([big, *doors])), -.9, 0, back=True)
    m.relief(F, big, -.75, -.7, GLASS, sides=False)
    FR.flat_quads(m, F, [q for q in [(x - .05, -.2, x + .05, 9.6 - .13 * x * x) for x in np.arange(-3.6, 3.7, 1.2)] + [(-4.8, y, 4.8, y + .1) for y in (2.9, 5.0, 6.4)]], -.66, IRON)
    m.relief(F, box(-4.8, 3.0, 4.8, 3.6), -.7, -.45, IRON)
    m.relief(F, big.buffer(1.1).difference(big).intersection(box(-9, -1.5, 9, 14)), 0, .14)
    for k in np.linspace(0, np.pi, 15):                                                                    # the stones of the arch
        c = arr(5.35 * np.cos(k), 3.9 + 5.35 * np.sin(k))
        m.relief(F, shapely.affinity.rotate(box(c[0] - .5, c[1] - .26, c[0] + .5, c[1] + .26), np.degrees(k), origin=tuple(c)), .14, .22)
    for x, q in zip((-9.0, 9.0), doors):
        FR.filling(m, F, q.intersection(box(-12, 0, 12, 9)), x, 0, 1.7, 3.3, "door", 0, .5)
        m.relief(F, q.buffer(.25).difference(q).intersection(box(-12, 0, 12, 9)), 0, .1)
        m.relief(F, FR.disc(x, 6.4, 1.1, 5).difference(FR.disc(x, 6.4, .8, 5)), 0, .16)
        m.buds(F.at([x, 6.4], .08), (.55, .55, .35), STONE)
        m.ledge(F, *sorted((x - 2.2 if x < 0 else x - 1.6, x + 1.6 if x < 0 else x + 2.2)), 4.4, .3, 0, .22)
    for (x0, y0), (x1, y1) in zip([(-12.2, 10.8), (-9.6, 10.8), (-6.2, 13.7), (-1.8, 15.6), (1.8, 15.6), (6.2, 13.7), (9.6, 10.8)], [(-9.6, 10.8), (-6.2, 13.7), (-1.8, 15.6), (1.8, 15.6), (6.2, 13.7), (9.6, 10.8), (12.2, 10.8)]):
        m.relief(F, LineString([(x0, y0), (x1, y1)]).buffer(.28, cap_style="square"), -1.0, .4, back=True)
    FR.letters(m, F, "1879", 0, 12.2, .8, 0)
    return whole


# --- The Arts et Métiers -----------------------------------------------------------------------------------------------------------------------------

CRAFTS = dict(pitch=4.4, rows=[dict(y=1.0, high=3.7, wide=2.0, top="arch", fill="fine", crown="key"), dict(y=6.6, high=3.7, wide=1.7, crown="flat")], order=[(6.0, 11.6, .6, .18, "strip")], ledges=[(5.4, .45, .35), (12.2, .8, .75)], rough=[(.3, 5.2, .55)], dormers=dict(kind="stone", y=.4, wide=1.3, high=1.8, z=-.3, every=1, inner=True))
LOW_WING = dict(pitch=4.6, rows=[dict(y=1.3, high=3.2, wide=1.6, top="arch", fill="fine", crown="key")], ledges=[(6.2, .6, .55)], rough=[(.3, 6.0, .55)])


def artsmetiers(m, plans, site):
    """The priory of Saint-Martin-des-Champs, a school of engineers and a museum of machines since 1794. The refectory of the monks (1235) is its library: the wing on the right of the court (+v)."""
    whole = whole_of(plans, .4)
    monks = box(-67.0, 77.0, -19.6, 89.2)
    parts = [(monks, 13.6, None, DRAWN), (box(-12.5, 20.4, 3, 85.6), 7.0, hip(7.0, 10.4, 5.5), LOW_WING)]
    parts = [q for q in parts if q[0].intersection(whole).area > 10]
    yard = dict(CRAFTS, rough=(), order=(), dormers=dict(CRAFTS["dormers"], every=2))
    block(m, whole, site, lambda p, n, l: CRAFTS if p[0] > -4 else yard, 13.2, [(.35, 13.45), (2.0, 17.2), (5.5, 18.6)], parts, court=yard)
    # the refectory: buttresses, tall pairs of pointed windows, a steep roof, turrets on its gable
    v0, v1, u0, u1 = 77.6, 89.0, -72.0, -19.4
    for a, b in (((u1, v1 - .3), (u0, v1 - .3)), ((u0, v0 + .3), (u1, v0 + .3))):
        F, l = between(a, b)
        xs = np.linspace(-l / 2 + l / 16, l / 2 - l / 16, 8)
        lights = [pointed(2.9, 7.0, x, 4.0) for x in xs]
        m.relief(F, box(-l / 2, -1.5, l / 2, 13.8).difference(shapely.union_all(lights)), -.7, 0)
        for x, q in zip(xs, lights):
            m.relief(F, q, -.55, -.5, GLASS, sides=False)
            tracery(m, F, q, x, 4.0, 2.9, 7.0, -.45)
            m.relief(F, q.buffer(.25).difference(q).intersection(box(x - 3, 7, x + 3, 13)), 0, .14)
        for x in np.linspace(-l / 2 + .5, l / 2 - .5, 9):
            m.block(F, x - .45, x + .45, -1.5, 7.0, 0, 1.3)
            m.block(F, x - .45, x + .45, 7.0, 12.0, 0, .8)
        m.ledge(F, -l / 2, l / 2, 13.2, .6, 0, .45)
    vm = (v0 + v1) / 2
    gable_roof(m, (u0, vm), (u1, vm), 5.5, 13.8, 22.4, BROWN, over=.5)
    F, l = between((u1, v0 + .2), (u1, v1 - .2))
    q = pointed(3.6, 8.4, 0, 4.4)
    m.relief(F, Polygon([(-l / 2, -1.5), (l / 2, -1.5), (l / 2, 13.8), (0, 23.0), (-l / 2, 13.8)]).difference(q), -.7, 0, back=True)
    m.relief(F, q, -.55, -.5, GLASS, sides=False)
    tracery(m, F, q, 0, 4.4, 3.6, 8.4, -.45)
    for v in (v0 + .1, v1 - .1):
        turret(m, u1 - .2, v, 1.15, 0, 16.4, 21.6, slits=[(6, .3, 1.0), (13.8, .4, 1.3)], facing=0)
    # the gate on Rue Saint-Martin, in the middle of the low wing
    G, w = between((-.0, 44.0), (-.0, 62.0))
    q = round_top(4.2, 6.6, 0, 0, 9)
    m.relief(G, box(-6.6, -1.5, 6.6, 9.4).difference(q.union(box(-2.1, -1.6, 2.1, .2))), -.9, .9, back=True)
    m.relief(G, q.union(box(-2.1, -1, 2.1, .2)), -.3, -.2, WOOD, back=True, sides=False)
    m.relief(G, q.buffer(.4).difference(q).intersection(box(-4, 0, 4, 9)), .9, 1.05)
    for e in (-1, 1):
        for x in (3.3, 5.6):
            m.block(G, e * x - .6, e * x + .6, -1, 1.1, .9, 2.2)
            column(m, G.at([e * x, 1.1], 1.55), .42, 6.2)
        figure(m, G, e * 4.45, 2.4, 1.25, 2.6, "robe", luck=3 + e)
        m.block(G, e * 4.45 - .55, e * 4.45 + .55, -1, 2.4, .9, 1.7)
    m.block(G, -6.6, 6.6, 7.3, 8.3, -.9, 2.1)
    m.ledge(G, -6.8, 6.8, 8.9, .5, 2.1, .4)
    pediment(m, G, 0, 9.4, 6.9, 2.4, 1.8, 2.7)
    for k, x in enumerate((-2.6, 2.6)):
        figure(m, G, x, 9.6, 1.9, 1.7, "seated_robe", luck=k, flip=x > 0)
    chimneys(m, [(-76, 0, (0, 1), 2.6), (-76, 60, (0, 1), 2.6), (-124, 20, (0, 1), 2.6), (-124, 80, (0, 1), 2.6), (-50, 22, (0, 1), 2.4)], 16, 21.4)
    return whole.union(box(u0, v0, u1, v1)).union(box(-12.4, 44, 2.6, 62))


# --- Galliera --------------------------------------------------------------------------------------------------------------------------------------

def galliera(m, plans, site):
    """The duchess's palace of 1894: three great arches with statues before a square garden, and behind it a half-round court with columns."""
    whole = whole_of(plans, .15)
    main, rest = whole.intersection(box(-29.5, -17, 1, 17)), whole.difference(box(-29.5, -17, 1, 17))
    side = dict(bays=3, rows=[dict(y=4.4, high=6.6, wide=3.4, top="arch", fill="blind", deep=.5, crown="mask", frame=.3)], order=[(3.2, 13.6, .85, .3, "flat")], ledges=[(2.6, .5, .4), (13.6, .7, .55), (15.6, 1.0, 1.05)], rough=[(.0, 2.6, .85)], rail=1.2)
    low = dict(pitch=2.9, rows=[dict(y=2.2, high=5.2, wide=1.5, fill="blind")], order=[(1.4, 8.6, .6, .3, "round")], ledges=[(.8, .4, .3), (10.2, .6, .6)], rail=.9)
    block(m, main, site, lambda p, n, l: None if n[0] > .8 and p[0] > -3 and l > 20 else dict(side, bays=max(int(l / 7), 0)), 16.6, hip(16.6, 19.4, 14), court=None)
    block(m, rest, site, lambda p, n, l: PLAIN if l < 2.4 else low, 10.8, FLAT, court=lambda p, n, l: PLAIN if l < 2.4 else low)
    F, l = between((0, -14.6), (0, 14.6))
    xs = (-8.7, 0, 8.7)
    arches = [round_top(5.4, 9.3, x, 3.6, 10) for x in xs]
    m.relief(F, box(-l / 2, -1.5, l / 2, 16.6).difference(shapely.union_all(arches)), -1.3, 0)
    for k, (x, q) in enumerate(zip(xs, arches)):
        m.relief(F, q, -1.3, -1.2, GLASS, sides=False)
        FR.flat_quads(m, F, [(x + e - .05, 3.6, x + e + .05, 12.6 - .3 * e * e) for e in (-1.8, -.65, .65, 1.8)] + [(x - 2.7, y, x + 2.7, y + .09) for y in (5.6, 7.6, 9.9)], -1.15, FR.PAINT)
        m.relief(F, q.buffer(.42).difference(q).intersection(box(x - 4, 9.2, x + 4, 15)), 0, .22)
        FR.crown(m, F, "mask", x, 13.1, 2.2)
        m.block(F, x - .8, x + .8, 2.4, 4.4, -.6, .6)
        figure(m, F, x, 4.4, 0, 3.3, ("maid_armour", "robe", "nymph_urn")[k], luck=k, whole=True)
    for x in (-13.5, -12.3, -5.1, -3.9, 3.9, 5.1, 12.3, 13.5):
        m.block(F, x - .62, x + .62, 2.4, 3.6, 0, 1.25)
        column(m, F.at([x, 3.6], .62), .44, 9.6)
    for y, t, o in ((2.4, .35, .4), (13.2, .9, 1.15), (15.5, 1.1, 1.75)):
        m.ledge(F, -l / 2 - .2, l / 2 + .2, y, t, 0, o)
    balustrade(m, F, -l / 2, l / 2, 16.6, 1.3, .2, 4.0)
    for x in (-13.9, -4.5, 4.5, 13.9):
        m.lathe(F.at([x, 17.9], .3), [(.3, 0), (.24, .2), (.5, .7), (.55, 1.1), (.3, 1.35), (.34, 1.5), (0, 1.9)], 9, STONE)
    for k in range(6):
        m.block(F, -13 - k * .3, 13 + k * .3, -1, 1.3 - k * .22, 0, 1.6 + k * .4)
    return whole


# --- The two halls of the Tuileries ----------------------------------------------------------------------------------------------------------------

def terminal(m, F, high, arch=None):
    """The end of the Orangerie and of the Jeu de Paume: four columns under a gable, the door or an arch of glass between them."""
    top = high - 2.0
    q = round_top(*(arch or (3.2, top - .6)), 0, 0, 9).union(box(-(arch or (3.2,))[0] / 2, -1.5, (arch or (3.2,))[0] / 2, .1))
    m.relief(F, box(-5.5, -1.5, 5.5, top).difference(q), -.6, .35)
    if arch:
        m.relief(F, q, .2, .22, GLASS, sides=False)
        FR.flat_quads(m, F, [(x - .05, 0, x + .05, arch[1] - .6) for x in (-1.2, 0, 1.2)] + [(-arch[0] / 2, y, arch[0] / 2, y + .1) for y in (2.6, 4.6)], .25, IRON)
    else:
        FR.filling(m, F, q.intersection(box(-3, 0, 3, 20)), 0, 0, 3.2, top - .6, "door", .35, .12)
    m.relief(F, q.buffer(.32).difference(q).intersection(box(-4, 0, 4, 20)), .35, .5)
    for x in (-4.7, -3.0, 3.0, 4.7):
        m.block(F, x - .62, x + .62, -1, .9, .35, 1.75)
        column(m, F.at([x, .9], 1.05), .45, top - 1.0)
    m.block(F, -5.6, 5.6, top, top + 1.4, -.5, 1.55)
    m.ledge(F, -5.8, 5.8, top + 1.4, .5, 1.55, .45)
    pediment(m, F, 0, top + 1.9, 6.0, 2.3, 1.4, 2.2)
    m.buds(F.at([[0, top + 2.8], [-1.3, top + 2.5], [1.3, top + 2.5], [-2.7, top + 2.3], [2.7, top + 2.3]], np.full(5, 1.35)), (.75, .3, .45), STONE)


def orangerie(m, plans, site):
    """Napoleon III's glasshouse for the orange trees of the Tuileries, with the Water Lilies since 1927: glass to the river (-u), walls to the garden."""
    whole = box(-14.7, -50.5, -.3, 50.5)
    glass = dict(bays=9, rows=[dict(y=1.0, high=7.6, wide=8.6, fill="iron", deep=.5, frame=.25)], order=[(-.5, 9.6, 1.4, .3, "strip")], ledges=[(9.5, .3, .3), (10.7, .6, .6)])
    wall = dict(bays=9, rows=[dict(y=2.2, high=5.6, wide=2.6, top="arch", fill="blind", deep=.35)], order=[(-.5, 9.6, 1.2, .25, "strip")], ledges=[(.9, .3, .15), (9.5, .3, .3), (10.7, .6, .6)])
    block(m, whole, site, lambda p, n, l: glass if n[0] < -.8 else wall if n[0] > .8 else dict(PLAIN, ledges=wall["ledges"]), 11.2, hip(11.2, 14.4, 7), court=None)
    for v, s in ((50.5, 1), (-50.5, -1)):
        terminal(m, Frame((-7.5, v, 0), (0, s, 0)), 10.6)
    return whole.union(box(-13, -52.2, -2, 52.2))


def jeupaume(m, plans, site):
    """Built for tennis in 1861; in 1984 the museum of the Impressionists, two years before Orsay."""
    whole = whole_of(plans, .5)
    side = dict(pitch=4.58, rows=[dict(y=1.6, high=5.8, wide=2.5, top="arch", fill="iron", deep=.5, crown="key", frame=.25)], order=[(-.5, 9.8, .75, .3, "strip")], ledges=[(.9, .3, .15), (9.8, .35, .3), (11.4, .8, .75)])
    block(m, whole, site, lambda p, n, l: side if abs(n[0]) > .8 else dict(PLAIN, ledges=side["ledges"]), 12.2, hip(12.2, 15.2, 6), court=None)
    for a, b in (((0, 21.9), (-12.7, 21.7)), ((-11.7, -59.4), (1, -59.3))):
        F, l = between(a, b)
        terminal(m, F, 12.0, (4.4, 8.2))
    return whole.union(box(-11.6, 20, -1.2, 23.6)).union(box(-10.8, -61.2, -.2, -58))


# --- Guimet, Jacquemart, Camondo, Cernuschi ----------------------------------------------------------------------------------------------------------

ASIA = dict(pitch=4.15, rows=[dict(y=1.0, high=3.1, wide=1.7, top="arch", fill="fine", crown="key"), dict(y=6.4, high=4.6, wide=1.9, top="arch", fill="fine"), dict(y=13.0, high=2.4, wide=1.5)],
    order=[(5.9, 12.2, .7, .25, "flat")], ledges=[(5.0, .5, .4), (12.2, .5, .4), (16.6, .9, .85)], rough=[(.3, 4.9, .55)], rail=1.0)


def guimet(m, plans, site):
    """The museum of Asian arts of 1889, with a round temple of columns on its corner."""
    whole = whole_of({k: g for k, g in plans.items() if g.area > 400}, .4)
    c, r = arr(-7.3, -30.2), 7.3
    ring = Point(c).buffer(r, quad_segs=8)
    whole = whole.difference(ring.buffer(.4))
    block(m, whole, site, lambda p, n, l: None if ring.buffer(1.2).contains(Point(p)) else ASIA, 17.6, hip(17.6, 20.6, 5), [(box(-44, -13, -13.5, 13.5).difference(box(-13.6, -40, 5, 40)), 13.0, FLAT, None)], court=COURT)
    t = np.arange(17) * np.pi / 8 + np.pi / 16
    p = np.column_stack([c[0] + r * np.cos(t), c[1] + r * np.sin(t)])
    for k, (a, b) in enumerate(zip(p[:-1], p[1:])):
        front(m, a, b, dict(bays=1, rows=[dict(y=1.0, high=3.4, wide=1.5, top="arch", fill="fine", crown="key"), dict(y=6.8, high=6.0, wide=1.6, top="arch", fill="fine", crown="mask"), dict(y=15.0, high=1.7, wide=1.3)], ledges=[(5.2, .5, .4), (13.6, .6, .5), (17.6, .7, .7)], rough=[(.3, 5.0, .55)]), 18.3)
        q = c + (a - c) * 1.045
        m.block(Frame((*q, 0), (*(a - c) / r, 0)), -.6, .6, 5.6, 6.4, -.2, .75)
        column(m, (*(c + (a - c) * 1.09), 6.4), .4, 7.0)
        column(m, (*(c + (a - c) * .97), 18.3), .3, 4.4)                                                   # the open ring of columns under the roof
    m.lathe((*c, 0), [(r + 1.2, 13.4), (r + 1.2, 14.2), (r + .2, 14.25)], 16, STONE)
    m.lathe((*c, 0), [(5.4, 18.2), (5.4, 22.8)], 16, STONE)
    for k in range(16):
        a = k * np.pi / 8
        G = Frame((*(c + 5.4 * arr(np.cos(a), np.sin(a))), 0), (np.cos(a), np.sin(a), 0))
        m.relief(G, round_top(1.1, 3.0, 0, 19.0, 5), .0, .06, DARK, sides=False)
    m.lathe((*c, 0), [(r + .1, 22.7), (r + .5, 22.8), (r + .5, 23.6), (r - .1, 23.7)], 16, STONE)
    slab(m, Point(c).buffer(r, quad_segs=4), 22.75, STONE, up=False)
    dome(m, (*c, 23.7), r - .1, 3.6, LEAD, 16, 1.0)
    slab(m, ring, 18.3, LEAD)
    a = np.radians(-68)                                                                                   # the door under its porch, to Place d'Iéna
    G = Frame((*(c + (r + .1) * arr(np.cos(a), np.sin(a))), 0), (np.cos(a), np.sin(a), 0))
    portico(m, G, -3.2, 3.2, 2, .6, 4.4, 2.2, .42, .9, 0)
    balustrade(m, G, -3.2, 3.2, 5.3, .95, 2.3, 3.0)
    m.relief(G, box(-1.1, .6, 1.1, 4.2), .02, .2, WOOD)
    for k in range(4):
        m.block(G, -3.6 - k * .3, 3.6 + k * .3, -1, .6 - k * .16, 0, 2.9 + k * .35)
    return whole.union(ring)


ANDRE = dict(pitch=3.7, rows=[dict(y=1.2, high=3.5, wide=1.8, top="arch", fill="fine", crown="key"), dict(y=7.0, high=3.6, wide=1.6, crown="both", rail=1), dict(y=12.4, high=2.0, wide=1.4)], ledges=[(5.8, .5, .4), (11.4, .35, .3), (15.2, .8, .8)], rough=[(.3, 5.6, .55)], rail=1.0, order=[(6.4, 11.3, .55, .18, "flat")])


def jacquemart(m, plans, site):
    """The mansion of a banker and a painter on Boulevard Haussmann, high on its terrace: a round middle to the street, a half-round court with stone lions behind."""
    whole = whole_of(plans, .15)
    high = whole.intersection(box(-33.4, -41, -10, 0))
    low = whole.difference(high).intersection(box(-60, -60, -33.3, 20))
    wing = dict(ANDRE, rows=ANDRE["rows"][:2], ledges=[(5.8, .5, .4), (12.4, .8, .8)], order=[(6.4, 11.6, .55, .18, "flat")])
    attic = mansard(16.2, 4.6, 1.5, 1.2, 5)
    block(m, whole, site, wing, 13.4, hip(13.4, 16.6, 5), [(high, 16.2, attic, dict(ANDRE, rail=0, dormers=dict(kind="round", y=.5, wide=1.2, high=1.7, z=-.5, every=2, inner=True))), (low, 9.0, FLAT, dict(ANDRE, rows=ANDRE["rows"][:1], ledges=[(5.8, .5, .4), (8.4, .6, .6)], order=()))], court=None)
    c = (-16.6, -22.6)
    dome(m, (*c, 16.4), 5.2, 6.8, SLATE, 16, .8, ribs=8)
    F, l = between((.2, -40.4), (.2, -5.2))                                                                 # the terrace over the street, with its balustrade
    m.relief(F, box(-l / 2, -1.5, l / 2, 3.0), -.5, 0)
    for y in np.arange(.1, 2.6, .55):
        m.relief(F, box(-l / 2, y, l / 2, y + .48), 0, .07)
    slab(m, box(-14.5, -40.6, .2, -5.2), 3.0, STONE)
    m.ledge(F, -l / 2, l / 2, 2.8, .3, 0, .25)
    balustrade(m, F, -l / 2, l / 2, 3.0, 1.0, -.1, 4.4)
    G, w = between((-37.6, -13.2), (-37.8, -31.6))                                                          # the porch in the court
    for x in np.linspace(-w / 2 + 1, w / 2 - 1, 6):
        column(m, G.at([x, 1.0], .8), .4, 6.6)
        m.block(G, x - .6, x + .6, -1, 1.0, 0, 1.4)
    m.block(G, -w / 2, w / 2, 7.6, 9.0, 0, 1.3)
    balustrade(m, G, -w / 2, w / 2, 9.0, 1.0, .9, 3.0)
    for e in (-1, 1):
        m.block(G, e * 7.4 - .9, e * 7.4 + .9, -1, 1.1, 4.2, 7.4)
        figure(m, G, e * 7.4, 1.1, 5.8, 1.3, "lion_lie", whole=True)
    chimneys(m, [(-22, -36, (1, 0), 2.4), (-22, -9, (1, 0), 2.4), (-30, -22, (0, 1), 2.4)], 20, 25.6)
    return whole.union(box(-14.5, -40.6, .2, -5.2))


NISSIM = dict(pitch=3.4, rows=[dict(y=.9, high=3.4, wide=1.6, top="arch", fill="fine", crown="key"), dict(y=6.0, high=4.2, wide=1.5, crown="flat", fill="fine"), dict(y=12.2, high=2.2, wide=1.4)], ledges=[(4.9, .4, .3), (11.4, .3, .22), (15.4, .8, .75)], rough=[(.3, 4.8, .6)], rail=1.1, order=[(5.4, 15.2, .6, .2, "flat")])


def camondo(m, plans, site):
    """Moïse de Camondo's little Trianon of 1914, between a court and the Parc Monceau; the wing on Rue de Monceau has a tall niche for its gate."""
    whole = whole_of(plans, .15)
    wing, link = whole.intersection(box(-17.9, -20, 1, 20)), whole.intersection(box(-29.5, 5, -17.6, 20))
    street = dict(pitch=3.6, rows=[dict(y=1.0, high=2.6, wide=1.3), dict(y=5.2, high=2.2, wide=1.25, rail=1)], ledges=[(4.2, .35, .25), (8.7, .6, .55)], rough=[(.3, 4.1, .6)], dormers=dict(kind="stone", y=.35, wide=1.1, high=1.4, z=-.3, every=2))
    gate = lambda p: abs(p[1]) < 1.6 or (-1.6 < p[1] < 1.6)
    block(m, whole, site, NISSIM, 16.2, hip(16.2, 19.0, 8), [(wing, 9.4, mansard(9.4, 2.4, 1.4, .8, 5), lambda p, n, l: street if p[0] > -1 else dict(street, dormers=None)), (link, 5.0, FLAT, dict(PLAIN, ledges=[(4.4, .5, .4)]))], court=lambda p, n, l: dict(street, dormers=None) if p[0] > -17.9 else NISSIM)
    for a, b in (((.05, -6.2), (.05, 6.4)), ((-10.2, 5.2), (-10.2, -.2))):
        F, l = between(a, b)
        q = round_top(3.4, 7.4, 0, 0, 9)
        half = min(l / 2, 3.6)
        m.relief(F, box(-half, -1.5, half, 10.4).difference(q.union(box(-1.7, -1.6, 1.7, .2))), -1.2, .35, back=True)
        m.relief(F, q.union(box(-1.7, -1, 1.7, .2)), -1.0, -.9, WOOD, back=True, sides=False)
        m.relief(F, q.buffer(.5).difference(q).intersection(box(-3, 0, 3, 10)), .35, .5)
        m.ledge(F, -half - .1, half + .1, 10.4, .5, .35, .45)
    chimneys(m, [(-36, -9, (0, 1), 2.2), (-50, 13, (0, 1), 2.2), (-34, 14, (1, 0), 2.2)], 17, 22)
    return whole


MONCEAU = dict(bays=3, rows=[dict(y=1.3, high=3.0, wide=1.6, top="arch", fill="iron"), dict(y=8.0, high=4.0, wide=2.2, top="arch", fill="fine", crown="flat"), dict(y=14.0, high=1.7, wide=1.9, fill="cross")], ledges=[(6.6, .45, .35), (7.6, .25, .2), (13.2, .35, .3), (16.9, 1.2, 1.2)], rough=[(.2, 6.5, .6), (8.0, 13.1, .6), (13.7, 16.8, .6)], rail=1.0,
    between=[dict(kind="disc", y=9.6, high=2.0, wide=1.7)])


def cernuschi(m, plans, site):
    """The white house of a banker who brought 5,000 bronzes home from China."""
    whole = whole_of(plans, .4)
    house = whole.intersection(box(-27, -10, 1, 10.5))
    first = dict(MONCEAU, rows=[dict(MONCEAU["rows"][0], only=[0, 2]), *MONCEAU["rows"][1:]])
    plain = dict(MONCEAU, bays=None, pitch=6.4, between=())
    block(m, whole, site, dict(plain, rail=0), 13.4, hip(13.4, 15, 5), [(house, 18.2, [(.6, 18.4), (6.0, 21.6)], lambda p, n, l: first if n[0] > .8 else plain)], court=None)
    F, l = between((0, -9.8), (0, 9.8))
    m.relief(F, round_top(2.7, 4.3, 0, 0, 9), .0, .08, IRON, sides=False)
    FR.crown(m, F, "key", 0, 4.4, 2.6, 0)
    m.relief(F, round_top(2.7, 4.3, 0, 0, 9).buffer(.35).difference(round_top(2.7, 4.3, 0, 0, 9)).intersection(box(-3, 0, 3, 6)), 0, .2)
    for e in (-1, 1):
        column(m, F.at([e * 2.1, 0], .95), .36, 5.6)
    m.block(F, -2.8, 2.8, 5.6, 6.9, 0, 1.6)
    m.ledge(F, -2.9, 2.9, 6.6, .4, 1.6, .3)
    balustrade(m, F, -2.8, 2.8, 7.0, 1.0, 1.4, 2.7)
    for x in (-3.27, 3.27):                                                                                 # Leonardo and Aristotle in mosaic
        m.relief(F, FR.disc(x, 10.6, .62, 6), .02, .06, AZURE, sides=False)
        m.buds(F.at([[x, 10.45], [x, 10.85]], np.full(2, .1)), np.array([[.34, .1, .24], [.17, .14, .22]]), GOLD)
        m.buds(F.at([[x, 9.2], [x, 11.9]], np.full(2, .06)), np.array([[.3, .12, .5], [.4, .14, .3]]), STONE)
    for x in (-9.0, -3.27, 3.27, 9.0):
        FR.crown(m, F, "mask", x, 15.6, 1.4)
    grille(m, F, -9.6, -1.6, 0, 1.4, 3.2)
    grille(m, F, 1.6, 9.6, 0, 1.4, 3.2)
    return whole


# --- The Jardin des Plantes --------------------------------------------------------------------------------------------------------------------------

def evolution(m, plans, site):
    """The gallery of zoology of 1889. From 1966 on it was shut, with the stuffed animals in the dark, until it became the gallery of evolution in 1994."""
    whole = whole_of(plans, .5)
    main = box(-16.2, -27.2, .2, 27.2)
    ends = [box(-9, a, 2, b) for a, b in ((-36.9, -27.1), (27.1, 36.9))]
    nave = box(-46, -37, -24, 23)
    order = [(9.4, 17.8, .8, .6, "round")]
    face = dict(bays=11, rows=[dict(y=1.6, high=5.0, wide=2.4, top="arch", fill="fine", crown="key"), dict(y=9.8, high=6.4, wide=2.5, top="arch", fill="fine", deep=.8)], order=order, ledges=[(7.6, .6, .5), (8.9, .4, .35), (18.4, .8, .8), (20.0, .6, .5)], rough=[(.3, 7.4, .7)], between=[dict(kind="disc", y=5.6, high=1.4, wide=1.2)], rail=1.1)
    back = dict(pitch=4.9, rows=face["rows"], ledges=face["ledges"], order=[(9.4, 18.3, .8, .25, "strip")], rough=face["rough"])
    end = dict(bays=1, rows=[dict(y=.3, high=5.8, wide=3.2, top="arch", fill="iron", crown="mask"), dict(y=9.8, high=6.4, wide=3.4, top="arch", fill="fine", crown="mask", rail=1, out=.8)], ledges=[(7.6, .6, .5), (8.9, .4, .35), (18.4, .8, .8), (22.2, .9, .9)], rough=[(.3, 7.4, .7)], order=[(9.4, 18.2, .95, .6, "round")])
    kind = lambda p, n, l: face if n[0] > .8 and p[0] > -2 else back
    block(m, whole, site, back, 20.6, FLAT, [(main, 20.6, mansard(20.6, 5.2, 2.0, 1.6, 8), kind), (ends[0], 23.2, FLAT, end), (ends[1], 23.2, FLAT, end), (nave, 25.0, None, dict(pitch=6, rows=[dict(y=21.6, high=2.4, wide=4.6, fill="iron")])), (box(-60, 45.6, -20, 80), 15.4, FLAT, dict(pitch=4.4, rows=[dict(y=y, high=1.9, wide=3.0, fill="iron", frame=0) for y in (1.2, 5.2, 9.4)], ledges=[(14.6, .7, .1)]))], court=back)
    steep(m, nave, 25.0, 30.2, 8.5, 0, PANE)
    for v in (-32.0, 32.0):
        q = box(-8.6, v - 4.6, 1.0, v + 4.6)
        steep(m, q, 23.4, 29.0, 3.4, 0, SLATE, bulge=((0, 0), (.12, .38), (.36, .7), (.68, .92), (1, 1)))
        m.lathe((-3.8, v, 29.0), [(1.4, 0), (1.4, .4), (.8, .5), (.8, 1.8), (1.1, 1.9), (1.0, 2.2), (.4, 2.9), (.1, 3.2), (.06, 4.6), (0, 4.7)], 10, LEAD)
    F, l = between((-.05, -27.0), (-.05, 27.0))
    for k in range(12):                                                                                     # the busts and medallions of the naturalists between the windows
        x = min(max(-l / 2 + k * l / 11, -l / 2 + .5), l / 2 - .5)
        m.block(F, x - .5, x + .5, 8.9, 9.4, 0, 1.2)
    m.block(F, -1.8, 1.8, 0.2, 1.0, 0, 1.6)                                                                 # a woman of stone, the science of nature, before the middle
    figure(m, F, 0, 1.0, .9, 3.6, "seated_robe", luck=2, whole=True)
    for v in (-32.0, 32.0):
        G = Frame((1.2, v, 0), (1, 0, 0))
        for k in range(5):
            m.block(G, -3.2 - k * .35, 3.2 + k * .35, -1, .3 - k * .16, 0, 1.6 + k * .4)
    return whole


BONES = dict(pitch=5.2, rows=[dict(y=.9, high=3.6, wide=3.3, top="seg", fill="iron", deep=.6), dict(y=6.6, high=6.0, wide=3.3, top="arch", fill="iron", deep=.7, frame=.4), dict(y=14.8, high=1.8, wide=3.0, fill="iron")],
    ledges=[(5.4, .5, .4), (13.7, .5, .4), (17.6, .7, .7)], order=[(-.5, 17.5, 1.05, .35, "strip")], finish=BRICK, base=1.0)


def paleonto(m, plans, site):
    """The gallery of bones of 1898, in brick, stone and iron, with a dome over its door at the end of the garden."""
    whole = whole_of(plans, .4)
    whole = whole.difference(box(-.45, -9.9, 2, 11)).union(box(-3, -9.8, -.45, 9.9))
    head = whole.intersection(box(-15.3, -20, 1, 14))
    tail = whole.intersection(box(-110, -12, -91.8, 16))
    knobs = [whole.intersection(box(-61, a, -51, b)) for a, b in ((-16, -8.7), (7.6, 13.5))]
    square = dict(BONES, pitch=5.8, quoins=1.0, rows=[dict(y=.9, high=3.6, wide=2.4, top="seg", fill="iron"), dict(y=6.6, high=5.0, wide=2.6, top="arch", fill="iron", frame=.4), dict(y=14.6, high=2.2, wide=2.4, fill="iron")])
    front_ = dict(square, bays=3, rows=[dict(square["rows"][0], only=[0, 2]), dict(square["rows"][1], only=[0, 2]), square["rows"][2]])
    block(m, whole, site, BONES, 18.4, hip(18.4, 22.8, 9.0), [(head, 19.6, hip(19.6, 22, 7), lambda p, n, l: front_ if n[0] > .8 and l > 15 else square), (tail, 19.0, hip(19, 22, 7), square), *[(q, 19.0, FLAT, dict(square, rows=[dict(y=3.0 + 4.2 * k, high=2.2, wide=1.0, fill="iron") for k in range(4)])) for q in knobs]], court=None)
    F, l = between((-.45, -9.8), (-.45, 9.8))
    big = round_top(4.8, 6.6, 0, 0, 10)
    m.relief(F, box(-4.6, -1.5, 4.6, 19.6).difference(shapely.union_all([big, box(-2.4, -1.6, 2.4, .1), *[box(x - .85, 11.0, x + .85, 16.6) for x in (-2.2, 0, 2.2)]])), -.8, .8, back=True)
    m.relief(F, big.union(box(-2.4, -1, 2.4, .1)), .1, .14, GLASS, sides=False)
    FR.flat_quads(m, F, [(x - .06, 0, x + .06, 6.2 - .3 * x * x) for x in (-1.1, 0, 1.1)] + [(-2.4, y, 2.4, y + .12) for y in (3.0, 4.4)], .18, IRON)
    for k in np.linspace(0, np.pi, 13):
        c = arr(2.95 * np.cos(k), 4.2 + 2.95 * np.sin(k))
        m.relief(F, shapely.affinity.rotate(box(c[0] - .5, c[1] - .3, c[0] + .5, c[1] + .3), np.degrees(k), origin=tuple(c)), .8, .96)
    m.relief(F, box(-3.2, 11, 3.2, 16.6), .1, .14, GLASS, sides=False)
    for x in (-3.4, -1.1, 1.1, 3.4):
        column(m, F.at([x, 11.0], 1.25), .3, 5.4)
        m.block(F, x - .4, x + .4, 10.2, 11.0, .8, 1.7)
    m.block(F, -4.6, 4.6, 16.5, 17.6, .8, 1.7)
    m.ledge(F, -4.8, 4.8, 18.9, .7, .8, .9)
    m.ledge(F, -4.8, 4.8, 9.6, .6, .8, .8)
    c = (-5.2, 0)
    m.lathe((*c, 0), [(5.4, 19.4), (5.4, 21.4), (5.8, 21.6), (5.8, 22.2), (5.2, 22.3)], 8, STONE)
    dome(m, (*c, 22.2), 5.2, 5.0, SLATE, 16, .9, ribs=8)
    for k in range(4):
        m.block(F, -3.4 - k * .35, 3.4 + k * .35, -1, .0 + .3 - k * .14, .8, 2.0 + k * .4)
    return whole


def mineralogie(m, plans, site):
    """The first museum building of the city, by Rohault de Fleury (1837): two temples of four Doric columns in a long plain front to the garden."""
    whole = whole_of(plans, .3)
    long = dict(pitch=4.9, rows=[dict(y=1.2, high=3.4, wide=1.7), dict(y=7.6, high=2.2, wide=1.6)], ledges=[(5.6, .4, .3), (12.4, .7, .7)], rough=[(.3, 5.4, .6)])
    ends = [whole.intersection(box(-21, a, 4, b)) for a, b in ((-64.6, -46), (46.1, 64.8))]
    block(m, whole, site, long, 13.2, hip(13.2, 15.2, 7.5), [(q, 13.4, hip(13.4, 15.8, 6), lambda p, n, l: DRAWN() if p[0] > 2.4 and n[0] > .8 else long) for q in ends], court=None)
    for v in (-55.25, 55.25):
        gable_roof(m, (-8, v), (3.4, v), 5.7, 13.2, 16.0, LEAD, over=.5)
        F = Frame((3.3, v, 0), (1, 0, 0))
        m.relief(F, box(-5.65, -1.5, 5.65, 13.4), -.5, 0)
        FR.filling(m, F, box(-1.3, 1.4, 1.3, 6.4), 0, 1.4, 2.6, 5.0, "door", .3, .2)
        m.relief(F, box(-1.7, 1.4, 1.7, 6.8).difference(box(-1.3, 1.4, 1.3, 6.4)), 0, .3)
        for x in np.linspace(-4.7, 4.7, 4):
            m.lathe(F.at([x, 1.4], 3.6), [(.68, 0), (.64, 2.8), (.52, 8.0), (.78, 8.35), (.78, 8.4)], 14, STONE)
            m.block(F, x - .8, x + .8, 9.8, 10.1, 2.8, 4.4)
        m.block(F, -5.8, 5.8, 10.1, 12.6, 0, 4.3)
        slab(m, box(3.3, v - 5.6, 7.6, v + 5.6), 10.1, STONE, up=False)
        for x in np.arange(-5.2, 5.3, 1.3):
            m.block(F, x - .28, x + .28, 11.3, 12.3, 4.3, 4.4)
        m.ledge(F, -5.9, 5.9, 12.6, .6, 4.3, .5)
        pediment(m, F, 0, 13.2, 6.4, 2.6, 4.2, 5.4)
        for k, x in enumerate((-2.7, 0, 2.7)):
            figure(m, F, x, 13.35, 4.3, 1.5 if x else 2.1, "seated_robe", luck=k, flip=x > 0)
        for k in range(6):
            m.block(F, -6.0 - k * .3, 6.0 + k * .3, -1, 1.4 - k * .24, 0, 4.7 + k * .36)
        whole = whole.union(box(3, v - 6, 8, v + 6))
    return whole


def vault(m, u0, u1, v0, v1, low, high, n=9, iron=RESEDA, step=2.4, ends=(True, True)):
    """A glasshouse with a round roof along v: panes on ribs."""
    c, r = (u0 + u1) / 2, (u1 - u0) / 2
    t = np.linspace(0, np.pi, n)
    p = np.column_stack([c + r * np.cos(t), low + (high - low) * np.sin(t)])
    p = np.vstack([[u1, 0], p, [u0, 0]])
    for a, b in zip(p[:-1], p[1:]):
        plane(m, [(a[0], v0, a[1]), (a[0], v1, a[1]), (b[0], v1, b[1]), (b[0], v0, b[1])], PANE)
    ks = np.linspace(v0, v1, int((v1 - v0) / step) + 1)
    for v in ks:
        q = np.array([[(a[0], v - .07, a[1]), (a[0], v + .07, a[1]), (b[0], v + .07, b[1]), (b[0], v - .07, b[1])] for a, b in zip(p[:-1], p[1:])])
        out = np.array([arr((a[0] + b[0]) / 2 - c, 0, max((a[1] + b[1]) / 2 - low, 0) + .001) for a, b in zip(p[:-1], p[1:])])
        out = out / np.linalg.norm(out, axis=1)[:, None]
        m.quads(q + out[:, None] * .1, out, iron)
    for a in p[1:-1]:
        o = arr(a[0] - c, 0, a[1] - low)
        o = o / max(np.linalg.norm(o), .01)
        s = arr(-o[2], 0, o[0]) * .06
        e = arr(a[0], 0, a[1]) + o * .11
        m.quads([[e - s + [0, v0, 0], e - s + [0, v1, 0], e + s + [0, v1, 0], e + s + [0, v0, 0]]], [o], iron)
    shape = Polygon([(x - c, y) for x, y in p]).buffer(0)
    for v, s, on in ((v1, 1, ends[1]), (v0, -1, ends[0])):
        if on:
            F = Frame((c, v, 0), (0, s, 0))
            m.relief(F, shape, -.05, 0, PANE, sides=False)
            FR.flat_quads(m, F, [q.bounds for x in np.arange(-r + r / 5, r, r / 5) for q in [box(x - .06, 0, x + .06, high).intersection(shape)] if not q.is_empty] + [q.bounds for y in np.arange(2.4, high, 2.4) for q in [box(-r, y - .05, r, y + .05).intersection(shape)] if not q.is_empty], .06, iron)
            m.relief(F, shape.difference(shape.buffer(-.3)), 0, .2, iron)


def serres_plantes(m, plans, site):
    """The tropical glasshouse of 1936 with its porch between two pillars of light, and the older one of 1836 behind it. u: to the lawns, v: to the garden's middle."""
    whole = whole_of(plans, .4)
    vault(m, -20.8, -4.6, -27.4, 24.4, 8.6, 18.2)
    for u0, u1 in ((-4.6, 0), (-23.3, -20.8)):                                                              # the low aisles
        a, b = (u1, u0) if u1 > -10 else (u0, u1)
        plane(m, [(a, -27.4, 4.2), (a, 27.0, 4.2), (b, 27.0, 6.8), (b, -27.4, 6.8)], PANE)
        F, l = between((a, -27.4) if a > -10 else (a, 27.0), (a, 27.0) if a > -10 else (a, -27.4))
        front(m, *((arr(a, -27.4), arr(a, 27.0)) if a > -10 else (arr(a, 27.0), arr(a, -27.4))), dict(pitch=2.6, rows=[dict(y=1.0, high=2.9, wide=2.2, fill="iron", frame=0, sill=False)]), 4.2)
        for v in np.arange(-27.4, 27.1, 2.6):
            q = np.array([(a, v - .05, 4.3), (a, v + .05, 4.3), (b, v + .05, 6.9), (b, v - .05, 6.9)])
            m.quads([q], [arr(.3 * np.sign(a - b), 0, .95)], RESEDA)
    # the front: a great arch of glass in steps, two tall lamps of glass beside the door
    for k, (r, h, d) in enumerate(((8.1, 17.2, 0), (7.2, 15.8, 3.0), (6.3, 14.2, 6.0))):
        u = -12.7
        vault(m, u - r, u + r, 24.4 + (d - 3 if k else 0), 24.4 + d + .01, h * .45, h, ends=(False, True), step=3.0) if k else None
    F = Frame((-12.7, 30.4, 0), (0, 1, 0))
    for e in (-1, 1):
        m.relief(F, box(e * 2.4 - .5, -1, e * 2.4 + .5, 16.2), -1.4, .5, RESEDA, back=True)
        FR.flat_quads(m, F, [(e * 2.4 - .32, .8 + y, e * 2.4 + .32, .8 + y + .9) for y in np.arange(0, 14.5, 1.05)], .53, FR.GLOW)
    m.relief(F, box(-1.9, 0, 1.9, 3.4), .02, .1, IRON)
    m.relief(F, box(-1.9, 3.4, 1.9, 3.8), 0, 1.6, RESEDA)
    FR.flat_quads(m, F, [(x - .06, 4, x + .06, 13.6) for x in (-1.0, 0, 1.0)] + [(-1.9, y, 1.9, y + .1) for y in np.arange(5, 13.6, 1.4)], .1, RESEDA)
    for k in range(6):
        m.block(F, -7 - k * .3, 7 + k * .3, -1, .0 + .1 - k * .16, 0, 1.6 + k * .4)
    # the older house, square, on a wall of rubble, and its stone annex. Its own axes are nearly those of the big one
    q = box(-20.6, -48.6, -8.0, -28.2)
    walls = dict(pitch=2.5, rows=[dict(y=1.0, high=3.9, wide=2.15, fill="iron", frame=0, sill=False), dict(y=5.2, high=3.9, wide=2.15, fill="iron", frame=0, sill=False)], ledges=[(4.95, .2, .1), (9.2, .3, .25)], finish=RESEDA, trim=RESEDA)
    c = np.array(shapely.geometry.polygon.orient(q, 1.0).exterior.coords)[:-1]
    for a, b in zip(c, np.roll(c, -1, axis=0)):
        front(m, a, b, walls, 9.6)
    steep(m, q, 9.6, 12.2, 2.4, 0, PANE, over=.1)
    steep(m, q.buffer(-2.6, join_style="mitre"), 12.2, 15.0, 3.4, 0, PANE, over=0)
    old = box(-27.4, -47.6, -20.6, -27.6)
    block(m, old, site, dict(pitch=3.4, rows=[dict(y=1.0, high=2.8, wide=1.5, top="arch"), dict(y=5.6, high=2.2, wide=1.3)], ledges=[(4.7, .3, .2), (9.4, .5, .45)]), 10.0, hip(10, 11.4, 3.4), court=None)
    return shapely.union_all([whole, q, old, box(-21.5, 24, -4, 32)])


#       place, direction of u, height of its ground, ids of the houses it replaces
PLACES = {
    "biron": (649796.3, 6861904.9, -101.9, 40.2, ("0000000241926611",)),
    "richelieu": (651536.6, 6863278.9, -18.8, 35.3, ("0000000245182527",)),
    "arsenal": (653297.4, 6861332.2, 38.9, 35.5, ("0000000309679811",)),
    "pavarsenal": (653211.9, 6861372.4, 39.3, 34.3, ("0000000309679793",)),
    "artsmetiers": (652671.8, 6863237.5, 155.6, 33.6, ("0000000000159807", "0000000000159808", "0000000000159815", "0000000000159818", "0000000000159819", "0000000000159833", "0000000000159156", "0000000000159157")),
    "galliera": (648405.0, 6863052.8, -86.5, 43.5, ("0000000245166256",)),
    "orangerie": (650311.8, 6862856.9, 63.1, 35.7, ("0000000245159970",)),
    "jeupaume": (650428.9, 6863063.3, -117.7, 36.3, ("0000000245198949",)),
    "guimet": (648202.4, 6863044.4, -21.1, 47.6, ("0000000245166053", "0000000000160624")),
    "jacquemart": (649454.5, 6864135.5, -87.2, 38.4, ("0000000245172767",)),
    "camondo": (649595.9, 6864527.5, -54.5, 45.5, ("0000000245173268",)),
    "cernuschi": (649574.2, 6864622.0, 112.1, 46.6, ("0000000245173283",)),
    "evolution": (652783.6, 6860436.6, 20.7, 37.85, ("0000000241932253",)),
    "paleonto": (653288.7, 6860554.9, 24.2, 34.7, ("0000000241932864",)),
    "mineralogie": (652861.8, 6860394.8, 110.9, 37.0, ("0000000241931461",)),
    "serres_plantes": (652870.9, 6860535.4, -69.9, 37.6, ("0000000241932738", "0000000241932737"))}


def build(name, homes, survey, part=None):
    return HM.sited(PLACES[name], globals()[name], homes, survey, part)
