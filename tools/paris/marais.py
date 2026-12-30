"""Mansions of the Marais and the Île Saint-Louis for bake.py: Soubise with the gate of Clisson, Rohan, Carnavalet, Salé, Sens, Sully, Aumont, Beauvais, Saint-Aignan, Guénégaud, Lambert, Lauzun.

Ground plans from the register, heights from the laser scan, storeys and bays from photos. Local coordinates (m): u points out of the front named in PLACES, v to the left of whoever comes out of it, z up.
"""
import numpy as np
import shapely
from shapely.geometry import LineString, Point, Polygon, box

import fronts as FR
import louvre as LV
import mansions as HM
import ministries as MY
from churches import GOLD, SLATE, between, column, pediment, plane, round_top
from fronts import figure, front, slab, steep, trophy
from louvre import balustrade
from mansions import COURT, FLAT, PLAIN, block, chimneys, hip, mansard, whole_of
from ministries import DRAWN, court_gate
from notre_dame import DARK, GLASS, IRON, LEAD, STONE, UP, WOOD, Frame

USES = (FR, HM, MY)
arr = lambda *q: np.array(q, float)


def turret(m, u, v, r, foot, top, tip, corbel=True, finish=STONE, cover=SLATE, slits=(), facing=0.0, sides=16):
    """A round corner turret with a cone of slate; with corbel it hangs on the wall on rings that grow outwards."""
    rings = [(r * .15, foot - r * 1.7), (r * .5, foot - r * 1.15), (r * .56, foot - r * 1.0), (r * .75, foot - r * .6), (r * .8, foot - r * .45), (r, foot - .1), (r + .12, foot), (r + .12, foot + .2)] if corbel else [(r, foot)]
    m.lathe((u, v, 0), [*rings, (r, foot + .25), (r, top - .5), (r + .25, top - .2), (r + .25, top)], sides, finish)
    m.lathe((u, v, 0), [(r + .45, top - .05), (r * .55, top + (tip - top) * .42), (.05, tip)], sides, cover)
    m.lathe((u, v, tip - .1), [(.08, 0), (.16, .2), (.03, .45), (.02, 1.3), (0, 1.35)], 6, LEAD)
    a = np.radians(facing)
    for y, w, h in slits:
        F = Frame(arr(u + r * np.cos(a), v + r * np.sin(a), 0), arr(np.cos(a), np.sin(a), 0))
        m.relief(F, box(-w / 2, y, w / 2, y + h), .0, .04, GLASS)
        m.relief(F, box(-w / 2 - .14, y - .14, w / 2 + .14, y + h + .14).difference(box(-w / 2, y, w / 2, y + h)), -.1, .1, finish)
        m.relief(F, box(-.05, y, .05, y + h).union(box(-w / 2, y + h * .6, w / 2, y + h * .6 + .1)), .04, .08, finish)


# --- Soubise -------------------------------------------------------------------------------------------------------------------------------------

PALACE = dict(pitch=3.85, rows=[dict(y=.7, high=4.1, wide=1.7, top="arch", fill="fine", crown="key"), dict(y=7.0, high=3.5, wide=1.6, top="seg", rail=1, out=.12, crown="mask")], ledges=[(5.7, .5, .45), (11.8, .8, .8)], order=[(.4, 5.6, .7, .22, "flat"), (6.4, 11.7, .62, .2, "flat")],
    dormers=dict(kind="round", y=.5, wide=1.25, high=1.7, z=-.8, every=2, inner=True))
ARCHIVES = dict(pitch=3.9, rows=[dict(y=.9, high=3.0, wide=1.5), dict(y=5.6, high=2.9, wide=1.45), dict(y=10.0, high=2.4, wide=1.4)], ledges=[(4.6, .3, .2), (9.2, .25, .18), (14.2, .7, .7)], dormers=dict(kind="zinc", y=.5, wide=1.1, high=1.4, z=-.7, every=2, inner=True))


