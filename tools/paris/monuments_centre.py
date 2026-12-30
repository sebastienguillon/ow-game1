"""Monuments of the centre for bake.py: the Élysée, the Centre Pompidou, the Forum des Halles as it was in 1984, the gates of Saint-Denis and Saint-Martin,
the stock exchange and the courts of the Palais de Justice.

Ground plans and heights are those of the register and the laser scan, where they have them. The Élysée is left out of both: its walls are as high as a house of its time.
The Forum of 1979 made way for a new roof in 2016 and is in no survey: its place is that of the roof, its sizes are those of old plans, and everything else is a free version.
Local coordinates (m): u and v as said for each building, z up from the ground.
"""
import math

import numpy as np
import shapely
from shapely.geometry import LineString, Point, Polygon, box

import louvre as LV
import palaces as PA
import towers as TW
from churches import GOLD, SLATE, between, column, opening, pediment, plane, round_top, tent
from churches_west import order
from louvre import BRONZE, PAINT, balustrade
from monuments import ROSE, SCARLET, lettering, steps
from monuments_east import BRICK
from monuments_south import AZURE, CONCRETE, bars
from monuments_west import PANE, dressed, shell, tall_roof
from notre_dame import DARK, GLASS, IRON, LEAD, STONE, UP, WOOD, Frame, wall
from palaces import FLAT, VERDIGRIS
from towers import ALUMINIUM, SMOKE

LEAF, MIMOSA = 29, 30                     # the green and the yellow of the pipes of the Centre Pompidou

LV.STYLES.update({
    # A great house of the 18th century between court and garden.
    "hotel": dict(pitch=3.5, floors=[(.7, 3.5, "arch", None, 1, 1.5), (6.1, 3.4, "flat", "flat", 1, 1.4)], order=[], ledges=[(.0, .5, .15), (4.9, .5, .3)], rail=11.0),
    "hotel_low": dict(pitch=3.7, floors=[(.7, 3.7, "arch", None, 1, 1.7)], order=[(.3, 5.0, .6, .16, 0)], ledges=[(.0, .5, .15), (5.2, .5, .3)], rail=6.4),
    # The stock exchange behind its columns.
    "bourse": dict(pitch=4.4, floors=[(.8, 4.4, "arch", None, 1, 1.9), (7.0, 3.6, "arch", None, 1, 1.9)], order=[], ledges=[(6.0, .5, .25)], rail=None),
    # The courts: a base of rough stone, tall windows for the courtrooms, small ones under the roof.
    "justice": dict(pitch=4.5, floors=[(1.6, 2.6, "arch", "", 1, 1.5), (6.4, 5.4, "arch", "", 1, 1.7), (13.6, 2.4, "flat", "flat", 1, 1.4)], order=[(5.4, 12.6, .7, .22, 0)],
        ledges=[(.0, .7, .2), (4.8, .6, .35), (12.7, .7, .4)], rail=None),
    "justice_plain": dict(pitch=4.2, floors=[(1.4, 2.8, "flat", "", 1, 1.4), (6.2, 3.8, "flat", "", 1, 1.4), (12.2, 2.6, "flat", "", 1, 1.3)], order=[],
        ledges=[(.0, .5, .15), (5.2, .4, .2)], rail=None),
    # Towards the Quai de l'Horloge the old palace, as the 19th century thought that it had looked.
    "conciergerie": dict(pitch=5.2, floors=[(3.2, 2.8, "arch", "", 1, 1.5), (8.4, 5.2, "arch", None, 1, 2.4)], order=[(-1.0, 14.0, .9, .5, 0)], ledges=[(7.2, .4, .25)], rail=None)})


# --- The Élysée -------------------------------------------------------------------------------------------------------------------

def elysee(m, plans):
    """Mollet, 1722: a house between a court on Rue du Faubourg Saint-Honoré and a garden. u: from the garden to the street, v: towards Avenue de Marigny."""
    whole = plans["0000000245171830"].buffer(.02)
    body = whole.intersection(box(-42, -23.6, -21.3, 21.3))
    middle = body.intersection(box(-42, -8.0, -21.3, 6.6))
    ends = PA.less(body, [middle])
    halls = whole.intersection(box(-73, 21.3, -28.0, 48))                                      # the ballroom and the winter garden, built since
    east = whole.intersection(box(-45, -60, -9.0, -23.6))
    street = whole.intersection(Polygon([(14.5, -60), (41, 50), (55, 50), (55, -60)]))
    wings = PA.less(whole, [body, halls, east, street])
    kind = dressed(m, lambda p, n: "hotel", bare=4)
    low = dressed(m, lambda p, n: "hotel_low", bare=9)
    mansard = lambda y: [(.8, y + .5), (2.8, y + 4.0), (5.2, y + 5.2)]
    shell(m, [(ends, 11.0, mansard(11.0), kind), (middle, 14.4, [(.8, 14.9), (3.4, 18.6), (5.4, 19.4)], kind), (halls, 6.4, FLAT, low),
        (east, 11.0, mansard(11.0), kind), (wings, 6.4, FLAT, low), (street, 6.4, [(.6, 6.8), (4.0, 8.6)], low)])
    # The two fronts of the house: columns by the door in the court, a balcony on the garden.
    F = Frame((-21.2, -.9, 0), (1, 0, 0))
    order(m, F, (-5.4, -2.0, 2.0, 5.4), .3, 4.6, .36, 1.4, -6.1, 6.1, 1.0, .4)
    m.block(F, -6.1, 6.1, -.6, .3, 0, 2.2)
    steps(m, F, -6.1, 6.1, 3.6, 2.2, -.4, .3, 3)
    balustrade(m, F, -6.1, 6.1, 5.9, 1.0, 1.7, 3.0)
    order(m, F, (-5.4, -2.0, 2.0, 5.4), 6.2, 4.8, .3, .35, -6.1, 6.1, 1.2, .4)
    m.relief(F, box(-2.6, 14.4, 2.6, 16.2), -.6, -.1)
    m.buds(F.at([[-1.2, 16.4], [0, 16.8], [1.2, 16.4]], -.3), (.8, .4, .7))
    m.lathe(F.at([0, 0], -4.0), [(.08, 18.8), (.05, 26.0), (0, 26.1)], 6, PAINT)
    for x0, x1, finish in ((.05, .85, AZURE), (.85, 1.65, PAINT), (1.65, 2.45, SCARLET)):       # the flag
        G = Frame(F.at([0, 0], -4.0), (0, 1, 0))
        m.relief(G, box(x0, 24.2, x1, 25.9), -.02, .02, finish, back=True, sides=False)
    # The gate on the street: an arch between columns in a wall that bows inwards.
    a, b = np.array([35.9, 1.2]), np.array([32.3, -21.4])
    d = (a - b) / np.linalg.norm(a - b)
    out = np.array([d[1], -d[0]])
    if out[0] < 0:
        out = -out
    F = Frame((*(np.array([36.2, -1.6]) - out * .4), 0), (*out, 0))
    gate = round_top(3.6, 6.6, 0, -1.0)
    m.relief(F, gate, -.6, -.55, WOOD, sides=False)
    wall(m, F, 0, box(-6.4, -1.0, 6.4, 9.6), [gate], .7)
    wall(m, Frame(F.at([0, 0], -4.0), -F.n), 0, box(-6.4, -1.0, 6.4, 9.6), [gate], .7)
    for e in (-6.4, 6.4):
        m.block(F, e - .02, e + .02, -1.0, 9.6, -4.0, 0)
    order(m, F, (-5.6, -3.6, 3.6, 5.6), .2, 7.0, .42, .7, -6.4, 6.4, 1.6, .5)
    m.relief(F, box(-6.4, 9.58, 6.4, 9.6), -4.0, 1.2)
    TW.floor(m, Polygon(np.stack([F.at([x, 0], z)[:2] for x, z in ((-6.4, -4.0), (6.4, -4.0), (6.4, .2), (-6.4, .2))])), 9.4, 9.6, STONE)
    m.block(F, -3.4, 3.4, 9.6, 10.6, -1.4, .3)
    m.buds(F.at([[-4.6, 10.4], [4.6, 10.4]], .2), (.8, .5, .8))
    return whole


