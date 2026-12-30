"""The churches one only knows if one lives beside them: parishes of the outer arrondissements, chapels of hospitals and convents, the Eastern churches, and the old village churches beyond the city's gates.

They work like those of churches_small.py and churches_more.py, which have the tools: sizes for `church` read from the laser scan, and a front of each one's own, drawn from photographs by eye. Those of which
no photograph was found say so.
"""
import math

import numpy as np
import shapely
import shapely.prepared
from shapely.geometry import LineString, Point, Polygon, box

import church_fronts as Q
import churches_more as CY
import churches_parish as CP
import churches_small as SM
import figures
import fronts as FR
import palaces as PA
import pedestals as PD
from church_fronts import MIMOSA, bay, claustra, coping, gate, lunette, mosaic, niche, pier, quoins
from churches import SLATE, TILE, column, plane, round_top
from churches import between as between_
from churches_more import barrel, rose_window
from churches_parish import CLASSIC, GOTHIC, MODERN, ROCK, ROMAN, church, cross_on, hood, leaves, orders, pillar
from churches_small import FR_door, arch_ring, belfry, cross_of_stone, slab, slate_spire, square, stairs_
from churches_west import TRAVERTINE
from fire_stations import GATE_GREEN as GREEN
from hospitals import OCHRE
from monuments import ROSE, SCARLET, station_clock
from monuments_east import BRICK
from monuments_south import AZURE, CONCRETE
from notre_dame import DARK, GLASS, IRON, LEAD, STONE, UP, WOOD, Frame, disc, pointed, wall
from palaces import VERDIGRIS
from towers import BROWN, SMOKE

LV, GOLD, CLAY = CP.LV, 8, CP.CLAY
WHITE = LV.PAINT
G, R, C, M = GOTHIC, ROMAN, CLASSIC, MODERN
SIDES = ((1, 0), (0, 1), (-1, 0), (0, -1))


def between(a, b):
    return between_(np.asarray(a, float)[:2], np.asarray(b, float)[:2])


def solid(plans, grow=.2):
    return shapely.union_all(list(plans.values())).buffer(grow, join_style="mitre").buffer(.05 - grow, join_style="mitre")


def slits(m, F, x, y, w, h, n=1, gap=.5, louvre=None, z=0.0, deep=.4):
    """Narrow openings side by side. Returns their holes."""
    out = []
    for i in range(n):
        q = box(x + (i - (n - 1) / 2) * (w + gap) - w / 2, y, x + (i - (n - 1) / 2) * (w + gap) + w / 2, y + h)
        out.append(q)
        m.relief(F, q, z - deep, z - deep + .03, DARK if louvre is None else louvre, sides=False)
        if louvre is not None:
            for t in np.arange(y + .15, y + h - .1, .3):
                m.block(F, q.bounds[0], q.bounds[2], t, t + .08, z - deep, z - deep + .16, louvre)
    return out


def pyramid(m, u, v, r, foot, tip, finish, over=0.0, sides=4):
    k = 1 / math.cos(math.pi / sides)
    m.lathe((u, v, 0), [((r + over) * k, foot - .15), ((r + over) * k, foot), (.05, tip)], sides, finish, True, math.pi / sides)


def rough(m, F, shape, holes, finish=ROCK, luck=0, high=(.34, .5), wide=(.5, 1.1), out=(.02, .13)):
    """Blocks that were left as they broke, in courses."""
    pick = np.random.default_rng(luck)
    x0, y, x1, top = shape.bounds
    keep = shapely.prepared.prep(shape.difference(shapely.union_all(holes).buffer(.28, join_style="mitre")) if holes else shape)
    while y < top:
        h, x = pick.uniform(*high), x0 - pick.uniform(0, .5)
        while x < x1:
            w = pick.uniform(*wide)
            b = box(max(x, x0) + .02, y + .02, min(x + w, x1) - .02, y + h)
            if x + w > x0 + .1 and b.is_valid and keep.contains(b):
                o = pick.uniform(*out)
                m.relief(F, b, 0, o, finish, sides=o > .04)
            x += w
        y += h + .01


def flight(m, F, x, z, half, floor, n, tread=.32, finish=STONE, foot=-1.5):
    """Steps in front of a wall that come up to a landing at z metres before it."""
    rise = floor / n
    for i in range(n):
        m.block(F, x - half, x + half, foot, floor - i * rise, z + i * tread - (.5 if i == 0 else 0), z + (i + 1) * tread, finish)


# --- Saint-François-d'Assise, Rue de la Mouzaïa -----------------------------------------------------------------------------------------------------

def assise(m):
    """The Courcoux brothers, 1914 to 1926: brick with roofs of tile, as in Umbria, and a tower of 32 m over the portal."""
    u, v, r, s = -3.9, -13.2, 3.7, BRICK
    m.lathe((u, v, 0), [((r + .55) * math.sqrt(2), 7.0), ((r + .1) * math.sqrt(2), 20.6)], 4, s, True, math.pi / 4)
    for k, d in enumerate(SIDES):
        F = Frame((u + d[0] * r, v + d[1] * r, 0), (*d, 0))
        arch = round_top(3.7, 5.0, 0, 21.0, 8)
        small = [round_top(.62, 2.3 + (.4 if i == 1 else 0), (i - 1) * .92, 21.3, 4) for i in range(3)]
        m.relief(F, arch, -.7, -.5, s, sides=False)
        for q in small:
            m.relief(F, q, -.5, -.44, DARK, sides=False)
            m.relief(F, q.buffer(.1).difference(q), -.5, -.4, TRAVERTINE)
        m.relief(F, disc(0, 24.7, .3, 4), -.5, -.42, DARK, sides=False)
        m.relief(F, arch_ring(3.7, 5.0, 0, 21.0, .5), 0, .14, ROSE)
        wall(m, F, 0, box(-r, 20.5, r, 27.2), [arch], .7, s)
        for i in range(12):                                                                            # teeth under the eaves
            x = -r + .3 + i * (2 * r - .6) / 11
            m.block(F, x - .16, x + .16, 26.2, 27.0, 0, .34, ROSE)
        m.ledge(F, -r, r, 25.9, .25, 0, .2, ROSE)
        slit = box(-.17, 9.5, .17, 19.2) if k != 0 else box(-.17, 11.5, .17, 19.6)
        m.relief(F, slit, .3, .62, DARK, back=False)
        L = Frame((u + d[0] * (r - .75), v + d[1] * (r - .75), 0), (*d, 0))
        q = [round_top(.7, 1.5, (i - 2) * 1.02, 29.0, 4) for i in range(5)]
        for a in q:
            m.relief(L, a, -.35, -.3, DARK, sides=False)
        wall(m, L, 0, box(-r + .75, 28.0, r - .75, 31.0), q, .35, s)
        m.ledge(L, -r + .7, r - .7, 28.6, .2, 0, .14, ROSE)
    m.lathe((u, v, 0), [((r + 1.15) * math.sqrt(2), 27.05), ((r + 1.15) * math.sqrt(2), 27.25), ((r - .7) * math.sqrt(2), 28.7)], 4, TILE, True, math.pi / 4)
    m.lathe((u, v, 0), [((r + .3) * math.sqrt(2), 30.9), ((r + .3) * math.sqrt(2), 31.1), (.05, 32.8)], 4, TILE, True, math.pi / 4)
    F = Frame((u + r + .62, v, 0), (1, 0, 0))                                                          # the portal, a gable of white stone
    hole = round_top(3.9, 5.2, 0, -.3, 9)
    for d in SIDES:
        T = Frame((u + d[0] * (r + .55), v + d[1] * (r + .55), 0), (*d, 0))
        wall(m, T, 0, box(-r - .55, CP.FOOT, r + .55, 7.0), [hole] if d[0] > 0 else [], .4, s)
    roof = Polygon([(-3.6, CP.FOOT), (3.6, CP.FOOT), (3.6, 4.9), (0, 7.7), (-3.6, 4.9)])
    m.relief(F, roof.difference(hole), -.8, .75, s, back=True)
    for i, f in enumerate((ROSE, s, ROSE)):
        a = hole.buffer(-.22 * i, join_style="mitre").difference(hole.buffer(-.22 * (i + 1), join_style="mitre")).intersection(box(-3, -.3, 3, 9))
        m.relief(F, a, -.8 - .1 * i, .45 - .3 * i, f, back=False)
    m.relief(F, arch_ring(3.9, 5.2, 0, -.3, .62, .08), .7, .86, TRAVERTINE)
    for e in (-1, 1):
        coping(m, F, (e * 4.2, 4.5), (0, 7.75), .5, 1.2, .55, TRAVERTINE, high=.42)
        m.block(F, *sorted((e * 3.0, e * 4.3)), 4.2, 4.75, -.5, .95, TRAVERTINE)
        m.relief(F, disc(e * 2.7, 4.0, .28, 3), .74, .80, TRAVERTINE)
    m.block(F, -1.9, 1.9, -.5, 5, -2.4, -2.3, DARK)
    for i in range(7):
        m.block(F, -1.75, 1.75, -.6, .2 + i * .2, -.4 - i * .3, -.05 - i * .3, STONE)
    SM.on_arch(m, F, "EGLISE SAINT FRANCOIS D'ASSISE", 0, 2.95, 2.22, .26, z=.84)
    m.block(F, -.5, .5, 8.3, 8.6, -.3, .55, TRAVERTINE)
    figures.put(m, F, "saint", 0, 8.6, .15, 2.0, TRAVERTINE, version="light")


# --- Notre-Dame-des-Otages, Rue Haxo ---------------------------------------------------------------------------------------------------------------------

def otages(m, F, w, walls, ridge, st, finish):
    """Julien Barbier, 1936 to 1938, where 49 hostages of the Commune were shot: a tower that rises out of the gable, with battlements."""
    s, t = STONE, 2.75
    door = round_top(1.9, 3.9, 0, 1.4, 7)
    m.relief(F, door, -.6, -.55, WOOD, sides=False)
    m.block(F, -.04, .04, 1.4, 5.0, -.55, -.5, DARK)
    holes = [door]
    for x in (-3.9, -1.35, 1.35, 3.9):
        q = round_top(.8, 1.7, x, 6.9, 5)
        holes.append(q)
        m.relief(F, q, -.4, -.38, GLASS, sides=False)
    for x in (-5.4, -4.75, -4.1, 4.4):
        q = round_top(.36, 1.3, x, 2.4, 4)
        holes.append(q)
        m.relief(F, q, -.4, -.38, GLASS, sides=False)
    twin = [round_top(1.15, 3.9, e * .72, 14.4, 6) for e in (-1, 1)]
    for q in twin:
        x = q.centroid.x
        m.relief(F, q, -.7, -.68, DARK, sides=False)
        for y in np.arange(14.8, 17.6, .55):
            m.strip(F, x - .57, x + .57, [(-.66, y + .32), (-.2, y)], SLATE)
    curve = [(e * (t + (6.9 - t) * k), 13.7 - (13.7 - walls - .5) * k ** .82) for e in (1,) for k in np.linspace(0, 1, 7)]
    shape = Polygon([(-6.9, CP.FOOT), (6.9, CP.FOOT), *curve[::-1], (t, 19.4), (-t, 19.4), *[(-x, y) for x, y in curve]])
    slab(m, F, shape, holes + twin, .6, s, body=.9)
    for a, b in zip(curve[:-1], curve[1:]):
        for e in (-1, 1):
            coping(m, F, (e * b[0], b[1]), (e * a[0], a[1]), 0, .9, .16, s, high=.24)
    B = Frame((F.o[0] - 4.6, F.o[1], 0), (-1, 0, 0))                                              # the other sides of the tower
    slab(m, B, box(-t, 9, t, 19.4), [], .5, s, body=.5)
    for e in (-1, 1):
        S = Frame((F.o[0] - 2.3, F.o[1] + e * t, 0), (0, e, 0))
        q = [round_top(1.0, 3.6, k * .72, 14.6, 5) for k in (-1, 1)]
        for a in q:
            m.relief(S, a, -.6, -.55, DARK, sides=False)
        wall(m, S, 0, box(-2.3, 9, 2.3, 19.4), q, .6, s)
    for A, l in ((F, t), (B, t), *[(Frame((F.o[0] - 2.3, F.o[1] + e * t, 0), (0, e, 0)), 2.3) for e in (-1, 1)]):
        m.block(A, -l - .12, l + .12, 18.6, 19.9, -.5, .14, s)
        for e in (-1, 1):
            m.block(A, *sorted((e * (l - .95), e * (l + .16))), 19.9, 21.0, -.7, .16, s)
            m.relief(A, box(e * (l - .4) - .07, 18.9, e * (l - .4) + .07, 20.5), .16, .18, DARK, sides=False)
        m.relief(A, Polygon([(-.8, 19.9), (.8, 19.9), (0, 21.9)]), -.4, .1, s, back=True)
    pyramid(m, F.o[0] - 2.3, F.o[1], 1.9, 19.9, 23.6, s, .1, 8)
    cross_on(m, F.o[0] - 2.3, F.o[1], 23.5, 2.6)
    # Christ at the pillar, with an angel in low relief on each side.
    m.lathe(F.at([0, 6.6], .2), [(.42, 0), (.5, .2), (.26, .5), (.26, .9), (.42, 1.1), (0, 1.1)], 8, s)
    figures.put(m, F, "saint", 0, 7.7, .3, 2.5, s, version="light")
    m.lathe(F.at([0, 10.4], .2), [(.3, 0), (.6, .3), (.6, .75), (.72, .85), (.72, 1.0), (0, 1.02)], 8, s, True)
    for e in (-1, 1):
        figures.put(m, F, "angel", e * 2.6, 8.2, .06, 1.7, s, flip=e < 0, behind=0, version="tiny")
    # The porch: three arches under a roof of stone.
    at = [(0, -2.9), (2.0, -2.5), (3.3, -1.35), (3.3, 1.35), (2.0, 2.5), (0, 2.9)]
    o = F.o
    pts = [np.array([o[0] + a, o[1] + b, 0]) for a, b in at]
    for a, b in zip(pts[:-1], pts[1:]):
        P, l = between(a, b)
        if l < 1.0:
            continue
        w_ = l * .66
        q = round_top(w_, 2.6 + w_ / 2, 0, 1.4, 7)
        m.relief(P, box(-l / 2, 1.4, l / 2, 5.5).difference(q), -.45, 0, s, back=True)
        m.relief(P, arch_ring(w_, 2.6 + w_ / 2, 0, 1.4, .3), 0, .06, s)
        m.ledge(P, -l / 2, l / 2, 5.4, .3, 0, .25, s)
    c = np.array([o[0], o[1], 7.0])
    for a, b in zip(pts[:-1], pts[1:]):
        out = lambda q: np.array([o[0] + (q[0] - o[0]) * 1.09, o[1] + (q[1] - o[1]) * 1.09, 5.7])
        plane(m, [out(a), out(b), c], s)
    for i in range(7):
        k = i * .34
        shape = Polygon([(o[0], o[1] - 3.1 - k), (o[0] + 2.4 + k, o[1] - 2.8 - k), (o[0] + 3.6 + k, o[1] - 1.5 - k * .5), (o[0] + 3.6 + k, o[1] + 1.5 + k * .5), (o[0] + 2.4 + k, o[1] + 2.8 + k), (o[0], o[1] + 3.1 + k)])
        plate(m, shape, -1.0, 1.4 - i * .2, s)


