"""The monuments of the two woods for bake.py: the Château de Vincennes with its keep and its chapel, and the dam of Suresnes beside the Bois de Boulogne.

Places, directions, ground plans and heights are those of the register and the laser scan.
Local coordinates (m): u and v as said for each building, z up from the ground.
"""
import math

import numpy as np
import shapely
from shapely.geometry import LineString, Point, Polygon, box

import ground
import louvre as LV
import monuments_east as ME
import palaces as PA
import towers as TW
from churches import SLATE, between, plane, round_top, spirelet, tent
from louvre import PAINT
from monuments_south import CONCRETE, bars
from monuments_sport import lifted, loft
from monuments_west import dressed, shell
from notre_dame import DARK, IRON, LEAD, STONE, UP, WOOD, Frame, gable, pointed, rose, wall, window
from palaces import FLAT

LV.STYLES.update({
    # Le Vau, 1658: the pavilions of the king and the queen, with one tall order around both floors.
    "vau": dict(pitch=4.4, floors=[(1.4, 3.9, "flat", "", 1, 1.8), (7.6, 4.3, "flat", "flat", 1, 1.8), (14.0, 2.2, "flat", "", 1, 1.5)], order=[(.9, 16.8, 1.0, .35, 0)],
        ledges=[(.0, .9, .3), (17.0, .6, .3), (18.2, 1.5, .8)], rail=19.8),
    # The barracks and the stores of arms of the nineteenth century.
    "barracks": dict(pitch=3.9, floors=[(1.0, 2.7, "arch", "", 1, 1.5), (5.4, 2.2, "flat", "", 1, 1.3), (9.2, 2.0, "flat", "", 1, 1.3), (13.0, 1.7, "flat", "", 1, 1.3)], order=[],
        ledges=[(.0, .5, .15), (4.4, .3, .15)], rail=None)})


# --- Things of the Middle Ages ------------------------------------------------------------------------------------------------------

def slit(m, F, x, y, high=1.7, w=.28):
    """An opening for archers, with a paler frame around it."""
    m.relief(F, box(x - w / 2, y, x + w / 2, y + high), .02, .04, DARK, sides=False)
    m.relief(F, box(x - w / 2 - .22, y - .2, x + w / 2 + .22, y + high + .25).difference(box(x - w / 2, y, x + w / 2, y + high)), 0, .07)


def battlement(m, a, b, y, out=.55, high=1.9, teeth=True, brackets=True):
    """What stands on a wall from a to b: a parapet on brackets, with gaps between its teeth."""
    F, l = between(a, b)
    if l < .4:
        return
    x0, x1 = -l / 2 - out, l / 2 + out
    if brackets:
        n = max(int(l / 1.15), 1)
        for x in x0 + (np.arange(n) + .5) * (x1 - x0) / n:
            m.strip(F, x - .16, x + .16, [(0, y - 1.15), (out * .5, y - .7), (out, y - .15), (out, y)])
    top = y + high * (.55 if teeth else 1)
    shape = [box(x0, y, x1, top)]
    if teeth:
        n = max(int(round((x1 - x0) / 2.9)), 1)
        s = (x1 - x0) / n
        shape += [box(x0 + (i + .16) * s, top, x0 + (i + .84) * s, y + high) for i in range(n)]
    m.relief(F, shapely.union_all(shape), out - .45, out, back=True)


def round_tower(m, u, v, r, low, top, band=None, slits=(), crown=True, sides=24):
    """A round tower with a parapet. band: the height of a gallery that runs around it."""
    p = [(r + .35, low), (r, low + 3.0)]
    for y in ([band] if band else []):
        p += [(r, y - 1.2), (r + .55, y - .3), (r + .55, y + .2), (r + .55, y + 1.3), (r, y + 1.35), (r, y + 1.9)]
    p += [(r, top - 2.4), (r, top - 1.9), (r + .3, top - 1.6), (r + .3, top - 1.2), (r + .3, top), (r - .15, top), (r - .15, top - 1.1), (0, top - 1.1)] if crown else [(r, top)]
    m.lathe((u, v, 0), p, sides)
    for k, y in enumerate(slits):
        for a in np.arange(3) * 2 * math.pi / 3 + k * .7:
            slit(m, Frame((u + r * math.cos(a), v + r * math.sin(a), 0), (math.cos(a), math.sin(a), 0)), 0, y)


def block(m, shape, low, top, y=None, slits=(), pitch=7.0, holes=lambda F, l: [], teeth=False, brackets=True, floor=True):
    """A tower or a wall with straight sides: plain stone, a parapet on brackets from the height y on, slits. holes(F, length): gates of a side."""
    y = top - 1.9 if y is None else y
    c = np.array(shapely.geometry.polygon.orient(shape, 1.0).exterior.coords)
    for a, b in zip(c[:-1], c[1:]):
        F, l = between(a, b)
        gone = holes(F, l)
        wall(m, F, 0, box(-l / 2, low, l / 2, y), gone, .5)
        m.ledge(F, -l / 2 - .1, l / 2 + .1, low + 3.0 if low < -5 else .0, .4, 0, .25)
        battlement(m, a, b, y, high=top - y, teeth=teeth, brackets=brackets)
        n = int(round(l / pitch))
        for i in range(n):
            x = (i + .5 - n / 2) * l / n
            for h in slits:
                if not any(g.buffer(.8).intersects(box(x - .3, h, x + .3, h + 1.7)) for g in gone):
                    slit(m, F, x, h)
    if floor:
        LV.flat(m, shape.buffer(.12, join_style="mitre"), y + .1)


def bridge(m, a, b, half, foot, z=(0.0, 0.0), arches=2):
    """A bridge of stone over the moat from a to b, on arches."""
    F, l = between(a, b)
    s = l / arches
    holes = [round_top(s - 2.0, min(-foot - 1.4, 9.0), -l / 2 + (i + .5) * s, foot - .5, 6) for i in range(arches)]
    y = lambda x: np.interp(x, (-l / 2, l / 2), z)
    face = Polygon([(-l / 2, foot - 1), (l / 2, foot - 1), (l / 2, y(l / 2) + .95), (-l / 2, y(-l / 2) + .95)]).difference(shapely.union_all(holes))
    for e in (1, -1):
        G = F.moved(z=half * e) if e > 0 else Frame(F.at([0, 0], -half), -F.n)
        shape = face if e > 0 else shapely.transform(face, lambda q: q * [-1, 1])
        m.relief(G, shape, -.4, 0, back=True)
        for h in holes:
            if e > 0:
                x = h.centroid.x
                w = h.bounds[2] - h.bounds[0]
                TW.tunnel(m, G.moved(x=x), w, h.bounds[3] - w / 2, -2 * half, 0)
                for t in (-1, 1):
                    m.relief(Frame(G.at([x + t * w / 2, 0], -half), -F.r * t), box(-half, foot - 1, half, h.bounds[3] - w / 2), -.05, 0, sides=False)
    q = [F.at([-l / 2, z[0]], half), F.at([l / 2, z[1]], half), F.at([l / 2, z[1]], -half), F.at([-l / 2, z[0]], -half)]
    plane(m, q, STONE)


def deck_of(a, b, half, z=(0.0, 0.0), more=.6):
    """What one walks on across a bridge, and its two walls: quads."""
    a, b = np.array(a, float), np.array(b, float)
    d = (b - a) / np.hypot(*(b - a))
    a, b, n = a - d * more, b + d * more, np.array([-d[1], d[0]]) * half
    f = lambda p, h: (*p, h)
    return [[f(a - n, z[0]), f(b - n, z[1]), f(b + n, z[1]), f(a + n, z[0])]] + [[f(a + s * n, z[0] - .5), f(b + s * n, z[1] - .5), f(b + s * n, z[1] + 1.0), f(a + s * n, z[0] + 1.0)] for s in (-1, 1)]


# --- The Château de Vincennes ---------------------------------------------------------------------------------------------------------

OUTER, SOUTH = -11.0, -8.0                                      # the bottom of the moat around the keep and in the north, and that of the others
BRIDGES = [((99.8, 216.2), (99.8, 194.5), 2.4, OUTER, (.1, .1), 2), ((211.8, 16.6), (193.6, 16.6), 2.6, SOUTH, (.0, .0), 2), ((95.9, -176.0), (95.9, -156.9), 2.0, SOUTH, (.1, .1), 1),
    ((54.8, -1.6), (33.2, -1.6), 2.4, OUTER, (-.2, .9), 2)]
# The ways through the gates behind them, from the bridge to the court, with half their width. The scan's ground rises below the towers like a ramp from the moat.
GATES = [((99.8, 195.0), (99.8, 179.0), 2.1), ((194.6, 16.6), (180.0, 16.6), 2.1), ((95.9, -157.2), (95.9, -140.2), 2.0), ((32.4, -1.6), (24.4, -1.6), 1.6)]


