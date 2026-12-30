"""The Latin Quarter and its schools for bake.py: the Hôtel de Cluny with the Roman baths, the two curved fronts of the Place du Panthéon (law school and town hall), the library of Sainte-Geneviève, the Collège de France,
the lycées Louis-le-Grand and Henri IV with the tower of Clovis, the École des Beaux-Arts and its hall on the quay, the medical school, the refectory of the Cordeliers, the École des Mines, the Institut d'art.

Ground plans from the register, heights from the laser scan, storeys and bays from photos. Local coordinates (m): u points out of the front named in PLACES, v to the left of whoever comes out of it, z up.
"""
import numpy as np
import shapely
from shapely.geometry import LineString, Point, Polygon, box

import fronts as FR
import louvre as LV
import mansions as HM
import marais as MZ
import ministries as MY
from churches import GOLD, SLATE, between, column, pediment, plane, round_top
from fronts import figure, front, slab, steep, trophy
from louvre import balustrade
from mansions import COURT, FLAT, PLAIN, block, chimneys, hip, mansard, whole_of
from marais import turret
from ministries import DRAWN, court_gate
from monuments_east import BRICK
from notre_dame import DARK, GLASS, IRON, LEAD, STONE, UP, WOOD, Frame
from towers import BROWN

USES = (FR, HM, MZ, MY)
arr = lambda *q: np.array(q, float)


def pointed(w, high, x=0.0, y=0.0, n=5):
    """The outline of a pointed arch."""
    r = w * .95
    t = np.linspace(0, np.arccos((r - w / 2) / r), n)
    rise = r * np.sin(t[-1])
    right = np.column_stack([x + w / 2 - r + r * np.cos(t), y + high - rise + r * np.sin(t)])
    left = np.column_stack([2 * x - right[:, 0], right[:, 1]])[::-1]
    return Polygon([(x - w / 2, y), (x + w / 2, y), *right, *left[1:]]).buffer(0)


def tracery(m, F, q, x, y, w, high, z, finish=STONE):
    """The bars of a gothic window: a middle post, two small arches, a ring above them."""
    bars = [box(x - .07, y, x + .07, y + high * .72), box(x - w / 2, y + high * .36, x + w / 2, y + high * .36 + .09)]
    for e in (-1, 1):
        s = pointed(w * .46, high * .7, x + e * w * .25, y)
        bars.append(s.difference(s.buffer(-.1)))
    ring = Point(x, y + high * .78).buffer(w * .2, quad_segs=3)
    bars.append(ring.difference(ring.buffer(-.1)))
    m.relief(F, shapely.union_all(bars).intersection(q), z, z + .14, finish)


# --- Cluny and the baths -------------------------------------------------------------------------------------------------------------------------

ABBOT = dict(pitch=3.7, rows=[dict(y=1.0, high=2.4, wide=1.7, fill="cross", frame=.16), dict(y=5.4, high=2.8, wide=1.75, fill="cross", frame=.18)], ledges=[(4.3, .22, .18), (4.9, .16, .12), (9.4, .5, .4)], rail=1.0,
    dormers=dict(kind="tall", y=.4, wide=1.55, high=2.9, z=-.2, every=2))
ARCADE = dict(ABBOT, bays=4, rows=[dict(y=.05, high=3.7, wide=2.7, top="point", fill="dark", deep=1.6), ABBOT["rows"][1]])


def roman(m, a, b, top, holes=(), thick=0.0, low=-4.6, bands=True):
    """A wall of small stones with courses of brick through it. top: a number or the outline of its upper edge along the wall; holes are left dark; thick: a wall that stands alone."""
    F, l = between(a, b)
    edge = [(-l / 2, top), (l / 2, top)] if np.isscalar(top) else [(-l / 2 + t * l, h) for t, h in top]
    shape = Polygon([(-l / 2, low), (l / 2, low), *edge[::-1]]).buffer(0)
    cut = shapely.union_all(list(holes)) if holes else Polygon()
    m.relief(F, shape.difference(cut), -max(thick, .9), 0, back=bool(thick))
    if holes and not thick:
        m.relief(F, cut.buffer(.1), -.95, -.9, DARK, sides=False)
    for h in holes:
        x0, y0, x1, y1 = h.bounds
        m.relief(F, h.buffer(.55).difference(h).intersection(shape).intersection(box(x0 - 1, (y0 + y1) / 2, x1 + 1, y1 + 1)), 0, .05, BRICK)
    if bands:
        for y in np.arange(1.4, shape.bounds[3], 1.5):
            m.relief(F, box(-l / 2, y, l / 2, y + .26).intersection(shape.difference(cut.buffer(.55) if holes else cut)), 0, .035, BRICK)
            if thick:
                B = Frame(F.at([0, 0], -thick), -F.n)
                m.relief(B, box(-l / 2, y, l / 2, y + .26).intersection(shapely.transform(shape.difference(cut), lambda q: q * [-1, 1])), 0, .035, BRICK)
    return Polygon(F.at(np.array([[-l / 2, 0], [l / 2, 0], [l / 2, 0], [-l / 2, 0]]), np.array([0, 0, -max(thick, .9), -max(thick, .9)]))[:, :2]).buffer(0)


