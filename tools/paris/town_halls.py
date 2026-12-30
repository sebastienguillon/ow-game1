"""Town halls for bake.py: sixteen of the arrondissements' and seven of the towns around the city (that of the 5th is in latin.py).

They are relatives: two or three storeys, a pavilion in the middle with a clock, and a bell under a small dome on its roof. `clock` and `bell` draw those.
Ground plans from the register, heights from the laser scan, storeys and bays from photos. Local coordinates (m): u points out of the front named in PLACES, v to the left of whoever comes out of it, z up.
"""
import numpy as np
import shapely
from shapely.geometry import Point, Polygon, box

import fronts as FR
import louvre as LV
import mansions as HM
import ministries as MY
from churches import between, column, pediment, round_top
from fronts import figure, grille, slab, steep, trophy
from hospitals import arch_wall
from louvre import PAINT, balustrade
from mansions import COURT, FLAT, PLAIN, block, chimneys, hip, mansard, whole_of
from ministries import DRAWN
from monuments_east import BRICK
from monuments_trades import canopy
from monuments_west import PANE
from notre_dame import DARK, GLASS, IRON, LEAD, STONE, WOOD, Frame
from palaces import VERDIGRIS

USES = (FR, HM, MY)
arr = lambda *q: np.array(q, float)
DORMERS = dict(kind="stone", y=.4, wide=1.3, high=1.8, z=-.3, every=1, inner=True)
ROUNDS = dict(kind="round", y=.7, wide=1.0, high=1.4, z=-.4, every=1, inner=True)


def bell(m, u, v, y, r=1.3, high=6.0, finish=LEAD, sides=8, foot=0.0):
    """A small open turret with a bell under a dome and a spike: `high` up to the foot of the spike; foot: a solid base of this height below."""
    at = (u, v, y)
    if foot:
        m.lathe(at, [(r * 1.5, -.6), (r * 1.4, foot * .7), (r * 1.25, foot)], sides, finish)
    b = foot
    m.lathe((u, v, y + b), [(r * 1.35, -.1), (r * 1.35, .25), (r * 1.12, .35), (r * 1.12, .9), (0, .9)], sides, finish)
    h = high * .42
    for k in range(sides):
        a = (k + .5) * 2 * np.pi / sides
        F = Frame((u, v, y + b + .9), (np.cos(a), np.sin(a), 0))
        m.block(F, -.13 * r, .13 * r, 0, h, r * .72, r * .98, finish)
    m.lathe((u, v, y + b + .9), [(.42 * r, h * .35), (.38 * r, h * .6), (.2 * r, h * .8), (0, h * .82)], 8, IRON)
    m.lathe((u, v, y + b + .9 + h), [(r * .9, -.02), (r * 1.3, .1), (r * 1.3, .32), (r * 1.02, .45), (r * .95, high * .14), (r * .62, high * .24), (r * .22, high * .3), (r * .16, high * .38), (.05, high * .42), (.04, high * .42 + 1.8), (0, high * .42 + 1.85)], sides, finish)


def clock(m, F, x, y, w, high, z=0.0, crown="gable", deep=1.6, r=None, finish=STONE):
    """The stone frame of a clock above the eaves."""
    r = r or w * .27
    m.relief(F, box(x - w / 2, y, x + w / 2, y + high), z - deep, z, finish, back=True)
    for e in (-1, 1):
        LV.pilaster(m, F.moved(z=z), x + e * (w / 2 - .22), .42, y, y + high, .2)
        q = Polygon([(x + e * w / 2, y), (x + e * (w / 2 + high * .42), y), (x + e * (w / 2 + high * .3), y + high * .22), (x + e * (w / 2 + high * .1), y + high * .4), (x + e * w / 2, y + high * .8)])
        m.relief(F, q if e > 0 else shapely.geometry.polygon.orient(q), z - .5, z - .1, finish, back=True)
    m.ledge(F, x - w / 2 - .25, x + w / 2 + .25, y + high, .35, z, .4)
    FR.dial(m, F, x, y + high * .5, r, z + .02)
    if crown == "gable":
        pediment(m, F, x, y + high + .3, w / 2 + .3, w * .24, z + .2, deep * .8)
    elif crown == "round":
        q = FR.segment(w + .5, w * .3, w * .3, x, y + high + .32)
        m.relief(F, q, z - deep, z + .2, finish, back=True)
        trophy(m, F, x, y + high + .3, z + .2, w * .3)


def merged(whole, *boxes):
    return shapely.union_all([whole, *boxes]).buffer(0)


# --- In the city -------------------------------------------------------------------------------------------------------------------------------------

def mairie3(m, plans, site):
    """The third (1867), a court behind railings before the Square du Temple."""
    whole = merged(whole_of(plans, .7), box(-20, 17.8, -16.0, 30.8))
    kind = dict(pitch=3.7, rows=[dict(y=1.0, high=3.0, wide=1.6, top="arch", fill="fine", crown="key"), dict(y=5.9, high=2.8, wide=1.45, crown="flat"), dict(y=10.3, high=2.2, wide=1.4)], rough=[(.3, 5.0, .75)], ledges=[(5.0, .35, .28), (9.6, .22, .16), (13.6, .7, .7)], dormers=DORMERS)
    mid = dict(bays=1, rows=[dict(y=.2, high=4.8, wide=2.6, top="arch", fill="gate", crown="mask"), dict(y=7.0, high=4.6, wide=2.2, crown="gable", rail=2, out=.9)], order=[(5.9, 14.4, .95, .6, "two")], ledges=[(5.0, .6, .5), (14.6, 1.0, .9)], rough=[(.3, 4.9, .75)])
    block(m, whole, site, kind, 14.4, mansard(14.4, 3.6, 1.5, 1.2, 5), [(box(-34, 17.7, -15.9, 30.9), 16.0, None, lambda p, n, l: mid if n[0] > .8 else kind)], court=kind)
    steep(m, box(-32.8, 18.2, -16.6, 30.4), 16.0, 22.8, 4.4, .8)
    F, l = between((-16.0, 17.8), (-16.0, 30.8))
    clock(m, F, 0, 16.0, 3.6, 3.9, .1, "round", 2.4)
    G, l = between((-.8, 8.4), (-.8, 40.9))
    for x0, x1 in ((-l / 2, -3.2), (3.2, l / 2)):
        m.block(G, x0, x1, -1, .8, -.25, .15)
        grille(m, G, x0, x1, .8, 2.7, -.05)
    for x in (-3.2, 3.2):
        m.block(G, x - .45, x + .45, -1, 4.0, -.5, .4)
    chimneys(m, [(-8, 1, (1, 0), 2.0), (-24, 2, (1, 0), 2.0), (-8, 47, (1, 0), 2.0), (-24, 47, (1, 0), 2.0)], 17, 21.6)
    return whole.union(box(-1.05, 8.4, -.65, 21.3)).union(box(-1.05, 27.9, -.65, 40.9))


def mairie4(m, plans, site):
    whole = merged(whole_of(plans, .6), box(-4, -23.1, .7, -10.4))
    kind = dict(pitch=3.75, rows=[dict(y=1.0, high=3.2, wide=1.7, top="arch", fill="fine", crown="key"), dict(y=6.2, high=2.7, wide=1.45, crown="flat"), dict(y=10.6, high=2.4, wide=1.4)], rough=[(.3, 5.2, .75)], ledges=[(5.3, .4, .3), (9.9, .22, .16), (14.4, .7, .7)], quoins=.8, dormers=ROUNDS)
    mid = dict(bays=3, rows=[dict(y=.2, high=4.6, wide=2.4, top="arch", fill="door"), dict(y=7.0, high=5.4, wide=2.3, top="arch", fill="fine", crown="key", rail=1)], order=[(-.2, 5.6, .8, .5, "round"), (6.6, 13.8, .75, .45, "round")], ledges=[(5.5, .6, .7), (14.0, 1.0, 1.0)], rough=[(.3, 5.3, .75)])
    block(m, whole, site, kind, 15.2, mansard(15.2, 3.6, 1.5, 1.2, 6), [(box(-13, -23.2, 2, -10.3), 15.4, None, lambda p, n, l: mid if n[0] > .8 else PLAIN)], court=COURT)
    steep(m, box(-12.6, -22.4, -.6, -11.1), 15.4, 20.8, 2.6, .8)
    F, l = between((.7, -23.1), (.7, -10.4))
    clock(m, F, 0, 15.4, 6.6, 4.4, -.4, "round", 2.2, 1.0)
    chimneys(m, [(-22, 0, (0, 1), 2.2), (-40, 0, (0, 1), 2.2), (-20, -31, (0, 1), 2.2), (-36, -31, (0, 1), 2.2), (-48, -16, (1, 0), 2.2)], 18, 22.6)
    return whole


