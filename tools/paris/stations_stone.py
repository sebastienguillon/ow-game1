"""Fire stations of stone, for bake.py. The tools and the garage come from fire_stations.py and stations_brick.py.

Chaligny (26 rue de Chaligny, 12th): Antoine Roty's face over the door, 1883 to 1885. A tall pavilion looks over the corner of boulevard Diderot, with sentry boxes before it, and long wings follow both
streets. The engines leave straight through eight gateways on rue de Chaligny: four of them stand open, the other four are closed. The tower for the exercises stands in the north, a long shed closes the
yard. Measured in the street survey, the laser scan, postcards, a photo of the yard from 1902, the aerial view of 1965 and photos of 2013 to 2023.

Colombier (11 rue du Vieux-Colombier, 6th): a convent's house of 1768 with firemen in it since 1813. A smooth front with a trophy over the door, three gateways, a long wing and the old chapel at the yard behind
it, whose gate on rue Madame stands open. Measured in the street survey, the laser scan, engravings of 1885, a postcard and photos of 2012 to 2024.
Local coordinates as in fire_stations.py: u along the street to the right of whoever looks at the front, v away from the street, z up from the floor of the garage.
"""
import math

import numpy as np
import shapely
from shapely.geometry import LineString, Point, Polygon, box

import fire_stations as FS
import louvre as LV
from churches import BLUE, SLATE, between, plane, round_top
from fire_stations import chimney, segment, window
from louvre import PAINT
from monuments import lettering
from monuments_east import BRICK
from notre_dame import DARK, GLASS, IRON, LEAD, STONE, WOOD, Frame, disc, wall
from palaces import placed
from stations_brick import chain, cross


# --- Tools --------------------------------------------------------------------------------------------------------------------

def rect(x0, x1, y0, y1):
    """Like box, but in the order of Model.block."""
    return box(x0, y0, x1, y1)


def fan(m, F, x, w, low, rise, top, z=0.0, n=7, out=.08, spread=.18):
    """The stones over a flat arch, up to a level line; the middle one stands out."""
    r = (w * w / 4 + rise * rise) / (2 * rise) if rise else 0
    bend = lambda t: low + (math.sqrt(max(r * r - (t * w / 2) ** 2, 0)) - (r - rise) if rise else 0)
    for i in range(n):
        p, q = -1 + 2 * i / n, -1 + 2 * (i + 1) / n
        k = i == n // 2
        g = lambda t, s: (x + t * (w / 2 + spread * s) + (.012 if t == p else -.012), (bend(t) if s == 0 else top))
        m.relief(F, Polygon([g(p, 0), g(q, 0), g(q, 1), g(p, 1)]), z - .01, z + out + (.07 if k and out > .05 else 0))


def panes(m, F, x0, x1, y0, y1, across, up, z, bar=.045, finish=BLUE):
    """A light with its bars."""
    q = box(x0, y0, x1, y1)
    m.relief(F, q, z, z + .005, GLASS, sides=False)
    bars = [q.difference(q.buffer(-bar, join_style="mitre"))]
    bars += [box(x0 + (x1 - x0) * i / across - bar / 2, y0, x0 + (x1 - x0) * i / across + bar / 2, y1) for i in range(1, across)]
    bars += [box(x0, y0 + (y1 - y0) * i / up - bar / 2, x1, y0 + (y1 - y0) * i / up + bar / 2) for i in range(1, up)]
    m.relief(F, shapely.union_all(bars), z + .005, z + .03, finish)


GW, GH, GR = 2.8, 4.9, .33                 # a gateway: how wide, how high, how far its arch rises


def gate(m, F, x, open_, z=0.0, finish=BLUE):
    """A gateway with four tall leaves, shut or folded back inside. Returns the hole."""
    hole = segment(GW, GH, GR, x, 0, 8)
    leaf = GW / 4
    if not open_:
        m.relief(F, hole, z - .52, z - .50, finish, sides=False)
        for i in range(4):
            c = x - GW / 2 + (i + .5) * leaf
            panes(m, F, c - leaf / 2 + .09, c + leaf / 2 - .09, 2.45, GH - GR - .12 + (.18 if i in (1, 2) else 0), 1, 4, z - .50, .035, finish)
            for a, b in ((.18, 1.05), (1.2, 2.05), (2.13, 2.33)):
                q = box(c - leaf / 2 + .1, a, c + leaf / 2 - .1, b)
                m.relief(F, q.difference(q.buffer(-.045, join_style="mitre")), z - .5, z - .475, finish)
            if i:
                m.block(F, c - leaf / 2 - .02, c - leaf / 2 + .02, .03, GH - .1, z - .5, z - .465, finish)
        return hole
    for s in (-1, 1):
        for k in (0, 1):
            G = Frame((*F.at([x + s * (GW / 2 + .10 + k * .07), 0], z - .80 - leaf / 2 - .02)[:2], 0), -s * F.r)
            m.relief(G, box(-leaf / 2 + .02, .03, leaf / 2 - .02, GH - GR + .02), -.05, 0, finish, back=True)
            if k == 0:
                panes(m, G, -.24, .24, 2.45, GH - GR - .12, 1, 4, 0, .035, finish)
                for a, b in ((.18, 1.05), (1.2, 2.05), (2.13, 2.33)):
                    q = box(-.24, a, .24, b)
                    m.relief(G, q.difference(q.buffer(-.045, join_style="mitre")), 0, .022, finish)
    return hole


def ground_floor(m, F, x0, x1, gates=(), opened=(), lights=(), z=0.0, words=()):
    """The ground floor along the streets: gateways and windows under flat arches, a foot with a heavy sill between them, a moulding on top, up to 6.9 m."""
    holes = [gate(m, F, x, x in opened, z) for x in gates]
    for x in lights:
        holes.append(window(m, F, x, 1.3, 2.08, 2.75, .2, z, 2, sill=False, key=False))
        m.relief(F, shapely.union_all([box(x + d - .012, 2.1, x + d + .012, 4.7) for d in np.arange(-.52, .53, .13)]), z - .16, z - .14, IRON)
    wall(m, F, z, box(x0, -1.5, x1, 6.7), holes, .55)
    spans = sorted([(x - GW / 2, x + GW / 2) for x in gates])
    ends = [x0, *[v for s in spans for v in s], x1]
    for a, b in zip(ends[::2], ends[1::2]):
        if b - a > .1:
            m.block(F, a, b, -1.2, .75, z, z + .10)
            m.block(F, a, b, .75, 1.68, z, z + .06)
            m.block(F, a, b, 1.68, 1.76, z, z + .1)
            m.block(F, a, b, 1.76, 2.04, z, z + .17)
    for x in gates:
        fan(m, F, x, GW, GH - GR, GR, 5.58, z)
        for s in (-1, 1):
            m.relief(F, rect(*sorted((x + s * GW / 2, x + s * (GW / 2 + .34))), 2.04, GH - GR), z - .01, z + .05)
    for x in lights:
        fan(m, F, x, 1.3, 4.63, .2, 5.58, z, 5)
        for s in (-1, 1):
            chain(m, F, x + s * .65, 2.04, 4.6, s, z, (.44, .30), .5)
    taken = sorted([(x - GW / 2 - .2, x + GW / 2 + .2) for x in gates] + [(x - .85, x + .85) for x in lights])
    ends = [x0, *[v for s in taken for v in s], x1]
    for a, b in zip(ends[::2], ends[1::2]):
        if b - a > .1:
            m.block(F, a, b, 5.22, 5.30, z, z + .05)
            m.block(F, a, b, 5.30, 5.55, z, z + .10)
    m.ledge(F, x0, x1, 5.62, .36, z, .26)
    m.block(F, x0, x1, 6.68, 6.92, z - .1, z + .12)
    for text, x in words:
        for i, line in enumerate(text):
            lettering(m, line, x, 6.36 - i * .27, z + .012, .17, DARK, F)
    return holes


def tall_front(m, F, x0, x1, bays, z=0.0, corners=(True, True), yard=False):
    """Two floors above it, up to the cornice at 15.2 m."""
    holes = []
    for x in bays:
        holes += [window(m, F, x, 1.35, 6.95, 2.55, 0, z, 2, sill=False, key=False), window(m, F, x, 1.3, 10.95, 2.4, .2, z, 2, sill=False, key=False)]
        for s in (-1, 1):
            chain(m, F, x + s * .67, 6.95, 9.4, s, z, (.42, .30), .41)
            chain(m, F, x + s * .65, 10.95, 13.1, s, z, (.42, .30), .43)
        m.relief(F, Polygon([(x - .17, 9.5), (x + .17, 9.5), (x + .25, 10.0), (x - .25, 10.0)]), z, z + .14)
        fan(m, F, x, 1.3, 13.15, .2, 13.85, z, 5)
        if not yard:
            m.ledge(F, x - 1.05, x + 1.05, 10.0, .28, z, .32)
            for s in (-1, 1):
                m.block(F, x + s * .86 - .1, x + s * .86 + .1, 9.6, 10.0, z, z + .2)
        m.block(F, x - .95, x + .95, 10.72, 10.95, z - .1, z + .16)
    for a, b in zip(bays[:-1], bays[1:]):                       # the ends of the iron ties, in the shape of a plant
        if b - a > 2.8:
            c = (a + b) / 2
            m.relief(F, box(c - .38, 9.95, c + .38, 10.75), z, z + .03)
            m.relief(F, shapely.union_all([box(c - .035, 10.02, c + .035, 10.68), *[disc(c + s * .15, y, .13, 5).difference(disc(c + s * .15, y, .085, 5)) for s in (-1, 1) for y in (10.18, 10.5)]]), z + .03, z + .07, BLUE)
    for x, s, on in ((x0, 1, corners[0]), (x1, -1, corners[1])):
        if on:
            chain(m, F, x, 6.95, 13.9, s, z, (.75, .55), .5, .08)
    wall(m, F, z, box(x0, 6.7, x1, 15.3), holes, .4)
    m.block(F, x0, x1, 13.92, 14.05, z, z + .08)
    for i in range(max(int((x1 - x0) / .42), 1)):
        x = x0 + (i + .5) * (x1 - x0) / max(int((x1 - x0) / .42), 1)
        m.block(F, x - .10, x + .10, 14.42, 14.6, z, z + .14)
    for a in [x0 + .35, *[(p + q) / 2 for p, q in zip(bays[:-1], bays[1:])], x1 - .35]:
        for d in (-.16, .16):
            m.relief(F.cut(a + d), Polygon([(z, 13.95), (z + .12, 14.0), (z + .2, 14.3), (z + .42, 14.5), (z + .42, 14.72), (z, 14.72)]), -.08, .08)
        m.relief(F, disc(a, 15.3, .32, 6).intersection(box(-999, 15.25, 999, 99)), z + .2, z + .45, back=True)
    m.ledge(F, x0 - .05, x1 + .05, 14.7, .55, z, .55)


