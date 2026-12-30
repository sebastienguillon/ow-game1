"""More of the smaller churches: those of the 1930s with their towers, the chapels of convents, colleges and hospitals, and the crematorium of Père-Lachaise with its columbarium.

They work like those of churches_small.py, which has the tools: sizes for `church` read from the laser scan, and a front of each one's own, drawn from photographs by eye.
"""
import math

import numpy as np
import shapely
from shapely.geometry import LineString, Point, Polygon, box

import churches_parish as CP
import churches_small as SM
import church_fronts as Q
import figures
import fronts as FR
import palaces as PA
from churches import SLATE, TILE, between, column, plane, round_top
from churches_parish import CLASSIC, GOTHIC, MODERN, ROCK, ROMAN, church, cross_on, leaves, pillar, swag
from churches_small import FR_door, arch_ring, belfry, cross_of_stone, loggia, slab, slate_spire, square, stairs_
from churches_west import TRAVERTINE
from church_fronts import MIMOSA, bay, bumps, claustra, coping, fleche, gate, lunette, niche, pier, quoins, tracery
from fire_stations import GATE_GREEN as GREEN
from monuments import SCARLET, station_clock
from monuments_east import BRICK
from monuments_south import AZURE, CONCRETE
from notre_dame import DARK, GLASS, IRON, LEAD, STONE, UP, WOOD, Frame, disc, pointed, rose, wall
from palaces import VERDIGRIS
from towers import BROWN, SMOKE

LV, GOLD, CLAY = CP.LV, 8, CP.CLAY
WHITE = LV.PAINT
G, R, C, M = GOTHIC, ROMAN, CLASSIC, MODERN
SIDES = ((1, 0), (0, 1), (-1, 0), (0, -1))


def barrel(m, at, way, half, side, crown, l0, l1, cover=LEAD, n=14, over=0.0):
    """A round roof from l0 to l1 metres away from `at` along `way`."""
    d, r = np.array([*way, 0.0]), np.array([-way[1], way[0], 0.0])
    o, t = np.array([*at, 0.0]), np.sin(np.linspace(-math.pi / 2, math.pi / 2, n + 1))
    y = side + (crown - side) * np.sqrt(np.maximum(1 - t ** 2, 0))
    for k in range(n):
        a, b = [o + r * t[i] * (half + over) + UP * y[i] for i in (k, k + 1)]
        nn = np.cross(d, b - a)
        nn = nn / np.linalg.norm(nn) * (1 if nn[2] > 0 else -1)
        m.quads([[a + d * l0, b + d * l0, b + d * l1, a + d * l1]], [nn], cover)
    return lambda q: side + (crown - side) * np.sqrt(np.maximum(1 - (np.asarray(q) / half) ** 2, 0))


# --- Saint-Jean-Bosco ----------------------------------------------------------------------------------------------------------------------------------------

def bosco(m):
    """White concrete of 1937: fins that rise above the walls, windows of cast lattice, and a tower that grows thinner in steps, 53 m high."""
    s, F = WHITE, Frame((25.0, 0, 0), (1, 0, 0))
    for e in (-1, 1):
        x = e * 7.4                                                                                   # the ends of the aisles, each with a window like a cross
        q = shapely.union_all([box(x - .55, 11.0, x + .55, 18.4), box(x - 1.7, 14.6, x + 1.7, 15.8)])
        m.relief(F, q, -.4, -.38, GLASS, sides=False)
        grid = shapely.union_all([box(x - 2, y - .05, x + 2, y + .05) for y in np.arange(11.3, 18.4, .42)] + [box(x + d - .05, 10, x + d + .05, 19) for d in np.arange(-1.5, 1.6, .42)])
        m.relief(F, grid.intersection(q), -.38, -.2, s)
        m.relief(F, q.buffer(.22, join_style="mitre").difference(q), 0, .16, s)
        holes = [q, square(m, F, x, 6.2, 1.9, 1.9, 4, 4, s, bar=s), FR_door(m, F, x, 1.7, .5, 2.8, s, CLAY)]
        slab(m, F, box(*(sorted((e * 4.4, e * 10.1)) + [0, 0])[:1], CP.FOOT, max(e * 4.4, e * 10.1), 19.2 + 0), holes, .4, s, body=1.0)
        for x0, y in ((e * 10.0, 21.4), (e * 5.0, 23.8), (e * 7.6 + 2.0, 19.9), (e * 7.6 - 2.4, 19.9)):
            m.block(F, x0 - .28, x0 + .28, CP.FOOT, y, -.2, .5, s)
        m.ledge(F, *sorted((e * 4.4, e * 10.1)), 9.4, .4, 0, .3, s)
    # The tower: a shaft with clocks between two lattices that end lower.
    u, v = 23.3, 0.0
    front = Frame((26.4, 0, 0), (1, 0, 0))
    door = FR_door(m, front, 0, 2.6, 1.8, 5.2, s, CLAY, trim=.3, deep=.6)
    for x in (-.65, .65):
        for y in np.arange(2.4, 6.8, .8):
            m.relief(front, disc(x, y, .3, 5).difference(disc(x, y, .2, 5)), -.62, -.52, GOLD)
    for k, d in enumerate(SIDES):
        W = Frame((u + d[0] * 2.5, v + d[1] * 2.5, 0), (*d, 0))
        if k:
            wall(m, W, 0, box(-2.5, 0 if k == 0 else 18.0, 2.5, 37.6), [], .4, s)
        else:
            wall(m, front, 0, box(-1.6, CP.FOOT, 1.6, 30.0), [door], .6, s)
            m.relief(front, box(-1.6, CP.FOOT, 1.6, 30.0), -1.0, 0, s, front=False)
            m.strip(front, -1.6, 1.6, [(0, 30.0), (-.6, 30.8)], s)
            wall(m, W, 0, box(-2.5, 18.0, 2.5, 37.6), [], .4, s)
        for x in (-1.05, 0, 1.05):
            m.block(front if k == 0 else W, x - .13, x + .13, 9.0 if k == 0 else 20.0, 30.0, 0, .2, s)
        station_clock(m, 0, 33.4, .15, 1.15, W)
        m.relief(W, box(-1.5, 31.9, 1.5, 34.9).difference(disc(0, 33.4, 1.25, 6)), 0, .18, s)
        for x in (-2.35, 2.35):
            m.block(W, x - .2, x + .2, 18.0, 38.4, -.2, .22, s)
        # The lattices beside it, in three steps.
        for x, top in ((-3.3, 29.0), (3.3, 29.0)) if k in (0,) else ():
            L = front.moved(0, 0, -.5)
            q = box(x - .6, 3.2, x + .6, top - 1.0)
            cells = [Polygon([(x + a, y - .32), (x + a + .22, y), (x + a, y + .32), (x + a - .22, y)]) for i, y in enumerate(np.arange(3.6, top - 1.2, .36)) for a in ((-.45, 0, .45) if i % 2 else (-.22, .22))]
            m.relief(L, q, -.5, -.48, DARK, sides=False)
            m.relief(L, q.difference(shapely.union_all(cells)), -.2, 0, s)
            wall(m, L, 0, box(x - 1.3, CP.FOOT, x + 1.3, top), [q], .5, s)
            m.relief(L, box(x - 1.3, CP.FOOT, x + 1.3, top), -3.6, 0, s, front=False, back=True)
            for y in np.arange(7.0, top - 1, 4.4):
                m.block(L, x - .62, x + .62, y, y + .3, -.3, .06, s)
            for a, h in ((-1.15, top + 1.6), (1.15, top + 1.6)):
                m.block(L, x + a - .17, x + a + .17, 0, h, -.3, .3, s)
    for e in (-1, 1):                                                                                  # lower shoulders beside the lattices
        m.block(front, *sorted((e * 4.5, e * 5.0)), CP.FOOT, 25.4, -3.4, -.9, s)
    LV.flat(m, box(u - 2.5, v - 2.5, u + 2.5, v + 2.5), 37.6)
    # The crown: open cages of thin bars, one in the other.
    for r, y0, y1, n in ((2.1, 37.6, 41.0, 3), (1.7, 41.0, 45.6, 3), (1.2, 45.6, 48.6, 2), (.75, 48.6, 50.4, 2)):
        for d in SIDES:
            W = Frame((u + d[0] * r, v + d[1] * r, 0), (*d, 0))
            m.block(W, -r - .1, r + .1, y1 - .35, y1, -.3, .1, s)
            for x in np.linspace(-r, r, n + 1):
                m.block(W, x - .13, x + .13, y0, y1 + (.7 if abs(abs(x) - r) < .1 else 0), -.26, .05, s)
        LV.flat(m, box(u - r, v - r, u + r, v + r), y1 - .1, s)
        m.lathe((u, v, 0), [(r * .62, y0), (r * .62, y1)], 8, DARK, True, .39)
    m.lathe((u, v, 0), [(.55, 50.4), (.05, 52.4)], 4, s, True, math.pi / 4)
    cross_on(m, u, v, 52.2, 2.0)
    # The double stairs before the door.
    m.block(front, -2.6, 2.6, CP.FOOT, 1.8, 0, 3.0, s)
    for e in (-1, 1):
        for i in range(10):
            m.block(front, *sorted((e * (2.6 + i * .36), e * (2.6 + (i + 1) * .36))), CP.FOOT, 1.8 - (i + 1) * .20, 1.2, 3.0, s)
        a = Frame(front.at([0, 0], 3.0), (1, 0, 0))
        m.relief(a, Polygon([(e * 2.6, 1.8), (e * 6.4, -.3), (e * 6.4, .65), (e * 2.6, 2.75)]).buffer(0), -.2, 0, s, back=True)
    m.block(front, -2.6, 2.6, 1.8, 2.75, 2.8, 3.0, s)


def bosco_ends(m, F, w, low, high, st, finish):
    wall(m, F, 0, box(-w, CP.FOOT if low is None else low, w, high), [], .4, finish)


def fins(m, x0, x1, step, v, walls, top, finish):
    """Fins along both sides that stand out over the eaves."""
    for e in (-1, 1):
        F = Frame((0, e * v, 0), (0, e, 0))
        for u in np.arange(x0, x1 + .1, step):
            m.block(F, -e * u - .22, -e * u + .22, CP.FOOT, walls - 1.4, 0, .75, finish)
            m.block(F, -e * u - .22, -e * u + .22, walls - 1.4, top, -.25, .55, finish)


def bosco_all(m):
    s = WHITE
    for e in (-1, 1):
        F = Frame((0, e * 10.1, 0), (0, e, 0))
        holes = []
        for u in np.arange(3.2, 24, 2.9):
            x = -e * u
            holes.append(claustra(m, F, x, 8.8, .9, 8.4, 0, s, .45))
            holes += [square(m, F, x, 4.6, 1.3, 2.2, 2, 3, s, bar=s), round_top(1.9, 2.2, x, 0, 5)]
            m.relief(F, holes[-1], -.4, -.38, DARK, sides=False)
        wall(m, F, 0, box(*sorted((-e * 1.2, -e * 24.9))[:1], CP.FOOT, max(-e * 1.2, -e * 24.9), 19.0), holes, .4, s)
        m.ledge(F, *sorted((-e * 1.2, -e * 24.9)), 7.6, .35, 0, .3, s)
        m.ledge(F, *sorted((-e * 1.2, -e * 24.9)), 3.2, .35, 0, .3, s)
        m.ledge(F, *sorted((-e * 1.2, -e * 24.9)), 18.6, .4, 0, .3, s)
        for u in np.arange(1.75, 25, 2.9):
            m.block(F, -e * u - .2, -e * u + .2, CP.FOOT, 20.3, -.1, .62, s)
    bosco(m)


# --- Cœur-Eucharistique-de-Jésus -----------------------------------------------------------------------------------------------------------------------------

