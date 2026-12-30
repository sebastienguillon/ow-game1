"""Fire stations for bake.py, with their gates and doors open: one drives into the yard and into the garage.

Blanche (28 rue Blanche, 9th): A. L. Sauffroy, 1901-1907. A main building at the back of a yard, a house of five floors on the left with the clock, a small one with two slate
spires on the right, and a wall with a gate of green iron on the street. Measured in the street survey, the laser scan and photos of 1905 to 2022, without what came after 1984.
The trucks are cars of the game (scripts/paris/fire_stations.gd): whoever moves a bay here must move its space there.
Local coordinates (m): u along the street to the right of whoever looks at the station, v into the yard and away from the street (0: the main front), z up from the yard.
"""
import math

import numpy as np
import shapely
import shapely.affinity
from shapely.geometry import LineString, Point, Polygon, box

import louvre as LV
from churches import GOLD, SLATE, between, plane
from louvre import BRONZE, CLAY, PAINT
from monuments import ROSE, SCARLET, lettering
from monuments_south import AZURE, CONCRETE
from monuments_west import dressed, shell
from notre_dame import DARK, GLASS, IRON, LEAD, STONE, UP, WOOD, Frame, disc, wall
from palaces import FLAT, less, placed
from towers import ALUMINIUM

GREEN = BRONZE                              # the doors of the garage
GATE_GREEN, VINE = 32, 33                   # the gate, nearly black; leaves

LV.STYLES.update({
    # The sides that look on the small courts behind.
    "caserne": dict(pitch=3.8, floors=[(1.1, 2.7, "flat", "", 1, 1.3), (6.1, 2.5, "flat", "", 1, 1.4), (10.4, 2.6, "flat", "", 1, 1.4), (14.9, 1.9, "flat", "", 1, 1.0)],
        order=[], ledges=[(5.0, .5, .2), (14.1, .4, .15), (17.5, .8, .4)], rail=None),
    "caserne_low": dict(pitch=4.0, floors=[(1.1, 2.6, "flat", "", 1, 1.6)], order=[], ledges=[(5.5, .6, .25)], rail=None)})


# --- Tools --------------------------------------------------------------------------------------------------------------------

def segment(w, high, rise, x, y, n=8):
    """A window or a gateway under a flat arch."""
    if rise <= 0:
        return box(x - w / 2, y, x + w / 2, y + high)
    t = np.linspace(-1, 1, n + 1)
    r = (w * w / 4 + rise * rise) / (2 * rise)
    top = [(x - s * w / 2, y + high - r + math.sqrt(r * r - (s * w / 2) ** 2)) for s in t]
    return Polygon([(x - w / 2, y), (x + w / 2, y), *top])


def window(m, F, x, w, y, high, rise=0.0, z=0.0, leaves=2, shut=False, sill=True, key=True, deep=.34):
    """A white casement in a wall: a light over two or three leaves, or closed shutters. Returns the hole."""
    hole = segment(w, high, rise, x, y)
    if shut:
        m.relief(F, hole, z - .14, z - .12, PAINT, sides=False)
        for s in range(leaves):
            a = x - w / 2 + s * w / leaves
            q = [[(a + .07, h), (a + w / leaves - .07, h), (a + w / leaves - .07, h + .04), (a + .07, h + .04)] for h in np.arange(y + .12, y + high - rise - .12, .16)]
            m.quads(F.at(np.array(q), np.full((len(q), 4), z - .115)), np.tile(F.n, (len(q), 1)), STONE)
    else:
        light = y + high * .68
        cut = [box(x - w, light - .05, x + w, light + .05)] + [box(x - w / 2 + s * w / leaves - .05, y, x - w / 2 + s * w / leaves + .05, y + high) for s in range(1, leaves)]
        cut += [box(x - w, h - .02, x + w, h + .02) for h in (y + high * .34,)]
        bars = shapely.union_all([hole.difference(hole.buffer(-.075, join_style="mitre")), *cut]).intersection(hole)
        m.relief(F, bars, z - deep, z - deep + .05, PAINT)
        m.relief(F, hole, z - deep - .01, z - deep, GLASS, sides=False)
    if sill:
        m.block(F, x - w / 2 - .12, x + w / 2 + .12, y - .16, y, z - .1, z + .12)
    if key:
        k = y + high
        m.relief(F, Polygon([(x - .13, k - .06), (x + .13, k - .06), (x + .2, k + .4), (x - .2, k + .4)]), z, z + .08)
    return hole


def balcony(m, F, x, w, y, z=0.0):
    """A low railing of cast iron before a window."""
    m.block(F, x - w / 2 - .05, x + w / 2 + .05, y + .78, y + .82, z + .1, z + .14, IRON)
    m.block(F, x - w / 2 - .05, x + w / 2 + .05, y + .06, y + .09, z + .1, z + .13, IRON)
    n = max(int(w / .13), 3)
    for i in range(n + 1):
        c = x - w / 2 + i * w / n
        m.block(F, c - .012, c + .012, y + .09, y + .78, z + .11, z + .13, IRON)
    m.relief(F, shapely.union_all([disc(x + s * w * .25, y + .43, .13, 3).difference(disc(x + s * w * .25, y + .43, .10, 3)) for s in (-1, 0, 1)]), z + .12, z + .14, IRON)


def rough(m, F, x0, x1, y0, y1, z, out=.10, row=.50):
    """A pier of rough stone: courses with deep joints."""
    n = max(int(round((y1 - y0) / row)), 1)
    h = (y1 - y0) / n
    for i in range(n):
        m.block(F, x0, x1, y0 + i * h + .025, y0 + (i + 1) * h - .025, z, z + out)


def chimney(m, u, v, low, top, wide=1.5, thick=.6):
    c = box(u - wide / 2, v - thick / 2, u + wide / 2, v + thick / 2)
    for (a, b), n in zip(zip(list(c.exterior.coords)[:-1], list(c.exterior.coords)[1:]), range(4)):
        F, l = between(b, a) if not c.exterior.is_ccw else between(a, b)
        m.block(F, -l / 2, l / 2, low, top, -.02, 0, PAINT)
        m.block(F, -l / 2 - .06, l / 2 + .06, top - .18, top, -.02, .06, STONE)
    LV.flat(m, c, top, STONE)
    for i in range(3):
        m.lathe((u + (i - 1) * wide * .3, v, 0), [(.13, top), (.10, top + .55), (.08, top + .55)], 6, CLAY)


def leafage(m, points, thick, many, seed):
    """A vine along a line: leaves of 15 cm, seen from both sides."""
    luck = np.random.default_rng(seed)
    line = np.array(points, float)
    l = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(line, axis=0), axis=1))])
    t = luck.uniform(0, l[-1], many)
    clump = .55 + .45 * np.sin(t * 2.3 + seed) * np.sin(t * .9)
    c = np.stack([np.interp(t, l, line[:, k]) for k in range(3)], axis=1) + luck.normal(0, 1, (many, 3)) * np.array(thick) * clump[:, None]
    a = luck.normal(0, 1, (many, 3))
    a /= np.linalg.norm(a, axis=1)[:, None]
    n = luck.normal(0, .6, (many, 3)) + [0, -.5, .8]
    n /= np.linalg.norm(n, axis=1)[:, None]
    a = np.cross(n, a)
    a /= np.linalg.norm(a, axis=1)[:, None]
    b = np.cross(n, a)
    s = luck.uniform(.055, .095, (many, 1))
    q = np.stack([c - a * s, c - b * s * .8, c + a * s * 1.3, c + b * s * .8], axis=1)
    m.quads(q, n, VINE)
    m.quads(q[:, ::-1], n, VINE)


def stem(m, points, r, finish=WOOD):
    for a, b in zip(points[:-1], points[1:]):
        a, b = np.array(a, float), np.array(b, float)
        d = (b - a) / np.linalg.norm(b - a)
        s = np.cross(d, [.31, .87, .38])
        s /= np.linalg.norm(s)
        t = np.cross(d, s)
        w = np.arange(6) * math.pi / 2.5
        ring = np.cos(w)[:, None] * s + np.sin(w)[:, None] * t
        m.quads(np.stack([a + ring[:-1] * r, a + ring[1:] * r, b + ring[1:] * r, b + ring[:-1] * r], axis=1), (ring[:-1] + ring[1:]) / 2, finish)


