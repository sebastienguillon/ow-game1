"""The headquarters of the fire brigade at the Porte de Champerret (1 place Jules-Renard, 17th; 1932), for bake.py. The tools and the garage come from the other scripts.

A whole triangular block around a parade ground: wings of brick on two floors of stone, higher towards the corners, a front of stone on the square. The engines stand in the wing on the boulevard de l'Yser, open to
the yard, and leave through a low wing, a small court and the tall gateway in the cut corner in the west. The training tower with its open floors stands before the low wing on the other side. Measured in the street
survey, the laser scan and photos of 1932, 1938, 1955 and 2010. The tower's top is gone today: its heights come from the photo of 1932.
Local coordinates: v runs from the gateway in the west corner into the block, u to the right of it, z up from the street there.
"""
import math

import numpy as np
import shapely
from shapely.geometry import Polygon, box

import fire_stations as FS
import louvre as LV
from churches import SLATE, between, plane
from fire_stations import GATE_GREEN
from louvre import PAINT
from monuments_east import BRICK
from monuments_north_east import RUBBLE as ROCK
from notre_dame import DARK, GLASS, IRON, LEAD, STONE, UP, Frame, disc, wall
from palaces import placed
from stations_court import lettering
from stations_royal import courses, ring, round_top, segment
from stations_stone import panes, party, rect, there
from stations_yard import tunnel

CHAMPERRET = (647736.0, 6865178.9, -72.646, 34.10, ("0000000245212926", "0000000245212925"))
A, B, C, D, E, F_, G_, H = [np.array(p, float) for p in ((-5.03, 0), (5.02, 0), (45.49, 88.25), (43.0, 94.05), (29.0, 123.36), (26.0, 128.81), (-67.53, 152.38), (-73.93, 144.63))]
DEEP = 10.0


def side(p, q):
    """A street side: from s metres along it and t metres into the block to a point."""
    d = (q - p) / np.linalg.norm(q - p)
    n = np.array([-d[1], d[0]])
    return lambda s, t=0.0: p + d * s + n * t


def meet(p, q, a, b):
    d, e = q - p, b - a
    t = np.linalg.solve(np.column_stack([d, -e]), a - p)
    return p + d * t[0]


SOUTH, EAST, NORTH = side(B, C), side(F_, G_), side(H, A)          # Alexandre-Charpentier, Claude-Debussy, Yser; the block lies on their left
LONG = float(np.linalg.norm(H - A))
YSER = lambda s, t=0.0: NORTH(LONG - s, t)                           # measured from the west corner
APEX = meet(SOUTH(0, DEEP), SOUTH(9, DEEP), YSER(0, DEEP), YSER(9, DEEP))
TOP = meet(EAST(0, DEEP), EAST(9, DEEP), YSER(0, DEEP), YSER(9, DEEP))
WEST_WING = (47.0, 59.5)                                         # the low wing between the two courts
TIP, FAR = np.array([-38.43, 93.94]), np.array([-10.92, 127.67])     # the yard's side of the other low wing
TIP, FAR = meet(TIP, FAR, YSER(0, DEEP), YSER(9, DEEP)), meet(TIP, FAR, EAST(0, DEEP), EAST(9, DEEP))
ALONG = (FAR - TIP) / np.linalg.norm(FAR - TIP)
ACROSS = np.array([-ALONG[1], ALONG[0]])
WIDTH = 9.2
BACK = [meet(TIP + ACROSS * WIDTH, FAR + ACROSS * WIDTH, YSER(0, DEEP), YSER(9, DEEP)), meet(TIP + ACROSS * WIDTH, FAR + ACROSS * WIDTH, EAST(0, DEEP), EAST(9, DEEP))]
inner_u = lambda v, s: float(meet(np.array([0, v]), np.array([1, v]), *((SOUTH(0, DEEP), SOUTH(9, DEEP)) if s > 0 else (YSER(0, DEEP), YSER(9, DEEP))))[0])
YARD = Polygon([(inner_u(59.5, -1), 59.5), (inner_u(59.5, 1), 59.5), (33.41, 86.47), (31.7, 88.37), (17.26, 117.61), (16.69, 120.82), FAR, TIP])
COURT = Polygon([APEX, (inner_u(47.0, 1), 47.0), (inner_u(47.0, -1), 47.0)])
SMALL = Polygon([TOP, BACK[0], BACK[1]])
GATE, GATE_H = 3.5, 4.9                                          # the gateway on the street
BASE = 7.4                                                       # the two floors of stone
# The garage, in a frame of its own: x along the wing on the boulevard de l'Yser from the west, y from the yard into it.
START = np.array([inner_u(59.5, -1), 59.5])
RUN = (TIP - START) / np.linalg.norm(TIP - START)
LENGTH = float(np.linalg.norm(TIP - START))
TURN = math.degrees(math.atan2(RUN[1], RUN[0]))
BAYS, DW, DH = tuple(LENGTH - x for x in (29.8, 23.4, 17.0)), 4.4, 4.0
PORCH, PW, PH = LENGTH - 7.6, 7.4, 5.9
ROOM, CEILING = (LENGTH - 33.4, .5, LENGTH - 2.9, 9.3), 6.6


def aside(q):
    """From the frame of the garage to that of the station."""
    a = math.radians(TURN)
    c, s = math.cos(a), math.sin(a)
    q = np.asarray(q, float)
    out = q.copy()
    out[..., 0], out[..., 1] = START[0] + q[..., 0] * c - q[..., 1] * s, START[1] + q[..., 0] * s + q[..., 1] * c
    return out


def beside(shape):
    return shapely.transform(shape, aside)


def turned(m, build):
    """Draws something in the frame of the garage."""
    k = len(m.p)
    build(m)
    for i in range(k, len(m.p)):
        m.p[i] = aside(m.p[i])
        m.n[i] = aside(m.n[i]) - [*START, 0]