def cluny(m, plans, site):
    """The abbots' town house of 1490 behind its battlements, built against the baths of the second century."""
    whole = whole_of({k: g for k, g in plans.items() if not k.endswith("153217")}, .5)
    old = box(-60, -90, -12, -19.5).union(box(-25.5, -36, -12, -19.5)).union(box(-60, -90, 3, -39.8))
    house = whole.difference(old).buffer(-.05).buffer(.05)
    house = shapely.union_all([g for g in shapely.get_parts(house) if g.area > 20]).difference(box(-60, -45, -18.5, 1))
    low = box(-60, -45, 30, -10.2)
    block(m, house, site, lambda p, n, l: ARCADE if -12.6 < p[1] < -9 and n[1] > .8 and p[0] > 0 else ABBOT, 9.9, hip(9.9, 16.4, 4.6), [(house.intersection(low), 9.4, hip(9.4, 13.4, 5), dict(ABBOT, rail=0))], court=lambda p, n, l: ABBOT)
    # the stair tower in the court
    c = arr(3.0, 12.2)
    ring = Point(c).buffer(2.45, quad_segs=2)
    p = np.array(shapely.geometry.polygon.orient(ring, 1.0).exterior.coords)[:-1]
    for k, (a, b) in enumerate(zip(p, np.roll(p, -1, axis=0))):
        rows = [dict(y=y, high=1.7, wide=.85, fill="cross", frame=.1) for y in ((2.6, 6.8, 11.0, 14.2) if k % 2 == 0 else (4.4, 8.8))]
        front(m, a, b, dict(bays=1, rows=rows, ledges=[(4.3, .2, .12), (9.4, .25, .16), (16.6, .5, .4)], rail=1.0), 17.0)
    steep(m, ring, 17.0, 19.4, 1.6, .3)
    turret(m, c[0] - 2.0, c[1] + 1.8, .95, 12.6, 18.6, 22.6, slits=[(15.4, .4, .9)], facing=100)
    # the wall on the street: battlements over a corbelled walk, a wide gate and a small one
    F, l = between((19.4, -6.6), (10.3, 23.0))
    gate, door = round_top(3.7, 4.4, -2.0, -1.5, 8).union(box(-3.85, -1.5, -.15, 2.4)), round_top(1.2, 3.9, -6.6, -1.5, 5)
    m.relief(F, box(-l / 2, -1.5, l / 2, 6.0).difference(gate.union(door)), -1.1, 0, back=True)
    m.relief(F, gate.union(door), -.7, -.6, WOOD, back=True, sides=False)
    for h in (gate, door):
        m.relief(F, h.buffer(.32).difference(h).intersection(box(-20, .6, 20, 9)), 0, .2)
    q = pointed(2.4, 2.0, -2.0, 4.0)
    m.relief(F, q.difference(q.buffer(-.22)).intersection(box(-6, 4.4, 6, 8)), 0, .22)
    m.buds(F.at([-2.0, 6.2], .15), (.2, .2, .4), STONE)
    m.block(F, -l / 2, l / 2, 5.6, 6.0, 0, .45)
    for x in np.arange(-l / 2 + .9, l / 2, 2.05):
        m.block(F, x - .62, x + .62, 6.0, 7.1, -.1, .4)
        m.relief(F, box(x - .62, 6.0, x + .62, 7.1), -.12, -.1, back=True)
        m.block(F, x - .75, x + .75, 7.05, 7.2, -.14, .5)
        for e in (-.7, 0, .7):
            m.block(F, x + e - .14, x + e + .14, 5.15, 5.6, 0, .32)
    # the cold bath: a hall 14 m high, its bare wall to the boulevard; before it two rooms without roofs
    rect = [arr(-34.0, -44.0), arr(-12.9, -45.6), arr(-11.6, -26.6), arr(-32.6, -25.2)]
    hall = Polygon(rect)
    out = []
    for k in range(4):
        a, b = (rect[k], rect[(k + 1) % 4])
        F, l = between(a, b)
        big = round_top(3.2, 4.6, 0, 6.2, 8)
        if k in (0, 2):                                                                                    # the gable walls
            roman(m, a, b, [(0, 9.8), (.5, 14.2), (1, 9.8)], [big, *[round_top(2.5, 3.8, x, 0, 6) for x in (-6.4, 0, 6.4)]])
        else:
            roman(m, a, b, 9.8, [round_top(1.8, 3.4, x, 4.6, 6) for x in (-5, 5)])
        m.relief(F, box(-9, 0, 9, 9).intersection(big), -.7, -.6, GLASS, sides=False) if k in (0, 2) else None
    mid = lambda a, b: (a + b) / 2
    FR.gable_roof(m, mid(rect[0], rect[1]), mid(rect[2], rect[3]), 10.6, 10.0, 14.5, BROWN, over=.3)
    out.append(hall)
    wild = lambda *h: [(k / (len(h) - 1), y) for k, y in enumerate(h)]
    arch = lambda x, w=2.4, h=3.6: round_top(w, h, x, 0, 6)
    for a, b, tops, holes in (((-29.4, -45.6), (-30.4, -56.4), wild(9.2, 8.6, 8.9, 7.2, 7.6), []), ((-12.9, -56.6), (-12.0, -45.8), wild(5.2, 6.4, 6.0, 7.4, 8.2), []), ((-30.0, -56.2), (-19.4, -57.3), wild(7.4, 6.0, 5.6, 6.2, 5.0, 5.8), [arch(-2.4), arch(2.2)]),
            ((-15.4, -57.4), (-16.2, -74.6), wild(6.0, 5.4, 6.8, 4.6, 5.6), [arch(-4.6, 2.2, 3.0), arch(3.8, 2.2, 3.0)]), ((-16.0, -74.8), (-3.6, -75.6), wild(5.4, 6.2, 4.8, 5.6), [arch(0, 2.6, 3.4)]), ((-3.4, -75.4), (-2.6, -62.6), wild(5.2, 4.2, 5.8, 6.2), [])):
        out.append(roman(m, arr(*a), arr(*b), tops, holes, thick=1.7))
    # the low part beside the court, between the house and the hall
    chimneys(m, [(-5, -5, (0, 1), 2.4), (-5, 6, (0, 1), 2.4), (-5, 20, (0, 1), 2.4), (10, -21, (1, 0), 2.4)], 13.5, 19.6)
    rest = shapely.union_all([house, ring, *out])
    return rest.union(Polygon([(19.4, -6.6), (10.3, 23.0), (9.3, 22.7), (18.4, -6.9)]).difference(Polygon([(15.6, 6.6), (14.2, 10.6), (11, 10), (13, 5)])))


# --- The Place du Panthéon ------------------------------------------------------------------------------------------------------------------------

SQUARE = dict(pitch=4.1, rows=[dict(y=.9, high=2.9, wide=1.5, crown=None), dict(y=6.4, high=3.3, wide=1.6, crown="flat"), dict(y=11.6, high=2.2, wide=1.5), dict(y=15.4, high=1.5, wide=1.45)], rough=[(.3, 5.2, .55)], ledges=[(5.3, .45, .35), (14.2, .5, .5), (17.6, .7, .7)],
    dormers=dict(kind="zinc", y=.6, wide=1.1, high=1.3, z=-.8, every=2))
BEHIND = dict(bays=1, rows=[dict(y=1.0, high=4.4, wide=2.1, top="arch", fill="iron", crown="key"), dict(y=8.0, high=1.7, wide=1.7, top="eye"), dict(y=10.8, high=2.2, wide=1.6)], rough=[(.3, 6.4, .55)], ledges=[(6.6, .4, .3), (14.2, .5, .5), (17.6, .7, .7)])


def curved(m, whole, a, b, inside, deep=2.6, clock=False):
    """The hollow front of Soufflot's twin buildings between their two end blocks, from a to b with the square on the right: four giant columns with a gable before it. inside: a point in the building. Returns the new ground plan and its middle walls."""
    a, b = arr(*a), arr(*b)
    c = (a + b) / 2
    d = (b - a) / np.hypot(*(b - a))
    n = arr(d[1], -d[0])                                          # to the square
    half = np.hypot(*(b - a)) / 2
    r = (half ** 2 + deep ** 2) / 2 / deep
    o = c + n * (r - deep)
    t = np.linspace(-1, 1, 8) * np.arcsin(half / r)
    arc = np.array([o - n * r * np.cos(q) + d * r * np.sin(q) for q in t])
    new = whole.union(Polygon([a, b, b - n * 9, a - n * 9])).difference(Polygon([*arc, b + n * 14, a + n * 14]))
    F = Frame(arr(*(c - n * deep), 0), arr(*n, 0))
    FR.portico(m, F, -8.1, 8.1, 4, .9, 14.0, 2.6, .78, 2.6, 3.5, 1.0)
    for k in range(4):
        m.block(F, -7.6 - k * .3, 7.6 + k * .3, -1, .9 - k * .22, 0, 3.8 + k * .35)
    if clock:
        FR.dial(m, Frame(F.at([0, 0], 3.4), F.n), 0, 18.1, .85, .1)
    figure(m, F, -2.6, 16.95, 3.0, 1.5, "seated_robe", luck=1)
    figure(m, F, 2.6, 16.95, 3.0, 1.5, "seated_robe", luck=2, flip=True)
    line = LineString(arc)
    return new, lambda p: line.distance(Point(p)) < .5


