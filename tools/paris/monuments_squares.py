"""Squares and streets made of one design for bake.py: the two palaces of the Place de la Concorde.

Ground plans and heights are those of the register and the laser scan, the fronts come from fronts.py: storeys, bays and orders read from photos.
Local coordinates (m): u and v as said for each building, z up from the ground.
"""
import numpy as np
import shapely
from shapely.geometry import LineString, Point, Polygon, box

import fronts as FR
import lettering as LT
import louvre as LV
import palaces as PA
from churches import SLATE, between, column, pediment, plane, round_top
from fronts import chimney, front, gallery, slab, trophy, walls
from fire_stations import GATE_GREEN
from monuments_west import RESEDA, shell
from notre_dame import IRON, LEAD, STONE, Frame, disc


# --- Place de la Concorde: Hôtel de Crillon and Hôtel de la Marine --------------------------------------------------------------------------

NOBLE = [(7.5, .6, .35), (19.0, .5, .3), (21.0, .7, .85)]
TALL = [dict(y=9.2, high=4.2, wide=1.75, fill="fine", crown="flat"), dict(y=15.0, high=2.6, wide=1.5)]
STREET = dict(pitch=4.4, rows=[dict(y=.9, high=3.6, wide=1.9, top="arch", sill=False, deep=.5), dict(y=5.2, high=1.6, wide=1.6, frame=0, sill=False), *TALL], rough=[(-.2, 7.4, .55)], ledges=NOBLE, rail=1.2)
RETURN = dict(STREET, order=[(8.1, 19.0, 1.0, .4, "round")])
COURT = dict(pitch=4.0, rows=[dict(y=.8, high=4.0, wide=1.7, top="arch"), dict(y=9.0, high=3.8, wide=1.5), dict(y=14.8, high=2.4, wide=1.4)], ledges=[(7.6, .4, .2), (20.6, .9, .6)])


