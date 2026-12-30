"""Famous graves for bake.py: Père-Lachaise, Montmartre and Montparnasse, with Bartholomé's Monument aux Morts and the Mur des Fédérés. Made like the statues of monuments_gardens.py: GARDENS has a line per grave.

Places come from the list of graves in Wikidata (right to about 5 m), moved off the paths that the game has there: each looks at the path before it. Beaujour's cone was measured in the laser scan. Along the avenues of Montmartre some places are only right to the division.
As in 1984: Morrison still has the bust of 1981, and Nijinsky, Dalida and Berger have no monument yet. The rows of plain graves between them are those of parks.tombs.
"""
import math

import numpy as np
import shapely
from shapely.geometry import LineString, Point, Polygon, box

import figures
import monuments_centre as MC
import fronts as FR
import monuments_gardens as GA
import palaces as PA
import pedestals as PD
from churches_west import TRAVERTINE as MARBLE
from fire_stations import GATE_GREEN, VINE
from louvre import BRONZE, CLAY, flat
from monuments import ROSE, SCARLET, limb
from monuments_gardens import face, headed, piece, stood
from monuments_south import CONCRETE
from notre_dame import DARK, IRON, STONE, Frame, Model, pointed, wall
from palaces import VERDIGRIS
from pedestals import BACK, FRONT, GRANITE, LEFT, RIGHT, UP, boards, circle, field, group, grown, moulded, pedestal, slab, steps, turned, words
from towers import BROWN, SMOKE

USES = (figures, PD, GA, FR)
REACH = 700.0
TILE, GOLD, ROCK = 7, 8, 28
GREY = CONCRETE                                                            # grey granite
BLACK = SMOKE                                                              # polished granite


# --- Parts of graves -------------------------------------------------------------------------------------------------------------------------

def ledger(m, a, b, high=.35, finish=GRANITE, at=(0.0, 0.0), foot=STONE):
    """A flat stone on a low kerb."""
    moulded(m, slab(a + .12, b + .12, o=at), [(0, -.5), (0, .12)], foot)
    moulded(m, slab(a, b, o=at), [(0, .12), (0, high - .03), (-.03, high)], finish)


def chest(m, a, b, z0, z1, finish=STONE, ears=True, slope=.06):
    """A sarcophagus: sides that lean, a lid with a rim, and ears at its corners."""
    moulded(m, slab(a, b), [(0, z0), (0, z0 + .08), (-slope, z0 + .14), (-slope * .2, z1 - .3), (.03, z1 - .26), (.07, z1 - .2), (.07, z1 - .1), (0, z1 - .06), (-a * .5, z1 + .06)], finish)
    if ears:
        for u in (-1, 1):
            for v in (-1, 1):
                m.buds((u * (a - .02), v * (b - .02), z1 - .02), (.13, .13, .15), finish)


def lying(m, name, x, y, z, high, finish, F=FRONT, flip=False):
    """On the back; the head at the left of whoever looks along F, its middle at x."""
    figures.put(m, F, name, x - .13 * high / figures.TALL * (-1 if flip else 1), y, z, high, finish, flip=flip)


def railing(m, a, b, high=.95, step=.14, at=(0.0, 0.0), z=0.0):
    """Around a grave."""
    q = [tuple(p) for p in np.array(slab(a, b, o=at).exterior.coords)[:-1]]
    PD.fence(m, [*q, q[0]], high, step, z=z)


def chapel(m, a=1.25, b=.95, high=3.2, finish=STONE, door=GATE_GREEN, name=(), top="gable", cross=True):
    """One of the small houses of the dead: a door, a gable, a cross."""
    moulded(m, slab(a + .12, b + .12), [(0, -.8), (0, .3), (-.05, .36)], finish, top=True)
    moulded(m, slab(a, b), [(0, .3), (0, high - .35), (.07, high - .28), (.07, high - .16), (.15, high - .1), (.15, high)], finish)
    w = min(.42, b * .5)
    F = FRONT.moved(z=a)
    m.relief(F, box(-w - .14, .36, w + .14, high - .75).difference(box(-w, .36, w, high - .9)), 0, .06, finish)
    m.relief(F, box(-w, .36, w, high - .9), 0, .012, door)
    m.relief(F, shapely.union_all([box(-.025, 1.35, .025, 2.0), box(-.17, 1.72, .17, 1.77)]), .01, .03, IRON)
    if name:
        words(m, F, name, high - .62, .13)
    if top == "gable":
        for G, k in ((FRONT, 1), (BACK, 1)):
            m.relief(G.moved(z=a + .15), Polygon([(-b - .15, high), (b + .15, high), (0, high + b * .62)]), -.3, 0, finish, back=True)
        FR.gable_roof(m, (-a + .1, 0), (a - .1, 0), b + .02, high, high + b * .55, finish, .1)
    else:
        moulded(m, slab(a + .1, b + .1), [(0, high), (-.1, high + .12), (-b * .7, high + .4)], finish)
    if cross:
        cross_(m, F.moved(y=high + b * .55 if top == "gable" else high + .35), .8)
    return slab(a + .12, b + .12)


def cross_(m, F, high, finish=STONE, wide=.09):
    m.relief(F, shapely.union_all([box(-wide, -.1, wide, high), box(-high * .32, high * .55, high * .32, high * .55 + wide * 2)]), -.14, 0, finish, back=True)


def obelisk(m, half, z0, z1, finish):
    """Four slanted sides and a point."""
    moulded(m, slab(half, half), [(0, z0), (-half * .32, z1 - half * 1.2), (-half * .98, z1)], finish)


def medallion(m, F, x, y, r, finish=BRONZE, who="coat_stand", rim=None):
    """A head in a round frame."""
    m.relief(F, Point(x, y).buffer(r, 6).difference(Point(x, y).buffer(r * .84, 6)), 0, .05, rim if rim is not None else finish)
    face(m, F, who, x, y - r * .05, .0, r * 1.15, finish, .7)


# --- Père-Lachaise ---------------------------------------------------------------------------------------------------------------------------

def chopin(m):
    """Clésinger, 1850: Euterpe weeps over a broken lyre, on a tall block with the composer's medallion."""
    moulded(m, slab(1.15, .85), [(.05, -.6), (.05, .18), (0, .22)], STONE)
    pedestal(m, slab(.5, .5, o=(-.3, 0)), .2, 2.05, STONE, .1, .45, .3)
    medallion(m, FRONT.moved(z=.2), 0, 1.2, .3, MARBLE)
    figures.put(m, FRONT, "mourn_sit", 0, 2.05, -.32, 1.62, MARBLE, turn=10)
    limb(m, [(-.05, -.25, 2.12), (.05, -.38, 2.45), (0, -.3, 2.8)], (.04, .035, .03), MARBLE, 5)                    # the lyre
    limb(m, [(.05, -.12, 2.12), (.1, .02, 2.4), (.05, -.05, 2.6)], (.04, .035, .03), MARBLE, 5)
    for e in (-1, 1):
        moulded(m, slab(.11, .11, o=(1.0, e * .72)), [(0, .2), (0, 1.0), (.03, 1.06), (-.08, 1.18)], STONE)
        PD.fence(m, [(1.0, e * .62), (-1.0, e * .78)], .8, .13, z=.2)
    PD.fence(m, [(1.02, -.62), (1.02, .62)], .8, .11, z=.2)
    flowers(m, [(.6, -.4), (.65, .3), (.35, .62)], .22)
    return slab(1.2, .92)


def fit(name, wide, high):
    """The height of letters that a stone of this width has room for."""
    return min(high, wide / (.95 * max(map(len, name))))


def flowers(m, places, z=0.0, luck=0):
    """Chrysanthemums in pots: white, pink, red."""
    for k, (u, v) in enumerate(places):
        m.lathe((u, v, z), [(.085, 0), (.12, .18), (0, .18)], 7, CLAY)
        c = (MARBLE, ROSE, FR.CREAM, SCARLET)[(k + luck) % 4]
        PD.ellipsoid(m, (u, v, z + .24), (.17, .17, .12), VINE, 8)
        n = np.arange(16)
        a, up = n * 2.4, np.sqrt(1 - ((n + .5) / 17) ** 2)
        r = .175 * (n + .5) / 17
        m.buds(np.column_stack([u + r * np.cos(a), v + r * np.sin(a), z + .25 + .13 * up]), (.05, .05, .032), c)


def wilde(m):
    """Epstein, 1912: a winged messenger flies along a block of twenty tons, his wings laid back in rows."""
    a, b = .72, 1.75
    moulded(m, slab(a + .25, b + .25), [(0, -.6), (0, .22)], STONE)
    moulded(m, slab(a - .12, b), [(0, .22), (0, 2.75)], STONE)
    F = FRONT.moved(z=a - .12)
    for k in range(6):                                                    # the wing: long feathers one above the other
        y = 2.62 - .27 * k
        for j in range(3):
            x0, x1 = -.75 + .8 * j + .05 * k, -.75 + .8 * (j + 1) + .05 * k + (.12 if j < 2 else 0)
            q = Polygon([(x0, y), (min(x1, b), y), (min(x1 + .06, b), y - .22), (x0 + .08, y - .24)])
            m.relief(F, q, 0, .2 - .012 * k - .03 * j, STONE)
    p = lambda *q: F.at([(x, y) for x, y, _ in q], np.array([z for _, _, z in q]))
    pts = lambda *q: np.array([F.at([x, y], z) for x, y, z in q])
    limb(m, pts((-1.15, 2.05, .12), (-.95, 1.72, .16), (-.55, 1.32, .16), (-.2, 1.05, .14)), (.17, .24, .25, .2), STONE, 9)              # chest and belly
    limb(m, pts((-.2, 1.05, .16), (.35, .95, .22), (.55, .55, .16), (.95, .42, .12)), (.2, .16, .12, .07), STONE, 8)                       # the legs, bent
    limb(m, pts((-.25, .95, .1), (.2, .72, .16), (.45, .38, .12), (.8, .3, .1)), (.17, .14, .1, .06), STONE, 8)
    limb(m, pts((-1.05, 1.95, .2), (-.75, 2.05, .24), (-.2, 1.95, .24), (.25, 1.8, .22)), (.12, .1, .08, .07), STONE, 7)                   # an arm, laid back
    piece(m, turned(0, (a - .1, 0)).moved(), "hercules", lambda x, y, z: y > 1.5, -1.32, 2.0, .1, 2.6, STONE, turn=-55, origin=(0, 1.5, .03))
    m.relief(turned(-90, (a - .1, -1.32)).moved(z=0), box(-.35, 2.45, .15, 2.95), -.12, .12, STONE, back=True)                               # the crown with the deadly sins
    return slab(a + .28, b + .28)


def balzac(m):
    """The bust by David d'Angers, with a bronze book and a pen."""
    moulded(m, slab(1.0, .8), [(0, -.5), (0, .25)], GREY)
    pedestal(m, slab(.42, .46, o=(-.35, 0)), .25, 2.25, GREY, .09, .4, .3)
    PD.bust(m, FRONT, 0, 2.25 + .45, -.35, .88, "coat_wide", BRONZE)
    words(m, FRONT.moved(z=.07), ("BALZAC",), 1.35, .15)
    m.relief(FRONT.moved(z=.09), box(-.26, .72, .26, 1.02), 0, .08, BRONZE)
    limb(m, [(.2, -.28, .8), (.2, .3, 1.12)], (.012, .025), BRONZE, 5)
    railing(m, 1.0, .8, .7)
    return slab(1.05, .85)


