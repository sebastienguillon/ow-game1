"""The monuments of the west for bake.py: the Palais de Chaillot, the Grand and the Petit Palais, the Gare d'Orsay, the École militaire, the
Maison de la Radio, the Palais des Congrès with its hotel, the church of Auteuil and the Statue of Liberty on its island in the Seine.

As in 1984: the Palais des Congrès has the front of 1974, before the slanted one of 1999, and the Gare d'Orsay is a building site inside,
two years before it opened as a museum. The words on the Palais de Chaillot are made up.
Places, directions and ground plans are those of the survey and the laser scan.
Local coordinates (m): u and v as said for each building, z up from the ground.
"""
import math

import numpy as np
import shapely
import shapely.affinity
from shapely.geometry import Point, Polygon, box
from shapely.geometry.polygon import orient

import figures
import lettering as LT
import louvre as LV
import monuments as MO
import palaces as PA
import towers as TW
from churches import GOLD, SLATE, between, column, pediment, plane, round_top, tent
from churches_west import TRAVERTINE, order
from fronts import GLOW
from louvre import BRONZE
from monuments import lettering, limb
from monuments_south import CONCRETE, bars
from notre_dame import DARK, GLASS, IRON, LEAD, STONE, UP, WOOD, Frame, Model, disc, wall
from palaces import FLAT, VERDIGRIS
from towers import ALUMINIUM, SMOKE

PANE, RESEDA = 24, 25                       # glass roofs seen from outside in daylight; the pale green paint of their iron

LV.STYLES.update({
    # The Grand Palais, 1900: a rough ground floor, and above it one order as high as the building.
    "grand": dict(pitch=6.3, floors=[(1.3, 2.9, "arch", None, 1, 1.9), (6.4, 6.6, "arch", "", 1, 2.7), (14.4, 1.7, "flat", None, 1, 2.0)],
        order=[(5.4, 16.6, 1.05, .5, 0)], ledges=[(.0, .6, .25), (4.7, .7, .45), (16.8, .7, .35), (18.0, 1.6, 1.0)], rail=19.6),
    "grand_back": dict(pitch=6.3, floors=[(1.3, 2.9, "arch", None, 1, 1.9), (6.6, 6.2, "arch", "", 1, 2.5)],
        order=[(5.4, 14.8, .9, .3, 0)], ledges=[(.0, .6, .25), (4.7, .7, .45), (15.0, 1.6, .9)], rail=None),
    "petit": dict(pitch=4.7, floors=[(1.2, 2.2, "flat", "", 1, 1.7), (6.0, 7.2, "arch", "", 1, 2.3)],
        order=[(5.0, 15.4, .85, .4, 0)], ledges=[(.0, .5, .2), (4.3, .7, .45), (15.5, .6, .3), (16.6, 1.6, .9)], rail=18.2),
    "petit_court": dict(pitch=4.7, floors=[(6.2, 6.4, "arch", "", 1, 2.1)], order=[(5.2, 14.2, .7, .3, 0)], ledges=[(4.6, .6, .3), (14.2, .8, .6)], rail=None),
    # Gabriel's academy for officers, 1773: tall windows, few ornaments.
    "gabriel": dict(pitch=4.5, floors=[(.7, 4.0, "arch", None, 1, 1.7), (6.9, 4.2, "flat", "flat", 1, 1.6), (12.9, 2.1, "flat", "", 1, 1.4)],
        order=[], ledges=[(.0, .5, .2), (5.7, .5, .3), (12.0, .35, .2), (15.8, 1.5, .85)], rail=None, dormers=1),
    "gabriel_low": dict(pitch=4.2, floors=[(.7, 3.3, "arch", None, 1, 1.5), (5.3, 2.7, "flat", "", 1, 1.3)], order=[], ledges=[(.0, .4, .2), (4.5, .35, .2), (8.9, .9, .5)], rail=None, dormers=1),
    "gabriel_plain": dict(pitch=4.2, floors=[(.7, 2.6, "flat", "", 1, 1.4), (4.4, 2.2, "flat", "", 1, 1.3), (7.7, 1.7, "flat", "", 1, 1.3)], order=[], ledges=[(3.7, .3, .15)], rail=None),
    # Laloux's station: the hotel on the Rue de Lille and the western front.
    "orsay": dict(pitch=5.2, floors=[(.6, 5.2, "arch", None, 1, 2.6), (8.2, 3.3, "flat", "both", 1, 1.7), (13.4, 2.7, "flat", "flat", 1, 1.6), (18.4, 2.3, "arch", "", 1, 1.5)],
        order=[(7.6, 17.2, .8, .3, 0)], ledges=[(.0, .5, .2), (6.7, .7, .5), (17.4, .6, .5), (22.6, 1.6, .95)], rail=24.2, dormers=1),
    "auteuil": dict(pitch=5.0, floors=[(3.4, 6.4, "arch", None, 1, 1.5), (12.4, 2.2, "arch", None, 1, 1.0)], order=[(-1.5, 14.6, .9, .45, 0)], ledges=[(.0, .5, .25), (11.2, .4, .25), (15.4, 1.0, .5)], rail=None),
    "auteuil_high": dict(pitch=5.0, floors=[(17.6, 2.2, "arch", None, 1, 1.3)], order=[], ledges=[(20.0, .8, .45)], rail=None),
    "orsay_low": dict(pitch=6.0, floors=[(.6, 5.0, "arch", None, 1, 3.4)], order=[], ledges=[(.0, .5, .2), (7.2, 1.0, .6)], rail=None)})


# --- What they share -----------------------------------------------------------------------------------------------------------

def shell(m, parts, exact=.25):
    """A building made of parts, each: ground plan, height of its walls, roof (steps of louvre.roof, FLAT or None), and draw(a, b, low, top, n), called for
    every piece of outer wall from a to b with n pointing away from it. low: the roof of a lower part beside it, or None on the ground."""
    parts = [(shapely.union_all([q for q in shapely.get_parts(g) if q.geom_type == "Polygon" and q.area > 6]), *rest) for g, *rest in parts]
    ground = [shapely.prepared.prep(g.buffer(.08)) for g, *_ in parts]
    beside = lambda q, i: next((j for j, g in enumerate(ground) if j != i and g.contains(Point(q))), -1)
    for i, (shape, top, steps, draw) in enumerate(parts):
        for g in shapely.get_parts(shape):
            g = orient(g.simplify(exact), 1.0)
            for line in (g.exterior, *g.interiors):
                c = np.array(line.coords)
                for a, b in zip(c[:-1], c[1:]):
                    l = np.hypot(*(b - a))
                    if l < .25:
                        continue
                    d = (b - a) / l
                    n = np.array([d[1], -d[0]])
                    t = np.linspace(0, l, max(int(l), 1) * 2 + 1)
                    near = [beside(a + d * (q0 + q1) / 2 + n * .5, i) for q0, q1 in zip(t[:-1], t[1:])]
                    start = 0
                    for k in range(1, len(near) + 1):
                        if k < len(near) and (near[k] == near[start] or t[k] - t[start] < 1.2 or l - t[k] < 1.2):
                            continue
                        p, q, j = a + d * t[start], a + d * t[k], near[start]
                        start = k
                        if j < 0:
                            draw(p, q, None, top, n)
                        elif parts[j][1] < top - .4:
                            draw(p, q, parts[j][1] - .5, top, n)
        if steps:
            LV.roof(m, shape, steps, top)
        elif steps is not None:
            LV.flat(m, shape, top)


def dressed(m, choose, low=-1.5, bare=6.0):
    """Walls in the styles of louvre.py. choose(middle, direction): the kind, or None for no wall. Over a lower part, less than bare metres show only stone."""
    def draw(a, b, over, top, n):
        kind = choose((a + b) / 2, n)
        if kind and (over is None or top - over > bare):
            LV.front(m, a, b, kind, top, low=low if over is None else over, luck=len(m.p))
        elif kind:
            blank(m, a, b, over, top)
    return draw


def blank(m, a, b, low, top, finish=STONE, ledge=.8):
    F, l = between(a, b)
    wall(m, F, 0, box(-l / 2, low, l / 2, top), [], .3, finish)
    if ledge:
        m.ledge(F, -l / 2, l / 2, top - ledge, ledge, 0, ledge * .5, finish)


def slots(m, a, b, low, top, foot, head, pitch, wide, deep=.9, storey=4.4, finish=STONE, cap=.6, cellar=None, between_=IRON):
    """The walls of the thirties: tall windows between flat piers, over several storeys. cellar: (sill, height) of small windows below."""
    F, l = between(a, b)
    n = int(round(l / pitch))
    if n == 0 and l > wide + 1.0:
        n = 1
    holes = []
    for i in range(n):
        x, w = -l / 2 + (i + .5) * l / n, min(wide, l / n - .7)
        q = box(x - w / 2, foot, x + w / 2, head)
        holes.append(q)
        m.relief(F, q, -deep, -deep + .03, GLASS, sides=False)
        for y in np.arange(foot + storey, head - 1.5, storey):
            m.block(F, x - w / 2, x + w / 2, y - .5, y + .5, -deep, -deep + .22, between_)
        for k in (-1, 1):
            m.block(F, x + k * w / 6 - .04, x + k * w / 6 + .04, foot, head, -deep, -deep + .14, LV.PAINT)
        if cellar:
            q = box(x - w * .45, cellar[0], x + w * .45, cellar[0] + cellar[1])
            holes.append(q)
            m.relief(F, q, -.5, -.47, GLASS, sides=False)
    wall(m, F, 0, box(-l / 2 - .02, low, l / 2 + .02, top), holes, deep, finish)
    if cap:
        m.ledge(F, -l / 2 - .1, l / 2 + .1, top - cap, cap, 0, .35, finish)
    return F, l


def loft(m, rings, finish):
    """A roof through outlines above each other: [(corners, height)...], each with the same number of corners."""
    for (p, h0), (q, h1) in zip(rings[:-1], rings[1:]):
        for i in range(len(p)):
            j = (i + 1) % len(p)
            c = [(*p[i], h0), (*p[j], h0), (*q[j], h1), (*q[i], h1)]
            if math.dist(q[i], q[j]) < .02:
                c = c[:3]
            elif math.dist(p[i], p[j]) < .02:
                c = c[1:]
            plane(m, c, finish)