def low_front(m, F, x0, x1, pairs=(), singles=(), z=0.0, corners=(True, True)):
    """One floor above the ground floor, up to the cornice at 11 m; pairs: windows with a post of stone in the middle."""
    holes = []
    for x in pairs:
        holes.append(cross(m, F, x, 2.2, 6.95, 2.6, (), z))
        for s in (-1, 1):
            chain(m, F, x + s * 1.1, 6.95, 9.5, s, z, (.42, .28), .42)
    for x in singles:
        holes.append(window(m, F, x, 1.2, 6.95, 2.6, 0, z, 2, sill=False, key=False))
        for s in (-1, 1):
            chain(m, F, x + s * .6, 6.95, 9.5, s, z, (.42, .28), .42)
    for x, w in [*[(x, 2.2) for x in pairs], *[(x, 1.2) for x in singles]]:
        m.block(F, x - w / 2, x + w / 2, 9.62, 9.95, z, z + .06)
        m.ledge(F, x - w / 2 - .45, x + w / 2 + .45, 9.95, .25, z, .28)
    for a, b in zip(pairs[:-1], pairs[1:]):
        c = (a + b) / 2
        m.relief(F, box(c - .38, 9.0, c + .38, 9.8), z, z + .03)
        m.relief(F, shapely.union_all([box(c - .035, 9.07, c + .035, 9.73), *[disc(c + s * .15, y, .13, 5).difference(disc(c + s * .15, y, .085, 5)) for s in (-1, 1) for y in (9.23, 9.55)]]), z + .03, z + .07, BLUE)
    for x, s, on in ((x0, 1, corners[0]), (x1, -1, corners[1])):
        if on:
            chain(m, F, x, 6.95, 10.3, s, z, (.75, .55), .47, .07)
    wall(m, F, z, box(x0, 6.7, x1, 11.0), holes, .4)
    m.block(F, x0, x1, 10.35, 10.45, z, z + .06)
    m.ledge(F, x0, x1, 10.6, .45, z, .38)


def hip(m, a, b, half, eave, ridge, over=.35, finish=SLATE):
    """A roof over the line a-b between two walls at a distance of half on either side, sloping at both ends too."""
    a, b = np.array(a, float), np.array(b, float)
    d = (b - a) / np.linalg.norm(b - a)
    n = np.array([-d[1], d[0]])
    w = half + over
    A, B = a - d * over, b + d * over
    p, q = (*(A + d * w), ridge), (*(B - d * w), ridge)
    e = [(*(A - n * w), eave), (*(B - n * w), eave), (*(B + n * w), eave), (*(A + n * w), eave)]
    plane(m, [e[0], e[1], q, p], finish)
    plane(m, [e[2], e[3], p, q], finish)
    plane(m, [e[3], e[0], p], finish)
    plane(m, [e[1], e[2], q], finish)
    return p, q


def stack(m, c, d, wide, low, top, thick=.75):
    """A broad chimney of brick with stone at its corners, across the ridge; d: its long direction."""
    c, d = np.array(c, float), np.array(d, float)
    n = np.array([-d[1], d[0]])
    corners = [c - d * wide / 2 - n * thick / 2, c + d * wide / 2 - n * thick / 2, c + d * wide / 2 + n * thick / 2, c - d * wide / 2 + n * thick / 2]
    for p, q in zip(corners, corners[1:] + corners[:1]):
        F, l = between(p, q)
        m.block(F, -l / 2, l / 2, low, top - .3, -.02, 0, BRICK)
        for s in (-1, 1):
            m.block(F, *sorted((s * l / 2, s * (l / 2 - .22))), low, top - .3, 0, .03)
        for y0, y1, o in ((top - .5, top - .3, .08), (top - .3, top - .12, .16), (top - .12, top, .22)):
            m.block(F, -l / 2 - o, l / 2 + o, y0, y1, -.05, o)
    LV.flat(m, Polygon(corners).buffer(.22, join_style="mitre"), top, STONE)
    k = max(int(wide / .5), 1)
    for i in range(k):
        p = c + d * ((i + .5) / k - .5) * wide * .9
        m.lathe((*p, 0), [(.13, top), (.11, top + .5), (.09, top + .5)], 6, LV.CLAY)


def torch(m, at, y, k=1.0):
    """An urn with flames, or a helmet: what stands on the corners of the roofs."""
    m.lathe(at, [(.28 * k, y), (.16 * k, y + .15 * k), (.40 * k, y + .45 * k), (.42 * k, y + .75 * k), (.24 * k, y + 1.0 * k), (.10 * k, y + 1.3 * k), (0, y + 1.4 * k)], 9, STONE)


# --- Caserne de Chaligny ------------------------------------------------------------------------------------------------------

CHALIGNY = (654796.897, 6861015.055, -97.327, 37.0, ("0000000240742643",))
BAYS = (6.84, 10.99, 15.15, 19.31)          # the gateways that stand open
SHUT = (-29.69, -24.72, -19.58, -14.84)
ROOM = (4.75, .75, 22.9, 9.9)
CEILING = 6.1
WING = (-17.2, 24.0, 10.6)                  # the high wing on rue de Chaligny: from, to, how deep
EAVE = 15.2


def at(u, v):
    """From the axes the survey was measured in (the first draft of the front line, 0.85 degrees off) to those of the front."""
    d = .0148
    return u + (v - .40) * -d, (v - .40) + u * d


NOSE = at(38.45, 6.87)                      # the middle of the pavilion's front
LOOKS = np.array([math.cos(math.radians(-36.63 + .848)), math.sin(math.radians(-36.63 + .848))])                  # where it looks
HALF, BACK = 6.43, 13.2


def pavilion_plan():
    r = np.array([-LOOKS[1], LOOKS[0]])
    c = np.array(NOSE)
    return Polygon([c - r * HALF, c + r * HALF, c + r * HALF - LOOKS * BACK, c - r * HALF - LOOKS * BACK])