def abelard(m):
    """The neo-Gothic canopy of 1817, put together from pieces of an abbey: three arches in front, four on the side, a gable on each, and the two of them inside with folded hands."""
    a, b, z, eave, top = 2.45, 2.0, .55, 3.7, 6.0
    foot, _ = steps(m, slab(a + .25, b + .25), 3, .18, .3)
    lid_ = slab(a + .25, b + .25)
    moulded(m, lid_, [(0, -.6), (0, z)], STONE)
    for G, half, deep, n in ((FRONT, b, a, 3), (BACK, b, a, 3), (LEFT, a, b, 4), (RIGHT, a, b, 4)):
        F, w = G.moved(z=deep), 2 * (half - .3) / n
        holes = []
        for k in range(n):
            x = -half + .3 + w * (k + .5)
            r = w / 2 - .06
            holes += [box(x - r, 0, x + r, 2.5), Polygon(circle_pts(x, 2.55, r, pointed_=True)).buffer(0)]
            for e in (-1, 1):                                              # cusps: the arch has three leaves
                holes[-1] = holes[-1].difference(Point(x + e * r, 2.72).buffer(r * .3))
        q = Polygon([(-half, 2.35), (half, 2.35), (half, eave), (0, top), (-half, eave)]).difference(shapely.union_all(holes + [Point(0, 4.35).buffer(.42)]))
        m.relief(F, q, -.32, 0, STONE, back=True)
        m.relief(F, Point(0, 4.35).buffer(.5).difference(Point(0, 4.35).buffer(.42)), 0, .06, STONE)
        for k in range(6):
            t = k * math.pi / 3
            m.relief(F, Point(.27 * math.cos(t), 4.35 + .27 * math.sin(t)).buffer(.15, 3).difference(Point(.27 * math.cos(t), 4.35 + .27 * math.sin(t)).buffer(.1, 3)), -.2, -.08, STONE, back=True)
        for e in (-1, 1):                                                  # crockets up the gable
            c, d = np.array([e * (half + .05), eave - .05]), np.array([0, top + .15])
            m.relief(F, LineString([c, d]).buffer(.09, cap_style="flat"), -.36, .08, STONE, back=True)
            for t in np.linspace(.12, .9, 7):
                m.buds(F.at(c + (d - c) * t + [e * .06, .1], -.13), (.08, .08, .09), STONE)
        m.pinnacle(F.at([0, top + .05], -.14), .2, .8)
        for k in range(n + 1):                                             # bundles of thin columns
            x = -half + .3 + w * k
            if 0 < k < n:
                m.lathe(F.at([x, z], -.16), [(.13, 0), (.13, .1), (.075, .2), (.07, 1.62), (.12, 1.75), (.16, 1.88)], 8, STONE)
    for e in (-1, 1):
        for g in (-1, 1):
            at = (e * (a - .12), g * (b - .12))
            moulded(m, slab(.24, .24, o=at), [(0, z), (0, eave + .1), (.05, eave + .2)], STONE)
            m.pinnacle((*at, eave + .2), .36, 1.7)
    for p, q, h in (((-a, 0), (a, 0), b), ((0, -b), (0, b), a)):
        FR.gable_roof(m, p, q, h - .1, eave, top - .1, STONE, .02)
    moulded(m, slab(.45, .45), [(0, top - .7), (0, top + .35), (.08, top + .45)], STONE)
    m.pinnacle((0, 0, top + .45), .7, 2.2)
    flat(m, slab_poly(a - .3, b - .3), 3.65, STONE)
    chest(m, 1.25, .75, z, z + .95, STONE, ears=False)
    for e, name in ((-1, "lie_robe"), (1, "lie_gown")):
        lying(m, name, 0, z + .98, e * .33, 1.7, MARBLE, F=LEFT)
    railing(m, a + 1.1, b + 1.1, 1.15)
    return slab(a + 1.15, b + 1.15)


def slab_poly(a, b, o=(0.0, 0.0)):
    return box(o[0] - a, o[1] - b, o[0] + a, o[1] + b)


def circle_pts(x, y, r, pointed_=False, n=8):
    """The upper half of an arch as points; pointed: two arcs that meet."""
    if not pointed_:
        t = np.linspace(0, math.pi, 2 * n)
        return [(x + r * math.cos(k), y + r * math.sin(k)) for k in t]
    R = 1.5 * r
    end = math.acos((R - r) / R)
    t = np.linspace(0, end, n)
    right = [(x + r - R + R * math.cos(k), y + R * math.sin(k)) for k in t]
    return right + [(2 * x - p, q) for p, q in right[-2::-1]]


def perier(m):
    """Cortot and Leclère, 1837: the prime minister who died of cholera, in the middle of the round place. Force, Eloquence and Justice stand in the sides."""
    foot, z = steps(m, slab(1.75, 1.75), 2, .2, .4)
    moulded(m, slab(1.6, 1.6), [(0, z), (0, z + .5), (-.1, z + .62), (-.1, z + 1.6), (.05, z + 1.75), (.05, z + 1.9), (-.15, z + 2.0)], STONE)
    moulded(m, slab(1.3, 1.3), [(0, 2.3), (0, 5.2), (.1, 5.3), (.1, 5.45), (.28, 5.6), (.28, 5.8), (.05, 5.9)], STONE)
    for k, (F, half) in enumerate(boards(1.3, 1.3)):
        m.relief(F, box(-half + .02, 2.4, half - .02, 5.15).difference(box(-.6, 2.7, .6, 4.8)), 0, .12, STONE)
        if k:
            figures.put(m, F, ("gown_rest", "gown_step", "saint_woman", "gown_raise")[k], 0, 2.72, .02, 1.85, STONE)
        else:
            words(m, F, ("CASIMIR", "PERIER"), 3.9, .155)
    moulded(m, slab(1.0, 1.0), [(0, 5.9), (0, 6.5), (.1, 6.6), (.1, 6.75)], STONE)
    figures.put(m, FRONT, "coat_wide", 0, 6.75, 0, 2.75, BRONZE)
    ring = circle(3.9, 32)
    PD.fence(m, list(ring.exterior.coords), .95, .16)
    return ring.buffer(.05)


def moliere(m):
    """1817: Molière's stone chest on four thick posts, La Fontaine's beside it with his fox, behind one railing."""
    for e in (-1, 1):
        o = (0, e * 1.55)
        moulded(m, slab(1.05, .8, o=o), [(0, -.5), (0, .4), (-.06, .46)], STONE)
        if e < 0:
            for u in (-.7, .7):
                for v in (-.45, .45):
                    moulded(m, slab(.2, .2, o=(u, o[1] + v)), [(.06, .46), (0, .8), (-.04, 1.4), (.03, 1.46), (.03, 1.55)], STONE)
            q = [(0, 1.55), (.04, 1.62), (0, 1.66), (0, 2.2), (.1, 2.28), (.1, 2.4), (0, 2.44)]
            moulded(m, slab(1.0, .72, o=o), q, STONE)
            for u in (-1, 1):
                for v in (-1, 1):
                    m.buds((u * 1.0, o[1] + v * .74, 2.45), (.17, .17, .2), STONE)
            m.lathe((0, o[1], 2.44), [(.16, 0), (.1, .1), (.09, .2), (.3, .38), (.36, .42), (.3, .45), (0, .42)], 14, STONE)
            words(m, turned(0, (1.08, o[1])), ("MOLIERE",), 2.3, .12)
        else:
            moulded(m, slab(.85, .62, o=o), [(0, .46), (0, 1.5), (.1, 1.58), (.1, 1.72), (-.25, 1.95)], STONE)
            words(m, turned(0, (.86, o[1])), ("LA FONTAINE",), 1.2, .09)
            F = turned(0, (0, o[1]))
            pts = lambda *q: np.array([F.at([x, y], z) for x, y, z in q])
            limb(m, pts((.42, 2.05, 0), (.25, 2.12, 0), (-.1, 2.2, 0), (-.3, 2.32, .02), (-.42, 2.42, .08), (-.52, 2.38, .16)), (.06, .11, .11, .1, .07, .02), BRONZE, 7)     # the fox
            limb(m, pts((.4, 2.1, 0), (.6, 2.0, .05), (.72, 1.97, .1)), (.05, .07, .01), BRONZE, 6)
            for x in (-.18, .22):
                for z in (-.07, .07):
                    limb(m, pts((x, 2.12, z), (x, 1.94, z)), (.05, .03), BRONZE, 5)
    for u in (-1.35, 1.35):
        m.block(turned(0, (u, 0)), -2.65, 2.65, .1, .62, -.18, .18, VINE)                    # a hedge
    railing(m, 1.75, 2.95, 1.5, .16)
    return slab(1.8, 3.0)


def noir(m):
    """Dalou, 1891: the journalist as he fell, shot by a cousin of the emperor, his hat beside him."""
    moulded(m, slab(1.35, .72), [(.06, -.5), (.06, .12), (0, .16), (0, .5)], STONE)
    moulded(m, slab(1.2, .6), [(0, .5), (0, .54)], BRONZE)
    lying(m, "lie_coat", 0, .53, .05, 1.78, BRONZE, F=RIGHT)
    m.lathe((.72, -.36, .54), [(.2, 0), (.2, .02), (.12, .03), (.125, .24), (0, .24)], 14, BRONZE)
    flowers(m, [(1.05, .42), (-1.05, -.4)], .5)
    return slab(1.42, .8)


def kardec(m):
    """1870: a dolmen of raw granite over the bust of the founder of spiritism. There are always flowers."""
    ledger(m, 1.5, 1.6, .22, STONE)
    for k, (u, v, a, b) in enumerate(((-.95, 0, .3, .75), (.05, -1.0, .75, .33), (.05, 1.0, .75, .33))):
        PD.boulder(m, _lump(u, v, a, b), 2.15, GREY, k + 3, .12, 6)
    PD.rocks(m, [(0, 0, 2.05, 1.75, .75)], GREY, 21)
    pedestal(m, slab(.24, .26, o=(-.25, 0)), .2, 1.1, GREY, .05, .2, .14)
    PD.bust(m, FRONT, 0, 1.1 + .3, -.25, .56, "coat_stand", BRONZE)
    for v in (-.8, .8):
        moulded(m, slab(.12, .12, o=(1.35, v)), [(0, .2), (0, .85), (-.08, .95)], GREY)
    s = np.linspace(-.8, .8, 9)
    limb(m, np.column_stack([np.full(9, 1.35), s, .78 - .22 * (1 - (s / .8) ** 2)]), np.full(9, .025), IRON, 5)
    flowers(m, [(.6, -.35), (.75, 0), (.55, .38), (.95, .22), (.95, -.25)], .22, 1)
    return slab(1.55, 1.65)


def _lump(u, v, a, b):
    t = np.arange(10) * math.pi / 5
    r = 1 + .08 * np.sin(t * 3 + u * 5 + v * 7)
    return Polygon(np.column_stack([u + a * r * np.sign(np.cos(t)) * np.abs(np.cos(t)) ** .6, v + b * r * np.sign(np.sin(t)) * np.abs(np.sin(t)) ** .6]))


def gericault(m):
    """Étex, 1884: the painter lies on his tomb with palette and brush; his Raft of the Medusa is on the front in bronze."""
    moulded(m, slab(1.05, 1.35), [(0, -.5), (0, .3), (-.08, .36)], STONE)
    pedestal(m, slab(.72, 1.0), .36, 2.35, STONE, .1, .3, .3)
    for F, half in boards(.72, 1.0):
        PD.panel(m, F, half - .16, .85, 1.95, BRONZE, 4)
    moulded(m, slab(.62, .95), [(0, 2.35), (0, 2.45)], BRONZE)
    figures.put(m, FRONT, "river", -.3, 2.42, 0, 1.62, BRONZE)
    railing(m, 1.05, 1.35, .7)
    return slab(1.1, 1.4)


def delacroix(m):
    """A Roman chest of black lava stone, as he wished: without emblem, bust or statue."""
    moulded(m, slab(1.35, 1.95), [(0, -.5), (0, .16)], STONE)
    moulded(m, slab(.8, 1.4), [(.05, .16), (.05, .3), (0, .34), (0, .95)], STONE)
    moulded(m, slab(.72, 1.35), [(.08, .95), (.08, 1.08), (0, 1.14), (-.04, 1.75), (0, 1.95), (.1, 2.0), (.1, 2.1), (.02, 2.14), (.06, 2.22), (-.06, 2.32)], BLACK)
    for e in (-1, 1):
        limb(m, [(-.74, e * 1.3, 2.36), (.74, e * 1.3, 2.36)], (.13, .13), BLACK, 10)
    words(m, FRONT.moved(z=.7), ("EVGENE DELACROIX",), 1.48, .15, finish=FR.CREAM)
    for k in range(9):
        m.lathe((1.25, -1.6 + .4 * k, .16), [(.05, 0), (.035, .12), (.04, .4), (.05, .5), (0, .54)], 6, GATE_GREEN)
    m.block(turned(0, (1.25, 0)), -1.85, 1.85, .55, .6, -.03, .03, GATE_GREEN)
    return slab(1.4, 2.0)