def vault(m, half, ends, foot, high, at, step=8.0, n=9, round_=(False, False), hip=14.0, ridge=0.0, flat=0.0, finish=None):
    """A vault of glass and iron along u, from ends[0] to ends[1]; at(u, v) puts it in its place. round_: whether an end is a half circle instead of
    sloping back over hip metres (0: open, a straight end). flat: half the width of the raised strip along the top."""
    def ring(t):
        w, back = half * math.cos(t), hip * (1 - math.cos(t))
        out = []
        for e, s in ((1, 1), (0, -1)):
            if round_[e]:
                c = ends[e] - s * half
                a = np.linspace(-math.pi / 2, math.pi / 2, 9) if s > 0 else np.linspace(math.pi / 2, 3 * math.pi / 2, 9)
                out += [(c + w * math.cos(k), w * math.sin(k)) for k in a]
            else:
                x = ends[e] - s * back
                out += [(x, -w * s), (x, w * s)]
        return out
    top = math.acos(flat / half) if flat else math.pi / 2 * .985
    T = np.linspace(0.02, top, n)
    rings = [ring(t) for t in T]
    heights = [foot + high * math.sin(t) for t in T]
    put = lambda r: [at(*q) for q in r]
    finish = finish or (lambda k, n: PANE)                        # of the strip k of n, from below
    for k in range(n - 1):
        loft(m, [(put(rings[i]), heights[i]) for i in (k, k + 1)], finish(k, n - 1))
    TW.floor(m, Polygon(put(rings[-1])).buffer(0), heights[-1] - .2, heights[-1] + (ridge or .05), LEAD)
    # The iron: arches across, and bars along. Hips and round ends get theirs along the corners.
    P = [np.array([(*at(*q), h + .05) for q in r]) for r, h in zip(rings, heights)]
    for p, q in zip(P[:-1], P[1:]):
        bars(m, p, q, .16, RESEDA)
    for p in P[::2]:
        bars(m, p, np.roll(p, -1, axis=0), .09, RESEDA)
    inner = [ends[0] + (half if round_[0] else hip), ends[1] - (half if round_[1] else hip)]
    for u in np.linspace(*inner, max(int(round((inner[1] - inner[0]) / step)), 1) + 1):
        for s in (-1, 1):
            c = np.array([(*at(u, s * half * math.cos(t)), foot + high * math.sin(t) + .06) for t in T])
            bars(m, c[:-1], c[1:], .16, RESEDA)


def tall_roof(m, x0, x1, y0, y1, eave, top, rail=True, bulge=((0, 0), (.05, .24), (.13, .48), (.25, .70), (.38, .86), (.5, .96), (.5, 1.0)), finish=SLATE):
    """A square dome over a pavilion, with a flat top."""
    w = min(x1 - x0, y1 - y0) / 2
    ring = lambda t: [(x0 + w * t, y0 + w * t), (x1 - w * t, y0 + w * t), (x1 - w * t, y1 - w * t), (x0 + w * t, y1 - w * t)]
    rings = [(ring(t), eave + (top - eave) * h) for t, h in bulge]
    loft(m, rings, finish)
    P = [np.array([(*q, h + .05) for q in r]) for r, h in rings]
    for p, q in zip(P[:-1], P[1:]):
        bars(m, p, q, .2, LEAD)
    LV.flat(m, Polygon(rings[-1][0]), top)
    if rail:
        c = [*rings[-1][0], rings[-1][0][0]]
        for a, b in zip(c[:-1], c[1:]):
            F, l = between(a, b)
            m.relief(F, shapely.union_all([box(-l / 2, top + .8, l / 2, top + .95), *(box(x - .06, top, x + .06, top + 1.1) for x in np.arange(-l / 2 + .2, l / 2, .7))]), -.05, .05, LEAD, back=True)


def scaled(m, k, at, draw):
    """What draw(model) makes, k times as large, seen from the point at."""
    part = Model()
    draw(part)
    at = np.asarray(at, float)
    for p, n, f in zip(part.p, part.n, part.f):
        m.add((p - at) * k + at, n, f[0])


def group(m, F, x, y, k, luck):
    """Figures of stone in one block, 11 m high times k."""
    scaled(m, k, F.at([x, y], 0.0), lambda part: TW.group(part, F, x, y, luck))


def turned(angle, o=(0.0, 0.0)):
    c, s = math.cos(math.radians(angle)), math.sin(math.radians(angle))
    return lambda u, v: (o[0] + c * u - s * v, o[1] + s * u + c * v)


# --- Palais de Chaillot ------------------------------------------------------------------------------------------------------------

def hollow(s, a):
    """A board on the hollow front of a pavilion towards the Eiffel Tower, at the angle a from its middle."""
    return Frame((35.0 - 9.75 * math.cos(a), s * 48.2 + 9.75 * math.sin(a), 0), (math.cos(a), -math.sin(a), 0))


def chaillot(m, plans):
    """Carlu, Boileau and Azéma, 1937: two pavilions with nothing between them, and two wings that bow around the gardens. u towards the
    Eiffel Tower, v to the north-east. The lower half of the wings is older: the galleries of the Trocadéro of 1878."""
    whole = shapely.union_all(list(plans.values()))
    parts, up = [], lambda p, q: q - p
    for s in (-1, 1):
        zone = lambda u0, v0, u1, v1: box(u0, min(s * v0, s * v1), u1, max(s * v0, s * v1))
        half = whole.intersection(zone(-40, 0, 120, 230))
        high = half.intersection(zone(-32, 36.5, 31, 61.8))
        sides = half.intersection(zone(-32, 20, 31, 71.8)).difference(high)
        end = half.intersection(zone(76.2, 186, 103, 214.5))
        rest = half.difference(shapely.union_all([high, sides, end]))
        outer = shapely.union_all([plans[k] for k in (("0000000245168716",) if s > 0 else ("0000000253247090",)) if k in plans]).intersection(rest).buffer(-.02)
        inner = rest.difference(outer)
        core = box(-23, min(s * 40, s * 58), 22, max(s * 40, s * 58))

        def main(a, b, low, top, n, s=s):
            c, l = (a + b) / 2, math.dist(a, b)
            if low is None and abs(n[0]) > .7 and l > 6 and abs(abs(c[1]) - 49) < 13:
                slots(m, a, b, -1.5, top, 1.2, 17.5, 4.6, 2.5, 1.4, 5.0)
            else:
                blank(m, a, b, -1.5 if low is None else low, top, ledge=.7)

        def beside(a, b, low, top, n, s=s):
            if low is None and abs(n[1]) > .8 and n[1] * s < 0 and math.dist(a, b) > 2.5:       # towards the terrace between the two
                slots(m, a, b, -1.5, top, .6, 19.0, 4.4, 2.5, 1.0, 4.8)
            elif low is None and math.dist(a, b) > 5:
                slots(m, a, b, -4.0, top, 1.2, 17.0, 5.0, 2.2, .8, 4.8)
            else:
                blank(m, a, b, -4.0 if low is None else low, top, ledge=.6)

        def garden(a, b, low, top, n):
            if low is None:
                slots(m, a, b, -12.0, top, 1.0, 19.6, 4.6, 2.5, 1.0, 4.8, cellar=(-2.6, 2.2) if (a[0] + b[0]) / 2 < 60 else (-4.4, 3.6))
            else:
                blank(m, a, b, low, top, ledge=.7)

        def street(a, b, low, top, n):
            """The gallery of 1878: a blind wall with a row of small windows below."""
            F, l = between(a, b)
            k = max(int(round(l / 5.4)), 1)
            holes = [box(-l / 2 + (i + .5) * l / k - .8, 1.2, -l / 2 + (i + .5) * l / k + .8, 3.6) for i in range(k)] if l > 3 else []
            for q in holes:
                m.relief(F, q, -.4, -.37, GLASS, sides=False)
                m.relief(F, q.buffer(.2, join_style="mitre").difference(q), 0, .1)
            wall(m, F, 0, box(-l / 2, -12.0, l / 2, top), holes, .4)
            m.ledge(F, -l / 2, l / 2, 5.0, .5, 0, .3)
            m.ledge(F, -l / 2, l / 2, top - .9, .9, 0, .5)

        def last(a, b, low, top, n):
            if math.dist(a, b) > 6 and low is None:
                slots(m, a, b, -14.0, top, .8, 19.0, 4.8, 2.5, 1.0, 4.8, cellar=(-4.4, 3.6))
            else:
                blank(m, a, b, -14.0 if low is None else low, top, ledge=.7)
        parts += [(high.difference(core), 30.0, FLAT, main), (core, 34.6, FLAT, lambda a, b, low, top, n: blank(m, a, b, low if low else 29.5, top, ledge=.6)),
            (sides, 23.7, FLAT, beside), (outer, 12.6, [(1.0, 13.0), (4.5, 15.4), (6.0, 15.6)], street), (inner, 24.0, FLAT, garden), (end, 29.6, FLAT, last)]
        # Words in gold over both fronts, and a flat stone between each pair of piers.
        for way, text in ((-1, ("SOUS LE SOLEIL", "LES ARTS ET LES GENS", "DE TOUTES LES TERRES")), (1, ("LA TERRE ENTIERE", "TIENT SOUS UN TOIT", "ENTREZ ET REGARDEZ"))):
            F = Frame((-30.55 if way < 0 else 28.4, s * 48.9, 0), (way, 0, 0))
            for k, line in enumerate(text):
                if way < 0:
                    lettering(m, line, 0, 25.2 - k * 2.3, .03, 1.15, GOLD, F)
                    continue
                for i, letter in enumerate(line):                       # that front is hollow, and the words follow it
                    a = (i - (len(line) - 1) / 2) * .86 / 9.8
                    lettering(m, letter, 0, 25.4 - k * 2.1, .05, .92, GOLD, hollow(s, a))
            if way > 0:                                          # its way in: a dark opening behind two round columns
                for a in np.linspace(-.6, .6, 7):
                    H = hollow(s, a)
                    m.relief(H, box(-1.0, .3, 1.0, 9.0), .03, .06, DARK, sides=False)
                    m.block(H, -1.15, 1.15, 9.0, 10.2, 0, .5)
                for a in (-.24, .24):
                    m.lathe(hollow(s, a).at([0, 0], 1.6), [(.95, -.5), (.95, 9.0)], 20)
            # Trophies of stone on the edge of the roof.
            for x in (-9.0, 9.0):
                m.block(F, x - 2.2, x + 2.2, 30.0, 32.2, -3.0, -.6)
                m.buds(F.at([[x - 1.0, 32.9], [x + 1.0, 32.9], [x, 33.6]], -1.8), (1.0, .8, 1.1))
        # Gilded figures on both sides of the terrace.
        for k, u in enumerate((-16.4, -5.6, 5.2, 16.0)):
            F = Frame((u, s * 22.6, 0), (0, -s, 0))
            m.block(F, -.75, .75, -1.0, 2.2, -.75, .75)
            first = len(m.f)
            m.saint(F, 0, 2.2, 0, 3.0, k + (0 if s > 0 else 5))
            MO.paint(m, first, GOLD)
            whole = whole.union(box(u - .75, s * 22.6 - .75, u + .75, s * 22.6 + .75))
    # The front of the theatre under the terrace, at the end of the gardens: before the wall of west.WALLS, which stops everybody.
    F, l = slots(m, (70.4, -22.4), (70.4, 22.3), -13.2, -.2, -12.6, -3.2, 4.8, 2.7, .3, 4.6)
    m.block(F, -l / 2 - .1, l / 2 + .1, -.6, -.2, -1.2, .1)
    for x in (-l / 2, l / 2):
        m.block(F, x - .25, x + .25, -13.2, -.2, -.5, 0)
    shell(m, parts, .06)
    return whole


# --- Grand Palais ------------------------------------------------------------------------------------------------------------------------

