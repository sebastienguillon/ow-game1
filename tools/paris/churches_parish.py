"""The large parish churches of Paris for bake.py, some seventy of them: from Saint-Roch and Saint-Gervais over Saint-Augustin and La Trinité to
the brick churches of the thirties.

They all go through one function, church(), which draws them from a line of sizes in SIZES: halls with gabled roofs (naves), arms of the crossing, low parts around
them, towers, domes, and a front. The sizes are read from the laser scan in the axes of each church; the scan misses the tips of slender
steeples, whose heights are the published ones. The famous ones have a front or a dome of their own in EXTRAS.
Local coordinates (m): u along the nave (which end the front is at differs: `front`), v to its left, w up from the street.
"""
import functools
import math

import numpy as np
import shapely
from shapely.geometry import Point, Polygon, box

import figures
import louvre as LV
import palaces as PA
import towers as TW
from churches import SLATE, TILE, between, column, fan, opening, pediment, plane, round_top, tent
from churches_east import light, steeple
from churches_west import TRAVERTINE, order
from monuments import station_clock, steps
from monuments_east import BRICK
from monuments_south import CONCRETE
from monuments_west import shell
from notre_dame import DARK, GLASS, LEAD, STONE, UP, WOOD, Frame, disc, gable, pointed, portal, rose, wall, window
from palaces import VERDIGRIS

CLAY, BRONZE = LV.CLAY, LV.BRONZE
FOOT = -2.5              # where the walls begin (SLOPES)
# Round windows or pointed ones, the distance between them, width and height of those of the aisles and of the nave, and buttresses (width, depth).
ROCK, OCHRE = 28, 45
TRIMS = {BRICK: TRAVERTINE, ROCK: STONE}                                                          # the stones at corners and edges, where the walls are of something else
GOTHIC = dict(arch=False, pitch=5.2, low=(2.2, 5.0), high=(2.2, 5.6), butt=(.8, .9), tip=2.8)
ROMAN = dict(arch=True, pitch=4.8, low=(1.4, 3.4), high=(1.4, 3.4), butt=(.8, .35), tip=0)
CLASSIC = dict(arch=True, pitch=5.6, low=(1.9, 4.2), high=(2.0, 3.6), butt=(.9, .22), tip=0)
MODERN = dict(arch=True, pitch=3.7, low=(.8, 3.6), high=(.9, 4.6), butt=(.5, .3), tip=0)


# --- Walls and roofs ------------------------------------------------------------------------------------------------------------------------

def flank(m, F, l, low, top, over, st, size, finish, round_=False):
    """A wall with its windows. low: where it begins, None on the ground; over: where the roof in front of it ends; round_: one of the short sides of an apse, which has a window all the same."""
    w, h = size
    foot = FOOT if low is None else low
    clear = st.get("pairs") and top > 20                                                              # an apse without aisles has its windows where the nave has them
    sill = st.get("sill", max(top * .25, 1.8)) if low is None and not clear else max(over, low or 0) + .6
    room = top - 1.0 - sill
    n, holes = max(int(round(l / st["pitch"])), 1), []
    if l > (1.2 if round_ else 2.4) and room > 1.2:
        w, h = min(w, l / n - (.6 if round_ else 1.2)), min(h, room)
        if w > .5 and h > w * .9:
            bars, at = st.get("bars"), [-l / 2 + (i + .5) * l / n for i in range(n)]
            if clear:
                holes = [q for x in at for q in church_fronts.pair(m, F, x, sill + (room - h) * .5, w, h, finish)]
            elif bars and w > 1.3:
                holes = [church_fronts.bay(m, F, w, h * (.5 if w > 2.8 else .62) if not st["arch"] else 0, h, x, sill + (room - h) * .5, 4 if w > 3 else 3 if w > 2 else 2, 0, .45, bars, finish, .22, round_=st["arch"]) for x in at]
            else:
                holes = [light(m, F, w, h, x, sill + (room - h) * .5, st["arch"], 2, .45) for x in at]
    if st.get("columns") and holes:                                                               # shafts and an arch around each window
        for q in holes:
            x0, y0, x1, y1 = q.bounds
            church_fronts.column(m, F.at([x0 - .22, y0], .16), .13, y1 - y0 - (x1 - x0) / 2, finish)
            church_fronts.column(m, F.at([x1 + .22, y0], .16), .13, y1 - y0 - (x1 - x0) / 2, finish)
            band = q.buffer(.62, join_style="mitre").difference(q.buffer(.30, join_style="mitre")).intersection(box(x0 - 2, y1 - (x1 - x0) / 2, x1 + 2, y1 + 3))
            m.relief(F, band, 0, .22, finish)
        for x in np.arange(-l / 2 + .4, l / 2, .7):
            m.block(F, x - .1, x + .1, top - .85, top - .5, 0, .26, finish)
    if st.get("arcade") and l > 2:                                                                # a row of small round arches under the eaves
        n_ = max(int(l / .85), 1)
        teeth = shapely.union_all([Point(-l / 2 + (i + .5) * l / n_, top - 1.25).buffer(l / n_ * .36, quad_segs=3).union(box(-l / 2 + (i + .5) * l / n_ - l / n_ * .36, top - 1.7, -l / 2 + (i + .5) * l / n_ + l / n_ * .36, top - 1.25)) for i in range(n_)])
        m.relief(F, box(-l / 2, top - 1.45, l / 2, top - .5).difference(teeth), 0, .22, TRIMS.get(finish, finish))
    wall(m, F, 0, box(-l / 2 - .02, foot, l / 2 + .02, top), holes, .45, finish)
    m.ledge(F, -l / 2, l / 2, top - .5, .5, 0, .35, TRIMS.get(finish, finish))
    if low is None and l > 1.5:
        m.ledge(F, -l / 2, l / 2, .7, .3, 0, .15, finish)
    if low is None and st.get("base") and l > .8:                                                  # rows of large stones up to a ledge
        for y in np.arange(.1, st["base"] - .3, .55):
            m.block(F, -l / 2 - .06, l / 2 + .06, y, min(y + .5, st["base"]), 0, .1, finish)
        m.ledge(F, -l / 2, l / 2, st["base"], .3, 0, .22, finish)
    bw, deep = st["butt"]
    if l > 3.0 and (low is None or top - low > 3):
        deep = deep if low is None else min(deep, .3)
        for i in range(n + 1):
            x = min(max(-l / 2 + i * l / n, -l / 2 + bw / 2), l / 2 - bw / 2)
            m.block(F, x - bw / 2, x + bw / 2, foot, top - .9, -.2, deep, finish)
            m.strip(F, x - bw / 2, x + bw / 2, [(deep, top - .9), (.0, top - .9 + deep * .8)], finish)
            if low is None and st.get("tips"):
                m.pinnacle(F.at([x, top - .9], deep * .45), bw * .8, st["tips"], finish)
            if low is not None and st.get("fly") and 0 < i < n:                                   # flying buttresses, to piers that stand on the outer wall
                far, under = st["fly"]
                church_fronts.strut(m, F, x, far, under, top - 1.6, bw * .7, finish)
                m.block(F, x - bw / 2, x + bw / 2, under - 4.0, under + .5, far, far + 1.1, finish)
                m.pinnacle(F.at([x, under + .5], far + .55), bw * .85, st.get("tips") or 2.4, finish)
    if low is None and st.get("rail") and l > 1.0:
        church_fronts.tracery(m, F, -l / 2, l / 2, top, st["rail"], .15, finish, kind=st.get("rail_kind", "rings"))


def gable_top(m, F, w, high, ridge, finish, z=0, slopes=True):
    """The triangle under the end of a roof."""
    m.relief(F, Polygon([(-w, high - .02), (w, high - .02), (0, ridge + .15)]), z - .4, z, finish, back=True)
    if slopes:
        for s in (-1, 1):
            a, b = np.array([s * (w + .25), high - .1]), np.array([0, ridge + .5])
            m.relief(F, Polygon([a, b, b - [0, .55], a - [0, .55]]).buffer(0), z - .45, z + .22, TRIMS.get(finish, finish), back=True)


def gable_end(m, F, w, low, high, st, finish):
    """The end of a hall below its gable: a rose, or a row of windows."""
    if st.get("ends"):
        return called(st["ends"])(m, F, w, low, high, st, finish)
    foot, holes = FOOT if low is None else low, []
    base = 2.6 if low is None else low + 1.2
    if st.get("bars") and high - base > 6 and w > 3:                                              # one large window
        wide, tall = w * 1.05, min(high - base - 1.6, 11.0)
        door = st.get("door") if low is None and high > 14 else None                             # a portal below the window
        if door:
            tall = min(tall, high - door - 3.4)
        q = [church_fronts.bay(m, F, wide, tall * .62, tall, 0, high - tall - 1.2, 4, 0, .6, st["bars"], finish, .3, round_=st["arch"])]
        if door:
            q.append(church_fronts.gate(m, F, 0, door * .66, door * .55, door, 3, 3, lintel=door * .52, step=.3, finish=finish))
            church_fronts.tracery(m, F, -w + 1.2, w - 1.2, high - tall - 2.6, 1.0, .5, finish)
            m.ledge(F, -w, w, high - tall - 2.9, .35, 0, .5, finish)
        wall(m, F, 0, box(-w, foot, w, high), q, .7, finish)
        m.ledge(F, -w, w, high - .4, .4, 0, .28, finish)
        if st.get("rail"):
            church_fronts.tracery(m, F, -w, w, high, st["rail"], .2, finish, kind=st.get("rail_kind", "rings"))
        for e in (-1, 1):
            church_fronts.pier(m, F, e * (w - .1), .55, foot, high - .6, .9, finish, tip=st.get("tips", 0) * 1.4)
        return
    r = min(w * .42, 2.8, (high - base) * .3)
    if r > .9:
        y = high - r - .5
        q = disc(0, y, r, 6)
        m.relief(F, q, -.5, -.48, GLASS, sides=False)
        m.relief(F, q.difference(rose(0, y, r * .98, 8)), -.48, -.28, finish)
        m.relief(F, disc(0, y, r + .3, 6).difference(q), 0, .18, finish)
        holes = [q]
        room = y - r - .9 - base
        if room > 2.0:
            holes += [light(m, F, min(1.3, w * .3), min(room, 5.5), x, base, st["arch"], 1) for x in (-w * .45, w * .45)]
    wall(m, F, 0, box(-w, foot, w, high), holes, .5, finish)
    m.ledge(F, -w, w, high - .4, .4, 0, .28, finish)


def lean(m, piece, inner, low, high, finish):
    """A roof over a low part, that rises from its outer walls to the higher walls beside it (inner: only what reaches above that roof)."""
    for g in shapely.get_parts(piece):
        if g.geom_type != "Polygon" or g.area < 2:
            continue
        rim = g.boundary.difference(inner.buffer(.35))
        if rim.is_empty or g.distance(inner) > .3:
            LV.flat(m, g, low, LEAD)
            continue
        t = shapely.get_coordinates(shapely.get_parts(shapely.constrained_delaunay_triangles(shapely.segmentize(g.simplify(.25), 3.0)))).reshape(-1, 4, 2)[:, :3]
        at = shapely.points(t)
        out, up = shapely.distance(at, rim), shapely.distance(at, inner)
        z = np.where(out < .05, low, low + (high - low) * out / np.maximum(out + up, .1))
        for p, q in zip(t, z):
            plane(m, np.column_stack([p, q]), finish)


def hall(u0, u1, v, half, e0, e1, n=7):
    """The plan of a nave; an end `a` is round."""
    q = box(u0, v - half, u1, v + half)
    for u, e, s in ((u0, e0, -1), (u1, e1, 1)):
        if e == "a":
            a = np.radians(np.linspace(-90, 90, n + 1))
            q = q.union(Polygon([(u + s * half * np.cos(t), v + half * np.sin(t)) for t in a]).buffer(.01))
    return q


# --- Towers and domes ------------------------------------------------------------------------------------------------------------------------

def cross_on(m, u, v, z, high=2.6):
    m.lathe((u, v, z - .4), [(.2, 0), (.3, .3), (.06, .6), (.05, high)], 5, BRONZE)
    m.block(Frame((u, v, 0), (1, 0, 0)), -.45, .45, z + high * .5, z + high * .5 + .1, -.05, .05, BRONZE)


def cap_on(m, u, v, r, z, tip, cap, finish, cover):
    """What stands on a square tower."""
    q, tall = r * math.sqrt(2), tip - z
    if cap == "flat":
        for n in ((1, 0), (0, 1), (-1, 0), (0, -1)):
            F = Frame((u + n[0] * r, v + n[1] * r, 0), (*n, 0))
            m.rail(F, -r, r, z, 1.1, .1, step=1.1)
        LV.flat(m, box(u - r, v - r, u + r, v + r), z)
        return
    if cap == "tent":
        m.lathe((u, v, 0), [(q + .35, z), (q + .2, z + .15), (.08, tip)], 4, cover, True, math.pi / 4)
    elif cap == "spire":
        m.lathe((u, v, 0), [(q + .3, z), (0, z + .3)], 4, LEAD, True, math.pi / 4)
        m.lathe((u, v, 0), [(r * 1.05, z + .1), (r * .82, z + tall * .13), (.1, tip)], 8, cover, True, math.pi / 8)
        for e in (-1, 1):
            for f in (-1, 1):
                m.lathe((u + e * (r - .5), v + f * (r - .5), z), [(.5, 0), (.5, tall * .09), (.62, tall * .1), (0, tall * .24)], 4, finish, True, math.pi / 4)
    elif cap == "dome":
        m.lathe((u, v, 0), [(q + .3, z), (0, z + .3)], 4, LEAD, True, math.pi / 4)
        m.lathe((u, v, 0), [(r * .92, z + .1), (r * .92, z + tall * .2), (r * 1.0, z + tall * .22), (r * .98, z + tall * .36), (r * .8, z + tall * .54), (r * .45, z + tall * .66), (r * .28, z + tall * .7),
            (r * .28, z + tall * .84), (r * .36, z + tall * .86), (.05, tip)], 12, cover)
    elif cap == "lantern":
        m.lathe((u, v, 0), [(q + .3, z), (0, z + .3)], 4, LEAD, True, math.pi / 4)
        top = z + tall * .55
        for k in range(8):
            a = (k + .5) * math.pi / 4
            c = np.array([u + r * .72 * math.cos(a), v + r * .72 * math.sin(a), 0])
            m.block(Frame(c, (math.cos(a), math.sin(a), 0)), -.28, .28, z, top, -.28, .28, finish)
        m.lathe((u, v, 0), [(r * .5, z), (r * .5, top)], 8, DARK, True, math.pi / 8)
        m.lathe((u, v, 0), [(r * .7, top - .7), (r * .86, top - .4), (r * .86, top), (r * .8, top + tall * .1), (r * .55, top + tall * .24), (r * .2, top + tall * .3), (.05, tip)], 8, cover, True, math.pi / 8)
    cross_on(m, u, v, tip)


def campanile(m, u, v, r, walls, tip, cap, belfry, finish=STONE, cover=SLATE, arch=True, bells=(2, 4.2), foot=None, clock=0):
    """A square tower: windows for the bells, slits below, ledges and corners that stand out."""
    n, high = bells
    foot = FOOT if foot is None else foot
    gap = 2 * r / (n + .5)
    trim = TRIMS.get(finish, finish)
    for k, d in enumerate(((1, 0), (0, 1), (-1, 0), (0, -1))):
        F = Frame((u + d[0] * r, v + d[1] * r, 0), (*d, 0))
        holes = []
        for i in range(n):
            x = (i - (n - 1) / 2) * gap
            q = round_top(gap * .58, high, x, belfry, 4) if arch else pointed(gap * .58, high * .7, high, x, belfry, 4)
            holes.append(q)
            m.relief(F, q, -.6, -.55, DARK, sides=False)
            for y in np.arange(belfry + .5, belfry + high * .8, 1.0):
                m.block(F, x - gap * .29, x + gap * .29, y, y + .3, -.55, -.25, LEAD)
        for y in np.arange(max(foot, 0) + 5.0, belfry - 4.0, 6.5):
            q = box(-.35, y, .35, y + 2.2)
            holes.append(q)
            m.relief(F, q, -.4, -.38, DARK, sides=False)
        wall(m, F, 0, box(-r, foot, r, walls), holes, .6, finish)
        for y in (belfry - 1.1, walls - .6):
            m.ledge(F, -r - .1, r + .1, y, .6, 0, .4, trim)
        for e in (-1, 1):
            m.block(F, e * (r - .4) - .4, e * (r - .4) + .4, foot, walls - .7, 0, .25, finish)
        if clock:
            station_clock(m, 0, belfry - 1.4 - clock, .1, clock, F)
    cap_on(m, u, v, r, walls, tip, cap, finish, cover)


