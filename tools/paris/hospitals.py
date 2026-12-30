"""Hospitals, barracks and state factories for bake.py: the Salpêtrière's long front, Saint-Louis, Lariboisière, the Récollets, the Quinze-Vingts, the prison de la Santé, the barracks Vérines, Célestins and Babylone,
the Gobelins, the Imprimerie nationale, the Halle Saint-Pierre and the Château de la Muette.

Ground plans from the register, heights from the laser scan, storeys and bays from photos. Local coordinates (m): u points out of the front named in PLACES, v to the left of whoever comes out of it, z up.
The photos and the scan are blurred over the prison on purpose, and we leave it at that: its walls on the street are drawn, and what stands behind them is made up from the register's outline.
"""
import numpy as np
import shapely
from shapely.geometry import LineString, Point, Polygon, box

import fronts as FR
import louvre as LV
import mansions as HM
import ministries as MY
from churches import GOLD, SLATE, TILE, between, column, pediment, plane, round_top
from fronts import figure, front, gable_roof, grille, portico, slab, steep, trophy
from louvre import PAINT, balustrade
from mansions import COURT, FLAT, PLAIN, block, chimneys, hip, mansard, whole_of
from ministries import DRAWN
from monuments_east import BRICK
from monuments_west import PANE, RESEDA
from notre_dame import DARK, GLASS, IRON, LEAD, STONE, UP, WOOD, Frame

USES = (FR, HM, MY)
OCHRE = 45                                   # yellow brick
arr = lambda *q: np.array(q, float)


def arch_wall(m, F, x, w, high, top, half, out=.0, thick=1.0, fill=None):
    """A piece of wall with an arch one looks through, or with something in it."""
    q = round_top(w, high, x, 0, 8).union(box(x - w / 2, -1.6, x + w / 2, .1))
    m.relief(F, box(x - half, -1.5, x + half, top).difference(q), out - thick, out, back=True)
    m.relief(F, q.buffer(.32).difference(q).intersection(box(x - w, 0, x + w, top)), out, out + .12)
    FR.crown(m, F, "key", x, high + .05, w * .7, out)
    if fill:
        m.relief(F, q.intersection(box(x - w, .02, x + w, top)), out - .6, out - .52, fill, back=True, sides=False)


# --- The Salpêtrière --------------------------------------------------------------------------------------------------------------------------------

SALT = dict(pitch=4.3, rows=[dict(y=1.0, high=2.9, wide=1.5, top="seg"), dict(y=5.6, high=2.7, wide=1.45), dict(y=10.1, high=1.8, wide=1.4)], ledges=[(4.8, .3, .2), (12.9, .6, .55)], quoins=.8, dormers=dict(kind="stone", y=.4, wide=1.1, high=1.5, z=-.3, every=2, inner=True))


def salp_front(m, plans, site):
    """The two sides of the long front of 1660 around Bruant's chapel: plain walls between pavilions with steep roofs."""
    whole = whole_of(plans, .5)
    block_ = dict(SALT, rows=[dict(q, crown="flat") for q in SALT["rows"]], quoins=1.0, dormers=dict(SALT["dormers"], every=1))
    pav = [(box(-2, a, 13, b), 14.0, [(.4, 14.3), (4.6, 19.0), (6.0, 19.8)], block_) for a, b in ((-48, -34.4), (35.7, 48.8), (157.2, 170))]
    pav += [(box(-2, a, 13.6, b), 13.4, hip(13.4, 18.0, 6), block_) for a, b in ((73.4, 86.5), (115.9, 126.2))]
    porch = dict(pitch=5.2, rows=[dict(y=.6, high=5.0, wide=2.9, top="arch", fill="iron", crown="key"), dict(y=8.6, high=2.6, wide=1.6, top="seg")], ledges=[(7.4, .5, .4), (12.6, .7, .6)], order=[(-.5, 12.4, .9, .16, "strip")])
    low = [(box(-73, 168.8, -13.2, 175), 5.6, hip(5.6, 7.6, 2.2), dict(pitch=4.4, rows=[dict(y=1.0, high=2.6, wide=1.4)], ledges=[(5.0, .4, .4)]))]
    block(m, whole, site, SALT, 13.2, hip(13.2, 16.6, 6.2), [*pav, (box(-24, 48.8, 9.5, 73.4), 13.2, hip(13.2, 16.8, 9), porch), *low], court=None, gates=[((0.0, -6.5), 3.2, 4.6, "door"), ((0.0, 101), 3.2, 4.6, "door")])
    F, l = between((-1.1, 53.5), (-1.1, 68.5))
    pediment(m, F, 0, 13.0, 7.6, 2.8, .7, 1.2)
    for v in (-20, -2, 14, 28, 95, 108, 135, 149):
        FR.chimney(m, -6.5, v, (0, 1), 2.4, 15.4, 19.2)
    return whole


# --- The hospital of Saint Louis -------------------------------------------------------------------------------------------------------------------

ROYAL = dict(pitch=4.6, rows=[dict(y=1.0, high=2.4, wide=1.5, fill="cross"), dict(y=5.0, high=2.5, wide=1.5, fill="cross")], ledges=[(4.2, .3, .2), (8.9, .55, .5)], quoins=.8, chains=.42, dormers=dict(kind="stone", y=.3, wide=1.3, high=1.9, z=-.3, every=1, inner=True))
TOWERS = dict(bays=2, rows=[dict(y=1.0, high=2.6, wide=1.5, fill="cross", crown="flat"), dict(y=5.0, high=2.7, wide=1.5, fill="cross", crown="flat")], ledges=[(4.2, .3, .25), (10.0, .65, .6)], quoins=1.0, chains=.5, finish=BRICK, dormers=dict(kind="stone", y=.3, wide=1.5, high=2.1, z=-.3, every=2, inner=True))


