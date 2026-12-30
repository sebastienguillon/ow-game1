"""The western churches and the Sacre-Coeur on Montmartre for bake.py.

Like churches.py, use the ground plans and the heights of the survey. The western churches share a cross
with aisles. On Montmartre a dome and four smaller cupolas cover the crossing and the side chapels.
Local coordinates (m): u from the crossing to the front, v to its left, w up.
"""
import numpy as np
import shapely
from shapely.geometry import LineString, Point, Polygon, box

from churches import SLATE, column, curve, fan, lean, opening, pediment, plane, ring_of, rotate_plan, round_top, side, spirelet, tent
from louvre import BRONZE
from notre_dame import DARK, GLASS, LEAD, STONE, UP, WOOD, Frame, Model, disc, gable, pointed, rose, wall, window


TRAVERTINE = 19                            # the white stone of the Sacre-Coeur


# --- What they share --------------------------------------------------------------------------------

def parted(ring, t):
    """The same outline with corners where it meets the transept, so that skip() can tell one from the other."""
    out = [ring[0]]
    for a, b in zip(ring[:-1], ring[1:]):
        cuts = sorted((u - a[0]) / (b[0] - a[0]) for u in (-t, t) if min(a[0], b[0]) < u - .3 and max(a[0], b[0]) > u + .3)
        out += [a + (b - a) * q for q in cuts] + [b]
    return np.array(out)


def cross(m, ring, h, u0, u1, arm, low, roof, high, ridge, skip=None, bays=7, hips=(0, 0), finish=SLATE, cover=LEAD, aisles=True):
    """ring: the outline of the aisles; h: half width of the nave; u0, u1: where the apse begins, and the front.
    arm: half width of the transept, its ends; low and high: what side() needs for the walls of the aisles and of the nave;
    roof: how high the roofs of the aisles reach; ridge: that of the nave; hips: how far the ridge ends before each arm's end."""
    t, v0, v1 = arm
    ring = parted(ring, t)
    inner = shapely.union_all([box(u0, -h, u1, h), Point(u0, 0).buffer(h, quad_segs=6), box(-t, v0, t, v1)])
    for a, b in zip(ring[:-1], ring[1:]):
        if not (skip and skip((a + b) / 2)):
            side(m, a, b, **low)
    if aisles:
        lean(m, ring, inner, low["top"], roof, cover, skip)
    apse = curve(u0, 0, h, 90, 270, bays)
    for a, b in [((u0, -h), (-t, -h)), ((t, -h), (u1, -h)), ((u1, h), (t, h)), ((-t, h), (u0, h)), *zip(apse[:-1], apse[1:])]:
        side(m, a, b, **high)
    for s, far in ((-1, v0), (1, v1)):
        for e in (-1, 1):
            p, q = (e * t, s * h), (e * t, far)
            side(m, *((p, q) if e * s > 0 else (q, p)), **high)
    eave = high["top"] + .1
    tent(m, (u0, 0), (u1, 0), h + .35, eave, ridge, finish)
    fan(m, curve(u0, 0, h + .35, 90, 270, bays), eave, (u0, 0), ridge, finish)
    for far, hip in ((v0, hips[0]), (v1, hips[1])):
        tent(m, (0, 0), (0, far), t + .35, eave, ridge, finish, hip)


def flyer(m, at, way, x0, x1, top, low, base, wide=.35, tip=4.0, scroll=False):
    """An arch that leans on the high wall. at, way: a point and a direction on the plan; x0, x1: from the wall to its pier; top,
    low: its height there; base: where the pier comes out of the roof."""
    way = np.array(way, float) / np.hypot(*way)
    G = Frame((*at, 0), (*way, 0)).cut(0)
    t = np.linspace(0, np.pi / 2, 7)
    if scroll:
        shape = Polygon([(x0, base), (x1, base), (x1, low), *((x1 - (x1 - x0) * np.sin(q) ** 1.6, low + (top - low) * (1 - np.cos(q)) ** .8) for q in t[1:])])
    else:
        under = [(x0 + (x1 - x0) * np.sin(q), low - 2.6 + (top - low + .8) * np.cos(q)) for q in t]
        shape = Polygon([(x0, top), *under, (x1, low)])
    m.relief(G, shape.buffer(0), -wide, wide, back=True)
    if not scroll:
        m.relief(G, box(x1 - .1, base, x1 + 1.5, low), -wide * 1.4, wide * 1.4, back=True)
        if tip:
            m.pinnacle(G.at([x1 + .7, low - .1], 0), 1.1, tip)


def tower(m, u, v, r, low, top, holes, ledges=(), corner=.6, out=.3, more=None, deep=.7, finish=DARK):
    """Four walls around (u, v). holes(k): shapes to leave open on the side k: 0 front, 1 left, 2 back, 3 right. r: half widths."""
    ru, rv = r if np.iterable(r) else (r, r)
    for k, n in enumerate(((1, 0), (0, 1), (-1, 0), (0, -1))):
        T = Frame((u + n[0] * ru, v + n[1] * rv, 0), (*n, 0))
        w = rv if n[0] else ru
        its = holes(k)
        for q in its:
            m.relief(T, q, -deep, -deep + .05, finish, sides=False)
            m.relief(T, q.buffer(.25, join_style="mitre").difference(q).intersection(box(-w, low, w, top)), 0, .16)
        wall(m, T, 0, box(-w, low, w, top), its, deep)
        for y, thick, o in ledges:
            m.ledge(T, -w - o * .4, w + o * .4, y, thick, 0, o)
        if corner:
            for e in (-1, 1):
                m.block(T, e * (w - corner) - corner, e * (w - corner) + corner, low, top - .3, -.1, out)
        if more:
            more(T, w, k)


def order(m, F, xs, y, high, r, z, x0, x1, beam=2.4, out=.7):
    """A row of columns and the beam on it, from x0 to x1."""
    for x in xs:
        m.block(F, x - r * 1.5, x + r * 1.5, y - .02, y + r * .7, z - r * 1.5, z + r * 1.5)
        column(m, F.at([x, y + r * .7], z), r, high - r * .7)
    m.block(F, x0, x1, y + high, y + high + beam * .6, z - r * 1.2, z + r * 1.1)
    m.ledge(F, x0, x1, y + high + beam * .6, beam * .4, z + r * 1.1, out)


# --- Saint-Germain-des-Pres -------------------------------------------------------------------------

