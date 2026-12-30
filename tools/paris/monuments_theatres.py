"""Theatres and music halls for bake.py: the two by Davioud on the Place du Châtelet, the Odéon, the winter circus, the Rex and the Folies Bergère.

Ground plans and heights are those of the register and the laser scan, the fronts come from fronts.py: storeys, bays and orders read from photos.
Local coordinates (m): u and v as said for each building, z up from the ground.
"""
import numpy as np
import shapely
from shapely.geometry import LineString, Point, Polygon, box

import churches_parish as CP
import fronts as FR
import louvre as LV
import monuments as MO
import palaces as PA
import pedestals as PD
import villette as VI
from churches import GOLD, SLATE, between, column, plane
from fronts import figure, front, gallery, slab, steep, walls
from monuments_west import shell
from notre_dame import DARK, GLASS, IRON, LEAD, STONE, UP, Frame, disc
from palaces import FLAT

USES = (CP, FR, MO, PD)
LANTERN = 41                   # the glass of a street lamp


# --- Place du Châtelet: two theatres by Davioud, 1862 -----------------------------------------------------------------------------------------

DAVIOUD = [(6.7, .6, .35), (16.2, .9, .8), (20.6, .5, .4)]
LONG = dict(pitch=4.2, rows=[dict(y=.2, high=5.4, wide=2.7, top="arch", fill="shop", deep=.5), dict(y=8.2, high=3.5, wide=1.5, crown="both"), dict(y=13.0, high=2.4, wide=1.5), dict(y=17.9, high=1.8, wide=1.4)],
    order=[(7.4, 16.2, .55, .14, "strip"), (17.1, 20.6, .5, .1, "strip")], ledges=DAVIOUD)
CORNER = dict(bays=1, rows=[dict(y=.2, high=5.6, wide=3.6, top="arch", fill="shop", deep=.5), dict(y=8.2, high=3.6, wide=1.9, crown="flat", rail=1), dict(y=12.6, high=2.7, wide=1.9, top="seg", rail=1, crown="key")],
    ledges=DAVIOUD, quoins=0)


def davioud(m, plans, face, back, half, hall, attic):
    """face, back: where the building ends along u, which points to the square. hall: the box with the round windows under the curved roof.
    attic: whether the loggia carries a storey of its own instead of a terrace."""
    top, arcade = 21.1, 12.4
    whole = box(back, -half, face, half)
    deep = 0 if attic else 2.6
    recess = box(face - deep - .01, -arcade, face + 1, arcade)
    big = box(hall[0], hall[1], hall[2], hall[3])
    at = face - deep
    terrace = box(at - 4.2, -arcade, at, arcade)
    body = whole.difference(shapely.union_all([big, recess, terrace]).buffer(.01, join_style="mitre"))
    F, l = between((at, -arcade), (at, arcade))
    def kind(p, n, l):
        if n[0] > .8 and abs(p[1]) < arcade + .1 and p[0] > at - .3:
            return None
        return CORNER if n[0] > .8 and p[0] > face - 1 else dict(rows=[], ledges=DAVIOUD) if l < 3.4 else LONG
    high = 26.8
    lamps = dict(pitch=4.2, rows=[dict(y=22.5, high=1.8, wide=1.8, top="eye", frame=.3)], ledges=[(24.9, .4, .3), (26.0, .8, .6)])
    shell(m, [(body, top, [(.6, 21.3), (4.0, 22.4)], walls(m, kind)), (terrace, top if attic else 16.9, [(.6, 21.3), (3, 22.0)] if attic else FLAT, walls(m, lambda p, n, l: None if p[0] > at - .3 else dict(rows=[]))),
        (big, high, None, walls(m, lambda p, n, l: lamps, bare=2.0))])
    # Two storeys of five arches.
    inside = dict(bays=5, rows=[dict(y=.1, high=5.9, wide=3.5, top="arch", fill="iron", sill=False, frame=0), dict(y=8.0, high=7.4, wide=3.6, top="arch", fill="iron", sill=False, frame=0)])
    gallery(m, (at, -arcade), (at, arcade), [(.1, 3.5, 6.1), (8.0, 3.7, 7.6)], 16.9, 1.6, n=5, thick=1.0, ledges=DAVIOUD[:2], inside=inside, ends=(False, False), rail=1.05)
    for i in range(6):
        x = -arcade + i * l / 5
        for y0, y1 in ((.2, 4.0), (8.0, 11.5)):
            m.block(F, max(x - .55, -arcade), min(x + .55, arcade), y1, y1 + .4, 0, .22)
        if 0 < i < 5:
            m.relief(F, disc(x, 15.0, .55, 4).difference(disc(x, 15.0, .35, 4)), 0, .12)
            m.buds(F.at([x, 15.0], .04), (.22, .15, .22))
            if not attic:
                m.block(F, x - .55, x + .55, 16.9, 18.4, -.75, .15)
                figure(m, F, x, 18.4, -.3, 3.0, "robe", luck=i)
    if attic:                                                                                 # a gallery of windows between square pillars
        front(m, (at, -arcade), (at, arcade), dict(bays=11, rows=[dict(y=17.5, high=2.6, wide=1.75, fill="iron", frame=0, sill=False)], order=[(17.1, 20.6, .4, .15, "strip")], ledges=[(20.6, .5, .4)]), top, 16.9)
    else:
        LV.balustrade(m, F, -arcade, arcade, 16.9, 1.2, .1, l / 5)
    for e in (-1, 1):                                                                         # a palm in a frame over each corner
        G, _ = between((face, e * (arcade + half) / 2 - 3), (face, e * (arcade + half) / 2 + 3))
        q = box(-2.7, 17.7, 2.7, 20.0)
        m.relief(G, q.difference(q.buffer(-.18, join_style="mitre")), 0, .1)
        for s in (-1, 1):
            m.relief(G, shapely.union_all([shapely.affinity.rotate(shapely.affinity.scale(Point(s * (.4 + .32 * k), 18.8 + d * .28).buffer(1, quad_segs=2), .3, .09), s * d * 35) for k in range(6) for d in (-1, 1)]), 0, .07)
    # A row of small ornaments along the edge of the roof.
    for a, b in (((face, -half), (face, -arcade)), ((face, arcade), (face, half)), ((face, half), (back, half)), ((back, -half), (face, -half))):
        G, l = between(a, b)
        n = max(int(l / 1.4), 1)
        x = -l / 2 + (np.arange(n) + .5) * l / n
        m.buds(G.at(np.column_stack([x, np.full(n, top + .25)]), np.full(n, .1)), (.28, .12, .42))
    # The curved roof of the hall with its group on top.
    steep(m, big, high, high + 4.7, (hall[3] - hall[1]) * .36, .5, LEAD, bulge=((0, 0), (.22, .34), (.5, .66), (.78, .9), (1, 1)))
    c = np.array([(hall[0] + hall[2]) / 2, (hall[1] + hall[3]) / 2, high + 4.6])
    m.lathe(c, [(2.6, 0), (2.6, .5), (1.9, .6), (1.9, 1.5), (2.2, 1.6), (.9, 2.2)], 12, LEAD)
    m.lathe(c + UP * 2.0, [(.5, 0), (.35, 1.0), (.5, 1.4), (.1, 1.9), (.05, 3.6)], 8, LEAD)
    m.buds(c + np.array([[.7, 0, 2.7], [-.7, 0, 2.7], [0, .7, 2.7], [0, -.7, 2.7]]), (.35, .35, .6), LEAD)
    return whole.difference(recess)