def gabriel(m, plans):
    """Gabriel's front, 1757 to 1774, 94 m wide: eleven arches and twelve columns between two pavilions. u: along it, the square lies towards -v."""
    whole = shapely.union_all(list(plans.values())).buffer(.3, join_style="mitre").buffer(-.3, join_style="mitre")
    y, end, inner = -31.4, 47.05, 24.2
    top = 21.7
    loggia = box(-inner, y - 3, inner, y + 4.2)
    towers = [box(e * inner, y - .8, e * end, y + 13.0) if e > 0 else box(e * end, y - .8, e * inner, y + 13.0) for e in (-1, 1)]
    rest = whole.difference(shapely.union_all([loggia, *towers, box(-end - 5, y - 9, end + 5, y)]).buffer(.02, join_style="mitre"))
    square = lambda p, n: n[1] < -.8 and p[1] < y + 6
    def kind(p, n, l):
        if square(p, n):
            return None
        if abs(p[0]) > end - 1.5:
            return RETURN if p[1] < y + 19 else STREET
        if p[1] < y + 5:
            return dict(rows=[], pitch=4)                                                   # the ends of the loggia
        return COURT if whole.convex_hull.buffer(-3).contains(Point(p)) else STREET
    shell(m, [(rest, top, [(.6, 21.9), (5.5, 24.9)], walls(m, kind)), *((t, top, [(.8, 21.9), (5.0, 24.4)], walls(m, kind)) for t in towers)])
    # The loggia: arches below, columns above.
    a, b = np.array([-inner, y]), np.array([inner, y])
    F, l = between(a, b)
    inside = dict(bays=11, rows=[dict(y=.3, high=4.6, wide=2.0, top="arch", fill="fine", sill=False), *TALL])
    _, piers = gallery(m, a, b, [(.15, 2.95, 6.1)], 8.1, 4.2, n=11, thick=1.2, ends=(False, False))
    front(m, a + [0, 4.2], b + [0, 4.2], inside, top - 1.5)
    slab(m, box(-inner, y, inner, y + 4.2), 8.12)
    slab(m, box(-inner, y, inner, y + 4.2), 19.0, up=False)
    m.ledge(F, -inner, inner, 7.5, .6, 0, .35)
    for k, q in enumerate(np.arange(.3, 7.2, .55)):                                          # joints of the stone between the arches
        for i in range(12):
            x = -inner + i * l / 11
            m.block(F, max(x - .7, -inner), min(x + .7, inner), q, q + .49, 0, .06)
    m.block(F, -inner, inner, 19.0, 21.0, -1.5, -.1)
    m.ledge(F, -inner, inner, 19.7, .3, -.1, .15)
    m.ledge(F, -inner, inner, 21.0, .7, -.1, .85)
    LV.balustrade(m, F, -inner, inner, top, 1.25, -.1, l / 11)
    plane(m, [(-inner, y + .4, top), (inner, y + .4, top), (inner, y + 5, 24.4), (-inner, y + 5, 24.4)], LEAD)
    slab(m, box(-inner, y + 5, inner, y + 13), 24.4, LEAD)
    for i in range(12):
        x = -inner + i * l / 11
        x = min(max(x, -inner + .6), inner - .6)
        m.block(F, x - .8, x + .8, 8.1, 9.2, -1.5, 0)
        column(m, F.at([x, 9.2], -.75), .52, 9.8)
        if i < 11:
            LV.balustrade(m, F, x + .8, -inner + (i + 1) * l / 11 - .8, 8.1, 1.05, -.4, 9)
    # The two pavilions.
    for e in (-1, 1):
        c, half = e * 34.75, 7.2
        lo, hi = min(e * inner, e * end), max(e * inner, e * end)
        p = y - .8
        low = dict(bays=1, rows=[dict(y=1.0, high=4.6, wide=1.8, fill="blind", frame=0, sill=False, deep=.5)], rough=[(-.2, 7.4, .55)], ledges=NOBLE[:1])
        mid = dict(bays=3, rows=[dict(y=.9, high=3.0, wide=1.8, only=[0, 2], sill=False, frame=0, deep=.7), dict(y=5.0, high=1.5, wide=1.7, only=[0, 2], sill=False, frame=0)], rough=[(-.2, 7.4, .55)], ledges=NOBLE[:1])
        for q0, q1, s, d, gates in ((lo, c - half, low, 0, ()), (c + half, hi, low, 0, ()), (c - half, c + half, mid, 1.1, [(0, 2.6, 6.3, "door")])):
            G, _ = between((q0, p - d), (q1, p - d))
            front(m, (q0, p - d), (q1, p - d), s, 8.1, gates=gates)
            slab(m, box(q0, p - d, q1, p + .4), 8.1)
        F, _ = between((c - 20, p), (c + 20, p))                                             # x = 0 in the middle of the pavilion
        G = F.moved(z=1.1)
        for s in (-1, 1):
            q = F.at(np.array([[s * half, -1.5], [s * half, -1.5], [s * half, 8.1], [s * half, 8.1]]), np.array([0, 1.1, 1.1, 0]))
            m.quads([q], [F.r * s], STONE)
            m.relief(G, box(s * 1.9 - .45, 5.4, s * 1.9 + .45, 7.4), 0, .55)                 # the two scrolls that carry the balcony
        m.block(G, -2.6, 2.6, 7.6, 8.1, 0, 1.0)
        LV.balustrade(m, G, -2.6, 2.6, 8.1, 1.05, .95, 9)
        front(m, (c - 6.3, p), (c + 6.3, p), dict(bays=3, rows=TALL), top, 8.1)
        for q0, q1 in ((lo, c - 6.3), (c + 6.3, hi)):
            x = (q0 + q1) / 2 + (.5 if q0 == lo else -.5) * (-1 if q0 == lo else 1)
            x = np.clip(x, q0 + 1.1, q1 - 1.1) - c
            front(m, (q0, p), (q1, p), dict(bays=0), top, 8.1, )
            q = round_top(1.5, 3.7, x, 10.2, 5)
            m.relief(F, q, .01, .03, STONE, sides=False)
            m.relief(F, q.buffer(.22).difference(q), 0, .16)
            m.lathe(F.at([x, 10.2], .05), [(.3, 0), (.18, .2), (.18, .45), (.42, .8), (.5, 1.2), (.34, 1.5), (.42, 1.6), (.1, 1.75)], 8)
            q = disc(x, 16.2, .75, 5)
            m.relief(F, shapely.affinity.scale(q.difference(disc(x, 16.2, .5, 5)), 1, 1.3), 0, .16)
            m.buds(F.at([x, 16.2], .05), (.4, .15, .55))
            m.block(F, x - .9, x + .9, 14.5, 14.8, 0, .3)
        for i in range(4):
            x = -6.45 + i * 4.3
            m.block(F, x - .78, x + .78, 8.1, 9.2, 0, 1.15)
            column(m, F.at([x, 9.2], .55), .52, 9.8)
            if i < 3 and i != 1:
                LV.balustrade(m, G, x + .8, x + 3.5, 8.1, 1.05, 0, 9)
        m.block(G, -half, half, 19.0, 21.0, -1.2, 0)
        for z, x0, x1 in ((0, lo - c, -half), (0, half, hi - c), (1.1, -half, half)):
            H = F.moved(z=z)
            m.ledge(H, x0, x1, 19.7, .3, 0, .15)
            m.ledge(H, x0, x1, 21.0, .7, 0, .85)
            if not z:
                LV.balustrade(m, H, x0, x1, top, 1.25, 0, 9)
        pediment(m, G, 0, top, half + .3, 3.5, 0, 2.2)
        rng = np.random.default_rng(5 + e)
        m.buds(G.at(np.column_stack([rng.uniform(-3.6, 3.6, 12), rng.uniform(22.3, 23.3, 12)]), rng.uniform(0, .15, 12)), rng.uniform(.25, .55, (12, 3)))
        for s in (-1, 1):
            trophy(m, F, s * 8.9, top + .9, -.6, 3.2)
        for x, z in ((lo - c + .6, 0),) if e < 0 else ((hi - c - .6, 0),):
            m.block(F, x - .6, x + .6, top, top + 1.3, -1.2, 0)
    m.lathe((-34.75, y + 5, 24.0), [(.12, 0), (.07, 11), (.16, 11.1), (0, 11.4)], 6, IRON)
    solid = shapely.union_all([rest, *towers, *piers, *(box(e * 34.75 - 7.2, y - 1.9, e * 34.75 + 7.2, y) for e in (-1, 1))])
    return solid


crillon = marine = gabriel


# --- Fronts of one design before ordinary houses ------------------------------------------------------------------------------------------------
# A strip of the houses around a square belongs to the landmark: its fronts, its roof, its arcades. What lies behind stays an ordinary house, cut off along the strip
# (buildings.py asks for `strips`).

BEHIND = dict(pitch=4.2, rows=[dict(y=4.4, high=2.3, wide=1.2, frame=0), dict(y=8.4, high=2.3, wide=1.2, frame=0), dict(y=12.4, high=2.0, wide=1.2, frame=0)])