def dome(m, u, v, r, foot, drum, top, tip, cover=SLATE, finish=STONE, bays=12, ribs=True, sides=24, lamp=.2):
    """A drum with windows, a shell with ribs, and a lantern on it."""
    turn = math.pi / sides
    m.lathe((u, v, 0), [(r, foot), (r, drum - .9), (r + .6, drum - .4), (r + .6, drum), (r, drum + .1)], sides, finish, sides < 13, turn)
    high = drum - foot
    if high > 3:
        for k in range(bays):
            a = 2 * math.pi * k / bays
            d = np.array([math.cos(a), math.sin(a), 0])
            F = Frame(np.array([u, v, 0]) + d * r * math.cos(turn), d)
            w = min(2 * math.pi * r / bays * .42, 2.2)
            q = round_top(w, high * .62, 0, foot + high * .2, 4)
            m.relief(F, q, 0, .05, GLASS, sides=False)
            m.relief(F, q.buffer(.25).difference(q), -.2, .25, finish)
            b = a + math.pi / bays
            d = np.array([math.cos(b), math.sin(b), 0])
            m.block(Frame(np.array([u, v, 0]) + d * r * math.cos(turn), d), -.35, .35, foot, drum - .8, -.3, .45, finish)
    s = np.linspace(0, math.pi / 2, 8)
    g = r * lamp
    pr = np.column_stack([g + (r - .1 - g) * np.cos(s), drum + (top - drum) * np.sin(s)])
    m.lathe((u, v, 0), pr, sides, cover, False, turn)
    if ribs:
        for k in range(bays):
            a = 2 * math.pi * k / bays + math.pi / bays
            d, e = np.array([math.cos(a), math.sin(a), 0]), np.array([-math.sin(a), math.cos(a), 0])
            for (r0, z0), (r1, z1) in zip(pr[:-1], pr[1:]):
                n = np.array([d[0] * (z1 - z0), d[1] * (z1 - z0), r0 - r1])
                n /= np.linalg.norm(n)
                p0, p1 = np.array([u, v, 0]) + d * r0 + UP * z0 + n * .16, np.array([u, v, 0]) + d * r1 + UP * z1 + n * .16
                m.quads([[p0 - e * .22, p0 + e * .22, p1 + e * .16, p1 - e * .16]], [n], LEAD)
    if tip > top + 1:
        h = tip - top
        m.lathe((u, v, 0), [(g * 1.25, top - .2), (g * 1.25, top + .3), (g * .85, top + .4), (g * .85, top + h * .5), (g * 1.15, top + h * .55), (g * 1.0, top + h * .66), (g * .4, top + h * .8), (.05, tip)], 10, finish)
        for k in range(5):
            a = 2 * math.pi * k / 5
            d = np.array([math.cos(a), math.sin(a), 0])
            m.relief(Frame(np.array([u, v, 0]) + d * g * .82, d), round_top(g * .55, h * .36, 0, top + h * .1, 3), 0, .1, DARK, sides=False)
        cross_on(m, u, v, tip)


# --- Fronts ------------------------------------------------------------------------------------------------------------------------------------

def leaves(m, F, w, high, x, y, z, deep, arch, paint=WOOD):
    """A door in its arches. Returns the hole."""
    make = (lambda k: round_top(w + k, high + k * .5, x, y)) if arch else (lambda k: pointed(w + k, high * .62, high + k * .6, x, y, 5))
    for k, step in ((1.3, 0), (.65, -deep * .45)):
        m.relief(F, make(k).difference(make(k - .65)), z + step - .3, z + step + (.25 if k > 1 else 0))
    m.relief(F, make(0), z - deep, z - deep + .02, paint, sides=False)
    m.block(F, x - .06, x + .06, y, y + high * .6, z - deep, z - deep + .1, DARK)
    if high > 4:
        m.relief(F, make(0).intersection(box(x - w, y + high * .62, x + w, y + high * 2)), z - deep, z - deep + .14)
        m.block(F, x - w / 2, x + w / 2, y + high * .58, y + high * .64, z - deep, z - deep + .22)
    return make(0)


def plain(m, F, w, high, ridge, st, finish, door=None, three=False, eye=None, stairs=0, arch=None):
    """A gable with a door, a rose above it and small windows between the two. arch: the height of one great arch around it all."""
    dw, dh = door or (min(3.2, w * .5), min(6.2, high * .36))
    holes = [leaves(m, F, dw, dh, 0, stairs, 0, .9, st["arch"])]
    if three and w > 6:
        holes += [leaves(m, F, dw * .7, dh * .74, s * w * .62, stairs, 0, .8, st["arch"]) for s in (-1, 1)]
    r = eye or min(w * .4, 3.3, (high - dh - stairs - 2.2) * .4)
    y = high - r - .7
    if r > .8 and not arch:
        q = disc(0, y, r, 8)
        m.relief(F, q, -.55, -.53, GLASS, sides=False)
        m.relief(F, q.difference(rose(0, y, r * .98, 10)), -.53, -.3, finish)
        m.relief(F, disc(0, y, r + .4, 8).difference(q), 0, .25, finish)
        holes.append(q)
        room, sill = y - r - .9 - (dh + stairs + 1.8), dh + stairs + 1.7
        if room > 1.6:
            n = max(int(w * 1.5 / 1.6), 2)
            holes += [light(m, F, .85, min(room, 4.0), (i - (n - 1) / 2) * 1.6, sill, st["arch"], 1) for i in range(n)]
    if arch:
        q = round_top(w * 1.15, arch, 0, dh + 1.6, 8)
        m.relief(F, q, -.7, -.68, GLASS, sides=False)
        for x in np.arange(-w * .5, w * .55, w * .23):
            m.block(F, x - .15, x + .15, dh + 1.6, dh + 1.5 + math.sqrt(max((w * .575) ** 2 - x * x, 0)) + arch - w * .575, -.68, -.3, finish)
        m.relief(F, q.buffer(.7).difference(q).intersection(box(-99, dh + 1.6, 99, 99)), 0, .3, TRIMS.get(finish, finish))
        holes.append(q)
    wall(m, F, 0, box(-w, FOOT, w, high).union(Polygon([(-w, high - .01), (w, high - .01), (0, ridge + .15)])), holes, .6, finish)
    if stairs:
        steps(m, F, -dw * 1.2, dw * 1.2, stairs * 2.4, .1, 0, stairs, max(int(stairs / .17), 1))
    if st is GOTHIC:
        gable(m, F, 0, high, w + .2, ridge - high + 1.0, .3, .4, .5, .9, .7)
        for e in (-1, 1):
            m.block(F, e * w - .7, e * w + .7, FOOT, high - 1.0, -.3, .9, finish)
            m.pinnacle(F.at([e * w, high - 1.2], .3), 1.2, 5.6, finish)
    else:
        for s in (-1, 1):
            a, b = np.array([s * (w + .3), high]), np.array([0, ridge + .6])
            m.relief(F, Polygon([a, b, b - [0, .7], a - [0, .7]]).buffer(0), -.5, .35, TRIMS.get(finish, finish), back=True)
    for y in (dh + stairs + .9, high - .3):
        m.ledge(F, -w, w, y, .45, 0, .32, TRIMS.get(finish, finish))
    if finish != BRICK:
        m.statue(F, 0, dh + stairs + 1.4, .35, min(2.0, max(high - dh - stairs - 2 * r - 3, .1)) + .01)


def pillar(m, at, r, high, finish=STONE, order="corinthian", fluted=True):
    """A column that one stands in front of: its foot, a shaft with flutes that narrows upwards, and the head of its order."""
    at = np.array(at, float)
    m.lathe(at, [(r * 1.5, 0), (r * 1.5, r * .42), (r * 1.38, r * .5), (r * 1.42, r * .66), (r * 1.18, r * .82), (r * 1.24, r * .96), (r * 1.04, r * 1.1)], 14, finish)
    head = r * (.95 if order == "doric" else 1.25 if order == "ionic" else 2.3)
    z = np.array([r * 1.1, high * .34, high * .68, high - head])
    if fluted:
        a = np.arange(28) * math.pi / 14
        c = np.stack([np.column_stack([np.cos(a), np.sin(a)]) * (np.where(np.arange(28) % 2, .90, 1.02) * k)[:, None] * r for k in (1.0, 1.0, .94, .86)])
        p = np.concatenate([c, np.broadcast_to(z[:, None, None], (4, 28, 1))], axis=2) + at
        q = np.stack([p[:-1], np.roll(p[:-1], -1, axis=1), np.roll(p[1:], -1, axis=1), p[1:]], axis=2).reshape(-1, 4, 3)
        n = np.cross(q[:, 1] - q[:, 0], q[:, 3] - q[:, 0])
        m.quads(q, n / np.linalg.norm(n, axis=1)[:, None], finish)
    else:
        m.lathe(at, [(r, z[0]), (r, z[1]), (r * .94, z[2]), (r * .86, z[3])], 16, finish)
    top = at + UP * (high - head)
    if order == "doric":
        m.lathe(top, [(r * .92, 0), (r * .92, r * .12), (r * .86, r * .16), (r * .88, r * .36), (r * 1.2, r * .62), (r * 1.22, r * .68)], 16, finish)
        m.lathe(top, [(r * 1.26 * 1.414, r * .66), (r * 1.26 * 1.414, r * .95), (0, r * .95)], 4, finish, True, math.pi / 4)
        return
    d = np.array([[1, 0, 0], [0, 1, 0], [-1, 0, 0], [0, -1, 0]], float)
    e = (d + np.roll(d, -1, axis=0)) * .7071
    m.lathe(top, [(r * .94, 0), (r * .94, r * .12), (r * .86, r * .2), (r * .92, head * .6), (r * 1.12, head - r * .3)], 12, finish)
    if order == "ionic":
        m.buds(top + e * r * 1.1 + UP * r * .72, (r * .36, r * .36, r * .42), finish)
        m.buds(top + d * r * .95 + UP * r * .86, (r * .5, r * .5, r * .16), finish)
    else:                                                                                             # two rows of leaves, scrolls below the corners
        a = np.arange(8) * math.pi / 4
        ring = np.column_stack([np.cos(a), np.sin(a), np.zeros(8)])
        m.buds(top + ring * r * .98 + UP * r * .55, (r * .30, r * .30, r * .46), finish)
        a = a + math.pi / 8
        m.buds(top + np.column_stack([np.cos(a), np.sin(a), np.zeros(8)]) * r * 1.03 + UP * r * 1.15, (r * .30, r * .30, r * .46), finish)
        m.buds(top + e * r * 1.32 + UP * r * 1.78, (r * .30, r * .30, r * .30), finish)
    m.lathe(top, [(r * 1.32 * 1.414, head - r * .26), (r * 1.42 * 1.414, head), (0, head)], 4, finish, True, math.pi / 4)


def beam_on(m, F, x0, x1, y0, y1, z, finish=STONE, kind="triglyphs", z_back=None):
    """The three parts of an entablature: two bands, a frieze (triglyphs, or plain), and a cornice on small blocks, which goes around its ends."""
    h = y1 - y0
    a, f = y0 + h * .30, y0 + h * .62
    back = z - .9 if z_back is None else z_back
    m.block(F, x0, x1, y0, y0 + h * .15, back, z, finish)
    m.block(F, x0 - .03, x1 + .03, y0 + h * .15, a, back, z + .05, finish)
    m.block(F, x0 - .09, x1 + .09, a - h * .04, a, back, z + .12, finish)
    m.block(F, x0, x1, a, f, back, z + .02, finish)
    if kind == "triglyphs":
        n = max(int(round((x1 - x0) / (h * .52))), 1)
        for x in np.linspace(x0 + h * .10, x1 - h * .10, n + 1):
            w = h * .055
            for k in (-1, 0, 1):
                m.block(F, x + k * w * 1.25 - w * .5, x + k * w * 1.25 + w * .5, a, f, z, z + .10, finish)
    n = max(int((x1 - x0) / (h * .16)), 2)                                                              # the small blocks
    xs, w = np.linspace(x0 + .02, x1 - .02, n), h * .05
    for x in xs:
        m.block(F, x - w, x + w, f + h * .02, f + h * .11, z, z + h * .14, finish)
    for d, lo, hi in ((.06, .0, .03), (.05, .03, .11), (.27, .11, .16), (.32, .16, .27), (.36, .27, .33), (.42, .33, .38)):      # it steps out on all sides
        m.block(F, x0 - h * d, x1 + h * d, f + h * lo, f + h * hi if hi < .38 else y1, back, z + h * d, finish)


def hood(m, F, x, y, half, high, z, kind="gable", finish=STONE, thick=.7, crest=True):
    """A pediment over the middle of a storey, pointed or round, with something carved in it."""
    t = np.linspace(-1, 1, 17)
    q = Polygon([(x - half, y), (x + half, y), (x, y + high)]) if kind == "gable" else Polygon([(x - half, y), *zip(x + half * t, y + high * (.10 + .90 * np.sqrt(np.maximum(1 - (t * .97) ** 2, 0)))), (x + half, y)]).buffer(0)
    bar = min(.16 * half * .55 + .16, .5)
    m.relief(F, q, z - thick, z, finish, back=True)
    inner = q.buffer(-bar, join_style="mitre") if kind == "gable" else shapely.affinity.scale(q, 1 - bar / half * 1.1, 1 - bar / high * 1.3, origin=(x, y))
    m.relief(F, q.difference(inner), z, z + .34, finish)
    m.relief(F, q.difference(shapely.affinity.scale(q, 1 - bar / half * .5, 1 - bar / high * .55, origin=(x, y))), z + .34, z + .52, finish)
    m.block(F, x - half, x + half, y - .02, y + bar * .8, z - .1, z + .34, finish)
    if crest:                                                                                         # arms between two garlands
        c = min(high * .34, half * .22)
        m.relief(F, shapely.affinity.scale(Point(x, y + bar * .8 + c * 1.15).buffer(1, quad_segs=4), c * .72, c), z, z + .22, finish)
        k = np.linspace(.32, .74, 6)
        for e in (-1, 1):
            m.buds(F.at(np.column_stack([x + e * half * k, y + bar + (high - bar * 2) * (1 - k) * .42]), z + .08), np.column_stack([np.full(6, half * .055), np.full(6, half * .055), (high * .20 * (1.05 - k))]), finish)
        m.buds(F.at([x, y + bar * .8 + c * 2.35], z + .14), (c * .5, c * .5, c * .28), finish)


def swag(m, F, x, y, half, sag, z, finish=STONE):
    """A garland of fruit between two knots, with its ends hanging down."""
    t = np.linspace(-1, 1, 13)
    r = half * (.10 + .12 * (1 - t ** 2))
    m.buds(F.at(np.column_stack([x + t * half, y - sag * (1 - t ** 2)]), z), np.column_stack([r, r, r]), finish)
    for e in (-1, 1):
        m.buds(F.at([[x + e * half, y + half * .05], [x + e * half * 1.05, y - half * .28], [x + e * half * 1.05, y - half * .52]], z), np.array([[.16, .16, .16], [.10, .10, .2], [.13, .13, .16]]) * half, finish)


def urn(m, at, high, finish=STONE):
    """A pot with a flame on a corner."""
    h = high
    m.lathe(at, [(.26 * h, 0), (.26 * h, .12 * h), (.09 * h, .18 * h), (.10 * h, .28 * h), (.25 * h, .48 * h), (.24 * h, .58 * h), (.13 * h, .62 * h), (.17 * h, .72 * h), (.08 * h, .88 * h), (0, h)], 9, finish)


