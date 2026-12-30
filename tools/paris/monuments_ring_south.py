"""The monuments along the southern ring road for bake.py: the Maison internationale of the Cité universitaire, the Fondation Avicenne beside the ring road (not the new house 120 m further west, which looks like it from above),
the church of the Sacré-Cœur at Gentilly, the Palais du Bardo in the Parc Montsouris and the two chimneys of the incinerator of Ivry.

Places, directions, ground plans and heights are those of the register and the laser scan. The Palais du Bardo, a copy of the summer palace of the Bey of Tunis from the
World's Fair of 1867, burned down in 1991: its place is that of the map of 1979, where the platform it stood on still lies in the lawn, and its front is a free version.
Local coordinates (m): u and v as said for each building, z up from the ground.
"""
import math

import numpy as np
import shapely
from shapely.geometry import Point, Polygon, box

import louvre as LV
import palaces as PA
import towers as TW
from churches import SLATE, between, opening, pediment, plane, round_top
from louvre import BRONZE, PAINT
from monuments import SCARLET, paint, steps
from monuments_east import BRICK
from monuments_north_east import FOUR, half_dome
from monuments_south import CONCRETE, bars
from monuments_west import dressed, shell
from notre_dame import DARK, GLASS, IRON, LEAD, STONE, UP, Frame, wall
from palaces import FLAT
from towers import ALUMINIUM, SMOKE

LV.STYLES.update({
    # The Maison internationale, 1936: a castle of the time of Henri IV as an American saw it, with tall windows in pale stone.
    "maison": dict(pitch=4.3, floors=[(.9, 4.3, "flat", "", 1, 1.9), (7.2, 3.4, "flat", "flat", 1, 1.6), (12.2, 1.9, "flat", "", 1, 1.4)], order=[],
        ledges=[(.0, .5, .2), (6.0, .5, .3), (11.5, .3, .15)], rail=None, dormers=1),
    "maison_hall": dict(pitch=4.6, floors=[(.7, 4.4, "arch", None, 1, 2.3), (7.2, 7.6, "arch", "", 1, 2.3)], order=[],
        ledges=[(.0, .5, .2), (6.0, .5, .3)], rail=None, dormers=1),
    "maison_low": dict(pitch=4.3, floors=[(.9, 4.0, "arch", None, 1, 2.0), (7.2, 2.6, "flat", "", 1, 1.5)], order=[], ledges=[(.0, .5, .2), (6.0, .4, .25)], rail=None)})


# --- The Cité universitaire -------------------------------------------------------------------------------------------------------

def chimney(m, u, v, half, z0, z1):
    """A broad stack of brick with a stone head. half: half widths along u and v."""
    TW.floor(m, box(u - half[0], v - half[1], u + half[0], v + half[1]), z0, z1 - .7, BRICK)
    TW.floor(m, box(u - half[0] - .2, v - half[1] - .2, u + half[0] + .2, v + half[1] + .2), z1 - .7, z1, STONE)
    k = 0 if half[0] > half[1] else 1
    for e in np.arange(-half[k] + .5, half[k], .9):
        m.lathe((u + (e if k == 0 else 0), v + (e if k else 0), 0), [(.22, z1), (.18, z1 + .7), (0, z1 + .7)], 6, BRICK)


