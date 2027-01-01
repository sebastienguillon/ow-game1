"""Street furniture for bake.py: lamps, traffic lights, benches, advertising columns, newsstands, the booksellers'
boxes on the quays, street name plates. Models and places.

Models are drawn with the tools of notre_dame.py: x to the right, y up, z towards the viewer.
"""
import math
import os
import re

import numpy as np
import shapely
from scipy.spatial import cKDTree
from shapely import STRtree
from shapely.geometry import LineString, Point, box

import cafes as CF
import crossings
import fire_stations as FS
import ground as G
import metro_ironwork as MI
import notre_dame as ND
import overpasses
import parks as PK
import ring
import ring_edges
import terrain as T

GREEN, IRON, LAMP, SLATS, RED, AMBER, GO, BLACK, PAPER_A, PAPER_B, PAPER_C, PLATE, WHITE, CANE, BRONZE, OWN, BEER, SOIL, TOMB, STELE, ZINC = range(21)
PAINTED, LAMPGLASS, SIGNAL, ENAMEL = 3, 11, 12, 13        # styles of paris.gdshader
FINISH = {          # colour, roughness or number, style
    GREEN: ((.010, .034, .021), .38, PAINTED), IRON: ((.016, .021, .019), .42, PAINTED), LAMP: ((.55, .53, .47), .2, LAMPGLASS), SLATS: ((.016, .055, .030), .5, PAINTED),
    RED: ((.10, .01, .01), 0, SIGNAL), AMBER: ((.10, .05, .005), 1, SIGNAL), GO: ((.005, .07, .03), 2, SIGNAL), BLACK: ((.01, .01, .01), .5, PAINTED),
    PAPER_A: ((.42, .33, .16), .8, PAINTED), PAPER_B: ((.36, .05, .035), .8, PAINTED), PAPER_C: ((.05, .12, .26), .8, PAINTED), PLATE: ((.012, .035, .16), 0, ENAMEL),
    WHITE: ((.45, .44, .41), .7, PAINTED), CANE: ((.30, .19, .075), .7, PAINTED), BRONZE: ((.012, .045, .03), .45, PAINTED), OWN: ((1 / 3, 1 / 3, 1 / 3), .7, PAINTED),
    BEER: ((.40, .17, .01), .15, PAINTED), SOIL: ((.03, .02, .012), .95, PAINTED),
    TOMB: ((1 / 9, 1 / 9, 1 / 9), 5, 0), STELE: ((.52 / 3, .50 / 3, .45 / 3), 0, 0), ZINC: ((.30, .31, .32), .5, PAINTED), **MI.FINISH}               # granite and limestone of paris.gdshader
KINDS = ("lantern", "mast", "wall_lamp", "signal", "bench", "morris", "kiosk", "books", "books_shut", "plate", "cafe", "wallace", "planter", "menu", "candelabra", "graves", "graves_b", "graves_c", "flowers", "shrub", "highway", *MI.KINDS)
F = ND.Frame((0, 0, 0), (0, -1, 0))
STOPS = {"lantern": .23, "mast": .23, "bench": .45, "morris": .55, "wallace": .55, "kiosk": 1.5}          # half as wide as what stops a car there
QUAYS = ("Quai de la Tournelle", "Quai de Montebello", "Quai Saint-Michel", "Quai des Grands Augustins", "Quai de Conti", "Quai de Gesvres", "Quai de l'Hôtel de Ville", "Quai de la Mégisserie",
    "Quai Malaquais", "Quai Voltaire", "Quai du Louvre")
HEAD = {"lantern": (0.0, 3.85, 0.0, .85), "mast": (0.0, 7.75, 1.75, 2.4), "wall_lamp": (0.0, 4.25, .95, .75), "candelabra": (0.0, 3.4, .7, 1.2), "highway": (0.0, 9.68, 2.1, 3.4), "dervaux_mast": (0.0, 3.92, 0.0, .7), "osne_mast": (0.0, 3.72, 0.0, .7), "cafe_light": (0.0, 2.2, 0.0, .8)}      # where the light comes from, and how strong


# --- Models ---------------------------------------------------------------------------------------

def lantern_head(m, at, hang=False):
    at = np.array(at, float)
    t = np.pi / 4
    m.lathe(at, [(.05, -.06), (.13, 0)], 4, IRON, True, t)
    m.lathe(at, [(.135, 0), (.225, .46)], 4, LAMP, True, t)
    m.lathe(at, [(.27, .45), (.27, .49), (.14, .62), (.14, .68), (.17, .70), (.03, .80), (.03, .84), (.045, .88), (0, .94)], 4, IRON, True, t)
    for a in t + np.arange(4) * np.pi / 2:
        d = np.array([np.cos(a), np.sin(a), 0])
        s = np.array([-d[1], d[0], 0]) * .012
        p, q = at + d * .14, at + d * .23 + ND.UP * .46
        m.quads([[p - s, p + s, q + s, q - s]], [d], IRON)


def lantern(m):
    m.lathe((0, 0, 0), [(.20, -.3), (.20, .10), (.16, .14), (.14, .55), (.17, .60), (.17, .66), (.09, .78), (.075, 1.0)], 8, IRON, True)
    m.lathe((0, 0, 0), [(.062, 1.0), (.048, 2.95), (.075, 3.0), (.075, 3.06), (.04, 3.10), (.035, 3.36), (.06, 3.45)], 8, IRON)
    m.relief(F, LineString([(-.30, 3.02), (.30, 3.02)]).buffer(.014, cap_style="flat", quad_segs=1), -.014, .014, IRON, back=True)
    lantern_head(m, (0, 0, 3.5))


def mast(m):
    m.lathe((0, 0, 0), [(.24, -.3), (.24, .12), (.19, .18), (.17, .95), (.21, 1.02), (.21, 1.10), (.12, 1.28), (.10, 1.6)], 8, IRON, True)
    m.lathe((0, 0, 0), [(.095, 1.6), (.06, 7.2)], 8, IRON)
    S = F.cut(0)
    a = np.linspace(np.pi, .15, 9)
    curve = [(0, 7.0)] + [(.88 + .88 * np.cos(t), 7.6 + .85 * np.sin(t)) for t in a]
    m.relief(S, LineString(curve).buffer(.034, quad_segs=1), -.03, .03, IRON, back=True)
    curl = [(.10 + .28 * np.cos(t) * (1 - t / 9), 7.35 + .28 * np.sin(t) * (1 - t / 9)) for t in np.linspace(0, 6, 12)]
    m.relief(S, LineString(curl).buffer(.018, quad_segs=1), -.018, .018, IRON, back=True)
    at = np.array([0, -1.75, 7.70])
    m.lathe(at, [(.20, -.10), (.23, .06)], 8, LAMP)
    m.lathe(at, [(.26, .04), (.25, .10), (.14, .30), (.06, .36), (.05, .5)], 8, IRON)


def highway(m):
    """In the middle of the ring road, always two of them back to back."""
    m.lathe((0, 0, 0), [(.13, -.3), (.13, .9), (.10, 1.0), (.055, 9.3)], 8, ZINC, True)
    curve = [(2.1 * np.sin(t), 9.2 + .62 * (1 - np.cos(t))) for t in np.linspace(0, np.pi / 2, 7)]
    m.relief(F.cut(0), LineString(curve).buffer(.035, cap_style="flat", quad_segs=1), -.035, .035, ZINC, back=True)
    m.block(F, -.15, .15, 9.74, 9.88, 1.72, 2.5, ZINC)
    m.block(F, -.12, .12, 9.68, 9.74, 1.80, 2.4, LAMP)


def candelabra(m):
    """On the parapet of the Pont Alexandre III (.98 m above the sidewalk): bronze, with three globes on arms around a larger one."""
    globe = lambda at, r: m.lathe(at, [(r * .45, -r * .92), (r * .87, -r * .5), (r, 0), (r * .87, r * .5), (r * .45, r * .9), (0, r)], 10, LAMP)
    m.lathe((0, 0, 0), [(.33, .93), (.33, 1.06), (.25, 1.10), (.22, 1.42), (.29, 1.46), (.29, 1.52)], 4, BRONZE, True, np.pi / 4)
    m.lathe((0, 0, 0), [(.20, 1.52), (.13, 1.60), (.17, 1.74), (.19, 1.86), (.10, 1.98), (.065, 2.04), (.05, 2.62), (.10, 2.68), (.12, 2.78), (.05, 2.84), (.045, 3.12), (.13, 3.20), (.15, 3.26)], 10, BRONZE)
    globe((0, 0, 3.44), .21)
    m.lathe((0, 0, 0), [(.05, 3.64), (.07, 3.68), (0, 3.80)], 6, BRONZE)
    for a in np.arange(3) * np.pi * 2 / 3 + np.pi / 2:
        G = ND.Frame((0, 0, 0), (-np.sin(a), np.cos(a), 0))                                  # its board holds the arm
        curl = [(.04, 2.50), (.20, 2.36), (.38, 2.38), (.47, 2.52), (.46, 2.66)]
        m.relief(G, LineString(curl).buffer(.026, quad_segs=1), -.026, .026, BRONZE, back=True)
        m.relief(G, LineString([(.05, 2.72), (.16, 2.78), (.27, 2.70), (.24, 2.58), (.17, 2.62)]).buffer(.016, quad_segs=1), -.016, .016, BRONZE, back=True)
        at = G.at([[.46, 0]], 0)[0]
        m.lathe(at, [(.03, 2.60), (.10, 2.68), (.115, 2.73)], 8, BRONZE)
        globe(at + ND.UP * 2.87, .155)
        m.lathe(at, [(.04, 3.02), (.05, 3.05), (0, 3.13)], 6, BRONZE)


def wall_lamp(m):
    S = F.cut(0)
    m.relief(F, box(-.06, 3.6, .06, 4.75), 0, .04, IRON)
    m.relief(S, LineString([(0, 4.62), (.95, 4.62)]).buffer(.02, cap_style="square", quad_segs=1), -.018, .018, IRON, back=True)
    curl = [(.05 + .75 * u, 3.75 + .80 * u ** .6) for u in np.linspace(0, 1, 9)]
    m.relief(S, LineString(curl).buffer(.015, quad_segs=1), -.014, .014, IRON, back=True)
    m.relief(S, Point(.33, 4.36).buffer(.15, quad_segs=4).difference(Point(.33, 4.36).buffer(.125, quad_segs=4)), -.012, .012, IRON, back=True)
    m.lathe((0, -.95, 0), [(.012, 4.5), (.012, 4.62)], 4, IRON)
    lantern_head(m, (0, -.95, 3.72))


