"""Department stores, banks, grand hotels and arcades for bake.py, apart from those that came first (Samaritaine, Printemps and Lafayette in monuments_trades.py, the Champs-Élysées in champs_elysees.py).

Ground plans from the register, heights from the laser scan, storeys, bays and corners from photos. Local coordinates (m): u points out of the front named in PLACES, v to the left of whoever comes out of it, z up.
Most of these fill a whole block, and their corners are what one knows them by: `meet` finds the corners of a block, `rounded` turns them into rotundas. `bow` draws a bay window, `blinds` a row of awnings.
They wear their real names of 1984 (`lettering.py`), where dated photos show them, or the name that the house bore that year: docs/LANDMARKS.md says which is which.
"""
import numpy as np
import shapely
import shapely.affinity
from shapely.geometry import LineString, Point, Polygon, box

import fronts as FR
import lettering as LT
import louvre as LV
import mansions as HM
import town_halls as TH
from churches import BLUE, SLATE, between, column, pediment, round_top
from fronts import CREAM, GLOW, disc, figure, letters, slab, steep, trophy
from louvre import CLAY, PAINT, balustrade
from mansions import COURT, FLAT, PLAIN, block, chimneys, hip, immeuble, mansard, whole_of
from metro_roofs import VERDURE
from monuments import ROSE, SCARLET
from monuments_centre import MIMOSA
from monuments_trades import canopy
from monuments_west import PANE
from museums import dome
from notre_dame import DARK, GLASS, IRON, LEAD, STONE, WOOD, Frame
from town_halls import bell, merged

USES = (FR, HM, TH, LT)
arr = lambda *q: np.array(q, float)
GILT, SMOKE = 13, 15
DORMERS = dict(kind="stone", y=.4, wide=1.2, high=1.9, z=-.3, every=1, inner=True)
ROUNDS = dict(kind="round", y=.4, wide=1.3, high=2.0, z=-.3, every=1, inner=True)


def meet(*lines):
    """The corners of a block, from two points on each of its sides."""
    out = []
    for (a, b), (c, d) in zip(lines, [*lines[1:], lines[0]]):
        a, b, c, d = arr(*a), arr(*b), arr(*c), arr(*d)
        t = np.linalg.solve(np.column_stack([b - a, c - d]), c - a)
        out.append(a + (b - a) * t[0])
    return shapely.geometry.polygon.orient(Polygon(out), 1.0)


def rounded(corners, r, quad=3):
    """That block with round corners, and the middles of their circles."""
    inner = corners.buffer(-r, join_style="mitre", mitre_limit=20)
    return inner.buffer(r, quad_segs=quad), [arr(*p) for p in list(inner.exterior.coords)[:-1]]


def ring(c, r, n, turn=0.0):
    a = np.arange(n) * 2 * np.pi / n + turn
    return Polygon(np.column_stack([c[0] + r * np.cos(a), c[1] + r * np.sin(a)]))


def sides(shape, least):
    """(board, length, middle, direction) of the long outer walls."""
    for g in shapely.get_parts(shape):
        c = np.array(shapely.geometry.polygon.orient(g.simplify(.25), 1.0).exterior.coords)
        for a, b in zip(c[:-1], c[1:]):
            l = np.hypot(*(b - a))
            if l > least:
                d = (b - a) / l
                yield (*between(a, b), (a + b) / 2, arr(d[1], -d[0]))


def out_of(F, x0, x1, z0, z1):
    """The ground plan of a piece before a board."""
    return Polygon(F.at(arr((x0, 0), (x1, 0), (x1, 0), (x0, 0)), arr(z0, z0, z1, z1))[:, :2]).buffer(0)


def before(shape, out):
    """The strip of pavement before the +u side of a ground plan."""
    x0, y0, x1, y1 = shape.bounds
    return box(x1 + .1, y0 + .8, x1 + out, y1 - .8)


def bow(m, F, x, w, out, y0, y1, s, flank=None, finish=STONE):
    """A bay window with three faces; s and flank: the front of its middle and of its sides."""
    p = [F.at([q, 0], z)[:2] for q, z in ((x - w / 2, 0), (x - w * .29, out), (x + w * .29, out), (x + w / 2, 0))]
    for k, (a, b) in enumerate(zip(p[:-1], p[1:])):
        FR.front(m, a, b, s if k == 1 else flank or s, y1, y0)
    shape = Polygon(p).buffer(0)
    slab(m, shape, y1, finish)
    slab(m, shape, y0, finish, up=False)
    return shape


def blinds(m, F, xs, y, w, out=1.0, drop=.55, finish=SCARLET, flap=.18):
    """Awnings: a slanted cloth with a flap in front."""
    for x in xs:
        a, b = x - w / 2, x + w / 2
        q = F.at(arr((a, y), (b, y), (b, y - drop), (a, y - drop)), arr(.06, .06, out, out))
        n = np.cross(q[1] - q[0], q[3] - q[0])
        n = n / np.linalg.norm(n) * (1 if n[2] > 0 else -1)
        q = q if np.cross(q[1] - q[0], q[2] - q[0]) @ n > 0 else q[::-1]
        m.quads([q], [n], finish)
        m.quads([q[::-1]], [-n], finish)
        m.relief(F, box(a, y - drop - flap, b, y - drop), out - .02, out, finish, sides=False)
        m.quads([F.at(arr((b, y - drop - flap), (a, y - drop - flap), (a, y - drop), (b, y - drop)), np.full(4, out - .02))], [-F.n], finish)


def glass_roof(m, a, b, half, eave, ridge, step=2.2, finish=PANE, low=None):
    """A long roof of panes in iron, as over the arcades."""
    a, b = arr(*a), arr(*b)
    l = np.hypot(*(b - a))
    d = (b - a) / l
    s = arr(-d[1], d[0])
    for e in (-1, 1):
        q = arr((*(a + s * e * half), eave), (*(b + s * e * half), eave), (*b, ridge), (*a, ridge))
        n = np.cross(q[1] - q[0], q[3] - q[0])
        n = n / np.linalg.norm(n) * np.sign(n[2])
        q = q if np.cross(q[1] - q[0], q[2] - q[0]) @ n > 0 else q[::-1]
        m.quads([q], [n], finish)
        for t in np.arange(0, l + .01, step):
            p0, p1 = arr(*(a + d * t + s * e * half), eave), arr(*(a + d * t), ridge)
            w = arr(*d, 0) * .05
            v = arr(p0 - w, p0 + w, p1 + w, p1 - w) + n * .05
            m.quads([v if np.cross(v[1] - v[0], v[2] - v[0]) @ n > 0 else v[::-1]], [n], IRON)
        if low is not None:
            F, w = between(a + s * e * half, b + s * e * half) if e < 0 else between(b + s * e * half, a + s * e * half)
            m.relief(F, box(-w / 2, low, w / 2, eave), -.1, 0, IRON if eave - low < .6 else STONE, sides=False)
    for p, e in ((a, -1), (b, 1)):                                           # the glass at both ends
        F, w = between(p - s * half * e, p + s * half * e)
        m.relief(F, Polygon([(-half, eave), (half, eave), (0, ridge)]), -.03, 0, finish, sides=False)


# --- Stores ------------------------------------------------------------------------------------------------------------------------------------------

def bonmarche(m, plans, site):
    """The first of all department stores (1869 to 1887): a block of tall windows between flat pillars, a glass roof over the pavement, and a rotunda at each corner."""
    whole, corners = rounded(meet(((0, 37), (0, -37)), ((-4.4, -40.8), (-133.7, -4.8)), ((-137, 3.3), (-104.7, 60.9)), ((-97.2, 64.2), (-2.3, 40.6))), 6.2)
    kind = dict(pitch=4.9, rows=[dict(y=.35, high=3.5, wide=4.1, fill="shop", frame=0), dict(y=5.5, high=3.1, wide=1.4, twin=True, fill="fine", frame=.12), dict(y=9.8, high=2.7, wide=1.4, twin=True, fill="fine", frame=.12), dict(y=13.6, high=1.5, wide=1.4, twin=True, frame=.12)],
        ledges=[(4.7, .5, .35), (9.0, .25, .16), (13.0, .25, .16), (15.9, .7, .8)], order=[(5.2, 15.8, .75, .2, "flat")], trim=PAINT, dormers=dict(ROUNDS, wide=1.8, high=2.2, inner=False, every=1))
    head = dict(bays=1, rows=[dict(y=.3, high=3.6, wide=2.5, fill="shop", frame=0), dict(y=5.5, high=3.1, wide=1.9, fill="fine", frame=.12), dict(y=9.8, high=2.7, wide=1.9, fill="fine", frame=.12), dict(y=13.6, high=1.9, wide=1.7, frame=.12), dict(y=17.0, high=1.4, wide=1.3, top="arch")],
        ledges=[(4.7, .5, .35), (9.0, .25, .16), (13.0, .25, .16), (15.9, .5, .5), (19.0, .6, .6)], order=[(5.2, 15.8, .4, .18, "flat")], trim=PAINT)
    drums = [ring(c, 6.35, 12, .26) for c in corners]
    block(m, merged(whole, *drums), site, kind, 16.6, mansard(16.6, 3.4, 1.5, .8, 6), [(d, 19.6, None, head) for d in drums], court=None, tails=False)
    for c in corners:
        m.lathe((*c, 0), [(6.9, 19.5), (6.4, 19.9), (6.1, 21.4), (5.3, 22.9), (3.9, 24.0), (1.6, 24.5), (1.6, 24.9)], 12, SLATE)
        bell(m, *c, 24.8, .8, 3.6)
    for F, l, p, n in sides(whole, 20):
        canopy(m, out_of(F, -l / 2 + 1, l / 2 - 1, .1, 1.9), 4.1, .25, VERDURE, PANE)
    for u, v, w, d, y in ((-35, 8, 46, 14, 21.5), (-52, -14, 30, 10, 21), (-84, 12, 26, 22, 21.5), (-88, 38, 24, 12, 21), (-30, -20, 26, 9, 21)):          # the glass halls inside
        glass_roof(m, (u - w / 2, v), (u + w / 2, v), d / 2, y - 1.6, y + 1.6, 3.0, PANE, 17.8)
    mid = np.array(whole.centroid.coords[0])                                    # "Au Bon Marché" until 1989
    for c in corners:
        LT.bent(m, LT.around(c, 6.42, np.degrees(np.arctan2(*(c - mid)[::-1])), 12, .26), "jost", "AU BON MARCHÉ", 4.2, .4, 0, .05, GILT, gap=.12)
    F, l = between((0, -37), (0, 37))
    LT.stand(m, F.moved(z=-4.6), "jost", "AU BON MARCHÉ", 0, 20.4, 1.9, finish=PAINT, gap=.22)
    return whole