def soubise(m, plans, site):
    """The horseshoe court with its 56 columns in pairs, the palace of 1705 behind it, and the gate of 1375 with two turrets that is left of the house of Clisson."""
    H, w = between((-75.0, -83.6), (-64.2, -80.5))                                                         # Clisson's gate
    whole = whole_of(plans, .2).difference(Polygon(H.at(np.array([[-3.4, 0], [3.4, 0], [3.4, 0], [-3.4, 0]]), np.array([3., 3, -5, -5]))[:, :2]))
    ring = Polygon([(-73.0, -35.3), (-31.9, -27.7), (-27.6, -27.8), (-25.1, -28.3), (-20.4, -30.5), (-16.6, -33.8), (-13.9, -38.2), (-12.6, -42), (-11.5, -50.9), (-11.5, -54.4), (-12.3, -58.5), (-13.8, -61.7), (-16.4, -65), (-19.1, -67.2), (-22.9, -69.3), (-66.4, -77.2)])
    gallery = Polygon([(-64.9, -90), (2, -90), (2, -24.9), (-73.7, -24.9)]).intersection(whole).buffer(0)
    gallery = shapely.union_all([g for g in shapely.get_parts(gallery) if g.area > 60])
    walk = ring.buffer(2.5, join_style="mitre").difference(ring)
    gate = box(-13, -46.9, 1, -42.9)
    wall = gallery.difference(ring.buffer(2.5, join_style="mitre")).difference(gate)
    palace = Polygon([(-96, -90), (-64.8, -90), (-74.8, -16.9), (-96, -16.9)])
    side = box(-44, -25, 1, 26)
    rest = whole.difference(gallery)
    block(m, rest.union(wall), site, lambda p, n, l: PALACE if palace.buffer(.4).contains(Point(p)) else PLAIN if p[0] > -73 and p[1] < -25 else ARCHIVES, 15.0, hip(15.0, 22.8, 6), [(wall, 7.4, FLAT, PLAIN), (palace.intersection(rest), 12.8, mansard(12.8, 6.2, 2.1, 2.8, 6.5), None),
        (side.intersection(rest), 13.2, mansard(13.2, 3.4), dict(ARCHIVES, rows=[*ARCHIVES["rows"][:2], dict(y=9.7, high=2.0, wide=1.3)], ledges=[(4.6, .3, .2), (9.0, .25, .18), (12.5, .6, .6)]))], court=lambda p, n, l: PALACE if palace.buffer(.4).contains(Point(p)) and p[0] > -80 else ARCHIVES if l > 6 else COURT)
    under = walk.intersection(ring.buffer(2.6)).difference(gate).difference(rest)
    slab(m, under, 6.0, up=False)
    slab(m, under.buffer(.3).difference(wall), 7.4, LEAD)
    line = np.array(shapely.geometry.polygon.orient(ring, 1.0).exterior.coords)[:-1]
    k0 = int(np.argmin(np.hypot(*(line - [-66.4, -77.2]).T)))
    line = np.roll(line, -k0, axis=0)                                                                      # from the palace all around and back to it, with the court on the left
    path = LineString(line)
    n = int(round(path.length / 5.25))
    at = lambda s: np.array(path.interpolate(s).coords[0])
    for a, b in zip(line[:-1], line[1:]):                                                                  # the beam and the balustrade
        F, l = between(b, a)
        m.block(F, -l / 2 - .1, l / 2 + .1, 5.6, 6.6, -1.1, 0)
        m.relief(F, box(-l / 2, 5.6, l / 2, 7.4), -1.12, -1.1, back=True)
        m.ledge(F, -l / 2 - .15, l / 2 + .15, 6.9, .5, -.1, .55)
        balustrade(m, F, -l / 2, l / 2, 7.4, 1.05, 0, 5.2)
    for k in range(n + 1):
        s = min(max(path.length * k / n, .8), path.length - .8)
        p, q = at(s - .5), at(s + .5)
        d = (q - p) / np.hypot(*(q - p))
        out = arr(d[1], -d[0])
        if gate.buffer(-.2).contains(Point(at(s) + out)):
            continue
        for e in (-.52, .52):
            c = at(s) + d * e + out * .55
            m.block(Frame(arr(*c, 0), arr(*out, 0)), -.42, .42, -1, .5, -.42, .42)
            column(m, (*c, .5), .3, 5.1)
    F, l = between((-66.6, -77.2), (-72.3, -35.2))                                                        # the palace: pairs of columns before the middle, a gable with two reclining figures
    for e in (-1, 1):
        for x in (2.2, 3.0, 6.0, 6.8):
            for y0, y1, r in ((.0, 5.6, .36), (6.5, 11.6, .32)):
                m.block(F, e * x - .5, e * x + .5, y0 - (1 if y0 == 0 else 0), y0 + .6, 0, 1.5)
                column(m, F.at([e * x, y0 + .6], .95), r, y1 - y0 - .6)
    m.block(F, -7.5, 7.5, 5.6, 6.5, 0, 1.45)
    m.block(F, -7.5, 7.5, 11.6, 12.7, 0, 1.4)
    pediment(m, F, 0, 12.7, 7.7, 3.2, 1.2, 2.4)
    for e in (-1, 1):
        figure(m, F, e * 5.4, 13.9, .8, 1.7, "seated_robe", luck=e + 1, flip=e < 0)
    G, w = between((-6.95, -50.6), (-7.75, -39.2))
    court_gate(m, G, 0, 3.7, 6.2, 9.4, 2, .4, .9, "arms", 1.2)
    body = box(-3.4, -1.5, 3.4, 11.4)
    q = Polygon([(-1.75, -1.5), (1.75, -1.5), (1.75, 3.0), (1.45, 4.1), (.8, 5.1), (0, 5.8), (-.8, 5.1), (-1.45, 4.1), (-1.75, 3.0)])
    holes = [q, box(-.7, 7.3, .7, 9.2)]
    m.relief(H, body.difference(shapely.union_all(holes)), -5.0, .3)
    m.relief(H, q.buffer(.35).difference(q).intersection(box(-3, -1, 3, 7)), .3, .5)
    m.relief(H, q, -.55, -.5, WOOD, sides=False)
    m.relief(H, box(-.7, 7.3, .7, 9.2), -.1, -.05, GLASS, sides=False)
    m.relief(H, box(-.06, 7.3, .06, 9.2).union(box(-.7, 8.4, .7, 8.5)), -.05, .15)
    m.ledge(H, -3.5, 3.5, 6.6, .25, .3, .2)
    m.ledge(H, -3.6, 3.6, 11.0, .4, .3, .3)
    a, b = H.at([-3.4, 0], -2.4), H.at([3.4, 0], -2.4)
    FR.gable_roof(m, a[:2], b[:2], 2.7, 11.4, 15.2)
    for e in (-1, 1):
        p = H.at([e * 3.3, 0], .1)
        turret(m, p[0], p[1], 1.55, 6.3, 12.6, 17.6, slits=[(8.0, .6, 1.3), (10.8, .5, .9)], facing=np.degrees(np.arctan2(H.n[1], H.n[0])))
    chimneys(m, [(-84, v, (1, 0), 3) for v in (-76, -64, -40, -28)] + [(-7, -8, (0, 1), 2.6), (-7, 12, (0, 1), 2.6)], 18, 22.6)
    return rest.union(wall).union(shapely.union_all([Polygon(H.at(np.array([[x0, 0], [x1, 0], [x1, 0], [x0, 0]]), np.array([.3, .3, -5, -5]))[:, :2]) for x0, x1 in ((-3.4, -1.75), (1.75, 3.4))]))