def signal(m):
    m.lathe((0, 0, 0), [(.11, -.2), (.11, .25), (.05, .32), (.045, 3.3), (0, 3.33)], 8, GREEN)
    f = F.moved(z=.05)
    m.block(f, -.14, .14, 2.38, 3.22, -.02, .13, GREEN)
    for y, lens in ((3.06, RED), (2.80, AMBER), (2.54, GO)):
        m.relief(f, Point(0, y).buffer(.092, quad_segs=3), .13, .137, lens, sides=False)
        visor = Point(0, y).buffer(.112, quad_segs=3).difference(Point(0, y).buffer(.098, quad_segs=3)).intersection(box(-.2, y - .03, .2, y + .2))
        m.relief(f, visor, .13, .25, BLACK)
    # The small one at the height of the driver's eyes.
    m.block(f, -.055, .055, 1.36, 1.72, -.01, .07, GREEN)
    for y, lens in ((1.65, RED), (1.54, AMBER), (1.43, GO)):
        m.relief(f, Point(0, y).buffer(.036, quad_segs=2), .07, .075, lens, sides=False)


def bench(m):
    S = lambda x: F.cut(x)
    end = shapely.union_all([LineString([(-.42, 0), (-.30, .42), (.30, .42), (.42, 0)]).buffer(.025, quad_segs=1), LineString([(0, .42), (0, .88)]).buffer(.03, quad_segs=1), LineString([(-.32, .15), (.32, .15)]).buffer(.018, quad_segs=1)])
    for x in (-.98, 0, .98):
        m.relief(S(x), end, -.025, .025, GREEN, back=True)
    for s in (-1, 1):
        for k in range(3):
            z = s * (.12 + k * .12)
            m.block(F, -1.15, 1.15, .435, .47, z - .05, z + .05, SLATS)
            m.quads([F.at([[-1.15, .47], [1.15, .47], [1.15, .47], [-1.15, .47]], [z + .05, z + .05, z - .05, z - .05])], [ND.UP], SLATS)
        for y in (.62, .78):
            m.relief(F, box(-1.15, y, 1.15, y + .10), -.045, .045, SLATS, back=True)
    m.block(F, -1.15, 1.15, .88, .90, -.045, .045, SLATS)


def dome(m, r, y, high, finish, sides=12):
    m.lathe((0, 0, 0), [(r * 1.02, y), (r * 1.18, y + .06), (r * 1.18, y + .16), (r * 1.05, y + .20), (r * 1.0, y + .20 + high * .25), (r * .80, y + .20 + high * .55), (r * .42, y + .2 + high * .8),
        (r * .12, y + .2 + high * .92), (.05, y + .2 + high), (.05, y + .3 + high), (.09, y + .38 + high), (0, y + .55 + high)], sides, finish)


def morris(m):
    m.lathe((0, 0, 0), [(.78, -.2), (.78, .12), (.72, .18), (.70, .42), (.64, .5), (.64, 3.2), (.70, 3.3)], 16, GREEN)
    rng = np.random.default_rng(3)
    for k in range(8):
        a = np.linspace(k * np.pi / 4 + .05, (k + 1) * np.pi / 4 - .05, 4)
        y0 = .62
        while y0 < 2.7:
            y1 = min(y0 + rng.uniform(.9, 1.5), 3.12)
            f = int(rng.choice([PAPER_A, PAPER_B, PAPER_C, WHITE]))
            g = int(rng.choice([PAPER_A, PAPER_B, BLACK, WHITE]))
            for lo, hi, r, fin in ((y0, y1, .652, f), (y0 + (y1 - y0) * .12, y0 + (y1 - y0) * .55, .657, g), (y0 + (y1 - y0) * .70, y0 + (y1 - y0) * .84, .657, BLACK)):
                q = []
                n = []
                aa = a if r < .655 else np.linspace(a[0] + .09, a[-1] - .09, 4)
                for u, v in zip(aa[:-1], aa[1:]):
                    q.append([(r * np.cos(u), r * np.sin(u), lo), (r * np.cos(v), r * np.sin(v), lo), (r * np.cos(v), r * np.sin(v), hi), (r * np.cos(u), r * np.sin(u), hi)])
                    n.append([np.cos((u + v) / 2), np.sin((u + v) / 2), 0])
                m.quads(q, n, fin)
            y0 = y1 + .04
    dome(m, .70, 3.3, .95, GREEN, 16)
    for a in np.arange(8) * np.pi / 4:
        m.buds(np.array([.86 * np.cos(a), .86 * np.sin(a), 3.44]), (.07, .07, .11), GREEN)


def kiosk(m):
    t = np.pi / 8
    m.lathe((0, 0, 0), [(1.45, -.2), (1.45, .15), (1.35, .2), (1.35, 2.35)], 8, GREEN, True, t)
    dome(m, 1.42, 2.35, .95, GREEN, 8)
    rng = np.random.default_rng(11)
    inner = 1.35 * np.cos(np.pi / 8)
    for k in (-1, 0, 1):
        a = -np.pi / 2 + k * np.pi / 4
        f = ND.Frame((0, 0, 0), (np.cos(a), np.sin(a), 0))
        m.block(f, -.50, .50, .95 if k == 0 else .35, 2.05, inner - .05, inner + .01, BLACK)
        for i in range(4):
            for j in range(5):
                y = .40 + j * .33
                if k == 0 and .9 < y < 1.9 and 0 < i < 3:
                    continue
                x = -.46 + i * .235
                m.block(f, x, x + .20, y, y + .28, inner, inner + .03 + .02 * (j % 2), int(rng.choice([PAPER_A, PAPER_B, PAPER_C, WHITE, WHITE])))
        m.strip(f, -.55, .55, [(inner, 2.32), (inner + .75, 2.02), (inner + .75, 2.06), (inner, 2.36)], GREEN)
        m.strip(f, -.55, .55, [(inner + .75, 2.06), (inner, 2.36), (inner - .02, 2.37)], GREEN)


def books(m, open_=True):
    """A bookseller's box: it stands on the parapet, y = 0 is its top."""
    w = 1.0
    m.block(F, -w, w, .02, .42, -.34, .40, GREEN)
    m.relief(ND.Frame((0, 0, 0), (0, 1, 0)), box(-w, .02, w, .42), .30, .34, GREEN)
    for x in (-w, w):
        S = ND.Frame((x, 0, 0), (np.sign(x), 0, 0))
        m.relief(S, box(-.40, .02, .34, .42) if x < 0 else box(-.40, .02, .34, .42), -.02, .005, GREEN)
    for x in (-.75, .75):
        m.block(F, x - .03, x + .03, -.55, .02, .30, .36, IRON)
    if not open_:
        m.strip(F, -w - .03, w + .03, [(.43, .40), (.43, .45), (-.36, .60), (-.37, .56)], GREEN)
        m.strip(F, -w - .03, w + .03, [(.43, .45), (-.36, .60)], GREEN)
        return
    m.strip(F, -w - .03, w + .03, [(-.30, .42), (-.62, 1.22), (-.66, 1.20), (-.36, .42)], GREEN)
    back = ND.Frame(F.at([0, .42], -.30), F.n)
    rng = np.random.default_rng(5)
    x = -w + .05
    while x < w - .06:
        t = rng.uniform(.018, .045)
        h = rng.uniform(.20, .27)
        c = int(rng.choice([PAPER_A, PAPER_B, PAPER_C, WHITE, BLACK, CANE, SLATS]))
        m.block(F, x, x + t, .42, .42 + h, .04, .22, c)
        m.quads([F.at([[x, .42 + h], [x + t, .42 + h], [x + t, .42 + h], [x, .42 + h]], [.22, .22, .04, .04])], [ND.UP], WHITE)
        x += t + .003
    for k in range(7):
        x = -w + .10 + k * .27
        c = int(rng.choice([PAPER_A, WHITE, PAPER_C, WHITE, PAPER_B]))
        m.quads([F.at([[x, .55], [x + .21, .55], [x + .21, .86], [x, .86]], [-.30, -.30, -.42, -.42])], [F.n], c)
        m.quads([F.at([[x + .03, .60], [x + .18, .60], [x + .18, .78], [x + .03, .78]], [-.305, -.305, -.375, -.375])], [F.n], int(rng.choice([BLACK, PAPER_B, PAPER_C])))


def bistro_chair(m, x, y, way):
    """A woven chair of a café, its seat in the colour of the house."""
    f = ND.Frame((x, y, 0), way)
    for side in (-1, 1):
        leg = ND.Frame(f.at([side * .17, 0], 0.0), f.r * side)
        shape = [LineString([(side * -.17, 0), (side * -.15, .44)]).buffer(.012, cap_style="flat", quad_segs=1),       # x runs to the back on one side, to the front on the other
            LineString([(side * .19, 0), (side * .17, .44), (side * .23, .84)]).buffer(.012, cap_style="flat", quad_segs=1)]
        m.relief(leg, shapely.union_all(shape), -.012, .012, CANE, back=True)
    m.lathe((x, y, 0), [(.0, .415), (.20, .42), (.215, .44), (.205, .455)], 10, CANE)
    m.lathe((x, y, 0), [(.205, .455), (.0, .462)], 10, OWN)
    # The back bends around whoever sits there.
    u = np.linspace(-1, 1, 5)
    for lo, hi, finish, wide in ((.58, .82, OWN, .185), (.82, .86, CANE, .20), (.555, .58, CANE, .19)):
        for k in range(4):
            q = [f.at([wide * u[i], y_], -.225 + .05 * u[i] ** 2 - (y_ - .5) * .10) for i, y_ in ((k, lo), (k + 1, lo), (k + 1, hi), (k, hi))]
            n = np.cross(np.array(q[1]) - q[0], np.array(q[3]) - q[0])
            n /= np.linalg.norm(n)
            m.quads([q], [n], finish)
            m.quads([[c - f.n * math.copysign(.012, n @ f.n) for c in q[::-1]]], [-n], finish)      # all moved the same way: no gaps


