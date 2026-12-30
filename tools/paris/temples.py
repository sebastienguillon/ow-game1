"""The Protestant churches (temples) and the synagogues, with the churches of the Swedes, the Americans on the quay, the Christian Scientists, the Adventists and the Antoinists.

They work like those of churches_small.py and churches_more.py: sizes for `church` read from the laser scan, and a front of each one's own, drawn from photographs by eye.
The Billettes have the one cloister of the Middle Ages that is left in Paris: one walks into it from Rue des Archives (`walks` has its low walls).
Left out, because they are ordinary houses or newer than 1984: the Scots Kirk, Saint Michael's, the synagogue of Rue Copernic.
"""
import math

import numpy as np
import shapely
from shapely.geometry import LineString, Point, Polygon, box

import churches_more as CY
import churches_parish as CP
import churches_small as SM
import church_fronts as Q
import figures
import fronts as FR
import palaces as PA
from churches import SLATE, TILE, between, column, plane, round_top
from churches_more import SIDES, barrel
from churches_parish import CLASSIC, GOTHIC, MODERN, ROCK, ROMAN, beam_on, church, cross_on, hood, pillar, urn
from churches_small import FR_door, arch_ring, belfry, cross_of_stone, loggia, on_arch, slab, square, stairs_
from churches_west import TRAVERTINE
from church_fronts import bay, bumps, coping, gate, lattice, lunette, pier, quoins, tracery
from fire_stations import GATE_GREEN as GREEN
from monuments import SCARLET, station_clock
from monuments_centre import pipe
from monuments_east import BRICK
from monuments_south import CONCRETE
from monuments_west import shell as MWshell
from notre_dame import DARK, GLASS, IRON, LEAD, STONE, UP, WOOD, Frame, disc, pointed, wall
from palaces import VERDIGRIS
from towers import BROWN, SMOKE

LV, GOLD, CLAY = CP.LV, 8, CP.CLAY
WHITE = LV.PAINT
G, R, C, M = GOTHIC, ROMAN, CLASSIC, MODERN


# --- Tools ---------------------------------------------------------------------------------------------------------------------------------------------------

def on(u, v=0.0, way=(1, 0)):
    """The board of a front at (u, v)."""
    return Frame((u, v, 0), (*way, 0))


def behind(p, q, back):
    """The ground behind a slanted front from p to q, as far away as `back`."""
    p, q = np.array(p, float), np.array(q, float)
    d = (q - p) / np.hypot(*(q - p))
    n = np.array([d[1], -d[0]])
    a, b = p - d * 60 - n * back, q + d * 60 - n * back
    return Polygon([a, b, b - n * 160, a - n * 160])


def stair_rail(m, p, q, high=.95, step=.16):
    """An iron railing from p to q (points of the floor), level or down a flight of stairs."""
    p, q = np.array(p, float), np.array(q, float)
    l = float(np.hypot(*(q - p)[:2]))
    n, r = max(int(l / step), 1), (q - p) / l
    side = np.cross(UP, r)
    side = side / np.linalg.norm(side)
    at = lambda t, y, w: p + r * t + UP * y + r * [1, 1, 0] * w
    flat = [[at(t, 0, -.012), at(t, 0, .012), at(t, high, .012), at(t, high, -.012)] for t in np.linspace(0, l, n + 1)]
    flat += [[at(0, y, 0), at(l, y, 0), at(l, y + .05, 0), at(0, y + .05, 0)] for y in (.08, high - .02)]
    flat = np.array(flat)
    m.quads(flat, np.tile(side, (len(flat), 1)), IRON)
    m.quads(flat[:, ::-1], np.tile(-side, (len(flat), 1)), IRON)


def houses(m, F, x0, x1, top, rows, xs, w=1.0, finish=STONE, holes=(), trim=.12, bar=IRON, deep=.3, body=.5, cornice=.4, iron=False, shutters=False):
    """The plain front of a house. rows: [(sill, height)], xs: the middles of its windows."""
    holes = list(holes)
    for y, h in rows:
        for x in xs:
            holes.append(square(m, F, x, y, w, h, 2, 3, finish, 0, deep, trim, bar=bar))
            if iron:
                FR.railing(m, F, x - w / 2 - .1, x + w / 2 + .1, y, .8, 0, .16, slab=False)
            if shutters:
                for e in (-1, 1):
                    m.block(F, *sorted((x + e * (w / 2 + .08), x + e * (w + .02))), y + .02, y + h - .02, 0, .05, WHITE)
    slab(m, F, box(x0, CP.FOOT, x1, top), holes, deep, finish, body=body)
    if cornice:
        m.ledge(F, x0, x1, top - .35, .35, 0, cornice, finish)


def rose_window(m, F, x, y, r, finish=STONE, n=8, deep=.3):
    """A round window with petals around an eye. Returns its hole."""
    whole, out = disc(x, y, r, 8), [disc(x, y, r * .16, 4)]
    for a in np.arange(n) * 2 * math.pi / n:
        d, half = np.array([math.cos(a), math.sin(a)]), math.pi / n
        r1 = r * .92 / (1 + math.sin(half) * .82)                                                       # round ends that just miss each other and the rim
        q = shapely.union(disc(*(d * r1), r1 * math.sin(half) * .82, 3), disc(*(d * r * .34), r * .34 * math.sin(half) * .62, 2)).convex_hull
        out.append(shapely.affinity.translate(q, x, y))
    m.relief(F, whole, -deep, -deep + .02, GLASS, sides=False)
    m.relief(F, whole.difference(shapely.union_all(out)), -deep + .02, -deep + .22, finish)
    m.relief(F, disc(x, y, r + .22, 8).difference(whole), 0, .12, finish)
    return whole


def spin_windows(m, u, v, r, sides, k, a0, make):
    """Something on each of k sides of a round tower: make(board)."""
    for i in range(k):
        a = a0 + 2 * math.pi * i / k
        d = np.array([math.cos(a), math.sin(a), 0])
        make(Frame(np.array([u, v, 0]) + d * r * math.cos(math.pi / sides), d))


def vault(m, F, x0, x1, z0, z1, spring, crown, finish=STONE, n=6, ribs=.07):
    """A cross vault under a gallery, seen from below: one bay between x0 and x1, from z0 to z1 behind the board."""
    f = lambda t: np.maximum(1 - np.abs(2 * t - 1) ** 1.7, 0) ** .62
    s = np.linspace(0, 1, n + 1)
    y = lambda a, b: spring + (crown - spring) * np.maximum(f(a), f(b))
    P = lambda a, b: F.at([x0 + (x1 - x0) * a, float(y(a, b))], z0 + (z1 - z0) * b)
    for i in range(n):
        for j in range(n):
            q = np.array([P(s[i], s[j]), P(s[i + 1], s[j]), P(s[i + 1], s[j + 1]), P(s[i], s[j + 1])])
            k = np.cross(q[2] - q[0], q[3] - q[1])
            k = k / np.linalg.norm(k)
            m.quads([q], [k if k[2] < 0 else -k], finish)
    if ribs:
        for way in (0, 1):
            pipe(m, [P(t, 1 - t if way else t) - UP * .04 for t in np.linspace(0, 1, 2 * n + 1)], ribs, finish, 5)


# --- The Temple du Marais ----------------------------------------------------------------------------------------------------------------------------------------

def marais(m):
    """The chapel of the Visitation by François Mansart, 1634: a small Pantheon with a round-headed front on Rue Saint-Antoine."""
    s, F = STONE, on(16.5, .1)
    y, r = 9.9, 5.45
    eye = rose_window(m, F, 0, 10.35, 1.25, s, 8, .5)
    door = FR_door(m, F, 0, 1.9, 1.95, 3.5, s, SCARLET, deep=.7, trim=.18)
    shape = shapely.union_all([round_top(2 * r, y + r, 0, 0, 16), box(-r, CP.FOOT, r, .1), *[Polygon([(e * 5.3, CP.FOOT), (e * a, CP.FOOT), (e * a, .7), (e * (a - .55), 2.2), (e * 5.7, 4.0), (e * 5.4, 6.2), (e * 5.3, 6.2)]) for e, a in ((-1, 6.0), (1, 6.7))]])
    slab(m, F, shape, [eye, door], .6, s, body=1.6)
    t = np.linspace(0, math.pi, 25)
    arc = lambda k: LineString(np.column_stack([k * np.cos(t), y + k * np.sin(t)]))
    m.relief(F, arc(r + .1).buffer(.28, cap_style="flat"), -1.4, .62, s, back=True)
    m.relief(F, arc(r - .35).buffer(.18, cap_style="flat"), 0, .36, s)
    m.relief(F, arc(4.05).buffer(.24, cap_style="flat"), 0, .16, s)
    m.buds(F.at(np.column_stack([(r - .72) * np.cos(t[1:-1:1]), y + (r - .72) * np.sin(t[1:-1:1])]), .06), (.14, .16, .14), s)
    m.relief(F, disc(0, 10.35, 1.85, 7).difference(disc(0, 10.35, 1.45, 7)), 0, .24, s)
    a = np.arange(16) * math.pi / 8
    m.buds(F.at(np.column_stack([1.68 * np.cos(a), 10.35 + 1.68 * np.sin(a)]), .22), (.16, .12, .16), s)
    for e in (-1, 1):
        m.ledge(F, *sorted((e * 3.7, e * 5.95)), 9.35, .5, 0, .5, s)
        m.block(F, *sorted((e * 4.0, e * 5.35)), 1.9, 9.3, 0, .14, s)
        for x in (1.4, 2.15):                                                                            # the porch: two pairs of columns
            m.block(F, e * x - .3, e * x + .3, CP.FOOT, 2.5, 0, 1.05, s)
            pillar(m, F.at([e * x, 2.5], .72), .23, 3.7, s, "ionic", False)
            m.block(F, e * x - .24, e * x + .24, 2.5, 6.1, 0, .16, s)
        figures.put(m, F, "river_woman", e * 1.55, 7.55, .72, 1.25, s, flip=e > 0, version="light")
        m.buds(F.at([[e * .55, 14.75], [e * .95, 14.35], [e * 1.35, 14.75]], .5), (.4, .3, .32), s)
    beam_on(m, F, -2.5, 2.5, 6.2, 7.1, 1.02, s, "plain", 0)
    hood(m, F, 0, 7.1, 2.75, 1.35, .95, "gable", s, .95)
    shield = shapely.transform(Point(0, 0).buffer(1, quad_segs=5), lambda q: q * [.62, .82] + [0, 14.9])
    m.relief(F, shield, 0, .75, s)
    m.relief(F, shield.buffer(.18).difference(shield), 0, .92, s)
    figures.put(m, F, "putto", 0, 15.6, .3, 1.0, s, version="tiny")
    # The stairs on both sides of the door.
    m.block(F, -2.6, 2.6, CP.FOOT, 1.95, 0, 2.7, s)
    for e in (-1, 1):
        for i in range(11):
            m.block(F, *sorted((e * (2.6 + i * .32), e * (2.6 + (i + 1) * .32))), CP.FOOT, 1.95 - (i + 1) * .165, .55, 2.7, s)
        for z in (.62, 2.62):
            stair_rail(m, F.at([e * 2.6, 1.95], z), F.at([e * 6.1, .16], z))
    stair_rail(m, F.at([-2.6, 1.95], 2.62), F.at([2.6, 1.95], 2.62))
    # The slates between the front and the dome, with a small lantern on them.
    barrel(m, (16.4, .1), (-1, 0), r, y, y + r - .1, 0, 3.4, SLATE, 16)
    m.lathe((12.0, 0, 0), [(4.4, 12.6), (3.9, 15.6), (3.2, 17.8), (2.2, 19.3), (1.1, 20.0)], 20, SLATE)
    m.lathe((12.0, 0, 0), [(1.15, 19.7), (1.15, 20.1), (.92, 20.2), (.92, 21.9), (1.15, 22.0), (1.15, 22.2)], 8, LEAD, True, math.pi / 8)
    m.lathe((12.0, 0, 0), [(1.1, 22.2), (.9, 22.8), (.3, 23.2), (.12, 23.5), (.3, 23.75), (.3, 24.0), (0, 24.2)], 10, LEAD)
    spin_windows(m, 12.0, 0, .92, 8, 8, 0, lambda W: m.relief(W, round_top(.42, 1.3, 0, 20.4, 3), .01, .03, DARK, sides=False))
    # The drum.
    c = (3.5, 0.0)
    m.lathe((*c, 0), [(8.0, CP.FOOT), (8.0, 19.0), (8.35, 19.1), (8.6, 19.5), (8.6, 19.8), (7.9, 20.0), (7.6, 20.0), (7.6, 21.7), (7.9, 21.9), (7.9, 22.1)], 32, s)

    def light_(W):
        q = round_top(2.0, 4.6, 0, 13.2, 6)
        m.relief(W, q, .02, .05, GLASS, sides=False)
        m.relief(W, q.buffer(.3).difference(q), -.1, .22, s)
        for x in (-.33, .33):
            m.block(W, x - .04, x + .04, 13.2, 17.6, .04, .1, IRON)
        for k in np.arange(14, 17.6, .8):
            m.block(W, -1, 1, k, k + .05, .04, .1, IRON)
    spin_windows(m, *c, 8.0, 32, 8, 0, light_)

    def strong(W):
        for x in (-.95, .95):
            m.block(W, x - .5, x + .5, CP.FOOT, 20.0, -.4, .75, s)
            m.strip(W, x - .5, x + .5, [(.75, 20.0), (-.3, 21.3)], s)
            urn(m, W.at([x, 20.2], .3), 2.4, s)
        m.ledge(W, -1.6, 1.6, 19.0, .9, 0, 1.05, s)
    spin_windows(m, *c, 8.0, 32, 8, math.pi / 8, strong)
    k = np.linspace(0, math.pi / 2, 9)
    line = np.column_stack([1.6 + 6.1 * np.cos(k), 22.0 + 4.7 * np.sin(k)])
    m.lathe((*c, 0), line, 32, SLATE)
    for i in range(16):
        a = i * math.pi / 8
        pipe(m, [np.array([c[0] + p * math.cos(a), c[1] + p * math.sin(a), h + .02]) for p, h in line], .1, LEAD, 4)
    m.lathe((*c, 0), [(2.2, 26.4), (2.2, 26.9), (1.75, 27.0), (1.75, 30.6), (2.15, 30.8), (2.15, 31.1), (1.9, 31.2), (1.75, 32.0), (1.2, 32.8), (.85, 33.1), (.85, 33.4), (.62, 33.6), (.1, 37.2), (.26, 37.4), (.26, 37.7), (0, 37.9)], 16, LEAD)
    spin_windows(m, *c, 1.75, 16, 8, 0, lambda W: m.relief(W, round_top(.72, 2.7, 0, 27.4, 4), .01, .04, DARK, sides=False))
    cross_on(m, *c, 37.8, 1.7)
    # The low house beside it.
    H = on(16.3, -7.65)
    q = [FR_door(m, H, .35, 1.25, .2, 2.7, s, SCARLET), square(m, H, .2, 4.7, 1.0, 1.6, 2, 3, s)]
    slab(m, H, box(-2.4, CP.FOOT, 2.3, 7.4), q, .3, s, body=.5)
    m.ledge(H, -2.4, 2.3, 7.05, .4, 0, .38, s)
    m.ledge(H, -2.4, 2.3, 3.9, .22, 0, .16, s)
    FR.steep(m, box(-2.0, -10.0, 16.2, -5.3), 7.4, 9.4, 1.2, 0)
    FR.dormer(m, H, .1, 7.5, 1.0, 1.35, "stone", -.25)


# --- The Temple de Pentemont ---------------------------------------------------------------------------------------------------------------------------------------

