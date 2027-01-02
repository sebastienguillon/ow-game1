"""Stadiums, racecourses and what else stands in the Bois de Boulogne, for bake.py: the Parc des Princes over the ring road, the courts of Roland-Garros and the stands of
Longchamp as they were in 1984, those of Auteuil and Vincennes, the greenhouses of Auteuil, Bagatelle, the windmill of Longchamp and the Grande Cascade.

Places, directions, ground plans and heights are those of the register and the laser scan. Three of them are gone since: the stands of Longchamp of 1966 (torn down in 2015),
the centre court of 1928 (2018) and the round court of 1980 (2019). They are free versions on the place where they stood.
Local coordinates (m): u and v as said for each building, z up from the ground.
"""
import math

import numpy as np
import shapely
from scipy import ndimage
from shapely.geometry import LineString, Point, Polygon, box

import louvre as LV
import palaces as PA
import sources
import towers as TW
from churches import SLATE, between, plane, round_top
from louvre import PAINT
from monuments import SCARLET, steps
from monuments_north_east import RUBBLE as ROCK
from monuments_south import AZURE, CONCRETE, TURF, bars
from monuments_west import PANE, RESEDA, dressed, shell
from notre_dame import DARK, GLASS, IRON, LEAD, STONE, UP, WOOD, Frame, wall
from palaces import FLAT
from towers import ALUMINIUM, SMOKE

REDCLAY = 31                                # crushed brick on the courts
LV.STYLES.update({
    "bagatelle": dict(pitch=3.1, floors=[(.5, 3.3, "flat", "", 1, 1.4), (5.6, 1.9, "flat", "", 1, 1.2)], order=[], ledges=[(.0, .5, .15), (4.6, .3, .2), (8.6, .8, .5)], rail=9.6)})


