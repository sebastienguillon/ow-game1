"""Seats of the city and the state for bake.py: the Hôtel de Ville, the Hôtel des Invalides and the Tribunal de commerce.

Ground plans and heights are those of the register and the laser scan, the fronts come from fronts.py: storeys, bays and orders read from photos.
Local coordinates (m): u and v as said for each building, z up from the ground.
"""
import numpy as np
import shapely
from shapely.geometry import LineString, Point, Polygon, box

import fronts as FR
import louvre as LV
import palaces as PA
from churches import SLATE, between, column, pediment, plane, round_top
from fronts import chimney, dial, dormer, front, mansard, quad, steep, walls
from louvre import BRONZE, PAINT, balustrade
from monuments_east import BRICK
from monuments_west import shell
from notre_dame import DARK, GLASS, IRON, LEAD, STONE, UP, WOOD, Frame, disc, wall
from palaces import FLAT


# --- The Hôtel de Ville ---------------------------------------------------------------------------------------------------------------------

LEDGES = [(-.1, .5, .15), (2.0, .35, .18), (8.2, 1.0, .5), (15.4, 1.6, .85)]
WINGS = dict(pitch=3.15, rows=[dict(y=.6, high=1.1, wide=1.2, fill="win", sill=False, frame=.12), dict(y=2.8, high=3.9, wide=1.75, top="arch", crown="mask"), dict(y=9.3, high=3.0, wide=1.5, fill="cross"),
    dict(y=13.0, high=1.5, wide=1.4, fill="fine")], order=[(2.4, 8.2, .6, .26, "flat"), (9.3, 15.4, .52, .26, "round")], ledges=LEDGES, rail=1.0, dormers=dict(kind="tall", y=.5, wide=1.15, high=2.2))
CORNER = dict(pitch=5.6, rows=[dict(y=2.8, high=3.9, wide=2.0, top="arch", crown="mask"), dict(y=9.3, high=3.2, wide=1.8, fill="cross", crown="gable"), dict(y=13.6, high=1.2, wide=1.6, fill="fine"), dict(y=18.2, high=4.0, wide=2.3, top="arch", rail=1, crown="key")],
    order=[(2.4, 8.2, .75, .35, "flat"), (9.3, 15.4, .7, .4, "round"), (17.3, 23.2, .66, .35, "flat")], ledges=LEDGES + [(23.2, 1.6, .95)])
STATUED = dict(CORNER, between=[dict(kind="niche", y=3.6, high=3.1, wide=1.0), dict(kind="niche", y=10.6, high=3.1, wide=1.0), dict(kind="niche", y=18.6, high=3.1, wide=1.0)],
    order=[(2.4, 8.2, .6, .3, "strip"), (17.3, 23.2, .6, .3, "strip")])
MIDDLE = dict(bays=7, rows=[dict(y=2.7, high=3.2, wide=1.75, fill="cross", crown="gable"), dict(y=9.5, high=5.2, wide=2.1, fill="cross", frame=.14)], order=[(2.2, 8.2, .62, .5, "round")],
    between=[dict(kind="niche", y=10.9, high=3.5, wide=1.05)], ledges=LEDGES, rail=1.1)
TOWERS = dict(bays=3, rows=[dict(y=9.5, high=4.0, wide=1.9, fill="cross"), dict(y=14.1, high=1.0, wide=1.0, top="eye", fill="fine"), dict(y=18.5, high=3.5, wide=1.7, top="arch", crown="key")],
    order=[(2.2, 8.2, .62, .5, "round")], between=[dict(kind="niche", y=10.9, high=3.5, wide=1.05, ends=True), dict(kind="niche", y=18.9, high=3.2, wide=1.0, ends=True)], ledges=LEDGES + [(23.6, 1.7, .95)])
TOWER_SIDE = dict(TOWERS, bays=None, pitch=4.4, between=[], rows=[dict(y=2.7, high=3.6, wide=1.7, top="arch"), *TOWERS["rows"]])
BALLROOM = dict(pitch=3.9, rows=[dict(y=.6, high=1.1, wide=1.2, fill="win", sill=False, frame=.12), dict(y=2.8, high=4.2, wide=2.1, top="arch", crown="mask"), dict(y=9.4, high=5.2, wide=2.1, top="arch", crown="mask"), dict(y=18.4, high=1.9, wide=1.9, top="eye", crown="round")],
    order=[(2.4, 8.2, .62, .4, "rounds"), (9.3, 15.4, .6, .45, "rounds")], between=[dict(kind="statue", y=17.7, high=2.9, wide=1.2, ends=True)], ledges=LEDGES + [(21.3, 1.2, .7)])
NORTH = dict(WINGS, rows=[dict(y=.6, high=5.6, wide=2.0, top="arch"), dict(y=9.3, high=3.6, wide=1.7, top="arch")], dormers=None, order=[(.4, 8.2, .6, .3, "flat"), (9.3, 12.4, .5, .25, "flat")], ledges=[(-.1, .5, .15), (8.2, 1.0, .5), (12.6, 1.2, .7)], rail=1.0)
YARD = dict(pitch=3.6, rows=[dict(y=.9, high=4.2, wide=1.8, top="arch"), dict(y=9.2, high=3.4, wide=1.5), dict(y=14.2, high=1.9, wide=1.4), dict(y=18.2, high=2.4, wide=1.4)], order=[(.4, 7.4, .55, .2, "flat")], ledges=[(-.1, .4, .12), (7.6, .7, .35), (17.0, .5, .3)])