def pentemont(m):
    """The church of a rich convent, Contant d'Ivry, 1756: one great window like a fan above a flat gable, and a dome that few people notice."""
    s, F = STONE, on(18.5)
    holes = [FR_door(m, F, 0, 2.0, .5, 5.0, s, SMOKE, deep=.6)]
    for e in (-1, 1):
        x = e * 7.6
        holes.append(square(m, F, x, 2.0, 1.55, 4.0, 6, 9, s, trim=.24, deep=.35))
        hood(m, F, x, 6.75, 1.45, .85, .28, "gable", s, .3, False)
        holes.append(disc(x, 9.1, .68, 6))
        m.relief(F, holes[-1], -.35, -.33, GLASS, sides=False)
        for b in (x - .2, x + .2):
            m.block(F, b - .02, b + .02, 8.45, 9.75, -.33, -.28, IRON)
        m.block(F, x - .65, x + .65, 9.08, 9.12, -.33, -.28, IRON)
        m.relief(F, disc(x, 9.1, .98, 6).difference(holes[-1]), 0, .14, s)
        m.block(F, e * 1.75 - .6, e * 1.75 + .6, CP.FOOT, 1.1, 0, .8, s)
        pillar(m, F.at([e * 1.75, 1.1], .22), .42, 5.7, s, "ionic", False)
        for b in (5.6, 12.1):
            m.block(F, e * b - .38, e * b + .38, 1.0, 11.1, 0, .16, s)
        m.block(F, *sorted((e * 3.0, e * 12.45)), CP.FOOT, 1.0, 0, .2, s)
        coping(m, F, (e * 6.4, 12.0), (0, 14.7), 0, .9, .5, s, high=.42)
        m.buds(F.at([[e * .55, 9.5], [e * 1.1, 9.15], [e * .75, 10.2]], .5), (.38, .3, .42), s)
    beam_on(m, F, -2.5, 2.5, 6.8, 7.7, .72, s, "plain", 0)
    hood(m, F, 0, 7.7, 2.7, 1.35, .7, "round", s, .7)
    m.relief(F, shapely.transform(Point(0, 0).buffer(1, quad_segs=4), lambda q: q * [.55, .75] + [0, 9.95]), 0, .7, s)
    Q.beamed(m, F, -12.45, 12.45, 11.1, 12.1, 0, .45, s)
    slab(m, F, Polygon([(-12.4, CP.FOOT), (12.4, CP.FOOT), (12.4, 12.05), (6.4, 12.05), (0, 14.8), (-6.4, 12.05), (-12.4, 12.05)]), holes, .4, s, body=1.4)
    # The fan.
    L, y, r = F.moved(0, 0, -.8), 13.4, 3.1
    fan = disc(0, y, r, 9)
    cells = fan.difference(shapely.union_all([LineString([(0, y), (4 * math.cos(a), y + 4 * math.sin(a))]).buffer(.05) for a in np.linspace(.0, math.pi, 13)] + [Point(0, y).buffer(k, 9).boundary.buffer(.045) for k in (.9, 1.9)]))
    m.relief(L, fan, -.4, -.38, GLASS, sides=False)
    m.relief(L, fan.difference(cells), -.38, -.26, SMOKE)
    wall(m, L, 0, disc(0, y, r + 1.1, 9).intersection(box(-9, 11.9, 9, 30)), [fan], .4, s)
    for a, b, z in ((r + .75, r + 1.2, .45), (r + .1, r + .32, .14)):
        m.relief(L, disc(0, y, b, 9).difference(disc(0, y, a, 9)).intersection(box(-9, 12.4, 9, 30)), 0, z, s)
    barrel(m, (17.7, 0), (-1, 0), r + 1.1, y, y + r + 1.05, 0, 4.0, LEAD, 16)
    m.block(L, -.75, .75, 17.4, 18.3, -.6, .55, s)
    m.block(L, -.45, .45, 18.3, 18.8, -.4, .35, s)
    cross_of_stone(m, L, 0, 18.8, 1.7, 0, s)
    # The arms on both sides, and the dome in their middle.
    for e in (-1, 1):
        top = barrel(m, (10.4, 0), (0, e), 5.2, 12.6, 17.4, 4.0, 11.5, LEAD, 14)
        W = on(10.4, e * 11.5, (0, e))
        x = np.linspace(-5.2, 5.2, 21)
        m.relief(W, Polygon([(-5.2, 11.9), *zip(x, top(x)), (5.2, 11.9)]), -.3, 0, s)
        m.relief(W, round_top(4.4, 3.4, 0, 13.0, 7), 0, .04, GLASS, sides=False)
    c = (10.2, 0.0)
    m.lathe((*c, 0), [(6.2, 12.0), (6.2, 18.7), (6.6, 18.9), (6.6, 19.3), (6.1, 19.4)], 32, s)
    k = np.linspace(0, math.pi / 2, 8)
    line = np.column_stack([1.0 + 5.2 * np.cos(k), 19.3 + 6.0 * np.sin(k)])
    m.lathe((*c, 0), line, 32, SLATE)

    def eye(W):
        q = round_top(1.5, 2.3, 0, 17.9, 6)
        m.relief(W, q.buffer(.42, join_style="mitre").intersection(box(-9, 17.4, 9, 30)), -2.4, .3, s)
        m.relief(W, q, .3, .33, DARK, sides=False)
        m.relief(W, q.buffer(.42).difference(q.buffer(.24)).intersection(box(-9, 19.0, 9, 30)), .3, .5, s)
    spin_windows(m, *c, 6.2, 32, 8, math.pi / 8, eye)
    for i in range(8):
        a = i * math.pi / 4
        pipe(m, [np.array([c[0] + p * math.cos(a), c[1] + p * math.sin(a), h + .02]) for p, h in line], .13, LEAD, 4)
    m.lathe((*c, 0), [(1.4, 25.0), (1.3, 25.5), (.8, 25.9), (.8, 26.9), (1.15, 27.1), (1.0, 27.5), (.35, 28.0), (.1, 28.4), (.05, 30.0)], 12, LEAD)


# --- The church and the cloister of the Billettes ---------------------------------------------------------------------------------------------------------------------

COURT, INNER, WAY_IN = box(0.0, -14.5, 7.5, -8.5), box(-2.6, -17.9, 10.3, -5.4), box(10.2, -12.6, 14.9, -10.4)
SIDE = [((0.0, -11.5), (1, 0), 3.0, 3, 2.6), ((7.5, -11.5), (-1, 0), 3.0, 3, 2.8), ((3.75, -14.5), (0, 1), 3.75, 4, 3.4), ((3.75, -8.5), (0, -1), 3.75, 4, 3.1)]
# Each side of the court: the middle of its wall, the way it looks, half its length, how many arches, how deep the gallery behind it is. One may step into the court through the arches in OPEN.
OPEN = {0: (1,), 1: (1,), 2: (0,), 3: (3,)}


def billettes_front(m, F, w, walls, ridge, st, finish):
    s = finish
    holes = [lunette(m, F, 0, 2.2, .35, 3.5, 0, s, .5, CLAY, 5, .9, True)]
    m.relief(F, round_top(4.4, 7.2, 0, .2, 8).difference(round_top(3.7, 6.75, 0, .2, 8)), 0, .22, s)
    for x in (-6.4, 6.4):
        q = bay(m, F, 2.2, 0, 4.9, x, 2.9, 5, 0, .4, "lights", IRON, 0, bar=.05, round_=True)
        m.relief(F, q.buffer(.24, join_style="mitre").difference(q), 0, .12, s)
        m.ledge(F, x - 1.5, x + 1.5, 2.45, .25, 0, .25, s)
        holes.append(q)
    for x in (2.75, 4.3, 8.4):
        for e in (-1, 1):
            Q.pilaster(m, F, e * x, .3, 9.3, .42, .22, s, "doric", 1.2)
    Q.beamed(m, F, -8.95, 8.95, 9.3, 10.9, 0, .75, s)
    top = bay(m, F, 2.6, 0, 5.0, 0, 11.9, 4, 0, .4, "lights", IRON, 0, bar=.05, round_=True)
    m.relief(F, top.buffer(.28, join_style="mitre").difference(top), 0, .14, s)
    station_clock(m, 0, 15.5, -.1, .95, F)
    for x in (2.7, 4.2):
        for e in (-1, 1):
            Q.pilaster(m, F, e * x, 11.0, 17.3, .40, .2, s, "ionic", .7)
    Q.beamed(m, F, -5.0, 5.0, 17.3, 18.7, 0, .6, s)
    m.relief(F, Polygon([(-4.95, 18.6), (4.95, 18.6), (0, 21.8)]), -.5, .12, s, back=True)
    for e in (-1, 1):
        coping(m, F, (e * 5.6, 18.5), (0, 21.7), 0, .6, .65, s, high=.42)
        a, b = np.array([e * 5.3, 18.35]), np.array([0, 21.35])
        for t in np.linspace(.06, .94, 11):
            p = a + (b - a) * t
            m.block(F, p[0] - .1, p[0] + .1, p[1] + .05, p[1] + .32, .1, .5, s)
    m.buds(F.at([[0, 19.9], [-1.1, 19.4], [1.1, 19.4], [-2.2, 19.1], [2.2, 19.1]], .15), (.5, .16, .42), s)
    slab(m, F, shapely.union_all([box(-8.9, CP.FOOT, 8.9, 10.9), box(-4.9, 10.8, 4.9, 18.7)]), [*holes, top], .5, s, body=.9)
    m.strip(F, -8.9, 8.9, [(.2, 10.95), (-1.0, 11.3)], LEAD)
    cross_of_stone(m, F, 0, 21.9, 1.9, -.2, s)
    stairs_(m, F, 1.7, .35, .8, 2, s)


def billettes_lantern(m):
    s, c = STONE, (10.2, 3.6)
    m.lathe((*c, 0), [(1.75, 17.0), (1.75, 22.6), (1.95, 22.7), (1.95, 23.0)], 8, s, True, math.pi / 8)
    for k in range(8):
        a = (k + .5) * math.pi / 4
        d = np.array([math.cos(a), math.sin(a), 0])
        m.block(Frame(np.array([*c, 0]) + d * 1.45, d), -.22, .22, 23.0, 25.9, -.2, .2, s)
    for k in range(8):
        a = k * math.pi / 4
        d = np.array([math.cos(a), math.sin(a), 0])
        W = Frame(np.array([*c, 0]) + d * 1.5, d)
        m.relief(W, box(-.65, 24.6, .65, 26.0).difference(round_top(.85, 2.6, 0, 23.0, 4)), -.25, .02, s, back=True)
    m.lathe((*c, 0), [(1.7, 25.9), (1.95, 26.1), (1.95, 26.4), (1.6, 26.5), (1.55, 27.2), (1.2, 28.1), (.6, 28.8), (.3, 29.0), (.3, 29.4), (.42, 29.5), (.1, 30.1)], 8, BROWN, True, math.pi / 8)
    cross_on(m, *c, 30.0, 1.7)


def cloister(m):
    """1427: arches with leaves for their capitals around a court of 7 by 6 metres, and a storey above them."""
    s = STONE
    for k, (at, way, half, n, deep) in enumerate(SIDE):
        F, p = on(*at, way), 2 * half / n
        xs = [-half + (i + .5) * p for i in range(n)]
        holes = [pointed(p - .5, 2.0, 3.15, x, .0, 6).union(box(x - p / 2 + .25, CP.FOOT, x + p / 2 - .25, .1)) for x in xs]
        top = 15.4 if k == 1 else 9.3
        rows = [square(m, F, x, 5.3, .8, 1.7, 2, 3, s, bar=WHITE) for x in xs]
        if k == 1:
            rows += [square(m, F, x, y, .9, 1.8, 2, 3, s, bar=WHITE) for x in (-1.6, 1.6) for y in (8.4, 11.6)]
        wall(m, F, 0, box(-half, CP.FOOT, half, top), holes + rows, .3, s)
        m.relief(Frame(F.at([0, 0], -.55), -F.n), box(-half - .55, CP.FOOT, half + .55, 4.2).difference(shapely.union_all([shapely.affinity.scale(h, -1, 1, origin=(0, 0)) for h in holes])), -.3, 0, s)
        for x, h in zip(xs, holes):
            line = LineString([q for q in h.exterior.coords if q[1] > 1.9])
            m.relief(F, h.buffer(.13, join_style="mitre").difference(h).intersection(box(x - 5, 2.0, x + 5, 9)), 0, .1, s)
            i = xs.index(x)
            if i not in OPEN[k]:
                m.block(F, x - p / 2 + .2, x + p / 2 - .2, CP.FOOT, .62, -.5, -.06, s)
                m.block(F, x - p / 2 + .2, x + p / 2 - .2, .62, .74, -.58, .02, s)
        for i in range(n + 1):
            x = -half + i * p
            m.block(F, x - .2, x + .2, CP.FOOT, 1.0, -.2, .42, s)
            m.block(F, x - .16, x + .16, 1.0, 2.7, -.2, .30, s)
            m.strip(F, x - .16, x + .16, [(.30, 2.7), (0, 3.3)], s)
            if 0 < i < n:
                m.lathe(F.at([x, 0], -.62), [(.2, 0), (.2, .7), (.12, .8), (.12, 1.8), (.2, 1.95), (.2, 2.05)], 6, s)
        m.ledge(F, -half, half, 4.5, .22, 0, .16, s)
        m.ledge(F, -half, half, top - .3, .3, 0, .3, s)
        for x in xs:                                                                                    # the vaults, and the wall behind them
            vault(m, F, x - p / 2, x + p / 2, -.55, -deep, 2.05, 3.75, s)
        m.relief(F.moved(0, 0, -deep), box(-half, CP.FOOT, half, 4.2).difference(box(-1.1, CP.FOOT, 1.1, 2.9) if k == 1 else Polygon()), -.2, 0, s)
        m.block(F, -half, half if k != 1 else -1.3, CP.FOOT, .45, -deep, -deep + .35, s)
    x0, y0, x1, y1 = INNER.bounds
    c0, d0, c1, d1 = COURT.bounds
    for a, b, i, j, fx, fy in ((x0, y0, c0, d0, 1, 1), (c1, y0, x1, d0, -1, 1), (x0, d1, c0, y1, 1, -1), (c1, d1, x1, y1, -1, -1)):       # the corners
        F = on(a if fx > 0 else i, (b + j) / 2, (fx, 0))
        half, deep = (j - b) / 2, abs(i - a)
        W = on(a if fx > 0 else i, (b + j) / 2, (fx, 0))
        m.relief(W, box(-half, CP.FOOT, half, 4.2), -.2, 0, s)
        m.relief(on((a + i) / 2, b if fy > 0 else j, (0, fy)), box(-deep / 2, CP.FOOT, deep / 2, 4.2), -.2, 0, s)
        B = on(i if fx > 0 else a, (b + j) / 2, (fx, 0))
        vault(m, B, -half, half, 0.0, -deep, 2.05, 3.75, s)
    # The way in from the street.
    a, b, c, d = WAY_IN.bounds
    for v, e in ((b, 1), (d, -1)):
        m.relief(on((a + c) / 2, v, (0, e)), box(-(c - a) / 2, CP.FOOT, (c - a) / 2, 2.95), -.2, 0, s)
    FR.slab(m, box(a, b, c, d), 2.95, s, up=False)
    for v, e in ((b, 1), (d, -1)):
        m.block(on(13.6, v + e * .04, (0, e)), -.55, .5, 0, 2.5, 0, .07, CLAY)


def billettes(m, plans):
    whole = shapely.union_all(list(plans.values()))
    first = {k: g for k, g in plans.items() if k.endswith("801")}
    church(m, first, naves=[(-9.0, 14.0, 3.7, 4.7, 17.0, 20.6, "a", "f")], low=[(None, 9.6, None)], style=dict(C, high=(1.8, 3.6), low=(1.4, 3.0)), face=lambda m, F, *q: billettes_front(m, on(14.8, 3.7), *q), extra=billettes_lantern, body=box(-60, -30, 13.7, 30), aisle_doors=False)
    s = STONE
    # The houses on both sides of it.
    wing = box(7.4, 9.0, 13.7, 19.3)
    LV.flat(m, whole.intersection(box(-60, 8.4, 7.5, 60)), 9.4)
    a, b, c, d = whole.intersection(box(-60, 8.4, 7.5, 60)).bounds
    for p, q in (((a, d), (a, b)), ((c, d), (a, d))):
        W, l = between(p, q)
        houses(m, W, -l / 2, l / 2, 9.4, [(1.6, 1.9), (5.4, 1.9)], np.arange(-l / 2 + 1.8, l / 2 - 1, 2.8), 1.0, WHITE)
    H = on(13.7, 14.15)
    houses(m, H, -5.15, 5.15, 15.4, [(11.7, 2.1)], (-3.6, -1.2, 1.2, 3.6), 1.05, s, iron=True)
    H = on(14.75, 16.0)
    houses(m, H, -3.4, 3.3, 11.2, [(4.4, 2.2), (7.8, 2.2)], (-1.7, 1.4), 1.1, s, [FR_door(m, H, -1.7, 1.3, .1, 2.8, s, CLAY), square(m, H, 1.4, .8, 1.5, 2.1, 2, 2, s)], iron=True)
    LV.flat(m, box(13.0, 12.6, 14.8, 19.3), 11.2)
    for v, e in ((9.0, -1), (19.3, 1)):
        m.relief(on(10.55, v, (0, e)), box(-3.2, 9.0 if e < 0 else CP.FOOT, 3.2, 15.4), -.3, 0, s)
    m.relief(on(7.4, 14.15, (-1, 0)), box(-5.15, 9.0, 5.15, 15.4), -.3, 0, WHITE)
    FR.steep(m, wing, 15.4, 18.0, 1.3, 0)
    for v in (11.6, 14.15, 16.7):
        FR.dormer(m, on(13.7, v), 0, 15.6, 1.1, 1.5, "stone", -.25)
    street = Polygon([(7.4, -19.5), (14.8, -19.5), (14.8, -5.2), (7.4, -5.2)])
    H, gate_ = on(14.8, -12.35), .85
    arch = round_top(2.0, 2.75, gate_, .0, 6).union(box(gate_ - 1.0, CP.FOOT, gate_ + 1.0, .1))
    m.relief(H, arch_ring(2.0, 2.75, gate_, 0, .3), 0, .16, s)
    shops = [square(m, H, x, .9, 2.0, 2.0, 2, 1, s, bar=WOOD) for x in (-5.2, -2.2, 4.9)]
    houses(m, H, -7.15, 7.15, 15.4, [(4.6, 2.2), (8.1, 2.2), (11.6, 2.0)], np.linspace(-5.7, 5.7, 6), 1.05, s, [arch, *shops], iron=True)
    m.ledge(H, -7.15, 7.15, 3.6, .3, 0, .25, s)
    for v, e in ((-19.5, -1), (-5.2, 1)):
        m.relief(on(11.1, v, (0, e)), box(-3.7, CP.FOOT if e < 0 else 9.0, 3.7, 15.4), -.3, 0, s)
    m.relief(on(7.45, -16.9, (-1, 0)), box(-2.6, 9.0, 2.6, 15.4), -.3, 0, s)
    m.relief(on(7.45, -6.85, (-1, 0)), box(-1.65, 9.0, 1.65, 15.4), -.3, 0, s)
    FR.steep(m, street, 15.4, 18.6, 1.4, 0)
    for v in np.linspace(-5.7, 5.7, 4):
        FR.dormer(m, H, v, 15.6, 1.1, 1.6, "stone", -.25)
    for v in (-19.0, -5.6):
        FR.chimney(m, 11.1, v, (0, 1), 2.4, 15.4, 20.4, .7, True, BRICK)
    # The storey above the galleries, and its roof.
    ring = box(-3.1, -19.5, 7.5, -4.8)
    LV.roof(m, ring.difference(COURT), [(1.6, 10.9)], 9.3)
    for p, q in (((-3.1, -4.8), (-3.1, -19.5)), ((-3.1, -19.5), (7.5, -19.5))):
        W, l = between(p, q)
        m.relief(W, box(-l / 2, CP.FOOT, l / 2, 9.3), -.3, 0, s)
    m.relief(on(2.2, -4.8, (0, 1)), box(-5.3, CP.FOOT, 5.3, 9.3), -.3, 0, s)
    cloister(m)
    return whole.difference(shapely.union_all([INNER, WAY_IN]))


