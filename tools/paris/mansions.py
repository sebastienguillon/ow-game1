"""Mansions, ministries, abbeys, hospitals and schools for bake.py, from a few numbers each.

`block` draws a building from its ground plan in the register: walls with a kind of front (a dict for fronts.front), a roof, and parts that stand higher or lower.
It finds out by itself where a neighbour's house stands against a wall (left bare) and which walls look into a closed court.
Heights come from the laser scan, storeys and bays from photos. Local coordinates (m): u points out of the main front unless a building says otherwise, v to the left of it, z up.
"""
import numpy as np
import shapely
from shapely.geometry import LineString, Point, Polygon, box

import churches_parish as CP
import fronts as FR
import louvre as LV
import palaces as PA
from churches import GOLD, SLATE, between, column, pediment, plane, rotate_plan
from fronts import figure, front, gallery, slab, steep, walls
from monuments_west import shell
from notre_dame import DARK, GLASS, IRON, LEAD, STONE, UP, WOOD, Frame, disc
from palaces import FLAT

USES = (CP, FR)
PLAIN = dict(rows=[])
COURT = dict(pitch=3.8, rows=[dict(y=y, high=2.0, wide=1.2, frame=.1) for y in (1.0, 4.6, 8.4, 12.0, 15.4)])
arr = lambda *q: np.array(q, float)


class Site:
    """What stands around a building: `near`, the neighbours' ground plans in its own axes; `yards`, the closed courts between them."""
    def __init__(self, near, plans):
        self.near = shapely.union_all(near) if near else Polygon()
        self.close = shapely.prepared.prep(self.near.buffer(.25))
        filled = shapely.union_all([self.near, *plans.values()]).buffer(1.6, join_style="mitre").buffer(-1.6, join_style="mitre")
        self.yards = shapely.union_all([Polygon(r).buffer(.3) for g in shapely.get_parts(filled) if g.geom_type == "Polygon" for r in g.interiors])
        shapely.prepare(self.yards)

    def runs(self, a, b, n):
        """A wall in pieces: (from, to, whether a house stands against it)."""
        l = float(np.hypot(*(b - a)))
        t = (np.arange(max(int(l / .5), 1)) + .5) / max(int(l / .5), 1)
        own = [self.close.contains(Point(a + (b - a) * q + n * .55)) for q in t]
        cut, start = [], 0
        for k in range(1, len(t) + 1):
            if k == len(t) or own[k] != own[start]:
                cut.append([start / len(t), k / len(t), own[start]])
                start = k
        k = 0
        while len(cut) > 1 and k < len(cut):                      # pieces shorter than 1.5 m go with what is beside them
            if (cut[k][1] - cut[k][0]) * l < 1.5:
                j = k - 1 if k else 1
                cut[j][0], cut[j][1] = min(cut[j][0], cut[k][0]), max(cut[j][1], cut[k][1])
                cut.pop(k)
                k = 0
            else:
                k += 1
        out = []
        for p, q, w in cut:
            if out and out[-1][2] == w:
                out[-1][1] = q
            else:
                out.append([p, q, w])
        return [(a + (b - a) * p, a + (b - a) * q, w) for p, q, w in out]


def whole_of(plans, calm=.3):
    whole = shapely.union_all(list(plans.values())).buffer(.06, join_style="mitre").buffer(-.06, join_style="mitre")
    return shapely.union_all([g.simplify(calm) for g in shapely.get_parts(whole) if g.area > 8])


def block(m, whole, site, kind, top, roof=FLAT, parts=(), court=COURT, low=-1.5, gates=(), bare=3.2, tails=True):
    """kind and court: a front, or a function of (middle, direction, length) that gives one, or None for a wall that is drawn elsewhere. parts: (ground plan, top, roof, kind or None), cut out of the whole.
    roof: steps (distance from the edge, height), FLAT, or None. gates: (place, width, height, fill)."""
    cut = shapely.union_all([p[0].buffer(.01, join_style="mitre") for p in parts]) if parts else None
    rest = whole.difference(cut) if parts else whole
    if parts:
        rest = shapely.union_all([g for g in shapely.get_parts(rest) if g.area > 6])
    pick = lambda k, *q: k(*q) if callable(k) else k

    def draw(own):
        def wall(a, b, over, top, n):
            for p, q, taken in site.runs(a, b, n) if over is None else [(a, b, False)]:
                mid, l = (p + q) / 2, float(np.hypot(*(q - p)))
                inner = site.yards.intersects(Point(mid + n * .8))
                s = pick(court if inner and court is not None else own, mid, n, l)
                if taken:
                    s = dict(PLAIN, finish=(s or {}).get("finish", STONE), trim=(s or {}).get("trim", STONE))
                if s is None:
                    continue
                if over is not None and top - over < bare:
                    s = dict(PLAIN, finish=s.get("finish", STONE), trim=s.get("trim", STONE), ledges=s.get("ledges", [])[-1:])
                elif l < 2.0 or taken:
                    s = dict(PLAIN, finish=s.get("finish", STONE), trim=s.get("trim", STONE), ledges=() if taken else s.get("ledges", ()), rough=() if taken else s.get("rough", ()))
                mine = [(float((arr(*g[0]) - mid) @ (q - p) / l), *g[1:]) for g in gates if abs((arr(*g[0]) - p) @ n) < 1.3 and g[1] / 2 < (arr(*g[0]) - p) @ (q - p) / l < l - g[1] / 2] if over is None else ()
                front(m, p, q, s, top, low if over is None else over, len(m.p), mine)
        return wall
    shell(m, [(rest, top, roof, draw(kind)), *((shape.intersection(whole) if tails else shape, t, r, draw(k or kind)) for shape, t, r, k in parts)])
    return rest