def pavilion(m):
    """The pavilion on the corner: a door between banded columns under a face with helmet and ropes, two floors, a steep roof with three windows."""
    F = Frame((*NOSE, 0), (*LOOKS, 0))
    xs = (-4.02, 0, 3.97)
    door = segment(2.7, 4.6, .75, 0, 0, 10)
    holes = [door]
    # The door.
    m.relief(F, door, -.62, -.60, BLUE, sides=False)
    for s in (-1, 1):
        for q in (rect(*sorted((s * .2, s * 1.2)), .3, 1.75), rect(*sorted((s * .2, s * 1.2)), 1.95, 2.75)):
            m.relief(F, q.difference(q.buffer(-.1, join_style="mitre")), -.6, -.54, BLUE)
            m.relief(F, q.buffer(-.24, join_style="mitre"), -.6, -.55, BLUE)
        q = rect(*sorted((s * .25, s * 1.05)), 3.15, 3.95)
        m.relief(F, q, -.6, -.595, GLASS, sides=False)
        m.relief(F, shapely.union_all([q.difference(q.buffer(-.05)), *[box(s * .25 + s * .8 * i / 5 - .02, 3.15, s * .25 + s * .8 * i / 5 + .02, 3.95) for i in range(1, 5)], *[box(q.bounds[0], h - .02, q.bounds[2], h + .02) for h in (3.35, 3.55, 3.75)]]), -.595, -.56, BLUE)
    m.block(F, -.05, .05, 0, 4.4, -.6, -.52, BLUE)
    m.relief(F, segment(3.3, 4.95, .85, 0, 0, 10).difference(door), 0, .10)
    # The windows on either side.
    for x in (xs[0], xs[2]):
        holes.append(window(m, F, x, 1.95, 1.75, 2.75, .45, 0, 3, sill=False, key=False))
        m.relief(F, shapely.union_all([box(x + d - .014, 1.75, x + d + .014, 4.4) for d in np.arange(-.84, .85, .14)]), -.14, -.12, IRON)
        m.relief(F, segment(2.6, 3.05, .55, x, 1.75, 8).difference(holes[-1]), 0, .06)
        fan(m, F, x, 1.95, 4.05, .45, 5.4, 0, 7)
    wall(m, F, 0, box(-HALF, -1.5, HALF, 6.2), holes, .7)
    keep = shapely.union_all([segment(3.3, 4.95, .85, 0, 0, 10), *[segment(2.7, 3.2, .55, x, 1.6, 8) for x in (xs[0], xs[2])]])
    for i in range(9):                                          # courses with open joints
        m.relief(F, box(-HALF, 1.35 + i * .46 + .03, HALF, 1.35 + (i + 1) * .46 - .03).difference(keep), -.01, .07)
    m.block(F, -HALF, -1.65, -1.2, 1.3, 0, .16)
    m.block(F, 1.65, HALF, -1.2, 1.3, 0, .16)
    m.ledge(F, -HALF, HALF, 5.6, .42, 0, .34)
    # The columns with their bands, and the balcony on them.
    for s in (-1, 1):
        c = F.at([s * 2.08, 0], .52)
        m.block(F, s * 2.08 - .42, s * 2.08 + .42, -1.0, 1.0, 0, .94)
        m.lathe(c, [(.40, 1.0), (.40, 1.12), (.33, 1.2), (.30, 1.25), (.29, 4.6), (.36, 4.7), (.40, 4.8), (.40, 4.9)], 16, STONE)
        for i in range(7):                                      # each band on its own, or its edges are shaded away
            y = 1.42 + i * .47
            m.lathe(c, [(.35, y), (.35, y + .25)], 16, STONE)
            for h, way in ((y, -1), (y + .25, 1)):
                m.lathe(c, [(.29, h), (.35, h)][::way], 16, STONE)
        m.block(F, s * 2.08 - .40, s * 2.08 + .40, 4.9, 5.75, 0, .9)
        m.block(F, s * 2.08 - .44, s * 2.08 + .44, 4.86, 5.0, 0, .97)
        for d in (-.22, 0, .22):
            m.block(F, s * 2.08 + d - .05, s * 2.08 + d + .05, 5.05, 5.6, .9, .95)
        m.block(F, s * 2.08 - .30, s * 2.08 + .30, 6.15, 7.12, .35, .92)
        m.block(F, s * 2.08 - .36, s * 2.08 + .36, 7.12, 7.24, .3, .98)
    m.ledge(F, -2.95, 2.95, 5.75, .4, 0, 1.15)
    LV.flat(m, Polygon([F.at([x, 0], z)[:2] for x, z in ((-2.95, 0), (2.95, 0), (2.95, 1.15), (-2.95, 1.15))]), 6.15, STONE)
    for y0, y1, o in ((6.15, 6.35, .10), (6.92, 7.05, .10)):
        m.block(F, -1.8, 1.8, y0, y1, .52, .74 + o)
        m.block(Frame(F.at([0, 0], .52), -F.n), -1.8, 1.8, y0, y1, -.02, 0)
    for x in np.linspace(-1.55, 1.55, 11):
        m.lathe(F.at([x, 0], .66), [(.06, 6.35), (.085, 6.5), (.04, 6.72), (.065, 6.92)], 7, STONE)
    # The face, with a helmet, ropes and leaves.
    m.lathe(F.at([0, 0], .28), [(.0, 4.62), (.17, 4.72), (.235, 4.95), (.24, 5.12), (.25, 5.2), (.24, 5.32), (.14, 5.5), (0, 5.56)], 12, STONE)
    m.buds(F.at([[.0, 5.02], [-.08, 5.1], [.08, 5.1]], .5), (.03, .05, .05))
    m.relief(F, Polygon([(-.28, 4.35), (.28, 4.35), (.42, 4.75), (-.42, 4.75)]), 0, .34)
    luck = np.random.default_rng(26)
    pts = np.array([(s * (.35 + t * 1.25), 5.15 - .5 * t * t + luck.uniform(-.2, .2)) for t in np.linspace(0, 1, 16) for s in (-1, 1)])
    m.buds(F.at(pts, np.full(len(pts), .16)), (.13, .12, .10))
    for s in (-1, 1):
        for r in (.18, .28, .38):
            m.relief(F, disc(s * .95, 4.98, r, 5).difference(disc(s * .95, 4.98, r - .045, 5)), .08, .2)
    # Two floors.
    more = []
    for x in xs:
        more.append(window(m, F, x, 1.22, 6.85, 2.45, 0, 0, 2, sill=False, key=False))
        more.append(window(m, F, x, 1.22, 11.15, 2.05, 0, 0, 2, sill=False, key=False))
        for y0, y1 in ((6.85, 9.3), (11.15, 13.2)):
            for s in (-1, 1):
                m.block(F, *sorted((x + s * .61, x + s * .83)), y0, y1 + .22, 0, .09)
                chain(m, F, x + s * .83, y0, y1, s, 0, (.22, .10), .41, .05)
            m.block(F, x - .83, x + .83, y1, y1 + .22, 0, .09)
        fan(m, F, x, 1.0, 9.32, 0, 9.98, 0, 5, .12, .25)
        for s in (-1, 1):
            m.relief(F.cut(x + s * 1.0), Polygon([(0, 9.3), (.12, 9.35), (.34, 9.8), (.34, 9.98), (0, 9.98)]), -.09, .09)
        m.ledge(F, x - 1.4, x + 1.4, 9.98, .3, 0, .42)
        m.block(F, x - 1.0, x + 1.0, 10.92, 11.15, -.1, .2)
        for s in (-1, 1):
            m.block(F, x + s * .8 - .1, x + s * .8 + .1, 10.45, 10.92, 0, .16)
        m.block(F, x - .5, x + .5, 10.5, 10.82, 0, .06)
        fan(m, F, x, .5, 13.24, 0, 13.85, 0, 3, .12, .2)
        m.ledge(F, x - .78, x + .78, 13.85, .16, 0, .2)
    m.block(F, -HALF, HALF, 6.2, 6.62, 0, .06)
    m.ledge(F, -HALF, HALF, 6.55, .22, 0, .14)
    wall(m, F, 0, box(-HALF, 6.2, HALF, 16.2), more, .4)
    for s in (-1, 1):
        chain(m, F, s * HALF, 6.85, 13.95, -s, 0, (.80, .66), .47, .08)
    m.block(F, -HALF, HALF, 14.12, 14.24, 0, .1)
    lettering(m, "SAPEURS POMPIERS", 0, 14.5, .012, .33, LEAD, F)
    m.block(F, -.13, .13, 14.63, 14.69, .0, .03, LEAD)
    for s in (-1, 1):
        m.relief(F, disc(s * 4.0, 14.66, .2, 6).difference(disc(s * 4.0, 14.66, .13, 6)), 0, .04)
    # The other sides.
    c = np.array(pavilion_plan().exterior.coords)
    for k, (p, q) in enumerate(zip(c[:-1], c[1:])):
        G, l = between(p, q)
        if G.n[:2] @ LOOKS > .9:
            l = 2 * HALF
        else:
            back = G.n[:2] @ LOOKS < -.9
            cut = []
            for x in ((-4.0, 0, 4.0) if back else (-3.6, .4, 4.2)):
                cut.append(window(m, G, x, 1.2, 11.3, 2.0, 0, 0, 2))
                if back:
                    cut += [window(m, G, x, 1.2, 6.9, 2.4, 0, 0, 2), window(m, G, x, 1.3, 1.6, 2.6, .2, 0, 2)]
            wall(m, G, 0, box(-l / 2, -1.5, l / 2, 16.2), cut, .35)
            for s in (-1, 1):
                chain(m, G, s * l / 2, 6.85 if back else 11.2, 13.95, -s, 0, (.80, .66), .47, .08)
            m.block(G, -l / 2, l / 2, 14.12, 14.24, 0, .1)
        n = int(l / .36)
        for i in range(n):
            x = -l / 2 + (i + .5) * l / n
            m.block(G, x - .11, x + .11, 15.05, 15.25, 0, .16)
            if i % 4 == 0:
                m.relief(G.cut(x), Polygon([(0, 15.05), (.2, 15.1), (.42, 15.3), (.42, 15.5), (0, 15.5)]), -.12, .12)
        m.ledge(G, -l / 2 - .4, l / 2 + .4, 15.48, .62, 0, .72)
        for x in ((-l / 2 + .1, -2.0, 2.0, l / 2 - .1) if k in (0,) or G.n[:2] @ LOOKS > .9 else (0,)):
            m.block(G, x - .42, x + .42, 16.1, 16.75, -.55, .3)
            torch(m, G.at([x, 0], -.12), 16.75, .8)
    plan = pavilion_plan()
    LV.flat(m, plan.buffer(.6, join_style="mitre"), 16.12, LEAD)
    inner = [np.array(plan.buffer(-d, join_style="mitre").exterior.coords)[:-1] for d in (.25, 1.55, 6.35)]
    for (low, a), (high, b), kind in (((16.1, inner[0]), (19.75, inner[1]), SLATE), ((19.75, inner[1]), (21.2, inner[2]), LEAD)):
        for i in range(4):
            plane(m, [(*a[i], low), (*a[(i + 1) % 4], low), (*b[(i + 1) % 4], high), (*b[i], high)], kind)
    for G, xx in ((F, xs), (Frame((*(np.array(NOSE) - LOOKS * BACK), 0), (*-LOOKS, 0)), (-4, 0, 4))):
        for x in xx:                                            # the windows in the roof
            z = -.12
            q = window(m, G, x, 1.0, 16.75, 1.75, 0, z, 2, sill=False, key=False)
            wall(m, G, z, box(x - .85, 16.1, x + .85, 18.9), [q], .3)
            for s in (-1, 1):
                m.block(G, *sorted((x + s * .5, x + s * .72)), 16.6, 18.55, z, z + .08)
                H = Frame(G.at([x + s * .85, 0], 0.0), G.r * s)
                k = 1 if H.r @ G.n > 0 else -1
                m.relief(H, Polygon([(k * z, 16.1), (k * z, 18.9), (k * -1.7, 18.9), (k * -1.7, 16.1)]), -.01, 0, SLATE, sides=False)
            m.ledge(G, x - 1.05, x + 1.05, 18.6, .3, z, .3)
            t = Polygon([(x - 1.15, 18.9), (x + 1.15, 18.9), (x, 19.55)])
            m.relief(G, t, z - 1.8, z + .1)
            m.relief(G, t.difference(t.buffer(-.13, join_style="mitre")), z + .1, z + .32)
            for s in (-1, 1):
                p, e = (x + s * 1.22, 18.88), (x, 19.6)
                plane(m, G.at(np.array([p, e, e, p]), np.array([z + .34, z + .34, z - 2.2, z - 2.2])), LEAD)
            for y in (16.75, 17.65):
                m.block(G, x - .72, x + .72, y, y + .03, z + .14, z + .17, IRON)
            for d in np.arange(-.7, .71, .1):
                m.block(G, x + d - .008, x + d + .008, 16.75, 17.65, z + .15, z + .165, IRON)
    r = np.array([-LOOKS[1], LOOKS[0]])
    for s in (-1, 1):
        stack(m, np.array(NOSE) - LOOKS * 6.2 + r * s * 2.3, LOOKS, 2.2, 19.8, 24.2)


def sentry_box(m, c):
    """A small house of stone for the guard, open towards the corner; c: its middle."""
    F = Frame((*c, 0), (*LOOKS, 0))
    w = .81
    for G, open_ in ((F, True), (Frame(F.o, F.r), False), (Frame(F.o, -F.n), False), (Frame(F.o, -F.r), False)):
        hole = [box(-.36, .05, .36, 2.65)] if open_ else []
        wall(m, G, w, box(-w, -.8, w, 3.3), hole, .3)
        m.block(G, -w, -.36 if open_ else 0, -.6, .75, w, w + .07)
        m.block(G, .36 if open_ else 0, w, -.6, .75, w, w + .07)
        for i in range(4):
            for s in (-1, 1):
                m.block(G, *sorted((s * w, s * (w - .3))), .8 + i * .47, .8 + i * .47 + .4, w, w + .05)
        m.ledge(G, -w - .15, w + .15, 3.05, .33, w, .3)
        if open_:
            m.relief(G, box(-.36, .05, .36, 2.65), w - .30, w - .29, DARK, sides=False)
            m.relief(G, Polygon([(-.16, 2.6), (.16, 2.6), (.24, 3.05), (-.24, 3.05)]), w, w + .12)
            for y in (.1, .62, 1.15):
                m.block(G, -.4, .4, y, y + .03, w + .02, w + .05, IRON)
            for d in np.arange(-.36, .37, .12):
                m.block(G, d - .009, d + .009, .1, 1.15, w + .025, w + .045, IRON)
    t = Polygon([(-1.2, 3.38), (1.2, 3.38), (0, 4.1)])
    m.relief(F, t, -1.05, 1.0, back=True)
    m.relief(F, t.difference(t.buffer(-.16, join_style="mitre")), 1.0, 1.16)
    for s in (-1, 1):
        a, b = (s * 1.27, 3.36), (0, 4.16)
        plane(m, F.at(np.array([a, b, b, a]), np.array([1.2, 1.2, -1.1, -1.1])), LEAD)


