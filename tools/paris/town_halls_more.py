"""More town halls for bake.py: those of the 8th and the 17th, of eight towns around the city, and two large houses of the 9th: Drouot and the old seat of the railway to Lyon.

They use the tools of `town_halls.py`. Ground plans from the register, heights from the laser scan, storeys and bays from photos. Local coordinates (m): u points out of the front named in PLACES, v to the left of whoever comes out of it, z up.
"""
import numpy as np
import shapely
from shapely.geometry import Point, Polygon, box

import fronts as FR
import louvre as LV
import mansions as HM
import pedestals as PD
import town_halls as HV
from churches import between, column, pediment, round_top
from churches_more import striped
from fronts import figure, grille, slab, steep, trophy
from louvre import balustrade
from mansions import COURT, FLAT, PLAIN, block, chimneys, hip, mansard, whole_of
from monuments_east import BRICK
from monuments_west import PANE
from notre_dame import DARK, GLASS, IRON, LEAD, STONE, WOOD, Frame
from towers import ALUMINIUM, BROWN, SMOKE
from town_halls import DORMERS, bell, clock, merged

USES = (FR, HM, PD, HV)
CONCRETE = 23
arr = lambda *q: np.array(q, float)


def steps(m, F, half, high, out, n, finish=STONE, x=0.0, flat=1.2):
    """A landing before a door, `flat` deep, and n steps down from it."""
    m.block(F, x - half, x + half, -1.5, high, 0, flat, finish)
    for k in range(n - 1):
        m.block(F, x - half, x + half, -1.5, high * (1 - (k + 1) / n), flat + k * out, flat + (k + 1) * out, finish)


def door(m, F, x, w, y, high, finish=WOOD, trim=STONE):
    """Two leaves with panels in a stone frame, laid on a wall."""
    q = box(x - w / 2, y, x + w / 2, y + high)
    m.relief(F, q.buffer(.28, join_style="mitre").difference(q).intersection(box(x - w, y, x + w, y + high + 1)), .0, .2, trim)
    FR.filling(m, F, q, x, y, w, high, "door", .12, .1)
    m.relief(F, q, .0, .04, finish, sides=False)


# --- In the city -------------------------------------------------------------------------------------------------------------------------------------

def mairie8(m, plans, site):
    """The house of the engineer Cail (1865): a gate on Boulevard Malesherbes, a court with a fountain, and a long wing on Rue de Lisbonne that ends in a round terrace."""
    whole = whole_of(plans, .5)
    kind = dict(pitch=3.5, rows=[dict(y=1.3, high=2.7, wide=1.35), dict(y=6.2, high=3.3, wide=1.35, crown="flat"), dict(y=11.3, high=2.9, wide=1.3, crown="gable"), dict(y=15.8, high=2.1, wide=1.25)], ledges=[(5.0, .4, .3), (10.5, .3, .22), (15.1, .22, .16), (18.9, .8, .75)], rough=[(.4, 4.9, .75)], quoins=.8, dormers=dict(DORMERS, every=1))
    front = dict(kind, pitch=3.7, rows=[dict(y=-1.3, high=3.0, wide=1.6, crown="mask"), dict(y=3.5, high=2.0, wide=1.4), dict(y=7.0, high=3.4, wide=1.5, crown="flat", rail=2, out=.8), dict(y=12.0, high=2.7, wide=1.4), dict(y=16.0, high=2.0, wide=1.3)], ledges=[(6.2, .5, .5), (11.3, .3, .22), (18.9, .8, .75)], rough=[(-2.2, 6.0, .7)])
    yard = dict(COURT, pitch=3.6, rows=[dict(y=1.3, high=2.7, wide=1.3), dict(y=6.2, high=3.0, wide=1.3, rail=1), dict(y=11.3, high=2.8, wide=1.3, rail=1), dict(y=15.8, high=2.0, wide=1.2)], ledges=[(5.0, .3, .2), (18.9, .6, .55)], dormers=dict(DORMERS, every=2))
    end = max(shapely.get_parts(whole.intersection(box(-20, -30, 5, -24.3))), key=lambda g: g.area)
    mid = arr(-49.0, 38.4)
    block(m, whole, site, lambda p, n, l: front if n[0] < -.3 and p[0] < -36 and l > 5 else kind if n[0] > .7 or n[1] < -.7 and p[1] < -20 else yard, 19.6, mansard(19.6, 3.9, 1.5, 1.4, 5),
          [(end, 8.6, FLAT, dict(PLAIN, ledges=[(3.9, .25, .2), (8.0, .5, .45)]))], court=yard, low=-4.5)
    q = np.array(shapely.geometry.polygon.orient(end, 1.0).exterior.coords)
    for a, b in zip(q[:-1], q[1:]):
        if min(a[1], b[1]) < -24.6 and np.hypot(*(b - a)) > .6:
            F, l = between(a, b)
            balustrade(m, F, -l / 2, l / 2, 8.6, .9, .1, 2.0)
    F = Frame((*mid, 0), (-.569, .822, 0))
    q = round_top(3.0, 5.4, 0, -2.6, 8)
    m.relief(F, box(-2.6, -4.0, 2.6, 5.9).difference(q.union(box(-1.5, -4.1, 1.5, -2.5))), .0, .3)
    m.relief(F, q.buffer(.3).difference(q).intersection(box(-3, -2.6, 3, 9)), .3, .42)
    m.relief(F, q, .02, .1, WOOD)
    FR.flat_quads(m, F, [(-.04, -2.6, .04, 2.6), (-1.5, .9, 1.5, 1.05)], .12, DARK)
    for e in (-1, 1):
        figure(m, F, e * .95, 3.05, .5, 1.6, "putto", luck=e > 0, turn=e * 20)
        m.relief(F, box(e * .75 - .52, -2.3, e * .75 + .52, .7), .1, .16, WOOD)
    m.buds(F.at([[0, 3.6], [0, 4.6]], .4), arr((.6, .3, .85), (.4, .25, .3)))
    FR.letters(m, F, "LIBERTE EGALITE FRATERNITE", 0, 6.02, .3, .52)
    chimneys(m, [(-5.3, v, (0, 1), 2.4) for v in (-23, -9, 6, 20)] + [(-39.0, 38.0, (.8, -.55), 2.4), (-52, 26, (.8, -.55), 2.4)], 21, 27.6)
    return whole


