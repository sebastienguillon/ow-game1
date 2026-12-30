"""Small sights that belong to no other script, for bake.py: the water towers of Montmartre, the mill of Ivry, what is left of the castles of Longchamp and Conflans, the wall of Philippe Auguste,
two stations of the Petite Ceinture, the seminary of Saint-Sulpice, the barracks on Place Monge, the mark of the meridian, Daubenton with his sheep and the Indian pavilion of 1878.

Ground plans from the register, heights from the laser scan, the rest from photos. Local coordinates (m): u points out of the front named in PLACES, v to the left of whoever comes out of it, z up.
"""
import numpy as np
import shapely
from shapely.geometry import LineString, Point, Polygon, box

import churches_parish as CP
import churches_quarters as CZ
import figures
import fronts as FR
import mansions as HM
import pedestals as PD
import town_halls as HV
import town_halls_more as HX
from churches import GOLD, SLATE, between, plane, round_top
from fire_stations import GATE_GREEN
from fronts import figure, grille, steep
from louvre import PAINT, balustrade
from mansions import FLAT, block, chimneys, mansard, whole_of
from monuments import limb
from monuments_east import BRICK
from monuments_west import PANE
from notre_dame import DARK, GLASS, IRON, LEAD, STONE, UP, WOOD, Frame, disc
from pedestals import FRONT, circle, ellipsoid, moulded, turned, vase
from town_halls import DORMERS, bell, clock
from town_halls_more import steps
from towers import BROWN

USES = (FR, HM, PD, HV, HX, CZ, CP)
MARBLE, ROCK = 19, 28
arr = lambda *q: np.array(q, float)


def sector(r0, r1, a0, a1, n=6):
    a = np.linspace(a0, a1, n)
    return Polygon([*np.column_stack([r1 * np.cos(a), r1 * np.sin(a)]), *np.column_stack([r0 * np.cos(a), r0 * np.sin(a)])[::-1]])


def opening(m, F, q, frame, z=.0, out=.08, fill=DARK, sill=True):
    """A window in a wall that is curved or crooked: a frame that stands out, and dark within."""
    x0, y0, x1, y1 = q.bounds
    m.relief(F, q.buffer(frame, join_style="mitre").difference(q), z - .25, z + out, fill if frame < 0 else STONE)
    m.relief(F, q, z - .2, z + .015, fill)
    if sill:
        m.block(F, x0 - frame - .06, x1 + frame + .06, y0 - frame - .02, y0 - frame + .1, z - .2, z + out + .08, STONE)


# --- Montmartre ------------------------------------------------------------------------------------------------------------------------------------------

def water_tower(m, plans, site):
    """The white tower of 1927 on Rue du Mont-Cenis: a shaft that narrows in a long curve, and the tank on its head."""
    white, sides = PAINT, 40
    profile = [(5.95, 0.0), (5.95, .9), (5.75, 1.0), (5.55, 2.6), (5.3, 5.5), (5.05, 9.0), (4.82, 13.0), (4.65, 17.5), (4.55, 21.5), (4.6, 24.0), (4.75, 26.0), (5.05, 27.6), (5.6, 29.0), (6.25, 29.9)]
    r = lambda y: float(np.interp(y, [p[1] for p in profile], [p[0] for p in profile]))
    m.lathe((0, 0, -1.0), [(5.95, 0), *((a, h + 1.0) for a, h in profile)], sides, white)
    m.lathe((0, 0, 29.8), [(6.3, 0), (6.75, .35), (6.75, .55), (6.95, .65), (6.95, .95), (6.45, 1.05), (6.45, 6.3), (6.6, 6.35), (6.6, 6.55), (6.95, 6.85), (6.95, 7.1), (6.7, 7.2), (6.7, 8.2), (6.3, 8.2), (6.3, 7.6), (4.2, 8.75), (4.2, 9.6), (4.35, 9.65), (4.35, 9.8), (0, 10.5)], sides, white, flat=False)
    for k in range(60):                                                             # the small consoles under both rings
        F = turned(k * 6)
        for y, z in ((30.15, 6.45), (36.35, 6.5)):
            m.block(F, -.12, .12, y, y + .32, z, z + .42, white)
    for k in range(16):
        m.block(turned(k * 22.5 + 11.25), -.55, .55, 38.0, 38.35, 6.32, 6.72, white)
        if k % 2:
            m.block(turned(k * 22.5), -.14, .14, 37.35, 37.75, 6.6, 7.5, white)
    for k in range(8):
        a = k * 45.0
        for e in (-1, 1):                                                          # a pair of ribs between two rows of windows
            t = np.radians(a + 22.5 + e * 5.2)
            y = arr(1.0, 4, 8, 12, 17, 21.5, 24.8)
            limb(m, np.column_stack([(np.interp(y, [p[1] for p in profile], [p[0] for p in profile]) + .0) * np.cos(t), (np.interp(y, [p[1] for p in profile], [p[0] for p in profile])) * np.sin(t), y]), [.17] * 7, white, 5)
        for y, w, h, top in ((5.2, .85, 3.0, 0), (12.2, .85, 2.8, 0), (18.6, .8, 2.9, 1)):
            F = turned(a).moved(z=r(y + h / 2) + .02)
            q = round_top(w, h, 0, y) if top else box(-w / 2, y, w / 2, y + h)
            m.relief(F, q.buffer(.32, join_style="mitre").difference(q), -.3, .1, white)
            m.relief(F, q, -.25, .03, DARK)
            m.block(F, -w / 2 - .4, w / 2 + .4, y - .5, y - .3, -.3, .2, white)
            for e in (-1, 1):
                m.block(F, e * (w / 2 + .12) - .09, e * (w / 2 + .12) + .09, y - .95, y - .5, -.3, .14, white)
        for e in (-1, 0, 1):
            F = turned(a + e * 10.5).moved(z=4.72)
            m.relief(F, box(-.24, 24.6, .24, 25.7), -.2, .04, DARK)
            m.relief(F, box(-.34, 24.5, .34, 25.8).difference(box(-.24, 24.6, .24, 25.7)), -.2, .1, white)
    F = turned(0).moved(z=5.78)
    q = box(-.7, .0, .7, 2.5)
    m.relief(F, q.buffer(.25).difference(q), -.3, .25, white)
    m.relief(F, q, -.2, .1, GATE_GREEN)
    limb(m, [(0, 0, 39.5), (0, 0, 44.8)], (.07, .04), IRON, 5)
    for y in (42.0, 43.0, 44.0):
        m.block(FRONT, -.6, .6, y, y + .05, -.03, .03, IRON)
    return circle(5.95, 32)


