"""Covered markets, mills, warehouses and works for bake.py: the markets Secrétan, Beauvau and de la Chapelle, the Grands Moulins and their hall for flour, the works that supplied the city with compressed air,
the Halle Freyssinet, the cold store, the warehouses on the Quai d'Austerlitz, and the glass houses on the reservoir of Montsouris.

Ground plans from the register, heights from the laser scan, fronts after photos. Local coordinates (m): u out of the front named in PLACES, v to the right of whoever looks at it.
The warehouses on the Quai d'Austerlitz stand here as they were before the green steel of 2008; no photo of that time shows them close by, so their front is a guess from their frame of concrete, which is still there.
"""
import numpy as np
import shapely
import shapely.affinity
from shapely.geometry import LineString, Point, Polygon, box

import fronts as FR
import high_rises as HR
import louvre as LV
import mansions as HM
import monuments_trades as MT
import palaces as PA
import pioneers as PN
from churches import BLUE, SLATE, TILE, between, plane
from churches_west import TRAVERTINE
from fronts import CREAM, letters, railing
from high_rises import Board, dressed, grid, luck, plate, pole, tower, under
from louvre import CLAY, PAINT
from mansions import mansard, whole_of
from monuments_east import BRICK
from monuments_south import CONCRETE
from monuments_west import PANE, shell
from notre_dame import DARK, GLASS, IRON, LEAD, STONE, UP, WOOD, Frame, orient
from palaces import FLAT
from pioneers import cut, hole
from towers import ALUMINIUM, BROWN, SMOKE

USES = (FR, HM, HR, MT, PN)
arr = lambda *q: np.array(q, float)
CANVAS, ROCK = 27, 28


def sides(u0, v0, u1, v1):
    """The four walls of a rectangle, each from its left to its right as one looks at it, beginning with the one that looks along u."""
    return [((u1, v0), (u1, v1)), ((u1, v1), (u0, v1)), ((u0, v1), (u0, v0)), ((u0, v0), (u1, v0))]


def slopes(m, outer, y0, inner, y1, finish, ribs=0.0, bar=LEAD):
    """A roof from one rectangle (u0, v0, u1, v1) up to a smaller one, with seams every `ribs` metres."""
    o, i = (arr((q[2], q[1]), (q[2], q[3]), (q[0], q[3]), (q[0], q[1])) for q in (outer, inner))
    for k in range(4):
        a, b, c, d = o[k], o[(k + 1) % 4], i[(k + 1) % 4], i[k]
        plane(m, [(*a, y0), (*b, y0), (*c, y1), (*d, y1)] if np.hypot(*(c - d)) > .05 else [(*a, y0), (*b, y0), (*c, y1)], finish)
        if ribs:
            l, e = np.hypot(*(b - a)), (b - a) / np.hypot(*(b - a))
            t = np.arange(ribs, l - ribs * .5, ribs)
            lo, hi = np.dot(d - a, e), np.dot(c - a, e)
            s = np.clip(np.minimum(t / max(lo, .01), (l - t) / max(l - hi, .01)), 0, 1)
            deep = float(e[0] * (d - a)[1] - e[1] * (d - a)[0])
            p = np.column_stack([a + e * t[:, None], np.full(len(t), y0 + .04)])
            q = np.column_stack([a + e * t[:, None] + arr(-e[1], e[0]) * (deep * s)[:, None], y0 + (y1 - y0) * s + .04])
            MT.bars(m, p, q, .035, bar)


def lantern(m, u0, v0, u1, v1, y0, y1, frame, step=2.4, glass=SMOKE, slats=4, over=.8, edge=.22):
    """Upright walls of slats or glass on a roof, with posts, and the thin edge of the next roof over them."""
    for a, b in sides(u0, v0, u1, v1):
        F, l = between(a, b)
        B = Board(m, F)
        B.flat(-l / 2, l / 2, y0, y1, 0, glass)
        n = max(int(round(l / step)), 1)
        x = np.linspace(-l / 2, l / 2, n + 1)
        B.bar(x - .07, x + .07, y0, y1, 0, .12, frame, caps=False)
        if slats:
            y = np.linspace(y0, y1, slats + 2)[1:-1]
            B.flat(-l / 2, l / 2, y - .05, y + .05, .06, frame)
    if over:
        plate(m, box(u0 - over, v0 - over, u1 + over, v1 + over).difference(box(u0 + .3, v0 + .3, u1 - .3, v1 - .3)), y1 - edge, y1, frame)


def vault(m, F, half, l0, l1, y0, rise, finish, n=10, x=0.0, z0=None):
    """A barrel along the board's normal: from z = l0 to l1, 2 * half wide, `rise` high above y0. finish: one, or a function of (0 to 1 across)."""
    t = np.linspace(0, np.pi, n + 1)
    r = (half ** 2 + rise ** 2) / (2 * rise)                                             # a segment of a circle
    a = np.linspace(-1, 1, n + 1) * np.arcsin(min(half / r, 1)) if rise < half else t - np.pi / 2
    px, py = x + r * np.sin(a), y0 + rise - r + r * np.cos(a)
    for k in range(n):
        f = finish((k + .5) / n) if callable(finish) else finish
        q = F.at(arr((px[k], py[k]), (px[k + 1], py[k + 1]), (px[k + 1], py[k + 1]), (px[k], py[k])), arr(l1, l1, l0, l0))
        w = [F.r * np.sin(e) + UP * np.cos(e) for e in (a[k], a[k + 1])]
        m.quads(q[None], np.array([[w[0], w[1], w[1], w[0]]]), f)
    return Polygon([*np.column_stack([px, py]), (px[-1], y0 - .01), (px[0], y0 - .01)]).buffer(0)


# --- Markets ------------------------------------------------------------------------------------------------------------------------------------------

def secretan(m, plans):
    """Marché Secrétan, 1868, by Baltard's pupils: a hall of iron with arches of glass above a low wall, and two lanterns one on the other. u to Avenue Secrétan."""
    eave, W = 8.6, 18.55
    for i, (a, b) in enumerate(sides(-49.3, -W, 0, W)):
        F, l = between(a, b)
        n = 7 if i % 2 == 0 else 9
        x = -l / 2 + np.arange(n + 1) * l / n
        doors = (0, 1, 2, 3, 4, 5, 6) if i == 0 else (3,) if i == 2 else (4,)
        for k in range(n):
            MT.iron_bay(m, F, x[k], x[k + 1], eave, 3.0, 3.45, 8.05, MT.GATE_GREEN, CREAM if i else MT.GATE_GREEN, door=k in doors)
            if not i and k in (1, 3, 5):                                                  # awnings of canvas over the doors to the avenue
                m.relief(F, box(x[k] + .5, 2.75, x[k + 1] - .5, 2.95), 0, 1.6, CANVAS)
            if i:
                m.block(F, x[k], x[k + 1], -1.5, 1.0, 0, .1, STONE)
        for q in x:
            MT.iron_post(m, F, float(np.clip(q, -l / 2 + .2, l / 2 - .2)), eave, MT.GATE_GREEN)
        m.ledge(F, -l / 2 - .2, l / 2 + .2, eave - .25, .45, 0, .6, MT.GATE_GREEN)
    slopes(m, (-49.9, -W - .6, .6, W + .6), 8.85, (-38.2, -8.4, -10.8, 8.4), 11.4, LEAD, 1.8)
    lantern(m, -38.2, -8.4, -10.8, 8.4, 11.2, 13.6, MT.GATE_GREEN)
    slopes(m, (-39.0, -9.2, -10.0, 9.2), 13.6, (-34.6, -4.6, -14.4, 4.6), 15.1, LEAD, 1.8)
    lantern(m, -34.6, -4.6, -14.4, 4.6, 15.0, 16.5, MT.GATE_GREEN, slats=3)
    slopes(m, (-35.4, -5.4, -13.6, 5.4), 16.5, (-29.8, -.02, -19.2, .02), 17.9, LEAD, 1.8)
    return box(-49.3, -W, 0, W)