def musset(m):
    """The poet's bust under a small arch, between two low wings. The willow he asked for has always died."""
    moulded(m, slab(.75, 1.5), [(0, -.5), (0, .35), (-.05, .4)], STONE)
    F = FRONT.moved(z=.25)
    for e in (-1, 1):
        c = shapely.union_all([box(e * .95 - .42, .4, e * .95 + .42, 1.55), shapely.affinity.scale(Point(e * .95, 1.55).buffer(.42, 5), 1, .7)])
        m.relief(F, c, -.5, 0, STONE, back=True)
        m.relief(F, box(e * .95 - .28, .7, e * .95 + .28, 1.4), 0, .03, MARBLE)
    niche = shapely.union_all([box(-.4, 1.75, .4, 2.75), Point(0, 2.75).buffer(.4)])
    m.relief(F, box(-.62, .4, .62, 3.3).difference(niche), -.5, .12, STONE, back=True)
    m.relief(F, box(-.42, 1.7, .42, 3.2), -.5, -.4, STONE)
    m.relief(F, shapely.affinity.scale(Point(0, 3.25).buffer(.76, 8), 1, .62).intersection(box(-1, 3.25, 1, 4)), -.55, .2, STONE, back=True)
    m.block(F, -.72, .72, 3.12, 3.28, -.55, .22, STONE)
    PD.bust(m, F, 0, 2.05, -.12, .8, "coat_stand", MARBLE)
    railing(m, .95, 1.5, .8, at=(.25, 0))
    return slab(1.2, 1.6)


def raspail(m):
    """Étex, 1854: his wife died while he was in prison. Her ghost, all veil, reaches up to the bars of his cell."""
    chap = slab_poly(1.05, 1.1)
    moulded(m, slab(1.15, 1.2), [(0, -.8), (0, .35), (-.06, .4)], STONE)
    moulded(m, slab(1.0, 1.05), [(0, .4), (-.04, 3.35), (.06, 3.42), (.06, 3.55), (.14, 3.62), (.14, 3.75)], STONE)
    m.relief(FRONT.moved(z=1.1), shapely.affinity.scale(Point(0, 3.75).buffer(1.0, 6), 1, .32).intersection(box(-2, 3.75, 2, 5)), -2.1, 0, STONE, back=True)
    F = FRONT.moved(z=.97)
    m.relief(F, box(-.6, 2.35, .6, 3.05), 0, .01, DARK)
    for x in np.linspace(-.52, .52, 6):
        m.block(F, x - .025, x + .025, 2.35, 3.05, 0, .06, IRON)
    m.block(F, -.6, .6, 2.67, 2.72, 0, .07, IRON)
    figures.put(m, FRONT, "saint_woman", .35, .4, 1.42, 1.95, MARBLE, turn=165)
    limb(m, F.at([(.3, 1.95), (.1, 2.2), (-.1, 2.5)], .22), (.1, .07, .05), MARBLE, 6)
    railing(m, .75, 1.2, .8, at=(1.65, 0))
    return slab_poly(1.8, 1.3, (.6, 0))


def demidoff(m):
    """Quaglia, 1819: a countess of the iron works of the Urals, high above a slope: a rough base with the hammers and sables of her arms, and an open temple of white marble on top."""
    a, b = 2.7, 3.5
    moulded(m, slab(a + .5, b + .5), [(0, -4.6), (0, -.2), (-.08, 0)], STONE)
    moulded(m, slab(a + .2, b + .2), [(0, 0), (0, 1.9), (.12, 2.0), (.12, 2.2), (-.1, 2.3)], STONE)
    for F, half in boards(a + .2, b + .2):                                 # courses of rough blocks
        for k in range(4):
            y = .08 + .45 * k
            for x in np.arange(-half + .05 + (.45 if k % 2 else 0), half - .5, .92):
                m.relief(F, box(x, y, min(x + .86, half - .05), y + .4), 0, .09, STONE)
    moulded(m, slab(a, b), [(0, 2.3), (0, 3.2), (.1, 3.3), (.1, 3.45)], STONE)
    for F, half in boards(a, b):
        for x in np.arange(-half + .7, half - .3, 1.2):
            m.relief(F, Point(x, 2.78).buffer(.3, 5).difference(Point(x, 2.78).buffer(.2, 5)), 0, .06, STONE)
            m.buds(F.at([x, 2.78], .03), (.16, .16, .1), STONE)
    n = 0
    for u in (-a + .45, a - .45):
        for v in np.linspace(-b + .45, b - .45, 4):
            m.lathe((u, v, 3.45), [(.36, 0), (.36, .1), (.3, .16), (.25, 2.9), (.3, 2.95), (.38, 3.05), (.38, 3.15)], 14, MARBLE)
    for v in (-b + .45, b - .45):
        m.lathe((0, v, 3.45), [(.36, 0), (.36, .1), (.3, .16), (.25, 2.9), (.3, 2.95), (.38, 3.05), (.38, 3.15)], 14, MARBLE)
    moulded(m, slab(a, b), [(0, 6.6), (0, 7.05), (.05, 7.05), (.05, 7.4), (.25, 7.55), (.25, 7.7), (0, 7.75), (-1.2, 8.0)], MARBLE)
    PD.lid(m, slab(a, b), 6.6, MARBLE, up=False)
    chest(m, .7, 1.25, 3.45, 4.75, MARBLE)
    m.buds((0, 0, 4.95), (.35, .5, .2), MARBLE)
    return slab(a + .55, b + .55)


def faure(m):
    """Saint-Marceaux, 1900: the president lies dead under the flag."""
    moulded(m, slab(.95, 1.55), [(0, -.5), (0, .2)], STONE)
    moulded(m, slab(.72, 1.35), [(.06, .2), (.06, .32), (0, .38), (0, .9), (.05, .95), (.05, 1.02)], GRANITE)
    lying(m, "lie_shroud", 0, 1.03, 0, 1.85, BRONZE)
    limb(m, [(.56, -1.2, 1.06), (.56, 1.25, 1.06)], (.025, .02), BRONZE, 5)                # the staff of the flag
    words(m, FRONT.moved(z=.72), ("FELIX FAURE",), .6, .13)
    return slab(1.0, 1.6)


def foy(m):
    """Vaudoyer and David d'Angers, 1831: the general speaks under a small temple."""
    a, b = 1.35, 1.6
    foot, z = steps(m, slab(a + .35, b + .35), 2, .2, .35)
    moulded(m, slab(a + .3, b + .3), [(0, z), (0, z + .5), (-.1, z + .6), (-.12, 3.4), (0, 3.5), (0, 3.7), (-.15, 3.8)], STONE)
    for k, (F, half) in enumerate(boards(a + .18, b + .18)):
        PD.panel(m, F, half - .2, 2.45, 3.3, STONE, k + 2)
    F = FRONT.moved(z=a + .19)
    m.relief(F, box(-.45, .42, .45, 1.35), 0, .02, DARK)
    words(m, F, ("AU GENERAL", "FOY"), 2.15, .18)
    for u in (-1, 1):
        for v in (-1, 1):
            m.lathe((u * (a - .25), v * (b - .25), 3.8), [(.3, 0), (.3, .1), (.24, .16), (.19, 2.9), (.28, 3.0), (.28, 3.12)], 14, STONE)
    moulded(m, slab(a, b), [(0, 6.9), (0, 7.4), (.18, 7.52), (.18, 7.66)], STONE)
    PD.lid(m, slab(a, b), 6.92, STONE, up=False)
    for F in (FRONT, BACK):
        m.relief(F.moved(z=a + .18), Polygon([(-b - .18, 7.66), (b + .18, 7.66), (0, 8.35)]), -.2, 0, STONE, back=True)
    FR.gable_roof(m, (-a, 0), (a, 0), b + .1, 7.66, 8.3, STONE, .08)
    figures.put(m, FRONT, "saint", 0, 3.8, 0, 2.35, MARBLE)
    railing(m, a + 1.1, b + 1.1, .95)
    return slab(a + 1.15, b + 1.15)


def croce(m):
    """Dumilâtre, 1881: the two balloonists who suffocated at 8,600 m, hand in hand under one cloth."""
    moulded(m, slab(1.05, 1.6), [(0, -.5), (0, .2)], STONE)
    moulded(m, slab(.82, 1.35), [(.08, .2), (.08, .34), (0, .4), (0, .92), (.06, .98), (.06, 1.08)], STONE)
    for e in (-1, 1):
        lying(m, "lie_shroud", 0, 1.08, e * .36, 1.72, VERDIGRIS, flip=False)
    x = np.linspace(-1.05, 1.05, 22)                                       # the cloth hangs down over the edge in folds
    for k, (a, b) in enumerate(zip(x[:-1], x[1:])):
        low = [1.08 - .22 - .07 * math.sin(q * 2.3 + 1) for q in (a, b)]
        m.relief(FRONT.moved(z=.885), Polygon([(a, low[0]), (b, low[1]), (b, 1.1), (a, 1.1)]), 0, .02 + .025 * (k % 2), VERDIGRIS)
    m.block(FRONT, -1.05, 1.05, 1.08, 1.105, .5, .915, VERDIGRIS)
    words(m, FRONT.moved(z=.82), ("CROCE SPINELLI ET SIVEL",), .54, .085, finish=IRON)
    return slab(1.1, 1.65)


def beaujour(m):
    """1836: a diplomat's cone, 22 m high, the tallest grave of all."""
    m.lathe((0, 0, -1.0), [(4.35, 0), (4.35, 1.4), (4.15, 1.5), (4.05, 1.6), (4.05, 4.1), (4.25, 4.25), (4.5, 4.4), (4.5, 4.65), (3.7, 4.9), (3.45, 5.0), (3.45, 5.7), (3.6, 5.8), (3.6, 6.0), (3.2, 6.2)], 32, STONE)
    m.lathe((0, 0, 5.2), [(3.0, 0), (.85, 14.6)], 28, STONE)
    for k in range(1, 15):                                                 # a joint every metre
        r = 3.0 - 2.15 * k / 14.6
        m.lathe((0, 0, 5.2 + k), [(r + .005, -.02), (r + .03, 0), (r - .02, .025)], 28, STONE)
    m.lathe((0, 0, 19.8), [(.85, 0), (1.0, .1), (1.0, .3), (.8, .4), (.72, .5), (.7, 1.0), (.3, 1.9), (0, 2.4)], 16, STONE)
    F = FRONT.moved(z=4.0)
    m.relief(F, box(-.95, 0, .95, 3.0).difference(box(-.55, 0, .55, 2.35)), -.3, .35, STONE, back=True)
    m.relief(F, box(-.55, 0, .55, 2.35), 0, .06, GATE_GREEN)
    m.block(F, -1.1, 1.1, 2.75, 3.0, -.2, .5, STONE)
    words(m, F, ("BEAUJOUR",), 3.2, .22, out=.06)
    foot = circle(4.5, 32)
    return foot


def gobert(m):
    """David d'Angers, 1847: the general falls from his horse, shot by a Spaniard who holds the bridle."""
    foot, z = steps(m, slab(1.55, 1.05), 2, .18, .3)
    pedestal(m, slab(1.4, .85), z, 3.0, STONE, .14, .5, .4)
    for F, half in boards(1.4, .85):
        PD.panel(m, F, half - .18, 1.0, 2.4, MARBLE, 7)
    moulded(m, slab(1.3, .75), [(0, 3.0), (0, 3.12)], MARBLE)
    figures.put(m, FRONT, "ride_sword", 0, 3.12, -.2, 1.55, MARBLE, nod=-10)
    figures.put(m, FRONT, "push", .42, 3.12, .55, 1.35, MARBLE, turn=-130)
    return PD.grown(slab(1.55, 1.05), .7)