# --- Fronts -------------------------------------------------------------------------------------------------------------------

def light(m, F, x, w, y, high, trim=True, deep=.28):
    """A plain casement."""
    q = rect(x - w / 2, x + w / 2, y, y + high)
    m.relief(F, q, -deep, -deep + .005, GLASS, sides=False)
    bars = [q.difference(q.buffer(-.055, join_style="mitre")), rect(x - .035, x + .035, y, y + high), rect(x - w / 2, x + w / 2, y + high * .68, y + high * .68 + .04)]
    m.relief(F, shapely.union_all(bars), -deep + .005, -deep + .02, PAINT, sides=False)
    if trim:
        m.block(F, x - w / 2 - .22, x + w / 2 + .22, y + high, y + high + .3, -.05, .035)
        m.block(F, x - w / 2 - .1, x + w / 2 + .1, y - .12, y, -.05, .09)
    return q


def rail(m, F, x, w, y):
    """The iron balcony of the front on the square."""
    m.block(F, x - w / 2 - .2, x + w / 2 + .2, y - .2, y, 0, .52)
    for s in (-1, 1):
        m.block(F, x + s * (w / 2 - .05) - .1, x + s * (w / 2 - .05) + .1, y - .5, y - .2, 0, .38)
    for t in (.12, .82, .98):
        m.block(F, x - w / 2 - .17, x + w / 2 + .17, y + t, y + t + .03, .46, .49, IRON)
        for s in (-1, 1):
            m.block(Frame(F.at([x + s * (w / 2 + .17), 0], .24), s * F.r), -.24, .24, y + t, y + t + .03, -.02, .01, IRON)
    for a in np.linspace(x - w / 2 - .16, x + w / 2 + .16, max(int(w / .16), 4)):
        m.block(F, a - .008, a + .008, y, y + 1.0, .465, .485, IRON)


def brick_wing(m, p, q, top, floors, base=True, slots=False, pitch=2.92, low=0.0, holes=(), skip=()):
    """A wing: two floors of stone, floors of brick with pale lintels, a broad band of stone on top. low: where the wall begins, slots: tall openings between pillars below,
    holes: openings that are drawn elsewhere, skip: (from, to) without windows on the two lower floors."""
    F, l = between(p, q)
    n = max(int(round((l - .8) / pitch)), 1)
    xs = [-l / 2 + (i + .5) * l / n for i in range(n)]
    stone, brick = list(holes), []
    free = lambda x: not any(a < x < b for a, b in skip)
    if low < 1:
        for x in xs:
            if not free(x):
                continue
            if slots:
                h = rect(x - .98, x + .98, .9, 6.0)
                stone.append(h)
                m.relief(F, h, -.5, -.495, GLASS, sides=False)
                m.relief(F, shapely.union_all([h.difference(h.buffer(-.07, join_style="mitre")), rect(x - .03, x + .03, .9, 6), *[rect(x - 1, x + 1, y, y + t) for y, t in ((2.2, .05), (3.35, .5), (4.9, .05))]]), -.495, -.46, PAINT, sides=False)
                for s in (-1, 1):
                    m.block(F, *sorted((x + s * .98, x + s * 1.12)), .9, 6.0, -.02, .10)
            else:
                stone += [light(m, F, x, 1.15, 1.0, 1.85, False), light(m, F, x, 1.15, 4.35, 1.8, False)]
        wall(m, F, 0, rect(-l / 2, l / 2, -1.6, BASE - .5), [h for h in stone], .5)
        cut = shapely.union_all([h for h in stone if h.bounds[1] < .3]) if any(h.bounds[1] < .3 for h in stone) else Polygon()
        m.relief(F, rect(-l / 2, l / 2, -1.6, .75).difference(cut), -.01, .07)
        m.block(F, -l / 2, l / 2, BASE - .5, BASE - .32, -.5, .06)
        m.ledge(F, -l / 2, l / 2, BASE - .32, .32, 0, .26)
    y0 = max(low, BASE)
    rows = [8.35 + 2.95 * i for i in range(floors)]
    for x in xs:
        for y in rows:
            if y > y0:
                brick.append(light(m, F, x, 1.15, y, 1.75))
    wall(m, F, 0, rect(-l / 2, l / 2, y0, top - 1.0), brick, .3, BRICK)
    m.block(F, -l / 2, l / 2, top - 1.0, top - .3, -.3, .05)
    for i in range(max(int(l / .9), 1)):
        x = -l / 2 + .45 + i * .9
        m.block(F, x - .16, x + .16, top - .62, top - .32, .05, .16)
    m.ledge(F, -l / 2, l / 2, top - .3, .3, 0, .36)


def inset(c, d):
    """The corners of an outline with every side moved inwards by its own distance."""
    n = len(c)
    moved = []
    for i in range(n):
        p, q = c[i], c[(i + 1) % n]
        e = (q - p) / np.linalg.norm(q - p)
        moved.append((p + np.array([-e[1], e[0]]) * d[i], q + np.array([-e[1], e[0]]) * d[i]))
    return [meet(*moved[i - 1], *moved[i]) for i in range(n)]


def slates(m, c, eave, steep, sides, deep=1.5, upright=.02):
    """Slates on the named sides of a block, a flat roof of zinc, bare brick on its other sides."""
    c = [np.array(p, float) for p in c]
    t = inset(c, [deep if i in sides else upright for i in range(len(c))])
    for i in range(len(c)):
        j = (i + 1) % len(c)
        if i in sides:
            plane(m, [(*c[i], eave), (*c[j], eave), (*t[j], steep), (*t[i], steep)], SLATE)
        else:
            G, l = between(c[i], c[j])
            e0, e1 = [(np.array(v) - c[i]) @ (c[j] - c[i]) / l - l / 2 for v in (t[i], t[j])]
            m.relief(G, Polygon([(-l / 2, eave - 4.5), (l / 2, eave - 4.5), (l / 2, eave), (e1, steep), (e0, steep), (-l / 2, eave)]), -.3, 0, BRICK)
    LV.flat(m, Polygon(t), steep, LEAD)