DIGITS = {"2": [[(0, 8), (1, 10), (5, 10), (6, 8), (0, 0), (6, 0)]], "4": [[(5, 0), (5, 10), (0, 3), (6, 3)]], "6": [[(5, 10), (0, 5), (0, 1), (1, 0), (5, 0), (6, 1), (6, 4), (5, 5), (0, 5)]],
    "8": [[(1, 5), (0, 6), (0, 9), (1, 10), (5, 10), (6, 9), (6, 6), (5, 5), (1, 5), (0, 4), (0, 1), (1, 0), (5, 0), (6, 1), (6, 4), (5, 5)]], "F": [[(6, 10), (0, 10), (0, 0)], [(0, 5), (5, 5)]]}


def strokes(m, word, x, y, z, high, finish, F, pitch=9.5):
    """As monuments.lettering, for what it lacks."""
    for i, c in enumerate(word):
        for path in DIGITS.get(c, []):
            m.relief(F, LineString((np.array(path) + [(i - (len(word) - 1) / 2) * pitch - 3, 0]) * high * .1 + [x, y]).buffer(high * .063, cap_style="square", join_style="mitre"), z, z + .01, finish, sides=False)


def number(m, F, x, y, z, word):
    m.block(F, x - .2, x + .2, y - .12, y + .12, z, z + .02, AZURE)
    strokes(m, word, x, y - .07, z + .02, .14, PAINT, F)


# --- Caserne Blanche ----------------------------------------------------------------------------------------------------------

BAYS = (-2.47, 1.25, 5.0, 8.70, 12.45)      # the middles of the gateways of the garage
WIDE, CROWN = 2.78, 4.2                     # how wide and high they are
ROOM = (-4.75, .75, 14.75, 13.6)            # the garage behind them
CEILING = 4.75
SIDE = (-7.2, 16.9)                         # a door on either side of them
PIERS = (-4.45, -.70, 3.10, 6.87, 10.70, 14.30)
WALL = 19.36                                # the wall on the street stands that far before the main front
HINGES = (2.51, 6.23)
GATE = 17.7


def arms(m, F, x, y, z):
    """The arms of Paris: a ship on a shield under a crown of towers, between branches of oak and laurel."""
    shield = Polygon([(x - .75, y + .9), (x + .75, y + .9), (x + .75, y - .45), (x + .45, y - .85), (x, y - 1.05), (x - .45, y - .85), (x - .75, y - .45)])
    m.relief(F, shield, z, z + .16)
    m.relief(F, shield.difference(shield.buffer(-.07)), z + .16, z + .2)
    hull = Polygon([(x - .5, y - .28), (x + .5, y - .28), (x + .62, y - .02), (x + .42, y - .08), (x - .42, y - .08), (x - .62, y - .02)])
    sail = [Polygon([(x + d - .16, y + .02), (x + d + .16, y + .02), (x + d + .2, y + .42), (x + d - .2, y + .42)]) for d in (-.32, .04, .38)]
    m.relief(F, shapely.union_all([hull, *sail, *[LineString([(x - .6, y - h), (x + .6, y - h)]).buffer(.03) for h in (.42, .56)]]), z + .16, z + .23)
    m.block(F, x - .74, x + .74, y + .58, y + .62, z + .16, z + .2)
    for i in range(5):
        c = x + (i - 2) * .3
        m.block(F, c - .13, c + .13, y + .95, y + 1.5 + (.12 if i == 2 else 0), z, z + .24)
        m.block(F, c - .17, c + .17, y + 1.42, y + 1.5, z, z + .28)
    for s in (-1, 1):
        a = np.linspace(-1.25, .75, 15)
        c = np.column_stack([x + s * 1.12 * np.cos(a), y - .1 + 1.12 * np.sin(a)])
        for k, (r, t) in enumerate(((0, .13), (.13, .1), (-.12, .1))):
            m.buds(F.at(c + (c - [x, y - .1]) * r + [0, k * .04], np.full(len(c), z + .1)), (.10, .10, t))
        for cx, cy, r in ((1.75, 1.25, .34), (1.75, -.85, .40), (2.1, .3, .26)):
            m.relief(F, disc(x + s * cx, y + cy, r, 4).difference(disc(x + s * cx, y + cy, r * .62, 4)), z, z + .2)
            m.relief(F, disc(x + s * cx, y + cy, r * .3, 3), z, z + .24)
        m.relief(F, LineString([(x + s * 1.5, y + 1.0), (x + s * 2.2, y + .3), (x + s * 1.65, y - .5)]).buffer(.09), z, z + .15)


def garage_door(m, F, x):
    """The gateway: a fixed light of green iron under its arch, and four leaves folded back against the walls inside."""
    hole = segment(WIDE, CROWN, .42, x, 0)
    top = hole.intersection(box(x - 3, 3.55, x + 3, 9))
    bars = shapely.union_all([top.difference(top.buffer(-.08, join_style="mitre")), *[box(x + d - .035, 3.5, x + d + .035, 9) for d in (-.7, 0, .7)]]).intersection(top)
    m.relief(F, bars, -.52, -.44, GREEN, back=True)
    m.block(F, x - WIDE / 2, x + WIDE / 2, 3.44, 3.56, -.56, -.4, GREEN)
    for s in (-1, 1):
        # Each pair of leaves stands along the side of the bay, one behind the other.
        for k in (0, 1):
            G = Frame((x + s * (WIDE / 2 + .10 + k * .07), .80 + .36, 0), (-s, 0, 0))
            leaf = box(-.34, .03, .34, 3.42)
            m.relief(G, leaf, -.05, 0, GREEN, back=True)
            if k == 0:
                m.relief(G, shapely.union_all([box(-.25, 1.75 + h, .25, 2.2 + h) for h in (0, .52, 1.04)]), 0, .006, GLASS, sides=False)
                m.relief(G, box(-.25, .25, .25, 1.45).difference(box(-.2, .3, .2, 1.4)), 0, .02, GREEN)
    return hole


def closed_door(m, F, x, w, high):
    """The green doors on either side of the garage: panels below, glass above."""
    hole = segment(w, high, .25, x, 0)
    m.relief(F, hole, -.36, -.34, GREEN, sides=False)
    panes = [box(x + s * (w / 4) - w * .19, h, x + s * (w / 4) + w * .19, h + .5) for s in (-1, 1) for h in (1.5, 2.08)] + [box(x - w * .42, high - .95, x + w * .42, high - .4)]
    m.relief(F, shapely.union_all(panes), -.34, -.335, GLASS, sides=False)
    for s in (-1, 1):
        p = box(x + s * (w / 4) - w * .19, .25, x + s * (w / 4) + w * .19, 1.3)
        m.relief(F, p.difference(p.buffer(-.06, join_style="mitre")), -.34, -.31, GREEN)
    m.block(F, x - .02, x + .02, 0, high - 1.0, -.34, -.30, GREEN)
    m.block(F, x - w / 2, x + w / 2, high - 1.08, high - .97, -.34, -.28, GREEN)
    return hole


