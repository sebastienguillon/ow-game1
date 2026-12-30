"""The smaller churches and chapels: parishes of the 19th and 20th century that stand in a row of houses, chapels of convents, colleges and hospitals, the crematorium.

They are lines of sizes, as those of churches_parish.py, whose `church` builds them: read from the laser scan in the church's own axes (u: out of the front, unless it says otherwise).
Every one has a front of its own, drawn below from photographs by eye. F is its board: x = 0 in its middle, y above the street, z towards the viewer.
"""
import math

import numpy as np
import shapely
from shapely.geometry import LineString, Point, Polygon, box

import churches_parish as CP
import church_fronts as Q
import figures
import fronts as FR
import palaces as PA
from churches import SLATE, TILE, between, column, plane, round_top, tent
from churches_parish import CLASSIC, GOTHIC, MODERN, ROCK, ROMAN, church, cross_on, gable_top, leaves, raised
from churches_west import TRAVERTINE
from church_fronts import MIMOSA, bay, bumps, coping, gate, letter_on, lunette, mosaic, niche, pier, quoins, tracery
from fire_stations import GATE_GREEN as GREEN
from hospitals import OCHRE
from monuments import SCARLET, station_clock
from monuments_east import BRICK
from monuments_south import AZURE, CONCRETE
from notre_dame import DARK, GLASS, IRON, LEAD, STONE, UP, WOOD, Frame, disc, pointed, rose, wall
from palaces import VERDIGRIS
from towers import BROWN, SMOKE

LV, GOLD, CLAY = CP.LV, 8, CP.CLAY
G, R, C, M = GOTHIC, ROMAN, CLASSIC, MODERN


# --- Tools ------------------------------------------------------------------------------------------------------------------------------------

def slab(m, F, shape, holes=(), deep=.45, finish=STONE, z=0.0, body=1.0):
    """A front of any outline: its face with its holes, and its edges, `body` metres deep."""
    wall(m, F, z, shape, list(holes), deep, finish)
    m.relief(F, shape, z - body, z, finish, front=False)


def square(m, F, x, y, w, h, n=2, rows=3, finish=STONE, z=0.0, deep=.35, trim=.16, sill=True, glass=GLASS, bar=IRON):
    """A window with straight edges. Returns its hole."""
    q = box(x - w / 2, y, x + w / 2, y + h)
    m.relief(F, q, z - deep, z - deep + .02, glass, sides=False)
    for i in range(1, n):
        m.block(F, x - w / 2 + i * w / n - .03, x - w / 2 + i * w / n + .03, y, y + h, z - deep, z - deep + .07, bar)
    for i in range(1, rows):
        m.block(F, x - w / 2, x + w / 2, y + i * h / rows - .025, y + i * h / rows + .025, z - deep, z - deep + .06, bar)
    if trim:
        m.relief(F, q.buffer(trim, join_style="mitre").difference(q), z - .05, z + .08, finish)
    if sill:
        m.ledge(F, x - w / 2 - trim - .08, x + w / 2 + trim + .08, y - .18, .18, z, .2, finish)
    return q


def loggia(m, F, half, floor, high, deep, doors, finish=STONE, inside=None, leaf=WOOD, arch=True, z=0.0):
    """The room behind the arches of a porch: floor, ceiling, three walls, with doors (x, width, height) in the wall at the back."""
    inside, B = finish if inside is None else inside, F.moved(0, 0, z - deep)
    holes = [lunette(m, B, x, w, floor, h, 0, finish, .22, leaf, deep=.35) if arch else FR_door(m, B, x, w, floor, h, finish, leaf) for x, w, h in doors]
    wall(m, B, 0, box(-half, floor, half, high), holes, .35, inside)
    for e in (-1, 1):
        a, b = sorted((e * half, e * (half + .3)))
        m.block(F, a, b, floor, high, z - deep, z - .3, inside)
    m.block(F, -half, half, high, high + .25, z - deep, z - .3, inside)
    m.block(F, -half, half, floor - 1.2, floor, z - deep, z, finish)


def FR_door(m, F, x, w, y, h, finish=STONE, leaf=WOOD, z=0.0, deep=.35, trim=.2):
    """Two leaves in a straight frame. Returns the hole."""
    q = box(x - w / 2, y, x + w / 2, y + h)
    m.block(F, x - w / 2, x + w / 2, y, y + h, z - deep - .1, z - deep, leaf)
    m.block(F, x - .03, x + .03, y, y + h, z - deep, z - deep + .04, DARK)
    for e in (-1, 1):
        for a, b in ((.06, .32), (.38, .93)):
            m.relief(F, box(x + e * w * .25 - w * .17, y + h * a, x + e * w * .25 + w * .17, y + h * b), z - deep, z - deep + .05, leaf)
    if trim:
        m.relief(F, box(x - w / 2 - trim, y, x + w / 2 + trim, y + h + trim).difference(q), z - .05, z + .1, finish)
    return q


def stairs_(m, F, half, high, out, n=None, finish=STONE, z=0.0):
    """Steps before a door, up to its sill."""
    n = n or max(int(high / .17), 1)
    for i in range(n):
        d = out * (1 - i / n)
        m.block(F, -half - d * .3, half + d * .3, -.6, high * (i + 1) / n, z - .3, z + d, finish)


def on_arch(m, F, text, x, y, r, high, spread=None, z=0.0):
    """Letters around an arch, readable from the middle."""
    a = np.linspace(1, -1, len(text)) * (spread or min(len(text) * high * .40 / r, 1.35)) + math.pi / 2
    for t, ch in zip(a, text):
        if ch != " ":
            d = np.array([math.cos(t), math.sin(t)])
            up = d[0] * F.r + d[1] * UP
            right = d[1] * F.r - d[0] * UP
            W = Frame(F.at([x + r * d[0], y + r * d[1]], z + .02), F.n)
            W.r = right
            letter_on(m, W, up, ch, high)


def arch_ring(w, high, x, y, out, inner=0.0):
    """The stones around an arch, down to its springing."""
    q = round_top(w, high, x, y, 8)
    return q.buffer(out, quad_segs=2).difference(q.buffer(inner, quad_segs=2) if inner else q).intersection(box(x - w * 3, y + high - w / 2, x + w * 3, y + high + w * 3))


def belfry(m, u, v, r, foot, top, openings, finish=STONE, front=None, cap=None, dressed=None, louvre=LEAD, corner=.5, below=None):
    """A small square tower with arches for its bells. openings: (how many, width, height, foot); front: {side: holes that are drawn already}, a side is 0 (+u), 1 (+v), 2 (-u), 3 (-v);
    below: {side: where this side begins}."""
    dressed = finish if dressed is None else dressed
    n, wide, high, y = openings
    for k, d in enumerate(((1, 0), (0, 1), (-1, 0), (0, -1))):
        F = Frame((u + d[0] * r, v + d[1] * r, 0), (*d, 0))
        holes, low = list((front or {}).get(k, ())), (below or {}).get(k, foot)
        for i in range(n):
            x = (i - (n - 1) / 2) * wide * 1.42
            q = round_top(wide, high, x, y, 4)
            holes.append(q)
            m.relief(F, q, -.55, -.52, DARK, sides=False)
            for t in np.arange(y + .3, y + high * .92, .5):
                m.strip(F, x - wide / 2, x + wide / 2, [(-.52, t + .28), (-.14, t)], louvre)
            m.relief(F, arch_ring(wide, high, x, y, .16), 0, .12, dressed)
            for e in (-1, 1):
                column(m, F.at([x + e * wide * .60, y], .02), .10, high - wide / 2, dressed)
        wall(m, F, 0, box(-r, low, r, top), holes, .55, finish)
        m.ledge(F, -r - .05, r + .05, y - .35, .3, 0, .22, dressed)
        m.ledge(F, -r - .1, r + .1, top - .4, .4, 0, .38, dressed)
        for x in np.arange(-r + .3, r - .1, .5):
            m.block(F, x - .1, x + .1, top - .75, top - .4, 0, .26, dressed)
        if corner:
            for e in (-1, 1):
                quoins(m, F, e * r, max(low, 0), top - .8, -e, dressed)


def slate_spire(m, u, v, r, foot, tip, cover=SLATE, flare=.55, lucarnes=True, sides=4):
    """A steep roof on a tower that spreads at its foot, with a small window on each side, and a cross."""
    k = 1 / math.cos(math.pi / sides)
    tall = tip - foot
    m.lathe((u, v, 0), [((r + flare) * k, foot), ((r + flare) * k, foot + .12), (r * .80 * k, foot + tall * .20), (.08, tip)], sides, cover, True, math.pi / sides)
    if lucarnes:
        for d in ((1, 0), (0, 1), (-1, 0), (0, -1)):
            F = Frame((u + d[0] * r * .62, v + d[1] * r * .62, 0), (*d, 0))
            y, w = foot + tall * .24, r * .24
            q = Polygon([(-w, y), (w, y), (w, y + w * 2.6), (0, y + w * 5.2), (-w, y + w * 2.6)])
            m.relief(F, q, -r * .45, .12, cover, back=False)
            m.relief(F, round_top(w * 1.0, w * 2.2, 0, y + w * .3, 3), .12, .14, DARK, sides=False)
    cross_on(m, u, v, tip - .1, 2.0)


# --- Saint-Jean-Baptiste, the Armenians' cathedral in Rue Jean-Goujon -------------------------------------------------------------------------