def cafe(m):
    """A round table with two chairs side by side that look at the street, as in all of Paris. SEAT in cafes.py knows where."""
    beside, behind, turn = CF.SEAT
    at = (0, -.36, 0)
    m.lathe(at, [(.20, 0), (.18, .03), (.03, .06), (.025, .70)], 8, BLACK)
    m.lathe(at, [(.0, .69), (.29, .70), (.30, .715), (.29, .73), (.0, .732)], 14, WHITE)
    for s in (-1, 1):
        way = np.array([-s * turn, -1, 0]) / math.hypot(turn, 1)
        bistro_chair(m, s * beside, behind, way)
    # Coffee, a beer, an ashtray.
    m.lathe((-.13, -.27, .732), [(.0, .004), (.068, .012)], 8, WHITE)
    m.lathe((-.13, -.27, .732), [(.022, .012), (.036, .062), (.031, .062), (.026, .05), (.0, .05)], 8, WHITE)
    m.lathe((.12, -.25, .732), [(.026, 0), (.036, .11), (.036, .112)], 8, BEER)
    m.lathe((.12, -.25, .732), [(.037, .11), (.038, .135), (.0, .138)], 8, WHITE)
    m.lathe((.02, -.46, .732), [(.05, 0), (.055, .025), (.04, .025), (.035, .01), (.0, .01)], 8, PAPER_B)


def planter(m):
    """A box for a small hedge at the end of a terrace. Its long side looks at the tables."""
    for f in (F, ND.Frame((0, 0, 0), (0, 1, 0))):       # seen from both sides
        m.block(f, -.48, .48, .03, .42, -.16, .16, GREEN)
        m.block(f, -.50, .50, .40, .45, -.18, .18, GREEN)
    m.quads([F.at([[-.47, .452], [.47, .452], [.47, .452], [-.47, .452]], [.15, .15, -.15, -.15])], [ND.UP], SOIL)


def menu(m):
    """The board with the dishes of the day."""
    for s in (1, -1):
        f = ND.Frame((0, 0, 0), (0, -s, 0))
        lean = lambda x, y: f.at([x, y], .26 - y * .22)
        n = f.n * .976 + ND.UP * .215
        m.quads([[lean(-.30, 0), lean(.30, 0), lean(.30, 1.08), lean(-.30, 1.08)]], [n], CANE)
        m.quads([[lean(-.26, .16) + n * .004, lean(.26, .16) + n * .004, lean(.26, 1.03) + n * .004, lean(-.26, 1.03) + n * .004]], [n], BLACK)
        rng = np.random.default_rng(8)
        for k, y in enumerate(np.arange(.28, 1.0, .095)):
            x0, x1 = (-.12, .12) if k == 7 else (-.21, rng.uniform(-.02, .10))
            for a, b in ((x0, x1), (.15, .21)) if k < 7 else ((x0, x1),):
                m.quads([[lean(a, y) + n * .007, lean(b, y) + n * .007, lean(b, y + .028) + n * .007, lean(a, y + .028) + n * .007]], [n], WHITE)
    for s in (-1, 1):
        g = ND.Frame((s * .30, 0, 0), (s, 0, 0))
        m.relief(g, shapely.Polygon([(-.26, 0), (.26, 0), (.024, 1.08), (-.024, 1.08)]), -.004, .0, CANE)


def wallace(m):
    t = np.pi / 8
    m.lathe((0, 0, 0), [(.55, -.2), (.55, .12), (.42, .16), (.42, .28), (.36, .34), (.33, .85), (.42, .95), (.42, 1.02)], 8, BRONZE, True, t)
    for k in range(4):
        a = k * np.pi / 2 + np.pi / 4
        f = ND.Frame((0, 0, 0), (np.cos(a), np.sin(a), 0))
        n = len(m.f)
        m.saint(f, 0, 1.02, .28, 1.02, k)
        for i in range(n, len(m.f)):
            m.f[i][:] = BRONZE
    m.lathe((0, 0, 0), [(.42, 2.02), (.48, 2.08), (.48, 2.16), (.38, 2.22), (.30, 2.44), (.12, 2.56), (.05, 2.62), (.07, 2.70), (0, 2.82)], 8, BRONZE)


def cross(m, x, z, foot, high, finish, wide=.13):
    """A stone cross, its arms along x."""
    arm = foot + (high - foot) * .66
    shape = box(x - wide / 2, foot, x + wide / 2, high).union(box(x - (high - foot) * .24, arm, x + (high - foot) * .24, arm + wide))
    m.relief(F, shape, z - wide / 2, z + wide / 2, finish, back=True)


def slab(m, x, wide, high, finish=TOMB, z0=-.78, z1=.95):
    """A tomb's stone, raised on a kerb."""
    m.block(F, x - wide / 2 - .06, x + wide / 2 + .06, -.7, .14, z0 - .05, z1 + .05, STELE)
    m.block(F, x - wide / 2, x + wide / 2, .1, high, z0, z1, finish)


def graves(m):
    """Four plain ones side by side: slabs and headstones."""
    for x, high, top, finish in ((-1.66, .42, 1.15, TOMB), (-.56, .30, .95, STELE), (.55, .50, 0, TOMB), (1.65, .34, 1.30, TOMB)):
        slab(m, x, .84, high, finish)
        if top:
            stone = box(x - .38, -.2, x + .38, top - .2).union(Point(x, top - .38).buffer(.38, quad_segs=3)) if high != .30 else box(x - .40, -.2, x + .40, top)
            m.relief(F, stone, -.98, -.82, finish, back=True)
    cross(m, .55, -.80, .4, 1.55, STELE)
    m.buds(np.array([[-.56, .2, .42]]), (.17, .17, .16), SLATS)


def chapel(m, x, wide, deep, high):
    """A family's small house, with a door, a gable and a cross."""
    m.block(F, x - wide / 2 - .08, x + wide / 2 + .08, -.7, .16, -.98, deep - .90, STELE)
    front = shapely.Polygon([(x - wide / 2, 0), (x + wide / 2, 0), (x + wide / 2, high), (x, high + .55), (x - wide / 2, high)])
    m.relief(F, front, -.95, deep - .95, STELE, back=True)
    z = deep - .93
    m.relief(F, box(x - .30, .16, x + .30, high - .75).union(Point(x, high - .75).buffer(.30, quad_segs=3)), z - .05, z, BRONZE, sides=False)
    for e in (-1, 1):
        m.block(F, x + e * (wide / 2 - .09) - .09, x + e * (wide / 2 - .09) + .09, .16, high - .18, z - .05, z + .05, STELE)
    m.block(F, x - wide / 2 - .06, x + wide / 2 + .06, high - .18, high + .02, z - .05, z + .09, STELE)
    cross(m, x, z - .1, high + .45, high + 1.0, STELE, .08)


def graves_b(m):
    """A chapel, a tomb like a chest, and an obelisk."""
    chapel(m, -1.45, 1.25, 1.85, 2.35)
    slab(m, .0, 1.0, .95)
    m.block(F, -.60, .60, .92, 1.05, -.86, 1.03, TOMB)
    m.block(F, 1.05, 2.1, -.7, .35, -.75, .45, STELE)
    m.lathe((1.575, .15, .35), [(.52, 0), (.52, .55), (.42, .62), (.40, .7), (.27, 2.35), (0, 2.7)], 4, TOMB, True, np.pi / 4)


def graves_c(m):
    """Two slabs, one with a tall cross, and a low chapel."""
    slab(m, -1.55, 1.05, .55)
    m.block(F, -1.95, -1.15, .5, .75, -.80, -.30, STELE)
    cross(m, -1.55, -.55, .7, 2.05, STELE, .15)
    slab(m, -.30, .84, .26, STELE)
    m.relief(F, shapely.Polygon([(-.68, 0), (.08, 0), (.08, 1.0), (-.30, 1.3), (-.68, 1.0)]), -.98, -.80, STELE, back=True)
    chapel(m, 1.30, 1.15, 1.6, 2.0)


def flowers(m):
    """A clump half a meter wide: leaves, and blossoms in the colour of the single clump."""
    rng = np.random.default_rng(6)
    for k in range(26):
        a, r = rng.uniform(0, 6.3), .24 * math.sqrt(rng.random())
        at, way = np.array([r * math.cos(a), r * math.sin(a), 0]), np.array([math.cos(a), math.sin(a), 0]) * rng.uniform(.03, .14)
        side = np.array([-math.sin(a), math.cos(a), 0]) * rng.uniform(.03, .05)
        top = at + way + ND.UP * rng.uniform(.14, .26)
        m.quads([[at - side * .4, at + side * .4, (at + top) / 2 + side + ND.UP * .03, top]], [np.array([way[0], way[1], .1]) / np.linalg.norm([way[0], way[1], .1])], SLATS)
        m.quads([[top, (at + top) / 2 + side + ND.UP * .03, at + side * .4, at - side * .4]], [ND.UP], SLATS)
    for k in range(17):
        a, r = k * 2.4, .27 * math.sqrt((k + .5) / 17)
        c = np.array([r * math.cos(a), r * math.sin(a), rng.uniform(.24, .33)])
        t = rng.uniform(0, 6.3)
        rim = [c + .045 * np.array([math.cos(t + i * math.pi / 2), math.sin(t + i * math.pi / 2), rng.uniform(.1, .5)]) for i in range(4)]
        for i in range(4):
            n = (rim[i] + rim[(i + 1) % 4]) / 2 - c
            m.quads([[c - ND.UP * .02, rim[i], rim[(i + 1) % 4], c - ND.UP * .02]], [np.array([n[0], n[1], .08]) / np.linalg.norm([n[0], n[1], .08])], OWN)


def plate(m):
    m.relief(F, box(-.35, -.18, .35, .18), 0, .015, PLATE)


def models():
    """kind -> triangles, normals, finishes, in the game's axes."""
    out = {}
    for k in KINDS:
        if k == "shrub":
            continue            # shrubs are made of leaves, as the trees
        m = ND.Model()
        if k.startswith("books"):
            books(m, k == "books")
        elif k in MI.KINDS:
            MI.model(k, m)
        else:
            globals()[k](m)
        p, n, f = np.concatenate(m.p), np.concatenate(m.n), np.concatenate(m.f)
        turn = lambda a: np.stack([a[..., 0], a[..., 2], -a[..., 1]], axis=-1)
        out[k] = turn(p), turn(n), f
    return out


# --- Places ---------------------------------------------------------------------------------------