def quadriga(m, F, y):
    """Récipon's four horses that leap off the corner of the roof, with a driver behind them. F: the way they go, y: what they stand on."""
    at = lambda q: F.at(np.array(q, float)[:, :2] + [0, y], np.array(q, float)[:, 2])                   # sideways, up, forward
    limb(m, at([(0, -.6, -3.2), (0, .4, -1.0), (0, 1.0, 1.0), (0, 1.2, 2.2)]), (1.3, 1.5, 1.1, .5), VERDIGRIS, 9)               # clouds below them
    for k, x in enumerate((-2.7, -.95, .95, 2.7)):
        up, on = (.3, 1.2, .9, .1)[k], (.0, 1.0, .7, -.2)[k]
        side = np.sign(x) * (.5 if abs(x) > 2 else .15)
        limb(m, at([(x, 2.2 + up * .4, .1 + on), (x, 2.5 + up * .7, .8 + on), (x + side * .4, 3.0 + up, 1.9 + on), (x + side * .7, 3.4 + up, 2.6 + on)]), (.45, .62, .58, .4), VERDIGRIS, 9)
        limb(m, at([(x + side * .7, 3.3 + up, 2.4 + on), (x + side, 4.2 + up, 3.0 + on), (x + side * 1.2, 4.9 + up, 3.2 + on)]), (.5, .36, .22), VERDIGRIS)
        limb(m, at([(x + side * 1.2, 4.9 + up, 3.1 + on), (x + side * 1.3, 4.6 + up, 3.7 + on), (x + side * 1.3, 4.3 + up, 4.1 + on)]), (.25, .19, .12), VERDIGRIS)
        for e in (-1, 1):
            limb(m, at([(x + side * .6 + e * .28, 3.0 + up, 2.4 + on), (x + side * .8 + e * .3, 3.0 + up + e * .3, 3.4 + on), (x + side * .8 + e * .3, 2.3 + up + e * .3, 3.7 + on)]), (.26, .15, .1), VERDIGRIS, 6)
            limb(m, at([(x + e * .28, 2.1 + up * .4, .2 + on), (x + e * .3, 1.3, .4 + on), (x + e * .3, .8, -.3 + on)]), (.34, .18, .1), VERDIGRIS, 6)
    limb(m, at([(-1.2, 1.6, -1.6), (0, 1.5, -1.0), (1.2, 1.6, -1.6)]), (.4, .5, .4), VERDIGRIS)
    first = len(m.f)
    m.saint(F, 0, y + 1.8, -1.6, 3.6, 1)
    limb(m, at([(.3, 4.6, -1.6), (1.0, 5.2, -1.2), (1.5, 6.1, -1.0)]), (.18, .13, .1), VERDIGRIS, 6)
    limb(m, at([(-.3, 4.6, -1.6), (-.9, 4.4, -.8), (-1.2, 4.3, .2)]), (.18, .13, .1), VERDIGRIS, 6)
    MO.paint(m, first, VERDIGRIS)


def colonnade(m, a, b, y, high, r, pitch, out, top, base=True):
    """A row of columns before the wall from a to b, on a plinth, under a beam of their own."""
    F, l = between(a, b)
    n = max(int(round(l / pitch)), 1)
    xs = [-l / 2 + k * l / n for k in range(n + 1)]
    if base:
        m.block(F, -l / 2 - .8, l / 2 + .8, -1.5, y, 0, out + r * 1.6)
        m.ledge(F, -l / 2 - .8, l / 2 + .8, y - .6, .6, out + r * 1.6, .2)
    order(m, F, xs, y, high, r, out, -l / 2 - r * 1.6, l / 2 + r * 1.6, top - y - high, .7)
    q = F.at(np.array([[-l / 2 - r * 1.6, y + high], [l / 2 + r * 1.6, y + high], [l / 2 + r * 1.6, y + high], [-l / 2 - r * 1.6, y + high]]), np.array([out, out, -.2, -.2]))
    m.quads([q], [-UP], STONE)
    plane(m, F.at(np.array([[-l / 2 - r * 1.6, top]] * 2 + [[l / 2 + r * 1.6, top]] * 2), np.array([out + .8, -.2, -.2, out + .8])), LEAD)
    return F, l


def grand_palais(m, plans):
    """Deglane, Louvet, Thomas and Girault, 1900: the largest hall of iron and glass in Paris inside walls of stone. Origin below the dome, u to the
    main front on the Avenue Winston-Churchill, v to the Champs-Élysées."""
    whole = shapely.union_all(list(plans.values())).buffer(.05).buffer(-.05)
    main = whole.intersection(box(-48.5, -125, 60, 125))
    antin = whole.intersection(Polygon([PT(-160, 90), PT(-107, 90), PT(-107, -90), PT(-160, -90)]))
    link = PA.less(whole, [main, antin])
    porch = main.intersection(box(46.0, -33, 60, 33))
    middle = shapely.union_all([link.intersection(box(-105, -30, -77, 28.6))])
    south, north = link.intersection(box(-120, -70, -40, -25.5)), link.intersection(box(-120, 25.5, -40, 70))
    front = lambda p, n: "grand"
    back = lambda p, n: "grand_back"
    parts = [(PA.less(main, [porch]), 19.6, [(1.0, 20.4), (6.0, 23.4), (6.6, 24.2), (14.0, 26.6), (22.0, 27.4)], dressed(m, front)),
        (porch, 21.4, FLAT, dressed(m, lambda p, n: None if n[0] > .8 and abs(p[1]) < 17 else "grand")),
        (PA.less(antin, [main, link]), 18.4, [(1.0, 19.2), (7.0, 23.0), (12.0, 25.6), (18.0, 27.4)], dressed(m, back)),
        (PA.less(south, [middle]), 16.6, [(1.0, 17.6), (9.0, 24.0), (13.5, 28.0)], dressed(m, back)), (PA.less(north, [middle]), 16.6, [(1.0, 17.6), (9.0, 22.0), (12.0, 23.4)], dressed(m, back)),
        (PA.less(middle, [antin]), 25.0, [(1.0, 25.6), (6.0, 30.0), (11.0, 33.4)], dressed(m, back))]
    shell(m, parts)
    # The nave, the arm across it and the dome.
    along, across = turned(90), turned(0)
    vault(m, 20.0, (-96.5, 96.5), 25.0, 16.8, along, 8.0, 10, hip=15.0, ridge=.9, flat=4.6)
    vault(m, 19.0, (-70.0, 39.5), 25.0, 16.2, across, 8.0, 10, (True, False), hip=1.0, ridge=.9, flat=4.2)
    t = np.radians(np.linspace(0, 78, 9))
    line = np.column_stack([19.0 * np.cos(t), 38.6 + 9.6 * np.sin(t)])
    m.lathe((0, 0, 0), [(19.6, 37.0), (19.6, 38.4), *map(tuple, line)], 32, PANE)
    m.lathe((0, 0, 0), [(19.9, 37.2), (20.1, 38.2), (19.7, 38.9), (19.1, 39.0)], 32, LEAD)
    PA.along(m, (0, 0, 0), line, 32, .16, .16, RESEDA)
    for r, h in line[2:-1:2]:
        a = np.arange(33) * math.pi / 16
        p = np.column_stack([r * np.cos(a), r * np.sin(a), np.full(33, h + .08)])
        bars(m, p[:-1], p[1:], .1, RESEDA)
    r, h = line[-1]
    m.lathe((0, 0, 0), [(r + .5, h - .3), (r + .5, h + .5), (3.1, h + .6), (3.1, h + 1.0)], 24, LEAD)
    m.lathe((0, 0, 0), [(2.5, h + .8), (2.5, h + 4.4)], 24, PANE)
    for k in range(12):
        a = k * math.pi / 6
        m.lathe((2.7 * math.cos(a), 2.7 * math.sin(a), 0), [(.16, h + .8), (.16, h + 4.5)], 6, RESEDA)
    m.lathe((0, 0, 0), [(3.2, h + 4.4), (3.3, h + 4.8), (2.8, h + 5.0), (2.3, h + 6.2), (1.2, h + 7.2), (.4, h + 7.7), (.22, h + 8.4), (.09, h + 9.0), (.07, h + 20.0), (0, h + 20.1)], 20, LEAD)
    # The porch: three arches between pairs of columns, and a tower of stone with figures on either side.
    F = Frame((49.6, 0, 0), (1, 0, 0))
    doors = [round_top(6.6, 13.2, x, 2.0, 9) for x in (-10.6, 0, 10.6)]
    for q, x in zip(doors, (-10.6, 0, 10.6)):
        m.relief(F, q, -1.8, -1.75, SMOKE, sides=False)
        m.relief(F, q.buffer(.5).difference(q).intersection(box(x - 5, 2, x + 5, 17)), 0, .25)
        for k in (-1, 1):
            m.block(F, x + k * 1.2 - .1, x + k * 1.2 + .1, 2, 14.6, -1.75, -1.4, RESEDA)
        m.block(F, x - 3.3, x + 3.3, 8.0, 8.6, -1.75, -1.4, RESEDA)
        m.buds(F.at([x, 15.8], .3), (.6, .5, .9))
        m.block(F, x - 1.5, x + 1.5, 2.0, 6.4, -1.75, -1.5, WOOD)
    wall(m, F, 0, box(-17.5, -1.5, 17.5, 21.4), doors, 1.8)
    MO.steps(m, F, -16.5, 16.5, 7.4, 3.0, -.2, 2.0, 12)
    m.block(F, -16.5, 16.5, -1.5, 2.0, 0, 3.0)
    for x in (-15.6, -5.3, 5.3, 15.6):
        for e in ((-.95, .95) if abs(x) < 10 else (0,)):
            m.block(F, x + e - .85, x + e + .85, 2.0, 3.4, .3, 2.2)
            column(m, F.at([x + e, 3.4], 1.3), .62, 13.2)
    m.block(F, -17.0, 17.0, 16.6, 18.0, 0, 1.9)
    m.ledge(F, -17.2, 17.2, 18.0, 1.6, 1.9, 1.0)
    m.block(F, -17.0, 17.0, 19.6, 22.4, -1.0, 1.2)
    lettering(m, "ARTS", 0, 20.3, 1.2, 1.3, GOLD, F)
    LV.balustrade(m, F, -17.0, 17.0, 22.4, 1.3, 1.1, 5.0)
    for s in (-1, 1):
        G = F.moved(x=s * 24.2)
        m.block(G, -6.4, 6.4, -1.5, 21.6, -3.0, 2.6)
        for y, high, out in ((0, .8, .35), (4.7, .7, .45), (18.0, 1.7, 1.0)):
            m.ledge(G, -6.6, 6.6, y, high, 2.6, out)
        n = round_top(4.4, 10.5, 0, 5.6, 7)
        m.relief(G, n, 2.6, 2.65, DARK, sides=False)
        m.relief(G, n.buffer(.4).difference(n), 2.6, 2.9)
        group(m, G.moved(z=2.7), 0, 5.6, .8, 40 + s)
        for x in (-5.0, 5.0):
            LV.pilaster(m, G, x, 1.3, 5.4, 17.8, .5, 2.6)
        m.block(G, -5.6, 5.6, 21.6, 24.0, -2.4, 2.0)
        m.ledge(G, -5.8, 5.8, 23.2, .9, 2.0, .5)
        group(m, G.moved(z=.6), 0, 24.0, .72, 50 + s)
        m.relief(G, box(-2.6, 24.0, 2.6, 26.0), -1.6, .6, back=True)
        # The long colonnade from here to the corner.
        a, b = (47.4, s * 34.0), (46.9, s * 98.0)
        colonnade(m, *((a, b) if s > 0 else (b, a)), 5.2, 11.6, .62, 4.9, 2.6, 19.4)
        # The corner, from which the horses leap.
        d = np.array([.8, s * .6, 0])
        C = Frame((44.5, s * 108.0, 0), d)
        m.block(C, -4.6, 4.6, -1.5, 23.6, -5.0, 2.6)
        for y, high, out in ((0, .8, .35), (4.7, .7, .45), (18.0, 1.7, 1.0), (22.7, .9, .6)):
            m.ledge(C, -4.8, 4.8, y, high, 2.6, out)
        for x in (-3.6, 3.6):
            LV.pilaster(m, C, x, 1.2, 5.4, 17.8, .45, 2.6)
        q = round_top(3.0, 6.6, 0, 6.4, 6)
        m.relief(C, q, 2.6, 2.65, GLASS, sides=False)
        m.relief(C, q.buffer(.35).difference(q), 2.6, 2.85)
        quadriga(m, C.moved(z=1.0), 23.6)
    # The western palace on the Avenue Franklin-D.-Roosevelt: a round hall under a dome, and round roofs at both ends.
    o = PT(-125.0, 4.0)
    PA.drum(m, (*o, 0), 13.6, 18.0, 29.6, 16, 1.9, 7.4)
    end = PA.dome(m, (*o, 0), 14.2, 29.6, 7.6, 16, SLATE, 74, 32, LEAD)
    PA.lantern(m, (*o, 0), min(end[0], 2.6), end[1], 5.0, LEAD, LEAD)
    for q in ((-133.0, 67.0), (-115.0, -58.0)):
        c = PT(*q)
        m.lathe((*c, 0), [(10.6, 19.0), (10.6, 22.4), (11.2, 22.6), (11.2, 23.1), (10.4, 23.3), (9.6, 25.6), (7.4, 28.0), (4.2, 29.8), (1.4, 30.6), (1.3, 32.2), (.3, 33.0), (.08, 34.8), (0, 34.8)], 24, LEAD)
    F, l = between((-151.4, 6.6), (-149.4, -13.4))                                                # its way in: a deep arch between columns
    q = round_top(4.8, 11.6, 0, 3.0, 8)
    m.relief(F, q, -2.3, -2.25, SMOKE, sides=False)
    m.relief(F, q.buffer(.5).difference(q).intersection(box(-5, 3, 5, 20)), -2.6, -1.9)
    for x in (-8.6, -6.6, 6.6, 8.6):
        column(m, F.at([x, 5.2], 1.4), .52, 11.2)
    for e in (-1, 1):
        m.block(F, e * 7.6 - 2.0, e * 7.6 + 2.0, -1.5, 5.2, .0, 2.3)
        m.block(F, e * 7.6 - 2.0, e * 7.6 + 2.0, 16.4, 18.4, -.5, 2.0)
        m.ledge(F, e * 7.6 - 2.2, e * 7.6 + 2.2, 17.4, 1.5, 2.0, .8)
        group(m, F.moved(x=e * 7.6, z=.8), 0, 18.9, .5, 70 + e)
    MO.steps(m, F, -5.4, 5.4, 4.2, .0, -.2, 3.0, 16)
    m.block(F, -5.4, 5.4, -1.5, 3.0, -2.5, .0)
    return whole


