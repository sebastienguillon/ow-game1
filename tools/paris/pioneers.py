"""Houses by the architects of 1895 to 1959 for bake.py: Guimard, Lavirotte, Perret, Sauvage, Mallet-Stevens, Chareau, Le Corbusier, and the swimming pools of the Butte-aux-Cailles and of Molitor.

Ground plans from the register, heights from the laser scan, fronts after photos. Local coordinates (m): u out of the front named in PLACES, v to the right of whoever looks at it.
Molitor stands here as it was before the storeys of glass of 2014.
"""
import numpy as np
import shapely
import shapely.affinity
from shapely.geometry import LineString, Point, Polygon, box

import fronts as FR
import high_rises as HR
import lettering as LT
import louvre as LV
import mansions as HM
import palaces as PA
from churches import BLUE, SLATE, TILE, between, column
from churches_west import TRAVERTINE
from fronts import CREAM, letters, railing
from high_rises import PLANT, Board, dressed, grid, luck, plate, pole, raised, under
from hospitals import OCHRE
from louvre import CLAY, PAINT
from mansions import COURT, block, chimneys, immeuble, mansard, whole_of
from monuments import SCARLET
from monuments_east import BRICK
from monuments_south import AZURE, CONCRETE
from monuments_west import PANE, shell
from notre_dame import DARK, GLASS, IRON, LEAD, STONE, UP, WOOD, Frame, orient
from palaces import FLAT
from towers import ALUMINIUM, BROWN, SMOKE

USES = (FR, HM, HR, LT)
arr = lambda *q: np.array(q, float)
VERDIGRIS, ROCK, MIMOSA, VERDURE, FROST = 17, 28, 30, 38, 40


def hole(x, y, w, high, top="flat", fill="win", deep=.3, bars=PAINT, frame=0.0):
    return dict(x=x, y=y, w=w, high=high, top=top, fill=fill, deep=deep, bars=bars, frame=frame, shape=FR.shape_of(w, high, top, x, y))


def cut(m, F, areas, holes, thick=.45, trim=STONE):
    """A wall made of areas (shape, finish[, how far it stands out]) with openings."""
    gone = shapely.union_all([h["shape"] for h in holes]) if holes else Polygon()
    for shape, finish, *z in areas:
        z = z[0] if z else 0.0
        m.relief(F, shape.difference(gone), -thick, z, finish)
    for h in holes:
        z = max((q[2] if len(q) > 2 else 0.0 for q in areas if q[0].contains(h["shape"].centroid)), default=0.0)
        if h["fill"]:
            FR.filling(m, F, h["shape"], h["x"], h["y"], h["w"], h["high"], h["fill"], z, h["deep"], h["bars"])
        if h["frame"]:
            e = h["frame"]
            m.relief(F, h["shape"].buffer(e, join_style="mitre").difference(h["shape"]).intersection(box(-99, h["y"] - .05, 99, 99)), z, z + .09, trim)


def facing(shape, a, b):
    """The board of the wall between two points that looks away from the shape."""
    a, b = arr(*a), arr(*b)
    F, l = between(a, b)
    return (F, l) if not shape.contains(Point((a + b) / 2 + F.n[:2] * .4)) else between(b, a)


def arc(x, y, r, wide, a0=0.0, a1=180.0, n=12):
    t = np.radians(np.linspace(a0, a1, n + 1))
    ring = lambda q: np.column_stack([x + q * np.cos(t), y + q * np.sin(t)])
    return Polygon([*ring(r), *ring(r + wide)[::-1]])


def curve(points, n=16):
    """A smooth line through (x, y) points."""
    p = arr(*points)
    s = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(p, axis=0).T))])
    t = np.linspace(0, s[-1], n)
    k = np.clip(np.searchsorted(s, t, side="right") - 1, 0, len(p) - 2)
    q = np.vstack([2 * p[0] - p[1], p, 2 * p[-1] - p[-2]])
    f = ((t - s[k]) / (s[k + 1] - s[k]))[:, None]
    a, b, c, d = q[k], q[k + 1], q[k + 2], q[k + 3]
    return .5 * (2 * b + (c - a) * f + (2 * a - 5 * b + 4 * c - d) * f ** 2 + (3 * b - a - 3 * c + d) * f ** 3)


def bowed(F, x, w, out, n=6):
    """The plan of a rounded bay before a board."""
    t = np.linspace(np.pi, 0, n + 1)
    return np.array([F.at(arr((x + w / 2 * np.cos(q), 0)), out * np.sin(q) ** .8 if 0 < q < np.pi else 0.0)[0][:2] for q in t])


def band(m, line, y0, y1, finish, closed=False):
    """An upright strip along a ground plan's line; its face looks to the right of the way."""
    line = np.asarray(line)
    for a, b in zip(line[:-1], line[1:]):
        F, l = between(a, b)
        Board(m, F).flat(-l / 2, l / 2, y0, y1, 0, finish)


def balcony(m, line, y, high=.95, finish=IRON, thick=.18, floor=STONE):
    """A balcony of any plan: its slab, and thin bars along the outer line."""
    line = np.asarray(line)
    plate(m, orient(Polygon(line).buffer(0), 1.0), y - thick, y, floor)
    for a, b in zip(line[:-1], line[1:]):
        F, l = between(a, b)
        n = max(int(l / .14), 1)
        x = -l / 2 + (np.arange(n) + .5) * l / n
        for G, z in ((F, -.05), (Frame(F.o, -F.n), .05)):
            B = Board(m, G)
            B.flat(x - .012, x + .012, y, y + high, z, finish)
            B.flat(-l / 2, l / 2, y + high - .05, y + high, z, finish)
            B.flat(-l / 2, l / 2, y + .1, y + .13, z, finish)


# --- Guimard: Castel Béranger -------------------------------------------------------------------------------------------------------------------------

BUFF = immeuble([3.9, 6.9, 9.9, 12.9, 15.9], 19.2, 2.9, 1.1, rails=(), finish=CREAM, trim=STONE, ground=dict(high=2.5, wide=1.1, y=.9, fill="win"))


def beranger(m, plans, site):
    """1898, "house of the year" and "Castel Dérangé": stone, buff and red brick, enamelled bricks and sea-green iron, no two windows alike. v = -12.8 is the corner of the Hameau Béranger."""
    whole = whole_of(plans, .25)
    face = lambda p, n, l: None if n[0] > .8 and p[0] > -1.0 else BUFF
    front_, back = box(-13.4, -14, 2, 14), box(-40, -20, -13.4, 20)
    block(m, whole, site, face, 19.2, mansard(19.2, 3.6, 1.7, .9, 5.0), [(back, 18.4, mansard(18.4, 2.0, 1.4, .8, 5.0), BUFF)], court=BUFF)
    F, l = between((.35, -12.8), (.35, 12.8))
    floors = (3.9, 6.9, 9.9, 12.9, 15.9)
    H = [hole(x, .9, 1.25, 2.2, "seg", frame=.16) for x in (-5.8, -2.8, 2.9, 6.3)] + [hole(9.6, .7, 2.2, 2.5, "flat", "shop"), hole(4.6, .9, .7, 2.0, "arch")]
    for k, y in enumerate(floors):
        H += [hole(x, y + .55, w, 2.05 if k < 4 else 1.9, "seg" if (i + k) % 2 else "flat", frame=.12 if k < 2 else 0) for i, (x, w) in enumerate(((-5.8, 1.25), (-2.8, 1.25), (.3, 1.25), (2.9, 1.1), (6.3, 1.15)))]
        H += [hole(4.6, y + .3 + .5 * (k % 2), .62, 1.7, "arch")] + [hole(-10.6, y + .5, .72, 1.6, "arch", frame=.14)]
    H += [hole(-10.6, .5, 1.0, 1.9, "arch", frame=.2)]
    door = FR.shape_of(1.55, 3.1, "arch", .3, 0)
    H += [dict(hole(.3, 0, 1.55, 3.1, "arch", None), shape=door)]
    tower = box(-l / 2, -1.5, -8.4, 19.2)
    stone = shapely.union_all([box(-8.4, -1.5, l / 2, 6.9), box(-8.4, 6.9, -7.6, 8.4), box(3.7, 6.9, 5.4, 9.0)])
    red = shapely.union_all([box(1.55, 9.9, 3.95, 18.0), box(-4.3, 15.4, -1.2, 19.2), box(-7.5, 12.4, -4.4, 15.2)])
    glazed = box(3.95, 9.0, 5.3, 19.2)
    rest = box(-8.4, 6.9, l / 2, 19.2).difference(shapely.union_all([stone, red, glazed]))
    cut(m, F, [(tower, BRICK, .45), (stone, STONE), (red, BRICK, .03), (glazed, FROST, .02), (rest, CREAM)], H)
    G = Frame(F.at(arr((-8.4, 0)), .45)[0], F.r)                                       # the tower's side
    Board(m, G).flat(0, 1.0, -1.5, 19.2, 0, BRICK)
    B = Board(m, F)
    B.bar(-8.4, l / 2, 6.75, 7.0, 0, .12, STONE)
    B.bar(-l / 2 - .1, -8.3, 3.5, 3.8, 0, .55, STONE)
    # The entrance: a wide arch on two thick little columns, no two alike, and a gate of whips and curls.
    m.relief(F, arc(.3, 1.9, .82, .42), 0, .3, STONE)
    for e in (-1, 1):
        x = .3 + e * 1.12
        c = F.at(arr((x, 0)), .22)[0]
        m.lathe((c[0], c[1], 0), [(.36, 0), (.36, .75), (.24, .85), (.19 + .02 * e, 1.5), (.2, 2.2), (.33, 2.45), (.36, 2.7), (.2, 2.75)], 9, STONE)
    m.relief(F, door, -.62, -.6, DARK, sides=False)
    for e in (-1, 1):
        for k, pts in enumerate((((.0, .1), (.08, 1.0), (.35, 1.9), (.28, 2.5), (.08, 2.75)), ((.7, .1), (.62, .9), (.35, 1.5), (.45, 2.1), (.62, 2.2)), ((.35, .1), (.3, .8), (.55, 1.3), (.5, 1.75), (.3, 1.65)))):
            q = LineString(curve([(.3 + e * x, y) for x, y in pts], 12)).buffer(.03, quad_segs=1)
            m.relief(F, q.intersection(door), -.5, -.44, VERDIGRIS)
        m.relief(F, Point(.3 + e * .45, .55).buffer(.34, 3).intersection(door), -.5, -.46, CLAY)
    FR.crown(m, F, "mask", .3, 3.35, 1.4, .0)
    # Balconies of sea-green iron, their masks said to be the architect's own face.
    for x, y, w in ((-2.8, 6.9, 1.9), (.3, 6.9, 1.7), (-5.8, 9.9, 1.9), (-2.8, 12.9, 1.9), (2.9, 9.9, 1.7), (6.3, 12.9, 2.0), (.3, 12.9, 1.7), (.3, 15.9, 1.9), (6.3, 6.9, 1.7), (6.3, 15.9, 1.7)):
        y += .55
        railing(m, F, x - w / 2, x + w / 2, y - .02, .8, 0, .42, finish=VERDIGRIS)
        for q in np.linspace(x - w * .3, x + w * .3, 3):
            m.buds([F.at(arr((q, y + .42)), .47)[0]], .15, VERDIGRIS)
    for k in (3, 4):                                                                  # iron lintels
        for x in (-5.8, -2.8, .3, 2.9, 6.3):
            B.bar(x - .85, x + .85, floors[k] + 2.62, floors[k] + 2.8, 0, .1, VERDIGRIS)
    B.bar(8.0, l / 2, 3.35, 3.75, 0, .3, VERDIGRIS)
    # The bay window on the right, three storeys of stone and glass on two brackets, a terrace on top.
    bay = bowed(F, 9.9, 3.6, .95, 4)
    for a, b in zip(bay[:-1], bay[1:]):
        grid(m, a, b, 6.9, 15.9, dict(least=.4, storey=3.0, pitch=.95, y=.8, high=1.85, holes=((0, .72),), deep=.14, wall=STONE, glass=GLASS, bars=0, shade=.3, head=.02, ground=6.9, crown=None))
    under(m, orient(Polygon(bay).buffer(0), 1.0), 6.9, STONE)
    balcony(m, bay, 15.9, finish=VERDIGRIS)
    for x in (8.9, 10.9):
        m.relief(F, Polygon([(x - .16, 5.6), (x + .16, 5.6), (x + .16, 6.9), (x - .16, 6.9)]), 0, .7, STONE)
    # Along the hameau: a glazed bay at the corner on the first floor, and a sea horse on the brick.
    S, sl = facing(whole, (0, -12.8), (-9.5, -13.2))
    e = bowed(S, sl * .5 - 2.6, 3.4, .8, 3) if S.n[1] < 0 else bowed(S, 0, 3.4, .8, 3)
    for a, b in zip(e[:-1], e[1:]):
        grid(m, a, b, 6.2, 9.4, dict(least=.4, storey=3.2, pitch=.9, y=.8, high=2.0, holes=((0, .7),), deep=.1, wall=VERDIGRIS, glass=GLASS, bars=0, shade=.2, head=.02, ground=6.2, crown=None))
    q = orient(Polygon(e).buffer(0), 1.0)
    under(m, q, 6.2, STONE)
    LV.flat(m, q, 9.4)
    for x in (-10.6, -5.8, 0.3, 6.3):                                                # gables and dormers
        FR.dormer(m, F, x, 19.4, 1.15, 2.1, "stone", z=-.4)
    B.bar(-l / 2, l / 2, 18.95, 19.25, 0, .5, VERDIGRIS)
    chimneys(m, [(-4, -8.4, (1, 0), 2.6), (-7, 5.4, (1, 0), 2.6), (-7, -12, (1, 0), 2.0), (-24, -9, (1, 0), 2.4)], 19.0, 24.9)
    return whole