# Streets that got their name after 1984, and what they were called then. Checked against the city's register of street names.
THEN = {"Rue du Lieutenant Vaisseau d'Estienne d'Orves": "Rue d'Estienne d'Orves",       # Maisons-Alfort: too long for a plate and the directory
    "Parvis Notre-Dame Place Jean-Paul II": "Parvis Notre-Dame", "Parvis Notre-Dame - Place Jean-Paul II": "Parvis Notre-Dame", "Quai de la Corse - Pasquale Paoli": "Quai de la Corse",
    "Place du Pont Neuf - Christo et Jeanne-Claude": "Place du Pont Neuf", "Place de l'Hôtel de Ville-Esplanade de la Libération": "Place de l'Hôtel de Ville",
    "Quai du Marché Neuf-Maurice Grimaud": "Quai du Marché Neuf", "Quai Aimé Césaire": "Quai des Tuileries", "Quai François Mitterrand": "Quai du Louvre",
    "Quai Valéry Giscard d'Estaing": "Quai Anatole France", "Rue Gaston Gallimard": "Rue Sébastien Bottin", "Place Michel Debré": "Carrefour de la Croix Rouge",
    "Passage de la Canopée": "Forum des Halles", "Avenue Myron Herrick": "Avenue Myron T. Herrick", "Rue Bruno Coquatrix": "Rue Édouard VII", "Rue Kepler": "Rue Keppler",
    "Place Paul-Émile Victor": "Place Jean-Henry Dunant", "Rond-point des Champs Élysées-Marcel Dassault": "Rond-point des Champs Élysées", "Rue de l'Amiral Hamelin": "Rue Hamelin",
    "Rue du Chevalier de Saint-George": "Rue Richepance", "Rue Maria Brignole": "Rue Brignole", "Rue Benjamin Franklin": "Rue Franklin", "Quai Jacques Chirac": "Quai Branly",
    "Rue de la Légion d'Honneur": "Rue de Bellechasse", "Rue de Buenos Aires": "Rue de Buenos Ayres", "Rue Marietta Alboni": "Rue de l'Alboni", "Rue André Mazet": "Rue Mazet",
    "Rue Jean Pierre-Bloch": "Rue Alexis Carrel", "Rue Juliette Récamier": "Rue Récamier", "Place de Fontenoy - Unesco": "Place de Fontenoy", "Rue Marie Pape-Carpantier": "Rue Pape-Carpentier",
    # In the east.
    "Rue Charles-François Dupuis": "Rue Dupuis", "Rue Michel Blanc": "Rue du Parc Royal", "Rue Madame de Sévigné": "Rue de Sévigné", "Rue Milo Adoner": "Rue du Marché des Blancs Manteaux",
    "Passage Walter Benjamin": "Rue des Écouffes", "Rue Pierre Seel": "Rue Ferdinand Duval", "Allée des Justes Parmi les Nations": "Rue Grenier sur l'Eau",
    # In the south.
    "Rue Germaine de Staël": "Rue de Staël", "Villa de l'Astrolabe": "Impasse de l'Astrolabe", "Villa du Mont Tonnerre": "Impasse du Mont Tonnerre", "Villa Garnier": "Impasse Garnier",
    "Rue Caroline et William Herschel": "Rue Herschel", "Rue Marguerite Boucicaut": "Rue Boucicaut",
    # In the north.
    "Rue Jouffroy d'Abbans": "Rue Jouffroy", "Rue Louis Puteaux": "Rue Puteaux", "Rue de Saint-Pétersbourg": "Rue de Léningrad", "Rue Pierre Fontaine": "Rue Fontaine",
    "Boulevard Marguerite de Rochechouart": "Boulevard de Rochechouart", "Rue Marguerite de Rochechouart": "Rue de Rochechouart", "Rue Jean-Baptiste Pigalle": "Rue Pigalle",
    "Passage Roux": "Impasse Roux", "Rue Jean-Baptiste Say": "Rue Say", "Rue Bernoulli": "Rue Bernouilli", "Rue Catherine de la Rochefoucauld": "Rue de La Rochefoucauld",
    "Rue Henry Monnier": "Rue Henri Monnier", "Place Napoléon III": "Place de Roubaix", "Rue Louise-Émilie de La Tour d'Auvergne": "Rue de La Tour d'Auvergne",
    "Impasse Louise-Emilie de la Tour d'Auvergne": "Impasse de La Tour d'Auvergne", "Place de l'Europe - Simone Veil": "Place de l'Europe", "Rue Marie-Éléonore de Bellefond": "Rue de Bellefond",
    "Place Yvon et Claire Morandat": "Place Yvon Morandat",
    # Montmartre and the Batignolles.
    "Rue Camille Pissarro": "Rue Pissaro", "Rue de l'Olive": "Rue L'Olive", "Place Casadesus": "Place des Quatre Frères Casadesus", "Rue Jean Oestreicher": "Rue Pablo Casals",
    "Rue Paul Laurent": "Impasse d'Aubervilliers", "Rue Jules Renard": "Place Jules Renard",
    # From the Bastille to the Buttes-Chaumont.
    "Avenue de Flandre": "Rue de Flandre", "Place de la Bataille de Stalingrad": "Place de Stalingrad", "Rue Jean et Marie Moinon": "Rue Jean Moinon",
    "Rue Camille Crespin-du Gast": "Rue Crespin du Gast",
    # From Vaugirard to Bercy.
    "Boulevard du Général Jean Simon": "Boulevard Masséna", "Avenue du Colonel Henri Rol-Tanguy": "Place Denfert-Rochereau", "Place Victor et Hélène Basch": "Place Victor Basch",
    "Rue Victor Schoelcher": "Rue Schoelcher", "Rue Pierre Castagnou": "Rue Durouchoux", "Rue Joseph Kessel": "Rue de Dijon", "Quai Panhard et Levassor": "Quai de la Gare",
    "Quai François Mauriac": "Quai de la Gare", "Rue Neuve Tolbiac": "Rue de Tolbiac",
    # In the west.
    "Rue Jean de la Fontaine": "Rue La Fontaine", "Pont de Grenelle-Cadets de Saumur": "Pont de Grenelle", "Place de l'Église d'Auteuil": "Place d'Auteuil",
    # In the north.
    "Quai Charles Pasqua": "Quai Michelet", "Quai de Clichy - Charles-de-Gaulle": "Quai de Clichy", "Place de la République - François Mitterrand": "Place de la République",
    # In the outer towns.
    "Boulevard Patrick Devedjian": "Boulevard Circulaire", "Quai Georges Gorse": "Quai de Stalingrad", "Quai Marcel Dassault": "Quai du President Carnot"}