def storeys(m, F, levels, top, finish=STONE, curved=False, door=(2.8, 6.0), side_doors=True, columns_=True, stairs=0, mids=None, hoods=(), ends="urns", scrolls=True, orders_=("doric", "ionic", "corinthian"), leaf=WOOD,
            fluted=True, rows=None, saints=True):
    """The fronts of the 17th century: orders of columns on top of each other, each narrower than the one below, scrolls between them and a pediment on top.
    levels: [(half width, foot, top)]; top: the tip of the pediment; mids: what the middle bay of each storey has (door, window, clock, niche, eye); hoods: {storey: gable or round} over the middle bay;
    ends: what stands on the corners where a storey is narrower (urns, figures); rows: where the columns of each storey stand, if not in pairs."""
    hoods = dict(hoods)
    kinds = orders_[-len(levels):] if len(levels) < 3 else orders_
    lift = 0.0                                                                                        # how far a pediment below reaches into the storey
    for i, (w, y0, y1) in enumerate(levels):
        high, z = y1 - y0, .7 - i * .15
        beam = min(high * .17, 2.1)
        base = y0 + (stairs if i == 0 else .9)
        r = min(high * .040, .48)
        mid = (mids[i] if mids else "door" if i == 0 else "window")
        gap = r * 3.1
        inner = ((1.4 if callable(door) else door[0] / 2) + 1.0 if mid == "door" else 1.75) + r
        if rows:
            xs = list(rows[i])
        elif w - .75 - gap - (inner + gap) > 2.0:
            xs = [w - .75, w - .75 - gap, inner + gap, inner]
        elif w - .75 - inner > gap * 1.8:
            xs = [w - .75, inner + gap, inner] if w - .75 - inner - gap > 1.7 else [w - .75, inner]
        else:
            xs = [w - .75, w - .75 - gap] if w - .75 - gap > 1.3 else [w - .75]
        cut = min((x for x in xs if x > inner + gap + .1), default=None)                                 # the middle steps forward
        core = max((x for x in xs if x <= inner + gap + .1), default=xs[-1]) + r * 1.75
        ahead = .5 if cut is not None and columns_ else 0.0
        holes = []
        if i == 0 and callable(door):                                                                    # one of its own: draws it, returns its hole
            holes.append(door(m, F, base, z))
        elif i == 0:
            holes.append(leaves(m, F, *door, 0, base, z, 1.0, True, leaf))
            y = base + door[1] + .55
            if y + 2.0 < y1 - beam:
                m.relief(F, Polygon([(-.26, y - .75), (.26, y - .75), (.42, y + .55), (-.42, y + .55)]), z, z + .42, finish)
                m.buds(F.at([0, y + .85], z + .15), (.62, .3, .5), finish)
                for e in (-1, 1):
                    swag(m, F, e * door[0] * .52, y + .9, door[0] * .30, .35, z + .05, finish)
        if i == 0:
            if side_doors and cut is not None:
                x, y = (core + cut - r * 1.6) / 2, base
                sw = min(1.9, cut - r * 1.6 - core - .7)
                if sw > .9:
                    for s in (-1, 1):
                        holes.append(leaves(m, F, sw, sw * 1.95, s * x, y, z, .45, True, leaf))
                        if y + sw * 2.45 + 2.6 < y1 - beam:                                             # a plate and a swag above
                            m.relief(F, box(s * x - sw * .62, y + sw * 2.45, s * x + sw * .62, y + sw * 2.45 + 1.5).difference(box(s * x - sw * .5, y + sw * 2.45 + .14, s * x + sw * .5, y + sw * 2.45 + 1.36)), z, z + .12, finish)
                            swag(m, F, s * x, y + sw * 2.45 + 2.35, sw * .55, .5, z + .04, finish)
        if mid in ("window", "clock"):
            q = round_top(min(inner * 1.25, 3.2), high - beam - 2.6 - lift * .8, 0, y0 + 1.7 + lift * .8, 6)
            if mid == "window":
                m.relief(F, q, z - .7, z - .68, GLASS, sides=False)
                lo, hi = q.bounds[1], q.bounds[3]
                for x in np.linspace(q.bounds[0], q.bounds[2], 5)[1:-1]:
                    m.block(F, x - .05, x + .05, lo, hi - .3, z - .68, z - .56, LEAD)
                for y in np.arange(lo + 1.1, hi - .4, 1.1):
                    m.block(F, q.bounds[0], q.bounds[2], y - .05, y + .05, z - .68, z - .56, LEAD)
                holes.append(q)
                m.relief(F, q.buffer(.35, join_style="mitre").difference(q), z, z + .2, finish)
                m.relief(F, Polygon([(-.22, hi - .1), (.22, hi - .1), (.34, hi + .75), (-.34, hi + .75)]), z, z + .34, finish)
            else:
                y = (y0 + .9 + lift + y1 - beam) / 2
                m.relief(F, Point(0, y).buffer(1.75, quad_segs=8).difference(Point(0, y).buffer(1.2, quad_segs=8)), z, z + .28, finish)
                station_clock(m, 0, y, z + .22, 1.12, F)
                m.buds(F.at([[1.62 * math.cos(a), y + 1.62 * math.sin(a)] for a in np.arange(12) * math.pi / 6], z + .3), (.2, .2, .2), finish)
        elif mid == "niche":
            q = round_top(min(inner * 1.05, 2.2), high - beam - 2.9, 0, y0 + 1.7, 6)
            holes.append(q)
            m.relief(F, q, z - .9, z - .88, finish, sides=False)
            m.relief(F, q.buffer(.3, join_style="mitre").difference(q), z, z + .2, finish)
            m.saint(F, 0, y0 + 1.75, z - .35, (high - beam - 2.9) * .88, i + 40, finish)
        elif mid == "eye":
            y = (y0 + .9 + y1 - beam) / 2
            q = Point(0, y).buffer(min(inner * .75, 1.7), quad_segs=6)
            holes.append(q)
            m.relief(F, q, z - .5, z - .48, GLASS, sides=False)
            m.relief(F, q.buffer(.35, quad_segs=6).difference(q), z, z + .22, finish)
        if saints and (i or not side_doors) and cut is not None:                                          # niches with saints between the pairs
            x = (core + cut - r * 1.6) / 2
            nw = min(1.5, cut - r * 1.6 - core - .5)
            tall = min(high * .42, 4.0)
            y = y0 + .9 + (y1 - beam - y0 - .9 - tall) * .42
            if nw > .8:
                for s in (-1, 1):
                    q = round_top(nw, tall, s * x, y, 5)
                    holes.append(q)
                    m.relief(F, q, z - .7, z - .68, finish, sides=False)
                    m.relief(F, q.buffer(.16, join_style="mitre").difference(q), z, z + .12, finish)
                    m.block(F, s * x - nw * .62, s * x + nw * .62, y - .35, y, z - .1, z + .30, finish)
                    m.saint(F, s * x, y + .02, z - .28, tall * .84, i * 7 + s + 21, finish)
        wall(m, F, z, box(-w, y0 if i else FOOT, w, y1), holes, z + .5, finish)
        for s in (-1, 1):
            for x in xs:
                g = z + (ahead if x <= core else 0)
                m.block(F, s * x - r * 1.65, s * x + r * 1.65, y0 if i else FOOT, base, z - .2, g + r * 2.1, finish)
                if i:
                    m.block(F, s * x - r * 1.8, s * x + r * 1.8, base - .14, base, z - .2, g + r * 2.25, finish)
                if columns_:
                    pillar(m, F.at([s * x, base], g + r * .55), r, y1 - beam - base, finish, kinds[min(i, len(kinds) - 1)], fluted)
                    m.block(F, s * x - r * .95, s * x + r * .95, base, y1 - beam, z - .02, g - .02 if g > z + .1 else z + .12, finish)
                else:
                    m.block(F, s * x - r, s * x + r, base, y1 - beam, z, z + .25, finish)
                    m.block(F, s * x - r * 1.2, s * x + r * 1.2, y1 - beam - r * 1.3, y1 - beam, z, z + .38, finish)
        out = z + (r * 1.45 if columns_ else .3)
        what = "triglyphs" if kinds[min(i, len(kinds) - 1)] == "doric" else "plain"
        beam_on(m, F, -w, w, y1 - beam, y1, out, finish, what, z - .1)
        if ahead:
            beam_on(m, F, -core, core, y1 - beam, y1, out + ahead, finish, what, z - .1)
        lift = core * .40 if i in hoods else 0.0
        if i in hoods:
            hood(m, F, 0, y1, core + .3, core * (.40 if hoods[i] == "gable" else .34), out + ahead, hoods[i], finish)
        if i + 1 < len(levels):                                                                         # a balustrade before the next window
            nz = z - .15
            if (mids[i + 1] if mids else "window") == "window" and i not in hoods:
                for x in np.arange(-inner + r + .2, inner - r, .34):
                    m.lathe(F.at([x, y1], nz + .55), [(.10, 0), (.06, .12), (.11, .32), (.05, .62), (.09, .78)], 6, finish)
                m.block(F, -inner + r, inner - r, y1 + .78, y1 + .95, nz + .4, nz + .7, finish)
        if i + 1 < len(levels) and w - levels[i + 1][0] > 1.2:
            a, b, h = levels[i + 1][0], w - .3, (levels[i + 1][2] - y1) * .62
            t = np.linspace(0, math.pi / 2, 9)
            for s in (-1, 1):
                if scrolls:
                    q = Polygon([(s * a, y1), (s * b, y1), *((s * (a + (b - a) * (1 - np.sin(k)) ** 1.3), y1 + .7 + h * (1 - np.cos(k))) for k in t)]).buffer(0)
                    m.relief(F, q, -.3, .55, finish, back=True)
                    m.relief(F, q.difference(q.buffer(-.3)), .55, .78, finish)
                    m.lathe(F.at([s * (b - .75), y1 + .72], .0) - np.array([0, 0, 0]), [(0, -.01)], 6, finish)
                    m.relief(F, Point(s * (b - .7), y1 + .75).buffer(.72, quad_segs=5), -.3, .9, finish, back=True)
                    m.relief(F, Point(s * (b - .7), y1 + .75).buffer(.36, quad_segs=4), .9, 1.05, finish)
                if ends == "figures":                                                                   # two who sit back to back
                    x = s * (w - 1.4)
                    m.block(F, x - 1.35, x + 1.35, y1, y1 + .9, -.35, 1.0, finish)
                    for e in (-1, 1):
                        figures.put(m, F, ("seated_robe", "seated_gown")[(e > 0) ^ (s > 0)], x + e * .55, y1 + .9, .35, 2.7, finish, turn=e * 38, flip=e > 0, version="light")
                elif not scrolls or w - a > 3:
                    urn(m, F.at([s * (w - .75), y1], out - .25), min(h * .4, 2.4), finish)
                    if xs[0] - xs[1] < gap * 1.2 and not scrolls:
                        urn(m, F.at([s * xs[1], y1], out - .25), min(h * .4, 2.4), finish)
    w, _, y = levels[-1]
    out = .7 - (len(levels) - 1) * .15 + (r * 1.45 if columns_ else .3)
    if curved:
        hood(m, F, 0, y, w + .2, top - y, out, "round", finish, out + .4)
    else:
        hood(m, F, 0, y, w + .3, top - y, out, "gable", finish, out + .4)
        for e in (-1, 1):
            a, b = np.array([e * (w + .4), y]), np.array([0, top + .05])
            plane(m, F.at(np.array([a, a, b, b]), np.array([out + .5, -.6, -.6, out + .5])) + UP * .08, LEAD)
    F_top = F.at([0, top], out - .3)
    m.lathe(F_top, [(.34, -.2), (.30, .2), (.12, .5), (.09, 2.5), (0, 2.55)], 6, finish)
    m.block(F, -.62, .62, top + 1.65, top + 1.88, out - .4, out - .2, finish)


def temple(m, at, front, half, deep, n, base, high, tip, r, finish=STONE, rows=1, back=True, beam=2.2, door=(3.0, 6.2), low=0):
    """A porch with columns and a pediment, on some steps. at: (u of the wall behind it, v). low: where the steps begin."""
    F = Frame((at[0] + front * deep, at[1], 0), (front, 0, 0))
    m.block(F, -half - .6, half + .6, FOOT, base, -deep - .1, .7, finish)
    if base > .3:
        steps(m, F, -half - .4, half + .4, .7 + (base - low) * 2.2, .7, low, base, max(int((base - low) / .17), 1))
    xs = np.linspace(-half + r * 1.6, half - r * 1.6, n)
    order(m, F, xs, base, high, r, -r * 1.7, -half, half, beam, .7)
    for k in range(1, rows):
        z = -r * 1.7 - (deep - r * 1.7) * k / rows
        for x in xs if k > 1 else (xs[0], xs[1], xs[-2], xs[-1]):
            m.block(F, x - r * 1.5, x + r * 1.5, base - .02, base + r * .7, z - r * 1.5, z + r * 1.5, finish)
            column(m, F.at([x, base + r * .7], z), r, high - r * .7, finish)
    y = base + high
    for s in (-1, 1):
        G = Frame(F.at([s * half, 0], -deep / 2), F.r * s)
        m.block(G, -deep / 2, deep / 2 - r * .6, y, y + beam, -r * 2.2, -.1, finish)
        m.ledge(G, -deep / 2, deep / 2, y + beam * .6, beam * .4, -.1, .7, finish)
    u0, u1 = sorted((at[0], at[0] + front * (deep - .1)))
    TW.floor(m, box(u0, at[1] - half + .1, u1, at[1] + half - .1), y + .1, y + .3, finish)
    if tip > y + beam + .5:
        pediment(m, F, 0, y + beam, half + .3, tip - y - beam, -.2)
        c = lambda u: (u, at[1])
        tent(m, c(at[0]), c(at[0] + front * (deep - .6)), half + .4, y + beam, tip, LEAD)
    else:
        LV.flat(m, box(u0, at[1] - half, u1, at[1] + half), y + beam + .02)
    if back:
        B = Frame((at[0], at[1], 0), (front, 0, 0))
        d = leaves(m, B, *door, 0, base, .12, .7, True)
        m.relief(B, box(-half, base, half, y + .2).difference(d), -.4, .12, finish)
        for s in (-1, 1):
            m.relief(B, round_top(1.3, 3.2, s * half * .62, base + 1.8), .12, .15, DARK, sides=False)
    return box(u0 - .2, at[1] - half - .8, u1 + (.9 if front > 0 else 0), at[1] + half + .8) if front > 0 else box(u0 - .9, at[1] - half - .8, u1 + .2, at[1] + half + .8)


def called(what):
    """A front or an extra: a function, or the name of one in church_fronts.py or parish_fronts.py."""
    if not isinstance(what, str):
        return what
    return getattr(church_fronts, what) if hasattr(church_fronts, what) else getattr(parish_fronts, what)


# --- A church --------------------------------------------------------------------------------------------------------------------------------------