BOXES = (at(40.72, 1.24), at(44.42, 5.98))
FENCES = ((at(31.95, .2), at(39.7, .12)), (at(45.3, 7.05), at(43.35, 14.6)))
SIDES = ((at(38.05, 4.55), at(39.9, 3.0)), (at(40.5, 7.95), at(42.6, 6.25)))


def forecourt(m):
    for c in BOXES:
        sentry_box(m, c)
    for a, b in FENCES:
        for p, q in ((a, b), (b, a)):
            F, l = between(p, q)
            m.block(F, -l / 2, l / 2, -.6, .95, .05, .22)
            m.block(F, -l / 2, l / 2, .95, 1.1, .0, .27)
            for y in (1.25, 2.35):
                m.block(F, -l / 2, l / 2, y, y + .04, 0, .02, IRON)
        line = LineString([a, b])
        LV.flat(m, line.buffer(.27, cap_style="flat"), 1.1, STONE)
        for t in np.arange(.1, line.length, .14):
            c = line.interpolate(t)
            m.lathe((c.x, c.y, 0), [(.012, 1.1), (.012, 2.5), (.03, 2.55), (0, 2.7)], 4, IRON)
    for a, b in SIDES:
        for p, q in ((a, b), (b, a)):
            F, l = between(p, q)
            m.block(F, -l / 2, l / 2, -.3, .15, 0, .12)
            q_ = box(-l / 2, .25, l / 2, 1.15)
            m.relief(F, shapely.union_all([q_.difference(q_.buffer(-.04, join_style="mitre")), *[box(x - .008, .25, x + .008, 1.15) for x in np.arange(-l / 2, l / 2, .1)]]), 0, .015, BLUE)


def tower(m):
    """The tower for the exercises: square, with a crown on brackets, a small round tower on three of its corners and the chimneys on the fourth."""
    d = np.array([.678, .735])                                  # along the edge of the plot
    n = np.array([.735, -.678])                                 # towards the street
    c = np.array(at(-23.3, 18.2)) + n * 2.35
    w = 2.15
    T = [Frame((*c, 0), (*v, 0)) for v in (n, d, -n, -d)]
    for k, G in enumerate(T):
        holes = []
        if k != 2:
            for y, high in ((8.5, 1.7), (12.6, 1.3), (16.6, 1.9)):
                holes.append(window(m, G, 0, .75, y, high, .15, w, 2, key=False))
                for s in (-1, 1):
                    chain(m, G, s * .375, y, y + high, s, w, (.36, .24), .4)
                fan(m, G, 0, .75, y + high - .15, .15, y + high + .45, w, 3)
        wall(m, G, w, box(-w, -1.0, w, 19.4), holes, .3)
        for s in (-1, 1):
            m.block(G, *sorted((s * w, s * (w - .55))), -.8, 18.4, w, w + .12)
            for y in np.arange(.5, 18.2, .55):
                m.block(G, *sorted((s * (w + .12), s * (w - .55))), y, y + .5, w + .1, w + .16)
        m.ledge(G, -w - .15, w + .15, 18.2, .3, w, .25)
        for x in np.linspace(-w + .25, w - .25, 6):             # brackets with small arches between them
            m.relief(G.cut(x), Polygon([(w, 18.6), (w + .15, 18.65), (w + .32, 19.2), (w + .55, 19.6), (w + .55, 20.1), (w, 20.1)]), -.13, .13)
        o = w + .55
        m.block(G, -o, o, 20.05, 20.45, 0, o)
        m.ledge(G, -o - .1, o + .1, 20.45, .3, o, .2)
        m.block(G, -o, o, 20.75, 21.95, o - .35, o)
        m.block(Frame(G.at([0, 0], o - .35), -G.n), -o, o, 20.75, 22.0, -.02, 0)
        for x in np.arange(-o + .3, o, .42):
            m.block(G, x - .13, x + .13, 21.0, 21.75, o, o + .08)
        m.block(G, -o - .05, o + .05, 21.95, 22.2, o - .4, o + .12)
        if k == 0:
            FS.arms(m, G, 0, 15.2, w)
    LV.flat(m, Polygon([(c + d * a * (w + .3) + n * b * (w + .3)) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]), 20.8, LEAD)
    o = w + .4
    for a, b in ((-1, 1), (1, 1), (1, -1)):
        m.lathe((*(c + d * a * o + n * b * o), 0), [(.05, 19.0), (.35, 19.5), (.62, 20.3), (.62, 20.6), (.74, 20.7), (.74, 20.85), (.58, 20.95), (.58, 23.6), (.74, 23.7), (.74, 23.9), (.55, 24.1), (.2, 24.6), (.08, 24.7), (0, 24.9)], 14, STONE)
    stack(m, c - d * (w - .1) - n * .6, n, 2.6, 18.5, 25.2, 1.0)
    m.lathe((*c, 0), [(.04, 20.8), (.02, 28.5), (0, 28.6)], 5, IRON)


def shed(m):
    """The long shed on the far side of the yard: open bays between piers of brick and stone, a roof that rises to the wall behind it."""
    a, b = np.array(at(-7.8, 20.85)), np.array(at(17.9, 48.7))
    F, l = between(b, a)
    if F.n[:2] @ [1, 0] < 0:
        F, l = between(a, b)
    deep, low, high = 9.4, 7.3, 11.2
    n = 8
    holes = []
    for i in range(n):
        x = -l / 2 + (i + .5) * l / n
        q = box(x - 1.65, 0, x + 1.65, 4.3)
        holes.append(q)
        m.relief(F, q, -.4, -.38, BLUE, sides=False)
        for s in (-1, 1):
            panes(m, F, *sorted((x + s * .08, x + s * 1.57)), 1.9, 4.1, 3, 3, -.38, .04)
            r = rect(*sorted((x + s * .12, x + s * 1.53)), .2, 1.7)
            m.relief(F, r.difference(r.buffer(-.06, join_style="mitre")), -.38, -.35, BLUE)
        m.block(F, x - 1.8, x + 1.8, 4.3, 4.65, 0, .08)
        holes.append(window(m, F, x, 1.6, 5.2, 1.2, 0, 0, 3, key=False))
    wall(m, F, 0, box(-l / 2, -1.2, l / 2, low), holes, .4, BRICK)
    for i in range(n + 1):
        x = -l / 2 + i * l / n
        for y in np.arange(0, 6.8, .8):
            m.block(F, max(x - .5, -l / 2), min(x + .5, l / 2), y, y + .4, 0, .06)
    m.ledge(F, -l / 2, l / 2, low - .4, .4, 0, .4)
    c = [F.at([x, 0], z) for x, z in ((-l / 2, .5), (l / 2, .5), (l / 2, -deep), (-l / 2, -deep))]
    plane(m, [(*c[0][:2], low), (*c[1][:2], low), (*c[2][:2], high), (*c[3][:2], high)], LEAD)
    B = Frame(F.at([0, 0], -deep), -F.n)
    m.block(B, -l / 2, l / 2, -1.5, high + .5, -.3, 0)
    m.block(F, -l / 2, l / 2, high, high + .5, -deep, -deep + .3)
    for x, s in ((-l / 2, -1), (l / 2, 1)):
        G = Frame(F.at([x, 0], 0.0), F.r * s)
        k = 1 if G.r @ F.n > 0 else -1
        m.relief(G, Polygon([(0, -1.5), (0, low), (-k * deep, high + .5), (-k * deep, -1.5)]), -.2, 0, STONE, sides=False)
    return Polygon([F.at([x, 0], z)[:2] for x, z in ((-l / 2, 0), (l / 2, 0), (l / 2, -deep), (-l / 2, -deep))])


def party(m, p, q, top, low=-1.5, finish=STONE):
    F, l = between(p, q)
    m.relief(F, box(-l / 2, low, l / 2, top), -.2, 0, finish, sides=False)


NORTH = [(-32.42, 0), (-17.2, 0), (-17.2, 15.6), (-25.4, 15.2), (-32.42, 7.75)]