# --- The Centre Pompidou -----------------------------------------------------------------------------------------------------------

def pipe(m, points, r, finish, n=10):
    """A tube with corners through points."""
    P = np.asarray(points, float)
    for a, b in zip(P[:-1], P[1:]):
        d = (b - a) / max(np.linalg.norm(b - a), 1e-9)
        e = np.cross(d, UP if abs(d[2]) < .9 else np.array([1.0, 0, 0]))
        e /= np.linalg.norm(e)
        g = np.cross(d, e)
        t = np.arange(n + 1) * 2 * np.pi / n
        ring = np.cos(t)[:, None] * e + np.sin(t)[:, None] * g
        a_, b_ = a - d * r * .4, b + d * r * .4
        q = np.stack([a_ + ring[:-1] * r, a_ + ring[1:] * r, b_ + ring[1:] * r, b_ + ring[:-1] * r], axis=1)
        nn = np.stack([ring[:-1], ring[1:], ring[1:], ring[:-1]], axis=1)
        m.quads(q, nn, finish)
        for c, way in ((a_, -d), (b_, d)):
            m.add(np.stack([np.tile(c, (n, 1)), c + ring[:-1] * r, c + ring[1:] * r], axis=1), np.tile(way, (n, 1)), finish)


def pompidou(m, plans):
    """Piano and Rogers, 1977: six floors between two walls of steel tubes, with all that other houses hide on the outside. u: along it to the north-east; v: towards the square.
    z from the square, which lies 3.4 m below Rue du Renard."""
    W, E = 21.4, -23.4                                                                          # the main columns on both sides
    top, frames = 42.0, -83.2 + 12.8 * np.arange(14)

    def floors(F, h):
        """Glass between the edges of the floors."""
        for k in range(6):
            y = 7.0 * k
            m.block(F, -h, h, y - (1.0 if k else 3.0), y, -.4, .25, PAINT)
            m.relief(F, box(-h, y, h, y + 6.0), -.35, -.3, SMOKE, sides=False)
            for x in np.arange(-h, h + .1, 3.2):
                m.block(F, x - .06, x + .06, y, y + 6.0, -.3, .05, PAINT)
            m.block(F, -h, h, y + 2.9, y + 3.05, -.3, 0, PAINT)
        m.block(F, -h, h, top - 1.0, top, -.4, .25, PAINT)
    A = Frame((0, W - 1.4, 0), (0, 1, 0))                                                        # x = -u
    B = Frame((0, E + 1.4, 0), (0, -1, 0))                                                       # x = u
    for F in (A, B):
        floors(F, 82.6)
    for u, way in ((-82.6, -1), (82.6, 1)):                                                      # both ends
        floors(Frame((u, (W + E) / 2, 0), (way, 0, 0)), (W - E) / 2 - 1.4)
    LV.flat(m, box(-83.2, E, 83.2, W), top)
    # The frames: thick columns, a short arm at every floor, and a thin tie rod at its outer end.
    for u in frames:
        for v, out in ((W, 29.0), (E, -31.0)):
            m.lathe((u, v, 0), [(.42, -3.0), (.42, top + .6), (0, top + .7)], 8, PAINT)
            m.lathe((u, out, 0), [(.12, 3.6), (.12, top + 2.6)], 5, PAINT)
            for y in 7.0 * np.arange(1, 7) - .6:
                bars(m, (u, v - math.copysign(1.4, v), y - .2), (u, v + math.copysign(1.2, v), y), .38, PAINT)
                bars(m, (u, v + math.copysign(1.0, v), y), (u, out, y + .45), .18, PAINT)
        bars(m, (u, E, top + 2.4), (u, W + 7.6, top + 2.4), .2, PAINT)                              # the trusses above the roof
        bars(m, (u, W, top), (u, W + 7.6, top + 2.4), .12, PAINT)
        bars(m, (u, W, top), (u, W - 8.0, top + 2.4), .12, PAINT)
    for out in (29.0, -31.0):
        for k in range(1, 7):
            y = 7.0 * k - .15
            bars(m, (frames[0], out, y), (frames[-1], out, y), .13, PAINT)
        for i in range(13):
            for k in range(1, 6):
                a, b = frames[i], frames[i + 1]
                if (i % 3 != 1 or out < 0) and (i + k) % 2:
                    bars(m, [(a, out, 7.0 * k), (b, out, 7.0 * k)], [(b, out, 7.0 * k + 6.9), (a, out, 7.0 * k + 6.9)], .055, PAINT)
    # The open walks on the side of the square, with railings, and the tubes of glass on some of them.
    for k in range(1, 6):
        y = 7.0 * k - .1
        TW.floor(m, box(-83.2, W + .6, 83.2, W + 4.4), y - .35, y, ALUMINIUM)
        bars(m, [(-83.2, W + 4.3, y + 1.1), (-83.2, W + 4.3, y + .55)], [(83.2, W + 4.3, y + 1.1), (83.2, W + 4.3, y + .55)], .035, PAINT)
        for i in range(13):
            if (i * 5 + k * 3) % 4 != 1:
                pipe(m, [(frames[i] + .2, W + 2.4, y + 1.6), (frames[i + 1] - .2, W + 2.4, y + 1.6)], 1.55, PANE, 12)
                for t in np.arange(frames[i] + 1.6, frames[i + 1], 3.2):
                    pipe(m, [(t - .1, W + 2.4, y + 1.6), (t + .1, W + 2.4, y + 1.6)], 1.62, PAINT, 12)
    # The caterpillar: the moving stairs in a tube of glass with a red belly.
    line, u, y = [(76.0, 1.4)], 66.0, 1.4
    for k in range(5):
        line += [(u, y), (u - 14.4, y + 7.0)]
        u, y = u - 14.4 - 11.2, y + 7.0
    line.append((line[-1][0] - 6.0, y))
    P = np.array([(a, 32.9, b + .9) for a, b in line])
    pipe(m, P, 1.75, PANE, 14)
    pipe(m, P - UP * 1.55, .62, SCARLET, 8)
    for a, b in zip(P[:-1], P[1:]):
        d = (b - a) / np.linalg.norm(b - a)
        for t in np.arange(.8, np.linalg.norm(b - a), 1.6):
            pipe(m, [a + d * (t - .05), a + d * (t + .05)], 1.82, PAINT, 14)
    for u in frames[1:-1]:
        y = np.interp(-u, [-q[0] for q in line], [q[1] for q in line])
        bars(m, (u, 29.0, y - .9), (u, 34.6, y - .9), .12, PAINT)
        bars(m, (u, 34.6, y - .9), (u, 29.0, y + 6.0), .05, PAINT)
    # Rue du Renard: blue for the air, green for the water, yellow for the current, red for the lifts.
    s = 3.2                                                                                      # the street
    rng = np.random.default_rng(1977)
    for i in range(13):
        a, b = frames[i], frames[i + 1]
        lift = i in (3, 10)
        if lift:
            m.block(B, a + .9, a + 6.4, s, 49.0, 1.6, 9.0, SCARLET)
            m.block(B, a + 6.8, b - .9, s, 46.0, 1.6, 6.4, ALUMINIUM)
            for y in np.arange(s + 3, 46, 7.0):
                m.block(B, a + .8, b - .8, y, y + .5, 1.5, 9.1, PAINT)
            continue
        for k, u in enumerate(np.arange(a + 1.5, b - .9, 2.55)):
            blue = (i * 3 + k) % 4 != 3
            r = (.95 if k % 2 == 0 else .7) if blue else .42
            v = E - 2.6 - 2.0 * (k % 2)
            low = s if i % 2 == 0 or not blue else s + 7.0 * int(rng.integers(1, 3))
            tall = top + (3.4 if blue else 1.6)
            pts = [(u, v, low - .5), (u, v, tall), (u, E + 9.0, tall)] if blue else [(u, v, s - 1), (u, v, tall)]
            pipe(m, pts, r, AZURE if blue else LEAF if k % 2 else MIMOSA, 10)
            if blue:
                for y in 7.0 * np.arange(1, 6) + 4.6:
                    if y > low + 1:
                        pipe(m, [(u, v, y), (u, E + 1.0, y)], r * .7, AZURE, 8)
        for k in range(3):
            u = a + 2.6 + k * .75
            pipe(m, [(u, -29.6, s - 1), (u, -29.6, top + .6), (u, E + 2, top + .6)], .22, LEAF, 6)
        m.block(B, b - 3.4, b - 1.0, s, top - 2, 5.4, 6.2, MIMOSA if i % 3 == 0 else ALUMINIUM)
    # The machines on the roof.
    for k, u in enumerate((-71.0, -45.0, -19.0, 7.0, 45.5, 70.5)):
        m.block(Frame((u, -7.0, 0), (0, -1, 0)), -9.0, 9.0, top, top + 4.6, -8.0, 8.0, AZURE)
        TW.floor(m, box(u - 9.0, -15.0, u + 9.0, 1.0), top + 4.5, top + 4.6, AZURE)
        for t in (-1.6, 1.6):
            pipe(m, [(u + t, -2.0, top + 4.6), (u + t, -2.0, top + 8.0), (u + t, 5.0, top + 8.0)], 1.1, PAINT, 10)
    for u in (-46.0, -34.0, -21.0, -8.0):
        m.lathe((u, -25.6, 0), [(4.3, top + 1), (4.3, top + 5.0), (3.1, top + 9.0), (3.4, top + 12.0), (2.9, top + 12.0), (2.6, top + 9.0)], 16, PAINT)
        LV.flat(m, Point(u, -25.6).buffer(2.8, 4), top + 9.0, DARK)
    m.block(Frame((49.0, 23.0, 0), (0, 1, 0)), -4.6, 4.6, top, top + 6.4, -3.0, 3.0, SCARLET)
    # The ventilators that look out of the ground like those of a ship.
    for u in (-80.2, -76.6, -73.2, 72.6, 76.2, 79.4):
        pipe(m, [(u, -34.2, s - 1), (u, -34.2, s + 6.6), (u, -35.8, s + 7.8)], 1.05, PAINT, 12)
        m.lathe((u, -34.2, 0), [(1.3, s - .2), (1.3, s + .5), (1.05, s + .6)], 12, PAINT)
    return shapely.union_all(list(plans.values()))