def plate(m, shape, low, high, finish):
    """A slab of any outline that lies flat, with its edges."""
    PD.moulded(m, shape, [(0, low), (0, high)], finish)
    PD.lid(m, shape, high, finish)


# --- L'Immaculée-Conception, Rue du Rendez-Vous ------------------------------------------------------------------------------------------------------------

def immaculee(m, F, w, walls, ridge, st, finish):
    """Delebarre de Bay, 1874 to 1877: a tower in the middle of the front, with a spire of stone between small gables."""
    s, r = STONE, 3.0
    holes = []
    for e in (-1, 1):
        x = e * 6.9
        holes.append(aedicula(m, F, x, 3.4, 1.7, 4.0, 3 + e))
        q = slits(m, F, x, 8.0, .42, 1.3, 2, .3)
        holes += q
        m.relief(F, shapely.union_all(q).buffer(.16, join_style="mitre").difference(shapely.union_all(q)), 0, .1, s)
        a = Polygon([(e * 3.0, CP.FOOT), (e * 9.4, CP.FOOT), (e * 9.4, 8.2), (e * 4.9, 11.0), (e * 4.9, 15.0), (e * 3.0, 16.0)])
        slab(m, F, a, [h for h in holes if a.intersects(h)], .5, s, body=1.0)
        for p, q in (((e * 9.6, 8.0), (e * 4.7, 11.0)), ((e * 5.1, 14.9), (e * 2.9, 16.0))):
            coping(m, F, p, q, 0, 1.0, .2, s, high=.36)
        for x_, y in ((9.0, 9.0), (4.6, 15.4)):
            m.block(F, e * x_ - .55, e * x_ + .55, y - 9.0 if y > 10 else CP.FOOT, y, -.7, .4, s)
            m.pinnacle(F.at([e * x_, y - .1], -.1), 1.1, 3.0, s)
        m.ledge(F, *sorted((e * 3.0, e * 9.4)), 2.6, .3, 0, .2, s)
    T, u, v = F.moved(0, 0, .9), F.o[0] + .9 - r, F.o[1]
    portal = gate(m, T.moved(0, 0, 1.0), 0, 4.0, 3.9, 5.9, 2, 1, step=.45, lintel=3.6, round_=True, narrow=.36, finish=s)
    m.relief(T.moved(0, 0, 1.0), Polygon([(-2.9, CP.FOOT), (2.9, CP.FOOT), (2.9, 6.1), (0, 8.2), (-2.9, 6.1)]).difference(portal), -1.0, 0, s)
    for e in (-1, 1):
        coping(m, T.moved(0, 0, 1.0), (e * 3.2, 5.9), (0, 8.1), 0, 1.0, .25, s, high=.32)
        m.block(T, e * 2.3 - .5, e * 2.3 + .5, CP.FOOT, 17.6, -.2, .5, s)
    m.relief(T.moved(0, 0, 1.0), disc(0, 7.0, .5, 5).difference(disc(0, 7.0, .36, 5)), 0, .12, s)
    lights = slits(m, T, 0, 9.0, .75, 4.8, 2, 1.25)
    front = lights + [round_top(.8, 5.6, 0, 9.6, 5)]
    m.relief(T, front[-1], -.4, -.36, GLASS, sides=False)
    niche(m, T, 0, 9.6, 0, 2.2, 1, s, "madonna")
    wall(m, T, 0, box(-r, CP.FOOT, r, 18.6), front, .4, s)
    for d in SIDES[1:]:
        S = Frame((u + d[0] * r, v + d[1] * r, 0), (*d, 0))
        wall(m, S, 0, box(-r, CP.FOOT, r, 18.6), [], .4, s)
    station_clock(m, 0, 16.6, .1, .85, T)
    belfry(m, u, v, r, 18.6, 25.0, (3, 1.2, 3.9, 19.9), s, louvre=SLATE, corner=0)
    for d in SIDES:
        S = Frame((u + d[0] * r, v + d[1] * r, 0), (*d, 0))
        m.relief(S, Polygon([(-1.25, 25.0), (1.25, 25.0), (0, 28.6)]), -1.0, -.1, s, back=True)
        m.relief(S, round_top(.7, 1.5, 0, 25.3, 4), -.1, -.06, DARK, sides=False)
        for e in (-1, 1):
            m.block(S, e * (r - .5) - .5, e * (r - .5) + .5, 25.0, 25.9, -1.0, 0, s)
    for a in (-1, 1):
        for b in (-1, 1):
            m.pinnacle((u + a * (r - .5), v + b * (r - .5), 25.8), .9, 2.6, s)
    m.lathe((u, v, 0), [(2.75, 25.0), (2.6, 25.5), (.18, 34.5)], 8, s, True, math.pi / 8)
    for k in range(8):
        a = (k + .5) * math.pi / 4
        d = np.array([math.cos(a), math.sin(a), 0])
        m.buds_along(np.array([u, v, 26.0]) + d * 2.5, np.array([u, v, 34.0]) + d * .3, 1.0, .12, s)
    cross_on(m, u, v, 34.3, 2.6)
    stairs_(m, T.moved(0, 0, 1.0), 2.2, .5, 1.0, 3, s)


def aedicula(m, F, x, y, w, high, luck):
    """A niche with a pointed hood and a saint. Returns its hole."""
    q = pointed(w * .62, high * .55, high * .74, x, y + .3, 5)
    m.relief(F, q, -.55, -.5, STONE, sides=False)
    m.relief(F, q.buffer(.16, join_style="mitre").difference(q), 0, .16, STONE)
    m.block(F, x - w * .5, x + w * .5, y, y + .3, -.1, .3, STONE)
    figures.put(m, F, figures.one("church", luck), x, y + .3, -.15, high * .55, STONE, version="light")
    return q


# --- Saint-Jean-Baptiste-de-la-Salle, Rue du Docteur-Roux -------------------------------------------------------------------------------------------------------

def jb_salle(m, F, w, walls, ridge, st, finish):
    """Jacquemin, 1908 to 1910: yellow brick, and a tower that stands on a porch above a double flight of stairs."""
    b, s, r = finish, STONE, 2.75
    left, right = -w - .1, w + 3.7
    holes = [round_top(1.0, 3.4, e * 4.3, 6.9, 6) for e in (-1, 1)] + slits(m, F, 0, 11.4, .28, 3.4, 2, 6.2)
    for q in holes[:2]:
        m.relief(F, q, -.4, -.38, GLASS, sides=False)
        m.relief(F, q.buffer(.22, join_style="mitre").difference(q), 0, .12, s)
    m.relief(F, box(-.9, 5.0, .9, 8.4), -.35, -.33, WOOD, sides=False)
    holes.append(box(-.9, 5.0, .9, 8.4))
    slab(m, F, Polygon([(left, CP.FOOT), (w, CP.FOOT), (w, walls), (0, ridge + .4), (left, walls)]), holes, .4, b, body=1.0)
    slab(m, F, Polygon([(w, CP.FOOT), (right, CP.FOOT), (right, 10.6), (w, 13.4)]), [], .4, b, body=1.2)
    for e in (-1, 1):
        coping(m, F, (e * (w + .3), walls - .2), (0, ridge + .4), 0, 1.0, .35, s, high=.5)
        quoins(m, F, e * w, 5, walls - .3, -e, s)
        m.block(F, *sorted((e * (w - 1.3), e * (w + .35))), walls - .5, walls + .5, -1.0, .4, s)
    coping(m, F, (right + .3, 10.4), (w, 13.4), 0, 1.0, .3, s, high=.45)
    quoins(m, F, right, 0, 10.4, -1, s)
    m.block(F, left, right, CP.FOOT, 4.6, -.2, .12, ROCK)
    m.ledge(F, left, right, 4.6, .4, 0, .3, s)
    # The tower.
    u, v = F.o[0] + r - .1, F.o[1]
    base, arch = 5.0, round_top(3.3, 6.2, 0, 5.0, 8)
    for k, d in enumerate(SIDES):
        T = Frame((u + d[0] * r, v + d[1] * r, 0), (*d, 0))
        if k == 0:
            door = round_top(1.5, 3.3, 0, 0, 6)
            m.relief(T, door, -.5, -.45, WOOD, sides=False)
            wall(m, T, 0, box(-r, CP.FOOT, r, base - .3), [door], .5, ROCK)
            m.relief(T, door.buffer(.4, join_style="mitre").difference(door).intersection(box(-9, 0, 9, 9)), 0, .12, s)
        elif k != 2:
            wall(m, T, 0, box(-r, CP.FOOT, r, base - .3), [], .4, ROCK)
        if k == 2:
            wall(m, T, 0, box(-r, base, r, 24.0), [], .4, s)
            continue
        hole = arch if k == 0 else round_top(2.6, 5.4, 0, 5.0, 8)
        wall(m, T, 0, box(-r, base - .3, r, 13.4), [hole], .45, s)
        m.relief(T, hole.buffer(.35).difference(hole).intersection(box(-9, 8.5, 9, 99)), 0, .14, s)
        for e in (-1, 1):
            m.block(T, e * (r - .45) - .45, e * (r - .45) + .45, base, 12.4, 0, .28, s)
        m.relief(T, Polygon([(-r - .2, 12.4), (r + .2, 12.4), (r + .2, 12.8), (0, 14.5), (-r - .2, 12.8)]).difference(hole.buffer(.35)), -.2, .5, s)
        trio = slits(m, T, 0, 15.2, .55, 4.7, 3, .32, CLAY)
        five = slits(m, T, 0, 22.2, .42, .9, 5, .3)
        wall(m, T, 0, box(-r + .25, 13.4, r - .25, 24.0), trio + five, .5, s)
        station_clock(m, 0, 21.0, .08, .72, T)
        for y in (14.6, 20.0, 21.9):
            m.ledge(T, -r + .2, r - .2, y, .22, 0, .16, s)
    for d in SIDES:
        T = Frame((u + d[0] * (r - .25), v + d[1] * (r - .25), 0), (*d, 0))
        for i in range(8):
            x = -r + .5 + i * (2 * r - 1.0) / 7
            m.block(T, x - .13, x + .13, 23.4, 23.9, 0, .5, s)
        m.ledge(T, -r, r, 23.9, .35, 0, .65, s)
    slate_spire(m, u, v, r - .1, 24.2, 31.4, SLATE, .5)
    m.block(F, -r, r, base - .3, base, 0, 2 * r + .3, s)
    for i in range(3):
        figures.put(m, Frame((u + .4, v, 0), (1, 0, 0)), ("greatcoat", "youth", "putto")[i], (0, -.75, .8)[i], 5.9, (0, .3, .4)[i], (2.5, 1.5, 1.4)[i], s, version="light")
    m.block(Frame((u, v, 0), (1, 0, 0)), -1.3, 1.3, base, 5.9, -.6, 1.1, s)
    # The stairs on both sides, down to the street.
    for e in (-1, 1):
        n = 26
        for i in range(n):
            a, b_ = e * (r + i * .27), e * (r + (i + 1) * .27)
            o = 1.2 + 1.3 * math.sin(i / n * math.pi / 2)
            m.block(F, *sorted((a, b_)), CP.FOOT, base - .3 - i * .18, o, o + 1.9, ROCK if i % 9 else s)
        for k in (0, 1.9):
            xs = np.linspace(0, n * .27, 9)
            pts = [np.append((F.at([e * (r + x), 0], 1.2 + 1.3 * math.sin(x / (n * .27) * math.pi / 2) + k))[:2], base - .3 - x / .27 * .18) for x in xs]
            for p, q in zip(pts[:-1], pts[1:]):
                balusters(m, p, q, s)


