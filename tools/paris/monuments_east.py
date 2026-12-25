"""The monuments of the east for bake.py: the Colonne de Juillet and the old station on the Place de la Bastille, the viaduct along
Avenue Daumesnil, the Gare de Lyon, Ledoux's rotunda at La Villette, Niemeyer's building on Place du Colonel-Fabien, the lift bridge of
Rue de Crimée, and in the Buttes-Chaumont the temple on the rock and the two bridges that lead to it.

As in 1984: the opera and the pedestrian side of the Place de la Bastille did not exist. The station of 1859 had been without trains since
1969 and stood until that winter; behind it the disused railway ran on its arches to the Bois de Vincennes.
Places, directions and ground plans are those of the survey and the laser scan. What is gone is drawn from its published sizes.
Local coordinates (m): x along the front, y to the back, z up from the ground.
"""
import math

import numpy as np
import shapely
import shapely.affinity
from shapely.geometry import LineString, Point, Polygon, box

import louvre as LV
import monuments as MO
import palaces as PA
import towers as TW
from churches import GOLD, SLATE, between, column, pediment, plane, round_top, tent
from louvre import BRONZE
from monuments import ALL, BACK, FRONT, LEFT, RIGHT, limb, station_bays, station_clock, surveyed_plan
from notre_dame import DARK, GLASS, IRON, LEAD, STONE, UP, WOOD, Frame, wall

BRICK = 20

LV.STYLES.update({
    # Offices of the Gare de Lyon, 1900: rusticated below, two floors in tall bays, dormers.
    "lyon": dict(pitch=4.9, floors=[(1.0, 4.2, "arch", None, 1, 2.6), (7.6, 3.0, "flat", None, 1, 1.9), (12.0, 3.0, "flat", "flat", 1, 1.9), (16.4, 2.2, "flat", None, 1, 1.7)],
        order=[(7.0, 18.6, .8, .3, 0)], ledges=[(.0, .6, .2), (6.0, .8, .45), (15.5, .4, .3), (19.0, 1.3, .9)], rail=None, dormers=1),
    # The sides of the old station: arches on arches.
    "vincennes": dict(pitch=4.6, floors=[(.2, 4.6, "arch", None, 1, 2.4), (7.4, 4.2, "arch", "", 1, 1.9)], order=[(.0, 12.6, .7, .2, 0)],
        ledges=[(.0, .5, .2), (5.8, .7, .4), (12.7, 1.3, .8)], rail=None),
    # The town hall of the 19th arrondissement.
    "mairie": dict(pitch=4.3, floors=[(1.2, 3.4, "arch", None, 1, 1.7), (6.6, 3.8, "flat", "both", 1, 1.6), (12.0, 2.4, "flat", "flat", 1, 1.4)], order=[],
        ledges=[(.0, .8, .25), (5.4, .6, .4), (11.2, .4, .25), (15.2, 1.2, .8)], rail=None, dormers=1)})


# --- Place de la Bastille -------------------------------------------------------------------------------------

def genius(m, base):
    """The gilded Spirit of Freedom on one toe, a torch in one hand and broken chains in the other. 4 m high."""
    at = np.array([0, 0, base])
    put = lambda p, r, n=8: limb(m, at + np.array(p, float), r, GOLD, n)
    m.lathe(at, [(0, 0), (.36, .1), (.55, .42), (.36, .76), (.12, .84)], 14, GOLD)                    # the globe
    put([(0, -.10, .84), (0, .02, 1.0), (.02, .03, 1.55), (.04, -.07, 1.95), (.08, -.05, 2.45)], (.05, .06, .13, .11, .19))
    put([(-.14, .02, 2.45), (-.17, -.05, 2.05), (-.18, .18, 1.75), (-.17, .62, 1.58), (-.17, .80, 1.63)], (.18, .13, .11, .07, .05))
    put([(-.02, 0, 2.35), (-.02, -.02, 2.65), (0, -.08, 3.05), (0, -.05, 3.32), (0, -.06, 3.45)], (.26, .21, .29, .20, .09), 10)
    m.buds(at + [0, -.10, 3.66], (.15, .17, .20), GOLD)
    m.buds(at + [[0, -.02, 3.84], [0, .10, 3.72]], (.13, .15, .10), GOLD)
    put([(.24, -.06, 3.26), (.52, -.12, 3.50), (.70, -.20, 3.92), (.74, -.22, 4.06)], (.12, .09, .06, .07))
    put([(.72, -.20, 3.86), (.78, -.24, 4.34)], (.035, .07), 6)
    m.buds(at + [.80, -.25, 4.52], (.09, .09, .22), GOLD)
    put([(-.24, -.06, 3.26), (-.52, -.06, 3.02), (-.86, -.18, 2.98), (-.96, -.22, 2.98)], (.12, .09, .06, .06))
    for i in range(4):
        m.buds(at + [-.98 - .02 * i, -.22, 2.86 - .14 * i], (.05, .05, .08), GOLD)
    for e in (-1, 1):
        # Wings, half open: long feathers fanned out from the shoulder.
        for i, (far, high) in enumerate(((1.75, 3.98), (1.72, 3.62), (1.55, 3.28), (1.30, 2.96), (.98, 2.70))):
            put([(e * .14, .16, 3.22 - i * .06), (e * far * .55, .34, high + .12 - i * .02), (e * far, .46, high)], (.10, .13, .02), 5)


