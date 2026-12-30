"""The monuments of the north-east for bake.py: Dalou's Triomphe de la République on the Place de la Nation with Ledoux's two columns and the two pavilions of
his toll gate, the Palais de la Porte Dorée, the church of the Saint-Esprit, the water towers of Rue du Télégraphe and the great rock of the zoo of Vincennes.

Places, directions and ground plans are those of the register and the laser scan. As in 1984: no name on the Palais de la Porte Dorée, which was the museum of
African and Oceanic arts.
Local coordinates (m): u and v as said for each building, z up from the ground.
"""
import math

import numpy as np
import shapely
import shapely.affinity
from scipy.ndimage import map_coordinates
from shapely.geometry import Point, Polygon, box

import churches_east as CE
import figures
import louvre as LV
import north_east
import palaces as PA
import sources
import towers as TW
from churches import GOLD, SLATE, TILE, between, column, opening, plane, round_top
from louvre import BRONZE, PAINT
from monuments import limb, paint, steps
from monuments_east import BRICK
from monuments_south import CONCRETE, bars
from monuments_west import PANE, blank, shell, slots
from notre_dame import DARK, GLASS, IRON, LEAD, STONE, UP, Frame, pointed, wall
from palaces import FLAT

RUBBLE, ROCK = 28, 52                                        # concrete, tinted like sandstone; and the rocks of the zoo, with stains (zoo_rocks.py)
FOUR = ((1.0, 0.0), (0.0, 1.0), (-1.0, 0.0), (0.0, -1.0))


# --- Place de la Nation -------------------------------------------------------------------------------------------------------------

def nation(m, plans):
    """Dalou, 1899: the Republic on a globe, on a chariot that two lions pull. u: the way they go, towards the centre of the city."""
    ring = [(9.6 + .5 * math.cos(8 * a)) * np.array([1.12 * math.cos(a), .92 * math.sin(a)]) for a in np.arange(64) * math.pi / 32]
    oval = Polygon(ring)
    TW.floor(m, oval, -.6, .42, STONE)
    TW.floor(m, oval.buffer(-.55), .30, .425, GLASS)
    foot = lambda k: Polygon([(6.9 * k * math.cos(a), 4.9 * k * math.sin(a)) for a in np.arange(24) * math.pi / 12])
    for k, z0, z1 in ((1.0, .3, 1.0), (.93, 1.0, 2.0), (.97, 2.0, 2.35)):
        TW.floor(m, foot(k), z0, z1, STONE)
    z = 2.35
    F = Frame((0, 0, 0), (1, 0, 0))
    m.block(F, -1.35, 1.35, z + 1.0, z + 1.25, -3.3, 1.1, BRONZE)                       # the floor of the chariot
    for e in (-1, 1):
        G = Frame((0, e * 1.35, 0), (0, e, 0))
        side = Polygon([(-3.4, z + 1.2), (1.2, z + 1.2), (1.2, z + 2.4), (.4, z + 2.9), (-1.2, z + 2.2), (-3.0, z + 2.5)] if e < 0 else [(3.4, z + 1.2), (-1.2, z + 1.2), (-1.2, z + 2.4), (-.4, z + 2.9), (1.2, z + 2.2), (3.0, z + 2.5)])
        m.relief(G, side, -.15, .05, BRONZE, back=True)
        for u in (-2.2, .4):
            r = 1.25 if u < 0 else .95
            c = Point((u if e < 0 else -u), z + r).buffer(r, quad_segs=6)
            q = c.centroid.coords[0]
            spokes = shapely.union_all([shapely.LineString([q, (q[0] + r * math.cos(a), q[1] + r * math.sin(a))]).buffer(.07) for a in np.arange(10) * math.pi / 5])
            m.relief(G, c.difference(c.buffer(-.2)).union(spokes).union(Point(q).buffer(.25)), .12, .34, BRONZE, back=True)
    m.block(F, -1.3, 1.3, z + 1.2, z + 2.3, 1.0, 1.2, BRONZE)
    s = np.linspace(-math.pi / 2, math.pi / 2, 9)
    m.lathe((-.9, 0, z + 1.2), [(1.25, 0), (1.35, .5), (.95, 1.1), (.75, 2.0), (.95, 2.5)], 12, BRONZE)
    m.lathe((-.9, 0, z + 4.4), [(1.05 * math.cos(a), 1.05 * math.sin(a)) for a in s], 18, BRONZE)               # the globe
    for a in np.arange(14) * 2 * math.pi / 14:                                                   # fruit and leaves around its foot
        m.buds((-.9 + 1.05 * math.cos(a), 1.05 * math.sin(a), z + 3.55 + .14 * math.sin(a * 5)), (.32, .32, .26), BRONZE)
    put = lambda G, name, x, y, out, high, turn=0, **more: figures.put(m, G, name, x, y, out, high, BRONZE, turn=turn, **more)
    put(F, "gown_step", 0, z + 5.42, -.9, 5.6)                                                   # the Republic
    for e in (-1, 1):
        put(F, "lion_walk", e * 1.05, z, 3.4, 2.75, flip=e < 0)
        bars(m, [(1.1, e * .45, z + 1.6)], [(4.4, e * .45, z + 1.7)], .06, BRONZE)
        for k in range(3):                                                                       # the chariot's curled sides
            a = np.linspace(0, 1.6 * math.pi, 9)
            limb(m, np.column_stack([-2.6 + 1.5 * k + (.55 - .05 * a) * np.cos(a), np.full(9, e * 1.55), z + 2.6 + .2 * k + (.55 - .05 * a) * np.sin(a)]), np.linspace(.17, .07, 9), BRONZE, 6)
    put(F, "genius", -1.05, z + 2.05, 2.75, 3.3)                                                  # Liberty with a torch, on the back of one lion
    put(Frame((-.2, 2.55, 0), (.86, .5, 0)), "push", 0, z, 0, 3.6, turn=-30)                        # Labour, with the hammer
    put(Frame((-.2, -2.55, 0), (.86, -.5, 0)), "gown_raise", 0, z, 0, 3.6, turn=25)                 # Justice
    put(Frame((.9, 2.9, 0), (0, 1, 0)), "putto", 0, z, 0, 3.0)
    put(Frame((.7, -2.9, 0), (0, -1, 0)), "putto", 0, z, 0, 3.0, flip=True)
    put(Frame((-1.9, 2.6, 0), (0, 1, 0)), "putto", 0, z, 0, 2.8, flip=True)
    put(Frame((-4.6, 0, 0), (-1, 0, 0)), "nymph_urn", 0, z, 0, 3.7)                                 # Peace throws flowers behind
    put(Frame((-4.3, 1.5, 0), (-.8, .6, 0)), "putto", 0, z, 0, 2.9)
    m.buds([(-5.4 + .35 * k, .9 * math.sin(k * 2.0), z + .12) for k in range(6)], (.3, .3, .2), BRONZE)
    return oval


