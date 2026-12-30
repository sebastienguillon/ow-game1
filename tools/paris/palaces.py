"""The palaces of Paris, for bake.py: the Institut under its dome, the Luxembourg, the Palais-Royal with the arcades
round its garden, the round corn exchange with the column beside it, the Palais Garnier, the town hall with its bell tower next to
Saint-Germain-l'Auxerrois, the fountain of the Place Saint-Sulpice and the two entrances to the Place des Vosges.

The ground plans are those of the survey, the heights those of the laser scan. The fronts are drawn with the tools of
louvre.py: bays, floors and orders in the known proportions. Local coordinates (m): x to the east, y to the north.
"""
import numpy as np
import shapely
from shapely.geometry import LineString, Point, Polygon, box
from shapely.geometry.polygon import orient

import figures
import louvre as LV
from ground import BRETONVILLIERS, FOUNTAIN
from churches import GOLD, SLATE, between, column, pediment, plane, rotate_plan, round_top
from churches_west import order, tower
from notre_dame import DARK, GLASS, IRON, LEAD, STONE, UP, WOOD, Frame, Model, disc, rose, wall

VERDIGRIS = 17             # copper roofs
FLAT = []                    # a roof without a slope

LV.STYLES.update({
    "opera": dict(pitch=5.1, floors=[(.84, 5.7, "arch", None, 1, 2.4), (10.4, 5.85, "flat", None, 1, 2.64), (18.2, 2.8, "flat", None, 1, 1.87)],
        order=[(9.2, 21.75, .88, .43, 0)], ledges=[(0, .66, .32), (8.4, .82, .64), (21.9, 1.85, .91)], rail=None),
    # The wings of the Institut that open towards the river, and the square pavilions at their ends.
    "institut": dict(pitch=3.8, floors=[(.9, 4.9, "arch", None, 1, 1.9), (8.5, 3.5, "flat", "flat", 1, 1.4)],
        order=[(.5, 6.4, .7, .25, 0), (7.6, 12.8, .62, .28, 0)], ledges=[(.0, .5, .2), (6.6, .8, .5), (12.9, 1.6, .8)], rail=14.5),
    "institut_end": dict(pitch=4.9, floors=[(.9, 5.2, "arch", "", 1, 2.1), (8.6, 4.0, "flat", "both", 1, 1.7)],
        order=[(.5, 14.0, 1.15, .45, 0)], ledges=[(.0, .5, .2), (14.1, .5, .3), (15.0, 1.6, .95)], rail=None),
    # The Luxembourg: every pillar is wrapped in bands of stone.
    "lux": dict(pitch=5.0, floors=[(.7, 4.7, "arch", "", 1, 1.9), (8.2, 4.1, "flat", "gable", 1, 1.7), (14.6, 3.2, "flat", "flat", 1, 1.5)],
        order=[(.3, 6.4, .62, .3, 1), (7.5, 13.0, .58, .28, 1), (14.0, 18.6, .52, .25, 1)], ledges=[(.0, .4, .2), (6.5, .8, .55), (13.1, .7, .5), (18.8, 1.4, .8)], rail=None, bands=1),
    "lux_low": dict(pitch=5.0, floors=[(.7, 4.7, "arch", "", 1, 1.9), (8.2, 4.1, "flat", "gable", 1, 1.7)],
        order=[(.3, 6.4, .62, .3, 1), (7.5, 13.0, .58, .28, 1)], ledges=[(.0, .4, .2), (6.5, .8, .55)], rail=.1, bands=1),
    "royal": dict(pitch=4.6, floors=[(.6, 4.6, "arch", "", 1, 1.9), (7.6, 4.0, "flat", "both", 1, 1.6), (13.1, 1.9, "flat", "", 1, 1.4)],
        order=[(6.8, 15.0, .85, .35, 0)], ledges=[(.0, .5, .2), (5.9, .7, .45), (15.1, 1.5, .85)], rail=None),
    # The houses round the garden of the Palais-Royal, all alike: arches, and flat pillars as high as the house.
    "garden": dict(pitch=3.95, floors=[(6.9, 3.5, "flat", "flat", 1, 1.45), (12.0, 1.8, "flat", "", 1, 1.45)],
        order=[(.2, 14.4, .7, .28, 0)], ledges=[(14.5, 1.5, .75)], rail=16.0),
    "shops": dict(pitch=3.95, floors=[(.5, 4.0, "flat", None, 1, 2.5)], order=[], ledges=[(4.9, .5, .1)], rail=None),
    "bare": dict(pitch=3.95, floors=[], order=[], ledges=[(5.0, .4, .05)], rail=None),
    "exchange": dict(pitch=5.2, floors=[(1.0, 5.2, "arch", "", 1, 2.3), (9.0, 4.0, "arch", "", 1, 2.0)],
        order=[(.6, 14.0, .8, .3, 0)], ledges=[(.0, .6, .2), (7.4, .5, .25), (14.2, 1.8, .9)], rail=16.0),
    "town_hall": dict(pitch=4.6, floors=[(.9, 4.4, "arch", "", 1, 1.8), (7.4, 3.6, "arch", "gable", 1, 1.6), (13.0, 2.4, "flat", "flat", 1, 1.5)],
        order=[(.4, 6.0, .6, .22, 0), (6.9, 12.0, .55, .22, 0)], ledges=[(.0, .5, .2), (6.1, .6, .4), (12.2, .5, .35), (15.9, 1.5, .8)], rail=17.4)})


# --- What they share --------------------------------------------------------------------------------

def house(m, parts):
    """Walls and roofs of a building made of parts. Each: ground plan, height of its walls, roof (steps of louvre.roof, FLAT, or None
    for none), and style(middle of a wall, its direction, whether it is in a court), which gives a kind of front or None."""
    parts = [(shapely.union_all([q for q in shapely.get_parts(g) if q.geom_type == "Polygon" and q.area > 12]), *rest) for g, *rest in parts]
    ground = [shapely.prepared.prep(g.buffer(.08)) for g, *_ in parts]

    def beside(q, i):
        return next((j for j, g in enumerate(ground) if j != i and g.contains(Point(q))), -1)
    for i, (shape, top, steps, style) in enumerate(parts):
        for g in shapely.get_parts(shape):
            if g.geom_type != "Polygon" or g.area < 4:
                continue
            g = orient(g.simplify(.45), 1.0)
            for r, line in enumerate((g.exterior, *g.interiors)):
                c = np.array(line.coords)
                for a, b in zip(c[:-1], c[1:]):
                    l = np.hypot(*(b - a))
                    if l < .3:
                        continue
                    d = (b - a) / l
                    n = np.array([d[1], -d[0]])
                    t = np.linspace(0, l, max(int(l), 1) * 2 + 1)
                    near = [beside(a + d * (q0 + q1) / 2 + n * .5, i) for q0, q1 in zip(t[:-1], t[1:])]
                    start = 0
                    for k in range(1, len(near) + 1):
                        if k < len(near) and (near[k] == near[start] or t[k] - t[start] < 1.2 or l - t[k] < 1.2):
                            continue
                        p, q, j = a + d * t[start], a + d * t[k], near[start]
                        start = k
                        if j < 0:
                            kind = style((p + q) / 2, n, r > 0)
                            if kind:
                                LV.front(m, p, q, kind, top, luck=len(m.p))
                                if LV.STYLES[kind].get("bands"):
                                    bands(m, p, q, kind, top)
                        elif parts[j][1] < top - 5 and style((p + q) / 2, n, r > 0):
                            LV.front(m, p, q, style((p + q) / 2, n, r > 0), top, low=parts[j][1] - .5, luck=len(m.p))
                        elif parts[j][1] < top - .6:
                            F, w = between(p, q)
                            wall(m, F, 0, box(-w / 2, parts[j][1] - 1, w / 2, top), [], .3)
                            m.ledge(F, -w / 2, w / 2, top - 1.0, 1.0, 0, .5)
        if steps is not None:
            if steps:
                LV.roof(m, shape, steps, top)
            else:
                LV.flat(m, shape, top)