def july(m, plans):
    """The column of 1840 in memory of the dead of July 1830: 50.5 m, bronze on white marble."""
    turn, q = math.pi / 4, math.sqrt(2)
    # A round wall over the crypts, and the ring one walks on around it.
    m.lathe((0, 0, 0), [(9.6, -1.5), (9.6, .25), (9.35, .4), (9.35, 2.3), (9.6, 2.45), (9.6, 2.75), (0, 2.8)], 40, STONE)
    for k in range(24):
        a = (k + .5) * math.pi / 12
        F = Frame((0, 0, 0), (math.cos(a), math.sin(a), 0))
        ring = Point(0, 1.4).buffer(.34, quad_segs=4)
        m.relief(F, ring.difference(Point(0, 1.4).buffer(.2, quad_segs=4)), 9.3, 9.42)
    m.lathe((0, 0, 0), [(4.9 * q, 2.7), (4.9 * q, 3.1), (4.5 * q, 3.2), (4.5 * q, 5.3), (4.7 * q, 5.45), (4.7 * q, 5.8), (3.9 * q, 5.9)], 4, STONE, True, turn)
    m.lathe((0, 0, 0), [(3.75 * q, 5.8), (3.75 * q, 6.4), (3.3 * q, 6.8), (3.05 * q, 7.1), (3.05 * q, 10.3), (3.4 * q, 10.7), (3.5 * q, 11.2), (2.6 * q, 11.35)], 4, BRONZE, True, turn)
    for k, F in enumerate(ALL):
        first = len(m.f)
        G = F.moved(z=3.05)
        m.relief(G, box(-2.5, 7.6, 2.5, 9.9).difference(box(-2.3, 7.8, 2.3, 9.7)), 0, .1)
        if k == 0:
            # The lion of July walks along the front.
            limb(m, [G.at([x, y], .12) for x, y in ((-1.5, 8.9), (-.6, 9.0), (.5, 9.0), (1.3, 9.2))], (.25, .36, .42, .44), BRONZE)
            m.buds(G.at([1.75, 9.35], .25), (.36, .3, .34))
            for x, y in ((-1.4, 7.9), (-.9, 7.95), (.6, 7.9), (1.4, 7.95)):
                limb(m, [G.at([x * .93, 8.8], .12), G.at([x, y], .12)], (.17, .1), BRONZE, 6)
            limb(m, [G.at([x, y], .1) for x, y in ((-1.6, 9.0), (-2.0, 9.3), (-2.15, 8.8))], (.07, .06, .1), BRONZE, 5)
        else:
            for y in np.arange(8.1, 9.6, .42):
                m.block(G, -1.8, 1.8, y, y + .12, 0, .06)
        # Gallic cocks at the corners, garlands of oak between them.
        e = (F.n + F.r) * 3.2
        m.buds(e + UP * np.array([[11.8], [12.45], [12.9]]), np.array([[.42, .42, .6], [.3, .3, .5], [.16, .16, .2]]))
        x = np.linspace(-2.7, 2.7, 13)
        m.buds(G.at(np.column_stack([x, 11.75 - .5 * (1 - (x / 2.7) ** 2)]), .25), (.24, .2, .2))
        MO.paint(m, first, BRONZE)
    m.lathe((0, 0, 0), [(2.75, 11.2), (2.75, 11.6), (2.45, 11.7), (2.6, 12.1), (2.25, 12.5), (1.95, 12.8)], 24, BRONZE)
    # The shaft in three parts, one for each day, with the names of the dead between flutes; collars with lions' heads.
    n, a = 40, np.arange(41) * 2 * math.pi / 40
    y0, y1 = 12.8, 38.4
    size = lambda y: 1.86 - .30 * ((y - y0) / (y1 - y0)) ** 1.3
    deep = np.where(np.arange(n + 1) % 2 == 0, 1.0, .945)
    y = np.linspace(y0, y1, 13)
    ring = np.column_stack([np.cos(a), np.sin(a), np.zeros(n + 1)])
    p = np.stack([ring * (size(v) * deep)[:, None] + UP * v for v in y])
    s = np.stack([p[:-1, :-1], p[:-1, 1:], p[1:, 1:], p[1:, :-1]], axis=2).reshape(-1, 4, 3)
    flat = np.cross(s[:, 1] - s[:, 0], s[:, 3] - s[:, 0])
    m.quads(s, flat / np.linalg.norm(flat, axis=1)[:, None], BRONZE)
    for v in (21.4, 29.9):
        m.lathe((0, 0, v), [(size(v) - .02, -.35), (size(v) + .16, -.25), (size(v) + .16, .25), (size(v) - .02, .35)], 24, BRONZE)
        for k in range(8):
            b = k * math.pi / 4
            m.buds(np.array([math.cos(b), math.sin(b), 0]) * (size(v) + .2) + UP * v, (.17, .17, .24), BRONZE)
    # Capital, gallery, lantern.
    m.lathe((0, 0, 0), [(1.56, 38.3), (1.72, 38.5), (1.6, 38.8), (1.7, 40.0), (2.1, 41.0), (2.45, 41.5)], 24, BRONZE)
    for k in range(8):
        b = k * math.pi / 4
        d = np.array([math.cos(b), math.sin(b), 0])
        for h, r, z in ((39.3, 1.8, .55), (40.4, 2.05, .5)):
            m.buds(d * r + UP * h, (.34, .34, z), BRONZE)
        if k % 2:
            m.buds(d * 2.55 + UP * 41.1, (.32, .32, .34), BRONZE)
    m.lathe((0, 0, 0), [(2.35 * q, 41.45), (2.5 * q, 41.6), (2.5 * q, 42.05), (0, 42.1)], 4, BRONZE, True, turn)
    for F in ALL:
        for x in np.linspace(-2.4, 2.4, 13):
            m.block(F, x - .03, x + .03, 42.05, 43.1, 2.36, 2.42, BRONZE)
        m.block(F, -2.42, 2.42, 43.05, 43.15, 2.34, 2.44, BRONZE)
    m.lathe((0, 0, 0), [(1.15, 42.0), (1.15, 42.3), (1.0, 42.4), (1.0, 44.5), (1.25, 44.7), (1.2, 44.9), (.95, 45.5), (.45, 45.95), (.2, 46.1)], 16, BRONZE)
    genius(m, 46.05)
    # The railing around the ring.
    r = 14.6
    m.lathe((0, 0, 0), [(r - .3, -.8), (r - .3, .28), (r + .1, .28), (r + .1, -.8)], 48, STONE)
    for k in range(96):
        b = k * math.pi / 48
        F = Frame((0, 0, 0), (math.cos(b), math.sin(b), 0))
        m.block(F, -.035, .035, .25, 1.45, r - .14, r - .07, IRON)
        for x in (-.32, .32):
            m.block(F, x - .015, x + .015, .25, 1.35, r - .12, r - .09, IRON)
    m.lathe((0, 0, 0), [(r - .15, 1.28), (r - .06, 1.28), (r - .06, 1.36), (r - .15, 1.36)], 48, IRON)
    return Point(0, 0).buffer(9.6, 8).union(Point(0, 0).buffer(r + .1, 12).difference(Point(0, 0).buffer(r - .3, 12)))


def arcades(m, F, x0, x1, n, spring, high, z, top, w=None, fill=GLASS, deep=.6, low=-1.5, sill=0.0):
    """A wall with n big arches between x0 and x1, glazed, with mouldings around them."""
    step = (x1 - x0) / n
    w = w or step * .72
    holes = [round_top(w, high, x0 + (i + .5) * step, sill, 8) for i in range(n)]
    for i, q in enumerate(holes):
        x = x0 + (i + .5) * step
        m.relief(F, q, z - deep, z - deep + .03, fill, sides=False)
        m.relief(F, q.buffer(.32).difference(q).intersection(box(x - step, spring - .4, x + step, high + 9)), z, z + .18)
        for k in range(1, 4):
            u = x - w / 2 + k * w / 4
            m.block(F, u - .05, u + .05, sill, sill + high - w / 2 + math.sqrt(max(w * w / 4 - (u - x) ** 2, 0)), z - deep, z - deep + .12, LEAD)
        for y in np.arange(sill + 1.6, sill + high - w * .3, 1.6):
            m.block(F, x - w / 2, x + w / 2, y, y + .08, z - deep, z - deep + .1, LEAD)
        m.buds(F.at([x, sill + high + .25], z + .15), (.28, .28, .45))
    wall(m, F, z, box(x0, low, x1, top), holes, deep)
    return holes