def stlouis(m, plans, site):
    """Henri IV's hospital for the plague, begun with the Place des Vosges in 1607: four wings around a square of 100 m with pavilions in their middles and at the corners, whose steep roofs one sees from the canal."""
    whole = whole_of(plans, .5)
    ring = box(-149, 76.4, -28.2, 197).difference(box(-138, 87.6, -39.4, 185.7))
    kind = lambda p, n, l: ROYAL if ring.buffer(1).contains(Point(p - n * .6)) else dict(pitch=4.2, rows=[dict(y=1.0, high=2.6, wide=1.5)], ledges=[(7.2, .4, .35)], dormers=dict(kind="stone", y=.2, wide=1.0, high=1.3, z=-.3, every=3, inner=True))
    spots = [box(-40.2, 185, -27.5, 198), box(-150, 185, -137, 198), box(-150, 75, -137, 88.4), box(-40.2, 75.5, -27.5, 88.4), box(-40.2, 130.6, -27.5, 141.8), box(-150, 131.4, -137, 142.4), box(-94, 183, -83.4, 198), box(-94.3, 75, -83.4, 90.3)]
    steepest = [(.4, 10.3), (3.4, 16.6), (4.9, 18.4)]
    pav = [(q, 10.0, steepest, TOWERS) for q in spots]
    pav += [(box(-74, -20, -57, 11), 16.6, FLAT, dict(pitch=3.6, rows=[dict(y=y, high=1.9, wide=2.0) for y in (1.2, 4.5, 7.8, 11.1, 14.0)], ledges=[(16.0, .4, .3)])), (ring, 9.0, [(.4, 9.25), (3.6, 13.0), (5.6, 14.4)], ROYAL)]
    # (the ring is cut out last: its pavilions come first in the list, so they are taken away from it here)
    got = shapely.union_all(spots)
    pav[-1] = (ring.difference(got.buffer(.02)), *pav[-1][1:])
    block(m, whole.union(ring), site, kind, 7.6, hip(7.6, 10.4, 5), pav, court=kind, gates=[((-28.3, 136.2), 3.6, 4.0, "gate"), ((-39.4, 136.5), 3.6, 4.0, "gate"), ((-149, 137), 3.6, 4.0, "gate"), ((-137.8, 137), 3.6, 4.0, "gate")])
    F, l = between((-28.0, 131.5), (-28.0, 140.9))                                                         # the clock over the gate, and the bell
    FR.dormer(m, F, 0, 10.4, 2.6, 3.0, "stone", -.2)
    FR.dial(m, F, 0, 11.9, .85, .15)
    m.lathe((-33.6, 136.2, 18.2), [(1.5, 0), (1.5, .4), (1.05, .5), (1.05, 3.0), (1.5, 3.2), (1.5, 3.5), (1.0, 4.6), (.35, 5.6), (.12, 7.6), (0, 7.7)], 8, LEAD)
    m.block(F, -.75, .75, 19.0, 20.7, -6.8, -4.35, DARK)
    for u, v in ((-34, 105), (-34, 162), (-143.5, 105), (-143.5, 162), (-62, 82), (-112, 82), (-62, 191), (-112, 191)):
        FR.chimney(m, u, v, (0, 1) if abs(u + 88) > 40 else (1, 0), 2.2, 13, 17.4)
    return whole.union(ring)


# --- Lariboisière ----------------------------------------------------------------------------------------------------------------------------------

WARD = dict(pitch=4.0, rows=[dict(y=1.0, high=3.5, wide=1.7, top="arch", fill="fine"), dict(y=6.6, high=3.2, wide=1.6, crown="flat"), dict(y=12.2, high=3.0, wide=1.6)], ledges=[(5.5, .4, .3), (11.3, .3, .22), (17.4, .8, .8)], quoins=.8, rough=[(.3, 5.4, .55)])
HALL = dict(pitch=4.0, rows=[dict(y=.3, high=4.7, wide=2.9, top="arch", fill="iron", deep=.7, crown="key")], ledges=[(6.2, .5, .4), (7.7, .35, .4)], order=[(-.5, 6.1, .6, .16, "strip")])


ANNEX = dict(pitch=3.9, rows=[dict(y=1.1, high=2.3, wide=1.3, top="seg"), dict(y=5.2, high=2.3, wide=1.3, top="seg"), dict(y=9.4, high=2.1, wide=1.3, top="seg")], ledges=[(4.4, .3, .1), (12.8, .5, .5)], quoins=.6, finish=OCHRE)