ROHAN = dict(bays=9, rows=[dict(y=.6, high=3.9, wide=1.45, top="arch", fill="fine", crown="key"), dict(y=6.3, high=4.0, wide=1.4), dict(y=12.6, high=2.2, wide=1.35)], ledges=[(5.3, .4, .35), (11.5, .4, .4), (16.0, .8, .8)], rough=[(.3, 5.2, .5)])
STABLE = dict(pitch=3.3, rows=[dict(y=.7, high=2.9, wide=1.35), dict(y=4.8, high=1.9, wide=1.25)], ledges=[(4.1, .25, .2), (7.6, .5, .5)], rough=[(.4, 4.0, .5)], dormers=dict(kind="round", y=.3, wide=1.1, high=1.3, z=-.5, every=2, inner=True))


def rohan(m, plans, site):
    whole = whole_of(plans, .25)
    house = box(-79.5, 27.2, -38.9, 45)
    block(m, whole, site, lambda p, n, l: dict(ROHAN, bays=max(int(round(l / 2.45)), 1)) if p[1] > 26 and p[0] < -38 else STABLE, 8.2, hip(8.2, 12.4, 5.5), [(house, 16.9, mansard(16.9, 3.2, 1.6, 1.8, 6.5), None)], court=STABLE)
    F, l = between((-78.4, 27.6), (-57.5, 27.6))
    m.block(F, -4.2, 4.2, -1, .55, 0, 1.6)
    pediment(m, F, 0, 16.9, 4.4, 2.0, .3, 1.4)
    G, w = between((-74.5, -5.35), (-60.2, -5.65))
    court_gate(m, G, 0, 3.7, 5.6, 8.2, 1, .4, .6, "arms")
    for e in (-1, 1):
        a, b = sorted((e * 3.3, e * 5.2))
        m.relief(G, box(a, -1.5, b, 6.6), -.9, 0, back=True)
        m.ledge(G, a, b, 6.2, .45, 0, .35)
    H, w = between((-34.0, 28.3), (-25.0, 28.1))                                                           # the horses of Apollo at the trough
    m.relief(H, box(-4.2, 3.2, 4.2, 7.3), 0, .1)
    for x, k, h in ((-2.6, "horse_rear", 3.2), (.2, "horse_walk", 2.7), (2.6, "horse_rear", 3.0)):
        figure(m, H, x, 3.6, .05, h, k, flip=x > 0)
    figure(m, H, -.4, 3.4, .5, 2.6, "groom")
    chimneys(m, [(-70, 36, (0, 1), 3), (-58, 36, (0, 1), 3), (-46, 36, (0, 1), 3), (-30, -7, (0, 1), 2.4)], 19, 24)
    return whole


# --- Carnavalet ----------------------------------------------------------------------------------------------------------------------------------

SEVIGNE = dict(pitch=3.9, rows=[dict(y=1.1, high=2.9, wide=1.45, crown="mask"), dict(y=6.5, high=3.1, wide=1.45, crown="flat")], ledges=[(5.0, .35, .3), (10.6, .7, .7)], rough=[(.4, 4.9, .5)], order=[(5.6, 10.5, .55, .18, "flat")],
    dormers=dict(kind="stone", y=.3, wide=1.2, high=1.6, z=-.1, every=2, inner=True))
YARD = dict(pitch=3.75, rows=[dict(y=.3, high=3.9, wide=2.2, top="arch", fill="fine", crown="mask"), dict(y=6.1, high=3.0, wide=1.45)], ledges=[(5.0, .35, .3), (10.6, .7, .7)], dormers=dict(kind="round", y=.3, wide=1.2, high=1.5, z=-.1))
SEASONS = dict(pitch=4.6, rows=[dict(y=.3, high=3.9, wide=2.0, top="arch", fill="fine"), dict(y=6.1, high=3.0, wide=1.3)], between=[dict(kind="statue", y=6.0, high=3.0, wide=1.2)], ledges=[(5.0, .35, .3), (10.6, .7, .7)], dormers=dict(kind="tall", y=.3, wide=1.2, high=1.7, z=-.1))