def armen(m, F, w, walls, ridge, st, finish):
    """A gable with a porch on two columns of dark marble, and a little gallery like a lantern above it."""
    hole = lunette(m, F, 0, 2.2, .5, 3.9, 0, finish, .3, luck=3, deep=.6)
    gallery = box(-.95, 10.3, .95, 12.5)
    m.relief(F, gallery, -.5, -.48, DARK, sides=False)
    slab(m, F, Polygon([(-w, CP.FOOT), (w, CP.FOOT), (w, walls), (0, ridge), (-w, walls)]), [hole, gallery], .5, finish, body=.6)
    for e in (-1, 1):
        coping(m, F, (e * (w + .45), walls - .25), (0, ridge + .1), .0, .5, .5, finish, .10, high=.38)
        coping(m, F, (e * (w + .05), walls - 1.1), (0, ridge - .8), .0, .1, .16, finish, high=.18)
        a, b = np.array([e * (w - .1), walls - .55]), np.array([0.0, ridge - .25])                 # a band of carved triangles under the slope
        for t in np.linspace(.08, .92, 8):
            m.buds(F.at(a + (b - a) * t, .06), (.24, .10, .20), finish)
        m.relief(F, disc(e * 2.75, 10.9, .62, 6).difference(disc(e * 2.75, 10.9, .48, 6)), 0, .14, finish)
        m.buds(F.at([[e * 2.75, 11.0], [e * 2.75, 10.72]], .06), (.24, .14, .26), finish)
        m.lathe(F.at([e * (w + .75), 0], -.9), [(1.15, CP.FOOT), (1.15, 7.0), (1.4, 7.25), (1.4, 7.6)], 8, finish, True, .39)
        m.lathe(F.at([e * (w + .75), 0], -.9), [(1.45, 7.6), (.12, 9.2), (0, 9.4)], 8, VERDIGRIS, True, .39)
        # The porch.
        m.block(F, e * 1.75 - .5, e * 1.75 + .5, CP.FOOT, 1.2, 1.1, 2.1, finish)
        m.lathe(F.at([e * 1.75, 1.2], 1.6), [(.46, 0), (.46, .15), (.36, .3), (.33, .4), (.29, 3.9)], 12, SLATE)
        m.lathe(F.at([e * 1.75, 5.1], 1.6), [(.30, 0), (.36, .1), (.42, .35), (.56, .75), (.56, .9)], 8, finish)
        m.buds(F.at(np.column_stack([e * 1.75 + np.linspace(-.42, .42, 4), np.full(4, 5.5)]), 2.05), (.14, .12, .24), finish)
        a, b = sorted((e * 1.15, e * 2.4))
        m.block(F, a, b, 6.0, 7.0, 0, 2.15, finish)
        m.ledge(F, a, b, 6.75, .3, 2.15, .18, finish)
        m.buds(F.at(np.column_stack([np.linspace(a + .15, b - .15, 5), np.full(5, 6.4)]), 2.18), (.12, .08, .2), finish)
        m.block(F, e * 1.75 - .35, e * 1.75 + .35, CP.FOOT, 6.0, 0, .3, finish)
    porch = Polygon([(-2.4, 7.0), (2.4, 7.0), (2.4, 8.0), (0, 10.0), (-2.4, 8.0)]).difference(disc(0, 7.0, 1.2, 8))
    m.relief(F, porch, 0, 2.05, finish)
    m.relief(F, disc(0, 7.0, 1.55, 8).difference(disc(0, 7.0, 1.3, 8)).intersection(box(-3, 7, 3, 10)), 2.05, 2.16, finish)
    for e in (-1, 1):
        coping(m, F, (e * 2.75, 7.72), (0, 10.0), 2.05, 2.05, .3, finish, high=.32)
    m.buds(F.at(np.array([(math.cos(t) * 1.75, 7.0 + math.sin(t) * 1.75) for t in np.linspace(.25, math.pi - .25, 9)]), 2.08), (.12, .08, .12), finish)
    stairs_(m, F, 1.5, .5, 1.2, 3, finish)
    # The gallery: a round balcony on brackets, five small columns, a roof of stone.
    at = F.at([0, 0], .15)
    m.lathe(at, [(.35, 9.2), (.8, 9.7), (1.35, 10.0), (1.42, 10.25), (1.3, 10.3), (0, 10.3)], 12, finish)
    for a in np.radians(np.linspace(-72, 72, 5)):
        c = at + 1.12 * (math.cos(a) * F.n + math.sin(a) * F.r) + 10.3 * UP
        m.lathe(c, [(.17, 0), (.10, .15), (.10, 1.45), (.19, 1.75), (.19, 1.85)], 6, SLATE)
        m.lathe(c, [(.20, 1.75), (.20, 1.9)], 6, finish)
    m.lathe(at, [(1.36, 12.15), (1.45, 12.5), (1.35, 12.75), (.9, 13.2), (.25, 13.75), (.18, 14.1), (0, 14.2)], 12, finish)
    for e in (-1, 1):                                                                              # the eagles on both sides of it
        m.block(F, e * 1.7 - .35, e * 1.7 + .35, 9.35, 9.75, 0, 1.0, finish)
        m.buds(F.at([[e * 1.7, 10.15], [e * 1.7, 10.65], [e * 2.0, 10.3], [e * 1.4, 10.3]], .6), (.26, .3, .38), finish)


def armen_dome(m):
    """Over the crossing: eight sides with a window each, and the pointed cap that all churches of Armenia have, here of copper."""
    u, v, r = -.8, -1.0, 3.5
    side = 2 * r * math.tan(math.pi / 8)
    for k in range(8):
        a = k * math.pi / 4
        d = np.array([math.cos(a), math.sin(a), 0])
        F = Frame(np.array([u, v, 0]) + d * r, d)
        q = bay(m, F, .9, 0, 3.4, 0, 19.6, 1, 0, .35, "lights", STONE, .2, round_=True)
        wall(m, F, 0, box(-side / 2 - .02, 13.5, side / 2 + .02, 24.6), [q], .35, STONE)
        for e in (-1, 1):
            column(m, F.at([e * side / 2, 18.6], -.02), .16, 4.7, STONE)
        m.ledge(F, -side / 2 - .1, side / 2 + .1, 18.2, .4, 0, .24, STONE)
        m.ledge(F, -side / 2 - .15, side / 2 + .15, 24.0, .6, 0, .45, STONE)
        m.buds(F.at(np.column_stack([np.linspace(-1.1, 1.1, 5), np.full(5, 23.65)]), .06), (.16, .10, .2), STONE)
    k = 1 / math.cos(math.pi / 8)
    m.lathe((u, v, 0), [((r + .55) * k, 24.55), (r * k, 25.0), (.55, 30.6), (.42, 30.8)], 8, VERDIGRIS, True, math.pi / 8)
    m.lathe((u, v, 30.6), [(.42, 0), (.5, .25), (.22, .45), (.52, .95), (.52, 1.25), (.1, 1.7)], 10, GOLD)
    m.lathe((u, v, 32.1), [(.08, 0), (.08, 2.0)], 5, GOLD)
    m.block(Frame((u, v, 0), (1, 0, 0)), -.62, .62, 33.2, 33.42, -.07, .07, GOLD)


# --- Saint-François-de-Sales: the new church in Rue Ampère, among its own houses, and the old one in Rue Brémontier ------------------------------------

def sales_new(m):
    F, s = Frame((22.6, 0, 0), (1, 0, 0)), TRAVERTINE
    holes = [round_top(2.15, 3.7 + 1.075, x, 0, 7) for x in (-2.45, 0, 2.45)]
    loggia(m, F, 3.9, 0, 5.6, 2.6, [(-2.45, 1.5, 2.8), (0, 1.7, 3.0), (2.45, 1.5, 2.8)], s, leaf=GREEN)
    for x in (-3.68, -1.22, 1.22, 3.68):
        m.lathe(F.at([x, 0], -.15), [(.42, -.5), (.42, .5), (.30, .7), (.28, 2.9), (.34, 3.0), (.46, 3.45), (.46, 3.7)], 10, STONE)
    for x in (-2.45, 0, 2.45):
        m.relief(F, arch_ring(2.15, 4.775, x, 0, .55, .28), 0, .12, STONE)
        m.relief(F, arch_ring(2.15, 4.775, x, 0, .28), 0, .2, STONE)
        for i in range(3):                                                                         # three small openings under each window
            q = square(m, F, x + (i - 1) * .52, 8.3, .3, 1.3, 1, 1, STONE, trim=0, sill=False)
            holes.append(q)
            column(m, F.at([x + (i - 1) * .52 + .26, 8.3], .02), .08, 1.3, STONE)
        m.ledge(F, x - .95, x + .95, 9.7, .3, 0, .25, STONE)
        m.ledge(F, x - .95, x + .95, 8.0, .25, 0, .22, STONE)
        high = 6.6 if x == 0 else 5.0
        holes.append(bay(m, F, 1.45, 0, high, x, 10.6, 2, 0, .5, "lights", STONE, .22, round_=True))
    for x in (-1.22, 1.22):
        m.relief(F, disc(x, 6.8, .42, 5).difference(disc(x, 6.8, .28, 5)), 0, .12, STONE)
        m.block(F, x - .22, x + .22, 6.74, 6.86, 0, .08, STONE)
        m.block(F, x - .06, x + .06, 6.55, 7.05, 0, .08, STONE)
    # Its own houses on both sides, under the same cornice.
    for e in (-1, 1):
        holes.append(bay(m, F, 1.2, 0, 3.2, e * 7.2, 3.6, 2, 0, .4, "lights", STONE, .3, round_=True))
        m.relief(F, box(e * 7.2 - .9, 1.9, e * 7.2 + .9, 2.7), 0, .10, STONE)
        m.ledge(F, *sorted((e * 5.4, e * 14.7)), 8.05, .3, 0, .3, STONE)
        m.ledge(F, *sorted((e * 5.6, e * 14.7)), 19.6, .45, 0, .5, STONE)
        for x in np.arange(6.0, 14.6, .55):
            m.block(F, e * x - .12, e * x + .12, 19.2, 19.6, 0, .34, STONE)
        holes += [square(m, F, e * x, 8.7, .75, 1.5, 1, 1, STONE, trim=.1) for x in (7.2, 8.4, 11.2, 12.4)]
        holes += [square(m, F, e * x, y, 1.1, 1.75, 2, 2, STONE, trim=.12, bar=IRON) for x in (7.8, 11.8) for y in (11.4, 14.2, 17.0)]
        holes += [FR_door(m, F, e * 11.6, 1.5, 0, 3.0, STONE, GREEN), square(m, F, e * 11.6, 4.4, 1.2, 1.9, 2, 2, STONE)]
        coping(m, F, (e * 5.4, 17.6), (e * 1.5, 21.9), 0, 1.0, .35, STONE, high=.4)
        bumps(m, F, (e * 5.1, 17.5), (e * 1.5, 21.4), .62, .24, STONE)
        m.block(F, *sorted((e * 5.0, e * 5.4)), 9.0, 17.4, 0, .16, s)
    m.block(F, -1.6, 1.6, 21.9, 22.3, -1.0, .35, STONE)
    bumps(m, F, (-1.5, 21.7), (1.5, 21.7), .62, .24, STONE)
    m.block(F, -.75, .75, 22.3, 23.0, -.6, .2, STONE)
    m.relief(F, shapely.union_all([box(-.22, 23.0, .22, 25.0), box(-.8, 23.7, .8, 24.2)]), -.4, 0, STONE, back=True)
    shape = Polygon([(-14.9, CP.FOOT), (14.7, CP.FOOT), (14.7, 20.0), (5.4, 20.0), (5.4, 17.6), (1.5, 21.9), (-1.5, 21.9), (-5.4, 17.6), (-5.4, 20.0), (-14.9, 20.0)])
    slab(m, F, shape, holes, .4, s, body=1.4)
    m.block(F, -.5, .5, -.6, -.02, 0, .9, STONE)
    for e in (-1, 1):                                                                              # the roofs of the houses, with their chimneys
        a, b = sorted((e * 5.5, e * 14.8))
        m.strip(F, a, b, [(.1, 20.05), (-1.4, 22.0), (-5.6, 22.0)], LEAD)
        m.block(F, *sorted((e * 14.2, e * 14.8)), 20.0, 23.4, -4.2, -2.2, BRICK)