def PT(x, y):
    """From the study of the Grand Palais (turned by 2 degrees, with the dome at (-2, 11)) to its own coordinates."""
    return turned(-2.0)(x + 2.0, y - 11.0)


# --- Petit Palais ----------------------------------------------------------------------------------------------------------------------------

def petit_palais(m, plans):
    """Girault, 1900: a trapezium around a half round garden. u to the front on the Avenue Winston-Churchill, v to the south."""
    whole = shapely.union_all(list(plans.values()))
    porch = whole.intersection(box(9.4, -13, 20, 13))
    wing = whole.intersection(box(-10.2, -48.4, 9.6, 48.4))
    ends = [whole.intersection(box(-13, s * 57.4 - 9.2, 14, s * 57.4 + 9.2)) for s in (-1, 1)]
    yard = Point(-13.4, .2).buffer(26.2, 24)                                       # the garden, and the walk behind its columns
    walk = Point(-13.4, .2).buffer(32.2, 24).intersection(box(-60, -40, -10.2, 40)).difference(yard)
    middle = box(-14.0, -7.4, -9.8, 7.4)
    back = PA.less(shapely.Polygon(whole.exterior), [porch, wing, *ends, walk, yard.intersection(box(-60, -40, -10.2, 40)), middle])
    out = lambda p, n: "petit_court" if math.hypot(p[0] + 13.4, p[1]) < 33 and p[0] < -9 else "petit"
    parts = [(wing, 18.2, [(1.0, 18.8), (4.0, 21.2), (7.5, 23.2)], dressed(m, lambda p, n: None if n[0] > .8 else out(p, n))),
        *((e, 19.4, FLAT, dressed(m, out)) for e in ends), (back, 18.0, [(1.0, 18.6), (5.0, 21.0), (9.0, 24.4)], dressed(m, out)),
        (porch, 19.4, FLAT, dressed(m, lambda p, n: None if n[0] > .7 else "petit")), (middle, 19.4, FLAT, dressed(m, out)),
        (walk, 13.6, FLAT, lambda a, b, low, top, n: None)]
    shell(m, parts)
    # The walk around the garden: pairs of columns, and a beam.
    a = np.radians(np.linspace(96, 264, 23))
    c = np.column_stack([-13.4 + 26.8 * np.cos(a), .2 + 26.8 * np.sin(a)])
    for p, q in zip(c[:-1], c[1:]):
        F, l = between(q, p)
        F.n = -F.n if F.n[:2] @ (np.array([-13.4, .2]) - (p + q) / 2) < 0 else F.n
        F.r = np.cross(UP, F.n)
        m.block(F, -l / 2 - .1, l / 2 + .1, 11.4, 13.8, -.8, .2)
        m.ledge(F, -l / 2 - .1, l / 2 + .1, 12.9, .9, .2, .5)
        m.block(F, -l / 2 - .1, l / 2 + .1, -1.0, 5.0, -.9, .4)
    for p in c:
        d = np.array([-13.4, .2]) - p
        d /= np.hypot(*d)
        for e in (-.55, .55):
            column(m, (p[0] + d[1] * e - d[0] * .3, p[1] - d[0] * e - d[1] * .3, 5.0), .32, 6.4)
    TW.floor(m, yard.intersection(box(-60, -40, -9.8, 40)), 4.4, 4.9, 21)                       # the garden lies above the street
    # The front: columns on a tall base, as wide as the building.
    for s in (-1, 1):
        a, b = (9.6, s * 11.0), (9.6, s * 48.4)
        F, l = between(*((a, b) if s > 0 else (b, a)))
        F.n, F.r = np.array([1.0, 0, 0]), np.array([0, 1.0, 0])
        LV.front(m, *((a, b) if s > 0 else (b, a)), "petit", 18.2)
        n = 8
        order(m, F, [-l / 2 + k * l / n for k in range(n + 1)], 5.0, 10.4, .5, 1.5, -l / 2 - .8, l / 2 + .8, 2.8, .8)
        m.block(F, -l / 2 - .8, l / 2 + .8, -1.5, 5.0, 0, 2.3)
        for k in range(n):
            q = box(-l / 2 + (k + .5) * l / n - .9, 1.2, -l / 2 + (k + .5) * l / n + .9, 3.4)
            m.relief(F, q, 2.3, 2.33, GLASS, sides=False)
            m.relief(F, q.buffer(.2, join_style="mitre").difference(q), 2.3, 2.45)
        plane(m, F.at(np.array([[-l / 2 - .8, 18.2]] * 2 + [[l / 2 + .8, 18.2]] * 2), np.array([2.8, -.2, -.2, 2.8])), LEAD)
        LV.balustrade(m, F, -l / 2 - .6, l / 2 + .6, 18.2, 1.3, 2.4, l / n)
        for k in range(n + 1):                                                         # urns along it
            m.lathe(F.at([-l / 2 + k * l / n, 19.5], 2.2), [(.22, 0), (.12, .25), (.36, .75), (.4, 1.05), (.2, 1.25), (.1, 1.6), (0, 1.65)], 8)
        # The pavilion at the end: a roof with four sloping sides, and a gable on the round front.
        y = s * 54.8
        tall_roof(m, -9.0, 9.8, y - 5.4, y + 5.4, 19.6, 27.6, bulge=((0, 0), (.06, .25), (.16, .5), (.3, .74), (.45, .9), (.6, 1.0)))
        F = Frame((12.0, s * 55.4, 0), (1, 0, 0))
        q = round_top(3.4, 8.6, 0, 6.0, 8)
        m.relief(F, q, .1, .15, GLASS, sides=False)
        m.relief(F, q.buffer(.45).difference(q), 0, .4)
        for x in (-4.6, -3.0, 3.0, 4.6):
            column(m, F.at([x, 5.0], .8), .45, 10.4)
        m.block(F, -5.6, 5.6, -1.5, 5.0, -.5, 1.5)
        m.block(F, -5.6, 5.6, 15.4, 17.0, -.5, 1.3)
        m.ledge(F, -5.8, 5.8, 16.8, 1.6, 1.3, .8)
        t = Polygon([(-4.4, 18.4), (4.4, 18.4), *[(4.4 * math.cos(k), 18.4 + 3.6 * math.sin(k)) for k in np.linspace(0, math.pi, 13)[1:-1]]])
        m.relief(F, t, -1.5, .8, back=True)
        m.relief(F, t.difference(t.buffer(-.5, join_style="mitre")), .8, 1.2)
        m.buds(F.at([[0, 20.0], [-1.8, 19.4], [1.8, 19.4]], .9), (1.0, .8, .4))
        # The round towers at the back corners.
        o = (-66.2, s * 33.8 + .1, 0)
        m.lathe(o, [(7.0, 18.0), (7.0, 20.6), (7.5, 20.9), (7.5, 21.4), (6.8, 21.6), (6.2, 23.8), (4.8, 26.0), (2.8, 27.5), (1.5, 28.0), (1.4, 29.6), (.4, 30.4), (.1, 31.6), (0, 31.6)], 24, SLATE)
        PA.along(m, o, np.array([(6.9, 21.6), (6.3, 23.8), (4.9, 26.0), (2.9, 27.6)]), 12, .16, .1, LEAD)
    # The great arch of the entrance: a deep round vault over a gilded door, on a stair as wide as itself.
    F = Frame((14.4, .8, 0), (1, 0, 0))
    m.block(F, -10.6, -8.0, -1.5, 19.4, -5.0, 1.0)
    m.block(F, 8.0, 10.6, -1.5, 19.4, -5.0, 1.0)
    arch = lambda r: Polygon([(-r, 4.6), (r, 4.6), *[(r * math.cos(k), 14.6 + r * math.sin(k)) for k in np.linspace(0, math.pi, 25)]])
    rings = [(8.2, 1.0), (7.4, .1), (6.6, -.8), (5.8, -1.7), (5.0, -2.6)]
    for (r, z), (r1, z1) in zip(rings[:-1], rings[1:]):
        m.relief(F, arch(r).difference(arch(r1)), z1, z, sides=True)
    m.relief(F, arch(9.0).difference(arch(8.2)).intersection(box(-10, 14.6, 10, 30)), -5.0, 1.4, back=True)
    m.relief(F, arch(5.0), -3.6, -3.4, STONE, sides=False)
    q = round_top(4.8, 9.6, 0, 4.6, 9)
    m.relief(F, q, -3.4, -3.35, DARK, sides=False)
    m.relief(F, q.buffer(.4).difference(q).intersection(box(-4, 4.6, 4, 20)), -3.4, -3.0)
    for x in np.linspace(-2.1, 2.1, 8):                                                      # the door of gilded iron
        m.block(F, x - .07, x + .07, 4.6, 9.8 + 2.0 * (1 - (x / 2.4) ** 2), -3.3, -3.1, GOLD)
    for y in (5.0, 7.2, 9.6):
        m.block(F, -2.3, 2.3, y, y + .2, -3.3, -3.05, GOLD)
    a = np.linspace(0, math.pi, 13)
    m.buds(F.at(np.column_stack([1.7 * np.cos(a), 9.9 + 1.7 * np.sin(a)]), np.full(13, -3.1)), (.28, .28, .12), GOLD)
    a = np.linspace(.25, math.pi - .25, 9)
    m.buds(F.at(np.column_stack([3.7 * np.cos(a), 14.8 + 3.7 * np.sin(a)]), np.full(9, -3.1)), (.55, .55, .4))
    MO.steps(m, F, -9.6, 9.6, 6.8, 1.0, -.2, 4.6, 24)
    m.block(F, -9.6, 9.6, -1.5, 4.6, -3.6, 1.0)
    for s in (-1, 1):
        group(m, F.moved(x=s * 9.3, z=.6), 0, 20.6, .5, 60 + s)
        m.block(F, s * 9.3 - 2.2, s * 9.3 + 2.2, 19.4, 21.0, -2.6, .7)
        for x in (8.6, 10.1):
            column(m, F.at([s * x, 4.9], 1.6), .42, 9.6)
        m.block(F, s * 9.35 - 1.4, s * 9.35 + 1.4, -1.5, 4.9, 1.0, 2.3)
        m.block(F, s * 9.35 - 1.4, s * 9.35 + 1.4, 14.5, 15.4, 1.0, 2.2)
        m.ledge(F, s * 9.35 - 1.5, s * 9.35 + 1.5, 15.4, .8, 2.2, .5)
    roof = [np.array([(14.4 + 1.2, .8 + 9.0 * math.cos(k), 14.6 + 9.0 * math.sin(k)) for k in np.linspace(0, math.pi, 25)]) - [x, 0, 0] for x in (0, 6.4)]
    for i in range(24):
        plane(m, [roof[0][i], roof[1][i], roof[1][i + 1], roof[0][i + 1]], LEAD)
    # The dome behind it.
    m.lathe((0, 0, 0), [(10.4, 18.0), (10.4, 21.2), (11.0, 21.6), (11.0, 22.4), (10.3, 22.6)], 32)
    end = PA.dome(m, (0, 0, 0), 10.3, 22.6, 11.0, 16, SLATE, 74, 32, LEAD)
    r, h = end
    m.lathe((0, 0, 0), [(3.4, h - .4), (3.4, h + .4), (2.9, h + .6)], 20, LEAD)
    m.lathe((0, 0, 0), [(1.5, h + .4), (1.5, h + 3.6)], 16, DARK)
    for k in range(8):
        a = k * math.pi / 4
        m.lathe((2.3 * math.cos(a), 2.3 * math.sin(a), 0), [(.34, h + .4), (.24, h + 1.2), (.3, h + 2.6), (.2, h + 3.0), (.38, h + 3.6)], 7, LEAD)
        m.lathe((2.5 * math.cos(a), 2.5 * math.sin(a), 0), [(.14, h + 4.0), (.3, h + 4.6), (.1, h + 5.0), (0, h + 5.3)], 6, LEAD)
    m.lathe((0, 0, 0), [(2.8, h + 3.6), (2.9, h + 4.0), (1.6, h + 4.2), (1.0, h + 5.4), (.7, h + 7.2), (.95, h + 7.4), (.85, h + 8.6), (.3, h + 9.2), (.4, h + 9.6), (.08, h + 10.2), (.05, h + 12.4), (0, h + 12.4)], 16, LEAD)
    return whole