def bhv(m, plans, site):
    """The bazaar of the town hall: four long fronts, and the rotunda of 1913 at the corner that looks to the Hôtel de Ville."""
    c = (-7.2, -28.8)
    drum = ring(c, 7.9, 16, np.pi / 16)
    whole = merged(whole_of(plans, .8), drum)
    kind = dict(pitch=6.0, rows=[dict(y=.3, high=4.0, wide=5.0, fill="shop", frame=0), dict(y=6.2, high=3.0, wide=4.3, fill="iron", frame=0), dict(y=10.0, high=3.0, wide=4.3, fill="iron", frame=0), dict(y=13.8, high=2.6, wide=4.3, fill="iron", frame=0, top="seg"), dict(y=18.6, high=2.2, wide=1.25, twin=True), dict(y=22.0, high=1.8, wide=1.2, twin=True)],
        ledges=[(5.4, .6, .5), (17.4, .6, .6), (21.4, .25, .2), (24.6, .7, .8)], order=[(5.9, 17.3, 1.0, .35, "flat")])
    attic = dict(pitch=6.0, rows=[dict(y=26.0, high=1.9, wide=4.6, fill="iron", frame=0), dict(y=29.2, high=1.2, wide=4.6, fill="iron", frame=0)], ledges=[(31.2, .4, .4)], finish=PAINT, trim=PAINT)
    head = dict(bays=1, rows=[dict(y=.2, high=3.8, wide=2.5, fill="shop", frame=0), dict(y=5.9, high=9.2, wide=2.0, fill="iron", frame=.1, deep=.6), dict(y=18.4, high=2.4, wide=1.7, fill="fine", rail=1, out=.5)], ledges=[(5.2, .5, .4), (15.6, .35, .3), (17.7, .5, .7), (21.6, .7, .8)], order=[(5.8, 15.4, .55, .42, "round")], trim=PAINT)
    inner = whole.buffer(-5.0, join_style="mitre").difference(Point(c).buffer(9.5))
    block(m, whole, site, kind, 25.2, FLAT, [(drum, 22.2, None, head), (inner, 31.6, FLAT, attic)], court=None, tails=False)
    m.lathe((*c, 0), [(8.7, 22.1), (8.0, 22.5), (7.6, 24.0), (7.3, 26.2), (6.5, 28.6), (5.2, 30.6), (3.6, 32.0), (2.1, 32.8), (2.1, 33.4)], 16, SLATE)
    bell(m, *c, 33.3, 1.35, 5.4)
    for k in range(-3, 4):                                                    # the windows and eyes of the dome
        a = np.radians(-115 + 47 * k)
        F = Frame((c[0] + 7.7 * np.cos(a), c[1] + 7.7 * np.sin(a), 0), (np.cos(a), np.sin(a), 0))
        q = round_top(2.0, 2.9, 0, 22.7, 7)
        m.relief(F, q.buffer(.4).difference(q).intersection(box(-3, 22.4, 3, 30)), -2.0, .1, STONE, back=True)
        FR.filling(m, F, q, 0, 22.7, 2.0, 2.9, "fine", -.1, .1)
        e = disc(0, 27.8, .62, 6)
        m.relief(F, e.buffer(.24).difference(e), -2.4, -.55, STONE)
        m.relief(F, e, -.95, -.85, DARK, sides=False)
    for u, v in ((c[0] + 1.5, c[1] + 11.0), (c[0] - 11.0, c[1] - 1.5)):        # a small roof on either side of it
        steep(m, box(u - 3.0, v - 3.0, u + 3.0, v + 3.0).intersection(whole), 25.4, 31.0, 2.0, .6)
    canopy(m, Point(c).buffer(10.2, quad_segs=6).difference(whole.buffer(.05)), 4.3, .35, IRON, GLOW)
    LT.bent(m, LT.around(c, 7.92, -45, 16, np.pi / 16), "jost", "BAZAR DE L'HOTEL DE VILLE", 16.3, .95, 0, .07, IRON, gap=.1)
    F = Frame((c[0] + 9.9 * np.cos(np.pi / 4), c[1] - 9.9 * np.sin(np.pi / 4), 0), (np.cos(np.pi / 4), -np.sin(np.pi / 4), 0))
    m.relief(F, box(-1.35, 4.6, 1.35, 5.8), -.12, .12, VERDURE, back=True)      # the green board on the canopy
    LT.word(m, F, "archivo", "BHV", 0, 4.86, .72, .12, .03, PAINT)
    return whole


def gingham(m, F, x, y, w, h, a=.115):
    """A board covered with checked cloth, both sides."""
    m.relief(F, box(x - w / 2, y, x + w / 2, y + h), -.12, .12, PAINT, back=True)
    i, j = np.arange(int(w / a / 2)), np.arange(int(h / a / 2))
    up = [(x - w / 2 + 2 * a * k, y, x - w / 2 + 2 * a * k + a, y + h) for k in i]
    level = [(x - w / 2 + 2 * a * k + a, y + 2 * a * q, x - w / 2 + 2 * a * (k + 1), y + 2 * a * q + a) for k in i[::1] for q in j]
    FR.flat_quads(m, F, level, .125, ROSE)
    FR.flat_quads(m, F, up, .125, ROSE)


def potin_rennes(m, plans, site):
    """1904, by Auscher: the grocer's house with its corner like a bottle, gold mosaic and flowers between the windows. In 1984 a cheap clothes store was in it."""
    whole = merged(whole_of(plans, .4))
    kind = dict(pitch=4.1, rows=[dict(y=.3, high=3.5, wide=3.5, fill="shop", frame=0), dict(y=4.9, high=2.5, wide=3.2, top="seg", fill="iron", frame=.12), dict(y=8.5, high=2.2, wide=1.05, twin=True, frame=.08), dict(y=11.7, high=2.4, wide=1.05, twin=True, frame=.08), dict(y=15.0, high=2.6, wide=2.3, top="arch", fill="fine", frame=.2), dict(y=19.6, high=2.0, wide=1.2, twin=True, frame=.08)],
        ledges=[(4.4, .25, .2), (7.9, .25, .3), (18.9, .3, .4), (22.6, .6, .7)], trim=PAINT, dormers=dict(ROUNDS, wide=1.7, high=2.4, inner=False))
    block(m, whole, site, kind, 23.2, mansard(23.2, 3.6, 1.5, 1.2, 5.5), (), court=COURT)
    for F, l, p, n in sides(whole, 15):
        if n[0] > .9 or n[1] > .5:
            k = max(int(round(l / 4.1)), 1)
            xs = -l / 2 + (np.arange(k) + .5) * l / k
            for x in xs:
                for y, w, o in ((11.65, 2.9, .75), (14.95, 2.9, .75)):
                    FR.railing(m, F, x - w / 2, x + w / 2, y, .95, .0, o)
            for x in -l / 2 + np.arange(1, k) * l / k:                         # mosaic between the windows, and plaster flowers
                m.relief(F, box(x - .32, 4.9, x + .32, 7.2), 0, .05, MIMOSA)
                m.buds(F.at([[x, 7.5], [x - .4, 7.3], [x + .4, 7.3]], .15), (.38, .3, .2), PAINT)
            canopy(m, out_of(F, -l / 2, l / 2, .05, 1.7), 3.95, .28, VERDURE, PANE)
    # the corner
    c = arr(-3.1, 7.9)
    out = arr(.523, .852)
    r, turn = 4.0, np.arctan2(out[1], out[0]) + np.pi / 8
    m.lathe((*c, 0), [(2.6, 11.2), (2.9, 12.6), (3.6, 13.6), (4.05, 14.2)], 8, STONE, turn=turn)
    k = np.array(ring(c, r, 8, turn).exterior.coords)
    s = dict(bays=1, rows=[dict(y=14.7, high=2.5, wide=1.35, rail=1, out=.55, frame=.14), dict(y=18.1, high=2.6, wide=1.35, top="arch", rail=1, out=.45, frame=.14), dict(y=21.9, high=1.6, wide=1.2, frame=.14)], ledges=[(17.6, .22, .2), (21.3, .22, .2), (24.0, .5, .5)], trim=PAINT)
    for a, b in zip(k[:-1], k[1:]):
        FR.front(m, a, b, s, 24.4, 14.1)
    m.lathe((*c, 0), [(4.5, 24.4), (4.15, 24.6), (4.1, 26.0), (3.75, 27.4), (3.0, 28.7), (1.9, 29.6), (1.45, 30.4), (1.3, 31.4), (1.3, 32.6), (1.6, 33.3), (2.1, 34.0), (2.2, 34.2), (2.2, 35.9), (2.05, 36.1), (0, 36.5)], 8, STONE, True, turn)
    for a, b in zip(k[:-1], k[1:]):
        F, l = between(a, b)
        F = F.moved(z=.22)
        q = round_top(2.2, 1.35, 0, 24.9, 8)
        m.relief(F, q.buffer(.3).difference(q).intersection(box(-3, 24.6, 3, 30)), -1.6, .12, PAINT, back=True)
        m.relief(F, q, -.15, -.1, DARK, sides=False)
        m.relief(F, shapely.union_all([shapely.affinity.rotate(box(-.05, 24.9, .05, 26.4), t, origin=(0, 24.9)) for t in (-60, -30, 0, 30, 60)]).intersection(q), -.1, -.04, GILT)
        g = F.moved(z=-(r - 2.2) * np.cos(np.pi / 8) - .22)
        for t in (-1, 1):
            m.relief(g, shapely.affinity.rotate(box(-.07, 34.25, .07, 35.85), t * 45, origin=(0, 35.05)), 0, .08, PAINT)
        m.relief(g, box(-.84, 34.2, .84, 35.9).difference(box(-.68, 34.38, .68, 35.72)), 0, .08, PAINT)
    n = 0
    for F, l, p, _ in sides(whole, 15):                                         # what one got upstairs in 1904, in mosaic over the windows
        if _[0] > .9 or _[1] > .5:
            k = max(int(round(l / 4.1)), 1)
            for i in range(k):
                x = -l / 2 + (i + .5) * l / k
                m.relief(F, shapely.affinity.scale(disc(x, 7.62, .27, 6), 4.6, 1), .0, .07, MIMOSA)
                LT.word(m, F, "jost", ("THÉ", "LUNCHS", "PÂTISSERIE", "FIVE O'CLOCK")[n % 4], x, 7.52, .2, .07, .01, VERDURE, sides=False, fit=1.9)
                n += 1
    F = Frame((*(c + out * 6.1), 0), (*out, 0))                                 # Tati has been in it since 1978, under its pink gingham
    gingham(m, F, 0, 4.3, 4.6, 1.45)
    LT.word(m, F, "archivo", "TATI", 0, 4.62, .82, .13, .03, BLUE, gap=.06)
    for F, l, p, _ in sides(whole, 15):
        if _[0] > .9 or _[1] > .5:
            for x in np.arange(-l / 2 + 6, l / 2 - 3, 12.3):
                gingham(m, F.moved(z=1.6), x, 4.25, 2.6, .85)
                LT.word(m, F.moved(z=1.6), "archivo", "TATI", x, 4.43, .48, .13, .02, BLUE, gap=.06)
    return whole


