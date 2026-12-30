"""Fronts on the Avenue des Champs-Élysées as they were in 1984, for bake.py: the Claridge, the Lido, the drugstore at the Étoile and the car maker's showroom.

They wear their names of that year (`lettering.py`). Ground plans and heights come from the register and the laser scan, the fronts from photos; the drugstore is that of 1975, without the
spirals of glass of 2004. Local coordinates (m): u points to the avenue, v to the left of whoever comes out of the door, z up.
"""
import numpy as np
import shapely
from shapely.geometry import LineString, Point, Polygon, box

import famous_cafes as FC
import fronts as FR
import lettering as LT
import mansions as HM
import monuments_trades as TR
from churches import GOLD, SLATE, between, column, pediment
from fronts import GLOW, NEON, front, slab, steep
from louvre import PAINT, balustrade
from mansions import COURT, FLAT, PLAIN, block, chimneys, mansard, whole_of
from monuments import SCARLET
from monuments_west import PANE, shell
from notre_dame import DARK, GLASS, IRON, LEAD, STONE, WOOD
from towers import ALUMINIUM, BROWN, SMOKE

USES = (FC, FR, HM, TR, LT)

CLARIDGE = dict(pitch=4.6, rows=[dict(y=.05, high=4.4, wide=3.3, top="arch", fill="iron", deep=.6), dict(y=6.0, high=2.0, wide=1.7), dict(y=9.4, high=2.4, wide=1.45, crown="mask", rail=1), dict(y=12.8, high=2.2, wide=1.4, rail=1),
    dict(y=16.0, high=2.5, wide=1.4, rail=2, out=.6), dict(y=19.6, high=2.2, wide=1.4, rail=1)], ledges=[(5.0, .35, .45), (8.6, .5, .7), (15.4, .4, .75), (22.9, .6, .7)], order=[(16.0, 22.5, .46, .32, "rounds")],
    rough=[(.3, 4.9, .5)], rail=.95, dormers=dict(kind="round", y=.7, wide=1.4, high=2.0, z=-1.2))


def claridge(m, plans, site):
    """A grand hotel of 1912: arches below, balconies on carved brackets, columns under the roof, and a gable before a round roof of slate."""
    whole = whole_of(plans)
    block(m, whole, site, lambda p, n, l: CLARIDGE if n[0] > .7 and p[0] > -2 else COURT, 23.5, [(1.0, 23.8), (2.6, 28.4), (6.5, 30.2)], [(box(-6.5, -4.8, 1.0, 9.2), 25.6, None, None)])
    F, l = between((.38, -4.8), (.32, 9.2))
    pediment(m, F, 0, 25.6, 7.2, 3.1, -.2, .5)
    for x in np.linspace(-4.6, 4.6, 13):                                                                    # the carving in it
        h = 2.5 * (1 - abs(x) / 6.6)
        m.buds(F.at([x, 26.1 + h * .3], .1), (.42, .2, .3 + h * .16), STONE)
    steep(m, box(-6.5, -4.6, .0, 9.0), 25.7, 32.6, 2.6, .8, bulge=((0, 0), (.08, .35), (.32, .7), (1, 1)))
    LT.word(m, F, "jost", "CLARIDGE", 0, 23.6, 1.25, .55, .22, PAINT, gap=.16, back=True)                      # it closed as a hotel in 1977 and kept its letters
    G, w = between((.35, -11.2), (.35, 15.6))
    TR.canopy(m, box(.4, -8.2, 3.9, 12.6), 4.75, .3)
    for v in np.arange(-7.4, 12.4, 3.2):
        H, _ = between((.4, v), (3.7, v))
        m.relief(H, Polygon([(-1.6, 3.2), (-1.5, 3.2), (1.4, 4.75), (-1.6, 4.75)]).difference(Polygon([(-1.5, 3.6), (.7, 4.68), (-1.5, 4.68)])), -.04, .04, IRON, back=True)
    chimneys(m, [(-9, -13, (1, 0), 3), (-9, 17, (1, 0), 3)], 28, 33)
    return whole