def lariboisiere(m, plans, site):
    """The hospital of 1854 with a pavilion for every ward: six comb teeth on either side of a court with galleries, and the chapel with its bell tower at the far end. Wounded men of Les Halles and the northern stations came here."""
    old = box(-159.6, 87.3, -148.2, 132.4)                                                                 # the last ward, torn down with all that stood behind it for the hospital of 2026
    whole = whole_of(plans, .4).union(old)
    wing = box(-222, 138.4, -148.5, 149.9).union(box(-197, 137, -167.6, 151.6))                            # as in the aerial photos of the 1950s to 2005
    sheds = [box(-242.0, 194.4, -214.5, 201.6), box(-184.0, 170.6, -171.5, 189.6)]
    chapel = box(-178, 46.9, -145.4, 59.5)
    teeth = [(-20.2, -31.5, 14.6), (-52.8, -64, 17.8), (-84, -95.4, 17.8), (-115.6, -127, 17.8), (-147.8, -159.4, 17.8)]
    low = lambda t: dict(WARD, rows=WARD["rows"][:2] + [dict(y=11.6, high=1.8, wide=1.5)], ledges=[*WARD["ledges"][:2], (t - .5, .7, .7)])
    parts = [(chapel, 13.6, [(.35, 13.9), (6.2, 18.0)], dict(pitch=6.2, rows=[dict(y=6.4, high=5.2, wide=2.4, top="arch", fill="fine")], ledges=[(13.0, .7, .6)], order=[(-.5, 12.9, .9, .2, "strip")]))]
    for a, b, t in teeth:
        for v0, v1 in ((-29, 19.6), (87.4, 140)):
            parts.append((box(b - 3.5 if a < -40 else b, v0, a + .8, v1).intersection(whole), t, hip(t, t + 3.4, 5.6), low(t) if t < 16 else WARD))
    parts.append((box(-20, -36, 3, -10), 6.2, FLAT, dict(HALL, rows=[dict(HALL["rows"][0], high=3.8)], ledges=[(5.4, .4, .3)])))
    block(m, whole, site, HALL, 8.0, FLAT, parts, court=HALL)
    for a, b, t in teeth:                                                                                 # gables at both ends of every tooth
        for v, e in ((-25.4 if a != -52.8 else -25.2, -1), (132.4, 1)):
            c = (a + b) / 2
            F, l = between((b, v), (a, v)) if e < 0 else between((a, v), (b, v))
            pediment(m, F, 0, t, l / 2 + .4, 2.5, .3, 1.4)
    block(m, wing, site, ANNEX, 13.4, hip(13.4, 17.2, 5.4), [(box(-197, 130, -167.6, 160), 14.2, hip(14.2, 18.4, 6.2), ANNEX)], court=None)
    for q in sheds:
        block(m, q, site, dict(ANNEX, rows=ANNEX["rows"][:1], ledges=[(3.9, .3, .2)]), 4.2, hip(4.2, 5.8, 3.4), [], court=None)
    walls = []
    for a, b, n, g0, g1 in (((-218.0, 88.0), (-249.6, 196.6), 9, .1, -.8), ((-246.6, 200.2), (-117.2, 178.4), 10, -.8, -2.6)):       # the wall on the boulevard and on Rue de Maubeuge, in steps
        a, b = arr(*a), arr(*b)
        for i in range(n):
            p, q, y = a + (b - a) * i / n, a + (b - a) * (i + 1) / n, g0 + (g1 - g0) * i / n + 3.1
            F, l = between(p, q)
            m.block(F, -l / 2, l / 2, -4.6, y, -.5, 0, OCHRE)
            m.block(F, -l / 2 - .05, l / 2 + .05, y, y + .18, -.58, .08, STONE)
            walls.append(LineString([p, q]).buffer(.4))
    F, l = between((-19.2, 46.6), (-19.2, 60.8))                                                           # the gate to the court
    arch_wall(m, F, 0, 4.6, 7.2, 10.6, 7.1, .5, 1.4)
    for x in (-5.6, -3.4, 3.4, 5.6):
        LV.pilaster(m, F, x, .8, .3, 9.4, .75)
    m.ledge(F, -7.3, 7.3, 9.4, .5, 0, 1.0)
    pediment(m, F, 0, 10.6, 7.4, 2.6, .9, 1.4)
    FR.letters(m, F, "HOPITAL LARIBOISIERE", 0, 8.6, .55, .5, finish=GOLD)
    # the chapel's porch, and the tower over it
    F, l = between((-145.3, 46.9), (-145.3, 59.5))
    portico(m, F, -5.6, 5.6, 4, .4, 8.6, 3.0, r=.5, beam=1.3, high=2.4)
    m.relief(F, round_top(2.4, 5.0, 0, .3, 7), .05, .1, WOOD)
    c, r = arr(-149.4, 53.2), 2.7
    q = box(c[0] - r, c[1] - r, c[0] + r, c[1] + r)
    for a, b in zip([(r, -r), (r, r), (-r, r), (-r, -r)], [(r, r), (-r, r), (-r, -r), (r, -r)]):
        FR.front(m, c + a, c + b, dict(bays=1, rows=[dict(y=17.0, high=2.0, wide=1.8, top="eye"), dict(y=20.2, high=4.0, wide=2.0, top="arch", fill="open")], ledges=[(19.6, .4, .35), (25.0, .6, .6)], quoins=.6), 25.6, 12)
        G = between(tuple(c + a), tuple(c + b))[0]
        FR.dial(m, G, 0, 18.0, .95, .1)
    steep(m, q, 25.6, 27.6, 2.6, 0, LEAD)
    m.lathe((*c, 27.4), [(.3, 0), (.12, .8), (.05, 2.6), (0, 2.7)], 6, IRON)
    chimneys(m, [((a + b) / 2, v, (0, 1), 1.8) for a, b, t in teeth for v in (-8, 104, 120)], 18, 23.2)
    return shapely.union_all([whole, wing, *sheds, *walls])


# --- The Récollets ---------------------------------------------------------------------------------------------------------------------------------

FRIARS = dict(pitch=3.5, rows=[dict(y=.6, high=2.5, wide=1.5, top="arch"), dict(y=4.7, high=2.0, wide=1.15, frame=.08), dict(y=8.7, high=1.9, wide=1.1, frame=.08)], ledges=[(12.9, .5, .5)], finish=PAINT, dormers=dict(kind="stone", y=.3, wide=1.0, high=1.5, z=-.3, every=1, inner=True))


def recollets(m, plans, site):
    """The friary of 1603 by the Gare de l'Est, a military hospital from 1861 to 1968, and in 1984 a school of architecture among its ruins."""
    whole = whole_of(plans, .5)
    end = dict(bays=3, rows=[dict(y=1.6, high=2.6, wide=1.5, top="arch", fill="fine", only=[0, 2]), dict(y=6.2, high=2.4, wide=1.4, only=[1]), dict(y=10.0, high=2.3, wide=1.5)], ledges=[(5.2, .35, .25), (13.6, .6, .6)], quoins=.8, finish=PAINT)
    low = dict(FRIARS, rows=FRIARS["rows"][:2], ledges=[(8.0, .4, .4)])
    parts = [(box(-85, 13, -58, 40), 10.4, hip(10.4, 13.6, 7), dict(FRIARS, rows=[*FRIARS["rows"][:2], dict(FRIARS["rows"][2], y=7.8, high=1.6)], ledges=[(9.9, .5, .5)])), (box(-41, 7.6, -31, 24), 14.6, hip(14.6, 17.0, 3.8), dict(FRIARS, dormers=None, ledges=[(14.0, .5, .5)])),
        (box(-102, -10, -84.9, 14), 13.6, [(.4, 13.9), (7.6, 18.6)], dict(FRIARS, dormers=None)), (box(-17, 5.8, -7, 10), 7.6, hip(7.6, 9, 1.6), low)]
    block(m, whole, site, lambda p, n, l: end if n[0] > .8 and p[0] > -1 else FRIARS, 13.6, hip(13.6, 18.2, 6.4), parts, court=None)
    F, l = between((0, -5.5), (0, 5.6))
    pediment(m, F, 0, 13.7, 5.9, 2.9, .3, .9)
    m.relief(F, box(-.95, 0, .95, 3.0), .02, .1, WOOD)
    for e in (-1, 1):
        LV.pilaster(m, F, e * 1.5, .5, 0, 3.5, .35)
    m.ledge(F, -2.0, 2.0, 3.5, .4, 0, .6)
    pediment(m, F, 0, 3.9, 2.0, .9, .5, .5)
    chimneys(m, [(-20, 0, (0, 1), 1.8), (-52, 0, (0, 1), 1.8), (-78, 0, (0, 1), 1.8), (-93, 3, (1, 0), 2.0)], 17, 20.6)
    return whole


# --- The Gobelins ------------------------------------------------------------------------------------------------------------------------------------

TAPESTRY = dict(pitch=3.85, rows=[dict(y=.9, high=4.0, wide=2.4, top="arch", fill="iron", crown="key")], order=[(6.4, 13.0, .7, .3, "round")], ledges=[(5.6, .6, .45), (13.1, .9, .8), (14.4, .4, .3)], rough=[(.3, 5.5, .6)], between=[dict(kind="disc", y=11.2, high=1.0, wide=1.0)])


