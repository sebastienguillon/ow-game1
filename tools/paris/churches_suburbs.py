"""The churches of the towns around Paris that lie within the map: old village churches with one tower (Issy, Vanves, Gentilly, Pantin, Bagnolet), and those that came with the new quarters.

They work like those of churches_quarters.py. Sizes from the laser scan, fronts drawn by eye from photographs; those of which none was found say so.
"""
import math

import numpy as np
import shapely
from shapely.geometry import LineString, Point, Polygon, box

import church_fronts as Q
import churches_more as CY
import churches_parish as CP
import churches_quarters as CZ
import churches_small as SM
import figures
import fronts as FR
import palaces as PA
import pedestals as PD
from church_fronts import bay, claustra, coping, gate, lunette, mosaic, niche, pier, pilaster, quoins
from churches import BLUE, SLATE, TILE, column, plane, round_top
from churches_more import barrel, rose_window
from churches_parish import CLASSIC, GOTHIC, MODERN, ROCK, ROMAN, church, cross_on, hood, pillar, urn
from churches_quarters import SIDES, between, flight, plate, pyramid, rough, slits, solid
from churches_small import FR_door, arch_ring, belfry, cross_of_stone, slab, slate_spire, square, stairs_
from churches_west import TRAVERTINE
from monuments import ROSE, station_clock
from monuments_east import BRICK
from monuments_south import AZURE, CONCRETE
from notre_dame import DARK, GLASS, IRON, LEAD, STONE, UP, WOOD, Frame, disc, pointed, wall
from palaces import VERDIGRIS
from towers import BROWN, SMOKE

LV, GOLD, CLAY = CP.LV, 8, CP.CLAY
WHITE = LV.PAINT
G, R, C, M = GOTHIC, ROMAN, CLASSIC, MODERN


def arched(m, F, x, y, w, h, finish=STONE, deep=.4, trim=.18, glass=GLASS, bars=0, louvre=None):
    """A plain opening with a round arch. Returns its hole."""
    q = round_top(w, h, x, y, 6)
    m.relief(F, q, -deep, -deep + .03, DARK if louvre is not None else glass, sides=False)
    if louvre is not None:
        for t in np.arange(y + .25, y + h * .94, .55):
            m.strip(F, x - w / 2, x + w / 2, [(-deep + .02, t + .42), (-.05, t)], louvre)
    for i in range(1, bars):
        m.block(F, x - w / 2 + i * w / bars - .03, x - w / 2 + i * w / bars + .03, y, y + h * .97, -deep, -deep + .08, IRON)
    if bars:
        for t in np.arange(y + .6, y + h - .2, .75):
            m.block(F, x - w / 2, x + w / 2, t - .02, t + .02, -deep, -deep + .06, IRON)
    if trim:
        m.relief(F, q.buffer(trim, join_style="mitre").difference(q).intersection(box(x - w * 2, y, x + w * 2, y + h * 2)), 0, .1, finish)
        m.ledge(F, x - w / 2 - trim, x + w / 2 + trim, y - .18, .18, 0, .16, finish)
    return q


def lancet(m, F, x, y, w, h, finish=STONE, deep=.4, trim=.16, louvre=None):
    """The same with a pointed one."""
    q = pointed(w, h - w * .85, h, x, y, 5)
    m.relief(F, q, -deep, -deep + .03, DARK if louvre is not None else GLASS, sides=False)
    if louvre is not None:
        for t in np.arange(y + .2, y + h * .9, .5):
            m.strip(F, x - w / 2, x + w / 2, [(-deep + .02, t + .38), (-.05, t)], louvre)
    if trim:
        m.relief(F, q.buffer(trim, join_style="mitre").difference(q).intersection(box(x - w * 2, y, x + w * 2, y + h * 2)), 0, .1, finish)
    return q


def sides_of(u, v, r):
    return [(k, Frame((u + d[0] * r, v + d[1] * r, 0), (*d, 0))) for k, d in enumerate(SIDES)]


def bell_tower(m, u, v, r, top, holes, s=STONE, ledges=(), cap=.5, corner=True, foot=None):
    """A square tower of plain walls. holes: a function (side, frame) that draws its openings and returns their holes."""
    for k, F in sides_of(u, v, r):
        wall(m, F, 0, box(-r, CP.FOOT if foot is None else foot, r, top), holes(k, F) or [], .45, s)
        for y in ledges:
            m.ledge(F, -r - .05, r + .05, y, .3, 0, .22, s)
        if cap:
            m.ledge(F, -r - .1, r + .1, top - .45, .45, 0, cap, s)
        if corner:
            for e in (-1, 1):
                quoins(m, F, e * r, 0, top - .6, -e, s, out=.05)


# --- Saint-Étienne, Issy-les-Moulineaux -------------------------------------------------------------------------------------------------------------------

def issy_etienne(m, F, w, walls, ridge, st, finish):
    """1634 to 1661: a wide gable of ashlar with the tower grown into its left shoulder, and a doorway with a broken gable."""
    s, u, v, r = STONE, -1.95, -6.35, 2.6
    P = F.moved(0, 0, .25)
    door = lunette(m, F, 0, 2.0, .55, 3.0, 0, s, luck=None, deep=.5)
    m.buds(F.at([[-.45, 4.0], [0, 4.25], [.45, 4.0], [-.25, 4.45], [.25, 4.45]], -.3), (.24, .16, .2), s)
    window = arched(m, F, 0, 8.6, 1.7, 3.6, s, bars=4)
    side = arched(m, F, 6.1, 2.9, 1.25, 3.2, s, bars=3)
    slab(m, F, Polygon([(-3.8, CP.FOOT), (9.0, CP.FOOT), (9.0, 9.7), (4.5, 12.5), (0, 18.4), (-3.8, 13.6)]), [door, window, side], .45, s, body=1.1)
    for a, b in (((9.3, 9.4), (4.5, 12.45)), ((4.5, 12.45), (0, 18.35)), ((-3.8, 13.5), (0, 18.35))):
        coping(m, F, a, b, 0, 1.1, .2, s, high=.36)
    cross_of_stone(m, F, 0, 18.8, 1.8, 0, s)
    for e in (-1, 1):
        pilaster(m, F, e * 1.75, .3, 5.6, .34, .26, s, "doric", .7)
        m.relief(P, Polygon([(e * 2.5, 6.3), (e * .75, 7.15), (e * .75, 7.55), (e * 2.6, 6.65)]), -.3, .35, s, back=True)
        urn(m, P.at([e * 1.75, 6.6], .1), 1.5, s)
    m.block(F, -2.35, 2.35, 5.6, 6.0, -.1, .42, s)
    m.ledge(F, -2.45, 2.45, 6.0, .3, 0, .62, s)
    m.relief(F, disc(0, 7.0, .55, 5), 0, .3, s)
    m.buds(F.at([[-.7, 6.9], [.7, 6.9], [0, 7.75]], .2), (.3, .2, .35), s)
    for x, y in ((9.0, 8.2), (4.4, 7.4)):                                                                # the buttress of the corner
        m.block(F, x - .75, x, CP.FOOT, y, 0, .55, s)
        m.strip(F, x - .75, x, [(.55, y), (0, y + .8)], s)
    m.ledge(F, 2.4, 9.0, 6.9, .2, 0, .14, s)
    stairs_(m, F, 3.6, .55, 1.6, 3, s)

    def holes(k, T):
        out = [arched(m, T, 0, 14.4, 1.35, 4.4, s, louvre=SLATE)]
        station_clock(m, 0, 20.3, .06, .62, T)
        if k in (0, 3):
            out.append(arched(m, T, 0, 5.0, 1.0, 2.8, s, bars=2))
        if k == 0:
            out.append(FR_door(m, T, 0, 1.0, .3, 2.3, s))
        return out
    bell_tower(m, u, v, r, 22.0, holes, s, (3.6, 9.0, 13.6), .4)
    slate_spire(m, u, v, r, 22.0, 32.6, SLATE, .35, False)


# --- Saint-Rémy, Vanves -----------------------------------------------------------------------------------------------------------------------------------------