def main_front(m):
    """The front towards the yard: seven bays in the middle, two further back on the left, two that stand out on the right."""
    F = Frame((0, 0, 0), (0, -1, 0))
    top = 17.6
    luck = [0, 3, 8, 10, 15]                                    # windows with their shutters closed
    # The garage and what is above it.
    holes, n = [], 0
    for x in BAYS:
        holes.append(garage_door(m, F, x))
        k = CROWN
        m.relief(F, Polygon([(x - .17, k), (x + .17, k), (x + .27, k + .62), (x - .27, k + .62)]), 0, .14)
    for x in SIDE:
        holes.append(closed_door(m, F, x, 2.0, 4.1))
    for x in (*BAYS, *SIDE):
        edge = x in SIDE
        holes.append(window(m, F, x, 1.95 if edge else 1.6, 6.15, 2.6, 0, 0, 3, n in luck))
        holes.append(window(m, F, x, 2.1 if edge else 1.62, 10.5, 2.75, .62 if edge else .26, 0, 3, n + 7 in luck))
        holes.append(window(m, F, x, .98, 14.95, 1.95, 0, 0, 2, n + 14 in luck, key=False))
        m.relief(F, box(x - .72, 9.25, x + .72, 10.1), 0, .05)
        n += 1
    wall(m, F, 0, box(-8.67, -1.5, 18.86, top + .9), holes, .42)
    for i, x in enumerate(PIERS):
        outer = i in (0, 1, 4, 5)
        out = .24 if outer else .14
        rough(m, F, x - .55, x + .55, .75, 4.85, 0, .14)
        m.block(F, x - .60, x + .60, -1.0, .75, 0, .20)
        m.block(F, x - .50, x + .50, 5.8, 14.0, 0, out - .035)
        for y in np.linspace(5.8, 14.0, 14)[:-1]:               # its courses
            m.block(F, x - .52, x + .52, y + .015, y + .616, out - .04, out)
        if outer:
            m.block(F, x - .62, x + .62, 5.72, 6.05, 0, .62)
            m.relief(F, Polygon([(x - .5, 6.05), (x + .5, 6.05), (x + .3, 6.75), (x + .34, 7.0), (x - .34, 7.0), (x - .3, 6.75)]), .2, .5)
            m.buds(F.at([[x - .3, 6.75], [x + .3, 6.75], [x, 6.45]], .5), (.13, .13, .07))
            lettering(m, "R", x + .09, 6.33, .51, .30, STONE, F)          # République Française
            strokes(m, "F", x - .03, 6.36, .50, .30, STONE, F)
            m.block(F, x - .50, x + .50, 14.7, top - .1, 0, .16)
            for y in np.arange(15.1, 17.0, .2):                 # leaves and fruit hanging down
                w = .12 + .09 * math.sin((y - 15.0) / 2.0 * math.pi)
                m.buds(F.at([[x - w * .8, y], [x + w * .8, y + .06], [x, y + .1]], .2), (.12, .13, .10))
    for word, x in (("LIBERTE", BAYS[1]), ("EGALITE", BAYS[2]), (" RATERNITE", BAYS[3])):
        lettering(m, word, x, 13.62, .012, .27, ROSE, F)
    strokes(m, "F         ", BAYS[3], 13.62, .04, .27, ROSE, F)
    for a, b, z in ((-8.67, 18.86, 0),):
        m.ledge(F, a, b, 5.0, .75, z, .42)
        m.ledge(F, a, b, 14.05, .62, z, .30)
        m.ledge(F, a, b, top - .05, .85, z, .62)
        m.block(F, a, b, top + .8, top + 1.35, z - .5, z - .02)
    for x in (*PIERS[:2], *PIERS[4:]):
        m.block(F, x - .62, x + .62, top + .8, top + 1.42, -.5, .1)
    # The round gable.
    half, rise, y0 = 4.85, 3.45, top + .55
    whole = segment(2 * half, rise, rise - .001, BAYS[2], y0, 28)
    inner = segment(2 * half - 1.0, rise - .52, rise - .521, BAYS[2], y0, 28)
    m.relief(F, whole, -.8, .05, back=True)
    m.relief(F, whole.difference(inner), .05, .48)
    m.relief(F, whole.difference(segment(2 * half - .4, rise - .2, rise - .201, BAYS[2], y0, 28)), .48, .66)
    m.block(F, BAYS[2] - half - .1, BAYS[2] + half + .1, y0 - .12, y0 + .2, 0, .72)
    arms(m, F, BAYS[2], y0 + 1.55, .05)
    for s in (-1, 1):
        t = Polygon([(BAYS[2] + s * 2.7, y0 + .55), (BAYS[2] + s * 3.75, y0 + .55), (BAYS[2] + s * 2.7, y0 + 1.6)])
        m.relief(F, t.difference(t.buffer(-.09)), .05, .12)
    # On the left, further back.
    G = F.moved(z=-.02)
    holes = []
    for x in (-15.2, -11.2):
        holes += [window(m, G, x, 1.3, 1.1, 2.8, .2), window(m, G, x, 1.4, 6.15, 2.5), window(m, G, x, 1.4, 10.5, 2.7, .24), window(m, G, x, .98, 14.95, 1.95, key=False)]
    wall(m, G, 0, box(-18.86, -1.5, -8.67, top), holes, .42)
    m.ledge(G, -18.86, -8.67, 5.0, .75, 0, .35)
    m.ledge(G, -18.86, -8.67, 14.05, .55, 0, .22)
    m.ledge(G, -18.86, -8.5, top - .1, .85, 0, .5)
    # On the right, further forward, with its left side.
    G = F.moved(z=1.05)
    holes = []
    for i, x in enumerate((21.1, 24.5)):
        holes += [window(m, G, x, 1.15, 1.1, 2.85, .18), window(m, G, x, 1.2, 6.1, 2.4), window(m, G, x, 1.28, 10.4, 2.75, .22, shut=i == 0), window(m, G, x, .95, 14.95, 1.75, key=False)]
    wall(m, G, 0, box(18.86, -1.5, 26.6, top), holes, .42)
    side = Frame((18.86, -.5, 0), (-1, 0, 0))
    m.block(side, -.55, .55, -1.5, top, -.3, 0)
    for y, thick, out in ((0, .7, .08), (5.0, .75, .42), (14.05, .55, .25), (top - .1, .85, .6)):
        m.ledge(G, 18.86 - out * .8, 26.6, y, thick, 0, out)
        m.ledge(side, -.55, .55 + out * .8, y, thick, 0, out)
    m.block(G, 18.8, 26.6, top + .7, top + 1.25, -.4, 0)
    m.block(side, -.55, .55, top + .7, top + 1.25, -.4, .06)
    for x in (21.1, 24.5):
        dormer(m, G, x, top + 1.1)


def dormer(m, F, x, y, z=-1.0):
    """A window in the slates, under a small gable."""
    m.relief(F, box(x - .68, y, x + .68, y + 1.7), z - 1.6, z, SLATE)
    m.relief(F, box(x - .68, y, x + .68, y + 1.7).difference(box(x - .45, y + .25, x + .45, y + 1.5)), z, z + .06, PAINT)
    m.relief(F, box(x - .45, y + .25, x + .45, y + 1.5), z, z + .01, GLASS, sides=False)
    m.block(F, x - .03, x + .03, y + .25, y + 1.5, z, z + .05, PAINT)
    m.relief(F, Polygon([(x - .85, y + 1.7), (x + .85, y + 1.7), (x, y + 2.25)]), z - 1.9, z + .15, LEAD)


def spire(m, shape, eave, top, ridge=.0, over=.25):
    """A steep roof of slates over a rectangle, up to a point or a short ridge along u."""
    u0, v0, u1, v1 = shape
    u0, v0, u1, v1 = u0 - over, v0 - over, u1 + over, v1 + over
    c, d = (u0 + u1) / 2, (v0 + v1) / 2
    a, b = (c - ridge / 2, d), (c + ridge / 2, d)
    plane(m, [(u0, v0, eave), (u1, v0, eave), (*b, top), (*a, top)] if ridge else [(u0, v0, eave), (u1, v0, eave), (c, d, top)], SLATE)
    plane(m, [(u0, v1, eave), (u1, v1, eave), (*b, top), (*a, top)] if ridge else [(u0, v1, eave), (u1, v1, eave), (c, d, top)], SLATE)
    plane(m, [(u0, v0, eave), (u0, v1, eave), (*a, top)], SLATE)
    plane(m, [(u1, v0, eave), (u1, v1, eave), (*b, top)], SLATE)
    for p in {a, b}:
        m.lathe((*p, 0), [(.12, top - .25), (.10, top + .1), (.03, top + .3), (.02, top + 1.0), (0, top + 1.05)], 6, LEAD)


TOWER = (26.45, -4.52, 31.06, .1)