def germain(m, plans):
    whole = shapely.union_all(plans).buffer(.05)
    ring = ring_of(max(shapely.get_parts(whole.intersection(box(-60, -20, 42.5, 20)).difference(box(38.9, 9.5, 60, 30))), key=lambda q: q.area).buffer(.3).buffer(-.3), .9)
    front = lambda p: p[0] > 41.5
    ends = lambda p: abs(p[0]) < 5.2 and 14 < abs(p[1]) < 16.9      # a chapel stands before a part of them
    low = dict(top=9.6, pitch=4.7, win=(1.9, 0, 4.2), sill=2.9, arched=True, butt=(.9, .8, 8.4, 0), ledges=((1.2, .3, .2), (9.1, .5, .35)))
    high = dict(top=19.6, pitch=4.7, low=9, win=(1.8, 0, 3.9), sill=13.9, arched=True, butt=(.7, .35, 18.2, 0), ledges=((19.0, .6, .4),))
    cross(m, ring, 6.3, -25.2, 42.0, (5.2, -16.3, 15.9), low, 12.6, high, 27.2, lambda p: front(p) or ends(p))
    for s, far in ((-1, -16.3), (1, 15.9)):
        F = Frame((0, far, 0), (0, s, 0))
        eye = [opening(m, F, 0, round_top(1.7, 5.6, x, 9.6), .5) for x in (-1.6, 1.6)] + [opening(m, F, 0, disc(0, 18.6, 1.2, 6), .5)]
        door = round_top(2.4, 4.6, -1.8 * s)
        m.relief(F, door, -.5, -.45, WOOD, sides=False)
        wall(m, F, 0, box(-5.2, -1.5, 5.2, 19.7).union(Polygon([(-5.2, 19.7), (5.2, 19.7), (0, 27.6)])), [*eye, door], .5)
        gable(m, F, 0, 19.7, 5.6, 8.2, .3, .4, leaves=9, line=.8)
        for e in (-1, 1):
            m.block(F, e * 4.6 - .7, e * 4.6 + .7, -1.5, 18.6, 0, .9)
    # Arches lean on the choir; the stumps of two towers stand beside it.
    for s in (-1, 1):
        for u in (-15.4, -20.3, -25.2):
            flyer(m, (u, 0), (0, s), 6.3, 10.6, 17.6, 13.6, 9.6, .3, 0)
        tower(m, -8.7, s * 10.6, (3.4, 3.8), 8, 22.4, lambda k: [round_top(1.0, 3.0, x, 16.6) for x in (-1.2, 1.2)], ((15.2, .4, .25), (21.8, .6, .4)), .45, .25, finish=GLASS)
        m.lathe((-8.7, s * 10.6, 22.4), [(5.3, 0), (.1, 3.2)], 4, SLATE, True, np.pi / 4)
    for a in (118, 146, 174, 202, 230):
        d = (np.cos(np.radians(a)), np.sin(np.radians(a)))
        flyer(m, (-25.2, 0), d, 6.3, 10.6, 17.6, 13.6, 9.6, .3, 0)
    # The old bell tower before the nave, the oldest part of all.
    u, v, r = 47.2, -.9, 5.2

    def belfry(k):
        return [round_top(1.5, 5.4, x, 28.6) for x in (-3.0, -1.0, 1.0, 3.0)] + ([] if k == 2 else [round_top(1.1, 3.0, x, 21.6) for x in (-1.6, 1.6)])

    def pillars(T, w, k):
        for x in (-4.0, -2.0, 0, 2.0, 4.0):
            m.lathe(T.at([x, 28.6], .1), [(.26, 0), (.16, .3), (.16, 3.5), (.3, 4.0), (.34, 4.3)], 6)
        if k != 2:
            for e in (-1, 1):
                m.block(T, e * 4.4 - .85, e * 4.4 + .85, -1.5, 19.0, 0, 1.0)
                m.strip(T, e * 4.4 - .85, e * 4.4 + .85, [(1.0, 19.0), (0, 20.6)])
    tower(m, u, v, r, -1.5, 37.0, belfry, ((9.4, .5, .3), (20.2, .5, .35), (27.4, .6, .4), (36.2, .9, .6)), .5, .2, pillars)
    q = r * np.sqrt(2)
    m.lathe((u, v, 37.0), [(q + .9, 0), (q + .7, .3), (q - 1.2, 3.4), (.12, 18.6)], 4, SLATE, True, np.pi / 4)
    m.lathe((u, v, 55.4), [(.14, 0), (.3, .3), (.05, .7), (.04, 2.6)], 6, LEAD)
    # The porch at its foot, with a door of the 17th century.
    x0, x1, u1 = -5.8, 9.8, 57.6
    F = Frame((u1, 0, 0), (1, 0, 0))
    door = round_top(3.0, 5.4, -1.0)
    m.relief(F, door, -.7, -.65, WOOD, sides=False)
    wall(m, F, 0, box(x0, -1.5, x1, 9.4), [door, opening(m, F, 0, round_top(1.5, 3.4, 5.4, 2.6))], .7)
    for x in (-3.6, 1.6):
        m.block(F, x - .4, x + .4, 0, 6.2, 0, .45)
    m.ledge(F, -4.4, 2.4, 6.2, .7, .3, .4)
    pediment(m, F, -1.0, 6.9, 3.4, 1.7, .5, .6)
    m.ledge(F, x0, x1, 8.8, .6, 0, .4)
    side(m, (52.0, x0), (u1, x0), 9.4, 5, ledges=((8.8, .6, .4),))
    side(m, (u1, x1), (52.0, x1), 9.4, 5, ledges=((8.8, .6, .4),))
    plane(m, [(52.2, x0, 11.6), (u1, x0, 9.4), (u1, x1, 9.4), (52.2, x1, 11.6)], SLATE)
    # The priest's house against it, plain as it is.
    a, b, c, d = 39.1, 57.8, 9.9, 22.4
    for p, q in (((a, c), (b, c)), ((b, c), (b, d)), ((b, d), (a, d)), ((a, d), (a, c))):
        for y in (1.2, 5.0, 8.6):
            side(m, p, q, y + 3.8 if y < 8 else 12.0, 3.2, low=-1.5 if y < 2 else y - 1.2 if y > 6 else 5.0 - 0.0, win=(1.1, 2.0, 2.1), sill=y, arched=True, ledges=((11.5, .5, .35),) if y > 8 else ())
    half, middle = (d - c) / 2 + .3, ((a + b) / 2, (c + d) / 2)
    for u in (a - .3, b + .3):
        tent(m, middle, (u, middle[1]), half, 12.0, 17.0, SLATE, half)


# --- Saint-Sulpice ------------------------------------------------------------------------------------