# --- Guimard: his own house ---------------------------------------------------------------------------------------------------------------------------

def guimard(m, plans, site):
    """1912: a wedge of pale brick between the Avenue Mozart and the Villa Flore, whose stone frames flow out of the walls. The wall at u = 0 belongs to the neighbour."""
    P = [(.1, 8.5), (-8.0, 2.45), (-8.9, 1.2), (-8.45, .0), (-1.9, -9.2), (.1, -8.5)]
    TOP, W = 13.4, Polygon(P)
    plan = orient(W, 1.0)
    shell(m, [(plan, TOP + 3.2, None, lambda a, b, over, top, n: grid(m, a, b, None, 17.0, dict(wall=CREAM, storey=3.0, pitch=99, ground=1.4, foot=("wall", STONE), crown=(.3, .1, STONE))) if n[0] > .8 else None)])
    for a, b, k in ((P[0], P[1], 0), (P[1], P[2], 2), (P[2], P[3], 2), (P[3], P[4], 1)):
        F, l = facing(W, a, b)
        B = Board(m, F)
        if k == 0:                                                                      # Avenue Mozart: the door, a balcony, high windows
            H = [hole(-l / 2 + 2.4, 0, 1.5, 2.9, "arch", "door", .5), hole(1.2, 1.5, 1.6, 1.9, "seg", frame=.22), hole(3.6, 1.5, .8, 1.9, "seg", frame=.2),
                 hole(-3.2, 4.9, 1.2, 2.2, "seg", frame=.24), hole(-.6, 4.9, 1.2, 2.2, "seg", frame=.24), hole(2.6, 4.7, 1.9, 2.5, "arch", frame=.3),
                 hole(-3.0, 8.3, 1.2, 2.1, "flat", frame=.2), hole(.2, 8.3, 1.2, 2.1, frame=.2), hole(3.1, 8.3, 1.3, 2.1, "seg", frame=.24), hole(-2.4, 11.4, 1.2, 1.7, frame=.2), hole(1.6, 11.4, 1.2, 1.7, frame=.2)]
        elif k == 1:                                                                    # Villa Flore: a row of narrow lights between thin piers, the studio's great window under the roof
            H = [hole(-4.6 + .62 * i, 1.7 + .12 * i, .42, 1.7 - .12 * i, "arch", "iron", .3) for i in range(5)] + [hole(1.2, 1.5, .9, 1.8, "seg", frame=.2), hole(4.2, 1.5, .8, 1.7, "seg", frame=.18)]
            H += [hole(x, .1, .6, .5, "seg", "iron") for x in (-4.0, -2.6, 1.2, 4.2)]
            H += [hole(-3.2, 4.7, 2.0, 2.4, "arch", "fine", frame=.32), hole(1.2, 5.6, 1.0, 1.9, "seg", frame=.22), hole(4.2, 6.6, .9, 1.7, "seg", frame=.2), hole(-3.2, 8.2, 1.2, 1.9, "seg", frame=.22), hole(1.0, 9.0, 1.0, 1.7, "seg", frame=.2), hole(4.4, 10.2, .8, 1.5, frame=.16)]
            H += [hole(-.4, 12.0, 3.4, 2.9, "flat", "iron", .2, frame=.26)]
        else:                                                                           # the round corner
            H = [hole(0, 1.5, .8, 1.9, "seg", frame=.12), hole(0, 4.9, .85, 2.3, "seg"), hole(0, 8.3, .85, 2.2, "seg")]
        top = 15.8 if k == 1 else TOP + .2
        cut(m, F, [(box(-l / 2 - .02, 1.35, l / 2 + .02, top), CREAM), (box(-l / 2 - .02, -1.5, l / 2 + .02, 1.35), STONE, .1)], H, .5)
        B.bar(-l / 2 - .1, l / 2 + .1, top - .25, top, 0, .32, STONE)
        for h in H:
            if h["y"] > 1 and h["frame"]:                                                # a sill that swells out of the wall
                x, y, w = h["x"], h["y"], h["w"]
                m.relief(F, Polygon(np.vstack([curve([(x - w * .85, y), (x - w * .55, y - .32), (x, y - .42), (x + w * .55, y - .32), (x + w * .85, y)], 9)])), 0, .24, STONE)
        for x, y, w in {0: ((-1.9, 4.9, 4.4), (.2, 8.3, 1.9)), 1: ((-3.2, 4.7, 2.6), (-3.2, 8.2, 1.9)), 2: ()}[k]:
            railing(m, F, x - w / 2, x + w / 2, y - .02, .85, 0, .5)
    corner = np.array([(-6.6, 3.5), (-8.5, 3.0), (-9.8, 1.6), (-9.6, .0), (-7.9, -.8)])
    for y in (4.75, 8.15, TOP):
        balcony(m, corner if y < 13 else np.array([(.1, 9.1), (-8.2, 3.0), (-9.6, 1.4), (-9.1, -.3), (-7.0, -3.3)]), y, .9)
    back = Polygon([(0, 7.0), (-6.4, 1.9), (-6.9, .9), (-6.2, -.6), (-1.6, -7.0), (0, -7.0)])
    LV.flat(m, W, TOP)
    house = dict(storey=2.9, pitch=2.0, y=.7, high=1.6, holes=((0, 1.1),), deep=.2, wall=CREAM, glass=GLASS, bars=1, head=.4, crown=(.2, .25, STONE), ground=TOP)
    shell(m, [(orient(back, 1.0), 16.4, [(.3, 16.6), (1.8, 18.6), (3.0, 19.0)], lambda a, b, over, top, n: grid(m, a, b, TOP, top, house))])
    plate(m, Polygon([(-7.6, -1.0), (-1.9, -9.2), (-.2, -8.6), (-4.6, 1.0)]), 15.6, 15.8, LEAD)
    FR.chimney(m, -.8, 2.5, (0, 1), 2.2, 15.0, 21.0)
    return W


# --- Guimard: Hôtel Mezzara ---------------------------------------------------------------------------------------------------------------------------

def mezzara(m, plans, site):
    """1911, for a lace maker: three storeys that swell and sink like cloth under a round gable, a stair turret on the left, a fence of cast iron before them."""
    whole = whole_of(plans, .25)
    body = whole.intersection(box(-30, -5.75, .02, 9))
    side = whole.intersection(box(-30, -12, 9, -5.77))
    plain = dict(storey=3.6, pitch=3.0, y=.9, high=1.9, holes=((0, 1.2),), deep=.25, wall=CREAM, glass=GLASS, bars=1, ground=1.0, foot=("wall", STONE), head=.8, crown=(.2, .2, STONE))
    look = lambda p, n, l: None if n[0] > .8 and p[0] > -1.5 else plain
    shell(m, [(body, 11.2, [(.2, 11.4), (3.0, 12.9), (5.6, 13.2)], dressed(m, look)), (side.intersection(box(-30, -12, -3.2, -5)), 9.6, [(.2, 9.8), (1.6, 12.2)], dressed(m, look))])
    F, l = between((0, -5.75), (0, 5.7))
    gable = Polygon([(-l / 2, -1.5), (l / 2, -1.5), (l / 2, 9.6), (3.6, 9.8), (3.4, 11.3), *curve([(3.0, 11.5), (1.9, 12.0), (1.4, 12.7), (0, 13.1), (-1.4, 12.7), (-1.9, 12.0), (-3.0, 11.5)], 15), (-3.4, 11.3), (-3.6, 10.6), (-l / 2, 10.4)])
    H = [hole(-4.7, 2.1, .8, 1.9, "flat"), hole(4.5, .55, 1.55, 3.1, "seg", "door", .4, frame=.2)]
    H += [hole(-2.5, 5.2, 1.35, 2.0, "flat"), hole(2.5, 5.2, 1.35, 2.0, "flat"), hole(-2.4, 8.7, 1.25, 1.9), hole(2.4, 8.7, 1.25, 1.9)]
    H += [dict(hole(x, 9.0, .52, 2.1, "arch", "win", .5)) for x in (-.68, 0, .68)]
    loggia = FR.shape_of(2.2, 2.75, "seg", 0, 4.95)
    great = Polygon([(-2.95, 1.7), (2.95, 1.7), *curve([(2.95, 3.4), (2.3, 4.05), (1.1, 4.45), (0, 4.5), (-1.1, 4.45), (-2.3, 4.05), (-2.95, 3.4)], 13)])
    cut(m, F, [(gable.difference(box(-9, -2, 9, 1.35)), CREAM), (gable.intersection(box(-9, -2, 9, 1.35)), STONE, .08)], [*H, dict(hole(0, 5, 2, 2, "flat", None), shape=loggia), dict(hole(0, 2, 2, 2, "flat", None), shape=great)], .6)
    B = Board(m, F)
    m.relief(F, great, -.62, -.6, CREAM, sides=False)
    for q, w in ((loggia, .24), (great, .3)):
        m.relief(F, q.buffer(w).difference(q).intersection(box(-9, q.bounds[1], 9, 99)), 0, .16, STONE)
    FR.filling(m, F, FR.shape_of(1.5, 2.3, "arch", 0, 4.95), 0, 4.95, 1.5, 2.3, "fine", 0, .8)
    m.relief(F, loggia.difference(FR.shape_of(1.5, 2.3, "arch", 0, 4.95)), -.82, -.75, STONE)
    bay = bowed(F.moved(z=-.6), 0, 3.4, 1.1, 5)
    for a, b in zip(bay[:-1], bay[1:]):
        grid(m, a, b, 1.7, 4.35, dict(least=.3, storey=2.65, pitch=.72, y=.5, high=1.85, holes=((0, .56),), deep=.1, wall=STONE, glass=GLASS, bars=0, shade=.0, head=.02, ground=1.7, crown=None))
    LV.flat(m, orient(Polygon(bay).buffer(0), 1.0), 4.35, STONE)
    under(m, orient(Polygon(bay).buffer(0), 1.0), 1.7, STONE)
    balcony(m, bowed(F, 0, 2.7, .75, 5), 4.95)
    for x, y, w in ((-2.4, 8.7, 1.5), (2.4, 8.7, 1.5), (0, 9.0, 2.0)):
        railing(m, F, x - w / 2, x + w / 2, y - .02, .55, 0, .3)
    for x, y in ((-2.5, 5.2), (2.5, 5.2)):
        m.block(F, x - .95, x + .95, y - .26, y, 0, .26, STONE)
    edge = curve([(3.4, 11.3), (2.4, 11.75), (1.5, 12.7), (0, 13.1), (-1.5, 12.7), (-2.4, 11.75), (-3.4, 11.3)], 15)
    m.relief(F, LineString(edge).buffer(.14, quad_segs=1), -.7, .2, STONE)
    # The turret: half in the wall, with an upper storey that steps out.
    c, r = (.35, -7.35), 1.75
    ring = np.array([(c[0] + r * np.cos(t), c[1] + r * np.sin(t)) for t in np.linspace(-1.9, 1.75, 9)])
    for a, b in zip(ring[:-1], ring[1:]):
        G, w = between(a, b)
        mid = (a + b) / 2 - c
        way = np.degrees(np.arctan2(mid[1], mid[0]))
        H = [hole(0, 5.4 + (.4 if way > 0 else 0), .5, 1.5), hole(0, 9.4, .8, 1.5)] if -60 < way < 60 else [hole(0, 2.6, .35, .7)]
        cut(m, G, [(box(-w / 2 - .01, 1.3, w / 2 + .01, 11.6), CREAM), (box(-w / 2 - .01, -1.5, w / 2 + .01, 1.3), STONE, .1)], [h for h in H if h["w"] < w - .05], .3)
        Board(m, G).bar(-w / 2, w / 2, 8.4, 8.6, 0, .16, STONE)
        Board(m, G).bar(-w / 2, w / 2, 11.3, 11.6, 0, .25, STONE)
    m.lathe((*c, 11.6), [(r + .35, 0), (r * .8, .9), (.6, 2.3), (0, 2.8)], 12, SLATE)
    inner = side.intersection(box(-3.4, -12, c[0], -5))
    shell(m, [(inner, 9.6, [(.2, 9.8), (1.6, 12.2)], dressed(m, look))])
    # The fence on its low wall along the street.
    G, w = between((3.0, -8.6), (3.0, 5.6))
    m.block(G, -w / 2, w / 2, -.5, .55, -.3, 0, STONE)
    FR.grille(m, G, -w / 2, w / 2, .55, 1.25, -.15, .17, False)
    return whole.union(box(-1, -9, 3.05, 5.7))