def church(m, plans, naves, low, front=1, arms=(), towers=(), domes=(), rounds=(), face=None, style=ROMAN, finish=STONE, cover=SLATE, extra=None, body=None, blocks=(), aisle_doors=True, alone=None):
    """naves: [(u0, u1, v, half width, walls, ridge, end at u0, end at u1)], an end is `g` (a gable), `a` (round), `h` (a hip) `f` (the front, a gable drawn by face) or `n` (no wall: `extra` draws a front before it);
    arms: the same across: [(u, half width, v0, v1, walls, ridge, end at v0, end at v1)], `x` for one within another part (or against a house: a bare wall); low: what is left of the plan, [(a box or None, walls, how high its roof reaches or
    None for a flat one)]; blocks: [(ground plan, walls, ridge or None)]; towers: arguments of campanile(), or of steeple() after "gothic"; domes: of dome(); rounds: [(u, v, r, walls, tip)] chapels;
    face: a function (m, F, half width, walls, ridge, style, finish) for the front, or None for plain(); alone: the piece of the plan that `face` or `extra` draws alone."""
    whole = shapely.union_all(list(plans.values())).buffer(.4, join_style="mitre").buffer(-.35, join_style="mitre")
    if alone is not None:
        alone = called(alone)
        whole = whole.difference(alone)
        whole = whole.intersection(whole.buffer(-.35).buffer(.4, join_style="mitre"))                       # without the slivers that stay in front of it
    if body is not None:
        whole = whole.intersection(body)
    for u0, u1, *_, e0, e1 in (q[:8] for q in naves):                              # the relief of a front in the survey's plan: ours has its own
        for at, e, s in ((u0, e0, -1), (u1, e1, 1)):
            if e == "f":
                ahead = whole.intersection(box(at + .1, -99, 199, 99) if s > 0 else box(-199, -99, at - .1, 99))
                whole = whole.difference(shapely.union_all([g for g in shapely.get_parts(ahead) if g.bounds[2] - g.bounds[0] < 3.1]))
    over = style.get("over") or max((q[2] or q[1] for q in low), default=0)
    high, found = [], []

    def ends(line, axis, half, walls, ridge, code, way, style=style):
        """Draws the wall of a hall: its sides have windows, its ends a gable."""
        def draw(a, b, under, top, n):
            F, l = between(a, b)
            c = (a + b) / 2
            for k, (at, e) in enumerate(zip(line, code)):
                s = 2 * k - 1
                if e in "gfn" and n[axis] * s > .95 and abs(c[axis] - at) < .5:
                    if e == "n":
                        return
                    if e == "f":
                        found.append((s, at, sorted((a[1 - axis], b[1 - axis]))))
                    elif l > half * 1.4:
                        gable_end(m, F, l / 2, under, top, style, finish)
                    else:
                        flank(m, F, l, under, top, over, style, (0, 0), finish)
                    return
            beyond = [(c[axis] - at) * (2 * k - 1) > .05 for k, (at, e) in enumerate(zip(line, code)) if e == "a"]
            flank(m, F, l, under, top, over, style, style["high"], finish, any(beyond))
        return draw
    for u0, u1, v, half, walls, ridge, e0, e1, *own in naves:
        high.append((hall(u0, u1, v, half, e0, e1), walls, None, ends((u0, u1), 0, half, walls, ridge, (e0, e1), 0, *own)))
    for u, half, v0, v1, walls, ridge, e0, e1, *own in arms:
        high.append((box(u - half, v0, u + half, v1), walls, None, ends((v0, v1), 1, half, walls, ridge, (e0, e1), 1, *own)))
    blank_ = lambda a, b, under, top, n: flank(m, *between(a, b), under, top, over, style, style["high"], finish)
    for g, walls, ridge in blocks:
        high.append((g, walls, None, blank_))
    standing = [box(t[0] - t[2], t[1] - t[2], t[0] + t[2], t[1] + t[2]) for t in (q[1:] if q[0] in ("gothic", "drawn") else q for q in towers)]
    nothing = lambda *_: None
    solid = [(g, 90.0, None, nothing) for g in standing] + [(Point(q[0], q[1]).buffer(q[2], 4), q[3], None, nothing) for q in rounds]
    solid += [(Point(q[0], q[1]).buffer(q[2], 6), q[4], None, nothing) for q in domes]
    inner = shapely.union_all([g for g, *_ in high] + [g for g, *_ in solid])
    left, parts = whole.difference(inner.buffer(.02)), []
    ahead = naves[0][1 if front > 0 else 0] if naves else 0

    def beside(a, b, under, top, n, style=style):
        F, l = between(a, b)
        c = (a + b) / 2
        if aisle_doors and under is None and n[0] * front > .95 and abs(c[0] - ahead) < 2.5 and 3.0 < l < 11 and top > 6:
            d = leaves(m, F, min(1.9, l * .4), min(4.2, top * .46), 0, 0, 0, .7, style["arch"])
            y, room = top * .46 + 2.0, top - 1.0 - (top * .46 + 2.0)
            holes = [d] + ([light(m, F, min(1.5, l * .35), min(room, 3.6), 0, y, style["arch"], 2)] if room > 1.6 else [])
            wall(m, F, 0, box(-l / 2, FOOT, l / 2, top), holes, .5, finish)
            m.ledge(F, -l / 2, l / 2, top - .5, .5, 0, .35, finish)
            m.ledge(F, -l / 2, l / 2, top * .46 + 1.1, .4, 0, .25, finish)
            return
        flank(m, F, l, under, top, 0, style, style["low"], finish)
    for where, walls, reach, *own in low:
        piece = left if where is None else left.intersection(where)
        left = left.difference(where) if where is not None else Polygon()
        piece = shapely.union_all([g for g in shapely.get_parts(piece.buffer(-.25, join_style="mitre").buffer(.25, join_style="mitre")) if g.area > 5])
        if piece.is_empty:
            continue
        parts.append((piece, walls, None, functools.partial(beside, style=own[0]) if own else beside))
        if reach is None:
            LV.flat(m, piece, walls)
        else:
            lean(m, piece, shapely.union_all([g for g, h, *_ in (*high, *solid) if h > reach - .3]), walls, reach, cover)
    shell(m, [*high, *solid, *parts], .12)
    # The roofs. Where one ends within another part, a bare wall closes it: a lower neighbour would leave its end open.
    shut = lambda F, half, walls, ridge: m.relief(F, Polygon([(-half - .3, walls), (half + .3, walls), (0, ridge - .02)]), -.1, -.02, finish, sides=False)
    for u0, u1, v, half, walls, ridge, e0, e1 in (q[:8] for q in naves):
        mid = (u0 + u1) / 2
        for a, e in ((u0, e0), (u1, e1)):
            hip = min(half * 1.1, abs(a - mid) * .9) if e == "h" else 0
            tent(m, (mid, v), (a, v), half + .35, walls + .05, ridge, cover, hip)
            if e == "g":
                gable_top(m, Frame((a, v, 0), (-1 if a == u0 else 1, 0, 0)), half, walls, ridge, finish)
            if e == "x":
                shut(Frame((a, v, 0), (-1 if a == u0 else 1, 0, 0)), half, walls, ridge)
            if e == "a":
                s = -1 if a == u0 else 1
                t = np.radians(np.linspace(-90, 90, 8))
                fan(m, [(a + s * (half + .35) * np.cos(k), v + (half + .35) * np.sin(k)) for k in t], walls + .05, (a, v), ridge, cover)
    for u, half, v0, v1, walls, ridge, e0, e1 in (q[:8] for q in arms):
        mid = naves[0][2] if naves and v0 < naves[0][2] < v1 else (v0 + v1) / 2
        for a, e in ((v0, e0), (v1, e1)):
            hip = min(half * 1.1, abs(a - mid) * .9) if e == "h" else 0
            tent(m, (u, mid), (u, a), half + .35, walls + .05, ridge, cover, hip)
            if e == "g":
                gable_top(m, Frame((u, a, 0), (0, -1 if a == v0 else 1, 0)), half, walls, ridge, finish)
            if e == "x":
                shut(Frame((u, a, 0), (0, -1 if a == v0 else 1, 0)), half, walls, ridge)
    for g, walls, ridge in blocks:
        if ridge:
            x0, y0, x1, y1 = g.bounds
            LV.roof(m, g, [(min(x1 - x0, y1 - y0) / 2 - .1, ridge)], walls)
        else:
            LV.flat(m, g, walls)
    for u, v, r, walls, tip in rounds:
        m.lathe((u, v, 0), [(r, FOOT), (r, walls - .5), (r + .35, walls - .2), (r + .35, walls)], 14, finish)
        m.lathe((u, v, 0), [(r + .4, walls), (.1, tip)], 14, cover)
        for k in range(10):
            a = 2 * math.pi * k / 10
            d = np.array([math.cos(a), math.sin(a), 0])
            q = round_top(min(1.3, r * .3), walls * .4, 0, walls * .38, 3) if style["arch"] else pointed(min(1.4, r * .3), walls * .3, walls * .42, 0, walls * .38, 3)
            m.relief(Frame(np.array([u, v, 0]) + d * r * .985, d), q, 0, .06, GLASS, sides=False)
    for q in towers:
        if q[0] == "drawn":
            called(q[4])(m, *q[1:4])
        elif q[0] == "gothic":
            steeple(m, *q[1:6], style["arch"], *q[6:8], FOOT, *q[9:])
        else:
            campanile(m, *q[:7], finish=q[7] if len(q) > 7 else finish, cover=q[8] if len(q) > 8 else cover, arch=style["arch"], **(q[9] if len(q) > 9 else {}))
    for q in domes:
        dome(m, *q[:7], **(q[7] if len(q) > 7 else {}))
    # The front.
    if found:
        s, at = found[0][0], found[0][1]
        v0, v1 = min(f[2][0] for f in found), max(f[2][1] for f in found)
        n = next(q for q in naves if "f" in q[6:8] and at in q[:2])
        F = Frame((at, (v0 + v1) / 2, 0), (s, 0, 0))
        (called(face) or plain)(m, F, (v1 - v0) / 2, n[4], n[5], style, finish)
    # What is drawn alone may reach over the street: of that, only the survey's plan and what with_front finds are solid.
    out = whole if alone is None else shapely.union_all([whole, alone.intersection(shapely.union_all(list(plans.values())).buffer(.05))]).buffer(.05).buffer(-.05)
    out = shapely.union_all([out, *[g.buffer(.02) for g, *_ in high]])                                 # a hall may reach a little beyond the survey's plan
    if extra:
        off = called(extra)(m)
        if off is not None:
            out = PA.less(out, [off])
    return with_front(m, out, shapely.union_all(list(plans.values())))


def with_front(m, plan, survey, z=1.3137):
    """The plan nobody walks through, with what `face` and `extra` drew outside it: whatever a cut at the height of a chest shows closed, from the wall of a front to the pillars of its porch."""
    p = np.concatenate(m.p)
    p = p[(p[..., 2].min(axis=1) < z) & (p[..., 2].max(axis=1) > z)]
    if not len(p):
        return plan
    q, found = np.roll(p, -1, axis=1), []
    cut = (p[..., 2] - z) * (q[..., 2] - z) < 0
    two = cut.sum(axis=1) == 2
    t = (z - p[two][cut[two]][:, 2]) / (q[two][cut[two]][:, 2] - p[two][cut[two]][:, 2])
    ends = (p[two][cut[two]] + (q[two][cut[two]] - p[two][cut[two]]) * t[:, None])[:, :2].reshape(-1, 2, 2)
    ends = ends[np.hypot(*(ends[:, 1] - ends[:, 0]).T) > .01]
    lines = shapely.linestrings(ends)
    lines = lines[~shapely.contains_properly(plan.buffer(-.1), lines)]
    drawn = shapely.union_all([*shapely.buffer(lines, .03, quad_segs=1), plan.exterior.buffer(.03) if plan.geom_type == "Polygon" else plan.boundary.buffer(.03)])
    for g in shapely.get_parts(drawn):
        found.append(g.convex_hull if g.convex_hull.area < 4 else Polygon(g.exterior))                      # a pillar whose back is not drawn
    solid = shapely.union_all(found)
    inside = shapely.union_all([Polygon(r) for g in shapely.get_parts(plan) for r in g.interiors])
    more = [g for g in shapely.get_parts(solid.difference(plan.buffer(.3, join_style="mitre")).difference(inside)) if g.area > .05]
    if not more:
        return shapely.set_precision(plan.simplify(.04).buffer(0), .01)
    more = shapely.union_all(more).buffer(.32, join_style="mitre").intersection(solid)
    return shapely.set_precision(shapely.union_all([plan, more]).simplify(.04).buffer(0), .01)


# --- Fronts and other parts that only one of them has ---------------------------------------------------------------------------------------------------------------------------

def bare(m, F, w, high, ridge, st, finish, z=0):
    """What shows above a porch, or behind a front that is no wider than its orders."""
    m.relief(F, box(-w, FOOT, w, high), z - .4, z, finish)
    gable_top(m, F, w, high, ridge, finish, z)


def orders(levels, top, **how):
    def draw(m, F, w, high, ridge, st, finish):
        bare(m, F, w, high, ridge, st, finish, -1.1)
        storeys(m, F, levels, top, finish, **how)
    return draw


def front(**how):
    return lambda m, F, w, high, ridge, st, finish: plain(m, F, w, high, ridge, st, finish, **how)


def trinite(m):
    """Ballu's front of 1867 above the square: a porch of three arches, a loggia, a rose, and the bell tower of 63 m."""
    F = Frame((46.4, .5, 0), (1, 0, 0))
    holes = [round_top(5.0, 9.6, x, 1.2, 8) for x in (-8.6, 0, 8.6)]
    for q in holes:
        m.relief(F, q.buffer(.7).difference(q).intersection(box(-99, 5, 99, 99)), 0, .35)
        m.relief(F, q, -4.6, -4.5, WOOD, sides=False)
    wall(m, F, 0, box(-16.4, FOOT, 16.4, 13.0), holes, 4.5)
    for x in (-13.0, -4.3, 4.3, 13.0):
        for e in (-.6, .6):
            m.block(F, x + e - .5, x + e + .5, FOOT, 1.6, 0, 1.3)
            column(m, F.at([x + e, 1.6], .75), .38, 9.6)
        m.block(F, x - 1.2, x + 1.2, 11.2, 12.4, 0, 1.3)
        m.statue(F, x, 13.6, .5, 2.6)
    m.ledge(F, -16.4, 16.4, 12.2, .9, .2, 1.2)
    steps(m, F, -15.0, 15.0, 3.8, .2, 0, 1.2, 7)
    TW.floor(m, box(31.6, -16.0, 46.4, 17.0), 13.0, 13.2, STONE)
    G = Frame((44.6, .5, 0), (1, 0, 0))
    row = [round_top(1.5, 5.0, x, 15.2, 5) for x in np.linspace(-12.6, 12.6, 9)]
    for q in row:
        m.relief(G, q, -.6, -.58, GLASS, sides=False)
        m.relief(G, q.buffer(.25).difference(q), 0, .2)
    eye = disc(0, 25.6, 3.3, 8)
    m.relief(G, eye, -.6, -.58, GLASS, sides=False)
    m.relief(G, eye.difference(rose(0, 25.6, 3.2, 12)), -.58, -.3)
    m.relief(G, disc(0, 25.6, 3.8, 8).difference(eye), 0, .35)
    shape = box(-15.6, 13, 15.6, 22.4).union(box(-6.2, 13, 6.2, 31.4))
    wall(m, G, 0, shape, [*row, eye], .6)
    m.ledge(G, -15.6, 15.6, 21.8, .7, 0, .6)
    m.ledge(G, -6.2, 6.2, 30.7, .8, 0, .7)
    m.rail(G, -15.6, 15.6, 22.6, 1.2, .1, step=1.3)
    for s in (-1, 1):
        side_ = Frame((37.8, .5 + s * 15.6, 0), (0, s, 0))
        wall(m, side_, 0, box(-6.8, 13, 6.8, 22.4), [], .5)
        side_ = Frame((37.0, .5 + s * 16.4, 0), (0, s, 0))                                                  # carriages stopped under the porch
        q = round_top(4.8, 9.4, 0, 1.2, 8)
        m.relief(side_, q, -1.0, -.95, WOOD, sides=False)
        m.relief(side_, q.buffer(.6).difference(q).intersection(box(-99, 5, 99, 99)), 0, .3)
        wall(m, side_, 0, box(-5.4, FOOT, 5.4, 13.0), [q], .9)
        m.ledge(side_, -5.4, 5.4, 12.2, .9, 0, .8)
        for e in (-1, 1):                                                                                   # the four turrets
            u, v = 38.0 + e * 5.0, .5 + s * 13.2
            m.lathe((u, v, 0), [(1.7, 22.4), (1.7, 29.0), (2.1, 29.3), (2.1, 29.7), (1.6, 30.2), (1.5, 33.6), (1.8, 33.8), (1.5, 35.4), (.4, 37.2), (0, 39.4)], 8, STONE, True, math.pi / 8)
            for k in range(4):
                a = k * math.pi / 2
                d = np.array([math.cos(a), math.sin(a), 0])
                m.relief(Frame(np.array([u, v, 0]) + d * 1.6, d), round_top(1.0, 4.4, 0, 23.6, 4), 0, .06, DARK, sides=False)
    TW.floor(m, box(31.0, -15.0, 44.6, 16.0), 22.3, 22.5, LEAD)
    for k, d in enumerate(((1, 0), (0, 1), (-1, 0), (0, -1))):
        T = Frame((38.4 + d[0] * 5.6, .5 + d[1] * 5.6, 0), (*d, 0))
        q = [round_top(1.9, 8.0, x, 36.6, 5) for x in (-2.6, 0, 2.6)]
        for g in q:
            m.relief(T, g, -.7, -.65, DARK, sides=False)
        wall(m, T, 0, box(-5.6, 22, 5.6, 48.6), q, .7)
        station_clock(m, 0, 33.6, .1, 1.5, T)
        for e in (-1, 1):
            m.block(T, e * 5.0 - .6, e * 5.0 + .6, 22, 47.6, 0, .4)
        for y in (31.2, 35.6, 47.8):
            m.ledge(T, -5.8, 5.8, y, .7, 0, .6)
        m.rail(T, -5.8, 5.8, 48.8, 1.2, .3, step=1.2)
    m.lathe((38.4, .5, 0), [(4.4, 48.6), (4.4, 49.6), (4.0, 49.7), (4.0, 56.0), (4.6, 56.5), (4.6, 57.1), (4.1, 57.4), (3.9, 59.2), (3.0, 61.4), (1.5, 62.8), (1.2, 63.0), (1.2, 65.6), (1.5, 65.8), (.9, 67.2), (0, 68.4)], 8, STONE, True, math.pi / 8)
    TW.floor(m, box(32.6, -5.2, 44.1, 6.2), 48.5, 48.7, LEAD)
    for k in range(8):
        a = k * math.pi / 4
        d = np.array([math.cos(a), math.sin(a), 0])
        m.relief(Frame(np.array([38.4, .5, 0]) + d * 3.72, d), round_top(1.5, 5.0, 0, 50.2, 5), 0, .1, DARK, sides=False)
    cross_on(m, 38.4, .5, 68.2, 3.0)