chatelet = lambda m, plans: davioud(m, plans, 45.6, -45.5, 20.9, (-24.5, -14.5, 32.5, 12.9), False)
theatre_ville = lambda m, plans: davioud(m, plans, 22.6, -22.3, 20.9, (-22.2, -13.9, 15.4, 13.9), True)


# --- The Odéon, 1782 and 1819 -----------------------------------------------------------------------------------------------------------------------

def sides_of(u0, u1, half):
    """The four walls of a box, each seen from its right side: towards +u, +v, -u, -v."""
    return ((u1, -half), (u1, half)), ((u1, half), (u0, half)), ((u0, half), (u0, -half)), ((u0, -half), (u1, -half))


def odeon(m, plans):
    """Peyre and De Wailly: a block of plain stone in level courses, eight Doric columns before it and an arcade around the other three sides. u points to the square."""
    u0, u1, w, top, floor, way = -35.9, 19.15, 17.7, 16.2, 6.0, 3.4
    rows = [dict(y=6.9, high=2.6, wide=1.35), dict(y=10.7, high=.95, wide=1.2, sill=False, frame=.1), dict(y=13.2, high=1.55, wide=1.55, top="eye", frame=.22)]
    wall_ = lambda n: dict(bays=n, rows=rows, rough=[(6.4, 12.0, .62), (12.7, 15.4, .62)], ledges=[(5.85, .45, .22), (12.05, .45, .4), (15.55, .65, .75)])
    faces = sides_of(u0, u1, w)
    inner = u0 + way
    stands = [box(inner, -w + way, u1, w - way)]
    for (a, b), n in zip(faces, (9, 14, 9, 14)):
        F, l = between(a, b)
        if n == 9 and a[0] == u1:                                                              # to the square: the arcade opens at both ends only
            front(m, a, b, dict(wall_(9), rows=[*rows[:2], dict(rows[2], only=[0, 8])]), top, low=floor)
            c = w - way
            front(m, (u1, -c), (u1, c), dict(bays=7, rows=[dict(y=1.0, high=3.7, wide=2.0, top="arch", fill="iron", sill=False, only=[1, 2, 3, 4, 5])], rough=[(.2, 5.7, .62)]), floor)
            for e in (-1, 1):
                q = ((u1, e * c), (u1, e * w))
                stands += gallery(m, *(q if e > 0 else q[::-1]), [(0, 2.15, 4.6)], floor, way, n=1, thick=.9, inside=False, ends=(False, False))[1]
            continue
        stands += gallery(m, a, b, [(0, 2.05, 4.7)], floor, way, n=n, thick=.9, inside=False, ends=(False, False))[1]
        front(m, a, b, wall_(n), top, low=floor)
        for i in range(n + 1):                                                                  # the courses go on between the arches
            x = -l / 2 + i * l / n
            for y in np.arange(.2, 5.4, .62):
                half = l / n / 2 - (1.08 if y < 3.4 else 1.08 * max(1 - ((y - 3.4) / 1.5) ** 2, .15) ** .5 + .1)
                m.block(F, max(x - half, -l / 2), min(x + half, l / 2), y + .03, y + .59, 0, .06)
    inside = dict(pitch=3.93, rows=[dict(y=1.6, high=2.7, wide=1.3, top="arch", fill="door", every=3, sill=False)])
    for a, b in ((faces[1][0], (inner, w)), ((inner, w - way), (inner, way - w)), ((inner, -w), faces[3][1])):
        k = 0 if a[0] == b[0] else -np.sign(a[1]) * way
        front(m, (a[0], a[1] + k), (b[0], b[1] + k), inside, floor - .8)
    slab(m, box(u0, -w, u1, w).difference(stands[0]), floor - .85, up=False)
    # The attic, the hall and the tower of the stage.
    LV.flat(m, box(u0, -w, u1, w), top)
    low = dict(pitch=4.6, rows=[dict(y=17.6, high=.75, wide=2.4, sill=False, frame=.1)], ledges=[(19.6, .6, .5)])
    high = dict(pitch=5.2, rows=[dict(y=17.7, high=.9, wide=2.6, sill=False, frame=.1)], ledges=[(22.1, .6, .5)])
    shell(m, [(box(-14.6, -13.2, 9.2, 13.4), 20.4, [(.4, 20.6), (12.6, 26.2)], walls(m, lambda p, n, l: low, low=top, bare=2)),
        (box(-34.2, -15.6, -14.6, 16.2), 22.9, [(.4, 23.1), (9.4, 29.6)], walls(m, lambda p, n, l: high, low=top, bare=2))])
    # The porch: eight columns without feet, round plates along the beam.
    F, _ = between((u1, -13.65), (u1, 13.65))
    platform = box(u1, -13.9, u1 + 4.6, 13.9)
    PD.steps(m, platform, 5, .17, .36)
    for x in np.linspace(-12.6, 12.6, 8):
        CP.pillar(m, F.at([x, .85], 3.4), .72, 8.75, order="doric", fluted=False)
    m.block(F, -13.65, 13.65, 9.6, 10.5, -.1, 4.25)
    m.block(F, -13.65, 13.65, 10.5, 11.5, -.1, 4.15)
    m.ledge(F, -13.8, 13.8, 11.5, .55, 4.15, .55)
    m.ledge(F, -13.7, 13.7, 10.45, .12, 4.15, .16)
    for e in (-1, 1):
        G = Frame(F.at([e * 13.65, 0], 2.1), F.r * e)
        m.ledge(G, -2.6, 2.6, 11.5, .55, 0, .55)
        m.relief(G, shapely.union_all([disc(x, 11.0, .34, 5) for x in (-1.2, 0, 1.2)]), 0, .08)
    m.relief(F, shapely.union_all([disc(x, 11.0, .34, 5) for x in np.linspace(-12.9, 12.9, 22)]), 4.15, 4.23)
    slab(m, box(u1, -13.65, u1 + 4.2, 13.65), 12.05, LEAD)
    slab(m, box(u1, -13.65, u1 + 4.2, 13.65), 9.6, up=False)
    FR.letters(m, F, "ODEON", 0, 14.0, .62, .02, .06, .13, 8, gap=.6)
    m.lathe((-24.4, .3, 29.5), [(.12, 0), (.05, .4), (.03, 4.2)], 5, FR.IRON)
    return shapely.union_all([*stands, platform.buffer(1.4, join_style="mitre").difference(box(-99, -99, u1, 99))]).buffer(.01)