def aligre(m, plans):
    """Marché Beauvau, 1843, on the Place d'Aligre: walls of pale stone with gates, deep eaves of wood, and a hall with a wooden lantern over them. u to the square."""
    W = 25.0
    for i, (a, b) in enumerate(sides(-35.8, -W, 0, W)):
        F, l = between(a, b)
        n = 9 if i % 2 == 0 else 7
        x = -l / 2 + np.arange(n + 1) * l / n
        mid = (x[:-1] + x[1:]) / 2
        gates = (4, 1, 7) if i % 2 == 0 else (3,)
        H = [hole(mid[k], .1, 2.9, 3.9, "arch", "gate", .35, IRON) if k in gates else hole(mid[k], 2.4, 2.3, 1.5, "flat", "iron", .3, IRON) for k in range(n)]
        cut(m, F, [(box(-l / 2, -1.5, l / 2, 5.3), STONE)], H, .5)
        for q in x:
            m.block(F, max(q - .4, -l / 2), min(q + .4, l / 2), -1.5, 4.6, 0, .12, STONE)
        m.block(F, -l / 2, l / 2, -1.5, .7, 0, .16, STONE)
        m.ledge(F, -l / 2, l / 2, 4.6, .3, 0, .22, STONE)
        q = np.arange(-l / 2 - .6, l / 2 + .7, 1.0)                                       # rafters under the eaves
        Board(m, F).bar(q - .06, q + .06, 5.05, 5.22, -.1, .95, WOOD)
    slopes(m, (-36.9, -W - 1.1, 1.1, W + 1.1), 5.3, (-29.2, -18.4, -6.6, 18.4), 7.7, TILE, 0)
    plate(m, box(-36.9, -W - 1.1, 1.1, W + 1.1).difference(box(-35.5, -W + .3, -.3, W - .3)), 5.2, 5.3, WOOD)
    lantern(m, -29.2, -18.4, -6.6, 18.4, 7.4, 10.0, WOOD, 3.0, DARK, 7, .9)
    slopes(m, (-30.1, -19.3, -5.7, 19.3), 10.0, (-17.92, -7.5, -17.88, 7.5), 14.2, TILE)
    m.block(Frame((-17.9, 0, 0), (1, 0, 0)), -7.6, 7.6, 14.1, 14.35, -.14, .14, TILE)
    return box(-35.8, -W, 0, W)


def olive(m, plans):
    """Marché de la Chapelle, 1885: panels of red brick between iron posts, a frieze of scrolls, tall panes above it and a lantern of glass. u to Rue de l'Olive."""
    eave, W, iron = 6.2, 25.55, MT.GATE_GREEN
    for i, (a, b) in enumerate(sides(-29.8, -W, 0, W)):
        F, l = between(a, b)
        n = 10 if i % 2 == 0 else 6
        x = -l / 2 + np.arange(n + 1) * l / n
        doors = (2, 7) if i % 2 == 0 else (2, 3) if i == 3 else (3,)
        B = Board(m, F)
        for k in range(n):
            x0, x1 = x[k], x[k + 1]
            w = x1 - x0
            if k in doors:
                B.flat(x0, x1, -.5, 2.75, -.12, SMOKE)
                q = x0 + w * arr(.06, .3, .42, .58, .7, .94)
                B.bar(q - .05, q + .05, -.5, 2.75, -.12, .02, iron, caps=False)
                B.bar(x0 + w * .3, x0 + w * .7, 2.2, 2.32, -.12, .02, iron)
            else:
                m.relief(F, box(x0, .35, x1, 2.75), -.2, 0, BRICK)
                m.block(F, x0, x1, -1.5, .4, -.2, .1, STONE)
                B.bar(x0 + .2, x0 + .32, .4, 2.75, 0, .05, iron, caps=False)
                B.bar(x1 - .32, x1 - .2, .4, 2.75, 0, .05, iron, caps=False)
            B.bar(x0, x1, 2.7, 3.2, -.1, .06, iron, ends=False)
            q = np.arange(x0 + .5, x1 - .3, .52)                                          # scrolls
            m.buds(F.at(np.column_stack([q, np.full(len(q), 2.95)]), .06), .15, CREAM)
            B.flat(x0, x1, 3.2, 5.35, -.1, SMOKE)
            q = np.linspace(x0, x1, 9)[1:-1]
            B.flat(q - .03, q + .03, 3.2, 5.35, -.06, iron)
            B.bar(x0, x1, 5.3, 5.42, -.1, .05, iron, ends=False)
            B.flat(x0, x1, 5.4, 5.95, -.1, DARK)
            MT.VI.lattice(m, F, x0 + .25, x1 - .25, 5.44, 5.9, 5, .03, .03, iron, .0, True)
        for q in x:
            q = float(np.clip(q, -l / 2 + .22, l / 2 - .22))
            m.block(F, q - .22, q + .22, -1.5, .7, 0, .26, iron)
            for e in (-.11, .11):
                m.lathe(F.at([q + e, 0], .1), [(.085, .7), (.075, 5.9)], 6, iron)
        m.ledge(F, -l / 2 - .2, l / 2 + .2, 5.95, .3, 0, .5, iron)
        q = np.arange(-l / 2 + .4, l / 2, .85)
        B.bar(q - .06, q + .06, 5.5, 5.95, 0, .36, iron)
    slopes(m, (-30.4, -W - .6, .6, W + .6), 6.25, (-20.0, -14.6, -10.4, 14.6), 9.2, LEAD, 1.7)
    lantern(m, -20.0, -14.6, -10.4, 14.6, 9.1, 10.5, iron, 1.8, DARK, 4, .3, .15)
    slopes(m, (-20.3, -14.9, -10.1, 14.9), 10.5, (-15.22, -10.4, -15.18, 10.4), 12.4, SMOKE, 1.0, iron)
    return box(-29.8, -W, 0, W)


