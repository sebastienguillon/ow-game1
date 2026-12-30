"""Fronts, portals, spires and clocks of single churches, for churches_parish.py, which asks for them by name (`face`, `extra` or `also` in its SIZES), and for the
churches that have a script of their own.

The first part holds the tools: windows with flames or roses of stone (bay), deep doors with saints (gate), spires with holes in them (pierced), saints under small
roofs (niche). A front gets the board F with its middle in x = 0, w metres to both sides, the height of its walls and that of the ridge behind it.
"""
import math
import sys

import numpy as np
import shapely
from shapely.geometry import LineString, Point, Polygon, box

import churches
import churches_parish as CP
import figures
import fronts as FR
from churches import SLATE, TILE, between, column, opening, pediment, plane, round_top, tent
from churches_west import TRAVERTINE
from fire_stations import GATE_GREEN as GREEN
from monuments import SCARLET, station_clock, steps
from monuments_east import BRICK
from monuments_south import AZURE, CONCRETE
from notre_dame import DARK, GLASS, IRON, LEAD, STONE, UP, WOOD, Frame, disc, gable, pointed, rose, wall
from palaces import VERDIGRIS
from towers import BROWN

churches.USES = (sys.modules[__name__], figures, FR)                    # two of its churches are drawn here
BRONZE, CLAY, GOLD = CP.BRONZE, CP.CLAY, 8
FOOT_, TW_floor = -1.5, CP.TW.floor
IVORY, OCHRE, MIMOSA = 40, 45, 30


# --- Tools ------------------------------------------------------------------------------------------------------------------------------------

def head(w, spring, high, x=0.0, y=0.0, n=8, round_=False):
    """The outline of an opening: pointed, or with a half circle on top."""
    return round_top(w, high, x, y, n) if round_ else pointed(w, spring, high, x, y, n)


def flames(w, spring, high, x, y, n, bar=.12):
    """The bars of a window of about 1500: above its n lights they wave apart and together, and leave holes like flames."""
    s, t = w / n, np.linspace(0, 1, 6)
    step, wave = s * 1.15, (1 - np.cos(np.pi * t)) / 2
    lines = [LineString([(x - w / 2 + i * s, y), (x - w / 2 + i * s, y + spring)]) for i in range(1, n)]
    for k in range(int((high - spring) / step) + 2):
        for i in range(n + 1):
            a = x - w / 2 + (i + (k % 2) * .5) * s
            for e in (-.5, .5):
                lines.append(LineString(np.column_stack([a + e * s * wave, y + spring - s * .25 + (k + t) * step])))
    return shapely.union_all(lines).buffer(bar / 2, cap_style="flat")


def ringed(w, spring, high, x, y, n, bar=.12, cut=8):
    """The bars of a window of the 13th century: n lancets, two or one of them under each arch, and a rose above."""
    whole, s = pointed(w, spring, high, x, y, 8), w / n
    r = min(w * .27, (high - spring) * .62)
    c = y + spring + (high - spring) * .40 + (0 if n > 2 else s * .1)
    glass = [pointed(s - bar, max(c - r - y - s * (1.1 if n > 2 else .7), s * .4), max(c - r - y - s * (.2 if n > 2 else -.02), s), x + (i - (n - 1) / 2) * s, y, 4) for i in range(n)]
    glass.append(rose(x, c, r - bar * .5, cut) if r > .9 else disc(x, c, r - bar * .5, 4).difference(shapely.union_all([disc(x + r * math.cos(a), c + r * math.sin(a), r * .28, 2) for a in np.arange(4) * math.pi / 2 + math.pi / 4])))
    if n > 2:
        for e in (-1, 1):
            glass.append(disc(x + e * w * .33, y + spring - (.02 * w), w * .075, 3))
    return whole.difference(shapely.union_all(glass))


def bay(m, F, w, spring, high, x=0.0, y=0.0, n=3, z=0.0, deep=.6, kind="flames", finish=STONE, trim=.3, glass=GLASS, hood=None, bar=.12, round_=False):
    """A large window with bars of stone. Returns its hole. kind: flames, ringed, or lights (plain bars); hood: how far a moulding with leaves rises above its arch."""
    hole = head(w, spring, high, x, y, 8, round_)
    if kind == "lights":
        bars = shapely.union_all([LineString([(x + (i - n / 2) * w / n, y), (x + (i - n / 2) * w / n, y + high)]) for i in range(1, n)] + [LineString([(x - w / 2, q), (x + w / 2, q)]) for q in np.arange(y + w * .5, y + high, w * .6)]).buffer(bar / 2, cap_style="flat")
    else:
        bars = (flames if kind == "flames" else ringed)(w, spring, high, x, y, n, bar)
    edge = hole.difference(hole.buffer(-bar, join_style="mitre"))
    m.relief(F, bars.intersection(hole).union(edge), z - deep, z - deep + .2, finish)
    m.relief(F, hole, z - deep, z - deep + .02, glass, sides=False)
    if trim:
        ring = hole.buffer(trim, join_style="mitre", quad_segs=2).difference(hole).intersection(box(x - w, y - trim, x + w, y + high * 2))
        m.relief(F, ring, z - .05, z + .14, finish)
        m.ledge(F, x - w / 2 - trim, x + w / 2 + trim, y - trim - .1, .3, z, .25, finish)
    if hood:                                                                                              # an arch that swings up into a point with a flower on it
        t = np.linspace(0, 1, 9)
        for e in (-1, 1):
            c = np.column_stack([x + e * (w / 2 + trim) * (1 - t) ** (.75), y + spring + (high - spring + trim) * np.sin(t * math.pi / 2) ** .9 + hood * t ** 5])
            m.relief(F, LineString(c).buffer(.11, cap_style="flat"), z, z + .3, finish)
            m.buds(F.at(c[1:-1] + [e * .16, .12], z + .2), (.13, .13, .17), finish)
        m.buds(F.at([[x, y + high + trim + hood + .15], [x, y + high + trim + hood + .5]], z + .2), (.24, .2, .22), finish)
    return hole


def canopy(m, F, x, y, z, wide, high, finish=STONE):
    """The little roof of stone over a saint."""
    m.lathe(F.at([x, y], z), [(wide * .42, 0), (wide * .55, .06), (wide * .55, high * .22), (wide * .38, high * .26), (wide * .34, high * .42), (.02, high)], 6, finish, True, .26)


def niche(m, F, x, y, z, high, luck=0, finish=STONE, name=None, roof=True, out=.38, ground=None):
    """A saint on a bracket before a wall, y at the feet, under a roof."""
    r = high * .17
    m.lathe(F.at([x, y], z + out), [(.05, -r * 2.2), (r * .7, -r * 1.2), (r * 1.25, -r * .5), (r * 1.25, 0), (0, 0)], 8, finish)
    figures.put(m, F, name or figures.one("church", luck), x, y, z + out, high, finish if ground is None else ground, flip=name is None and luck % 3 == 1, version="light")
    if roof:
        canopy(m, F, x, y + high * 1.12, z + out, high * .42, high * .75, finish)


def gate(m, F, x, w, spring, high, n=3, luck=0, z=0.0, y=0.0, lintel=None, saints=None, field="carved", pier=False, step=.38, narrow=None, round_=False, finish=STONE, leaf=WOOD,
         ground=None, robes=None, iron=True, leaves_=True):
    """A deep door: n arches in one another over shafts, with leaves in their hollows. Returns its hole.
    lintel: the height of the leaves of the door; saints: (their feet, their height) between the shafts on both sides; field: what fills the arch above the lintel: carved (Christ, two who
    kneel, a row below them), window, or nothing; ground, robes: the colours of that field, if it is painted or a mosaic; pier: a pillar with a saint between the leaves."""
    d = narrow or min(w * .085 + .12, w * .265 / n)
    shape = lambda k: head(w - 2 * k * d, spring, high - k * d * 1.35, x, y, 8, round_)
    lintel = lintel or spring * .92
    for k in range(n):
        a, b = shape(k), shape(k + 1)
        m.relief(F, a.difference(b), z - (k + 1) * step, z - k * step, finish)
        c = np.array(b.exterior.coords)
        c = c[c[:, 1] > y + spring * 1.01]
        c = c[np.argsort(np.arctan2(c[:, 1] - y - spring, c[:, 0] - x))]
        line = LineString(c)
        if leaves_:
            q = max(int(line.length / (d * 1.5)), 5)
            at = shapely.get_coordinates(line.interpolate((np.arange(q) + .5) / q, normalized=True))
            m.buds(F.at(at + (at - [x, y + spring]) * .05, np.full(q, z - k * step - .02)), (d * .34, d * .34, d * .5), finish)
        for e in (-1, 1):
            sx = x + e * (w / 2 - k * d)
            m.lathe(F.at([sx, y], z - k * step), [(d * .42, 0), (d * .42, .35), (d * .22, .5), (d * .22, spring - d * 1.4), (d * .45, spring - d * .5), (d * .45, spring)], 6, finish)
            if saints and k < n - 1 + (n == 1):
                foot, tall = saints
                qx, qz = x + e * (w / 2 - (k + .55) * d), z - (k + .45) * step
                m.lathe(F.at([qx, y], qz), [(d * .55, 0), (d * .55, foot - .25), (d * .72, foot - .12), (d * .72, foot)], 6, finish, True)
                figures.put(m, F, figures.one("church", luck * 5 + k * 2 + e), qx, y + foot, qz + .05, tall, finish, turn=-e * 28, flip=k % 2 == 1, version="light")
                canopy(m, F, qx, y + foot + tall * 1.08, qz + .05, d * 1.5, tall * .5, finish)
    inner, back = shape(n), z - n * step
    iw = w - 2 * n * d
    if field == "window":
        bay(m, F, iw, spring - lintel, inner.bounds[3] - y - lintel, x, y + lintel, 3 if iw > 2 else 2, back + .3, .4, "flames", finish, 0)
    elif field:
        over = inner.intersection(box(x - w, y + lintel, x + w, y + high + 1))
        m.relief(F, over, back - .3, back - .24, finish if ground is None else ground, sides=False)
        m.relief(F, over.difference(over.buffer(-.1)), back - .3, back - .1, finish)
        if field == "carved":
            room = inner.bounds[3] - y - lintel
            put = lambda name, u, v, tall, **k: figures.put(m, F, name, x + u, y + lintel + v, back - .16, tall, k.pop("dye", finish if robes is None else robes[k.pop("i", 0) % len(robes)]), version="light", **k)
            low = room * .36 if room > 1.7 and robes is None else 0
            if low:
                q = max(int(iw / (low * .52)), 2)
                for i in range(q):
                    put(figures.one("church", luck + i * 3), (i - (q - 1) / 2) * iw * .9 / q, .06, low * .92, flip=i % 2 == 1)
                m.block(F, x - iw / 2, x + iw / 2, y + lintel + low, y + lintel + low + .12, back - .3, back - .04, finish)
            tall = (room - low) * .92
            put("seated_robe", 0, low + .12, tall * 1.05)
            for e in (-1, 1):
                if iw * .3 > tall * .22:
                    put(figures.one("church", luck + 7 + e), e * iw * .27, low + .12, tall * .62, turn=e * -40, flip=e > 0, **({"i": 1 + (e > 0)} if robes else {}))
    m.block(F, x - iw / 2, x + iw / 2, y + lintel - .22, y + lintel, back - .3, back + .02, finish)
    m.block(F, x - iw / 2, x + iw / 2, y - .5, y + lintel - .22, back - .42, back - .34, leaf)
    if pier and iw > 1.9:
        m.block(F, x - .2, x + .2, y, y + lintel, back - .34, back, finish)
        figures.put(m, F, "madonna", x, y + lintel * .36, back + .16, lintel * .56, finish, version="light")
        m.lathe(F.at([x, y], back + .12), [(.26, 0), (.26, lintel * .30), (.32, lintel * .35), (.32, lintel * .36)], 6, finish)
    else:
        m.block(F, x - .05, x + .05, y, y + lintel - .22, back - .34, back - .28, DARK)
    if iron:
        for e in (-1, 1):
            for q in np.linspace(lintel * .2, lintel * .74, 3):
                m.block(F, x + e * .12 if e > 0 else x - iw * .46, x + iw * .46 if e > 0 else x - .12, y + q, y + q + .07, back - .34, back - .30, IRON)
    return shape(0).union(box(x - w / 2, y - .5, x + w / 2, y + .1))


class Leaning:
    """A board that leans back: the side of a spire. x to the right, y up along the slope."""

    def __init__(self, o, right, up):
        self.o, self.r, self.v = np.array(o, float), np.array(right, float), np.array(up, float)
        self.n = np.cross(self.r, self.v)

    def at(self, xy, z):
        xy = np.asarray(xy, float)
        return self.o + xy[..., :1] * self.r + xy[..., 1:2] * self.v + np.asarray(z, float)[..., None] * self.n


def pierced(m, u, v, r, foot, tip, sides=8, holes=(), finish=STONE, ribs=True, thick=.22, tail=.10, turn=None, dark=True):
    """A hollow spire. holes: (share of its height, share of the width there, share of the height it takes: a disc if as wide as high) on each side."""
    turn = math.pi / sides if turn is None else turn
    high, inner = tip - foot, r * math.cos(math.pi / sides)
    slope = math.hypot(high, inner)
    if dark:
        m.lathe((u, v, 0), [(r * .86, foot + .02), (.02, tip - high * .08)], sides, DARK, True, turn)
    for k in range(sides):
        a = turn + (k + .5) * 2 * math.pi / sides
        d = np.array([math.cos(a), math.sin(a), 0])
        S = Leaning(np.array([u, v, foot]) + d * inner, np.cross(UP, d), (UP * high - d * inner) / slope)
        half = lambda q: r * math.sin(math.pi / sides) * (1 - q)
        shape = Polygon([(-half(0), 0), (half(0), 0), (half(1 - tail * .3), slope * (1 - tail * .3)), (-half(1 - tail * .3), slope * (1 - tail * .3))]).buffer(0)
        cut = []
        for at, wide, tall in holes:
            w = half(at) * wide
            if tall:
                q = Polygon([(0, slope * (at - tall / 2)), (w, slope * at), (0, slope * (at + tall / 2)), (-w, slope * at)])
                cut.append(q.buffer(-w * .1).buffer(w * .1))
            else:
                cut.append(disc(0, slope * at, w, 4))
        m.relief(S, shape.difference(shapely.union_all(cut)) if cut else shape, -thick, 0, finish)
        if ribs:
            b = turn + k * 2 * math.pi / sides
            e = np.array([math.cos(b), math.sin(b), 0])
            foot_, top_ = np.array([u, v, foot]) + e * r, np.array([u, v, tip])
            m.buds_along(foot_, top_, max(high * .05, .5), r * .07 + .03, finish)


def fringe(m, F, x0, x1, y, high, z, finish=STONE, step=.55, thick=.14):
    """A row of small lilies of stone along an edge."""
    n = max(int((x1 - x0) / step), 1)
    s = (x1 - x0) / n
    x = x0 + (np.arange(n) + .5) * s
    m.block(F, x0, x1, y, y + high * .22, z - thick, z, finish)
    m.buds(F.at(np.column_stack([x, np.full(n, y + high * .6)]), z - thick / 2), (s * .30, thick * .8, high * .42), finish)


def pier(m, F, x, half, y0, y1, out, finish=STONE, tip=0.0, luck=None, stages=2):
    """A buttress that steps back upwards, with a saint in the middle and a small spire on top."""
    ys = np.linspace(y0, y1, stages + 1)
    for k, (a, b) in enumerate(zip(ys[:-1], ys[1:])):
        o = out * (1 - k * .28)
        m.block(F, x - half, x + half, a, b, -.3, o, finish)
        n = out * (1 - (k + 1) * .28) if k < stages - 1 else 0
        m.strip(F, x - half, x + half, [(o, b), (n, b + (o - n) * 1.3)], finish)
        if b - a > 3:
            m.relief(F, pointed(half * 1.1, (b - a) * .62, (b - a) * .78, x, a + (b - a) * .12, 4).difference(pointed(half * .8, (b - a) * .60, (b - a) * .72, x, a + (b - a) * .14, 4)), o, o + .07, finish)
    if luck is not None:
        niche(m, F, x, y0 + (y1 - y0) * .40, out, min(2.4, half * 3.0), luck, finish, out=.32)
    if tip:
        m.pinnacle(F.at([x, y1 - .1], out * .3), half * 1.7, tip, finish)


def tracery(m, F, x0, x1, y, high, z=0.0, finish=STONE, step=None, thick=.16, kind="rings"):
    """A parapet of openwork: rings, or crosses between its rails."""
    n = max(int(round((x1 - x0) / (step or high * .95))), 1)
    s, rail = (x1 - x0) / n, high * .14
    if kind == "rings":
        holes = [disc(x0 + (i + .5) * s, y + high * .52, min(s, high * .82) * .40, 3) for i in range(n)]
    else:
        holes = []
        for i in range(n):
            c, d, w, h = x0 + (i + .5) * s, .09, s / 2 - .05, high / 2 - rail
            for q in ([(-w + d, h), (w - d, h), (0, d)], [(-w + d, -h), (w - d, -h), (0, -d)], [(-w, h - d), (-w, -h + d), (-d, 0)], [(w, h - d), (w, -h + d), (d, 0)]):
                holes.append(Polygon([(c + a, y + high / 2 + b) for a, b in q]))
    m.relief(F, box(x0, y, x1, y + high - rail).difference(shapely.union_all(holes)), z - thick, z, finish, back=True)
    m.block(F, x0, x1, y + high - rail, y + high, z - thick - .06, z + .06, finish)


def ogee(m, F, x, w, y, high, z=0.0, finish=STONE, thick=.13, out=.34, leaves=True):
    """A moulding that rises beside an arch and swings up into a flower: w wide at y, high to the flower."""
    t = np.linspace(0, 1, 11)
    for e in (-1, 1):
        c = np.column_stack([x + e * w / 2 * (1 - t) ** .72, y + high * (.62 * np.sin(t * math.pi / 2) + .38 * t ** 4)])
        m.relief(F, LineString(c).buffer(thick, cap_style="flat"), z, z + out, finish)
        if leaves:
            m.buds(F.at(c[1:-1] + [e * thick * 1.4, thick], z + out * .7), (thick * 1.1, thick * 1.1, thick * 1.5), finish)
    m.buds(F.at([[x, y + high + .1], [x, y + high + .5]], z + out * .6), (.26, .22, .26), finish)


def coping(m, F, a, b, z=0.0, thick=.45, out=.2, finish=STONE, leaves=0.0, high=.34):
    """The stones on the slope of a gable from a to b, with leaves on them if wanted (every so many metres)."""
    a, b = np.array(a, float), np.array(b, float)
    m.relief(F, Polygon([a, b, b + [0, high], a + [0, high]]).buffer(0), z - thick, z + out, finish, back=True)
    if leaves:
        m.buds_along(F.at(a + [0, high], z), F.at(b + [0, high], z), leaves, .15, finish)


def strut(m, F, x, d, low, high, wide=.55, finish=STONE, thick=.7, sink=1.6):
    """A flying buttress from the wall of F (at the height high) to a pier d metres away (at low)."""
    a = F.at([x, 0], 0) * [1, 1, 0]
    S = Frame(a + F.r * wide / 2, F.r)                                                    # its x runs into the wall, so away from it is -x
    t = np.linspace(0, 1, 9)
    k = 1 if np.dot(S.r, F.n) > 0 else -1
    under = np.column_stack([k * d * t, low - sink + (high - thick - low + sink) * np.cos(t * math.pi / 2) ** .8])
    m.relief(S, Polygon([(0, high), *under, (k * d, low)]).buffer(0), -wide, 0, finish, back=True)
    m.relief(S, Polygon([(0, high), (k * d, low), (k * d, low + .22), (0, high + .22)]).buffer(0), -wide - .08, .08, finish, back=True)


def tower(m, u, v, r, foot, top, storeys, finish=STONE, corner=(.55, .55), rail=1.1, bands=(), louvre=LEAD, steps_=3, kind="rings", tips=0.0, cover=LEAD, clock=None, arch=False, dressed=None):
    """A square tower. storeys: [(y, height, openings side by side, their width, True for louvres)]; corner: half width and depth of the buttresses at its corners, which step back upwards;
    bands: the heights of its ledges; clock: (radius, height)."""
    dressed = finish if dressed is None else dressed
    for d in ((1, 0), (0, 1), (-1, 0), (0, -1)):
        F = Frame((u + d[0] * r, v + d[1] * r, 0), (*d, 0))
        holes = []
        for y, high, n, wide, open_ in storeys:
            gap = min((2 * r - corner[0] * 2.4) / n, wide * 1.7)
            for i in range(n):
                x = (i - (n - 1) / 2) * gap
                q = round_top(wide, high, x, y, 4) if arch else pointed(wide, high * .78, high, x, y, 5)
                holes.append(q)
                m.relief(F, q, -.62, -.58, DARK, sides=False)
                if open_:
                    for k in np.arange(y + .3, y + high * .9, .62):
                        m.strip(F, x - wide / 2, x + wide / 2, [(-.58, k + .34), (-.16, k)], louvre)
                        m.block(F, x - wide / 2, x + wide / 2, k - .05, k, -.24, -.14, louvre)
                ring = q.buffer(.16, join_style="mitre").difference(q).intersection(box(x - 9, y + high * .5, x + 9, y + 99))
                m.relief(F, ring, 0, .14, dressed)
        wall(m, F, 0, box(-r, foot, r, top), holes, .65, finish)
        for y in bands:
            m.ledge(F, -r - .05, r + .05, y, .35, 0, .26, dressed)
        m.ledge(F, -r - .1, r + .1, top - .5, .5, 0, .42, dressed)
        if rail:
            tracery(m, F, -r, r, top, rail, .1, dressed, kind=kind)
        half, out = corner
        ys = np.linspace(max(foot, 0), top - .8, steps_ + 1)
        ys[0] = foot
        for e in (-1, 1):
            for k, (a, b) in enumerate(zip(ys[:-1], ys[1:])):
                o = out * (1 - .24 * k)
                x = e * (r - half)
                m.block(F, x - half, x + half, a, b, -.2, o, finish)
                m.strip(F, x - half, x + half, [(o, b), (o * .5, b + o * .6)], dressed)
                m.ledge(F, x - half, x + half, b - .3, .3, o, .1, dressed)
        if clock:
            station_clock(m, 0, clock[1], .12, clock[0], F)
    if tips:
        for a in (-1, 1):
            for b in (-1, 1):
                m.pinnacle((u + a * (r - .2), v + b * (r - .2), top), .9, tips, finish)
    CP.LV.flat(m, box(u - r, v - r, u + r, v + r), top, cover)


def fleche(m, u, v, r, foot, mid, tip, finish=LEAD, sides=8, skirt=None):
    """A spire on the ridge of a roof: an open lantern with pointed arches from foot to mid, a slender spire with leaves above."""
    m.lathe((u, v, 0), [((skirt or r * 1.5), foot - r * 1.4), (r * 1.05, foot), (r * 1.05, foot + .25), (0, foot + .3)], sides, finish, True, math.pi / sides)
    side = 2 * r * math.tan(math.pi / sides)
    for k in range(sides):
        a = 2 * math.pi * k / sides
        d = np.array([math.cos(a), math.sin(a), 0])
        F = Frame(np.array([u, v, 0]) + d * r, d)
        high = (mid - foot) * .86
        q = pointed(side * .62, high * .62, high * .82, 0, foot + .25, 4)
        m.relief(F, box(-side / 2, foot + .2, side / 2, mid).difference(q), -.14, 0, finish, back=True)
        m.relief(F, Polygon([(-side * .42, mid - .3), (side * .42, mid - .3), (0, mid + side * 1.3)]), -.05, .1, finish, back=True)
        b = a + math.pi / sides
        e = np.array([math.cos(b), math.sin(b), 0])
        c = np.array([u, v, 0]) + e * r / math.cos(math.pi / sides)
        m.pinnacle(c + UP * (foot + .2), r * .24, (mid - foot) * 1.35, finish)
        m.buds_along(np.array([u, v, mid]) + e * r * .85, np.array([u, v, tip]), (tip - mid) * .07, r * .10 + .02, finish)
    m.lathe((u, v, 0), [(r * .92, mid - .1), (r * .80, mid + .5), (.05, tip)], sides, finish, True, math.pi / sides)
    CP.cross_on(m, u, v, tip - .1, 1.6)