def tower(m):
    """The square tower at the right end, with round windows under its roof."""
    u0, v0, u1, v1 = TOWER
    top = 17.7
    for a, b, eyes in (((u0, v0), (u1, v0), 0), ((u0, v1), (u0, v0), 1), ((u1, v0), (u1, v1), 2)):
        F, l = between(a, b)
        holes = []
        x = 0 if eyes != 1 else .55                             # the yard only sees the front part of this side
        eye = shapely.affinity.scale(disc(x, 15.75, .55, 6), 1.15, 1)
        m.relief(F, eye.buffer(.28).difference(eye), 0, .10)
        m.relief(F, eye, -.32, -.3, GLASS, sides=False)
        m.relief(F, shapely.union_all([box(x - .03, 15, x + .03, 16.5), box(x - 1, 15.72, x + 1, 15.78)]).intersection(eye), -.3, -.26, PAINT)
        holes.append(eye)
        for y in (6.9, 11.0):
            holes.append(window(m, F, x, .62, y, 1.35, 0, 0, 1, key=False))
        if eyes == 1:
            holes.append(segment(1.0, 2.6, .15, x, 0))
            m.relief(F, holes[-1], -.3, -.28, GREEN, sides=False)
        wall(m, F, 0, box(-l / 2, -1.5, l / 2, top), holes, .4)
        m.block(F, -l / 2 - .05, l / 2 + .05, -1.5, .75, 0, .1)
        for y, thick, out in ((5.0, .75, .3), (14.05, .5, .22), (top - .2, .85, .5)):
            m.ledge(F, -l / 2 - out * .8, l / 2 + out * .8, y, thick, 0, out)
        m.block(F, -l / 2 - .05, l / 2 + .05, top + .6, top + 1.2, -.4, .05)
    LV.flat(m, box(*TOWER), top + 1.1, LEAD)
    spire(m, TOWER, top + 1.1, 24.0, 1.1, -.42)


def garage(m, room, bays, arch, ceiling, piers, doors, pole, columns=8.2, finish=GREEN, thick=.40):
    """The room behind the gateways: whitewashed, with beams, lamps, and what hangs on the walls of a fire station. room: (u0, v0, u1, v1), arch(x): the outline of the
    gateway at x, piers: where the beams run, doors: in the wall at the back, pole: the place of the one they slide down, columns: how deep the row of columns stands."""
    u0, v0, u1, v1 = room
    F = Frame((0, 0, 0), (0, -1, 0))
    # Its four walls, seen from inside.
    inside = Frame((0, v0, 0), (0, 1, 0))                       # x runs to the left here
    holes = [shapely.affinity.scale(arch(x), -1, 1, origin=(0, 0)) for x in bays]
    m.relief(inside, box(-u1, -.6, -u0, ceiling).difference(shapely.union_all(holes)), 0, 0, PAINT, sides=False)
    for x in bays:                                              # what joins the wall outside and this one
        h = arch(x)
        c = np.array(h.exterior.coords)
        for a, b in zip(c[:-1], c[1:]):
            if max(a[1], b[1]) < .01:
                continue
            d = (b - a) / np.linalg.norm(b - a)
            n = -(d[1] * F.r - d[0] * UP) if h.exterior.is_ccw else d[1] * F.r - d[0] * UP
            m.quads([[F.at(a, -thick), F.at(b, -thick), F.at(b, -v0), F.at(a, -v0)]], [n], STONE)
    back = Frame((0, v1, 0), (0, -1, 0))
    left, right = Frame((u0, (v0 + v1) / 2, 0), (1, 0, 0)), Frame((u1, (v0 + v1) / 2, 0), (-1, 0, 0))
    w = (v1 - v0) / 2
    m.relief(back, box(u0, -.6, u1, ceiling), 0, 0, PAINT, sides=False)
    for G in (left, right):
        m.relief(G, box(-w, -.6, w, ceiling), 0, 0, PAINT, sides=False)
        m.relief(G, box(-w, -.6, w, 1.35), 0, .02, CONCRETE)
        m.block(G, -w, w, 1.35, 1.45, 0, .03, SCARLET)
    m.relief(back, box(u0, -.6, u1, 1.35), 0, .02, CONCRETE)
    m.block(back, u0, u1, 1.35, 1.45, 0, .03, SCARLET)
    q = [(u0, v0, ceiling), (u1, v0, ceiling), (u1, v1, ceiling), (u0, v1, ceiling)]
    m.quads([q], [-UP], PAINT)
    for x in piers:                                        # beams from the front to the back, on a row of iron columns
        for s in (-1, 1):
            G = Frame((x + s * .15, (v0 + v1) / 2, 0), (s, 0, 0))
            m.relief(G, box(-w, ceiling - .4, w, ceiling), 0, 0, PAINT, sides=False)
        m.quads([[(x - .15, v0, ceiling - .4), (x + .15, v0, ceiling - .4), (x + .15, v1, ceiling - .4), (x - .15, v1, ceiling - .4)]], [-UP], PAINT)
        m.lathe((x, columns, 0), [(.16, 0), (.16, .25), (.09, .35), (.08, ceiling - .7), (.17, ceiling - .45), (.17, ceiling - .4)], 10, finish)
    for x in bays:
        for y in np.arange(max(3.4, v0 + 1.5), v1 - 2, 3.6):                              # lamps in enamel shades
            m.lathe((x, y, 0), [(.02, ceiling - .55), (.02, ceiling)], 5, IRON)
            m.lathe((x, y, 0), [(.30, ceiling - .82), (.12, ceiling - .60), (.04, ceiling - .55)], 12, finish)
            m.lathe((x, y, 0), [(0, ceiling - .88), (.09, ceiling - .84), (.10, ceiling - .76)], 8, PAINT)
    # The pole one slides down, from a hole in the ceiling.
    at = (*pole, 0)
    m.lathe(at, [(.045, 0), (.045, ceiling)], 10, GOLD)
    m.lathe(at, [(.55, .10), (.5, .14), (.0, .14)], 14, SCARLET)
    m.lathe(at, [(.62, ceiling - .06), (.62, ceiling - .02), (.55, ceiling - .02)], 16, GOLD)
    # The wall at the back: jackets with helmets over them, a door, hoses on racks.
    for x in np.arange(u0 + .8, u1 - .6, .42):
        if min(abs(x - e) for e in doors) < 1.15:
            continue
        m.lathe(back.at([x, 0], .16), [(.0, 1.02), (.17, 1.0), (.18, 1.3), (.17, 1.62), (.06, 1.74)], 7, DARK, wide=(1, .6), along=back.n)
        m.block(back, x - .17, x + .17, 1.22, 1.26, .05, .27, ALUMINIUM)
        m.lathe(back.at([x, 0], .17), [(.17, 1.90), (.13, 1.93), (.12, 2.03), (.06, 2.10), (.0, 2.12)], 9, ALUMINIUM)
    m.block(back, u0 + .4, u1 - .4, 1.84, 1.89, 0, .36, WOOD)
    for x in doors:
        m.block(back, x - .85, x + .85, 0, 2.5, 0, .05, finish)
        m.relief(back, shapely.union_all([box(x + s * .42 - .3, 1.3, x + s * .42 + .3, 2.2) for s in (-1, 1)]), .05, .055, GLASS, sides=False)
        m.block(back, x - .95, x + .95, 2.5, 2.62, 0, .08, finish)
    for G, s in ((left, 1), (right, -1)):
        for i in range(4):                                      # hoses, rolled up
            x = -3.2 + i * .75
            for y in (2.0, 2.75, 3.5):
                m.relief(G, disc(x, y, .30, 5).difference(disc(x, y, .10, 4)), .02, .12, (ROSE, SCARLET, PAINT)[(i + int(y)) % 3])
        m.block(G, -3.7, -.5, 1.64, 1.70, 0, .2, WOOD)
        m.lathe(G.at([1.0, 0], .16), [(0, .55), (.10, .56), (.10, 1.1), (.04, 1.2), (.04, 1.28), (0, 1.29)], 9, SCARLET)
        # A ladder on hooks.
        for y in (2.55, 3.0):
            m.block(G, 1.4, min(5.6, w - .3), y, y + .07, .12, .2, ALUMINIUM)
        for x in np.arange(1.6, min(5.6, w - .3), .33):
            m.block(G, x, x + .035, 2.6, 3.0, .14, .18, ALUMINIUM)


