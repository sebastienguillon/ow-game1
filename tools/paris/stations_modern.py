"""Fire stations of the 20th century, for bake.py. The tools and the garage come from fire_stations.py.

Dauphine (8 rue Mesnil, 16th): Robert Mallet-Stevens, 1935. Three gateways in a deep opening with rounded sides, windows in long bands, a tower with balconies around its corner and a round stair tower behind
it. The front, the garage and the deck over it fill the plot; two high wings stand around the deck. Measured in the street survey, the laser scan, the architect's section of 1936 and photos of 1936,
1985 and 2011.
Local coordinates as in fire_stations.py: u along the street to the right of whoever looks at the front, v away from the street, z up from the floor of the garage.
"""
import math

import numpy as np
import shapely
from shapely.geometry import Point, Polygon, box

import fire_stations as FS
import louvre as LV
from churches import BLUE, between
from louvre import PAINT
from monuments import lettering
from monuments_north_east import RUBBLE as ROCK
from notre_dame import DARK, GLASS, IRON, LEAD, STONE, UP, Frame, disc, wall
from palaces import placed
from stations_stone import panes, rect


# --- Tools --------------------------------------------------------------------------------------------------------------------

def band(m, F, x0, x1, n, y, high, z=0.0, finish=BLUE, luck=0, posts=True, deep=.28):
    """A row of windows between two ledges, with round posts between them; some of the roller blinds are down. Returns the hole."""
    hole = box(x0, y, x1, y + high)
    m.relief(F, hole, z - deep - .02, z - deep - .01, GLASS, sides=False)
    step = (x1 - x0) / n
    for i in range(n):
        a, b = x0 + i * step + (.11 if i else 0), x0 + (i + 1) * step - (.11 if i < n - 1 else 0)
        across = max(int(round((b - a) / .55)), 1)
        panes(m, F, a, b, y, y + high, across, max(int(round(high / .42)), 1), z - deep, .035, finish)
        down = ((i * 7 + luck * 5) % 11) / 11
        if (i + luck) % 3 == 0:
            m.block(F, a, b, y + high * (1 - .75 * down), y + high, z - deep + .06, z - deep + .10, PAINT)
        if i and posts:
            m.lathe(F.at([x0 + i * step, 0], z - .14), [(.115, y), (.115, y + high)], 10, ROCK)
        elif i:
            m.block(F, x0 + i * step - .11, x0 + i * step + .11, y, y + high, z - deep, z, ROCK)
    m.block(F, x0 - .1, x1 + .1, y - .07, y, z - .2, z + .10, LEAD)
    m.block(F, x0 - .03, x1 + .03, y + high, y + high + .04, z - .2, z + .04, LEAD)
    return hole


def volume(m, plan, low, top, faces=None, finish=ROCK, roof=LEAD, rim=.0):
    """A block with a flat roof. faces: [(direction it looks in, function(F, length) that returns the holes, or None for no wall at all)]."""
    plan = shapely.geometry.polygon.orient(plan, 1.0)
    c = np.array(plan.exterior.coords)
    for a, b in zip(c[:-1], c[1:]):
        F, l = between(a, b)
        holes = []
        for way, make in faces or ():
            if F.n[:2] @ np.array(way) > .9:
                holes = make and make(F, l)
                break
        if holes is None:
            continue
        wall(m, F, 0, box(-l / 2, low, l / 2, top + rim), holes, .3, finish)
        m.block(F, -l / 2 - .04, l / 2 + .04, top + rim, top + rim + .08, -.25, .05, LEAD)
        if rim:
            m.block(Frame(F.at([0, 0], -.25), -F.n), -l / 2, l / 2, top, top + rim + .08, -.02, 0, finish)
    LV.flat(m, plan, top, roof)


def balustrade(m, a, b, y, high=.9, finish=IRON):
    """A light railing on the edge of a roof."""
    for p, q in ((a, b), (b, a)):
        F, l = between(p, q)
        for h in (.1, .5, high):
            m.block(F, -l / 2, l / 2, y + h, y + h + .03, 0, .015, finish)
        for x in np.arange(-l / 2, l / 2 + .01, 1.5):
            m.block(F, x - .015, x + .015, y, y + high, 0, .02, finish)