def balusters(m, a, b, finish=STONE, high=1.0, step=.34):
    """A rail of stone on turned posts from a to b, which may lie at different heights."""
    a, b = np.array(a, float), np.array(b, float)
    d = b - a
    l = math.hypot(d[0], d[1])
    n = np.array([d[1], -d[0], 0]) / l
    for y0, y1, t in ((0, .14, .15), (high - .14, high, .16)):
        for s in (-1, 1):
            q = [a + n * t * s + UP * y0, b + n * t * s + UP * y0, b + n * t * s + UP * y1, a + n * t * s + UP * y1]
            m.quads([q if s > 0 else q[::-1]], [n * s], finish)
        q = [a - n * t + UP * y1, a + n * t + UP * y1, b + n * t + UP * y1, b - n * t + UP * y1]
        nn = np.cross(q[1] - q[0], q[2] - q[0])
        m.quads([q if nn[2] > 0 else q[::-1]], [nn / np.linalg.norm(nn) * (1 if nn[2] > 0 else -1)], finish)
    for k in range(max(int(l / step), 1)):
        c = a + d * (k + .5) / max(int(l / step), 1)
        m.lathe(c, [(.06, .1), (.12, .32), (.05, .62), (.08, high - .1)], 5, finish)


# --- Sainte-Claire at the Porte de Pantin -----------------------------------------------------------------------------------------------------------------------

def claire(m, plans):
    """André Le Donné, 1956 to 1958: a box of raw concrete that shows the boards it was cast in, on a flight of steps."""
    s, F = CONCRETE, Frame((0, 0, 0), (1, 0, 0))
    a = np.radians(np.linspace(90, 270, 15))
    room, apse = box(-21.0, -10.4, 0, 10.4), Polygon([(-21.0, 6.6), *[(-21.6 + 6.9 * np.cos(t), 6.6 * np.sin(t)) for t in a], (-21.0, -6.6)])

    def side(p, q, under, top, n):
        W, l = between(p, q)
        c, holes = (p + q) / 2, []
        if n[0] > .9 and l > 15:
            holes = [box(-1.8, 0, 1.8, 3.0)]
            m.block(W, -1.8, 1.8, 0, 3.0, -.5, -.42, CLAY)
            for x in np.arange(-1.6, 1.7, .4):
                m.block(W, x - .02, x + .02, 0, 3.0, -.42, -.38, DARK)
            m.relief(W, box(-2.1, 0, 2.1, 3.3).difference(holes[0]), -.4, .1, AZURE)
            for i in range(9):                                                                         # panes in a row that leans
                x, y = 6.8 + i * .08, 7.4 - i * .72
                h = box(x, y, x + .42, y + .5)
                holes.append(h)
                m.relief(W, h, -.4, -.38, GLASS, sides=False)
            FR.letters(m, W, "EGLISE CATHOLIQUE SAINTE CLAIRE", 0, 3.7, .32, .02, .04, .1, DARK, gap=.4, wide=.7)
        elif abs(n[1]) > .9 and l > 15:
            for x in np.arange(-l / 2 + 2.5, l / 2 - 1, 3.1):
                h = box(x - .25, 1.6, x + .25, 7.4)
                holes.append(h)
                m.relief(W, h, -.4, -.38, GLASS, sides=False)
        foot = CP.FOOT if under is None else under
        wall(m, W, 0, box(-l / 2 - .01, foot, l / 2 + .01, top), holes, .45, s)
        whole = shapely.union_all(holes) if holes else Polygon()
        if l > 1.2:
            for k, y in enumerate(np.arange(foot + .4, top - .3, .55)):                                # the marks of the boards
                if k % 3 != 1:
                    m.relief(W, box(-l / 2, y, l / 2, y + .5).difference(whole.buffer(.3)), 0, .03 + .025 * (k % 2), s)
        m.block(W, -l / 2, l / 2, top - .12, top + .35, -.35, .06, s)
    CP.shell(m, [(room, 9.0, None, side), (apse, 11.4, None, side)], .1)
    LV.flat(m, room, 9.0, LEAD)
    c = np.array([-21.0, 0, 11.9])                                                                     # glass between the box and the half round, which is higher
    LV.flat(m, apse, 11.4, LEAD)
    m.block(Frame((-20.9, 0, 0), (1, 0, 0)), -6.2, 6.2, 9.3, 11.2, 0, .06, GLASS)
    # The cage for the bells, and the cross on it.
    B = box(-3.4, -2.2, -.9, 2.2)
    for p, q in zip(np.array(B.exterior.coords)[:-1], np.array(B.exterior.coords)[1:]):
        W, l = between(np.append(q, 0), np.append(p, 0))
        if W.n @ (np.append((p + q) / 2, 0) - [-2.15, 0, 0]) < 0:
            W, l = between(np.append(p, 0), np.append(q, 0))
        n = max(int(l / .5), 2)
        cells = shapely.union_all([box(-l / 2 + (i + .5) * l / n - .15, 9.75 + j * .48, -l / 2 + (i + .5) * l / n + .15, 10.07 + j * .48) for i in range(n) for j in range(4)])
        m.relief(W, box(-l / 2, 9.0, l / 2, 11.8).difference(cells), -.14, 0, s, back=True)
    LV.flat(m, B, 11.8, s)
    m.block(Frame((-2.1, 0, 0), (1, 0, 0)), -.05, .05, 11.8, 13.7, -.05, .05, IRON)
    m.block(Frame((-2.1, 0, 0), (1, 0, 0)), -1.2, 1.2, 12.9, 13.0, -.05, .05, IRON)
    for e in (-1, 1):
        m.block(Frame((-2.1, 0, 0), (1, 0, 0)), e * 1.2 - .05, e * 1.2 + .05, 12.75, 13.15, -.05, .05, IRON)
    for i in range(8):
        m.block(F, -7.2, 7.2, -2.4, -.02 - i * .165, 2.2 + i * .36, 2.2 + (i + 1) * .36, s)
    m.block(F, -7.2, 7.2, -2.4, 0, -.3, 2.2, s)
    for x in (2.6,):
        for y in (.55, .95):
            m.relief(Frame(F.at([x, 0], 0), (0, 1, 0)), LineString([(0, y), (-2.2, y), (-5.0, y - 1.3)]).buffer(.025, cap_style="flat"), -.03, .03, GREEN, back=True)
    return shapely.union_all([room, apse])


# --- Notre-Dame-des-Foyers, Rue de Tanger ------------------------------------------------------------------------------------------------------------------------------

def foyers(m, plans):
    """1964 to 1966: a fan of white walls that overlap like scales, with a ladder of small panes in every gap."""
    s, whole = TRAVERTINE, solid(plans)
    low = whole.intersection(box(-60, -60, -26.8, 60))
    hall = whole.difference(low.buffer(.05))

    def side(p, q, under, top, n):
        W, l = between(p, q)
        foot, c, holes = CP.FOOT if under is None else under, (p + q) / 2, []
        if top > 10 and .8 < l < 2.4 and under is None:
            q_ = box(-l / 2 + .1, 1.2, l / 2 - .1, top - .5)
            m.relief(W, q_, -.25, -.23, GLASS, sides=False)
            for y in np.arange(1.2, top - .4, .92):
                m.block(W, -l / 2 + .1, l / 2 - .1, y - .05, y + .05, -.25, -.1, SMOKE)
            wall(m, W, 0, box(-l / 2, foot, l / 2, top), [q_], .25, s)
            return
        wall(m, W, 0, box(-l / 2 - .01, foot, l / 2 + .01, top + (.6 if top > 10 else .3)), [], .3, s)
        m.block(W, -l / 2, l / 2, top, top + (.6 if top > 10 else .3), -.35, -.3, s)
        if top > 10 and l > 3:
            for y in np.arange(2.0, top, 2.0):                                                         # joints between the panels
                m.block(W, -l / 2, l / 2, y - .012, y + .012, 0, .008, CONCRETE)
            for x in np.arange(-l / 2 + 1.4, l / 2, 1.4):
                m.block(W, x - .012, x + .012, foot, top, 0, .008, CONCRETE)
        if top < 10:
            for x in np.arange(-l / 2 + 1.6, l / 2 - 1, 2.6):
                square(m, W, x, 1.6, 1.4, 1.5, 1, 1, s, trim=0, sill=False, z=.02, deep=.02)
    CP.shell(m, [(hall, 12.2, None, side), (low, 6.8, None, side)], .1)
    LV.flat(m, hall, 12.2, LEAD)
    LV.flat(m, low, 6.8, LEAD)
    F = Frame((-2.2, -.70, 0), (math.sin(math.radians(3)), -math.cos(math.radians(3)), 0))               # on the last scale: the cross, the name, and the gate beside it
    G_ = Frame((-6.7, -2.05, 0), F.n)
    m.block(G_, -.09, .09, 4.6, 9.0, .1, .22, SMOKE)
    m.block(G_, -1.35, 1.35, 7.4, 7.58, .1, .22, SMOKE)
    for i, t in enumerate(("PAROISSE", "NOTRE DAME", "DES FOYERS")):
        FR.letters(m, G_, t, 0, 3.75 - .4 * i, .24, .02, .06, .1, DARK, gap=.4, wide=.85)
    m.block(F, -1.6, 2.0, 3.3, 3.75, .05, 1.0, SCARLET)
    m.block(F, -1.7, -1.3, -1, 3.75, .05, .5, s)
    for x in np.arange(-1.2, 2.0, .22):
        m.block(F, x - .015, x + .015, 0, 3.3, .3, .34, IRON)
    m.block(F, -1.3, 2.0, 0, 3.3, .05, .1, SCARLET)
    ring = np.array([[-23.0, -8.2], [-18.0, -8.0], [-9.0, -5.6], [-4.4, -3.6]])
    PD.fence(m, ring, 1.2, .16, IRON, .7)
    for a, b in zip(ring[:-1], ring[1:]):
        W, l = between(np.append(a, 0), np.append(b, 0))
        m.block(W, -l / 2, l / 2, -1.2, .7, -.12, .12, CONCRETE)
    return whole


# --- Notre-Dame-du-Bon-Conseil, Rue de Clignancourt --------------------------------------------------------------------------------------------------------------------------