def attic(m, p, q, y, pitch=2.92, big=False):
    """Dormers along the foot of the slates."""
    F, l = between(p, q)
    n = max(int(round((l - .8) / pitch)), 1)
    for i in range(n):
        x = -l / 2 + (i + .5) * l / n
        h = light(m, F, x, 1.0, y + .75, 1.5, False, .62)
        m.relief(F, rect(x - .68, x + .68, y + .05, y + 2.45).difference(h), -1.9, -.55, PAINT)
        m.block(F, x - .82, x + .82, y + 2.45, y + 2.58, -2.0, -.35, LEAD)


def terrace(m, c, top):
    """The flat roof of a lower wing, with a railing and the heads of its stairs."""
    q = Polygon(c)
    LV.flat(m, q, top - .02, ROCK)
    c = [np.array(p, float) for p in c]
    for i in (0, 2):
        G, l = between(c[i], c[i + 1])
        for y in (.5, .95):
            m.block(G, -l / 2, l / 2, top + y, top + y + .035, -.45, -.42, IRON)
        for x in np.arange(-l / 2 + .6, l / 2, 2.4):
            m.block(G, x - .02, x + .02, top, top + .98, -.45, -.41, IRON)
    a, b = (c[0] + c[3]) / 2, (c[1] + c[2]) / 2
    l = np.linalg.norm(b - a)
    for k in np.arange(6, l - 4, 13):
        o, d = a + (b - a) * k / l, (b - a) / l
        n = np.array([-d[1], d[0]])
        w = [o - d * 1.6 - n * 1.1, o + d * 1.6 - n * 1.1, o + d * 1.6 + n * 1.1, o - d * 1.6 + n * 1.1]
        for p, r in zip(w, w[1:] + w[:1]):
            G, h = between(p, r)
            m.block(G, -h / 2, h / 2, top, top + 2.3, -.05, 0, BRICK)
            m.block(G, -h / 2 - .12, h / 2 + .12, top + 2.3, top + 2.5, -.2, .12)
        LV.flat(m, Polygon(w).buffer(.12, join_style="mitre"), top + 2.51, LEAD)


# --- The wings ----------------------------------------------------------------------------------------------------------------

CUT, HIGH, MID, LOW_TOP = 15.4, 20.3, 20.4, 17.4                 # eaves: cut corners, high wings, lower wings, the wing of the engines


def corner(m, c, gate):
    """A cut corner: lower than the wings behind it, all of stone. c: its outline, beginning on the left of the cut."""
    p0, p1, p2, i2, tip, i0, p5 = c
    F, l = between(p0, p1)
    holes = []
    if gate:
        q = rect(-GATE / 2, GATE / 2, 0, GATE_H)
        high = segment(GATE, 7.8, .45, 0, 0)
        holes.append(high)
        m.block(F, -GATE / 2, GATE / 2, GATE_H, 5.75, -.55, -.3, GATE_GREEN)
        panes(m, F, -GATE / 2 + .02, GATE / 2 - .02, 5.75, 7.75, 6, 3, -.5, .05, PAINT)
        frame = segment(GATE + 1.8, 8.75, .6, 0, 0)
        m.relief(F, frame.difference(high), -.01, .10)
        m.relief(F, frame.difference(frame.buffer(-.22, join_style="mitre")).difference(rect(-9, 9, -1, .02)), .10, .20)
        m.relief(F, Polygon([(-.75, 9.0), (-.5, 8.2), (.5, 8.2), (.75, 9.0), (.4, 9.35), (-.4, 9.35)]), 0, .30)
        rows = ((9.45, 1.9, 2.1), (12.1, 1.95, 2.1))
    else:
        rows = ((1.0, 2.0, 1.9), (4.3, 1.9, 1.9), (9.45, 1.9, 1.9), (12.1, 1.95, 1.9))
    for y, high, w in rows:
        holes.append(light(m, F, 0, w, y, high))
        if y > 8:
            rail(m, F, 0, w, y)
    wall(m, F, 0, rect(-l / 2, l / 2, -1.6, CUT - .3), holes, .5)
    for s in (-1, 1):
        courses(m, F, *sorted((s * 2.75, s * (l / 2 - .3))), 1.3, 14.6, (), .52, 0, .07)
    m.block(F, *((-l / 2, -2.65) if gate else (-l / 2, l / 2)), -1.6, 1.2, 0, .08)
    if gate:
        m.block(F, 2.65, l / 2, -1.6, 1.2, 0, .08)
    for a, b in ((p1, p2), (p5, p0)):
        W, k = between(a, b)
        own = [light(m, W, -k / 2 + (i + .5) * k / 5, 1.05, y, h, True) for i in range(5) for y, h in ((2.6, 2.0), (6.2, 1.9), (9.25, 1.8), (12.1, 1.75))]
        wall(m, W, 0, rect(-k / 2, k / 2, -1.6, CUT - .3), own, .3)
        m.block(W, -k / 2, k / 2, -1.6, 1.2, 0, .08)
        m.block(W, -k / 2, k / 2, 5.55, 5.7, 0, .06)
        attic(m, a, b, CUT, 3.3)
    for a, b in ((i2, tip), (tip, i0)):                             # towards the court
        W, k = between(a, b)
        own = [light(m, W, x, 1.05, y, 1.8) for x in (-1.6, 1.6) for y in (5.4, 8.6, 11.8)] if k > 6 else []
        wall(m, W, 0, rect(-k / 2, k / 2, 5.0 if gate else -1.6, CUT - .3), own, .3)
    for a, b in ((p0, p1), (p1, p2), (p5, p0), (i2, tip), (tip, i0)):
        W, k = between(a, b)
        m.block(W, -k / 2, k / 2, CUT - .32, CUT, -.5, .05)
        m.ledge(W, -k / 2, k / 2, CUT - .3, .3, 0, .42)
    attic(m, p0, p1, CUT, 9)
    slates(m, c, CUT, 18.8, (0, 1, 3, 4, 6), 1.2)