def chateau_deau(m, plans, site):
    """The octagon of 1835 on Place Jean-Baptiste-Clément: plain walls under a frieze of pierced stone, and on the side of the garden a fountain like the front of a Renaissance chapel."""
    o, r = arr(-6.2, 0.0), 4.55
    ring = circle(r, 8, o)
    moulded(m, ring, [(.1, -1.0), (.1, .6), (.0, .65), (.0, 4.1), (.16, 4.2), (.16, 4.4), (.0, 4.5), (.0, 6.25), (.12, 6.35), (.12, 6.55), (.3, 6.75), (.42, 6.95), (.42, 7.1), (.1, 7.15)], STONE)
    q = np.array(shapely.geometry.polygon.orient(ring, 1.0).exterior.coords)
    for k, (a, b) in enumerate(zip(q[:-1], q[1:])):
        F, l = between(a, b)
        if F.n[0] > .9:
            continue
        field = box(-l / 2 + .5, 4.62, l / 2 - .5, 6.15)
        m.relief(F, box(-l / 2, 4.5, l / 2, 6.3).difference(field), .0, .1, STONE)
        w, h = (l - 1.0) / 4, 1.53 / 2
        for i in range(4):
            for j in range(2):
                c = box(-l / 2 + .5 + i * w, 4.62 + j * h, -l / 2 + .5 + (i + 1) * w, 4.62 + (j + 1) * h)
                x0, y0, x1, y1 = c.bounds
                cross = shapely.union_all([LineString([(x0, y0), (x1, y1)]).buffer(.07, cap_style="flat"), LineString([(x0, y1), (x1, y0)]).buffer(.07, cap_style="flat"), disc((x0 + x1) / 2, (y0 + y1) / 2, .15, 3)])
                m.relief(F, c.difference(c.buffer(-.06, join_style="mitre")).union(cross).intersection(c), .005, .09, STONE)
        m.relief(F, field, .0, .004, DARK, sides=False)
        if k == 5:                                                                                             # the door of the brotherhood of the vineyard
            q2 = box(-.75, .0, .75, 2.5)
            m.relief(F, q2.buffer(.22, join_style="mitre").difference(q2).intersection(box(-3, 0, 3, 9)), 0, .12, STONE)
            m.relief(F, q2, 0, .03, WOOD)
            m.block(F, -1.25, 1.25, 2.95, 3.15, 0, .3, STONE)
    n = 8
    a = np.arange(n) * 2 * np.pi / n + np.pi / n
    c = lambda f, s, z: (o[0] + s * np.cos(f), o[1] + s * np.sin(f), z)
    for p, t in zip(a, np.roll(a, -1)):                                                                 # a low roof of zinc, a rib over each edge
        for (s0, z0), (s1, z1) in zip(((5.0, 7.08), (2.4, 8.05)), ((2.4, 8.05), (.25, 8.9))):
            plane(m, [c(p, s0, z0), c(t, s0, z0), c(t, s1, z1), c(p, s1, z1)], LEAD)
        limb(m, [c(p, 5.0, 7.12), c(p, 2.4, 8.1), c(p, .2, 8.95)], (.06, .06, .05), LEAD, 4)
        g = np.linspace(0, 1, 15)[:-1, None]
        m.buds(arr(c(p, 5.0, 7.2)) * (1 - g) + arr(c(t, 5.0, 7.2)) * g, (.1, .1, .16), LEAD)                          # small palms along the eaves
    m.lathe((*o, 8.8), [(.3, 0), (.3, .25), (.1, .4), (.14, .6), (0, .85)], 8, LEAD)
    F, w = FRONT.moved(z=.05), 1.75
    hole = round_top(1.9, 3.3, 0, .75, 9)
    m.relief(F, Polygon([(-w, -1.0), (w, -1.0), (w, 6.45), (0, 7.55), (-w, 6.45)]).difference(hole), -2.9, 0, STONE)
    m.relief(F, hole, -1.1, -1.0, ROCK)
    m.relief(F, hole.buffer(.24).difference(hole).intersection(box(-3, 3.0, 3, 9)), 0, .1, STONE)
    for e in (-1, 1):
        for x, y0, y1 in ((1.48, .75, 3.95), (1.3, 5.0, 6.05)):
            m.block(F, e * x - .2, e * x + .2, y0, y1, 0, .13, STONE)
            m.block(F, e * x - .26, e * x + .26, y1, y1 + .18, 0, .2, STONE)
        figure(m, F, e * 1.32, 4.95, .2, 1.05, "gown_rest", luck=e > 0, turn=e * 14)
        m.buds(F.at([(e * .98, 3.55)], [.04]), (.17, .17, .1), STONE)
        m.block(F, e * 1.1 - .1, e * 1.1 + .1, .75, 3.1, -.9, -.6, STONE)
        for z0, z1 in ((-2.8, .3),):
            plane(m, [(z1, e * 2.0, 6.42), (z0, e * 2.0, 6.42), (z0, 0, 7.72), (z1, 0, 7.72)], LEAD)
    m.block(F, -w - .1, w + .1, -1.0, .75, -.3, .25, STONE)
    m.ledge(F, -w, w, 4.2, .45, 0, .24, STONE)
    m.relief(F, box(-.95, 5.0, .95, 6.0), 0, .07, STONE)
    m.relief(F, box(-1.03, 4.92, 1.03, 6.08).difference(box(-.95, 5.0, .95, 6.0)), 0, .12, STONE)
    for y in np.arange(5.12, 5.95, .11):
        m.block(F, -.82, .82 - .3 * (y % .3), y, y + .025, .07, .074, IRON)
    m.ledge(F, -w, w, 6.2, .3, 0, .22, STONE)
    for e in (-1, 1):
        q = Polygon([(e * (w + .2), 6.5), (e * (w + .2), 6.72), (0, 7.9), (0, 7.62)])
        m.relief(F, shapely.geometry.polygon.orient(q, 1.0), -.1, .28, STONE)
    PD.lion_head(m, F, 0, 1.5, -.27, .34, PD.BRONZE)
    vase(m, F.at([(0, .75)], [-.55])[0], 1.35, PD.BRONZE)
    PD.basin(m, box(.2, -1.2, 1.1, 1.2), .0, .75, .16)
    return shapely.union_all([ring.buffer(.1, join_style="mitre"), box(-2.9, -1.8, 1.15, 1.8)])


# --- Mills and castles -----------------------------------------------------------------------------------------------------------------------------------

def moulin_ivry(m, plans, site):
    """The tower mill of Ivry, older than 1674. It stood 32 m further on until 1976, when it was moved in one piece to make room for the new town."""
    m.lathe((0, 0, -1.2), [(4.65, 0), (4.6, 2.9), (4.62, 2.95)], 40, ROCK)
    m.lathe((0, 0, 1.75), [(4.6, 0), (4.45, .1), (4.35, 3.4)], 40, ROCK)
    m.lathe((0, 0, 5.1), [(4.35, 0), (4.6, .1), (4.6, .3), (4.32, .42)], 40, STONE)
    m.lathe((0, 0, 5.5), [(4.3, 0), (4.22, 2.6)], 40, ROCK)
    m.lathe((0, 0, 8.05), [(4.22, 0), (4.4, .08), (4.4, .22), (4.2, .32), (4.15, 2.4)], 40, ROCK)
    m.lathe((0, 0, 10.35), [(4.15, .1), (4.75, -.12), (4.7, .1), (2.6, 2.6), (.25, 5.1), (0, 5.2)], 28, SLATE)
    F = turned(0).moved(z=4.42)
    q = round_top(1.45, 2.5, 0, 1.0, 8)
    m.relief(F, q.buffer(.4).difference(q).intersection(box(-3, 1.0, 3, 9)), -.4, .2, STONE)
    m.relief(F, Polygon([(-.22, 3.45), (.22, 3.45), (.34, 4.15), (-.34, 4.15)]), .0, .27, STONE)
    m.relief(F, q, -.3, .08, BROWN)
    FR.flat_quads(m, F, [(-.02, 1.0, .02, 3.5)], .1, DARK)
    steps(m, F, 1.0, 1.0, .32, 5, STONE, flat=1.1)
    for e in (-1, 1):
        limb(m, F.at([(e * .98, 1.95), (e * .98, 1.95), (e * .98, 1.05)], [.1, 1.0, 2.5]), [.025] * 3, IRON, 5)
        for z in (.95, 2.45):
            m.block(F, e * .98 - .02, e * .98 + .02, .0, 1.95 if z < 1 else 1.05, z, z + .04, IRON)
    for a, y, w in ((75, 6.3, .6), (-95, 6.3, .6), (170, 6.2, .6), (30, 8.9, .55), (-60, 8.9, .55), (130, 8.9, .55), (-150, 2.6, .5), (100, 2.6, .5)):
        F = turned(a).moved(z=4.5 - y * .035)
        q = box(-w / 2, y, w / 2, y + 1.1)
        m.relief(F, q.buffer(.16, join_style="mitre").difference(q), -.3, .08, STONE)
        m.relief(F, q, -.3, .0, DARK)
    # The shaft leans back a little, and the four arms with their ladders of laths stand in an X.
    t = np.radians(38)
    n = arr(np.cos(t) * .985, np.sin(t) * .985, .17)
    x = np.cross(UP, n)
    x /= np.linalg.norm(x)
    y = np.cross(n, x)
    hub = arr(np.cos(t) * 4.6, np.sin(t) * 4.6, 12.0)
    limb(m, [hub - n * 3.4, hub + n * .5], (.3, .24), WOOD, 8)
    for k in range(4):
        a = np.radians(45 + 90 * k)
        d, s = x * np.cos(a) + y * np.sin(a), x * -np.sin(a) + y * np.cos(a)
        z = n * (.12 if k % 2 else .32)
        limb(m, [hub + z, hub + z + d * 9.3], (.15, .08), WOOD, 4)
        rail = lambda p: hub + z + n * .04 + d * p[0] + s * p[1]
        for w in (.95, 1.85):
            limb(m, [rail((2.0, w)), rail((9.2, w))], (.045, .04), WOOD, 4)
        for l in np.arange(2.0, 9.25, .45):
            limb(m, [rail((l, -.1)), rail((l, 1.9))], (.035, .03), WOOD, 4)
    return circle(4.6, 32)