def bon_conseil(m, F, w, walls, ridge, st, finish):
    """1890s, behind the house of the parish: rubble between dressed stones, and a tall gable over the door."""
    s, b = STONE, finish
    door = FR_door(m, F.moved(0, 0, .5), 0, 1.6, .3, 3.3, s, DARK, trim=0)
    side = [FR_door(m, F, e * 3.05, .95, .4, 3.0, s, CLAY, trim=.3) for e in (-1, 1)]
    lights = []
    for x, h in ((-1.6, 5.2), (0, 6.4), (1.6, 5.2)):
        q = pointed(1.0, h * .8, h, x, 9.2, 6)
        lights.append(q)
        m.relief(F, q, -.4, -.38, GLASS, sides=False)
        m.relief(F, q.buffer(.2, join_style="mitre").difference(q), 0, .12, s)
    slab(m, F, Polygon([(-w, CP.FOOT), (w, CP.FOOT), (w, walls), (0, ridge + .3), (-w, walls)]), side + lights, .4, b, body=1.0)
    porch = Polygon([(-1.95, CP.FOOT), (1.95, CP.FOOT), (1.95, 5.6), (0, 8.9), (-1.95, 5.6)])
    slab(m, F.moved(0, 0, .5), porch, [door], .4, s, body=.6)
    field = pointed(1.7, .7, 1.6, 0, 4.2, 6)
    m.relief(F.moved(0, 0, .5), field.buffer(.14, join_style="mitre").difference(field), 0, .08, s)
    for y, t in ((5.05, "NOTRE DAME"), (4.78, "DU"), (4.48, "BON CONSEIL")):
        FR.letters(m, F, t, 0, y, .19, .52, .03, .1, DARK, gap=.35, wide=.72)
    for e in (-1, 1):
        coping(m, F.moved(0, 0, .5), (e * 2.4, 5.5), (0, 8.8), 0, .9, .35, s, high=.36)
        m.block(F, *sorted((e * 1.5, e * 2.35)), 4.9, 5.7, 0, .95, s)
        coping(m, F, (e * (w + .3), walls - .2), (0, ridge + .3), 0, 1.0, .25, s, high=.42)
        quoins(m, F, e * w, 0, walls, -e, s)
        quoins(m, F, e * 1.95, 5.5, 8.8, e, s)
    cross_of_stone(m, F, 0, ridge + .8, 2.0, 0, s)


# --- Notre-Dame-de-l'Assomption-des-Buttes-Chaumont, Rue de Meaux ---------------------------------------------------------------------------------------------------------------

def buttes(m, plans):
    """1955 to 1957: a shallow shell of concrete over an oval room, windows of cast stone, and a cage of thin columns for the bells."""
    s, whole, foot = CONCRETE, solid(plans), CP.FOOT
    u, v, r = -3.9, -16.9, 3.6

    def side(p, q, under, top, n):
        W, l = between(p, q)
        c, hole = (p + q) / 2, []
        if l > 1.6 and n[0] > -.3:
            hole = [claustra(m, W, 0, 1.0, l - .5, 1.9, 0, s, .5)]
        wall(m, W, 0, box(-l / 2 - .02, foot, l / 2 + .02, top), hole, .3, s)
        m.block(W, -l / 2 - .1, l / 2 + .1, top - .35, top + .1, -.3, .35, s)
    CP.shell(m, [(whole, 3.7, None, side)], .1)
    LV.flat(m, whole, 3.7, LEAD)
    n, k = 28, 6                                                                                       # the shell
    c, ax = np.array([-12.0, .3]), np.array([10.2, 11.5])
    t = np.linspace(0, 2 * math.pi, n + 1)
    ring = lambda f: np.column_stack([c[0] + ax[0] * f * np.cos(t), c[1] + ax[1] * f * np.sin(t), 4.3 + 2.4 * math.sqrt(max(1 - f * f, 0)) * np.ones(n + 1)])
    fs = [1.0, .92, .78, .55, .28, 0.02]
    for a, b in zip(fs[:-1], fs[1:]):
        p, q = ring(a), ring(b)
        for i in range(n):
            plane(m, [p[i], p[i + 1], q[i + 1], q[i]], WHITE)
    for a, b in zip(ring(1.0)[:-1], ring(1.0)[1:]):
        W, l = between(a * [1, 1, 0], b * [1, 1, 0])
        m.block(W, -l / 2 - .02, l / 2 + .02, 3.6, 4.2, -.2, .02, GLASS)
        m.block(W, -l / 2 - .04, l / 2 + .04, 4.15, 4.4, -.4, .25, s)
    for q in np.linspace(-.6, .6, 5):                                                                  # ribs across it
        y = np.linspace(-1, 1, 15) * math.sqrt(1 - q * q)
        pts = np.column_stack([c[0] + ax[0] * q * np.ones(15), c[1] + ax[1] * y, 4.36 + 2.4 * np.sqrt(np.maximum(1 - q * q - y * y, 0))])
        for a, b in zip(pts[:-1], pts[1:]):
            d = np.array([.16, 0, 0])
            m.quads([[a - d, a + d, b + d, b - d]], [UP], s)
    m.lathe((u, v, 0), [(r, foot), (r, 3.9), (r + .45, 4.0), (r + .45, 4.4), (0, 4.45)], 24, s)
    for i in range(12):
        a = 2 * math.pi * i / 12
        d = np.array([math.cos(a), math.sin(a), 0])
        m.block(Frame(np.array([u, v, 0]) + d * (r - .02), d), -.28, .28, 1.0, 3.3, 0, .05, GLASS)
    m.lathe((u, v, 0), [(2.2, 4.4), (2.2, 5.5), (2.5, 5.6), (2.5, 5.8), (0, 5.85)], 20, s)
    for i in range(10):
        a = 2 * math.pi * i / 10
        d = np.array([math.cos(a), math.sin(a), 0])
        m.block(Frame(np.array([u, v, 0]) + d * 2.18, d), -.4, .4, 4.6, 5.3, 0, .05, GLASS)
        p, q = np.array([u, v, 5.8]) + d * 1.75, np.array([u, v, 14.0]) + d * 1.32
        e = np.array([-d[1], d[0], 0]) * .13
        for f, g in ((d * .13, d), (-d * .13, -d)):
            m.quads([[p - e + f, p + e + f, q + e + f, q - e + f] if g is d or (g @ d) > 0 else [p + e + f, p - e + f, q - e + f, q + e + f]], [g], s)
        for f in (-1, 1):
            m.quads([[p + e * f + d * .13 * f, p + e * f - d * .13 * f, q + e * f - d * .13 * f, q + e * f + d * .13 * f]], [e * f / .13], s)
    for y, r_ in ((11.4, 1.6), (14.0, 1.75)):
        m.lathe((u, v, 0), [(r_ - .55, y), (r_, y), (r_, y + .3), (r_ - .55, y + .3), (r_ - .55, y)], 20, s)
    m.lathe((u, v, 0), [(1.75, 14.3), (.5, 14.9), (.12, 15.6), (0, 15.6)], 16, s)
    PD.ellipsoid(m, (u, v, 16.0), (.45, .45, .45), IRON, 8)
    m.lathe((u, v, 0), [(.07, 16.3), (.07, 20.0)], 6, IRON)
    m.block(Frame((u, v, 0), (1, 0, 0)), -.95, .95, 18.4, 18.58, -.07, .07, IRON)
    m.block(Frame((0.0, 0.0, 0), (1, 0, 0)), -1.6, 1.6, 0, 2.7, -.2, .12, WOOD)
    return whole


# --- Chapels of hospitals and convents -------------------------------------------------------------------------------------------------------------------------------------------

def tenon(m, F, w, walls, ridge, st, finish):
    """The chapel of the hospital, 1878: a bell tower with two storeys of arches before a gable with sweeping shoulders."""
    s, r = STONE, 2.75
    curve = [(r + (w - r) * k, walls + .2 + (ridge - 1.0 - walls) * (1 - k) ** 2.2) for k in np.linspace(0, 1, 8)]
    slab(m, F, Polygon([(-w, CP.FOOT), (w, CP.FOOT), *curve[::-1], *[(-x, y) for x, y in curve]]), [], .4, s, body=1.0)
    for e in (-1, 1):
        for a, b in zip(curve[:-1], curve[1:]):
            coping(m, F, (e * b[0], b[1]), (e * a[0], a[1]), 0, 1.0, .25, s, high=.3)
        m.block(F, *sorted((e * (w - .9), e * w)), CP.FOOT, walls + .9, -.4, .3, s)
    u, v = F.o[0] + .9, F.o[1]
    T = Frame((u + r, v, 0), (1, 0, 0))
    door = lunette(m, T.moved(0, 0, .5), 0, 2.4, 0, 3.0, 0, s, luck=2)
    m.relief(T.moved(0, 0, .5), Polygon([(-2.3, CP.FOOT), (2.3, CP.FOOT), (2.3, 5.0), (0, 6.6), (-2.3, 5.0)]).difference(door), -.5, 0, s)
    for e in (-1, 1):
        coping(m, T.moved(0, 0, .5), (e * 2.6, 4.8), (0, 6.6), 0, .5, .2, s, high=.3)
    trio = [round_top(.62, 4.0 if x == 0 else 3.2, x, 8.2, 5) for x in (-.95, 0, .95)]
    for q in trio:
        m.relief(T, q, -.4, -.36, GLASS, sides=False)
        m.relief(T, q.buffer(.14).difference(q).intersection(box(-9, 10, 9, 99)), 0, .1, s)
    station_clock(m, 0, 15.2, .12, .95, T)
    belfry(m, u, v, r, CP.FOOT, 22.0, (2, 1.15, 3.6, 17.3), s, {0: trio}, louvre=SLATE, corner=.5)
    belfry(m, u, v, r - .35, 22.0, 26.4, (3, .8, 2.7, 22.9), s, louvre=SLATE, corner=0)
    slate_spire(m, u, v, r - .35, 26.4, 34.4, SLATE, .5)
    for e in (-1, 1):
        for y in (13.0,):
            m.ledge(T, -r, r, y, .3, 0, .22, s)


def sacrement(m, F, w, walls, ridge, st, finish):
    """Rue Cortambert, about 1890, in the style of the 13th century: one great window under a rose, and the door in a small porch at the side."""
    s = finish
    q = bay(m, F, 4.6, 7.0, 9.8, 0, 4.4, 3, 0, .7, "ringed", s, .35, bar=.16)
    eye = rose_window(m, F, 0, 18.6, 1.35, s, 8)
    crypt = pointed(1.0, 1.6, 2.4, 0, -.2, 5)
    m.relief(F, crypt, -.5, -.46, CLAY, sides=False)
    slab(m, F, Polygon([(-w, CP.FOOT), (w, CP.FOOT), (w, walls), (0, ridge + .4), (-w, walls)]), [q, eye, crypt], .7, s, body=1.0)
    for e in (-1, 1):
        coping(m, F, (e * (w + .3), walls - .2), (0, ridge + .4), 0, 1.0, .3, s, 1.4, high=.45)
        pier(m, F, e * (w - .4), .6, CP.FOOT, walls - 1.0, 1.3, s, stages=3)
        m.pinnacle(F.at([e * (w - .4), walls - .6], .1), 1.1, 3.6, s)
    m.ledge(F, -w, w, 3.6, .4, 0, .3, s)
    cross_of_stone(m, F, 0, ridge + .9, 2.2, 0, s)
    for e, half in ((-1, 2.6), (1, 1.9)):                                                              # the ends of the aisles
        x, a = e * (w + half), Frame(F.at([e * (w + half), 0], 0), F.n)
        h = [pointed(.9, 3.0, 4.0, 0, 5.4 if e < 0 else 4.0, 5)]
        m.relief(a, h[0], -.4, -.38, GLASS, sides=False)
        if e < 0:
            P = a.moved(0, 0, .9)
            d = gate(m, P, 0, 2.4, 2.9, 4.4, 2, 3, lintel=2.6, step=.3, narrow=.24, field=None, finish=s)
            m.relief(P, Polygon([(-1.6, CP.FOOT), (1.6, CP.FOOT), (1.6, 4.9), (0, 8.0), (-1.6, 4.9)]).difference(d), -.9, 0, s)
            for k in (-1, 1):
                coping(m, P, (k * 1.8, 4.8), (0, 7.9), 0, .9, .15, s, .6, high=.26)
                m.pinnacle(P.at([k * 1.55, 4.6], .1), .6, 2.6, s)
            cross_of_stone(m, P, 0, 8.3, 1.1, 0, s)
            h = []
        slab(m, a, Polygon([(-half, CP.FOOT), (half, CP.FOOT), (half, 8.8 if e > 0 else 10.8), (-half, 10.8 if e > 0 else 8.8)]), h, .4, s, body=.8)