def castle(m, plans):
    """Charles V had the wall and the keep finished around 1370; the towers were cut down to the height of the walls in 1808, but for the one towards the village.
    u: from the keep towards the east; v: along the great court, towards the village in the north. z: from the court."""
    plan = []
    keep(m, plan)
    walls(m, plan)
    court(m, plan, plans)
    for a, b, half, foot, z, n in BRIDGES:
        bridge(m, a, b, half, foot, z, n)
    return shapely.union_all(plan)


def keep(m, plan):
    """52 m from the bottom of its moat: the tallest one in France. A square with a round tower at each corner, a gallery around it below the terrace."""
    low, gallery, top = -2.5, 41.4, 48.6
    corners = [(-7.6, 6.7), (8.2, 6.8), (8.4, -7.6), (-7.6, -7.6)]
    body = box(-7.3, -7.3, 8.0, 6.6)
    storeys = (3.2, 10.6, 18.4, 25.8, 33.0)
    for (x0, y0), (x1, y1) in zip(corners, corners[1:] + corners[:1]):
        # Outside on the left of this way round: from the last to the first.
        n = np.array([y0 - y1, x1 - x0]) / np.hypot(x1 - x0, y1 - y0)
        mid = np.array([(x0 + x1) / 2, (y0 + y1) / 2]) + n * .55
        F = Frame((*mid, 0), (*n, 0))
        l = np.hypot(x1 - x0, y1 - y0)
        holes = []
        for k, y in enumerate(storeys):
            for x in ((0,) if k in (0, 4) else (-1.9, 1.9)):
                q = box(x - .6, y, x + .6, y + 2.5)
                holes.append(q)
                m.relief(F, q, -.5, -.48, LEAD, sides=False)
                m.block(F, x - .09, x + .09, y, y + 2.5, -.48, -.3)
                m.block(F, x - .6, x + .6, y + 1.35, y + 1.55, -.48, -.3)
                m.relief(F, q.buffer(.25, join_style="mitre").difference(q), 0, .08)
        wall(m, F, 0, box(-l / 2, low, l / 2, gallery), holes, .5)
        for y in (9.0, 16.8, 24.4, 31.6, 38.0):
            m.ledge(F, -l / 2, l / 2, y, .3, 0, .16)
        a, b = F.at([-l / 2, 0], 0)[:2], F.at([l / 2, 0], 0)[:2]
        battlement(m, a, b, gallery, out=.6, high=1.5, teeth=False)
        G = F.moved(z=-1.5)                                      # the last storey stands back behind the gallery
        gone = [box(x - .55, 43.0, x + .55, 45.2) for x in (-2.0, 2.0)]
        for q in gone:
            m.relief(G, q, -.4, -.38, DARK, sides=False)
        wall(m, G, 0, box(-l / 2, gallery - .5, l / 2, top), gone, .4)
        m.ledge(G, -l / 2, l / 2, top - 1.5, .35, 0, .2)
    LV.flat(m, body.buffer(.6), gallery + .05)
    LV.flat(m, body, top - 1.0)
    for i, (u, v) in enumerate(corners):
        round_tower(m, u, v, 3.55, low, top, gallery, (5.0 + i, 13.2, 21.0 + i * .6, 28.4, 35.6), sides=28)
    # The stair that comes out on the terrace, and the annex in the north-west, nearly as tall.
    round_tower(m, 3.6, -6.2, 2.3, 40.0, 52.6, sides=16)
    block(m, box(-8.8, 9.6, -2.2, 15.3), low, 42.0, slits=(5, 13, 21, 28, 35), pitch=4.0)
    round_tower(m, -8.7, 13.0, 1.25, low, 43.2, sides=12)
    plan.append(shapely.union_all([body.buffer(.5), box(-8.8, 9.0, -2.2, 15.3), *(Point(*c).buffer(3.6, quad_segs=6) for c in corners)]))
    # The wall around it with its covered gallery, on a slope of stone. The stores inside are low.
    u0, v0, u1, v1, deep, eave = -25.6, -29.0, 29.6, 26.0, 3.6, 9.8
    ring = box(u0, v0, u1, v1)
    inner = ring.buffer(-deep, join_style="mitre")
    gate = box(25.0, -9.4, 34.2, 5.6)
    for shape, way in ((ring, 1), (inner, -1)):
        c = np.array(shapely.geometry.polygon.orient(shape, way).exterior.coords)
        for a, b in zip(c[:-1], c[1:]):
            for piece in shapely.get_parts(LineString([a, b]).difference(gate)):
                p, q = piece.coords[0], piece.coords[-1]
                F, l = between(p, q)
                wall(m, F, 0, box(-l / 2, -3.5 if way > 0 else -1.5, l / 2, eave), [], .5)
                if way > 0:                                      # its foot leans out down to the bottom of the moat
                    ends = [2.0 if any(np.hypot(e[0] - x, e[1] - y) < .1 for x in (u0, u1) for y in (v0, v1)) else 0.0 for e in (p, q)]
                    ends = ends if F.r[:2] @ (np.array(q) - p) > 0 else ends[::-1]
                    plane(m, [F.at([-l / 2 - ends[0], OUTER - .5], 2.0), F.at([l / 2 + ends[1], OUTER - .5], 2.0), F.at([l / 2, -3.4], 0), F.at([-l / 2, -3.4], 0)], STONE)
                m.ledge(F, -l / 2, l / 2, eave - .8, .8, 0, .45)
                n = int(l / 4.2)
                for x in (np.arange(n) + .5 - n / 2) * 4.2:
                    slit(m, F, x, 6.6, 1.3)
                    if way > 0:
                        slit(m, F, x, 1.4)
    middle = ring.buffer(-deep / 2, join_style="mitre")
    for a, b, c in ((ring, middle, 1), (inner, middle, -1)):
        p, q = (np.array(shapely.geometry.polygon.orient(g, 1.0).exterior.coords)[:-1] for g in (a.buffer(.4 * c, join_style="mitre"), b))
        p, q = (r[np.lexsort((r[:, 1] > 0, r[:, 0] > 0))][[0, 2, 3, 1]] for r in (p, q))
        for i in range(4):
            j = (i + 1) % 4
            plane(m, [(*p[i], eave - .1), (*p[j], eave - .1), (*q[j], 13.0), (*q[i], 13.0)], SLATE)
    for u, v in ((u0, v0), (u1, v0), (u1, v1), (u0, v1)):         # small towers that stand out of its corners
        m.lathe((u, v, 0), [(.3, 2.6), (1.3, 4.2), (2.1, 5.6), (2.1, 12.4), (2.35, 12.7), (2.35, 14.0), (1.95, 14.0), (1.95, 13.2), (0, 13.2)], 16)
    stores = shapely.union_all([box(u0 + deep, 14.0, 9.6, v1 - deep), box(u0 + deep, v0 + deep, -14.4, v1 - deep), box(u0 + deep, v0 + deep, 9.6, -19.0)])
    shell(m, [(stores, 5.2, FLAT, dressed(m, lambda q, n: "barracks" if abs(n[0]) < .9 or q[0] < 0 else "barracks"))])
    # The gate: a passage between two towers, with the king's study above it, and a stair in a tower behind.
    way = (-1.6, 3.2)                                              # its middle and its width
    plan += [ring.difference(inner).difference(box(20, way[0] - 1.6, 40, way[0] + 1.6)), stores]
    def ways(F, l):
        if abs(F.n[0]) < .9:
            return []
        x = float((np.array([0, way[0]]) - F.o[:2]) @ F.r[:2])
        q = pointed(way[1], 3.0, 4.8, x, .0 if F.n[0] < 0 else .0, 6)
        return [shapely.union(q, box(x - way[1] / 2, -4, x + way[1] / 2, .1))]
    block(m, box(25.4, -4.9, 32.4, 3.4), -4.0, 17.4, 15.6, (9.0,), 9.0, ways)
    F = Frame((32.4, way[0], 0), (1, 0, 0))
    TW.tunnel(m, F, way[1], 3.2, -7.0, 0)
    for e in (-1, 1):
        m.relief(Frame((28.9, way[0] + e * way[1] / 2, 0), (0, -e, 0)), box(-3.5, -4, 3.5, 3.2), -.05, 0, sides=False)
    TW.floor(m, box(25.4, way[0] - 1.6, 32.4, way[0] + 1.6), -.3, .0, STONE)
    window(m, F, 0, 1.7, 2.6, 4.0, 0, 9.4, 2)
    for v in (-7.2, 4.2):
        round_tower(m, 31.4, v, 2.9, -7.0, 17.4, None, (2.5, 9.0), sides=18)
    block(m, box(23.0, -9.2, 28.0, -4.2), -1.5, 22.0, slits=(5, 11, 17), pitch=5.0)
    round_tower(m, 27.0, -6.4, 1.9, 20.0, 26.4, sides=14)
    plan.append(shapely.union_all([box(23.0, -9.2, 32.4, way[0] - 1.6), box(25.4, way[0] + 1.6, 32.4, 3.4), Point(31.4, -7.2).buffer(2.9), Point(31.4, 4.2).buffer(2.9)]).difference(box(20, way[0] - 1.6, 40, way[0] + 1.6)))