def sales_old(m):
    """A wall with the slopes of the aisles and of the nave in it, and a tower in its middle that stands half a step before it."""
    F, s = Frame((22.7, 0, 0), (1, 0, 0)), STONE
    holes = [box(-2.62, CP.FOOT, 2.62, 15.0)]
    for e in (-1, 1):
        holes += [bay(m, F, 1.5, 0, 4.6, e * 7.9, 1.7, 2, 0, .45, "lights", s, .3, round_=True), bay(m, F, .5, 0, 3.0, e * 4.1, 9.0, 1, 0, .4, "lights", s, .1, round_=True),
                  bay(m, F, .45, 0, 2.6, e * 3.9, 3.8, 1, 0, .4, "lights", s, .1, round_=True)]
        coping(m, F, (e * 11.2, 7.3), (e * 5.3, 10.4), 0, .7, .22, s, high=.36)
        coping(m, F, (e * 5.5, 13.2), (e * 2.6, 15.3), 0, .7, .22, s, high=.36)
        m.block(F, *sorted((e * 10.4, e * 11.1)), CP.FOOT, 7.0, 0, .3, s)
        m.block(F, *sorted((e * 4.9, e * 5.5)), CP.FOOT, 13.0, 0, .3, s)
        m.ledge(F, *sorted((e * 2.8, e * 11.1)), 1.1, .3, 0, .16, s)
        m.relief(F, arch_ring(1.5, 4.6, e * 7.9, 1.7, .75, .55), 0, .12, s)
    shape = Polygon([(-11.1, CP.FOOT), (11.1, CP.FOOT), (11.1, 7.3), (5.5, 10.3), (5.5, 13.2), (2.6, 15.3), (-2.6, 15.3), (-5.5, 13.2), (-5.5, 10.3), (-11.1, 7.3)])
    slab(m, F, shape, holes, .45, s, body=1.3)
    T = F.moved(0, 0, .45)
    door = lunette(m, T, 0, 2.2, .35, 3.6, 0, s, .5, CLAY, deep=.6, columns_=True, field=s)
    small_gable_over(m, T, 0, 5.2, 2.25, 2.4, s)
    niche(m, T, 0, 8.2, 0, 2.0, 0, s, "bishop", roof=False)
    window = bay(m, T, 1.3, 0, 4.2, 0, 10.7, 2, 0, .45, "lights", s, .25, round_=True)
    for e in (-1, 1):
        column(m, T.at([e * .95, 10.7], .1), .12, 3.4, s)
    station_clock(m, 0, 16.1, .1, .72, T)
    stairs_(m, T, 1.2, .35, .7, 2, s)
    belfry(m, 20.45, 0, 2.7, CP.FOOT, 20.6, (3, .85, 2.3, 17.6), s, {0: [door, window]}, below={1: 7.0, 3: 7.0, 2: 13.0})
    slate_spire(m, 20.45, 0, 2.7, 20.6, 27.6)


def small_gable_over(m, F, x, y, half, high, finish=STONE):
    """The pointed hood over a door, on two brackets, with a medal in it."""
    m.relief(F, Polygon([(x - half, y), (x + half, y), (x + half, y + .3), (x, y + high), (x - half, y + .3)]).difference(round_top(half * 1.35, 1.1, x, y - 1.0, 6)), -.1, .32, finish)
    for e in (-1, 1):
        coping(m, F, (x + e * (half + .25), y + .1), (x, y + high), 0, .1, .55, finish, high=.26)
        m.block(F, x + e * (half - .15) - .2, x + e * (half - .15) + .2, y - .5, y + .1, 0, .45, finish)
    m.relief(F, disc(x, y + high * .5, .3, 5).difference(disc(x, y + high * .5, .2, 5)), .32, .4, finish)


# --- Saint-Charles-de-Monceau ----------------------------------------------------------------------------------------------------------------------

def monceau(m):
    """A front of 1896 like one in Rome or Lucca: three deep arches, three windows, and a gable between two little gables."""
    F, s = Frame((23.9, 2.7, 0), (1, 0, 0)), STONE
    holes = [round_top(3.1, 4.9 + 1.55, x, 0, 8) for x in (-3.75, 0, 3.75)]
    loggia(m, F, 5.4, .9, 7.2, 2.9, [(-3.6, 1.7, 3.0), (0, 2.0, 3.4), (3.6, 1.7, 3.0)], s, leaf=BROWN)
    stairs_(m, F.moved(0, 0, -1.2), 5.2, .9, 1.3, 5, s)
    for x in (-3.75, 0, 3.75):
        m.relief(F, arch_ring(3.1, 6.45, x, 0, .5, .2), 0, .16, s)
        m.relief(F, arch_ring(3.1, 6.45, x, 0, .2), 0, .1, s)
        t = np.linspace(.15, math.pi - .15, 13)
        m.buds(F.at(np.column_stack([x + 2.06 * np.cos(t), 4.9 + 2.06 * np.sin(t)]), .12), (.10, .08, .10), s)
        q = bay(m, F, 1.75, 0, 3.7, x, 9.4, 2, 0, .5, "lights", s, .2, round_=True)
        holes.append(q)
        m.relief(F, arch_ring(1.75, 3.7, x, 9.4, .75, .5), 0, .18, s)
        for e in (-1, 1):
            column(m, F.at([x + e * 1.2, 9.4], .15), .14, 2.8, s)
        m.ledge(F, x - 1.5, x + 1.5, 9.0, .3, 0, .22, s)
    for x in (-5.62, -1.875, 1.875, 5.62):                                                          # square piers with carved heads
        m.block(F, x - .42, x + .42, -.6, 1.1, -.3, .28, s)
        m.block(F, x - .33, x + .33, 1.1, 4.2, -.3, .16, s)
        m.block(F, x - .5, x + .5, 4.6, 4.95, -.3, .34, s)
        m.buds(F.at(np.column_stack([x + np.linspace(-.36, .36, 4), np.full(4, 4.38)]), .2), (.13, .12, .22), s)
    for e in (-1, 1):
        gate_ = [(box(e * 1.875 - 1.4, .9, e * 1.875 + 1.4, 2.3))]
        for g in gate_:
            for x in np.arange(g.bounds[0] + .1, g.bounds[2], .22):
                m.block(F, x - .02, x + .02, -.4, 1.5, -.5, -.46, IRON)
        holes += [square(m, F, e * 6.55, y, .5, h, 1, 3, s, trim=.1) for y, h in ((3.0, 1.7), (9.8, 2.3))]
        m.block(F, e * 5.9 - .12, e * 5.9 + .12, 8.6, 14.0, 0, .14, s)
        # The little gables at the corners.
        q = bay(m, F, .7, 0, 2.2, e * 6.4, 15.8, 1, 0, .4, "lights", s, .14, round_=True)
        holes.append(q)
        for k in (-1, 1):
            column(m, F.at([e * 6.4 + k * .55, 15.8], .1), .10, 1.8, s)
            coping(m, F, (e * 6.4 + k * 1.25, 18.9), (e * 6.4, 20.4), 0, 1.6, .22, s, high=.24)
        m.ledge(F, e * 6.4 - 1.15, e * 6.4 + 1.15, 18.7, .3, 0, .26, s)
        m.relief(F, disc(e * 6.4, 19.5, .22, 3), 0, .05, DARK, sides=False)
        cross_of_stone(m, F, e * 6.4, 20.5, 1.1, -.7)
        coping(m, F, (e * 5.3, 18.0), (0, 22.3), 0, .8, .28, s, high=.36)
        holes.append(bay(m, F, 1.0, 0, 2.3, e * 1.0, 16.0, 2, 0, .4, "lights", s, .16, round_=True))
        m.relief(F, arch_ring(1.0, 2.3, e * 1.0, 16.0, .5, .3), 0, .14, s)
        q = disc(e * 3.2, 17.1, .4, 5)
        m.relief(F, q.difference(disc(e * 3.2, 17.1, .26, 5)), 0, .12, s)
        m.buds(F.at([e * 3.2, 17.1], .02), (.18, .08, .18), s)
    m.relief(F, disc(0, 19.7, .5, 5).difference(disc(0, 19.7, .32, 5)), 0, .12, s)
    m.buds(F.at([0, 19.7], .02), (.22, .08, .22), s)
    m.ledge(F, -5.9, 5.9, 7.7, .45, 0, .42, s)
    m.buds(F.at(np.column_stack([np.linspace(-5.7, 5.7, 40), np.full(40, 7.5)]), .1), (.11, .10, .12), s)
    m.ledge(F, -7.55, 7.55, 14.6, .5, 0, .40, s)
    bumps(m, F, (-7.4, 14.6), (7.4, 14.6), .62, .24, s)
    cross_of_stone(m, F, 0, 22.7, 2.0, -.4)
    shape = Polygon([(-7.55, CP.FOOT), (7.55, CP.FOOT), (7.55, 18.9), (6.4, 20.3), (5.25, 18.9), (5.25, 18.0), (0, 22.3), (-5.25, 18.0), (-5.25, 18.9), (-6.4, 20.3), (-7.55, 18.9)])
    slab(m, F, shape, holes, .5, s, body=1.6)