def vincennes(m, plans):
    """The Gare de la Bastille, 1859: two pavilions with a hall between them, one storey of arches on the other, and a clock.
    The trains stood upstairs, on the level of the viaduct, under a long shed."""
    w, d, eave = 24.0, 17.0, 14.0
    lay = [(box(-w, 0, -w + 11, d), 15.6, [(1.2, 18.6), (4.2, 19.6)]), (box(w - 11, 0, w, d), 15.6, [(1.2, 18.6), (4.2, 19.6)])]
    PA.house(m, [(g, top, steps, lambda p, n, court: None if n[1] < -.8 else "vincennes") for g, top, steps in lay])
    for e in (-1, 1):
        c = e * (w - 5.5)
        a, b = c - 5.5, c + 5.5
        holes = [LV.opening(m, FRONT, c + x, 2.0, (.1, 4.7, "arch", None, 1), 0, 0) for x in (-3.0, 0, 3.0)]
        holes += [LV.opening(m, FRONT, c + x, 1.7, (7.4, 4.3, "arch", "gable" if x == 0 else "", 1), 0, 0) for x in (-3.0, 0, 3.0)]
        wall(m, FRONT, 0, box(a, -1.5, b, 15.6), holes, .5)
        for x in (a + .5, c - 1.5, c + 1.5, b - .5):
            LV.pilaster(m, FRONT, x, .75, 6.6, 12.9, .28)
        for y, thick, out in ((0, .6, .2), (5.8, .7, .4), (13.0, .5, .3), (14.4, 1.2, .8)):
            m.ledge(FRONT, a - out * .4, b + out * .4, y, thick, 0, out)
    # Five open arches lead into the hall, five tall windows stand on them.
    h, z = w - 11, -1.2
    B = FRONT
    low = [round_top(3.6, 5.3, -h + (i + .5) * 2 * h / 5, 0, 7) for i in range(5)]
    for q in low:
        m.relief(B, q.buffer(.3).difference(q).intersection(box(-w, .2, w, 9)), z, z + .16)
        m.relief(B, q, z - 3.6, z - 3.55, DARK, sides=False)
    wall(m, B, z, box(-h, -1.5, h, 6.6), low, 1.0)
    arcades(m, B, -h, h, 5, 10.4, 5.0, z, 14.0, 3.0, low=6.6, sill=7.4)
    for i in range(6):
        x = min(max(-h + i * 2 * h / 5, -h + .5), h - .5)
        LV.pilaster(m, B, x, .8, 6.9, 12.7, .3, z)
    for y, thick, out in ((5.8, .8, .45), (12.9, 1.3, .8)):
        m.ledge(B, -h, h, y, thick, z, out)
    LV.balustrade(m, B, -h, h, 14.2, 1.2, z, 2 * h / 5)
    # The clock in its frame over the middle.
    m.relief(B, box(-2.3, 14.2, 2.3, 17.6).union(round_top(4.6, 4.8, 0, 14.2, 8)), z - 1.0, z + .25, back=True)
    m.ledge(B, -2.6, 2.6, 14.3, .5, z + .2, .3)
    station_clock(m, 0, 16.9, z + .55, 1.35, B)
    for e in (-1, 1):
        m.buds(B.at([e * 2.7, 14.9], z), (.6, .4, .7))
    LV.roof(m, box(-h, 1.2, h, d), [(3.0, 17.0), (7.0, 18.0)], 14.2)
    # The shed: walls with arches, iron and glass above.
    back = 172.0
    s = w - 3.2
    for F, a, b in ((RIGHT, d, back), (LEFT, -back, -d)):
        n = int(round((b - a) / 6.2))
        step = (b - a) / n
        lower = [round_top(3.7, 4.9, a + (i + .5) * step, 0, 5) for i in range(n)]
        upper = [round_top(3.0, 4.4, a + (i + .5) * step, 7.6, 5) for i in range(n)]
        for q in lower + upper:
            m.relief(F, q, s - .5, s - .47, GLASS, sides=False)
        wall(m, F, s, box(a, -1.5, b, 13.2), lower + upper, .45)
        for i in range(n + 1):
            m.block(F, a + i * step - .45, a + i * step + .45, -1.5, 12.6, s, s + .3)
        for y, thick, out in ((6.2, .6, .35), (12.5, .9, .6)):
            m.ledge(F, a, b, y, thick, s, out)
        for q in lower:
            x = q.centroid.x
            m.block(F, x - .05, x + .05, 0, 4.9, s - .47, s - .4, LEAD)
            m.block(F, x - 1.85, x + 1.85, 3.0, 3.12, s - .47, s - .4, LEAD)
    MO.train_shed(m, 0, s, d - 1, back, 13.2, 19.4)
    TW.floor(m, box(-w, 0, w, d).union(box(-s - .3, d, s + .3, back)), -2.0, .02)
    F = BACK
    # At the end the trains came in through five openings, over the arches of the viaduct.
    m.relief(F, box(-s, -1.5, s, 8.0), back - .4, back + .02)
    for i in range(5):
        x = (i - 2) * 7.6
        m.relief(F, round_top(6.2, 5.2, x, 8.0, 6), back + .02, back + .05, DARK, sides=False)
    return shapely.union_all([box(-w, 0, -h, d), box(h, 0, w, d), box(-h, 4.8, h, d), box(-s, d, s, back)])


# --- The viaduct along Avenue Daumesnil -------------------------------------------------------------------------

def span(m, a, b, half, deck, base, brick=True):
    """Vaults between two streets. a, b: its ends; deck, base: the height of the tracks and of the ground at each."""
    F, l = between(a, b)
    n = max(int(round(l / 11.2)), 1)
    step = l / n
    rise = lambda x, v: v[0] + (v[1] - v[0]) * (x / l + .5)
    for e, G in ((1, F), (-1, Frame(F.o, -F.n))):
        holes, x0 = [], -l / 2
        for i in range(n):
            x = x0 + (i + .5) * step
            foot, top = rise(e * x, base), rise(e * x, deck)
            r = min(step * .40, (top - foot) * .5)
            q = round_top(2 * r, top - foot - 1.25, x, foot, 9)
            holes.append(q)
            # The vaults were let as workshops: boards or bricks, a gate, a dirty window.
            fill = (WOOD, BRICK, DARK, BRICK, TW.BROWN)[(i * 7 + int(abs(a[0]))) % 5]
            m.relief(G, q, half - 1.6, half - 1.55, fill, sides=False)
            if fill != DARK:
                m.relief(G, q.intersection(box(x - r, top - 1.25 - r * .9, x + r, top)), half - 1.55, half - 1.5, GLASS, sides=False)
                m.block(G, x - 1.3, x + 1.3, foot, foot + 2.9, half - 1.55, half - 1.46, DARK if fill == BRICK else BRICK)
            m.relief(G, q.buffer(.5, join_style="mitre").difference(q).intersection(box(x - step, foot + (top - foot) * .3, x + step, top)), half, half + .1)
        edge = Polygon([(-l / 2, rise(-e * l / 2, base) - 2.0), (l / 2, rise(e * l / 2, base) - 2.0), (l / 2, rise(e * l / 2, deck) - .3), (-l / 2, rise(-e * l / 2, deck) - .3)])
        first = len(m.f)
        wall(m, G, half, edge, holes, 1.6)
        if brick:
            MO.paint(m, first, BRICK)
        for i in range(n + 1):
            x = min(max(x0 + i * step, x0 + .9), -x0 - .9)
            m.block(G, x - .9, x + .9, rise(e * x, base) - 2, rise(e * x, deck) - .35, half - .1, half + .14)
        for y, z, t in ((-.35, .35, .4), (.05, .12, 1.0)):
            # A cornice on brackets, and the parapet.
            c = np.array([[(-l / 2, rise(-e * l / 2, deck) + y), (l / 2, rise(e * l / 2, deck) + y), (l / 2, rise(e * l / 2, deck) + y + t), (-l / 2, rise(-e * l / 2, deck) + y + t)]])
            m.relief(G, Polygon(c[0]), half - .35, half + z, back=True)
    p = [F.at([x, rise(x, deck)], z) for x, z in ((-l / 2, half), (l / 2, half), (l / 2, -half), (-l / 2, -half))]
    plane(m, p, TW.BROWN)
    for x, e in ((-l / 2, -1), (l / 2, 1)):
        # The ends, over the streets.
        c = [F.at([x, y], z) for y, z in ((rise(x, base) - 2, half), (rise(x, base) - 2, -half), (rise(x, deck), -half), (rise(x, deck), half))]
        m.quads([c], [F.r * e], STONE)
    return Polygon([F.at([x, 0], z)[:2] for x, z in ((-l / 2, half), (l / 2, half), (l / 2, -half), (-l / 2, -half))])