def high_house(m, shape):
    """The house on the left: five floors, with the clock over the door to the yard."""
    top = 18.0
    floors = ((5.65, 2.05, .2), (9.15, 2.0, .2), (12.65, 1.95, 0), (15.85, 1.75, 0))
    hull = shape.minimum_rotated_rectangle
    u0, v0, u1, v1 = shape.bounds
    for a, b, bays, kind in (((u0, v0), (u1, v0), 5, "street"), ((u1, v0), (u1, v1), 3, "yard"), ((u1, v1), (u0, v1), 4, "back"), ((u0, v1), (u0, v0), 0, "party")):
        F, l = between(a, b)
        holes = []
        step = (l - 1.6) / max(bays, 1)
        for i in range(bays):
            x = -l / 2 + .8 + (i + .5) * step
            for k, (y, high, rise) in enumerate(floors):
                holes.append(window(m, F, x, 1.12, y, high, rise, 0, 2, (i * 5 + k * 3) % 11 == 4 and kind != "yard", key=False))
                if (i != 1 or kind != "yard") and kind != "back":
                    balcony(m, F, x, 1.12, y)
                if k == 2:
                    m.block(F, x - .82, x + .82, y + high, y + high + .32, 0, .10)
                if 0 < k < 3:                                    # the apron under the sill and the keystone of the window below
                    m.block(F, x - .74, x + .74, y - .55, y - .16, 0, .09)
                    m.relief(F, Polygon([(x - .16, y - 1.38), (x + .16, y - 1.38), (x + .3, y - .55), (x - .3, y - .55)]), 0, .13)
            if kind == "street":
                holes.append(window(m, F, x, 1.25, 1.35, 2.35, .3, 0, 2))
                m.relief(F, shapely.union_all([box(x + d - .012, 1.35, x + d + .012, 3.5) for d in np.arange(-.55, .56, .11)]), -.12, -.10, IRON)
            elif kind == "back":
                holes.append(window(m, F, x, 1.15, 1.35, 2.2, .2, 0, 2))
        if kind == "yard":
            for x in (-l / 2 + .8 + .5 * step, -l / 2 + .8 + 2.5 * step):
                hole = segment(1.75, 3.35, .5, x, .15)
                holes.append(hole)
                m.relief(F, hole, -.3, -.28, PAINT, sides=False)
                m.relief(F, shapely.union_all([box(x + s * .4 - .3, y, x + s * .4 + .3, y + h) for s in (-1, 1) for y, h in ((1.35, .55), (1.97, .5), (2.62, .35))]), -.28, -.275, GLASS, sides=False)
            hole = segment(1.0, 2.75, .12, 0, .15)
            holes.append(hole)
            m.relief(F, hole, -.3, -.28, PAINT, sides=False)
            m.relief(F, shapely.union_all([box(-.34, 1.3, -.03, 2.6), box(.03, 1.3, .34, 2.6)]), -.28, -.275, GLASS, sides=False)
            # The clock, in a wreath under the arch of the ledge.
            m.relief(F, disc(0, 3.82, .92, 8), 0, .12)
            m.relief(F, disc(0, 3.82, .62, 10).difference(disc(0, 3.82, .52, 10)), .12, .24)
            m.relief(F, disc(0, 3.82, .52, 10), .12, .14, PAINT, sides=False)
            for h in range(12):
                t = h * math.pi / 6
                d = np.array([math.sin(t), math.cos(t)])
                m.relief(F, LineString([d * .40 + [0, 3.82], d * .48 + [0, 3.82]]).buffer(.018), .14, .146, DARK, sides=False)
            for t, r in ((5.35, .26), (.95, .38)):
                m.relief(F, LineString([(0, 3.82), (r * math.sin(t), 3.82 + r * math.cos(t))]).buffer(.02), .146, .152, DARK, sides=False)
            t = np.arange(18) * math.pi / 9
            m.buds(F.at(np.column_stack([.76 * np.cos(t), 3.82 + .76 * np.sin(t)]), .16), (.09, .09, .08))
            arch = Point(0, 3.95).buffer(1.35, quad_segs=10).difference(Point(0, 3.95).buffer(1.05, quad_segs=10)).intersection(box(-3, 4.4, 3, 9))
            m.relief(F, arch, 0, .38)
            m.ledge(F, -l / 2 - .3, -1.24, 4.4, .55, 0, .38)
            m.ledge(F, 1.24, l / 2 + .3, 4.4, .55, 0, .38)
            m.block(F, l / 2 - 1.55, l / 2 - .75, 1.1, 2.7, 0, .04, DARK)                         # those who died in fires
            for y in np.arange(1.25, 2.45, .11):
                m.block(F, l / 2 - 1.42, l / 2 - .88, y, y + .035, .04, .044, GOLD)
        elif kind != "party":
            m.ledge(F, -l / 2 - .3, l / 2 + .3, 4.4, .55, 0, .38)
        wall(m, F, 0, box(-l / 2, -1.5, l / 2, top), holes, .36)
        m.block(F, -l / 2 - .06, l / 2 + .06, -1.5, .95, 0, .06) if kind in ("back", "party") else None
        if kind != "party":
            m.ledge(F, -l / 2 - .4, l / 2 + .4, 14.75, .5, 0, .42)
        m.ledge(F, -l / 2 - .3, l / 2 + .3, top - .4, .5, 0, .35)
    LV.roof(m, hull, [(.3, top + .15), (4.2, top + 1.45)], top)
    for u, v in ((-17.5, -15.0), (-13.0, -12.2), (-9.4, -15.4), (-15.5, -9.6)):
        chimney(m, u, v, top + .2, top + 3.2, 1.7)


def low_house(m, shape):
    """The house on the right: three floors under slates, with two spires towards the yard, and a low part before them."""
    u0, v0, u1, v1 = 29.9, -20.15, 43.0, -8.5
    low, top = 27.4, 13.0
    floors = ((5.0, 2.0), (9.3, 2.0))
    for a, b, bays, kind in (((u0, v0), (u1, v0), 4, "street"), ((u0, v1), (u0, v0), 3, "yard"), ((u1, v1), (u0, v1), 4, "back")):
        F, l = between(a, b)
        holes, step = [], (l - 1.4) / bays
        for i in range(bays):
            x = -l / 2 + .7 + (i + .5) * step
            for k, (y, high) in enumerate(floors):
                y = y + (1.9 if kind == "yard" and k == 0 else 0) + (.6 if kind == "yard" and k else 0)
                holes.append(window(m, F, x, 1.0, y, high if kind != "yard" or k else 1.3, .15 if k == 0 else 0, 0, 2, (i + k) % 4 == 1, key=False))
                m.block(F, x - .68, x + .68, y + (high if kind != "yard" or k else 1.3) + .02, y + (high if kind != "yard" or k else 1.3) + .3, 0, .09)
                if kind == "street":
                    balcony(m, F, x, 1.0, y)
            if kind != "yard":
                holes.append(window(m, F, x, 1.05, 1.3, 2.2, .15, 0, 2, key=False))
        wall(m, F, 0, box(-l / 2, -1.5, l / 2, top), holes, .34)
        m.ledge(F, -l / 2 - .3, l / 2 + .3, top - .6, .7, 0, .45)
        for x in np.arange(-l / 2 + .2, l / 2, .42):             # small brackets under the gutter
            m.block(F, x - .07, x + .07, top - .75, top - .45, 0, .3)
        if kind != "yard":
            m.ledge(F, -l / 2 - .2, l / 2 + .2, 4.1, .4, 0, .25)
        for i in range(bays):
            if kind != "yard" or i == 1:
                dormer(m, F, -l / 2 + .7 + (i + .5) * step, top + .4, -.75)
    LV.roof(m, box(u0, v0, u1, v1), [(.3, top + .1), (1.9, top + 2.9), (4.5, top + 3.5)], top)
    for v in (v0 + 1.75, v1 - 1.75):
        spire(m, (u0, v - 1.75, u0 + 3.5, v + 1.75), top + .05, top + 5.2, 0, .12)
        dormer(m, Frame((u0, v, 0), (-1, 0, 0)), 0, top + .5, -.35)
    # The low part, with its glass doors under a roof of zinc.
    F, l = between((low, v1), (low, v0))
    holes = []
    for i, x in enumerate((-3.6, 0, 3.6)):
        holes.append(window(m, F, x, 1.3, .15 if i == 1 else 1.05, 3.0 if i == 1 else 2.1, .15, 0, 2))
    wall(m, F, 0, box(-l / 2, -1.5, l / 2, 5.4), holes, .34)
    m.ledge(F, -l / 2 - .2, l / 2 + .2, 4.95, .5, 0, .35)
    for (a, b), n in ((((low, v0), (u0, v0)), 0), (((u0, v1), (low, v1)), 1)):
        G, w = between(a, b)
        wall(m, G, 0, box(-w / 2, -1.5, w / 2, 5.4), [], .3)
        m.ledge(G, -w / 2, w / 2, 4.95, .5, 0, .35)
        m.relief(G, Polygon([(-w / 2, 5.4), (w / 2, 5.4), (w / 2 if n == 0 else -w / 2, 6.3)]), -.3, 0)
    plane(m, [(low - .35, v0 - .3, 5.45), (low - .35, v1 + .3, 5.45), (u0, v1 + .3, 6.35), (u0, v0 - .3, 6.35)], LEAD)
    for u, v in ((36.5, -14.3), (40.5, -12.0)):
        chimney(m, u, v, top + 3.0, top + 5.0, 2.2)