def caserne_chaligny(m, plans):
    F = Frame((0, 0, 0), (0, -1, 0))
    u0, u1, deep = WING
    # Along rue de Chaligny: the low part in the north with three gateways, the high wing, the link to the pavilion.
    ground_floor(m, F, NORTH[0][0], u0, SHUT[:3], words=((("POMPE", "A VAPEUR"), SHUT[0]), (("FOURGON", "ATTELE"), SHUT[1])))
    low_front(m, F, NORTH[0][0], u0, pairs=SHUT[:3], corners=(True, False))
    lights = (-11.4, -8.0, -4.6, .75, 3.7)
    ground_floor(m, F, u0, u1, (SHUT[3], *BAYS), BAYS, lights)
    tall_front(m, F, u0, u1, (SHUT[3], *lights, *BAYS))
    end = at(31.88, -.07)[0]
    ground_floor(m, F, u1, end, lights=(25.3, 27.6, 29.9))
    low_front(m, F, u1, end, singles=(25.3, 27.6, 29.9), corners=(False, True))
    # The wing at the yard.
    B = Frame((0, deep, 0), (0, 1, 0))
    backs = (*[-x for x in BAYS], -SHUT[3])
    ground_floor(m, B, -u1, -u0, backs, (), [-x for x in lights])
    tall_front(m, B, -u1, -u0, sorted([*backs, *[-x for x in lights]]), yard=True)
    for u, way in ((u0, -1), (u1, 1)):
        G = Frame((u, deep / 2, 0), (way, 0, 0))
        cut = []
        wall(m, G, 0, box(-deep / 2, 6.7, deep / 2, 15.3), cut, .3)
        for s in (-1, 1):
            chain(m, G, s * deep / 2, 11.2, 13.9, -s, 0, (.75, .55), .5, .08)
        m.ledge(G, -deep / 2, deep / 2, 14.7, .55, 0, .55)
    p, q = hip(m, (u0, deep / 2), (u1, deep / 2), deep / 2, EAVE, 19.4)
    for x in (p[0], q[0]):
        m.lathe((x, deep / 2, 0), [(.12, 19.3), (.03, 19.8), (.02, 25.5), (0, 25.6)], 5, IRON)
    for x in (-3.2, -1.6, 14.0):
        stack(m, (x, deep / 2 - 2.2), (0, 1), 2.4, 16.5, 20.8)
    # The low part in the north.
    c = NORTH + NORTH[:1]
    for a, b in zip(c[1:-1], c[2:]):
        G, l = between(a, b)
        if l < .5:
            continue
        street = a[1] < 8 and b == NORTH[0]
        cut = [cross(m, G, -.3, 2.0, 6.95, 2.6, ()), window(m, G, -2.8, 1.2, 6.95, 2.6, 0, 0, 2)] if street else []
        wall(m, G, 0, box(-l / 2, -1.5, l / 2, 11.0), cut, .35)
        m.ledge(G, -l / 2, l / 2, 10.6, .45, 0, .38)
        if street:
            m.ledge(G, -l / 2, l / 2, 5.62, .36, 0, .26)
            m.block(G, -l / 2, l / 2, 6.68, 6.92, -.1, .12)
            chain(m, G, l / 2, .5, 10.3, -1, 0, (.75, .55), .47, .07)
    LV.roof(m, Polygon(NORTH), [(.3, 11.1), (6.5, 13.8)], 11.05)
    m.block(F, NORTH[0][0], NORTH[0][0] + .9, 11.0, 11.4, -.9, .1)
    m.lathe((NORTH[0][0] + .45, .45, 0), [(.3, 11.4), (.15, 11.5), (.42, 11.8), (.42, 12.05), (.2, 12.35), (0, 12.4)], 12, STONE)
    chimney(m, -26, 6.0, 12, 14.6)
    # What lies behind it, under the tower.
    annex = Polygon([(-17.2, deep), at(-10.9, 10.3), at(-10.86, 14.06), at(-16.35, 14.3), at(-16.35, 18.98), at(-13.1, 22.4), at(-11.0, 24.6), at(-12.7, 29.6), at(-21.15, 20.44), (-25.4, 15.2)]).buffer(0)
    c = np.array(shapely.geometry.polygon.orient(annex, 1.0).exterior.coords)
    for a, b in zip(c[:-1], c[1:]):
        G, l = between(a, b)
        if l < .4:
            continue
        cut = [window(m, G, x, 1.0, 1.6, 2.2, .15, 0, 2, key=False) for x in ([0] if 2 < l < 5 else [])]
        wall(m, G, 0, box(-l / 2, -1.5, l / 2, 6.2), cut, .3)
        m.ledge(G, -l / 2, l / 2, 5.9, .35, 0, .25)
    LV.flat(m, annex, 6.2, LEAD)
    tower(m)
    # Boulevard Diderot.
    a, b = np.array(at(43.19, 15.04)), np.array(at(27.35, 70.81))
    D, l = between(a, b)
    if D.n[0] < 0:
        D, l = between(b, a)
    ahead, long = 1 if D.r[:2] @ (b - a) > 0 else -1, l
    X = lambda s: (s - long / 2) * ahead                        # from metres along the boulevard, counted from the corner
    k0, k1 = 10.1, 47.4
    spans = [sorted((X(p), X(q))) for p, q in ((0, k0), (k0, k1), (k1, long))]
    link = [X(s) for s in (1.9, 5.0, 8.1)]
    bays = sorted(X(k0 + (i + .5) * (k1 - k0) / 11) for i in range(11))
    ground_floor(m, D, *spans[0], lights=link)
    low_front(m, D, *spans[0], singles=link)
    ground_floor(m, D, *spans[1], lights=bays)
    tall_front(m, D, *spans[1], bays)
    ground_floor(m, D, *spans[2], lights=[X(s) for s in np.linspace(k1 + 1.4, long - 1.4, 4)])
    wide = 10.2
    E = Frame(D.at([0, 0], -wide), -D.n)
    ground_floor(m, E, -spans[1][1], -spans[1][0], lights=[-x for x in bays])
    tall_front(m, E, -spans[1][1], -spans[1][0], [-x for x in bays[::-1]], yard=True)
    P = lambda x, z: tuple(D.at([x, 0], z)[:2])
    for x, other in ((X(k0), X(0)), (X(k1), X(long))):
        s = 1 if other > x else -1
        G = Frame((*P(x, -wide / 2), 0), D.r * s)
        wall(m, G, 0, box(-wide / 2, 6.0, wide / 2, 15.3), [], .3)
        m.ledge(G, -wide / 2, wide / 2, 14.7, .55, 0, .55)
    p, q = hip(m, P(X(k0), -wide / 2), P(X(k1), -wide / 2), wide / 2, EAVE, 19.4)
    m.lathe((*p[:2], 0), [(.12, 19.3), (.03, 19.8), (.02, 25.5), (0, 25.6)], 5, IRON)
    n = -D.n[:2]
    for s, w in ((k0 + 1.2, 3.4), (k0 + 11.5, 2.4), (k0 + 13.3, 2.4), (k0 + 24, 2.4), (k0 + 25.8, 2.4), (k1 - 1.2, 3.0)):
        stack(m, P(X(s), -wide / 2 + 1.6), n, w, 16.0, 21.0)
    east = Polygon([P(X(k1), 0), P(X(long), 0), P(X(long), -7.5), P(X(k1), -wide)])
    c = np.array(shapely.geometry.polygon.orient(east, 1.0).exterior.coords)
    for a, b in zip(c[:-1], c[1:]):
        G, w = between(a, b)
        if G.n @ D.n < .9:
            wall(m, G, 0, box(-w / 2, -1.5, w / 2, 6.8), [], .3)
    LV.roof(m, east, [(.3, 6.9), (4.2, 9.3)], 6.85)
    # The two links to the pavilion.
    tower_ = pavilion_plan()
    links = []
    for pts in ([(u1, 0), (end, 0), at(33.75, 2.34), at(36.5, 5.9), at(27, 13), (u1, deep)], [P(X(0), 0), P(X(k0), 0), P(X(k0), -wide), at(31.3, 19.2), at(35, 13), at(41.43, 12.67)]):
        g = Polygon(pts).buffer(0).difference(tower_)
        g = max(shapely.get_parts(g), key=lambda v: v.area)
        links.append(g)
        c = np.array(shapely.geometry.polygon.orient(g, 1.0).exterior.coords)
        for a, b in zip(c[:-1], c[1:]):
            G, w = between(a, b)
            mid = Point((a + b) / 2)
            if w < .6 or mid.distance(tower_) < .05 or G.n @ F.n > .99 or G.n @ D.n > .99:
                continue
            face = G.n[:2] @ LOOKS > .9
            cut = [window(m, G, 0, 1.0, 6.95, 2.6, 0, 0, 2, sill=False, key=False), window(m, G, 0, 1.0, 1.9, 2.9, 0, 0, 2, sill=False, key=False)] if w > 2 else []
            wall(m, G, 0, box(-w / 2, -1.5, w / 2, 11.0), cut, .35)
            m.ledge(G, -w / 2, w / 2, 5.62, .36, 0, .26)
            m.block(G, -w / 2, w / 2, 6.68, 6.92, -.1, .12)
            m.ledge(G, -w / 2, w / 2, 10.6, .45, 0, .38)
            if face:
                m.block(G, -w / 2, w / 2, -1.2, 1.76, 0, .1)
        LV.roof(m, g, [(.3, 11.1), (4.5, 13.2)], 11.05)
    for c in ((end - .4, .4), P(X(0) + (.4 if X(k0) > X(0) else -.4), -.4)):
        torch(m, (*c, 0), 11.3, .9)
    pavilion(m)
    forecourt(m)
    FS.garage(m, ROOM, BAYS, lambda x: segment(GW, GH, GR, x, 0, 8), CEILING, (8.92, 13.07, 17.23), (6.9, 19.2), (13.07, 8.6), 6.9, BLUE)
    back = shed(m)
    # The gate north of it.
    for p, q, top in (((-32.42, .2), (-33.7, .2), 3.9), ((-34.4, .2), (-37.05, .2), 4.2), ((-37.75, .2), (-40.6, .2), 3.9)):
        for a, b in ((p, q), (q, p)):
            G, l = between(a, b)
            shut = top > 4
            m.block(G, -l / 2, l / 2, -.8, top, -.1, .05 if shut else .18, BLUE if shut else STONE)
            if shut:
                for x in np.arange(-l / 2 + .15, l / 2, .22):
                    m.block(G, x - .01, x + .01, .1, top - .1, .05, .07, BLUE)
            else:
                m.block(G, -l / 2, l / 2, top, top + .22, -.1, .28)
    for u in (-34.05, -37.4):
        for a, b in (((u - .4, -.2), (u + .4, -.2)), ((u + .4, -.2), (u + .4, .6)), ((u + .4, .6), (u - .4, .6)), ((u - .4, .6), (u - .4, -.2))):
            G, l = between(a, b)
            m.block(G, -.4, .4, -.8, 4.3, -.1, 0)
            m.ledge(G, -.5, .5, 4.2, .35, 0, .25)
        m.lathe((u, .2, 0), [(.9, 4.55), (.75, 4.7), (.55, 4.95), (.0, 5.1)], 4, STONE, True, math.pi / 4)
    room = shapely.union_all([box(*ROOM), *[box(x - GW / 2, -3, x + GW / 2, 2) for x in BAYS]])
    solid = shapely.union_all([box(u0, 0, u1, deep), Polygon(NORTH), annex, tower_, *links, Polygon([P(X(k0), 0), P(X(k1), 0), P(X(k1), -wide), P(X(k0), -wide)]), east, back,
        *[Point(c).buffer(.95, 2) for c in BOXES]])
    return solid.buffer(.01).difference(room)


# --- Caserne du Vieux-Colombier -----------------------------------------------------------------------------------------------

COLOMBIER = (650949.45, 6861468.7, 155.782, 36.26, ("0000000241935013", "0000000241935012"))
GATES = ((-10.32, 3.84, 4.65), (4.72, 2.8, 4.45), (10.09, 3.8, 4.45))             # the gateways on the street: middle, width, height
COLUMNS = (-11.6, -8.95, -6.3, -3.65, .05, 3.8, 6.55, 9.35, 12.25)                 # the windows above, the fifth over the trophy
FLOORS = ((11.8, 2.55), (16.35, 2.4), (20.7, 1.7))
TOP = 23.2
LEFT, RIGHT = (-13.3, .8, -7.6, 9.2), (2.7, .8, 12.15, 9.2)                        # the two garages
LOW = 5.3
MAIN = [(-13.65, 0), (13.65, 0), (11.5, 9.66), (6.49, 32.74), (2.69, 50.22), (-2.96, 48.88), (4.03, 16.28), (3.46, 14.38), (-9.78, 11.39), (-11.06, 10.81), (-17.6, 9.51), (-16.06, 9.0)]
CHAPEL = [(-11.06, 10.81), (-15.92, 28.69), (-22.39, 26.99), (-17.6, 9.51)]
YARD_WALL = [[(-35.28, 38.52), (-39.18, 49.38), (-38.0, 51.55)], [(-33.95, 54.45), (-28.15, 55.98)]]