def lido(m, plans, site):
    """Seven storeys of pointed bays, glass above and stone below, that stand like the scales of a fir cone (1975); a dark foyer with a lit canopy."""
    whole = whole_of(plans)
    block(m, whole, site, lambda p, n, l: PLAIN if n[0] > .7 else COURT, 27.6, FLAT)
    F, l = between((.02, -20.98), (-.06, -10.24))
    cells, storey = 4, 3.02
    for k in range(7):
        y0 = 6.4 + k * storey
        for i in range(cells + k % 2):
            x0, x1 = max(-l / 2, -l / 2 + (i - .5 * (k % 2)) * l / cells), min(l / 2, -l / 2 + (i + 1 - .5 * (k % 2)) * l / cells)
            tip = (x0 + x1) / 2 if x1 - x0 > 2 else (x1 if x0 < -l / 2 + .1 else x0)
            for y, high, finish in ((y0, 1.35, STONE), (y0 + 1.35, storey - 1.35, SMOKE)):
                out = .95 if finish == STONE else .8
                for a, b, za, zb in ((x0, tip, .05, out), (tip, x1, out, .05)):
                    if b - a < .1:
                        continue
                    q = F.at([[a, y], [b, y], [b, y + high], [a, y + high]], np.array([za, zb, zb, za]))
                    n = np.cross(q[1] - q[0], q[2] - q[0])
                    m.quads(q[None], (n / np.linalg.norm(n))[None], finish)
                if finish == STONE:
                    t = F.at([[x0, y + high], [tip, y + high], [x1, y + high]], np.array([.05, out, .05]))
                    m.add([t], [np.tile([0, 0, 1.0], (3, 1))], STONE)
                    m.add([t[::-1] - [0, 0, high]], [np.tile([0, 0, -1.0], (3, 1))], STONE)
    FC.glazed(m, (.1, -20.9), (.04, -10.3), 3.9, BROWN, foot=.2, pitch=1.75, band=.5, door=(-2.6, 0, 2.6))
    TR.canopy(m, box(.1, -20.9, 2.3, -10.3), 4.0, .75, SCARLET, GLOW)
    G, w = between((2.3, -20.9), (2.3, -10.3))
    for x in np.arange(-w / 2 + .25, w / 2, .5):                                                           # a chain of bulbs
        for y in (3.98, 4.68):
            m.buds(G.at([x, y], .05), (.07, .07, .07), GLOW)
    m.relief(F, box(-l / 2, 4.9, l / 2, 6.4), .05, .12, DARK)
    LT.word(m, F, "jost", "LIDO", 0, 5.08, 1.15, .12, .08, NEON, gap=.45)
    LT.word(m, G, "jost", "LIDO DE PARIS", 0, 4.2, .34, 0, .03, PAINT, gap=.2)
    return whole


def curtain(m, a, b, over, top, foot=4.4, pair=6.8, storey=3.1, piers=True):
    """Mirrored glass between pairs of stone piers."""
    F, l = between(a, b)
    low = foot if over is None else over
    m.relief(F, box(-l / 2, low, l / 2, top), -.2, 0, SMOKE)
    n = max(int(round(l / 1.6)), 1)
    lines = [(-l / 2 + i * l / n - .03, low, -l / 2 + i * l / n + .03, top) for i in range(n + 1)] + [(-l / 2, y - .1, l / 2, y + .1) for y in np.arange(low + storey, top - .5, storey)]
    FR.flat_quads(m, F, lines, .03, ALUMINIUM)
    if piers and l > 4:
        k = max(int(round(l / pair)), 1)
        for i in range(k + 1):
            for e in (-.62, .62):
                x = -l / 2 + i * l / k + e
                if abs(x) < l / 2 - .1:
                    m.block(F, x - .26, x + .26, low, top, 0, .5, STONE)
    m.block(F, -l / 2, l / 2, top - .5, top, 0, .55, STONE)