def city_hall(m, plans):
    """Ballu and Deperthes, 1882, after the house of 1533 that burnt down in 1871. u: away from the great square, v: to the Rue de Rivoli."""
    whole = shapely.union_all(list(plans.values())).buffer(.6, join_style="mitre").buffer(-.6, join_style="mitre")
    W, E = lambda v: -39.8 - .0776 * v, lambda v: 48.8 - .0540 * v
    strip = lambda v0, v1, a, b: quad((a(v0), v0), (b(v0), v0), (b(v1), v1), (a(v1), v1))
    off = lambda f, d: (lambda v: f(v) + d)
    north, south = strip(15.0, 30.8, off(W, -.9), off(W, 15.0)), strip(-31.0, -14.8, off(W, -.9), off(W, 15.0))
    middle = strip(-14.8, 15.0, W, off(W, 13.0))
    corners = [quad((-41.8, 57.5), (-24.0, 57.5), (-24.0, 72.6), (-42.6, 71.2)), quad((-33.0, -58.0), (-13.8, -57.5), (-13.9, -70.5), (-32.2, -71.6)), quad((21.6, 60.5), (41.0, 60.5), (39.4, 77.4), (21.2, 76.0)), quad((31.8, -53.0), (49.9, -53.0), (50.6, -65.4), (31.9, -66.2))]
    east = [strip(29.5, 45.6, lambda v: 25.6, off(E, -.4)), strip(-33.8, -21.2, lambda v: 30.0, off(E, .9))]
    hall = strip(-21.2, 29.5, lambda v: 25.6, off(E, -.4))
    west_n, west_s = quad((-37.3, 30.8), (-24.5, 30.8), (-24.0, 57.5), (-38.6, 57.5)), quad((-32.1, -31.0), (-20.5, -31.0), (-18.0, -58.0), (-30.4, -58.0))
    east_n, east_s = quad((27.0, 45.6), (42.0, 45.6), (41.0, 60.5), (26.5, 60.5)), quad((34.0, -53.0), (49.4, -53.0), (48.1, -33.8), (34.0, -33.8))
    south_w = quad((-13.9, -50.5), (-13.8, -64.2), (31.9, -61.7), (32.4, -49.0))
    glass = quad((-24.0, 61.5), (-24.0, 72.4), (21.4, 75.6), (21.6, 61.5))
    north_w = quad((-24.0, 50.0), (26.8, 50.0), (26.5, 61.5), (-24.0, 61.5))
    own = [north, south, middle, *corners, *east, hall, west_n, west_s, east_n, east_s, south_w, glass, north_w]
    court = quad((-11.5, -8.0), (8.8, -7.5), (8.0, 10.0), (-12.0, 9.5))
    rest = whole.difference(shapely.union_all([*own, court]).buffer(.02, join_style="mitre"))
    west = lambda n: n[0] < -.9
    gate = lambda q: (q, 3.9, 7.0, "gate")
    mid = lambda v: (W(v) - .9, v)
    tower = lambda q: walls(m, lambda p, n, l: TOWERS if west(n) else TOWER_SIDE, gates=[gate(q)])
    wing = walls(m, lambda p, n, l: WINGS)
    roof = mansard(17.0, 6.6, 2.4, 3.6, 6.0)
    parts = [(north, 25.3, None, tower(mid(21.2))), (south, 25.3, None, tower(mid(-21.2))),
        (middle, 17.0, None, walls(m, lambda p, n, l: MIDDLE if west(n) else None, gates=[((W(.1), .1), 2.2, 6.6, "door")])),
        *((q, 24.8, None, walls(m, lambda p, n, l: STATUED if l > 14 else CORNER)) for q in corners), *((q, 24.8, None, walls(m, lambda p, n, l: STATUED)) for q in east),
        (hall, 22.6, None, walls(m, lambda p, n, l: BALLROOM)), *((q, 17.0, roof, wing) for q in (west_n, west_s, east_n, east_s, south_w)),
        (north_w, 17.0, roof, wing), (glass, 13.8, [(.5, 14.0), (7.0, 16.0)], walls(m, lambda p, n, l: NORTH)), (rest, 21.4, [(.6, 21.8), (4.5, 26.4)], walls(m, lambda p, n, l: YARD))]
    shell(m, parts)
    m.add(np.array([[(-11.5, -8.0, 14.0), (8.8, -7.5, 14.0), (8.0, 10.0, 14.0)], [(-11.5, -8.0, 14.0), (8.0, 10.0, 14.0), (-12.0, 9.5, 14.0)]]), np.tile(UP, (2, 1)), GLASS)
    # The steep roofs, their dormers and the tall chimneys beside them.
    for q, top, inset in ((north, 37.6, 4.3), (south, 37.6, 4.3), *((q, 36.6, 4.6) for q in corners), *((q, 37.0, 4.0) for q in east)):
        eave = 25.3 if top == 37.6 else 24.8
        ring = steep(m, q, eave, top, inset, 1.0, bulge=((0, 0), (.45, .52), (1, 1)))
        c = np.array(q.centroid.coords[0])
        corners_ = np.array(q.exterior.coords)
        for a, b in zip(corners_[:-1], corners_[1:]):
            F, l = between(a, b)
            if F.n @ [*((a + b) / 2), 0] > 24 and abs(F.n[0]) > .8 or q in corners and F.n @ [*((a + b) / 2), 0] > 40:
                dormer(m, F, 0, eave + .3, 1.9, 3.6, "tall", .1)
            if abs(F.n[1]) > .8 and (q not in corners or F.n[1] * (a + b)[1] < 0):                     # at the corners only towards the middle
                at = (a + b) / 2 - F.n[:2] * 1.0
                chimney(m, *at, (0, 1), 4.6, eave - 1, 40.6 if top == 37.6 else 39.4, 1.5, False)
                m.ledge(Frame((*at, 0), (0, 1, 0)), -2.5, 2.5, 33.6, .35, .75, .2)
                m.ledge(Frame((*at, 0), (0, -1, 0)), -2.5, 2.5, 33.6, .35, .75, .2)
    # A square turret at the outer corner of both towers.
    for v, k in ((28.7, 1), (-28.9, -1)):
        q = quad((W(v) - 1.6, v - 2.0), (W(v) + 2.4, v - 2.0), (W(v) + 2.4, v + 2.0), (W(v) - 1.6, v + 2.0))
        c = np.array(q.exterior.coords)
        for a, b in zip(c[:-1], c[1:]):
            front(m, a, b, dict(bays=1, rows=[dict(y=4.0, high=2.0, wide=.6, top="arch"), dict(y=9.6, high=3.8, wide=1.5, fill="cross"), dict(y=18.5, high=3.4, wide=1.4, top="arch")], ledges=LEDGES + [(23.6, 1.7, .8)]), 25.3)
        tip = (W(v) + .4, v)
        for a, b in zip(c[:-1], c[1:]):
            plane(m, [(*(a + (a - tip) * .12), 25.3), (*(b + (b - tip) * .12), 25.3), (*(np.array(tip) + (b - tip) * .06), 34.2), (*(np.array(tip) + (a - tip) * .06), 34.2)], SLATE)
        m.lathe((*tip, 34.0), [(.2, 0), (.28, .4), (.06, .7), (.03, 2.2)], 6, LEAD)
    # The roof of the ballroom, and that behind the front with its row of knights.
    steep(m, hall, 22.6, 35.6, 8.5, .8, bulge=((0, 0), (.35, .55), (.62, .84), (1, 1)))
    steep(m, middle, 17.0, 28.2, 4.6, 1.0, bulge=((0, 0), (1, 1)))
    F, l = between((W(15.0), 15.0), (W(-14.8), -14.8))
    for x in (-8.4, 8.4):
        dormer(m, F, x, 18.2, 1.8, 3.4, "tall", .0)
    G = Frame((W(.1) + 4.6, .1, 0), F.n)
    for x in (-9.6, -7.0, -4.4, 4.4, 7.0, 9.6):
        m.block(G, x - .3, x + .3, 28.2, 28.9, -.3, .3, LEAD)
        FR.figure(m, G, x, 28.9, 0, 2.6, "knight", BRONZE)
    # The clock between two women, France above it under a gable.
    m.block(F, -6.4, 6.4, 17.0, 18.6, -3.5, .55)
    m.block(F, -3.0, 3.0, 18.6, 26.9, -4.5, .5)
    for y, t, o in ((18.4, .5, .4), (22.6, .5, .45), (26.4, .7, .7)):
        m.ledge(F, -3.1, 3.1, y, t, .5, o)
    dial(m, F, 0, 20.8, 1.25, .5)
    q = round_top(2.0, 3.0, 0, 23.2, 5)
    m.relief(F, q, .5, .52, DARK, sides=False)
    m.relief(F, q.buffer(.2).difference(q), .5, .7)
    FR.figure(m, F, 0, 23.2, .85, 2.5, "queen")
    for e in (-1, 1):
        LV.pilaster(m, F, e * 2.5, .6, 19.0, 22.5, .35, .5)
        LV.pilaster(m, F, e * 2.2, .55, 23.2, 26.3, .3, .5)
        FR.figure(m, F, e * 2.05, 18.7, 1.25, 3.3, luck=1 if e < 0 else 4)
        a = np.linspace(0, np.pi / 2, 7)
        m.relief(F, Polygon([(e * 3.0, 18.6), *[(e * (3.0 + 3.2 * np.cos(t)), 18.6 + 1.5 * np.sin(t)) for t in a]]), -1.0, .5)
        m.buds(F.at([[e * 4.2, 20.3], [e * 3.7, 20.9], [e * 5.0, 19.8]], .1), (.55, .55, .5))           # rivers lie on the curved gable
        FR.figure(m, F, e * 2.6, 27.2, .2, 2.0, luck=2)
    pediment(m, F, 0, 27.0, 3.3, 1.9, .9, 1.6)
    # The bell tower.
    c = np.array([W(0) + 6.6, .1, 0.0])
    t = np.arctan2(F.n[1], F.n[0]) + np.pi / 4
    m.lathe(c, [(4.3, 27.0), (4.3, 31.0), (4.9, 31.3), (4.9, 31.9), (3.9, 32.1), (3.9, 37.6), (4.6, 38.0), (4.6, 38.6), (3.0, 38.8)], 4, STONE, True, t)
    for k in range(4):
        a = t - np.pi / 4 + k * np.pi / 2
        n = np.array([np.cos(a), np.sin(a), 0])
        H = Frame(c + n * 3.9 * np.cos(np.pi / 4), n)
        q = round_top(2.5, 4.6, 0, 32.4)
        m.relief(H, q, 0, .05, DARK)
        m.relief(H, q.buffer(.3).difference(q), 0, .3)
        m.pinnacle(c + 4.2 * np.array([np.cos(a + np.pi / 4), np.sin(a + np.pi / 4), 0]) + UP * 38.4, .9, 3.6)
    for a in np.arange(8) * np.pi / 4 + np.pi / 8:
        m.lathe(c + 2.5 * np.array([np.cos(a), np.sin(a), 0]), [(.34, 38.6), (.26, 39.1), (.26, 43.2), (.4, 43.6)], 6, LEAD)
        m.lathe(c + 1.45 * np.array([np.cos(a), np.sin(a), 0]), [(.2, 47.4), (.15, 47.7), (.15, 50.2), (.25, 50.5)], 5, LEAD)
    m.lathe(c, [(3.1, 43.5), (3.3, 43.8), (3.3, 44.3), (2.8, 44.5), (2.3, 46.4), (1.9, 47.2), (1.9, 47.5)], 8, LEAD, True, np.pi / 8)
    m.lathe(c, [(1.7, 50.4), (1.9, 50.6), (1.7, 51.0), (1.0, 52.4), (.35, 53.2), (.4, 53.6), (.05, 54.2), (.04, 57.0)], 8, LEAD, True, np.pi / 8)
    return whole