def cut_corner(x0, x1, y0, y1, c):
    """A rectangle without its corners."""
    return Polygon([(x0 + c, y0), (x1 - c, y0), (x1, y0 + c), (x1, y1 - c), (x1 - c, y1), (x0 + c, y1), (x0, y1 - c), (x0, y0 + c)])


VENDOME = cut_corner(-69.6, 68.8, -63.0, 61.6, 14.0)


def vendome_strip():
    ring = VENDOME.buffer(17, join_style="mitre").intersection(box(-84.2, -78.7, 83.0, 77.0)).difference(VENDOME)
    middle = [box(-10.4, -63.0, 10.4, -62.4), box(-10.4, 61.0, 10.4, 61.6)]
    return shapely.union_all([ring, *middle]).difference(box(-99, -10.15, 99, 10.15))


def place_vendome(m, plans):
    """Hardouin-Mansart's square, 1699: rough arches, two storeys behind one order, dormers in turn upright and round. u: from Rue de Castiglione to Rue de la Paix."""
    top = 17.3
    rows = [dict(y=.5, high=4.9, wide=2.15, top="arch", fill="fine", sill=False, deep=.5), dict(y=7.7, high=3.9, wide=1.65, top="seg", fill="fine", crown="mask", rail=1, out=.28), dict(y=12.9, high=2.3, wide=1.5, top="seg", crown="key")]
    plain = dict(pitch=4.1, rows=rows, rough=[(-.2, 5.9, .58)], ledges=[(6.1, .5, .35), (15.7, .35, .25), (16.6, .7, .8)], order=[(6.8, 15.7, .85, .22, "flat")],
        dormers=[dict(kind="round", y=.55, wide=1.15, high=1.9, every=2, z=-.45), dict(kind="eye", y=.8, wide=.95, high=1, every=2, start=1, z=-.5)])
    proud = dict(plain, order=[(6.8, 15.7, .8, .45, "round")], bays=5, dormers=[dict(kind="round", y=.55, wide=1.15, high=1.9, only=[0, 4], z=-.45)])
    zone = VENDOME.buffer(1.0, join_style="mitre")
    def kind(p, n, l):
        if zone.contains(Point(p)):
            return None if l < 1 else proud if abs(l - 20.8) < .3 or abs(n[0] * n[1]) > .2 else plain
        return plain if abs(p[1]) < 11 else BEHIND
    strip = vendome_strip()
    shell(m, [(strip, top, [(.75, 17.55), (2.7, 22.5), (7.0, 24.7)], walls(m, kind))])
    for a, b in (((-10.4, 61.0), (10.4, 61.0)), ((10.4, -62.4), (-10.4, -62.4)), *(((x0, y0), (x1, y1)) for x0, y0, x1, y1 in ((-69.6, 47.6, -55.6, 61.6), (54.8, 61.6, 68.8, 47.6), (68.8, -49.0, 54.8, -63.0), (-55.6, -63.0, -69.6, -49.0)))):
        F, l = between(np.array(a, float), np.array(b, float))
        pediment(m, F, 0, top, 6.7, 3.0, -.2, .9)
        rng = np.random.default_rng(int(abs(a[0] * 7)))
        m.buds(F.at(np.column_stack([rng.uniform(-3.4, 3.4, 14), rng.uniform(17.9, 18.8, 14)]), rng.uniform(.5, .7, 14)), rng.uniform(.2, .45, (14, 3)))
        for x in (-6.2, 6.2):
            trophy(m, F, x, top + .6, .3, 1.9)
    for x, y in ((-34, 69), (-22, 69.3), (16, 69), (33, 69.4), (46, 69), (-40, -70.8), (-19, -71), (18, -70.6), (30, -71), (47, -70.8)):
        chimney(m, x, y, (1, 0), 5.2, 23.0, 26.6)
    for x, y in ((-77, 23), (-77, 37), (76, 21), (76, 38), (-77, -22), (-77, -36), (76, -24), (76, -40)):
        chimney(m, x, y, (0, 1), 4.6, 23.0, 26.4)
    return strip


# --- Place des Vosges, 1612: nine pavilions a side, those of the king and of the queen over the two streets that enter ----------------------------------

BRICKS = LV.CLAY
# The fronts of the four sides, each from left to right as seen from the square, how many pavilions, and where the high one stands.
VOSGES = {"south": ((67.2, -72.8), (-73.9, -67.4), -3.5), "west": ((-73.9, -67.4), (-68.9, 63.0), None), "north": ((-70.0, 73.6), (74.2, 69.5), 2.0), "east": ((71.2, 58.9), (67.2, -72.8), None)}
DEEP, WAY = 11.5, 3.9
HOUSE = dict(bays=4, finish=BRICKS, quoins=.75, chains=.34, rows=[dict(y=5.75, high=3.1, wide=1.25, fill="fine", rail=1, out=.25), dict(y=9.45, high=2.0, wide=1.25, fill="fine")],
    ledges=[(5.1, .35, .22), (9.05, .22, .12), (11.65, .55, .45)])
ARCADE = dict(bays=4, rows=[dict(y=.1, high=3.5, wide=2.2, top="arch", fill="door", only=[1], sill=False), dict(y=.1, high=3.5, wide=2.2, top="arch", fill="shop", only=[0, 2, 3], sill=False, deep=.2)])
YARD = dict(pitch=3.9, finish=BRICKS, rows=[dict(y=1.2, high=2.4, wide=1.2, frame=.14), dict(y=5.75, high=2.6, wide=1.2, frame=.14), dict(y=9.45, high=1.8, wide=1.2, frame=.14)])