def mairie17(m, plans, site):
    """The slab of 1973 on Rue des Batignolles: a floor of glass, then storeys behind fins and grilles of aluminium. The town hall of 1849 stood here."""
    whole = whole_of(plans, .5)
    tower = whole.intersection(box(-40, -60, -19.9, 60))
    kind = dict(pitch=2.5, rows=[dict(y=.5, high=2.9, wide=2.2, fill="iron", frame=0, deep=.5), *(dict(y=y, high=1.75, wide=2.1, fill="iron", frame=0, sill=False, deep=.4) for y in (5.6, 8.7, 11.8, 14.9))], ledges=[(3.9, 1.1, .35), *((y, .16, .85) for y in (5.35, 8.45, 11.55, 14.65)), (17.6, .7, .3)], order=[(5.0, 17.6, .22, .95, "strip")], finish=ALUMINIUM, trim=ALUMINIUM)
    low = dict(pitch=2.6, rows=[dict(y=.8, high=2.4, wide=2.1, fill="iron", frame=0), dict(y=4.8, high=2.0, wide=2.1, fill="iron", frame=0), dict(y=8.2, high=1.8, wide=2.1, fill="iron", frame=0)], ledges=[(4.1, .3, .1), (7.6, .3, .1), (11.0, .4, .15)], finish=CONCRETE, trim=CONCRETE)
    block(m, tower, site, lambda p, n, l: kind if l > 20 else dict(PLAIN, finish=CONCRETE, trim=CONCRETE), 18.3, FLAT)
    top = tower.buffer(-2.4, join_style="mitre")
    HM.shell(m, [(top, 21.2, FLAT, lambda a, b, over, high, n: FR.front(m, a, b, dict(pitch=2.5, rows=[dict(y=18.8, high=1.6, wide=2.1, fill="iron", frame=0)], ledges=[(20.8, .4, .5)], finish=ALUMINIUM, trim=ALUMINIUM), high, 18.2))])
    slab(m, tower, 18.3, LEAD)
    rest = shapely.union_all([g for g in shapely.get_parts(whole.difference(tower.buffer(.02))) if g.area > 20])
    block(m, rest, site, low, 11.5, FLAT, court=None)
    F, l = between((-35.4, 30.0), (-35.4, -47.3))
    m.block(F, -6, 6, 3.6, 4.1, 0, 3.6, CONCRETE)
    for x in (-5.2, 5.2):
        m.block(F, x - .22, x + .22, -1, 3.6, 2.9, 3.3, CONCRETE)
    FR.letters(m, F, "MAIRIE DU XVII ARRONDISSEMENT", 0, 4.25, .5, 1.0, finish=DARK)
    m.block(Frame((-28, 5, 0), (0, -1, 0)), -4, 4, 21, 23.4, -7, 7, ALUMINIUM)
    m.block(Frame((-28, -28, 0), (0, -1, 0)), -3, 3, 21, 23.0, -4, 4, ALUMINIUM)
    return whole


def drouot(m, plans, site):
    """The auction house of 1980: a Parisian block turned into metal, with bays that lean out of the wall and a roof bent over the last storey."""
    whole = whole_of(plans, .6)
    yard = Point(-33.3, -1.4).buffer(10.6, 6)
    high, low = whole.intersection(box(-70, -17.0, 5, 40)), whole.intersection(box(-70, -60, 5, -17.0))
    kind = dict(pitch=4.1, rows=[dict(y=.5, high=3.7, wide=3.3, fill="shop", frame=.12, sill=False), dict(y=5.6, high=2.2, wide=1.5, frame=.12), dict(y=8.9, high=2.2, wide=1.5, frame=.12), dict(y=12.2, high=2.2, wide=1.5, frame=.12), dict(y=15.4, high=2.0, wide=1.5, frame=.12)], ledges=[(4.6, .6, .5), (8.2, .2, .15), (11.5, .2, .15), (14.8, .2, .15), (17.9, .6, .6)], finish=ALUMINIUM, trim=ALUMINIUM)
    back = dict(pitch=3.4, rows=[dict(y=y, high=1.9, wide=2.4, fill="iron", frame=0) for y in (.9, 4.4, 7.9, 11.2, 14.8, 18.0)], finish=ALUMINIUM, trim=ALUMINIUM)
    street = []

    def pick(p, n, l):
        if l > 9 and yard.distance(Point(p)) > 4:
            street.append((p, n, l))
            return kind
        return back
    main = high.difference(yard)
    block(m, main, site, pick, 18.6, [(.35, 18.8), (1.3, 21.8), (4.0, 22.6)], court=back)
    slab(m, yard.intersection(high), 11.2, LEAD)
    HM.shell(m, [(Point(-33.3, -1.4).buffer(4.2, 6), 13.2, [(.2, 13.3), (3.6, 14.6)], lambda a, b, over, top, n: FR.front(m, a, b, dict(rows=[], finish=PANE), top, 11.0))])
    block(m, low, site, lambda p, n, l: dict(back, rows=back["rows"][:4]) if abs(n[1]) > .5 else dict(kind, rows=kind["rows"][:4], ledges=kind["ledges"][:3]), 14.0, FLAT, court=back)
    for p, n, l in street:                                                                                   # bays with cut corners in every second axis
        F = Frame((*p, 0), (*n, 0))
        k = max(int(round(l / 4.1)), 1)
        for i in range(0, k, 2):
            x = -l / 2 + (i + .5) * l / k
            for y in (5.2, 8.5, 11.8):
                a = [(x - 1.55, 0), (x - .95, .85), (x + .95, .85), (x + 1.55, 0)]
                for (p0, z0), (p1, z1) in zip(a[:-1], a[1:]):
                    for y0, y1, f in ((y, y + .45, ALUMINIUM), (y + .45, y + 2.6, GLASS), (y + 2.6, y + 3.0, ALUMINIUM)):
                        q = np.stack([F.at([p0, y0], z0), F.at([p1, y0], z1), F.at([p1, y1], z1), F.at([p0, y1], z0)])
                        t = np.cross(q[1] - q[0], q[3] - q[0])
                        m.quads(q[None], (t / np.linalg.norm(t))[None], f)
                for y0, s in ((y, -1), (y + 3.0, 1)):
                    q = np.stack([F.at([c, y0], z) for c, z in a])
                    m.quads((q if s < 0 else q[::-1])[None], arr(0, 0, s)[None], ALUMINIUM)
    p, n, l = max((s for s in street if s[1][0] < -.7), key=lambda s: s[2])
    F = Frame((*p, 0), (*n, 0))
    m.block(F, -7, 7, 4.5, 5.0, 0, 2.6, ALUMINIUM)
    m.relief(F, box(-6.8, 4.98, 6.8, 5.02), 2.6, 2.64, DARK)
    FR.letters(m, F, "DROUOT", 0, 5.1, 1.0, 2.2, finish=DARK)
    return whole