def aguado(m):
    """The banker who brought Rossini to Paris: Benevolence and the Arts beside a huge chest, on a base as high as a house."""
    moulded(m, slab(2.2, 2.6), [(0, -.8), (0, .5)], STONE)
    for F, half in boards(2.1, 2.5):                                       # the pierced parapet
        for x in np.arange(-half + .3, half - .2, .82):
            m.relief(F.moved(z=-.05), box(x - .32, .5, x + .32, 1.25).difference(shapely.union_all([Point(x + .13 * math.cos(t), .88 + .13 * math.sin(t)).buffer(.085, 3) for t in np.arange(6) * math.pi / 3])), -.12, 0, GRANITE, back=True)
        m.block(F.moved(z=-.05), -half, half, 1.25, 1.35, -.16, .04, GRANITE)
    moulded(m, slab(1.35, 1.6), [(.1, .5), (.1, .9), (0, 1.0), (0, 3.2), (.12, 3.3), (.12, 3.5), (-.1, 3.6)], STONE)
    words(m, FRONT.moved(z=1.35), ("AGUADO",), 2.3, .24)
    moulded(m, slab(1.05, .95), [(0, 3.6), (0, 4.0), (.05, 4.1)], STONE)
    chest(m, .75, 1.15, 4.1, 5.5, MARBLE)
    for e, name in ((-1, "gown_rest"), (1, "gown_step")):
        figures.put(m, FRONT, name, e * 1.28, 3.55, .35, 1.85, MARBLE, turn=-e * 18, flip=e > 0)
    return slab(2.25, 2.65)


def dorian(m):
    """Millet, 1874: the minister who had the cannons cast in the siege leans on a basket of earth, a gun at his feet."""
    bed = circle(2.1, 18)
    moulded(m, bed, [(0, -.4), (0, .3)], STONE)
    PD.rocks(m, [(1.55 * math.cos(a), 1.55 * math.sin(a), .25, .5, .4) for a in np.arange(8) * math.pi / 4], VINE, 4)
    m.lathe((0, 0, .3), [(.95, 0), (.95, .3), (.75, .45), (.72, 1.5), (.85, 1.6), (.95, 1.72), (.95, 1.85), (.7, 1.95)], 22, STONE)
    words(m, FRONT.moved(z=.74), ("DORIAN",), 1.35, .17)
    figures.put(m, FRONT, "coat_stand", .1, 2.25, .05, 2.2, BRONZE, turn=-18)
    m.lathe((-.1, .45, 2.25), [(.27, 0), (.3, .5), (.27, 1.0), (0, 1.0)], 12, BRONZE)
    limb(m, [(.55, -.5, 2.36), (.2, .5, 2.4)], (.1, .15), BRONZE, 9)
    return bed


def rodenbach(m):
    """Charlotte Dubray, 1902: the Belgian poet pushes up the stone and climbs out of his grave, a rose in his hand."""
    moulded(m, slab(1.05, .65), [(0, -.5), (0, .15)], GREY)
    PD.boulder(m, _lump(.35, 0, .62, .58), 1.3, GREY, 5, .06, 6)
    PD.boulder(m, _lump(-.6, 0, .38, .6), 1.95, GREY, 9, .08, 6)
    F = turned(0, (.35, 0))
    piece(m, F, "genius", lambda x, y, z: (y > .82) & (y < 1.62), -.12, 1.22, .12, 1.95, VERDIGRIS, turn=-20, origin=(0, .86, .1))
    q = m.p[-1].reshape(-1, 3)
    PD.ellipsoid(m, q[np.argmax(q[:, 2])], (.07, .07, .06), ROSE, 7)
    words(m, turned(0, (1.0, 0)), ("RODENBACH",), .8, .1, finish=IRON)
    return slab(1.1, .72)


def arago(m):
    """The astronomer's bust by David d'Angers, paid for by a collection in all countries."""
    moulded(m, slab(.6, .6), [(0, -.5), (0, .2)], STONE)
    moulded(m, slab(.42, .45), [(.08, .2), (.08, .45), (0, .5), (-.05, 2.1), (.03, 2.18), (.03, 2.3), (-.08, 2.36)], GREY)
    PD.bust(m, FRONT, 0, 2.36 + .52, 0, 1.05, "coat_stand", VERDIGRIS)
    words(m, FRONT.moved(z=.41), ("FRANCOIS", "ARAGO"), 1.65, .13, finish=IRON)
    ring = circle(1.45, 8)
    PD.fence(m, list(ring.exterior.coords), .9, .15)
    return ring


def arago_like(m, name=(), stone=GRANITE, who="coat_stand"):
    """A bronze bust on a pillar."""
    ledger(m, 1.05, .7, .28, STONE)
    pedestal(m, slab(.34, .36, o=(-.6, 0)), .28, 2.1, stone, .08, .3, .25)
    PD.bust(m, FRONT, 0, 2.1 + .38, -.6, .78, who, BRONZE)
    words(m, FRONT.moved(z=-.25), name, 1.1, fit(name, .62, .1))
    return slab(1.2, .85)


def marshal(m, name, high=5.2, finish=MARBLE, who="marshal"):
    """An obelisk with the head of one of Napoleon's marshals."""
    foot, z = steps(m, slab(.95, .95), 2, .18, .28)
    pedestal(m, slab(.8, .8), z, 1.7, finish, .1, .3, .25)
    obelisk(m, .58, 1.7, high, finish)
    medallion(m, FRONT.moved(z=.5), 0, 2.45, .3, finish, who)
    words(m, FRONT.moved(z=.8), (name,), 1.0, .17)
    railing(m, 1.45, 1.45, .85)
    return slab(1.5, 1.5)


def lefebvre(m):
    """The marshal and his wife, "Madame Sans-Gêne": two Fames crown his bust, and a serpent, for eternity, bites its tail."""
    moulded(m, slab(1.1, 1.6), [(0, -.5), (0, .3)], STONE)
    chest(m, .8, 1.35, .3, 2.0, MARBLE, ears=True)
    words(m, FRONT.moved(z=.78), ("LEFEBVRE",), 1.35, .19)
    moulded(m, slab(.28, .3), [(0, 1.95), (0, 2.25)], MARBLE)
    PD.bust(m, FRONT, 0, 2.25 + .36, 0, .7, "marshal", MARBLE)
    for e in (-1, 1):
        figures.put(m, FRONT, "gown_raise", e * .85, 2.0, 0, 1.15, MARBLE, turn=-e * 35, flip=e > 0, version="light")
    railing(m, 1.3, 1.8, .85)
    return slab(1.35, 1.85)


def temple_(m, a=.95, b=1.2, name=(), high=2.3, finish=STONE):
    """A block with a gable like a small temple."""
    moulded(m, slab(a + .2, b + .2), [(0, -.5), (0, .25)], finish)
    moulded(m, slab(a, b), [(.06, .25), (.06, .45), (0, .5), (0, high - .35), (.1, high - .25), (.1, high - .1)], finish)
    for F in (FRONT, BACK):
        m.relief(F.moved(z=a + .1), Polygon([(-b - .1, high - .1), (b + .1, high - .1), (0, high + .4)]), -.2, 0, finish, back=True)
    FR.gable_roof(m, (-a, 0), (a, 0), b + .02, high - .1, high + .35, finish, .08)
    if name:
        words(m, FRONT.moved(z=a), name, high * .62, .15)
    for e in (-1, 1):
        m.lathe((a + .02, e * (b - .16), .5), [(.13, 0), (.1, .08), (.09, high - 1.1), (.13, high - 1.0), (.14, high - .86)], 10, finish)
    return slab(a + .25, b + .25)


def morrison(m):
    """As it was from 1981 to 1988: a kerb around sand, a low block, and on it the bust that a Croatian sculptor brought along, chipped and painted by those who come."""
    for F, half in boards(1.1, .6):
        m.block(F, -half, half, -.3, .16, -.14, 0, STONE)
    moulded(m, slab(.26, .5, o=(-.8, 0)), [(0, -.3), (0, .72), (-.02, .74)], STONE)
    moulded(m, slab(.14, .2, o=(-.8, 0)), [(0, .74), (0, .9)], STONE)
    PD.bust(m, FRONT, 0, .9 + .22, -.8, .46, "coat_wide", MARBLE)
    m.relief(FRONT.moved(z=-.54), box(-.3, .32, .3, .52), 0, .02, BRONZE)
    flowers(m, [(-.3, -.3), (-.35, .05), (.0, .28), (.45, -.2), (.6, .3), (-.05, -.35)], .02, 2)
    for k in range(5):
        m.lathe((.2 + .13 * k, .35 - .11 * k, .0), [(.03, 0), (.03, .12), (0, .13)], 5, MARBLE)                                         # candles
    return slab(1.15, .65)


def flat_grave(m, name, finish=BLACK, a=1.05, b=.55, head=.75, cross=False, posies=2):
    """A plain modern grave: a polished slab with a name."""
    ledger(m, a, b, .38, finish)
    if head:
        moulded(m, slab(.09, b, o=(-a - .02, 0)), [(0, 0), (0, head), (-.03, head + .02)], finish)
        words(m, FRONT.moved(z=-a + .07), name, head - .2, .1, finish=FR.CREAM)
    if cross:
        for g in (box(-.6, -.04, .35, .04), box(-.35, -.27, -.27, -.04), box(-.35, .04, -.27, .27)):
            moulded(m, g, [(0, .38), (0, .42)], BRONZE)
    flowers(m, [(a * .7, -b * .6), (a * .5, b * .55), (a * .1, -b * .62)][:posies], .38, len(name[0]))
    return slab(a + .15, b + .15)


def bernhardt(m):
    """The actress lies under a plain stone chest on arches."""
    moulded(m, slab(1.3, 1.0), [(0, -.4), (0, .25)], STONE)
    F = FRONT.moved(z=1.05)
    for G, half, deep in ((FRONT, .75, 1.05), (BACK, .75, 1.05), (LEFT, 1.05, .75), (RIGHT, 1.05, .75)):
        r = half - .28
        hole = shapely.union_all([box(-r, .2, r, .85), shapely.affinity.scale(Point(0, .85).buffer(r, 6), 1, min(.55 / r, 1))])
        m.relief(G.moved(z=deep), box(-half, .25, half, 1.6).difference(hole), -.28, 0, STONE, back=True)
    moulded(m, slab(1.05, .75), [(0, 1.6), (.12, 1.7), (.12, 1.85), (-.2, 2.05)], STONE)
    PD.lid(m, slab(1.05, .75), 1.6, STONE, up=False)
    moulded(m, slab(.7, .38), [(0, .25), (0, .75), (.03, .8)], STONE)
    words(m, FRONT.moved(z=1.17), ("SARAH BERNHARDT",), 1.72, .075)
    return slab(1.35, 1.05)


def bizet(m):
    """Garnier drew the pillar, Dubois made the bust; harps and laurels in bronze."""
    ledger(m, 1.1, .75, .3, STONE)
    pedestal(m, slab(.36, .42, o=(-.65, 0)), .3, 2.35, STONE, .1, .4, .35)
    F = FRONT.moved(z=-.28)
    PD.bust(m, F, 0, 2.35 + .36, -.36, .72, "coat_stand", BRONZE)
    m.relief(F, Polygon([(-.16, .9), (.16, .9), (.24, 1.5), (.12, 1.7), (.15, 1.45), (.08, 1.05), (-.08, 1.05), (-.15, 1.45), (-.12, 1.7), (-.24, 1.5)]), 0, .05, BRONZE)
    words(m, F, ("GEORGES BIZET",), 1.92, .07)
    return slab(1.2, .85)


def michelet(m):
    """Mercié, 1882: History rises from her grave and points at his words: "L'histoire est une résurrection". He lies below."""
    moulded(m, slab(1.6, 1.7), [(0, -.6), (0, .3)], STONE)
    F = FRONT.moved(z=-.75)
    m.relief(F, box(-1.45, .3, 1.45, 4.1), -.55, 0, MARBLE, back=True)
    m.block(F, -1.6, 1.6, 4.1, 4.35, -.65, .16, STONE)
    m.relief(F, Polygon([(-1.6, 4.35), (1.6, 4.35), (0, 4.95)]), -.6, .1, STONE, back=True)
    words(m, F, ("L HISTOIRE", "EST UNE", "RESURRECTION"), 3.75, .15)
    figures.put(m, F, "gown_raise", .2, .95, .12, 2.2, MARBLE)
    moulded(m, slab(.55, 1.15, o=(.35, 0)), [(.05, .3), (0, .4), (0, .85), (.05, .95)], MARBLE)
    lying(m, "lie_robe", 0, .95, .35, 1.75, MARBLE)
    return slab(1.65, 1.75)