def droit(m, plans, site):
    whole = whole_of(plans, .5)
    whole, hollow = curved(m, whole, (-26.0, -30.5), (-5.65, -9.5), None)
    side = dict(pitch=4.6, rows=[dict(y=1.0, high=3.4, wide=2.2, top="arch", fill="fine", crown="key"), dict(y=6.6, high=5.0, wide=2.0, top="arch", fill="fine", crown="round"), dict(y=13.4, high=2.2, wide=1.5)], order=[(6.0, 12.6, .9, .3, "round")], rough=[(.3, 5.4, .55)],
        ledges=[(5.5, .45, .35), (12.7, .5, .5), (17.4, .8, .8)], dormers=dict(kind="round", y=.5, wide=1.3, high=1.8, z=-.5, every=2))
    block(m, whole, site, lambda p, n, l: dict(BEHIND) if hollow(p) else side if p[0] < -44 else SQUARE, 18.2, hip(18.2, 21.4, 5), [(box(-200, -27.5, -57, 60), 17.6, FLAT, lambda p, n, l: dict(side, dormers=(), ledges=[*side["ledges"][:2], (16.8, .8, .8)]))], court=lambda p, n, l: COURT)
    chimneys(m, [(-22, -12, (.7, -.7), 2.6), (-40, -26, (0, 1), 2.6), (-90, -32, (1, 0), 2.6)], 19.6, 24.4)
    return whole


def mairie5(m, plans, site):
    whole = whole_of({k: g for k, g in plans.items() if g.area > 60}, .5)
    whole, hollow = curved(m, whole, (-6.9, 30.4), (-26.3, 50.4), None, clock=True)
    block(m, whole, site, lambda p, n, l: dict(BEHIND) if hollow(p) else SQUARE, 18.2, mansard(18.2, 3.2, 1.8, 1.4, 6), court=lambda p, n, l: COURT)
    chimneys(m, [(-9, 8, (0, 1), 2.6), (-22, 28, (.7, .7), 2.6), (-10, -12, (0, 1), 2.6), (-40, 50, (0, 1), 2.6)], 21, 26)
    return whole


# --- Sainte-Geneviève, Collège de France -----------------------------------------------------------------------------------------------------------

LABROUSTE = dict(bays=19, rows=[dict(y=1.6, high=2.6, wide=1.45, top="arch", fill="iron", crown="key", frame=.16), dict(y=9.9, high=4.9, wide=3.05, top="arch", fill="fine", deep=.7, frame=.3)],
    order=[(7.2, 14.9, .75, .42, "strip")], between=(), rough=[(.4, 5.0, .62)], ledges=[(5.2, .3, .25), (6.7, .5, .45), (9.4, .35, .5), (16.0, .4, .4), (16.9, .7, .8)])


def bsg(m, plans, site):
    """The library of 1850: a long plain base, and above it nineteen arches over panels that carry the names of 810 writers."""
    whole = whole_of(plans, .4)
    main = box(-21.6, -43, 1, 43)
    long = dict(LABROUSTE, rows=[dict(LABROUSTE["rows"][0], only=[k for k in range(19) if k != 9]), LABROUSTE["rows"][1]])
    kind = lambda p, n, l: long if l > 60 else dict(LABROUSTE, bays=max(int(round(l / 4.49)), 1)) if p[0] > -21.8 and l > 9 else dict(COURT, rows=COURT["rows"][:3], ledges=[(12.0, .5, .5)])
    block(m, whole, site, kind, 12.6, hip(12.6, 16, 5), [(main, 17.8, [(.4, 18.1), (8.5, 21.6), (10.5, 21.8)], None), (box(-60, -16, -44, 24), 15.0, hip(15, 17.4, 5), dict(COURT, rows=COURT["rows"][:4]))])
    for a, b, n in (((0, -42.7), (0, 42.6), 19), ((0, 42.6), (-21.3, 42.5), 5), ((-21.3, -42.7), (0, -42.7), 5)):
        F, l = between(a, b)
        xs = -l / 2 + (np.arange(n) + .5) * l / n
        for x in xs:                                                                                       # the panels with their names, and the garlands below them
            m.relief(F, box(x - 1.45, 7.5, x + 1.45, 9.35), 0, .06)
            FR.flat_quads(m, F, [(x - 1.3 + c * .92, 7.66 + k * .2, x - 1.3 + c * .92 + .74, 7.72 + k * .2) for c in range(3) for k in range(8)], .066, BROWN)
            t = np.linspace(-1, 1, 9)
            q = np.column_stack([x + t * 1.8, 6.5 - .55 * (1 - t * t)])
            m.buds(F.at(q, np.full(9, .12)), (.24, .12, .15), STONE)
        for x in -l / 2 + np.arange(n + 1) * l / n:
            m.lathe(F.at([x, 6.55], .16), [(.2, -.05), (.2, .05), (0, .08)], 8, STONE)
    F, l = between((0, -42.7), (0, 42.6))
    q = round_top(2.3, 4.4, 0, 0, 8)
    m.relief(F, q.buffer(.5).difference(q).intersection(box(-3, 0, 3, 6)), 0, .22)
    m.relief(F, q.buffer(.05), .02, .1, DARK, sides=False)
    m.relief(F, box(-1.1, 0, -.05, 3.2).union(box(.05, 0, 1.1, 3.2)), .1, .16, WOOD)
    for e in (-1, 1):
        m.lathe(F.at([e * 1.75, .2], .35), [(.16, -1.2), (.12, 0), (.07, 2.2), (.18, 2.5), (.1, 3.2), (0, 3.6)], 8, STONE)                # torches beside the door
    return whole


CHALGRIN = dict(pitch=4.05, rows=[dict(y=.9, high=3.1, wide=1.5), dict(y=6.0, high=2.6, wide=1.4)], ledges=[(4.9, .4, .3), (10.7, .7, .7)], rough=[(.4, 4.8, .5)], dormers=dict(kind="stone", y=.5, wide=1.15, high=1.5, z=-.4, every=1))


def college(m, plans, site):
    """The Collège de France: Chalgrin's court of 1780 with a gate of three arches toward the square on Rue des Écoles."""
    whole = whole_of(plans, .4)
    yard = dict(pitch=4.0, rows=[dict(y=.2, high=4.1, wide=2.0, top="arch", fill="fine", crown="key"), dict(y=6.0, high=2.6, wide=1.4)], ledges=CHALGRIN["ledges"], dormers=CHALGRIN["dormers"])
    inside = lambda p: -32.2 < p[0] < -9 and -10.9 < p[1] < 20
    block(m, whole, site, lambda p, n, l: yard if inside(p) else CHALGRIN, 11.4, hip(11.4, 18.4, 5), [(box(-80, -25, -59.2, 25), 8.0, hip(8, 11.4, 6), dict(pitch=4.4, rows=[dict(y=1.0, high=3.8, wide=1.8, top="arch", fill="fine")], ledges=[(7.3, .6, .5)]))], court=COURT)
    F, l = between((-9.8, 20.6), (-31.5, 20.8))
    court_gate(m, F, 0, 3.6, 5.6, 8.6, 2, .42, .9, "gable", 1.2)
    for e in (-1, 1):
        a, b = sorted((e * 5.0, e * (l / 2 + .1)))
        m.block(F, a, b, -1, 1.0, -.6, 0)
        m.relief(F, box(a, -1, b, 1.0), -.62, -.6, back=True)
        FR.grille(m, F, a, b, 1.0, 3.6, -.3)
    G, w = between((-10.0, -10.3), (-31.2, -10.2))
    pediment(m, G, 0, 11.4, 5.0, 2.2, .3, 1.4)
    FR.dial(m, G, 0, 12.3, .62, .35)
    m.block(Frame(arr(-20.6, 0, 0), arr(0, 1, 0)), -.8, .8, .0, 1.4, 2.0, 3.6)
    figure(m, Frame(arr(-20.6, 2.6, 0), arr(0, 1, 0)), 0, 1.4, 0, 2.4, "seated_robe", whole=True)
    chimneys(m, [(-5, -14, (0, 1), 2.4), (-5, 8, (0, 1), 2.4), (-36, 10, (0, 1), 2.4), (-36, -14, (0, 1), 2.4), (-52, 0, (0, 1), 2.4)], 15.4, 20)
    return whole.union(Polygon([(-9.8, 20.6), (-15.6, 20.6), (-15.6, 19.6), (-9.8, 19.6)])).union(Polygon([(-25.6, 20.6), (-31.5, 20.7), (-31.5, 19.7), (-25.6, 19.6)]))