def cross_of_stone(m, F, x, y, high, z=0.0, finish=STONE):
    """A cross with wide ends on a gable."""
    t = high * .11
    m.relief(F, shapely.union_all([box(x - t, y - .3, x + t, y + high), box(x - high * .36, y + high * .5, x + high * .36, y + high * .5 + 2 * t), *[box(p - t * 1.5, q - t * 1.5, p + t * 1.5, q + t * 1.5)
        for p, q in ((x - high * .36, y + high * .5 + t), (x + high * .36, y + high * .5 + t), (x, y + high))]]), z - .28, z, finish, back=True)


# --- The old church of Saint-Honoré-d'Eylau, on Place Victor-Hugo -----------------------------------------------------------------------------------------

def eylau(m, F, w, walls, ridge, st, finish):
    s = finish
    door = gate(m, F, 0, 5.0, 3.0, 5.4, 4, 0, 0, .2, 3.1, None, "carved", round_=True, step=.34, finish=s, leaf=BROWN)
    q = disc(0, 10.4, 1.55, 8)
    m.relief(F, q, -.5, -.48, GLASS, sides=False)
    m.relief(F, q.difference(shapely.union_all([box(-1.6, 10.52, -.12, 12), box(.12, 10.52, 1.6, 12), box(-1.6, 8.8, -.12, 10.28), box(.12, 8.8, 1.6, 10.28)])), -.48, -.3, s)
    m.relief(F, disc(0, 10.4, 1.95, 8).difference(q), 0, .16, s)
    m.relief(F, disc(0, 10.4, 2.4, 8).difference(disc(0, 10.4, 2.15, 8)), 0, .12, s)
    slab(m, F, Polygon([(-w, CP.FOOT), (w, CP.FOOT), (w, walls), (0, ridge + .1), (-w, walls)]), [door, q], .5, s, body=.6)
    for e in (-1, 1):
        coping(m, F, (e * (w + .35), walls - .3), (0, ridge + .25), 0, .6, .5, s, high=.4)
        m.block(F, *sorted((e * (w - 1.0), e * w)), CP.FOOT, walls - .8, 0, .26, s)
        m.ledge(F, *sorted((e * (w - 1.9), e * (w + .15))), walls - .75, .55, 0, .5, s)
        for x in np.arange(w - 1.7, w, .4):
            m.block(F, e * x - .1, e * x + .1, walls - 1.05, walls - .75, 0, .3, s)
        m.block(F, *sorted((e * 3.0, e * 3.3)), .8, 6.9, 0, .2, s)
    m.block(F, -3.3, 3.3, 6.6, 7.7, 0, .22, s)
    m.buds(F.at(np.column_stack([np.linspace(-2.9, 2.9, 13), np.full(13, 7.15)]), .22), (.15, .08, .26), s)
    m.ledge(F, -3.6, 3.6, 7.7, .45, 0, .5, s)
    m.ledge(F, -w, w, .7, .3, 0, .14, s)
    m.block(F, -.75, .75, 13.0, 14.5, 0, .2, s)
    station_clock(m, 0, 13.75, .24, .58, F)
    bell_gable(m, F, 0, 15.2, 1.65, 4.6, s)
    stairs_(m, F, 1.7, .2, .5, 1, s)


def bell_gable(m, F, x, y, half, high, finish=STONE, z=-.1, bell=BROWN):
    """A wall with an arch on the tip of a gable, in which the bell hangs, open to both sides."""
    q = round_top(half * 1.05, high * .66, x, y + high * .14, 6)
    m.relief(F, Polygon([(x - half, y - 1.5), (x + half, y - 1.5), (x + half, y + high * .86), (x, y + high * 1.05), (x - half, y + high * .86)]).difference(q), z - .8, z, finish, back=True)
    for e in (-1, 1):
        coping(m, F, (x + e * (half + .3), y + high * .84), (x, y + high * 1.06), z, .95, .15, finish, high=.24)
        m.block(F, x + e * (half - .28) - .3, x + e * (half - .28) + .3, y - .4, y + high * .10, z, z + .22, finish)
    m.relief(F, arch_ring(half * 1.05, high * .66, x, y + high * .14, .22), z, z + .12, finish)
    m.block(F, x - half * .55, x + half * .55, y + high * .62, y + high * .66, z - .5, z - .3, BROWN)
    r = half * .40
    m.lathe(F.at([x, y + high * .30], z - .4), [(r, 0), (r * .92, r * .2), (r * .62, r * .9), (r * .55, r * 1.4), (r * .2, r * 1.65), (0, r * 1.7)], 12, bell)
    cross_of_stone(m, F, x, y + high * 1.08, half * .8, z - .25, finish)


# --- Saint-Martin-des-Champs in Rue Albert-Thomas ---------------------------------------------------------------------------------------------------------

def thomas(m):
    F, s = Frame((22.6, 1.0, 0), (1, 0, 0)), LV.PAINT
    dressed = TRAVERTINE
    door = gate(m, F, 0, 4.6, 3.6, 6.0, 4, 0, 0, .55, 3.7, None, "carved", round_=True, step=.26, finish=dressed, leaf=SCARLET)
    m.relief(F, arch_ring(4.6, 6.0, 0, .55, .12), 0, .1, dressed)
    m.relief(F, arch_ring(4.6, 6.0, 0, .55, 1.0, .88), 0, .16, dressed)
    on_arch(m, F, "DOM SVB INVOC B MARTINI TVRON EPISC", 0, 4.25, 2.72, .34, 1.3)
    eye = disc(0, 9.7, 1.25, 7)
    m.relief(F, eye, -.4, -.38, GLASS, sides=False)
    m.relief(F, eye.difference(shapely.union_all([box(-2, 9.8, -.1, 12), box(.1, 9.8, 2, 12), box(-2, 8, -.1, 9.6), box(.1, 8, 2, 9.6)])), -.38, -.22, dressed)
    m.relief(F, disc(0, 9.7, 1.62, 7).difference(eye), 0, .16, dressed)
    holes = [door, eye]
    for e in (-1, 1):
        holes.append(bay(m, F, .8, 0, 2.4, e * 3.35, 2.6, 1, 0, .35, "lights", dressed, .16, round_=True))
        q = shapely.union_all([disc(e * 3.6 + a, 6.9 + b, .26, 4) for a, b in ((.22, 0), (-.22, 0), (0, .22), (0, -.22))])
        m.relief(F, q.buffer(.10).difference(q), 0, .1, dressed)
        m.buds(F.at([e * 3.6, 6.9], .02), (.18, .06, .18), dressed)
    for x, h in ((-1.35, 3.4), (0, 4.0), (1.35, 3.4)):
        holes.append(bay(m, F, .8, 0, h, x, 13.4, 1, 0, .4, "lights", dressed, .16, round_=True))
    # The sides, lower, each with a door of its own, three small arches and a row of brackets under its edge.
    for x0, x1, x in ((-11.2, -5.0, -7.9), (5.0, 9.2, 7.3)):
        holes.append(lunette(m, F, x, 1.7, .2, 2.9, 0, dressed, .5, CLAY if x < 0 else BROWN, deep=.5))
        holes += [bay(m, F, .42, 0, 1.2, x + d, 6.6, 1, 0, .3, "lights", dressed, .08, round_=True) for d in (-.75, 0, .75)]
        m.ledge(F, x - 1.2, x + 1.2, 6.3, .2, 0, .16, dressed)
        q = shapely.union_all([disc(x + a, 9.7 + b, .22, 4) for a, b in ((.2, 0), (-.2, 0), (0, .2), (0, -.2))])
        m.relief(F, q, .01, .03, DARK, sides=False)
        m.relief(F, q.buffer(.10).difference(q), 0, .1, dressed)
        bumps(m, F, (x0 + .1, 12.2), (x1 - .1, 12.2), .6, .22, dressed, .5)
        m.ledge(F, x0, x1, 12.0, .35, 0, .3, dressed)
    for e in (-1, 1):
        m.strip(F, e * 5.0 - .5, e * 5.0 + .5, [(.7, 4.2), (.2, 5.0)], dressed)
        m.block(F, e * 5.0 - .5, e * 5.0 + .5, CP.FOOT, 4.2, 0, .7, s)
        m.block(F, e * 4.75 - .3, e * 4.75 + .3, 4.2, 18.0, 0, .2, s)
        coping(m, F, (e * 5.2, 18.6), (0, 20.7), 0, .6, .3, dressed, high=.3)
        bumps(m, F, (e * 4.4, 18.55), (0, 20.35), .6, .22, dressed, .5)
    m.ledge(F, -5.0, 5.0, 12.5, .3, 0, .2, dressed)
    m.ledge(F, -11.2, 9.2, .5, .25, 0, .12, dressed)
    shape = Polygon([(-11.2, CP.FOOT), (9.2, CP.FOOT), (9.2, 12.3), (5.0, 12.3), (5.0, 18.6), (0, 20.7), (-5.0, 18.6), (-5.0, 12.3), (-11.2, 12.3)])
    slab(m, F, shape, holes, .4, s, body=1.9)
    stairs_(m, F, 1.6, .55, .9, 3, STONE)
    # The belfry: a cage of slate over the roof, wider at its eaves.
    u, v, k = 19.0, 1.0, math.sqrt(2)
    m.lathe((u, v, 0), [(3.4 * k, 19.6), (2.3 * k, 21.0), (0, 21.0)], 4, SLATE, True, math.pi / 4)
    for d in ((1, 0), (0, 1), (-1, 0), (0, -1)):
        W = Frame((u + d[0] * 2.2, v + d[1] * 2.2, 0), (*d, 0))
        m.relief(W, box(-2.2, 20.9, 2.2, 25.2), -.5, -.45, DARK, sides=False)
        for y in np.arange(21.3, 25.0, .62):
            m.strip(W, -2.1, 2.1, [(-.45, y + .45), (.12, y)], SLATE)
        for e in (-1, 1):
            m.block(W, e * 2.05 - .18, e * 2.05 + .18, 20.8, 25.3, -.3, .05, SLATE)
    m.lathe((u, v, 0), [(2.1 * k, 25.0), (2.95 * k, 25.1), (2.95 * k, 25.25), (1.5 * k, 26.5), (.06, 32.6)], 4, SLATE, True, math.pi / 4)
    cross_on(m, u, v, 32.4, 2.6)