def carnavalet(m, plans, site):
    whole = whole_of(plans, .3)
    tall = [(box(-57, -41, -48.6, 5), 11.4, hip(11.4, 17.4, 4.5), None)]
    def kind(p, n, l):
        return SEVIGNE
    def court(p, n, l):
        return SEASONS if -52 < p[0] < -46 and 9 < p[1] < 31 else YARD
    block(m, whole, site, kind, 11.4, hip(11.4, 15.8, 4.6), tall, court=court, gates=[((-40.2, 36.75), 3.0, 5.0, "door")])
    F, l = between((-34.4, 36.9), (-46.0, 36.6))
    for e in (-1, 1):
        figure(m, F, e * 3.2, 1.7, .12, 1.8, "lion_walk", flip=e < 0)                                       # the lions beside the door
        m.block(F, e * 3.2 - 1.4, e * 3.2 + 1.4, 1.2, 1.6, 0, .55)
    figure(m, F, 0, 5.5, .1, 1.6, "putto")
    G, w = between((-25.6, -18.9), (-25.6, -10.4))    # the gate of the drapers in the garden: a tall roof over an arch
    steep(m, box(-30.4, -19.0, -25.2, -10.3), 11.4, 19.0, 1.7, .8)
    m.relief(G, round_top(3.4, 5.4, 0, 0, 8), .02, .06, DARK, sides=False)
    m.relief(G, round_top(3.4, 5.4, 0, 0, 8).buffer(.4).difference(round_top(3.4, 5.4, 0, 0, 8)).intersection(box(-3, 0, 3, 6)), 0, .2)
    FR.dormer(m, G, 0, 11.7, 1.6, 2.4, "tall", .1)
    chimneys(m, [(-52, v, (1, 0), 2.4) for v in (-34, -14, 4)] + [(-24, 33.5, (0, 1), 2.2), (-3, 20, (1, 0), 2.2)], 14.5, 20)
    return whole


# --- Salé ----------------------------------------------------------------------------------------------------------------------------------------

SALE = dict(bays=7, rows=[dict(y=1.0, high=3.4, wide=1.6), dict(y=6.3, high=4.2, wide=1.75, rail=1, out=.12), dict(y=12.2, high=2.2, wide=1.6)], ledges=[(5.3, .4, .35), (11.3, .35, .3), (15.5, .8, .8)], quoins=0, order=[(.4, 15.4, .8, .14, "rough")],
    dormers=dict(kind="zinc", y=.6, wide=1.1, high=1.4, z=-.8, inner=True, every=2))
OUTHOUSE = dict(pitch=3.6, rows=[dict(y=.8, high=3.4, wide=1.7, top="arch", fill="fine")], ledges=[(5.3, .5, .45)], rail=1.0, rough=[(.4, 5.2, .55)])


def sale(m, plans, site):
    """The house of a tax farmer who grew rich on salt (1659): a wide gable crowded with carving over the court, two pavilions to the garden."""
    whole = whole_of(plans, .5)
    ends = [(box(-23, -21, -14, -12.6), 16.4, None, dict(SALE, bays=2)), (box(-23, 12.6, -14, 21), 16.4, None, dict(SALE, bays=2))]
    block(m, whole, site, lambda p, n, l: OUTHOUSE if p[0] > .8 else dict(SALE, bays=max(int(l / 3.7), 1)), 16.4, mansard(16.4, 4.2, 1.6, 2.2, 7), [*ends, (box(.6, -40, 45, 40), 6.0, FLAT, OUTHOUSE)])
    for v0, v1 in ((-20.6, -12.7), (12.7, 20.2)):
        steep(m, box(-21.4, v0, -13.6, v1), 16.6, 25.0, 2.9, .9, bulge=((0, 0), (.22, .45), (1, 1)))
    for a, b, wide in (((.1, -20.4), (.1, 1.6), 5.2), ((-18.2, 12.4), (-18.2, -12.4), 4.2)):
        F, l = between(a, b)
        t = np.linspace(-1, 1, 13)
        bow = Polygon([(x * wide, 16.4 + (wide * .46) * (1 - x * x) + .4) for x in t[::-1]] + [(-wide, 16.4), (wide, 16.4)])
        m.relief(F, bow, -.7, .25)
        m.relief(F, bow.difference(bow.buffer(-.42)), .25, .75)
        rows = [(x, 16.9 + (wide * .4) * (1 - (x / wide) ** 2) * h) for x in np.linspace(-wide * .75, wide * .75, 11) for h in (.15, .6)]
        m.buds(F.at(np.array(rows), np.full(len(rows), .28)), (.36, .24, .4), STONE)
        for e in (-1, 1):
            figure(m, F, e * wide * .42, 16.9, .3, 1.5, "lion_sit", flip=e < 0)
        pediment(m, F, 0, 11.5, 2.4, 1.1, .2, .4)
        for k in range(3):
            m.block(F, -2 - k * .35, 2 + k * .35, -.6, .75 - k * .25, 0, 1.2 + k * .35)
    chimneys(m, [(-9, v, (1, 0), 3) for v in (-11, -4, 4, 11)], 21, 26)
    return whole


# --- Sens ----------------------------------------------------------------------------------------------------------------------------------------

SENS = dict(pitch=4.4, rows=[dict(y=1.0, high=1.9, wide=1.35, fill="cross", frame=.12), dict(y=5.0, high=3.4, wide=1.6, fill="cross", frame=.14)], ledges=[(4.2, .25, .2), (10.4, .5, .4)], dormers=[dict(kind="tall", y=.3, wide=1.3, high=2.6, z=.05, every=2), dict(kind="stone", y=1.2, wide=1.1, high=1.6, z=-.5, every=2, start=1)])
SENS_COURT = dict(SENS, dormers=dict(kind="stone", y=.6, wide=1.1, high=1.7, z=-.3, every=2))