def potin_sebasto(m, plans, site):
    """1910, by Le Cœur: the second great grocery, a rotunda of two streets with consoles as tall as a storey under its balcony, and a dome."""
    c = arr(-8.6, .2)
    drum = ring(c, 8.5, 14, np.pi / 14)
    whole = merged(whole_of(plans, .4).difference(box(-8.6, -12, 2, 12)), drum)
    kind = dict(pitch=3.8, rows=[dict(y=.3, high=3.4, wide=3.2, fill="shop", frame=0), dict(y=4.8, high=2.3, wide=2.4, top="seg", fill="iron"), dict(y=8.4, high=2.3, wide=1.3, crown="flat"), dict(y=11.8, high=2.3, wide=1.3, rail=1), dict(y=15.2, high=2.2, wide=1.3, rail=1), dict(y=18.6, high=1.9, wide=1.3)],
        ledges=[(4.2, .3, .25), (7.8, .3, .3), (18.0, .3, .5), (21.0, .6, .7)], trim=PAINT, dormers=dict(ROUNDS))
    head = dict(bays=1, rows=[dict(y=.2, high=3.6, wide=2.7, fill="shop", frame=0), dict(y=4.9, high=3.3, wide=2.3, top="arch", fill="iron", crown="key", every=2), dict(y=12.4, high=2.1, wide=1.5, rail=1, out=.3, frame=.1), dict(y=15.6, high=2.1, wide=1.5, frame=.1), dict(y=18.8, high=2.5, wide=1.5, top="arch", frame=.1)],
        ledges=[(4.2, .35, .25), (8.9, .4, .3), (11.6, .3, .25), (22.4, .8, 1.4)], order=[(15.4, 22.3, .5, .55, "strip")], trim=PAINT)
    block(m, whole, site, kind, 21.4, mansard(21.4, 3.4, 1.4, .8, 6), [(drum, 23.2, FLAT, head)], court=COURT, tails=False)
    k = np.array(drum.exterior.coords)
    for i, (a, b) in enumerate(zip(k[:-1], k[1:])):
        F, l = between(a, b)
        if (F.n[0] < -.5):
            continue
        m.block(F, -l / 2 - .3, -l / 2 + .3, 19.6, 22.4, 0, 1.2)              # the great consoles
        m.buds(F.at([[-l / 2, 21.6], [-l / 2, 20.2]], arr(1.25, 1.0)), (.36, .55, .3), STONE)
        balustrade(m, F, -l / 2, l / 2, 23.25, 1.0, .95, 4)
        if i % 2 == 0:
            m.relief(F, disc(0, 10.2, .85, 7).difference(disc(0, 10.2, .6, 7)), 0, .16, PAINT)
            m.relief(F, disc(0, 10.2, .6, 7), .01, .03, DARK, sides=False)
    d = arr(-9.2, .2)
    m.lathe((*d, 0), [(6.1, 23.2), (6.1, 24.4), (6.3, 24.6), (5.8, 25.0), (5.6, 26.4), (5.0, 28.2), (3.9, 29.7), (2.4, 30.7), (1.5, 31.0), (1.5, 31.4)], 14, SLATE)
    bell(m, *d, 31.3, 1.1, 4.6, STONE)
    for t in (0, 52, -52, 104, -104):                                          # shields between flowers on the dome
        a = np.radians(t)
        F = Frame((d[0] + 5.7 * np.cos(a), d[1] + 5.7 * np.sin(a), 0), (np.cos(a), np.sin(a), 0))
        q = disc(0, 27.0, 1.05, 7)
        m.relief(F, q.difference(disc(0, 27.0, .7, 7)), -1.9, .15, STONE, back=True)
        m.relief(F, disc(0, 27.0, .7, 7), -.5, -.4, GLASS, sides=False)
        m.block(F, -1.5, 1.5, 24.6, 25.9, -.8, .1)
        m.buds(F.at([[-1.0, 26.2], [1.0, 26.2], [0, 28.3]], .1), (.5, .5, .3), STONE)
    for t in (0, 360 / 7, -360 / 7):                                            # the founder's name in relief, and the shop's of 1984
        LT.bent(m, LT.around(c, 8.5, t, 14, np.pi / 14), "jost", "F. POTIN", 10.0, .5, 0, .06, STONE, gap=.1)
    for a, b in zip(k[:-1], k[1:]):
        F, l = between(a, b)
        if F.n[0] > .85:
            m.relief(F, box(-l / 2, 3.42, l / 2, 4.18), .0, .12, PAINT)
    LT.bent(m, LT.around(c, 8.5, 0, 14, np.pi / 14), "archivo", "FELIX POTIN", 3.56, .48, .12, .03, SCARLET, gap=.3)
    return whole


# --- Banks and the post ------------------------------------------------------------------------------------------------------------------------------