# --- Saint-Joseph-Artisan ----------------------------------------------------------------------------------------------------------------------------------

def artisan(m, F, w, walls, ridge, st, finish):
    s = STONE
    door = gate(m, F, 0, 4.4, 3.9, 6.9, 3, 1, 0, .2, 3.7, None, "carved", finish=s, leaf=BROWN, ground=AZURE, robes=(GOLD, s, CLAY), step=.32)
    big = bay(m, F, 4.0, 4.0, 7.4, 0, 9.4, 2, 0, .6, "ringed", s, .3)
    eye = disc(0, 19.3, .55, 5)
    m.relief(F, eye, -.3, -.28, DARK, sides=False)
    m.relief(F, disc(0, 19.3, .8, 5).difference(eye), 0, .14, s)
    slab(m, F, Polygon([(-w, CP.FOOT), (w, CP.FOOT), (w, walls), (0, ridge), (-w, walls)]), [door, big, eye], .6, s, body=.6)
    for e in (-1, 1):
        x = e * (w - .2)
        pier(m, F, x, .62, CP.FOOT, 13.4, 1.0, s, stages=3)
        m.lathe(F.at([x, 0], .15), [(.3, 11.4), (.95, 12.8), (.95, 17.6), (1.15, 17.9), (1.15, 18.2), (.9, 18.3), (.9, 20.0), (1.1, 20.1), (1.05, 20.3), (.05, 24.2)], 8, s, True, .39)
        for a in np.arange(8) * math.pi / 4:
            d = math.cos(a) * F.n + math.sin(a) * F.r
            m.relief(Frame(F.at([x, 0], .15) + d * .84, d), pointed(.36, .9, 1.2, 0, 18.5, 3), 0, .03, DARK, sides=False)
        coping(m, F, (e * (w + .2), walls - .1), (0, ridge + .1), 0, .6, .3, s, .9, high=.3)
        niche(m, F, e * 3.35, 10.2, 0, 1.9, 4 + e, s)
        pier(m, F, e * 2.85, .3, CP.FOOT, 7.6, .5, s, tip=1.6)
        for y in (3.4, 6.0):
            m.relief(F, pointed(.34, 1.2, 1.5, e * 3.8, y, 3), 0, .04, DARK, sides=False)
            m.relief(F, pointed(.6, 1.4, 1.85, e * 3.8, y - .1, 3).difference(pointed(.34, 1.2, 1.5, e * 3.8, y, 3)), 0, .12, s)
    tracery(m, F, -w + .7, w - .7, 8.2, .9, .55, s, kind="rings")
    m.ledge(F, -w + .5, w - .5, 7.75, .45, 0, .6, s)
    m.ledge(F, -w + .8, w - .8, 17.5, .3, 0, .2, s)
    niche(m, F, 0, 7.3, .5, 1.5, 2, s, "saint", roof=False)
    cross_of_stone(m, F, 0, ridge + .4, 1.9, -.1)


# --- Saint-Dominique ----------------------------------------------------------------------------------------------------------------------------------

def dominique(m, plans):
    """Built in 1913 to 1921 of concrete, with pale brick before it: a dome on four barrel vaults, that show as round gables on the streets."""
    whole = shapely.union_all(list(plans.values())).buffer(.4, join_style="mitre").buffer(-.35, join_style="mitre")
    s, d, u0, v0, half = TRAVERTINE, STONE, 2.0, 2.0, 6.0
    foot, side, crown = CP.FOOT, 15.4, 19.4
    vault = lambda t: side + (crown - side) * np.sqrt(np.maximum(1 - (t / half) ** 2, 0))
    ends = [((1, 0), 15.5 - u0), ((-1, 0), 8.6 + u0), ((0, 1), 14.2 - v0), ((0, -1), 15.0 + v0)]
    cross = shapely.union_all([box(-8.6, v0 - half, 15.5, v0 + half), box(u0 - half, -15.0, u0 + half, 14.2)])

    around = whole.difference(cross).buffer(-.4, join_style="mitre").buffer(.4, join_style="mitre")

    def blank(a, b, under, top, n):
        CP.flank(m, *between(a, b), under, top, 10.6, dict(R, low=(1.5, 3.4), high=(1.3, 2.4), butt=(.5, .12)), (1.5, 3.4) if under is None else (1.3, 2.4), s)

    CP.shell(m, [(cross, side, None, lambda a, b, under, top, n: None if any(abs((a + b)[:2] @ np.array(e) / 2 - (np.array([u0, v0]) @ np.array(e) + l)) < .4 and abs(n[:2] @ np.array(e)) > .9 for e, l in ends) else blank(a, b, under, top, n)),
        (around, 10.4, None, blank)], .12)
    LV.flat(m, around, 10.4)
    t = np.sin(np.linspace(-math.pi / 2, math.pi / 2, 15)) * half
    for e, l in ends:
        n_, r_ = np.array([*e, 0.0]), np.array([-e[1], e[0], 0.0])
        o = np.array([u0, v0, 0.0])
        for a, b in zip(t[:-1], t[1:]):
            p = [o + r_ * a + UP * vault(a), o + r_ * b + UP * vault(b)]
            k = (a + b) / 2 / half
            nn = r_ * k * .8 + UP * max(1 - abs(k) * .6, .2)
            nn /= np.linalg.norm(nn)
            m.quads([[p[0], p[1], p[1] + n_ * l, p[0] + n_ * l]], [nn], LEAD)
        F = Frame(o + n_ * l, n_)
        end = Polygon([(-half, foot), (half, foot), *zip(t[::-1], vault(t[::-1]) + .9)])
        holes = []
        for i in range(5):
            x = (i - 2) * 1.75
            holes.append(bay(m, F, 1.15, 0, 3.0 - .35 * abs(i - 2), x, 12.6, 1, 0, .45, "lights", d, .14, round_=True))
        for i in range(6):
            column(m, F.at([(i - 2.5) * 1.75, 12.6], .05), .2, 2.1, d)
        m.ledge(F, -5.0, 5.0, 12.1, .45, 0, .5, d)
        for x in (-3.6, -1.2, 1.2, 3.6):
            m.block(F, x - .4, x + .4, 11.6, 12.1, 0, .4, d)
        if e in ((1, 0), (0, -1)):                                                                  # the two gables on the streets, each with its great round door
            q = lunette(m, F, 0, 3.4, .9, 3.8, 0, d, .1, SCARLET, None, 1.4)
            holes.append(q)
            m.relief(F, arch_ring(3.4, 5.75, 0, .9, 1.9), 0, .22, d)
            for a in np.linspace(.12, math.pi - .12, 13):
                c = np.array([3.05 * math.cos(a), 4.95 + 3.05 * math.sin(a)])
                m.relief(F, Point(c).buffer(.24, quad_segs=1), .22, .34, d)
            for x in (-1, 1):
                m.block(F, *sorted((x * 1.7, x * 3.6)), foot, 4.95, 0, .22, d)
                m.ledge(F, *sorted((x * 1.8, x * 5.9)), 4.4, .5, 0, .2, d)
                for z in np.arange(3.9, 5.9, .75):
                    m.relief(F, Point(x * z, 4.65).buffer(.2, quad_segs=1), .2, .3, d)
            B = F.moved(0, 0, -1.25)
            m.buds(B.at([[0, 6.55], [0, 5.65], [-.75, 5.5], [.75, 5.5], [-.95, 6.0], [.95, 6.0]], .05), (.42, .22, .5), d)
            m.lathe(B.at([0, 6.2], .1), [(.0, 0), (.30, .1), (.34, .4), (.22, .75), (0, .85)], 8, d)
            for x in np.linspace(-1.4, 1.4, 7):
                for y in np.linspace(1.3, 4.3, 6):
                    m.buds(B.at([x, y], .12), (.05, .05, .05), DARK)
            stairs_(m, F, 2.6, .9, 1.6, 5, d)
        wall(m, F, 0, end, holes, .45, s)
        m.relief(F, end if len(holes) < 6 else end.difference(holes[-1]), -.9, 0, s, front=False, back=True)
        rim = LineString(np.column_stack([t, vault(t) + .9]))
        m.relief(F, rim.buffer(.34, cap_style="flat").buffer(0), -1.0, .25, d, back=True)
        for x in (-half, half):
            m.block(F, x - .45, x + .45, side - .2, side + 1.9, -1.0, .3, d)
        m.block(F, -.6, .6, crown + .5, crown + 1.7, -1.0, .35, d)
    CP.dome(m, u0, v0, 6.3, 17.0, 22.6, 28.0, 28.4, LEAD, s, 16, True, 32, .06)
    cross_on(m, u0, v0, 28.2, 3.4)
    m.lathe((u0, v0, 28.0), [(.5, 0), (.5, .5), (.2, .8), (0, 1.0)], 8, LEAD)
    # The corner between the two streets: a squat tower with a porch under a wide roof, and a round turret beside it.
    c = box(9.6, -14.9, 15.5, -8.9)
    TW_floor(m, c, 10.4, 14.4, s)
    x, y = 12.55, -11.9
    for k_ in ((1, 0), (0, -1), (-1, 0), (0, 1)):
        W = Frame((x + k_[0] * 2.95, y + k_[1] * 3.0, 0), (*k_, 0))
        m.relief(W, disc(0, 12.6, 1.0, 6).difference(disc(0, 12.6, .72, 6)), 0, .14, d)
        m.relief(W, disc(0, 12.6, .72, 6), 0, .04, GLASS, sides=False)
        m.ledge(W, -3.0, 3.0, 10.3, .4, 0, .3, d)
    m.lathe((x, y, 0), [(3.9 * math.sqrt(2), 14.3), (3.9 * math.sqrt(2), 14.5), (.1, 16.2)], 4, LEAD, True, math.pi / 4)
    m.lathe((8.9, -9.6, 0), [(1.25, 10.4), (1.25, 18.0), (1.5, 18.2), (1.5, 18.6), (1.1, 18.7), (1.0, 20.0), (.3, 21.2), (0, 21.3)], 8, s, True, .39)
    return whole