def lyon_railway(m, plans, site):
    """88 Rue Saint-Lazare: the seat of the railway from Paris to Lyon and the Mediterranean, then of the whole SNCF. A gate with a clock, two low houses, and the front at the end of the court."""
    whole = whole_of(plans, .5)
    kind = dict(pitch=3.7, rows=[dict(y=.9, high=3.4, wide=1.6, crown="flat"), dict(y=5.8, high=1.4, wide=1.2), dict(y=8.6, high=2.5, wide=1.3, rail=1), dict(y=12.6, high=2.3, wide=1.25, rail=1)], ledges=[(5.0, .4, .35), (7.7, .3, .22), (15.6, .8, .8)], rough=[(.3, 4.9, .75)], quoins=.8, dormers=dict(DORMERS, every=1))
    street = dict(pitch=3.4, rows=[dict(y=.3, high=3.4, wide=2.2, fill="shop", frame=0), dict(y=5.0, high=2.6, wide=1.3, crown="flat", rail=2, out=.8), dict(y=8.7, high=2.4, wide=1.3, rail=1), dict(y=12.2, high=2.2, wide=1.3, rail=1), dict(y=15.4, high=2.0, wide=1.2)], ledges=[(4.4, .4, .35), (8.0, .25, .18), (11.6, .2, .15), (17.8, .7, .7)], quoins=.7, dormers=dict(DORMERS, every=1))
    low = dict(pitch=3.3, rows=[dict(y=.3, high=2.9, wide=1.7, top="seg", fill="fine"), dict(y=4.7, high=2.0, wide=1.2)], ledges=[(3.9, .22, .16), (7.4, .45, .4)])
    houses = [(q.buffer(.02), 8.0, hip(8.0, 9.6, 6), low) for k, q in plans.items() if k[-6:] in ("201555", "201556")]
    fronts = [(whole.intersection(box(-13.6, a, 1, b)), 18.6, mansard(18.6, 3.8, 1.5, 1.8, 6), lambda p, n, l: street if n[0] > .6 else low if n[0] < -.6 else dict(street, rows=street["rows"][1:])) for a, b in ((-40, -5.4), (5.4, 40))]
    block(m, whole, site, kind, 16.5, mansard(16.5, 4.0, 1.5, 1.8, 6), [*houses, *fronts], court=kind)
    # the front at the end of the court
    line = [(a, b) for g in shapely.get_parts(whole) for q in [np.array(shapely.geometry.polygon.orient(g, 1.0).exterior.coords)] for a, b in zip(q[:-1], q[1:]) if min(a[1], b[1]) < 0 < max(a[1], b[1]) and a[0] > -58 and b[1] > a[1]]
    if line:
        a, b = line[0]
        F, l = between(a, b)
        x0 = -(a[1] + b[1]) / 2
        F = F.moved(z=.0)
        m.relief(F, box(x0 - 7.6, .0, x0 + 7.6, 7.6).difference(shapely.union_all([box(x0 + x - 1.25, .7, x0 + x + 1.25, 5.1) for x in (-3.9, 0, 3.9)])), -.1, .35)
        for x in (-3.9, 0, 3.9):
            m.relief(F, box(x0 + x - 1.25, .7, x0 + x + 1.25, 5.1), .02, .08, DARK, sides=False)
            FR.flat_quads(m, F, [(x0 + x - .04, .7, x0 + x + .04, 5.1), (x0 + x - 1.25, 3.2, x0 + x + 1.25, 3.3)], .12, IRON)
            m.buds(F.at([[x0 + x - .5, 5.4], [x0 + x + .5, 5.4]], .4), (.5, .16, .2))
        for x in (-5.9, -1.95, 1.95, 5.9):
            PD.lion_head(m, F.moved(z=.42), x0 + x, 5.6, .6, STONE)
            m.buds(F.at([x0 + x, 7.9], .3), (.34, .2, .5))
        m.ledge(F, x0 - 7.8, x0 + 7.8, 6.6, .35, .35, .4)
        steps(m, F, 7.0, .7, .36, 4, x=x0)
    # the gate
    G = Frame((.0, .0, 0), (1, 0, 0))
    hole = box(-1.75, -1.5, 1.75, 5.3)
    m.relief(G, box(-3.1, -1.5, 3.1, 7.6).difference(hole), -1.3, 0, back=True)
    for e in (-1, 1):
        m.block(G, e * 2.45 - .55, e * 2.45 + .55, -1.5, .9, 0, .95)
        column(m, G.at([e * 2.45, .9], .45), .36, 5.1)
        for h0, h1 in ((3.1, 5.6),):
            wing = box(*sorted((e * h0, e * h1))[:1], -1.5, sorted((e * h0, e * h1))[1], 4.3)
            hatch = box(e * 4.35 - .6, -1.5, e * 4.35 + .6, 2.2)
            m.relief(G, wing.difference(hatch), -1.0, -.35, back=True)
            m.relief(G, hatch, -.8, -.7, WOOD, back=True, sides=False)
            m.ledge(G, *sorted((e * h0, e * h1)), 4.3, .3, -.35, .25)
            m.ledge(G, e * 4.35 - .85, e * 4.35 + .85, 2.35, .2, -.35, .25)
            m.buds(G.at([[e * 4.35 - .5, 3.4], [e * 4.35, 3.5], [e * 4.35 + .5, 3.4]], -.3), (.42, .16, .36))
    m.block(G, -3.2, 3.2, 6.0, 7.5, -1.35, .75)
    m.ledge(G, -3.3, 3.3, 7.5, .5, .75, .5)
    FR.letters(m, G, "COMPAGNIE DES CHEMINS DE FER", 0, 6.95, .2, .77, finish=DARK)
    FR.letters(m, G, "DE PARIS A LYON ET A LA MEDITERRANEE", 0, 6.55, .16, .77, finish=DARK)
    m.buds(G.at([[-.9, 5.55], [0, 5.6], [.9, 5.55]], .2), (.62, .22, .22))
    slab(m, box(-1.35, -3.2, .75, 3.2), 8.0, LEAD)
    crown = Polygon([(-2.9, 8.0), (2.9, 8.0), (1.6, 8.9), (1.25, 10.7), (-1.25, 10.7), (-1.6, 8.9)])
    m.relief(G, crown, -.7, .1, back=True)
    FR.dial(m, G, 0, 9.6, .72, .12)
    m.ledge(G, -1.5, 1.5, 10.7, .35, .1, .35)
    m.relief(G, FR.segment(2.6, .9, .9, 0, 11.05), -.5, .15, back=True)
    m.buds(G.at([0, 11.5], .25), (.35, .25, .42))
    for e in (-1, 1):
        figure(m, G, e * 2.0, 8.35, .1, 1.5, "seated_nude" if e > 0 else "putto", turn=e * 40)
    for e in (-1, 1):
        grille(m, G, *sorted((e * .06, e * 1.7)), .0, 4.9, -.7, .15, gold=False)
    return whole.union(box(-1.3, -5.6, .9, 5.6))