def lyonnais(m, plans, site):
    """The Crédit lyonnais (1876 to 1913): a block from boulevard to boulevard, with a pavilion like one of the Louvre's in the middle of its front, where four women carry the cornice beside the clock."""
    whole = merged(whole_of(plans, .8), box(-10, 12.5, 0, 25.7))
    halls = [((-58.0, 24.3), (-94.5, 36.4)), ((-97.4, 37.4), (-116.0, 43.5))]    # the great hall under glass, sunk between two wings, and a square court on either side of the way in
    squares = [box(-30.5, 22.8, -11.0, 41.5), box(-30.5, -2.4, -11.0, 14.4)]
    holes = shapely.union_all([LineString(q).buffer(5.9, cap_style="flat") for q in halls] + squares)
    inside = dict(pitch=4.2, rows=[dict(y=16.6, high=3.2, wide=2.2, top="arch", fill="cross")], ledges=[(21.6, .4, .4)])
    kind = dict(pitch=4.15, rows=[dict(y=.8, high=3.9, wide=2.0, top="arch", fill="fine", crown="key"), dict(y=6.5, high=1.7, wide=1.5), dict(y=9.7, high=3.2, wide=1.6, fill="fine", crown="gable", rail=1), dict(y=15.2, high=2.6, wide=1.5, crown="flat"), dict(y=19.4, high=1.8, wide=1.4)],
        ledges=[(5.8, .4, .35), (8.9, .5, .5), (18.8, .3, .25), (22.0, .8, .9)], rough=[(.3, 5.7, .72)], order=[(9.4, 18.7, .75, .22, "flat")], dormers=dict(DORMERS, inner=True))
    mid = dict(bays=3, rows=[dict(y=.2, high=5.6, wide=2.5, top="arch", fill="gate", crown="key"), dict(y=9.6, high=4.2, wide=2.0, top="arch", fill="fine", crown="mask", rail=2, out=.9), dict(y=15.6, high=2.0, wide=1.5), dict(y=19.4, high=3.0, wide=1.7, top="arch", fill="fine", only=[0, 2])],
        order=[(8.9, 14.9, .75, .5, "round")], ledges=[(6.6, .6, .6), (8.6, .4, .5), (18.2, .5, .7), (23.8, 1.0, 1.1)], rough=[(.3, 6.5, .72)])
    face = box(-10, 12.4, .9, 25.8)
    block(m, merged(whole, face).difference(holes), site, lambda p, n, l: inside if holes.distance(Point(p)) < .3 else kind, 22.8, mansard(22.8, 2.6, 1.6, 1.4, 6), [(face, 24.8, None, lambda p, n, l: mid if n[0] > .8 else PLAIN)], court=COURT, tails=False)
    F, l = between((.9, 12.4), (.9, 25.8))
    for x in (-5.8, -1.95, 1.95, 5.8):
        m.block(F, x - .5, x + .5, 18.5, 18.9, 0, .85)
        figure(m, F, x, 18.9, .42, 4.5, "caryatid", luck=int(x > 0))
        m.block(F, x - .55, x + .55, 23.35, 23.8, 0, .9)
    m.relief(F, disc(0, 21.2, 1.55, 8).difference(disc(0, 21.2, 1.25, 8)), 0, .2)
    FR.dial(m, F, 0, 21.2, 1.25, .05)
    q = FR.segment(13.2, 3.2, 3.2, 0, 24.9)
    m.relief(F, q, -1.6, .1, back=True)
    m.relief(F, q.difference(q.buffer(-.5)).union(box(-6.6, 24.9, 6.6, 25.3)), .1, .75)
    figure(m, F, 0, 25.25, .45, 2.4, "seated_robe", luck=1)
    figure(m, F, -2.6, 25.2, .45, 1.7, "river_woman")
    figure(m, F, 2.6, 25.2, .45, 1.7, "river")
    steep(m, box(-9.8, 13.0, -.7, 25.2), 24.8, 33.6, 2.5, .7, bulge=((0, 0), (.45, .3), (.8, .72), (1, 1)))
    for x in (-2.4, 2.4):
        e = disc(x, 29.6, .5, 6)
        m.relief(F, e.buffer(.22).difference(e), -4.5, -2.4, LEAD)
        m.relief(F, e, -3.0, -2.9, DARK, sides=False)
    for u in (-3.0, -7.5):
        FR.crest(m, (u, 15.8), (u, 22.4), 33.6, .9)
    trophy(m, F, 0, 33.7, -3.9, 2.6, LEAD)
    LT.word(m, F, "cinzel", "CREDIT LYONNAIS", 0, 7.55, .72, 0, .08, GILT, gap=.12)
    k = [q for q in shapely.get_parts(whole)][0]
    m.lathe((-45.2, 16.6, 0), [(10.4, 24.6), (10.4, 27.0), (10.8, 27.2), (10.8, 27.6), (10.0, 27.8)], 24)
    dome(m, (-45.2, 16.6, 27.7), 9.9, 4.6, PANE, 24, .8, 7, 24)
    for a, b in halls:
        glass_roof(m, a, b, 6.0, 14.2, 16.6, 4.0, PANE)
    for q in squares:                                                           # a pyramid of glass over each court
        steep(m, q.buffer(.1, join_style="mitre"), 20.4, 23.6, 7.4, .3, PANE, over=0)
    for t in np.linspace(.16, .9, 6):
        for side, a, b in ((0, (-5.6, -18.3), (-170, 37.3)), (1, (-.2, 47.5), (-142, 84))):
            p = arr(*a) + (arr(*b) - arr(*a)) * t
            q = arr(-.317, -.948) if side == 0 else arr(.25, .968)
            if k.contains(Point(p - q * 4.0)):
                FR.chimney(m, *(p - q * 4.5), (-.948, .317), 2.4, 25.5, 30.4)
    return merged(whole, face)


def escompte(m, plans, site):
    """The Comptoir d'escompte (1881, by Corroyer) at the end of Rue Rougemont: an arch as high as a house with Prudence sitting in it, a square tower of slate above, and a round corner."""
    c = (-5.0, 21.4)
    drum = ring(c, 5.0, 12, .26)
    face = box(-13, -16.9, 1.0, -3.3)
    whole = merged(whole_of(plans, .5).difference(box(-5.0, 21.4, 2, 30)), drum, face)
    kind = dict(pitch=4.2, rows=[dict(y=1.1, high=3.0, wide=1.7, top="arch", fill="fine", crown="key"), dict(y=6.0, high=3.0, wide=2.3, fill="cross"), dict(y=10.6, high=2.8, wide=2.3, fill="iron", top="seg", crown="key"), dict(y=15.0, high=2.0, wide=1.3, twin=True)],
        ledges=[(5.0, .4, .3), (9.7, .3, .25), (14.2, .4, .35), (17.8, .7, .7)], rough=[(.3, 4.9, .7)], order=[(5.4, 14.1, .7, .2, "flat")], dormers=dict(DORMERS))
    head = dict(kind, pitch=9, bays=1, dormers=(), rows=[dict(r, wide=min(r["wide"], 1.5), twin=False, fill="win") for r in kind["rows"]], order=[(5.4, 14.1, .5, .3, "round")])
    block(m, whole, site, kind, 18.6, mansard(18.6, 3.4, 1.4, 1.6, 6), [(face, 17.6, FLAT, lambda p, n, l: None if n[0] > .8 else PLAIN), (drum, 19.4, None, head)], court=COURT, tails=False)
    m.lathe((*c, 0), [(5.6, 19.3), (5.2, 19.7), (5.0, 21.0), (4.1, 23.0), (2.6, 24.4), (1.0, 25.0)], 12, SLATE)
    m.lathe((*c, 24.9), [(1.0, 0), (.9, .5), (.35, .8), (.3, 1.6), (.05, 2.6), (0, 2.7)], 8, LEAD)
    F, l = between((1.0, -16.9), (1.0, -3.3))
    arch = round_top(8.4, 6.9, 0, 5.9, 14)
    way = box(-2.0, -1.6, 2.0, 4.6)
    small = [box(x - .8, 1.0, x + .8, 4.2) for x in (-3.9, 3.9)]
    m.relief(F, box(-l / 2, -1.5, l / 2, 17.6).difference(shapely.union_all([arch, way, *small])), -1.3, 0, back=True)
    m.relief(F, arch, -1.3, -1.25, GLASS, sides=False)
    fan = [disc(0, 8.6, r, 12).difference(disc(0, 8.6, r - .1, 12)) for r in (1.4, 2.8)] + [shapely.affinity.rotate(box(1.3, 8.55, 6, 8.65), t, origin=(0, 8.6)) for t in range(0, 181, 20)] + [box(x - .05, 5.9, x + .05, 8.6) for x in np.arange(-3.6, 3.7, .9)]
    m.relief(F, shapely.union_all(fan).intersection(arch), -1.25, -1.1, IRON)
    m.relief(F, arch.buffer(.9).difference(arch).intersection(box(-9, 6.4, 9, 20)), 0, .25)
    m.relief(F, arch.buffer(.3).difference(arch).intersection(box(-9, 6.0, 9, 20)), .25, .4)
    for q in small:
        FR.filling(m, F, q, q.centroid.x, 1.0, 1.6, 3.2, "win", -.5, .1)
    m.relief(F, way, -1.0, -.9, IRON, sides=False)
    for x in (-1, 1):
        m.relief(F, box(x - .85, .3, x + .85, 4.3).difference(box(x - .6, 1.2, x + .6, 4.0)), -.9, -.8, GILT)
    m.ledge(F, -5.2, 5.2, 5.6, .7, 0, .9)
    figure(m, F, 0, 5.7, .25, 5.0, "seated_robe", luck=2)
    for x in (-2.3, 2.3):
        figure(m, F, x, 5.7, .3, 2.6, "putto", luck=int(x > 0))
    for x in (-5.9, 5.9):
        LV.pilaster(m, F, x, 1.0, 5.4, 13.0, .3)
        m.buds(F.at([[x, 11.0], [x, 10.0]], .45), (.55, .6, .3), STONE)
    for k in range(5):                                                         # heads in medals
        x = (k - 2) * 2.1
        m.relief(F, disc(x, 14.9, .68, 7).difference(disc(x, 14.9, .5, 7)), 0, .14, GILT)
        m.buds(F.at([x, 14.9], .05), (.3, .38, .22), STONE)
    m.ledge(F, -l / 2 - .1, l / 2 + .1, 13.6, .5, 0, .5)
    m.ledge(F, -l / 2 - .2, l / 2 + .2, 16.9, .9, 0, 1.0)
    m.relief(F, box(-4.0, 16.9, 4.0, 20.6), -3.2, -.3, back=True)
    m.relief(F, box(-3.0, 17.7, 3.0, 19.9), -.3, -.24, CLAY)
    m.relief(F, box(-3.25, 17.45, 3.25, 20.15).difference(box(-3.0, 17.7, 3.0, 19.9)), -.3, -.15)
    m.ledge(F, -4.3, 4.3, 20.6, .5, -.3, .5)
    pediment(m, F, 0, 20.6, 4.2, 1.8, -.3, 2.4)
    m.buds(F.at([0, 21.2], .1), (.5, .55, .3), STONE)
    for x in (-5.4, 5.4):
        figure(m, F, x, 17.0, -.5, 3.0, "seated_robe", luck=int(x > 0))
    steep(m, box(-11.6, -15.6, -2.4, -4.6), 17.6, 28.6, 3.1, .8, bulge=((0, 0), (.5, .42), (1, 1)))
    bell(m, -7.0, -10.1, 28.6, 1.15, 5.0)
    LT.bent(m, LT.around(c, 5.02, 45, 12, .26), "cinzel", "COMPTOIR NATIONAL D'ESCOMPTE DE PARIS", 17.18, .46, 0, .05, GILT, fit=12.5)
    LT.word(m, F, "cinzel", "BANQUE NATIONALE DE PARIS", 0, 4.85, .4, 0, .05, GILT, fit=7.4)            # whose house it was in 1984
    return whole