def coeur(m):
    """A village church of 1938 on the hill of Ménilmontant: rubble, brown tiles, a slender tower with four gables above the porch."""
    s, d = ROCK, STONE
    F = Frame((18.6, .8, 0), (1, 0, 0))
    hole = round_top(2.1, 3.9, 0, .1, 7)
    slab(m, F, Polygon([(-2.6, CP.FOOT), (2.6, CP.FOOT), (2.6, 3.4), (.5, 7.6), (-.5, 7.6), (-2.6, 3.4)]), [hole], .5, s, body=2.4)
    for e in (-1, 1):
        coping(m, F, (e * 2.75, 3.2), (e * .4, 7.6), 0, 2.4, .16, d, high=.24)
    m.relief(F, arch_ring(2.1, 3.9, 0, .1, .4), 0, .06, d)
    cross_of_stone(m, F, 0, 7.6, 1.2, -.2, d)
    leaf = FR_door(m, F.moved(0, 0, -1.7), 0, 1.7, .1, 2.7, d, SCARLET)
    m.block(F, -1.05, 1.05, CP.FOOT, .1, -1.8, .6, d)
    m.relief(F, box(-1.05, .1, 1.05, 4.2).difference(leaf), -1.75, -1.7, s, sides=False)
    # The tower.
    u, v, r = 16.4, .8, 1.9
    for d_ in SIDES:
        W = Frame((u + d_[0] * r, v + d_[1] * r, 0), (*d_, 0))
        q = round_top(.95, 3.6, 0, 13.0, 4)
        m.relief(W, q, -.4, -.38, DARK, sides=False)
        for y in np.arange(13.3, 16.2, .42):
            m.strip(W, -.47, .47, [(-.38, y + .28), (-.06, y)], BROWN)
        wall(m, W, 0, Polygon([(-r, CP.FOOT), (r, CP.FOOT), (r, 15.6), (0, 18.2), (-r, 15.6)]), [q, box(-1.05, .1, 1.05, 4.2)] if d_[0] > 0 else [q], .4, s)
        for e in (-1, 1):
            quoins(m, W, e * r, 6.0, 15.4, -e, d, .7, .5, .32, .05)
            coping(m, W, (e * (r + .2), 15.4), (0, 18.2), 0, .5, .22, d, high=.22)
            m.block(W, e * (r - .1) - .24, e * (r - .1) + .24, 15.0, 15.5, 0, .24, d)
        if d_[1] or d_[0] > 0:
            station_clock(m, 0, 11.7, .08, .62, W)
        m.relief(W, box(-.13, 8.4, .13, 9.6), .01, .03, DARK, sides=False)
    k = math.sqrt(2)
    m.lathe((u, v, 0), [((r + .1) * k, 15.7), (.06, 22.4)], 4, BROWN, True, math.pi / 4)
    cross_on(m, u, v, 22.2, 1.9)
    # The two low chapels beside the porch, with five sides each.
    for e in (-1, 1):
        c = (14.8, v + e * 4.0)
        m.lathe((*c, 0), [(2.5, CP.FOOT), (2.5, 2.7), (2.7, 2.9), (2.7, 3.1)], 10, s, True, .31)
        m.lathe((*c, 0), [(2.8, 3.1), (.1, 5.6)], 10, BROWN, True, .31)
        for k_ in range(10):
            a = 2 * math.pi * k_ / 10
            W = Frame(np.array([*c, 0]) + 2.38 * np.array([math.cos(a), math.sin(a), 0]), (math.cos(a), math.sin(a), 0))
            q = round_top(.5, 1.3, 0, .9, 3)
            m.relief(W, q, 0, .03, GLASS, sides=False)
            m.relief(W, q.buffer(.13).difference(q), -.02, .07, d)
    for i in range(14):                                                                                # the long stairs down to the street
        m.block(F, -2.9, 2.9, -6.0, .1 - i * .17, .6 + i * .32, .6 + (i + 1) * .32, d)
    for e in (-1, 1):
        m.relief(Frame(F.at([e * 3.1, 0], 0), (0, e, 0)), Polygon([(-.2 * 0, -6), (e * 5.2 * -1, -6), (e * 5.2 * -1, -1.5), (0, .9)]).buffer(0), -.4, 0, s, back=True)


# --- Saint-Étienne, the Greek cathedral -----------------------------------------------------------------------------------------------------------------------------

def striped(m, F, shape, holes, y0, y1, step, a, b, deep=.4, z=0.0):
    """A wall in courses of two kinds of stone by turns."""
    for k, y in enumerate(np.arange(y0, y1, step)):
        band = shape.intersection(box(-99, y, 99, y + step))
        near = [h.intersection(box(-99, y, 99, y + step)) for h in holes if h.intersects(box(-99, y, 99, y + step))]
        for g in shapely.get_parts(band):
            if g.geom_type == "Polygon" and g.area > .02:
                cut = g.difference(shapely.union_all(near)) if near else g
                m.relief(F, cut, z - deep, z, (a, b)[k % 2], sides=bool(near))


def grec(m):
    """1895, by Vaudremer: a low dome behind a street front of yellow stone filled with pale brick."""
    s, b = FR.CREAM, TRAVERTINE
    for u in (-9.8, 9.8):                                                                              # the chimneys of the houses beside it
        m.block(Frame((u, 0, 0), (1, 0, 0)), -1.6, 1.6, 12.0, 20.6, -.35, .35, b)
        for v in (-1.0, 0, 1.0):
            m.lathe((u, v, 0), [(.16, 20.6), (.13, 21.3)], 6, CLAY)
    F = Frame((0, 9.4, 0), (0, 1, 0))                                                                  # the street: x runs against u
    # The gable of the arm.
    holes, half = [], 6.0
    for x, h in ((-1.55, 3.9), (0, 5.2), (1.55, 3.9)):
        holes.append(bay(m, F, 1.15, 0, h, x, 9.0, 1, 0, .45, "lights", s, .1, round_=True))
    for x in (-2.35, -.78, .78, 2.35):
        column(m, F.at([x, 9.0], .05), .16, 3.4, s)
    m.relief(F, arch_ring(5.4, 6.4, 0, 9.0, .75, .42), 0, .16, s)
    m.ledge(F, -2.9, 2.9, 8.5, .45, 0, .4, s)
    for x in (-3.7, 0, 3.7):
        holes.append(bay(m, F, 1.15, 0, 3.2, x, 1.9, 1, 0, .4, "lights", s, .16, round_=True))
        m.relief(F, arch_ring(1.15, 3.2, x, 1.9, .8, .55), 0, .12, s)
        m.relief(F, box(x + 1.0, 2.0, x + 2.7, 4.0).intersection(box(-5.6, 0, 5.6, 9)), 0, .04, b)
    for i in range(11):                                                                                 # the small arches that climb along the gable
        x = (i - 5) * .92
        q = round_top(.44, 1.15, x, 17.0 + (5 - abs(i - 5)) * .42, 3)
        holes.append(q)
        m.relief(F, q, -.3, -.28, DARK, sides=False)
        column(m, F.at([x + .46, 16.9 + (5 - abs(i - 5)) * .42], .02), .08, 1.1, s) if i < 10 else None
    for x0, x1, y0, y1 in ((-5.4, -3.3, 9.4, 14.6), (3.3, 5.4, 9.4, 14.6), (-2.2, 2.2, 15.2, 16.4)):
        m.relief(F, box(x0, y0, x1, y1), 0, .04, b)
    slab(m, F, Polygon([(-half, CP.FOOT), (half, CP.FOOT), (half, 18.2), (0, 21.0), (-half, 18.2)]), holes, .45, s, body=.8)
    for e in (-1, 1):
        coping(m, F, (e * (half + .2), 18.0), (0, 20.9), 0, .8, .35, s, high=.38)
        m.block(F, *sorted((e * (half - .45), e * half)), .7, 17.8, 0, .16, s)
    m.block(F, -.5, .5, 20.9, 21.8, -.7, .3, s)
    for y, o in ((.7, .16), (6.7, .26), (7.9, .3)):
        m.ledge(F, -half, half, y, .35, 0, o, s)
    # The wings beside it: to the right the door under its iron canopy.
    P = F.moved(10.2, 0, -.2)
    door = lunette(m, P, 0, 2.0, .5, 3.0, 0, s, .5, IRON, None, .6, True)
    SM.on_arch(m, P.moved(0, 0, 1.7), "O AGIOS STEFANOS", 0, 3.7, 2.66, .30, 1.0)
    t = np.linspace(.12, math.pi - .12, 13)
    c = np.column_stack([2.3 * np.cos(t), 3.7 + 2.3 * np.sin(t)])
    for p, q in zip(c[:-1], c[1:]):
        m.quads([P.at([p, q, q, p], [0, 0, 1.7, 1.7])], [(P.at((p + q) / 2, 0) - P.at([0, 3.7], 0)) / 2.3], TW_PANE)
        m.quads([P.at([p * [1, 1] - [0, .05], q - [0, .05], q - [0, .05], p - [0, .05]], [0, 0, 1.7, 1.7])], [-(P.at((p + q) / 2, 0) - P.at([0, 3.7], 0)) / 2.3], IRON)
    m.relief(P, LineString(c).buffer(.10, cap_style="flat"), 1.6, 1.75, IRON, back=True)
    m.relief(P, LineString(c).buffer(.28).difference(LineString(c).buffer(.2)).intersection(box(-3, 3.7, 3, 7)), 1.64, 1.7, IRON, back=True)
    for p in c[::2]:
        m.block(P, p[0] - .03, p[0] + .03, p[1] - .06, p[1], 0, 1.7, IRON)
    wings = [door]
    for x in (-.55, .55):
        wings.append(square(m, P, x, 7.6, .85, 2.3, 1, 1, s, trim=.14))
    m.ledge(P, -4.2, 4.9, 6.9, .35, 0, .26, s)
    m.ledge(P, -4.2, 4.9, 13.2, .5, 0, .4, s)
    wings.append(bay(m, P, .95, 0, 2.6, -2.9, 7.8, 1, 0, .4, "lights", s, .16, round_=True))
    m.relief(P, box(-2.3, 9.6, -1.3, 12.6), 0, .04, b)
    m.relief(P, box(1.4, 7.8, 4.4, 12.6), 0, .04, b)
    slab(m, P, box(-4.2, CP.FOOT, 4.9, 13.7), wings, .4, s, body=.8)
    L = F.moved(-10.2, 0, -.2)
    rows = [bay(m, L, 1.0, 0, 3.0, x, y, 1, 0, .4, "lights", s, .16, round_=True) for x in (-2.0, 1.6) for y in (1.9, 8.2)]
    for x0, x1, y0, y1 in ((-1.1, .7, 2.0, 5.6), (-1.1, .7, 8.4, 12.4), (-4.0, -2.9, 2.0, 12.4)):
        m.relief(L, box(x0, y0, x1, y1), 0, .04, b)
    for y, o in ((.7, .16), (6.9, .26)):
        m.ledge(L, -4.2, 4.2, y, .35, 0, o, s)
    m.ledge(L, -4.2, 4.2, 13.2, .5, 0, .4, s)
    slab(m, L, box(-4.2, CP.FOOT, 4.2, 13.7), rows, .4, s, body=.8)


# --- Saint-Cyrille-Saint-Méthode ------------------------------------------------------------------------------------------------------------------------------