def vanves(m, F, w, walls, ridge, st, finish):
    """15th century, a gable with buttresses, and since the 1890s a tower of its own at the right, with a slender spire of lead and slates."""
    s = STONE
    door = gate(m, F, 0, 2.3, 2.8, 4.4, 2, None, lintel=None, field=None, step=.3, narrow=.22, finish=s)
    Q.ogee(m, F, 0, 3.6, 3.3, 2.8, 0, s)
    window = bay(m, F, 2.3, 2.6, 4.3, 0, 7.2, 2, 0, .5, "flames", s, .25)
    low = [bay(m, F, 1.6, 1.9, 2.9, e * 6.3 + .1, 2.6, 2, 0, .4, "flames", s, .2) for e in (-1, 1)]
    slot = box(-.12, 14.2, .12, 15.6)
    m.relief(F, slot, -.4, -.36, DARK, sides=False)
    slab(m, F, Polygon([(-9.0, CP.FOOT), (8.9, CP.FOOT), (8.9, 6.6), (4.6, 9.4), (4.6, 11.6), (0, 18.4), (-4.6, 11.6), (-4.6, 9.4), (-9.0, 6.6)]), [door, window, *low, slot], .5, s, body=1.1)
    for e in (-1, 1):
        coping(m, F, (e * 4.7, 11.4), (0, 18.3), 0, 1.1, .22, s, 1.1, high=.4)
        coping(m, F, (e * 9.1, 6.4), (4.6 * e, 9.4), 0, 1.1, .2, s, high=.36)
        pier(m, F, e * 4.4, .5, CP.FOOT, 9.4, 1.0, s, stages=3)
        pier(m, F, e * 8.6, .5, CP.FOOT, 5.9, .9, s, stages=2)
    m.ledge(F, -4.4, 4.4, 6.6, .3, 0, .22, s)
    cross_of_stone(m, F, 0, 18.8, 1.7, 0, s)
    T = F.at([4.9, 0], -.9)                                                                              # the turret of the stairs on the right shoulder
    m.lathe((T[0], T[1], 0), [(.2, 8.0), (1.0, 9.4), (1.0, 12.9), (1.15, 13.0), (1.15, 13.3), (.06, 15.9)], 8, s, True, math.pi / 8)
    for i in range(3):                                                                                   # a gable over every window of the aisle
        u = -3.1 - i * 3.9
        W = Frame((u, 9.25, 0), (0, 1, 0))
        q = bay(m, W, 1.5, 2.0, 3.0, 0, 2.6, 2, 0, .4, "flames", s, .2)
        slab(m, W, Polygon([(-1.95, CP.FOOT), (1.95, CP.FOOT), (1.95, 6.4), (0, 9.2), (-1.95, 6.4)]), [q], .4, s, body=.8)
        for e in (-1, 1):
            coping(m, W, (e * 2.05, 6.2), (0, 9.1), 0, .8, .14, s, high=.3)
        FR.gable_roof(m, (u, 9.0), (u, 5.2), 1.95, 6.45, 9.15, TILE, 0)


def vanves_tower(m):
    s, u, v, r = STONE, -14.4, 10.95, 2.25

    def holes(k, T):
        out = [lancet(m, T, x, 13.4, .72, 6.2, s, louvre=SLATE) for x in (-1.05, 0, 1.05)]
        out += slits(m, T, 0, 8.4, .3, 1.5)
        station_clock(m, 0, 22.3, .06, .72, T)
        return out
    bell_tower(m, u, v, r, 25.6, holes, s, (4.2, 7.4, 12.4, 20.6), .5, False)
    for a in (-1, 1):
        for b in (-1, 1):
            c = (u + a * r, v + b * r)
            for lo, hi, k in ((CP.FOOT, 12.0, .62), (12.0, 21.0, .5)):
                m.lathe((*c, 0), [(k * 1.3, lo), (k * 1.3, hi), (.35, hi + .9)], 4, s, True, math.pi / 4)
            d = np.array([a, b, 0]) / math.sqrt(2)                                                       # a beast that spits the rain
            o = np.array([*c, 25.0])
            m.lathe((c[0], c[1], 0), [(.4, 24.0), (.55, 25.2), (.55, 27.2), (.62, 27.3), (.04, 30.2)], 6, s, True)
            Q.monuments_pipe(m, [o, o + d * 1.0 + UP * .15, o + d * 1.7 + UP * .3], .16, s)
    for k, T in sides_of(u, v, r):
        Q.tracery(m, T, -r + .4, r - .4, 25.6, 1.1, .1, s, .5)
    m.lathe((u, v, 0), [(r * 1.2, 25.5), (r * .92, 26.2), (r * .60, 31.5)], 8, SLATE, True, math.pi / 8)
    for k in range(4):
        a = k * math.pi / 2
        d = np.array([math.cos(a), math.sin(a), 0])
        D = Frame(np.array([u, v, 0]) + d * r * .78, d)
        m.relief(D, Polygon([(-.4, 27.4), (.4, 27.4), (.4, 28.5), (0, 29.7), (-.4, 28.5)]), -.7, .1, SLATE, back=False)
        m.relief(D, pointed(.42, .8, 1.2, 0, 27.6, 3), .1, .12, DARK, sides=False)
    Q.fleche(m, u, v, r * .46, 31.8, 34.4, 42.6, LEAD, 8, r * .62)


# --- Notre-Dame-de-la-Médaille-Miraculeuse, Malakoff ----------------------------------------------------------------------------------------------------------------

def malakoff(m, F, w, walls, ridge, st, finish):
    """1861, plaster: a front with white bands, the Virgin on blue mosaic over the door, and one bell above."""
    s, b = WHITE, finish
    door = FR_door(m, F.moved(0, 0, .3), 0, 1.9, 0, 3.2, s, AZURE, trim=0)
    eye = disc(0, 10.6, .95, 8)
    m.relief(F, eye, -.35, -.33, GLASS, sides=False)
    m.relief(F, eye.buffer(.3).difference(eye), 0, .14, s)
    top = Polygon([(-w, CP.FOOT), (w, CP.FOOT), (w, walls + .9), (1.5, ridge + .7), (-1.5, ridge + .7), (-w, walls + .9)])
    slab(m, F, top, [eye, box(-1.0, 0, 1.0, 3.3)], .35, b, body=1.0)
    for e in (-1, 1):
        coping(m, F, (e * (w + .25), walls + .7), (e * 1.4, ridge + .65), 0, 1.0, .25, s, high=.36)
        for x, wide in ((w - .35, .35), (3.6, .1)):
            m.block(F, e * x - wide, e * x + wide, 0, walls - .4 if wide > .2 else walls + 1.6, 0, .07, s)
        m.block(F, *sorted((e * 1.0, e * 1.9)), 0, 3.9, -.1, .3, s)
        m.block(F, *sorted((e * .95, e * 2.05)), 3.9, 4.25, -.1, .45, s)
    m.block(F, -w - .02, w + .02, -.6, .9, 0, .1, CONCRETE)
    P, arch = F.moved(0, 0, .3), round_top(3.8, 3.1, 0, 3.9, 8)
    m.relief(P, arch, -.35, -.2, b, sides=False)
    m.relief(P, arch.buffer(.02).difference(round_top(3.1, 2.75, 0, 3.9, 8)), -.35, .12, s)
    m.block(P, -1.0, 1.0, 3.2, 3.9, -.3, .1, s)
    t = np.linspace(-1, 1, 11)
    egg = Polygon([*np.column_stack([.78 * (1 - t ** 2), 5.1 + 1.12 * t]), *np.column_stack([-.78 * (1 - t ** 2), 5.1 + 1.12 * t])[::-1]]).buffer(0)
    m.relief(P, egg, -.2, -.14, BLUE)
    m.relief(P, egg.buffer(.09).difference(egg), -.2, -.08, CLAY)
    for k in range(8):
        a = math.radians(-60 + k * 40 if k < 4 else 100 + (k - 4) * 40)
        m.relief(P, LineString([(.2 * math.cos(a), 5.0 + .2 * math.sin(a)), (.62 * math.cos(a), 5.0 + .8 * math.sin(a))]).buffer(.02).intersection(egg), -.14, -.12, GOLD, sides=False)
    figures.put(m, P, "madonna", 0, 4.1, 0, 1.75, STONE, version="light")
    station_clock(m, 0, 14.7, .06, .5, F)
    B = F.moved(0, 0, -.5)
    hole = round_top(1.15, 1.9, 0, ridge + 1.3, 6)
    m.relief(B, box(-1.25, ridge + .6, 1.25, ridge + 3.6).difference(hole), -.45, .45, b, back=True)
    m.relief(B, hole.buffer(.14).difference(hole), .45, .52, s)
    m.lathe(B.at([0, ridge + 1.75], 0), [(.42, 0), (.3, .3), (.24, .7), (0, .85)], 10, BROWN)
    m.block(B, -1.55, 1.55, ridge + 3.6, ridge + 3.8, -.7, .7, s)
    m.lathe((B.o[0], B.o[1], 0), [(1.9, ridge + 3.8), (.1, ridge + 5.6)], 4, SLATE, True, math.pi / 4)
    cross_on(m, B.o[0], B.o[1], ridge + 5.5, 1.5)


# --- Saint-Saturnin, Gentilly ---------------------------------------------------------------------------------------------------------------------------------------------