def generale(m, plans, site):
    """The Société générale (1912, by Hermant) behind the Opéra: a triangle with round corners, arches of rough stone with gates of gold and iron, balconies all around."""
    whole, corners = rounded(meet(((-6.7, 6.0), (-83.4, 8.6)), ((-91.0, -1.5), (-76.9, -34.1)), ((-66.5, -37.7), (-3.5, -6.1))), 6.2, 3)
    rows = [dict(y=.3, high=5.0, wide=2.5, top="arch", fill="gate", crown="mask", frame=.3), dict(y=7.5, high=3.0, wide=1.6, fill="fine", rail=2, out=.8, crown="flat"), dict(y=11.6, high=2.7, wide=1.6, fill="fine", rail=1), dict(y=15.2, high=2.0, wide=1.5), dict(y=18.8, high=2.1, wide=1.4, rail=2, out=.8)]
    kind = dict(pitch=4.3, rows=rows, rough=[(.3, 6.5, .62)], ledges=[(6.7, .5, .35), (7.3, .25, .9), (17.7, .5, .5), (18.6, .25, .9), (21.6, .6, .7)], order=[(7.5, 17.6, .8, .2, "flat")], dormers=dict(DORMERS, inner=False))
    head = dict(kind, pitch=9, bays=1, dormers=())
    drums = [ring(c, 6.35, 12, .26) for c in corners]
    block(m, merged(whole, *drums), site, kind, 22.2, mansard(22.2, 3.8, 1.5, 1.2, 6), [(d, 22.4, None, head) for d in drums], court=None, tails=False)
    for c in corners:
        m.lathe((*c, 0), [(6.9, 22.3), (6.4, 22.6), (5.7, 26.2), (5.4, 26.6), (3.6, 27.7)], 12, SLATE)
        m.lathe((*c, 0), [(3.4, 27.4), (3.4, 28.6), (3.6, 28.7), (3.3, 29.0), (2.8, 30.2), (1.6, 31.2), (.8, 31.5), (0, 31.6)], 12, SLATE)
        m.lathe((*c, 31.4), [(.8, 0), (.7, .3), (.2, .5), (.12, 1.4), (0, 1.8)], 8, LEAD)
    dome(m, (-58.5, -9.5, 26.6), 8.5, 5.0, PANE, 16, 1.0, 7, 16)
    chimneys(m, [(-30, 2.5, (0, 1), 2.6), (-46, 3.2, (0, 1), 2.6), (-20, -8, (.45, -.89), 2.4), (-36, -16, (.45, -.89), 2.4)], 25, 30.0)
    mid = np.array(whole.centroid.coords[0])
    for c in corners:                                                           # letters before the upper balcony, at each corner
        a = np.degrees(np.arctan2(*(c - mid)[::-1]))
        LT.bent(m, LT.around(c, 7.3, a, 12, .26), "jost", "SOCIETE GENERALE", 18.75, .72, 0, .06, GILT, gap=.14)
    return whole


def postes(m, plans, site):
    """The main post office (1888, by Guadet), open day and night: arcades on pillars like buttresses, tall windows above, a clock on the corner under a small bell."""
    whole, corners = rounded(meet(((0, 7), (0, -65)), ((-3.7, -67.9), (-118.5, -65.6)), ((-121.5, -56.9), (-77.3, 10.0)), ((-76.1, 9.7), (-2.0, 8.4))), 3.4, 2)
    kind = dict(pitch=5.15, rows=[dict(y=.05, high=6.4, wide=3.5, top="seg", fill="open", frame=.2, sill=False, deep=2.6), dict(y=9.0, high=4.6, wide=3.0, fill="cross", frame=.1), dict(y=16.0, high=2.3, wide=1.6, frame=.12)],
        ledges=[(7.6, .5, .3), (15.0, .4, .3), (18.9, .3, .2), (21.0, .9, .9)], order=[(-1, 7.4, 1.25, .7, "strip"), (7.9, 14.8, 1.05, .55, "strip"), (15.2, 18.7, .8, .45, "strip")])
    solid = dict(pitch=3.4, rows=[dict(y=1.0, high=2.2, wide=1.4), dict(y=4.6, high=2.0, wide=1.4), dict(y=9.0, high=2.6, wide=1.5, crown="flat"), dict(y=12.8, high=1.6, wide=1.4), dict(y=16.0, high=2.3, wide=1.4)], ledges=kind["ledges"], rough=[(.3, 14.8, .62)])
    block(m, whole, site, lambda p, n, l: kind if l > 20 else solid, 22.0, [(.35, 22.3), (3.2, 24.6), (9, 26.4)], (), court=None)
    for F, l, p, n in sides(whole, 20):                                         # shields between arcade and windows, and closed grilles in the arches
        k = int(round(l / 5.15))
        for x in -l / 2 + (np.arange(k) + .5) * l / k:
            m.buds(F.at([[x, 7.9], [x - .45, 8.3], [x + .45, 8.3]], .3), (.5, .75, .3), STONE)
            FR.grille(m, F, x - 1.75, x + 1.75, .05, 2.6, -.5, .22, gold=False)
        for x in (-l / 2 + np.arange(1, k) * l / k):
            m.buds(F.at([[x, 14.6], [x, 18.5]], arr(.7, .6)), (.5, .45, .3), STONE)
        if n[0] > .8:
            letters(m, F, "POSTES ET TELEGRAPHES", 0, 19.5, .95, .0, .1, .12)
    c = min(corners, key=lambda q: q[1] - q[0])
    d = arr(.7071, -.7071)
    F = Frame((*(c + d * 3.5), 0), (*d, 0))
    m.relief(F, box(-1.7, 16.2, 1.7, 20.4), -.6, .25, back=True)
    FR.dial(m, F, 0, 18.3, 1.15, .28)
    m.lathe((*(c + d * .3), 0), [(3.3, 21.9), (3.1, 23.0), (2.6, 24.6), (1.6, 25.6), (1.6, 26.0)], 8, SLATE)
    bell(m, *(c + d * .3), 25.9, 1.0, 4.2)
    return whole


# --- Hotels ------------------------------------------------------------------------------------------------------------------------------------------

def lutetia(m, plans, site):
    """1910, by Boileau and Tauzin: a white cliff that waves along the Boulevard Raspail, bays, balconies and grapes in stone, with a tall round gable on the corner."""
    q, r = arr(0, -36.97), 7.6                                                  # where both streets meet, and the round of the corner
    a, b = arr(0, 1), arr(-.814, -.581)
    s, t = (a + b) / np.hypot(*(a + b)), np.arccos(a @ b) / 2
    c = q + s * r / np.sin(t)
    drum = ring(c, r, 14, np.arctan2(-s[1], -s[0]) + np.pi / 14)
    tip = Polygon([q - s * 4, q + a * r / np.tan(t), c, q + b * r / np.tan(t)])
    whole = merged(whole_of(plans, .4).difference(tip), drum)
    kind = dict(pitch=4.2, rows=[dict(y=.2, high=4.2, wide=3.0, top="arch", fill="iron", crown="mask"), dict(y=5.6, high=1.2, wide=1.2, every=2), dict(y=7.9, high=2.4, wide=1.2, every=2), dict(y=11.2, high=2.4, wide=1.2, every=2, rail=1), dict(y=14.5, high=2.4, wide=1.2, every=2), dict(y=17.8, high=2.3, wide=1.2, every=2, rail=1), dict(y=21.0, high=1.3, wide=1.2, every=2)],
        ledges=[(7.2, .35, .35), (20.4, .3, .4), (22.9, .6, .7)], rail=.9, trim=PAINT, dormers=[dict(kind="round", y=.1, wide=2.3, high=2.9, z=-.7, every=2, start=1), dict(kind="zinc", y=3.6, wide=1.2, high=1.6, z=-1.9, every=2)])
    head = dict(bays=1, rows=[dict(y=.2, high=4.4, wide=2.4, fill="door", frame=0), dict(y=5.6, high=1.1, wide=1.3), *(dict(y=y, high=2.4, wide=1.9, rail=1, out=.55) for y in (7.8, 11.2, 14.5, 17.8)), dict(y=21.0, high=1.3, wide=1.5)], ledges=[(4.9, .4, .5), (7.2, .3, .3), (20.4, .3, .4), (22.9, .6, .7)], trim=PAINT)
    block(m, whole, site, lambda p, n, l: kind if l > 12 and (n[0] > .9 or n[1] < -.7) else dict(kind, dormers=()), 23.4, mansard(23.4, 5.0, 1.6, 1.4, 6), [(drum, 23.4, None, head)], court=COURT, tails=False)
    face = dict(bays=1, rows=[dict(y=y, high=2.4, wide=1.6, rail=1, out=.35, frame=.1) for y in (7.9, 11.2, 14.5, 17.8)])
    flank = dict(face, rows=[dict(r_, wide=.55, rail=0, sill=False, frame=.06) for r_ in face["rows"]])
    for F, l, p_, n in sides(whole, 12):
        if n[0] > .9 or n[1] < -.7:
            k = int(round(l / 4.2))
            for i in range(1, k, 2):
                x = -l / 2 + (i + .5) * l / k
                bow(m, F, x, 3.4, .85, 7.4, 20.6, face, flank)
                m.buds(F.at([[x, 6.9], [x - .8, 7.2], [x + .8, 7.2], [x, 6.3]], arr(.45, .35, .35, .25)), (.6, .4, .4), PAINT)      # grapes and leaves
                m.buds(F.at([[x - .7, 20.9], [x + .7, 20.9]], .7), (.55, .3, .35), PAINT)
    m.lathe((*c, 0), [(r + .4, 23.3), (r + .1, 23.8), (r - .5, 26.0), (r - 1.8, 28.4), (r - 4.0, 30.0), (0, 30.8)], 14, SLATE)
    F = Frame((*(c - s * (r * np.cos(np.pi / 14) + .15)), 0), (*-s, 0))
    top = Polygon([(-6.4, 23.4), (6.4, 23.4), (6.2, 25.6), (5.0, 27.4), (3.9, 28.4), *[(3.7 * np.cos(t), 30.6 + 3.4 * np.sin(t)) for t in np.linspace(0, np.pi, 13)], (-3.9, 28.4), (-5.0, 27.4), (-6.2, 25.6)])
    eye, door = round_top(1.9, 1.8, 0, 31.0, 7), box(-2.3, 24.0, 2.3, 26.6)
    m.relief(F, top.difference(eye).difference(door), -1.7, 0, PAINT, back=True)
    m.relief(F, top.difference(top.buffer(-.4)).intersection(box(-9, 24.5, 9, 40)), 0, .35, PAINT)
    FR.filling(m, F, eye, 0, 31.0, 1.9, 1.8, "win", -.5, .2)
    FR.filling(m, F, door, 0, 24.0, 4.6, 2.6, "win", -.5, .2)
    FR.railing(m, F, -2.5, 2.5, 23.9, 1.0, 0, .9)
    FR.railing(m, F, -1.1, 1.1, 30.9, .8, 0, .5)
    for x in (-3.9, 3.9):
        figure(m, F, x, 24.0, .5, 2.9, "seated_robe", luck=int(x > 0) + 1)
    LT.word(m, F, "cinzel", "LVTETIA", 0, 28.55, .98, 0, .16, STONE, gap=.05)
    canopy(m, Point(c).buffer(r + 1.8, quad_segs=6).difference(whole.buffer(.05)).intersection(Point(c - s * r).buffer(7)), 4.6, .3, IRON, PANE)
    return whole