def pilaster(m, F, x, y0, y1, half=.45, out=.24, finish=STONE, order="corinthian", foot=.9):
    """A flat pillar with its foot and its head."""
    m.block(F, x - half * 1.25, x + half * 1.25, y0, y0 + foot, 0, out + .14, finish)
    m.block(F, x - half, x + half, y0 + foot, y1, 0, out, finish)
    if order == "corinthian":
        c = half * 2.0
        for row, z in ((y1 - c * .95, .0), (y1 - c * .55, .06)):
            m.buds(F.at(np.column_stack([x + np.linspace(-.8, .8, 3) * half, np.full(3, row)]), out + z), (half * .34, .12, c * .26), finish)
        m.buds(F.at([[x - half * 1.05, y1 - c * .2], [x + half * 1.05, y1 - c * .2]], out + .1), (half * .26, .14, c * .16), finish)
        m.block(F, x - half * 1.3, x + half * 1.3, y1 - c * .1, y1, 0, out + .22, finish)
    elif order == "ionic":
        for e in (-1, 1):
            m.relief(F, disc(x + e * half * .95, y1 - half * .62, half * .46, 5), 0, out + .16, finish)
            m.buds(F.at([x + e * half * .95, y1 - half * 1.35], out), (half * .2, .1, half * .3), finish)
        m.block(F, x - half * 1.3, x + half * 1.3, y1 - half * .3, y1, 0, out + .2, finish)
    else:
        m.block(F, x - half * 1.15, x + half * 1.15, y1 - half * 1.0, y1 - half * .8, 0, out + .06, finish)
        m.block(F, x - half * 1.3, x + half * 1.3, y1 - half * .5, y1, 0, out + .16, finish)


def beamed(m, F, x0, x1, y0, y1, z=0.0, out=.75, finish=STONE, breaks=(), step=.55):
    """A beam of three parts with its cornice on small blocks; breaks: [(x0, x1, how far it comes forward there)]."""
    high = y1 - y0
    for a, b, k in ((x0, x1, 0.0), *breaks):
        m.block(F, a, b, y0, y0 + high * .28, z - .3, z + k + .16, finish)
        m.block(F, a, b, y0 + high * .28, y0 + high * .66, z - .3, z + k + .10, finish)
        m.ledge(F, a, b, y0 + high * .72, high * .28, z + k + .1, out, finish)
        n = max(int((b - a) / step), 1)
        for x in a + (np.arange(n) + .5) * (b - a) / n:
            m.block(F, x - .1, x + .1, y0 + high * .66, y0 + high * .76, z + k, z + k + out * .45, finish)


def pair(m, F, x, y, w, high, finish=STONE):
    """Two lancets and a flower of six leaves above them. Returns the holes."""
    r = min(w * .28, .75)
    tall = high - r * 2 - .5
    q = [pointed(w * .36, tall * .84, tall, x + e * w * .27, y, 5) for e in (-1, 1)]
    c = np.array([x, y + high - r])
    flower = shapely.union_all([disc(*(c + r * .58 * np.array([math.cos(a), math.sin(a)])), r * .36, 4) for a in np.arange(6) * math.pi / 3] + [disc(*c, r * .34, 4)]).buffer(.01)
    for h in (*q, flower):
        m.relief(F, h, -.45, -.43, GLASS, sides=False)
    for h in q:
        m.relief(F, h.buffer(.16, join_style="mitre").difference(h), 0, .08, finish)
        x0, y0, x1, y1 = h.bounds
        for k in np.arange(y0 + .9, y1 - .6, .9):
            m.block(F, x0, x1, k - .03, k + .03, -.43, -.36, LEAD)
    m.relief(F, disc(*c, r * 1.25, 8).difference(disc(*c, r * 1.05, 8)), 0, .1, finish)
    return [*q, flower]


def lunette(m, F, x, w, y, leaf, z=0.0, finish=STONE, ring=.35, wood=WOOD, luck=None, deep=.7, columns_=False, field=None):
    """A door with a half circle of carving over it. leaf: the height of its leaves. Returns its hole."""
    q = round_top(w, leaf + w / 2 + .25, x, y, 7)
    m.block(F, x - w / 2, x + w / 2, y, y + leaf, z - deep, z - deep + .1, wood)
    m.block(F, x - .04, x + .04, y, y + leaf, z - deep + .1, z - deep + .14, DARK)
    for e in (-1, 1):
        for a, b in ((.06, .30), (.36, .92)):
            m.relief(F, box(x + e * w * .25 - w * .19, y + leaf * a, x + e * w * .25 + w * .19, y + leaf * b), z - deep + .1, z - deep + .15, wood)
    m.block(F, x - w / 2, x + w / 2, y + leaf, y + leaf + .25, z - deep, z - deep + .4, finish)
    m.relief(F, q.intersection(box(x - w, y + leaf + .2, x + w, y + leaf + w)), z - deep, z - deep + .06, finish if field is None else field, sides=False)
    if luck is not None:
        figures.put(m, F, figures.one("church", luck), x, y + leaf + .28, z - deep + .2, w * .42, finish, version="light")
        for e in (-1, 1):
            m.buds(F.at([x + e * w * .24, y + leaf + .28 + w * .13], z - deep + .1), (w * .11, .1, w * .12), finish)
    for k in range(2 if ring > .3 else 1):
        r0, r1 = ring * (.12 + k * .5), ring * (.5 + k * .5)
        band = q.buffer(r1, join_style="mitre").difference(q.buffer(r0, join_style="mitre")).intersection(box(x - w * 2, y, x + w * 2, y + 99))
        m.relief(F, band, z, z + .16 + .1 * k, finish)
    if columns_:
        for e in (-1, 1):
            column(m, F.at([x + e * (w / 2 + ring * .6), y], z + .34), ring * .42, leaf - .1, finish)
    return q


def aedicule(m, F, x, y, w, high, luck=None, z=0.0, finish=STONE, name=None):
    """A niche with a small gable on pilasters, and a saint in it. Returns its hole."""
    q = round_top(w * .52, high * .66, x, y + high * .10, 6)
    m.relief(F, q, z - .5, z - .46, finish, sides=False)
    for e in (-1, 1):
        m.block(F, x + e * w * .38 - w * .09, x + e * w * .38 + w * .09, y + high * .08, y + high * .78, z, z + .16, finish)
    m.block(F, x - w * .52, x + w * .52, y, y + high * .08, z, z + .34, finish)
    m.block(F, x - w * .52, x + w * .52, y + high * .78, y + high * .85, z, z + .28, finish)
    m.relief(F, Polygon([(x - w * .58, y + high * .85), (x + w * .58, y + high * .85), (x, y + high)]), z - .1, z + .34, finish, back=True)
    if luck is not None:
        figures.put(m, F, name or figures.one("church", luck), x, y + high * .10, z - .12, high * .50, finish, version="light")
    return q


def lattice(m, F, w, high, x, y, z=0.0, finish=STONE, arch=True, step=.42):
    """A window filled with a grid of stone or lead on the diagonal. Returns its hole."""
    q = round_top(w, high, x, y, 5) if arch else box(x - w / 2, y, x + w / 2, y + high)
    m.relief(F, q, z - .5, z - .48, GLASS, sides=False)
    lines = [LineString([(x + a - high, y), (x + a, y + high)]) for a in np.arange(-w, high + w, step)] + [LineString([(x + a, y), (x + a - high, y + high)]) for a in np.arange(-w, high + w, step)]
    m.relief(F, shapely.union_all(lines).buffer(.05, cap_style="flat").intersection(q), z - .48, z - .40, finish)
    m.relief(F, q.buffer(.24, join_style="mitre").difference(q).intersection(box(x - w, y - .05, x + w, y + high * 2)), z, z + .13, finish)
    m.ledge(F, x - w / 2 - .3, x + w / 2 + .3, y - .3, .25, z, .22, finish)
    return q


def nothing_more(m, *_):
    """For a tower that is drawn together with the front, or a front that comes with the rest."""


def beside(F, u, v):
    """Where a place of the plan lies on the board F: its x."""
    return float(np.dot(np.array([u, v, 0]) - F.o, F.r))


# --- Saint-Julien-le-Pauvre (u: out of the front, towards its court) -------------------------------------------------------------------------------

JULIEN_FENCE = [((17.4, -8.6), (17.4, .1)), ((17.4, 2.7), (17.4, 9.2)), ((17.4, 9.2), (9.4, 9.2)), ((17.4, -8.6), (15.7, -8.6))]


def julien(m, plans):
    """1165 to 1220, older than most of Notre-Dame. Two bays were torn down in 1651: a plain front of that time closes what is left, and the end of the north aisle and a pier
    of the old front stand before it, with the well between them."""
    import monuments_centre
    from churches import curve, fan, lean, ring_of, side
    v0, h, turn = .6, 4.3, -10.2
    outer = ring_of(shapely.union_all(list(plans)).intersection(box(-30, -20, 9.1, 20)), .5)
    nave = box(turn, v0 - h, 9.0, v0 + h).union(Point(turn, v0).buffer(h, quad_segs=4))
    corbels = lambda F, l, y: m.buds(F.at(np.column_stack([np.arange(-l / 2 + .3, l / 2, .62), np.full(len(np.arange(-l / 2 + .3, l / 2, .62)), y)]), .14), (.12, .16, .15))
    for a, b in zip(outer[:-1], outer[1:]):
        if min(a[0], b[0]) > 8.6 or (np.hypot(*(a + b) / 2 - [turn, v0]) < h + .5 and max(a[0], b[0]) < turn + .8):
            continue
        side(m, a, b, 5.8, 4.4, win=(1.0, 1.6, 2.5), sill=2.2, butt=(.9, .8, 5.0, 0), ledges=((5.4, .4, .25),), arched=True)
        corbels(*between(a, b), 5.3)
    lean(m, outer, nave, 5.9, 7.9, TILE, lambda p: p[0] > 8.6 or p[0] < turn - 1.5)
    for v, r in ((6.4, 2.9), (-6.0, 2.3)):                                                                  # the two small apses
        m.lathe((-9.6 if v > 0 else -8.6, v, 0), [(r, FOOT_), (r, 5.4), (r + .22, 5.6), (r + .22, 5.9)], 16, STONE)
        m.lathe((-9.6 if v > 0 else -8.6, v, 0), [(r + .4, 5.9), (.1, 7.9)], 16, TILE)
        for a in (150, 210) if v > 0 else (170,):
            d = np.array([math.cos(math.radians(a)), math.sin(math.radians(a)), 0])
            opening(m, Frame(np.array([-9.6 if v > 0 else -8.6, v, 0]) + d * (r - .03), d), .1, round_top(.9, 2.6, 0, 2.2), .08, .18)
    apse = curve(turn, v0, h, 90, 270, 5)
    for a, b in [((turn, v0 - h), (9.0, v0 - h)), ((9.0, v0 + h), (turn, v0 + h))]:
        side(m, a, b, 10.2, 4.6, low=2, win=(.9, .8, 1.5), sill=8.1, ledges=((9.8, .4, .3),), arched=True)
        corbels(*between(a, b), 9.65)
    for a, b in zip(apse[:-1], apse[1:]):                                                                  # two storeys of windows, slender buttresses
        F, l = between(a, b)
        holes = [opening(m, F, 0, round_top(1.1, 3.6, 0, 2.2)), opening(m, F, 0, round_top(.95, 2.3, 0, 7.0))]
        wall(m, F, 0, box(-l / 2 - .02, -1.5, l / 2 + .02, 10.2), holes, .5)
        for y in (1.7, 6.3):
            m.ledge(F, -l / 2, l / 2, y, .26, 0, .16)
        m.ledge(F, -l / 2, l / 2, 9.8, .4, 0, .3)
        corbels(F, l, 9.65)
        m.block(F, -l / 2 - .28, -l / 2 + .28, -1.5, 6.3, -.2, .55)
        m.strip(F, -l / 2 - .28, -l / 2 + .28, [(.55, 6.3), (.22, 6.9)])
        m.block(F, -l / 2 - .22, -l / 2 + .22, 6.3, 9.7, -.2, .22)
    tent(m, (turn, v0), (9.0, v0), h + .4, 10.3, 13.0, TILE)
    fan(m, curve(turn, v0, h + .4, 90, 270, 8), 10.3, (turn, v0), 13.0, TILE)
    # The front of 1651: pilasters, a frieze, and a gable that runs down over the south aisle.
    F = Frame((9.2, 3.05, 0), (1, 0, 0))
    eye, door, tip = disc(-2.2, 9.0, .92, 8), box(-3.25, -.3, -1.55, 3.3), (-2.2, 13.4)
    blind = round_top(1.7, 3.0, 2.4, 1.9, 6)
    m.relief(F, eye, -.5, -.48, GLASS, sides=False)
    m.relief(F, disc(-2.2, 9.0, 1.12, 8).difference(eye), 0, .10)
    for k in (-.45, 0, .45):
        m.block(F, -2.2 + k - .03, -2.2 + k + .03, 8.2, 9.8, -.48, -.42, LEAD)
    m.relief(F, door, -.7, -.66, DARK, sides=False)
    m.relief(F, box(-3.6, -.3, -1.2, 3.65).difference(door), 0, .13)
    m.ledge(F, -3.7, -1.1, 3.65, .25, 0, .25)
    m.block(F, -3.3, -1.5, 4.15, 4.6, 0, .06, TRAVERTINE)
    m.relief(F, blind, -.16, -.14, sides=False)
    wall(m, F, 0, Polygon([(-5.45, -1.5), (5.45, -1.5), (5.45, 6.9), tip, (-5.45, 10.4)]), [eye, door, blind], .5)
    for x in (-5.0, -4.15, -.65, .75, 4.1, 5.05):
        m.block(F, x - .3, x + .3, -.5, 5.1, 0, .16)
        m.block(F, x - .38, x + .38, -.5, .35, 0, .24)
        m.block(F, x - .4, x + .4, 5.1, 5.4, 0, .28)
    m.block(F, -5.45, 5.45, 5.4, 5.75, 0, .20)
    m.block(F, -5.45, 5.45, 5.75, 6.35, 0, .12)
    for x in np.arange(-5.2, 5.4, .62):
        m.block(F, x - .13, x + .13, 5.78, 6.32, .12, .19)
    m.ledge(F, -5.45, 5.65, 6.35, .5, .1, .5)
    for a, b in ((np.array([5.7, 6.75]), np.array(tip)), (np.array(tip), np.array([-5.45, 10.35]))):
        q = Polygon([a, b, b + [0, .42], a + [0, .42]]).buffer(0)
        m.relief(F, q, -.6, .28, back=True)
    CP.cross_on(m, 9.1, 3.05 - 2.2, 13.9, 1.6)
    # What was left of the bays before it.
    A = Frame((15.55, -5.4, 0), (1, 0, 0))
    q = round_top(1.45, 4.0, -.5, 2.4, 6)
    m.relief(A, q, -.45, -.43, GLASS, sides=False)
    m.relief(A, q.buffer(.3, join_style="mitre").difference(q), 0, .05)
    for y in np.arange(2.7, 6.2, .32):
        m.block(A, -1.2, .2, y, y + .025, -.43, -.40, LEAD)
    wall(m, A, 0, Polygon([(-2.4, -1.5), (2.4, -1.5), (2.4, 7.2), (.9, 7.1), (.6, 6.95), (-1.0, 7.1), (-1.3, 6.9), (-2.4, 6.95)]), [q], .5)
    side(m, (9.1, -7.8), (15.55, -7.8), 6.9, 3.2, win=(1.0, 1.6, 2.5), sill=2.2, butt=(.9, .8, 5.4, 0), arched=True)
    CP.LV.flat(m, box(9.0, -7.8, 15.5, -2.6), 6.6)
    W = Frame((12.2, -2.45, 0), (0, 1, 0))                                                                  # the wall between the aisle and the court, r towards -u
    blind = pointed(2.6, 3.2, 4.9, -.2, .2, 6)
    m.relief(W, blind, -.25, -.23, sides=False)
    m.relief(W, blind.buffer(.28).difference(blind).intersection(box(-9, 3.0, 9, 9)), 0, .16)
    wall(m, W, 0, Polygon([(-2.6, -1.5), (3.1, -1.5), (3.1, 10.5), (1.6, 11.1), (.7, 11.2), (-.3, 11.9), (-1.4, 12.0), (-2.6, 12.6)]), [blind], .5)
    m.relief(Frame((12.2, -2.95, 0), (0, -1, 0)), Polygon([(-3.1, 6.0), (2.6, 6.0), (2.6, 12.6), (1.4, 12.0), (.3, 11.9), (-.7, 11.2), (-1.6, 11.1), (-3.1, 10.5)]), -.02, 0)
    m.ledge(W, -2.6, 3.1, 6.6, .24, 0, .14)
    rough = np.random.default_rng(3)
    P = Frame((15.3, -2.75, 0), (1, 0, 0))                                                                   # the pier: torn stones one above the other
    for k, y in enumerate(np.arange(-1.5, 13.2, .62)):
        wide, out = (1.25, 1.0) if y < 8.2 else (.95, .72)
        a, b, c = rough.uniform(-.09, .09, 3)
        m.block(P, -wide + a * .5, (wide if y < 11.8 else .4) + b * 1.3, y, y + .62, -.9, out + c * .6)
        for e, G in ((1, Frame(P.at([wide + b * 1.3, 0], 0) * [1, 1, 0], (0, 1, 0))), (-1, Frame(P.at([-wide + a * .5, 0], 0) * [1, 1, 0], (0, -1, 0)))):
            m.block(G, -.6 - .3, .6 + .3, y, y + .62, -.3, .02)
    m.strip(P, -1.25, 1.25, [(1.0, 8.1), (1.12, 8.2), (1.12, 8.35), (.7, 8.75)])
    for x in (1.28, 1.52, 1.76):                                                                             # shafts of the great arch, broken off above
        m.lathe(P.at([x - .15, 0], .15 - (x - 1.28)), [(.12, 8.4), (.12, 10.6), (.20, 10.9), (.20, 11.1)], 7)
        m.lathe(P.at([x - .15, 0], .15 - (x - 1.28)), [(.12, -.5), (.12, 5.4), (.20, 5.7), (.20, 5.9)], 7)
    TW_floor(m, box(14.3, -4.0, 15.9, -1.6), 13.1, 13.2)
    m.lathe((11.4, 5.2, 0), [(.95, -.5), (.95, .75), (1.02, .8), (1.02, .92), (.68, .92), (.68, .1)], 14, STONE)                      # the well, with its cage
    m.lathe((11.4, 5.2, 0), [(.68, .12), (0, .12)], 14, DARK)
    for k in range(8):
        a = k * math.pi / 4
        d = np.array([math.cos(a), math.sin(a), 0])
        t = np.linspace(0, math.pi / 2, 5)
        p = [np.array([11.4, 5.2, 1.5]) + d * .8 * math.cos(q) + UP * .75 * math.sin(q) for q in t]
        p = [np.array([11.4, 5.2, .9]) + d * .8, *p]
        monuments_centre.pipe(m, p, .02, IRON, 4)
    import warehouses
    for a, b in JULIEN_FENCE:
        warehouses.fence(m, a, b, 0, 1.55)


# --- Saint-Nicolas-du-Chardonnet (u: out of the front of 1934) --------------------------------------------------------------------------------------