# --- The American Church on the Quai d'Orsay ----------------------------------------------------------------------------------------------------------------------------

TOWER = (14.2, 8.3)


def american_front(m, F, w, walls, ridge, st, finish):
    """The gable on the quay: a large window above a door, and the ends of the aisles."""
    s = finish
    door = gate(m, F, 0, 3.6, 3.2, 5.6, 3, 1, 0, .3, 3.1, None, "carved", finish=s)
    big = bay(m, F, 5.6, 6.0, 10.6, 0, 8.4, 5, 0, .7, "flames", s, .35)
    holes = [door, big]
    for e in (-1, 1):
        holes.append(bay(m, F, 1.7, 5.2, 7.2, e * 6.4 if e < 0 else 6.0, 6.0, 2, 0, .5, "flames", s, .25))
        pier(m, F, e * 4.3, .55, CP.FOOT, 19.6, 1.1, s, 3.4, stages=4)
        coping(m, F, (e * 4.4, 19.6), (0, 26.4), 0, .8, .22, s, .9, high=.36)
    pier(m, F, -7.9, .45, CP.FOOT, 17.6, 1.0, s, 3.0, stages=3)
    slab(m, F, shapely.union_all([box(-8.3, CP.FOOT, 6.9, 18.3), Polygon([(-4.5, 18), (4.5, 18), (4.5, 19.8), (0, 26.4), (-4.5, 19.8)])]), holes, .6, s, body=1.3)
    tracery(m, F, -8.2, -4.9, 18.3, 1.1, .1, s)
    tracery(m, F, 4.9, 6.8, 18.3, 1.1, .1, s)
    tracery(m, F, -3.7, 3.7, 6.7, .9, .35, s)
    m.ledge(F, -3.8, 3.8, 6.3, .35, 0, .5, s)
    m.relief(F, disc(0, 21.8, .7, 5).difference(disc(0, 21.8, .5, 5)), 0, .14, s)
    cross_of_stone(m, F, 0, 26.7, 2.4, -.3, s)
    m.block(F, -2.4, 2.4, CP.FOOT, .15, 0, 1.2, s)
    m.block(F, -2.1, 2.1, .15, .3, 0, .8, s)


def american_tower(m, *_):
    """A tower that one walks through, to a small court. Its spire is of copper that has turned green."""
    s, (u, v), r = STONE, TOWER, 3.9
    way = pointed(3.9, 4.0, 7.6, 0, 0, 9).union(box(-1.95, CP.FOOT, 1.95, .1))
    for k, d in enumerate(SIDES):
        F = on(u + d[0] * r, v + d[1] * r, d)
        holes = [way] if d[0] else []
        if d[0]:
            for i, (a, b) in enumerate(((.62, 0), (.3, -.3))):
                m.relief(F, way.buffer(a, join_style="mitre").difference(way.buffer(a - .32, join_style="mitre")).intersection(box(-5, 0, 5, 20)), b - .05, .16 + b, s)
            m.buds(F.at([[1.95 * math.cos(t) * 1.18, 4.0 + 4.2 * math.sin(t) ** .9] for t in np.linspace(.12, math.pi - .12, 15)], .16), (.12, .1, .14), s)
        else:
            m.relief(on(u, v + d[1] * 2.1, (0, -d[1])), box(-r, CP.FOOT, r, 8.4), -.2, 0, s)
        wall(m, F, 0, box(-r, CP.FOOT, r, 12.0), holes, .8, s)
        m.ledge(F, -r, r, 11.6, .4, 0, .4, s)
        for e in (-1, 1):
            m.block(F, e * (r - .6) - .6, e * (r - .6) + .6, CP.FOOT, 12.0, -.2, 1.15, s)
    FR.slab(m, box(u - r, v - 2.1, u + r, v + 2.1), 8.0, s, up=False)
    Q.tower(m, u, v, r, 12.0, 29.6, [(15.0, 5.6, 2, 1.0, False), (22.6, 5.0, 2, 1.0, False)], s, (.6, 1.05), 1.2, (13.6, 21.4), steps_=3, tips=5.0)
    Q.tower(m, u, v, 2.95, 29.6, 38.2, [(30.8, 6.0, 2, 1.25, True)], s, (.42, .7), 1.1, (30.2,), steps_=2, tips=5.4)
    for d in SIDES:
        F = on(u + d[0] * 2.95, v + d[1] * 2.95, d)
        for x in (-1.0, 1.0):
            m.relief(F, Polygon([(x - .95, 36.6), (x + .95, 36.6), (x, 40.6)]).difference(disc(x, 37.6, .3, 4)), -.2, .2, s, back=True)
            m.buds_along(F.at([x - .95, 36.8], .1), F.at([x, 40.6], .1), .6, .13, s)
            m.buds_along(F.at([x + .95, 36.8], .1), F.at([x, 40.6], .1), .6, .13, s)
        m.pinnacle(F.at([0, 38.2], .1), .55, 5.0, s)
    k = 1 / math.cos(math.pi / 8)
    m.lathe((u, v, 0), [(2.1 * k, 38.2), (2.1 * k, 41.0), (1.75 * k, 41.8), (.22, 57.0), (.34, 57.2), (.34, 57.6), (.08, 58.0)], 8, VERDIGRIS, True, math.pi / 8)
    for i in range(8):
        a = (i + .5) * math.pi / 4
        d = np.array([math.cos(a), math.sin(a), 0])
        p, q = np.array([u, v, 41.8]) + d * 1.75 * k, np.array([u, v, 57.0]) + d * .22
        pipe(m, [p, q], .07, GOLD, 4)
        m.buds_along(p, q, 1.25, .14, GOLD)
        c = np.array([u, v, 0]) + d * 2.35
        m.pinnacle(c + UP * 38.2, .4, 5.6, s)
        W = Frame(np.array([u, v, 0]) + d * 1.32, d)
        m.relief(W, Polygon([(-.28, 44.2), (.28, 44.2), (.28, 45.4), (0, 46.6), (-.28, 45.4)]), -.4, .16, VERDIGRIS)
    cross_on(m, u, v, 57.8, 2.0)


def american_quay(m, plans):
    plan = church(m, plans, naves=[(-16.0, 18.2, -4.0, 4.3, 19.6, 25.8, "g", "f")], low=[(None, 18.2, None)], style=dict(G, low=(2.8, 9.4), high=(2.4, 1.0), pitch=4.8, butt=(.8, 1.0), tips=3.0, rail=1.1, bars="flames"),
        face=american_front, body=box(-60, -60, 17.0, 3.0), towers=[("drawn", *TOWER, 3.9, american_tower)], aisle_doors=False)
    u, v = TOWER
    return plan.union(box(10.0, 2.6, 18.4, 12.4)).difference(box(9.0, v - 1.95, 19.0, v + 1.95))


# --- The Église de la Rédemption ----------------------------------------------------------------------------------------------------------------------------------------

def redemption(m):
    """A gate of the customs of 1825, made a church in 1841: its great arch still looks as if carts drove in."""
    s, F, w = STONE, on(17.1, 4.0), 9.4
    y, r, deep = 5.2, 4.75, 2.6
    arch = disc(0, y, r, 12).union(box(-r, CP.FOOT, r, y))
    ring = disc(0, y, r + 1.35, 12).union(box(-r - 1.35, CP.FOOT, r + 1.35, y))
    face = Polygon([(-w, CP.FOOT), (w, CP.FOOT), (w, 9.0), (0, 13.6), (-w, 9.0)])
    wall(m, F, 0, face, [arch], deep, s)
    for k in range(23):                                                                                # stones around the arch, one by one
        a, b = [math.pi * (k + q) / 23 for q in (.06, .94)]
        t = np.linspace(a, b, 3)
        m.relief(F, Polygon([*((r + .02) * np.column_stack([np.cos(t), np.sin(t)]) + [0, y]), *((r + 1.3) * np.column_stack([np.cos(t), np.sin(t)])[::-1] + [0, y])]), 0, .16, s)
    for i, q in enumerate(np.arange(.7, 12.6, .46)):                                                    # and in courses beside it
        band = box(-w, q, w, q + .41).intersection(face.buffer(-.1)).difference(ring)
        for g in shapely.get_parts(band):
            if g.geom_type == "Polygon" and g.area > .1 and (q < 8.6):
                m.relief(F, g, 0, .12, s)
        if q < y:
            for e in (-1, 1):
                m.relief(F, box(*sorted((e * r, e * (r + (1.3 if i % 2 else .9))))[:1], q, max(e * r, e * (r + (1.3 if i % 2 else .9))), q + .41), 0, .16, s)
    for e in (-1, 1):
        m.block(F, *sorted((e * r, e * (w + .1))), CP.FOOT, .7, 0, .26, s)
        coping(m, F, (e * (w + .35), 8.75), (0, 13.45), 0, 1.0, .55, s, high=.42)
        coping(m, F, (e * (w + .1), 8.35), (0, 12.95), 0, .2, .22, s, high=.22)
        m.relief(F, box(e * 7.6 - .35, 2.0, e * 7.6 + .35, 3.3), .1, .14, DARK, sides=False)
    m.relief(F, face, -3.2, 0, s, front=False)
    FR.gable_roof(m, (13.8, 4.0), (16.9, 4.0), 9.4, 9.35, 13.7, LEAD, .35)
    # The bottom of the arch.
    B = F.moved(0, 0, -deep)
    door = lunette(m, B, 0, 2.3, .5, 3.5, 0, s, .3, SCARLET, field=SCARLET, deep=.4)
    wall(m, B, 0, arch, [door], .4, s)
    for e in (-1, 1):
        m.block(B, e * 1.95 - .55, e * 1.95 + .55, CP.FOOT, .6, 0, 1.25, s)
        pillar(m, B.at([e * 1.95, .6], .7), .38, 4.6, s, "doric", False)
        m.block(B, e * 1.95 - .36, e * 1.95 + .36, .6, 5.2, 0, .2, s)
    beam_on(m, B, -2.5, 2.5, 5.2, 6.4, 1.05, s, "plain", 0)
    FR.letters(m, B, "EGLISE EVANGELIQUE DE LA REDEMPTION", 0, 5.62, .24, 1.07, .03, .16, IRON, wide=.78)
    hood(m, B, 0, 6.4, 2.75, 1.45, 1.0, "round", s, 1.0)
    m.block(F, -r, r, CP.FOOT, .3, -deep, 0, s)
    m.block(F, -r, r, CP.FOOT, .15, 0, .4, s)
    # The bell on the ridge, and the railing.
    T = F.moved(0, 0, -.9)
    q = round_top(.7, 1.1, 0, 14.4, 4)
    m.relief(T, Polygon([(-1.0, 13.0), (1.0, 13.0), (1.0, 15.6), (0, 16.3), (-1.0, 15.6)]).difference(q), -.8, 0, s, back=True)
    m.relief(T, q, -.45, -.4, DARK, sides=False)
    for e in (-1, 1):
        coping(m, T, (e * 1.2, 15.5), (0, 16.3), 0, .9, .15, s, high=.18)
    cross_on(m, *T.at([0, 0], -.4)[:2], 16.6, 1.1)
    m.block(F, -w, w, CP.FOOT, .35, 2.1, 2.35, s)
    FR.grille(m, F, -w, w, .35, 1.35, 2.22, gold=False)
    for e in (-1, 1):
        W = Frame(F.at([e * w, 0], 1.1), F.r * e)
        m.block(W, -1.1, 1.1, CP.FOOT, .35, -.12, .12, s)
        FR.grille(m, W, -1.1, 1.1, .35, 1.35, 0, gold=False)


# --- The synagogue of Rue Pavée -----------------------------------------------------------------------------------------------------------------------------------------

def wavy(m, F, xs, z, foot, top, windows, finish, deep=.32):
    """A wall that swings in and out: z(x) says how far, top(x) how high it is, xs where it may bend; windows: [(x, width, sill, height, how much its upper corners are cut off, and what fills it if not glass)] between two such places."""
    for a, b in zip(xs[:-1], xs[1:]):
        P = F.at([[a, 0], [b, 0]], [z(a), z(b)])
        W, l = between(P[0][:2], P[1][:2])
        holes = []
        for x, w, y, h, c, *own in windows:
            if a < x < b:
                glass = own[0] if own else GLASS
                k = (x - (a + b) / 2) * l / (b - a)
                q = Polygon([(k - w / 2, y), (k + w / 2, y), (k + w / 2, y + h - c), (k + w / 2 - c, y + h), (k - w / 2 + c, y + h), (k - w / 2, y + h - c)])
                holes.append(q)
                m.relief(W, q, -deep, -deep + .02, glass, sides=False)
                m.relief(W, q.difference(q.buffer(-.06, join_style="mitre")).union(box(k - w / 2, y + h * .2, k + w / 2, y + h * .2 + .05)), -deep + .02, -deep + .07, WHITE if glass == GLASS else glass)
        wall(m, W, 0, Polygon([(-l / 2 - .005, foot), (l / 2 + .005, foot), (l / 2 + .005, top(b)), (-l / 2 - .005, top(a))]), holes, deep, finish)


