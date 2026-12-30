"""Fire stations around a great court, for bake.py. The tools and the garage come from the other scripts.

Sévigné (7 and 9 rue de Sévigné, 4th): the Hôtel de Chavigny, whose garden front François Mansart drew around 1640; firemen since 1814. A portal with a pediment in a plain house leads into the first court, with
the engines in a low building at its end. Mansart's front stands on the second court, behind it: pilasters in pairs, Tuscan below and Ionic above. Measured in the street survey, the laser scan and photos from
1901 to 2013. Nobody has photographed the way into the second court: the gateway in the low house of number 9 is a guess.
Local coordinates as in fire_stations.py: u along the street to the right of whoever looks at the front, v away from the street, z up from the floor of the first court.
"""
import math

import numpy as np
import shapely
from shapely.geometry import Polygon, box

import fire_stations as FS
import louvre as LV
from churches import BLUE, SLATE, between, plane
from fire_stations import GATE_GREEN, balcony, chimney, segment
from louvre import PAINT
from monuments import SCARLET
from monuments import lettering as spelled
from monuments_east import BRICK
from notre_dame import DARK, GLASS, IRON, LEAD, STONE, UP, WOOD, Frame, disc, wall
from palaces import placed
from stations_brick import chain
from stations_stone import leaf_of, over_gates, panes, party, rect, tall_window, there, zinc_dormer
from stations_yard import arched_gate, quoins, tunnel


# --- Tools --------------------------------------------------------------------------------------------------------------------

MISSING = {"F": [[(6, 10), (0, 10), (0, 0)], [(0, 5), (5, 5)]], "H": [[(0, 0), (0, 10)], [(6, 0), (6, 10)], [(0, 5), (6, 5)]]}


def lettering(m, word, x, y, out, high, finish, F):
    """Like the one of monuments.py, with the two letters that it leaves out."""
    spelled(m, word, x, y, out, high, finish, F)
    for i, letter in enumerate(word):
        for path in MISSING.get(letter, []):
            line = shapely.LineString((np.array(path) + [(i - (len(word) - 1) / 2) * 9.5 - 3, 0]) * high * .1 + [x, y])
            m.relief(F, line.buffer(high * .063, cap_style="square", join_style="mitre"), out, out + .04, finish, sides=False)


def hipped(m, u0, u1, v0, v1, eave, ridge, along="u", ends=(True, True), finish=SLATE, over=.35):
    """A roof over a rectangle, its ridge along u or v, sloped at the ends named in ends."""
    u0, u1, v0, v1 = u0 - over, u1 + over, v0 - over, v1 + over
    if along == "u":
        c, h = (v0 + v1) / 2, (v1 - v0) / 2
        a, b = u0 + (h if ends[0] else 0), u1 - (h if ends[1] else 0)
        p, q = (a, c, ridge), (b, c, ridge)
        faces = [[(u0, v0, eave), (u1, v0, eave), q, p], [(u1, v1, eave), (u0, v1, eave), p, q]]
        faces += [[(u0, v1, eave), (u0, v0, eave), p]] if ends[0] else []
        faces += [[(u1, v0, eave), (u1, v1, eave), q]] if ends[1] else []
    else:
        c, h = (u0 + u1) / 2, (u1 - u0) / 2
        a, b = v0 + (h if ends[0] else 0), v1 - (h if ends[1] else 0)
        p, q = (c, a, ridge), (c, b, ridge)
        faces = [[(u0, v1, eave), (u0, v0, eave), p, q], [(u1, v0, eave), (u1, v1, eave), q, p]]
        faces += [[(u0, v0, eave), (u1, v0, eave), p]] if ends[0] else []
        faces += [[(u1, v1, eave), (u0, v1, eave), q]] if ends[1] else []
    for f in faces:
        plane(m, f, finish)
    soffit = box(u0, v0, u1, v1).difference(box(u0 + over + .2, v0 + over + .2, u1 - over - .2, v1 - over - .2))
    t = shapely.get_coordinates(shapely.get_parts(shapely.constrained_delaunay_triangles(soffit))).reshape(-1, 4, 2)[:, :3]
    m.add(np.dstack([t, np.full(t.shape[:2], eave - .02)]), np.tile(-UP, (len(t), 1)), LEAD)