def vincent_paul(m):
    """Hittorff, 1844: a temple with twelve columns between two square towers, above two ramps."""
    porch = temple(m, (-31.0, 0.0), -1, 10.6, 11.6, 6, 1.6, 10.6, 18.6, .62, rows=2, beam=2.2, door=(3.4, 7.2))
    F = Frame((-31.0, 0, 0), (-1, 0, 0))
    m.relief(F, box(-11.4, 14.0, 11.4, 27.4), -.6, 0)                        # the attic between the towers
    m.ledge(F, -11.4, 11.4, 25.8, .7, 0, .6)
    m.rail(F, -11.4, 11.4, 27.4, 1.2, 0, step=1.2)
    for x in (-8.4, -2.8, 2.8, 8.4):
        m.statue(F, x, 27.4, .2, 3.4)
    for s in (-1, 1):
        for x in (-7.2, -2.4, 2.4, 7.2):
            m.relief(F, round_top(1.7, 4.2, x, 20.4), 0, .06, GLASS, sides=False)
        for k, d in enumerate(((1, 0), (0, 1), (-1, 0), (0, -1))):
            T = Frame((-27.6 + d[0] * 3.4, s * 14.7 + d[1] * 3.4, 0), (*d, 0))
            q = [round_top(1.3, 5.4, x, 33.0, 4) for x in (-1.3, 1.3)]
            for g in q:
                m.relief(T, g, -.5, -.45, DARK, sides=False)
            wall(m, T, 0, box(-3.4, FOOT, 3.4, 41.0), q, .5)
            if d[0] < 0:
                station_clock(m, 0, 29.6, .05, 1.4, T)
                m.relief(T, round_top(1.8, 4.0, 0, 9.0), 0, .06, GLASS, sides=False)
            for e in (-1, 1):
                for y0, y1 in ((FOOT, 25.4), (32.0, 39.4)):
                    m.block(T, e * 2.9 - .5, e * 2.9 + .5, y0, y1, 0, .3)
            for y in (15.4, 25.8, 31.2, 39.8):
                m.ledge(T, -3.5, 3.5, y, .7, 0, .55)
            m.rail(T, -3.5, 3.5, 41.0, 1.1, .2, step=1.1)
        TW.floor(m, box(-31.0, s * 14.7 - 3.4, -24.2, s * 14.7 + 3.4), 40.8, 41.0, LEAD)
    return porch


def augustin(m):
    """Baltard, 1868: stone around an iron frame. Three arches below, Christ and the twelve apostles above them, a rose, and the dome where the boulevard ends."""
    F = Frame((-47.6, 0, 0), (-1, 0, 0))
    holes = [round_top(3.4, 8.0, x, .8, 7) for x in (-5.4, 0, 5.4)]
    for q in holes:
        m.relief(F, q, -1.6, -1.55, WOOD, sides=False)
        m.relief(F, q.buffer(.5).difference(q).intersection(box(-99, 4, 99, 99)), 0, .3)
    r = 4.4
    eye = disc(0, 20.6, r, 10)
    m.relief(F, eye, -.9, -.88, GLASS, sides=False)
    m.relief(F, eye.difference(rose(0, 20.6, r * .98, 12)), -.88, -.5)
    m.relief(F, disc(0, 20.6, r + .5, 10).difference(eye), 0, .4)
    wall(m, F, 0, box(-9.6, FOOT, 9.6, 28.0).union(Polygon([(-9.6, 27.9), (9.6, 27.9), (0, 35.6)])), [*holes, eye], 1.5)
    steps(m, F, -8.6, 8.6, 2.6, .1, 0, .8, 5)
    m.ledge(F, -9.6, 9.6, 9.6, .5, 0, .6)
    for i, x in enumerate(np.linspace(-8.2, 8.2, 13)):
        m.saint(F, x, 10.4, .45, 2.9, i, i == 6)
    m.block(F, -9.6, 9.6, 13.7, 14.2, 0, .8)
    m.ledge(F, -9.6, 9.6, 14.2, .7, .2, .7)
    m.ledge(F, -9.6, 9.6, 27.2, .7, 0, .6)
    pediment(m, F, 0, 27.9, 10.0, 7.9, .3)
    for s in (-1, 1):
        x = s * 10.3
        m.block(F, x - 1.2, x + 1.2, FOOT, 29.0, -2.0, .8)
        m.pinnacle(F.at([x, 29.0], -.6), 2.2, 9.0)
    for u in (3.5, 31.3):                                                    # the four turrets around the dome
        for v in (-14.0, 14.0):
            m.lathe((u, v, 0), [(3.2, FOOT), (3.2, 30.0), (3.6, 30.4), (3.6, 31.0), (3.0, 31.2), (3.0, 38.4), (3.4, 38.8), (3.4, 39.4)], 8, STONE, True, math.pi / 8)
            m.lathe((u, v, 0), [(3.3, 39.4), (3.0, 41.6), (2.1, 43.6), (.9, 44.8), (.9, 46.6), (1.1, 46.8), (0, 49.0)], 8, SLATE, True, math.pi / 8)
            for k in range(8):
                a = k * math.pi / 4
                d = np.array([math.cos(a), math.sin(a), 0])
                T = Frame(np.array([u, v, 0]) + d * 3.0 * math.cos(math.pi / 8), d)
                m.relief(T, round_top(1.2, 5.4, 0, 32.2, 4), -.1, .06, DARK, sides=False)
                m.relief(T, round_top(1.0, 4.2, 0, 8.0, 4), 0, .06 if k % 2 else .05, GLASS, sides=False)


def val_de_grace(m):
    """Mansart and Le Muet, 1645 to 1667, for the birth of Louis XIV: the richest dome of its time, with statues and flaming vases around its drum."""
    for k in range(16):
        a = 2 * math.pi * (k + .5) / 16
        d = np.array([math.cos(a), math.sin(a), 0])
        F = Frame(np.array([5.0, 3.7, 0]) + d * 9.9, d)
        m.block(F, -.75, .75, 29.4, 40.2, -1.6, .3)
        column(m, F.at([0, 30.4], .55), .42, 8.2)
        m.block(F, -.85, .85, 39.4, 40.4, -1.8, 1.2)
        q = Polygon([(-1.9, 40.4), (.9, 40.4), (.9, 41.2), (-.4, 43.2), (-1.9, 46.0)])
        m.relief(Frame(F.at([0, 0], 0), np.array([-d[1], d[0], 0])), q if (Frame(F.o, np.array([-d[1], d[0], 0])).r @ d) > 0 else shapely.affinity.scale(q, -1, 1, origin=(0, 0)), -.4, .4, back=True)
        m.lathe(F.at([0, 40.4], .5), [(.35, 0), (.5, .7), (.3, 1.2), (.45, 1.5), (0, 2.6)], 6)
    for u in (-6.0, 16.0):                                                   # little towers in the corners
        for v in (-7.4, 14.8):
            m.lathe((u, v, 0), [(2.0, 26.0), (2.0, 32.0), (2.4, 32.3), (2.4, 32.7), (2.0, 33.4), (1.4, 34.8), (.5, 35.6), (.5, 36.4), (0, 37.4)], 8, STONE, True, math.pi / 8)
            for k in range(4):
                a = k * math.pi / 2
                d = np.array([math.cos(a), math.sin(a), 0])
                m.relief(Frame(np.array([u, v, 0]) + d * 1.88, d), round_top(1.0, 3.6, 0, 27.4, 4), 0, .06, DARK, sides=False)
    return temple(m, (-35.0, 4.5), -1, 5.6, 4.6, 4, 1.8, 9.2, 16.2, .5, beam=2.0, back=False, low=-1.2)


def philippe(m):
    """Chalgrin, 1784: Doric columns before a barrel vault."""
    return temple(m, (31.4, 5.0), 1, 9.0, 5.4, 4, 1.2, 9.4, 16.8, .7, beam=2.0, door=(2.8, 6.0))


def gros_caillou(m):
    """Godde, 1829: four Tuscan columns on Rue Saint-Dominique."""
    return temple(m, (-22.4, 0.0), -1, 6.4, 4.6, 4, 1.0, 9.0, 15.4, .56, beam=1.8, door=(2.4, 5.2))


def marie(m):
    """The little temple of 1829 on the village square of the Batignolles, white between plane trees."""
    return temple(m, (24.0, 0.0), 1, 7.0, 3.6, 4, 1.0, 8.2, 14.8, .55, beam=1.8, door=(2.4, 5.0))


def villette_porch(m):
    return temple(m, (22.6, 0.0), 1, 6.4, 4.0, 4, 1.2, 8.0, 14.6, .5, beam=1.6, door=(2.4, 5.0))


def etienne(m):
    """The front of 1610 to 1622 before Sainte Geneviève's: a temple front, a curved pediment around a rose above it, and a steep gable on top."""
    F = Frame((-35.4, -1.0, 0), (-1, 0, 0))
    hole = leaves(m, F, 2.8, 6.2, 0, 1.2, .5, 1.0, True)
    wall(m, F, .5, box(-9.6, FOOT, 9.6, 14.6), [hole], 1.0)
    steps(m, F, -4.0, 4.0, 3.4, .6, 0, 1.2, 7)
    for s in (-1, 1):
        for x in (2.7, 5.0):
            for y in np.arange(1.2, 9.4, 1.35):                                                       # banded columns
                m.lathe(F.at([s * x, y], 1.0), [(.5, 0), (.5, .75), (.42, .8), (.42, 1.35)], 10)
        m.relief(F, round_top(1.3, 3.0, s * 7.6, 4.2, 4), .5, .54, DARK, sides=False)
        m.statue(F, s * 7.6, 4.3, .8, 2.5)
        m.relief(F, round_top(1.5, 3.4, s * 12.8, 6.0, 4), .3, .36, GLASS, sides=False)
        m.relief(F, Polygon([(s * 9.6, FOOT), (s * 15.4, FOOT), (s * 15.4, 12.0), (s * 9.6, 18.0)]).buffer(0), -.6, .3)
    m.block(F, -6.2, 6.2, 9.4, 11.0, .4, 1.9)
    pediment(m, F, 0, 11.0, 6.5, 3.4, 1.5)
    eye = disc(0, 20.4, 2.4, 8)
    m.relief(F, eye, -.6, -.58, GLASS, sides=False)
    m.relief(F, eye.difference(rose(0, 20.4, 2.3, 10)), -.58, -.3)
    wall(m, F, .2, box(-7.4, 14, 7.4, 25.0), [eye], .8)
    m.ledge(F, -9.6, 9.6, 14.6, .7, .3, .7)
    t = np.linspace(math.pi, 0, 15)
    arc = Polygon([(5.8 * math.cos(k), 18.2 + 6.4 * math.sin(k)) for k in t])
    m.relief(F, arc.difference(arc.buffer(-.7)).difference(box(-5, 18, 5, 18.8)), .2, 1.1)
    m.ledge(F, -7.4, 7.4, 24.9, .6, .2, .5)
    high = Polygon([(-6.6, 25.2), (6.6, 25.2), (0, 37.0)])
    oval = shapely.affinity.scale(disc(0, 29.2, 1.0, 6), 1, 1.5)
    m.relief(F, oval, -.3, -.28, GLASS, sides=False)
    m.relief(F, high.difference(oval), -.5, .1, back=True)
    m.relief(F, high.difference(high.buffer(-.6, join_style="mitre")), .1, .6)
    for s in (-1, 1):
        m.lathe(F.at([s * 6.8, 25.4], -.2), [(.8, 0), (.8, 3.0), (1.0, 3.2), (.5, 4.0), (0, 6.4)], 8)


def porches(m, F, doors, half, high, out, luck=0, finish=STONE, rail_=True):
    """The three carved porches of a Gothic front, before its wall: doors (x, width, where the arch begins, its top, the top of its gable), between piers with saints and pinnacles."""
    holes = [portal(m, F, x, w, spring, top, out, 4 if w > 5 else 3, luck + k * 5, spring * .72) for k, (x, w, spring, top, _) in enumerate(doors)]
    wall(m, F, out, box(-half, FOOT, half, high), holes, .3, finish)
    for e in (-1, 1):
        G = Frame(F.at([e * half, 0], 0) * [1, 1, 0], F.r * e)
        m.block(G, *((-out, 0.0) if G.r @ F.n < 0 else (0.0, out)), FOOT, high, -.3, 0, finish)
    m.block(F, -half, half, high - .1, high, 0, out, finish)
    m.ledge(F, -half, half, high - .55, .55, out, .3, finish)
    if rail_:
        m.rail(F, -half, half, high, 1.2, out - .25, .2, .7)
    for x, w, spring, top, tip in doors:
        b, foot = w / 2 + .75, spring + (top - spring) * .42
        gable(m, F, x, foot, b, tip - foot, out + .28, .5, w * .13, .75, .62)
        r = w * .15
        y = foot + (tip - foot) * .52
        m.relief(F, disc(x, y, r + .22, 6).difference(disc(x, y, r, 6)), out - .25, out + .32, finish)
        m.relief(F, disc(x, y, r, 6).difference(shapely.union_all([disc(x + r * .5 * math.cos(a), y + r * .5 * math.sin(a), r * .44, 4) for a in np.arange(3) * 2.094 + math.pi / 2])), out - .1, out + .2, finish)
    xs = [-half + .7, half - .7] + [(p[0] + p[1] / 2 + q[0] - q[1] / 2) / 2 for p, q in zip(doors[:-1], doors[1:])]
    for k, x in enumerate(xs):
        m.block(F, x - .62, x + .62, FOOT, high * .78, out - .1, out + .75, finish)
        m.pinnacle(F.at([x, high * .78], out + .32), 1.15, high * .55, finish)
        m.relief(F, pointed(.95, 2.3, 3.2, x, high * .36, 4), out + .75, out + .80, DARK, sides=False)
        m.saint(F, x, high * .36 + .05, out + .86, 2.5, luck + k * 3 + 2, finish)
        m.block(F, x - .5, x + .5, high * .36 - .35, high * .36, out + .7, out + 1.15, finish)


def clotilde(m):
    F = Frame((-43.7, .6, 0), (-1, 0, 0))
    porches(m, F, [(-9.0, 5.0, 5.6, 9.4, 14.2), (0.0, 6.8, 6.4, 11.4, 18.2), (9.0, 5.0, 5.6, 9.4, 14.2)], 13.6, 11.0, 2.6, 3)
    steps(m, F.moved(z=2.6), -13.6, 13.6, 2.6, 0, -.2, .0, 5)


def american(m):
    """Street, 1886: early English Gothic for the Americans of Paris. The tower came in 1906; it is one of the tallest in France."""
    F = Frame((21.8, -2.0, 0), (1, 0, 0))
    holes = [leaves(m, F, 2.2, 4.6, 0, 0, 0, .8, False)]
    wall(m, F, 0, box(-4.0, FOOT, 4.0, 8.6), holes, .6)


def chaillot(m):
    """Bois, 1938: Romano-Byzantine in stone over concrete, with Bouchard's reliefs of Saint Peter across the front and a tower of 65 m."""
    F = Frame((5.0, -21.6, 0), (.132, -1, 0) / np.hypot(.132, 1))
    holes = [round_top(3.6, 8.4, x, 1.6, 7) for x in (-5.6, 0, 5.6)]
    for q in holes:
        m.relief(F, q, .05, .1, WOOD, sides=False)
        for k in (.0, .7):
            m.relief(F, q.buffer(.7 + k).difference(q.buffer(k)).intersection(box(-99, 1.6, 99, 99)), .5, .75 + (.15 if k else 0), CONCRETE)
    wall(m, F, .6, box(-11.4, FOOT, 11.4, 24.0), holes, .7, TRAVERTINE)
    steps(m, F, -9.4, 9.4, 4.8, .6, 0, 1.6, 9)
    rng = np.random.default_rng(5)
    for row, y in enumerate((11.6, 14.4, 17.2)):                                                       # rows of figures
        m.block(F, -10.4, 10.4, y - .25, y, .6, .95, TRAVERTINE)
        for x in np.arange(-9.8, 10.0, 1.15):
            m.statue(F, x + rng.uniform(-.2, .2), y, .6, 2.1 + rng.uniform(-.2, .2), TRAVERTINE)
    m.ledge(F, -11.6, 11.6, 23.0, 1.0, .6, .5, TRAVERTINE)


def odile(m):
    """Barge, 1946: three flat domes of copper behind the highest bell tower of the city, 72 m."""
    u, v = -28.3, 5.0
    m.lathe((u, v, 0), [(3.0, FOOT), (3.0, 20.0), (2.7, 20.6), (2.5, 52.0), (2.9, 52.4), (2.9, 53.2), (2.3, 53.4), (2.3, 61.0), (2.7, 61.4), (2.7, 62.0), (2.0, 62.4), (1.6, 66.0), (.3, 71.0), (0, 72.0)], 8, BRICK, True, math.pi / 8)
    for k in range(8):
        a = k * math.pi / 4
        d = np.array([math.cos(a), math.sin(a), 0])
        F = Frame(np.array([u, v, 0]) + d * 2.4, d)
        for y, h in ((54.0, 6.2), (40.0, 8.0), (28.0, 8.0)):
            m.relief(F, round_top(.8, h, 0, y, 3), -.1, .06, DARK, sides=False)
        m.block(Frame(np.array([u, v, 0]) + np.array([math.cos(a + math.pi / 8), math.sin(a + math.pi / 8), 0]) * 2.6, (math.cos(a + math.pi / 8), math.sin(a + math.pi / 8), 0)), -.2, .2, 20.6, 52.4, -.4, .2, TRAVERTINE)
    F = Frame((-31.0, -4.6, 0), (-1, 0, 0))
    q = round_top(5.4, 10.4, 0, .6, 8)
    for k in (0, .8, 1.6):
        m.relief(F, q.buffer(.8 + k).difference(q.buffer(k)).intersection(box(-99, .6, 99, 99)), 0, .3 + k * .25, TRAVERTINE)
    m.relief(F, q, 0, .1, WOOD, sides=False)