def ledoux(m, plans):
    """A column of the Barrière du Trône, 1787, on a house in the shape of a cross; the winged figures and the statue are of 1845."""
    arm, half = 6.7, 3.5
    cross = shapely.union(box(-arm, -half, arm, half), box(-half, -arm, half, arm))
    for d in FOUR:
        F = Frame((d[0] * arm, d[1] * arm, 0), (*d, 0))
        door = box(-.95, 0, .95, 3.4)
        opening(m, F, 0, door, .7, .3, DARK)
        wall(m, F, 0, box(-half, -1.0, half, 6.2).union(Polygon([(-half, 6.2), (half, 6.2), (0, 7.5)])), [door], .7)
        m.ledge(F, -half - .1, half + .1, 5.5, .7, 0, .5)
        m.strip(F, -half - .1, half + .1, [(.0, -1.0), (.2, -1.0), (.2, .7), (0, .8)], STONE)
        for e in (-1, 1):
            G = Frame((d[0] * (arm + half) / 2 - d[1] * e * half, d[1] * (arm + half) / 2 + d[0] * e * half, 0), (-d[1] * e, d[0] * e, 0))
            w = (arm - half) / 2
            blank(m, *(G.at([x, 0], 0)[:2] for x in (-w, w)), -1.0, 6.2, ledge=.7)
            a, r = np.array([d[0], d[1]]), np.array([-d[1], d[0]]) * e
            plane(m, [(*(a * (arm + .4)), 7.65), (*(a * 1.0), 7.65), (*(a * 1.0 + r * (half + .5)), 6.3), (*(a * (arm + .4) + r * (half + .5)), 6.3)], LEAD)
    for r, z0, z1 in ((4.0, 6.0, 7.9), (3.4, 7.9, 9.6)):
        F = Frame((0, 0, 0), (1, 0, 0))
        m.block(F, -r, r, z0, z1, -r, r)
        m.quads([[(-r, -r, z1), (r, -r, z1), (r, r, z1), (-r, r, z1)]], [UP], STONE)
    m.lathe((0, 0, 0), [(2.75, 9.6), (2.85, 10.0), (2.75, 10.4), (2.3, 10.7), (2.12, 11.1), (2.1, 17.0), (2.35, 17.2), (2.4, 18.4), (2.1, 18.7)], 24, STONE)
    n = 24                                                                                                     # the fluted shaft
    a = np.arange(2 * n) * math.pi / n
    ring = lambda r: np.column_stack([(r - .13 * (np.arange(2 * n) % 2)) * np.cos(a), (r - .13 * (np.arange(2 * n) % 2)) * np.sin(a)])
    p, q = ring(2.1), ring(1.8)
    for k in range(2 * n):
        l = (k + 1) % (2 * n)
        c = np.array([(*p[k], 18.7), (*p[l], 18.7), (*q[l], 26.4), (*q[k], 26.4)])
        nn = np.cross(c[1] - c[0], c[3] - c[0])
        m.quads([c], [nn / np.linalg.norm(nn)], STONE)
    m.lathe((0, 0, 0), [(1.8, 26.4), (1.95, 26.6), (1.85, 26.8), (2.05, 27.0), (2.55, 27.5)], 24, STONE)
    F = Frame((0, 0, 0), (1, 0, 0))
    m.block(F, -2.75, 2.75, 27.5, 28.1, -2.75, 2.75)
    m.quads([[(-2.75, -2.75, 28.1), (2.75, -2.75, 28.1), (2.75, 2.75, 28.1), (-2.75, 2.75, 28.1)]], [UP], STONE)
    m.lathe((0, 0, 0), [(1.3, 28.1), (1.3, 28.9), (0, 28.9)], 12, STONE)
    for d in FOUR:                                                                                              # winged figures and garlands around the shaft
        F = Frame((d[0] * 2.25, d[1] * 2.25, 0), (*d, 0))
        m.saint(F, 0, 12.0, .05, 4.6, 1)
        for e in (-1, 1):
            m.relief(F, Polygon([(e * .2, 15.0), (e * 1.7, 16.5), (e * 1.75, 15.7), (e * 1.2, 14.8), (e * .3, 14.2)]).buffer(0), -.35, .1, back=True)
        m.buds(F.at([0, 11.6], .25), .42)
        m.buds(F.at([0, 17.9], .3), (.55, .55, .6))
    m.buds([(2.45 * math.cos(b), 2.45 * math.sin(b), 17.0 - .25 * math.cos(4 * b)) for b in np.arange(28) * math.pi / 14], (.3, .3, .28))
    first = len(m.f)
    m.saint(Frame((0, 0, 0), (1, 0, 0)), 0, 28.9, 0, 3.8, 0, True)
    paint(m, first, BRONZE)
    return cross