# --- The Hôtel des Invalides ------------------------------------------------------------------------------------------------------------------

SOLDIERS = dict(pitch=4.7, rows=[dict(y=1.0, high=2.9, wide=1.7, top="arch", frame=0, sill=False), dict(y=5.4, high=2.6, wide=1.45), dict(y=9.2, high=2.1, wide=1.45, top="seg"), dict(y=13.3, high=1.35, wide=1.4, frame=.12)],
    rough=[(-.2, 4.3, .55)], ledges=[(4.4, .5, .25), (12.3, .4, .2), (15.2, 1.0, .65)], quoins=1.1)
SOLDIERS_FRONT = dict(SOLDIERS, dormers=dict(kind="armour", y=.2, wide=1.0, high=2.3, every=2, z=-.1))
SOLDIERS_YARD = dict(SOLDIERS, rough=(), rows=[dict(r, frame=.1) for r in SOLDIERS["rows"]], dormers=dict(kind="zinc", y=.3, wide=1.0, high=1.5, every=3, start=1))
SOLDIERS_LOW = dict(pitch=4.2, rows=[dict(y=.9, high=2.4, wide=1.3), dict(y=4.3, high=1.7, wide=1.25)], ledges=[(3.7, .3, .12), (6.3, .7, .4)], dormers=dict(kind="zinc", y=.3, wide=1.0, high=1.4, every=2))
BEHIND = dict(pitch=5.0, rows=[dict(y=.3, high=3.2, wide=1.5, fill="door", frame=.12), dict(y=8.0, high=3.2, wide=1.5, frame=.12)])


