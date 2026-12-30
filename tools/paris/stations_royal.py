"""The fire station of Port-Royal (55 boulevard de Port-Royal, 13th; Antoine-Julien Hénard, 1886), for bake.py. The tools and the garage come from the other scripts.

The long house on the boulevard, brick between piers of stone, has no gateway for the engines: they stand in the yard behind it, in a wing with three arches, and leave through the gates at its two ends. In the
middle of the yard rises the tower where the hoses hang to dry. Measured in the street survey, the laser scan and a photo of the front from 2019 whose camera was solved from the survey's corners.
Local coordinates as in fire_stations.py: u along the boulevard to the right of whoever looks at the front, v away from it, z up from the yard.
"""
import math

import numpy as np
import shapely
from shapely.geometry import Polygon, box

import fire_stations as FS
import louvre as LV
from churches import SLATE, TILE, between, plane
from fire_stations import GATE_GREEN
from louvre import PAINT
from monuments_east import BRICK
from monuments_north_east import RUBBLE as ROCK
from notre_dame import DARK, GLASS, IRON, LEAD, STONE, UP, Frame, disc, wall
from palaces import placed
from stations_brick import chain
from stations_court import hipped, lettering, street_wall
from stations_stone import fan, panes, party, rect, stack, there

PORT_ROYAL = (651850.65, 6859945.55, 161.731, 47.20, ("0000000241913345", "0000000241913360", "0000000241913583", "0000000241913584", "0000000241913597", "0000000241913282"))          # the last one is a lodge beside the gate, in the way of the engines
HALF, DEEP = 21.88, 15.25                                      # the house on the boulevard
STEP = 2.978
AXES = [-4.35 - i * STEP for i in range(5, -1, -1)], [4.35 + i * STEP for i in range(6)]
EAVE, BREAK = 14.47, 19.45
EAST, WEST = (-24.86, 3.2), (26.39, 3.05)                      # the gates: middle, width
BAYS, GW, GH = (18.05, 22.8, 27.55), 3.45, 4.5
FRONT = 24.92                                                  # of the garage
ROOM, CEILING = (15.5, 25.45, 30.2, 39.6), 4.95
SHAFT = (.45, 6.5, 48.05, 54.0)                                # the tower: u, u, v, v
SLIT, STOREY = 10.4, 4.75


def segment(w, crown, rise, x, y, n=8):
    """The opening under a flat arch, from y up to crown."""
    return FS.segment(w, crown - y, rise, x, y, n)


def round_top(w, crown, x, y, n=8):
    """The same under a half circle."""
    a = np.linspace(0, np.pi, n + 1)
    return Polygon([(x - w / 2, y), (x + w / 2, y), *((x + w / 2 * np.cos(t), crown - w / 2 + w / 2 * np.sin(t)) for t in a)])


# --- The house on the boulevard -----------------------------------------------------------------------------------------------

def ring(m, F, x, w, spring, z=0.0, thick=.55, n=9, out=.06):
    """The stones around a round arch."""
    r = w / 2
    for i in range(n):
        a, b = math.pi * i / n + .012, math.pi * (i + 1) / n - .012
        k = .12 if i == n // 2 else 0
        p = [(x + math.cos(t) * q, spring + math.sin(t) * q) for q, ts in ((r + .02, (a, (a + b) / 2, b)), (r + thick + k, (b, (a + b) / 2, a))) for t in ts]
        m.relief(F, Polygon(p), z - .01, z + out + k * .4)


def courses(m, F, x0, x1, y0, y1, holes, row=.46, z=0.0, out=.035):
    """Stone with open joints: every course stands out a little."""
    n = max(int(round((y1 - y0) / row)), 1)
    h = (y1 - y0) / n
    cut = shapely.union_all(holes) if holes else Polygon()
    for i in range(n):
        q = rect(x0, x1, y0 + i * h + .025, y0 + (i + 1) * h - .025).difference(cut)
        for part in shapely.get_parts(q):
            if part.area > .01:
                m.relief(F, part, z - .01, z + out)


def sash(m, F, x, w, y, high, z, deep=.42, rise=0.0, across=3):
    """A pale window with crossed bars at its edges, under a flat arch."""
    hole = segment(w, y + high + rise, rise, x, y, 8) if rise else rect(x - w / 2, x + w / 2, y, y + high)
    m.relief(F, hole, z - deep, z - deep + .005, GLASS, sides=False)
    bars = [hole.difference(hole.buffer(-.06, join_style="mitre")), rect(x - .05, x + .05, y, y + high + rise)]
    bars += [rect(x + s * w * .27 - .014, x + s * w * .27 + .014, y, y + high + rise) for s in (-1, 1)]
    k = max(int(high / .5), 2)
    bars += [rect(x - w / 2, x + w / 2, y + high * i / k - .014, y + high * i / k + .014) for i in range(1, k + 1)]
    m.relief(F, shapely.union_all(bars).intersection(hole), z - deep + .005, z - deep + .02, PAINT, sides=False)
    return hole


def bay_below(m, F, x, door=False, z=0.0, bars=True):
    """A round-headed window of the ground floor, or a narrow door."""
    w, spring = 1.06, 2.75
    if door:
        hole = round_top(w, spring + w / 2, x, 0, 9)
        m.relief(F, hole, z - .45, z - .43, GATE_GREEN, sides=False)
        for y0, y1 in ((.3, 1.1), (1.25, 2.5)):
            for s in (-1, 1):
                q = rect(x + s * .26 - .19, x + s * .26 + .19, y0, y1)
                m.relief(F, q.difference(q.buffer(-.05, join_style="mitre")), z - .43, z - .40, GATE_GREEN)
        m.block(F, x - .53, x + .53, 2.62, 2.74, z - .43, z - .36, GATE_GREEN)
        for i in range(2):
            m.block(F, x - .8, x + .8, -.6, .14 - i * .14, z, z + .35 + i * .3)
    else:
        hole = round_top(w, spring + w / 2, x, 1.36, 9)
        m.relief(F, hole, z - .45, z - .445, GLASS, sides=False)
        m.relief(F, shapely.union_all([hole.difference(hole.buffer(-.06)), rect(x - .04, x + .04, 1.36, 3.3), *[rect(x - .53, x + .53, y, y + .03) for y in (1.9, 2.4, 2.8)]]).intersection(hole), z - .445, z - .41, PAINT)
        if bars:
            for t in np.linspace(-.42, .42, 6):
                m.block(F, x + t - .013, x + t + .013, 1.42, 2.75 + math.sqrt(max(.53 ** 2 - t * t, 0)) - .05, z - .06, z - .034, IRON)
            for y in (1.5, 2.72):
                m.block(F, x - .62, x + .62, y, y + .04, z - .07, z - .02, IRON)
        # The little opening of the cellar.
        q = Polygon([(x - .28, .28), (x + .28, .28), (x + .28, .58), (x, .74), (x - .28, .58)])
        m.relief(F, q.buffer(.12, join_style="mitre"), z, z + .10)
        m.relief(F, q, z + .10, z + .105, DARK, sides=False)
    ring(m, F, x, w, spring, z, .56)
    return hole