def mairie6(m, plans, site):
    whole = whole_of(plans, .7)
    kind = dict(pitch=4.3, rows=[dict(y=1.6, high=3.1, wide=1.5, twin=True), dict(y=8.0, high=3.3, wide=1.5, twin=True, crown="flat")], ledges=[(6.3, .45, .35), (13.3, .3, .2), (14.9, .7, .7)], base=1.0, rough=[(.3, 6.0, 1.0)], order=[(7.0, 13.2, .55, .12, "flat")])
    mid = dict(bays=3, rows=[dict(y=.1, high=5.2, wide=2.5, top="arch", fill="gate", crown="key"), dict(y=8.0, high=3.5, wide=1.9, fill="cross", crown="gable")], ledges=[(6.3, .45, .45), (13.3, .4, .3), (14.9, .8, .9)], rough=[(.3, 6.0, 1.0)], order=[(6.8, 13.2, .75, .3, "two")])
    block(m, whole, site, lambda p, n, l: kind, 15.4, hip(15.4, 19.8, 7), [(box(-10, -14.2, 1, -2.7), 15.6, FLAT, lambda p, n, l: mid if n[0] > .8 else PLAIN)], court=dict(COURT, rows=[dict(y=1.4, high=3.0, wide=1.4), dict(y=7.8, high=3.0, wide=1.4)]))
    F, l = between((.05, -14.2), (.05, -2.7))
    m.relief(F, box(-3.0, 15.6, 3.0, 17.3), -1.8, -.1, back=True)
    clock(m, F, 0, 17.3, 2.7, 2.7, -.2, "none", 2.2, .85)
    bell(m, -1.3, -8.45, 20.4, .95, 4.4)
    chimneys(m, [(-9, v, (1, 0), 2.0) for v in (-34, -25, 4, 13)] + [(-43, v, (1, 0), 2.0) for v in (-30, -10, 12)], 17.5, 22.0)
    return whole


def mairie7(m, plans, site):
    """The Hôtel de Villars: a portal on Rue de Grenelle, a court, and the long front with the clock."""
    whole = whole_of(plans, .6)
    street = dict(pitch=4.6, rows=[dict(y=1.2, high=2.7, wide=1.5, crown="flat")], ledges=[(5.0, .3, .2), (7.2, .6, .5)], rough=[(.3, 4.9, .65)])
    kind = dict(pitch=3.4, rows=[dict(y=1.0, high=3.2, wide=1.6, fill="fine"), dict(y=6.6, high=3.0, wide=1.55, fill="fine")], ledges=[(5.5, .3, .2), (11.6, .7, .65)], quoins=.8, rail=.8, dormers=dict(DORMERS, every=1, z=-.9))
    parts = [(box(-60, 14.0, -30.4, 64), 12.4, mansard(12.4, 3.8, 1.5, 1.6, 8), kind), (box(-60, -15.6, -37.2, 14.0), 12.4, mansard(12.4, 3.8, 1.5, 1.4, 8), kind)]
    block(m, whole, site, street, 7.9, hip(7.9, 10.2, 5), parts, court=lambda p, n, l: kind if p[0] < -30 else street, gates=[((.1, 32.1), 3.2, 5.6, "gate")])
    F, l = between((.2, 26.8), (.2, 37.4))
    arch_wall(m, F, 0, 3.3, 5.8, 8.6, 3.6, .75, 1.0)
    for x in (-2.9, 2.9):
        m.block(F, x - .75, x + .75, -1, 1.0, .5, 1.95)
        column(m, F.at([x, 1.0], 1.2), .45, 6.4)
    m.block(F, -3.9, 3.9, 7.4, 8.2, 0, 1.8)
    m.block(F, -4.3, 4.3, 8.2, 8.6, 0, 2.3)
    FR.letters(m, F, "MAIRIE DU VII ARROND", 0, 6.55, .42, .75)
    G, l = between((-31.4, 30.4), (-31.4, 38.1))
    clock(m, G, 0, 12.4, 3.6, 2.9, .3, "round", 2.0, .85)
    m.relief(G, box(-1.2, 0, 1.2, 3.8), .1, .18, WOOD)
    m.relief(G, box(-1.8, 0, 1.8, 4.5).difference(box(-1.2, -.1, 1.2, 3.8)), .02, .22)
    chimneys(m, [(-40.5, v, (0, 1), 2.4) for v in (20, 28, 42, 49, 57)], 16, 21.4)
    return whole


def mairie9(m, plans, site):
    """The Hôtel d'Augny (1752), later the house of a banker who loved the opera. Its front bows out to the court."""
    whole = whole_of(plans, .4)
    kind = dict(pitch=3.3, rows=[dict(y=.9, high=3.4, wide=1.6, top="seg", fill="fine", crown="key"), dict(y=6.4, high=3.2, wide=1.5, top="seg", fill="fine", crown="mask", rail=1)], ledges=[(5.2, .35, .25), (11.6, .7, .65)], quoins=.7, dormers=dict(DORMERS, every=2))
    block(m, whole, site, kind, 12.2, mansard(12.2, 3.4, 1.4, 1.0, 5), court=kind)
    chimneys(m, [(-12, -3, (1, 0), 2.2), (-25, -3, (1, 0), 2.2), (-12, 28, (1, 0), 2.2), (-39, -4, (1, 0), 2.2), (-39, 23, (1, 0), 2.2)], 15.4, 19.8)
    return whole


def mairie10(m, plans, site):
    """The tenth (1896): the Hôtel de Ville in small, with a hall under glass inside."""
    whole = whole_of(plans, .9)
    kind = dict(pitch=3.9, rows=[dict(y=1.6, high=3.2, wide=1.7, fill="cross"), dict(y=7.6, high=4.4, wide=1.9, fill="cross", crown="round"), dict(y=13.9, high=2.2, wide=1.6, fill="cross")], rough=[(.4, 6.2, .8)], order=[(7.2, 12.8, .55, .3, "round")], ledges=[(6.4, .6, .5), (12.9, .5, .4), (17.4, .9, .9)], base=1.2, quoins=.9,
        dormers=dict(kind="stone", y=.4, wide=1.7, high=2.7, z=-.3, every=1, inner=True))
    middle = dict(bays=5, rows=[dict(y=1.0, high=4.9, wide=2.5, top="arch", fill="gate", crown="mask"), dict(y=7.6, high=4.8, wide=2.3, fill="cross", crown="flat", rail=2, out=.9)], rough=[(.4, 6.2, .8)], order=[(7.2, 13.0, .8, .6, "round")], ledges=[(6.4, .6, .8), (13.1, .9, .9), (17.4, .8, .8)],
        between=[dict(kind="disc", y=14.2, high=1.6, wide=1.6)], dormers=dict(kind="stone", y=.4, wide=1.9, high=2.9, z=-.3, only=[0, 4]))
    towers = [(whole.intersection(box(-9.5, a, 3, b)), 19.6, [(.4, 19.9), (3.4, 26.4), (4.3, 27.2)], dict(kind, bays=2, rows=[*kind["rows"], dict(y=17.9, high=1.3, wide=1.2)], ledges=[(6.4, .6, .5), (12.9, .5, .4), (18.8, .9, .9)])) for a, b in ((-17, -7.0), (17.4, 31))]
    block(m, whole, site, lambda p, n, l: middle if n[0] > .8 and p[0] > -4 else kind, 18.0, [(.4, 18.3), (4.2, 25.2), (6.5, 26.2), (12.5, 27.0)], towers, court=None)
    core = Polygon([(-15, -2), (-15, 20), (-36, 25), (-41, 6), (-36, -1)])
    steep(m, core, 26.8, 31.8, 7, 0, LEAD)
    F, l = between((-.05, -6.8), (-.05, 17.2))
    m.block(F, -9.5, 9.5, -1.5, 1.0, 0, 3.4)
    for k in range(5):
        m.block(F, -10 - .35 * k, 10 + .35 * k, -1.5, .82 - .19 * k, 3.4, 3.8 + .38 * k)
    clock(m, F, 0, 18.2, 4.0, 4.2, .1, "round", 2.6, 1.15)
    figure(m, F, 0, 24.0, -.6, 2.4, "marianne")
    # the lantern, thin as a needle
    c = (-6.0, 5.2)
    bell(m, *c, 25.4, 1.45, 7.0, LEAD, 8, 1.6)
    m.lathe((*c, 34.2), [(.9, -.4), (.75, 1.6), (1.0, 1.8), (.45, 2.3), (.35, 4.0), (.12, 5.0), (.05, 8.0), (0, 8.1)], 8, LEAD)
    for v in (-12, 23):
        for u in (-1, -9):
            FR.chimney(m, u - 1, v, (0, 1), 1.8, 21, 29.6)
    return whole.union(box(0, -4.5, 5.2, 15))