def loft(m, a, b, finish, toward):
    """Faces between two rows of points. toward: a direction or a point per face for the side one sees."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    q = np.stack([a[:-1], a[1:], b[1:], b[:-1]], axis=1)
    n = np.cross(q[:, 2] - q[:, 0], q[:, 3] - q[:, 1])
    l = np.linalg.norm(n, axis=1)
    ok = l > 1e-6
    q, n = q[ok], n[ok] / l[ok][:, None]
    t = np.broadcast_to(np.asarray(toward, float), (len(l), 3))[ok]
    way = np.einsum("ij,ij->i", n, t) < 0
    q[way], n[way] = q[way][:, ::-1], -n[way]
    m.quads(q, n, finish)


def lifted(p, z):
    return np.column_stack([p, np.broadcast_to(np.asarray(z, float), len(p))])


def bowl(m, inner, outer, z0, z1, rows, seats=None, out=None):
    """Steps of concrete with seats between two lines of the same number of points. seats: the finish of each stretch between two points, None for a gangway."""
    inner, outer = np.asarray(inner, float), np.asarray(outer, float)
    back = np.append(outer - inner, np.zeros((len(inner), 1)), axis=1)
    back = (back[:-1] + back[1:]) / 2
    up = (z1 - z0) / rows
    at = lambda k: inner + (outer - inner) * k / rows
    for k in range(rows):
        p, q, z = at(k), at(k + 1), z0 + k * up
        loft(m, lifted(p, z), lifted(p, z + up), CONCRETE, -back)
        loft(m, lifted(p, z + up), lifted(q, z + up), CONCRETE, UP)
        if seats is not None:
            s, e = at(k + .55), at(k + .68)
            for f in set(seats) - {None}:
                for i, j in PA_runs([v == f for v in seats]):
                    loft(m, lifted(s[i:j + 2], z + up + .4), lifted(e[i:j + 2], z + up + .85), f, -back[i:j + 1] + UP * .1)
                    loft(m, lifted(s[i:j + 2], z + up + .4), lifted(e[i:j + 2], z + up + .85), f, back[i:j + 1])
                    loft(m, lifted(at(k + .2)[i:j + 2], z + up + .4), lifted(s[i:j + 2], z + up + .4), f, UP)


def PA_runs(mask):
    return np.flatnonzero(np.diff(np.concatenate([[0], np.asarray(mask, int), [0]]))).reshape(-1, 2) - [0, 1]


# --- The Parc des Princes -------------------------------------------------------------------------------------------------------------

def round_square(a, b, k, t):
    """Points of an ellipse that is almost a rectangle, at the angles t."""
    c, s = np.cos(t), np.sin(t)
    return np.column_stack([a * np.sign(c) * np.abs(c) ** (2 / k), b * np.sign(s) * np.abs(s) ** (2 / k)])


def princes(m, plans):
    """Taillibert, 1972: fifty ribs of concrete, none like the other, carry the roof over all seats without a pillar. The ring road passes below.
    u: along the pitch, towards the north-east."""
    n = 100
    # Even steps along the outer line, not even angles.
    t = np.linspace(0, 2 * np.pi, 4001)
    line = round_square(119.0, 89.0, 2.5, t)
    s = np.append(0, np.cumsum(np.hypot(*np.diff(line, axis=0).T)))
    t = np.interp(np.linspace(0, s[-1], n + 1), s, t)
    t[-1] = t[0]
    O, I = round_square(119.0, 89.0, 2.5, t), round_square(79.0, 49.0, 3.0, t)
    O[-1], I[-1] = O[0], I[0]
    away = np.append(O / np.hypot(*O.T)[:, None], np.zeros((n + 1, 1)), axis=1)
    away_ = (away[:-1] + away[1:]) / 2
    edge = 27.4 + 2.4 * np.sin(t) ** 2                                      # the roof is higher over the long sides
    mix = lambda k: I + (O - I) * k
    # The roof: a rim towards the pitch with the lamps in it, and a surface that rises outwards.
    levels = [(0.0, 23.2 + 0 * edge), (.5, 24.0 + (edge - 23.2) * .35), (1.0, edge)]
    for (k0, z0), (k1, z1) in zip(levels[:-1], levels[1:]):
        loft(m, lifted(mix(k0), z0), lifted(mix(k1), z1), CONCRETE, UP)
        loft(m, lifted(mix(k0), z0 - 1.3), lifted(mix(k1), z1 - 1.1), CONCRETE, -UP)
    loft(m, lifted(I, 21.9), lifted(I, 23.2), ALUMINIUM, -away_)
    loft(m, lifted(mix(.012), 22.0), lifted(mix(.012), 22.9), GLASS, -away_)
    loft(m, lifted(O, edge - 1.1), lifted(O, edge), CONCRETE, away_)
    # Outside: the back of the upper seats leans outwards above a glazed hall.
    loft(m, lifted(O * .895, 8.6), lifted(O * .985, edge - 1.1), CONCRETE, away_ - UP * .3)
    loft(m, lifted(O * .955, 8.6), lifted(O * .895, 8.6), CONCRETE, UP)
    loft(m, lifted(O * .955, 7.6), lifted(O * .955, 8.6), CONCRETE, away_)
    loft(m, lifted(O * .955, 7.6), lifted(O * .89, 7.6), CONCRETE, -UP)
    loft(m, lifted(O * .89, 3.6), lifted(O * .89, 7.6), SMOKE, away_)
    loft(m, lifted(O * .93, 3.6), lifted(O * .89, 3.6), CONCRETE, UP)
    loft(m, lifted(O * .93, -2.0), lifted(O * .93, 3.6), CONCRETE, away_)
    # The seats, in the colours of the club and the town.
    seats = [(SCARLET, AZURE, AZURE, SCARLET, PAINT)[i // 5 % 5] for i in range(n)]
    pitch = round_square(63.0, 42.0, 6.0, t)
    pitch[-1] = pitch[0]
    a, b = pitch + (O - pitch) * .02, pitch + (O - pitch) * .40
    loft(m, lifted(pitch, -3.4), lifted(a, -1.6), CONCRETE, -away_ + UP * .1)
    bowl(m, a, b, -1.6, 5.2, 14, seats)
    loft(m, lifted(b, 5.2), lifted(b, 9.0), SMOKE, -away_)
    c = pitch + (O - pitch) * .36
    loft(m, lifted(c, 7.8), lifted(c, 10.0), CONCRETE, -away_)
    loft(m, lifted(c, 7.8), lifted(b, 7.8), CONCRETE, -UP)
    bowl(m, c, pitch + (O - pitch) * .86, 9.0, 22.6, 20, seats)
    loft(m, lifted(pitch + (O - pitch) * .86, 22.6), lifted(pitch + (O - pitch) * .86, 27.0), DARK, -away_)
    # The ribs: over the roof, around its edge and down to the ground.
    for i in range(0, n, 2):
        o, k = O[i], I[i]
        d = (o - k) / np.hypot(*(o - k))
        F = Frame((*o, 0), (-d[1], d[0], 0))
        F.r = np.array([*d, 0])
        l, z = float(np.hypot(*(o - k))), float(edge[i])
        r = np.array([(-l * .96, 23.5), (-l * .55, z - 1.6), (-l * .2, z + 1.2), (-3.0, z + 2.4), (.2, z + 2.0), (1.5, z + .4), (1.9, z - 3.0), (1.3, 17.0), (-.3, 9.0), (-2.4, 3.0), (-3.0, -1.5),
            (-5.6, -1.5), (-5.0, 3.0), (-3.0, 9.4), (-1.5, 17.0), (-1.2, z - 2.0), (-2.6, z - .4), (-l * .5, z - 3.0), (-l * .96, 23.0)])
        m.relief(F, Polygon(r).buffer(0), -.42, .42, CONCRETE, back=True)
    TW.floor(m, Polygon(pitch).buffer(-.2), -3.1, -2.9, TURF)
    ring = lambda g, w=.06: g.buffer(w).difference(g.buffer(-w)) if g.geom_type == "Polygon" else g.buffer(w)
    lines = [ring(box(-52.5, -34, 52.5, 34)), ring(LineString([(0, -34), (0, 34)])), ring(Point(0, 0).buffer(9.15, quad_segs=12)), Point(0, 0).buffer(.2)]
    for e in (-1, 1):
        lines += [ring(box(min(e * 52.5, e * d), -h, max(e * 52.5, e * d), h)) for d, h in ((36.0, 20.16), (47.0, 9.16))] + [Point(e * 41.5, 0).buffer(.2)]
    TW.floor(m, shapely.union_all(lines), -2.9, -2.88, PAINT)
    for e in (-1, 1):                                                        # the goals
        bars(m, [(e * 52.5, -3.66, -3.2)] * 2 + [(e * 52.5, 3.66, -3.2)], [(e * 52.5, -3.66, -.7), (e * 52.5, -3.66, -.7), (e * 52.5, 3.66, -.7)], .07, PAINT)
        bars(m, [(e * 52.5, -3.66, -.7)], [(e * 52.5, 3.66, -.7)], .07, PAINT)
    return Polygon(O).buffer(-3.0).difference(Polygon(pitch).buffer(-.2))


# --- Roland-Garros -----------------------------------------------------------------------------------------------------------------------

def central(m, plans):
    """The centre court as it stood from 1928 to 2018: twelve sides, steep rows of concrete, and a light roof over the western stand. u: along the court, towards the north-east."""
    k = np.radians([0, 32, 58, 90, 122, 148, 180, 212, 238, 270, 302, 328, 360])
    outer = np.array([(46.0, 0), (46.0, 22), (30, 41.5), (0, 41.5), (-30, 41.5), (-46.0, 22), (-46.0, 0), (-46.0, -22), (-30, -41.5), (0, -41.5), (30, -41.5), (46.0, -22), (46.0, 0)])
    inner = np.array([(20.2, 0), (20.2, 8.0), (17.5, 10.6), (0, 10.6), (-17.5, 10.6), (-20.2, 8.0), (-20.2, 0), (-20.2, -8.0), (-17.5, -10.6), (0, -10.6), (17.5, -10.6), (20.2, -8.0), (20.2, 0)])
    away = np.append(outer[:-1] + outer[1:], np.zeros((len(k) - 1, 1)), axis=1)
    loft(m, lifted(inner, -1.2), lifted(inner, 1.3), RESEDA, -away)
    mid = inner + (outer - inner) * .42
    bowl(m, inner, mid, .8, 5.6, 9, [RESEDA] * 12)
    loft(m, lifted(mid, 5.6), lifted(mid, 7.0), CONCRETE, -away)
    bowl(m, mid, outer * .985, 7.0, 15.6, 13, [RESEDA] * 12)
    loft(m, lifted(outer * .985, 15.6), lifted(outer * .985, 16.8), CONCRETE, -away)
    loft(m, lifted(outer * .985, 16.8), lifted(outer, 16.8), CONCRETE, UP)
    ring = Polygon(outer)
    # Outside: piers, a dark hall behind them on the ground, and openings in the walls above.
    c = np.array(shapely.geometry.polygon.orient(ring, 1.0).exterior.coords)
    for a, b in zip(c[:-1], c[1:]):
        F, l = between(a, b)
        n = max(int(round(l / 4.4)), 1)
        x = -l / 2 + (np.arange(n) + .5) * l / n
        holes = [box(q - 1.5, .0, q + 1.5, 3.6) for q in x] + [box(q - 1.4, 5.2, q + 1.4, 7.4) for q in x] + [box(q - 1.4, 9.4, q + 1.4, 11.0) for q in x]
        for q in holes:
            m.relief(F, q, -.9, -.85, DARK, sides=False)
        wall(m, F, 0, box(-l / 2, -1.5, l / 2, 16.8), holes, .9, CONCRETE)
        for y in (4.2, 8.3, 15.4):
            m.ledge(F, -l / 2, l / 2, y, .45, 0, .3, CONCRETE)
    # The roof of the west stand, on slender posts at its back.
    for u0, u1 in ((-30.0, 30.0),):
        m.quads([[(u0, 24.0, 19.2), (u1, 24.0, 19.2), (u1, 42.5, 20.6), (u0, 42.5, 20.6)]], [np.array([0, -.08, 1.0])], ALUMINIUM)
        m.quads([[(u0, 42.5, 20.3), (u1, 42.5, 20.3), (u1, 24.0, 18.9), (u0, 24.0, 18.9)]], [np.array([0, .08, -1.0])], PAINT)
        for v, z, s in ((24.0, 18.9, -1), (42.5, 20.3, 1)):
            q = [(u0, v, z), (u1, v, z), (u1, v, z + .35), (u0, v, z + .35)]
            m.quads([q if s < 0 else q[::-1]], [(0, s, 0)], ALUMINIUM)
        u = np.linspace(u0 + .5, u1 - .5, 9)
        bars(m, np.column_stack([u, 0 * u + 41.0, 0 * u + 15.0]), np.column_stack([u, 0 * u + 41.0, 0 * u + 20.4]), .12, RESEDA)
        bars(m, np.column_stack([u, 0 * u + 34.0, 0 * u + 13.0]), np.column_stack([u, 0 * u + 34.0, 0 * u + 19.8]), .1, RESEDA)
    # The court itself.
    q = lambda a, b, c, d, z: [(a, b, z), (c, b, z), (c, d, z), (a, d, z)]
    lines = [box(-11.9, s * 5.485 - .03, 11.9, s * 5.485 + .03) for s in (-1, 1)] + [box(-11.9, s * 4.115 - .03, 11.9, s * 4.115 + .03) for s in (-1, 1)] + [box(s * 11.88 - .04, -5.5, s * 11.88 + .04, 5.5) for s in (-1, 1)]
    lines += [box(s * 6.4 - .03, -4.1, s * 6.4 + .03, 4.1) for s in (-1, 1)] + [box(-6.4, -.03, 6.4, .03)]
    TW.floor(m, Polygon(inner), -.32, -.3, REDCLAY)
    TW.floor(m, shapely.union_all(lines), -.3, -.28, PAINT)
    net(m, -.28)
    return ring


def net(m, z):
    m.quads([[(0, -6.4, z + .05), (0, 6.4, z + .05), (0, 6.4, z + .85), (0, -6.4, z + .85)], [(0, 6.4, z + .05), (0, -6.4, z + .05), (0, -6.4, z + .85), (0, 6.4, z + .85)]], [(1, 0, 0), (-1, 0, 0)], IRON)
    for e, d in ((1, (1, 0, 0)), (-1, (-1, 0, 0))):
        q = [(e * .03, -6.4, z + .85), (e * .03, 6.4, z + .85), (e * .03, 6.4, z + .95), (e * .03, -6.4, z + .95)]
        m.quads([q if e > 0 else q[::-1]], [d], PAINT)
    bars(m, [(0, -6.4, z), (0, 6.4, z)], [(0, -6.4, z + 1.05), (0, 6.4, z + 1.05)], .05, RESEDA)


def arena(m, plans):
    """The first court, 1980: a round bowl of concrete that everybody called the bullring."""
    t = np.linspace(0, 2 * np.pi, 41)
    outer, inner = round_square(30.0, 30.0, 2, t), round_square(19.2, 10.6, 5, t)
    outer[-1], inner[-1] = outer[0], inner[0]
    away = np.append(outer[:-1] + outer[1:], np.zeros((40, 1)), axis=1)
    loft(m, lifted(inner, -1.2), lifted(inner, 1.1), RESEDA, -away)
    bowl(m, inner, outer * .97, .7, 8.4, 14, [RESEDA] * 40)
    loft(m, lifted(outer * .97, 8.4), lifted(outer * .97, 9.4), CONCRETE, -away)
    loft(m, lifted(outer * .97, 9.4), lifted(outer, 9.4), CONCRETE, UP)
    loft(m, lifted(outer, 4.4), lifted(outer, 9.4), CONCRETE, away)
    loft(m, lifted(outer, 4.4), lifted(outer * .88, 3.4), CONCRETE, -UP)
    loft(m, lifted(outer * .88, -1.0), lifted(outer * .88, 3.4), SMOKE, away)
    for a in t[:-1:2]:
        F = Frame((29.6 * math.cos(a), 29.6 * math.sin(a), 0), (math.cos(a), math.sin(a), 0))
        m.relief(F.cut(0), Polygon([(.7, -1.5), (.7, 9.4), (0, 9.4), (-2.6, 4.0), (-1.2, 4.0), (-.4, -1.5)]), -.22, .22, CONCRETE, back=True)
    TW.floor(m, Polygon(inner), -.32, -.3, REDCLAY)
    lines = [box(-11.9, s * 5.485 - .03, 11.9, s * 5.485 + .03) for s in (-1, 1)] + [box(-11.9, s * 4.115 - .03, 11.9, s * 4.115 + .03) for s in (-1, 1)] + [box(s * 11.88 - .04, -5.5, s * 11.88 + .04, 5.5) for s in (-1, 1)]
    TW.floor(m, shapely.union_all(lines), -.3, -.28, PAINT)
    net(m, -.28)
    return Polygon(outer)


# --- Racecourses ----------------------------------------------------------------------------------------------------------------------------

def stand(m, u0, u1, front, back, rows, tiers, roof, lodges, finish=CONCRETE, s=-1, posts=10.0, seats=None):
    """A stand along u. s: the side of v on which the course lies. tiers: (from, to) as v away from the front and heights; roof: (how far to the front, to the back, its height, how thick);
    lodges: (v from, v to, height) of what stands behind and on top."""
    n = max(int(round((u1 - u0) / posts)), 1)
    u = np.linspace(u0, u1, n + 1)
    at = lambda v: s * -v + front                                      # v counts from the front edge backwards
    for (v0, z0), (v1, z1) in tiers:
        k = max(int(round((v1 - v0) / .85)), 1)
        k = min(k, rows)
        gaps = u[1:-1] if n > 2 else u[:0]                               # a gangway below every beam of the roof
        x = np.concatenate([[u0], np.column_stack([gaps - .6, gaps + .6]).ravel(), [u1]])
        bowl(m, np.column_stack([x, np.full(len(x), at(v0))]), np.column_stack([x, np.full(len(x), at(v1))]), z0, z1, k, [seats if not i % 2 else None for i in range(len(x) - 1)] if seats else None)
        up, deep = (z1 - z0) / k, (v1 - v0) / k
        S_ = Frame((0, at(v0), 0), (0, s, 0))
        for g in gaps:
            for i in range(k):                                           # a step between two rows, and a rail to hold on to at every fourth
                m.block(S_, *sorted((g * S_.r[0] - .55, g * S_.r[0] + .55)), z0 + i * up, z0 + (i + .5) * up, -deep * i, -deep * i + .3 if i else .02, finish)
                if i % 4 == 2:
                    y, w = z0 + (i + 1) * up, s * -(v0 + (i + .4) * deep) + front
                    bars(m, [(g, w, y), (g, w - s * deep * 1.6, y)], [(g, w, y + .95), (g, w - s * deep * 1.6, y + 1.6 * up + .95)], .025, IRON)
                    bars(m, [(g, w, y + .95)], [(g, w - s * deep * 1.6, y + 1.6 * up + .95)], .03, IRON)
        w = at(v0 + .12)                                                 # and one along the front
        posts_at = np.linspace(u0 + .1, u1 - .1, max(int((u1 - u0) / 2.0), 2))
        bars(m, [(q, w, z0 + 1.0) for q in posts_at], [(q, w, z0 + 1.42) for q in posts_at], .025, IRON)
        bars(m, [(u0, w, z0 + 1.4)], [(u1, w, z0 + 1.4)], .035, IRON)
        for a, way in ((u0, -1), (u1, 1)):                               # their ends
            F = Frame((a, 0, 0), (way, 0, 0))
            x = lambda v: at(v) * F.r[1]
            m.relief(F, Polygon([(x(v0), z0 - 3), (x(v1), z0 - 3), (x(v1), z1 + 1.0), (x(v0), z0 + 1.0)]).buffer(0), -.3, 0, finish, back=True)
        F = Frame(((u0 + u1) / 2, at(v0), 0), (0, s, 0))
        m.block(F, -(u1 - u0) / 2, (u1 - u0) / 2, z0 - 1.6, z0 + 1.0, -.25, 0, finish)
        if z0 > 3:
            q = [(u0, at(v0), z0 - 1.6), (u1, at(v0), z0 - 1.6), (u1, at(v1), z1 - 1.2), (u0, at(v1), z1 - 1.2)]
            loft(m, q[:2], q[3:1:-1], finish, -UP)
    v0, v1, z, thick = roof
    lo, hi = sorted((at(v0), at(v1)))
    TW.floor(m, box(u0 - .8, lo, u1 + .8, hi), z - thick * .4, z, finish)
    E_ = Frame(((u0 + u1) / 2, lo if s < 0 else hi, 0), (0, s, 0))       # the gutter along its free edge, and the seams of its sheets
    m.block(E_, -(u1 - u0) / 2 - .85, (u1 - u0) / 2 + .85, z - thick * .4 - .1, z + .16, -.1, .06, LEAD)
    for q in np.arange(u0 + 1.0, u1, 2.0):
        m.block(Frame((q, (lo + hi) / 2, 0), (0, s, 0)), -.05, .05, z - .02, z + .09, -(hi - lo) / 2, (hi - lo) / 2, LEAD)
    for a in u:                                                          # beams that grow towards the back
        F = Frame((a, 0, 0), (1, 0, 0))
        x = lambda v: at(v) * F.r[1]
        b = v0 + (v1 - v0) * .72
        m.relief(F, Polygon([(x(v0 + .2), z - thick * .4), (x(b), z - thick * 1.7), (x(v1), z - thick * 1.4), (x(v1), z - thick * .3)]).buffer(0), -.25, .25, finish, back=True)
    for a, b, top in lodges:
        lo, hi = sorted((at(a), at(b)))
        for p, q in (((u0, lo), (u1, lo)), ((u1, lo), (u1, hi)), ((u1, hi), (u0, hi)), ((u0, hi), (u0, lo))):
            F, l = between(p, q)
            k = max(int(round(l / 5.0)), 1)
            storeys = max(int(round(top / 3.6)), 1)
            h = top / storeys
            holes = [box((i - k / 2) * l / k + .45, j * h + .9, (i + 1 - k / 2) * l / k - .45, (j + 1) * h - .6) for i in range(k) for j in range(storeys)] if l > 6 else []
            for g in holes:
                m.relief(F, g, -.4, -.36, SMOKE, sides=False)
            wall(m, F, 0, box(-l / 2, -2.5, l / 2, top), holes, .4, finish)
        LV.flat(m, box(u0, lo, u1, hi), top, finish)
    lo, hi = sorted((at(min(t[0][0] for t in tiers)), at(max([t[1][0] for t in tiers] + [q[1] for q in lodges]))))
    return box(u0, lo, u1, hi)


def boxes(m, at, z, finish=CONCRETE):
    """Small houses on a roof."""
    for u0, u1, v0, v1, high in at:
        TW.floor(m, box(u0, v0, u1, v1), z, z + high, finish)


def longchamp(m, plans):
    """The two stands of 1966, 160 and 60 m long, of white concrete with a great roof each. The new one of 2018 stands in their place. u: along the straight, towards the north; the course lies at -v."""
    plan = [stand(m, u0, u1, 0, 30, 26, [((0, .6), (11.0, 5.2)), ((9.0, 9.4), (21.0, 17.2))], (1.0, 27.0, 23.6, 1.6), [(21.0, 30.0, 19.6)], CONCRETE, -1, 8.0, PAINT) for u0, u1 in ((-80, 80), (-150, -92))]
    boxes(m, [(u - 4, u + 4, 20.5, 26.0, 3.2) for u in (-120, -56, 0, 56)], 23.6)
    F = Frame((92.0, 6.0, 0), (0, -1, 0))                                # the post with the clock and the numbers
    TW.floor(m, box(88.0, 4.0, 96.0, 7.0), -1.0, 9.0, CONCRETE)
    m.relief(F.moved(z=2.0), box(-3.6, 2.0, 3.6, 8.4), 0, .05, DARK, sides=False)
    return shapely.union_all([*plan, box(88.0, 4.0, 96.0, 7.0)])


def auteuil(m, plans):
    """Walter and Destailleur, 1924: three stands of concrete, among the first with a roof that hangs free over the rows. u: along the straight, towards the north; the course lies at -v."""
    out = []
    for name, (u0, u1), (du, dv), tops in (("big", (-52.0, 48.0), (0, 0), (-50, -14, 12, 45)), ("big", (75.0, 176.0), (0, 0), (94, 122, 142, 172)), ("small", (-30.5, 39.4), TWO, (-28, 6, 36))):
        first = len(m.p)
        out.append(stand(m, u0, u1, -16.6, 0, 24, [((0, .8), (8.6, 3.4)), ((8.4, 6.4), (22.0, 15.6))], (7.6, 26.6, 21.0, 1.5), [(22.0, 32.6 if name == "big" else 28.0, 8.6)], CONCRETE, -1, 9.0, PAINT))
        F = Frame(((u0 + u1) / 2, 6.0, 0), (0, 1, 0))
        l = (u1 - u0) / 2
        k = int(l * 2 / 5)
        holes = [box((i - k / 2) * 2 * l / k + .7, y, (i + 1 - k / 2) * 2 * l / k - .7, y + 2.6) for i in range(k) for y in (10.4, 14.4)]
        for q in holes:
            m.relief(F, q, -.4, -.36, SMOKE, sides=False)
        wall(m, F, 0, box(-l, 8.0, l, 21.0), holes, .4, CONCRETE)
        m.ledge(F, -l, l, 20.2, .8, 0, .5, CONCRETE)
        boxes(m, [(u - 4.0, u + 4.0, -1.5, 6.0, 3.6) for u in tops], 21.0)
        if du:
            for q in m.p[first:]:
                q += [du, dv, 0]
            out[-1] = shapely.affinity.translate(out[-1], du, dv)
    return shapely.union_all(out)


def jean_bouin(m, plans):
    """The stand beside the rugby lawn, with four bays under a flat roof, as it was until 2010. u: along the lawn, towards the east; the lawn lies at -v."""
    return stand(m, -47, 47, 0, 0, 14, [((0, .9), (10.2, 6.2))], (2.4, 13.4, 10.6, 1.0), [(10.2, 13.2, 9.3)], CONCRETE, -1, 11.75, PAINT)


def vincennes_stand(m, plans):
    """The new stand of the trotting races, opened in 1983: 165 m long, a roof without pillars over the rows, and a slanted wall of blue glass towards the wood.
    u: along the straight, towards the north-east; the course lies at +v."""
    u0, u1, top = -96.0, 88.0, 24.4
    plan = stand(m, u0 + 5, u1, 33.0, 0, 30, [((0, .8), (12.0, 6.6)), ((11.0, 9.4), (22.0, 16.0))], (.4, 48.0, top, 1.4), [(22.0, 48.0, top - .8)], CONCRETE, 1, 9.2, SCARLET)
    # The wall of glass, between a grid of white steel.
    a, b = -15.0, -26.8
    n = 34
    u = np.linspace(u0, u1, n + 1)
    loft(m, [(x, b, 3.4) for x in u], [(x, a, top) for x in u], PANE, (0, -1, .4))
    F = Frame(((u0 + u1) / 2, b, 0), (0, -1, 0))
    m.block(F, -(u1 - u0) / 2, (u1 - u0) / 2, -1.5, 3.4, -.3, 0, CONCRETE)
    rows = [(b + (a - b) * k / 6, 3.4 + (top - 3.4) * k / 6) for k in range(7)]
    for v, z in rows:
        bars(m, [(u0, v - .1, z + .05)], [(u1, v - .1, z + .05)], .11, PAINT)
    for i in range(0, n + 1):
        bars(m, [(u[i], b - .1, 3.45)], [(u[i], a - .1, top + .05)], .08 if i % 4 else .2, PAINT)
        if i < n and i % 4 in (0, 3):
            for k in range(6):
                j = i if (k % 2 == 0) == (i % 4 == 0) else i + 1
                bars(m, [(u[j], rows[k][0] - .1, rows[k][1])], [(u[2 * i + 1 - j], rows[k + 1][0] - .1, rows[k + 1][1])], .07, PAINT)
    for x, way in ((u0, -1), (u1, 1)):
        F = Frame((x, 0, 0), (way, 0, 0))
        m.relief(F, Polygon([(b * F.r[1], -1.5), (a * F.r[1], -1.5), (a * F.r[1], top), (b * F.r[1], 3.4)]).buffer(0), -.3, 0, CONCRETE, back=True)
    boxes(m, [(x, x + 9, 0, 3.4, 2.6) for x in np.arange(u0 + 16, u1 - 12, 19.0)], top, ALUMINIUM)
    return plan.union(box(u0, b, u1, a + .5))


# --- Greenhouses ------------------------------------------------------------------------------------------------------------------------------

def vault(m, a, b, half, eave, top, step=2.6, ends=True, foot=.8):
    """A long house of glass from a to b with a round roof."""
    F, l = between(a, b)
    t = np.linspace(-1, 1, 11)
    arch = [(half * math.cos(x), eave + (top - eave) * math.sin(x)) for x in np.linspace(0, math.pi, 11)]
    m.strip(F, -l / 2, l / 2, [(half, -1.0), (half, foot)], STONE, ends=False)
    m.strip(F, -l / 2, l / 2, [(half, foot), *arch, (-half, foot)], PANE, ends=False)
    m.strip(F, -l / 2, l / 2, [(-half, foot), (-half, -1.0)], STONE, ends=False)
    n = max(int(round(l / step)), 1)
    for x in -l / 2 + np.arange(n + 1) * l / n:                           # its iron, painted in a pale green
        pts = np.array([F.at([x, y], z * 1.004) for z, y in [(half, foot), *arch, (-half, foot)]])
        bars(m, pts[:-1], pts[1:], .06, RESEDA)
    for z, y in ((half, eave), arch[3], (0, top), arch[7], (-half, eave)):
        bars(m, [F.at([-l / 2, y + .03], z * 1.004)], [F.at([l / 2, y + .03], z * 1.004)], .06, RESEDA)
    if ends:
        for x, way in ((-l / 2, -1), (l / 2, 1)):
            G = Frame(F.at([x, 0], 0), F.r * way)
            m.relief(G, Polygon([(half, foot), *arch, (-half, foot)]), -.05, 0, PANE, sides=False)
            m.relief(G, box(-half, -1, half, foot), -.1, 0, STONE)
            for q in np.linspace(-half, half, max(int(half), 2) + 1)[1:-1]:
                m.block(G, q - .05, q + .05, foot, eave + (top - eave) * math.sqrt(max(1 - (q / half) ** 2, 0)), 0, .06, RESEDA)
            m.block(G, -half, half, eave - .08, eave + .08, 0, .08, RESEDA)
    return LineString([a, b]).buffer(half, cap_style="flat")


def sheds(m, u0, u1, v0, v1, n, eave=1.9, top=3.3):
    """Rows of low glasshouses side by side, their ridges from v0 to v1."""
    w = (u1 - u0) / n
    for i in range(n):
        F, l = between((u0 + (i + .5) * w, v1), (u0 + (i + .5) * w, v0))
        m.strip(F, -l / 2, l / 2, [(w / 2, eave), (0, top), (-w / 2, eave)], PANE, ends=False)
        bars(m, [F.at([-l / 2, 0], 0) + UP * top], [F.at([l / 2, 0], 0) + UP * top], .08, RESEDA)
    for (a, b) in (((u0, v0), (u0, v1)), ((u1, v1), (u1, v0))):              # the long sides
        F, l = between(a, b)
        m.relief(F, box(-l / 2, -1.0, l / 2, .7), -.1, 0, STONE)
        m.relief(F, box(-l / 2, .7, l / 2, eave), -.05, 0, PANE, sides=False)
    teeth = [(u0 + k * w / 2, top if k % 2 else eave) for k in range(2 * n + 1)]
    for v, way in ((v1, -1), (v0, 1)):
        F = Frame((0, v, 0), (0, way, 0))
        x = lambda u: u * F.r[0]
        m.relief(F, box(*sorted((x(u0), x(u1)))[:1], -1.0, max(x(u0), x(u1)), .7), -.1, 0, STONE)
        m.relief(F, Polygon([(x(u0), .7), *((x(u), z) for u, z in teeth), (x(u1), .7)]).buffer(0), -.05, 0, PANE, sides=False)
        for u, z in teeth:
            m.block(F, x(u) - .05, x(u) + .05, .7, z, 0, .06, RESEDA)
    return box(u0, v1, u1, v0)


def serres(m, plans):
    """Formigé, 1898: the city's flowers grew here, in palaces of cast iron and glass around a lawn. u: along the palm house, towards the east; v: towards the north."""
    out = [vault(m, (-50.2, 0), (-9.0, 0), 7.4, 3.6, 6.4), vault(m, (9.0, 0), (50.2, 0), 7.4, 3.6, 6.4), vault(m, (-9.0, 0), (9.0, 0), 8.4, 6.0, 11.0)]
    # The dome of the palm house, on a square of glass.
    TW.floor(m, box(-6.2, -6.2, 6.2, 6.2), 9.6, 10.4, RESEDA)
    for d in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        F = Frame((d[0] * 6.0, d[1] * 6.0, 0), (*d, 0))
        m.relief(F, box(-6.0, 8.0, 6.0, 12.4), -.05, 0, PANE)
        for x in np.linspace(-6, 6, 9):
            m.block(F, x - .06, x + .06, 8.0, 12.4, 0, .07, RESEDA)
        m.ledge(F, -6.2, 6.2, 12.3, .3, 0, .25, RESEDA)
    PA.dome(m, (0, 0, 0), 6.0, 12.5, 3.6, 16, PANE, 86, 32, RESEDA)
    m.lathe((0, 0, 0), [(.9, 15.9), (.9, 16.7), (.2, 17.2), (.05, 18.4), (0, 18.4)], 8, RESEDA)
    F = Frame((0, 8.4, 0), (0, 1, 0))
    m.relief(F, round_top(3.2, 4.2, 0, 0, 6), 0, .06, DARK, sides=False)
    steps(m, F, -3.0, 3.0, .1, 2.4, -1.2, 0, 5)
    # The two pairs beside the lawn: four small vaults each, and a warmer house before them.
    for u in (-37.0, 38.6):
        g = box(u - 14.0, 31.0, u + 14.0, 86.6)
        for i in range(4):
            x = u - 10.5 + 7.0 * i
            out.append(vault(m, (x, 31.0), (x, 86.6), 3.45, 2.4, 4.4 if i % 3 else 3.6, 3.5))
        for k in (0, 1):
            x = u + (k - .5) * 14.2
            out.append(vault(m, (x, 14.6), (x, 28.0), 7.0, 3.0, 5.4 if k else 5.0))
    # Beyond them the plain houses where the seedlings grew, in rows, until the court of 2019 took their place.
    for u0, u1, n, v0, v1, z in ((76.0, 128.0, 13, 84.0, 58.0, -1.0), (76.0, 134.0, 14, 54.0, 36.0, -1.0), (76.0, 134.0, 14, 32.0, 8.0, -1.4), (76.0, 134.0, 14, 4.0, -20.0, -1.9), (66.0, 124.0, 10, -34.0, -63.0, -1.9)):
        first = len(m.p)
        out.append(sheds(m, u0, u1, v0, v1, n))
        m.p[first:] = [p + [0, 0, z] for p in m.p[first:]]                  # the ground falls towards the south
    return shapely.union_all([g.buffer(.02) for g in out])