def pavee(m):
    """Hector Guimard, 1913: he had a narrow plot between two houses, and made its front swing like a curtain."""
    s, F, w = STONE, on(15.4, -.3), 6.3
    z = lambda x: -.55 * math.cos(math.pi * x / 4.7)
    top = lambda x: 16.6 + 1.7 * math.cos(math.pi * x / (2 * w)) ** 1.6 if abs(x) < w else 16.6
    pairs, windows, edges = [(x, e * .37) for x in (-1.9, 0, 1.9) for e in (-1, 1)], [], {-w, w}
    for c, e in pairs:
        windows += [(c + e, .5, y, h, .1) for y, h in ((6.9, 2.1), (9.9, 2.5), (13.3, 2.7))]
        edges |= {c + e - .33, c + e + .33}
    for c in (-4.75, 4.75):
        for e in (-.38, .38):
            windows += [(c + e, .5, y, h, .1) for y, h in ((4.5, 1.5), (7.9, 1.9), (10.9, 1.9), (13.7, 1.7))]
            edges |= {c + e - .35, c + e + .35}
    xs = sorted(edges | {-5.8, 5.8, -3.6, 3.6, -3.0, 3.0})
    xs = [xs[0]] + [b for a, b in zip(xs[:-1], xs[1:]) if b - a > .02]
    wavy(m, F, xs, z, CP.FOOT, top, windows, s)
    at = lambda x, y, o=0.0: F.at([x, y], z(x) + o)
    lean = lambda x: Frame(at(x, 0), F.n - F.r * (z(x + .05) - z(x - .05)) / .1)
    for x in (-2.85, -.95, .95, 2.85, -3.55, 3.55, -5.75, 5.75):                                        # ribs that run up to the edge of the roof
        W = lean(x)
        for o in (-.13, .13):
            m.block(W, o - .06, o + .06, 6.5, top(x) - .3, -.1, .13, s)
        m.buds(W.at([[0, top(x) - .6], [0, top(x) - 1.1]], .1), (.24, .16, .34), s)
    for x, ww, y, h, _ in windows:                                                                       # small balustrades below the windows, over drops of stone
        W = lean(x)
        m.block(W, -.36, .36, y - .16, y - .04, -.05, .24, s)
        m.relief(W, box(-.33, y - .62, .33, y - .16).difference(shapely.union_all([box(k - .05, y - .56, k + .05, y - .22) for k in (-.2, 0, .2)])), 0, .16, s)
        m.buds(W.at([[-.2, y - .72], [0, y - .8], [.2, y - .72]], .08), (.09, .09, .16), s)
        m.relief(W, Polygon([(-.36, y + h - .08), (.36, y + h - .08), (.26, y + h + .16), (-.26, y + h + .16)]), -.05, .1, s)
    for e in (-1, 1):                                                                                    # the tablets of the law
        c = 1 * e * .42
        q = box(c - .36, 15.9, c + .36, 16.6).union(disc(c, 16.6, .36, 5))
        m.relief(lean(0), q, -.1, .2, s)
        for y in np.arange(16.0, 16.75, .15):
            m.relief(lean(0), box(c - .26, y, c + .26, y + .06), .2, .23, IRON, sides=False)
    for a, b in zip(np.linspace(-w - .1, w + .1, 25)[:-1], np.linspace(-w - .1, w + .1, 25)[1:]):         # the hood
        o = lambda x: .85 + .15 * math.cos(math.pi * x / w)
        ta, tb = top(max(min(a, w), -w)), top(max(min(b, w), -w))
        p, q, p1, q1 = F.at([a, ta - .1], z(a)), F.at([b, tb - .1], z(b)), F.at([a, ta + .15], o(a)), F.at([b, tb + .15], o(b))
        n = np.cross(q - p, p1 - p)
        m.quads([[p, q, q1, p1]], [n / np.linalg.norm(n) * (-1 if n[2] > 0 else 1)], s)
        m.quads([[p1, q1, q1 + UP * .32, p1 + UP * .32]], [F.n], s)
        plane(m, [p1 + UP * .32, q1 + UP * .32, F.at([b, 17.0], -5.5), F.at([a, 17.0], -5.5)], LEAD)
    # The doors, in a block that bulges.
    P, o = F.moved(0, 0, .35), lambda x: .95 * math.cos(math.pi * x / 6.6) - .1
    cap = lambda x: 5.75 + .75 * math.cos(math.pi * x / 6.0)
    doors = [(x, 1.1, .3, 2.7, .12, WOOD) for x in (-1.75, 0, 1.75)]
    lights_ = [(x, 1.25, 3.75, 1.35, .2) for x in (-1.75, 0, 1.75)]
    bends = [-2.9, -2.45, -1.05, -.7, .7, 1.05, 2.45, 2.9]
    wavy(m, P, bends, o, CP.FOOT, cap, lights_ + doors, s, .3)
    turn = lambda x: Frame(P.at([x, 0], o(x)), F.n - F.r * (o(x + .05) - o(x - .05)) / .1)
    for x in (-1.75, 0, 1.75):
        W = turn(x)
        m.block(W, -.03, .03, .3, 3.0, -.3, -.24, DARK)
        for e in (-1, 1):
            m.relief(W, box(e * .28 - .18, 1.3, e * .28 + .18, 2.8), -.3, -.25, WOOD)
            m.relief(W, box(e * .28 - .18, .5, e * .28 + .18, 1.1), -.3, -.25, WOOD)
        for k in (-.31, 0, .31):
            m.block(W, k - .02, k + .02, 3.75, 5.1, -.3, -.24, WHITE)
    for x in (-2.75, -.88, .88, 2.75):
        W = turn(x)
        m.block(W, -.14, .14, 0, 5.4, -.1, .14, s)
        m.buds(W.at([[0, 5.3], [0, 4.9]], .12), (.22, .14, .3), s)
    for r_ in (0, math.pi / 3):                                                                          # the star
        t = np.arange(3) * 2 * math.pi / 3 + math.pi / 2 + r_
        q = Polygon(np.column_stack([.3 * np.cos(t), 3.42 + .3 * np.sin(t)]))
        m.relief(turn(0), q.difference(q.buffer(-.05, join_style="mitre")), 0, .08, s)
    for a, b in zip(np.linspace(-3.1, 3.1, 13)[:-1], np.linspace(-3.1, 3.1, 13)[1:]):
        p1, q1 = P.at([a, cap(a)], o(a) + .32), P.at([b, cap(b)], o(b) + .32)
        p, q = P.at([a, cap(a) - .1], o(a) - .1), P.at([b, cap(b) - .1], o(b) - .1)
        m.quads([[p1, q1, q1 + UP * .22, p1 + UP * .22]], [F.n], s)
        n = np.cross(q - p, p1 - p)
        m.quads([[p, q, q1, p1]], [n / np.linalg.norm(n) * (-1 if n[2] > 0 else 1)], s)
        plane(m, [p1 + UP * .22, q1 + UP * .22, F.at([b, 6.7], -.6), F.at([a, 6.7], -.6)], LEAD)
    W = lean(4.75)
    FR_door(m, W.moved(0, 0, .12), 0, 1.3, .3, 2.7, s, WOOD, trim=.14, deep=.1)
    W = lean(-4.75)
    square(m, W.moved(0, 0, .12), 0, .9, 1.4, 2.0, 6, 5, s, trim=.14, deep=.1)
    for e in (-1, 1):                                                                                   # the wall on the street and its bars
        m.block(F, *sorted((e * 1.6, e * w)), CP.FOOT, .75, 2.05, 2.3, s)
        FR.grille(m, F, *sorted((e * 1.6, e * w)), .75, 1.7, 2.18, gold=False)
    FR.grille(m, F, -1.6, 1.6, .1, 2.0, 2.18, gold=False)


# --- The synagogue of Rue des Tournelles ----------------------------------------------------------------------------------------------------------------------------------

def twin(m, F, x, y, w, high, finish=STONE, n=2, ring=.3, eye=True, deep=.4, glass=GLASS, plain=False):
    """Two (or more) small round arches on columns under one large arch. Returns the holes."""
    each = w / n
    out = []
    for i in range(n):
        c = x + (i - (n - 1) / 2) * each
        h = high * (.74 if eye else 1)
        q = round_top(each - .16, h, c, y, 5)
        out.append(q)
        m.relief(F, q, -deep, -deep + .02, glass, sides=False)
        if not plain:
            m.relief(F, shapely.union_all([box(c - .03, y, c + .03, y + h), *[box(c - each, k, c + each, k + .05) for k in np.arange(y + .5, y + h, .55)]]).intersection(q), -deep + .02, -deep + .08, IRON)
    for i in range(1, n):
        column(m, F.at([x + (i - n / 2) * each, y], .02), .09, high * (.74 if eye else 1) - each / 2, finish)
    if eye:
        r = w * .13
        q = disc(x, y + high * .84, r, 4)
        out.append(q)
        m.relief(F, q, -deep, -deep + .02, glass, sides=False)
    if ring:
        m.relief(F, arch_ring(w + .1, high + .12, x, y, ring), 0, .18, finish)
        for e in (-1, 1):
            column(m, F.at([x + e * (w / 2 + ring * .6), y], .12), .11, high - w / 2 - .1, finish)
    m.ledge(F, x - w / 2 - ring - .1, x + w / 2 + ring + .1, y - .22, .22, 0, .2, finish)
    return out


def tablets(m, F, x, y, high, z=0.0, finish=STONE):
    """The two tablets of the law on the top of a gable."""
    w = high * .36
    for e in (-1, 1):
        c = x + e * w * .54
        m.relief(F, box(c - w / 2, y, c + w / 2, y + high - w / 2).union(disc(c, y + high - w / 2, w / 2, 5)), z - .35, z + .1, finish, back=True)
    m.block(F, x - w * 1.3, x + w * 1.3, y - .25, y, z - .5, z + .25, finish)


def teeth_(m, F, x0, x1, y, high, z=0.0, finish=STONE, step=.8):
    """A crest of small steps on a wall."""
    n = max(int((x1 - x0) / step), 1)
    q = (x1 - x0) / n
    m.block(F, x0, x1, y, y + high * .4, z - .3, z + .06, finish)
    for i in range(n):
        c = x0 + (i + .5) * q
        m.relief(F, Polygon([(c - q * .42, y + high * .4), (c + q * .42, y + high * .4), (c + q * .42, y + high * .62), (c + q * .22, y + high * .62), (c + q * .22, y + high * .82), (c + q * .08, y + high * .82), (c + q * .08, y + high),
            (c - q * .08, y + high), (c - q * .08, y + high * .82), (c - q * .22, y + high * .82), (c - q * .22, y + high * .62), (c - q * .42, y + high * .62)]), z - .3, z, finish, back=True)


TOURNELLES, NAZARETH = ((31.0, -11.1), (25.9, 11.0)), ((30.7, -7.9), (25.8, 7.9))


def tournelles(m):
    """Varcollier, 1876: a round gable with a rose, and behind it a nave of iron made in the works of Gustave Eiffel."""
    (F, l), s = between(*TOURNELLES), STONE
    w, holes = l / 2, []
    for x in (-3.0, 0, 3.0):
        holes.append(lunette(m, F, x, 1.95, .1, 3.0, 0, s, .28, GREEN, field=IRON, deep=.6))
        m.relief(F, Polygon([(x - .2, 4.1), (x + .2, 4.1), (x + .32, 5.0), (x - .32, 5.0)]), 0, .4, s)
    for x in (-8.0, 8.0):
        holes.append(bay(m, F, 1.6, 0, 2.7, x, 1.7, 4, 0, .4, "lights", IRON, 0, bar=.05, round_=True))
        m.relief(F, arch_ring(1.6, 2.7, x, 1.7, .4, .06), 0, .14, s)
    low = shapely.union_all([h.buffer(.42, join_style="mitre") for h in holes])
    for y in np.arange(.6, 5.4, .5):                                                                     # courses with deep joints
        for g in shapely.get_parts(box(-w, y, w, y + .43).difference(low)):
            if g.geom_type == "Polygon" and g.area > .05:
                m.relief(F, g, 0, .12, s)
    for a, b in ((-w, -4.2), (4.2, w)):
        m.block(F, a, b, CP.FOOT, .55, 0, .22, s)
    Q.beamed(m, F, -w, w, 5.6, 6.6, 0, .5, s)
    for x in (-8.0, -3.05, 0, 3.05, 8.0):
        holes += twin(m, F, x, 7.7, 1.95, 3.5, s)
    for e in (-1, 1):
        for x in (1.52, 5.6, 10.6):
            Q.pilaster(m, F, e * x, 6.7, 11.6, .3, .2, s, "doric", .6)
    Q.beamed(m, F, -w, w, 11.6, 12.9, 0, .55, s, step=.42)
    for x in (-8.7, -7.3, -4.2, -2.1, 0, 2.1, 4.2, 7.3, 8.7):
        holes += twin(m, F, x, 13.4, 1.0, 1.35, s, 2, .12, False, .35, plain=True)
    Q.beamed(m, F, -w, w, 15.2, 16.0, 0, .45, s, step=.42)
    # The gable.
    y, r = 17.9, 6.0
    rose_ = rose_window(m, F, 0, 19.4, 2.0, s, 10, .45)
    gable_ = disc(0, y, r, 14).intersection(box(-99, y - .01, 99, 99)).union(box(-r, 15.9, r, y))
    m.relief(F, disc(0, 19.4, 2.5, 8).difference(disc(0, 19.4, 2.05, 8)), 0, .2, s)
    t = np.linspace(0, math.pi, 25)
    arc = lambda k: LineString(np.column_stack([k * np.cos(t), y + k * np.sin(t)]))
    m.relief(F, arc(r + .05).buffer(.24, cap_style="flat"), -1.6, .5, s, back=True)
    m.relief(F, arc(r - .85).buffer(.13, cap_style="flat"), 0, .2, s)
    m.relief(F, arc(r - 1.5).buffer(.1, cap_style="flat"), 0, .14, s)
    a = np.linspace(.06, math.pi - .06, 35)
    m.buds(F.at(np.column_stack([(r - .42) * np.cos(a), y + (r - .42) * np.sin(a)]), .1), (.13, .16, .13), s)
    b = np.array([(x * .62 + (k % 2) * .31, 16.5 + k * .42) for k in range(17) for x in range(-8, 9)])            # a pattern like cloth
    b = b[(np.hypot(b[:, 0], np.maximum(b[:, 1] - y, 0)) < r - 1.75) & (np.hypot(b[:, 0], b[:, 1] - 19.4) > 2.7)]
    m.buds(F.at(b, .0), (.14, .07, .14), s)
    for e in (-1, 1):
        Q.pilaster(m, F, e * (r - .3), 16.0, 18.1, .42, .3, s, "doric", .4)
        teeth_(m, F, *sorted((e * (r + .15), e * w)), 16.0, 1.5, 0, s)
    tablets(m, F, 0, 24.5, 1.7, -.3, s)
    slab(m, F, shapely.union_all([box(-w, CP.FOOT, w, 16.0), gable_]), [*holes, rose_], .45, s, body=1.9)
    top = barrel(m, (0, 0), (1, 0), 5.6, 17.6, 23.2, -18.0, 27.0, LEAD, 18)
    x = np.linspace(-5.6, 5.6, 19)
    m.relief(on(-18.0, 0, (-1, 0)), Polygon([(-5.6, 15), *zip(x, top(x)), (5.6, 15)]), -.3, 0, s)
    for u in np.arange(-15.5, 27, 3.4):
        pipe(m, [np.array([u, v, float(top(v)) + .03]) for v in x[1:-1:2]], .09, LEAD, 4)


# --- The synagogue of Rue Notre-Dame-de-Nazareth -----------------------------------------------------------------------------------------------------------------------------

BLUE = SMOKE