def mairie11(m, plans, site):
    """The eleventh (1865) on what is now Place Léon-Blum: a pavilion with three arches, and long wings along two streets."""
    whole = merged(whole_of(plans, .6), box(-3, -8.0, .55, 8.0))
    kind = dict(pitch=3.65, rows=[dict(y=.9, high=2.8, wide=1.4), dict(y=4.9, high=2.4, wide=1.4), dict(y=9.4, high=2.8, wide=1.4, crown="flat"), dict(y=14.2, high=2.2, wide=1.35)], rough=[(.3, 8.2, .85)], ledges=[(8.4, .45, .35), (13.4, .25, .18), (17.6, .7, .7)], dormers=DORMERS)
    ends = dict(bays=1, rows=[dict(y=1.0, high=2.8, wide=1.5), dict(y=5.0, high=2.2, wide=1.5), dict(y=9.4, high=4.0, wide=1.7, crown="gable", rail=1), dict(y=15.6, high=2.0, wide=1.4)], rough=[(.3, 8.2, .85)], ledges=[(8.4, .45, .35), (14.6, .3, .2), (19.0, 1.0, 1.0)], quoins=1.0)
    mid = dict(bays=3, rows=[dict(y=.2, high=7.2, wide=3.0, top="arch", fill="iron", crown="mask"), dict(y=9.2, high=5.6, wide=2.3, top="arch", fill="fine", crown="key", rail=2, out=.9)], rough=[(.3, 8.2, .85)], order=[(9.0, 18.0, .85, .5, "round")], ledges=[(8.4, .5, .8), (18.2, .5, .5), (19.0, 1.0, 1.0)], between=[dict(kind="disc", y=16.2, high=1.3, wide=1.3)])
    head = whole.intersection(box(-17.9, -20, 2, 20))
    block(m, whole, site, kind, 18.4, mansard(18.4, 3.2, 1.5, .9, 5), [(head, 20.0, [(.4, 20.3), (4.4, 25.4), (6.5, 26.0)], lambda p, n, l: mid if n[0] > .8 and abs(p[1]) < 5 else ends if n[0] > .8 else kind)], court=COURT)
    F, l = between((.55, -8), (.55, 8))
    clock(m, F, 0, 20.0, 3.8, 3.4, -.2, "round", 2.6, 1.0)
    bell(m, -7.5, 0, 25.6, 1.35, 6.4, foot=1.2)
    chimneys(m, [(-3.5, -10.5, (1, 0), 2.6), (-3.5, 10.5, (1, 0), 2.6), (-13, -11, (1, 0), 2.6), (-13, 11, (1, 0), 2.6)], 21, 29)
    chimneys(m, [(u, v, (1, 0), 2.0) for u in (-26, -38) for v in (-18, 18)], 20, 24.6)
    return whole


def mairie12(m, plans, site):
    """The twelfth (1876) in its garden on Avenue Daumesnil: stone with lozenges of brick. +v is the side of its front."""
    whole = whole_of(plans, .7)
    kind = dict(pitch=3.8, rows=[dict(y=1.2, high=2.9, wide=1.8, fill="cross", crown="flat"), dict(y=6.0, high=2.8, wide=1.8, fill="cross", crown="flat")], ledges=[(4.9, .35, .25), (5.4, .2, .15), (10.9, .7, .65)], base=1.0, quoins=.8, chains=.5, finish=STONE,
        dormers=dict(kind="stone", y=.4, wide=1.6, high=2.4, z=-.3, every=1, inner=True))
    # the tower of the front, squared
    a, b = arr(-19.0, 27.0), arr(-27.0, 30.0)
    c = (a + b) / 2
    t = (b - a) / np.hypot(*(b - a))
    n = arr(.35, .937)
    sq = Polygon([c + t * 4.6 + n * 4.2, c - t * 4.6 + n * 4.2, c - t * 4.6 - n * 7, c + t * 4.6 - n * 7])
    corners = [(box(-10.4, 12.7, 1, 21.4), 11.8, [(.4, 12.1), (2.6, 17.6), (3.8, 18.6)], kind), (box(-10.4, -19, 1, -12.8), 11.8, [(.4, 12.1), (2.3, 17.4), (2.9, 18.0)], kind), (Polygon([(-41.0, 32), (-47.6, 36.6), (-52.2, 30.6), (-45, 26)]), 11.8, [(.4, 12.1), (2.4, 17.6), (3.2, 18.4)], kind)]
    mid = lambda p, nn, l: dict(bays=1, rows=[dict(y=.4, high=4.4, wide=3.0, top="arch", fill="gate", crown="mask"), dict(y=6.6, high=3.8, wide=3.2, fill="cross", crown="flat", rail=2, out=.8)], ledges=[(5.3, .5, .6), (11.2, .5, .4), (14.2, .8, .8)], rough=[(.3, 5.0, .75)], order=[(6.2, 11.0, .5, .3, "round")]) if nn @ n > .9 else kind
    block(m, merged(whole, sq), site, kind, 11.8, mansard(11.8, 4.6, 1.8, 1.2, 5), [(sq, 14.8, None, mid), *corners], court=dict(COURT, finish=STONE))
    steep(m, sq.buffer(-.3), 14.8, 23.0, 2.9, .5)
    F = Frame((*(c + n * 4.2), 0), (*n, 0))
    for e in (-1, 1):
        FR.niche(m, F, e * 3.35, 6.9, 1.3, 3.2, .05, luck=2 + e)
    clock(m, F, 0, 14.8, 3.2, 3.4, -.3, "round", 2.6, 1.0)
    p = c - n * 1.4
    bell(m, *p, 23.0, 1.5, 7.4, LEAD, 8, 1.4)
    # lozenges between the windows of the long front
    for (x0, y0), (x1, y1) in (((-5.6, 20.8), (-18.4, 25.4)), ((-28.4, 28.9), (-41.0, 33.3)), ((.05, -12.0), (.05, 12.0))):
        G, l = between((x0, y0), (x1, y1))
        k = max(1, int(round(l / 3.8)))
        for x in np.arange(k + 1) * l / k - l / 2:
            for y in (2.6, 7.4):
                q = Polygon([(x - .5, y), (x, y - 1.0), (x + .5, y), (x, y + 1.0)]).intersection(box(-l / 2 + .1, 0, l / 2 - .1, 20))
                if q.area > .1:
                    m.relief(G, q, .02, .1, BRICK)
    chimneys(m, [(-10, 19.4, (1, 0), 1.8), (-34, 27, (1, 0), 1.8), (-6, 3, (1, 0), 1.8), (-60, 0, (0, 1), 1.8)], 15.5, 20.6)
    return whole