def cyrille(m, F, w, walls, ridge, st, finish):
    """A gable of stone with one pointed window, over a porch of four small arches; behind it a roof of tiles with eight sides."""
    s = STONE
    big = bay(m, F, 7.4, 4.2, 9.6, .3, 4.6, 8, 0, .5, "lights", s, .7, bar=.10)
    for y in np.arange(5.3, 13.5, .8):
        m.relief(F, box(-3.4, y - .04, 4.0, y + .04).intersection(big), -.32, -.26, s)
    doors = [FR_door(m, F, 7.4, 1.8, .2, 2.9, s, BROWN, trim=.3)]
    slab(m, F, Polygon([(-w, CP.FOOT), (w, CP.FOOT), (w, walls + .4), (0, ridge + .4), (-w, walls + .4)]), [big, *doors], .5, TRAVERTINE, body=.6)
    for e in (-1, 1):
        coping(m, F, (e * (w + .2), walls + .1), (0, ridge + .3), 0, .8, .3, s, high=.45)
        m.relief(F, Polygon([(e * w - .7, walls - .8), (e * w + .3, walls - .8), (e * w + .3, walls + .9), (e * w - .7, walls + .9)]), -.6, .35, s)
    m.relief(F, Polygon([(-.8, ridge - .6), (.8, ridge - .6), (.8, ridge + .7), (0, ridge + 1.4), (-.8, ridge + .7)]), -.6, .4, s)
    m.relief(F, disc(0, ridge + .1, .4, 5).difference(disc(0, ridge + .1, .28, 5)), .4, .48, s)
    small = Polygon([(6.0, 3.5), (8.8, 3.5), (8.8, 4.2), (7.4, 5.0), (6.0, 4.2)])
    m.relief(F, small, 0, .3, s)
    # The white wall that leans against the right half, and the slates on the left.
    m.relief(F, Polygon([(2.4, 3.9), (w, 3.9), (w, 9.6)]), 0, 1.3, WHITE)
    m.strip(F, 5.2, w, [(1.32, 3.9), (.9, 4.2)], LEAD)
    m.relief(F, Polygon([(2.4, 3.9), (w, 9.6), (w, 9.9), (2.4, 4.2)]), 0, 1.5, LEAD)
    a, b = F.at([[-w, 9.4], [-6.0, 9.4 - 5.0], [-6.0, 4.4], [-w, 4.4]], [0, 0, 3.0, 3.0]), None
    m.quads([a], [np.cross(a[1] - a[0], a[2] - a[1]) / np.linalg.norm(np.cross(a[1] - a[0], a[2] - a[1])) * 1.0], SLATE)
    P = F.moved(-2.3, 0, 2.6)
    arches = [round_top(1.35, 3.1, (i - 1.5) * 1.75, 0, 5).union(box((i - 1.5) * 1.75 - .675, CP.FOOT, (i - 1.5) * 1.75 + .675, .1)) for i in range(4)]
    top = [(-3.5, CP.FOOT), (3.5, CP.FOOT), (3.5, 3.6)]
    for i in reversed(range(4)):
        top += [((i - 1.5) * 1.75, 4.5), ((i - 2) * 1.75, 3.6)]
    slab(m, P, Polygon(top).buffer(0), arches, .4, s, body=2.6)
    for i in range(3):
        m.block(P.moved((i - 1) * 1.75, 0, -2.45), -.72, .72, 0, 2.9, 0, .1, CLAY)
        m.block(P.moved((i - 1) * 1.75, 0, -2.45), -.03, .03, 0, 2.9, .1, .14, DARK)
    m.relief(P, box(-3.3, 0, 3.3, 3.4), -2.5, -2.46, s, sides=False)
    m.block(P, -3.5, 3.5, CP.FOOT, 0, -2.5, 0, s)


def cyrille_roof(m):
    turn, u, v = math.pi / 8, 0.0, 2.2
    m.lathe((u, v, 0), [(12.2, 11.0), (12.2, 15.6), (12.8, 15.7), (11.2, 16.6), (11.0, 17.8), (11.5, 18.0)], 8, WHITE, True, turn)
    m.lathe((u, v, 0), [(12.9, 15.68), (11.1, 16.65)], 8, TILE, True, turn)
    m.lathe((u, v, 0), [(11.8, 17.95), (.4, 24.2)], 8, TILE, True, turn)
    for k in range(8):
        a = k * math.pi / 4
        d = np.array([math.cos(a), math.sin(a), 0])
        F = Frame(np.array([u, v, 0]) + d * 12.2 * math.cos(turn), d)
        for x in (-2.6, 0, 2.6):
            m.relief(F, round_top(1.0, 2.2, x, 12.9, 4), .02, .05, GLASS, sides=False)
    m.lathe((u, v, 0), [(.9, 23.9), (.9, 24.5), (.35, 24.9), (.45, 26.2), (.2, 26.6), (.12, 27.4), (0, 27.5)], 8, VERDIGRIS)
    m.block(Frame((u, v, 0), (1, 0, 0)), -.5, .5, 26.7, 26.95, -.1, .1, VERDIGRIS)


# --- Sainte-Jeanne-de-Chantal ----------------------------------------------------------------------------------------------------------------------------------

def chantal(m, F, w, walls, ridge, st, finish):
    """At the Porte de Saint-Cloud: a gable with a tall arch between two lower ones, a flat dome of the kind of Hagia Sophia, a tower that stands alone."""
    s = finish
    door = FR_door(m, F.moved(0, 0, -1.4), 0, 2.4, .5, 3.4, s, BROWN)
    big = round_top(5.4, 12.0, 0, .5, 9)
    m.relief(F, big, -1.5, -1.4, s, sides=False)
    inner = round_top(3.6, 6.4, 0, 4.9, 8)
    m.relief(F, inner, -1.4, -1.36, GLASS, sides=False)
    m.relief(F, shapely.union_all([box(x - .07, 4, x + .07, 12) for x in (-.9, 0, .9)] + [box(-2, y - .06, 2, y + .06) for y in np.arange(5.8, 11, .95)]).intersection(inner), -1.36, -1.2, s)
    m.block(F, -1.2, 1.2, .5, 3.9, -1.4, -1.3, BROWN)
    m.block(F, -.04, .04, .5, 3.9, -1.3, -1.26, DARK)
    holes = [big]
    for e in (-1, 1):
        q = round_top(1.9, 9.0, e * 5.0, .5, 6)
        holes.append(q)
        m.relief(F, q, -.9, -.86, s, sides=False)
        m.relief(F, round_top(1.0, 5.4, e * 5.0, 3.4, 5), -.86, -.82, GLASS, sides=False)
        for y in np.arange(4.2, 8.4, .8):
            m.block(F, e * 5.0 - .5, e * 5.0 + .5, y, y + .1, -.86, -.76, s)
        coping(m, F, (e * (w + .3), walls - .2), (0, ridge + .1), 0, .8, .22, s, high=.4)
    m.relief(F, arch_ring(5.4, 12.0, 0, .5, .7), 0, .12, s)
    slab(m, F, Polygon([(-w, CP.FOOT), (w, CP.FOOT), (w, walls), (0, ridge), (-w, walls)]), holes, 1.5, s, body=.8)
    stairs_(m, F, 3.4, .5, 1.2, 3, s)


def chantal_more(m):
    s = STONE
    u, v, r = 26.0, -20.4, 2.45                                                                        # the tower
    for d in SIDES:
        W = Frame((u + d[0] * r, v + d[1] * r, 0), (*d, 0))
        holes = []
        for x in (-.75, .75):
            q = box(x - .38, 27.0, x + .38, 38.4)
            holes.append(q)
            m.relief(W, q, -.6, -.58, DARK, sides=False)
            for y in np.arange(27.5, 38.2, .7):
                m.strip(W, x - .38, x + .38, [(-.58, y + .4), (-.12, y)], s)
        wall(m, W, 0, box(-r, CP.FOOT, r, 40.4), holes, .6, s)
        m.block(W, -r + .1, -r + .55, .6, 39.4, 0, .16, s)
        m.block(W, r - .55, r - .1, .6, 39.4, 0, .16, s)
        m.ledge(W, -r - .1, r + .1, 40.0, .4, 0, .26, s)
        if d[0]:
            m.block(W, -.14, .14, 26.0, 43.6, .02, .34, s)
            m.block(W, -1.15, 1.15, 41.4, 41.7, .02, .34, s)
    LV.flat(m, box(u - r, v - r, u + r, v + r), 40.4)
    m.lathe((26.4, 17.4, 0), [(3.0, CP.FOOT), (3.0, 4.4), (3.3, 4.6), (3.3, 5.0)], 12, s)                # a round chapel beside the front
    m.lathe((26.4, 17.4, 0), [(3.35, 5.0), (.2, 7.0), (0, 7.1)], 12, VERDIGRIS)
    for k in range(6):
        a = k * math.pi / 3
        d = np.array([math.cos(a), math.sin(a), 0])
        m.relief(Frame(np.array([26.4, 17.4, 0]) + d * 2.96, d), round_top(.6, 2.2, 0, 1.4, 4), 0, .06, GLASS, sides=False)


# --- The chapel of the Missions Étrangères -----------------------------------------------------------------------------------------------------------------------

def missions_door(m, F, y, z):
    q = FR_door(m, F, 0, 2.5, y, 3.9, STONE, BROWN, z, .5, .35)
    m.relief(F, Polygon([(-2.1, y + 4.5), (2.1, y + 4.5), (0, y + 5.4)]), z, z + .2, STONE)
    for e in (-1, 1):
        coping(m, F, (e * 2.2, y + 4.5), (0, y + 5.5), z, 0, .5, STONE, high=.24)
    m.block(F, -2.2, 2.2, y + 4.25, y + 4.5, z, z + .5, STONE)
    top = square(m, F, 0, y + 5.9, 2.3, 1.5, 3, 2, STONE, z=z)
    return q.union(top)


def missions(m):
    F, s = Frame((15.5, .4, 0), (1, 0, 0)), STONE
    m.lathe((-14.4, -.5, 0), [(2.2, 21.5), (2.2, 27.0), (1.7, 27.2)], 8, LEAD, True, .39)            # on the roof of the apse
    for k in range(8):
        a = k * math.pi / 4
        W = Frame((-14.4 + 1.55 * math.cos(a), -.5 + 1.55 * math.sin(a), 0), (math.cos(a), math.sin(a), 0))
        q = round_top(.72, 2.6, 0, 27.4, 4)
        wall(m, W, 0, box(-.66, 27.0, .66, 30.8), [q], .3, WHITE)
        m.relief(W, q, -.5, -.48, DARK, sides=False)
        m.ledge(W, -.7, .7, 30.5, .3, 0, .25, WHITE)
    m.lathe((-14.4, -.5, 0), [(1.95, 30.8), (1.8, 31.6), (1.3, 32.6), (.5, 33.3), (.4, 34.0), (.08, 34.8)], 12, VERDIGRIS)
    cross_on(m, -14.4, -.5, 34.6, 1.6)
    for e in (-1, 1):                                                                                  # the stairs before it, up from the court on both sides
        for i in range(9):
            m.block(F, *sorted((e * (2.2 + i * .42), e * (2.2 + (i + 1) * .42))), CP.FOOT, 1.6 - (i + 1) * .18, .7, 2.6, s)
    m.block(F, -2.2, 2.2, CP.FOOT, 1.6, .7, 2.6, s)
    m.rail(F, -2.2, 2.2, 1.6, 1.0, 2.55, .08, .2)


# --- The chapel of the hospital Laennec ----------------------------------------------------------------------------------------------------------------------------

def laennec(m, F, w, walls, ridge, st, finish):
    s = finish
    eye = disc(0, 9.7, 1.75, 8)
    m.relief(F, eye, -.5, -.48, GLASS, sides=False)
    m.relief(F, eye.difference(rose(0, 9.7, 1.68, 8)), -.48, -.28, s)
    m.relief(F, disc(0, 9.7, 2.15, 8).difference(eye), 0, .2, s)
    door = lunette(m, F, 0, 1.9, .5, 3.0, 0, s, .4, BROWN, deep=.6)
    slab(m, F, Polygon([(-w, CP.FOOT), (w, CP.FOOT), (w, walls), (0, ridge), (-w, walls)]), [door, eye], .5, s, body=.6)
    for e in (-1, 1):
        coping(m, F, (e * (w + .3), walls - .2), (0, ridge + .1), 0, .6, .3, s, high=.36)
        pier(m, F, e * (w - .4), .55, CP.FOOT, 10.4, .8, s, stages=3)
        pier(m, F, e * 2.7, .4, CP.FOOT, 7.4, .5, s, stages=2)
        niche(m, F, e * 4.1, 6.4, 0, 1.9, 5 + e, s, roof=False)
        aed = Polygon([(e * 4.1 - .9, 8.6), (e * 4.1 + .9, 8.6), (e * 4.1, 9.3)])
        m.relief(F, aed, 0, .4, s)
        coping(m, F, (e * 2.9, 6.6), (0, 8.0), 0, 0, .45, s, high=.26)
    m.ledge(F, -w, w, 6.2, .3, 0, .22, s)
    m.ledge(F, -w, w, .8, .3, 0, .2, s)
    station_clock(m, 0, 14.6, .12, .72, F)
    m.relief(F, box(-1.1, 13.5, 1.1, 15.7).difference(disc(0, 14.6, .8, 6)), 0, .14, s)
    c = F.at([0, 0], -1.0)                                                                              # the little bell tower on the tip
    m.lathe(c, [(1.1, 19.0), (1.1, 19.9), (.95, 20.1), (0, 20.1)], 8, LEAD, True, .39)
    for a in np.arange(8) * math.pi / 4 + .39:
        d = math.cos(a) * F.n + math.sin(a) * F.r
        m.block(Frame(c + d * .75, d), -.09, .09, 20.0, 22.4, -.09, .09, LEAD)
    m.lathe(c, [(.95, 22.3), (.95, 22.5), (.7, 23.2), (.25, 23.7), (.2, 24.3), (.04, 24.9)], 8, SLATE)
    m.lathe(c, [(.34, 20.9), (.28, 21.2), (.15, 21.6), (0, 21.7)], 8, BROWN)
    stairs_(m, F, 1.6, .5, 1.0, 3, s)