def leaf_of(m, G, c, w, high, z, finish=BLUE):
    """A leaf of plain sheet iron with one tall pane."""
    m.relief(G, rect(c - w / 2 + .012, c + w / 2 - .012, .03, high), z - .05, z, finish, back=True)
    q = rect(c - .17, c + .17, high * .64, high * .93)
    m.relief(G, q, z, z + .005, GLASS, sides=False)
    m.relief(G, q.buffer(.05, join_style="mitre").difference(q), z, z + .02, finish)
    for y in (high * .12, high * .5, high * .97):
        m.block(G, c - w / 2 + .012, c + w / 2 - .012, y - .035, y + .035, z, z + .018, finish)


def tall_window(m, F, x, w, y, high, z=0.0, light=False, deep=.32, rail=True, lean=False):
    """A casement with small panes, and a thin rail before it. light: with a fixed part on top. Returns the hole."""
    hole = rect(x - w / 2, x + w / 2, y, y + high)
    bar = lambda a, b, c, d: rect(a, b, c, d)
    top = y + high * .74 if light else y + high
    rows = max(int(round((top - y) / .36)), 2)
    bars = [hole.difference(hole.buffer(-.06, join_style="mitre")), bar(x - .05, x + .05, y, top)]
    bars += [bar(x + s * w / 4 - .013, x + s * w / 4 + .013, y, y + high) for s in (-1, 1)]
    bars += [bar(x - w / 2, x + w / 2, y + (top - y) * i / rows - .013, y + (top - y) * i / rows + .013) for i in range(1, rows)]
    if light:
        bars += [bar(x - w / 2, x + w / 2, top - .05, top + .05), bar(x - .013, x + .013, top, y + high), bar(x - w / 2, x + w / 2, (top + y + high) / 2 - .013, (top + y + high) / 2 + .013)]
    m.relief(F, shapely.union_all(bars), z - deep, z - deep + .04, PAINT, sides=not lean)
    m.relief(F, hole, z - deep - .01, z - deep, GLASS, sides=False)
    if rail:
        m.block(F, x - w / 2 - .14, x + w / 2 + .14, y + .30, y + .335, z + .05, z + .085, IRON)
        for s in (-1, 1):
            m.block(F, *sorted((x + s * (w / 2 + .10), x + s * (w / 2 + .13))), y + .30, y + .33, z - .02, z + .06, IRON)
    return hole


def zinc_dormer(m, F, x, y, z, w=.92, high=1.75, deep=2.0):
    """A window in the slates, with cheeks and a flat top of zinc."""
    o = w / 2 + .17
    q = rect(x - w / 2, x + w / 2, y + .12, y + high)
    m.relief(F, rect(x - o, x + o, y, y + high + .14).difference(q), z - deep, z, LEAD)
    m.relief(F, shapely.union_all([q.difference(q.buffer(-.06, join_style="mitre")), rect(x - .035, x + .035, y + .12, y + high), *[rect(x - w / 2, x + w / 2, y + .12 + (high - .12) * t - .015, y + .12 + (high - .12) * t + .015) for t in (.36, .68)]]), z - .14, z - .09, PAINT)
    m.relief(F, q, z - .15, z - .14, GLASS, sides=False)
    m.ledge(F, x - o - .12, x + o + .12, y + high + .12, .16, z, .16, LEAD)
    c = [F.at([x + s * (o + .12), 0], d) for s, d in ((-1, .1), (1, .1), (1, -deep - .3), (-1, -deep - .3))]
    plane(m, [(*c[0][:2], y + high + .30), (*c[1][:2], y + high + .30), (*c[2][:2], y + high + .42), (*c[3][:2], y + high + .42)], LEAD)


def trophy(m, F, x, y, z):
    """Helmet, armour with the ship of Paris, horns, lances and palm leaves on the cornice over the door."""
    m.relief(F, Polygon([(x - 2.15, y), (x + 2.15, y), (x + 1.9, y + .34), (x + 1.1, y + .62), (x + .45, y + .95), (x - .45, y + .95), (x - 1.1, y + .62), (x - 1.9, y + .34)]), z, z + .16)
    for s in (-1, 1):                                           # palm leaves
        spine = np.array([(x + s * (.25 + 1.55 * t), y + .35 + 1.02 * t - .82 * t * t) for t in np.linspace(0, 1, 15)])
        for k, p in enumerate(spine[1:]):
            d = p - spine[k]
            d /= np.linalg.norm(d)
            for turn in (.75, -.75):
                e = np.array([d[0] * math.cos(turn) - d[1] * math.sin(turn), d[0] * math.sin(turn) + d[1] * math.cos(turn)])
                l = .46 - .018 * k
                n = np.array([-e[1], e[0]])
                m.relief(F, Polygon([p, p + e * l * .55 + n * .035, p + e * l, p + e * l * .55 - n * .035]).buffer(0), z + .1, z + .24 + .02 * (k % 2))
        m.relief(F, LineString(spine).buffer(.025), z + .2, z + .3)
        # Lances and axes, tied together, lying outwards.
        for a, b, r in (((.7, .18), (2.25, .42), .045), ((.6, .32), (2.0, .66), .045), ((.75, .08), (2.3, .14), .04)):
            p, q = np.array([x + s * a[0], y + a[1]]), np.array([x + s * b[0], y + b[1]])
            m.relief(F, LineString([p, q]).buffer(r, cap_style="flat"), z + .15, z + .3)
            d = (q - p) / np.linalg.norm(q - p)
            n = np.array([-d[1], d[0]])
            m.relief(F, Polygon([q + n * .02, q + d * .06 + n * .075, q + d * .26, q + d * .06 - n * .075, q - n * .02]), z + .14, z + .32)
        m.relief(F, rect(*sorted((x + s * 1.55, x + s * 1.68)), y + .04, y + .52), z + .2, z + .36)
        for a, b, r in (((.95, .42), (.62, .22), .19), ((1.25, .7), (1.62, .95), .17) if s > 0 else ((1.5, .75), (1.15, .5), .12)):      # horns with wide mouths
            p, q = np.array(F.at([x + s * a[0], y + a[1]], z + .26)), np.array(F.at([x + s * b[0], y + b[1]], z + .42))
            FS.stem(m, [q, p], r * .45, STONE)
            m.buds([q], (r, r, r), STONE)
        m.buds(F.at(np.array([(x + s * t, y + .12 + .06 * math.sin(t * 9)) for t in np.linspace(.5, 2.1, 12)]), np.full(12, z + .24)), (.11, .10, .10))
    body = Polygon([(x - .3, y + .3), (x + .3, y + .3), (x + .38, y + .75), (x + .3, y + 1.08), (x - .3, y + 1.08), (x - .38, y + .75)])
    m.relief(F, body, z + .1, z + .42)
    m.relief(F, Polygon([(x - .2, y + .58), (x + .2, y + .58), (x + .24, y + .68), (x - .24, y + .68)]).union(rect(x - .14, x + .14, y + .7, y + .92)), z + .42, z + .46)
    for s in (-1, 1):
        for i in range(4):
            c = x + s * (.40 + i * .075)
            m.block(F, c - .03, c + .03, y + .55, y + .95 - i * .05, z + .1, z + .38 - i * .03)
        m.relief(F, disc(x + s * .5, y + .98, .16, 5), z + .1, z + .36)
    at = F.at([x, 0], z + .24)
    m.lathe(at, [(.12, y + 1.0), (.13, y + 1.12), (.20, y + 1.3), (.25, y + 1.36), (.25, y + 1.40), (.18, y + 1.42), (.17, y + 1.55), (.10, y + 1.68), (0, y + 1.72)], 12, STONE)
    m.relief(F.cut(x), Polygon([(z + .02, y + 1.5), (z + .48, y + 1.45), (z + .44, y + 1.72), (z + .24, y + 1.84), (z + .02, y + 1.76)]), -.05, .05)