# --- The lycées ------------------------------------------------------------------------------------------------------------------------------------

LOUIS = dict(pitch=4.9, rows=[dict(y=1.6, high=2.7, wide=2.0, top="arch", fill="fine", frame=.2), dict(y=7.4, high=3.0, wide=2.6, twin=True), dict(y=12.4, high=2.8, wide=2.6, twin=True), dict(y=16.8, high=2.4, wide=2.7, twin=True, frame=.1)],
    order=[(16.4, 19.4, .5, .3, "round")], ledges=[(6.1, .5, .4), (11.5, .25, .2), (15.9, .5, .5), (19.9, .8, .85)], rough=[(.3, 5.9, .6)], dormers=dict(kind="stone", y=.4, wide=1.2, high=1.7, z=-.3, every=1))
PORCH = dict(LOUIS, bays=11, rows=[dict(y=.05, high=5.6, wide=3.5, top="arch", fill="iron", deep=1.2, crown="key", frame=.35, only=[3, 4, 5, 6, 7]), dict(LOUIS["rows"][0], only=[0, 1, 2, 8, 9, 10]), *LOUIS["rows"][1:]], ledges=[(6.9, .5, .4), *LOUIS["ledges"][1:]], order=[(16.4, 19.4, .5, .3, "round")])


def louislegrand(m, plans, site):
    whole = whole_of(plans, .5)
    yard = dict(pitch=4.2, rows=[dict(y=.2, high=3.4, wide=2.6, top="arch", fill="fine"), dict(y=4.8, high=2.4, wide=1.4), dict(y=8.6, high=2.2, wide=1.4), dict(y=12.0, high=1.8, wide=1.3)], ledges=[(4.2, .25, .2), (14.4, .5, .5)], dormers=dict(kind="zinc", y=.5, wide=1.1, high=1.3, z=-.7, every=2))
    tall = box(-14.2, -80, 5, 80).union(box(-60, 52, 5, 80))
    def kind(p, n, l):
        if p[0] > -3 and n[0] > .8:
            return dict(PORCH) if abs(p[1]) < 24 else LOUIS
        return LOUIS if n[1] > .8 and p[1] > 60 or n[1] < -.8 and p[1] < -60 else yard
    rest = whole.difference(tall)
    block(m, whole, site, lambda p, n, l: kind(p, n, l) if tall.buffer(.3).contains(Point(p)) else yard, 15.0, hip(15, 18.4, 5.5), [(tall.intersection(whole), 20.8, mansard(20.8, 2.8, 1.8, 1.6, 6), kind)], court=yard)
    c = arr(-14.5, 21.2)                                                                                   # the clock turret over the first court
    for k, (z0, z1, h) in enumerate(((14, 23.5, 2.1), (23.5, 27.0, 1.5))):
        q = box(c[0] - h, c[1] - h, c[0] + h, c[1] + h)
        p = np.array(shapely.geometry.polygon.orient(q, 1.0).exterior.coords)[:-1]
        for a, b in zip(p, np.roll(p, -1, axis=0)):
            front(m, a, b, dict(bays=1, rows=[dict(y=z1 - 3.0, high=2.2, wide=1.1, top="arch", fill="open" if k else "blind")], ledges=[(z1 - .4, .4, .35)]), z1, z0)
            if not k:
                FR.dial(m, between(a, b)[0], 0, z1 - 2.2, .8, .08)
        slab(m, q, z1, LEAD)
    m.lathe((*c, 27.0), [(1.9, 0), (1.7, .5), (1.3, 1.5), (.7, 2.3), (.3, 2.8), (.28, 3.8), (0, 4.6)], 12, SLATE)
    chimneys(m, [(-7, v, (1, 0), 2.6) for v in (-50, -22, 22, 50)] + [(-40, 20, (0, 1), 2.6), (-40, -23, (0, 1), 2.6), (-60, -65, (0, 1), 2.6)], 17.6, 26.4)
    return whole


HENRI = dict(pitch=4.3, rows=[dict(y=1.0, high=2.8, wide=1.5), dict(y=5.6, high=2.7, wide=1.45), dict(y=9.7, high=2.0, wide=1.35)], ledges=[(4.7, .35, .25), (12.4, .6, .6)], rough=[(.3, 4.5, .6)], dormers=dict(kind="zinc", y=.6, wide=1.1, high=1.3, z=-.8, every=2))