def pavilion(m, plans):
    """Ledoux's lodge for the toll collectors: a cube with a deep arch in each front. Homes since the wall fell in 1860."""
    a, b, top = 9.9, 8.2, 15.4
    for d in FOUR:
        F = Frame((d[0] * a, d[1] * b, 0), (*d, 0))
        w = b if d[0] else a
        big = d[1] != 0
        holes = []
        if big:                                                                                                  # an arch as high as the house, with two columns in it
            q = round_top(7.4, 11.2, 0, 0, 8)
            holes.append(q)
            m.relief(F, q, -2.6, -2.55)
            m.relief(F, q.buffer(.55, join_style="mitre").difference(q).intersection(box(-9, .8, 9, 16)), 0, .14)
            for e in (-1, 1):
                column(m, F.at([e * 1.75, 0], -1.0), .42, 6.4)
            m.block(F, -3.7, 3.7, 6.4, 7.4, -2.6, -.5)
            for x, y, ww, h in ((0, 0, 1.5, 3.4), (-2.6, .9, 1.0, 2.2), (2.6, .9, 1.0, 2.2), (0, 7.9, 1.9, 2.0)):
                m.relief(F, box(x - ww / 2, y, x + ww / 2, y + h), -2.55, -2.5, GLASS, sides=False)
        xs = (-1, 1) if big else (-1, 0, 1)
        for e in xs:
            x = e * (6.7 if big else 5.0)
            for y, h in ((1.3, 2.3), (5.4, 2.4), (9.2, 1.7), (12.2, 1.2)):
                holes.append(opening(m, F, 0, box(x - .6, y, x + .6, y + h), .35, .16))
        wall(m, F, 0, box(-w, -1.0, w, top), holes, 2.6 if big else .5)
        m.ledge(F, -w, w, 4.4, .35, 0, .22)
        m.ledge(F, -w - .1, w + .1, top - .9, 1.0, 0, .85)
        m.buds(F.at(np.column_stack([np.arange(-w + .5, w, .95), np.full(len(np.arange(-w + .5, w, .95)), top - .85)]), np.full(len(np.arange(-w + .5, w, .95)), .35)), (.2, .2, .2))
        t = Polygon([(-w * .62, top), (w * .62, top), (0, top + 2.6)])
        m.relief(F, t, -.6, 0)
        c = [F.at([x, y], z)for x, y, z in ((-w * .62, top + .1, .5), (0, top + 2.8, .5), (0, top + 2.8, -w), (-w * .62, top + .1, -w))]
        plane(m, c, LEAD)
        c = [F.at([x, y], z)for x, y, z in ((w * .62, top + .1, .5), (0, top + 2.8, .5), (0, top + 2.8, -w), (w * .62, top + .1, -w))]
        plane(m, c, LEAD)
    plane(m, [(-a, -b, top + .1), (a, -b, top + .1), (a, b, top + .1), (-a, b, top + .1)], LEAD)
    m.block(Frame((0, 0, 0), (1, 0, 0)), -2.6, 2.6, top, top + 3.7, -2.6, 2.6)
    plane(m, [(-2.6, -2.6, top + 3.7), (2.6, -2.6, top + 3.7), (2.6, 2.6, top + 3.7), (-2.6, 2.6, top + 3.7)], LEAD)
    for x in (-6.5, 6.5):
        m.block(Frame((x, 0, 0), (1, 0, 0)), -1.2, 1.2, top, top + 3.9, -.45, .45, BRICK)
    return box(-a, -b, a, b)