def nicolas(m, plans):
    """1656 to 1709, after drawings by Le Brun, with the bell tower of 1625; Halley gave it its front in 1934, when Rue Monge had long cut off its western end."""
    from churches import curve, fan, lean, ring_of, side
    v0, h, u0, u1 = -2.5, 6.0, -16.7, 29.8
    whole = shapely.union_all(list(plans)).buffer(.4).buffer(-.4)
    outer = ring_of(whole.intersection(box(-60, -40, 28.8, 40)).difference(box(21.6, -20, 40, -11.4)), 1.0)
    nave = box(u0, v0 - h, u1, v0 + h).union(Point(u0, v0).buffer(h, quad_segs=4)).union(box(-6.4, -16.9, 6.0, 12.0))
    for a, b in zip(outer[:-1], outer[1:]):
        if min(a[0], b[0]) < 28 and not (max(a[0], b[0]) < 6.4 and min(a[0], b[0]) > -8.5 and abs(a[1] - b[1]) < .5):
            side(m, a, b, 9.0, 5.4, win=(2.3, 0, 4.6), sill=2.8, butt=(.9, .4, 8.2, 0), ledges=((1.3, .3, .2), (8.4, .6, .45)), arched=True)
    lean(m, outer, nave, 9.0, 11.4, SLATE)
    apse = curve(u0, v0, h, 90, 270, 6)
    for a, b in [((u0, v0 - h), (u1, v0 - h)), ((u1, v0 + h), (u0, v0 + h)), *zip(apse[:-1], apse[1:])]:
        side(m, a, b, 20.0, 5.4, low=9, win=(2.4, 0, 4.4), sill=13.6, butt=(.9, .5, 18.8, 0), ledges=((19.3, .7, .5),), arched=True)
    tent(m, (0, v0), (u1 + .4, v0), h + .4, 20.1, 26.0, SLATE, 5.4)
    tent(m, (0, v0), (u0, v0), h + .4, 20.1, 26.0, SLATE)
    fan(m, curve(u0, v0, h + .4, 90, 270, 8), 20.1, (u0, v0), 26.0)
    for s, far in ((1, 12.1), (-1, -16.95)):
        F = Frame((-.2, far, 0), (0, s, 0))
        door = round_top(2.4, 4.8)
        m.relief(F, door, -.5, -.45, WOOD, sides=False)
        q = round_top(2.8, 5.4, 0, 12.4, 6)
        wall(m, F, 0, box(-6.2, -1.5, 6.2, 20.0), [door, opening(m, F, 0, q)], .5)
        for x in (-5.4, -2.5, 2.5, 5.4):
            m.block(F, x - .45, x + .45, -1.5, 9.2, 0, .35)
            m.block(F, x - .55, x + .55, 8.6, 9.2, 0, .5)
            m.block(F, x - .4, x + .4, 10.2, 19.2, 0, .3)
        for y in (9.2, 19.3):
            m.ledge(F, -6.2, 6.2, y, .7, .1, .6)
        CP.hood(m, F, 0, 5.7, 2.2, 1.3, .5)                                                                  # Le Brun's carved door
        for e in (-1, 1):
            m.block(F, e * 1.75 - .28, e * 1.75 + .28, 0, 5.6, 0, .42)
            m.buds(F.at([e * 1.75, 5.3], .42), (.26, .28, .16))
            figures.put(m, F, "angel", e * 1.6, 7.0, .45, 1.6, STONE, turn=e * 30, flip=e > 0, version="light")
        CP.hood(m, F, 0, 20.0, 6.4, 3.4, .5)
        for e in (-1, 1):
            p, q = (-.2 + e * 6.2, v0 + s * h), (-.2 + e * 6.2, far)
            side(m, p if e * s > 0 else q, q if e * s > 0 else p, 20.0, 7, low=9, win=(2.2, 0, 4.4), sill=13.6, ledges=((19.3, .7, .5),), arched=True)
        tent(m, (-.2, v0), (-.2, far + s * .1), 6.5, 20.1, 25.6, SLATE, 4.0)
    # The front: below, a porch of four columns between plain walls; above, a storey whose sides swing inwards.
    F = Frame((31.0, v0, 0), (1, 0, 0))
    door = round_top(3.0, 7.0, 0, 0, 8)
    m.relief(F, door, -.9, -.86, WOOD, sides=False)
    m.relief(F, door.intersection(box(-2, 5.2, 2, 9)), -.86, -.80, GREEN, sides=False)
    m.block(F, -1.5, 1.5, 5.1, 5.35, -.86, -.6)
    for k in range(3):
        m.relief(F, door.buffer(.42 + k * .36, join_style="mitre").difference(door.buffer(.06 + k * .36, join_style="mitre")).intersection(box(-9, 0, 9, 20)), -.05 - .0 * k, .06 + .09 * (2 - k))
    m.relief(F, Polygon([(-.35, 7.0), (.35, 7.0), (.6, 8.5), (-.6, 8.5)]), 0, .55)                             # the keystone with its head
    figures.put(m, F, "angel", 0, 7.4, .6, 1.3, STONE, version="light")
    wall(m, F, 0, box(-6.1, -1.5, 6.1, 11.6), [door], .9)
    for s in (-1, 1):
        for x in (3.2, 5.15):
            m.block(F, s * x - .62, s * x + .62, -.6, .45, 0, 1.35)
            column(m, F.at([s * x, .45], .72), .43, 8.85)
            m.block(F, s * x - .42, s * x + .42, .45, 9.3, 0, .12)
    m.block(F, -6.1, 6.1, 9.3, 9.95, -.2, 1.22)
    m.block(F, -6.1, 6.1, 9.95, 10.8, -.2, 1.16)
    FR.letters(m, F, "GLORIA DEO PAX TERRAE", 0, 10.18, .42, 1.17, .05, finish=DARK, gap=.10)
    m.ledge(F, -6.1, 6.1, 10.8, .8, 1.1, .75)
    TW_floor(m, box(29.0, v0 - 6.1, 32.6, v0 + 6.1), 11.5, 11.62, LEAD)
    for e in (-1, 1):                                                                                          # the walls beside it, and an obelisk on each
        a, b = (6.1, 11.2) if e > 0 else (-11.2, -6.1)
        G = F.moved(z=-1.9)
        q = box(e * 8.6 - .7, 2.4, e * 8.6 + .7, 5.2)
        m.relief(G, q, -.12, -.1, sides=False)
        wall(m, G, 0, box(a, -1.5, b, 10.6), [q], .5)
        m.ledge(G, a, b, 10.2, .7, 0, .5)
        m.block(G, e * 9.3 - .8, e * 9.3 + .8, 10.8, 12.2, -1.5, .1)
        m.lathe(G.at([e * 9.3, 12.2], -.7), [(.62, 0), (.62, .3), (.48, .4), (.22, 4.6), (0, 5.0)], 4, STONE, True, math.pi / 4)
        side(m, G.at([e * 11.2, 0], 0)[:2] if e < 0 else G.at([e * 11.2, 0], -4)[:2], G.at([e * 11.2, 0], -4)[:2] if e < 0 else G.at([e * 11.2, 0], 0)[:2], 10.6, 9, ledges=((10.2, .7, .5),))
        TW_floor(m, box(24.8, min(v0 + a, v0 + b), 29.1, max(v0 + a, v0 + b)), 10.6, 10.8, LEAD)
        # An angel who leans on the steps of the upper storey.
        m.block(F, *sorted((e * 2.4, e * 5.6)), 11.6, 12.3, -1.6, .6)
        figures.put(m, F, "genius", e * 4.4, 12.25, -.2, 3.1, STONE, turn=e * -22, flip=e > 0, version="light", tilt=e * 20)
        t = np.linspace(0, 1, 5)
        m.buds(F.at(np.column_stack([e * (3.0 + .7 * t), 12.6 + 1.3 * t]), np.full(5, -.3)), (.5, .32, .3))
        m.relief(F, Polygon([(e * 4.2, 13.6), (e * 5.7, 15.2), (e * 5.5, 13.6), (e * 5.0, 12.6)]).buffer(.12), -.8, -.5)
    U = F.moved(z=-1.2)
    q = round_top(2.3, 4.5, 0, 13.0, 8)
    bay(m, U, 2.3, 3.3, 4.5, 0, 13.0, 3, kind="lights", round_=True, trim=.26)
    wall(m, U, 0, box(-3.3, 11.4, 3.3, 20.0), [q], .7)
    m.block(U, -1.6, 1.6, 12.2, 12.7, 0, .35)
    m.block(U, -1.9, 1.9, 18.2, 18.5, 0, .3)
    m.ledge(U, -2.1, 2.1, 18.5, .4, 0, .65)
    for e in (-1, 1):
        m.block(U, e * 1.6 - .16, e * 1.6 + .16, 17.4, 18.2, 0, .42)
        t = np.linspace(0, math.pi / 2, 7)
        r = 1.7
        arc = [np.array([e * (3.3 + r * math.sin(k)), -r * (1 - math.cos(k))]) for k in t]                       # the corner is rounded
        line = [U.at([p[0], 0], p[1])[:2] for p in arc] + [np.array([26.4, U.at([e * (3.3 + r), 0], 0)[1]])]
        if e > 0:
            pass
        for a, b in zip(line[:-1], line[1:]):
            a, b = (a, b) if e > 0 else (b, a)
            G, l = between(a, b)
            m.block(G, -l / 2, l / 2, 11.0, 20.0, -.4, 0)
            m.ledge(G, -l / 2, l / 2, 19.1, .9, 0, .7)
            m.ledge(G, -l / 2, l / 2, 18.4, .3, 0, .2)
        # The sides of the storey below swing out, as a curl seen from the front.
        t = np.linspace(0, 1, 11)
        c = np.column_stack([e * (4.75 + 3.3 * (1 - t) ** 1.9), 11.4 + 7.6 * t])
        S_ = U.moved(z=-1.5)
        m.relief(S_, Polygon([(e * 3.2, 11.4), *c, (e * 3.2, 19.0)]).buffer(0), -1.2, 0, back=True)
        m.relief(S_, LineString(c).buffer(.22, cap_style="flat"), 0, .16)
    m.ledge(U, -3.3, 3.3, 19.1, .9, 0, .7)
    m.ledge(U, -3.3, 3.3, 18.4 + .55, .15, 0, .2)
    CP.hood(m, U, 0, 20.0, 4.3, 2.0, .45, "round", thick=2.0)
    disk = disc(0, 21.0, .62, 6)
    m.relief(U, disk, .4, .75)
    roof = [(-5.4, 20.0), (5.4, 20.0)]
    m.lathe((24.3, v0, 0), [(5.7, 20.05), (5.3, 21.8), (4.3, 23.8), (2.5, 25.4), (.5, 26.0)], 8, LEAD, True, math.pi / 8)
    CP.cross_on(m, 24.3, v0, 26.2, 2.6)
    # The older bell tower.
    cu, cv, r = 23.6, -14.8, 2.9
    for k, n in enumerate(((1, 0), (0, 1), (-1, 0), (0, -1))):
        T = Frame((cu + n[0] * r, cv + n[1] * r, 0), (*n, 0))
        holes = []
        for x in (-.95, .95):
            for y, sp, hi, q in ((19.4, 4.2, 5.6, 1.35), (12.4, 1.7, 2.6, .9)):
                g = pointed(q, sp, hi, x * (1 if q > 1 else .62), y, 6)
                holes.append(g)
                m.relief(T, g, -.7, -.66, DARK, sides=False)
                m.relief(T, g.buffer(.16).difference(g).intersection(box(-3, y + sp * .8, 3, 40)), 0, .12)
                for z in np.arange(y + .3, y + sp + .4, .8 if q > 1 else .5):
                    m.strip(T, x * (1 if q > 1 else .62) - q / 2, x * (1 if q > 1 else .62) + q / 2, [(-.62, z + .5), (-.12, z), (-.12, z + .12), (-.62, z + .62)], WOOD, False)
        holes.append(box(-.4, 5.0, .4, 6.4))
        m.relief(T, holes[-1], -.4, -.38, DARK, sides=False)
        wall(m, T, 0, box(-r, -1.5, r, 27.4), holes, .6)
        if k != 2:
            q = pointed(2.4, 3.4, 4.9, 0, 12.0, 6)
            m.relief(T, q.buffer(.2).difference(q).intersection(box(-3, 12, 3, 40)), 0, .16)
            station_clock(m, 0, 15.75, .14, .62, T)
        for y, o in ((9.8, .3), (17.9, .35), (18.9, .2), (26.6, .55)):
            m.ledge(T, -r - .1, r + .1, y, .5, 0, o)
        for e in (-1, 1):
            m.block(T, e * (r - .4) - .4, e * (r - .4) + .4, -1.5, 26.6, 0, .28)
            for y in (9.6, 17.7):
                m.buds(T.at([e * (r - .4), y], .3), (.28, .3, .2))
    TW_floor(m, box(cu - r, cv - r, cu + r, cv + r), 27.3, 27.4)
    for k in range(4):                                                                                         # its roof is a flight of stone steps
        q = r - .35 - k * .62
        m.lathe((cu, cv, 27.4 + k * .55), [(q * 1.414, 0), (q * 1.414, .55), (0, .55)], 4, STONE, True, math.pi / 4)


# --- Saint-Nicolas-des-Champs (u: from Rue Saint-Martin into the church) -----------------------------------------------------------------------------

def nicolas_champs(m, F, w, walls, ridge, st, finish):
    """The front of 1420 to 1480 stands askew to the nave: a carved portal, a window of flames, three holes in a wheel in the gable, a gable of its own for the aisles on each side."""
    G = Frame((-40.9, .6, 0), np.array([-32.0, -4.2, 0]) / math.hypot(32, 4.2))
    door = gate(m, G, 0, 4.4, 4.4, 7.6, 3, 11, saints=(2.3, 1.9), lintel=4.3, field="window", step=.42)
    ogee(m, G, 0, 5.0, 4.4, 5.0, .02, thick=.16)
    big = bay(m, G, 4.0, 4.6, 7.8, 0, 10.4, 4, 0, .7, "flames", hood=.7)
    wheel = shapely.union_all([disc(math.sin(a) * .62, 21.7 + math.cos(a) * .62, .46, 4) for a in (0, 2.094, 4.189)])
    m.relief(G, disc(0, 21.7, 1.8, 7), -.5, -.45, DARK, sides=False)
    m.relief(G, disc(0, 21.7, 1.9, 8).difference(disc(0, 21.7, 1.45, 8)), 0, .22)
    slits = [box(e * 4.0 - .14, y, e * 4.0 + .14, y + 1.3) for e in (-1, 1) for y in (11.6, 15.2)]
    for q in slits:
        m.relief(G, q, -.3, -.28, DARK, sides=False)
    wall(m, G, 0, Polygon([(-5.5, FOOT_), (5.5, FOOT_), (5.5, 19.2), (0, 26.9), (-5.5, 19.2)]), [door, big, wheel, *slits], 1.5)
    for e in (-1, 1):
        coping(m, G, (e * 5.7, 19.0), (0, 26.9), 0, 1.5, .25, leaves=1.1)
        for x, luck, y in ((2.75, 21, 0), (4.35, 25, .4)):                                               # tall shafts with saints and small spires on both sides of the door
            m.block(G, e * x - .34, e * x + .34, FOOT_, 9.0, -.1, .30 + y * .4)
            m.pinnacle(G.at([e * x, 7.0], .42), .55, 3.0)
            niche(m, G, e * x, 3.4, .30 + y * .4, 1.8, luck + e, out=.34)
            niche(m, G, e * x, 6.9, .22, 1.3, luck + e + 7, out=.3) if x > 3 else None
        m.pinnacle(G.at([e * 5.2, 18.8], .0), 1.0, 4.4)
    fringe(m, G, -4.7, 4.7, 9.0, .8, .42)
    m.ledge(G, -5.5, 5.5, 9.6, .4, 0, .3)
    m.ledge(G, -5.5, 5.5, 19.0, .35, 0, .28)
    m.buds(G.at([[0, 27.5], [0, 28.0]], -.4), (.24, .24, .4))
    for x0, x1, tip, foot, ends in ((5.5, 14.7, 8.9, 10.9, (12.6, 13.4)), (-17.5, -5.5, -10.4, 10.9, (12.0, 13.0))):
        holes = [bay(m, G, 2.6, 2.9, 4.7, x, 2.2, 3, 0, .6, "flames", trim=.24) for x in ((8.2, 12.3) if x0 > 0 else (-14.4, -9.0))]
        eye = shapely.union_all([disc(tip + a, 13.0 + b, .42, 3) for a, b in ((.38, 0), (-.38, 0), (0, .38), (0, -.38))])
        m.relief(G, eye, -.5, -.45, DARK, sides=False)
        m.relief(G, disc(tip, 13.0, 1.08, 6).difference(disc(tip, 13.0, .9, 6)), 0, .14)
        a, b = ((x0, ends[1]), (x1, foot)) if x0 > 0 else ((x0, foot), (x1, ends[1]))
        wall(m, G, 0, Polygon([(x0, FOOT_), (x1, FOOT_), (x1, b[1]), (tip, 15.6), (x0, a[1])]), [*holes, eye], 1.3)
        coping(m, G, a, (tip, 15.6), 0, 1.3)
        coping(m, G, b, (tip, 15.6), 0, 1.3)
        m.buds(G.at([[tip, 16.3], [tip, 16.7]], -.4), (.2, .2, .32))
        m.ledge(G, x0, x1, 9.0, .35, 0, .25)
        m.ledge(G, x0, x1, 1.5, .3, 0, .2)
        e = 1 if x0 > 0 else -1                                                                           # a flying buttress across the roof, in the plane of the front
        t = np.linspace(0, 1, 9)
        under = np.column_stack([e * (5.4 + 4.6 * t), 11.6 + 4.4 * np.cos(t * math.pi / 2) ** .8])
        m.relief(G, Polygon([(e * 5.4, 17.2), *under, (e * 10.0, 13.0)]).buffer(0), -2.2, -1.5, back=True)


def nicolas_tower(m, u, v, r):
    tower(m, u, v, r, 9.0, 33.4, [(18.4, 4.4, 2, 1.15, True), (25.0, 5.6, 2, 1.15, True)], corner=(.75, .7), bands=(17.4, 23.8), steps_=4, rail=1.2)
    m.lathe((u - r + .5, v + r - .5, 0), [(.95, 9.0), (.95, 34.6), (0, 35.0)], 6)


# --- Saint-Merri (u: out of the front, towards Rue Saint-Martin) -----------------------------------------------------------------------------------------

def merri(m, F, w, walls, ridge, st, finish):
    """1500 to 1550, and all of it still in the manner of a century before. The saints of the portal were cut in 1842, because the Revolution had left none."""
    door = gate(m, F, 0, 7.0, 4.9, 9.7, 4, 31, saints=(2.2, 2.2), lintel=4.8, field="window", leaf=SCARLET, step=.42)
    ogee(m, F, 0, 7.6, 5.0, 5.8, .02, thick=.18)
    big = bay(m, F, 4.9, 2.4, 5.6, 0, 11.2, 5, 0, .7, "lights", hood=.6, bar=.07)
    wall(m, F, 0, Polygon([(-6.6, FOOT_), (6.6, FOOT_), (6.6, walls), (0, ridge + .3), (-6.6, walls)]), [door, big], .8)
    for e in (-1, 1):
        coping(m, F, (e * 6.8, walls - .2), (0, ridge + .3), 0, .8, .25)
        pier(m, F, e * 5.3, .85, FOOT_, walls + .6, 1.7, luck=None, stages=3)
        niche(m, F, e * 5.3, 2.3, 1.72, 2.2, 40 + e, out=.36)
        m.pinnacle(F.at([e * 5.3, 6.6], 1.7), .9, 5.0)
        m.pinnacle(F.at([e * 5.3, 12.4], 1.2), .9, 5.4)
        m.block(F, e * 5.3 - .95, e * 5.3 + .95, walls + .2, walls + .7, -.3, 1.2)
        m.lathe(F.at([e * 5.3, walls + .2], 1.2), [(.24, 0), (.20, .3), (.16, .5)], 5)
    fringe(m, F, -4.4, 4.4, 9.8, .8, .5)
    m.ledge(F, -6.6, 6.6, 10.5, .4, .3, .5)
    for a, b in ((-4.4, 4.4),):
        for x in np.arange(a, b + .1, .28):
            m.block(F, x - .02, x + .02, 10.9, 11.9, .72, .76, IRON)
        m.block(F, a, b, 11.9, 11.96, .70, .78, IRON)
    station_clock(m, 0, 23.2, .1, .95, F)
    CP.cross_on(m, 35.6, 2.0, ridge + .6, 1.6)
    for e, x0, x1, top in ((-1, -14.0, -6.6, 10.6), (1, 6.6, 14.0, 10.6)):                                   # the small doors beside it
        x = e * 9.2
        side = gate(m, F, x, 3.0, 3.0, 5.0, 2, 60 + e, lintel=2.9, leaf=SCARLET, field="carved", step=.3)
        ogee(m, F, x, 3.3, 3.0, 3.2, .02)
        light = bay(m, F, 2.2, 1.5, 2.6, x, 6.9, 3, 0, .5, "flames", trim=.18)
        wall(m, F, 0, box(x0, FOOT_, x1, top), [side, light], .7)
        m.ledge(F, x0, x1, top - .4, .4, 0, .4)
        tracery(m, F, x0, x1, top, 1.0, .2)
    c = F.at([-12.4, 0], -.2)                                                                                # a stair turret with a pointed roof
    m.lathe((c[0], c[1], 0), [(1.9, FOOT_), (1.9, 12.6), (2.2, 12.8), (2.2, 13.2), (.1, 15.4)], 8, STONE, True, math.pi / 8)
    CP.cross_on(m, c[0], c[1], 15.3, 1.5)
    c = F.at([-5.6, 0], -1.6)                                                                                # the one with the oldest bell of Paris (1331) in its lantern
    m.lathe((c[0], c[1], 0), [(1.5, 10.0), (1.5, 22.6), (1.72, 22.8), (1.72, 23.2), (1.35, 23.3), (1.35, 27.8), (1.65, 28.1), (1.65, 28.5), (0, 28.6)], 8, STONE, True, math.pi / 8)
    for k in range(8):
        a = k * math.pi / 4
        d = np.array([math.cos(a), math.sin(a), 0])
        S = Frame(np.array([c[0], c[1], 0]) + d * 1.25, d)
        m.block(S, -.55, -.32, 28.5, 31.2, -.16, 0)
        m.block(S, .32, .55, 28.5, 31.2, -.16, 0)
        m.relief(S, box(-.55, 30.5, .55, 31.4).difference(pointed(.7, .3, .75, 0, 30.4, 4)), -.16, 0, back=True)
        fringe(m, Frame(np.array([c[0], c[1], 0]) + d * 1.36, d), -.5, .5, 25.4, .8, .05, step=.33)
    m.lathe((c[0], c[1], 0), [(.42, 30.3), (.36, 29.6), (.24, 30.6), (.05, 30.7)], 8, BRONZE)
    m.lathe((c[0], c[1], 0), [(1.55, 31.3), (1.55, 31.6), (.5, 32.6), (.05, 32.9)], 8, LEAD, True, math.pi / 8)


def merri_tower(m, u, v, r):
    tower(m, u, v, r, 9.0, 27.6, [(12.4, 4.6, 2, 1.2, True), (20.0, 5.2, 2, 1.3, True)], corner=(.6, .5), bands=(11.4, 18.8), steps_=3, rail=0)
    CP.gable_top(m, Frame((u + r, v, 0), (1, 0, 0)), r, 27.6, 30.2, STONE)
    CP.gable_top(m, Frame((u - r, v, 0), (-1, 0, 0)), r, 27.6, 30.2, STONE)
    tent(m, (u, v), (u + r, v), r + .3, 27.6, 30.2, SLATE)
    tent(m, (u, v), (u - r, v), r + .3, 27.6, 30.2, SLATE)


# --- Saint-Laurent (u: from Boulevard de Magenta into the church) ----------------------------------------------------------------------------------------

def laurent(m, F, w, walls, ridge, st, finish):
    """The new front of 1867, when Boulevard de Strasbourg had cut off the old one: Constant-Dufeux went on in the manner of the 15th century. The field over the door is painted on lava."""
    G = F.moved(z=2.0)
    door = gate(m, G, 0, 8.0, 5.0, 10.0, 5, 71, saints=(2.0, 2.3), lintel=4.7, pier=True, ground=OCHRE, robes=(IVORY, SCARLET, AZURE), step=.42)
    ogee(m, G, 0, 8.4, 5.2, 5.2, .02, thick=.12, out=.24)
    wall(m, G, 0, box(-5.6, FOOT_, 5.6, 11.0), [door], 2.2)
    TW_floor(m, box(-33.2, 1.2 - 5.6, -31.0, 1.2 + 5.6), 11.2, 11.4)
    for e in (-1, 1):
        for x, luck in ((4.75, 80),):
            m.block(G, e * x - .45, e * x + .45, FOOT_, 9.4, -.1, .35)
            niche(m, G, e * x, 2.4, .35, 2.2, luck + e, out=.36)
            m.pinnacle(G.at([e * x, 5.8], .4), .8, 4.4)
        q = disc(e * 4.1, 8.9, .62, 6)
        m.relief(G, q.difference(disc(e * 4.1, 8.9, .46, 6)), 0, .14)
        m.buds(G.at([e * 4.1, 8.9], .06), (.26, .26, .12))
        side = Frame(G.at([e * 5.6, 0], -1.0) * [1, 1, 0], (0, -e, 0))
        wall(m, side, 0, box(-1.05, FOOT_, 1.05, 11.0), [], .3)
        coping(m, F, (e * 4.7, walls + .1), (0, ridge + .6), 0, .6, .3, leaves=1.0)
    m.ledge(G, -5.8, 5.8, 10.7, .55, 0, .5)
    fringe(m, G, -5.6, 5.6, 10.0, .75, .12)
    tracery(m, G, -5.8, 5.8, 11.25, 1.35, .45, step=.9)
    # Above: a rose of flames in half a circle, a parapet, the open gable between two turrets.
    rose_ = round_top(7.0, 4.6, 0, 13.2, 9)
    bars = flames(7.0, 1.4, 4.8, 0, 13.2, 5, .14)
    m.relief(F, rose_, -.8, -.78, GLASS, sides=False)
    m.relief(F, bars.intersection(rose_).union(rose_.difference(rose_.buffer(-.16))), -.8, -.55)
    m.relief(F, rose_.buffer(.5).difference(rose_).intersection(box(-9, 13.0, 9, 30)), 0, .22)
    a = np.radians(np.arange(4, 180, 9))
    m.buds(F.at(np.column_stack([np.cos(a) * 3.85, 14.1 + np.sin(a) * 3.85]), .22), (.16, .16, .14))
    wheel = disc(0, 22.9, 1.0, 7)
    m.relief(F, wheel, -.5, -.48, GLASS, sides=False)
    m.relief(F, wheel.difference(rose(0, 22.9, .95, 6)), -.48, -.3)
    m.relief(F, disc(0, 22.9, 1.2, 7).difference(wheel), 0, .16)
    wall(m, F, 0, Polygon([(-4.9, 10), (4.9, 10), (4.9, walls), (0, ridge + .3), (-4.9, walls)]), [rose_, wheel], .8)
    m.ledge(F, -4.9, 4.9, 19.0, .4, 0, .35)
    tracery(m, F, -4.6, 4.6, 19.4, 1.1, .3, step=.8)
    for e in (-1, 1):
        t = np.array([[e * 4.3, 20.6], [0, 26.7]])                                                          # the openwork inside the slopes
        for k in range(6):
            q = t[0] + (t[1] - t[0]) * (k + .5) / 6.4
            m.relief(F, disc(q[0] - e * .62, q[1] - .5, .42, 4).difference(disc(q[0] - e * .62, q[1] - .5, .27, 4)), 0, .12)
        q = disc(e * 3.75, 18.0, .5, 5)
        m.relief(F, q.difference(disc(e * 3.75, 18.0, .36, 5)), 0, .12)
        c = F.at([e * 5.9, 0], -.6)
        m.lathe((c[0], c[1], 0), [(1.55, FOOT_), (1.55, 11.0), (1.45, 11.3), (1.45, 17.6), (1.32, 17.9), (1.32, 20.0), (1.85, 20.6), (1.85, 20.9), (0, 20.95)], 8, STONE, True, math.pi / 8)
        for k in range(8):
            d = np.array([math.cos(k * math.pi / 4), math.sin(k * math.pi / 4), 0])
            tracery(m, Frame(np.array([c[0], c[1], 0]) + d * 1.72, d), -.70, .70, 20.9, 1.3, 0, step=.7, thick=.1)
        m.pinnacle(np.array([c[0], c[1], 20.9]), 1.7, 6.6)
        niche(m, F, e * 4.7, 14.2, .1, 1.9, 90 + e, out=.36)
    figures.put(m, F, "angel", 0, ridge + 1.2, -.3, 2.0, STONE, version="light")
    m.lathe(F.at([0, 0], -.3), [(.42, ridge + .2), (.34, ridge + .9), (.5, ridge + 1.1), (.5, ridge + 1.2), (0, ridge + 1.2)], 6)
    fleche(m, -23.2, 1.2, 1.5, 27.6, 33.4, 43.0, LEAD)


def laurent_tower(m, u, v, r):
    tower(m, u, v, r, 8.0, 32.6, [(23.0, 5.0, 2, 1.0, True)], corner=(.6, .35), bands=(15.0, 21.8), rail=1.1, kind="cross", clock=(.95, 29.6), arch=True)
    m.lathe((u, v, 0), [(1.7, 32.6), (1.35, 33.8), (1.35, 34.1)], 8, LEAD, True, math.pi / 8)
    for k in range(8):
        d = np.array([math.cos(k * math.pi / 4 + math.pi / 8), math.sin(k * math.pi / 4 + math.pi / 8), 0])
        m.lathe(np.array([u, v, 0]) + d * 1.1, [(.14, 34.0), (.14, 36.0)], 5, LEAD)
    m.lathe((u, v, 0), [(.7, 34.1), (.7, 36.0)], 8, DARK)
    m.lathe((u, v, 0), [(1.4, 36.0), (1.4, 36.3), (1.15, 36.9), (.55, 37.5), (.10, 37.9), (.04, 43.5)], 8, LEAD)