def laennec_spire(m):
    u, v = -5.9, 0.0
    fleche(m, u, v, 1.3, 19.6, 23.4, 33.0, SLATE, 8)


# --- The chapel of the Médaille Miraculeuse ---------------------------------------------------------------------------------------------------------------------------

def medaille(m):
    """It lies between the courts of a convent: plain walls, one window over the door, a slated bell turret."""
    F, s = Frame((14.9, -.9, 0), (1, 0, 0)), WHITE
    holes = [square(m, F, 0, 6.2, 2.2, 3.0, 2, 3, s), FR_door(m, F, 0, 2.6, .1, 3.2, s, BROWN), *[square(m, F, x, 6.4, 1.2, 2.2, 2, 3, s) for x in (-3.3, 3.3)], *[square(m, F, x, 1.4, 1.2, 1.9, 2, 2, s) for x in (-3.3, 3.3)]]
    m.block(F, -2.4, 2.4, 3.7, 4.0, 0, 1.8, s)
    for e in (-1, 1):
        m.block(F, e * 2.2 - .12, e * 2.2 + .12, CP.FOOT, 3.7, 1.4, 1.7, s)
    m.ledge(F, -4.7, 4.6, 5.0, .3, 0, .2, s)
    m.ledge(F, -4.7, 4.6, 10.3, .4, 0, .35, s)
    slab(m, F, Polygon([(-4.7, CP.FOOT), (4.6, CP.FOOT), (4.6, 10.8), (0, 14.4), (-4.7, 10.8)]), holes, .35, s, body=.8)
    u, v, r, k = 11.6, 0.0, 1.2, math.sqrt(2)
    m.lathe((u, v, 0), [(1.7 * k, 13.2), (r * k, 14.6)], 4, SLATE, True, math.pi / 4)
    for d in SIDES:
        W = Frame((u + d[0] * r, v + d[1] * r, 0), (*d, 0))
        m.relief(W, box(-r, 14.4, r, 17.4), -.3, -.28, DARK, sides=False)
        for y in np.arange(14.7, 17.2, .42):
            m.strip(W, -r, r, [(-.28, y + .3), (.02, y)], SLATE)
    m.lathe((u, v, 0), [((r + .35) * k, 17.4), (r * .7 * k, 18.3), (.05, 22.0)], 4, SLATE, True, math.pi / 4)
    cross_on(m, u, v, 21.8, 1.2)


# --- Notre-Dame-de-la-Compassion ----------------------------------------------------------------------------------------------------------------------------------------

def compassion(m, plans):
    """The chapel where a son of Louis-Philippe died in 1842, rebuilt a hundred metres away in 1974: a small cross of barrel vaults, every end a round gable full of carving."""
    whole = shapely.union_all(list(plans.values())).buffer(.3, join_style="mitre").buffer(-.25, join_style="mitre")
    s, foot = STONE, CP.FOOT
    o = np.array([1.6, 0.0, 0.0])

    def blank(a, b, under, top, n):
        F, l = between(a, b)
        c = (a + b) / 2
        if c[0] > 9.5 or abs(c[1]) > 6.8:                                                               # the ends have their own
            return
        wall(m, F, 0, box(-l / 2 - .02, foot, l / 2 + .02, top), [], .3, s)
        m.ledge(F, -l / 2, l / 2, .9, .3, 0, .14, s)
        m.ledge(F, -l / 2, l / 2, top - .3, .3, 0, .2, s)
    west = box(-7.0, -2.6, -1.5, 2.6)
    CP.shell(m, [(box(-1.6, -7.0, 4.8, 7.0), 4.0, None, blank), (box(-1.6, -3.3, 9.7, 3.3), 4.0, None, blank), (west, 3.8, None, blank)], .1)
    for way, l0, l1, half, crown in (((1, 0), 0, 8.1, 3.3, 7.0), ((0, 1), 0, 7.0, 3.2, 7.0), ((0, -1), 0, 7.0, 3.2, 7.0), ((-1, 0), 0, 8.6, 2.6, 6.3)):
        barrel(m, o[:2], way, half, 4.0, crown, l0, l1, LEAD)
        d = np.array([*way, 0.0])
        F = Frame(o + d * (l1 + .15), d)
        rise = (crown - 4.0) / half
        t = np.linspace(0, math.pi, 21)
        arc = lambda r: np.column_stack([r * np.cos(t), 4.0 + r * rise * np.sin(t)])
        end = Polygon([(half + .35, foot), *arc(half + .35), (-half - .35, foot)]).buffer(0)
        inside = Polygon([(half - .75, foot), *arc(half - .75), (-half + .75, foot)]).buffer(0)
        front = way == (1, 0)
        holes, B = [], F.moved(0, 0, -.55)
        if front:
            holes.append(rose_window(m, B, 0, 5.05, 1.12, s))
            q = round_top(1.7, 3.5, 0, .25, 6)
            m.relief(B, q, -.3, -.28, GREEN, sides=False)
            m.block(B, -.03, .03, .25, 3.6, -.28, -.24, DARK)
            for e in (-1, 1):
                m.relief(B, box(e * .42 - .3, .5, e * .42 + .3, 1.3), -.28, -.24, GREEN)
                m.relief(B, round_top(.6, 1.6, e * .42, 1.5, 4).difference(round_top(.4, 1.4, e * .42, 1.6, 4)), -.28, -.24, GREEN)
                column(m, B.at([e * 1.2, .25], .25), .17, 3.3, s)
                m.block(B, *sorted((e * .85, e * 1.55)), 3.55, 3.8, 0, .5, s)
            m.block(B, -1.5, 1.5, 3.8, 4.0, 0, .45, s)
            cross_of_stone(m, B, 0, 4.0, .9, .4)
            holes.append(q)
        elif way[1]:
            for x, h in ((-1.45, 2.4), (0, 3.2), (1.45, 2.4)):
                holes.append(bay(m, B, 1.1, 0, h, x, 2.1, 2, 0, .3, "lights", s, .1, round_=True, bar=.05))
            for x in (-.72, .72):
                column(m, B.at([x, 2.1], .08), .1, 1.9, s)
        wall(m, B, 0, inside, holes, .3, s)
        m.relief(F, end.difference(inside), -.55, 0, s, back=True)
        ring = Polygon([*arc(half + .55), *arc(half - .02)[::-1]]).buffer(0)
        m.relief(F, ring, -.7, .14, s, back=True)
        for a in np.linspace(.18, math.pi - .18, 15):                                                  # crosses in rings all along the arch
            c = np.array([(half - .36) * math.cos(a), 4.0 + (half - .36) * rise * math.sin(a)])
            m.relief(F, disc(*c, .25, 4).difference(disc(*c, .17, 4)), 0, .07, s)
            m.buds(F.at(c, .02), (.11, .11, .11), s)
        for e in (-1, 1):
            column(m, F.at([e * (half - .1), .9], .18), .2, 3.0, s)
            m.block(F, *sorted((e * (half - .45), e * (half + .35))), 3.85, 4.1, -.1, .45, s)
            m.block(F, *sorted((e * (half - .55), e * (half + .4))), foot, .9, -.3, .45, s)
    # The apse, and small arches over the windows in the sides.
    c = (-7.4, -.1, 0)
    a = np.linspace(0, math.pi / 2, 6)
    m.lathe(c, [(2.5, foot), (2.5, 3.7), (2.7, 3.8), (2.7, 4.1), *zip(2.5 * np.cos(a), 4.1 + 1.8 * np.sin(a))], 14, s)
    m.lathe(c, [*zip(2.56 * np.cos(a), 4.12 + 1.82 * np.sin(a))], 14, LEAD)
    for u, half in ((7.2, 1.5), (-3.8, 1.5)):
        for e in (-1, 1):
            F = Frame((u, e * (3.45 if u > 0 else 2.8), 0), (0, e, 0))
            q = bay(m, F, .95, 0, 2.2, 0, 2.3, 1, 0, .25, "lights", s, .1, round_=True)
            t = np.linspace(0, math.pi, 13)
            g = Polygon([(half, foot), *np.column_stack([half * np.cos(t), 3.9 + 1.45 * np.sin(t)]), (-half, foot)])
            wall(m, F, 0, g, [q], .25, s)
            m.relief(F, g, -.8, 0, s, front=False)
            m.relief(F, Polygon([*np.column_stack([(half + .2) * np.cos(t), 3.9 + 1.65 * np.sin(t)]), *np.column_stack([(half - .2) * np.cos(t), 3.9 + 1.25 * np.sin(t)])[::-1]]).buffer(0), -.8, .14, s, back=True)
            barrel(m, (u, 0), (0, e), half, 3.9, 5.35, 0, 3.0 if u > 0 else 2.6, LEAD, 10)
    m.lathe((1.8, 0, 0), [(1.0, 6.8), (1.0, 7.4), (.5, 7.7), (.35, 8.2), (.5, 8.4)], 8, s)
    m.relief(Frame((1.8, 0, 0), (1, 0, 0)), shapely.union_all([box(-.14, 8.3, .14, 10.4), box(-.62, 9.4, .62, 9.68)]), -.14, .14, s, back=True)
    F = Frame((9.9, 0, 0), (1, 0, 0))
    stairs_(m, F, 1.4, .25, .8, 2, s)
    return whole


def rose_window(m, F, x, y, r, finish=STONE, n=8, deep=.3):
    """A round window with lobes. Returns its hole."""
    q = shapely.union_all([disc(x + r * .66 * math.cos(a), y + r * .66 * math.sin(a), r * .34, 4) for a in np.arange(n) * 2 * math.pi / n] + [disc(x, y, r * .36, 5)])
    whole = disc(x, y, r, 7)
    m.relief(F, whole, -deep, -deep + .02, GLASS, sides=False)
    m.relief(F, whole.difference(q), -deep + .02, -deep + .14, finish)
    m.relief(F, disc(x, y, r + .22, 7).difference(whole), 0, .12, finish)
    return whole


# --- Notre-Dame-de-Consolation, in memory of the fire at the Bazar de la Charité ------------------------------------------------------------------------------------------