def pillar(m, x, y, high=4.15):
    """A gatepost of rough stone under a heavy cap; x, y: its middle."""
    w = .47
    for a, b in (((x - w, y - w), (x + w, y - w)), ((x + w, y - w), (x + w, y + w)), ((x + w, y + w), (x - w, y + w)), ((x - w, y + w), (x - w, y - w))):
        F, l = between(a, b)
        m.block(F, -w, w, -1.0, high, -.3, -.03)
        m.block(F, -w - .05, w + .05, -1.0, .75, -.3, .05)
        rough(m, F, -w, w, .75, 3.6, -.05, .06, .57)
        for y0, y1, out in ((3.6, 3.75, .08), (3.75, 3.95, .16), (3.95, 4.2, .34), (4.2, 4.42, .28)):
            m.block(F, -w - out, w + out, y0, y1, -.3, out)
    LV.flat(m, box(x - w - .34, y - w - .34, x + w + .34, y + w + .34), 4.2, STONE)
    e = w + .26
    for a, b in (((-e, -e), (e, -e)), ((e, -e), (e, e)), ((e, e), (-e, e)), ((-e, e), (-e, -e))):
        plane(m, [(x + a[0], y + a[1], 4.42), (x + b[0], y + b[1], 4.42), (x, y, 5.05)], STONE)


def street_wall(m, x0, x1, high):
    """The wall between the yard and the street, from x0 to x1."""
    for s, z in ((1, WALL), (-1, -(WALL - .5))):
        F = Frame((0, 0, 0), (0, -s, 0))
        a, b = sorted((x0 * s, x1 * s))
        m.block(F, a, b, -1.0, high, z - .02, z)
        m.block(F, a, b, -1.0, .85, z, z + .05)
        m.block(F, a, b, high - .02, high + .2, z - .2, z + .16)
    F = Frame((0, 0, 0), (0, -1, 0))
    c = WALL - .25
    for s in (-1, 1):
        plane(m, [(x0, -c - s * .42, high + .2), (x1, -c - s * .42, high + .2), (x1, -c, high + .42), (x0, -c, high + .42)], STONE)


def railing(m, points, top, panel=1.4, spikes=True, back=True):
    """A piece of the gate along a line on the ground: sheet iron below, bars above. top(t): its height, t from 0 to 1."""
    line = LineString(points)
    n = max(int(line.length / .155), 2)
    at = [np.array(line.interpolate(i / n, normalized=True).coords[0]) for i in range(n + 1)]
    for i, (a, b) in enumerate(zip(at[:-1], at[1:])):
        h0, h1 = top(i / n), top((i + 1) / n)
        for p, q in ((a, b), (b, a)):
            F, l = between(p, q)
            g0, g1 = (h0, h1) if p is a else (h1, h0)
            m.block(F, -l / 2, l / 2, .06, panel, 0, .02, GATE_GREEN)
            for y in (.12, panel - .1, panel + .02):
                m.block(F, -l / 2, l / 2, y, y + .07, .02, .045, GATE_GREEN)
            for d in (0, .28):
                m.relief(F, Polygon([(-l / 2, g0 - d), (l / 2, g1 - d), (l / 2, g1 - d + .05), (-l / 2, g0 - d + .05)]), 0, .02, GATE_GREEN)
        m.lathe((*a, 0), [(.012, panel), (.012, h0 + .06)], 4, GATE_GREEN)
        if spikes:
            m.lathe((*a, 0), [(.012, h0 + .06), (.034, h0 + .12), (0, h0 + .27)], 4, GOLD)


def openwork(m, F, x, w, high):
    """A post of the gate: two uprights with gilded scrolls between them under a round top."""
    r = w / 2
    frame = shapely.union(box(x - r, .05, x + r, high - r), disc(x, high - r, r, 6))
    m.relief(F, frame.difference(frame.buffer(-.06)), -.05, .05, GATE_GREEN, back=True)
    m.relief(F, box(x - r, .05, x + r, 1.3), -.02, .02, GATE_GREEN, back=True)
    ring = lambda u, y, a, b: disc(u, y, a, 4).difference(disc(u, y, b, 4))
    iron, gilt = [], []
    for y in (1.75, 2.95, 3.65):
        iron.append(ring(x, y, .15, .125))
        gilt.append(disc(x, y, .035, 3))
        for s in (-1, 1):
            for t in (-1, 1):
                iron.append(ring(x + s * .13, y + t * .23, .09, .068))
                gilt.append(disc(x + s * .13, y + t * .23, .022, 3))
    iron += [box(x + d - .010, 1.95, x + d + .010, 2.72) for d in (-.13, 0, .13)] + [box(x + d - .010, 3.1, x + d + .010, 3.5) for d in (-.1, .1)]
    m.relief(F, shapely.union_all(iron), -.02, .02, GATE_GREEN, back=True)
    m.relief(F, shapely.union_all(gilt), -.03, .03, GOLD, back=True)


def curve(x0, y0, x1, y1, n=8):
    """A quarter of an ellipse from the gatepost, first into the yard and then along the gate."""
    t = np.linspace(0, math.pi / 2, n + 1)
    return [(x0 + (x1 - x0) * (1 - math.cos(q)), y0 + (y1 - y0) * math.sin(q)) for q in t]


FENCES = (curve(.16, -18.95, 1.87, -GATE), curve(8.58, -18.95, 6.89, -GATE))
LEAF_LONG = 1.84


def leaves():
    """Where the two leaves of the gate stand: swung into the yard, a little wider than square."""
    out = []
    for x, s in zip(HINGES, (-1, 1)):
        a = math.radians(98)
        out.append([(x, -GATE), (x + s * -math.cos(a) * LEAF_LONG, -GATE + math.sin(a) * LEAF_LONG)])
    return out