def gentilly(m):
    """13th and 16th century: a low straight front, and a strong tower with a spire of stone at its right."""
    s, F = STONE, Frame((0, .1, 0), (1, 0, 0))
    door = gate(m, F.moved(0, 0, .35), .2, 1.5, 1.9, 2.9, 2, None, field=None, step=.26, narrow=.2, finish=s)
    m.relief(F.moved(0, 0, .35), Polygon([(-1.3, CP.FOOT), (1.7, CP.FOOT), (1.7, 3.2), (.2, 5.0), (-1.3, 3.2)]).difference(door), -.35, 0, s)
    for e in (-1, 1):
        coping(m, F.moved(0, 0, .35), (.2 + e * 1.75, 3.0), (.2, 4.95), 0, .35, .15, s, .5, high=.24)
    eye = rose_window(m, F, .2, 6.2, .85, s, 6)
    window = bay(m, F, 1.9, 2.0, 3.3, -5.4, 2.8, 2, 0, .45, "flames", s, .22)
    slab(m, F, Polygon([(-8.3, CP.FOOT), (3.7, CP.FOOT), (3.7, 8.4), (-8.3, 8.4)]), [box(-.75, 0, 1.15, 3.2), eye, window], .45, s, body=1.0)
    m.ledge(F, -8.4, 3.7, 8.1, .4, 0, .35, s)
    pier(m, F, -7.8, .5, CP.FOOT, 7.0, 1.1, s, stages=2)
    pier(m, F, -2.8, .45, CP.FOOT, 7.0, .9, s, stages=2)
    m.relief(F, Polygon([(-8.3, 8.4), (-7.0, 8.4), (-8.3, 10.0)]), -.8, 0, s, back=True)                 # what is left of a gable
    niche(m, F, -2.8, 3.6, .7, 1.4, 1, s, "bishop")
    u, v, r = -2.1, 6.05, 2.4

    def holes(k, T):
        out = [lancet(m, T, x, 14.8, 1.15, 5.0, s, louvre=SLATE) for x in (-.92, .92)]
        if k in (0, 1):
            out.append(lancet(m, T, 0, 3.4, .95, 2.4, s))
            out += slits(m, T, 0, 9.6, .3, 1.3)
        return out
    bell_tower(m, u, v, r, 21.4, holes, s, (7.4, 13.6), .4, False)
    for a in (-1, 1):
        for b in (-1, 1):
            m.lathe((u + a * r, v + b * r, 0), [(.95, CP.FOOT), (.95, 7.4), (.75, 7.8), (.75, 13.4), (.3, 14.6)], 4, s, True, 0)
            m.lathe((u + a * (r - .35), v + b * (r - .35), 21.3), [(.7, 0), (.7, .3), (.04, 2.6)], 4, s, True, math.pi / 4)
    m.lathe((u, v, 0), [(r * 1.06, 21.3), (r * 1.0, 21.7), (.12, 36.2)], 8, s, True, math.pi / 8)
    for k in range(8):
        a = (k + .5) * math.pi / 4
        d = np.array([math.cos(a), math.sin(a), 0])
        m.buds_along(np.array([u, v, 22.6]) + d * r * .95, np.array([u, v, 35.6]) + d * .2, 1.5, .11, s)
    cross_on(m, u, v, 36.0, 2.2)


# --- Sainte-Agnès, Maisons-Alfort -------------------------------------------------------------------------------------------------------------------------------------------

def agnes(m, plans):
    """Brillaud de Laujardière and Puthomme, 1931 to 1933: concrete, a hall like a ship, and beside it a tower in steps that ends in an open crown and a saint of steel on a mast."""
    s = CONCRETE
    a = np.radians(np.linspace(90, 270, 11))
    room = Polygon([(1.6, -10.0), (1.6, 4.4), (-20.0, 4.4), *[(-21.0 + 6.2 * np.cos(t), -2.8 + 7.2 * np.sin(t)) for t in a], (-20.0, -10.0)]).buffer(0)
    low = solid(plans).difference(room.buffer(.05))

    def side(p, q, under, top, n):
        W, l = between(p, q)
        foot, holes = CP.FOOT if under is None else under, []
        if top > 15 and l > 10:
            count = max(int(l / 3.6), 1)
            for i in range(count):
                x = -l / 2 + (i + .5) * l / count
                if W.at([x, 0], 0)[0] > -6.5 and abs(n[1]) > .5 and W.at([x, 0], 0)[1] < 0:                                               # behind the tower
                    continue
                holes.append(claustra(m, W, x, max(foot, 0) + 4.0, 1.5, top - max(foot, 0) - 6.4, 0, s))
                for e in (-1, 1):
                    m.block(W, x + e * 1.15 - .2, x + e * 1.15 + .2, foot, top + .6, 0, .55, s)
        elif top > 15 and 2.0 < l < 3.4:                                                                 # the round end
            holes.append(claustra(m, W, 0, max(foot, 0) + 9.0, l * .5, 7.6, 0, s))
        wall(m, W, 0, box(-l / 2 - .01, foot, l / 2 + .01, top), holes, .4, s)
        m.block(W, -l / 2, l / 2, top - .35, top + .3, -.35, .18, s)
    CP.shell(m, [(room, 20.0, None, side), *[(g, 6.4, None, side) for g in shapely.get_parts(low) if g.area > 5]], .1)
    for g in shapely.get_parts(low):
        LV.flat(m, g, 6.4, LEAD)
    barrel(m, (0, -2.8), (-1, 0), 7.2, 20.0, 21.6, -1.6, 20.5, LEAD, 10)
    m.lathe((-20.5, -2.8, 0), [(7.4, 19.9), (5.2, 20.9), (0, 21.6)], 20, LEAD)
    # The tower: three steps, tall slits between ribs, and eight posts around the bell.
    u, v = .1, 4.6
    for r, lo, hi, n in ((2.9, CP.FOOT, 28.5, 3), (2.45, 28.5, 35.0, 3)):
        for k, T in sides_of(u, v, r):
            y = 21.6 if lo < 0 else 29.3
            holes = slits(m, T, 0, y, .52, hi - y - .8, n, .5, SMOKE)
            wall(m, T, 0, box(-r, lo, r, hi), holes, .4, s)
            for i in range(n + 1):
                x = (i - n / 2) * 1.02
                m.block(T, x - .13, x + .13, y - 1.0, hi + .3, 0, .22, s)
            m.block(T, -r - .1, r + .1, hi - .5, hi, -.3, .28, s)
        LV.flat(m, box(u - r, v - r, u + r, v + r), hi, s)
        for a_ in (-1, 1):
            for b in (-1, 1):
                m.lathe((u + a_ * (r - .3), v + b * (r - .3), hi - .1), [(.5, 0), (.5, 1.5), (.36, 1.7), (.36, 2.2), (.05, 2.7)], 8, s, True)
    for k in range(8):
        a_ = (k + .5) * math.pi / 4
        m.lathe((u + 1.75 * math.cos(a_), v + 1.75 * math.sin(a_), 35.0), [(.32, 0), (.26, 6.4), (.4, 6.6), (.4, 7.9), (.1, 8.4)], 6, s, True)
    for y in (39.0, 41.4):
        m.lathe((u, v, 0), [(1.5, y), (2.05, y), (2.05, y + .5), (1.5, y + .5), (1.5, y)], 8, s, True, math.pi / 8)
    m.lathe((u, v, 36.0), [(.75, 0), (.55, .5), (.42, 1.2), (0, 1.5)], 10, BROWN)
    m.lathe((u, v, 41.8), [(1.6, 0), (.5, .8), (.4, .8)], 8, s, True)
    for k in range(4):
        a_ = (k + .5) * math.pi / 2
        o = np.array([u, v, 42.4])
        d = np.array([math.cos(a_), math.sin(a_), 0])
        Q.monuments_pipe(m, [o + d * .55, o + d * .16 + UP * 7.2], .06, IRON)
        for i in range(6):
            e = np.array([math.cos(a_ + math.pi / 2), math.sin(a_ + math.pi / 2), 0])
            t0, t1 = .55 - .065 * i, .55 - .065 * (i + 1)
            Q.monuments_pipe(m, [o + d * t0 + UP * 1.2 * i, o + e * t1 + UP * 1.2 * (i + 1)], .035, IRON)
    figures.put(m, Frame((u, v, 0), (0, 1, 0)), "saint_woman", 0, 49.6, 0, 2.3, IRON, version="tiny")
    # The porch at the foot of the tower: three posts with eight sides, and teeth of concrete over them.
    P = Frame((-5.6, 10.4, 0), (0, 1, 0))
    shape = box(-9.0, 4.3, -2.7, 10.4)
    LV.flat(m, shape, 8.4, LEAD)
    for W, l in ((P, 3.15), (Frame((-2.7, 7.4, 0), (1, 0, 0)), 3.0), (Frame((-9.0, 7.4, 0), (-1, 0, 0)), 3.0)):
        m.block(W, -l, l, 7.0, 8.6, -.5, 0, s)
        m.ledge(W, -l, l, 8.4, .3, 0, .3, s)
        n = 3
        for i in range(n):
            x = -l + (i + .5) * 2 * l / n
            t = l / n
            out = Polygon([(x - t, 8.6), (x + t, 8.6), (x, 8.6 + t * 2.3)])
            inn = Polygon([(x - t * .5, 9.0), (x + t * .5, 9.0), (x, 9.0 + t * 1.15)])
            m.relief(W, out.difference(inn), -.35, 0, s, back=True)
            m.relief(W, inn, -.3, -.2, SMOKE, sides=False)
    for x in (-8.6, -5.6, -3.1):
        m.lathe((x, 10.0, 0), [(.62, -.8), (.55, .4), (.48, 6.6), (.7, 7.0)], 8, s, True, math.pi / 8)
    D = Frame((-5.6, 4.6, 0), (0, 1, 0))
    m.relief(D, box(-1.7, -.2, 1.7, 5.0), 0, .06, WOOD)
    for x in (-.85, .85):
        for y in (.4, 1.7, 3.2):
            m.relief(D, box(x - .55, y, x + .55, y + 1.1), .06, .14, BROWN)
    figures.put(m, Frame((-1.4, 7.6, 0), (0, 1, 0)), "saint_woman", 0, 9.4, 0, 2.6, s, version="light")
    m.block(Frame((-1.4, 7.6, 0), (0, 1, 0)), -.5, .5, 8.0, 9.4, -.6, .5, s)
    return shapely.union_all([room, low, box(u - 2.9, v - 2.9, u + 2.9, v + 2.9)])