def henri4(m, plans, site):
    """The old abbey of Sainte-Geneviève, with the tower of its church, which was pulled down in 1807: Romanesque below, two Gothic storeys on top."""
    tower = box(-57.4, -89.6, -47.9, -80.4)
    whole = whole_of({k: g for k, g in plans.items() if g.area > 100}, .5).difference(box(-59.5, -90.6, -46.9, -79.8))
    whole = shapely.union_all([g for g in shapely.get_parts(whole) if g.area > 30])
    main = box(-60, -60, 1, -46.0).union(box(-60, -13, 1, -1))
    wall = box(-5, -.7, 2, 60)
    long = dict(HENRI, rows=[dict(y=1.0, high=3.2, wide=1.6, top="arch", fill="fine"), dict(y=6.0, high=3.2, wide=1.5), dict(y=11.0, high=2.4, wide=1.4)], ledges=[(5.1, .35, .25), (14.6, .6, .6)])
    block(m, whole, site, HENRI, 13.0, hip(13, 16.6, 4.6), [(main, 15.2, hip(15.2, 19.2, 5), long), (wall, 4.6, FLAT, dict(rows=[], ledges=[(4.2, .4, .3)]))], court=lambda p, n, l: long)
    F, l = between((.05, -58.0), (.05, -43.6))                                                              # the middle of the front: an arched door, a wide window, a tall dormer with columns
    m.relief(F, box(-4.4, -1.5, 4.4, 15.4).difference(shapely.union_all([round_top(1.8, 4.6, 0, 0, 7), round_top(2.6, 3.6, 0, 7.0, 7), *[box(x - .6, 7.0, x + .6, 10.6) for x in (-2.9, 2.9)]])), -.2, .75)
    m.relief(F, round_top(1.8, 4.6, 0, 0, 7), .1, .14, WOOD, sides=False)
    m.relief(F, shapely.union_all([round_top(2.6, 3.6, 0, 7.0, 7), *[box(x - .6, 7.0, x + .6, 10.6) for x in (-2.9, 2.9)]]), .1, .14, GLASS, sides=False)
    FR.flat_quads(m, F, [(x - .04, 7, x + .04, 10.4) for x in (-.45, .45, -2.9, 2.9)] + [(-3.5, 8.8, 3.5, 8.88)], .2, LV.PAINT)
    for x in (-3.9, -1.75, 1.75, 3.9):
        LV.pilaster(m, F, x, .55, 0, 5.6, .95)
        LV.pilaster(m, F, x, .5, 6.6, 11.6, .95)
    for y in (5.7, 11.7, 15.0):
        m.ledge(F, -4.6, 4.6, y, .5, .7, .45)
    FR.dormer(m, F, 0, 15.4, 2.0, 3.0, "stone", .6)
    # the tower: walls with buttresses, blind arches below, two storeys of pairs of pointed openings, pinnacles
    p = np.array(shapely.geometry.polygon.orient(tower, 1.0).exterior.coords)[:-1]
    for a, b in zip(p, np.roll(p, -1, axis=0)):
        F, l = between(a, b)
        lights = [pointed(1.05, h, x, y) for y, h in ((22.4, 6.2), (30.4, 6.4)) for x in (-1.15, 1.15)]
        small = [round_top(1.0, 2.6, x, 14.6, 5) for x in (-1.5, 1.5)]
        m.relief(F, box(-l / 2, -1.5, l / 2, 38.6).difference(shapely.union_all([*lights, *small])), -.9, 0)
        m.relief(F, shapely.union_all([*lights, *small]).buffer(.05), -.95, -.9, DARK, sides=False)
        for q in lights:
            m.relief(F, q.buffer(.28).difference(q), 0, .16)
            x0, y0, x1, y1 = q.bounds
            m.relief(F, shapely.union_all([box(x0, y, x1, y + .16) for y in np.arange(y0 + .7, y1 - 1.2, .75)]).intersection(q), -.5, -.1)
        for q in small:
            m.relief(F, q.buffer(.25).difference(q), 0, .14)
        for x in (-2.6, 0, 2.6):
            m.relief(F, round_top(2.0, 5.4, x, 6.4, 6).buffer(.2).difference(round_top(2.0, 5.4, x, 6.4, 6)), 0, .14)
        for e in (-1, 1):
            x = e * (l / 2 - .75)
            for y0, y1, d in ((-1.5, 12.6, .8), (12.6, 21, .6), (21, 29.4, .5), (29.4, 37.6, .4)):
                m.block(F, x - .72, x + .72, y0, y1, 0, d)
        for y, h, d in ((12.6, .3, .3), (21.0, .35, .35), (29.4, .35, .35), (37.4, .6, .5)):
            m.ledge(F, -l / 2 - .3, l / 2 + .3, y, h, 0, d)
        balustrade(m, F, -l / 2, l / 2, 38.6, 1.3, .1, 2.3)
        for x in (-1.6, 1.6):
            m.block(F, x - .12, x + .12, 36.4, 36.9, 0, 1.3)
    for a, b in ((-57.4, -89.6), (-57.4, -80.4), (-47.9, -80.4), (-47.9, -89.6)):
        m.lathe((a, b, 38.4), [(.85, 0), (.85, 2.6), (1.0, 2.7), (1.0, 2.95), (.62, 3.0), (.06, 6.4), (.18, 6.55), (0, 7.0)], 8, STONE)
    slab(m, tower, 38.6, LEAD)
    # the small dome where the wings cross
    m.lathe((-58.4, -51.4, 0), [(3.9, 16), (3.9, 20.4), (4.2, 20.6), (4.2, 20.9)], 8, STONE)
    m.lathe((-58.4, -51.4, 20.9), [(4.1, 0), (3.6, 1.2), (2.4, 2.4), (1.0, 3.0), (.9, 4.4), (0, 5.4)], 16, SLATE)
    chimneys(m, [(-5, v, (1, 0), 2.6) for v in (-92, -70, -30, -16)] + [(-30, -51, (0, 1), 2.6), (-30, -6, (0, 1), 2.6), (-104, -70, (1, 0), 2.6)], 14, 20.6)
    return whole.union(tower)


# --- The Beaux-Arts --------------------------------------------------------------------------------------------------------------------------------

STUDIES = dict(bays=11, rows=[dict(y=.8, high=3.5, wide=1.7, crown="flat"), dict(y=6.6, high=5.0, wide=2.1, top="arch", fill="fine", frame=.2, crown="key"), dict(y=15.0, high=2.1, wide=1.5)], rough=[(.3, 5.4, .55)], order=[(6.3, 13.2, .62, .42, "round"), (14.6, 18.0, .5, .16, "strip")],
    ledges=[(5.5, .5, .5), (13.3, .8, .75), (18.6, .6, .7)], rail=1.1)
STUDY_WING = dict(pitch=4.3, rows=[*STUDIES["rows"][:1], dict(y=6.6, high=5.0, wide=1.9, top="arch", fill="fine", frame=.2)], rough=STUDIES["rough"], ledges=[(5.5, .5, .5), (13.3, .5, .5), (15.9, .6, .6)])


def beauxarts(m, plans, site):
    """Duban's palace of studies (1840) around a court under glass, and before it the chapel that wears the front of the château of Anet."""
    whole = whole_of(plans, .45)
    middle = box(-9.5, -20.4, 1, 20.3)
    yard = box(-33.5, -20.2, -9.5, 20.2)
    apse = box(-53, -5.4, -44.8, 12.4)
    chapel_side = whole.intersection(box(1.5, -90, 90, 90))
    palace = whole.difference(chapel_side)
    block(m, palace, site, lambda p, n, l: dict(STUDIES) if p[0] > -3 and abs(p[1]) < 19 else STUDY_WING, 16.6, hip(16.6, 19.0, 6), [(middle, 20.0, FLAT, None), (yard, 17.0, [(.2, 17.2), (8, 20.6), (11, 21)], lambda *q: None), (apse, 11.4, hip(11.4, 14, 5), None)], court=STUDY_WING)
    for s in (-1, 1):                                                                                      # panes over the court
        c = -21.5
        xs = np.arange(-17.6, 17.7, 1.4)
        for v in xs:
            a = np.array([[c + s * 10.4, v - .62, 17.75], [c + s * 10.4, v + .62, 17.75], [c + s * 2.2, v + .62, 20.55], [c + s * 2.2, v - .62, 20.55]])
            m.quads([a if s > 0 else a[::-1]], [arr(s * .32, 0, .95)], GLASS)
    G, w = between((0, -20.3), (0, 20.2))
    for x in (-3.6, 0, 3.6):
        q = round_top(2.0, 4.4, x, 0, 7)
        m.relief(G, q, .02, .08, DARK, sides=False)
        m.relief(G, q.buffer(.3).difference(q).intersection(box(-9, 0, 9, 6)), 0, .22)
    for k in range(3):
        m.block(G, -6.4 - k * .35, 6.4 + k * .35, -1, .45 - k * .15, 0, 1.2 + k * .35)
    if not chapel_side.is_empty:
        cells = dict(pitch=3.9, rows=[dict(y=.6, high=3.4, wide=1.8, top="arch", fill="fine"), dict(y=6.4, high=2.6, wide=1.4)], ledges=[(5.2, .3, .25), (11.4, .6, .5)])
        block(m, chapel_side, site, cells, 12.0, hip(12, 15, 5), court=cells)
    return whole


