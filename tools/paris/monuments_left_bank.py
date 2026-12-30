"""Monuments of the Left Bank for bake.py: the stations of Austerlitz and Montparnasse, the house of UNESCO, the mosque, the arena of Lutetia and the towers of the
Front de Seine; and, across the river, the Palais de Tokyo.

Ground plans and heights are those of the register and the laser scan. Montparnasse stands as it was opened in 1969, before the great arch of 1990 in front of it.
Local coordinates (m): u and v as said for each building, z up from the ground.
"""
import math

import numpy as np
import shapely
from shapely.geometry import LineString, Point, Polygon, box

import lettering as LT
import louvre as LV
import monuments as MO
import palaces as PA
import towers as TW
from churches import SLATE, between, column, opening, pediment, plane, round_top, tent
from churches_west import TRAVERTINE, order
from louvre import CLAY, PAINT, balustrade
from monuments import SCARLET, lettering, station_clock, steps
from monuments_east import BRICK
from monuments_south import AZURE, CONCRETE, TURF, bars
from monuments_west import PANE, blank, colonnade, dressed, offices, shell, slots, tall_roof
from notre_dame import DARK, GLASS, IRON, LEAD, STONE, UP, WOOD, Frame, wall
from palaces import FLAT, VERDIGRIS
from towers import ALUMINIUM, BROWN, SMOKE

LV.STYLES.update({
    # The Gare d'Austerlitz, 1867.
    "austerlitz": dict(pitch=4.6, floors=[(.6, 5.4, "arch", None, 1, 2.2), (8.0, 3.6, "flat", "flat", 1, 1.5), (13.4, 3.2, "flat", "", 1, 1.5)], order=[(.2, 6.6, .7, .2, 0)],
        ledges=[(.0, .5, .15), (6.8, .7, .4), (12.6, .4, .2)], rail=None),
    "austerlitz_low": dict(pitch=4.6, floors=[(.6, 5.4, "arch", None, 1, 2.2)], order=[(.2, 6.6, .7, .2, 0)], ledges=[(.0, .5, .15), (6.8, .7, .4)], rail=None)})

facing = lambda n, *way: n @ np.array(way) > .8


# --- The Gare d'Austerlitz ------------------------------------------------------------------------------------------------------------

LINE_5 = (33.0, 5.6, 4.4, 13.2)                       # where the metro goes through the walls: u, half a width, from which height to which