def jean_montmartre(m):
    """Baudot, 1904: the first church of reinforced concrete, behind bricks and tiles; the neighbours call it Saint-Jean-des-Briques."""
    F = Frame((20.4, .6, 0), (1, 0, 0))
    q = round_top(5.6, 10.6, 0, 1.4, 8)
    m.relief(F, q, -1.0, -.95, WOOD, sides=False)
    big = round_top(7.2, 6.4, 0, 12.6, 8)
    m.relief(F, big, -.8, -.78, GLASS, sides=False)
    for x in np.arange(-2.8, 3.0, 1.4):
        m.block(F, x - .14, x + .14, 12.6, 15.4 + math.sqrt(max(12.9 - x * x, 0)), -.78, -.4, CONCRETE)
    for g in (q, big):
        m.relief(F, g.buffer(.5).difference(g), 0, .25, CONCRETE)
    wall(m, F, 0, box(-9.4, FOOT, 9.4, 20.0).union(Polygon([(-6.0, 19.9), (6.0, 19.9), (3.0, 23.0), (-3.0, 23.0)])), [q, big], .9, BRICK)
    m.ledge(F, -9.4, 9.4, 11.8, .5, 0, .4, CONCRETE)
    for s in (-1, 1):
        m.lathe(F.at([s * 7.9, 0], -.6), [(1.7, FOOT), (1.7, 23.4), (2.0, 23.8), (2.0, 24.4), (1.7, 24.6), (1.7, 27.2), (2.0, 27.5), (.9, 29.8), (0, 32.6)], 8, BRICK, True, math.pi / 8)
        for y in (6.0, 13.0, 25.0):
            m.lathe(F.at([s * 7.9, y], -.6), [(1.72, 0), (1.78, .1), (1.78, .5), (1.72, .6)], 8, CONCRETE, True, math.pi / 8)
    m.lathe(F.at([0, 22.8], -.6), [(1.2, 0), (1.2, 2.2), (1.5, 2.5), (.8, 3.4), (0, 5.0)], 8, CONCRETE, True, math.pi / 8)


def raised(sizes, by):
    """The same church with all heights counted from another level."""
    up = lambda t, *at: tuple(q + by if i in at else q for i, q in enumerate(t))
    out = dict(sizes)
    out["naves"] = [up(q, 4, 5) for q in sizes["naves"]]
    out["arms"] = [up(q, 4, 5) for q in sizes.get("arms", ())]
    out["low"] = [(w, a + by, r and r + by, *own) for w, a, r, *own in sizes["low"]]
    out["towers"] = [q if q[0] == "drawn" else up(q, 4, 5, 7) if q[0] == "gothic" else up(q, 3, 4, 6) for q in sizes.get("towers", ())]
    out["domes"] = [(*up(q[:7], 4, 5, 6), *q[7:]) if q[3] < 0 else (*up(q[:7], 3, 4, 5, 6), *q[7:]) for q in sizes.get("domes", ())]
    out["rounds"] = [up(q, 3, 4) for q in sizes.get("rounds", ())]
    out["blocks"] = [(g, a + by, r and r + by) for g, a, r in sizes.get("blocks", ())]
    return out


# --- The sizes --------------------------------------------------------------------------------------------------------------------------------------------------