def anet(m, plans, site):
    """The old convent chapel on the first court: its end wall is the middle of the château of Anet (1550), three storeys of columns brought here in 1800. Behind it a cloister with a mulberry tree."""
    whole = whole_of(plans, .4)
    chapel = Polygon([(-49.95, -29.3), (5, -28.1), (5, -17.4), (-49.9, -18.6)])
    cells = dict(pitch=3.9, rows=[dict(y=.6, high=3.6, wide=2.0, top="arch", fill="fine", crown="key"), dict(y=6.4, high=2.8, wide=1.5, crown="flat")], ledges=[(5.2, .35, .3), (11.0, .6, .6)], between=[dict(kind="panel", y=1.0, high=3.0, wide=.8)])
    cloister = dict(pitch=3.6, rows=[dict(y=.3, high=3.6, wide=2.4, top="arch", fill="dark", deep=1.2), dict(y=6.0, high=2.2, wide=1.4)], order=[(.2, 4.6, .4, .15, "strip")], ledges=[(4.8, .4, .35), (9.6, .5, .5)])
    nave = dict(pitch=5.4, rows=[dict(y=4.6, high=5.0, wide=1.9, top="point", fill="fine", frame=.2)], ledges=[(12.0, .5, .4)])
    block(m, whole, site, cells, 11.6, hip(11.6, 15.2, 5.4), [(chapel, 12.6, None, lambda p, n, l: DRAWN(p, n, l) if n[0] < -.8 else nave)], court=cloister)
    a, b = arr(-49.9, -23.95), arr(4.9, -22.75)
    FR.gable_roof(m, a, b, 5.35, 12.6, 18.4)
    F, l = between((-49.93, -18.6), (-49.95, -29.3))
    m.relief(F, box(-l / 2, -1.5, l / 2, 12.6).union(Polygon([(-l / 2, 12.6), (l / 2, 12.6), (0, 18.6)])), -.7, 0, back=True)
    q = round_top(2.7, 4.9, 0, 0, 9)
    m.relief(F, q, .02, .08, WOOD, sides=False)
    m.relief(F, q.buffer(.35).difference(q).intersection(box(-3, 0, 3, 7)), 0, .3)
    y = 0
    for k, (h, r, half) in enumerate(((6.0, .36, 4.9), (5.4, .32, 4.7), (4.6, .28, 4.5))):
        for e in (-1, 1):
            for x in (half - .45, half - 1.55):
                m.block(F, e * x - r * 1.5, e * x + r * 1.5, y - (1 if k == 0 else 0), y + .7, 0, .9 + r)
                column(m, F.at([e * x, y + .7], .75), r, h - 1.5)
            if k:
                FR.niche(m, F, e * (half - 1.0), y + .9, .5, 2.4, .05, luck=k + 2 * (e > 0), canopy=False)
        m.block(F, -half - .1, half + .1, y + h - .8, y + h - .3, 0, 1.25)
        m.block(F, -half - .35, half + .35, y + h - .3, y + h, 0, 1.55)
        y += h
    w1 = round_top(2.3, 3.4, 0, 7.0, 8)
    m.relief(F, w1, .02, .08, DARK, sides=False)
    m.relief(F, w1.buffer(.25).difference(w1), 0, .25)
    figure(m, F, 0, 12.1, .3, 3.2, "robe", luck=3)
    pediment(m, F, 0, 16.0, 2.6, 1.3, 1.0, 1.0)
    for e in (-1, 1):
        trophy(m, F, e * 3.8, 16.0, .6, 1.7)
    chimneys(m, [(-30, 18, (0, 1), 2.4), (-6, 0, (1, 0), 2.4)], 13.5, 18.4)
    return whole


MELPOMENE = dict(bays=5, rows=[dict(y=.2, high=4.6, wide=2.6, top="arch", fill="iron", deep=.6, crown="key", frame=.3), dict(y=7.4, high=6.2, wide=5.0, top="arch", fill="fine", deep=.5, frame=.35)], rough=[(.3, 6.0, .6)], order=[(7.0, 14.6, 1.0, .35, "two")], ledges=[(6.1, .6, .6), (14.7, .7, .6), (18.6, .8, .9)],
    between=[dict(kind="panel", y=16.0, high=1.6, wide=1.4)])


def malaquais(m, plans, site):
    """The exhibition hall of 1862 on the Quai Malaquais, and the old house of Chimay beside it."""
    whole = whole_of(plans, .5)
    hall = box(-60, -40, 1, 5.4)
    old = dict(pitch=3.9, rows=[dict(y=.8, high=3.0, wide=1.5, top="seg"), dict(y=5.4, high=3.4, wide=1.45, rail=1), dict(y=10.2, high=2.4, wide=1.4)], ledges=[(4.6, .3, .25), (13.6, .7, .7)], dormers=dict(kind="round", y=.4, wide=1.2, high=1.6, z=-.4, every=2))
    block(m, whole, site, lambda p, n, l: dict(MELPOMENE) if p[0] > -2 and p[1] < 6 and l > 30 else old, 14.4, mansard(14.4, 3.0, 1.6, 1.6, 6), [(hall, 19.4, [(.4, 19.6), (6, 21.6), (14, 21.8)], lambda p, n, l: dict(MELPOMENE) if n[0] > .8 and l > 30 else dict(COURT)), (box(-42, 3, 1, 19), 18.6, mansard(18.6, 2.8), dict(old, rows=[*old["rows"], dict(y=14.4, high=2.2, wide=1.3)], ledges=[(4.6, .3, .25), (13.6, .3, .3), (17.8, .7, .7)]))], court=old)
    F, l = between((0, -37.4), (.1, 5.6))
    for x in np.linspace(-l * .4, l * .4, 5):
        figure(m, F, x, 14.9, .2, 1.1, "putto")
    return whole


# --- Medicine ------------------------------------------------------------------------------------------------------------------------------------

GONDOUIN = dict(pitch=4.0, rows=[dict(y=1.0, high=3.0, wide=1.5), dict(y=8.0, high=2.8, wide=1.45)], ledges=[(6.4, .7, .6), (13.8, .7, .8)])
GINAIN = dict(pitch=4.7, rows=[dict(y=.9, high=3.2, wide=1.7), dict(y=6.8, high=5.2, wide=2.2, top="arch", fill="fine", frame=.25), dict(y=14.2, high=2.2, wide=1.5)], rough=[(.3, 5.3, .55)], order=[(6.5, 13.2, .9, .3, "flat")], ledges=[(5.5, .5, .4), (13.3, .5, .4), (17.3, .9, .9)])
BOULEVARD = dict(GINAIN, rows=[*GINAIN["rows"][:2], dict(y=14.2, high=3.0, wide=1.6)], between=[dict(kind="disc", y=11.0, high=1.2, wide=1.2)], ledges=[(5.5, .5, .4), (13.3, .5, .4), (18.8, .9, .9)])