def cells(side):
    """The pavilions of a side: (from, to, whether it is a high one)."""
    a, b, high = VOSGES[side]
    a, b = np.array(a), np.array(b)
    l = np.hypot(*(b - a))
    d = (b - a) / l
    if high is None:
        t = np.linspace(0, l, 10)
        return [(a + d * p, a + d * q, False) for p, q in zip(t[:-1], t[1:])]
    c = (high - a[0]) / d[0]
    t = [*np.linspace(0, c - 7.8, 5), *np.linspace(c + 7.8, l, 5)]
    return [(a + d * p, a + d * q, k == 4) for k, (p, q) in enumerate(zip(t[:-1], t[1:]))]


def in_front(a, b, x0, x1, z0, z1):
    """The ground plan of a piece of the wall from a to b."""
    F, _ = between(a, b)
    return Polygon(F.at(np.array([[x0, 0], [x1, 0], [x1, 0], [x0, 0]]), np.array([z0, z0, z1, z1]))[:, :2]).buffer(0)


def vosges_strip():
    out = []
    for side in VOSGES:
        for a, b, high in cells(side):
            l = np.hypot(*(b - a))
            g = in_front(a, b, -l / 2 - .02, l / 2 + .02, -12.2 if high else -DEEP, .8)
            out.append(g)
    return shapely.union_all(out, grid_size=.01)


def vosges_ways():
    """What one walks on below the arches."""
    return shapely.union_all([in_front(a, b, -np.hypot(*(b - a)) / 2, np.hypot(*(b - a)) / 2, -13 if high else -WAY - .3, .5) for side in VOSGES for a, b, high in cells(side)])


def hipped(m, F, half, deep, eave, ridge, inner, out=.4, finish=SLATE):
    """A steep roof over a house `deep` m deep behind the board F: a ridge from -inner to inner."""
    p = lambda x, y, z: tuple(F.at([x, y], z))
    h, e, d = half + (out if out > .1 else 0), eave, deep / 2
    for z, w in ((out, 1), (-deep - out, -1)):
        plane(m, [p(-h, e, z), p(h, e, z), p(inner, ridge, -d), p(-inner, ridge, -d)], finish)
    for k in (-1, 1):
        plane(m, [p(k * h, e, out), p(k * h, e, -deep - out), p(k * inner, ridge, -d)], finish)
    m.relief(F.moved(z=-d), box(-inner, ridge - .15, inner, ridge + .1), -.12, .12, LEAD, back=True)


def end_wall(m, F, x, sign, low, top, deep, finish, hole=None):
    """The side of a house at x of its front."""
    G = Frame(F.at([x, 0], -deep / 2) * [1, 1, 0], F.r * sign)
    g = box(-deep / 2, low, deep / 2, top)
    m.relief(G, g.difference(hole) if hole is not None else g, -.4, 0, finish, back=hole is not None)
    return G


def vosges_house(m, a, b, k, open_ends):
    F, l = between(a, b)
    eave, ridge = 12.2, 19.0
    _, piers = gallery(m, a, b, [(0, 2.45, 4.35)], 5.2, WAY, n=4, thick=.85, inside=dict(ARCADE, rows=[dict(r, only=[(q + k) % 4 for q in r["only"]]) for r in ARCADE["rows"]]), ends=(False, False))
    for y in np.arange(.3, 4.9, .48):                                                       # blocks of stone and the bricks between them
        for i in range(5):
            x = np.clip(-l / 2 + i * l / 4, -l / 2 + .32, l / 2 - .32)
            m.block(F, x - .3, x + .3, y, y + .44, 0, .05, STONE)
    front(m, a, b, HOUSE, eave, low=5.0, luck=k)
    back = -F.n[:2] * DEEP
    front(m, b + back, a + back, YARD, eave, luck=k)
    for e, on in zip((-1, 1), open_ends):
        if on:                                       # an arch at the end of the gallery, and a wall of bricks over it
            hole = round_top(2.4, 4.35, (DEEP / 2 - WAY / 2 - .2) * -e, -1.5, 6)
            G = end_wall(m, F, e * l / 2, e, -1.5, eave, DEEP, STONE, hole)
            m.relief(G, box(-DEEP / 2, 5.4, DEEP / 2, eave - .5), 0, .03, BRICKS)
            for q in (-DEEP / 2 + .35, DEEP / 2 - .35):
                m.block(G, q - .35, q + .35, 5.4, eave - .5, 0, .06)
            m.ledge(G, -DEEP / 2, DEEP / 2, 11.65, .55, 0, .45)
            m.ledge(G, -DEEP / 2, DEEP / 2, 5.1, .35, 0, .22)
    hipped(m, F, l / 2, DEEP, eave, ridge, l / 2 - 2.6, .32)
    big, small = [(-l / 4, "stone"), (l / 4, "stone")], [(-l * .375, "eye"), (0, "eye"), (l * .375, "eye")]
    if k % 3 == 1:
        big, small = [(-l * .375, "stone"), (l * .125, "stone")], [(-l * .125, "eye"), (l * .375, "eye")]
    G = F.moved(z=-.75)
    for x, kind in big:
        FR.dormer(m, G, x, eave + .35, 1.25, 1.75, "stone" if k % 2 else "round", 0, k, deep=2.6)
    for x, _ in small:
        FR.dormer(m, G.moved(z=-.2), x, eave + .75, .75, 1, "eye", 0, k, deep=1.6)
    for x in (-l * .22, l * .2):
        FR.dormer(m, F.moved(z=-3.1), x, eave + 3.5, .7, .8, "zinc", 0, k, deep=1.4)
    for e in ((-1, 1) if k % 2 else (1,)):
        q = F.at([e * (l / 2 - .5), 0], -DEEP / 2 - 1.4 + (k % 3))
        chimney(m, q[0], q[1], F.r[:2], 2.6 + .8 * (k % 2), eave + 1, ridge + 1.6 + .5 * (k % 2), .9, finish=STONE)
    return [*piers, in_front(a, b, -l / 2, l / 2, -DEEP, -WAY)]