# --- Lavirotte ----------------------------------------------------------------------------------------------------------------------------------------

FLATS = immeuble([4.6, 8.6, 12.4, 15.8], 19.4, 3.0, 1.15, rails=(), ground=dict(y=1.0, high=2.6, wide=1.2, fill="win"), trim=STONE)


def lavirotte(m, plans, site):
    """29 Avenue Rapp, 1901, prize for the best front of the year: two storeys of carved stone, and above them glazed stoneware by Bigot in browns and greens under a great arch."""
    whole = whole_of(plans, .25)
    block(m, whole, site, lambda p, n, l: None if n[0] > .8 and p[0] > -1 else FLATS, 19.3, mansard(19.3, 5.6, 2.0, 1.6, 5.0), court=dict(FLATS, finish=CREAM))
    F, l = between((0, -7.0), (0, 7.0))
    B, X = Board(m, F), (-5.2, -1.75, 1.75, 5.2)
    W = lambda y0, y1: box(-l / 2, y0, l / 2, y1)
    H = [hole(x, 1.7, 1.45, 2.5) for x in (X[0], X[1], X[3])] + [hole(x, .25, 1.4, .7, "flat", "iron") for x in (X[0], X[1], X[3])]
    H += [hole(x, 5.4, 1.75, 2.5) for x in X]
    door = FR.shape_of(1.9, 3.5, "arch", X[2], 0)
    cut(m, F, [(W(-1.5, 9.0), STONE)], [*H, dict(hole(X[2], 0, 2, 3, "flat", None), shape=door)], .6)
    B.bar(-l / 2, l / 2, 1.05, 1.3, 0, .14, STONE)
    for x in X:                                                                      # four hoods, each on a stem that opens like a leaf
        m.relief(F, arc(x, 7.0, 1.42, .36), 0, .55, STONE)
        m.relief(F, arc(x, 7.0, 1.2, .24), 0, .25, STONE)
        for e in (-1, 1):
            m.relief(F, Polygon(curve([(x + e * 1.2, 7.2), (x + e * 1.75, 7.0), (x + e * 1.6, 5.9), (x + e * 1.25, 5.3), (x + e * 1.05, 5.6), (x + e * 1.25, 6.4)], 12)), 0, .3, STONE)
        if x != X[2]:
            m.relief(F, Polygon([(x - .8, 4.45), (x + .8, 4.45), (x + 1.0, 5.3), (x - 1.0, 5.3)]), 0, .28, VERDIGRIS)
            railing(m, F, x - .95, x + .95, 5.35, .55, 0, .35)
    # The door in its frame of roots and vines, with a head above and two figures that lean on it.
    for k, (w, z) in enumerate(((.55, .5), (.32, .72))):
        q = door.buffer(w, quad_segs=3).difference(door.buffer(w - .28 if k else 0)).intersection(box(-9, 0, 9, 9))
        m.relief(F, q, 0, z, STONE)
    for e in (-1, 1):
        x = X[2] + e
        m.relief(F, LineString(curve([(X[2] + e * 1.55, 0), (X[2] + e * 1.35, 1.2), (X[2] + e * 1.75, 2.4), (X[2] + e * 1.35, 3.7), (X[2] + e * .9, 4.6), (X[2] + e * 1.3, 5.5)], 16)).buffer(.17, quad_segs=2), 0, .62, STONE)
        FR.figure(m, F, X[2] + e * 1.0, 4.55, .35, 1.7, "robe", STONE, 3 + e)
    m.buds([F.at(arr((X[2], 4.45)), .62)[0]], .42, STONE)
    for e in (-1, 1):                                                                 # leaves of dark wood around two great ovals of glass
        m.relief(F, box(X[2] + min(0, e * .95), 0, X[2] + max(0, e * .95), 3.6).intersection(door), -.5, -.4, WOOD)
        for y, ry in ((1.2, .75), (2.75, .5)):
            q = shapely.affinity.translate(shapely.affinity.scale(Point(0, 0).buffer(1, 4), .32, ry), X[2] + e * .46, y).intersection(door.buffer(-.1))
            m.relief(F, q, -.4, -.37, GLASS, sides=False)
    # The balustrade over the first floor.
    B.bar(-l / 2, l / 2, 8.75, 9.05, 0, .75, STONE)
    LV.balustrade(m, F, -l / 2, l / 2, 9.05, .85, .72, 2.4)
    # Stoneware: a wall with a wide arch, one deep bay behind it.
    big = shapely.union_all([box(-3.15, 9.0, 4.0, 13.4), shapely.affinity.translate(shapely.affinity.scale(Point(0, 0).buffer(1, 8), 3.575, 2.45), .425, 13.4).intersection(box(-9, 13.4, 9, 99))])
    H = [hole(-5.1, 9.5, 1.5, 2.5, frame=.12), hole(-5.1, 12.9, 1.5, 2.5, frame=.12), hole(5.45, 9.5, 1.3, 2.4, frame=.12), hole(5.45, 13.0, 1.35, 2.2, "arch", frame=.3), hole(-5.1, 16.7, 1.5, 2.2, "arch", frame=.24)]
    logs = [FR.shape_of(1.75, 2.45, "arch", x, 16.6) for x in (-2.4, -.35, 1.7, 3.75, 5.75)]
    deep = [dict(hole(0, 0, 1, 1, "flat", None), shape=q) for q in (big, *logs)]
    cut(m, F, [(W(9.0, 19.35), OCHRE)], H + deep, .9, CLAY)
    G = F.moved(z=-.9)
    inner = [hole(x, 9.4, 1.35, 2.4) for x in (-1.7, .425, 2.55)] + [hole(-1.3, 12.95, 1.0, 2.2, "arch"), hole(.425, 12.95, 1.5, 2.5), hole(2.15, 12.95, 1.0, 2.2, "arch")]
    cut(m, G, [(big, OCHRE)], inner, .3)
    cut(m, G, [(box(-3.4, 16.5, 6.8, 19.3), OCHRE)], [hole(x, 16.6, 1.1, 2.0) for x in (-2.4, -.35, 1.7, 3.75, 5.75)], .3)
    rim = big.buffer(.42, quad_segs=2).difference(big).intersection(box(-9, 9.05, 9, 99))
    m.relief(F, rim, 0, .5, CLAY)
    for q in H:                                                                      # frames of darker stoneware
        if q["y"] > 9:
            m.relief(F, q["shape"].buffer(.26).difference(q["shape"].buffer(.1)), 0, .13, BRICK)
    for y in (9.05, 12.35, 15.95):
        B.bar(-l / 2, -3.7, y, y + .22, 0, .16, CLAY)
        B.bar(4.45, l / 2, y, y + .22, 0, .16, CLAY)
    balcony(m, bowed(F.moved(z=-.9), .425, 5.4, 1.9, 7), 12.75, .9, floor=CREAM)
    m.lathe(tuple(F.at(arr((.425, 0)), -.55)[0][:2]) + (11.3,), [(.12, 0), (.35, .3), (.3, .8), (.75, 1.3)], 8, CLAY)
    # The round oriel on the right grows out of the wall on a bunch of leaves.
    o = bowed(F, 5.45, 2.5, .7, 5)
    for a, b in zip(o[:-1], o[1:]):
        band(m, [a, b], 12.2, 12.95, CLAY)
    c = F.at(arr((5.45, 0)), .0)[0]
    m.lathe((c[0], c[1], 10.6), [(.15, 0), (.5, .4), (.55, .9), (1.1, 1.6)], 10, CLAY)
    plate(m, orient(Polygon(o).buffer(0), 1.0), 12.75, 12.95, CLAY)
    # The loggia: green columns two by two.
    for x in (-3.42, -1.37, .68, 2.73, 4.75):
        for e in (-.0,):
            p = F.at(arr((x + e, 0)), -.12)[0]
            m.lathe((p[0], p[1], 16.6), [(.22, 0), (.22, .15), (.15, .25), (.14, 1.35), (.24, 1.6), (.24, 1.7)], 8, VERDIGRIS)
    B.bar(-3.3, 6.75, 16.25, 16.6, -.9, .22, CLAY)
    B.bar(-3.3, 6.75, 16.6, 17.25, -.28, -.2, VERDIGRIS)
    B.bar(-l / 2, l / 2, 19.1, 19.45, 0, .4, CLAY)
    railing(m, F, -l / 2 + .2, l / 2 - .2, 19.45, .9, -.1, .4, slab=False, finish=VERDIGRIS)
    for x in X:
        FR.dormer(m, F, x, 19.5, 1.2, 2.3, "stone", z=-.7, finish=BRICK)
        for e in (-1, 1):
            m.buds([F.at(arr((x + e * .85, 21.3)), -.35)[0]], .3, VERDIGRIS)
    m.relief(F, Polygon([(2.2, 21.9), (6.9, 21.9), (6.6, 25.4), (5.2, 26.6), (3.6, 25.4)]), -2.2, -2.0, CLAY)
    chimneys(m, [(-4, -6.5, (1, 0), 3.0), (-5, 6.4, (1, 0), 3.0)], 19.0, 27.0)
    return whole