# --- Around the city ----------------------------------------------------------------------------------------------------------------------------------

def mairie_vanves(m, plans, site):
    """Vanves (1898): a front with a clock on the street, and a lower one with a pavilion and a flight of steps on its garden."""
    whole = whole_of(plans, .5)
    kind = dict(pitch=5.28, rows=[dict(y=3.2, high=2.5, wide=1.5, only=[0, 1, 3, 4]), dict(y=8.2, high=3.6, wide=1.9, fill="cross", frame=.24)], ledges=[(1.7, .25, .16), (7.1, .45, .35), (12.9, .25, .2), (14.5, .7, .75)], rough=[(2.1, 7.0, .8)], base=1.8, dormers=dict(kind="zinc", y=.7, wide=.8, high=1.0, z=-.7, only=[0, 1, 3, 4]))
    side = dict(kind, pitch=3.6, rows=[dict(y=3.2, high=2.5, wide=1.4), dict(y=8.2, high=3.3, wide=1.5)], dormers=None)
    yard = dict(pitch=5.0, rows=[dict(y=2.4, high=2.7, wide=1.5, crown="key"), dict(y=7.0, high=2.6, wide=1.5, crown="gable")], ledges=[(1.7, .25, .16), (6.2, .4, .3), (11.4, .7, .7)], rough=[(2.0, 11.2, .62)], quoins=.9, dormers=dict(DORMERS, wide=1.3, high=1.8, every=1))
    mid = dict(yard, bays=3, rows=[dict(y=2.4, high=2.8, wide=1.6, crown="key", only=[0, 2]), dict(y=7.0, high=2.9, wide=1.6, crown="gable", only=[0, 2])], ledges=[(1.7, .25, .16), (6.2, .4, .3), (12.4, .8, .8)], dormers=None)
    street = whole.intersection(box(-9.2, -20, 2, 20))
    pav = box(-16.8, -6.3, -9.2, 6.1)
    porch = whole.intersection(box(-30, -9, -16.8, 9))
    low = whole.difference(shapely.union_all([street, pav, porch]).buffer(.02))
    block(m, street, site, lambda p, n, l: kind if n[0] > .8 else side if abs(n[1]) > .8 else None, 15.3, [(.35, 15.55), (1.5, 17.9), (4.4, 18.3)])
    block(m, low, site, yard, 12.2, [(.35, 12.4), (1.5, 15.0), (4.4, 15.3)])
    block(m, pav, site, lambda p, n, l: mid if n[0] < -.8 else dict(PLAIN, ledges=[(12.4, .8, .8)]), 13.2, [(.35, 13.4), (1.4, 16.0), (4.4, 16.3)])
    F, l = between((0, -13.1), (0, 13.1))
    clock(m, F, 0, 15.3, 2.9, 2.6, .2, "round", 2.0, .85)
    FR.letters(m, F, "MAIRIE", 0, 13.45, .8, .02)
    for e in (-1, 1):
        for y in (13.75,):
            for x in np.arange(3.2, 12.8, .62):
                m.block(F, e * x - .12, e * x + .12, 13.7, 14.5, 0, .5)
    m.block(F, -7.6, 7.6, 7.5, 7.75, 0, 1.15)
    balustrade(m, F, -7.6, 7.6, 7.75, .9, 1.12, 2.4)
    for x in (-7.3, -3.4, 3.4, 7.3):
        m.relief(F, Polygon([(x - .22, 6.3), (x + .22, 6.3), (x + .22, 7.5), (x - .22, 7.5)]), 0, .85)
    m.buds(F.at([0, 12.2], .15), (.75, .25, .4))
    door(m, F, 0, 2.0, 1.55, 4.3)
    steps(m, F, 3.4, 1.55, .36, 8, flat=1.0)
    G, l = between((-16.9, 6.1), (-16.9, -6.3))
    door(m, G, 0, 1.9, 1.9, 3.7)
    m.block(G, -2.6, 2.6, 6.2, 6.45, 0, 1.5)
    balustrade(m, G, -2.6, 2.6, 6.45, .9, 1.45, 2.4)
    FR.filling(m, G, box(-1.1, 7.0, 1.1, 10.6), 0, 7.0, 2.2, 3.6, "cross", .2, .15)
    for e in (-1, 1):
        LV.pilaster(m, G, e * 1.7, .6, 6.5, 12.4, .35)
    FR.dormer(m, G, 0, 13.3, 1.5, 2.0, "stone", .1)
    H = Frame((0, 0, 0), (-1, 0, 0))
    m.block(H, -2.4, 2.2, -1.5, 1.85, 16.9, 18.4)
    for k in range(6):
        m.block(H, -2.4, 2.2, -1.5, 1.6 - .27 * k, 18.4 + .38 * k, 18.8 + .38 * k)
    for e in (-2.5, 2.3):
        m.block(H, e - .2, e + .2, -1.5, 2.6, 16.9, 18.6)
        m.block(H, e - .2, e + .2, -1.5, 1.2, 18.6, 20.8)
    chimneys(m, [(-8.6, -11.6, (1, 0), 1.8), (-8.6, 11.6, (1, 0), 1.8)], 15, 19.6)
    return whole.union(box(0, -3.4, 3.6, 3.4))