# --- The winter circus, Hittorff 1852 ------------------------------------------------------------------------------------------------------------------

def cirque(m, plans):
    """Twenty sides in yellow and white with a frieze of riders, a roof like a tent and a lantern on top. u points to the entrance, between two horsemen."""
    n, r, top = 20, 21.25, 15.7
    at = lambda k, r_=r: np.array([r_ * np.cos((k - .5) * 2 * np.pi / n), r_ * np.sin((k - .5) * 2 * np.pi / n)])
    ring = Polygon([at(k) for k in range(n)])
    for k in range(n):
        a, b = at(k), at(k + 1)
        F, l = between(a, b)
        half = l / 2
        kind = dict(bays=2, rows=[dict(y=11.25, high=1.9, wide=1.75, fill="fine", frame=.14, bars=FR.CREAM)], ledges=[(4.7, .45, .35), (8.35, .3, .18), (10.75, .3, .22), (13.4, .3, .25)], finish=FR.CREAM)
        if k == 0:
            front(m, a, b, kind, top, gates=[(0, 3.4, 4.0, "door")])
        else:
            front(m, a, b, kind, top)
            for y in np.arange(.1, 4.5, .74):                                                   # the foot in courses of stone
                m.block(F, -half, half, y + .04, y + .70, 0, .12)
            for i in range(5):                                                                  # and small carved blocks above it
                for j in range(3):
                    m.relief(F, disc((i - 2) * 1.08, 5.75 + j * .95, .22, 2), 0, .06)
        PD.panel(m, F, half - .62, 8.72, 10.68, STONE, luck=k, frame=None, deep=.22, step=.13)
        m.block(F, -half, half, 14.05, 14.9, 0, .22)
        m.buds(F.at([[x, 14.5] for x in np.linspace(-half + .7, half - .7, 7)], .22), (.26, .1, .2))
        m.ledge(F, -half - .1, half + .1, 14.9, .8, 0, .85)
        out = np.array([*(a / r), 0])
        CP.pillar(m, np.array([*a, 4.95]) + out * .12, .38, 8.5, STONE, "corinthian", True)
        G = Frame((*a, 0), out)
        m.block(G, -.62, .62, -1.5, 4.95, -.4, .5)
        m.lathe(np.array([*a, 15.7]) + out * .3, [(.28, 0), (.3, .5), (.42, .55), (.1, .95), (0, 1.5)], 6)
    # The tent: folds from each corner to the lantern.
    for k in range(n):
        a, b, c, d = at(k, r + .7), at(k + 1, r + .7), at(k + 1, 4.4), at(k, 4.4)
        mid0, mid1 = (a + b) / 2, (c + d) / 2
        plane(m, [(*a, top + .12), (*mid0, top - .05), (*mid1, 22.6), (*d, 22.8)], VI.CANVAS)
        plane(m, [(*mid0, top - .05), (*b, top + .12), (*c, 22.8), (*mid1, 22.6)], VI.CANVAS)
    for k in range(n // 2):
        F, l = between(at(2 * k, 4.2), at(2 * k + 2, 4.2))
        front(m, at(2 * k, 4.2), at(2 * k + 2, 4.2), dict(bays=1, rows=[dict(y=23.3, high=1.2, wide=1.7, fill="iron", frame=.1, sill=False)], ledges=[(24.8, .35, .4)], finish=FR.CREAM), 25.1, 22.3)
    m.lathe((0, 0, 25.1), [(4.75, 0), (4.6, .1), (1.0, 1.9), (.9, 2.6), (1.1, 2.7), (.5, 3.0)], 20, VI.CANVAS)
    figure(m, Frame((0, 0, 0), (1, 0, 0)), 0, 28.0, 0, 2.6, "victory", 8)
    # The entrance: a plate of marble under a gilded eagle, and two riders on high blocks.
    F, l = between(at(0), at(1))
    m.relief(F, box(-2.7, 5.2, 2.7, 7.3), 0, .28, FR.IRON)
    m.relief(F, box(-2.45, 5.4, 2.45, 7.1), .28, .32, 15)
    FR.letters(m, F, "CIRQUE", 0, 6.35, .52, .32, .05, .15, 8)
    FR.letters(m, F, "D'HIVER", 0, 5.6, .52, .32, .05, .15, 8)
    m.buds(F.at([[0, 7.75], [0, 8.2]], .42), np.array([[.24, .2, .42], [.13, .15, .15]]), 8)
    for e in (-1, 1):
        for j in range(6):                                                                       # feathers
            t = j / 5
            x, y = e * (.22 + t * 1.5), 7.95 + .28 * np.sin(t * np.pi * .75)
            MO.limb(m, F.at(np.array([[x, y], [x + e * (.10 + t * .22), y - .52 + t * .12]]), np.full(2, .36)), [.13, .05], 8, 4)
        MO.limb(m, F.at(np.array([[e * .1, 7.85], [e * .8, 8.22], [e * 1.72, 8.02]]), np.full(3, .4)), [.13, .12, .07], 8, 5)
        m.lathe(F.at([e * 2.95, 5.0], .3), [(.14, 0), (.10, .3), (.14, .6), (.10, 1.0), (.14, 1.4), (.10, 1.8), (.16, 2.3), (.24, 2.5), (.05, 2.9)], 6, FR.IRON)
        c = F.at([e * 4.75, 0], 1.7)
        block = Polygon([c[:2] + F.r[:2] * x + F.n[:2] * y for x, y in ((-.95, -1.9), (.95, -1.9), (.95, 1.9), (-.95, 1.9))])
        PD.pedestal(m, block, -.6, 5.2)
        figure(m, F, e * 4.75, 5.2, 1.7, 3.6, "ride_robe" if e < 0 else "ride_sword", LV.BRONZE, turn=e * 14, whole=True)
    m.quads([F.at(np.array([[-3.2, 4.35], [3.2, 4.35], [3.2, 4.1], [-3.2, 4.1]]), np.array([0, 0, 2.6, 2.6])), F.at(np.array([[-3.2, 4.1], [3.2, 4.1], [3.2, 4.35], [-3.2, 4.35]]), np.array([2.6, 2.6, 0, 0]))], [UP, -UP], 15)
    m.block(F, -3.25, 3.25, 3.85, 4.2, 2.55, 2.7, FR.IRON)
    # The stables behind.
    rest = shapely.union_all(list(plans.values())).difference(ring.buffer(1.0, join_style="mitre")).buffer(-.6).buffer(.6, join_style="mitre")
    parts = [g for g in shapely.get_parts(rest) if g.area > 25]
    low = dict(pitch=4.2, rows=[dict(y=1.0, high=2.4, wide=1.6, top="seg"), dict(y=5.2, high=2.0, wide=1.3)], ledges=[(4.2, .25, .12), (8.6, .5, .4)])
    shell(m, [(shapely.union_all(parts), 9.2, [(.5, 9.4), (7.5, 13.0)], walls(m, lambda p, n, l: low))])
    blocks = [Polygon([F.at([e * 4.75 + x, 0], 1.7 + y)[:2] for x, y in ((-1.1, -2.1), (1.1, -2.1), (1.1, 2.1), (-1.1, 2.1))]) for e in (-1, 1)]
    return shapely.union_all([ring.buffer(.5, join_style="mitre"), *parts, *blocks]).buffer(.01)


# --- The great cinema, 1932 ----------------------------------------------------------------------------------------------------------------------------

def rex(m, plans):
    """Bluysen's corner on the boulevard: pale walls, a round bay of tall lit slots and a tower in steps with the name in lights. u points east, v north."""
    around, block = plans["0000000253249741"].buffer(0), plans["0000000253249740"].buffer(0)
    hall = shapely.intersection(block, Polygon([(-19.6, -6.4), (20, -14), (20, 6), (-17.1, 7.2)]))
    offices = block.difference(hall.buffer(.02))
    office = dict(pitch=2.9, rows=[dict(y=y, high=1.9, wide=2.2, fill="iron", frame=.06, deep=.2) for y in np.arange(5.2, 29, 3.25)] + [dict(y=.2, high=3.4, wide=2.3, fill="shop", sill=False)], ledges=[(4.4, .35, .3), (31.2, .5, .3)], finish=FR.CREAM, trim=FR.CREAM)
    plain = dict(rows=[], ledges=[(22.0, .6, .35)], finish=FR.CREAM, trim=FR.CREAM)
    c, r = np.array([13.0, 7.7]), 5.0
    round_ = Point(c).buffer(r, quad_segs=8)
    north, east = ((15.5, 10.9), (-15.8, 18.8)), ((16.4, -24.5), (17.8, 7.6))
    def kind(p, n, l):
        return dict(rows=[dict(y=8.0, high=2.2, wide=1.5, fill="iron", every=3)], pitch=4.4, ledges=[(22.0, .6, .35)], finish=FR.CREAM, trim=FR.CREAM) if n[0] > .8 or n[1] > .8 else plain
    shell(m, [(around.difference(round_), 22.6, FLAT, walls(m, kind)), (hall, 28.8, FLAT, walls(m, lambda p, n, l: dict(rows=[], finish=FR.CREAM, trim=FR.CREAM), bare=2)), (offices, 32.0, FLAT, walls(m, lambda p, n, l: office))])
    # Bands along the upper wall, which end beside the round bay, and the lights over the pavement.
    glass = lambda F, x0, x1, y0, y1, z0, z1: (m.block(F, x0, x1, y0, y1, z0, z1, FR.GLOW), m.block(F, x0 - .05, x1 + .05, y1, y1 + .18, z0, z1 + .1, 16), m.block(F, x0 - .05, x1 + .05, y0 - .2, y0, z0, z1 + .1, 16))
    stands = [round_]
    for (a, b), side in ((north, 1), (east, -1)):
        F, l = between(a, b)
        near = l / 2 if side < 0 else -l / 2                                                     # the end at the corner
        for k in range(3):
            y = 17.4 + k * 1.15
            x0, x1 = sorted((near, near + side * (11.5 - k * 2.4)))
            m.block(F, x0, x1, y, y + .55, 0, .5, FR.CREAM)
        glass(F, -l / 2 if side > 0 else l / 2 - 20.0, l / 2 if side > 0 else l / 2, 4.6, 5.5, 0, 1.7)
        G = F.moved(z=1.72)
        for i in range(int((l if side > 0 else 20) / 2.6)):
            x = (-l / 2 if side > 0 else l / 2 - 20.0) + 1.5 + i * 2.6
            m.block(F, x - .95, x + .95, .3, 3.4, 0, .1, 15)                                       # doors and show cases
            m.relief(F, box(x - 1.02, .25, x + 1.02, 3.5).difference(box(x - .95, .3, x + .95, 3.4)), 0, .16, 16)
    # The round bay: ribs with lit slots between them.
    def ring_(r_, y0, y1, ribs, wide, out, glow=True, cap=True, a0=0.0, a1=360.0, foot=None):
        m.lathe((*c, 0), [(r_, y0), (r_, y1)], 32, FR.CREAM)
        for a in np.arange(a0, a1 - .1, 360.0 / ribs):
            d = np.array([np.cos(np.radians(a)), np.sin(np.radians(a)), 0])
            R = Frame(np.array([*c, 0]) + d * r_, d)
            m.block(R, -wide / 2, wide / 2, y0, y1 + .25, -.1, out, FR.CREAM)
            if glow:
                d = np.array([np.cos(np.radians(a + 180.0 / ribs)), np.sin(np.radians(a + 180.0 / ribs)), 0])
                w = 2 * np.pi * r_ / ribs - wide
                m.block(Frame(np.array([*c, 0]) + d * r_, d), -w * .36, w * .36, y0 + (foot or .5), y1 - .5, -.1, .10, FR.GLOW)
        if cap:
            m.lathe((*c, y1), [(r_ + out * .6, 0), (r_ + out * .6, .3), (0, .32)], 32, FR.CREAM)
    ring_(r, -1.5, 23.4, 26, .55, .55, foot=8.0)
    m.lathe((*c, 0), [(r + 1.9, 4.4), (r + 1.9, 4.6)], 32, 16)
    m.lathe((*c, 0), [(r + 1.8, 4.6), (r + 1.8, 5.5)], 32, FR.GLOW)
    m.lathe((*c, 0), [(r + 1.9, 5.5), (r + 1.9, 5.7), (r, 5.75)], 32, 16)
    m.lathe((*c, 0), [(r, 4.42), (r + 1.9, 4.4)], 32, 16)
    ring_(3.9, 23.4, 26.6, 18, .45, .4)
    ring_(3.0, 26.6, 29.4, 14, .42, .35)
    ring_(2.1, 29.4, 31.4, 10, .4, .3)
    for a in (45, 165, 285):                                                                      # the name on three sides
        d = np.array([np.cos(np.radians(a)), np.sin(np.radians(a)), 0])
        FR.letters(m, Frame(np.array([*c, 0]) + d * 1.0, d), "REX", 0, 31.9, 2.0, -.15, .3, .2, FR.NEON, gap=.3, back=True)
    # The sign down the wall on the boulevard.
    F, l = between(*north)
    B = F.cut(l / 2 - 1.2)
    for e in (0, 1):
        P = Frame(F.at([l / 2 - 1.4, 0], 1.1), F.r * (1 if e else -1))
        m.relief(P, box(-.95, 7.2, .95, 15.8), 0, .18, FR.IRON)
        FR.letters(m, P, "REX", 0, 13.2, 1.7, .18, .1, .16, FR.NEON, down=True)
    return shapely.union_all([around, block, round_]).buffer(.01)


# --- The Folies Bergère: the front by Morice and the relief by Pico, 1929 ----------------------------------------------------------------------------------

GILT = 13


def folies(m, plans):
    """A pale wall in steps around the great relief of a dancer. u points to Rue Richer, v to the east."""
    hall = shapely.union_all(list(plans.values()))
    top, u, w0, w1 = 16.4, -.35, -11.75, 12.1
    shell(m, [(hall.intersection(box(-200, -50, -3.2, 50)), 13.4, [(.4, 13.6), (9, 15.0)], walls(m, lambda p, n, l: dict(rows=[], ledges=[(12.8, .5, .3)])))])
    F, l = between((u, w0), (u, w1))
    m.relief(F, box(-l / 2, 4.2, l / 2, top), -2.9, 0, FR.CREAM, back=True)
    m.ledge(F, -l / 2 - .1, l / 2 + .1, top - .35, .5, 0, .35, 25)
    # Steps of stripes in towards the relief.
    x = 1.0                                                                                           # it stands a little to the right
    for k, (half, y1, tone) in enumerate(((7.1, 14.3, FR.CREAM), (6.2, 13.8, 25), (5.5, 13.8, FR.CREAM), (4.7, 13.8, 25), (4.1, 13.6, FR.CREAM), (3.75, 13.3, 25))):
        q = box(x - half, 4.6, x + half, y1).difference(box(x - half + .32, 4.5, x + half - .32, y1 - .32))
        m.relief(F, q, 0, .52 - k * .08, tone)
    m.relief(F, box(x - 3.35, 6.55, x + 3.35, 13.0), 0, .06, GILT)
    dancer(m, F.moved(z=.06), x, 6.55, 6.7, 6.45, GILT)
    # Two narrow niches with masks.
    for e in (-1, 1):
        c = x + e * 9.1
        for k, (half, tone) in enumerate(((1.35, FR.CREAM), (1.08, 25), (.85, FR.CREAM))):
            q = lambda h: FR.round_top(2 * h, 5.6 - (1.35 - h), c, 4.6, 8)
            m.relief(F, q(half).difference(q(half - .24)), 0, .36 - k * .1, tone)
        m.relief(F, FR.round_top(1.2, 4.9, c, 4.6, 8), 0, .03, GILT)
        m.buds(F.at([[c, 8.1], [c, 8.55], [c - .28, 8.4], [c + .28, 8.4]], .12), np.array([[.24, .16, .36], [.42, .16, .18], [.12, .12, .4], [.12, .12, .4]]), GILT)
        m.relief(F, shapely.union_all([disc(c, 8.2, .52, 6).difference(disc(c, 8.2, .44, 6)), disc(c, 8.2, .36, 6).difference(disc(c, 8.2, .3, 6))]), .03, .12, GILT)
    FR.letters(m, F, "FOLIES", x - 3.4, 14.65, .85, .02, .16, .12, GILT, gap=.7, wide=.95)
    FR.letters(m, F, "BERGERE", x + 3.7, 14.65, .85, .02, .16, .12, GILT, gap=.7, wide=.95)
    FR.letters(m, F.moved(z=-1.0), "FOLIES BERGERE", 4.6, top + .5, 1.35, 0, .12, .10, FR.NEON, gap=.4, back=True)
    # The canopy with its sign, and the doors below.
    m.block(F, -l / 2, l / 2, 4.15, 4.75, -.2, 2.3, 16)
    m.block(F, -l / 2 + .1, l / 2 - .1, 4.05, 4.15, -.2, 2.2, FR.GLOW)
    m.block(F, x - 4.4, x + 4.4, 4.75, 5.7, 1.3, 1.75, 25)
    FR.letters(m, F, "FOLIES BERGERE", x, 5.0, .55, 1.75, .06, .16, FR.NEON, gap=.5)
    m.block(F, x - 3.0, x + 3.0, 5.7, 6.35, .5, 1.2, 25)
    m.relief(F, box(-l / 2, -1.5, l / 2, 4.2), -.9, -.85, 15, sides=False)
    for k in range(11):
        c = -6.4 + k * 1.52
        m.relief(F, box(c - .68, -.4, c + .68, 3.0).difference(shapely.union_all([box(c + e * .33 - .22, 1.0, c + e * .33 + .22, 2.7) for e in (-1, 1)])), -.85, -.72, 18)
        m.block(F, c - .82, c - .70, -1, 4.2, -.85, -.55, 16)
    for a, b in ((-l / 2, -7.2), (8.9, l / 2)):
        m.relief(F, box(a, -1.5, b, 4.2), -.85, 0, 18)
        m.relief(F, box((a + b) / 2 - .7, .8, (a + b) / 2 + .7, 3.0), 0, .05, FR.CREAM)
    return hall.buffer(.01)


def dancer(m, F, x, y, wide, high, finish):
    """Pico's dancer: she leans far back in the middle of veils that turn into fans and waves."""
    s = wide / 6.7
    P = lambda *q: [(x + a * s, y + b * high / 6.45) for a, b in q]
    lines = []
    fan = lambda cx, cy, r0, r1, a0, a1, n: [LineString([(x + (cx + r * np.cos(np.radians(a))) * s, y + (cy + r * np.sin(np.radians(a))) * s) for r in (r0, r1)]) for a in np.linspace(a0, a1, n)]
    arcs = lambda cx, cy, rs, a0, a1: [LineString([(x + (cx + r * np.cos(t)) * s, y + (cy + r * np.sin(t)) * s) for t in np.radians(np.linspace(a0, a1, 14))]) for r in rs]
    field = box(x - wide / 2, y, x + wide / 2, y + high)
    for cx, cy, rs, a0, a1 in ((-3.3, .1, np.arange(.5, 2.6, .34), 0, 90), (3.3, .1, np.arange(.5, 3.0, .34), 90, 180), (-.2, -.5, np.arange(.6, 1.7, .3), 20, 160), (-2.2, 5.0, np.arange(.5, 2.0, .3), 100, 300), (1.4, 5.6, np.arange(.6, 2.6, .36), -60, 60)):
        lines += arcs(cx, cy, rs, a0, a1)
    lines += fan(-2.6, 2.6, .3, 1.7, 120, 250, 8) + fan(2.5, 3.4, .3, 1.6, -80, 50, 8)
    m.relief(F, shapely.union_all([g.buffer(.055, quad_segs=1) for g in lines]).intersection(field), 0, .12, finish)

    def limb(pts, radii):
        """Rounded at the joints."""
        q, r, t = np.array(P(*pts)), np.array(radii, float), np.linspace(0, len(pts) - 1, (len(pts) - 1) * 4 + 1)
        c = np.vstack([2 * q[0] - q[1], q, 2 * q[-1] - q[-2]])
        i = np.minimum(t.astype(int), len(pts) - 2)
        k = (t - i)[:, None]
        a, b, d, e = c[i], c[i + 1], c[i + 2], c[i + 3]
        at = .5 * (2 * b + (d - a) * k + (2 * a - 5 * b + 4 * d - e) * k ** 2 + (3 * b - a - 3 * d + e) * k ** 3)
        MO.limb(m, F.at(at, np.full(len(t), .22)), np.interp(t, np.arange(len(r)), r), finish, 7)

    limb([(-.55, 4.5), (-.15, 3.95), (.35, 3.5), (.75, 3.0)], [.30, .38, .32, .40])                       # the body, bent back
    limb([(.75, 3.0), (.1, 2.2), (-.75, 1.55), (-.55, .65), (-.75, .2)], [.38, .33, .21, .15, .08])
    limb([(.85, 2.9), (1.05, 1.9), (.55, 1.0), (.95, .35)], [.36, .30, .19, .08])
    limb([(-.75, 4.6), (-1.55, 4.3), (-2.0, 3.5), (-2.6, 3.2)], [.16, .13, .10, .06])
    limb([(-.4, 4.75), (.3, 5.35), (1.2, 5.2), (1.9, 5.6)], [.16, .13, .10, .06])
    limb([(-.7, 4.65), (-1.0, 5.0)], [.12, .11])
    ball = lambda a, b, size, z=.26: PD.ellipsoid(m, F.at([x + a * s, y + b * high / 6.45], z), size, finish, 8)
    ball(-1.22, 5.27, (.27, .27, .36), .32)
    ball(-1.42, 5.42, (.30, .24, .26), .22)
    ball(-.5, 4.55, (.36, .30, .28))
    ball(.75, 3.0, (.44, .36, .40))


# --- Opéra-Comique, 1898, by Bernier ------------------------------------------------------------------------------------------------------------

FAVART = [(6.9, .6, .4), (17.4, .5, .3), (18.9, .6, .75), (23.6, .5, .45)]
SIDE = dict(pitch=3.65, rows=[dict(y=.6, high=4.1, wide=1.7, top="arch"), dict(y=7.9, high=2.9, wide=1.4, crown="flat", rail=1), dict(y=11.9, high=2.4, wide=1.4, rail=1), dict(y=15.2, high=1.7, wide=1.3), dict(y=20.4, high=1.9, wide=1.2)],
    ledges=FAVART, rough=[(.2, 6.7, .62)], dormers=dict(kind="stone", y=.3, wide=1.2, high=1.8, inner=True))


def favart(m, plans):
    """Three arches, three tall windows between pairs of columns and an attic that six women carry, under a round slate roof. u points to Place Boieldieu."""
    top, u0 = 24.1, 20.5
    whole = shapely.union_all(list(plans.values())).simplify(.5)
    head = whole.intersection(box(u0, -20, 40, 20))
    middle = box(33.0, -9.95, 34.95, 10.45)
    head = head.difference(box(33.1, -20, 40, 20)).union(middle).buffer(.02, join_style="mitre")
    rest = whole.difference(box(u0, -20, 40, 20))
    inner = u0 + .4
    wing = dict(bays=1, rows=[dict(y=.6, high=3.4, wide=1.3)], ledges=FAVART, rough=[(.2, 6.7, .62)])
    side = dict(bays=2, rows=[dict(y=.6, high=4.3, wide=1.7, top="arch"), dict(y=8.4, high=3.4, wide=1.5, crown="gable", rail=1), dict(y=13.4, high=2.4, wide=1.4), dict(y=20.4, high=2.0, wide=1.4)], ledges=FAVART, rough=[(.2, 6.7, .62)],
        order=[(7.5, 17.4, .8, .16, "flat")])
    def kind(p, n, l):
        if n[0] < -.8 and p[0] < -18:                     # the house behind
            return dict(rows=[])
        if n[0] > .8 and p[0] > 34:
            return None
        if l < 2.6:
            return dict(rows=[], ledges=FAVART, rough=[(.2, 6.7, .62)])
        if n[0] > .8:
            return wing
        if abs(n[1]) > .8 and p[0] > u0:                  # the sides of the front block
            return side
        return SIDE
    shell(m, [(rest, top, [(.5, top + .3), (1.7, 26.0), (7.0, 29.9), (14.5, 32.6)], walls(m, kind)), (head, top, None, walls(m, kind))])
    # The front between the wings.
    a, b, z = np.array((34.95, -9.95)), np.array((34.95, 10.45)), 0
    s = dict(bays=3, rows=[dict(y=.1, high=4.7, wide=3.2, fill="door", deep=.9, crown="mask"), dict(y=8.0, high=8.1, wide=3.3, top="arch", fill="iron", deep=.8, crown="mask", sill=False), dict(y=20.3, high=2.4, wide=1.35, sill=False, twin=True)], ledges=[FAVART[0], *FAVART[2:]], rough=[(.2, 6.7, .62)])
    F, l, xs = front(m, a, b, s, top)
    for x in xs:                                          # gilded frames around the windows of the foyer
        q = FR.shape_of(3.3, 8.1, "arch", x, 8.0)
        m.relief(F, q.difference(q.buffer(-.3)), -.78, -.6, GOLD)
        m.relief(F, box(x - 1.65, 12.9, x + 1.65, 13.6).union(box(x - .95, 8, x - .7, 13)).union(box(x + .7, 8, x + .95, 13)), -.78, -.6, GOLD)
        m.buds(F.at([[x, 14.3], [x, 14.9]], -.5), (.22, .2, .5), GOLD)
        m.buds(F.at([[x - 1.2, 5.6], [x, 5.7], [x + 1.2, 5.6]], .25), (.3, .3, .5), STONE)
    LV.balustrade(m, F, -l / 2, l / 2, 7.5, 1.0, .55, l / 3)
    m.block(F, -l / 2, l / 2, 6.9, 7.5, 0, .95)
    step = l / 3
    edge = [-l / 2 + .75, -l / 2 + step, l / 2 - step, l / 2 - .75]
    for i, x in enumerate(edge):
        two = (x,) if 0 < i < 3 else (x - .3, x + .9) if i == 0 else (x - .9, x + .3)
        for q in two:
            m.block(F, q - .5, q + .5, 7.5, 8.6, 0, 1.0)
            column(m, F.at([q, 8.6], .5), .42, 8.7)
        c, w = sum(two) / len(two), .65 * len(two) + .1
        m.block(F, c - w, c + w, 17.3, 18.95, 0, 1.0)
        m.ledge(F, c - w - .05, c + w + .05, 18.9, .55, 0, 1.35)
    for x in (edge[0] - .3, edge[0] + .95, edge[1], edge[2], edge[3] - .95, edge[3] + .3):        # six women under the cornice
        m.block(F, x - .42, x + .42, 19.4, 19.75, 0, .75)
        figure(m, F, x, 19.75, .36, 3.5, "caryatid", luck=int(x * 3))
        m.block(F, x - .42, x + .42, 23.15, 23.65, 0, .7)
    for v in (-12.45, 13.0):                              # Music and Poetry stand on either side
        G = Frame((33.1, v, 0), (1, 0, 0))
        FR.niche(m, G, 0, 9.6, 1.9, 4.2, .02, canopy=False, body=False)
        figure(m, G, 0, 9.65, .1, 3.2, "nymph_urn" if v < 0 else "queen", luck=1)
        FR.crown(m, G, "round", 0, 14.4, 2.2)
        m.ledge(G, -1.4, 1.4, 8.9, .5, 0, .5)
    FR.letters(m, F, "OPERA COMIQUE", 0, 17.95, .36, .02, .06, finish=GOLD)
    for x in np.linspace(-l / 2 + .8, l / 2 - .8, 8):     # lamps on the steps
        m.lathe(F.at([x, 0], 3.2), [(.16, 0), (.16, .3), (.06, .5), (.05, 2.6), (.16, 2.8)], 6, IRON)
        m.lathe(F.at([x, 2.8], 3.2), [(.14, 0), (.24, .3), (.05, .62)], 6, LANTERN)
    # The roof swells up like a dome cut off flat.
    g = box(u0, -15.0, 33.1, 15.5)
    bulge = ((0, 0), (.1, .30), (.28, .60), (.52, .82), (.8, .96), (1, 1))
    last = steep(m, g, top + .5, 35.2, 5.4, crown=.8, bulge=bulge)
    m.quads([np.array([[u0, 15.2, 24], [u0, -14.7, 24], [u0, -10, 35], [u0, 10.5, 35]])], [(-1, 0, 0)], SLATE)
    for x, w in ((-step, 1.5), (0, 1.9), (step, 1.5)):    # round windows in stone frames
        y = top + 1.0
        m.relief(F, Polygon([(x - w * .85, y - .6), (x + w * .85, y - .6), (x + w * .8, y + w * 1.5), (x + w * .45, y + w * 1.95), (x - w * .45, y + w * 1.95), (x - w * .8, y + w * 1.5)]), -4.4, -1.35, STONE)
        hole = FR.shape_of(w, w * 1.3, "eye", x, y + .2)
        m.relief(F, hole, -1.35, -1.33, GLASS, sides=False)
        m.relief(F, hole.buffer(.2).difference(hole), -1.35, -1.13, STONE)
        FR.crown(m, F, "round", x, y + w * 1.75, w * 1.1, -1.35)
        m.buds(F.at([[x, y + w * 2.35], [x - w * .8, y + .3], [x + w * .8, y + .3]], -1.2), (.3, .3, .45), STONE)
    for x in (-l / 2 + .6, l / 2 - .6):
        FR.trophy(m, F, x, top + .6, -1.0, 2.6)
    c = box(27.2, -2.2, 29.8, 2.7)                        # the lantern of the first design
    for a_, b_ in sides_of(27.2, 29.8, 2.2):
        a_, b_ = np.array(a_) + (0, .25), np.array(b_) + (0, .25)
        G, w = between(a_, b_)
        m.relief(G, box(-w / 2, 35.0, w / 2, 37.0), -.2, 0, LEAD)
        FR.flat_quads(m, G, [(x - .16, 35.5, x + .16, 36.7) for x in np.arange(-w / 2 + .4, w / 2 - .3, .55)], .02, DARK)
        m.ledge(G, -w / 2, w / 2, 36.9, .25, 0, .25, LEAD)
    steep(m, c, 37.1, 38.4, 1.0, crown=0, finish=LEAD)
    m.lathe((28.5, .25, 38.3), [(.2, 0), (.3, .4), (.1, .9), (.05, 2.4), (.01, 2.5)], 6, LEAD)
    return whole.difference(box(33.1, -20, 40, 20)).union(middle)


# --- Comédie-Française, 1790 by Victor Louis, finished in 1864 -------------------------------------------------------------------------------------

LOUIS = [(5.75, .5, .4), (13.3, .35, .3), (14.1, .5, .6), (17.6, .55, .75)]
RICHELIEU = dict(pitch=3.35, rows=[dict(y=.1, high=5.0, wide=2.1, top="arch", fill="shop", deep=.5), dict(y=6.35, high=3.2, wide=1.45, crown="wreath"), dict(y=10.7, high=2.2, wide=1.4, crown="wreath"), dict(y=15.0, high=2.1, wide=1.3)],
    order=[(6.25, 13.3, .62, .15, "flat"), (14.6, 17.6, .5, .1, "strip")], ledges=LOUIS, dormers=dict(kind="stone", y=.35, wide=1.05, high=1.7, inner=True))


def comedie(m, plans):
    """An arcade on Doric columns around two sides, two floors behind Corinthian pilasters, and the great hall's roof over all. u points to Place Colette, v to the Palais-Royal."""
    top, arcade = 18.1, 4.6
    whole = shapely.union_all(list(plans.values())).simplify(.4)
    west, south, east = -25.35, 28.85, 17.95                    # its three free sides
    u0, u1, v0, v1 = -21.0, 20.75, -18.7, 17.95
    around = shapely.union_all([box(u1 - .2, v0, south, v1).difference(box(u1 - .2, v0, south - arcade, v1)), box(-21, west, u1 + .2, west + arcade).intersection(whole)])
    core = whole.difference(around).simplify(.05)
    hall = box(-20.9, -20.8, 5.2, 21.6)
    low = whole.difference(hall)
    def kind(p, n, l):
        if n[0] < -.8 or p[1] > 24 or (n[1] > .8 and p[0] < 20):
            return dict(rows=[dict(y=y, high=2.0, wide=1.1) for y in (3, 7.2, 11.6, 15.3)], pitch=4.2, ledges=LOUIS[2:])
        if l < 2.4:
            return dict(rows=[], ledges=LOUIS)
        return RICHELIEU if n[0] < .5 or l < 20 else dict(RICHELIEU, bays=11)
    def upper(a, b, over, top_, n):                             # above the arcade, whose own fronts stand below
        if over is not None:
            return walls(m, kind)(a, b, over, top_, n)
        p, l = (a + b) / 2, float(np.hypot(*(b - a)))
        s = kind(p, n, l)
        free = n[0] > .8 and p[0] > south - 1 or n[1] < -.8 and p[1] < west + 1 or n[0] > .8 and p[1] < v0
        front(m, a, b, s, top_, low=6.0 if free and l > 2.4 else -1.5, luck=int(abs(p[0])))
    shell(m, [(low, top, [(.5, top + .35), (1.7, 21.0), (6.0, 21.9)], upper), (hall, 26.0, None, lambda a, b, over, top_, n: upper(a, b, over, top, n) if over is None else None)])
    # The hall: four slopes with a flat top, set back a little from the street behind the lower roof.
    inner = box(-20.0, -21.2, 4.6, 21.0)
    LV.roof(m, box(-20.9, west + .1, 5.2, -20.6), [(.5, top + .35), (1.7, 21.0), (6, 21.5)], top)
    q = [(( 4.6, -21.2), (4.6, 21.0)), ((4.6, 21.0), (-20.0, 21.0)), ((-20.0, 21.0), (-20.0, -21.2)), ((-20.0, -21.2), (4.6, -21.2))]
    for a, b in q:
        F, l = between(np.array(a), np.array(b))
        m.relief(F, box(-l / 2, top - .3, l / 2, 25.9), -.3, 0, STONE)
        m.ledge(F, -l / 2, l / 2, 25.4, .5, 0, .4)
        for x in np.arange(-l / 2 + 1.2, l / 2 - .8, 2.9):      # round windows between strips
            m.block(F, x - .22, x + .22, 21.5, 25.4, 0, .16)
            if x + 2.3 < l / 2:
                m.relief(F, disc(x + 1.45, 23.4, .62, 4), 0, .02, GLASS, sides=False)
                m.relief(F, disc(x + 1.45, 23.4, .85, 4).difference(disc(x + 1.45, 23.4, .62, 4)), 0, .12, STONE)
    steep(m, inner, 25.9, 30.9, 7.0, crown=0, finish=LEAD, bulge=((0, 0), (.3, .5), (.7, .85), (1, 1)))
    m.relief(Frame((-8, 0, 0), (1, 0, 0)), box(-3.5, 30.5, 3.5, 33.0), -2.5, 2.5, LEAD, back=True)
    # The arcade: piers with half columns before them, five metres deep.
    piers = []
    run = [((south, v0), (south, v1), 11), ((-20.9, west), (u1 + .1, west), 12)]
    for a, b, n in run:
        s = dict(bays=n, rows=[dict(y=.3, high=4.2, wide=1.9, top="arch", fill="shop", deep=.4)])
        area, p = gallery(m, a, b, [(.0, 2.3, -5.0)], 6.05, arcade, n=n, thick=.75, ledges=[LOUIS[0]], inside=s, ends=(False, False))
        piers += p
        F, l = between(np.array(a), np.array(b))
        for i in range(n + 1):
            x = min(max(-l / 2 + i * l / n, -l / 2 + .42), l / 2 - .42)
            m.block(F, x - .42, x + .42, 0, .3, 0, .85)
            m.lathe(F.at([x, .3], .42), [(.42, 0), (.42, .15), (.36, .2), (.33, 4.3), (.42, 4.4), (.46, 4.5), (.46, 4.7)], 10, STONE)
        m.block(F, -l / 2, l / 2, 5.0, 5.8, 0, .85)
        FR.railing(m, F, -l / 2, l / 2, 6.28, 1.0, 0, .95, slab=False)
    F, l = between((south, v0), (south, v1))
    FR.letters(m, F, "COMEDIE FRANCAISE", 0, 14.72, .3, .5, .05, finish=GOLD)
    for x, y, along, w in ((24, -12, (1, 0), 5), (24, 11, (1, 0), 5), (13, 16.5, (0, 1), 4), (10, -21, (1, 0), 4)):
        FR.chimney(m, x, y, along, w, 20.8, 24.2)
    return shapely.union_all([core.buffer(0), *piers])


# --- The sign of the Olympia -----------------------------------------------------------------------------------------------------------------

def olympia(m, plans):
    """A canopy over the pavement and the name in letters of red light, before the wall of a house that stays. u points to the boulevard."""
    F = Frame((0, 0, 0), (1, 0, 0))
    m.block(F, -4.6, 4.6, 4.2, 5.1, -.4, 3.4, MO.SCARLET)
    slab(m, Polygon(F.at(np.array([[-4.6, 0], [4.6, 0], [4.6, 0], [-4.6, 0]]), np.array([-.4, -.4, 3.4, 3.4]))[:, :2]).buffer(0), 4.2, FR.GLOW, up=False)
    for s in (-1, 1):
        G = Frame(F.at([4.6 * s, 0], 1.5), F.r * s)
        FR.flat_quads(m, G, [(-1.8, 4.4, 1.8, 4.95)], .02, FR.GLOW)
    FR.flat_quads(m, F, [(-4.5, 4.35, 4.5, 4.98)], 3.42, FR.GLOW)          # the names of tonight on a lit board
    m.relief(F, box(-5.4, 6.6, 5.4, 9.3), 1.0, 1.25, IRON, back=True)
    FR.letters(m, F, "OLYMPIA", 0, 7.05, 1.85, 1.25, .2, thick=.17, finish=FR.NEON, gap=.36)
    for x in (-4.8, 4.8):
        m.block(F, x - .06, x + .06, 5.1, 9.3, -.4, 1.0, IRON)
    m.quads([F.at(np.array([[-2.8, 0.05], [2.8, .05], [2.8, 3.4], [-2.8, 3.4]]), np.full(4, .04))], [F.n], FR.GLOW)
    FR.flat_quads(m, F, [(x - .05, .05, x + .05, 3.4) for x in np.linspace(-2.8, 2.8, 7)] + [(-2.85, 3.35, 2.85, 3.5), (-2.8, .05, 2.8, .4)], .07, IRON)
    return Polygon()


#       place, direction of u, height of its ground, ids of the houses it replaces
PLACES = {
    "chatelet": (652032.6, 6862171.5, -23.0, 36.0, ("0000000314624332", "0000000314624333", "0000000245157301")),
    "theatre_ville": (652166.5, 6862113.6, 157.0, 36.1, ("0000000245157307", "0000000245157299", "0000000245157315")),
    "odeon": (651474.6, 6861260.0, 90.0, 42.15, ("0000000241936602",)),
    "cirque": (653597.4, 6862775.4, 189.0, 35.45, ("0000000245187138",)),
    "rex": (652142.0, 6863577.0, 0.0, 38.65, ("0000000253249740", "0000000253249741")),
    "folies": (651948.5, 6863983.0, -90.0, 33.4, ("0000000245184030",)),
    "favart": (651431.0, 6863663.0, -106.2, 35.8, ("0000000245183315",)),
    "comedie": (651300.0, 6862819.0, -109.5, 33.96, ("0000000253248247",)),
    "olympia": (650732.0, 6863555.65, -75.2, 34.77, ())}


def build(name, homes, survey, part=None):
    return PA.placed(PLACES[name], globals()[name], homes, survey, part)