def ceramic(m, plans, site):
    """Céramic Hôtel, 34 Avenue de Wagram, 1904: cream stoneware by Bigot, wisteria winding up the walls, and a bay that swells out over three storeys."""
    whole = whole_of(plans, .25)
    flats = dict(FLATS, finish=CREAM)
    block(m, whole, site, lambda p, n, l: None if n[0] > .8 and p[0] > -1 else flats, 19.2, mansard(19.2, 3.0, 1.6, .8, 5.0), court=flats)
    F, l = between((0, -5.7), (0, 5.7))
    B = Board(m, F)
    door = FR.shape_of(2.3, 4.2, "arch", 3.75, 0)
    H = [hole(-4.55, 1.5, 1.0, 2.9), hole(-2.75, 1.5, 1.25, 2.9), hole(.35, 1.5, 3.2, 2.9, "flat", "shop"), hole(-4.55, .1, 1.0, .9, "flat", "iron"), hole(-2.75, .1, 1.25, .9, "flat", "iron"), hole(.35, .1, 3.2, .9, "flat", "iron")]
    for y in (5.7, 8.9, 12.1):
        H += [hole(2.0, y, 1.2, 2.2, "seg", frame=.12), hole(4.3, y, 1.2, 2.2, "seg", frame=.12)]
    H += [hole(x, 15.9, 1.15, 2.3, "seg", frame=.14) for x in (-4.4, -2.2, 0, 2.2, 4.4)]
    cut(m, F, [(box(-l / 2, -1.5, l / 2, 19.2), CREAM)], [*H, dict(hole(0, 0, 1, 1, "flat", None), shape=door)], .6, STONE)
    FR.filling(m, F, FR.shape_of(2.0, 3.8, "flat", 3.75, .3).intersection(door), 3.75, .3, 2.0, 3.8, "iron", 0, 1.2)
    m.relief(F, door.buffer(.5).difference(door).intersection(box(-9, 0, 9, 9)), 0, .3, STONE)
    m.relief(F, box(-1.0, 0, 1.0, .3).intersection(box(-9, 0, 9, 9)), 0, .02, STONE)
    vine = []
    for x, t in ((-5.45, 0), (-3.65, 1), (-1.6, 2), (2.25, 3), (5.45, 4)):                                         # stems between the openings
        for e in (-.09, .09):
            y = np.linspace(.9, 5.0, 16)
            vine.append(LineString(np.column_stack([np.clip(x + e + .1 * np.sin(y * 2.6 + t + e * 20), -l / 2, l / 2), y])).buffer(.07, quad_segs=1))
        for i in range(9):                                                               # and bunches that hang from the beam
            q = np.clip(x + .16 * (i - 4), -l / 2 + .1, l / 2 - .1)
            drop = .25 + .55 * (np.sin(i * 2.4 + t) * .5 + .5) * (1 - abs(i - 4) / 6)
            m.buds([F.at(arr((q, 4.75 - k * .2)), .12)[0] for k in range(int(drop / .2) + 1)], .13, BROWN)
    m.relief(F, shapely.union_all(vine).difference(door.buffer(.3)), 0, .2, BROWN)
    beam = np.array(LineString(curve([(-l / 2, 4.9), (-3.6, 5.05), (-1.0, 4.95), (1.6, 4.9), (2.6, 4.95), (3.75, 5.15), (l / 2, 4.95)], 20)).coords)
    m.relief(F, LineString(beam).buffer(.2, cap_style="flat"), 0, .34, STONE)
    # The bay: three storeys, each a little further out, under a balcony that follows it.
    s = dict(least=.4, storey=3.2, pitch=1.0, y=.75, high=2.0, holes=((0, .8),), deep=.16, wall=CREAM, glass=GLASS, bars=0, shade=.3, head=.02, crown=None)
    for k, (y0, out) in enumerate(((5.25, .75), (8.45, .95), (11.65, 1.1))):
        bay = bowed(F, -2.75, 5.0, out, 6)
        for a, b in zip(bay[:-1], bay[1:]):
            grid(m, a, b, y0, y0 + 3.2, dict(s, ground=y0))
        g = orient(Polygon(bay).buffer(0), 1.0)
        under(m, g, y0, BROWN)
        balcony(m, bowed(F, -2.75, 5.2, out + .28, 6), y0 + .12, .8, floor=STONE)
        LV.flat(m, g, y0 + 3.2, STONE)
    for y in (5.7, 8.9, 12.1):
        balcony(m, bowed(F, 3.15, 3.8, .55, 6), y - .02, .8)
        m.relief(F, LineString(curve([(1.0, y + 2.4), (1.4, y + 2.75), (3.1, y + 2.6), (4.9, y + 2.8), (5.3, y + 2.4)], 12)).buffer(.09, quad_segs=1), 0, .16, BROWN)
    top = np.vstack([F.at(arr((-l / 2, 0)), .15)[0][:2], bowed(F, -2.75, 5.4, 1.35, 6)[1:-1], F.at(arr((1.2, 0)), .5)[0][:2], F.at(arr((4.8, 0)), .55)[0][:2], F.at(arr((l / 2, 0)), .15)[0][:2]])
    balcony(m, top, 15.35, .95, floor=STONE)
    LT.bent(m, LT.along(top, .5), "jost_light", "CERAMIC HOTEL", 15.62, .5, .06, .05, CREAM, gap=.45, back=True)
    for x in np.linspace(.4, 5.0, 4):                                               # seed heads under the balcony
        m.relief(F, Polygon(curve([(x - .1, 14.35), (x - .2, 14.8), (x - .42, 15.2), (x + .42, 15.2), (x + .2, 14.8), (x + .1, 14.35)], 9)), 0, .42, BROWN)
    B.bar(-l / 2, l / 2, 18.9, 19.3, 0, .45, STONE)
    for x in (-3.6, 0, 3.6):
        FR.dormer(m, F, x, 19.4, 1.1, 2.0, "stone", z=-.4)
    chimneys(m, [(-7, 5.0, (1, 0), 3.0), (-12, -4.4, (1, 0), 2.6)], 19.0, 25.4)
    return whole


# --- Perret -------------------------------------------------------------------------------------------------------------------------------------------

def perret(m, plans, site):
    """25 bis Rue Franklin, 1904: the first house of flats with a frame of concrete, filled with stoneware flowers. The front folds back in the middle, so that five rooms of each flat look at the Eiffel Tower."""
    whole = whole_of(plans, .2)
    LOW, TOP = 4.3, 25.7
    folded = arr((-3.6, -9.3), (0, -9.3), (0, -7.75), (.75, -7.75), (.75, -3.7), (-2.4, -2.75), (-2.4, -1.35), (-1.2, -.95), (-1.2, .95), (-2.4, 1.35), (-2.4, 2.75), (.75, 3.7), (.75, 7.75), (0, 7.75), (0, 9.3), (-3.6, 9.3))
    back = whole.intersection(box(-40, -12, -3.6, 12))
    rear = dict(storey=3.05, pitch=2.6, y=.8, high=1.75, holes=((0, 1.2),), deep=.2, wall=FROST, glass=GLASS, bars=1, ground=4.3, foot=("wall", CREAM), head=.4, crown=(.3, .1, CONCRETE))
    shell(m, [(back, TOP, FLAT, dressed(m, lambda p, n, l: None if n[0] > .8 and p[0] > -5 else rear))])
    base = dict(storey=3.05, y=.62, high=2.0, deep=.22, wall=TRAVERTINE, glass=GLASS, sash=PAINT, bars=1, shade=.3, head=.12, ground=LOW, crown=(.5, .12, TRAVERTINE), slab=(.2, .05, TRAVERTINE), pitch=9.0)
    for a, b in zip(folded[:-1], folded[1:]):
        l = float(np.hypot(*(b - a)))
        n = arr((b - a)[1], -(b - a)[0]) / l
        if a[0] == b[0] == -3.6 or a[1] == b[1] and abs(a[1]) > 9:
            continue
        wide = l > 3.4
        s = dict(base, least=.3, pitch=l, holes=((0, 2.5 if n[0] > .9 else 1.3),) if wide else ((0, max(l - .5, .3)),), bars=3 if wide and n[0] > .9 else 1)
        if abs(n[1]) > .9 and l < 1:
            s = dict(base, least=9)
        F, l = grid(m, a, b, LOW, TOP, s)
        if wide:                                                                    # flowers of stoneware in the panels
            B = Board(m, F)
            for k in range(7):
                y = LOW + k * 3.04
                for x0, x1 in ((-l / 2 + .25, -s["holes"][0][1] / 2 - .1), (s["holes"][0][1] / 2 + .1, l / 2 - .25)):
                    B.bar(x0, x1, y + .3, y + 2.75, 0, .03, CREAM)
                    for i in range(3):
                        m.buds([F.at(arr(((x0 + x1) / 2, y + .75 + .75 * i)), .03)[0]], min((x1 - x0) * .34, .3), CREAM)
        if .5 < n[0] < .97 and l > 2.5 or abs(n[1]) > .5 and l > 2.5:                     # small balconies in the fold
            for k in range(1, 7):
                railing(m, F, -l / 2 + .2, -l / 2 + 1.5, LOW + k * 3.04 + .1, .9, 0, .7)
    g = orient(Polygon(folded).buffer(0), 1.0)
    under(m, g, LOW, CREAM)
    LV.flat(m, g, TOP)
    # The ground floor behind it: glass between four posts.
    F, l = between((-1.0, -9.3), (-1.0, 9.3))
    Board(m, F).flat(-l / 2, l / 2, -1.5, LOW, 0, GLASS)
    H = [hole(x, .15, w, 3.4, "flat", "shop", .3) for x, w in ((-5.7, 3.4), (0, 5.6), (5.7, 3.4))] + [hole(8.4, 0, 1.2, 2.9, "flat", "door", .4)]
    cut(m, F.moved(z=.45), [(box(-l / 2, -1.5, l / 2, LOW), TRAVERTINE)], H, .4)
    for x in (-7.8, -3.7, 3.7, 7.8):
        m.block(F, x - .22, x + .22, -1.5, LOW, .45, 1.15, TRAVERTINE)
    railing(m, F, -3.6, 3.6, LOW + .1, .9, 1.0, .75)
    # Two storeys that stand back, with a garden on the roof.
    up = shapely.union_all([g, back]).buffer(-2.6, join_style="mitre").intersection(box(-14.5, -9, 9, 9))
    shell(m, [(max(shapely.get_parts(up), key=lambda q: q.area), 28.3, FLAT, dressed(m, dict(rear, ground=TOP, wall=TRAVERTINE)))])
    for v in (-5.7, 5.7):
        Q, w = between((.6, v - 1.7), (.6, v + 1.7))
        Board(m, Q).bar(np.array([-1.7, 1.45]), np.array([-1.45, 1.7]), TOP, TOP + 2.6, -.25, 0, TRAVERTINE)
        plate(m, box(-2.2, v - 1.9, .85, v + 1.9), TOP + 2.6, TOP + 2.9, TRAVERTINE)
        railing(m, Q, -1.4, 1.4, TOP + .5, .7, -.3, .3, slab=False)
    for v in (-3.2, -1.6, 0, 1.6, 3.2):
        m.buds([arr(-1.6 if abs(v) > 1 else -2.2, v, TOP + 3.0)], .7, VERDURE)
    return whole.union(g)


# --- Sauvage ------------------------------------------------------------------------------------------------------------------------------------------