# --- Bagatelle, the windmill and the cascade ---------------------------------------------------------------------------------------------

def bagatelle(m, plans):
    """Bélanger, 1777: built in 64 days, because the count of Artois had bet with the queen. Its upper floor is of 1865. u: along the garden front, towards the east; v: towards the garden."""
    whole = box(-9.6, -7.6, 9.6, 7.6)
    first = len(m.f)
    shell(m, [(whole, 9.6, FLAT, dressed(m, lambda q, n: "bagatelle", low=-1.0))])
    # The round drawing room that stands out of the garden front, with its dome.
    m.lathe((0.4, 7.0, 0), [(4.3, -1.0), (4.3, 9.0), (4.7, 9.3), (4.7, 9.8), (4.2, 9.9)], 32, STONE)
    for a in np.radians([25, 60, 90, 120, 155]):
        d = np.array([math.cos(a), math.sin(a), 0])
        F = Frame(np.array([.4, 7.0, 0]) + d * 4.28, d)
        for y, h in ((.5, 3.4), (5.6, 1.9)):
            m.relief(F, box(-.62, y, .62, y + h), 0, .05, GLASS, sides=False)
            m.relief(F, box(-.82, y - .15, .82, y + h + .2).difference(box(-.62, y, .62, y + h)), -.05, .14)
            m.block(F, -.04, .04, y, y + h, .05, .09, PAINT)
    PA.dome(m, (.4, 7.0, 0), 4.2, 9.9, 4.9, 16, SLATE, 84, 32, LEAD)
    m.lathe((.4, 7.0, 0), [(.5, 14.6), (.5, 15.2), (.1, 15.8), (.04, 17.6), (0, 17.6)], 8, LEAD)
    F = Frame((0, -7.6, 0), (0, -1, 0))                                  # the way in, between columns
    for x in (-2.2, 2.2):
        m.lathe(F.at([x, 0], 1.0), [(.42, 0), (.42, .3), (.32, .5), (.28, 3.9), (.42, 4.2), (.42, 4.4)], 12)
    m.block(F, -2.9, 2.9, 4.4, 5.1, 0, 1.6)
    m.relief(F, box(-.8, 0, .8, 3.3), 0, .05, WOOD, sides=False)
    steps(m, F, -2.6, 2.6, .1, 1.6, -.6, 0, 3)
    boxes(m, [(-6.4, -5.2, -3.0, 0.5, 2.0), (5.2, 6.4, -3.0, .5, 2.0)], 9.6, STONE)
    return whole.union(Point(.4, 7.0).buffer(4.4, quad_segs=6))