def quad(line, s0, s1):
    return [line(s0), line(s1), line(s1, DEEP), line(s0, DEEP)]


def wings(m):
    """All the wings of brick, on the street and on the courts. Points along a side go around the block against the clock."""
    # South, rue Alexandre-Charpentier.
    cut = lambda v: float(np.linalg.norm(np.array([inner_u(v, 1), v]) - SOUTH(0, DEEP)))                # s of a point on the inner side
    cot = lambda v: float(np.linalg.norm(np.array([inner_u(v, -1), v]) - YSER(0, DEEP)))
    high, mid = (17.2, 50.0), (50.0, 90.5)
    brick_wing(m, SOUTH(high[0]), SOUTH(high[1]), HIGH, 4, slots=True)
    brick_wing(m, SOUTH(cut(47.0), DEEP), SOUTH(high[0], DEEP), HIGH, 4)
    brick_wing(m, SOUTH(high[1], DEEP), SOUTH(cut(47.0), DEEP), HIGH, 4, low=BASE)
    slates(m, quad(SOUTH, *high), HIGH, 24.2, (0, 2))
    attic(m, SOUTH(high[0]), SOUTH(high[1]), HIGH)
    attic(m, SOUTH(high[1], DEEP), SOUTH(high[0], DEEP), HIGH)
    brick_wing(m, SOUTH(mid[0]), SOUTH(mid[1]), MID, 4)
    brick_wing(m, SOUTH(mid[1], DEEP), SOUTH(cut(59.5), DEEP), MID, 4)
    brick_wing(m, SOUTH(cut(59.5), DEEP), SOUTH(mid[0], DEEP), MID, 4, low=BASE)
    terrace(m, quad(SOUTH, *mid), MID)
    # East, rue Claude-Debussy.
    mid, high = (9.0, 47.0), (47.0, 82.0)
    at = lambda p: float((p - EAST(0, DEEP)) @ (EAST(1) - EAST(0)))
    brick_wing(m, EAST(mid[0]), EAST(mid[1]), MID, 4)
    brick_wing(m, EAST(at(FAR), DEEP), EAST(mid[0], DEEP), MID, 4)
    brick_wing(m, EAST(mid[1], DEEP), EAST(at(FAR), DEEP), MID, 4, low=BASE)
    terrace(m, quad(EAST, *mid), MID)
    brick_wing(m, EAST(high[0]), EAST(high[1]), HIGH, 4, slots=True)
    b = at(BACK[1])
    brick_wing(m, EAST(high[1], DEEP), EAST(max(b, high[0]), DEEP), HIGH, 4)
    if b > high[0] + .3:
        brick_wing(m, EAST(b, DEEP), EAST(high[0], DEEP), HIGH, 4, low=BASE)
    slates(m, quad(EAST, *high), HIGH, 24.2, (0, 2))
    attic(m, EAST(high[0]), EAST(high[1]), HIGH)
    attic(m, EAST(high[1], DEEP), EAST(high[0], DEEP), HIGH)
    # North-west, boulevard de l'Yser: s runs from the west corner, so the points come the other way round.
    high, mid, last = (17.5, 49.0), (49.0, 114.0), (114.0, 145.0)
    at = lambda p: LONG - float((p - NORTH(0, DEEP)) @ (NORTH(1) - NORTH(0)))
    for (a, b_) in (high, last):
        brick_wing(m, YSER(b_), YSER(a), HIGH, 4, slots=True)
        slates(m, [YSER(b_), YSER(a), YSER(a, DEEP), YSER(b_, DEEP)], HIGH, 24.2, (0, 2))
        attic(m, YSER(b_), YSER(a), HIGH)
        attic(m, YSER(a, DEEP), YSER(b_, DEEP), HIGH)
    brick_wing(m, YSER(high[0], DEEP), YSER(cot(47.0), DEEP), HIGH, 4)
    if cot(47.0) < high[1]:
        brick_wing(m, YSER(cot(47.0), DEEP), YSER(high[1], DEEP), HIGH, 4, low=BASE)
    brick_wing(m, YSER(mid[1]), YSER(mid[0]), LOW_TOP, 3)
    s0, s1, s2 = cot(59.5), at(TIP), at(BACK[0])
    brick_wing(m, YSER(mid[0], DEEP), YSER(s0, DEEP), LOW_TOP, 3, low=BASE)
    k = s1 - s0                                                   # the side of the yard, with the garage
    x = lambda t: t - k / 2
    holes = [rect(x(t) - DW / 2, x(t) + DW / 2, 0, DH) for t in BAYS] + [rect(x(t) - DW / 2, x(t) + DW / 2, 4.5, 6.5) for t in BAYS] + [rect(x(PORCH) - PW / 2, x(PORCH) + PW / 2, 0, PH)]
    brick_wing(m, YSER(s0, DEEP), YSER(s1, DEEP), LOW_TOP, 3, holes=holes, skip=[(x(BAYS[0]) - DW / 2 - .6, k / 2)])
    brick_wing(m, YSER(s1, DEEP), YSER(mid[1], DEEP), LOW_TOP, 3, low=BASE)
    terrace(m, [YSER(mid[1]), YSER(mid[0]), YSER(mid[0], DEEP), YSER(mid[1], DEEP)], LOW_TOP)
    if s2 > mid[1]:
        brick_wing(m, YSER(last[0], DEEP), YSER(s2, DEEP), HIGH, 4, low=BASE)
    brick_wing(m, YSER(max(s2, last[0]), DEEP), YSER(last[1], DEEP), HIGH, 4)