# --- Gare d'Orsay --------------------------------------------------------------------------------------------------------------------------------

def orsay(m, plans):
    """Laloux, 1900: the hall of a railway station behind a palace. u to the Seine, v along it to the west."""
    whole = shapely.union_all([g for k, g in plans.items() if k != "0000000241935507"])
    towers = [box(3.4, a, 30.9, b) for a, b in ((37.6, 58.0), (-83.6, -64.6))]
    whole = whole.difference(box(30.9, 37, 40, 60)).difference(box(30.9, -90, 40, -64.6))
    hall = whole.intersection(box(3.4, -64.6, 20.6, 37.6))
    low = whole.intersection(box(20.6, -64.6, 34, 37.6))
    west = whole.intersection(box(-60, 58.0, 34, 100)).difference(shapely.union_all(towers))
    yard = box(-30.5, 60.5, -1.0, 71.5)
    south = whole.intersection(box(-60, -100, -34.6, 58.0))
    nave = whole.intersection(box(-34.6, -82.6, 3.4, 58.0))
    rest = PA.less(whole, [*towers, hall, low, west, south, nave])
    street = lambda p, n: "orsay"
    none = lambda p, n: None
    glass = [(1.0, 24.8), (4.5, 26.4), (8.0, 27.4)]
    shell(m, [*((t, 26.6, None, dressed(m, lambda p, n: None if n[0] > .8 else "orsay")) for t in towers), (hall, 25.4, FLAT, dressed(m, street)), (low, 19.4, FLAT, dressed(m, none)),
        (west.difference(yard), 24.2, glass, dressed(m, street)), (south, 24.2, glass, dressed(m, street)), (nave, 26.0, FLAT, dressed(m, street)), (rest, 22.0, FLAT, dressed(m, street))])
    LV.flat(m, yard, 9.0, PANE)
    along = turned(90)
    zinc = lambda k, n: LEAD if k < n * .38 or k > n * .82 else PANE
    vault(m, 17.6, (-82.6, 58.0), 26.4, 9.4, lambda u, v: along(u, v + 17.3), 6.4, 12, hip=.3, ridge=.8, flat=2.4, finish=zinc)
    vault(m, 8.6, (-64.6, 37.6), 25.4, 5.6, lambda u, v: along(u, v - 12.0), 6.4, 9, hip=.3, ridge=.6, flat=1.6, finish=zinc)
    for v in (-82.55, 57.95):                                                             # the ends of the great vault: glass in stone
        way = 1.0 if v > 0 else -1.0
        F = Frame((-17.3, v, 0), (0, way, 0))
        fan = Polygon([(-17.4, 26.0), (17.4, 26.0), *[(17.4 * math.cos(k), 26.4 + 9.3 * math.sin(k)) for k in np.linspace(0, math.pi, 25)]])
        inner = Polygon([(-14.6, 27.4), (14.6, 27.4), *[(14.6 * math.cos(k), 27.4 + 6.9 * math.sin(k)) for k in np.linspace(0, math.pi, 25)]])
        m.relief(F, fan.difference(inner), -.6, .1)
        m.relief(F, inner, -.5, -.45, SMOKE, sides=False)
        for x in np.arange(-12.0, 12.1, 3.0):
            m.relief(F, inner.intersection(box(x - .12, 27, x + .12, 40)), -.45, -.2, RESEDA)
    # The front on the river: seven arches as high as the entrance hall, under the names of towns the trains went to.
    F, l = between((29.7, -64.6), (30.1, 37.6))
    n, step = 7, l / 7
    arches = [round_top(9.4, 14.6, -l / 2 + (k + .5) * step, .4, 10) for k in range(n)]
    for k, q in enumerate(arches):
        x = -l / 2 + (k + .5) * step
        m.relief(F, q, -1.5, -1.45, SMOKE, sides=False)
        m.relief(F, q.buffer(.7).difference(q).intersection(box(x - 6, .4, x + 6, 20)), 0, .3)
        for u in np.arange(-3.6, 3.7, 1.2):
            m.block(F, x + u - .07, x + u + .07, .4, 10.4 + math.sqrt(4.7 ** 2 - u * u), -1.45, -1.25, RESEDA)
        for y in (4.6, 5.1, 10.2):
            m.block(F, x - 4.7, x + 4.7, y, y + .2, -1.45, -1.15, RESEDA)
        m.buds(F.at([x, 15.6], .4), (.9, .5, 1.1))
        lettering(m, ("TOURS", "ORLEANS", "NANTES", "TOULOUSE", "SAINTES", "BLOIS", "ANGERS")[k], x, 17.3, .02, .95, DARK, F)
        for e in (-1, 1):
            LV.pilaster(m, F, x + e * (step / 2 - 1.15), 1.5, .6, 16.6, .55)
    wall(m, F, 0, box(-l / 2, -1.5, l / 2, 20.4), arches, 1.5)
    m.ledge(F, -l / 2, l / 2, .0, .6, 0, .3)
    m.ledge(F, -l / 2, l / 2, 16.5, .6, 0, .5)
    m.ledge(F, -l / 2, l / 2, 18.8, 1.6, 0, 1.1)
    LV.balustrade(m, F, -l / 2, l / 2, 20.4, 1.4, -.1, step / 2)
    for k in (1, 3, 5):                                                                  # three seated towns above
        x = -l / 2 + (k + .5) * step
        m.block(F, x - 2.4, x + 2.4, 20.4, 22.6, -2.2, .2)
        m.block(F, x - 1.5, x + 1.5, 22.6, 24.2, -1.9, -.2)
        m.saint(F, x, 23.2, -.9, 4.2, k, True)
    TW.floor(m, Polygon([F.at([x, 0], q)[:2] for x, q in ((-l / 2 + 2, .1), (l / 2 - 2, .1), (l / 2 - 2, 3.4), (-l / 2 + 2, 3.4))]).buffer(0), 6.4, 6.56, PANE)          # a roof of glass over the doors
    # The two pavilions with the great clocks.
    for t, (a, b) in zip(towers, ((37.6, 58.4), (-84.0, -64.6))):
        x0, y0, x1, y1 = t.bounds
        c = (y0 + y1) / 2
        G = Frame((x1 - .3, c, 0), (1, 0, 0))
        w = (y1 - y0) / 2
        q = round_top(8.6, 14.8, 0, .4, 10)
        m.relief(G, q, -1.5, -1.45, SMOKE, sides=False)
        m.relief(G, q.buffer(.8).difference(q).intersection(box(-7, .4, 7, 20)), 0, .4)
        for u in np.arange(-3.6, 3.7, 1.2):
            m.block(G, u - .07, u + .07, .4, 10.9 + math.sqrt(max(4.3 ** 2 - u * u, 0)), -1.45, -1.25, RESEDA)
        dial = disc(0, 24.0, 3.7, 12)
        field = box(-5.6, 18.0, 5.6, 26.4).union(Polygon([(5.6 * math.cos(k), 26.4 + 4.6 * math.sin(k)) for k in np.linspace(0, math.pi, 17)]))
        wall(m, G, 0, box(-w, -1.5, w, 26.6), [q, field.intersection(box(-9, 18, 9, 26.6))], 1.5)
        m.relief(G, field, -4.0, .7, back=True)
        m.relief(G, field.difference(field.buffer(-.7, join_style="mitre")), .7, 1.2)
        for x in (-w + 1.0, -w + 3.0, w - 3.0, w - 1.0):
            LV.pilaster(m, G, x, 1.3, .6, 16.4, .55)
            LV.pilaster(m, G, x, 1.1, 18.4, 25.0, .4)
        for y, high, out in ((.0, .6, .3), (16.5, .6, .5), (17.4, .9, .9), (25.2, 1.4, 1.0)):
            m.ledge(G, -w - .2, w + .2, y, high, 0 if y < 20 else .0, out)
        m.relief(G, disc(0, 24.0, 4.3, 12).difference(dial), .7, 1.35)
        m.relief(G, dial, .7, .8, LV.PAINT, sides=False)
        for i in range(12):
            v = np.array([math.sin(i * math.pi / 6), math.cos(i * math.pi / 6)])
            for r0, r1, wide in ([(2.7, 3.4, .14), (0, 2.3, .12)] if i == 10 else [(2.7, 3.4, .14), (0, 3.0, .08)] if i == 2 else [(2.7, 3.4, .14)]):
                m.relief(G, shapely.LineString([v * r0 + [0, 24.0], v * r1 + [0, 24.0]]).buffer(wide, cap_style="square"), .8, .86, DARK, sides=False)
        m.buds(G.at([0, 31.6], .4), (1.6, .8, 1.0))
        tall_roof(m, 4.4, x1 - .6, y0 + .5, y1 - .5, 26.6, 37.0, finish=SLATE)
        o = ((4.4 + x1) / 2 + 3.0, c, 0)
        m.lathe(o, [(1.5, 36.8), (1.5, 39.0), (1.9, 39.3), (1.4, 40.2), (.4, 41.2), (.08, 42.4), (0, 42.4)], 12, LEAD)
    # The glass roof before the western front.
    canopy = plans.get("0000000241935507")
    if canopy is not None:
        TW.floor(m, canopy.buffer(-.2), 6.2, 6.5, PANE)
        rim = canopy.buffer(.2).difference(canopy.buffer(-.5))
        TW.floor(m, rim, 5.9, 6.7, RESEDA)
        x0, y0, x1, y1 = canopy.bounds
        for x in np.linspace(x0 + 1.2, x1 - 1.2, 6):
            bars(m, (x, y0 + .3, 6.6), (x, y1 - .3, 6.6), .09, RESEDA)
            m.lathe((x, y1 - .8, 0), [(.28, -1), (.28, .5), (.13, .8), (.11, 5.2), (.3, 5.9)], 8, RESEDA)
    return whole