def invalides(m, plans):
    """Bruant, 1674. u: from the north front to the dome, v: to the east. The dome (monuments.dome) stands behind the soldiers' church."""
    guards = [plans[k] for k in ("0000000241926795", "0000000241926841")]                  # the two guard houses behind the gate
    whole = shapely.union_all([p for k, p in plans.items() if k not in ("0000000241926795", "0000000241926841")]).buffer(.3, join_style="mitre").buffer(-.3, join_style="mitre")
    c = 2.6                                                                                # the axis
    chapel = box(63.0, c - 12.6, 131.0, c + 12.4)
    bow = whole.intersection(box(-70, c - 13, -61.6, c + 16))                              # what stands before the front, around the portal
    low_ = shapely.union_all([box(134.5, -140, 200, 140), box(72.5, 52.5, 200, 140), box(72.5, -140, 200, -48.5), box(120.0, -39, 200, -5)])
    low = whole.intersection(low_).difference(chapel)
    high = whole.difference(shapely.union_all([low_, chapel, bow]).buffer(.02, join_style="mitre"))
    # The court of honour with its two storeys of arcades: pieces of its sides, seen from the court.
    north = -48.0
    r = lambda *q: [np.array(p, float) for p in q[::-1]]                                    # seen from inside the court
    sides = [r((north, 30.2), (north, -24.6)), r((-43.9, -29.8), (49.7, -29.8)), r((54.5, -25.3), (54.5, 29.4)), r((49.8, 34.6), (-43.4, 34.6))]
    corners = [r((-43.9, -24.6), (-43.9, -29.8)), r((north, -24.6), (-43.9, -24.6)), r((49.7, -25.3), (54.5, -25.3)), r((49.7, -29.8), (49.7, -25.3)), r((54.5, 29.4), (49.8, 29.4)), r((49.8, 29.4), (49.8, 34.6)), r((-43.5, 30.2), (north, 30.2)), r((-43.5, 34.6), (-43.5, 30.2))]
    top = 16.2
    storeys = [(.15, 3.0, 5.6), (7.9, 3.0, 5.2)]
    ledges = [(6.6, .7, .35), (15.0, 1.2, .7)]
    walks, piers = [], []
    for k, (a, b) in enumerate(sides):
        area, stands = FR.gallery(m, a, b, storeys, top, 4.2, 5.0, .9, ledges=ledges, inside=BEHIND)
        walks.append(area)
        piers += stands
        F, l = between(a, b)
        n = int(round(l / 5.0))
        for i in range(n):
            x = -l / 2 + (i + .5) * l / n
            if i % 2 == 0 and abs(x) > 9:
                dormer(m, F, x, top + .2, 1.0, 2.3, "armour", -.1)
        # The middle of each side stands out under a gable.
        G = F.moved(z=.55)
        holes = [round_top(3.0, high + (0 if j else 1.5), x, y - (0 if j else 1.5), 6) for j, (y, w, high) in enumerate(storeys) for x in (-5.0, 0, 5.0)]
        if k == 2:                                                                          # the way into the church: columns in pairs, a clock, and Napoleon above it
            holes = [round_top(3.4, 7.3, 0, -1.5, 6), round_top(3.2, 5.4, 0, 7.9, 6)]
        m.relief(G, box(-8.0, -1.5, 8.0, top).difference(shapely.union_all(holes)), -.6, 0)
        for y, t, o in ledges:
            m.ledge(G, -8.2, 8.2, y, t, 0, o)
        pediment(m, G, 0, top, 8.6, 4.0, .3, 2.0)
        m.relief(G, disc(0, top + 1.5, .8, 4), .3, .36, GLASS, sides=False)
        if k == 2:
            for y0, y1 in ((.4, 6.5), (7.5, 14.9)):
                for x in (-6.6, -4.9, -3.0, 3.0, 4.9, 6.6):
                    m.block(G, x - .55, x + .55, y0 - 1.0, y0 + .3, 0, 1.2)
                    column(m, G.at([x, y0 + .3], .65), .45, y1 - y0 - .3)
                m.block(G, -7.4, 7.4, y1, y1 + .6, 0, 1.25)
            FR.figure(m, G, 0, 7.9, -1.4, 3.2, "coat", BRONZE)
            dial(m, G, 0, top - 1.0, .95, .75)
    for a, b in corners:                                                                    # closed pavilions in the corners
        front(m, a, b, dict(bays=1, rows=[dict(y=.8, high=3.6, wide=1.5, top="arch"), dict(y=8.4, high=3.6, wide=1.5, top="arch")], ledges=ledges), top)
    yard = Polygon([a for s in sides for a in s])

    def kind(p, n, l):
        if yard.buffer(.8).contains(Point(p)):
            return None                                                                     # drawn above
        inside = whole.convex_hull.buffer(-6).contains(Point(p))
        return SOLDIERS_YARD if inside else SOLDIERS_FRONT if l > 6 else SOLDIERS
    slope = [(.35, 16.4), (7.6, 24.6)]
    shell(m, [(high, top, slope, walls(m, kind)), (low, 7.0, [(.3, 7.1), (5.0, 10.9)], walls(m, lambda p, n, l: SOLDIERS_LOW, bare=3)),
        *((g, 4.0, [(.3, 4.1), (2.4, 6.4)], walls(m, lambda p, n, l: dict(bays=1, rows=[dict(y=.2, high=2.7, wide=1.3, top="arch", fill="door")], rough=[(-.2, 3.4, .5)], ledges=[(3.5, .5, .25)]))) for g in guards)])
    # The ends of the north front: a gable full of arms on each side.
    for v, w in ((94.5, 1), (-89.6, -1)):
        F = Frame((-65.9 if w > 0 else -66.5, v, 0), (-1, 0, 0))
        m.relief(F, box(-4.4, top, 4.4, 19.4), -2.5, -.1)
        m.relief(F, Polygon([(-4.8, 19.4), (4.8, 19.4), (2.4, 22.4), (0, 23.4), (-2.4, 22.4)]), -2.5, -.1)
        for x in (-2.4, 2.4):
            q = box(x - .7, 17.0, x + .7, 18.8)
            m.relief(F, q, -.1, -.06, GLASS, sides=False)
            m.relief(F, q.buffer(.16, join_style="mitre").difference(q), -.1, .02)
        m.ledge(F, -4.7, 4.7, 19.2, .4, -.1, .35)
        rng = np.random.default_rng(3)
        m.buds(F.at(np.column_stack([rng.uniform(-3.2, 3.2, 16), rng.uniform(19.9, 21.6, 16)]), rng.uniform(-.1, .15, 16)), rng.uniform(.25, .6, (16, 3)))
        for x in (-5.4, 5.4):
            m.lathe(F.at([x, top], -.5), [(.4, 0), (.4, .8), (.55, 1.0), (.3, 1.3), (.42, 1.8), (.1, 2.6)], 8)
    for v in (-80, -66, -55, -37, -25, -11, 16, 30, 41, 58, 70, 84):
        chimney(m, -56.0, v, (0, 1), 2.4, 19.0, 26.4, .9, False, BRICK)
    # The portal: an arch 19 m wide around Louis XIV on his horse.
    F = Frame((-66.4, c, 0), (-1, 0, 0))
    half = 9.7
    arch = shapely.union(box(-half, 14.4, half, 14.8), Point(0, 14.6).buffer(half, quad_segs=14).intersection(box(-half, 14.6, half, 30)))
    field = Point(0, 14.9).buffer(7.3, quad_segs=14).intersection(box(-half, 15.2, half, 30))
    m.relief(F, arch.difference(field), -8.5, 0)
    m.relief(F, field, -1.6, -1.55, sides=False)
    ring = Point(0, 14.6).buffer(half + .15, quad_segs=14).difference(Point(0, 14.6).buffer(half - .5, quad_segs=14)).intersection(box(-20, 14.6, 20, 30))
    m.relief(F, ring, 0, .55)
    ring = Point(0, 14.9).buffer(7.75, quad_segs=14).difference(Point(0, 14.9).buffer(7.3, quad_segs=14)).intersection(box(-20, 15.2, 20, 30))
    m.relief(F, ring, 0, .3)
    for a in np.linspace(.12, np.pi - .12, 17):
        m.buds(F.at([8.45 * np.cos(a), 14.7 + 8.45 * np.sin(a)], .02), (.42, .3, .42))
    FR.figure(m, F, 0, 16.6, -1.2, 4.6, "ride_louis14", STONE)
    m.block(F, -2.6, 2.6, 15.2, 16.6, -1.6, -.4)
    for e in (-1, 1):
        FR.figure(m, F, e * 4.4, 15.2, -1.0, 2.6, "seated", STONE, 2 + e)
    door = round_top(4.0, 9.0, 0, -1.5, 8)
    holes = [door]
    FR.filling(m, F, door.intersection(box(-3, 0, 3, 9)), 0, 0, 4.0, 7.5, "door", 0, .9)
    m.relief(F, door.buffer(.5).difference(door).intersection(box(-4, 0, 4, 9)), 0, .2)
    for x in (-5.0, 0, 5.0):
        q = box(x - .95, 9.4, x + .95, 13.2)
        holes.append(q)
        FR.filling(m, F, q, x, 9.4, 1.9, 3.8, "win", 0, .4)
        m.relief(F, q.buffer(.2, join_style="mitre").difference(q), 0, .1)
        FR.crown(m, F, "flat", x, 13.3, 1.9)
    for x in (-5.0, 5.0):
        q = disc(x, 6.6, .95, 5)
        holes.append(q)
        m.relief(F, q, -.4, -.38, GLASS, sides=False)
        m.relief(F, q.buffer(.3).difference(q), 0, .18)
        m.relief(F, box(x - 1.3, 1.0, x + 1.3, 4.9), 0, .1)
    wall(m, F, 0, box(-half, -1.5, half, 14.6), holes, .5)
    for x in (-8.6, -7.2, -2.6, 2.6, 7.2, 8.6):
        LV.pilaster(m, F, x, .95, .8, 13.4, .35)
    m.ledge(F, -half - .3, half + .3, 13.5, 1.1, 0, .7)
    m.ledge(F, -half, half, 0, .7, 0, .25)
    for e in (-1, 1):
        q = F.at(np.array([[e * half, -1.5], [e * half, -1.5], [e * half, 14.8], [e * half, 14.8]]), np.array([0, -5.5, -5.5, 0]))
        m.quads([q], [F.r * e], STONE)
        m.block(F, e * 8.0 - 1.3, e * 8.0 + 1.3, -1.5, 1.7, .3, 2.9)                       # Mars and Minerva, by Coustou
        m.ledge(F, e * 8.0 - 1.35, e * 8.0 + 1.35, 1.4, .3, 2.9, .15)
        FR.figure(m, F, e * 8.0, 1.7, 1.5, 3.4, "seated", STONE, 5 + e)
    # The soldiers' church: a nave behind low aisles.
    for e in (-1, 1):
        v = c + (12.4 if e > 0 else -12.6)
        a, b = ((63.0, v), (127.0, v)) if e < 0 else ((127.0, v), (63.0, v))
        front(m, a, b, dict(pitch=6.6, rows=[dict(y=2.0, high=4.4, wide=2.2, top="arch", fill="fine")], ledges=[(-.1, .5, .2), (8.6, .9, .5)]), 9.5)
        a, b = ((63.0, c + e * 9.0), (127.0, c + e * 9.0)) if e < 0 else ((127.0, c + e * 9.0), (63.0, c + e * 9.0))
        front(m, a, b, dict(pitch=6.6, rows=[dict(y=15.8, high=3.6, wide=2.4, top="arch", fill="fine")], order=[(12.0, 20.2, .9, .3, "strip")], ledges=[(20.4, 1.0, .6)]), 21.4, low=11.0)
        plane(m, [(63.0, v + e * .3, 9.5), (127.0, v + e * .3, 9.5), (127.0, c + e * 8.9, 14.0), (63.0, c + e * 8.9, 14.0)], SLATE)
        plane(m, [(63.0, c + e * 9.6, 21.3), (129.0, c + e * 9.6, 21.3), (129.0, c, 31.0), (63.0, c, 31.0)], SLATE)
    for u, way in ((63.0, -1), (127.6, 1)):
        F = Frame((u, c, 0), (way, 0, 0))
        m.relief(F, Polygon([(-9.2, 9), (9.2, 9), (9.2, 21.3), (0, 30.9), (-9.2, 21.3)]), -.3, 0)
        m.relief(F, box(-12.4, -1.5, 12.4, 9.5).union(Polygon([(-12.4, 9.5), (12.4, 9.5), (9, 14), (-9, 14)])), -.3, 0)
    m.lathe((66.5, c, 29.5), [(1.3, 0), (1.3, 2.0), (1.6, 2.1), (1.1, 2.4), (1.1, 5.0), (1.5, 5.2), (.9, 6.4), (.1, 8.2), (.05, 10.0)], 8, LEAD, True)
    # The guns of the triumphal battery, on the terrace before the moat, which lies some 2 m below the courts.
    for v, z in zip((*np.arange(22.0, 44.0, 4.0), *np.arange(-39.0, -17.0, 4.0)), (-2.42, -2.31, -2.2, -2.03, -1.94, -1.95, -1.95, -1.98, -2.07, -2.15, -2.21, -2.31)):
        cannon(m, (-184.0, v), (-1, 0), 1.3, z)
    for u in np.arange(-32.0, 46.0, 5.2):                                                   # and others along the walls of the court
        if abs(u - 3) > 9:
            for v, way in ((31.0, -1), (-26.2, 1)):
                cannon(m, (u, v), (0, way), .9, np.interp(u, (-32, 0, 25, 41), (.2, .4, .5, .58)))
    solid = shapely.union_all([high.difference(shapely.union_all(walks)), low, chapel, bow, *piers, *guards, box(-69.4, c - 9.4, -66, c - 6.6), box(-69.4, c + 6.6, -66, c + 9.4)])
    return solid