def mairie13(m, plans, site):
    """The thirteenth (1877) on Place d'Italie, a trapeze between three streets."""
    whole = merged(whole_of(plans, .8), box(-6, -15.2, .5, 24.2))
    kind = dict(pitch=3.9, rows=[dict(y=1.0, high=3.2, wide=1.6, top="seg"), dict(y=6.4, high=3.0, wide=1.5, crown="flat")], ledges=[(5.2, .35, .28), (11.6, .7, .65)], rough=[(.3, 5.0, .8)], quoins=.9, dormers=dict(DORMERS, every=2))
    head = dict(bays=7, rows=[dict(y=.6, high=4.0, wide=2.0, top="arch", fill="fine", crown="key"), dict(y=6.9, high=4.6, wide=1.9, fill="cross", crown="gable", rail=1), dict(y=13.4, high=2.4, wide=1.6)], rough=[(.3, 5.6, .8)], order=[(6.4, 12.4, .6, .22, "flat")], ledges=[(5.7, .5, .5), (12.5, .4, .3), (17.0, .9, .9)], quoins=1.0,
        dormers=dict(DORMERS, wide=1.5, high=2.2))
    back = dict(kind, rows=[*kind["rows"], dict(y=11.6, high=2.8, wide=1.5), dict(y=15.8, high=1.8, wide=1.4)], ledges=[(5.2, .35, .28), (10.8, .25, .2), (18.6, .7, .7)])
    block(m, whole, site, kind, 12.4, hip(12.4, 15.2, 6), [(box(-20, -15.3, 2, 24.4).intersection(whole), 17.6, mansard(17.6, 4.4, 1.8, 1.0, 6), head), (box(-60, -40, -42.2, 50).intersection(whole), 19.2, mansard(19.2, 4.6, 1.8, 1.2, 6), back)], court=COURT)
    F, l = between((.5, -15.2), (.5, 24.2))
    clock(m, F, 0, 17.6, 3.6, 4.2, .1, "round", 2.6, 1.05)
    bell(m, -2.0, 4.5, 22.2, 1.3, 6.0, foot=.6)
    chimneys(m, [(-16, v, (1, 0), 2.4) for v in (-12, 20)] + [(-9, v, (0, 1), 2.4) for v in (-9, 15)], 20, 26)
    return whole


def mairie14(m, plans, site):
    """The fourteenth (1889) behind the garden of Place Ferdinand-Brunot."""
    whole = merged(whole_of(plans, .7), box(-6, -15.2, 1.1, -7.4))
    kind = dict(pitch=3.6, rows=[dict(y=1.0, high=2.8, wide=1.5, top="seg"), dict(y=5.8, high=3.0, wide=1.5, top="arch", fill="fine", crown="key"), dict(y=10.2, high=1.4, wide=1.2)], ledges=[(4.8, .35, .28), (12.4, .7, .65)], quoins=.8, rough=[(.3, 4.7, .85)], dormers=ROUNDS)
    ends = dict(kind, rows=[*kind["rows"][:2], dict(y=10.4, high=2.4, wide=1.4, crown="flat")], ledges=[(4.8, .35, .28), (14.0, .8, .75)])
    mid = dict(bays=1, rows=[dict(y=.1, high=4.0, wide=2.6, top="arch", fill="gate", crown="key"), dict(y=5.8, high=6.0, wide=3.4, top="arch", fill="fine", crown="mask", rail=2, out=.8)], ledges=[(4.8, .5, .5), (13.4, .9, .9)], order=[(5.2, 13.2, .8, .4, "flat")], rough=[(.3, 4.7, .85)])
    block(m, whole, site, kind, 13.0, mansard(13.0, 3.6, 1.6, 1.0, 6), [(box(-23.6, 8.0, 3, 18).intersection(whole), 14.8, [(.4, 15.1), (2.9, 19.6), (4.0, 20.4)], ends), (box(-24.5, -40.5, 3, -30.9).intersection(whole), 14.8, [(.4, 15.1), (2.9, 19.6), (4.0, 20.4)], ends), (box(-9, -15.3, 3, -7.3), 14.4, None, lambda p, n, l: mid if n[0] > .8 else PLAIN)], court=COURT)
    sq = box(-7.4, -15.1, .9, -7.5)
    F, l = between((1.1, -15.2), (1.1, -7.4))
    clock(m, F, 0, 14.4, 2.8, 2.7, .3, "gable", 3.0, .85)
    steep(m, sq, 14.4, 23.6, 2.6, .5, bulge=((0, 0), (.45, .3), (.8, .72), (1, 1)))
    bell(m, -3.25, -11.3, 23.6, 1.15, 5.6)
    chimneys(m, [(-9, 13, (1, 0), 2.0), (-9, -35, (1, 0), 2.0), (-9, 0, (1, 0), 2.0), (-9, -22, (1, 0), 2.0)], 17, 22.4)
    return whole


def mairie15(m, plans, site):
    """The fifteenth (1876): two wings and a pavilion around a square."""
    whole = merged(whole_of(plans, .6), box(-24, -37.0, -17.9, -26.7))
    kind = dict(pitch=3.8, rows=[dict(y=1.0, high=3.0, wide=1.6, top="arch", fill="fine", crown="key"), dict(y=6.0, high=2.8, wide=1.45, crown="flat"), dict(y=10.4, high=2.3, wide=1.4)], ledges=[(4.9, .4, .3), (9.8, .22, .16), (13.8, .7, .7)], rough=[(.3, 4.8, .85)], quoins=.9, dormers=ROUNDS)
    mid = dict(bays=3, rows=[dict(y=.2, high=4.2, wide=2.0, top="arch", fill="gate", crown="key"), dict(y=6.4, high=5.4, wide=1.9, fill="cross", rail=2, out=.8), dict(y=13.6, high=1.8, wide=1.5)], order=[(5.4, 12.6, .75, .5, "round")], ledges=[(4.9, .4, .7), (12.8, .5, .5), (17.4, .9, .9)], rough=[(.3, 4.8, .85)])
    block(m, whole, site, kind, 14.4, mansard(14.4, 3.2, 1.5, .9, 5.5), [(box(-36.6, -37.1, -17.8, -26.6), 18.0, None, lambda p, n, l: mid if n[0] > .8 else kind)], court=kind)
    sq = box(-34, -36.7, -18.4, -27.0)
    F, l = between((-17.9, -37.0), (-17.9, -26.7))
    clock(m, F, 0, 18.0, 2.8, 2.8, .3, "gable", 3.0, .9)
    steep(m, sq, 18.0, 23.4, 4.0, .6)
    bell(m, -26, -31.85, 23.0, 1.25, 6.2, foot=.8)
    chimneys(m, [(-12, 0, (1, 0), 2.0), (-27, 0, (1, 0), 2.0), (-12, -61, (1, 0), 2.0), (-27, -60, (1, 0), 2.0), (-29, -48, (0, 1), 2.0), (-29, -16, (0, 1), 2.0)], 17, 21.8)
    return whole


def mairie16(m, plans, site):
    """The sixteenth (1877) on Avenue Henri-Martin; four women stand on its ledge: Law, Work, Charity and Education."""
    whole = merged(whole_of(plans, .7), box(-5, -8.0, .5, 8.1))
    kind = dict(pitch=3.8, rows=[dict(y=1.3, high=3.0, wide=1.5, fill="fine"), dict(y=6.6, high=3.4, wide=1.5, fill="fine", crown="flat"), dict(y=11.6, high=1.2, wide=1.2)], ledges=[(5.4, .4, .3), (13.6, .8, .75)], base=1.1, rough=[(.4, 5.2, .85)], order=[(6.0, 13.4, .6, .14, "flat")], dormers=dict(DORMERS, every=2))
    mid = dict(bays=3, rows=[dict(y=.8, high=4.2, wide=2.1, top="arch", fill="gate", crown="mask"), dict(y=6.8, high=4.4, wide=1.9, top="arch", fill="fine", crown="key", rail=1)], order=[(6.0, 13.2, .8, .5, "round")], ledges=[(5.4, .5, .6), (13.4, 1.0, 1.0)], rough=[(.4, 5.2, .85)])
    steeper = [(.4, 14.8), (3.2, 18.8), (4.6, 19.6)]
    block(m, whole, site, kind, 14.4, mansard(14.4, 2.9, 1.5, .9, 5.5), [(box(-12.6, 23.8, 1, 36), 14.4, steeper, kind), (whole.intersection(box(-9, -40, 1, -26.5)), 14.4, steeper, kind), (box(-15.6, -8.1, 2, 8.2), 15.4, None, lambda p, n, l: mid if n[0] > .8 else PLAIN)], court=COURT)
    F, l = between((.5, -8.0), (.5, 8.1))
    steep(m, box(-15, -7.4, -.2, 7.5), 15.4, 23.6, 3.6, .8)
    clock(m, F, 0, 15.4, 3.6, 4.2, -.4, "round", 2.6, 1.05)
    for x, k in ((-6.9, "robe"), (-2.95, "gown_rest"), (2.95, "gown_raise"), (6.9, "robe")):
        figure(m, F, x, 15.4, .0, 2.4, k, luck=int(x * 3) % 7, flip=x > 0)
    bell(m, -7.6, .05, 23.6, 1.5, 6.6, LEAD, 8, .6)
    m.block(F, -7, 7, -1.5, .75, 0, 2.2)
    for k in range(4):
        m.block(F, -7.3 - .3 * k, 7.3 + .3 * k, -1.5, .57 - .19 * k, 2.2, 2.6 + .38 * k)
    chimneys(m, [(-7, v, (1, 0), 2.2) for v in (-22, -12, 13, 21)], 17, 21.8)
    return whole.union(box(0, -7, 3.4, 7))


