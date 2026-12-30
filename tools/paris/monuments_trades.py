"""Where Paris trades: market halls of iron and glass, department stores, the hotels on the Place de l'Opéra and a windmill, for bake.py.

Ground plans and heights are those of the register and the laser scan, the fronts come from fronts.py: storeys, bays and orders read from photos.
Local coordinates (m): u and v as said for each building, z up from the ground.
"""
import math

import numpy as np
import shapely
from shapely.geometry import LineString, Point, Polygon, box

import fronts as FR
import lettering as LT
import louvre as LV
import mansions as HM
import monuments as MO
import monuments_modern as MX
import palaces as PA
import pedestals as PD
import villette as VI
from churches import BLUE, GOLD, SLATE, between, plane, round_top
from fire_stations import GATE_GREEN
from fronts import CREAM, figure, front, letters, slab, walls
from louvre import CLAY, PAINT
from monuments_centre import LEAF, MIMOSA
from monuments_east import BRICK
from monuments_modern import Level
from monuments_south import AZURE, CONCRETE, bars
from monuments_west import PANE, shell
from notre_dame import DARK, GLASS, IRON, LEAD, STONE, UP, WOOD, Frame, disc
from palaces import FLAT, VERDIGRIS
from towers import ALUMINIUM, BROWN as TW_BROWN, SMOKE

USES = (FR, HM, MO, MX, PD, VI, LT)


# --- Halls of iron and glass ------------------------------------------------------------------------------------------------------------------------------

def iron_bay(m, F, x0, x1, eave, foot, band, crown, iron, wall, door=False, vents=0.0, glass=SMOKE):
    """One field between two iron posts: a foot of `wall`, a band of crossed bars, an arch of glass up to `crown`, iron above it. foot, band: heights."""
    x, w = (x0 + x1) / 2, x1 - x0 - .5
    m.relief(F, box(x0, -1.5, x1, foot), -.3, 0, wall)
    if door:
        q = box(x - 1.15, 0, x + 1.15, foot - .35)
        m.relief(F, q.buffer(.16, join_style="mitre").intersection(box(x - 3, 0, x + 3, foot)), 0, .08, iron)
        m.relief(F, q, .08, .1, DARK, sides=False)
        VI.grid(m, F, x - 1.1, x + 1.1, .1, foot - .45, 4, 3, .03, iron, .12)
    m.block(F, x0, x1, foot - .1, foot + .12, 0, .18, iron)
    m.relief(F, box(x0, foot, x1, band), -.3, 0, glass)
    VI.lattice(m, F, x0 + .25, x1 - .25, foot + .16, band - .1, max(int(round(w / (band - foot) / 1.1)), 2), .05, .035, iron, .1, True)
    m.block(F, x0, x1, band - .1, band + .12, 0, .18, iron)
    rise = min(w / 2, (crown - band) * .55)
    a = np.linspace(0, np.pi, 13)
    hole = Polygon([(x - w / 2, band), (x + w / 2, band), *[(x + w / 2 * np.cos(t), crown - rise + rise * np.sin(t)) for t in a]])
    over = box(x0, band, x1, eave).difference(hole)
    if vents:                                                                              # a row of small panes under the gutter
        holes = [box(q - .33, eave - vents - .25, q + .33, eave - .3) for q in np.arange(x - w / 2 + .5, x + w / 2 - .2, .9)]
        holes = [h for h in holes if over.buffer(-.05).contains(h)]
        for h in holes:
            m.relief(F, h, -.12, -.1, glass, sides=False)
        over = over.difference(shapely.union_all(holes)) if holes else over
    m.relief(F, over, -.3, 0, iron)
    m.relief(F, hole.buffer(.16).difference(hole).intersection(over), 0, .1, iron)
    for e in (-1, 1):                                                                      # rings beside the arch
        r = min(rise * .19, .55)
        c = (x + e * (w / 2 - r * .9), crown - r * .75)
        m.relief(F, disc(*c, r, 4).difference(disc(*c, r * .72, 4)).intersection(over), 0, .08, iron)
    m.relief(F, hole, -.3, -.27, glass, sides=False)
    n = max(int(round(w / .82)), 3)
    for k in range(1, n):
        q = x - w / 2 + k * w / n
        top = crown - rise + rise * math.sqrt(max(1 - ((q - x) / (w / 2)) ** 2, 0))
        FR.flat_quads(m, F, [(q - .035, band, q + .035, top)], -.24, iron)
    FR.flat_quads(m, F, [(x - w / 2, y - .03, x + w / 2, y + .03) for y in np.arange(band + 1.7, crown - rise + .1, 1.7)], -.23, iron)


def iron_post(m, F, x, top, iron, foot=1.1):
    """A cast column that stands half out of the wall."""
    at = F.at([x, 0], .04)
    m.block(F, x - .32, x + .32, -1.5, foot, 0, .34, iron)
    m.lathe(at, [(.26, foot), (.18, foot + .2), (.16, top - 1.3), (.24, top - 1.15), (.18, top - 1.05), (.30, top - .55), (.32, top - .3)], 8, iron)


def temple(m, plans):
    """Carreau du Temple, 1863: two wide halls with a lantern along the ridge and a lower street between them. u along the ridges to the south-east, where a tall house of 1900
    has taken the end of one hall and of the street."""
    e, w, eave = 35.6, 32.75, 8.55
    end = {-1: e, 1: 14.2}                                                                 # of the hall on each side of v
    iron = VI.CANVAS
    ribs = [(w, eave), (22.0, 12.35), (22.0, 13.55), (18.75, 14.5), (15.5, 13.55), (15.5, 12.35), (4.7, 9.0), (0, 11.9)]
    top = lambda v: float(np.interp(abs(v), [r[0] for r in ribs[::-1]], [r[1] for r in ribs[::-1]]))
    for s in (-1, 1):                                                                      # the long sides: a stone gate in the first field and the last
        n = 13 if s < 0 else 9
        a, b = ((end[s], s * w), (-e, s * w)) if s > 0 else ((-e, s * w), (end[s], s * w))
        F, l = between(a, b)
        x = -l / 2 + np.arange(n + 1) * l / n
        for k in range(n):
            iron_bay(m, F, x[k], x[k + 1], eave, 2.9, 3.75, 7.6, iron, BRICK if 0 < k < n - 1 else STONE, door=k % 3 == 1 and 0 < k < n - 1)
            if k in (0, n - 1):
                gate(m, F, (x[k] + x[k + 1]) / 2)
        for q in x:
            iron_post(m, F, float(np.clip(q, -l / 2 + .2, l / 2 - .2)), eave, iron)
        m.ledge(F, -l / 2 - .2, l / 2 + .2, eave - .3, .45, 0, .5, iron)
    for u, way, sides in ((-e, -1, (-1, 1)), (e, 1, (-1,))):                               # the gables
        F, l = between((u, -way * w), (u, way * w))
        for hall in sides:
            side = hall * way                                                              # where it lies on this board
            x = side * np.linspace(4.7, w, 6)
            for k in range(5):
                iron_bay(m, F, *sorted((x[k], x[k + 1])), 8.2, 2.9, 3.75, 7.6, iron, BRICK, door=True)
            for q in x:
                iron_post(m, F, float(np.clip(q, -w + .2, w - .2)), 8.2, iron)
            m.block(F, *sorted((x[0], x[-1])), 7.95, 8.4, 0, .2, iron)
            # Glass up to the roof, with posts and one more beam.
            field = Polygon([(side * 4.7, 8.3), (side * w, 8.3), *[(side * v, z) for v, z in ribs[:7]]]).buffer(0)
            m.relief(F, field, -.3, -.27, SMOKE, sides=False)
            m.relief(F, field.difference(field.buffer(-.3, join_style="mitre")), -.3, .05, iron)
            for v in np.concatenate([np.linspace(4.7, w, 16)[1:-1], [15.5, 22.0]]):
                r = .12 if min(abs(v - 15.5), abs(v - 22.0)) < .01 else .045
                m.block(F, side * v - r, side * v + r, 8.3, top(v) - .1, -.27, .02 if r > .1 else -.16, iron)
            for y in (10.2, 12.3):
                g = LineString([(side * 4, y), (side * w, y)]).intersection(field)
                for q in shapely.get_parts(g):
                    m.block(F, q.bounds[0], q.bounds[2], y - .09, y + .09, -.27, 0, iron)
            m.lathe(F.at([side * 18.75, 14.4], -.1), [(.28, 0), (.28, .5), (.38, .6), (.05, 1.1)], 6, iron)
        if len(sides) == 2:                                                                 # the street in the middle: a gate of stone under a gable of glass
            m.relief(F, box(-4.7, -1.5, 4.7, 8.3), -.6, -.3, STONE)
            gate(m, F.moved(z=-.3), 0, 1.45)
            g = Polygon([(-4.7, 8.2), (4.7, 8.2), (4.7, 8.9), (0, 11.8), (-4.7, 8.9)])
            m.relief(F, g, -.4, -.35, SMOKE, sides=False)
            m.relief(F, g.difference(g.buffer(-.28, join_style="mitre")), -.4, .05, iron)
            for x_ in np.linspace(-4.7, 4.7, 9)[1:-1]:
                m.block(F, x_ - .04, x_ + .04, 8.3, 11.7 - abs(x_) * .62, -.35, -.2, iron)
        else:                                                                                # half of it, beside the house
            m.relief(F, Polygon([(0, -1.5), (4.7, -1.5), (4.7, 8.9), (0, 11.8)]), -.4, 0, STONE)
    F = Frame((end[1], 0, 0), (1, 0, 0))                                                     # a bare gable to the court of that house
    m.relief(F, Polygon([(0, -1.5), (w, -1.5), *ribs, (0, 11.9)]).buffer(0), -.3, 0, STONE)
    # Roofs: zinc, and glass along the ridges.
    for s in (-1, 1):
        u1 = end[s]
        long_ = u1 + e
        for (a, z0), (b, z1) in zip(ribs[:-1], ribs[1:]):
            if a == b:
                F = Frame(((u1 - e) / 2, s * a, 0), (0, s if a > 18 else -s, 0))
                m.relief(F, box(-long_ / 2, z0, long_ / 2, z1), -.05, 0, SMOKE, sides=False)
                VI.grid(m, F, -long_ / 2, long_ / 2, z0, z1, int(long_ / 2.75), 1, .05, iron, .03)
                continue
            glass = 15.4 < min(a, b) < 20 and a < 22.5 or b == 0
            out = .45 if a == w else 0
            z0 -= out * (z1 - z0) / (a - b)
            plane(m, [(-e - .1, s * (a + out), z0), (u1 + .1, s * (a + out), z0), (u1 + .1, s * b, z1), (-e - .1, s * b, z1)], SMOKE if glass else LEAD)
            k = np.linspace(-e, u1, int(long_ / (1.1 if glass else 2.75)))
            p0, p1 = (np.column_stack([k, np.full(len(k), s * v), np.full(len(k), z + .04)]) for v, z in ((a + out, z0), (b, z1)))
            bars(m, p0, p1, .05 if glass else .035, iron if glass else LEAD)
        for way in (-1, 1):
            m.block(Frame(((u1 - e) / 2, s * 18.75, 0), (0, way, 0)), -long_ / 2, long_ / 2, 14.4, 14.75, -.12, .12, iron)
        slab(m, box(-e, min(s * 4.2, s * 5.1), u1, max(s * 4.2, s * 5.1)), 9.05, LEAD)
    return shapely.union_all([box(-e, -w, e, -.3), box(-e, -.4, end[1], w)])