def cannon(m, at, way, k=1.0, z=0.0):
    """A bronze gun of the 17th century on its carriage. z: the height of the ground there."""
    F = Frame((*at, z), (*way, 0))
    G = F.cut(0)                                                                            # its x runs along the barrel
    for i in range(10):
        a, b = i * np.pi / 5, (i + 1) * np.pi / 5
        line = np.array([(-1.6, .20), (-1.45, .24), (-.2, .21), (-.15, .18), (1.2, .14), (1.3, .19), (1.45, .17)]) * k
        for (x0, r0), (x1, r1) in zip(line[:-1], line[1:]):
            y0, y1 = 1.05 * k + (x0 + 1.6 * k) * .06, 1.05 * k + (x1 + 1.6 * k) * .06
            p = [F.at([r * np.cos(t), y + r * np.sin(t)], x) for x, y, r, t in ((x0, y0, r0, a), (x1, y1, r1, a), (x1, y1, r1, b), (x0, y0, r0, b))]
            n = F.r * np.cos((a + b) / 2) + UP * np.sin((a + b) / 2)
            m.quads([p], [n], BRONZE)
    for e in (-1, 1):
        H = Frame(F.at([e * .34 * k, 0], 0), F.r * e)
        side_ = Polygon([(-1.0, .85), (.9, .85), (2.1, .05), (2.3, .05), (2.3, .25), (1.0, 1.15), (-.9, 1.2)]) if e > 0 else Polygon([(1.0, .85), (-.9, .85), (-2.1, .05), (-2.3, .05), (-2.3, .25), (-1.0, 1.15), (.9, 1.2)])
        m.relief(H, shapely.affinity.scale(side_, k, k, origin=(0, 0)), -.08, .04, WOOD, back=True)
        W = Frame(F.at([e * .62 * k, .62 * k], .25 * k), F.r * e)
        rim = Point(0, 0).buffer(.62 * k, quad_segs=5)
        spokes = shapely.union_all([LineString([(0, 0), (.6 * k * np.cos(t), .6 * k * np.sin(t))]).buffer(.04 * k, quad_segs=1) for t in np.arange(10) * np.pi / 5])
        m.relief(W, shapely.union_all([rim.difference(Point(0, 0).buffer(.5 * k, quad_segs=5)), spokes, Point(0, 0).buffer(.12 * k, quad_segs=2)]), -.05, .05, WOOD, back=True)


# --- The Tribunal de commerce -----------------------------------------------------------------------------------------------------------------

JUDGES = [(-.1, .5, .15), (9.0, .8, .45), (10.6, .3, .15), (16.8, .4, .25), (19.0, 1.0, .85)]
JUDGE_ROWS = [dict(y=1.3, high=3.0, wide=1.8, crown="flat"), dict(y=6.2, high=2.2, wide=2.0), dict(y=10.9, high=3.8, wide=1.7, crown="both", fill="cross"), dict(y=17.4, high=1.2, wide=1.6, sill=False)]
JUDGE = dict(pitch=5.4, rows=JUDGE_ROWS, order=[(.4, 8.6, .9, .22, "flat"), (10.7, 16.8, .8, .2, "flat")], ledges=JUDGES, dormers=dict(kind="round", y=.5, wide=1.2, high=2.3))
JUDGE_END = dict(bays=1, rows=[dict(y=1.0, high=6.4, wide=2.1, fill="cross", crown="flat"), *JUDGE_ROWS[2:]], order=JUDGE["order"], ledges=JUDGES, dormers=dict(kind="round", y=.5, wide=1.0, high=1.9))
JUDGE_COURT = dict(pitch=4.6, rows=[dict(y=1.0, high=4.4, wide=1.8, top="arch"), dict(y=10.9, high=3.6, wide=1.6), dict(y=17.4, high=1.2, wide=1.5)], ledges=[(9.0, .5, .3), (19.2, .8, .5)])