def sulpice(m, plans):
    whole = shapely.union_all(plans).buffer(.4).buffer(-.35)
    body = whole.intersection(box(-60, -31, 50.6, 31))
    chapel = Point(-47.6, 0).buffer(8.4, quad_segs=6)
    ring = ring_of(max(shapely.get_parts(body.difference(box(-60, 18.9, -31.5, 31))), key=lambda q: q.area), 1.2)
    ring = parted(ring, 8.5)
    front = lambda p: p[0] > 49.0
    ends = lambda p: abs(p[0]) < 8.7 and abs(p[1]) > 26
    bay = dict(pitch=6.1, arched=True)
    low = dict(top=14.2, win=(3.0, 0, 6.6), sill=4.4, butt=(1.3, .5, 12.6, 0), ledges=((1.6, .4, .3), (13.2, 1.0, .7)), **bay)
    middle = shapely.union_all([box(-27, -17.6, 50, 17.6), Point(-27, 0).buffer(17.6, quad_segs=6), box(-19, -28.4, 19.6, 28.0)]).intersection(body)
    for a, b in zip(ring[:-1], ring[1:]):
        if not front((a + b) / 2) and not ends((a + b) / 2):
            side(m, a, b, **low)
    lean(m, ring, middle, 14.2, 14.9, LEAD, lambda p: front(p) or ends(p))
    inner = ring_of(middle, .8)
    cross(m, inner, 8.2, -26.6, 50.4, (8.5, -28.5, 28.2), dict(top=20.4, low=12.5, win=(2.6, 0, 2.7), sill=15.9, ledges=((19.6, .8, .5),), **bay), 21.6,
        dict(top=35.0, low=19, win=(3.3, 0, 7.4), sill=23.6, butt=(1.0, .4, 33.2, 0), ledges=((34.0, 1.0, .7),), **bay), 42.3, lambda p: front(p) or ends(p), 7, (5, 5))
    for s in (-1, 1):
        for u in (11.6, 17.7, 23.8, 29.9, 36.0, 42.1, -14.6, -20.6, -26.6):
            flyer(m, (u, 0), (0, s), 8.2, 15.6, 31.0, 22.4, 19.5, .6, scroll=True)
    for a in np.arange(5) * 30 + 120:
        flyer(m, (-26.6, 0), (np.cos(np.radians(a)), np.sin(np.radians(a))), 8.2, 15.0, 31.0, 22.4, 19.5, .6, scroll=True)
    # The Lady chapel with its dome.
    around = np.array(chapel.exterior.coords)[::-1]
    for a, b in zip(around[:-1], around[1:]):
        if a[0] < -40:
            side(m, a, b, 23.0, 9, low=13, ledges=((22.2, .8, .5),))
    t = np.radians(np.linspace(0, 84, 9))
    m.lathe((-47.6, 0, 0), [(8.7, 23.0), *((8.5 * np.cos(q), 23.2 + 8.6 * np.sin(q)) for q in t), (.9, 31.9), (.9, 33.0), (.1, 34.2)], 24, LEAD)
    # Low houses of the parish behind the choir.
    for g in shapely.get_parts(body.intersection(box(-60, 18.9, -31.5, 31))):
        if g.geom_type == "Polygon" and g.area > 20:
            c = ring_of(g, 1.0)
            for a, b in zip(c[:-1], c[1:]):
                side(m, a, b, 10.4, 4.4, win=(1.5, 0, 3.0), sill=2.4, arched=True, ledges=((9.8, .6, .4),))
            lean(m, c, g.buffer(-3).convex_hull if g.buffer(-3).area > 2 else g.centroid.buffer(.5), 10.4, 12.2, SLATE)
    # The ends of the transept: two orders, one on the other.
    for s, far in ((-1, -28.5), (1, 28.2)):
        F = Frame((0, far, 0), (0, s, 0))
        door = round_top(3.2, 7.0)
        m.relief(F, door, -.7, -.65, WOOD, sides=False)
        wall(m, F, 0, box(-8.6, -1.5, 8.6, 35.0), [door, opening(m, F, 0, round_top(4.2, 9.0, 0, 21.0), .6)], .7)
        order(m, F, (-7.0, -4.6, 4.6, 7.0), 0, 12.0, .75, 1.0, -8.8, 8.8, 2.8)
        order(m, F, (-7.0, -4.6, 4.6, 7.0), 15.2, 12.0, .65, .8, -8.6, 8.6, 2.4)
        pediment(m, F, 0, 29.6, 8.6, 4.0, 1.2, 1.2)
        m.ledge(F, -8.6, 8.6, 34.0, 1.0, 0, .7)
    # The front: a hall of columns below, a gallery above, between two towers that never matched.
    U, V, half = 63.4, 1.0, 14.6
    F = Frame((U, V, 0), (1, 0, 0))
    B = F.moved(z=-6.5)
    doors = [round_top(3.6, 9.0, x) for x in (-8.4, 0, 8.4)]
    for q in doors:
        m.relief(B, q, -.6, -.55, WOOD, sides=False)
        m.relief(B, q.buffer(.4).difference(q), 0, .25)
    wall(m, B, 0, box(-half - .5, -1.5, half + .5, 17.0), doors, .6)
    for i in range(6):
        m.block(F, -half, half, -1.5, 1.4 - i * .24, -6.5 + 0, .8 + i * .36)
    xs = np.linspace(-half + 1.4, half - 1.4, 8)
    order(m, F, xs, 1.4, 13.4, .95, -1.2, -half, half, 3.4, 1.0)
    for x in xs:
        column(m, F.at([x, 1.4], -4.4), .9, 13.4)
    for y in (14.8, 18.2, 33.0):
        for up in (UP, -UP):
            q = F.at(np.array([[-half, y], [half, y], [half, y], [-half, y]]), np.array([.2, .2, -6.6, -6.6]))
            m.quads([q], [up], STONE)
    step = xs[1] - xs[0]
    arches = [round_top(step - 1.9, 10.6, (a + b) / 2, 19.4, 6) for a, b in zip(xs[:-1], xs[1:])]
    A = F.moved(z=-1.7)
    wall(m, A, 0, box(-half, 18.2, half, 33.2), arches, .8)
    wins = [opening(m, B, 0, round_top(2.4, 7.0, x, 20.4)) for x in (-8.4, 0, 8.4)]
    wall(m, B, 0, box(-half, 17, half, 33.2), wins, .5)
    order(m, F, xs, 18.6, 12.6, .8, -.9, -half, half, 3.6, 1.0)
    m.rail(F, -half, half, 34.8, 1.8, .2, .3, 1.0)
    plane(m, [(U - 13, V - half, 35.0), (U - .5, V - half, 35.0), (U - .5, V + half, 35.0), (U - 13, V + half, 35.0)], LEAD)
    tent(m, (U - 6.8, V - half), (U - 6.8, V + half), 5.6, 35.2, 40.8, SLATE)
    for v, north in ((-21.4, True), (22.2, False)):
        ru, rv, u = 6.6, 7.0 if north else 6.2, 57.0

        def floors(k):
            out = [round_top(2.4, 7.4, 0, 21.0)] if k != 2 else []
            return out + ([round_top(2.4, 5.6, 0, 5.2)] if k in (0, 1 if not north else 3) else [])

        def pillars(T, w, k):
            if k != 2:
                for y, high, r in ((1.4, 13.4, .9), (18.6, 12.6, .8)):
                    for x in (-w + 1.3, w - 1.3):
                        m.lathe(T.at([x, y], .15), [(r * 1.4, 0), (r * 1.4, .6), (r, 1.0), (r * .86, high - 1.6), (r * 1.35, high - .3), (r * 1.35, high)], 10)
                    m.block(T, -w - .9, w + .9, y + high, y + high + 2.0, -.2, 1.1)
                    m.ledge(T, -w - 1.0, w + 1.0, y + high + 2.0, 1.4, 1.0, 1.0)
        tower(m, u, v, (ru, rv), -1.5, 37.0, floors, ((36.0, 1.0, .5),), 0, 0, pillars, finish=GLASS)
        # A square floor with a tall opening on each side, then a round one.
        r = 5.9 if north else 5.5
        top = 52.6 if north else 51.0

        def second(k):
            return [round_top(3.0, 9.4, 0, 40.2, 6)]

        def dress(T, w, k):
            for e in (-1, 1):
                for x in ((w - .8, w - 2.4) if north else (w - 1.3,)):
                    m.lathe(T.at([e * x, 38.4], .25), [(.75, 0), (.75, .5), (.55, .8), (.5, top - 41.6), (.8, top - 40.9), (.8, top - 40.6)], 8)
            m.block(T, -w - .5, w + .5, top - 2.2, top - .9, -.2, .9)
            if north:
                pediment(m, T, 0, top - .2, w * .8, 2.6, .8, 1.0)
        tower(m, u, v, r, 37.0, top, second, ((37.0, 1.2, .5), (top - .9, .9, .9)), 0, 0, dress)
        plane(m, [(u - r, v - r, top), (u + r, v - r, top), (u + r, v + r, top), (u - r, v + r, top)], LEAD)
        R, tall = (5.0, 70.0) if north else (4.9, 65.6)
        c = np.array([u, v, 0.0])
        m.lathe(c, [(R + .4, top), (R + .4, top + 1.6), (R, top + 1.8), (R, tall - 2.4), (R + .3, tall - 2.2), (R + .9, tall - 1.4), (R + .9, tall - .8), (R + .2, tall - .6)], 24)
        for i in range(8):
            a = i * np.pi / 4 + (0 if north else np.pi / 8)
            n = np.array([np.cos(a), np.sin(a), 0])
            G = Frame(c + n * (R * .985), n)
            q = round_top(1.9, 8.4 if north else 7.0, 0, top + 2.6)
            m.relief(G, q, .0, .06, DARK)
            m.relief(G, q.buffer(.25).difference(q), 0, .28)
            b = a + np.pi / 8
            n = np.array([np.cos(b), np.sin(b), 0])
            if north:
                for e in (-.13, .13):
                    n = np.array([np.cos(b + e), np.sin(b + e), 0])
                    m.lathe(c + n * (R + .15), [(.5, top + 1.8), (.36, top + 2.4), (.34, tall - 3.6), (.55, tall - 2.6)], 7)
        m.lathe(c, [(R + .5, tall - .6), (R + .5, tall + 1.0), (R + .2, tall + 1.0), (R + .2, tall)], 24)
        m.lathe(c, [(R + .2, tall), (.1, tall + .7)], 24, LEAD)
        for x in (-1, 1):
            for y in (-1, 1):
                m.lathe((u + x * (r - .6), v + y * (r - .6), top), [(.7, 0), (.7, 1.2), (.35, 1.5), (.75, 2.6), (.3, 3.4), (.1, 4.4)], 8)