def low_wing(m, p, q, arches, windows=True, parapet=True):
    """One side of a wing of two floors between the courts. arches: (middle, width, crown)."""
    F, l = between(p, q)
    holes = []
    for x, w, crown in arches:
        h = round_top(w, crown, x, 0)
        holes.append(h)
        ring(m, F, x, w, crown - w / 2, 0, .5, 11, .05)
    n = max(int(l / 2.9), 1)
    for i in range(n):
        x = -l / 2 + (i + .5) * l / n
        if all(abs(x - a) > w / 2 + 1.0 for a, w, _ in arches):
            holes += [light(m, F, x, 1.35, 1.0, 1.85), light(m, F, x, 1.35, 4.35, 1.7)]
    wall(m, F, 0, rect(-l / 2, l / 2, -1.6, BASE), holes, .45)
    cut = shapely.union_all([h for h in holes if h.bounds[1] < .3]) if arches else Polygon()
    m.relief(F, rect(-l / 2, l / 2, -1.6, .75).difference(cut), -.01, .07)
    m.ledge(F, -l / 2, l / 2, BASE - .3, .3, 0, .3)
    for y in (.5, .95):
        m.block(F, -l / 2, l / 2, BASE + y, BASE + y + .035, -.3, -.27, IRON)
    for x in np.arange(-l / 2 + .5, l / 2, 2.2):
        m.block(F, x - .02, x + .02, BASE, BASE + .98, -.3, -.26, IRON)


ARCHES = (10.0, 26.6)                                            # in the far low wing, on both sides of the tower: metres from TIP
AW, AC = 3.4, 5.1


def low_wings(m):
    a, b = WEST_WING
    p = [(inner_u(a, -1), a), (inner_u(a, 1), a), (inner_u(b, 1), b), (inner_u(b, -1), b)]
    mid = (p[0][0] + p[1][0]) / 2
    low_wing(m, p[0], p[1], [(-mid, 3.8, 5.3)])
    mid = (p[2][0] + p[3][0]) / 2
    low_wing(m, p[2], p[3], [(mid, 3.8, 5.3)])
    LV.flat(m, Polygon(p), BASE, ROCK)
    tunnel(m, -1.9, 1.9, a + .4, b - .4, 5.35)
    l = float(np.linalg.norm(FAR - TIP))
    low_wing(m, TIP, FAR, [(t - l / 2, AW, AC) for t in ARCHES])
    k = float(np.linalg.norm(BACK[1] - BACK[0]))
    off = float((BACK[0] - TIP) @ ALONG)
    low_wing(m, BACK[1], BACK[0], [(k / 2 - (t - off), AW, AC) for t in ARCHES])
    LV.flat(m, Polygon([TIP, FAR, BACK[1], BACK[0]]), BASE, ROCK)
    for t in ARCHES:
        for s in (-1, 1):
            o = TIP + ALONG * (t + s * AW / 2) + ACROSS * WIDTH / 2
            m.relief(Frame((*o, 0), (*(-s * ALONG), 0)), rect(-WIDTH / 2 + .4, WIDTH / 2 - .4, -.5, 5.2), 0, 0, PAINT, sides=False)
        q = [TIP + ALONG * (t + s * AW / 2) + ACROSS * w for s, w in ((-1, .4), (1, .4), (1, WIDTH - .4), (-1, WIDTH - .4))]
        m.quads([[(*c, 5.15) for c in q]], [-UP], PAINT)