G, R, C, M = GOTHIC, ROMAN, CLASSIC, MODERN
SIZES = {
    "roch": dict(naves=[(-12.0, 56.6, .4, 7.4, 21.4, 31.0, "a", "f")], arms=[(14.0, 6.2, -18.0, 18.6, 21.4, 30.0, "h", "h")], low=[(box(-80, -40, -45.5, 40), 14.0, None), (None, 13.0, 16.4)], style=C, body=box(-100, -60, 56.0, 60),
        domes=[(-33.0, 1.4, 11.4, 13.0, 19.4, 31.0, 35.0, dict(bays=12))], face=orders([(12.4, 1.6, 14.6), (7.8, 14.6, 24.6)], 28.8, stairs=.0, mids=["door", "eye"], ends="figures", scrolls=False, leaf=25, fluted=False, orders_=("doric", "corinthian")), aisle_doors=False),
    "nicolas_champs": dict(naves=[(-40.0, 24.0, .6, 5.4, 19.2, 26.4, "f", "a"), (-40.0, 24.0, 11.7, 5.9, 11.6, 15.2, "x", "x"), (-39.0, 24.0, -11.3, 6.1, 11.6, 15.6, "x", "x")], low=[(None, 11.6, 17.4)], front=-1, style=dict(G, high=(2.5, 5.8), low=(3.4, 7.4), bars="flames", tips=3.0, over=12.4),
        body=Polygon([(-42.4, 20.0), (-37.4, -16.0), (-37.4, -30.0), (60, -30), (60, 30), (-43.0, 30)]), towers=[("drawn", -34.4, -10.0, 3.5, "nicolas_tower")], face="nicolas_champs", aisle_doors=False),
    "trinite": dict(naves=[(-40.4, 32.0, .5, 12.6, 22.2, 31.2, "h", "g")], low=[(box(-60, -30, -22, 30), 22.0, None), (None, 11.8, 13.6)], style=C, body=box(-60, -30, 32.0, 30), extra=trinite, aisle_doors=False),
    "vincent_paul": dict(naves=[(-31.0, 37.0, 0.0, 12.2, 25.4, 30.2, "f", "g")], low=[(box(36.5, -30, 60, 30), 14.6, 17.6), (None, 14.8, 16.4)], front=-1, style=C, face=bare, extra=vincent_paul, aisle_doors=False,
        body=box(-31.0, -30, 60, 30), blocks=[(box(-31.0, s * 14.7 - 3.4, -24.2, s * 14.7 + 3.4), 40.8, None) for s in (-1, 1)]),
    "gervais": dict(naves=[(-14.4, 38.4, 2.4, 5.8, 25.6, 37.6, "a", "f")], arms=[(6.0, 4.6, -18.8, 20.0, 25.6, 36.6, "g", "g")], low=[(None, 12.4, 16.4)], style=G, body=box(-80, -40, 37.6, 40),
        towers=[(-3.4, -8.2, 3.7, 50.0, 56.0, "tent", 41.0, STONE, LEAD, dict(bells=(2, 6.4)))], face=orders([(12.2, .9, 14.2), (12.2, 14.2, 25.6), (6.4, 25.6, 36.6)], 40.4, curved=True, hoods={0: "gable"}, ends="figures", scrolls=False, leaf=CLAY), aisle_doors=False),
    "xavier": dict(naves=[(-24.6, 43.0, -.4, 8.8, 24.0, 28.0, "g", "f"), (-39.4, -24.6, -.4, 8.4, 16.4, 19.6, "h", "g")], arms=[(.6, 8.6, -15.8, 15.6, 24.0, 28.0, "h", "h")], low=[(box(-80, -30, -40, 30), 9.0, 11.6), (None, 13.4, 15.0)], style=dict(C, low=(2.2, 6.4), high=(2.4, 6.0)),
        body=box(-80, -30, 43.0, 30), towers=[("drawn", 40.7, s * 12.4 - .15, 3.1, "nothing_more") for s in (-1, 1)], face="xavier", aisle_doors=False),
    "clotilde": dict(naves=[(-43.6, 25.4, .4, 6.0, 26.0, 36.0, "f", "a")], arms=[(3.3, 5.0, -18.4, 18.8, 26.0, 35.6, "g", "g")], low=[(None, 13.4, 16.4)], front=-1, style=G,
        towers=[("gothic", -39.4, s * 9.4 + .6, 4.0, 34.6, 69.0, STONE, 21.6, None, (2, 9.4), 8.4, 7) for s in (-1, 1)], face=front(door=(3.4, 7.4)), extra=clotilde),
    "augustin": dict(naves=[(-45.4, 4.0, 0.0, 9.0, 28.6, 35.0, "g", "g"), (30.0, 32.0, 0.0, 10.0, 27.4, 33.0, "g", "a")], low=[(None, 17.6, None)], front=-1, style=C, extra=augustin, body=box(-45.4, -60, 80, 60), aisle_doors=False,
        domes=[(17.4, 0.0, 14.2, -2.0, 33.0, 34.0, 34.0, dict(bays=1, ribs=False, sides=16, finish=STONE)), (17.4, 0.0, 12.6, 33.0, 45.4, 59.6, 74.0, dict(bays=16, sides=16, lamp=.24))]),
    "jeanne_arc": dict(naves=[(2.4, 25.4, -4.4, 9.4, 15.0, 19.6, "g", "x"), (-40.4, 2.4, -5.0, 11.2, 15.0, 17.4, "g", "g")], low=[(box(-20, 8, -.6, 40), 15.4, None), (box(-60, -30, 2, 7), 14.6, None), (None, 8.4, 12.0)], style=M, finish=CONCRETE, body=box(-60, -40, 25.4, 40), extra="jeanne_arc", aisle_doors=False,
        towers=[("drawn", 28.5, s * 8.6 - 4.6, 4.0, "nothing_more") for s in (-1, 1)], domes=[(13.2, -4.6, 7.0, 15.0, 21.0, 26.4, 30.0, dict(finish=CONCRETE, cover=CONCRETE, bays=8, sides=16))]),
    "etienne": dict(naves=[(-34.0, 17.6, -1.0, 6.0, 23.4, 33.6, "g", "a")], arms=[(-2.6, 4.0, -14.0, 11.6, 23.0, 32.6, "g", "g")], low=[(box(-60, 11.6, 27, 40), 5.4, None), (None, 11.8, 19.8)], front=-1, style=dict(G, arch=True),
        rounds=[(35.2, 0.0, 5.6, 12.8, 18.4)], towers=[(-23.0, 6.6, 2.7, 43.0, 55.0, "lantern", 34.0, STONE, SLATE, dict(bells=(1, 6.0)))], extra=etienne, body=box(-34.0, -60, 80, 60), aisle_doors=False),
    "philippe": dict(naves=[(-24.0, 31.4, 5.0, 8.4, 16.8, 22.0, "a", "f")], arms=[(-13.4, 6.8, -36.0, -8.0, 9.0, 13.4, "h", "x")], low=[(box(-60, -60, 60, -9.8), 8.6, None), (None, 12.0, 16.4)], style=C, face=bare, extra=philippe, body=box(-60, -60, 31.5, 60), aisle_doors=False),
    "val_de_grace": dict(naves=[(-34.6, -6.0, 4.4, 6.6, 22.6, 27.8, "f", "g")], low=[(box(-60, 11, -6, 60), 12.0, 15.0), (box(-60, -60, -6, -2), 14.6, None), (box(-6, 18.6, 40, 60), 15.0, 19.0), (box(-6, -60, 14, -10.8), 15.0, 20.0), (None, 16.0, 18.0)], front=-1, style=C,
        blocks=[(box(-7.0, -10.0, 17.6, 18.0), 26.4, 28.6)], domes=[(5.0, 3.7, 9.2, 26.4, 40.6, 52.4, 62.0, dict(bays=16, lamp=.2, sides=32))], rounds=[(25.4, 3.0, 5.4, 16.6, 22.6)],
        face=orders([(9.6, 1.8, 15.6), (6.8, 15.6, 26.0)], 30.6, stairs=.0), extra=val_de_grace, aisle_doors=False),
    "nd_champs": dict(naves=[(-40.4, 37.0, .2, 6.4, 19.4, 24.2, "f", "g")], arms=[(2.7, 5.8, -10.2, 11.0, 20.0, 24.6, "g", "g")], low=[(None, 10.2, 13.0)], front=-1, style=dict(R, low=(1.7, 4.4), high=(1.7, 4.8), arcade=True), towers=[("drawn", 21.9, -13.6, 4.0, "champs_tower")], face="nd_champs", body=box(-39.6, -30, 60, 30),
        aisle_doors=False),
    "laurent": dict(naves=[(-31.2, -15.0, 1.2, 4.8, 19.6, 26.2, "f", "g"), (-15.0, 20.4, 1.2, 4.8, 17.2, 22.4, "x", "a")], arms=[(3.0, 4.4, -13.0, 17.0, 17.2, 21.8, "g", "g")], low=[(None, 9.4, 11.4)], front=-1, style=dict(G, low=(3.2, 5.6), high=(2.8, 4.8), bars="flames", rail=1.1, tips=2.8, fly=(4.4, 12.4)),
        rounds=[(31.2, 1.6, 5.2, 11.4, 17.0)], towers=[("drawn", 9.0, 8.0, 3.0, "laurent_tower")], face="laurent", aisle_doors=False),
    "pierre_neuilly": dict(naves=[(-24.0, 35.0, .4, 6.0, 18.0, 22.6, "a", "g")], arms=[(-7.6, 5.2, -16.0, 17.2, 18.0, 22.6, "g", "g")], low=[(None, 10.4, 12.4)], rounds=[(-38.4, 1.0, 4.4, 8.4, 12.0)], finish=TRAVERTINE, style=dict(R, low=(1.6, 3.6), high=(1.6, 3.8), bars="lights"),
        towers=[("drawn", 39.6, -.1, 4.2, "neuilly")]),
    "grace_passy": dict(naves=[(-2.0, 35.4, 8.8, 7.6, 12.2, 18.4, "g", "n")], arms=[(-18.0, 4.2, -30.4, 13.4, 10.8, 14.2, "h", "h")], low=[(box(-80, -60, -7.5, 60), 7.4, 9.6), (box(-7.5, 16, 60, 60), 5.4, None), (box(-7.5, -1.6, 60, 1.3), 11.0, None), (box(26, -60, 60, 1.3), 9.8, None), (None, 5.4, None)], style=C, extra="grace_passy", alone="GRACE_", aisle_doors=False),
    "lorette": dict(naves=[(-29.6, 20.6, .2, 7.6, 17.0, 20.2, "f", "g")], low=[(box(20, -30, 60, 30), 11.6, 13.4), (None, 10.0, 13.0)], front=-1, style=C, face="nothing_more", extra="lorette", body=box(-29.6, -30, 60, 30), aisle_doors=False,
        towers=[("drawn", 24.8, .4, 4.1, "nothing_more")]),
    "pierre_chaillot": dict(naves=[], low=[(box(-60, -60, 30, -10.4), 20.6, None), (box(-9.6, -10.4, 11.6, 21.0), 27.6, None), (box(-17, 0, 60, 60), 17.0, None), (None, 12.6, None)], style=M, finish=TRAVERTINE, extra=chaillot, front=1,
        towers=[(-13.2, -19.4, 4.6, 60.0, 67.0, "tent", 47.0, TRAVERTINE, TRAVERTINE, dict(bells=(3, 9.0)))],
        domes=[(1.6, 9.4, 8.2, 27.6, 35.0, 44.0, 47.0, dict(sides=8, bays=8, ribs=False, finish=TRAVERTINE, cover=CONCRETE, lamp=.1)), *[(u, v, r, -2.0, w, t, t, dict(sides=8, bays=8, ribs=False, finish=TRAVERTINE, cover=CONCRETE, lamp=.06))
            for u, v, r, w, t in ((1.4, -5.4, 6.8, 22.6, 28.0), (-13.0, 9.2, 6.0, 23.0, 31.0), (18.6, 12.8, 6.6, 21.6, 27.0), (.8, 27.4, 6.8, 22.4, 27.4))]]),
    "ferdinand": dict(naves=[], low=[(box(-28, -9.6, 24, 11.4), 14.0, None), (None, 10.8, None)], style=dict(M, low=(1.2, 5.0)), finish=TRAVERTINE,
        domes=[(u, v, 6.2, 14.0, 15.6, 20.2, 20.2, dict(bays=12, lamp=.05, cover=LEAD, finish=TRAVERTINE)) for u, v in ((-9.6, -.4), (3.6, 1.0), (16.6, 2.4))], extra="ferdinand", alone="FERDINAND_"),
    "perpetuel": dict(naves=[(-26.0, 5.0, -2.0, 7.6, 21.4, 28.0, "f", "x"), (5.0, 22.0, -2.0, 7.6, 21.6, 28.2, "x", "g"), (22.0, 28.0, -2.0, 5.2, 18.4, 22.4, "x", "a")], arms=[(10.6, 5.2, -15.0, 13.4, 21.6, 28.2, "g", "g")], low=[(None, 11.8, 13.8)], front=-1, finish=ROCK, face="perpetuel", extra="perpetuel_porch", body=shapely.union_all([box(-29.2, -8.6, 60, 4.6), box(-31.2, -40, 60, -8.6), box(-31.2, 4.6, 60, 40)]).difference(box(-40, -5.0, -27, 1.0)), aisle_doors=False,
        style=dict(G, low=(2.4, 4.6), high=(3.4, 6.0), bars="ringed", tips=0, pitch=6.4)),
    "louis_ile": dict(naves=[(-26.6, 21.0, 1.4, 6.6, 23.4, 30.6, "g", "a")], arms=[(3.0, 5.4, -10.6, 14.6, 23.4, 30.6, "h", "h")], low=[(None, 11.8, 16.4)], front=-1, style=C, towers=[("drawn", -23.9, 12.8, 1.85, "nothing_more")], extra="louis_ile", aisle_doors=False),
    "bernard": dict(naves=[(-28.4, 13.0, .4, 5.6, 21.0, 28.2, "f", "a")], arms=[(2.0, 4.8, -13.6, 14.0, 21.0, 28.2, "g", "g")], low=[(None, 9.0, 11.6)], front=-1, style=dict(G, low=(2.8, 5.0), high=(3.0, 6.0), bars="flames", tips=2.6, fly=(4.4, 12.6), rail=.9, door=6.4), rounds=[(30.4, .4, 5.0, 9.4, 16.4)],
        body=box(-28.4, -30, 60, 30), face="bernard", aisle_doors=False),
    "jacques_montrouge": dict(naves=[], low=[(None, 6.8, None)], style=dict(M, pitch=1.55, butt=(.26, .45)), finish=CONCRETE, cover=LEAD, extra="jacques_montrouge", alone="MONTROUGE", aisle_doors=False),
    "merri": dict(naves=[(-16.0, 35.8, 2.0, 5.8, 20.4, 27.4, "a", "f")], arms=[(.8, 4.7, -10.6, 15.8, 20.4, 26.6, "g", "g")], low=[(None, 11.0, 12.4)], style=dict(G, low=(3.6, 6.6), high=(3.0, 5.6), bars="flames", rail=1.0, tips=2.6, fly=(4.6, 13.2)), towers=[("drawn", 30.6, 9.8, 3.7, "merri_tower")], face="merri",
        aisle_doors=False),
    "marguerite": dict(naves=[(-28.4, 0.0, -.6, 5.2, 8.6, 12.2, "h", "g"), (0.0, 24.6, 1.0, 5.4, 16.0, 22.0, "g", "g")], arms=[(13.0, 4.6, 5.0, 24.4, 8.8, 12.4, "x", "g", dict(C, ends="marguerite_ends")), (12.4, 4.8, -24.4, -4.0, 9.0, 13.4, "g", "x", dict(C, ends="marguerite_ends"))],
        low=[(None, 6.4, 8.6)], front=-1, style=C, towers=[("drawn", 11.5, -9.0, 3.1, "marguerite_tower")], extra="marguerite", alone="MARGUERITE", aisle_doors=False),
    "leon": dict(naves=[(-8.0, 25.2, .0, 8.6, 16.0, 23.0, "g", "g"), (-24.0, -16.6, .2, 7.4, 13.0, 16.4, "a", "g")], arms=[(-12.4, 5.0, -14.8, 15.0, 13.6, 18.4, "g", "g")], low=[(None, 7.6, 9.4)], style=dict(R, high=(2.9, 2.7), low=(1.1, 3.0)), finish=OCHRE, cover=TILE,
        domes=[(-12.4, .2, 5.4, 16.0, 18.6, 23.4, 24.4, dict(bays=12, lamp=.05, cover=VERDIGRIS, finish=OCHRE))], towers=[("drawn", 23.5, 0.0, 3.9, "nothing_more")], extra="leon", alone="LEON", aisle_doors=False),
    "american": dict(naves=[(-22.4, 21.8, 7.6, 5.8, 16.0, 23.6, "g", "f")], low=[(box(-60, 0, 60, 60), 8.8, 11.4), (None, 8.0, 11.0)], style=G, finish=TRAVERTINE, extra=american, towers=[("gothic", 17.6, -10.8, 4.2, 40.0, 84.0, STONE, 30.0, None, (2, 7.4))], face=front(door=(2.8, 5.6))),
    "michel_batignolles": dict(naves=[(-25.0, 16.6, 2.6, 6.2, 16.6, 20.8, "f", "a"), (-13.6, 14.6, 15.4, 5.4, 14.4, 18.4, "g", "g"), (-13.6, 14.0, -11.6, 5.0, 13.4, 17.0, "g", "g")], low=[(None, 13.0, None)], front=-1, finish=BRICK, cover=SLATE, face="michel", body=box(-24.6, -21, 60, 40), aisle_doors=False,
        style=dict(R, low=(1.2, 3.6), high=(1.2, 2.6), arcade=True), towers=[("drawn", -2.0, -22.0, 3.5, "michel_tower")]),
    "clichy": dict(naves=[(-24.1, 10.2, -5.3, 6.2, 18.8, 25.2, "g", "g"), (10.2, 30.0, -5.0, 5.0, 10.6, 14.4, "g", "a")], arms=[(4.6, 5.0, -19.4, 9.4, 15.0, 20.4, "g", "g"), (-9.4, 4.0, 6.0, 28.0, 8.6, 14.4, "x", "g")], low=[(None, 8.4, 11.0)], front=-1,
        towers=[(-9.4, 31.0, 3.0, 16.0, 25.0, "tent", 11.6, STONE, SLATE, dict(bells=(2, 2.8)))], extra="clichy", alone="CLICHY_", aisle_doors=False),
    "honore_nouvelle": dict(naves=[(-31.0, 28.4, -.0, 5.2, 14.3, 15.9, "a", "n")], low=[(box(-32, -5, -22, 40), 11.6, None), (box(-32, -40, -22, 5), 12.6, None), (None, 7.6, 9.4)], finish=OCHRE, cover=LEAD, extra="honore_nouvelle", alone="HONORE_", aisle_doors=False),
    "denys_sacrement": dict(naves=[(-26.4, 30.6, .05, 6.9, 16.6, 19.9, "h", "h")], low=[(None, 11.7, None)], front=-1, style=dict(C, base=4.1, sill=5.2, low=(1.9, 4.2)), extra="denys_sacrement", body=box(-31.6, -30, 60, 30).difference(box(-60, -4.95, -26.9, 5.05)), alone="DENYS_", aisle_doors=False, towers=[(27.4, -.4, 2.3, 24.0, 28.6, "lantern", 19.6, STONE, SLATE, dict(bells=(1, 3.0)))]),
    "thomas_aquin": dict(naves=[(-9.0, 25.4, -1.0, 6.6, 21.4, 27.4, "a", "x")], arms=[(-1.0, 5.6, -11.8, 12.0, 21.4, 27.4, "g", "g")], low=[(box(-60, -9, -16, 6), 16.6, 20.4), (None, 11.4, 14.4)], style=C, body=box(-60, -40, 25.5, 40), extra="thomas_aquin", alone="THOMAS_AQUIN", aisle_doors=False),
    "travail": dict(naves=[(-21.0, 24.6, -.4, 5.8, 16.0, 21.0, "g", "x")], low=[(None, 10.0, 13.6)], finish=TRAVERTINE, cover=TILE, extra="travail", alone="TRAVAIL_", aisle_doors=False),
    "haut_pas": dict(naves=[(-34.0, 18.4, 1.9, 5.6, 16.4, 22.4, "h", "a")], arms=[(-2.8, 4.2, -9.0, 12.0, 17.0, 22.0, "h", "h")], low=[(box(-60, -60, 60, -9.6), 9.0, None), (None, 8.4, 12.4)], front=-1, style=C, towers=[("drawn", -32.0, 9.1, 2.9, "haut_pas_tower")],
        extra="haut_pas", alone="HAUT_PAS_", aisle_doors=False),
    "antoine_padoue": dict(naves=[(-23.4, 11.0, .2, 9.4, 12.4, 17.4, "f", "g")], low=[(box(10.5, -30, 60, 30), 9.6, None), (box(-60, -30, -23.3, 30), 8.0, None), (None, 7.8, None)], front=-1, style=dict(M, ends="antoine_ends"), finish=BRICK, cover=TILE, towers=[("drawn", -26.2, .5, 2.9, "antoine_tower")], face="antoine", aisle_doors=False),
    "paul_louis": dict(naves=[(-28.2, 21.6, 1.8, 6.6, 25.0, 35.0, "f", "a")], arms=[(10.4, 7.6, -12.8, 14.6, 25.0, 32.0, "h", "h")], low=[(None, 11.6, 16.6)], front=-1, style=C, domes=[(10.4, 1.6, 7.6, 28.0, 38.4, 46.6, 55.0, dict(sides=8, bays=8, lamp=.26))],
        face=orders([(11.6, .9, 14.4), (11.6, 14.4, 27.0), (6.6, 27.0, 36.0)], 39.4, stairs=.9, mids=("door", "clock", "niche"), hoods={0: "round"}, orders_=("corinthian", "corinthian", "corinthian"), leaf=CLAY), aisle_doors=False),
    "victoires": dict(naves=[(-23.0, 29.2, 0.0, 6.6, 20.4, 26.8, "a", "f")], arms=[(-1.6, 7.0, -11.6, 12.4, 20.4, 26.8, "h", "h")], low=[(box(5, -30, 60, 30), 11.0, 18.0), (None, 9.4, 14.6)], style=C, towers=[(-21.0, .4, 1.3, 28.0, 33.0, "lantern", 25.4, STONE, SLATE, dict(bells=(1, 1.8), foot=20.0))],
        body=box(-60, -30, 28.2, 30), face="victoires", aisle_doors=False),
    "baptiste_grenelle": dict(naves=[(-30.0, 29.0, .2, 6.4, 14.4, 17.2, "n", "g")], arms=[(6.0, 6.4, -10.8, 11.6, 14.4, 18.4, "g", "g")], low=[(None, 9.8, None)], front=-1, style=C, extra="baptiste_grenelle", alone="GRENELLE_", aisle_doors=False),
    "medard": dict(naves=[(-30.4, 0.0, -1.6, 4.4, 12.4, 18.6, "f", "g"), (0.0, 13.0, .2, 5.4, 15.4, 21.0, "g", "a")], low=[(None, 7.6, 10.4)], front=-1, style=dict(G, low=(2.8, 4.2), high=(2.4, 4.4), bars="flames"), rounds=[(27.4, .4, 5.0, 8.4, 12.4)], towers=[(-18.0, 8.0, 2.8, 25.0, 33.0, "tent", 18.8, STONE, SLATE, dict(bells=(2, 4.0), clock=.7))],
        face="medard", aisle_doors=False),
    "blancs_manteaux": dict(naves=[(-18.0, 24.4, -1.8, 6.2, 19.0, 25.4, "a", "x")], low=[(box(2.6, 7.0, 60, 40), 10.6, 13.6), (box(-60, -40, -21, 40), 18.0, None), (None, 9.6, 12.6)], style=C, towers=[("drawn", -17.8, 5.0, 2.0, "blancs_tower")],
        extra="blancs_manteaux", alone="BLANCS_", aisle_doors=False),
    "justin": dict(naves=[(-21.0, 20.6, -.9, 5.0, 14.2, 18.4, "x", "g")], arms=[(-15.0, 4.6, -16.6, 8.0, 14.0, 17.0, "g", "x"), (7.4, 4.6, -10.4, 10.6, 13.4, 18.6, "g", "g")], low=[(None, 7.8, None)], front=-1, finish=TRAVERTINE, towers=[("drawn", -15.5, 11.7, 3.6, "justin_tower")], extra="justin", alone="JUSTIN_", aisle_doors=False),
    "rosaire": dict(naves=[(-19.0, 19.6, 3.2, 7.4, 16.0, 20.8, "g", "g")], low=[(box(-60, -30, 60, -9), 11.0, 13.4), (None, 9.8, 13.0)], front=-1, style=dict(R, ends="rosaire_ends"), finish=OCHRE, cover=TILE, extra="rosaire", alone="ROSAIRE_"),
    "christophe": dict(naves=[(-20.0, 17.0, -4.0, 6.4, 18.0, 21.4, "a", "x")], low=[(box(16.0, 9.0, 40, 30), 17.6, None), (box(-60, 9, 60, 30), 15.0, None), (None, 11.6, 12.8)], style=dict(M, high=(1.0, 3.8)), finish=BRICK, cover=VERDIGRIS,
        body=box(-60, -30, 21.0, 30).difference(box(16.6, -30, 40, 8.6)), extra="christophe", towers=[("drawn", 18.1, 16.0, 2.3, "nothing_more")]),
    "odile": dict(naves=[(22.8, 33.0, -3.4, 5.4, 12.4, 17.4, "g", "a")], low=[(box(-60, -30, -25.6, 30), 16.6, None), (box(-26, -10.4, 23, 4.4), 17.0, None), (box(-26, 4, 23, 30), 13.0, None), (None, 7.6, None)], front=-1, style=M, finish=BRICK, cover=VERDIGRIS, extra=odile,
        domes=[(u, -3.2, 7.4, 17.0, 20.4, 28.0, 29.4, dict(bays=16, lamp=.1, cover=VERDIGRIS, finish=BRICK)) for u in (-17.6, -1.6, 14.4)]),
    "assomption_passy": dict(naves=[(-26.2, 23.2, .8, 4.8, 10.0, 13.0, "n", "g")], low=[(None, 7.0, None)], front=-1, style=dict(M, low=(1.1, 3.2)), finish=TRAVERTINE, domes=[(-1.0, 2.0, 5.8, 7.0, 21.0, 27.0, 30.0, dict(bays=12, finish=TRAVERTINE, cover=LEAD))], extra="assomption_passy", alone="ASSOMPTION_", aisle_doors=False),
    "eugene": dict(naves=[(-21.8, 21.2, 0.0, 5.0, 20.8, 24.4, "g", "f")], arms=[(u, r, v0, v1, 14.6, 18.6, e0, e1) for u, r in ((-16.7, 5.3), (-6.1, 5.3), (4.5, 5.3), (14.1, 4.3)) for v0, v1, e0, e1 in ((-14.2, -5.0, "g", "x"), (5.0, 14.0, "x", "g"))], low=[(None, 15.4, 17.8)], style=dict(G, low=(2.4, 7.4), over=17.0, ends="eugene_ends"), cover=LEAD,
        body=box(-60, -14.3, 18.9, 14.1).difference(box(16.5, -4, 30, 4)), face="eugene", aisle_doors=False),
    "gabriel": dict(naves=[(-20.9, 14.4, .4, 7.2, 15.2, 20.8, "x", "g")], low=[(box(14.2, -5.8, 30, 6.8), 14.2, None), (None, 8.8, None)], front=-1, style=M, finish=TRAVERTINE, extra="gabriel", alone="GABRIEL_", aisle_doors=False),
    "marie_batignolles": dict(naves=[(-19.6, 24.0, .4, 6.6, 13.4, 17.2, "g", "f")], arms=[(-12.0, 7.0, -12.0, 12.8, 13.4, 17.2, "h", "h")], low=[(None, 8.6, 10.6)], style=C, face=bare, extra=marie, body=box(-60, -30, 24.0, 30), aisle_doors=False),
    "ignace": dict(naves=[(-20.0, 23.0, .4, 7.6, 25.6, 34.8, "a", "g")], low=[(None, 15.6, 18.0)], style=dict(G, pairs=True, high=(3.0, 7.6), pitch=5.4)),
    "hippolyte": dict(naves=[(-28.7, 15.0, .3, 4.9, 17.0, 21.8, "x", "g")], low=[(box(14.6, -30, 60, 30), 17.8, None), (None, 9.6, 13.0)], front=-1, style=dict(G, high=(1.8, 4.0)), finish=ROCK, cover=TILE, towers=[("drawn", -28.4, -7.5, 2.6, "hippolyte_tower")], extra="hippolyte", alone="HIPPOLYTE_", aisle_doors=False),
    "fatima": dict(naves=[(-23.0, 23.6, .0, 10.9, 13.6, 23.4, "n", "g")], low=[(None, 7.8, None)], front=-1, style=dict(M, high=(1.0, 6.0)), finish=ROCK, cover=TILE, towers=[("drawn", -21.3, 16.8, 2.7, "fatima_tower")], extra="fatima", alone="FATIMA_", aisle_doors=False),
    "salette": dict(naves=[], low=[(None, 5.0, None)], style=dict(M, low=(.4, .4), pitch=6.0, butt=(.1, .02)), finish=TRAVERTINE, extra="salette"),
    "elisabeth": dict(naves=[(-23.0, 10.0, .4, 6.2, 19.6, 25.0, "x", "g")], low=[(box(10.0, -40, 60, 40), 10.0, 16.8), (None, 8.8, 13.0)], front=-1, style=C, extra="elisabeth", alone="ELISABETH_", aisle_doors=False),
    "saint_mande": dict(naves=[(-25.0, 28.0, .2, 5.4, 13.6, 16.4, "a", "g")], arms=[(-9.0, 5.4, -13.4, 13.4, 13.6, 16.6, "g", "g")], low=[(None, 7.2, 9.2)], extra="saint_mande", alone="MANDE_", aisle_doors=False),
    "quinze_vingts": dict(naves=[(-29.6, 26.0, -.2, 6.6, 13.2, 17.4, "h", "x")], low=[(None, 9.0, None)], finish=OCHRE, cover=TILE, towers=[(-12.8, 0.0, 5.0, 17.4, 22.0, "tent", 14.6, OCHRE, SLATE, dict(bells=(4, 1.8), foot=12.0))], extra="quinze_vingts", alone="VINGTS_", aisle_doors=False),
    "baptiste_neuilly": dict(naves=[(-24.4, 24.6, -1.0, 5.3, 14.8, 17.4, "x", "g")], arms=[(7.4, 6.0, -11.0, 11.0, 12.0, 16.4, "h", "h")], low=[(None, 10.4, 12.4)], front=-1, style=C, cover=LEAD, domes=[(7.4, -.4, 4.9, 14.0, 17.0, 21.4, 22.0, dict(bays=16, lamp=.55, cover=LEAD))],
        towers=[("drawn", 20.6, -1.0, 2.3, "neuilly_tower")], extra="neuilly_baptiste", alone="NEUILLY_", aisle_doors=False),
    "pierre_charenton": dict(naves=[(-20.0, 24.0, -.3, 5.0, 15.8, 18.6, "a", "n")], low=[(box(-60, -60, 60, -10.4), 6.0, None), (box(-60, 10.4, 60, 60), 6.0, None), (box(-60, -30, -14, 30), 5.0, None), (None, 7.8, 10.2)], cover=LEAD, towers=[("drawn", 2.0, 12.8, 2.4, "charenton_tower")], extra="pierre_charenton", alone="CHARENTON_", aisle_doors=False),
    "martin_champs": dict(naves=[(-26.0, 19.4, -.3, 8.9, 19.6, 30.0, "f", "g"), (19.4, 24.4, -.5, 7.5, 18.0, 24.6, "x", "a", dict(R, high=(1.7, 3.6), columns=True, over=11.6)), (34.0, 42.4, -2.4, 6.4, 8.4, 13.2, "x", "a", dict(R, high=(1.7, 4.6), columns=True, pitch=3.4, over=0))],
        low=[(None, 8.6, 11.8, dict(R, low=(1.7, 4.2), columns=True, pitch=3.8))], front=-1, style=dict(G, high=(3.0, 10.6), bars="ringed", over=2.0), body=box(-25.8, -40, 60, 40), face="martin_champs", aisle_doors=False, towers=[("drawn", 17.0, -15.0, 3.6, "martin_tower")]),
    "georges": dict(naves=[(-19.0, 20.6, -3.7, 4.7, 16.0, 18.8, "a", "n"), (-15.0, 8.4, 12.4, 4.0, 7.0, 11.8, "g", "g")], low=[(None, 7.8, 9.8)], extra="georges", alone="GEORGES_", aisle_doors=False),
    "famille": dict(naves=[(-8.8, 17.6, .1, 11.5, 7.2, 19.4, "g", "n")], low=[(box(-60, -60, -9, 60), 5.6, None), (None, 7.0, None)], finish=ROCK, extra="famille", alone="FAMILLE_", aisle_doors=False),
    "pontmain": dict(naves=[(-8.8, 24.1, -.95, 4.4, 12.4, 17.2, "g", "n")], low=[(box(-9, -40, 60, 40), 7.6, 11.4), (None, 7.0, None)], style=M, finish=OCHRE, cover=TILE, towers=[("drawn", 23.05, 6.05, 2.65, "pontmain_tower")], extra="pontmain", alone="PONTMAIN_", aisle_doors=False),
    "christophe_villette": dict(naves=[(-16.0, 22.6, .2, 6.4, 14.6, 18.0, "a", "f")], low=[(None, 9.4, 11.4)], style=C, face=bare, extra=villette_porch, body=box(-60, -30, 22.8, 30), towers=[(17.6, s * 8.2 + .2, 2.4, 21.4, 27.0, "dome", 15.8, STONE, VERDIGRIS, dict(bells=(1, 3.6))) for s in (-1, 1)], aisle_doors=False),
    "pierre_montmartre": dict(naves=[(-14.0, 26.8, .2, 5.6, 12.6, 16.8, "g", "f"), (-22.0, -14.0, .2, 4.6, 10.6, 14.4, "a", "g")], low=[(None, 7.4, 10.0)], cover=TILE, towers=[(-16.2, -6.6, 3.2, 25.0, 29.0, "tent", 18.0, STONE, TILE, dict(bells=(2, 4.4)))], face="pierre_montmartre", body=box(-60, -30, 25.4, 30),
        aisle_doors=False),
    "bonne_nouvelle": dict(naves=[(-15.6, 14.6, 0.0, 6.6, 16.0, 19.6, "h", "a")], low=[(None, 11.0, 13.6)], front=-1, style=dict(C, pitch=5.0, base=4.6, sill=5.0, low=(2.3, 4.8), butt=(.3, .12)), extra="bonne_nouvelle", alone="NOUVELLE_", towers=[("drawn", 20.7, -10.8, 2.5, "nouvelle_tower")], aisle_doors=False),
    "gros_caillou": dict(naves=[(-22.4, 25.0, 0.0, 6.2, 14.6, 18.2, "f", "g")], low=[(None, 11.4, 14.0)], front=-1, style=C, face=bare, extra=gros_caillou, body=box(-22.6, -30, 60, 30), towers=[(-17.0, .4, 2.2, 22.0, 27.0, "lantern", 17.4, STONE, SLATE, dict(bells=(1, 3.0), foot=14.0))], aisle_doors=False),
    "jean_montmartre": dict(naves=[(-17.6, 13.0, .8, 7.6, 21.6, 28.6, "a", "h")], arms=[(u, 3.6, -9.4, v, 21.0, 27.0, "h", "h") for u, v in ((-14.6, 7.9), (-3.6, 10.4), (7.4, 10.4))], low=[(box(12.8, -9, 21, 10.2), 28.4, None), (None, 15.6, None)], style=dict(M, high=(1.2, 4.6), low=(1.4, 4.8)), finish=BRICK, extra=jean_montmartre),
    "leu": dict(naves=[(-20.4, 6.0, -2.0, 4.6, 16.6, 23.6, "h", "g"), (6.0, 18.0, -.4, 5.6, 19.4, 28.0, "g", "a")], low=[(box(6.5, -30, 40, 30), 13.6, 15.4), (None, 8.2, 10.4)], front=-1, style=dict(G, low=(2.9, 5.2), bars="flames", rail=1.1, rail_kind="cross", over=10.4), body=box(-22.9, -30, 40, 30),
        towers=[("drawn", -21.2, s * 5.8 - 2.0, 2.0, "nothing_more") for s in (-1, 1)], extra="leu", aisle_doors=False),
}