def commerce(m, plans):
    """Bailly, 1865. u: along the quay away from the Boulevard du Palais, v: to the river. The dome stands there to close the view down the Boulevard de Sébastopol."""
    main = max(plans.values(), key=lambda p: p.area)
    whole = Polygon(main.exterior).buffer(1.6, join_style="mitre").buffer(-3.2, join_style="mitre").buffer(1.6, join_style="mitre").simplify(.5)
    u0, _, u1, v1 = whole.bounds
    hall, well = box(13.8, -11.0, 28.0, 12.0), box(16.0, -29.0, 24.0, -18.0)
    top = 20.0
    a0, a1 = -10.9, 6.2
    porch = whole.intersection(box(a0, v1 - 4.6, a1, 60))
    body = whole.difference(shapely.union_all([hall, well, porch]).buffer(.01, join_style="mitre"))
    river = lambda p, n: n[1] > .8 and p[1] > v1 - 4
    def kind(p, n, l):
        if hall.buffer(.5).contains(Point(p)) or well.buffer(.5).contains(Point(p)):
            return JUDGE_COURT
        if river(p, n):
            return JUDGE_END if l < 9 else JUDGE
        return JUDGE if l > 9 else dict(JUDGE_END, rows=[], dormers=None)
    shell(m, [(body, top, mansard(top, 3.6, 1.3, .9, 5.0), walls(m, kind)), (porch, top + 4.4, FLAT, walls(m, lambda p, n, l: None if n[1] > .8 else dict(rows=[])))])
    glass = [(13.8, -11.0), (28.0, -11.0), (28.0, 12.0), (13.8, 12.0)]
    m.add(np.array([[(*glass[0], 18.0), (*glass[1], 18.0), (*glass[2], 18.0)], [(*glass[0], 18.0), (*glass[2], 18.0), (*glass[3], 18.0)]]), np.tile(UP, (2, 1)), GLASS)
    # The entrance: three arched doors, pilasters with statues before them, and an attic with a curved gable.
    y = porch.bounds[3]
    F, l = between((a1, y), (a0, y))
    s = dict(bays=3, rows=[dict(y=.1, high=7.2, wide=3.6, top="arch", fill="door", sill=False, crown="key"), dict(y=10.9, high=3.9, wide=1.8, fill="cross", crown="both")], ledges=JUDGES)
    front(m, (a1, y), (a0, y), s, top + 4.4)
    for i in range(4):
        x = -l / 2 + .7 + i * (l - 1.4) / 3
        LV.pilaster(m, F, x, .95, .3, 8.8, .7)
        m.block(F, x - .75, x + .75, 8.8, 10.9, 0, 1.0)
        LV.pilaster(m, F, x, .85, 10.9, 16.8, .3)
        FR.figure(m, F, x, 10.9, .55, 2.9, "robe", luck=i)
        FR.figure(m, F, x, 20.2, .35, 3.0, "queen", luck=i)
        m.block(F, x - .5, x + .5, 23.3, 24.5, 0, .5)
    m.ledge(F, -l / 2, l / 2, 23.7, .6, 0, .6)
    for x in (-l / 3, 0, l / 3):
        q = box(x - 1.9, 20.9, x + 1.9, 23.1)
        m.relief(F, q.difference(q.buffer(-.15, join_style="mitre")), 0, .12)
        m.buds(F.at([[x, 22.0], [x - .5, 22.1], [x + .5, 22.1], [x, 22.8]], .06), (.5, .16, .5))
    gable = Point(0, 24.3).buffer(3.1, quad_segs=6).intersection(box(-4, 24.3, 4, 30))
    gable = shapely.affinity.scale(gable, 1.05, .82, origin=(0, 24.3))
    m.relief(F, gable, -.8, .1)
    m.relief(F, gable.difference(gable.buffer(-.4)), .1, .5)
    m.buds(F.at([[0, 25.4], [0, 26.4], [-.9, 25.0], [.9, 25.0], [0, 27.3]], .2), np.array([[.8, .4, .8], [.6, .4, .6], [.7, .3, .4], [.7, .3, .4], [.5, .4, .5]]))
    for u in (*np.arange(17.0, 40.0, 5.4), -14.5, 9.5):
        chimney(m, u, y - 4.6, (1, 0), 2.6, 22.5, 25.9, .9)
    for v in np.arange(-26.0, 22.0, 11.0):
        for u in (u0 + 5.4, u1 - 5.4):
            chimney(m, u, v, (0, 1), 2.6, 22.5, 25.9, .9)
    # The dome: eight sides with a round window each.
    c = np.array([-.2, .2, 0.0])
    t0 = np.radians(23.0)                                                                  # its sides lie square to the bridge
    m.lathe(c, [(9.3, 22.0), (9.3, 27.0), (9.7, 27.3), (9.7, 27.9), (8.3, 28.1), (8.3, 33.4), (9.0, 33.8), (9.0, 34.5), (7.9, 34.7)], 8, STONE, True, np.pi / 8 + t0)
    for i in range(8):
        a = i * np.pi / 4 + t0
        n = np.array([np.cos(a), np.sin(a), 0])
        F = Frame(c + n * 8.3 * np.cos(np.pi / 8), n)
        q = disc(0, 31.3, 1.35, 6)
        m.relief(F, q, 0, .04, GLASS, sides=False)
        m.relief(F, shapely.union_all([box(-1.3, 31.27, 1.3, 31.33), box(-.03, 30, .03, 32.6), box(-1.2, 30.6, 1.2, 30.66), box(-1.2, 31.95, 1.2, 32.01)]), .04, .07, PAINT)
        m.relief(F, disc(0, 31.3, 1.9, 6).difference(q), 0, .45)
        top_ = shapely.affinity.scale(Point(0, 33.2).buffer(2.4, quad_segs=5).intersection(box(-3, 33.2, 3, 36)), 1, .95, origin=(0, 33.2))
        m.relief(F, top_, -1.4, .35)
        m.buds(F.at([[0, 34.2], [-.8, 33.9], [.8, 33.9], [0, 35.4]], .4), np.array([[.5, .3, .6], [.6, .25, .35], [.6, .25, .35], [.4, .3, .4]]))
        b = a + np.pi / 8
        e = np.array([np.cos(b), np.sin(b), 0])
        G = Frame(c + e * 8.0, e)
        m.block(G, -.75, .75, 28.1, 33.8, -.6, .75)
        m.block(G, -.95, .95, 33.8, 34.6, -.6, 1.0)
        m.lathe(c + e * 8.4 + UP * 34.6, [(.5, 0), (.3, .3), (.65, .9), (.6, 1.3), (.35, 1.6), (.4, 1.8), (.1, 2.3)], 8)
    t = np.radians(np.linspace(0, 72, 9))
    line = [(7.9 * np.cos(q) ** .85, 34.7 + 9.2 * np.sin(q)) for q in t]
    m.lathe(c, line, 8, SLATE, True, np.pi / 8 + t0)
    for i in range(8):                                                                      # ribs of zinc, and small round windows
        a = i * np.pi / 4 + np.pi / 8 + t0
        e, r = np.array([np.cos(a), np.sin(a), 0]), np.array([-np.sin(a), np.cos(a), 0])
        for (r0, h0), (r1, h1) in zip(line[:-1], line[1:]):
            p, q = c + e * (r0 + .12) + UP * h0, c + e * (r1 + .12) + UP * h1
            plane(m, [p - r * .22, p + r * .22, q + r * .22, q - r * .22], LEAD)
        a -= np.pi / 8
        n = np.array([np.cos(a), np.sin(a), 0])
        F = Frame(c + n * 5.6, n)
        m.relief(F, disc(0, 40.2, .62, 4).difference(disc(0, 40.2, .4, 4)), -1.2, .35, LEAD)
        m.relief(F, disc(0, 40.2, .4, 4), 0, .1, DARK)
    m.lathe(c, [(2.7, 43.2), (3.1, 43.5), (3.1, 44.6), (2.7, 44.7), (2.6, 44.9), (1.5, 45.6), (.9, 46.6), (.5, 47.0), (.6, 47.4), (.2, 48.2), (.06, 52.5)], 8, LEAD, True, np.pi / 8 + t0)
    return whole


# --- The court of the Palais Bourbon --------------------------------------------------------------------------------------------------------------

DEPUTIES = dict(pitch=3.4, rows=[dict(y=1.0, high=2.1, wide=1.5, sill=False, frame=0), dict(y=4.6, high=3.3, wide=1.5, crown="flat"), dict(y=9.3, high=1.7, wide=1.45)], rough=[(-.2, 3.9, .42)],
    ledges=[(4.0, .25, .15), (11.2, .7, .6)], rail=1.5)
DEPUTIES_HIGH = dict(DEPUTIES, pitch=4.3, rows=[*DEPUTIES["rows"], dict(y=14.0, high=1.7, wide=1.45)], ledges=[*DEPUTIES["ledges"], (12.0, .2, .2), (13.5, .2, .15), (16.8, .5, .4)], rail=None, dormers=dict(kind="round", y=.1, wide=1.1, high=1.6))