def george5(m, plans, site):
    """1928, by Lefranc and Wybo: white blocks with a low entrance between them, steps of balconies above, and a little temple of four columns on the corner of each."""
    whole = whole_of(plans, .6)
    kind = dict(pitch=4.2, rows=[dict(y=.3, high=4.4, wide=2.4, top="arch", fill="iron", frame=.3), *(dict(y=y, high=1.95, wide=1.45, frame=.1) for y in (7.3, 10.5, 13.7, 16.9, 20.1))], ledges=[(6.1, .5, .3), (19.4, .2, .15), (22.9, .7, .9)], rough=[(.3, 6.0, .9)], finish=PAINT, trim=PAINT, rail=.9)
    upper = lambda a, b: dict(pitch=4.2, rows=[dict(y=y, high=1.9, wide=1.5, frame=.1) for y in a], ledges=[(b - .4, .35, .5)], finish=PAINT, trim=PAINT, rail=.8)
    low = shapely.union_all([g for k, g in plans.items() if k.endswith("167344")]).buffer(.1)
    high = whole.difference(low.buffer(.3))
    one, two = high.buffer(-1.6, join_style="mitre"), high.buffer(-4.2, join_style="mitre")
    gate = dict(bays=3, rows=[dict(y=.2, high=4.2, wide=3.0, top="arch", fill="door", frame=.3)], ledges=[(6.6, .5, .6)], finish=PAINT, trim=PAINT, rail=.9)
    block(m, whole, site, kind, 23.6, FLAT, [(low.intersection(whole), 7.0, FLAT, lambda p, n, l: gate if n[0] > .8 else PLAIN), (one.difference(two.buffer(.05)), 29.8, FLAT, upper((24.4, 27.3), 29.8)), (two, 35.0, FLAT, upper((30.6, 33.0), 35.0))], court=dict(COURT, finish=PAINT, trim=PAINT))
    canopy(m, before(low, 3.0), 4.8, .4, IRON, GLOW)
    x0, y0, x1, y1 = low.bounds
    LT.word(m, between((x1 + 2.9, y0), (x1 + 2.9, y1))[0], "cinzel", "GEORGE V", 0, 5.24, .62, -.06, .06, GILT, gap=.16, back=True)
    for u, v in ((-4.6, -11.2), (-4.6, 11.2)):                                  # the temples, on both sides of the entrance
        base = box(u - 2.7, v - 2.7, u + 2.7, v + 2.7)
        for a, b in zip(list(shapely.geometry.polygon.orient(base, 1.0).exterior.coords)[:-1], list(shapely.geometry.polygon.orient(base, 1.0).exterior.coords)[1:]):
            F, l = between(a, b)
            m.relief(F, box(-l / 2, 29.6, l / 2, 30.4), -.3, 0, PAINT)
            m.relief(F, box(-l / 2, 34.8, l / 2, 36.0), -.6, .1, PAINT, back=True)
            m.ledge(F, -l / 2 - .1, l / 2 + .1, 36.0, .4, 0, .5, PAINT)
            for x in (-2.35, -1.25, 1.25):
                column(m, F.at([x, 30.4], -.4), .3, 4.4, PAINT)
        slab(m, base, 30.4, PAINT)
        slab(m, base, 34.9, PAINT, up=False)
        slab(m, base.buffer(.4, join_style="mitre"), 36.3, LEAD)
    return whole


def plaza(m, plans, site):
    """The Plaza Athénée (1913): seven storeys of balconies with geraniums under red blinds, four bays with domes."""
    whole = whole_of(plans, .5)
    n = 15
    bays = (1, 5, 9, 13)
    floors = (5.6, 9.1, 12.6, 16.1, 19.6)
    kind = dict(bays=n, rows=[dict(y=.2, high=4.1, wide=2.5, top="arch", fill="iron", frame=.25, crown="key"), *(dict(y=y, high=2.4, wide=1.35, rail=1, out=.45, only=[i for i in range(n) if i not in bays], crown="key") for y in floors), dict(y=23.3, high=2.0, wide=1.35, rail=2, out=.8)],
        ledges=[(4.9, .4, .35), (18.9, .3, .3), (22.7, .5, .6), (25.9, .4, .5)], rough=[(.3, 4.8, .7)], dormers=dict(ROUNDS, wide=1.2, high=1.8, every=2, inner=True))
    back = dict(pitch=3.8, rows=[dict(y=y, high=2.0, wide=1.2) for y in (1.0, *floors, 23.3)], ledges=[(25.9, .3, .3)])
    block(m, whole, site, lambda p, d, l: kind if d[0] > .8 and p[0] > -2 else back, 26.4, mansard(26.4, 3.6, 1.6, 1.4, 6), (), court=COURT)
    F, l = between((0, -25.7), (0, 25.6))
    step = l / n
    face = dict(bays=1, rows=[dict(y=y, high=2.4, wide=1.6, rail=1, out=.3, frame=.1) for y in (*floors, 23.3)], ledges=[(22.7, .4, .4)])
    flank = dict(face, rows=[dict(q, wide=.8, rail=0, frame=.08) for q in face["rows"]])
    for i in bays:
        x = -l / 2 + (i + .5) * step
        bow(m, F, x, 4.2, 1.1, 5.0, 26.6, face, flank)
        c = F.at([x, 0], -.9)
        m.lathe((*c[:2], 26.5), [(2.7, 0), (2.5, .5), (2.4, 1.7), (1.7, 3.2), (.7, 4.0), (.35, 4.3), (.3, 5.0), (.06, 6.2), (0, 6.3)], 12, SLATE)
        for t in (1.05, 1.95):
            m.buds(F.at([[x - t, 5.2], [x + t, 5.2]], .6), (.4, .5, .4), STONE)
    for i in range(n):                                                         # red blinds and red flowers
        x = -l / 2 + (i + .5) * step
        b = i in bays
        for y in (*floors, 23.3):
            blinds(m, F, (x,), y + 2.35, 2.0 if b else 1.6, 1.9 if b else .85, .45) if not b else blinds(m, F.moved(z=1.1), (x,), y + 2.35, 1.9, .8, .45)
            if y < 23:
                w, z = (1.3, 1.42) if b else (.95, .47)
                m.block(F, x - w, x + w, y + .78, y + 1.02, z, z + .24, VERDURE)
                m.buds(F.at([[x + w * t, y + 1.05] for t in (-.8, -.4, 0, .4, .8)], z + .14), (.17, .12, .14), SCARLET)
        blinds(m, F, (x,), 4.2, 2.5, 1.5, .8)
    m.block(F, -l / 2 + .2, l / 2 - .2, 24.1, 24.35, .82, 1.05, VERDURE)
    m.buds(F.at(np.column_stack([np.arange(-l / 2 + .5, l / 2 - .3, .8), np.full(len(np.arange(-l / 2 + .5, l / 2 - .3, .8)), 24.4)]), .95), (.24, .13, .15), SCARLET)
    canopy(m, out_of(F, -2.0, 2.0, .05, 3.2), 4.4, .3, IRON, GLOW)
    LT.word(m, F, "cinzel", "PLAZA ATHENEE", 0, 4.74, .36, 3.08, .06, GILT, fit=3.9, back=True)
    chimneys(m, [(-7, -12, (0, 1), 2.2), (-7, 8, (0, 1), 2.2), (-40, -12, (0, 1), 2.2), (-40, 18, (0, 1), 2.2)], 28, 33.5)
    return whole