def bay_above(m, F, x, z=0.0, half=1.07, w=.98):
    """Two windows, one over the other, in brick between two piers of stone."""
    holes = []
    for k, (y, high) in enumerate(((6.08, 2.12), (10.2, 1.92))):
        holes.append(sash(m, F, x, w, y, high, z, rise=.14))
        for s in (-1, 1):
            chain(m, F, x + s * w / 2, y, y + high, s, z, (.20, .10), .36, .03)
        m.block(F, x - w / 2 - .14, x + w / 2 + .14, y - .16, y, z - .1, z + .12)
        if k == 0:
            top = Polygon([(x - half, y + high + .1), (x - w / 2 - .02, y + high + .1), (x - w / 2 - .02, y + high - .12), (x - w / 2, y + high - .12), (x - w / 2, y + high + .02), (x + w / 2, y + high + .02),
                           (x + w / 2, y + high - .12), (x + w / 2 + .02, y + high - .12), (x + w / 2 + .02, y + high + .1), (x + half, y + high + .1), (x + half, y + high + .5), (x + .3, y + high + .82), (x - .3, y + high + .82), (x - half, y + high + .5)])
            m.relief(F, top.difference(holes[-1]), z - .01, z + .07)
        for d, h in ((.15, .13), (.06, .32)):                    # a small key of stone in the brick below
            m.block(F, x - d, x + d, y - .72, y - .72 + h, z - .01, z + .05)
    arch = segment(2 * half, 12.9, .5, x, 11.5, 8)
    m.relief(F, arch.difference(segment(w + .2, 12.42, .16, x, 11.0, 8)).intersection(rect(x - half, x + half, 12.05, 13)), z - .01, z + .05)
    m.relief(F, segment(2 * half + .1, 13.02, .52, x, 11.9, 8).difference(segment(2 * half - .2, 12.86, .48, x, 11.0, 8)).intersection(rect(x - half - .05, x + half + .05, 12.3, 13.1)), z, z + .13)
    return holes


def crown(m, F, a, b, z=0.0):
    """The cornice on its blocks, 13.0 to 14.47."""
    m.block(F, a, b, 12.98, 14.2, z - .4, z)
    m.block(F, a, b, 13.02, 13.18, z - .05, z + .12)
    n = max(int((b - a) / .74), 1)
    for i in range(n):
        x = a + (i + .5) * (b - a) / n
        m.relief(F.cut(x), Polygon([(z, 13.45), (z + .16, 13.5), (z + .30, 13.72), (z + .52, 13.8), (z + .52, 13.95), (z, 13.95)]), -.13, .13)
        m.block(F, x + (b - a) / n / 2 - .13, x + (b - a) / n / 2 + .13, 13.5, 13.8, z, z + .04, BRICK)
    m.ledge(F, a, b, 13.95, .5, z, .72)


def dormer(m, F, x, z=-.35, deep=2.6):
    """A tall window of stone in the slates under a small gable."""
    y = EAVE
    hole = sash(m, F, x, .98, y + .55, 1.95, z)
    half = .92
    wall(m, F, z, rect(x - half, x + half, y - .1, y + 2.75), [hole], .4)
    m.relief(F, rect(x - half, x + half, y - .1, y + 2.75), z - deep, z - deep + .01, STONE)
    for s in (-1, 1):
        for i in range(5):
            m.block(F, *sorted((x + s * .55, x + s * (half + .04))), y + .5 + i * .42, y + .86 + i * .42, z, z + .09)
        q = Polygon([(half, y + .3), (half + .38, y + .3), (half + .34, y + .75), (half + .08, y + 1.3), (half, y + 1.4)])
        m.relief(F, Polygon([(x + s * a, b) for a, b in q.exterior.coords[:-1]]), z - .3, z + .02)
    m.block(F, x - half - .1, x + half + .1, y + 2.62, y + 2.78, z - .1, z + .2)
    top = Polygon([(x - half - .22, y + 2.78), (x + half + .22, y + 2.78), (x + half + .22, y + 2.95), (x, y + 3.95), (x - half - .22, y + 2.95)])
    m.relief(F, top, z - deep, z + .10)
    m.relief(F, top.difference(top.buffer(-.2, join_style="mitre")), z + .10, z + .28)
    m.relief(F, Polygon([(x - .32, y + 3.0), (x + .32, y + 3.0), (x, y + 3.36)]), z + .10, z + .12, BRICK)
    for s in (-1, 1):
        a, b = (x + s * (half + .32), y + 2.9), (x, y + 4.05)
        plane(m, F.at(np.array([a, b, b, a]), np.array([z + .34, z + .34, z - deep, z - deep])), LEAD)


def oculus(m, F, x, y, z=-.75):
    """A round window in the slates."""
    m.relief(F, disc(x, y, .72, 8), z - 1.4, z)
    m.relief(F, disc(x, y, .72, 8).difference(disc(x, y, .46, 8)), z, z + .16)
    m.relief(F, disc(x, y, .46, 8), z, z + .02, GLASS, sides=False)
    for d in (0, math.pi / 2):
        m.block(F, x - (.46 if d else .02), x + (.46 if d else .02), y - (.02 if d else .46), y + (.02 if d else .46), z + .02, z + .06, PAINT)


def quoin(m, F, a, b, z=0.0):
    """A corner of banded stone through both upper floors."""
    m.block(F, a, b, 5.0, 6.0, z - .02, z + .10)
    m.block(F, a, b, 6.0, 13.0, z - .02, z + .04)
    courses(m, F, a, b, 6.02, 12.1, (), .5, z + .04, .08)
    m.block(F, a, b, 12.1, 12.25, z, z + .16)