# --- Saint-Louis-en-l'Île (v: towards the street) ------------------------------------------------------------------------------------------------------------

def louis_ile(m):
    """The tower of 1765 with its hollow spire, and the clock that hangs over the street."""
    u, v, r, y = -23.9, 12.8, 1.85, 20.4
    for d in ((1, 0), (0, 1), (-1, 0), (0, -1)):
        F = Frame((u + d[0] * r, v + d[1] * r, 0), (*d, 0))
        eye, low = disc(0, 18.2, .56, 6), box(-.62, 14.9, .62, 16.5)
        m.relief(F, eye, -.5, -.48, DARK, sides=False)
        m.relief(F, low, -.4, -.38, DARK, sides=False)
        for k in np.arange(15.0, 16.4, .28):
            m.strip(F, -.62, .62, [(-.38, k + .2), (-.1, k)], LEAD)
        m.relief(F, disc(0, 18.2, .82, 6).difference(eye), 0, .14)
        m.relief(F, low.buffer(.18, join_style="mitre").difference(low), 0, .1)
        wall(m, F, 0, box(-r, 9, r, y), [eye, low], .5)
        for e in (-1, 1):
            m.block(F, e * (r - .3) - .3, e * (r - .3) + .3, 9, 19.2, 0, .12)
            m.block(F, e * (r - .3) - .2, e * (r - .3) + .2, 18.9, 19.6, 0, .24)
        for x in np.arange(-r + .15, r, .33):                                                                 # the cornice on its brackets
            m.block(F, x - .07, x + .07, 19.6, 20.0, 0, .48)
        m.block(F, -r - .62, r + .62, 20.0, 20.4, -.3, .62)
        m.block(F, -r - .74, r + .74, 20.4, 20.62, -.3, .74)
        m.ledge(F, -r, r, 14.0, .4, 0, .3)
    CP.LV.flat(m, box(u - r - .6, v - r - .6, u + r + .6, v + r + .6), 20.62, LEAD)
    m.lathe((u, v, 0), [(1.78, 20.6), (1.78, 21.0), (1.62, 21.1), (1.62, 21.7), (1.48, 21.8), (0, 21.8)], 8, STONE, True, math.pi / 8)
    at, holes, big = .055, [], True                                                                          # ovals and small rounds by turns, the lowest cut off at its foot
    while at < .93:
        k = (1 - at * .92)
        tall = .085 * k + .012 if big else .030 * k
        holes.append((at + tall / 2, (.62 if big else .30) , tall))
        at += tall + .013
        big = not big
    obelisk(m, u, v, 1.48, 21.8, 33.6, holes)
    CP.cross_on(m, u, v, 33.6, 1.2)
    figures_cock(m, u, v, 34.9)
    F = Frame((u, v + r, 0), (0, 1, 0))                                                                       # the clock
    C = Frame(F.at([0, 0], 2.0) * [1, 1, 0], F.r)
    for s in (1, -1):
        B = Frame(C.o + C.n * s * .02, C.n * s)
        station_clock(m, 0, 16.6, .16, .92, B, IRON)
    m.relief(C, box(-1.16, 15.44, 1.16, 17.76).difference(box(-1.04, 15.56, 1.04, 17.64)), -.06, .06, IRON, back=True)
    for x, yy in ((-1.1, 15.5), (1.1, 15.5), (-1.1, 17.7), (1.1, 17.7), (0, 17.9), (0, 15.3)):
        m.buds(C.at([x, yy], 0), (.09, .09, .13), IRON)
    for yy in (15.3, 17.9):
        m.block(F, -.04, .04, yy - .04, yy + .04, 0, 3.0, IRON)
    import monuments_centre
    for a, b in ((F.at([0, 14.2], 0), F.at([0, 15.3], 1.6)), (F.at([0, 17.9], 1.6), F.at([0, 19.0], 0))):
        monuments_centre.pipe(m, [a, b], .035, IRON, 4)
    S = Frame((0, 15.95, 0), (0, 1, 0))                                                                        # two carved doors in the street front
    for at_u in (-4.1, 8.5):
        x = beside(S, at_u, 15.5)
        q = box(x - 1.0, -2, x + 1.0, 3.4)
        m.relief(S, q, .02, .18, WOOD)
        for e in (-1, 1):
            m.relief(S, box(x + e * .5 - .36, .1, x + e * .5 + .36, 1.4), .18, .22, WOOD)
            m.relief(S, box(x + e * .5 - .36, 1.6, x + e * .5 + .36, 3.1), .18, .22, WOOD)
            m.block(S, x + e * 1.35 - .3, x + e * 1.35 + .3, -2, 3.6, 0, .28)
        m.block(S, x - 1.7, x + 1.7, 3.6, 4.2, 0, .34)
        CP.hood(m, S, x, 4.2, 1.9, .95, 0)
        figures.put(m, S, "angel", x - .7, 4.3, .5, .8, STONE, turn=30, version="light")
        figures.put(m, S, "angel", x + .7, 4.3, .5, .8, STONE, turn=-30, flip=True, version="light")
        m.buds(S.at([x, 5.9], .3), (.42, .22, .5))


def obelisk(m, u, v, r, foot, tip, holes, finish=STONE):
    """A hollow spire with four broad sides and four narrow ones; the broad ones have holes, given as (share of its height, of its width, of its height)."""
    high = tip - foot
    for k in range(8):
        a = k * math.pi / 4
        d = np.array([math.cos(a), math.sin(a), 0])
        wide = k % 2 == 0
        inner = r * (1.0 if wide else 1.16)
        slope = math.hypot(high, inner)
        S = Leaning(np.array([u, v, foot]) + d * inner, np.cross(UP, d), (UP * high - d * inner) / slope)
        half = lambda q: (r * .64 if wide else r * .28) * (1 - q)
        shape = Polygon([(-half(0), 0), (half(0), 0), (half(.985), slope * .985), (-half(.985), slope * .985)])
        cut = []
        for at, w, tall in holes if wide else ():
            a_, b_ = half(at) * w, slope * tall / 2
            t = np.linspace(0, 2 * math.pi, 13)[:-1]
            cut.append(Polygon(np.column_stack([a_ * np.cos(t), slope * at + b_ * np.sin(t)])))
        m.relief(S, shape.difference(shapely.union_all(cut)) if cut else shape, -.16, 0, finish, back=True)


def figures_cock(m, u, v, z, size=.42, finish=GOLD):
    """The cock on the tip of a cross."""
    F = Frame((u, v, z), (0, 1, 0))
    m.relief(F, Polygon([(-.5, .1), (-.2, -.25), (.2, -.25), (.42, .15), (.75, .55), (.5, .75), (.3, .45), (.05, .15), (-.15, .3), (-.25, .7), (-.45, .7), (-.55, .5), (-.42, .4)]) .buffer(0), -.05, .05, finish, back=True)


# --- Saint-Leu-Saint-Gilles (u: from Rue Saint-Denis into the church) --------------------------------------------------------------------------------------------

def leu(m):
    """The front of 1320 with its two towers, whose tops of wood and slate Baltard put on in 1858, with the balustrades."""
    F = Frame((-23.25, -2.0, 0), (-1, 0, 0))
    door = gate(m, F, 0, 4.6, 3.3, 6.0, 3, 5, lintel=3.4, field="window", leaf=SCARLET, step=.32, leaves_=False)
    eye = shapely.union_all([disc(math.sin(a) * .3, 7.6 + math.cos(a) * .3, .3, 3) for a in np.arange(5) * 2 * math.pi / 5])
    m.relief(F, eye, -.4, -.38, DARK, sides=False)
    m.relief(F, disc(0, 7.6, .82, 6).difference(disc(0, 7.6, .66, 6)), 0, .12)
    for e in (-1, 1):
        coping(m, F, (e * 3.5, 4.4), (0, 9.4), 0, .1, .28, high=.3)
    wall(m, F, 0, box(-3.8, FOOT_, 3.8, 10.4), [door, eye], .9)
    m.ledge(F, -3.8, 3.8, 10.1, .4, 0, .4)
    tracery(m, F, -3.8, 3.8, 10.5, 1.1, .25, kind="cross")
    steps(m, F, -2.0, 2.0, 0, .45, 3) if False else m.block(F, -2.2, 2.2, -.5, .15, 0, .9)
    B = F.moved(z=-1.1)
    q = round_top(3.2, 4.6, 0, 11.4, 7)
    m.relief(B, q, -.3, -.28, sides=False)
    m.relief(B, q.buffer(.3, join_style="mitre").difference(q).intersection(box(-3, 13.5, 3, 20)), 0, .14)
    station_clock(m, 0, 14.0, -.1, 1.05, B)
    wall(m, B, 0, box(-3.9, 9.0, 3.9, 17.2), [q], .8)
    for x in (-3.3, -2.2, 2.2, 3.3):
        m.block(B, x - .28, x + .28, 10.4, 16.6, 0, .16)
    m.ledge(B, -3.9, 3.9, 16.8, .5, 0, .4)
    CP.hood(m, B, 0, 17.3, 3.9, 1.7, .1)
    m.buds(B.at([0, 17.9], .1), (.4, .4, .2))
    for e in (-1, 1):
        c = F.at([e * 5.8, 0], -2.05)
        u, v, r = c[0], c[1], 2.0
        for d in ((1, 0), (0, 1), (-1, 0), (0, -1)):
            T = Frame((u + d[0] * r, v + d[1] * r, 0), (*d, 0))
            holes = [box(-.42, y, .42, y + 1.5) for y in (6.2, 11.6)] + [round_top(1.0, 1.9, 0, 14.6, 4)]
            for q in holes:
                m.relief(T, q, -.4, -.38, DARK, sides=False)
                m.relief(T, q.buffer(.14, join_style="mitre").difference(q), 0, .08)
            wall(m, T, 0, box(-r, FOOT_, r, 17.4), holes, .5)
            for y in (10.2, 13.6):
                m.ledge(T, -r, r, y, .3, 0, .2)
            m.ledge(T, -r - .05, r + .05, 17.1, .4, 0, .32)
            S = Frame((u + d[0] * (r - .06), v + d[1] * (r - .06), 0), (*d, 0))                            # the top of wood and slate
            hatch = [box(x - .36, 20.6, x + .36, 22.0) for x in (-1.2, -.4, .4, 1.2)]
            for q in hatch:
                a, _, b, _ = q.bounds
                m.relief(S, q, -.5, -.48, DARK, sides=False)
                for y in (20.7, 21.15, 21.6):
                    m.strip(S, a, b, [(-.4, y + .36), (.02, y)], LEAD)
            wall(m, S, 0, box(-r + .06, 17.4, r - .06, 22.3), hatch, .3, SLATE)
        t = math.sqrt(2)
        m.lathe((u, v, 0), [(r * t + .02, 22.2), (r * t + .28, 22.3), (r * t * .82, 23.4), (.06, 32.0)], 4, SLATE, True, math.pi / 4)
        CP.cross_on(m, u, v, 31.9, 1.4)
    for x0, x1, window in ((-12.9, -7.8, True), (7.8, 8.4, False)):                                          # the fronts of the aisles
        holes = []
        if window:
            holes = [bay(m, F, 2.7, 3.2, 5.0, -10.5, 3.2, 3, 0, .5, "flames", trim=.2)]
            q = box(-10.95, -.4, -10.05, 2.2)
            m.relief(F, q, -.3, -.26, SCARLET, sides=False)
            holes.append(q)
        wall(m, F, 0, box(x0, FOOT_, x1, 8.6), holes, .6)
        m.ledge(F, x0, x1, 8.2, .4, 0, .3)
        tracery(m, F, x0, x1, 8.6, 1.1, .15, kind="cross")


# --- Saint-Médard (u: from Rue Mouffetard into the church) ------------------------------------------------------------------------------------------------------

def medard(m, F, w, walls, ridge, st, finish):
    """The front of the 15th century: flying buttresses stand free on both sides of it."""
    door = round_top(3.1, 6.7, 0, -.5, 8)
    m.relief(F, door, -.8, -.76, WOOD, sides=False)
    m.relief(F, door.intersection(box(-3, 4.6, 3, 9)), -.76, -.70, GREEN, sides=False)
    m.relief(F, disc(0, 5.3, .5, 6).difference(disc(0, 5.3, .42, 6)), -.70, -.64, GREEN)
    m.block(F, -1.55, 1.55, 4.4, 4.65, -.76, -.5, WOOD)
    m.relief(F, round_top(4.5, 7.4, 0, -.5, 8).difference(door), 0, .12)
    big = bay(m, F, 4.2, 3.6, 6.0, 0, 9.4, 4, 0, .7, "flames", hood=None, trim=.4)
    eye = disc(0, 16.0, .55, 6)
    m.relief(F, eye, -.4, -.38, GLASS, sides=False)
    m.relief(F, disc(0, 16.0, .75, 6).difference(eye), 0, .08)
    wall(m, F, 0, Polygon([(-w - .2, FOOT_ - 1), (w + .2, FOOT_ - 1), (w + .2, walls), (0, ridge + .2), (-w - .2, walls)]), [door, big, eye], .8)
    m.ledge(F, -w, w, 8.7, .35, 0, .3)
    m.ledge(F, -w, w, walls - .1, .3, 0, .25)
    for e in (-1, 1):
        coping(m, F, (e * (w + .4), walls - .1), (0, ridge + .2), 0, .8, .25)
        x = e * (w - .1)
        pier(m, F, x, .55, FOOT_ - 1, 13.0, 1.4, stages=3)
        for y, tall in ((8.6, 3.4), (11.6, 3.2)):
            m.pinnacle(F.at([x, y], .7), .8, tall)
        far = e * 9.0                                                                                        # the outer pier, wider step by step towards the ground
        for a, b, half, out in ((FOOT_ - 1, 4.8, .95, 1.6), (4.8, 9.0, .8, 1.1), (9.0, 14.6, .7, .7)):
            m.block(F, far - half, far + half, a, b, -1.0, out)
            m.strip(F, far - half, far + half, [(out, b), (out - .5, b + .6)])
        m.block(F, far - .85, far + .85, 14.6, 14.95, -1.1, .85)
        t = np.linspace(0, 1, 9)
        near, end = e * w, far - e * .7
        under = np.column_stack([near + (end - near) * t, 9.6 + (12.9 - 9.6) * np.cos(t * math.pi / 2) ** .8])
        m.relief(F, Polygon([(near, 13.6), *under, (end, 10.9)]).buffer(0), -.9, -.1, back=True)
        coping(m, F, (near, 13.6), (end, 10.9), -.1, .8, .1, high=.2)
        x0, x1 = sorted((e * w, end))
        q = bay(m, F, 2.8, 1.9, 3.5, e * 6.4, 3.4, 3, -.3, .5, "lights", trim=.25, bar=.07)
        d = box(e * 6.4 - .8, -2, e * 6.4 + .8, 2.6)
        m.relief(F, d, -.7, -.66, WOOD, sides=False)
        wall(m, F, -.3, Polygon([(x0, FOOT_ - 1), (x1, FOOT_ - 1), (x1, 10.6 if e < 0 else 8.9), (x0, 8.9 if e < 0 else 10.6)]), [q, d], .5)
        coping(m, F, (e * w, 10.6), (end, 8.9), -.3, .6, .2)


# --- Saint-François-Xavier (u: out of the front, towards Boulevard des Invalides) --------------------------------------------------------------------------------------------

def xavier(m, F, w, walls, ridge, st, finish):
    """1861 to 1874, by Lusson and Uchard, after the churches of the Italian Renaissance."""
    F = Frame((43.9, -.15, 0), (1, 0, 0))
    c = 9.2
    # The middle: a deep arch between two small doors, a rose between two saints.
    arch = round_top(5.0, 10.6, 0, 0, 9)
    inner = lunette(m, F, 0, 3.1, 0, 5.8, -.95, ring=.9, luck=120, deep=.35, wood=CLAY)
    wall(m, F, -.95, arch, [inner], .4)
    for e in (-1, 1):
        m.lathe(F.at([e * 2.15, 0], -.55), [(.34, 0), (.34, .5), (.24, .6), (.22, 6.6), (.36, 7.1), (.36, 7.3)], 10)
        m.buds(F.at([[e * 2.9, 10.3], [e * 2.3, 11.0]], .1), (.42, .16, .30))
    band = arch.buffer(.9, join_style="mitre").difference(arch).intersection(box(-5, 5.4, 5, 20))
    m.relief(F, band, 0, .22)
    m.relief(F, arch.buffer(1.1, join_style="mitre").difference(arch.buffer(.85, join_style="mitre")).intersection(box(-5, 5.4, 5, 20)), .1, .34)
    figures.put(m, F, "angel", 0, 10.9, .3, 1.5, STONE, version="light")
    holes, rose_ = [arch], disc(0, 20.2, 2.75, 10)
    for e in (-1, 1):
        holes.append(lunette(m, F, e * 6.2, 1.9, 0, 4.2, 0, ring=.8, luck=121 + e, columns_=True, wood=CLAY))
        q = box(e * 6.2 - 1.0, 8.4, e * 6.2 + 1.0, 10.4)
        m.relief(F, q.buffer(.28, join_style="mitre").difference(q), 0, .16)
        m.relief(F, disc(e * 6.2, 9.4, .62, 6), 0, .14)
        holes.append(aedicule(m, F, e * 6.2, 17.4, 2.9, 5.6, 125 + e))
        for x in (3.95, 8.5):
            pilaster(m, F, e * x, 0, 11.9, .46)
            pilaster(m, F, e * x, 15.6, 24.0, .42)
    m.relief(F, rose_, -.7, -.68, GLASS, sides=False)
    m.relief(F, rose_.difference(rose(0, 20.2, 2.7, 12)), -.68, -.4)
    m.relief(F, disc(0, 20.2, 3.5, 12).difference(rose_), 0, .24)
    a = np.arange(28) * math.pi / 14
    m.buds(F.at(np.column_stack([3.12 * np.cos(a), 20.2 + 3.12 * np.sin(a)]), .26), (.18, .12, .18))
    holes.append(rose_)
    wall(m, F, 0, box(-c, FOOT_ - 1, c, 24.2), holes, 1.0)
    beamed(m, F, -c, c, 11.9, 13.4, 0, .8, breaks=[(-4.5, 4.5, .24)])
    m.ledge(F, -c, c, 15.0, .5, 0, .35)
    beamed(m, F, -c, c, 24.0, 25.7, 0, .9)
    # The gable with its figures.
    t = Polygon([(-c - .3, 25.7), (c + .3, 25.7), (0, 30.8)])
    m.relief(F, t, -.9, -.1, back=True)
    m.relief(F, t.difference(t.buffer(-.55, join_style="mitre")), -.1, .85)
    figures.put(m, F, "seated_robe", 0, 26.3, .1, 2.9, STONE, version="light")
    for e in (-1, 1):
        for k, (name, x, tall) in enumerate((("angel", 1.6, 2.4), (figures.one("church", 131 + e), 3.0, 1.9), (figures.one("church", 135 + e), 4.3, 1.5))):
            figures.put(m, F, name, e * x, 26.3, .1, tall, STONE, turn=-e * 40, flip=e > 0, version="light")
        m.buds(F.at([[e * 5.4, 26.6], [e * 6.3, 26.5]], .1), (.5, .22, .3))
    m.lathe(F.at([0, 30.7], -.3), [(.5, 0), (.5, .5), (.35, .6), (.3, 1.2), (.5, 1.4), (0, 1.5)], 8)
    m.block(F, -.12, .12, 32.0, 33.6, -.4, -.18)
    m.block(F, -.55, .55, 32.7, 32.95, -.4, -.18)
    # The towers.
    r = 3.15
    for e in (-1, 1):
        cx = F.at([e * 12.4, 0], -r)
        for d in ((1, 0), (0, e), (-1, 0), (0, -e)):
            T = Frame((cx[0] + d[0] * r, cx[1] + d[1] * r, 0), (*d, 0))
            low = d != (-1, 0) and d != (0, -e)
            hs = []
            if low:
                hs = [lattice(m, T, 1.9, 4.6, 0, 4.4), lattice(m, T, 1.8, 4.2, 0, 17.6)]
                for q in (-1, 1):
                    m.block(T, q * 1.35 - .2, q * 1.35 + .2, 4.4, 8.0, 0, .2)
                    pilaster(m, T, q * (r - .45), 0, 11.9, .42)
                    pilaster(m, T, q * (r - .45), 15.6, 24.0, .40)
            twin = [round_top(1.15, 4.4, x, 30.2, 5) for x in (-.78, .78)]
            for q, x in zip(twin, (-.78, .78)):
                m.relief(T, q, -.7, -.68, DARK, sides=False)
                for y in np.arange(30.5, 34.0, .55):
                    m.strip(T, x - .55, x + .55, [(-.66, y + .32), (-.24, y)], LEAD)
            big = round_top(3.5, 6.0, 0, 29.6, 7)
            m.relief(T, big.buffer(.3, join_style="mitre").difference(big).intersection(box(-3, 33.0, 3, 40)), 0, .2)
            for q in (-1, 0, 1):
                m.lathe(T.at([q * 1.52, 30.2], .05), [(.2, 0), (.2, .2), (.14, .3), (.14, 2.8), (.24, 3.1), (.24, 3.3)], 7)
                pilaster(m, T, q * (r - .45), 28.9, 35.6, .4) if q else None
            wall(m, T, 0, box(-r, FOOT_ - 1 if low else 20, r, 36.0), [*hs, *twin], .7)
            tracery(m, T, -1.9, 1.9, 29.2, .9, .16, kind="cross", step=.95)
            station_clock(m, 0, 27.6, .1, .78, T)
            m.ledge(T, -r, r, 28.7, .35, 0, .35)
            if low:
                beamed(m, T, -r, r, 11.9, 13.4, 0, .8)
                m.ledge(T, -r, r, 15.0, .5, 0, .35)
                beamed(m, T, -r, r, 24.0, 25.7, 0, .9)
            beamed(m, T, -r, r, 35.6, 37.0, 0, .75)
            tracery(m, T, -r + .1, r - .1, 37.0, .85, .1)
        CP.LV.flat(m, box(cx[0] - r - .4, cx[1] - r - .4, cx[0] + r + .4, cx[1] + r + .4), 37.0, LEAD)
        m.lathe((cx[0], cx[1], 0), [(r * 1.02, 37.0), (r * 1.02, 37.9), (r * 1.06, 38.0), (r * 1.0, 39.3), (r * .86, 40.6), (r * .62, 41.8), (r * .32, 42.5), (.45, 42.8), (.5, 43.3), (.2, 43.7), (0, 44.0)], 16, LEAD)
        for k in range(8):
            b = (k + .5) * math.pi / 4
            d = np.array([math.cos(b), math.sin(b), 0])
            p = [np.array([cx[0], cx[1], 0]) + d * r * q * 1.03 + UP * h for q, h in ((1.03, 38.0), (.98, 39.3), (.84, 40.6), (.60, 41.8), (.30, 42.5))]
            monuments_pipe(m, p, .09, LEAD)
        CP.cross_on(m, cx[0], cx[1], 43.9, 1.8)


def monuments_pipe(m, p, r, finish):
    import monuments_centre
    monuments_centre.pipe(m, p, r, finish, 4)


# --- Notre-Dame de Lorette (u: into the church; Rue Laffitte ends in front of it) ------------------------------------------------------------------------------------------------