# --- Les Saints-Anges-Gardiens, Saint-Maurice -------------------------------------------------------------------------------------------------------------------------------

def anges(m, F, w, walls, ridge, st, finish):
    """1930s: steep roofs of tile down to low walls of brick, a gable of rough grey plaster with nine narrow windows in steps, and a square tower of brick and concrete."""
    b, s, g = BRICK, TRAVERTINE, CONCRETE
    holes, rise = [], (ridge - 5.0) / w
    for i, (h, y) in enumerate(((2.0, 11.2), (2.5, 9.4), (2.6, 7.6), (2.6, 5.6), (2.6, 3.6))):
        for e in ((1,) if i == 0 else (-1, 1)):
            x = e * i * 1.12
            q = Polygon([(x - .3, y), (x + .3, y), (x + .3, y + h - .45), (x, y + h), (x - .3, y + h - .45)])
            holes.append(q)
            m.relief(F, q, -.4, -.37, GLASS, sides=False)
            m.relief(F, q.buffer(.17, join_style="mitre").difference(q), 0, .1, b)
    P = F.moved(0, 0, 1.5)
    slab(m, F, Polygon([(-w, 3.2), (w, 3.2), (w, 5.0), (0, ridge + .3), (-w, 5.0)]), holes + [box(-1.5, 0, 1.5, 4.0)], .4, g, body=.9)
    slab(m, F.moved(0, 0, .12), box(-w, CP.FOOT, w, 3.4), [box(-1.5, -1, 1.5, 4.0)], .4, b, body=1.0)
    for e in (-1, 1):
        coping(m, F, (e * (w + .3), 4.6), (0, ridge + .25), 0, .9, .15, g, high=.25)
    door = gate(m, P, 0, 3.0, 2.2, 4.5, 3, None, lintel=2.7, field=None, step=.42, narrow=.24, finish=b)
    m.relief(P.moved(0, 0, -1.3), pointed(2.1, 2.0, 4.0, 0, 0, 6).intersection(box(-9, 2.7, 9, 9)), 0, .05, s, sides=False)
    m.relief(P, Polygon([(-3.4, CP.FOOT), (3.4, CP.FOOT), (3.4, 3.5), (0, 9.0), (-3.4, 3.5)]).difference(door), -1.5, 0, b)
    n = 11                                                                                                # bricks that step up along the gable
    for e in (-1, 1):
        for i in range(n):
            t0, t1 = i / n, (i + 1) / n
            m.block(P, *sorted((e * (3.7 - 3.7 * t0), e * (3.7 - 3.7 * t1 - .1))), 3.4 + 5.6 * t0, 3.4 + 5.6 * t1 + .35, -1.5, .22, b)
            x = e * (.35 + i * .3)
            top = 9.0 - 5.5 * abs(x) / 3.4 - .4
            m.block(P, x - .06, x + .06, max(top - 1.3, 4.9 - abs(x) * .4), top, 0, .1, b)
        m.block(P, *sorted((e * 2.6, e * 3.7)), CP.FOOT, 3.5, -1.5, .3, b)
    m.block(P, -.35, .35, 9.0, 10.2, -.6, .2, b)
    cross_of_stone(m, P, 0, 9.3, 1.0, .1, b)
    u, v, r, top = -2.45, 9.4, 2.1, 29.0
    for k, T in sides_of(u, v, r):
        hole = [box(-.75, 23.6, .75, 28.0)]
        m.relief(T, hole[0], -.6, -.55, DARK, sides=False)
        for y in np.arange(23.8, 27.9, .5):
            m.strip(T, -.75, .75, [(-.55, y + .35), (-.1, y)], g)
        wall(m, T, 0, box(-.8, CP.FOOT, .8, top - .4), hole, .5, g)
        for e in (-1, 1):
            m.block(T, *sorted((e * .8, e * (r + .15))), CP.FOOT, top, -.4, .15, b)
        for y in (9.0, 15.0, 20.5):
            m.relief(T, box(-.12, y, .12, y + 1.4), 0, .02, DARK, sides=False)
        m.block(T, -r - .3, r + .3, top, top + .35, -.6, .35, g)
    LV.flat(m, box(u - r, v - r, u + r, v + r), top + .3, LEAD)
    flight(m, P, 0, 0, 3.6, 0, 1, .4, g)


# --- Saint-Germain, Pantin -------------------------------------------------------------------------------------------------------------------------------------------------------

def pantin(m, F, w, walls, ridge, st, finish):
    """1664, with a tower of 1737: a front with a curved gable, a porch with two columns' worth of wall, all on a terrace above the street."""
    s, b = STONE, FR.CREAM
    window = arched(m, F, 0, 7.2, 1.9, 3.6, s, bars=4)
    eye = arched(m, F, -5.6, 5.0, 1.2, 2.2, s, bars=2)
    t = np.radians(np.linspace(0, 180, 15))
    arc = [(3.6 * math.cos(a), 13.4 + 2.9 * math.sin(a)) for a in t]
    slab(m, F, Polygon([(-w, CP.FOOT), (5.1, CP.FOOT), (5.1, 13.4), *arc, (-4.4, 13.4), (-w, 10.6)]).buffer(0), [window, eye], .45, b, body=1.1)
    for p, q in zip(arc[:-1], arc[1:]):
        coping(m, F, p, q, 0, 1.1, .4, s, high=.34)
    coping(m, F, (-w - .3, 10.3), (-4.4, 13.3), 0, 1.1, .3, s, high=.4)
    m.ledge(F, -4.4, 4.4, 13.0, .45, 0, .42, s)
    for x in (-4.0, 4.0):
        pilaster(m, F, x, 0, 13.0, .4, .22, s, "doric", 1.0)
    m.relief(F, box(-1.5, 12.0, 1.5, 12.8), 0, .08, s)
    quoins(m, F, -w, 0, 10.2, 1, s)
    P = Frame(F.at([0, 0], 4.0), F.n)                                                                     # the porch
    hole = box(-1.0, 0, 1.0, 3.6)
    m.relief(P, box(-2.0, CP.FOOT, 2.0, 5.0).difference(hole), -4.0, 0, b)
    m.block(P, -1.0, 1.0, 0, 3.6, -1.0, -.9, CLAY)
    m.block(P, -.03, .03, 0, 3.6, -.9, -.86, DARK)
    for e in (-1, 1):
        pilaster(m, P, e * 1.65, 0, 4.4, .3, .18, s, "doric", .6)
    m.block(P, -2.1, 2.1, 4.4, 4.8, -4.0, .2, s)
    m.ledge(P, -2.2, 2.2, 4.8, .35, 0, .45, s)
    m.relief(P, Polygon([(-2.55, 5.15), (2.55, 5.15), (0, 6.7)]), -.4, .15, s, back=True)
    for e in (-1, 1):
        coping(m, P, (e * 2.75, 5.0), (0, 6.6), 0, .4, .45, s, high=.24)
    FR.gable_roof(m, P.at([0, 0], 0)[:2], P.at([0, 0], -4.0)[:2], 2.1, 5.1, 6.7, SLATE, .3)
    niche(m, P, 0, 5.3, .05, .95, 1, s, "bishop", False, .2)
    u, v, r = -7.2, 8.15, 3.2

    def holes(k, T):
        out = [arched(m, T, x, 15.2, 1.05, 4.6, s, louvre=SLATE) for x in (-.95, .95)]
        if k in (0, 1):
            out += slits(m, T, 0, 9.4, .4, 1.6)
            station_clock(m, 0, 13.0, .06, .7, T)
        return out
    bell_tower(m, u, v, r, 22.0, holes, b, (4.0, 8.4, 14.4), .4, True)
    slate_spire(m, u, v, r, 22.0, 30.6, SLATE, .3, True)
    flight(m, P, 0, 0, 2.6, 0, 9, .34, s)