# Opened or named since, so they have no plates.
NAMELESS = ("Passage de l'Arche", "Le Parvis", "Rue Laure Diebold", "Rue Léon Schwartzenberg", "Place du Révérend Père Carré", "Place Henri Salvador", "Passage des Jacobins", "Place René Cassin", "Allée André Breton", "Rue Baltard",
    "Allée Jules Supervielle", "Allée Blaise Cendrars", "Passage des Lingères", "Place Marguerite de Navarre", "Avenue Hussein Ier de Jordanie", "Rue Paul et Jean Lerolle", "Place Edwige Feuillère",
    "Place de Sydney", "Place René Char", "Allée de Beaupassage Antoine Alléno", "Rue Edgar Faure", "Place Alfred Sauvy", "Rue Georges Dumézil", "Rue George Bernard Shaw", "Rue Leroi-Gourhan",
    "Place Le Corbusier", "Allée du Révérend Père Michel Riquet", "Place Marcel Cerdan", "Place René Laennec", "Avenue Roger Cahen", "Ruelle au Père Fragile", "Place Ousmane Sow",
    # In the east.
    "Allée du Professeur Jean Bernard", "Impasse du 49 Faubourg Saint-Martin", "Villa du Lavoir", "Place Olympe de Gouges", "Rue de Hesse", "Rue du Grand Veneur", "Allée Arnaud Beltrame",
    "Passage de l'Île Louviers",
    # In the south.
    "Rue Jacques-Henri Lartigue", "Villa Jean-Baptiste Luquet", "Rue Marie Skobtsov", "Villa Marie Vassilieff", "Passage Jaillot", "Parvis Abdelkader Mesli", "Rue David Bowie",
    "Avenue Pierre Mendès France", "Allée du Capitaine Dronne", "Allée du Chef d'Escadron de Guillebon", "Place Bernard Halpern",
    # In the north.
    "Place Jan Karski", "Place de Dublin", "Rue Georg Friedrich Haendel", "Cours Paul Ricard", "Allée Louis de Funès", "Passage Roland Topor",
    # Montmartre and the Batignolles.
    "Rue Christine de Pisan", "Rue Mstislav Rostropovitch", "Rue de la Barrière Blanche", "Rue Georges Picquart", "Square Paul Paray", "Place Françoise Dorin", "Place Saint-Jean",
    "Rue des Tapisseries", "Allée Yvette Guilbert", "Rue Maxime Lisbonne", "Esplanade Nathalie Sarraute", "Rue Louis Vierne", "Belvédère de la Bohème", "Rue Romy Schneider", "Place Marcel Aymé",
    "Place de Jérusalem", "Rue Jaïc Domergue", "Rue Charles Tournemire", "Cité Yves Klein", "Rue Boris Vian",
    # Found all over the map by names_since.py.
    "Allée Marguerite Yourcenar", "Allée de la Deuxième D.B.", "Allée du Général Denain", "Passerelle Marcelle Henry", "Place Jean-Pierre Lévy", "Rue Mère Teresa", "Rue Pierre Dac",
    "Rue Severiano de Heredia", "Rue du Cinéma",
    # From the Bastille to the Buttes-Chaumont.
    "Allée Darius Milhaud", "Allée Gabrielle d'Estrées", "Allée Georges Rouault", "Allée Vivaldi", "Allée de la Garance", "Allée du Brindeau", "Allée du Philosophe", "Allée du Père Julien Dhuit",
    "Cour du Marché Saint-Antoine", "Cours du 7ème Art", "Esplanade Renée Lebas", "Galerie de la Villette", "Impasse du Pilier", "Passage Emma Calvé", "Passage Jacqueline Giraud",
    "Passage Marcel Landowski", "Passage Marie Rogissart", "Passage Miriam Makeba", "Passage de la Petite Voirie", "Passage du Ruisseau de Ménilmontant", "Place Alphonse Allais", "Place Carmen",
    "Place Doris Lessing", "Place Gertrude Stein", "Place Henri Frenay", "Place Henri Krasucki", "Place Rutebeuf", "Quai de la Garonne", "Rue Agatha Christie", "Rue Albinoni",
    "Rue Alexandre de Humboldt", "Rue Anna Jaclard", "Rue Antoine-Julien Hénard", "Rue Audubon", "Rue Brahms", "Rue Chrétien de Troyes", "Rue Clarice Lispector", "Rue Djamila Debèche",
    "Rue Edmonde Charles-Roux", "Rue Emmanuèle Bernheim", "Rue Erik Satie", "Rue Fernand Raynaud", "Rue Francis Ponge", "Rue François Bloch-Lainé", "Rue Gaby Sylvia", "Rue Gaston Rébuffat",
    "Rue Georges Auric", "Rue Georges Thill", "Rue Georges et Maï Politzer", "Rue Germaine Tailleferre", "Rue Henri Noguères", "Rue Jacques Hillairet", "Rue Jean Nohain", "Rue Jorge Semprun",
    "Rue Joseph Kosma", "Rue Louis Delgrès", "Rue Louise Hervieu", "Rue Max Ernst", "Rue Michel Tagrine", "Rue Nelly Kaplan", "Rue Nicole Chouraqui", "Rue Paul Dukas", "Rue Paul-Henri Grauwin",
    "Rue Riesener", "Rue Robert et Sonia Delaunay", "Rue Roland Barthes", "Rue Simone Iff", "Rue Suzanne Masson", "Rue Toussaint Louverture", "Rue de la Ferme de Savy", "Rue du Père Julien Dhuit",
    "Square Eugène Hatton", "Square des Bouleaux", "Square du Diapason", "Square la Champmeslé", "Villa Boléro", "Villa Cantate", "Villa Jules Laforgue", "Villa Marcel Lods",
    "Villa Nicolas de Blégny", "Villa Sonatine", "Villa Toccata", "Villa de la Saulaie", "Villa des 3 Couronnes", "Villa des Aigrettes", "Villa des Buttes Chaumont", "Villa des Houseaux",
    "Villa des Sizerins", "Villa du Clos de Malevart", "Villa du Moulin Dagobert",
    # From Vaugirard to Bercy.
    "Allée Eugénie", "Allée Henry Dunant", "Allée Joseph Récamier", "Allée Nina Simone", "Allée Paris-Ivry", "Allée du Château Ouvrier", "Avenue de France", "Avenue de la Sibelle",
    "Avenue des Terroirs de France", "Cour Saint-Émilion", "Cour du Liégat", "Cour du Minervois", "Esplanade Pierre Vidal-Naquet", "Parvis Alan Turing", "Passage J/13",
    "Passage Madeleine Pelletier", "Passage Saint-Vivant", "Passage Saint-Émilion", "Passage de l'Yonne", "Passage des Crayons", "Place Alice Guy", "Place André Masson", "Place Augusta Holmes",
    "Place Aurélie Nemours", "Place Coluche", "Place Constantin Brancusi", "Place Farhat Hached", "Place Flora Tristan", "Place Georges Moustaki", "Place Grace Murray Hopper",
    "Place Jacques Marette", "Place Jean Pronteau", "Place Jean-Michel Basquiat", "Place Louis Armstrong", "Place Léonard Bernstein", "Place Madeleine Renaud et Jean-Louis Barrault",
    "Place Marcel Paul", "Place Paul Ricoeur", "Place Slimane Azem", "Place de l'Escadrille Normandie-Niemen", "Place de la Garenne", "Place des Vins de France", "Promenade Claude Lévi-Strauss",
    "Rue Abel Gance", "Rue Ada Lovelace", "Rue Alain Jacquet", "Rue Albert Einstein", "Rue Alice Domon et Léonie Duquet", "Rue Alphonse Boudard", "Rue Baron Le Roy", "Rue Berenice Abbott",
    "Rue Carlos Fuentes", "Rue Choderlos de Laclos", "Rue Dominique Pado", "Rue Dorothea Lange", "Rue Elsa Morante", "Rue Eugène Freyssinet", "Rue Fernand Braudel", "Rue François Truffaut",
    "Rue Françoise Dolto", "Rue George Balanchine", "Rue George Gershwin", "Rue Germaine Richier", "Rue Gerty Archimède", "Rue Gisèle Freund", "Rue Henri Desgrange", "Rue Henri Michaux",
    "Rue Hervé Guibert", "Rue Huguette Schwartz", "Rue Hélène Brion", "Rue Jacques Lacan", "Rue Jacques Monory", "Rue Jean Anouilh", "Rue Jean Antoine de Baïf", "Rue Jean Arp", "Rue Jean Giono",
    "Rue Jean Minjoz", "Rue Jean Renoir", "Rue Jean-Claude Arnould", "Rue Jeanne Chauvin", "Rue Julie Daubié", "Rue Lheureux", "Rue Louise Bourgeois", "Rue Louise Weiss", "Rue Léo Fränkel",
    "Rue Marcel Yol", "Rue Marguerite Duras", "Rue Maria Helena Vieira Da Silva", "Rue Marie-Andrée Lagroua Weill-Hallé", "Rue Marie-Louise Dubreil-Jacotin", "Rue Maurice et Louis de Broglie",
    "Rue Nicole-Reine Lepaute", "Rue Olivier Messiaen", "Rue Pau Casals", "Rue Paul Belmondo", "Rue Paul Klee", "Rue Primo Levi", "Rue Raymond Aron", "Rue René Goscinny", "Rue Sylvia Plath",
    "Rue Thomas Francine", "Rue Thomas Mann", "Rue Trolley de Prévaux", "Rue Valéry Larbaud", "Rue Vivian Maier", "Rue Zadkine", "Rue de Thorins", "Rue de l'Ambroisie", "Rue de l'Aubrac",
    "Rue de l'Empereur Julien", "Rue de l'Empereur Valentinien", "Rue de la Nativité", "Rue des Cadets de la France Libre", "Rue des Frigos", "Rue des Grands Moulins",
    "Rue des Pirogues de Bercy", "Rue du Moulin des Lapins", "Rue Élisabeth Vigée Le Brun", "Rue Émile Durkheim", "Terrasse des Négociants", "Villa Méridienne", "Villa Robert Doisneau",
    "Villa Soutine", "Villa Tolbiac", "Villa de Lourcine", "Voie Léonie Kastner",
    # In the west.
    "Allée Irène Némirovsky", "Allée Le Gramat", "Allée Marianne Breslauer", "Allée du Commandant Raynal", "Avenue Alexeï Navalny", "Avenue Hubert Germain", "Avenue Marie Bonaparte",
    "Avenue Marthe Bibesco", "Esplanade Henri de France", "Esplanade de Guro", "Esplanade du Foncet", "Impasse Léa Blain", "Impasse Marie de Régnier", "Mail Félix Amiot",
    "Place Albert Cohen", "Place Mike Brant", "Place d'Andorre", "Place de Bolivie", "Place de la Montagne du Goulet", "Place des Martyrs de la Résistance de la Porte de Sèvres",
    "Place du Maréchal de Rochambeau", "Place du Moulin de Javel", "Promenade Coeur de Ville", "Rue André Lefebvre", "Rue Edouard Nieuport", "Rue Ernest Hemingway", "Rue Eugène Baudouin",
    "Rue Pierre-Antoine Berryer", "Rue René Ravaud", "Rue Simone Michel-Levy", "Rue de la Montagne d'Aulas", "Rue de la Montagne de l'Espérou", "Rue de la Montagne de la Fage",
    "Rue du Mont Aigoual", "Rue du Pic de Barrette", "Rue du Professeur Florian Delbarre", "Rue du Pré aux Chevaux", "Villa Alexandre Tansman", "Villa Honoré Gabriel Riqueti",
    "Villa des Glizières", "Villa des Guignières",
    # The north and the east, with their suburbs.
    "Allée Alquier-Debrousse", "Allée Arthur Honegger", "Allée Colette Heilbronner", "Allée Lydia Becker", "Allée Léon Bronchart", "Allée Marius Barroux", "Allée Pierre Mollaret",
    "Allée Rimski-Korsakov", "Allée des Cardinoux", "Avenue Benoît Frachon", "Impasse des Rigaunes", "Passage Hypatie d'Alexandrie", "Passage Nafissa Sid Cara", "Passage Susan Sontag",
    "Passage du Champ à Loup", "Place Blanche Lefebvre", "Place Louis Bernier", "Place Marc Bloch", "Place Mélina Mercouri", "Place Paul Tortelier", "Place Pierre Vaudrey",
    "Place Yvette Vincent-Alleaume", "Place de Flore", "Rue Albert Marquet", "Rue Albert Roussel", "Rue André Suarès", "Rue Antoinette Fouque", "Rue Bernard Buffet", "Rue Bernard Dimey",
    "Rue Bernard Tétu", "Rue Bessie Coleman", "Rue Camille Bombois", "Rue Cesaria Évora", "Rue Chana Orloff", "Rue Colette Magny", "Rue Delphine Seyrig", "Rue Ella Fitzgerald",
    "Rue Eva Kotchever", "Rue Frantz Fanon", "Rue Gaston Auguet", "Rue Georges Perec", "Rue Gilbert Cesbron", "Rue Gustave et Martial Caillebotte", "Rue Henri Verneuil",
    "Rue Hélène Jakubowicz", "Rue Hélène et François Missoffe", "Rue Jacques Duchesne", "Rue Jeanne Jugan", "Rue Madeleine Marzin", "Rue Madeleine Rebérioux", "Rue Mado Maurin",
    "Rue Marguerite Long", "Rue Marie-Hélène Lefaucheux", "Rue Maurice Genevoix", "Rue Maurice Grimaud", "Rue Mondonville", "Rue Moussorgsky", "Rue Paul Abadie", "Rue Pierre Bonnard",
    "Rue Pierre Mauroy", "Rue Raoul Wallenberg", "Rue Raymond Radiguet", "Rue René Blum", "Rue René Clair", "Rue Roger Bissière", "Rue Rudolf Noureev", "Rue Stéphane Grappelli",
    "Rue Tchaïkovski", "Rue de Srebrenica", "Rue de la Concertation", "Rue de la Croix Moreau", "Rue des Cheminots", "Rue du Bastion", "Rue du Fret", "Rue du Marquis d'Arlandes",
    "Rue du Père Prosper-Enfantin", "Rue Émile Bollaert", "Villa des Hautes Traverses", "Villa des Nymphéas", "Villa du Bois d'Orme", "Voie Alphonse Loubat", "Allée Rose Dieng-Kuntz",
    "Avenue Anna Politkovskaïa", "Cité Marthe Condat", "Cours des Avocats", "Passage de la Hutte au Garde", "Passage du Gué", "Rue Andrée Putman", "Rue Cora Vaucaire",
    "Rue Germaine Poinso-Chapuis", "Rue Lounès Matoub", "Terrasse du Parc", "Villa des Enfants Terribles", "Allee Jean Yanne", "Allée Guy Debord", "Allée Marie Brechet",
    "Allée Olympe de Gouges", "Avenue des Aiguilleurs", "Avenue des Arrimeurs", "Avenue des Bateliers", "Avenue des Caristes", "Avenue des Magasins Généraux", "Boulevard Paul-Émile Victor",
    "Mail Charles de Gaulle", "Mail Claude Berri", "Mail Hélène Brion", "Mail Pierre Desproges", "Mail Pina Bausch", "Mail Raymonde Couthier", "Mail de la Chocolaterie",
    "Mail des Anciens Combattants d'Afrique d'Asie et d'Outre-Mer", "Place Louis De Funès", "Place du Vel d'Hiv", "Rue Anne-Marie Fettier", "Rue Camille Claudel", "Rue Charlotte Perriand",
    "Rue Colette Audry", "Rue Henri Rol Tanguy", "Rue Ingrid Jonker", "Rue Jean Gabin", "Rue Julie-Victoire Daubié", "Rue Lucienne Gérain", "Rue Madame de Staël", "Rue Marcel Paul",
    "Rue Marguerite Yourcenar", "Rue Pierre Bérégovoy", "Rue Simone Veil", "Allée Odette Kerbaul", "Allée Rosa Parks", "Allée Simone Veil", "Sente Groupe Manouchian",
    # From the Porte de Vanves to Ivry, and in the suburbs in the south.
    "Allée Alexandre Vialatte", "Allée Marc Chagall", "Allée Marcel Jambenoire", "Allée Éric Chabeur", "Cour des Ateliers", "Place DY/13", "Place Edith Thomas", "Place Pierre Riboulet",
    "Promenade Germaine Sablon", "Rue Annie Girardot", "Rue Augustin Mouchot", "Rue Claude Garamond", "Rue Gerda Taro", "Rue Germaine Krull", "Rue Jacques Destrée", "Rue Jean Fautrier",
    "Rue Jean-Baptiste Berlier", "Rue Madeleine Brès", "Rue Marc Antoine Charpentier", "Rue Marcel Duchamp", "Rue Tagore", "Rue Théroigne de Méricourt", "Rue des Berges Hennequines",
    "Villa du vieux chemin d'Ivry", "Voie Aa/13", "Voie FO/13", "Allée Allain Leprest", "Allée Audre Lorde", "Allée Dam Phuong", "Allée Ebru Timtik", "Allée Lucie Baud", "Allée Sabine Weiss",
    "Allée Susette La Flesche", "Allée Suzanne Penillaut Crapez", "Avenue Lucie et Raymond Aubrac", "Esplanade Nadar", "Parvis Mazagran", "Passage Françoise Héritier", "Passage Hélène Rouch",
    "Place Groupe Manouchian", "Place Hubert Beuve Mery", "Place du Confluent France Chine", "Promenade Simone Veil", "Promenade du Verger", "Rue Danielle Mitterrand", "Rue François Mitterrand",
    "Rue Georges Brassens", "Rue Germaine Tillion", "Rue Marguerite Thibert", "Rue Marie Lahy Hollebecque", "Rue Mohamed Bounaceur", "Rue Robert Marchand", "Rue du 17 Octobre 1961",
    "Rue du Nouveau Bercy", "Impasse Berthe Morisot", "allée Aoua Keïta", "allée Katherine Johnson", "allée Lounès Matoub", "allée Lucie Cousturier",
    # Around the two woods.
    "Allée Georges Méliès", "Allée Nicéphore Niepce", "Cours Louis-Lumière", "Place Jules Rimet", "Allée Charles Brennus", "Rue Fanfan La Tulipe", "Allée Jean Biguet", "Avenue Joseph François Belbeoch",
    # The outer towns, from La Défense to Boulogne and from Romainville to Joinville.
    "Place Francois Mitterrand", "Rue Marie-Claude Vaillant-Couturier", "Rue Angela Davis", "Rue Rosa Parks", "Rue Simone de Beauvoir", "Place Simone et Antoine Veil", "Rue Lucie Aubrac",
    "Parvis Frida Kahlo", "Rue Nina Berberova", "Rue Carole Fredericks", "Rue Kenny Clarke", "Rue Casque D'or", "Rue Les Enfants du Paradis", "Rue Arletty", "Rue Raymond Queneau",
    "Rue de Beit Sira", "Rue de Watford", "Rue Yelimane", "Rue Dolores Ibarruri", "Rue Madeleine Odru", "Place René Clair", "Cours de l'Ile Seguin", "Avenue la Voie Lactée",
    "Avenue des Conférences de Suresnes", "Rue de la Maison Rouge et du Docteur Khalifa Guedj", "Voie de la Déportation", "Promenade des Jardiniers de l'île", "Rue du Gué aux Aurochs",
    "Voie Des Bâtisseurs", "Rue du Professeur Louis-René Nougier", "Allée Marie Marvingt", "Rue du Bicentenaire", "Boulevard Franck Kupka", "Boulevard du Général Koenig",
    "Av Combattants Afrique du Nord", "Allée Maurice Chevalier", "Rue de la Galaxie", "Rue de l'Espace", "Rue Emile Reynaud", "Rue du Passeur de Boulogne", "Rue de Cottbus",
    "Rue du Révérend Père Lucien Aubry", "Esplanade Jacques Chirac", "Rue Marcel Carne", "Allée El Ouafi Boughera", "Esplanade Louis Bayeurte", "Passage les Enfants du Paradis",
    "Allée Jacques-Henri Lartigue", "Place Jean Millier", "Allée Pierrette Anguera-Gargallo")