def lorette(m):
    """Lebas, 1836: a basilica of early Christian Rome behind four Corinthian columns."""
    v0, half, deep = .2, 7.9, 5.4
    B = Frame((-29.6, v0, 0), (-1, 0, 0))
    F = B.moved(z=deep)
    base = 1.4
    m.block(F, -half - .3, half + .3, FOOT_ - 3, base, -deep - .1, .5)
    steps(m, F, -half - .2, half + .2, .5 + base * 2.2, .5, 0, base, 8)
    xs = np.linspace(-6.75, 6.75, 4)
    for x in xs:
        CP.pillar(m, F.at([x, base], -1.0), .74, 11.9, fluted=False)
    for e in (-1, 1):                                                                                       # square pillars at the wall
        m.block(B, e * 6.75 - .75, e * 6.75 + .75, base, 12.0, 0, .8)
        m.buds(B.at([[e * 6.75 - .5, 12.4], [e * 6.75, 12.4], [e * 6.75 + .5, 12.4]], .8), (.3, .2, .6))
        m.block(B, e * 6.75 - .9, e * 6.75 + .9, 12.9, 13.3, 0, 1.0)
    top = base + 11.9
    m.block(F, -half + .2, half - .2, top, top + .8, -1.7, -.22)
    m.block(F, -half + .2, half - .2, top + .8, top + 2.1, -1.7, -.30)
    FR.letters(m, F, "BEATAE MARIAE VIRGINI LAURETANAE", 0, top + 1.1, .60, -.30, .05, finish=DARK, gap=.10, wide=.82)
    m.ledge(F, -half + .2, half - .2, top + 2.1, .7, -.3, .85)
    for e in (-1, 1):
        G = Frame(F.at([e * (half - .2), 0], -deep / 2) * [1, 1, 0], F.r * e)
        m.block(G, -deep / 2, deep / 2 - .22, top, top + 2.1, -1.4, 0)
        m.ledge(G, -deep / 2, deep / 2, top + 2.1, .7, 0, .85)
    TW_floor(m, box(-29.6 - deep + .4, v0 - half + .3, -29.5, v0 + half - .3), top + .1, top + .3)
    for i in range(3):                                                                                      # its ceiling has coffers
        for q in (xs[i] + xs[i + 1]) / 2 + np.array([0.0]):
            for k in (1.7, 3.6):
                c = F.at([q, 0], -k)
                m.lathe((c[0], c[1], 0), [(.9, top + .08), (.6, top + .02), (0, top + .02)], 4, STONE, True, math.pi / 4)
    y, tip = top + 2.8, 21.2
    t = Polygon([(-half - .4, y), (half + .4, y), (0, tip)])
    m.relief(F, t, -1.0, -.35, back=True)
    m.relief(F, t.difference(t.buffer(-.62, join_style="mitre")), -.35, .52)
    a = np.arange(-half, half, .5)
    m.buds(F.at(np.column_stack([a, np.full(len(a), y + .1)]), .5), (.13, .1, .1))
    tent(m, (-29.6, v0), (-29.6 - deep + .6, v0), half + .6, y, tip + .05, LEAD)
    # Nanteuil's relief: angels pay homage to the Virgin.
    m.block(F, -.9, .9, y + .6, y + .95, -.35, .3)
    figures.put(m, F, "madonna", 0, y + .95, 0, 2.5, STONE, version="light")
    for e in (-1, 1):
        figures.put(m, F, "angel", e * 1.5, y + .62, -.02, 1.9, STONE, turn=-e * 55, flip=e > 0, tilt=8, version="light")
        figures.put(m, F, "angel_trumpet", e * 2.9, y + .62, 0, 1.55, STONE, turn=-e * 60, flip=e > 0, tilt=14, version="light")
        m.buds(F.at([[e * 4.1, y + .95], [e * 4.6, y + .85], [e * 5.1, y + .75]], .05), (np.array([[.42, .22, .32], [.4, .2, .22], [.36, .16, .14]])))
    for x, h, name, tall in ((0, tip, "nymph_robe", 2.9), (-half + .5, y + .55, figures.one("church", 141), 2.5), (half - .5, y + .55, figures.one("church", 143), 2.5)):
        m.lathe(F.at([x, h - .3], -.4), [(.62, 0), (.62, .8), (.5, .85), (.5, .95), (0, .95)], 4, STONE, True, math.pi / 4)
        try:
            figures.put(m, F, name, x, h + .65, -.4, tall, STONE, version="light")
        except KeyError:
            figures.put(m, F, "madonna", x, h + .65, -.4, tall, STONE, version="light")
        if x == 0:                                                                                           # Charity has two children with her
            figures.put(m, F, "putto", .75, h + .65, -.3, 1.45, STONE, turn=-30, version="light")
    # The wall behind the columns, and the low wings with their joints.
    door = box(-1.7, base, 1.7, 8.4)
    m.relief(B, door, -.6, -.56, BRONZE, sides=False)
    m.relief(B, box(-2.2, base, 2.2, 8.9).difference(door), .02, .22)
    m.ledge(B, -2.5, 2.5, 8.9, .5, 0, .6)
    wall(m, B, 0, box(-half + .2, FOOT_ - 3, half - .2, top + .2), [door], .8)
    for y_ in np.arange(base + .75, top - .4, .75):
        for a_, b_ in ((-6.0, -2.3), (2.3, 6.0)):
            m.relief(B, box(a_, y_, b_, y_ + .68), 0, .05)
    for e in (-1, 1):
        a_, b_ = sorted((e * (half - .2), e * 12.4))
        q = box(e * 9.9 - .85, base, e * 9.9 + .85, 5.0)
        m.relief(B, q, -.5, -.46, DARK, sides=False)
        m.relief(B, q.buffer(.32, join_style="mitre").difference(q).intersection(box(-20, base, 20, 9)), 0, .16)
        CP.hood(m, B, e * 9.9, 5.4, 1.7, .8, .1, crest=False)
        wall(m, B, 0, box(a_, FOOT_ - 3, b_, 11.4), [q], .6)
        for k, y_ in enumerate(np.arange(base, 9.0, .62)):                                                      # rusticated corners
            m.block(B, *sorted((e * 12.4, e * (12.4 - (1.5 if k % 2 else 1.0)))), y_, y_ + .56, 0, .14)
        m.ledge(B, a_, b_, 9.3, .7, 0, .5)
        m.block(B, a_, b_, 10.0, 11.4, -.2, .05)
        m.block(B, a_, b_, base - .3, base, -.2, .2)
        steps(m, B, *sorted((e * 8.4, e * 11.4)), 3.4, .0, 0, base, 8)
    u, v, r = 24.8, .4, 4.1                                                                                  # the belfry over the choir
    for d in ((1, 0), (0, 1), (-1, 0), (0, -1)):
        T = Frame((u + d[0] * r, v + d[1] * r, 0), (*d, 0))
        q = round_top(4.4, 3.4, 0, 22.4, 9)
        m.relief(T, q, -.5, -.48, GLASS, sides=False)
        for k in range(1, 6):
            a = math.pi * k / 6
            m.relief(T, LineString([(0, 23.6), (2.2 * math.cos(a), 23.6 + 2.2 * math.sin(a))]).buffer(.05).intersection(q), -.48, -.4, IRON)
        m.relief(T, q.buffer(.35, join_style="mitre").difference(q), 0, .16)
        wall(m, T, 0, box(-r, 16, r, 27.0), [q], .6)
        for e in (-1, 1):
            pilaster(m, T, e * (r - .5), 21.2, 26.2, .42, order="doric", foot=.3)
        m.ledge(T, -r, r, 20.8, .4, 0, .3)
        for x in np.arange(-r + .3, r, .62):
            m.block(T, x - .13, x + .13, 27.0, 27.5, 0, .5)
        beamed(m, T, -r, r, 26.2, 28.2, 0, .8)
    m.lathe((u, v, 0), [(r * 1.414 + .6, 28.2), (r * 1.3, 28.5), (.7, 29.6), (.35, 29.7), (.35, 30.0)], 4, LEAD, True, math.pi / 4)
    m.lathe((u, v, 0), [(0, 30.0), (.45, 30.15), (.62, 30.55), (.45, 30.95), (0, 31.1)], 12, VERDIGRIS)
    m.block(Frame((u, v, 0), (-1, 0, 0)), -.07, .07, 31.0, 33.4, -.07, .07)
    m.block(Frame((u, v, 0), (-1, 0, 0)), -.6, .6, 32.4, 32.54, -.07, .07)
    return box(-29.6 - deep - 1.0, v0 - half - .6, -29.4, v0 + half + .6)


# --- Saint-Christophe de Javel (u: towards Rue de la Convention's side street) ---------------------------------------------------------------------------------------------------

def christophe(m):
    """1926 to 1930, by Besnard: the first church of cast concrete, each part made on the building site in moulds; brick on its base and in both towers."""
    V = -4.0
    G = Frame((17.3, V, 0), (1, 0, 0))                                                                        # the gable: a screen of openwork
    half, eaves, tip = 9.2, 19.6, 27.0
    line = lambda x: eaves + (tip - eaves) * (1 - abs(x) / half)
    shape = Polygon([(-half, FOOT_), (half, FOOT_), (half, eaves), (1.4, line(1.4)), (1.4, 27.6), (.9, 28.6), (-.9, 28.6), (-1.4, 27.6), (-1.4, line(1.4)), (-half, eaves)])
    wall(m, G, 0, shape, [], .7, CONCRETE)
    edge = shape.difference(shape.buffer(-.75, join_style="mitre")).intersection(box(-20, 9, 20, 40))
    m.relief(G, edge, 0, .3, CONCRETE)
    for e in (-1, 1):
        for x in np.arange(1.8, half - .4, .42):
            m.relief(G, disc(e * x, line(x) - .38, .11, 3), .3, .32, DARK, sides=False)
        for x in (2.0, 3.9, 5.8, 7.7):                                                                          # ribs, and between them rows of small panes
            m.block(G, e * x - .16, e * x + .16, 9.4, line(x) - .7, 0, .26, CONCRETE)
        for x0, x1 in ((2.16, 3.74), (4.06, 5.64), (5.96, 7.54), (7.86, 8.5)):
            n = 3 if x1 - x0 > 1 else 1
            for k, y in enumerate(np.arange(10.6, line(x0) - 1.4, .52)):
                if k % 7 == 6:
                    continue
                for i in range(n):
                    x = e * (x0 + (i + .5) * (x1 - x0) / n)
                    if y + .3 < line(abs(x)) - 1.0:
                        m.relief(G, Polygon([(x - .19, y), (x, y + .22), (x + .19, y), (x, y - .22)]), .02, .04, DARK, sides=False)
                m.block(G, *sorted((e * x0, e * x1)), y + .26, y + .30, 0, .07, CONCRETE)
    q = round_top(1.9, 5.2, 0, 20.6, 7)
    m.relief(G, q.buffer(.35, join_style="mitre").difference(q), 0, .5, CONCRETE)
    figures.put(m, G, "seated_robe" if False else "saint", 0, 20.9, .2, 4.0, CONCRETE, version="light")
    figures.put(m, G, "putto", .35, 23.4, .35, 1.3, CONCRETE, version="light")
    m.relief(G, disc(0, 27.2, .78, 7).difference(disc(0, 27.2, .58, 7)), .0, .42, CONCRETE)
    m.block(G, -.1, .1, 26.7, 27.7, 0, .4, CONCRETE)
    m.block(G, -.42, .42, 27.2, 27.38, 0, .4, CONCRETE)
    # The porch.
    P = Frame((21.9, V, 0), (1, 0, 0))
    arch = round_top(6.6, 10.4, 0, 0, 12)
    porch = Polygon([(-4.4, FOOT_), (4.4, FOOT_), (4.4, 10.9), (0, 13.9), (-4.4, 10.9)])
    m.relief(P, porch.difference(arch), -.9, 0, CONCRETE, back=True)
    ring = arch.buffer(.75, join_style="mitre").difference(arch).intersection(box(-9, 0, 9, 30))
    m.relief(P, ring, 0, .16, CONCRETE)
    for y in np.arange(.6, 7.0, .5):                                                                            # its jambs are cast with a pattern
        for e in (-1, 1):
            m.relief(P, Polygon([(e * 3.68 - .24, y), (e * 3.68, y + .2), (e * 3.68 + .24, y), (e * 3.68, y - .2)]), .16, .24, CONCRETE)
    a = np.radians(np.arange(8, 176, 9))
    m.buds(P.at(np.column_stack([np.cos(a) * 3.68, 7.1 + np.sin(a) * 3.68]), .16), (.2, .1, .2), CONCRETE)
    m.relief(P, disc(0, 12.1, .7, 6).difference(rose(0, 12.1, .6, 6)), 0, .12, CONCRETE)
    for e in (-1, 1):
        coping(m, P, (e * 4.9, 10.75), (0, 14.05), 0, 1.0, .35, CONCRETE, high=.3)
        S = Frame(P.at([e * 4.4, 0], -2.3) * [1, 1, 0], P.r * e)
        wall(m, S, 0, box(-2.3, FOOT_, 2.3, 10.9), [], .5, CONCRETE)
        m.block(P, *sorted((e * 3.3, e * 2.2)), 1.6, 4.4, -4.4, -4.0, CONCRETE)
    t = np.linspace(0, math.pi, 13)                                                                              # the vault inside, with its coffers
    c = np.column_stack([3.3 * np.cos(t), 7.1 + 3.3 * np.sin(t)])
    for (x0, y0), (x1, y1) in zip(c[:-1], c[1:]):
        n = -np.array([(x0 + x1) / 2, (y0 + y1) / 2 - 7.1]) / 3.3
        m.quads(np.array([[P.at([x0, y0], -.9), P.at([x1, y1], -.9), P.at([x1, y1], -4.4), P.at([x0, y0], -4.4)]]), np.array([P.r * n[0] + UP * n[1]]), CONCRETE)
    for z in (-1.4, -2.6, -3.8):
        band = Polygon([*c, *(c[::-1] * [.94, 1] - [0, .0])])
        ring = round_top(6.6, 10.4, 0, 0, 12).difference(round_top(6.2, 10.2, 0, 0, 12)).intersection(box(-9, 7.0, 9, 20))
        m.relief(P, ring, z - .15, z, CONCRETE, back=True)
    for e in (-1, 1):
        I = Frame(P.at([e * 3.3, 0], -2.6) * [1, 1, 0], -P.r * e)
        m.relief(I, box(-1.8, FOOT_, 1.8, 7.1), -.1, 0, CONCRETE)
    B = P.moved(z=-4.4)
    big = round_top(5.4, 6.9, 0, 1.9, 10)
    door = round_top(1.9, 4.2, 0, 1.9, 7)
    m.relief(B, round_top(6.6, 10.4, 0, 0, 12), -.02, 0, CONCRETE)
    m.relief(B, round_top(3.5, 5.3, 0, 1.9, 9).difference(door), 0, .1, CONCRETE)
    m.relief(B, round_top(4.9, 6.2, 0, 1.9, 9).difference(round_top(3.5, 5.3, 0, 1.9, 9)), 0, .45, CONCRETE)
    del big
    for k, ch in enumerate("REGARDE SAINT CHRISTOPHE ET VA T EN RASSURE"):                                        # what the arch over the door says
        a = math.pi * (1 - (k + 1.5) / 45.0)
        if ch != " ":
            L = B.moved(2.1 * math.cos(a), 5.65 + 2.1 * math.sin(a), .45)
            w_ = Frame(L.o, L.n)
            w_.r = L.r * math.sin(a) - UP * math.cos(a)
            up = L.r * math.cos(a) + UP * math.sin(a)
            letter_on(m, w_, up, ch, .34)
    for i in range(7):
        a = math.pi * (i + .5) / 7
        m.relief(B, disc(1.36 * math.cos(a), 5.2 + 1.36 * math.sin(a), .24, 4), .1, .12, DARK, sides=False)
    m.relief(B, door, .1, .16, CLAY)
    m.block(B, -.04, .04, 1.9, 6.0, .16, .2, DARK)
    steps(m, P, -4.2, 4.2, 1.2, -3.2, 0, 1.9, 11)
    m.block(P, -3.3, 3.3, FOOT_, 1.9, -4.4, -3.2, CONCRETE)
    roof = [(4.9, 11.0), (0, 14.3)]
    for e in (-1, 1):
        p = [P.at([e * x, y], z) for x, y in roof for z in (.2, -4.7)]
        plane(m, np.array([p[0], p[1], p[3], p[2]]), VERDIGRIS)
        for k in np.linspace(-.2, -4.4, 8):
            m.strip(Frame(P.at([0, 0], k) * [1, 1, 0], P.n), 0, 0, []) if False else None
    # The low front of brick on both sides.
    for x0, x1, windows in ((-14.2, -4.4, (-8.0,)), (4.4, 12.6, (7.6, 10.9))):
        L = Frame((21.5, V, 0), (1, 0, 0))
        holes = []
        for x in windows:
            for e in (-.45, .45):
                q = round_top(.55, 3.8, x + e, 3.4, 4)
                holes.append(q)
                m.relief(L, q, -.4, -.38, GLASS, sides=False)
            m.block(L, x - 1.0, x + 1.0, 3.1, 3.35, 0, .2, CONCRETE)
            m.relief(L, box(x - .95, 7.3, x + .95, 7.6), 0, .1, CONCRETE)
            for i in range(4):
                g = box(x - .75 + i * .42, .5, x - .53 + i * .42, 1.5)
                m.relief(L, g, .03, .05, DARK, sides=False)
        wall(m, L, 0, box(x0, 2.2, x1, 8.4), holes, .5, BRICK)
        m.block(L, x0, x1, FOOT_, 2.2, -.5, .03, CONCRETE)
        m.ledge(L, x0, x1, 7.8, .5, 0, .4, CONCRETE)
        m.strip(L, x0, x1, [(.6, 8.35), (.6, 8.5), (-4.0, 9.0)], VERDIGRIS)
    L = Frame((21.12, V, 0), (1, 0, 0))                                                                        # the house of the priests, up to the tower
    holes = [round_top(.6, h, x + e, y, 4) for x in (14.4, 16.6) for e in (-.42, .42) for y, h in ((3.4, 3.2), (9.4, 2.4))] + [round_top(.5, 1.9, 13.4 + i * .72, 13.6, 4) for i in range(6)]
    for q in holes:
        m.relief(L, q, -.10, -.08, GLASS, sides=False)
    wall(m, L, 0, box(13.0, 2.2, 17.9, 17.4), holes, .10, BRICK)
    for y in (2.2, 8.6, 12.8, 16.0):
        m.block(L, 13.0, 17.9, y, y + .3, 0, .16, CONCRETE)
    # The left tower: square, of brick.
    c = (16.9, -15.2)
    for d in ((1, 0), (0, 1), (-1, 0), (0, -1)):
        T = Frame((c[0] + d[0] * 1.75, c[1] + d[1] * 1.75, 0), (*d, 0))
        hs = [round_top(.62, 2.6, x, 19.4, 4) for x in (-.8, 0, .8)] + [box(-.3, 15.4, .3, 17.4), box(-.3, 10.6, .3, 13.4)]
        for q in hs:
            m.relief(T, q, -.4, -.38, DARK, sides=False)
        wall(m, T, 0, box(-1.75, FOOT_, 1.75, 23.0), hs, .5, BRICK)
        for y in (14.6, 18.6, 22.6):
            m.block(T, -1.85, 1.85, y, y + .35, -.1, .14, CONCRETE)
    m.lathe((*c, 0), [(2.85, 23.0), (2.8, 23.2), (.3, 25.4), (.3, 26.0), (0, 26.1)], 4, CONCRETE, True, math.pi / 4)
    # The right tower: eight sides, a lantern of concrete.
    c, r = (18.1, 16.0), 2.75
    for k in range(8):
        a = k * math.pi / 4
        d = np.array([math.cos(a), math.sin(a), 0])
        s_ = r * math.tan(math.pi / 8)
        T = Frame(np.array([*c, 0]) + d * r, d)
        blind = round_top(1.3, 8.0, 0, 19.4, 5)
        m.relief(T, blind, -.15, -.13, BRICK, sides=False)
        wall(m, T, 0, box(-s_, FOOT_, s_, 31.0), [blind], .3, BRICK)
        for y in (2.0, 9.6, 17.6):
            m.block(T, -s_, s_, y, y + .4, -.1, .12, CONCRETE)
        for y in (4.0, 11.4):
            for x in (-.42, .42):
                m.relief(T, round_top(.45, 2.2, x, y, 4), .01, .03, GLASS, sides=False)
        for i in range(3):
            m.block(T, -s_ - .1 * i, s_ + .1 * i, 30.2 + i * .5, 30.7 + i * .5, -.1, .15 + .18 * i, CONCRETE)
        L = T.moved(z=.30)
        sl = (r + .3) * math.tan(math.pi / 8)
        hs = [round_top(.52, 1.15, x, y, 4) for x in (-.36, .36) for y in (33.4, 35.1, 36.8)]
        wall(m, L, 0, box(-sl, 31.7, sl, 39.0), hs, .35, CONCRETE)
        m.relief(L, box(-sl, 32.2, sl, 38.6), -1.4, -1.38, DARK, sides=False)
        m.block(L, -sl, -sl + .3, 32.0, 38.8, 0, .2, CONCRETE)
        m.block(L, sl - .3, sl, 32.0, 38.8, 0, .2, CONCRETE)
        m.ledge(L, -sl, sl, 38.6, .5, 0, .4, CONCRETE)
    m.lathe((*c, 0), [(3.75, 39.0), (3.7, 39.3), (2.2, 42.2), (.35, 45.0), (.2, 45.6), (0, 45.7)], 8, CONCRETE, True, math.pi / 8)
    CP.cross_on(m, *c, 45.6, 1.4)


def letter_on(m, W, up, ch, high):
    """One letter on a board that is turned in its own plane."""
    class Turned:
        o, r, n = W.o, W.r, W.n

        def at(self, xy, z):
            xy = np.asarray(xy, float)
            return self.o + xy[..., :1] * self.r + xy[..., 1:2] * up + np.asarray(z, float)[..., None] * self.n
    FR.letters(m, Turned(), ch, 0, 0, high, 0, .05, finish=DARK)


# --- Saint-Eugène-Sainte-Cécile (u: out of the front, towards Rue Sainte-Cécile) -----------------------------------------------------------------------------------------------------

def eugene(m, F, w, walls, ridge, st, finish):
    """Boileau, 1855: the first church of Paris with a frame of iron, which nobody sees from outside; there it wears a plain Gothic of the 13th century."""
    P = F.moved(z=1.1)
    door = gate(m, P, 0, 5.0, 4.2, 7.2, 3, 0, lintel=3.6, leaf=CLAY, field=None, step=.36, leaves_=False)
    m.relief(P, door.intersection(box(-3, 3.65, 3, 9)), -1.5, -1.45, sides=False)
    for k in range(4):
        m.relief(P, rose(-.9 + k * .6, 3.95, .22, 4), -1.40, -1.38, DARK, sides=False)
    for e in (-1, 1):
        coping(m, P, (e * 3.4, 6.2), (0, 12.1), 0, .5, .25, leaves=.8, high=.3)
        m.pinnacle(P.at([e * 3.5, 6.4], -.2), .7, 3.4)
    face = Polygon([(-3.4, FOOT_), (3.4, FOOT_), (3.4, 6.4), (0, 12.2), (-3.4, 6.4)])
    eye = rose(0, 9.1, .85, 5)
    m.relief(P, eye, -.4, -.38, DARK, sides=False)
    for x, y in ((-1.1, 8.1), (1.1, 8.1), (0, 10.6)):
        m.relief(P, disc(x, y, .3, 5).difference(rose(x, y, .24, 5)), 0, .1)
    wall(m, P, 0, face, [door, eye], .9)
    m.buds(P.at([[0, 12.8], [0, 13.3]], 0), (.22, .22, .32))
    for e in (-1, 1):
        small = gate(m, F, e * 4.35, 1.7, 2.6, 4.0, 1, 0, lintel=2.5, leaf=CLAY, field=None, step=.4, leaves_=False, z=.5)
        wall(m, F, .5, box(*sorted((e * 3.4, e * 5.4))[:1], FOOT_, sorted((e * 3.4, e * 5.4))[1], 6.4), [small], .5)
        coping(m, F, (e * 5.4, 4.0), (e * 4.35, 5.4), .5, .1, .2, high=.2)
        coping(m, F, (e * 3.3, 4.0), (e * 4.35, 5.4), .5, .1, .2, high=.2)
        m.relief(F, rose(e * 4.35, 5.85, .3, 4), .5, .54, DARK, sides=False)
        m.rail(F, *sorted((e * 3.0, e * 5.4)), 6.5, 1.3, .55, .2, step=.5)
        m.relief(F, pointed(.8, .7, 1.3, e * 4.2, 8.2, 5), .02, .05, sides=False)
        m.relief(F, pointed(1.1, .8, 1.5, e * 4.2, 8.1, 5).difference(pointed(.8, .7, 1.3, e * 4.2, 8.2, 5)), 0, .14)
        x = e * (w + .45)
        pier(m, F, x, .62, FOOT_, 12.0, 1.5, stages=3)
        m.pinnacle(F.at([x, 11.6], .7), 1.0, 4.4)
        m.block(F, x - .42, x + .42, 11, 19.6, -.2, .55)
        m.pinnacle(F.at([x, 19.6], .1), .9, 5.6)
        m.pinnacle(F.at([e * 2.7, 11.0], .1), .5, 3.2)
    wheel, top = disc(0, 16.8, 2.0, 9), 20.7
    m.relief(F, wheel, -.7, -.68, GLASS, sides=False)
    m.relief(F, wheel.difference(rose(0, 16.8, 1.95, 12)), -.68, -.42)
    m.relief(F, disc(0, 16.8, 2.65, 10).difference(disc(0, 16.8, 2.3, 10)), 0, .22)
    m.relief(F, disc(0, 16.8, 2.3, 10).difference(wheel), 0, .10)
    wall(m, F, 0, Polygon([(-w - .3, FOOT_), (w + .3, FOOT_), (w + .3, top), (0, ridge + .2), (-w - .3, top)]), [wheel, *(box(x - r, FOOT_, x + r, h) for x, r, h in ((0, 1.6, 6.6), (-4.35, .62, 4.1), (4.35, .62, 4.1)))], .8)
    t = np.radians(np.linspace(14, 166, 14))
    m.relief(F, LineString(np.column_stack([5.0 * np.cos(t), 16.4 + 5.0 * np.sin(t) * 1.06])).buffer(.16, cap_style="flat"), 0, .16)
    for e in (-1, 1):
        coping(m, F, (e * (w + .5), top - .1), (0, ridge + .2), 0, .8, .3)
        # The front of an aisle under half a gable.
        x0, x1 = sorted((e * (w + .3), e * 14.2))
        long = bay(m, F, 2.1, 5.6, 7.2, e * 9.9, 7.4, 2, 0, .5, "ringed", trim=.28)
        round_ = disc(e * 9.9, 5.2, .75, 6)
        m.relief(F, round_, -.4, -.38, GLASS, sides=False)
        m.relief(F, disc(e * 9.9, 5.2, 1.0, 6).difference(round_), 0, .14)
        pair = [bay(m, F, 1.3, 1.6, 2.5, e * 9.9 + k * 1.1, 1.3, 2, 0, .4, "lights", trim=.18, bar=.06) for k in (-1, 1)]
        wall(m, F, 0, Polygon([(x0, FOOT_), (x1, FOOT_), (x1, 14.6 if e > 0 else 18.0), (x0, 18.0 if e > 0 else 14.6)]), [long, round_, *pair], .7)
        coping(m, F, (e * (w + .3), 18.0), (e * 14.2, 14.6), 0, .8, .25)
        m.ledge(F, x0, x1, 6.7, .3, 0, .25)
        m.ledge(F, x0, x1, .9, .25, 0, .2)
        pier(m, F, e * 13.8, .6, FOOT_, 11.0, 1.2, stages=2)
        m.block(F, e * 13.8 - .4, e * 13.8 + .4, 10, 14.8, -.2, .5)
        m.pinnacle(F.at([e * 13.8, 14.8], .1), .85, 4.0)
    m.lathe(F.at([0, ridge], -.4), [(.45, 0), (.4, .7), (.2, .9), (.3, 1.2), (0, 1.3)], 6)
    CP.cross_on(m, 21.2, 0, ridge + 1.2, 1.8)