def gate(m):
    """What stands on the street: the wall with the name, the door at 28, the gate, the lantern and the vine over it all."""
    F = Frame((0, 0, 0), (0, -1, 0))
    street_wall(m, -4.0, -.73, 3.15)
    street_wall(m, 9.49, 20.2, 3.15)
    street_wall(m, 24.9, 26.95, 3.15)
    pillar(m, -.30, -19.05)
    pillar(m, 9.05, -19.05)
    # The door at 28, under a block of stone with the flag on it.
    x0, x1 = -6.05, -3.95
    for s in (1, -1):
        G = Frame((0, 0, 0), (0, -s, 0))
        z = WALL + .06 if s > 0 else -(WALL - .55)
        c = -5.0 * s
        hole = box(c - .55, 0, c + .55, 2.35)
        wall(m, G, z, box(c - 1.05, -1.0, c + 1.05, 2.9), [hole], .25)
        m.relief(G, hole, z - .25, z - .22, GATE_GREEN, sides=False)
        m.block(G, c - 1.15, c + 1.15, 2.9, 3.5, z - .3, z + .14)
        m.block(G, c - 1.28, c + 1.28, 3.5, 3.72, z - .3, z + .28)
    LV.flat(m, box(x0 - .23, -WALL - .34, x1 + .23, -WALL + .83), 3.72, STONE)
    number(m, F, -5.0, 3.2, WALL + .2, "28")
    number(m, F, -.30, 3.35, WALL + .18, "26")
    number(m, F, 9.05, 3.35, WALL + .18, "24")
    pole = [(-5.0, -WALL - .1, 3.7), (-5.0, -WALL - 1.0, 5.7)]
    stem(m, pole, .025, PAINT)
    for k, finish in enumerate((AZURE, PAINT, SCARLET)):
        # It hangs down from the slanting pole, one band beside the other.
        p = [np.array(pole[0]) + (np.array(pole[1]) - pole[0]) * q for q in (.98, .52)]
        a, b = (np.array([.30, -.08, -.30]) * h for h in (k, k + 1))
        q = [p[0] + a, p[1] + a, p[1] + b, p[0] + b]
        n = np.cross(q[1] - q[0], q[2] - q[0])
        n /= np.linalg.norm(n)
        m.quads([q, q[::-1]], [n, -n], finish)
    m.block(F, -3.88, -.98, 2.12, 2.72, WALL, WALL + .04)
    lettering(m, "SAPEURS POMPIERS", -2.43, 2.32, WALL + .042, .185, ROSE, F)
    # The iron.
    for points in FENCES:
        railing(m, points, lambda t: 3.55)
        for a, b in zip(points[:-1], points[1:]):
            for p, q in ((a, b), (b, a)):
                G, l = between(p, q)
                m.block(G, -l / 2, l / 2, -.5, .09, -.12, .14)
    G = F.moved(z=GATE)
    openwork(m, G, 2.19, .64, 4.35)
    openwork(m, G, 6.56, .66, 4.35)
    for points in leaves():
        railing(m, points, lambda t: 3.55 - .62 * math.sin(t * math.pi / 2))
        for p in points:
            m.lathe((*p, 0), [(.035, .03), (.035, 3.6 if p == points[0] else 3.0)], 6, GATE_GREEN)
    # Two small doors at the right end.
    for x in (20.5, 22.55, 24.6):
        for s in (1, -1):
            G = Frame((0, 0, 0), (0, -s, 0))
            z = WALL + .08 if s > 0 else -(WALL - .56)
            m.block(G, x * s - .32, x * s + .32, -1.0, 3.35, z - .3, z)
            m.relief(G, Polygon([(x * s - .5, 3.35), (x * s + .5, 3.35), (x * s + .5, 3.5), (x * s, 3.85), (x * s - .5, 3.5)]), z - .34, z + .14)
        for d in (-.32, .32):
            m.block(Frame((x + d, -WALL + .25, 0), (math.copysign(1, d), 0, 0)), -.32, .32, -1.0, 3.35, -.02, 0)
    for x in (21.52, 23.57):
        m.relief(F, box(x - .72, .04, x + .72, 2.9), WALL - .3, WALL - .24, GATE_GREEN, back=True)
        m.relief(F, box(x - .55, .3, x + .55, 1.3).difference(box(x - .48, .37, x + .48, 1.23)), WALL - .24, WALL - .21, GATE_GREEN)
    # The lantern of the firemen: red glass on an iron post.
    at = (-1.05, -WALL - .62, 0)
    m.lathe(at, [(.24, -.3), (.24, .15), (.17, .25), (.17, .95), (.21, 1.0), (.10, 1.12), (.065, 1.3), (.055, 3.0), (.09, 3.05), (.05, 3.12), (.05, 3.3), (.10, 3.42)], 10, IRON)
    m.lathe(at, [(.13, 3.42), (.25, 4.05)], 4, SCARLET, True, math.pi / 4)
    m.lathe(at, [(.27, 4.03), (.29, 4.1), (.12, 4.3), (.12, 4.38), (.16, 4.4), (.13, 4.55), (0, 4.56)], 4, IRON, True, math.pi / 4)
    for k in range(4):
        t = math.pi / 4 + k * math.pi / 2
        d = np.array([math.cos(t), math.sin(t), 0])
        stem(m, [np.array(at) + d * .13 + UP * 3.42, np.array(at) + d * .255 + UP * 4.05], .014, IRON)
        n = np.array([math.cos(t + math.pi / 4), math.sin(t + math.pi / 4), 0])
        lettering(m, "POMPIERS", 0, 3.75, .148, .042, PAINT, Frame(at, n))
    # The vine, on a wire over the gate, and another along the ledge over the garage.
    wire = [(-.1, -18.6, 1.2), (.15, -18.3, 3.2), (.5, -18.1, 4.6), (2.2, -17.9, 5.3), (4.4, -17.8, 5.05), (6.6, -17.9, 5.3), (8.3, -18.2, 4.7), (8.7, -18.5, 3.5)]
    stem(m, wire, .045)
    leafage(m, wire[1:], (.16, .28, .26), 5200, 4)
    leafage(m, [(-5.6, -18.7, 3.7), (-1.2, -18.9, 3.65)], (.2, .22, .14), 800, 5)
    leafage(m, [(9.8, -18.8, 3.6), (19.5, -18.9, 3.5)], (.3, .25, .15), 1500, 6)
    leafage(m, [(-8.4, -.45, 4.75), (18.4, -.45, 4.75)], (.2, .13, .18), 4600, 7)
    for x in PIERS:
        stem(m, [(x + .2, -.32, 0), (x + .28, -.27, 2.2), (x + .1, -.32, 4.8)], .03)
        leafage(m, [(x + .25, -.3, 1.4), (x + .1, -.34, 4.8)], (.12, .05, .2), 150, int(x * 10) + 90)


def blanche(m, plans):
    main, high, low = plans["0000000245190824"], plans["0000000245200896"], plans["0000000245190443"]
    left = main.intersection(box(-30, -9, -8.67, 15.2))
    middle = main.intersection(box(-8.67, -9, 18.86, 15.2)).union(box(-8.67, 0, 18.86, 14.6))
    right = main.intersection(box(18.86, -9, 26.6, 15.2)).union(box(26.0, 0, 28.6, 14.6))
    behind = less(main, [left, middle, right, box(*TOWER).buffer(.1), box(18, -9, 40, .2)])
    front = lambda p, n: None if p[1] < 2.0 and n[1] < -.5 or p[1] < .1 else "caserne"
    draw = dressed(m, front)
    mansard = [(.7, 18.7), (1.7, 20.9), (5.5, 21.8)]
    shell(m, [(left, 18.3, mansard, draw), (middle, 18.3, None, draw), (right, 18.3, mansard, draw), (behind, 6.1, FLAT, dressed(m, lambda p, n: "caserne_low", bare=9))])
    # The roof of the middle: up behind the parapet, then slowly down to the back.
    for a, b, finish in (((.5, 18.35), (4.0, 21.7), SLATE), ((4.0, 21.7), (7.2, 21.2), LEAD), ((7.2, 21.2), (14.9, 18.3), LEAD)):
        plane(m, [(-8.67, *a), (18.86, *a), (18.86, *b), (-8.67, *b)], finish)
    for u, way in ((-8.67, -1), (18.86, 1)):
        G = Frame((u, 0, 0), (way, 0, 0))
        p = Polygon([(way * v, z) for v, z in ((.5, 17.5), (.5, 18.35), (4.0, 21.7), (7.2, 21.2), (14.9, 18.3), (14.9, 17.5))])
        m.relief(G, p, -.01, 0, STONE, sides=False)
    for u, v, top in ((-10.4, 5.0, 24.4), (-6.6, 4.0, 25.0), (1.4, 5.0, 25.0), (8.2, 5.0, 25.0), (15.6, 5.0, 24.2), (19.6, 5.0, 24.4), (24.8, 8.0, 24.6)):
        chimney(m, u, v, 19.6, top, 1.2, .75)
    main_front(m)
    tower(m)
    garage(m, ROOM, BAYS, lambda x: segment(WIDE, CROWN, .42, x, 0), CEILING, PIERS[1:5], (1.25, 8.7), (PIERS[1], 11.6))
    high_house(m, high)
    low_house(m, low)
    gate(m)
    # What nobody walks through: the houses without the garage and its gateways.
    room = shapely.union_all([box(*ROOM), *[box(x - WIDE / 2, -3, x + WIDE / 2, 2) for x in BAYS]])
    solid = shapely.union_all([main, box(-8.67, 0, 18.86, 2), box(*TOWER)]).difference(room)
    return shapely.union_all([solid, high.buffer(.02), low.buffer(.02)])