def gobelins(m, plans, site):
    """Formigé's front of 1914 for the old tapestry works: brick fields between columns, and three tall windows below a carved gable."""
    whole = whole_of(plans, .6)
    kind = lambda p, n, l: DRAWN() if n[0] > .8 and p[0] > -1.5 and -19.6 < p[1] < -2.6 else TAPESTRY if n[0] > .8 and p[0] > -2 else dict(TAPESTRY, order=(), between=(), rows=[*TAPESTRY["rows"], dict(y=7.6, high=3.2, wide=1.8)])
    middle = box(-12, -19.8, 1, -2.5)
    block(m, whole, site, kind, 14.6, hip(14.6, 17.2, 5.4), [(middle, 17.6, FLAT, lambda p, n, l: None if n[0] > .8 else PLAIN)], court=None)
    for v0, v1 in ((-42.2, -19.8), (-2.5, 19.4)):                                                          # the brick between the columns
        F, l = between((-.35, v0), (-.35, v1))
        n = int(round(l / 3.85))
        for k in range(n):
            x = -l / 2 + (k + .5) * l / n
            m.relief(F, box(x - 1.45, 6.6, x + 1.45, 12.8).difference(FR.disc(x, 11.2, .72, 6)), .36, .44, BRICK)
            m.relief(F, box(x - 1.0, 7.3, x + 1.0, 9.9).difference(box(x - .75, 7.55, x + .75, 9.65)), .44, .54)
    F, l = between((-.1, -19.8), (-.1, -2.5))
    h, w = l / 2, 3.1
    doors = [box(x - 1.1, -1.5, x + 1.1, 4.4) for x in (-4.6, 0, 4.6)]
    tall = [round_top(w if x else 3.5, 8.2, x, 6.4, 9) for x in (-4.6, 0, 4.6)]
    m.relief(F, box(-h, -1.5, h, 17.6).difference(shapely.union_all([*doors, *tall])), -.8, 0, back=True)
    for q, x in zip(tall, (-4.6, 0, 4.6)):
        FR.filling(m, F, q, x, 6.4, 3.4, 8.2, "iron", 0, .55)
        m.relief(F, q.buffer(.28).difference(q), 0, .12)
        FR.crown(m, F, "mask", x, 14.7, 2.2)
    for q, x in zip(doors, (-4.6, 0, 4.6)):
        FR.filling(m, F, q.intersection(box(-20, 0, 20, 9)), x, 0, 2.2, 4.4, "door" if x == 0 else "fine", 0, .5)
    m.ledge(F, -h, h, 5.6, .6, 0, .6)
    for x in (-7.6, -2.4, 2.4, 7.6):                                                                      # the figures that carry the ledge
        m.block(F, x - .6, x + .6, 0, 5.6, 0, .75)
        m.block(F, x - .55, x + .55, 6.2, 9.0, 0, .7)
        figure(m, F, x, 9.0, .5, 3.9, "caryatid" if abs(x) < 3 else "atlas", luck=int(x * 3), flip=x > 0)
        m.block(F, x - .65, x + .65, 12.9, 15.6, 0, .85)
    m.ledge(F, -h - .2, h + .2, 15.6, .8, 0, 1.1)
    q = Polygon([(-h, 16.4), (h, 16.4), (h, 17.8), (5.4, 18.0), *[(4.9 * np.cos(t), 18.4 + 3.0 * np.sin(t)) for t in np.linspace(.1, np.pi - .1, 11)], (-5.4, 18.0), (-h, 17.8)])
    m.relief(F, q, -.9, .1, back=True)
    m.relief(F, q.difference(q.buffer(-.45)), .1, .5)
    for x, k in ((-2.3, "seated_robe"), (2.3, "seated_robe")):
        figure(m, F, x, 17.4, .5, 2.4, k, luck=int(x), flip=x > 0)
    m.relief(F, FR.disc(0, 19.3, 1.0, 7), .1, .4)
    steep(m, box(-11.6, -18.6, -1.4, -3.7), 17.6, 23.6, 3.6, .8, SLATE, bulge=((0, 0), (.12, .4), (.4, .75), (1, 1)))
    return whole


# --- The Halle Saint-Pierre ---------------------------------------------------------------------------------------------------------------------------

def hallepierre(m, plans, site):
    """The market below the Sacré-Cœur (1868): iron and glass on a wall of patterned brick, round at both ends."""
    whole = whole_of(plans, .3)
    block(m, whole, site, dict(pitch=4.9, rows=[dict(y=3.3, high=4.9, wide=3.9, top="arch", fill="iron", frame=0, deep=.25)], order=[(-.5, 8.9, .35, .22, "strip")], ledges=[(2.95, .25, .18), (8.8, .5, .5)], finish=RESEDA, trim=RESEDA), 9.4, None, court=None)
    for a, b, n in FR_walls(whole):
        F, l = between(a, b)
        if l > 1.5:
            m.relief(F, box(-l / 2, -1.6, l / 2, 2.9), .02, .16, BRICK)
            k = max(1, int(l / 2.45))
            for x in (np.arange(k) + .5) * l / k - l / 2:                                                  # diamonds of paler brick
                m.relief(F, Polygon([(x - .7, 1.5), (x, .8), (x + .7, 1.5), (x, 2.2)]), .16, .19, OCHRE)
            m.relief(F, box(-l / 2, -1.6, l / 2, .5), .16, .24)
    core = Polygon([(-9, -4.4), (-9, 7.0), (-14, 9.4), (-68, 11.2), (-73, 8), (-73, -3), (-68, -6.6), (-14, -8.6)])
    steep(m, whole.simplify(1.0), 9.4, 11.9, 6.0, 0, LEAD, over=.7)
    p = np.array(shapely.geometry.polygon.orient(core, 1.0).exterior.coords)
    for a, b in zip(p[:-1], p[1:]):
        FR.front(m, a, b, dict(pitch=1.6, rows=[dict(y=11.9, high=1.1, wide=1.4, fill="iron", frame=0, deep=.1)], finish=RESEDA, trim=RESEDA, ledges=[(13.0, .25, .4)]), 13.3, 9.6)
    steep(m, core, 13.3, 15.4, 4.4, 0, LEAD, over=.5)
    m.lathe((-41, 1.4, 14.6), [(1.6, 0), (1.6, 1.6), (2.1, 1.8), (.3, 2.9), (.1, 4.2), (0, 4.3)], 8, LEAD)
    F, l = between((0, -3.4), (0, 3.4))
    m.relief(F, box(-2.2, 0, 2.2, 5.2), .1, .3, RESEDA)
    m.relief(F, box(-1.9, 0, 1.9, 3.2), .3, .34, GLASS)
    for x in (-1.9, -.95, 0, .95, 1.9):
        m.relief(F, box(x - .07, 0, x + .07, 3.2), .3, .4, IRON)
    FR.letters(m, F, "MARCHE ST PIERRE", 0, 3.9, .42, .3)
    return whole