def bands(m, a, b, name, top):
    """Rings of rough stone round the pillars of a front that louvre.front has drawn."""
    s = LV.STYLES[name]
    F, l = between(a, b)
    n = max(int(round(l / s["pitch"])), 1) if l > 2.6 else 0
    for y0, y1, w, out, two in s["order"]:
        if y1 > top - .5 or not n:
            continue
        for i in range(n + 1):
            x = min(max(-l / 2 + i * l / n, -l / 2 + w / 2), l / 2 - w / 2)
            wide = w * 1.4 if two and 0 < i < n else w / 2
            for y in np.arange(y0 + .9, y1 - 1.0, 1.15):
                m.block(F, max(x - wide - .06, -l / 2), min(x + wide + .06, l / 2), y, y + .55, 0, out + .09)


def dome(m, at, r, y0, high, ribs=16, finish=SLATE, end=78, sides=32, rib=LEAD):
    """A round roof; its ribs run up to where a lantern stands. Returns the radius and the height there."""
    t = np.radians(np.linspace(0, end, 10))
    line = np.column_stack([r * np.cos(t), y0 + high * np.sin(t)])
    m.lathe(at, [tuple(q) for q in line], sides, finish)
    along(m, at, line, ribs, .28, .16, rib)
    return line[-1]


def along(m, at, line, n, half, out, finish, turn=0.0):
    """n ribs on a round roof. line: its outline (radius, height)."""
    at = np.array(at, float)
    for a in np.arange(n) * 2 * np.pi / n + turn:
        e, s = np.array([np.cos(a), np.sin(a), 0]), np.array([-np.sin(a), np.cos(a), 0]) * half
        p = at + e * line[:, :1] + UP * line[:, 1:]
        d = np.gradient(line, axis=0)
        up = e * d[:, 1:] - UP * d[:, :1]
        up /= np.linalg.norm(up, axis=1)[:, None]
        q = p + up * out
        m.quads(np.stack([q[:-1] - s, q[:-1] + s, q[1:] + s, q[1:] - s], axis=1), up[:-1], finish)
        for k in (-1, 1):
            m.quads(np.stack([p[:-1] + s * k, q[:-1] + s * k, q[1:] + s * k, p[1:] + s * k], axis=1), np.tile(s * k / half, (len(p) - 1, 1)), finish)


def drum(m, at, r, y0, y1, n, w, high, turn=0.0):
    """The round wall under a dome: windows, and pillars between them."""
    at = np.array(at, float)
    m.lathe(at, [(r + .3, y0), (r + .3, y0 + .8), (r, y0 + .9), (r, y1 - 1.3), (r + .25, y1 - 1.2), (r + .85, y1 - .5), (r + .85, y1 - .1), (r + .1, y1)], 32)
    for i in range(n):
        for a, kind in ((i * 2 * np.pi / n + turn, 0), ((i + .5) * 2 * np.pi / n + turn, 1)):
            e = np.array([np.cos(a), np.sin(a), 0])
            F = Frame(at + e * r * .992, e)
            if kind:
                LV.pilaster(m, F, 0, min(.8, r * .12), y0 + .9, y1 - 1.2, .3)
            else:
                q = round_top(w, high, 0, y0 + 1.3)
                m.relief(F, q, 0, .05, GLASS)
                m.relief(F, q.buffer(.2).difference(q), 0, .22)


def lantern(m, at, r, y, high, finish=LEAD, ball=GOLD):
    """The little tower on a dome."""
    m.lathe(at, [(r * 1.35, y - .6), (r * 1.35, y), (r, y + .2), (r, y + high * .55), (r * 1.3, y + high * .6), (r * 1.3, y + high * .64), (r * .95, y + high * .72), (r * .4, y + high * .84), (.12, y + high * .9), (.06, y + high * 1.1)], 12, finish)
    for a in np.arange(6) * np.pi / 3:
        e = np.array([np.cos(a), np.sin(a), 0])
        m.relief(Frame(np.array(at, float) + e * r * .97, e), round_top(r * .55, high * .42, 0, y + .5, 3), 0, .05, DARK)
    m.buds(np.array(at, float) + UP * (y + high * .92), (.3, .3, .3), ball)


def cut(whole, *corners):
    """A piece of a ground plan."""
    return whole.intersection(Polygon(corners))


def less(whole, pieces):
    return whole.difference(shapely.union_all(pieces).buffer(.02, join_style="mitre"))


def stands(F, x0, x1, z0, z1):
    """What a piece of wall covers of the ground."""
    return Polygon(F.at(np.array([[x0, 0], [x1, 0], [x1, 0], [x0, 0]]), np.array([z1, z1, z0, z0]))[:, :2]).buffer(0)


# --- The Institut -------------------------------------------------------------------------------------

def institut(m, s):
    whole = shapely.union_all(list(s.values())).buffer(.05)
    ahead, right = np.array([.34, .94]) / np.hypot(.34, .94), np.array([.94, -.34]) / np.hypot(.34, .94)
    door, top = np.array([355.9, 1132.2]), np.array([351.6, 1117.6])
    ends = [cut(whole, (303.1, 1178.8), (322.2, 1172.2), (315.2, 1152.1), (296.2, 1158.7)), cut(whole, (426, 1135.9), (407, 1142.5), (400.1, 1122.4), (419.1, 1115.8))]
    chapel = cut(whole, *(door + right * u + ahead * v for u, v in ((-8.8, 6), (8.8, 6), (8.8, -27), (-8.8, -27))))
    chapel = chapel.difference(Polygon([door + right * u + ahead * v for u, v in ((-12, 9), (12, 9), (12, -.2), (-12, -.2))]))
    front = lambda mid, n, court: None if court else "institut" if (mid - top) @ ahead > -3 and n @ ahead > -.75 else "plain"
    house(m, [(ends[0], 16.6, [(.7, 17.2), (4.5, 21.2), (7.5, 22.4)], lambda *_: "institut_end"), (ends[1], 16.6, [(.7, 17.2), (4.5, 21.2), (7.5, 22.4)], lambda *_: "institut_end"),
        (chapel, 17.0, FLAT, lambda mid, n, court: "plain" if n @ ahead < .7 else None),
        (less(whole, [*ends, chapel, Polygon([door + right * u + ahead * v for u, v in ((-8.8, 9), (8.8, 9), (8.8, -1), (-8.8, -1))])]), 14.5, [(.8, 15.4), (4.5, 18.2)], lambda mid, n, court: "plain" if court else front(mid, n, court))])
    # The way in: columns in pairs, and a gable.
    F = Frame((*door, 0), (*ahead, 0))
    gate = round_top(3.0, 6.4)
    m.relief(F, gate, -.7, -.65, WOOD, sides=False)
    holes = [gate] + [LV.opening(m, F, x, 1.7, (8.8, 3.8, "arch", "gable", 1), 0) for x in (-7.4, 0, 7.4)] + [LV.opening(m, F, x, 1.6, (1.0, 4.6, "arch", "", 1), 0) for x in (-7.6, 7.6)]
    wall(m, F, 0, box(-8.8, -1.5, 8.8, 17.0), holes, .7)
    for e in (-1, 1):
        m.block(F, e * 4.3 - 2.5, e * 4.3 + 2.5, -1.5, .9, 0, 2.4)
    order(m, F, (-6.0, -2.7, 2.7, 6.0), .9, 11.6, .68, 1.3, -6.9, 6.9, 2.6, .8)
    pediment(m, F, 0, 15.2, 7.6, 3.6, 2.2, 2.4)
    m.ledge(F, -8.8, 8.8, 15.2, 1.8, 0, .8)
    LV.balustrade(m, F, -8.8, 8.8, 17.0, 1.4)
    # The dome.
    at = np.array([*top, 0.0])
    m.lathe(at, [(10.2, 13.5), (10.2, 18.0), (9.6, 18.2)], 32)
    drum(m, at, 9.2, 17.6, 24.2, 12, 1.9, 3.9, np.arctan2(*ahead[::-1]))
    r, y = dome(m, at, 9.0, 24.2, 9.4, 16, SLATE, 76)
    m.lathe(at, [(r + .5, y - .3), (r + .5, y + .5), (r - .2, y + .6)], 16, GOLD)
    lantern(m, at, 1.5, y + .8, 6.0)
    return whole