def sens(m, plans, site):
    """The house of the archbishops of Sens, 1475 to 1507: a pointed gate, corner turrets on rings of stone, steep roofs with dormers like small churches."""
    whole = whole_of(plans, .4)
    block(m, whole, site, lambda p, n, l: SENS if l > 8 else dict(SENS, dormers=()), 10.9, hip(10.9, 18.0, 4.3), court=SENS_COURT, gates=[((-1.5, 19.1), 3.4, 4.9, "door"), ((-2.3, 23.3), 1.2, 2.9, "door")])
    for (u, v, face) in ((.2, -10.9, -30), (.1, 10.8, 5), (-3.0, 27.6, 60)):
        turret(m, u, v, 1.75, 5.4, 13.2, 19.6, slits=[(6.6, .75, 1.7), (10.2, .6, 1.2)], facing=face)
    F, l = between((.05, 10.7), (-3.05, 27.5))                                                              # over the gate: a pointed arch with its hood, and the watch above it
    q = Polygon([(-1.7, 0), (1.7, 0), (1.7, 3.2), (1.35, 4.3), (.75, 5.2), (0, 5.9), (-.75, 5.2), (-1.35, 4.3), (-1.7, 3.2)])
    m.relief(F, q.buffer(.4).difference(q).intersection(box(-3, 0, 3, 8)), 0, .28)
    m.relief(F, q.difference(box(-2, -1, 2, 3.4)), .02, .06, STONE, sides=False)
    m.block(F, -2.2, 2.2, 9.0, 11.6, .2, 1.0)
    for x in np.linspace(-1.9, 1.9, 5):
        m.block(F, x - .18, x + .18, 8.2, 9.0, 0, .85)
        m.block(F, x - .28, x + .28, 11.6, 12.4, .3, .9)
    c = Point(-11.4, -1.4).buffer(2.9, cap_style="square").envelope                                         # the stair tower in the court, with a turret of its own
    G = shapely.geometry.polygon.orient(c, 1.0)
    p = np.array(G.exterior.coords)[:-1]
    for a, b in zip(p, np.roll(p, -1, axis=0)):
        front(m, a, b, dict(bays=1, rows=[dict(y=y, high=1.6, wide=.9, fill="cross", frame=.1) for y in (3.2, 7.4, 11.8, 15.4)], ledges=[(17.6, .5, .4)]), 18.2)
    steep(m, G, 18.2, 24.4, 2.2, .7)
    turret(m, c.bounds[0], c.bounds[3], 1.15, 13.4, 19.4, 24.0, slits=[(16, .4, .9)], facing=135)
    chimneys(m, [(-4.2, 4, (0, 1), 2.4), (-16, -8, (1, 0), 2.4), (-28, -3.6, (1, 0), 2.2), (-10, 23, (0, 1), 2.2)], 15, 20.4)
    return whole.union(c)


# --- Sully ---------------------------------------------------------------------------------------------------------------------------------------

SULLY = dict(pitch=4.1, rows=[dict(y=.9, high=3.0, wide=1.5, crown="round"), dict(y=6.2, high=3.1, wide=1.5, crown="gable")], between=[dict(kind="niche", y=6.5, high=2.7, wide=1.0, canopy=False)], ledges=[(4.95, .3, .25), (10.7, .8, .8)], order=[(5.4, 10.6, .3, .1, "strip")],
    dormers=dict(kind="round", y=.25, wide=1.35, high=1.9, z=.05))
STREETSIDE = dict(SULLY, bays=3, between=(), rows=[dict(y=.6, high=3.4, wide=1.9, top="arch", fill="iron", crown="mask"), dict(y=6.2, high=3.1, wide=1.5, crown="both")])


def sully(m, plans, site):
    whole = whole_of(plans, .3)
    pavilions = [box(-9.3, -17, .4, -6.5), box(-9.3, 4.35, .4, 17)]
    low = box(-9.3, -6.6, .4, 4.4)
    block(m, whole, site, lambda p, n, l: STREETSIDE if p[0] > -1 else SULLY, 11.5, hip(11.5, 17.6, 4.7), [*[(p, 11.5, None, None) for p in pavilions], (low, 6.0, FLAT, dict(pitch=3.6, rows=[], ledges=[(5.2, .6, .5)], rail=1.0))], court=lambda p, n, l: dict(pitch=3.6, rows=[], ledges=[(5.2, .4, .3)]) if p[0] > -10 and -6.7 < p[1] < 4.5 else SULLY, gates=[((-.45, -1.1), 3.4, 4.8, "door"), ((-8.9, -1.1), 3.4, 4.8, "open")])
    for p in pavilions:
        steep(m, box(*p.intersection(whole).bounds), 11.7, 19.8, 3.4, .9)
    F, l = between((-.4, -6.5), (-.4, 4.3))
    for x in (-3.4, 3.4):
        figure(m, F, x, 7.0, -.5, 1.4, "lion_lie", flip=x < 0)
    G, w = between((-33.75, -10.1), (-33.75, 7.2))
    for e in (-1, 1):
        m.block(G, e * 1.9 - .5, e * 1.9 + .5, -1, 1.5, 0, 2.2)                                             # sphinxes beside the steps
        figure(m, G, e * 1.9, 1.5, 1.2, 1.1, "lion_lie", flip=e < 0)
    for k in range(4):
        m.block(G, -1.4, 1.4, -.5, .9 - k * .2, 0, .8 + k * .36)
    chimneys(m, [(-38, -8, (1, 0), 3), (-38, 6, (1, 0), 3), (-21, 12, (0, 1), 2.4), (-21, -13.4, (0, 1), 2.4)], 16, 21.6)
    return whole


