"""The iron around the stairs of the métro, for street_things.py: Guimard's railings, lamps and signs of 1900, the masts of the 1920s, the red signs of the Nord-Sud company,
and what stands on or in every entrance. metro_entrances.py says where they go.

Each model stands on top of the stone kerb (y = 0). A bay is a metre wide, and the game stretches it a little to fit (`stretched` in ParisDetail), so nothing in a bay may depend on its width.
"""
import math

import numpy as np
import shapely
from shapely.geometry import LineString, Point, Polygon, box

from notre_dame import UP, Frame

VERDURE, RUBY, CREAM, INK, DERVAUX, SIGNAL_RED, MILK, SOOT, GLAZED, OPAL, MIMOSA, CHART, NAVY, KERB, STEEL = range(21, 36)       # after those of street_things.py
PAINTED, LAMPGLASS = 3, 11          # styles of paris.gdshader; a lamp whose first number is 1 or more has a colour of its own, and that number is how brightly it shines
FINISH = {
    VERDURE: ((.030, .085, .060), .42, PAINTED), RUBY: ((.72, .085, .008), 2.5, LAMPGLASS), CREAM: ((.60, .50, .22), .35, PAINTED), INK: ((.010, .060, .042), .4, PAINTED),
    DERVAUX: ((.014, .050, .024), .38, PAINTED), SIGNAL_RED: ((.42, .012, .014), 1.0, LAMPGLASS), MILK: ((.72, .70, .62), 2.0, LAMPGLASS), SOOT: ((.012, .013, .012), .4, PAINTED),
    GLAZED: ((.115, .042, .014), .16, PAINTED), OPAL: ((.60, .58, .52), 3.0, LAMPGLASS), MIMOSA: ((.75, .44, .02), 2.0, LAMPGLASS), CHART: ((.56, .55, .48), .3, PAINTED), NAVY: ((.012, .035, .14), .35, PAINTED),
    KERB: ((.52 / 3, .50 / 3, .45 / 3), 0, 0), STEEL: ((.17, .17, .165), .35, PAINTED)}
KINDS = ("guimard_bay", "guimard_stalk", "guimard_arm", "guimard_sign", "metro_rail", "nord_sud_bay", "nord_sud_sign", "dervaux_mast", "osne_mast", "m_mast", "metro_map", "metro_balusters", "metro_lamp", "metro_grille")
F = Frame((0, 0, 0), (0, -1, 0))


def limb(m, points, radii, finish, n=6):
    """A stem through points of the board (x, y[, out]), of another width at each."""
    import monuments
    p = np.array([(*q, 0.0)[:3] for q in points], float)
    monuments.limb(m, F.at(p[:, :2], p[:, 2]), np.broadcast_to(np.asarray(radii, float), len(p)), finish, n)


def bend(points, n=4):
    """A smooth curve through points (Catmull-Rom)."""
    p = np.array([(*q, 0.0)[:3] for q in points], float)
    p = np.vstack([2 * p[0] - p[1], p, 2 * p[-1] - p[-2]])
    out = []
    for a, b, c, d in zip(p[:-3], p[1:-2], p[2:-1], p[3:]):
        for t in np.arange(n) / n:
            out.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return np.array([*out, p[-2]])


def tapered(a, b, n):
    return np.linspace(a, b, n)


def both(m, points, radius, finish, n=5, turns=3):
    """The same stem to the left and to the right."""
    p = bend(points, turns)
    for s in (1, -1):
        limb(m, p * [s, 1, 1], tapered(*radius, len(p)) if isinstance(radius, tuple) else radius, finish, n)


# --- Guimard, 1900 --------------------------------------------------------------------------------