PLATES = os.path.join(os.path.dirname(os.path.abspath(__file__)), "plates.txt")
letters = lambda name: "".join(filter(str.isalpha, name.lower()))
IN_1984 = {**{letters(new): old for new, old in THEN.items()}, **{letters(new): "" for new in NAMELESS}}


def name_of(p):
    """What a street of the survey was called in 1984, or "" if it had no name."""
    n = " ".join((p.get("nom_voie_ban_gauche") or p.get("nom_voie_ban_droite") or "").split())
    if not n and p.get("nom_collaboratif_gauche") == "PONT D'AUSTERLITZ":
        return "Pont d'Austerlitz"
    if p.get("nom_collaboratif_gauche") == "PONT MARIA CASARES":
        return "Pont Eugène-Varlin"
    if re.fullmatch(r"Voie \w+/\d+", n):           # a number of the authorities, on no plate
        return ""
    n = IN_1984.get(letters(n), n)
    for short, whole in (("Allee ", "Allée "), ("Cite ", "Cité "), ("Av ", "Avenue ")):
        n = whole + n[len(short):] if n.startswith(short) else n
    return n


TALL = {"lantern": 4.6, "mast": 8.4, "wall_lamp": 4.9, "candelabra": 3.9, "morris": 4.5, "kiosk": 3.6, "wallace": 2.8, "plate": .3, "shrub": 2.2, "highway": 9.9}          # for what stands under a deck (m)