def mairie_malakoff(m, plans, site):
    """Malakoff (1967): a box of brown glass that hangs over a floor of brick, on the square with the theatre."""
    whole = whole_of(plans, .6)
    foot = whole.buffer(-1.5, join_style="mitre")
    ground = dict(pitch=5.2, rows=[dict(y=1.7, high=1.4, wide=4.4, fill="iron", frame=0, sill=False)], finish=CONCRETE, trim=CONCRETE)
    HM.shell(m, [(foot, 3.5, None, lambda a, b, over, top, n: FR.front(m, a, b, ground, top, -1.5))])
    PD.lid(m, whole.difference(foot), 3.45, CONCRETE, up=False)
    kind = dict(pitch=1.5, rows=[dict(y=3.95, high=2.5, wide=1.34, fill="open", frame=0, sill=False, deep=.1), dict(y=6.95, high=2.5, wide=1.34, fill="open", frame=0, sill=False, deep=.1)], finish=BROWN, trim=BROWN, ledges=[(3.45, .25, .08), (9.75, .4, .1)])

    def glass(a, b, over, top, n):
        F, l, xs = FR.front(m, a, b, kind, top, 3.45)
        rng = np.random.default_rng(int(abs(a[0] * 7 + a[1] * 13)))
        w = l / max(len(xs), 1)
        for x in xs:
            for y in (3.95, 6.95):
                m.relief(F, box(x - w / 2, y, x + w / 2, y + 2.5), -.2, -.12, (GLASS, DARK, GLASS, SMOKE)[rng.integers(4)], sides=False)
        for x in np.linspace(-l / 2, l / 2, len(xs) + 1):
            m.block(F, x - .04, x + .04, 3.5, 10.0, 0, .14, IRON)
    HM.shell(m, [(whole, 10.1, FLAT, glass)])
    F, l = between((0, -18.1), (0, 13.0))
    for x in np.arange(-l / 2 + 1, l / 2, 4.9):
        m.block(F, x - .18, x + .18, -1.5, 3.5, -1.0, -.6, CONCRETE)
    m.block(F, -10.6, -2.6, 3.5, 6.7, .0, .55, BRICK)
    FR.dial(m, F, -8.6, 5.2, .8, .57, finish=DARK)
    m.block(F, -2.4, 4.8, 3.3, 5.1, .0, 1.5, BROWN)
    FR.letters(m, F, "HOTEL DE VILLE", 1.2, 4.2, .55, 1.52)
    FR.letters(m, F, "DE MALAKOFF", .1, 3.6, .32, 1.52)
    m.block(F, -3.4, -2.6, -1.5, 3.4, -1.4, .3, BRICK)
    m.block(F, 4.8, 5.8, -1.5, 3.4, -1.4, .3, BRICK)
    m.relief(F.moved(z=-1.4), box(-2.4, 0, 4.6, 3.0), .02, .1, DARK, sides=False)
    slab(m, box(-8.5, -7.6, -1, 1.6).intersection(whole), 10.2, LEAD)
    for shape, h in ((box(-14, -10, -6.4, -3), 12.6), (box(-24, -1.5, -14.5, 5.2), 12.0)):
        HM.shell(m, [(shape, h, FLAT, lambda a, b, over, top, n: FR.front(m, a, b, dict(PLAIN, finish=CONCRETE), top, 10.0))])
    return whole


def mairie_gentilly(m, plans, site):
    """Gentilly (1846): a square house of two storeys at the head of a double flight of steps, with a clock and a bell; offices behind it."""
    whole = whole_of(plans, .5)
    house = whole.intersection(box(-15.8, -6.3, 1, 6.2))
    wing = whole.intersection(box(-40, -20, -17.8, 20))
    kind = dict(bays=3, rows=[dict(y=.25, high=2.9, wide=1.35, top="arch", fill="fine", crown="key", only=[0, 2]), dict(y=5.2, high=2.3, wide=1.2, top="arch", fill="fine", crown="key")], ledges=[(4.3, .35, .25), (8.9, .6, .6)], rough=[(.3, 4.2, .52)], quoins=.8)
    side = dict(kind, bays=4, rows=[dict(r, only=[0, 1, 2, 3]) for r in kind["rows"]])
    back = dict(pitch=3.4, rows=[dict(y=1.0, high=2.0, wide=1.3), dict(y=4.6, high=2.0, wide=1.3), dict(y=7.7, high=1.8, wide=1.3)], ledges=[(3.9, .22, .16), (10.2, .5, .5)])
    block(m, whole, site, back, 7.4, FLAT, [(house, 9.5, [(.35, 9.75), (2.6, 12.9), (5.6, 13.7)], lambda p, n, l: kind if n[0] > .8 else side if abs(n[1]) > .8 else PLAIN), (wing, 10.7, hip(10.7, 13.0, 8), back)], court=None)
    F, l = between((-.3, -6.2), (-.3, 6.0))
    m.relief(F, round_top(1.5, 3.3, 0, .1, 7), .02, .1, WOOD)
    q = round_top(1.5, 3.3, 0, .1, 7)
    m.relief(F, q.buffer(.26).difference(q).intersection(box(-3, .1, 3, 9)), .0, .2)
    m.block(F, -1.2, 1.2, 9.3, 12.7, -2.4, .12)
    m.ledge(F, -1.3, 1.3, 9.8, .2, .12, .15)
    m.ledge(F, -1.35, 1.35, 12.5, .3, .12, .28)
    FR.dial(m, F, 0, 11.2, .72, .14)
    slab(m, box(-2.4, -1.5, .1, 1.5), 12.8, LEAD)
    bell(m, -1.45, 0, 12.8, .95, 4.8, LEAD, 4)
    chimneys(m, [(-7.8, -5.2, (1, 0), 1.6), (-7.8, 5.2, (1, 0), 1.6)], 10, 14.2)
    steps(m, F, 4.6, .12, .4, 2, flat=2.0)
    return whole