# --- Saint-Leu-Saint-Gilles, Bagnolet ----------------------------------------------------------------------------------------------------------------------------------------------

def bagnolet(m, F, w, walls, ridge, st, finish):
    """17th century and older: a house-like front with a small gable, and the tower at its left under a tall roof of flat tiles."""
    s, b = STONE, FR.CREAM
    door = FR_door(m, F, .1, 1.9, .2, 3.4, s, WOOD)
    window = arched(m, F, .1, 5.0, 1.5, 2.9, s, bars=3)
    second = FR_door(m, F, 6.0, 1.2, .1, 2.6, s, WOOD)
    slab(m, F, Polygon([(-2.4, CP.FOOT), (w, CP.FOOT), (w, 5.8), (2.7, 9.2), (-2.4, 9.2)]), [door, window, second], .4, b, body=1.1)
    m.ledge(F, -2.4, 2.8, 8.8, .45, 0, .4, s)
    m.relief(F, Polygon([(-2.5, 9.2), (2.7, 9.2), (.1, 11.0)]), -.6, .1, s, back=True)
    for e in (-1, 1):
        coping(m, F, (.1 + e * 2.9, 9.0), (.1, 10.95), 0, .7, .42, s, high=.28)
        pilaster(m, F, .1 + e * 2.1, 0, 8.8, .32, .18, s, "doric", .8)
    coping(m, F, (w + .2, 5.6), (2.8, 9.0), 0, 1.0, .25, s, high=.3)
    m.ledge(F, -2.4, w, 4.2, .25, 0, .18, s)
    quoins(m, F, w, 0, 5.4, -1, s)
    u, v, r = -2.7, -5.3, 2.9

    def holes(k, T):
        out = [arched(m, T, 0, 14.6, 1.5, 3.6, s, louvre=SLATE)]
        if k in (0, 3):
            station_clock(m, 0, 11.0, .06, .72, T)
            out.append(square(m, T, 0, 5.2, 1.1, 1.9, 2, 3, s))
        return out
    bell_tower(m, u, v, r, 20.0, holes, b, (4.2, 8.8, 13.2), .4, True)
    k = math.sqrt(2)
    m.lathe((u, v, 0), [((r + .5) * k, 19.95), ((r + .5) * k, 20.1), (r * .82 * k, 21.6), (.08, 28.6)], 4, TILE, True, math.pi / 4)
    cross_on(m, u, v, 28.4, 2.4)


# --- The great chapel of the seminary, Issy-les-Moulineaux --------------------------------------------------------------------------------------------------------------------------

def issy_chapelle(m):
    """Lebayle, 1898 to 1901, a larger sister of the chapel at Versailles: white stone, a gable full of angels, two round turrets, and a steep roof with a crest of copper."""
    s, F = STONE, Frame((0, 0, 0), (1, 0, 0))
    niche_ = round_top(6.0, 13.6, 0, 1.4, 12)
    glass = shapely.intersection(round_top(3.3, 9.6, 0, 3.4, 10), box(-9, 0, 9, 12.6))
    m.relief(F, niche_.difference(glass), -.9, -.85, s, sides=False)
    m.relief(F, glass, -1.2, -1.15, GLASS, sides=False)
    m.relief(F, glass.boundary.buffer(.02), -1.15, -.85, s)
    for x in np.arange(-1.65, 1.7, .55):
        m.relief(F, box(x - .035, 3.4, x + .035, 13).intersection(glass), -1.15, -1.05, IRON)
    for y in np.arange(3.9, 12.8, .55):
        m.relief(F, box(-2, y - .035, 2, y + .035).intersection(glass), -1.15, -1.06, IRON)
    m.relief(F, glass.buffer(.35, join_style="mitre").difference(glass), -.85, -.7, s)
    door = FR_door(m, F.moved(0, 0, -.6), 0, 1.7, 0, 2.6, s, WOOD)
    m.ledge(F.moved(0, 0, -.85), -2.4, 2.4, 3.0, .3, 0, .6, s)
    slab(m, F, box(-6.6, CP.FOOT, 6.6, 17.6), [niche_, box(-1.05, -.1, 1.05, 1.5)], .9, s, body=3.0)
    m.relief(F, box(-3, 0, 3, 1.4).difference(box(-1.05, 0, 1.05, 1.4)), -.02, 0, s)
    m.relief(F, niche_.buffer(.3).difference(niche_).intersection(box(-9, 1.4, 9, 99)), 0, .16, s)
    m.relief(F, disc(0, 14.0, .8, 6), -.85, -.4, s)                                                          # a shield under the arch
    for e in (-1, 1):
        figures.put(m, F, "angel", e * 1.7, 13.0, -.55, 1.5, s, flip=e < 0, version="tiny", behind=0, tilt=e * -18)
        for x in (5.7, 4.4):
            pilaster(m, F, e * x, .8, 15.6, .42, .26, s, "corinthian", 1.4)
        m.block(F, *sorted((e * 3.7, e * 6.6)), CP.FOOT, .8, 0, .5, s)
    Q.beamed(m, F, -6.7, 6.7, 15.6, 17.6, 0, .75, s)
    figures.pediment(m, F, 6.7, 17.9, lambda x: 3.2 * (1 - abs(x) / 6.7), s, 5, .35, middle=("madonna",), version="tiny")
    m.relief(F, Polygon([(-6.9, 17.6), (6.9, 17.6), (0, 21.3)]), -1.6, .02, s, back=True)
    for e in (-1, 1):
        coping(m, F, (e * 7.5, 17.6), (0, 21.3), 0, 1.6, .75, s, high=.42)
    FR.gable_roof(m, (0, 0), (-8.0, 0), 6.9, 17.7, 21.4, LEAD, .3)
    A = Frame((-.9, 0, 0), (1, 0, 0))                                                                         # the cross with its angels, of bronze
    m.block(A, -1.5, 1.5, 20.6, 22.0, -.8, .8, s)
    m.lathe((-.9, 0, 22.0), [(1.3, 0), (1.1, .8), (.4, 1.3), (.16, 1.4), (.16, 1.5)], 10, VERDIGRIS)
    m.block(A, -.13, .13, 23.0, 27.4, -.13, .13, VERDIGRIS)
    m.block(A, -1.05, 1.05, 25.7, 25.96, -.13, .13, VERDIGRIS)
    for e in (-1, 1):
        figures.put(m, A, "angel", e * 1.1, 22.2, .3, 2.6, VERDIGRIS, flip=e < 0, version="light", tilt=e * -14)
        T = (-3.4, e * 8.9)                                                                                   # the round turrets
        m.lathe((*T, 0), [(2.35, CP.FOOT), (2.35, 1.6), (2.05, 1.8), (2.05, 14.6), (2.45, 14.8), (2.45, 15.4), (2.1, 15.5), (2.1, 16.4), (2.3, 16.5), (1.95, 17.6), (1.1, 18.8), (.35, 19.4), (.35, 20.0), (0, 20.5)], 16, s)
        for y in (6.4, 11.2):
            m.lathe((*T, 0), [(2.05, y), (2.3, y + .15), (2.3, y + .4), (2.05, y + .5)], 16, s)
        for a in np.linspace(0, math.pi * 2, 9)[:-1]:
            d = np.array([math.cos(a), math.sin(a), 0])
            W = Frame(np.array([*T, 0]) + d * 2.0, d)
            m.relief(W, disc(0, 13.1, .42, 5), 0, .10, DARK)
            m.relief(W, disc(0, 13.1, .58, 5).difference(disc(0, 13.1, .42, 5)), 0, .16, s)
    # The crest, and the vases around the roof.
    for u0, u1 in ((-28.0, -11.8),):
        m.block(Frame(((u0 + u1) / 2, 0, 0), (0, 1, 0)), (u0 - u1) / 2, (u1 - u0) / 2, 30.4, 30.9, -.35, .35, VERDIGRIS)
        for x in np.arange(u0, u1 + .1, .9):
            m.buds((x, 0, 31.2), (.2, .06, .42), VERDIGRIS)
    for u in np.arange(-26, -6, 4.8):
        for e in (-1, 1):
            urn(m, (u, e * 8.75, 16.9), 1.6, s)


# --- Notre-Dame-du-Rosaire, Les Lilas ---------------------------------------------------------------------------------------------------------------------------------------------------------

