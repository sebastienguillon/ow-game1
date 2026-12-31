"""The four ways into the Cour Carree of the Louvre, for louvre.py: the vaulted passages and the middles of the fronts they go through.

Each front is a straight line from end to end (FRONTS), with its door in its middle, and each passage runs from door to door: wall, columns and vault come from the same lines and meet exactly.
Until 2026-12-30 the vaults began where the survey's outline lies and the walls stood on a simplified one, so that one looked past the vault into the open; the plinths of the columns were taken for pieces of wall.
`straighten` puts these lines into the ground plan, before anything is drawn on it. Heights above louvre.GROUND; the courts and streets here lie 1.0 to 1.4 m above that.
"""
import numpy as np
import shapely
from shapely.geometry import LineString, Polygon, box

import louvre as LV
import louvre_parts as LP
from churches import between, round_top
from notre_dame import DARK, STONE, UP, Frame, disc, wall

WIDE, HIGH = 3.9, 8.5                           # every door and its vault, up from FOOT
FOOT = -1.5
SPRING = FOOT + HIGH - WIDE / 2
DEEP = .5                                       # of the walls around the doors
LAP = .03                                       # how far the vaults reach into the walls: light came through a joint without it
BACK = .7                                       # how far the walls in the court stand behind their columns
MIDDLE = .63                                    # of the colonnade: not halfway between the ends of the front

# From end to end as one sees them, left to right: measured in the survey, along the feet of the columns in the court and along the wall outside.
FRONTS = {k: tuple(np.array(q) for q in LV.at(*line)) for k, line in {
    "river": ((651432.94, 6862381.36), (651450.68, 6862375.11)), "south": ((651461.05, 6862403.85), (651442.56, 6862410.38)),
    "street": ((651509.35, 6862537.84), (651488.35, 6862545.39)), "north": ((651481.40, 6862521.57), (651500.02, 6862515.13)),
    "clock": ((651397.35, 6862506.80), (651386.11, 6862473.97)), "west": ((651412.73, 6862473.42), (651418.77, 6862490.69)),
    "east": ((651529.65, 6862452.25), (651523.09, 6862433.67))}.items()}


def straighten(shape):
    """The ground plan with these fronts as straight lines."""
    for a, b in FRONTS.values():
        d = (b - a) / np.hypot(*(b - a))
        n = np.array([d[1], -d[0]])
        shape = shape.union(Polygon([a, b, b - n * 3, a - n * 3])).difference(Polygon([a, b, b + n * 2.6, a + n * 2.6]))
    return shape


def front_at(a, b):
    """Which of the fronts a wall from a to b is."""
    return next((k for k, (p, q) in FRONTS.items() if np.hypot(*(p - a)) < .3 and np.hypot(*(q - b)) < .3), None)


def passages():
    """The passages from outside into the court: both ends, on the inner side of the walls."""
    end = lambda name, back: np.array(between(*FRONTS[name])[0].at([0, 0], -back)[:2])
    middle = between(*LV.EAST)[0].at([MIDDLE, 0], LV.EAST_MIDDLE - DEEP + LAP)[:2]
    court = BACK + DEEP - LAP
    return [(end("river", DEEP - LAP), end("south", court)), (end("street", .36 - LAP), end("north", court)), (middle, end("east", court)), (end("clock", DEEP - LAP), end("west", court))]


# --- Parts ----------------------------------------------------------------------------------------

def way(x=0.0):
    return round_top(WIDE, HIGH, x, FOOT, 12)