def austerlitz(m, plans):
    """Renaud, 1867: a hall of iron and glass, 280 m long and 51 m wide, that the metro has crossed since 1906. u: along the tracks towards the city,
    v: towards the Boulevard de l'Hôpital."""
    whole = shapely.union_all(list(plans.values())).buffer(.05)
    half, back, front = 25.6, -189.0, 91.5
    c, w, lo, hi = LINE_5
    gate = lambda x: box(x - w, lo, x + w, hi)

    def draw(kind):
        plain = dressed(m, lambda p, n: kind)

        def one(a, b, low, top, n):
            F, l = between(a, b)
            mid = (a + b) / 2
            if low is None and abs(n[1]) > .8 and min(a[0], b[0]) < c - w and max(a[0], b[0]) > c + w:                          # the metro goes through here
                x = float((np.array([c, mid[1]]) - F.o[:2]) @ F.r[:2])
                for x0, x1 in ((-l / 2, x - w - 1.2), (x + w + 1.2, l / 2)):
                    p, q = F.at([x0, 0], 0)[:2], F.at([x1, 0], 0)[:2]
                    plain(p, q, low, top, n)
                g = gate(x)
                wall(m, F, 0, box(x - w - 1.2, -1.5, x + w + 1.2, top), [g], 1.2)
                m.relief(F, g.buffer(.5, join_style="mitre").difference(g), 0, .2)
                m.ledge(F, x - w - 1.2, x + w + 1.2, top - 1.5, 1.5, 0, .8)
            else:
                plain(a, b, low, top, n)
        return one
    pavilion = whole.intersection(box(-23, -57, 22.6, -36.9))
    sides = whole.intersection(box(-81, -48.4, 80.2, -26.3)).difference(box(-23.5, -57, 23, -26))
    apron = whole.intersection(box(-81, -57, -23, -48.4))
    link = box(-23, -36.9, 22.6, -26.3)
    end = whole.intersection(box(80.2, -80, 92.5, -26.4))
    west = whole.intersection(box(-81, 25.4, 92, 60))
    far = whole.intersection(box(-190, 25.4, -81, 60))
    low = [(.6, 12.4), (4.0, 14.0), (7.0, 14.6)]
    shell(m, [(pavilion, 20.4, None, draw("austerlitz")), (sides, 18.6, [(.8, 19.2), (4.4, 21.6), (9.0, 22.2)], draw("austerlitz")), (apron, 7.4, FLAT, draw("austerlitz_low")), (link, 13.6, FLAT, draw("austerlitz")),
        (end, 12.0, [(.6, 12.4), (4.4, 14.4)], draw("austerlitz")), (west, 12.0, low, draw("austerlitz")), (far, 11.6, [(.6, 12.2), (14.0, 18.6)], draw("austerlitz_low"))])
    tall_roof(m, -22.4, 22.0, -55.8, -37.4, 20.4, 29.4, bulge=((0, 0), (.12, .32), (.3, .66), (.5, .9), (.62, 1.0), (.62, 1.0)))
    # The hall: three stretches of roof, two of them raised, with bands of glass.
    for u0, u1, up in ((back, -98.0, 3.4), (-98.0, -19.0, 0), (-19.0, 21.0, 3.4), (21.0, front, 0)):
        eave, peak, wide = 16.6 + up, 28.6 + up, half + (3.0 if up else 0)
        for s in (-1, 1):
            at = lambda t, u: (u, s * wide * t, peak + t * (eave - peak) * (wide / half))
            for a, b, finish in ((0, .1, LEAD), (.1, .34, SMOKE), (.34, .48, LEAD), (.48, .74, SMOKE), (.74, 1, LEAD)):
                plane(m, [at(a, u0), at(a, u1), at(b, u1), at(b, u0)], finish)
            n = int((u1 - u0) / 5)
            for u in np.linspace(u0, u1 - .25, n):
                plane(m, np.array([at(.1, u), at(.1, u + .22), at(.74, u + .22), at(.74, u)]) + UP * .07, LEAD)
        tent(m, (u0, 0), (u1, 0), 2.7, peak + .5, peak + 1.2, LEAD)
        for s in (-1, 1):
            F = Frame(((u0 + u1) / 2, s * wide, 0), (0, s, 0))
            l = (u1 - u0) / 2
            y = 11.6 if s > 0 else 13.0
            m.block(F, -l, l, y, eave + .1 - (up and .9), -.4, 0)
            for x in np.arange(-l + 1.6, l - 2.0, 3.2):
                m.relief(F, box(x, y + 2.2, x + 1.9, eave - 1.2), 0, .05, SMOKE, sides=False)
    y_at = lambda v, up=0: 28.6 + up - abs(v) * 12.0 / half
    for u, way in ((front, 1), (-98.0, -1), (-19.0, -1), (21.0, 1), (back, -1), (-98.0, 1), (-19.0, 1), (21.0, -1)):      # the gables
        F = Frame((u, 0, 0), (way, 0, 0))
        outer = u in (front, back)
        up = 3.4 if u == back else 0
        base = -1.5 if outer else 15.0
        if outer:
            shape = Polygon([(-half, base), (half, base), (half, 16.6 + up), (0, 28.6 + up), (-half, 16.6 + up)])
            glass = shapely.union_all([Polygon([(-half + 3, 9.6), (half - 3, 9.6), (half - 3, y_at(half - 3, up) - 1.6), (0, 26.6 + up), (-half + 3, y_at(half - 3, up) - 1.6)])])
            doors = [box(x - 1.9, -1.5, x + 1.9, 5.4) for x in np.arange(-19.8, 20, 6.6)] if u == front else [box(-half + 2.0, -1.5, half - 2.0, 8.2)]
            wall(m, F, 0, shape, [glass, *doors], .8)
            m.relief(F, glass, -.8, -.75, SMOKE, sides=False)
            for d in doors:
                m.relief(F, d, -.8 if u == front else -14.0, -.75 if u == front else -13.9, DARK, sides=False)
            for x in np.arange(-half + 3, half - 2.9, 2.25):
                m.block(F, x - .1, x + .1, 9.6, y_at(x, up) - 1.6, -.75, -.4, PAINT)
            for y in (13.0, 16.4, 19.8, 23.2):
                r = min(half - 3, (28.6 + up - 1.8 - y) * half / 12.0)
                if r > 1:
                    m.block(F, -r, r, y - .1, y + .1, -.75, -.4, PAINT)
        else:                                                               # where a raised stretch begins
            a = [(-half - 3, 14.6), (0, 28.6), (half + 3, 14.6)]
            m.relief(F, Polygon([a[0], a[1], a[2], (half + 3, 18.0), (0, 32.0), (-half - 3, 18.0)]), -.3, 0, SMOKE)
    F = Frame((0, -56.2, 0), (0, -1, 0))
    m.block(F, -7.0, 7.0, 20.4, 25.0, -5.0, .4)
    pediment(m, F, 0, 25.0, 7.6, 3.0, .5, 5.0)
    station_clock(m, 0, 23.0, .4, 1.5, F, STONE)
    lettering(m, "PARIS AUSTERLITZ", 0, 19.0, .1, .8, DARK, F)
    return whole


# --- The Gare Montparnasse ----------------------------------------------------------------------------------------------------------------