def lilas(m, F, w, walls, ridge, st, finish):
    """The church that stood here in 1984, a wide hall of brick with a skylight on its roof of tiles, seen in aerial photos only (it was torn down after 2003). Its front is invented."""
    b, s = BRICK, STONE
    door = lunette(m, F, 0, 2.1, 0, 2.9, 0, s)
    side = [arched(m, F, e * 4.6, 2.2, 1.2, 3.2, s, bars=3) for e in (-1, 1)]
    trio = [arched(m, F, x, 6.8, .9, 2.6 if x else 3.2, s, bars=2) for x in (-1.5, 0, 1.5)]
    slab(m, F, Polygon([(-w, CP.FOOT), (w, CP.FOOT), (w, walls + .2), (0, ridge + .5), (-w, walls + .2)]), [door, *side, *trio], .4, b, body=1.0)
    for e in (-1, 1):
        coping(m, F, (e * (w + .3), walls), (0, ridge + .45), 0, 1.0, .25, s, high=.35)
        quoins(m, F, e * w, 0, walls, -e, s)
        for x in (3.0,):
            m.block(F, e * x - .35, e * x + .35, CP.FOOT, walls + 1.6, 0, .3, b)
    m.ledge(F, -w, w, 6.0, .3, 0, .2, s)
    SM.bell_gable(m, F, 0, ridge + .5, .9, 2.4, b)
    L = (-24.0, -9.0)                                                                                          # the skylight
    for e in (-1, 1):
        W = Frame((sum(L) / 2, e * 1.7, 0), (0, e, 0))
        m.block(W, -7.5, 7.5, ridge - 1.4, ridge + .8, -.3, 0, GLASS)
        for x in np.arange(-7.5, 7.6, 1.25):
            m.block(W, x - .05, x + .05, ridge - 1.4, ridge + .8, 0, .06, IRON)
    FR.gable_roof(m, (L[0], 0), (L[1], 0), 1.7, ridge + .8, ridge + 1.5, TILE, .3)
    for u, d in ((L[0], -1), (L[1], 1)):
        m.relief(Frame((u, 0, 0), (d, 0, 0)), Polygon([(-1.7, ridge - 1.4), (1.7, ridge - 1.4), (1.7, ridge + .8), (0, ridge + 1.5), (-1.7, ridge + .8)]), -.1, 0, b)


# --- Saint-Jacques, Neuilly, and La Bienheureuse-Isabelle -----------------------------------------------------------------------------------------------------------------------------------------

def jacques_neuilly(m):
    """1936: brown brick laid in ridges, a door that opens in ever smaller pointed arches, two bells in the wall above, and a gable with the letters IHS; low wings at both sides."""
    b, F = BRICK, Frame((.3, .9, 0), (1, 0, 0))
    holes = [lancet(m, F, e * .95, 5.4, .62, 3.6, b) for e in (-1, 1)]
    bells = [round_top(.8, 1.35, e * .85, 10.4, 5) for e in (-1, 1)]
    for e, q in zip((-1, 1), bells):
        m.relief(F, q, -.75, -.7, DARK, sides=False)
        m.lathe(F.at([e * .85, 10.55], -.3), [(.3, 0), (.22, .25), (.17, .55), (0, .65)], 8, BROWN)
    top = [(-3.1, CP.FOOT), (3.1, CP.FOOT), (3.1, 11.0), (2.4, 11.9), (1.9, 11.6), (1.75, 12.2), (0, 14.4), (-1.75, 12.2), (-1.9, 11.6), (-2.4, 11.9), (-3.1, 11.0)]
    slab(m, F, Polygon(top), [*holes, *bells, pointed(3.4, 1.8, 4.7, 0, 0, 8)], .75, b, body=2.6)
    for k in range(5):                                                                                          # the arches of the door
        w0, w1 = 3.4 - k * .38, 3.4 - (k + 1) * .38
        q = pointed(w0, 1.8 - k * .02, 4.7 - k * .42, 0, 0, 8).difference(pointed(w1, 1.8, 4.7 - (k + 1) * .42, 0, 0, 8))
        m.relief(F, q, -1.6, -.2 * k - .1, b)
    m.relief(F, pointed(1.5, 1.8, 2.6, 0, 0, 6), -1.5, -1.45, WOOD, sides=False)
    m.relief(F, pointed(4.4, 2.0, 5.6, 0, 0, 8).difference(pointed(3.4, 1.8, 4.7, 0, 0, 8)), 0, .14, b)
    for e in (-1, 1):
        for x, y in ((2.6, 10.4), (1.75, 9.6)):
            m.block(F, e * x - .28, e * x + .28, CP.FOOT, y, 0, .5 if x > 2 else .25, b)
            m.strip(F, e * x - .28, e * x + .28, [(.5 if x > 2 else .25, y), (0, y + .9)], b)
        coping(m, F, (e * 1.95, 12.0), (0, 14.35), 0, .8, .12, WHITE, high=.2)
        coping(m, F, (e * 3.2, 10.9), (e * 2.4, 11.85), 0, .8, .12, WHITE, high=.18)
    FR.letters(m, F, "IHS", 0, 12.1, 1.0, .01, .1, .16, WHITE, gap=.4, wide=.62)
    m.block(F, -.05, .05, 14.4, 15.8, -.35, -.25, WHITE)
    m.block(F, -.45, .45, 15.1, 15.2, -.35, -.25, WHITE)
    for y in np.arange(5.0, 10.2, .36):                                                                          # courses that stand out
        for a, c in ((-2.3, -1.45), (-.45, .45), (1.45, 2.3)):
            m.block(F, a, c, y, y + .12, 0, .05, b)


def wings(plans):
    """The two low houses at the sides of Saint-Jacques, without its hall."""
    return [g for g in shapely.get_parts(solid(plans).difference(box(-40, -3.6, 2, 5.4))) if g.area > 8]


def jacques(m, plans):
    b = BRICK
    hall_ = box(-23.8, -3.4, -2.0, 5.2)
    inner = box(-23.8, -3.4, 0, 5.2)
    parts = wings(plans)

    def side(p, q, under, top, n):
        W, l = between(p, q)
        foot, holes = CP.FOOT if under is None else under, []
        c = (np.asarray(p) + np.asarray(q)) / 2
        if under is None and l > 3 and top < 8:
            count = max(int(l / 2.9), 1)
            for i in range(count):
                x = -l / 2 + (i + .5) * l / count
                holes.append(square(m, W, x, 4.2, 1.3, 1.5, 2, 2, WHITE, 0, .25, .12))
                q_ = pointed(1.6, 1.5, 2.6, x, .2, 5)
                holes.append(q_)
                m.relief(W, q_, -.4, -.36, DARK, sides=False)
        elif top > 7 and abs(n[1]) > .9 and l > 8 and foot < 4:
            for x in np.arange(-l / 2 + 2.2, l / 2 - 1.2, 3.4):
                holes.append(lancet(m, W, x, max(foot + .5, 3.6), 1.0, 3.2, b))
        wall(m, W, 0, box(-l / 2 - .01, foot, l / 2 + .01, top), holes, .4, b)
        m.block(W, -l / 2, l / 2, top - .12, top + .4, -.3, .1, b)
    CP.shell(m, [(hall_, 8.2, None, side), *[(g, 6.7, None, side) for g in parts]], .1)
    FR.gable_roof(m, (-23.8, .9), (-2.0, .9), 4.3, 8.2, 11.2, TILE, .3)
    for u, d in ((-23.8, -1), (-2.0, 1)):
        m.relief(Frame((u, .9, 0), (d, 0, 0)), Polygon([(-4.3, 8.0), (4.3, 8.0), (0, 11.3)]), -.3, 0, b)
    for g in parts:
        LV.flat(m, g, 6.7, LEAD)
    jacques_neuilly(m)
    return shapely.union_all([inner, *parts, box(-2.4, -2.3, .4, 4.1)])