# --- École militaire --------------------------------------------------------------------------------------------------------------------------

def ecole(m, plans):
    """Gabriel, 1773. u away from the Champ-de-Mars into the courts, v to the north-east; the middle of the front lies at v = -13.6."""
    whole = shapely.union_all(list(plans.values()))
    M = -13.6
    other = lambda x0, y0, x1, y1: box(x0, 2 * M - y1, x1, 2 * M - y0)
    middle = whole.intersection(box(-26, -24.6, 3, -2.6))
    body = PA.less(whole.intersection(box(-26, -63.6, 9, 36.4)), [middle])
    both = lambda *b: shapely.union_all([box(*b), other(*b)])
    galleries = whole.intersection(both(8.4, -63.0, 68.0, -57.0))
    corners = whole.intersection(both(68.0, -64.2, 79.0, -56.0))
    thin = whole.intersection(both(68.0, -94.0, 79.0, -64.2))                                          # a low passage at the end of the court
    wings = PA.less(whole.intersection(box(-10, -109, 78.4, 81.5)), [middle, body, galleries, corners, thin])
    rest = PA.less(whole, [middle, body, galleries, corners, thin, wings])

    def walk(a, b, low, top, n):
        """The covered walks on both sides of the great court: pairs of plain columns."""
        F, l = between(a, b)
        if low is not None or l < 5:
            return blank(m, a, b, -1.5 if low is None else low, top)
        k = max(int(round(l / 3.6)), 1)
        for i in range(k + 1):
            for e in (-.42, .42):
                x = min(max(-l / 2 + i * l / k + e, -l / 2 + .4), l / 2 - .4)
                m.lathe(F.at([x, 0], -.5), [(.42, -1), (.42, .3), (.32, .45), (.28, 4.6), (.42, 4.9), (.42, 5.1)], 10)
        m.block(F, -l / 2, l / 2, 5.1, top - .6, -.95, 0)
        m.ledge(F, -l / 2, l / 2, top - .8, .8, 0, .5)
        q = F.at(np.array([[-l / 2, -1.0], [l / 2, -1.0], [l / 2, 5.1], [-l / 2, 5.1]]), np.full(4, -2.6))
        m.quads([q], [F.n], STONE)
    shell(m, [(body, 17.4, [(.8, 18.2), (3.4, 21.8), (4.4, 22.3), (8.0, 22.9)], dressed(m, lambda p, n: "gabriel")), (galleries, 6.8, FLAT, walk),
        (corners, 8.6, [(.8, 9.0), (4.0, 11.4)], dressed(m, lambda p, n: "gabriel_low", bare=4)), (thin, 6.2, FLAT, dressed(m, lambda p, n: "gabriel_plain", bare=9)),
        (wings, 9.8, [(.6, 10.2), (2.8, 12.4), (5.6, 13.3)], dressed(m, lambda p, n: "gabriel_low")),
        (rest, 9.8, [(.6, 10.2), (3.0, 12.0), (6.0, 13.2)], dressed(m, lambda p, n: "gabriel_plain")), (middle, 20.0, FLAT, dressed(m, lambda p, n: None if abs(n[0]) > .8 else "gabriel"))])
    # The pavilion in the middle: columns as high as the front, a gable, and a square dome.
    for way, u in ((-1, -24.4), (1, .6)):
        F = Frame((u, M, 0), (way, 0, 0))
        w = 10.95
        holes = []
        for i in range(5):
            x = (i - 2) * 3.7
            for y, high, kind in ((.6, 5.0, "arch"), (7.2, 5.4, "arch" if way < 0 else "flat"), (14.2, 2.2, "flat")):
                holes.append(LV.opening(m, F, x, 1.75, (y, high, kind, "" if kind == "flat" else None, 1), i))
        wall(m, F, 0, box(-w, -1.5, w, 20.0), holes, .5)
        for e in (-1, 1):
            m.block(F, e * w - .3, e * w + .3, -1.5, 20.0, -2.5, 0)
        if way < 0:                                        # four columns from the ground to the gable, on the Champ-de-Mars
            m.block(F, -8.4, 8.4, -1.5, .9, 0, 2.3)
            MO.steps(m, F, -8.4, 8.4, 4.6, 2.3, -.2, .9, 5)
            order(m, F, [-7.4, -1.85, 1.85, 7.4], .9, 14.6, .62, 1.4, -8.6, 8.6, 2.6, .9)
            pediment(m, F, 0, 18.1, 8.8, 3.6, 2.2, 2.4)
        else:                                              # two orders of paired columns towards the court, and a clock
            for y, high, r, z in ((.6, 6.0, .42, 1.3), (8.4, 6.2, .38, 1.3)):
                order(m, F, [q + e for q in (-7.4, -3.7, 3.7, 7.4) for e in (-.5, .5)], y, high, r, z, -8.6, 8.6, 1.6, .6)
            m.block(F, -8.6, 8.6, -1.5, .6, 0, 2.1)
            m.block(F, -8.6, 8.6, 16.0, 17.6, 0, 1.8)
            m.ledge(F, -8.8, 8.8, 17.4, .9, 1.8, .7)
            pediment(m, F, 0, 18.3, 7.0, 3.2, 1.8, 2.0)
            MO.station_clock(m, 0, 19.7, 2.1, .9, F, STONE)
        m.ledge(F, -w - .2, w + .2, 18.6, 1.4, 0, .9)
        LV.balustrade(m, F, -w, w, 20.0, 1.2, -.1, 4.0)
    tall_roof(m, -22.6, -.9, M - 9.2, M + 9.2, 20.4, 36.2, bulge=((0, 0), (.0, .16), (.03, .17), (.08, .38), (.17, .60), (.29, .78), (.42, .90), (.52, .955), (.52, 1.0)))
    for e, n in ((-22.6, -1), (-.9, 1)):                                                        # a tall stone window with figures at the foot of the dome
        F = Frame((e, M, 0), (n, 0, 0))
        m.block(F, -2.4, 2.4, 20.0, 26.4, -2.6, .3)
        q = round_top(2.2, 4.2, 0, 21.2)
        m.relief(F, q, .3, .34, GLASS, sides=False)
        m.relief(F, q.buffer(.3).difference(q), .3, .5)
        pediment(m, F, 0, 26.4, 2.8, 1.5, .5, 2.4)
        for x in (-3.6, 3.6):
            m.statue(F, x, 20.6, -.2, 4.2)
    m.lathe((-11.8, M, 0), [(.3, 36.2), (.12, 36.8), (.09, 46.0), (0, 46.1)], 8, LV.PAINT)
    return whole


# --- Maison de la Radio ---------------------------------------------------------------------------------------------------------------------------

def offices(m, a, b, low, top, storey=3.35, pitch=1.6, sill=1.35, wall_=LV.PAINT, glass=SMOKE, fin=.16, fins=LV.PAINT, base=0.0):
    """Floors of offices: a band of wall and a band of glass for each, with thin upright ribs in front. base: a ground floor of glass, that high."""
    F, l = between(a, b)
    x = l / 2 + .01
    if base:
        m.strip(F, -x, x, [(-.8, low), (-.8, base)], glass, ends=False)
        q = F.at(np.array([[-x, base], [x, base], [x, base], [-x, base]]), np.array([0, 0, -.8, -.8]))
        m.quads([q], [-UP], wall_)
    start = base or low
    n = max(int(round((top - max(start, 0.0)) / storey)), 1)
    y = np.linspace(max(start, 0.0), top, n + 1)
    if start < 0:
        m.strip(F, -x, x, [(0, start), (0, 0.0)], wall_, ends=False)
    for y0, y1 in zip(y[:-1], y[1:]):
        m.strip(F, -x, x, [(0, y0), (0, y0 + sill)], wall_, ends=False)
        m.strip(F, -x, x, [(0, y0 + sill), (0, y1)], glass, ends=False)
    if fin:
        k = max(int(round(l / pitch)), 1)
        u = -l / 2 + (np.arange(k) + .5) * l / k
        put = lambda dx, h, z: F.at(np.column_stack([u + dx, np.full(k, h)]), np.full(k, z))
        for (xa, za), (xb, zb), n_ in (((-.05, fin), (.05, fin), F.n), ((.05, fin), (.05, 0), F.r), ((-.05, 0), (-.05, fin), -F.r)):
            m.quads(np.stack([put(xa, max(start, 0.0), za), put(xb, max(start, 0.0), zb), put(xb, top, zb), put(xa, top, za)], axis=1), np.tile(n_, (k, 1)), fins)
    m.strip(F, -x, x, [(0, top - .02), (.25, top), (.25, top + .7), (-.3, top + .7)], wall_, ends=False)