def nerval(m):
    """A column with an urn."""
    ledger(m, .8, .55, .25, STONE)
    pedestal(m, slab(.32, .32, o=(-.2, 0)), .25, 1.0, STONE, .07, .2, .15)
    m.lathe((-.2, 0, 1.0), [(.25, 0), (.25, .08), (.2, .14), (.17, 2.0), (.25, 2.1), (.26, 2.2)], 14, STONE)
    PD.vase(m, (-.2, 0, 3.2), .8, STONE)
    return slab(.92, .67)


def blanqui(m):
    """Dalou, 1885: the man who spent 33 years in prison lies under his shroud, one hand free, a crown of thorns on his feet."""
    moulded(m, slab(.72, 1.4), [(.08, -.4), (.08, .15), (0, .2), (0, .62)], GRANITE)
    lying(m, "lie_shroud", 0, .62, 0, 1.85, BRONZE)
    m.lathe((.05, .62, .82), [(.2, 0), (.24, .04), (.2, .08), (.16, .04), (.2, 0)], 12, BRONZE)
    words(m, FRONT.moved(z=.72), ("BLANQUI",), .34, .13)
    return slab(.85, 1.5)


def buzenval(m):
    """1871: a soldier of the line and a national guard keep watch over the dead of the siege."""
    foot, z = steps(m, slab(2.2, 2.2), 2, .18, .35)
    moulded(m, slab(2.0, 2.0), [(0, z), (0, 1.1), (-.08, 1.2)], STONE)
    for F, half in boards(1.1, 1.1):
        PD.panel(m, F, .8, 1.5, 2.4, BRONZE, 11)
    pedestal(m, slab(1.1, 1.1), 1.2, 2.9, STONE, .1, .2, .3)
    obelisk(m, .85, 2.9, 7.2, STONE)
    for k, (e, g) in enumerate(((1, -1), (1, 1), (-1, 1), (-1, -1))):
        figures.put(m, turned(45 * (2 * k - 1), (e * 1.6, g * 1.6)), ("greatcoat", "zouave", "greatcoat", "marshal")[k], 0, 1.2, 0, 1.85, BRONZE)
    railing(m, 3.0, 3.0, 1.0)
    return slab(3.05, 3.05)


def workers(m):
    """1899: a white obelisk for those who died working for the city, and a veiled woman with a wreath before it."""
    ring = circle(2.3, 24)
    moulded(m, ring, [(0, -.5), (0, .25)], STONE)
    moulded(m, slab(1.35, 1.35), [(.1, .25), (.1, .5), (0, .6), (0, 1.7), (.1, 1.8), (.1, 1.95)], GRANITE)
    for F, half in boards(1.35, 1.35)[1:]:
        m.relief(F, box(-.55, .65, .55, 1.6), 0, .05, VERDIGRIS)
    pedestal(m, slab(.75, .75, o=(-.3, 0)), 1.95, 3.3, STONE, .1, .25, .3)
    moulded(m, slab(.58, .58, o=(-.3, 0)), [(0, 3.3), (-.17, 7.6), (-.57, 8.2)], STONE)
    figures.put(m, FRONT, "mourn_stand", -.2, 1.95, .75, 1.85, MARBLE, turn=-15)
    figures.put(m, FRONT, "coat_stand", .5, 1.95, .7, 1.8, MARBLE, turn=20)
    words(m, FRONT.moved(z=1.45), ("AUX TRAVAILLEURS", "MUNICIPAUX"), 1.4, .13)
    return ring


def mauthausen(m):
    """1958: 186 steps of granite up to the sky, and a prisoner of bronze who falls under his stone."""
    ledger(m, 1.6, 1.3, .3, STONE)
    moulded(m, slab(.3, .5, o=(1.2, 0)), [(0, .3), (0, .62)], GREY)
    for k in range(18):
        moulded(m, slab(.09, .62, o=(.95 - .1 * k, 0)), [(0, .3), (0, .5 + .17 * k + .006 * k * k)], GREY)
    figures.put(m, FRONT, "mourn_bend", 0, .62, 1.0, 1.9, BRONZE, turn=165)
    PD.rocks(m, [(.85, .05, 2.2, .34, .42)], GREY, 6)
    words(m, turned(0, (1.72, 0)), ("MAUTHAUSEN",), .08, .15, finish=IRON)
    return slab(1.72, 1.42)


def ravensbruck(m):
    """1955: two hands tied together come out of the rock."""
    ledger(m, 1.4, 1.5, .25, STONE)
    PD.rocks(m, [(-.4, -.6, .1, .85, .95), (-.35, .65, .1, .9, .85), (-.75, 0, .1, .8, 1.3)], GREY, 12)
    for e in (-1, 1):
        limb(m, [(-.2, e * .3, .9), (.0, e * .22, 1.5), (.02, e * .14, 2.0)], (.2, .16, .13), STONE, 9)
        PD.ellipsoid(m, (.04, e * .15, 2.25), (.1, .14, .26), STONE)
        for k in range(4):
            limb(m, [(.05, e * (.06 + .06 * k), 2.38), (.09, e * (.05 + .065 * k), 2.62), (.16, e * (.04 + .055 * k), 2.8 - .03 * abs(k - 1.5))], (.038, .034, .026), STONE, 6)
        limb(m, [(.1, e * .27, 2.15), (.2, e * .3, 2.35), (.24, e * .26, 2.48)], (.04, .036, .028), STONE, 6)
    for k in range(3):                                                     # the rope
        m.lathe((.02, 0, 1.8 + .07 * k), [(.3, -.03), (.33, 0), (.3, .03), (.27, 0), (.3, -.03)], 14, BROWN)
    words(m, turned(0, (1.52, 0)), ("RAVENSBRUCK",), .05, .15, finish=IRON)
    return slab(1.52, 1.62)


def camp(m, name, high=3.4, rows=(), stone=GREY, metal=BRONZE):
    """A tall plain stone with the name of a camp, and mourners of bronze before it."""
    ledger(m, 1.5, 1.4, .25, STONE)
    m.relief(FRONT.moved(z=-.9), Polygon([(-.95, 0), (.95, 0), (.75, high * .8), (.2, high), (-.8, high * .9)]), -.35, 0, stone, back=True)
    words(m, FRONT.moved(z=-.9), name, high * .7, fit(name, 1.5, .16), finish=IRON if stone != BLACK else FR.CREAM)
    for who, x, z, tall, turn in rows:
        figures.put(m, FRONT, who, x, .25, z, tall, metal, turn=turn, flip=x > 0)
    return slab(1.62, 1.52)


def revolutions(m):
    """Moreau-Vauthier, 1909, outside the wall of the cemetery and made of its stones: a woman spreads her arms before the shot, and faces and hands of the fallen come out of the wall."""
    F = FRONT
    rng = np.random.default_rng(3)
    for j in range(13):                                                    # courses of old stones, broken off at the top
        y, x = -1.2 + .4 * j, -4.6 + .3 * (j % 2)
        while x < 4.5:
            w = .55 + .5 * rng.random()
            crown = 3.55 - .9 * abs(math.sin(x * .9)) * (abs(x) > 1.5) - .25 * rng.random()
            if y < crown:
                m.relief(F, box(x, y, min(x + w, 4.6) - .025, y + .375), -.55, .05 * rng.random(), STONE, back=True)
            x += w
    m.relief(F, box(-4.5, -1.2, 4.5, 2.6), -.5, -.05, STONE, back=True)
    p, n = figures.shape("kneel_spread")
    piece(m, F, "kneel_spread", lambda a, b, c: b >= 0, 0, .5, .02, 2.75, STONE, deep=.5)
    m.relief(F, Polygon([(-.85, -.2), (.85, -.2), (.5, 1.1), (-.5, 1.1)]), 0, .3, STONE)
    for k, (x, y, who) in enumerate(((-1.9, 1.7, "youth"), (-1.5, .9, "coat_worker"), (1.65, 1.5, "saint"), (2.3, 2.0, "hercules"), (2.0, .8, "coat_stand"), (-2.7, 1.2, "thinker"))):
        face(m, F, who, x, y, -.02, .42, STONE, .6)
    PD.rocks(m, [(.35 + .2 * (k % 2), -4.2 + .75 * k, -.1, .35, .4) for k in range(12)], STONE, 8)
    return slab_poly(.65, 4.7, (-.1, 0))


def thiers(m):
    """Aldrophe, 1887: the man who had the Commune put down has the largest of all, beside the chapel: a triumphal arch with pairs of Corinthian columns on a dark base. The origin lies in the middle of the house."""
    b, front, face_, base, eave, top = 3.75, 7.35, 5.5, 1.35, 8.35, 9.55
    moulded(m, slab(6.35, b + .3, o=(-1.05, 0)), [(.08, -.6), (.08, .35), (0, .4), (0, base - .2), (-.12, base)], GREY)
    for e in (-1, 1):
        moulded(m, slab(1.1, 1.3, o=(6.3, e * 2.75)), [(.08, -.6), (.08, .35), (0, .4), (0, base - .2), (-.08, base)], GREY)
        for v in (2.1, 3.35):
            m.lathe((6.55, e * v, base), [(.5, 0), (.5, .14), (.42, .2), (.46, .28), (.36, .36), (.35, 2.2), (.30, 5.9), (.34, 5.95), (.3, 6.0), (.36, 6.5), (.5, 6.85), (.5, 7.0)], 16, STONE)
            t = np.arange(8) * math.pi / 4
            for r, z, d in ((.38, 6.25, .12), (.44, 6.6, .13)):
                m.buds(np.column_stack([6.55 + r * np.cos(t), e * v + r * np.sin(t), np.full(8, base + z)]), (d, d, d * 1.2), STONE)
        moulded(m, slab(.95, 1.25, o=(6.25, e * 2.72)), [(0, eave), (0, eave + .55), (.1, eave + .62), (.3, eave + .8), (.3, eave + 1.0), (-.05, eave + 1.05), (-.05, top + .55), (.08, top + .62), (.08, top + .78), (0, top + .82)], STONE)
        PD.lid(m, slab(.95, 1.25, o=(6.25, e * 2.72)), eave, STONE, up=False)
    for k in range(7):
        m.block(FRONT, -1.45, 1.45, -.5, base * (k + 1) / 7, 5.2, 7.7 - .3 * k, STONE)
    # The front: an arch with a door and a relief over it.
    F = FRONT.moved(z=face_)
    arch = Polygon([(-1.12, base), (1.12, base), *circle_pts(0, 5.6, 1.12)])
    m.relief(F, box(-b, base, b, eave).difference(arch), -.55, 0, STONE)
    m.relief(F, Polygon([(-1.42, base), (1.42, base), *circle_pts(0, 5.6, 1.42)]).difference(arch), 0, .1, STONE)
    m.block(F, -.24, .24, 6.6, 7.2, 0, .22, STONE)
    m.relief(F, arch, -.6, -.5, STONE)
    m.relief(F, box(-.8, base, .8, 4.3), -.5, -.4, GATE_GREEN)
    for x in (-.4, .4):
        for y in (base + .15, base + 1.6):
            m.relief(F, box(x - .32, y, x + .32, y + 1.25).difference(box(x - .25, y + .07, x + .25, y + 1.18)), -.4, -.36, GATE_GREEN)
    m.block(F, -1.12, 1.12, 4.35, 4.6, -.5, -.25, STONE)
    for name, x, high, turn in (("gown_raise", 0, 1.9, 0), ("soldier", -.62, 1.35, 20), ("mourn_kneel", .62, 1.5, -25)):                  # the genius of the country saves its flag
        figures.put(m, F, name, x, 4.6, -.38, high, MARBLE, turn=turn)
    for e in (-1, 1):                                                      # wings in the corners of the arch
        m.relief(F, Polygon([(e * .35, 7.1), (e * 1.3, 6.95), (e * 1.42, 6.2), (e * .9, 6.85)]), 0, .06, STONE)
    # The other sides, with a wide round window each.
    for G, x0, x1, look in ((LEFT, -face_, 7.35, 1), (RIGHT, -7.35, face_, -1)):
        W, c = G.moved(z=b), look * 1.1
        hole = Polygon(circle_pts(c, 5.0, 2.2, n=10))
        m.relief(W, box(x0, base, x1, eave).difference(hole), -.4, 0, STONE)
        m.relief(W, Polygon(circle_pts(c, 4.95, 2.55, n=10)).difference(Polygon(circle_pts(c, 5.0, 2.2, n=10))), 0, .1, STONE)
        m.relief(W, hole, -.4, -.3, DARK)
        for x in (-1.1, 0, 1.1):
            m.block(W, c + x - .06, c + x + .06, 5.0, 5.0 + math.sqrt(2.2 ** 2 - x * x), -.3, -.18, STONE)
        for x in (x0 + .35, c - 3.1, c + 3.1, x1 - .35):
            m.block(W, x - .32, x + .32, base, eave, 0, .1, STONE)
    m.relief(BACK.moved(z=7.35), box(-b, base, b, eave), -.4, 0, STONE)
    body = slab(6.425, b, o=(-.925, 0))
    moulded(m, body, [(.03, eave), (.03, eave + .55), (.12, eave + .62), (.4, eave + .82), (.4, eave + 1.0), (0, eave + 1.06), (0, top + .35), (.06, top + .4), (.06, top + .5), (-.15, top + .55)], STONE)
    for G, half in ((LEFT, 6.3), (RIGHT, 6.3), (BACK, b)):
        for x in np.arange(-half + .3, half - .1, .42):
            m.block(G.moved(x=0 if G is BACK else (.925 if G is LEFT else -.925), z=7.35 if G is BACK else b), x - .08, x + .08, eave + .6, eave + .78, 0, .32, STONE)
    moulded(m, slab(.75, 2.2, o=(4.7, 0)), [(0, top + .3), (0, 11.0), (.1, 11.06), (.1, 11.2), (-.3, 11.4)], STONE)
    words(m, turned(0, (5.46, 0)), ("PATRIAM DILEXIT", "VERITATEM COLVIT"), 10.65, .2)
    return shapely.union_all([slab_poly(6.35, b + .3, (-1.05, 0)), slab_poly(1.1, 1.3, (6.3, 2.75)), slab_poly(1.1, 1.3, (6.3, -2.75)), slab_poly(1.3, 1.5, (6.3, 0))]).buffer(.05, join_style="mitre")


