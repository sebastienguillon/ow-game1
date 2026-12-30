"""Fire stations in the south and the east of the city, for bake.py. The tools and the garage come from fire_stations.py.

Masséna (37 boulevard Masséna, 13th): Jean Willerval and Prvoslav Popovic, 1971. A long block on a canopy that is rounded like the hull of a ship, with the gateways of the garage in its shade; behind it, across
a deck, the slab where the firemen live, fourteen floors on a base with sloping windows. Measured in the street survey, the laser scan and four photos of 1971 and later, their cameras solved together.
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
from monuments_south import CONCRETE
from monuments_west import PANE
from notre_dame import DARK, GLASS, IRON, LEAD, STONE, UP, Frame, Model, wall
from palaces import placed
from stations_stone import over_gates, rect, there


# --- Tools --------------------------------------------------------------------------------------------------------------------

def sweep(m, line, x0, x1, side, finish, ends=True):
    """A rounded shape pulled along the street: line [(v, z)...] which goes down on its outside. side: -1 if that looks at the street, 1 for the other way."""
    q = np.array(line, float)
    d = np.diff(q, axis=0)
    d /= np.linalg.norm(d, axis=1)[:, None]
    n = np.column_stack([d[:, 1], -d[:, 0]]) * -side
    s = np.vstack([n[:1], n[:-1] + n[1:], n[-1:]])
    sharp = np.concatenate([[False], (n[:-1] * n[1:]).sum(axis=1) < .75, [False]])
    s /= np.linalg.norm(s, axis=1)[:, None]
    out = []
    for i in range(len(d)):
        a, b = (n[i] if sharp[i] else s[i]), (n[i] if sharp[i + 1] else s[i + 1])
        out.append(([(x0, *q[i]), (x1, *q[i]), (x1, *q[i + 1]), (x0, *q[i + 1])], [(0, *a), (0, *a), (0, *b), (0, *b)]))
    m.quads([o[0] for o in out], [o[1] for o in out], finish)


def prism(m, plan, z0, z1, finish, top=True, bottom=True, holes=()):
    """An upright shape with rounded corners. holes: numbers of sides left out."""
    plan = shapely.geometry.polygon.orient(plan, 1.0)
    c = np.array(plan.exterior.coords)[:-1]
    d = np.roll(c, -1, axis=0) - c
    d /= np.linalg.norm(d, axis=1)[:, None]
    n = np.column_stack([d[:, 1], -d[:, 0]])
    q, e = [], []
    for i in range(len(c)):
        if i in holes:
            continue
        j, k = (i + 1) % len(c), (i - 1) % len(c)
        a = n[i] + n[k] if n[i] @ n[k] > .75 else n[i]
        b = n[i] + n[j] if n[i] @ n[j] > .75 else n[i]
        a, b = a / np.linalg.norm(a), b / np.linalg.norm(b)
        q.append([(*c[i], z0), (*c[j], z0), (*c[j], z1), (*c[i], z1)])
        e.append([(*a, 0), (*b, 0), (*b, 0), (*a, 0)])
    m.quads(q, e, finish)
    for way, h, on in ((1, z1, top), (-1, z0, bottom)):
        if on:
            soffit(m, plan, h, finish, way)


def soffit(m, plan, z, finish, way=-1):
    for g in shapely.get_parts(plan):
        if g.geom_type == "Polygon" and g.area > .02:
            t = shapely.get_coordinates(shapely.get_parts(shapely.constrained_delaunay_triangles(g))).reshape(-1, 4, 2)[:, :3]
            m.add(np.dstack([t, np.full(t.shape[:2], z)]), np.tile(way * UP, (len(t), 1)), finish)


def end(u, s, v=0.0):
    """The board on an end of the block, and rectangles on it by their place along v."""
    F = Frame((u, v, 0), (s, 0, 0))
    return F, lambda v0, v1, z0, z1: rect(min(s * v0, s * v1), max(s * v0, s * v1), z0, z1), lambda pts: Polygon([(s * a, b) for a, b in pts])


def soft(shape, r):
    """The same with rounded corners."""
    return shape.buffer(-r, join_style="mitre").buffer(r, 4)


def deep_window(m, F, x0, x1, y0, y1, deep=.95, z=0.0, r=.32, bars=3, luck=0):
    """A window far back in the thick shell of concrete, round in its lower corners. Returns the hole."""
    hole = soft(rect(x0, x1, y0, y1), r).union(soft(rect(x0, x1, (y0 + y1) / 2, y1), .10))
    m.relief(F, hole, z - deep - .01, z - deep, GLASS, sides=False)
    for i in range(1, bars):
        x = x0 + (x1 - x0) * i / bars
        m.block(F, x - .04, x + .04, y0, y1, z - deep, z - deep + .06, LEAD)
    if luck % 4 == 0:
        a = x0 + (x1 - x0) * ((luck // 4) % bars) / bars
        m.block(F, a + .1, a + (x1 - x0) / bars - .1, y0 + (y1 - y0) * .35, y1, z - deep, z - deep + .02, PAINT)
    return hole


def joints(m, F, shape, ys, xs, finish=LEAD):
    """The joints between plates of concrete."""
    x0, y0, x1, y1 = shape.bounds
    lines = [box(x0, y - .014, x1, y + .014) for y in ys] + [box(x - .014, a, x + .014, b) for x, a, b in xs]
    m.relief(F, shapely.union_all(lines).intersection(shape), 0, .004, finish, sides=False)


# --- Caserne Masséna ----------------------------------------------------------------------------------------------------------

MASSENA = (654125.5, 6858276.75, 115.939, 47.72, ("0000000241915215", "0000000253245624", "0000000253245623", "0000000253244721", "0000000316904548"))
HALF = 39.0                                 # the block over the canopy, from its middle
GATES = ((-27.67, 5.2), (-18.25, 10.4), (-6.27, 10.6), (5.8, 10.6), (17.9, 10.3), (27.1, 5.1))
FRONT, ROOM = 9.0, (-30.6, 9.4, 30.0, 23.0)
HIGH, CEILING = 4.75, 5.65
PIERS = (-35.9, -24.3, -12.3, -.2, 11.8, 23.8, 35.6)
HULL = [(0, 8.2), (.05, 7.75), (.22, 7.2), (.5, 6.75), (.9, 6.4), (1.45, 6.1), (2.1, 5.9), (2.9, 5.76), (3.9, 5.68), (5.0, CEILING), (FRONT, CEILING)]
SLAB = (-65.7, -37.9, -31.4, 38.5)          # the high slab: its south part, the shaft with the lifts, its north part
EAST, WEST = 39.2, 56.9
HUMPS = ((-41.2, .0, 2.3, 1.05), (-45.6, -.4, 2.1, .85), (-37.9, -1.6, 1.3, .6))


def massena_block(m):
    """The block on the street: two floors in a shell of white concrete, a band of glass, and the canopy like a ship's hull below it."""
    F = Frame((0, 0, 0), (0, -1, 0))
    holes = []
    for k, (y0, y1) in enumerate(((12.2, 13.55), (15.15, 16.52))):
        for i in range(12):
            c = -33.55 + i * 6.1
            holes.append(deep_window(m, F, c - 2.55, c + 2.55, y0, y1, luck=i * 5 + k * 7))
        for s in (-1, 1):
            holes.append(deep_window(m, F, s * 37.75 - .85, s * 37.75 + .85, y0, y1, bars=1, luck=1))
    wall(m, F, 0, rect(-HALF, HALF, 9.89, 18.1), holes, .95, CONCRETE)
    m.block(F, -HALF, HALF, 18.1, 18.17, -.5, .03, LEAD)
    back = [(15.2, 18.1), (17.6, 9.89)]
    side = [(0, 9.89), (0, 18.1), *back]
    for s in (-1, 1):
        E, R, P = end(s * HALF, s)
        shape = P(side)
        m.relief(E, shape, -.3, 0, CONCRETE)
        cols = np.arange(1.3, 17.5, 1.3)
        joints(m, E, shape, (10.86, 13.82, 16.83), [(s * v + d, a, b) for a, b, d in ((9.89, 10.86, 0), (10.86, 13.82, .4), (13.82, 16.83, 0), (16.83, 18.1, .4)) for v in cols])
        # Two balconies like half-open boxes, one above the other, round towards the street.
        for y0, y1 in ((14.1, 17.15), (10.85, 13.75)):
            out = 1.35
            plan = [(s * HALF, 11.9), (s * (HALF + out), 11.9), *[(s * (HALF + out - .8 + .8 * math.cos(a)), 9.95 - .8 * math.sin(a)) for a in np.linspace(0, math.pi / 2, 6)], (s * HALF, 9.15)]
            prism(m, Polygon(plan), y0, y1, ROCK)
            prism(m, Polygon([(s * HALF, 11.9), (s * (HALF + out), 11.9), (s * (HALF + out), 13.7), (s * HALF, 13.7)]), y0, y0 + 1.2, ROCK)
            prism(m, Polygon([(s * HALF, 11.9), (s * (HALF + out), 11.9), (s * (HALF + out), 13.7), (s * HALF, 13.7)]), y1 - .28, y1, ROCK)
            m.relief(E, R(11.95, 13.6, y0 + 1.2, y1 - .28), 0, .01, GLASS, sides=False)
    G = Frame((0, 16.4, 0), (0, 1, 0))
    # The back leans away from the roof, with two rows of windows towards the deck.
    t = Model()
    holes = [deep_window(t, G, c - 2.3, c + 2.3, y, y + 1.4, .5, luck=i * 3 + int(y)) for y in (11.6, 14.8) for i, c in enumerate(np.arange(-33.55, 34, 6.1))]
    wall(t, G, 0, rect(-HALF, HALF, 9.89, 18.1), holes, .5, CONCRETE)
    for p, n, f in zip(t.p, t.n, t.f):
        p = p.copy()
        p[..., 1] += (17.6 - 16.4) - (p[..., 2] - 9.89) * (17.6 - 15.2) / (18.1 - 9.89)
        m.p.append(p), m.n.append(n), m.f.append(f), m.k.append(np.full(len(f), m.part))
    LV.flat(m, rect(-HALF, HALF, 0, 15.2), 18.1, LEAD)
    for u in np.arange(-33, 34, 9.5):
        m.lathe((u, 9.8 + (u % 3) * .3, 0), [(.42, 18.1), (.42, 18.9), (.0, 19.05)], 10, LEAD)
        m.block(Frame((u + 1.3, 9.2, 0), (0, -1, 0)), -.5, .5, 18.1, 18.8, -.9, 0, LEAD)
    soffit(m, rect(-HALF, HALF, 0, 17.6), 9.89, CONCRETE)
    # The band of glass, a step back, and the hull below it.
    B = Frame((0, .85, 0), (0, -1, 0))
    m.relief(B, rect(-HALF + .85, HALF - .85, 8.2, 9.89), 0, .01, PANE, sides=False)
    for x in np.arange(-HALF + .85, HALF - .8, 1.525):
        m.block(B, x - .05, x + .05, 8.2, 9.89, .01, .09, LEAD)
    m.block(B, -HALF + .85, HALF - .85, 9.0, 9.05, .01, .06, LEAD)
    LV.flat(m, rect(-HALF, HALF, 0, 1.0), 8.2, ROCK)
    sweep(m, HULL, -HALF, HALF, -1, ROCK)
    for x in np.arange(-HALF + 6.1, HALF - 3, 6.1):                                   # where one length of the shell meets the next
        sweep(m, [(v - .006, z - .006) for v, z in HULL[:-1]], x - .012, x + .012, -1, LEAD)
    # The front of the garage in the shade: a dark light over every gateway, and the leaves folded together beside it.
    D = Frame((0, FRONT, 0), (0, -1, 0))
    ways = [rect(x - w / 2, x + w / 2, 0, HIGH) for x, w in GATES]
    doors = [rect(-34.4, -33.4, 0, 2.2), rect(32.2, 33.2, 0, 2.2)]
    m.relief(D, rect(-HALF, HALF, -1.0, CEILING).difference(shapely.union_all(ways + doors)), -.4, 0, ROCK)
    for q in doors:
        m.relief(D, q, -.2, -.19, BLUE, sides=False)
    for x, w in GATES:
        m.relief(D, rect(x - w / 2, x + w / 2, HIGH + .12, CEILING - .1), 0, .012, GLASS, sides=False)
        m.block(D, x - w / 2, x + w / 2, HIGH, HIGH + .12, -.1, .10, BLUE)
        for a in np.linspace(x - w / 2, x + w / 2, int(w / 1.3) + 1):
            m.block(D, a - .03, a + .03, HIGH + .12, CEILING, 0, .05, LEAD)
        for s in (-1, 1):
            for k in range(max(int(w / 3.4), 2)):
                L = Frame((x + s * (w / 2 - .08 - k * .13), FRONT + 1.02, 0), (-s, 0, 0))
                m.relief(L, rect(-.60, .60, .04, HIGH - .02), -.05, 0, BLUE, back=True)
                if k == max(int(w / 3.4), 2) - 1:
                    for y in (2.0, 2.75):
                        m.relief(L, rect(-.45, .45, y, y + .62), 0, .006, GLASS, sides=False)
    for x in PIERS:
        prism(m, rect(x - .65, x + .65, 5.6, FRONT), -1.0, CEILING, ROCK, False, False)
        P = Frame((x, 5.6, 0), (0, -1, 0))
        m.block(P, -.65, .65, 2.42, 2.45, 0, .004, LEAD)
        for s in (-1, 1):
            m.block(Frame((x + s * .65, 7.3, 0), (s, 0, 0)), -1.7, 1.7, 2.42, 2.45, 0, .004, LEAD)
    for x, w in GATES:
        for v in (3.2, 7.4):
            m.lathe((x, v, 0), [(.0, CEILING - .28), (.13, CEILING - .28), (.13, CEILING)], 10, IRON)