def nazareth(m):
    """Thierry, 1852, paid for by James de Rothschild: a low front of yellow stone on the street, and the white gable of the hall behind it."""
    (F, l), s = between(*NAZARETH), STONE
    w = l / 2
    door = round_top(2.5, 4.9, 0, .15, 9)
    m.relief(F, door, -.6, -.58, BLUE, sides=False)
    m.relief(F, door.intersection(box(-2, 3.75, 2, 6)).buffer(-.12), -.58, -.56, GLASS, sides=False)
    for a in np.linspace(0, math.pi, 6)[1:-1]:
        m.relief(F, LineString([(0, 3.7), (2 * math.cos(a), 3.7 + 2 * math.sin(a))]).buffer(.05).intersection(door), -.56, -.5, BLUE)
    m.block(F, -1.25, 1.25, 3.45, 3.75, -.6, -.42, BLUE)
    m.block(F, -.04, .04, .15, 3.45, -.58, -.5, DARK)
    for e in (-1, 1):
        for a, b in ((.4, 1.2), (1.4, 3.2)):
            m.relief(F, box(e * .62 - .42, a, e * .62 + .42, b), -.58, -.52, BLUE)
        for k, x in enumerate((1.45, 1.85, 2.5)):                                                          # shafts beside the door
            column(m, F.at([e * x, 1.0], .22 if k < 2 else .3), .12, 2.75, s)
        m.block(F, *sorted((e * 1.3, e * 2.75)), CP.FOOT, 1.0, 0, .42, s)
        m.block(F, *sorted((e * 1.3, e * 2.75)), 3.75, 4.05, 0, .42, s)
    ring = lambda a, b: arch_ring(2.5, 4.9, 0, .15, b, a)
    m.relief(F, ring(.0, .42), 0, .14, s)
    m.relief(F, ring(.42, .55), 0, .3, s)
    m.relief(F, ring(1.25, 1.45), 0, .42, s)
    t = np.linspace(.04, math.pi - .04, 19)
    zig = LineString([((1.25 + (.62 if k % 2 else 1.18)) * math.cos(a), 3.8 + (1.25 + (.62 if k % 2 else 1.18)) * math.sin(a)) for k, a in enumerate(np.linspace(0, math.pi, 37))])
    m.relief(F, zig.buffer(.05), 0, .2, s)
    m.buds(F.at(np.column_stack([2.3 * np.cos(t), 3.8 + 2.3 * np.sin(t)]), .06), (.09, .08, .09), s)
    on_arch(m, F, "LIBERTE EGALITE FRATERNITE", 0, 3.8, 1.4, .17, 1.1, .12)
    holes = [door]
    for e in (-1, 1):
        x = e * 5.4
        leaf = box(x - .8, .3, x + .8, 2.9)
        m.relief(F, leaf, -.4, -.38, BLUE, sides=False)
        m.block(F, x - .03, x + .03, .3, 2.9, -.38, -.32, DARK)
        for k in (-1, 1):
            m.relief(F, box(x + k * .4 - .27, 1.5, x + k * .4 + .27, 2.7), -.38, -.35, GLASS)
            m.relief(F, box(x + k * .4 - .27, .5, x + k * .4 + .27, 1.2), -.38, -.33, BLUE)
            q = round_top(.62, .95, x + k * .4, 2.95, 5)
            holes.append(q)
            m.relief(F, q, -.4, -.38, GLASS, sides=False)
        m.block(F, x - .85, x + .85, 2.8, 2.95, -.4, -.1, s)
        holes.append(leaf)
        eye = disc(x, 4.6, .3, 5)
        if e < 0:
            holes.append(eye)
            m.relief(F, eye, -.3, -.28, DARK, sides=False)
        for r0, r1, o in ((1.0, 1.2, .16), (.5, .58, .1)):
            m.relief(F, arch_ring(2.1 - 1.2 + r0, 4.9, x, .3, r1, 0).difference(arch_ring(2.1 - 1.2 + r0, 4.9, x, .3, r1 - .2, 0)), 0, o, s)
        m.relief(F, box(x - 1.75, 1.0, x + 1.75, 6.1).difference(box(x - 1.65, .9, x + 1.65, 6.0)), 0, .06, s)
        for k in (-1.5, 1.5):
            q = box(x + k - .16, 1.7, x + k + .16, 2.5)
            holes.append(q)
            m.relief(F, q, -.3, -.28, DARK, sides=False)
        m.block(F, *sorted((e * 2.85, e * w)), CP.FOOT, .8, 0, .14, s)
        m.ledge(F, *sorted((e * 2.9, e * w)), 6.4, .4, 0, .3, s)
        for k in np.arange(3.1, w, .32):
            m.block(F, e * k - .08, e * k + .08, 6.2, 6.4, 0, .16, s)
    m.block(F, -2.9, -2.75, CP.FOOT, 7.2, 0, .3, s)
    m.block(F, 2.75, 2.9, CP.FOOT, 7.2, 0, .3, s)
    m.ledge(F, -3.0, 3.0, 6.9, .3, 0, .5, s)
    teeth_(m, F, -2.95, 2.95, 7.2, .9, .3, s, .45)
    slab(m, F, box(-w, CP.FOOT, w, 6.8).union(box(-2.9, 6, 2.9, 7.4)), holes, .4, s, body=1.0)
    # The gable behind it.
    T, y = on(18.6), 11.0
    rose_ = rose_window(m, T, 0, 12.1, 1.35, WHITE, 10, .4)
    face = shapely.union_all([Polygon([(-5.4, 5.5), (5.4, 5.5), (5.4, 15.8), (1.5, 18.2), (-1.5, 18.2), (-5.4, 15.8)]), Polygon([(-1.35, 17.5), (1.35, 17.5), (1.15, 19.9), (.7, 20.4), (-.7, 20.4), (-1.15, 19.9)])])
    slab(m, T, face, [rose_], .4, WHITE, body=1.4)
    m.relief(T, disc(0, 12.1, 2.0, 8).difference(disc(0, 12.1, 1.8, 8)), 0, .12, WHITE)
    for a, b in ((3.9, 4.1), (3.0, 3.15)):
        m.relief(T, disc(0, 12.1, b, 9).difference(disc(0, 12.1, a, 9)).intersection(box(-9, 12.1, 9, 20)), 0, .14, WHITE)
    m.relief(T, disc(0, 18.8, .82, 8).difference(disc(0, 18.8, .66, 8)), 0, .14, WHITE)
    a = np.arange(12) * math.pi / 6
    m.buds(T.at(np.column_stack([.52 * np.cos(a), 18.8 + .52 * np.sin(a)]), 0), (.05, .03, .05), IRON)
    for e in (-1, 1):
        coping(m, T, (e * 5.6, 15.6), (e * 1.3, 18.2), 0, .6, .2, WHITE, high=.3)
        m.block(T, e * 1.3 - .22, e * 1.3 + .22, 17.6, 18.9, -.4, .25, WHITE)
        coping(m, T, (e * 1.3, 19.9), (0, 20.5), 0, .5, .2, WHITE, high=.18)
    tablets(m, T, 0, 20.7, 1.0, -.1, WHITE)


# --- The synagogue of Rue Buffault ----------------------------------------------------------------------------------------------------------------------------------------------

def buffault(m):
    """Stanislas Ferrand, 1877, for the Jews of the south: an arch with eleven round holes over a rose, and three arches with zigzags below."""
    F, s, w, g = on(18.6), STONE, 9.5, 6.9
    holes, xs = [], (-2.75, 0, 2.75)
    for x in xs:
        holes.append(round_top(2.1, 4.35, x, 0, 8).union(box(x - 1.05, CP.FOOT, x + 1.05, .1)))
        zig = LineString([(x + (1.22 if k % 2 else 1.52) * math.cos(a), 3.3 + (1.22 if k % 2 else 1.52) * math.sin(a)) for k, a in enumerate(np.linspace(.0, math.pi, 25))])
        m.relief(F, arch_ring(2.1, 4.35, x, 0, .62), 0, .12, s)
        m.relief(F, zig.buffer(.06).intersection(box(x - 1.375, 3, x + 1.375, 6)), .12, .24, s)
        m.relief(F, arch_ring(2.1, 4.35, x, 0, .66, .54).intersection(box(x - 1.375, 3, x + 1.375, 6)), .1, .32, s)
        W = F.moved(0, 0, -.45)
        FR.grille(m, W, x - 1.05, x + 1.05, .05, 2.0, 0, .13)
    loggia(m, F, 4.3, .05, 4.9, 2.8, [(-2.75, 1.6, 2.8), (0, 1.7, 3.0), (2.75, 1.6, 2.8)], s, leaf=BROWN)
    for x in (-4.12, -1.375, 1.375, 4.12):
        m.block(F, x - .36, x + .36, CP.FOOT, .75, -.35, .34, s)
        for o in (-.13, .13):
            m.lathe(F.at([x + o, .75], .1), [(.17, 0), (.13, .15), (.12, 1.9), (.19, 2.2), (.19, 2.35)], 8, s)
        m.block(F, x - .34, x + .34, 3.1, 3.3, -.3, .32, s)
    m.ledge(F, -w, w, 5.35, .4, 0, .4, s)
    for x in np.arange(-w + .15, w, .33):
        m.block(F, x - .08, x + .08, 5.1, 5.35, 0, .22, s)
    n = 13                                                                                                # a row of blind arches
    for i in range(n):
        x = (i - (n - 1) / 2) * .72
        m.relief(F, arch_ring(.5, 1.35, x, 6.0, .1), 0, .14, s)
        m.lathe(F.at([x + .36, 6.0], .06), [(.09, 0), (.06, .1), (.06, .85), (.1, 1.05), (.1, 1.12)], 6, s)
    m.ledge(F, -w, w, 7.5, .35, 0, .42, s)
    y, r = 9.7, 5.4
    eye = rose_window(m, F, 0, 12.0, 2.1, s, 12, .5)
    for a, b, o in ((2.15, 2.4, .32), (2.45, 2.75, .2)):
        m.relief(F, disc(0, 12.0, b, 9).difference(disc(0, 12.0, a, 9)), 0, o, s)
    k = np.arange(28) * 2 * math.pi / 28
    m.buds(F.at(np.column_stack([2.6 * np.cos(k), 12.0 + 2.6 * np.sin(k)]), .18), (.13, .12, .13), s)
    for a in np.linspace(.30, math.pi - .30, 11):
        c = np.array([(r + .1) * math.cos(a), y + (r + 1.2) * math.sin(a)])
        q = disc(*c, .36, 5)
        holes.append(q)
        m.relief(F, q, -.4, -.38, DARK, sides=False)
        m.relief(F, disc(*c, .5, 5).difference(q), 0, .12, s)
    t = np.linspace(0, math.pi, 25)
    for o, wide, out in ((-.62, .1, .2), (.78, .13, .26)):
        m.relief(F, LineString(np.column_stack([(r + o) * np.cos(t), y + (r + 1.2 + o) * np.sin(t)])).buffer(wide, cap_style="flat"), 0, out, s)
    for e in (-1, 1):
        x = e * 5.35
        q = round_top(.8, 2.1, x, 8.3, 5)
        holes.append(q)
        m.relief(F, q, -.4, -.38, GLASS, sides=False)
        m.relief(F, arch_ring(.8, 2.1, x, 8.3, .2), 0, .14, s)
        for o in (-.55, .55):
            column(m, F.at([x + o, 8.3], .08), .09, 1.7, s)
        coping(m, F, (e * (g + .3), 16.2), (0, 19.3), 0, 1.0, .55, s, high=.45)
        coping(m, F, (e * (g + .1), 15.8), (0, 18.9), 0, .2, .2, s, high=.2)
        a_, b_ = np.array([e * g, 15.9]), np.array([0, 19.05])
        for q_ in np.linspace(.04, .96, 17):
            p = a_ + (b_ - a_) * q_
            m.block(F, p[0] - .09, p[0] + .09, p[1] - .02, p[1] + .3, 0, .4, s)
        m.block(F, *sorted((e * (g - .45), e * g)), 7.9, 15.8, 0, .16, s)
        # The bays beside it.
        x = e * 8.2
        for q, h in ((1.2, 1.9), (3.9, 1.05)):
            holes.append(square(m, F, x, q, .75, h, 1, 1, s, trim=.1))
            for o in (-.6, .6):
                column(m, F.at([x + o, q], .06), .09, h, s)
        holes += twin(m, F, x, 8.7, 1.5, 1.7, s, 3, .1, False, plain=True)
        m.ledge(F, *sorted((e * g, e * w)), 11.0, .4, 0, .4, s)
        m.strip(F, *sorted((e * g, e * (w + .1))), [(.3, 11.4), (-2.6, 13.2)], SLATE)
    tablets(m, F, 0, 19.75, 1.15, -.1, s)
    slab(m, F, shapely.union_all([box(-w, CP.FOOT, w, 11.2), Polygon([(-g, 11), (g, 11), (g, 16.2), (0, 19.4), (-g, 16.2)])]), [*holes, eye], .45, s, body=1.2)


# --- The Temple du Saint-Esprit in Rue Roquépine -------------------------------------------------------------------------------------------------------------------------------

def roquepine_wall(m, a, b, xs, holes=(), skip=0.0):
    """One of its fronts on the street: windows in green frames on the ground floor, a storey with ledges, a low one under the roof."""
    (F, l), s = between(a, b), STONE
    holes = list(holes)
    for x in xs:
        if abs(x) >= skip:
            q = box(x - .75, 1.7, x + .75, 5.0)
            holes.append(q)
            m.relief(F, q, -.4, -.38, GLASS, sides=False)
            lines = [box(x + o - .035, 1.7, x + o + .035, 5) for o in (-.72, 0, .72)] + [box(x - .75, y - .035, x + .75, y + .035) for y in (1.74, 2.5, 3.9, 4.4, 4.96)]
            lines += [LineString([(x + e * .75, y0), (x, y1)]).buffer(.03) for e in (-1, 1) for y0, y1 in ((1.7, 2.5), (2.5, 1.7), (4.4, 5.0), (5.0, 4.4))]
            m.relief(F, shapely.union_all(lines).intersection(q), -.38, -.3, GREEN)
            m.relief(F, q.buffer(.2, join_style="mitre").difference(q), 0, .1, s)
            m.ledge(F, x - 1.1, x + 1.1, 5.3, .22, 0, .25, s)
            holes.append(square(m, F, x, 7.5, 1.25, 2.3, 2, 3, s, bar=GREEN, trim=.18))
            FR.railing(m, F, x - .62, x + .62, 7.5, .75, 0, .1, False, False)
            m.ledge(F, x - .95, x + .95, 10.1, .22, 0, .25, s)
        holes.append(square(m, F, x, 13.4, 1.1, 1.65, 2, 2, s, bar=GREEN, trim=.14))
    m.block(F, -l / 2, l / 2, CP.FOOT, 1.0, 0, .14, s)
    for y, h, o in ((6.0, .3, .22), (6.9, .2, .14), (11.6, .55, .45), (12.7, .2, .12), (16.0, .5, .5)):
        m.ledge(F, -l / 2, l / 2, y, h, 0, o, s)
    for e in (-1, 1):
        for y0, y1 in ((1.0, 6.0), (6.9, 11.6)):
            Q.pilaster(m, F, e * (l / 2 - .5), y0, y1, .35, .14, s, "doric", .3)
    slab(m, F, box(-l / 2 - .02, CP.FOOT, l / 2 + .02, 16.5), holes, .4, s, body=.6)
    return F, l


def roquepine(m, plans):
    """Baltard, 1865: a church that hides in a corner house. A porch of four columns and a clock tower are all that tells."""
    whole, s = shapely.union_all(list(plans.values())).buffer(.3, join_style="mitre").buffer(-.3, join_style="mitre"), STONE
    hall = Point(0, 0).buffer(1, quad_segs=10)
    hall = shapely.transform(hall, lambda q: q * [12.4, 9.8] + [-2.2, -.6])
    rest = whole.intersection(box(-60, -60, 7.4, 10.6)).difference(hall)
    MWshell(m, [(rest, 12.5, None, lambda a, b, u, t, n: CP.flank(m, *between(a, b), u, t, 0, C, (1.2, 2.2), s))])
    LV.flat(m, rest, 12.5)
    c = np.array(shapely.geometry.polygon.orient(hall, 1.0).exterior.coords)[:-1]
    for p, q in zip(c, np.roll(c, -1, axis=0)):                                                           # the oval hall with its roof of zinc and glass
        W, l = between(p, q)
        m.relief(W, box(-l / 2 - .01, 10.0, l / 2 + .01, 16.4), -.3, 0, s)
        m.relief(W, round_top(.9, 1.9, 0, 13.6, 4), 0, .04, GLASS, sides=False)
        m.ledge(W, -l / 2, l / 2, 16.1, .4, 0, .3, s)
        r = lambda k, y: [(*(np.array([-2.2, -.6]) + (e - [-2.2, -.6]) * k), y) for e in (p, q)]
        for (k0, y0), (k1, y1), f in (((1.03, 16.5), (.8, 18.6), LEAD), ((.8, 18.6), (.45, 20.2), LEAD), ((.45, 20.2), (.02, 21.2), LEAD)):
            u, v = r(k0, y0), r(k1, y1)
            plane(m, [u[0], u[1], v[1], v[0]], f)
    corners = [(16.4, -13.4), (16.3, 13.6), (13.0, 17.2), (-8.3, 22.9), (-12.2, 10.6)]
    # Rue Roquépine, with the porch.
    P = -.6                                                                                               # where the porch stands along the front
    doors = [P + k * 2.35 for k in (-1, 0, 1)]
    holes = [box(x - .8, .5, x + .8, 9.2) for x in doors]
    F, _ = roquepine_wall(m, *corners[:2], [P + k for k in (-11.2, -8.4, -5.6, 5.6, 8.4, 11.2)], holes)
    for x in doors:
        q = box(x - .8, .5, x + .8, 9.2)
        m.relief(F, q, -.5, -.48, GREEN, sides=False)
        for e in (-1, 1):
            for y0, y1 in ((.7, 1.6), (1.8, 4.6)):
                m.relief(F, box(x + e * .39 - .3, y0, x + e * .39 + .3, y1), -.48, -.42, GREEN)
        m.block(F, x - .02, x + .02, .5, 4.8, -.48, -.44, DARK)
        m.block(F, x - .8, x + .8, 4.8, 5.2, -.48, -.2, GREEN)
        g = box(x - .65, 5.4, x + .65, 9.0)
        m.relief(F, g, -.47, -.45, GLASS, sides=False)
        bars = [LineString([(x - 2 + o, 5.4), (x + 1.6 + o, 9.0)]) for o in np.arange(-2, 4, .5)] + [LineString([(x + 2 + o, 5.4), (x - 1.6 + o, 9.0)]) for o in np.arange(-4, 2, .5)]
        m.relief(F, shapely.union_all(bars).buffer(.025).intersection(g).union(g.difference(g.buffer(-.06))), -.45, -.38, GREEN)
    for k in (-1.5, -.5, .5, 1.5):
        x = P + k * 2.35
        m.block(F, x - .55, x + .55, CP.FOOT, .5, 0, 1.0, s)
        pillar(m, F.at([x, .5], .35), .42, 8.8, s, "ionic", True)
    beam_on(m, F, P - 4.05, P + 4.05, 9.3, 10.8, .85, s, "plain", 0)
    hood(m, F, P, 10.8, 4.4, 2.0, .8, "gable", s, .8)
    m.block(F, P - 4.1, P + 4.1, CP.FOOT, .3, 0, 1.5, s)
    # The corner, and Rue d'Astorg.
    roquepine_wall(m, *corners[1:3], [0])
    W, a = between(*corners[2:4])
    roquepine_wall(m, *corners[2:4], np.arange(-a / 2 + 2.2, a / 2 - 1, 3.2))
    for p, q in (corners[3:5], ((7.4, -13.5), (16.4, -13.4))):
        W, a = between(p, q)
        m.relief(W, box(-a / 2, CP.FOOT, a / 2, 16.5), -.3, 0, s)
    street = Polygon([(16.3, -13.4), (16.2, 13.6), (12.9, 17.1), (-8.2, 22.8), (-6.0, 14.0), (7.0, 10.0), (7.4, -13.4)])
    for p, q in (((-12.2, 10.6), (-5.0, 10.6)), ((7.4, 10.4), (7.4, -13.4)), ((-6.0, 14.0), (7.0, 10.0))):
        W, a = between(p, q)
        m.relief(W, box(-a / 2, 10.0, a / 2, 16.5), -.3, 0, s)
    LV.roof(m, street, [(2.0, 18.4)], 16.5)
    # The clock tower behind the porch.
    u, v = float(F.at([P, 0], -1.9)[0]), float(F.at([P, 0], -1.9)[1])
    for d in SIDES:
        W = on(u + d[0] * 1.75, v + d[1] * 1.75, d)
        q = round_top(1.5, 3.1, 0, 21.2, 5).union(box(-.75, 21.2, .75, 23.6))
        m.relief(W, box(-1.75, 15.0, 1.75, 25.2).difference(box(-.8, 21.0, .8, 24.2)), -.35, 0, s)
        g = box(-.8, 21.0, .8, 24.2)
        m.relief(W, g, -.35, -.33, DARK, sides=False)
        bars = [LineString([(-6 + o, 21.0), (-6 + o + 3.2, 24.2)]) for o in np.arange(0, 12, .42)] + [LineString([(6 - o, 21.0), (6 - o - 3.2, 24.2)]) for o in np.arange(0, 12, .42)]
        m.relief(W, shapely.union_all(bars).buffer(.03).intersection(g), -.3, -.2, GREEN)
        for e in (-1, 1):
            Q.pilaster(m, W, e * 1.42, 20.4, 24.6, .28, .14, s, "doric", .4)
        m.ledge(W, -1.85, 1.85, 19.9, .35, 0, .3, s)
        m.ledge(W, -1.9, 1.9, 24.6, .5, 0, .4, s)
        m.relief(W, Polygon([(-1.95, 25.1), (1.95, 25.1), (0, 26.1)]), -.6, .3, s)
        station_clock(m, 0, 18.4, .1, .72, W)
        for e in (-1, 1):
            m.buds(W.at([e * 1.75, 25.6], 0), (.22, .22, .4), s)
    m.lathe((u, v, 0), [(2.7, 25.2), (.2, 26.6)], 4, LEAD, True, math.pi / 4)
    cross_of_stone(m, on(u, v), 0, 26.4, 1.9, .1, s)
    return whole