# --- Montmartre and Montparnasse -------------------------------------------------------------------------------------------------------------

def zola(m):
    """Jourdain and Solari, 1902: red porphyry that flows up into an arch around his bust. He has been in the Panthéon since 1908."""
    moulded(m, slab(1.7, .95), [(0, -.5), (0, .25)], STONE)
    moulded(m, slab(.75, .62, o=(.75, 0)), [(0, .25), (0, .5), (-.1, .62)], CLAY)
    for e in (-1, 1):
        q = [(.55, e * .62, .4), (.1, e * .55, .62), (-.35, e * .5, 1.1), (-.55, e * .5, 1.9), (-.55, e * .52, 2.6), (-.5, e * .42, 3.05), (-.5, e * .18, 3.3), (-.5, 0, 3.34)]
        limb(m, q, (.2, .19, .17, .15, .15, .16, .17, .18), CLAY, 9)
        limb(m, [(.6, e * .3, .5), (.0, e * .3, .7), (-.4, e * .28, 1.3), (-.5, e * .25, 1.75)], (.17, .16, .15, .14), CLAY, 8)
    limb(m, [(.6, 0, .5), (0, 0, .75), (-.4, 0, 1.3), (-.5, 0, 1.75)], (.18, .18, .17, .16), CLAY, 8)
    m.block(FRONT.moved(z=-.5), -.42, .42, 1.6, 1.85, -.2, .25, CLAY)
    PD.bust(m, FRONT, 0, 1.85 + .33, -.42, .85, "saint", BRONZE)
    return slab(1.75, 1.0)


def on_block(m, figure="lie_shroud", name=(), finish=BRONZE, stone=STONE, top=1.0, rail=False):
    """Somebody who lies on a plain block."""
    moulded(m, slab(.75, 1.35), [(.12, -.5), (.12, .15), (0, .2), (0, top - .12), (.05, top - .08), (.05, top)], stone)
    lying(m, figure, 0, top, 0, 1.8, finish)
    if name:
        words(m, FRONT.moved(z=.75), name, top * .5 + .06 * len(name), .13)
    if rail:
        railing(m, 1.15, 1.75, .8)
        return slab(1.2, 1.8)
    return slab(.9, 1.5)


def greuze(m):
    """The painter's head on a pillar, and at its foot, in bronze, the girl with the broken pitcher."""
    moulded(m, slab(1.05, .7), [(0, -.5), (0, .3), (-.05, .36)], STONE)
    pedestal(m, slab(.3, .34, o=(-.5, 0)), .36, 2.2, STONE, .08, .3, .3)
    PD.bust(m, FRONT, 0, 2.2 + .36, -.5, .72, "coat_wig", BRONZE)
    figures.put(m, FRONT, "gown_rest", .18, .4, .05, 1.55, BRONZE, turn=-12)
    limb(m, [(.15, .5, 1.0), (.2, .55, 1.2), (.18, .52, 1.35)], (.12, .14, .06), BRONZE, 8)
    return slab(1.1, .75)


def dumas(m):
    """Saint-Marceaux, 1896: the son lies barefoot in his working robe, under a heavy roof on four columns."""
    moulded(m, slab(1.6, 1.15), [(0, -.5), (0, .3)], STONE)
    for u in (-1.25, 1.25):
        for v in (-.85, .85):
            m.lathe((u, v, .3), [(.22, 0), (.22, .12), (.16, .2), (.14, 1.75), (.2, 1.85), (.24, 1.95)], 12, STONE)
    moulded(m, slab(1.5, 1.08), [(0, 2.25), (0, 2.55), (.1, 2.62), (.1, 2.78), (-.15, 2.85), (-.15, 3.2), (-.05, 3.28), (-.05, 3.4), (-.4, 3.6)], STONE)
    PD.lid(m, slab(1.5, 1.08), 2.25, STONE, up=False)
    moulded(m, slab(1.05, .45), [(.05, .3), (0, .4), (0, .8), (.05, .85), (.05, .92)], STONE)
    lying(m, "lie_robe", 0, .92, 0, 1.7, MARBLE, F=RIGHT)
    words(m, FRONT.moved(z=1.6), ("ALEXANDRE DUMAS FILS",), 2.66, .075)
    return slab(1.7, 1.25)


def heine(m):
    """Hasselriis, 1901: the poet's head bent down, over a lyre and a butterfly, in white marble."""
    ledger(m, 1.1, .7, .3, MARBLE)
    pedestal(m, slab(.3, .4, o=(-.7, 0)), .3, 2.1, MARBLE, .08, .3, .3)
    PD.bust(m, FRONT, 0, 2.1 + .34, -.7, .7, "saint", MARBLE)
    F = FRONT.moved(z=-.4)
    m.relief(F, shapely.union_all([Point(0, 1.3).buffer(.24, 6).difference(Point(0, 1.3).buffer(.19, 6)), box(-.02, 1.05, .02, 1.6), box(-.08, 1.05, -.05, 1.6), box(.05, 1.05, .08, 1.6)]), 0, .04, MARBLE)
    words(m, F, ("HENRI HEINE",), .78, .07, finish=IRON)
    return slab(1.25, .85)


def gautier(m):
    """Godebski, 1875: Poetry sits on his grave with a lyre and a palm."""
    moulded(m, slab(1.0, 1.25), [(0, -.5), (0, .3)], STONE)
    chest(m, .7, .95, .3, 1.55, STONE)
    figures.put(m, FRONT, "seated_gown", 0, 1.55, -.05, 1.6, MARBLE, turn=-20)
    words(m, FRONT.moved(z=.68), ("THEOPHILE GAUTIER",), .95, .08)
    return slab(1.05, 1.3)


def genie(m):
    """Daillion, 1889: the spirit of eternal sleep on the stump of a fluted column, in the middle of the round lawn of Montparnasse."""
    moulded(m, circle(1.35, 20), [(0, -.4), (0, .25), (-.1, .35)], STONE)
    m.lathe((0, 0, .35), [(1.12, 0), (1.15, .12), (1.05, .25), (.95, .3)], 24, STONE)
    a = np.arange(40) * 2 * math.pi / 40
    r = np.where(np.arange(40) % 2, .93, .84)
    moulded(m, Polygon(np.column_stack([r * np.cos(a), r * np.sin(a)])), [(0, .65), (-.05, 2.6)], STONE, soft=False)
    m.lathe((0, 0, 2.6), [(.9, 0), (.95, .1), (.9, .2), (1.02, .55), (1.12, .6), (1.12, .72), (.6, .8)], 24, STONE)
    figures.put(m, FRONT, "angel_trumpet", 0, 3.4, 0, 2.6, VERDIGRIS)
    return circle(1.4, 20)


def baudelaire(m):
    """Charmoy, 1902: the evil spirit leans on its fists on top of a tall stone, over the poet wrapped like a mummy."""
    ledger(m, 1.35, .7, .45, STONE, at=(.35, 0))
    m.relief(FRONT.moved(z=-.75), box(-.62, -.3, .62, 4.3), -.4, 0, STONE, back=True)
    F = FRONT.moved(z=-.75)
    q = F.at([(0, .45), (0, 1.2), (0, 2.3), (0, 2.75)], .12)
    limb(m, q, (.12, .16, .24, .34), STONE, 9)                              # a pillar of bones and wings
    piece(m, F, "thinker", lambda a, b, c: b > .95, 0, 2.75, .12, 2.1, STONE, origin=(0, .95, 0))
    m.block(F, -.42, .42, 2.66, 2.85, 0, .45, STONE)
    lying(m, "lie_shroud", 0, .45, 0, 1.75, STONE, F=turned(90, (.4, 0)))
    words(m, turned(0, (1.82, 0)), ("BAUDELAIRE",), .18, .13, finish=IRON)
    return slab_poly(1.55, .85, (.3, 0))


def larousse(m):
    """Perraud: the man of the dictionary in bronze on a tall pillar, which bears the disc of his motto, "Je sème à tout vent"."""
    moulded(m, slab(1.45, .78), [(0, -.6), (0, .12)], STONE)
    m.relief(LEFT.moved(z=.6), Polygon([(-1.3, .12), (.28, .12), (.28, 1.02), (.05, 1.12), (-.95, .82), (-1.3, .55)]), -1.2, 0, STONE, back=True)
    moulded(m, slab(.42, .5, o=(-.72, 0)), [(.1, .12), (.1, .9), (.02, 1.0), (-.09, 2.75), (-.03, 2.8)], STONE)
    F = turned(0, (-.36, 0))
    m.relief(F, Point(0, 1.95).buffer(.27, 8).difference(Point(0, 1.95).buffer(.235, 8)).union(Polygon([(-.23, 1.78), (-.2, 1.73), (.23, 2.12), (.2, 2.17)])), 0, .06, STONE)
    for e in (-1, 1):                                                                # the scrolls of the capital
        m.relief(F, Point(e * .34, 2.7).buffer(.1, 6), -.05, .08, STONE)
    moulded(m, slab(.42, .5, o=(-.72, 0)), [(0, 2.8), (.06, 2.86), (.06, 2.98), (0, 3.0), (-.1, 3.0), (-.1, 3.1)], STONE)
    PD.bust(m, turned(0, (-.72, 0)), 0, 3.38, 0, .82, "saint", VERDIGRIS)
    moulded(m, slab(.24, .32, o=(-.72, 0)), [(0, 3.1), (0, 3.2)], VERDIGRIS)
    words(m, F.moved(z=.055), ("PIERRE", "LAROUSSE"), 1.52, .085, finish=GRANITE)
    return slab(1.45, .78)