def guimard_bay(m):
    """A shield like the back of a beetle between two stems, under a rail that rises and falls."""
    for x in (-.5, .5):
        s = -np.sign(x)
        p = bend([(x, -.02), (x + s * .012, .30), (x, .62), (x, .98)], 3)
        limb(m, p, [.042, .032, .024, .021, .021, .022, .023, .025, .034, .046], VERDURE, 5)
        limb(m, bend([(x + s * .01, .20), (x + s * .10, .45), (x + s * .20, .60)], 3), tapered(.016, .010, 7), VERDURE, 4)
        limb(m, bend([(x, .86), (x + s * .09, .80), (x + s * .20, .845)], 3), tapered(.018, .012, 7), VERDURE, 4)
    limb(m, bend([(-.5, .95), (-.25, .905), (0, .925), (.25, .905), (.5, .95)], 2), .024, VERDURE, 5)
    limb(m, [(-.5, .10), (.5, .10)], .016, VERDURE, 4)
    half = [(0, .13), (.085, .15), (.16, .235), (.215, .37), (.255, .54), (.275, .68), (.255, .80), (.20, .865), (.125, .855), (.06, .815), (0, .80)]
    c = bend(half, 2)[:, :2]
    shield = Polygon(np.vstack([c, c[::-1] * [-1, 1]])).buffer(0)
    hollow = Polygon([(.055, .30), (.125, .36), (.165, .52), (.12, .60), (.06, .55), (.045, .42)]).buffer(.012, quad_segs=2)
    holes = shapely.union_all([hollow, shapely.affinity.scale(hollow, -1, 1, origin=(0, 0))])
    m.relief(F, shield.difference(holes), -.014, .014, VERDURE, back=True)
    limb(m, np.vstack([c, (c[::-1] * [-1, 1])[1:]]), .019, VERDURE, 4)
    for z in (.016, -.016):                       # the ribs of the shield, on both sides
        both(m, [(.0, .16, z), (.035, .36, z), (.030, .56, z), (.085, .70, z), (.17, .73, z), (.19, .66, z)], (.013, .009), VERDURE, 3, 2)
        both(m, [(.03, .60, z), (.0, .72, z), (.035, .79, z)], .009, VERDURE, 3, 2)


def guimard_stalk(m):
    """One of the two stems at the mouth, with its red lamp like a flower about to open. It leans over the stairs (to the right)."""
    m.lathe((0, 0, 0), [(.17, -.34), (.17, -.02), (.135, .06), (.105, .25), (.082, .6)], 8, VERDURE)
    trunk = bend([(0, .4), (-.012, 1.2), (.010, 2.1), (-.030, 3.0), (-.020, 3.55), (.075, 3.90), (.24, 4.02), (.36, 3.95)], 4)
    limb(m, trunk, np.interp(np.arange(len(trunk)), [0, 8, 16, 22, len(trunk) - 1], [.078, .060, .052, .046, .036]), VERDURE, 8)
    for z, x in ((.05, .055), (-.05, .055), (.0, -.075)):
        p = bend([(x, .05, z), (x * .75, .9, z * 1.1), (x * 1.15, 1.9, z * .9), (x * .5, 2.8, z), (x * .3 - .02, 3.45, z * .7)], 4)
        limb(m, p, tapered(.036, .016, len(p)), VERDURE, 5)
    for z in (.045, -.045):                       # the leaf that carries the lamp
        limb(m, bend([(-.03, 3.30, z), (.02, 3.75, z * 1.6), (.16, 4.10, z * 1.9), (.36, 4.13, z * 1.6), (.50, 3.98, z * .4)], 3), tapered(.026, .014, 13), VERDURE, 5)
    d = np.array([.52, -.86])                     # the way the flower looks: down and over the stairs
    at, e = np.array([.36, 3.98]), np.array([.86, .52])
    ring = lambda s, r, k=8: [np.array([*(at + d * s + e * r * math.cos(a)), r * 1.05 * math.sin(a)]) for a in np.arange(k + 1) * 2 * math.pi / k]
    middle = np.array([*(at + d * .12), 0.0])
    for shape, finish in (([(0, .03), (.03, .10), (.10, .150), (.16, .155)], VERDURE), ([(.13, .142), (.22, .150), (.31, .120), (.37, .060), (.385, 0)], RUBY)):
        rows = np.array([ring(s, r) for s, r in shape])
        q = np.stack([rows[:-1, :-1], rows[:-1, 1:], rows[1:, 1:], rows[1:, :-1]], axis=2).reshape(-1, 4, 3)
        p = F.at(q[..., :2].reshape(-1, 2), q[..., 2].ravel()).reshape(q.shape)
        n = p - F.at(middle[None, :2], [0.0])[0]
        m.quads(p, n / np.linalg.norm(n, axis=2, keepdims=True), finish)
    for a in np.arange(4) * math.pi / 2 + .4:     # four ribs over the glass
        rib = [np.array([*(at + d * s + e * r * math.cos(a)), r * 1.05 * math.sin(a)]) for s, r in ((.12, .155), (.22, .160), (.31, .130), (.385, .055))]
        limb(m, rib, .009, VERDURE, 4)