def colombier_front(m, F):
    """Smooth stone with thin joints: the ground floor with three gateways, a tall floor, three more under a cornice."""
    x0, x1 = -13.65, 13.65
    holes = []
    for x, w, high in GATES:
        holes.append(rect(x - w / 2, x + w / 2, 0, high))
        leaf = w / 4
        for s in (-1, 1):                                       # four leaves, folded back inside
            for k in (0, 1):
                G = Frame((*F.at([x + s * (w / 2 + .07 + k * .07), 0], -.84 - leaf / 2)[:2], 0), -s * F.r)
                leaf_of(m, G, 0, leaf, high, 0)
    # A small door and a barred window under round tops, on the left of the main door.
    small = round_top(1.05, 4.75, -6.3, 0.0)
    holes.append(small)
    m.relief(F, small, -.36, -.35, GLASS, sides=False)
    m.relief(F, rect(-6.83, -5.77, 0, 2.45), -.35, -.31, BLUE)
    for s in (-1, 1):
        for y0, y1 in ((.2, .95), (1.1, 2.3)):
            q = rect(*sorted((-6.3 + s * .07, -6.3 + s * .44)), y0, y1)
            m.relief(F, q.difference(q.buffer(-.05, join_style="mitre")), -.31, -.285, BLUE)
    bars = [small.difference(small.buffer(-.07, join_style="mitre")), *[rect(-6.83, -5.77, y - w, y + w) for y, w in ((2.5, .07), (3.0, .02), (3.55, .02), (4.12, .05))], rect(-6.34, -6.26, 2.4, 4.8)]
    m.relief(F, shapely.union_all(bars).intersection(small).intersection(rect(-9, 0, 2.4, 9)), -.35, -.30, BLUE)
    barred = round_top(1.12, 3.45, -3.65, 1.3)
    holes.append(barred)
    m.relief(F, barred, -.36, -.35, GLASS, sides=False)
    m.relief(F, barred.difference(barred.buffer(-.07, join_style="mitre")).union(rect(-3.69, -3.61, 1.3, 4.75)), -.35, -.31, BLUE)
    m.relief(F, shapely.union_all([*[rect(-3.65 + d - .014, -3.65 + d + .014, 1.3, 4.75) for d in np.arange(-.48, .49, .12)], *[rect(-4.3, -3.0, y, y + .05) for y in (1.5, 2.55, 3.6)]]).intersection(barred), -.12, -.09, BLUE)
    m.block(F, -4.32, -2.98, 1.14, 1.3, -.1, .06)
    # The windows.
    c = COLUMNS[4]
    up = [rect(c - 2.35, c + 2.35, 0, 10.55)]
    for i, x in enumerate(COLUMNS):
        if i != 4:
            holes.append(tall_window(m, F, x, 1.08, 6.78, 3.0, light=True))
            m.block(F, x - .62, x + .62, 6.66, 6.78, -.1, .10)
        for y, high in FLOORS:
            holes.append(tall_window(m, F, x, 1.08, y, high))
            m.block(F, x - .66, x + .66, y - .17, y, -.1, .09)
        for y in ([9.78] if i != 4 else []) + [y + high for y, high in FLOORS]:
            top = min(y + .70, 22.88)
            fan(m, F, x, 1.08, y, 0, top, 0, 5, .022, .22)
            up.append(Polygon([(x - .54, y), (x + .54, y), (x + .78, top), (x - .78, top)]).buffer(.012, join_style="mitre"))
        up += [holes[-1 - k] for k in range(len(FLOORS) + (i != 4))]
    door = rect(c - 1.27, c + 1.27, 0, 4.72)
    wall(m, F, 0, box(x0, -1.5, x1, TOP), [*holes, rect(c - 2.3, c + 2.3, -1.6, 10.0)], .8)
    # Courses of 36 cm above, larger stones on the ground floor.
    n = int(round((22.88 - 6.68) / .36))
    h = (22.88 - 6.68) / n
    rows = shapely.union_all([rect(x0, x1, 6.68 + i * h + .011, 6.68 + (i + 1) * h - .011) for i in range(n)])
    m.relief(F, rows.difference(shapely.union_all(up)), -.01, .022)
    low = shapely.union_all([*[q.buffer(.0) for q in holes], up[0], *[rect(x - w / 2 - .22, x + w / 2 + .22, 0, high + .36) for x, w, high in GATES]])
    luck = np.random.default_rng(1768)
    stones = []
    for i in range(6):
        cuts = [x0, *np.arange(x0 + luck.uniform(.4, 1.1), x1 - .3, 1.13), x1]
        stones += [rect(a + .006, b - .006, 2.0 + i * .56 + .006, 2.0 + (i + 1) * .56 - .006) for a, b in zip(cuts[:-1], cuts[1:])]
    m.relief(F, shapely.union_all(stones).difference(low), -.01, .014)
    for x, w, high in GATES:                                    # a flat frame around each gateway, a stone before each jamb
        q = rect(x - w / 2, x + w / 2, 0, high)
        m.relief(F, rect(x - w / 2 - .20, x + w / 2 + .20, 0, high + .34).difference(q), 0, .035)
        for s in (-1, 1):
            m.lathe(F.at([x + s * (w / 2 + .02), 0], .10), [(.20, -.4), (.20, .28), (.15, .42), (0, .48)], 10, STONE)
    ends = [x0, *[v for x, w in sorted([(x, w + .4) for x, w, _ in GATES] + [(-6.3, 1.05), (c, 4.6)]) for v in (x - w / 2, x + w / 2)], x1]
    for a, b in zip(ends[::2], ends[1::2]):
        if b - a > .05:
            m.block(F, a, b, -1.4, 1.95, -.01, .06)
    for a, b in ((x0, c - 2.2), (c + 2.2, x1)):
        m.block(F, a, b, 5.38, 5.46, 0, .05)
        m.block(F, a, b, 5.46, 5.62, 0, .10)
        m.ledge(F, a, b, 6.42, .24, 0, .16)
    lettering(m, "CASERNE DES", -10.4, 5.88, .012, .30, DARK, F)
    lettering(m, "SAPEURS POMPIERS", -5.4, 5.88, .012, .30, DARK, F)
    # The bay in the middle.
    z = .20
    r = 1.12
    lunette = round_top(2 * r, r, c, 6.62, 8)
    q = rect(c - 2.2, c + 2.2, -1.5, 10.1)
    wall(m, F, z, q, [door, lunette], .75)
    m.block(F, c - 2.2, c - 1.27, -1.4, 1.95, z - .01, z + .05)
    m.block(F, c + 1.27, c + 2.2, -1.4, 1.95, z - .01, z + .05)
    m.relief(F, lunette, z - .42, z - .41, GLASS, sides=False)
    bars = [lunette.difference(lunette.buffer(-.07)), *[rect(c + d - .025, c + d + .025, 6.6, 7.8) for d in (-.56, 0, .56)], rect(c - r, c + r, 7.1, 7.14)]
    m.relief(F, shapely.union_all(bars).intersection(lunette), z - .41, z - .36, PAINT)
    for a, b, out in ((1.14, 1.26, .05), (1.30, 1.42, .08), (1.42, 1.56, .12)):
        m.relief(F, disc(c, 6.62, b, 9).difference(disc(c, 6.62, a, 9)).intersection(rect(-99, 99, 6.62, 99)), z, z + out)
    m.ledge(F, c - 2.25, c + 2.25, 6.42, .20, z, .13)
    m.relief(F, door, -.48, -.47, BLUE, sides=False)
    m.block(F, c - 1.27, c + 1.27, 3.42, 3.62, -.48, -.36, BLUE)
    q = rect(c - 1.05, c + 1.05, 3.75, 4.55)
    m.relief(F, shapely.union_all([v.difference(v.buffer(-.09, join_style="mitre")) for v in (q, rect(c - .85, c + .85, 3.93, 4.37))]), -.48, -.42, BLUE)
    for s in (-1, 1):
        m.block(F, *sorted((c + s * .02, c + s * 1.24)), .05, 3.42, -.48, -.42, BLUE)
        for y0, y1 in ((.25, .95), (1.1, 1.45), (1.6, 3.25)):
            v = rect(*sorted((c + s * .16, c + s * 1.10)), y0, y1)
            m.relief(F, v.difference(v.buffer(-.07, join_style="mitre")), -.42, -.385, BLUE)
    for s in (-1, 1):                                           # two flags
        a, b = np.array(F.at([c + s * .22, 4.85], z)), np.array(F.at([c + s * .55, 6.1], z + 1.35))
        FS.stem(m, [a, b], .018, WOOD)
        d, down = (b - a) * .55, np.array([0, 0, -1.35])
        for k, finish in enumerate((BLUE, PAINT, FS.SCARLET)):
            t0, t1 = .42 + k * .19, .42 + (k + 1) * .19
            p, e = a + (b - a) * t0, a + (b - a) * t1
            v = np.array([p, e, e + down * .9, p + down])
            nn = np.cross(v[1] - v[0], v[3] - v[0])
            nn /= np.linalg.norm(nn)
            m.quads([v], [nn], finish)
            m.quads([v[::-1]], [-nn], finish)
    # Its cornice, on flat blocks, with the trophy.
    m.block(F, c - 2.25, c + 2.25, 9.62, 9.75, z, z + .08)
    for x in np.linspace(c - 2.2, c + 2.2, 13):
        m.block(F, x - .09, x + .09, 9.78, 9.94, z, z + .42)
    m.ledge(F, c - 2.55, c + 2.55, 9.94, .32, z - .2, .82)
    trophy(m, F, c, 10.28, .1)
    # The main cornice, and the pipes on both sides.
    m.block(F, x0, x1, 22.88, 23.0, 0, .06)
    m.ledge(F, x0, x1, 23.0, .5, 0, .48)
    for x in (x0 + .32, x1 - .22):
        m.lathe(F.at([x, 0], .12), [(.065, .3), (.065, 23.05)], 8, PAINT)
        for y in np.arange(2.0, 23, 3.0):
            m.lathe(F.at([x, 0], .12), [(.085, y), (.085, y + .12)], 8, PAINT)


def plain_side(m, G, l, rows, xs, top, finish=PAINT, low=()):
    """A plastered wall at the yard: rows of windows with thin sills."""
    holes = [tall_window(m, G, x, 1.05, y, high, rail=i > 0) for i, (y, high) in enumerate(rows) for x in xs]
    wall(m, G, 0, box(-l / 2, -1.5, l / 2, top), holes, .33, finish)
    for y, _ in rows:
        for x in xs:
            m.block(G, x - .65, x + .65, y - .12, y, -.1, .07)
    m.ledge(G, -l / 2, l / 2, top - .35, .35, 0, .32)


def outer(m, c, own):
    """The sides of an outline (counterclockwise), without those that own() draws."""
    c = np.array(shapely.geometry.polygon.orient(Polygon(c), 1.0).exterior.coords)
    for a, b in zip(c[:-1], c[1:]):
        F, l = between(a, b)
        if l > .3:
            own(F, l, a, b)