def royal(m, a, b, queen):
    """The pavilion over a street, five windows wide and a storey higher than the others."""
    F, l = between(a, b)
    deep, eave, ridge, r, half = 12.2, 16.4, 26.2, 3.04, l / 2
    gate = round_top(2 * r, 6.1 + 1.5, 0, -1.5, 10)
    way = round_top(2.6, 4.3 + 1.5, -5.6, -1.5, 8)
    m.relief(F, box(-half, -1.5, half, 6.7).difference(gate).difference(way), -deep, 0, back=True)
    for k, G in enumerate((F, Frame(F.at([0, 0], -deep) * [1, 1, 0], -F.n))):
        s = -1 if k else 1
        for i in range(17):
            p, q = np.pi * i / 17 + .004, np.pi * (i + 1) / 17 - .004
            out = r + (.8 if i == 8 else .5)
            m.relief(G, Polygon([(v * np.cos(t), 3.06 + v * np.sin(t)) for v, t in ((r, p), (out, p), (out, q), (r, q))]), 0, .34 if i == 8 else .18)
        for x, w in ((-r - .55, .8), (r + .55, .8), (-half + .5, .9), (half - .5, .9)):
            LV.pilaster(m, G, x, w, 0, 5.9, .25)
        m.relief(G, way.buffer(.3).difference(way).intersection(box(-9, .1, 9, 9)) if not k else shapely.affinity.scale(way.buffer(.3).difference(way).intersection(box(-9, .1, 9, 9)), -1, 1, origin=(0, 0)), 0, .1)
        door = round_top(1.7, 3.2, 5.6 * s, .1, 5)
        filling_ = FR.filling
        m.relief(G, door.buffer(.2).difference(door).intersection(box(-9, .1, 9, 9)), 0, .12)
        filling_(m, G, door, 5.6 * s, .1, 1.7, 3.2, "door", .1, .06)
        for x in (-r - 1.55, r + 1.55):              # quivers and arms in the frieze
            m.buds(G.at([[x - .3, 6.25], [x + .3, 6.3]], .05), (.38, .12, .16))
        rows = [dict(y=7.75, high=2.95, wide=1.3, fill="fine", crown="gable"), dict(y=12.35, high=2.55, wide=1.25, fill="fine")]
        s_ = dict(bays=5, finish=BRICKS, quoins=.8, chains=.36, rows=rows, ledges=[(5.95, .22, .3), (6.6, .4, .5), (7.35, .2, .15), (11.55, .25, .18), (15.7, .7, .55)])
        p0, p1 = G.at([-half, 0], 0)[:2], G.at([half, 0], 0)[:2]
        front(m, p0, p1, s_, eave, low=6.7)
        LV.balustrade(m, G, -.95, .95, 7.0, .95, .5, 9)
        m.block(G, -1.05, 1.05, 6.75, 7.0, 0, .62)
        q = disc(0, 11.35, .62, 6)
        m.relief(G, q, 0, .2)
        figure_ = (.27, .2, .38)
        m.buds(G.at([0, 11.35], .2), figure_)
        H = G.moved(z=-.45)
        FR.dormer(m, H, 0, eave + .25, 1.5, 2.3, "round", 0, 0, deep=3.0)
        for x in (-l * .36, l * .36):
            FR.dormer(m, H, x, eave + .25, 1.2, 1.7, "stone", 0, 0, deep=2.6)
        for x in (-2.9, 2.9):
            FR.dormer(m, G.moved(z=-1.1), x, eave + .9, .65, .8, "zinc", 0, 0, deep=1.2)
    for e in (-1, 1):
        G = end_wall(m, F, e * half, e, 6.7, eave, deep, BRICKS)
        m.ledge(G, -deep / 2, deep / 2, 15.7, .7, 0, .5)
        for x in (-deep / 2 + .4, deep / 2 - .4):
            m.block(G, x - .4, x + .4, 6.7, 15.7, 0, .05)
        for z in (-3.6, -deep + 3.6):
            q = F.at([e * (half - .6), 0], z)
            chimney(m, q[0], q[1], F.n[:2], .8, eave - 1, ridge - 1.6, 2.4 if z > -5 else 1.6, finish=STONE)
    hipped(m, F, half, deep, eave, ridge, 2.5, .45)
    for x in (-2.5, 2.5):
        m.lathe(F.at([x, ridge], -deep / 2), [(.2, -.4), (.2, .2), (.1, .3), (.18, .5), (.01, 1.2)], 8, LEAD)
    return [in_front(a, b, *q, -deep, 0) for q in ((-half, -6.9), (-4.3, -r), (r, half))]


def place_des_vosges(m, plans):
    solid = []
    for j, side in enumerate(VOSGES):
        row = cells(side)
        for k, (a, b, high) in enumerate(row):
            if high:
                solid += royal(m, a, b, side == "north")
            else:
                solid += vosges_house(m, a, b, k + j, (k == 0, k == len(row) - 1))
    return shapely.union_all(solid)


# --- Place des Victoires, 1685: one order around a circle -------------------------------------------------------------------------------------------