def mairie_kremlin(m, plans, site):
    """Le Kremlin-Bicêtre (1902): three gates, tall windows between columns, and a steep roof with a clock and a lantern."""
    whole = whole_of(plans, .5)
    head = whole.intersection(box(-12.6, -9.2, 1, 9.2))
    kind = dict(pitch=3.8, rows=[dict(y=1.5, high=2.2, wide=1.3), dict(y=4.7, high=2.1, wide=1.3), dict(y=9.0, high=3.3, wide=1.4, crown="round", rail=1)], ledges=[(1.0, .2, .14), (7.6, .5, .4), (13.0, .25, .2), (14.4, .7, .75)], rough=[(.3, 7.4, .75)], quoins=1.0, dormers=dict(DORMERS, wide=1.5, high=2.2, every=2))
    ends = dict(kind, bays=1, dormers=dict(DORMERS, wide=1.6, high=2.4, every=1, inner=False))
    mid = dict(bays=3, rows=[dict(y=.7, high=5.6, wide=2.8, top="arch", fill="gate", crown="mask"), dict(y=9.0, high=5.2, wide=2.5, fill="cross", crown="flat")], ledges=[(7.6, .6, .6), (14.9, .4, .3), (16.5, .9, .95)], rough=[(.3, 7.4, .75)], order=[(8.4, 14.8, .75, .35, "two")])
    block(m, whole, site, lambda p, n, l: ends if n[0] > .8 and l < 9 else kind, 15.2, [(.35, 15.45), (2.0, 20.2), (7, 21.2)], [(head, 17.4, None, lambda p, n, l: mid if n[0] > .8 else dict(PLAIN, ledges=mid["ledges"]))], court=None)
    steep(m, box(-12.4, -9.0, -.2, 9.0), 17.4, 26.8, 4.4, .9)
    F, l = between((-.1, -9.0), (-.1, 9.1))
    clock(m, F, 0, 17.4, 3.4, 3.2, .1, "round", 2.6, 1.05)
    FR.letters(m, F, "MAIRIE", 0, 15.5, .7, .02)
    for x in (-5.0, 5.0):
        FR.dormer(m, F, x, 17.7, 1.6, 2.4, "stone", -.2)
        FR.dormer(m, F, x * .6, 21.4, 1.0, 1.2, "eye", -2.4)
        balustrade(m, F, *sorted((x * .4, x * 1.75)), 17.4, .8, .25, 2.0)
    for x in (-6, 0, 6):
        m.block(F, x - 1.9, x + 1.9, 8.1, 8.3, 0, .95)
        balustrade(m, F, x - 1.9, x + 1.9, 8.3, .85, .92, 1.9)
    for x in (-8.2, 8.2):
        m.buds(F.at([[x, 13.6], [x, 14.3]], .3), arr((.5, .35, .7), (.3, .3, .3)))
    bell(m, -6.3, 0, 26.8, 1.35, 7.2, LEAD, 8, 1.0)
    chimneys(m, [(-6.3, -8.2, (1, 0), 2.0), (-6.3, 8.2, (1, 0), 2.0), (-16, -14.6, (1, 0), 1.8), (-16, 14.6, (1, 0), 1.8)], 17, 23.4)
    steps(m, F, 8.6, .65, .38, 4, flat=1.2)
    return whole.union(box(0, -8.6, 2.4, 8.6))


def mairie_saintmande(m, plans, site):
    """Saint-Mandé (1930): a long front of pale stone with three tall doors under reliefs. The glass storey, its arch and the spire were put on later: in 1984 the roof was flat."""
    whole = merged(whole_of(plans, .7), box(-4, -8.6, .3, 8.6))
    kind = dict(pitch=3.4, rows=[dict(y=1.1, high=2.0, wide=1.9, frame=0), dict(y=5.2, high=3.3, wide=1.6, fill="cross", frame=.12, rail=1, out=.2), dict(y=10.6, high=.9, wide=.75, frame=0, twin=True, sill=False)], ledges=[(4.0, .18, .1), (10.0, .16, .1), (12.4, .5, .7)])
    mid = dict(bays=3, rows=[dict(y=5.6, high=3.4, wide=1.9, fill="cross", frame=.16)], ledges=[(13.6, .6, .9)])
    head = whole.intersection(box(-9, -8.7, 1, 8.7))
    block(m, whole, site, kind, 12.9, FLAT, [(head, 14.4, FLAT, lambda p, n, l: mid if n[0] > .8 else PLAIN)], court=None)
    F, l = between((.3, -8.6), (.3, 8.6))
    for x in (-5.73, 0, 5.73):
        m.relief(F, box(x - 1.35, .45, x + 1.35, 4.2), .02, .08, DARK, sides=False)
        FR.flat_quads(m, F, [(x + k * .45 - .03, .45, x + k * .45 + .03, 4.2) for k in range(-3, 4)] + [(x - 1.35, 3.2, x + 1.35, 3.28)], .11, IRON)
        for e in (-1, 1):
            m.block(F, x + e * 1.95 - .55, x + e * 1.95 + .55, -1.5, 13.0, 0, .32)
        m.block(F, x - 1.4, x + 1.4, 4.9, 5.1, 0, 1.0)
        balustrade(m, F, x - 1.4, x + 1.4, 5.1, .85, .95, 2.8)
        figure(m, F, x, 10.0, .06, 1.9, "maid_armour" if x == 0 else "gown_raise", flip=x > 0, flat=.45)
    FR.letters(m, F, "HOTEL DE VILLE", 0, 12.75, .5, .34)
    steps(m, F, 8.0, .42, .4, 3, flat=1.4)
    return whole.union(box(0, -8.0, 2.4, 8.0))