def ritz(m, plans, site):
    """The Ritz has the fronts of the Place Vendôme (monuments_squares.py). This adds its white blinds, its lamps and its flag."""
    F, l = between((.05, -21.0), (.05, 21.0))
    xs = np.arange(-2, 3) * 4.036                                              # the bays of `place_vendome`
    for x in xs:                                                               # half a cone of cloth over each arch
        t = np.linspace(0, np.pi, 9)
        rim = np.column_stack([x - 1.35 * np.cos(t), 4.15 + 1.45 * np.sin(t)])
        low = np.column_stack([x - 1.35 * np.cos(t), np.full(9, 3.95)])
        z = 1.35 * np.sin(t)
        for k in range(8):
            q = np.array([F.at(low[k], z[k] + .05), F.at(low[k + 1], z[k + 1] + .05), F.at(rim[k + 1], .08), F.at(rim[k], .08)])
            d = np.cross(q[1] - q[0], q[2] - q[0])
            s = np.linalg.norm(d)
            if s < 1e-6:
                continue
            d = d / s * (1 if d @ F.n > 0 else -1)
            q = q if np.cross(q[1] - q[0], q[2] - q[0]) @ d > 0 else q[::-1]
            m.quads([q], [d], PAINT)
            m.quads([q[::-1]], [-d], PAINT)
        LT.word(m, F, "norican", "Ritz", x, 4.02, .3, 1.42, .01, GILT, sides=False)
    for x in xs[:-1] + 2.018:
        m.block(F, x - .04, x + .04, 3.3, 3.4, 0, .7, IRON)
        m.lathe(F.at([x, 3.0], .7), [(0, -.45), (.12, -.4), (.2, .1), (.05, .35), (0, .5)], 6, GLOW)
    for x in (xs[0] + 2.05, xs[-1] - 2.05):
        m.block(F, x - .03, x + .03, 7.4, 7.46, 0, 1.6, GILT)
    return Polygon()


# --- The arcades --------------------------------------------------------------------------------------------------------------------------------------

def passage(m, F, x, w, high, name, deep=3.2, size=.42, arch=True, finish=STONE, sign=None):
    """The mouth of an arcade: an arch, a dark way with lit shops on both sides, a fan of iron with the name. Returns the opening and the recess behind it."""
    q = round_top(w, high, x, -.05, 9) if arch else box(x - w / 2, -.05, x + w / 2, high)
    spring = high - w / 2 if arch else high - 1.1
    m.relief(F, box(x - w / 2, -.05, x + w / 2, high), -deep - .05, -deep, DARK, sides=False)
    m.relief(F, box(x - w * .34, .0, x + w * .34, spring * .84), -deep, -deep + .06, WOOD)                             # glass doors, the light of the way through behind them
    for t in (-.24, -.08, .08, .24):
        m.relief(F, box(x + w * t - w * .065, .25, x + w * t + w * .065, spring * .6), -deep + .06, -deep + .08, GLOW if abs(t) < .1 else GLASS, sides=False)
        m.relief(F, box(x + w * t - w * .065, spring * .64, x + w * t + w * .065, spring * .79), -deep + .06, -deep + .08, GLASS, sides=False)
    for z in (.9, 2.1):                                                        # globes of milk glass
        m.block(F, x - .015, x + .015, spring * .86, spring, -z - .015, -z + .015, IRON)
        m.buds(F.at([x, spring * .82], -z), .2, GLOW)
    for e in (-1, 1):
        G, l = between(F.at([x + e * w / 2, 0], 0 if e < 0 else -deep)[:2], F.at([x + e * w / 2, 0], -deep if e < 0 else 0)[:2])
        m.relief(G, box(-l / 2, -.05, l / 2, spring), -.02, .0, WOOD, sides=False)
        m.relief(G, box(-l / 2 + .3, .6, l / 2 - .3, spring - .9), 0, .03, GLASS, sides=False)
        m.relief(G, box(-l / 2 + .3, spring - .75, l / 2 - .3, spring - .45), 0, .03, CREAM, sides=False)
    slab(m, out_of(F, x - w / 2, x + w / 2, -deep, 0), spring if arch else high, STONE, up=False)
    slab(m, out_of(F, x - w / 2, x + w / 2, -deep, 0), .02, STONE)
    if arch:
        fan = q.intersection(box(x - w, spring, x + w, high + 1))
        ribs = [disc(x, spring, r, 10).difference(disc(x, spring, r - .05, 10)) for r in np.arange(.5, w / 2, .5)] + [shapely.affinity.rotate(box(x + .25, spring - .02, x + w, spring + .03), t, origin=(x, spring)) for t in range(0, 181, 15)]
        m.relief(F, shapely.union_all(ribs).intersection(fan), -.35, -.3, IRON)
        m.relief(F, fan, -.42, -.4, GLASS, sides=False)
        m.relief(F, q.buffer(.3).difference(q).intersection(box(x - w, 0, x + w, high + 2)), 0, .14, finish)
    size = min(size, (w - .3) / (len(name) * .86))
    y = spring - size * 1.7 if sign is None else sign
    m.block(F, x - w / 2 + .05, x + w / 2 - .05, y, y + size * 1.7, -.3 if sign is None else .0, -.16 if sign is None else .16, IRON)
    letters(m, F, name, x, y + size * .35, size, -.15 if sign is None else .17, .03, .14, GILT)
    return q


def fronted(m, F, l, top, ways, others, finish=STONE, deep=.6, low=-1.5):
    """A wall with openings of any shape: `ways` are left open, `others` = (shape, fill)."""
    cut = shapely.union_all([*ways, *(q for q, _ in others)])
    m.relief(F, box(-l / 2, low, l / 2, top).difference(cut), -deep, 0, finish, back=True)
    for q, fill in others:
        a, b, c, d = q.bounds
        FR.filling(m, F, q, (a + c) / 2, b, c - a, d - b, fill, -deep + .2, .15)


def vivienne(m, plans, site):
    """The Galerie Vivienne (1826): an arch between two women under the balcony of Rue des Petits-Champs, long glass roofs behind, a second and a third entrance on Rue de la Banque and Rue Vivienne."""
    whole = whole_of(plans, .4)
    kind = dict(pitch=3.7, rows=[dict(y=.6, high=3.0, wide=1.6), dict(y=6.6, high=2.6, wide=1.4), dict(y=10.4, high=2.4, wide=1.3), dict(y=14.2, high=2.0, wide=1.3)], ledges=[(5.9, .3, .2), (13.6, .2, .16), (17.4, .5, .5)])
    low = box(-86.6, -10.4, -44.5, 11.3)
    wing = lambda p, n, l: None if n[0] > .8 and p[0] > -5 and abs(p[1]) < 12 else kind
    block(m, whole, site, wing, 18.0, mansard(18.0, 3.0, 1.4, 1.0, 6), [(low, 8.0, FLAT, PLAIN)], court=COURT)
    F, l = between((0, -11.4), (0, 11.3))
    others = [(FR.segment(3.6, 5.4, .8, x, .1), "shop") for x in (-9.0, -4.8, 4.8, 9.0)]
    up = [(round_top(1.35, 3.0, x, 7.0, 7), "fine") for x in np.arange(-3, 4) * 3.1] + [(box(x - .65, 11.6, x + .65, 14.0), "win") for x in np.arange(-3, 4) * 3.1] + [(box(x - .6, 15.2, x + .6, 16.9), "win") for x in np.arange(-3, 4) * 3.1]
    way = passage(m, F, 0, 3.2, 5.2, "GALERIE VIVIENNE")
    fronted(m, F, l, 18.0, [way], [*others, *up])
    for q, _ in others:
        x = q.centroid.x
        m.relief(F, q.buffer(.2).difference(q).intersection(box(-20, .1, 20, 9)), 0, .1)
        m.block(F, x - 1.7, x + 1.7, 3.1, 3.5, -.3, .1, WOOD)                         # wood fronts of the shops, windows of the mezzanine above
        for t in (-1.7, -.57, .57, 1.7):
            m.block(F, x + t - .06, x + t + .06, .1, 5.0, -.3, .04, WOOD)
    for e in (-1, 1):
        figure(m, F, e * 2.0, 3.6, .3, 2.2, "nymph_urn" if e < 0 else "nymph_globe")
        m.block(F, e * 2.0 - .4, e * 2.0 + .4, 3.2, 3.6, 0, .7)
    m.ledge(F, -l / 2, l / 2, 6.1, .35, 0, .9)
    FR.railing(m, F, -l / 2 + .1, l / 2 - .1, 6.2, .95, 0, .85, slab=False)
    for y, t, o in ((11.0, .25, .2), (14.7, .22, .18), (18.0, .6, .6)):
        m.ledge(F, -l / 2, l / 2, y, t, 0, o)
    glass_roof(m, (-44.8, -1.8), (-86.4, -1.8), 2.3, 9.6, 11.0, 2.2, PANE, 8.0)
    glass_roof(m, (-8.2, 0.0), (-21.0, 0.0), 1.8, 18.4, 19.4, 2.2, PANE, 18.0)
    for a, b, sign in (((-105.8, -4), (-105.75, 4), "GALERIE VIVIENNE"),):
        G, k = between(b, a)
        passage(m, G.moved(z=.45), 0, 3.0, 4.6, sign, .4)
    return whole.difference(box(-3.2, -1.6, 1, 1.6))