# --- The mills ----------------------------------------------------------------------------------------------------------------------------------------

MILL = dict(pitch=4.15, bays=None, rows=[dict(y=y, high=2.3, wide=1.15, twin=True, frame=0, fill="iron", deep=.3) for y in (1.2, 5.0, 8.8, 12.6, 16.4, 20.2)], order=[(-.5, 24.2, .85, .28, "strip")], ledges=[(4.2, .3, .3), (24.2, .55, .5)], finish=PAINT, trim=PAINT)
SEINE = dict(pitch=5.4, rows=[dict(y=1.0, high=2.9, wide=3.3, frame=0, fill="iron", deep=.4), dict(y=4.9, high=2.6, wide=3.3, frame=0, fill="iron", deep=.4), dict(y=8.4, high=2.6, wide=3.3, frame=0, fill="iron", deep=.4),
    dict(y=12.3, high=8.2, wide=3.4, top="arch", frame=0, fill="iron", deep=.5), dict(y=22.0, high=1.6, wide=3.0, frame=0, fill="iron", deep=.3)], order=[(-.5, 24.2, 1.15, .32, "strip")], ledges=[(4.1, .35, .3), (11.4, .3, .25), (24.2, .6, .6)], finish=PAINT, trim=PAINT)


def moulins(m, plans, site):
    """The Grands Moulins de Paris, 1921: silos and mills around a court, with steep roofs of slate, and a tower with a belvedere over the railway. u to the Seine."""
    whole = whole_of(plans, .3)
    east = whole.intersection(box(-17.45, -40, 1, 40))
    south = whole.intersection(box(-120, -40, -21.5, -10.4)).intersection(Polygon([(-103.3, -40), (0, -40), (0, 0), (-103.3, 0)]))
    south = orient(max(shapely.get_parts(south), key=lambda q: q.area), 1.0)
    keep = box(-111.0, -30.6, -101.8, -14.6)                                              # the tower
    north = whole.intersection(box(-78.2, 9.2, -27.8, 40))
    west = whole.intersection(Polygon([(-120, -10.4), (-77.3, -10.4), (-77.3, 9.2), (-78.2, 9.2), (-78.2, 40), (-120, 40)]))
    links = whole.difference(shapely.union_all([east, south, north, west, keep]).buffer(.05))
    roof = lambda top, ridge, half: [(.4, top + .3), (half, ridge)]
    low = dict(MILL, rows=MILL["rows"][:5], order=[(-.5, 18.9, .85, .28, "strip")], ledges=[(4.2, .3, .3), (17.0, .3, .25), (18.9, .55, .5)])

    def mill(s):
        def draw(a, b, over, top, n):
            FR.front(m, a, b, s, top, -1.5 if over is None else over, len(m.p))
        return draw
    shell(m, [(east, 24.8, roof(24.8, 31.9, 8.7), mill(SEINE)), (south.difference(keep), 24.8, roof(24.8, 33.5, 10.2), mill(MILL)), (north, 24.8, roof(24.8, 32.3, 8.5), mill(MILL)),
        (west, 19.6, FLAT, mill(low)), (links, 16.5, FLAT, mill(dict(low, rows=low["rows"][:4], order=(), ledges=[(16.2, .4, .3)]))),
        (keep, 33.0, FLAT, tower_front(m))])
    for s, (x0, x1, y0, half, ridge) in (("e", (-32, 27, 0, 8.7, 31.9)), ("s", (-101, -22, -20.8, 10.2, 33.5)), ("n", (-78, -28, 17.8, 8.5, 32.3))):      # rows of dormers and panes in the slates
        for way in (-1, 1):
            F = Frame((0, 0, 0), (way, 0, 0)) if s == "e" else Frame((0, 0, 0), (0, way, 0))
            c = (-8.7 if s == "e" else y0) * way
            q = np.arange(x0 + 7, x1 - 5, 4.15)
            for k in q:
                x = k if (F.r[0] + F.r[1]) > 0 else -k
                FR.dormer(m, F, x, 25.3, 1.3, 1.7, "zinc", z=c + half - 1.3, deep=2.4)
    # The name on the rounded end, in blue letters as on enamel.
    F, l = between((-81.2, 30.0), (-108.2, -7.0))
    B = Board(m, F)
    B.bar(-15.5, 15.5, 17.3, 18.9, 0, .34, PAINT)
    letters(m, F, "GRANDS MOULINS DE PARIS", 0, 17.6, 1.0, z=.34, out=.05, thick=.17, finish=BLUE, wide=1.25)
    # The belvedere on the tower: an open room under a dome of slate with four round dormers.
    top = box(-109.6, -26.3, -103.2, -18.9)
    room = dict(pitch=9, rows=[dict(y=34.6, high=3.4, wide=2.7, frame=.2, fill="iron")], order=[(33.0, 38.8, .7, .2, "strip")], ledges=[(38.8, .5, .5)], finish=PAINT, trim=PAINT)
    for a, b in sides(*top.bounds):
        F, l = FR.front(m, a, b, dict(room, bays=1), 39.2, 33.0)[:2]
        Q = shapely.union_all([box(-1.7, 39.2, 1.7, 41.0), Point(0, 41.0).buffer(1.7, quad_segs=5)])
        m.relief(F, Q.difference(Q.buffer(-.45)), -1.4, .1, PAINT)
        m.relief(F, Q.buffer(-.45), -.3, -.25, GLASS, sides=False)
    u, v = top.centroid.coords[0]
    a, b = 3.4, 3.9
    for (e0, y0), (e1, y1), f in (((1.0, 39.2), (.97, 40.6), SLATE), ((.97, 40.6), (.86, 42.2), SLATE), ((.86, 42.2), (.62, 43.5), SLATE), ((.62, 43.5), (.3, 44.1), LEAD), ((.3, 44.1), (.01, 44.3), LEAD)):
        slopes(m, (u - a * e0, v - b * e0, u + a * e0, v + b * e0), y0, (u - a * e1, v - b * e1, u + a * e1, v + b * e1), y1, f)
    m.lathe((u, v, 44.2), [(.12, 0), (.05, 2.4)], 6, IRON)
    return whole


def tower_front(m):
    def draw(a, b, over, top, n):
        l = float(np.hypot(*(b - a)))
        s = dict(bays=max(int(round(l / 3.1)), 1), rows=[dict(y=y, high=2.6, wide=1.5, frame=0, fill="iron", deep=.35) for y in (1.4, 5.3, 9.2, 13.1, 17.0, 20.9, 25.2)], order=[(-.5, 30.2, .7, .25, "strip")],
            ledges=[(4.4, .3, .3), (29.0, .35, .3), (32.5, .6, .6)], finish=PAINT, trim=PAINT)
        FR.front(m, a, b, s, top, -1.5 if over is None else over, 0)
    return draw