def moulin(m, plans):
    """What is left of the abbey of Longchamp: its windmill, put back up under Haussmann."""
    m.lathe((0, 0, 0), [(4.4, -1.0), (4.2, .4), (3.5, 8.8), (3.8, 9.0), (3.8, 9.3)], 24, STONE)
    m.lathe((0, 0, 0), [(4.0, 9.3), (3.4, 10.6), (1.6, 12.6), (0, 13.4)], 24, SLATE)
    for a, y in ((.4, 3.2), (2.3, 5.6), (4.2, 2.6)):
        d = np.array([math.cos(a), math.sin(a), 0])
        m.relief(Frame(d * (4.2 - .083 * y), d), round_top(.9, 1.6, 0, y, 4), .0, .12, DARK)
    d = np.array([-.8, -.6, 0])                                           # it looks towards the racecourse
    F = Frame(d * 5.0 + UP * 9.8, d)
    m.relief(Frame(d * 4.0, d), round_top(1.1, 2.2, 0, 0, 4), .0, .15, WOOD)
    m.lathe(F.at([0, -.35], -.6), [(.35, 0), (.35, .7), (0, .7)], 8, IRON)
    bars(m, [F.at([0, 0], -2.4)], [F.at([0, 0], .3)], .2, WOOD)
    for k in range(4):
        a = math.radians(38 + 90 * k)
        e, s = np.array([math.cos(a), math.sin(a)]), np.array([-math.sin(a), math.cos(a)])
        at = lambda l, w: F.at(e * l + s * w, 0.0)
        bars(m, [at(0, 0)], [at(8.2, 0)], .11, WOOD)
        for w in (.75, 1.5):
            bars(m, [at(1.6, w)], [at(8.1, w)], .04, WOOD)
        for l in np.arange(1.6, 8.2, .65):
            bars(m, [at(l, -.1)], [at(l, 1.5)], .035, WOOD)
    return Point(0, 0).buffer(4.3, quad_segs=6)