#        the middle (Lambert 93), direction of u (degrees from the east), level of its ground (m above the sea), its ground plans in the survey
PLACES = {
    "roch": (651042.7, 6863021.9, -124.0, 33.4, ("0000000253245851",)),
    "nicolas_champs": (652628.8, 6863019.1, -21.7, 34.3, ("0000000245159521",)),
    "trinite": (650960.9, 6864351.8, -74.4, 33.0, ("0000000245200596", "0000000245200597",)),
    "vincent_paul": (652468.0, 6864521.9, 79.2, 52.4, ("0000000245196698", "0000000245196699", "0000000245196700",)),
    "gervais": (652653.4, 6861912.8, 145.6, 36.3, ("0000000253243449",)),
    "xavier": (649618.1, 6861398.4, 34.9, 37.1, ("0000000241926688", "0000000241926689",)),
    "clotilde": (650047.6, 6862245.4, -116.3, 34.1, ("0000000241935818", "0000000253246132", "0000000253246135",)),
    "augustin": (650042.8, 6864240.5, 114.5, 36.2, ("0000000245200209",)),
    "jeanne_arc": (653107.2, 6865908.9, -172.6, 55.4, ("0000000245176152", "0000000245176313", "0000000245176314", "0000000245176596", "0000000245176597", "0000000245176600",)),
    "etienne": (652155.9, 6860918.8, -11.5, 56.2, ("0000000241932736",)),
    "philippe": (649429.0, 6863930.4, -115.7, 33.3, ("0000000245172297", "0000000245172330",)),
    "val_de_grace": (651701.6, 6860255.9, -20.5, 54.9, ("0000000241930745", "0000000253232423",)),
    "nd_champs": (650617.7, 6860591.1, 59.4, 50.6, ("0000000241928972",)),
    "laurent": (652932.4, 6864058.1, -2.0, 40.3, ("0000000245196724",)),
    "pierre_neuilly": (646565.6, 6865161.3, -29.0, 34.9, ("0000000240290710", "0000000240290776",)),
    "grace_passy": (647201.5, 6862056.9, -43.4, 52.9, ("0000000245168754",)),
    "lorette": (651514.0, 6864248.7, 75.9, 33.8, ("0000000245190217",)),
    "pierre_chaillot": (648547.2, 6863302.6, 93.0, 46.6, ("0000000000159339", "0000000000159357", "0000000245167408",)),
    "ferdinand": (647987.0, 6864522.9, 81.0, 37.2, ("0000000253247028",)),
    "perpetuel": (655029.7, 6862585.9, -162.0, 58.2, ("0000000240757347", "0000000240760101",)),
    "louis_ile": (652858.3, 6861439.7, -29.0, 35.3, ("0000000245184823",)),
    "bernard": (652702.4, 6865308.9, -173.3, 61.5, ("0000000000153009", "0000000000153014", "0000000000153021",)),
    "jacques_montrouge": (650102.6, 6857779.3, -14.2, 75.5, ("0000000257473600", "0000000257473601", "0000000257473602", "0000000257473603",)),
    "merri": (652375.3, 6862311.4, 151.6, 37.6, ("0000000245159757",)),
    "marguerite": (654609.8, 6861610.8, 21.2, 35.9, ("0000000240745032",)),
    "leon": (648385.5, 6861438.1, 135.7, 34.3, ("0000000241924727", "0000000241924728",)),
    "american": (648696.6, 6863280.5, 3.0, 38.4, ("0000000245167349", "0000000245167405", "0000000245167406", "0000000253246229",)),
    "michel_batignolles": (650473.9, 6865660.6, 58.0, 55.9, ("0000000245205731", "0000000245205732", "0000000245205733", "0000000245205734", "0000000245205788",)),
    "clichy": (648952.3, 6867325.0, 56.0, 30.3, ("0000000240295758",)),
    "honore_nouvelle": (647654.0, 6863389.0, -170.9, 61.7, ("0000000245170200",)),
    "denys_sacrement": (653427.8, 6862401.8, -1.7, 36.0, ("0000000245186202",)),
    "thomas_aquin": (650667.9, 6862029.4, -124.6, 35.9, ("0000000241934874",)),
    "travail": (649872.3, 6859764.5, 124.0, 63.6, ("0000000241901678",)),
    "haut_pas": (651640.8, 6860603.4, 157.3, 55.8, ("0000000241930803", "0000000253232428",)),
    "antoine_padoue": (648195.6, 6859085.9, -116.8, 64.5, ("0000000241902469",)),
    "paul_louis": (653143.7, 6861808.6, -114.1, 34.6, ("0000000245197929",)),
    "victoires": (651653.7, 6863174.6, -105.4, 37.2, ("0000000253245846",)),
    "baptiste_grenelle": (648084.6, 6860587.5, -120.3, 34.2, ("0000000241919030",)),
    "medard": (652323.9, 6860179.5, 21.0, 35.5, ("0000000241932734",)),
    "blancs_manteaux": (652883.6, 6862295.2, -141.7, 34.6, ("0000000245158148", "0000000245159758", "0000000245159759",)),
    "justin": (647944.9, 6866278.5, 32.0, 30.9, ("0000000240296383",)),
    "eloi": (655138.2, 6860690.4, -90.0, 43.4, ("0000000240746683",)),
    "rosaire": (649194.6, 6859023.3, 125.5, 61.2, ("0000000241901675",)),
    "christophe": (647111.6, 6860756.9, -36.8, 31.5, ("0000000241918663", "0000000241918664",)),
    "odile": (648153.8, 6865459.4, 152.0, 34.7, ("0000000245212839", "0000000245212842",)),
    "assomption_passy": (646181.2, 6861981.4, 160.8, 47.1, ("0000000245162232",)),
    "eugene": (652114.5, 6863897.2, -95.3, 34.1, ("0000000245194955",)),
    "gabriel": (656417.8, 6861124.5, 98.6, 50.9, ("0000000240752395",)),
    "marie_batignolles": (649978.6, 6865413.3, -42.7, 47.4, ("0000000245175048",)),
    "ignace": (650562.6, 6861382.7, 122.1, 35.7, ("0000000241935023",)),
    "hippolyte": (653230.9, 6858111.1, -153.8, 56.4, ("0000000241911724",)),
    "fatima": (656195.0, 6864525.8, 33.6, 99.0, ("0000000240771203",)),
    "salette": (648647.4, 6859522.2, 149.1, 50.1, ("0000000241902956", "0000000241903378",)),
    "elisabeth": (653088.3, 6863089.1, 152.9, 33.3, ("0000000245188420",)),
    "saint_mande": (657208.1, 6860101.2, -3.4, 50.9, ("0000000334292060", "0000000334292061",)),
    "quinze_vingts": (654044.3, 6861155.4, 150.0, 33.7, ("0000000240744707", "0000000240745024",)),
    "baptiste_neuilly": (645910.6, 6865225.4, 48.7, 35.6, ("0000000240289145",)),
    "pierre_charenton": (657062.6, 6858114.5, -152.0, 51.0, ("0000000334849438", "0000000334849439", "0000000334849440",)),
    "martin_champs": (652666.5, 6863085.0, -20.4, 34.3, ("0000000000159823", "0000000000159809")),
    "georges": (654147.2, 6864564.7, -179.1, 62.8, ("0000000240768217",)),
    "famille": (656202.8, 6865273.7, -9.0, 63.3, ("0000000246051153",)),
    "pontmain": (657446.5, 6862388.7, 29.3, 69.3, ("0000000245949739",)),
    "christophe_villette": (654516.3, 6865649.5, -143.3, 53.2, ("0000000245181836", "0000000245182188",)),
    "pierre_montmartre": (651752.8, 6865386.4, 174.1, 128.7, ("0000000245181606",)),
    "bonne_nouvelle": (652314.7, 6863475.9, -92.4, 45.3, ("0000000245194943",)),
    "gros_caillou": (649021.9, 6862401.7, 108.4, 32.5, ("0000000241927836",)),
    "jean_montmartre": (651446.6, 6865113.7, 47.5, 81.4, ("0000000245181401",)),
    "leu": (652319.1, 6862737.3, -16.4, 34.1, ("0000000000161011",))}
# On slopes: how far the ground in the middle, from which the heights in SIZES count, lies above that at the front, and where the walls begin.
SLOPES = {"roch": (1.6, -2.5), "trinite": (3.5, -2.5), "gervais": (1.5, -2.5), "augustin": (0.0, -2.7), "jeanne_arc": (-2.2, -5.0), "val_de_grace": (-1.4, -3.5),
    "nd_champs": (0.0, -3.5), "laurent": (0.0, -3.0), "grace_passy": (4.7, -2.5), "lorette": (0.0, -3.6), "chaillot": (-1.6, -5.0), "ferdinand": (3.1, -2.7), "perpetuel":
    (-1.4, -5.0), "louis_ile": (-1.7, -2.8), "american": (1.5, -2.6), "michel_batignolles": (0.0, -3.5), "honore_nouvelle": (-1.3, -4.7), "thomas_aquin": (0.0, -3.6),
    "antoine_padoue": (0.0, -3.0), "medard": (1.6, -2.5), "rosaire": (0.0, -2.6), "christophe": (0.0, -3.2), "odile": (-1.3, -4.3), "gabriel": (0.0, -2.7), "ignace":
    (0.0, -2.6), "fatima": (-2.9, -6.6), "salette": (0.0, -3.1), "saint_mande": (0.0, -3.4), "baptiste_neuilly": (-1.8, -3.4), "famille": (0.0, -3.1), "pontmain": (0.0,
    -3.2), "pierre_montmartre": (1.2, -2.5), "jean_montmartre": (-9.2, -12.9)}



def build(name, homes, survey, part=0):
    global FOOT
    by, FOOT = SLOPES.get(name, (0, -2.5))
    make = parish_fronts.eloi if name == "eloi" else lambda m, plans: church(m, plans, **raised(SIZES[name], by))
    return PA.placed(PLACES[name], make, homes, survey, part)


import church_fronts  # noqa: E402  (it needs the tools above)
import parish_fronts  # noqa: E402

USES = (figures, church_fronts, parish_fronts, church_fronts.FR)