def farines(m, plans, site):
    """The hall for flour of 1950: 143 m of concrete frames, stores in three rows behind small panes, and a vault along its whole length. u to the Seine."""
    U0, U1, V0, V1 = -143.2, 0.0, -14.6, 11.4
    body = box(U0, V0, U1, V1)
    s = dict(storey=3.45, pitch=1.42, y=.75, high=1.95, holes=((0, 1.0),), deep=.32, wall=CONCRETE, glass=GLASS, bars=0, shade=.12, ground=3.9, foot=("pillars", .9, 5.7, CONCRETE), pier=(.7, .45, CONCRETE, 4), slab=(.4, .55, CONCRETE), head=.3, crown=(.35, .7, CONCRETE))
    shell(m, [(body, 17.7, FLAT, dressed(m, s))])
    F = Frame((U1, (V0 + V1) / 2, 0), (1, 0, 0))
    for a, b in sides(U0 + .8, V0 + 3.0, U1 - .8, V1 - 2.4):                                 # the storey that stands back, and the vault on it
        grid(m, arr(*a), arr(*b), 17.7, 19.9, dict(storey=2.2, pitch=2.85, y=.5, high=1.2, holes=((0, 2.2),), deep=.15, wall=CONCRETE, glass=GLASS, bars=2, ground=17.7, head=.1, crown=(.2, .3, CONCRETE)))
    q = vault(m, F, 10.4, U0 - U1 + .8, -.8, 19.9, 1.9, LEAD, 10, .3)
    for G, z in ((F, -.8), (Frame((U0, (V0 + V1) / 2, 0), (-1, 0, 0)), -.8)):
        m.relief(G, q if G is F else shapely.affinity.scale(q, -1, 1, origin=(0, 0)), z - .1, z, CONCRETE)
    for u in np.arange(-128, -10, 24.0):                                                    # skylights on the crown
        m.block(Frame((u, -1.3, 0), (0, 1, 0)), -4.5, 4.5, 21.5, 22.1, -2.2, 2.2, SMOKE)
    # Ramps and small balconies where the sacks came down.
    for v, way in ((V0, -1), (V1, 1)):
        G = Frame((U1 / 2 + U0 / 2, v, 0), (0, way, 0))
        plate(m, box(U0 + 3, min(v, v + way * 2.6), U1 - 3, max(v, v + way * 2.6)), 3.55, 3.85, CONCRETE)
        for x in np.arange(-60, 61, 24.0):
            m.block(G, x - 1.5, x + 1.5, 7.3, 8.4, 0, 1.5, BRICK if int(x) % 48 else CONCRETE)
    return body


# --- Compressed air -----------------------------------------------------------------------------------------------------------------------------------

def sudac(m, plans):
    """The works of 1890 that sent compressed air through the city's sewers until 1994: a hall of iron and red brick, its chimney, a lower hall beside it and the keeper's house. u to the quay."""
    W, L, EAVE, RIDGE, C = 7.65, 71.6, 19.7, 23.3, -8.4
    iron = CANVAS
    gable = Polygon([(-W, -1.5), (W, -1.5), (W, EAVE), (0, RIDGE), (-W, EAVE)])
    for u, way in ((0, 1), (-L, -1)):
        F = Frame((u, 0, 0), (way, 0, 0))
        B = Board(m, F)
        t = np.linspace(0, np.pi, 17)
        big = Polygon([(-5.7, 13.3), (5.7, 13.3), *np.column_stack([5.7 * np.cos(t), 15.6 + 4.3 * np.sin(t)])])
        H = [hole(x, 6.3, 3.4, 4.5, "flat", None) for x in (-3.8, 0, 3.8)] + [hole(x, 2.7, 3.2, 2.1, "flat", None) for x in (-3.8, 0, 3.8)]
        cut(m, F, [(gable, BRICK)], [*H, dict(hole(0, 13.3, 1, 1, "flat", None), shape=big)], .5)
        for q in (*[h["shape"] for h in H], big):
            m.relief(F, q, -.4, -.35, SMOKE if q is big else GLASS, sides=False)
            x0, y0, x1, y1 = q.bounds
            x = np.linspace(x0, x1, 11 if q is big else 5)[1:-1]
            top = [15.6 + 4.3 * np.sqrt(max(1 - (k / 5.7) ** 2, 0)) if q is big else y1 for k in x]
            FR.flat_quads(m, F, [(k - .05, y0, k + .05, e) for k, e in zip(x, top)], -.3, iron)
            FR.flat_quads(m, F, [(x0, k - .05, x1, k + .05) for k in np.arange(y0 + 1.5, 15.7 if q is big else y1 - .3, 1.5)], -.29, iron)
        m.relief(F, big.buffer(.4).difference(big).intersection(gable), 0, .22, iron)
        for x in (-W + .45, -1.9, 1.9, W - .45):                                           # posts, girders and the gable's rafters
            wide = .45 if abs(x) > 5 else .14
            B.bar(x - wide, x + wide, -1.5, 11.2 if abs(x) < 5 else EAVE, 0, .3 if abs(x) > 5 else .2, iron, caps=False)
        for y0, y1 in ((5.3, 5.95), (11.1, 11.3), (12.85, 13.05)):
            B.bar(-W, W, y0, y1, 0, .24, iron)
        MT.VI.lattice(m, F, -W + .9, W - .9, 5.35, 5.9, 14, .05, .04, CREAM, .3, True)
        B.bar(-W + .9, W - .9, 11.3, 12.85, 0, .12, CREAM)
        letters(m, F, "DISTRIBUTION D'AIR COMPRIME", 0, 11.75, .62, z=.12, out=.06, thick=.16, finish=IRON, wide=.86)
        for s in (-1, 1):
            m.relief(F, Polygon([(s * (W + .5), EAVE - .15), (s * (W + .5), EAVE + .35), (0, RIDGE + .35), (0, RIDGE - .25)]), 0, .6, iron)
    # The long sides: tapered frames of iron, brick between them, and an upper storey that hangs out.
    for v, way in ((W, 1), (-W, -1)):
        F = Frame((-L / 2, v, 0), (0, way, 0))
        B, n = Board(m, F), 12
        x = -L / 2 + np.arange(n + 1) * L / n
        mid = (x[:-1] + x[1:]) / 2
        H = [hole(c + e, 15.9, 1.5, 1.9, "flat", "iron", .2, CREAM) for c in mid for e in (-1.0, 1.0)]
        L_ = [hole(c, 3.0, 1.8, 1.9, "flat", "iron", .25, CREAM) for c in mid[::2]] + [hole(c, 9.4, 1.7, 1.6, "flat", "iron", .25, CREAM) for c in mid]
        L_ += [dict(hole(mid[k], -.2, 3.4, 4.2, "flat", "gate", .3, IRON)) for k in (5,)]
        cut(m, F, [(box(-L / 2, -1.5, L / 2, 14.0), BRICK)], [h for h in L_ if way > 0 or h["y"] > 7], .4)
        cut(m, F.moved(z=.9), [(box(-L / 2, 14.0, L / 2, EAVE), BRICK)], H, .4)
        plate(m, box(-L, min(v, v + way * .9), 0, max(v, v + way * .9)), 13.8, 14.0, iron)
        B.bar(-L / 2, L / 2, 13.75, 14.2, .5, 1.0, iron)
        B.bar(-L / 2, L / 2, 18.4, 18.6, .9, 1.0, CREAM)
        q = np.clip(x, -L / 2 + .25, L / 2 - .25)
        B.bar(q - .22, q + .22, -1.5, 14.0, 0, .5, iron, caps=False)
        B.bar(q - .16, q + .16, 14.0, EAVE, .9, 1.05, iron, caps=False)
        for k in q[1:-1]:                                                                 # brackets below the upper storey
            m.relief(Frame(F.at([k, 0], 0) * arr(1, 1, 0), F.r), Polygon([(0, 11.6), (0, 14.0), (-1.0, 14.0)]), -.06, .06, iron, back=True)
    FR.gable_roof(m, (-L - .6, 0), (.6, 0), W + .9, EAVE - .2, RIDGE + .05, TILE, .5)
    for k in np.arange(-L + 6, -3, 9.6):                                                    # hatches in the tiles
        for s in (-1, 1):
            m.block(Frame((k, s * 4.6, 0), (0, s, 0)), -.6, .6, 21.0, 21.9, -.6, .5, LEAD)
    # The chimney of 36 m on its square foot.
    u, v = -32.0, -16.0
    Q = box(u - 2.7, v - 2.7, u + 2.7, v + 2.7)
    shell(m, [(Q, 10.6, FLAT, dressed(m, dict(least=99, wall=BRICK, crown=(.5, .3, STONE))))])
    m.lathe((u, v, 10.5), [(2.25, 0), (1.95, 8), (1.72, 16), (1.6, 21.5), (1.6, 22.4)], 14, BRICK)
    m.lathe((u, v, 32.8), [(1.6, 0), (1.95, .5), (1.95, 1.0), (1.7, 1.3), (1.75, 2.6), (2.0, 3.1), (2.0, 3.6), (1.5, 3.7)], 14, CLAY)
    for y in (15, 20, 25, 30):
        m.lathe((u, v, y), [(2.12 - (y - 15) * .028, 0), (2.12 - (y - 15) * .028, .14)], 14, IRON)
    low = box(-66, -24.0, -6, C)
    s = dict(pitch=5.0, rows=[dict(y=1.6, high=3.4, wide=3.0, top="seg", fill="iron", bars=CREAM, frame=.2)], ledges=[(6.6, .4, .3)], order=[(-.5, 6.6, .6, .15, "strip")], finish=BRICK, trim=STONE)
    shell(m, [(low.difference(Q), 7.1, FLAT, lambda a, b, over, top, n: FR.front(m, a, b, s, top, -1.5 if over is None else over, 0) if n[1] < .5 and not Q.buffer(.3).contains(Point((a + b) / 2)) else None)])
    for k in np.arange(-60, -8, 7.5):
        if abs(k - u) > 5:
            m.block(Frame((k, -16, 0), (1, 0, 0)), -5, 5, 7.1, 8.3, -1.2, 1.2, SMOKE)
    # The keeper's house by the quay, with a mansard roof.
    home = box(8.3, -19.5, 18.8, -7.5)
    s = dict(pitch=3.0, rows=[dict(y=.8, high=2.2, wide=1.05, frame=.15), dict(y=4.1, high=1.9, wide=1.05, frame=.15)], ledges=[(3.5, .2, .1), (6.4, .4, .4)], dormers=dict(kind="stone", y=.5, wide=1.0, high=1.5), finish=CREAM)
    shell(m, [(home, 6.8, mansard(6.8, 2.6, .8, .9, 3.6), lambda a, b, over, top, n: FR.front(m, a, b, s, top, -1.5, 3))])
    FR.chimney(m, 11.2, -13.5, (1, 0), 2.0, 9, 11.6, finish=BRICK)
    FR.chimney(m, 16.0, -13.5, (1, 0), 2.0, 9, 11.6, finish=BRICK)
    return shapely.union_all([box(-L, -W, 0, W), low, Q, home])