# --- Aumont, Beauvais, Saint-Aignan, Guénégaud ---------------------------------------------------------------------------------------------------

AUMONT = dict(pitch=3.35, rows=[dict(y=1.2, high=3.3, wide=1.6, rail=1, out=.1), dict(y=6.0, high=3.0, wide=1.5, crown="key")], ledges=[(5.2, .3, .2), (10.4, .7, .7)], order=[(.4, 10.3, .55, .1, "strip")], dormers=dict(kind="round", y=.4, wide=1.2, high=1.6, z=-.5, every=2, inner=True))


def aumont(m, plans, site):
    whole = whole_of(plans, .4)
    new = box(-9.4, 13.2, 18, 90).union(box(-30, 63, 5, 90))
    flat = dict(pitch=3.4, rows=[dict(y=y, high=1.9, wide=1.5) for y in (1.0, 4.4, 7.8, 11.2, 14.6)], ledges=[(17.2, .4, .3)])
    block(m, whole, site, AUMONT, 11.2, mansard(11.2, 3.6, 1.6, 1.8, 6), [(box(-9.4, 13.2, 18, 47), 17.8, [(.8, 18), (4, 21)], flat), (box(-34, 64, 6, 90), 15.6, [(.8, 15.8), (4, 19)], flat)], gates=[((-13, -12.8), 3.3, 4.9, "door")])
    F, l = between((-25.6, -12.6), (-.4, -13.0))
    G, w = between((-29.4, 47.5), (-28.0, 32.0))
    pediment(m, F, 0, 11.2, 3.6, 1.6, .25, 1)
    pediment(m, G, 0, 11.2, 4.2, 1.8, 0, 1.2)
    chimneys(m, [(-20, -9, (1, 0), 2.4), (-6, -9, (1, 0), 2.4), (-25, 24, (1, 0), 2.4), (-26, 40, (1, 0), 2.4), (-27, 56, (1, 0), 2.4)], 14, 19)
    return whole


BEAUVAIS = dict(bays=7, rows=[dict(y=.4, high=3.4, wide=2.7, top="flat", fill="shop", only=[0, 1, 2, 4, 5, 6], frame=.1), dict(y=4.3, high=1.7, wide=2.7, top="arch", only=[0, 1, 2, 4, 5, 6], fill="fine"), dict(y=7.5, high=4.1, wide=1.85, rail=1, out=.5, crown="key"), dict(y=13.6, high=3.1, wide=1.75, crown="key"), dict(y=17.4, high=1.3, wide=1.5)],
    order=[(7.2, 16.8, .9, .16, "rough")], ledges=[(6.5, .5, .5), (12.6, .3, .25), (16.9, .3, .25), (19.2, .7, .75)], dormers=dict(kind="stone", y=.4, wide=1.15, high=1.6, z=-.3))


def beauvais(m, plans, site):
    whole = whole_of(plans, .3)
    block(m, whole, site, lambda p, n, l: BEAUVAIS if n[0] > .8 and l > 12 else dict(pitch=3.9, rows=[dict(y=.3, high=3.8, wide=2.1, top="arch", fill="fine"), dict(y=5.0, high=1.0, wide=1.3, top="eye"), dict(y=7.5, high=4.1, wide=1.6, rail=2, out=.6), dict(y=13.6, high=3.1, wide=1.5)],
        order=[(7.2, 12.4, .6, .2, "flat")], ledges=[(6.5, .5, .5), (12.6, .3, .25), (19.2, .7, .7)], rough=[(.3, 6.4, .5)]), 20.0, mansard(20.0, 3.4, 1.8, 1.8, 6), court=None, gates=[((0, 0), 3.1, 4.7, "door")])
    F, l = between((0, -14.6), (0, 14.6))
    hollow = round_top(4.6, 6.3, 0, 0, 10)                                                                 # the door stands in a hollow under a bowed balcony
    m.relief(F, hollow.buffer(.5).difference(hollow).intersection(box(-4, 0, 4, 7)), 0, .45)
    slab(m, Polygon([F.at([x, 0], z)[:2] for x, z in ((-2.6, 0), (2.6, 0), (2.2, .9), (1.2, 1.35), (-1.2, 1.35), (-2.2, .9))]), 7.0)
    m.block(F, -2.4, 2.4, 6.7, 7.0, 0, 1.2)
    balustrade(m, F, -2.4, 2.4, 7.0, .95, 1.2, 2.4)
    figure(m, F, 0, 5.6, .35, 1.1, "putto")
    chimneys(m, [(-7, v, (1, 0), 3) for v in (-13, -4.4, 4.4, 13)], 23, 27.4)
    return whole