def gate_in(x, w, high, sill=0.0):
    """Holes for `block`: one gate where the side passes the place x (a point), on the two sides it lies between."""
    def holes(F, l):
        d = np.array(x) - F.o[:2]
        at = float(d @ F.r[:2])
        if abs(at) > .6 * w or l < w + 2:
            return []
        q = pointed(w, high - w * .55, high, at, sill, 7)
        return [shapely.union(q, box(at - w / 2, -30, at + w / 2, sill + .1).intersection(box(at - w / 2, sill - .6, at + w / 2, sill + 1)))]
    return holes


def passage(m, a, b, w, high):
    """The way through a tower from a to b, vaulted, with its pavement."""
    F, l = between(a, b)                                           # its x runs from a to b
    G = Frame((*b, 0), (*F.r[:2], 0))
    TW.tunnel(m, G, w, high - w / 2, -l, 0)
    for e in (-1, 1):
        m.relief(Frame(G.at([e * w / 2, 0], -l / 2), -G.r * e), box(-l / 2, -1.0, l / 2, high - w / 2), -.05, 0, sides=False)
    n = F.n[:2] * w / 2
    a, b = np.array(a), np.array(b)
    plane(m, [(*(a - n), .02), (*(b - n), .02), (*(b + n), .02), (*(a + n), .02)], STONE)


def walls(m, plan):
    """The great wall, 1.1 km around, with nine towers."""
    top, walk = 11.6, 9.8
    line = lambda a, b: (np.array(a, float), np.array(b, float))
    # Each piece: from a to b seen from outside, the bottom of the moat, the height of its parapet.
    pieces = [(line((9.4, 47.0), (9.4, 180.0))[::-1], OUTER + 1, 12.0), (line((9.4, -53.0), (9.4, -147.0)), SOUTH - 1, 12.0),
        (line((185.8, -147.0), (185.8, 180.0)), SOUTH - 1, 10.6), (line((9.0, -147.2), (185.8, -147.2)), SOUTH - 1, 8.6), (line((186.0, 185.6), (9.0, 185.6)), OUTER, 12.0)]
    towers = [box(1.0, 180.4, 18.8, 197.6), box(176.0, 180.4, 193.8, 197.4), box(85.4, 179.6, 113.0, 195.0), box(181.0, 95.4, 193.6, 108.4), box(180.6, 8.0, 194.6, 26.4), box(181.0, -74.4, 193.6, -61.0),
        box(.8, -157.6, 16.8, -140.6), box(173.4, -158.0, 189.8, -141.0), box(85.4, -157.2, 106.6, -140.8)]
    solid = shapely.union_all(towers)
    for (a, b), low, high in pieces:
        for piece in shapely.get_parts(LineString([a, b]).difference(solid)):
            p, q = (np.array(c) for c in (piece.coords[0], piece.coords[-1]))
            F, l = between(p, q)
            wall(m, F, 0, box(-l / 2, low, l / 2, high - 1.7), [], .5)
            m.ledge(F, -l / 2, l / 2, low + 3.2, .4, 0, .3)
            battlement(m, p, q, high - 1.7, out=.45, high=1.7, teeth=False)
            n = int(l / 9)
            for x in (np.arange(n) + .5 - n / 2) * 9:
                slit(m, F, x, 2.0)
            back = Frame(F.at([0, 0], -3.6), -F.n)                    # the side towards the court
            m.relief(back, box(-l / 2, -1.5, l / 2, high - 1.9), -.2, 0)
            m.ledge(back, -l / 2, l / 2, high - 2.6, .6, 0, .25)
            k = [F.at([-l / 2, high - 1.8], 0), F.at([l / 2, high - 1.8], 0), F.at([l / 2, high - 1.8], -3.7), F.at([-l / 2, high - 1.8], -3.7)]
            plane(m, k, STONE)
            plan.append(Polygon([(c[0], c[1]) for c in k]))
    # The towers: open to the court when they were built, cut down since, and flat.
    for g, low in ((towers[0], OUTER), (towers[1], OUTER), (towers[3], SOUTH), (towers[5], SOUTH), (towers[6], SOUTH), (towers[7], SOUTH)):
        block(m, g, low - 1, 13.0, 11.2, (-3.0, 3.5), 8.0)
    # The gate towards the village keeps its full height: 42 m above the moat.
    tall, at = towers[2], 99.8
    c = tall.bounds
    block(m, tall, OUTER - 1, 35.6, 33.6, (12.0, 20.0, 27.0), 9.0, gate_in((at, 187), 4.2, 6.4), teeth=False)
    passage(m, (at, 179.6), (at, 195.0), 4.2, 6.4)
    for u in (88.0, 110.4):
        block(m, box(u - 2.4, 180.4, u + 2.4, 185.2), 33.0, 40.0, 38.6, brackets=False)
    F = Frame((at, 195.0, 0), (0, 1, 0))
    for x in (-9.2, 9.2):
        round_tower(m, at + x * 1.12, 194.4, 2.3, OUTER - 1, 35.4, None, (2.0, 10.0, 18.0, 26.0), sides=16)
    for y in (13.6, 20.4, 27.0):
        for x in (-4.2, 0, 4.2):
            q = box(x - .8, y, x + .8, y + 2.6)
            m.relief(F, q, .02, .04, LEAD, sides=False)
            m.relief(F, q.buffer(.28, join_style="mitre").difference(q), 0, .16)
            m.block(F, x - .08, x + .08, y, y + 2.6, .04, .14)
        m.ledge(F, -10, 10, y - 1.2, .35, 0, .2)
    for e in (-1, 1):                                              # the slots of the drawbridge
        m.block(F, e * 2.5 - .16, e * 2.5 + .16, 6.2, 11.4, 0, .05, DARK)
    # The two others: an arch of triumph towards the wood, and a plain gate in the east.
    south, east = towers[8], towers[4]
    block(m, south, SOUTH - 1, 16.4, 14.9, (), 9.0, gate_in((95.9, -149), 4.0, 6.6), brackets=False)
    passage(m, (95.9, -140.8), (95.9, -157.2), 4.0, 6.6)
    block(m, east, SOUTH - 1, 13.0, 11.2, (3.5,), 9.0, gate_in((187, 16.6), 4.2, 6.0))
    passage(m, (180.6, 16.6), (194.6, 16.6), 4.2, 6.0)
    for F, high in ((Frame((95.9, -140.8, 0), (0, 1, 0)), 14.6), (Frame((95.9, -157.2, 0), (0, -1, 0)), 14.6)):
        for x in (-8.6, -4.6, 4.6, 8.6):
            LV.pilaster(m, F, x, 1.2, .2, 10.8, .55)
        m.ledge(F, -10.4, 10.4, 11.0, 1.6, 0, .9)
        for x in (-6.6, 6.6):
            m.relief(F, round_top(1.7, 4.0, x, 1.6, 4), .02, .04, DARK, sides=False)
            m.saint(F, x, 1.7, .4, 3.2, int(x))
    ways = shapely.union_all([box(at - 2.1, 175, at + 2.1, 200), box(95.9 - 2.0, -160, 95.9 + 2.0, -138), box(178, 16.6 - 2.1, 197, 16.6 + 2.1)])
    plan.append(solid.difference(ways))
    # Along the wall in the north and the north-east: vaults with stores, behind small windows.
    low = shapely.union_all([box(13.2, 164.0, 85.4, 182.2), box(113.0, 164.0, 182.2, 182.2), box(165.0, 109.0, 182.2, 182.2)])
    low = low.difference(shapely.union_all([solid.buffer(.02), box(176, 180, 200, 200)]))
    shell(m, [(low, 11.4, [(1.0, 11.8), (6.0, 13.4)], dressed(m, lambda q, n: "barracks" if n[1] < -.5 or n[0] < -.5 else None))])
    plan.append(low)