def consolation(m):
    F, s = Frame((8.7, 0, 0), (1, 0, 0)), STONE
    w = 5.6
    niche_ = round_top(5.0, 7.6, 0, 4.4, 9)
    door = FR_door(m, F.moved(0, 0, -.8), 0, 2.3, 4.4, 3.8, s, CLAY)
    for x in (-.58, .58):
        for y in (5.3, 6.4, 7.4):
            m.relief(F.moved(0, 0, -1.1), disc(x, y, .36, 5).difference(disc(x, y, .24, 5)), 0, .06, CLAY)
    m.relief(F, niche_.difference(door), -.8, -.78, s, sides=False)
    m.relief(F.moved(0, 0, -.8), box(-1.6, 4.4, 1.6, 8.9).difference(door.buffer(.1, join_style="mitre")), 0, .2, s)
    m.ledge(F.moved(0, 0, -.8), -1.8, 1.8, 8.8, .3, 0, .35, s)
    fan = round_top(2.6, 2.6, 0, 9.1, 8).intersection(box(-9, 9.2, 9, 20))
    m.relief(F.moved(0, 0, -.8), fan, .02, .05, DARK, sides=False)
    for a in np.linspace(.15, math.pi - .15, 9):
        m.relief(F.moved(0, 0, -.8), LineString([(0, 9.25), (1.25 * math.cos(a), 9.25 + 1.45 * math.sin(a))]).buffer(.04), .05, .1, STONE)
    m.relief(F, arch_ring(5.0, 7.6, 0, 4.4, .5), 0, .12, s)
    m.buds(F.at([[0, 12.2], [0, 11.8]], .15), (.34, .3, .4), s)
    crypt = FR_door(m, F, 0, 1.7, -.2, 2.9, s, IRON, trim=.3)
    slab(m, F, box(-w, CP.FOOT, w, 13.0), [niche_, crypt], .8, s, body=1.0)
    for y in np.arange(.2, 4.2, .62):                                                                   # the lower storey in courses
        for e in (-1, 1):
            m.block(F, *sorted((e * 1.6, e * w)), y, y + .5, 0, .10, s)
    m.ledge(F, -w - .1, w + .1, 4.0, .45, 0, .45, s)
    for e in (-1, 1):
        for x in (2.95, 4.75):
            m.block(F, e * x - .55, e * x + .55, 4.4, 5.5, 0, 1.15, s)
            pillar(m, F.at([e * x, 5.5], .6), .36, 6.0, s, "corinthian", False)
        x = e * 3.85
        m.buds(F.at(np.column_stack([np.full(9, x), np.linspace(6.2, 10.9, 9)]), .08), (.17, .12, .26), s)
        m.block(F, *sorted((e * 2.4, e * w)), 11.5, 12.9, -.2, 1.05, s)
        m.ledge(F, *sorted((e * 2.4, e * (w + .1))), 12.5, .4, 1.05, .4, s)
        a, b = sorted((e * 2.2, e * 5.6))
        for i in range(12):                                                                             # the stairs down on both sides
            m.block(F, *sorted((e * (1.7 + i * .36), e * (1.7 + (i + 1) * .36))), CP.FOOT, 4.2 - (i + 1) * .33, 1.1, 2.6, s)
        m.relief(F.moved(0, 0, 2.7), Polygon([(e * 1.7, 4.2), (e * 6.0, .3), (e * 6.0, 1.3), (e * 1.7, 5.2)]).buffer(0), -.2, 0, s, back=True)
        figures.put(m, F, "seated_gown", e * 1.35, 13.0, .75, 2.0, s, turn=e * 30, flip=e > 0, version="light")
        m.relief(F, Polygon([(0, 13.0), (e * (w + .1), 13.0), (0, 15.8)]).buffer(0), -.9, -.0, s)
        coping(m, F, (e * (w + .5), 12.85), (0, 15.8), 0, .9, 1.5, s, high=.42)
    m.block(F, -1.7, 1.7, 3.9, 4.2, .4, 2.7, s)
    m.block(F, -1.7, 1.7, 4.2, 5.2, 2.5, 2.7, s)
    m.buds(F.at([[-.7, 4.5], [0, 4.7], [.7, 4.5]], 2.75), (.4, .12, .3), s)
    m.block(F, -2.4, 2.4, 11.9, 12.8, -.2, .5, s)
    FR.letters(m, F, "A NOTRE DAME DE CONSOLATION", 0, 12.3, .22, .5, .04, .12, DARK, gap=.12, wide=.7)
    m.relief(F, Point(0, 14.1).buffer(.62, quad_segs=5), 0, .5, FR.CREAM)
    m.relief(F, Point(0, 14.1).buffer(.85, quad_segs=5).difference(Point(0, 14.1).buffer(.62, quad_segs=5)), 0, .6, s)
    cross_of_stone(m, F, 0, 16.2, 1.9, .6)
    m.buds(F.at([0, 17.1], .5), (.3, .2, .4), s)
    figures.put(m, Frame((2.0, 0, 0), (1, 0, 0)), "madonna", 0, 26.0, 0, 3.0, GOLD, version="light")


# --- The crematorium of Père-Lachaise, and the columbarium around it ------------------------------------------------------------------------------------------------------

def crema(m, plans):
    """Formigé, 1889 to 1908: white stone and grey by turns, half domes around a dome with golden palms, two chimneys."""
    whole = shapely.union_all(list(plans.values())).buffer(.2, join_style="mitre").buffer(-.15, join_style="mitre")
    a, b, foot = TRAVERTINE, WALL_GREY, CP.FOOT
    u0, v0 = -4.0, 0.0
    wide = box(0.4, -10.6, 8.4, 10.6)
    nave, low = box(-3.0, -5.6, 10.6, 5.6), whole.difference(shapely.union_all([box(-3.0, -5.6, 11, 5.6), wide])).buffer(-.35, join_style="mitre").buffer(.35, join_style="mitre")

    def front(F, w, eave, tip, holes, out=0.0):
        shape = Polygon([(-w, foot), (w, foot), (w, eave), (0, tip), (-w, eave)])
        striped(m, F, shape, holes, foot, tip + .6, .62, a, b)
        for e in (-1, 1):
            coping(m, F, (e * (w + .3), eave - .3), (0, tip - .05), 0, .7, .5, a, high=.36)
            for t in np.linspace(.06, .94, max(int(w / .55), 3)):
                x, y = e * w * (1 - t), eave - .75 + (tip - eave) * t
                m.block(F, x - .11, x + .11, y, y + .35, 0, .34, a)

    def side(p, q, under, top, n):
        F, l = between(p, q)
        c = (p + q) / 2
        if under is None and (abs(n[0]) > .9 and c[0] > 9.8 and l > 8 or abs(n[1]) > .9 and abs(c[1]) > 10.3 and abs(c[0] - 4.4) < 1):
            return
        holes = []
        if under is None and l > 5:
            for x in ((-1.35, 0, 1.35) if abs(n[1]) > .9 and c[0] > 0 else (0,)):
                holes.append(bay(m, F, .95 if len(holes) or l < 9 else .95, 0, 5.4 if abs(n[1]) > .9 and c[0] > 0 else 2.4, x, 5.0, 1, 0, .4, "lights", a, .12, round_=True))
        shape = box(-l / 2 - .02, foot if under is None else under, l / 2 + .02, top)
        striped(m, F, shape, holes, foot, top, .62, a, b)
        m.ledge(F, -l / 2, l / 2, top - .4, .4, 0, .35, a)
        if under is None:
            m.block(F, -l / 2, l / 2, foot, 1.5, -.1, .22, a)
            m.ledge(F, -l / 2, l / 2, 1.5, .3, 0, .3, a)
    CP.shell(m, [(nave, 13.8, None, side), (wide, 12.0, None, side), (low, 10.6, None, side)], .1)
    LV.flat(m, low, 10.6)
    CP.tent(m, (0, v0), (10.7, v0), 5.7, 13.85, 15.8, LEAD)
    for e in (-1, 1):
        CP.tent(m, (4.4, 0), (4.4, e * 10.7), 4.1, 12.05, 13.5, LEAD)
        F = Frame((4.4, e * 10.7, 0), (0, e, 0))
        q = [bay(m, F, 1.0, 0, 5.2 + (.8 if x == 0 else 0), x, 4.6, 1, 0, .4, "lights", a, .14, round_=True) for x in (-1.4, 0, 1.4)]
        front(F, 4.05, 12.1, 13.6, q)
        m.block(F, -4.1, 4.1, foot, 1.5, -.1, .22, a)
    # The front: three doors between four columns under a long beam, and above it a round field with two mourners.
    F = Frame((10.75, 0, 0), (1, 0, 0))
    holes = []
    for x in (-2.0, 0, 2.0):
        q = round_top(1.35, 7.6, x, 1.7, 6)
        holes.append(q)
        m.relief(F, q, -.9, -.86, DARK, sides=False)
        m.block(F, x - .66, x + .66, 1.7, 6.0, -.86, -.72, IRON)
        for y in np.arange(2.2, 6.0, .9):
            m.block(F, x - .6, x + .6, y, y + .06, -.72, -.66, DARK)
        m.block(F, x - .67, x + .67, 6.0, 6.35, -.86, -.4, a)
    for x in (-3.0, -1.0, 1.0, 3.0):
        m.block(F, x - .42, x + .42, .9, 2.0, -.2, .75, a)
        pillar(m, F.at([x, 2.0], .3), .34, 6.4, a, "corinthian", False)
    m.block(F, -3.7, 3.7, 8.4, 8.9, -.8, .75, a)
    m.relief(F, shapely.union_all([arch_ring(1.35, 7.6, x, 1.7, .3) for x in (-2, 0, 2)]), 0, .2, a)
    m.block(F, -3.9, 3.9, 9.6, 10.0, -.1, .95, a)
    m.ledge(F, -4.0, 4.0, 10.0, .35, 0, 1.15, a)
    for x in np.arange(-3.7, 3.8, .62):
        m.block(F, x - .12, x + .12, 9.2, 9.6, 0, .7, a)
    field = round_top(5.2, 2.7, 0, 10.4, 9)
    holes.append(field)
    m.relief(F, field, -.5, -.46, a, sides=False)
    for e in (-1, 1):
        figures.put(m, F, "seated_gown", e * 1.35, 10.45, -.25, 1.9, a, turn=e * 55, flip=e > 0, version="light")
        m.buds(F.at([[e * .4, 11.0], [e * .45, 11.6], [e * 2.1, 10.8]], -.2), (.3, .2, .34), a)
    m.buds(F.at([0, 11.5], -.25), (.42, .24, .7), a)
    for t in np.linspace(.08, math.pi - .08, 15):
        m.relief(F, LineString([(2.7 * math.cos(t), 10.5 + 2.7 * math.sin(t)), (3.35 * math.cos(t), 10.5 + 3.35 * math.sin(t))]).buffer(.20, cap_style="flat"), 0, .08, b if int(round(t * 5)) % 2 else a)
    front(F, 5.65, 13.9, 15.9, holes)
    for e in (-1, 1):
        for x in (7.8,):
            m.relief(F.moved(0, 0, -2.3), round_top(.5, 1.2, e * x, 8.4, 3), 0, .04, DARK, sides=False)
    for i in range(10):
        d = .42 * (10 - i)
        m.block(F, -3.9 - d * .5, 3.9 + d * .5, foot, .17 * (i + 1), 0, .8 + d, a)
    # Half domes around the drum, the dome, and what stands on it.
    t = np.linspace(0, math.pi / 2, 7)
    for d in ((0, 1), (0, -1), (-1, 0)):
        c = (u0 + d[0] * 5.6, v0 + d[1] * 5.6, 0)
        m.lathe(c, [(3.4, 10.4), (3.4, 11.6), (3.6, 11.7), *zip(3.5 * np.cos(t), 11.8 + 3.3 * np.sin(t))], 20, LEAD)
    m.lathe((u0, v0, 0), [(6.6, 13.0), (6.6, 16.4), (6.95, 16.5), (6.95, 16.9), (6.5, 17.0)], 32, a)
    shell_ = [(6.4 * math.cos(k), 17.0 + 5.4 * math.sin(k)) for k in np.linspace(0, 1.42, 9)]
    m.lathe((u0, v0, 0), [*shell_, (0, 22.5)], 32, LEAD)
    for k in range(16):
        g = 2 * math.pi * k / 16
        d, r_ = np.array([math.cos(g), math.sin(g), 0]), np.array([-math.sin(g), math.cos(g), 0])
        W = Frame(np.array([u0, v0, 0]) + d * 6.75, d)
        if k % 2 == 0:
            q = round_top(.8, 1.9, 0, 15.6, 4)
            m.block(W, -.75, .75, 15.0, 17.9, -.9, 0, a)
            m.block(W, -.9, .9, 17.9, 18.2, -.9, .16, a)
            m.relief(W, q, .01, .04, GLASS, sides=False)
            m.relief(W, q.buffer(.14).difference(q), 0, .08, a)
        for (p0, z0), (p1, z1) in zip(shell_[2:-1:1], shell_[3:]):                                     # golden cords and palms
            n = np.array([d[0] * (z1 - z0), d[1] * (z1 - z0), p0 - p1])
            n /= np.linalg.norm(n)
            x0, x1 = np.array([u0, v0, 0]) + d * p0 + UP * z0 + n * .1, np.array([u0, v0, 0]) + d * p1 + UP * z1 + n * .1
            if k % 2:
                m.quads([[x0 - r_ * .13, x0 + r_ * .13, x1 + r_ * .13, x1 - r_ * .13]], [n], GOLD)
        if k % 2 == 0:
            (p0, z0), (p1, z1) = shell_[3], shell_[6]
            x0, x1 = np.array([u0, v0, 0]) + d * p0 + UP * z0, np.array([u0, v0, 0]) + d * p1 + UP * z1
            up = (x1 - x0) / np.linalg.norm(x1 - x0)
            n = np.cross(r_, up)
            n = n if n[2] > 0 else -n
            x0 = x0 + n * .22
            for h, l in ((.1, .75), (.5, .95), (.95, .9), (1.4, .7), (1.85, .45)):
                for e in (-1, 1):
                    q0 = x0 + up * h
                    q1 = q0 + r_ * e * l + up * l * .7
                    m.quads([[q0 - up * .13, q1, q0 + up * .16, q0]], [n], GOLD)
            m.quads([[x0 - r_ * .07, x0 + r_ * .07, x0 + r_ * .05 + up * 2.7, x0 - r_ * .05 + up * 2.7]], [n], GOLD)
    m.lathe((u0, v0, 0), [(1.3, 22.1), (1.3, 22.6), (.7, 22.8), (.55, 23.4), (.75, 23.9), (.35, 24.4), (.12, 25.0), (0, 25.1)], 10, GOLD)
    for v in (-4.6, 4.6):
        m.lathe((-9.0, v, 0), [(1.0, 10.4), (1.0, 12.4), (.72, 12.7), (.6, 18.6), (.85, 18.8), (.85, 19.4), (.62, 19.6), (.62, 20.0), (.5, 20.0), (.5, 19.4)], 12, a)
        m.lathe((-9.0, v, 0), [(.74, 19.0), (.80, 19.9), (.74, 20.1), (0, 19.7)], 12, DARK)
    return whole