from church_fronts import TW_floor  # noqa: E402


# --- Sainte-Geneviève-des-Grandes-Carrières ----------------------------------------------------------------------------------------------------------

def genevieve(m, F, w, walls, ridge, st, finish):
    white = TRAVERTINE
    door = round_top(2.0, 4.9, 0, .3, 7)
    m.block(F, -1.0, 1.0, .3, 3.4, -.5, -.42, GREEN)
    m.block(F, -1.0, 1.0, 3.4, 3.6, -.5, -.2, white)
    m.relief(F, door.intersection(box(-2, 3.6, 2, 9)), -.45, -.40, BROWN, sides=False)
    for x, h, c in ((-.42, 1.15, AZURE), (.36, 1.0, MIMOSA)):
        figures.put(m, F, figures.one("church", 3 if x < 0 else 8), x, 3.62, -.30, h, c, version="light")
    m.relief(F, disc(0, 4.35, .30, 6).difference(disc(0, 4.35, .24, 6)), -.4, -.36, GOLD)
    m.relief(F, door.buffer(.42, join_style="mitre").difference(door).intersection(box(-9, -1, 9, 9)), -.1, .12, white)
    holes = [door]
    slab(m, F, Polygon([(-w, CP.FOOT), (w, CP.FOOT), (w, walls + .6), (0, ridge + .5), (-w, walls + .6)]), holes, .5, finish, body=.6)
    for e in (-1, 1):
        coping(m, F, (e * (w + .35), walls + .3), (0, ridge + .6), 0, .8, .25, white, high=.34)
        m.block(F, *sorted((e * (w - .1), e * (w + .4))), walls - .1, walls + .75, -.6, .25, white)
    m.block(F, -.09, .09, 9.4, 14.6, 0, .18, BROWN)
    m.block(F, -1.3, 1.3, 12.6, 12.8, 0, .18, BROWN)
    stairs_(m, F, 1.6, .3, .8, 2, STONE)


def genevieve_sides(m):
    """The low walls beside the front, with a door each."""
    F = Frame((22.3, 0, 0), (1, 0, 0))
    for e, x1 in ((1, 10.2), (-1, 10.1)):
        hole = FR_door(m, F, e * 7.3, 1.5, .3, 2.5, TRAVERTINE, GREEN, trim=.3)
        a, b = sorted((e * 4.3, e * x1))
        slab(m, F, box(a, CP.FOOT, b, 7.4), [hole], .4, ROCK, body=1.2)
        m.block(F, a, b, 7.4, 7.65, -1.2, .12, TRAVERTINE)


# --- Saint-Joseph-des-Épinettes -----------------------------------------------------------------------------------------------------------------------------

def epinettes(m, F, w, walls, ridge, st, finish):
    """Yellow brick with bands of blue: a wide window between two turrets, and a porch with a gable over the stairs."""
    s, blue = finish, SMOKE
    wide = 7.0
    big = bay(m, F, wide, 0, 6.3, 0, 7.7, 6, 0, .55, "lights", STONE, .18, round_=True, bar=.14)
    for i in range(6):                                                                                 # arches in the window
        m.relief(F, arch_ring(wide / 6 - .1, .6, (i - 2.5) * wide / 6, 10.4, .12), -.36, -.26, STONE)
    for k, (r, c) in enumerate(((.55, s), (.85, blue), (1.15, s))):
        m.relief(F, arch_ring(wide, 6.3, 0, 7.7, r, r - .28), 0, .10 + .05 * k, c)
    slab(m, F, Polygon([(-w, CP.FOOT), (w, CP.FOOT), (w, walls + .6), (0, ridge + 1.4), (-w, walls + .6)]), [big, box(-2.3, CP.FOOT, 2.3, 6.4)], .5, s, body=.6)
    for e in (-1, 1):
        coping(m, F, (e * (w + .1), walls + .5), (0, ridge + 1.5), 0, .6, .22, STONE, high=.32)
        for t in np.linspace(.08, .92, 12):
            x, y = e * w * (1 - t), walls + .15 + (ridge + .8 - walls) * t
            m.block(F, x - .13, x + .13, y - .3, y, 0, .16, s)
        c = F.at([e * (w + .5), 0], -.2)
        m.lathe(c, [(1.75, CP.FOOT), (1.75, 6.4), (1.5, 7.0), (1.5, 14.6), (1.7, 14.8), (1.7, 15.1)], 8, s, True, .39)
        for y in (3.0, 6.0, 9.6, 12.6):
            m.lathe(c, [(1.79 if y < 6.4 else 1.54, y), (1.79 if y < 6.4 else 1.54, y + .4)], 8, blue, True, .39)
        for a in np.arange(8) * math.pi / 4 + math.pi / 8 * 0:
            d = math.cos(a) * F.n + math.sin(a) * F.r
            B = Frame(c + d * 1.32, d)
            m.block(B, -.55, .55, 15.1, 15.5, -.3, 0, s)
            m.relief(B, round_top(.5, 1.9, 0, 15.3, 3), .02, .05, DARK, sides=False)
            if abs(a) < .1 or abs(a - math.pi / 4) < .1 or abs(a - 7 * math.pi / 4) < .1:
                for y in (4.2, 8.0, 10.6, 13.0):
                    m.relief(B, box(-.17, y, .17, y + 1.3), .10 if y > 6.4 else .34, .13 if y > 6.4 else .36, DARK, sides=False)
        m.lathe(c, [(1.42, 15.1), (1.42, 17.4), (1.75, 17.6), (1.75, 17.9)], 8, s, True, .39)
        m.lathe(c, [(1.8, 17.9), (.3, 18.9), (0, 19.0)], 8, STONE, True, .39)
        m.relief(F, box(e * (w - 1.0) - .4, 7.2, e * (w - 1.0) + .4, 7.5), 0, .1, blue)
    cross_of_stone(m, F, 0, ridge + 1.8, 2.2, 0)
    # The porch, with the stairs inside.
    P = F.moved(0, 0, 1.9)
    hole = round_top(4.0, 5.9, 0, CP.FOOT, 9)
    hole = round_top(4.0, 6.1, 0, 0, 9).union(box(-2.0, CP.FOOT, 2.0, .1))
    gable = Polygon([(-3.3, CP.FOOT), (3.3, CP.FOOT), (3.3, 6.6), (0, 9.4), (-3.3, 6.6)])
    slab(m, P, gable, [hole], .5, s, body=2.0)
    for k, (r, c) in enumerate(((.35, s), (.62, blue), (.9, s))):
        m.relief(P, arch_ring(4.0, 6.1, 0, 0, r, r - .25), 0, .08 + .05 * k, c)
    for e in (-1, 1):
        coping(m, P, (e * 3.6, 6.35), (0, 9.4), 0, 2.0, .2, STONE, high=.28)
        m.block(P, *sorted((e * 2.05, e * 3.35)), 3.6, 4.0, 0, .12, blue)
        m.block(P, *sorted((e * 2.05, e * 3.35)), 1.2, 1.5, 0, .12, blue)
        m.block(F, *sorted((e * 2.0, e * 2.3)), CP.FOOT, 6.6, -4.4, 1.6, s)
        m.block(F, *sorted((e * 1.75, e * 1.85)), 1.0, 3.2, -2.6, .6, IRON)
    for x, y in ((-2.0, 6.7), (-1.0, 7.0), (0, 7.3), (1.0, 7.0), (2.0, 6.7)):
        m.relief(P, box(x - .14, y - .1, x + .14, y + .9 - abs(x) * .2), 0, .03, DARK, sides=False)
    m.block(F, -2.0, 2.0, 6.4, 6.6, -4.4, 1.5, s)
    for i in range(12):                                                                               # the stairs up into the church
        m.block(F, -2.0, 2.0, CP.FOOT, .17 * (i + 1), -4.4, 1.3 - i * .32, STONE)
    FR_door(m, F.moved(0, 0, -4.0), 0, 2.6, 2.04, 3.4, STONE, BROWN)
    wall(m, F, -4.0, box(-2.0, 2.0, 2.0, 6.5), [box(-1.3, 2.04, 1.3, 5.44)], .35, s)
    cross_of_stone(m, P, 0, 9.7, 1.3, -.1)