def croix_armen(m):
    """The chapel of the Capuchins in the Marais, 1624, for the Armenians since 1970: a porch of 1880s stone before a wall of white brick with patterns."""
    lantern(m, -37.0, 2.6, .95, 19.6, 24.4)
    s, F, w, walls = STONE, Frame((-2.9, .7, 0), (1, 0, 0)), 4.75, 15.4
    glass = square(m, F, 0, 7.6, 2.4, 3.6, 3, 4, s, 0, .3, .3)
    holes = [glass]
    face = Polygon([(-w, CP.FOOT), (w, CP.FOOT), (w, walls), (-w, walls)])
    slab(m, F, face, holes, .4, FR.CREAM, body=1.5)
    for y in np.arange(6.2, 14.5, .42):                                                                # the pattern of the bricks
        for x in np.arange(-w + .3 + (.3 if int(y / .42) % 2 else 0), w - .2, .6):
            if not glass.buffer(.35).intersects(box(x - .13, y, x + .13, y + .2)):
                m.block(F, x - .13, x + .13, y, y + .18, 0, .012, CONCRETE)
    for i in range(9):
        x = -w + .5 + i * (2 * w - 1.0) / 8
        m.relief(F, Polygon([(x - .3, 6.55), (x, 6.2), (x + .3, 6.55), (x, 6.9)]), 0, .03, AZURE if i % 2 else CONCRETE)
    P = F.moved(0, 0, 2.9)
    door = round_top(2.0, 4.3, 0, 0, 8)
    m.relief(P, door, -.8, -.75, GREEN, sides=False)
    m.block(P, -.03, .03, 0, 4.2, -.75, -.7, DARK)
    slab(m, P, Polygon([(-2.9, CP.FOOT), (2.9, CP.FOOT), (2.9, 5.0), (0, 6.8), (-2.9, 5.0)]), [door], .8, s, body=2.9)
    m.relief(P, arch_ring(2.0, 4.3, 0, 0, .42, .06), 0, .16, s)
    m.buds(P.at([0, 4.75], .2), (.26, .16, .34), s)
    for e in (-1, 1):
        Q.pilaster(m, P, e * 2.4, .0, 4.6, .34, .2, s, "ionic")
        hood_ = Polygon([(e * 3.2, 4.9), (0, 6.75), (0, 7.1), (e * 3.2, 5.25)]).buffer(0)
        m.relief(P, hood_, -2.9, .4, s, back=True)
        m.relief(P, disc(e * 1.55, 5.0, .34, 5).difference(disc(e * 1.55, 5.0, .22, 5)), 0, .1, s)
    m.ledge(P, -3.0, 3.0, 4.6, .3, 0, .3, s)
    LV.flat(m, box(F.o[0], F.o[1] - 2.9, F.o[0] + 2.9, F.o[1] + 2.9), 5.1, LEAD)
    m.relief(P, disc(0, 5.75, .42, 6), 0, .1, s)


def lantern(m, u, v, r, foot, tip, finish=SLATE):
    """A small open turret for a bell on the ridge."""
    m.lathe((u, v, 0), [(r * 1.4, foot - 1.6), (r, foot - .2), (r, foot + .3), (0, foot + .32)], 8, finish, True, math.pi / 8)
    top = foot + (tip - foot) * .52
    for k in range(8):
        a = (k + .5) * math.pi / 4
        d = np.array([math.cos(a), math.sin(a), 0])
        m.block(Frame(np.array([u, v, 0]) + d * r * .86, d), -.1, .1, foot, top, -.1, .1, finish)
    m.lathe((u, v, 0), [(r * 1.15, top), (r * 1.15, top + .2), (r * .95, top + (tip - top) * .3), (r * .5, top + (tip - top) * .55), (.08, tip)], 8, finish, True, math.pi / 8)
    cross_on(m, u, v, tip - .1, 1.6)


# --- Saint-Vladimir-le-Grand, the Ukrainian cathedral, Rue des Saints-Pères ---------------------------------------------------------------------------------------------------------

def vladimir(m, plans):
    """The chapel of the Charité hospital, 1620s, with the porch that Antoine set before it in 1784: a deep arch between two pairs of Doric columns."""
    s, whole, foot = STONE, solid(plans), CP.FOOT
    nave, wing, far = box(-41.0, -7.0, -2.6, 3.2), box(-32.0, 2.0, -19.0, 13.8), whole.intersection(box(-50, -20, -34, 20))
    low = whole.intersection(shapely.union_all([box(-6.6, -13, 1, -7.0), box(-6.3, 2.4, 1, 8)]))

    def side(p, q, under, top, n):
        W, l = between(p, q)
        c, holes = (p + q) / 2, []
        if c[0] > -3.2 and n[0] > .9:
            wall(m, W, 0, box(-l / 2, foot if under is None else under, l / 2, top), [], .4, s)
            return
        if l > 3.4 and top > 11:
            k = max(int(l / 3.7), 1)
            for i in range(k):
                x = (i - (k - 1) / 2) * l / k
                if under is None:
                    holes.append(square(m, W, x, 1.2, 1.3, 2.6, 2, 3, s, trim=.14))
                a = round_top(1.25, 2.7, x, max(6.2, (under or 0) + .8), 5)
                if a.bounds[3] < top - .8:
                    holes.append(a)
                    m.relief(W, a, -.35, -.33, GLASS, sides=False)
                    m.relief(W, a.buffer(.16).difference(a), 0, .08, s)
                    m.block(W, x - .03, x + .03, a.bounds[1], a.bounds[3], -.33, -.27, WHITE)
                    for y in (a.bounds[1] + .9, a.bounds[1] + 1.8):
                        m.block(W, x - .6, x + .6, y - .025, y + .025, -.33, -.27, WHITE)
        elif l > 4:
            m.relief(W, box(-l / 2 + 1.3, 2.4, l / 2 - 1.3, 7.2).difference(box(-l / 2 + 1.5, 2.6, l / 2 - 1.5, 7.0)), 0, .08, s)
        wall(m, W, 0, box(-l / 2 - .02, foot if under is None else under, l / 2 + .02, top), holes, .35, s)
        m.ledge(W, -l / 2, l / 2, top - .45, .45, 0, .35, s)
    CP.shell(m, [(nave.union(far.buffer(.01)), 12.6, None, side), (wing, 12.2, None, side), (low, 9.6, None, side)], .1)
    LV.flat(m, low, 9.6, LEAD)
    CP.tent(m, (-20, -1.9), (-2.6, -1.9), 5.3, 12.65, 19.0, SLATE)
    CP.tent(m, (-20, -1.9), (-42.0, -1.9), 5.3, 12.65, 18.4, SLATE, 5.0)
    LV.flat(m, far.difference(nave), 12.6, LEAD)
    CP.tent(m, (-25.5, 1.0), (-25.5, 13.9), 6.6, 12.25, 17.4, SLATE, 6.0)
    for x in np.arange(-18.0, -4, 3.4):                                                               # dormers with round heads
        roundel(m, Frame((x, 2.4, 0), (0, 1, 0)), 0, 13.0, s)
        roundel(m, Frame((x, -6.2, 0), (0, -1, 0)), 0, 13.0, s)
    # The porch.
    F = Frame((-.2, -2.6, 0), (1, 0, 0))
    B = F.moved(0, 0, -2.4)
    door = square(m, B, 0, .8, 2.3, 4.6, 2, 3, s, glass=WOOD, bar=DARK, sill=False)
    wall(m, B, 0, box(-3.0, foot, 3.0, 14.0), [door], .4, s)
    disc_ = disc(0, 10.9, .8, 7)
    m.relief(B, disc_.difference(disc(0, 10.9, .6, 7)), 0, .1, s)
    arch = round_top(4.9, 12.7, 0, .6, 12)
    trio = [round_top(.95, 2.5, x, 14.7, 6) for x in (-1.75, 0, 1.75)]
    for q in trio:
        m.relief(F, q, -.6, -.55, DARK, sides=False)
        x = q.centroid.x
        m.relief(F, q.buffer(.2).difference(q).intersection(box(-9, 16.4, 9, 30)), 0, .22, s)
        for e in (-1, 1):
            Q.pilaster(m, F, x + e * .66, 14.7, 16.6, .13, .1, s, "doric", .2)
    m.relief(F, box(-4.6, 9.4, 4.6, 19.0).difference(shapely.union_all([arch, *trio])), -.8, 0, s, back=True)
    m.relief(F, arch.intersection(box(-9, 9.3, 9, 30)).buffer(.42).difference(arch).intersection(box(-9, 10.5, 9, 30)), 0, .22, s)
    t = np.linspace(0, math.pi, 13)                                                                   # the barrel of the arch
    for a, b in zip(t[:-1], t[1:]):
        p = [np.array([2.45 * math.cos(k), 10.85 + 2.45 * math.sin(k)]) for k in (a, b)]
        q = np.array([F.at(p[0], 0), F.at(p[0], -2.4), F.at(p[1], -2.4), F.at(p[1], 0)])
        n = -(math.cos((a + b) / 2) * F.r + math.sin((a + b) / 2) * UP)
        m.quads([q if np.cross(q[1] - q[0], q[2] - q[0]) @ n > 0 else q[::-1]], [n], s)
    Q.beamed(m, F, -4.7, 4.7, 17.6, 18.6, 0, .55, s)
    m.relief(F, Polygon([(-4.7, 18.6), (4.7, 18.6), (0, 20.7)]), -4.0, -.1, s, back=True)
    for e in (-1, 1):
        S = Frame((-2.2, -2.6 + e * 4.6, 0), (0, e, 0))
        wall(m, S, 0, box(-2.0, 9.4, 2.0, 18.8), [], .3, s)
        m.ledge(S, -2.0, 2.0, 18.0, .6, 0, .5, s)
        coping(m, F, (e * 5.3, 18.5), (0, 20.75), 0, 4.0, .55, s, high=.4)
        CP.beam_on(m, F, *sorted((e * 2.0, e * 5.0)), 8.0, 9.5, .9, s, z_back=-2.3)
        for x in (2.75, 4.2):
            m.block(F, e * x - .72, e * x + .72, foot, .9, -.9, 1.0, s)
            pillar(m, F.at([e * x, .9], .1), .52, 7.1, s, "doric", False)
        m.block(F, *sorted((e * 2.1, e * 4.9)), foot, 8.2, -2.4, -1.0, s)
    PD.fence(m, [F.at([-2.0, 0], .3)[:2], F.at([2.0, 0], .3)[:2]], 1.9, .16, IRON, .55)
    stairs_(m, F, 2.0, .6, .6, 3, s, .0)
    return whole


def roundel(m, F, x, y, finish=STONE, cover=SLATE):
    """A dormer with a round head."""
    q = round_top(.9, 1.35, x, y + .3, 6)
    m.relief(F, q, -.2, -.16, GLASS, sides=False)
    m.relief(F, round_top(1.3, 1.65, x, y + .2, 6).difference(q), -.25, 0, WHITE)
    m.relief(F, round_top(1.6, 1.85, x, y + .15, 6).difference(round_top(1.3, 1.65, x, y + .2, 6)), -2.2, .1, cover)


# --- Saint-Serge, the Russian church on its hill in Rue de Crimée -------------------------------------------------------------------------------------------------------------------------

def serge(m, F, w, walls, ridge, st, finish):
    """A German Protestant church of 1861, for the Russians since 1924, who built Stelletsky's porch of painted wood before it."""
    s = finish
    eye = rose_window(m, F, 0, 9.0, .8, STONE, 6)
    slab(m, F, Polygon([(-w, CP.FOOT), (w, CP.FOOT), (w, walls), (0, ridge + .2), (-w, walls)]), [eye], .35, s, body=.6)
    P, red, dark = F.moved(0, 0, 3.2), CLAY, GREEN
    FR.gable_roof(m, F.at([0, 0], -.1)[:2], F.at([0, 0], 3.6)[:2], 2.9, 6.0, 8.0, LEAD, .3)
    m.relief(P, Polygon([(-2.7, 5.4), (2.7, 5.4), (2.7, 5.9), (0, 7.8), (-2.7, 5.9)]), -.12, 0, dark, back=True)
    for x in np.arange(-2.2, 2.3, .55):
        m.relief(P, Polygon([(x - .16, 5.6), (x + .16, 5.6), (x + .16, 7.4 - abs(x) * .7), (x - .16, 7.4 - abs(x) * .7)]).intersection(Polygon([(-2.6, 5.5), (2.6, 5.5), (0, 7.5)])), 0, .05, red)
    for x in (-2.6, -1.2, 1.2, 2.6):
        m.lathe(P.at([x, 0], -.15), [(.17, -2.0), (.17, 3.2), (.26, 3.4), (.13, 3.7), (.2, 4.4), (.13, 4.9), (.24, 5.4)], 6, dark)
    for e in (-1, 1):                                                                                  # stairs up on both sides, behind lattices of red boards
        S = P.moved(e * 4.1, 0, -.4)
        for i in range(12):
            x = e * (2.7 + i * .3)
            m.block(P, *sorted((x, x + e * .3)), CP.FOOT, 2.0 - i * .19, -3.0, -.3, STONE)
        m.relief(P, Polygon([(e * 2.7, 1.2), (e * 6.4, -.6), (e * 6.4, 2.2), (e * 2.7, 4.0)]).buffer(0).difference(shapely.union_all([Polygon([(x, y - .1), (x + .1, y), (x, y + .1), (x - .1, y)]) for x in np.arange(-6.2, 6.3, .36) for y in np.arange(-.4, 4, .36)])), -.34, -.28, red, back=True)
        a = [(e * 2.6, 5.9), (e * 6.6, 3.9)]
        m.relief(P, LineString(a).buffer(.09, cap_style="flat"), -3.2, .2, LEAD, back=True)
        for x in (4.0, 5.3, 6.4):
            m.block(P, e * x - .08, e * x + .08, -2.0, 5.9 - (x - 2.6) * .5, -.3, -.14, dark)
    m.block(P, -2.7, 2.7, 1.7, 2.0, -3.2, 0, dark)
    m.relief(P, box(-2.6, 2.0, 2.6, 3.0).difference(shapely.union_all([disc(x, 2.5, .16, 3) for x in np.arange(-2.2, 2.3, .55)])), -.2, -.12, red, back=True)
    m.block(P, -2.7, 2.7, CP.FOOT, 1.7, -3.1, -.25, STONE)
    d = FR_door(m, F.moved(0, 0, .06), 0, 2.0, 2.0, 2.9, dark, red, trim=.25, deep=.02)