def guimard_arm(m):
    """From a stalk to the sign: two stems that part and meet again. As long as the game makes it."""
    limb(m, bend([(0, 2.30), (.10, 2.80), (.42, 3.13), (1, 3.24)], 4), tapered(.040, .030, 13), VERDURE)
    limb(m, bend([(0, 1.95), (.15, 2.50), (.55, 2.83), (1, 2.90)], 4), tapered(.030, .020, 13), VERDURE, 5)
    limb(m, bend([(.30, 2.71), (.40, 2.92), (.36, 3.09)], 3), .014, VERDURE, 4)


def guimard_sign(m):
    c = bend([(-.80, 3.20), (-.70, 3.285), (-.35, 3.295), (0, 3.335), (.35, 3.295), (.70, 3.285), (.80, 3.20), (.80, 2.98), (.70, 2.895), (.35, 2.885), (0, 2.855), (-.35, 2.885), (-.70, 2.895), (-.80, 2.98)], 3)[:, :2]
    plate = Polygon(c).buffer(0)
    m.relief(F, plate, -.028, .028, CREAM, back=True)
    limb(m, np.vstack([c, c[:1]]), .026, VERDURE, 5)
    for G in (F, Frame((0, 0, 0), (0, 1, 0))):
        word(m, G, "METROPOLITAIN", 0, 2.985, .032, .205, INK, .118, .028)
        m.relief(G, LineString([(-.55, 3.255), (.55, 3.255)]).buffer(.006), .028, .032, INK, sides=False)
        m.relief(G, LineString([(-.55, 2.935), (.55, 2.935)]).buffer(.006), .028, .032, INK, sides=False)


# Letters as strokes on a field of 6 × 10.
STROKES = {
    "A": [[(0, 0), (0, 7), (3, 10), (6, 7), (6, 0)], [(0, 4), (6, 4)]], "E": [[(6, 10), (0, 10), (0, 0), (6, 0)], [(0, 5), (4.6, 5)]], "I": [[(3, 10), (3, 0)]], "L": [[(0, 10), (0, 0), (5.4, 0)]],
    "M": [[(0, 0), (0, 10), (3, 5), (6, 10), (6, 0)]], "N": [[(0, 0), (0, 10), (6, 0), (6, 10)]], "O": [[(0, 1.4), (0, 8.6), (1.4, 10), (4.6, 10), (6, 8.6), (6, 1.4), (4.6, 0), (1.4, 0), (0, 1.4)]],
    "P": [[(0, 0), (0, 10), (4.8, 10), (6, 9), (6, 6), (4.8, 5), (0, 5)]], "R": [[(0, 0), (0, 10), (4.8, 10), (6, 9), (6, 6), (4.8, 5), (0, 5)], [(3, 5), (6, 0)]], "T": [[(0, 10), (6, 10)], [(3, 10), (3, 0)]]}