# --- Saint-Eustache -------------------------------------------------------------------------------------

def eustache(m, plans):
    whole = shapely.union_all(plans).buffer(.4).buffer(-.35)
    house = lambda g: g.intersection(box(-60, 8.6, -20.5, 30)).difference(Point(-26, 0).buffer(20.8, quad_segs=8))
    body = whole.intersection(box(-41, -26, 38.4, 26)).difference(house(whole))
    ring = ring_of(max(shapely.get_parts(body.buffer(.3).buffer(-.3)), key=lambda q: q.area), 1.2)
    front = lambda p: p[0] > 36.0
    ends = lambda p: abs(p[0]) < 7.2 and abs(p[1]) > 19.0

    def tall(F, x, s):
        w = min(s - 2.2, 3.4)
        return [window(m, F, 0, w, 3.4, 5.4, x, 3.0, 2 if w > 2 else 1, .5, .3)] if w > .8 else []
    low = dict(top=20.4, pitch=6.2, win=(3.4, 4.2, 6.4), sill=11.2, count=3, butt=(1.2, 1.1, 18.6, 5.4), ledges=((1.6, .4, .3), (9.6, .7, .45), (19.6, .8, .5)), more=tall)
    high = dict(top=37.4, pitch=6.2, low=19, win=(3.8, 6.2, 9.0), sill=25.4, count=3, butt=(1.0, .5, 35.4, 0), ledges=((36.6, .8, .6),), rail=37.6)
    cross(m, ring, 7.0, -25.4, 38.2, (6.9, -21.3, 21.2), low, 22.4, high, 47.7, lambda p: front(p) or ends(p), 7)
    for s in (-1, 1):
        for u in (13.0, 19.2, 25.4, 31.6, -13.2, -19.4, -25.4):
            flyer(m, (u, 0), (0, s), 7.0, 13.4, 33.6, 28.4, 20.6, .4, 4.6)
            flyer(m, (u, 0), (0, s), 13.8, 19.6, 27.4, 23.6, 20.0, .4, 5.4)
    for a in np.arange(5) * 30 + 120:
        d = (np.cos(np.radians(a)), np.sin(np.radians(a)))
        flyer(m, (-25.4, 0), d, 7.0, 13.4, 33.6, 28.4, 20.6, .4, 4.6)
    # The ends of the transept, each with a rose between two stair towers.
    for s, far in ((-1, -21.3), (1, 21.2)):
        F = Frame((0, far, 0), (0, s, 0))
        eye = disc(0, 29.6, 4.2, 10)
        door = pointed(4.4, 4.6, 8.0, 0, 0, 8)
        m.relief(F, eye.difference(rose(0, 29.6, 4.15)), -.6, -.35)
        m.relief(F, eye, -.62, -.6, GLASS, sides=False)
        m.relief(F, disc(0, 29.6, 4.7, 10).difference(eye), 0, .35)
        m.relief(F, door, -.9, -.85, WOOD, sides=False)
        for i in range(3):
            m.relief(F, door.buffer(.5 + i * .5).difference(door.buffer(i * .5)).intersection(box(-9, 0, 9, 30)), 0, .3 + i * .25)
        rows = [window(m, F, 0, 1.7, 3.6, 5.0, x, 11.4, 1) for x in (-4.0, -1.35, 1.35, 4.0)] + [window(m, F, 0, 1.7, 3.0, 4.2, x, 18.4, 1) for x in (-4.0, -1.35, 1.35, 4.0)]
        wall(m, F, 0, box(-6.9, -1.5, 6.9, 37.6), [eye, door, *rows], .6)
        for y in (10.0, 17.2, 23.6, 36.8):
            m.ledge(F, -6.9, 6.9, y, .6, 0, .45)
        m.rail(F, -6.9, 6.9, 37.6, 1.2, .3)
        m.relief(F, Polygon([(-6.6, 37.6), (6.6, 37.6), (0, 48.0)]).difference(round_top(1.6, 3.6, 0, 39.6)), -1.4, -1.0, back=True)
        gable(m, F, 0, 37.6, 6.8, 10.8, -.9, .5, 0, .8, 1.0)
        for e in (-1, 1):
            spirelet(m, (e * 7.4, far - s * .4), 1.6, -1.5, 41.0, 48.4, finish=LEAD)
    # The Lady chapel, round, with a small bell tower on its roof.
    u, r = -45.8, 7.4
    c = curve(u, 1.2, r, 62, 298, 8)
    for a, b in zip(c[:-1], c[1:]):
        side(m, a, b, 19.6, 6, win=(2.2, 5.0, 7.4), sill=6.4, count=2, butt=(.9, .9, 17.6, 4.0), ledges=((1.6, .4, .3), (18.8, .8, .5)))
    m.lathe((u, 1.2, 19.6), [(r + .4, 0), (r - 1.4, 2.6), (2.4, 5.6), (2.2, 7.4)], 14, SLATE)
    m.lathe((u + 2, 2.0, 0), [(2.2, 24.0), (2.2, 33.4), (2.6, 33.8), (2.6, 34.4), (1.7, 35.4), (.9, 37.2), (.2, 38.6), (.04, 41.0)], 8, LEAD, True, .39)
    for i in range(8):
        a = i * np.pi / 4
        n = np.array([np.cos(a), np.sin(a), 0])
        m.relief(Frame(np.array([u + 2, 2.0, 0]) + n * 2.05, n), round_top(.9, 4.6, 0, 27.6), 0, .06, DARK)
    for g in shapely.get_parts(house(whole).buffer(-.2).buffer(.2)):
        if g.geom_type == "Polygon" and g.area > 25:
            c = ring_of(g, 1.0)
            for a, b in zip(c[:-1], c[1:]):
                side(m, a, b, 13.0, 4.0, win=(1.3, 0, 3.0), sill=2.6, arched=True, ledges=((6.6, .4, .25), (12.4, .6, .4)), more=lambda F, x, s: [opening(m, F, 0, box(x - .6, 8.0, x + .6, 10.4))] if s > 2 else [])
            lean(m, c, g.buffer(-2.5).convex_hull if g.buffer(-2.5).area > 2 else g.centroid.buffer(.5), 13.0, 14.6, LEAD)
    # The front came two hundred years later, with columns; only its north tower was finished.
    U = 48.4
    F = Frame((U, 0, 0), (1, 0, 0))
    B = F.moved(z=-4.6)
    door = round_top(3.8, 8.6)
    m.relief(B, door, -.6, -.55, WOOD, sides=False)
    wall(m, B, 0, box(-8.6, -1.5, 8.6, 36.0), [door, opening(m, B, 0, round_top(4.4, 9.6, 0, 18.6), .6)], .6)
    pairs = (-7.4, -5.5, 5.5, 7.4, -2.6, 2.6)
    order(m, F, pairs, .6, 12.6, .8, -1.0, -8.6, 8.6, 3.0, .9)
    order(m, F, pairs, 16.6, 11.6, .7, -1.0, -8.6, 8.6, 2.8, .9)
    m.block(F, -8.6, 8.6, -1.5, .6, -4.6, .8)
    for y in (13.2, 16.4, 28.2, 31.0):
        for up in (UP, -UP):
            m.quads([F.at(np.array([[-8.6, y], [8.6, y], [8.6, y], [-8.6, y]]), np.array([-.2, -.2, -4.7, -4.7]))], [up], STONE)
    pediment(m, F, 0, 31.0, 8.8, 5.0, -.1, 4.5)
    plane(m, [(38.0, -8.6, 37.8), (U - 4.5, -8.6, 36.0), (U - 4.5, 8.6, 36.0), (38.0, 8.6, 37.8)], LEAD)
    for v, north in ((-14.9, True), (13.8, False)):
        ru, rv, u = 7.2, 6.3 if north else 5.2, 41.2
        top = 51.6 if north else 31.6

        def floors(k):
            if k == 2:
                return [round_top(3.0, 8.4, 0, 38.4)] if north else []
            return [round_top(2.2, 5.0, 0, 5.0), round_top(2.2, 6.4, 0, 19.6)] + ([round_top(3.0, 8.4, 0, 38.4)] if north else [])

        def pillars(T, w, k):
            if k == 2 and not north:
                return
            for y, high in ((.6, 12.6), (16.6, 11.6), (36.6, 11.0))[:3 if north else 2]:
                for e in (-1, 1):
                    for x in (w - 1.0, w - 2.7):
                        m.block(T, e * x - .6, e * x + .6, y, y + high, 0, .45)
                m.block(T, -w - .3, w + .3, y + high, y + high + 1.6, -.1, .6)
                m.ledge(T, -w - .4, w + .4, y + high + 1.6, 1.2, .5, .8)
        tower(m, u, v, (ru, rv), -1.5, top, floors, (), 0, 0, pillars, finish=GLASS if not north else DARK)
        plane(m, [(u - ru, v - rv, top), (u + ru, v - rv, top), (u + ru, v + rv, top), (u - ru, v + rv, top)], LEAD)
        for n, w, o in (((1, 0), rv, ru), ((-1, 0), rv, ru), ((0, 1), ru, rv), ((0, -1), ru, rv)):
            m.rail(Frame((u + n[0] * o, v + n[1] * o, 0), (*n, 0)), -w, w, top, 1.4, .2, .25, .9)