def urville(m):
    """Constant-Dufeux, 1844: the sailor who brought the Venus of Milo to France and died in the first railway accident. A round cone, painted red."""
    moulded(m, circle(1.35, 8), [(0, -.5), (0, .3)], STONE)
    m.lathe((0, 0, .3), [(.95, 0), (.95, .5), (.85, .6), (.8, .7), (.78, 2.2), (.84, 2.3), (.8, 2.4), (.72, 3.1), (.5, 4.2), (.2, 4.9), (0, 5.05)], 20, CLAY)
    for k in range(4):
        F = turned(90 * k, (.0, 0)).moved(z=.8)
        m.relief(F, box(-.38, 1.15, .38, 2.35), -.1, .04, STONE)
        medallion(m, F.moved(z=.04), 0, 1.85, .2, STONE, ("marshal", "coat_stand", "gown_rest", "putto")[k])
    return circle(1.4, 8)


def pigeon(m):
    """The maker of a lamp that didn't explode lies in bed beside his wife, dressed, with a notebook. An angel lights them."""
    moulded(m, slab(1.45, 1.15), [(0, -.4), (0, .3)], GRANITE)
    moulded(m, slab(1.15, .85), [(0, .3), (0, .75), (-.06, .82)], BRONZE)
    for e in (-1, 1):
        m.block(turned(0, (e * 1.18, 0)), -.9, .9, .3, 1.5 if e < 0 else .95, -.06, .06, BRONZE)
    for v in (-.38, .38):
        PD.ellipsoid(m, (-.88, v, .92), (.2, .34, .12), BRONZE)
    lying(m, "lie_gown", 0, .82, -.38, 1.6, BRONZE, F=LEFT)
    lying(m, "lie_coat", 0, .86, .38, 1.68, BRONZE, F=LEFT)
    figures.put(m, FRONT, "angel", 0, 1.5, -1.2, .75, BRONZE, version="light")
    return slab(1.55, 1.25)


def kiss(m):
    """Brancusi, 1909, for a student who killed herself for love: two people in one block of stone."""
    moulded(m, slab(.42, .42), [(.08, -.5), (.08, .1), (0, .15), (0, 1.55)], STONE)
    moulded(m, slab(.17, .32), [(0, 1.55), (0, 2.45)], STONE)
    for F, half in ((FRONT.moved(z=.17), .32), (BACK.moved(z=.17), .32)):
        m.relief(F, box(-.012, 1.55, .012, 2.45), 0, .012, DARK)
        for y, h in ((2.2, .05), (2.02, .05)):                             # arms around each other
            m.relief(F, box(-.3, y - h, .3, y + h), 0, .03, STONE)
        for y in (1.62, 1.78):
            m.relief(F, box(-.3, y - .05, .3, y + .05), 0, .025, STONE)
        m.relief(F, Point(0, 2.36).buffer(.06).difference(Point(0, 2.36).buffer(.04)), .0, .02, STONE)
    return slab(.52, .52)


def mill(m):
    """The mill of the Brothers of Charity, 17th century, without its sails for two hundred years: older than the cemetery around it."""
    m.lathe((0, 0, -.6), [(3.45, 0), (3.4, .7), (3.15, 4.5), (3.0, 9.0), (3.25, 9.15), (3.25, 9.4)], 32, STONE)
    m.lathe((0, 0, 8.8), [(3.45, -.05), (3.4, .05), (.15, 2.35), (0, 2.45)], 32, TILE)
    for k, (a, y, w, h) in enumerate(((0, 0, .5, 2.1), (75, 3.4, .3, .8), (190, 4.6, .3, .8), (-60, 6.2, .3, .8), (120, 6.6, .3, .8))):
        r = 3.36 - (y + h / 2) * .045
        F = turned(a).moved(z=r + .06 * (k == 0))
        m.relief(F, box(-w - .12, y, w + .12, y + h + .14).difference(box(-w, y, w, y + h)), -.12, .07, STONE)
        m.relief(F, box(-w, y, w, y + h), -.1, .02, GATE_GREEN if k == 0 else DARK)
    return circle(3.45, 28)


def stele(m, name, high=2.0, finish=STONE, who=None, metal=BRONZE, a=1.05, b=.6):
    """A standing stone with a head in a medallion, and the slab before it."""
    ledger(m, a, b, .3, finish)
    moulded(m, slab(.14, b * .8, o=(-a + .16, 0)), [(.05, .3), (.05, .45), (0, .5), (0, high - .2), (.05, high - .14), (.05, high - .05), (-.1, high + .06)], finish)
    F = FRONT.moved(z=-a + .3)
    if who:
        medallion(m, F, 0, high * .66, .22, metal, who)
    words(m, F, name, high * .4, fit(name, b * 1.35, .1), finish=IRON if finish != BLACK else FR.CREAM)
    return slab(a + .15, b + .15)


# --- Monuments of the dead -------------------------------------------------------------------------------------------------------------------

def slanted(m, F, w0, w1, y0, y1, z0, z1, finish, hole=None, t=0.0):
    """A wall in the Egyptian way: narrower at the top. w0, w1: half its width below and above."""
    q = Polygon([(-w0, y0), (w0, y0), (w1, y1), (-w1, y1)])
    m.relief(F, q if hole is None else q.difference(hole), z0, z1, finish, back=False)


def morts(m):
    """Bartholomé, 1899: a couple goes through the dark door, others wait before it, kneel and hide their faces. Below, light comes to those who sleep. The origin lies in the middle of its front, on the ground."""
    F = FRONT
    F2 = FRONT.moved(z=-1.55)                                              # the wall behind the mourners
    # The lower block with the niche.
    niche = Polygon([(-1.32, .15), (1.32, .15), (1.22, 2.0), (-1.22, 2.0)])
    slanted(m, F, 4.8, 4.62, -1.0, 2.6, -.5, 0, MARBLE, niche)
    m.block(F, -4.72, 4.72, 2.45, 2.75, -2.3, .06, MARBLE)
    for e, G in ((1, LEFT), (-1, RIGHT)):
        m.relief(G.moved(z=4.72), box(-3.5, -1.0, .0, 2.6) if e < 0 else box(0, -1.0, 3.5, 2.6), -.2, 0, MARBLE)
    m.relief(F, box(-1.6, -.2, 1.6, 2.2), -1.75, -1.7, MARBLE)              # its back, sides, floor and ceiling
    for e, G in ((1, RIGHT), (-1, LEFT)):
        m.relief(G.moved(z=-1.3), box(0, 0, 1.8, 2.2) if e < 0 else box(-1.8, 0, 0, 2.2), -.1, 0, MARBLE)
    m.block(F, -1.4, 1.4, -.3, .16, -1.75, .0, MARBLE)
    m.block(F, -1.4, 1.4, 2.0, 2.3, -1.75, -.1, MARBLE)
    lying(m, "lie_robe", .1, .16, -.55, 1.62, MARBLE)
    lying(m, "lie_gown", -.05, .16, -.95, 1.5, MARBLE)
    figures.put(m, F, "kneel_spread", .05, .3, -1.35, 1.95, MARBLE, turn=6)
    # The great wall with the door.
    door = Polygon([(-.86, 2.75), (.86, 2.75), (.78, 5.1), (-.78, 5.1)])
    slanted(m, F2, 4.42, 4.2, 2.6, 6.45, -.6, 0, MARBLE, door)
    frame = Polygon([(-1.16, 2.75), (1.16, 2.75), (1.08, 5.4), (-1.08, 5.4)]).difference(door)
    m.relief(F2, frame, 0, .07, MARBLE)
    m.relief(F2, box(-1.25, 5.52, 1.25, 5.97), 0, .05, MARBLE)
    FR.letters(m, F2, "AUX MORTS", 0, 5.62, .26, .05, .03, .16, MARBLE)
    m.strip(F2, -4.55, 4.55, [(-.1, 6.4), (.1, 6.45), (.28, 6.75), (.28, 6.9), (-.3, 6.95)], MARBLE)
    m.relief(F2, box(-1.2, 2.6, 1.2, 5.4), -1.05, -.95, DARK)
    for e, G in ((1, RIGHT), (-1, LEFT)):
        m.relief(G.moved(z=-.9), box(1.5, 2.6, 2.6, 5.4) if e < 0 else box(-2.6, 2.6, -1.5, 5.4), -.1, 0, DARK)
        m.relief((LEFT if e > 0 else RIGHT).moved(z=4.3), Polygon([(-3.6, 2.5), (-1.6, 2.5), (-1.6, 6.5), (-3.6, 6.5)]) if e < 0 else Polygon([(3.6, 2.5), (1.6, 2.5), (1.6, 6.5), (3.6, 6.5)]), -.2, .05, MARBLE)
    flat(m, slab_poly(1.4, 4.4, (-2.95, 0)), 6.9, MARBLE)
    m.block(F2, -1.2, 1.2, 5.1, 5.4, -1.05, -.1, DARK)
    # The two in the door, seen from behind: her hand on his shoulder.
    figures.put(m, F2, "gown_rest", -.42, 2.75, -.25, 1.95, MARBLE, turn=170)
    figures.put(m, F2, "youth", .42, 2.75, -.4, 2.05, MARBLE, turn=188)
    limb(m, F2.at([(-.25, 4.3), (.05, 4.33), (.3, 4.42)], -.3), (.06, .05, .045), MARBLE, 6)
    for name, x, z, high, turn, flip in (("mourn_stand", -4.05, .35, 2.05, 35, False), ("mourn_bend", -3.45, .42, 2.0, 55, False), ("mourn_sit", -2.95, .35, 2.05, 45, False), ("mourn_kneel", -2.35, .65, 1.95, 62, False), ("mourn_crouch", -1.95, .4, 1.75, 50, False),
                                         ("mourn_bend", 1.55, .4, 2.0, -20, True), ("mourn_stand", 2.15, .22, 1.8, -28, True), ("mourn_sit", 2.6, .55, 1.5, -48, True), ("mourn_bend", 3.0, .3, 1.95, -62, True), ("mourn_crouch", 3.45, .55, 1.95, -38, True), ("mourn_kneel", 4.0, .4, 1.9, -30, True)):
        figures.put(m, F2, name, x, 2.75, z, high, MARBLE, turn=turn, flip=flip)
    # The lower walls at both sides with their small doors, and the steps up to them.
    for e in (-1, 1):
        W = FRONT.moved(z=-1.9)
        hole = Polygon([(e * 5.85 - .52, 1.15), (e * 5.85 + .52, 1.15), (e * 5.85 + .45, 3.0), (e * 5.85 - .45, 3.0)])
        q = Polygon([(e * 4.3, -1), (e * 7.0, -1), (e * 6.85, 5.3), (e * 4.2, 5.3)])
        m.relief(W, q.difference(hole), -.5, 0, MARBLE)
        m.relief(W, hole, -.12, -.08, STONE)
        m.relief(W, Point(e * 5.85, 2.1).buffer(.1, 5).difference(Point(e * 5.85, 2.1).buffer(.065, 5)), -.08, -.03, IRON)
        m.relief(W, box(e * 5.85 - .72, 3.02, e * 5.85 + .72, 3.3), 0, .06, MARBLE)
        x0, x1 = sorted((e * 4.2, e * 7.0))
        m.strip(W, x0, x1, [(-.1, 5.25), (.08, 5.3), (.2, 5.5), (.2, 5.62), (-.6, 5.66)], MARBLE)
        flat(m, slab_poly(1.0, 1.4, (-2.9, e * 5.6)), 5.6, MARBLE)
        side = LEFT if e > 0 else RIGHT
        m.relief(side.moved(z=6.95), box(-3.8, -1, -1.9, 5.5) if e < 0 else box(1.9, -1, 3.8, 5.5), -.2, 0, MARBLE)
        for k in range(7):                                                 # steps
            x0, x1 = sorted((e * 4.6, e * (7.05 - .0 * k)))
            m.block(FRONT, x0, x1, -.6, .165 * (k + 1), -1.95, .55 - .34 * k, STONE)
        x0, x1 = sorted((e * 7.0, e * 7.45))
        m.block(FRONT, x0, x1, -.6, 1.75, -2.2, 1.6, MARBLE)
        m.block(FRONT, x0 - .06, x1 + .06, 1.75, 1.92, -2.2, 1.68, MARBLE)
    PD.rocks(m, [(.35, -3.6 + .8 * k, -.05, .42, .3) for k in range(10)], VINE, 3)                                                           # flowers along its foot
    for k in range(20):
        m.buds((.42 + .1 * (k % 3), -3.7 + .39 * k, .26), (.1, .1, .08), (FR.CREAM, ROSE, MARBLE)[k % 3])
    return shapely.union_all([box(-3.9, -4.85, .05, 4.85), box(-3.9, -7.5, 1.7, -7.0), box(-3.9, 7.0, 1.7, 7.5), box(-3.9, -7.0, .6, -4.8), box(-3.9, 4.8, .6, 7.0)])


