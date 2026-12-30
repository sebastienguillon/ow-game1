"""Fire stations of brick and stone, for bake.py. The tools and the garage come from fire_stations.py.

Montmartre (12 rue Carpeaux, 18th): Paul Heneux, 1898. A long front on the street with four gateways into the garage, between two gate pavilions with open stairs above. One drives through the left one
into the yard. Behind the yard an open shed and an arched gate stood on rue Lamarck until 1995, and three small pavilions stand on rue Eugene-Carriere. Measured in the street survey, the laser scan,
postcards from before 1907, the aerial view of 1965 and photos of 2019 to 2021.
Local coordinates as in fire_stations.py: u along the street to the right of whoever looks at the front, v away from the street, z up from the floor of the garage.
"""
import math

import numpy as np
import shapely
from shapely.geometry import LineString, Point, Polygon, box

import fire_stations as FS
import louvre as LV
from churches import SLATE, between, plane, round_top
from fire_stations import GATE_GREEN, chimney, moved, segment
from louvre import PAINT
from monuments import lettering
from monuments_east import BRICK
from notre_dame import DARK, GLASS, IRON, LEAD, STONE, WOOD, Frame, disc, wall
from palaces import placed


# --- Brick and stone ----------------------------------------------------------------------------------------------------------

def chain(m, F, x, y0, y1, s, z=0.0, wide=(.74, .46), row=.47, out=.045):
    """The stones along an edge at x, long and short in turn, on its side s."""
    n = max(int(round((y1 - y0) / row)), 1)
    h = (y1 - y0) / n
    for i in range(n):
        m.block(F, *sorted((x, x + s * wide[i % 2])), y0 + i * h + .012, y0 + (i + 1) * h - .012, z - .01, z + out)