# --- Saint-Germain-l'Auxerrois -----------------------------------------------------------------------------

def auxerrois(m, plans):
    whole = shapely.union_all(plans).buffer(.4).buffer(-.35)
    body = whole.intersection(box(-50, -26, 30.2, 26))
    ring = ring_of(max(shapely.get_parts(body), key=lambda q: q.area), 1.0)
    front = lambda p: p[0] > 28.6
    ends = lambda p: abs(p[0]) < 5.4 and abs(p[1]) > 16.5
    low = dict(top=9.4, pitch=4.9, win=(2.9, 3.0, 5.0), sill=2.8, count=2, butt=(.8, 1.0, 8.8, 4.2), ledges=((1.4, .3, .2), (8.9, .5, .35)), rail=9.5)
    high = dict(top=21.4, pitch=4.9, low=9, win=(2.7, 3.4, 5.4), sill=14.6, count=2, butt=(.7, .45, 19.8, 3.0), ledges=((20.8, .6, .4),), rail=21.5)
    cross(m, ring, 5.7, -27.0, 30.0, (5.1, -17.6, 19.4), low, 12.8, high, 28.2, lambda p: front(p) or ends(p), 5)
    for s in (-1, 1):
        for u in (10.0, 14.9, 19.8, 24.7, -7.4, -12.3, -17.2, -22.1, -27.0):
            if not (s > 0 and -13 < u < -4):
                flyer(m, (u, 0), (0, s), 5.7, 11.4, 18.8, 14.6, 10.4, .28, 4.0)
    for a in np.arange(4) * 36 + 126:
        flyer(m, (-27.0, 0), (np.cos(np.radians(a)), np.sin(np.radians(a))), 5.7, 10.4, 18.8, 14.6, 10.4, .28, 4.0)
    for s, far in ((-1, -17.6), (1, 19.4)):
        F = Frame((0, far, 0), (0, s, 0))
        big = pointed(5.6, 5.4, 9.6, 0, 9.6, 8)
        door = pointed(2.8, 3.2, 5.2, 0, 0, 7)
        m.relief(F, door, -.6, -.55, WOOD, sides=False)
        m.relief(F, big, -.62, -.6, GLASS, sides=False)
        m.relief(F, big.difference(shapely.union_all([rose(0, 15.6, 2.6, 8), *[pointed(1.1, 2.2, 2.9, (i - 1.5) * 1.3, 9.9, 3) for i in range(4)]])), -.6, -.35)
        m.relief(F, big.buffer(.35).difference(big), 0, .25)
        wall(m, F, 0, box(-5.1, -1.5, 5.1, 21.5).union(Polygon([(-5.1, 21.5), (5.1, 21.5), (0, 28.4)])), [big, door], .6)
        gable(m, F, 0, 21.5, 5.4, 7.6, .2, .4, 0, .6, .8)
        gable(m, F, 0, 5.4, 2.2, 3.4, .5, .3, .4, .5)
        m.rail(F, -5.1, 5.1, 21.5, 1.0, .5)
        for e in (-1, 1):
            m.block(F, e * 5.2 - .7, e * 5.2 + .7, -1.5, 19.6, -.6, 1.0)
            m.pinnacle(F.at([e * 5.2, 19.4], .2), 1.2, 7.0)
    # The old bell tower beside the choir.
    r = 3.4
    tower(m, -8.6, 9.2, r, 6, 32.6, lambda k: [round_top(1.1, 4.6, x, 24.4) for x in (-1.2, 1.2)], ((13.0, .4, .3), (22.6, .5, .3), (31.8, .8, .5)), .4, .2)
    plane(m, [(-8.6 - r, 9.2 - r, 32.6), (-8.6 + r, 9.2 - r, 32.6), (-8.6 + r, 9.2 + r, 32.6), (-8.6 - r, 9.2 + r, 32.6)], LEAD)
    for n in ((1, 0), (0, 1), (-1, 0), (0, -1)):
        m.rail(Frame((-8.6 + n[0] * r, 9.2 + n[1] * r, 0), (*n, 0)), -r, r, 32.6, 1.1, .3)
    # The front: a rose under a gable, a turret on each side.
    F = Frame((30.4, 0, 0), (1, 0, 0))
    eye = disc(0, 17.6, 3.4, 10)
    m.relief(F, eye.difference(rose(0, 17.6, 3.35)), -.6, -.35)
    m.relief(F, eye, -.62, -.6, GLASS, sides=False)
    m.relief(F, disc(0, 17.6, 3.8, 10).difference(eye), 0, .25)
    doors = [pointed(3.6, 3.6, 6.2, 0, 0, 7), pointed(1.9, 2.8, 4.2, -9.6, 0, 5), pointed(1.9, 2.8, 4.2, 9.6, 0, 5)]
    for q in doors:
        m.relief(F, q, -.7, -.65, WOOD, sides=False)
        m.relief(F, q.buffer(.5).difference(q).intersection(box(-14, 0, 14, 20)), 0, .35)
    wall(m, F, 0, box(-5.8, -1.5, 5.8, 22.4).union(Polygon([(-5.8, 22.4), (5.8, 22.4), (0, 28.6)])), [eye, doors[0]], .6)
    m.ledge(F, -5.8, 5.8, 12.6, .5, 0, .35)
    m.rail(F, -5.8, 5.8, 22.4, 1.0, .4)
    gable(m, F, 0, 22.4, 5.6, 6.8, .1, .4, 0, .6, .8)
    for s in (-1, 1):
        x0, x1 = sorted((s * 5.8, s * 18.6))
        wall(m, F, 0, box(x0, -1.5, x1, 10.4), [doors[1 if s < 0 else 2], window(m, F, 0, 2.6, 2.4, 4.2, s * 14.6, 3.6, 2)], .6)
        m.relief(F, Polygon([(x0, 10.4), (x1, 10.4), ((x0 + x1) / 2, 13.8)]), -.5, 0)
        m.ledge(F, x0, x1, 9.8, .5, 0, .35)
        m.rail(F, x0, x1, 10.4, 1.0, .3)
        spirelet(m, (30.6, s * 6.4), 1.15, -1.5, 25.0, 33.0, finish=STONE)
        for x in (s * 12.2, s * 18.2):
            m.block(F, x - .5, x + .5, -1.5, 10.6, -.4, 1.1)
            m.pinnacle(F.at([x, 10.4], .3), 1.0, 5.0)
    # The porch before it: open arches under a balustrade.
    u1, w = 37.0, 11.0
    P = Frame((u1, .4, 0), (1, 0, 0))
    arches = [pointed(4.4, 3.8, 6.8, 0, 0, 8), *[pointed(3.4, 3.6, 6.2, s * 4.9, 0, 7) for s in (-1, 1)], *[pointed(2.0, 3.4, 5.2, s * 8.8, 0, 6) for s in (-1, 1)]]
    wall(m, P, 0, box(-w, -1.5, w, 9.0), arches, .9)
    m.relief(P, box(-w, -1.5, w, 9.0).difference(shapely.union_all(arches)), -.95, -.9, back=True, front=False, sides=False)
    for q in arches:
        m.relief(P, q.buffer(.3).difference(q).intersection(box(-14, 1, 14, 20)), 0, .22)
    m.ledge(P, -w, w, 8.6, .5, 0, .4)
    m.rail(P, -w, w, 9.1, 1.2, .3)
    for x in (-10.6, -7.1, -2.5, 2.5, 7.1, 10.6):
        m.block(P, x - .35, x + .35, -1.5, 8.6, 0, .55)
        m.pinnacle(P.at([x, 8.8], .3), .8, 4.4)
    for s in (-1, 1):
        S = Frame(((u1 + 30.4) / 2, .4 + s * w, 0), (0, s, 0))
        q = pointed(3.6, 3.6, 6.2, 0, 0, 7)
        wall(m, S, 0, box(-3.4, -1.5, 3.4, 9.0), [q], .8)
        m.ledge(S, -3.4, 3.4, 8.6, .5, 0, .4)
        m.rail(S, -3.4, 3.4, 9.1, 1.2, .3)
    for y, n in ((9.0, UP), (8.4, -UP)):
        m.quads([[(30.4, .4 - w, y), (u1, .4 - w, y), (u1, .4 + w, y), (30.4, .4 + w, y)]], [n], LEAD if y > 8.7 else STONE)