def medecine(m, plans, site):
    """The school of surgery of 1775: columns along the street, open to the court, where a temple front stands before the round theatre; around it the enlargement of 1900 with its bare wall on the boulevard."""
    whole = whole_of(plans, .4)
    street = box(-7.2, -16.1, 1, 16.1)
    yard = box(-30.4, -16.1, -6.9, 16.1)
    body = whole.difference(street).difference(yard)
    old = box(-40, -28.2, 1, 28.2)
    back = Polygon([(-20, -80), (-90, 60), (-60, 75), (-40, 20), (-15, -45)])
    def kind(p, n, l):
        return GONDOUIN if p[0] > -31.5 and abs(p[1]) < 28.4 else BOULEVARD if n[0] < -.5 else GINAIN
    block(m, body, site, kind, 18.2, mansard(18.2, 2.6, 1.8, 1.4, 6), [(old.intersection(body), 14.6, hip(14.6, 17.4, 6), None), (body.intersection(Polygon([(-86, 52), (-20, -84), (-7, -78), (-73, 58)])), 19.8, mansard(19.8, 4.0, 2.6, 1.4, 7), BOULEVARD)], court=lambda p, n, l: GONDOUIN if yard.buffer(.6).contains(Point(p)) else COURT)
    # the wing on the street: four rows of columns under a storey with a long relief
    F, l = between((0, -16.1), (0, 16.1))
    for z, r in ((-.62, .52), (-6.1, .52)):
        for x in np.linspace(-l / 2 + .2, l / 2 - .2, 13):
            m.block(F, x - .72, x + .72, -1, .25, z - .72, z + .72)
            column(m, F.at([x, .25], z), r, 5.6)
    for z0, z1 in ((-1.25, 0), (-6.8, -5.5)):
        m.block(F, -l / 2, l / 2, 5.85, 7.2, z0, z1)
        m.relief(F, box(-l / 2, 5.85, l / 2, 7.2), z0 - .01, z0, back=True)
    slab(m, street.buffer(-.2), 6.0, up=False)
    upper = dict(bays=11, rows=[dict(y=8.4, high=2.6, wide=1.5, only=[0, 1, 2, 3, 7, 8, 9, 10])], ledges=[(6.6, .5, .5), (13.4, .8, .9)])
    front(m, (0, -16.1), (0, 16.1), upper, 14.6, 7.2)
    front(m, (-6.9, 16.1), (-6.9, -16.1), dict(upper, rows=[dict(y=8.4, high=2.6, wide=1.5)]), 14.6, 7.2)
    m.relief(F, box(-4.4, 8.0, 4.4, 12.6), .02, .12)
    for k, (x, f) in enumerate(((-3.4, "robe"), (-2.0, "king"), (-.6, "robe"), (.8, "saint_woman"), (2.0, "robe"), (3.2, "youth"))):
        figure(m, F, x, 8.3, .16, 3.2 if k != 3 else 3.5, f, luck=k)
    HM.shell(m, [(street, 14.6, [(.35, 14.8), (3.6, 17.2)], lambda *q: None)])
    # the temple front in the court
    G, w = between((-30.35, -9.6), (-30.35, 9.6))
    FR.portico(m, G, -9.0, 9.0, 6, 1.4, 10.6, 3.4, .56, 2.2, 3.6, 1.0)
    for k in range(6):
        m.block(G, -9 - k * .3, 9 + k * .3, -1, 1.4 - k * .24, 0, 4.4 + k * .34)
    H = Frame(arr(-18, 0, 0), arr(1, 0, 0))
    m.block(H, -.8, .8, 0, 2.0, -.8, .8)
    figure(m, H, 0, 2.0, 0, 2.8, "coat_stand", whole=True)
    J, w = between((-73.0, 33.0), (-34.6, -49.4))
    for x in np.arange(-w / 2 + 9, w / 2 - 6, 9.4):
        figure(m, J, x, 14.0, .5, 3.0, "caryatid")
    posts = [F.at([x, 0], z)[:2] for z in (-.62, -6.1) for x in np.linspace(-l / 2 + .2, l / 2 - .2, 13)]
    return body.union(shapely.union_all([Point(p).buffer(.6, quad_segs=1) for p in posts])).union(Polygon(G.at(np.array([[-9, 0], [9, 0], [9, 0], [-9, 0]]), np.array([0, 0, 4.2, 4.2]))[:, :2]))


def cordeliers(m, plans, site):
    """The refectory of the Franciscans (about 1500): a barn of a hall under a tall roof of tiles, where the club of Danton and Marat met."""
    whole = whole_of(plans, .4)
    hall = box(-16.75, -28.0, .05, 28.1)
    rest = whole.difference(hall.buffer(.02))
    rest = shapely.union_all([g for g in shapely.get_parts(rest) if g.area > 25])
    if not rest.is_empty:
        block(m, rest, site, HM.immeuble([4.6, 8.0, 11.4, 14.6], 17.4, pitch=2.9), 17.4, mansard(17.4, 2.6))
    p = [arr(-16.75, -28), arr(.05, -28), arr(.05, 28.1), arr(-16.75, 28.1)]
    for k in range(4):
        a, b = p[k], p[(k + 1) % 4]
        F, l = between(a, b)
        if k % 2:                                                                                          # the long walls: buttresses, windows on two floors
            xs = -l / 2 + (np.arange(14) + .5) * l / 14
            holes = [pointed(1.5, 4.2, x, 5.6) for x in xs] + [box(x - .55, 1.2, x + .55, 3.4) for x in xs[::2]]
            m.relief(F, box(-l / 2, -1.5, l / 2, 11.6).difference(shapely.union_all(holes)), -.7, 0)
            m.relief(F, shapely.union_all(holes).buffer(.04), -.72, -.66, GLASS, sides=False)
            for x in xs:
                tracery(m, F, pointed(1.5, 4.2, x, 5.6), x, 5.6, 1.5, 4.2, -.62)
            for x in -l / 2 + np.arange(15) * l / 14:
                x = np.clip(x, -l / 2 + .4, l / 2 - .4)
                for y0, y1, d in ((-1.5, 4.6, 1.5), (4.6, 9.8, 1.1)):
                    m.block(F, x - .38, x + .38, y0, y1, 0, d)
                q = F.at(np.array([[x - .38, 9.8], [x + .38, 9.8], [x + .38, 11], [x - .38, 11]]), np.array([1.1, 1.1, 0, 0]))
                m.quads([q], [F.n + UP], STONE)
            m.ledge(F, -l / 2, l / 2, 4.2, .2, 0, .14)
            m.ledge(F, -l / 2, l / 2, 11.3, .4, 0, .35)
        else:                                                                                              # the ends: two tall windows under a steep gable
            wins = [pointed(3.0, 8.2, x, 3.6) for x in (-4.0, 4.0)]
            top = Polygon([(-l / 2, -1.5), (l / 2, -1.5), (l / 2, 11.6), (0, 23.6), (-l / 2, 11.6)])
            rose = Point(0, 15.2).buffer(1.1, quad_segs=4)
            m.relief(F, top.difference(shapely.union_all([*wins, rose])), -.7, .12)
            m.relief(F, shapely.union_all([*wins, rose]).buffer(.04), -.72, -.66, GLASS, sides=False)
            for x, q in zip((-4.0, 4.0), wins):
                tracery(m, F, q, x, 3.6, 3.0, 8.2, -.62)
                m.relief(F, q.buffer(.3).difference(q), .12, .3)
            m.relief(F, top.difference(top.buffer(-.45)).intersection(box(-9, 11, 9, 25)), .12, .34)
            for x in (-l / 2 + .6, 0, l / 2 - .6):
                m.block(F, x - .55, x + .55, -1.5, 9.6 if x else 11.6, 0, 1.3)
            m.buds(F.at([0, 24.0], -.2), (.25, .2, .6), STONE)
    FR.gable_roof(m, (-8.35, -27.8), (-8.35, 27.9), 8.4, 11.7, 23.2, BROWN, over=.35)
    turret(m, -17.2, 24.0, 1.5, 0, 15.6, 20.2, corbel=False, slits=[(8, .4, 1.0), (13, .4, 1.0)], facing=180)
    return whole