# --- The Annonciation in Rue Cortambert --------------------------------------------------------------------------------------------------------------------------------------------

def annonciation(m, F, w, walls, ridge, st, finish):
    """1892: millstone between bands of white stone, a rose of twelve leaves, a porch up some steps, a bell in a little gable."""
    s, w = STONE, 5.5
    y, top = 13.0, 16.8
    face = Polygon([(-w, CP.FOOT), (w, CP.FOOT), (w, y), (.9, top - .6), (.9, top + .2), (-.9, top + .2), (-.9, top - .6), (-w, y)])
    porch = round_top(2.6, 5.0, 0, 1.6, 8)
    eye = rose_window(m, F, 0, 11.2, 1.75, s, 12, .45)
    slab(m, F, face, [porch, eye], .5, ROCK, body=.9)
    m.relief(F, disc(0, 11.2, 2.25, 9).difference(disc(0, 11.2, 1.8, 9)), 0, .28, s)
    for x in (-3.9, 3.9):                                                                                 # bands
        m.relief(F, box(*sorted((x - math.copysign(1.4, x), math.copysign(w, x)))[:1], 6.6, max(x - math.copysign(1.4, x), math.copysign(w, x)), 7.1), 0, .06, s)
    m.relief(F, box(-w, 10.5, w, 10.95).difference(disc(0, 11.2, 2.2, 9)), 0, .06, s)
    for e in (-1, 1):
        for i in range(9):                                                                                # steps of white stone under the slope
            a, b = w - i * .56, y - .7 + i * .42
            m.relief(F, box(*sorted((e * (a - .56), e * a))[:1], b, max(e * (a - .56), e * a), b + 1.0).intersection(face), 0, .06, s)
        coping(m, F, (e * (w + .3), y - .1), (e * .8, top - .5), 0, .9, .4, s, high=.45)
        m.block(F, *sorted((e * (w - .45), e * w)), CP.FOOT, y - .5, 0, .12, s)
        for i, q in enumerate(np.arange(1.7, y - 1, .5)):
            m.block(F, *sorted((e * (w - (.95 if i % 2 else .6)), e * w)), q, q + .46, 0, .1, s)
    m.block(F, -w, w, CP.FOOT, 1.6, 0, .16, s)
    B = Polygon([(-.95, top - .7), (.95, top - .7), (.95, top + 3.0), (0, top + 3.9), (-.95, top + 3.0)])
    q, o = round_top(.85, 1.7, 0, top + 1.1, 5), disc(0, top - .1, .35, 5)
    m.relief(F, B.difference(q).difference(o), -.8, .2, s, back=True)
    m.relief(F, o, -.2, -.18, DARK, sides=False)
    m.lathe(F.at([0, 0], -.3), [(.36, top + 1.3), (.28, top + 1.5), (.2, top + 1.95), (.05, top + 2.1)], 8, IRON)
    for e in (-1, 1):
        coping(m, F, (e * 1.2, top + 2.8), (0, top + 3.95), .2, 1.1, .12, s, high=.25)
        m.block(F, *sorted((e * .8, e * 1.15)), top - 1.2, top - .6, 0, .45, s)
    m.block(F, -1.1, 1.1, top + .5, top + .8, -.9, .32, s)
    cross_of_stone(m, F, 0, top + 4.1, 1.0, -.3, s)
    # The porch.
    P = F.moved(0, 0, .95)
    front_ = Polygon([(-2.35, 5.0), (2.35, 5.0), (2.35, 6.5), (0, 9.1), (-2.35, 6.5)])
    arch = round_top(2.6, 5.0, 0, 1.6, 8)
    m.relief(P, front_.difference(arch), -1.0, 0, s)
    m.relief(P, arch_ring(2.6, 5.0, 0, 1.6, .5, .3), 0, .12, s)
    for e in (-1, 1):
        coping(m, P, (e * 2.6, 6.25), (0, 8.95), 0, 1.0, .25, s, high=.32)
        m.block(P, *sorted((e * 1.3, e * 2.35)), CP.FOOT, 1.9, -1.0, 0, s)
        m.block(P, *sorted((e * 1.3, e * 2.35)), 1.9, 5.0, -1.0, -.62, s)
        pillar(m, P.at([e * 1.8, 1.9], -.35), .27, 3.1, s, "corinthian", False)
    m.buds(P.at([0, 9.6], -.2), (.22, .2, .5), s)
    door = FR_door(m, F.moved(0, 0, -.9), 0, 1.7, 1.6, 2.7, s, DARK, trim=.3)
    m.relief(F.moved(0, 0, -.9), round_top(2.6, 5.0, 0, 1.6, 8).difference(box(-1.1, 1, 1.1, 4.6)), -.1, 0, s, sides=False)
    m.relief(F.moved(0, 0, -.88), round_top(1.9, 1.2, 0, 4.55, 6), 0, .04, Q.MIMOSA, sides=False)
    m.block(F, -1.3, 1.3, CP.FOOT, 1.6, -1.3, .95, s)
    for i in range(9):
        m.block(P, -2.35, 2.35, CP.FOOT, 1.6 - (i + 1) * .165, i * .3, (i + 1) * .3, s)
    for e in (-1, 1):
        stair_rail(m, P.at([e * 1.2, 1.6], 0), P.at([e * 1.2, .15], 2.7))


# --- The Temple de l'Étoile -------------------------------------------------------------------------------------------------------------------------------------------------------------

def etoile(m):
    """1874, on Avenue de la Grande Armée: a narrow Gothic front of white stone between tall houses."""
    F, s, w = on(21.4, 5.25), STONE, 5.75
    holes = [gate(m, F, 0, 3.2, 3.6, 6.2, 3, 0, 0, .15, 3.0, None, "window", finish=s, leaf=DARK, iron=False)]
    m.relief(F, Polygon([(-2.05, 4.6), (2.05, 4.6), (0, 8.7)]).difference(pointed(3.6, 3.7, 6.6, 0, .1, 8)), 0, .22, s)
    for e in (-1, 1):
        m.buds_along(F.at([e * 2.05, 4.8], .3), F.at([0, 8.8], .3), .5, .16, s)
        coping(m, F, (e * 2.05, 4.5), (0, 8.55), 0, .2, .38, s, high=.2)
        # The doors and round windows at the sides.
        x = e * 4.0
        q = pointed(1.5, 2.5, 3.6, x, .15, 6).union(box(x - .75, CP.FOOT, x + .75, .2))
        holes.append(q)
        m.relief(F, q, -.5, -.48, GLASS, sides=False)
        m.relief(F, q.difference(q.buffer(-.1)).union(box(x - .04, 0, x + .04, 2.6)).union(box(x - .8, 2.5, x + .8, 2.62)), -.48, -.4, IRON)
        m.relief(F, q.buffer(.22, join_style="mitre").difference(q).intersection(box(-9, 1.8, 9, 9)), 0, .16, s)
        coping(m, F, (x - 1.25, 3.0), (x, 5.2), 0, .1, .22, s, .4, high=.2)
        coping(m, F, (x + 1.25, 3.0), (x, 5.2), 0, .1, .22, s, .4, high=.2)
        eye = rose_window(m, F, x, 6.6, .72, s, 6, .4)
        holes.append(eye)
        for k in np.linspace(-.95, .95, 5):
            m.relief(F, arch_ring(.36, .55, x + k, 8.0, .08), 0, .14, s)
        for x_, top, wide in ((2.6, 16.6, .42), (5.35, 14.6, .38)):
            pier(m, F, e * x_, wide, CP.FOOT, top, .75, s, 2.4, stages=4)
    m.ledge(F, -w, w, 9.0, .5, 0, .5, s)
    m.block(F, -.3, .3, 9.2, 10.3, .2, .75, s)
    figures.put(m, F, "putto", 0, 10.2, .5, 1.0, s, version="tiny")
    for a, b in ((-5.0, -3.0), (3.0, 5.0)):
        tracery(m, F, a, b, 9.55, 1.15, .2, s)
        for i in range(4):                                                                                # small blind arches that climb towards the gable
            x = a + (i + .5) * .5
            h = 13.0 + (i if a < 0 else 3 - i) * .75
            m.block(F, x - .25, x + .25, 10.0, h, -.4, 0, s)
            m.relief(F, pointed(.34, h - 11.6, h - 11.2, x, 10.9, 3).difference(pointed(.22, h - 11.7, h - 11.35, x, 10.9, 3)), 0, .1, s)
            m.relief(F, Polygon([(x - .25, h), (x + .25, h), (x, h + .7)]), -.4, .08, s, back=True)
    big = bay(m, F, 2.5, 3.4, 5.4, 0, 10.7, 3, 0, .6, "lights", s, .24, hood=1.0)
    eye = shapely.union_all([disc(.24 * math.cos(a), 18.2 + .24 * math.sin(a), .25, 4) for a in (math.pi / 2, math.pi * 7 / 6, -math.pi / 6)])
    m.relief(F, eye, -.4, -.38, GLASS, sides=False)
    m.relief(F, disc(0, 18.2, .78, 6).difference(disc(0, 18.2, .62, 6)), 0, .14, s)
    mid = Polygon([(-2.5, 9), (2.5, 9), (2.5, 18.6), (0, 22.6), (-2.5, 18.6)])
    for e in (-1, 1):
        coping(m, F, (e * 2.6, 18.4), (0, 22.5), 0, .7, .2, s, .5, high=.3)
        m.pinnacle(F.at([e * 2.55, 17.6], .1), .55, 2.6, s)
    cross_of_stone(m, F, 0, 22.9, 1.6, -.2, s)
    slab(m, F, shapely.union_all([box(-w, CP.FOOT, w, 9.4), mid]), [*holes, big, eye], .5, s, body=2.7)
    m.relief(F, box(-w, 9, w, 13.0).difference(mid), -2.7, -.6, s)
    LV.flat(m, box(18.6, -.6, 20.9, 11.1), 12.9)
    m.block(F, -1.6, 1.6, CP.FOOT, .15, -.6, .5, s)


# --- The Temple des Batignolles --------------------------------------------------------------------------------------------------------------------------------------------------------------

def under_slope(m, F, a, b, n, finish=STONE, high=.7):
    """Small brackets that climb under the edge of a gable."""
    a, b = np.array(a, float), np.array(b, float)
    for t in (np.arange(n) + .5) / n:
        p = a + (b - a) * t
        m.block(F, p[0] - .13, p[0] + .13, p[1] - high, p[1], 0, .24, finish)
        m.block(F, p[0] - .24, p[0] + .24, p[1] - high * .35, p[1], 0, .3, finish)


def temple_batignolles(m, F, w, walls, ridge, st, finish):
    """1898: a gable with three windows under one arch, a round-headed door with columns, and a tower with a spire of slate at its right."""
    s = finish
    F, w = F.moved(-.3, 0, 0), 5.6
    door = lunette(m, F, 0, 2.3, .5, 3.1, 0, s, .8, SMOKE, deep=.7, columns_=True)
    three = [bay(m, F, .95, 0, h, x, 6.9, 1, 0, .45, "lights", s, .08, round_=True) for x, h in ((-1.45, 3.4), (0, 4.4), (1.45, 3.4))]
    m.relief(F, arch_ring(4.4, 5.3, 0, 6.9, .45, .1), 0, .2, s)
    for x in (-2.05, -.72, .72, 2.05):
        column(m, F.at([x, 6.9], .06), .11, 2.8, s)
    m.ledge(F, -2.8, 2.8, 6.5, .35, 0, .3, s)
    for x in (-2.4, -1.2, 0, 1.2, 2.4):
        m.block(F, x - .1, x + .1, 6.2, 6.5, 0, .2, s)
    small = [square(m, F, x, 1.6, .75, 1.7, 1, 3, s, trim=.16) for x in (3.9,)]
    slit = box(-.14, 13.2, .14, 14.4)
    m.relief(F, slit, -.3, -.28, DARK, sides=False)
    slab(m, F, Polygon([(-w, CP.FOOT), (w, CP.FOOT), (w, 11.0), (0, 16.4), (-w, 11.0)]), [door, *three, *small, slit], .45, s, body=1.0)
    for e in (-1, 1):
        coping(m, F, (e * (w + .3), 10.8), (0, 16.4), 0, .9, .4, s, high=.4)
        under_slope(m, F, (e * w, 11.0), (0, 16.4), 11, s)
        quoins(m, F, e * w, .8, 10.4, -e, s, .7, .8, .45, .05)
    m.block(F, -.4, .4, 16.2, 17.1, -.6, .25, s)
    cross_of_stone(m, F, 0, 17.1, 1.3, -.2, s)
    m.block(F, -w, w, CP.FOOT, .5, 0, .14, s)
    stairs_(m, F, 1.4, .5, .8, 3, s)
    # The tower.
    u, v, r = 12.6, 5.9, 2.15
    T = on(u + r, v)
    way = lunette(m, T, 0, 1.4, .5, 3.0, 0, s, .3, SMOKE)
    slot = box(-.35, 6.4, .35, 8.6)
    m.relief(T, slot, -.4, -.38, GLASS, sides=False)
    m.relief(T, slot.buffer(.2, join_style="mitre").difference(slot), 0, .12, s)
    for k, d in enumerate(SIDES):
        W = on(u + d[0] * r, v + d[1] * r, d)
        q = round_top(.6, 1.7, 0, 11.6, 4)
        m.relief(W, q, -.4, -.38, DARK, sides=False)
        wall(m, W, 0, box(-r, CP.FOOT, r, 14.6), [q] + ([way, slot] if k == 0 else []), .4, s)
        m.ledge(W, -r, r, 10.2, .3, 0, .25, s)
        for e in (-1, 1):
            quoins(m, W, e * r, .8, 14.0, -e, s, .7, .7, .4, .05)
            m.buds(W.at([e * (r - .25), 15.0], -.25), (.3, .3, .55), s)
    m.lathe((u, v, 0), [(r * 1.414, 14.6), (2.25, 15.8)], 4, s, True, math.pi / 4)
    t, o = math.pi / 8, 2.05
    for i in range(8):
        a = i * math.pi / 4
        d = np.array([math.cos(a), math.sin(a), 0])
        W = Frame(np.array([u, v, 0]) + d * o * math.cos(t), d)
        q = round_top(.72, 3.2, 0, 16.8, 4)
        half = o * math.sin(t)
        m.relief(W, q, -.35, -.33, DARK, sides=False)
        for y in np.arange(17.0, 19.6, .5):
            m.strip(W, -.36, .36, [(-.33, y + .3), (-.06, y)], SLATE)
        wall(m, W, 0, box(-half - .01, 14.6, half + .01, 20.8), [q], .35, s)
        m.ledge(W, -half - .05, half + .05, 16.2, .3, 0, .18, s)
        m.ledge(W, -half - .1, half + .1, 20.4, .4, 0, .32, s)
        for x in (-.5, 0, .5):
            m.block(W, x - .1, x + .1, 20.05, 20.4, 0, .24, s)
    m.lathe((u, v, 0), [(2.55, 20.8), (1.75, 22.4), (.07, 31.5)], 8, SLATE, True, t)
    cross_on(m, u, v, 31.3, 1.7)