def FR_walls(whole):
    for g in shapely.get_parts(whole):
        p = np.array(shapely.geometry.polygon.orient(g, 1.0).exterior.coords)
        for a, b in zip(p[:-1], p[1:]):
            yield a, b, arr(b[1] - a[1], a[0] - b[0])


# --- Three barracks ----------------------------------------------------------------------------------------------------------------------------------

EMPIRE = dict(pitch=3.95, rows=[dict(y=1.0, high=3.4, wide=1.9, top="arch", fill="fine", crown="key"), dict(y=6.5, high=3.0, wide=1.5, crown="flat"), dict(y=11.2, high=2.7, wide=1.45, crown="flat"), dict(y=15.6, high=2.2, wide=1.4)],
    rough=[(.3, 5.3, .6)], ledges=[(5.4, .45, .35), (10.4, .25, .18), (14.8, .3, .22), (18.7, .8, .8)], quoins=1.0, dormers=dict(kind="stone", y=.4, wide=1.3, high=1.8, z=-.3, every=1, inner=True))


def verines(m, plans, site):
    """The barracks that Napoleon III put at the Place du Château d'Eau in 1858, with a tunnel to the front: 146 m across, four pavilions, a wing for each street."""
    whole = whole_of(plans, .4).union(box(-3, 16.0, .95, 32.5))
    corner = dict(EMPIRE, bays=None, rows=[*EMPIRE["rows"], dict(y=20.6, high=2.6, wide=1.4, crown="flat")], ledges=[*EMPIRE["ledges"], (24.6, .9, .9)], order=[(5.9, 18.4, .9, .2, "flat")], dormers=dict(kind="eye", y=1.0, wide=1.1, z=-.5, every=2, inner=True))
    corners = [Polygon(q) for q in ([(2, 64.7), (2, 82), (-15.6, 88), (-18, 68.7)], [(-48.9, 100), (-68, 106), (-71.6, 86.6), (-54.2, 81.7)], [(-91.8, 7.3), (-97, -11), (-78.2, -15.2), (-74.4, 2.7)], [(-17.6, -31), (.4, -35), (1.5, -16.4), (-17.2, -12.3)])]
    middle = dict(EMPIRE, bays=5, order=[(5.9, 18.2, .95, .35, "round")], dormers=None)
    parts = [*((q, 25.4, mansard(25.4, 5.0, 1.8, 1.0, 5.5), corner) for q in corners), (box(-17.4, 16.0, 2, 32.5), 19.6, mansard(19.6, 5.0, 1.6, .8, 5), middle)]
    block(m, whole, site, EMPIRE, 19.6, mansard(19.6, 4.0, 1.7, .9, 6), parts, court=dict(EMPIRE, rough=(), dormers=None))
    F, l = between((.95, 16.0), (.95, 32.5))
    pediment(m, F, 0, 19.5, l / 2 + .2, 3.4, .5, 1.4)
    trophy(m, F, 0, 19.9, .5, 2.6)
    m.relief(F, round_top(3.0, 4.6, 0, 0, 7), .02, .12, WOOD)
    for v in (-4, 8, 40, 50, 60):
        FR.chimney(m, -9, v, (0, 1), 2.6, 23, 27)
    return whole


GUARD = dict(pitch=3.55, rows=[dict(y=.9, high=2.9, wide=1.7, top="arch", fill="fine", crown="key"), dict(y=5.4, high=2.2, wide=1.25, frame=.22), dict(y=8.9, high=2.2, wide=1.25, frame=.22), dict(y=12.4, high=2.2, wide=1.25, frame=.22)],
    rough=[(.3, 4.5, 1.05)], ledges=[(4.6, .4, .3), (15.8, .7, .7)], quoins=.9, dormers=dict(kind="stone", y=.4, wide=1.25, high=1.9, z=-.3, every=1, inner=True))