def montparnasse_station(m, plans):
    """Beaudouin, Cassan, de Marien and Saubot, 1969: a slab of eighteen floors across the heads of the tracks, on a base of glass between white ribs. u: along the slab
    to the north-west, v: towards the tracks. z from Place Raoul-Dautry."""
    base = plans["0000000253232511"].buffer(.02)
    slab = plans["0000000000168797"].buffer(.02)
    base = base.union(slab.buffer(.6)).difference(slab.buffer(.01))
    z = 5.4                                                                                          # the ground under the slab

    def ribs(a, b, low, top, n):
        F, l = between(a, b)
        lo = -2.0 if low is None else low
        tall = low is None and n[1] < -.3
        m.strip(F, -l / 2, l / 2, [(-.7, lo), (-.7, top - 1.6)], SMOKE if tall else ALUMINIUM, ends=False)
        m.block(F, -l / 2, l / 2, top - 1.8, top, -.8, .25, PAINT)
        for y in (5.2, 10.4):
            if lo < y < top - 2:
                m.block(F, -l / 2, l / 2, y, y + .7, -.7, -.1, PAINT)
        k = max(int(round(l / 2.4)), 1)
        for x in np.linspace(-l / 2, l / 2, k + 1):
            m.block(F, x - .14, x + .14, lo, top - 1.7, -.7, .15, PAINT)

    def floors(a, b, low, top, n):
        F, l = between(a, b)
        if l < 25:                                                                                      # both ends: blank, with a dark strip of windows
            m.block(F, -l / 2, l / 2, -2.0 if low is None else low, top, -.3, 0, PAINT)
            return m.block(F, -1.4, 1.4, 14, top - 3, 0, .06, SMOKE)
        offices(m, a, b, 12.0, top, storey=3.05, pitch=1.5, sill=1.15, fin=.22)
    shell(m, [(base, 16.4, FLAT, ribs), (slab, 64.4, FLAT, floors)])
    for u, w, h in ((-52, 13, 4.2), (-6, 16, 2.6), (43, 12, 4.4), (66, 14, 5.0)):
        m.block(Frame((u, -4.4, 0), (0, -1, 0)), -w / 2, w / 2, 64.4, 64.4 + h, -4.0, 4.0, ALUMINIUM)
        LV.flat(m, box(u - w / 2, -8.4, u + w / 2, -.4), 64.4 + h)
    F = Frame((-3.0, -57.2, 0), (0, -1, 0))                                                            # the awning over the doors, and the name on the roof
    m.block(F, -38, 38, 4.4, 5.2, -1.5, 5.0, PAINT)
    lettering(m, "GARE MONTPARNASSE", 0, 13.4, .5, 1.9, AZURE, Frame((-3.0, -59.0, 0), (0, -1, 0)))
    return base.union(slab)


def montparnasse_wings(m, plans):
    """The two long houses on both sides of the tracks."""
    def floors(a, b, low, top, n):
        F, l = between(a, b)
        lo = -6.0 if low is None else low
        if l < 16:
            return m.block(F, -l / 2, l / 2, lo, top, -.3, 0, PAINT)
        offices(m, a, b, lo, top, storey=3.05, pitch=3.0, sill=1.2, fin=.3, wall_=PAINT)
    shell(m, [(g.buffer(.02), 61.0, FLAT, floors) for g in plans.values()])
    return shapely.union_all(list(plans.values()))


# --- UNESCO ----------------------------------------------------------------------------------------------------------------------------------