def eugene_ends(m, F, w, low, high, st, finish):
    """A gable of the aisles over Rue du Conservatoire: two tall windows, an eye above, small windows below."""
    foot = CP.FOOT if low is None else low
    holes = [bay(m, F, 1.7, 5.6, 7.4, x, 6.9, 2, 0, .5, "ringed", trim=.12) for x in (-w * .48, w * .48)]
    eye = disc(0, 14.4, .85, 6)
    m.relief(F, eye, -.4, -.38, GLASS, sides=False)
    m.relief(F, disc(0, 14.4, 1.05, 6).difference(eye), 0, .1)
    small = [bay(m, F, 1.7, 0, 2.2, x, 2.4, 2, 0, .4, "lights", trim=.1, round_=True, bar=.05) for x in (-w * .48, w * .48)]
    wall(m, F, 0, box(-w, foot, w, high), [*holes, eye, *small], .6)
    m.ledge(F, -w, w, 5.6, .3, 0, .25)
    for x in (-w, 0, w):
        m.block(F, x - .35, x + .35, foot, 5.7, -.1, .6)
        m.block(F, x - .28, x + .28, 5.6, 11.6 if x else 9.8, -.1, .35)
        m.block(F, x - .42, x + .42, 11.6 if x else 9.8, 12.0 if x else 10.2, -.1, .5)


# --- Notre-Dame des Victoires (u: out of the front, towards Place des Petits-Pères) -----------------------------------------------------------------------------------------------------

def victoires(m, F, w, walls, ridge, st, finish):
    """Cartaud, 1740: Ionic below, Corinthian above, with sides that swing up from the lower storey."""
    door = lunette(m, F, 0, 2.9, .5, 6.4, 0, ring=.8, wood=CLAY, deep=.7)
    m.relief(F, Polygon([(-1.2, 7.6), (1.2, 7.6), (.8, 9.0), (-.8, 9.0)]), -.66, -.60, TRAVERTINE)
    for k in range(17):                                                                                         # the glory over it: rays, clouds and the heads of angels
        a = math.pi * (k + .5) / 17 * 1.24 - .38
        long = (2.3, 1.7, 2.0)[k % 3]
        d, n = np.array([math.cos(a), math.sin(a)]), np.array([-math.sin(a), math.cos(a)])
        m.relief(F, Polygon([d * .5 + n * .07, d * long + n * .16, d * long - n * .16, d * .5 - n * .07] + np.array([0, 10.9])), .3, .46)
    luck = np.random.default_rng(5)
    a = luck.uniform(0, 2 * math.pi, 14)
    m.buds(F.at(np.column_stack([np.cos(a) * luck.uniform(.4, 1.1, 14), 10.7 + np.sin(a) * .55]), .5), np.column_stack([luck.uniform(.25, .5, 14), np.full(14, .3), luck.uniform(.2, .36, 14)]))
    for x, y in ((-.55, 11.0), (0, 11.4), (.55, 11.0), (.1, 10.4), (.8, 10.6)):
        m.buds(F.at([x, y], .84), (.17, .17, .21))
        m.buds(F.at([[x - .27, y - .02], [x + .27, y - .02]], .78), (.2, .06, .13))
    holes = [door]
    for e in (-1, 1):
        holes.append(lunette(m, F, e * 10.4, 2.3, .3, 4.0, 0, ring=.4, wood=CLAY, field=CLAY))
        CP.hood(m, F, e * 10.4, 7.0, 1.8, .7, .1, "round", crest=False)
        for x in (3.5, 7.2, 8.2):
            pilaster(m, F, e * x, .0, 12.2, .52, .28, order="ionic", foot=1.6)
        m.relief(F, box(*sorted((e * 4.4, e * 6.3))[:1], 2.4, sorted((e * 4.4, e * 6.3))[1], 11.2), 0, .06)
    wall(m, F, 0, box(-12.2, FOOT_, 12.2, 12.4), holes, .8)
    beamed(m, F, -12.2, 12.2, 12.2, 14.2, 0, .9, breaks=[(-8.8, 8.8, .3)])
    m.block(F, -12.2, 12.2, 14.2, 14.7, -.8, .1)
    TW_floor(m, box(28.6, -12.2, 30.0, 12.2), 14.0, 14.15, LEAD)
    window = round_top(3.2, 6.8, 0, 14.9, 8)
    m.relief(F, window, -.7, -.68, GLASS, sides=False)
    for x in np.arange(-1.2, 1.5, .8):
        m.block(F, x - .03, x + .03, 14.9, 21.6, -.68, -.62, IRON)
    for y in np.arange(15.6, 21.4, .8):
        m.block(F, -1.6, 1.6, y - .03, y + .03, -.68, -.62, IRON)
    m.relief(F, window.buffer(.42, join_style="mitre").difference(window).intersection(box(-3, 14.7, 3, 30)), 0, .22)
    m.buds(F.at([[0, 22.2], [-.4, 21.9], [.4, 21.9]], .25), (.32, .2, .4))
    m.lathe(F.at([0, 0], .0), [(0, 0)], 4) if False else None
    m.relief(F, disc(0, 15.9, 1.15, 8), -.5, .1)
    station_clock(m, 0, 15.9, .14, .82, F)
    upper = Polygon([(-7.4, 14.2), (7.4, 14.2), (7.4, 23.0), (-7.4, 23.0)])
    wall(m, F, 0, upper, [window], .8)
    for e in (-1, 1):
        for x in (3.3, 6.5, 7.1):
            pilaster(m, F, e * x, 14.7, 22.7, .50, .26 if x != 7.1 else .16, foot=.8)
        t = np.linspace(0, math.pi / 2, 9)                                                                       # the wing that swings up
        c = np.column_stack([7.4 + 3.4 * (1 - np.sin(t)), 14.7 + 7.4 * (1 - np.cos(t))])
        q = Polygon([(7.3, 14.2), (10.9, 14.2), *c, (7.3, 22.1)]).buffer(0)
        m.relief(F, shapely.transform(q, lambda p: p * [e, 1]), -.8, 0, back=True)
        edge = LineString(c).buffer(.2, cap_style="flat")
        m.relief(F, shapely.transform(edge, lambda p: p * [e, 1]), -.9, .16, back=True)
        m.block(F, e * 11.5 - .6, e * 11.5 + .6, 14.2, 15.6, -1.1, .1)
        m.lathe(F.at([e * 11.5, 15.6], -.5), [(.62, 0), (.62, .2), (.46, .3), (.16, 5.0), (0, 5.3)], 4, STONE, True, math.pi / 4)
    beamed(m, F, -7.6, 7.6, 22.7, 24.4, 0, .9)
    t = Polygon([(-8.2, 24.4), (8.2, 24.4), (0, 28.6)])
    m.relief(F, t, -.9, -.1, back=True)
    m.relief(F, t.difference(t.buffer(-.6, join_style="mitre")), -.1, .85)
    m.relief(F, disc(0, 26.0, .85, 7), -.1, .22)
    for e in (-1, 1):
        CP.swag(m, F, e * 2.6, 25.8, 1.2, .5, .0)
        m.buds(F.at([[e * 4.2, 25.2], [e * 5.0, 25.1]], .0), (.5, .15, .26))
    m.block(F, -.1, .1, 28.5, 30.6, -.5, -.3)
    m.block(F, -.6, .6, 29.6, 29.8, -.5, -.3)
    steps(m, F, -3.0, 3.0, 1.6, .5, 0, .5, 3)
    m.block(F, -3.0, 3.0, FOOT_, .5, -.4, .5)


# --- Saint-Pierre de Neuilly (u: out of the front, towards Avenue de Neuilly) ----------------------------------------------------------------------------------------------------------------------------

def neuilly(m, u, v, r):
    """The tower over the porch, 1887 to 1914, by Dauvergne: four storeys, a hollow turret at each corner, a spire of stone."""
    C = TRAVERTINE
    for d in ((1, 0), (0, 1), (-1, 0), (0, -1)):
        F = Frame((u + d[0] * r, v + d[1] * r, 0), (*d, 0))
        holes = []
        if d[0] > -1:                                                                                             # the porch is open on three sides
            q = round_top(4.0, 7.6, 0, 0, 8)
            holes.append(q)
            for k in range(3):
                b = q.buffer(.35 + .36 * k, join_style="mitre").difference(q.buffer(.05 + .36 * k, join_style="mitre")).intersection(box(-9, 4.6, 9, 20))
                m.relief(F, b, 0, .12 + .12 * k, C)
            for e in (-1, 1):
                column(m, F.at([e * 2.3, 0], .3), .24, 4.6, C)
            m.buds(F.at(np.column_stack([np.cos(np.radians(np.arange(6, 180, 12))) * 2.9, 5.6 + np.sin(np.radians(np.arange(6, 180, 12))) * 2.9]), .3), (.16, .14, .16), C)
        big = round_top(3.4, 6.4, 0, 14.2, 7)
        pair = [round_top(1.05, 4.2, x, 14.4, 5) for x in (-.75, .75)]
        m.relief(F, big, -.45, -.43, C, sides=False)
        for q in pair:
            m.relief(F, q, -.41, -.39, GLASS, sides=False)
        m.relief(F, disc(0, 19.2, .42, 5), -.41, -.39, GLASS, sides=False)
        m.relief(F, big.buffer(.4, join_style="mitre").difference(big).intersection(box(-5, 18.0, 5, 30)), 0, .24, C)
        for e in (-1, 0, 1):
            m.lathe(F.at([e * 1.4, 14.4], -.2), [(.16, 0), (.12, .2), (.12, 2.8), (.2, 3.1), (.2, 3.3)], 6, C)
        row = [round_top(.8, 2.0, x, 23.2, 4) for x in (-1.3, 0, 1.3)]
        for q in row:
            m.relief(F, q, -.4, -.38, DARK, sides=False)
            m.relief(F, q.buffer(.16, join_style="mitre").difference(q).intersection(box(-5, 24.4, 5, 30)), 0, .12, C)
        bells = [round_top(1.7, 5.8, x, 27.8, 6) for x in (-1.25, 1.25)]
        for q, x in zip(bells, (-1.25, 1.25)):
            m.relief(F, q, -.9, -.88, DARK, sides=False)
            for y in np.arange(28.3, 32.8, .6):
                m.strip(F, x - .85, x + .85, [(-.86, y + .34), (-.36, y)], LEAD)
            m.relief(F, q.buffer(.4, join_style="mitre").difference(q).intersection(box(-5, 32.6, 5, 40)), 0, .2, C)
        for x in (-2.35, 0, 2.35):
            for z in (.05, -.3):
                column(m, F.at([x, 27.8], z), .17, 4.6, C)
        wall(m, F, 0, box(-r, FOOT_, r, 35.0), [*holes, big, *row, *bells], .9, C)
        tracery(m, F, -r + .7, r - .7, 11.6, 1.1, .4, C, step=.9)
        for y, out in ((11.0, .45), (22.4, .3), (26.2, .4), (34.2, .6)):
            m.ledge(F, -r, r, y, .5, 0, out, C)
        for x in np.arange(-r + .4, r, .72):                                                                         # small arches under the cornice
            m.relief(F, box(x - .36, 33.2, x + .36, 34.2).difference(round_top(.5, .75, x, 33.1, 3)), 0, .26, C)
        for e in (-1, 1):
            for y0, y1, out, half in ((FOOT_, 11.0, 1.2, .8), (11.0, 21.6, .9, .7), (21.6, 26.2, .5, .6)):
                m.block(F, e * (r - half) - half, e * (r - half) + half, y0, y1, -.1, out, C)
                m.strip(F, e * (r - half) - half, e * (r - half) + half, [(out, y1), (out - .4, y1 + .6)], C)
        dormer = round_top(.85, 2.0, 0, 36.4, 5)
        D = F.moved(z=-.9)
        m.relief(D, box(-.85, 35.0, .85, 38.8).union(Polygon([(-1.05, 38.7), (1.05, 38.7), (0, 40.2)])).difference(dormer), -1.6, 0, C, back=True)
        m.relief(D, dormer, -.4, -.38, DARK, sides=False)
    TW_floor(m, box(u - r - .4, v - r - .4, u + r + .4, v + r + .4), 34.7, 35.0, C)
    TW_floor(m, box(u - r + .8, v - r + .8, u + r - .8, v + r - .8), 10.2, 10.4, C)
    B = Frame((u - r + .1, v, 0), (1, 0, 0))
    gate(m, B, 0, 3.8, 3.2, 5.6, 2, 151, lintel=3.1, round_=True, finish=C, step=.3, z=.65)
    for a in (-1, 1):                                                                                                 # the turrets
        for b in (-1, 1):
            cu, cv = u + a * (r - .75), v + b * (r - .75)
            for k in range(8):
                t = k * math.pi / 4
                m.lathe((cu + .72 * math.cos(t), cv + .72 * math.sin(t), 35.0), [(.17, 0), (.12, .2), (.12, 1.9), (.18, 2.1)], 5, C)
            m.lathe((cu, cv, 0), [(1.0, 37.0), (1.0, 37.8), (1.12, 37.9), (1.12, 38.1), (.05, 40.4)], 8, C, True, math.pi / 8)
            m.lathe((u + a * r * 1.02, v + b * r * 1.02, 0), [(1.0, 21.4), (1.0, 26.8), (1.15, 27.0), (1.15, 27.2), (.1, 28.4)], 10, C)
    q = r * 1.02
    m.lathe((u, v, 0), [(q, 35.0), (q * .84, 38.6), (q * .86, 38.9), (q * .56, 44.2), (q * .59, 44.5), (q * .24, 50.2), (q * .32, 50.5), (q * .30, 51.2), (.12, 53.0)], 8, C, True, math.pi / 8)
    for k in range(8):
        t = k * math.pi / 4
        d = np.array([math.cos(t), math.sin(t), 0])
        for z, rr in ((40.6, .74), (46.2, .46)):
            m.relief(Frame(np.array([u, v, 0]) + d * q * rr * 1.0, d), box(-.2, z, .2, z + 1.2), -.3, .0, DARK)
    CP.cross_on(m, u, v, 52.9, 3.0)


# --- Notre-Dame du Perpétuel-Secours (u: from Boulevard de Ménilmontant into the church) ----------------------------------------------------------------------------------------------------

ROCK = CP.ROCK


def quoins(m, F, x, y0, y1, side, finish=STONE, step=.62, long=.95, short=.6, out=.06):
    """White stones at the corner of a rubble wall; side: +1 if the wall lies to the right of x."""
    for k, y in enumerate(np.arange(y0, y1 - step * .5, step)):
        m.block(F, *sorted((x, x + side * (long if k % 2 else short))), y, y + step - .03, -.1, out, finish)


def perpetuel(m, F, w, walls, ridge, st, finish):
    """1892 to 1898, by Hennequet: rubble with white stone, in the manner of the 13th century. Its front is drawn after its other sides, because no free picture shows it."""
    for e in (-1, 1):
        pier(m, F, e * (w - .2), .75, FOOT_ - 3, walls - .5, 1.3, tip=4.0, stages=3)
        quoins(m, F, e * (w - .9), 11.8, walls - .8, -e)
    windows = [bay(m, F, 1.7, 4.6, 6.0, x, 13.9, 2, 0, .5, "ringed", trim=.3) for x in (-2.9, 0, 2.9)]
    wheel = disc(0, walls + 1.6, 1.25, 7)
    m.relief(F, wheel, -.5, -.48, GLASS, sides=False)
    m.relief(F, wheel.difference(rose(0, walls + 1.6, 1.2, 8)), -.48, -.3)
    m.relief(F, disc(0, walls + 1.6, 1.6, 7).difference(wheel), 0, .14)
    wall(m, F, 0, Polygon([(-w - .1, FOOT_ - 3), (w + .1, FOOT_ - 3), (w + .1, walls), (0, ridge + .3), (-w - .1, walls)]), [*windows, wheel], .8, finish)
    m.ledge(F, -w, w, 13.4, .4, 0, .3)
    m.ledge(F, -w, w, walls - .6, .35, 0, .25)
    for e in (-1, 1):
        coping(m, F, (e * (w + .3), walls), (0, ridge + .3), 0, .8, .25)
    CP.cross_on(m, -26.0, -2.0, ridge + .6, 1.8)
    fleche(m, 10.6, -2.0, 1.35, ridge + 1.9, ridge + 6.6, ridge + 22.4, SLATE)


def perpetuel_porch(m):
    """The way in, at the end of a small forecourt between two houses."""
    F, w, top = Frame((-31.0, -2.0, 0), (-1, 0, 0)), 6.5, 12.4
    door = gate(m, F, 0, 5.6, 4.0, 7.2, 3, 161, saints=(1.9, 1.9), lintel=3.8, pier=True, step=.4)
    sides = [bay(m, F, 1.3, 3.0, 4.1, x, 3.2, 2, 0, .5, "ringed", trim=.25) for x in (-5.0, 5.0)]
    wall(m, F, 0, box(-w, FOOT_ - 3, w, top), [door, *sides], .8, ROCK)
    m.relief(F, Polygon([(-3.7, FOOT_), (3.7, FOOT_), (3.7, 5.8), (0, 10.8), (-3.7, 5.8)]).difference(door), 0, .12)
    for e in (-1, 1):
        coping(m, F, (e * 3.9, 5.6), (0, 10.9), 0, .1, .35, leaves=.8, high=.3)
        quoins(m, F, e * w, 0, top - .6, -e)
        m.block(F, e * 3.9 - .3, e * 3.9 + .3, FOOT_, 6.4, 0, .45)
        m.pinnacle(F.at([e * 3.9, 6.4], .2), .7, 2.6)
    m.ledge(F, -w, w, top - .4, .45, 0, .35)
    tracery(m, F, -w, w, top, 1.0, .25, step=.8)
    CP.cross_on(m, -31.3, -2.0, top + .9, 1.3)


# --- Sainte-Jeanne-d'Arc (u: towards Rue de la Chapelle) ------------------------------------------------------------------------------------------------------------------------------------

def jeanne_arc(m):
    """Closson, 1932: a fortress of rubble and cast stone, never finished as planned; the church behind it was closed in 1964 in a plainer way."""
    F = Frame((28.6, -4.5, 0), (1, 0, 0))
    t = [(-4.1, 5.8), (-3.6, 6.6), (-2.4, 7.3), (-1.2, 7.7), (0, 7.85), (1.2, 7.7), (2.4, 7.3), (3.6, 6.6), (4.1, 5.8)]
    arch = Polygon([(-4.1, FOOT_ - 1), *t, (4.1, FOOT_ - 1)])
    top = [(-4.1, 18.6), (-3.2, 18.6), (-3.2, 18.95), (-2.4, 18.95), (-2.4, 18.6), (-1.2, 18.6), (-1.2, 18.95), (-.6, 18.95), (-.6, 19.4), (.6, 19.4), (.6, 18.95), (1.2, 18.95), (1.2, 18.6), (2.4, 18.6), (2.4, 18.95), (3.2, 18.95), (3.2, 18.6), (4.1, 18.6)]
    wall(m, F, 0, Polygon([(-4.1, FOOT_ - 1), *top, (4.1, FOOT_ - 1)]), [arch], 1.2)
    for y in np.arange(9.4, 18.4, 1.55):                                                                        # beds of cast stone, a little proud of each other
        m.ledge(F, -4.1, 4.1, y, .12, 0, .10, TRAVERTINE)
    for x, ys in ((-2.45, (15.2, 12.7, 10.2)), (0, (16.9, 14.3, 11.7)), (2.45, (15.8, 13.3, 10.5))):
        for y in ys:                                                                                            # stones that stand out like the ends of beams, with a pillar of rubble below
            m.block(F, x - .62, x + .62, y, y + .42, 0, .55, TRAVERTINE)
            for k in range(5):
                m.block(F, x - .42 + .05 * (k % 2), x + .42 - .05 * (k % 2), y - 1.75 + k * .35, y - 1.43 + k * .35, 0, .16 + .04 * (k % 2), OCHRE if k % 2 else STONE)
    c = np.array(t)
    for (x0, y0), (x1, y1) in zip(c[:-1], c[1:]):                                                                # the stepped stones over the arch
        m.block(F, x0, x1, min(y0, y1), max(y0, y1) + .75, -.2, .22, TRAVERTINE)
    B = F.moved(z=-2.6)
    doors = [Polygon([(x - w / 2, 0), (x + w / 2, 0), (x + w / 2, h - w * .22), (x, h), (x - w / 2, h - w * .22)]) for x, w, h in ((-2.75, 1.5, 4.6), (0, 2.7, 5.8), (2.75, 1.5, 4.6))]
    for q in doors:
        m.relief(B, q, -.5, -.44, WOOD, sides=False)
        x0, _, x1, y1 = q.bounds
        for x in np.arange(x0 + .22, x1, .26):
            m.block(B, x - .02, x + .02, 0, y1 - .7, -.44, -.41, DARK)
    wall(m, B, 0, arch.buffer(.4), doors, .5, TRAVERTINE)
    for a, b in zip(c[:-1], c[1:]):                                                                               # the vault of the porch
        n = np.array([(b - a)[1], -(b - a)[0]]) / np.linalg.norm(b - a)
        m.quads(np.array([[F.at(a, -1.1), F.at(b, -1.1), B.at(b, 0), B.at(a, 0)]]), np.array([F.r * n[0] + UP * n[1]]), TRAVERTINE)
    for e in (-1, 1):
        I = Frame(F.at([e * 4.1, 0], -1.3) * [1, 1, 0], -F.r * e)
        m.relief(I, box(-1.4, FOOT_ - 1, 1.4, 6.0), -.3, 0, OCHRE)
        m.lathe(F.at([e * 4.0, 0], .05), [(.45, 17.6), (.45, 20.0), (.55, 20.1), (0, 20.6)], 4, STONE, True, math.pi / 4)
    # The two towers: five sides of a ring of eight, with slits, on a base of two steps.
    for e, high, r in ((-1, 16.2, 4.45), (1, 15.4, 4.45)):
        o = F.at([e * 8.5, 0], .4)
        s = r * math.tan(math.pi / 8)
        for k in range(8):
            a = k * math.pi / 4
            d = np.array([math.cos(a), math.sin(a), 0])
            T = Frame(np.array([o[0], o[1], 0]) + d * r, d)
            holes = []
            if d[0] > .5:
                q = pointed(.75, 5.0, 5.9, 0, 2.9, 5)
                eye = disc(0, 12.6, .32, 5)
                holes = [q, eye]
                for h in holes:
                    m.relief(T, h, -.6, -.58, GLASS, sides=False)
                m.relief(T, q.buffer(.22, join_style="mitre").difference(q), 0, .05, TRAVERTINE)
            wall(m, T, 0, box(-s, FOOT_ - 1, s, high), holes, .8, STONE)
            for y in np.arange(3.6, high - .8, .9):                                                                # rough courses
                for j in range(3):
                    x = -s + (j + .5 + .25 * (int(y / .9) % 2)) * 2 * s / 3.2
                    if not holes or abs(x) > .95 or y > 9.4 and y < 11.8:
                        m.relief(T, box(max(x - .42, -s), y, min(x + .42, s), y + .34), 0, .05, OCHRE if (j + int(y / .9)) % 3 == 0 else TRAVERTINE)
            m.block(T, -s - .25, s + .25, FOOT_ - 1, 1.5, -.1, .6, TRAVERTINE)
            m.strip(T, -s - .25, s + .25, [(.6, 1.5), (.35, 1.75)], TRAVERTINE)
            m.block(T, -s - .15, s + .15, 1.75, 2.5, -.1, .35, TRAVERTINE)
            m.strip(T, -s - .15, s + .15, [(.35, 2.5), (.0, 2.9)], TRAVERTINE)
            m.ledge(T, -s - .05, s + .05, high - .3, .3, -.3, .5, TRAVERTINE)
        TW_floor(m, Polygon([(o[0] + r / math.cos(math.pi / 8) * math.cos(math.pi / 8 + k * math.pi / 4), o[1] + r / math.cos(math.pi / 8) * math.sin(math.pi / 8 + k * math.pi / 4)) for k in range(8)]), high - .35, high - .2, LEAD)
    J = F.at([4.6, 0], 5.6)                                                                                         # Joan with her banner, in bronze, before the right tower
    m.lathe((J[0], J[1], 0), [(.7, FOOT_), (.7, .3), (.55, .4), (.55, 1.25), (.62, 1.3), (.62, 1.4), (0, 1.4)], 4, STONE, True, math.pi / 4)
    P = Frame((J[0], J[1], 0), (1, 0, 0))
    figures.put(m, P, "maid_armour", 0, 1.4, 0, 2.2, BRONZE, version="light")
    m.block(P, .42, .47, 1.6, 4.9, .1, .15, BRONZE)
    m.relief(P, Polygon([(.47, 4.6), (1.0, 3.6), (.9, 2.9), (.47, 3.3)]), .1, .14, BRONZE, back=True)