# The rock of the cascade (Lambert 93), seen from above.
CRAG = Polygon([(x + 652000, 6861800 - z) for x, z in ((-7683, -1064), (-7676, -1057), (-7664, -1054), (-7653, -1056), (-7648, -1066), (-7650, -1082), (-7661, -1090), (-7672, -1088), (-7680, -1076))])


def cascade(m, plans):
    """Davioud and Alphand, 1856: water from the lakes falls over a rock of blocks from Fontainebleau and of cement, 14 m high. Its shape comes from the laser scan. The front stands in the lake,
    before the bank that the ground has there."""
    import ground as G
    x0, y0, _, base, _ = PLACES["cascade"]
    pond = min(G.lakes(), key=lambda l: l[0].distance(Point(x0 - 20, y0)))[0]
    bay = pond.boundary.intersection(box(x0 - 19, y0 - 14.5, x0 + 2, y0 + 7.5)).buffer(3.4, cap_style="flat") & pond
    crag = (CRAG - pond) | bay | (bay.buffer(2.5) & CRAG)
    here = shapely.affinity.translate(crag.buffer(.01), -x0, -y0)
    a, b, c, d = (int(v) for v in crag.buffer(5).bounds)
    g = sources.heights("MNT", (a, b, c, d))
    g = ndimage.maximum_filter(g, footprint=np.hypot(*np.mgrid[-4:5, -4:5]) < 4.3)
    r = np.random.default_rng(1856)
    step = 1.0
    x, y = np.meshgrid(np.arange(a + .5, c - .5, step), np.arange(b + .5, d - .5, step))
    h = g[np.clip(((d - y) * 2).astype(int), 0, g.shape[0] - 1), np.clip(((x - a) * 2).astype(int), 0, g.shape[1] - 1)] - base
    at = shapely.points(x, y)
    inside = shapely.contains_xy(crag, x, y)
    deep = np.where(inside, shapely.distance(at, crag.boundary), 0)
    h = h + np.minimum(deep, 2.0) * .7
    # Its front rises from the water in blocks with ledges between them.
    shore = crag.boundary.intersection(pond.buffer(-.5))
    front = shapely.distance(at, shore) + 1.1 * ndimage.gaussian_filter(r.uniform(-1, 1, x.shape), 1.1) * 3
    h = np.minimum(h, np.interp(front, [0, .8, 1.6, 2.4, 3.3, 4.4, 5.4, 6.5, 9], [-.5, 3.2, 4.2, 7.6, 8.4, 11.6, 12.2, 14, 30]))
    much = np.clip(deep / 2.5, 0, 1)
    h = np.where(inside, h + r.uniform(-.7, .7, x.shape) * much, -1.0)
    P = np.stack([x - x0 + r.uniform(-.35, .35, x.shape) * much, y - y0 + r.uniform(-.35, .35, x.shape) * much, h], axis=2)
    p, q, s, t = P[:-1, :-1], P[:-1, 1:], P[1:, 1:], P[1:, :-1]
    k = np.concatenate([np.stack([p, q, s], axis=2).reshape(-1, 3, 3), np.stack([p, s, t], axis=2).reshape(-1, 3, 3)])
    k = k[k[..., 2].max(axis=1) > -.9]
    n = np.cross(k[:, 1] - k[:, 0], k[:, 2] - k[:, 0])
    m.add(k, n / np.linalg.norm(n, axis=1)[:, None], ROCK)
    # The water: a broad fall in the middle and thin ones beside it. It leaves the rock at its upper edge, hangs before it, and only touches what stands out further.
    edge = P[..., :2].reshape(-1, 2)
    tree, top_ = shapely.STRtree(shapely.points(edge)), P[..., 2].ravel()
    for z, wide in ((-1071.0, 6.0), (-1065.8, .9), (-1078.6, 1.5)):
        v = 6861800 - z - y0 - wide / 2
        end = v + wide
        while v < end - .05:
            w = min(v + r.uniform(.25, .7), end)
            mid = (v + w) / 2
            i = tree.query(box(-40, mid - 1.1, 12, mid + 1.1), predicate="contains")
            u, up = edge[i, 0], top_[i]
            crest = min(u[up > up.max() - 2.5].min(), u[up > 10.5].min(initial=99)) + .9
            i = u < crest + 1.2
            lip = np.sort(up[(u > crest - .8) & (u < crest + 1.2)])[-3:].mean()
            levels = np.append(np.arange(lip, .3, -.8), .02)
            out = np.array([min(u[i][up[i] > l - .5].min(initial=crest), crest) for l in levels]) - .35 - .12 * np.sqrt(np.arange(len(levels)))
            out = np.minimum.accumulate(out) + r.uniform(-.1, .1)
            points = [(crest + 1.6, lip - .5), *zip(out, levels)]
            for (u0, h0), (u1, h1) in zip(points[:-1], points[1:]):
                loft(m, [np.array([u0, v, h0]), np.array([u0, w, h0])], [np.array([u1, v, h1]), np.array([u1, w, h1])], PAINT, (-.8, 0, .6))
            v = w + (r.uniform(.03, .12) if r.random() < .5 else 0)
        foot = float(out[-1])
        ring = [(foot + .5 - (1.5 if wide > 3 else .8) * math.sin(t) * r.uniform(.8, 1.2), end - wide / 2 - (wide / 2 + .5) * math.cos(t)) for t in np.linspace(0, math.pi, 9)]
        TW.floor(m, Polygon(ring), -.36, -.35, PAINT)
    return here