def place(r, roads, levels, b, planted, cafes, names, log):
    """planted: the trees of parks.py; cafes: the terraces of cafes.py; names: from names_of(). kind -> rows (x, y, height, angle, a, b, c): angle: where the front looks, from the east, counterclockwise."""
    area = r["area"]
    lamp_at.clear(), placed.clear()
    kinds = levels.kind.copy()
    if cafes:
        kinds[G.paint(np.array([c["area"] for c in cafes], dtype=object), range(len(cafes)), area) >= 0] = G.WALL         # terraces are taken
    gates = [LineString([np.array(a) - (np.array(b) - a) * .25, np.array(b) + (np.array(b) - a) * .25]).buffer(w / 2 + 1.0, cap_style="flat") for a, b, w in G.PASSAGES + G.FOOTWAYS + G.GATEWAYS] + [G.FOUNTAIN.buffer(1.0), *FS.ways_in()]
    # A narrow landing or footbridge has no room for a bench, kiosk or advertising column.
    gates.extend(g.buffer(1.0) for g, _, name in r["decks"] if name in G.CANAL_BRIDGES)
    kinds[G.paint(np.array(gates, dtype=object), range(len(gates)), area) >= 0] = G.WALL
    kind = lambda q: kinds[np.clip(((area[3] - q[..., 1]) * 2).astype(int), 0, kinds.shape[0] - 1), np.clip(((q[..., 0] - area[0]) * 2).astype(int), 0, kinds.shape[1] - 1)]
    inside = lambda q: area[0] + 3 < q[0] < area[2] - 3 and area[1] + 3 < q[1] < area[3] - 3
    above = ring_edges.Room(overpasses.decks(area))
    trees = cKDTree(planted[:, :2])
    P = roads["paths"]
    L = roads["links"].reshape(-1, 3)
    walks = STRtree(shapely.linestrings(np.stack([P[L[:, 0]], P[L[:, 1]]], axis=1)))
    clear = lambda q, d: not len(walks.query(Point(q), predicate="dwithin", distance=d))
    arms = cKDTree(np.array([a[k] for a in roads["arms"] for k in ("a", "b")]))
    houses = STRtree(np.array([h["poly"] for h in b["buildings"]], dtype=object))
    out = {k: [] for k in (*KINDS, "cafe_light")}
    taken = {}                       # square of 8 m -> things that take room there: x, y, radius
    widest = [0.0]

    def free(q, gap):
        reach = int((gap + widest[0]) // 8) + 1
        i, j = int(q[0] // 8), int(q[1] // 8)
        return all((q[0] - t[0]) ** 2 + (q[1] - t[1]) ** 2 > (gap + t[2]) ** 2 for u in range(i - reach, i + reach + 1) for v in range(j - reach, j + reach + 1) for t in taken.get((u, v), ()))

    def height(q, up=T.STEP / 2):
        k = kind(np.array(q))
        z = float(levels.at(np.array([T.DECK if k in (G.BRIDGE, G.BRIDGE_WALK) else T.LOW if k == G.QUAY else T.UPPER]), np.array([q[0]]), np.array([q[1]]))[0]) + up
        if levels.in_wall([q[0]], [q[1]])[0]:
            return z
        there = float(PK.looked_up(levels.stand, area, np.array(q[:2])[None])[0])
        return there if .1 < abs(there - z) < 3 else z         # where the triangles are not as smooth as the maps

    ways = ring.in_the_open([*roads["lanes"], *roads["turns"]])
    ways = STRtree([w for w in ways if w.intersects(shapely.box(*area))])

    def in_lane(q, half):
        return len(ways.query(Point(q), predicate="dwithin", distance=half + .95)) > 0

    def blocked(q, foot, what):
        return bool(above.taken(np.array(q[:2])[None], [foot], [foot + TALL.get(what, 1.0)], .8 if what == "mast" else .3)[0])

    def put(what, q, way, room, *more, z=None):
        if what in STOPS and in_lane(q, STOPS[what]):
            return                   # a car would hit it
        if what != "highway" and what != "signal":
            foot = height(q) if z is None else z
            if what == "mast" and blocked(q, foot, "mast") and not blocked(q, foot, "lantern"):
                what = "lantern"     # under a viaduct there is room for a small one
            if blocked(q, foot, what):
                return
        if room:
            taken.setdefault((int(q[0] // 8), int(q[1] // 8)), []).append((q[0], q[1], room))
            widest[0] = max(widest[0], room)
        out[what].append((q[0], q[1], height(q) if z is None else z, math.atan2(way[1], way[0]), *more, *(0.0,) * (3 - len(more))))
    WALK = (G.SIDEWALK, G.COURT, G.BRIDGE_WALK)
    # Traffic lights first: they cannot stand anywhere else.
    ends = {}
    for l in roads["lanes"]:
        ends.setdefault(l["end"], []).append(l["points"][-1][:2])
    for i, a in enumerate(roads["arms"]):
        v = roads["nodes"][a["node"]]
        if v["lights"] != 1 or not inside(a["a"]):
            continue
        wide = math.dist(a["a"], a["b"])
        coming = ends.get(i, [])                    # the lanes that arrive here
        if not coming:
            continue
        right = np.array([-a["away"][1], a["away"][0]])
        lo, hi = sorted((a["a"], a["b"]), key=lambda q: q @ right)
        spots = [(hi, 1)] + ([(lo, -1)] if len(coming) > 1 and max(np.array(coming) @ right) - min(np.array(coming) @ right) > wide - 7 else [])
        for q, s in spots:
            for step in np.arange(.45, 4, .25):
                c = q + right * s * step + a["away"] * 2.4
                if kind(c) in WALK and kind(c - right * s * .4) in (*WALK, G.CURB):
                    if free(c, .3):
                        put("signal", c, a["away"], .3, a["node"], a["phase"])
                    break
    # The bronze lamps on the parapets of the Pont Alexandre III.
    for deck, line, name in r["decks"]:
        if not name.upper().startswith("PONT ALEXANDRE"):
            continue
        over = line.intersection(shapely.union_all([r["water"], r["low"]]).buffer(.3))
        t = sorted(line.project(Point(q)) for g in shapely.get_parts(over) for q in shapely.get_coordinates(g)[[0, -1]])
        for s in (1, -1):
            for u in np.linspace(t[0] + 3, t[-1] - 3, 14)[1:-1]:                # its first and last places have the great lamps of bridges.py
                q, o = np.array(line.interpolate(u).coords[0][:2]), np.array(line.interpolate(u + .5).coords[0][:2])
                d = (o - q) / math.dist(o, q)
                side = np.array([-d[1], d[0]]) * s
                c = q + side * (G.BRIDGE_WIDTHS.get(name, 16.0) / 2 - .08)
                if inside(c):
                    put("candelabra", c, -side, .3, z=crossings.top_of(levels, c - side * .6))
    fast = [LineString(np.asarray(w["points"])[:, :2]) for k in ("lanes", "turns") for w in roads[k] if len(w["points"]) > 1]
    fast = STRtree([l for l in fast if l.intersects(shapely.box(*area))])
    for q, z, side in ring_edges.lamps(area, fast):
        put("highway", q, side, 0, z=z)
    # Along the streets.
    lines = []
    for l, p, _ in r["lanes"]:
        if (p.get("position_par_rapport_au_sol") or "0") in ("0", "1"):
            lines.append((l, name_of(p), p))
    count = 0
    for l, name, p in sorted(lines, key=lambda v: -v[0].length):
        if name.startswith("Pont Alexandre"):
            continue                 # has lamps of its own
        u = 7.0
        while u < l.length - 5:
            q = np.array(l.interpolate(u).coords[0][:2])
            d = np.array(l.interpolate(min(u + .5, l.length)).coords[0][:2]) - np.array(l.interpolate(max(u - .5, 0)).coords[0][:2])
            d /= max(np.hypot(*d), 1e-6)
            count += 1
            wide = 0.0
            for s in ((1, -1) if count % 2 else (-1, 1)):
                side = np.array([-d[1], d[0]]) * s
                t = np.arange(.5, 26, .25)
                K = kind(q + side * t[:, None])
                road = np.isin(K, (G.STREET, G.LANE, G.BRIDGE, G.GUTTER, G.CURB))
                if not road[0] and K[0] not in WALK:
                    continue
                curb = int(np.argmin(road)) if not road.all() else len(t)
                if curb >= len(t) or not inside(q + side * t[curb]):
                    continue
                walk = np.isin(K[curb:], WALK)
                n = int(np.argmin(walk)) if not walk.all() else len(walk)
                room = n * .25
                wide += t[curb]
                put_lamp = False
                if room >= 1.6:
                    for shift in (0, 1.6, -1.6, 3.2, -3.2):
                        c = q + side * (t[curb] + .55) + d * shift
                        if kind(c) in WALK and trees.query(c)[0] > 1.0 and arms.query(c)[0] > 1.8 and clear(c, .35) and free(c, 10.5):
                            put("mast" if t[curb] > 5.2 and room > 2.2 else "lantern", c, -side, 0.3)
                            lamp_at.append(c)
                            put_lamp = True
                            break
                elif curb + n < len(t) and K[curb + n] == G.HOUSE or curb < len(t) and K[curb] == G.HOUSE:
                    ray = LineString([q, q + side * 24])
                    hit = [ray.intersection(houses.geometries[i]) for i in houses.query(ray, predicate="intersects")]
                    if hit:
                        c = min((np.array(shapely.get_coordinates(g)[np.argmin(np.hypot(*(shapely.get_coordinates(g) - q).T))]) for g in hit if not g.is_empty), key=lambda g: math.dist(g, q))
                        if all(math.dist(c, o) > 14 for o in lamp_at):
                            put("wall_lamp", c, -side, 0.1, z=height(q + side * max(t[max(curb - 1, 0)], .5)))
                            lamp_at.append(c)
                            put_lamp = True
                if room > 4.2:
                    furniture(q, d, side, t[curb], room, put, free, trees, arms, clear, kind, WALK, count)
                if put_lamp and wide < 6:
                    break
            u += 25.0 if wide > 9 else 21.0
    boxes(r, levels, lines, put, kind, height)
    plates(lines, b, roads, put, {n: i for i, n in enumerate(names)})
    fountains(put, free, kind, WALK, trees)
    out["rails"] = PK.furnish(r, levels, planted, put, height, log)
    out["guests"] = CF.furnish(cafes, put, height, in_lane)
    log("  street furniture: " + ", ".join("%d %s" % (len(out[k]), k) for k in KINDS) + "; %d guests" % len(out["guests"]))
    return out


lamp_at = []


def depth_of_walks(b, levels, area):
    """How wide the sidewalk in front of every wall is (m)."""
    p, q = np.asarray(b["wall_a"])[:, :2], np.asarray(b["wall_b"])[:, :2]
    d = q - p
    d = d / np.maximum(np.hypot(*d.T), 1e-6)[:, None]
    o = np.column_stack([d[:, 1], -d[:, 0]])
    t = np.arange(.5, 12, .25)
    at = ((p + q) / 2)[:, None] + o[:, None] * t[None, :, None]
    c = np.clip(((at[..., 0] - area[0]) * 2).astype(int), 0, levels.kind.shape[1] - 1)
    r = np.clip(((area[3] - at[..., 1]) * 2).astype(int), 0, levels.kind.shape[0] - 1)
    walk = np.isin(levels.kind[r, c], (G.SIDEWALK, G.COURT))
    return np.where(walk.all(axis=1), 12.0, .5 + .25 * np.argmin(walk, axis=1))


def furniture(q, d, side, curb, room, put, free, trees, arms, clear, kind, WALK, count):
    """Benches, columns and newsstands, on wide sidewalks."""
    for what, off, need, gap, every, shift in (("kiosk", 2.3, 7.0, 190, 1, 9.0), ("morris", 1.5, 5.0, 120, 1, 7.0), ("bench", 1.35, 4.2, 14, 1, 11.0)):
        if room < need:
            continue
        for e in (1, -1):
            c = q + side * (curb + off) + d * shift * e
            size = {"kiosk": 1.7, "morris": 1.0, "bench": 1.2}[what]
            if kind(c) not in WALK or kind(c + side * size) not in WALK or kind(c + d * size) not in WALK or kind(c - d * size) not in WALK:
                continue
            if trees.query(c)[0] < size + .3 or arms.query(c)[0] < 4 or not clear(c, size * .75) or not free(c, size):
                continue
            if any(math.dist(c, o) < gap for o in placed.setdefault(what, [])):
                continue
            placed[what].append(c)
            put(what, c, side if what == "kiosk" else -side, size)
            break


placed = {}


def boxes(r, levels, lines, put, kind, height):
    """The booksellers, on the parapets of the quays that have them."""
    under = shapely.union_all([r["water"], r["low"]]).buffer(1).buffer(-1)
    decks = shapely.union_all([g for g, _, _ in r["decks"]]).buffer(5)
    quays = [l for l, n, _ in lines if any(n.lower() == q.lower() for q in QUAYS)]
    near = shapely.union_all(quays).buffer(26) if quays else Point(0, 0)
    area = shapely.box(*r["area"]).buffer(-4)
    edge = under.buffer(.22, join_style="mitre", mitre_limit=2).boundary.intersection(near).intersection(area).difference(decks)
    rng = np.random.default_rng(1859)
    for l in shapely.get_parts(shapely.line_merge(edge)):
        if l.geom_type != "LineString" or l.length < 10:
            continue
        u = 3.0
        k = 0
        while u < l.length - 3:
            a, b = (np.array(l.interpolate(u + e).coords[0]) for e in (-.9, .9))
            c, d = (a + b) / 2, (b - a) / max(math.dist(a, b), 1e-6)
            straight = abs(l.interpolate(u).distance(Point(c))) < .08
            for s in (1, -1):
                out = np.array([-d[1], d[0]]) * s
                if straight and all(kind(c + out * t) in (G.SIDEWALK, G.CURB) for t in (1.3, 1.9)) and kind(c + out * .3) in (G.WALL, G.SIDEWALK):
                    put("books" if rng.random() < .62 else "books_shut", c + out * .12, out, 1.0, z=height(c + out * 1.4) + .92)
                    break
            k += 1
            u += 2.12 if k % 4 else 4.2


def district(p):
    """The arrondissement, or 0 outside the city."""
    code = str(p.get("insee_commune_gauche") or "")
    return int(code[-2:]) if code.startswith("75") else 0


def names_of(lanes):
    """The names on the plates, each with its district. New ones come after those of the last bake (plates.txt): a plate is known by its
    number, so any other order would change the files of all chunks."""
    here = {(name_of(p), district(p)) for _, p, _ in lanes if name_of(p) and (p.get("position_par_rapport_au_sol") or "0") in ("0", "1")}
    known = []
    if os.path.exists(PLATES):
        with open(PLATES, encoding="utf-8") as f:
            known = [(name, int(code)) for code, name in (line.rstrip("\n").split("\t") for line in f)]
    return known + sorted(here - set(known))


def keep(names):
    """Remembers the order of the plates for the next bake."""
    with open(PLATES, "w", encoding="utf-8") as f:
        f.writelines("%d\t%s\n" % (code, name) for name, code in names)


def plates(lines, b, roads, put, names):
    """Name plates on the corners of houses. names: name, district -> its number in the picture."""
    tree = STRtree([l for l, _, _ in lines])
    nodes = cKDTree(np.array([v["center"] for v in roads["nodes"] if v["lights"] != 2]))
    seen = []
    B = b["buildings"]
    for i in np.flatnonzero(np.asarray(b["wall_street"]) > 0):
        p, q = np.asarray(b["wall_a"][i])[:2], np.asarray(b["wall_b"][i])[:2]
        l = math.dist(p, q)
        if l < 4:
            continue
        d = (q - p) / l
        o = np.array([d[1], -d[0]])
        h = B[b["wall_of"][i]]
        if h["floors"] < 1:
            continue
        for e, c in ((0, p + d * .36), (1, q - d * .36)):
            if nodes.query(c)[0] > 24:
                continue
            ray = LineString([c + o * .5, c + o * 24])
            hits = [k for k in tree.query(ray, predicate="intersects") if lines[k][1]]
            if not hits:
                continue
            k = min(hits, key=lambda k: lines[k][0].intersection(ray).distance(Point(c)))
            name = lines[k][1]
            if any(n == name and math.dist(c, s) < 34 for s, n in seen):
                continue
            seen.append((c, name))
            put("plate", c + o * .02, o, 0.0, names[name, district(lines[k][2])], z=h["base"] + h["first"] + .42)


def fountains(put, free, kind, WALK, trees):
    for q in ((651936, 6861716), (652046, 6861592), (652262, 6861640)):
        q = np.array(q, float)
        best = None
        for t in np.arange(0, 14, .5):
            for a in np.arange(0, 6.3, .5):
                c = q + t * np.array([np.cos(a), np.sin(a)])
                if best is None and all(kind(c + np.array(w)) in WALK for w in ((0, 0), (1.5, 0), (-1.5, 0), (0, 1.5), (0, -1.5))) and free(c, 1.0) and trees.query(c)[0] > 1.5:
                    best = c
        if best is not None:
            put("wallace", best, (0, -1), 1.0)


# The streets on most bridges have no name in the survey, so the quay below gave them its own. What stands here is the name of the bridge's outline.
# Footbridges that got their name since 1984 are left out.
BRIDGES = ("Pont d'Austerlitz", "Pont Louis-Philippe", "Pont de Sully", "Pont de la Tournelle", "Pont de l'Archevêché", "Pont de la Concorde", "Pont Alexandre III", "Pont des Invalides",
    "Pont de l'Alma", "Pont d'Iéna", "Pont de Bir-Hakeim", "Pont de Bercy", "Pont de Tolbiac", "Pont National", "Pont de Grenelle", "Pont Mirabeau", "Pont du Garigliano",
    "Pont d'Issy-les-Moulineaux", "Pont Morland", "Pont Royal", "Pont des Arts", "Pont du Carrousel", "Pont au Change", "Pont Neuf", "Pont Notre-Dame", "Pont Marie", "Pont Saint-Louis",
    "Petit Pont", "Pont au Double", "Pont Saint-Michel", "Pont d'Arcole", "Passerelle Debilly", "Passerelle Solférino")
OUTLINES = {"PONT DE L'ARCHEVECHE": "Pont de l'Archevêché", "PONT DE GRENELLE-CADETS DE SAUMUR": "Pont de Grenelle", "PETIT PONT CARDINAL LUSTIGER": "Petit Pont", "PLE DEBILLY": "Passerelle Debilly", "PLE LEOPOLD SEDAR SENGHOR": "Passerelle Solférino"}


def streets(lanes, decks, area, cell=4):
    """In which street one is: per cell the number of a name, from 1 (16 bit), and the names. decks: of ground.py, (outline, line, name)."""
    known = {letters(n): n for n in BRIDGES} | {letters(k): n for k, n in OUTLINES.items()}
    decks = [(d, known[letters(n)]) for d, _, n in decks if letters(n) in known]
    across, down = (area[2] - area[0]) // cell, (area[3] - area[1]) // cell
    lines = [(l, name_of(p)) for l, p, _ in lanes if (p.get("position_par_rapport_au_sol") or "0") in ("0", "1")]
    lines = [(l, n) for l, n in lines if n]
    names = sorted({n for _, n in lines + decks})
    x, y = np.meshgrid(area[0] + (np.arange(across) + .5) * cell, area[3] - (np.arange(down) + .5) * cell)
    at, near = STRtree([l for l, _ in lines]).query_nearest(shapely.points(x.ravel(), y.ravel()), max_distance=60, all_matches=False)
    number = {n: i + 1 for i, n in enumerate(names)}
    out = np.zeros(across * down, "<u2")
    out[at] = [number[lines[k][1]] for k in near]
    for d, n in decks:
        out[shapely.contains_xy(d, x.ravel(), y.ravel())] = number[n]
    return out, names


def glow(rows, area):
    """Light of the lamps on the ground, 1 m per pixel, by the formula of city_lamp() in city_light.gdshaderinc. rows: kind of lamp -> rows of place()."""
    across, down = area[2] - area[0], area[3] - area[1]
    out = np.zeros((down, across), np.float32)
    heads = []
    for k, (hx, hy, hz, power) in HEAD.items():
        for x, y, z, a, *_ in rows[k]:
            px, py = x + math.cos(a) * hz, y + math.sin(a) * hz
            heads.append((px, py, z + hy, power))
            c, r = int(px - area[0]), int(area[3] - py)
            i, j = np.meshgrid(np.arange(max(c - 17, 0), min(c + 18, across)), np.arange(max(r - 17, 0), min(r + 18, down)))
            dx, dy = area[0] + i + .5 - px, area[3] - j - .5 - py
            d = np.sqrt(dx ** 2 + dy ** 2 + hy ** 2)
            near = np.maximum(1 - (d / 17) ** 4, 0)
            rim = np.maximum((1 - np.maximum(hy / d, .3746)) / .6254, 1e-4)
            out[j, i] += power * near ** 2 / np.maximum(d, 1) * (1 - rim ** 1.25) * hy / d
    return np.round(out, 3), np.array(heads)


def names_picture(names, path, font):
    """Keep the texture roughly square. The shader reads the grid from its pixel dimensions. What has no room in the largest texture that graphics cards
    take goes into a second one (names_2.png), whose first plate follows the last of the first one: `ParisPlates` reads both."""
    from PIL import Image, ImageDraw, ImageFont
    W, H = 256, 132
    most = (16384 // W) * (16384 // H)
    second = path.replace("names", "names_2")
    if len(names) > most:
        names_picture(names[most:], second, font)
        names = names[:most]
    elif os.path.basename(path) == "names.png" and os.path.exists(second):
        os.remove(second)
    N = 16
    while H * len(names) > 2 * W * N * N:
        N *= 2
    if W * N > 16384 or H * ((len(names) + N - 1) // N) > 16384:
        raise ValueError("Too many street names for a single texture")
    im = Image.new("L", (W * N, H * ((len(names) + N - 1) // N)))
    d = ImageDraw.Draw(im)
    for i, (name, code) in enumerate(names):
        x, y = (i % N) * W, (i // N) * H
        if code:
            d.text((x + W / 2, y + 23), "%d%s ARR." % (code, "ER" if code == 1 else "E"), fill=255, font=ImageFont.truetype(font, 17), anchor="mm")
        words, rows = name.upper().split(), [name.upper()]
        if len(name) > 13 and len(words) > 1:
            cut = min(range(1, len(words)), key=lambda k: abs(len(" ".join(words[:k])) - len(" ".join(words[k:]))))
            rows = [" ".join(words[:cut]), " ".join(words[cut:])]
        size = 46 if len(rows) == 1 else 38
        while max(d.textlength(t, font=ImageFont.truetype(font, size)) for t in rows) > W - 34:
            size -= 1
        for k, t in enumerate(rows):
            d.text((x + W / 2, y + 78 + (k - (len(rows) - 1) / 2) * 41), t, fill=255, font=ImageFont.truetype(font, size), anchor="mm")
    im.save(path)
    return im.size