# --- Saint-Bernard de la Chapelle (u: from Rue Affre into the church) ----------------------------------------------------------------------------------------------------------------------------

def bernard(m, F, w, walls, ridge, st, finish):
    """Magne, 1858 to 1861, in the manner of the 15th century, with a porch of three sides under open gables."""
    door = gate(m, F, 0, 4.4, 4.2, 6.6, 3, 171, lintel=3.7, step=.35, leaf=WOOD)
    big = bay(m, F, 6.4, 4.4, 8.4, 0, 11.6, 5, 0, .7, "flames", hood=.7, bar=.14)
    wheel = shapely.union_all([disc(math.sin(a) * .5, 24.0 + math.cos(a) * .5, .40, 4) for a in np.arange(4) * math.pi / 2])
    m.relief(F, wheel, -.5, -.48, DARK, sides=False)
    m.relief(F, disc(0, 24.0, 1.45, 7).difference(disc(0, 24.0, 1.1, 7)), 0, .2)
    wall(m, F, 0, Polygon([(-w - .1, FOOT_), (w + .1, FOOT_), (w + .1, walls), (0, ridge + .3), (-w - .1, walls)]), [door, big, wheel], .8)
    m.ledge(F, -w, w, walls - .5, .4, 0, .35)
    tracery(m, F, -w + .6, w - .6, walls - .1, 1.0, .3, step=.85)
    for e in (-1, 1):
        coping(m, F, (e * (w + .2), walls - .1), (0, ridge + .3), 0, .8, .25, leaves=1.0)
        pier(m, F, e * (w - .1), .8, FOOT_, walls + .4, 1.3, stages=3, luck=175 + e)
        m.pinnacle(F.at([e * (w - .1), walls + .3], .2), 1.6, 8.0)
    m.buds(F.at([[0, ridge + 1.0], [0, ridge + 1.5]], -.3), (.25, .25, .4))
    fleche(m, -23.4, .8, 1.5, ridge + 1.6, ridge + 9.0, ridge + 27.0)
    # The porch.
    plan = [(-28.6, -5.2), (-30.8, -5.2), (-33.2, -2.4), (-33.2, 3.2), (-30.8, 6.0), (-28.6, 6.0)]
    top = 8.7
    for i, (a, b) in enumerate(zip(plan[:-1], plan[1:])):
        A, l = between(np.array(b), np.array(a))
        if l < 3:
            wall(m, A, 0, box(-l / 2, FOOT_, l / 2, top), [], .6)
        else:
            q = pointed(l * .62, 3.6, 6.8, 0, 0, 7)
            m.relief(A, box(-l / 2, FOOT_, l / 2, top).difference(q), -.6, 0, back=True)
            for k in (0, 1):
                m.relief(A, q.buffer(.16 + .3 * k).difference(q.buffer(.02 + .3 * k)).intersection(box(-9, 0, 9, 20)), 0, .12 + .1 * k)
            ogee(m, A, 0, l * .74, 3.7, 3.6, .05, thick=.12, out=.25)
            h = l * .52                                                                                               # an open gable over the balustrade
            open_ = Polygon([(-h + .55, top + .45), (h - .55, top + .45), (0, top + 4.7)])
            bars = shapely.union_all([LineString([(0, top), (0, top + 4.6)]), LineString([(-h * .5, top + .4), (0, top + 2.4)]), LineString([(h * .5, top + .4), (0, top + 2.4)]), disc(0, top + 2.3, .95, 6).boundary]).buffer(.09)
            gable_ = Polygon([(-h, top), (h, top), (0, top + 5.6)])
            m.relief(A, gable_.difference(open_).union(bars.intersection(open_)), -.35, -.05, back=True)
            for e in (-1, 1):
                m.buds_along(A.at([e * h, top + .2], -.2), A.at([0, top + 5.7], -.2), .75, .15)
            m.buds(A.at([[0, top + 6.0], [0, top + 6.5]], -.2), (.22, .22, .34))
        m.ledge(A, -l / 2, l / 2, top - .3, .3, 0, .3)
        tracery(m, A, -l / 2, l / 2, top, 1.05, .1, step=.9)
    for u, v in plan[1:-1]:
        d = np.array([u + 29.5, v - .4]) / math.hypot(u + 29.5, v - .4)
        P = Frame((u, v, 0), (*d, 0))
        pier(m, P, 0, .5, FOOT_, 8.4, .9, stages=2, luck=int(180 + v))
        m.pinnacle((u, v, 8.4), 1.15, 5.4)
    TW_floor(m, Polygon(plan), 8.4, 8.6)
    fleche(m, 30.4, .4, .95, 16.6, 20.8, 27.4, skirt=1.6)


# --- Notre-Dame des Champs (u: from Boulevard du Montparnasse into the church) --------------------------------------------------------------------------------------------------------------------------------

def bumps(m, F, a, b, step=.72, size=.26, finish=STONE, drop=.55):
    """Small arches on brackets under a slope or a cornice."""
    a, b = np.array(a, float), np.array(b, float)
    n = max(int(np.linalg.norm(b - a) / step), 1)
    for i in range(n):
        c = a + (b - a) * (i + .5) / n - [0, drop]
        m.relief(F, disc(*c, size, 4).difference(disc(c[0], c[1] - size * .4, size * .55, 3)), 0, .22, finish)


def small_gable(m, F, x, y, half, high, finish=STONE):
    """The head of a side door: two short pillars, a gable, a flower on top."""
    m.relief(F, Polygon([(x - half, y), (x + half, y), (x + half, y + high * .45), (x, y + high), (x - half, y + high * .45)]), 0, .2, finish)
    m.relief(F, round_top(half * 1.1, high * .5, x, y + .05, 5), .2, .26, finish)
    for e in (-1, 1):
        coping(m, F, (x + e * (half + .15), y + high * .42), (x, y + high), 0, .05, .42, finish, high=.22)
        m.block(F, x + e * half - .2, x + e * half + .2, y - .5, y + high * .5, 0, .36, finish)
    m.buds(F.at([[x, y + high + .4], [x - .2, y + high + .3], [x + .2, y + high + .3]], .2), (.16, .12, .24), finish)


def nd_champs(m, F, w, walls, ridge, st, finish):
    """Ginain, 1867 to 1876: a Romanesque church with details from Greece and a frame of iron by Eiffel."""
    F = F.moved(z=.4)
    door = box(-1.25, 0, 1.25, 5.4)
    m.relief(F, door, -.6, -.55, WOOD, sides=False)
    for x in (-.62, .62):
        for y in (.3, 1.9, 3.5):
            m.relief(F, box(x - .48, y, x + .48, y + 1.35), -.55, -.5, WOOD)
    for e in (-1, 1):                                                                                                    # the portal with Mary among angels
        pilaster(m, F, e * 2.0, 0, 5.9, .34, .42)
        m.block(F, e * 2.0 - .42, e * 2.0 + .42, 6.6, 8.9, 0, .42)
        m.buds(F.at([e * 2.0, 9.4], .35), (.3, .14, .4))
        coping(m, F, (e * 2.5, 8.7), (0, 10.7), 0, .1, .55)
    m.block(F, -2.6, 2.6, 5.9, 6.5, 0, .55)
    lun = round_top(3.1, 1.75, 0, 6.55, 9)
    m.relief(F, lun, -.4, -.38, sides=False)
    m.relief(F, lun.buffer(.42, join_style="mitre").difference(lun).intersection(box(-3, 6.55, 3, 12)), 0, .34)
    m.relief(F, Polygon([(-2.4, 6.6), (2.4, 6.6), (2.4, 8.8), (0, 10.7), (-2.4, 8.8)]).difference(lun.buffer(.42)), 0, .22)
    figures.put(m, F, "seated_robe", 0, 6.6, -.1, 1.65, STONE, version="light")
    for e in (-1, 1):
        figures.put(m, F, "putto", e * .75, 6.6, -.1, 1.05, STONE, turn=-e * 40, flip=e > 0, version="light")
        figures.put(m, F, "putto", e * 1.2, 6.55, -.1, .72, STONE, turn=-e * 60, flip=e < 0, version="light")
    arch, rose_ = disc(0, 15.3, 4.3, 14), disc(0, 15.3, 2.35, 12)
    m.relief(F, arch.buffer(.45).difference(arch).intersection(box(-9, 13.6, 9, 30)), 0, .22)
    for e in (-1, 1):
        m.block(F, *sorted((e * 4.3, e * 4.9)), 11.2, 13.4, 0, .16)
        m.block(F, *sorted((e * 4.2, e * 5.0)), 13.35, 13.7, 0, .28)
        for x, y in ((3.2, 12.4),):
            m.block(F, e * x - .32, e * x + .32, y - .08, y + .08, 0, .12)
            m.block(F, e * x - .08, e * x + .08, y - .32, y + .32, 0, .12)
    m.relief(F, rose_, -.6, -.58, GLASS, sides=False)                                                                     # its cross and eight petals, in a ring of small holes
    petals = shapely.union_all([shapely.affinity.rotate(shapely.affinity.scale(Point(0, 16.45).buffer(1, quad_segs=5), .40, .72), k * 45 + 22.5, origin=(0, 15.3)) for k in range(8)])
    small = shapely.union_all([disc(2.08 * math.cos(a), 15.3 + 2.08 * math.sin(a), .16, 3) for a in np.arange(24) * math.pi / 12])
    m.relief(F, rose_.difference(petals).difference(small), -.58, -.3)
    for a in range(4):
        m.relief(F, shapely.affinity.rotate(box(-.16, 15.3, .16, 17.2), a * 90, origin=(0, 15.3)), -.3, -.12)
    m.relief(F, disc(0, 15.3, 2.75, 12).difference(rose_), 0, .18)
    wall(m, F, 0, Polygon([(-w - .1, FOOT_ - 1), (w + .1, FOOT_ - 1), (w + .1, walls), (0, ridge + .2), (-w - .1, walls)]), [door, lun, rose_], .9)
    beamed(m, F, -w - .1, w + .1, 10.3, 11.1, 0, .5)
    for e in (-1, 1):
        for x in (w - .4,):
            m.block(F, e * x - .5, e * x + .5, 0, 10.2, 0, .3)
            m.block(F, e * x - .45, e * x + .45, 11.2, walls - .9, 0, .26)
            m.block(F, e * x - .6, e * x + .6, walls - 1.4, walls - .7, 0, .42)
        coping(m, F, (e * (w + .6), walls), (0, ridge + .2), 0, 1.0, .5, high=.5)
        bumps(m, F, (e * (w - 1.0), walls + .2), (0, ridge - .4))
        m.block(F, *sorted((e * (w - .5), e * (w + .7))), walls - .1, walls + .3, -.6, .6)
        m.buds(F.at([[e * (w + .1), walls + 1.0], [e * (w + .1), walls + 1.5]], -.2), (.5, .3, .5))
        x0, x1 = sorted((e * w, e * 12.2))                                                                                   # the aisles
        x = e * 9.3
        q = box(x - 1.05, 0, x + 1.05, 4.2)
        m.relief(F, q, -.5, -.45, WOOD, sides=False)
        for k in (-.52, .52):
            for y in (.3, 1.6, 2.9):
                m.relief(F, box(x + k - .4, y, x + k + .4, y + 1.1), -.45, -.4, WOOD)
        m.relief(F, q.buffer(.3, join_style="mitre").difference(q).intersection(box(-20, 0, 20, 9)), 0, .18)
        m.block(F, x - 1.6, x + 1.6, 4.7, 5.0, 0, .4)
        small_gable(m, F, x, 5.0, 1.1, 1.9)
        a = round_top(4.0, 3.0, x, 5.2, 9)
        m.relief(F, a.buffer(.35, join_style="mitre").difference(a).intersection(box(-20, 6.4, 20, 12)), 0, .16)
        wall(m, F, 0, Polygon([(x0, FOOT_ - 1), (x1, FOOT_ - 1), (x1, 13.4 if e < 0 else 10.4), (x0, 10.4 if e < 0 else 13.4)]), [q], .7)
        coping(m, F, (e * w, 13.3), (e * 11.2, 10.9), 0, .9, .4, high=.4)
        bumps(m, F, (e * (w + .3), 13.0), (e * 11.0, 10.8))
        m.block(F, *sorted((e * 11.0, e * 12.5)), 0, 10.0, -.4, .3)
        m.block(F, *sorted((e * 10.9, e * 12.7)), 10.0, 10.9, -.8, .5)
        CP.hood(m, F, e * 11.8, 10.9, .9, .8, .3, crest=False)
        o = F.at([e * 12.8, 0], -3.6)                                                                                         # a round chapel with a dome of slate
        m.lathe((o[0], o[1], 0), [(2.7, FOOT_ - 1), (2.7, .8), (2.55, .9), (2.55, 6.6), (2.95, 6.9), (2.95, 7.3)], 20)
        m.lathe((o[0], o[1], 0), [(2.9, 7.3), (2.75, 8.4), (2.2, 9.4), (1.3, 10.1), (0, 10.4)], 20, SLATE)
        for a in (0, 1, 2):
            t = math.radians(90 * e * -1 + (a - 1) * 55)
            d = np.array([math.cos(t), math.sin(t), 0])
            R = Frame(np.array([o[0], o[1], 0]) + d * 2.55, d)
            m.relief(R, round_top(.9, 2.4, 0, 2.6, 5), .0, .03, GLASS, sides=False)
            m.relief(R, round_top(1.3, 2.8, 0, 2.4, 5).difference(round_top(.9, 2.4, 0, 2.6, 5)), -.1, .12)
    CP.cross_on(m, -40.8, .2, ridge + .6, 2.0)
    steps(m, F, -3.4, 3.4, 1.4, .0, -.6, .0, 4)


def champs_tower(m, u, v, r):
    r = 3.9
    for d in ((1, 0), (0, 1), (-1, 0), (0, -1)):
        F = Frame((u + d[0] * r, v + d[1] * r, 0), (*d, 0))
        twin = [round_top(1.35, 6.4, x, 25.4, 6) for x in (-1.0, 1.0)]
        for q, x in zip(twin, (-1.0, 1.0)):
            m.relief(F, q, -.8, -.78, DARK, sides=False)
            for y in np.arange(25.8, 31.0, .65):
                m.strip(F, x - .68, x + .68, [(-.76, y + .36), (-.3, y)], LEAD)
        four = [round_top(.62, 1.7, x, 33.6, 4) for x in (-1.5, -.5, .5, 1.5)]
        for q in four:
            m.relief(F, q, -.4, -.38, DARK, sides=False)
        low = [lattice(m, F, 1.0, 4.6, x, 13.4) for x in (-.95, .95)]
        for x in (-1.85, 0, 1.85):
            column(m, F.at([x, 25.4], .02), .2, 5.4)
        station_clock(m, 0, 20.6, .12, .85, F)
        m.relief(F, disc(0, 20.6, 1.3, 8).difference(disc(0, 20.6, 1.08, 8)), 0, .2)
        wall(m, F, 0, box(-r, FOOT_ - 1, r, 36.6), [*twin, *four, *low], .7)
        for e in (-1, 1):
            m.block(F, e * (r - .5) - .5, e * (r - .5) + .5, FOOT_ - 1, 35.4, 0, .28)
        for y, out in ((11.8, .4), (23.6, .4), (32.6, .4)):
            m.ledge(F, -r, r, y, .45, 0, out)
        bumps(m, F, (-r + .9, 36.2), (r - .9, 36.2), .8)
        m.block(F, -r - .5, r + .5, 36.6, 37.3, -.4, .55)
        D = F.moved(z=-.9)
        q = round_top(.6, 1.1, 0, 38.6, 4)
        m.relief(D, box(-.6, 37.3, .6, 40.0).union(Polygon([(-.8, 39.9), (.8, 39.9), (0, 40.8)])), -1.6, 0, back=True)
        m.relief(D, q, 0, .02, DARK, sides=False)
    m.lathe((u, v, 0), [((r + .4) * 1.414, 37.3), ((r - .1) * 1.414, 37.8), ((r * .62) * 1.414, 42.0), ((r * .28) * 1.414, 46.0), (.1, 48.0)], 4, STONE, True, math.pi / 4)
    CP.cross_on(m, u, v, 47.9, 2.2)


# --- Saint-Pierre de Montmartre (u: out of the front, towards Rue du Mont-Cenis) ---------------------------------------------------------------------------------------------------------------------------------------

def relief_door(m, F, x, w, high, rows, luck, z=-.5, finish=BROWN):
    """Leaves of bronze with small figures in their fields (Gismondi, 1980)."""
    m.block(F, x - w / 2, x + w / 2, 0, high, z - .1, z, finish)
    for i in range(2):
        for k in range(rows):
            cx, y0, y1 = x + (i - .5) * w / 2, high * (k + .06) / rows, high * (k + .94) / rows
            m.relief(F, box(cx - w * .23, y0, cx + w * .23, y1).difference(box(cx - w * .20, y0 + .06, cx + w * .20, y1 - .06)), z, z + .05, finish)
            figures.put(m, F, figures.one("church", luck + i * 5 + k * 3), cx - w * .07, y0 + .08, z + .03, (y1 - y0) * .78, finish, turn=(i - .5) * 40, version="light")
            figures.put(m, F, figures.one("church", luck + 40 + i * 5 + k), cx + w * .09, y0 + .08, z + .02, (y1 - y0) * .66, finish, turn=-30, version="light")


def pierre_montmartre(m, F, w, walls, ridge, st, finish):
    """The front of 1775 before a church of 1147; its doors of bronze are new in 1984."""
    x0, x1 = -9.9, 10.0
    door = box(-1.05, 0, 1.05, 5.3)
    relief_door(m, F, 0, 2.1, 5.3, 4, 191)
    m.relief(F, door.buffer(.32, join_style="mitre").difference(door).intersection(box(-9, 0, 9, 20)), 0, .12)
    for e in (-1, 1):
        m.block(F, e * 1.62 - .16, e * 1.62 + .16, 4.6, 5.9, 0, .42)
        m.relief(F, box(e * 1.5 - .24, 6.6, e * 1.5 + .24, 7.0), .1, .16)
    m.block(F, -2.1, 2.1, 5.9, 6.25, 0, .55)
    m.block(F, -1.9, 1.9, 6.25, 7.2, 0, .1)
    m.relief(F, box(-1.0, 6.6, 1.0, 7.0), .1, .16)
    window = box(-1.0, 9.6, 1.0, 13.0)
    m.relief(F, window, -.5, -.48, GLASS, sides=False)
    for y in np.arange(9.9, 13.0, .34):
        m.block(F, -1.0, 1.0, y, y + .025, -.48, -.45, IRON)
    for x in (-.5, 0, .5):
        m.block(F, x - .015, x + .015, 9.6, 13.0, -.48, -.45, IRON)
    m.relief(F, window.buffer(.3, join_style="mitre").difference(window), 0, .14)
    m.relief(F, box(-1.75, 9.0, 1.75, 13.8).difference(window.buffer(.3, join_style="mitre")), 0, .06)
    eye = disc(0, 16.0, .5, 6)
    m.relief(F, eye, -.3, -.28, GLASS, sides=False)
    m.relief(F, disc(0, 16.0, .72, 7).difference(eye), 0, .12)
    holes = [door, window, eye]
    for e in (-1, 1):
        x = e * 7.7
        q, small = box(x - .85, 0, x + .85, 4.2), box(x - .75, 5.3, x + .75, 6.5)
        relief_door(m, F, x, 1.7, 4.2, 3, 197 + e)
        m.relief(F, small, -.4, -.38, GLASS, sides=False)
        for a in np.arange(-.5, .6, .25):
            m.block(F, x + a - .012, x + a + .012, 5.3, 6.5, -.38, -.35, IRON)
        for h in (q, small):
            m.relief(F, h.buffer(.24, join_style="mitre").difference(h).intersection(box(-20, 0, 20, 20)), 0, .1)
        holes += [q, small]
        for a, half, out, top in ((5.3, .55, .75, 13.0), (9.6, .55, .7, 8.4)):                                                          # pillars that lean on the wall
            m.block(F, e * a - half - .15, e * a + half + .15, FOOT_ - 1, 1.5, -.1, out + .25)
            m.block(F, e * a - half, e * a + half, 1.5, top - .5, -.1, out * .72)
            m.strip(F, e * a - half, e * a + half, [(out, 1.5), (out * .72, top * .55)])
            m.block(F, e * a - half - .12, e * a + half + .12, top - .5, top, -.1, out * .72 + .14)
        coping(m, F, (e * 5.6, 12.0), (e * 10.1, 9.2), 0, .8, .3, high=.3)
    for a, b in ((x0, -5.8), (-4.7, 4.7), (5.8, x1)):
        m.ledge(F, a, b, 8.4, .5, 0, .35)
    shape = Polygon([(x0, FOOT_ - 1), (x1, FOOT_ - 1), (x1, 9.2), (5.9, 11.9), (5.9, walls + .75), (0, ridge + .3), (-5.9, walls + .75), (-5.9, 11.9), (x0, 9.2)])
    wall(m, F, 0, shape, holes, .8)
    m.ledge(F, -6.0, 6.0, walls + .4, .5, 0, .45)
    for e in (-1, 1):
        coping(m, F, (e * 6.3, walls + .55), (0, ridge + .25), 0, .8, .5, high=.45)
    m.block(F, -.03, .03, ridge + .3, ridge + 1.9, -.4, -.34, IRON)
    m.block(F, -.4, .4, ridge + 1.3, ridge + 1.36, -.4, -.34, IRON)


# --- Saint-Martin des Champs (u: from the court of the museum into the church) ----------------------------------------------------------------------------------------------------------------------------------------------