def federes(m):
    """The wall against which the last 147 of the Commune were shot on 28 May 1871: rubble with a coping of tiles, and a plaque of 1908. The origin lies in the middle of its foot."""
    for x in range(-11, 11):
        m.relief(FRONT, box(x, -.6, x + 1, 2.75), -.45, 0, ROCK, back=True)
    m.strip(FRONT, -11, 11, [(.22, 2.72), (.22, 2.8), (-.22, 3.05), (-.66, 2.8), (-.66, 2.72)], TILE)
    m.relief(FRONT, box(-1.35, 1.0, 1.35, 2.3), 0, .05, MARBLE)
    for k, l in enumerate(("AUX MORTS", "DE LA COMMUNE", "21 28 MAI 1871")):
        FR.letters(m, FRONT, l, 0, 1.92 - .38 * k, .2, .05, .02, .13, GOLD)
    for e in (-1, 1):                                                      # beds with roses along its foot
        m.block(FRONT, *sorted((e * 1.7, e * 10.5)), -.3, .22, 0, 1.3, VINE)
        for k in range(16):
            x = e * (1.95 + .55 * k)
            m.buds((.35 + .5 * ((k * 7) % 3) / 2, x, .4), (.3, .3, .24), VINE)
            m.buds((.45 + .5 * ((k * 7) % 3) / 2, x + .1, .58), (.07, .07, .07), (ROSE, SCARLET, FR.CREAM)[k % 3])
    flowers(m, [(.35, -.7), (.4, -.2), (.35, .35), (.45, .8)], 0)
    return shapely.union_all([slab_poly(.24, 11, (-.22, 0)), slab_poly(.65, 4.4, (.65, 6.1)), slab_poly(.65, 4.4, (.65, -6.1))])


# --- Where they stand ------------------------------------------------------------------------------------------------------------------------

# (x, y, which way it looks: degrees from the east, function, its settings), in groups that come and go together. LOW: the ground there in the finished map.
GARDENS = {
    "aux_morts": [(655380.0, 6862491.5, 204, morts, {})],
    "mur_federes": [(655983.0, 6862354.5, 299, federes, {})],
    "tomb_thiers": [(655464.75, 6862514.6, 207.6, thiers, {})],
    "cone_beaujour": [(655496.5, 6862739.5, 200, beaujour, {})],
    "abelard": [(655384.0, 6862302.0, 300, abelard, {})],
    "casimir_perier": [(655512.0, 6862392.0, 180, perier, {})],
    "demidoff": [(655605.4, 6862340.8, 288, demidoff, {})],
    "victimes_revolutions": [(655380.8, 6862787.2, 100, revolutions, {})],
    "tombs_gate": [
        (655333.0, 6862473.0, 297, musset, {}),
        (655328.0, 6862450.0, 117, arago, {}),
        (655310.0, 6862462.0, 297, temple_, dict(name=("VISCONTI",))),
        (655305.0, 6862455.0, 117, chapel, dict(name=("ROSSINI",))),
        (655345.0, 6862475.5, 297, chapel, dict(name=("HAUSSMANN",), a=1.5, b=1.15, high=3.6)),
        (655293.0, 6862458.0, 209, flat_grave, dict(name=("COLETTE",), finish=GREY)),
        (655371.0, 6862470.5, 117, faure, {}),
        (655380.2, 6862389.5, 117, bernhardt, {}),
    ],
    "tombs_chopin": [
        (655449.0, 6862390.0, 18, chopin, {}),
        (655520.0, 6862309.0, 158, morrison, {}),
        (655540.0, 6862406.0, 251, raspail, {}),
        (655457.0, 6862490.0, 28, gericault, {}),
        (655514.0, 6862424.0, 267, temple_, dict(name=("MONGE",), high=2.8)),
    ],
    "tombs_poets": [
        (655475.8, 6862698.8, 152, balzac, {}),
        (655482.2, 6862695.8, 152, nerval, {}),
        (655499.0, 6862690.0, 266, delacroix, {}),
        (655474.0, 6862670.0, 173, michelet, {}),
        (655438.0, 6862688.0, 296, dorian, {}),
        (655450.0, 6862691.0, 160, workers, {}),
        (655445.8, 6862680.8, 69, chapel, dict(name=("MORNY",), a=1.9, b=1.5, high=4.2)),
        (655377.8, 6862648.8, 28, bizet, {}),
        (655437.0, 6862625.0, 160, arago_like, dict(name=("BARBEDIENNE",))),
        (655342.0, 6862752.0, 72, croce, {}),
        (655320.0, 6862766.0, 277, buzenval, {}),
    ],
    "tombs_hill": [
        (655599.8, 6862512.8, 230, moliere, {}),
        (655730.6, 6862481.5, 208, noir, {}),
        (655585.2, 6862568.3, 206, aguado, {}),
        (655673.0, 6862514.5, 210, blanqui, {}),
        (655573.2, 6862636.1, 207, kardec, {}),
        (655537.0, 6862548.5, 297, stele, dict(name=("SCHOELCHER",), who="coat_stand")),
        (655648.0, 6862404.0, 187, temple_, dict(name=("PARMENTIER",), high=2.5)),
        (655476.0, 6862545.0, 28, stele, dict(name=("GARNIER PAGES",), high=2.6, finish=GREY)),
    ],
    "tombs_marshals": [
        (655661.0, 6862292.0, 164, foy, {}),
        (655714.0, 6862254.0, 122, gobert, {}),
        (655698.0, 6862295.0, 45, chapel, dict(name=("WALLACE",), a=2.2, b=1.7, high=4.4)),
        (655725.0, 6862277.0, 343, marshal, dict(name="MASSENA", high=6.2)),
        (655726.0, 6862284.0, 9, lefebvre, {}),
        (655735.8, 6862283.8, 314, marshal, dict(name="MURAT", high=5.0, finish=STONE)),
        (655754.0, 6862314.0, 342, stele, dict(name=("SUCHET",), high=3.0, finish=MARBLE, who="marshal", metal=MARBLE, a=1.2, b=.9)),
        (655591.0, 6862347.0, 199, marshal, dict(name="KELLERMANN", high=4.4, finish=STONE)),
        (655593.2, 6862214.8, 17, rodenbach, {}),
        (655573.8, 6862256.0, 310, chapel, dict(name=("LESSEPS",), a=1.6, b=1.2, high=3.8)),
    ],
    "tomb_wilde": [(655844.0, 6862597.0, 296, wilde, {})],
    "tomb_proust": [(655613.0, 6862730.0, 207, flat_grave, dict(name=("MARCEL PROUST",), head=0.0))],
    "camps": [
        (655898.0, 6862351.0, 207, flat_grave, dict(name=("EDITH PIAF",), posies=3, cross=True)),
        (655926.0, 6862327.0, 320, mauthausen, {}),
        (655932.5, 6862334.5, 320, ravensbruck, {}),
        (655939.0, 6862342.0, 320, camp, dict(name=("BUCHENWALD", "DORA"), rows=(("mourn_stand", -.5, .1, 1.9, 10), ("mourn_bend", .45, .2, 1.85, -15), ("mourn_kneel", 0, .85, 1.8, 20)))),
        (655945.5, 6862349.5, 320, camp, dict(name=("AUSCHWITZ", "BIRKENAU"), high=4.2, stone=STONE, rows=(("mourn_stand", .3, .2, 2.1, 0),))),
        (655952.0, 6862357.0, 320, camp, dict(name=("SACHSENHAUSEN",), high=3.6, stone=BLACK, rows=(("mourn_crouch", -.4, .4, 1.9, 25),))),
    ],
    "tombs_montmartre": [
        (650981.0, 6865345.5, 270, zola, {}),
        (650953.2, 6865341.5, 45, on_block, dict(name=("CAVAIGNAC",))),
        (650897.0, 6865420.0, 225, greuze, {}),
        (650944.0, 6865529.0, 23, dumas, {}),
        (650967.3, 6865512.0, 205, gautier, {}),
        (650866.0, 6865411.0, 225, stele, dict(name=("ARRIGO BEYLE", "MILANESE"), who="coat_stand")),
        (650766.0, 6865645.0, 200, arago_like, dict(name=("OFFENBACH",), stone=ROSE)),
        (650946.0, 6865457.0, 45, heine, {}),
    ],
    "tombs_montparnasse": [
        (650538.5, 6860006.5, 60, genie, {}),
        (650716.4, 6859914.9, 151, baudelaire, {}),
        (650394.0, 6860073.0, 270, urville, {}),
        (650588.4, 6860155.4, -117, larousse, {}),
    ],
    "moulin_charite": [(650432.6, 6859966.7, 0, mill, {})],
}

LOW = {
    "aux_morts": (72.61,),
    "mur_federes": (82.07,),
    "tomb_thiers": (84.47,),
    "cone_beaujour": (94.32,),
    "abelard": (64.80,),
    "casimir_perier": (75.28,),
    "demidoff": (84.28,),
    "victimes_revolutions": (78.36,),
    "tombs_gate": (66.15, 65.02, 64.55, 63.43, 66.89, 63.26, 68.66, 64.35,),
    "tombs_chopin": (71.16, 73.88, 75.74, 83.10, 77.01,),
    "tombs_poets": (91.73, 92.22, 93.59, 91.04, 88.23, 89.29, 88.84, 81.39, 87.47, 79.29, 78.08,),
    "tombs_hill": (94.20, 95.20, 94.25, 95.45, 95.03, 90.95, 93.47, 86.66,),
    "tombs_marshals": (87.46, 85.01, 89.66, 87.15, 87.26, 87.30, 89.20, 76.46, 71.33, 70.83,),
    "tomb_wilde": (92.75,),
    "tomb_proust": (94.37,),
    "camps": (86.86, 81.93, 82.40, 82.71, 82.96, 83.30,),
    "tombs_montmartre": (65.6, 65.42, 65.97, 63.84, 62.93, 65.92, 56.49, 65.71,),
    "tombs_montparnasse": (59.08, 56.85, 60.10, 54.90,),
    "moulin_charite": (62.34,),
}


def _middle(name):
    q = np.array([row[:2] for row in GARDENS[name]])
    return tuple(np.round(q.mean(axis=0), 1))


# Measured by hand: before the monument and not on the hill behind it, at the foot of the wall, on the upper edge of the slope.
LOW.update({"aux_morts": (68.35,), "victimes_revolutions": (78.0,), "demidoff": (86.3,)})
IDS = {"moulin_charite": ("0000000241907679",), "tomb_thiers": ("0000000000161274",)}
def _pits():
    """The hill behind the monument Aux Morts lies 5 m higher than its front: the ground is cut out of the lower niche with the sleepers, and of the steps at both sides."""
    x, y, turn, *_ = GARDENS["aux_morts"][0]
    return [shapely.affinity.translate(shapely.affinity.rotate(box(*b), turn, origin=(0, 0)), x, y) for b in ((-1.74, -1.39, -.01, 1.39), (-1.9, -6.98, .5, -4.62), (-1.9, 4.62, .5, 6.98))]


MC.PITS.extend(_pits())
PLACES = {name: (*_middle(name), 0.0, float(np.round(np.mean(LOW[name]), 2)), IDS.get(name, ())) for name in GARDENS}


def draw(m, name):
    return GA.laid_out(m, GARDENS[name], LOW[name], PLACES[name])


def build(name, homes, survey, part=0):
    return PA.placed(PLACES[name], lambda m, plans: draw(m, name), homes, survey, part)