# --- Where they stand -----------------------------------------------------------------------------------------------------------------------------

_ids = lambda *numbers: tuple("%016d" % k for k in numbers)


def _apart(place, other):
    """Where another place with the same direction lies in the axes of the first."""
    a, d = math.radians(place[2]), np.array(other) - place[:2]
    return float(d @ [math.cos(a), math.sin(a)]), float(d @ [-math.sin(a), math.cos(a)])


_at = lambda x, z: (652000.0 + x, 6861800.0 - z)
# Place (Lambert 93), direction of u in degrees, height of the ground, numbers of the buildings in the register.
PLACES = {
    "princes": (*_at(-6820.0, 1389.0), 57.0, 38.2, _ids(169136)),
    "central": (*_at(-7092.8, 743.1), 68.5, 36.6, _ids(2496154087)),
    "arena": (*_at(-7006.0, 795.0), 68.5, 37.4, ()),
    "longchamp": (*_at(-8353.0, -787.0), 69.1, 33.6, _ids(2011657910, 356853849, 2011657909)),
    "auteuil_stands": (*_at(-6660.0, 150.0), 63.7, 58.0, _ids(245155997, 245155996, 245155999, 245155998, 245155825, 164689, 228017984, 228017979, 228017978)),
    "vincennes_stand": (*_at(7730.0, 3760.0), 28.05, 64.8, _ids(175076)),
    "serres": (*_at(-6881.0, 841.4), -3.0, 38.6, _ids(245157044, 245155531, 245155532, 245157049, 245157039)),
    "jean_bouin": (*_at(-6851.0, 1145.0), 16.5, 37.9, ()),
    "bagatelle": (*_at(-7215.1, -1986.8), -23.0, 34.3, _ids(245160943)),
    "moulin": (*_at(-8105.0, -1111.4), 0.0, 34.2, _ids(245159892)),
    "cascade": (*_at(-7665.0, -1072.0), 0.0, 31.4, ())}
TWO = _apart(PLACES["auteuil_stands"], _at(-6702.0, 246.0))
MAKE = {"auteuil_stands": auteuil}


def build(name, homes, survey, part=0):
    return PA.placed(PLACES[name], MAKE.get(name) or globals()[name], homes, survey, part)