def girders(m, a, b, half, deck):
    """An iron bridge over a street."""
    F, l = between(a, b)
    t = Polygon([(-l / 2, deck[0] - 1.05), (l / 2, deck[1] - 1.05), (l / 2, deck[1] + .55), (-l / 2, deck[0] + .55)])
    for z in (half - .3, -half + .05):
        m.relief(F, t, z, z + .25, TW.SMOKE, back=True)
        for x in np.arange(-l / 2 + .6, l / 2, 1.5):
            y = deck[0] + (deck[1] - deck[0]) * (x / l + .5)
            m.block(F, x - .07, x + .07, y - 1.05, y + .55, z - .1, z + .35, LEAD)
        for y in (-1.05, .47):
            m.relief(F, shapely.affinity.translate(t, 0, 0).intersection(Polygon([(-l, deck[0] + y - .5 * (deck[1] - deck[0])), (l, deck[1] + y + .5 * (deck[1] - deck[0])), (l, deck[1] + y + .1 + .5 * (deck[1] - deck[0])), (-l, deck[0] + y + .1 - .5 * (deck[1] - deck[0]))])), z - .16, z + .41, LEAD, back=True)
    for y, n in ((0, UP), (-.75, -UP)):
        c = [F.at([x, d + y], z) for x, d, z in ((-l / 2, deck[0], half - .1), (l / 2, deck[1], half - .1), (l / 2, deck[1], -half + .1), (-l / 2, deck[0], -half + .1))]
        m.quads([c], [n], TW.BROWN)
    for x in np.arange(-l / 2 + 1, l / 2, 2.2):
        y = deck[0] + (deck[1] - deck[0]) * (x / l + .5)
        m.block(F.cut(x), -half + .2, half - .2, y - 1.0, y - .7, -.12, .12, LEAD)


def track(p):
    """Height above the sea of the tracks: level to the Rue de Rambouillet, then slowly up to the goods yard of Reuilly."""
    return float(np.interp(p[0], (654640, 654760), (43.6, 45.6)))


HALF = 5.2                      # half the width of the viaduct
# Its middle line (Lambert 93) in pieces from street to street, each with the height of the ground at its corners. The first piece begins at
# the end of the station's shed, the last bridge leads to the bank of the yard. What stood before the Rue Moreau is gone since.
VAULTS = [
    [[(653812.6, 6861411.0, 36.2), (653815.7, 6861386.0, 36.2), (653830.6, 6861313.0, 35.8), (653844.5, 6861277.0, 35.7), (653860.1, 6861247.1, 35.7), (653875.4, 6861228.6, 35.6),
      (653892.7, 6861211.9, 35.3), (653920.9, 6861190.8, 34.7)]],
    [[(653928.2, 6861185.4, 34.7), (653961.7, 6861160.3, 34.0)], [(653984.2, 6861143.5, 34.1), (654054.0, 6861091.4, 34.2)]],
    [[(654062.9, 6861084.9, 34.3), (654161.8, 6861012.3, 34.3)], [(654173.1, 6861004.1, 34.2), (654229.8, 6860962.4, 34.7)], [(654234.0, 6860959.3, 34.7), (654268.0, 6860934.0, 34.5)]],
    [[(654279.0, 6860924.6, 34.5), (654330.1, 6860886.5, 34.7)], [(654357.4, 6860866.2, 34.7), (654504.7, 6860756.9, 35.4)]],
    [[(654508.8, 6860753.8, 35.5), (654627.5, 6860666.0, 35.5)]],
    [[(654645.5, 6860655.5, 35.3), (654670.5, 6860635.5, 35.6), (654734.8, 6860589.8, 36.2)], [(654739.4, 6860586.0, 36.3), (654775.0, 6860556.0, 36.3), (654920.0, 6860464.5, 36.2)],
     [(654962.0, 6860438.5, 45.4)]]]


def daumesnil(k):
    """VAULTS[k], and the iron bridges that join its pieces to each other and to the next ones."""
    def make(m, plans):
        x, y, _, ground, _ = PLACES["daumesnil_%d" % k]
        put = lambda p: (p[0] - x, p[1] - y)
        out = []
        for piece, after in zip(VAULTS[k], [*VAULTS[k][1:], VAULTS[k + 1][0] if k + 1 < len(VAULTS) else None]):
            for i, (p, q) in enumerate(zip(piece[:-1], piece[1:])):
                # Where the line bends, the walls go on a little: no gap on the outer side.
                d = np.array(q[:2]) - p[:2]
                d *= .45 / np.hypot(*d)
                p, q = ((p[0] - d[0], p[1] - d[1], p[2]) if i else p), ((q[0] + d[0], q[1] + d[1], q[2]) if i < len(piece) - 2 else q)
                out.append(span(m, put(p), put(q), HALF, [track(v) - ground for v in (p, q)], [v[2] - ground for v in (p, q)]))
            if after:
                p, q = piece[-1], after[0]
                girders(m, put(p), put(q), HALF, [track(v) - ground for v in (p, q)])
        return shapely.union_all(out)
    return make


# --- Gare de Lyon -------------------------------------------------------------------------------------------------