def mairie_charenton(m, plans, site):
    """Charenton: the pavilion of Antoine de Navarre (about 1612), brick between chains of stone, with a tall roof over its corner and a lower wing."""
    whole = whole_of(plans, .6)
    tall = whole.intersection(box(-20, -16, 2, -3.9))
    chain = dict(finish=BRICK, quoins=1.0, chains=.5, base=1.0)
    kind = dict(chain, pitch=3.7, rows=[dict(y=1.1, high=2.3, wide=1.3, fill="cross", frame=.1), dict(y=5.2, high=2.6, wide=1.45, fill="cross", frame=.1), dict(y=9.2, high=2.4, wide=1.4, fill="cross", frame=.1)], ledges=[(4.5, .3, .22), (8.5, .25, .18), (12.3, .6, .6)])
    street = dict(kind, bays=3, rows=[dict(y=.9, high=2.9, wide=2.3, top="arch", fill="iron", crown="key"), *kind["rows"][1:]])
    low = dict(chain, pitch=3.7, rows=[dict(y=.9, high=2.4, wide=2.2, top="seg", fill="iron", crown="key"), dict(y=5.2, high=2.6, wide=1.5, fill="cross", frame=.1)], ledges=[(4.4, .3, .22), (9.0, .55, .55)], dormers=[dict(kind="stone", y=.4, wide=1.5, high=1.9, z=-.3, every=2), dict(kind="eye", y=.7, wide=.9, high=1.2, z=-.4, start=1, every=2)])
    block(m, whole, site, low, 9.5, [(.35, 9.75), (1.7, 13.0), (5.5, 13.9)], [(tall, 12.9, None, lambda p, n, l: street if n[1] < -.8 else kind)], court=None)
    shape = tall.envelope
    steep(m, shape, 12.9, 21.2, 5.0, 0)
    b = shape.bounds
    for a, c in ((-1, 0), (1, 0)):
        m.lathe(((b[0] + b[2]) / 2 + a * 2.0, (b[1] + b[3]) / 2, 21.0), [(.2, 0), (.28, .4), (.08, .8), (.14, 1.2), (.02, 2.2)], 6, LEAD)
    F, l = between((b[0], b[1]), (b[2], b[1]))
    clock(m, F, 0, 12.9, 2.0, 1.9, .1, "gable", 1.8, .68)
    m.relief(F, box(-1.25, 11.55, 1.25, 12.25), .04, .1)
    FR.letters(m, F, "REPUBLIQUE FRANCAISE", 0, 11.98, .16, .1, finish=DARK)
    FR.letters(m, F, "MAIRIE DE CHARENTON", 0, 11.66, .2, .1, finish=DARK)
    for x in (-4.4, 4.4):
        FR.dormer(m, F, x, 13.1, 1.5, 1.9, "stone", -.2)
    for v0, n in ((b[2], 1), (b[0], -1)):
        G = Frame((v0, (b[1] + b[3]) / 2, 0), (n, 0, 0))
        FR.dormer(m, G, 0, 13.1, 1.5, 1.9, "stone", -.2)
        for x in (-3.4, 3.4):
            FR.dormer(m, G, x, 13.6, .9, 1.2, "eye", -.6)
    FR.chimney(m, (b[0] + b[2]) / 2 - .5, b[3] - 1.6, (1, 0), 2.6, 15, 21.6, finish=BRICK)
    H, l = between((-.2, -3.9), (-.2, 14.6))
    q = round_top(1.7, 3.0, -l / 2 + 1.9, .1, 7)
    m.relief(H, box(-l / 2 + .1, .0, -l / 2 + 3.7, 4.4).difference(q), .0, .22)
    m.relief(H, q, .02, .08, DARK, sides=False)
    m.block(H, -l / 2 + .5, -l / 2 + 3.3, 4.6, 4.8, 0, .95)
    balustrade(m, H, -l / 2 + .5, -l / 2 + 3.3, 4.8, .85, .9, 1.4)
    return whole


def mairie_bagnolet(m, plans, site):
    """Bagnolet (1881): a cube of stone striped with brick under a steep roof, alone on its square."""
    whole = whole_of(plans, .5)
    kind = dict(bays=5, rows=[dict(y=1.2, high=2.9, wide=1.3, crown="key", only=[0, 1, 3, 4]), dict(y=6.3, high=3.3, wide=1.3, crown="gable", rail=1)], ledges=[(5.2, .4, .3), (11.6, .25, .2), (12.6, .65, .65)], base=1.0, dormers=dict(DORMERS, wide=1.1, high=1.7, only=[0, 1, 3, 4]))
    side = dict(kind, bays=4, rows=[dict(r, only=[0, 1, 2, 3]) for r in kind["rows"]], dormers=dict(DORMERS, wide=1.1, high=1.7, every=1))
    block(m, whole, site, lambda p, n, l: kind if abs(n[0]) > .8 else side, 13.3, [(.35, 13.55), (2.5, 18.4), (6.5, 19.1)], court=None)
    q = np.array(shapely.geometry.polygon.orient(whole.envelope, 1.0).exterior.coords)
    for a, b in zip(q[:-1], q[1:]):                                                                          # the brick between the courses of stone
        F, l = between(a, b)
        n = 5 if abs(F.n[0]) > .8 else 4
        edge = [-l / 2, *(-l / 2 + (i + .5) * l / n for i in range(n)), l / 2]
        for y0, y1 in ((1.2, 5.0), (5.8, 11.4)):
            for k, y in enumerate(np.arange(y0, y1 - .5, 1.0)):
                for i, (x0, x1) in enumerate(zip(edge[:-1], edge[1:])):
                    x0, x1 = x0 + (.75 if i == 0 else 1.0), x1 - (.75 if i == n else 1.0)
                    if x1 - x0 > .3:
                        m.relief(F, box(x0, y + .25, x1, y + .75), 0, .03, BRICK)
        if abs(F.n[0]) > .8:
            clock(m, F, 0, 13.3, 2.9, 3.0, .15, "gable", 2.2, .95)
            m.relief(F, box(-1.0, 11.95, 1.0, 12.5), .2, .26, DARK)
            FR.letters(m, F, "MAIRIE", 0, 12.05, .32, .26)
            door(m, F, 0, 1.7, .9, 3.4)
            m.block(F, -1.7, 1.7, 5.1, 5.35, 0, 1.2)
            balustrade(m, F, -1.7, 1.7, 5.35, .9, 1.15, 1.7)
            for x in (-1.3, 1.3):
                m.relief(F, box(x - .16, 4.3, x + .16, 5.1), 0, .8)
            steps(m, F, 1.8, .9, .34, 5, flat=1.2)
    chimneys(m, [(-3.4, -7.0, (1, 0), 1.3), (-3.4, 7.0, (1, 0), 1.3), (-10.7, -7.0, (1, 0), 1.3), (-10.7, 7.0, (1, 0), 1.3)], 14, 19.8)
    return whole.union(box(-17, -1.8, 2.8, 1.8))