def street_wall(m, F, x0, x1, top, xs, rows, holes=(), ledges=(), sills=True, ground=3.9, finish=PAINT, vents=()):
    """A plain old house: plaster over a ground floor of stone, bands of stone between the floors. rows: [(foot, height, whether it has a balcony)]."""
    own = list(holes)
    for y, high, rail in rows:
        for x in xs:
            q = tall_window(m, F, x, 1.02, y, high, rail=not rail, lean=True)
            if any(q.intersects(h) for h in holes):
                continue
            own.append(q)
            for s in (-1, 1):
                quoins(m, F, x + s * .51, y - .1, y + high + .25, s, .018, 0, (.34, .22), .42)
            m.block(F, x - .7, x + .7, y - .16, y, -.05, .12)
            if rail:
                balcony(m, F, x, 1.15, y)
    for x, w, y, high in vents:
        q = rect(x - w / 2, x + w / 2, y, y + high)
        own.append(q)
        m.relief(F, q, -.22, -.21, DARK, sides=False)
        for t in np.arange(x - w / 2 + .1, x + w / 2, .14):
            m.block(F, t - .012, t + .012, y, y + high, -.12, -.09, IRON)
    low, high = rect(x0, x1, -1.5, ground), rect(x0, x1, ground, top)
    wall(m, F, 0, low, [q.intersection(low) for q in own if q.intersects(low)], .45)
    wall(m, F, 0, high, [q.intersection(high) for q in own if q.intersects(high)], .45, finish)
    cut = shapely.union_all(list(holes)).buffer(.05) if holes else Polygon()
    m.relief(F, rect(x0, x1, -1.5, .8).difference(cut), -.01, .06)
    m.relief(F, rect(x0, x1, ground - .12, ground + .12).difference(cut), -.01, .12)
    for y in ledges:
        m.relief(F, rect(x0, x1, y - .14, y + .14).difference(cut), -.01, .035)
    m.ledge(F, x0, x1, top - .35, .35, 0, .34)


# --- Caserne Sévigné ----------------------------------------------------------------------------------------------------------

SEVIGNE = (653181.25, 6861910.3, 61.902, 35.45, ("0000000245197645",))
MID, WIDE, CROWN, RISE = 1.2, 2.8, 5.05, .42            # the portal
HOUSE = (-7.86, 7.7, 14.0)                              # the house around it
WAY = (MID - 1.6, MID + 1.6, .6, 7.5)
SHED = (-6.5, 27.4, 8.6, 40.4)                          # the house of the engines
BAYS, GW, GH = (-.55, 4.35), 3.4, 4.0
ROOM, CEILING = (-6.1, 27.9, 8.2, 39.9), 4.45
COURT = 1.12                                            # how high the second court lies
SECOND = 46.9                                           # the way into it
ROWS = [(4.68, 2.55, True), (8.12, 2.5, True), (11.85, 1.35, False)]


def portal(m, F):
    """The gate on the street: an arch between two piers of banded stone, under a pediment."""
    hole = segment(WIDE, CROWN, RISE, MID, 0, 10)
    for x0, x1 in ((-1.38, -.56), (2.96, 3.78)):
        m.block(F, x0 - .05, x1 + .05, -1.2, .95, 0, .30)
        for i in range(12):
            y = .95 + i * .405
            m.block(F, x0, x1, y + .03, y + .375, 0, .26)
            m.block(F, x0 + .04, x1 - .04, y - .03, y + .03, 0, .20)
        m.block(F, x0 - .08, x1 + .08, 5.80, 5.95, 0, .32)
    ring = hole.buffer(.32, join_style="mitre").difference(hole.buffer(.0)).intersection(rect(-.56, 2.96, 0, 9))
    m.relief(F, ring, -.01, .12)
    m.relief(F, rect(-.56, 2.96, 0, 5.95).difference(hole.buffer(.32, join_style="mitre")), -.01, .07)
    a, b = MID - 3.1, MID + 3.1
    m.block(F, a + .55, b - .55, 5.95, 6.12, 0, .24)
    m.ledge(F, a + .2, b - .2, 6.12, .22, 0, .46)
    apex = 7.62
    m.relief(F, Polygon([(a + .4, 6.3), (b - .4, 6.3), (MID, apex - .25)]), 0, .22)
    for s in (-1, 1):
        p, q = np.array([MID + s * 3.1, 6.28]), np.array([MID, apex - .24])
        d = (q - p) / np.linalg.norm(q - p)
        n = np.array([-d[1], d[0]]) * (1 if s > 0 else -1)
        n = n if n[1] > 0 else -n
        for lo, hi, out in ((0, .13, .34), (.13, .24, .50)):
            m.relief(F, Polygon([p + n * lo, q + n * lo, q + n * hi, p + n * hi]), 0, out)
        c = [F.at(p + n * .25, .54), F.at(q + n * .25, .54), F.at(q + n * .25, -.05), F.at(p + n * .25, -.05)]
        plane(m, c, LEAD)
    lettering(m, "SAPEURS-POMPIERS", MID, 6.52, .225, .23, SCARLET, F)
    lettering(m, "LIBERTE EGALITE FRATERNITE", MID, 6.0, .245, .11, DARK, F)
    # A flag on a slanted pole.
    m.block(F, MID - .3, MID + .3, 5.60, 5.66, .05, .5, IRON)
    base, tip = F.at([MID, 5.7], .4), F.at([MID, 8.0], 1.5)
    FS.stem(m, [base, tip], .025, IRON)
    way = tip - base
    for k, finish in enumerate((BLUE, PAINT, SCARLET)):
        p, q = base + way * .93, base + way * .55
        out = F.r * .10 + UP * -.03
        c = [p + out * k * 1.2, p + out * (k + 1) * 1.2, q + out * (k + 1) * 1.2 - UP * .25, q + out * k * 1.2 - UP * .25]
        for w in (1, -1):
            n = np.cross(c[1] - c[0], c[2] - c[0])
            m.quads([c if w > 0 else c[::-1]], [n / np.linalg.norm(n) * w], finish)
    # The two leaves, folded back into the passage.
    for s in (-1, 1):
        G = Frame((MID + s * 1.50, .55 + .75, 0), (-s, 0, 0))
        leaf = Polygon([(-.70, .04), (.70, .04), (.70, 4.55 if s > 0 else 4.9), (-.70, 4.9 if s > 0 else 4.55)])
        m.relief(G, leaf, -.08, 0, BLUE, back=True)
        for y0, y1 in ((.25, 1.0), (1.15, 1.9), (2.05, 2.8), (2.95, 3.6), (3.75, 4.35)):
            for w in (-1, 1):
                q = rect(w * .33 - .24, w * .33 + .24, y0, y1)
                m.relief(G, q.difference(q.buffer(-.05, join_style="mitre")), 0, .03, BLUE)
        for y in (.9, 4.1):
            m.block(G, -.7 if s < 0 else .1, -.1 if s < 0 else .7, y, y + .09, 0, .04, IRON)
    return hole