# --- The Forum des Halles ------------------------------------------------------------------------------------------------------------

# The crater of 1979, and the pavilions of 1983 along Rue Rambuteau and Rue Pierre-Lescot.
CRATER = Polygon([(-56, -34), (24, -34), (34, -24), (34, 34), (22, 46), (-56, 46)])
UMBRELLAS = [((46.0, 54.0), (46.0, -30.0), 23.0), ((34.0, -44.0), (-64.0, -44.0), 22.0)]          # the inner edge from a to b, and how deep


def forum(m, plans):
    """Vasconi and Pencréac'h, 1979: a shopping centre that goes down four floors around an open square, under cascades of glass between white ribs. Willerval, 1983:
    pavilions like umbrellas of steel and mirrors along two of the streets. u: towards Rue Rambuteau, v: towards the gardens. z from the street."""
    deep, tier = 4.4, 5.6
    edge = CRATER
    for k in range(3):
        y = -deep * k
        inner = edge.buffer(-tier, join_style="mitre")
        c = np.array(shapely.geometry.polygon.orient(edge, 1.0).exterior.coords)
        i = np.array(shapely.geometry.polygon.orient(inner, 1.0).exterior.coords)
        for a, b, a2, b2 in zip(c[:-1], c[1:], i[:-1], i[1:]):
            l = np.linalg.norm(b - a)
            n = max(int(round(l / 2.4)), 1)
            t = np.linspace(0, math.pi / 2, 7)
            # A quarter of a round vault: it leaves the wall level and ends upright on the floor below.
            f = [(math.sin(q), -deep * (1 - math.cos(q)) ) for q in t]
            at = lambda s, q: np.array([*((a + (b - a) * s) * (1 - f[q][0]) + (a2 + (b2 - a2) * s) * f[q][0]), y + f[q][1]])
            for q in range(6):
                P = [at(0, q), at(1, q), at(1, q + 1), at(0, q + 1)]
                nn = np.cross(P[1] - P[0], P[3] - P[0])
                nn *= 1 if nn[2] > 0 else -1
                m.quads([P], [nn / np.linalg.norm(nn)], PANE)
            for s in np.linspace(0, 1, n + 1):
                R = np.array([at(s, q) for q in range(7)])
                bars(m, R[:-1] + UP * .03, R[1:] + UP * .03, .09, PAINT)
            for q in (2, 4, 6):
                bars(m, at(0, q) + UP * .03, at(1, q) + UP * .03, .05, PAINT)
        TW.floor(m, inner.difference(inner.buffer(-1.6, join_style="mitre")), y - deep - .3, y - deep, STONE)
        edge = inner.buffer(-1.6, join_style="mitre")
    floor = -deep * 3 - .02
    LV.flat(m, edge.buffer(1.8, join_style="mitre"), floor, STONE)
    # Pygmalion, in pink marble.
    m.lathe((-12, 4, 0), [(2.2, floor), (2.2, floor + .5), (1.5, floor + .6), (1.2, floor + 2.0), (1.6, floor + 3.0), (.7, floor + 4.2), (.5, floor + 5.0), (0, floor + 5.4)], 9, ROSE)
    # The railing around it.
    ring = np.array(shapely.geometry.polygon.orient(CRATER.buffer(.25, join_style="mitre"), 1.0).exterior.coords)
    for a, b in zip(ring[:-1], ring[1:]):
        F, l = between(a, b)
        m.block(F, -l / 2, l / 2, -.4, .35, -.2, .12, STONE)
        m.relief(F, box(-l / 2, .35, l / 2, 1.05), -.03, .0, PANE, back=True, sides=False)
        m.block(F, -l / 2, l / 2, 1.05, 1.14, -.07, .07, PAINT)
        for x in np.arange(-l / 2, l / 2, 2.4):
            m.block(F, x - .04, x + .04, .35, 1.05, -.05, .05, PAINT)
    # The umbrellas: a stem of white tubes that opens upwards, mirrors between the ribs, and a flat glass roof.
    plan = [CRATER.buffer(.3, join_style="mitre")]
    for a, b, wide in UMBRELLAS:
        a, b = np.array(a), np.array(b)
        l = np.linalg.norm(b - a)
        d = (b - a) / l
        out = np.array([d[1], -d[0]])                                                          # away from the crater
        if out @ (np.array([-10.0, 5.0]) - a) > 0:
            out = -out
        n = int(round(l / 9.8))
        for i in range(n):
            c = a + d * (i + .5) * l / n + out * wide / 2
            high = 11.4 + 1.6 * ((i * 2 + 1) % 3 == 0)
            half, deep_ = l / n / 2, wide / 2
            # The outline of an umbrella from the stem to its rim: (share of the half width, height).
            line = [(.62, -.6), (.62, 3.2), (.66, 5.4), (.76, 7.4), (.90, 8.8), (1.0, 9.4), (1.0, 10.1)]
            for (r0, y0), (r1, y1) in zip(line[:-1], line[1:]):
                q = lambda r, y: [np.array([*(c + d * e * half * min(r + .25, 1.0) + out * f * deep_ * r), y]) for e, f in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
                p0, p1 = q(r0, y0), q(r1, y1)
                for s in range(4):
                    P = [p0[s], p0[(s + 1) % 4], p1[(s + 1) % 4], p1[s]]
                    nn = np.cross(P[1] - P[0], P[3] - P[0])
                    mid = np.mean(P, axis=0)[:2] - c
                    nn *= 1 if nn[:2] @ mid > 0 else -1
                    m.quads([P], [nn / np.linalg.norm(nn)], SMOKE if y1 > 3.3 and y1 < 9.5 else PAINT if y1 > 9.5 else SMOKE)
                    k = 5 if s % 2 == 0 else 9
                    for w in np.linspace(0, 1, k + 1):
                        bars(m, P[0] * (1 - w) + P[1] * w, P[3] * (1 - w) + P[2] * w, .06, PAINT)
            rim = [np.array([*(c + d * e * half + out * f * deep_), 10.1]) for e, f in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
            tip = [np.array([*(c + d * e * half * .25 + out * f * deep_ * .45), high]) for e, f in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
            for s in range(4):
                P = [rim[s], rim[(s + 1) % 4], tip[(s + 1) % 4], tip[s]]
                nn = np.cross(P[1] - P[0], P[3] - P[0])
                nn *= 1 if nn[2] > 0 else -1
                m.quads([P], [nn / np.linalg.norm(nn)], PANE)
                for w in np.linspace(0, 1, 5):
                    bars(m, P[0] * (1 - w) + P[1] * w, P[3] * (1 - w) + P[2] * w, .07, PAINT)
            m.quads([tip], [UP], PAINT)
        plan.append(Polygon([a + out * wide * .19, b + out * wide * .19, b + out * wide * .81, a + out * wide * .81]))
    return shapely.union_all(plan)


PITS = []                                                                  # those of other scripts (memorials.py)


def pits():
    """Where the ground is open, for bake.py (Lambert 93). The first one is that of the Halles."""
    x, y, angle, _, _ = PLACES["forum"]
    t = math.radians(angle)
    turn = np.array([[math.cos(t), math.sin(t)], [-math.sin(t), math.cos(t)]])
    return [shapely.transform(CRATER, lambda q: q @ turn + [x, y]), *PITS]


# --- The gates of Louis XIV ----------------------------------------------------------------------------------------------------------------

def trophies(m, F, x, y0, y1, half, luck=0):
    """Arms and armour hung up on top of each other."""
    rng = np.random.default_rng(100 + luck)
    n = int((y1 - y0) / .85)
    for k in range(n):
        y = y0 + (k + .5) * (y1 - y0) / n
        w = half * (1 - .55 * (y - y0) / (y1 - y0))
        m.buds(F.at([[x + float(rng.uniform(-.25, .25)) * w + e * w * .5, y + float(rng.uniform(-.2, .2))] for e in (-1, 0, 1)], .12), (w * .42, .3, .5))


def denis(m, plans):
    """Blondel, 1672, for the crossing of the Rhine: one arch as wide as the wall on each side of it, in a square of 24 m. u: along the gate; both fronts are alike."""
    half, deep, top = 12.4, 3.4, 24.6
    whole = box(-half, -deep, half, deep)
    arch = round_top(8.2, 15.4 + 1.5, 0, -1.5, 12)
    doors = [round_top(1.75, 3.6 + 1.5, x, -1.5, 5) for x in (-8.6, 8.6)]
    for way in (1, -1):
        F = Frame((0, deep * way, 0), (0, way, 0))
        wall(m, F, 0, box(-half, -1.5, half, top), [arch, *doors], .6)
        m.relief(F, arch.buffer(.75, join_style="mitre").difference(arch).intersection(box(-9, 5.6, 9, 20)), 0, .22)
        for e in (-1, 1):
            m.block(F, e * 8.6 - 3.1, e * 8.6 - .95, -1.5, 6.0, 0, .55)                             # the base around the small doors
            m.block(F, e * 8.6 + .95, e * 8.6 + 3.1, -1.5, 6.0, 0, .55)
            m.block(F, e * 8.6 - .95, e * 8.6 + .95, 3.7, 6.0, 0, .55)
            m.ledge(F, e * 8.6 - 3.2, e * 8.6 + 3.2, 5.9, .55, .55, .3)
            # A pyramid with trophies up to the beam, and a figure at its foot.
            m.relief(F, Polygon([(e * 8.6 - 2.1, 6.4), (e * 8.6 + 2.1, 6.4), (e * 8.6 + .8, 18.6), (e * 8.6 - .8, 18.6)]), 0, .4)
            trophies(m, F.moved(z=.4), e * 8.6, 8.4, 18.0, 1.7, int(e + 2 + way))
            figures_at(m, F, e * 8.6, 6.4, .5, 2.6)
        m.relief(F, box(-5.6, 16.6, 5.6, 20.2), 0, .15)                                              # the crossing of the Rhine
        rng = np.random.default_rng(1672)
        m.buds(F.at(np.column_stack([rng.uniform(-5.0, 5.0, 26), rng.uniform(17.0, 19.6, 26)]), .3), (.42, .34, .55))
        for s in (-1, 1):                                                                              # a flying figure in each corner of the arch
            m.buds(F.at([[s * 4.6, 13.6], [s * 3.9, 14.8], [s * 5.0, 12.4]], .2), (.5, .4, .7))
        m.ledge(F, -half - .1, half + .1, 20.4, .6, 0, .45)
        m.ledge(F, -half - .3, half + .3, 22.2, 1.0, 0, 1.0)
        m.relief(F, box(-half + .3, 23.3, half - .3, top), 0, .1)
        letters(m, F, "LVDOVICO MAGNO", 0, 21.15, .85, .06)
        for x in np.arange(-half + 1.0, half, 1.45):
            m.block(F, x - .2, x + .2, 21.75, 22.4, 0, .62)
    for e in (-1, 1):
        F = Frame((half * e, 0, 0), (e, 0, 0))
        wall(m, F, 0, box(-deep, -1.5, deep, top), [], .4)
        for y, h, out in ((5.9, .55, .3), (20.4, .6, .45), (22.2, 1.0, 1.0)):
            m.ledge(F, -deep - out * .3, deep + out * .3, y, h, 0, out)
    G = Frame((0, 0, 0), (0, 1, 0))
    lining(m, G, 8.2, 15.4, deep, 0, 12)
    for x in (-8.6, 8.6):
        lining(m, G, 1.75, 3.6, deep, x, 5)
    LV.flat(m, whole, top)
    return whole.difference(shapely.union_all([box(-4.1, -9, 4.1, 9), box(-9.47, -9, -7.73, 9), box(7.73, -9, 9.47, 9)]))


def lining(m, F, w, high, deep, x=0.0, n=8, finish=STONE):
    """The inside of a passage through a wall that is 2 * deep thick: its two sides and the round ceiling. high: at the top of the arch."""
    line = np.array(round_top(w, high + 1.5, x, -1.5, n).exterior.coords)[:-1]
    for a, b in zip(line, np.roll(line, -1, axis=0)):
        if a[1] < -1.4 and b[1] < -1.4:
            continue
        mid = np.array([x, high - w / 2]) - (a + b) / 2
        d = b - a
        nn = np.array([d[1], -d[0]]) / np.hypot(*d)
        nn *= 1 if nn @ (mid if (a[1] + b[1]) / 2 > high - w / 2 else np.array([mid[0], 0.0])) > 0 else -1
        P = F.at(np.array([a, b, b, a]), np.array([-deep, -deep, deep, deep]))
        m.quads([P], [F.r * nn[0] + UP * nn[1]], finish)


def letters(m, F, word, x, y, high, out, finish=LV.BRONZE):
    lettering(m, word, x, y, out, high, finish, F)


def figures_at(m, F, x, y, z, high):
    """A seated figure."""
    m.block(F, x - high * .32, x + high * .32, y, y + high * .3, z - .3, z + high * .34)
    m.buds(F.at([[x, y + high * .5], [x - high * .12, y + high * .3], [x + high * .12, y + high * .3]], z + high * .1), (high * .24, high * .24, high * .28))
    m.buds(F.at([[x, y + high * .84]], z + high * .1), (high * .1, high * .1, high * .13))


def martin(m, plans):
    """Bullet, 1674: three arches in rough blocks, as if worms had eaten at them, under a tall inscription. u: along the gate."""
    half, deep, top = 9.1, 2.75, 17.4
    whole = box(-half, -deep, half, deep)
    arch = round_top(4.7, 10.6 + 1.5, 0, -1.5, 10)
    sides = [round_top(2.6, 5.4 + 1.5, x, -1.5, 6) for x in (-5.75, 5.75)]
    for way in (1, -1):
        F = Frame((0, deep * way, 0), (0, way, 0))
        wall(m, F, 0, box(-half, -1.5, half, top), [arch, *sides], .5)
        ways = shapely.union_all([arch, *sides]).buffer(.05)
        for k, y in enumerate(np.arange(-.2, 11.0, .86)):                                              # the blocks, course by course
            for x in np.arange(-half + (.0 if k % 2 else -.75), half, 1.5):
                q = box(max(x + .05, -half), y + .05, min(x + 1.45, half), y + .81).difference(ways)
                for g in shapely.get_parts(q):
                    if g.geom_type == "Polygon" and g.area > .25:
                        m.relief(F, g, 0, .14)
        for x, w in ((-5.75, 3.0), (5.75, 3.0)):                                                        # the reliefs beside the top of the great arch
            m.relief(F, box(x - w, 7.2, x + w, 10.6).difference(arch.buffer(.5)), .1, .24)
            rng = np.random.default_rng(int(1674 + x * 4 + way))
            pts = np.column_stack([rng.uniform(x - w + .5, x + w - .5, 16), rng.uniform(7.6, 10.2, 16)])
            pts = pts[~shapely.contains_xy(arch.buffer(.7), pts)]
            m.buds(F.at(pts, .3), (.32, .26, .46))
        m.ledge(F, -half - .1, half + .1, 11.2, .5, 0, .35)
        for x in np.arange(-half + .6, half, .92):
            m.block(F, x - .16, x + .16, 11.8, 12.6, 0, .5)
        m.ledge(F, -half - .3, half + .3, 12.5, .8, 0, .85)
        m.relief(F, box(-half + 1.4, 13.9, half - 1.4, 16.4), 0, .1)
        for k, word in enumerate(("LVDOVICO MAGNO", "VESONTIONE SEQVANISQVE")):
            letters(m, F, word, 0, 15.3 - k * 1.05, .62, .11)
        m.ledge(F, -half - .1, half + .1, 16.8, .6, 0, .4)
    for e in (-1, 1):
        F = Frame((half * e, 0, 0), (e, 0, 0))
        wall(m, F, 0, box(-deep, -1.5, deep, top), [], .4)
        for y, h, out in ((11.2, .5, .35), (12.5, .8, .85), (16.8, .6, .4)):
            m.ledge(F, -deep - out * .3, deep + out * .3, y, h, 0, out)
        for y in np.arange(-.2, 11.0, .86):
            m.block(F, -deep, deep, y + .05, y + .81, 0, .14)
    G = Frame((0, 0, 0), (0, 1, 0))
    lining(m, G, 4.7, 10.6, deep, 0, 10)
    for x in (-5.75, 5.75):
        lining(m, G, 2.6, 5.4, deep, x, 6)
    LV.flat(m, whole, top)
    return whole.difference(shapely.union_all([box(-2.35, -9, 2.35, 9), box(-7.05, -9, -4.45, 9), box(4.45, -9, 7.05, 9)]))


# --- The stock exchange ---------------------------------------------------------------------------------------------------------------------

def bourse(m, plans):
    """Brongniart, 1826: a temple of money with sixty-four columns around it; the two arms were added in 1903. u: to the east, v: to the north."""
    H, base, cap = (35.8, 25.0), 2.7, 13.4                                                       # half sizes of the old temple; the floor behind the columns; the top of the columns
    arms = box(-21.4, -39.6, 21.0, 39.6)
    old = box(-H[0], -H[1], H[0], H[1])
    whole = old.union(arms)
    walls = whole.buffer(-4.4, join_style="mitre")
    top = 17.3
    # The base and the steps on both short sides.
    ring = shapely.geometry.polygon.orient(whole, 1.0)
    c = np.array(ring.exterior.coords)
    for a, b in zip(c[:-1], c[1:]):
        F, l = between(a, b)
        front = l > 45
        m.block(F, -l / 2, l / 2, -1.6, base, -4.4, 0)
        m.ledge(F, -l / 2 - .1, l / 2 + .1, base - .5, .5, 0, .25)
        n = max(int(round(l / 3.75)), 1)
        for i in range(n + 1):
            x = -l / 2 + .9 + i * (l - 1.8) / n
            if i in (0, n) and ring.exterior.distance(Point(F.at([x, 0], 0)[:2])) > .1:
                continue
            m.block(F, x - .72, x + .72, base, base + .4, -1.6, -.16)
            column(m, F.at([x, base + .4], -.88), .5, cap - base - .4)
        m.block(F, -l / 2, l / 2, cap, cap + 1.3, -1.5, -.25)
        for x in np.arange(-l / 2 + .4, l / 2, .9):
            m.block(F, x - .18, x + .18, cap + 1.35, cap + 1.8, -.4, .35)
        m.ledge(F, -l / 2 - .5, l / 2 + .5, cap + 1.6, .9, -.25, .95)
        m.block(F, -l / 2, l / 2, cap + 2.5, top, -.9, -.3)
        q = F.at(np.array([[-l / 2, cap], [l / 2, cap], [l / 2, cap], [-l / 2, cap]]), np.array([-.2, -.2, -4.6, -4.6]))
        m.quads([q], [-UP], STONE)
        if front:                                                                                      # the wide stairs, between two blocks with a seated figure on each
            m.block(F, -l / 2, -l / 2 + 4.6, -1.6, base - .3, 0, 7.6)
            m.block(F, l / 2 - 4.6, l / 2, -1.6, base - .3, 0, 7.6)
            steps(m, F, -l / 2 + 4.6, l / 2 - 4.6, 7.2, 0, -.9, base, 14)
            for e in (-1, 1):
                figures_at(m, F, e * (l / 2 - 2.3), base - .3, 5.0, 3.6)
    TW.floor(m, whole.difference(walls.buffer(-.3)), base - .1, base, STONE)
    TW.floor(m, whole.buffer(-.4, join_style="mitre").difference(walls.buffer(-1.5)), top - .3, top - .2, LEAD)
    inner = [(walls, 19.4, [(3.0, 20.2)], dressed(m, lambda p, n: "bourse", low=base))]
    shell(m, inner)
    # The roofs: green copper around the long skylight of the trading floor, and a lantern over each arm.
    LV.roof(m, box(-28.0, -19.0, 28.0, 19.0), [(9.0, 25.2), (13.0, 26.6)], 20.2)
    for e in (-1, 1):
        LV.roof(m, box(-16.0, min(e * 14, e * 34), 15.6, max(e * 14, e * 34)), [(6.5, 24.6)], 20.2)
        q = box(-7.4, e * 22 - 5.4, 7.0, e * 22 + 5.4)
        for a, b in zip(np.array(shapely.geometry.polygon.orient(q, 1.0).exterior.coords)[:-1], np.array(shapely.geometry.polygon.orient(q, 1.0).exterior.coords)[1:]):
            F, l = between(a, b)
            m.block(F, -l / 2, l / 2, 23.0, 28.4, -.2, 0, PAINT)
            for x in np.arange(-l / 2 + .5, l / 2 - .8, 1.5):
                m.relief(F, box(x, 25.0, x + 1.1, 28.0), 0, .04, SMOKE)
        LV.roof(m, q.buffer(.5, join_style="mitre"), [(4.8, 31.2)], 28.4)
    tent(m, (-15.0, 0), (15.0, 0), 5.4, 25.8, 28.6, PANE, 4.0)
    for u in np.arange(-15, 15.1, 1.5):
        bars(m, [(u, -5.4, 25.86), (u, 5.4, 25.86)], [(np.clip(u, -11, 11), 0, 28.66)] * 2, .06, PAINT)
    out = [whole] + [box(H[0], -H[1], H[0] + 7.4, -H[1] + 4.6), box(H[0], H[1] - 4.6, H[0] + 7.4, H[1]), box(-H[0] - 7.4, -H[1], -H[0], -H[1] + 4.6), box(-H[0] - 7.4, H[1] - 4.6, -H[0], H[1])]
    return shapely.union_all(out)


# --- The Palais de Justice ------------------------------------------------------------------------------------------------------------------------

def justice(m, plans):
    """A palace of the kings that became the courts of law, rebuilt after every fire. u: down the river towards the Conciergerie's quay, v: towards Place Dauphine;
    the great court on Boulevard du Palais lies at u = 12 to 50, v < 2."""
    whole = shapely.union_all(list(plans.values())).buffer(.05)
    P = lambda *b: whole.intersection(box(*b))
    main = P(1.5, 2.0, 58.0, 24.0)                                                               # behind the great court: the way in
    duc = P(2.3, 130.0, 61.1, 147)                                                                # and the front on the other side, by Duc
    west = PA.less(whole.intersection(box(-85, 93.0, 110, 150).union(box(-85, 78, -48, 150))), [duc])
    horloge = whole.intersection(box(58, 40, 125, 93))
    hall = P(52, -46, 90.5, 32.0)                                                                # the Salle des Pas-Perdus, under two round roofs
    corner = P(90.5, -50, 125, 40)
    middle = PA.less(P(-85, 49, 58, 93), [west, main])
    wings = PA.less(whole, [main, duc, west, horloge, hall, corner, middle])
    def kind(p, n):
        court = -48 < p[0] < 100 and -30 < p[1] < 116 and not (11 < p[0] < 51 and p[1] < 3)
        if p[0] > 100 and n[0] > .5:
            return "conciergerie"
        return "justice_plain" if court else "justice"
    d = dressed(m, kind, bare=5)
    steep = lambda y: [(.8, y + .5), (4.0, y + 6.0), (6.4, y + 7.2)]
    shell(m, [(main, 19.0, steep(19.0), d), (duc, 24.4, [(.8, 24.8), (6.6, 29.4)], dressed(m, lambda p, n: None if n[1] > .8 else "justice_plain", bare=5)), (west, 18.6, steep(18.6), d), (horloge, 16.6, [(.8, 17.2), (5.0, 22.0), (8.0, 23.4)], d), (hall, 16.4, None, d),
        (corner, 16.4, [(.8, 17.0), (5.0, 22.6), (8.0, 24.0)], d), (middle, 18.6, steep(18.6), d), (wings, 15.6, [(.8, 16.2), (3.6, 20.0), (6.0, 21.4)], d)])
    for u0, u1 in ((52.5, 71.2), (71.2, 90.2)):                                                       # two vaults side by side along v
        c, r = (u0 + u1) / 2, (u1 - u0) / 2
        t = np.linspace(0, math.pi, 13)
        for a, b in zip(t[:-1], t[1:]):
            q = [(c - math.cos(a) * r, -40.0, 16.6 + math.sin(a) * 10.4), (c - math.cos(a) * r, 31.5, 16.6 + math.sin(a) * 10.4), (c - math.cos(b) * r, 31.5, 16.6 + math.sin(b) * 10.4), (c - math.cos(b) * r, -40.0, 16.6 + math.sin(b) * 10.4)]
            nn = np.array([-math.cos((a + b) / 2), 0, math.sin((a + b) / 2)])
            m.quads([q], [nn], SLATE)
        for v, way in ((-40.0, -1), (31.5, 1)):
            F = Frame((c, v, 0), (0, way, 0))
            g = Polygon([(-math.cos(a) * r, 16.4 + math.sin(a) * 10.4) for a in t])
            m.relief(F, g, -.4, 0)
            e = Polygon([(-math.cos(a) * r * .7, 17.6 + math.sin(a) * 7.0) for a in t])
            m.relief(F, e, 0, .05, GLASS, sides=False)
            for x in np.linspace(-r * .6, r * .6, 7):
                m.block(F, x - .1, x + .1, 17.6, 17.6 + 7.0 * math.sqrt(max(0, 1 - (x / r / .7) ** 2)), 0, .15, STONE)
    LV.flat(m, hall, 16.5)
    # The way in: a wide flight of steps, four columns, figures above them, and a square dome.
    F = Frame((31.0, 1.9, 0), (0, -1, 0))
    m.block(F, -13.2, 13.2, -1.5, 19.8, -2.0, 1.2)
    for x in (-8.4, 0, 8.4):
        q = round_top(3.0, 5.6, x, 4.4)
        m.relief(F, q, 1.2, 1.24, DARK, sides=False)
        m.relief(F, q.buffer(.3, join_style="mitre").difference(q), 1.2, 1.45)
        q = round_top(2.4, 3.8, x, 12.0)
        m.relief(F, q, 1.2, 1.24, GLASS, sides=False)
        m.relief(F, q.buffer(.25, join_style="mitre").difference(q), 1.2, 1.4)
    m.block(F, -13.4, 13.4, -1.5, 4.2, 1.2, 4.4)
    steps(m, F, -11.0, 11.0, 15.0, 4.4, -.4, 4.2, 18)
    order(m, F, (-12.0, -4.2, 4.2, 12.0), 4.3, 12.0, .72, 2.6, -13.2, 13.2, 2.4, .8)
    m.block(F, -13.2, 13.2, 18.6, 20.4, 1.0, 3.2)
    for x in (-12.0, -4.2, 4.2, 12.0):
        m.statue(F, x, 20.4, 2.4, 3.0)
    tall_roof(m, 18.6, 43.4, 3.0, 17.0, 20.4, 32.0)
    # The railing of the court on the boulevard: black iron with gilded tips between two pillars.
    F = Frame((31.0, -46.6, 0), (0, -1, 0))
    for x in np.arange(-18.0, 18.05, .42):
        m.block(F, x - .025, x + .025, .1, 4.4 + (1.0 if abs(x) < 4 else 0), -.03, .03, IRON)
    for y in (.4, 3.9):
        m.block(F, -18.4, 18.4, y, y + .08, -.05, .05, IRON)
    for x in (-18.2, -4.2, 4.2, 18.2):
        m.block(F, x - .45, x + .45, -.6, 5.2, -.45, .45, STONE)
        m.buds(F.at([[x, 5.7]], 0), (.4, .4, .6), GOLD)
    m.buds(F.at([[0, 6.2], [-.6, 5.9], [.6, 5.9]], 0), (.5, .12, .5), GOLD)
    # Duc's front of 1869 towards Place Dauphine: eight tall half columns above a wide stair, with figures of the virtues between them.
    F = Frame((31.7, 146.3, 0), (0, 1, 0))
    bays = [(-23.6 + 6.75 * i, i) for i in range(8)]
    holes = []
    for x, i in [(x + 3.375, i) for x, i in bays[:-1]]:
        q, e = round_top(3.0, 9.4, x, 8.0), box(x - 1.3, 2.0, x + 1.3, 5.2)
        for g in (q, e) if i != 3 else (q,):
            holes.append(g)
            m.relief(F, g, -.7, -.67, GLASS, sides=False)
            m.relief(F, g.buffer(.28, join_style="mitre").difference(g), 0, .2)
        for y in (11.0, 14.0):
            m.block(F, x - 1.5, x + 1.5, y, y + .16, -.68, -.5, PAINT)
        m.block(F, x - .07, x + .07, 8.0, 17.2, -.68, -.5, PAINT)
        if i in (1, 5):
            m.statue(F, x, 6.2, .9, 3.0)
    door = box(-1.7, 1.6, 1.7, 6.0)
    m.relief(F, door, -.8, -.75, WOOD, sides=False)
    wall(m, F, 0, box(-29.4, -1.5, 29.4, 24.4), [*holes, door], .7)
    for x, i in bays:
        m.block(F, x - 1.0, x + 1.0, 1.6, 7.0, 0, 1.7)
        column(m, F.at([x, 7.0], .85), .8, 12.4)
    m.block(F, -25.0, 25.0, 19.4, 21.2, 0, 1.7)
    m.ledge(F, -25.3, 25.3, 21.2, 1.4, 1.7, 1.0)
    m.ledge(F, -29.6, 29.6, 23.2, 1.2, 0, .7)
    for x, i in bays:
        m.buds(F.at([[x, 23.2]], 1.0), (.7, .5, .8))
    m.ledge(F, -29.6, 29.6, 6.4, .7, 0, .35)
    m.block(F, -28.4, 28.4, -1.5, 1.6, 0, 5.0)
    steps(m, F, -14.0, 14.0, 13.0, 5.0, -.4, 1.6, 9)
    for e in (-1, 1):
        m.block(F, e * 21.2 - 7.2, e * 21.2 + 7.2, -1.5, 3.4, 5.0, 13.0)
        balustrade(m, F, e * 21.2 - 7.2, e * 21.2 + 7.2, 3.4, 1.0, 13.0, 3.6)
        m.buds(F.at([[e * 15.4, 4.6], [e * 15.4, 5.8]], 12.2), (.8, 1.6, 1.0))
    return whole.union(Polygon([(12.8, -46.1), (49.2, -46.1), (49.2, -47.1), (12.8, -47.1)])).union(box(3.2, 146.0, 60.2, 159.4))


PLACES = {
    "elysee": (649876.0, 6863590.0, 63.6, 32.3, ("0000000245171830",)),
    "pompidou": (652490.0, 6862472.0, 69.4, 32.6, ("0000000000161473",)),
    "forum": (652095.0, 6862630.0, 69.4, 35.9, ("0000000356564161",)),
    "denis": (652517.0, 6863502.0, -17.0, 36.1, ("0000000000158427",)),
    "martin": (652734.0, 6863428.4, -19.4, 35.8, ("0000000356564156", "0000000245193419", "0000000245193427", "0000000245193434", "0000000245193435")),
    "bourse": (651687.0, 6863436.0, -17.9, 35.4, ("0000000253245904",)),
    "justice": (651940.0, 6861910.0, 62.0, 33.8, ("0000000245159796",)),
}


def build(name, homes, survey, part=0):
    return PA.placed(PLACES[name], globals()[name], homes, survey, part)