def court(m, plan, plans):
    """What stands between the walls: the king's and the queen's pavilion around the royal court, a portico across it, and the barracks."""
    king = box(9.4, -146.8, 34.9, -53.2)
    queen = shapely.union_all([box(158.8, -146.6, 170.4, -53.4), box(158.8, -62.4, 181.4, -53.4), box(158.8, -146.6, 181.4, -137.2)])
    barracks = [box(160.0, 27.0, 175.4, 96.0), box(51.9, 52.2, 86.2, 102.0).difference(box(63.0, 63.0, 75.2, 91.0)), box(71.0, 109.1, 86.6, 155.0), box(109.1, 52.2, 122.7, 87.3)]
    parts = [(king, 20.4, [(1.0, 20.7), (6.6, 26.2), (10.6, 30.4)], "vau"), (queen, 20.4, [(1.0, 20.7), (5.0, 25.6)], "vau"), (barracks[0], 14.0, [(.8, 14.3), (7.4, 17.4)], "barracks"),
        (barracks[1], 9.2, [(.8, 9.5), (5.0, 11.0)], "barracks"), (barracks[2], 14.4, [(.8, 14.7), (7.6, 18.0)], "barracks"), (barracks[3], 5.6, [(.8, 5.9), (6.4, 8.4)], "barracks")]
    shell(m, [(g, top, roof, dressed(m, lambda q, n, kind=kind: kind if q[0] > 9.8 else "vau", low=-1.5)) for g, top, roof, kind in parts])
    m.relief(Frame((9.4, -100, 0), (-1, 0, 0)), box(-46.8, SOUTH - 1, 46.8, -1.4), -.3, 0)
    m.relief(Frame((22.1, -53.2, 0), (0, 1, 0)), box(-12.8, OUTER - 1, 12.8, -1.4), -.3, 0)
    for F, l in ((Frame((51.9, 77.1, 0), (-1, 0, 0)), 24.9), (Frame((69.0, 52.2, 0), (0, -1, 0)), 17.2)):          # one of the barracks stands right above the moat of the keep
        m.relief(F, box(-l, OUTER - 1, l, -1.4), -.3, 0)
    for u, vs in ((22.0, (-136.0, -118.0, -100.0, -82.0, -64.0)), (164.6, (-128.0, -108.0, -88.0, -70.0))):
        for v in vs:
            TW.floor(m, box(u - 1.6, v - .6, u + 1.6, v + .6), 24.0, 31.6 if u < 100 else 27.6, STONE)
    plan += [king, queen, *barracks]
    # The portico: arches that are only drawn on it, and an open gate in the middle.
    F = Frame((96.0, -42.0, 0), (0, 1, 0))
    for x0, x1 in ((-61.0, -9.2), (9.2, 62.8)):
        for G, a, b in ((F, x0, x1), (Frame((96.0, -46.2, 0), (0, -1, 0)), -x1, -x0)):
            n = int(round((b - a) / 5.2))
            s = (b - a) / n
            holes = [round_top(3.1, 5.2, a + (i + .5) * s, .3, 6) for i in range(n)]
            for q in holes:
                m.relief(G, q, -.55, -.5, STONE, sides=False)
            wall(m, G, 0, box(a, -1.5, b, 7.6), holes, .5)
            for i in range(n + 1):
                LV.pilaster(m, G, min(max(a + i * s, a + .45), b - .45), .8, .1, 6.4, .25)
            m.ledge(G, a, b, 6.6, 1.0, 0, .5)
            LV.balustrade(m, G, a, b, 7.6, 1.1, -.05, s)
        m.quads([[F.at([x0, 7.6], 0), F.at([x1, 7.6], 0), F.at([x1, 7.6], -4.2), F.at([x0, 7.6], -4.2)]], [UP], LEAD)
        plan.append(box(96 + x0, -46.2, 96 + x1, -42.0))
    ways = (-6.0, 0.0, 6.0)
    for G in (Frame((96.0, -38.0, 0), (0, 1, 0)), Frame((96.0, -45.2, 0), (0, -1, 0))):
        holes = [round_top(3.4 if x == 0 else 2.6, 6.4 if x == 0 else 5.2, x, -.2, 7) for x in ways]
        wall(m, G, 0, box(-9.2, -1.5, 9.2, 9.0), holes, .6)
        for x in (-8.5, -3.1, 3.1, 8.5):
            LV.pilaster(m, G, x, 1.0, .1, 7.4, .4)
        m.ledge(G, -9.4, 9.4, 7.7, 1.3, 0, .7)
    for x, w, high in ((-6.0, 2.6, 5.0), (0.0, 3.4, 6.2), (6.0, 2.6, 5.0)):
        G = Frame((96.0 + x, -38.0, 0), (0, 1, 0))
        TW.tunnel(m, G, w, high - w / 2, -7.2, 0)
        for e in (-1, 1):
            m.relief(Frame((96.0 + x + e * w / 2, -41.6, 0), (-e, 0, 0)), box(-3.6, -1.5, 3.6, high - w / 2), -.05, 0, sides=False)
    for e in (-1, 1):
        m.relief(Frame((96.0 + e * 9.2, -41.6, 0), (e, 0, 0)), box(-3.6, -1.5, 3.6, 9.0), -.05, 0, sides=False)
    LV.flat(m, box(86.8, -45.2, 105.2, -38.0), 9.0)
    plan.append(box(86.8, -45.2, 105.2, -38.0).difference(shapely.union_all([box(96 + x - w / 2, -47, 96 + x + w / 2, -36) for x, w in ((-6, 2.6), (0, 3.4), (6, 2.6))])))