def amiraux(m, plans, site):
    """Henri Sauvage, 1922 to 1927: flats for workers in steps of white tiles, a terrace for each, around the swimming pool in the hollow. u to the Rue Hermann-Lachapelle; Rue des Amiraux at v = 28."""
    whole = orient(Polygon(whole_of(plans, .3).exterior), 1.0)
    s = dict(storey=2.95, pitch=2.7, y=.25, high=2.1, holes=((0, 1.6),), deep=.18, wall=PAINT, glass=GLASS, sash=BROWN, bars=2, shade=.25, shades=CREAM, head=.3, ground=4.2, crown=(.85, .3, PAINT), foot=("wall",))
    shop = dict(s, foot=("glass", .35, 2.7, PAINT))
    tall = dict(s, y=.8, high=1.55, holes=((0, 1.2),), bars=1)
    parts, rest = [], whole
    core = whole.intersection(box(-27.0, -20.3, -2.4, 27))
    for k in range(6):                                                               # the steps, from the street inwards
        inner = whole.intersection(box(-29.6 + 1.02 * (k + 1), -30, 1.0 * -(k + 1) + .3, 40))
        ring = rest.difference(inner).intersection(box(-60, -10.6, 60, 10.7))
        for q in shapely.get_parts(ring):
            if q.geom_type == "Polygon" and q.area > 4:
                parts.append((q, 4.2 + 2.95 * (k + (k > 0) * 0), FLAT, dressed(m, s if k else shop)))
        rest = rest.difference(ring)
    ends = rest.intersection(shapely.union_all([box(-60, 10.7, 60, 40), box(-60, -40, 60, -10.6)]))
    high = ends.intersection(box(-26.5, -20.4, -4.2, 21.8))
    parts += [(q, 25.1, FLAT, dressed(m, tall)) for q in shapely.get_parts(high) if q.area > 6]
    parts += [(q, 19.0, FLAT, dressed(m, tall)) for q in shapely.get_parts(ends.difference(high.buffer(.01))) if q.area > 6]
    parts += [(q, 25.1, FLAT, dressed(m, s)) for q in shapely.get_parts(rest.difference(ends.buffer(.01))) if q.area > 6]
    shell(m, parts)
    for u, v in ((-1.4, 25.6), (-28.6, 24.6)):                                          # rounded bays climb the corners
        ring = Point(u + (1.1 if u > -10 else -1.1), v + .6).buffer(2.2, 3)
        shell(m, [(orient(ring, 1.0), 22.0, FLAT, dressed(m, dict(s, least=.4, pitch=1.15, y=.85, high=1.5, holes=((0, .9),), bars=0, crown=(.5, .1, PAINT))))])
    F, l = between((-1.9, 28.1), (-27.4, 26.95))
    B = Board(m, F)
    letters(m, F, "PISCINE", 0, 3.35, .6, .05, .04, .16, CLAY)
    B.bar(np.arange(-5, 6, 2) - .1, np.arange(-5, 6, 2) + .1, 7.0, 8.3, 0, .5, BLUE)
    return whole


# --- Swimming pools -----------------------------------------------------------------------------------------------------------------------------------

def cailles(m, plans, site):
    """Louis Bonnier, 1924: a low front of red brick under a roof that rolls like a wave, brick wings behind a tower on the right, and the white vaults of the hall above. u to the Place Paul-Verlaine."""
    whole = whole_of(plans, .3)
    zone = lambda *b: whole.intersection(box(*b))
    brick = dict(pitch=3.0, rows=[dict(y=1.0, high=2.0, wide=1.2, top="arch", frame=0), dict(y=4.9, high=1.8, wide=1.2, frame=0)], ledges=[(4.2, .3, .1)], finish=BRICK, trim=BRICK)
    side = dict(pitch=5.6, rows=[dict(y=6.6, high=3.0, wide=4.0, top="arch", fill="iron", frame=0)], finish=CONCRETE, trim=CONCRETE)
    front_ = zone(-12.0, -13, 1, 12.3)
    hall = box(-56.0, -3.0, -12.4, 6.6)
    tower = box(-8.6, 14.0, -3.8, 19.8)
    wing = [q for q in shapely.get_parts(whole.difference(shapely.union_all([box(-68, -13, 1, 20), front_, hall]).buffer(.02))) if q.area > 8]
    tiles = lambda top, r, half: [(.45, top + .1), (half, r)]
    parts = [(hall, 13.4, None, dressed_front(m, dict(side, rows=[], pitch=6.0))), *((q, 8.0, tiles(8.0, 10.8, 4.6), dressed_front(m, brick)) for q in wing), (whole.intersection(tower), 14.6, [(.55, 14.7), (2.5, 16.4)], dressed_front(m, dict(brick, rows=[dict(y=1.4, high=1.8, wide=.9), dict(y=5.2, high=1.8, wide=.9), dict(y=11.2, high=1.6, wide=.9, top="arch")])))]
    low = whole.difference(shapely.union_all([front_, hall, tower, *wing]).buffer(.02))
    parts += [(low, 10.0, FLAT, dressed_front(m, side))]
    shell(m, parts)
    # The vault of the hall, with windows between its ribs.
    n, a, b = 9, -56.0, -12.4
    t = np.linspace(0, np.pi, n)
    ring = lambda u, r=1.0: np.column_stack([np.full(n, u), 1.8 + 4.8 * r * np.cos(t), 13.4 + 3.6 * r * np.sin(t)])
    normal = np.column_stack([np.zeros(n), np.cos(t) / 4.8, np.sin(t) / 3.6])
    normal /= np.linalg.norm(normal, axis=1)[:, None]
    for u0, u1, r, finish in [(a, b, 1.0, LEAD)] + [(u - .3, u + .3, 1.05, CONCRETE) for u in np.linspace(a + .3, b - .3, 8)]:
        p, q = ring(u0, r), ring(u1, r)
        m.quads(np.stack([p[:-1], p[1:], q[1:], q[:-1]], axis=1)[:, ::-1], np.stack([normal[:-1], normal[1:], normal[1:], normal[:-1]], axis=1)[:, ::-1], finish)
    for u, way in ((b, 1), (a, -1)):
        G, w = between((u, -3.0), (u, 6.6)) if way > 0 else between((u, 6.6), (u, -3.0))
        k = w / 2
        gable = Polygon([(-k, 9.5), (k, 9.5), *[(k * np.cos(q), 13.4 + 3.6 * np.sin(q)) for q in t]])
        pane = [Polygon([(-k * .8 + i * k * .4 + .12, 11.6), (-k * .8 + (i + 1) * k * .4 - .12, 11.6), (-k * .8 + (i + 1) * k * .4 - .12, 13.2 + 2.7 * np.sqrt(max(1 - (abs(-.8 + (i + 1) * .4 - .03)) ** 2, .05))), (-k * .8 + i * k * .4 + .12, 13.2 + 2.7 * np.sqrt(max(1 - (abs(-.8 + i * .4 + .03)) ** 2, .05)))]) for i in range(4)]
        m.relief(G, gable.difference(shapely.union_all(pane)), -.3, .02, CONCRETE)
        m.relief(G, shapely.union_all(pane), -.3, -.25, PANE, sides=False)
    # The front: its eaves swing up over the door and the great windows.
    F, l = between((0, -12.3), (0, 12.2))
    x = np.linspace(-l / 2 - .5, l / 2 + .5, 41)
    eave = 3.75 + 1.75 * np.exp(-((x + .4) / 2.6) ** 2) + 1.2 * np.exp(-((x - 8.4) / 2.2) ** 2) + .75 * np.exp(-((x + 8.6) / 2.4) ** 2)
    H = [hole(-8.6, .7, 3.0, 3.1, "arch", "fine", .5, frame=.42), hole(8.4, .05, 3.1, 3.7, "arch", "fine", .5, frame=.42), hole(-4.5, .9, 1.5, 2.2, "arch", "fine", .4, frame=.3), hole(4.2, .9, 1.5, 2.2, "arch", "fine", .4, frame=.3), hole(-1.45, 0, 1.5, 2.9, "arch", "door", .5, frame=.34), hole(1.05, 1.0, 1.7, 2.1, "arch", "fine", .5, frame=.34)]
    wall_ = Polygon([(-l / 2, 1.0), *zip(np.clip(x, -l / 2, l / 2), eave), (l / 2, 1.0)]).buffer(0)
    cut(m, F, [(wall_, BRICK), (box(-l / 2, -1.5, l / 2, 1.0), STONE, .08)], H, .6, BRICK)
    letters(m, F, "PISCINE", -.4, 4.15, .55, .0, .05, .16, CREAM)
    out, ridge = .75, 8.6
    e0, r0 = np.column_stack([F.at(np.column_stack([x, eave]), out)]), F.at(np.column_stack([x, np.full(41, ridge)]), -9.0)
    mids = [e0 + (r0 - e0) * k + UP * (.55 * np.sin(np.pi * k)) for k in (0, .33, .66, 1.0)]
    for p, q in zip(mids[:-1], mids[1:]):
        quad = np.stack([p[:-1], p[1:], q[1:], q[:-1]], axis=1)
        nn = np.cross(quad[:, 1] - quad[:, 0], quad[:, 3] - quad[:, 0])
        nn /= np.linalg.norm(nn, axis=1)[:, None]
        nn = np.where(nn[:, 2:] < 0, -nn, nn)
        m.quads(quad, nn, TILE)
        m.quads(quad[:, ::-1] - UP * .16, -nn, BROWN)
    m.quads(np.stack([e0[:-1] - UP * .16, e0[1:] - UP * .16, e0[1:], e0[:-1]], axis=1), np.tile(F.n, (40, 1)), BROWN)
    for q, s_ in ((-l / 2, -1), (l / 2, 1)):                                              # its ends, and its back
        i = 0 if s_ < 0 else -1
        f = Frame(F.at(arr((q, 0)), 0)[0], F.r * s_)
        w = lambda z, y: (-z * s_, y)
        m.relief(f, Polygon([w(0, -1.5), w(-9.0, -1.5), w(-9.0, ridge), w(0, eave[i])]).buffer(0), -.4, 0, BRICK)
    G, w = between((-9.0, 12.2), (-9.0, -12.3))
    m.relief(G, box(-w / 2, -1.5, w / 2, ridge + .1), -.4, 0, BRICK)
    LV.flat(m, zone(-12.4, -13, -9.0, 12.3), 7.6)
    for v in (-10.5, -5.0, 1.6, 6.2):
        FR.chimney(m, -8.0, v, (0, 1), 1.5, 7.0, 11.4, pots=False, finish=BRICK)
    return whole


def dressed_front(m, s):
    """The draw function for `shell` with a front of fronts.py."""
    def draw(a, b, over, top, n):
        FR.front(m, a, b, s if over is None or top - over > 5 else dict(finish=s.get("finish", STONE), trim=s.get("trim", STONE)), top, -1.5 if over is None else over, len(m.p))
    return draw