# --- Freyssinet ---------------------------------------------------------------------------------------------------------------------------------------

def freyssinet(m, plans):
    """The parcels hall of Austerlitz by Eugène Freyssinet, 1929: three vaults of concrete 5 cm thin, 308 m long, with small vaults hung before both long sides. u to the city."""
    U0 = -307.6
    ships = ((-31.4, -12.7, 8.8, 3.3), (-12.7, 11.3, 9.4, 4.8), (11.3, 27.8, 8.8, 3.3))
    F = Frame((0, 0, 0), (1, 0, 0))                                                       # on this board x is v
    skin = lambda t: SMOKE if .36 < t < .64 else CONCRETE
    for v0, v1, y, rise in ships:
        c, half = (v0 + v1) / 2, (v1 - v0) / 2
        q = vault(m, F, half + .15, U0 - .8, .8, y, rise, skin, 12, c)
        for G, x in ((F, 1), (Frame((U0, 0, 0), (-1, 0, 0)), -1)):                           # glass under the ends of the vaults, on two storeys of frames
            e = shapely.affinity.scale(q, x, 1, origin=(0, 0))
            x0, x1 = e.bounds[0], e.bounds[2]
            m.relief(G, e, -.2, -.15, SMOKE, sides=False)
            m.relief(G, e.difference(e.buffer(-.45).union(box(x0 + .8, 0, x1 - .8, y + .2))), -.8, .8, CONCRETE)
            B = Board(m, G)
            n = int(round((x1 - x0) / 4.1))
            p = np.linspace(x0, x1, n + 1)
            r = (half ** 2 + rise ** 2) / (2 * rise)
            top = y + rise - r + np.sqrt(np.maximum(r * r - (p - (x0 + x1) / 2) ** 2, 0)) - .2
            B.flat(x0, x1, -1.5, y, -.3, GLASS)
            B.bar(np.clip(p - .2, x0, x1), np.clip(p + .2, x0, x1), -1.5, np.maximum(top, y), -.3, .15, CONCRETE, caps=False)
            for h in (4.6, y - .25):
                B.bar(x0, x1, h, h + .5, -.3, .2, CONCRETE, ends=False)
            fine = np.linspace(x0, x1, n * 3 + 1)
            B.flat(fine - .035, fine + .035, 0, y - .2, -.26, IRON)
        w = np.arange(U0 + 10.1, 0, 10.1)                                                 # ribs over the vault, where the frames are
        for k in w:
            t = np.linspace(-1, 1, 9) * np.arcsin(min(half / ((half ** 2 + rise ** 2) / (2 * rise)), 1))
            r = (half ** 2 + rise ** 2) / (2 * rise)
            p = np.column_stack([np.full(9, k), c + r * np.sin(t), y + rise - r + (r + .05) * np.cos(t)])
            MT.bars(m, p[:-1], p[1:], .12, CONCRETE)
    # The long sides: walls with a band of panes, frames every 10 m, and ties that hold the small vaults.
    for v, way, reach in ((-31.4, -1, 5.0), (27.8, 1, 8.6)):
        G = Frame((U0 / 2, v, 0), (0, way, 0))
        B, l = Board(m, G), -U0
        n = 30
        x = np.linspace(-l / 2, l / 2, n + 1)
        B.flat(-l / 2, l / 2, -1.5, 9.0, -.05, CONCRETE)
        B.flat(-l / 2, l / 2, 6.2, 8.6, .0, SMOKE)
        q = np.linspace(-l / 2, l / 2, n * 4 + 1)
        B.flat(q - .06, q + .06, 6.2, 8.6, .03, CONCRETE)
        B.bar(np.clip(x - .25, -l / 2, l / 2), np.clip(x + .25, -l / 2, l / 2), -1.5, 9.0, -.05, .35, CONCRETE, caps=False)
        B.bar(-l / 2, l / 2, 8.6, 9.05, -.05, .5, CONCRETE)
        B.bar(-l / 2, l / 2, -1.5, .95, 0, 3.2, CONCRETE)                                    # the platform for the lorries
        for k in range(n):
            c = (x[k] + x[k + 1]) / 2
            if k % 2 == 0:
                B.bar(c - 1.7, c + 1.7, .95, 4.0, -.02, .05, WOOD)
            half = (x[k + 1] - x[k]) / 2
            u = c * (1 if way < 0 else -1) + U0 / 2
            out = reach if way < 0 or u > -246 else max(reach - (-246 - u) * .055, 5.0)
            shape = vault(m, G, half, 0, out, 4.45, 1.15, CONCRETE, 6, c)
            m.relief(G, shape.difference(shapely.affinity.translate(shape, 0, -.16)), out - .3, out, CONCRETE)
            t = np.linspace(-1, 1, 7)                                                       # its underside
            r = (half ** 2 + 1.15 ** 2) / 2.3
            a = t * np.arcsin(half / r)
            px, py = c + r * np.sin(a), 4.45 + 1.15 - r + r * np.cos(a) - .12
            q = np.stack([G.at(np.column_stack([px[1:], py[1:]]), 0), G.at(np.column_stack([px[:-1], py[:-1]]), 0), G.at(np.column_stack([px[:-1], py[:-1]]), out), G.at(np.column_stack([px[1:], py[1:]]), out)], axis=1)
            m.quads(q, np.tile(-UP, (6, 1)), CONCRETE)
        for k, c in enumerate(x[1:-1]):
            u = c * (1 if way < 0 else -1) + U0 / 2
            out = reach if way < 0 or u > -246 else max(reach - (-246 - u) * .055, 5.0)
            pole(m, G.at(arr((c, 8.8)), .3)[0], G.at(arr((c, 4.55)), out - .6)[0], .14, CONCRETE, 4)
            m.relief(Frame(G.at([c, 0], 0) * arr(1, 1, 0), G.r), Polygon([(0, 3.4), (0, 4.5), (-(out - .2), 4.5), (-(out - .2), 4.25)]), -.13, .13, CONCRETE, back=True)
    # Offices of two storeys in the middle, which rise out of the southern vault.
    top = box(-184, -31.0, -101, -14.0)
    for a, b in sides(*top.bounds):
        grid(m, arr(*a), arr(*b), 9.0, 12.4, dict(storey=3.2, pitch=2.5, y=.8, high=1.6, holes=((0, 1.9),), deep=.12, wall=CONCRETE, glass=GLASS, bars=2, ground=9.0, head=.2, crown=(.3, .3, CONCRETE)))
    LV.flat(m, top, 12.4)
    return box(U0, -31.4, 0, 27.8)