def internationale(m, plans):
    """Larson and Nielsen, 1936, paid for by Rockefeller: a hall between four wings with steep roofs. u: along it, towards the east; v: towards Boulevard Jourdan."""
    wings = lambda eave, top: [(1.0, eave + .5), (3.6, eave + 4.7), (6.4, top)]                                # a gutter behind which the dormers stand, then steep
    parts = [
        (box(-17.0, -8.0, 22.0, 12.0), 17.5, [(1.0, 18.0), (4.4, 24.0), (6.6, 27.2)], "maison_hall"),                         # the hall
        (box(-15.0, -14.2, 22.5, -8.0), 9.0, FLAT, "maison_low"),                                                                # and the terrace in front of it
        (box(-28.3, -22.5, -15.0, 12.0), 15.6, wings(15.6, 24.4), "maison"), (box(22.5, -22.5, 36.0, 11.5), 15.6, wings(15.6, 24.4), "maison"),
        (box(-28.3, 12.0, -16.0, 24.0), 10.6, FLAT, "maison"), (box(22.0, 11.5, 34.6, 22.0), 10.6, FLAT, "maison"),
        (box(-28.3, 24.0, -14.8, 47.0), 14.0, wings(14.0, 21.6), "maison"), (box(21.3, 22.0, 34.8, 46.4), 14.0, wings(14.0, 21.6), "maison"),
        (box(-67.5, -10.4, -28.3, 23.8), 14.6, [(3.4, 18.4)], "maison"),                                                       # the theatre
        (box(36.0, -5.0, 62.0, 19.5), 14.6, [(3.4, 18.4)], "maison"), (box(53.0, -9.0, 66.0, 2.0), 14.6, [(3.4, 18.4)], "maison")]
    parts[-1] = (parts[-1][0].difference(parts[-2][0]), *parts[-1][1:])
    shell(m, [(g, top, roof, dressed(m, lambda q, n, kind=kind: kind, low=-5.0)) for g, top, roof, kind in parts])
    # The middle of both fronts of the hall: a gable over the way in.
    for v, way in ((12.0, 1), (-8.0, -1)):
        F = Frame((2.5, v, 0), (0, way, 0))
        m.block(F, -5.2, 5.2, 0 if way > 0 else 8.6, 19.0, -.3, .9)
        for x in (-3.0, 0, 3.0):
            for y, h in ((.4, 5.0), (7.4, 7.6)) if way > 0 else ((9.4, 6.4),):
                q = round_top(1.9, h, x, y)
                m.relief(F, q, .9, .94, DARK if y < 1 else GLASS, sides=False)
                m.relief(F, q.buffer(.22, join_style="mitre").difference(q), .9, 1.1)
        m.ledge(F, -5.3, 5.3, 18.2, .8, .9, .5)
        m.ledge(F, -5.3, 5.3, 6.1, .5, .9, .3)
        pediment(m, F, 0, 19.0, 5.6, 2.8, .9)
        for e in (-1, 1):
            plane(m, [F.at([e * 5.6, 19.0], .9), F.at([e * 5.6, 19.0], -3.2), F.at([0, 21.8], -5.6), F.at([0, 21.8], .9)], SLATE)
    steps(m, Frame((2.5, 12.0, 0), (0, 1, 0)), -5.6, 5.6, .9, 3.4, -.6, .4, 5)
    for u, v, half, z0, z1 in ((-23.6, 3.0, (2.0, .8), 20.0, 30.2), (-21.6, -18.0, (.8, 1.6), 20.0, 27.4), (29.2, 3.0, (2.0, .8), 20.0, 30.2), (29.2, -18.0, (.8, 1.6), 20.0, 27.4),
            (-21.5, 35.0, (.8, 1.8), 17.0, 25.0), (28.0, 35.0, (.8, 1.8), 17.0, 25.0), (-12.0, 2.0, (.8, 1.8), 24.0, 30.0), (17.0, 2.0, (.8, 1.8), 24.0, 30.0)):
        chimney(m, u, v, half, z0, z1)
    # The little open bell tower on the ridge of the hall.
    TW.floor(m, box(1.0, .5, 4.0, 3.5), 26.8, 28.6, LEAD)
    for a in np.arange(8) * math.pi / 4:
        m.lathe((2.5 + 1.15 * math.cos(a), 2.0 + 1.15 * math.sin(a), 0), [(.13, 28.6), (.13, 30.8)], 6, PAINT)
    m.lathe((2.5, 2.0, 0), [(1.5, 30.8), (1.5, 31.1), (1.1, 31.9), (.35, 32.8), (.1, 34.6), (0, 35.4)], 8, LEAD)
    return shapely.union_all([g for g, *_ in parts])