def long_front(m, F, half, axes, doors=(), middle=2.85, street=True, z=0.0):
    """One of the two long sides. axes: the middles of the windows on both sides of the middle part."""
    below, above = [], []
    for part in axes:
        for x in part:
            below.append(bay_below(m, F, x, x in doors, z, street))
            above += bay_above(m, F, x, z)
        a, b = part[0] - STEP / 2, part[-1] + STEP / 2
        for x in [(p + q) / 2 for p, q in zip(part[:-1], part[1:])]:
            m.block(F, x - .41, x + .41, 5.55, 12.2, z - .02, z + .07)
            m.block(F, x - .47, x + .47, 5.0, 5.6, z - .02, z + .12)
            m.block(F, x - .48, x + .48, 12.2, 12.36, z - .02, z + .15)
            m.relief(F, Polygon([(x - .42, 4.52), (x + .42, 4.52), (x + .42, 4.36), (x, 4.24), (x - .42, 4.36)]), z, z + .10)
        for x in part:
            for y in (5.0,):
                m.block(F, x - 1.07, x + 1.07, y, y + .26, z - .02, z + .06)
                m.block(F, x - .13, x + .13, y + .26, y + .66, z - .01, z + .05)
    # The middle, banded from top to bottom.
    spring = 2.95
    hole = round_top(1.84, spring + .92, 0, 0, 12)
    m.relief(F, hole, z - .75, z - .73, GATE_GREEN, sides=False)
    for s in (-1, 1):
        for y0, y1 in ((.25, 1.2), (1.35, 2.7)):
            q = rect(s * .45 - .34, s * .45 + .34, y0, y1)
            m.relief(F, q.difference(q.buffer(-.06, join_style="mitre")), z - .73, z - .69, GATE_GREEN)
    m.block(F, -.92, .92, 2.82, 2.98, z - .73, z - .62, GATE_GREEN)
    for t in np.linspace(-.7, .7, 7):
        m.block(F, t - .02, t + .02, 2.98, 2.95 + math.sqrt(.92 ** 2 - t * t), z - .73, z - .70, GATE_GREEN)
    ring(m, F, 0, 1.84, spring, z, .72, 11, .10)
    below.append(hole)
    big = []
    for k, (y, high, arched) in enumerate(((6.05, 2.05, True), (10.15, 1.85, False))):
        for s in (-1, 1):
            q = round_top(.72, y + high, s * .5, y, 7) if arched else rect(s * .5 - .36, s * .5 + .36, y, y + high)
            m.relief(F, q, z - .45, z - .445, GLASS, sides=False)
            b = [q.difference(q.buffer(-.05)), *[rect(-1, 1, y + high * t - .014, y + high * t + .014) for t in (.2, .4, .6, .8)]]
            m.relief(F, shapely.union_all(b).intersection(q), z - .445, z - .41, PAINT)
            big.append(q)
        m.lathe(F.at([0, 0], z - .12), [(.15, y), (.15, y + .14), (.10, y + .2), (.09, y + high - .5), (.16, y + high - .3), (.17, y + high - .18)], 10, STONE)
        m.block(F, -1.1, 1.1, y - .2, y, z - .1, z + .16)
        if arched:
            ring(m, F, 0, 1.9, y + high - .25, z, .62, 11, .10)
            m.relief(F, disc(0, y + high + .32, .2, 5), z, z + .02, DARK, sides=False)
        else:
            m.relief(F, segment(2.6, y + high + .95, .5, 0, y + high + .15, 8).difference(segment(2.0, y + high + .45, .3, 0, y, 8)), z, z + .12)
    for s in (-1, 1):
        keep = rect(*sorted((s * 1.22, s * middle)), 5.5, 12.7).difference(disc(0, 7.85, 1.62, 12)).difference(rect(-1.45, 1.45, 11.6, 13))
        courses(m, F, *keep.bounds[::2], 5.55, 12.7, [keep.envelope.difference(keep)], .5, z, .09)
        m.lathe(F.at([s * (middle + .12), 0], z + .14), [(.055, .2), (.055, 13.0)], 8, PAINT)
    m.block(F, -middle, middle, 5.0, 5.5, z - .02, z + .12)
    for a, b in ((-half, axes[0][0] - STEP / 2 + .41), (axes[1][-1] + STEP / 2 - .41, half)):
        quoin(m, F, a, b, z)
    wall(m, F, z, rect(-half, half, -1.6, 4.97), below, .5)
    wall(m, F, z, rect(-half, half, 4.97, 13.0), above + big, .5, BRICK)
    m.relief(F, rect(-middle, middle, 4.97, 13.0).difference(shapely.union_all(big)), z - .02, z + .012, STONE)
    finish_below(m, F, half, below, z)
    m.relief(F, rect(-half, half, 12.36, 13.05).difference(shapely.union_all([segment(2.05, 12.9, .5, x, 11.5, 8) for p in axes for x in p])), z - .01, z + .05)
    crown(m, F, -half - .02, half + .02, z)
    for part in axes:
        for x in part:
            dormer(m, F, x, z - .35)
    # The gable of the clock.
    q = shapely.union_all([rect(-1.75, 1.75, EAVE, EAVE + 1.75), segment(2.5, EAVE + 4.35, 1.1, 0, EAVE + 1.7, 8)])
    m.relief(F, q, z - 2.6, z - .05)
    m.block(F, -1.9, 1.9, EAVE + 1.6, EAVE + 1.8, z - .1, z + .12)
    for s in (-1, 1):
        m.relief(F, disc(s * 1.5, EAVE + 2.1, .34, 6), z - .4, z + .04)
        m.block(F, *sorted((s * 1.0, s * 1.3)), EAVE + 1.8, EAVE + 3.2, z - .05, z + .10)
    top = segment(2.9, EAVE + 4.6, 1.15, 0, EAVE + 3.2, 8)
    m.relief(F, top.difference(segment(2.4, EAVE + 4.35, 1.0, 0, EAVE + 3.0, 8)).intersection(rect(-9, 9, EAVE + 3.3, 99)), z - .3, z + .25)
    m.relief(F, disc(0, EAVE + 2.95, .78, 10), z - .05, z + .06)
    m.relief(F, disc(0, EAVE + 2.95, .64, 10), z + .06, z + .08, PAINT, sides=False)
    for h in range(12):
        t = math.radians(h * 30)
        m.relief(F, disc(math.sin(t) * .52, EAVE + 2.95 + math.cos(t) * .52, .035, 2), z + .08, z + .09, DARK)
    m.relief(F, shapely.union_all([shapely.LineString([(0, EAVE + 2.95), p]).buffer(.022, cap_style="flat") for p in ((.02, EAVE + 3.4), (-.12, EAVE + 3.24))]), z + .09, z + .10, DARK)
    if street:
        lettering(m, "SAPEURS POMPIERS", 0, EAVE + 1.0, z - .038, .24, DARK, F)


def finish_below(m, F, half, below, z=0.0):
    """The banded ground floor: foot, courses, belt."""
    doors = [q for q in below if q.bounds[1] < .5]
    rings = [q.buffer(.58).union(rect(q.bounds[0] - .02, q.bounds[2] + .02, 0, q.bounds[3])) for q in below]
    foot = rect(-half, half, -1.6, 1.0).difference(shapely.union_all([q.buffer(.03) for q in doors])) if doors else rect(-half, half, -1.6, 1.0)
    m.relief(F, foot, z - .01, z + .10)
    sill = rect(-half, half, 1.0, 1.2).difference(shapely.union_all([q.buffer(.03) for q in doors])) if doors else rect(-half, half, 1.0, 1.2)
    m.relief(F, sill, z - .01, z + .16)
    courses(m, F, -half, half, 1.3, 4.05, rings, .458, z, .05)
    m.block(F, -half, half, 4.08, 4.16, z, z + .10)
    m.block(F, -half, half, 4.5, 4.62, z, z + .12)
    m.ledge(F, -half, half, 4.66, .32, z, .34)