def serge_tower(m):
    """The turret of red boards on the ridge, and the small white belfry with its onions beside the choir."""
    u, r = -6.0, .95
    for d in SIDES:
        F = Frame((u + d[0] * r, d[1] * r, 0), (*d, 0))
        m.relief(F, box(-r, 10.4, r, 14.2), -.2, -.05, CLAY)
        for i in range(7):
            m.strip(F, -r + .1, r - .1, [(-.02, 12.0 + i * .28 + .2), (.12, 12.0 + i * .28)], CLAY)
        for e in (-1, 1):
            m.block(F, e * r - .1, e * r + .1, 10.4, 14.2, -.1, .1, CLAY)
    pyramid(m, u, 0, r, 14.2, 16.0, LEAD, .35)
    u, v, r = -17.6, 5.6, 1.7
    for d in SIDES:
        F = Frame((u + d[0] * r, v + d[1] * r, 0), (*d, 0))
        q = [round_top(1.0, 1.9, e * .72, 9.2, 5) for e in (-1, 1)]
        for a in q:
            m.relief(F, a, -.5, -.46, DARK, sides=False)
        wall(m, F, 0, box(-r, CP.FOOT, r, 11.8), q, .4, WHITE)
        m.ledge(F, -r, r, 8.6, .25, 0, .18, WHITE)
        m.ledge(F, -r, r, 11.6, .25, 0, .25, WHITE)
    LV.flat(m, box(u - r, v - r, u + r, v + r), 11.8, LEAD)
    pyramid(m, u - .6, v, .8, 11.8, 16.4, SLATE, .1, 8)
    m.lathe((u + .9, v, 0), [(.4, 11.8), (.4, 12.8), (.62, 13.3), (.6, 13.8), (.3, 14.4), (.05, 15.2)], 12, AZURE)
    cross_on(m, u + .9, v, 15.1, 1.4)


# --- Les Trois-Saints-Docteurs, Rue Pétel -----------------------------------------------------------------------------------------------------------------------------------------------

def docteurs(m, plans):
    """The cathedral of the Russian patriarchate, no more than a low wall of split stone between blocks of flats (rebuilt in 1957)."""
    whole = solid(plans)
    slot = box(-1.4, 3.7, 1, 6.5)

    def side(p, q, under, top, n):
        W, l = between(p, q)
        holes, c = [], (p + q) / 2
        if n[0] > .9 and l > 5:
            for i in range(5):
                x = -5.7 + i * 1.95
                holes.append(square(m, W, x - c[1], 1.9, .75, 1.6, 1, 1, WHITE, trim=.13, sill=False))
        wall(m, W, 0, box(-l / 2 - .02, CP.FOOT, l / 2 + .02, top), holes, .3, STONE)
        if n[0] > .5 and l > 5:
            rough(m, W, box(-l / 2, -.2, l / 2, top - .05), holes, STONE, 4, (.18, .32), (.35, .9), (.02, .07))
        m.block(W, -l / 2, l / 2, top - .05, top + .18, -.4, .12, WHITE)
    CP.shell(m, [(whole.difference(slot), 4.4, None, side)], .05)
    LV.flat(m, whole, 4.4, LEAD)
    F = Frame((-1.4, 5.1, 0), (1, 0, 0))
    m.block(F, -1.2, 1.2, .6, 3.0, 0, .1, WOOD)
    m.block(F, -.02, .02, .6, 3.0, .1, .13, DARK)
    m.block(F, -1.35, 1.35, 3.0, 4.4, 0, 1.4, WHITE)
    for i in range(4):
        m.block(F, -1.3, 1.3, -.5, .6 - i * .15, .0 + i * .3, .35 + i * .3, STONE)
    G_ = Frame((0, 5.1, 0), (1, 0, 0))
    m.block(G_, -.03, .03, 3.35, 4.1, .1, .14, BROWN)
    for y, h in ((3.95, .12), (3.8, .24)):
        m.block(G_, -h, h, y, y + .05, .1, .14, BROWN)
    m.relief(G_, Polygon([(-.13, 3.6), (.13, 3.48), (.13, 3.43), (-.13, 3.55)]), .1, .14, BROWN)
    return whole


# --- The abbey of Sainte-Marie, Rue de la Source ----------------------------------------------------------------------------------------------------------------------------------------------

def source(m, F, w, walls, ridge, st, finish):
    """The Benedictines of Auteuil, 1890s: walls of rough blocks, round arches."""
    s, b = STONE, ROCK
    door = lunette(m, F, -4.4, 1.7, 0, 2.6, 0, s)
    holes = [door]
    for y, h, n in ((5.2, 2.7, 3), (9.4, 3.2, 3)):
        for i in range(n):
            q = round_top(1.05, h, (i - (n - 1) / 2) * 3.9 + .4, y, 6)
            holes.append(q)
            m.relief(F, q, -.4, -.38, GLASS, sides=False)
            m.block(F, q.centroid.x - .04, q.centroid.x + .04, y, y + h, -.38, -.3, s)
            m.relief(F, arch_ring(1.05, h, q.centroid.x, y, .22), 0, .1, s)
            m.ledge(F, q.centroid.x - .75, q.centroid.x + .75, y - .22, .2, 0, .16, s)
    slab(m, F, Polygon([(-w, CP.FOOT), (w, CP.FOOT), (w, walls), (0, ridge + .2), (-w, walls)]), holes, .4, b, body=.8)
    rough(m, F, box(-w, -1, w, walls - .3), holes, b, 5)
    for y in (4.5, 8.8, 13.2):
        m.ledge(F, -w, w, y, .25, 0, .18, s)
    for e in (-1, 1):
        coping(m, F, (e * (w + .2), walls - .1), (0, ridge + .2), 0, .8, .2, s, high=.36)
    cross_of_stone(m, F, 0, ridge + .6, 1.6, 0, s)


# --- The chapel of the hospital Saint-Louis ----------------------------------------------------------------------------------------------------------------

def stlouis(m, F, w, walls, ridge, st, finish):
    """1607 to 1610, the first stone of the hospital: a gable to the street, so that the people outside could come in without meeting the sick. No photograph of the front was found."""
    s = STONE
    door = lunette(m, F, 0, 1.9, .2, 3.3, 0, s, luck=None, deep=.45)
    window = bay(m, F, 2.3, 3.0, 4.2, 0, 6.9, 2, 0, .45, "lights", s, .22, round_=True)
    slab(m, F, Polygon([(-w, CP.FOOT), (w, CP.FOOT), (w, walls), (0, ridge + .3), (-w, walls)]), [door, window], .45, s, body=1.0)
    for e in (-1, 1):
        church_pilaster(m, F, e * 1.75, .2, 4.5, .3, .24, s)
        pier(m, F, e * (w - .1), .6, CP.FOOT, walls - 1.0, 1.4, s, stages=2)
        coping(m, F, (e * (w + .25), walls - .2), (0, ridge + .3), 0, .8, .2, s, high=.34)
    m.block(F, -2.3, 2.3, 4.5, 4.95, -.1, .36, s)
    m.relief(F, Polygon([(-2.5, 4.95), (2.5, 4.95), (0, 6.2)]), -.1, .42, s, back=True)
    m.relief(F, disc(0, 13.0, .5, 5), 0, .05, DARK, sides=False)
    m.ledge(F, -w, w, 6.45, .22, 0, .16, s)
    cross_of_stone(m, F, 0, ridge + .6, 1.5, 0, s)


def church_pilaster(m, F, x, y0, y1, half, out, s):
    Q.pilaster(m, F, x, y0, y1, half, out, s, "doric", .5)


def stlouis_turret(m):
    Q.fleche(m, -14.6, -.1, 1.15, 17.2, 19.6, 23.6, LEAD, 8, 1.7)


# --- Sainte-Thérèse, the chapel of the orphans of Auteuil ------------------------------------------------------------------------------------------------------------------

def apprentis(m, F, w, walls, ridge, st, finish):
    """1927 to 1930, in the pale stone and the Gothic of 1280."""
    s = STONE
    stairs_(m, F, 2.2, .8, 1.6, 5, s)
    door = gate(m, F, 0, 3.6, 2.8, 5.2, 3, 61, y=.8, lintel=2.6, step=.3, finish=s)
    for e in (-1, 1):                                                                                  # a steep gable over it
        coping(m, F, (e * 2.5, 5.0), (0, 8.7), .1, .4, .34, s, high=.3)
    window = bay(m, F, 3.6, 3.4, 6.4, 0, 9.0, 4, 0, .5, "ringed", s, .25)
    slab(m, F, Polygon([(-w, CP.FOOT), (w, CP.FOOT), (w, walls), (0, ridge + .4), (-w, walls)]), [door, window], .5, s, body=1.0)
    m.relief(F, disc(0, 17.2, .55, 5), 0, .05, DARK, sides=False)
    m.ledge(F, -w, w, 8.75, .22, 0, .16, s)
    for e in (-1, 1):
        pier(m, F, e * (w - .55), 1.1, CP.FOOT, walls + .2, 1.5, s, tip=4.4, stages=3)
        coping(m, F, (e * (w + .25), walls - .2), (0, ridge + .4), 0, .9, .2, s, high=.36)
        W = Frame(F.at([e * (w + 1.0), 0], -.7), F.n)                                                 # the ends of the low rooms beside it
        q = pointed(.7, 1.7, 2.3, 0, 2.4, 5)
        m.relief(W, q, -.3, -.27, GLASS, sides=False)
        slab(m, W, box(-1.1, CP.FOOT, 1.1, 7.4), [q], .3, s, body=.6)
    cross_of_stone(m, F, 0, ridge + .8, 1.8, 0, s)


def apprentis_more(m):
    """Gables over the windows of the low rooms, and the spire with its shingles of copper."""
    s = STONE
    for F, sign in ((Frame((0, 7.0, 0), (0, 1, 0)), -1), (Frame((0, -7.0, 0), (0, -1, 0)), 1)):
        for i in range(5):
            x = sign * (-2.9 - i * 4.6)
            m.relief(F, Polygon([(x - 1.75, 7.0), (x + 1.75, 7.0), (x, 10.4)]), -.35, .02, s, back=True)
            for e in (-1, 1):
                coping(m, F, (x + e * 1.95, 6.9), (x, 10.5), 0, .35, .12, s, high=.24)
            m.relief(F, Q.head(.7, .35, .7, x, 7.7, 5), .02, .05, DARK, sides=False)
    Q.fleche(m, -29.7, 0, 1.3, 21.0, 25.0, 34.0, VERDIGRIS, 8, 2.1)


# --- Saint-Albert-le-Grand ----------------------------------------------------------------------------------------------------------------------------------