def columbarium(m, plans):
    """Four arcades around the crematorium, with the urns behind their columns."""
    a = TRAVERTINE
    whole = shapely.union_all(list(plans.values()))
    for g in plans.values():
        g = g.buffer(.1, join_style="mitre").buffer(-.1, join_style="mitre").simplify(.25)

        def side(p, q, under, top, n):
            F, l = between(p, q)
            k = max(int(l / 2.7), 1)
            if (p + q)[:2] @ n[:2] > 0 and l > 7:                                                          # outside: the plates lie open on the wall
                for x in np.arange(-l / 2 + .6, l / 2 - .5, 1.3):
                    m.block(F, x - .03, x + .03, .5, 4.9, 0, .03, DARK)
                for y in np.arange(.9, 5.0, .8):
                    m.block(F, -l / 2 + .6, l / 2 - .6, y - .03, y + .03, 0, .03, DARK)
                wall(m, F, 0, box(-l / 2 - .02, CP.FOOT, l / 2 + .02, top), [], .9, a)
                m.ledge(F, -l / 2, l / 2, top - .45, .45, 0, .4, a)
                return
            holes = []
            for i in range(k if l > 2.5 else 0):
                x = (i + .5) * l / k - l / 2
                w = l / k - .75
                h = round_top(w, 4.6, x, .5, 4)
                holes.append(h)
                m.relief(F, h, -1.0, -.98, WALL_GREY, sides=False)
                for r in range(5):                                                                      # rows of small plates before the urns
                    m.block(F, x - w / 2, x + w / 2, 1.1 + r * .75, 1.14 + r * .75, -.98, -.93, DARK)
                for c in (1, 2):
                    m.block(F, x - w / 2 + c * w / 3 - .02, x - w / 2 + c * w / 3 + .02, .5, 4.6, -.98, -.93, DARK)
                m.relief(F, arch_ring(w, 4.6, x, .5, .22), 0, .1, a)
            for i in range(k + 1 if l > 2.5 else 0):
                x = min(max(i * l / k - l / 2, -l / 2 + .3), l / 2 - .3)
                m.lathe(F.at([x, 0], .06), [(.3, .5), (.3, .7), (.2, .8), (.17, 3.1), (.3, 3.4), (.3, 3.6)], 8, a)
            wall(m, F, 0, box(-l / 2 - .02, CP.FOOT, l / 2 + .02, top), holes, .9, a)
            m.ledge(F, -l / 2, l / 2, top - .45, .45, 0, .4, a)
            m.ledge(F, -l / 2, l / 2, .2, .3, 0, .15, a)
        CP.shell(m, [(g, 6.0, None, side)], .1)
        LV.roof(m, g, [(2.8, 7.7)], 6.0)
    return whole


WALL_GREY = CONCRETE                                                                                          # the darker courses


# --- The chapel of Père-Lachaise -------------------------------------------------------------------------------------------------------------------------------------------

def chapelle(m, plans):
    """Godde, 1823: four plain walls, a frieze of tooth and gap, a door."""
    s, w, l = STONE, 5.0, 9.4
    whole = shapely.union_all(list(plans.values())).buffer(.2, join_style="mitre").buffer(-.15, join_style="mitre")
    for d in SIDES:
        half, far = (w, l) if d[0] else (l, w)
        F = Frame((d[0] * far, d[1] * far, 0), (*d, 0))
        holes = []
        if d == (1, 0):
            holes.append(FR_door(m, F, 0, 2.3, 1.2, 5.2, s, GREEN, trim=.4, deep=.6))
            m.block(F, -1.7, 1.7, 7.6, 7.9, 0, .25, s)
            m.ledge(F, -1.95, 1.95, 7.9, .35, 0, .55, s)
            for i in range(7):
                m.block(F, -3.4 - (7 - i) * .15, 3.4 + (7 - i) * .15, CP.FOOT, .17 * (i + 1), 0, .5 + .36 * (7 - i), s)
        wall(m, F, 0, box(-half, CP.FOOT, half, 12.0), holes, .6, s)
        m.block(F, -half - .1, half + .1, CP.FOOT, 1.2, -.2, .16, s)
        for e in (-1, 1):
            m.block(F, *sorted((e * (half - 1.0), e * (half + .12))), 1.2, 9.2, 0, .14, s)
            m.block(F, *sorted((e * (half - 1.1), e * (half + .2))), 9.2, 9.6, 0, .24, s)
            m.ledge(F, *sorted((e * (half - 1.15), e * (half + .25))), 9.5, .25, 0, .34, s)
        m.block(F, -half - .1, half + .1, 9.75, 10.35, 0, .12, s)
        m.block(F, -half - .15, half + .15, 10.35, 10.5, 0, .2, s)
        n = int(half / .85)
        for i in range(-n, n + 1):
            x = i * half / (n + .15)
            for q in (-.17, 0, .17):
                m.block(F, x + q - .06, x + q + .06, 10.5, 11.4, 0, .16, s)
            m.block(F, x - .26, x + .26, 11.6, 11.85, 0, .75, s)
            m.block(F, x - .24, x + .24, 10.22, 10.35, 0, .2, s)
        m.block(F, -half - .8, half + .8, 11.85, 12.15, -.3, .85, s)
        if d[0]:
            m.relief(F, Polygon([(-w, 12.1), (w, 12.1), (0, 13.8)]), -.3, .05, s)
            for e in (-1, 1):
                coping(m, F, (e * (w + .85), 12.12), (0, 13.95), 0, .4, .85, s, high=.34)
                for t in np.linspace(.1, .9, 5):
                    m.block(F, e * w * (1 - t) - .22, e * w * (1 - t) + .22, 11.95 + 1.8 * t, 12.15 + 1.8 * t, 0, .7, s)
    CP.tent(m, (0, 0), (l, 0), w + .9, 12.15, 14.2, SLATE)
    CP.tent(m, (0, 0), (-l, 0), w + .9, 12.15, 14.2, SLATE)
    m.relief(Frame((l - .1, 0, 0), (1, 0, 0)), shapely.union_all([box(-.14, 14.0, .14, 16.4), box(-.85, 15.3, .85, 15.58)]), -.3, 0, s, back=True)
    return whole


# --- Saint-Louis of Vincennes ---------------------------------------------------------------------------------------------------------------------------------------------

def louis_window(m, F, y, s=CONCRETE):
    """A great round-headed window of cast concrete: a cross of five wheels, and rows of holes below it."""
    w, h = 7.8, 9.0
    q = round_top(w, h, 0, y, 10)
    m.relief(F, q, -.5, -.48, SM.AZURE, sides=False)
    holes, c = [], np.array([0, y + 5.4])
    for dx, dy, r in ((0, 0, 1.25), (0, 2.45, .95), (0, -2.45, 1.0), (-2.4, 0, .95), (2.4, 0, .95)):
        p = c + [dx, dy]
        holes += [disc(p[0] + r * .62 * math.cos(a), p[1] + r * .62 * math.sin(a), r * .20, 3) for a in np.arange(8) * math.pi / 4] + [disc(*p, r * .26, 4)]
        m.relief(F, disc(*p, r + .16, 7).difference(disc(*p, r, 7)), -.32, -.1, s)
    for x in (-3.3, -2.5, -1.7, 1.7, 2.5, 3.3):
        for yy in np.arange(y + .5, y + (3.7 if abs(x) > 2 else 2.9), .42):
            holes += [disc(x - .13, yy, .09, 2), disc(x + .13, yy, .09, 2)]
    m.relief(F, q.difference(shapely.union_all(holes)), -.46, -.32, s)
    m.relief(F, arch_ring(w, h, 0, y, .95), 0, .10, BRICK)
    m.ledge(F, -w / 2 - .3, w / 2 + .3, y - .35, .35, 0, .2, s)
    return q


def louis_ends(m, F, w, low, high, st, finish):
    foot = CP.FOOT if low is None else low
    holes = [louis_window(m, F, 6.6)] if low is None else []
    wall(m, F, 0, box(-w, foot, w, high), holes, .5, finish)


def louis(m, F, w, walls, ridge, st, finish):
    """Droz and Marrast, 1914 to 1924: rubble and brick, a wide round window, a hood like a shell over a red door."""
    big = louis_window(m, F, 7.2)
    door = FR_door(m, F, 0, 2.6, .9, 4.0, STONE, SCARLET, trim=.45, deep=.5)
    for y in np.arange(1.5, 4.8, 1.1):
        m.block(F, -1.2, 1.2, y, y + .1, -.5, -.44, DARK)
    slab(m, F, Polygon([(-w, CP.FOOT), (w, CP.FOOT), (w, walls), (0, ridge + .1), (-w, walls)]), [big, door], .5, finish, body=.6)
    for e in (-1, 1):
        coping(m, F, (e * (w + .2), walls - .1), (0, ridge + .2), 0, .6, .12, LEAD, high=.16)
        m.relief(F, box(*sorted((e * 1.9, e * 4.2))[:1], 1.9, max(e * 1.9, e * 4.2), 5.2), 0, .04, SM.CLAY)
        m.relief(F, box(*sorted((e * 2.1, e * 4.0))[:1], 2.1, max(e * 2.1, e * 4.0), 5.0), .04, .06, FR.CREAM)
        m.buds(F.at(np.column_stack([e * np.array([2.6, 3.1, 3.5, 2.8, 3.3]), [3.0, 3.6, 2.8, 4.3, 4.5]]), .05), (.28, .04, .42), SM.CLAY)
        for y in np.arange(.4, 6.0, 1.3):
            m.relief(F, box(*sorted((e * 4.4, e * w))[:1], y, max(e * 4.4, e * w), y + .55), 0, .04, BRICK)
    t = np.linspace(-math.pi / 2, math.pi / 2, 13)                                                       # the hood
    rim = [np.array([5.4 * math.sin(a), 6.0 + .0 * a, 3.3 * math.cos(a)]) for a in t]
    for p, q in zip(rim[:-1], rim[1:]):
        P_, Q_ = F.at(p[:2], p[2]), F.at(q[:2], q[2])
        top, mid = F.at([0, 7.0], .0), F.at([0, 6.5], .3)
        plane(m, np.array([P_ + UP * .3, Q_ + UP * .3, top]), LEAD)
        m.quads([[P_, Q_, Q_ + UP * .3, P_ + UP * .3]], [((P_ + Q_) / 2 - F.at([0, 6.0], 0)) / 4], CONCRETE)
        k = np.cross(Q_ - P_, mid - P_)
        k = k / np.linalg.norm(k) * (-1 if k[2] > 0 else 1)
        m.add([[P_, Q_, mid]], [[k] * 3], OCHRE_)
    for i in range(6):
        m.block(F, -2.6 - (6 - i) * .32, 2.6 + (6 - i) * .32, CP.FOOT, .15 * (i + 1), 0, .7 + (6 - i) * .36, STONE)


