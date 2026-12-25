"""The other landmarks of the area, for bake.py: churches, the towers on the island, Tour Saint-Jacques.

Each is drawn from its known shape, on the ground plan and with the heights of the survey, with the toolkit of
notre_dame.py. Local coordinates (m): u along the axis (for churches from the choir to the front), v to its left, w up.
"""
import numpy as np
import shapely
from shapely.geometry import LineString, Point, Polygon, box
from shapely.geometry.polygon import orient

from notre_dame import DARK, GLASS, IRON, LEAD, STONE, UP, WOOD, Frame, Model, disc, gable, pointed, rose, wall, window

SLATE, TILE, GOLD, BLUE = range(6, 10)


# --- Tools ----------------------------------------------------------------------------------------

def rotate_plan(points, turn):
    """Keep the repeated point of each ring bit-identical, even in a short last row of a SIMD batch."""
    return np.einsum("ij,kj->ik", points, turn)


def between(a, b):
    """A board on a wall that runs from a to b, seen from its right side; x runs from -length/2 to length/2."""
    a, b = np.array(a, float), np.array(b, float)
    d = (b - a) / np.hypot(*(b - a))
    return Frame(((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, 0), (d[1], -d[0], 0)), float(np.hypot(*(b - a)))


def plane(m, pts, finish):
    """A flat piece of roof: 3 or 4 corners, seen from above."""
    p = np.array(pts, float)
    n = np.cross(p[1] - p[0], p[2] - p[0]) if len(p) == 3 or np.linalg.norm(p[1] - p[0]) > .01 else np.cross(p[2] - p[0], p[3] - p[0])
    l = np.linalg.norm(n)
    if l < 1e-6:
        return
    n = n / l * (1 if n[2] >= 0 else -1)
    m.add([p[[0, 1, 2]]] if len(p) == 3 else [p[[0, 1, 2]], p[[0, 2, 3]]], np.tile(n, (len(p) - 2, 1)), finish)


def tent(m, a, b, half, eave, ridge, finish=SLATE, hip=0.0):
    """A roof with two slopes over the line a-b; hip: how far the ridge ends before b."""
    a, b = np.array(a, float), np.array(b, float)
    d = (b - a) / np.hypot(*(b - a))
    s = np.array([-d[1], d[0]]) * half
    e = b - d * hip
    for k in (1, -1):
        plane(m, [(*(a + s * k), eave), (*(b + s * k), eave), (*e, ridge), (*a, ridge)], finish)
    if hip:
        plane(m, [(*(b + s), eave), (*(b - s), eave), (*e, ridge)], finish)


def round_top(w, high, x=0.0, y=0.0, n=5):
    """A door or window with a half circle on top."""
    r = w / 2
    a = np.linspace(0, np.pi, 2 * n + 1)
    return Polygon([(x - r, y), (x + r, y), *((x + r * np.cos(t), y + high - r + r * np.sin(t)) for t in a)]).buffer(0)


def opening(m, F, z, shape, deep=.45, frame=.22, finish=GLASS, out=.12):
    """Glass or a dark hole behind a wall, and a flat frame around it."""
    m.relief(F, shape, z - deep, z - deep + .02, finish, sides=False)
    if frame:
        m.relief(F, shape.buffer(frame, join_style="mitre").difference(shape), z, z + out)
    return shape


def side(m, a, b, top, pitch=5.0, low=-1.5, win=None, sill=3.0, butt=None, ends=(True, False), ledges=(), rail=None, count=2, arched=False, more=None, finish=STONE):
    """A wall from a to b with a window in each bay.
    win: width, height of the straight part, height; butt: width, depth, height, height of the pinnacle on it (or 0);
    ledges: (height, thickness, how far out); more(F, x, width): what else to draw in a bay; returns holes for it."""
    F, l = between(a, b)
    if l < .3:
        return
    n = max(int(round(l / pitch)), 1)
    s = l / n
    holes = []
    for i in range(n):
        x = -l / 2 + (i + .5) * s
        if win:
            w = min(win[0], s - (butt[0] if butt else 0) - .5)
            if w > .6:
                holes.append(opening(m, F, 0, round_top(w, win[2], x, sill)) if arched else window(m, F, 0, w, win[1], win[2], x, sill, count if w > 1.6 else 1, .45, .22))
        if more:
            holes += more(F, x, s) or []
    wall(m, F, 0, box(-l / 2 - .02, low, l / 2 + .02, top), holes, .5, finish)
    for y, thick, out in ledges:
        m.ledge(F, -l / 2 - out * .4, l / 2 + out * .4, y, thick, 0, out)
    if rail:
        m.rail(F, -l / 2, l / 2, rail, 1.0, .35)
    if butt:
        w, deep, high, tip = butt
        for i in range(0 if ends[0] else 1, n + 1 if ends[1] else n):
            x = -l / 2 + i * s
            m.block(F, x - w / 2, x + w / 2, low, high * .55, -.3, deep)
            m.strip(F, x - w / 2, x + w / 2, [(deep, high * .55), (deep * .72, high * .55 + deep * .5)])
            m.block(F, x - w / 2, x + w / 2, high * .55, high, -.3, deep * .72)
            if tip:
                m.pinnacle(F.at([x, high - .3], deep * .72 - w * .55), w * .95, tip)
            else:
                m.strip(F, x - w / 2, x + w / 2, [(deep * .72, high), (-.1, high + deep * .9)])


def ring_of(shape, coarse=.7):
    """Corners of a ground plan, counterclockwise."""
    g = orient(shape.simplify(coarse), 1.0)
    return np.array(g.exterior.coords)


def lean(m, ring, inner, low, high, finish, skip=None):
    """A roof from the walls of a ground plan up to the shape within it."""
    line = inner.exterior
    for a, b in zip(ring[:-1], ring[1:]):
        n = max(int(np.hypot(*(b - a)) / 3.0), 1)
        q = a + (b - a) * (np.arange(n + 1) / n)[:, None]
        t = np.array([line.interpolate(line.project(Point(p))).coords[0] for p in q])
        for i in range(n):
            if skip and skip((q[i] + q[i + 1]) / 2):
                continue
            plane(m, [(*q[i], low), (*q[i + 1], low), (*t[i + 1], high), (*t[i], high)], finish)


def curve(cx, cy, r, a0, a1, n):
    """n + 1 points on a circle, from the angle a0 to a1 (degrees, counterclockwise)."""
    a = np.radians(np.linspace(a0, a1, n + 1))
    return [(cx + r * np.cos(t), cy + r * np.sin(t)) for t in a]


def fan(m, pts, eave, at, ridge, finish=SLATE):
    for a, b in zip(pts[:-1], pts[1:]):
        plane(m, [(*a, eave), (*b, eave), (*at, ridge)], finish)


def spirelet(m, at, r, low, wall_top, tip, sides=8, finish=SLATE, stone=STONE, turn=.39, slits=True):
    """A turret with a pointed roof."""
    at = np.array([*at, 0.0])
    m.lathe(at, [(r, low), (r, wall_top - .5), (r * 1.18, wall_top - .15), (r * 1.18, wall_top)], sides, stone, sides < 9, turn)
    m.lathe(at, [(r * 1.22, wall_top), (r * 1.22, wall_top + .12), (.05, tip)], sides, finish, sides < 9, turn)
    m.lathe(at, [(.09, tip - .3), (.16, tip), (.03, tip + .3), (.02, tip + 1.6)], 5, LEAD)
    if slits:
        for a in np.arange(4) * np.pi / 2 + .5:
            n = np.array([np.cos(a), np.sin(a), 0])
            F = Frame(at + n * r * .93, n)
            for y in np.arange(low + 5, wall_top - 2.5, 6.0):
                m.relief(F, pointed(.32, 1.1, 1.4, 0, y, 2), .02, r * .09, DARK)


def column(m, at, r, high, finish=STONE):
    """A classical column with its foot and its carved head."""
    m.lathe(at, [(r * 1.45, 0), (r * 1.45, r * .5), (r * 1.2, r * .7), (r, r * 1.0), (r, high * .35), (r * .86, high - r * 2.3), (r * .95, high - r * 2.2), (r * 1.3, high - r * .5), (r * 1.4, high - r * .4), (r * 1.4, high)], 12, finish)
    m.buds(np.array(at, float) + UP * (high - r * 1.3) + np.array([[1, 0, 0], [-1, 0, 0], [0, 1, 0], [0, -1, 0]]) * r * 1.05, (r * .4, r * .4, r * .7), finish)


def pediment(m, F, x, y, half, high, z, thick=.8):
    t = Polygon([(x - half, y), (x + half, y), (x, y + high)])
    m.relief(F, t, z - thick, z)
    line = t.difference(t.buffer(-.55, join_style="mitre"))
    m.relief(F, line, z, z + .35)
    m.buds(F.at([x, y + high * .36], z + .1), (half * .16, half * .16, high * .2))
    for k in (-1, 1):
        m.buds(F.at([x + k * half * .36, y + high * .24], z + .1), (half * .15, half * .15, high * .1))
        a, b = np.array([x + k * half, y]), np.array([x, y + high])
        p = F.at(np.array([a, a, b, b]), np.array([z + .5, z - thick - .3, z - thick - .3, z + .5]))
        plane(m, p + UP * .1, LEAD)


# --- Sainte-Chapelle --------------------------------------------------------------------------------

def sainte_chapelle(m, plans):
    v0, h, u0, u1 = 1.2, 6.5, -11.0, 12.6
    apse = curve(u0, v0, h / np.cos(np.pi / 14), 90, 270, 7)

    def low_window(F, x, s):
        w = min(s - 1.7, 3.0)
        return [window(m, F, 0, w, 1.7, 3.9, x, 2.6, 2 if w > 2 else 1, .5, .25)]

    def crown(F, x, s):
        gable(m, F, x, 25.3, min(s * .5 - .45, 2.4), 6.4 if s > 4 else 5.0, .4, .3, .5, .55)
    for a, b, bays in [((u0, v0 - h), (u1, v0 - h), 4), ((u1, v0 + h), (u0, v0 + h), 4)] + [(p, q, 1) for p, q in zip(apse[:-1], apse[1:])]:
        l = np.hypot(b[0] - a[0], b[1] - a[1])
        big = bays > 1
        side(m, a, b, 29.6, l / bays, win=(4.2 if big else 2.3, 11.3, 15.2), sill=11.2, count=3 if big else 1, butt=(1.05, 1.9, 28.6, 8.2),
            ledges=((8.7, .5, .3), (29.2, .6, .4)), rail=29.8, more=lambda F, x, s: low_window(F, x, s) + (crown(F, x, s) or []))
    tent(m, (u0, v0), (u1 + .5, v0), h + .1, 29.9, 38.6)
    fan(m, apse, 29.9, (u0, v0), 38.6)
    C = Frame((0, v0, 0), (0, -1, 0))
    m.relief(C, box(u0, 38.5, u1, 39.3).difference(shapely.union_all([pointed(.4, .3, .55, q, 38.7, 2) for q in np.arange(u0 + .4, u1 - .2, .62)])), -.05, .05, LEAD, back=True)
    # The front: a porch on two floors, the rose above it, a gable between two turrets.
    F = Frame((u1, v0, 0), (1, 0, 0))
    eye = disc(0, 23.0, 4.6, 10)
    wall(m, F, 0, box(-h, -1.5, h, 30.0), [eye], .8)
    m.relief(F, eye.difference(rose(0, 23.0, 4.55)), -.6, -.35)
    m.relief(F, eye, -.62, -.6, GLASS, sides=False)
    m.relief(F, disc(0, 23, 5.0, 10).difference(eye), 0, .3)
    m.ledge(F, -h, h, 29.6, .6, 0, .5)
    m.rail(F, -h, h, 30.2, 1.1, .45)
    gable(m, F, 0, 30.0, 6.0, 9.6, -.3, .5, 1.2)
    m.relief(F, disc(0, 33.17, 1.2), -.75, -.7, GLASS, sides=False)
    for s in (-1, 1):
        spirelet(m, (u1 + .3, v0 + s * (h + .3)), 1.45, -1.5, 34.5, 47.0, finish=STONE)
    P = Frame((u1 + 5.8, v0, 0), (1, 0, 0))
    for y0, high, doors in ((0, 7.6, True), (8.4, 8.2, False)):
        arches = [pointed(4.2, high * .52, high * .9, 0, y0 + (0 if doors else 1.2), 7)] + [pointed(2.1, high * .5, high * .72, s * 4.4, y0 + (0 if doors else 1.2), 5) for s in (-1, 1)]
        wall(m, P, 0, box(-h, y0 - 1.5 if doors else y0, h, y0 + 8.4), arches, 1.1)
        for a in arches:
            m.relief(P, a.buffer(.25).difference(a).intersection(box(-9, y0 + 2, 9, 30)), 0, .2)
        door = pointed(3.8, high * .5, high * .86, 0, y0, 6)
        m.relief(F, door, .02, .1, DARK if doors else GLASS, sides=False)
        m.ledge(P, -h, h, y0 + 7.8, .6, 0, .4)
    for s in (-1, 1):
        Q = Frame((u1 + 2.9, v0 + s * h, 0), (0, s, 0))
        arches = [pointed(3.0, 4.0, 6.0, 0, y, 5) for y in (0, 9.2)]
        wall(m, Q, 0, box(-2.9, -1.5, 2.9, 16.8), arches, .9)
        m.block(P, s * h - .8, s * h + .8, -1.5, 16.0, -1, 1.0)
        m.pinnacle(P.at([s * h, 15.8], .1), 1.2, 6.5)
    plane(m, [(u1, v0 - h, 16.8), (u1 + 5.8, v0 - h, 16.8), (u1 + 5.8, v0 + h, 16.8), (u1, v0 + h, 16.8)], LEAD)
    plane(m, [(u1, v0 - h, 8.1), (u1 + 5.8, v0 - h, 8.1), (u1 + 5.8, v0 + h, 8.1), (u1, v0 + h, 8.1)], STONE)
    m.rail(P, -h, h, 16.9, 1.1, .2)
    # The spire.
    c = np.array([-3.2, v0, 0.0])
    t = np.pi / 8
    m.lathe(c, [(2.6, 36.0), (2.5, 40.0), (2.8, 40.2), (2.8, 40.6)], 8, LEAD, True, t)
    for low, r, high in ((40.6, 2.1, 5.4), (47.4, 1.75, 4.6)):
        m.lathe(c, [(r * .5, low), (r * .5, low + high)], 8, DARK, True, t)
        m.lathe(c, [(r + .1, low + high), (r + .35, low + high + .2), (r + .35, low + high + .5), (r * .7, low + high + 1.0)], 8, LEAD, True, t)
        for i in range(8):
            a = t + i * np.pi / 4
            d = np.array([np.cos(a), np.sin(a), 0])
            m.lathe(c + d * r, [(.2, low), (.12, low + .3), (.12, low + high - .5), (.24, low + high)], 5, LEAD)
            m.pinnacle(c + d * (r + .2) + UP * (low + high + .3), .32, 2.6, LEAD, .3)
            n = np.array([np.cos(a + t), np.sin(a + t), 0])
            G = Frame(c + n * r * np.cos(t), n)
            gable(m, G, 0, low + high - .3, r * .38, 1.9, .3, .1, .15, .4)
    m.lathe(c, [(1.45, 52.8), (1.3, 54.5), (.12, 73.0), (.24, 73.2), (.24, 73.5), (.05, 73.8), (.04, 75.6)], 8, LEAD, True, t)
    for i in range(8):
        a = t + i * np.pi / 4
        d = np.array([np.cos(a), np.sin(a), 0])
        m.buds_along(c + d * 1.32 + UP * 54.6, c + d * .15 + UP * 72.6, .8, (.13, .13, .17), LEAD)


# --- Saint-Séverin ----------------------------------------------------------------------------------

def severin(m, plans):
    v0, h, u0, u1 = 1.9, 6.2, -9.0, 24.6
    nave = Polygon([(u1, v0 - h), (u1, v0 + h), *curve(u0, v0, h, 90, 270, 5)])
    outer = ring_of(shapely.union_all(plans).buffer(.05), 1.0)
    straight = lambda a, b: abs(b[1] - a[1]) < .2 * abs(b[0] - a[0]) and np.hypot(*(b - a)) > 9
    bays = []
    for a, b in zip(outer[:-1], outer[1:]):
        if min(a[0], b[0]) > u1 - 1.5:
            continue                                                   # the front
        row = straight(a, b)
        n = max(int(round(np.hypot(*(b - a)) / 4.9)), 1)

        def crown(F, x, s, row=row):
            if row:
                m.relief(F, Polygon([(x - s / 2, 10.5), (x + s / 2, 10.5), (x, 15.0)]), -.5, 0)
                e = F.at([[x - s / 2, 10.5], [x, 15.1], [x + s / 2, 10.5]], np.zeros(3))
                back = np.array([[*q[:2], q[2]] for q in e])
                back[:, 1] = v0 + np.sign(e[1][1] - v0) * h
                plane(m, [e[0], e[1], back[1], back[0]], SLATE)
                plane(m, [e[1], e[2], back[2], back[1]], SLATE)
                bays.append(e[0])
        side(m, a, b, 10.6, 4.9, win=(3.0, 3.6, 6.0), sill=2.8, butt=(.75, 1.2, 10.4, 3.6), ledges=((1.6, .3, .2), (10.2, .4, .3)), more=crown)
    lean(m, outer, nave, 10.5, 13.2, SLATE, lambda p: p[0] > u1 - 1)
    # High walls, with an arch leaning on them at each pier.
    apse = curve(u0, v0, h, 90, 270, 5)
    for a, b in [((u0, v0 - h), (u1, v0 - h)), ((u1, v0 + h), (u0, v0 + h)), *zip(apse[:-1], apse[1:])]:
        side(m, a, b, 21.6, 4.9, low=10, win=(2.7, 3.6, 6.2), sill=14.6, butt=(.7, .5, 20.5, 0), ledges=((21.2, .5, .35),), rail=21.8)
    for e in bays:
        s = np.sign(e[1] - v0)
        G = Frame((e[0], v0, 0), (0, s, 0)).cut(0)
        x0, x1 = h, abs(e[1] - v0) * .62
        t = np.linspace(0, np.pi / 2, 7)
        under = np.column_stack([x0 + (x1 - x0) * np.sin(t), 13.5 + 5.0 * np.cos(t)])
        m.relief(G, Polygon([(x0, 20.2), *map(tuple, under), (x1 + .9, 12.5), (x1 + .9, 15.6)]).buffer(0), -.25, .25, back=True)
        m.pinnacle(G.at([x1 + .5, 13.5], 0), .8, 5.0)
    tent(m, (u0, v0), (u1 + .2, v0), h + .2, 21.8, 28.0, TILE)
    fan(m, curve(u0, v0, h + .2, 90, 270, 5), 21.8, (u0, v0), 28.0, TILE)
    spirelet(m, (-6.5, v0), .8, 26.5, 30.0, 36.0, finish=SLATE, stone=LEAD, slits=False)
    # The front.
    F = Frame((u1 + .6, v0, 0), (1, 0, 0))
    door, big = pointed(3.4, 3.4, 5.6, 0, 0, 7), pointed(7.4, 5.6, 10.6, 0, 10.8, 8)
    wall(m, F, 0, box(-h, -1.5, h, 23.0), [door, big], .8)
    for i in range(3):
        a, b = pointed(3.4 + i * .8, 3.4, 5.6 + i * .7, 0, 0, 7), pointed(4.2 + i * .8, 3.4, 6.3 + i * .7, 0, 0, 7)
        m.relief(F, b.difference(a), 0, .25 + i * .22)
    m.relief(F, door, -.8, -.75, WOOD, sides=False)
    m.relief(F, big, -.62, -.6, GLASS, sides=False)
    m.relief(F, big.difference(shapely.union_all([rose(0, 17.4, 3.3, 8), *[pointed(1.15, 2.4, 3.1, (i - 2) * 1.32, 11.0, 3) for i in range(5)]])), -.6, -.35)
    m.relief(F, big.buffer(.35).difference(big), 0, .25)
    gable(m, F, 0, 6.6, 2.9, 4.4, .75, .35, .5, .5)
    for y in (9.9, 22.4):
        m.ledge(F, -h, h, y, .5, 0, .45)
    m.rail(F, -h, h, 23.0, 1.0, .4)
    gable(m, F, 0, 23.0, 5.8, 6.6, -.6, .4, .9)
    for s in (-1, 1):
        m.block(F, s * h - .7, s * h + .7, -1.5, 21.0, -1, 1.1)
        m.pinnacle(F.at([s * h, 20.8], .3), 1.2, 7.5)
    N = Frame((u1, (v0 + h + 18.2) / 2, 0), (1, 0, 0))
    w = (18.2 - v0 - h) / 2
    holes = [window(m, N, 0, 3.0, 3.4, 5.8, x, 3.2, 2) for x in (-w / 2, w / 2)]
    wall(m, N, 0, box(-w, -1.5, w, 11.5), holes, .5)
    m.ledge(N, -w, w, 11.0, .5, 0, .35)
    for x in (-w / 2, w / 2):
        m.relief(N, Polygon([(x - w / 2, 11.4), (x + w / 2, 11.4), (x, 15.0)]), -.5, 0)
    # The bell tower at the south corner, with its slate spire.
    cu, cv, r = 21.6, -9.0, 3.7
    for n in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        T = Frame((cu + n[0] * r, cv + n[1] * r, 0), (*n, 0))
        holes = [pointed(1.5, 6.6, 8.0, x, 21.2, 5) for x in (-1.25, 1.25)]
        for q in holes:
            m.relief(T, q, -.8, -.75, DARK, sides=False)
            m.relief(T, q.buffer(.2).difference(q), 0, .18)
        door_ = [pointed(2.2, 2.6, 4.2, 0, 0, 5)] if n[0] > 0 else []
        for q in door_:
            m.relief(T, q, -.5, -.45, WOOD, sides=False)
        wall(m, T, 0, box(-r, -1.5, r, 31.0), holes + door_, .6)
        for y in (9.5, 19.8, 30.5):
            m.ledge(T, -r, r, y, .5, 0, .4)
        for e in (-1, 1):
            m.block(T, e * r - .6, e * r + .6, -1.5, 29.5, -.2, .7)
        m.rail(T, -r, r, 31.1, 1.1, .35)
        gable(m, T, 0, 31.5, 1.3, 3.0, -.5, .5)
    m.lathe((cu, cv, 31.0), [(5.0, 0), (4.6, 1.0), (1.7, 9.5), (1.8, 9.7), (1.8, 9.9)], 4, SLATE, True, np.pi / 4)
    m.lathe((cu, cv, 40.8), [(1.2, 0), (1.2, 2.6), (1.7, 2.8), (.1, 9.2), (.03, 11)], 8, LEAD, True, .39)
    for e in (-1, 1):
        for g in (-1, 1):
            m.pinnacle((cu + e * r, cv + g * r, 30.8), .9, 4.6)


# --- Saint-Julien-le-Pauvre ---------------------------------------------------------------------------

def julien(m, plans):
    v0, h = 1.5, 4.4
    outer = ring_of(shapely.union_all(plans), .5)
    nave = box(-11.0, v0 - h, 8.8, v0 + h).union(Point(-11.0, v0).buffer(h, quad_segs=3))
    for a, b in zip(outer[:-1], outer[1:]):
        side(m, a, b, 6.2, 4.6, win=(1.0, 1.6, 2.1), sill=2.6, butt=(.9, .8, 5.4, 0), ledges=((5.8, .4, .25),), arched=True)
    lean(m, outer, nave, 6.3, 8.6, TILE, lambda p: p[0] > 8 and p[1] > -3)
    apse = curve(-11.0, v0, h, 90, 270, 6)
    for a, b in [((-11.0, v0 - h), (8.8, v0 - h)), ((8.8, v0 + h), (-11.0, v0 + h)), *zip(apse[:-1], apse[1:])]:
        side(m, a, b, 10.4, 4.6, low=2, win=(.9, .8, 1.5), sill=8.3, ledges=((10.0, .4, .3),), arched=True)
    tent(m, (-11.0, v0), (9.0, v0), h + .4, 10.5, 14.2, TILE)
    fan(m, curve(-11.0, v0, h + .4, 90, 270, 6), 10.5, (-11.0, v0), 13.4, TILE)
    F = Frame((9.1, v0, 0), (1, 0, 0))
    door = round_top(1.9, 3.4)
    m.relief(F, door, -.4, -.35, WOOD, sides=False)
    holes = [door, opening(m, F, 0, round_top(1.3, 3.0, 0, 6.2))]
    wall(m, F, 0, box(-h, -1.5, h, 9.2), holes, .5)
    m.ledge(F, -h, h, 8.8, .4, 0, .4)
    for s in (-1, 1):
        m.block(F, s * 2.0 - .3, s * 2.0 + .3, -1.5, 8.8, 0, .3)
        m.block(F, s * h - .5, s * h + .5, -1.5, 8.8, 0, .3)
    pediment(m, F, 0, 9.2, h + .4, 3.9, .2, .6)


# --- The chapel of the Sorbonne -------------------------------------------------------------------------

def sorbonne(m, plans):
    v0, h = 2.0, 6.4
    outer = ring_of(shapely.union_all(plans).buffer(.3).buffer(-.3), 1.0)
    nave = box(-22.0, v0 - h, 24.0, v0 + h).union(Point(-22.0, v0).buffer(h, quad_segs=3)).union(box(-6.6, v0 - 12.0, 6.6, v0 + 12.0))
    for a, b in zip(outer[:-1], outer[1:]):
        if min(a[0], b[0]) < 22:
            side(m, a, b, 11.0, 5.4, win=(1.9, 0, 4.4), sill=4.0, butt=(.9, .35, 9.6, 0), ledges=((1.4, .3, .2), (10.2, .7, .55)), arched=True)
    lean(m, outer, nave, 11.0, 12.8, LEAD, lambda p: p[0] > 23)
    apse = curve(-22.0, v0, h, 90, 270, 6)
    for a, b in [((-22, v0 - h), (24, v0 - h)), ((24, v0 + h), (-22, v0 + h)), *zip(apse[:-1], apse[1:])]:
        side(m, a, b, 20.4, 5.4, low=9, win=(2.2, 0, 4.0), sill=14.4, butt=(.8, .3, 19.0, 0), ledges=((19.7, .8, .6),), arched=True)
    tent(m, (-22, v0), (24.2, v0), h + .4, 20.5, 25.2)
    fan(m, curve(-22, v0, h + .4, 90, 270, 6), 20.5, (-22, v0), 25.2)
    # The arms: to the north a porch of columns on the court of honour.
    for s, far in ((1, 14.0), (-1, -13.5)):
        F = Frame((0, v0 + s * 12.0, 0), (0, s, 0))
        holes = [opening(m, F, 0, round_top(2.6, 5.0, 0, 13.2))]
        door = round_top(2.8, 5.6)
        m.relief(F, door, -.5, -.45, WOOD, sides=False)
        wall(m, F, 0, box(-6.6, -1.5, 6.6, 20.4), holes + [door], .5)
        pediment(m, F, 0, 20.4, 7.0, 4.0, .3)
        m.ledge(F, -6.6, 6.6, 19.7, .8, 0, .6)
        for e in (-1, 1):
            side(m, (e * 6.6, v0 + s * (h if e * s > 0 else 12)), (e * 6.6, v0 + s * (12 if e * s > 0 else h)), 20.4, 6, low=9, ledges=((19.7, .8, .6),))
        tent(m, (0, v0), (0, v0 + s * 12.2), 6.9, 20.5, 24.6)
        if s > 0:
            for x in (-5.6, -3.4, 3.4, 5.6, -1.7, 1.7):
                column(m, F.at([x, 0], 2.2), .55, 9.6)
            m.block(F, -6.4, 6.4, 9.6, 11.0, -.2, 2.9)
            pediment(m, F, 0, 11.0, 6.6, 2.9, 2.9, 3.0)
    # The dome.
    c = np.array([0, v0, 0.0])
    m.lathe(c, [(8.4, 19.0), (8.4, 23.0), (8.7, 23.2), (8.7, 23.6), (7.7, 23.8), (7.7, 31.0), (8.3, 31.4), (8.3, 32.0), (7.6, 32.2)], 32, STONE)
    for i in range(16):
        a = (i + .5) * np.pi / 8
        n = np.array([np.cos(a), np.sin(a), 0])
        F = Frame(c + n * 7.75, n)
        if i % 2:
            m.relief(F, round_top(1.5, 4.6, 0, 25.2), -.1, .06, GLASS)
            q = round_top(1.5, 4.6, 0, 25.2)
            m.relief(F, q.buffer(.25).difference(q), 0, .22)
        else:
            m.block(F, -.75, .75, 23.8, 31.0, -.3, .45)
            m.lathe(F.at([0, 32.0], .2), [(.4, 0), (.4, .7), (.5, .8), (.55, 1.3), (.25, 1.9), (0, 2.3)], 6)
    t = np.radians(np.linspace(0, 80, 13))
    m.lathe(c, [(7.5 * np.cos(q) ** .92, 32.2 + 9.4 * np.sin(q)) for q in t], 32, SLATE)
    for i in range(16):
        a = i * np.pi / 8
        n = np.array([np.cos(a), np.sin(a), 0])
        ang = np.radians(np.linspace(0, 78, 9))
        q = [c + n * (7.55 * np.cos(k) ** .92 + .06) + UP * (32.2 + 9.45 * np.sin(k)) for k in ang]
        w = np.array([-n[1], n[0], 0]) * .16
        m.quads([[p - w, p + w, r + w * .7, r - w * .7] for p, r in zip(q[:-1], q[1:])], [(n * np.cos(k) + UP * np.sin(k)) for k in ang[:-1] + .08], LEAD)
    m.lathe(c, [(2.0, 41.2), (2.0, 41.9), (1.2, 42.0), (1.2, 45.2), (1.65, 45.4), (1.65, 45.7), (1.1, 46.3), (.3, 47.2), (.35, 47.6), (.06, 48.0), (.05, 50.5)], 10, LEAD)
    m.block(Frame(c, (0, 1, 0)), -.6, .6, 49.2, 49.35, -.05, .05, GOLD)
    for e in (-1, 1):
        for g in (-1, 1):
            at = np.array([e * 7.4, v0 + g * 7.4, 19.5])
            m.lathe(at, [(1.7, 0), (1.7, 5.4), (2.0, 5.6), (2.0, 6.0)], 8, STONE, True, .39)
            m.lathe(at, [(1.8, 6.0), (1.5, 7.3), (.6, 8.3), (.55, 9.0), (.05, 10.0)], 8, SLATE, False, .39)
            for k in range(4):
                n = np.array([np.cos(k * np.pi / 2), np.sin(k * np.pi / 2), 0])
                m.relief(Frame(at + n * 1.58, n), round_top(.8, 2.8, 0, 1.4), 0, .05, DARK)
    # The front on the square: two orders of columns, a clock, statues.
    F = Frame((24.6, v0, 0), (1, 0, 0))
    wide = 10.8
    door = round_top(3.0, 6.2)
    m.relief(F, door, -.6, -.55, WOOD, sides=False)
    niches = [round_top(1.5, 3.4, x, 3.6) for x in (-8.0, -4.2, 4.2, 8.0)]
    for x, q in zip((-8.0, -4.2, 4.2, 8.0), niches):
        m.relief(F, q, -.6, -.55, STONE, sides=False)
        m.saint(F, x, 3.7, -.25, 2.5, int(x) % 5)
    wall(m, F, 0, box(-wide, -1.5, wide, 11.0), [door, *niches], .6)
    for x in (-10.0, -6.1, -2.7, 2.7, 6.1, 10.0):
        column(m, F.at([x, 0], .75), .5, 9.4)
    m.block(F, -wide, wide, 9.4, 10.4, -.2, 1.3)
    m.ledge(F, -wide, wide, 10.4, .7, 1.2, .6)
    top = round_top(2.9, 5.4, 0, 12.6)
    side_ = [round_top(1.4, 3.2, x, 13.2) for x in (-4.3, 4.3)]
    opening(m, F, 0, top, .6)
    for x, q in zip((-4.3, 4.3), side_):
        m.relief(F, q, -.6, -.55, STONE, sides=False)
        m.saint(F, x, 13.3, -.25, 2.4, 2)
    wall(m, F, 0, box(-6.8, 11.0, 6.8, 20.4), [top, *side_], .6)
    for x in (-6.2, -2.6, 2.6, 6.2):
        m.block(F, x - .45, x + .45, 11.1, 18.8, 0, .4)
        m.buds(F.at([x, 18.5], .4), (.5, .2, .4))
    m.block(F, -6.8, 6.8, 18.9, 19.7, -.2, .5)
    m.ledge(F, -6.8, 6.8, 19.7, .8, .4, .6)
    pediment(m, F, 0, 20.5, 7.2, 4.4, .5)
    for s in (-1, 1):
        # Curls that lead from the wide floor to the narrow one.
        curl = Polygon([(s * 6.8, 11.0), (s * 10.6, 11.0), (s * 10.4, 12.2), (s * 8.6, 13.0), (s * 7.6, 15.0), (s * 7.2, 17.4), (s * 6.8, 17.6)]).buffer(0)
        m.relief(F, curl, -.8, .1, back=True)
        m.saint(F, s * 9.9, 11.3, .6, 2.8, 3 + s)


# --- Saint-Nicolas-du-Chardonnet ----------------------------------------------------------------------------

def nicolas(m, plans):
    v0, h, u0, u1 = -2.0, 5.8, -17.0, 32.4
    outer = ring_of(shapely.union_all(plans).buffer(.4).buffer(-.4), 1.0)
    nave = box(u0, v0 - h, u1, v0 + h).union(Point(u0, v0).buffer(h, quad_segs=3)).union(box(-5.8, -16.6, 6.0, 11.8))
    for a, b in zip(outer[:-1], outer[1:]):
        if min(a[0], b[0]) < u1 - 2.5:
            side(m, a, b, 9.6, 6.0, win=(2.3, 0, 4.2), sill=3.4, butt=(.9, .5, 8.4, 0), ledges=((1.3, .3, .2), (9.0, .6, .45)), arched=True)
    lean(m, outer, nave, 9.6, 12.4, SLATE, lambda p: p[0] > u1 - 1)
    apse = curve(u0, v0, h, 90, 270, 6)
    for a, b in [((u0, v0 - h), (u1, v0 - h)), ((u1, v0 + h), (u0, v0 + h)), *zip(apse[:-1], apse[1:])]:
        side(m, a, b, 21.4, 6.0, low=9, win=(2.4, 0, 4.6), sill=14.6, butt=(.9, .6, 19.8, 0), ledges=((20.8, .7, .5),), arched=True)
    tent(m, (u0, v0), (u1, v0), h + .4, 21.5, 27.2)
    fan(m, curve(u0, v0, h + .4, 90, 270, 6), 21.5, (u0, v0), 27.2)
    for s, far in ((1, 11.8), (-1, -16.6)):
        F = Frame((.1, far, 0), (0, s, 0))
        door = round_top(2.4, 4.6)
        m.relief(F, door, -.5, -.45, WOOD, sides=False)
        wall(m, F, 0, box(-5.9, -1.5, 5.9, 21.4), [door, opening(m, F, 0, round_top(3.0, 6.0, 0, 12.6))], .5)
        for x in (-5.2, -2.6, 2.6, 5.2):
            m.block(F, x - .45, x + .45, -1.5, 20.6, 0, .35)
        for y in (9.6, 20.7):
            m.ledge(F, -5.9, 5.9, y, .7, .1, .6)
        pediment(m, F, 0, 21.4, 6.3, 5.2, .3)
        for e in (-1, 1):
            p, q = (.1 + e * 5.9, v0 + s * h), (.1 + e * 5.9, far)
            side(m, p if e * s > 0 else q, q if e * s > 0 else p, 21.4, 7, low=9, win=(2.2, 0, 4.4), sill=14.6, ledges=((20.8, .7, .5),), arched=True)
        tent(m, (.1, v0), (.1, far + s * .2), 6.3, 21.5, 26.6)
    F = Frame((u1 + .2, v0, 0), (1, 0, 0))
    doors = [round_top(2.8, 5.4)] + [round_top(1.8, 3.8, x) for x in (-7.6, 7.6)]
    for q in doors:
        m.relief(F, q, -.6, -.55, WOOD, sides=False)
    wide = 10.4
    wall(m, F, 0, box(-wide, -1.5, wide, 11.4), doors, .6)
    for x in (-9.6, -5.6, -4.0, -2.3, 2.3, 4.0, 5.6, 9.6):
        column(m, F.at([x, 0], .6), .42, 9.6)
    m.block(F, -wide, wide, 9.6, 10.6, -.2, 1.1)
    m.ledge(F, -wide, wide, 10.6, .7, 1.0, .5)
    wall(m, F, 0, box(-6.2, 11.4, 6.2, 21.4), [opening(m, F, 0, round_top(3.0, 6.0, 0, 13.0), .6)], .6)
    for x in (-5.5, -2.7, 2.7, 5.5):
        m.block(F, x - .45, x + .45, 11.4, 20.6, 0, .4)
    m.ledge(F, -6.2, 6.2, 20.7, .8, .3, .6)
    pediment(m, F, 0, 21.5, 6.6, 5.0, .4)
    # The older bell tower.
    cu, cv, r = 25.0, -14.6, 2.9
    for n in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        T = Frame((cu + n[0] * r, cv + n[1] * r, 0), (*n, 0))
        q = round_top(1.7, 4.6, 0, 19.6)
        m.relief(T, q, -.7, -.65, DARK, sides=False)
        m.relief(T, q.buffer(.25).difference(q), 0, .15)
        wall(m, T, 0, box(-r, -1.5, r, 26.0), [q], .6)
        for y in (10.0, 17.8, 25.4):
            m.ledge(T, -r, r, y, .5, 0, .4)
        for e in (-1, 1):
            m.block(T, e * (r - .35) - .35, e * (r - .35) + .35, -1.5, 25.4, 0, .25)
    m.lathe((cu, cv, 26.0), [(4.4, 0), (4.2, .3), (1.2, 4.8), (1.1, 5.0), (1.1, 6.4), (1.5, 6.6), (.05, 8.6), (.03, 10.4)], 4, SLATE, True, np.pi / 4)


# --- Tour Saint-Jacques ---------------------------------------------------------------------------------------

def jacques(m, plans):
    r, top = 4.55, 52.0
    for n in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        F = Frame((n[0] * r, n[1] * r, 0), (*n, 0))
        # An open hall at the foot, closed fields, and two very tall openings for the bells.
        hall = pointed(4.6, 6.2, 9.6, 0, 2.2, 8)
        mid = [pointed(2.0, 6.4, 8.6, x, 16.6, 5) for x in (-1.55, 1.55)]
        tall = [pointed(2.0, 13.4, 15.8, x, 30.6, 6) for x in (-1.55, 1.55)]
        for q in tall:
            m.relief(F, q, -1.5, -1.45, DARK, sides=False)
            x = q.centroid.x
            for y in np.arange(31.2, 43.6, 1.05):
                m.strip(F, x - .95, x + .95, [(-1.3, y + .8), (-.55, y), (-.55, y + .12), (-1.3, y + .92)], LEAD, False)
            m.relief(F, q.difference(shapely.union_all([pointed(.75, 11.6, 12.6, x + e * .5, 30.8, 3) for e in (-1, 1)] + [disc(x, 45.0, .42, 3)])), -.5, -.3)
        for q in mid:
            x = q.centroid.x
            m.relief(F, q, -.5, -.45, STONE, sides=False)
            m.relief(F, q.difference(shapely.union_all([pointed(.78, 5.4, 6.2, x + e * .5, 16.8, 3) for e in (-1, 1)] + [disc(x, 23.8, .45, 3)])), -.44, -.2)
            m.saint(F, x, 19.0, -.1, 2.3, int(x * 3) % 5)
        m.relief(F, hall, -1.6, -1.55, DARK, sides=False)
        wall(m, F, 0, box(-r, -1.0, r, top - 1.5), [hall, *mid, *tall], .75)
        for i in range(3):
            a, b = pointed(4.6 + i * .7, 6.2, 9.6 + i * .5, 0, 2.2, 8), pointed(5.3 + i * .7, 6.2, 10.1 + i * .5, 0, 2.2, 8)
            m.relief(F, b.difference(a).intersection(box(-5, 6, 5, 20)), 0, .2 + i * .18)
        gable(m, F, 0, 9.0, 3.2, 6.4, .7, .3, .5, .45)
        for x in (-1.55, 1.55):
            gable(m, F, x, 24.0, 1.35, 4.2, .4, .25, .45, .3)
            gable(m, F, x, 45.2, 1.35, 4.4, .45, .25, .45, .3)
            for y0, y1 in ((16.6, 24.5), (30.6, 45)):
                for e in (-1, 1):
                    m.lathe(F.at([x + e * 1.12, y0], .1), [(.14, 0), (.08, .3), (.08, y1 - y0 - .4), (.15, y1 - y0)], 5)
        m.block(F, -.28, .28, 15.5, 48, 0, .5)
        for y, out in ((1.6, .4), (15.0, .5), (29.4, .55), (top - 2.0, .8)):
            m.ledge(F, -r - .6, r + .6, y, .7, 0, out)
        m.rail(F, -r - .5, r + .5, top - 1.3, 1.5, .75, .2, .8)
        m.buds_along(F.at([-r, 29.8], .5), F.at([r, 29.8], .5), .6, (.17, .17, .22))
        m.buds_along(F.at([-r, top - 1.5], .75), F.at([r, top - 1.5], .75), .6, (.18, .18, .24))
        for i in range(4):                                                            # steps up to it
            m.block(F, -r - 2.2 + i * .35, r + 2.2 - i * .35, -1.5, .35 + i * .35, 0, 2.3 - i * .35)
    # Piers at the corners, thinner at each floor, with saints under stone roofs.
    for a in np.arange(4) * np.pi / 2 + np.pi / 4:
        d = np.array([np.cos(a), np.sin(a), 0])
        c = d * (r + .25) * np.sqrt(2)
        for y0, y1, w in ((-1.5, 15.5, 1.55), (15.5, 30.0, 1.3), (30.0, top - 1.0, 1.1)):
            m.lathe(c, [(w, y0), (w, y1 - 1.2), (w * .85, y1)], 8, STONE, True, .39)
            for k in range(-1, 2):
                b = a + k * np.pi / 4
                n = np.array([np.cos(b), np.sin(b), 0])
                m.pinnacle(c + n * w * 1.02 + UP * (y0 + (y1 - y0) * .55), .42, (y1 - y0) * .42)
                if y0 > 0:
                    G = Frame(c + n * w * 1.05, n)
                    m.saint(G, 0, y0 + 2.6, .25, 2.1, k + 3)
                    m.lathe(G.at([0, y0 + 1.7], .25), [(.08, 0), (.36, .7), (.36, .9)], 6)
        if d[0] > 0 and d[1] > 0:
            # The stair turret, and the apostle on it.
            m.lathe(c, [(1.5, top - 1.5), (1.5, top + 3.6), (1.75, top + 3.8), (1.75, top + 4.2), (.6, top + 4.6)], 8, STONE, True, .39)
            m.saint(Frame(c, (1, 0, 0)), 0, top + 4.4, 0, 3.8, 0)
        else:
            m.lathe(c, [(.95, top - 1.0), (.95, top + 1.6), (1.1, top + 1.8), (.6, top + 2.2)], 8, STONE, True, .39)
            for q in ((0, 0, .9), (.35, 0, 1.7), (-.4, 0, .5)):                       # a winged beast
                m.buds(c + np.array([d[0] * q[0], d[1] * q[0], top + 2.0 + q[2]]), (.55, .55, .6))
    plane(m, [(-r, -r, top - 1.2), (r, -r, top - 1.2), (r, r, top - 1.2), (-r, r, top - 1.2)], LEAD)


# --- The towers of the Conciergerie, on the quay ------------------------------------------------------------------

def quay_tower(m, u, v, r, eave, tip, teeth=False):
    c = np.array([u, v, 0.0])
    m.lathe(c, [(r + .5, -3.0), (r + .3, 1.0), (r, 1.6), (r, eave - 1.0), (r + .45, eave - .3), (r + .45, eave)], 28, STONE)
    for y in (6.4, 12.6):
        m.lathe(c, [(r, y), (r + .18, y + .1), (r + .18, y + .35), (r, y + .5)], 28, STONE)
    for i in range(7):
        a = i * np.pi / 3.5 + .3
        n = np.array([np.cos(a), np.sin(a), 0])
        F = Frame(c + n * (r - .08), n)
        for y in (2.6, 8.2, 14.6):
            if y < eave - 3:
                q = box(-.55, y, .55, y + 2.0)
                m.relief(F, q, 0, .09, GLASS)
                m.relief(F, q.buffer(.22, join_style="mitre").difference(q), -.1, .2)
                m.block(F, -.05, .05, y, y + 2.0, 0, .13)
                m.block(F, -.55, .55, y + 1.25, y + 1.35, 0, .13)
    if teeth:
        for i in range(22):
            a = i * np.pi / 11
            n = np.array([np.cos(a), np.sin(a), 0])
            F = Frame(c + n * (r + .3), n)
            m.relief(F, box(-.5, eave, .5, eave + 1.2), -.35, .15, back=True)
            m.block(F, -.16, .16, eave - 1.3, eave - .2, -.3, .3)
    e = r + .55 if not teeth else r - .35
    m.lathe(c, [(e, eave), (e - .1, eave + .25), (e * .52, eave + (tip - eave) * .46), (.12, tip)], 28, SLATE)
    m.lathe(c, [(.35, tip - .9), (.3, tip), (.12, tip + .4), (.2, tip + .7), (.04, tip + 1.0), (.03, tip + 2.6)], 6, LEAD)
    m.block(Frame(c, (0, 1, 0)), 0, .8, tip + 1.9, tip + 2.3, -.02, .02, LEAD)
    for i in range(4):
        a = i * np.pi / 2 + np.pi / 2
        n = np.array([np.cos(a), np.sin(a), 0])
        F = Frame(c + n * (e - 1.5), n)
        m.block(F, -.55, .55, eave + .4, eave + 2.3, -1.0, .6, SLATE)
        m.relief(F, box(-.35, eave + .7, .35, eave + 2.0), .6, .63, DARK)
        gable(m, F, 0, eave + 2.3, .75, 1.3, .7, 1.4, 0, 9)


def quay_towers(m, plans):
    quay_tower(m, -27.4, 3.0, 5.2, 20.0, 33.0, True)
    quay_tower(m, 12.0, 1.8, 4.7, 21.5, 36.5)
    quay_tower(m, 25.4, -.6, 4.7, 21.5, 36.5)


def clock_tower(m, plans):
    """The tower at the corner, with the oldest public clock of the city."""
    r = 4.95
    for n in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        F = Frame((n[0] * r, n[1] * r, 0), (*n, 0))
        holes = []
        for y in (13.0, 20.0, 27.0):
            for x in (-1.5, 1.5):
                q = box(x - .5, y, x + .5, y + 2.6)
                holes.append(opening(m, F, 0, q, .45, .2))
        wall(m, F, 0, box(-r, -3, r, 34.0), holes, .5)
        for y in (6.5, 18.2, 33.4):
            m.ledge(F, -r, r, y, .5, 0, .35)
        n_ = 9
        for i in range(n_):
            x = -r + (i + .5) * 2 * r / n_
            m.block(F, x - .12, x + .12, 32.6, 34.0, 0, .5)
            if i % 2 == 0:
                m.relief(F, box(x - .5, 34.4, x + .5, 35.6), .2, .55, back=True)
        m.block(F, -r - .4, r + .4, 33.9, 34.5, -.3, .55)
        if n[0] > 0:
            # The clock: gold and blue under a small roof, a figure on each side.
            c = (0, 9.6)
            m.block(F, -2.3, 2.3, 7.2, 12.3, 0, .25, BLUE)
            m.relief(F, disc(*c, 1.62, 10).difference(disc(*c, 1.4, 10)), .25, .4, GOLD)
            m.relief(F, disc(*c, 1.4, 10), .25, .3, BLUE)
            m.buds(F.at(np.array([(c[0] + 1.12 * np.sin(k), c[1] + 1.12 * np.cos(k)) for k in np.arange(12) * np.pi / 6]), np.full(12, .32)), (.07, .07, .16), GOLD)
            for k in np.arange(16) * np.pi / 8:
                m.relief(F, LineString([c, (c[0] + .7 * np.sin(k), c[1] + .7 * np.cos(k))]).buffer(.04), .3, .34, GOLD)
            for k, l, w in ((1.1, .75, .07), (3.6, 1.15, .05)):
                m.relief(F, LineString([c, (c[0] + l * np.sin(k), c[1] + l * np.cos(k))]).buffer(w), .34, .38, GOLD)
            for s in (-1, 1):
                m.block(F, s * 2.3 - .22, s * 2.3 + .22, 7.0, 12.4, 0, .55, GOLD)
                m.saint(F, s * 1.95, 7.6, .42, 2.5, 3 + s, True)
            pediment(m, F, 0, 12.4, 2.9, 1.5, .9, .9)
            m.block(F, -2.7, 2.7, 6.7, 7.2, 0, .6, GOLD)
    plane(m, [(-r, -r, 34.2), (r, -r, 34.2), (r, r, 34.2), (-r, r, 34.2)], LEAD)
    t = np.pi / 4
    m.lathe((0, 0, 34.2), [(5.4, 0), (5.2, .3), (2.5, 6.0), (2.7, 6.2), (2.7, 6.5)], 4, SLATE, True, t)
    for e in (-1, 1):
        for g in (-1, 1):
            m.lathe((e * 1.45, g * 1.45, 40.7), [(.18, 0), (.18, 2.8)], 4, LEAD, True, t)
    m.lathe((0, 0, 43.5), [(2.6, 0), (2.6, .25), (.8, 2.6), (.06, 5.0), (.03, 6.6)], 4, SLATE, True, t)


def observatory(m, plans):
    """The tower of the Sorbonne, with the round room of its telescope."""
    for u, v, r, top in ((-3.1, 1.6, 3.4, 40.0), (4.0, 1.4, 2.6, 33.0)):
        for n in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            F = Frame((u + n[0] * r, v + n[1] * r, 0), (*n, 0))
            holes = [opening(m, F, 0, round_top(1.1, 2.6, x, y), .4, .2) for y in np.arange(4.0, top - 5, 6.0) for x in ((-1.2, 1.2) if r > 3 else (0,))]
            wall(m, F, 0, box(-r, -1.5, r, top), holes, .5)
            for y in (*np.arange(9.0, top - 4, 12.0), top - .6):
                m.ledge(F, -r, r, y, .55, 0, .4)
            m.rail(F, -r - .2, r + .2, top, 1.0, .35)
            for e in (-1, 1):
                m.block(F, e * (r - .4) - .4, e * (r - .4) + .4, -1.5, top - .6, 0, .2)
        plane(m, [(u - r, v - r, top + .1), (u + r, v - r, top + .1), (u + r, v + r, top + .1), (u - r, v + r, top + .1)], LEAD)
    m.lathe((-3.1, 1.6, 40.0), [(2.7, 0), (2.7, 2.6), (2.9, 2.7), (2.9, 3.0)] + [(2.75 * np.cos(q), 3.0 + 2.9 * np.sin(q)) for q in np.radians(np.linspace(0, 88, 8))], 20, LEAD)


def commerce(m, plans):
    """The dome of the commercial court, over its flat roofs."""
    c = np.array([0, 0, 0.0])
    m.lathe(c, [(9.4, 22.0), (9.4, 29.0), (9.8, 29.3), (9.8, 30.0), (8.6, 30.2), (8.6, 37.0), (9.3, 37.5), (9.3, 38.2), (8.4, 38.5)], 8, STONE, True, np.pi / 8)
    for i in range(8):
        a = i * np.pi / 4
        n = np.array([np.cos(a), np.sin(a), 0])
        F = Frame(c + n * 8.6 * np.cos(np.pi / 8), n)
        q = round_top(2.2, 4.8, 0, 31.2)
        m.relief(F, q, 0, .05, GLASS)
        m.relief(F, q.buffer(.3).difference(q), 0, .3)
        for e in (-2.3, 2.3):
            m.block(F, e - .4, e + .4, 30.2, 37.2, 0, .4)
        pediment(m, F, 0, 38.0, 1.9, 1.5, .8, .8)
    t = np.radians(np.linspace(0, 78, 9))
    m.lathe(c, [(8.4 * np.cos(q) ** .9, 38.5 + 7.6 * np.sin(q)) for q in t], 8, LEAD, True, np.pi / 8)
    m.lathe(c, [(2.4, 45.9), (2.4, 46.6), (1.5, 46.7), (1.5, 50.0), (2.0, 50.2), (2.0, 50.5), (1.3, 51.4), (.2, 52.6), (.05, 55.0)], 8, LEAD, True, np.pi / 8)
    for i in range(8):
        n = np.array([np.cos(i * np.pi / 4), np.sin(i * np.pi / 4), 0])
        m.relief(Frame(c + n * 1.42, n), round_top(.7, 2.6, 0, 47.0), 0, .06, DARK)


def pavilion(m, u, v, hu, hv, eave, top, chimneys=True):
    """A steep roof with a flat top and an iron crest, and a tall chimney on each side."""
    k = .52
    lo = [(-hu, -hv), (hu, -hv), (hu, hv), (-hu, hv)]
    for a, b in zip(lo, lo[1:] + lo[:1]):
        plane(m, [(u + a[0], v + a[1], eave), (u + b[0], v + b[1], eave), (u + b[0] * k, v + b[1] * k, top), (u + a[0] * k, v + a[1] * k, top)], SLATE)
        side(m, (u + a[0] * .97, v + a[1] * .97), (u + b[0] * .97, v + b[1] * .97), eave, 4.5, low=22.0, ledges=((eave - .7, .8, .6),))
        F, l = between((u + a[0] * k, v + a[1] * k), (u + b[0] * k, v + b[1] * k))
        m.relief(F, box(-l / 2, top, l / 2, top + 1.2).difference(shapely.union_all([pointed(.45, .4, .9, x, top + .12, 2) for x in np.arange(-l / 2 + .45, l / 2 - .3, .65)])), -.05, .05, LEAD, back=True)
        G, l = between((u + a[0], v + a[1]), (u + b[0], v + b[1]))
        for x in (-l * .22, l * .22):                                                     # dormers
            m.block(G, x - .9, x + .9, eave, eave + 3.0, -2.2, -.2)
            q = round_top(1.1, 2.1, x, eave + .5)
            m.relief(G, q, -.2, -.15, GLASS)
            pediment(m, G, x, eave + 3.0, 1.2, 1.3, .0, 2.0)
    plane(m, [(u + p[0] * k, v + p[1] * k, top) for p in lo], LEAD)
    if chimneys:
        for s in (-1, 1):
            F = Frame((u, v + s * (hv - .7), 0), (0, s, 0))
            m.relief(F, box(-2.2, 24, 2.2, top + 4.5), -1.0, .2, back=True)
            m.ledge(F, -2.3, 2.3, top + 4.2, .6, .1, .4)
            m.quads([F.at([[-2.4, top + 4.8], [2.4, top + 4.8], [2.4, top + 4.8], [-2.4, top + 4.8]], np.array([.5, .5, -1.2, -1.2]))], [UP], STONE)


def city_hall(m, plans):
    """The roofs of the city hall, and its bell tower with the clock."""
    tent(m, (-14.0, -36.0), (-14.0, 0.0), 6.4, 26.0, 34.0)
    tent(m, (53.5, -38.0), (53.5, 12.0), 8.6, 27.0, 37.0)
    tent(m, (-13.0, 12.0), (-13.0, 38.0), 6.0, 25.5, 31.0)
    tent(m, (-6.0, 35.5), (42.0, 36.5), 5.5, 26.0, 30.5)
    for u, v, hu, hv in ((-14.5, 45.6, 8.8, 7.0), (-14.0, 4.6, 8.4, 8.0), (-12.5, -42.8, 8.4, 7.6), (50.3, 48.4, 8.4, 7.4)):
        pavilion(m, u, v, hu, hv, 28.0, 39.0)
    # The front between the pavilions, higher in the middle: clock, statues, bell tower.
    F = Frame((-22.6, -19.3, 0), (-1, 0, 0))
    m.block(F, -5.2, 5.2, 20, 31.5, -5, .7)
    m.ledge(F, -5.4, 5.4, 26.0, .8, .7, .5)
    m.ledge(F, -5.4, 5.4, 31.0, .8, .7, .6)
    m.relief(F, disc(0, 28.8, 1.65, 10), .7, .8, STONE)
    m.relief(F, disc(0, 28.8, 1.9, 10).difference(disc(0, 28.8, 1.6, 10)), .7, 1.0, GOLD)
    for k in np.arange(12) * np.pi / 6:
        m.relief(F, LineString([(1.25 * np.sin(k), 28.8 + 1.25 * np.cos(k)), (1.5 * np.sin(k), 28.8 + 1.5 * np.cos(k))]).buffer(.06), .8, .84, DARK)
    for k, l in ((1.0, .8), (3.6, 1.25)):
        m.relief(F, LineString([(0, 28.8), (l * np.sin(k), 28.8 + l * np.cos(k))]).buffer(.06), .8, .85, DARK)
    pediment(m, F, 0, 31.8, 4.6, 2.6, .8, 1.5)
    for x in (-3.4, 3.4):
        m.saint(F, x, 26.8, 1.0, 3.6, 1 if x < 0 else 4)
        m.saint(F, x * 1.35, 31.9, .4, 3.0, 2)
    c = np.array([-15.5, -19.3, 0.0])
    t = np.pi / 4
    m.lathe(c, [(4.9, 28.0), (4.9, 37.0), (5.4, 37.3), (5.4, 38.0), (4.2, 38.2)], 4, STONE, True, t)
    for a in np.arange(4) * np.pi / 2:
        n = np.array([np.cos(a), np.sin(a), 0])
        G = Frame(c + n * 3.47, n)
        m.relief(G, round_top(2.6, 5.0, 0, 31.4), 0, .05, DARK)
        q = round_top(2.6, 5.0, 0, 31.4)
        m.relief(G, q.buffer(.35).difference(q), 0, .35)
    for a in np.arange(8) * np.pi / 4 + np.pi / 8:
        m.lathe(c + 2.7 * np.array([np.cos(a), np.sin(a), 0]), [(.34, 38.0), (.26, 38.5), (.26, 42.6), (.4, 43.0)], 6)
    m.lathe(c, [(3.3, 43.0), (3.5, 43.3), (3.5, 43.8), (2.9, 44.0), (2.3, 46.4), (1.2, 47.6), (1.1, 50.0), (1.4, 50.2), (.1, 53.0), (.04, 56.0)], 8, LEAD, True, np.pi / 8)
    for k in range(4):
        a = t + k * np.pi / 2
        m.pinnacle(c + 4.6 * np.array([np.cos(a), np.sin(a), 0]) + UP * 37.8, 1.0, 4.0)


# --- Where they stand -------------------------------------------------------------------------------------------------

#        middle in the game (x, z), direction of u (degrees from the east), level of its ground (m above the sea), whether houses make room for it
PLACES = {
    "sainte_chapelle": (-58, -105, 146.6, 32.4, True), "severin": (-10, 263, 158.0, 35.2, True), "julien": (93, 268, 149.6, 35.7, True),
    "sorbonne": (-198, 666, 160.3, 47.9, True), "nicolas": (328, 592, -117.0, 34.5, True), "jacques": (229.6, -393.4, -21.5, 37.0, True),
    "quay_towers": (-45, -228, -17.0, 32.2, True), "observatory": (-130, 642, 161.1, 46.8, True), "clock_tower": (26.5, -194.0, -25.0, 32.8, False), "commerce": (61.7, -141.9, -20.0, 33.0, False),
    "city_hall": (480, -240, -24.0, 34.0, False)}


def build(name, homes):
    """homes: (ground plan, whether it is a church or a tower) of all buildings.
    Returns triangles (Lambert 93, m above the sea), normals, finishes, the ground plan, and the numbers of the buildings it replaces."""
    x, z, angle, ground, room = PLACES[name]
    o = np.array([652000.0 + x, 6861800.0 - z])
    a = np.radians(angle)
    turn = np.array([[np.cos(a), np.sin(a)], [-np.sin(a), np.cos(a)]])
    gone, plans = [], []
    if room:
        for i, (g, special) in enumerate(homes):
            if special and g.centroid.distance(Point(o)) < 45:
                gone.append(i)
                plans.append(shapely.transform(g, lambda q: rotate_plan(q - o, turn)))
        if name == "quay_towers":
            keep = [k for k, p in enumerate(plans) if p.centroid.y > -8]
        elif name == "sorbonne":
            keep = [k for k, p in enumerate(plans) if p.area > 500]
        elif name == "observatory":
            keep = [k for k, p in enumerate(plans) if p.area < 500]
        else:
            keep = range(len(plans))
        gone, plans = [gone[k] for k in keep], [plans[k] for k in keep]
    m = Model()
    globals()[name](m, plans)
    p, n, f = (np.concatenate(q) for q in (m.p, m.n, m.f))
    ok = np.linalg.norm(np.cross(p[:, 1] - p[:, 0], p[:, 2] - p[:, 0]), axis=1) > 1e-7
    p, n, f = p[ok], n[ok], f[ok]
    t3 = np.array([[*turn[0], 0], [*turn[1], 0], [0, 0, 1]])
    shape = shapely.union_all([homes[i][0].buffer(.05) for i in gone])
    return p @ t3 + [*o, ground], n @ t3, f, shape, gone


if __name__ == "__main__":
    import os
    import pickle
    import sys
    import time
    import sources
    b = pickle.load(open(os.path.join(sources.RAW, "buildings.pickle"), "rb"))
    homes = [(h["poly"], h["special"]) for h in b["buildings"]]
    for name in sys.argv[1:] or PLACES:
        t = time.time()
        p, n, f, shape, gone = build(name, homes)
        print("%-16s %6d triangles, replaces %s, %.0f m2, top %.1f m, %.1f s" % (name, len(p), gone, shape.area, p[..., 2].max() - PLACES[name][3], time.time() - t))