def gate(m, F, x, k=1.0):
    """A doorway of white stone with a curved top and a carved head over it."""
    q = round_top(2.3 * k, 3.3 * k, x, 0, 6)
    body = shapely.union_all([box(x - 1.95 * k, -1.5, x + 1.95 * k, 4.4 * k), shapely.affinity.scale(Point(x, 4.35 * k).buffer(1, quad_segs=6), 1.95 * k, 1.05 * k)])
    m.relief(F, body.difference(q), -.2, .42)
    m.relief(F, q.buffer(.22 * k).difference(q).intersection(box(x - 5, 0, x + 5, 9)), .42, .54)
    m.relief(F, q, -.2, .02, GLASS, sides=False)
    VI.grid(m, F, x - 1.1 * k, x + 1.1 * k, 0, 2.2 * k, 4, 4, .035, IRON, .06)
    m.ledge(F, x - 2.1 * k, x + 2.1 * k, 4.15 * k, .22, .42, .25)
    m.buds(F.at([[x, 4.8 * k], [x - .7 * k, 4.65 * k], [x + .7 * k, 4.65 * k]], .5), np.array([[.34, .22, .4], [.42, .16, .22], [.42, .16, .22]]) * k)


def saint_quentin(m, plans):
    """The market of 1866 on Boulevard de Magenta: brick, dark green iron and glass around a triangle. u points east, v north."""
    c = [(-15.1, 40.0), (-27.1, -19.1), (29.4, -31.4), (32.0, -19.2), (-.7, 37.3)]
    whole, eave, iron = Polygon(c), 8.7, GATE_GREEN
    for i, (n, doors) in enumerate(((0, ()), (8, (2, 5)), (2, (0, 1)), (9, (1, 4, 7)), (2, ()))):
        a, b = c[i], c[(i + 1) % 5]
        F, l = between(a, b)
        if not n:                                                                          # a bare wall to the neighbours
            m.relief(F, box(-l / 2, -1.5, l / 2, eave), -.3, 0, STONE)
            m.ledge(F, -l / 2, l / 2, eave - .3, .4, 0, .3, LEAD)
            continue
        x = -l / 2 + np.arange(n + 1) * l / n
        for k in range(n):
            iron_bay(m, F, x[k], x[k + 1], eave, 3.0, 3.95, 7.75, iron, BRICK, k in doors, vents=.75)
            c_ = (x[k] + x[k + 1]) / 2
            for x0, x1 in ((x[k], c_ - 1.35), (c_ + 1.35, x[k + 1])) if k in doors else ((x[k], x[k + 1]),):
                m.block(F, x0, x1, -1.5, 1.45, 0, .12, CONCRETE)
                m.block(F, x0, x1, 1.42, 1.62, 0, .2, STONE)
        for q in x:
            iron_post(m, F, float(np.clip(q, -l / 2 + .2, l / 2 - .2)), eave, iron, 3.0)
        m.ledge(F, -l / 2 - .2, l / 2 + .2, eave - .25, .45, 0, .55, iron)
        for q in np.arange(-l / 2 + .5, l / 2, .92):                                        # brackets under the gutter
            m.block(F, q - .07, q + .07, eave - .75, eave - .2, 0, .3, iron)
    LV.roof(m, whole.buffer(.35, join_style="mitre"), [(.3, 8.95), (7.0, 10.5), (13.0, 9.15), (13.6, 9.1), (17.5, 10.6)], 8.9)
    for (a, b), half in ((((-10.6, 26.0), (-17.8, -9.0)), 2.1), (((2.4, 19.6), (18.0, -6.2)), 2.1), (((-12.0, -14.4), (19.2, -22.3)), 2.1), (((-3.6, 2.2), (1.2, -7.0)), 3.0)):
        a, b = np.array(a), np.array(b)
        d = (b - a) / np.hypot(*(b - a))
        F, l = between(a, b)
        shape = LineString([a, b]).buffer(half, cap_style="flat")
        for q0, q1 in ((-half, 1), (half, -1)):
            G = Frame((*((a + b) / 2 + np.array([d[1], -d[0]]) * q0), 0), np.array([d[1], -d[0], 0]) * -q1)
            m.relief(G, box(-l / 2, 9.8, l / 2, 11.1), -.05, 0, SMOKE, sides=False)
            VI.grid(m, G, -l / 2, l / 2, 9.8, 11.1, int(l / 1.6), 1, .045, iron, .03)
        for p, s in ((a, -1), (b, 1)):
            G = Frame((*p, 0), (*(d * s), 0))
            m.relief(G, Polygon([(-half, 9.5), (half, 9.5), (half, 11.1), (0, 12.0), (-half, 11.1)]), -.05, 0, iron)
        FR.gable_roof(m, a, b, half, 11.1, 12.0, SMOKE, .15)
        k = max(int(l / 1.0), 2)
        for s in (-1, 1):
            w = np.array([d[1], -d[0]]) * s * (half + .1)
            t = np.linspace(0, 1, k + 1)[:, None]
            p = a + (b - a) * t
            bars(m, np.column_stack([p + w, np.full(k + 1, 11.08)]), np.column_stack([p, np.full(k + 1, 12.04)]), .035, LEAD)
    return whole


# --- Place de l'Opéra, 1862: one design for all the blocks around it ---------------------------------------------------------------------------------------