def short_front(m, F, half, z=0.0):
    """The ends, which look on the gates: five windows, the middle one in banded stone."""
    axes = [-5.55, -2.95, 0, 2.95, 5.55]
    below = [bay_below(m, F, x, False, z, False) for x in axes]
    above = []
    for x in axes:
        if x:
            above += bay_above(m, F, x, z)
    for y, high in ((6.0, 1.9), (10.1, 1.75)):
        q = round_top(.98, y + high + .49, 0, y, 9)
        m.relief(F, q, z - .45, z - .445, GLASS, sides=False)
        b = [q.difference(q.buffer(-.06)), rect(-.04, .04, y, y + 3), *[rect(-1, 1, y + t, y + t + .03) for t in (.5, 1.0, 1.5, 1.95)]]
        m.relief(F, shapely.union_all(b).intersection(q), z - .445, z - .41, PAINT)
        ring(m, F, 0, .98, y + high, z, .5, 9, .10)
        m.block(F, -.7, .7, y - .18, y, z - .1, z + .16)
        above.append(q)
    for s in (-1, 1):
        keep = rect(*sorted((s * .56, s * 1.5)), 5.5, 12.7).difference(shapely.union_all([disc(0, y, 1.02, 10) for y in (7.9, 11.85)]))
        courses(m, F, *keep.bounds[::2], 5.55, 12.7, [keep.envelope.difference(keep)], .5, z, .09)
        for x in (s * 1.72, s * 4.25):
            m.block(F, x - .22 if abs(x) < 2 else x - .3, x + .22 if abs(x) < 2 else x + .3, 5.0, 12.36, z - .02, z + .07)
        quoin(m, F, *sorted((s * 6.62, s * half)), z)
    m.relief(F, rect(-1.52, 1.52, 4.97, 13.0).difference(shapely.union_all(above)), z - .02, z + .012, STONE)
    wall(m, F, z, rect(-half, half, -1.6, 4.97), below, .5)
    wall(m, F, z, rect(-half, half, 4.97, 13.0), above, .5, BRICK)
    m.block(F, -half, half, 5.0, 5.3, z - .02, z + .06)
    finish_below(m, F, half, below, z)
    m.relief(F, rect(-half, half, 12.36, 13.05).difference(shapely.union_all([segment(2.05, 12.9, .5, x, 11.5, 8) for x in axes if x])), z - .01, z + .05)
    crown(m, F, -half - .02, half + .02, z)
    dormer(m, F, 0, z - .35)
    for x in (-4.1, 4.1):
        oculus(m, F, x, EAVE + 1.75, z - .5)


def big_house(m):
    S, B = Frame((0, 0, 0), (0, -1, 0)), Frame((0, DEEP, 0), (0, 1, 0))
    long_front(m, S, HALF, AXES, (AXES[0][0], AXES[1][-1]))
    long_front(m, B, HALF, AXES, (), street=False)
    for s in (-1, 1):
        short_front(m, Frame((s * HALF, DEEP / 2, 0), (s, 0, 0)), DEEP / 2)
        for v in (0, DEEP):                                        # the shields and urns of the corners
            t = 1 if v else -1
            for F, x in ((Frame((0, v, 0), (0, t, 0)), s * (HALF - .68) * (-t)), (Frame((s * HALF, DEEP / 2, 0), (s, 0, 0)), (DEEP / 2 - .68) * (1 if (s > 0) == (v > 0) else -1))):
                q = Polygon([(x - .42, 12.9), (x + .42, 12.9), (x + .42, 12.2), (x + .25, 11.75), (x, 11.6), (x - .25, 11.75), (x - .42, 12.2)])
                m.relief(F, q.buffer(.1), .1, .20)
                m.relief(F, q, .20, .28)
            p = (s * (HALF - .4), v + (.4 if not v else -.4), 0)
            m.lathe(p, [(.42, EAVE), (.42, EAVE + .5), (.2, EAVE + .62), (.24, EAVE + .8), (.46, EAVE + 1.25), (.40, EAVE + 1.5), (.24, EAVE + 1.62), (.32, EAVE + 1.8), (.1, EAVE + 2.05), (0, EAVE + 2.3)], 10, STONE)
    d, o = 2.15, .15
    low = [(-HALF + o, o), (HALF - o, o), (HALF - o, DEEP - o), (-HALF + o, DEEP - o)]
    top = [(-HALF + d, d), (HALF - d, d), (HALF - d, DEEP - d), (-HALF + d, DEEP - d)]
    for i in range(4):
        j = (i + 1) % 4
        plane(m, [(*low[i], EAVE), (*low[j], EAVE), (*top[j], BREAK), (*top[i], BREAK)], SLATE)
    hipped(m, -HALF + d, HALF - d, d, DEEP - d, BREAK, 21.1, "u", (True, True), LEAD, .15)
    for u in (-18.0, -11.9, -6.0, 2.95, 8.8, 14.8, 18.6):
        stack(m, (u, 3.3), (0, 1), 2.2, 18.0, 22.4, .7)
    for u in (-14.8, -3.0, 6.0, 12.0):
        stack(m, (u, DEEP - 3.3), (0, 1), 2.0, 18.0, 22.2, .7)
    m.lathe((-13.3, 7.6, 0), [(.05, 21), (.04, 28.5), (0, 28.6)], 6, PAINT)


# --- The yard -----------------------------------------------------------------------------------------------------------------

def rubble(m, F, x0, x1, axes, wide=(), z=0.0, low=4.05, eave=9.4, roof=True, corners=(True, True)):
    """A wall of the wings: rough stone with chains, a ground floor under flat arches, one floor above, dormers in the slates. wide: glazed double doors among the axes."""
    holes = []
    for x in axes:
        w = 2.5 if x in wide else 1.1
        y, high = (0, 3.0) if x in wide else (1.05, 1.9)
        q = segment(w, y + high + .3, .3 if x in wide else .16, x, y, 8)
        if x in wide:
            m.relief(F, q, z - .4, z - .395, GLASS, sides=False)
            b = [q.difference(q.buffer(-.09, join_style="mitre")), rect(x - .07, x + .07, 0, 4), rect(x - 2, x + 2, 0, .75), *[rect(x + t - .02, x + t + .02, 0, 4) for t in (-.62, .62)], *[rect(x - 2, x + 2, t, t + .04) for t in (1.35, 1.95, 2.55)]]
            m.relief(F, shapely.union_all(b).intersection(q), z - .395, z - .35, GATE_GREEN)
        else:
            m.relief(F, q, z - .4, z - .395, GLASS, sides=False)
            b = [q.difference(q.buffer(-.06, join_style="mitre")), rect(x - .035, x + .035, 0, 4), *[rect(x - 2, x + 2, t, t + .03) for t in (1.65, 2.25, 2.75)]]
            m.relief(F, shapely.union_all(b).intersection(q), z - .395, z - .36, PAINT)
            m.block(F, x - w / 2 - .12, x + w / 2 + .12, y - .16, y, z - .1, z + .12)
        holes.append(q)
        m.relief(F, rect(x - w / 2 - .26, x + w / 2 + .26, y + high - .02, 3.86 if x in wide else 3.62).difference(q), z - .01, z + .06)
        a = sash(m, F, x, 1.1, 5.25, 2.1, z, .36)
        holes.append(a)
        m.block(F, x - .85, x + .85, 7.35, 7.78, z - .01, z + .07)
        m.block(F, x - .75, x + .75, 5.08, 5.25, z - .1, z + .14)
    for p, q in zip(axes[:-1], axes[1:]):                                # diamonds between the floors
        c = (p + q) / 2
        m.relief(F, Polygon([(c - .2, 4.72), (c, 4.52), (c + .2, 4.72), (c, 4.92)]), z, z + .05)
    wall(m, F, z, rect(x0, x1, -1.8, eave - .5), holes, .42, ROCK)
    cut = shapely.union_all([q for q in holes if q.bounds[1] < .1]) if wide else Polygon()
    m.relief(F, rect(x0, x1, -1.8, .75).difference(cut), z - .01, z + .10)
    m.block(F, x0, x1, low - .12, low + .02, z, z + .07)
    m.ledge(F, x0, x1, low + .05, .22, z, .2)
    m.block(F, x0, x1, 5.0, 5.09, z, z + .08)
    m.block(F, x0, x1, eave - .9, eave - .5, z - .1, z + .05)
    m.block(F, x0, x1, eave - .52, eave, z - .4, z)
    for i in range(max(int((x1 - x0) / .6), 1)):
        x = x0 + .3 + i * .6
        m.block(F, x - .1, x + .1, eave - .5, eave - .3, z, z + .22)
    m.ledge(F, x0 - .02, x1 + .02, eave - .3, .32, z, .42)
    for x, s, on in ((x0, 1, corners[0]), (x1, -1, corners[1])):
        if on:
            chain(m, F, x, .75, eave - .9, s, z, (.95, .7), .5, .08)
    if roof:
        for x in axes:
            zinc(m, F, x, eave, z - .55)