def square(m):
    """The front on the place Jules-Renard: all of stone, with the great door, balconies and two rows of dormers."""
    eave, steep = 20.3, 26.2
    G, l = between(D, E)
    side_bays = [s * x for s in (-1, 1) for x in (5.3, 9.3, 13.3)]
    holes = [round_top(3.7, 6.35, 0, 0)]
    m.relief(G, holes[0], -.5, -.49, DARK, sides=False)
    grille = [holes[0].difference(holes[0].buffer(-.1)), *[rect(x - .025, x + .025, 0, 7) for x in np.arange(-1.65, 1.7, .22)], *[rect(-2, 2, y, y + .06) for y in np.arange(.4, 6.2, .55)], rect(-.07, .07, 0, 7)]
    m.relief(G, shapely.union_all(grille).intersection(holes[0]), -.44, -.38, GATE_GREEN, sides=False)
    ring(m, G, 0, 3.7, 4.5, 0, .62, 13, .07)
    for x in side_bays:
        if x == 5.3:
            q = rect(x - .6, x + .6, 0, 3.0)
            m.relief(G, q, -.35, -.34, GATE_GREEN, sides=False)
            holes.append(q)
        else:
            holes.append(light(m, G, x, 1.25, 1.0, 1.95, False))
        holes.append(light(m, G, x, 1.25, 4.3, 1.75, False))
        m.block(G, x - .75, x + .75, 4.16, 4.3, -.05, .1)
        for y in (4.65, 4.95):
            m.block(G, x - .62, x + .62, y, y + .03, -.06, -.03, IRON)
        holes.append(light(m, G, x, 1.35, 8.2, 2.85, False))
        m.block(G, x - 1.0, x + 1.0, BASE, 8.15, 0, .10)
        for t in np.linspace(-.7, .7, 7):
            m.lathe(G.at([x + t, 0], .17), [(.05, 7.55), (.085, 7.7), (.05, 7.95), (.06, 8.1)], 5, STONE)
        m.block(G, x - .95, x + .95, 8.1, 8.22, .05, .28)
        m.block(G, x - .95, x + .95, BASE, 7.55, .05, .28)
        for y in (12.15, 15.75):
            holes.append(light(m, G, x, 1.25, y, 2.2, False))
            rail(m, G, x, 1.35, y)
    for y, high in ((8.2, 2.85), (12.15, 2.2), (15.75, 2.2)):
        for x, w in ((-1.35, .8), (0, 1.4), (1.35, .8)):
            holes.append(light(m, G, x, w, y, high, False))
        if y > 9:
            rail(m, G, 0, 3.7, y)
    # The balcony over the door.
    for s in (-1, 1):
        m.relief(G.cut(s * 2.65), Polygon([(0, 4.4), (.25, 4.5), (.45, 5.3), (1.0, 6.3), (1.0, 7.0), (0, 7.0)]), -.38, .38)
    m.block(G, -3.2, 3.2, 7.0, BASE, 0, 1.35)
    m.block(G, -3.05, 3.05, 8.1, 8.28, 1.0, 1.28)
    for x in np.linspace(-2.95, 2.95, 21):
        if abs(abs(x) - 1.0) > .2 and abs(x) < 2.8:
            m.lathe(G.at([x, 0], 1.14), [(.05, 7.5), (.085, 7.7), (.05, 7.95), (.06, 8.1)], 5, STONE)
    for x in (-2.95, -1.0, 1.0, 2.95):
        m.block(G, x - .16, x + .16, BASE, 8.3, .98, 1.3)
    for s in (-1, 1):
        m.block(Frame(G.at([s * 3.05, 0], .6), s * G.r), -.6, .6, BASE, 8.28, -.14, 0)
    lettering(m, "BRIGADE DE SAPEURS POMPIERS", 0, 6.62, .08, .20, DARK, G)
    courses(m, G, -l / 2, l / 2, 1.0, 6.9, [h.buffer(.12, join_style="mitre") for h in holes if h.bounds[1] < 7] + [rect(-3.1, 3.1, 0, 7), disc(0, 4.5, 2.7, 12)], .52, 0, .035)
    wall(m, G, 0, rect(-l / 2, l / 2, -1.6, eave - .4), holes, .4)
    fronts = [(G, l)]
    # The two cut corners beside it and what turns into the side streets.
    p = [SOUTH(90.5), C, D, E, F_, EAST(9.0)]
    for a, b in ((p[0], p[1]), (p[1], p[2]), (p[3], p[4]), (p[4], p[5])):
        W, k = between(a, b)
        n = max(int(round(k / 4.2)), 1)
        own = []
        for i in range(n):
            x = -k / 2 + (i + .5) * k / n
            own += [light(m, W, x, 1.2, 1.0, 1.95, False), light(m, W, x, 1.2, 4.3, 1.75, False), light(m, W, x, 1.25, 8.2, 2.7, False)]
            for y in (12.15, 15.75):
                own.append(light(m, W, x, 1.2, y, 2.2, False))
                rail(m, W, x, 1.3, y)
        courses(m, W, -k / 2, k / 2, 1.0, 6.9, [h.buffer(.12, join_style="mitre") for h in own if h.bounds[1] < 7], .52, 0, .035)
        wall(m, W, 0, rect(-k / 2, k / 2, -1.6, eave - .4), own, .4)
        fronts.append((W, k))
    for W, k in fronts:
        a = [(-k / 2, k / 2)] if W is not G else [(-k / 2, -1.85 - .62), (1.85 + .62, k / 2)]
        for x0, x1 in a:
            for y0, y1 in ([(x0, x1)] if W is not G or x0 < 0 else [(x0, 4.6), (6.0, x1)]):
                m.block(W, y0, y1, -1.6, .95, 0, .07)
        m.block(W, -k / 2, k / 2, 6.95, 7.12, 0, .08)
        m.ledge(W, -k / 2, k / 2, 7.12, .28, 0, .22)
        m.block(W, -k / 2, k / 2, eave - 1.15, eave - 1.0, 0, .06)
        m.block(W, -k / 2, k / 2, eave - .42, eave, -.4, .02)
        for x in np.arange(-k / 2 + .3, k / 2, .62):
            m.block(W, x - .13, x + .13, eave - .68, eave - .4, 0, .34)
        m.ledge(W, -k / 2, k / 2, eave - .4, .4, 0, .6)
    # Towards the yard.
    yard = [np.array(q) for q in ((14.9, 121.3), (17.26, 117.61), (31.7, 88.37), (33.0, 86.3))]
    c = [*p, EAST(9.0, DEEP), yard[1], yard[2], SOUTH(90.5, DEEP)]
    for a, b in ((c[6], c[7]), (c[7], c[8]), (c[8], c[9])):
        brick_wing(m, a, b, eave, 4)
    slates(m, c, eave, steep, (0, 1, 2, 3, 4, 6, 7, 8), 1.9)
    # Dormers of stone, and small round ones over them.
    for W, k in fronts:
        xs = [0, *side_bays] if W is G else [-k / 2 + (i + .5) * k / max(int(round(k / 4.2)), 1) for i in range(max(int(round(k / 4.2)), 1))]
        for x in xs:
            w = 3.6 if W is G and x == 0 else 1.3
            h = light(m, W, x, w, eave + .7, 2.0, False, .55)
            m.relief(W, rect(x - w / 2 - .4, x + w / 2 + .4, eave, eave + 2.95).difference(h), -2.2, -.4)
            for s in (-1, 1):
                m.relief(W, Polygon([(x + s * a, y) for a, y in ((w / 2 + .4, eave), (w / 2 + .85, eave), (w / 2 + .7, eave + .6), (w / 2 + .4, eave + 1.3))]), -.75, -.42)
            m.ledge(W, x - w / 2 - .55, x + w / 2 + .55, eave + 2.95, .28, -.4, .3)
            if k > 5:
                q = segment(.8, eave + 5.0, .35, x, eave + 4.0)
                m.relief(W, q, -1.35, -1.34, GLASS, sides=False)
                m.relief(W, segment(1.15, eave + 5.2, .45, x, eave + 3.85).difference(q), -2.6, -1.25, LEAD)