def leaves(m, F, x, w, high, open_, z, finish=BLUE, n=4):
    """A gateway under a fixed light: leaves with two rows of panes above three panels, shut or folded back inside."""
    top = high * .80
    m.block(F, x - w / 2, x + w / 2, top, top + .12, z - .1, z + .08, finish)
    panes(m, F, x - w / 2, x + w / 2, top + .12, high, 2, 2, z - .02, .05, finish)
    leaf = w / n
    def one(G, c, k=0):
        m.relief(G, rect(c - leaf / 2 + .01, c + leaf / 2 - .01, .04, top), k - .05, k, finish, back=True)
        for y0, y1 in ((top - .62, top - .12), (top - 1.24, top - .74)):
            m.relief(G, rect(c - leaf / 2 + .1, c + leaf / 2 - .1, y0, y1), k, k + .005, GLASS, sides=False)
        for y0, y1 in ((.2, .72), (.86, 1.38), (1.52, top - 1.36)):
            q = rect(c - leaf / 2 + .1, c + leaf / 2 - .1, y0, y1)
            m.relief(G, q.difference(q.buffer(-.04, join_style="mitre")), k, k + .025, finish)
    if not open_:
        for i in range(n):
            one(F, x - w / 2 + (i + .5) * leaf, z)
        return
    for s in (-1, 1):
        for k in (0, 1):
            one(Frame((*F.at([x + s * (w / 2 + .09 + k * .07), 0], z - .25 - leaf / 2)[:2], 0), -s * F.r), 0)


def curve(m, a, b, middle, y0, y1, finish, n=8):
    """A quarter of a cylinder from a to b on the ground, hollow or round, around the middle."""
    a, b, c = (np.array(p, float) for p in (a, b, middle))
    r = np.linalg.norm(a - c)
    t0, t1 = (math.atan2(*(p - c)[::-1]) for p in (a, b))
    t1 = t0 + (t1 - t0 + math.pi) % (2 * math.pi) - math.pi
    t = np.linspace(t0, t1, n + 1)
    p = c + r * np.column_stack([np.cos(t), np.sin(t)])
    q = [[(*p[i], y0), (*p[i + 1], y0), (*p[i + 1], y1), (*p[i], y1)] for i in range(n)]
    e = np.column_stack([np.cos(t), np.sin(t), np.zeros(n + 1)])
    m.quads(q, [[e[i], e[i + 1], e[i + 1], e[i]] for i in range(n)], finish)


# --- Caserne Dauphine ---------------------------------------------------------------------------------------------------------

DAUPHINE = (647512.598, 6863401.805, 65.481, 58.82, ("0000000253247608",))
BAYS = (-2.5, 1.4, 5.3)
WIDE, HIGH = 3.0, 4.35
ROOM = (-4.6, 1.1, 8.1, 10.3)
CEILING = 5.0
LINTEL, INSIDE = 4.65, .7                   # the opening before the gateways: how high, how deep
OPENING = (-4.1, 6.9)
LEFT, RIGHT, CORNER = -8.5, 8.5, 2.6
DECK, YARD, TOP = 12.3, 5.7, 24.1


def ship(m, F, x, y):
    """The arms of Paris as Jan and Joel Martel carved them: a tall ship on waves under a crown of towers, a branch on either side."""
    m.relief(F, rect(x - .42, x + .42, y, y + 1.75), 0, .10)
    m.relief(F, Polygon([(x - .34, y + .42), (x + .34, y + .42), (x + .40, y + .62), (x + .26, y + .56), (x - .26, y + .56), (x - .40, y + .62)]), .10, .22)
    for h, w in ((.62, .30), (.90, .25), (1.16, .19)):
        m.relief(F, Polygon([(x - w, y + h), (x + w, y + h), (x + w * .8, y + h + .22), (x - w * .8, y + h + .22)]), .10, .20)
    for i in range(3):
        m.buds(F.at([[x - .33 + j * .11, y + .06 + i * .12] for j in range(7)], .12), (.06, .06, .05))
    for i in range(3):
        m.relief(F, disc(x - .2 + i * .2, y + 1.52, .07, 3), .1, .15)
        m.block(F, x - .42 + i * .3, x - .18 + i * .3, y + 1.75, y + 2.12, 0, .16)
    m.block(F, x - .46, x + .46, y + 1.85, y + 1.95, 0, .19)
    for s in (-1, 1):
        for i in range(8):
            m.buds(F.at([[x + s * .60, y + .05 + i * .2]], .05), (.10, .11, .11))
        m.block(F, x + s * .60 - .03, x + s * .60 + .03, y - .1, y + 1.6, 0, .05)
    m.block(F, x - .72, x + .72, y - .18, y - .04, 0, .20)
    m.block(F, x - .36, x + .36, y - .42, y - .18, 0, .12)