def massena_side(m, s):
    """The low front on either end of the block: the hull ends in a plain band with the name on it, and goes on between two rows of windows."""
    far = 34.2 if s < 0 else WEST
    E, R, P = end(s * HALF, s)
    band = P([*[(v, z) for v, z in HULL[:-1]], (far, CEILING), (far, 8.2)])
    m.relief(E, band, -.35, 0, ROCK)
    m.block(E, *sorted((s * 1.0, s * far)), 8.2, 8.24, -.5, .0, LEAD)
    lettering(m, "SAPEURS-POMPIERS", s * 5.7, 6.95, .03, .50, IRON, E)
    lettering(m, "DE PARIS", s * (2.6 if s < 0 else 2.9), 6.45, .03, .30, IRON, E)
    B = E.moved(z=-.85)
    m.relief(B, R(.85, far, 8.2, 9.89), 0, .01, PANE, sides=False)
    for v in np.arange(1.2, far, 1.6):
        m.block(B, *sorted((s * v - .05, s * v + .05)), 8.2, 9.89, .01, .09, LEAD)
    m.relief(B, R(8.7, far, 4.95, CEILING), 0, .01, GLASS, sides=False)
    low = R(8.7, far, -1.5, 4.95)
    door = R(15.2, 17.6, .0, 3.0) if s < 0 else R(24.0, 25.4, .8, 3.4)
    m.relief(E, low.difference(door), -.5, 0, ROCK)
    m.relief(E, door, -.5, -.49, GLASS, sides=False)
    if s < 0:                                                  # fins before the cellar's lights
        for v in np.arange(18.6, far - 1, .9):
            m.block(E, -v - .08, -v + .08, .3, 2.9, 0, .28, ROCK)
        m.relief(E, R(18.2, far - .8, .3, 2.9), 0, .01, DARK, sides=False)
    m.block(E, *sorted((s * 8.7, s * far)), 3.02, 3.05, 0, .004, LEAD)
    # The front of the wall beside the canopy.
    m.relief(Frame((s * (HALF - 1.6), 8.7, 0), (0, -1, 0)), rect(-1.6, 1.6, -1.5, 4.95), -.35, 0, ROCK)
    for v in np.arange(11.3, far - .5, 5.75):
        a, b = sorted((s * (v - .27), s * (v + .27)))
        m.block(E, a, b, CEILING - 1.0, 9.89, -.85, .16 if v < 12 else .02, ROCK)
        m.relief(E, Polygon([(a, 4.0), (b, 4.0), (b, CEILING), (a, CEILING)]), 0, .22, ROCK)
        m.relief(E, Polygon([(a, 7.5), (b, 7.5), (b, 8.24), (a, 8.24)]), 0, .22, ROCK)
    m.relief(E, R(17.4, far, 9.75, 10.95), -.4, 0, ROCK)
    m.block(E, *sorted((s * 17.4, s * far)), 10.95, 11.0, -.45, .04, LEAD)
    m.relief(Frame((s * (HALF - .4), 0, 0), (-s, 0, 0)), rect(*sorted((-s * 17.4, -s * far)), 10.2, 10.95), 0, 0, ROCK, sides=False)