# --- Palais de la Porte Dorée ---------------------------------------------------------------------------------------------------------

def doree(m, plans):
    """Laprade and Jaussely, built for the colonial exhibition of 1931: thin square pillars before a wall covered with Janniot's relief, 1,100 m² of it.
    v towards Avenue Daumesnil (the south-west), u along the front."""
    top, base, front, back = 18.4, 3.4, 33.0, -35.0
    # The podium with its rail, and the stairs up to the doors.
    whole = shapely.union_all([box(-45.5, 11.0, 45.5, front), box(-42.5, back, 42.5, 11.0), box(-9.0, front, 9.0, front + 2.4)])
    c = [(45.5, 11.0), (45.5, front), (9.0, front), (9.0, front + 2.4), (-9.0, front + 2.4), (-9.0, front), (-45.5, front), (-45.5, 11.0)]
    for a, b in zip(c[:-1], c[1:]):
        F, l = between(a, b)
        m.strip(F, -l / 2, l / 2, [(.25, -2.0), (.25, .6), (0, .7), (0, base - .3), (.18, base - .25), (.18, base)], CONCRETE, ends=False)
        if l > 5 and abs(b[1] - front - 2.4) > .1:
            x = np.arange(-l / 2 + .4, l / 2 - .2, .55)
            for q in x:
                m.block(F, q - .1, q + .1, base, base + .75, -.5, -.3)
            m.block(F, -l / 2, l / 2, base + .75, base + .95, -.55, -.2)
    TW.floor(m, shapely.union_all([box(-45.5, 11.0, 45.5, front), box(-9.0, front, 9.0, front + 2.4)]), base - .1, base, CONCRETE)
    F = Frame((0, front + 2.4, 0), (0, 1, 0))
    steps(m, F, -9.0, 9.0, 9.5, 0, .0, base, 20)
    for e in (-1, 1):
        m.block(F, e * 10.2 - 1.2, e * 10.2 + 1.2, -2.0, base + .3, -1.0, 7.0, CONCRETE)
    # The pillars: along the front, around both corners and doubled before the doors.
    pillar = lambda u, v, high: (TW.floor(m, box(u - .52, v - .52, u + .52, v + .52), base, base + .9, STONE), TW.floor(m, box(u - .46, v - .46, u + .46, v + .46), base + .9, high - .5, STONE),
        TW.floor(m, box(u - .62, v - .62, u + .62, v + .62), high - .5, high, STONE))
    for u in (*np.linspace(12.6, 44.6, 7), ):
        for e in (-1, 1):
            pillar(e * u, front - .8, top)
    for v in (27.0, 21.8, 16.6, 11.9):
        for e in (-1, 1):
            pillar(e * 44.6, v, top)
    for u in (8.2, 2.9, -2.9, -8.2):
        pillar(u, front + 1.7, top + 1.0)
        pillar(u, front - .8, top + 1.0)
    # The wall behind them.
    wall_v = front - 6.0
    F = Frame((0, wall_v, 0), (0, 1, 0))
    holes = []
    for k in range(6):
        for e in (-1, 1):
            q = box(e * (13.2 + k * 4.9) - .95, base + .9, e * (13.2 + k * 4.9) + .95, base + 4.6)
            holes.append(q)
            m.relief(F, q, -.5, -.45, GLASS, sides=False)
            x, y = q.centroid.coords[0]
            m.relief(F, shapely.union_all([box(x - .05, base + .9, x + .05, base + 4.6), *(box(x - .95, h - .04, x + .95, h + .04) for h in np.arange(base + 1.4, base + 4.6, .53))]), -.45, -.38, IRON)
    door = box(-4.6, base, 4.6, base + 8.6)
    holes.append(door)
    m.relief(F, door, -1.0, -.95, GLASS, sides=False)
    m.relief(F, door.difference(shapely.union_all([box(x, y, x + 1.05, y + 1.05) for x in np.arange(-4.5, 4.4, 1.3) for y in np.arange(base + .1, base + 8, 1.3)])), -.95, -.85, IRON)
    for k in range(3):
        m.relief(F, box(-5.2 - k * .7, base, 5.2 + k * .7, base + 9.2 + k * .7).difference(box(-4.6 - k * .7, base, 4.6 + k * .7, base + 8.6 + k * .7)), 0, .7 - k * .22)
    wall(m, F, 0, box(-40.0, base, 40.0, top + .4), holes, 1.0)
    first = len(m.f)
    for k, y in enumerate((base + 5.2, base + 8.6, base + 11.8)):
        for e in (-1, 1):
            TW.frieze(m, F, *sorted((e * 7.2, e * 39.8)), y, y + (3.6 if k < 2 else 3.0), .42, .33, 11 + k * 2 + e)
    r = np.random.default_rng(5)                                                                             # plants, waves and animals between the people
    n = 420
    at = np.column_stack([r.uniform(7.4, 39.6, n) * r.choice([-1, 1], n), r.uniform(base + 5, top, n)])
    m.buds(F.at(at, np.full(n, .02)), np.column_stack([r.uniform(.3, .9, n), np.full(n, .16), r.uniform(.25, .8, n)]))
    for e in (-1, 1):                                                                                          # the wall goes on around the corners
        a, b = ((40.0, 11.0), (40.0, wall_v)) if e > 0 else ((-40.0, wall_v), (-40.0, 11.0))
        G, l = between(a, b)
        wall(m, G, 0, box(-l / 2, base, l / 2, top + .4), [], .5)
        TW.frieze(m, G, -l / 2 + .2, l / 2 - .2, base + 5.2, base + 9.6, .42, .4, 31 + e)
        TW.frieze(m, G, -l / 2 + .2, l / 2 - .2, base + 9.6, base + 14.0, .42, .4, 35 + e)
    # The other sides: tall windows between flat piers.
    body = box(-42.0, back, 42.0, 11.0)
    for a, b in (((-42.0, back), (42.0, back)), ((42.0, back), (42.0, 11.0)), ((-42.0, 11.0), (-42.0, back))):
        slots(m, a, b, -2.0, top - .4, base + .8, top - 3.0, 5.2, 2.0, .7, 4.6, STONE, .0, (.6, 1.7))
    # A thin roof reaches out over everything.
    edge = shapely.union_all([box(-46.6, 10.4, 46.6, front + .9), box(-43.0, back - 1.0, 43.0, 11.0)])
    TW.floor(m, edge, top, top + .32, STONE)
    TW.floor(m, edge.buffer(-.7, join_style="mitre"), top + .32, top + .7, STONE)
    TW.floor(m, edge.buffer(-1.0, join_style="mitre"), top + .7, top + .75, LEAD)
    TW.floor(m, box(-10.2, front - 8, 10.2, front + 3.2), top + 1.0, top + 1.6, STONE)
    TW.floor(m, box(-9.2, front - 7, 9.2, front + 2.2), top + 1.6, top + 1.65, LEAD)
    F = Frame((0, front + .9, 0), (0, 1, 0))
    m.buds(F.at(np.column_stack([np.arange(-46, 46.1, 1.0), np.full(93, top - .12)]), np.full(93, -.25)), (.2, .2, .14))
    # Round skylights in rows, and the stepped tower over the great hall.
    lights = [(e * 35.0, v, 3.4) for e in (-1, 1) for v in np.arange(-29.0, 16.0, 7.2)] + [(e * 34.0, 21.5, 4.8) for e in (-1, 1)] + [(u, 21.5, 2.9) for u in np.arange(-22.8, 23.0, 5.7)]
    for u, v, r in lights:
        m.lathe((u, v, top + .7), [(r, 0), (r, .35), (r * .9, .75), (r * .6, 1.15), (0, 1.35)], 16, PANE)
    for u in (-23.0, 23.0):
        TW.floor(m, box(u - 4.0, -16.0, u + 4.0, 6.0), top, top + 2.6, STONE)
        TW.floor(m, box(u - 3.4, -15.4, u + 3.4, 5.4), top + 2.6, top + 2.7, PANE)
    TW.floor(m, box(-15.0, -29.0, 15.0, -19.0), top, top + 2.8, STONE)
    for r, h in ((10.5, 1.6), (8.6, 3.4), (6.8, 5.2), (5.0, 7.0), (3.2, 8.6)):
        TW.floor(m, box(-r, -4.8 - r, r, -4.8 + r), top + .5, top + h, STONE)
        for d in FOUR:
            F = Frame((d[0] * r, -4.8 + d[1] * r, 0), (*d, 0))
            m.relief(F, box(-r + .4, top + h - 1.25, r - .4, top + h - .3), 0, .03, PANE, sides=False)
    return shapely.union_all([whole, box(-9.0, front + 2.4, 9.0, front + 11.9), *(box(e * 10.2 - 1.2, front, e * 10.2 + 1.2, front + 9.4) for e in (-1, 1))])