ROUND, WIDE = np.array([-9.2, -6.2]), 39.2
# The arcs, from and to (degrees), with the houses' outlines on the streets between them.
ARCS = [(73.6, 152.4, [(-44.2, 11.8), (-62, 18.3), (-62, 40), (-3, 49.6), (6.2, 34), (2.4, 31)]), (166.0, 202.4, [(-47.2, 3.2), (-62, 8.5), (-62, -27), (-45.2, -20.8)]),
    (217.2, 240.0, [(-40.6, -30), (-62, -41.5), (-60, -62), (-41, -60), (-28.9, -40.4)]), (252.0, 323.6, [(-21.6, -44.2), (-29, -62), (45, -62), (45, -37.5), (21.5, -28.8)])]


def victoires_arcs():
    out = []
    for p, q, line in ARCS:
        n = max(int(round(np.radians(q - p) * WIDE / 4.25)), 1)
        a = np.radians(np.linspace(p, q, n + 1))
        inner = ROUND + WIDE * np.column_stack([np.cos(a), np.sin(a)])
        b = np.radians(np.linspace(q + 12, p - 12, 24))
        ring = Polygon([*inner, *(ROUND + (WIDE + 12.5) * np.column_stack([np.cos(b), np.sin(b)]))])
        out.append((a, inner, shapely.set_precision(ring.buffer(0).intersection(Polygon([tuple(ROUND), *line])), .001)))
    return out


def victoires_strip():
    return shapely.union_all([g for _, _, g in victoires_arcs()])


def place_des_victoires(m, plans):
    top = 15.4
    rows = [dict(y=.4, high=4.6, wide=2.0, top="arch", fill="fine", sill=False, deep=.5, crown="mask"), dict(y=6.9, high=3.6, wide=1.5, fill="fine", crown="flat", rail=1, out=.25), dict(y=11.5, high=2.1, wide=1.45, frame=.14)]
    bay = dict(bays=1, rows=rows, rough=[(-.2, 5.4, .54)], ledges=[(5.6, .45, .3), (13.9, .3, .2), (14.7, .7, .75)], dormers=dict(kind="round", y=.5, wide=1.15, high=1.8, z=-.45))
    side = dict(bay, bays=None, pitch=4.2, order=[(6.2, 13.9, .8, .2, "flat")], dormers=dict(kind="round", y=.5, wide=1.15, high=1.8, z=-.45, every=2, start=1))
    for a, inner, g in victoires_arcs():
        on = shapely.LineString(inner).buffer(.4)
        def kind(p, n, l):
            if on.contains(Point(p)):
                return bay
            return side if np.hypot(*(np.array(p) - ROUND)) < WIDE + 8 else BEHIND
        shell(m, [(g, top, [(.7, 15.65), (2.3, 19.6), (5.5, 21.3)], walls(m, kind))], .01)
        for t in a:
            n = -np.array([np.cos(t), np.sin(t)])
            F = Frame((*(ROUND - n * WIDE), 0), (*n, 0))
            LV.pilaster(m, F, 0, .85, 6.2, 13.9, .24)
            m.block(F, -.55, .55, 5.6, 6.2, 0, .4)
        for t in np.linspace(a[0], a[-1], max(int((a[-1] - a[0]) / .32), 2) + 1)[1:-1]:
            q = ROUND + (WIDE + 6.3) * np.array([np.cos(t), np.sin(t)])
            chimney(m, q[0], q[1], (-np.sin(t), np.cos(t)), 4.6, 19.5, 23.0)
    return victoires_strip()


# --- Place Dauphine, 1607: the two houses that look onto the Pont Neuf --------------------------------------------------------------------------------

def dauphine(m, plans):
    """Brick between chains of stone, four storeys over arches. The outlines are those of the register."""
    style = dict(pitch=3.1, finish=BRICKS, quoins=.8, chains=.3, ledges=[(4.6, .3, .22), (8.1, .22, .14), (11.6, .22, .14), (14.4, .6, .5)], dormers=dict(kind="stone", y=.45, wide=1.05, high=1.6, z=-.5, every=2),
        rows=[dict(y=.2, high=3.8, wide=2.0, top="arch", fill="shop", sill=False), dict(y=5.3, high=2.4, wide=1.2, fill="fine", rail=1, out=.22), dict(y=8.8, high=2.3, wide=1.2, fill="fine"), dict(y=12.05, high=1.9, wide=1.2, fill="fine")])
    whole = shapely.union_all(list(plans.values())).buffer(.2, join_style="mitre").buffer(-.2, join_style="mitre").simplify(.3)
    def walls_(a, b, over, top, n):
        if over is None:
            front(m, a, b, dict(style, base=5.0) if np.hypot(*(b - a)) > 2 else dict(finish=STONE), top)
    shell(m, [(whole, 15.0, [(.5, 15.2), (4.2, 21.0)], walls_)])
    c = np.array(whole.centroid.coords[0])
    for x, y in ((-3, 2), (3.4, -2.2)):
        chimney(m, c[0] + x, c[1] + y, (1, .3), 2.6, 18.5, 23.0, .9)
    return whole


dauphine_north = dauphine_south = dauphine


# --- Rue de Rivoli, 1802 to 1855: 1.2 km of arches from the Concorde to the Louvre, with Rue de Castiglione and the squares it crosses ------------------------
# Percier and Fontaine. One walks under the houses, behind square piers.