def louis_tower(m, u, v, r):
    s = BRICK
    for d in SIDES:
        W = Frame((u + d[0] * r, v + d[1] * r, 0), (*d, 0))
        holes = []
        for x in (-1.3, 0, 1.3):
            q = round_top(.85, 5.2, x, 31.4, 4)
            holes.append(q)
            m.relief(W, q, -.6, -.58, DARK, sides=False)
            for y in np.arange(31.8, 36.2, .8):
                m.strip(W, x - .42, x + .42, [(-.58, y + .5), (-.1, y)], CONCRETE)
        for x in (-.5, .5):
            q = round_top(.36, 3.4, x, 12.0, 3)
            holes.append(q)
            m.relief(W, q, -.4, -.38, DARK, sides=False)
        wall(m, W, 0, Polygon([(-r, CP.FOOT), (r, CP.FOOT), (r, 36.6), (r - .7, 40.0), (-r + .7, 40.0), (-r, 36.6)]), holes, .6, s)
        m.relief(W, box(-1.15, 17.6, 1.15, 19.9), 0, .08, CONCRETE)
        station_clock(m, 0, 18.75, .16, .9, W)
        for x in (-.32, .32):
            m.relief(W.moved(0, 0, -.55), round_top(.4, .8, x, 38.4, 3), 0, .04, DARK, sides=False)
    k = math.sqrt(2)
    m.lathe((u, v, 0), [((r - .02) * k, 36.6), ((r - .72) * k, 40.0)], 4, s, True, math.pi / 4)
    m.lathe((u, v, 0), [((r - .5) * k, 40.0), ((r - .5) * k, 40.3), (.06, 47.0)], 4, CONCRETE, True, math.pi / 4)
    cross_on(m, u, v, 46.8, 2.0)


def louis_middle(m):
    """The low eight-sided tower over the crossing."""
    t = math.pi / 8
    m.lathe((0, 0, 0), [(7.7, 15.0), (7.7, 24.0), (8.1, 24.1), (8.1, 24.5)], 8, ROCK, True, t)
    m.lathe((0, 0, 0), [(8.2, 24.5), (.2, 27.2)], 8, TILE, True, t)
    for k in range(8):
        a = k * math.pi / 4
        d = np.array([math.cos(a), math.sin(a), 0])
        W = Frame(d * 7.7 * math.cos(t), d)
        for x in (-1.6, 0, 1.6):
            q = round_top(.9, 1.9, x, 21.4, 4)
            m.relief(W, q, .01, .04, GLASS, sides=False)
            m.relief(W, q.buffer(.2).difference(q), 0, .08, BRICK)


# --- Notre-Dame-du-Liban -----------------------------------------------------------------------------------------------------------------------------------------------------

def liban(m):
    fleche(m, -15.6, 0.0, .9, 28.0, 30.8, 38.0, LEAD, 8)
    for u in (-12.0,):
        pass
    # The round end shows from Rue d'Ulm: crosses of iron between its windows.
    for a in np.radians((160, 200)):
        d = np.array([math.cos(a), math.sin(a), 0])
        W = Frame(np.array([-18.0, 0, 0]) + d * 6.35, d)
        m.block(W, -.07, .07, 17.6, 19.6, 0, .12, IRON)
        m.block(W, -.6, .6, 18.7, 18.85, 0, .12, IRON)


# --- Saint-Éphrem, the chapel of the Irish college -------------------------------------------------------------------------------------------------------------------------------

def ephrem(m):
    """Boscry, 1738: the front is one hollow, with a porch on two columns that bulges out of it."""
    F, s = Frame((9.2, .1, 0), (1, 0, 0)), STONE
    w, r, y = 4.2, 2.75, 8.9
    hollow = round_top(2 * r, y + r, 0, 0, 12).union(box(-r, CP.FOOT, r, .1))
    t = np.linspace(0, math.pi, 21)
    crown = np.column_stack([(r + .75) * np.cos(t), y + .5 + (r + .55) * np.sin(t)])
    shape = Polygon([(-w, CP.FOOT), (w, CP.FOOT), (w, y + .5), *crown, (-w, y + .5)]).buffer(0)
    slab(m, F, shape, [hollow], .4, s, body=1.2)
    # The hollow: half a cylinder with a quarter of a ball on it, a little flattened.
    a = np.linspace(-math.pi / 2, math.pi / 2, 13)
    deep = 1.9
    for p, q in zip(a[:-1], a[1:]):
        x0, z0, x1, z1 = r * math.sin(p), -deep * math.cos(p) - .3, r * math.sin(q), -deep * math.cos(q) - .3
        c = (p + q) / 2
        n = -math.sin(c) * F.r + math.cos(c) * F.n
        m.quads([F.at([[x0, CP.FOOT], [x1, CP.FOOT], [x1, y], [x0, y]], [z0, z1, z1, z0])], [n], s)
        for k, (g, h) in enumerate(zip(np.linspace(0, math.pi / 2, 7)[:-1], np.linspace(0, math.pi / 2, 7)[1:])):
            at = lambda e, f: ([r * math.sin(e) * math.cos(f), y + r * math.sin(f)], -deep * math.cos(e) * math.cos(f) - .3)
            v = [at(p, g), at(q, g), at(q, h), at(p, h)]
            f = (g + h) / 2
            m.quads([F.at([i[0] for i in v], [i[1] for i in v])], [-math.sin(c) * math.cos(f) * F.r - math.sin(f) * UP + math.cos(c) * math.cos(f) * F.n], s)
    for g in np.linspace(.35, 1.2, 4):                                                                   # rings in the vault
        ring = [([r * math.sin(e) * math.cos(g) * .985, y + r * math.sin(g) * .985], -deep * math.cos(e) * math.cos(g) * .97 - .28) for e in a]
        P = F.at([i[0] for i in ring], [i[1] for i in ring])
        monuments_pipe(m, P, .07, s)
    for e in (-1, 1):
        CPF = F
        Q.pilaster(m, F, e * 3.5, 0, y - .6, .55, .3, s)
        m.block(F, *sorted((e * (r + .02), e * (w + .1))), y - .6, y + .1, -.2, .34, s)
        m.ledge(F, *sorted((e * (r + .05), e * (w + .5))), y + .05, .5, 0, .65, s)
        for x in np.linspace(3.0, 4.2, 4):
            m.block(F, e * x - .1, e * x + .1, y - .18, y + .05, .3, .6, s)
    cor = LineString(np.column_stack([(r + .62) * np.cos(t), y + .5 + (r + .4) * np.sin(t)]))
    m.relief(F, cor.buffer(.24, cap_style="flat"), -1.2, .6, s, back=True)
    for b in np.linspace(.1, math.pi - .1, 21):
        c = np.array([(r + .3) * math.cos(b), y + .5 + (r + .1) * math.sin(b)])
        m.buds(F.at(c, .25), (.12, .3, .12), s)
    m.block(F, -.5, .5, y + r + .95, y + r + 1.4, -.8, .4, s)
    m.block(F, -.3, .3, y + r + 1.4, y + r + 1.8, -.6, .2, s)
    cross_of_stone(m, F, 0, y + r + 1.9, 2.0, -.06)
    # Door and porch.
    B = F.moved(0, 0, -deep - .1)
    FR_door(m, B.moved(0, 0, .45), 0, 1.7, .7, 4.0, s, BROWN, trim=.3, deep=.2)
    m.relief(B.moved(0, 0, .5), Polygon([(-1.35, 5.2), (1.35, 5.2), (0, 6.0)]), 0, .35, s)
    c = F.at([0, 0], -1.0)
    for e in (-1, 1):
        pillar(m, F.at([e * 1.5, .7], -.35), .27, 5.9, s, "ionic", False)
        m.block(F, e * 1.5 - .45, e * 1.5 + .45, CP.FOOT, .7, -.8, .1, s)
    m.lathe(F.at([0, 0], -1.4), [(0, 6.6), (1.95, 6.6), (2.0, 6.9), (2.25, 7.0), (2.25, 7.35), (2.05, 7.4), (2.0, 7.5), (0, 7.5)], 24, s)
    for e in (-1, 1):
        k = np.linspace(.3, 1.35, 6)
        for p, q in zip(k[:-1], k[1:]):
            at = lambda g: F.at([e * 1.95 * math.cos(g * .9), 0], -1.4 + 1.95 * math.sin(g * .9))
            h = lambda g: 7.4 + .5 + .75 * math.sin(g * 1.3)
            m.quads([[at(p) + UP * 7.4, at(q) + UP * 7.4, at(q) + UP * h(q), at(p) + UP * h(p)]], [F.n * .8 + F.r * e * .4], s)
    shield = shapely.transform(Point(0, 0).buffer(1, quad_segs=6), lambda q: q * [.62, .8] + [0, 8.45])
    m.relief(F, shield, -.2, .5, s, back=True)
    m.relief(F, shield.buffer(.16).difference(shield), -.2, .62, s, back=True)
    m.buds(F.at([0, 9.4], .4), (.3, .25, .25), s)
    for e in (-1, 1):
        figures.put(m, F, "putto", e * 1.05, 8.2, .3, 1.4, s, turn=e * 35, flip=e > 0, version="light")
    m.lathe(F.at([0, 0], -1.4), [(2.9, CP.FOOT), (2.9, .2), (2.55, .2), (2.55, .45), (2.2, .45), (2.2, .7), (0, .7)], 24, s)


from monuments_centre import pipe as _pipe  # noqa: E402


def monuments_pipe(m, points, r, finish):
    _pipe(m, points, r, finish, 5)


# --- The church of the Saints-Archanges, once the chapel of the college of Beauvais ------------------------------------------------------------------------------------------------------