# --- The church of the Saint-Esprit --------------------------------------------------------------------------------------------------

def half_dome(m, c, d, r, z0, high, finish):
    """A quarter of a ball against a wall: c its middle, d the way it bulges."""
    t, b = np.linspace(0, math.pi / 2, 7), math.atan2(d[1], d[0]) + np.linspace(-math.pi / 2, math.pi / 2, 13)
    P = np.array([[(c[0] + r * math.cos(k) * math.cos(a), c[1] + r * math.cos(k) * math.sin(a), z0 + high * math.sin(k)) for a in b] for k in t])
    N = np.array([[(math.cos(k) * math.cos(a) * high, math.cos(k) * math.sin(a) * high, math.sin(k) * r) for a in b] for k in t])
    N /= np.linalg.norm(N, axis=2, keepdims=True)
    q = lambda A: np.stack([A[:-1, :-1], A[:-1, 1:], A[1:, 1:], A[1:, :-1]], axis=2).reshape(-1, 4, 3)
    m.quads(q(P), q(N), finish)


def esprit(m, plans):
    """Tournon, 1935: Hagia Sophia in reinforced concrete, behind a front of red brick. u towards the tower at Avenue Daumesnil."""
    low, square, drum = 13.6, 25.8, 27.4
    body = shapely.union_all([box(-38, -17.5, 28, 17.0), box(-13, -13.2, 13, 13.2)])
    c = [(-38, -17.5), (28, -17.5), (28, 17.0), (-38, 17.0), (-38, -17.5)]
    for a, b in zip(c[:-1], c[1:]):
        slots(m, a, b, -2.0, low, 3.0, 11.0, 4.4, 1.0, .5, 9.0, BRICK, .5, (.7, 1.2))
    LV.flat(m, box(-38, -17.5, 28, 17.0), low, LEAD)
    for d in FOUR:
        F = Frame((d[0] * 13.0, d[1] * 13.0, 0), (*d, 0))
        holes = [round_top(1.1, 4.2, x, 19.4, 3) for x in (-10.4, -7.9, 7.9, 10.4)]
        for q in holes:
            m.relief(F, q, -.5, -.47, GLASS, sides=False)
        wall(m, F, 0, box(-13.0, low - .3, 13.0, square), holes, .5, BRICK)
        m.block(F, -13.2, 13.2, square - .6, square, -.3, .3, CONCRETE)
        if d[0]:
            half_dome(m, (d[0] * 13.0, 0), d, 11.4, low, 10.4, CONCRETE)
        else:                                                                                                    # flat arches on both sides
            m.relief(F, round_top(18.0, 10.6, 0, low, 8), 0, 4.3, CONCRETE)
    TW.floor(m, box(-13.0, -13.0, 13.0, 13.0), square - .2, square, LEAD)
    m.lathe((0, 0, 0), [(11.9, square), (11.9, drum)], 40, CONCRETE)
    for a in np.arange(40) * math.pi / 20:                                                                    # a ring of small windows below the dome
        F = Frame((11.9 * math.cos(a), 11.9 * math.sin(a), 0), (math.cos(a), math.sin(a), 0))
        m.relief(F, round_top(.7, 1.15, 0, square + .2, 3), .0, .03, GLASS, sides=False)
        m.block(F.moved(x=.93), -.18, .18, square, drum + .5, -.4, .35, CONCRETE)
    PA.dome(m, (0, 0, 0), 11.6, drum, 7.0, 20, CONCRETE, 88, 40, CONCRETE)
    m.lathe((0, 0, 0), [(.9, drum + 6.9), (.9, drum + 7.6), (0, drum + 8.0)], 12, CONCRETE)
    # The bell tower, with the front between the houses at its foot.
    u, v, r = 44.2, 5.8, 4.9
    TW.floor(m, box(28, 1.0, 39.5, 10.5), -2.0, 8.0, BRICK)
    for d in FOUR:
        F = Frame((u + d[0] * r, v + d[1] * r, 0), (*d, 0))
        holes = [box(x - .55, 42.0, x + .55, 53.0) for x in (-2.6, -.9, .9, 2.6)] + [box(-.3, y, .3, y + 2.4) for y in np.arange(14.0, 39.0, 5.0)]
        for q in holes:
            m.relief(F, q, -.7, -.67, DARK, sides=False)
        if d[0] > 0:
            q = round_top(4.6, 8.4, 0, 0, 7)
            holes.append(q)
            m.relief(F, q, -1.2, -1.15, IRON, sides=False)
            m.relief(F, q.buffer(.7, join_style="mitre").difference(q).intersection(box(-5, 0, 5, 12)), 0, .3, CONCRETE)
        wall(m, F, 0, box(-r, -2.0, r, 56.0), holes, .8, BRICK)
        for e in (-1, 1):
            m.block(F, e * (r - .55) - .55, e * (r - .55) + .55, -2.0, 56.6, 0, .35, CONCRETE)
        for y in (12.0, 40.4, 54.2):
            m.block(F, -r, r, y, y + .7, 0, .3, CONCRETE)
    F = Frame((u, v, 0), (1, 0, 0))
    for q, z0, z1 in ((5.2, 56.0, 56.9), (3.9, 56.9, 59.0), (2.6, 59.0, 60.6), (1.4, 60.6, 61.6)):
        TW.floor(m, box(u - q, v - q, u + q, v + q), z0, z1, CONCRETE)
    m.block(F, -.09, .09, 61.6, 64.4, -.09, .09, IRON)
    m.block(F, -.7, .7, 63.3, 63.5, -.09, .09, IRON)
    return shapely.union_all([body, box(28, 1.0, 39.5, 10.5), box(u - r - .35, v - r - .35, u + r + .35, v + r + .35)])