GRAND = dict(pitch=3.75, rows=[dict(y=.15, high=3.5, wide=2.75, fill="shop", sill=False, frame=.12), dict(y=4.35, high=2.1, wide=2.75, fill="iron", sill=False, frame=.1), dict(y=7.75, high=3.1, wide=1.45, fill="fine", crown="flat"), dict(y=12.1, high=2.5, wide=1.45, fill="fine", rail=1, out=.25),
        dict(y=18.35, high=1.9, wide=1.35, fill="fine", frame=.14)],
    order=[(7.6, 16.0, .72, .2, "flat"), (17.75, 20.6, .6, .1, "strip")], ledges=[(3.85, .22, .12), (6.9, .5, .75), (16.0, .35, .2), (16.95, .65, .95), (20.7, .5, .55)],
    dormers=[dict(kind="round", y=.75, wide=1.15, high=1.75, z=-.5), dict(kind="zinc", y=3.55, wide=.8, high=1.0, z=-1.35, every=2)])
COURT = dict(pitch=3.6, rows=[dict(y=y, high=1.9, wide=1.2, frame=.1) for y in (1.0, 4.4, 8.0, 12.0, 15.3, 18.4)], ledges=[(20.7, .4, .3)])


def grand_block(m, plans, party=(), awnings=(), cafe="", calm=.6, roof=((.6, 21.55), (2.3, 25.7), (6.2, 27.3)), stacks=()):
    """Shops with a low floor above them, a long balcony, two floors behind giant pilasters, a floor over the beam, and two rows of dormers. party: places on walls shared with ordinary houses. awnings: (from, to) of green ones."""
    whole = shapely.union_all(list(plans.values())).buffer(.05, join_style="mitre").buffer(-.05, join_style="mitre")
    whole = max(shapely.get_parts(whole), key=lambda g: g.area).simplify(calm)
    ring, top = whole.exterior, 21.2
    shared_ = [Point(q) for q in party]
    def kind(p, n, l):
        at = Point(p)
        if ring.distance(at) > .4:
            return COURT if l > 2.2 else dict(rows=[])
        if any(at.distance(q) < l / 2 + .5 and abs((np.array(q.coords[0]) - p) @ n) < 1.2 for q in shared_):
            return dict(rows=[])
        return dict(GRAND, bays=1) if 2.2 < l < 5.4 else dict(GRAND, bays=0, dormers=None) if l <= 2.2 else GRAND
    shell(m, [(whole, top, list(roof), walls(m, kind))])
    c = np.array(shapely.geometry.polygon.orient(whole, 1.0).exterior.coords)
    for a, b in zip(c[:-1], c[1:]):
        F, l = between(a, b)
        if any(Point((a + b) / 2).distance(q) < l / 2 + .5 and abs((np.array(q.coords[0]) - a) @ F.n[:2]) < 1.2 for q in shared_):
            continue
        FR.railing(m, F, -l / 2, l / 2, 7.4, .95, 0, .7, ends=False, slab=False)              # they run around the whole block
        FR.railing(m, F, -l / 2, l / 2, 17.6, .75, 0, .85, ends=False, slab=False)
        for x in np.arange(-l / 2 + .5, l / 2 - .3, .94):
            m.block(F, x - .11, x + .11, 6.35, 6.95, 0, .55)
    for a, b in awnings:
        F, l = between(np.array(a, float), np.array(b, float))
        n = max(int(l / 3.75), 1)
        for i in range(n):
            x0, x1 = -l / 2 + (i + .08) * l / n, -l / 2 + (i + .92) * l / n
            z = np.array([.1, .1, 1.9, 1.9])
            q = np.array([[x0, 3.75], [x1, 3.75], [x1, 2.75], [x0, 2.75]])
            m.quads([F.at(q, z)], [(F.n * .5 + UP * .85)], GATE_GREEN)
            m.quads([F.at(q[::-1], z[::-1])], [-(F.n * .5 + UP * .85)], GATE_GREEN)
            m.relief(F, box(x0, 2.5, x1, 2.75), 1.88, 1.9, GATE_GREEN, back=True)
            if cafe and i % 2 == 0:
                LT.word(m, F, "cinzel", cafe, (x0 + x1) / 2, 2.555, .14, 1.9, .008, GOLD, sides=False)
    for x, y, along, w in stacks:
        FR.chimney(m, x, y, along, w, 24.5, 28.6)
    return whole


def grand_hotel(m, plans):
    """With the Café de la Paix at its corner. The letters of the hotel stood before the upper balcony, as on a photo of 1984."""
    whole = the_grand_hotel(m, plans)
    for a, b, side in (((-125.0, 21.0), (-82.8, 31.2), 1), ((-82.6, 31.4), (-90.0, 60.0), -1)):
        F, l = between(np.array(a), np.array(b))
        LT.word(m, F, "cinzel", "CAFÉ DE LA PAIX", side * (l / 2 - 8.5), 7.62, .66, .76, .05, GOLD, gap=.14, back=True)
        LT.word(m, F, "jost", "GRAND HOTEL", side * (l / 2 - 9.5), 17.72, .85, .92, .06, PAINT, gap=.2, back=True)
    return whole


the_grand_hotel = lambda m, plans: grand_block(m, plans, cafe="CAFÉ DE LA PAIX", awnings=(((-125.0, 21.0), (-82.8, 31.2)), ((-82.6, 31.4), (-90.0, 60.0))), stacks=[(-150, 22, (1, .23), 6), (-118, 30, (1, .23), 6), (-178, 60, (.3, 1), 6), (-168, 90, (.3, 1), 5), (-122, 76, (-.75, .65), 6)])
opera_north_east = lambda m, plans: grand_block(m, plans, party=((14, 100), (23, 110), (31, 97), (36.5, 67), (18, 122), (7, 102.8)), stacks=[(-12, 62, (.25, 1), 5), (4, 66, (.25, 1), 5), (22, 90, (.25, 1), 5)])
opera_east = lambda m, plans: grand_block(m, plans, party=((1.4, 7.5), (5.2, -9)), stacks=[(-4, -1, (1, .25), 4)])
opera_south_east = lambda m, plans: grand_block(m, plans, stacks=[(12, -42, (1, -.3), 6), (30, -50, (1, -.3), 6), (-6, -72, (.25, -1), 5), (24, -78, (.5, .8), 5)])
opera_south = lambda m, plans: grand_block(m, plans, party=((-68, -86), (-54, -84), (-41, -90)), stacks=[(-60, -66, (.6, .8), 5), (-46, -70, (.25, -1), 5)])
opera_south_west = lambda m, plans: grand_block(m, plans, party=((-90.5, -40.7), (-113, -25), (-105, -26), (-98.5, -32), (-121, -20)), stacks=[(-84, -32, (.7, -.7), 5), (-90, -14, (1, .25), 5)])


# --- The department stores: iron, enamel and Art Deco -------------------------------------------------------------------------------------------------------

def panes(m, F, x0, x1, y0, y1, floors=(), nx=3, z=-.45, frame=IRON, band=.55, spandrel=IRON, glass=GLASS, mid=True):
    """A tall window through several floors: glass, thin bars and a band at each floor."""
    m.relief(F, box(x0, y0, x1, y1), z - .02, z, glass, sides=False)
    levels = [y0, *[y for y in floors if y0 + .8 < y < y1 - .8], y1]
    w = .05
    b = [(x0 + (x1 - x0) * k / nx - w, y0, x0 + (x1 - x0) * k / nx + w, y1) for k in range(nx + 1)]
    b += [(x0, a + (c - a) * .68 - .04, x1, a + (c - a) * .68 + .04) for a, c in zip(levels[:-1], levels[1:])] if mid else []
    FR.flat_quads(m, F, b, z + .06, frame)
    for y in levels[1:-1]:
        m.block(F, x0, x1, y - band / 2, y + band / 2, z, z + .16, spandrel)


def canopy(m, shape, y, thick=.4, edge=IRON, under=PANE, step=3.4):
    """A long roof over the pavement, lit from below."""
    slab(m, shape, y + thick, LEAD)
    slab(m, shape, y, under, up=False)
    for g in shapely.get_parts(shape):
        for ring in (g.exterior, *g.interiors):
            c = np.array(shapely.geometry.polygon.orient(Polygon(ring), 1.0 if ring is g.exterior else -1.0).exterior.coords)
            for a, b in zip(c[:-1], c[1:]):
                F, l = between(a, b)
                if l > .3:
                    m.relief(F, box(-l / 2, y - .1, l / 2, y + thick), -.1, .0, edge, sides=False)