def irenee_gate(m, plans):
    """Saint-Irénée's door at No 96, Boulevard Auguste-Blanqui: a block of flats of 1972, piers of travertine with brown panels between them, and in its right bay the way through to the church, under a mosaic on gold."""
    import high_rises as HR
    whole = solid(plans)
    flats = dict(storey=2.72, pitch=3.8, y=.95, high=1.5, holes=((0, 2.85),), deep=.22, wall=TRAVERTINE, glass=SMOKE, sash=WHITE, bars=2, apron=(.9, BROWN), pier=(.9, .1, TRAVERTINE), shade=.35, ground=3.65, foot=("wall",), head=.6, edge=.05)
    back = {k: v for k, v in flats.items() if k not in ("pier", "apron")} | dict(wall=CONCRETE)

    def front(a, b, under, top, n):
        F, l = between(a, b)
        if n[0] < .9 or l < 8:
            return HR.grid(m, a, b, under, top, back if n[0] < -.9 else dict(back, least=99))
        HR.grid(m, a, b, 3.65, top, flats)
        at = [-l / 2 + (i + .5) * l / 3 for i in range(3)]
        holes = [box(x - 1.45, .05, x + 1.45, 2.95 if i == 2 else 3.3) for i, x in enumerate(at)]
        wall(m, F, 0, box(-l / 2 - .02, -2.6, l / 2 + .02, 3.67), holes, .8, TRAVERTINE)
        for i, x in enumerate(at):
            deep = -.78 if i == 2 else -.3
            high = 2.12 if i == 2 else 3.3
            m.relief(F, box(x - 1.45, .05, x + 1.45, high), deep - .04, deep, SMOKE, sides=False)
            for e in (-1.42, -.95, 0, .95, 1.42):
                m.block(F, x + e - .035, x + e + .035, .05, high, deep, deep + .07, CONCRETE)
            for y in (.09, 2.09 if i == 2 else 2.2, high - .04):
                m.block(F, x - 1.45, x + 1.45, y - .04, y + .04, deep, deep + .07, CONCRETE)
            if i < 2:
                continue
            m.relief(F, box(x - 1.45, high, x + 1.45, 2.95), deep - .02, deep + .02, MIMOSA, sides=False)        # the mosaic
            for e, wide, body, coat in ((-.95, .17, CLAY, WHITE), (-.52, .3, AZURE, AZURE), (0, .34, CLAY, AZURE), (.55, .32, GREEN, GREEN), (.98, .17, WHITE, OCHRE)):
                tall = .5 if wide < .2 else .74
                m.relief(F, Polygon([(x + e - wide, high + .03), (x + e + wide, high + .03), (x + e + wide * .55, high + tall * .7), (x + e - wide * .55, high + tall * .7)]), deep + .02, deep + .03, body, sides=False)
                m.relief(F, Polygon([(x + e - wide * .2, high + .03), (x + e + wide, high + .03), (x + e + wide * .55, high + tall * .7), (x + e, high + tall * .7)]), deep + .03, deep + .035, coat, sides=False)
                m.relief(F, Point(x + e, high + tall * .84).buffer(.09), deep + .03, deep + .04, BROWN, sides=False)
            m.relief(F, box(x + .1, high + .1, x + .38, high + .32), deep + .04, deep + .05, WHITE, sides=False)                # the open book
            m.block(F, x - 1.6, x + 1.6, -.02, .13, -.78, .05, TRAVERTINE)
            FR.letters(m, F, "96", x - 1.9, 2.0, .16, .03, .02, .03, CONCRETE)
    CP.shell(m, [(whole, 32.6, PA.FLAT, front)], .1)
    return whole


def albert_grand(m, plans):
    """1967: a low hall of dark brick below the street, its long side in slices with concrete between them, and a gate of concrete at the top of the stairs. In the game the court lies as high as the street, so the
    hall stands 1.4 m higher than it really does."""
    s, foot = BRICK, CP.FOOT
    hall, house = box(-29.0, -8.5, 0, 8.5), solid({k: p for k, p in plans.items()}).difference(box(-29.0, -30, 5, 30))

    def side(p, q, under, top, n):
        W, l = between(p, q)
        lo = foot if under is None else under
        if n[1] > .9 and l > 10:                                                                       # to the street
            count, holes = int(l / 1.35), []
            for i in range(count):
                x = -l / 2 + (i + .5) * l / count
                h = box(x - .28, lo, x + .28, top - .55)
                holes.append(h)
                m.relief(W, box(x - .28, max(lo, 0) + 3.4, x + .28, top - .55), -.25, -.12, CONCRETE, sides=False)
                m.relief(W, box(x - .28, lo, x + .28, max(lo, 0) + 3.4), -.4, -.37, DARK, sides=False)
            wall(m, W, 0, box(-l / 2 - .02, lo, l / 2 + .02, top), holes, .5, s)
            for i in range(count + 1):
                x = -l / 2 + i * l / count
                m.block(W, max(x - .4, -l / 2), min(x + .4, l / 2), lo, top + .06 + .22 * (i % 2), -.3, .24, s)
            return
        holes = []
        if n[0] > .9 and l > 12 and top < 8:                                                           # the front: door, canopy, mosaic, cross
            holes.append(box(-7.0, foot, -1.0, 5.3))
            m.relief(W, box(-7.0, 0, -1.0, 3.6), -.9, -.87, DARK, sides=False)
            for x in (-5.8, -4.6, -3.4, -2.2):
                m.block(W, x - .05, x + .05, 0, 2.7, -.87, -.78, WOOD)
            m.block(W, -7.0, -1.0, 2.6, 2.75, -.87, -.78, WOOD)
            m.block(W, -7.0, -1.0, 2.75, 3.6, -.87, -.5, CONCRETE)
            m.block(W, -7.0, -1.0, 3.6, 4.4, -.6, -.55, GLASS)
            for x in (-5.0, -3.0):
                m.block(W, x - .05, x + .05, 3.6, 4.4, -.55, -.48, WHITE)
            m.block(W, -8.2, .4, 2.75, 3.45, -.2, 1.6, CONCRETE)
            FR.letters(m, W, "SAINT ALBERT LE GRAND", -3.9, 2.92, .36, z=1.6, out=.06, finish=BROWN)
            m.block(W, -7.0, -1.0, 4.4, 6.1, -.5, -.05, WHITE)
            m.relief(W, disc(-4.0, 5.25, .72, 8), -.05, .0, GOLD)
            m.relief(W, disc(-4.0, 5.0, .46, 6), .0, .04, AZURE)
            m.relief(W, disc(-4.0, 5.5, .22, 5), .04, .08, CP.TRAVERTINE)
            m.block(W, 4.1, 4.3, 1.6, 5.2, .1, .22, WHITE)
            m.block(W, 3.2, 5.2, 4.25, 4.45, .1, .22, WHITE)
        elif l > 4 and top > 8:
            rows = [1.0, 4.4, 7.6] if under is None else [7.6]
            for y in rows:
                for x in np.arange(-l / 2 + 1.8, l / 2 - 1.2, 2.6):
                    holes.append(square(m, W, x, y, 1.7, 1.2, 2, 1, s, trim=0, sill=False, bar=WHITE))
            for y in (3.5, 6.8, 9.8):
                if under is None or y > under:
                    m.block(W, -l / 2, l / 2, y - .25, y + .25, -.1, .04, CONCRETE)
        wall(m, W, 0, box(-l / 2 - .02, lo, l / 2 + .02, top), holes, .35, s)
        m.block(W, -l / 2 - .04, l / 2 + .04, top - .06, top + .14, -.4, .05, CONCRETE)
    CP.shell(m, [(hall, 5.2, None, side), (house, 10.4, None, side)], .15)
    LV.flat(m, hall, 5.15, CP.ROCK)
    LV.flat(m, house, 10.35, LEAD)
    B = Frame((3.0, 12.4, 0), (.25, .968, 0))                                                            # the gate with its tall cross
    for e in (-1, 1):
        m.block(B, *sorted((e * 2.2, e * 2.5)), foot, 5.2, -.65, .65, CONCRETE)
    m.block(B, -2.5, 2.5, 4.9, 5.2, -.65, .65, CONCRETE)
    m.block(B, -.09, .09, 5.2, 8.4, -.09, .09, SMOKE)
    m.block(B, -1.0, 1.0, 7.2, 7.38, -.09, .09, SMOKE)
    W = Frame(B.at([2.5, 0], 0), B.r)
    for i, q in enumerate(("SAINT", "ALBERT", "LE", "GRAND")):
        FR.letters(m, W, q, 0, 3.9 - i * .42, .3, out=.05, finish=BROWN)
    leg = [LineString([B.at([e * 2.35, 0], -.6)[:2], B.at([e * 2.35, 0], .6)[:2]]).buffer(.16) for e in (-1, 1)]
    return shapely.union_all([hall, house, *leg])


# --- Bon-Pasteur, Rue de Charonne ------------------------------------------------------------------------------------------------------------------------------

def bon_pasteur(m, plans):
    """A hall in the court of a block of flats, under eleven sheds with glass to the north; one gets there through a passage under the flats, which the game leaves out."""
    whole, foot, s = solid(plans), CP.FOOT, FR.CREAM

    def side(p, q, under, top, n):
        W, l = between(p, q)
        holes = []
        if n[0] > .9 and l > 6:
            holes = [box(-1.6, foot, 1.6, 2.7)]
            m.relief(W, box(-1.6, 0, 1.6, 2.7), -.6, -.57, GLASS, sides=False)
            for x in (-1.55, 0, 1.55):
                m.block(W, x - .05, x + .05, 0, 2.7, -.57, -.45, SMOKE)
            m.block(W, -2.4, 2.4, 2.7, 3.2, -.2, 1.5, CLAY)
            m.block(W, 3.4, 4.3, 1.3, 2.4, .1, .22, CLAY)
            m.block(W, 3.8, 3.88, 1.5, 2.25, .22, .25, SMOKE)
            m.block(W, 3.6, 4.08, 1.95, 2.03, .22, .25, SMOKE)
        wall(m, W, 0, box(-l / 2 - .02, foot, l / 2 + .02, top), holes, .3, s)
        m.block(W, -l / 2 - .04, l / 2 + .04, top - .3, top + .05, -.3, .06, CONCRETE)
    CP.shell(m, [(whole, 4.6, None, side)], .15)
    u0, v0, u1, v1 = whole.bounds
    LV.flat(m, whole, 4.55, LEAD)
    n = 11
    for i in range(n):
        a, b = u0 + .4 + i * (u1 - u0 - .8) / n, u0 + .4 + (i + 1) * (u1 - u0 - .8) / n
        y0, y1 = v0 + .8, v1 - .8
        plane(m, [(a, y0, 5.95), (b, y0, 4.65), (b, y1, 4.65), (a, y1, 5.95)], LEAD)
        W, l = between((a, y1), (a, y0))
        m.block(W, -l / 2, l / 2, 4.55, 5.95, -.03, .02, GLASS)
        for x in np.arange(-l / 2, l / 2 + .1, l / 9):
            m.block(W, x - .05, x + .05, 4.55, 5.95, 0, .08, WHITE)
        for y in (y0, y1):
            plane(m, [(a, y, 4.55), (b, y, 4.55), (b, y, 4.65), (a, y, 5.95)] if y == y0 else [(b, y, 4.55), (a, y, 4.55), (a, y, 5.95), (b, y, 4.65)], s)
    return whole


# --- The synagogue of Rue Copernic -------------------------------------------------------------------------------------------------------------------------------