STREET_AXES = (650520.0, 6863060.0, -26.0)
# Each block: left and right end of its front, the far ends of its two sides, on which sides the arches go on, the height of the street.
BLOCKS = {
    "rivoli_1": ((-116.9, 32.6), (-54.5, 31.9), (-116.4, 100.7), (-50.7, 99.8), ""),
    "rivoli_2": ((-44.4, 31.0), (24.2, 30.2), (-40.6, 98.7), (25.0, 97.9), ""),
    "rivoli_3": ((36.1, 30.1), (123.4, 29.0), (37.0, 97.7), (132.8, 96.5), "right"),
    "rivoli_4": ((145.9, 28.8), (293.9, 27.2), (155.5, 96.2), (294.6, 94.2), "left"),
    "rivoli_5": ((303.8, 27.0), (360.0, 26.5), (305.2, 154.0), (354.6, 144.3), ""),
    "rivoli_6": ((370.0, 26.4), (459.8, 25.3), (364.6, 141.9), (457.1, 108.9), ""),
    "rivoli_7": ((471.4, 25.3), (506.3, 24.9), (468.4, 117.3), (506.5, 48.0), "right"),
    "rivoli_8": ((549.2, 24.8), (654.4, 23.7), (549.4, 48.0), (655.1, 82.6), "left"),
    "rivoli_9": ((675.5, 22.8), (775.1, 21.9), (676.1, 76.9), (772.0, 52.1), ""),
    "rivoli_10": ((796.4, 21.2), (852.8, 20.6), (793.9, 45.3), (849.5, 60.2), "right"),
    "rivoli_11": ((937.9, 19.8), (1088.1, 19.2), (932.6, 66.2), (1082.1, 68.8), "left")}
# Rue de Castiglione beyond Rue du Mont-Thabor, in the axes of Place Vendôme: only the side towards the street.
CASTIGLIONE = {"castiglione_west": ((67.3, 9.9), (-12.6, 9.5), (61.2, 111.0), (-24.2, 98.3)), "castiglione_east": ((-9.9, -13.0), (66.8, -12.6), (4.2, -120.2), (62.2, -100.2))}
UNDER_ARCHES, FLOOR_1 = 3.95, 6.25
RIVOLI = dict(pitch=3.5, rows=[dict(y=7.15, high=3.0, wide=1.35, fill="fine", crown="flat", rail=2, out=.75), dict(y=11.7, high=2.5, wide=1.35, fill="fine"), dict(y=15.75, high=1.95, wide=1.3, rail=2, out=.6)],
    ledges=[(6.45, .5, .3), (14.9, .65, .6), (18.1, .6, .6)], dormers=dict(kind="round", y=.7, wide=1.05, high=1.6, z=-.75, inner=True))
CORNER = dict(RIVOLI, rows=[dict(y=.3, high=3.6, wide=1.9, fill="shop", sill=False, frame=.12), *RIVOLI["rows"]], dormers=dict(RIVOLI["dormers"], start=1))
SHOPS = dict(pitch=3.5, rows=[dict(y=.1, high=3.1, wide=2.7, fill="shop", sill=False, frame=.08, deep=.15), dict(y=4.0, high=1.7, wide=1.8, frame=.1, sill=False)], ledges=[(3.45, .2, .12)])


def block_of(name):
    """(the strip, the lines with arches, the two walls on the side streets), from the outline above."""
    a, b, c, d, more = BLOCKS[name] if name in BLOCKS else (*CASTIGLIONE[name], "")
    a, b, c, d = (np.array(q) for q in (a, b, c, d))
    whole = Polygon([a, b, d, c])
    lines = [(a, b)] + ([(b, d)] if more == "right" else [(c, a)] if more == "left" else [])
    strip = shapely.set_precision(whole.intersection(shapely.union_all([LineString(q).buffer(12.5, cap_style="flat") for q in lines] + ([Point(b if more == "right" else a).buffer(13)] if more else []))), .001)
    return strip, lines, [q for q in ((c, a), (b, d)) if not any(q[0] is p[0] and q[1] is p[1] for p in lines)]


def blinds(m, F, xs):
    """The Hôtel Meurice (number 228, eleven arches) wears its name on the green blinds under them. Pictures of 2006 and 2009 show them, none of 1984 was found: the letters are a guess."""
    for x in xs:
        if 172.7 < F.at([x, 0], 0)[0] < 212.8:
            m.relief(F, round_top(2.55, 5.7, x, 4.6, 7), -.42, -.40, RESEDA, back=True)
            LT.word(m, F, "playfair", "HOTEL MEURICE", x, 4.72, .15, -.40, .012, GATE_GREEN, sides=False, fit=2.1)