def pilaster(m, F, x, y, ionic, w=.52, z=0.0):
    """One pilaster: Tuscan from the ground up to 4.8, or Ionic from the first floor to 4.85 above it."""
    if not ionic:
        m.block(F, x - w / 2 - .10, x + w / 2 + .10, y, y + 1.05, z, z + .16)
        m.block(F, x - w / 2 - .13, x + w / 2 + .13, y + 1.05, y + 1.17, z, z + .20)
        m.block(F, x - w / 2 - .07, x + w / 2 + .07, y + 1.17, y + 1.32, z, z + .15)
        m.block(F, x - w / 2, x + w / 2, y + 1.32, y + 4.52, z, z + .10)
        m.block(F, x - w / 2 - .03, x + w / 2 + .03, y + 4.36, y + 4.41, z, z + .12)
        m.block(F, x - w / 2 - .05, x + w / 2 + .05, y + 4.52, y + 4.62, z, z + .15)
        m.block(F, x - w / 2 - .10, x + w / 2 + .10, y + 4.62, y + 4.76, z, z + .19)
        return
    m.block(F, x - w / 2 - .08, x + w / 2 + .08, y, y + .85, z, z + .14)
    m.block(F, x - w / 2 - .11, x + w / 2 + .11, y + .85, y + .94, z, z + .18)
    m.block(F, x - w / 2 - .05, x + w / 2 + .05, y + .94, y + 1.05, z, z + .13)
    m.block(F, x - w / 2 + .02, x + w / 2 - .02, y + 1.05, y + 4.48, z, z + .10)
    m.block(F, x - w / 2 - .05, x + w / 2 + .05, y + 4.66, y + 4.74, z, z + .20)
    for s in (-1, 1):                                          # the scrolls of its capital
        c = F.at([x + s * (w / 2 - .02), y + 4.56], 0)
        m.relief(F, disc(x + s * (w / 2 - .01), y + 4.56, .12, 3), z, z + .17)
        m.relief(F, disc(x + s * (w / 2 - .01), y + 4.56, .05, 2), z + .17, z + .20)
    m.block(F, x - w / 2 + .05, x + w / 2 - .05, y + 4.54, y + 4.66, z, z + .15)