# --- Saint-André-de-l'Europe ---------------------------------------------------------------------------------------------------------------------------------

def andre(m):
    """The end of a nave among the houses of Rue de Saint-Pétersbourg: a wheel in its gable, rows of small arches, one wide door."""
    F, s = Frame((22.4, 0, 0), (1, 0, 0)), STONE
    c = -.6
    door = gate(m, F, c, 5.4, 3.0, 5.9, 3, 2, 0, .3, 3.3, None, None, finish=s, leaf=BROWN, step=.34, pier=False)
    inner = pointed(5.4 - 2 * 3 * min(5.4 * .085 + .12, 5.4 * .265 / 3), 3.0, 4.0, c, .3)
    m.relief(F, door.intersection(box(c - 3, 3.6, c + 3, 9)), -1.35, -1.32, DARK, sides=False)
    figures.put(m, F, "saint", c, 3.62, -1.15, 1.7, s, version="light")
    holes = [door]
    m.block(F, c - .16, c + .16, .3, 3.4, -1.3, -1.0, s)
    wheel = disc(c, 15.0, 2.75, 10)
    m.relief(F, wheel, -.5, -.48, GLASS, sides=False)
    m.relief(F, wheel.difference(rose(c, 15.0, 2.62, 12)), -.48, -.24, s)
    m.relief(F, disc(c, 15.0, 3.15, 10).difference(wheel), 0, .2, s)
    m.relief(F, disc(c, 15.0, 3.6, 10).difference(disc(c, 15.0, 3.4, 10)), 0, .14, s)
    holes.append(wheel)

    def row(x, n, y, w=.55, high=1.7):
        for i in range(n):
            q = pointed(w * .74, high * .68, high, x + (i - (n - 1) / 2) * w, y, 3)
            m.relief(F, q, -.35, -.32, DARK, sides=False)
            holes.append(q)
        for i in range(n + 1):
            column(m, F.at([x + (i - n / 2) * w, y], .02), .07, high * .66, s)
        m.ledge(F, x - n * w / 2 - .2, x + n * w / 2 + .2, y - .3, .28, 0, .24, s)
    row(c, 8, 8.8)
    for i in range(3):
        q = round_top(.45, 1.7, c + (i - 1) * .75, 19.4 + (.35 if i == 1 else 0), 3)
        holes.append(q)
        m.relief(F, q, -.35, -.32, DARK, sides=False)
    for e in (-1, 1):
        x = c + e * 6.0
        row(x, 4, 8.8)
        holes.append(bay(m, F, 1.35, 0, 4.4, x, 1.5, 2, 0, .5, "lights", s, .34, round_=True))
        m.relief(F, arch_ring(1.35, 4.4, x, 1.5, .85, .6), 0, .16, s)
        for k in (-1, 1):
            column(m, F.at([x + k * .95, 1.5], .12), .13, 3.5, s)
        # The piers between the parts, with a small gable and a tip.
        p = c + e * 3.75
        m.block(F, p - .5, p + .5, CP.FOOT, 6.6, 0, .55, s)
        m.block(F, p - .42, p + .42, 6.6, 10.4, 0, .45, s)
        m.relief(F, Polygon([(p - .55, 10.4), (p + .55, 10.4), (p, 11.9)]), 0, .55, s)
        m.block(F, p - .3, p + .3, 10.4, 13.2, 0, .3, s)
        coping(m, F, (c + e * 8.6, 12.4), (c, 22.2), 0, .8, .32, s, 1.2, high=.36)
        for t in (0.0, .47):
            q = np.array([c + e * 8.4, 12.7]) * (1 - t) + np.array([c, 22.2]) * t
            m.pinnacle(F.at(q, -.3), .8, 2.9, s)
    m.ledge(F, -8.8, 8.9, 6.6, .4, 0, .3, s)
    m.ledge(F, -8.8, 8.9, 11.2, .35, 0, .26, s)
    m.ledge(F, -8.8, 8.9, .7, .3, 0, .16, s)
    m.block(F, c - .45, c + .45, 21.9, 23.2, -.8, .1, s)
    m.pinnacle(F.at([c - .9, 22.0], -.3), .55, 2.2, s)
    m.pinnacle(F.at([c + .9, 22.0], -.3), .55, 2.2, s)
    cross_of_stone(m, F, c, 23.2, 1.6, -.2)
    slab(m, F, Polygon([(-8.8, CP.FOOT), (8.9, CP.FOOT), (8.9, 11.4), (c + 8.4, 12.5), (c, 22.2), (c - 8.2, 12.5), (-8.8, 11.4)]), holes, .5, s, body=1.4)
    stairs_(m, F.moved(c, 0, 0), 2.2, .3, .6, 2, s)


# --- Saint-Marcel -----------------------------------------------------------------------------------------------------------------------------------------

def marcel(m, plans):
    """The church of 1966: a box of concrete under a coat of slates that leans back, with narrow windows of coloured glass between the panels. Its tower is of 1993."""
    whole = shapely.union_all(list(plans.values())).buffer(.2, join_style="mitre").buffer(-.2, join_style="mitre")
    hall, low = box(-9.6, -16.4, 16.4, 16.4).intersection(whole), box(-16.4, 9.2, -9.6, 16.4).intersection(whole)
    core = box(-7.6, -14.4, 13.6, 14.4)

    def side(a, b, under, top, n):
        F, l = between(a, b)
        holes = []
        for i in range(max(int(l / 5.4), 1)):
            x = (i + .5) * l / max(int(l / 5.4), 1) - l / 2
            q = box(x - .35, 1.0, x + .35, 5.2)
            holes.append(q)
            m.relief(F, q, -.4, -.38, GLASS, sides=False)
            for k, y in enumerate(np.arange(1.1, 5.0, .52)):
                m.relief(F, box(x - .30, y, x + .30, y + .44), -.38, -.35, (AZURE, MIMOSA, CLAY, AZURE)[(k + i) % 4], sides=False)
        wall(m, F, 0, box(-l / 2 - .02, CP.FOOT, l / 2 + .02, top), holes, .4, CONCRETE)
        m.ledge(F, -l / 2 - .05, l / 2 + .05, top - .35, .35, 0, .18, LEAD)
    CP.shell(m, [(hall, 6.4, None, side), (low, 6.4, None, side)], .12)
    LV.flat(m, low, 6.5)
    a, b = np.array(hall.exterior.coords)[:-1], np.array([(13.6 if x > 3 else -7.6, 14.4 if y > 0 else -14.4) for x, y in np.array(hall.exterior.coords)[:-1]])
    for i in range(len(a)):
        j = (i + 1) % len(a)
        plane(m, np.array([[*a[i], 6.4], [*a[j], 6.4], [*b[j], 13.4], [*b[i], 13.4]]), SLATE)
    LV.flat(m, core, 13.4)
    F = Frame((16.4, 0, 0), (1, 0, 0))
    m.block(F, -3.2, 3.2, 3.3, 3.7, 0, 2.2, CONCRETE)
    for x in (-3.0, 3.0):
        m.block(F, x - .2, x + .2, CP.FOOT, 3.3, .2, 2.0, CONCRETE)
    m.block(F, -2.6, 2.6, 0, 3.2, 0, .12, BROWN)
    for x in (-1.3, 0, 1.3):
        m.block(F, x - .03, x + .03, 0, 3.2, .12, .15, DARK)
    cross_on(m, 14.6, 0, 9.6, 6.4)
    return whole


# --- Sainte-Hélène ----------------------------------------------------------------------------------------------------------------------------------------