def celestins(m, plans, site):
    """The mounted guard's barracks (1895) on the grounds of a monastery: the corner house on Boulevard Henri-IV, long wings of rough stone, and the riding hall in the middle. u points to the boulevard."""
    whole = whole_of(plans, .5)
    d, w = arr(-.966, -.257), arr(2.7, -9.9)
    strip = lambda t0, t1: Polygon([arr(-36.5, 9.7) + d * t0 - w * .1, arr(-36.5, 9.7) + d * t1 - w * .1, arr(-36.5, 9.7) + d * t1 + w * 1.1, arr(-36.5, 9.7) + d * t0 + w * 1.1])
    hall = Polygon([(-81, -90), (-97, -78), (-136, -133), (-117, -149), (-112.4, -146), (-76, -98.5)])
    corner = Polygon([(1, -17.5), (1, 17), (-4.4, 21.4), (-37.6, 12.4), (-34.1, -.2), (-27.3, 1.4), (-15.4, 4.7), (-12.6, 2.7), (-12.6, -17.5)])
    tall = dict(GUARD, rows=[*GUARD["rows"], dict(y=15.9, high=2.3, wide=1.25, frame=.22, rail=1), dict(y=19.2, high=1.8, wide=1.2, frame=.2)], ledges=[(4.6, .4, .3), (8.3, .22, .16), (15.4, .4, .5), (21.4, .8, .9)])
    bay = lambda p, n, l: dict(tall, bays=1, rows=[dict(y=.1, high=4.0, wide=2.2, top="arch", fill="door", crown="key"), dict(y=5.4, high=2.4, wide=2.0, rail=2, out=.8), dict(y=8.9, high=2.2, wide=1.6, rail=2, out=.8), *tall["rows"][3:]]) if p[0] > -4.5 and p[1] > 17 and l < 8 and n[1] > .4 and n[0] > .4 else tall
    lodge = dict(GUARD, rows=GUARD["rows"][:1], ledges=[(4.6, .4, .3)], dormers=None)
    parts = [(corner, 22.2, mansard(22.2, 3.4, 1.5, .8, 5), bay), (hall, 8.6, None, dict(pitch=5.0, rows=[dict(y=3.0, high=3.4, wide=3.0, top="arch", fill="iron")], ledges=[(8.0, .5, .5)], order=[(-.5, 7.9, .9, .2, "strip")], quoins=.8)),
        (strip(-.4, 11.6), 4.6, FLAT, lodge), (strip(75.8, 87.0), 4.6, FLAT, lodge), (Polygon([(-38, -1), (-12.7, -18), (-12.6, 3), (-27, 1.5)]), 4.8, FLAT, lodge), (Polygon([(-139, -48), (-128, -45), (-124, -29), (-134, -31)]), 4.8, FLAT, lodge)]
    block(m, whole, site, GUARD, 16.4, hip(16.4, 20.2, 5), parts, court=None)
    core = shapely.intersection(hall, whole).buffer(0)
    core = max(shapely.get_parts(core), key=lambda g: g.area)
    box_ = core.minimum_rotated_rectangle
    steep(m, box_.buffer(-1.4), 8.6, 14.0, 9.0, 0, LEAD, over=1.8)
    c = np.array(box_.exterior.coords)[:4]
    a = c[1] - c[0] if np.hypot(*(c[1] - c[0])) > np.hypot(*(c[2] - c[1])) else c[2] - c[1]
    a, mid = a / np.hypot(*a), arr(*core.centroid.coords[0])
    n = arr(-a[1], a[0])
    steep(m, Polygon([mid + a * 17 + n * 3, mid - a * 17 + n * 3, mid - a * 17 - n * 3, mid + a * 17 - n * 3]), 13.0, 14.9, 2.9, 0, PANE)
    # the round gable over its gate
    e = arr(-81.5, -90.2)
    F = Frame((*(mid + a * (30.6 if (e - mid) @ a > 0 else -30.6)), 0), (*(a if (e - mid) @ a > 0 else -a), 0))
    q = Polygon([(-5.4, -1), (5.4, -1), (5.4, 6.4), *[(5.4 * np.cos(t), 6.4 + 4.0 * np.sin(t)) for t in np.linspace(0, np.pi, 13)], (-5.4, 6.4)])
    m.relief(F, q, 2.4, 3.6, back=True)
    m.relief(F, q.difference(q.buffer(-.6)).intersection(box(-9, 5.6, 9, 12)), 3.6, 4.0)
    m.relief(F, round_top(3.4, 4.8, 0, 0, 8), 3.6, 3.68, WOOD)
    m.relief(F, round_top(3.4, 4.8, 0, 0, 8).buffer(.4).difference(round_top(3.4, 4.8, 0, 0, 8)).intersection(box(-4, 0, 4, 9)), 3.6, 3.85)
    trophy(m, F, 0, 5.7, 3.6, 2.6)
    for t in np.arange(6, 72, 9.5):
        for s in (0, 88):
            p = arr(-36.5, 9.7) + d * (12 + t if not s else min(93 + t, 128)) + w * .5
            FR.chimney(m, *p, tuple(w / 10.26), 2.2, 18.8, 22.6)
    return whole


def babylone(m, plans, site):
    """The barracks of 1935 on Rue de Babylone: yellow brick, eight storeys around a court behind railings. The street is on the -u side."""
    whole = whole_of(plans, .4)
    rows = [dict(y=1.0, high=2.0, wide=1.7, frame=0)] + [dict(y=4.3 + 3.0 * k, high=1.8, wide=1.7, frame=.1, rail=1 if k in (1, 2, 4) else 0) for k in range(6)]
    kind = dict(pitch=3.3, rows=rows, finish=OCHRE, trim=STONE, ledges=[(3.5, .3, .15), (18.6, .3, .2), (22.2, .5, .6)], base=.8, dormers=dict(kind="stone", y=.3, wide=1.5, high=1.6, z=-.2, every=1, inner=True))
    block(m, whole, site, kind, 22.7, mansard(22.7, 2.9, 1.3, .7, 5), court=None)
    F, l = between((-10.5, 2.0), (-10.5, -2.6))
    m.relief(F, box(-1.9, 0, 1.9, 3.4), .05, .12, DARK)
    m.relief(F, box(-3.6, 3.4, 3.6, 7.4).difference(box(-3.0, 4.6, -1.5, 6.8)).difference(box(1.5, 4.6, 3.0, 6.8)), .05, .35)
    m.relief(F, FR.disc(0, 5.6, 1.15, 8), .35, .5)
    m.buds(F.at([0, 5.6], .5), (.8, .8, .2), STONE)
    m.ledge(F, -4.2, 4.2, 7.4, .8, 0, 1.0)
    FR.letters(m, F, "GARDE REPUBLICAINE", 0, 7.55, .45, 1.0, finish=GOLD)
    G, l = between((-21.0, 7.4), (-21.0, -8.6))                                                            # the railing on the street
    m.block(G, -l / 2, l / 2, -.8, .7, -.25, .1)
    grille(m, G, -l / 2, l / 2, .7, 2.6, -.08)
    return whole.union(box(-21.3, -8.6, -20.9, -2.4)).union(box(-21.3, 2.0, -20.9, 7.4))


# --- The Quinze-Vingts ---------------------------------------------------------------------------------------------------------------------------------

def quinzevingts(m, plans, site):
    """The gate of the black musketeers' barracks (1699), since 1780 the hospital of the blind that Saint Louis had founded for three hundred of them. The street is on the -u side."""
    whole = whole_of(plans, .4)
    kind = lambda p, n, l: dict(bays=5, rows=[dict(y=1.3, high=2.3, wide=1.3, only=[0, 4]), dict(y=5.7, high=2.2, wide=1.3, only=[0, 4])], ledges=[(4.7, .25, .16), (9.3, .6, .55)], finish=PAINT, dormers=dict(kind="stone", y=.3, wide=1.0, high=1.3, z=-.3, only=[0, 4], inner=True)) if abs(n[0]) > .8 else PLAIN
    block(m, whole, site, kind, 9.8, hip(9.8, 13.2, 3.9), court=None)
    for a, b in (((-7.8, 7.9), (-7.7, -8.1)), ((0, -8.0), (0, 7.9))):
        F, l = between(a, b)
        q = round_top(3.3, 6.6, 0, 0, 9)
        m.relief(F, box(-3.3, -1.5, 3.3, 9.9).difference(q.union(box(-1.65, -1.6, 1.65, .1))), 0, .5)
        m.relief(F, q.intersection(box(-2, 0, 2, 3.9)), .05, .12, FS_GREEN)
        m.relief(F, q.intersection(box(-2, 3.9, 2, 7)), .05, .12, GLASS)
        m.relief(F, box(-1.65, 3.8, 1.65, 4.1), .12, .24, WOOD)
        FR.crown(m, F, "mask", 0, 6.7, 1.6, .5)
        for k in range(12):                                                                              # banded stones
            for e in (-1, 1):
                m.relief(F, box(*sorted((e * 2.45, e * 3.3))[:1], .3 + k * .75, sorted((e * 2.45, e * 3.3))[1], .92 + k * .75), .5, .62)
        m.ledge(F, -3.7, 3.7, 9.3, .6, 0, 1.0)
        pediment(m, F, 0, 9.9, 3.9, 1.7, .5, 1.0)
        m.relief(F, box(-1.6, 7.7, 1.6, 8.7), .5, .58)
        FR.letters(m, F, "QUINZE VINGTS", 0, 8.0, .36, .58)
    chimneys(m, [(-4, -6.5, (1, 0), 1.6), (-4, 6.4, (1, 0), 1.6)], 11.5, 15.4)
    return whole