def molitor(m, plans, site):
    """Lucien Pollet, 1929: like a liner, a summer pool with two decks of blue cabins around it and a winter pool under a glass roof. In 1984 both were open. u along the building to the east."""
    outer = Polygon([(-60.3, 21.4), (-78.0, -26.5), (-73.6, -30.2), (-55.5, -30.2), (6.0, -18.2), (6.0, 17.6), (-.4, 18.4), (-52, 25.6)])
    pool = Polygon([(-3.3, 9.7), (-3.3, -12.9), (-69.1, -26.0), (-72.6, -21), (-58.3, 12), (-49.1, 17.1), (-21.3, 12.8)])
    hall = box(6.0, -9.8, 56.4, 10.2)
    wings = shapely.union_all([box(6.0, -18.2, 44.0, -9.82), box(6.0, 10.22, 48.0, 17.4)]).intersection(Polygon([(6, -18.2), (44, -10.4), (56, -8.2), (56, 8), (50, 11.4), (6, 17.6)]))
    skin = dict(storey=3.1, pitch=3.6, y=.9, high=1.25, holes=((0, 1.5),), deep=.2, wall=OCHRE, glass=GLASS, sash=PAINT, bars=1, shade=.2, ground=.0, head=.3, crown=(.35, .22, IRON), panel=(.3, OCHRE), panel_at=0)
    decks = dict(storey=3.1, pitch=1.25, y=.05, high=2.2, holes=((0, .8),), deep=.08, wall=PAINT, glass=BLUE, bars=0, shade=0, ground=.6, foot=("wall",), head=.5, slab=(.18, 1.2, PAINT), crown=(.4, 1.3, PAINT))
    ring = orient(outer.difference(pool), 1.0)
    inside = shapely.prepared.prep(pool.buffer(.5))
    shell(m, [(ring, 9.4, FLAT, dressed(m, lambda p, n, l: decks if inside.contains(Point(p + n * .6)) else skin)), (hall, 10.2, None, dressed(m, dict(skin, y=1.6, high=1.0))), *((q, 5.2, FLAT, dressed(m, skin)) for q in shapely.get_parts(wings) if q.area > 9)])
    for y in (3.7, 6.8):                                                              # railings of the two decks
        c = np.array(orient(pool.buffer(-1.15, join_style="mitre"), -1.0).exterior.coords)
        for a, b in zip(c[:-1], c[1:]):
            F, l = between(a, b)
            for G in (F, Frame(F.o, -F.n)):
                B = Board(m, G)
                x = np.arange(-l / 2, l / 2, .9)
                B.flat(-l / 2, l / 2, y + np.array([.45, .7, .95]), y + np.array([.5, .75, 1.0]), 0, PAINT)
                B.flat(x - .03, x + .03, y, y + 1.0, 0, PAINT)
    LV.flat(m, pool, .55, CREAM)
    water = Polygon([(-14, 5.6), (-14, -8.5), (-56, -15.5), (-56.5, 8.3)]).buffer(-.5).buffer(.5)
    plate(m, water, .5, .62, AZURE)
    # The winter hall: a flat gable, its middle of glass.
    for s in (-1, 1):
        p = lambda q, y0, y1, u0=6.0, u1=56.4: arr((u0, .2 + s * q[0], y0), (u1, .2 + s * q[0], y0), (u1, .2 + s * q[1], y1), (u0, .2 + s * q[1], y1))
        n = arr(0, 3.2, 10.4) * arr(1, s, 1)
        for q, y0, y1, finish in (((10.4, 5.0), 10.2, 11.9, LEAD), ((5.0, 0), 11.9, 13.4, PANE)):
            m.quads([p(q, y0, y1) if s < 0 else p(q, y0, y1)[::-1]], [n / np.linalg.norm(n)], finish)
    E, l = between((56.6, -10.6), (56.6, 10.4))
    # The front on the Rue Molitor: a gable, and a round porch on slender pillars.
    H = [hole(x, 6.2, w, 1.9, "flat", "win", .25) for x, w in ((-8.6, 1.3), (-6.2, 1.3), (6.2, 1.3), (8.6, 1.3))] + [hole(x, 1.2, 1.3, 1.8) for x in (-8.6, -6.4, 6.4, 8.6)] + [hole(x, .1, w, 2.9, "flat", "fine", .3) for x, w in ((-2.6, 1.5), (0, 2.0), (2.6, 1.5))]
    cut(m, E, [(Polygon([(-l / 2, -1.5), (l / 2, -1.5), (l / 2, 9.9), (4.2, 10.4), (0, 13.2), (-4.2, 10.4), (-l / 2, 9.9)]), OCHRE)], H, .5)
    letters(m, E, "MOLITOR", 0, 8.4, .95, .02, .1, .17, IRON)
    r = 4.6
    c = E.at(arr((0, 0)), 0.0)[0][:2]
    half = lambda r: Polygon([(c[0] + r * np.cos(t), c[1] + r * np.sin(t)) for t in np.linspace(-np.pi / 2, np.pi / 2, 13)])
    plate(m, half(r), 3.5, 3.8, CONCRETE)
    plate(m, half(r + .15).difference(half(r - .15)), 3.8, 4.9, OCHRE)
    for t in np.radians([-62, -38, -13, 13, 38, 62]):
        m.lathe((c[0] + (r - .4) * np.cos(t), c[1] + (r - .4) * np.sin(t), 0), [(.17, 0), (.17, 3.5)], 8, CONCRETE)
    plate(m, half(r), -.5, .16, STONE)
    # The front on the Place de la Porte Molitor: a round-cornered block with three tall windows over the door.
    W, w = facing(outer, (-60.3, 21.4), (-78.0, -26.5))
    base = W.moved(x=4.0)
    block_ = [base.at(arr((q, 0)), z)[0][:2] for q, z in ((-9, -.5), (-9, 1.2), (-7.6, 2.6), (7.6, 2.6), (9, 1.2), (9, -.5))]
    g = orient(Polygon(block_), 1.0)
    shell(m, [(g, 11.4, FLAT, dressed(m, lambda p, n, l: dict(skin, ground=3.6, foot=("wall",), crown=(.4, .3, IRON), panel=(1.0, OCHRE))))])
    f = base.moved(z=2.62)
    for q in (-1.9, 0, 1.9):
        m.relief(f, box(q - .62, 4.6, q + .62, 9.2), -.05, .03, GLASS, sides=False)
        m.relief(f, box(q - .8, 4.4, q + .8, 9.4).difference(box(q - .62, 4.6, q + .62, 9.2)), -.05, .14, IRON)
    m.relief(f, box(-2.6, 0, 2.6, 2.9), -.05, .03, GLASS, sides=False)
    Board(m, f).bar(-7.4, 7.4, 3.15, 3.5, 0, .9, IRON)
    letters(m, f, "MOLITOR", 0, 10.0, .9, .02, .1, .17, IRON)
    # The great half-round window with its engraved glass, over the way in on the long side.
    S, l = facing(outer, (-55.5, -30.2), (6.0, -18.2))
    gate = box(-7, -1.5, 7, 11.6)
    bow_ = FR.shape_of(6.8, 7.2, "arch", 0, 2.9)
    m.relief(S, gate.difference(bow_.union(box(-3.4, 0, 3.4, 2.9))), -.4, .5, OCHRE)
    m.relief(S, bow_, .02, .05, FROST, sides=False)
    m.relief(S, FR.shape_of(3.4, 4.2, "arch", 0, 2.9), .05, .08, GLASS, sides=False)
    m.relief(S, shapely.union_all([bow_.boundary.buffer(.1), FR.shape_of(3.4, 4.2, "arch", 0, 2.9).boundary.buffer(.07), *(LineString([(0, 6.0), (4.2 * np.cos(q), 6.0 + 4.2 * np.sin(q))]).buffer(.05) for q in np.radians([20, 45, 70, 110, 135, 160]))]).intersection(bow_).difference(FR.shape_of(3.2, 4.1, "arch", 0, 2.9)), .05, .12, IRON)
    m.relief(S, box(-3.4, 0, 3.4, 2.8), .02, .05, DARK, sides=False)
    Board(m, S).bar(-7.2, 7.2, 11.4, 11.8, 0, .7, IRON)
    return shapely.union_all([outer, hall, wings, g, half(r)])


# --- Mallet-Stevens -----------------------------------------------------------------------------------------------------------------------------------

def mallet(m, plans, site):
    """The street that bears his name, 1927: houses for a sculptor, a pianist and a banker's wife, white cubes stacked and shifted against each other. The street runs along u from the Rue du Docteur-Blanche."""
    P = {int(k[-6:]): g for k, g in plans.items()}
    s = dict(storey=3.05, pitch=2.5, y=.85, high=1.45, holes=((0, 1.9),), deep=.16, wall=PAINT, glass=GLASS, sash=IRON, bars=2, shade=.3, shades=CLAY, head=.35, crown=(.75, 0, None), panel=(.42, PAINT), panel_at=0, ground=.4, foot=("wall", STONE))
    lemon = dict(s, shades=MIMOSA, pitch=3.4, holes=((0, 2.8),), bars=3, panel=(.5, PAINT))
    parts = []

    def pile(g, *steps, look=s):
        """steps: (zone, height), the first that holds a place counts."""
        rest = g
        for zone, top in steps:
            q = rest.intersection(zone)
            rest = rest.difference(zone.buffer(.01, join_style="mitre"))
            parts.extend((h, top, FLAT, dressed(m, look)) for h in shapely.get_parts(q) if h.geom_type == "Polygon" and h.area > 3)
    all_ = box(-99, -99, 99, 99)
    pile(P[162235], (box(-22, -9, -13.2, -1.2), 6.1), (box(-13.2, -9, -9.2, -1.4), 9.4), (box(-9.2, -9, -4.7, -1.4), 12.7), (box(-4.7, -9, 5, -1.4), 20.5), (box(-22, -1.4, -17.4, 9), 12.4), (box(-17.4, -1.4, 5, 2.6), 22.9), (all_, 25.9))
    pile(P[162220], (box(-1.8, 7, 5, 30), 5.9), (box(-20, 7, 5, 13.0), 28.8), (all_, 31.8))
    pile(P[162219], (box(-1, -9, 5.4, -1.2), 13.9), (box(5.4, -9, 18, -2.6), 9.0), (box(-1, 0, 5, 3), 16.0), (all_, 13.9), look=lemon)
    pile(P[162234], (box(34, -9, 44, -2.0), 13.9), (box(48.5, -9, 60, -2.0), 11.2), (all_, 17.4))
    pile(P[162241], (box(-12, -30, -3, -10), 13.6), (box(-3, -19.2, 8, -10), 16.8), (box(-3, -30, 8, -19.2), 21.6), (all_, 14.4), look=lemon)
    pile(P[162223], (all_, 14.4))
    pile(P[162222], (box(40, -20, 60, -10), 9.8), (all_, 16.4))
    pile(P[162248], (all_, 15.2))
    shell(m, parts)
    N = lambda a, b: between((a, -5.35), (b, -5.35))[0].moved(z=.0)
    # The sculptors' studio: four windows two storeys high, and the stair tower that climbs out of its glass drum under three discs.
    F = facing(P[162234], (26.7, -5.35), (54.8, -5.65))[0]
    for k in range(4):
        q = box(-8.5 + k * 1.9, 3.2, -7.2 + k * 1.9, 7.4)
        m.relief(F, q.buffer(.14, join_style="mitre").difference(q), 0, .1, PAINT)
        m.relief(F, q, -.02, .04, GLASS, sides=False)
        FR.flat_quads(m, F, [(-8.5 + k * 1.9 + i * .43 - .02, 3.2, -8.5 + k * 1.9 + i * .43 + .02, 7.4) for i in (1, 2)] + [(-8.5 + k * 1.9, y - .02, -7.2 + k * 1.9, y + .02) for y in (4.0, 4.8, 5.6, 6.4)], .06, IRON)
    c = (25.0, -4.2)
    m.lathe((*c, 0), [(1.35, -1), (1.35, 3.0)], 16, PAINT)
    m.lathe((*c, 3.0), [(1.3, 0), (1.3, 14.0)], 16, FROST)
    for k in range(9):
        m.lathe((*c, 3.0 + k * 1.55), [(1.3, 0), (1.42, .02), (1.42, .22), (1.3, .24)], 16, PAINT)
    m.lathe((*c, 17.0), [(1.7, 0), (1.7, .3), (1.0, .32), (1.0, 1.6), (1.6, 1.62), (1.6, 1.9), (.8, 1.92), (.8, 3.0), (1.3, 3.02), (1.3, 3.3), (0, 3.35)], 16, PAINT, True)
    # The red chimney with its collars beside the way in.
    m.lathe((20.3, -4.4, 0), [(.45, 0), (.45, 7.0)], 12, CLAY)
    for y in (1.8, 3.0, 4.2, 5.4, 6.6):
        m.lathe((20.3, -4.4, y), [(.45, 0), (.85, .02), (.85, .16), (.45, .18)], 14, CONCRETE)
    # Doors under slabs, a canopy of glass, a corner window at the street's mouth.
    for u, v, way in ((-6.5, -4.75, -1), (12.0, -5.05, -1), (47.0, -5.6, -1), (0.5, -15.85, 1), (33.0, -15.45, 1)):
        G = Frame((u, v, 0), (0, way, 0))
        m.relief(G, box(-.75, 0, .75, 2.6), .0, .05, IRON)
        m.relief(G, box(-.55, .15, .55, 2.4), .05, .07, GLASS, sides=False)
        m.block(G, -1.5, 1.5, 2.85, 3.05, 0, 1.3, PAINT)
        m.block(G, -1.5, -1.3, 0, 2.85, 0, 1.2, PAINT)
    G = Frame((8.5, -15.2, 0), (0, 1, 0))
    m.quads([G.at(arr((-2.2, 3.1), (2.2, 3.1), (2.2, 3.9), (-2.2, 3.9)), arr(2.4, 2.4, .1, .1)), G.at(arr((-2.2, 3.06), (-2.2, 3.86), (2.2, 3.86), (2.2, 3.06)), arr(2.4, .1, .1, 2.4))], [arr(0, .33, .94), arr(0, -.33, -.94)], PANE)
    for q in (-2.2, -.75, .75, 2.2):
        pole(m, G.at(arr((q, 3.08)), 2.4)[0], G.at(arr((q, 3.88)), .05)[0], .05, IRON, 4)
    for q, y in ((-13.0, 3.0), (-13.0, 9.6)):
        C = Frame((q, -4.35, 0), (0, -1, 0))
        m.block(C, -2.0, 2.0, y, y + 2.0, -.3, .7, PAINT)
        Board(m, C).flat(-1.8, 1.8, y + .35, y + 1.7, .715, GLASS)
        Board(m, C).flat(np.array([-.65, .55]), np.array([-.55, .65]), y + .35, y + 1.7, .73, IRON)
    return shapely.union_all(list(plans.values())).union(Point(*c).buffer(1.4))