def zinc(m, F, x, y, z):
    """A small dormer of wood and zinc."""
    q = sash(m, F, x, .95, y + .45, 1.6, z, .06)
    m.relief(F, rect(x - .68, x + .68, y, y + 2.2).difference(q), z - 1.9, z, PAINT)
    m.relief(F, segment(1.7, y + 2.5, .3, x, y + 2.15, 8), z - 2.0, z + .16, LEAD)


def mansard(m, u0, u1, v0, v1, eave, steep, top, deep=1.7):
    """Slates on all four sides, and a flat roof of zinc with a low ridge."""
    a = [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]
    b = [(u0 + deep, v0 + deep), (u1 - deep, v0 + deep), (u1 - deep, v1 - deep), (u0 + deep, v1 - deep)]
    for i in range(4):
        j = (i + 1) % 4
        plane(m, [(*a[i], eave), (*a[j], eave), (*b[j], steep), (*b[i], steep)], SLATE)
    along = "v" if v1 - v0 > u1 - u0 else "u"
    hipped(m, b[0][0], b[1][0], b[0][1], b[2][1], steep, top, along, (True, True), LEAD, .1)


def engines(m):
    """The wing of the engines: three gateways between piers of banded stone, wide windows above."""
    F = Frame((0, FRONT, 0), (0, -1, 0))
    u0, u1 = 14.95, 30.75
    arch = {x: segment(GW, GH, .45, x, 0, 8) for x in BAYS}
    holes = list(arch.values())
    edges = [u0, *[b for x in BAYS for b in (x - GW / 2, x + GW / 2)], u1]
    for a, b in zip(edges[::2], edges[1::2]):
        m.block(F, a, b, -1.2, .95, 0, .26)
        m.block(F, a, b, .95, 1.1, 0, .20)
        courses(m, F, a + .04, b - .04, 1.1, 5.0, (), .43, 0, .16)
        m.block(F, a - .02, b + .02, 5.0, 5.2, 0, .28)
        m.block(F, a + .1, b - .1, 5.2, 8.4, 0, .10)
        for y0, y1 in ((5.35, 5.95), (6.2, 7.1), (7.3, 8.2)):
            m.block(F, a + .22, b - .22, y0, y1, .10, .15)
        m.block(F, a, b, 8.38, 8.5, 0, .2)
    words = dict(zip(BAYS, ("FOURGON POMPE", "ECHELLE", "PREMIER SECOURS")))
    for x in BAYS:
        a, b = x - GW / 2, x + GW / 2
        # A beam of iron with scrolls over the arch, the board with the engine's name, four windows.
        m.block(F, a, b, 4.86, 5.0, -.1, .10, GATE_GREEN)
        spandrel = rect(a, b, 4.0, 4.9).difference(arch[x])
        m.relief(F, spandrel, -.12, -.08, GATE_GREEN)
        for t in np.arange(a + .2, b, .32):
            y = GH - .45 + .45 * (1 - ((t - x) / (GW / 2)) ** 2)
            r = min((4.86 - y) / 2 - .02, .15)
            if r > .05:
                m.relief(F, disc(t, 4.86 - r - .02, r, 5).difference(disc(t, 4.86 - r - .02, r * .6, 5)), -.08, -.02, GATE_GREEN)
        m.block(F, a, b, 5.0, 5.9, -.1, .02, GATE_GREEN)
        q = rect(a + .15, b - .15, 5.12, 5.74)
        m.relief(F, q.difference(q.buffer(-.06, join_style="mitre")), .02, .06, GATE_GREEN)
        lettering(m, words[x], x, 5.32, .03, .24, PAINT, F)
        m.block(F, a, b, 5.86, 5.98, 0, .16, GATE_GREEN)
        z = rect(a, b, 6.0, 8.3)
        holes.append(z)
        for i in range(4):
            c = a + (i + .5) * GW / 4
            panes(m, F, c - GW / 8 + .06, c + GW / 8 - .06, 6.05, 8.25, 2, 4, -.2, .045, PAINT)
        for i in range(5):
            m.block(F, a + i * GW / 4 - .06, a + i * GW / 4 + .06, 6.0, 8.3, -.22, -.05, GATE_GREEN)
        for s in (-1, 1):                                           # the leaves, folded back inside
            for k in range(2):
                L = Frame((x + s * (GW / 2 + .07 + k * .07), FRONT + .55 + .42, 0), (-s, 0, 0))
                m.relief(L, rect(-.41, .41, .04, 3.95), -.05, 0, GATE_GREEN, back=True)
                if k == 0:
                    panes(m, L, -.32, .32, 2.1, 3.8, 2, 4, 0, .03, GATE_GREEN)
                    q = rect(-.32, .32, .25, 1.9)
                    m.relief(L, q.difference(q.buffer(-.05, join_style="mitre")), 0, .025, GATE_GREEN)
    wall(m, F, 0, rect(u0, u1, -1.6, 8.9), holes, .5)
    m.block(F, u0, u1, 8.5, 8.9, -.1, .06)
    m.block(F, u0, u1, 8.88, 9.4, -.4, 0)
    for x in np.arange(u0 + .3, u1, .6):
        m.block(F, x - .1, x + .1, 8.9, 9.1, 0, .22)
    m.ledge(F, u0 - .02, u1 + .02, 9.1, .32, 0, .42)
    for x in BAYS:
        zinc(m, F, x, 9.4, -.55)
    E = Frame((u0, 38.76, 0), (-1, 0, 0))                           # x runs against v
    rubble(m, E, -13.9, 13.84, [-12.0, -8.6, -5.2, -1.8, 1.6, 5.0, 8.4, 11.8], (-5.2, -1.8))
    S = Frame((20.9, 52.65, 0), (0, 1, 0))
    rubble(m, S, -5.95, 5.95, (-3.8, 0, 3.8))
    W = Frame((26.85, 46.3, 0), (1, 0, 0))
    rubble(m, W, -6.3, 6.35, (-3.6, 0, 3.6), roof=False)
    party(m, (30.75, 40.1), (30.75, FRONT), 9.4)
    party(m, (26.85, 40.1), (30.75, 40.1), 9.4)
    mansard(m, u0 + .1, u1 - .1, FRONT + .1, 40.1, 9.4, 13.9, 15.7)
    mansard(m, u0 + .1, 26.75, 37.5, 52.55, 9.4, 13.9, 15.3)
    for u, v in ((19.0, 30.0), (26.5, 34.0), (19.5, 45.0)):
        stack(m, (u, v), (1, 0), 1.8, 13.5, 17.2, .7)
    L = Frame((28.8, 59.8, 0), (0, 1, 0))                            # the low shed behind
    street_wall(m, L, -1.95, 1.95, 6.4, (0,), [(4.2, 1.1, False)], (), (), ground=3.6)
    party(m, (30.75, 59.8), (30.75, 40.1), 6.4)
    party(m, (26.85, 52.65), (26.85, 59.8), 6.4)
    LV.flat(m, rect(26.6, 30.9, 40.1, 60.0), 6.42, LEAD)
    FS.garage(m, ROOM, BAYS, lambda x: arch[x], CEILING, (20.42, 25.18), (15.9,), (29.4, 38.4), 33.0, GATE_GREEN, FRONT + .5)