AIGNAN = dict(pitch=4.0, rows=[dict(y=.2, high=4.3, wide=2.3, top="arch", fill="fine", crown="key"), dict(y=5.6, high=3.6, wide=1.5)], order=[(.2, 11.0, 1.0, .26, "flat")], ledges=[(11.0, .5, .4), (12.3, .7, .75)], dormers=dict(kind="stone", y=.4, wide=1.2, high=1.6, z=-.3))
TEMPLE = dict(pitch=5.0, rows=[dict(y=2.0, high=5.0, wide=2.0, top="arch", fill="cross"), dict(y=8.6, high=2.4, wide=1.4)], ledges=[(1.1, .3, .15), (7.8, .3, .25), (12.3, .7, .7)], dormers=dict(kind="stone", y=.4, wide=1.2, high=1.6, z=-.3, every=2))


def aignan(m, plans, site):
    """Three sides of the court have giant pillars; the fourth is a painted sham on the wall of Philippe Auguste."""
    whole = whole_of(plans, .5)
    block(m, whole, site, lambda p, n, l: TEMPLE if p[1] > 44 else AIGNAN if -26 < p[0] < 1 and 9 < p[1] < 45 or l > 14 else COURT, 13.0, hip(13.0, 18.0, 4.6), court=AIGNAN, gates=[((-12.4, 51.05), 3.6, 6.4, "door"), ((-12.4, 42.9), 3.2, 4.9, "open")])
    F, l = between((-7.4, 51.5), (-17.4, 50.7))
    q = round_top(5.2, 9.0, 0, 0, 10)
    for k, y in enumerate(np.arange(.2, 10.4, .75)):
        for e in (-1, 1):
            a, b = sorted((e * 2.75, e * (4.1 if k % 2 else 3.6)))
            m.block(F, a, b, y, y + .6, 0, .3)
    m.relief(F, q.buffer(.4).difference(q).intersection(box(-5, 0, 5, 10)), 0, .3)
    m.ledge(F, -4.2, 4.2, 10.6, .5, 0, .6)
    chimneys(m, [(-28, v, (1, 0), 2.6) for v in (12, 26, 40)] + [(-20, 47, (0, 1), 2.4), (-6, 47, (0, 1), 2.4)], 16.4, 21)
    return whole


GUENEGAUD = dict(pitch=3.15, rows=[dict(y=1.0, high=3.0, wide=1.4), dict(y=5.7, high=2.9, wide=1.4)], ledges=[(4.8, .3, .2), (9.8, .7, .75)], quoins=0, dormers=dict(kind="round", y=.4, wide=1.2, high=1.5, z=-.4, every=2, start=1))


def guenegaud(m, plans, site):
    whole = whole_of(plans, .3)
    block(m, whole, site, GUENEGAUD, 10.6, hip(10.6, 16.8, 3.6), court=GUENEGAUD, gates=[((-10.2, -14.35), 3.2, 4.7, "door"), ((-10.8, -8.15), 3.2, 4.5, "open")])
    F, l = between((-20.2, -14.7), (0, -14.0))
    m.ledge(F, -2.6, 2.6, 5.5, .35, 0, .5)
    for e in (-1, 1):
        LV.pilaster(m, F, e * 2.3, .6, 0, 5.4, .22)
    chimneys(m, [(-2.5, -3, (0, 1), 2.6), (-18.6, 3, (0, 1), 2.6), (-10, 9.6, (1, 0), 2.6), (-10, -11.3, (1, 0), 2.6)], 14.6, 20)
    return whole


# --- Lambert, Lauzun -----------------------------------------------------------------------------------------------------------------------------

LAMBERT = dict(pitch=3.35, rows=[dict(y=.9, high=2.4, wide=1.3, fill="iron"), dict(y=5.0, high=3.9, wide=1.5, crown="key"), dict(y=10.2, high=3.2, wide=1.4), dict(y=14.4, high=1.6, wide=1.3)], ledges=[(4.0, .45, .55), (9.5, .3, .25), (16.4, .7, .7)], dormers=dict(kind="round", y=.3, wide=1.1, high=1.3, z=-.4, every=2, inner=True))


def hotel_lambert(m, plans, site):
    """The house at the tip of the island: a gallery along the garden that ends in a round tower over the river, and a balcony on brackets along the quay."""
    whole = whole_of(plans, .4)
    block(m, whole, site, lambda p, n, l: LAMBERT, 17.2, hip(17.2, 21.4, 5), court=dict(LAMBERT, order=[(4.6, 9.4, .6, .2, "flat"), (10.0, 14.0, .5, .18, "flat")], ledges=[*LAMBERT["ledges"], (14.0, .2, .2)]))
    a, b = arr(-11.2, -55.6), arr(-17.6, -50.6)
    d = (b - a) / np.hypot(*(b - a))
    c = (a + b) / 2 + arr(d[1], -d[0]) * -.4
    r = 4.0
    m.lathe((*c, 0), [(r + .1, -1.5), (r + .1, 4.2), (r + .6, 4.4), (r + .6, 4.7), (r, 4.75), (r, 16.4), (r + .6, 16.9), (r + .6, 17.2)], 24, STONE)
    m.lathe((*c, 0), [(r + .7, 17.2), (r * .5, 20.6), (.2, 22.2), (0, 22.3)], 24, SLATE)
    for t in np.radians(np.arange(-108, 109, 36)) + np.arctan2(d[0], -d[1]):
        n = arr(np.cos(t), np.sin(t), 0)
        F = Frame(arr(*c, 0) + n * (r - .06), n)
        for y, h in ((5.4, 3.6), (10.6, 3.0)):
            m.relief(F, round_top(1.4, h, 0, y, 6), .02, .08, GLASS, sides=False)
            m.relief(F, round_top(1.4, h, 0, y, 6).buffer(.2).difference(round_top(1.4, h, 0, y, 6)), 0, .22)
            FR.flat_quads(m, F, [(-.05, y, .05, y + h), (-.7, y + h * .5, .7, y + h * .5 + .08)], .12, LV.PAINT)
    for p, q in (((-4.0, -44.4), (-1.0, -40.5)), ((-1.0, -40.5), (1.3, -31.1)), ((1.3, -31.1), (1.4, -19.0))):
        F, l = between(p, q)
        FR.railing(m, F, -l / 2, l / 2, 4.45, 1.0, 0, 1.15, ends=False)
    chimneys(m, [(-6, -33, (0, 1), 2.6), (-22, -29, (1, 0), 2.6), (-40, -12, (1, 0), 2.6), (-14, -4, (1, 0), 2.6), (-50, -20, (0, 1), 2.6)], 20, 25)
    return whole.union(Point(c).buffer(r, quad_segs=4))