def radio(m, plans):
    """Henry Bernard, 1963: rings of offices around the studios, and a tower for the archives. Origin in the middle, x to the east, y to the north."""
    P = {int(k): g for k, g in plans.items()}
    ring = lambda r0, r1: Point(0, 0).buffer(r1, 32).difference(Point(0, 0).buffer(r0, 32))
    high, low, sector, tower, link = (P[k] for k in (309681539, 245171313, 245171315, 253237579, 253237580))
    studios = shapely.union_all([P[253237581], P[253237582]])
    centre = PA.less(Point(0, 0).buffer(24.0, 24), [tower.buffer(-.2)])
    studios, sector = PA.less(studios, [centre, tower, link]), PA.less(sector, [centre])
    metal = lambda base: lambda a, b, lo, top, n: offices(m, a, b, -3.0 if lo is None else lo, top, base=base if lo is None else 0.0)
    plain = lambda a, b, lo, top, n: blank(m, a, b, -3.0 if lo is None else lo, top, CONCRETE, .5)
    shell(m, [(high, 39.4, FLAT, metal(4.2)), (low, 26.4, FLAT, metal(4.2)), (tower, 68.0, FLAT, lambda a, b, lo, top, n: offices(m, a, b, -3.0 if lo is None else lo, top, 3.35, 2.4, 1.6, fin=.3)),
        (link, 24.6, FLAT, metal(0)), (studios, 12.8, FLAT, plain), (sector, 16.4, FLAT, plain), (centre, 26.0, FLAT, metal(0))], .12)
    # What stands on the roofs: rooms for lifts all along the rings, set back.
    core = high.buffer(-3.0)
    TW.floor(m, core, 39.3, 41.6, ALUMINIUM)
    TW.floor(m, low.buffer(-3.2), 26.3, 28.2, ALUMINIUM)
    TW.floor(m, tower.buffer(-2.4), 67.9, 70.4, ALUMINIUM)
    m.lathe((0, 0, 0), [(12.6, 26.0), (12.6, 26.6), (11.6, 27.6), (8.0, 28.6), (3.0, 29.2), (0, 29.3)], 28, PANE)
    c = tower.centroid
    m.lathe((c.x, c.y, 0), [(.5, 70.4), (.35, 78.0), (.2, 78.1), (.12, 88.0), (0, 88.0)], 8, LV.PAINT)
    # The roof of the great studio, a cushion of zinc over the southern sector.
    o = (51.0, -16.5)
    corners = np.array([(33.5, -9.0), (60.0, -2.0), (70.5, -10.0), (67.0, -30.0), (55.0, -40.5), (36.0, -24.0)])
    calm = Polygon(corners).buffer(-4).buffer(4, quad_segs=5)
    rings = [np.array(shapely.affinity.scale(calm, k, k, origin=o).exterior.coords)[:-1] for k in (1.0, .92, .8, .62, .4, .02)]
    loft(m, [(r[::-1] if shapely.LinearRing(r).is_ccw is False else r, h) for r, h in zip(rings, (16.4, 19.6, 22.0, 23.6, 24.4, 24.7))], LEAD)
    return shapely.union_all([*plans.values(), centre])


# --- Porte Maillot ----------------------------------------------------------------------------------------------------------------------------------

def congres(m, plans):
    """The Palais des Congrès by Gillet, Guibout and Maloletenkov, 1974: the back of a hall for 3,700 people, with floors that follow its bow, and the
    hotel Concorde-Lafayette beside it, 137 m. x to the east, y to the north."""
    core = plans["0000000000155454"]
    tower = plans["0000000253247800"]
    bow = Polygon([(47.0, 28.6), (47.4, 12.7), (46.7, .9), (45.3, -11.1), (42.6, -24.0), (39.7, -34.2), (35.3, -47.5), (29.6, -60.2), (22.5, -72.6), (14.0, -85.5), (0, -100.5),
        (-14.0, -88.0), (-38.0, -76.5), (-47.0, -80.0), (-83.5, -58.5), (-81.5, -47.0), (-77.0, -33.0), (-70.4, -17.0), (-56.1, 5.8), (-44.6, 19.5), (-33.9, 30.6), (-24.2, 39.4), (-13.0, 47.4), (-.4, 55.0),
        (3.0, 63.0), (12.0, 58.0), (22.0, 49.0), (35.0, 43.0), (47.0, 42.0)])
    podium = PA.less(Polygon([(-7.2, 68.7), (38.5, 120.6), (82.1, 97.1), (61.6, 29.3), (47.0, 28.6), (12.0, 56.0)]), [bow])
    core = core.intersection(bow.buffer(-.5))

    def side(a, b, lo, top, n):
        F, l = between(a, b)
        c = (a + b) / 2
        if lo is None and c[1] < -56 and l > 3:                                  # the front on the square: tall glass between blades of concrete
            slots(m, a, b, -2.0, top, .4, 21.0, 3.4, 2.7, 1.8, 5.2, CONCRETE, 1.6)
        else:
            offices(m, a, b, -2.0 if lo is None else lo, top, 4.9, 6.0, 2.5, CONCRETE, SMOKE, .35, CONCRETE)
    floors = lambda a, b, lo, top, n: offices(m, a, b, -2.0 if lo is None else lo, top, 4.2, 2.8, 1.7, CONCRETE, SMOKE, .3, CONCRETE, 5.0 if lo is None else 0.0)
    plain = lambda a, b, lo, top, n: blank(m, a, b, -2.0 if lo is None else lo, top, CONCRETE, .6)
    shell(m, [(PA.less(bow, [core]), 25.4, FLAT, side), (core, 34.4, FLAT, plain), (podium, 16.8, FLAT, floors)], .1)
    for q, y in ((box(-20, 0, -5, 14), 30.8), (box(4, -14, 18, 2), 30.8), (box(-30, -44, 4, -12), 31.8)):              # plant rooms, sunk and raised
        TW.floor(m, q.buffer(-1.0), 34.3, 36.2, ALUMINIUM)
    # The tower: two bows that meet, with blades of pale concrete from the podium to the crown.
    plan = tower.simplify(.05)
    floors_ = np.linspace(16.8, 126.4, 35)
    ring = np.array(orient(plan, 1.0).exterior.coords)
    for a, b in zip(ring[:-1], ring[1:]):
        F, l = between(a, b)
        if l < .3:
            continue
        x = l / 2 + .01
        for y0, y1 in zip(floors_[:-1], floors_[1:]):
            m.strip(F, -x, x, [(-.5, y0), (-.5, y0 + 1.25)], TW.BROWN, ends=False)
            m.strip(F, -x, x, [(-.5, y0 + 1.25), (-.5, y1)], SMOKE, ends=False)
        k = max(int(round(l / 2.6)), 1)
        for i in range(k):
            u = -l / 2 + (i + .5) * l / k
            m.block(F, u - .62, u + .62, 16.8, 129.6, -.5, .25, TRAVERTINE)
        m.block(F, -x, x, 126.4, 129.5, -.8, -.1, TW.BROWN)
    TW.floor(m, plan.buffer(-.4), 128.6, 128.8, LEAD)
    TW.floor(m, plan.buffer(-6.0), 128.7, 132.6, TW.BROWN)
    c = plan.centroid
    for y0, y1, r in ((132.6, 146.0, .8), (146.0, 158.0, .55), (158.0, 170.0, .35), (170.0, 182.0, .18)):
        m.lathe((c.x, c.y, 0), [(r, y0), (r * .8, y1)], 8, MO.SCARLET if int(y0) % 24 == 14 or y0 > 169 else TRAVERTINE)
    from monuments_centre import MIMOSA
    # Its letters, after a photo of its tenth anniversary: 1984. One stands in each gap between two blades.
    near = lambda p: int(np.argmin(np.hypot(*(ring[:-1] - p).T)))
    i, j = near((10.0, 74.4)), near((58.5, 48.2))
    way = np.roll(ring[:-1], -i, axis=0)[:(j - i) % (len(ring) - 1) + 1]
    gaps, s = [], 0.0
    for a, b in zip(way[:-1], way[1:]):
        l = np.hypot(*(b - a))
        k = max(int(round(l / 2.6)), 1)
        gaps += [s + n * l / k for n in range(k) if l >= .3]
        s += l
    board = LT.along(way, 0.0)
    last = int(np.argmin(np.abs(np.array(gaps) - s * .47 - 8.5)))                    # both lines end above the column of letters below
    for text, y, n in (("HOTEL CONCORDE", 126.75, 11), ("LA FAYETTE", 123.3, 9)):
        for x, letter in zip(gaps[last - n:], text):
            if letter != " ":
                LT.word(m, board(x), "besley", letter, 0, y, 2.3, .05, .08, LV.PAINT, fit=1.3)
    def tube(text, x, y, high, w=.42):                                               # a yellow frame with a tube of light on it
        q, F = LT.shape("jost", text, 0, y, high), board(s * .47 + x)
        m.relief(F, q.difference(q.buffer(-w)), .7, .9, MIMOSA, back=True)
        m.relief(F, q.buffer(-w * .3).difference(q.buffer(-w * .7)), .9, .93, GLOW, sides=False)
    tube("1", -14.0, 104.0, 13.0)
    tube("0", -6.5, 104.0, 13.0)
    tube("e", .8, 112.0, 6.0, .36)
    for n, letter in enumerate("ANNIVERSAIRE"):
        tube(letter, 8.5, 111.0 - n * 7.4, 5.6, .36)
    east = [(29.6, -60.2), (35.3, -47.5), (39.7, -34.2), (42.6, -24.0), (45.3, -11.1), (46.7, .9)]
    LT.bent(m, LT.along(east, .45), "jost", "PALAIS DES CONGRES", 10.75, 1.3, .3, .12, DARK, gap=.1)
    LT.bent(m, LT.along(east, .5), "besley", "SALONS CONCORDE LA FAYETTE", 20.95, 1.15, .3, .12, DARK, gap=.06)
    return shapely.union_all([bow, podium, tower])


# --- Notre-Dame d'Auteuil --------------------------------------------------------------------------------------------------------------------------------