# --- The tower and the garage -------------------------------------------------------------------------------------------------

def training_tower(m):
    """Open floors of concrete for the drill, a shaft of brick behind and above them with a clock of bare hands."""
    c = TIP + ALONG * 18.3
    n = -ACROSS
    F = Frame((*(c + n * 4.6), 0), (*n, 0))                          # the front of the open floors
    w, deep = 4.6, 4.3
    levels = [4.75 + 3.05 * i for i in range(6)]
    for x in (-w, -w / 3, w / 3, w):
        for z in (-.0, -deep + .3):
            low = 0 if abs(x) == w else 4.6
            for n_ in (F.n, F.r, -F.n, -F.r):
                m.block(Frame([*F.at([x, 0], z - .16)[:2], 0], n_), -.16, .16, low, levels[-1], 0, .16)
    for i, y in enumerate(levels):
        o = .0 if i < 5 else .75
        q = [F.at([x, 0], z)[:2] for x, z in ((-w - .16 - o, o), (w + .16 + o, o), (w + .16 + o, -deep), (-w - .16 - o, -deep))]
        for a, b in zip(q, q[1:] + q[:1]):
            G, l = between(a, b)
            m.block(G, -l / 2, l / 2, y - .22, y, -.2, 0)
        LV.flat(m, Polygon(q), y, STONE)
        m.quads([[(*p, y - .22) for p in q]], [-UP], PAINT)
        if i < 5:                                                # railings, and a few of the windows for climbing
            for G, l in ((F, w), (Frame(F.at([w + .1, 0], -deep / 2), F.r), deep / 2), (Frame(F.at([-w - .1, 0], -deep / 2), -F.r), deep / 2)):
                for t in (.5, .95):
                    m.block(G, -l, l, y + t, y + t + .04, -.2, -.16, IRON)
    base = rect(-w, w, -1.2, 4.6)
    door = rect(-.75, .75, 0, 2.7)
    m.relief(F, door, -.3, -.29, GATE_GREEN, sides=False)
    wall(m, F, -.05, base, [door], .3)
    for s in (-1, 1):
        m.block(Frame(F.at([s * w, 0], -deep / 2), s * F.r), -deep / 2, deep / 2, -1.2, 4.6, -.3, 0)
    m.lathe(F.at([w - .5, 0], -.4), [(.04, 0), (.04, levels[-1])], 6, IRON)
    # The shaft.
    top = 30.2
    for x0, x1, z0, z1, hi in ((-w - .2, w - 1.6, -deep - 4.4, -deep, top), (-w - .9, -w + 1.2, -deep - 3.4, -deep + .7, 32.5), (w - 3.7, w - 1.3, -deep - 5.4, -deep - 3.0, 34.6)):
        q = [F.at([x, 0], z)[:2] for x, z in ((x0, z1), (x1, z1), (x1, z0), (x0, z0))]
        for a, b in zip(q, q[1:] + q[:1]):
            G, l = between(a, b)
            m.block(G, -l / 2, l / 2, BASE - .5, hi, -.1, 0, BRICK)
            m.block(G, -l / 2 - .06, l / 2 + .06, hi, hi + .35, -.3, .08)
        LV.flat(m, Polygon(q), hi + .35, STONE)
    S = Frame(F.at([(-w - .2 + w - 1.6) / 2 + .7, 0], -deep), F.n)
    for i in range(5):
        x = -2.0 + i * 1.0
        m.relief(S, rect(x - .16, x + .16, 28.2, 29.1), 0, .01, DARK, sides=False)
    y, r = 24.6, 1.9
    for h in range(12):
        t = math.radians(h * 30)
        a = np.array([math.sin(t), math.cos(t)])
        m.relief(S, shapely.LineString([a * r * .86 + [0, y], a * r + [0, y]]).buffer(.07 if h % 3 else .11, cap_style="flat"), 0, .07, DARK)
    for t, k in ((205, .55), (38, .85)):
        a = np.array([math.sin(math.radians(t)), math.cos(math.radians(t))])
        m.relief(S, shapely.LineString([-a * .3 + [0, y], a * r * k + [0, y]]).buffer(.07, cap_style="flat"), .08, .13, DARK)
    p = F.at([w - 2.5, 0], -deep - 4.2)
    m.lathe((*p[:2], 0), [(.05, 34.9), (.035, 43.0), (0, 43.1)], 6, PAINT)