def massena_deck(m):
    """What lies between the block and the slab: roofs one walks on, with a lower court in their middle."""
    whole, court, stage = rect(-HALF, HALF, 15.0, 42.0), rect(.0, 20.0, 18.3, 35.0), rect(-36.7, -1.5, 21.0, 35.0)
    LV.flat(m, whole.difference(court.union(stage)).difference(rect(-HALF, -36.8, 34.2, 42)), 10.2, LEAD)
    LV.flat(m, court, 7.6, STONE)
    for a, b in (((.0, 18.3), (.0, 35.0)), ((.0, 35.0), (20.0, 35.0)), ((20.0, 35.0), (20.0, 18.3)), ((20.0, 18.3), (.0, 18.3))):
        F, l = between(a, b)                                  # looks into the court
        m.relief(F, rect(-l / 2, l / 2, 7.6, 11.1), -.3, 0, ROCK, back=True)
        m.relief(F, rect(-l / 2 + .8, l / 2 - .8, 7.9, 9.7), 0, .01, PANE, sides=False)
        for x in np.arange(-l / 2 + .8, l / 2 - .7, 1.8):
            m.block(F, x - .05, x + .05, 7.9, 9.7, .01, .08, LEAD)
    c = np.array(shapely.geometry.polygon.orient(stage, 1.0).exterior.coords)
    inner = np.array(shapely.geometry.polygon.orient(stage.buffer(-1.0, join_style="mitre"), 1.0).exterior.coords)
    inner = inner[[np.argmin(np.linalg.norm(inner[:-1] - p, axis=1)) for p in c]]
    for a, b, d, e in zip(c[:-1], c[1:], inner[1:], inner[:-1]):
        F, _ = between(a, b)
        m.quads([[(*a, 10.2), (*b, 10.2), (*d, 12.15), (*e, 12.15)]], [F.n * .88 + UP * .47], ROCK)
    LV.flat(m, Polygon(inner), 12.15, LEAD)
    for u, v in ((-30, 26), (-23, 29), (-16, 26), (-9, 29)):
        m.lathe((u, v, 0), [(1.0, 12.15), (1.0, 12.5), (.0, 12.9)], 14, PANE)
    # The end of the low house, under the slab.
    F = Frame((-37.9, 34.2, 0), (0, 1, 0))
    m.relief(F, rect(-1.1, 1.1, -1.5, 10.95), -.3, 0, ROCK)