def tower_of_lyon(m, c, d):
    """The clock tower, 67 m over the Rue de Chalon: plain stone below, four dials of 6.4 m, a zinc dome over a lantern."""
    at = np.array([*c, 0.0])
    r = 4.45
    for F0 in ALL:
        F = Frame(at, F0.n)
        door = round_top(3.0, 5.6, 0, 0)
        slits = [round_top(1.0, 3.2, x, y) for y in (16.4, 22.0, 27.6) for x in (-1.4, 1.4)]
        m.relief(F, door, r - .5, r - .45, DARK, sides=False)
        m.relief(F, shapely.union_all(slits), r - .4, r - .38, GLASS, sides=False)
        wall(m, F, r, box(-r, -6, r, 36.6), [door, *slits], .5)
        for e in (-1, 1):
            m.block(F, e * (r - .7) - .7, e * (r - .7) + .7, -6, 35.6, r, r + .28)
            for y in np.arange(.3, 13, 1.1):
                m.block(F, e * (r - .7) - .78, e * (r - .7) + .78, y, y + .75, r, r + .36)
        for y, t, o in ((0, .8, .3), (13.6, .7, .45), (33.9, .7, .5), (36.0, .9, .8)):
            m.ledge(F, -r - o * .4, r + o * .4, y, t, r, o)
        # The storey of the clock.
        s = r + .25
        m.relief(F, box(-s, 36.8, s, 45.6), s - .6, s)
        station_clock(m, 0, 41.2, s + .35, 3.2, F)
        ring = Point(0, 41.2).buffer(3.9, quad_segs=8)
        m.relief(F, ring.difference(Point(0, 41.2).buffer(3.3, quad_segs=8)), s, s + .45)
        for e in (-1, 1):
            m.buds(F.at([[e * 3.6, 44.4], [e * 3.6, 38.0]], s + .1), (.5, .5, .6))
        m.ledge(F, -s - .3, s + .3, 45.4, 1.1, s, .9)
        # A curved gable over the dial, a railing beside it.
        m.relief(F, round_top(5.0, 3.0, 0, 46.4, 8), s - .5, s + .3, back=True)
        for e in (-1, 1):
            x0, x1 = sorted((e * 2.5, e * s))
            LV.balustrade(m, F, x0, x1, 46.5, 1.1, s, 2.2)
    for e in (-1, 1):
        for g in (-1, 1):
            m.lathe(at + [e * (r + .1), g * (r + .1), 46.5], [(.7, 0), (.7, 1.6), (.85, 1.8), (.4, 2.4), (.3, 3.4), (0, 4.4)], 8)
    dome = [(5.4, 46.4), (5.3, 47.2), (4.9, 49.0), (4.2, 50.6), (3.2, 51.9), (2.1, 52.7), (1.9, 53.0)]
    m.lathe(at, dome, 8, LEAD, True, math.pi / 8)
    PA.along(m, at, np.array(dome), 8, .2, .2, LEAD, math.pi / 8)
    PA.lantern(m, at, 1.5, 53.0, 5.2)


def gare_de_lyon(m, plans):
    """The station of 1900 by Toudoire: tall arches over the forecourt, the tower at the corner, offices along the Cour de Chalon, two wide sheds."""
    main, office, inner, hall = (plans[k] for k in PLACES["gare_de_lyon"][4][:4])
    front = lambda p, n, court: None if n[1] < -.9 and p[1] < 6 else "lyon"
    main = main.intersection(box(-90, -5, -9.8, 30))
    PA.house(m, [(main, 21.5, [(1.5, 27.4), (4.5, 28.6)], front), (office, 19.6, [(1.4, 23.6), (4.8, 25.0)], lambda p, n, court: "lyon"),
        (inner, 10.2, PA.FLAT, lambda p, n, court: "lazare_yard" if n[0] < 0 else None)])
    # The front: seven bays with a great window under an arch on the first floor, for the restaurant, between two pavilions.
    F, l = between((-87.6, -2.6), (-9.6, -5.6))
    end = 11.4
    a, b = -l / 2 + end, l / 2 - end
    n = 7
    step = (b - a) / n
    low = [LV.opening(m, F, a + (i + .5) * step + k * 2.0, 2.9, (.1, 4.6, "arch", None, 1), 0, 0) for i in range(n) for k in (-1, 1)]
    wall(m, F, 0, box(a, -1.5, b, 6.4), low, .6)
    arcades(m, F, a, b, n, 14, 9.6, .1, 21.6, 5.4, low=6.4, sill=7.9)
    for i in range(n + 1):
        x = a + i * step
        LV.pilaster(m, F, x, 1.3, 6.9, 18.6, .5, .1)
        m.saint(F, x, 19.2, .9, 2.3, i)
    for i in range(n):
        x = a + (i + .5) * step
        m.rail(F, x - 2.7, x + 2.7, 7.9, 1.0, .5, step=.6)
        m.buds(F.at([[x - 2.6, 17.2], [x + 2.6, 17.2]], .3), (.5, .3, .6))
    for y, thick, out in ((0, .7, .25), (6.3, .8, .6), (18.6, .6, .5), (20.4, 1.2, 1.0)):
        m.ledge(F, a, b, y, thick, .1, out)
    LV.balustrade(m, F, a, b, 21.6, 1.2, .1, step)
    for c in (-l / 2 + end / 2, l / 2 - end / 2):
        x0, x1 = c - end / 2, c + end / 2
        holes = [LV.opening(m, F, c, 4.0, (.1, 5.4, "arch", None, 1), 0, .5), round_top(5.0, 10.2, c, 7.6, 8)]
        m.relief(F, holes[1], -.1, -.05, GLASS, sides=False)
        for u in (-1.25, 0, 1.25):
            m.block(F, c + u - .06, c + u + .06, 7.6, 17.2, -.05, .06, LEAD)
        for y in (9.6, 11.8, 14.0):
            m.block(F, c - 2.5, c + 2.5, y, y + .1, -.05, .06, LEAD)
        m.relief(F, holes[1].buffer(.4).difference(holes[1]), .5, .75)
        wall(m, F, .5, box(x0, -1.5, x1, 22.4), holes, .6)
        for x in (x0 + 1.0, x1 - 1.0):
            LV.pilaster(m, F, x, 1.3, 6.9, 18.6, .45, .5)
        for y, thick, out in ((0, .7, .25), (6.3, .8, .6), (18.9, .6, .5), (21.2, 1.3, 1.0)):
            m.ledge(F, x0 - out * .3, x1 + out * .3, y, thick, .5, out)
        m.relief(F, round_top(7.4, 5.0, c, 22.4, 8).difference(Point(c, 24.3).buffer(1.3)), -.6, .7, back=True)
        station_clock(m, c, 24.3, .55, 1.2, F)
        m.buds(F.at([[c - 3.9, 23.2], [c + 3.9, 23.2], [c, 27.7]], .3), (.6, .5, .9))
    # Iron and glass over the doors.
    m.relief(F, box(a, 5.2, b, 5.34), .1, 5.2, TW.SMOKE, back=True)
    m.relief(F, box(a, 4.95, b, 5.55), 5.2, 5.4, LEAD, back=True)
    for x in np.linspace(a + .3, b - .3, 2 * n + 1):
        t = Polygon([(.1, 3.7), (5.0, 5.2), (.1, 5.2)])
        m.relief(F.cut(x), t.difference(t.buffer(-.1, join_style="mitre")), -.06, .06, LEAD, back=True)
    tower_of_lyon(m, (-4.9, -4.7), None)
    # The sheds, 210 m long, a little askew to the front.
    x0, y0, x1, y1 = hall.bounds

    def sheds(q):
        for c in (-61.5, -20.4):
            MO.train_shed(q, c, 20.5, 26, 211, 14.4, 22.6)
            for F_, y in ((FRONT, -26), (BACK, 211)):
                e = Polygon([(-20.5, 8.0), (20.5, 8.0), (20.5, 14.4), (0, 22.6), (-20.5, 14.4)])
                s = 1 if F_ is FRONT else -1
                e = shapely.affinity.translate(e, c * s, 0)
                q.relief(F_, e, y, y + .3, TW.SMOKE)
                for u in np.arange(-18, 20, 3.0):
                    q.block(F_, c * s + u - .08, c * s + u + .08, 8, 14.4 + (20.5 - abs(u)) * .4, y + .3, y + .45, LEAD)
        for G, x in ((RIGHT, .1), (LEFT, 82.0)):
            s = 1 if G is RIGHT else -1
            q.relief(G, box(*sorted((s * 26, s * 211))[:1], -2, sorted((s * 26, s * 211))[1], 14.4), x - .3, x)
            for v in np.arange(28, 211, 6.0):
                q.block(G, s * v - .3, s * v + .3, -2, 14.0, x, x + .3)
    MO.turned(m, SKEW, sheds)
    return surveyed_plan({k: v for k, v in plans.items()})