# --- Mines, Institut d'art -----------------------------------------------------------------------------------------------------------------------

VENDOME = dict(pitch=4.0, rows=[dict(y=.8, high=3.2, wide=1.6, top="arch", fill="fine"), dict(y=5.8, high=4.0, wide=1.6, crown="flat"), dict(y=11.4, high=2.4, wide=1.5)], rough=[(.3, 4.8, .5)], ledges=[(4.9, .4, .3), (10.6, .3, .2), (15.0, .8, .8)], dormers=dict(kind="zinc", y=.6, wide=1.1, high=1.4, z=-.8, every=2, inner=True))


def mines(m, plans, site):
    whole = whole_of({k: g for k, g in plans.items() if not k.endswith("166395")}, .6)               # the other one is an empty terrace
    glazed = box(5.5, -78, 32, -49)
    low = box(-27.5, -25, -17.2, 24.6)
    block(m, whole, site, VENDOME, 15.8, mansard(15.8, 2.6, 1.8, 1.6, 6.5), [(glazed, 11.4, [(.3, 11.6), (9, 13.6)], lambda *q: None), (low, 8.4, FLAT, dict(pitch=3.9, rows=[dict(y=.8, high=4.6, wide=2.0, top="arch", fill="fine", crown="key")], ledges=[(7.2, .6, .5)], rail=1))], court=dict(VENDOME, dormers=()))
    F, l = between((0, -40), (0, 40.2))
    for x in (-7.9, -2.8, 2.8, 7.9):
        LV.pilaster(m, F, x, .9, 5.3, 14.8, .35)
    pediment(m, F, 0, 15.8, 8.6, 3.4, .4, 2.5)
    figure(m, F, -2.4, 16.4, .5, 1.7, "seated_robe", luck=1)
    figure(m, F, 2.4, 16.4, .5, 1.7, "seated_robe", luck=2, flip=True)
    G, w = between((-26.6, 23.0), (-27.2, -17.0))
    q = round_top(3.4, 6.0, 0, 0, 8)
    m.relief(G, q, .02, .1, WOOD, sides=False)
    m.relief(G, q.buffer(.45).difference(q).intersection(box(-4, 0, 4, 8)), 0, .4)
    m.relief(G, Polygon([(-4.4, 8.4), (4.4, 8.4), *[(4.4 * np.cos(t), 8.4 + 2.2 * np.sin(t)) for t in np.linspace(0, np.pi, 9)]]).buffer(0), -.8, .4, back=True)
    chimneys(m, [(-8, v, (1, 0), 2.6) for v in (-34, -12, 12, 34)] + [(20, -46, (0, 1), 2.6), (20, -80, (0, 1), 2.6)], 18, 23)
    return whole


def art(m, plans, site):
    """The institute of 1925 by Bigot: red brick from the kerb to the battlements, tall arches, a band of casts in clay, a wall like a net above."""
    whole = whole_of(plans, .4)
    tall = box(-30, 13.9, 5, 24.6)
    glass = dict(y=5.4, high=5.4, wide=3.4, top="arch", fill="fine", deep=.8, frame=.45, crown=None)
    style = lambda top: dict(pitch=4.95, rows=[dict(y=1.0, high=1.9, wide=2.4, twin=True, frame=.12), glass], ledges=[(3.5, .25, .15), (4.6, .25, .15), (top - 2.6, .3, .2), (top - .3, .3, .25)], order=[(4.9, 11.0, .7, .3, "strip")], finish=BRICK, trim=BRICK, base=0)
    block(m, whole, site, style(14.0), 14.0, [(.9, 14.0), (4.2, 15.6)], [(tall, 18.6, [(.9, 18.6), (4.8, 20.2)], style(18.6))], court=dict(COURT, finish=BRICK, trim=BRICK, rows=COURT["rows"][:3]))
    ring = shapely.geometry.polygon.orient(max(shapely.get_parts(whole), key=lambda g: g.area), 1.0)
    p = np.array(ring.exterior.coords)[:-1]
    for a, b in zip(p, np.roll(p, -1, axis=0)):
        F, l = between(a, b)
        if l < 6 or site.close.contains(Point((a + b) / 2 + F.n[:2] * .55)):
            continue
        for x in np.arange(-l / 2 + .55, l / 2 - .3, 1.1):
            c = F.at([x, 0], 0)[:2]
            top = 18.6 if tall.contains(Point(c - F.n[:2] * .5)) else 14.0
            for h, w in ((.5, .42), (.95, .28), (1.35, .15)):                                              # stepped battlements
                m.block(F, x - w, x + w, top, top + h, -.35, .06, BRICK)
                m.relief(F, box(x - w, top, x + w, top + h), -.36, -.35, BRICK, back=True)
        t = np.arange(-l / 2, l / 2, .8)
        net = shapely.union_all([LineString([(x, 11.7), (x + s * 1.9, 13.4)]).buffer(.07, cap_style="flat") for x in np.arange(-l / 2 - 2, l / 2 + 2, .95) for s in (-1, 1)]).intersection(box(-l / 2 + .1, 11.7, l / 2 - .1, 13.4))
        m.relief(F, net, 0, .1, BRICK)
        m.relief(F, box(-l / 2, 3.75, l / 2, 4.6), 0, .06, LV.CLAY)
        m.buds(F.at(np.column_stack([t + .4, np.full(len(t), 4.18)]), np.full(len(t), .09)), (.22, .07, .3), LV.CLAY)
    return whole


#       place, direction of u, height of its ground, ids of the houses it replaces
PLACES = {
    "cluny": (651862.8, 6861358.7, -106.0, 39.7, ("0000000241936293", "0000000000153217")),
    "droit": (651946.9, 6860962.3, -19.2, 57.4, ("0000000241930689",)),
    "mairie5": (651905.2, 6860840.6, -19.1, 58.9, ("0000000241930864", "0000000241930863", "0000000241929843", "0000000241929852")),
    "bsg": (651993.3, 6860967.8, -108.9, 57.2, ("0000000241930167",)),
    "college": (651986.4, 6861179.1, -21.9, 44.6, ("0000000241936523",)),
    "louislegrand": (651871.2, 6861086.5, 159.7, 49.6, ("0000000253243445",)),
    "henri4": (652075.6, 6860808.2, 166.6, 58.0, ("0000000253243686", "0000000241932697", "0000000353682355")),
    "beauxarts": (651100.2, 6862059.3, -21.9, 33.0, ("0000000241937995",)),
    "anet": (651160.2, 6862108.9, 67.6, 33.2, ("0000000253248233",)),
    "malaquais": (651175.3, 6862183.5, 69.0, 33.6, ("0000000253248240",)),
    "medecine": (651609.8, 6861462.1, -136.8, 34.6, ("0000000241937593",)),
    "cordeliers": (651671.7, 6861353.5, -121.6, 36.6, ("0000000253245366",)),
    "mines": (651492.6, 6860773.8, 162.1, 52.6, ("0000000241930259", "0000000000166395")),
    "art": (651271.5, 6860633.7, 177.1, 49.1, ("0000000241929862",))}


def build(name, homes, survey, part=None):
    return HM.sited(PLACES[name], globals()[name], homes, survey, part)