def avicenne(m, plans):
    """Parent and Bloc with Foroughi and Ghiai, 1969, built as the house of Iran: two blocks of four storeys, one above the other, that hang from three black steel frames 38 m high.
    The white fronts stand back behind ladders of black steel; the one in the west is blind, and stairs wind up before it, one way round at first and the other way round above.
    u: along the building, towards Boulevard Jourdan; v: towards Porte d'Orléans."""
    foot, gap, top, storey, long, back, edge = 7.4, (19.8, 24.0), 36.4, 3.1, 20.5, 4.1, 5.3
    portals = (-15.0, 0.0, 15.0)
    for z0 in (foot, gap[1]):
        z1 = z0 + 4 * storey
        TW.floor(m, box(-long, -back, long, back), z0 - .4, z0, IRON)
        LV.flat(m, box(-long + .2, -back + .2, long - .2, back - .2), z1 + .05, CONCRETE)
        for s in (-1, 1):
            F = Frame((0, s * back, 0), (0, s, 0))
            x = np.linspace(-long, long, 13)
            glass = [box(p + .35, z0 + k * storey + .85, q - .35, z0 + k * storey + 2.5) for k in range(4) for p, q in zip(x[:-1], x[1:])] if s < 0 else []
            m.relief(F, box(-long, z0, long, z1 + .45).difference(shapely.union_all(glass)), -.2, 0, PAINT, back=True)
            for i, q in enumerate(glass):
                m.relief(F, q, -.16, -.12, SMOKE, sides=False)
                u0, y0, u1, y1 = q.bounds
                m.block(F, (u0 + u1) / 2 - .04, (u0 + u1) / 2 + .04, y0, y1, -.12, -.05, IRON)
                if i * 7 % 5 < 2:                                                                          # a blind, half drawn
                    m.relief(F, box(u0, y1 - .55 - .5 * (i % 3), u1, y1), -.12, -.08, PAINT, sides=False)
            for k in range(1, 4):                                                                          # the joint at each storey
                m.block(F, -long, long, z0 + k * storey - .05, z0 + k * storey + .05, 0, .03, IRON)
            # The ladder before it: a beam along the edge, rungs across at each floor, and posts.
            rungs = np.linspace(-long, long, 20)
            for k in range(5):
                z = z0 + k * storey - .1
                bars(m, [(-long, s * edge, z)], [(long, s * edge, z)], .12, IRON)
                bars(m, [(u, s * back, z) for u in rungs], [(u, s * edge, z) for u in rungs], .06, IRON)
            posts = rungs[::2] if s > 0 else rungs[::3]
            bars(m, [(u, s * edge, z0) for u in posts], [(u, s * edge, z1) for u in posts], .05, IRON)
        for e in (-1, 1):                                                                                  # the ends, white in a black frame
            F = Frame((e * long, 0, 0), (e, 0, 0))
            m.relief(F, box(-back, z0, back, z1 + .45), -.2, 0, PAINT, back=True)
            for k in range(5):
                m.block(F, -back, back, z0 + k * storey - .12, z0 + k * storey + .12, 0, .06, IRON)
            for q in (-back, back):
                m.block(F, q - .12, q + .12, z0 - .4, z1 + .45, 0, .08, IRON)
    for u in portals:
        for s in (-1, 1):
            bars(m, [(u, s * (edge + .35), -3.0)], [(u, s * (edge + .35), 38.0)], .42, IRON)
        for z, r in ((37.5, .5), (gap[1] - .75, .35), (foot - .75, .35)):
            bars(m, [(u, -edge - .35, z)], [(u, edge + .35, z)], r, IRON)
    # Between the blocks the flat of the director, with a terrace; lifts through everything.
    LV.flat(m, box(-long + .2, -back + .2, long - .2, back - .2), gap[0] + .1, CONCRETE)
    TW.floor(m, box(-13.5, -3.0, 1.4, 2.6), gap[0], gap[1] - .4, SMOKE)
    for u in np.linspace(-13.5, 1.4, 8):
        for v in (-3.0, 2.6):
            bars(m, [(u, v, gap[0])], [(u, v, gap[1] - .4)], .06, PAINT)
    core = box(1.4, -1.8, 6.2, 3.6)
    TW.floor(m, core, -3.0, foot - .3, CONCRETE)
    TW.floor(m, core, gap[0], gap[1] - .3, CONCRETE)
    TW.floor(m, core, top, 38.9, CONCRETE)
    # Two halls on the ground: the common room, and a low one beside it that reaches below the building.
    common = Polygon([(18.3, 35.4), (1.6, 29.0), (8.2, 12.5), (24.7, 19.0)])
    low = Polygon([(-4.5, 14.0), (-10.6, 11.7), (-8.1, 3.2), (1.4, 3.2), (1.4, 8.4), (-2.2, 8.4), (-2.2, 14.9)])
    for g, high, sill in ((common, 5.9, 3.1), (low, 3.9, .5)):
        g = shapely.geometry.polygon.orient(g, 1.0)
        c = np.array(g.exterior.coords)
        LV.flat(m, g, high - .15, CONCRETE)
        for a, b in zip(c[:-1], c[1:]):
            F, l = between(a, b)
            hole = box(-l / 2 + .8, sill, l / 2 - .8, high - .7) if l > 4 else Polygon()
            m.relief(F, box(-l / 2, -3.0, l / 2, high).difference(hole), -.25, 0, CONCRETE, back=True)
            if not hole.is_empty:
                m.relief(F, hole, -.2, -.15, SMOKE, sides=False)
                for x in np.linspace(*hole.bounds[::2], max(int(l / 1.9), 2) + 1)[1:-1]:
                    m.block(F, x - .05, x + .05, sill, high - .7, -.15, -.03, IRON)
            m.block(F, -l / 2, l / 2, high - .25, high, 0, .05, IRON)
    # The stairs, with a bridge to every floor.
    at, r0, r1, n = np.array([1.2, 11.4]), .3, 2.1, 16
    m.lathe((*at, 0), [(r0, -3.0), (r0, top + 1.2), (0, top + 1.2)], 10, IRON)
    levels = [foot + k * storey for k in range(5)] + [gap[1] + k * storey for k in range(5)]
    way, a, z = 1, -math.pi / 2, 0.0
    treads, bands = [], []
    while z < top - .1:
        if z > gap[0] + 2.0:
            way = -1
        b = a + way * 2 * math.pi / n
        z1 = z + storey / n
        p = lambda r, t, h: (*(at + r * np.array([math.cos(t), math.sin(t)])), h)
        q = [p(r0, a, z1), p(r1, a, z1), p(r1, b, z1), p(r0, b, z1)]
        treads.append(q if way > 0 else q[::-1])
        for lo, hi in ((-.3, .15), (1.0, 1.1)):
            q = [p(r1, a, z + lo), p(r1, b, z1 + lo), p(r1, b, z1 + hi), p(r1, a, z + hi)]
            bands.append(q if way > 0 else [q[1], q[0], q[3], q[2]])
        if len(treads) % 4 == 0:
            bars(m, [p(r1, a, z)], [p(r1, a, z + 1.1)], .025, IRON)
        a, z = b, z1
    m.quads(treads, np.tile(UP, (len(treads), 1)), IRON)
    m.quads([q[::-1] for q in treads], np.tile(-UP, (len(treads), 1)), IRON)
    out = np.array([[(q[0][0] + q[1][0]) / 2 - at[0], (q[0][1] + q[1][1]) / 2 - at[1], 0] for q in bands])
    out /= np.linalg.norm(out, axis=1)[:, None]
    m.quads(bands, out, IRON)
    m.quads([q[::-1] for q in bands], -out, IRON)
    for z in sorted(set(np.round(levels, 2))):
        TW.floor(m, box(at[0] - .55, back, at[0] + .55, at[1] - r1 + .5), z - .12, z, IRON)
        for u in (at[0] - .55, at[0] + .55):
            bars(m, [(u, back, z + 1.0)], [(u, at[1] - r1, z + 1.0)], .025, IRON)
    return shapely.union_all([common, low, core, Point(*at).buffer(.5), *(box(u - .5, s * (edge + .35) - .5, u + .5, s * (edge + .35) + .5) for u in portals for s in (-1, 1))])