SKEW = -2.2


# --- La Villette and Place du Colonel-Fabien --------------------------------------------------------------------------

def villette(m, plans):
    """Ledoux's toll house of 1788 for the gate of La Villette: a square with four porches, and a drum with an open gallery."""
    s, deep = 13.4, 4.4
    m.relief(FRONT, box(-s, -2, s, 7.2), -s, s, back=True)
    m.quads([[(-s, -s, 7.2), (s, -s, 7.2), (s, s, 7.2), (-s, s, 7.2)]], [UP], LEAD)
    for F in ALL:
        G = F.moved(z=s)
        # Eight square pillars, a plain beam, a low gable.
        for i in range(8):
            x = (i - 3.5) * 2.05
            m.block(G, x - .5, x + .5, -.2, 5.0, deep - 1.0, deep)
            m.relief(G, box(x - .5, -.2, x + .5, 5.0), deep - 1.0, deep, back=True, front=False)
            m.block(G, x - .62, x + .62, 4.7, 5.05, deep - 1.12, deep + .12)
        for e in (-1, 1):
            m.block(G.cut(0), .0, deep - 1.0, -.2, 5.0, e * 7.18 - .5, e * 7.18 + .5)
        m.relief(G, box(-7.9, 5.0, 7.9, 6.5), 0, deep + .1)
        m.ledge(G, -8.2, 8.2, 6.4, .6, deep + .1, .45)
        m.quads([G.at(np.array([(-7.7, 5.0), (7.7, 5.0), (7.7, 5.0), (-7.7, 5.0)]), np.array([0, 0, deep, deep]))], [-UP], STONE)
        front = Polygon([(-8.3, 7.0), (8.3, 7.0), (0, 9.5)])
        m.relief(G, front, -1.0, deep + .1)
        m.relief(G, front.difference(front.buffer(-.45, join_style="mitre")), deep + .1, deep + .5)
        for e in (-1, 1):
            c = [G.at([e * 8.3, 7.0], z) for z in (deep + .5, -1.0)] + [G.at([0, 9.5], z) for z in (-1.0, deep + .5)]
            plane(m, c, LEAD)
        for i in range(5):
            x = (i - 2) * 2.9
            q = box(x - .75, .3, x + .75, 4.2)
            m.relief(G, q, .02, .06, DARK if i != 2 else WOOD, sides=False)
        for e in (-1, 1):
            for x in (9.6, 11.8):
                q = box(e * x - .6, 1.2, e * x + .6, 3.6)
                m.relief(G, q, .02, .06, GLASS, sides=False)
                m.block(G, e * x - .8, e * x + .8, .95, 1.2, 0, .2)
        m.ledge(G, -s - .2, s + .2, 6.6, .7, 0, .5)
        m.block(G, -8.4, 8.4, -.6, .0, 0, deep + .7)
    # The drum: twenty arches on pairs of columns before a gallery, small square windows above, a heavy cornice on brackets.
    R = 12.5
    m.lathe((0, 0, 0), [(R - 2.1, 7.0), (R - 2.1, 13.2)], 40, STONE)
    n = 20
    half = R * math.tan(math.pi / n)
    for i in range(n):
        t = (i + .5) * 2 * math.pi / n
        F = Frame((0, 0, 0), (math.cos(t), math.sin(t), 0))
        arch = round_top(2.05, 4.9, 0, 7.2, 6)
        m.relief(F, box(-half, 11.0, half, 17.0).difference(arch), R * math.cos(math.pi / n) - .7, R * math.cos(math.pi / n), back=True)
        z = R * math.cos(math.pi / n)
        for e in (-1, 1):
            column(m, F.at([e * 1.42, 7.2], z - .38), .33, 3.75)
            m.block(F, e * 1.42 - .52, e * 1.42 + .52, 10.9, 11.15, z - .85, z + .1)
        m.relief(F, box(-.55, 13.6, .55, 14.9), z, z + .03, GLASS, sides=False)
        m.relief(F, box(-.75, 13.4, .75, 15.1).difference(box(-.55, 13.6, .55, 14.9)), z, z + .12)
        m.relief(F, round_top(1.3, 3.1, 0, 7.4), R - 2.08, R - 2.04, DARK, sides=False)
        for u in np.linspace(-half, half, 6)[:-1] + half / 5:
            m.block(F, u - .17, u + .17, 16.2, 16.8, z, z + .75)
    m.lathe((0, 0, 0), [(R, 12.5), (R + .22, 12.6), (R + .22, 12.95), (R, 13.0)], 40)
    m.lathe((0, 0, 0), [(R, 16.75), (R + .95, 16.85), (R + 1.05, 17.5), (R + .2, 17.75), (R + .2, 18.2), (R - .6, 18.2), (R - .8, 17.6), (R - 3.5, 18.2), (3.2, 19.3), (3.2, 19.7), (2.6, 19.9), (0, 20.4)], 40, STONE)
    m.lathe((0, 0, 0), [(R - .82, 17.65), (R - 3.5, 18.26), (3.25, 19.36)], 40, LEAD)
    return box(-s, -s, s, s).union(shapely.union_all([box(x * 2.05 - .5, y0, x * 2.05 + .5, y0 + 1.0) for x in np.arange(-3.5, 4) for y0 in (-s - deep, s + deep - 1.0)])).union(
        shapely.union_all([box(x0, y * 2.05 - .5, x0 + 1.0, y * 2.05 + .5) for y in np.arange(-3.5, 4) for x0 in (-s - deep, s + deep - 1.0)]))


def fabien(m, plans):
    """The seat of the Communist Party by Oscar Niemeyer, 1971: a curtain of glass in an S on a few pillars, and in 1980 the white dome
    of its hall in the grass."""
    curve, dome = (plans[k] for k in PLACES["fabien"][4])
    ring = np.array(shapely.orient_polygons(curve.simplify(.25)).exterior.coords)
    top, floors = 23.6, 6
    TW.floor(m, curve, 4.0, 5.0, STONE)
    TW.floor(m, curve, top, top + .55, STONE)
    levels = np.linspace(5.0, top, floors + 1)
    sides = [i for i in range(len(ring) - 1) if np.hypot(*(ring[i + 1] - ring[i])) > 6]
    ends = sorted(sides, key=lambda i: -np.hypot(*((ring[i] + ring[i + 1]) / 2 - curve.centroid.coords[0])))[:2]
    for i, (p, q) in enumerate(zip(ring[:-1], ring[1:])):
        F, w = between(p, q)
        if w < .3:
            continue
        # The two short ends are bare concrete.
        bare = i in ends
        for h, up in zip(levels, levels[1:]):
            m.strip(F, -w / 2, w / 2, [(0, h), (0, h + .75)], STONE if bare else IRON, False)
            m.strip(F, -w / 2, w / 2, [(0, h + .75), (0, up)], STONE if bare else TW.SMOKE, False)
        if not bare:
            n = max(int(round(w / 1.5)), 1)
            for x in np.linspace(-w / 2, w / 2, n + 1)[:-1]:
                m.block(F, x - .05, x + .05, 5.0, top, 0, .13, TW.ALUMINIUM)
            for h in levels[1:-1]:
                m.block(F, -w / 2, w / 2, h - .06, h + .06, 0, .12, TW.ALUMINIUM)
    # The terrace on the roof has concrete sails of its own.
    core = curve.buffer(-3.6)
    TW.floor(m, core, top + .5, top + 3.4, STONE)
    foot = shapely.union_all([curve.buffer(-3.2).intersection(Point(*curve.exterior.interpolate(t, True).coords[0]).buffer(4.6)) for t in np.linspace(.05, .95, 9)])
    TW.floor(m, foot, -4, 4.1, STONE)
    x, y = dome.centroid.coords[0]
    r = math.sqrt(dome.area / math.pi)
    t = np.linspace(0, math.pi / 2, 12)
    m.lathe((x, y, 1.2), [(r + .1, -4), *((r * math.cos(a), 6.4 * math.sin(a) ** 1.15) for a in t)], 40, STONE)
    return shapely.union_all([foot, Point(x, y).buffer(r)])