# --- Chareau ------------------------------------------------------------------------------------------------------------------------------------------

def verre(m, plans, site):
    """Maison de Verre, Chareau and Bijvoet 1932: two storeys of glass bricks in black steel, slipped in under an old flat whose tenant would not leave. In the court of 31 Rue Saint-Guillaume, u towards the street."""
    whole = whole_of(plans, .2)
    old = dict(pitch=2.6, rows=[dict(y=10.6, high=1.9, wide=1.1)], finish=PAINT, trim=PAINT, ledges=[(10.0, .25, .15), (13.4, .3, .3)])
    F, l = between((-23.9, -7.5), (-23.9, 2.6))
    body = orient(whole.intersection(box(-60, -12.9, -23.9, 6)).union(box(-26, -7.5, -23.9, 2.6)).buffer(.02).buffer(-.02), 1.0)
    rest = whole.difference(body.buffer(.02)).difference(box(-30, -7.45, 0, 2.55))                 # (the survey draws the glass front askew)
    wing = max(shapely.get_parts(rest), key=lambda q: q.area)
    wall = dressed_front(m, old)

    def low(a, b, over, top, n):
        if n[0] > .9 and abs(a[0] + 23.9) < .3:
            FR.front(m, a, b, dict(old, pitch=2.4, rows=[dict(y=10.7, high=1.9, wide=1.1)]), top, 9.7)
        else:
            wall(a, b, over, top, n)
    shell(m, [(body, 13.8, mansard(13.8, 1.6, 1.4, .8, 4.0), low), (wing, 9.6, FLAT, dressed_front(m, dict(old, rows=[dict(y=1.0, high=1.9, wide=1.1), dict(y=4.6, high=1.8, wide=1.1)], ledges=())))])
    B = Board(m, F)
    B.flat(-l / 2, l / 2, 3.1, 9.7, .12, FROST)
    B.flat(-l / 2, l / 2, -1.0, 3.1, -.0 + .05, GLASS)
    x = np.linspace(-l / 2, l / 2, 11)
    B.bar(x - .035, x + .035, 0, 9.75, .05, .19, IRON, caps=False)
    y = np.arange(3.1, 9.8, 1.1)
    B.bar(-l / 2, l / 2, y - .035, y + .035, .05, .19, IRON, ends=False)
    fine = np.arange(-l / 2, l / 2, .2)
    B.flat(fine - .008, fine + .008, 3.1, 9.7, .13, CONCRETE)
    fine = np.arange(3.1, 9.7, .2)
    B.flat(-l / 2, l / 2, fine - .008, fine + .008, .13, CONCRETE)
    for q in (-3.4, 3.0):                                                              # the ladders that carry floodlights
        for e in (-.25, .25):
            a = F.at(arr((q + e, 0)), 1.3)[0]
            pole(m, a, a + UP * 9.9, .035, IRON, 5)
        for h in np.arange(.4, 9.9, .4):
            pole(m, F.at(arr((q - .25, h)), 1.3)[0], F.at(arr((q + .25, h)), 1.3)[0], .02, IRON, 4)
        m.buds([F.at(arr((q, 8.6)), 1.5)[0]], .28, IRON)
    return whole


# --- Le Corbusier -------------------------------------------------------------------------------------------------------------------------------------

def laroche(m, plans, site):
    """Maisons La Roche and Jeanneret, 1925: at the end of a lane, a picture gallery that swells out on a single row of posts, and beside it two houses with windows in ribbons. u down the lane."""
    whole = whole_of(plans, .15)
    ribbon = dict(storey=2.9, pitch=2.5, y=1.0, high=1.05, holes=((0, 2.5),), deep=.1, wall=CREAM, glass=GLASS, sash=IRON, bars=2, shade=.1, head=.3, crown=(.55, 0, None), ground=.2, foot=("wall",))
    a = np.linspace(0, np.pi, 9)
    wing = orient(whole.intersection(box(-10.85, -5, 1, 4)), 1.0)
    look = lambda p, n, l: dict(ribbon, storey=5.5, y=4.0, high=.85, ground=3.0, head=.1, bars=1, panel=(1.0, CREAM) if abs(n[0]) > .8 else (0.0, CREAM), panel_at=0)
    raised(m, wing, 3.0, 8.6, look, CREAM)
    for u, v in ((-1.2, .1), (-4.8, .5), (-8.4, .2)):
        m.lathe((u, v, 0), [(.16, -.5), (.16, 3.0)], 10, CREAM)
    F, l = between((-10.8, -2.2), (-10.8, 2.4))
    Board(m, F).flat(-l / 2, l / 2, -1, 3.0, .02, GLASS)
    rest = whole.difference(wing.buffer(.02))
    house = rest.intersection(box(-30, 14.9, 9, 40))
    hall = rest.difference(house.buffer(.01))
    shell(m, [(hall, 8.9, FLAT, dressed(m, dict(ribbon, panel=(.35, CREAM), panel_at=0))), (house, 9.3, FLAT, dressed(m, ribbon))])
    G, l = between((-8.9, 7.6), (-8.9, 14.8))                                              # the hall's great window and its little balcony, the door below
    q = box(-2.6, 3.4, 2.0, 7.4)
    m.relief(G, q, .0, .05, GLASS, sides=False)
    FR.flat_quads(m, G, [(k - .03, 3.4, k + .03, 7.4) for k in np.linspace(-2.6, 2.0, 5)] + [(-2.6, k - .03, 2.0, k + .03) for k in (3.4, 5.4, 7.4)], .07, IRON)
    m.relief(G, box(-.9, 0, .2, 2.3), 0, .05, IRON)
    for v0, v1, y in ((16.0, 18.4, 9.3), (22.0, 26.0, 9.3)):
        shell(m, [(box(-15.5, v0, -11.5, v1), 11.9, FLAT, dressed(m, dict(ribbon, ground=9.3)))])
    return whole


def suisse(m, plans, site):
    """Pavillon Suisse, 1933: four storeys of rooms behind one sheet of glass, held up by six pairs of pillars, a blind stair tower, and a low hall whose wall of rough stone bends inwards. The glass looks to -v."""
    P = {int(k[-6:]): g for k, g in plans.items()}
    A = orient(Polygon([(-51.2, -19.0), (-10.4, -20.8), (-10.05, -8.7), (-50.7, -7.0)]), 1.0)
    glass = dict(storey=3.35, pitch=2.72, y=.05, high=3.0, holes=((0, 2.66),), deep=.1, wall=ALUMINIUM, glass=GLASS, sash=ALUMINIUM, bars=2, shade=.35, shades=BROWN, slab=(.3, .04, PAINT), head=.02, crown=None, ground=4.0)
    stone = dict(storey=3.35, pitch=2.72, y=1.15, high=1.25, holes=((0, 1.15),), deep=.18, wall=TRAVERTINE, glass=GLASS, bars=0, shade=.2, head=.02, crown=None, ground=4.0)
    blind = dict(stone, panel=(1.0, TRAVERTINE), panel_at=0)
    raised(m, A, 4.0, 17.5, lambda p, n, l: glass if n[1] < -.8 else stone if n[1] > .8 else blind)
    raised(m, A, 17.5, 20.9, lambda p, n, l: dict(storey=3.4, pitch=2.72, y=.8, high=1.6, holes=((0, 2.72),), deep=.4, wall=TRAVERTINE, glass=DARK, bars=0, shade=0, head=.02, crown=(.25, 0, None), ground=17.5, panel=(lambda x, y: ~np.isin(np.round((x + 19) / 2.72).astype(int), (4, 5, 9, 12, 13)) if n[1] < -.8 else np.full(x.shape, True), TRAVERTINE), panel_at=0))
    for k, u in enumerate(np.linspace(-47.6, -13.9, 6)):                              # the pillars: thick as dogs' bones in the middle, slabs at the ends
        for v in (-15.8, -12.2):
            g = shapely.affinity.translate(shapely.affinity.scale(Point(0, 0).buffer(1, 4), .42 if 0 < k < 5 else .3, 1.05), u, v)
            for a, b in zip(*(lambda c: (c[:-1], c[1:]))(np.array(orient(g, 1.0).exterior.coords))):
                F, l = between(a, b)
                Board(m, F).flat(-l / 2, l / 2, -1, 4.0, 0, CONCRETE)
    tower = orient(Polygon([(-21.4, -8.35), (-20.9, -5.4), (-19.4, -4.2), (-17.6, -4.1), (-16.5, -5.2), (-10.1, -5.2), (-10.05, -8.8)]), 1.0)
    shell(m, [(tower, 21.9, FLAT, dressed(m, lambda p, n, l: dict(stone, storey=3.0, pitch=1.4, y=.2, high=2.7, holes=((0, 1.2),), ground=.2, glass=PANE, bars=1, crown=(.3, 0, None)) if n[0] < -.5 else dict(blind, ground=0, crown=(.3, 0, None))))])
    low = shapely.union_all([P[912629], P[912631]]).buffer(.1).buffer(-.1) if 912631 in P else P[912629]
    yard = P[912631].buffer(-.4) if 912631 in P else Polygon()
    rough = dict(storey=9, pitch=99, wall=ROCK, crown=(.2, .1, CONCRETE))
    hall = dict(storey=4.0, pitch=2.0, y=.3, high=3.2, holes=((0, 1.9),), deep=.1, wall=CONCRETE, glass=GLASS, sash=IRON, bars=0, shade=0, head=.5, crown=(.35, .12, CONCRETE))
    shell(m, [(low.difference(yard), 4.6, FLAT, dressed(m, lambda p, n, l: rough if n[0] > .6 else hall))])
    if 912628 in P:
        shell(m, [(P[912628], 3.6, FLAT, dressed(m, dict(hall, storey=3.4, high=2.6, wall=CONCRETE)))])
    return shapely.union_all([A, tower, low, *([P[912628]] if 912628 in P else [])])


HUES = (BLUE, MIMOSA, SCARLET, VERDURE, PAINT)