def mairie18(m, plans, site):
    """The eighteenth (1892), opposite Notre-Dame de Clignancourt: marriages under a hall of glass."""
    whole = whole_of(plans, .8)
    whole = merged(whole, box(-8, -12.8, -4.9, 12.9)).difference(box(-4.9, -20, 5, 20))
    kind = dict(pitch=3.9, rows=[dict(y=1.2, high=3.2, wide=1.6, top="seg", crown="key"), dict(y=6.8, high=3.2, wide=1.5, crown="flat"), dict(y=11.8, high=2.2, wide=1.4)], ledges=[(5.6, .4, .32), (10.9, .25, .18), (15.0, .7, .7)], rough=[(.3, 5.5, .85)], quoins=.9)
    mid = dict(bays=5, rows=[dict(y=.2, high=5.2, wide=2.7, top="arch", fill="gate", crown="key"), dict(y=8.0, high=3.8, wide=1.9, fill="cross", crown="flat"), dict(y=14.0, high=1.7, wide=1.5)], ledges=[(6.4, .7, .6), (13.0, .35, .28), (17.0, 1.0, 1.0)], rough=[(.3, 6.2, .85)], quoins=1.0, order=[(12.9, 16.8, .5, .2, "strip")], dormers=dict(kind="round", y=.5, wide=1.3, high=1.9, z=-.3, only=[0, 1, 3, 4]))
    head = whole.intersection(box(-17.4, -13, 1, 13))
    block(m, whole, site, kind, 15.6, hip(15.6, 19.4, 6), [(head, 17.8, [(.4, 18.1), (3.4, 26.4), (6.4, 28.6)], lambda p, n, l: mid if n[0] > .8 and l > 16 else kind),
        (box(-70, -13.4, -58.6, 13).intersection(whole), 18.0, [(.4, 18.3), (3.2, 23.6), (5, 24.2)], kind)], court=None)
    F, l = between((-4.9, -12.8), (-4.9, 12.9))
    clock(m, F, 0, 17.8, 4.4, 4.6, .1, "gable", 3.0, 1.25)
    for x, k in ((-7.7, "robe"), (7.7, "athena")):
        figure(m, F, x, 7.2, .55, 3.0, k, luck=3, flip=x > 0)
    for x, t in ((-5.1, "LIBERTE"), (0, "EGALITE"), (5.1, "FRATERNITE")):
        FR.letters(m, F, t, x, 7.25, .34, .06)
    for k in range(3):
        m.block(F, -7 - .4 * k, 7 + .4 * k, -1.5, .5 - .16 * k, 0, 5.0 + .4 * k)
    steep(m, box(-52, -11, -22, 11), 18.4, 21.6, 6, 0, PANE)
    chimneys(m, [(-9, -11.4, (1, 0), 2.6), (-9, 11.5, (1, 0), 2.6)], 20, 30.6)
    chimneys(m, [(u, v, (1, 0), 2.0) for u in (-28, -46) for v in (-17, 17)], 17, 21.6)
    return whole


def mairie20(m, plans, site):
    """The twentieth (1875) on Place Gambetta: a pavilion at the tip of a triangle."""
    whole = merged(whole_of(plans, .8), box(-5, -9.4, .0, 9.5))
    kind = dict(pitch=3.75, rows=[dict(y=1.0, high=3.0, wide=1.5, top="seg"), dict(y=6.0, high=2.8, wide=1.4, crown="flat"), dict(y=10.4, high=2.1, wide=1.35)], ledges=[(5.0, .35, .28), (13.4, .7, .7)], rough=[(.3, 4.9, .85)], quoins=.8, dormers=dict(DORMERS, every=2))
    mid = dict(bays=3, rows=[dict(y=.3, high=4.6, wide=2.5, top="arch", fill="door", crown="key"), dict(y=7.4, high=3.9, wide=1.9, fill="cross", crown="gable", rail=1), dict(y=13.4, high=1.4, wide=1.3)], order=[(6.6, 15.4, .9, .3, "two")], ledges=[(5.8, .6, .5), (15.6, 1.0, 1.0)], rough=[(.3, 5.6, .85)], quoins=1.2)
    ends = [(whole.intersection(Polygon(q)), 15.0, [(.4, 15.3), (3.0, 21.4), (4.6, 22.2)], kind) for q in ([(-61, -45), (-40, -45), (-46.6, -30), (-61, -30)], [(-61, 45), (-40, 45), (-46.6, 30), (-61, 30)])]
    block(m, whole, site, kind, 14.0, mansard(14.0, 3.0, 1.5, .9, 5), [(box(-9.4, -9.5, 1, 9.6), 16.4, None, lambda p, n, l: mid if n[0] > .8 else kind), *ends], court=COURT)
    steep(m, box(-9.2, -9.0, -.5, 9.1), 16.4, 22.2, 3.4, .5)
    F, l = between((0, -9.4), (0, 9.5))
    m.relief(F, box(-9.4, 16.4, 9.4, 17.2), -.6, .0, back=True)
    FR.letters(m, F, "MAIRIE DU XX ARRONDISSEMENT", 0, 16.0, .5, 1.02)
    clock(m, F, 0, 17.0, 3.0, 3.6, -.1, "round", 2.6, 1.0)
    bell(m, -4.5, 0, 21.8, 1.5, 7.6, IRON, 8, .9)
    chimneys(m, [(-22, -14.5, (0, 1), 2.0), (-22, 14.5, (0, 1), 2.0), (-53, -14, (1, 0), 2.0), (-53, 14, (1, 0), 2.0)], 17, 21.4)
    return whole


# --- Around the city ----------------------------------------------------------------------------------------------------------------------------------

BRICKS = dict(pitch=3.6, rows=[dict(y=1.6, high=2.7, wide=1.7, fill="cross", crown="flat"), dict(y=6.2, high=2.7, wide=1.7, fill="cross", crown="flat")], ledges=[(5.2, .35, .28), (10.4, .65, .6)], base=1.2, quoins=.8, chains=.5, finish=BRICK, dormers=dict(DORMERS, wide=1.5, high=2.2))