def flat_arch(m, F, x, w, y, high=.6, z=0.0, n=5, out=.055):
    """The stones over a window, fanned out."""
    a, b = w / 2 + .24, w / 2 + .52
    for i in range(n):
        p, q = (-1 + 2 * i / n), (-1 + 2 * (i + 1) / n)
        m.relief(F, Polygon([(x + p * a + .012, y), (x + q * a - .012, y), (x + q * b - .012, y + high), (x + p * b + .012, y + high)]), z - .01, z + out + (.03 if i == n // 2 else 0))


def cross(m, F, x, w, y, high, bars=(.62,), z=0.0, rail=False, deep=.34, count=1):
    """A window with a cross of stone in it and white casements behind. bars: where the stone goes across, count: how many uprights. Returns the hole."""
    hole = box(x - w / 2, y, x + w / 2, y + high)
    ups = [x - w / 2 + w * (i + 1) / (count + 1) for i in range(count)]
    stone = shapely.union_all([*[box(u - .09, y, u + .09, y + high) for u in ups], *[box(x - w / 2, y + high * b - .09, x + w / 2, y + high * b + .09) for b in bars]])
    m.relief(F, stone, z - deep, z - .10)
    white = []
    xs, ys = [x - w / 2, *ups, x + w / 2], [y, *[y + high * b for b in bars], y + high]
    for i, (a, b) in enumerate(zip(xs[:-1], xs[1:])):
        a, b = a + (.09 if i else 0), b - (.09 if i < len(xs) - 2 else 0)
        for k, (c, d) in enumerate(zip(ys[:-1], ys[1:])):
            c, d = c + (.09 if k else 0), d - (.09 if k < len(ys) - 2 else 0)
            q = box(a, c, b, d)
            white += [q.difference(q.buffer(-.06, join_style="mitre")), box((a + b) / 2 - .015, c, (a + b) / 2 + .015, d)]
            white += [box(a, c + (d - c) * t - .015, b, c + (d - c) * t + .015) for t in np.arange(1, max(int((d - c) / .42), 1)) / max(int((d - c) / .42), 1)]
        if rail:
            for t in (.08, .5):
                m.block(F, a, b, y + t, y + t + .03, z - .10, z - .07, IRON)
            for t in np.arange(a + .06, b, .11):
                m.block(F, t - .008, t + .008, y + .08, y + .5, z - .09, z - .075, IRON)
    m.relief(F, shapely.union_all(white), z - deep + .01, z - deep + .05, PAINT, sides=False)
    m.relief(F, hole, z - deep, z - deep + .005, GLASS, sides=False)
    return hole


def panel(m, F, x, y, w, high, z=0.0):
    """A block of stone in the brick, cut to a flat pyramid."""
    m.block(F, x - w / 2, x + w / 2, y - high / 2, y + high / 2, z, z + .07)
    a = np.array([(x - w / 2, y - high / 2), (x + w / 2, y - high / 2), (x + w / 2, y + high / 2), (x - w / 2, y + high / 2)])
    d = max(high - w, 0) / 2
    top = [np.array([x, y - d]), np.array([x, y + d])]
    for i, (p, q) in enumerate(zip(a, np.roll(a, -1, axis=0))):
        c = {0: [top[0]], 1: [top[0], top[1]], 2: [top[1]], 3: [top[1], top[0]]}[i]
        c = [F.at(p, z + .07), F.at(q, z + .07), *[F.at(t, z + .16) for t in (c[::-1] if len(c) > 1 else c)]]
        n = np.cross(c[1] - c[0], c[2] - c[0])
        n /= np.linalg.norm(n)
        m.add([c[:3]] if len(c) == 3 else [c[:3], [c[0], c[2], c[3]]], np.tile(n if n @ F.n > 0 else -n, (len(c) - 2, 1)), STONE)


def cornice(m, F, a, b, y, z=0.0, teeth=True, small=False):
    """The cornice on its brackets, and the low parapet with notches over it."""
    k = .75 if small else 1.0
    m.block(F, a, b, y - .75 * k, y - .62 * k, z, z + .10)
    n = max(int((b - a) / (.62 * k)), 1)
    for i in range(n):
        x = a + (i + .5) * (b - a) / n
        m.relief(F.cut(x), Polygon([(z, y - .62 * k), (z + .16 * k, y - .55 * k), (z + .30 * k, y - .2 * k), (z + .52 * k, y - .08 * k), (z + .52 * k, y), (z, y)]), -.09, .09)
    for x in np.arange(a + .31, b, .62 * 2):
        m.relief(F, disc(x, y - .35 * k, .11, 3), z, z + .05)
    m.ledge(F, a, b, y, .5 * k, z, .72 * k)
    if teeth:
        m.block(F, a, b, y + .5 * k, y + .85 * k, z - .25, z + .30)
        for x in np.arange(a + .5, b - .3, 1.45):
            m.block(F, x - .38, x + .38, y + .85 * k, y + 1.12 * k, z - .2, z + .28)


def mansard(m, u0, u1, v0, v1, eave, steep, flat, over=.0):
    """A roof along u between two gables. steep: (depth, height) of its break, flat: the height of the ridge."""
    d, h = steep
    c = (v0 + v1) / 2
    for a, b in (((v0, eave), (v0 + d, h)), ((v1, eave), (v1 - d, h))):
        plane(m, [(u0, *a), (u1, *a), (u1, *b), (u0, *b)], SLATE)
    for a in (v0 + d, v1 - d):
        plane(m, [(u0, a, h), (u1, a, h), (u1, c, flat), (u0, c, flat)], LEAD)
    for u, way in ((u0, -1), (u1, 1)):
        p = Polygon([(way * v, z) for v, z in ((v0, eave - .1), (v0, eave), (v0 + d, h), (c, flat), (v1 - d, h), (v1, eave), (v1, eave - .1))]).buffer(0)
        m.relief(Frame((u, 0, 0), (way, 0, 0)), p.union(p.buffer(.25, join_style="mitre").intersection(box(-99, eave, 99, 99))), -.35, .0, STONE, back=True)


def stone_dormer(m, F, x, y, z=-.1, deep=3.0, half=1.25):
    """A large window of stone in the roof, under a gable with a ball on it."""
    hole = cross(m, F, x, 1.75, y + .55, 2.35, (.6,), z)
    wall(m, F, z, box(x - half, y, x + half, y + 3.35), [hole], .4)
    m.relief(F, box(x - half, y, x + half, y + 3.35), z - deep, z - deep + .01, STONE)
    for s in (-1, 1):
        chain(m, F, x + s * .9, y + .5, y + 3.0, s, z, (.35, .28), .42)
    m.ledge(F, x - half - .25, x + half + .25, y + 3.25, .5, z, .35)
    top = Polygon([(x - half - .55, y + 3.75), (x + half + .55, y + 3.75), (x, y + 4.95)])
    m.relief(F, top, z - deep, z + .12)
    m.relief(F, top.difference(top.buffer(-.24, join_style="mitre")), z + .12, z + .34)
    for s in (-1, 1):
        a, b = (x + s * (half + .62), y + 3.75), (x, y + 5.0)
        plane(m, F.at(np.array([a, b, b, a]), np.array([z + .36, z + .36, z - deep, z - deep])), LEAD)
    m.lathe(F.at([x, 0], z + .1), [(.2, y + 4.8), (.2, y + 5.05), (.12, y + 5.1), (.24, y + 5.3), (.2, y + 5.45), (0, y + 5.55)], 8, STONE)


def wood_dormer(m, F, x, y, z=-1.0):
    """A small window in the slates under a gable of dark wood."""
    m.relief(F, box(x - .72, y, x + .72, y + 1.95), z - 1.8, z, WOOD)
    m.relief(F, box(x - .5, y + .2, x + .5, y + 1.75), z, z + .02, GLASS, sides=False)
    q = box(x - .5, y + .2, x + .5, y + 1.75)
    m.relief(F, shapely.union_all([q.difference(q.buffer(-.07, join_style="mitre")), box(x - .03, y + .2, x + .03, y + 1.75), box(x - .5, y + 1.2, x + .5, y + 1.25)]), z + .02, z + .06, PAINT)
    m.relief(F, Polygon([(x - .72, y + 1.95), (x + .72, y + 1.95), (x, y + 2.6)]), z - 1.8, z + .02, WOOD)
    for s in (-1, 1):
        a, b = (x + s * 1.05, y + 1.72), (x, y + 2.72)
        plane(m, F.at(np.array([a, b, b, a]), np.array([z + .4, z + .4, z - 2.2, z - 2.2])), SLATE)
    m.block(F, x - .05, x + .05, y + 1.9, y + 3.0, z + .3, z + .38, WOOD)


def brick_front(m, F, x0, x1, low, top, floors, bays, corners=(True, True), z=0.0, panels=True, seed=0, holes=()):
    """Brick with stones around the windows. floors: (sill, height, width, where the stone goes across, whether there is a railing), bays: the middles of the windows,
    corners: whether stones run up at either end."""
    holes = list(holes)
    for k, (y, high, w, bars, rail) in enumerate(floors):
        for x in bays:
            holes.append(cross(m, F, x, w, y, high, bars, z, rail, count=1 if w > 1.4 else 0))
            for s in (-1, 1):
                chain(m, F, x + s * w / 2, y, y + high, s, z)
            flat_arch(m, F, x, w, y + high, .6, z)
            m.block(F, x - w / 2 - .3, x + w / 2 + .3, y - .2, y, z - .1, z + .16)
        if panels:
            for a, b in zip(bays[:-1], bays[1:]):
                if b - a > w + 1.7:
                    panel(m, F, (a + b) / 2, y + high * .5, min(.95, (b - a - w) * .33), high * .52 if high > 3 else .95, z)
        if k:
            m.block(F, x0, x1, y - .55, y - .2, z - .01, z + .03)
    for x, s, on in ((x0, 1, corners[0]), (x1, -1, corners[1])):
        if on:
            chain(m, F, x, low, top, s, z)
    wall(m, F, z, box(x0, low, x1, top), holes, .45, BRICK)


def bricks_between(m, F, x0, x1, y0, y1, z=0.0, row=.95):
    """Stripes of brick in a wall of stone."""
    for y in np.arange(y0, y1 - .4, row):
        m.block(F, x0, x1, y, y + .44, z - .02, z + .006, BRICK)


# --- Caserne de Montmartre ----------------------------------------------------------------------------------------------------

BAYS = (-5.89, -.88, 4.11, 9.12)            # the middles of the gateways of the garage
WIDE, CROWN = 3.0, 5.9
MIDDLE = (-8.24, 11.47)                     # the part with the garage, without the gate pavilions
GATES = ((-11.95, 1), (15.23, -1))          # the pavilions: their middles, and which way their stairs go down; one drives through the first
ENDS = (-24.85, 30.0)
DEEP = 15.0
ROOM = (-8.0, .75, 11.25, 14.3)
CEILING = 7.0
PASSAGE = (2.62, 4.7)
EAVE = 18.4
PLACE = (651059.85, 6865910.3, -148.005, 59.2, ("0000000245180757", "0000000245180724", "0000000245181165", "0000000000151656", "0000000245180731"))
arch = lambda x: round_top(WIDE, CROWN, x, 0, 9)


def local(*points):
    """From Lambert 93."""
    a = math.radians(PLACE[2])
    c, s = math.cos(a), math.sin(a)
    return [((x - PLACE[0]) * c + (y - PLACE[1]) * s, -(x - PLACE[0]) * s + (y - PLACE[1]) * c) for x, y in points]


def gateway(m, F, x):
    """A gateway of the garage: a round window in a fixed light of green iron, and four leaves folded back inside. Returns the hole."""
    hole = arch(x)
    top = hole.intersection(box(x - 3, 3.95, x + 3, 9))
    eye = disc(x, 4.95, .62, 6)
    iron = [top.difference(top.buffer(-.10)), eye.buffer(.09).difference(eye), disc(x, 4.95, .2, 4).difference(disc(x, 4.95, .15, 4))]
    iron += [LineString([(x + .2 * math.cos(t), 4.95 + .2 * math.sin(t)), (x + .62 * math.cos(t), 4.95 + .62 * math.sin(t))]).buffer(.013) for t in np.arange(12) * math.pi / 6]
    for s in (-1, 1):                                           # scrolls on either side of it
        for cx, cy, r in ((1.02, 4.35, .19), (1.0, 4.85, .15), (.72, 5.5, .12)):
            iron.append(disc(x + s * cx, cy, r, 4).difference(disc(x + s * cx, cy, r - .03, 4)))
    m.relief(F, shapely.union_all(iron).intersection(top), -.55, -.48, GATE_GREEN, back=True)
    m.relief(F, top, -.53, -.525, GLASS, sides=False)
    m.block(F, x - WIDE / 2, x + WIDE / 2, 3.72, 4.02, -.62, -.42, GATE_GREEN)
    m.relief(F, disc(x, 3.87, .08, 4), -.42, -.40, GATE_GREEN)
    for s in (-1, 1):
        for k in (0, 1):                                        # each pair of leaves stands along the side of the bay
            G = Frame((x + s * (WIDE / 2 + .10 + k * .07), .80 + .38, 0), (-s, 0, 0))
            m.relief(G, box(-.36, .03, .36, 3.7), -.05, 0, GATE_GREEN, back=True)
            if k == 0:
                q = box(-.25, 1.5, .25, 3.45)
                m.relief(G, q, 0, .006, GLASS, sides=False)
                m.relief(G, shapely.union_all([q.difference(q.buffer(-.03)), *[disc(0, y, .17, 4).difference(disc(0, y, .145, 4)) for y in np.arange(1.75, 3.4, .36)], box(-.01, 1.5, .01, 3.45)]), .006, .02, GATE_GREEN)
                m.relief(G, box(-.25, .2, .25, 1.3).difference(box(-.19, .26, .19, 1.24)), 0, .02, GATE_GREEN)
    # The moulding around it and the keystone.
    ring = round_top(WIDE + .9, CROWN + .45, x, 0, 9).difference(hole).intersection(box(x - 5, 1.45, x + 5, 9))
    m.relief(F, ring, 0, .07)
    m.relief(F, round_top(WIDE + .9, CROWN + .45, x, 0, 9).difference(round_top(WIDE + .62, CROWN + .31, x, 0, 9)).intersection(box(x - 5, 4.4, x + 5, 9)), .07, .16)
    m.relief(F, Polygon([(x - .24, CROWN - .05), (x + .24, CROWN - .05), (x + .42, CROWN + 1.15), (x - .42, CROWN + 1.15)]), .07, .26)
    m.relief(F, Polygon([(x - .12, CROWN + .1), (x + .12, CROWN + .1), (x + .24, CROWN + 1.05), (x, CROWN + .8), (x - .24, CROWN + 1.05)]), .26, .33)
    return hole


def courses(m, F, x0, x1, y0, y1, holes, z=0.0, row=.62, out=.05):
    """Large flat stones with open joints."""
    n = max(int(round((y1 - y0) / row)), 1)
    h = (y1 - y0) / n
    keep = shapely.union_all([box(x0, y0 + i * h + .03, x1, y0 + (i + 1) * h - .03) for i in range(n)])
    m.relief(F, keep.difference(shapely.union_all(holes)) if holes else keep, z - .01, z + out)


def clock(m, F, x):
    """The clock between the windows in the middle, in a frame of stone with a round gable, on a bracket with the arms of the firemen."""
    m.block(F, x - 1.15, x + 1.15, 12.0, 15.3, 0, .22)
    for s in (-1, 1):
        m.block(F, *sorted((x + s * .85, x + s * 1.2)), 12.3, 15.0, .22, .42)
        m.relief(F, disc(x + s * 1.0, 12.0, .3, 4), 0, .35)
    m.ledge(F, x - 1.4, x + 1.4, 11.75, .4, 0, .5)
    m.ledge(F, x - 1.4, x + 1.4, 15.0, .4, 0, .52)
    top = segment(3.1, .95, .949, x, 15.4, 12)
    m.relief(F, top, 0, .3)
    m.relief(F, top.difference(segment(2.6, .68, .679, x, 15.42, 12)), .3, .55)
    m.lathe(F.at([x, 0], .3), [(.1, 15.35), (.34, 15.6), (.36, 16.0), (.2, 16.3), (.0, 16.4)], 9, STONE)
    lettering(m, "ANNO MDCCC", x, 14.66, .222, .17, DARK, F)
    m.relief(F, disc(x, 13.45, .92, 8), .22, .30)
    m.relief(F, disc(x, 13.45, .80, 8), .30, .32, PAINT, sides=False)
    for h in range(12):
        d = np.array([math.sin(h * math.pi / 6), math.cos(h * math.pi / 6)])
        m.relief(F, LineString([d * .58 + [x, 13.45], d * .74 + [x, 13.45]]).buffer(.035), .32, .33, DARK, sides=False)
    for t, r in ((-.35, .40), (.0, .62)):
        m.relief(F, LineString([(x, 13.45), (x + r * math.sin(t), 13.45 + r * math.cos(t))]).buffer(.03), .33, .34, DARK, sides=False)
    # The bracket below: a cartouche with fruit hanging from it.
    m.relief(F, disc(x, 10.95, .62, 6), 0, .3)
    m.buds(F.at([[x - .6, 11.2], [x + .6, 11.2], [x, 10.95], [x - .5, 10.6], [x + .5, 10.6], [x, 11.45]], .3), (.22, .22, .2))
    m.block(F, x - .42, x + .42, 9.6, 10.3, 0, .12)
    m.buds(F.at([[x, 10.2], [x - .1, 9.95], [x + .1, 9.9], [x, 9.7]], .15), (.14, .16, .14))


def gate_pavilion(m, F, x, s, open_):
    """A gate under the arms of the city, and over it the stairs behind stone railings, which go down towards s; on top a window with a round gable."""
    z, half = .45, 3.67
    pw, ph = PASSAGE
    gate = box(x - pw / 2, 0, x + pw / 2, ph)
    m.block(F, x - pw / 2, x + pw / 2, 3.95, 4.05, z - .7, z - .55, GATE_GREEN)
    grille = box(x - pw / 2, 4.05, x + pw / 2, ph)
    iron = [grille.difference(grille.buffer(-.07)), *[box(x + d - .012, 4.05, x + d + .012, ph) for d in np.linspace(-1.1, 1.1, 9)]]
    m.relief(F, shapely.union_all(iron), z - .66, z - .6, GATE_GREEN, back=True)
    if open_:
        for w in (-1, 1):
            G = Frame((x + w * (pw / 2 - .02), .95, 0), (-w, 0, 0))
            m.relief(G, box(-.62, .05, .62, 3.92), -.0, .05, GATE_GREEN)
            m.relief(G, shapely.union_all([disc(d, y, .2, 4).difference(disc(d, y, .165, 4)) for d in (-.3, .3) for y in np.arange(1.6, 3.7, .42)]), .05, .07, GATE_GREEN)
    else:
        m.relief(F, gate.intersection(box(-99, 0, 99, 3.95)), z - .7, z - .62, GATE_GREEN, sides=False)
        m.relief(F, gate, z - .81, z - .80, DARK, sides=False)
        iron = [box(x - .03, 0, x + .03, 3.95)]
        for w in (-1, 1):
            c = x + w * pw / 4
            q = box(c - .55, .2, c + .55, 3.8)
            iron += [q.difference(q.buffer(-.05)), *[disc(c + d, y, .22, 4).difference(disc(c + d, y, .18, 4)) for d in (-.24, .24) for y in np.arange(.6, 3.7, .47)]]
        m.relief(F, shapely.union_all(iron), z - .62, z - .57, GATE_GREEN)
    # The wall below, in courses, with a frame around the gate.
    wall(m, F, z, box(x - half, -1.5, x + half, 8.3), [gate], .8)
    frame = box(x - pw / 2 - .38, 0, x + pw / 2 + .38, ph + .38)
    courses(m, F, x - half, x + half, 1.45, 7.6, [frame, box(x - 2.0, ph, x + 2.0, 7.6)], z, .62, .07)
    m.block(F, x - half - .04, x - pw / 2 - .38, -1.2, 1.4, z, z + .14)
    m.block(F, x + pw / 2 + .38, x + half + .04, -1.2, 1.4, z, z + .14)
    m.relief(F, frame.difference(gate), z, z + .05)
    m.ledge(F, x - 2.7, x + 2.7, ph + .45, .4, z, .5)
    FS.arms(m, F, x, 6.15, z + .1)
    m.ledge(F, x - half, x + half, 7.75, .6, z, .5)
    # The stairs.
    w, y0, y1 = 1.18, 8.45, 18.1
    hole = box(x - w, y0, x + w, y1)
    m.relief(F, hole.buffer(.6, join_style="mitre"), z - 1.3, z - 1.29, DARK, sides=False)
    for t in (-1, 1):                                           # its sides, and those of the pavilion where it stands forward
        m.block(F, *sorted((x + t * w, x + t * (w + .3))), y0 - .2, y1 + 1.2, z - 1.3, z - .3)
        m.block(F, *sorted((x + t * (half - .3), x + t * half)), -1.5, EAVE + .5, -1.0, z - .02)
    lines = [(12.05, 1.0), (16.75, 1.0)]                         # the middle of each railing, and how far it falls over the opening
    for y, fall in lines:
        at = lambda d, h: (x + d, y + h - s * fall * d / (2 * w))
        for h0, h1, o in ((-.62, -.40, .10), (.30, .50, .12)):
            m.relief(F, Polygon([at(-w, h0), at(w, h0), at(w, h1), at(-w, h1)]), z - .45, z + o, back=True)
        for d in np.linspace(-w + .16, w - .16, 9):
            a, b = at(d, -.40)[1], at(d, .30)[1]
            m.lathe(F.at([x + d, 0], z - .12), [(.06, a), (.09, a + (b - a) * .3), (.045, a + (b - a) * .65), (.07, b)], 6, STONE)
    posts = shapely.union_all([box(x + d - .11, y0, x + d + .11, y1) for d in (-.42, .42)])
    bars = [Polygon([(x - w, y + s * .5 - .1), (x + w, y - s * .5 - .1), (x + w, y - s * .5 + .1), (x - w, y + s * .5 + .1)]) for y in (10.0, 14.3)]
    gaps = shapely.union_all([Polygon([(x - w, y + s * .5 - .45), (x + w, y - s * .5 - .45), (x + w, y - s * .5 + .35), (x - w, y + s * .5 + .35)]) for y, _ in lines])
    m.relief(F, shapely.union_all([posts, *bars]).difference(gaps), z - .42, z - .15, back=True)
    top = EAVE + .5
    wall(m, F, z, box(x - half, 8.3, x + half, top), [hole], .9)
    for t in (-1, 1):
        chain(m, F, x + t * w, y0, 17.4, t, z, (.62, .40), .475, .06)
        chain(m, F, x + t * half, y0, 17.4, -t, z, (.62, .40), .475, .06)
        bricks_between(m, F, *sorted((x + t * (w + .72), x + t * (half - .72))), 8.95, 17.2, z)
        m.block(F, *sorted((x + t * (w + .05), x + t * (half + .08))), 17.55, 18.0, z, z + .12)
    for a, b in ((x - half, x - w), (x + w, x + half)):
        m.ledge(F, a - .1, b + .1, EAVE - .1, .75, z, .72)
    for h0, h1 in ((18.1, 18.28), (18.95, 19.15)):
        m.block(F, x - w, x + w, h0, h1, z - .4, z + .1)
    for d in np.linspace(-w + .16, w - .16, 9):
        m.lathe(F.at([x + d, 0], z - .12), [(.06, 18.28), (.09, 18.45), (.045, 18.75), (.07, 18.95)], 6, STONE)
    # The window on top.
    body = 1.95
    q = cross(m, F, x, 2.0, 19.3, 3.0, (.55,), z, count=2)
    wall(m, F, z, box(x - body, 18.6, x + body, 23.2), [q, box(x - w, 18.0, x + w, 19.2)], .6)
    m.relief(F, box(x - body, 18.6, x + body, 23.2), z - 4.4, z - 4.39, STONE)
    for t in (-1, 1):
        chain(m, F, x + t * 1.0, 19.3, 22.3, t, z, (.6, .45), .43)
        m.relief(F, Polygon([(x + t * body, 19.2), (x + t * (body + .95), 19.2), (x + t * (body + .8), 19.65), (x + t * (body + .3), 20.0), (x + t * (body + .12), 20.9), (x + t * body, 21.3)]), z - .5, z - .05, back=True)
        m.block(F, x + t * 3.05 - .5, x + t * 3.05 + .5, EAVE + .65, EAVE + 2.0, z - .9, z + .16)
        m.block(F, x + t * 3.05 - .62, x + t * 3.05 + .62, EAVE + 2.0, EAVE + 2.25, z - 1.0, z + .28)
        m.lathe(F.at([x + t * 3.05, 0], z - .35), [(.18, 20.6), (.4, 20.85), (.42, 21.2), (.2, 21.5), (.12, 21.75), (0, 21.9)], 9, STONE)
    m.ledge(F, x - body - .3, x + body + .3, 22.95, .55, z, .5)
    gable = segment(2 * body + .8, 1.65, 1.35, x, 23.5, 14)
    m.relief(F, gable, z - 4.4, z + .12)
    m.relief(F, gable.difference(segment(2 * body + .1, 1.3, 1.05, x, 23.5, 14)), z + .12, z + .5)
    m.lathe(F.at([x, 0], z + .1), [(.15, 23.4), (.42, 23.7), (.45, 24.3), (.3, 24.8), (.32, 25.2), (.1, 25.5), (0, 25.55)], 9, STONE)          # a head with a helmet
    m.buds(F.at([[x + d, 23.85 + .25 * (1 - abs(d))] for d in (-1.1, -.75, .75, 1.1)], z + .2), (.26, .2, .16))
    c = np.array(gable.exterior.coords)
    for a, b in zip(c[:-1], c[1:]):
        if min(a[1], b[1]) > 23.55:
            plane(m, F.at(np.array([a, b, b, a]) + [0, .04], np.array([z + .52, z + .52, z - 4.4, z - 4.4])), LEAD)


def front(m):
    F = Frame((0, 0, 0), (0, -1, 0))
    a, b = MIDDLE
    # The middle: the garage below, two floors of brick above.
    holes = [gateway(m, F, x) for x in BAYS]
    wall(m, F, 0, box(a, -1.5, b, 8.3), holes, .42)
    rings = [round_top(WIDE + .9, CROWN + .45, x, 0, 9).union(Polygon([(x - .3, 5), (x + .3, 5), (x + .42, 7.05), (x - .42, 7.05)])) for x in BAYS]
    courses(m, F, a, b, 1.45, 6.95, rings)
    for x0, x1 in zip((a, *[x + WIDE / 2 for x in BAYS]), (*[x - WIDE / 2 for x in BAYS], b)):
        m.block(F, x0, x1, -1.2, .35, 0, .16)
        m.block(F, x0, x1, .35, 1.25, 0, .10)
        m.block(F, x0, x1, 1.25, 1.45, 0, .17)
    m.block(F, a, b, 7.0, 7.12, 0, .1)
    lettering(m, "CASERNE DE SAPEURS POMPIERS DE LA VILLE DE PARIS", (a + b) / 2, 7.27, .012, .36, LEAD, F)
    m.ledge(F, a, b, 7.75, .6, 0, .45)
    ys = ((8.85, 3.75, 1.8, (.36, .72), True), (14.2, 2.55, 1.8, (.6,), False))
    brick_front(m, F, a, b, 8.3, 17.4, ys, BAYS, panels=False)
    for x in ((BAYS[0] + BAYS[1]) / 2, (BAYS[2] + BAYS[3]) / 2):
        panel(m, F, x, 10.7, .95, 1.9)
        panel(m, F, x, 15.6, .95, .95)
    clock(m, F, (BAYS[1] + BAYS[2]) / 2)
    for x in (a + .12, b - .12):
        m.lathe(F.at([x, 0], .16), [(.075, 0), (.075, 17.6)], 7, LEAD)
    wall(m, F, 0, box(a, 17.4, b, EAVE + .5), [], .4)
    cornice(m, F, a, b, EAVE)
    for x in BAYS:
        stone_dormer(m, F, x, EAVE + .75)
    for x, s in GATES:
        gate_pavilion(m, F, x, s, s > 0)
    # The wings, a little further back.
    G = F.moved(z=-.4)
    for x0, x1, inner in ((ENDS[0], GATES[0][0] - 3.67, 1), (GATES[1][0] + 3.67, ENDS[1], 0)):
        xs = [x0 + (x1 - x0) * t for t in (.27, .75)]
        holes = []
        for x in xs:
            holes += [cross(m, G, x, 1.7, 1.45, 2.25, (.68,), rail=True), cross(m, G, x, 1.7, 5.05, 2.0, ())]
            m.block(G, x - 1.1, x + 1.1, 4.8, 5.05, -.1, .14)
            m.block(G, x - 1.1, x + 1.1, 1.22, 1.45, -.1, .14)
        wall(m, G, 0, box(x0, -1.5, x1, 8.3), holes, .45)
        courses(m, G, x0, x1, 1.45, 7.6, [q.buffer(.02, join_style="mitre") for q in holes], row=.475, out=.03)
        for p, q in ((x0 + .5, xs[0] - 1.3), (xs[0] + 1.3, xs[1] - 1.3), (xs[1] + 1.3, x1 - .4)):
            if q - p > .4:
                bricks_between(m, G, p, q, 1.95, 7.4, .032)
        m.block(G, x0, x1, -1.2, 1.2, 0, .12)
        m.ledge(G, x0, x1, 7.75, .6, 0, .45)
        brick_front(m, G, x0, x1, 8.3, 17.4, ys, xs)
        wall(m, G, 0, box(x0, 17.4, x1, EAVE + .5), [], .4)
        cornice(m, G, x0, x1, EAVE)
        for x in xs:
            wood_dormer(m, G, x, EAVE + 1.3)


GARDENS = ((-24.6, -15.9), (19.6, 28.4))


def gardens(m):
    """The narrow gardens before the wings, behind a low wall with a railing."""
    F = Frame((0, 0, 0), (0, -1, 0))
    for a, b in GARDENS:
        m.block(F, a, b, -.5, .62, 3.2, 3.62)
        LV.flat(m, box(a, -3.62, b, -3.2), .62, STONE)
        m.block(Frame((0, -3.2, 0), (0, 1, 0)), -b, -a, -.5, .62, -.02, 0)
        end = a if a > 0 else b                                 # the end beside the gate
        for w in (-1, 1):
            m.block(Frame((end + w * .2, -1.8, 0), (w, 0, 0)), -1.82, 1.82, -.5, .62, -.2, 0)
        LV.flat(m, box(end - .2, -3.62, end + .2, .3), .62, STONE)
        for p, q in (((a, -3.41), (b, -3.41)), ((end, -3.41), (end, .2))):
            line = LineString([p, q])
            G, l = between(p, q)
            for y in (.72, 1.55):
                m.block(G, -l / 2, l / 2, y, y + .035, -.015, .015, GATE_GREEN)
                m.block(Frame(G.o, -G.n), -l / 2, l / 2, y, y + .035, -.015, .015, GATE_GREEN)
            for t in np.arange(.08, line.length, .16):
                c = line.interpolate(t)
                m.lathe((c.x, c.y, 0), [(.011, .62), (.011, 1.68), (.026, 1.72), (0, 1.84)], 4, GATE_GREEN)
        LV.flat(m, box(a, -3.2, b, .3), .10, FS.VINE)


def yard_side(m):
    """The back, on the yard: the same, plainer."""
    F = Frame((0, DEEP, 0), (0, 1, 0))
    holes = []
    for x in BAYS:
        q = round_top(2.4, 4.9, -x, .0, 8)
        holes.append(q)
        m.relief(F, q, -.4, -.36, GATE_GREEN, sides=False)
        m.relief(F, shapely.union_all([box(-x + d - .42, y, -x + d + .42, y + .55) for d in (-.55, .55) for y in (1.5, 2.15, 2.8)]).union(q.buffer(-.18).intersection(box(-99, 3.75, 99, 9))), -.36, -.355, GLASS, sides=False)
        m.relief(F, round_top(3.0, 5.2, -x, 0, 8).difference(q), 0, .06)
    ways = [box(-x - PASSAGE[0] / 2, 0, -x + PASSAGE[0] / 2, PASSAGE[1]) for x, _ in GATES]
    m.relief(F, ways[1], -.6, -.55, GATE_GREEN, sides=False)
    x0, x1 = -ENDS[1], -ENDS[0]
    more = []
    for t in (.27, .75):
        for a, b in ((ENDS[0], GATES[0][0] - 3.67), (GATES[1][0] + 3.67, ENDS[1])):
            more += [FS.window(m, F, -(a + (b - a) * t), 1.5, y, h, key=False) for y, h in ((1.3, 2.3), (5.0, 2.0))]
    wall(m, F, 0, box(x0, -1.5, x1, 8.3), [*holes, *ways, *more], .45)
    courses(m, F, x0, x1, .9, 7.6, [round_top(3.0, 5.2, -x, 0, 8) for x in BAYS] + [w.buffer(.2, join_style="mitre") for w in ways] + [w.buffer(.1) for w in more])
    m.ledge(F, x0, x1, 7.75, .6, 0, .35)
    xs = sorted([-x for x in BAYS] + [-x for x, _ in GATES] + [-(a + (b - a) * t) for a, b in ((ENDS[0], GATES[0][0] - 3.67), (GATES[1][0] + 3.67, ENDS[1])) for t in (.27, .75)])
    brick_front(m, F, x0, x1, 8.3, 17.4, ((8.85, 3.0, 1.35, (), True), (14.2, 2.3, 1.35, (), False)), xs, panels=False)
    wall(m, F, 0, box(x0, 17.4, x1, EAVE + .5), [], .4)
    cornice(m, F, x0, x1, EAVE, teeth=False)
    for x in xs[1::2]:
        wood_dormer(m, F, x, EAVE + 1.2)


def passage(m):
    """The way through the left pavilion into the yard."""
    x, w, h = GATES[0][0], PASSAGE[0] / 2 + .02, PASSAGE[1]
    for s in (-1, 1):
        G = Frame((x + s * w, DEEP / 2, 0), (-s, 0, 0))
        m.relief(G, box(-DEEP / 2 + .3, -.6, DEEP / 2 - .3, h + .02), 0, 0, PAINT, sides=False)
        m.block(G, -DEEP / 2 + 2.6, DEEP / 2 - 2.6, 0, 1.2, 0, .03, STONE)
    m.quads([[(x - w, .3, h), (x + w, .3, h), (x + w, DEEP - .3, h), (x - w, DEEP - .3, h)]], [(0, 0, -1)], PAINT)
    for v in (4.0, 11.0):
        m.lathe((x, v, 0), [(0, h - .32), (.16, h - .25), (.18, h - .1), (.05, h)], 10, PAINT)


# What stood on rue Lamarck: along the street from its corner with the houses in the west, in Lambert 93.
LAMARCK = ((651041.6, 6865859.25), (651090.4, 6865848.6))
SHED = (9.0, 41.5)
WEST = 5.0                                  # the middle of the arched gate
STREET = 1.75                               # how far rue Lamarck lies above the yard there


def shed(m):
    """The open shed on the yard, its back against rue Lamarck, and the gate beside it, at the height of that street."""
    a, b = np.array(local(*LAMARCK))
    F, l = between(a, b)                                        # seen from the street
    if F.n @ [0, 1, 0] < 0:
        F, l = between(b, a)
    way = 1 if F.at([l / 2, 0], 0.0) @ [*(b - a), 0] > F.at([-l / 2, 0], 0.0) @ [*(b - a), 0] else -1
    X = lambda t: (t - l / 2) * way                             # from metres along the street
    B = Frame(F.o - F.n * .5, -F.n)                             # the same wall seen from the yard; its x runs the other way
    s0, s1 = sorted((X(SHED[0]), X(SHED[1])))
    e0, e1 = sorted((X(SHED[1]), X(l)))
    w0, w1 = sorted((X(0), X(SHED[0])))
    g = X(WEST)
    # The wall on the street, with blind panels of brick.
    for G, x0, x1 in ((F, s0, s1), (B, -s1, -s0)):
        wall(m, G, 0, box(x0, -1.5, x1, 6.4), [], .25)
        for x in np.arange(x0 + .5, x1 - 2.5, 3.2):
            m.block(G, x, x + 2.7, STREET + .9 if G is F else .6, 5.6, 0, .012, BRICK)
        m.ledge(G, x0, x1, 6.0, .4, 0, .25)
    for G, x0, x1 in ((F, e0, e1), (B, -e1, -e0)):
        wall(m, G, 0, box(x0, -1.5, x1, STREET + 2.9), [], .25, BRICK)
        m.block(G, x0, x1, STREET + 2.9, STREET + 3.15, -.27, .08)
    LV.flat(m, Polygon([F.at([x, 0], z)[:2] for x, z in ((e0, .08), (e1, .08), (e1, -.58), (e0, -.58))]), STREET + 3.15, STONE)
    deep = 8.2
    n = 6
    step = (s1 - s0) / n
    for i in range(n + 1):                                      # iron posts towards the yard
        c = F.at([s0 + .15 + i * (s1 - s0 - .3) / n, 0], -deep)
        m.lathe(c, [(.22, -.6), (.22, .5), (.12, .6), (.10, 4.4), (.2, 4.6), (.2, 4.75)], 8, IRON)
    P = F.moved(z=-deep)
    for y in (4.7, 5.75):
        m.relief(P, box(s0, y, s1, y + .14), -.08, .08, IRON, back=True)
    line = []
    for i in range(int((s1 - s0) / 1.1)):
        x = s0 + i * (s1 - s0) / int((s1 - s0) / 1.1)
        d = (s1 - s0) / int((s1 - s0) / 1.1)
        line += [LineString([(x, 4.8), (x + d, 5.8)]).buffer(.035), LineString([(x, 5.8), (x + d, 4.8)]).buffer(.035)]
    m.relief(P, shapely.union_all(line), -.03, .03, IRON, back=True)
    c = lambda x, z, y: (*F.at([x, 0], z)[:2], y)
    ridge = 7.9
    for z, y in ((.35, 6.35), (-deep - .7, 5.75)):
        q = [c(s0 - .3, z, y), c(s1 + .3, z, y), c(s1 + .3, -deep / 2, ridge), c(s0 - .3, -deep / 2, ridge)]
        plane(m, q, SLATE)
        n_ = np.cross(np.subtract(q[1], q[0]), np.subtract(q[2], q[0]))
        n_ = n_ / np.linalg.norm(n_) * (-1 if n_[2] > 0 else 1)
        m.quads([np.array(q) - [0, 0, .05]], [n_], WOOD)
    for x, s in ((s0, -1), (s1, 1)):
        G = Frame(F.at([x, 0], 0.0), F.r * s)
        k = 1 if G.r @ F.n > 0 else -1
        m.relief(G, Polygon([(k * z, y) for z, y in ((.0, 6.2), (-deep, 5.9), (-deep / 2, ridge - .1))]).buffer(0), -.1, .0, PAINT, back=True)
    # The gate: an arch between piers, under a round gable with a ball.
    for G, x, top, z0 in ((F, g, STREET, 0.0), (B, -g, STREET, 0.0)):
        hole = round_top(2.9, 4.6, x, top, 8)
        body = box(x - 2.7, -1.5, x + 2.7, top + 6.2)
        wall(m, G, .25, body, [hole], .5)
        courses(m, G, x - 2.7, x + 2.7, top + .6, top + 5.3, [round_top(3.5, 4.9, x, top, 8)], .25, .55, .06)
        m.relief(G, round_top(3.5, 4.9, x, top, 8).difference(hole).intersection(box(-99, top, 99, 99)), .25, .36)
        m.ledge(G, x - 2.9, x + 2.9, top + 5.5, .5, .25, .4)
        gable = segment(5.9, 1.5, 1.45, x, top + 6.1, 12)
        m.relief(G, gable, .0, .45)
        m.relief(G, gable.difference(segment(5.0, 1.1, 1.05, x, top + 6.1, 12)), .45, .7)
        for s in (-1, 1):
            m.lathe(G.at([x + s * 2.2, 0], .62), [(.26, top), (.26, top + .3), (.21, top + .4), (.19, top + 3.2), (.28, top + 3.4), (.28, top + 3.55)], 10, STONE)
        m.relief(G, hole.intersection(box(-99, top, 99, top + 3.1)), .0, .03, GATE_GREEN, sides=False)
        m.relief(G, shapely.union_all([box(x + d - .014, top + 3.1, x + d + .014, top + 9) for d in np.arange(-1.4, 1.5, .2)]).intersection(hole), .0, .03, GATE_GREEN)
        gab = np.array(gable.exterior.coords)
        for p, q in zip(gab[:-1], gab[1:]):
            if min(p[1], q[1]) > top + 6.15:
                plane(m, G.at(np.array([p, q, q, p]) + [0, .03], np.array([.72, .72, -.3, -.3])), LEAD)
    m.lathe(F.at([g, 0], -.25), [(.45, STREET + 7.4), (.45, STREET + 7.8), (.2, STREET + 7.95), (.25, STREET + 8.1), (.55, STREET + 8.4), (.6, STREET + 8.7), (.4, STREET + 9.1), (0, STREET + 9.2)], 12, STONE)
    for x0, x1 in ((w0, g - 2.7), (g + 2.7, w1)):
        if x1 - x0 > .3:
            for G, p, q in ((F, x0, x1), (B, -x1, -x0)):
                wall(m, G, 0, box(p, -1.5, q, STREET + 3.2), [], .25)
                m.block(G, p, q, STREET + 3.2, STREET + 3.4, -.27, .08)


def small_pavilions(m, plans):
    """The three on rue Eugene-Carriere, on a common ground floor, with railings over the parts between them."""
    order = [plans.get(k) for k in ("0000000245180731", "0000000000151656", "0000000245181165")]
    out = []
    a = math.radians(PLACE[2])
    street = np.array([math.cos(a), -math.sin(a)])               # the east
    for k, (shape, base) in enumerate(zip(order, (2.9, 2.6, 2.3))):
        if shape is None:
            continue
        top = base + (14.2 if k == 1 else 13.4)
        shape = shapely.geometry.polygon.orient(shapely.get_parts(shape)[np.argmax(shapely.area(shapely.get_parts(shape)))].simplify(1.2), 1.0)
        out.append(shape)
        c = np.array(shape.exterior.coords)
        for p, q in zip(c[:-1], c[1:]):
            F, l = between(p, q)
            F = F.moved(y=base)
            if l < .5:
                continue
            face = F.n[:2] @ street > .8
            n = max(int(round(l / 3.0)), 1) if l > 3 else 0
            if k != 1 and abs(F.n[:2] @ street) < .4 and (F.n[:2] @ (np.array(shape.centroid.coords[0]) - np.array(order[1].centroid.coords[0]) if order[1] is not None else 0) > 0):
                wall(m, F, 0, box(-l / 2, -3, l / 2, top - base), [], .3)            # against the neighbour
                continue
            xs = [-l / 2 + (i + .5) * l / n for i in range(n)]
            holes = [cross(m, F, x, 1.15, 1.2, 2.4, (), rail=True, count=0) for x in xs]
            wall(m, F, 0, box(-l / 2, -3, l / 2, 4.8), holes, .4)
            for i in range(n - 1):
                bricks_between(m, F, xs[i] + .85, xs[i + 1] - .85, 1.2, 4.0)
            m.ledge(F, -l / 2, l / 2, 4.45, .45, 0, .3)
            brick_front(m, F, -l / 2, l / 2, 4.8, top - base - .7, ((5.5, 2.5, 1.15, (), True), (9.4, 2.1, 1.15, (), True)), xs if face or n < 5 else xs[::2])
            wall(m, F, 0, box(-l / 2, top - base - .7, l / 2, top - base + .4), [], .3)
            cornice(m, F, -l / 2 - .3, l / 2 + .3, top - base, teeth=k == 1, small=True)
            if face:
                for i, x in enumerate(xs):
                    wood_dormer(m, F, x, top - base + .7, -.7)
        LV.roof(m, shape, [(.3, top + .3), (1.7, top + 3.2), (4.0, top + 4.0)], top)
        x, y = shape.centroid.coords[0]
        for d in (-2.2, 2.2):
            chimney(m, x + d, y + d * .4, top + 2.5, top + 6.0, 1.3)
    # The parts between them.
    for p, q, base in (((651114.9, 6865873.4), (651115.2, 6865880.7), 2.75), ((651116.0, 6865890.6), (651117.0, 6865897.4), 2.45)):
        p, q = np.array(local(p, q))
        F, l = between(p, q)
        F = F.moved(y=base)
        B = Frame(F.at([0, 0], -5.0), -F.n)
        for G in (F, B):
            holes = [cross(m, G, x, 1.0, 1.2, 2.4, (), rail=True, count=0) for x in (-l / 4, l / 4)]
            wall(m, G, 0, box(-l / 2, -3.4, l / 2, 4.8), holes, .4)
            bricks_between(m, G, -l / 4 + .8, l / 4 - .8, 1.2, 4.0)
            m.ledge(G, -l / 2, l / 2, 4.45, .45, 0, .3)
        m.rail(F, -l / 2, l / 2, 4.95, 1.0)
        shape = Polygon([F.at([x, 0], z)[:2] for x, z in ((-l / 2, 0), (l / 2, 0), (l / 2, -5.0), (-l / 2, -5.0))])
        LV.flat(m, shape, base + 4.9, LEAD)
        out.append(shape)
    return out


def caserne_montmartre(m, plans):
    front(m)
    gardens(m)
    yard_side(m)
    passage(m)
    FS.garage(m, ROOM, BAYS, arch, CEILING, (-3.4, 1.62, 6.62), (-3.4, 6.62), (1.62, 11.6), 8.6, GATE_GREEN)
    a, b = MIDDLE
    mansard(m, a - .4, b + .4, .25, DEEP - .2, EAVE + .5, (2.2, 25.0), 26.8)
    for x, _ in GATES:
        mansard(m, x - 3.3, x + 3.3, -.1, DEEP - .2, EAVE + .5, (2.1, 24.2), 25.6)
    for x0, x1 in ((ENDS[0], GATES[0][0] - 3.4), (GATES[1][0] + 3.4, ENDS[1])):
        mansard(m, x0, x1, .65, DEEP - .2, EAVE + .5, (2.0, 22.4), 24.1)
    for u, v, top in ((a - .5, 4.6, 30.0), (b + .5, 4.6, 30.0), (a - .5, 11, 28.5), (b + .5, 11, 28.5), (ENDS[0] + .5, 7.5, 27.0), (ENDS[1] - .5, 7.5, 27.0), (1.6, 7.4, 29.0)):
        chimney(m, u, v, 21.0, top, 1.0 if abs(u) > 2 else 2.2, 2.2 if abs(u) > 2 else .9)
    for u, way in ((ENDS[0], -1), (ENDS[1], 1)):                # the ends, above the houses beside them
        G = Frame((u, 0, 0), (way, 0, 0))
        m.relief(G, box(.4, -1.5, DEEP, EAVE + .6) if way > 0 else box(-DEEP, -1.5, -.4, EAVE + .6), -.3, 0, STONE, sides=False)
    shed(m)
    small = small_pavilions(m, plans)
    x, w = GATES[0][0], PASSAGE[0] / 2
    room = shapely.union_all([box(*ROOM), *[box(c - WIDE / 2, -3, c + WIDE / 2, 2) for c in BAYS], box(x - w, -3, x + w, DEEP + 3)])
    solid = shapely.union_all([box(ENDS[0], .4, ENDS[1], DEEP), box(*[MIDDLE[0], 0, MIDDLE[1], 2]), *[box(c - 3.67, -.45, c + 3.67, 2) for c, _ in GATES]]).difference(room)
    return shapely.union_all([solid, *[g.buffer(.02) for g in small]])


# --- All of them --------------------------------------------------------------------------------------------------------------

PLACES = {"caserne_montmartre": PLACE}

YARD = Polygon([(-24.6, DEEP - .1), (29.9, DEEP - .1), (29.9, 21), (24, 30), (15, 39), (6, 48), (-2, 50), (-8, 50.5), (-11.4, 47), (-25.4, 27.5), (-24.6, 18.6)])          # the survey has a lawn there
FS.register("caserne_montmartre", PLACE, shapely.union_all([box(ROOM[0], -.02, ROOM[2], ROOM[3] + .1), box(GATES[0][0] - PASSAGE[0] / 2 - .1, -.45, GATES[0][0] + PASSAGE[0] / 2 + .1, DEEP), YARD]),
    [[(BAYS[0] - 1.5, -.1), (BAYS[3] + 1.5, -.1)], [(GATES[0][0] - 1.2, -.5), (GATES[0][0] + 1.2, -.5)]],
    [[(a, -3.41), (b, -3.41), (b, .4), (a, .4), (a, -3.41)] for a, b in GARDENS])


def walks(name):
    """What stops a car or a person besides the houses. Quads in Lambert 93."""
    q = [[(x - WIDE / 2, v, CROWN - .6), (x + WIDE / 2, v, CROWN - .6), (x + WIDE / 2, v, 15.0), (x - WIDE / 2, v, 15.0)] for x in BAYS for v in (0.0, ROOM[1])]
    u0, v0, u1, v1 = ROOM
    q.append([(u0, v0 - .75, CEILING), (u1, v0 - .75, CEILING), (u1, v1, CEILING), (u0, v1, CEILING)])
    x, w, h = GATES[0][0], PASSAGE[0] / 2, PASSAGE[1]
    q += [[(x - w, v, h - .7), (x + w, v, h - .7), (x + w, v, 15.0), (x - w, v, 15.0)] for v in (-.45, DEEP)] + [[(x - w, -.45, h), (x + w, -.45, h), (x + w, DEEP, h), (x - w, DEEP, h)]]
    lines = [(p, r, -1.0, 1.7) for a, b in GARDENS for p, r in (((a, -3.55), (b, -3.55)), (((a if a > 0 else b), -3.55), ((a if a > 0 else b), .4)))]
    a, b = np.array(local(*LAMARCK))
    n = np.array([-(b - a)[1], (b - a)[0]]) / np.linalg.norm(b - a)
    n = n if n[1] > 0 else -n
    lines += [(tuple(a - n * d), tuple(b - n * d), -1.5, 6.3) for d in (0, .5)]
    d = (b - a) / np.linalg.norm(b - a)
    for i in range(7):                                          # the posts of the shed
        c = a + d * (SHED[0] + .15 + i * (SHED[1] - SHED[0] - .3) / 6) - n * 8.2
        lines += [(tuple(c - e * .15), tuple(c + e * .15), -1.0, 4.7) for e in (d, n)]
    q += [[(*a, lo), (*b, lo), (*b, hi), (*a, hi)] for a, b, lo, hi in lines]
    x, y, angle, ground, _ = PLACES[name]
    c, s = math.cos(math.radians(angle)), math.sin(math.radians(angle))
    return np.array(q, float) @ np.array([[c, s, 0], [-s, c, 0], [0, 0, 1]]) + [x, y, ground]


def build(name, homes, survey, part=0):
    return placed(PLACES[name], globals()[name], homes, survey, part)