def east_wing(m):
    """The wing on the other side of the yard, with the drill hall and the old steam pump's doors."""
    v0, v1, u0, u1 = 25.42, 52.95, -20.1, -7.05
    A = Frame((u1, (v0 + v1) / 2, 0), (1, 0, 0))
    l = (v1 - v0) / 2
    rubble(m, A, -l, l, [-12.0, -8.6, -5.2, -1.8, 1.6, 5.0, 8.4, 11.8], (1.6, 5.0))
    N = Frame(((-17.6 + u1) / 2, v0, 0), (0, -1, 0))
    rubble(m, N, -5.27, 5.27, (-3.2, 0, 3.2))
    S = Frame(((-17.6 + u1) / 2, v1, 0), (0, 1, 0))
    rubble(m, S, -5.27, 5.27, (-3.2, 0, 3.2))
    W = Frame((-17.6, (v0 + v1) / 2, 0), (-1, 0, 0))
    m.relief(W, rect(-l, l, -2.5, 9.4), -.4, 0, ROCK)
    mansard(m, -17.5, u1 - .1, v0 + .1, v1 - .1, 9.4, 13.9, 15.6)
    for v in (30.0, 39.0, 48.0):
        stack(m, (-12.3, v), (1, 0), 1.8, 13.5, 17.2, .7)
    # The low halls behind it, up to the neighbours.
    p = [(-24.15, 25.46), (-17.6, 25.46), (-17.6, 52.9), (-20.2, 52.0), (-24.83, 52.4), (-26.05, 46.2), (-30.69, 14.66), (-25.86, 13.73)]
    c = np.array(shapely.geometry.polygon.orient(Polygon(p), 1.0).exterior.coords)
    for a, b in zip(c[:-1], c[1:]):
        G, l = between(a, b)
        holes = []
        if G.n[1] < -.5 and l < 6 or G.n[0] > .5 and a[0] < -18:
            for x in np.arange(-l / 2 + 1.8, l / 2 - 1.2, 3.3):
                h = rect(x - .95, x + .95, 0, 2.7)
                holes.append(h)
                m.relief(G, h, -.2, -.19, GATE_GREEN, sides=False)
                panes(m, G, x - .8, x + .8, 1.5, 2.55, 4, 2, -.19, .035, GATE_GREEN)
        wall(m, G, 0, rect(-l / 2, l / 2, -2.5, 4.6), holes, .3, PAINT)
        m.block(G, -l / 2, l / 2, 4.42, 4.62, -.1, .16, STONE)
    LV.flat(m, Polygon(p), 4.6, LEAD)