def bourbon_court(m, plans):
    """What lies behind the portico: the gate of 1765 on the Place du Palais-Bourbon, the court of honour and the assembly hall. u: along the square, v: to the river."""
    main, hall, river = (plans["0000000" + k] for k in ("253246142", "241927831", "241927830"))
    gate = box(-14.05, -62, 9.5, -53)
    towers = [main.intersection(q) for q in (box(-29.2, -70, -14.05, -49), box(9.5, -70, 40, -50.5))]
    corner = main.intersection(box(-100, -70, -81.5, -50))
    nave = box(-5.4, 33.9, 6.9, 58.6)
    rest = main.difference(shapely.union_all([gate, *towers, corner, nave]).buffer(.02, join_style="mitre"))
    square = lambda p, n, l: DEPUTIES if l > 2.6 else dict(DEPUTIES, rows=[], rail=None)
    shell(m, [(rest, 11.9, [(.7, 13.3), (6.5, 15.6)], walls(m, square)), *((q, 17.2, [(.5, 17.3), (1.6, 19.6), (5.0, 20.4)], walls(m, lambda p, n, l: DEPUTIES_HIGH)) for q in (*towers, corner)),
        (nave, 12.6, None, walls(m, lambda p, n, l: None if n[1] < -.8 else dict(rows=[]))), (hall, 17.4, FLAT, walls(m, lambda p, n, l: dict(rows=[], ledges=[(16.4, .8, .5)]))),
        (river, 25.2, [(.6, 25.4), (8.0, 29.2)], walls(m, lambda p, n, l: dict(rows=[], ledges=[(15.0, .5, .3), (24.2, .9, .6)])))])
    # The gate: a portal between two open colonnades, eight columns on each side.
    y0, y1 = -60.0, -53.8
    mid = -2.3
    F, _ = between((mid - 12, y0), (mid + 12, y0))
    G, _ = between((mid + 12, y1), (mid - 12, y1))
    ends = 11.75
    for e in (-1, 1):
        for H in (F, G):
            lo, hi = min(e * 2.95, e * ends), max(e * 2.95, e * ends)
            m.block(H, lo, hi, -1.5, 2.2, -1.1, 0)
            m.ledge(H, lo, hi, 1.95, .25, 0, .12)
            for x in (4.15, 6.5, 8.9, 11.2):
                column(m, H.at([e * x, 2.2], -.55), .45, 7.8)
            for a, b in ((4.15, 6.5), (6.5, 8.9), (8.9, 11.2)):
                FR.grille(m, H, min(e * a, e * b) + .45, max(e * a, e * b) - .45, 2.2, 4.4, -.55)
            m.block(H, lo, hi, 10.0, 11.9, -1.1, -.02)
            m.ledge(H, lo, hi, 10.7, .2, -.02, .12)
            m.ledge(H, lo, hi, 11.4, .5, -.02, .6)
            balustrade(m, H, lo, hi, 11.9, 1.45, -.1, 2.4)
        area = quad((mid + e * 2.9, y0), (mid + e * ends, y0), (mid + e * ends, y1), (mid + e * 2.9, y1))
        FR.slab(m, area, 10.0, up=False)
        FR.slab(m, area, 11.95, LEAD)
        FR.slab(m, area, .15)
    way = round_top(3.7, 8.7 + 1.5, 0, -1.5, 8)
    for H in (F, G):
        m.relief(H, box(-2.95, -1.5, 2.95, 11.9).difference(way), -.6, .55)
        ring = way.buffer(.4).difference(way).intersection(box(-3, 0, 3, 12))
        m.relief(H, ring, .55, .75)
        for e in (-1, 1):
            m.block(H, e * 2.75 - .7, e * 2.75 + .7, -1.5, 2.2, .5, 1.6)
            column(m, H.at([e * 2.75, 2.2], 1.05), .48, 7.8)
        m.block(H, -3.5, 3.5, 10.0, 11.9, .5, 1.6)
        m.ledge(H, -3.5, 3.5, 11.4, .5, 1.6, .6)
        m.block(H, -2.6, 2.6, 10.3, 11.1, 1.6, 1.72)
        m.block(H, -2.9, 2.9, 11.9, 14.6, -.5, 1.2)
        m.ledge(H, -3.0, 3.0, 14.3, .4, 1.2, .3)
        for e in (-1, 1):
            m.relief(H, Polygon([(e * 2.9, 11.9), (e * 4.0, 11.9), (e * 3.7, 12.8), (e * 2.9, 14.0)]), -.3, .9)
        dial(m, H, 0, 13.15, .95, 1.2)
    m.relief(F.moved(z=-.9), way.intersection(box(-3, 0, 3, 7.0)), -.2, 0, WOOD, back=True)
    m.relief(F.moved(z=-.9), way.intersection(box(-3, 7.0, 3, 9)), -.2, .1, WOOD, back=True)
    for e in (-1, 1):
        for y in (.6, 2.0, 3.4, 5.0):
            m.relief(F.moved(z=-.9), disc(e * .9, y + .7, .5, 3).difference(disc(e * .9, y + .7, .36, 3)), 0, .06, WOOD)
        q = [(mid + e * 1.85, y0 - .5, 0), (mid + e * 1.85, y1 + .5, 0), (mid + e * 1.85, y1 + .5, 7.2), (mid + e * 1.85, y0 - .5, 7.2)]
        plane(m, q[::e], STONE)
        plane(m, [(mid + e * 2.95, y0, -1), (mid + e * 2.95, y1, -1), (mid + e * 2.95, y1, 10), (mid + e * 2.95, y0, 10)][::-e], STONE)
    m.lathe((mid, y0 + .4, 14.6), [(.05, 0), (.035, 4.6), (.1, 4.7), (0, 4.9)], 6, IRON)
    # The portico of the court.
    F, l = between((-5.4, 33.95), (6.9, 33.95))
    front(m, (-5.4, 33.95), (6.9, 33.95), dict(bays=3, rows=[dict(y=1.3, high=4.6, wide=1.7, fill="door", crown="flat", sill=False), dict(y=7.4, high=2.0, wide=1.5)]), 12.6)
    FR.portico(m, F, -6.0, 6.0, 4, 1.2, 10.6, 3.2, .55, 2.0, 3.6, 6.0)
    from monuments import steps
    steps(m, F, -6.0, 6.0, 6.2, 3.9, 0, 1.2, 7)
    m.block(F, -6.0, 6.0, -.5, 1.2, 0, 3.9)
    FR.gable_roof(m, (.75, 36.0), (.75, 58.6), 6.3, 12.7, 17.6, LEAD)
    # The hall is a half circle with a glass eye.
    c, r = np.array([1.5, 58.6]), 16.7
    line = [(r, 17.0), (r, 20.4), (r + .4, 20.5), (r + .4, 20.9), (13.0, 23.2), (8.6, 24.9), (6.4, 25.3), (6.4, 25.6), (3.5, 26.5), (0.0, 26.8)]
    a = np.linspace(-np.pi * .03, np.pi * 1.0, 25) - .1
    e = np.column_stack([np.cos(a), np.sin(a)])
    for k, ((r0, h0), (r1, h1)) in enumerate(zip(line[:-1], line[1:])):
        for p, q in zip(e[:-1], e[1:]):
            plane(m, [(*(c + p * r0), h0), (*(c + q * r0), h0), (*(c + q * r1), h1), (*(c + p * r1), h1)], STONE if k < 3 else GLASS if k > 6 else SLATE)
    H = Frame((*(c + (e[0] + e[-1]) / 2 * 0), 0), (e[0][1] * 0 - .1, -1, 0))
    m.relief(H, Polygon([(-r, 14), (r, 14), *[(x, h) for x, h in line[1:]], *[(-x, h) for x, h in line[-2:0:-1]]]), -.1, .3)
    return shapely.union_all([rest, *towers, corner, nave, hall, river, *(box(mid + min(e * 1.85, e * ends), y0 - 1.5, mid + max(e * 1.85, e * ends), y0 + 1.2) for e in (-1, 1)), *(box(mid + min(e * 1.85, e * ends), y1 - 1.2, mid + max(e * 1.85, e * ends), y1 + 1.5) for e in (-1, 1)), box(-5.4, 27.6, 6.9, 34)])


# --- The Sorbonne -----------------------------------------------------------------------------------------------------------------------------------

SCHOLARS = [(-.1, .5, .15), (6.6, .7, .4), (15.2, 1.1, .8)]
SCHOLAR_ROWS = [dict(y=1.3, high=3.9, wide=1.7, top="seg", crown="key"), dict(y=8.0, high=3.7, wide=1.6, crown="flat"), dict(y=12.6, high=2.0, wide=1.5)]
SCHOLAR = dict(pitch=4.1, rows=SCHOLAR_ROWS, rough=[(.4, 6.5, .5)], ledges=SCHOLARS, dormers=dict(kind="stone", y=.3, wide=1.3, high=2.3, every=2))
SCHOLAR_YARD = dict(SCHOLAR, rough=(), pitch=4.4)
SCHOLAR_COURT = dict(pitch=4.3, rows=[dict(y=1.0, high=4.4, wide=1.9, top="arch", sill=False), dict(y=8.0, high=4.0, wide=1.7, crown="gable"), dict(y=13.0, high=1.8, wide=1.6)], ledges=SCHOLARS,
    order=[(7.4, 15.2, .6, .14, "strip")], dormers=dict(kind="tall", y=.3, wide=1.2, high=2.2, every=2))
SCHOLAR_FRONT = dict(pitch=5.4, rows=[dict(y=1.6, high=5.0, wide=2.4, top="arch", crown="key"), dict(y=9.6, high=4.6, wide=2.3, top="arch"), dict(y=15.6, high=1.9, wide=1.6)], rough=[(.4, 7.4, .55)],
    order=[(9.2, 18.0, .9, .3, "flat")], ledges=[(-.1, .9, .3), (7.5, .9, .5), (18.6, 1.3, .95)], dormers=dict(kind="round", y=1.0, wide=1.6, high=2.6))
SCHOLAR_MIDDLE = dict(SCHOLAR_FRONT, bays=5, order=[(9.2, 18.0, .95, .75, "round")], dormers=None)