def mairie_montrouge(m, plans, site):
    """Montrouge (1883): brick and stone, two pavilions with steep roofs."""
    whole = whole_of(plans, .5)
    pav = [(box(-13.4, a, 4, b).intersection(whole), 11.4, [(.4, 11.7), (3.0, 17.4), (4.2, 18.0)], dict(BRICKS, bays=None, dormers=dict(DORMERS, wide=1.8, high=2.8, every=1))) for a, b in ((-20, -10.6), (10.8, 20))]
    low = [(box(-20, a, -13.4, b).intersection(whole), 9.6, FLAT, dict(BRICKS, dormers=None, ledges=[(5.2, .35, .28), (8.9, .5, .5)])) for a, b in ((-20, -10.9), (10.9, 20))]
    block(m, whole, site, dict(BRICKS, dormers=dict(DORMERS, wide=1.5, high=2.2, only=[1, 4], every=1)), 11.0, [(.4, 11.3), (4.4, 17.0), (7.5, 18.2)], [*pav, *low], court=None)
    F, l = between((0, -10.6), (0, 10.7))
    m.relief(F, box(-3.6, 0, 3.6, 11.0).difference(round_top(2.4, 4.6, 0, .4, 7)).difference(box(-2.2, 6.0, 2.2, 9.2)), .05, .5)
    m.relief(F, round_top(2.4, 4.6, 0, .4, 7), .05, .12, WOOD)
    FR.filling(m, F, box(-2.2, 6.0, 2.2, 9.2), 0, 6.0, 4.4, 3.2, "cross", .35, .25)
    balustrade(m, F, -3.0, 3.0, 5.2, .8, .9, 2.0)
    m.block(F, -3.3, 3.3, 4.9, 5.2, 0, 1.2)
    clock(m, F, 0, 11.0, 3.2, 3.6, .3, "gable", 2.6, 1.0)
    bell(m, -8.5, 0, 17.8, 1.1, 5.4, foot=1.0)
    chimneys(m, [(-8.5, -6.4, (1, 0), 2.0), (-8.5, 6.4, (1, 0), 2.0)], 14, 20.4)
    return whole


def beffroi(m, plans, site):
    """The Beffroi of Montrouge (1935): halls of brick and a tower of 43 m with a clock on every side."""
    whole = whole_of(plans, .6)
    tower = box(-8.2, 12.4, .5, 20.6)
    kind = dict(pitch=3.4, rows=[dict(y=.8, high=3.0, wide=2.4, fill="iron", frame=0), dict(y=5.4, high=9.6, wide=1.5, fill="iron", frame=0, deep=.6)], ledges=[(4.6, .5, .5), (17.6, .4, .4)], finish=BRICK, base=.8)
    back = dict(pitch=3.4, rows=[dict(y=y, high=1.9, wide=1.9, frame=0) for y in (1.0, 4.6, 8.0, 11.4, 14.8)], ledges=[(18.2, .4, .4)], finish=BRICK)
    block(m, whole, site, lambda p, n, l: kind if n[0] > .6 or p[0] > -12 else back, 18.6, FLAT, [(tower, 38.0, FLAT, DRAWN), (box(-28, -8, -6, 5), 21.6, FLAT, dict(PLAIN, finish=BRICK))], court=None)
    for a, b in (((.5, 12.4), (.5, 20.6)), ((.5, 20.6), (-8.2, 20.6)), ((-8.2, 20.6), (-8.2, 12.4)), ((-8.2, 12.4), (.5, 12.4))):
        F, l = between(a, b)
        h = l / 2
        slots = [box(x - .55, 21.0, x + .55, 35.6) for x in (-2.3, 0, 2.3)]
        m.relief(F, box(-h, -1.5, h, 38.0).difference(shapely.union_all(slots)), -.6, 0, BRICK, back=True)
        for q in slots:
            m.relief(F, q, -.6, -.5, DARK, back=True, sides=False)
        for y in np.arange(22.6, 35, 1.8):
            for x in (-2.3, 0, 2.3):
                m.relief(F, box(x - .55, y, x + .55, y + .16), -.5, -.2)
        m.ledge(F, -h - .1, h + .1, 38.0, .6, 0, .4)
        m.relief(F.moved(z=-1.0), box(-h + 1.0, 38.6, h - 1.0, 42.6), -.5, 0, BRICK, back=True)
        FR.dial(m, F, 0, 40.6, 1.45, -.96)
        m.ledge(F.moved(z=-1.0), -h + .9, h - .9, 42.6, .4, 0, .3)
    slab(m, box(-8.2, 12.4, .5, 20.6), 38.6)
    slab(m, box(-7.2, 13.4, -.5, 19.6), 43.0, LEAD)
    F, l = between((0, -12.5), (0, 12.4))
    canopy(m, box(0, -6, 2.4, 6), 4.4, .4, IRON, PANE)
    return whole


def mairie_pre(m, plans, site):
    """Le Pré-Saint-Gervais: a white house of 1840 with a parapet that says what it is."""
    whole = whole_of(plans, .6)
    kind = dict(pitch=2.95, rows=[dict(y=1.9, high=2.2, wide=1.25, rail=1), dict(y=5.5, high=2.2, wide=1.25, rail=1), dict(y=8.8, high=1.9, wide=1.2, rail=1)], ledges=[(1.4, .2, .15), (5.0, .22, .18), (11.2, .4, .4), (12.7, .25, .25)], finish=PAINT, trim=PAINT, quoins=.7)
    face = dict(kind, bays=9, rows=[dict(kind["rows"][0], only=[0, 1, 2, 3, 5, 6, 7, 8]), *kind["rows"][1:]])
    block(m, whole, site, lambda p, n, l: face if n[0] > .8 and abs(p[1]) < 1 else kind, 13.0, FLAT, [(box(-26, -21, -7.6, -6), 13.4, hip(13.4, 14.8, 6), dict(kind, ledges=kind["ledges"][:3]))], court=None)
    F, l = between((0, -13.2), (0, 13.2))
    FR.letters(m, F, "LIBERTE EGALITE FRATERNITE", 0, 11.75, .72, .0, finish=LEAD)
    m.relief(F, box(-1.45, 8.2, 1.45, 11.0), .02, .62, PAINT)
    FR.dial(m, F, 0, 9.65, .85, .62)
    canopy(m, box(0, -4.4, 2.6, 4.4), 4.9, .22, IRON, PANE)
    m.relief(F, box(-.9, .9, .9, 4.0), .1, .18, WOOD)
    m.block(F, -1.8, 1.8, -1, .9, 0, 1.4)
    for k in range(4):
        m.block(F, -1.8, 1.8, -1, .7 - .2 * k, 1.4, 1.75 + .32 * k)
    return whole


def lilas(m, plans, site):
    """Les Lilas (1884): a small town hall in a garden, brick between stone, with a bell on its roof."""
    whole = whole_of(plans, .5)
    body, porch = whole.intersection(box(-30, -13, -5.8, 13)), whole.intersection(box(-5.8, -9, 1, 9))
    kind = dict(BRICKS, dormers=dict(DORMERS, every=2))
    mid = dict(BRICKS, bays=3, rows=[dict(y=1.5, high=3.0, wide=1.7, top="arch", fill="gate", crown="key"), dict(y=6.0, high=3.4, wide=1.6, top="arch", fill="fine", crown="key", rail=1)], order=[(5.6, 10.8, .6, .25, "flat")])
    head = box(-11.0, -10.3, -5.8, 10.2).intersection(whole)
    block(m, body, site, kind, 11.4, [(.4, 11.7), (4.4, 16.4), (6.0, 17.4)], [(box(-14, -5.0, -5.6, 5.0), 13.2, None, lambda p, n, l: mid if n[0] > .8 else kind)], court=None)
    steep(m, box(-13.6, -4.8, -6.2, 4.8), 13.2, 20.6, 2.4, .5)
    F, l = between((-5.9, -5.0), (-5.9, 5.0))
    clock(m, F, 0, 13.2, 2.8, 2.8, -.1, "gable", 2.2, .9)
    bell(m, -9.9, 0, 20.4, 1.1, 5.6)
    m.block(F, -6.8, 6.8, -1.5, 1.3, 0, 3.0)
    for k in range(6):
        m.block(F, -3.2, 3.2, -1.5, 1.1 - .2 * k, 3.0, 3.35 + .33 * k)
    for e in (-1, 1):
        balustrade(m, F, *sorted((e * 3.4, e * 6.8)), 1.3, .8, 2.8, 1.7)
    return whole