def longchamp_tour(m, plans, site):
    """A round tower with battlements of 1858, left of the abbey's grounds after Haussmann had them turned into a castle."""
    dark = STONE
    m.lathe((0, 0, -1.0), [(4.85, 0), (4.85, 1.6), (4.6, 1.9), (4.5, 6.0), (4.62, 6.05), (4.62, 6.3), (4.45, 6.35), (4.4, 11.5), (4.52, 11.55), (4.52, 11.8), (4.38, 11.85), (4.35, 17.2)], 40, dark)
    m.lathe((0, 0, 17.3), [(4.2, 0), (5.25, 0), (5.25, .3), (5.1, .4), (5.1, 1.0), (4.6, 1.0), (4.6, .4), (0, .4)], 40, dark)
    for k in range(28):
        F = turned(k * 360 / 28)
        for y, z in ((16.0, 4.6), (16.45, 4.85), (16.9, 5.1)):
            m.block(F, -.19, .19, y, y + .46, 4.2, z, dark)
    for k in range(14):
        a = k * 2 * np.pi / 14
        FR.slab(m, sector(4.62, 5.12, a - .13, a + .13, 4), 18.3, dark)
        F = turned(np.degrees(a))
        q = Polygon([(-.68, 18.2), (.68, 18.2), (.68, 19.25), (-.68, 19.25)])
        m.relief(F, q.difference(box(-.05, 18.45, .05, 19.0)), 4.62, 5.08, dark)
        m.block(F, -.75, .75, 19.25, 19.4, 4.55, 5.18, dark)
        m.relief(F, box(-.06, 18.44, .06, 19.01), 5.0, 5.02, DARK)
    m.lathe((-1.6, 1.2, 17.6), [(1.6, 0), (1.6, 2.4), (1.75, 2.45), (1.75, 2.7), (0, 2.75)], 16, dark)
    for a in range(0, 360, 60):
        for y in (2.6, 7.6, 13.0):
            F = turned(a + y * 9).moved(z=4.5 if y < 10 else 4.4)
            q = round_top(.75, 1.9, 0, y)
            m.relief(F, q.buffer(.2).difference(q), -.3, .1, STONE)
            m.relief(F, q, -.3, .0, DARK)
    F = turned(0).moved(z=4.86)
    q = round_top(1.2, 2.5, 0, 0)
    m.relief(F, q.buffer(.3).difference(q).intersection(box(-3, 0, 3, 9)), -.4, .12, STONE)
    m.relief(F, q, -.4, .02, WOOD)
    return circle(4.85, 32)


def longchamp_chateau(m, plans, site):
    """The house beside it, rebuilt in the 1920s for the perfumer Coty: two pavilions with a long front between them, under slates and zinc."""
    whole = whole_of(plans, .3)
    kind = dict(pitch=3.3, rows=[dict(y=.9, high=2.9, wide=1.5, crown="key"), dict(y=5.6, high=2.7, wide=1.4, crown="flat", rail=1), dict(y=9.35, high=1.25, wide=1.2)], ledges=[(4.7, .3, .22), (10.9, .6, .6)], quoins=.8, base=.7,
                dormers=dict(kind="zinc", y=.4, wide=1.3, high=1.9, every=2, start=1))
    garden = dict(kind, rows=[dict(y=.1, high=3.6, wide=1.7, top="arch", crown="key", fill="cross", frame=.24), *kind["rows"][1:]])
    low = whole.intersection(box(-22, -9.7, -17.6, 9.6))
    block(m, whole, site, lambda p, n, l: garden if n[0] > .7 else kind, 11.3, mansard(11.3, 3.6, 1.4, 1.2, 5), [(low, 7.6, FLAT, dict(kind, rows=kind["rows"][:2], ledges=[(4.7, .3, .22), (7.1, .4, .35)], dormers=None))], court=None)
    F = FRONT
    m.block(F, -5.5, 5.5, -1.0, .1, 0, 3.2, STONE)
    for k in range(3):
        m.block(F, -5.5, 5.5, -1.0, .1 - .16 * (k + 1), 3.2 + .35 * k, 3.55 + .35 * k, STONE)
    q = Polygon([(-3.4, 11.4), (3.4, 11.4), (0, 13.3)])
    m.relief(F, q, -2.2, .35, STONE)
    m.relief(F, q.difference(q.buffer(-.35, join_style="mitre")), .35, .65, STONE)
    m.relief(F, disc(0, 12.0, .55, 6), .35, .42, DARK)
    chimneys(m, [(-5.0, -13.6, (1, 0), 2.2), (-14.0, -13.6, (1, 0), 2.2), (-5.0, 13.6, (1, 0), 2.2), (-14.0, 13.6, (1, 0), 2.2), (-9.5, -4.0, (0, 1), 2.4), (-9.5, 4.0, (0, 1), 2.4)], 14, 18.2)
    return whole