def archanges(m, F, w, walls, ridge, st, finish):
    s = finish
    door = gate(m, F, 0, 4.6, 3.2, 7.0, 2, 0, 0, .1, 3.3, None, "", step=.45, finish=s, leaf=SCARLET, iron=False, leaves_=False)
    field = pointed(4.6 - 4 * min(4.6 * .085 + .12, 4.6 * .265 / 2), 3.2, 5.4, 0, .1).intersection(box(-3, 3.4, 3, 9))
    m.relief(F, field, -1.2, -1.14, MIMOSA, sides=False)
    for x, h in ((-.62, 1.5), (0, 1.75), (.62, 1.5)):
        figures.put(m, F, figures.one("church", int(3 + x * 5)), x, 3.45, -1.05, h, (AZURE, CLAY, AZURE)[int(round(x)) + 1], version="light")
    big = bay(m, F, 4.0, 4.0, 7.6, 0, 7.9, 4, 0, .6, "ringed", s, .35)
    eye = shapely.union_all([disc(a, 17.2 + b, .24, 4) for a, b in ((.2, 0), (-.2, 0), (0, .2), (0, -.2))])
    m.relief(F, eye, -.3, -.28, DARK, sides=False)
    m.relief(F, disc(0, 17.2, .72, 6).difference(disc(0, 17.2, .56, 6)), 0, .1, s)
    slab(m, F, Polygon([(-w, CP.FOOT), (w, CP.FOOT), (w, walls + .3), (0, ridge + .6), (-w, walls + .3)]), [door, big, eye], .6, s, body=.7)
    for e in (-1, 1):
        coping(m, F, (e * (w + .15), walls), (0, ridge + .5), 0, .7, .2, s, high=.3)
        pier(m, F, e * (w - .35), .5, CP.FOOT, 12.4, .8, s, stages=3)
        m.pinnacle(F.at([e * (w + .05), walls + .1], -.2), .5, 1.4, s)
    m.ledge(F, -w, w, 7.4, .35, 0, .3, s)
    for e in (-1, 1):
        m.ledge(F, *sorted((e * 2.7, e * w)), .5, .3, 0, .2, s)
    cross_of_stone(m, F, 0, ridge + 1.0, 1.7, -.3)


def archanges_spire(m):
    fleche(m, -2.0, 0.0, 1.35, 19.8, 23.6, 33.0, SLATE, 8)


OCHRE_, TW_PANE = SM.OCHRE, 24


# --- The sizes ----------------------------------------------------------------------------------------------------------------------------------------------------------------------

SIZES = {
    "bosco": dict(naves=[(-14.6, 21.0, 0.0, 4.5, 21.2, 23.6, "g", "x")], low=[(box(-1.0, -40, 60, 40), 19.0, None), (box(-60, -40, -14.0, 40), 6.6, None), (box(-14.0, -40, -1, -5), 17.0, None), (None, 10.6, None)], style=dict(M, high=(.6, 1.4), low=(.7, 6.0), pitch=2.9, ends=bosco_ends), finish=WHITE, cover=LEAD,
        body=box(-60, -12, 24.4, 12).difference(shapely.union_all([box(.9, -12, 25, -9.8), box(.9, 9.8, 25, 12)])), extra=bosco_all, aisle_doors=False),
    "coeur": dict(naves=[(-18.8, 15.2, 0.0, 5.9, 5.3, 11.3, "g", "g")], arms=[(-8.4, 4.3, -10.6, 10.6, 5.3, 8.6, "g", "g")], low=[(None, 3.0, None)], style=dict(R, low=(.7, 1.3), high=(.8, 2.2), pitch=3.4, butt=(.5, .3)), finish=ROCK, cover=BROWN, body=box(-60, -30, 15.2, 30), extra=coeur, aisle_doors=False),
    "grec": dict(naves=[(-15.2, 14.2, 0.0, 6.4, 13.6, 17.8, "g", "g")], arms=[(0.0, 5.2, -9.2, 8.8, 16.8, 20.8, "g", "g")], low=[(None, 12.4, None)], style=dict(R, low=(1.0, 2.8), high=(1.0, 2.2), butt=(.5, .14)),
        finish=TRAVERTINE, cover=SLATE, domes=[(0.0, 0.0, 5.7, 18.0, 22.8, 28.0, 29.8, dict(bays=16, sides=32, finish=TRAVERTINE, cover=SLATE, lamp=.12))], body=box(-60, -30, 60, 8.6), extra=grec, aisle_doors=False),
    "cyrille": dict(naves=[(-14.0, 16.4, 2.4, 10.4, 12.6, 17.0, "g", "f")], arms=[(0.0, 5.4, -15.2, 0.0, 11.8, 15.4, "g", "x")], low=[(None, 12.0, None)], style=dict(M, low=(1.0, 3.4), high=(1.0, 3.6), pitch=5.0), finish=WHITE, cover=TILE, face=cyrille, extra=cyrille_roof, body=box(-60, -30, 16.4, 30), aisle_doors=False),
    "chantal": dict(naves=[(-22.0, 31.0, -1.5, 8.0, 12.4, 17.0, "a", "f")], arms=[(0.0, 7.3, -17.7, 15.2, 10.6, 17.0, "g", "g")], low=[(box(-60, -60, -10, -11), 8.0, None), (box(9, -40, 60, 40), 9.4, None), (None, 5.6, None)], style=dict(R, low=(1.1, 3.0), high=(1.6, 5.0), pitch=5.4, butt=(.7, .3)), finish=STONE,
        cover=TILE, face=chantal, extra=chantal_more, body=box(-60, -60, 30.9, 14.6).union(box(-60, -60, 20, 60)).difference(box(-9, 15.4, 10, 60)), aisle_doors=False, domes=[(0.0, -1.5, 9.0, 12.0, 20.2, 25.4, 25.8, dict(bays=24, sides=32, cover=LEAD, finish=STONE, lamp=.05))]),
    "missions": dict(naves=[(-14.0, 15.3, 0.0, 4.6, 23.6, 26.8, "h", "f")], arms=[(7.7, 4.8, -8.8, 8.9, 21.8, 26.6, "h", "h")], low=[(box(-60, -5, -10, 5), 21.6, None), (None, 7.4, None)], style=dict(C, high=(1.8, 4.6), low=(1.4, 3.0)), body=box(-60, -30, 14.4, 30), aisle_doors=False, extra=missions,
        face=lambda m, F, w, high, ridge, st, finish: CP.storeys(m, F, [(7.0, 1.6, 13.2), (6.6, 13.2, 23.0)], 27.0, finish, stairs=0, mids=("door", "window"), scrolls=False, columns_=False, orders_=("doric", "ionic"), door=missions_door, side_doors=False,
                                                                 hoods={0: "gable"}, ends="")),
    "laennec": dict(naves=[(-15.8, 19.8, 0.0, 6.2, 11.4, 20.0, "a", "f")], arms=[(-5.9, 6.1, -16.0, 16.0, 11.5, 19.6, "g", "g")], low=[(None, 5.0, None)], style=dict(R, high=(1.6, 5.0), low=(1.6, 5.0), pitch=5.4, butt=(.8, .7)), face=laennec, extra=laennec_spire, body=box(-60, -30, 19.8, 30), aisle_doors=False),
    "medaille": dict(naves=[(-15.0, 14.0, 0.0, 5.7, 10.6, 14.3, "g", "g")], low=[(None, 6.0, None)], style=dict(R, high=(1.4, 3.6), low=(1.4, 3.6), butt=(.6, .1), pitch=4.4), finish=WHITE, cover=LEAD, extra=medaille, body=box(-60, -30, 14.0, 30), aisle_doors=False),
    "compassion": compassion,
    "consolation": dict(naves=[(-6.2, -3.8, 0.0, 3.5, 15.2, 17.8, "a", "x")], blocks=[(box(-4.2, -7.2, 7.2, 7.2), 14.0, None)], low=[(None, 13.0, None)], style=dict(C, low=(1.2, 3.4), high=(1.2, 3.4)), cover=LEAD, body=box(-60, -30, 7.2, 30), extra=consolation, aisle_doors=False,
        domes=[(2.0, 0.0, 5.4, 13.8, 18.6, 24.2, 25.9, dict(bays=12, sides=32, cover=LEAD, lamp=.14))]),
    "crema": crema,
    "columbarium": columbarium,
    "chapelle_lachaise": chapelle,
    "louis_vincennes": dict(naves=[(-14.2, 14.8, 0.0, 6.5, 18.8, 22.2, "g", "f"), (-20.4, -14.2, 0.0, 6.0, 14.6, 17.2, "h", "x")], arms=[(0.0, 6.5, -14.2, 14.8, 18.8, 22.2, "g", "g")], low=[(box(-60, 7.5, -13.2, 60), 13.0, None), (box(-60, -60, -12.6, -5), 7.8, None), (box(-14, 14.7, 15.5, 60), 5.0, None), (None, 10.4, 17.6)], style=dict(R, low=(1.2, 2.6), high=(1.2, 2.4), butt=(.4, .1), ends=louis_ends),
        finish=ROCK, cover=TILE, face=louis, extra=louis_middle, body=box(-60, -30, 14.8, 40).difference(shapely.union_all([box(14.6, 4, 40, 40), box(13.4, 6.6, 40, 40)])), towers=[("drawn", 18.4, 8.6, 3.1, louis_tower)], aisle_doors=False),
    "liban": dict(naves=[(-18.4, 22.6, 0.0, 6.5, 21.6, 27.6, "a", "h")], low=[(None, 7.0, None)], style=dict(G, high=(2.2, 12.0), low=(1.4, 3.6), pitch=6.0, butt=(.8, .5), bars="ringed"), finish=TRAVERTINE, cover=SLATE, extra=liban, aisle_doors=False),
    "ephrem": dict(naves=[(-9.4, 6.8, .2, 4.1, 10.2, 13.2, "h", "h")], low=[(None, 8.0, None)], style=dict(R, high=(1.4, 3.6), butt=(.5, .1)), cover=TILE, body=box(-60, -30, 6.8, 30), extra=ephrem, aisle_doors=False),
    "archanges": dict(naves=[(-8.6, 12.4, 0.0, 5.0, 13.6, 20.0, "a", "f")], low=[(None, 6.0, None)], style=dict(G, high=(2.4, 8.0), pitch=4.1, butt=(.7, .5), bars="ringed"), face=archanges, extra=archanges_spire, body=box(-60, -30, 12.3, 30), aisle_doors=False),
}


#        the middle (Lambert 93), direction of u (degrees from the east), level of its ground (m above the sea), its ground plans in the survey
PLACES = {
    "bosco": (655824.5, 6861856.3, -67.2, 65.0, ("0000000240748145",)),
    "coeur": (656457.2, 6863242.1, -141.5, 100.1, ("0000000240765940",)),
    "grec": (648542.7, 6863183.2, -46.9, 42.7, ("0000000245167400", "0000000000160053")),
    "cyrille": (656331.0, 6862422.1, 144.1, 69.0, ("0000000240764388",)),
    "chantal": (645404.25, 6860115.9, -56.1, 37.5, ("0000000245156029",)),
    "missions": (650317.0, 6861526.2, -7.7, 35.4, ("0000000241935025",)),
    "laennec": (650233.2, 6861313.8, -76.8, 35.9, ("0000000356564127",)),
    "medaille": (650319.2, 6861406.6, -74.9, 35.1, ("0000000241935030",)),
    "compassion": (647432.4, 6864845.4, -41.4, 37.7, ("0000000245170917",)),
    "consolation": (649092.1, 6863057.6, 113.9, 32.8, ("0000000253248448",)),
    "crema": (655687.4, 6862657.0, -62.4, 95.1, ("0000000000160824",)),
    "columbarium": (655687.4, 6862657.0, -62.4, 95.1, ("0000000240759554", "0000000240759683", "0000000240759682", "0000000240759553")),
    "chapelle_lachaise": (655459.1, 6862529.1, -152.5, 84.8, ("0000000240759424",)),
    "louis_vincennes": (657371.6, 6861044.3, -170.4, 52.6, ("0000000241618413", "0000000241618412", "0000000004282572", "0000000241618399")),
    "liban": (651955.6, 6860636.1, -108.4, 58.9, ("0000000241930861",)),
    "ephrem": (652131.2, 6861121.2, 158.7, 47.5, ("0000000241938952",)),
    "archanges": (652098.5, 6861249.4, 152.4, 37.7, ("0000000241938956", "0000000241938933")),
}
# How far down the walls go, where the ground falls away more than usual.
SLOPES = {"chantal": -3.0, "coeur": -3.2, "compassion": -3.6, "liban": -4.0, "laennec": -5.8, "bosco": -3.2}


def build(name, homes, survey, part=0):
    CP.FOOT = SLOPES.get(name, -2.6)
    size = SIZES[name]
    return PA.placed(PLACES[name], size if callable(size) else lambda m, plans: church(m, plans, **size), homes, survey, part)


USES = (CP, SM, Q, figures, FR)