def massena_slab(m):
    """The high slab: seven floors of deep windows under a rounded parapet, in two lengths beside the shaft of the lifts, on a base of two floors that leans out at its foot."""
    a, b, c, d = SLAB
    rows = [43.5 - 2.67 * k for k in range(7)]
    for side, v, way in ((-1, EAST, (0, -1, 0)), (1, WEST, (0, 1, 0))):
        F = Frame((0, v, 0), way)
        flip = -side                                          # u = flip * x
        put = lambda u0, u1: tuple(sorted((flip * u0, flip * u1)))
        for part, (u0, u1) in enumerate(((a, b), (c, d))):
            holes = []
            if part == 0:
                xs = [(-64.0, -62.0), (-61.35, -56.2), (-55.5, -50.25), (-49.5, -44.25), (-43.55, -38.4)]
                loggias = (3, 4)
            else:
                xs = [*[(-31.35 + 6.15 * i, -26.0 + 6.15 * i) for i in range(11)], (36.35, 37.9)]
                loggias = tuple(range(10))
            for r, top in enumerate(rows):
                for i, (p, q) in enumerate(xs):
                    x0, x1 = put(p, q)
                    tall = r in (1, 3, 5) and i in loggias
                    low = top - (1.62 if tall else 1.08)
                    holes.append(deep_window(m, F, x0, x1, low, top, 1.3 if tall else .95, 0, .28 if tall else .2, 3 if q - p > 3 else 1, luck=i * 5 + r * 3 + part))
                    if tall:                                  # a shelf of concrete across it, and a fin that parts two balconies
                        m.block(F, x0 + .05, x1 - .05, low + .42, low + .68, -.10, .28, CONCRETE)
                        m.block(F, (x0 + x1) / 2 - .14, (x0 + x1) / 2 + .14, low + .2, top - .1, -1.3, .42, CONCRETE)
            wall(m, F, 0, rect(*put(u0, u1), 23.8, 44.3), holes, 1.3, CONCRETE)
            # The parapet: hollow below, round above.
            crest = [(0, 44.3), (.12, 44.55), (-1.05, 45.75), (-1.25, 46.0), (-1.3, 46.4), (-1.3, 48.7), (-1.15, 49.6), (-.75, 50.35), (-.1, 50.85), (.8, 51.0)]
            line = [(v - side * w, z) for w, z in crest]
            x0, x1 = (u0 - .5 if part == 0 else u0), (u1 if part == 0 else u1 + .5)
            sweep(m, line[2:][::-1], x0, x1, side, CONCRETE)
            sweep(m, line[:3][::-1], x0, x1, side, LEAD)
            m.relief(F, rect(*put(u0 + .3, u1 - .3), 44.6, 45.6), -.9, -.89, GLASS, sides=False)
            for u in np.arange(u0 + 6, u1 - 3, 6.15):
                m.block(F, flip * u - .06, flip * u + .06, 44.3, 45.8, -.5, .5, CONCRETE)
            soffit(m, rect(u0, u1, *sorted((v, v - side * 2.6))), 23.8, LEAD)
        # The base. Its street side leans out towards the foot.
        t = Model()
        holes = []
        for r, y in enumerate((19.2, 16.25)):
            for i in range(17):
                u = -64.0 + 6.05 * i + (0 if r else .5)
                p, q = max(u, a + 1), min(u + 5.3, d - 1)
                x0, x1 = put(p, q)
                hole = Polygon([(x0 + .42, y), (x1 - .42, y), (x1, y + 1.28), (x0, y + 1.28)]).buffer(-.12, join_style="mitre").buffer(.12, 3)
                holes.append(hole)
                t.relief(F, hole, -.7, -.69, GLASS if (i + r) % 3 else PANE, sides=False)
                for k in (1, 2):
                    x = x0 + (x1 - x0) * k / 3
                    t.block(F, x - .035, x + .035, y, y + 1.28, -.69, -.63, LEAD)
        wall(t, F, 0, rect(*put(a, d), 13.55, 22.0), holes, .7, CONCRETE)
        lean = 3.0 if side < 0 else .6
        for p, n, f in zip(t.p, t.n, t.f):
            p = p.copy()
            p[..., 1] += side * (22.0 - p[..., 2]) * lean / 8.45
            m.p.append(p), m.n.append(n), m.f.append(f), m.k.append(np.full(len(f), m.part))
        # The glass in the shade between base and deck.
        G = Frame((0, v - side * 2.2, 0), way)
        m.relief(G, rect(*put(a + 2.5, d - 1.5), -2.0, 13.55), 0, .01, GLASS, sides=False)
        for u in np.arange(a + 2.5, d - 1.4, 3.02):
            m.block(G, flip * u - .1, flip * u + .1, -2.0, 13.55, 0, .25, ROCK)
        for y in (3.4, 6.9, 10.2):
            m.block(G, *put(a + 2.5, d - 1.5), y - .3, y + .3, 0, .2, ROCK)
        m.relief(Frame((0, v - side * 2.6, 0), way), rect(*put(a, d), 22.0, 23.8), 0, 0, DARK, sides=False)
    LV.flat(m, rect(a, d, EAST, WEST), 22.0, LEAD)
    soffit(m, rect(a, d, EAST - 3.0, WEST + .6), 13.55, ROCK)
    for u0, u1 in ((a - .5, b), (c, d + .5)):
        LV.flat(m, rect(u0, u1, EAST + .8, WEST - .8), 51.0, LEAD)
    # The two ends: plates of concrete, a stack of balconies in the middle, four larger ones on the base.
    mid = (EAST + WEST) / 2
    for u, s in ((a, -1), (d, 1)):
        E, R, P = end(u, s)
        top = P([(EAST, 23.8), (mid - 2.8, 22.6), (mid + 2.8, 22.6), (WEST, 23.8), (WEST, 46.0), (EAST, 46.0)])
        base = P([(EAST - 3.0, 13.55), (WEST + .6, 13.55), (WEST, 22.0), (EAST, 22.0)])
        m.relief(E, top, -.4, 0, CONCRETE)
        m.relief(E, base, -.4, 0, CONCRETE)
        m.relief(E, R(EAST + 2.6, WEST - 2.6, 13.55, 22.6), -1.2, -1.19, DARK, sides=False)
        for shape, ys in ((top, np.arange(25.1, 44, 2.67)), (base, (16.2, 19.1))):
            joints(m, E, shape, ys, [(s * (EAST - 3 + 1.55 * k), 13, 45) for k in range(14)])
        for ring in ((EAST - 1.3, 45.9), ):
            x0, x1 = sorted((s * ring[0], s * (WEST + 1.3)))
            m.relief(E.moved(z=.5), Polygon([(x0, 46.0), (x1, 46.0), (x1, 48.7), (x1 - .5, 50.3), (x1 - 2, 51), (x0 + 2, 51), (x0 + .5, 50.3), (x0, 48.7)]), -.5, 0, CONCRETE)
        m.relief(E, R(mid - 2.0, mid + 2.0, 24.4, 44.0), 0, .012, GLASS, sides=False)
        for k, y in enumerate([43.0 - 2.67 * i for i in range(8)]):
            plan = Polygon([(u, mid - 2.75), (u, mid + 2.75), (u + s * .75, mid + 2.75), (u + s * 1.35, mid + 2.1), (u + s * 1.35, mid - 2.1), (u + s * .75, mid - 2.75)])
            low = y - 1.55 if k < 7 else y - 2.1
            prism(m, plan, low, y - .3, ROCK)
            m.block(Frame((u + s * 1.35, mid, 0), (s, 0, 0)), -.05, .05, low, y - .3, 0, .006, DARK)
        for y in (14.6, 18.2):
            for w in (-1, 1):
                v0, v1 = sorted((mid + w * .25, mid + w * 2.9))
                prism(m, soft(Polygon([(u - s * .5, v0), (u + s * 1.3, v0), (u + s * 1.3, v1), (u - s * .5, v1)]), .35), y, y + 1.3, ROCK)
                m.relief(E, R(v0, v1, y + 1.3, y + 2.7), 0, .012, GLASS, sides=False)
                prism(m, Polygon([(u, v0), (u + s * 1.3, v0), (u + s * 1.3, v1), (u, v1)]), y + 2.7, y + 2.95, ROCK)
        soffit(m, rect(*sorted((u, u + s * .5)), EAST - 1.3, WEST + 1.3), 46.0, LEAD)
        # Under the base the end is closed further back: in the south with the entrance of the school, up a few steps.
        E, R, P = end(u - s * 2.5, s)
        gate = soft(R(mid - 3.4, mid + 3.4, .2, 5.2), .7)
        m.relief(E, R(EAST + 1.4, WEST + .1, -1.5, 13.55).difference(gate), -.6, 0, ROCK)
        m.relief(E, gate.buffer(.2), -.62, -.61, GLASS, sides=False)
        for k in range(7):
            m.block(E, *sorted((s * (mid - 1.9), s * (mid + 1.9))), -.3, .35 + k * .17, -1.5, 1.6 - k * .33, STONE)
        for w in (-1, 1):
            x0, x1 = sorted((s * (mid + w * 1.9), s * (mid + w * 2.15)))
            m.block(E, x0, x1, -.3, 2.2, -1.5, .2, STONE)
            m.block(E, x0, x1, -.3, 1.4, .2, 1.7, STONE)
    # The shaft of the lifts and its head above the roofs.
    for v, way in ((EAST + .5, (0, -1, 0)), (WEST - .5, (0, 1, 0))):
        F = Frame((0, v, 0), way)
        k = -way[1]
        x0, x1 = sorted((k * b, k * c))
        shape = rect(x0, x1, 13.55, 52.7)
        m.relief(F, shape, -.3, 0, ROCK)
        joints(m, F, shape, np.arange(16.2, 52, 2.67), [])
        for x in (x0 + .55, x1 - .55):
            m.block(F, x - .012, x + .012, 22, 52.7, 0, .004, LEAD)
    for u, s in ((b, -1), (c, 1)):
        E, R, P = end(u, s)
        m.relief(E, R(EAST - 1.3, WEST + 1.3, 44, 52.7), -.3, 0, ROCK)
        m.relief(Frame((u, 0, 0), (-s, 0, 0)), rect(*sorted((-s * EAST, -s * WEST)), 23.8, 51), 0, 0, CONCRETE, sides=False)
    head = soft(rect(-39.8, -30.2, EAST - .6, 50.0), 1.0)
    prism(m, head, 52.7, 56.9, ROCK)
    prism(m, head.buffer(.03), 56.9, 58.2, ROCK)
    prism(m, head.buffer(.04), 55.1, 55.13, LEAD)
    prism(m, soft(rect(-37.5, -30.6, 50.0, 57.2), .6), 51.0, 65.4, ROCK)
    prism(m, soft(rect(-28.5, -21.0, 46.0, 52.0), .5), 51.0, 54.3, ROCK)
    m.lathe((-34.0, 53.5, 0), [(.07, 65.4), (.05, 71.0), (0, 71.1)], 5, IRON)