# --- The cold store -----------------------------------------------------------------------------------------------------------------------------------

def frigos(m, plans, site):
    """The cold store of the Paris-Orléans railway, 1921, with its water tower; artists have moved in since 1980. u to the tracks: the engine house under a slate roof, behind it blind walls of concrete."""
    whole = whole_of(plans, .3)
    c, R = arr(2.3, 26.2), 3.75
    keep = Point(*c).buffer(R + .1, quad_segs=5)
    front = whole.intersection(box(-10.0, -9.2, .3, 25.6)).difference(keep)
    front = max(shapely.get_parts(front), key=lambda q: q.area)
    shaft = box(-31.3, -2.9, -26.9, .6)
    back = whole.intersection(box(-60, -9.2, -10.0, 40)).difference(shaft.buffer(.01, join_style="mitre")).difference(keep)
    back = max(shapely.get_parts(back), key=lambda q: q.area)
    side = whole.intersection(box(.3, 8.0, 12, 22.4)).difference(keep)
    side = max(shapely.get_parts(side), key=lambda q: q.area)
    s = dict(pitch=3.5, rows=[dict(y=1.0, high=2.6, wide=1.5, top="seg", frame=.12), dict(y=5.2, high=2.4, wide=1.5, top="seg", frame=.12), dict(y=9.2, high=2.4, wide=1.5, top="seg", frame=.12), dict(y=13.2, high=2.2, wide=1.5, top="seg", frame=.12), dict(y=16.6, high=1.7, wide=1.3, frame=.1)],
        ledges=[(4.5, .25, .2), (19.0, .4, .5)], order=[(4.7, 19.0, .4, .1, "strip")], dormers=dict(kind="zinc", y=.8, wide=1.2, high=1.5, z=-.8), finish=CONCRETE, trim=CONCRETE)
    blind = dict(storey=3.6, pitch=3.9, y=1.2, high=1.3, holes=((0, 1.5),), deep=.18, wall=CONCRETE, glass=GLASS, bars=1, panel=(.55, CONCRETE), panel_at=0, shade=.1, ground=5.0, foot=("wall", CREAM), head=.8, crown=(.4, .1, CONCRETE), pier=(.5, .1, CONCRETE, 2))
    shell(m, [(front, 19.4, [(.4, 19.7), (2.2, 24.2), (4.6, 27.0)], lambda a, b, over, top, n: FR.front(m, a, b, s, top, -1.5 if over is None else over, len(m.p)) if n[0] > -.8 else None),
        (back, 26.4, FLAT, dressed(m, blind)), (side, 15.6, [(.4, 15.9), (3.4, 18.6)], lambda a, b, over, top, n: FR.front(m, a, b, dict(s, rows=s["rows"][:3], dormers=None, ledges=[(4.5, .25, .2), (15.2, .4, .4)], order=()), top, -1.5 if over is None else over, 3)),
        (shaft, 30.2, FLAT, dressed(m, dict(least=99, wall=CONCRETE, crown=(.4, .15, CONCRETE))))])
    # The canopy over the platform on the side of the court.
    plate(m, box(-27, -6.6, -10.2, -1.6), 4.6, 4.9, CONCRETE)
    plate(m, box(-50.5, 0, -31.4, 4.2).difference(whole), 4.6, 4.9, CONCRETE)
    m.block(Frame((-18.5, -2.2, 0), (0, -1, 0)), -8.3, 8.3, -1.5, 1.0, -.6, 3.2, CONCRETE)
    # The water tower: a shaft with small windows, a ring of corbels and a tank with painted stripes.
    m.lathe((*c, 0), [(R, -1.5), (R, 23.6), (R + .25, 23.8), (R + .25, 24.2), (R + .95, 26.4), (R + 1.15, 26.6), (R + 1.15, 27.0), (R + .8, 27.1)], 20, CONCRETE)
    n = 20
    t = np.arange(n + 1) * 2 * np.pi / n
    ring = np.column_stack([np.cos(t), np.sin(t)])
    for k in range(n):
        a, b = c + ring[k] * (R + .8), c + ring[k + 1] * (R + .8)
        F, l = between(a, b)
        Board(m, F).flat(-l / 2, l / 2, 27.0, 33.4, 0, BROWN if k % 4 < 2 else CREAM)
        if k % 4 == 0 and 0 < k < 16:
            G, w = between(c + ring[k] * R, c + ring[k + 1] * R)
            for y in (4.5, 9.0, 13.5, 18.0):
                Board(m, G).flat(-.4, .4, y, y + 1.5, .03, GLASS)
    m.lathe((*c, 33.4), [(R + .8, 0), (R + 1.05, .1), (R + 1.05, .45), (R + .6, .6), (.3, 1.3), (.1, 1.4), (.06, 4.0)], 20, CONCRETE)
    return whole