def vincennes_chapel(m, plans):
    """The Sainte-Chapelle of the castle, begun in 1379 after the one on the island, finished in 1552: a single hall, all windows. It lost its spire.
    u: from the front to the choir, v: towards the north."""
    h, u1, eave, ridge = 6.7, 34.6, 25.4, 39.4
    low = -1.5
    # Five bays, then five sides of the choir.
    side_ = 6.75
    apse = [(u1, -h), (u1 + 5.4, -h * .72), (u1 + 8.0, -h * .26), (u1 + 8.0, h * .26), (u1 + 5.4, h * .72), (u1, h)]
    c = [(.8, -h), *apse, (.8, h)]

    def bay(a, b, tall):
        F, l = between(a, b)
        w = min(l - 2.0, 4.6)
        hole = window(m, F, 0, w, tall - 7.2 - w * .55, tall - 5.6, 0, 5.2, 4 if w > 3 else 2, .7, .3) if w > 1 else None
        wall(m, F, 0, box(-l / 2 - .02, low, l / 2 + .02, eave), [hole] if hole else [], .7)
        for y, t, o in ((4.4, .5, .4), (eave - .9, .9, .6)):
            m.ledge(F, -l / 2, l / 2, y, t, 0, o)
        gable(m, F, 0, eave - 3.6, w * .62, 6.6, .75, .3, .5, .55, .5)
        m.rail(F, -l / 2, l / 2, eave, 1.1, .4)
        return F, l
    n = 5
    for s in (-1, 1):
        for i in range(n):
            a, b = (.8 + (u1 - .8) * i / n, s * h), (.8 + (u1 - .8) * (i + 1) / n, s * h)
            bay(*((a, b) if s < 0 else (b, a)), eave)
    for a, b in zip(apse[:-1], apse[1:]):
        bay(a, b, eave)
    # Buttresses with pinnacles between the windows.
    spots = [((.8 + (u1 - .8) * i / n, s * h), (0, s)) for s in (-1, 1) for i in range(1, n + 1)]
    for q in apse[1:-1]:
        d = np.array(q) - [u1 + .4, 0]
        spots.append((q, tuple(d / np.hypot(*d))))
    for q, d in spots:
        F = Frame((*q, 0), (*d, 0))
        m.block(F, -.6, .6, low, 13.0, -.4, 2.3)
        m.strip(F, -.6, .6, [(2.3, 13.0), (1.6, 14.4)])
        m.block(F, -.55, .55, 13.0, 23.6, -.4, 1.6)
        m.pinnacle(F.at([0, 23.4], .95), 1.05, 7.6)
    # The roof.
    tent(m, (u1, 0), (.9, 0), h + .15, eave + .2, ridge)
    for a, b in zip(apse[:-1], apse[1:]):
        plane(m, [(a[0], a[1], eave + .2), (b[0], b[1], eave + .2), (u1, 0, ridge)], SLATE)
    m.block(Frame((0, 0, 0), (0, 1, 0)), -u1, -.9, ridge - .1, ridge + .5, -.08, .08, LEAD)
    m.lathe((u1, 0, 0), [(.3, ridge - .4), (.35, ridge + .4), (.08, ridge + 1.0), (.05, ridge + 3.2), (0, ridge + 3.3)], 6, LEAD)
    # The front: a deep door below a great rose, a flamboyant gable, and a stair at each side.
    F = Frame((.8, 0, 0), (-1, 0, 0))
    ring = Point(0, 19.6).buffer(4.3, quad_segs=10)
    door = pointed(3.9, 4.4, 7.6, 0, 0, 8)
    m.relief(F, rose(0, 19.6, 4.3), -.75, -.7, LEAD, sides=False)
    m.relief(F, ring.difference(rose(0, 19.6, 4.3)), -.7, -.45)
    m.relief(F, ring.buffer(.4).difference(ring), 0, .25)
    front = box(-h, low, h, eave).union(Polygon([(-h, eave), (h, eave), (0, ridge + .8)]))
    wall(m, F, 0, front, [ring, door], .9)
    m.relief(F, door, -.9, -.85, WOOD, sides=False)
    for k in (.45, .9, 1.35):
        q = pointed(3.9 + 2 * k, 4.4, 7.6 + k * .9, 0, 0, 8)
        m.relief(F, q.difference(pointed(3.9 + 2 * k - .5, 4.4, 7.6 + k * .9 - .25, 0, 0, 8)).intersection(box(-9, -1.5, 9, 20)), 0, .25 + k * .35)
    gable(m, F, 0, 8.4, 3.7, 6.2, .9, .3, .8, .5, .5)
    m.block(F, -.3, .3, 0, 4.6, -.85, -.35)
    m.saint(F, 0, 1.6, -.3, 2.4, 3)
    for y in (13.9, eave - .4):
        m.ledge(F, -h, h, y, .5, 0, .5)
    m.rail(F, -h, h, 14.4, 1.1, .45)
    gable(m, F, 0, eave + .4, h + .2, ridge - eave + .6, .3, .4, 1.6, .7, .7)
    for x in (-3.4, -1.7, 0, 1.7, 3.4):                              # stone bars over the wall of the gable
        m.relief(F, pointed(1.1, 2.0 + (3.4 - abs(x)) * 1.3, 3.2 + (3.4 - abs(x)) * 1.6, x, eave + 1.4, 4).difference(pointed(.75, 1.8 + (3.4 - abs(x)) * 1.3, 2.9 + (3.4 - abs(x)) * 1.6, x, eave + 1.4, 4)), 0, .16)
    for s in (-1, 1):
        spirelet(m, (1.0, s * (h + .9)), 1.55, low, 27.4, 34.6, 8, STONE, slits=False)
        for y in (6.0, 13.9, 20.6):
            m.lathe((1.0, s * (h + .9), 0), [(1.55, y), (1.8, y + .3), (1.8, y + .5), (1.55, y + .6)], 8, STONE, True, .39)
        G = Frame((.8, s * (h - 1.0), 0), (-1, 0, 0))
        m.block(G, -.6, .6, low, 23.0, 0, 1.7)
        m.pinnacle(G.at([0, 22.9], 1.0), 1.1, 9.0)
    # The two chapels beside the choir, and the treasury in the north.
    aside = shapely.union_all([box(27.0, h - .2, 32.6, h + 3.6), box(27.0, -h - 3.6, 32.6, -h + .2)])
    treasury = box(29.6, h + 3.6, 38.0, h + 18.0)
    draw = lambda q, w, n: None
    for g, top in ((aside, 12.0), (treasury, 18.6)):
        for p in shapely.get_parts(g):
            r = np.array(shapely.geometry.polygon.orient(p, 1.0).exterior.coords)
            for a, b in zip(r[:-1], r[1:]):
                F, l = between(a, b)
                k = max(int(l / 4.4), 1)
                holes = [window(m, F, 0, 1.5, y1, y1 + 1.3, (i + .5 - k / 2) * l / k, y, 1, .5, .22) for i in range(k) for y, y1 in (((3.0, 4.0),) if top < 15 else ((2.4, 3.4), (10.0, 4.0)))]
                wall(m, F, 0, box(-l / 2 - .02, low, l / 2 + .02, top), holes, .5)
                m.ledge(F, -l / 2, l / 2, top - .7, .7, 0, .45)
                if top > 15:
                    for x in np.linspace(-l / 2 + .4, l / 2 - .4, k + 1):
                        m.block(F, x - .4, x + .4, low, top - 3.0, 0, .9)
                        m.strip(F, x - .4, x + .4, [(.9, top - 3.0), (0, top - 1.6)])
    LV.roof(m, shapely.get_parts(aside)[0], [(.8, 12.4), (2.0, 13.4)], 12.0)
    LV.roof(m, shapely.get_parts(aside)[1], [(.8, 12.4), (2.0, 13.4)], 12.0)
    u, v0, v1 = 33.8, h + 3.6, h + 18.0
    tent(m, (u, v0), (u, v1), 4.35, 18.7, 25.6, hip=3.0)
    m.lathe((38.6, h + 14.6, 0), [(1.7, low), (1.7, 21.0), (1.95, 21.3), (1.95, 21.6)], 12)
    m.lathe((38.6, h + 14.6, 0), [(2.0, 21.6), (.05, 27.0), (.03, 28.4)], 12, SLATE)
    return shapely.union_all([Polygon(c).buffer(.05), aside, treasury, Point(38.6, h + 14.6).buffer(1.7), *(Point(1.0, s * (h + .9)).buffer(1.6) for s in (-1, 1)),
        *(LineString([q, np.array(q) + 2.3 * np.array(d)]).buffer(.6, cap_style="flat") for q, d in spots)])


# --- The dam of Suresnes ------------------------------------------------------------------------------------------------------------------

def _weir(m, name, piers, spans, line, high, walk):
    """A dam along u; the river runs towards +v. piers: (from, to, half depth, top), spans: gates between them, line: v of the gates, high: how far they reach up, walk: (from, to, height) of the
    footbridge. The water falls where the game's upper level ends (WEIR in ground.py)."""
    for u0, u1, v0, v1, top in piers:
        TW.floor(m, box(u0, v0 - 3.0, u1, v1 + 3.5), -9.0, 3.6, CONCRETE)
        TW.floor(m, box(u0 + .3, v0, u1 - .3, v1), 3.6, top - 3.2, CONCRETE)
        TW.floor(m, box(u0 - .5, v0 - .7, u1 + .5, v1 + .7), top - 3.2, top - 2.7, CONCRETE)
        TW.floor(m, box(u0 + .1, v0, u1 - .1, v1), top - 2.7, top, CONCRETE)
        for s in (-1, 1):
            F = Frame((u0 + .1 if s < 0 else u1 - .1, (v0 + v1) / 2, 0), (s, 0, 0))
            for x in np.arange(v0 + 1.6, v1 - .8, 2.4) - (v0 + v1) / 2:
                m.relief(F, box(x - .8, top - 1.9, x + .8, top - .7), 0, .03, DARK, sides=False)
    for u0, u1 in spans:
        l = u1 - u0
        for s in (-1, 1):
            F = Frame(((u0 + u1) / 2, line, 0), (0, s, 0))
            m.block(F, -l / 2, l / 2, -8.0, high, 0, .25, IRON)
            for x in np.linspace(-l / 2, l / 2, max(int(l / 3.2), 2) + 1):
                m.block(F, x - .12, x + .12, -8.0, high, .25, .6, IRON)
            m.block(F, -l / 2, l / 2, high - .3, high, .25, .7, IRON)
    u0, u1, z = walk
    v = line + 5.0
    TW.floor(m, box(u0, v - 1.1, u1, v + 1.1), z - .2, z, IRON)
    n = max(int((u1 - u0) / 2.6), 2)
    u = np.linspace(u0, u1, n + 1)
    for w in (v - 1.1, v + 1.1):
        p = lambda k, h: np.column_stack([u[k], np.full(len(k), w), np.full(len(k), h)])
        i, j = np.arange(n), np.arange(1, n + 1)
        bars(m, [(u0, w, z + 2.4), (u0, w, z)], [(u1, w, z + 2.4), (u1, w, z)], .11, IRON)
        bars(m, p(np.arange(n + 1), z), p(np.arange(n + 1), z + 2.4), .07, IRON)
        bars(m, np.where((i % 2 == 0)[:, None], p(i, z), p(i, z + 2.4)), np.where((i % 2 == 0)[:, None], p(j, z + 2.4), p(j, z)), .05, IRON)
    # The water, white where it falls.
    x, y, angle, _, _ = PLACES[name]
    a = math.radians(angle)
    here = lambda gx, gz: np.array([[gx + 652000 - x, 6861800 - gz - y]]) @ np.array([[math.cos(a), -math.sin(a)], [math.sin(a), math.cos(a)]])
    lip = [q for (x0, z0), (x1, z1) in zip(ground.WEIR[:-1], ground.WEIR[1:]) for q in ((max(x0, -8205.0), z0), (min(x1, -8030.0), z0))]
    lip = np.vstack([here(*q) for q in lip if (q[0] < -8100) == (name == "dam_north")])
    for p, q in zip(lip[:-1], lip[1:]):
        if np.hypot(*(q - p)) > .1:
            F, l = between(q, p)
            F = F if F.n[1] > 0 else Frame(F.at([0, 0], 0), -F.n)
            m.strip(F, -l / 2 - .2, l / 2 + .2, [(1.5, -4.2), (.7, -3.6), (.35, -2.2), (0, -1.1), (-.5, -.93), (-1.2, -.99)], PAINT)
    return shapely.union_all([box(u0, v0 - 3.0, u1, v1 + 3.5) for u0, u1, v0, v1, _ in piers])