def arch(m, F, x=0.0, w=WIDE, crown=FOOT + HIGH, thick=.42, out=.16, z=0.0):
    """A round arch with its moulding, the stones it springs from and its keystone."""
    r = w / 2
    spring = crown - r
    ring = lambda t: disc(x, spring, r + t, 12).difference(disc(x, spring, r, 12)).intersection(box(x - w, spring, x + w, crown + 2))
    m.relief(F, ring(thick), z, z + out * .55)
    m.relief(F, ring(thick).difference(ring(thick * .62)), z + out * .55, z + out)
    for e in (-1, 1):
        x0, x1 = sorted((x + e * r, x + e * (r + thick)))
        m.block(F, x0, x1, FOOT, spring, z, z + out * .55)
        m.ledge(F, x0 - .04, x1 + .04, spring - .28, .28, z + out * .55, .12)
    m.relief(F, Polygon([(x - .2, crown - .02), (x + .2, crown - .02), (x + .32, crown + thick + .1), (x - .32, crown + thick + .1)]), z, z + out + .16)


def column(m, F, x, z, r, y0, y1):
    """A column whose head flares out in two rows of leaves under a square slab."""
    h = y1 - y0
    m.lathe(F.at([x, y0], z), [(r * 1.4, 0), (r * 1.4, r * .35), (r * 1.2, r * .5), (r * 1.25, r * .7), (r, r * .95), (r, h * .35), (r * .86, h - r * 2.6), (r * .98, h - r * 2.5), (r * .9, h - r * 2.4),
        (r * 1.12, h - r * 1.65), (r * .96, h - r * 1.55), (r * 1.28, h - r * .8), (r * 1.08, h - r * .7), (r * 1.35, h - r * .3)], 14)
    m.block(F, x - r * 1.4, x + r * 1.4, y1 - r * .32, y1, z - r * 1.4, z + r * 1.4)


def side_door(m, F, x, w, crown, top):
    """A lower door in an arch, with a round opening over it. Returns the hole in the wall."""
    hole = round_top(w, crown - FOOT, x, FOOT, 10)
    door = box(x - w * .34, FOOT, x + w * .34, top)
    eye = disc(x, top + .95, .42, 5)
    m.relief(F, hole.difference(shapely.union_all([door, eye])), -1.3, -.35)
    m.relief(F, door.union(eye), -1.3, -1.25, DARK, sides=False)
    m.relief(F, door.buffer(.16, join_style="mitre").difference(door).intersection(hole), -.35, -.27)
    m.ledge(F, x - w * .46, x + w * .46, top + .16, .2, -.35, .16)
    m.relief(F, disc(x, top + .95, .56, 5).difference(eye), -.35, -.25)
    arch(m, F, x, w, crown, .3, .12)
    return hole


def dial(m, F, x, y, r):
    """The clock that the pavilion is named after."""
    face = disc(x, y, r, 6)
    m.relief(F, disc(x, y, r * 1.35, 6).difference(face), 0, .28)
    m.relief(F, face, .04, .08, LV.PAINT, sides=False)
    marks = [LineString([(x + r * .78 * np.sin(a), y + r * .78 * np.cos(a)), (x + r * .92 * np.sin(a), y + r * .92 * np.cos(a))]).buffer(.035, cap_style="flat") for a in np.arange(12) * np.pi / 6]
    hands = [LineString([(x, y), (x + r * l * np.sin(a), y + r * l * np.cos(a))]).buffer(.045, cap_style="flat") for l, a in ((.5, 5.2), (.75, 1.0))]
    m.relief(F, shapely.union_all(marks + hands), .09, .1, DARK, sides=False)


# --- The fronts -----------------------------------------------------------------------------------