def moved(shape, place):
    """From local coordinates to Lambert 93."""
    return shapely.affinity.translate(shapely.affinity.rotate(shape, place[2], origin=(0, 0)), *place[:2])


# --- All of them --------------------------------------------------------------------------------------------------------------

#         middle, direction of u (degrees from the east), level of the yard, houses of the survey they replace
PLACES = {
    "blanche": (651004.9, 6864496.1, -74.93, 39.45, ("0000000245190824", "0000000245200896", "0000000245190443"))}


# The yards. Their ground is a floor of its own (floor()): the survey's sand and asphalt lie too unevenly between its few points.
YARDS = {"blanche": [(-6.3, -GATE - 1.55), (27.4, -GATE - 1.55), (27.4, -8.4), (31.2, -8.4), (31.2, .2), (-20.5, .2), (-20.5, -8.0), (-6.3, -8.0)]}
THRESHOLDS = {"blanche": [[(.2, -WALL - .1), (8.6, -WALL - .1)]]}       # where the floor meets the street
WHERE = dict(PLACES)                        # with those of the other scripts (register)
PAVED = {k: moved(Polygon(c).union(box(-9.0, -.1, 19.0, 14.6)), PLACES[k]) for k, c in YARDS.items()}       # with the garage


FENCES_OF = {}
LEVELS = {}                                 # floors whose height does not come from the survey: (height, rise per 10 m along v)


def register(name, place, paved, thresholds, fence, level=None):
    """Makes a station of another script known here. In local coordinates: the floor one drives on, the lines where it meets the ground outside, and what people walk around."""
    WHERE[name] = place
    THRESHOLDS[name] = thresholds
    PAVED[name] = moved(paved, place)
    FENCES_OF[name] = fence
    if level:
        LEVELS[name] = level


def ways_in():
    """The ground before the gates, 7 m deep: nothing may stand there, or the engines cannot get out."""
    out = []
    for name, lines in THRESHOLDS.items():
        for a, b in lines:
            a, b = np.array(a, float), np.array(b, float)
            d = (b - a) / np.linalg.norm(b - a) * .8
            n = np.array([-d[1], d[0]]) / .8
            strip = Polygon([a - d - n * 7, b + d - n * 7, b + d + n * 7, a - d + n * 7])
            out.append(moved(strip, WHERE[name]))
    return out


def in_the_way(p):
    """Which of these points lie before a gate or on the floor of a station."""
    p = np.asarray(p, float).reshape(-1, np.shape(p)[-1] if len(p) else 2)
    return shapely.contains_xy(shapely.union_all([*ways_in(), *PAVED.values()]), p[:, 0], p[:, 1]) if len(p) else np.zeros(0, bool)


def floor(name, at):
    """The height of the yard and of the garage: a gently curved surface through the ground of the survey, right to the street at the gate. at: that ground at points.
    Returns a function of points."""
    def terms(q):
        q = shapely.get_coordinates(moved(shapely.multipoints(q - WHERE[name][:2]), (0, 0, -WHERE[name][2]))) if len(q) else np.zeros((0, 2))
        u, v = q.T / 10
        return np.column_stack([np.ones(len(u)), u, v, u * v, v * v])
    if name in LEVELS:                                          # a new cellar yawns in the survey's yard at the Porte de Champerret
        return lambda q: terms(np.asarray(q, float))[:, [0, 2]] @ np.array(LEVELS[name])
    x0, y0, x1, y1 = PAVED[name].bounds
    x, y = (c.ravel() for c in np.meshgrid(np.arange(x0, x1, 1.0), np.arange(y0, y1, 1.0)))
    ok = shapely.contains_xy(PAVED[name].buffer(-1.2), x, y)
    edge = [a + (b - a) * np.linspace(0, 1, 9)[:, None] for a, b in (shapely.get_coordinates(moved(LineString(c), WHERE[name])) for c in THRESHOLDS[name])]
    q = np.concatenate([np.column_stack([x[ok], y[ok]]), *edge])
    w = np.concatenate([np.ones(ok.sum()), np.full(9 * len(edge), 12.0)])
    found = np.linalg.lstsq(terms(q) * w[:, None], at(q) * w, rcond=None)[0]
    return lambda q: terms(np.asarray(q, float)) @ found


def fences():
    """What people walk around, for the footpaths: the walls on the street and the railings of the gate, but not its leaves."""
    lines = {**FENCES_OF, "blanche": [[(-6.3, -WALL + .25), (-.3, -WALL + .25), FENCES[0][0], *FENCES[0], (HINGES[0], -GATE)], [(27.2, -WALL + .25), (9.05, -WALL + .25), FENCES[1][0], *FENCES[1], (HINGES[1], -GATE)], *leaves()]}
    return [moved(LineString(c).buffer(.3), WHERE[k]) for k, cs in lines.items() for c in cs]


def walks(name):
    """The wall on the street, the gate and its posts, what is above the gateways of the garage, and its ceiling: what stops a car or a person besides the houses. Quads in Lambert 93."""
    post = lambda x, y, w: [((x - w, y - w), (x + w, y - w)), ((x + w, y - w), (x + w, y + w)), ((x + w, y + w), (x - w, y + w)), ((x - w, y + w), (x - w, y - w))]
    lines = [((-6.05, -WALL), (-.8, -WALL)), ((-6.05, -WALL + .5), (-.8, -WALL + .5)), ((9.5, -WALL), (27.0, -WALL)), ((9.5, -WALL + .5), (27.0, -WALL + .5)), *post(-.30, -19.05, .5), *post(9.05, -19.05, .5),
        *post(-1.05, -WALL - .62, .16), ((1.87, -GATE), (HINGES[0], -GATE)), ((HINGES[1], -GATE), (6.89, -GATE))]
    lines += [(a, b) for points in (*(f[::2] for f in FENCES), *leaves()) for a, b in zip(points[:-1], points[1:])]
    q = [[(*a, -1.0), (*b, -1.0), (*b, 3.5), (*a, 3.5)] for a, b in lines]
    q += [[(x - WIDE / 2, v, CROWN - .1), (x + WIDE / 2, v, CROWN - .1), (x + WIDE / 2, v, 14.0), (x - WIDE / 2, v, 14.0)] for x in BAYS for v in (0.0, ROOM[1])]
    u0, v0, u1, v1 = ROOM
    q = np.array([*q, [(u0, v0 - .75, CEILING), (u1, v0 - .75, CEILING), (u1, v1, CEILING), (u0, v1, CEILING)]])
    x, y, angle, ground, _ = PLACES[name]
    c, s = math.cos(math.radians(angle)), math.sin(math.radians(angle))
    return q @ np.array([[c, s, 0], [-s, c, 0], [0, 0, 1]]) + [x, y, ground]


def build(name, homes, survey, part=0):
    return placed(PLACES[name], globals()[name], homes, survey, part)