def mairie_clichy(m, plans, site):
    """Clichy (1878): two pavilions with round roofs, two wings, and a clock with a tall open lantern over three gates."""
    whole = whole_of(plans, .5)
    kind = dict(pitch=2.75, rows=[dict(y=1.0, high=3.0, wide=1.4, top="seg", crown="key"), dict(y=6.5, high=3.0, wide=1.35, fill="fine", crown="flat")], ledges=[(5.3, .45, .35), (11.2, .7, .7)], rough=[(.3, 5.2, .75)], dormers=dict(DORMERS, wide=1.1, high=1.7, every=2))
    pav = dict(kind, bays=3, rows=[dict(y=1.0, high=3.0, wide=1.5, top="seg", crown="key"), dict(y=6.5, high=3.3, wide=1.45, fill="fine", crown="gable", rail=1)], ledges=[(5.3, .45, .4), (11.0, .25, .2), (12.6, .8, .8)], quoins=.9, dormers=dict(kind="stone", y=.4, wide=1.3, high=2.0, z=-.3, only=[1]))
    mid = dict(bays=3, rows=[dict(y=.5, high=4.2, wide=2.2, top="arch", fill="gate", crown="key"), dict(y=6.5, high=3.7, wide=1.7, fill="cross", crown="flat", rail=1)], ledges=[(5.3, .5, .5), (11.4, .4, .3), (12.9, .9, .9)], rough=[(.3, 5.2, .75)], order=[(6.0, 11.4, .55, .5, "round")])
    ends = [(whole.intersection(box(-40, a, 2, b)), 13.4, None, lambda p, n, l: pav if abs(n[0]) > .8 else dict(pav, bays=None, pitch=4.0)) for a, b in ((-40, -17.35), (17.35, 40))]
    head = whole.intersection(box(-13, -6.2, 1, 6.2))
    block(m, whole, site, kind, 11.9, mansard(11.9, 3.4, 1.4, 1.6, 6), [*ends, (head, 13.8, None, lambda p, n, l: mid if n[0] > .8 else PLAIN)], court=None)
    round_ = ((0, 0), (.08, .35), (.35, .75), (1, 1))
    for a, b in ((-28.6, -17.4), (17.4, 28.6)):
        steep(m, box(-22.9, a, -.4, b), 13.4, 18.0, 3.4, .7, bulge=round_)
    steep(m, box(-12.8, -6.0, -2.0, 6.0), 13.8, 20.4, 2.4, .8)
    F, l = between((-1.9, -6.1), (-1.9, 6.0))
    clock(m, F, 0, 13.8, 3.2, 3.6, .1, "gable", 2.6, 1.05)
    m.block(Frame((-5.2, 0, 0), (1, 0, 0)), -1.7, 1.7, 17, 23.0, -1.7, 1.7)
    for y in (22.6,):
        for n in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            m.ledge(Frame((-5.2 + 1.7 * n[0], 1.7 * n[1], 0), (*n, 0)), -1.75, 1.75, y, .45, 0, .35)
    bell(m, -5.2, 0, 23.0, 1.35, 7.0, LEAD, 8)
    chimneys(m, [(-10, v, (1, 0), 2.0) for v in (-16.0, 16.0)] + [(-12, -27.6, (1, 0), 2.0), (-12, 27.6, (1, 0), 2.0)], 13, 20.0)
    steps(m, F, 6.0, .45, .4, 3, flat=1.0)
    return whole.union(box(-2, -6.0, .2, 6.0))


#       place, direction of u, height of its ground, ids of the houses it replaces
PLACES = {
    "mairie8": (649958.0, 6864411.7, 93.8, 40.90, ("0000000245174048", "0000000245174049")),
    "mairie17": (650294.9, 6865178.1, 47.6, 53.61, ("0000000245205626",)),
    "drouot": (651563.9, 6863897.2, 170.4, 33.12, ("0000000245183998",)),
    "lyon_railway": (650772.1, 6864197.6, -79.75, 33.60, ("0000000338524239", "0000000338524240", "0000000245201555", "0000000245201556")),
    "mairie_vanves": (647836.5, 6858160.9, 36.4, 63.80, ("0000000240629794",)),
    "mairie_malakoff": (648732.7, 6858098.0, 29.0, 66.32, ("0000000240214213", "0000000240214214")),
    "mairie_gentilly": (652140.6, 6857463.1, -50.4, 49.39, ("0000000243415760",)),
    "mairie_kremlin": (652774.5, 6857118.5, 71.4, 69.39, ("0000000241190859",)),
    "mairie_saintmande": (657362.5, 6860511.2, 175.7, 51.43, ("0000000334292119",)),
    "mairie_charenton": (657132.7, 6857891.5, -60.1, 51.37, ("0000000334846138",)),
    "mairie_bagnolet": (657235.0, 6863341.8, -27.2, 87.38, ("0000000245952514",)),
    "mairie_clichy": (649034.7, 6867198.2, -152.1, 30.58, ("0000000240293419",))}


def build(name, homes, survey, part=None):
    return HM.sited(PLACES[name], globals()[name], homes, survey, part)