def garage(m):
    """Three gateways and a porch wide enough for two engines, drawn in the frame of the garage."""
    F = Frame((0, 0, 0), (0, -1, 0))
    arch = {**{x: rect(x - DW / 2, x + DW / 2, 0, DH) for x in BAYS}, PORCH: rect(PORCH - PW / 2, PORCH + PW / 2, 0, PH)}
    for x in BAYS:
        q = rect(x - DW / 2, x + DW / 2, 4.5, 6.5)
        panes(m, F, x - DW / 2, x + DW / 2, 4.5, 6.5, 8, 3, -.3, .05, PAINT)
        m.block(F, x - DW / 2 - .1, x + DW / 2 + .1, DH, DH + .5, -.05, .05)
        m.block(F, x - DW / 2 - .15, x + DW / 2 + .15, 4.4, 4.5, -.05, .16)
        for s in (-1, 1):                                          # three leaves on each side, folded back
            for k in range(3):
                L = Frame((x + s * (DW / 2 + .06 + k * .065), .55 + .38, 0), (-s, 0, 0))
                m.relief(L, rect(-.36, .36, .04, DH - .06), -.045, 0, GATE_GREEN, back=True)
                if k == 0:
                    panes(m, L, -.28, .28, 1.75, DH - .2, 2, 5, 0, .03, GATE_GREEN)
    for x in (LENGTH - 26.6, LENGTH - 20.2, LENGTH - 12.9):          # lamps on swan necks
        p = F.at([x, 0], 0)
        m.block(F, x - .02, x + .02, 4.5, 4.55, 0, .8, IRON)
        m.lathe((*F.at([x, 0], .85)[:2], 0), [(.24, 4.25), (.08, 4.5), (.03, 4.56)], 9, IRON)
    a, b = PORCH - PW / 2, PORCH + PW / 2
    m.block(F, a - .5, b + .5, PH, PH + .95, -.3, .35)
    m.ledge(F, a - .5, b + .5, PH + .95, .3, .3, .22)
    for x in (a - .32, b + .32):
        m.block(F, x - .42, x + .42, -1.2, PH - .55, -.05, .12)
        m.block(F, x - .5, x + .5, PH - .55, PH - .4, -.05, .25)
        m.relief(F.cut(x), Polygon([(.1, PH - .4), (.2, PH - .4), (.35, PH), (.1, PH)]), -.42, .42)
    FS.garage(m, ROOM, (*BAYS, PORCH), lambda x: arch[x], CEILING, (LENGTH - 26.6, LENGTH - 20.2, LENGTH - 13.0), (LENGTH - 14.2,), (LENGTH - 32.5, 8.4), 7.6, GATE_GREEN, .5)


# --- All of it ----------------------------------------------------------------------------------------------------------------

WEST_C = [A, B, SOUTH(17.2), SOUTH(17.2, DEEP), APEX, YSER(17.5, DEEP), YSER(17.5)]
NORTH_C = [G_, H, YSER(145.0), YSER(145.0, DEEP), TOP, EAST(82.0, DEEP), EAST(82.0)]
PASS = rect(-GATE / 2, GATE / 2, -1, 17.4)
TUNNEL = rect(-1.9, 1.9, WEST_WING[0] - 1, WEST_WING[1] + 1)
THROUGH = [Polygon([TIP + ALONG * (t + s * AW / 2) + ACROSS * w for s, w in ((-1, -1), (1, -1), (1, WIDTH + 1), (-1, WIDTH + 1))]) for t in ARCHES]
GAPS = beside(shapely.union_all([rect(ROOM[0], ROOM[2], ROOM[1], ROOM[3]), *[rect(x - DW / 2, x + DW / 2, -1, ROOM[1] + .1) for x in BAYS], rect(PORCH - PW / 2, PORCH + PW / 2, -1, ROOM[1] + .1)]))
BLOCK = Polygon([A, B, C, D, E, F_, G_, H])


def caserne_champerret(m, plans):
    corner(m, WEST_C, True)
    corner(m, NORTH_C, False)
    wings(m)
    low_wings(m)
    square(m)
    training_tower(m)
    turned(m, garage)
    tunnel(m, -GATE / 2, GATE / 2, .5, 16.9, 4.95)
    F = Frame((0, 16.95, 0), (0, 1, 0))                               # its mouth in the tip of the court
    m.relief(F, rect(-2.2, 2.2, 4.4, 5.3).difference(rect(-GATE / 2, GATE / 2, 0, 4.95)), -.4, 0)
    foot = TIP + ALONG * 18.3 - ACROSS * 4.6
    o = [foot + ALONG * s * 4.75 + ACROSS * w for s, w in ((-1, 0), (1, 0), (1, 4.7), (-1, 4.7))]
    solid = BLOCK.difference(shapely.union_all([YARD, COURT, SMALL])).union(Polygon(o))
    return solid.buffer(.01).difference(shapely.union_all([PASS, TUNNEL, *THROUGH, GAPS]))


PLACES = {"caserne_champerret": CHAMPERRET}
FS.register("caserne_champerret", CHAMPERRET, shapely.union_all([YARD, COURT, SMALL, *THROUGH, GAPS, TUNNEL, rect(-GATE / 2, GATE / 2, -.1, 17.4)]).buffer(.05, join_style="mitre"), [[(-GATE / 2 + .1, -.1), (GATE / 2 - .1, -.1)]], [],
            level=(34.10, .02))


def walks(name):
    """What stops a car or a person besides the houses. Quads in Lambert 93."""
    over = lambda a, b, lo, hi: [(*a, lo), (*b, lo), (*b, hi), (*a, hi)]
    q = [over((-GATE / 2, 0), (GATE / 2, 0), GATE_H, 14.0), [(-GATE / 2, 0, 4.95), (GATE / 2, 0, 4.95), (GATE / 2, 17, 4.95), (-GATE / 2, 17, 4.95)]]
    q += [over((-1.9, v), (1.9, v), 4.9, 8.0) for v in WEST_WING]
    q.append([(-1.9, WEST_WING[0], 5.35), (1.9, WEST_WING[0], 5.35), (1.9, WEST_WING[1], 5.35), (-1.9, WEST_WING[1], 5.35)])
    for t in ARCHES:
        c = [TIP + ALONG * (t + s * AW / 2) + ACROSS * w for s, w in ((-1, 0), (1, 0), (1, WIDTH), (-1, WIDTH))]
        q += [[(*p, 5.15) for p in c], over(c[0], c[1], 4.6, 8.0), over(c[2], c[3], 4.6, 8.0)]
    own = [over((x - w / 2, 0), (x + w / 2, 0), h, 8.0) for x, w, h in (*((x, DW, DH) for x in BAYS), (PORCH, PW, PH))]
    own.append([(ROOM[0], 0, CEILING), (ROOM[2], 0, CEILING), (ROOM[2], ROOM[3], CEILING), (ROOM[0], ROOM[3], CEILING)])
    return there([*q, *aside(np.array(own, float)).tolist()], PLACES[name])


def build(name, homes, survey, part=0):
    return placed(PLACES[name], globals()[name], homes, survey, part)