# --- The Temple de Belleville ----------------------------------------------------------------------------------------------------------------------------------------------------------------------

def temple_belleville(m, F, w, walls, ridge, st, finish):
    """1880: bare ashlar, three windows, and a little porch in which the Bible lies open."""
    s = finish
    three = [bay(m, F, .95, 0, 2.7, x, 9.4, 2, 0, .4, "lights", s, .14, round_=True) for x in (-1.5, 0, 1.5)]
    m.ledge(F, -2.4, 2.4, 8.4, .25, 0, .22, s)
    for x in (-1.5, 0, 1.5):
        m.relief(F, box(x - .5, 8.7, x + .5, 9.1), 0, .06, WHITE)
    side = [bay(m, F, .6, 0, 2.3, x, 2.1, 1, 0, .4, "lights", s, .2, round_=True) for x in (-3.9, 3.9)]
    hole = box(-1.05, .5, 1.05, 3.6)
    slot = box(-.25, 14.6, .25, 15.2)
    m.relief(F, slot, -.3, -.28, DARK, sides=False)
    slab(m, F, Polygon([(-w, CP.FOOT), (w, CP.FOOT), (w, walls), (.5, ridge), (-.5, ridge), (-w, walls)]), [*three, *side, hole, slot], .45, s, body=.9)
    door = FR_door(m, F.moved(0, 0, -.1), 0, 2.1, .5, 3.1, s, SCARLET, deep=.4, trim=0)
    for e in (-1, 1):
        coping(m, F, (e * (w + .35), walls - .2), (e * .4, ridge - .1), 0, .9, .4, s, high=.4)
        for y0, y1, o in ((CP.FOOT, 5.4, .75), (5.4, 11.2, .45)):
            m.block(F, *sorted((e * (w - .75), e * w)), y0, y1, 0, o, s)
            m.strip(F, *sorted((e * (w - .75), e * w)), [(o, y1), (0 if y0 > 0 else .45, y1 + .6)], s)
    m.block(F, -.55, .55, ridge - .3, ridge + .6, -.8, .3, s)
    m.lathe(F.at([0, 0], -.25), [(.42, ridge + .6), (.42, ridge + 1.3), (.2, ridge + 1.5)], 8, s, True)
    m.ledge(F, -w, w, 13.0, .2, 0, .14, s)
    m.block(F, -w, w, CP.FOOT, .8, 0, .2, s)
    # The porch.
    P, y = F.moved(0, 0, .55), 3.9
    face = Polygon([(-2.0, y - .1), (2.0, y - .1), (2.0, 5.5), (0, 7.2), (-2.0, 5.5)]).difference(disc(0, y, 1.35, 9))
    m.relief(P, face, -.6, 0, s)
    m.relief(P, disc(0, y, 1.6, 9).difference(disc(0, y, 1.36, 9)).intersection(box(-9, y, 9, 20)), 0, .12, s)
    m.relief(F, disc(0, y, 1.35, 9).intersection(box(-9, 3.6, 9, 20)), 0, .08, s, sides=False)
    for e in (-1, 1):
        coping(m, P, (e * 2.3, 5.3), (0, 7.2), 0, .6, .2, s, high=.26)
        m.block(P, *sorted((e * 1.85, e * 2.35)), 5.2, 5.75, -.6, .3, s)
        m.block(F, *sorted((e * 1.2, e * 2.05)), 3.3, 3.9, 0, .7, s)
        m.block(F, *sorted((e * 1.3, e * 1.9)), 2.9, 3.3, 0, .4, s)
        q = Polygon([(e * .02, 4.15), (e * .52, 4.25), (e * .52, 4.95), (e * .02, 4.85)])
        m.relief(F, q, .08, .3, s)
        for k in np.arange(4.3, 4.85, .13):
            m.relief(F, box(*sorted((e * .1, e * .44))[:1], k, max(e * .1, e * .44), k + .045), .3, .32, IRON, sides=False)
        m.buds(F.at([[e * .8, 4.3], [e * 1.05, 4.15], [e * .75, 4.6]], .12), (.16, .08, .16), s)
    m.buds(P.at([[0, 7.5], [0, 7.85]], -.2), (.2, .18, .25), s)
    stairs_(m, F, 1.3, .5, .7, 3, s)


# --- The Swedish church ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------

def swedish_gable(m, F, w, walls, ridge, st, finish):
    s = finish
    big = bay(m, F, 1.7, 0, 6.6, 0, 5.8, 3, 0, .5, "lights", STONE, .12, bar=.09, round_=True)
    slab(m, F, Polygon([(-w, CP.FOOT), (w, CP.FOOT), (w, walls + .2), (0, ridge + .3), (-w, walls + .2)]), [big], .5, s, body=.8)
    for e in (-1, 1):
        coping(m, F, (e * (w + .1), walls + .1), (0, ridge + .3), 0, .8, .12, TILE, high=.22)
        for o in (.75, 1.15):
            m.relief(F, LineString([(e * (w - .1), walls - o), (0, ridge - o - .2)]).buffer(.07, cap_style="flat"), 0, .08, STONE)
    m.relief(F, box(-w, CP.FOOT, w, 1.1), 0, .1, STONE)
    m.relief(F, shapely.union_all([box(-.09, 15.2, .09, 17.4), box(-.6, 16.4, .6, 16.58)]), 0, .1, STONE)


def swedish(m, *_):
    """Falk, 1913: a piece of Stockholm in dark brick, with a court behind three arches and a tower with two caps of copper."""
    s = BRICK
    # The arches on the street.
    F, half = on(12.3, -1.15), 5.9
    holes = [round_top(2.7, 3.6, x, 0, 8).union(box(x - 1.35, CP.FOOT, x + 1.35, .1)) for x in (-3.8, 0, 3.8)]
    for x in (-3.8, 0, 3.8):
        m.relief(F, arch_ring(2.7, 3.6, x, 0, .5), 0, .1, s)
        m.relief(F, arch_ring(2.7, 3.6, x, 0, .56, .5), 0, .16, STONE)
    wall(m, F, 0, box(-half, CP.FOOT, half, 5.7), holes, .9, s)
    m.relief(Frame(F.at([0, 0], -.9), -F.n), box(-half, CP.FOOT, half, 5.7).difference(shapely.union_all([shapely.affinity.scale(h, -1, 1, origin=(0, 0)) for h in holes])), -.05, 0, s, sides=False)
    m.strip(F, -half, half, [(.35, 5.6), (-.45, 6.1)], TILE)
    m.strip(Frame(F.at([0, 0], -.9), -F.n), -half, half, [(.35, 5.6), (-.45, 6.1)], TILE)
    m.block(F, -half, half, 5.35, 5.6, -.95, .18, s)
    # The back of the court: the porch of the church.
    B = on(-.1, -1.2)
    q = lunette(m, B, 0, 2.2, .1, 2.9, 0, s, .45, WOOD, 4, .6, field=STONE)
    houses(m, B, -5.8, 5.6, 11.6, [(5.2, 1.7), (8.6, 1.7)], (-4.2, -2.1, 2.1, 4.2), 1.0, s, [q], trim=0, bar=WHITE)
    # The tower.
    u, v, r = -2.7, 3.5, 2.45
    for d in SIDES:
        W = on(u + d[0] * r, v + d[1] * r, d)
        eyes = [round_top(.7, 2.0, x, 21.6, 4) for x in (-.6, .6)]
        for q in eyes:
            m.relief(W, q, -.4, -.38, DARK, sides=False)
        wall(m, W, 0, box(-r, 10.0, r, 26.0), eyes, .4, s)
        station_clock(m, 0, 19.2, .1, .95, W, GOLD)
        m.ledge(W, -r, r, 25.6, .4, 0, .3, s)
        m.relief(W, box(-r, 24.4, r, 25.6).difference(shapely.union_all([box(x - .12, 24.6, x + .12, 25.4) for x in np.arange(-2, 2.1, .5)])), 0, .1, s)
    k = math.sqrt(2)
    m.lathe((u, v, 0), [((r + .4) * k, 26.0), (1.9 * k, 28.2), (1.7 * k, 30.0), (1.95 * k, 30.1), (1.1 * k, 31.8), (.95 * k, 33.2), (1.15 * k, 33.3), (.55 * k, 35.4), (.05, 42.0)], 4, VERDIGRIS, True, math.pi / 4)
    cross_on(m, u, v, 41.8, 1.4)
    # The parsonage on the left.
    H = on(12.35, -11.25)
    door = lunette(m, H, 1.9, 1.3, .3, 2.6, 0, s, .25, WOOD, field=STONE)
    houses(m, H, -3.9, 3.9, 12.0, [(4.1, 1.8), (6.9, 1.8), (9.6, 1.6)], (-2.4, 0, 2.4), 1.15, s, [door, square(m, H, -1.6, 1.2, 1.4, 1.9, 3, 3, s, trim=0, bar=WHITE)], trim=0, bar=WHITE)
    m.block(H, -.9, .9, 6.4, 9.1, 0, .7, s)                                                                  # its bay window
    m.relief(H, box(-.7, 6.9, .7, 8.7), .7, .74, GLASS, sides=False)
    for x in (-.35, 0, .35):
        m.block(H, x - .03, x + .03, 6.9, 8.7, .74, .8, WHITE)
    m.strip(H, -1.0, 1.0, [(.85, 9.05), (0, 9.5)], TILE)
    FR.steep(m, Polygon([(-12.2, -15.4), (12.2, -15.0), (12.2, -7.3), (-.4, -7.2), (-.4, .9), (-12.2, .9)]), 11.9, 15.2, 3.4, 0, TILE)
    for x in (-2.2, 2.2):
        FR.dormer(m, H, x, 12.0, 1.0, 1.3, "stone", -.5, finish=BRICK)


# --- The First Church of Christ, Scientist -------------------------------------------------------------------------------------------------------------------------------------------------------------------

def scientist(m, plans):
    """A hall of the 1950s on Boulevard Saint-Jacques: ribs of dark brick with narrow windows, and a high window of glass on the diagonal over the doors."""
    whole, s = shapely.union_all(list(plans.values())).buffer(.2, join_style="mitre").buffer(-.2, join_style="mitre"), CLAY
    F, y0, y1 = on(9.7, 0), -4.7, 19.2
    MWshell(m, [(whole.intersection(box(-60, -60, 7.6, 60)), 9.0, None, lambda a, b, u, t, n: m.relief(between(a, b)[0], box(-between(a, b)[1] / 2, CP.FOOT, between(a, b)[1] / 2, 9.0), -.3, 0, WHITE))])
    LV.flat(m, whole, 9.0)
    a = 1.4                                                                                                     # to its left the doors, to its right the ribs
    xs = np.linspace(a + 1.7, y1 - 1.4, 8)
    holes = [box(x - .45, y, x + .45, y + 2.4) for x in xs for y in (2.6, 5.6)]
    for x in xs:
        for y in (2.6, 5.6):
            m.relief(F, box(x - .45, y, x + .45, y + 2.4), -.3, -.28, GLASS, sides=False)
            m.block(F, x - .45, x + .45, y + 1.7, y + 1.76, -.28, -.2, WHITE)
    face = box(a, 1.7, y1, 8.7)
    slab(m, F, face, holes, .3, BROWN, body=2.2)
    for q in np.arange(1.75, 8.65, .17):                                                                         # every other course stands out
        band = box(a, q, y1, q + .085).difference(shapely.union_all(holes))
        for g in shapely.get_parts(band):
            if g.geom_type == "Polygon" and g.area > .01:
                x0, _, x1, _ = g.bounds
                m.strip(F, x0, x1, [(.05, q), (.05, q + .085)], s)
    grids = []
    for x in xs:
        g = box(x - .95, .45, x + .95, 1.35)
        grids.append(g)
        m.relief(F, g, -.25, -.23, DARK, sides=False)
        for k in np.arange(x - .9, x + .95, .16):
            m.block(F, k - .02, k + .02, .45, 1.35, -.23, -.17, GREEN)
    slab(m, F.moved(0, 0, .15), box(a, CP.FOOT, y1, 1.7), grids, .4, WHITE, body=1.0)
    m.block(F, a - .2, y1 + .1, 8.7, 9.15, -1.2, .75, CONCRETE)
    # The doors.
    D = F.moved(0, 0, -.9)
    g = box(y0 + .3, 3.6, a - .3, 9.0)
    m.relief(D, g, -.3, -.28, GLASS, sides=False)
    bars = [LineString([(k, 3.6), (k + 5.4, 9.0)]) for k in np.arange(y0 - 6, a + 1, .85)] + [LineString([(k, 3.6), (k - 5.4, 9.0)]) for k in np.arange(y0, a + 7, .85)]
    m.relief(D, shapely.union_all(bars).buffer(.035, cap_style="flat").intersection(g), -.28, -.2, WHITE)
    leaves = []
    for x in (y0 + 1.6, y0 + 4.3):
        q = box(x - 1.15, .1, x + 1.15, 2.7)
        leaves.append(q)
        m.relief(D, q, -.3, -.28, GLASS, sides=False)
        m.relief(D, shapely.union_all([box(x + o - .05, .1, x + o + .05, 2.7) for o in (-1.1, -.55, 0, .55, 1.1)] + [box(x - 1.15, k, x + 1.15, k + .1) for k in (.1, 1.2, 2.6)]), -.28, -.2, GREEN)
    slab(m, D, box(y0, CP.FOOT, a, 9.4), [g, *leaves], .3, WHITE, body=1.3)
    m.block(F, a - .25, a, CP.FOOT, 9.0, -.9, .1, s)
    m.block(F, y0, y0 + .3, CP.FOOT, 9.4, -.9, .1, WHITE)
    m.block(F, y0 + .1, a + .2, 2.9, 3.05, -.9, 1.5, WHITE)
    m.block(F, y0 + .1, a + .2, 3.05, 3.6, 1.4, 1.5, WHITE)
    FR.letters(m, F, "PREMIERE EGLISE DU CHRIST SCIENTISTE", (y0 + a) / 2 + .15, 3.16, .32, 1.5, .03, .16, IRON, wide=.6)
    m.block(F, y0, a, CP.FOOT, .1, -.9, .6, STONE)
    m.block(F, y0, a, 9.0, 9.4, -1.0, .3, CONCRETE)
    return whole


# --- The Adventist church on Boulevard de l'Hôpital ------------------------------------------------------------------------------------------------------------------------------------------------------------------