# --- By the Seine -------------------------------------------------------------------------------------------------------------------------------------

def docks(m, plans):
    """The warehouses of the port on the Quai d'Austerlitz, 1907: the first of concrete in Paris. Three blocks of three storeys, with gangways and cranes' doors to the river. u to the Seine."""
    U0, U1 = -38.6, -7.2
    blocks = ((-76.2, -26.6), (-26.0, 24.4), (25.0, 75.4))
    s = dict(pitch=5.0, rows=[dict(y=.9, high=3.5, wide=3.6, frame=0, fill="gate", bars=IRON), dict(y=6.1, high=2.6, wide=3.7, frame=0, fill="iron", deep=.4), dict(y=10.9, high=2.6, wide=3.7, frame=0, fill="iron", deep=.4)],
        order=[(-.5, 15.2, .75, .3, "strip")], ledges=[(5.2, .4, .4), (10.0, .4, .3), (14.8, .6, .6)], finish=CONCRETE, trim=CONCRETE)
    parts = [(box(U0, a, U1, b), 15.9, FLAT, lambda p, q, over, top, n: FR.front(m, p, q, s, top, -1.5, 5)) for a, b in blocks]
    shell(m, parts)
    F, l = between((U1, -76.2), (U1, 75.4))
    B = Board(m, F)
    B.bar(-l / 2, l / 2, 5.0, 5.3, 0, 2.6, CONCRETE)                                          # the gangway over the rails of the cranes
    railing(m, F, -l / 2, l / 2, 5.3, 1.0, 2.4, .15, slab=False)
    x = np.arange(-l / 2 + 2.5, l / 2, 5.05)
    for q in x[::2]:
        m.relief(Frame(F.at([q, 0], 0) * arr(1, 1, 0), F.r), Polygon([(0, 3.6), (0, 5.0), (-2.4, 5.0)]), -.12, .12, CONCRETE, back=True)
    B.bar(-l / 2, l / 2, -1.5, .9, 0, 2.2, CONCRETE)
    for a, b in blocks:                                                                     # a gable with a round top over the middle of each block
        c = (a + b) / 2
        G = Frame((U1, c, 0), (1, 0, 0))
        q = shapely.union_all([box(-7.4, 15.4, 7.4, 17.2), shapely.affinity.translate(shapely.affinity.scale(Point(0, 0).buffer(1, 8), 7.4, 2.2), 0, 17.2)])
        m.relief(G, q, -.5, .32, CONCRETE, back=True)
        m.relief(G, q.buffer(.0).difference(q.buffer(-.4)), .32, .5, CONCRETE)
        for v in (-12, 12):                                                                 # hoists on the roof
            tower(m, box(-24, c + v - 2.4, -18, c + v + 2.4), 19.0, dict(least=99, wall=CONCRETE, crown=(.3, .15, CONCRETE)))
    return shapely.union_all([box(U0, -76.2, U1, 75.4)])


# --- Montsouris ---------------------------------------------------------------------------------------------------------------------------------------

def glass_house(m, u0, v0, u1, v1, y0, y1, step, iron=CANVAS):
    """Panes from the floor to the gutter between slender posts."""
    for a, b in sides(u0, v0, u1, v1):
        F, l = between(a, b)
        B = Board(m, F)
        B.flat(-l / 2, l / 2, y0, y1, 0, PANE)
        n = max(int(round(l / step)), 1)
        x = np.linspace(-l / 2, l / 2, n + 1)
        q = np.clip(x, -l / 2 + .08, l / 2 - .08)
        B.bar(q - .08, q + .08, y0, y1, 0, .16, iron, caps=False)
        q = np.linspace(-l / 2, l / 2, n * 3 + 1)
        B.flat(q - .025, q + .025, y0, y1, .05, iron)
        B.bar(-l / 2, l / 2, y0, y0 + .35, 0, .12, iron)
        B.bar(-l / 2, l / 2, y1 - .55, y1 - .45, 0, .1, iron)
        B.bar(-l / 2, l / 2, y1 - .16, y1 + .1, 0, .3, iron)
        for k in x:
            m.buds([F.at(arr((float(np.clip(k, -l / 2 + .15, l / 2 - .15)), y1 + .28)), .2)[0]], .2, iron)


def footing(m, u0, v0, u1, v1, y0, y1, niches=1.55, high=2.6, skip=()):
    """Rubble between piers of stone, with a row of blind arches in brick under the edge."""
    for i, (a, b) in enumerate(sides(u0, v0, u1, v1)):
        if i in skip:
            continue
        F, l = between(a, b)
        B = Board(m, F)
        B.flat(-l / 2, l / 2, y0, y1, -.25, ROCK)
        n = max(int((l - 1.6) / niches), 1)
        x = (np.arange(n) - (n - 1) / 2) * niches
        q = shapely.union_all([FR.shape_of(niches * .74, high, "arch", k, y1 - .55 - high) for k in x])
        w = l / 2 - .8
        m.relief(F, box(-w, y1 - 1.7, w, y1).difference(q), -.25, 0, STONE)
        m.relief(F, q.buffer(.16).difference(q).intersection(box(-w, y1 - 1.5, w, y1)), 0, .05, BRICK)
        for s in (-1, 1):
            m.block(F, min(s * w, s * l / 2), max(s * w, s * l / 2), y0, y1, -.25, .06, STONE)
        m.ledge(F, -l / 2, l / 2, y1 - .2, .3, 0, .3, STONE)