def helene(m, F, w, walls, ridge, st, finish):
    """Brick of the 1930s: a tall gable with a cross of pale stone and glass in it, and three doors under a slab. Its details are a guess."""
    s, d = finish, TRAVERTINE
    holes = [round_top(3.0, 8.6, 0, 6.6, 8)]
    m.relief(F, holes[0], -.55, -.52, GLASS, sides=False)
    grid = [box(-1.5 + i * .75 - .06, 6.6, -1.5 + i * .75 + .06, 16) for i in range(1, 4)] + [box(-1.5, y - .06, 1.5, y + .06) for y in np.arange(7.4, 15.2, .8)]
    m.relief(F, shapely.union_all([*grid, box(-.28, 6.6, .28, 16), box(-1.5, 11.6, 1.5, 12.2)]).intersection(holes[0]), -.52, -.34, d)
    m.relief(F, holes[0].buffer(.4, join_style="mitre").difference(holes[0]).intersection(box(-9, 6.3, 9, 20)), 0, .16, d)
    for x in (-2.7, 0, 2.7):
        holes.append(FR_door(m, F, x, 1.7, .35, 3.0, d, BROWN, trim=.22, deep=.5))
    slab(m, F, Polygon([(-w, CP.FOOT), (w, CP.FOOT), (w, walls + .8), (w - 1.2, walls + .8), (w - 1.2, walls + 2.2), (w - 3.4, walls + 2.2), (w - 3.4, walls + 3.7), (2.6, walls + 3.7), (2.6, ridge + 1.0), (-2.6, ridge + 1.0), (-2.6, walls + 3.7),
        (-w + 3.4, walls + 3.7), (-w + 3.4, walls + 2.2), (-w + 1.2, walls + 2.2), (-w + 1.2, walls + .8), (-w, walls + .8)]), holes, .5, s, body=.6)
    for x0, x1, y in ((-2.7, 2.7, ridge + 1.0), *[(a, b, walls + h) for e in (-1, 1) for a, b, h in ((*sorted((e * 2.6, e * (w - 3.3))), 3.7), (*sorted((e * (w - 3.4), e * (w - 1.1))), 2.2), (*sorted((e * (w - 1.2), e * (w + .1))), .8))]):
        m.block(F, x0, x1, y, y + .22, -.7, .15, d)
    m.block(F, -4.6, 4.6, 3.8, 4.15, 0, 1.7, d)
    for e in (-1, 1):
        for x in (4.6, 6.2):
            m.block(F, e * x - .28, e * x + .28, CP.FOOT, walls - 1, 0, .24, s)
        m.relief(F, box(e * 5.4 - .3, 6.0, e * 5.4 + .3, 10.0), 0, .03, GLASS, sides=False)
    m.relief(F, shapely.union_all([box(-.16, ridge + 1.2, .16, ridge + 3.8), box(-.8, ridge + 2.6, .8, ridge + 2.9)]), -.4, -.1, d, back=True)
    stairs_(m, F, 4.2, .35, .9, 2, d)


# --- The sizes ------------------------------------------------------------------------------------------------------------------------------------------------

SIZES = {
    "armen": dict(naves=[(-8.0, 11.9, 0.0, 4.4, 12.8, 16.3, "g", "f"), (-10.6, -8.0, -.6, 3.4, 10.6, 13.0, "a", "x")], arms=[(-.4, 4.4, -8.4, 7.6, 12.8, 16.2, "g", "g")], low=[(None, 5.2, None)], style=dict(R, low=(1.0, 2.2), high=(1.0, 2.6), butt=(.7, .2)), cover=LEAD,
        body=box(-60, -30, 11.8, 30), face=armen, extra=armen_dome, aisle_doors=False),
    "sales_new": dict(naves=[(-15.4, 16.0, -1.0, 6.6, 18.2, 22.0, "a", "x")], low=[(box(15.2, -40, 60, 40), 21.4, None), (None, 8.2, None)], style=dict(R, low=(1.3, 2.8), high=(1.6, 5.0), pitch=5.6, over=8.6), finish=TRAVERTINE, body=box(-60, -14.4, 21.2, 14.2), extra=sales_new, aisle_doors=False),
    "sales_old": dict(naves=[(-19.4, 21.4, 0.0, 5.0, 13.2, 15.2, "g", "x")], low=[(None, 6.7, 7.8)], style=dict(R, low=(1.2, 2.6), high=(1.2, 2.4)), body=box(-60, -30, 21.4, 30).difference(box(17.7, -2.7, 40, 2.7)), extra=sales_old, aisle_doors=False),
    "monceau": dict(naves=[(-16.0, 22.4, 1.2, 7.4, 19.2, 26.4, "g", "g"), (-19.0, -16.0, -.6, 4.6, 17.8, 19.4, "a", "x")], low=[(None, 9.6, None)], style=dict(R, low=(1.2, 3.0), high=(1.5, 5.0)), body=box(-60, -30, 22.4, 30), extra=monceau, aisle_doors=False),
    "eylau": dict(naves=[(-20.6, 3.0, 3.0, 6.2, 12.6, 16.0, "f", "x")], arms=[(9.8, 4.6, -13.2, 13.2, 12.8, 15.8, "h", "h")], blocks=[(box(2.6, -5.0, 17.2, 9.0), 17.2, 21.0)], low=[(None, 12.2, None)], front=-1, style=dict(R, low=(1.3, 3.2), high=(1.2, 2.2), pitch=5.4), cover=LEAD, face=eylau,
        body=box(-20.4, -30, 60, 30), aisle_doors=False),
    "thomas": dict(naves=[(-19.6, 20.0, 1.0, 5.0, 12.6, 14.4, "g", "x")], blocks=[(box(11.0, -4.0, 20.8, 6.0), 18.6, 20.4)], low=[(box(17.0, -30, 60, 30), 12.0, None), (None, 7.8, None)], style=dict(R, low=(1.1, 2.6), high=(1.2, 2.4), over=7.8), finish=LV.PAINT, body=box(-60, -30, 20.8, 30), extra=thomas, aisle_doors=False),
    "artisan": dict(naves=[(-17.4, 25.0, -2.4, 5.4, 17.4, 22.0, "a", "f")], low=[(None, 8.0, 10.2)], style=dict(G, low=(1.0, 2.0), high=(1.5, 5.8), butt=(.7, .5), pitch=4.6), finish=TRAVERTINE, cover=TILE, body=box(-60, -30, 24.9, 30), face=artisan, aisle_doors=True),
    "dominique": dominique,
    "genevieve_carrieres": dict(naves=[(-22.4, 22.4, 0.0, 4.4, 13.4, 17.5, "g", "f")], low=[(None, 6.8, 7.8)], style=dict(R, low=(1.0, 2.0), high=(1.3, 3.0), pitch=4.2, butt=(.4, .06)), finish=ROCK, body=box(-60, -30, 21.4, 30), face=genevieve, extra=genevieve_sides, aisle_doors=False,
        towers=[(-14.0, -6.0, 2.7, 21.0, 30.0, "tent", 17.0, ROCK, SLATE, dict(bells=(2, 2.8)))]),
    "epinettes": dict(naves=[(-18.9, 17.4, 0.0, 5.8, 13.6, 15.9, "g", "f")], arms=[(-6.4, 5.6, -13.5, 13.5, 13.6, 15.9, "g", "g")], low=[(None, 7.4, 9.4)], style=dict(R, low=(1.0, 4.2), high=(1.2, 2.6)), finish=OCHRE, face=epinettes, body=box(-60, -30, 17.4, 30), aisle_doors=False,
        domes=[(-6.6, 0.0, 4.0, 14.6, 17.4, 18.5, 18.6, dict(sides=8, bays=8, ribs=False, finish=OCHRE, lamp=.06))]),
    "andre": dict(naves=[(-16.0, 21.0, -.6, 5.6, 18.0, 22.2, "a", "x")], low=[(None, 11.2, None)], style=dict(R, low=(1.4, 5.0), high=(1.4, 3.8)), body=box(-60, -30, 21.0, 30), extra=andre, aisle_doors=False),
    "marcel_hopital": marcel,
    "helene": dict(naves=[(-15.4, 18.4, 0.0, 9.0, 13.4, 18.0, "g", "f")], low=[(None, 6.6, 7.8)], style=dict(M, low=(1.0, 3.0), high=(1.4, 3.6), pitch=5.0), finish=BRICK, cover=TILE, face=helene, body=box(-60, -30, 18.4, 30), aisle_doors=False),
}


#        the middle (Lambert 93), direction of u (degrees from the east), level of its ground (m above the sea), its ground plans in the survey
PLACES = {
    "armen": (649161.9, 6863084.8, 111.1, 33.1, ("0000000245171503",)),
    "sales_new": (649033.8, 6865214.6, 88.6, 41.9, ("0000000245174213",)),
    "sales_old": (649021.3, 6865165.3, -139.1, 41.2, ("0000000245174217",)),
    "monceau": (649597.7, 6864965.7, 144.5, 46.8, ("0000000000154350",)),
    "eylau": (647531.6, 6863474.7, -123.9, 58.2, ("0000000000158715", "0000000000158716")),
    "marcel_hopital": (652966.2, 6859906.0, -26.3, 52.0, ("0000000241908874",)),
    "thomas": (653269.4, 6863524.4, -137.4, 34.4, ("0000000245188091",)),
    "artisan": (653632.2, 6864783.6, 142.5, 52.2, ("0000000253250479", "0000000253250478")),
    "dominique": (651183.0, 6859316.0, -24.0, 58.0, ("0000000241913616",)),
    "genevieve_carrieres": (651172.1, 6866300.2, -71.8, 58.9, ("0000000000150715",)),
    "helene": (651778.8, 6866483.2, 156.6, 53.8, ("0000000245189821",)),
    "epinettes": (650180.3, 6866171.3, 151.2, 35.8, ("0000000245202158",)),
    "andre": (650560.9, 6864820.4, 151.4, 53.5, ("0000000245201645",)),
}
# How far the ground lies below that level at the lowest corner: walls go down to there.
SLOPES = {}


def build(name, homes, survey, part=0):
    CP.FOOT = SLOPES.get(name, -2.6)
    size = SIZES[name]
    return PA.placed(PLACES[name], size if callable(size) else lambda m, plans: church(m, plans, **size), homes, survey, part)


USES = (CP, Q, figures, FR)