def drugstore(m, plans, site):
    """The advertising agency's house of 1975 at the Étoile: mirrored glass, two storeys that stand back with trees on their terraces, a long canopy over the shops."""
    whole = whole_of(plans, .5)
    whole = shapely.union_all([Polygon(g.exterior) for g in shapely.get_parts(whole)])
    parts = [(whole, 19.4, FLAT), (whole.buffer(-3.2, join_style="mitre"), 22.9, FLAT), (whole.buffer(-6.4, join_style="mitre"), 26.6, FLAT), (box(-30.5, -26, -13, -7), 29.8, FLAT)]
    for k, (shape, top, roof) in enumerate(parts):
        inner = parts[k + 1][0] if k + 1 < len(parts) else None
        slab(m, shape.difference(inner) if inner is not None else shape, top, LEAD)
        for g in shapely.get_parts(shape):
            c = np.array(shapely.geometry.polygon.orient(g, 1.0).exterior.coords)
            for a, b in zip(c[:-1], c[1:]):
                for p, q, taken in site.runs(a, b, np.array([(b - a)[1], -(b - a)[0]]) / max(np.hypot(*(b - a)), .01)) if k == 0 else [(a, b, False)]:
                    if np.hypot(*(q - p)) < .3:
                        continue
                    if taken:
                        front(m, p, q, PLAIN, top)
                    elif k == 3:
                        front(m, p, q, PLAIN, top, 26.5)
                    else:
                        curtain(m, p, q, None if k == 0 else parts[k - 1][1], top, storey=3.0 if k == 0 else 3.4, piers=k == 0)
                        if k == 0:
                            FC.glazed(m, p, q, 3.6, IRON, foot=.25, pitch=2.0, band=.3)
                            m.relief(between(p, q)[0], box(-np.hypot(*(q - p)) / 2, 3.6, np.hypot(*(q - p)) / 2, 4.4), -.1, .02, BROWN)
    TR.canopy(m, whole.buffer(1.9, join_style="mitre").difference(whole.buffer(-.05)).difference(site.near.buffer(.4)), 3.55, .55, BROWN, GLOW)
    q = whole.buffer(1.9, join_style="mitre").simplify(.3)
    edge = np.array(shapely.geometry.polygon.orient(q, 1.0).exterior.coords)
    for a, b in zip(edge[:-1], edge[1:]):
        F, l = between(a, b)
        n = int(l / 17)
        for i in range(n):
            x = -l / 2 + (i + .5) * l / n
            if site.near.distance(Point(F.at([x, 0], 1.0)[:2])) > 3:
                LT.word(m, F, "archivo", "DRUGSTORE" if i % 2 == 0 else "PUBLICIS", x, 3.58, .42, .0, .025, PAINT, gap=.08, sides=False)
    rng = np.random.default_rng(5)
    for shape, y in ((whole.buffer(-1.0), 19.4), (whole.buffer(-4.2), 22.9)):                                # boxes of green on the terraces
        for t in np.arange(0, shape.exterior.length, 1.9):
            q = shape.exterior.interpolate(t)
            if rng.random() < .8:
                m.buds([[q.x, q.y, y + .35]], (.6, .6, rng.uniform(.5, 1.3)), FC.VINE)
    return whole


def citroen(m, plans, site):
    """A white frame, five storeys high, around one sheet of glass, with the cars behind it."""
    whole = whole_of(plans)
    block(m, whole, site, lambda p, n, l: PLAIN if n[0] > .7 else COURT, 26.6, FLAT)
    F, l = between((.89, -5.50), (.75, 6.22))
    x = l / 2 - .9
    m.relief(F, box(-l / 2, -1, l / 2, 26.6).difference(box(-x, .1, x, 24.6)), 0, .6, PAINT)
    m.relief(F, box(-x, -.5, x, 24.6), .05, .07, SMOKE, sides=False)
    FR.flat_quads(m, F, [(-x + k * x / 4 - .04, .1, -x + k * x / 4 + .04, 24.6) for k in range(9)] + [(-x, y - .04, x, y + .04) for y in np.arange(4.4, 24, 1.68)], .1, PAINT)
    for y in (4.4, 9.4, 14.5, 19.5):                                                                        # the floors end behind the glass
        m.block(F, -x, x, y - .28, y, .07, .16, PAINT)
    m.block(F, -x, x, 3.5, 4.3, .1, .75, SCARLET)
    LT.word(m, F, "archivo", "CITROËN", 0, 3.64, .46, .75, .05, PAINT, gap=.12)
    for e in (-.9, .9):
        m.relief(F, box(e - .8, 0, e + .8, 2.5).difference(box(e - .72, .1, e + .72, 2.42)), .07, .16, PAINT)
    return whole


#       place, direction of u, height of its ground, ids of the houses it replaces
PLACES = {
    "claridge": (648993.0, 6863676.0, -117.0, 39.35, ("0000000245167139",)), "lido": (648724.0, 6863808.0, -117.0, 47.35, ("0000000245167128",)),
    "drugstore": (648435.0, 6863868.0, 63.0, 55.3, ("0000000245167039", "0000000245167377")), "citroen": (649218.0, 6863565.0, -117.0, 35.6, ("0000000245171723",))}


def build(name, homes, survey, part=None):
    return HM.sited(PLACES[name], globals()[name], homes, survey, part)