def tower(m):
    """The tower for drying hoses: a door and a clock below, two stripes of brick with slits, twin windows, a crown of battlements and a turret."""
    u0, u1, v0, v1 = SHAFT
    c, w = ((u0 + u1) / 2, (v0 + v1) / 2), (u1 - u0) / 2
    top = SLIT + 3.68 * STOREY                                       # the foot of the crown
    twins = SLIT + 2.83 * STOREY
    for i, n in enumerate(((0, -1, 0), (1, 0, 0), (0, 1, 0), (-1, 0, 0))):
        h = (v1 - v0) / 2 if i % 2 == 0 else w
        F = Frame((c[0] + n[0] * w, c[1] + n[1] * h, 0), n)
        half = w if i % 2 == 0 else h
        holes = []
        if i == 0:
            q = round_top(1.6, 3.2, 0, 0, 12)
            holes.append(q)
            m.relief(F, q, -.5, -.48, PAINT, sides=False)
            m.relief(F, round_top(1.36, 3.10, 0, 2.40, 12), -.48, -.475, GLASS, sides=False)
            for t in np.linspace(-.55, .55, 6):
                m.block(F, t - .02, t + .02, 2.42, 2.4 + math.sqrt(.68 ** 2 - t * t), -.475, -.45, PAINT)
            for s in (-1, 1):
                for y0, y1 in ((.2, .9), (1.0, 1.85)):
                    z = rect(s * .39 - .28, s * .39 + .28, y0, y1)
                    m.relief(F, z.difference(z.buffer(-.05, join_style="mitre")), -.48, -.45, PAINT)
            lettering(m, "SECHOIR", 0, 2.06, -.47, .17, DARK, F)
            ring(m, F, 0, 1.6, 2.4, 0, .22, 11, .05)
            for k in range(9):
                a, b = math.pi * k / 9 + .01, math.pi * (k + 1) / 9 - .01
                m.relief(F, Polygon([(math.cos(t) * r, 2.4 + math.sin(t) * r) for r, ts in ((1.12, (a, (a + b) / 2, b)), (1.85, (b, (a + b) / 2, a))) for t in ts]), -.01, .05)
            m.relief(F, disc(0, 6.45, .72, 10).difference(disc(0, 6.45, .5, 10)), 0, .14)
            m.relief(F, disc(0, 6.45, .5, 10), 0, .02, PAINT, sides=False)
            for k in range(12):
                t = math.radians(k * 30)
                m.relief(F, disc(math.sin(t) * .4, 6.45 + math.cos(t) * .4, .03, 2), .02, .03, DARK)
            m.relief(F, shapely.union_all([shapely.LineString([(0, 6.45), p]).buffer(.018, cap_style="flat") for p in ((-.33, 6.52), (-.2, 6.32))]), .03, .04, DARK)
            m.block(F, -.3, .3, 7.05, 7.6, 0, .16)
        for s in (-.72, .72):                                        # two stripes of brick between chains of stone
            y0, y1 = 8.75, twins - .05
            m.relief(F, rect(s - .52, s + .52, y0, y1), 0, .008, BRICK, sides=False)
            for t in (-1, 1):
                chain(m, F, s + t * .52, y0, y1, -t, 0, (.18, .06), .42, .03)
            for k in range(3):
                y = SLIT + k * STOREY
                q = rect(s - .12, s + .12, y - .62, y + .62)
                holes.append(q)
                m.relief(F, q, -.45, -.44, DARK, sides=False)
                m.block(F, s - .34, s + .34, y + .62, y + .98, -.01, .05)
                m.block(F, s - .34, s + .34, y - .9, y - .62, -.01, .05)
            q = segment(1.05, twins + 2.0, .22, s, twins, 8)
            holes.append(q)
            m.relief(F, q, -.4, -.395, GLASS, sides=False)
            m.lathe(F.at([s, 0], -.14), [(.12, twins), (.12, twins + .12), (.08, twins + .18), (.075, twins + 1.35), (.14, twins + 1.55), (.16, twins + 1.95)], 8, STONE)
            m.block(F, s - .65, s + .65, twins - .22, twins, -.1, .10)
        m.relief(F, segment(3.3, twins + 3.0, .75, 0, twins + 1.0, 8).difference(segment(3.0, twins + 2.85, .7, 0, twins, 8)), 0, .12)
        m.relief(F, Polygon([(-.5, twins + 2.55), (.5, twins + 2.55), (.18, twins + 2.1), (-.18, twins + 2.1)]), 0, .01, BRICK, sides=False)
        m.block(F, -.22, .22, twins + 2.75, twins + 3.3, 0, .2)
        for s in (-1, 1):                                            # flat piers at the corners, with an iron lily each
            m.block(F, *sorted((s * (half - .95), s * half)), 8.4, top, -.02, .14)
            x = s * (half - .48)
            for d in (0, 1):
                y = (top - .75, 17.1)[d]
                z = .14 if d == 0 else .82
                m.relief(F, shapely.union_all([rect(x - .035, x + .035, y - .35, y + .38), rect(x - .16, x + .16, y - .05, y + .03), disc(x - .15, y + .12, .07, 3), disc(x + .15, y + .12, .07, 3)]), z, z + .05, IRON)
        wall(m, F, 0, rect(-half, half, -1.5, top + .1), holes, .5)
        # Buttresses up to the second slits, with slates on their shoulders.
        for s in (-1, 1):
            a, b = sorted((s * (half - 1.0), s * (half + .55 if i % 2 == 0 else half)))
            m.block(F, a, b, -1.4, 17.6, 0, .78)
            m.relief(F.cut((a + b) / 2), Polygon([(0, 17.6), (.9, 17.6), (.9, 17.75), (0, 18.9)]), -(b - a) / 2 - .06, (b - a) / 2 + .06, SLATE)
        a = half - 1.0
        m.block(F, -half - (.6 if i % 2 == 0 else 0), half + (.6 if i % 2 == 0 else 0), 8.0, 8.35, -.1, .92)
        m.block(F, -a, a, 7.6, 8.0, -.05, .14)
        m.block(F, -a, a, 4.75, 5.05, -.05, .16)
        m.block(F, -a, a, 5.05, 5.15, -.05, .22)
        courses(m, F, -a, a, 1.0, 4.7, [*holes[:1], disc(0, 2.4, 1.9, 14)] if i == 0 else (), .46, 0, .035)
        if i == 0:
            for s in (-1, 1):
                p = F.at([s * 1.75, 3.6], .1)
                m.lathe(p + F.n * .28, [(.05, 3.2), (.15, 3.35), (.19, 3.85), (.10, 4.0), (0, 4.12)], 6, IRON)
                m.block(F, s * 1.75 - .02, s * 1.75 + .02, 3.25, 3.29, 0, .3, IRON)
        # The crown.
        o = half
        m.block(F, -o - .16, o + .16, top, top + .25, -.1, .16)
        m.block(F, -o, o, top, top + 1.3, -.3, 0)
        n_ = 11
        for k in range(n_):
            x = -o - .1 + (k + .5) * (2 * o + .2) / n_
            m.relief(F.cut(x), Polygon([(0, top + .45), (.2, top + .5), (.35, top + .8), (.55, top + .95), (.55, top + 1.2), (0, top + 1.2)]), -.14, .14)
        m.block(F, -o - .55, o + .55, top + 1.2, top + 1.5, -.1, .55)
        m.ledge(F, -o - .55, o + .55, top + 1.5, .2, .5, .16)
        m.block(F, -o - .5, o + .5, top + 1.7, top + 2.2, .2, .5)
        for k in range(5):
            x = -o - .1 + k * (2 * o + .2) / 4
            m.block(F, x - .42, x + .42, top + 2.2, top + 2.75, .2, .5)
            m.block(F, x - .47, x + .47, top + 2.75, top + 2.85, .15, .55)
    LV.flat(m, rect(u0 - .3, u1 + .3, v0 - .3, v1 + .3), top + 1.7, LEAD)
    # The turret: a square with cut corners.
    a, k, y0, y1 = 2.05, .75, top + 1.7, SLIT + 5.35 * STOREY
    p = [(-a, -a + k), (-a + k, -a), (a - k, -a), (a, -a + k), (a, a - k), (a - k, a), (-a + k, a), (-a, a - k)]
    for i in range(8):
        q0, q1 = np.array(p[i]) + c, np.array(p[(i + 1) % 8]) + c
        G, l = between(q0, q1)
        holes = []
        if l > 2:
            q = segment(1.05, y0 + 2.75, .2, 0, y0 + 1.0, 8)
            holes.append(q)
            m.relief(G, q, -.3, -.295, GLASS, sides=False)
            m.relief(G, shapely.union_all([q.difference(q.buffer(-.06)), rect(-.04, .04, y0, y1), rect(-1, 1, y0 + 1.8, y0 + 1.86)]).intersection(q), -.295, -.25, PAINT)
            m.relief(G, segment(1.5, y0 + 3.05, .28, 0, y0 + .8, 8).difference(segment(1.05, y0 + 2.75, .2, 0, y0, 8)), 0, .10)
        wall(m, G, 0, rect(-l / 2, l / 2, y0, y1 - .9), holes, .3)
        m.block(G, -l / 2, l / 2, y1 - .95, y1, -.3, 0)
        for x in np.linspace(-l / 2 + .15, l / 2 - .15, max(int(l / .38), 2)):
            m.block(G, x - .1, x + .1, y1 - 1.1, y1 - .7, 0, .25)
        m.block(G, -l / 2 - .15, l / 2 + .15, y1 - .7, y1 - .4, -.3, .34)
        m.ledge(G, -l / 2 - .15, l / 2 + .15, y1 - .4, .25, .1, .36)
        for z in (y1 + .5, y1 + 1.0):
            m.block(G, -l / 2, l / 2, z, z + .03, -.02, .01, IRON)
        m.block(G, -l / 2 - .015, -l / 2 + .015, y1 - .1, y1 + 1.0, -.02, .01, IRON)
    LV.flat(m, shapely.affinity.translate(Polygon(p).buffer(.3, join_style="mitre"), *c), y1 - .15, LEAD)
    m.lathe((c[0], c[1], 0), [(.04, y1), (.03, y1 + 6), (0, y1 + 6.1)], 6, IRON)
    # The low house around its foot, under tiles.
    a0, a1, b0, b1, e = -4.95, 11.9, 52.05, 62.0, 9.9
    for p, q, holes in (((a0, b0), (-.7, b0), True), ((7.7, b0), (a1, b0), True), ((a1, b0), (a1, b1), False), ((a1, b1), (a0, b1), False), ((a0, b1), (a0, b0), False)):
        G, l = between(p, q)
        own = []
        for x in ([0] if holes else np.arange(-l / 2 + 1.7, l / 2 - 1, 3.1)):
            own += [sash(m, G, x, 1.25, 6.3, 1.6, 0, .3), rect(x - .65, x + .65, .9, 2.6)]
            m.relief(G, own[-1], -.3, -.295, GLASS, sides=False)
            m.relief(G, shapely.union_all([own[-1].difference(own[-1].buffer(-.07)), rect(x - .04, x + .04, .9, 2.6), rect(x - .65, x + .65, 1.7, 1.75)]), -.295, -.26, PAINT)
            m.block(G, x - .85, x + .85, 6.1, 6.3, -.1, .12)
            if holes:
                m.relief(G, disc(x, 4.0, .72, 8).difference(disc(x, 4.0, .45, 8)), 0, .10)
                m.relief(G, disc(x, 4.0, .45, 8), 0, .02, GLASS, sides=False)
        wall(m, G, 0, rect(-l / 2, l / 2, -1.5, e), own, .4)
        for y in (3.0, 5.3):
            m.block(G, -l / 2, l / 2, y, y + .2, 0, .08)
        for s in (-1, 1):
            m.block(G, *sorted((s * l / 2, s * (l / 2 - .6))), .8, e - .5, 0, .08)
        m.ledge(G, -l / 2, l / 2, e - .3, .32, 0, .34)
    hipped(m, a0, a1, b0, b1, e, 11.7, "u", (True, True), TILE, .3)