def conflans_gate(m, plans, site):
    """All that is left in its place of the archbishops' castle of Conflans: the gate on the street."""
    F = FRONT
    wall = lambda x0, x1: (m.block(F, x0, x1, -1.0, .8, -.32, .32, ROCK), m.block(F, x0, x1, .8, 3.35, -.25, .25, STONE), m.block(F, x0 - .05, x1 + .05, 3.35, 3.5, -.36, .36, STONE))
    wall(-8.3, -2.6)
    wall(2.6, 8.6)
    for e in (-1, 1):
        for y in range(9):                                                         # drums of rusticated stone
            m.block(F, e * 2.05 - .62, e * 2.05 + .62, .75 + y * .46, .75 + y * .46 + .4, -.62, .62, STONE)
        m.block(F, e * 2.05 - .56, e * 2.05 + .56, .0, 4.95, -.56, .56, STONE)
        m.block(F, e * 2.05 - .74, e * 2.05 + .74, -1.0, .75, -.74, .74, STONE)
        shaft = Polygon(np.array([(-.56, -.56), (.56, -.56), (.56, .56), (-.56, .56)]) + [0, e * 2.05])
        moulded(m, shaft, [(.0, 4.9), (.12, 5.0), (.12, 5.12), (.02, 5.2), (.02, 5.5), (.35, 5.7), (.42, 5.9), (.42, 6.05), (-.1, 6.15), (-.1, 6.35)], STONE)
        vase(m, (0, e * 2.05, 6.35), 1.35, STONE)
        m.buds(arr([(0, e * 2.05, 7.75)]), (.2, .2, .28), STONE)
        m.block(F, e * 1.3 - .16, e * 1.3 + .16, -.5, .9, .3, .7, STONE)
    x = np.arange(-1.3, 1.31, .155)
    top = lambda v: 3.9 + np.sqrt(max(1.45 ** 2 - v * v, 0)) * .75
    FR.flat_quads(m, F, [(v - .022, .1, v + .022, top(v)) for v in x], .0, IRON)
    FR.flat_quads(m, F.moved(z=-.03), [(v - .022, .1, v + .022, top(v)) for v in x], .0, IRON)
    a = np.linspace(0, np.pi, 15)
    for r in (1.45, 1.2):
        limb(m, F.at(np.column_stack([r * np.cos(a), 3.9 + r * .75 * np.sin(a)]), np.zeros(15)), [.05] * 15, IRON, 5)
    for y in (.15, 1.35, 3.85):
        m.block(F, -1.42, 1.42, y, y + .07, -.04, .04, IRON)
    m.block(F, -.05, .05, .1, 4.9, -.06, .06, IRON)
    for e in (-1, 1):                                                                          # the scrolls of the crest, and a cross on a globe
        for r, cx, cy in ((.42, .55, 5.3), (.28, .3, 5.95), (.2, .95, 4.95)):
            q = np.linspace(-.6, 4.6, 12)
            limb(m, F.at(np.column_stack([e * (cx + r * np.cos(q) * (1 - q / 9)), cy + r * np.sin(q) * (1 - q / 9)]), np.zeros(12)), [.03] * 12, IRON, 4)
    limb(m, F.at([(0, 4.9), (0, 6.9)], [0, 0]), (.04, .025), IRON, 5)
    m.buds(F.at([(0, 6.45)], [0]), (.16, .16, .16), IRON)
    m.block(F, -.16, .16, 6.68, 6.73, -.02, .02, IRON)
    F = FRONT.moved(z=.25)
    m.relief(F, box(-5.1, .0, -3.95, 2.2).difference(box(-4.95, .0, -4.1, 2.05)), -.05, .1, STONE)
    m.relief(F, box(-4.95, 0, -4.1, 2.05), -.02, .015, DARK)
    grille(m, F, -4.93, -4.12, .05, 1.95, .05, .14, False)
    m.block(F, -5.4, -3.65, 2.35, 2.55, 0, .25, STONE)
    for x0, x1 in ((3.0, 3.9), (5.6, 8.2), (-7.9, -5.8)):
        q = box(x0, 1.0, x1, 3.0)
        m.relief(F, q.difference(q.buffer(-.1, join_style="mitre")), 0, .05, STONE)
    m.relief(F, box(4.15, 1.5, 5.35, 2.15), 0, .12, STONE)
    m.block(F, 4.0, 5.5, 2.3, 2.45, 0, .22, STONE)
    FR.letters(m, F, "CONFLANS", 4.75, 1.72, .17, .13, .01, .02, IRON)
    return shapely.union_all([box(-.36, -8.3, .36, -1.35), box(-.36, 1.35, .36, 8.6), box(-.75, -2.8, .75, -1.3), box(-.75, 1.3, .75, 2.8), box(-.06, -1.4, .06, 1.4)])


def philippe_auguste(m, plans, site):
    """The longest piece of the city wall of 1190 to 1210 that one can see, along the playground of Rue des Jardins-Saint-Paul, with one of its round towers."""
    a, b = arr(-9.0, -26.0), arr(-2.8, 32.8)
    F, l = between(a, b)
    pick = np.random.default_rng(7)
    x = np.arange(-l / 2, l / 2 + .01, l / 60)
    worn = np.interp(x, np.linspace(-l / 2, l / 2, 9), [8.9, 8.7, 8.3, 8.5, 8.0, 7.6, 7.8, 6.9, 6.2]) + pick.uniform(-.16, .16, len(x))
    y = np.repeat(np.round(worn / .3) * .3, 2)[1:-1]
    q = Polygon([(-l / 2, -1.0), (l / 2, -1.0), (l / 2, y[-1]), *np.column_stack([np.repeat(x, 2)[1:-1], y])[::-1], (-l / 2, y[0])]).buffer(0)
    m.relief(F, q, -.1, .75, ROCK)
    CZ.rough(m, F.moved(z=.74), q.buffer(-.02), [], ROCK, 3, (.26, .42), (.35, .95), (.02, .14))
    for k in range(9):                                                                 # the sockets of beams that houses once had in it
        m.relief(F, box(-26 + k * 6.3, 4.1 + .5 * (k % 3), -25.72 + k * 6.3, 4.4 + .5 * (k % 3)), .86, .9, DARK)
    for (u, v), r, high in (((-8.6, -29.3), 2.35, 10.2), ((-2.6, 33.4), 2.2, 5.6)):
        o = arr(u, v)
        n = 30
        g = np.arange(n + 1) * 2 * np.pi / n
        rows = [(-1.0, r + .25), (.8, r + .2), (1.0, r), *((float(h), r) for h in np.arange(3.0, high - 1.2, 2.0))]
        for (h0, r0), (h1, r1) in zip(rows[:-1], rows[1:]):
            m.lathe((*o, h0), [(r0, 0), (r1, h1 - h0)], n, ROCK)
        last = rows[-1][0]
        edge = high - 1.0 + np.round(pick.uniform(-.7, .5, n) / .3) * .3
        for i in range(n):
            p, w = o + r * arr(np.cos(g[i]), np.sin(g[i])), o + r * arr(np.cos(g[i + 1]), np.sin(g[i + 1]))
            G, k = between(p, w)
            m.block(G, -k / 2, k / 2, last, edge[i], -.9, 0, ROCK)
        G = lambda j: turned(j * 360 / 16, o).moved(z=r - .04)
        for j in range(16):
            CZ.rough(m, G(j), box(-.42, 1.1, .42, high - 1.9), [], ROCK, j, (.28, .42), (.3, .8), (.02, .1))
        plane(m, [(*(o + [-r * .8, -r * .8]), high - 1.6), (*(o + [r * .8, -r * .8]), high - 1.6), (*(o + [r * .8, r * .8]), high - 1.6), (*(o + [-r * .8, r * .8]), high - 1.6)], ROCK)
    n = arr(F.n[0], F.n[1])
    strip = Polygon([a, b, b + n * .85, a + n * .85])
    return shapely.union_all([strip, circle(2.5, 20, (-8.6, -29.3)), circle(2.3, 20, (-2.6, 33.4))]).buffer(0)


# --- Houses of the state and the Church ------------------------------------------------------------------------------------------------------------------