def caserne_colombier(m, plans):
    F = Frame((0, 0, 0), (0, -1, 0))
    colombier_front(m, F)
    main, chapel = Polygon(MAIN), Polygon(CHAPEL)
    rows = [(1.3, 2.6), (6.9, 2.5), *FLOORS]
    yard = Polygon([(-11.3, 11.2), (3.6, 14.4), (4.1, 16.3), (-3.2, 48.5), (-16.2, 45), (-16.2, 28.9)])

    def side(G, l, a, b):
        mid = Point((np.asarray(a[:2]) + b[:2]) / 2 + G.n[:2] * .6)
        if G.n[1] < -.99 and l > 20:
            return
        if yard.contains(mid) and l > 3:
            k = max(int(round(l / 3.1)), 1)
            xs = [(i + .5) * l / k - l / 2 for i in range(k)]
            plain_side(m, G, l, rows, xs, TOP)
            for x in xs:
                zinc_dormer(m, G, x, 23.75, -.55)
        else:
            m.relief(G, box(-l / 2, -1.5, l / 2, TOP), -.3, 0, PAINT, sides=False)
            m.ledge(G, -l / 2, l / 2, TOP - .3, .3, 0, .15)
            if l < 6.5 and G.n[1] > .9 and a[1] > 40:           # the gable at the end of the wing
                m.relief(G, Polygon([(-l / 2, TOP - .1), (l / 2, TOP - .1), (l / 2, 25.0), (l / 2 - .9, 27.1), (-l / 2 + .9, 27.1), (-l / 2, 25.0)]), -.45, .02, PAINT, back=True)
    outer(m, MAIN, side)
    LV.roof(m, Polygon([(-13.65, 0), (13.65, 0), (6.49, 32.74), (2.69, 50.22), (-2.96, 48.88), (4.6, 14.6), (-9.78, 11.39), (-16.06, 9.0)]), [(.25, 23.55), (1.25, 26.1), (4.2, 27.1)], 23.5)
    for x in COLUMNS:
        zinc_dormer(m, F, x, 23.8, -.5)
    for x, y in ((-12.9, 5.5), (-7.6, 4.2), (-1.8, 4.6), (2.0, 5.6), (7.9, 4.4), (10.0, 20.0), (5.0, 24.0), (2.7, 33.0), (.2, 41.0)):
        chimney(m, x, y, 25.5, 28.6, 1.7, .62)
    m.relief(Frame((12.6, 4.8, 0), (.976, .217, 0)), Polygon([(-4.9, 23.2), (4.6, 23.2), (4.6, 26), (3, 27.9), (-3.4, 27.9), (-4.9, 25.4)]), -.4, 0, PAINT, back=True)
    # The wing of the old chapel.
    old = np.array(CHAPEL)

    def wing(G, l, a, b):
        if G.n[0] < .8 or l < 10:
            m.relief(G, box(-l / 2, -1.5, l / 2, 9.7), -.3, 0, PAINT, sides=False)
            return
        holes = []
        for i in range(5):
            x = (i + .5) * l / 5 - l / 2
            q = round_top(1.35, 2.35, x, 5.05, 6)
            holes.append(q)
            m.relief(G, q, -.31, -.30, GLASS, sides=False)
            inside = q.buffer(-.09)
            bars = [q.difference(inside), rect(x - .04, x + .04, 5, 7.4), *[rect(x - .7, x + .7, y - .025, y + .025) for y in (5.55, 6.1, 6.7)], *[rect(x + d - .015, x + d + .015, 5, 7.4) for d in (-.32, .32)]]
            m.relief(G, shapely.union_all(bars).intersection(q), -.30, -.25, PAINT)
            frame = [rect(x - (.95 if k % 2 else 1.12), x + (.95 if k % 2 else 1.12), 4.95 + k * .36, 5.31 + k * .36) for k in range(5)] + [rect(x - 1.0, x + 1.0, 6.7, 7.62), rect(x - .75, x + .75, 7.5, 7.85)]
            m.relief(G, shapely.union_all(frame).difference(q), 0, .03)
            m.block(G, x - .85, x + .85, 4.9, 5.05, -.1, .1)
            for d in (-.75, .75):
                if i == 4 and d < 0:
                    d = 0
                    q = rect(x - .62, x + .62, 0, 2.7)
                    m.relief(G, q, -.31, -.29, BLUE, sides=False)
                    m.relief(G, rect(x - .85, x + .85, 0, 2.95).difference(q), 0, .04)
                    holes.append(q)
                elif i < 4:
                    holes.append(tall_window(m, G, x + d, .95, .55, 2.2, rail=False))
        wall(m, G, 0, box(-l / 2, -1.5, l / 2, 9.7), holes, .33, PAINT)
        for s in (-1, 1):
            chain(m, G, s * l / 2, .1, 8.6, -s, 0, (.62, .42), .47, .03)
        m.block(G, -l / 2, l / 2, 8.55, 8.68, 0, .06)
        for x in np.arange(-l / 2 + .1, l / 2, .19):
            m.block(G, x - .05, x + .05, 8.98, 9.08, 0, .14)
        m.ledge(G, -l / 2, l / 2, 9.05, .5, 0, .5)
        for i in range(5):
            zinc_dormer(m, G, (i + .5) * l / 5 - l / 2, 10.2, -.55, .85, 1.45)
        m.lathe(G.at([1.9, 0], .55), [(.03, 5.5), (.16, 5.55), (.2, 6.0), (.05, 6.2), (.02, 6.3)], 6, IRON)
        m.block(G, 1.88, 1.92, 6.3, 6.34, 0, .56, IRON)
    outer(m, CHAPEL, wing)
    LV.roof(m, chapel, [(.25, 9.75), (1.3, 12.3), (3.3, 12.9)], 9.7)
    # The garages: one bay on the left, two on the right, where the house gets narrower towards the back.
    FS.garage(m, LEFT, (GATES[0][0],), lambda x: rect(x - 1.92, x + 1.92, 0, 4.65), LOW, (), (-8.7,), (-12.5, 8.4), 8.2, BLUE, .8)
    room = type(m)()
    room.part = m.part
    wide = {x: (w, high) for x, w, high in GATES}
    FS.garage(room, RIGHT, tuple(x for x, _, _ in GATES[1:]), lambda x: rect(x - wide[x][0] / 2, x + wide[x][0] / 2, 0, wide[x][1]), LOW, (7.15,), (7.2,), (7.15, 8.5), 7.6, BLUE, .8)
    for p in room.p:
        p[..., 0] = RIGHT[0] + (p[..., 0] - RIGHT[0]) * (1 - .0092 * np.clip(p[..., 1] - RIGHT[1], 0, None))
    for name in ("p", "n", "f", "k"):
        getattr(m, name).extend(getattr(room, name))
    # The wall around the yard, and its gate at the corner of rue Madame and rue Marie-Pape-Carpantier, which stands open.
    for line in YARD_WALL:
        for a, b in zip(line[:-1], line[1:]):
            for p, q in ((a, b), (b, a)):
                G, l = between(p, q)
                m.relief(G, box(-l / 2, -1.0, l / 2, 2.55), 0, .14, PAINT)
                m.ledge(G, -l / 2 - .05, l / 2 + .05, 2.5, .16, .10, .12)
            LV.flat(m, LineString([a, b]).buffer(.25, cap_style="square"), 2.68, STONE)
    p, q = np.array(YARD_WALL[0][-1]), np.array(YARD_WALL[1][0])
    for c in (p, q):
        for n in ((1, 0), (0, 1), (-1, 0), (0, -1)):
            G = Frame((*c, 0), (*n, 0))
            m.block(G, -.33, .33, -1.0, 2.95, 0, .33, PAINT)
            m.ledge(G, -.4, .4, 2.9, .2, .33, .1)
        LV.flat(m, Point(c).buffer(.42, 1), 3.12, STONE)
    for c, d in GATE_LEAVES:
        c, d = np.array(c), np.array(d)
        for a, b in ((c, d), (d, c)):
            G, l = between(a, b)
            m.relief(G, box(-l / 2, .08, l / 2, 2.6), 0, .03, BLUE)
            for y in (.2, 1.3, 2.45):
                m.block(G, -l / 2, l / 2, y - .05, y + .05, .03, .06, BLUE)
    rooms = shapely.union_all([box(*LEFT), box(*RIGHT), *[box(x - w / 2, -3, x + w / 2, 2) for x, w, _ in GATES]])
    return shapely.union_all([main, chapel]).buffer(.01).difference(rooms)


def _gate_leaves():
    """The two leaves of the gate at the yard, turned back into it."""
    p, q = np.array(YARD_WALL[0][-1]), np.array(YARD_WALL[1][0])
    d = (q - p) / np.linalg.norm(q - p)
    n = np.array([d[1], -d[0]])                                 # into the yard
    l = np.linalg.norm(q - p) / 2 - .35
    out = []
    for c, s in ((p, 1), (q, -1)):
        a = c + d * s * .30 + n * .2
        out.append((tuple(a), tuple(a + (n * .985 - d * s * .17) * l)))
    return out


GATE_LEAVES = _gate_leaves()


# --- All of them --------------------------------------------------------------------------------------------------------------

PLACES = {"caserne_chaligny": CHALIGNY, "caserne_colombier": COLOMBIER}

FORECOURT = Polygon([at(31.9, .0), at(40.0, .0), at(41.9, 1.4), at(45.6, 6.4), at(43.2, 15.0), at(41.4, 12.7), at(34.6, 1.7), at(33.8, 2.3)])
FS.register("caserne_chaligny", CHALIGNY, shapely.union_all([box(ROOM[0], -.02, ROOM[2], ROOM[3] + .1), FORECOURT.buffer(.1)]),
    [[(BAYS[0] - 1.4, -.1), (BAYS[3] + 1.4, -.1)], [at(41.95, 1.4), at(45.6, 6.4)]],
    [[*[tuple(p) for p in FORECOURT.exterior.coords]]])


FS.register("caserne_colombier", COLOMBIER, box(LEFT[0], -.02, RIGHT[2], 9.3), [[(-12.3, -.1), (12.0, -.1)]], [*YARD_WALL, *[list(c) for c in GATE_LEAVES]])


def over_gates(gates, room, ceiling, up=15.0):
    """What is above the gateways (middle, width, height) of a garage, and its ceiling: quads in local coordinates."""
    u0, v0, u1, v1 = room
    q = [[(x - w / 2, v, high), (x + w / 2, v, high), (x + w / 2, v, up), (x - w / 2, v, up)] for x, w, high in gates for v in (0.0, v0)]
    return [*q, [(u0, v0 - .75, ceiling), (u1, v0 - .75, ceiling), (u1, v1, ceiling), (u0, v1, ceiling)]]


def upright(lines):
    """Walls (a, b, from, to) as quads in local coordinates."""
    return [[(*a, lo), (*b, lo), (*b, hi), (*a, hi)] for a, b, lo, hi in lines]


def there(q, place):
    """Local coordinates to Lambert 93."""
    x, y, angle, ground, _ = place
    c, s = math.cos(math.radians(angle)), math.sin(math.radians(angle))
    return np.array(q, float) @ np.array([[c, s, 0], [-s, c, 0], [0, 0, 1]]) + [x, y, ground]


def walks(name):
    """What stops a car or a person besides the houses. Quads in Lambert 93."""
    if name == "caserne_chaligny":
        q = over_gates([(x, GW, GH - .4) for x in BAYS], ROOM, CEILING)
        q += upright([(a, b, -1.0, 2.6) for a, b in FENCES] + [(a, b, -1.0, 1.2) for a, b in SIDES] + [((-32.4, .2), (-40.6, .2), -1.0, 4.2)])
    else:
        q = over_gates(GATES[:1], LEFT, LOW) + over_gates(GATES[1:], RIGHT, LOW)
        q += upright([(a, b, -1.0, 2.7) for line in (*YARD_WALL, *GATE_LEAVES) for a, b in zip(line[:-1], line[1:])])
    return there(q, PLACES[name])


def build(name, homes, survey, part=0):
    return placed(PLACES[name], globals()[name], homes, survey, part)