def dam_south(m, plans):
    """1933: two gates between three towers of concrete keep the Seine 3.3 m higher all through Paris. u: from the island to the wood, v: down the river."""
    return _weir(m, "dam_south", [(-37.0, -31.0, -6.0, 9.0, 18.4), (-2.6, 3.4, -6.0, 9.0, 18.4), (33.6, 39.6, -6.0, 9.0, 18.4)], [(-31.0, -2.6), (3.4, 33.6)], -1.0, .4, (-31.0, 33.6, 8.6))


def dam_north(m, plans):
    """The part between the island and the locks. u: from the locks to the island, v: down the river."""
    return _weir(m, "dam_north", [(-42.0, -36.0, -11.0, -3.0, 13.6), (-12.0, -7.0, -11.0, -3.0, 13.6), (34.0, 39.0, -11.0, -3.0, 13.6)], [(-36.0, -12.0), (-7.0, 34.0)], -8.0, .4, (-42.0, 39.0, 9.4))


# --- At the Lac Daumesnil ----------------------------------------------------------------------------------------------------------------

DAUB = 48                                                                  # rough-cast in ochre
GOLD, CREAM, ROCK, VINE = 8, 44, 28, 33                                    # finishes of churches.py, fronts.py, churches_parish.py and fire_stations.py


def shingles(m, ring, ridge, eave, top, rows, finish=TW.BROWN, bulge=.46, closed=True):
    """A roof of wooden shingles that swells like a pointed arch: from an outline (counterclockwise) up to a ridge between two points. Each row stands a little proud of the one above it."""
    ring = np.asarray(ring, float)
    a, b = (np.asarray(q, float) for q in ridge)
    along = np.clip(((ring - a) @ (b - a)) / max((b - a) @ (b - a), 1e-9), 0, 1)
    up = a + along[:, None] * (b - a)                                      # every point of the outline climbs to the nearest point of the ridge
    if closed:
        ring, up = np.vstack([ring, ring[:1]]), np.vstack([up, up[:1]])
    out = ring - up
    out /= np.maximum(np.linalg.norm(out, axis=1), 1e-9)[:, None]
    mid = (out[:-1] + out[1:]) / 2
    rise = lambda s: eave + (top - eave) * (s + bulge * s * (1 - s))
    s = np.linspace(0, 1, rows + 1)
    for s0, s1 in zip(s[:-1], s[1:]):
        low, high = ring + (up - ring) * s0, ring + (up - ring) * s1
        loft(m, lifted(low + out * .07, rise(s0) - .03), lifted(high, rise(s1)), finish, np.column_stack([mid, np.full(len(mid), .8)]))
        loft(m, lifted(low, rise(s0)), lifted(low + out * .07, rise(s0) - .03), finish, np.column_stack([mid * .2, np.full(len(mid), -1.0)]))


def eaves(m, ring, wall, eave, thick=.3, closed=True):
    """The edge of such a roof and its underside, from the wall outwards."""
    ring, wall = (np.vstack([q, q[:1]]) if closed else np.asarray(q) for q in (ring, wall))
    mid = ring[:-1] + ring[1:] - wall[:-1] - wall[1:]
    loft(m, lifted(ring, eave - thick), lifted(ring, eave), TW.BROWN, np.column_stack([mid, np.zeros(len(mid))]))
    loft(m, lifted(wall, eave - thick - .1), lifted(ring, eave - thick), DAUB, -UP)


def daubed(m, a, b, top, slits=True, base=2.6, bands=3):
    """A wall of the pavilions of Cameroon and Togo: logs at the foot, then bands of rough-cast that lean out like the rows of a thatch, with low slits between them."""
    F, l = between(a, b)
    h = (top - base) / bands
    m.relief(F, box(-l / 2, -1.0, l / 2, base), -.2, .02, DARK, sides=False)
    n = max(int(l / .42), 1)
    for x in -l / 2 + (np.arange(n) + .5) * l / n:
        m.strip(Frame(F.at([x, 0], 0), F.n), -.15, .15, [(.02, -1.0), (.12 + .03 * (int(x * 7) % 3), -1.0), (.12 + .03 * (int(x * 7) % 3), base + .1), (.02, base + .1)], WOOD)
    for k in range(bands):
        y = base + k * h
        m.strip(F, -l / 2 - .04, l / 2 + .04, [(0, y - .12), (.24, y - .06), (.33, y + .08), (.27, y + .3), (.10, y + h * .62), (0, y + h)], DAUB)
        c = max(int(l / 2.3), 1)
        if slits and k and l > 2.5:                                         # they lie right under the foot of the band above
            for x in (np.arange(c) + .5 - c / 2) * l / c:
                g = box(x - .68, y - .52, x + .68, y - .2)
                m.relief(F, g, .13, .16, DARK, sides=False)
                m.relief(F, g.buffer(.07, join_style=2).difference(g), .06, .22, WOOD)
                for e in np.linspace(x - .55, x + .55, 7):
                    m.block(F, e - .025, e + .025, y - .52, y - .2, .15, .2, WOOD)


def lean_to(m, a, b, deep=2.2, high=3.9, low=2.5):
    """A gallery along a wall: a low roof of shingles on posts painted dark red."""
    F, l = between(a, b)
    k = 7
    for i in range(k):
        y0, y1 = low + (high - low) * i / k, low + (high - low) * (i + 1) / k
        z0, z1 = deep * (1 - i / k), deep * (1 - (i + 1) / k)
        m.strip(F, -l / 2, l / 2, [(z0, y0 - .04), (z0 + .05, y0 - .02), (z1, y1)], TW.BROWN, ends=False)
    m.quads(np.stack([F.at([q], z)[0] for q, z in (((-l / 2, high - .12), .0), ((l / 2, high - .12), .0), ((l / 2, low - .12), deep), ((-l / 2, low - .12), deep))])[None], -UP[None], WOOD)
    m.block(F, -l / 2, l / 2, low - .3, low - .1, deep - .28, deep - .1, LV.CLAY)
    n = max(int(l / 1.6), 1)
    for x in np.linspace(-l / 2 + .15, l / 2 - .15, n + 1):
        m.lathe(F.at([x, 0], deep - .19), [(.17, -1.0), (.17, .12), (.10, .16), (.10, low - .28)], 7, LV.CLAY)