def neuilly(m, plans, site):
    """Neuilly (1886): two tall pavilions around five windows. +v is the garden, the front looks to -v."""
    whole = merged(whole_of(plans, .7), box(-29.9, -22.7, -7.5, -18))
    kind = dict(pitch=3.8, rows=[dict(y=1.0, high=3.4, wide=1.6, top="seg", crown="key"), dict(y=7.6, high=3.6, wide=1.5, fill="cross", crown="flat"), dict(y=13.0, high=1.6, wide=1.3)], ledges=[(6.0, .5, .4), (12.2, .3, .22), (15.4, .8, .8)], rough=[(.3, 5.8, .85)], quoins=.9, dormers=dict(DORMERS, every=2))
    mid = dict(bays=5, rows=[dict(y=.8, high=4.4, wide=2.3, top="arch", fill="gate", crown="key", only=[1, 2, 3]), dict(y=7.6, high=4.2, wide=1.8, fill="cross", crown="flat", rail=2, out=.8)], ledges=[(6.0, .6, .6), (13.2, .5, .5), (15.4, .9, .9)], order=[(7.2, 13.0, .7, .4, "two")], rough=[(.3, 5.8, .85)])
    pav = dict(bays=1, rows=[dict(y=1.4, high=2.8, wide=1.8), dict(y=7.6, high=4.2, wide=2.1, fill="cross", crown="gable", rail=2, out=.9), dict(y=14.8, high=1.4, wide=1.6)], ledges=[(6.0, .6, .5), (13.2, .5, .45), (17.2, .9, .9)], rough=[(.3, 5.8, .85)], quoins=1.0, dormers=dict(kind="stone", y=.4, wide=2.2, high=3.4, z=-.3, every=1, inner=True))
    towers = [(box(a, -26, b, -11.6).intersection(whole), 18.0, [(.4, 18.3), (2.9, 26.8), (3.9, 27.6)], lambda p, n, l: pav if n[1] < -.8 else dict(pav, bays=None, pitch=4.4)) for a, b in ((-7.5, 2), (-39, -29.9))]
    block(m, whole, site, lambda p, n, l: mid if n[1] < -.8 and l > 15 else kind, 16.2, [(.4, 16.5), (3.4, 21.6), (6.5, 22.6)], towers, court=None)
    F, l = between((-29.9, -22.7), (-7.5, -22.7))
    clock(m, F, 0, 16.2, 3.8, 4.4, .1, "round", 3.0, 1.2)
    chimneys(m, [(-9.4, -14, (0, 1), 2.6), (-28.2, -14, (0, 1), 2.6)], 20, 29.4)
    m.block(F, -7.5, 7.5, -1.5, .75, 0, 2.6)
    for k in range(4):
        m.block(F, -7.8 - .3 * k, 7.8 + .3 * k, -1.5, .57 - .19 * k, 2.6, 3.0 + .38 * k)
    return whole.union(box(-26, -26.6, -11, -22.6))


def pantin(m, plans, site):
    """Pantin (1886): a long steep roof with round towers at its ends, and a lantern over the clock."""
    whole = whole_of(plans, .5)
    kind = dict(pitch=3.75, rows=[dict(y=1.4, high=3.2, wide=1.7, fill="cross", crown="flat"), dict(y=7.0, high=3.6, wide=1.7, fill="cross", crown="gable")], ledges=[(5.8, .5, .4), (12.6, .8, .8)], base=1.2, quoins=.8, rough=[(.3, 5.6, .85)], dormers=dict(DORMERS, wide=1.7, high=2.8))
    mid = dict(bays=3, rows=[dict(y=.9, high=4.4, wide=2.0, top="arch", fill="gate", crown="mask"), dict(y=7.0, high=4.4, wide=1.8, fill="cross", crown="flat", rail=2, out=.9)], order=[(6.4, 12.8, .7, .5, "round")], ledges=[(5.8, .5, .7), (13.0, .9, .9)], rough=[(.3, 5.6, .85)])
    towers = [(box(-14.5, a, 3, b).intersection(whole), 14.6, [(.4, 14.9), (2.2, 20.6), (2.9, 21.2)], dict(kind, rows=[*kind["rows"], dict(y=12.0, high=1.4, wide=1.3)], ledges=[(5.8, .5, .4), (11.6, .3, .22), (14.0, .7, .7)])) for a, b in ((-23.5, -17.2), (17.2, 23.8))]
    back = [(box(-33, -13, -10.9, 13.1).intersection(whole), 11.4, hip(11.4, 14.2, 6), dict(kind, dormers=None, rows=[dict(y=1.4, high=3.2, wide=1.6), dict(y=6.6, high=3.0, wide=1.6)], ledges=[(5.8, .5, .4), (10.8, .6, .6)]))]
    whole = merged(whole, box(-6, -6.0, .9, 6.0))
    block(m, whole, site, dict(kind, dormers=dict(DORMERS, wide=1.7, high=2.8, only=[1])), 13.2, [(.4, 13.5), (4.2, 23.6), (4.9, 24.8)], [*towers, *back, (box(-.3, -6.1, 2, 6.1), 14.6, FLAT, lambda p, n, l: mid if n[0] > .8 else PLAIN)], court=None)
    F, l = between((.9, -6.0), (.9, 6.0))
    clock(m, F, 0, 14.6, 3.4, 4.0, -.1, "round", 3.2, 1.1)
    steep(m, box(-7.6, -2.8, -2.0, 2.8), 20.0, 27.6, 1.5, 0, bulge=((0, 0), (.6, .5), (1, 1)))
    bell(m, -4.8, 0, 27.4, 1.45, 8.0, LEAD, 8, .8)
    for v in (-11.4, 11.4):
        FR.chimney(m, -5.4, v, (1, 0), 2.0, 22, 28.6)
    return whole


def mairie_levallois(m, plans, site):
    """Levallois (1898), in the middle of its square: three gates, columns, and a green spire."""
    whole = whole_of(plans, .5)
    kind = dict(pitch=3.75, rows=[dict(y=.8, high=2.2, wide=1.5), dict(y=4.0, high=2.4, wide=1.5), dict(y=8.4, high=3.0, wide=1.5, crown="flat"), dict(y=12.8, high=1.7, wide=1.4)], ledges=[(7.2, .5, .4), (12.2, .22, .16), (15.4, .8, .75)], rough=[(.3, 7.0, .85)], quoins=.9)
    ends = dict(bays=1, rows=[dict(y=1.0, high=2.4, wide=1.6), dict(y=4.2, high=2.0, wide=1.6), dict(y=8.6, high=4.0, wide=2.0, crown="gable", rail=2, out=.8)], ledges=[(7.2, .5, .4), (14.6, .4, .3), (16.6, .9, .9)], rough=[(.3, 7.0, .85)], quoins=1.0, dormers=dict(DORMERS, wide=2.2, high=3.2))
    mid = dict(bays=3, rows=[dict(y=.6, high=5.6, wide=3.4, top="arch", fill="gate", crown="mask"), dict(y=8.6, high=5.0, wide=2.8, fill="cross", crown="round", rail=1)], ledges=[(7.2, .6, .6), (14.6, .5, .4), (16.6, 1.0, 1.0)], order=[(8.0, 14.4, .85, .6, "two")], rough=[(.3, 7.0, .85)])
    head = whole.intersection(box(-12.5, -22, 1, 22))
    block(m, whole, site, kind, 16.2, hip(16.2, 21.0, 9), [(head, 17.4, [(.4, 17.7), (4.0, 25.6), (6.0, 27.0)], lambda p, n, l: mid if n[0] > .8 and l > 20 else ends)], court=COURT)
    F, l = between((0, -12.9), (0, 12.8))
    clock(m, F, 0, 17.4, 4.0, 4.6, .1, "round", 3.2, 1.3)
    sq = box(-8.6, -2.9, -2.8, 2.9)
    steep(m, sq, 24.0, 28.4, 1.2, 0)
    for k, (y, r, h) in enumerate(((28.4, 1.75, 6.4), (33.8, 1.15, 4.6))):
        bell(m, -5.7, 0, y, r, h, VERDIGRIS, 8, .4)
    chimneys(m, [(-6, -12.8, (1, 0), 2.6), (-6, 12.8, (1, 0), 2.6)], 22, 29.4)
    m.block(F, -9, 9, -1.5, .55, 0, 2.0)
    for k in range(3):
        m.block(F, -9.3 - .3 * k, 9.3 + .3 * k, -1.5, .37 - .18 * k, 2.0, 2.4 + .38 * k)
    return whole.union(box(0, -9, 3.1, 9))