SAUVAGE = (12.9, 16.6, 20.3)                                     # floors behind the tall windows


def sauvage(m, a, b, top):
    """Pale stone in ribs and steps around tall bays, the balconies above them like shells."""
    F, l = between(a, b)
    holes, tall = [], []
    solid = [box(-l / 2, -1.5, l / 2, top)]
    if l < 10:                                                    # a cut corner: one wide bay
        tall = [(0, 5.6, 9.2, 24.2, 4)]
        solid.append(box(-l / 2 + .8, top, l / 2 - .8, top + .9))
        solid.append(box(-l / 2 + 1.9, top, l / 2 - 1.9, top + 1.7))
    elif l < 30:                                                  # to Rue de la Monnaie: a gable around the widest bay
        tall = [(-9.6, 2.7, 9.2, 25.2, 2), (-6.0, 1.1, 9.2, 23.6, 1), (0, 6.6, 9.2, 28.2, 5), (6.0, 1.1, 9.2, 23.6, 1), (9.6, 2.7, 9.2, 25.2, 2)]
        for w, y in ((6.6, 1.0), (5.4, 2.0), (4.2, 2.9), (2.8, 3.7), (1.2, 4.3)):
            solid.append(box(-w, top - .1, w, top + y))
    else:
        mid = l - 2 * 5.9
        n = int(round(mid / 4.6))
        tall = [(-l / 2 + 3.0, 2.8, 9.2, 26.0, 2), *((-mid / 2 + (i + .5) * mid / n, mid / n - 1.25, 9.2, 23.8, 3) for i in range(n)), (l / 2 - 3.0, 2.8, 9.2, 26.0, 2)]
        for e in (-1, 1):
            solid += [box(*sorted((e * (l / 2 - .9), e * (l / 2 - 5.1)))[:1], top, sorted((e * (l / 2 - .9), e * (l / 2 - 5.1)))[1], top + .9)]
    solid = shapely.union_all(solid)
    for x, w, y0, y1, nx in tall:
        head = Polygon([(x - w / 2, y0), (x + w / 2, y0), (x + w / 2, y1 - w * .3), (x + w * .24, y1), (x - w * .24, y1), (x - w / 2, y1 - w * .3)]) if w > 6 else box(x - w / 2, y0, x + w / 2, y1)
        holes.append(head)
        panes(m, F, x - w / 2, x + w / 2, y0, y1, SAUVAGE + (24.0,), nx, -.55, TW_BROWN, .5, TW_BROWN)
        holes.append(box(x - w / 2, 7.0, x + w / 2, 8.4))
        panes(m, F, x - w / 2, x + w / 2, 7.0, 8.4, (), nx, -.4, IRON, mid=False)
        if w > 2 and y1 < 25:
            holes.append(box(x - w / 2 + .2, 25.5, x + w / 2 - .2, 27.2))
            panes(m, F, x - w / 2 + .2, x + w / 2 - .2, 25.5, 27.2, (), nx, -.4, IRON, mid=False)
            q = np.linspace(0, np.pi, 9)                          # its balcony
            B = Level(0, 0, 0)
            for k, (y, r) in enumerate(((23.95, .75), (24.35, 1.0), (24.75, 1.2))):
                P = np.array([F.at([x + np.cos(t) * (w / 2 + .1), 0], np.sin(t) * r)[:2] for t in q])
                m.relief(B, shapely.geometry.polygon.orient(Polygon(P).buffer(0), 1.0), y, y + .42, STONE, back=True)
    n = max(int(round(l / 4.9)), 1)
    for i in range(n):                                            # the shops
        x0, x1 = -l / 2 + (i + .1) * l / n, -l / 2 + (i + .9) * l / n
        holes.append(box(x0, .35, x1, 4.9))
        panes(m, F, x0, x1, .35, 4.9, (), 3, -.4, IRON)
    m.relief(F, solid.difference(shapely.union_all(holes)), -.6, 0, STONE)
    piers = []                                                    # what is left between the tall bays gets three ribs
    edges = sorted([(x - w / 2, x + w / 2) for x, w, *_ in tall])
    for p, q in zip([-l / 2, *[e[1] for e in edges]], [*[e[0] for e in edges], l / 2]):
        if q - p > .5:
            piers.append((p, q))
            k = 3 if q - p < 2.6 else 5
            for j in range(k):
                x = p + (q - p) * (j + .5) / k
                up = 24.6 - 1.1 * abs(j - k // 2)
                m.block(F, x - (q - p) / k * .28, x + (q - p) / k * .28, 8.7, up, 0, .24 - .05 * abs(j - k // 2))
    for y, t, out in ((6.45, .35, .15), (8.5, .3, .28), (24.9, .25, .15), (27.4, .3, .25), (top - .35, .35, .3)):
        m.ledge(F, -l / 2, l / 2, y, t, 0, out)


def enamel(m, a, b, gay=True, raised=None):
    """Jourdain's iron front: wide panes between posts and bands, on the main street of yellow and orange enamel."""
    F, l = between(a, b)
    n = max(int(round(l / 6.7)), 1)
    step, top = l / n, 21.6
    floors = (5.5, 9.5, 13.4, 17.3, 21.1)
    skin, ink = (MIMOSA, CLAY) if gay else (LEAD, IRON)
    m.relief(F, box(-l / 2, -1.5, l / 2, top), -.7, -.62, LEAD, sides=False)
    for i in range(n):
        x0, x1 = -l / 2 + i * step + .42, -l / 2 + (i + 1) * step - .42
        panes(m, F, x0, x1, .3, 4.6, (), 4, -.5, TW_BROWN)
        for y0, y1 in zip(floors[:-1], floors[1:]):
            panes(m, F, x0, x1, y0 + .4, y1 - .4, (), 3, -.45, LEAD)
            for k in (1, 2):
                x = x0 + (x1 - x0) * k / 3
                m.block(F, x - .13, x + .13, y0 + .3, y1 - .3, -.45, -.12, LEAD)
        for y in floors:
            m.block(F, x0 - .1, x1 + .1, y - .42, y + .42, -.6, -.05, LEAD)
            m.relief(F, box(x0, y - .3, x1, y + .3), -.05, .0, skin)
            if gay:                                               # a frieze of flowers
                k = max(int((x1 - x0) / .62), 1)
                for j in range(k):
                    x = x0 + (j + .5) * (x1 - x0) / k
                    FR.flat_quads(m, F, [(x - .11, y - .11, x + .11, y + .11)], .012, CLAY if j % 2 else LEAF)
    for i in range(n + 1):
        x = min(max(-l / 2 + i * step, -l / 2 + .42), l / 2 - .42)
        m.block(F, x - .42, x + .42, -1.5, top + .3, -.65, .12, LEAD)
        m.relief(F, box(x - .3, 5.6, x + .3, top - .2), .12, .16, skin)
        m.relief(F, box(x - .3, .3, x + .3, 4.4), .12, .16, TW_BROWN)
        if gay:
            y = np.arange(6.1, top - .5, .85)
            FR.flat_quads(m, F, [(x - .10, v - .22, x + .10, v + .22) for v in y], .172, CLAY)
            FR.flat_quads(m, F, [(x - .24, v + .3, x + .24, v + .5) for v in y[:-1]], .172, LEAF)
        for y in (5.2, 21.2):                                     # brackets like plants
            m.buds(F.at([[x, y], [x, y + .5]], .3), (.26, .28, .42), LEAD)
    m.ledge(F, -l / 2, l / 2, top - .05, .35, 0, .5, LEAD)
    for i in range(n * 2):
        x = -l / 2 + (i + .5) * step / 2
        if raised is None or not raised[0] - 1 < x < raised[1] + 1:
            FR.dormer(m, F, x, top + .5, 1.6, 2.1, "round", -.5, finish=LEAD)
    if raised:                                                    # the middle stands higher and carries a panel of mosaic
        x0, x1 = raised
        m.relief(F, box(x0, top, x1, 27.0), -4.0, .1, LEAD)
        m.relief(F, box(x0 + .5, top + .5, x1 - .5, top + 2.9), .1, .16, FR.CREAM)
        m.relief(F, box(x0 + .5, top + .5, x1 - .5, top + 2.9).difference(box(x0 + .85, top + .85, x1 - .85, top + 2.55)), .16, .22, MIMOSA)
        k = int((x1 - x0 - 2.4) / .9)
        for j in range(k):
            x = x0 + 1.2 + (j + .5) * (x1 - x0 - 2.4) / k
            m.relief(F, shapely.affinity.rotate(box(x - .22, top + 1.45, x + .22, top + 1.95), 45), .16, .19, CLAY if j % 2 else AZURE)
        k = int((x1 - x0) / 1.5)
        FR.flat_quads(m, F, [(x0 + (j + .16) * (x1 - x0) / k, 24.9, x0 + (j + .84) * (x1 - x0) / k, 26.4) for j in range(k)], .12, GLASS)
        for y, t, out in ((24.4, .3, .5), (26.8, .4, .7)):
            m.ledge(F, x0 - .2, x1 + .2, y, t, .1, out, LEAD)
        slab(m, Polygon(F.at(np.array([[x0, 0], [x1, 0], [x1, 0], [x0, 0]]), np.array([.1, .1, -4.0, -4.0]))[:, :2]).buffer(0), 27.02, LEAD)
        c = [F.at([x, 0], .3)[:2] for x in (x0, x1)]
        FR.crest(m, c[0], c[1], 27.2, 1.1, .8, IRON)


STOREY = dict(pitch=3.5, rows=[dict(y=.3, high=3.9, wide=2.6, fill="shop", sill=False), dict(y=5.6, high=2.9, wide=1.4), dict(y=9.6, high=2.7, wide=1.4, rail=2, out=.5), dict(y=13.5, high=2.6, wide=1.4), dict(y=17.4, high=2.4, wide=1.4, rail=2, out=.5)],
    ledges=[(4.8, .4, .35), (9.0, .4, .4), (16.8, .4, .45), (21.1, .5, .55)], dormers=dict(kind="zinc", y=.7, wide=1.2, high=1.9, z=-.4))


def setback(m, a, b, over, top, pitch=3.2, finish=STONE, storey=3.4):
    """The wall of a storey that stands back: wide panes between short piers with rounded shoulders."""
    if top - over < 2:
        return
    F, l = between(a, b)
    m.relief(F, box(-l / 2, over, l / 2, top), -.3, 0, finish)
    k = max(int(l / pitch), 1)
    for y in np.arange(top, over + 2.4, -storey):
        for i in range(k):
            x0, x1 = -l / 2 + (i + .14) * l / k, -l / 2 + (i + .86) * l / k
            m.relief(F, box(x0, y - 3.0, x1, y - .85), 0, .02, GLASS, sides=False)
            FR.flat_quads(m, F, [(x0, y - 1.65, x1, y - 1.55), ((x0 + x1) / 2 - .05, y - 3, (x0 + x1) / 2 + .05, y - .85)], .04, IRON)
            m.block(F, x0 - .5, x0 - .1, y - 3.2, y + (.25 if y == top else -.5), 0, .3, finish)
        m.ledge(F, -l / 2, l / 2, y - .5, .5, 0, .4, finish)


def samaritaine(m, plans):
    """Sauvage's stepped front of 1928 to the Seine, and Jourdain's enamel of 1907 on Rue de la Monnaie. u points to the river, v to the east."""
    whole = shapely.union_all(list(plans.values())).buffer(.05, join_style="mitre").buffer(-.05, join_style="mitre").simplify(.3)
    new, old = whole.intersection(box(-2.0, -60, 60, 60)), whole.intersection(box(-52.0, -60, -2.0, 60))
    north = whole.intersection(box(-99, -60, -52.0, 60)).difference(box(-68, -18, -52.1, 4))
    def deco(a, b, over, top, n):
        if over is None:
            sauvage(m, a, b, top)
        else:
            setback(m, a, b, over, top)
    def iron(a, b, over, top, n):
        if over is None:
            l = float(np.hypot(*(b - a)))
            if abs(n[1]) > .8 and l > 6:
                enamel(m, a, b, n[1] > 0, (-9.6, 9.6) if n[1] > 0 and l > 40 else None)
            else:
                front(m, a, b, dict(rows=[], ledges=[(21.1, .5, .3)]), top)
    inset = lambda d: shapely.intersection(new.buffer(-d, join_style="mitre"), box(-2.0, -60, 60, 60)).union(new.buffer(-d, join_style="mitre").buffer(d + .1, join_style="mitre").intersection(box(-2.0, -60, -1.9 + d, 60)).intersection(new.buffer(-d, join_style="mitre").envelope))
    one, two = inset(3.6).simplify(.3), inset(7.4).simplify(.3)
    shell(m, [(new, 28.3, FLAT, deco), (one, 32.2, FLAT, deco), (two, 35.6, FLAT, deco), (box(-1.5, -22, 16, 2), 38.2, FLAT, deco),
        (old, 21.6, [(.5, 21.9), (2.0, 26.4), (5.5, 27.6), (9, 28.0)], iron), (north, 21.6, [(.6, 21.9), (2.4, 26.6), (6.5, 27.8)], walls(m, lambda p, n, l: STOREY if l > 3 else dict(rows=[], ledges=STOREY["ledges"])))])
    slab(m, box(-68, -18, -52, 4), 9.4, PANE)
    FR.steep(m, box(-30, -28, -7, 6), 27.2, 32.4, 9.5, crown=0, finish=SMOKE, over=.1)          # the great glass roof
    out = lambda d: whole.buffer(d, join_style="mitre", mitre_limit=2).difference(whole.buffer(.05, join_style="mitre"))
    canopy(m, out(4.4).intersection(box(-1.2, -60, 60, 60)), 5.75)
    canopy(m, out(2.6).intersection(box(-51, 8, -2.4, 60)), 4.75, .3)
    for v in (-24, 0):
        m.lathe((20, v, 35.6), [(.09, 0), (.05, 9.5), (.02, 9.6)], 5, PAINT)
    # The letters of 1985: on the roof towards the Seine, before the second floor, and on blue boards along the canopies.
    F, l = between((28.9, -34.1), (31.8, 5.6))
    LT.stand(m, F.moved(z=-7.9), "archivo", "SAMARITAINE", 0, 35.7, 2.1, finish=PAINT, foot=.9, wide=1.05, gap=.12)
    m.block(F, -4.6, 10.6, 11.0, 11.2, .1, .9, IRON)
    LT.word(m, F, "archivo", "SAMARITAINE", 3.0, 11.2, 1.2, .7, .14, PAINT, wide=1.05, gap=.1, back=True)
    for d, part, y0, y1, high in ((4.4, box(-1.2, -60, 60, 60), 4.62, 6.15, .78), (2.6, box(-51, 8, -2.4, 60), 4.15, 5.1, .5)):
        c = np.array(shapely.geometry.polygon.orient(whole.buffer(d, join_style="mitre", mitre_limit=2).simplify(.1), 1.0).exterior.coords)
        for a, b in zip(c[:-1], c[1:]):
            cut = LineString([a, b]).intersection(part)
            if cut.length < 1.5:
                continue
            q = np.array(cut.coords)
            F, l = between(*(q if (q[-1] - q[0]) @ (b - a) > 0 else q[::-1]))
            m.relief(F, box(-l / 2, y0, l / 2, y1), -.08, .04, BLUE, back=True)
            n = int(l / (high * 11))
            for i in range(n):
                x = -l / 2 + (i + .5) * l / n
                if i % 2 == 0:
                    LT.word(m, F, "pacifico", "Samaritaine", x, y0 + (y1 - y0) * .3, high * .85, .04, .03, MIMOSA, sides=False)
                else:
                    LT.word(m, F, "archivo", "MAGASIN 2", x, y0 + (y1 - y0) * .32, high * .5, .04, .03, CREAM, gap=.08, sides=False)
    return whole


def bazaar(m, a, b, top, pitch=6.4, tall=(8.7, 18.4), attic=True):
    """The iron front of a store of 1882 to 1910: stone pillars, and between them a wall of dark glass through three floors."""
    F, l = between(a, b)
    n = max(int(round(l / pitch)), 1)
    step = l / n
    m.relief(F, box(-l / 2, -1.5, l / 2, top), -.9, -.8, STONE, sides=False)
    for i in range(n):
        x0, x1 = -l / 2 + i * step + .55, -l / 2 + (i + 1) * step - .55
        panes(m, F, x0, x1, .35, 4.7, (), 3, -.55, TW_BROWN)
        panes(m, F, x0, x1, 5.6, 7.3, (), 5, -.4, IRON, mid=False)
        m.block(F, x0, x1, 4.7, 5.6, -.8, -.1, STONE)
        m.block(F, x0, x1, 7.3, 8.7, -.8, 0, STONE)
        panes(m, F, x0, x1, *tall, (tall[0] + 3.3, tall[0] + 6.5), 4, -.55, LV.BRONZE, .7, LEAD)
        for k in (1, 2, 3):
            x = x0 + (x1 - x0) * k / 4
            m.block(F, x - .1, x + .1, *tall, -.55, -.25, LEAD)
        m.buds(F.at([[x0 + (x1 - x0) * k / 8, tall[0] + dy] for dy in (3.3, 6.5) for k in range(1, 8)], -.36), (.1, .08, .1), GOLD)
        m.block(F, x0, x1, tall[1], 19.6, -.8, 0, STONE)
        if attic:
            for k in range(3):
                x = x0 + (x1 - x0) * (k + .5) / 3
                FR.flat_quads(m, F, [(x - .62, 19.75, x + .62, 21.3)], -.35, GLASS)
        m.block(F, x0, x1, 21.4, top, -.8, 0, STONE)
    for i in range(n + 1):
        x = min(max(-l / 2 + i * step, -l / 2 + .55), l / 2 - .55)
        m.relief(F, box(x - .55, -1.5, x + .55, top), -.8, 0, STONE)
        m.block(F, x - .36, x + .36, 8.8, 18.3, 0, .3)
        m.buds(F.at([[x, 18.0], [x, 8.0], [x, 20.4]], .3), (.42, .25, .4), STONE)
        for k in range(1, 4):
            x_ = x - .55 + k * 1.1 / 4
            m.block(F, x_ - .06, x_ + .06, 19.7, 21.3, 0, .12)
    for y, t_, out in ((5.0, .3, .25), (7.5, .45, .55), (18.4, .3, .3), (19.0, .4, .7), (21.6, .35, .5), (top - .3, .45, .9)):
        m.ledge(F, -l / 2, l / 2, y, t_, 0, out)
    LV.balustrade(m, F, -l / 2, l / 2, top + .15, .9, -.1, step)


def rotunda(m, u, v, r, loggia, look=0.0):
    """The round corner of the Printemps: a drum with a band of mosaic and a slate dome in gilded ribs. loggia: with a storey of arches below the dome. look: where its name faces (degrees)."""
    ring = lambda n, r_, phase=.5: [(Frame((u + np.cos(q) * r_, v + np.sin(q) * r_, 0), (np.cos(q), np.sin(q), 0)), q) for q in (np.arange(n) + phase) * 2 * math.pi / n]
    n = 12
    e = r * math.cos(math.pi / n)                                 # the middle of a flat side
    m.lathe((u, v, 0), [(r + .25, -1.5), (r + .25, .8), (r, .95), (r, 7.0), (r + .4, 7.1), (r + .5, 7.5), (r, 7.7), (r, 17.1), (r + .3, 17.2), (r + .35, 17.6), (r, 17.8), (r, 20.3), (r + .5, 20.5), (r + .85, 20.9), (r + .85, 21.2), (r * .9, 21.3)], n, STONE)
    half = r * math.sin(math.pi / n)
    name = "AU PRINTEMPS"
    room = np.radians(12) + LT.length("jost", name, .95, gap=.12) / 2 / r
    LT.bent(m, LT.around((u, v), r, look, n), "jost", name, 18.6, .95, .06, .04, PAINT, gap=.12)
    for F, q in ring(n, e):
        FR.flat_quads(m, F, [(-half * .62, .9, half * .62, 4.2)], .03, GLASS)
        FR.flat_quads(m, F, [(-half * .62, .9, half * .62, 1.2), (-.04, .9, .04, 4.2)], .05, IRON)
        m.relief(F, disc(0, 5.6, .52, 4).difference(disc(0, 5.6, .36, 4)), 0, .12, GOLD)
        m.relief(F, disc(0, 5.6, .36, 4), .02, .04, LV.BRONZE, sides=False)
        for y in (8.4, 12.9):
            FR.flat_quads(m, F, [(-half * .6, y, half * .6, y + 3.7)], .03, GLASS)
            FR.flat_quads(m, F, [(-half * .6, y + 2.4, half * .6, y + 2.5), (-.05, y, .05, y + 3.7)], .05, LV.BRONZE)
        m.relief(F, box(-half * .97, 18.15, half * .97, 20.0), .02, .05, AZURE)
        m.relief(F, box(-half, 18.0, half, 20.15).difference(box(-half, 18.2, half, 19.95)), .02, .1, GOLD)
        if abs((q - np.radians(look) + np.pi) % (2 * np.pi) - np.pi) > room:
            FR.flat_quads(m, F, [(x - .1, y - .1, x + .1, y + .1) for x in np.arange(-half + .25, half, .42) for y in (18.55, 19.05, 19.55)], .06, MIMOSA)
    for F, _ in ring(n, r - .06, 0):
        m.block(F, -.24, .24, 7.8, 17.0, 0, .28)
    y0, d = 21.3, r * .9
    if loggia:
        d = r * .8
        m.lathe((u, v, 0), [(d, 21.2), (d, 26.4), (d + .5, 26.7), (d + .55, 27.1), (d, 27.3)], n, STONE)
        w = d * math.sin(math.pi / n)
        for F, _ in ring(n, d * math.cos(math.pi / n)):
            m.relief(F, round_top(w * 1.35, 3.9, 0, 21.7, 5), .01, .03, GLASS, sides=False)
            m.relief(F, round_top(w * 1.7, 4.2, 0, 21.7, 5).difference(round_top(w * 1.35, 3.9, 0, 21.7, 5)), .01, .16, STONE)
        for F, _ in ring(n, d, 0):
            m.lathe(F.at([0, 21.3], .25), [(.24, 0), (.19, .3), (.16, 4.3), (.27, 4.7)], 6, STONE)
        for F, _ in ring(n, r + .55):
            LV.balustrade(m, F, -half * 1.08, half * 1.08, 21.2, .95, .0, 3)
        y0 = 27.3
    else:
        m.lathe((u, v, 0), [(d, 21.2), (d, 22.9), (d + .4, 23.1), (d + .35, 23.4), (d, 23.5)], n, STONE)
        for F, _ in ring(n, d * math.cos(math.pi / n)):
            FR.flat_quads(m, F, [(-.45, 21.6, .45, 22.8)], .02, GLASS)
        y0 = 23.4
    high = d * .98
    bell = [(1.0, 0), (.985, .18), (.93, .42), (.82, .64), (.66, .82), (.47, .94), (.30, 1.02)]
    m.lathe((u, v, y0), [(d * p, high * q) for p, q in bell], n, SLATE)
    for k in range(n):                                            # gilded ribs, and round windows between them
        q = k * 2 * math.pi / n
        P = np.array([[u + np.cos(q) * (d * p + .04), v + np.sin(q) * (d * p + .04), y0 + high * z] for p, z in bell])
        bars(m, P[:-1], P[1:], .11, GOLD)
    for F, _ in ring(6, d * .9, .25):
        m.relief(F, disc(0, y0 + high * .45, .75, 4), -.9, .14, LEAD)
        m.relief(F, disc(0, y0 + high * .45, .5, 4), .14, .16, GLASS, sides=False)
        m.relief(F, disc(0, y0 + high * .45, .78, 4).difference(disc(0, y0 + high * .45, .58, 4)), .14, .22, GOLD)
    y1, k = y0 + high, d / 4.0
    m.lathe((u, v, y1), [(1.25 * k, -.1), (1.45 * k, .2), (1.45 * k, .5), (.9 * k, .6)], n, GOLD)
    for F, _ in ring(6, .8 * k):
        m.lathe(F.at([0, y1 + .5], 0), [(.12 * k, 0), (.09 * k, 1.9 * k)], 5, STONE)
    m.lathe((u, v, y1 + .5 + 1.9 * k), [(1.05 * k, 0), (1.1 * k, .25), (.95 * k, .35), (.8 * k, .8 * k), (.4 * k, 1.2 * k), (.22 * k, 1.5 * k), (.3 * k, 1.7 * k), (.08, 2.1 * k), (.05, 4.2 * k), (.01, 4.3 * k)], 8, GOLD)


def printemps(m, plans, corners, loggia, inner):
    whole = shapely.union_all(list(plans.values())).buffer(.05, join_style="mitre").buffer(-.05, join_style="mitre").simplify(.25)
    rounds = shapely.union_all([Point(q[:2]).buffer(q[2]) for q in corners])
    core = whole.difference(rounds.buffer(.15))
    core = max(shapely.get_parts(core), key=lambda g: g.area)
    near = lambda p: any(np.hypot(p[0] - u, p[1] - v) < r + .8 for u, v, r in corners)
    def store(a, b, over, top, n):
        if over is None:
            if near((a + b) / 2):
                return
            bazaar(m, a, b, top)
        else:
            setback(m, a, b, over, top, finish=PAINT)
    ring = lambda d: core.buffer(-d, join_style="mitre").simplify(.8)
    shell(m, [(core, 22.3, None, store)])
    inner(ring)
    mid = whole.envelope.centroid
    for q in corners:
        rotunda(m, *q, loggia, np.degrees(np.arctan2(np.sign(q[1] - mid.y), np.sign(q[0] - mid.x))))
    street = whole.convex_hull.buffer(3.0, join_style="mitre", mitre_limit=2).difference(whole.convex_hull.buffer(.3)).difference(rounds.buffer(2.5))
    canopy(m, street.intersection(box(-200, -80, 200, -5)), 5.0, .3, VERDIGRIS, PANE)
    return whole


def printemps_west(m, plans):
    """The store of 1882 with round corners, white terraces above it. u points to the east, v to Rue de Provence."""
    def inner(ring):
        LV.flat(m, ring(0), 22.35)
        draw = lambda a, b, over, top, n: setback(m, a, b, 22.3 if over is None else over, top, finish=PAINT)
        shell(m, [(ring(2.6), 27.9, FLAT, draw), (ring(6.2), 31.4, FLAT, draw), (ring(9.6), 34.9, FLAT, draw), (ring(12).intersection(box(-60, -40, 0, 40)), 38.4, FLAT, draw)])
    return printemps(m, plans, [(-89.2, 12.0, 4.0), (-81.8, -8.7, 3.9), (-14.6, -22.9, 3.9), (-12.6, 13.4, 3.9)], False, inner)


def printemps_east(m, plans):
    """The store of 1910: four rotundas with loggias, two glass domes."""
    def inner(ring):
        LV.roof(m, ring(0), [(.4, 22.5), (2.2, 27.4), (6, 28.3), (14, 31.5)], 22.3)
        for u, v, r, top in ((23.5, -8.5, 15.5, 45.2), (67.0, -9.5, 15.0, 41.4)):
            q = [(r, 30.6), (r * .97, 32.6), (r * .8, top - 7.6), (r * .52, top - 3.6), (r * .2, top - 1.6), (r * .2, top - .2), (0, top + .6)]
            m.lathe((u, v, 0), q, 8, SMOKE)
            for k in range(24):
                a = k * math.pi / 12 + (math.pi / 8 if False else 0)
                c = math.cos(math.pi / 8) / math.cos((a + math.pi / 8) % (math.pi / 4) - math.pi / 8)
                P = np.array([[u + math.cos(a) * p * c, v + math.sin(a) * p * c, z + .06] for p, z in q[:5]])
                bars(m, P[:-1], P[1:], .16 if k % 3 else .3, LEAD)
        draw = lambda a, b, over, top, n: setback(m, a, b, 28.0, top, finish=PAINT)
        shell(m, [(box(36, -22, 53, 8), 37.6, FLAT, draw)])
    return printemps(m, plans, [(6.0, 12.2, 6.3), (4.6, -24.0, 6.5), (80.5, -38.9, 6.2), (84.2, 12.8, 6.6)], True, inner)


LAFAYETTE = dict(pitch=4.35, rows=[dict(y=.2, high=4.6, wide=3.4, fill="shop", sill=False, frame=0), dict(y=8.2, high=1.6, wide=1.9, frame=.12), dict(y=11.0, high=2.8, wide=1.5, crown="flat"), dict(y=14.9, high=2.5, wide=1.5, rail=2, out=.6), dict(y=18.6, high=2.2, wide=1.5, rail=1)],
    ledges=[(6.0, .5, .4), (10.2, .4, .4), (14.3, .45, .65), (17.9, .3, .3), (21.3, .6, .75)], order=[(10.7, 17.8, .5, .1, "strip")],
    dormers=[dict(kind="zinc", y=.8, wide=2.5, high=2.3, z=-.5), dict(kind="zinc", y=4.0, wide=1.8, high=1.4, z=-1.6)])


def lafayette(m, plans, site):
    """Stone fronts of 1912 to 1932 around the great dome, a canopy in silver steps with red awnings under it, and white storeys on top. u points to the east, v to Rue de Provence."""
    whole = HM.whole_of(plans, .5)
    def kind(p, n, l):
        if n[0] > .8 and p[1] > -34 and l > 15:                    # Rue de la Chaussée d'Antin: iron, then a wall of ribs
            return None
        return LAFAYETTE if l > 3 else dict(rows=[], ledges=LAFAYETTE["ledges"])
    HM.block(m, whole, site, kind, 22.0, [(.5, 22.3), (2.9, 28.4), (5.0, 28.6)])
    c = np.array(shapely.geometry.polygon.orient(whole, 1.0).exterior.coords)
    for a, b in zip(c[:-1], c[1:]):
        F, l = between(a, b)
        if F.n[0] > .8 and (a + b)[1] / 2 > -34 and l > 15:
            d = (b - a) / l
            cut = a + d * min(24.0, l) if a[1] < -10 else a
            if a[1] < -10:
                bazaar(m, a, cut, 22.0, 5.8)
            G, w = between(cut, b)
            if w > 3:
                m.relief(G, box(-w / 2, -1.5, w / 2, 22.0), -.5, 0, STONE)
                for x in np.arange(-w / 2 + 1.0, w / 2 - .5, 2.0):
                    m.block(G, x - .38, x + .38, 7.6, 21.3, 0, .45, PAINT)
                    FR.flat_quads(m, G, [(x + .55, 8.2, x + 1.45, 20.8)], .02, SMOKE)
                m.ledge(G, -w / 2, w / 2, 21.3, .6, 0, .7)
                m.ledge(G, -w / 2, w / 2, 6.6, .6, 0, .5)
    draw = lambda a, b, over, top, n: setback(m, a, b, 28.2 if over is None else over, top, 3.0, PAINT)
    free = whole.intersection(Polygon([(-9, -60), (140, -60), (140, 40), (96, 56), (30, 56), (24, 46), (-9, 46)]))
    one, two = free.buffer(-5.2, join_style="mitre").simplify(.8), free.buffer(-9.0, join_style="mitre").simplify(.8)
    shell(m, [(one, 32.2, FLAT, draw), (two, 35.6, FLAT, draw), (box(10, 26, 92, 50).intersection(two.buffer(-2)), 40.4, FLAT, draw)])
    q = [(16.5, 35.4), (16.2, 36.2), (13.6, 38.4), (9.4, 40.2), (4.6, 41.2), (2.2, 41.4), (2.0, 42.6), (0, 43.2)]
    m.lathe((52, 10, 0), q, 20, SMOKE)
    for k in range(20):
        a = k * math.pi / 10
        P = np.array([[52 + math.cos(a) * p, 10 + math.sin(a) * p, z + .06] for p, z in q[:6]])
        bars(m, P[:-1], P[1:], .16, LEAD)
    south = Polygon([(-20, -60), (150, -60), (150, -2), (108, 6), (-20, 10)])
    for y, out in ((6.35, 5.6), (6.75, 4.2), (7.15, 2.8), (7.55, 1.4)):
        canopy(m, whole.buffer(out, join_style="mitre", mitre_limit=2).difference(whole.buffer(.02)).intersection(south), y, .3, ALUMINIUM, PANE)
    red = shapely.geometry.polygon.orient(max(shapely.get_parts(whole.buffer(2.9, join_style="mitre", mitre_limit=2).intersection(south)), key=lambda g: g.area), 1.0)
    c = np.array(red.exterior.coords)
    for a, b in zip(c[:-1], c[1:]):
        F, l = between(a, b)
        if l < 4 or whole.contains(Point((a + b) / 2 - F.n[:2] * 3.4)) is False:
            continue
        k = max(int(l / 8.7), 1)
        for i in range(k):
            m.relief(F, box(-l / 2 + (i + .04) * l / k, 4.7, -l / 2 + (i + .96) * l / k, 6.3), -.05, 0, MO.SCARLET, back=True)
            LT.word(m, F, "besley", "GALERIES LAFAYETTE", -l / 2 + (i + .5) * l / k, 5.2, .56, 0, .015, PAINT, gap=.06, sides=False, fit=l / k * .8)
    F, l = between((115.3, -42.2), (125.4, -31.0))                                       # two lines before the roof at the corner of Rue de la Chaussée d'Antin
    LT.stand(m, F.moved(z=-.45), "besley", "LAFAYETTE", 0, 22.4, 1.75, finish=PAINT, foot=.9, wide=1.0, gap=.1)
    LT.stand(m, F.moved(z=-1.5), "besley", "GALERIES", 0, 25.2, 1.75, finish=PAINT, foot=.9, wide=1.15, gap=.1)
    return whole


# --- The windmill of the Moulin de la Galette ------------------------------------------------------------------------------------------------------------

def blutefin(m, plans):
    """The Blute-fin of 1622: a post mill of dark boards on the round pavilion with its green terrace. u points where its sails look, down Rue Tholozé."""
    deck = 8.0                                                                             # of the terrace, above the lowest ground beside it
    dark, green = WOOD, 25
    r = 4.75
    m.lathe((0, 0, 0), [(r + .2, -4.0), (r + .2, 4.35), (r, 4.4)], 32, STONE)               # a round wall, with the glazed room of the dance hall above
    m.lathe((0, 0, 0), [(r - .25, 4.4), (r - .25, 7.0)], 32, SMOKE)
    for k in range(16):
        d = np.array([math.cos(k * np.pi / 8), math.sin(k * np.pi / 8), 0])
        m.lathe(d * r, [(.17, 4.4), (.15, 6.9), (.24, 7.0)], 6, LV.PAINT)
    m.lathe((0, 0, 0), [(r - .3, 6.95), (r + .55, 7.0), (r + .62, 7.45), (r + .5, 7.5)], 32, LV.PAINT)
    m.lathe((0, 0, 0), [(r + .6, 7.45), (r + .1, deck), (0, deck + .05)], 32, green)
    ring = np.array([(math.cos(a) * (r - .1), math.sin(a) * (r - .1)) for a in np.linspace(0, 2 * np.pi, 41)])
    for z, half in ((deck + 1.0, .03), (deck + .55, .015)):
        bars(m, np.column_stack([ring[:-1], np.full(40, z)]), np.column_stack([ring[1:], np.full(40, z)]), half, IRON)
    bars(m, np.column_stack([ring[:-1], np.full(40, deck)]), np.column_stack([ring[:-1], np.full(40, deck + 1.0)]), .02, IRON)
    # The body: a little wider at the top, boards one above the other.
    w, u0, u1, foot, eave = 1.95, -2.6, 2.35, deck + .15, 16.2
    for (a, b) in (((u1, -w), (u1, w)), ((u1, w), (u0, w)), ((u0, w), (u0, -w)), ((u0, -w), (u1, -w))):
        F, l = between(a, b)
        h = l / 2
        y = np.arange(foot, eave - .05, .24)
        q = np.array([[(-h, y_), (h, y_), (h, min(y_ + .25, eave)), (-h, min(y_ + .25, eave))] for y_ in y])
        z = np.tile([.05, .05, 0, 0], (len(y), 1))
        m.quads(F.at(q, z), np.tile(F.n * .97 - UP * .2, (len(y), 1)), dark)
        m.quads(F.at(q[:, [0, 1, 1, 0]], np.tile([-.02, -.02, .05, .05], (len(y), 1))), np.tile(-UP, (len(y), 1)), DARK)
        for e in (-1, 1):
            m.block(F, min(e * h, e * (h - .16)), max(e * h, e * (h - .16)), foot, eave, 0, .08, dark)
        if a[0] == u0 == b[0]:                                                              # the door at the back, on its landing with the steep stairs
            m.relief(F, box(-.5, deck + 2.2, .5, deck + 4.1), .05, .08, DARK, sides=False)
            m.block(F, -1.3, 1.3, deck + 2.0, deck + 2.15, 0, 1.4, dark)
            for t in range(9):
                m.block(F, -.5, .5, deck + 1.75 - t * .22, deck + 1.82 - t * .22, 1.4 + t * .2, 1.66 + t * .2, dark)
            for s in (-1, 1):
                m.block(F, s * 1.24 - .05, s * 1.24 + .05, deck, deck + 3.0, 1.25, 1.35, dark)
                bars(m, [F.at([s * .55, deck + 3.0], 1.4), F.at([s * 1.24, deck + 3.0], 0)], [F.at([s * .55, deck + 1.05], 3.2), F.at([s * 1.24, deck + 3.0], 1.35)], .035, dark)
        else:
            m.relief(F, box(-.35, 13.2, .35, 14.0), .05, .08, DARK, sides=False)
    # Its cap of shingles, bent like a bell.
    prof = [(w + .22, eave - .15), (w - .05, eave + .8), (w - .55, eave + 1.75), (w - 1.25, eave + 2.35), (.0, eave + 2.6)]
    for s in (-1, 1):
        for (a, z0), (b, z1) in zip(prof[:-1], prof[1:]):
            plane(m, [(u0 - .25, s * a, z0), (u1 + .25, s * a, z0), (u1 + .25, s * b, z1), (u0 - .25, s * b, z1)], 1 if z1 > eave + 2 else dark)
    for u, s in ((u0 - .1, -1), (u1 + .1, 1)):
        F = Frame((u, 0, 0), (s, 0, 0))
        m.relief(F, Polygon([(v, z) for v, z in prof] + [(-v, z) for v, z in prof[::-1]]), -.1, 0, dark)
    m.lathe((u0 + .3, 0, eave + 2.55), [(.04, 0), (.02, 1.6)], 4, IRON)
    # Shaft and sails: a cloth frame of thin laths on one side of each arm.
    F = Frame((u1 + .95, 0, eave + .35), (math.cos(.16), 0, math.sin(.16)))
    F.r = np.array([0, 1.0, 0])
    up = np.cross(F.n, F.r)
    at = lambda x, y, z=0.0: F.o + F.r * x + up * y * np.sign(up[2]) + F.n * z
    bars(m, [at(0, 0, -2.2)], [at(0, 0, .35)], .24, dark)
    for k in range(4):
        a = math.radians(43 + 90 * k)
        e, s = np.array([math.cos(a), math.sin(a)]), np.array([math.sin(a), -math.cos(a)])
        P = lambda l, t: at(*(e * l + s * t))
        long_ = 8.6
        bars(m, [P(0, 0)], [P(long_, 0)], .10, dark)
        bars(m, [P(1.5, t) for t in (.62, 1.25)], [P(long_ - .1, t) for t in (.62, 1.25)], .035, dark)
        l = np.arange(1.5, long_, .42)
        bars(m, [P(q, -.12) for q in l], [P(q, 1.3) for q in l], .028, dark)
    return Point(0, 0).buffer(r + .3, quad_segs=6)


OPERA = (651070.0, 6863590.0, 0.0, 35.1)                                                      # the square's own origin for its six blocks

#       place, direction of u, height of its ground, ids of the houses it replaces
PLACES = {
    "temple": (653241.1, 6862901.8, -38.2, 35.3, ("0000000331450551",)),
    "saint_quentin": (652693.0, 6864289.0, 0.0, 46.2, ("0000000245195543",)),
    "grand_hotel": (*OPERA, ("0000000000158540",)),
    "opera_north_east": (*OPERA, ("0000000245183205", "0000000245183207", "0000000245183220")),
    "opera_east": (*OPERA, ("0000000245183201", "0000000245183198")),
    "opera_south_east": (*OPERA, ("0000000245183208",)),
    "opera_south": (*OPERA, ("0000000245183200", "0000000245183214")),
    "opera_south_west": (*OPERA, ("0000000245183215",)),
    "samaritaine": (651752.0, 6862308.0, -106.5, 35.3, ("0000000245185614", "0000000253248234")),
    "printemps_west": (650742.0, 6863984.0, 0.0, 32.3, ("0000000245199990",)),
    "printemps_east": (650742.0, 6863984.0, 0.0, 32.3, ("0000000253247705",)),
    "lafayette": (650957.0, 6863926.0, 0.0, 33.2, ("0000000245184053", "0000000245184051")),
    "blutefin": (651332.0, 6865499.0, -100.0, 109.6, ("0000000245180393",))}


def build(name, homes, survey, part=None):
    make = globals()[name]
    return HM.sited(PLACES[name], make, homes, survey, part) if name == "lafayette" else PA.placed(PLACES[name], make, homes, survey, part)