def entablature(m, F, x0, x1, y, ionic, over=()):
    """What lies on the pilasters. Below: a frieze of triglyphs under small blocks. Above: masks and garlands over the windows."""
    m.block(F, x0, x1, y, y + .24, -.02, .12)
    m.block(F, x0, x1, y + .24, y + .30, -.02, .16)
    m.block(F, x0, x1, y + .30, y + .92, -.02, .08)
    n = max(int(round((x1 - x0) / .66)), 1)
    for i in range(n):
        x = x0 + (i + .5) * (x1 - x0) / n
        if not ionic:
            for d in (-.10, 0, .10):
                m.block(F, x + d - .035, x + d + .035, y + .32, y + .86, .08, .13)
            m.block(F, x - .16, x + .16, y + .86, y + .92, .08, .15)
        m.block(F, x - .10, x + .10, y + .95, y + 1.07, .08, .34 if not ionic else .30)
    m.block(F, x0 - .02, x1 + .02, y + .92, y + .97, -.02, .16)
    m.ledge(F, x0 - .02, x1 + .02, y + 1.07, .28, 0, .50)
    LV.flat(m, Polygon([F.at([a, 0], z)[:2] for a, z in ((x0, 0), (x1, 0), (x1, .5), (x0, .5))]), F.o[2] + y + 1.36, LEAD)
    for x in over:
        m.lathe(F.at([x, 0], .10), [(0, y + .36), (.10, y + .42), (.13, y + .58), (.12, y + .72), (.15, y + .80), (0, y + .88)], 8, STONE)
        for s in (-1, 1):
            t = np.linspace(.12, .95, 9)
            m.buds(F.at([[x + s * a, y + .68 - .22 * math.sin((a - .1) / .85 * math.pi)] for a in t], .12), (.06, .06, .07))


def mansart(m, F, x0, x1, bays, corners=(False, False), doors=(), blind=()):
    """A length of the great front, two orders high. bays: middles of its windows; between them stand two pilasters each. corners: whether a pair stands at the ends as well."""
    holes, w = [], 1.6
    for i, x in enumerate(bays):
        for k, (y, high) in enumerate(((1.28, 3.2), (6.72, 3.78))):
            q = rect(x - w / 2, x + w / 2, y, y + high)
            if (i, k) in blind:
                m.relief(F, q.difference(q.buffer(-.12, join_style="mitre")), 0, .05)
                m.relief(F, q.buffer(-.12, join_style="mitre"), 0, .01, PAINT, sides=False)
                continue
            if i in doors and k == 0:
                q = rect(x - w / 2, x + w / 2, .15, 4.48)
                panes(m, F, x - w / 2, x + w / 2, 2.75, 4.48, 4, 4, -.36, .035, PAINT)
                m.block(F, x - w / 2, x + w / 2, 2.6, 2.75, -.4, -.28, PAINT)
                m.relief(F, rect(x - w / 2, x + w / 2, .15, 2.6), -.6, -.59, DARK, sides=False)
                for t in (-1, 1):
                    leaf_of(m, F, x + t * w / 4, w / 2, 2.6, -.36, GATE_GREEN)
                for s in range(2):
                    m.block(F, x - 1.2 + s * .1, x + 1.2 - s * .1, -.6, s * .15, 0, .75 - s * .35)
            else:
                half = y + high * .60                          # a cross of wood, small panes
                m.relief(F, q, -.40, -.39, GLASS, sides=False)
                panes(m, F, x - w / 2, x + w / 2, y, half - .05, 4, 4, -.38, .03, PAINT)
                panes(m, F, x - w / 2, x + w / 2, half + .05, y + high, 4, 3, -.38, .03, PAINT)
                m.block(F, x - w / 2, x + w / 2, half - .06, half + .06, -.38, -.29, PAINT)
                m.block(F, x - .05, x + .05, y, y + high, -.38, -.29, PAINT)
                if k == 1 and i % 2 == 0:
                    balcony(m, F, x, w, y - .05, -.16)
            holes.append(q)
            m.relief(F, q.buffer(.16, join_style="mitre").difference(q), -.01, .055)
            if k == 0:
                m.block(F, x - w / 2 - .16, x + w / 2 + .16, y - .14, y, -.05, .12)
    wall(m, F, 0, rect(x0, x1, -1.5, 12.2), holes, .45)
    cut = [(x - w / 2 - .2, x + w / 2 + .2) for i, x in enumerate(bays) if i in doors]
    ends = sorted([x0, x1, *[c for d in cut for c in d]])
    for a, b in zip(ends[::2], ends[1::2]):
        if b - a > .05:
            m.block(F, a, b, -1.4, .95, -.01, .09)
            m.block(F, a, b, .95, 1.07, -.01, .13)
    pairs = [(a + b) / 2 for a, b in zip(bays[:-1], bays[1:])]
    pairs += [x0 + .74] if corners[0] else []
    pairs += [x1 - .74] if corners[1] else []
    for x in pairs:
        for s in (-.44, .44):
            pilaster(m, F, x + s, 0, False)
            pilaster(m, F, x + s, 6.12, True)
        m.block(F, x - .13, x + .13, 8.0, 9.9, 0, .03)
    for x, on in ((x0 + .24, not corners[0]), (x1 - .24, not corners[1])):
        if on:
            pilaster(m, F, x, 0, False, .36)
            pilaster(m, F, x, 6.12, True, .36)
    entablature(m, F, x0, x1, 4.76, False)
    entablature(m, F, x0, x1, 10.86, True, bays)