def word(m, G, text, x, y, out, high, finish, advance, thick, stencil=False):
    """Letters `high` tall, centred on x, `advance` apart (m)."""
    wide = min(advance * .74, high * .62)
    for i, letter in enumerate(text):
        at = x + (i - (len(text) - 1) / 2) * advance - wide / 2
        for path in STROKES[letter]:
            line = LineString(np.array(path) * [wide / 6, high / 10] + [at, y])
            shape = line.buffer(thick / 2, cap_style="flat" if stencil else "square", join_style="mitre", mitre_limit=1.25, quad_segs=1)
            m.relief(G, shape, out - .002, out, finish, sides=False)


# --- The railing of most stations, and the masts ----------------------------------------------------

def metro_rail(m):
    """Dervaux's railing: two flat rails above, one below, bars in pairs."""
    for y0, y1, d in ((.93, .975, .030), (.795, .815, .014), (.085, .110, .014)):
        m.relief(F, box(-.5, y0, .5, y1), -d, d, DERVAUX, back=True)
    for x in (-.5, .5):
        m.relief(F, box(x - .022, -.02, x + .022, .955), -.022, .022, DERVAUX, back=True)
    for x in (-.375, -.125, .125, .375):
        for s in (-1, 1):
            m.relief(F, box(x + s * .042 - .009, .10, x + s * .042 + .009, .80), -.009, .009, DERVAUX, back=True)
        m.relief(F, box(x - .012, .815, x + .012, .93), -.009, .009, DERVAUX, back=True)


def globe(m, y, r, finish=OPAL, sides=12):
    a = np.linspace(-1.25, 1.35, 7)
    m.lathe((0, 0, 0), [(r * math.cos(t), y + r * math.sin(t)) for t in a], sides, finish)


def dervaux_mast(m):
    """1924: a fluted green post, a red box with METRO in white, and a globe."""
    m.lathe((0, 0, 0), [(.15, -.34), (.15, .02), (.115, .06), (.105, .34), (.075, .40), (.070, .46), (.058, .52), (.050, 2.62), (.075, 2.66), (.055, 2.74), (.10, 2.86), (.115, 2.93)], 8, DERVAUX, True, math.pi / 8)
    m.relief(F, box(-.50, 2.93, .50, 3.32), -.105, .105, DERVAUX, back=True)
    for s in (-1, 1):                             # the scrolls at its ends
        limb(m, [(s * .50, 2.93), (s * .52, 3.34)], [.030, .030], DERVAUX, 6)
        limb(m, bend([(s * .52, 3.32), (s * .555, 3.36), (s * .52, 3.395), (s * .485, 3.365)], 2), .018, DERVAUX, 5)
    m.block(F, -.14, .14, 3.32, 3.39, -.09, .09, DERVAUX)
    for G in (F, Frame((0, 0, 0), (0, 1, 0))):
        m.relief(G, box(-.445, 2.975, .445, 3.275), .105, .109, SIGNAL_RED, sides=False)
        word(m, G, "METRO", 0, 3.015, .113, .215, MILK, .172, .034, True)
    m.lathe((0, 0, 0), [(.095, 3.39), (.050, 3.45), (.060, 3.56), (.105, 3.68), (.120, 3.72), (.105, 3.75)], 6, DERVAUX, True)
    globe(m, 3.92, .185)
    m.lathe((0, 0, 0), [(.115, 4.055), (.100, 4.10), (.055, 4.15), (.050, 4.24), (.030, 4.26), (0, 4.30)], 6, DERVAUX, True)
    for a in (0, math.pi):
        limb(m, bend([(.125 * math.cos(a), 3.73), (.205 * math.cos(a), 3.92), (.115 * math.cos(a), 4.10)], 3), .010, DERVAUX, 4)