def isabelle(m, plans):
    """1960s: a white box that hangs over a foot of slate, under a roof like a sail that is highest in front."""
    s, foot = TRAVERTINE, SLATE
    base = solid(plans).intersection(box(-60, -8.2, 1, 8.4))
    low = solid(plans).difference(base.buffer(.05))
    top = Polygon([(1.2, -7.6), (1.2, 7.4), (-31.6, 5.6), (-31.4, -6.2)])
    ridge, high = 1.2, lambda u, v: 10.4 + 1.5 * max(0, 1 - abs(v - .6) / 7.6) + max(u + 12, 0) * .09

    def below(p, q, under, t, n):
        W, l = between(p, q)
        f, holes = CP.FOOT if under is None else under, []
        if n[0] > .9 and l > 8:
            holes = [box(-2.6, 0, 1.8, 3.1)]
            m.block(W, -2.6, 1.8, 0, 3.1, -.4, -.3, WOOD)
            for x in np.arange(-2.6, 1.9, .55):
                m.block(W, x - .025, x + .025, 0, 3.1, -.3, -.26, DARK)
        wall(m, W, 0, box(-l / 2 - .01, f, l / 2 + .01, t), holes, .4, foot)
        rough(m, W, box(-l / 2, max(f, -.6), l / 2, t - .05), holes, foot, 3, (.16, .28), (.5, 1.4), (.01, .06))
    CP.shell(m, [(base, 4.0, None, below), *[(g, 3.2, None, below) for g in shapely.get_parts(low) if g.area > 6]], .1)
    for g in shapely.get_parts(low):
        LV.flat(m, g, 3.2, LEAD)
    LV.flat(m, base, 4.0, foot)
    c = np.array(top.exterior.coords)[:-1]
    for a, b in zip(c, np.roll(c, -1, 0)):
        W, l = between(a, b)
        if W.n @ (np.append((a + b) / 2, 0) - [-15, 0, 0]) < 0:
            a, b = b, a
            W, l = between(a, b)
        xs = np.linspace(-l / 2, l / 2, 9)
        y = [high(*W.at([x, 0], 0)[:2]) for x in xs]
        shape = Polygon([(-l / 2, 3.9), (l / 2, 3.9), *list(zip(xs, y))[::-1]])
        holes = []
        if abs(W.n[1]) > .9:                                                                                       # a tall window close to the front, and narrow ones along the hall
            e = 1 if W.r[0] > 0 else -1
            for x, w in ((e * (l / 2 - 1.3), 1.5), *[(e * (l / 2 - 6 - 4.4 * i), .5) for i in range(5)]):
                q = box(x - w / 2, 4.3, x + w / 2, 9.9)
                holes.append(q)
                m.relief(W, q, -.3, -.27, GLASS, sides=False)
                for k in range(1, 4):
                    m.block(W, x - w / 2, x + w / 2, 4.3 + k * 1.4 - .04, 4.3 + k * 1.4 + .04, -.27, -.2, IRON)
        if W.n[0] > .9:
            m.block(W, -.05, .05, 6.6, 9.9, .1, .2, IRON)
            m.block(W, -1.3, 1.3, 8.7, 8.8, .1, .2, IRON)
        wall(m, W, 0, shape, holes, .3, s)
        for yy in np.arange(4.9, 10, .95):
            m.relief(W, box(-l / 2, yy - .012, l / 2, yy + .012).difference(shapely.union_all(holes).buffer(.05) if holes else Polygon()), 0, .008, CONCRETE, sides=False)
        m.block(W, -l / 2, l / 2, 3.8, 4.0, -.6, .02, s)
    us, vs = np.linspace(-32.2, 2.6, 9), np.linspace(-1, 1, 9)
    grid = [[np.array([u, .6 + v * (8.6 - (2.6 - u) * .055), 0]) for v in vs] for u in us]
    for row in grid:
        for p in row:
            p[2] = high(p[0], p[1]) + .12
    for i in range(8):
        for j in range(8):
            q = [grid[i][j], grid[i + 1][j], grid[i + 1][j + 1], grid[i][j + 1]]
            plane(m, [*q], LEAD)
            plane(m, [p - UP * .3 for p in q[::-1]], SMOKE)
    for i in range(8):                                                                                              # the edge of the sail
        for a, b in ((grid[i][0], grid[i + 1][0]), (grid[i + 1][8], grid[i][8])):
            m.quads([[a - UP * .3, b - UP * .3, b, a]], [np.array([0, -1.0 if a is grid[i][0] else 1.0, 0])], SMOKE)
        for r, n in ((8, 1.0), (0, -1.0)):
            a, b = (grid[r][i], grid[r][i + 1]) if n > 0 else (grid[r][i + 1], grid[r][i])
            m.quads([[a - UP * .3, b - UP * .3, b, a]], [np.array([n, 0, 0])], SMOKE)
    return shapely.union_all([base, low])


def bernadette(m, plans):
    """Levallois, 1930s. No photograph found: a flat hall of brick, a taller part at the back and a small bell tower, as the scan has them; the windows are invented."""
    b, s = BRICK, TRAVERTINE
    whole = solid(plans)
    tall, choir = box(-22.4, 1.2, -16.0, 6.9), box(-22.6, -7.2, -5.0, -3.2)
    hall_ = whole.difference(tall.union(choir).buffer(.02))

    def side(p, q, under, top, n):
        W, l = between(p, q)
        foot, holes = CP.FOOT if under is None else under, []
        if n[0] > .9 and l > 8 and under is None:
            holes.append(gate(m, W, 0, 2.6, 2.4, 3.9, 3, None, lintel=2.6, field=None, step=.3, narrow=.24, round_=True, finish=s))
            holes.append(claustra(m, W, 0, 5.4, 4.2, 3.6, 0, s))
            for x in (-4.8, 4.8):
                holes += slits(m, W, x, 2.4, .5, 5.6, 2, .5)
            m.block(W, -.12, .12, 9.2, 13.0, -.1, .15, s)
            m.block(W, -.9, .9, 11.6, 11.84, -.1, .15, s)
        elif l > 6 and top < 12:
            for x in np.arange(-l / 2 + 1.8, l / 2 - 1, 3.0):
                holes += slits(m, W, x, max(foot, 0) + 3.0, .7, max(top - max(foot, 0) - 5.0, 1.0), 1)
        elif top > 16 and l > 3:
            holes += slits(m, W, 0, 13.4, .42, 2.8, 4, .4, SMOKE)
        wall(m, W, 0, box(-l / 2 - .01, foot, l / 2 + .01, top), holes, .4, b)
        m.block(W, -l / 2, l / 2, top - .3, top + .2, -.3, .1, s)
    CP.shell(m, [(hall_, 10.2, None, side), (tall, 17.6, None, side), (choir, 14.2, None, side)], .1)
    for g, h in ((hall_, 10.2), (tall, 17.6), (choir, 14.2)):
        LV.flat(m, g, h, LEAD)
    cross_on(m, -19.2, 4.0, 17.8, 3.0)
    return whole


# --- Notre-Dame-d'Espérance, Ivry --------------------------------------------------------------------------------------------------------------------------------

def ivry_esperance(m, F, w, walls, ridge, st, finish):
    """The church of the workers' quarter behind the Porte d'Ivry: millstone rubble, a row of gables along one side, a white porch, and a tower as in Lombardy. Only the tower and the porch are in photographs."""
    s, white = STONE, WHITE
    holes = [arched(m, F, x, y, .8, 2.3, s) for x, y in ((-1.9, 5.6), (-.4, 6.6), (1.1, 6.6), (2.6, 5.6))]
    slab(m, F, Polygon([(-5.2, CP.FOOT), (6.5, CP.FOOT), (6.5, 8.8), (0, 13.6), (-5.2, 9.8)]), holes, .45, ROCK, body=1.0)
    for a, b in (((6.8, 8.6), (0, 13.6)), ((-5.2, 9.75), (0, 13.6))):
        coping(m, F, a, b, 0, .9, .18, s, high=.3)
    P = F.moved(0, 0, 2.0)                                                                                # the porch
    q = lunette(m, P, -2.6, 1.7, .15, 2.7, 0, white, wood=CLAY, deep=.3)
    small = [arched(m, P, x, 1.7, .55, 1.0, white, deep=.25, trim=.1) for x in (-.2, 1.1, 2.4, 3.7, 5.0)]
    slab(m, P, box(-5.0, CP.FOOT, 6.4, 3.7), [q, *small], .3, white, body=.4)
    for x, d in ((-5.0, -1), (6.4, 1)):
        W = Frame(P.at([x, 0], -1.0), d * F.r)
        m.block(W, -1.0, 1.0, CP.FOOT, 3.7, -.3, 0, white)
    plane(m, [P.at([-5.2, 3.7], .3), P.at([6.6, 3.7], .3), P.at([6.6, 4.9], -2.0), P.at([-5.2, 4.9], -2.0)], TILE)
    for x in (-5.0, 6.4):
        plane(m, [P.at([x, 3.7], 0), P.at([x, 3.7], -2.0), P.at([x, 4.85], -2.0)], white)
    m.block(P, -5.2, 6.6, 3.55, 3.7, -.1, .32, BROWN)


def ivry_tower(m):
    u, v, r, s = -1.85, -8.1, 2.85, ROCK

    def holes(k, T):
        out = [arched(m, T, x, 19.6, 1.15, 3.0, STONE, louvre=BROWN) for x in (-.95, .95)]
        out.append(arched(m, T, 0, 15.2, .95, 2.7, STONE))
        return out + ([arched(m, T, 0, 9.6, .95, 2.7, STONE, glass=CONCRETE)] if k in (0, 3) else [])
    bell_tower(m, u, v, r, 23.4, holes, s, (19.0,), 0, False)
    rough_ = [(k, T) for k, T in sides_of(u, v, r)]
    for k, T in rough_:
        m.block(T, -r, r, 22.75, 23.4, 0, .06, STONE)
    k = math.sqrt(2)
    m.lathe((u, v, 0), [((r - .1) * k, 23.3), ((r + .75) * k, 23.3), ((r + .75) * k, 23.45), ((r - .45) * k, 24.3)], 4, BROWN, True, math.pi / 4)
    for i, T in sides_of(u, v, r - .5):                                                                  # the open storey above
        q = [round_top(.72, 1.35, x, 24.5, 5) for x in (-1.05, 0, 1.05)]
        for h in q:
            m.relief(T, h, -.35, -.3, DARK, sides=False)
            m.relief(T, h.buffer(.14).difference(h).intersection(box(-9, 25.4, 9, 99)), 0, .08, STONE)
        wall(m, T, 0, box(-r + .5, 24.0, r - .5, 26.3), q, .35, STONE)
    m.lathe((u, v, 0), [((r - .6) * k, 26.2), ((r + .45) * k, 26.2), ((r + .45) * k, 26.35), (.05, 28.0)], 4, BROWN, True, math.pi / 4)
    CP.cross_on(m, u, v, 27.9, 1.3)
    for i, c in enumerate((-11.1, -17.6, -23.9)):                                                         # the three gables, each with three tall windows
        W = Frame((c, -10.7, 0), (0, -1, 0))
        q = [arched(m, W, x, 2.4, .85, h, STONE, deep=.3, trim=.12) for x, h in ((-1.15, 3.0), (0, 3.8), (1.15, 3.0))]
        slab(m, W, Polygon([(-3.15, CP.FOOT), (3.15, CP.FOOT), (3.15, 7.0), (0, 9.7), (-3.15, 7.0)]), q, .35, s, body=.6)
        for e in (-1, 1):
            coping(m, W, (e * 3.2, 6.9), (0, 9.7), 0, .5, .12, STONE, high=.24)