# --- Two parish churches ----------------------------------------------------------------------------------------------------------------

def clignancourt(m, plans):
    """Notre-Dame de Clignancourt, 1863, by Lequeux: round arches, a slender tower over the choir and the chapel of the Virgin behind it."""
    out = CE.parish(m, plans, 5.6, -14.5, 51.6, (6.2, -17.6, 17.8), 9.6, 11.4, 17.4, 22.4, [], aisles=(1.8, 4.2, 2.6), lights_=(1.7, 4.2), pitch=5.2,
        body=box(-20.0, -40, 60, 40), sacristy=[(box(-43.0, -20, -20.0, 20), 9.2, 13.0)], doors=(3.2, 6.2), eye=2.4)
    CE.steeple(m, -23.0, 0.0, 2.9, 30.0, 39.0, True, SLATE, 22.6, 9.0, (2, 5.6))
    return out


def charonne(m, plans):
    """Saint-Germain de Charonne: the church of a village, with a stout tower of the 12th century at its side, above some steps. u along its roof."""
    a, b, eave, ridge = 11.4, 9.6, 6.4, 13.6
    for d in FOUR:
        F = Frame((d[0] * a, d[1] * b, 0), (*d, 0))
        w = b if d[0] else a
        xs = (-5.8, 0, 5.8) if d[0] else (-8.0, -3.6, 3.6, 8.0)
        holes = [opening(m, F, 0, pointed(1.3, 2.4, 3.3, x, 2.1, 4), .4, .16) for x in xs if not (d[0] < 0 and x == 0)]
        shape = box(-w, -3.0, w, eave)
        if d[0]:
            shape = shape.union(Polygon([(-w, eave), (w, eave), (0, ridge)]))
            if d[0] < 0:
                holes.append(opening(m, F, 0, pointed(2.0, 2.9, 3.9, 0, 0, 5), .7, .3, DARK))
        wall(m, F, 0, shape, holes, .7)
        for x in ((-w + .5, w - .5) if d[0] else (-w + .5, -5.8, 5.8, w - .5)):
            m.block(F, x - .45, x + .45, -3.0, eave - 1.2, 0, .9)
    for s in (-1, 1):
        plane(m, [(-a - .3, s * (b + .5), eave - .3), (a + .3, s * (b + .5), eave - .3), (a + .3, 0, ridge + .15), (-a - .3, 0, ridge + .15)], TILE)
    u, v, r, top = -.6, -6.2, 3.3, 15.2
    for d in FOUR:
        F = Frame((u + d[0] * r, v + d[1] * r, 0), (*d, 0))
        holes = [opening(m, F, 0, pointed(1.0, 1.9, 2.6, x, 11.2, 4), .5, .14, DARK) for x in (-1.1, 1.1)]
        wall(m, F, 0, box(-r, -3.0, r, top), holes, .6)
        for e in (-1, 1):
            m.block(F, e * (r - .55) - .55, e * (r - .55) + .55, -3.0, 9.2, 0, .8)
        m.ledge(F, -r, r, 10.2, .3, 0, .2)
        m.ledge(F, -r, r, top - .4, .4, 0, .3)
    m.lathe((u, v, 0), [((r + .4) * 2 ** .5, top - .05), (.05, top + 4.6)], 4, SLATE, True, math.pi / 4)
    bars(m, [(u, v, top + 4.5)], [(u, v, top + 6.2)], .05, IRON)
    bars(m, [(u - .4, v, top + 5.6)], [(u + .4, v, top + 5.6)], .05, IRON)
    return shapely.union(box(-a, -b, a, b), box(u - r, v - r, u + r, v + r))