def massena_podium(m):
    """The low ground of the school behind the slab: a deck with a hall, and two rows of pyramids of glass and brass in a sunken court. Only its outer walls are seen from the streets."""
    edge = Polygon([(-62.2, WEST), (38.5, WEST), (38.3, 121.1), (-55.0, 121.0), (-58.6, 97.8)])
    pit, hall = rect(-27.3, 26.2, 85.6, 102.0), rect(-.6, 33.0, WEST, 81.0)
    LV.flat(m, edge.difference(pit.union(hall)), 8.3, ROCK)
    c = np.array(shapely.geometry.polygon.orient(edge, 1.0).exterior.coords)
    for a, b in zip(c[:-1], c[1:]):
        F, l = between(a, b)
        if F.n[1] < -.9:
            continue
        holes = [rect(x - 2.4, x + 2.4, 5.0, 5.7) for x in np.arange(-l / 2 + 4, l / 2 - 3, 5.75)]
        for q in holes:
            m.relief(F, q, -.4, -.39, GLASS, sides=False)
        wall(m, F, 0, rect(-l / 2, l / 2, -2.0, 9.4), holes, .4, ROCK)
        m.relief(F, rect(-l / 2, l / 2, 5.7, 9.4), 0, .45, ROCK)
        m.relief(Frame(F.at([0, 0], -.4), -F.n), rect(-l / 2, l / 2, 8.3, 9.4), 0, 0, ROCK, sides=False)
        LV.flat(m, Polygon([F.at([x, 0], z)[:2] for x, z in ((-l / 2, -.4), (l / 2, -.4), (l / 2, .45), (-l / 2, .45))]), 9.4, LEAD)
    LV.flat(m, pit, 1.0, STONE)
    for a, b in zip(*(lambda p: (p[:-1], p[1:]))(np.array(shapely.geometry.polygon.orient(pit, 1.0).exterior.coords)[::-1])):
        F, l = between(a, b)
        m.relief(F, rect(-l / 2, l / 2, 1.0, 9.0), -.25, 0, ROCK)
    w = 53.5 / 6
    for i in range(6):
        for j in range(2):
            u0, v0 = -27.3 + i * w, 85.6 + j * 8.2
            p = [(u0 + .2, v0 + .2, 8.4), (u0 + w - .2, v0 + .2, 8.4), (u0 + w - .2, v0 + 8.0, 8.4), (u0 + .2, v0 + 8.0, 8.4)]
            tip = np.array([u0 + .6, v0 + 4.1, 11.9])
            for k in range(4):
                q = np.array([p[k], p[(k + 1) % 4], tip], float)
                n = np.cross(q[1] - q[0], q[2] - q[0])
                m.add([q], [n / np.linalg.norm(n)], PANE if k % 2 else GLASS)
    # The hall, with a glass front that leans.
    x0, x1, y0, y1 = -.6, 33.0, WEST, 77.5
    line = [(81.0, 8.3), (78.0, 19.0), (77.2, 19.6), (75.5, 19.6), (69.0, 16.2), (WEST, 16.2)]
    sweep(m, line[:3][::-1], x0, x1, 1, PANE)
    sweep(m, line[2:][::-1], x0, x1, 1, LEAD)
    for x in np.arange(x0, x1 + .1, 2.4):
        sweep(m, [(v + .08, z) for v, z in line[:3][::-1]], min(x, x1 - .16), min(x, x1 - .16) + .16, 1, CONCRETE)
    for u, s in ((x0, -1), (x1, 1)):
        E, R, P = end(u, s)
        m.relief(E, P([(WEST, 8.3), *line[:1], *line[1:]]), -.3, 0, CONCRETE)
    # The open staircase of concrete above the avenue.
    for u, v, r, z in ((-40.5, 98.5, 2.4, 23.8), (-45.6, 97.2, 1.5, 21.0), (-51.5, 97.8, 1.8, 14.5)):
        m.lathe((u, v, 0), [(r, 8.3), (r, z), (0, z)], 14, ROCK, flat=False)
    prism(m, soft(rect(-50.5, -40.0, 95.6, 98.4), .8), 12.2, 13.6, ROCK)
    prism(m, soft(rect(-46.0, -39.0, 99.0, 101.5), .8), 17.0, 19.2, ROCK)