# --- The Sacre-Coeur on Montmartre -----------------------------------------------------------------

def summit(m, at, size):
    """The stone crosses above the lanterns."""
    F = Frame(at, (1, 0, 0))
    r = size * .065
    for w, y, top in ((.065, -.1, 1.), (.34, .585, .715)):
        m.relief(F, box(-w * size, y * size, w * size, top * size), -r, r, back=True)


def cupola(m, u, v, big=False):
    """A drum, the stone courses of the dome and a lantern with an open colonnade."""
    r, base, spring, tip, count = (11.5, 28, 47, 69, 24) if big else (5.9, 17, 31, 43, 12)
    at = np.array([u, v, 0.])
    y = spring - (7.4 if big else 6.6)
    m.lathe(at, [(r, base), (r, y - 1.3), (r + .55, y - .9), (r + .55, y - .4), (r, y), (r, spring),
                 (r + .4, spring + .2), (r + .4, spring + .65), (r, spring + .75)], count * 2)
    for i in range(count):
        a = i * 2 * np.pi / count
        normal = np.array([np.cos(a), np.sin(a), 0])
        F = Frame(at + r * normal, normal)
        for x in (-.58, .58):
            pin = round_top(.81, spring - y - 2.4, x, y + 1.1, 2)
            m.relief(F, pin, -.1, .035, GLASS, sides=False)
            m.relief(F, pin.buffer(.15, join_style="mitre").difference(pin), -.1, .23, sides=False)
        m.block(F, -1.6, 1.6, y + .6, y + .9, -.15, .35)
        if big:
            m.block(F, -.64, .64, y - 6, y - 1.9, -.1, .07, GLASS)
    # Narrow bands of masonry sit on the smooth curve of the dome.
    shell = [(1., 0.), (.97, .17), (.89, .37), (.74, .57), (.54, .76), (.30, .92), (.17, 1)]
    shell = [(r * q, spring + .65 + (tip - spring - .65) * t) for q, t in shell]
    sides = 32 if big else 20
    m.lathe(at, shell, sides)
    for radius, y in shell[1:-1]:
        m.lathe(at, [(radius - .08, y - .11), (radius + .10, y), (radius - .24, y + .19)], sides)
    width, rise = (1.92, 12.6) if big else (1.13, 7.1)
    profile = [(1.15, -.05), (.94, .08), (.96, .14), (1.12, .17), (1.1, .22), (0, .22),
               (0, .51), (1.05, .51), (1.12, .54), (1, .61), (.78, .70), (.12, .83), (0, .84)]
    m.lathe(at, [(width * q, tip + rise * z) for q, z in profile], 12)
    for a in np.arange(10) * np.pi / 5:
        m.lathe(at + width * .83 * np.array([np.cos(a), np.sin(a), 0]), [(width * .13, tip + rise * z) for z in (.21, .52)], 5)
    summit(m, at + UP * (tip + rise * .81), rise * .22)