# --- The Luxembourg --------------------------------------------------------------------------------------

def luxembourg(m, s):
    main, entry = s["0000000241937839"].buffer(.05), s["0000000241937840"]
    walls = lambda mid, n, court: "plain" if court else "lux"
    squares = [cut(main, *q) for q in (((323.2, 138), (324.4, 158.2), (345.1, 157.3), (344.1, 137)), ((392.4, 134.9), (393.4, 155.4), (413.7, 154.4), (412.8, 134)), ((321.7, 108), (322.9, 128.6), (342.2, 127.7), (341.2, 107.2)),
        ((391.2, 105), (392.2, 125.4), (412.2, 124.6), (411.4, 104.2)), ((321, 75.9), (322.2, 97.9), (342, 97), (341, 75.9)), ((389.8, 72.8), (390.8, 94.9), (410.9, 94.2), (410.1, 72.8)))]
    corners = [cut(main, *q) for q in (((327, 210.9), (327.9, 226.6), (342.9, 225.6), (342.1, 210.3)), ((400.8, 207.2), (401.6, 222.4), (416.9, 221.9), (416.1, 206.6)))]
    wings = [cut(main, *q) for q in (((327.5, 157.9), (330, 211), (342.2, 210.3), (339.6, 157.5)), ((398.3, 155), (401, 207.2), (411.2, 206.6), (408.5, 154.5)))]
    link = less(main.intersection(box(290, 205, 327.7, 230)), corners + wings)
    middle = Polygon([(359.4, 83.0), (360.2, 99), (372.4, 98.5), (371.8, 82.5)]).intersection(main.union(box(361, 83.4, 370.5, 90)))
    low = less(main.intersection(box(335, 80, 395, 97.6)), squares + [middle])
    body = less(main, squares + corners + wings + [link, middle, low])
    tall = [(.7, 22.2), (5.6, 29.4), (7.2, 30.8)]
    house(m, [*((g, 21.5, tall, walls) for g in squares), *((g, 17.2, [(.7, 17.9), (4.6, 25.0), (6.0, 26.6)], walls) for g in corners), *((g, 15.0, [(.6, 15.6), (4.6, 20.8)], walls) for g in wings),
        (link, 13.6, [(.6, 14.0), (4.5, 16.4)], walls), (middle, 21.5, [(.6, 22.2), (4.4, 29.6), (5.4, 30.6)], walls), (low, 16.2, FLAT, lambda *_: "lux_low"), (body, 20.2, [(.7, 20.9), (6.5, 26.0), (9.0, 27.0)], walls)])
    # The way in from the Rue de Tournon: a square tower with a dome between two terraces.
    c, half = np.array([372.4, 213.1]), 6.5
    ahead, right = np.array([.045, .999]), np.array([.999, -.045])
    base = Polygon([c + right * u * half + ahead * v * 5.6 for u, v in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
    sides = [s[k].buffer(.05).difference(base) for k in ("0000000241937837", "0000000241937838")]
    house(m, [(base, 14.2, FLAT, lambda mid, n, court: None if abs(n @ ahead) > .8 else "lux_low"), *((g, 8.0, FLAT, lambda *_: "lux_low") for g in sides)])
    for k in (1, -1):
        F = Frame((*(c + ahead * k * 5.6), 0), (*(ahead * k), 0))
        gate = round_top(3.4, 5.6)
        m.relief(F, gate, -.8, -.75, WOOD, sides=False)
        wall(m, F, 0, box(-half, -1.5, half, 14.2), [gate, LV.opening(m, F, 0, 2.0, (8.0, 4.2, "arch", "gable", 1), 0)], .8)
        for y, high in ((.4, 5.8), (7.6, 5.2)):
            order(m, F, (-5.6, -3.4, 3.4, 5.6), y, high, .48, .55, -half, half, 1.2, .5)
            for x in (-5.6, -3.4, 3.4, 5.6):
                for q in np.arange(y + 1.2, y + high - 1.2, 1.15):
                    m.block(F, x - .58, x + .58, q, q + .5, 0, 1.12)
        LV.balustrade(m, F, -half, half, 14.2, 1.2)
    at = np.array([*c, 0.0])
    drum(m, at, 5.2, 14.2, 19.6, 8, 1.3, 2.9, np.arctan2(*ahead[::-1]))
    r, y = dome(m, at, 5.1, 19.6, 5.2, 8, SLATE, 74, 24)
    lantern(m, at, .9, y + .3, 4.0, STONE, LEAD)
    return shapely.union_all([main, entry.union(base), *sides])


# --- The Palais-Royal -----------------------------------------------------------------------------------------

GARDEN = ("0000000245185412", "0000000245185413", "0000000245185414", "0000000245185417", "0000000245185419", "0000000245182209"), ("0000000245185410", "0000000245185411", "0000000245185415", "0000000245185416", "0000000245185418",
    "0000000245185420", "0000000245185421", "0000000245185422", "0000000245185423")


def royal(m, s):
    main = s["0000000245185223"].buffer(.05)
    solid = main.buffer(-1.9, join_style="mitre").buffer(1.9, join_style="mitre", mitre_limit=2).intersection(main)
    hall = Polygon([(336, 1853), (405, 1828.5), (409, 1840), (343, 1864)])                    # the survey draws its edge as a wall
    thin = shapely.union_all([g for g in shapely.get_parts(less(main, [solid, hall])) if g.area > 25])
    ends = [Polygon([(329.4, 1897), (310.4, 1842.8), (332.4, 1835), (349.2, 1881.6), (339.8, 1885), (342, 1892.3)]), Polygon([(413.4, 1854.1), (435.8, 1846.2), (440.1, 1857.6), (427.7, 1862), (425.7, 1856.8), (415.6, 1860.2)])]
    walls = lambda mid, n, court: "royal"
    strips, outer = [], []
    for ids, side in zip(GARDEN, (np.array([.94, -.343]), np.array([-.94, .343]))):
        side = side / np.hypot(*side)
        g = shapely.union_all([s[k].buffer(.06, join_style="mitre") for k in ids if k in s])
        g = max(shapely.get_parts(g), key=lambda q: q.area).simplify(.4)
        c = np.array(g.exterior.coords)
        d = np.array([-side[1], side[0]])                # with the garden on its right
        c = c[(c @ side) > (c @ side).max() - 3.0]
        a, b = c[(c @ d).argmin()], c[(c @ d).argmax()]
        strips.append((g, a, b, side, d))
    parts = [(solid, 16.6, [(.6, 17.2), (4.0, 20.6), (7.0, 22.2)], walls), (thin, 6.4, FLAT, walls)]
    parts += [(g, 16.6, [(.6, 17.2), (4.0, 20.4), (6.5, 21.4)], walls) for g in ends]
    deep, open_ = 3.7, []
    for g, a, b, side, d in strips:
        walk = Polygon([a - d * 2, b + d * 2, b + d * 2 - side * deep, a - d * 2 - side * deep])
        parts.append((g, 16.0, [(1.0, 17.4), (3.2, 19.8), (6.0, 20.8)], lambda mid, n, court, side=side: None if n @ side > .9 else "royal"))
        open_.append(walk)
        F, l = between(a, b)
        n = int(round(l / 3.95))
        step = l / n
        gates = [(F.at([-l / 2 + (i + .5) * step, 0], 0)[:2], 2.5, 6.1) for i in range(n)]
        LV.front(m, a, b, "garden", 16.0, gates)
        LV.front(m, b - side * .7, a - side * .7, "bare", 5.4, [((q - side * .7), w, high) for q, w, high in gates])
        LV.front(m, a - side * deep, b - side * deep, "shops", 5.4)
        for y in (5.4,):
            m.quads([F.at(np.array([[-l / 2, y], [l / 2, y], [l / 2, y], [-l / 2, y]]), np.array([-deep, -deep, -.3, -.3]))], [-UP], STONE)
    house(m, parts)
    # A gable over the middle of the front on the square.
    F = Frame((365.6, 1773.3, 0), (-.342, -.94, 0))
    order(m, F, (-6.9, -4.4, 4.4, 6.9, -1.6, 1.6), 6.6, 8.2, .52, .8, -7.8, 7.8, 1.9, .7)
    m.block(F, -7.8, 7.8, -1.5, .4, 0, 1.6)
    for x in (-6.9, -4.4, -1.6, 1.6, 4.4, 6.9):
        column(m, F.at([x, .4], .8), .55, 5.4)
    m.block(F, -7.8, 7.8, 5.8, 6.6, 0, 1.6)
    pediment(m, F, 0, 16.7, 8.2, 3.8, 1.5, 3.0)
    # Two halls of columns between the court and the garden.
    piers = []
    for a, b, wide in (((343.2, 1858.2), (405.8, 1836.1), 7.0), ((414.6, 1860.3), (349.8, 1883.2), 7.6)):
        F, l = between(a, b)
        n = int(round(l / 3.6))
        for z in (-.55, -2.5, 2.5 - wide, .55 - wide):
            for i in range(n + 1):
                x = -l / 2 + .5 + i * (l - 1) / n
                m.lathe(F.at([x, 0], z), [(.56, -.6), (.56, .25), (.42, .3), (.42, 1.6), (.35, 4.5), (.44, 4.6), (.52, 4.85), (.52, 5.0)], 10)
                piers.append(stands(F, x - .45, x + .45, z - .45, z + .45))
        for k, z in ((1, 0), (-1, -wide)):
            G = Frame(F.at([0, 0], z), F.n * k)
            m.relief(G, box(-l / 2, 5.0, l / 2, 6.5), -.9, 0, back=True)
            m.ledge(G, -l / 2, l / 2, 6.0, .5, 0, .45)
            LV.balustrade(m, G, -l / 2, l / 2, 6.5, 1.1, 0, 3.6)
        q = F.at(np.array([[-l / 2, 5.6], [l / 2, 5.6], [l / 2, 5.6], [-l / 2, 5.6]]), np.array([0, 0, -wide, -wide]))
        m.quads([q, q + UP * .9], [-UP, UP], STONE)
    ground = [solid, thin, *ends]
    for (g, a, b, side, d), walk in zip(strips, open_):
        F, l = between(a, b)
        n = int(round(l / 3.95))
        ground.append(g.difference(walk))
        piers += [stands(F, max(-l / 2 + i * l / n - .7, -l / 2), min(-l / 2 + i * l / n + .7, l / 2), -.7, 0) for i in range(n + 1)]
    return shapely.union_all(ground + piers)


# --- The corn exchange -------------------------------------------------------------------------------------------

def exchange(m, s):
    c, r = np.array([787.5, 1731.9]), 33.2
    ahead = np.array([-.948, .318])
    turn = np.arctan2(ahead[1], ahead[0]) + np.pi / 40
    round_ = Polygon([c + r * np.array([np.cos(a), np.sin(a)]) for a in turn + np.arange(40) * np.pi / 20])
    side = np.array([-ahead[1], ahead[0]])
    block = Polygon([c + ahead * u + side * v for u, v in ((29, -7.6), (37.4, -7.6), (37.4, 7.6), (29, 7.6))])
    house(m, [(round_.difference(block), 16.0, None, lambda mid, n, court: "exchange" if np.hypot(*(mid - c)) > 31 else None), (block, 18.2, FLAT, lambda mid, n, court: None if n @ ahead > .9 else "royal" if n @ ahead > -.5 else None)])
    at = np.array([*c, 0.0])
    m.lathe(at, [(33.2, 16.0), (32.4, 16.8), (27.0, 19.1), (21.0, 17.9), (19.8, 17.9)], 40, LEAD)
    m.lathe(at, [(19.8, 17.0), (19.8, 20.2), (20.4, 20.4), (20.4, 21.0), (19.4, 21.1)], 40)
    line = np.array([(19.4, 21.0), (18.4, 23.0), (17.0, 25.3), (15.0, 28.0), (12.0, 30.4), (9.0, 32.2), (6.0, 33.9)])
    m.lathe(at, [tuple(q) for q in line[:4]], 40, LEAD)
    m.lathe(at, [tuple(q) for q in line[3:]], 40, GLASS)
    along(m, at, line, 40, .13, .2, LEAD)
    for q in line[3:]:
        m.lathe(at, [(q[0] + .2, q[1] - .15), (q[0] + .25, q[1] + .1), (q[0], q[1] + .22)], 40, LEAD)
    m.lathe(at, [(6.3, 33.7), (6.3, 34.3), (3.0, 35.4), (.1, 36.4)], 24, LEAD)
    # The way in, with four columns and carved figures over a gable.
    F = Frame((*(c + ahead * 37.4), 0), (*ahead, 0))
    gate = round_top(3.6, 7.0)
    m.relief(F, gate, -.8, -.75, WOOD, sides=False)
    wall(m, F, 0, box(-7.6, -1.5, 7.6, 18.2), [gate, *[LV.opening(m, F, x, 1.6, (1.2, 4.6, "arch", "", 1), 0) for x in (-5.0, 5.0)], *[LV.opening(m, F, x, 1.7, (9.2, 3.8, "arch", "", 1), 0) for x in (-5.0, 0, 5.0)]], .8)
    order(m, F, (-6.8, -2.9, 2.9, 6.8), .5, 13.2, .7, 1.0, -7.6, 7.6, 3.0, .9)
    m.block(F, -7.6, 7.6, -1.5, .5, 0, 2.0)
    pediment(m, F, 0, 16.7, 8.0, 4.4, 1.6, 2.6)
    for x, y in ((-2.4, 19.6), (0, 21.0), (2.4, 19.6)):
        m.statue(F, x, y - .4, .8, 2.6)
    # The column of the queen's astrologer, older than all the rest.
    o = np.array([797.9, 1698.0, 0])
    G = Frame(o, (.3, -.954, 0))
    m.block(G, -2.2, 2.2, -1.5, 2.6, -2.2, 2.2)
    m.lathe(o, [(2.1, 2.6), (2.1, 3.0), (1.65, 3.4), (1.6, 10), (1.38, 25.6), (1.6, 25.8), (1.6, 26.1), (1.95, 26.6)], 18, STONE, True)
    m.block(G, -2.1, 2.1, 26.6, 27.4, -2.1, 2.1)
    for a in np.arange(6) * np.pi / 3:
        e = np.array([np.cos(a), np.sin(a), 0])
        m.lathe(o + e * 1.2, [(.07, 27.4), (.07, 29.8)], 4, IRON)
        m.quads([[o + e * 1.2 + UP * 29.8, o + e * 1.14 + UP * 29.8, o + e * .1 + UP * 31.0, o + e * .1 + UP * 31.12]], [np.array([-e[1], e[0], 0])], IRON)
    m.lathe(o, [(1.3, 29.7), (1.3, 29.9), (1.2, 29.9)], 12, IRON)
    return shapely.union_all([round_, block, Point(*o[:2]).buffer(2.2, quad_segs=2)])


# --- The town hall and its bell tower -----------------------------------------------------------------------------------

def town_hall(m, s):
    body = shapely.union_all([s[k].buffer(.06, join_style="mitre") for k in ("0000000253248245", "0000000245185615")])
    ahead = np.array([-.891, .454])
    c = np.array([662.8, 1427.8])
    house(m, [(body, 17.4, [(.7, 18.2), (4.0, 20.6), (7.0, 21.4)], lambda mid, n, court: "plain" if court else "town_hall")])
    F = Frame((*(c + ahead * .25), 0), (*ahead, 0))
    eye = disc(0, 13.6, 2.9, 10)
    m.relief(F, eye.difference(rose(0, 13.6, 2.85)), .1, .3)
    m.relief(F, eye, .02, .06, GLASS)
    m.relief(F, disc(0, 13.6, 3.3, 10).difference(eye), 0, .55)
    m.relief(F, Polygon([(-5.6, 9.0), (5.6, 9.0), (5.6, 18.4), (0, 25.4), (-5.6, 18.4)]).difference(eye), -3.0, .3)
    for e in (-1, 1):
        a, b = np.array([e * 5.9, 18.4]), np.array([0, 25.8])
        m.relief(F, Polygon([a, b, b - [0, .9], a - [0, .9]]).buffer(0), -.2, .7)
        m.block(F, e * 5.9 - .5, e * 5.9 + .5, 0, 19.4, 0, .9)
        m.pinnacle(F.at([e * 5.9, 19.2], .4), 1.0, 4.4)
    for k in (-1, 1):
        q = np.array([F.at([k * 5.9, 18.3], .2), F.at([0, 25.4], .2), F.at([0, 25.4], -9.0), F.at([k * 5.9, 18.3], -9.0)])
        plane(m, q if k < 0 else q[::-1], SLATE)
    # Its porch: five open arches under a balustrade.
    w, deep = 10.6, 4.9
    P = F.moved(z=deep)
    arches = [round_top(3.2, 5.8, x, 0, 6) for x in (-8.2, -4.1, 0, 4.1, 8.2)]
    sheet = box(-w, -1.5, w, 8.2).difference(shapely.union_all(arches))
    m.relief(P, sheet, -.8, 0, back=True)
    for q in arches:
        m.relief(P, q.buffer(.25).difference(q).intersection(box(-14, .6, 14, 20)), 0, .16)
    for x in (-10.2, -6.15, -2.05, 2.05, 6.15, 10.2):
        LV.pilaster(m, P, x, .55, 0, 6.9, .25)
    m.ledge(P, -w, w, 7.2, 1.0, 0, .5)
    LV.balustrade(m, P, -w, w, 8.2, 1.1)
    ground = []
    for e in (-1, 1):
        G = Frame(F.at([e * w, 0], deep / 2), F.r * e)
        q = round_top(2.8, 5.8)
        m.relief(G, box(-deep / 2, -1.5, deep / 2, 8.2).difference(q), -.6, 0, back=True)
        m.ledge(G, -deep / 2, deep / 2, 7.2, 1.0, 0, .5)
        ground += [stands(G, -deep / 2, -1.4, -.6, 0), stands(G, 1.4, deep / 2, -.6, 0)]
    for y, n in ((7.0, -UP), (8.2, UP)):
        m.quads([F.at(np.array([[-w, y], [w, y], [w, y], [-w, y]]), np.array([0, 0, deep, deep]))], [n], STONE if y < 8 else LEAD)
    ground += [stands(P, x - .45, x + .45, -.8, 0) for x in (-10.2, -6.15, -2.05, 2.05, 6.15, 10.2)]
    return shapely.union_all([body, *ground])


def bell_tower(m, s):
    """Local coordinates: u to the front, v to its left, like the churches."""
    from notre_dame import pointed
    r = 3.7
    lights = lambda k: [pointed(1.1, 3.4, 4.8, x, 18.6) for x in (-1.3, 1.3)] + ([pointed(1.5, 3.0, 4.4, 0, 9.6)] if k != 2 else [])

    def dress(T, w, k):
        for e in (-1, 1):
            m.block(T, e * w - .75, e * w + .75, -1.5, 17.0, -.5, .9)
            m.strip(T, e * w - .75, e * w + .75, [(.9, 17.0), (.45, 18.4)])
            m.pinnacle(T.at([e * (w - .1), 26.8], -.1), 1.2, 6.0)
        m.rail(T, -w, w, 26.6, 1.1, .2)
        q = pointed(2.4, 3.2, 5.0)
        m.relief(T, q, 0, .05, WOOD)
        m.relief(T, q.buffer(.4).difference(q).intersection(box(-3, 0, 3, 8)), 0, .4)
    tower(m, 0, 0, r, -1.5, 26.6, lights, ((8.0, .5, .3), (16.6, .6, .35), (25.6, 1.0, .6)), .5, .2, dress)
    LV.flat(m, box(-r, -r, r, r), 26.6)
    # Eight sides on top, open for the bells.
    a = np.pi / 8
    m.lathe((0, 0, 0), [(3.2, 26.6), (3.2, 34.6), (3.6, 35.0), (3.6, 35.6), (3.0, 35.8)], 8, STONE, True, a)
    for i in range(8):
        n = np.array([np.cos(i * np.pi / 4), np.sin(i * np.pi / 4), 0])
        F = Frame(n * 3.2 * np.cos(a), n)
        q = pointed(1.2, 4.6, 6.0, 0, 27.8)
        m.relief(F, q, 0, .05, DARK)
        m.relief(F, q.buffer(.22).difference(q), 0, .28)
        m.pinnacle((*(np.array([np.cos(i * np.pi / 4 + a), np.sin(i * np.pi / 4 + a)]) * 3.3), 35.5), .6, 2.8)
    m.lathe((0, 0, 0), [(2.9, 35.7), (.1, 38.6)], 8, LEAD, True, a)
    return box(-r - .9, -r - .9, r + .9, r + .9)


# --- The fountain of the Place Saint-Sulpice --------------------------------------------------------------------------

def lion(m, F, y):
    """Sitting upright, looking along F."""
    turned = lambda x, y_, z, profile, wide: m.lathe(F.at([x, y + y_], z), profile, 10, STONE, False, 0.0, wide, F.n)
    turned(0, 0, -.55, [(.42, 0), (.50, .2), (.50, .5), (.40, .85), (.1, 1.1)], (1.0, 1.25))                   # haunches
    turned(0, 0, .05, [(.30, 0), (.36, .5), (.40, .95), (.34, 1.3), (.2, 1.5)], (1.0, 1.05))                    # chest
    turned(0, 1.05, .15, [(.25, 0), (.46, .2), (.50, .5), (.42, .8), (.2, .98), (0, 1.02)], (1.0, .9))          # mane
    turned(0, 1.32, .42, [(.12, 0), (.28, .1), (.31, .32), (.24, .5), (0, .6)], (.9, .9))                       # face
    turned(0, 1.34, .66, [(.08, 0), (.17, .06), (.18, .2), (.1, .3), (0, .31)], (1.0, 1.1))                     # muzzle
    for x in (-.3, .3):
        turned(x, 1.82, .2, [(.12, 0), (.1, .12), (0, .22)], (1.0, .6))                                         # ears
    for x in (-.24, .24):
        turned(x, 0, .5, [(.17, 0), (.17, .14), (.11, .2), (.12, .7), (.17, 1.1)], (1.0, 1.0))                  # front legs
        m.block(F, x - .13, x + .13, y, y + .16, .5, .85)
        turned(x * 1.9, 0, -.35, [(.2, 0), (.24, .3), (.05, .7)], (.8, 1.9))                                    # hind legs


def fountain(m, s):
    turn = np.pi / 8
    for r, y0, y1 in ((11.4, -.6, .95), (7.6, .4, 2.3), (4.7, 1.8, 3.7)):
        m.lathe((0, 0, 0), [(r, y0), (r, y0 + .5), (r - .25, y0 + .6), (r - .25, y1 - .35), (r + .1, y1 - .2), (r + .1, y1), (r - .7, y1), (r - .7, y1 - .3)], 8, STONE, True, turn)
        LV.flat(m, Polygon([((r - .7) * np.cos(a), (r - .7) * np.sin(a)) for a in np.arange(8) * np.pi / 4 + turn]), y1 - .25, GLASS)
    # Four bishops in their niches, back to back.
    h = 2.35
    for k in range(4):
        n = np.array([np.cos(k * np.pi / 2), np.sin(k * np.pi / 2), 0])
        F = Frame(n * h, n)
        niche = round_top(2.3, 4.3, 0, 4.6)
        wall(m, F, 0, box(-h, 3.4, h, 9.6), [niche], 1.0)
        m.relief(F, niche, -1.0, -.95, sides=False)
        m.block(F, -1.0, 1.0, 4.2, 5.0, -.6, .7)
        m.statue(F, 0, 5.0, -.25, 3.0)
        for x in (-1.95, 1.95):
            LV.pilaster(m, F, x, .55, 3.6, 8.9, .3)
        m.ledge(F, -h - .2, h + .2, 9.0, .6, 0, .45)
        pediment(m, F, 0, 9.6, h + .3, 1.2, .3, 1.2)
        q = np.array([[*(n[:2] * h + np.array([-n[1], n[0]]) * h * e), 9.8] for e in (-1, 1)])
        p = np.array([[*(n[:2] * .5 + np.array([-n[1], n[0]]) * .5 * e), 12.2] for e in (1, -1)])
        plane(m, np.vstack([q, p]), STONE)
        # A vase on each side, a lion on each corner.
        m.lathe(n * 6.0, [(.7, 2.0), (.5, 2.6), (.3, 2.9), (.9, 3.6), (1.0, 4.0), (.8, 4.1)], 10)
        d = np.array([np.cos(k * np.pi / 2 + np.pi / 4), np.sin(k * np.pi / 2 + np.pi / 4), 0])
        G = Frame(d * 8.9, d)
        m.block(G, -.6, .6, .6, 2.0, -1.4, 1.0)
        lion(m, G, 2.0)
    m.lathe((0, 0, 0), [(.55, 12.1), (.55, 12.5), (.2, 12.7), (.35, 13.1), (.05, 13.6)], 10)
    return Polygon([(11.4 * np.cos(a), 11.4 * np.sin(a)) for a in np.arange(8) * np.pi / 4 + turn])


# --- Rue de Bretonvilliers: the pavilion over the street ---------------------------------------------------

def pavilion(m, width, deep, eave, ridge, finish=LV.CLAY):
    """Local x runs through the gate towards the square. Only the jambs stand on the ground.
    The houses on both sides of the cut in ground.with_passages keep their own walls and roofs."""
    r, half, spring = width / 2 - .16, width / 2 + .76, 3.0
    gate = round_top(2 * r, spring + r + 1.5, 0, -1.5, 10)
    front = Frame((deep, 0, 0), (1, 0, 0))
    # One continuous stone vault, with a projecting ring of wedge-shaped stones at either end.
    m.relief(front, box(-half, -1, half, 6.8).difference(gate), -2 * deep, 0, back=True)
    for sign in (-1, 1):
        F = Frame((sign * deep, 0, 0), (sign, 0, 0))
        for i in range(19):
            a, b = np.pi * i / 19 + .004, np.pi * (i + 1) / 19 - .004
            outer = r + (.75 if i == 9 else .46)
            stone = Polygon([(s * np.cos(t), spring + s * np.sin(t)) for s, t in ((r, a), (outer, a), (outer, b), (r, b))])
            m.relief(F, stone, 0, .35 if i == 9 else .19)
        for side in (-1, 1):
            x = side * (half + r) / 2
            for y in np.arange(0, spring, .5):
                m.block(F, x - .45, x + .45, y, y + .47, 0, .28 if y in (0, 2.5) else .16)
            # Alternating long and short quoins in the red brick.
            for j, y in enumerate(np.arange(6.8, eave - .55, .55)):
                a, b = sorted((side * half, side * (half - (.42 if j % 2 else .65))))
                m.block(F, a, b, y, y + .53, 0, .11)
        holes = [LV.opening(m, F, x, 1.4 if x == 0 else 1.18, floor, 0)
                 for x in (-2.32, 0, 2.32) for floor in ((7.7, 3.0, "flat", "flat", 1), (12.2, 2.6, "flat", "", 1))]
        wall(m, F, 0, box(-half, 6.8, half, eave), holes, .4, finish)
        for y, high, out in ((6.72, .5, .42), (11.46, .28, .23), (eave - .65, .65, .52)):
            m.ledge(F, -half, half, y, high, 0, out)
        LV.dormer(m, F, 0, eave + .1, 1, .05)
        G = Frame((0, sign * half, 0), (0, sign, 0))
        m.relief(G, box(-deep, 6.8, deep, eave), -.4, 0, LV.CLAY, sides=False)
        m.ledge(G, -deep, deep, eave - .65, .65, 0, .52)

    # The long slopes face the street and the garden. Lead ridge with a finial at each end.
    for sign in (-1, 1):
        x, y = sign * (deep + .45), sign * (half + .45)
        plane(m, [(x, -abs(y), eave), (x, abs(y), eave), (0, 2.6, ridge), (0, -2.6, ridge)], SLATE)
        plane(m, [(-abs(x), y, eave), (abs(x), y, eave), (0, sign * 2.6, ridge)], SLATE)
        m.lathe((0, sign * 2.5, ridge), [(.18, -.4), (.18, .2), (.09, .3), (.16, .5), (.08, .68), (.01, 1.12)], 8, LEAD)
    m.relief(Frame((0, 0, 0), (1, 0, 0)), box(-2.6, ridge - .18, 2.6, ridge + .1), -.12, .12, LEAD, back=True)
    return shapely.union_all([box(-deep, r, deep, half), box(-deep, -half, deep, -r)])


def bretonvilliers(m, s):
    return pavilion(m, BRETONVILLIERS[2], 3.8, 15.8, 21.3, STONE)


# --- Palais Garnier ----------------------------------------------------------------------------------

def loggia(m, F, half, bays, end):
    """The five arches of the central loggia or one of the projecting bays at its ends."""
    import towers as TW                                       # (it needs this module itself)
    # The imposts carry both the arcade and the paired columns of the upper storey.
    back = 4.2 - F.o[1]
    piers = np.array([bays[0] - 3.35, *(bays + 3.35)])
    arches = [round_top(4.0, 12.35, x, -4.0, 6) for x in bays]
    m.relief(F, box(-half, -3.2, half, 9.8).difference(shapely.union_all(arches)), -back, 0)
    # Recessed doors, visible through the open arches.
    m.block(F, -half, half, -3.2, 9.8, -back - .3, -back)
    for x, arch in zip(bays, arches):
        m.relief(F, arch, -back, .03 - back, WOOD, sides=False)
        for dx in (-.96, .96):
            m.block(F, x + dx - .83, x + dx + .83, 2.45, 6.05, .03 - back, .09 - back, GLASS)
        m.relief(F, arch.buffer(.34, join_style="mitre").difference(arch), 0, .23)
        m.block(F, x - .35, x + .35, 8.15, 8.96, 0, .47)
    for i, x in enumerate(piers):
        m.block(F, x - .98, x + .98, -3.2, 2.15, 0, .54)
        m.ledge(F, x - 1.1, x + 1.1, 2.13, .32, .3, .46)
        if end:                                              # Instrumental Music, Poetry, Lyric Drama, and Carpeaux' Dance
            on = Model()
            TW.group(on, F, 0, 0, "dance" if F.at([x, 0], 0)[0] > 0 and i == 0 else ("poetry", "music")[i % 2])
            foot = F.at([0, 0], 0.0)
            for p, n, f in zip(on.p, on.n, on.f):
                m.add((p - foot) * .36 + F.at([x, 2.42], .1), n, f[0])
        else:
            m.statue(F, x, 2.4, .45, 3.86)
        m.relief(F, disc(x, 7.63, .82, 3), 0, .23)
        m.buds(F.at([x, 7.6], .28), (.58, .38, .72))
    m.ledge(F, -half, half, 9.0, .84, 0, 1.0)

    # Seven gilt busts of composers in round niches between the columns.
    for x in bays:
        m.block(F, x - 1.94, x + 1.94, 10.1, 17.1, -2.52, -2.45, GLASS)
        for y in (12.7, 15.4):
            m.block(F, x - 1.94, x + 1.94, y, y + .14, -2.45, -2.28, WOOD)
        m.block(F, x - .09, x + .09, 10.1, 17.1, -2.45, -2.28, WOOD)
        for side in (-1, 1):
            m.lathe(F.at([x + side * 2.0, 9.77], -1.7), [(.36, 0), (.36, .44), (.23, .6), (.21, 6.45), (.41, 6.93)], 8, LV.CLAY)
        m.block(F, x - 2.3, x + 2.3, 16.65, 17.3, -2.5, -1.34)
        eye = disc(x, 18.62, 1.22)
        m.relief(F, eye, -2.5, -2.42, DARK, sides=False)
        m.relief(F, disc(x, 18.62, 1.48).difference(eye), -2.5, -1.62)
        m.lathe(F.at([x, 17.35], -1.8), [(.43, 0), (.32, .29), (.68, .69), (.25, .97), (.38, 1.36), (.22, 1.79), (0, 1.84)], 8, GOLD)
    LV.balustrade(m, F, -half, half, 9.77, 1.12, .48, 6.7)
    for x in piers:
        for dx in (-.68, .68):
            at = F.at([x + dx, 9.8], -.13)
            m.lathe(at, [(.68, 0), (.68, .47), (.49, .6), (.42, 9.42), (.67, 10.20), (.72, 10.43)], 8)
            m.buds(at + UP * 9.93 + F.n * .54, (.47, .24, .45))
    m.block(F, -half, half, 9.8, 20.25, -back - 1.1, -2.5)
    m.block(F, -half, half, 20.23, 28.1, -back - .3, .5)
    m.ledge(F, -half, half, 20.21, .64, .5, .47)
    m.ledge(F, -half, half, 22.0, 1.1, .5, .94)
    m.ledge(F, -half, half, 27.1, 1.06, .5, .94)
    m.buds_along(F.at([-half, 22.4], 1.04), F.at([half, 22.4], 1.04), .77, (.18, .24, .24))
    for x in piers:
        m.buds(F.at([[x - .6, 24.7], [x, 25.3], [x + .6, 24.7]], .62), (.59, .54, 1.0))
    if not end:
        for x in bays:
            for a in np.linspace(-1.3, 1.3, 8):
                m.buds(F.at([x + 2.28 * np.sin(a), 25.86 - 1.48 * np.cos(a)], .55), (.42, .24, .34), GOLD)
        return
    # Curved pediment over the outer arch, and a gilded winged group on the skyline.
    a = np.linspace(-5.3, 5.3, 21)
    crest = Polygon(zip(a, 26.65 - .115 * a * a))
    m.relief(F, crest, .49, .96)
    m.relief(F, crest.difference(crest.buffer(-.38)), .95, 1.32)
    m.block(F, -2.05, 2.05, 28.1, 30.65, -5.9, -1.4)
    m.ledge(F, -2.25, 2.25, 30.0, .66, -1.41, .5)
    figures.put(m, F, "victory", 0, 30.67, -3.4, 5.0, GOLD, version="light")                           # Harmony on the left, Poetry on the right, each with two spirits
    for sign in (-1, 1):
        figures.put(m, F, "seated_gown" if sign < 0 else "seated_nude", sign * 1.45, 30.66, -3.0, 2.9, GOLD, turn=sign * 30, flip=sign < 0, version="light")


def opera(m, s):
    """Local origin on the Place de l'Opéra, halfway between the two end pavilions."""
    whole = shapely.union_all(list(s.values()))
    south = Frame((0, 0, 0), (0, -1, 0))
    # The loggia is set back 2.1 m between the pavilions. Keep its arches open down to the paving.
    plan = [box(-28, 4.2, 28, 9.5)]
    for x, half, setback, bays in [(0, 17, 2.1, np.arange(-2, 3) * 6.7), (-22.5, 5.5, 0, np.array([0])), (22.5, 5.5, 0, np.array([0]))]:
        loggia(m, south.moved(x=x, z=-setback), half, bays, x != 0)
        jambs = box(x - half, setback - .34, x + half, 4.3)
        plan.append(jambs.difference(shapely.union_all([box(c - 2, -1, c + 2, 5) for c in bays + x])))
    for sign in (-1, 1):
        for x, depth in ((28, 9.5), (17, 4.7)):
            F = Frame((sign * x, 0, 0), (sign if x == 28 else -sign, 0, 0))
            lo, hi = sorted((0, F.r[1] * depth))
            m.block(F, lo, hi, -3, 28.1, -.34, 0)
            if x == 28:
                c = (lo + hi) / 2
                m.relief(F, round_top(4.3, 8.82, c, -.6), 0, .08, WOOD, sides=False)
                m.block(F, c - 1.65, c + 1.65, 10.1, 17.12, 0, .08, GLASS)
                for dx in (-2.4, 2.4):
                    LV.pilaster(m, F, c + dx, .93, 9.85, 20.25, .48)
            for y in (9.0, 22.0, 27.1):
                m.ledge(F, lo, hi, y, .94, 0, .75)

    # The lower side galleries and the service quarters at the rear.
    wings = box(-34, 9.5, 34, 128).union(whole.intersection(box(-30, 125, 30, 150)).simplify(.55))
    wings = wings.union(box(-45.4, 53, 45.4, 84.2))
    house(m, [(wings, 23.8, [(1.4, 26.2), (3.7, 26.5)], lambda c, n, court: "opera" if c[1] > 10 else None)])
    plan.append(wings)
    for sign in (-1, 1):
        LV.front(m, (sign * 31 - 3, 9.5), (sign * 31 + 3, 9.5), "opera", 23.8)
        # East and west rotundas stand out from the wings below their own small copper domes.
        at = np.array([sign * 42.0, 68.6, 0])
        plan.append(Point(*at[:2]).buffer(8.15, quad_segs=7))
        m.lathe(at, [(8.15, -3), (8.15, 23.8), (8.58, 24.3), (8.58, 24.68), (7.94, 25)], 28)
        for a in np.linspace(-1.35, 1.35, 7):
            n = np.array([sign * np.cos(a), np.sin(a), 0])
            G = Frame(at + n * 8.13, n)
            LV.pilaster(m, G, 1.8, .57, 8.6, 22.7, .36)
            for y in (1, 10, 17.1):
                m.relief(G, round_top(1.93, 4.8, 0, y), -.08, .08, GLASS, sides=False)
        r, y = dome(m, at, 8.0, 25, 7.3, 8, VERDIGRIS, 76, 20, LV.BRONZE)
        lantern(m, at, r, y, 4, VERDIGRIS)

    # Grand foyer and the glazed roof over the stairs.
    m.relief(south, box(-27.9, 25.7, 27.9, 28.1), -83, -4.4, back=True)
    LV.roof(m, box(-27.9, 1.5, 27.9, 83), [(1.92, 30.4), (6.2, 30.9)], 28.1)
    for sign in (-1, 1):
        plane(m, [(sign * 17, 24, 31.0), (sign * 17, 51, 31.0), (0, 49, 34.35), (0, 28, 34.35)], LEAD)
        eave, peak = (24, 28) if sign < 0 else (51, 49)
        plane(m, [(-17, eave, 31), (17, eave, 31), (0, peak, 34.35)], LEAD)
        for y in (31, 37, 43):
            plane(m, [(sign * x, y + k, 34.43 - x * .197) for x, k in ((3, 0), (11, 0), (11, 2.3), (3, 2.3))], GLASS)

    def medallion(F, x, y):
        m.relief(F, disc(x, y, 1.62, 3), -.02, .12, sides=False)
        m.relief(F, disc(x, y, 1.29, 3), .12, .19, LV.BRONZE, sides=False)
        m.buds(F.at([x, y], .19), (.55, .44, .86), GOLD)

    # Ribbed dome over the auditorium, with a roundel on each face of its drum.
    at = (0, 68.7, 0)
    m.lathe(at, [(16.9, 29.5), (16.9, 39.6), (17.7, 40.1), (17.7, 40.8), (17.0, 41.1)], 40)
    for a in np.arange(20) * np.pi / 10:
        normal = np.array([np.sin(a), -np.cos(a), 0])
        G = Frame(at + normal * 16.9, normal)
        m.block(G, 2.21, 2.98, 31.3, 39.85, -.48, .18)
        medallion(G, 0, 35.86)
    r, y = dome(m, at, 17.2, 41.1, 7.36, 20, VERDIGRIS, 75, 40, LV.BRONZE)
    lantern(m, at, r, y, 8.1, VERDIGRIS)

    # The tall stage house has a gabled metal roof. Apollo holds the lyre on its front ridge.
    gable = Polygon([(-28, 25), (-28, 48.6), (0, 62.4), (28, 48.6), (28, 25)])
    m.relief(south, gable, -120, -83, back=True)
    for sign in (-1, 1):
        plane(m, [(0, 82.4, 62.95), (0, 120.7, 62.95), (sign * 28.7, 120.7, 48.8), (sign * 28.7, 82.4, 48.8)], LEAD)
        for k in (89, 100, 111):
            for i in range(3):
                plane(m, [(sign * x, k + u, 63.04 - .493 * x) for x, u in ((6, i * 1.5), (21, i * 1.5), (21, i * 1.5 + .93), (6, i * 1.5 + .93))], SLATE)
        G = Frame((sign * 28, 101.5, 0), (sign, 0, 0))
        for x in range(-15, 16, 5):
            LV.pilaster(m, G, x, .82, 27.2, 47.7, .43)
            for y in (30, 37, 43):
                m.block(G, x - 1, x + 1, y, y + 3.1, -.1, .11, GLASS)
        m.ledge(G, -19, 19, 47.3, 1.3, 0, .68)
    for sign in (-1, 1):
        G = Frame((0, 120 if sign > 0 else 83, 0), (0, sign, 0))
        m.ledge(G, -28, 28, 46.5, 1.22, 0, .8)
        m.ledge(G, -28, 28, 37.55, .58, 0, .38)
        for side in (-1, 1):
            m.buds_along(G.at([0, 60.2], .16), G.at([side * 26, 47.4], .16), 1.2, (.8, .36, .55))
            for x in range(9, 26, 4):
                medallion(G, x * side, 44.18)
                m.block(G, x * side - .38, x * side + .38, 38.3, 41.98, -.02, .13, GLASS)
    # The rear gable, with its tall arched window and a pair of obelisks.
    north = Frame((0, 120, 0), (0, 1, 0))
    eye = round_top(11.9, 13.45, 0, 40.1, 8)
    m.relief(north, eye, -.1, .12, GLASS, sides=False)
    m.relief(north, eye.buffer(.86, join_style="mitre").difference(eye), 0, .73)
    m.block(north, -6.1, 6.1, 45.38, 46.62, .08, .54)
    for side in (-1, 1):
        m.block(north, side * 2 - .35, side * 2 + .35, 40, 53.42, .08, .47)
        m.lathe((side * 27, 119, 0), [(1.88, 47.4), (1.88, 49.15), (1.21, 49.74), (.42, 56.8), (0, 57.4)], 4, STONE, True, np.pi / 4)
    crown = gable.difference(gable.buffer(-1.24, join_style="mitre")).intersection(box(-30, 48.7, 30, 64))
    m.relief(south, crown, -120.35, -82.6, back=True)
    m.block(south, -2.24, 2.24, 61.2, 63.68, -87.4, -82.2)
    F = south.moved(z=-84.7)
    figures.put(m, F, "atlas", 0, 63.68, 0, 5.3, LV.BRONZE, version="light")                            # Millet's Apollo, who lifts the lyre between Poetry and Music
    for sign in (-1, 1):
        figures.put(m, F, "seated_gown", 1.75 * sign, 63.68, .25, 4.0, LV.BRONZE, turn=sign * 35, flip=sign < 0, version="light")
        G = south.moved(x=sign * 26.4, z=-85.5)                                                         # Lequesne's Fame, who holds Pegasus back
        m.block(G, -1.7, 1.7, 47.2, 49.0, -2.0, 1.6)
        figures.put(m, G, "horse_rear", sign * .4, 49.0, -.3, 2.9, LV.BRONZE, turn=sign * 60, version="light")
        figures.put(m, G, "victory", -sign * .9, 49.0, .5, 2.7, LV.BRONZE, turn=sign * 20, version="light")
    lyre = disc(0, 70.34, 1.35).difference(disc(0, 70.34, .94)).difference(box(-.75, 70.78, .75, 72.0))
    m.relief(F, lyre, .07, .42, GOLD, back=True)
    return shapely.union_all(plan)


# What is paved besides the ground plans, in the coordinates of the survey.
PAVED = {"royal": [Polygon([(c[0] + 651000.0, c[1] + 6861000.0) for c in ((343.2, 1858.2), (405.8, 1836.1), (414.6, 1860.3), (349.8, 1883.2))]).buffer(1.0, join_style="mitre")]}


# --- Where they stand ---------------------------------------------------------------------------------------------------

CORNER = (651000.0, 6861000.0)
#       origin (Lambert 93), direction of its front if it has coordinates of its own, level of the ground (m above the sea), its ground plans in the survey
PLACES = {
    "opera": (650999.65, 6863692.8, 15, 35.5, ("0000000245200051", "0000000253245869", "0000000253245873", "0000000253247655")),
    "institut": (*CORNER, 0, 33.6, ("0000000253248237", "0000000253245367")),
    "luxembourg": (*CORNER, 0, 41.7, ("0000000241937839", "0000000241937840", "0000000241937837", "0000000241937838")),
    "royal": (*CORNER, 0, 33.9, ("0000000245185223", "0000002007520021", *GARDEN[0], *GARDEN[1])),
    "exchange": (*CORNER, 0, 35.6, ("0000000000161034", "0000000000161035")),
    "town_hall": (*CORNER, 0, 34.8, ("0000000253248245", "0000000245185615", "0000000253248244")),
    "bell_tower": (651648.0, 6862400.0, 163.4, 34.8, ("0000000253248241",)),
    "fountain": (*FOUNTAIN.centroid.coords[0], 6.0, 35.3, ()),
    # Midpoints of the stretches of Rue de Birague and Rue de Béarn below the roofs.
    "bretonvilliers": (652962.75, 6861394.57, 63.53, 33.85, ())}


def build(name, homes, survey):
    """The same as churches_west.build, but the ground plan is what stands on the ground: one can walk under arches."""
    return placed(PLACES[name], globals()[name], homes, survey)


def placed(place, make, homes, survey, part=0):
    x, y, angle, ground, names = place
    o, a = np.array([x, y]), np.radians(angle)
    turn = np.array([[np.cos(a), np.sin(a)], [-np.sin(a), np.cos(a)]])
    mine = {k: survey[k] for k in names if k in survey}
    zone = shapely.union_all(list(mine.values())) if mine else Point(0, 0)
    gone = [i for i, (g, _) in enumerate(homes) if g.distance(zone) < 1 and g.intersection(zone).area > .5 * g.area]
    m = Model()
    m.part = part
    plan = make(m, {k: shapely.transform(g, lambda q: rotate_plan(q - o, turn)).buffer(0) for k, g in mine.items()})
    there = shapely.transform(plan, lambda q: rotate_plan(q, turn.T) + o)
    gone += [i for i, (g, _) in enumerate(homes) if i not in gone and g.intersects(there) and g.intersection(there).area > .5 * g.area]      # statues and fountains, for example
    p, n, f = (np.concatenate(q) for q in (m.p, m.n, m.f))
    ok = np.linalg.norm(np.cross(p[:, 1] - p[:, 0], p[:, 2] - p[:, 0]), axis=1) > 1e-7
    t3 = np.array([[*turn[0], 0], [*turn[1], 0], [0, 0, 1]])
    return p[ok] @ t3 + [*o, ground], n[ok] @ t3, f[ok], there, gone