def pagoda(m, plans):
    """The pavilions of Cameroon and Togo from the colonial exhibition of 1931. Buddhists of all countries have shared the large one since 1977, with the greatest Buddha of Europe in it.
    Walls of ochre rough-cast in bands under roofs of 180,000 shingles of chestnut. u: from the porch to the back."""
    import pedestals as PD
    eave = 9.3
    # The body with its three roofs: the hall, the wings across it, and the porch with a round front.
    hall = np.array([(-12.0, -8.1), (14.7, -8.1), (14.7, 8.2), (-12.0, 8.2)])
    wings = np.array([(-5.3, -13.0), (7.9, -13.0), (7.9, 13.2), (-5.3, 13.2)])
    grow = lambda p, d: p + np.sign(p - p.mean(axis=0)) * d
    shingles(m, grow(hall, .55), ((-5.9, 0), (6.6, 0)), eave, 21.7, 52)
    shingles(m, grow(wings, .55), ((1.2, -6.9), (1.2, 6.9)), eave, 18.9, 46)
    t = np.linspace(-1, 1, 25)
    bow = np.column_stack([-15.6 + 2.0 * np.abs(t) ** 2.2, -t * 6.75])                     # the line of the posts, seen from above, from v = 6.75 to -6.75
    lip = np.column_stack([-16.15 + 2.1 * np.abs(t) ** 2.2, -t * 7.3])
    porch = np.vstack([lip, [(-5.0, -7.3), (-5.0, 7.3)]])
    shingles(m, porch, ((-11.1, 0), (-5.0, 0)), eave + .1, 19.3, 44)
    for ring, wall in ((grow(hall, .55), hall), (grow(wings, .55), wings)):
        eaves(m, ring, wall, eave)
    whole = shapely.union_all([Polygon(hall), Polygon(wings)])
    c = shapely.get_coordinates(shapely.geometry.polygon.orient(whole, 1).exterior)
    for a, b in zip(c[:-1], c[1:]):
        if a[0] < -11.9 and b[0] < -11.9:
            continue
        daubed(m, a, b, eave - .1)
        F, l = between(a, b)
        if F.n[0] < -.9 or abs(F.n[1]) > .9 and l > 10:                    # low galleries beside the porch and along the ends of the wings
            lean_to(m, a, b)
    # The porch: nine posts on a bow, a curved beam, and a band of rough-cast up to the roof.
    side = np.vstack([[(-12.0, 6.75)], bow, [(-12.0, -6.75)]])
    n = side[1:] - side[:-1]
    n = np.column_stack([n[:, 1], -n[:, 0], np.zeros(len(n))])
    n[np.einsum("ij,ij->i", n[:, :2], (side[1:] + side[:-1]) / 2 - [-10.0, 0]) < 0] *= -1
    push = lambda d: side + np.vstack([n[:1], (n[:-1] + n[1:]) / 2, n[-1:]])[:, :2] / np.linalg.norm(np.vstack([n[:1], (n[:-1] + n[1:]) / 2, n[-1:]]), axis=1)[:, None] * d
    for d0, z0, d1, z1, f in ((.05, 8.75, .18, 8.85, DAUB), (.18, 8.85, .2, 9.1, DAUB), (.2, 9.1, .06, 9.45, DAUB), (.16, 8.45, .16, 8.75, WOOD)):
        loft(m, lifted(push(d0), z0), lifted(push(d1), z1), f, n)
    loft(m, lifted(push(-.16), 8.45), lifted(push(.16), 8.45), WOOD, -UP)
    loft(m, lifted(push(-.16), 8.45), lifted(push(-.16), 9.4), WOOD, -n)
    loft(m, lifted(push(.16), 8.75), lifted(push(.05), 8.75), WOOD, UP)
    loft(m, lifted(lip, eave + .1), lifted(push(0)[1:-1], eave), DAUB, -UP)
    loft(m, lifted(push(-.1)[1:-1], eave - .05), lifted(np.column_stack([np.full(25, -11.9), side[1:-1, 1]]), eave - .05), WOOD, -UP)              # its ceiling
    for v in (-6.6, -5.3, -3.9, -2.0, 0, 1.95, 3.9, 5.3, 6.6):
        u = -15.6 + 2.0 * abs(v / 6.75) ** 2.2
        m.lathe((u, v, 0), [(.3, -1.0), (.3, .18), (.17, .22), (.135, 8.2), (.24, 8.3), (.24, 8.47)], 9, WOOD)
    # Its wall: a great window that narrows upwards, with the wheel of the teaching, over doors of ivory with lotus flowers.
    F = Frame((-12.0, 0, 0), (-1, 0, 0))
    pane = lambda y: 3.75 - (y - 2.7) * .33
    glass = Polygon([(-pane(2.7), 2.7), (pane(2.7), 2.7), (pane(8.3), 8.3), (-pane(8.3), 8.3)])
    m.relief(F, glass, -.3, -.1, 2, sides=False)
    for x in np.arange(-3, 4) * 1.05:
        y1 = min(8.3, 2.7 + (3.75 - abs(x)) / .33)
        m.block(F, x - .035, x + .035, 2.7, y1, -.12, -.02, WOOD)
    for y in (3.9, 5.1, 6.3, 7.5):
        m.block(F, -pane(y), pane(y), y - .035, y + .035, -.12, -.03, WOOD)
    for e in (1, -1):
        for k in range(3):                                                  # the bands go on beside it, cut off along its slanted edge
            y0, y1 = 2.6 + k * 2.2, 2.6 + (k + 1) * 2.2
            y1 = min(y1, 9.2)
            g = Polygon([(e * 8.1, y0), (e * pane(y0), y0), (e * pane(y1), y1), (e * 8.1, y1)])
            q = Polygon([(e * 8.1, y0 - .1), (e * (pane(y0) - .12), y0 - .1), (e * (pane(y0 + .5) - .1), y0 + .5), (e * 8.1, y0 + .5)])
            m.relief(F, g, -.3, .06, DAUB)
            m.relief(F, q, 0, .22, DAUB)
        for x in np.arange(4.4, 8.0, .42):
            m.strip(Frame(F.at([e * x, 0], 0), F.n), -.17, .17, [(.02, -1.0), (.14, -1.0), (.14, 2.6), (.02, 2.6)], WOOD)
        m.block(F, *sorted((e * 4.2, e * 8.1)), -1.0, 2.6, -.3, .03, DARK)
    m.block(F, -4.25, 4.25, 2.42, 2.74, -.2, .2, LV.CLAY)
    for x in (-4.2, -2.75, 2.75, 4.2):
        m.block(F, x - .11, x + .11, -1.0, 2.5, -.2, .16, LV.CLAY)
    m.relief(F, box(-4.2, -1.0, 4.2, 2.45), -.12, .02, CREAM, sides=False)
    m.relief(F, box(-.02, 0, .02, 2.4), .02, .03, DARK, sides=False)
    for e in (1, -1):
        for x0 in (3.05, 3.55):                                             # a key pattern on the outer leaves
            for y in np.arange(.25, 2.1, .52):
                key = shapely.union_all([box(x0, y, x0 + .34, y + .05), box(x0, y, x0 + .05, y + .4), box(x0, y + .35, x0 + .24, y + .4), box(x0 + .19, y + .16, x0 + .24, y + .4)])
                m.relief(F, shapely.affinity.scale(key, e, 1, origin=(0, 0)), .02, .04, DARK, sides=False)
        for k in np.arange(-3, 4):                                          # a lotus
            a = k * .42
            leaf = Polygon([(0, 0), (.09, .2), (0, .42), (-.09, .2)])
            m.relief(F, shapely.affinity.translate(shapely.affinity.rotate(leaf, -math.degrees(a), origin=(0, 0)), e * 1.35, 1.15), .02, .04 + .004 * (3 - abs(k)), LV.CLAY, sides=False)
    W = F.moved(y=5.55, z=.02)
    ringed = lambda r0, r1: Point(0, 0).buffer(r1, quad_segs=10).difference(Point(0, 0).buffer(r0, quad_segs=10))
    m.relief(W, ringed(1.12, 1.42), 0, .16, GOLD, back=True)
    m.relief(W, ringed(1.24, 1.30), .16, .18, WOOD, sides=False)
    m.relief(W, Point(0, 0).buffer(.36, quad_segs=6), 0, .18, GOLD, back=True)
    m.relief(W, ringed(.16, .24), .18, .2, WOOD, sides=False)
    for k in range(8):
        a = k * math.pi / 4
        m.relief(W, shapely.affinity.rotate(shapely.union_all([box(-.05, .3, .05, 1.2), Polygon([(-.13, .72), (.13, .72), (0, .92)])]), math.degrees(a), origin=(0, 0)), .02, .1, GOLD, back=True)
    # The small one, once Togo's: a hall that ends in a round front.
    small = [p for k, p in plans.items() if k.endswith("240754017")]
    if small:
        p = shapely.geometry.polygon.orient(small[0].simplify(.4), 1)
        c = shapely.get_coordinates(p.exterior)[:-1]
        d = np.linalg.norm(c - np.roll(c, -1, axis=0), axis=1)
        k = int(np.argmax(d))                                              # its back is the longest side
        back = (c[k] + c[(k + 1) % len(c)]) / 2
        x = np.array([-(c[(k + 1) % len(c)] - c[k])[1], (c[(k + 1) % len(c)] - c[k])[0]]) / d[k]
        far = max((c - back) @ x)
        ring = shapely.get_coordinates(shapely.geometry.polygon.orient(p.buffer(.5, join_style=2, mitre_limit=2), 1).exterior)[:-1]
        shingles(m, ring, (back + x * 5.2, back + x * (far - 6.9)), 5.4, 13.6, 30)
        loft(m, lifted(np.vstack([ring, ring[:1]]), 5.1), lifted(np.vstack([ring, ring[:1]]), 5.4), TW.BROWN, np.column_stack([np.roll(ring, -1, axis=0) + ring - 2 * ring.mean(axis=0), np.zeros(len(ring))]))
        PD.lid(m, p.buffer(.5, join_style=2, mitre_limit=2), 5.12, DAUB, up=False)
        for a, b in zip(c, np.roll(c, -1, axis=0)):
            daubed(m, a, b, 5.3, base=1.6, bands=2)
        f = back + x * far
        G = Frame((*f, 0), (*x, 0))
        m.relief(G, box(-1.5, -1.0, 1.5, 2.9), .1, .42, LV.CLAY)
        m.relief(G, box(-1.25, 0, 1.25, 2.6), .42, .44, DARK, sides=False)
        whole = shapely.union_all([whole, p])
    return shapely.union_all([whole, Polygon(np.vstack([bow, [(-12.0, -6.75), (-12.0, 6.75)]]))])