from fire_stations import GATE_GREEN as FS_GREEN

# --- La Muette ----------------------------------------------------------------------------------------------------------------------------------------

ROTHSCHILD = dict(pitch=3.5, rows=[dict(y=1.1, high=3.9, wide=1.7, top="arch", fill="fine", crown="key"), dict(y=7.3, high=3.1, wide=1.5, fill="fine", crown="flat", rail=1)], ledges=[(6.3, .4, .35), (12.2, .8, .8)], quoins=.9, rough=[(1.0, 6.2, .7)], base=1.0,
    dormers=dict(kind="stone", y=.5, wide=1.2, high=1.7, z=-.3, every=1, inner=True))


def muette(m, plans, site):
    """Henri de Rothschild's mansion of 1922 in the manner of Louis XV. v points to the court of honour, -v to the garden."""
    whole = whole_of(plans, .4)
    well = box(-35.5, -8.4, -20.5, -2.6)
    mid = dict(ROTHSCHILD, bays=3, order=[(6.9, 12.1, .7, .35, "round")], dormers=None)
    parts = [(well, 8.6, FLAT, None), (box(-31.8, 2, -22.9, 9), 13.0, mansard(13.0, 3.6, 1.6, .9, 3.6), mid), (box(-31.6, -24, -22.3, -14), 13.0, mansard(13.0, 3.4, 1.6, .9, 4), lambda p, n, l: DRAWN() if n[1] < -.8 else ROTHSCHILD)]
    block(m, whole, site, ROTHSCHILD, 13.0, mansard(13.0, 3.0, 1.5, .9, 4.6), parts, court=ROTHSCHILD)
    F, l = between((-22.9, 7.75), (-31.8, 7.75))
    pediment(m, F, 0, 13.0, l / 2 + .2, 2.0, .3, 1.0)
    FR.trophy(m, F, 0, 13.1, .3, 1.5)
    # the garden front: columns before a loggia, over three arches
    F, l = between((-31.6, -22.4), (-22.3, -22.4))
    h = l / 2
    arches = [round_top(1.9, 4.3, x, .5, 7) for x in (-3.0, 0, 3.0)]
    m.relief(F, box(-h, -1.5, h, 6.6).difference(shapely.union_all(arches)), -.7, 0, back=True)
    for x, q in zip((-3.0, 0, 3.0), arches):
        FR.filling(m, F, q, x, .5, 1.9, 4.3, "fine", 0, .5)
        m.relief(F, q.buffer(.24).difference(q), 0, .1)
    slab(m, shapely.box(-31.6, -22.6, -22.3, -20.2), 6.6)
    G = between((-31.6, -20.3), (-22.3, -20.3))[0]
    FR.front(m, (-31.6, -20.3), (-22.3, -20.3), dict(bays=3, rows=[dict(y=7.0, high=3.6, wide=1.5, fill="fine", crown="round")]), 13, 6.6)
    for x in (-h + .5, -1.55, 1.55, h - .5):
        column(m, F.at([x, 6.6], -.45), .42, 5.3)
    balustrade(m, F, -h, h, 6.6, .8, -.1, 2.9)
    m.block(F, -h, h, 11.9, 13.0, -2.2, .1)
    m.ledge(F, -h - .1, h + .1, 12.6, .4, 0, .5)
    pediment(m, F, 0, 13.0, h + .3, 2.2, .3, 1.2)
    m.block(F, -13, 13, -1.5, .5, 0, 5.0)                                                                  # the terrace
    for k in range(3):
        m.block(F, -5 - .4 * k, 5 + .4 * k, -1.5, .33 - .17 * k, 5.0, 5.4 + .4 * k)
    for e in (-1, 1):
        balustrade(m, F, *sorted((e * 5.2, e * 13)), .5, .9, 4.8, 2.6)
    chimneys(m, [(-7, 15, (1, 0), 2.0), (-46, 15, (1, 0), 2.0), (-40, -15, (0, 1), 2.0), (-13, -15, (0, 1), 2.0)], 16, 20.4)
    return whole.union(box(-40, -27.4, -14, -22.0))


# --- The state's printing works ------------------------------------------------------------------------------------------------------------------------

PRESS = dict(pitch=4.7, rows=[dict(y=.9, high=2.5, wide=3.3, fill="iron", frame=0), dict(y=4.7, high=3.0, wide=3.3, fill="iron", frame=.12), dict(y=8.7, high=2.8, wide=3.3, fill="iron", frame=.12), dict(y=12.6, high=2.6, wide=3.3, top="seg", fill="iron", frame=.12), dict(y=16.6, high=1.6, wide=2.9, frame=0)],
    order=[(3.9, 15.4, .95, .35, "strip")], ledges=[(3.7, .35, .3), (15.6, .55, .5), (18.7, .35, .3)], finish=OCHRE, trim=BRICK)