def court(m, F, half, top, low, attic):
    """The middle of a side of the court: a way through between two doors, and three storeys of columns in pairs. attic: the west side, with low windows and the clock instead of the third order."""
    G = F.moved(z=-BACK)
    bay = (half + 2.0) / 2
    w = min(3.3, half - 6.4)
    at = [e * x for e in (-1, 1) for x in (2.6, 3.72, half - 1.85, half - .85)]
    pairs = [sorted((e * a, e * b)) for e in (-1, 1) for a, b in ((2.1, 4.22), (half - 2.35, half - .35))]
    holes = [way(), *(side_door(m, G, e * bay, w, 6.9, 4.9) for e in (-1, 1))]
    arch(m, G)
    holes.append(LV.opening(m, G, 0, 3.0, (9.3, 6.0, "arch", "", 1), 0))
    holes += [LV.opening(m, G, e * bay, 1.8, (9.9, 4.2, "flat", "both", 1), 0) for e in (-1, 1)]
    if attic:
        dial(m, G, 0, 19.9, 1.0)
        holes += [LV.opening(m, G, e * bay, 1.6, (18.1, 2.9, "flat", "", 1), 0) for e in (-1, 1)]
    else:
        holes += [LV.opening(m, G, x, b, (18.0, 4.1, "flat", "flat", 1), 0) for x, b in ((-bay, 1.65), (0, 2.3), (bay, 1.65))]
    wall(m, G, 0, box(-half, low, half, top), holes, DEEP)
    # The corners, as thick as the columns stand before the wall.
    for e in (-1, 1):
        m.block(F, *sorted((e * half, e * (half - .35))), low, top, -BACK, 0)
    storeys = [(low, 2.2, 7.4, 8.0, .75, .55), (8.6, 9.9, 15.6, 16.2, .75, .55)] + ([] if attic else [(16.8, 17.9, 24.2, 24.8, 1.8, .9)])
    for y0, foot, head, ledge, thick, out in storeys:
        for x0, x1 in pairs:
            m.block(F, x0, x1, y0, foot, -BACK, 0)
            m.block(F, x0 - .05, x1 + .05, foot - .16, foot, -BACK, .06)
        for x in at:
            column(m, F, x, -.42, .34, foot, head)
        m.block(F, -half, half, head, ledge + thick, -BACK, 0)
        m.ledge(F, -half - out * .4, half + out * .4, ledge, thick, 0, out)
    if attic:
        for x in at:
            LV.pilaster(m, G, x, .6, 17.2, 22.2, .4)
        m.block(F, -half, half, 22.2, top, -BACK, 0)
        m.ledge(F, -half - .3, half + .3, 22.6, 1.4, 0, .7)


def river(m, F, half, top, low):
    """Towards the Pont des Arts: a plain ground floor with a door between two tall windows, a balcony all along, and pilasters in pairs up to the cornice."""
    holes = [way(), *(LV.opening(m, F, e * 5.9, 2.1, (1.9, 5.2, "arch", "", 1), 0) for e in (-1, 1))]
    arch(m, F)
    holes.append(LV.opening(m, F, 0, 2.9, (9.1, 6.0, "flat", "", 1), 0))
    holes += [LV.opening(m, F, e * 5.75, 1.8, (9.3, 5.0, "flat", "gable", 1), 0) for e in (-1, 1)]
    wall(m, F, 0, box(-half, low, half, top), holes, DEEP)
    field = disc(0, 16.3, 1.75, 8).intersection(box(-2, 16.3, 2, 19))
    m.relief(F, disc(0, 16.3, 2.1, 8).intersection(box(-3, 15.7, 3, 19)).difference(field), 0, .24)
    LP.medallion(m, F, 0, 17.0, .5)
    for e in (-1, 1):
        LP.medallion(m, F, e * 5.75, 20.0)
        for x in (2.55, 3.85, 7.45, 8.75):
            LV.pilaster(m, F, e * x, 1.0, 8.9, 22.6, .4)
    for y, thick, out in ((.0, 1.6, .15), (22.8, .5, .25), (24.7, 1.9, 1.0)):
        for q in shapely.get_parts(LineString([(-half - out * .4, y), (half + out * .4, y)]).difference(way().buffer(.45))):
            m.ledge(F, q.bounds[0], q.bounds[2], y, thick, 0, out)
    m.ledge(F, -half - .3, half + .3, 7.9, .9, 0, 1.0)
    LP.railing(m, F, -half + .1, half - .1, 8.8, .9)
    LP.dentils(m, F, -half, half, 24.45, 0, .9)