def caserne_dauphine(m, plans):
    F = Frame((0, 0, 0), (0, -1, 0))
    r = INSIDE
    # The front on the street: a wall with one wide opening, and the first floor over it.
    way = rect(OPENING[0] - r, OPENING[1] + r, 0, LINTEL)
    door = rect(-6.85, OPENING[0] - r, 0, 2.35)
    holes = [way, door]
    holes.append(band(m, F, -7.05, 6.6, 7, 6.35, 1.62, luck=1))
    for y in (6.6, 10.4):
        q = disc(7.65, y, .27, 6)
        holes.append(q)
        m.relief(F, q, -.2, -.19, GLASS, sides=False)
        m.relief(F, q.difference(disc(7.65, y, .22, 6)), -.19, -.1, BLUE)
    wall(m, F, 0, rect(LEFT, RIGHT, -1.2, 9.0).difference(rect(LEFT, LEFT + .01, 0, 1)), holes, .3, ROCK)
    m.block(F, LEFT, CORNER, 8.98, 9.08, -.6, .06, LEAD)
    lettering(m, "SAPEURS POMPIERS", 2.1, 4.98, .06, .46, PAINT, F)
    # The rounded sides of the opening, with the door for people around the left one.
    curve(m, (OPENING[0] - r, 0), (OPENING[0], r), (OPENING[0] - r, r), 2.35, LINTEL, ROCK)
    curve(m, (OPENING[0] - r, 0), (OPENING[0], r), (OPENING[0] - r, r), -.6, .62, BLUE)
    curve(m, (OPENING[0] - r, .04), (OPENING[0] - .04, r), (OPENING[0] - r, r), .62, 2.35, GLASS)
    for y in (.62, 1.05, 1.48, 1.91, 2.3):
        curve(m, (OPENING[0] - r, .01), (OPENING[0] - .01, r), (OPENING[0] - r, r), y, y + .05, BLUE)
    curve(m, (OPENING[1] + r, 0), (OPENING[1], r), (OPENING[1] + r, r), -.6, LINTEL, ROCK)
    m.block(F, -6.85, OPENING[0] - r, 0, .62, -.12, 0, BLUE)
    m.relief(F, door, -.10, -.09, GLASS, sides=False)
    for a, b in ((-6.8, -5.88), (-5.83, -4.85)):
        panes(m, F, a, b, .62, 2.32, 1, 4, -.05, .045)
    m.block(F, -5.9, -5.8, .62, 2.35, -.06, .0, BLUE)
    m.block(F, -6.0, -5.95, .8, 1.5, .0, .07, BLUE)
    ship(m, F, -5.95, 2.95)
    m.block(F, -7.85, -7.5, 3.5, 3.56, 0, .16, BLUE)
    m.quads([[(OPENING[0] - r, 0, LINTEL), (OPENING[1] + r, 0, LINTEL), (OPENING[1] + r, r, LINTEL), (OPENING[0] - r, r, LINTEL)]], [-UP], ROCK)
    m.block(F, -7.7, -6.95, .12, .5, 0, .02, BLUE)
    G = F.moved(z=-r)
    wall(m, G, 0, rect(OPENING[0], OPENING[1], -.6, LINTEL), [rect(x - WIDE / 2, x + WIDE / 2, 0, HIGH) for x in BAYS], .4, ROCK)
    for x in BAYS:
        leaves(m, G, x, WIDE, HIGH, True, -.28)
    # Above, the wall stands a little back.
    H = F.moved(z=-.55)
    wall(m, H, 0, rect(LEFT, CORNER, 9.0, 13.0), [band(m, H, -7.05, .75, 4, 9.85, 1.6, luck=2)], .3, ROCK)
    m.block(H, LEFT, CORNER, 13.0, 13.08, -.28, .06, LEAD)
    m.block(Frame((0, .80, 0), (0, 1, 0)), -CORNER, -LEFT, DECK, 13.05, -.02, 0, ROCK)
    balustrade(m, (LEFT, .7), (CORNER, .7), 13.05, .8)
    # The tower on the corner: two windows, then three floors with a window around the corner and a balcony before it.
    floors = (13.2, 16.2, 19.2)
    holes = [band(m, F, CORNER + .12, 6.6, 2, 9.85, 1.6, luck=5), disc(7.65, 10.4, .27, 6)]
    L = Frame((CORNER, 1.45, 0), (-1, 0, 0))                    # its side; x = 1.45 - v
    side = []
    for i, y in enumerate(floors):
        q = rect(CORNER - .01, CORNER + 1.05, y, y + 1.5)
        holes.append(q)
        panes(m, F, CORNER + .25, CORNER + 1.05, y, y + 1.5, 2, 3, -.28, .035)
        side += [rect(.35, 1.46, y, y + 1.5), rect(-.95, .10, y, y + 1.5)]
        panes(m, L, .35, 1.2, y, y + 1.5, 2, 3, -.28, .035)
        panes(m, L, -.95, .10, y, y + 1.5, 2, 3, -.28, .035)
        m.lathe((CORNER + .14, .14, 0), [(.13, y), (.13, y + 1.5)], 10, ROCK)
        # The balcony, one with the band under the windows on the side.
        m.block(L, -1.45, 1.45, y - 1.12, y - .04, 0, .06, ROCK)
        m.block(L, -1.45, 1.5, y - .04, y + .02, -.1, .12, LEAD)
        x0, x1, out = CORNER - .06, 4.75, .95
        low = y - 1.1
        for P, a, b in ((F.moved(z=out), x0, x1), (Frame((x0, -out / 2, 0), (-1, 0, 0)), -out / 2, out / 2), (Frame((x1, -out / 2, 0), (1, 0, 0)), -out / 2, out / 2)):
            m.block(P, a, b, low, y - .04, -.12, 0, ROCK)
            m.block(P, a - .03, b + .03, y - .04, y + .02, -.16, .04, LEAD)
        m.quads([[(x0, -out, low), (x1, -out, low), (x1, 0, low), (x0, 0, low)]], [-UP], ROCK)
        m.quads([[(x0 + .15, -out + .15, low - .16), (x1 - .15, -out + .15, low - .16), (x1 - .15, 0, low - .16), (x0 + .15, 0, low - .16)]], [-UP], ROCK)
        m.block(F, x0 + .15, x1 - .15, low - .16, low, 0, out - .15, ROCK)
        LV.flat(m, rect(x0, x1, -out, 0), y - 1.0, ROCK)
        m.block(Frame((0, -out + .12, 0), (0, 1, 0)), -x1, -x0, y - 1.0, y, -.02, 0, ROCK)
    wall(m, F, 0, rect(CORNER, RIGHT, 9.0, 21.1), holes, .3, ROCK)
    wall(m, L, 0, rect(-1.45, 1.45, 9.0, 21.1), side, .3, ROCK)
    m.block(F, CORNER - .05, RIGHT, 21.1, 21.2, -.3, .07, LEAD)
    m.block(L, -1.45, 1.5, 21.1, 21.2, -.3, .07, LEAD)
    LV.flat(m, rect(CORNER, RIGHT, 0, 3.0), 21.05, LEAD)
    # The round tower with the stairs.
    c, w, end = (2.55, 4.0), 1.35, 5.0
    plan = Point(c).buffer(w, 10).union(rect(c[0], end, c[1] - w, c[1] + w))
    ring = np.array(shapely.geometry.polygon.orient(plan, 1.0).exterior.coords)
    for a, b in zip(ring[:-1], ring[1:]):
        P, l = between(a, b)
        n0, n1 = ((np.array([*(p - c), 0]) / w if p[0] < c[0] + .01 else P.n) for p in (a, b))
        low = 9.0 if P.n[1] < .1 else YARD
        m.quads([[(*a, low), (*b, low), (*b, 26.6), (*a, 26.6)]], [[n0, n1, n1, n0]], ROCK)
        m.quads([[(*a, 26.6), (*b, 26.6), (*(b + n1[:2] * .06), 26.7), (*(a + n0[:2] * .06), 26.7)]], [[n0, n1, n1, n0]], LEAD)
        for h in (27.0, 27.45):
            m.quads([[(*a, h), (*b, h), (*b, h + .035), (*a, h + .035)]], [[n0, n1, n1, n0]], IRON)
            m.quads([[(*b, h), (*a, h), (*a, h + .035), (*b, h + .035)]], [[-n1, -n0, -n0, -n1]], IRON)
    LV.flat(m, plan, 26.68, LEAD)
    m.lathe((*c, 0), [(.05, 26.6), (.03, 33.0), (0, 33.1)], 5, IRON)
    B = Frame((c[0], c[1] + w, 0), (0, 1, 0))
    for i in range(5):
        m.relief(B, rect(-.9, -.2, 13.4 + i * 2.6, 14.4 + i * 2.6), 0, .012, GLASS, sides=False)
    # The first block up to the deck on its roof, and its wall on the yard.
    deck = rect(LEFT, CORNER, .55, 10.5)
    LV.flat(m, deck, DECK, LEAD)
    rows = lambda F, l, ys, seed: [band(m, F, -l / 2 + .5, l / 2 - .5, max(int(round((l - 1) / 2.6)), 1), y, 1.55, luck=seed + i) for i, y in enumerate(ys)]
    K = Frame((0, 10.5, 0), (0, 1, 0))
    wall(m, K, 0, rect(-CORNER, 5.0, YARD - .3, 13.0), [band(m, K, -CORNER + 1.6, 4.6, 2, y, 1.55, luck=i, posts=False) for i, y in enumerate((6.6, 9.7))], .3, ROCK)
    m.block(K, -CORNER, 5.0, 13.0, 13.08, -.28, .05, LEAD)
    m.block(Frame((0, 10.25, 0), (0, -1, 0)), -5.0, CORNER, DECK, 13.05, -.02, 0, ROCK)
    party = Frame((LEFT, 5.3, 0), (-1, 0, 0))
    m.relief(party, rect(-5.2, 4.75, -1.0, 13.05), -.3, 0, ROCK, sides=False)
    m.relief(party, rect(4.75, 5.3, -1.0, 9.0), -.3, 0, ROCK, sides=False)
    m.block(Frame((LEFT + .3, 5.3, 0), (1, 0, 0)), -4.7, 5.2, DECK, 13.05, -.02, 0, ROCK)
    LV.flat(m, rect(LEFT, LEFT + .3, .55, 10.5), 13.05, LEAD)
    # The yard over the garage, with a roof of glass in it.
    LV.flat(m, rect(LEFT, CORNER, 10.5, 26.4), YARD, LEAD)
    volume(m, rect(-3.6, 1.6, 12.0, 17.5), YARD, 6.6, roof=GLASS)
    for x in np.arange(-3.6, 1.7, .65):
        m.block(Frame((x, 14.75, 0), (1, 0, 0)), -2.75, 2.75, 6.6, 6.68, -.03, .03, BLUE)
    LV.flat(m, rect(-3.6, 1.6, 12.0, 17.5), 6.61, GLASS)
    # The low part in the south, the wing in the north and the one at the back.
    volume(m, rect(LEFT - .2, -5.0, 10.0, 17.6), YARD - .3, 15.05, [((1, 0), lambda F, l: rows(F, l, (6.6, 9.7, 12.6), 1)), ((0, 1), lambda F, l: [])], rim=.3)
    levels = (6.6, 9.7, 13.2, 16.3, 19.3, 22.0)
    volume(m, rect(CORNER, RIGHT - .2, 2.95, 28.0), YARD - 1, TOP, [((-1, 0), lambda F, l: [band(m, F, -l / 2 + 2.0, l / 2 - 3.0, 7, y, 1.5, luck=i, posts=False) for i, y in enumerate(levels)]), ((0, 1), lambda F, l: [])], rim=.3)
    volume(m, rect(-8.9, CORNER, 26.4, 31.3), YARD - 3, TOP, [((0, -1), lambda F, l: rows(F, l, levels, 2)), ((0, 1), lambda F, l: rows(F, l, levels, 4)), ((1, 0), None)], rim=.3)
    volume(m, rect(CORNER, 5.2, 28.0, 32.4), 0, 26.4, [((0, -1), lambda F, l: [])], rim=.3)
    # Below the yard, down to the courts of the neighbours: the garage has walls of its own, which face inwards.
    whole = shapely.union_all([rect(LEFT, RIGHT, 0, 28.0), rect(-8.9, CORNER, 26.4, 31.3), rect(CORNER, 5.2, 28.0, 32.4)])
    ring = np.array(shapely.geometry.polygon.orient(whole.buffer(-.21, join_style="mitre"), 1.0).exterior.coords)
    for a, b in zip(ring[:-1], ring[1:]):
        P, l = between(a, b)
        if P.n[1] > -.5 or a[1] > 1:
            m.relief(P, rect(-l / 2, l / 2, -3.0, YARD + .3), -.2, 0, ROCK, sides=False)
    for a, b in (((CORNER, 5.5), (CORNER, 26.4)), ((CORNER, 26.4), (-8.9, 26.4))):
        balustrade(m, a, b, TOP + .35, .8)
    FS.chimney(m, 6.5, 16, TOP, TOP + 1.8)
    FS.garage(m, ROOM, BAYS, lambda x: rect(x - WIDE / 2, x + WIDE / 2, 0, HIGH), CEILING, (-.55, 3.35), (-3.2, 6.7), (3.35, 9.2), 5.6, BLUE, r + .4)
    room = shapely.union_all([rect(ROOM[0], ROOM[2], ROOM[1], ROOM[3]), rect(OPENING[0], OPENING[1], -3, r), *[rect(x - WIDE / 2, x + WIDE / 2, 0, 2) for x in BAYS]])
    return shapely.union_all([rect(LEFT, RIGHT, 0, 28.0), rect(-8.9, CORNER, 26.4, 31.3), rect(CORNER, 5.2, 28.0, 32.4)]).difference(room)