def caserne_sevigne(m, plans):
    F = Frame((0, 0, 0), (0, -1, 0))
    # The house on the street with the portal.
    a, b, top = HOUSE
    q = portal(m, F)
    grille = rect(-3.78, -2.45, 1.0, 3.05)
    m.relief(F, grille, -.3, -.29, GLASS, sides=False)
    for x in np.arange(-3.7, -2.45, .15):
        m.block(F, x - .012, x + .012, 1.0, 3.05, -.10, -.075, IRON)
    m.block(F, -3.78, -2.45, 1.95, 1.99, -.11, -.07, IRON)
    street_wall(m, F, a, b, top, (-6.42, -2.95, 1.0, 5.2), [ROWS[0]], [q, grille, rect(.3, 1.7, 5, 7.6)], (7.7, 11.3), vents=[(-6.75, 1.35, 2.6, .5)])
    for y, high, rail in ROWS[1:]:                                                     # above the pediment
        for x in (-6.42, -2.95, 1.0, 5.2):
            hole = tall_window(m, F, x, 1.02, y, high, .03, rail=not rail, deep=.02)
            m.relief(F, hole.buffer(.2, join_style="mitre").difference(hole), 0, .06)
            m.block(F, x - .7, x + .7, y - .16, y, 0, .16)
            if rail:
                balcony(m, F, x, 1.15, y, .05)
    m.lathe(F.at([5.95, 0], .10), [(.055, -.2), (.055, top - .3)], 8, PAINT)
    B = Frame((0, 7.5, 0), (0, 1, 0))
    back = [segment(WIDE + .2, 4.6, .4, -MID, 0, 8), rect(4.4, 5.4, 0, 2.5)]
    m.relief(B, back[1], -.3, -.29, GATE_GREEN, sides=False)
    street_wall(m, B, -11.0, 6.6, top, (-8.7, -5.2, -1.2, 2.6, 5.0), [(4.9, 2.1, False), (8.3, 2.1, False), (11.7, 1.4, False)], back, (7.7, 11.3), vents=[(-5.6, 1.6, 2.2, .7), (2.4, 1.3, 1.2, 1.5), (-8.6, 1.6, 1.0, 1.9)])
    party(m, (a, 7.5), (a, 0), top + .4)
    hipped(m, a, 11.0, 0, 7.5, top, 17.3, "u", (False, False))
    m.relief(Frame((a, 3.75, 0), (-1, 0, 0)), Polygon([(-3.75, 13), (3.75, 13), (3.75, top + .4), (0, 17.8), (-3.75, top + .4)]), -.35, 0, PAINT, back=True)
    tunnel(m, *WAY, 4.95)
    for x in (-7.1, 3.1):
        chimney(m, x, 4.4, 15.5, 19.6, 2.2, .7)
    # The corner house, which stands out into the street, and the long wing after it.
    p = [(7.7, 0), (8.6, -4.05), (19.75, -3.62), (40.8, -1.0), (56.6, 1.15)]
    G, l = between(p[0], p[1])
    door = rect(-l / 2 + .5, -l / 2 + 1.55, 0, 3.0)
    m.relief(G, door, -.3, -.29, GATE_GREEN, sides=False)
    street_wall(m, G, -l / 2, l / 2, top, (-1.0, 1.15), ROWS, [door], (7.7, 11.3))
    G, l = between(p[1], p[2])
    street_wall(m, G, -l / 2, l / 2, top, [-l / 2 + 1.6 + i * 2.65 for i in range(4)], ROWS, (), (7.7, 11.3), vents=[(-3.2, 1.4, 2.7, .5), (1.6, 1.0, 2.7, .5)])
    G, l = between(p[2], p[3])
    street_wall(m, G, -l / 2, l / 2, 13.2, [-l / 2 + 1.7 + i * 2.95 for i in range(7)], [(5.0, 2.4, False), (8.9, 2.4, False)], (), (7.9,), vents=[(-7, 1.2, 2.6, .5), (0, 1.2, 2.6, .5), (6.6, 1.2, 2.6, .5)])
    # Number 9: a low house with the gateway to the second court.
    G, l = between(p[3], p[4])
    mid = SECOND - (p[3][0] + p[4][0]) / 2
    q = segment(3.2, 4.1, .45, mid, .1, 8)
    m.relief(G, q.buffer(.3, join_style="mitre").difference(q).intersection(rect(-99, 99, 0, 99)), 0, .08)
    street_wall(m, G, -l / 2, l / 2, 9.4, [x for x in (-6.3, -3.4, 0.0, 3.0, 6.2)], [(5.6, 2.2, False)], [q], (5.1,), vents=[(-5.2, 1.2, 2.2, .8), (3.9, 1.2, 2.2, .8)], ground=4.75)
    C = Frame((0, 7.75, COURT), (0, 1, 0))
    q = segment(3.2, 3.85, .45, -SECOND, 0, 10)
    street_wall(m, C, -52.0, -40.4, 8.3, (-50.4, -SECOND, -43.2), [(4.95, 1.9, False)], [q], (), ground=4.2)
    tunnel(m, SECOND - 1.75, SECOND + 1.75, .75, 7.4, 3.95, .75)
    for s in (-1, 1):
        L = Frame((SECOND + s * 1.62, 1.75, .25), (-s, 0, 0))
        m.relief(L, rect(-.75, .75, .04, 3.7), -.07, 0, GATE_GREEN, back=True)
        for y0, y1 in ((.2, 1.2), (1.35, 2.35), (2.5, 3.5)):
            z = rect(-.62, .62, y0, y1)
            m.relief(L, z.difference(z.buffer(-.06, join_style="mitre")), 0, .03, GATE_GREEN)
    plane(m, [(40.4, -1.5, 9.3), (56.7, .7, 9.3), (56.4, 4.4, 11.6), (40.4, 3.2, 11.6)], SLATE)
    plane(m, [(52.2, 8.2, 9.35), (40.4, 8.2, 9.35), (40.4, 3.2, 11.6), (52.2, 4.2, 11.6)], SLATE)
    LV.flat(m, Polygon([(51.8, 8.2), (56.2, 8.6), (56.4, 4.4), (51.8, 4.2)]), 9.4, LEAD)
    party(m, (56.6, 1.15), (55.97, 16), 9.4)
    m.relief(Frame((40.6, 3.2, 0), (1, 0, 0)), Polygon([(-4.4, 8), (4.5, 8), (4.5, 13), (0, 17.0), (-4.4, 13)]), -.3, 0, PAINT)
    # Mansart's front around the second court.
    A = Frame((20.0, 23.8, COURT), (1, 0, 0))
    bays = [-7.72 + i * 3.88 for i in range(5)]
    mansart(m, A, -9.8, 9.8, bays, doors=(4,))
    A = Frame((0, 14.0, COURT), (0, 1, 0))                               # x runs against u
    mansart(m, A, -30.35, -20.0, (-27.9, -24.75, -21.6), (True, False), blind=((1, 0),), doors=(2,))
    A = Frame((30.35, 10.55, COURT), (1, 0, 0))
    mansart(m, A, -3.45, 3.45, (-1.65, 1.1), (False, True), blind=((0, 0),))
    A = Frame((0, 7.1, COURT), (0, 1, 0))
    mansart(m, A, -40.5, -30.35, (-38.3, -34.9, -31.6), doors=(1,))
    A = Frame((0, 33.65, COURT), (0, -1, 0))
    mansart(m, A, 20.0, 26.0, (21.35, 24.0), (False, True), blind=((1, 0),))
    A = Frame((26.0, 37.3, COURT), (1, 0, 0))
    mansart(m, A, -3.65, 3.65, (-1.1, 2.1), (True, False))
    e = COURT + 12.2
    hipped(m, 10.8, 20.2, 7.5, 41.0, e, 17.35, "v", (False, False))
    hipped(m, 8.8, 30.3, -3.7, 14.0, e + .1, 19.1, "u", (True, True))
    hipped(m, 30.0, 40.6, -2.0, 7.1, e, 17.3, "u", (False, False))
    hipped(m, 14.0, 26.0, 33.7, 41.0, e, 17.3, "u", (False, True))
    for v in (16.3, 20.0, 23.8, 27.6, 31.3):
        zinc_dormer(m, Frame((19.3, v, 0), (1, 0, 0)), 0, e + .35, 0, .8, 1.25, 2.2)
    for u in (22.6, 26.4):
        zinc_dormer(m, Frame((u, 13.0, 0), (0, 1, 0)), 0, e + .4, 0, .8, 1.25, 2.4)
    for u in (12.0, 15.2, 18.4, 21.6, 24.8):
        zinc_dormer(m, Frame((u, -2.5, 0), (0, -1, 0)), 0, e + .45, 0, .8, 1.25, 2.2)
    zinc_dormer(m, Frame((29.4, 10.0, 0), (1, 0, 0)), 0, e + .4, 0, .8, 1.25, 2.2)
    zinc_dormer(m, Frame((22.8, 34.6, 0), (0, -1, 0)), 0, e + .4, 0, .8, 1.25, 2.2)
    for u, v in ((15.4, 12.0), (15.4, 34.5), (24.0, 3.0), (34.0, 3.2), (12.0, 2.5)):
        chimney(m, u, v, 15.5, 20.8, 2.0, .7)
    party(m, (26.0, 41.0), (10.8, 41.0), 14.0)
    party(m, (10.8, 41.0), (10.8, 28.0), 14.0)
    # The back of the wing on the first court.
    K = Frame((10.8, 17.6, 0), (-1, 0, 0))
    q = [rect(-3.2, -2.0, 0, 2.6), rect(6.0, 7.2, 0, 2.6)]
    for h in q:
        m.relief(K, h, -.3, -.29, GATE_GREEN, sides=False)
    street_wall(m, K, -10.1, 10.1, e, (-8.3, -5.2, .4, 3.4, 8.6), [(4.9, 2.1, False), (8.6, 2.1, False)], q, (7.9,), vents=[(-7.0, 1.4, 1.1, 1.7), (.6, 1.4, 1.1, 1.7), (3.6, 1.4, 1.1, 1.7)])
    # On the left the old wall of the prison of la Force: brick panels between chains of stone.
    K = Frame((-6.6, 17.6, 0), (1, 0, 0))
    m.relief(K, rect(-10.1, 22.8, -1.5, 13.0), -.4, 0, PAINT)
    for i in range(6):
        x = -8.6 + i * 3.5
        m.relief(K, rect(x - .55, x + .55, 5.2, 11.6), 0, .012, BRICK, sides=False)
        for s in (-1, 1):
            chain(m, K, x + s * .55, 4.6, 11.9, s, 0, (.52, .34), .42, .03)
            m.relief(K, rect(*sorted((x + s * 1.1, x + s * 2.4)), 5.6, 11.2).difference(rect(*sorted((x + s * 1.18, x + s * 2.32)), 5.68, 11.12)), 0, .03)
    for y in (4.45, 12.1):
        m.block(K, -10.1, 22.8, y, y + .22, 0, .07)
    m.block(K, -10.1, 22.8, 13.0, 13.12, -.45, .10, STONE)
    # A roof on posts along that wall.
    plane(m, [(-3.3, 9.0, 3.5), (-3.3, 20.2, 3.5), (-6.6, 20.2, 4.75), (-6.6, 9.0, 4.75)], LEAD)
    m.quads([[(-6.6, 9.0, 4.68), (-6.6, 20.2, 4.68), (-3.3, 20.2, 3.43), (-3.3, 9.0, 3.43)]], [-UP], WOOD)
    m.block(Frame((-3.3, 14.6, 0), (1, 0, 0)), -5.6, 5.6, 3.36, 3.54, -.08, .02, WOOD)
    for v in (9.2, 14.6, 20.0):
        m.lathe((-3.6, v, 0), [(.12, -.3), (.12, .1), (.06, .2), (.055, 3.3), (.11, 3.4)], 8, IRON)
    # The house of the engines at the end of the court: timber and glass, two gateways.
    u0, v0, u1, v1 = SHED
    S = Frame((0, v0, 0), (0, -1, 0))
    holes = [rect(x - GW / 2, x + GW / 2, 0, GH) for x in BAYS]
    side = rect(-5.6, -4.5, 0, 2.6)
    m.relief(S, side, -.12, -.11, GATE_GREEN, sides=False)
    wall(m, S, 0, rect(u0, 10.9, -1.5, 4.75), [*holes, side], .45, WOOD)
    for x in (u0 + .15, BAYS[0] - GW / 2 - .2, (BAYS[0] + BAYS[1]) / 2, BAYS[1] + GW / 2 + .2, 8.5, 10.7):
        m.block(S, x - .13, x + .13, -.2, 4.6, 0, .07, WOOD)
    m.block(S, u0, 10.9, GH + .12, GH + .32, 0, .09, WOOD)
    m.block(S, u0, 10.9, 4.55, 4.75, -.1, .35, LEAD)
    lettering(m, "DEPART ATTELE", BAYS[1], GH + .40, .01, .16, PAINT, S)
    lettering(m, "DEPART A BRAS", BAYS[0], GH + .40, .01, .16, PAINT, S)
    for x in BAYS:                                                                      # four leaves each, folded back inside
        for s in (-1, 1):
            for k in range(2):
                L = Frame((x + s * (GW / 2 + .06 + k * .07), v0 + .5 + .42, 0), (-s, 0, 0))
                m.relief(L, rect(-.41, .41, .04, GH - .05), -.05, 0, GATE_GREEN, back=True)
                if k == 0:
                    panes(m, L, -.32, .32, 2.2, GH - .2, 2, 4, 0, .03, GATE_GREEN)
                    z = rect(-.32, .32, .25, 2.0)
                    m.relief(L, z.difference(z.buffer(-.05, join_style="mitre")), 0, .025, GATE_GREEN)
    plane(m, [(u0, v0 - .35, 4.75), (11.0, v0 - .35, 4.75), (11.0, v1 + .2, 7.2), (u0, v1 + .2, 7.2)], LEAD)
    for x in BAYS:
        c = [(x - 1.3, 31.0, 0), (x + 1.3, 31.0, 0), (x + 1.3, 35.0, 0), (x - 1.3, 35.0, 0)]
        plane(m, [(p, q, 4.75 + (q - v0 + .35) * 2.45 / (v1 - v0 + .55) + .12) for p, q, _ in c], GLASS)
    arch = {x: h for x, h in zip(BAYS, holes)}
    FS.garage(m, ROOM, BAYS, lambda x: arch[x], CEILING, (1.9,), (6.8,), (-4.8, 38.6), 34.0, GATE_GREEN, v0 + .45)
    # The low row on the north side of the second court.
    row = Polygon([(51.8, 15.6), (55.97, 16), (54.46, 29.0), (53.84, 33.8), (52.84, 42.4), (44.8, 42.0), (45.6, 35.2), (50.0, 35.2), (50.2, 33.0)])
    c = np.array(shapely.geometry.polygon.orient(row, 1.0).exterior.coords)
    for a, b in zip(c[:-1], c[1:]):
        G, l = between(a, b)
        G = Frame((*G.o[:2], COURT), G.n)
        holes = []
        if l > 6 and G.n[0] < -.5:
            for x in np.arange(-l / 2 + 2.2, l / 2 - 1.5, 3.6):
                h = rect(x - 1.25, x + 1.25, 0, 2.7)
                holes.append(h)
                m.relief(G, h, -.2, -.19, GATE_GREEN, sides=False)
                panes(m, G, x - 1.1, x + 1.1, 1.6, 2.55, 6, 3, -.19, .03, GATE_GREEN)
        wall(m, G, 0, rect(-l / 2, l / 2, -1.5, 3.6), holes, .3, PAINT)
        m.block(G, -l / 2, l / 2, 3.45, 3.62, -.1, .2, LEAD)
    LV.flat(m, row, COURT + 3.62, LEAD)
    free = shapely.union_all([rect(WAY[0], WAY[1], -1, 8), rect(ROOM[0], ROOM[2], ROOM[1], ROOM[3]), *[rect(x - GW / 2, x + GW / 2, v0 - 1, ROOM[1] + .2) for x in BAYS], rect(SECOND - 1.6, SECOND + 1.6, -2, 9)])
    street = Polygon([(-7.86, 0), (7.7, 0), (8.6, -4.05), (19.75, -3.62), (40.8, -1.0), (56.6, 1.15), (56.2, 8.6), (40.5, 7.4), (30.35, 7.1), (30.35, 14), (20.0, 14), (20.0, 33.65), (26, 33.65), (26, 41), (10.8, 41), (10.8, 7.5), (-7.86, 7.5)])
    return shapely.union_all([street, rect(u0, 10.9, v0, v1), row, rect(-7.0, -6.6, 7.5, v1)]).buffer(.01).difference(free)