SIZES = {
    "issy_etienne": dict(naves=[(-34.5, 0.0, 0.0, 4.4, 11.6, 18.0, "g", "f")], low=[(box(-34.6, -12, 2, 12), 8.8, 10.8)], blocks=[(LineString([(-50.4, -4.4), (-34.4, 3.4)]).buffer(3.6, cap_style="flat"), 7.8, 11.2)],
                         face="issy_etienne", body=box(-34.6, -8.9, -1.0, 9.0), style=dict(R, low=(1.3, 3.6), high=(.9, 1.0), butt=(.8, .6)), towers=[("drawn", -1.95, -6.35, 2.6, Q.nothing_more)]),
    "vanves": dict(naves=[(-12.2, 0.0, 0.0, 4.4, 11.4, 17.9, "x", "f"), (-25.4, -12.2, 0.0, 4.5, 14.2, 21.0, "h", "g")], low=[(box(-26, -12, 2, 12), 6.6, 9.8), (None, 5.4, None)], face="vanves", extra="vanves_tower",
                   body=box(-60, -30, -1.0, 9.1), style=dict(G, low=(1.6, 3.4), high=(1.6, 3.2), butt=(.6, .6), tip=0)),
    "malakoff": dict(naves=[(-26.2, 0.0, 0.0, 6.3, 12.2, 15.8, "g", "f")], low=[(box(-26.2, 6, 2, 11), 3.9, None, dict(R, butt=(.02, .02))), (None, 5.6, 8.6)], face="malakoff", finish=FR.CREAM, body=box(-60, -30, -.9, 30), style=dict(R, high=(1.6, 4.4), low=(1.0, 1.4), butt=(.7, .2)),
                     rounds=[(-26.4, 0.0, 3.0, 9.0, 10.8)]),
    "gentilly_saturnin": dict(naves=[(-17.6, -1.1, .1, 8.1, 8.0, 13.1, "h", "h")], low=[(box(-18, -9, 0, 9), 7.8, None), (None, 7.4, 9.4)], extra="gentilly", body=box(-60, -30, -.9, 30), style=dict(G, high=(1.7, 4.4), low=(1.6, 4.0), butt=(.7, .7), tip=0, pitch=3.9),
                     towers=[("drawn", -2.1, 6.05, 2.4, Q.nothing_more)]),
    "agnes": "agnes",
    "anges": dict(naves=[(-25.0, 0.0, 0.0, 7.6, 6.0, 16.0, "g", "f"), (-28.4, -25.0, 0.0, 4.9, 6.2, 13.2, "a", "x")], arms=[(-12.2, 6.3, -12.0, 11.8, 7.2, 18.2, "g", "g")], low=[(None, 5.0, None)], face="anges", finish=BRICK, cover=TILE,
                  body=box(-60, -30, -1.0, 7.9), style=dict(G, high=(1.0, 2.6), low=(.9, 2.0), butt=(.6, .3), tip=0)),
    "pantin_germain": dict(naves=[(-35.0, -4.1, 0.0, 9.4, 10.6, 19.0, "h", "f")], low=[(None, 1.4, None, dict(R, butt=(.02, .02)))], face="pantin", finish=FR.CREAM, cover=SLATE, body=box(-60, -30, -5.1, 30), style=dict(R, high=(1.9, 4.4), butt=(.9, .8)),
                   towers=[("drawn", -7.2, 8.15, 3.2, Q.nothing_more)]),
    "bagnolet": dict(naves=[(-31.0, 0.0, 0.0, 8.1, 6.4, 13.4, "h", "f")], low=[(box(-32, -12, 0, 12), 5.0, 6.8), (None, 5.2, None)], face="bagnolet", finish=FR.CREAM, cover=TILE, body=box(-60, -30, -1.0, 30), style=dict(R, high=(1.4, 2.6), low=(1.2, 2.2), butt=(.8, .5)),
                     towers=[("drawn", -2.7, -5.3, 2.9, Q.nothing_more)]),
    "issy_chapelle": dict(naves=[(-28.5, -2.6, 0.0, 8.7, 16.8, 30.4, "a", "h")], low=[(box(-28, -20, -14, 20), 6.4, None), (None, 6.2, 7.6)], extra="issy_chapelle", body=box(-60, -30, -2.6, 30), style=dict(C, high=(2.4, 7.0), low=(1.6, 3.2), butt=(1.0, .5), rail=1.1, over=7.0)),
    "lilas_rosaire": dict(naves=[(-32.0, 0.0, 0.0, 7.6, 7.6, 11.4, "g", "f")], low=[(None, 4.0, None, dict(R, butt=(.02, .02), low=(1.2, 1.2)))], face="lilas", finish=BRICK, cover=TILE, style=dict(R, high=(1.4, 3.4))),
    "jacques_neuilly": "jacques", "isabelle": "isabelle", "bernadette": "bernadette",
    "ivry_esperance": dict(naves=[(-27.0, 0.0, 0.0, 5.0, 10.2, 13.2, "g", "f"), (-32.5, -27.0, .4, 4.4, 7.0, 9.0, "h", "g")], arms=[(c, 3.05, -10.6, 0.0, 7.0, 9.5, "x", "x") for c in (-11.1, -17.6, -23.9)],
                           low=[(None, 8.4, 10.4)], face="ivry_esperance", extra="ivry_tower", finish=ROCK, cover=CLAY, body=box(-27.0, -10.2, -1.0, 30).union(box(-33, -6, -26, 6)), style=dict(R, high=(1.0, 2.6), low=(1.1, 3.0), butt=(.6, .3)),
                           towers=[("drawn", -1.85, -8.1, 2.85, Q.nothing_more)]),
}

PLACES = {
    "issy_etienne": (646881.3, 6858331.8, -170.2, 59.21, ("0000000240627342",)),
    "vanves": (647577.1, 6858126.2, 169.9, 47.00, ("0000000240630562", "0000000240630561")),
    "malakoff": (648998.4, 6858018.4, 18.4, 66.79, ("0000000240213504",)),
    "gentilly_saturnin": (652377.8, 6857462.8, -161.8, 41.69, ("0000000243308447",)),
    "agnes": (657502.5, 6857441.0, 116.6, 34.04, ("0000000242671405",)),
    "anges": (660067.9, 6857435.4, -46.1, 35.78, ("0000000334847336",)),
    "pantin_germain": (656959.9, 6866028.9, -168.7, 59.12, ("0000000246477457",)),
    "bagnolet": (657490.6, 6863528.6, 151.6, 85.32, ("0000000245951385",)),
    "issy_chapelle": (646974.7, 6858606.2, -141.6, 35.40, ("0000002204245687",)),
    "lilas_rosaire": (657049.0, 6864546.0, -83.2, 116.4, ("0000000318254751", "0000000356501552")),
    "jacques_neuilly": (646410.2, 6865964.3, 34.1, 31.37, ("0000000240290790", "0000000240290789")),
    "isabelle": (645072.6, 6864348.0, 158.5, 29.50, ("0000000240288265",)),
    "bernadette": (647081.3, 6866278.8, -148.8, 31.58, ("0000000240296153",)),
    "ivry_esperance": (653874.6, 6857720.8, 116.7, 62.19, ("0000000244333660",)),
}
SLOPES = {"pantin_germain": -4.0, "issy_etienne": -3.0, "lilas_rosaire": -3.0}


def build(name, homes, survey, part=0):
    CP.FOOT = SLOPES.get(name, -2.6)
    size = SIZES[name]
    if isinstance(size, str):
        return PA.placed(PLACES[name], globals()[size], homes, survey, part)
    size = {k: globals()[v] if k in ("face", "extra") and isinstance(v, str) else v for k, v in size.items()}
    return PA.placed(PLACES[name], lambda m, plans: church(m, plans, **size), homes, survey, part)


USES = (CP, SM, CY, CZ, Q, PD, figures, FR)