def curl(at, r, start, turn, n=9):
    """A scroll that winds up: points around `at`, from radius r inwards."""
    t = np.linspace(0, 1, n)
    a = start + turn * t
    return np.column_stack([at[0] + r * (1 - .72 * t) * np.cos(a), at[1] + r * (1 - .72 * t) * np.sin(a)])


def osne_mast(m):
    """Around 1920, cast by the Val d'Osne: black, with scrolls all around the red field."""
    m.lathe((0, 0, 0), [(.16, -.34), (.16, .03), (.12, .07), (.10, .30), (.125, .35), (.075, .44), (.055, .75), (.075, .79), (.045, .85), (.040, 2.35), (.070, 2.40), (.045, 2.46), (.085, 2.62), (.055, 2.70)], 8, SOOT)
    m.relief(F, box(-.53, 2.84, .53, 3.22), -.045, .045, SOOT, back=True)
    for G in (F, Frame((0, 0, 0), (0, 1, 0))):
        m.relief(G, box(-.485, 2.88, .485, 3.18), .045, .049, SIGNAL_RED, sides=False)
        word(m, G, "METRO", 0, 2.92, .053, .215, MILK, .188, .030, True)
    for sx in (1, -1):
        for y, sy in ((3.22, 1), (2.84, -1)):
            for at, r, a, turn in (((.115, .05), .055, math.pi, -5.2), ((.27, .055), .055, 0, 5.2), ((.43, .05), .050, math.pi, -5.2), ((.575, .01), .060, math.pi * .5, -5.6)):
                p = curl(at, r, a, turn)
                limb(m, [(sx * u, y + sy * v) for u, v in p], tapered(.013, .009, len(p)), SOOT, 4)
        limb(m, bend([(sx * .54, 2.86), (sx * .60, 2.95), (sx * .575, 3.03), (sx * .60, 3.11), (sx * .54, 3.20)], 2), .013, SOOT, 4)
        limb(m, bend([(sx * .03, 2.62), (sx * .10, 2.72), (sx * .24, 2.74), (sx * .33, 2.82)], 3), .013, SOOT, 4)
    m.lathe((0, 0, 0), [(.05, 3.20), (.075, 3.27), (.035, 3.33), (.045, 3.42), (.095, 3.50), (.110, 3.55)], 8, SOOT)
    globe(m, 3.72, .185)
    m.lathe((0, 0, 0), [(.125, 3.84), (.135, 3.88), (.085, 3.95), (.050, 3.98), (.060, 4.03), (.025, 4.07), (.035, 4.11), (0, 4.18)], 8, SOOT)
    m.buds([[.11 * math.cos(a), .11 * math.sin(a), 3.92] for a in np.arange(6) * math.pi / 3], (.026, .026, .05), SOOT)
    for a in (0, math.pi):
        limb(m, bend([(.10 * math.cos(a), 3.55), (.205 * math.cos(a), 3.72), (.12 * math.cos(a), 3.88)], 3), .009, SOOT, 4)


def m_mast(m):
    """The 1970s: a yellow M on a steel post."""
    m.relief(F, box(-.045, -.34, .045, 2.9), -.045, .045, STEEL, back=True)
    m.block(F, -.42, .42, 2.86, 2.90, -.045, .045, STEEL)
    M = LineString([(-.33, 2.98), (-.33, 3.62), (0, 3.22), (.33, 3.62), (.33, 2.98)])
    m.relief(F, M.buffer(.085, cap_style="flat", join_style="mitre", quad_segs=1), -.06, .06, MIMOSA, back=True)
    m.relief(F, M.buffer(.105, cap_style="square", join_style="mitre", quad_segs=1).difference(M.buffer(.085, cap_style="flat", join_style="mitre", quad_segs=1)), -.07, .07, STEEL, back=True)
    m.block(F, -.32, .32, 2.89, 2.98, -.03, .03, STEEL)


# --- The Nord-Sud company, 1910 ---------------------------------------------------------------------