ROUND = [(-65.7, 41.5), (-65.76, 34.5), (-65.87, 32.7), (-65.28, 31.2), (-64.36, 29.6), (-63.5, 28.9), (-56.6, 26.4), (-54.9, 26.2), (-53.4, 26.6), (-52.2, 27.4), (-51.0, 28.5), (-50.3, 30.0), (-47.4, 39.98), (-47.4, 41.5)]


def caserne_massena(m, plans):
    massena_block(m)
    for s in (-1, 1):
        massena_side(m, s)
    massena_deck(m)
    massena_slab(m)
    massena_podium(m)
    # The low round room at the corner of the avenue: a wall, a gap, and a parapet that stands out over it.
    shape = Polygon(ROUND)
    prism(m, shape.buffer(-.6), -1.5, 7.2, ROCK, False, False)
    prism(m, shape.buffer(-1.4), 7.2, 8.6, GLASS, False, False)
    prism(m, shape, 8.6, 12.8, ROCK)
    # Humps of paving stones on the forecourt.
    for u, v, r, h in HUMPS:
        m.lathe((u, v, 0), [(r, -.35), (r * .93, h * .30), (r * .78, h * .58), (r * .55, h * .82), (r * .28, h * .96), (0, h)], 18, LEAD, wide=(1.35, 1), along=np.array([0, 1.0, 0]))
        for k in range(1, 6):
            a = k / 6 * math.pi / 2
            m.lathe((u, v, 0), [(r * math.cos(a) * 1.004, h * math.sin(a) - .012), (r * math.cos(a) * 1.004, h * math.sin(a) + .012)], 18, DARK, wide=(1.35, 1), along=np.array([0, 1.0, 0]))
    arch = {x: rect(x - w / 2, x + w / 2, 0, HIGH) for x, w in GATES}
    FS.garage(m, ROOM, [x for x, _ in GATES], lambda x: arch[x], CEILING, PIERS[1:6], (-24.3, 5.8, 23.8), (-12.3, 21.5), 16.5, BLUE, FRONT + .35)
    room = shapely.union_all([rect(ROOM[0], ROOM[2], ROOM[1], ROOM[3]), *[rect(x - w / 2, x + w / 2, FRONT - .2, ROOM[1] + .1) for x, w in GATES]])
    solid = shapely.union_all([rect(-HALF, HALF, FRONT, WEST), rect(-63.2, HALF - .5, EAST + 2.2, WEST), Polygon([(-62.2, WEST), (38.5, WEST), (38.3, 121.1), (-55.0, 121.0), (-58.6, 97.8)]), Polygon(ROUND).buffer(-.6)])
    solid = solid.difference(rect(-HALF, -36.8, 34.2, EAST + 2.2)).difference(room)
    piers = [rect(x - .65, x + .65, 5.6, FRONT + .1) for x in PIERS]
    return shapely.union_all([solid, *piers])