# --- All of them --------------------------------------------------------------------------------------------------------------

PLACES = {"caserne_sevigne": SEVIGNE}

FS.register("caserne_sevigne", SEVIGNE, shapely.union_all([rect(MID - 1.65, MID + 1.65, -.05, 7.6), rect(-6.6, 10.8, 7.45, SHED[1] + .1), rect(ROOM[0], ROOM[2], SHED[1], ROOM[3] + .1)]), [[(MID - 1.4, -.1), (MID + 1.4, -.1)]], [])
FS.register("caserne_sevigne/9", SEVIGNE, rect(SECOND - 1.75, SECOND + 1.75, -.35, 7.9), [[(SECOND - 1.4, -.4), (SECOND + 1.4, -.4)], [(SECOND + 1.4, 8.0), (SECOND - 1.4, 8.0)]], [])


def walks(name):
    """What stops a car or a person besides the houses. Quads in Lambert 93."""
    q = over_gates([(MID, WIDE, CROWN - .3)], (WAY[0], 7.4, WAY[1], 7.5), 4.95, 14.0)
    q.append([(WAY[0], 0, 4.95), (WAY[1], 0, 4.95), (WAY[1], 7.5, 4.95), (WAY[0], 7.5, 4.95)])
    q += [[(x - GW / 2, SHED[1], GH), (x + GW / 2, SHED[1], GH), (x + GW / 2, SHED[1], 5.0), (x - GW / 2, SHED[1], 5.0)] for x in BAYS]
    q.append([(ROOM[0], SHED[1], CEILING), (ROOM[2], SHED[1], CEILING), (ROOM[2], ROOM[3], CEILING), (ROOM[0], ROOM[3], CEILING)])
    a, b = SECOND - 1.75, SECOND + 1.75
    q += [[(a, v, z), (b, v, z), (b, v, 9.0), (a, v, 9.0)] for v, z in ((-.2, 4.1), (7.7, 4.7))]
    q.append([(a, -.2, 4.7), (b, -.2, 4.7), (b, 7.7, 4.7), (a, 7.7, 4.7)])
    return there(q, PLACES[name])


def build(name, homes, survey, part=0):
    return placed(PLACES[name], globals()[name], homes, survey, part)