def nord_sud_bay(m):
    """Wrought scrolls between piers of brown glazed tiles."""
    for x in (-.5, .5):
        m.relief(F, box(x - .025, -.02, x + .025, .97), -.025, .025, DERVAUX, back=True)
    for y in (.13, .74, .90):
        m.relief(F, box(-.5, y - .014, .5, y + .014), -.016, .016, DERVAUX, back=True)
    for x in np.arange(-.375, .4, .125):
        m.relief(F, box(x - .008, .744, x + .008, .90), -.008, .008, DERVAUX, back=True)
    for sx in (1, -1):
        for at, r, a, turn in (((.14, .30), .115, math.pi, 5.6), ((.36, .30), .105, 0, -5.6), ((.14, .58), .115, math.pi, -5.6), ((.36, .58), .105, 0, 5.6)):
            p = curl(at, r, a, turn, 11)
            limb(m, p * [sx, 1], tapered(.012, .008, len(p)), DERVAUX, 4)
        m.relief(F, box(sx * .245 - .008, .13, sx * .245 + .008, .74), -.008, .008, DERVAUX, back=True)


def nord_sud_sign(m):
    """METROPOLITAIN in white on red, in a frame with rings, on two posts."""
    for s in (-1, 1):
        m.lathe(F.at([[s * .62, 0]], [0.0])[0], [(.10, -.34), (.10, .06), (.06, .10), (.045, .16), (.032, 2.55), (.028, 3.40), (.040, 3.44), (.026, 3.48)], 8, DERVAUX)
        ring = Point(s * .62, 3.58).buffer(.12, quad_segs=4).difference(Point(s * .62, 3.58).buffer(.09, quad_segs=4))
        m.relief(Frame(F.at([[s * .62, 0]], [0.0])[0] - F.r * s * .62, F.n), ring, -.015, .015, DERVAUX, back=True)
        limb(m, bend([(s * .62, 2.62), (s * .74, 2.56), (s * .80, 2.66), (s * .72, 2.70)], 3), .012, DERVAUX, 4)
    m.relief(F, box(-1.02, 2.78, 1.02, 3.24), -.05, .05, DERVAUX, back=True)
    for G in (F, Frame((0, 0, 0), (0, 1, 0))):
        m.relief(G, box(-.99, 2.81, .99, 3.21), .05, .054, SIGNAL_RED, sides=False)
        word(m, G, "METROPOLITAIN", 0, 2.885, .058, .25, MILK, .142, .028, True)
    c = np.array([(-1.10, 2.76), (-1.04, 2.70), (1.04, 2.70), (1.10, 2.76), (1.10, 3.26), (1.04, 3.32), (-1.04, 3.32), (-1.10, 3.26), (-1.10, 2.76)])
    limb(m, c, .013, DERVAUX, 4)
    for x in (-.85, -.30, .30, .85):
        for y in (2.74, 3.28):
            hoop = Point(x, y).buffer(.036, quad_segs=2)
            m.relief(F, hoop.difference(Point(x, y).buffer(.022, quad_segs=2)), -.008, .008, DERVAUX, back=True)


# --- What every entrance has ------------------------------------------------------------------------