def immeuble(levels, top, pitch=3.1, wide=1.25, rails=(0,), out=.7, crowns=(), ground=dict(high=3.2, wide=2.3, fill="shop", frame=0), ledges=(), **more):
    """A house of flats on a street: shops below, then storeys whose floors are `levels`; rails: which of them have a balcony all along, the others with windows have a rail each if `each` is given."""
    each = more.pop("each", ())
    rows = [dict(dict(y=.25), **ground)] if ground else []
    for k, (y, over) in enumerate(zip(levels, [*levels[1:], top])):
        balcony = k in rails or k - len(levels) in rails
        rows.append(dict(y=y + (.05 if balcony or k in each else .55), high=over - y - (.95 if balcony or k in each else 1.35), wide=wide, crown="flat" if k in crowns else None, rail=2 if balcony else 1 if k in each else 0, out=out if balcony else .22))
    bands = [(y - .32, .26, out + .1 if k in rails or k - len(levels) in rails else .16) for k, y in enumerate(levels)]
    return dict(dict(pitch=pitch, rows=rows, ledges=[*bands, (top - .4, .4, .5), *ledges]), **more)


def mansard(top, high=4.0, deep=1.5, more=1.6, wide=5.5):
    return [(.35, top + .25), (.35 + deep, top + .25 + high), (wide, top + .25 + high + more)]


def hip(top, ridge, half, over=.35):
    """A plain roof: from the edge of the walls to the ridge, `half` a wing's width away."""
    return [(over, top + .25), (half, ridge)]


def chimneys(m, places, low, top):
    for u, v, along, wide in places:
        FR.chimney(m, u, v, along, wide, low, top)


# --- The abbey of the Val-de-Grâce ----------------------------------------------------------------------------------------------------------------

CLOISTER = dict(pitch=4.35, rows=[dict(y=.55, high=4.2, wide=2.7, top="arch", fill="fine", deep=.5), dict(y=5.95, high=3.9, wide=2.5, top="arch", fill="fine", deep=.5), dict(y=11.4, high=1.6, wide=1.1), dict(y=13.75, high=.9, wide=1.0, top="eye")],
    order=[(-.5, 10.3, 1.05, .5, "strip")], ledges=[(5.3, .3, .2), (10.4, .4, .3), (15.1, .5, .5)], dormers=dict(kind="stone", y=.5, wide=1.15, high=1.6))
CELLS = dict(pitch=4.2, rows=[dict(y=.9, high=3.0, wide=1.45, top="seg"), dict(y=5.9, high=3.0, wide=1.45), dict(y=10.9, high=2.5, wide=1.4)], ledges=[(4.9, .3, .2), (10.0, .3, .2), (15.1, .5, .5)], dormers=dict(kind="stone", y=.5, wide=1.1, high=1.5, every=2, inner=True))


def abbey(m, plans, site):
    """Four wings around a cloister of two storeys, with a small pavilion on columns at the garden's corner. u points to the garden, v to the church."""
    whole = whole_of(plans, .4)
    kind = lambda p, n, l: CLOISTER if abs(p[0]) < 24 and abs(p[1]) < 20 else CELLS
    corner = [(box(32.3, 24.1, 42, 35), 14.2, hip(14.2, 18.8, 5), None), (box(32.0, -36, 42, -24), 14.2, hip(14.2, 18.4, 5), None)]
    block(m, whole, site, kind, 15.6, [(.35, 15.85), (4.6, 19.7), (7.6, 20.5)], corner, court=kind)
    for v0, v1 in ((24.4, 33.9),):                                 # Anne of Austria's pavilion: banded columns before it
        F, l = between((41.0, v0), (41.0, v1))
        for x in (-l / 2 + .5, -1.6, 1.6, l / 2 - .5):
            column(m, F.at([x, .2], .75), .42, 5.0)
            for y in np.arange(.9, 4.6, .95):
                m.block(F, x - .5, x + .5, y, y + .45, .2, 1.28)
        m.block(F, -l / 2, l / 2, 5.2, 5.9, 0, 1.4)
        LV.balustrade(m, F, -l / 2, l / 2, 5.9, .9, 1.1, 2.4)
        pediment(m, F, 0, 14.4, 3.2, 1.7, .3, .5)
    chimneys(m, [(-25, 24, (0, 1), 3), (5, 24, (0, 1), 3), (25, -5, (1, 0), 3), (0, -24, (0, 1), 3), (-28, -8, (1, 0), 3)], 19.0, 22.6)
    m.lathe((-1.3, 0, 0), [(4.6, -.5), (4.6, .55), (4.1, .55), (4.1, .3), (0, .3)], 24, STONE)
    return whole.union(Point(-1.3, 0).buffer(4.6, quad_segs=5))


#       place, direction of u, height of its ground, ids of the houses it replaces
PLACES = {
    "abbey": (651684.0, 6860179.0, -24.4, 52.7, ("0000000241929783", "0000000253232421"))}


def sited(place, make, homes, survey, part=None):
    """palaces.placed for a script that wants to know its neighbours."""
    x, y, angle, _, ids = place
    a = np.radians(angle)
    turn = arr([np.cos(a), np.sin(a)], [-np.sin(a), np.cos(a)])
    mine = [survey[k] for k in ids if k in survey]
    zone = shapely.union_all(mine) if mine else Point(x, y)
    near = [shapely.transform(g, lambda q: rotate_plan(q - [x, y], turn)).buffer(0) for g, _ in homes if g.distance(zone) < 30 and g.intersection(zone).area < .5 * g.area]
    return PA.placed(place, lambda m, plans: make(m, plans, Site(near, plans)), homes, survey, part)


def build(name, homes, survey, part=None):
    return sited(PLACES[name], globals()[name], homes, survey, part)