def sorbonne_halls(m, plans):
    """Nénot, 1885 to 1901, around Richelieu's chapel, which stands by itself. u: down the hill to the Rue des Écoles, v: to the Rue de la Sorbonne. The hill rises by 12 m."""
    whole = max(plans.values(), key=lambda p: p.area)
    north = whole.intersection(box(98.5, -70, 130, 40))
    parts = [(3.6, box(41.9, -70, 98.5, 40)), (4.7, box(-28.8, -70, 41.9, 40)), (7.5, box(-86.0, -70, -28.8, 40)), (10.4, box(-150, -70, -86.0, 40))]
    court = box(-28.6, -9.6, 41.8, 18.8)
    for base, zone in parts:
        shape = whole.intersection(zone)
        halls = [q for q in ([box(53.0, -31.0, 97.0, 3.0)] if base == 3.6 else [])]                       # the great amphitheatre, lower and with a skylight
        shape = shape.difference(shapely.union_all(halls).buffer(.02)) if halls else shape
        with FR.raised(m, base):
            def kind(p, n, l):
                if court.buffer(.8).contains(Point(p)):
                    return SCHOLAR_COURT
                return SCHOLAR if p[1] < -54 or p[1] > 23 or p[0] < -100 else SCHOLAR_YARD
            list_ = [(shape, 16.3, [(.5, 16.6), (2.3, 21.2), (6.0, 23.2)], walls(m, kind))]
            list_ += [(q, 13.0, [(.5, 13.2), (14.0, 15.6)], walls(m, lambda p, n, l: dict(rows=[]))) for q in halls]
            shell(m, list_)
            if halls:
                m.lathe((72.0, -15.0, 15.0), [(9.0, 0), (9.0, 1.6), (6.0, 3.2), (0, 3.8)], 4, GLASS, True, np.pi / 4)
    # The ends of the court: a flight of arches under a clock towards the north.
    with FR.raised(m, 4.7):
        F, l = between((41.8, -9.2), (41.8, 17.4))
        F = Frame((41.75, 4.0, 0), (-1, 0, 0))
        for x in np.arange(-10.4, 10.5, 5.2):
            LV.pilaster(m, F, x, .7, 7.4, 15.0, .3)
        dial(m, F, 0, 17.9, 1.0, .5)
        m.block(F, -1.8, 1.8, 15.9, 19.4, -1.5, .5)
        pediment(m, F, 0, 19.4, 2.2, 1.3, .5, 1.6)
        for v0, n in ((-9.2, (0, 1, 0)), (17.9, (0, -1, 0))):                               # sundials and stairs of stone on the long sides
            F = Frame((6.5, v0, 0), n)
            m.block(F, -2.4, 2.4, 15.9, 19.6, -1.6, .5)
            pediment(m, F, 0, 19.6, 2.7, 1.5, .5, 1.6)
            m.relief(F, disc(0, 17.8, 1.2, 5).difference(disc(0, 17.8, 1.0, 5)), .5, .62)
    # The front on the Rue des Écoles: two pavilions with curved gables, five bays with statues between them.
    top = 20.4
    rest = [north.intersection(box(98.5, a, 130, b)) for a, b in ((-70, -40.6), (8.4, 40))]
    middle = north.intersection(box(98.5, -29.3, 130, -2.9))
    ends = [north.intersection(box(98.5, a, 130, b)) for a, b in ((-40.6, -29.3), (-2.9, 8.4))]
    face = 113.6
    down = lambda p, n, l: SCHOLAR_FRONT if n[0] > .8 or abs(n[1]) > .8 and p[0] > 100 else None
    shell(m, [*((q, top, [(.8, 20.8), (3.0, 26.0), (6.5, 28.0)], walls(m, down)) for q in rest),
        (middle, top + 3.4, [(3.0, 23.8), (6.0, 30.6), (7.4, 31.4)], walls(m, lambda p, n, l: None)), *((q, top + 1.0, [(3.0, 21.4), (4.3, 28.6)], walls(m, lambda p, n, l: None)) for q in ends)])
    F, l = between((face, -29.3), (face, -2.9))
    front(m, (face, -29.3), (face, -2.9), SCHOLAR_MIDDLE, top + 3.2, gates=[(0, 2.9, 6.4, "door"), (-l / 5, 2.7, 6.0, "door"), (l / 5, 2.7, 6.0, "door")])
    for i in range(6):
        x = -l / 2 + .4 + i * (l - .8) / 5
        m.block(F, x - .75, x + .75, top - .5, top + .6, 0, 1.2)
        FR.figure(m, F, x, top + .6, .55, 2.7, "robe", luck=i)
    m.ledge(F, -l / 2, l / 2, top + 2.7, .5, 0, .4)
    m.block(F, -l / 2, l / 2, 18.0, 19.0, 0, 1.2)
    m.block(F, -1.3, 1.3, top + 3.2, top + 5.0, -1.2, .3)
    FR.figure(m, F, 0, top + 5.0, -.4, 3.0, "queen")
    for a, b in ((-40.6, -29.3), (-2.9, 8.4)):
        at = face + 1.0
        s = dict(bays=1, rows=[dict(y=1.6, high=5.0, wide=3.0, top="arch", crown="key"), dict(y=9.4, high=5.0, wide=3.0, top="arch", crown="key"), dict(y=15.7, high=1.9, wide=2.2)], rough=[(.4, 7.4, .55)], ledges=SCHOLAR_FRONT["ledges"])
        G, l = between((at, a), (at, b))
        front(m, (at, a), (at, b), s, top)
        for v, n in ((a, (0, -1, 0)), (b, (0, 1, 0))):
            m.relief(Frame((at - 1.5, v, 0), n), box(-1.5, -1.5, 1.5, top), -.1, 0)
        for x in (-4.9, -3.2, 3.2, 4.9):
            m.block(G, x - .75, x + .75, 8.4, 9.4, 0, 1.3)
            column(m, G.at([x, 9.4], .65), .5, 8.6)
        m.block(G, -l / 2, l / 2, 18.0, 19.3, 0, 1.3)
        m.ledge(G, -l / 2 - .3, l / 2 + .3, 19.3, 1.0, 1.3, .8)
        bow = shapely.affinity.scale(Point(0, 20.3).buffer(l / 2 + .3, quad_segs=8).intersection(box(-9, 20.3, 9, 40)), 1, .5, origin=(0, 20.3))
        m.relief(G, bow, -4.0, .5)
        m.relief(G, bow.difference(bow.buffer(-.6)), .5, 1.5)
        for e in (-1, 0, 1):
            FR.figure(m, G, e * 1.7, 20.4, .9, 2.1 if e else 2.6, "seated", luck=e + 2)
    # A lantern rides on the roof.
    c = np.array([106.0, -16.1, 30.8])
    m.lathe(c, [(2.0, 0), (2.0, 1.6), (2.4, 1.8), (1.5, 2.0), (1.5, 5.0), (2.0, 5.3), (1.5, 6.2), (.5, 7.4), (.35, 8.4), (.05, 11.0)], 8, LEAD, True)
    for i in range(8):
        a = i * np.pi / 4
        n = np.array([np.cos(a), np.sin(a), 0])
        m.relief(Frame(c + n * 1.42, n), round_top(.75, 2.4, 0, 2.3), 0, .05, DARK)
    return whole


#       place, direction of u (degrees from the east), level of its ground, houses of the register that it replaces
PLACES = {
    "commerce": (652062.0, 6861942.0, -23.0, 34.9, ("0000000245184820", "0000000245184821")),
    "bourbon_court": (650002.0, 6862590.0, -6.8, 32.0, ("0000000253246142", "0000000241927831", "0000000241927830")),
    "sorbonne_halls": (651820.0, 6861170.0, 70.3, 41.7, ("0000000241937889",)),
    "city_hall": (652488.2, 6862015.0, -24.6, 34.63, ("0000000245157267",)),
    "invalides": (649569.0, 6862050.0, -94.55, 37.4, ("0000002007005295", "0000002007005296", "0000000241926715", "0000000253244905", "0000000241926728", "0000000241926729", "0000000241926795", "0000000241926841"))}


def build(name, homes, survey, part=0):
    return PA.placed(PLACES[name], globals()[name], homes, survey, part)