def metro_map(m):
    """The map of the network in its frame, above the railing. It looks at whoever comes to the stairs."""
    for x in (-.50, .50):
        m.relief(F, box(x - .022, -.02, x + .022, 2.30), -.022, .022, DERVAUX, back=True)
    m.relief(F, box(-.56, 1.12, .56, 2.34), -.035, .035, DERVAUX, back=True)
    for G, side in ((F, 1), (Frame((0, 0, 0), (0, 1, 0)), -1)):
        m.relief(G, box(-.50, 1.16, .50, 2.08), .035, .037, CHART, sides=False)
        m.relief(G, box(-.52, 2.12, .52, 2.30), .035, .037, NAVY, sides=False)
        word(m, G, "METRO", 0, 2.155, .040, .11, MILK, .115, .020)
        rng = np.random.default_rng(14)
        edge = Point(0, 1.62).buffer(.33)
        m.relief(G, shapely.affinity.scale(edge, 1.28, 1.0).difference(shapely.affinity.scale(edge, 1.24, .97)), .037, .038, STEEL, sides=False)
        for k, finish in enumerate((SIGNAL_RED, NAVY, MIMOSA, DERVAUX, SOOT, CREAM, GLAZED, NAVY, RUBY, DERVAUX)):         # the lines, as good as one sees them from two metres away
            a = rng.uniform(0, math.pi) + k * .9
            v = np.array([math.cos(a), math.sin(a)])
            o = np.array([-v[1], v[0]]) * rng.uniform(-.14, .14)
            bent = o + np.array([-v[1], v[0]]) * rng.uniform(-.10, .10)
            line = LineString(np.array([o - v * .33, bent - v * .12, bent + v * .12, o + v * .33]) * [1.22, 1.0] + [0, 1.62])
            m.relief(G, line.buffer(.0075, quad_segs=1), .038, .0385 + k * .0003, finish, sides=False)


def metro_balusters(m):
    """The stone balustrade of the great squares."""
    m.block(F, -.5, .5, -.02, .12, -.15, .15, KERB)
    m.relief(F, box(-.5, .80, .5, .97), -.17, .17, KERB, back=True)
    m.quads([F.at(np.array([[-.5, .97], [.5, .97], [.5, .97], [-.5, .97]]), [.17, .17, -.17, -.17]), F.at(np.array([[-.5, .80], [.5, .80], [.5, .80], [-.5, .80]]), [.17, .17, -.17, -.17])], [UP, -UP], KERB)
    m.relief(F, box(-.5, -.02, .5, .12), -.15, -.14, KERB, front=False, back=True)
    for x in (-.375, -.125, .125, .375):
        m.lathe((x, 0, 0), [(.075, .12), (.075, .16), (.050, .20), (.085, .36), (.075, .46), (.040, .60), (.040, .68), (.065, .73), (.070, .80)], 6, KERB)


def metro_lamp(m):
    """One of the round lamps in the lintel. y = 0 is its middle, it looks along the stairs."""
    r = .125
    ring = Point(0, 0).buffer(r + .035, quad_segs=3).difference(Point(0, 0).buffer(r - .01, quad_segs=3))
    m.relief(F, ring, 0, .05, SOOT)
    a = np.arange(11) * 2 * math.pi / 10
    rows = np.array([[(r * k * math.cos(t), r * k * math.sin(t), .04 + z) for t in a] for k, z in ((1, 0), (.86, .055), (.5, .095), (0, .11))])
    q = np.stack([rows[:-1, :-1], rows[:-1, 1:], rows[1:, 1:], rows[1:, :-1]], axis=2).reshape(-1, 4, 3)
    n = q - [0, 0, .0]
    p = F.at(q[..., :2].reshape(-1, 2), q[..., 2].ravel()).reshape(q.shape)
    v = F.at(n[..., :2].reshape(-1, 2), n[..., 2].ravel()).reshape(q.shape)
    m.quads(p, v / np.linalg.norm(v, axis=2, keepdims=True), OPAL)


def metro_grille(m):
    """The folding lattice that closes a corridor. 1 m wide, 2.2 m high."""
    for x in np.linspace(-.5, .5, 9):
        m.relief(F, box(x - .008, 0, x + .008, 2.2), -.008, .008, STEEL, back=True)
    for y in np.arange(.05, 2.0, .41):
        for s in (-1, 1):
            for x in np.linspace(-.5, .25, 4):
                a = np.array([(x if s > 0 else -x, y), (x + .25 if s > 0 else -x - .25, y + .40)])
                m.relief(F, LineString(a).buffer(.006, cap_style="flat"), s * .010 - .002, s * .010 + .002, STEEL, sides=False, back=True)


def model(kind, m):
    globals()[kind](m)