def seminaire(m, plans, site):
    """Godde's seminary of 1820 to 1838 on Place Saint-Sulpice, since 1922 the tax office: four storeys of arches around a court, and a porch."""
    whole = whole_of(plans, .3)
    rows = [dict(y=2.4, high=2.95, wide=1.35, top="arch", fill="iron", frame=.26), dict(y=7.35, high=2.35, wide=1.2, top="arch", frame=.24, rail=1, out=.1), dict(y=10.85, high=2.25, wide=1.2, top="arch", frame=.24, rail=1, out=.1), dict(y=14.05, high=1.85, wide=1.15, top="arch", frame=.24, rail=1, out=.1)]
    kind = dict(pitch=3.65, rows=rows, ledges=[(1.9, .22, .12), (6.3, .4, .3), (10.2, .25, .16), (13.4, .22, .14), (16.4, .7, .7)], rough=[(-.6, 1.9, .65), (2.15, 6.3, .55)],
                dormers=dict(kind="zinc", y=.5, wide=1.15, high=1.5, every=2, start=1))
    yard = dict(kind, rough=[], rows=[dict(rows[0], y=1.3, high=4.0, wide=2.3, fill="cross"), *rows[1:]])
    main = whole.intersection(box(-70.5, -33, 1, 34))
    p = shapely.get_parts(whole.intersection(box(-3, -9.5, 2, 5)))
    front = max(shapely.get_coordinates(p[0])[:, 0])
    line = -4.6                                                                        # the front wall behind the porch
    hall = main.intersection(box(line, -8.75, 2, 4.4))
    main = max(shapely.get_parts(whole.difference(hall.buffer(.05, join_style="mitre"))), key=lambda g: g.area).buffer(.02).buffer(-.02)
    block(m, main, site, kind, 17.1, [(.35, 17.3), (6.5, 21.1)], court=yard)
    # The porch: three arches in front, one on each side, and steps all around.
    x0, x1 = -8.7, 4.3
    F = FRONT.moved(z=front - .1)
    mid, half = (x0 + x1) / 2, (x1 - x0) / 2
    G = F.moved(mid, 0, 0)
    face = box(-half, -.8, half, 6.3)
    holes = [round_top(2.7, 4.4, x, .75, 8) for x in (-3.95, 0, 3.95)]
    m.relief(G, face.difference(shapely.union_all(holes)).difference(box(-half - 1, -2, half + 1, .75)), -1.05, 0, STONE)
    deep = front - .1 - line
    for e in (-1, 1):
        S = Frame(G.at([(e * half, 0)], 0)[0], (0, e, 0))
        q = box(-deep, .75, 0, 6.3) if S.r[0] > 0 else box(0, .75, deep, 6.3)
        c = -deep / 2 if S.r[0] > 0 else deep / 2
        m.relief(S, q.difference(round_top(2.4, 4.3, c, .75, 8)), -.95, 0, STONE)
        m.relief(S, round_top(2.4, 4.3, c, .75, 8).buffer(.3).difference(round_top(2.4, 4.3, c, .75, 8)).intersection(box(-9, 3.9, 9, 9)), 0, .1, STONE)
        m.ledge(S, q.bounds[0], q.bounds[2], 6.05, .3, 0, .25, STONE)
        m.block(S, q.bounds[0], q.bounds[2], 6.3, 7.3, -.35, .0, STONE)
        m.block(S, q.bounds[0], q.bounds[2], 7.3, 7.45, -.4, .1, STONE)
    for q in holes:
        m.relief(G, q.buffer(.3).difference(q).intersection(box(-9, 3.8, 9, 9)), 0, .1, STONE)
    for x in (-half + .52, -1.98, 1.98, half - .52):
        m.block(G, x - .6, x + .6, 3.55, 3.8, -1.12, .12, STONE)
    m.ledge(G, -half, half, 6.05, .3, 0, .25, STONE)
    m.block(G, -half, half, 6.3, 7.3, -.35, .0, STONE)
    m.block(G, -half - .1, half + .1, 7.3, 7.45, -.4, .1, STONE)
    FR.letters(m, G, "HOTEL DES FINANCES", 0, 6.62, .42, .02, .03, .04, IRON)
    m.block(G, -half + .05, half - .05, 5.7, 6.35, -deep, -.3, STONE)
    m.block(G, -half, half, -1.0, .75, -deep, 0, STONE)
    for k in range(4):
        w = .33 * (k + 1)
        m.block(G, -half - w, half + w, -1.0, .75 - .17 * (k + 1), -deep, w, STONE)
    W = FRONT.moved(mid, 0, line)
    m.relief(W, box(-half, .75, half, 6.3).difference(round_top(2.3, 4.0, 0, .75)), -.1, .02, STONE)
    m.relief(W, round_top(2.3, 4.0, 0, .75), -.1, .0, WOOD)
    FR.flat_quads(m, W, [(-.03, .75, .03, 4.7), (-1.15, 3.55, 1.15, 3.7)], .03, DARK)
    chimneys(m, [(u, v, (1, 0), 1.8) for v in (-26.0, 24.5) for u in (-60, -46, -32, -18)] + [(-9.5, v, (0, 1), 1.8) for v in (-20, -6, 8, 20)], 19.5, 23.0)
    return whole


def monge(m, plans, site):
    """The barracks of the Republican Guard on Place Monge, 1880s: two pavilions under brown tiles with a rusticated gate between them."""
    parts = sorted(plans.values(), key=lambda g: g.centroid.y)
    bands = [(5.6, .4, .3), (9.6, .2, .1), (13.2, .2, .1), (19.0, .75, .85)]
    kind = dict(pitch=3.8, rows=[dict(y=1.25, high=3.35, wide=1.5, top="arch", crown="key", fill="iron", frame=.4), dict(y=6.4, high=2.45, wide=1.25, rail=1, out=.12, crown="flat"), dict(y=10.2, high=2.3, wide=1.25, rail=1, out=.12, crown="flat"), dict(y=14.2, high=2.2, wide=1.25, rail=1, out=.12, top="arch", crown="key", frame=.3)],
                ledges=[(1.0, .2, .12), *bands], rough=[(-.6, 1.0, .5), (1.2, 5.6, .47)], quoins=.85, dormers=dict(kind="stone", y=.3, wide=1.3, high=1.9, every=2, start=0))
    for g in parts:
        g = g.simplify(.2)
        block(m, g, site, kind, 19.8, [(.35, 20.0), (6.0, 23.2)], court=None)
        x0, y0, x1, y1 = g.bounds
        chimneys(m, [(x0 + 1.0, y0 + 4.5, (0, 1), 1.6), (x0 + 1.0, y1 - 4.5, (0, 1), 1.6), (x1 - 6.0, y0 + .8, (1, 0), 1.6), (x1 - 6.0, y1 - .8, (1, 0), 1.6)], 19.8, 25.2)
        F = FRONT.moved((y0 + y1) / 2, 0, x1 - .1)
        for x in np.arange(-1.5, 1.6) * 3.8:
            FR.trophy(m, F, x, 4.0, .06, 1.1)
            FR.trophy(m, F, x, 15.4, .03, 1.2)
    a, b = parts[0].bounds[3], parts[1].bounds[1]
    mid, half, z = (a + b) / 2, (b - a) / 2 + .1, parts[0].bounds[2] - .6
    F = FRONT.moved(mid, 0, z)
    hole = round_top(3.4, 5.0, 0, 0, 9)
    m.relief(F, box(-half, -1.0, half, 6.3).difference(shapely.union_all([hole, box(-1.7, -1.1, 1.7, .1)])), -1.0, 0, STONE)
    CZ.rough(m, F, box(-half, .0, half, 6.2), [hole.buffer(.5)], STONE, 3, (.45, .47), (1.0, 1.3), (.05, .07))
    for t in np.linspace(0, np.pi, 12)[:-1]:
        q = [(r * np.cos(t + d), 3.3 + r * np.sin(t + d)) for r, d in ((1.7, .02), (2.55, .02), (2.55, .26), (1.7, .26))]
        m.relief(F, Polygon(q), 0, .16, STONE)
    m.relief(F, box(-half, 6.2, half, 6.9), -1.0, .1, STONE)
    m.ledge(F, -half, half, 6.9, .4, 0, .45, STONE)
    centre = box(-3.6, 7.3, 3.6, 9.2)
    m.relief(F, centre, -.9, .05, STONE)
    m.ledge(F, -3.7, 3.7, 9.2, .3, 0, .3, STONE)
    FR.letters(m, F, "GARDE REPUBLICAINE", 0, 8.0, .4, .05, .04, .05, IRON)
    for e in (-1, 1):
        balustrade(m, F, min(e * 3.7, e * half), max(e * 3.7, e * half), 7.3, .95, -.4, 2.0)
        m.relief(F, box(min(0, e * 1.68), .0, max(0, e * 1.68), 3.25), -.6, -.5, GATE_GREEN)
    m.relief(F, hole.intersection(box(-3, 3.25, 3, 9)), -.62, -.55, DARK)
    grille(m, F, -1.65, 1.65, 3.25, 1.3, -.5, .2, False)
    FR.slab(m, Polygon([(z - 11.4, a - .1), (z, a - .1), (z, b + .1), (z - 11.4, b + .1)]), 6.3, STONE)
    m.block(Frame((z - 11.3, mid, 0), (-1, 0, 0)), -half, half, -1.0, 6.3, -.3, 0, STONE)
    return shapely.union_all([*parts, box(z - 11.4, a - .05, z + .05, b + .05)]).buffer(.03).buffer(-.03)