def riders(m, F, s):
    """The bronze figures at either end of the porch, facing the city."""
    x = s * 10.7
    m.block(F, x - 1.0, x + 1.0, 12.1, 14.2, -3.1, .9)
    m.ledge(F, x - 1.13, x + 1.13, 13.9, .45, .86, .34)
    # Haunches, barrel, neck and head. The long axis of the horse runs out from the wall.
    def mass(y, z, a, b, h):
        m.lathe(F.at([x, y], z), [(0, -h), (.83, -.6 * h), (1, 0), (.83, h * .65), (0, h)], 8, BRONZE, wide=(a, b))
    mass(16.1, -1, 1.52, .56, .74)
    mass(16.97, .05, .55, .4, 1.05)
    mass(17.67, .6, .72, .29, .41)
    for e in (-1, 1):
        for z in (-2.05, -.13):
            m.lathe(F.at([x + e * .3, 14.2], z), [(.18, 0), (.105, .35), (.14, 1), (.31, 1.8)], 6, BRONZE)
        m.lathe(F.at([x + e * .2, 17.85], .24), [(.11, 0), (.03, .44)], 5, BRONZE)
    m.statue(F, x, 16, -1.2, 3.2, BRONZE)
    m.block(F, x + .56, x + .68, 17.1, 19.8 if s > 0 else 18.5, -.8, -.68, BRONZE)
    m.block(F, x + .21, x + .73, 17.82, 18.03, -1.23, -.67, BRONZE)


def porch(m):
    """The narthex projects beyond the surveyed footprint. Keep the three portals and both sides open."""
    piers = []
    F = Frame((38.6, 0, 0), (1, 0, 0))
    arches = []
    for x in (-6.7, 0., 6.7):
        a = round_top(5.58, 15.1, x, -5, 8)
        arches.append(a)
        for rim, out in ((.23, .42), (.47, .24)):
            m.relief(F, a.buffer(rim, join_style="mitre").difference(a), 0, out)
        # Beaded arches and carved keystones.
        angles = np.linspace(.08, np.pi - .08, 21)
        beads = np.column_stack([x + np.cos(angles) * 3.16, 7.31 + np.sin(angles) * 3.16])
        m.buds(F.at(beads, .24), (.14, .14, .15))
        m.relief(F, Polygon([(x - .21, 10.1), (x + .21, 10.1), (x + .39, 11.06), (x - .39, 11.06)]), -.1, .53)
        # Recessed timber doors at the far end of each vault.
        door = round_top(4.3, 13., x, -5)
        m.relief(F, door.buffer(.39, join_style="mitre").difference(door), -6.2, -5.68)
        m.relief(F, door, -6.2, -6.05, WOOD)
        m.relief(F, door.intersection(box(x - 3, 5.84, x + 3, 9)), -6.05, -5.99, GLASS)
        for t in np.arange(1, 8) * (np.pi / 8):
            line = LineString([(x, 5.84), (x + 2.16 * np.cos(t), 5.84 + 2.16 * np.sin(t))])
            m.relief(F, line.buffer(.055, cap_style="flat"), -6.02, -5.93, BRONZE)
        m.block(F, x - .069, x + .069, -4.5, 6, -6.1, -5.98, DARK)
        for y in (1.4, 4.65, 5.79):
            m.block(F, x - 2.1, x + 2.1, y, y + .15, -6.1, -5.98, DARK)
        for e in (-1, 1):
            for y in (.11, 1.84, 3.33):
                panel = box(x + e * 1.08 - .77, y, x + e * 1.08 + .77, y + 1.14)
                m.relief(F, panel.difference(panel.buffer(-.095, join_style="mitre")), -6.08, -5.94, WOOD)
            m.buds(F.at([x + e * .25, 1.28], -5.95), (.12, .13, .13), BRONZE)
    # The inner faces of the vaults remain visible when looking out from the doors.
    m.relief(F, box(-11.65, -4.5, 11.65, 12.55).difference(shapely.union_all(arches)), -1.4, 0, back=True)
    for x in (-10.7, -3.35, 3.35, 10.7):
        outer = abs(x) > 10
        w = .95 if outer else .57
        m.block(F, x - w, x + w, -4.5, 6.65, -1.7, .16)
        m.ledge(F, x - w, x + w, 6.65, .65, .12, .55)
        piers.append(box(36.9, x - w, 39.05, x + w))
        if not outer:
            for d in (-.31, .31):
                column(m, F.at([x + d, -.4], .32), .25, 7.12)
    m.relief(F, box(-11.65, 10.32, 11.65, 12.6), -6.6, -.15, back=True)
    for s in (-1, 1):
        T = Frame((35.45, s * 11.65, 0), (0, s, 0))
        m.relief(T, box(-3.15, -4.5, 3.15, 11.6).difference(round_top(4.25, 14.5, 0, -5)), -.97, 0, back=True)
        piers.append(box(32.3, s * 11.15 - .5, 33.4, s * 11.15 + .5))
        riders(m, F, s)
    m.ledge(F, -11.8, 11.8, 11.3, .71, 0, .6)
    m.rail(F, -9.75, 9.75, 12.35, .91, .21, step=.86)
    return piers