def fence(m, a, b, y, high=1.0, finish=IRON, step=.28, foot=.35):
    """Bars on a low curb of stone, seen from both sides."""
    F, l = between(a, b)
    if foot:
        m.block(F, -l / 2, l / 2, y - .4, y + foot, -.18, .18, STONE)
    n = max(int(l / step), 1)
    x = -l / 2 + (np.arange(n) + .5) * l / n
    for G in (F, Frame(F.o, -F.n)):
        B = Board(m, G)
        B.flat(x - .012, x + .012, y + foot, y + foot + high, 0, finish)
        for q in (.06, high - .08, high * .72):
            B.flat(-l / 2, l / 2, y + foot + q - .025, y + foot + q + .025, .005, finish)
        q = np.arange(-l / 2, l / 2 + .1, 3.0)
        B.flat(q - .05, q + .05, y + foot, y + foot + high + .12, .01, finish)


def montsouris(m, plans, site):
    """The reservoir of 1874: 200,000 cubic metres of water under a hill of grass. Glass houses stand where the aqueducts come in. u into the hill from Avenue Reille, v along it to the west."""
    out = []
    for v in (0.0, 56.0):
        v0, v1 = v - 5.2, v + 5.2
        footing(m, -11.6, v0 - 3.0, -.5, v1 + 2.4, -13.5, -5.2, 1.9, 2.4, (0,))                # the terrace halfway up
        LV.flat(m, box(-11.6, v0 - 3.0, -.5, v1 + 2.4), -5.2, STONE)
        for a, b in (((-7.4, v1 + 2.3), (-11.5, v1 + 2.3)), ((-11.5, v1 + 2.3), (-11.5, v0 - 2.9)), ((-11.5, v0 - 2.9), (-7.4, v0 - 2.9))):
            fence(m, a, b, -5.2, foot=.0)
        footing(m, -7.3, v0, .2, v1, -5.4, 0.0, 1.5, 2.7, (0,))
        LV.flat(m, box(-7.9, v0 - .6, .8, v1 + .6), .02, STONE)
        plate(m, box(-7.9, v0 - .6, -.2, v1 + .6).difference(box(-7.2, v0 + .1, -.2, v1 - .1)), -.18, .02, STONE)
        for a, b in (((.2, v1 + .5), (-7.8, v1 + .5)), ((-7.8, v1 + .5), (-7.8, v0 - .5)), ((-7.8, v0 - .5), (.2, v0 - .5))):
            fence(m, a, b, 0, foot=.0, high=.95)
        glass_house(m, -6.4, v0 + .7, -.6, v1 - .7, 0, 3.2, 1.75)
        slopes(m, (-6.9, v0 + .2, -.1, v1 - .2), 3.3, (-3.52, v - 1.6, -3.48, v + 1.6), 4.5, SLATE)
        m.lathe((-3.5, v, 4.4), [(.1, 0), (.03, 1.3)], 6, IRON)
        out.append(box(-11.6, v0 - 3.0, 0, v1 + 2.4))
    # The longer one at the corner, where the water of the Vanne arrives; its roof is flat, with a crest and the arms of the city.
    u0, v0, u1, v1, y = -5.8, -121.0, 6.6, -111.4, -8.7
    footing(m, u0, v0, u1, v1, -17.5, y, 1.6, 2.6)
    LV.flat(m, box(u0 - .5, v0 - .5, u1 + .5, v1 + .5), y + .02, STONE)
    for a, b in zip(q := [(u1 + .4, v0 - .4), (u1 + .4, v1 + .4), (u0 - .4, v1 + .4), (u0 - .4, v0 - .4)], q[1:] + q[:1]):
        fence(m, a, b, y, foot=0, high=1.0)
    glass_house(m, u0 + .7, v0 + .7, u1 - .7, v1 - .7, y, y + 4.3, 1.8)
    slopes(m, (u0 + .3, v0 + .3, u1 - .3, v1 - .3), y + 4.4, (-1.5, -117.2, 2.3, -115.2), y + 5.1, LEAD)
    LV.flat(m, box(-1.5, -117.2, 2.3, -115.2), y + 5.1)
    F = Frame((u0 + .8, (v0 + v1) / 2, 0), (-1, 0, 0))
    x = np.arange(-3.6, 3.7, .24)
    for G in (F, Frame(F.o, -F.n)):
        B = Board(m, G)
        B.flat(x - .02, x + .02, y + 4.5, y + 5.05, 0, IRON)
        B.flat(-3.7, 3.7, y + 4.6, y + 4.64, 0, IRON)
        B.flat(-3.7, 3.7, y + 4.95, y + 4.99, 0, IRON)
    m.relief(F, shapely.union_all([box(-.55, y + 4.5, .55, y + 5.5), Point(0, y + 5.5).buffer(.55, quad_segs=3)]), -.12, .12, BLUE, back=True)
    out.append(box(u0, v0, u1, v1))
    # The railing around the top of the hill.
    rim = [(1.6, -94.2), (1.6, -5.6)], [(1.6, 5.6), (1.6, 50.4)], [(1.6, 61.6), (1.6, 148.0)], [(127.5, -94.2), (1.6, -94.2)]
    for a, b in rim:
        fence(m, a, b, 0, .95, BROWN, .4, .3)
    return shapely.union_all(out)


#       place, direction of u, height of its ground, ids of the houses it replaces
I = lambda *q: tuple("%016d" % k for k in q)
PLACES = {
    "secretan": (654068.0, 6864755.7, -124.5, 57.58, I(240767670)),
    "aligre": (654353.6, 6861171.1, -28.4, 35.10, I(240743732)),
    "olive": (653170.0, 6865850.5, -179.6, 54.09, I(245176181)),
    "moulins": (654612.9, 6859085.0, 33.0, 34.70, I(241916439)),
    "farines": (654672.1, 6859016.6, 34.0, 35.04, I(241915616)),
    "sudac": (654839.2, 6858810.0, 35.1, 33.17, I(241915505, 228017461)),
    "freyssinet": (653810.6, 6859564.7, 120.2, 35.26, I(172113)),
    "frigos": (654402.1, 6859211.5, 129.1, 34.11, I(241916521)),
    "docks": (653776.4, 6860280.9, 41.5, 27.47, I(241932931)),
    "montsouris": (651102.4, 6858439.9, 100.0, 80.86, I(2006313431, 2006313430, 356563405, 2006313432)),
}


def build(name, homes, survey, part=0):
    draw = globals()[name]
    if draw.__code__.co_argcount == 2:
        return PA.placed(PLACES[name], draw, homes, survey, part)
    return HM.sited(PLACES[name], draw, homes, survey, part)