def imprimerie(m, plans, site):
    """The state printed its laws, bonds and exams here from 1921 to 2005: four storeys of brick with wide windows around a hall for the presses. The Rue de la Convention lies across a garden on the +u side."""
    whole = whole_of(plans, .5)
    whole = shapely.union_all([Polygon(g.exterior) for g in shapely.get_parts(whole)])
    inner = Polygon([(-24.5, -33), (-24.5, 33), (-96, 28), (-99.5, -33)])
    ring = whole.difference(inner)
    base = lambda p, n, l: PRESS
    block(m, ring, site, base, 19.0, FLAT, court=PRESS)
    for a, b, n in FR_walls(whole):                                                                       # its foot is red
        F, l = between(a, b)
        if l > 3:
            k = max(1, int(round(l / 4.7)))
            for x in (np.arange(k + 1)) * l / k - l / 2:
                x0, x1 = max(x - .66, -l / 2), min(x + .66, l / 2)
                m.relief(F, box(x0, -1.5, x1, 3.7), .02, .4, BRICK)
            m.relief(F, box(-l / 2, -1.5, l / 2, .85), .02, .16, BRICK)
    hall = Polygon([(-29, -26), (-29, 26), (-90, 24), (-93, -26)])
    block(m, hall, HM.Site([], {}), dict(pitch=5, rows=[dict(y=3, high=3.6, wide=3.6, fill="iron", frame=0)], ledges=[(8.4, .3, .3)], finish=OCHRE, trim=BRICK), 9.0, None, court=None)
    slab(m, hall, 9.0, LEAD)
    for u in np.arange(-88, -30, 6.0):                                                                     # the saw teeth over the presses
        q = [arr(u, -25, 9.0), arr(u + 5.6, -25, 9.0), arr(u + 5.6, 23.5, 9.0), arr(u, 23.5, 9.0)]
        t = UP * 2.6
        plane(m, [q[1], q[2], q[3] + t, q[0] + t], LEAD)
        plane(m, [q[3], q[0], q[0] + t, q[3] + t], PANE)
        m.quads([[q[0], q[1], q[0] + t, q[0] + t]], [arr(0, -1, 0)], LEAD)
        m.quads([[q[2], q[3], q[3] + t, q[3] + t]], [arr(0, 1, 0)], LEAD)
    F, l = between((.1, -24.6), (.1, 24.6))
    m.block(F, -4.2, 4.2, -1.5, .9, 0, 3.0)
    for k in range(4):
        m.block(F, -4.6, 4.6, -1.5, .7 - .22 * k, 3.0, 3.4 + .4 * k)
    m.relief(F, box(-1.3, .9, 1.3, 3.9), .4, .46, WOOD)
    m.relief(F, box(-2.0, .9, 2.0, 4.8).difference(box(-1.3, .8, 1.3, 3.9)), .02, .5)
    FR.letters(m, F, "IMPRIMERIE NATIONALE", 0, 16.75, .9, .36)
    G, l = between((43.4, -46), (43.4, 46))
    for x0, x1 in ((-46, -4), (4, 46)):
        m.block(G, x0, x1, -1.2, .8, -.25, .15)
        grille(m, G, x0, x1, .8, 2.0, -.05)
    for x in (-4.2, 4.2):
        m.block(G, x - .45, x + .45, -1.2, 3.4, -.5, .4)
    return whole.union(box(43.1, -46, 43.6, -3.8)).union(box(43.1, 3.8, 43.6, 46)).union(box(0, -4.6, 4.6, 4.6))


# --- The prison ------------------------------------------------------------------------------------------------------------------------------------------

def sante(m, plans, site):
    """The prison of 1867 between Boulevard Arago and Rue Jean-Dolent. All that one sees of it is a wall of rubble, 8 m high, with a sentry box at the corners. u points along the frame of the map (east)."""
    ring = Polygon([(-114, -9), (106, -77), (124.5, 80), (-111, 71.5)])
    p = np.array(shapely.geometry.polygon.orient(ring, 1.0).exterior.coords)
    top = 7.6
    for a, b in zip(p[:-1], p[1:]):
        F, l = between(a, b)
        m.relief(F, box(-l / 2, -2, l / 2, top), -.9, 0, ROCK, back=True)
        m.relief(F, box(-l / 2, -2, l / 2, .9), 0, .12, ROCK)
        m.block(F, -l / 2 - .1, l / 2 + .1, top, top + .45, -1.1, .2)
        n = int(l / 9)
        for x in (np.arange(n + 1)) * l / n - l / 2:
            m.relief(F, box(max(x - .5, -l / 2), .9, min(x + .5, l / 2), top), 0, .08, ROCK)
    # behind it, plain wings like the arms of a star (their plan is the register's, all else made up)
    whole = whole_of(plans, .6)
    cells = dict(pitch=3.4, rows=[dict(y=9.4, high=1.0, wide=1.1, fill="blind", frame=0)], ledges=[(11.6, .5, .5)], finish=ROCK)
    block(m, whole.intersection(ring.buffer(-3)), HM.Site([], {}), cells, 12.2, hip(12.2, 14.6, 5.5), court=None)
    F, l = between((106.0, -77.0), (124.5, 80.0))                                                          # the gate on Rue de la Santé
    arch_wall(m, F, 2, 3.4, 5.0, 9.6, 5.5, .6, 1.6, FS_GREEN)
    m.ledge(F, -3.6, 7.6, 8.8, .5, .5, .5)
    pediment(m, F, 2, 9.6, 5.6, 1.7, .6, 1.2)
    return ring


from monuments_north_east import RUBBLE as ROCK

#       place, direction of u, height of its ground, ids of the houses it replaces
PLACES = {
    "salp_front": (653380.5, 6860141.9, 114.2, 36.62, ("0000000241933018", "0000000241916385")),
    "stlouis": (653449.2, 6863908.3, -132.0, 39.44, ("0000000240755376",)),
    "lariboisiere": (652479.4, 6864870.3, -100.9, 56.06, ("0000000316911338", "0000000245178374", "0000000245178500")),
    "recollets": (653114.2, 6864171.0, 70.1, 43.92, ("0000000245198157",)),
    "gobelins": (652493.4, 6859627.8, 25.4, 45.34, ("0000000241908954",)),
    "hallepierre": (651928.9, 6865139.7, -92.5, 72.58, ("0000000245181599", "0000000245181598")),
    "verines": (653314.5, 6863337.2, -132.4, 36.13, ("0000000245187933",)),
    "celestins": (653268.6, 6861429.4, 113.9, 34.6, ("0000000245196974", "0000000245197028", "0000000245196973", "0000000245196975", "0000000245196976", "0000000245196982", "0000000245197013", "0000000245197030", "0000000245196979", "0000000245196980", "0000000245196931", "0000000245196932")),
    "babylone": (649956.5, 6861490.5, -81.4, 36.0, ("0000000241926184",)),
    "quinzevingts": (653930.2, 6861424.2, -115.4, 34.5, ("0000000240742053",)),
    "muette": (646369.8, 6862616.3, -146.1, 53.29, ("0000000245163185",)),
    "imprimerie": (647229.7, 6860774.4, -125.7, 31.75, ("0000000241918382", "0000000253238175", "0000000241917000", "0000000241917388")),
    "sante": (651534.0, 6859517.0, 0.0, 49.2, ("0000002005907851",))}


def build(name, homes, survey, part=None):
    return HM.sited(PLACES[name], globals()[name], homes, survey, part)