LAUZUN = dict(bays=6, rows=[dict(y=.9, high=1.2, wide=1.15, top="seg", only=[1, 2, 3, 4, 5], fill="iron"), dict(y=3.9, high=4.0, wide=1.55, crown="key"), dict(y=9.7, high=3.2, wide=1.45, rail=1, out=.14)], ledges=[(3.1, .25, .15), (8.8, .3, .25), (14.0, .7, .75)],
    dormers=dict(kind="stone", y=.3, wide=1.2, high=1.8, z=-.2))


def lauzun(m, plans, site):
    whole = whole_of(plans, .4)
    block(m, whole, site, lambda p, n, l: LAUZUN if n[0] > .8 and p[0] > -2 else dict(LAUZUN, bays=max(int(l / 3.6), 1)), 14.8, hip(14.8, 20.4, 4.6), gates=[((0, -9.35), 2.9, 4.4, "door")])
    F, l = between((0, -11.1), (0, 11.2))
    m.relief(F, round_top(2.9, 7.6, -9.35, 0, 8).buffer(.35).difference(round_top(2.9, 7.6, -9.35, 0, 8)).intersection(box(-13, 0, -5, 9)), 0, .16)
    x0, x1 = -2.2, 3.4
    m.block(F, x0, x1, 8.95, 9.35, 0, 1.15)                                                                # the gilded balcony on its brackets
    for x in (x0 + .5, (x0 + x1) / 2, x1 - .5):
        for k in range(3):
            m.block(F, x - .28, x + .28, 7.9 + k * .35, 8.25 + k * .35, 0, .35 + k * .3)
    FR.railing(m, F, x0, x1, 9.35, 1.0, 0, 1.12, slab=False)
    m.buds(F.at(np.column_stack([np.arange(x0 + .3, x1, .5), np.full(len(np.arange(x0 + .3, x1, .5)), 9.85)]), np.full(len(np.arange(x0 + .3, x1, .5)), 1.14)), (.17, .05, .26), GOLD)
    for x in (-10.7, -3.0, 4.2, 10.9):                                                                     # rain pipes with golden dolphins
        m.block(F, x - .07, x + .07, 2.6, 14.0, .05, .2, LEAD)
        for y in (2.5, 6.0, 9.6, 13.0):
            m.buds(F.at([x, y], .2), (.17, .14, .3), GOLD)
    chimneys(m, [(-5, -9.8, (1, 0), 3), (-5, 2, (1, 0), 3), (-20, 9.9, (0, 1), 2.6)], 18, 24)
    return whole


#       place, direction of u, height of its ground, ids of the houses it replaces
PLACES = {
    "soubise": (652867.8, 6862366.2, -138.0, 35.2, ("0000000245158165",)),
    "rohan": (653076.0, 6862411.3, 50.3, 34.6, ("0000000245158167",)),
    "carnavalet": (653212.7, 6862085.7, -116.7, 35.0, ("0000000245185952",)),
    "sale": (653214.5, 6862388.0, -43.2, 36.6, ("0000000245187393", "0000000245187392")),
    "sens": (652951.4, 6861669.7, -99.4, 34.7, ("0000000245184591",)),
    "sully": (653311.8, 6861782.8, -115.4, 33.75, ("0000000245197410",)),
    "aumont": (652884.6, 6861845.8, 134.4, 36.4, ("0000000245184587",)),
    "beauvais": (652923.7, 6861901.5, 83.1, 35.26, ("0000000245184775", "0000000245184778")),
    "aignan": (652683.6, 6862549.8, -141.3, 35.6, ("0000000245158395",)),
    "guenegaud": (652947.9, 6862559.6, -129.8, 35.8, ("0000000245158540",)),
    "hotel_lambert": (653020.2, 6861444.8, 31.0, 33.5, ("0000000316905354", "0000000245196994", "0000000245196995", "0000000245196989")),
    "lauzun": (652969.6, 6861487.0, 60.6, 34.1, ("0000000245184327",))}


def build(name, homes, survey, part=None):
    return HM.sited(PLACES[name], globals()[name], homes, survey, part)