def bresil(m, plans, site):
    """Maison du Brésil, Costa and Le Corbusier 1959: a slab of raw concrete on heavy legs, its loggias painted blue, yellow, red and green, low halls that push out below. The loggias look to +v."""
    P = {int(k[-6:]): g for k, g in plans.items()}
    g = orient(P[912614].simplify(.3), 1.0)
    LOW, TOP, n = 4.7, 20.6, 5
    h = (TOP - LOW - .4) / n
    small = dict(storey=h, pitch=2.9, y=1.0, high=1.1, holes=((0, 1.0),), deep=.35, wall=CONCRETE, glass=GLASS, sash=BROWN, bars=0, shade=.1, head=.4, crown=(.35, 0, None), ground=LOW, panel=(lambda x, y: (np.round(x / 2.9) + np.round(y / h)) % 3 == 0, CONCRETE), panel_at=0)
    glazed = dict(small, pitch=1.5, y=.35, high=2.5, holes=((0, 1.4),), deep=.5, panel=(0.0, CONCRETE), slab=(.2, .25, CONCRETE), pier=(.12, .25, CONCRETE))
    c = np.array(g.exterior.coords)
    for a, b in zip(c[:-1], c[1:]):
        l = float(np.hypot(*(b - a)))
        way = arr((b - a)[1], -(b - a)[0]) / l
        if way[1] > .75:
            F, l = between(a, b)
            B, k = Board(m, F), int(round(l / 2.95))
            p = l / k
            x, y = (q.ravel() for q in np.meshgrid(-l / 2 + (np.arange(k) + .5) * p, LOW + .05 + np.arange(n) * h))
            w, d = p - .3, 1.25
            B.flat(-l / 2, l / 2, LOW + np.arange(n + 1) * h - .16, LOW + np.arange(n + 1) * h + .16, 0, CONCRETE)
            e = -l / 2 + np.arange(k + 1) * p
            B.flat(np.clip(e - .15, -l / 2, None), np.clip(e + .15, None, l / 2), LOW, TOP, 0, CONCRETE)
            hue = (luck(F, x, y, 3) * len(HUES)).astype(int)
            for i, f in enumerate(HUES):
                q = hue == i
                B.side(x[q] - w / 2, y[q], y[q] + h, -d, 0, 1, f)
                B.side(x[q] + w / 2, y[q], y[q] + h, -d, 0, -1, f)
                B.level(y[q] + h - .16, x[q] - w / 2, x[q] + w / 2, -d, 0, -1, f)
            B.level(y + .12, x - w / 2, x + w / 2, -d, 0, 1, CONCRETE)
            B.flat(x - w / 2, x + w / 2, y, y + h, -d, GLASS)
            B.flat(x - w / 2, x - w / 2 + .5, y, y + h, -d + .02, BROWN)
            B.bar(x - w / 2, x + w / 2, y + .95, y + 1.1, -d + .02, -d + .08, BROWN, ends=False, caps=False)
            B.bar(x - w / 2, x + w / 2, y + .1, y + 1.05, -.22, -.08, CONCRETE, ends=False)                       # railings with square holes
            for i in range(5):
                B.flat(x - w / 2 + .2 + i * (w - .4) / 5, x - w / 2 + .2 + (i + .72) * (w - .4) / 5, y + .4, y + .8, -.07, DARK)
            m.strip(F, -l / 2, l / 2, [(0, TOP - .1), (0, TOP + .5), (-.3, TOP + .5), (-.3, TOP)], CONCRETE, ends=False)
        else:
            mid = (a + b) / 2
            grid(m, a, b, LOW, TOP, dict(small, panel=(.8, CONCRETE), panel_at=0) if abs(way[0]) > .75 else glazed if abs(mid[0] + 1) < 5 else small)
    LV.flat(m, g, TOP)
    under(m, g, LOW, CONCRETE)
    shell(m, [(shapely.affinity.scale(g, .3, .45), TOP + 2.2, FLAT, dressed(m, dict(PLANT, wall=CONCRETE)))])
    axis = [(-25.5, 6.4), (-17.5, 4.4), (-9.0, 2.0), (-.5, .2), (8.5, -1.6), (17.5, -3.6), (25.8, -5.4)]
    for u, v in axis:                                                                  # legs in pairs
        for e in (-2.7, 2.7):
            q = orient(shapely.affinity.translate(shapely.affinity.rotate(box(-.45, -1.2, .45, 1.2), -13), u + e * .22, v + e), 1.0)
            k = np.array(q.exterior.coords)
            for a, b in zip(k[:-1], k[1:]):
                F, l = between(a, b)
                Board(m, F).flat(-l / 2, l / 2, -1.5, LOW, 0, CONCRETE)
    hall = dict(storey=4.0, pitch=1.6, y=.5, high=2.7, holes=((0, 1.35),), deep=.4, wall=CONCRETE, glass=GLASS, sash=BROWN, bars=0, shade=0, head=.6, crown=(.5, .05, CONCRETE), panel=(.45, (CONCRETE, CONCRETE, MIMOSA, BLUE)), panel_at=-.05)
    shell(m, [(P[912612].difference(g.buffer(-3)), 4.5, FLAT, dressed(m, hall)), (P[912613].difference(g.buffer(-3)), 4.6, FLAT, dressed(m, hall))])
    return shapely.union_all(list(plans.values()))


def refuge(m, plans, site):
    """Cité de Refuge of the Salvation Army, 1933, with the sun breakers and the colours of 1952: a ship of 80 m, its decks stepped back at the top, a cube for a porch, a drum for the reception. u to the Rue Cantagrel."""
    P = {int(k[-6:]): g for k, g in plans.items()}
    g = orient(P[915603].simplify(.3), 1.0)
    out = arr(.785, .62)
    TOP = 21.4
    sun = dict(storey=3.02, pitch=1.55, y=1.0, high=1.85, holes=((0, 1.5),), deep=.05, wall=CONCRETE, glass=GLASS, sash=PAINT, bars=1, shade=.2, apron=(.95, (PAINT, PAINT, BLUE, CLAY, MIMOSA, CREAM)), slab=(.14, .75, CONCRETE), pier=(.12, .75, CONCRETE, 2), ground=3.4, foot=("glass", 1.2, 3.1, CONCRETE), head=.12, crown=(.9, .05, CONCRETE), below=5.0)
    plain = dict(sun, slab=(.1, .02, CONCRETE), pier=(.1, .02, CONCRETE), foot=("wall",), panel=(.3, PAINT), panel_at=0)
    look = lambda p, n, l: sun if n @ out > .9 else plain
    away = lambda d: shapely.affinity.translate(g, *(-out * d))
    decks = [(g.difference(away(3.2)), TOP + 3.2)]
    inner = g.intersection(away(3.2))
    zone = Polygon([(-24, 9), (-34, 0), (-50, 22), (-40, 32)])
    decks += [(inner.difference(shapely.union_all([away(5.2), zone])), TOP + 6.2), (inner.intersection(away(5.2)).difference(zone), TOP + 9.0), (inner.intersection(zone), TOP + 11.6)]
    shell(m, [(q, top, FLAT, dressed(m, look)) for h, top in decks for q in shapely.get_parts(h) if q.geom_type == "Polygon" and q.area > 5])
    # The way in: a terrace, a cube of enamel one walks through, a bridge to the drum, the drum of glass bricks, and the great hall.
    terrace = shapely.union_all([P[915604], P[915602]]).buffer(.05)
    low = dict(storey=3.4, pitch=2.6, y=.4, high=2.4, holes=((0, 2.4),), deep=.1, wall=PAINT, glass=FROST, sash=IRON, bars=3, shade=0, head=.4, crown=(.5, .06, PAINT), below=5.0)
    shell(m, [(terrace.difference(P[915603].buffer(.02)), 1.6, FLAT, dressed(m, dict(storey=9, pitch=99, wall=CONCRETE, crown=(.12, .1, CONCRETE), below=5.0)))])
    for a, b, f in (((-.6, 3.2), (-.6, 9.2), CLAY), ((-.6, 9.2), (-6.4, 9.2), PAINT), ((-6.4, 9.2), (-6.4, 3.2), BLUE), ((-6.4, 3.2), (-.6, 3.2), PAINT)):
        F, l = facing(box(-6.4, 3.2, -.6, 9.2), a, b)
        for G, z in ((F, 0), (Frame(F.o, -F.n), .25)):
            m.relief(G, box(-l / 2, 1.6, l / 2, 7.4).difference(box(-l / 2 + .7, 1.6, l / 2 - .7, 5.0 if f != PAINT else 4.3)), z - .02, z, f if G is F else PAINT, sides=False)
        if f == PAINT:
            m.relief(F, box(-l / 2 + .7, 4.6, l / 2 - .7, 6.9), .01, .03, FROST, sides=False)
    plate(m, box(-6.4, 3.2, -.6, 9.2), 7.3, 7.6, PAINT)
    plate(m, Polygon([(-6.4, 7.2), (-6.4, 9.2), (-11.0, 14.6), (-12.0, 13.2)]), 4.2, 4.5, CONCRETE)
    drum = P[915605]
    ring = Point(-15.3, 16.3).buffer(5.3, 6)
    hall = drum.difference(ring.buffer(.02))
    shell(m, [(orient(ring, 1.0), 6.6, FLAT, dressed(m, dict(low, pitch=1.2, holes=((0, 1.15),), storey=3.0, high=2.3, crown=(.5, .3, PAINT)))), *((q, 8.6, FLAT, dressed(m, dict(low, ground=1.0, foot=("wall",)))) for q in shapely.get_parts(hall) if q.area > 8)])
    if 915435 in P:
        shell(m, [(P[915435], 10.2, FLAT, dressed(m, dict(storey=3.1, pitch=2.4, y=.9, high=1.5, holes=((0, 1.7),), wall=CONCRETE, glass=GLASS, bars=1, crown=(.5, .05, CONCRETE), below=4.0)))])
    return shapely.union_all(list(plans.values()))


#       place, direction of u, height of its ground, ids of the houses it replaces
I = lambda *q: tuple("%016d" % k for k in q)
PLACES = {
    "beranger": (646777.7, 6861614.5, -54.6, 33.5, I(245162181)),
    "guimard": (646168.3, 6861326.6, -147.9, 37.05, I(245161263)),
    "mezzara": (646494.4, 6861422.2, -53.8, 32.4, I(245161679)),
    "lavirotte": (648705.7, 6862348.1, 168.3, 32.7, I(241925359)),
    "ceramic": (648473.6, 6864310.8, 153.7, 47.7, I(245164745)),
    "perret": (647604.5, 6862515.3, -25.2, 61.9, I(245168210)),
    "amiraux": (652422.1, 6866248.8, 71.7, 49.2, I(2202299959, 2202299958)),
    "cailles": (652453.6, 6858790.9, 101.7, 58.3, I(241910717, 241910718, 241910719, 241910721, 241910722)),
    "molitor": (645215.1, 6860832.0, 5.6, 36.9, I(322416616, 322416617, 322416618)),
    "mallet": (646147.7, 6861907.2, -29.3, 47.5, I(245162235, 245162219, 245162220, 245162241, 245162223, 245162222, 245162248, 245162234)),
    "verre": (650699.0, 6861753.7, 138.6, 36.6, I(241933579)),
    "laroche": (646103.9, 6861563.5, 36.4, 47.45, I(245161604, 245161622, 245161606)),
    "suisse": (651752.7, 6857711.9, -107.1, 64.5, I(241912629, 241912628, 241912630, 241912631)),
    "bresil": (651806.0, 6857726.0, -107.0, 63.6, I(241912612, 241912613, 241912614)),
    "refuge": (654230.6, 6858690.0, -108.3, 37.2, I(241915603, 241915604, 241915435, 241915605, 241915602, 241915438)),
}


def build(name, homes, survey, part=0):
    return HM.sited(PLACES[name], globals()[name], homes, survey, part)