# --- Two stations ----------------------------------------------------------------------------------------------------------------------------------------

def passy_station(m, plans, site):
    """Passy-la-Muette, 1854: brick and stone on a corner, with a terrace over the hall. A brasserie since the line lost its passengers in 1934."""
    whole = whole_of(plans, .2)
    back = whole.intersection(box(-12, -10, -4.8, 10))
    low = whole.difference(back.buffer(.01, join_style="mitre"))
    arch = dict(y=.15, high=4.15, wide=1.75, top="arch", fill="cross", frame=.34)
    kind = dict(pitch=2.75, finish=BRICK, trim=STONE, rows=[arch], ledges=[(5.05, .25, .12), (5.55, .4, .45)], base=.9, quoins=.75)
    upper = dict(pitch=2.75, finish=BRICK, trim=STONE, rows=[arch, dict(y=6.9, high=1.75, wide=1.2, top="seg", frame=.2)], ledges=[(5.05, .25, .12), (5.55, .4, .3), (9.25, .3, .4)], quoins=.7, base=.9)
    block(m, back, site, upper, 9.55, [(.45, 9.7), (3.2, 10.6)], [], court=None)
    block(m, low, site, lambda p, n, l: None if n[0] < -.5 else dict(kind, bays=1 if l < 7 else 3), 5.95, FLAT, court=None)
    q = np.array(shapely.geometry.polygon.orient(low, 1.0).exterior.coords)
    for a, b in zip(q[:-1], q[1:]):
        F, l = between(a, b)
        if F.n[0] < -.5 or l < 1:
            continue
        long = l > 8
        for s0, s1 in ((-l / 2, -1.7), (1.7, l / 2)) if long else ((-l / 2, l / 2),):
            balustrade(m, F, s0, s1, 5.95, .95, .2, 1.6)
        for x in (-l / 2, l / 2):
            m.block(F, x - .3, x + .3, 5.95, 7.0, -.25, .3, STONE)
        if long:                                                             # the clock over its green sign
            m.relief(F, box(-1.6, 5.95, 1.6, 7.0), -.25, .32, STONE)
            m.relief(F, box(-1.4, 6.05, 1.4, 6.85), .32, .35, GATE_GREEN)
            FR.letters(m, F, "LA GARE", 0, 6.24, .42, .35, .02, .08, PAINT)
            q2 = Polygon([(-1.35, 7.0), (1.35, 7.0), (.95, 7.55), (-.95, 7.55)]).union(disc(0, 8.0, .98, 9))
            m.relief(F, q2, -.2, .25, STONE)
            FR.dial(m, F, 0, 8.0, .68, .25, STONE, PAINT)
            m.relief(F, disc(0, 8.0, 1.06, 9).difference(disc(0, 8.0, .9, 9)).intersection(box(-2, 7.6, 2, 10)), -.2, .5, STONE)
        for x in np.arange(-l / 2 + .4, l / 2, 1.9):
            m.block(F, x - .1, x + .1, 5.2, 5.55, .1, .4, STONE)
    chimneys(m, [(-8.6, -3.6, (0, 1), 1.0), (-8.6, 4.4, (0, 1), .8)], 9.8, 12.0)
    return whole


def foch_station(m, plans, site):
    """The station "Avenue du Bois de Boulogne", rebuilt around 1895: five arches to a side, a balustrade with vases, a square dome of slate, and a clock."""
    whole = whole_of(plans, .3)
    x0, y0, x1, y1 = whole.bounds
    kind = dict(bays=5, rows=[dict(y=.15, high=4.0, wide=1.95, top="arch", fill="cross", crown="mask", frame=.3)], ledges=[(4.95, .22, .14), (5.75, .55, .6)], order=[(.75, 4.9, .45, .16, "flat")], base=.75)
    block(m, whole, site, kind, 6.3, FLAT, court=None)
    q = np.array(shapely.geometry.polygon.orient(whole.simplify(.5), 1.0).exterior.coords)
    for a, b in zip(q[:-1], q[1:]):
        F, l = between(a, b)
        stops = [-l / 2 + .3, *(np.arange(1, 5) - 2.5) * l / 5, l / 2 - .3]
        for s, t in zip(stops[:-1], stops[1:]):
            if not (F.n[0] > .9 and s < 0 < t):
                balustrade(m, F, s, t, 6.3, .95, .1, 1.6)
        for i, x in enumerate(stops):
            m.block(F, x - .28, x + .28, 6.3, 7.35, -.3, .25, STONE)
            if i:
                vase(m, F.at([(x, 7.35)], [-.05])[0], 1.0 if 0 < i < 5 else 1.3, STONE)
        for x in np.arange(-l / 2 + .3, l / 2, .75):
            m.block(F, x - .12, x + .12, 5.45, 5.75, .1, .5, STONE)
    F = FRONT.moved((y0 + y1) / 2, 0, x1)
    HV.clock(m, F, 0, 6.3, 2.3, 2.9, .15, "round", .8, .72)
    o, r = (x0 + 11.2, (y0 + y1) / 2 + .6), 4.6
    drum = Polygon(np.array([(-r, -r), (r, -r), (r, r), (-r, r)]) + o)
    moulded(m, drum, [(.0, 6.2), (.0, 7.4), (.25, 7.55), (.35, 7.75), (.35, 7.85), (.0, 7.9)], STONE)
    steep(m, drum, 7.85, 12.3, 3.4, .6, SLATE, ((0, 0), (.08, .35), (.28, .66), (.6, .88), (1, 1)), .2)
    for a in range(4):                                                                             # an eye of zinc on every side of the dome
        G = turned(a * 90, o).moved(z=r - .1)
        m.relief(G, disc(0, 9.1, .75, 7).difference(disc(0, 9.1, .45, 7)), -.9, .15, LEAD)
        m.relief(G, disc(0, 9.1, .45, 7), -.9, .0, DARK)
    for s, t in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
        vase(m, (o[0] + s * 1.3, o[1] + t * 1.3, 12.5), .95, LEAD)
        vase(m, (o[0] + s * (r + .1), o[1] + t * (r + .1), 7.85), .8, STONE)
    return whole