# --- The lift bridge of Rue de Crimée, and the rock in the Buttes-Chaumont -------------------------------------------------

def crimee(m, plans):
    """Built in 1885: the water of the city lifted the deck between four iron columns with big wheels on top."""
    for x in (-8.4, 8.4):
        for y in (-3.9, 3.9):
            m.lathe((x, y, 0), [(.95, -1.5), (.95, .3), (.7, .5), (.55, .9), (.5, 7.2), (.62, 7.4), (.8, 7.8), (.8, 8.1)], 14, TW.SMOKE)
            for a in np.arange(6) * math.pi / 3:
                F = Frame((x, y, 0), (math.cos(a), math.sin(a), 0))
                m.block(F, -.05, .05, 1.0, 7.1, .45, .57, LEAD)
            W = Frame((x, y, 0), (0, 1 if y > 0 else -1, 0))
            for r, z in ((1.25, .22), (.3, .34)):
                m.relief(W, Point(0, 9.0).buffer(r, 8).difference(Point(0, 9.0).buffer(r * .82, 8) if r > 1 else Point(0, 0)), -z, z, TW.SMOKE, back=True)
            for a in np.arange(6) * math.pi / 6:
                d = np.array([math.cos(a), math.sin(a)]) * 1.1
                m.relief(W, LineString([np.array([0, 9.0]) - d, np.array([0, 9.0]) + d]).buffer(.07), -.08, .08, TW.SMOKE, back=True)
            m.block(W, -.35, .35, 8.0, 9.0, -.5, -.24, TW.SMOKE)
            m.block(W, -.35, .35, 8.0, 9.0, .24, .5, TW.SMOKE)
            for s in (-1.24, 1.24):
                m.block(W, s - .04, s + .04, .4, 9.0, -.12, .12, LEAD)
        for e in (-1, 1):
            m.block(FRONT, x - .15, x + .15, 7.5, 8.0, e * 3.9 - .1 if e < 0 else -3.9, 3.9 if e > 0 else -3.8, TW.SMOKE)
    return shapely.union_all([Point(x, y).buffer(.95, 4) for x in (-8.4, 8.4) for y in (-3.9, 3.9)])


def sibylle(m, plans):
    """The temple on the rock: Davioud's copy, of 1867, of the round one at Tivoli."""
    m.lathe((0, 0, 0), [(3.6, -2.0), (3.6, .2), (3.3, .2), (3.3, .5), (3.0, .5), (3.0, .8), (0, .8)], 24, STONE, True)
    for k in range(8):
        a = (k + .5) * math.pi / 4
        column(m, (2.45 * math.cos(a), 2.45 * math.sin(a), .8), .27, 4.7)
        F = Frame((0, 0, 0), (math.cos(a + math.pi / 8), math.sin(a + math.pi / 8), 0))
        m.buds(F.at([[-.55, 6.05], [0, 6.0], [.55, 6.05]], 2.72), (.22, .1, .14))
    m.lathe((0, 0, 0), [(2.1, 5.5), (2.72, 5.5), (2.72, 6.3), (3.05, 6.5), (3.1, 6.75), (2.5, 6.85)], 24, STONE)
    m.lathe((0, 0, 0), [(2.7, 6.75), (2.5, 7.4), (1.9, 8.1), (1.0, 8.6), (.35, 8.75), (.3, 9.0), (.42, 9.2), (.1, 9.6), (0, 9.7)], 24, LEAD)
    m.lathe((0, 0, 0), [(2.1, 5.5), (0, 5.5)], 24, STONE)
    return shapely.union_all([Point(2.45 * math.cos(a), 2.45 * math.sin(a)).buffer(.4, 3) for a in (np.arange(8) + .5) * math.pi / 4])


CABLES = 32.9                   # half the length of the footbridge


def cables(m, plans):
    """The footbridge to the island, 1867: 66 m on two cables, between stone piers on either cliff."""
    x = np.linspace(-CABLES, CABLES, 45)
    way = lambda v: np.interp(v, (-CABLES, CABLES), (0, 1.0)) + .3 * (1 - (v / CABLES) ** 2)
    sag = lambda v: way(v) + 1.25 + 3.1 * (v / CABLES) ** 2
    strip = lambda lo, hi: Polygon([*((v, way(v) + lo) for v in x), *((v, way(v) + hi) for v in x[::-1])])
    m.quads([[(a, -1.2, way(a)), (b, -1.2, way(b)), (b, 1.2, way(b)), (a, 1.2, way(a))] for a, b in zip(x[:-1], x[1:])], [UP] * (len(x) - 1), WOOD)
    m.quads([[(a, 1.2, way(a) - .2), (b, 1.2, way(b) - .2), (b, -1.2, way(b) - .2), (a, -1.2, way(a) - .2)] for a, b in zip(x[:-1], x[1:])], [-UP] * (len(x) - 1), WOOD)
    for e in (-1, 1):
        F = Frame((0, 0, 0), (0, -1, 0))
        z = 1.2 * e
        m.relief(F, strip(-.32, .06), z - .06, z + .06, TW.SMOKE, back=True)
        for lo in (.55, 1.06):
            m.relief(F, strip(lo, lo + .05), z - .025, z + .025, IRON, back=True)
        for v in np.linspace(-CABLES, CABLES, 45)[1:-1]:
            m.block(F, v - .02, v + .02, way(v) - .1, max(sag(v), way(v) + 1.06), z - .02, z + .02, IRON)
        for a, b in zip(x[:-1], x[1:]):
            m.relief(F, LineString([(a, way(a) + .06), (b, way(b) + 1.06)]).union(LineString([(a, way(a) + 1.06), (b, way(b) + .06)])).buffer(.014, cap_style="flat"), z - .01, z + .01, IRON, back=True, sides=False)
        limb(m, [(v, -z, sag(v)) for v in x[::2]], [.05] * len(x[::2]), IRON, 5)
        for end in (-1, 1):
            low, at = way(end * CABLES), (end * (CABLES + .35), -z * 1.3, 0)
            m.lathe(at, [(.78, low - 7.0), (.78, low + .5), (.66, low + .62), (.60, low + 4.1), (.80, low + 4.25), (.80, low + 4.5), (.1, low + 5.0), (0, low + 5.0)], 4, STONE, True, math.pi / 4)
            limb(m, [(end * (CABLES + .3), -z * 1.2, sag(end * CABLES)), (end * (CABLES + 6.0), -z * 1.3, low - .3)], (.05, .05), IRON, 5)
    return shapely.union_all([Point(a * (CABLES + .35), b * 1.56).buffer(.55, 1) for a in (-1, 1) for b in (-1, 1)])