def ivry(m, plans, site):
    """Ivry (1896): one tall house over the park."""
    whole = whole_of(plans, .5)
    kind = dict(pitch=4.1, rows=[dict(y=1.6, high=3.4, wide=1.7, top="arch", fill="fine", crown="key"), dict(y=7.8, high=3.6, wide=1.7, crown="flat"), dict(y=13.2, high=2.6, wide=1.6)], ledges=[(6.4, .5, .4), (12.4, .3, .22), (18.4, .9, .9)], rough=[(.3, 6.2, .85)], quoins=1.0, base=1.2, dormers=dict(DORMERS, every=2))
    mid = dict(bays=3, rows=[dict(y=.8, high=5.0, wide=2.6, top="arch", fill="gate", crown="mask"), dict(y=7.6, high=5.0, wide=2.2, fill="cross", crown="round", rail=2, out=.9), dict(y=14.6, high=1.8, wide=1.6)], ledges=[(6.4, .5, .6), (13.8, .4, .3), (18.4, 1.0, 1.0)], order=[(7.2, 17.8, .8, .45, "round")], rough=[(.3, 6.2, .85)])
    whole = merged(whole, box(-6, -7.5, .8, 7.5))
    block(m, whole, site, kind, 19.4, [(.4, 19.7), (4.8, 27.0), (6.4, 27.6)], [(box(-6, -7.6, 2, 7.6), 19.6, None, lambda p, n, l: mid if n[0] > .8 else PLAIN)], court=None)
    steep(m, box(-7, -7.4, .2, 7.4), 19.6, 27.8, 2.8, .8)
    F, l = between((.8, -7.5), (.8, 7.5))
    clock(m, F, 0, 19.6, 3.8, 4.2, .0, "round", 3.2, 1.25)
    sq = box(-6.0, -2.4, -1.2, 2.4)
    steep(m, sq, 26.0, 29.0, .8, 0)
    bell(m, -3.6, 0, 29.0, 1.6, 8.0, LEAD, 8, .4)
    chimneys(m, [(-9, -17, (1, 0), 2.4), (-9, 17, (1, 0), 2.4), (-17, -17, (1, 0), 2.4), (-17, 17, (1, 0), 2.4)], 23, 31)
    m.block(F, -7.5, 7.5, -1.5, .7, 0, 2.4)
    for k in range(4):
        m.block(F, -7.8 - .3 * k, 7.8 + .3 * k, -1.5, .53 - .18 * k, 2.4, 2.8 + .38 * k)
    return whole.union(box(0, -7.5, 4.6, 7.5))


def issy(m, plans, site):
    """Issy (1780): the mansion of a farmer-general, with two later wings and a railing on the street."""
    whole = merged(whole_of(plans, .6), box(-20, -40.6, -15.4, -20.8))
    wing = dict(pitch=3.8, rows=[dict(y=1.0, high=2.3, wide=1.4), dict(y=5.6, high=2.7, wide=1.4, top="arch", fill="fine", crown="key")], ledges=[(4.7, .3, .22), (10.0, .55, .55)], rough=[(.3, 4.6, .85)], finish=PAINT)
    main = dict(bays=7, rows=[dict(y=.6, high=3.0, wide=1.5, fill="fine"), dict(y=4.9, high=2.8, wide=1.4, fill="fine"), dict(y=9.0, high=1.8, wide=1.3)], ledges=[(4.2, .25, .18), (12.0, .7, .65)], finish=PAINT, quoins=.8)
    body = box(-26, -40.7, -15.3, 2.0).intersection(whole)
    block(m, whole, site, wing, 10.6, hip(10.6, 12.6, 4.5), [(body, 13.0, [(.5, 13.2), (1.0, 13.2), (4.4, 16.6), (5, 16.8)], lambda p, n, l: main if n[0] > .8 and p[1] < -20 else dict(main, bays=None, pitch=3.6))], court=COURT)
    F, l = between((-15.4, -40.6), (-15.4, -20.8))
    for x in (-4.4, -1.5, 1.5, 4.4):
        LV.pilaster(m, F, x, .7, 4.6, 11.9, .32)
    for x in (-2.95, 0, 2.95):
        m.relief(F, round_top(1.8, 3.5, x, .1, 7), .05, .12, WOOD if x == 0 else GLASS)
        q = round_top(1.8, 3.5, x, .1, 7)
        m.relief(F, q.buffer(.22).difference(q).intersection(box(-9, .1, 9, 9)), .05, .2)
    m.ledge(F, -5.0, 5.0, 12.1, .6, 0, .9)
    pediment(m, F, 0, 12.8, 5.1, 2.5, .4, 1.4)
    trophy(m, F, 0, 13.0, .4, 1.6)
    FR.letters(m, F, "HOTEL DE VILLE", 0, 11.2, .55, .04)
    for e in (-1, 1):
        balustrade(m, F, *sorted((e * 5.3, e * 9.8)), 12.9, .9, .1, 2.2)
    steep(m, box(-24, -35.4, -17, -26), 14.6, 19.6, 2.0, .3)
    FR.dial(m, F, 0, 16.9, .75, -2.2)
    G, l = between((-1.4, -40.6), (-1.4, -20.7))
    for x0, x1 in ((-l / 2, -2.4), (2.4, l / 2)):
        m.block(G, x0, x1, -1, .8, -.25, .15)
        grille(m, G, x0, x1, .8, 2.4, -.05)
    for x in (-2.4, 2.4):
        m.block(G, x - .4, x + .4, -1, 3.5, -.45, .35)
    return whole.union(box(-1.6, -40.6, -1.2, -33.0)).union(box(-1.6, -28.2, -1.2, -20.7))


#       place, direction of u, height of its ground, ids of the houses it replaces
PLACES = {
    "mairie3": (653173.4, 6862872.9, 141.8, 35.09, ("0000000245187531",)),
    "mairie4": (652719.2, 6861974.9, 159.3, 35.69, ("0000000245157266",)),
    "mairie6": (651029.2, 6861386.7, -6.5, 35.73, ("0000000241935017", "0000000241935016")),
    "mairie7": (650081.1, 6862097.4, -115.3, 35.26, ("0000000241935432", "0000000241935436", "0000000241935435")),
    "mairie9": (651662.9, 6863825.2, 162.4, 34.13, ("0000000253245924",)),
    "mairie10": (652869.9, 6863741.2, 161.3, 34.72, ("0000000245194571",)),
    "mairie11": (654476.0, 6862231.5, -53.6, 38.0, ("0000000240756132",)),
    "mairie12": (655117.0, 6860289.1, 70.8, 40.1, ("0000000240746438",)),
    "mairie13": (652687.5, 6859332.7, -87.6, 58.36, ("0000000241909089",)),
    "mairie14": (650597.0, 6859420.3, -111.4, 64.07, ("0000000241905956",)),
    "mairie15": (648638.2, 6860338.6, -156.9, 38.03, ("0000000241918977",)),
    "mairie16": (646926.6, 6862892.0, 80.0, 55.72, ("0000000245163670",)),
    "mairie18": (651943.5, 6866016.5, 70.1, 59.01, ("0000000245181319",)),
    "mairie20": (655909.0, 6862951.9, -152.2, 86.92, ("0000000240759653",)),
    "mairie_montrouge": (650098.5, 6857851.9, 157.2, 74.90, ("0000000240212670",)),
    "beffroi": (650063.3, 6857896.1, -23.4, 73.21, ("0000000245574239", "0000000240213342")),
    "mairie_pre": (656218.1, 6864934.1, -10.7, 70.96, ("0000000246051660",)),
    "lilas": (657154.4, 6864540.4, 105.2, 118.42, ("0000000245122573", "0000000245122572")),
    "neuilly": (646465.8, 6865224.3, -27.7, 34.18, ("0000000240289905",)),
    "pantin": (656098.3, 6866480.2, -97.9, 55.31, ("0000000246477187", "0000002498126461")),
    "mairie_levallois": (647793.5, 6866111.2, 30.5, 32.85, ("0000000240296020",)),
    "ivry": (655014.4, 6857062.8, 125.5, 35.3, ("0000000244334919",)),
    "issy": (646698.7, 6858512.7, -61.5, 36.32, ("0000000255991635", "0000000255991636", "0000000255991637", "0000000255991638"))}


def build(name, homes, survey, part=None):
    return HM.sited(PLACES[name], globals()[name], homes, survey, part)