# --- Small things ----------------------------------------------------------------------------------------------------------------------------------------

def mire(m, plans, site):
    """The mark of 1806 in the Parc Montsouris at which the astronomers of the Observatory set their telescope. The king's or emperor's name has been cut out of it."""
    base = PD.slab(.75, .75)
    moulded(m, base, [(.0, -.8), (.0, 1.35), (-.06, 1.45)], STONE)
    moulded(m, PD.slab(.6, .6), [(.0, 1.4), (.0, 1.7), (-.06, 1.76)], STONE)
    a = np.linspace(0, np.pi, 11)
    shape = Polygon([(-.56, 1.75), (.56, 1.75), (.47, 3.9), *((.47 * np.cos(t), 3.95 + .47 * np.sin(t)) for t in a), (-.47, 3.9)]).buffer(0)
    hole = disc(0, 3.95, .27, 8)
    m.relief(FRONT, shape.difference(hole), -.46, .46, STONE, back=True)
    ring = disc(0, 3.95, .36, 8).difference(hole)
    for F in (PD.FRONT, PD.BACK):
        m.relief(F.moved(z=.46), ring, .0, .05, STONE)
        for y in (2.25, 2.75, 3.25):
            m.relief(F.moved(z=.46), box(-.56 + (y - 1.75) * .042, y, .56 - (y - 1.75) * .042, y + .012), .0, .006, IRON, sides=False)
    PD.words(m, FRONT.moved(z=.465), ["DU REGNE DE", "............", "MIRE", "DE", "L OBSERVATOIRE", "MDCCCVI"], 3.02, .075, finish=IRON)
    return base


def sheep(m, at, a, high=.85, down=False):
    """A merino: a barrel of wool with a head that hangs."""
    k = high / .85
    d, s = arr(np.cos(np.radians(a)), np.sin(np.radians(a)), 0), arr(-np.sin(np.radians(a)), np.cos(np.radians(a)), 0)
    p = lambda x, y, z: arr(*at) + (d * x + s * y) * k + UP * z * k
    limb(m, [p(-.56, 0, .6), p(-.45, 0, .6), p(-.1, 0, .58), p(.3, 0, .6), p(.46, 0, .66), p(.55, 0, .7)], arr(.08, .25, .29, .27, .19, .1) * k, MARBLE, 10)
    limb(m, [p(.4, 0, .68), p(.56, 0, .84 - .3 * down), p(.66, 0, .92 - .5 * down)], arr(.17, .13, .11) * k, MARBLE, 8)
    limb(m, [p(.58, 0, .98 - .5 * down), p(.72, 0, .92 - .5 * down), p(.86, 0, .8 - .5 * down)], arr(.1, .1, .05) * k, MARBLE, 8)
    for e in (-1, 1):
        limb(m, [p(.62, e * .07, .99 - .5 * down), p(.6, e * .2, .93 - .5 * down)], arr(.035, .02) * k, MARBLE, 4)
        limb(m, [p(.3, e * .13, .45), p(.33, e * .13, .0)], arr(.07, .045) * k, MARBLE, 6)
        limb(m, [p(-.36, e * .13, .45), p(-.38, e * .13, .0)], arr(.08, .045) * k, MARBLE, 6)


def daubenton(m, plans, site):
    """Godin, 1864: the naturalist who brought the merino to France, with one of them, in the Jardin d'Acclimatation."""
    shape = PD.slab(.75, .75)
    PD.pedestal(m, shape, -.6, 1.95, STONE, .14, .4, .3, low=0)
    PD.words(m, FRONT.moved(z=.76), ["DAUBENTON", "1716 1799"], 1.25, .16, finish=IRON)
    figures.put(m, FRONT, "coat_stand", -.18, 1.95, .0, 2.1, MARBLE, turn=8)
    sheep(m, (.12, .38, 1.95), 25, .75)
    return PD.grown(shape, .1)


def fretted(m, F, x0, x1, y, high, z, step=.21, finish=11):
    """A crest of carved wood along an edge, seen from both sides."""
    x = np.arange(x0 + step / 2, x1, step)
    q = [box(v - .03, y, v + .03, y + high) for v in x] + [disc(v, y + high * .62, step * .36, 2) for v in x] + [box(x0, y, x1, y + .06), box(x0, y + high * .32, x1, y + high * .32 + .04)]
    m.relief(F, shapely.union_all(q), z - .03, z + .03, finish, back=True)