def arcades(name):
    def draw(m, plans):
        strip, lines, sides = block_of(name)
        top, thick = 18.7, .9
        band = shapely.union_all([LineString(q).buffer(UNDER_ARCHES, cap_style="square") for q in lines])
        inner, band = strip.difference(band), strip.intersection(band)
        on = lambda line, p, q, far=.12: LineString(line).buffer(far).contains(shapely.MultiPoint([p, q]))
        solid = [inner]
        def walls_(p, q, over, top, n):
            if any(on(line, p, q) for line in lines):
                front(m, p, q, RIVOLI, top, low=FLOOR_1 - .1)
            elif any(on(line, p, q) for line in sides) and np.hypot(*(q - p)) > 5:
                F, l = between(p, q)
                hit = shapely.get_coordinates(LineString([p, q]).intersection(band.buffer(.01)))
                gates = []
                if len(hit) > 1:
                    x = np.sort((np.column_stack([hit, np.zeros(len(hit))]) - F.o) @ F.r)[[0, -1]]
                    gate = (x.mean() + (.35 if x.mean() < 0 else -.35), 2.5, 5.2, "open")
                    gates.append(gate)
                    hole = round_top(2.5, 5.2 + 1.5, gate[0], -1.5, 8)
                    G = Frame(F.at([0, 0], -.36), -F.n)              # its inner side, seen from below the arches
                    m.relief(G, shapely.affinity.scale(box(x[0], -1.5, x[1], FLOOR_1).difference(hole), -1, 1, origin=(0, 0)), -.02, .1)
                    solid.extend(in_front(p, q, *w, -.5, 0) for w in ((x[0], gate[0] - 1.25), (gate[0] + 1.25, x[1])))
                front(m, p, q, CORNER, top, gates=gates)
            else:
                front(m, p, q, BEHIND, top)
        shell(m, [(strip, top, [(.5, 18.9), (1.3, 21.2), (2.6, 23.2), (4.4, 24.5), (6.0, 24.9)], walls_)])
        slab(m, band, FLOOR_1, up=False)
        for g in shapely.get_parts(inner):
            c = np.array(shapely.geometry.polygon.orient(g, 1.0).exterior.coords)
            for p, q in zip(c[:-1], c[1:]):
                if strip.buffer(-.5).contains(Point((p + q) / 2)) or strip.buffer(-1).intersection(LineString([p, q])).length > .7 * np.hypot(*(q - p)):
                    front(m, p, q, SHOPS, FLOOR_1)
        for p, q in lines:
            F, l = between(p, q)
            n = max(int(round(l / 3.5)), 1)
            step = l / n
            xs = -l / 2 + (np.arange(n) + .5) * step
            holes = shapely.union_all([round_top(2.55, 5.7 + 1.5, x, -1.5, 7) for x in xs])
            m.relief(F, box(-l / 2, -1.5, l / 2, FLOOR_1 + .25).difference(holes), -thick, 0, back=True)
            for x in xs:
                hole = round_top(2.55, 5.7, x, 0, 7)
                m.relief(F, hole.buffer(.24).difference(hole).intersection(box(x - 3, 4.4, x + 3, 9)), 0, .06)
                FR.crown(m, F, "key", x, 5.95, 2.5)
            if name == "rivoli_4":
                blinds(m, F, xs)
            for i in range(n + 1):
                x0, x1 = max(-l / 2 + i * step - (step - 2.55) / 2, -l / 2), min(-l / 2 + i * step + (step - 2.55) / 2, l / 2)
                m.block(F, x0 - .05, x1 + .05, 4.2, 4.45, -thick - .05, .1)
                m.block(F, x0 - .04, x1 + .04, -1.0, .35, -thick - .04, .06)
                solid.append(in_front(p, q, x0, x1, -thick, 0))
            d = (q - p) / l
            for k, t in enumerate(np.arange(8, l - 5, 17.5)):
                w = p + d * t - F.n[:2] * 5.6
                if strip.buffer(-1.5).contains(Point(w)):
                    chimney(m, *w, d, 6.4, 20.5, 27.2 + .5 * (k % 2), 1.0, finish=STONE if k % 3 else BRICKS)
        return shapely.union_all(solid)
    return draw


def arcades_strip(name):
    """A little further out than the walls, so that nothing of the old ones is left."""
    strip, lines, sides = block_of(name)
    return shapely.union_all([strip, *(LineString(q).buffer(.6, cap_style="flat") for q in lines)]).union(strip.buffer(.02))


for k in (*BLOCKS, *CASTIGLIONE):
    globals()[k] = arcades(k)
STRIPS = {"place_vendome": vendome_strip, "place_des_vosges": vosges_strip, "place_des_victoires": victoires_strip, **{k: (lambda k=k: arcades_strip(k)) for k in (*BLOCKS, *CASTIGLIONE)}}
WAYS = {"place_des_vosges": vosges_ways, **{k: (lambda k=k: shapely.union_all([LineString(q).buffer(UNDER_ARCHES + .3, cap_style="square") for q in block_of(k)[1]]).intersection(block_of(k)[0].buffer(.4))) for k in (*BLOCKS, *CASTIGLIONE)}}


def on_the_map(name, g):
    x, y, angle = PLACES[name][:3]
    return shapely.affinity.translate(shapely.affinity.rotate(g, angle, origin=(0, 0)), x, y)


def strips():
    """Where houses give way to these fronts (Lambert 93)."""
    return [on_the_map(k, make()) for k, make in STRIPS.items()]


def paved(name):
    """The ground below their arches, for bake.py to pave."""
    return [on_the_map(name, WAYS[name]())] if name in WAYS else []


#       place, direction of u, height of its ground, ids of the houses it replaces
PLACES = {
    "crillon": (650238.4, 6863255.3, -27.1, 32.8, ("0000000245198914", "0000000245198912", "0000000245198913")),
    "marine": (650342.8, 6863203.0, -27.1, 32.8, ("0000000245198986",)),
    "place_vendome": (650809.0, 6863259.0, 55.8, 33.2, ()),
    "place_des_vosges": (653448.0, 6861918.0, -12.7, 35.1, ()),
    "place_des_victoires": (651678.0, 6863065.0, 0.0, 37.3, ()),
    "dauphine_north": (651757.0, 6862030.0, 0.0, 36.1, ("0000000245184839",)),
    "dauphine_south": (651757.0, 6862030.0, 0.0, 36.1, ("0000000245184848", "0000000245184847"))}

PLACES.update({k: (*STREET_AXES, z, ()) for k, z in zip(BLOCKS, (33.2, 33.25, 33.25, 33.3, 33.4, 33.5, 33.55, 33.6, 33.9, 33.9, 34.1))})
PLACES.update({k: (650702.2, 6863101.9, 55.8, 32.95, ()) for k in CASTIGLIONE})


def build(name, homes, survey, part=None):
    return PA.placed(PLACES[name], globals()[name], [] if name in STRIPS else homes, survey, part)