def copernic(m, plans):
    """A dwelling house of 1880 with rusticated corners, raised twice since; the hall of 1924 lies behind it. The bomb of 1980 went off before its door."""
    foot, s, white = CP.FOOT, STONE, FR.CREAM
    house, hall, low = box(-11.1, -6.5, 0, 6.5), box(-25.1, -6.45, -11.1, 6.45), box(-10.6, -13.2, 0, -6.55)

    def front(p, q, under, top, n):
        W, l = between(p, q)
        lo = foot if under is None else under
        holes = []
        if n[0] > .9:
            xs = (-4.5, -1.3, 1.5, 4.3)
            holes.append(FR_door(m, W, xs[0], 2.0, .1, 3.7, s, AZURE, trim=.32))
            m.ledge(W, xs[0] - 1.6, xs[0] + 1.6, 4.6, .28, 0, .42, s)
            FR.letters(m, W, "UNION LIBERALE", xs[0], 4.3, .13, z=.08, out=.03, finish=BROWN, gap=.5)
            FR.letters(m, W, "ISRAELITE DE FRANCE", xs[0], 4.1, .12, z=.08, out=.03, finish=BROWN, gap=.5)
            for x in xs[1:]:
                holes.append(square(m, W, x, 1.9, 1.05, 2.5, 2, 1, s, trim=.2, glass=WHITE, bar=CONCRETE))
                m.ledge(W, x - .85, x + .85, 4.72, .2, 0, .34, s)
                holes.append(box(x - .45, .35, x + .45, 1.0))
                m.relief(W, holes[-1], -.3, -.27, DARK, sides=False)
                for e in (-1, 1):
                    m.block(W, *sorted((x + e * .5, x + e * .72)), 1.4, 1.75, 0, .22, s)
            for y, h in ((6.1, 2.4), (9.7, 1.9)):
                for x in xs:
                    holes.append(square(m, W, x, y, 1.05, h, 2, 1, s, trim=.2, glass=WHITE, bar=CONCRETE))
            for y in (13.5, 16.1):
                for x in (-4.6, -1.5, 1.6, 4.7):
                    holes.append(square(m, W, x, y, 1.9, 1.4, 3, 1, white, trim=0, sill=True, bar=WHITE))
        elif l > 6:
            for y in np.arange(max(lo, 0) + 2.0, top - 2, 3.1):
                holes += [square(m, W, x, y, 1.1, 1.7, 2, 1, white, trim=0, bar=WHITE) for x in (-l * .25, l * .25)]
        body = box(-l / 2 - .02, lo, l / 2 + .02, top)
        if n[0] > .9:
            wall(m, W, 0, body.intersection(box(-99, -9, 99, 12.4)), holes, .35, s)
            wall(m, W, 0, body.intersection(box(-99, 12.4, 99, 99)), holes, .35, white)
            m.ledge(W, -l / 2 - .1, l / 2 + .1, 12.2, .4, 0, .4, s)
            m.ledge(W, -l / 2, l / 2, 1.3, .16, 0, .1, s)
            for e in (-1, 1):
                for i in range(24):
                    a, b = e * (l / 2 + .02), e * (l / 2 - (.75 if i % 2 else .55))
                    m.block(W, min(a, b), max(a, b), .1 + i * .5, .1 + i * .5 + .4, 0, .13, s)
        else:
            wall(m, W, 0, body, holes, .35, white)
        m.ledge(W, -l / 2 - .1, l / 2 + .1, top - .3, .35, 0, .3, white)

    def brick(p, q, under, top, n):
        W, l = between(p, q)
        lo, holes = foot if under is None else under, []
        if n[0] > .9:
            for x in (-1.5, 1.3):
                h = round_top(1.0, 1.9, x, 1.3, 5)
                holes.append(h)
                m.relief(W, h, -.3, -.27, GLASS, sides=False)
                m.block(W, x - .03, x + .03, 1.3, 3.2, -.27, -.2, WHITE)
                m.relief(W, h.buffer(.24).difference(h).intersection(box(-9, 2.6, 9, 9)), 0, .06, CLAY)
        wall(m, W, 0, box(-l / 2 - .02, lo, l / 2 + .02, top), holes, .3, OCHRE)
        m.ledge(W, -l / 2, l / 2, top - .3, .3, 0, .12, OCHRE)
        if n[0] > .9:
            m.block(W, -l / 2, l / 2, foot, .7, -.1, .08, CP.ROCK)

    def plain(p, q, under, top, n):
        W, l = between(p, q)
        wall(m, W, 0, box(-l / 2 - .02, foot if under is None else under, l / 2 + .02, top), [], .3, white)
    CP.shell(m, [(house, 18.4, None, front), (hall, 7.1, None, plain), (low, 4.1, None, brick)], .12)
    LV.flat(m, house, 18.35, LEAD)
    LV.flat(m, hall, 7.05, LEAD)
    LV.flat(m, low, 4.05, LEAD)
    m.lathe((-18.1, 0, 0), [(3.4, 7.0), (3.4, 7.5), (0, 8.6)], 12, GLASS, True)                          # the skylight over the hall
    return shapely.union_all([house, hall, low])


SIZES = {
    "francois_assise": dict(naves=(), arms=[(-11.7, 4.9, -17.0, 16.2, 15.0, 17.2, "g", "g")], low=[(box(-40, -9.6, -6.5, 9.7).union(box(-6.9, -9.6, 1, 9.7)), 8.0, 11.0), (None, 7.0, 10.0)], extra="assise", finish=BRICK, cover=TILE,
                            style=dict(R, high=(.9, 1.7), low=(1.3, 2.9), pitch=3.4), towers=[("drawn", -3.9, -13.2, 3.7, Q.nothing_more)]),
    "otages": dict(naves=[(-34.5, 0.0, 0.0, 6.7, 9.5, 12.4, "a", "f")], arms=[(-22.4, 3.4, -9.4, 10.2, 9.0, 11.6, "g", "g")], low=[(None, 5.0, 6.5)], face="otages", cover=TILE, style=dict(R, high=(1.0, 3.4))),
    "immaculee": dict(naves=[(-35.6, 0.0, -8.9, 4.7, 14.0, 17.2, "a", "f")], low=[(None, 7.6, 10.4)], face="immaculee", body=box(-60, -30, -.9, 30), style=dict(R, high=(1.2, 2.6), low=(1.1, 3.0)), towers=[("drawn", -2.1, -8.9, 3.0, Q.nothing_more)]),
    "jb_salle": dict(naves=[(-36.8, 0.0, -6.0, 6.3, 17.2, 19.6, "g", "f")], low=[(None, 11.5, 12.9)], face="jb_salle", body=box(-60, -30, -1.1, 30), finish=OCHRE, cover=TILE, style=dict(R, high=(1.2, 2.6)), towers=[("drawn", 2.65, -6.0, 2.75, Q.nothing_more)]),
    "claire": "claire", "foyers": "foyers",
    "bon_conseil": dict(naves=[(-40.9, 0.0, .1, 4.2, 13.8, 20.2, "h", "f")], low=[(box(-41, 4, -20, 12), 13.6, None), (None, 6.6, 8.0)], face="bon_conseil", finish=ROCK, style=dict(G, high=(1.3, 4.6))),
    "assomption_buttes": "buttes",
    # Lepautre, 1646 to 1648, in a hospital since the Revolution; its front is hidden behind the houses of the convent.
    "port_royal": dict(naves=[(-13.8, 0.0, 0.0, 4.5, 13.0, 19.6, "a", "h")], arms=[(-8.9, 4.7, -6.4, 7.0, 13.0, 19.5, "g", "g")], low=[(None, 8.0, 10.0)], style=dict(C, high=(1.5, 3.8))),
    "tenon": dict(naves=[(-35.2, -3.4, .4, 7.4, 13.0, 18.3, "h", "f")], low=[(box(-45, -9, -35.2, 12), 8.0, 10.5), (None, 8.8, None)], face="tenon", style=dict(R, high=(1.5, 3.6)), towers=[("drawn", -2.5, .4, 2.75, Q.nothing_more)]),
    "sacrement": dict(naves=[(-26.5, 0.0, 0.0, 5.5, 17.2, 24.6, "a", "f")], low=[(None, 8.6, 11.0)], face="sacrement", body=box(-60, -30, -.85, 30), style=dict(G, high=(1.7, 5.2), bars="ringed", over=10.6, low=(1.0, 3.2), butt=(.8, .7))),
    "croix_armen": dict(naves=[(-37.0, -4.0, .7, 4.6, 15.4, 19.3, "g", "h")], low=[(None, 13.4, 15.2)], body=box(-60, -30, -4.4, 30), style=dict(R, high=(1.5, 2.6), low=(1.4, 2.4)), extra="croix_armen"),
    "vladimir": "vladimir",
    "serge": dict(naves=[(-24.6, -2.8, 0.0, 4.1, 8.6, 12.0, "a", "f")], arms=[(-20.7, 3.9, -8.1, 8.2, 8.6, 12.0, "g", "g")], low=[(None, 5.0, None)], face="serge", finish=BRICK, cover=LEAD, extra="serge_tower", style=dict(G, high=(1.2, 3.4), butt=(.7, .5), pitch=3.3)),
    "docteurs": "docteurs",
    "source": dict(naves=[(-30.5, 0.0, .4, 6.3, 14.6, 17.4, "g", "f")], low=[(None, 14.0, 15.0)], face="source", finish=ROCK, cover=SLATE, style=dict(R, high=(1.1, 3.0))),
    # No photograph found of these two: their sizes are right, their windows are those of their time.
    "rosalie": dict(naves=[(-32.0, 0.0, .8, 5.0, 13.2, 18.2, "h", "g")], low=[(None, 10.8, 12.6)], style=dict(R, high=(1.4, 4.0)), finish=ROCK),
    "espagnole": dict(naves=[(-33.0, 0.0, .3, 4.9, 15.2, 18.2, "h", "f")], arms=[(-9.2, 4.2, -9.9, 9.6, 15.2, 18.2, "g", "g")], low=[(None, 7.0, 9.0)], style=dict(R, high=(1.5, 4.2)), cover=TILE, towers=[(-31.2, -4.6, 1.3, 18.6, 21.0, "tent", 16.2, STONE, TILE, dict(bells=(1, 1.8)))]),
    "irenee_gate": "irenee_gate",
    "irenee": dict(naves=[(-27.0, -4.0, .2, 6.0, 14.4, 17.4, "h", "h")], low=[(None, 13.6, None)], style=dict(R, high=(1.6, 4.0), low=(1.5, 3.6))),
    "stlouis_chapel": dict(naves=[(-24.6, 0.0, -.1, 5.2, 10.6, 16.9, "a", "f")], arms=[(-19.8, 3.4, -7.0, 6.5, 11.2, 16.6, "h", "h")], low=[(None, 8.0, None)], face="stlouis", extra="stlouis_turret", body=box(-60, -30, -1.0, 30),
                           style=dict(C, pitch=4.4, high=(1.5, 4.2), low=(1.3, 3.2), butt=(1.2, 1.5))),
    "auteuil_apprentis": dict(naves=[(-38.0, 0.0, 0.0, 5.5, 14.0, 20.8, "a", "f")], arms=[(-29.7, 4.4, -10.4, 10.5, 13.6, 20.6, "g", "g")], low=[(None, 7.0, 9.4)], face="apprentis", extra="apprentis_more", body=box(-60, -30, -1.0, 30),
                              style=dict(G, pitch=4.6, high=(1.9, 4.4), bars="ringed", low=(1.6, 3.4), butt=(.7, .8), tip=0, over=9.6)),
    "albert_grand": "albert_grand", "bon_pasteur": "bon_pasteur", "copernic": "copernic",
}

PLACES = {
    "francois_assise": (655376.0, 6864637.4, -85.7, 94.10, ("0000000240770924", "0000000253252212")),
    "otages": (656219.7, 6863966.9, 20.7, 119.07, ("0000000240765832",)),
    "immaculee": (656222.9, 6860802.9, -99.5, 46.65, ("0000000240750432",)),
    "jb_salle": (649518.3, 6860358.1, 124.5, 47.72, ("0000000241922668", "0000000241922632")),
    "claire": (655652.6, 6865590.9, -.3, 58.81, ("0000000240771807",)),
    "foyers": (653784.5, 6865393.9, -143.1, 48.81, ("0000000245176582",)),
    "bon_conseil": (652329.7, 6866317.3, 167.2, 49.67, ("0000000245211307",)),
    "assomption_buttes": (654420.8, 6865055.9, -128.8, 52.18, ("0000000240768254",)),
    "port_royal": (651449.1, 6860058.0, 157.9, 56.49, ("0000000241930849",)),
    "tenon": (656123.0, 6863065.9, -150.0, 87.27, ("0000000000159609",)),
    "sacrement": (647174.0, 6862677.7, -33.6, 62.59, ("0000000245168756",)),
    "croix_armen": (653090.7, 6862523.7, 56.9, 36.31, ("0000000245187528",)),
    "vladimir": (650888.1, 6861844.4, 166.0, 37.51, ("0000000241935022",)),
    "serge": (654821.7, 6864996.7, 16.1, 68.60, ("0000000240767846",)),
    "docteurs": (648587.2, 6860340.6, 16.5, 37.37, ("0000000241920870",)),
    "source": (646343.8, 6861503.9, 119.6, 37.01, ("0000000245162650",)),
    "rosalie": (652250.1, 6859100.8, 129.4, 46.39, ("0000000241909460",)),
    "espagnole": (646844.0, 6862726.3, 158.6, 56.10, ("0000000245163733",)),
    "irenee_gate": (651912.0, 6859203.2, -113.0, 41.42, ("0000000241913526",)),
    "irenee": (651945.6, 6859244.2, 69.8, 41.72, ("0000000241913623",)),
    "stlouis_chapel": (653503.6, 6863978.9, 137.3, 39.86, ("0000000240754912",)),
    "auteuil_apprentis": (646519.4, 6861521.2, -50.9, 34.22, ("0000000245161753",)),
    "albert_grand": (651698.8, 6858853.5, -92.4, 43.2, ("0000000241905355", "0000000241905354")),
    "bon_pasteur": (655383.6, 6861992.8, -68.5, 48.66, ("0000000240749219",)),
    "copernic": (647831.3, 6863487.15, -101.0, 64.2, ("0000000245170167", "0000000245170168", "0000000245169634")),
}
SLOPES = {"claire": -7.0, "serge": -4.0, "francois_assise": -4.6, "vladimir": -4.0, "port_royal": -3.0}


def build(name, homes, survey, part=0):
    CP.FOOT = SLOPES.get(name, -2.6)
    size = SIZES[name]
    if isinstance(size, str):
        return PA.placed(PLACES[name], globals()[size], homes, survey, part)
    size = {k: globals()[v] if k in ("face", "extra") and isinstance(v, str) else v for k, v in size.items()}
    return PA.placed(PLACES[name], lambda m, plans: church(m, plans, **size), homes, survey, part)


USES = (CP, SM, CY, Q, PD, figures, FR)