def colbert(m, plans, site):
    """The Galerie Colbert (1826), the rival next door: a front of arches, a way with a glass roof, and a rotunda under a dome of glass. In 1984 it stood empty and was about to be rebuilt."""
    way = box(-3.2, 2.5, 1, 6.1)
    whole = whole_of(plans, .4)
    kind = dict(pitch=3.9, rows=[dict(y=.5, high=3.4, wide=2.4, top="arch", fill="fine"), dict(y=6.4, high=2.8, wide=1.4, crown="flat"), dict(y=10.6, high=2.4, wide=1.35), dict(y=14.2, high=1.9, wide=1.3)], ledges=[(5.4, .4, .4), (13.6, .25, .2), (17.0, .6, .6)], dormers=dict(DORMERS, kind="zinc"))
    courts = [box(-64.0, -5.4, -41.9, 14.6), box(-25.0, -4.6, -7.8, 14.6)]
    hall = Point(-73.8, 4.5).buffer(6.6, quad_segs=4)
    block(m, whole, site, lambda p, n, l: None if n[0] > .8 and p[0] > -5 else kind, 17.6, mansard(17.6, 3.2, 1.4, 1.0, 6), [(courts[0], 4.4, FLAT, None), (courts[1], 4.4, FLAT, None), (hall, 16.0, None, PLAIN)], court=COURT)
    F, l = between((0, -21.8), (0, 21.8))
    x0 = 4.3
    xs = [x for x in np.arange(-19.6, 21, 4.0) if abs(x - x0) > 3.0]
    q = passage(m, F, x0, 3.4, 5.4, "GALERIE COLBERT")
    all_ = np.arange(-19.6, 21, 4.0)
    others = [(round_top(2.8, 4.6, x, .1, 9), "shop") for x in xs] + [(round_top(1.7, 3.2, x, 6.9, 7), "fine") for x in all_] + [(box(x - .7, 11.4, x + .7, 13.7), "win") for x in all_] + [(box(x - .65, 14.7, x + .65, 16.4), "win") for x in all_]
    fronted(m, F, l, 17.6, [q], others)
    for x in all_[:-1] + 2.0:
        if abs(x - x0) > 2.6:
            LV.pilaster(m, F, x, .55, .1, 5.2, .15)
        LV.pilaster(m, F, x, .5, 6.4, 10.8, .15)
    for y, t, o in ((5.7, .4, .5), (11.0, .35, .35), (14.3, .22, .18), (17.6, .7, .7)):
        m.ledge(F, -l / 2, l / 2, y, t, 0, o)
    for e in (-1, 1):
        column(m, F.at([x0 + e * 2.2, .1], .5), .26, 5.2, CLAY)
    m.block(F, x0 - 2.7, x0 + 2.7, 5.3, 5.9, 0, .9)
    glass_roof(m, (-7.9, 4.2), (-24.9, 4.2), 3.0, 9.4, 11.0, 2.2, PANE, 4.4)
    glass_roof(m, (-42.0, 4.2), (-63.9, 4.2), 3.0, 9.4, 11.0, 2.2, PANE, 4.4)
    m.lathe((-73.8, 4.5, 0), [(6.8, 15.9), (6.8, 16.6), (6.4, 16.8), (5.6, 18.8), (4.0, 20.4), (1.6, 21.3), (0, 21.4)], 20, PANE)
    for a in np.arange(20) * 2 * np.pi / 20:
        d = arr(np.cos(a), np.sin(a), 0)
        s = arr(-d[1], d[0], 0) * .06
        p = [arr(-73.8, 4.5, 0) + d * r + arr(0, 0, y + .05) for r, y in ((6.5, 16.8), (5.7, 18.8), (4.1, 20.4), (1.7, 21.3))]
        m.quads(np.array([[a_ - s, a_ + s, b_ + s, b_ - s] for a_, b_ in zip(p[:-1], p[1:])]), np.tile(d * .6 + arr(0, 0, .8), (3, 1)), IRON)
    return whole.difference(way)


def panoramas(m, plans, site):
    """The oldest of the arcades (1800), named after the painted views in two round towers that stood here: its mouth on the Boulevard Montmartre, in a house of flats."""
    way = box(-3.2, -1.5, 1, 1.6)
    whole = whole_of(plans, .4)
    kind = immeuble((4.6, 7.6, 10.8, 13.9, 17.0, 20.0), 22.8, pitch=3.0, rails=(1, 4), each=(2, 3), crowns=(1,), ground=None)
    block(m, whole, site, lambda p, n, l: None if n[0] > .8 and p[0] > -5 else COURT, 23.4, mansard(23.4, 2.6, 1.2, .8, 5), (), court=COURT)
    F, l = between((0, -6.0), (0, 6.1))
    FR.front(m, (0, -6.0), (0, 6.1), dict(kind, bays=4), 23.4, 4.4)
    q = passage(m, F, .05, 3.0, 3.9, "PASSAGE DES PANORAMAS", arch=False, size=.34, sign=3.25)
    m.relief(F, box(-l / 2, -1.5, l / 2, 4.4).difference(q).difference(box(-5.4, .3, -2.1, 3.4)).difference(box(2.2, .3, 5.5, 3.4)), -.5, 0, WOOD, back=True)
    for x in (-3.75, 3.85):
        FR.filling(m, F, box(x - 1.65, .3, x + 1.65, 3.4), x, .3, 3.3, 3.1, "shop", -.3, .1)
    canopy(m, out_of(F, -1.9, 2.0, .05, 1.6), 4.0, .2, IRON, GLOW)
    chimneys(m, [(-6, -5.0, (1, 0), 2.6), (-16, 3.6, (1, 0), 2.6)], 24, 28.6)
    return whole.difference(way)


def jouffroy(m, plans, site):
    """1846: the arcade across the boulevard, under a hotel whose lower front stands before the taller house, with the wax museum beside its mouth."""
    way = box(-3.2, -1.8, 1, 1.8)
    whole = whole_of(plans, .4)
    front = box(-9.4, -15.6, .1, 13.4).intersection(whole.buffer(.05))
    kind = dict(pitch=3.4, rows=[dict(y=13.0, high=2.1, wide=1.3, rail=1), dict(y=16.2, high=2.1, wide=1.3, rail=1), dict(y=19.4, high=1.9, wide=1.3)], ledges=[(15.7, .22, .18), (22.4, .5, .5)], dormers=dict(DORMERS))
    side = dict(pitch=3.4, rows=[dict(y=y, high=2.0, wide=1.2) for y in (1.2, 5.0, 8.4, 11.6, 14.8, 18.0)], ledges=[(22.4, .4, .4)])
    block(m, whole, site, lambda p, n, l: (kind if p[0] > -12 else side) if n[0] > .8 else side, 23.0, mansard(23.0, 2.8, 1.3, .9, 5.5), [(front, 11.2, FLAT, lambda p, n, l: None if n[0] > .8 else PLAIN)], court=COURT)
    F, l = between((0, -15.6), (0, 13.4))
    x0 = (0 - (-15.6 + 13.4) / 2)
    xs = [x for x in np.linspace(-l / 2 + 2.1, l / 2 - 2.1, 7)]
    q = passage(m, F, x0, 3.6, 5.6, "PASSAGE JOUFFROY", size=.4)
    ground = [(FR.segment(3.2, 5.2, .7, x, .1), "shop") for x in xs if abs(x - x0) > 3.2]
    up = [(round_top(1.9, 3.3, x, 6.9, 8), "fine") for x in xs]
    fronted(m, F, l, 11.2, [q], [*ground, *up])
    for q_, _ in up:
        x = q_.centroid.x
        m.relief(F, q_.buffer(.22).difference(q_).intersection(box(-30, 6.9, 30, 12)), 0, .1)
        FR.railing(m, F, x - 1.2, x + 1.2, 6.8, .95, 0, .3)
    m.ledge(F, -l / 2, l / 2, 6.2, .45, 0, .45)
    m.ledge(F, -l / 2, l / 2, 11.2, .6, 0, .6)
    balustrade(m, F, -l / 2, l / 2, 11.3, .95, -.05, 4)
    glass_roof(m, (-22.0, -.3), (-40.0, -.3), 2.6, 9.4, 11.0, 2.2, PANE, 6.0)
    chimneys(m, [(-14, -14.0, (1, 0), 2.6), (-14, 14.0, (1, 0), 2.6), (-32, 14.0, (0, 1), 2.6)], 24, 28.8)
    return whole.difference(way)


#       place, direction of u, height of its ground, ids of the houses it replaces
PLACES = {
    "bonmarche": (650443.5, 6861381.5, -59.6, 35.87, ("0000000241934725",)),
    "bhv": (652530.8, 6862108.6, -109.1, 34.27, ("0000000245157422", "0000000000162547")),
    "potin_rennes": (650485.6, 6860821.0, -33.2, 44.41, ("0000000241929256",)),
    "potin_sebasto": (652477.5, 6863105.5, 71.7, 35.09, ("0000000245192919",)),
    "lyonnais": (651341.9, 6863671.8, 103.7, 37.07, ("0000000253245860", "0000000253245868")),
    "escompte": (652048.1, 6863783.1, -102.6, 34.46, ("0000000245194281",)),
    "generale": (650990.3, 6863868.6, 140.5, 33.8, ("0000000245183526",)),
    "postes": (651792.6, 6862930.4, 160.7, 35.02, ("0000000245185580",)),
    "lutetia": (650627.6, 6861434.1, -169.8, 36.89, ("0000000241934545",)),
    "george5": (648713.7, 6863423.6, 3.0, 41.18, ("0000000245167347", "0000000245167344", "0000000245166864", "0000000245166591")),
    "plaza": (648969.9, 6863135.3, -52.4, 31.07, ("0000000245166347",)),
    "ritz": (650776.4, 6863320.6, -34.2, 33.2, ()),
    "vivienne": (651543.7, 6863111.4, -110.1, 36.82, ("0000000245184060",)),
    "colbert": (651511.9, 6863121.0, -110.3, 36.55, ("0000000245184058",)),
    "panoramas": (651729.9, 6863698.9, 75.6, 37.67, ("0000000245183657",)),
    "jouffroy": (651728.1, 6863736.1, -104.4, 37.29, ("0000000245184102",)),
}


def build(name, homes, survey, part=None):
    return HM.sited(PLACES[name], globals()[name], homes, survey, part)