def grotto(m, edge, top, foot, luck=4):
    """A cliff of artificial rock along a line, seen from its right: hanging points of stone before dark caves, and ivy that falls over its upper edge."""
    g = np.random.default_rng(luck)
    line = LineString(edge)
    n, k = int(line.length / .42), 13
    t = np.linspace(0, line.length, n + 1)
    p = np.array([line.interpolate(s).coords[0] for s in t])
    d = np.gradient(p, axis=0)
    out = np.column_stack([d[:, 1], -d[:, 0]]) / np.linalg.norm(d, axis=1)[:, None]
    y = np.linspace(0, 1, k + 1)
    flutes = np.interp(t, np.linspace(0, line.length, n // 2 + 1), g.uniform(-1, 1, n // 2 + 1))
    lumps = np.array([np.interp(t, np.linspace(0, line.length, n // 5 + 2), g.uniform(-1, 1, n // 5 + 2)) for _ in y])
    grain = g.uniform(-1, 1, (k + 1, n + 1))
    cave = np.zeros((k + 1, n + 1))
    for s, w, h in ((.13, 1.1, .62), (.30, 1.5, .72), (.47, 1.2, .58), (.63, 1.7, .74), (.82, 1.2, .60)):
        x = np.abs(t - s * line.length) / w
        roof = h * np.sqrt(np.clip(1 - x ** 2, 0, 1)) + .09 * g.uniform(-1, .4, n + 1)
        cave = np.maximum(cave, (y[:, None] < roof) & (x < 1))
    deep = .55 * lumps + .3 * flutes + .14 * grain - 1.7 * cave + 1.5 * (1 - y[:, None]) ** 1.5
    q = np.concatenate([p + out * deep[i][:, None] for i in range(k + 1)]).reshape(k + 1, n + 1, 2)
    z = foot + (top - foot) * y[:, None] + .12 * grain * (y[:, None] > .02)
    v = np.dstack([q, z])
    a, b, c, e = v[:-1, :-1], v[:-1, 1:], v[1:, 1:], v[1:, :-1]
    dark = (cave[:-1, :-1] + cave[:-1, 1:] + cave[1:, 1:] + cave[1:, :-1]) >= 4
    ivy = y[1:, None] > (.80 + .1 * np.interp(t[:-1], np.linspace(0, line.length, 9), g.uniform(-1, 1, 9)))[None]
    for mask, f in ((dark, DARK), (~dark & ivy, VINE), (~dark & ~ivy, ROCK)):
        for tri in (np.stack([a, b, c], axis=2), np.stack([a, c, e], axis=2)):
            tri = tri[mask]
            w = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])
            m.add(tri, w / np.maximum(np.linalg.norm(w, axis=1), 1e-9)[:, None], f)
    inner = p - out * 1.6
    loft(m, v[-1], lifted(inner, top + .1), VINE, UP)
    for i in np.arange(0, n, .22):                                         # leaves over the edge, of every size
        w, h = int(i), abs(g.normal()) * .7
        at = p[w] + out[w] * (deep[-1, w] + g.uniform(-1.3, .22)) + g.normal(0, .12, 2)
        size = g.uniform(.12, .34)
        m.buds([(*at, top + .08 if (at - p[w] - out[w] * deep[-1, w]) @ out[w] < 0 else top - h)], (size, size, size * .6), VINE)


def temple_reuilly(m, plans):
    """Davioud, 1866: a round temple with eight Tuscan columns and a dome in steps, on a cliff of artificial rock with caves at the tip of the Île de Reuilly. u: east, v: north."""
    import pedestals as PD
    m.lathe((0, 0, 0), [(4.5, -1.5), (4.5, .05), (3.9, .05), (3.9, .22), (3.55, .22), (3.55, .42), (0, .42)], 32, STONE, flat=True)
    for a in np.arange(8) * math.pi / 4 + .39:
        c = (2.85 * math.cos(a), 2.85 * math.sin(a), .42)
        m.lathe(c, [(.40, 0), (.40, .1), (.36, .12), (.40, .2), (.36, .27), (.31, .3), (.31, 1.4), (.265, 3.55), (.265, 3.62), (.30, 3.66), (.265, 3.7), (.265, 3.82), (.38, 3.95)], 14, PAINT)
        T = PD.turned(math.degrees(a), c[:2], c[2])
        m.block(T, -.4, .4, 3.95, 4.08, -.4, .4, PAINT)
        m.block(Frame(T.o, -T.n), -.4, .4, 3.95, 4.08, -.4, .4, PAINT)
    y = 4.5
    m.lathe((0, 0, y), [(2.42, .5), (2.42, 0), (3.25, 0), (3.25, .38), (3.32, .38), (3.32, .46), (3.27, .5), (3.27, .82), (3.34, .86), (3.40, .98), (3.72, 1.04), (3.72, 1.2), (3.80, 1.32), (3.80, 1.38), (3.1, 1.44)], 32, PAINT)
    m.lathe((0, 0, y + .5), [(2.42, 0), (2.3, .4), (1.4, 1.5), (0, 1.9)][::-1], 24, PAINT)                                    # the vault inside
    steps, r = [], 3.35
    for r, h in ((3.35, 0), (3.02, .55), (2.55, 1.08), (1.95, 1.55), (1.2, 1.94), (.62, 2.2)):
        steps += [(r, 1.40 + h), (r - .02, 1.40 + h + .22)]
    m.lathe((0, 0, y), steps + [(.45, 3.86), (0, 3.9)], 32, STONE)
    m.block(Frame((0, 0, 0), (0, -1, 0)), -.32, .32, .42, 1.0, -.32, .32, STONE)                                             # what is left of a pedestal in its middle
    m.lathe((0, 0, .42), [(.42, 0), (.42, .1), (.3, .16), (.26, .7), (.36, .76), (.36, .84), (0, .84)], 10, STONE)
    grotto(m, [(-9.5, -7.9), (-5.5, -8.9), (-2.5, -9.7), (1.0, -10.9), (4.2, -9.9), (6.6, -7.6), (8.9, -4.6), (10.0, -.6), (10.0, 3.4), (8.2, 6.6)], -.1, -5.9)
    PD.rocks(m, [(6.6, -11.8, -5.9, .9, 1.1), (9.4, -8.9, -5.9, .7, .8), (12.4, -4.5, -5.9, 1.0, 1.2), (13.6, -.8, -5.9, .6, .8), (2.2, -14.5, -5.9, .7, .9), (-5.0, -13.0, -5.9, .8, .8), (17.0, 3.0, -5.9, .7, .9), (14.0, 6.0, -5.9, .9, .9)], ROCK, 7)
    return Point(0, 0).buffer(4.5, quad_segs=6)


# --- Where they stand -----------------------------------------------------------------------------------------------------------------------------

def _beside(place, u, v, turn):
    """A place in the axes of another building."""
    a = math.radians(place[2])
    return place[0] + u * math.cos(a) - v * math.sin(a), place[1] + u * math.sin(a) + v * math.cos(a), place[2] + turn


_ids = lambda *numbers: tuple("%016d" % k for k in numbers)
# Place (Lambert 93), direction of u in degrees, height of the ground, numbers of the buildings in the register.
_castle = ground.woods.CASTLE
PLACES = {
    "castle": (*_castle, 53.5, _ids(241617629, 241617747, 241617748, 241617746, 241617628, 241616386, 4286291, 4286292, 241617372, 241617376, 4285127, 241617375, 2009121539)),
    "vincennes_chapel": (*_beside(_castle, 115.0, -25.9, 4.9), 53.5, _ids(241617583)),
    "pagoda": (657079.0, 6858872.0, -13.6, 49.0, _ids(240754018, 240754017)), "temple_reuilly": (657105.9, 6859043.9, 0.0, 52.7, ()),
    "dam_south": (643933.0, 6863665.0, -65.6, 28.0, ()), "dam_north": (643835.0, 6863742.0, -38.0, 28.0, ())}


def walks(name):
    """What one walks on across the moat, and the walls beside it: quads in Lambert 93, or nothing."""
    if name != "castle":
        return np.zeros((0, 4, 3))
    q = np.array([k for a, b, half, _, z, _ in BRIDGES for k in deck_of(a, b, half, z)] + [deck_of(a, b, half, (.02, .02))[0] for a, b, half in GATES])
    x, y, angle, ground, _ = PLACES[name]
    c, s = math.cos(math.radians(angle)), math.sin(math.radians(angle))
    return q @ np.array([[c, s, 0], [-s, c, 0], [0, 0, 1]]) + [x, y, ground]


def build(name, homes, survey, part=0):
    return PA.placed(PLACES[name], globals()[name], homes, survey, part)