def arch(m, plans):
    """The stone bridge between the island and the southern cliff, 22 m above the lake."""
    F, half = Frame((0, 0, 0), (0, -1, 0)), 1.5
    r = 5.8
    a = np.linspace(0, math.pi, 25)
    hole = Polygon([(r, -30), *zip(r * np.cos(a), -7.0 + 5.9 * np.sin(a)), (-r, -30)])
    m.relief(F, box(-8.6, -21, 8.6, 0).difference(hole), -half, half, STONE, back=True)
    ring = LineString(np.column_stack([(r + .3) * np.cos(a), -7.0 + 6.2 * np.sin(a)])).buffer(.3, cap_style="flat")
    m.relief(F, ring, -half - .06, half + .06, STONE, back=True)
    for z in (-half, half - .3):
        m.relief(F, box(-8.6, 0, 8.6, .95), z, z + .3, STONE, back=True)
        m.relief(F, box(-8.7, .95, 8.7, 1.1), z - .06, z + .36, STONE, back=True)
    return Polygon()             # its feet stand on the cliffs, where nobody gets: walls around them would bar the way over it


def walks(name):
    """What one walks on up there, and the railings: quads in Lambert 93, or nothing."""
    if name == "cables":
        x = np.linspace(-CABLES, CABLES, 12)
        z = np.interp(x, (-CABLES, CABLES), (0, 1.0)) + .3 * (1 - (x / CABLES) ** 2)
        x, z, half = np.array([x[0] - 1.6, *x, x[-1] + 1.6]), np.array([z[0] - .45, *z, z[-1] - .45]), 1.15
    elif name == "arch":
        x, z, half = np.array([-10.0, -8.6, 8.6, 10.0]), np.array([-.35, 0, 0, -.35]), 1.2
    else:
        return np.zeros((0, 4, 3))
    at = lambda i, y, up: (x[i], y, z[i] + up)
    q = [[at(i, y0, a), at(i + 1, y0, a), at(i + 1, y1, b), at(i, y1, b)] for i in range(len(x) - 1) for y0, y1, a, b in ((-half, half, 0, 0), (-half, -half, -.3, 1.1), (half, half, -.3, 1.1))]
    px, py, angle, ground, _ = PLACES[name]
    c, s = math.cos(math.radians(angle)), math.sin(math.radians(angle))
    return np.array(q) @ np.array([[c, s, 0], [-s, c, 0], [0, 0, 1]]) + [px, py, ground]


def mairie_19(m, plans):
    """The town hall of the 19th arrondissement, 1878, across from the park, in the style of Louis XIII with a belfry over the door."""
    whole = shapely.union_all(list(plans.values()))
    door = box(.6, -6, 11.9, 8)
    PA.house(m, [(whole.intersection(door), 17.4, [(1.0, 20.5), (3.8, 25.4)], lambda p, n, court: None if n[1] < -.8 else "mairie"),
        (PA.less(whole, [door]), 15.6, [(1.2, 18.8), (4.0, 20.8)], lambda p, n, court: "mairie")])
    x0, _, x1, _ = whole.intersection(door).bounds
    y = whole.intersection(door).bounds[1]
    c, w = (x0 + x1) / 2, (x1 - x0) / 2
    F = Frame((c, y + .02, 0), (0, -1, 0))
    holes = [LV.opening(m, F, x, 2.1, (.6, 4.8, "arch", None, 1), 0, 0) for x in (-3.3, 0, 3.3)] + [LV.opening(m, F, x, 1.9, (7.4, 5.4, "arch", "gable", 1), 0, 0) for x in (-3.3, 0, 3.3)]
    wall(m, F, 0, box(-w, -1.5, w, 17.4), holes, .6)
    MO.order(m, F, (-5.0, -1.65, 1.65, 5.0), 6.9, 8.0, .42, .75, -w, w, 1.6, .6)
    m.block(F, -w, w, 6.2, 6.9, 0, 1.4)
    m.ledge(F, -w, w, 16.4, 1.0, 0, .8)
    pediment(m, F, 0, 17.4, 4.2, 2.8, .5, 1.6)
    station_clock(m, 0, 18.5, .7, .8, F)
    at = (c, y + 5.4, 0)
    m.lathe(at, [(2.3, 24.0), (2.3, 25.8), (2.0, 26.0), (1.6, 26.2), (1.6, 30.0), (2.1, 30.3), (2.0, 30.6), (1.2, 32.0), (.9, 33.0), (.3, 34.0), (.06, 34.4), (.03, 37.0), (0, 37.1)], 8, LEAD, True, math.pi / 8)
    for k in range(8):
        t = k * math.pi / 4
        m.relief(Frame(at, (math.cos(t), math.sin(t), 0)), round_top(.8, 2.8, 0, 26.6), 1.5, 1.53, DARK, sides=False)
    return whole


# --- All of them ------------------------------------------------------------------------------------------------------

#         middle, direction of x (degrees from the east), level of the ground, houses of the survey they replace
PLACES = {
    "july": (653708.72, 6861643.04, -18.0, 37.9, ()),
    "gare_de_lyon": (653979.3, 6860692.0, 232.5, 38.6, ("0000000240741690", "0000000240743224", "0000000240743225", "0000000240741455", "0000000240741689")),
    "vincennes": (653778.4, 6861579.5, 191.5, 36.4, ("0000000240742020", "0000000240742021", "0000000240742022")),
    **{"daumesnil_%d" % k: (*np.round(np.mean([p[:2] for v in piece for p in v], axis=0)).tolist(), 0.0, 35.0, tuple(i.rjust(16, "0") for i in ids)) for k, (piece, ids) in enumerate(zip(VAULTS, (
        ("240742120",), ("240741799", "240741753"), ("240743532", "240742404", "240742402"), ("240742514", "240742809"), (), ("240743047", "167791", "167792", "2496152921"))))},
    "fabien": (653900.0, 6864387.0, 0.0, 57.8, ("0000000253250460", "0000000000155751")),
    "villette": (653765.2, 6865012.2, 35.5, 52.0, ("0000000000154008", "0000000000154011")),
    "crimee": (654492.7, 6865551.3, -53.0, 53.4, ()),
    "sibylle": (654754.6, 6864738.6, 0, 89.8, ("0000000240767823",)),
    "cables": (654660.1, 6864732.35, 1.3, 68.3, ()),
    "arch": (654751.5, 6864650.5, 90.0, 80.75, ()),
    "mairie_19": (654675.0, 6864930.0, 26.5, 63.0, ("0000000240767983",))}


def build(name, homes, survey, part=0):
    make = daumesnil(int(name.split("_")[1])) if name.startswith("daumesnil") else globals()[name]
    return PA.placed(PLACES[name], make, homes, survey, part)