def clock(m, F, half, top, low):
    """Towards the Cour Napoleon, 1857: a way through between two columns of marble that carry a balcony, a door on either side, arched windows further out, and rough stone at the corners."""
    holes = [way()]
    arch(m, F)
    for e in (-1, 1):
        x = e * 5.35
        door, eye = box(x - .95, FOOT, x + .95, 5.0), disc(x, 6.2, .55, 5)
        m.relief(F, door.union(eye), -.5, -.48, DARK, sides=False)
        m.relief(F, door.buffer(.24, join_style="mitre").difference(door), 0, .12)
        m.ledge(F, x - 1.35, x + 1.35, 5.24, .22, 0, .25)
        m.relief(F, disc(x, 6.2, .78, 5).difference(eye), 0, .14)
        x = e * 11.5
        holes += [door, eye, LV.opening(m, F, x, 3.0, (1.6, 5.4, "arch", None, 1), 0)]
        arch(m, F, x, 3.0, 7.0, .36, .14)
        holes += [LV.opening(m, F, e * 5.35, 1.75, (10.4, 4.7, "flat", "round", 1), 0), LV.opening(m, F, x, 1.9, (10.4, 4.7, "flat", "gable", 1), 0)]
        holes += [LV.opening(m, F, q, 1.6, (18.7, 2.9, "arch", "", 1), 0) for q in (e * 5.35, x)]
        for q in (7.6, 8.75):
            LV.pilaster(m, F, e * q, .8, 1.6, 7.7, .35)
        for q in (2.35, 3.4, 7.6, 8.75):
            LV.pilaster(m, F, e * q, .72, 9.9, 17.0, .42)
        for q in (2.35, 7.6, 8.75, 14.0):
            LV.pilaster(m, F, e * q, .6, 18.2, 22.4, .28)
        # The corner, and one of the famous men on it.
        x0, x1 = sorted((e * 14.2, e * half))
        LP.rustic(m, F, box(x0, 1.2, x1, 7.7), out=.3)
        LP.rustic(m, F, box(e * half - (1.0 if e > 0 else 0), 9.4, e * half + (0 if e > 0 else 1.0), 17.0), out=.2)
        m.block(F, e * 15.3 - .6, e * 15.3 + .6, 8.9, 9.9, 0, 1.1)
        m.saint(F, e * 15.3, 9.9, .55, 2.9, 3 + e)
        # A column of marble before the wall, on its plinth.
        m.block(F, e * 2.95 - .62, e * 2.95 + .62, low, 2.0, 0, 1.75)
        m.block(F, e * 2.95 - .68, e * 2.95 + .68, 1.84, 2.0, 0, 1.81)
        n = len(m.f)
        m.lathe(F.at([e * 2.95, 2.0], 1.12), [(.58, 0), (.58, .16), (.48, .24), (.5, .34), (.42, .42)], 14)
        m.lathe(F.at([e * 2.95, 2.42], 1.12), [(.42, 0), (.42, 1.6), (.37, 4.0)], 14, LV.CLAY)
        m.lathe(F.at([e * 2.95, 6.42], 1.12), [(.42, 0), (.38, .05), (.48, .38), (.41, .42), (.56, .85)], 14)
        m.block(F, e * 2.95 - .58, e * 2.95 + .58, 7.27, 7.4, .54, 1.7)
        m.block(F, *sorted((e * 2.4, e * 3.5)), 2.0, 7.4, 0, .2)
    holes.append(LV.opening(m, F, 0, 2.9, (9.9, 6.3, "arch", "", 1), 0))
    wall(m, F, 0, box(-half, low, half, top), holes, DEEP)
    dial(m, F, 0, 20.1, 1.0)
    m.block(F, -3.55, 3.55, 7.4, 8.9, 0, 1.72)
    m.quads([F.at(np.array([[-3.55, 7.4], [3.55, 7.4], [3.55, 7.4], [-3.55, 7.4]]), np.array([0, 0, 1.72, 1.72]))], [-UP], STONE)
    m.quads([F.at(np.array([[-3.55, 8.9], [3.55, 8.9], [3.55, 8.9], [-3.55, 8.9]]), np.array([1.72, 1.72, 0, 0]))], [UP], STONE)
    m.ledge(F, -3.75, 3.75, 8.3, .6, 1.72, .35)
    LV.balustrade(m, F, -3.5, 3.5, 8.9, 1.0, 1.65, 3.5)
    for e in (-1, 1):
        m.ledge(F, *sorted((e * 3.55, e * (half + .2))), 7.9, 1.0, 0, .5)
        for q in shapely.get_parts(LineString([(e * 2.0, 0), (e * half, 0)]).difference(shapely.union_all([box(*sorted((e * 4.3, e * 6.4))[:1], -1, sorted((e * 4.3, e * 6.4))[1], 1), box(*sorted((e * 2.2, e * 3.7))[:1], -1, sorted((e * 2.2, e * 3.7))[1], 1)]))):
            if q.length > .3:
                m.ledge(F, q.bounds[0], q.bounds[2], FOOT, 3.0, 0, .2)
        LV.balustrade(m, F, *sorted((e * 10.4, e * half)), top, 1.2, -.05, 3.4)
        LV.dormer(m, F, e * 13.7, top + .6, 0)
    for y, thick, out in ((17.2, .8, .55), (22.7, 1.5, .8)):
        m.ledge(F, -half - out * .4, half + out * .4, y, thick, 0, out)