def auteuil(m, plans):
    """Vaudremer, 1892: a plain front that grows step by step into a spire shaped like a papal crown (48 m). u to the front, on the Place d'Auteuil."""
    whole = shapely.union_all(list(plans.values()))
    M, front = -1.6, 35.4
    nave, arm = box(-23.2, M - 5.6, front, M + 5.6), box(-6.6, -14.1, 2.8, 10.7)
    apse = whole.intersection(box(-30, -10, -23.0, 10))
    high = nave.union(arm).intersection(whole)
    aisles = PA.less(whole.intersection(box(-23.0, -20, front, 20)), [high])
    forward = lambda p, n: n[0] > .8 and p[0] > front - 1.5
    shell(m, [(high, 20.8, None, dressed(m, lambda p, n: None if forward(p, n) else "auteuil_high", bare=1)), (aisles, 16.4, FLAT, dressed(m, lambda p, n: None if forward(p, n) else "auteuil")),
        (apse, 11.5, [(4.0, 14.2)], dressed(m, lambda p, n: "auteuil"))])
    tent(m, (-23.4, M), (front - .6, M), 6.0, 20.9, 24.2, SLATE)
    tent(m, (-1.9, -14.3), (-1.9, 10.9), 5.0, 20.9, 24.2, SLATE)
    m.relief(Frame((-23.2, M, 0), (-1, 0, 0)), Polygon([(-5.6, 20.7), (5.6, 20.7), (0, 24.5)]), -.5, .1)          # the gable over the choir
    for v, way in ((-14.05, -1), (10.65, 1)):                                                 # the gables of the arms
        F = Frame((-1.9, v, 0), (0, way, 0))
        q = [round_top(1.5, 7.0, x, 8.6) for x in (-1.5, 1.5)]
        for g in q:
            m.relief(F, g, -.5, -.45, GLASS, sides=False)
        wall(m, F, 0, Polygon([(-4.9, -2), (4.9, -2), (4.9, 20.9), (0, 24.5), (-4.9, 20.9)]), q, .5)
    F = Frame((front, M, 0), (1, 0, 0))
    steps_ = [(-9.7, -2.5), (9.7, -2.5), (9.7, 17.6), (5.7, 19.4), (5.7, 22.6), (3.0, 24.4), (3.0, 27.4), (-3.0, 27.4), (-3.0, 24.4), (-5.7, 22.6), (-5.7, 19.4), (-9.7, 17.6)]
    holes = []
    for e in (-1, 1):
        holes += [round_top(1.0, 6.0, e * 7.3, 7.4)] + [round_top(.65, h, e * x, 13.9) for x, h in ((6.4, 2.8), (7.3, 2.1), (8.2, 1.4))] + [round_top(.65, h, e * x, 17.6) for x, h in ((3.5, 3.0), (4.6, 2.4))]
    holes += [box(x - .32, 25.0, x + .32, 26.3) for x in (-1.2, 0, 1.2)]
    for q in holes:
        m.relief(F, q, -.6, -.55, DARK, sides=False)
        if q.bounds[1] < 24:
            m.relief(F, q.buffer(.22).difference(q).intersection(box(-9, q.bounds[1] + .4, 9, 30)), 0, .1)
    door = round_top(3.2, 6.6, 0, 1.0, 8)
    wall(m, F, 0, Polygon(steps_), [*holes, door], .6)
    eye = disc(0, 18.4, 1.15, 10)
    m.relief(F, eye.buffer(.25).difference(eye), 0, .3)
    m.relief(F, eye, 0, .06)
    m.buds(F.at([[1.0 * math.cos(a), 18.4 + 1.0 * math.sin(a)] for a in np.arange(12) * math.pi / 6], np.full(12, .1)), (.14, .14, .1))
    for x0, x1, y in ((-9.8, -5.6, 13.3), (5.6, 9.8, 13.3), (-5.6, -2.6, 13.6), (2.6, 5.6, 13.6)):
        m.ledge(F, x0, x1, y, .35, 0, .25)
    for a, b in ((steps_[2], steps_[3]), (steps_[4], steps_[5]), (steps_[8], steps_[9]), (steps_[10], steps_[11])):                 # copings on the slopes
        line = shapely.LineString([a, b]).buffer(.28, cap_style="flat")
        m.relief(F, line, -.8, .3, back=True)
    # The porch: a round arch on two columns, under a gable with an open row of little columns.
    P = F.moved(z=2.4)
    m.relief(P, box(-3.4, 7.0, 3.4, 9.8).union(Polygon([(-3.4, 9.8), (3.4, 9.8), (0, 12.6)])).difference(round_top(4.4, 7.6, 0, 1.4, 9)), -2.4, 0)
    for a, b in (((-3.7, 9.7), (0, 12.9)), ((3.7, 9.7), (0, 12.9))):
        m.relief(P, shapely.LineString([a, b]).buffer(.25, cap_style="flat"), -2.4, .35)
    for x in (-1.6, -.8, 0, .8, 1.6):
        m.relief(P, round_top(.5, 2.4 - abs(x) * .85, x, 9.0), 0, .03, DARK, sides=False)
    for e in (-1, 1):
        column(m, P.at([e * 2.75, 1.0], -.55), .36, 6.0)
        m.block(P, e * 2.75 - .6, e * 2.75 + .6, -2, 1.0, -1.2, .1)
        m.buds(P.at([e * 3.3, 10.4], -.5), (.35, .35, .6))
    m.relief(F, door.buffer(.4), -1.0, -.6, back=True)
    m.relief(F, door, -.6, -.58, DARK, sides=False)
    m.relief(F, door.intersection(box(-3, 5.2, 3, 9)), -.58, -.4)
    m.saint(F, 0, 1.0, .35, 2.4, 3)
    MO.steps(m, F, -2.6, 2.6, 4.6, 2.2, -.2, 1.0, 6)
    m.block(F, -2.1, 2.1, -2, 1.0, -1.0, 2.2)
    # The spire: a square tower, a ring of columns, the bell of stone, and a small ring again.
    for k in range(4):
        n = ((0, 1, 0), (-1, 0, 0), (0, -1, 0), (1, 0, 0))[k]
        G = Frame((front - 3.0, M, 0), n)
        if k < 3:
            m.block(G, -3.0, 3.0, 20.0, 27.4, 0, 3.0)
        m.ledge(G, -3.1, 3.1, 26.8, .9, 3.0, .45)
        for x in np.arange(-2.6, 2.7, .74):
            m.block(G, x - .12, x + .12, 26.3, 26.9, 3.0, 3.35)
    at = (front - 3.0, M, 0)
    m.lathe(at, [(4.3, 27.7), (3.4, 28.9), (3.2, 29.0)], 4, STONE, True, math.pi / 4)
    m.lathe(at, [(3.0, 28.4), (2.9, 29.5), (2.75, 29.8), (2.75, 30.2)], 24)
    m.lathe(at, [(1.5, 30.0), (1.5, 34.4)], 16, DARK)
    for a in np.arange(12) * math.pi / 6:
        m.lathe((at[0] + 2.35 * math.cos(a), at[1] + 2.35 * math.sin(a), 0), [(.38, 30.1), (.27, 30.4), (.25, 33.4), (.42, 33.9), (.42, 34.2)], 8)
    m.lathe(at, [(2.75, 34.1), (2.9, 34.5), (2.9, 35.0), (2.72, 35.2), (2.5, 36.6), (2.05, 38.4), (1.5, 40.0), (1.05, 41.2), (.95, 41.7), (.95, 42.0)], 24)
    m.lathe(at, [(.4, 41.9), (.4, 44.6)], 8, DARK)
    for a in np.arange(6) * math.pi / 3:
        m.lathe((at[0] + .75 * math.cos(a), at[1] + .75 * math.sin(a), 0), [(.2, 41.9), (.14, 42.2), (.14, 44.1), (.22, 44.5)], 6)
    m.lathe(at, [(.95, 44.4), (1.0, 44.7), (.85, 45.4), (.45, 46.8), (.12, 47.8), (0, 47.9)], 16)
    m.block(Frame(at, (1, 0, 0)), -.07, .07, 47.8, 49.0, -.07, .07)
    m.block(Frame(at, (1, 0, 0)), -.35, .35, 48.4, 48.55, -.07, .07)
    return whole


# --- The Statue of Liberty -----------------------------------------------------------------------------------------------------------------------------

def liberty(m, plans):
    """Bartholdi's statue at a fifth of its size, given by the Americans of Paris in 1889, on the point of the Île aux Cygnes. u: the way she looks, down the Seine."""
    F = Frame((0, 0, 0), (1, 0, 0))
    for r, y0, y1 in ((3.6, -4.0, .7), (2.75, .7, 1.15), (2.45, 1.15, 1.5)):
        m.block(F, -r, r, y0, y1, -r, r)
    for n in ((1, 0, 0), (0, 1, 0), (-1, 0, 0), (0, -1, 0)):
        G = Frame((0, 0, 0), n)
        for (r0, y0), (r1, y1) in (((2.2, 1.5), (1.72, 9.6)), ((1.5, 10.3), (1.42, 11.0))):
            m.quads([G.at(np.array([[-r0, y0], [r0, y0], [r1, y1], [-r1, y1]]), np.array([r0, r0, r1, r1]))], [np.array(n, float)], STONE)
        m.ledge(G, -2.25, 2.25, 1.5, .4, 2.15, .16)
        m.ledge(G, -1.8, 1.8, 9.5, .8, 1.68, .42)
        m.relief(G, box(-1.0, 3.6, 1.0, 6.4).difference(box(-.9, 3.7, .9, 6.3)), 1.92, 2.08, STONE)
        for k in range(4):                                                                       # the dates of two independences
            m.block(G, -.7 + .06 * k, .7 - .06 * k, 5.7 - .5 * k, 5.84 - .5 * k, 1.9, 2.0, BRONZE)
    m.block(F, -1.8, 1.8, 10.25, 10.3, -1.8, 1.8)
    m.block(F, -1.42, 1.42, 10.9, 11.0, -1.42, 1.42)
    figures.put(m, F, "liberty", 0, 11.0, 0, 11.5 * figures.TALL / 2.36, VERDIGRIS)                # from her feet to the tip of the torch
    return box(-3.6, -3.6, 3.6, 3.6)


# --- Where they stand -----------------------------------------------------------------------------------------------------------------------------

# Place (Lambert 93), direction of u in degrees, height of the ground, numbers of the buildings in the survey.
PLACES = {
    "chaillot": (647772.7, 6862717.7, -45.3, 60.0, ("0000000245168716", "0000000245168717", "0000000253247090", "0000000253247092")),
    "grand_palais": (649569.36, 6863121.16, -5.0, 32.0, ("0000000245172546", "0000000245172471", "0000000245172547")),
    "petit_palais": (649716.75, 6863108.75, 174.5, 32.0, ("0000000245171551",)),
    "orsay": (650596.7, 6862426.7, 65.93, 33.9, ("0000000241935505", "0000000241935507")),
    "ecole": (648900.0, 6861620.0, -45.0, 36.1, ("0000000241924833", "0000000241924834", "0000000241924835")),
    "radio": (647038.1, 6861631.5, 0.0, 33.0, tuple("0000000%d" % k for k in (309681539, 245171313, 245171315, 253237579, 253237580, 253237581, 253237582, 253237583))),
    "congres": (647470.0, 6864630.0, 0.0, 37.0, ("0000000000155454", "0000000253247796", "0000000253247800")),
    "auteuil": (646397.0, 6861035.5, 147.0, 40.0, ("0000000245161143",)),
    "liberty": (647142.2, 6861350.2, -115.0, 28.6, ())}


def build(name, homes, survey, part=0):
    return PA.placed(PLACES[name], globals()[name], homes, survey, part)