def pavillon_indes(m, plans, site):
    """The pavilion of British India from the world's fair of 1878, bought by a princess and put up again in Courbevoie: carved wood as red as sandalwood under gilded domes, and the brick studio behind it."""
    red, ids = 11, list(plans)
    whole = plans[PLACES["pavillon_indes"][4][0]].buffer(.05, join_style="mitre").buffer(-.05, join_style="mitre")
    out = [whole]
    q = np.array(shapely.geometry.polygon.orient(whole, 1.0).exterior.coords)
    FR.slab(m, whole, 7.6, LEAD)
    for a, b in zip(q[:-1], q[1:]):
        F, l = between(a, b)
        if l < .3:
            continue
        m.relief(F, box(-l / 2, -1.2, l / 2, .7), -.2, .1, STONE)
        m.relief(F, box(-l / 2, .7, l / 2, 7.6), -.2, .0, red)
        if F.n[0] < -.8:
            continue
        for e in (-1, 1):                                                                                         # the posts at the corners
            m.block(F, e * l / 2 - .13, e * l / 2 + .13, .7, 7.2, -.13, .13, red)
        n = max(int(round((l - .1) / 1.2)), 1)
        w = (l - .1) / n
        glazed = F.n[0] > .8 or abs((a + b)[1] / 2) < 4.4
        for i in range(n):
            x = (i + .5 - n / 2) * w
            if i:
                m.block(F, x - w / 2 - .08, x - w / 2 + .08, .7, 7.2, -.1, .1, red)
            m.relief(F, box(x - w / 2 + .2, .85, x + w / 2 - .2, 1.35), 0, .05, red)
            p = box(x - w / 2 + .17, 1.55, x + w / 2 - .17, 3.0)
            m.relief(F, p, 0, .02, GLASS)
            h = w - .34
            net = [LineString([(x - h / 2 + s * h * t, y0), (x - h / 2 + s * h * (1 - t), y0 + .36)]).buffer(.014) for y0 in (1.55, 1.91, 2.27, 2.63) for s in (.5, 1) for t in (0, 1)]
            m.relief(F, shapely.union_all(net).intersection(p), .02, .05, red, sides=False)
            p = box(x - w / 2 + .12, 4.05, x + w / 2 - .12, 6.75)
            m.relief(F, p, 0, .02, GLASS if glazed or i % 2 else red)
            if glazed:
                m.relief(F, box(p.bounds[0], 6.05, p.bounds[2], 6.75), .02, .05, PAINT)
            else:
                m.relief(F, p.difference(p.buffer(-.1, join_style="mitre")), .0, .07, red)
        for y, reach in ((3.3, .5), (7.15, .7)):                                             # two eaves, on carved brackets
            m.block(F, -l / 2 - .02, l / 2 + .02, y + .3, y + .42, -.1, reach, red)
            m.relief(F, box(-l / 2 - reach, y + .42, l / 2 + reach, y + .45), -.1, reach + .06, LEAD)
            for x in np.arange(-n / 2, n / 2 + .1) * w:
                G = Frame(F.at([(x, 0)], 0)[0], F.r)
                s = 1 if np.dot(G.r, F.n) > 0 else -1
                m.relief(G, shapely.geometry.polygon.orient(Polygon([(0, y - .45), (s * .1, y - .4), (s * (reach - .1), y + .15), (s * (reach - .05), y + .3), (0, y + .3)]), 1.0), -.05, .05, red, back=True)
            p = np.arange(-l / 2 + .15, l / 2, .3)
            m.relief(F, shapely.union_all([Polygon([(v - .13, y + .32), (v + .13, y + .32), (v, y + .14)]) for v in p]) if len(p) else box(0, y, .01, y + .01), reach - .03, reach, red, back=True)
        fretted(m, F, -l / 2, l / 2, 7.6, .32, .55)
    for (u, v), half in (((-4.9, -3.2), 1.7), ((-4.85, 3.2), 1.7), ((-1.95, .1), 1.75)):
        o = arr(u, v)
        cut = Polygon([o + [s * half * a, t * half * b] for s, t, a, b in ((1, -1, .62, 1), (1, -1, 1, .62), (1, 1, 1, .62), (1, 1, .62, 1), (-1, 1, .62, 1), (-1, 1, 1, .62), (-1, -1, 1, .62), (-1, -1, .62, 1))])
        moulded(m, cut, [(.0, 7.5), (.0, 8.6), (.15, 8.7), (.3, 8.85), (.3, 8.95), (.0, 9.0)], red)
        for a in range(0, 360, 90):
            F = turned(a, o, 0).moved(z=half)
            for i, x in enumerate((-.62, 0, .62)):
                m.relief(F, box(x - .2, 8.0, x + .2, 8.4), .0, .04, GOLD if i % 2 else 9)
            fretted(m, F, -half * .62, half * .62, 8.95, .36, .2)
            H = Frame((*(o + half * .83 * arr(np.cos(np.radians(a + 45)), np.sin(np.radians(a + 45)))), 0), (np.cos(np.radians(a + 45)), np.sin(np.radians(a + 45)), 0))
            fretted(m, H, -half * .27, half * .27, 8.95, .36, .2)
        dome(m, o, 8.95, 1.35)
    for e in (-1, 1):
        o = (-.85, e * 2.75)
        moulded(m, circle(.75, 8, o), [(.0, 7.5), (.0, 7.8), (.1, 7.9), (.0, 7.95)], red)
        dome(m, o, 7.9, .68)
    F = FRONT.moved(.1, 0, whole.bounds[2])
    HX.steps(m, F, .9, .7, .3, 4, STONE, 0, .6)
    # The studio of 1880: red brick with bands and diamonds of white, gables to both sides.
    back = max((g for k, g in plans.items() if k != PLACES["pavillon_indes"][4][0]), key=lambda g: g.area, default=None)
    if back is not None:
        out.append(back)
        g = back.buffer(.05, join_style="mitre").buffer(-.05, join_style="mitre")
        kind = dict(pitch=2.9, finish=BRICK, trim=STONE, rows=[dict(y=.4, high=2.4, wide=1.15, top="seg", frame=.16), dict(y=4.3, high=2.1, wide=1.1, top="seg", frame=.16)], ledges=[(3.3, .16, .06), (6.9, .3, .25)], base=.6)
        block(m, g, site, kind, 7.2, None, court=None)
        FR.slab(m, g, 7.2, LEAD)
        roof(m, g.intersection(box(-30, -30, -12.35, 30)), 7.2, 11.0)
    return shapely.union_all(out).buffer(.03).buffer(-.03)


def dome(m, o, y, r):
    """An onion of gilded copper with a needle of balls."""
    m.lathe((*o, y), [(1.0 * r, 0), (1.12 * r, .22 * r), (1.16 * r, .45 * r), (1.08 * r, .72 * r), (.84 * r, 1.0 * r), (.5 * r, 1.22 * r), (.22 * r, 1.38 * r), (.1 * r, 1.55 * r), (.08 * r, 1.7 * r), (.17 * r, 1.76 * r), (.07 * r, 1.84 * r), (.06 * r, 2.0 * r), (.15 * r, 2.06 * r), (.05 * r, 2.12 * r), (.05 * r, 2.3 * r), (.11 * r, 2.4 * r), (.03 * r, 2.46 * r), (0, 2.95 * r)], 24, GOLD)


def roof(m, g, eave, ridge):
    """A gable roof over the longest rectangle of a plan, with brick gables."""
    q = np.array(shapely.geometry.polygon.orient(g.minimum_rotated_rectangle, 1.0).exterior.coords)[:-1]
    e = [np.hypot(*(q[(i + 1) % 4] - q[i])) for i in range(4)]
    i = int(np.argmin(e[:2]))
    a, b, c, d = q[i], q[(i + 1) % 4], q[(i + 2) % 4], q[(i + 3) % 4]                                          # a to b is a gable
    p, t = (a + b) / 2, (c + d) / 2
    way = (t - p) / np.hypot(*(t - p))
    for s0, s1 in ((a, d), (b, c)):
        side = (s0 - p) / np.hypot(*(s0 - p)) * .35
        plane(m, [(*(s0 + side - way * .1), eave - .1), (*(s1 + side + way * .1), eave - .1), (*(t + way * .1), ridge), (*(p - way * .1), ridge)], SLATE)
    for x, y in ((a, b), (c, d)):
        F, l = between(x, y)
        tri = Polygon([(-l / 2, eave), (l / 2, eave), (0, ridge)])
        m.relief(F, tri, -.3, .0, BRICK)
        m.relief(F, tri.buffer(.02).difference(tri.buffer(-.28, join_style="mitre")), .0, .14, STONE)
        for h in np.arange(eave + .3, ridge - 1.2, .55):                                      # diamonds of pale brick
            w = l / 2 * (ridge - h - .3) / (ridge - eave) - .5
            for v in np.arange(-w, w, .5):
                m.relief(F, Polygon([(v, h), (v + .17, h + .17), (v, h + .34), (v - .17, h + .17)]), .0, .02, STONE, sides=False)


# --- Where they stand ------------------------------------------------------------------------------------------------------------------------------------

PLACES = {          # x, y (Lambert 93), the way the front looks (degrees from east), the height of the ground, the houses in the register
    "water_tower": (651734.3, 6865477.0, 190.0, 125.1, ()),
    "chateau_deau": (651538.3, 6865421.3, -106.4, 122.38, ("0000000245180148",)),
    "moulin_ivry": (653996.3, 6857723.1, -125.0, 63.5, ("0000000244333293",)),
    "longchamp_tour": (644023.6, 6863019.0, -60.0, 31.6, ("0000000245160905",)),
    "longchamp_chateau": (644056.9, 6862992.5, -121.5, 32.07, ("0000000245160822",)),
    "conflans_gate": (656187.0, 6858207.5, 55.0, 49.0, ()),
    "philippe_auguste": (653082.2, 6861717.3, -23.0, 34.89, ()),
    "seminaire": (651076.8, 6861356.9, 98.0, 35.83, ("0000000241937836",)),
    "monge": (652397.0, 6860495.9, 3.1, 47.57, ("0000000241932178", "0000000241932460")),
    "passy_station": (646611.8, 6862259.8, 31.6, 55.85, ("0000000245163125",)),
    "foch_station": (646858.1, 6863666.5, -117.1, 47.22, ("0000000245164122",)),
    "mire": (651320.0, 6858080.5, 180.0, 76.4, ()),
    "daubenton": (646016.5, 6864572.0, -90.0, 36.95, ()),
    "pavillon_indes": (646350.7, 6866861.9, -64.4, 43.42, ("0000002003125333", "0000000241399288")),
}


def build(name, homes, survey, part=None):
    return HM.sited(PLACES[name], globals()[name], homes, survey, part)