# --- All of them --------------------------------------------------------------------------------------------------------------

PLACES = {"caserne_dauphine": DAUPHINE}

FS.register("caserne_dauphine", DAUPHINE, shapely.union_all([rect(ROOM[0], ROOM[2], .6, ROOM[3] + .1), rect(OPENING[0] - INSIDE, OPENING[1] + INSIDE, -.02, 1.2)]), [[(OPENING[0] - .5, -.1), (OPENING[1] + .5, -.1)]], [])


def walks(name):
    """What stops a car or a person besides the houses. Quads in Lambert 93."""
    q = [[(OPENING[0], v, h), (OPENING[1], v, h), (OPENING[1], v, 15.0), (OPENING[0], v, 15.0)] for v, h in ((0.0, LINTEL), (INSIDE, HIGH * .8), (ROOM[1], HIGH * .8))]
    q.append([(ROOM[0], 0, CEILING), (ROOM[2], 0, CEILING), (ROOM[2], ROOM[3], CEILING), (ROOM[0], ROOM[3], CEILING)])
    x, y, angle, ground, _ = PLACES[name]
    c, s = math.cos(math.radians(angle)), math.sin(math.radians(angle))
    return np.array(q, float) @ np.array([[c, s, 0], [-s, c, 0], [0, 0, 1]]) + [x, y, ground]


def build(name, homes, survey, part=0):
    return placed(PLACES[name], globals()[name], homes, survey, part)