def unesco(m, plans):
    """Breuer, Nervi and Zehrfuss, 1958: seven floors on stilts in the shape of a Y, and a hall of folded concrete. u: to the north-east, v: to the north-west."""
    star = plans["0000000241926681"].buffer(.02)
    ground = 5.2                                                                                          # what the stilts lift

    def floors(a, b, low, top, n):
        F, l = between(a, b)
        end = 13 < l < 17
        q = F.at(np.array([[-l / 2, ground], [l / 2, ground], [l / 2, ground], [-l / 2, ground]]), np.array([0, 0, -9.0, -9.0]))
        if end:                                                                                              # the ends are closed, but for a strip of windows
            m.block(F, -l / 2, l / 2, ground, top, -.4, 0, TRAVERTINE)
            for y in np.arange(ground + 1.2, top - 2, 3.3):
                m.relief(F, box(-.7, y, .7, y + 1.7), 0, .04, SMOKE, sides=False)
            return
        k = max(int(round((top - ground) / 3.3)), 1)
        for i in range(k):
            y = ground + i * (top - ground) / k
            m.strip(F, -l / 2, l / 2, [(0, y), (0, y + 1.0)], CONCRETE, ends=False)
            m.strip(F, -l / 2, l / 2, [(-.25, y + 1.0), (-.25, y + 3.3)], SMOKE, ends=False)
            m.strip(F, -l / 2, l / 2, [(0, y + 2.75), (1.0, y + 2.75), (1.0, y + 2.9), (0, y + 2.9)], CONCRETE, ends=False)               # the sunshades
        for x in np.linspace(-l / 2, l / 2, max(int(round(l / 2.0)), 1) + 1)[:-1]:
            m.block(F, x - .07, x + .07, ground, top, -.2, .3, CONCRETE)
        m.block(F, -l / 2, l / 2, top - .2, top + .8, -.3, .25, CONCRETE)
    shell(m, [(star, 28.6, FLAT, floors)])
    TW.floor(m, star, ground - .5, ground, CONCRETE)
    inner = star.buffer(-4.2)
    ring = shapely.geometry.polygon.orient(inner.simplify(.4), 1.0)
    c = np.array(ring.exterior.coords)
    for a, b in zip(c[:-1], c[1:]):                                                                          # the glazed hall behind the stilts
        F, l = between(a, b)
        m.strip(F, -l / 2, l / 2, [(0, -1.0), (0, ground - .4)], SMOKE, ends=False)
        for x in np.arange(-l / 2, l / 2, 2.4):
            m.block(F, x - .05, x + .05, -1.0, ground - .4, 0, .12, IRON)
    line = star.buffer(-1.5).exterior
    for d in np.arange(3.0, line.length, 6.6):                                                                  # stilts that widen towards the top
        p, q = np.array(line.interpolate(d).coords[0]), np.array(line.interpolate(d + .1).coords[0])
        t = (q - p) / max(np.hypot(*(q - p)), 1e-9)
        o = np.array([-t[1], t[0]])
        for z0, z1, w0, w1 in ((-1.0, ground - .4, .55, 1.35),):
            lower = [np.array([*(p + t * x * .3 + o * y * w0), z0]) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
            upper = [np.array([*(p + t * x * .55 + o * y * w1), z1]) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
            for k in range(4):
                P = [lower[k], lower[(k + 1) % 4], upper[(k + 1) % 4], upper[k]]
                nn = np.cross(P[1] - P[0], P[3] - P[0])
                nn = nn / np.linalg.norm(nn)
                nn = nn if nn[:2] @ (np.mean(P, axis=0)[:2] - p) > 0 else -nn
                m.quads([P], [nn], CONCRETE)
    # The entrance under a shell of concrete, towards Avenue de Suffren.
    t = np.linspace(-1, 1, 9)
    at = lambda s, r: np.array([9.0 - 15.0 * r, 13.0 + 7.0 * s, 3.4 + 2.4 * s * s + 1.6 * r])
    for a, b in zip(t[:-1], t[1:]):
        for r0, r1 in ((0, .5), (.5, 1)):
            P = np.array([at(a, r0), at(b, r0), at(b, r1), at(a, r1)])
            nn = np.cross(P[1] - P[0], P[3] - P[0])
            nn = nn / np.linalg.norm(nn) * (1 if nn[2] > 0 else -1)
            m.quads([P + UP * .3], [nn], CONCRETE)
            m.quads([P], [-nn], CONCRETE)
    # The hall for the assemblies: walls and roof folded like an accordion, lowest over the stage.
    v0, v1, n = -65.0, 3.0, 13
    left, right = lambda v: -77.2 - (3.0 - v) * .192, lambda v: -42.6 + (3.0 - v) * .19
    high = lambda v: np.interp(v, [-65, -58, -38, -5, 3], [16.0, 15.2, 10.4, 13.4, 13.8])
    vs = np.array([-65.0, -57.0, -47.5, -38.0, -27.0, -16.0, -5.0, 3.0])
    fold = lambda k, v: (left(v) + (right(v) - left(v)) * k / (2 * n), v, high(v) + (.95 if k % 2 else -.95))
    for a, b in zip(vs[:-1], vs[1:]):
        for k in range(2 * n):
            P = np.array([fold(k, a), fold(k + 1, a), fold(k + 1, b), fold(k, b)])
            nn = np.cross(P[1] - P[0], P[3] - P[0])
            m.quads([P], [nn / np.linalg.norm(nn) * (1 if nn[2] > 0 else -1)], VERDIGRIS)
    for v, way in ((v0, -1), (v1, 1)):
        for k in range(2 * n):
            a, b = np.array(fold(k, v)), np.array(fold(k + 1, v))
            deep = lambda q, j: q + np.array([0, way * (1.0 if j % 2 else -.6), 0])
            low = lambda q, j: np.array([*deep(q, j)[:2], -1.5])
            P = np.array([low(a, k), low(b, k + 1), deep(b, k + 1), deep(a, k)])
            nn = np.cross(P[1] - P[0], P[3] - P[0])
            m.quads([P], [nn / np.linalg.norm(nn) * (1 if nn[1] * way > 0 else -1)], CONCRETE)
            m.quads([[a, b, deep(b, k + 1), deep(a, k)]], [UP], CONCRETE)
    for side, x in ((-1, left), (1, right)):
        for a, b in zip(vs[:-1], vs[1:]):
            P = np.array([(x(a), a, -1.5), (x(b), b, -1.5), (x(b), b, high(b)), (x(a), a, high(a))])
            m.quads([P], [np.array([side, 0, 0])], TRAVERTINE)
    link = plans["0000000241925596"].union(plans["0000000241926682"].intersection(box(-42, -43, -4, -24)))
    link = link.difference(Polygon([(left(v), v) for v in (v0, v1)] + [(right(v), v) for v in (v1, v0)]).buffer(.1)).difference(star)
    shell(m, [(link, 4.2, FLAT, lambda a, b, low, top, n: offices(m, a, b, -1.0, top, storey=4.2, pitch=2.4, sill=.4, wall_=CONCRETE, fins=IRON))])
    # The square house of the delegations, on stilts too.
    cube = plans["0000000241925786"]
    shell(m, [(cube, 16.8, FLAT, lambda a, b, low, top, n: offices(m, a, b, -1.0, top, storey=3.3, pitch=1.8, sill=.9, wall_=CONCRETE, fins=CONCRETE, fin=.6, base=3.6))])
    # Calder's black mobile of 1958.
    bars(m, [(36.4, -8, 0), (41, -8, 0), (39, -3.4, 0)], [(38.8, -6.2, 9.2)] * 3, .12, IRON)
    bars(m, (35.0, -6.2, 8.2), (42.6, -6.2, 10.2), .06, IRON)
    m.lathe((42.6, -6.2, 0), [(0, 9.3), (1.0, 10.0), (0, 10.1)], 8, SCARLET)
    return shapely.union_all(list(plans.values()))


# --- The Palais de Tokyo ---------------------------------------------------------------------------------------------------------------------------

def tokyo(m, plans):
    """Dondel, Aubert, Viard and Dastugue, 1937: two museums on both sides of a terrace, joined by two rows of tall columns. u to the east, v to the north, away from the
    Seine. z from the terrace; the avenue behind it lies 7.5 m higher, the quay 2.5 m lower."""
    whole = shapely.union_all(list(plans.values())).buffer(.05).buffer(-.05)
    top, low_top = 23.6, 17.6
    west_low = plans["0000000000160626"].buffer(.02)
    path = LineString([(28.0, 16.0), (30.3, 9.4), (40.4, -23.3), (46, -30), (52, -33.4), (55.9, -34.4), (59.9, -34.4), (92, -23.3)])
    east_low = whole.intersection(path.buffer(14.6, join_style="mitre")).intersection(Polygon([(26, 8.6), (47, 14.5), (95, -8), (95, -40), (26, -40)]))
    porch = whole.intersection(Polygon([(-18.2, 23.3), (-24.0, 43.5), (2.0, 50.0), (6.4, 31.2)]))
    body = PA.less(whole, [west_low, east_low, porch])

    def draw(a, b, low, top_, n):
        F, l = between(a, b)
        lo = -4.5 if low is None else low
        if top_ - lo < 8 or l < 5:
            return blank(m, a, b, lo, top_, TRAVERTINE, .7)
        north = (a[1] + b[1]) / 2 > 36
        foot = 10.0 if north else max(1.6, lo + 1.6)
        curved = l < 9
        if curved:
            m.block(F, -l / 2 - .02, l / 2 + .02, lo, top_, -.3, 0, TRAVERTINE)
            m.ledge(F, -l / 2, l / 2, top_ - .6, .6, 0, .35, TRAVERTINE)
            if l > 3:
                m.relief(F, box(-.9, foot, .9, top_ - 3.6), 0, .03, SMOKE, sides=False)
            return
        slots(m, a, b, lo, top_, foot, top_ - 3.6, 5.2, 1.9, finish=TRAVERTINE)
    shell(m, [(body, top, FLAT, draw), (west_low, low_top, FLAT, draw), (east_low, low_top, FLAT, draw)])
    # Skylights over the galleries.
    for g, y, f in ((body, top, .55), (west_low, low_top, .5), (east_low, low_top, .5)):
        for q in shapely.get_parts(g.buffer(-3.2, join_style="mitre")):
            if q.area > 60:
                LV.roof(m, q, [(2.4, y + 1.9), (5.0, y + 3.2)], y + .02)
    # The porch: two rows of columns between the wings, under one beam.
    a, b = np.array([-18.2, 23.3]), np.array([6.4, 31.2])
    d = (b - a) / np.linalg.norm(b - a)
    out = np.array([-d[1], d[0]])
    base = 6.4
    for row in (.9, 8.0, 15.0):
        for t in np.linspace(1.6, np.linalg.norm(b - a) - 1.6, 7):
            p = a + d * t + out * row
            m.lathe((*p, 0), [(.95, base - 6), (.95, base + .5), (.78, base + .7), (.72, top - 3.3), (.9, top - 3.0), (.9, top - 2.8)], 14, TRAVERTINE)
    TW.floor(m, porch, top - 2.8, top, TRAVERTINE)
    LV.roof(m, porch.buffer(-2.5, join_style="mitre"), [(3.0, top + 1.6)], top + .02)
    # Columns before the walls on both sides of the terrace, and the reliefs beside the steps.
    for p, q in (((14.0, 7.7), (6.4, 31.2)), ((-18.2, 23.3), (-11.0, .7))):
        F, l = between(np.array(p, float), np.array(q, float))
        n = 6
        for i in range(n):
            x = -l / 2 + (i + .5) * l / n
            m.lathe(F.at([x, 0], 2.6), [(.9, 1.0), (.9, 5.4), (.72, 5.6), (.66, top - 3.4), (.85, top - 3.0), (.85, top - 2.8)], 14, TRAVERTINE)
        m.block(F, -l / 2, l / 2, top - 2.8, top, 0, 3.6, TRAVERTINE)
        m.block(F, -l / 2, l / 2, -3.0, 5.0, 0, 3.8, TRAVERTINE)
        rng = np.random.default_rng(1937)
        m.buds(F.at(np.column_stack([rng.uniform(-l / 2 + 1, l / 2 - 1, 30), rng.uniform(1.6, 4.4, 30)]), 3.8), (.7, .2, .6), TRAVERTINE)
    # Bourdelle's France above the steps.
    m.block(Frame((-6.0, 14.5, 0), (0, -1, 0)), -1.4, 1.4, 2.0, 8.2, -1.4, 1.4, TRAVERTINE)
    m.saint(Frame((-6.0, 14.5, 0), (0, -1, 0)), 0, 8.2, 0, 6.2, 1)
    feet = [Point(a + d * t + out * row).buffer(.9, 3) for row in (.9, 8.0, 15.0) for t in np.linspace(1.6, np.linalg.norm(b - a) - 1.6, 7)]
    return shapely.union_all([body, west_low, east_low, *feet])


# --- The mosque ---------------------------------------------------------------------------------------------------------------------------------------

def horseshoe(w, high, x=0.0, y=0.0):
    """A door in the shape of a horseshoe."""
    r = w * .58
    c = y + high - r
    a = np.radians(np.linspace(-32, 212, 13))
    return Polygon([(x - w / 2, y), (x + w / 2, y), *zip(x + r * np.cos(a), c + r * np.sin(a))])


def merlons(m, F, l, y, step=1.1):
    n = max(int(l / step), 1)
    for i in range(n):
        x = -l / 2 + (i + .5) * l / n
        m.block(F, x - .3, x + .3, y, y + .55, -.32, .02, TRAVERTINE)
        m.block(F, x - .15, x + .15, y + .55, y + .9, -.32, .02, TRAVERTINE)


def mosquee(m, plans):
    """Fournez, Mantout and Heubès, 1926, for the Muslims who had died for France: white walls around courts and gardens, green tiles, and a minaret of 33 m. u: to the
    east, v: to the north. z from Rue Geoffroy-Saint-Hilaire; the courts lie 4 m higher."""
    whole = plans["0000000241932714"].buffer(.02)
    up = 4.2
    minaret = box(-30.4, 23.3, -24.8, 29.2)
    diamond = Polygon([(.6, -47.5), (17.2, -32.0), (9.4, -21.5), (-8.2, -21.5), (-17.0, -32.8)])
    prayer = whole.union(diamond).intersection(diamond)
    court = whole.intersection(box(-12.6, -21.5, 13.6, 14.6)).difference(diamond)
    hall = whole.intersection(box(-15.0, 14.6, 15.4, 24.2))
    north = whole.intersection(box(-31, 45.2, 32, 62))
    galleries = PA.less(whole.intersection(box(-32, 10, 33, 45.2)), [court, hall, minaret])
    baths = PA.less(whole.intersection(box(-36, -62, 36, -34)), [prayer])

    def draw(a, b, low, top, n):
        F, l = between(a, b)
        lo = -2.0 if low is None else low
        holes = []
        k = int(l / 4.2)
        floor = up if (a[1] + b[1]) / 2 > -34 else .2
        inside = max(floor, lo) + 1.0
        for i in range(k if l > 3.6 else 0):
            x = -l / 2 + (i + .5) * l / k
            if inside + 3.2 < top - .8:
                q = horseshoe(1.5, 2.7, x, inside + .3)
                holes.append(q)
                m.relief(F, q, -.45, -.42, DARK if i % 3 == 1 else GLASS, sides=False)
                m.relief(F, q.buffer(.22).difference(q), 0, .09, VERDIGRIS if i % 2 else TRAVERTINE)
        wall(m, F, 0, box(-l / 2 - .02, lo, l / 2 + .02, top), holes, .45, TRAVERTINE)
        m.strip(F, -l / 2, l / 2, [(0, top - .5), (.45, top - .45), (.1, top)], VERDIGRIS, ends=False)
        merlons(m, F, l, top)

    def walk(a, b, low, top, n):
        """Around the court of the fountain: arches on thin columns."""
        F, l = between(a, b)
        if low is not None or abs((a + b) / 2 @ [1, 0] - .4) > 9.6 or abs((a[1] + b[1]) / 2) > 11.6 or l < 4:
            return draw(a, b, low, top, n)
        k = max(int(round(l / 2.9)), 1)
        holes = [horseshoe(l / k - .75, 4.4, -l / 2 + (i + .5) * l / k, up) for i in range(k)]
        wall(m, F, 0, box(-l / 2, up - 1, l / 2, top), holes, .5, TRAVERTINE)
        m.strip(F, -l / 2, l / 2, [(0, top - 1.1), (1.0, top - .9), (.0, top)], VERDIGRIS, ends=False)
        q = F.at(np.array([[-l / 2, up], [l / 2, up], [l / 2, top - 1], [-l / 2, top - 1]]), np.full(4, -3.4))
        m.quads([q], [F.n], TRAVERTINE)
    shell(m, [(prayer, 15.6, FLAT, draw), (court, 11.6, FLAT, walk), (hall, 12.6, FLAT, draw), (north, 12.8, FLAT, draw), (galleries, 10.2, FLAT, draw), (baths, 5.4, FLAT, draw)])
    TW.floor(m, box(-8.0, -11.0, 8.8, 11.2), up - .3, up, TRAVERTINE)                                       # the court and its fountain
    m.lathe((.4, .1, 0), [(1.6, up), (1.6, up + .4), (1.3, up + .4), (.3, up + .3), (.25, up + 1.1), (.8, up + 1.3), (.7, up + 1.2), (0, up + 1.2)], 12, TRAVERTINE)
    # Green roofs over the hall of honour, the library and the galleries around the prayer.
    for q, e, r in ((box(-13.0, 15.4, 13.4, 23.2), 12.6, 15.2), (box(-10.6, 48.4, 9.8, 57.6), 12.8, 18.4), (diamond.buffer(-3.6), 15.6, 17.4)):
        first = len(m.f)
        LV.roof(m, q, [(min(3.6, (q.bounds[3] - q.bounds[1]) / 2 - .2), r)], e)
        MO.paint(m, first, VERDIGRIS)
        TW.floor(m, q, e - .2, e, TRAVERTINE)
    m.lathe((.2, -31.4, 0), [(5.6, 15.6), (5.6, 19.4), (5.9, 19.6), (5.9, 19.9), (4.4, 21.6), (2.2, 23.6), (0, 24.6)], 8, VERDIGRIS, True, math.pi / 8)
    m.lathe((.2, -31.4, 0), [(5.3, 15.0), (5.62, 15.6), (5.62, 19.3)], 8, TRAVERTINE, True, math.pi / 8)
    m.lathe((.2, -31.4, 0), [(.12, 24.4), (.3, 25.0), (.1, 25.4), (.2, 25.8), (0, 26.6)], 6, LV.BRONZE)
    # The minaret: a square tower with a net of arches, battlements, and a small tower on top.
    x0, y0, x1, y1 = minaret.bounds
    c, r = np.array([(x0 + x1) / 2, (y0 + y1) / 2]), 2.95
    for n in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        F = Frame((*(c + np.array(n) * r), 0), (*n, 0))
        m.block(F, -r, r, -1.5, 29.0, -.4, 0, TRAVERTINE)
        for y, h in ((8.0, 3.2), (13.6, 3.2)):
            q = horseshoe(1.3, h, 0, y)
            m.relief(F, q, 0, .03, DARK, sides=False)
            m.relief(F, box(-1.5, y - .4, 1.5, y + h + .6).difference(q.buffer(.2)), 0, .12, TRAVERTINE)
        for i in range(6):                                                                                      # the net
            for j in range(3 if i % 2 else 2):
                x, y = (-1.5 + j * 1.5) if i % 2 else (-.75 + j * 1.5), 19.0 + i * 1.15
                q = Point(x, y).buffer(.62, 3)
                m.relief(F, q.buffer(.13, 3).difference(q), 0, .14, TRAVERTINE)
        m.block(F, -r, r, 26.4, 27.4, 0, .06, VERDIGRIS)
        m.ledge(F, -r, r, 28.4, .6, 0, .35, TRAVERTINE)
        merlons(m, F, 2 * r, 29.0, 1.0)
        G = Frame((*(c + np.array(n) * 1.5), 0), (*n, 0))
        m.block(G, -1.5, 1.5, 28.8, 33.4, -.3, 0, TRAVERTINE)
        q = horseshoe(.9, 2.3, 0, 30.0)
        m.relief(G, q, 0, .03, DARK, sides=False)
        m.relief(G, q.buffer(.2).difference(q), 0, .1, VERDIGRIS)
        merlons(m, G, 3.0, 33.4, .75)
    LV.flat(m, box(c[0] - r, c[1] - r, c[0] + r, c[1] + r), 29.0, TRAVERTINE)
    m.lathe((*c, 0), [(1.45, 33.3), (1.3, 34.2), (.7, 34.9), (0, 35.1)], 12, VERDIGRIS)
    m.lathe((*c, 0), [(.05, 35.0), (.32, 35.5), (.05, 35.9), (.22, 36.3), (.04, 36.6), (.12, 36.8), (0, 37.6)], 8, LV.BRONZE)
    return whole.union(diamond).union(minaret)


# --- The arena of Lutetia -----------------------------------------------------------------------------------------------------------------------------------------

def lutece(m, plans):
    """An amphitheatre of the first century, found in 1869 and put up again in 1918: an oval of sand behind a wall of 2.5 m, with rows of seats on both sides of the way in.
    u to the east, v to the north. z from the sand."""
    c, a, b = np.array([-6.0, -4.0]), 24.6, 24.0
    at = lambda t, r: c + np.array([math.cos(t) * (a + r), math.sin(t) * (b + r)])
    span = lambda t0, t1, n: np.radians(np.linspace(t0, t1, n))

    def row(ts, r0, r1, z0, z1, finish=STONE):
        for s, t in zip(ts[:-1], ts[1:]):
            P = [at(s, r0), at(t, r0), at(t, r1), at(s, r1)]
            n = -np.array([math.cos((s + t) / 2), math.sin((s + t) / 2), 0])
            m.quads([[np.array([*P[0], z0]), np.array([*P[1], z0]), np.array([*P[1], z1]), np.array([*P[0], z1])]], [n], finish)
            m.quads([[np.array([*q, z1]) for q in P]], [UP], finish)
    wide = span(-62, 74, 32)                                                                                       # the wall on the side of the garden
    row(wide, 0, .7, -1.0, 2.9)
    row(wide, .1, .6, 2.9, 3.5)
    south, north = span(236, 286, 14), span(80, 104, 9)
    for k in range(17):                                                                                            # the seats
        row(south, 1.2 + k * .95, 1.2 + (k + 1) * .95 + (.1 if k < 16 else 0), k * .52 - .8, .35 + k * .52)
    for k in range(9):
        row(north, 9.0 + k * .95, 9.0 + (k + 1) * .95 + .1, 3.6 + k * .5, 5.3 + k * .42)
    row(span(236, 286, 14), 0, 1.3, -1.0, .4)
    row(span(76, 108, 9), 0, .7, -1.0, 2.6)
    for t in (236, 286):                                                                                            # the walls beside the seats
        t = math.radians(t)
        p, q = at(t, .4), at(t, 17.6)
        for F, l in (between(p, q), between(q, p)):
            s = 1 if F.r[:2] @ (q - p) > 0 else -1
            m.relief(F, Polygon([(-l / 2 * s, -1.0), (l / 2 * s, -1.0), (l / 2 * s, 9.6), (-l / 2 * s, 1.4)]), -.3, .3)
    for t in np.radians([190, 204, 218]):                                                                          # pillars of the stage
        p = at(t, 1.5)
        m.lathe((*p, 0), [(.5, -.5), (.5, .4), (.38, .5), (.34, 2.6), (0, 2.7)], 8)
    ring = lambda ts, r0, r1: Polygon([at(t, r0) for t in ts] + [at(t, r1) for t in ts[::-1]])
    return shapely.union_all([ring(wide, 0, .7), ring(south, 1.2, 18.0), ring(north, 9.0, 18.0), ring(span(76, 108, 9), 0, .7)])


# --- The Front de Seine ------------------------------------------------------------------------------------------------------------------------------------------------

# Each tower in its own dress: the colours of wall and rib, the height of a floor, the distance between the ribs, how far they stand out, the height of the wall under a window.
TOWERS = {
    "0000000000165278": (PAINT, PAINT, 3.0, 2.4, .5, .5), "0000000000165279": (BRICK, BROWN, 3.0, 1.6, .35, 1.2), "0000000000165280": (PAINT, ALUMINIUM, 3.0, 3.6, .9, 1.0),
    "0000000000165289": (ALUMINIUM, ALUMINIUM, 3.2, 1.2, .25, .9), "0000000000165290": (BROWN, BROWN, 3.2, 1.8, .4, 1.1), "0000000000165292": (PAINT, PAINT, 3.0, 4.0, 1.1, .4),
    "0000000000165937": (CLAY, CLAY, 3.05, 1.9, .45, 1.0), "0000000000165938": (PAINT, SMOKE, 3.0, 2.8, .3, 1.2), "0000000000165948": (TRAVERTINE, PAINT, 3.0, 1.5, .5, .9),
    "0000000000165952": (PAINT, BROWN, 3.0, 2.2, .7, .8), "0000000241923044": (PAINT, PAINT, 2.95, 3.3, .8, 1.0), "0000000241923248": (ALUMINIUM, PAINT, 3.4, 1.7, .3, 1.4)}


def seine(m, plans):
    """Lopez and Pottier, 1970 to 1985: a dozen towers of 98 m on a slab above the streets. u to the east, v to the north. z from the streets."""
    parts = []
    for k, g in plans.items():
        wall_, rib, storey, pitch, out, sill = TOWERS[k]

        def draw(a, b, low, top, n, wall_=wall_, rib=rib, storey=storey, pitch=pitch, out=out, sill=sill):
            offices(m, a, b, -1.0, top, storey=storey, pitch=pitch, sill=sill, wall_=wall_, fins=rib, fin=out, base=6.5)
        g = g.buffer(.02)
        parts.append((g, 95.0, FLAT, draw))
        core = g.buffer(-5.0)
        if not core.is_empty:
            TW.floor(m, core, 95.0, 98.5, wall_)
    shell(m, parts)
    LT.on_roof(m, plans["0000000000165279"], 95.6, "archivo", "NIKKO", 2.6, (180, 0), PAINT, inset=1.2, gap=.3)                    # the hotel of 1976
    return shapely.union_all(list(plans.values()))


PLACES = {
    "austerlitz": (653450.0, 6860415.0, 120.0, 34.2, ("0000000253242734", "0000000253242730", "0000000253242732", "0000000241932999")),
    "montparnasse_station": (650100.0, 6860310.0, 139.8, 52.6, ("0000000253232511", "0000000000168797")),
    "montparnasse_wings": (650000.0, 6860190.0, 0.0, 57.0, ("0000002011652315", "0000000241922509")),
    "unesco": (649085.0, 6861260.0, 45.0, 37.5, ("0000000241926681", "0000000241926682", "0000000241925786", "0000000241925596")),
    "tokyo": (648434.0, 6862915.0, 0.0, 34.0, ("0000000000160616", "0000000000160626")),
    "mosquee": (652668.0, 6860419.0, 11.3, 38.0, ("0000000241932714",)),
    "lutece": (652510.0, 6860756.0, 0.0, 45.0, ()),
    "seine": (647420.0, 6861230.0, 0.0, 31.5, tuple(TOWERS)),
}


def build(name, homes, survey, part=0):
    return PA.placed(PLACES[name], globals()[name], homes, survey, part)