def front(m, name, top, low):
    F, l = between(*FRONTS[name])
    if name == "river":
        river(m, F, l / 2, top, low)
    elif name == "clock":
        clock(m, F, l / 2, top, low)
    elif name == "street":
        LP.on_the_street(m, *FRONTS[name], top, [(FRONTS[name][0] / 2 + FRONTS[name][1] / 2, WIDE, HIGH)], low)
    else:
        court(m, F, l / 2, top, low, name == "west")


def vault(m, a, b):
    """The inside of a passage: its walls, a moulding along them, the vault, and three arches across it."""
    d = (b - a) / np.hypot(*(b - a))
    F = Frame((*a, 0), (*-d, 0))                 # as one looks into it from outside
    c = shapely.get_coordinates(way().exterior)[:-1]
    c = c[np.lexsort((c[:, 0], -c[:, 1]))]
    c = np.array(sorted({(round(x, 5), round(y, 5)) for x, y in c if y > SPRING - .01}, key=lambda q: np.arctan2(q[1] - SPRING, q[0])))
    long = np.hypot(*(b - a))
    for p, n in ((np.array([[WIDE / 2, FOOT], c[0]]), np.array([[-1.0, 0], [-1, 0]])), (c, -(c - [0, SPRING]) / (WIDE / 2)), (np.array([c[-1], [-WIDE / 2, FOOT]]), np.array([[1.0, 0], [1, 0]]))):
        n3 = n[:, :1] * F.r + n[:, 1:] * UP
        for off, turn in ((0.0, 1), (.06, -1)):         # the second time from outside: only what faces the sun throws a shadow, and through a slit in the roof it shone right in
            q = p - n * off
            near, far = F.at(q, np.zeros(len(q))), F.at(q, np.full(len(q), -long))
            k, kn = np.stack([near[:-1], near[1:], far[1:], far[:-1]], axis=1), np.stack([n3[:-1], n3[1:], n3[1:], n3[:-1]], axis=1)
            m.quads(k if turn > 0 else k[:, ::-1], kn if turn > 0 else -kn[:, ::-1], STONE)
    for e in (-1, 1):
        S = Frame((*((a + b) / 2 + F.r[:2] * e * WIDE / 2), 0), -F.r * e)
        m.ledge(S, -long / 2, long / 2, SPRING - .24, .24, 0, .12)
    ring = way().difference(way().buffer(-.14, join_style="mitre").union(box(-1.81, FOOT - 1, 1.81, SPRING)))
    for s in (.25, .5, .75):
        m.relief(F, ring, -long * s - .4, -long * s + .4, back=True)


def draw(m):
    for a, b in passages():
        vault(m, a, b)