# --- The water towers of Rue du Télégraphe ---------------------------------------------------------------------------------------------

def telegraphe(m, plans):
    """Two round water towers of 1919 on the second highest place in Paris, where Chappe tried his telegraph."""
    for c in ((-1.5, 7.0), (1.5, -6.6)):
        r = 5.3
        m.lathe((*c, 0), [(r + .3, -2.0), (r + .3, 1.0), (r, 1.2), (r, 24.0), (r + .55, 25.2), (r + .55, 31.6), (r + .9, 32.0), (r + .9, 32.5), (r + .2, 32.6), (r + .2, 33.4)], 32, CONCRETE)
        m.lathe((*c, 0), [(r + .2, 33.4), (3.2, 34.6), (1.2, 35.0), (1.2, 35.6), (0, 35.9)], 32, LEAD)
        for a in np.arange(12) * math.pi / 6:                                                                    # upright ribs, slits between them
            F = Frame((c[0] + r * math.cos(a), c[1] + r * math.sin(a), 0), (math.cos(a), math.sin(a), 0))
            m.block(F, -.28, .28, 1.0, 25.4, -.2, .4, CONCRETE)
            m.block(F, -.2, .2, 25.2, 31.7, .3, .8, CONCRETE)
            for y in (5.0, 11.0, 17.0):
                G = Frame((c[0] + r * math.cos(a + .26), c[1] + r * math.sin(a + .26), 0), (math.cos(a + .26), math.sin(a + .26), 0))
                m.relief(G, box(-.25, y, .25, y + 1.6), .0, .06, DARK)
        for y in (1.0, 1.55):
            m.lathe((*c, 32.5), [(r + .85, y - .03), (r + .88, y), (r + .85, y + .03)], 32, IRON)
    return shapely.union(Point(-1.5, 7.0).buffer(5.6, quad_segs=8), Point(1.5, -6.6).buffer(5.6, quad_segs=8))