# --- Gentilly -------------------------------------------------------------------------------------------------------------------------

def gentilly(m, plans):
    """The Sacré-Cœur, 1936, by Paquet: the students' church, cut off from them by the ring road since 1960. Four angels stand on its tower.
    u: from the altar to the front, towards the ring road; v: towards the west."""
    low = -4.0

    def sides(a, b, top, y, high, w=1.3, pitch=3.6, finish=STONE):
        """A plain wall with round windows and flat piers."""
        F, l = between(a, b)
        n = max(int(l // pitch), 1)
        xs = [-l / 2 + (i + .5) * l / n for i in range(n)]
        holes = [opening(m, F, 0, round_top(w, high, x, y, 4), .6, .18) for x in xs] if l > 2.4 else []
        wall(m, F, 0, box(-l / 2 - .02, low, l / 2 + .02, top), holes, .6, finish)
        for i in range(n + 1) if l > 2.4 else ():
            x = min(max(-l / 2 + i * l / n, -l / 2 + .35), l / 2 - .35)
            m.block(F, x - .35, x + .35, low, top - 1.4, 0, .35)
        m.ledge(F, -l / 2 - .2, l / 2 + .2, top - .8, .8, 0, .4)
        for x in np.arange(-l / 2 + .5, l / 2 - .3, .9):                                                    # little blind arches under the eaves
            m.relief(F, box(x, top - 1.7, x + .45, top - .9), 0, .22)
        return F
    # The nave, its arms and the choir.
    for s in (-1, 1):
        a, b = (21.2, s * 8.2), (8.2, s * 8.2)
        sides(*((b, a) if s < 0 else (a, b)), 18.2, 10.6, 4.2)
        plane(m, [(21.4, s * 8.6, 18.1), (7.8, s * 8.6, 18.1), (7.8, 0, 22.2), (21.4, 0, 22.2)], LEAD)
        for c in ([(8.2, s * 8.2), (8.2, s * 14.3), (-8.4, s * 14.3), (-8.4, s * 7.2)], [(-8.4, s * 7.2), (-18.4, s * 7.2)]):
            for a, b in zip(c[:-1], c[1:]):
                sides(*((b, a) if s < 0 else (a, b)), 19.0 if len(c) > 2 else 17.6, 9.4, 6.0 if a[1] == b[1] and len(c) > 2 else 3.6)
        LV.flat(m, box(-8.4, min(s * 7.2, s * 14.3), 8.2, max(s * 7.2, s * 14.3)), 19.0)
        for z, q in ((19.0, 12.8), (19.9, 11.4)):
            TW.floor(m, box(-7.0, min(s * 8, s * q), 6.8, max(s * 8, s * q)), z, z + .9, LEAD)
    LV.flat(m, box(-18.6, -7.2, -8.4, 7.2), 17.6)
    TW.floor(m, box(-18.6, -5.6, -8.4, 5.6), 17.6, 19.6, LEAD)
    a = np.linspace(math.pi / 2, 3 * math.pi / 2, 12)                                                       # the choir's round end
    ring = [(-18.4 + 7.2 * math.cos(t), 7.2 * math.sin(t)) for t in a]
    for p, q in zip(ring[:-1], ring[1:]):
        F = sides(p, q, 16.6, 0, 0)
        m.relief(F, round_top(.8, 3.4, 0, 8.6, 3), 0, .04, GLASS, sides=False)
    half_dome(m, (-18.4, 0), (-1, 0), 7.4, 16.6, 4.0, LEAD)
    # The dome over the crossing.
    TW.floor(m, box(-8.3, -8.3, 8.3, 8.3), 18.4, 21.4, STONE)
    m.lathe((0, 0, 0), [(8.0, 21.4), (8.0, 25.4), (8.5, 25.6), (8.5, 26.1), (7.8, 26.2)], 40, STONE)
    for t in np.arange(20) * math.pi / 10:
        F = Frame((8.0 * math.cos(t), 8.0 * math.sin(t), 0), (math.cos(t), math.sin(t), 0))
        m.relief(F, round_top(1.0, 2.7, 0, 22.1, 3), .0, .04, GLASS, sides=False)
        m.block(F.moved(x=1.25), -.2, .2, 21.4, 25.4, -.3, .25)
    PA.dome(m, (0, 0, 0), 7.9, 26.0, 6.4, 20, LEAD, 86, 40, LEAD)
    m.lathe((0, 0, 0), [(1.0, 32.2), (1.0, 33.0), (.3, 33.5), (.08, 34.0), (.08, 35.6), (0, 35.6)], 10, LEAD)
    # The front: a gable, and in it a deep round arch with a carved field over the doors.
    F = Frame((21.7, 0, 0), (1, 0, 0))
    arch = round_top(9.6, 13.6, 0, -.2, 10)
    front_ = box(-8.6, low, 8.6, 18.4).union(Polygon([(-8.6, 18.4), (8.6, 18.4), (0, 22.8)]))
    wall(m, F, 0, front_, [arch], 1.2)
    for k, z in ((0, -.4), (.55, -.8), (1.1, -1.2)):
        q = round_top(9.6 - 2 * k, 13.6 - k, 0, -.2, 10)
        m.relief(F, q.difference(round_top(9.6 - 2 * k - 1.1, 13.6 - k - .55, 0, -.2, 10)), z - .4, z)
    m.relief(F, round_top(7.4, 12.5, 0, -.2, 10), -1.7, -1.6, STONE, sides=False)
    for x in (-2.35, 0, 2.35):
        q = box(x - .85, 0, x + .85, 5.4)
        m.relief(F, q, -1.6, -1.55, BRONZE, sides=False)
        m.relief(F, q.buffer(.25, join_style="mitre").difference(q).intersection(box(-9, 0, 9, 9)), -1.6, -1.35)
    m.ledge(F, -3.7, 3.7, 5.7, .7, -1.6, .4)
    m.saint(F, 0, 6.6, -1.3, 4.6, 1)                                                                          # Christ among the students
    for i, x in enumerate((-2.9, -2.1, -1.3, 1.3, 2.1, 2.9)):
        m.saint(F, x, 6.5, -1.35, 3.0 - .22 * abs(x), i + 2)
    for e in (-1, 1):
        for x in (6.2, 7.7):
            m.block(F, e * x - .35, e * x + .35, low, 16.4, 0, .45)
        m.relief(F, round_top(.8, 3.0, e * 6.95, 9.4, 3), 0, .04, GLASS, sides=False)
    m.ledge(F, -8.8, 8.8, 17.4, .6, 0, .4)
    steps(m, F, -8.6, 8.6, 0, 1.8, -.6, 0, 4)
    # The tower, with its four angels of cast metal.
    u, v, r, walls = 17.9, -11.0, 3.95, 43.6
    for d in FOUR:
        T = Frame((u + d[0] * r, v + d[1] * r, 0), (*d, 0))
        holes = [opening(m, T, 0, round_top(1.25, 10.8, x, 30.4, 4), 1.0, 0, DARK) for x in (-1.75, 0, 1.75)]
        holes += [opening(m, T, 0, round_top(.7, 2.4, 0, y, 3), .5, .14) for y in (9.0, 15.0, 21.0)]
        wall(m, T, 0, box(-r, low, r, walls), holes, .8)
        for x in (-3.4, 3.4):
            m.block(T, x - .55, x + .55, low, walls - 1.6, 0, .4)
        for x in (-.87, .87):
            m.lathe(T.at([x, 30.4], -.35), [(.3, 0), (.2, .3), (.2, 9.0), (.34, 9.6)], 8)
        for y in np.arange(31.0, 39.0, 1.0):
            m.block(T, -2.4, 2.4, y, y + .2, -.9, -.55, LEAD)
        for y in (27.6, 41.8):
            m.ledge(T, -r - .3, r + .3, y, .9, 0, .55)
    TW.floor(m, box(u - r - .5, v - r - .5, u + r + .5, v + r + .5), walls - .6, walls, STONE)
    first = len(m.f)
    for su in (-1, 1):
        for sv in (-1, 1):
            G = Frame((u + su * 3.2, v + sv * 3.2, 0), (su * .7071, sv * .7071, 0))
            m.saint(G, 0, walls, 0, 4.4, 2 + su + 3 * sv)
            for e in (-1, 1):                                                                                # folded wings, higher than the head
                m.relief(G.moved(z=-.35), Polygon([(e * .1, walls + 1.2), (e * .95, walls + 1.7), (e * 1.15, walls + 3.6), (e * .75, walls + 5.2), (e * .2, walls + 3.6)]).buffer(0), -.1, .1, BRONZE, back=True)
    paint(m, first, BRONZE)
    m.lathe((u, v, 0), [(3.0, walls), (3.0, walls + 4.4), (3.35, walls + 4.7), (3.35, walls + 5.2)], 8, STONE, True, math.pi / 8)
    for t in np.arange(8) * math.pi / 4:
        T = Frame((u + 2.78 * math.cos(t), v + 2.78 * math.sin(t), 0), (math.cos(t), math.sin(t), 0))
        m.relief(T, round_top(1.0, 3.4, 0, walls + .6, 3), .0, .05, DARK, sides=False)
    m.lathe((u, v, 0), [(3.2, walls + 5.2), (2.55, walls + 8.0), (1.45, walls + 11.8), (.25, walls + 15.4)], 8, STONE, True, math.pi / 8)
    bars(m, [(u, v, walls + 15.0)], [(u, v, walls + 18.2)], .07, IRON)
    bars(m, [(u, v - .7, walls + 17.2)], [(u, v + .7, walls + 17.2)], .07, IRON)
    return shapely.union_all([box(-8.4, -14.3, 8.2, 14.3), box(8.2, -8.6, 22.0, 8.6), box(-18.4, -7.2, -8.4, 7.2), Polygon(ring), box(u - r - .4, v - r - .4, u + r + .4, v + r + .4)])


# --- The Parc Montsouris ----------------------------------------------------------------------------------------------------------

def horseshoe(w, high, x=0.0, y=0.0, n=8):
    """A door whose arch is wider than the door."""
    r = w * .6
    c = y + high - r
    a = np.linspace(-.6, math.pi + .6, 2 * n + 1)
    return shapely.union(box(x - w / 2, y, x + w / 2, c), Polygon([(x + r * math.cos(t), c + r * math.sin(t)) for t in a]).buffer(0))


def bardo(m, plans):
    """Chapon, 1867, after the palace of the Bey of Tunis: white plaster over wood. The weather office left it in 1974, and since then it stands empty.
    u: towards the lake, v: towards Avenue Reille."""
    base, top = 1.3, 8.6
    main, wings = box(-9.5, -7.4, 8.0, 7.4), [box(-9.5, 7.4, 10.0, 12.4), box(-9.5, -12.4, 10.0, -7.4)]
    whole = shapely.union_all([main, *wings])
    TW.floor(m, whole.buffer(.35, join_style="mitre"), -1.5, base, STONE)
    LV.flat(m, main, top)

    def crown(F, x0, x1, y):
        """Steps like those of a pyramid along the edge of a roof."""
        n = max(int(round((x1 - x0) / 1.3)), 1)
        for i in range(n):
            c = x0 + (i + .5) * (x1 - x0) / n
            m.relief(F, shapely.union_all([box(c - .45, y, c + .45, y + .35), box(c - .28, y, c + .28, y + .65), box(c - .11, y, c + .11, y + .95)]), -.3, 0, PAINT, back=True)

    def white(a, b, high, doors=(), windows=(), deep=.4):
        F, l = between(a, b)
        holes = []
        for x, w, h in doors:
            holes.append(horseshoe(w, h, x, base))
            m.relief(F, holes[-1].buffer(.32).difference(holes[-1]).intersection(box(-l, base, l, 99)), 0, .1, PAINT)
        for x, y, w, h in windows:
            q = horseshoe(w, h, x, y)
            holes.append(q)
            m.relief(F, q, -deep, -deep + .03, DARK, sides=False)
            m.relief(F, box(x - w * .85, y - .35, x + w * .85, y + h + .45).difference(q), 0, .1, PAINT)
            for k in np.arange(-w * .45, w * .5, .3):                                                       # a turned grille
                m.block(F, x + k - .03, x + k + .03, y, y + h * .62, -.12, -.06, IRON)
        wall(m, F, 0, box(-l / 2 - .01, base, l / 2 + .01, high), holes, deep, PAINT)
        m.ledge(F, -l / 2 - .1, l / 2 + .1, high - .6, .35, 0, .25, PAINT)
        crown(F, -l / 2, l / 2, high)
        return F
    # The porch between the wings: five arches on slender columns, and the wall behind it.
    F = white((8.0, -7.4), (8.0, 7.4), top, [(x, 2.0, 4.9) for x in (-5.8, -2.9, 0, 2.9, 5.8)])
    for x in (-7.2, -4.35, -1.45, 1.45, 4.35, 7.2):
        m.lathe(F.at([x, base], .12), [(.3, 0), (.2, .25), (.17, 2.9), (.32, 3.3), (.36, 3.6)], 8, STONE)
    G = Frame((4.6, 0, 0), (1, 0, 0))
    m.relief(G, box(-7.4, base, 7.4, top), -.1, 0, PAINT, sides=False)
    for x, w, h in ((-4.6, 1.3, 3.2), (0, 1.9, 4.2), (4.6, 1.3, 3.2)):
        m.relief(G, horseshoe(w, h, x, base), 0, .03, DARK, sides=False)
    for s in (-1, 1):                                                                                          # its two ends
        m.relief(Frame((6.3, s * 7.4, 0), (0, -s, 0)), box(-1.75, base, 1.75, top), -.1, 0, PAINT, sides=False)
    white((-9.5, 12.4), (-9.5, -12.4), top, windows=[(x, 3.0, 1.2, 2.9) for x in (-10.0, -6.0, -2.0, 2.0, 6.0, 10.0)])
    for s in (-1, 1):
        a, b = (-9.5, s * 12.4), (10.0, s * 12.4)
        white(*((a, b) if s < 0 else (b, a)), top + .6, windows=[(x, 3.0, 1.2, 2.9) for x in (-7.6, -3.8, 0, 3.8, 7.6)])
        a, b = (10.0, s * 7.4), (10.0, s * 12.4)
        F = white(*((b, a) if s < 0 else (a, b)), top + .6, windows=[(0, 3.0, 1.7, 3.6)])
        a, b = (8.0, s * 7.4), (10.0, s * 7.4)
        white(*((b, a) if s < 0 else (a, b)), top + .6)
        LV.flat(m, wings[0 if s > 0 else 1], top + .55)
        PA.dome(m, (6.6, s * 9.9, 0), 1.9, top + 1.3, 1.7, 8, PAINT, 88, 16, PAINT)
        m.lathe((6.6, s * 9.9, 0), [(2.0, top + .5), (2.0, top + 1.3)], 16, PAINT)
        m.lathe((6.6, s * 9.9, 0), [(.1, top + 2.9), (.05, top + 3.8), (.18, top + 3.9), (0, top + 4.2)], 6, IRON)
    # The hall in the middle rises above the roof, with coloured panes all around, under a ribbed dome.
    m.lathe((-1.5, 0, 0), [(5.2, top - .1), (5.2, top + 2.6), (5.5, top + 2.8), (5.5, top + 3.1), (4.7, top + 3.2)], 8, PAINT, True, math.pi / 8)
    for t in np.arange(8) * math.pi / 4:
        F = Frame((-1.5 + 4.81 * math.cos(t), 4.81 * math.sin(t), 0), (math.cos(t), math.sin(t), 0))
        for x in (-1.1, 0, 1.1):
            m.relief(F, horseshoe(.6, 1.5, x, top + .6, 4), 0, .04, GLASS, sides=False)
    PA.dome(m, (-1.5, 0, 0), 4.6, top + 3.1, 4.3, 16, PAINT, 88, 32, PAINT)
    m.lathe((-1.5, 0, 0), [(.16, top + 7.3), (.08, top + 8.6), (.26, top + 8.8), (.05, top + 9.1), (0, top + 10.0)], 8, IRON)
    F = Frame((8.35, 0, 0), (1, 0, 0))
    steps(m, F, -3.6, 3.6, 0, 3.0, -.3, base, 8)
    for e in (-1, 1):                                                                                        # two lions sit beside the steps
        m.block(F, e * 4.3 - .6, e * 4.3 + .6, -.5, base * .75, 0, 3.0)
        PA.lion(m, F.moved(x=e * 4.3, z=1.5), base * .75)
    return whole.buffer(.35, join_style="mitre")


# --- Ivry -----------------------------------------------------------------------------------------------------------------------------

def smokestack(m, plans):
    """A chimney of the incinerator, 1969: 80 m of concrete, with bands in red and white for the aircraft at its top."""
    r = lambda z: 4.3 - 1.5 * z / 80
    m.lathe((0, 0, 0), [(r(0) + .4, -2.0), (r(0) + .4, 1.2), (r(0), 1.4), (r(62), 62.0)], 28, CONCRETE)
    for i in range(6):
        z0, z1 = 62 + 3 * i, 65 + 3 * i
        m.lathe((0, 0, 0), [(r(z0), z0), (r(z1), z1)], 28, SCARLET if i % 2 else PAINT)
    m.lathe((0, 0, 0), [(r(80), 80.0), (r(80) - .5, 80.0), (r(80) - .5, 76.0), (0, 76.0)], 28, DARK)
    for z in (30.0, 61.0, 77.0):                                                                              # walks around it
        TW.floor(m, Point(0, 0).buffer(r(z) + 1.0, quad_segs=7).difference(Point(0, 0).buffer(r(z) - .1, quad_segs=7)), z - .12, z, IRON)
        for y in (.55, 1.1):
            m.lathe((0, 0, z), [(r(z) + .97, y - .03), (r(z) + 1.0, y), (r(z) + .97, y + .03)], 28, IRON)
    F = Frame((r(0), 0, 0), (1, 0, 0))
    for e in (-.25, .25):
        bars(m, [(r(2) + .25, e, 2.5)], [(r(79) + .25, e, 80.4)], .035, IRON)
    z = np.arange(3.0, 80.0, .6)
    bars(m, np.column_stack([r(z) + .25, np.full(len(z), -.25), z]), np.column_stack([r(z) + .25, np.full(len(z), .25), z]), .02, IRON)
    return Point(0, 0).buffer(4.7, quad_segs=8)


# --- Where they stand -----------------------------------------------------------------------------------------------------------------------------

# Place (Lambert 93), direction of u in degrees, height of the ground, numbers of the buildings in the register.
PLACES = {
    "internationale": (651388.0, 6857875.0, -18.9, 74.6, ("0000000241912576",)),
    "avicenne": (651175.5, 6857731.55, 71.0, 78.7, ("0000000241912596", "0000000241912595")),
    "gentilly": (651265.8, 6857549.5, 75.4, 76.2, ("0000000243307886", "0000000243307884", "0000000243307885")),
    "bardo": (651334.5, 6858136.0, 90.0, 76.0, ()),
    "smokestack_north": (655070.0, 6858263.0, 90.0, 34.8, ()),
    "smokestack_south": (655129.0, 6858164.0, 90.0, 34.8, ())}

MAKE = {"smokestack_north": smokestack, "smokestack_south": smokestack}


def build(name, homes, survey, part=0):
    return PA.placed(PLACES[name], MAKE.get(name) or globals()[name], homes, survey, part)