def adventist(m, plans):
    """1926: a hall with a house of four storeys before it, of pale stone with teeth of brick between its windows."""
    whole, s = shapely.union_all(list(plans.values())).buffer(.2, join_style="mitre").buffer(-.2, join_style="mitre"), STONE
    hall, house = whole.intersection(box(-60, -60, 10.0, 60)), whole.intersection(box(10.0, -60, 20.7, 60))
    MWshell(m, [(hall, 9.6, None, lambda a, b, u, t, n: CP.flank(m, *between(a, b), u, t, 0, R, (1.2, 3.0), WHITE)), (house, 14.2, None, lambda a, b, u, t, n: m.relief(between(a, b)[0], box(-between(a, b)[1] / 2, u or CP.FOOT, between(a, b)[1] / 2, t), -.3, 0, s))])
    LV.flat(m, hall, 9.6)
    LV.roof(m, house, [(1.8, 16.6), (4.0, 17.4)], 14.3)
    F = on(21.6, -1.7)
    x0, x1, k = -7.3, 7.3, 2.6                                                                                         # the right third comes forward a little
    holes = []
    for x in (-6.0, -3.55, -2.05, .6):
        q = round_top(1.05, 2.4, x, 1.9, 5)
        holes.append(q)
        m.relief(F, q, -.4, -.38, DARK, sides=False)
        for o in np.arange(-.45, .5, .15):
            m.block(F, x + o - .015, x + o + .015, 1.9, 4.2, -.3, -.27, IRON)
        for y in np.arange(2.0, 4.1, .15):
            m.block(F, x - .5, x + .5, y, y + .03, -.3, -.27, IRON)
        m.relief(F, arch_ring(1.05, 2.4, x, 1.9, .24), 0, .12, s)
        for e in (-1, 1):
            column(m, F.at([x + e * .66, 1.9], .04), .1, 1.85, s)
        m.ledge(F, x - .85, x + .85, 1.55, .3, 0, .22, s)
    P = F.moved(0, 0, .3)
    gate_ = round_top(2.8, 3.9, 5.0, .9, 8)
    m.relief(P, gate_, -.5, -.48, GLASS, sides=False)
    m.relief(P, shapely.union_all([box(5 + o - .04, .9, 5 + o + .04, 5) for o in (-1.35, -.9, -.45, 0, .45, .9, 1.35)] + [box(3, y, 7, y + .06) for y in (.9, 1.5, 2.1, 2.7, 3.3)]).intersection(gate_), -.48, -.4, IRON)
    m.relief(P, arch_ring(2.8, 3.9, 5.0, .9, .35, .05), 0, .1, s)
    ups = []
    for y, h, arch in ((5.9, 2.0, False), (8.7, 2.1, False), (11.4, 1.9, True)):
        for x in (-6.0, -3.45, -1.95, .75, 4.1, 5.9):
            W = P if x > k else F
            if arch:
                q = bay(m, W, 1.05, 0, h, x, y, 2, 0, .3, "lights", WHITE, 0, bar=.05, round_=True)
                m.relief(W, q.buffer(.12, join_style="mitre").difference(q), 0, .06, s)
            else:
                q = square(m, W, x, y, 1.05, h, 2, 3, s, trim=.08, bar=WHITE, sill=False)
            (ups if x > k else holes).append(q)
        if y > 6:
            for a, b in ((-6.7, -5.3), (-4.2, -1.2), (0, 1.5)):
                FR.railing(m, F, a, b, y, .8, 0, .45)
            FR.railing(m, P, 3.2, 6.8, y, .8, 0, .5)
    for x in (-4.75, -.6, 2.2):                                                                                     # teeth of brick
        for i, y in enumerate(np.arange(5.6, 13.2, .42)):
            m.relief(F, box(x - (.32 if i % 2 else .2), y, x + (.32 if i % 2 else .2), y + .40), 0, .05, BRICK)
    m.ledge(F, x0, k, 5.0, .35, 0, .3, s)
    m.ledge(P, k, x1, 5.2, .35, 0, .35, s)
    FR.letters(m, F, "EGLISE ADVENTISTE DU 7 JOUR", -2.5, 4.55, .3, 0, .06, .16, GOLD, wide=.85)
    for W, a, b in ((F, x0, k), (P, k, x1)):
        m.block(W, a, b, 13.9, 14.3, -.4, .8, s)
        for x in np.arange(a + .4, b, .95):
            m.block(W, x - .16, x + .16, 13.4, 13.9, 0, .6, s)
    slab(m, F, box(x0, CP.FOOT, k, 14.0), holes, .4, s, body=1.0)
    slab(m, P, box(k, CP.FOOT, x1, 14.0), [gate_, *ups], .5, s, body=1.4)
    for i in range(5):
        m.block(P, 3.4, 6.8, CP.FOOT, .9 - i * .18, i * .32, (i + 1) * .32, s)
    m.block(F, x0, 2.9, CP.FOOT, .5, 0, .1, s)
    m.block(F, x0, 3.0, CP.FOOT, .3, 1.8, 2.0, s)
    FR.grille(m, F, x0, 3.0, .3, .9, 1.9, gold=False)
    stair_rail(m, P.at([3.35, .9], 0), P.at([3.35, .1], 1.6))
    return whole


# --- The temple of the Antoinists -----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------

def antoinist(m, F, w, walls, ridge, st, finish):
    """1913, a white village church of a small faith from Belgium, on a corner of the Rue Vergniaud."""
    s = WHITE
    F = F.moved(-.1, 0, .3)
    w, y = 4.35, 6.6
    face = Polygon([(-w, CP.FOOT), (w, CP.FOOT), (w, y), (2.1, 8.0), (2.1, 9.6), (0, 10.9), (-2.1, 9.6), (-2.1, 8.0), (-w, y)])
    door = lunette(m, F, 0, 1.9, .3, 2.0, 0, s, .6, BROWN, field=BROWN, deep=.5)
    slits = [box(x - .13, 5.6, x + .13, 5.6 + h) for x, h in ((-.5, 2.2), (0, 2.7), (.5, 2.2))] + [box(e * 3.3 - .12, 4.0, e * 3.3 + .12, 5.7) for e in (-1, 1)] + [box(e * 3.15 + o - .1, 1.3, e * 3.15 + o + .1, 2.5) for e in (-1, 1) for o in (-.22, .22)]
    for q in slits:
        m.relief(F, q, -.3, -.28, DARK, sides=False)
    slab(m, F, face, [door, *slits], .4, s, body=1.3)
    for e in (-1, 1):
        coping(m, F, (e * (w + .3), y - .25), (e * 2.1, 7.95), 0, .7, .3, CONCRETE, high=.28)
        coping(m, F, (e * 2.45, 9.3), (0, 10.85), 0, .7, .3, CONCRETE, high=.28)
        m.block(F, e * 2.2 - .25, e * 2.2 + .25, 9.0, 9.4, -.4, .28, s)
        m.block(F, e * w - .25, e * w + .25, 5.9, 6.4, -.4, .28, s)
        m.block(F, *sorted((e * 1.6, e * w)), CP.FOOT, .5, 0, .1, s)
    m.relief(F, disc(0, 2.3, 1.9, 9).difference(disc(0, 2.3, 1.75, 9)).intersection(box(-9, 2.3, 9, 9)), 0, .1, s)
    for q, y_, h, wide in (("1913", 10.05, .26, .52), ("CULTE", 9.4, .34, .85), ("ANTOINISTE", 8.75, .34, 1.5)):
        m.relief(F, box(-wide, y_ - .08, wide, y_ + h + .08), 0, .03, SMOKE)
        FR.letters(m, F, q, 0, y_, h, .03, .02, .17, WHITE)
    stairs_(m, F, 1.2, .3, .8, 2, STONE)
    # The turret, and the wall on the corner.
    c = F.at([0, 0], -1.4)
    m.lathe(c, [(.95 * 1.414, 9.8), (.95 * 1.414, 10.9), (.7, 11.2)], 4, s, True, math.pi / 4)
    m.lathe(c, [(.72, 11.0), (.72, 12.3), (1.0, 12.4), (1.0, 12.55)], 8, BROWN, True, math.pi / 8)
    for y_ in np.arange(11.2, 12.3, .2):
        m.lathe(c, [(.72, y_ + .12), (.84, y_)], 8, BROWN, True, math.pi / 8)
    m.lathe(c, [(1.05, 12.5), (.75, 13.0), (.06, 17.6), (.03, 18.4)], 8, VERDIGRIS, True, math.pi / 8)
    for e in (-1, 1):
        m.block(F, e * 1.5 - .25, e * 1.5 + .25, CP.FOOT, 2.0, 3.0, 3.5, s)
        m.block(F, *sorted((e * 1.75, e * w)), CP.FOOT, .7, 3.15, 3.35, s)
        FR.grille(m, F, *sorted((e * 1.75, e * w)), .7, 1.2, 3.25, gold=False)
        W = Frame(F.at([e * w, 0], 1.65), F.r * e)
        m.block(W, -1.65, 1.65, CP.FOOT, .7, -.1, .1, s)
        FR.grille(m, W, -1.65, 1.65, .7, 1.2, 0, gold=False)


# --- The sizes ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------

SIZES = {
    "temple_marais": dict(naves=[], low=[(box(-60, -60, -8, 60), 9.6, None), (box(-2.4, -60, 60, -5.0), 7.4, None), (box(8, -60, 60, 60), 12.2, None), (None, 9.6, None)], style=dict(C, low=(1.2, 2.2)), extra=marais, body=box(-60, -30, 15.0, 7.0), aisle_doors=False),
    "pentemont": dict(naves=[(-12.6, 4.8, 0.0, 5.6, 16.3, 19.7, "x", "x")], blocks=[(box(-18.1, -5.0, -12.4, 5.0), 17.6, 22.4)], low=[(box(5.0, -60, 60, 60), 12.0, None), (None, 8.6, None)], style=dict(C, high=(2.0, 3.4), low=(1.4, 2.8)), extra=pentemont, body=box(-60, -30, 17.2, 30), aisle_doors=False),
    "billettes": billettes,
    "american_quay": american_quay,
    "redemption": dict(naves=[(-17.6, 13.9, 4.0, 9.4, 9.3, 13.7, "g", "x")], low=[(None, 6.9, None)], style=dict(C, low=(1.0, 1.8), high=(1.4, 3.0), butt=(.6, .1)), cover=LEAD, extra=redemption, body=box(-60, -30, 13.9, 30), aisle_doors=False),
    "pavee": dict(naves=[], low=[(None, 16.8, None)], style=dict(M, low=(1.0, 2.4)), finish=WHITE, extra=pavee, body=box(-60, -30, 14.0, 30), aisle_doors=False),
    "tournelles": dict(naves=[(-18.0, 26.0, 0.0, 5.6, 17.6, 17.7, "x", "x")], low=[(box(-60, -60, -18, 60), 16.2, None), (None, 15.8, None)], style=dict(R, high=(1.2, 1.4), low=(1.4, 3.0), butt=(.5, .1)), cover=LEAD, extra=tournelles, body=behind(*TOURNELLES, 1.6), aisle_doors=False),
    "nazareth": dict(naves=[(-20.0, 17.5, 0.0, 5.3, 15.9, 18.6, "g", "x")], low=[(box(17.9, -60, 60, 60), 6.6, None), (box(-60, -60, -20, 60), 16.6, None), (None, 12.4, None)], style=dict(R, high=(1.2, 2.4), low=(1.2, 2.4), butt=(.5, .1)), finish=WHITE, cover=LEAD, extra=nazareth, body=behind(*NAZARETH, .9), aisle_doors=False),
    "buffault": dict(naves=[(-14.2, 17.6, 0.0, 4.0, 17.2, 19.6, "g", "x")], low=[(box(-60, -60, -14.2, 60), 14.0, None), (None, 13.6, None)], style=dict(R, high=(1.2, 1.6), low=(1.4, 3.2), butt=(.5, .1)), cover=LEAD, extra=buffault, body=box(-60, -30, 15.7, 30).union(box(-60, -30, 17.4, -4.6)).union(box(-60, 4.6, 17.4, 30)), aisle_doors=False),
    "roquepine": roquepine,
    "annonciation": dict(naves=[(-8.0, 18.0, 0.0, 5.3, 11.9, 16.4, "a", "f")], arms=[(-3.0, 4.8, -9.2, 9.2, 11.5, 16.2, "g", "g")], low=[(box(-60, -60, -8, 60), 8.6, None), (None, 6.6, None)], style=dict(R, low=(1.0, 2.2), high=(1.1, 2.6)), finish=ROCK, cover=SLATE, face=annonciation, body=box(-60, -30, 17.0, 30), aisle_doors=False),
    "temple_etoile": dict(naves=[(-18.0, 18.8, 5.0, 5.2, 12.8, 14.4, "g", "x")], arms=[(-8.5, 6.0, -6.0, 16.0, 12.8, 14.3, "g", "g")], low=[(None, 12.0, None)], style=dict(G, low=(1.6, 5.0), high=(1.8, 5.6)), cover=LEAD, extra=etoile, body=box(-60, -30, 18.8, 30), aisle_doors=False),
    "temple_batignolles": dict(naves=[(-14.8, 15.0, -2.0, 5.8, 10.8, 16.0, "h", "f")], arms=[(-8.0, 5.5, -12.0, 8.0, 10.6, 14.7, "g", "g")], low=[(box(-60, 8.0, 10, 60), 9.0, None), (None, 6.6, None)], style=dict(R, high=(1.5, 4.2), low=(1.2, 2.4)), cover=SLATE, face=temple_batignolles, body=box(-60, -30, 14.0, 30).difference(box(10.2, 3.6, 40, 30)), aisle_doors=False),
    "temple_belleville": dict(naves=[(-10.0, 15.5, -.6, 5.6, 14.9, 18.0, "a", "f")], low=[(box(6.4, 5.2, 60, 60), 11.8, None), (box(6.4, -60, 60, -6.3), 11.6, None), (None, 7.2, None)], style=dict(R, high=(1.2, 3.0), low=(1.2, 2.0), butt=(.6, .3)), cover=SLATE, face=temple_belleville, body=box(-60, -30, 15.4, 30), aisle_doors=False),
    "swedish": dict(naves=[(-12.2, 12.4, 10.1, 5.3, 12.6, 21.0, "g", "f")], low=[(box(-60, 1.0, -.1, 4.9), 11.8, None), (None, 11.8, None)], style=dict(R, high=(1.3, 5.6), low=(1.1, 2.0), butt=(.5, .2)), finish=BRICK, cover=TILE, face=swedish_gable, extra=swedish,
        body=box(-60, -30, 11.4, 30).difference(box(-.4, -7.2, 60, 4.7)), aisle_doors=False),
    "scientist": scientist,
    "adventist": adventist,
    "antoinist": dict(naves=[(1.6, 17.6, -1.1, 2.6, 8.6, 10.4, "g", "f")], arms=[(-1.6, 3.2, -5.4, 5.2, 6.8, 7.9, "g", "g")], low=[(box(1.6, -60, 60, 60), 5.4, 7.2), (box(-60, -60, -4.8, -5.6), 3.2, None), (None, 4.6, None)], style=dict(R, low=(.8, 1.6), high=(1.5, 1.3), butt=(.1, .02)), finish=WHITE, cover=BROWN, face=antoinist, body=box(-60, -30, 16.8, 30), aisle_doors=False),
}

#        the middle (Lambert 93), direction of u (degrees from the east), level of its ground (m above the sea), its ground plans in the survey
PLACES = {
    "temple_marais": (653494.4, 6861660.3, 72.7, 35.6, ("0000000245197917", "0000000245197918")),
    "pentemont": (650246.3, 6862039.4, -122.5, 35.2, ("0000000241935145",)),
    "billettes": (652689.5, 6862188.3, 155.4, 36.9, ("0000000245159801", "0000000245159799", "0000000245159800")),
    "american_quay": (649150.4, 6862676.6, 91.4, 32.1, ("0000000241927838", "0000000241927822")),
    "redemption": (651591.6, 6863948.6, 172.4, 34.0, ("0000000245184001",)),
    "pavee": (653091.3, 6861955.7, 150.9, 35.7, ("0000000245197655",)),
    "tournelles": (653542.9, 6861884.2, -14.8, 35.5, ("0000000245197736",)),
    "nazareth": (653044.5, 6863177.7, 60.3, 34.5, ("0000000245187594",)),
    "buffault": (651780.2, 6864209.9, 157.2, 35.3, ("0000000245190364",)),
    "roquepine": (650113.6, 6863903.1, 97.1, 32.9, ("0000000245200059", "0000000245199895", "0000000245200056", "0000000245200057", "0000000245200058")),
    "annonciation": (647212.7, 6862670.0, 144.7, 63.1, ("0000000245168757", "0000000245168759", "0000000245168758", "0000000245168760")),
    "temple_etoile": (647707.4, 6864332.5, -116.6, 45.2, ("0000000245171178",)),
    "temple_batignolles": (650329.9, 6864977.9, -73.1, 53.8, ("0000000245201648", "0000000245201646")),
    "temple_belleville": (654663.7, 6863802.5, 20.2, 68.8, ("0000000240759128", "0000000240759126", "0000000240759125", "0000000240759127")),
    "swedish": (648888.4, 6864746.8, -54.3, 40.6, ("0000000245166033", "0000000245166032")),
    "scientist": (651398.5, 6859432.9, -113.1, 53.7, ("0000000241912832",)),
    "adventist": (652799.2, 6859565.3, -30.4, 57.4, ("0000000241909468",)),
    "antoinist": (651935.9, 6858791.7, 70.8, 44.4, ("0000000241905089",)),
}


def build(name, homes, survey, part=0):
    CP.FOOT = -2.6
    size = SIZES[name]
    return PA.placed(PLACES[name], size if callable(size) else lambda m, plans: church(m, plans, **size), homes, survey, part)


def walks(name):
    """The low walls between the arches of the cloister, which one walks around: quads in Lambert 93."""
    if name != "billettes":
        return np.zeros((0, 4, 3))
    out = []
    for k, (at, way, half, n, _) in enumerate(SIDE):
        F, p = on(*at, way), 2 * half / n
        spans = [(-half + i * p, -half + (i + 1) * p) for i in range(n) if i not in OPEN[k]] + [(-half + i * p - .22, -half + i * p + .22) for i in range(n + 1)]
        for a, b in spans:
            high = .75 if b - a > .5 else 4.0
            for z in (-.55, .02):
                out.append(F.at([[a, -.5], [b, -.5], [b, high], [a, high]], np.full(4, z)))
            for x in (a, b):
                out.append(F.at([[x, -.5], [x, -.5], [x, high], [x, high]], np.array([-.55, .02, .02, -.55])))
    px, py, angle, ground, _ = PLACES[name]
    c, s = math.cos(math.radians(angle)), math.sin(math.radians(angle))
    return np.array(out) @ np.array([[c, s, 0], [-s, c, 0], [0, 0, 1]]) + [px, py, ground]


USES = (CP, CY, SM, Q, figures, FR)