def martin_champs(m, F, w, walls, ridge, st, finish):
    """The front that Vaudoyer rebuilt in 1854 before the nave of 1230."""
    door = gate(m, F, 0, 6.4, 4.0, 7.2, 4, 201, saints=(1.6, 1.9), lintel=3.7, pier=True, step=.4)
    big = [bay(m, F, 3.3, 5.6, 8.2, x, 8.4, 2, 0, .6, "ringed", trim=.3) for x in (-3.6, 3.6)]
    wheel = disc(0, walls + 3.6, 1.9, 9)
    m.relief(F, wheel, -.6, -.58, GLASS, sides=False)
    m.relief(F, wheel.difference(rose(0, walls + 3.6, 1.8, 8)), -.58, -.35)
    m.relief(F, disc(0, walls + 3.6, 2.4, 9).difference(wheel), 0, .2)
    wall(m, F, 0, Polygon([(-w - .1, FOOT_), (w + .1, FOOT_), (w + .1, walls), (0, ridge + .3), (-w - .1, walls)]), [door, *big, wheel], .8)
    m.ledge(F, -w, w, 7.7, .4, 0, .3)
    m.ledge(F, -w, w, walls - .9, .4, 0, .35)
    for x in (-5.4, 5.4):
        q = pointed(2.0, 2.6, 4.2, x, 1.6, 6)
        m.relief(F, q.buffer(.3).difference(q).intersection(box(-20, 1.6, 20, 20)), 0, .2)
        niche(m, F, x, 1.8, 0, 2.6, int(210 + x))
    tracery(m, F, -w + .6, w - .6, walls - .5, 1.0, .35, step=.8)
    m.relief(F, box(-.22, walls + 6.6, .22, walls + 8.2), .0, .02, DARK, sides=False)
    for e in (-1, 1):
        coping(m, F, (e * (w + .3), walls - .1), (0, ridge + .3), 0, .8, .3)
        c = F.at([e * (w + 1.8), 0], -.6)                                                                                                    # the turrets
        o = np.array([c[0], c[1], 0])
        m.lathe(o, [(2.0, FOOT_), (2.0, 13.6), (1.75, 14.1), (1.75, 17.6), (1.9, 17.8), (1.9, 18.1), (1.55, 18.2), (1.55, 21.4), (1.95, 21.8), (1.95, 22.2), (0, 22.3)], 8, STONE, True, math.pi / 8)
        for k in range(8):
            d = np.array([math.cos(k * math.pi / 4), math.sin(k * math.pi / 4), 0])
            T = Frame(o + d * 1.44, d)
            for x in (-.27, .27):
                m.relief(T, pointed(.34, 1.9, 2.4, x, 18.6, 4), .0, .02, DARK, sides=False)
            m.lathe(T.at([0, 18.4], .06), [(.09, 0), (.07, .2), (.07, 2.1), (.12, 2.4)], 5)
        m.lathe(o, [(2.1, 22.2), (1.55, 23.0), (.12, 28.6)], 8, SLATE, True, math.pi / 8)
        CP.cross_on(m, c[0], c[1], 28.4, 1.5)
    for u in (-26.0, 19.4):
        m.lathe((u, -.3, 0), [(.5, ridge + .2), (.3, ridge + .8), (.3, ridge + 1.4), (0, ridge + 1.5)], 6)
        m.block(Frame((u, -.3, 0), (-1, 0, 0)), -.1, .1, ridge + 1.4, ridge + 3.2, -.1, .1)
        m.block(Frame((u, -.3, 0), (-1, 0, 0)), -.55, .55, ridge + 2.3, ridge + 2.5, -.1, .1)
    G = Frame((19.45, -.3, 0), (1, 0, 0))                                                                                                      # the wheel over the choir
    wheel = disc(1.6, 26.6, 1.15, 8)
    m.relief(G, wheel, .0, .03, GLASS, sides=False)
    m.relief(G, disc(1.6, 26.6, 1.5, 8).difference(rose(1.6, 26.6, 1.1, 8)), -.05, .12)
    for (u0, v0), (u1, v1), z in (((25.0, -.5), (31.0, -.5), 24.6), ((38.0, -2.4), (42.4, -2.4), 13.2)):                                          # iron flowers along the ridges
        for u in np.arange(u0, u1 if z < 20 else u0 + .1, .4):
            m.buds((u, v0, z + .25), (.09, .05, .22), IRON)
        m.lathe((u1 if z < 20 else 24.4, v0, z - .1), [(.25, 0), (.12, .6), (.2, .8), (.03, 1.7)], 6, LEAD)


def martin_tower(m, u, v, r):
    """The stump of the bell tower of the 12th century beside the choir."""
    for d in ((1, 0), (0, 1), (-1, 0), (0, -1)):
        F = Frame((u + d[0] * r, v + d[1] * r, 0), (*d, 0))
        holes = [round_top(.62, 3.6, x, 9.6, 5) for x in (-1.25, 1.25)] + [round_top(.7, 1.7, x, 3.6, 5) for x in (-.6, .6)]
        for q in holes:
            m.relief(F, q, -.5, -.48, DARK, sides=False)
        for x in (-1.25, 1.25):
            q = round_top(1.5, 4.6, x, 9.2, 6)
            m.relief(F, q.buffer(.22, join_style="mitre").difference(q).intersection(box(-9, 12.4, 9, 20)), 0, .2)
            for e in (-1, 1):
                column(m, F.at([x + e * .62, 9.2], .1), .13, 3.6)
        wall(m, F, 0, box(-r, FOOT_, r, 14.2), holes, .7)
        for e in (-1, 1):
            m.block(F, e * (r - .5) - .5, e * (r - .5) + .5, FOOT_, 13.6, 0, .35)
        for y in (6.4, 8.6):
            m.ledge(F, -r, r, y, .3, 0, .2)
        for x in np.arange(-r + .3, r, .62):
            m.block(F, x - .12, x + .12, 13.7, 14.1, 0, .3)
        m.ledge(F, -r - .1, r + .1, 14.0, .35, 0, .4)
    m.lathe((u, v, 0), [((r + .4) * 1.414, 14.35), (.1, 18.2)], 4, TILE, True, math.pi / 4)
    m.lathe((u, v, 18.0), [(.2, 0), (.1, .4), (.18, .6), (0, 1.0)], 6, STONE)


# --- Saint-Michel des Batignolles (u: from Avenue de Saint-Ouen's side into the church; the tower stands at Place Saint-Jean) ------------------------------------------------------------------------------------------------------

def teeth(m, F, x0, x1, y, finish=BRICK, step=.95, high=1.1):
    """A row of brackets of brick with pointed gaps between them."""
    n = max(int((x1 - x0) / step), 1)
    s = (x1 - x0) / n
    gaps = shapely.union_all([Polygon([(x0 + (i + .5) * s - s * .30, y), (x0 + (i + .5) * s + s * .30, y), (x0 + (i + .5) * s + s * .30, y + high * .35), (x0 + (i + .5) * s, y + high * .62), (x0 + (i + .5) * s - s * .30, y + high * .35)]) for i in range(n)])
    m.relief(F, box(x0, y, x1, y + high).difference(gaps), 0, .34, finish)


def michel(m, F, w, walls, ridge, st, finish):
    """Bernard Haubold, 1913 to 1925: brick inside and out."""
    door = round_top(3.4, 5.8, 0, 1.2, 9)
    m.relief(F, door, -1.6, -1.56, WOOD, sides=False)
    m.relief(F, door.intersection(box(-3, 4.4, 3, 9)), -1.56, -1.5, GLASS, sides=False)
    m.relief(F, round_top(4.6, 6.4, 0, 1.2, 9).difference(door), 0, .16, CLAY)
    for e in (-1, 1):
        coping(m, F, (e * 4.2, 6.2), (0, 10.2), 0, .02, .12, CLAY, high=.22)
    bays = [round_top(1.2, h, x, 11.2, 6) for x, h in ((-1.9, 4.6), (0, 4.9), (1.9, 4.6))]
    for q in bays:
        x0, y0, x1, y1 = q.bounds
        m.relief(F, q, -.6, -.58, GLASS, sides=False)
        for y in np.arange(y0 + .5, y1 - .3, .55):
            m.block(F, x0, x1, y, y + .04, -.58, -.54, IRON)
        m.block(F, x0 - .1, x1 + .1, y0 - .3, y0, -.3, .16, TRAVERTINE)
    m.relief(F, shapely.union_all([q.buffer(.3, join_style="mitre") for q in bays]).difference(shapely.union_all(bays)).intersection(box(-5, 14.6, 5, 20)), 0, .12, CLAY)
    luck = np.random.default_rng(8)
    for _ in range(46):                                                                                                                                # bricks that stand out here and there
        x, y = luck.uniform(-w + .3, w - .3), luck.uniform(3, walls - 1.6)
        if not any(q.buffer(.5).contains(Point(x, y)) for q in (*bays, round_top(4.8, 6.6, 0, 1.2, 9))):
            m.block(F, x - .11, x + .11, y, y + .12, 0, .12, CLAY)
    wall(m, F, 0, Polygon([(-w, FOOT_ - 1.5), (w, FOOT_ - 1.5), (w, walls), (0, ridge + .3), (-w, walls)]), [door, *bays], .8, finish)
    teeth(m, F, -w, w, walls - 1.25, high=.85)
    m.block(F, -w - .1, w + .1, walls - .4, walls, -.2, .4, finish)
    for e in (-1, 1):
        coping(m, F, (e * (w + .3), walls), (0, ridge + .3), 0, .8, .3, TRAVERTINE, high=.25)
        x0, x1 = sorted((e * w, e * 9.6))
        q = round_top(1.1, 3.2, e * 7.9, 5.4, 6)
        m.relief(F, q, -.6, -.58, GLASS, sides=False)
        m.relief(F, q.buffer(.3, join_style="mitre").difference(q).intersection(box(-20, 7.4, 20, 20)), 0, .12, CLAY)
        m.block(F, e * 7.9 - .75, e * 7.9 + .75, 5.1, 5.4, -.3, .2, TRAVERTINE)
        wall(m, F, 0, box(x0, FOOT_ - 1.5, x1, 13.0), [q], .6, finish)
        teeth(m, F, x0, x1, 11.0)
        m.block(F, x0, x1, 12.5, 13.1, -.2, .4, finish)
    m.block(F, -9.6, 9.6, FOOT_ - 1.5, 1.1, -.2, .14, TRAVERTINE)
    steps(m, F, -2.6, 2.6, 2.2, .1, 0, 1.2, 7)
    CP.cross_on(m, -25.0, 2.6, ridge + .4, 1.4)
    P = F.moved(x=-8.4, z=2.0)
    m.block(P, -.7, .7, FOOT_, 1.6, -.6, .6, TRAVERTINE)
    figures.put(m, P, "archangel", 0, 1.6, 0, 2.4, BRONZE, version="light")


def mosaic(m, F, line, z=.02, wide=.55, luck=0):
    """A band of coloured glass along a line."""
    colours = (MIMOSA, SCARLET, IVORY, AZURE, OCHRE, MIMOSA, IVORY)
    line = LineString(line)
    n = max(int(line.length / .34), 1)
    at = shapely.get_coordinates(line.interpolate(np.linspace(0, line.length, n + 1)))
    pick = np.random.default_rng(luck)
    for a, b in zip(at[:-1], at[1:]):
        d = (b - a) / max(np.linalg.norm(b - a), .01)
        k = np.array([-d[1], d[0]])
        c = np.sort(pick.uniform(-.5, .5, 2)) * wide
        ys = [-.5 * wide, *c, .5 * wide]
        for y0, y1 in zip(ys[:-1], ys[1:]):
            if y1 - y0 > .04:
                q = Polygon([a + k * y0, b + k * (y0 + .06), b + k * (y1 + .03), a + k * (y1 - .03)]).buffer(0)
                m.relief(F, q, z, z + .03, colours[pick.integers(len(colours))], sides=False)


def michel_tower(m, u, v, r):
    B = BRICK
    for d in ((0, -1), (1, 0), (0, 1), (-1, 0)):
        F = Frame((u + d[0] * r, v + d[1] * r, 0), (*d, 0))
        front = d == (0, -1)
        holes = []
        for x in (-1.25, 0, 1.25):                                                                                                                         # tall slits from the first storey to the top
            q = box(x - .22, 9.2, x + .22, 28.6)
            holes.append(q)
            m.relief(F, q, -.5, -.48, B if x else GLASS, sides=False)
            for y in (13.0, 17.6, 22.2, 26.8):
                m.block(F, x - .22, x + .22, y, y + .9, -.5, -.2, TRAVERTINE)
            m.block(F, x - .4, x + .4, 8.8, 9.2, -.3, .16, TRAVERTINE)
        if front:
            door = round_top(2.7, 4.3, 0, .9, 9)
            holes.append(door)
            m.relief(F, door, -1.2, -1.16, DARK, sides=False)
            m.relief(F, box(-1.35, .9, 1.35, 3.6), -1.16, -1.1, WOOD, sides=False)
            for a in np.radians(np.arange(10, 180, 14)):
                m.relief(F, LineString([(.25 * math.cos(a), 3.7 + .25 * math.sin(a)), (1.3 * math.cos(a), 3.8 + 1.3 * math.sin(a))]).buffer(.02), -.9, -.86, IRON)
            m.relief(F, round_top(3.9, 4.95, 0, .9, 9).difference(door), 0, .1, CLAY)
            t = np.linspace(0, 1, 7)
            for e in (-1, 1):
                mosaic(m, F, np.column_stack([e * 2.5 * (1 - t) ** .6, 3.0 + 4.9 * t ** .8]), .1, .75, 5 + e)
                mosaic(m, F, [(e * 2.6, 3.0), (e * 3.9, 3.0)], .1, .32, 9 + e)
                mosaic(m, F, [(e * 1.6, 7.6), (e * 3.6, 7.6)], .1, .6, 12 + e)
                m.relief(F, LineString([(e * 3.5, 5.2), (0, 9.0)]).buffer(.08), .1, .16, VERDIGRIS)
            steps(m, F, -2.0, 2.0, 1.4, .1, 0, .9, 5)
        wall(m, F, 0, box(-r, FOOT_ - 1.5, r, 31.4), holes, .7, B)
        for e in (-1, 1):                                                                                                                                  # the foot is broader, with stones on its shoulders
            m.block(F, e * (r + .05) - .45, e * (r + .05) + .45, FOOT_ - 1.5, 7.4, -.2, .7, B)
            m.strip(F, e * (r + .05) - .45, e * (r + .05) + .45, [(.7, 7.4), (0, 8.3)], TRAVERTINE)
        m.block(F, -r - .5, r + .5, FOOT_ - 1.5, .9, -.2, .76, TRAVERTINE)
        teeth(m, F, -r, r, 29.8, B, .9, 1.4)
        T = F.moved(z=.34)
        gable_side = d[0] == 0
        rr = r + .34
        hs = [round_top(1.05, h, x, 31.9, 5) for x, h in ((-1.9, 2.5), (0, 4.0 if gable_side else 2.5), (1.9, 2.5))]
        for q in hs:
            m.relief(T, q, -.9, -.88, DARK, sides=False)
            m.block(T, q.bounds[0] - .1, q.bounds[2] + .1, 31.6, 31.9, -.2, .14, TRAVERTINE)
        shape = Polygon([(-rr, 31.2), (rr, 31.2), (rr, 35.0), (0, 39.2), (-rr, 35.0)]) if gable_side else box(-rr, 31.2, rr, 35.0)
        wall(m, T, 0, shape, hs, .7, B)
        if gable_side:
            for e in (-1, 1):
                coping(m, T, (e * (rr + .25), 34.9), (0, 39.2), 0, .7, .22, TRAVERTINE, high=.28)
                for k in np.arange(.06, .95, .11):                                                                                                         # white zigzag below the slope
                    c = np.array([e * rr, 35.0]) * (1 - k) + np.array([0, 39.2]) * k
                    m.relief(T, Polygon([(c[0] - .2, c[1] - .1), (c[0] + .2, c[1] - .1), (c[0], c[1] - .55)]), 0, .08, TRAVERTINE)
        else:
            m.ledge(T, -rr, rr, 34.7, .35, 0, .3, TRAVERTINE)
        if d == (-1, 0) or front:
            station_clock(m, 0, 29.0, .36, .72, F)
    tent(m, (u, v), (u, v - r - .3), r + .6, 35.0, 39.25, SLATE)
    tent(m, (u, v), (u, v + r + .3), r + .6, 35.0, 39.25, SLATE)
    A = Frame((u, v - r - .1, 0), (0, -1, 0))
    m.lathe(A.at([0, 39.2], 0), [(.35, 0), (.35, .4), (.2, .5), (.2, .8), (0, .8)], 6, TRAVERTINE)
    figures.put(m, A, "archangel", 0, 39.9, 0, 3.0, GOLD, version="light")


# --- Saint-Antoine de Padoue (u: from Boulevard Lefebvre into the church) ----------------------------------------------------------------------------------------------------------------------------------------------------------

def claustra(m, F, x, y, wide, high, z=0.0, finish=CONCRETE, cell=None):
    """A window of cast concrete: crosses, squares and lozenges by turns. Returns its hole."""
    q = box(x - wide / 2, y, x + wide / 2, y + high)
    n = max(int(round(wide / (cell or .62))), 1)
    c = wide / n
    k = max(int(round(high / c)), 1)
    h = high / k
    holes = []
    for i in range(n):
        for j in range(k):
            a, b, s = x - wide / 2 + (i + .5) * c, y + (j + .5) * h, min(c, h) / 2
            if (i + j) % 2:
                holes.append(Polygon([(a, b - s * .8), (a + s * .8, b), (a, b + s * .8), (a - s * .8, b)]))
            else:
                holes += [box(a - s * .78, b - s * .78, a - s * .12, b - s * .12), box(a + s * .12, b - s * .78, a + s * .78, b - s * .12), box(a - s * .78, b + s * .12, a - s * .12, b + s * .78), box(a + s * .12, b + s * .12, a + s * .78, b + s * .78)]
    m.relief(F, q, z - .4, z - .38, GLASS, sides=False)
    m.relief(F, q.difference(shapely.union_all(holes)), z - .38, z - .14, finish)
    m.relief(F, q.buffer(.16, join_style="mitre").difference(q), z - .05, z + .08, finish)
    return q


def antoine_ends(m, F, w, low, high, st, finish):
    wall(m, F, 0, box(-w, CP.FOOT if low is None else low, w, high), [], .5, finish)


def antoine(m, F, w, walls, ridge, st, finish):
    """Azéma, 1933 to 1935, for the new houses on the old fortifications: brick and cast concrete."""
    holes = [claustra(m, F, x, y, 1.6, 3.0) for x in (-6.4, 6.4) for y in (8.8,)]
    wall(m, F, 0, Polygon([(-w, FOOT_ - 1), (w, FOOT_ - 1), (w, walls), (0, ridge + .3), (-w, walls)]), holes, .6, finish)
    for e in (-1, 1):
        coping(m, F, (e * (w + .3), walls), (0, ridge + .3), 0, .7, .3, CONCRETE, high=.5)
    for s, v in ((-1, -14.4), (1, 14.6)):                                                                                                                                 # the windows along both sides
        S = Frame((0, v, 0), (0, s, 0))
        for u in (-18.0, -11.6, -5.2, 1.2, 7.6):
            claustra(m, S, beside(S, u, v), 1.4, 2.6, 4.4, .42)


def antoine_tower(m, u, v, r):
    """The tower in the axis: four piers of brick, between them panels of concrete, and a spire of brick with white ribs."""
    B, C, W = BRICK, CONCRETE, TRAVERTINE
    for d in ((-1, 0), (0, 1), (1, 0), (0, -1)):
        F = Frame((u + d[0] * r, v + d[1] * r, 0), (*d, 0))
        front = d == (-1, 0)
        G = F.moved(z=-.75)                                                                                                                                                   # the recess with its grid of concrete
        claustra(m, G, 0, 11.0 if front else 10.0, 1.9, 13.4 if front else 14.4, 0, C, .63)
        m.relief(G, box(-.95, 24.4, .95, 30.6), -.4, -.38, DARK, sides=False)
        m.block(G, -.95, .95, 24.4, 26.2, -.3, .1, C)
        for x in np.arange(-.8, .9, .32):
            m.block(G, x - .05, x + .05, 24.4, 26.2, .1, .18, C)
        for y in np.arange(26.5, 30.6, .72):
            m.strip(G, -.95, .95, [(-.36, y + .5), (.12, y)], C)
            m.block(G, -.95, .95, y - .08, y, -.02, .14, C)
        m.block(G, -1.1, 1.1, 30.6, 31.0, -.3, .7, C)
        for e in (-1, 1):
            m.block(F, *sorted((e * 1.1, e * 1.75)), FOOT_ - 2, 31.4, -1.6, 0, B)
            m.block(F, *sorted((e * 1.75, e * r)), FOOT_ - 2, 25.6, -1.6, -.25, B)
            m.block(F, *sorted((e * 1.75, e * (r - .5))), 25.6, 31.2, -1.6, -.75, B)
        if front:
            arch = pointed(3.6, 2.4, 6.9, 0, 1.8, 10)
            P = F.moved(z=.9)
            face = box(-r, FOOT_ - 2, r, 9.8)
            m.relief(P, face.difference(arch), -.9, 0, B, back=True)
            for k in range(3):
                q = pointed(3.6 - .5 * k, 2.4, 6.9 - .55 * k, 0, 1.8, 10)
                m.relief(P, q.difference(pointed(3.1 - .5 * k, 2.4, 6.35 - .55 * k, 0, 1.8, 10)), -.9 - .5 * (k + 1), -.5 * (k + 1), B)
            inner = pointed(2.1, 2.4, 5.25, 0, 1.8, 8)
            m.relief(P, inner, -2.2, -2.1, WOOD, sides=False)
            for y in np.arange(2.2, 6.6, .42):
                m.block(P, -1.0, 1.0, y, y + .05, -2.1, -2.06, DARK)
            m.block(P, -r - .1, r + .1, FOOT_ - 2, 1.8, -.8, .12, W)
            m.block(P, -r - .1, r + .1, 9.8, 10.4, -.9, .25, C)
            m.block(P, -.14, .14, 7.4, 16.0, -.8, .34, W)                                                                                                                     # the cross of concrete over the arch
            for e in (-1, 1):
                m.block(P, e * 1.75 - .42, e * 1.75 + .42, 8.2, 9.0, 0, .08, W)
                figures.put(m, P, "putto", e * 1.75, 8.25, .08, .7, W, version="light")
                m.block(P, e * 2.4 - .5, e * 2.4 + .5, FOOT_ - 2, 1.5, 0, 2.4, W)
                E = Frame(P.at([e * r, 0], -.45) * [1, 1, 0], P.r * e)
                m.relief(E, box(-.45, FOOT_ - 2, .45, 9.8), -.2, 0, B)
            steps(m, P, -1.9, 1.9, 3.0, .1, -.4, 1.8, 11)
        else:
            m.block(F, -1.1, 1.1, FOOT_ - 2, 10.0, -1.6, -.4, B)
        # The spire: four sides of brick with white bands and ribs.
        high, base = 46.6 - 31.2, r - .55
        slope = math.hypot(high, base)
        S = Leaning(np.array([u, v, 31.2]) + np.array([*d, 0]) * base, np.cross(UP, np.array([*d, 0.0])), (UP * high - np.array([*d, 0]) * base) / slope)
        half = lambda q: base * (1 - q)
        m.relief(S, Polygon([(-half(0), 0), (half(0), 0), (0, slope)]), -.3, 0, B)
        for k in np.arange(.05, .92, .075):
            m.relief(S, Polygon([(-half(k), slope * k), (half(k), slope * k), (half(k + .012), slope * (k + .012)), (-half(k + .012), slope * (k + .012))]), 0, .14, W)
        for e in (-1, 1):
            m.relief(S, Polygon([(e * half(0), 0), (e * (half(0) + .22), 0), (0, slope + .3), (0, slope - .2)]).buffer(0), -.1, .16, W)
    for a in (-1, 1):
        for b in (-1, 1):                                                                                                                                                     # four angels as high as two storeys, at the corners
            q = r - .75
            K = Frame((u + a * q, v + b * q, 0), (a / math.sqrt(2), b / math.sqrt(2), 0))
            m.block(K, -.62, .62, 24.8, 25.7, -.5, .75, B)
            figures.put(m, K, "angel" if a * b > 0 else "bishop", 0, 25.7, .15, 5.4, W, version="light")
            monuments_pipe(m, [np.array([u + a * q * .97, v + b * q * .97, 31.0]), np.array([u + a * (r - .55), v + b * (r - .55), 31.4]), np.array([u, v, 46.8])], .13, W)
    m.block(Frame((u, v, 0), (-1, 0, 0)), -.13, .13, 46.4, 50.2, -.13, .13, C)
    m.block(Frame((u, v, 0), (-1, 0, 0)), -.95, .95, 48.4, 48.7, -.13, .13, C)