def sacre_coeur(m, plans):
    # The low aisles follow the outline of the radiating chapels. The transept cuts through both sides.
    outline = shapely.union_all(plans).intersection(box(-52, -30, 25, 30))
    ring = parted(ring_of(max(shapely.get_parts(outline), key=lambda g: g.area), .9), 10.6)
    transept = lambda p: abs(p[0]) < 10.6
    for a, b in zip(ring[:-1], ring[1:]):
        if min(a[0], b[0]) > 23 or transept((a + b) / 2):
            continue
        side(m, a, b, 15.6, pitch=4.2, low=-5, win=(1.61, 0, 5.2), sill=4.8, arched=True,
             ledges=((1.3, .5, .2), (11.5, .52, .46), (15.0, .65, .48)))
    inner = shapely.union_all([box(-29, -10.6, 26, 10.6), box(-10.6, -24.8, 10.6, 24.8), Point(-29, 0).buffer(10.6)])
    lean(m, ring, inner, 15.55, 20.25, LEAD, transept)
    for direction, extent in (((1, 0, 0), 32.45), ((0, -1, 0), 25.1), ((0, 1, 0), 25.4), ((-1, 0, 0), 29.0)):
        front = direction[0] == 1
        F = Frame((0, 0, 0), direction)
        w = 10.6
        G = F.moved(z=extent)
        m.relief(F, box(-w, -4.5, w, 26.22), 0, extent, front=direction[0] == -1)
        m.ledge(G, -w, w, 25.62, .68, 0, .57)
        for s in (-1, 1):
            plane(m, [F.at([0, 32.25], 0), F.at([0, 32.25], extent), F.at([s * w, 26.2], extent), F.at([s * w, 26.2], 0)], LEAD)
        if direction[0] == -1:
            continue
        pediment(m, G, 0, 26, w, 6.45, .48)
        y = 13.55 if front else 7.5
        m.ledge(G, -w, w, y - .46, .52, 0, .54)
        recesses = []
        for x in (-6.35, 0, 6.35):
            crown = 23.85 if x else 24.85
            a = round_top(4.54, crown - y, x, y)
            recesses.append(a)
            m.relief(G, a, -.73, -.67, sides=False)
            m.relief(G, a.buffer(.48, join_style="mitre").difference(a), -.1, .49)
            m.relief(G, a.buffer(.85, join_style="mitre").difference(a).intersection(box(-w, 20, w, 26)), -.1, .27)
            glass = round_top(1.47, crown - 3.1 - y, x, y + .42)
            m.relief(G, glass, -.67, -.62, GLASS, sides=False)
            m.relief(G, glass.buffer(.26, join_style="mitre").difference(glass), -.7, -.38)
            for height in np.arange(y + 1.5, crown - 3, 1.6):
                m.block(G, x - .72, x + .72, height, height + .075, -.66, -.58, LEAD)
            for s in (-1, 1):
                m.lathe(G.at([x + s * 2.32, y], .38), [(.36, 0), (.23, .42), (.23, crown - y - 2.82),
                                                       (.37, crown - y - 2.27)], 8)
        wall(m, G, 0, box(-w, -4.5, w, 26.22), recesses, .7)
        for s in (-1, 1):
            at = G.at([9.85 * s, 0], -.54)
            m.lathe(at, [(1.61, -3.5), (1.61, 21), (1.85, 21.8), (1.29, 23), (1.29, 27), (1.48, 27.3),
                         (1.29, 28), (1.29, 31), (1.41, 31.2), (1.2, 32), (.83, 33.1), (0, 34.1)], 8, flat=True, turn=np.pi / 8)
            for sill in (23.6, 28.7):
                m.block(G, s * 9.85 - .17, s * 9.85 + .17, sill, sill + 1.44, .6, .68, DARK)
            summit(m, at + 33.9 * UP, 1.1)
        if front:
            # Christ in a gabled niche above the three arches.
            m.relief(G, box(-3, 25.7, 3, 34.2), -.6, 1.2, back=True)
            pediment(m, G, 0, 34, 3.1, 1.9, 1.42)
            niche = round_top(3.66, 7.4, 0, 26.5)
            m.relief(G, niche, 1.22, 1.3, LEAD, sides=False)
            m.relief(G, niche.buffer(.4, join_style="mitre").difference(niche), 1.19, 1.72)
            m.saint(G, 0, 26.72, 1.97, 5.63)
            m.ledge(G, -3.16, 3.16, 25.73, .72, 1.0, 1.54)
            for s in (-1, 1):
                column(m, G.at([2.31 * s, 26.25], 1.65), .28, 5.44)
    m.lathe((-29, 0, 0), [(10.58, 17.5), (10.58, 22.3), (10.93, 22.7), (10.6, 23), (9.17, 26),
                           (7.2, 28.6), (4.32, 30.7), (0, 32.25)], 24, LEAD)
    for s in (-1, 1):
        # The lower fronts below the smaller domes.
        F = Frame((25, s * 15.22, 0), (1, 0, 0))
        side(m, (25, s * 15.22 - 4.93), (25, s * 15.22 + 4.93), 12, 3, -5, (1.3, 0, 6.8), 2.6, arched=True)
        a = round_top(8.7, 9.15, 0, 9.7)
        m.relief(F, a, -4.71, 0)
        m.relief(F, a.buffer(.38, join_style="mitre").difference(a), -.2, .28)
        petals = rose(0, 14.9, 2.18, 8)
        m.relief(F, disc(0, 14.9, 2.23, 6), .02, .05, GLASS)
        m.relief(F, disc(0, 14.9, 2.48, 6).difference(petals), .04, .18, sides=False)
        m.ledge(F, -4.8, 4.8, 11.5, .77, 0, .5)
        for u in (-15.3, 14.15):
            cupola(m, u, s * 14.26)
    cupola(m, -.47, .19, True)

    # The campanile stands at the north end, along the Rue du Chevalier-de-la-Barre.
    holes = lambda k: [round_top(1.87, 11.8, x, y, 3) for y in (37.5, 51.4) for x in (-2.9, 0, 2.9)]
    def slits(F, w, k):
        for y in (6, 16, 25):
            for x in (-1.36, 1.36):
                m.relief(F, round_top(.75, 4.2, x, y, 2), 0, .04, GLASS, sides=False)
    tower(m, -55.9, 0, 6.28, -5, 65.5, holes, [(y, .94, .55) for y in (13, 31.5, 36, 50, 64.5)], corner=.66, more=slits)
    m.lathe((-55.9, 0, 0), [(8.91, 65.4), (7.9, 69.25), (5.68, 71.8)], 4, flat=True, turn=np.pi / 4)
    m.lathe((-55.9, 0, 0), [(5.9, 69), (5.3, 72.3), (4.1, 74.4), (2.31, 77), (1.5, 79), (1.5, 81), (0, 83)], 16)
    summit(m, (-55.9, 0, 82.4), 3.4)
    return porch(m)


# --- Where they stand -------------------------------------------------------------------------------------------------

#        the crossing (Lambert 93), direction of u (degrees from the east), level of its ground (m above the sea), its ground plans in the survey
PLACES = {
    "germain": (651171.0, 6861752.6, 165.4, 35.7, ("0000000241937884", "0000000241936804")),
    "sulpice": (651196.5, 6861423.5, 186.0, 35.0, ("0000000241937855", "0000000241937856", "0000000241937858", "0000000241937859", "0000000253245361")),
    "eustache": (651956.3, 6862795.5, 171.6, 34.2, ("0000000245159751", "0000000245159798", "0000000245185630", "0000000245185631")),
    "auxerrois": (651673.24, 6862364.93, 167.5, 34.6, ("0000000227876612", "0000000245184933", "0000000253248238")),
    "sacre_coeur": (651824.0, 6865384.0, -86.1, 123.6, ("0000000253248827", "0000000253248831", "0000000253248847"))}


def build(name, homes, survey):
    """homes: (ground plan, whether it is a church or a tower) of all buildings; survey: the ends of the names in the survey -> ground plan.
    Returns the same as churches.build: triangles, normals, finishes, the ground plan, the numbers of the buildings it replaces."""
    x, y, angle, ground, names = PLACES[name]
    o, a = np.array([x, y]), np.radians(angle)
    turn = np.array([[np.cos(a), np.sin(a)], [-np.sin(a), np.cos(a)]])
    zone = shapely.union_all([survey[k] for k in names])
    gone = [i for i, (g, _) in enumerate(homes) if g.distance(zone) < 1 and g.intersection(zone).area > .5 * g.area]
    m = Model()
    piers = globals()[name](m, [shapely.transform(homes[i][0], lambda q: rotate_plan(q - o, turn)) for i in gone])
    p, n, f = (np.concatenate(q) for q in (m.p, m.n, m.f))
    ok = np.linalg.norm(np.cross(p[:, 1] - p[:, 0], p[:, 2] - p[:, 0]), axis=1) > 1e-7
    t3 = np.array([[*turn[0], 0], [*turn[1], 0], [0, 0, 1]])
    floor = [homes[i][0].buffer(.05) for i in gone]
    if name == "sacre_coeur":
        f[f == STONE] = TRAVERTINE
        floor += [shapely.transform(g, lambda q: rotate_plan(q, turn.T) + o) for g in piers]
    return p[ok] @ t3 + [*o, ground], n[ok] @ t3, f[ok], shapely.union_all(floor), gone