def houses_behind(m):
    """The house on three sides of a court behind the tower. It goes with the station in the city's register."""
    e, ridge = 14.6, 18.4
    p = [(-13.0, 62.3), (26.9, 62.3), (26.9, 63.8), (25.4, 63.8), (25.56, 78.75), (15.7, 78.8), (15.6, 66.8), (-3.2, 66.8), (-3.15, 78.9), (-12.86, 78.7)]
    c = np.array(shapely.geometry.polygon.orient(Polygon(p), 1.0).exterior.coords)
    for a, b in zip(c[:-1], c[1:]):
        G, l = between(a, b)
        xs = list(np.arange(-l / 2 + 1.7, l / 2 - 1.0, 2.9)) if l > 4 else []
        street_wall(m, G, -l / 2, l / 2, e, xs, [(1.0, 1.9, False), (4.7, 2.0, False), (8.1, 2.0, False), (11.4, 1.8, False)], (), (7.4, 10.8))
    hipped(m, -13.0, 26.0, 62.3, 66.8, e, 17.2, "u", (True, True))
    hipped(m, -13.0, -3.15, 62.3, 78.8, e, ridge, "v", (True, True))
    hipped(m, 15.6, 25.5, 62.3, 78.8, e, ridge, "v", (True, True))
    for u, v in ((-8, 70), (20.5, 70), (6, 64.6)):
        stack(m, (u, v), (1, 0), 1.8, 16, 20, .7)


def gates(m):
    """Walls and piers at both ends of the house; the green leaves stand open."""
    F = Frame((0, .45, 0), (0, -1, 0))
    for (mid, w), (a, b), out in ((EAST, (-27.7, -HALF), 1), (WEST, (HALF, 30.92), -1)):
        for s in (-1, 1):
            x = mid + s * (w / 2 + .42)
            for G in (F, Frame((0, 1.1, 0), (0, 1, 0))):
                y = x if G is F else -x
                m.block(G, y - .42, y + .42, -1.2, .9, -.32, .10)
                m.block(G, y - .39, y + .39, .9, 3.3, -.33, .004)              # or one looks through the joints
                courses(m, G, y - .40, y + .40, .9, 3.3, (), .48, 0, .06)
                m.block(G, y - .5, y + .5, 3.3, 3.5, -.33, .16)
                m.block(G, y - .4, y + .4, 3.5, 3.85, -.33, .06)
            for t in (-1, 1):
                m.block(Frame((x + t * .42, .775, 0), (t, 0, 0)), -.325, .325, -1.2, 3.85, -.2, 0)
            LV.flat(m, rect(x - .5, x + .5, .3, 1.25), 3.86, STONE)
        for p, q in ((a, mid - w / 2 - .84), (mid + w / 2 + .84, b)):
            if q - p > .1:
                for G, s in ((F, 1), (Frame((0, 1.1, 0), (0, 1, 0)), -1)):
                    m.block(G, *sorted((p * s, q * s)), -1.2, 3.0, -.3, 0)
                    m.block(G, *sorted((p * s, q * s)), 3.0, 3.2, -.33, .08)
                LV.flat(m, rect(p, q, .37, 1.2), 3.2, STONE)
        for s in (-1, 1):                                          # each leaf turned back by a right angle
            L = Frame((mid + s * (w / 2 - .06), 1.0 + w / 4, 0), (-s, 0, 0))
            q = rect(-w / 4, w / 4, .06, 2.85)
            m.relief(L, q, -.05, 0, GATE_GREEN, back=True)
            for G in (L, Frame(L.o - L.n * .05, -L.n)):
                m.relief(G, q.difference(q.buffer(-.09, join_style="mitre")), 0, .03, GATE_GREEN)
                m.block(G, -w / 4, w / 4, 1.35, 1.45, 0, .03, GATE_GREEN)


def caserne_port_royal(m, plans):
    big_house(m)
    engines(m)
    east_wing(m)
    tower(m)
    houses_behind(m)
    gates(m)
    free = shapely.union_all([rect(ROOM[0], ROOM[2], ROOM[1], ROOM[3]), *[rect(x - GW / 2, x + GW / 2, FRONT - 1, ROOM[1] + .2) for x in BAYS]])
    low = Polygon([(-24.15, 25.46), (-7.05, 25.42), (-7.05, 52.95), (-20.2, 52.95), (-24.83, 52.4), (-26.05, 46.2), (-30.69, 14.66), (-25.86, 13.73)])
    rear = Polygon([(-13.0, 62.0), (26.9, 62.0), (26.9, 63.8), (25.4, 63.8), (25.56, 78.75), (15.7, 78.8), (15.6, 66.8), (-3.2, 66.8), (-3.15, 78.9), (-12.86, 78.7)])
    solid = [rect(-HALF, HALF, 0, DEEP), rect(14.95, 30.75, FRONT, 40.1), rect(14.95, 26.85, 40, 52.65), rect(26.8, 30.75, 40, 59.8), low, rear, rect(SHAFT[0] - .55, SHAFT[1] + .55, SHAFT[2] - .78, 54.0), rect(-4.95, 11.9, 52.05, 62.1)]
    for (mid, w), (a, b) in ((EAST, (-27.7, -HALF)), (WEST, (HALF, 30.92))):
        solid += [rect(a, mid - w / 2, .4, 1.1), rect(mid + w / 2, b, .4, 1.1)]
        solid += [rect(*sorted((mid + s * (w / 2 - .11), mid + s * w / 2)), 1.0, 1.0 + w / 2) for s in (-1, 1)]
    return shapely.union_all(solid).buffer(.01).difference(free)


# --- All of them --------------------------------------------------------------------------------------------------------------

PLACES = {"caserne_port_royal": PORT_ROYAL}
YARD = shapely.union_all([rect(HALF, 30.9, .3, 15.4), rect(-27.4, -HALF, .3, 15.4), rect(-25.6, 30.9, 15.2, 25.5), rect(-7.1, 15.0, 25.4, 52.2), rect(ROOM[0], ROOM[2], FRONT, ROOM[3] + .1)])
FS.register("caserne_port_royal", PORT_ROYAL, YARD, [[(a - w / 2 + .15, .2), (a + w / 2 - .15, .2)] for a, w in (EAST, WEST)], [])


def walks(name):
    """What stops a car or a person besides the houses. Quads in Lambert 93."""
    q = [[(x - GW / 2, FRONT, GH - .2), (x + GW / 2, FRONT, GH - .2), (x + GW / 2, FRONT, 5.0), (x - GW / 2, FRONT, 5.0)] for x in BAYS]
    q.append([(ROOM[0], FRONT, CEILING), (ROOM[2], FRONT, CEILING), (ROOM[2], ROOM[3], CEILING), (ROOM[0], ROOM[3], CEILING)])
    return there(q, PLACES[name])


def build(name, homes, survey, part=0):
    return placed(PLACES[name], globals()[name], homes, survey, part)