# --- The rock of the zoo -------------------------------------------------------------------------------------------------------------------

def rocher(m, plans):
    """The great rock of 1934, 65 m of concrete sprayed on a frame, with a water tank in it. Its shape comes from the laser scan, which takes it for ground."""
    import zoo_rocks                                        # it needs this file itself
    x0, y0, _, base, _ = PLACES["rocher"]
    reach = 60
    g = sources.heights("MNT", (int(x0) - reach, int(y0) - reach, int(x0) + reach, int(y0) + reach)) - base
    outline = shapely.affinity.translate(north_east.ROCK, -x0, -y0)
    zoo_rocks.great_rock(m, lambda x, y: map_coordinates(g, [(reach - np.asarray(y)) * 2 - .5, (np.asarray(x) + reach) * 2 - .5], order=1, mode="nearest"), outline)
    return outline


# --- Where they stand -----------------------------------------------------------------------------------------------------------------------------

# Place (Lambert 93), direction of u in degrees, height of the ground, numbers of the buildings in the register.
PLACES = {
    "nation": (655668.0, 6861096.5, 172.0, 51.4, ()),
    "column_north": (655860.0, 6861089.8, 172.0, 51.8, ("0000000227880114",)),
    "column_south": (655854.5, 6861049.6, 172.0, 51.8, ("0000000227881314",)),
    "pavilion_north": (655882.4, 6861118.2, 171.9, 51.8, ("0000000240748129",)),
    "pavilion_south": (655867.8, 6861015.9, 171.7, 51.7, ("0000000240748128",)),
    "doree": (656648.7, 6859630.7, 152.5, 47.2, ("0000000240741073",)),
    "esprit": (655781.0, 6859957.8, 36.0, 49.6, ("0000000240740414", "0000000240740413")),
    "clignancourt": (651980.3, 6866109.0, 248.3, 55.8, ("0000000245188740",)),
    "charonne": (656274.6, 6862440.3, 14.0, 77.0, ("0000000240764685",)),
    "telegraphe": (655953.0, 6863924.2, 0.0, 128.0, ()),
    "rocher": (657395.0, 6859460.0, 0.0, 52.0, ())}

MAKE = {"column_north": ledoux, "column_south": ledoux, "pavilion_north": pavilion, "pavilion_south": pavilion}


def build(name, homes, survey, part=0):
    return PA.placed(PLACES[name], MAKE.get(name) or globals()[name], homes, survey, part)