# --- All of them --------------------------------------------------------------------------------------------------------------

PLACES = {"caserne_massena": MASSENA}

FS.register("caserne_massena", MASSENA, shapely.union_all([rect(-35.2, 34.9, -.2, FRONT + .2), rect(ROOM[0], ROOM[2], FRONT, ROOM[3] + .1)]), [[(-30.0, -4.0), (29.5, -4.0)]],
    [[(u - r, v), (u + r, v)] for u, v, r, _ in HUMPS])


def walks(name):
    """What stops a car or a person besides the houses. Quads in Lambert 93."""
    low = [(v, z) for v, z in HULL[::2]]
    q = [[(-HALF, a[0], a[1]), (HALF, a[0], a[1]), (HALF, b[0], b[1]), (-HALF, b[0], b[1])] for a, b in zip(low[:-1], low[1:])]
    q += [[(-HALF, 0, 8.2), (HALF, 0, 8.2), (HALF, 0, 18.1), (-HALF, 0, 18.1)], [(-HALF, 0, CEILING), (HALF, 0, CEILING), (HALF, ROOM[3], CEILING), (-HALF, ROOM[3], CEILING)]]
    q += [[(x - w / 2, v, HIGH), (x + w / 2, v, HIGH), (x + w / 2, v, 8.0), (x - w / 2, v, 8.0)] for x, w in GATES for v in (FRONT, ROOM[1])]
    for u, v, r, h in HUMPS:
        for a in np.arange(6) * math.pi / 3:
            c = [(u + 1.35 * k * r * math.cos(t), v + k * r * math.sin(t), z) for k, z, t in ((1, -.35, a), (1, -.35, a + math.pi / 3), (.55, h * .82, a + math.pi / 3), (.55, h * .82, a))]
            q.append(c)
        q.append([(u - .7 * r, v - .5 * r, h * .9), (u + .7 * r, v - .5 * r, h * .9), (u + .7 * r, v + .5 * r, h * .9), (u - .7 * r, v + .5 * r, h * .9)])
    return there(q, PLACES[name])


def build(name, homes, survey, part=0):
    return placed(PLACES[name], globals()[name], homes, survey, part)
