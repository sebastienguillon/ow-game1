"""Two memorials and a tower for bake.py: the Mémorial des Martyrs de la Déportation (Pingusson, 1962) at the tip of the Île de la Cité, whose court one can walk down to, the Tomb of the Unknown Jewish Martyr
(Persitz and Goldberg, 1956; today the Mémorial de la Shoah) as it was before the wall of names, and the Tour Jean-sans-Peur, what is left of the palace of the dukes of Burgundy (1411).

The court lies 4.8 m below the lawn. The ground there is cut away like the pit of the Halles (monuments_centre.PITS), its floor and stairs are in walks(), its walls too: those that bake.py makes begin only 2 m below the street.
Measured: the outlines and the levels of roof, lawn and court (laser scan). From photos: the rest.
"""
import math

import numpy as np
import shapely
from shapely.geometry import LineString, Point, Polygon, box

import figures
import fronts as FR
import monuments_centre as MC
import palaces as PA
import pedestals as PD
from churches_west import TRAVERTINE
from fire_stations import GATE_GREEN
from louvre import BRONZE, CLAY, flat
from monuments_east import BRICK
from monuments_south import CONCRETE
from notre_dame import DARK, GLASS, IRON, STONE, Frame, wall
from pedestals import BACK, FRONT, LEFT, RIGHT, UP, circle, moulded, slab, turned
from towers import BROWN, SMOKE

USES = (figures, PD, FR)
TILE = 7


# --- Mémorial de la Déportation --------------------------------------------------------------------------------------------------------------

# In metres around (652478, 6861495), u to the east, v to the north. OUTER: concrete over the crypt; COURT: the sunken place; STAIR: the slot that leads down.
OUTER = Polygon([(11.8, 14.1), (6.2, 12.1), (-2.7, 7.9), (-8.1, -7.0), (15.7, -14.9), (17.8, -15.1), (19.8, -14.0), (20.6, -12.7), (21.1, -11.1), (21.2, -9.3)])
COURT = Polygon([(9.3, 3.3), (4.2, 1.5), (1.5, -6.8), (14.0, -10.9), (17.1, -7.5), (14.7, -6.1), (10.95, 3.3)])
STAIR = Polygon([(9.3, 3.3), (10.95, 3.3), (7.32, 12.55), (6.05, 12.05)])
TOP, FLOOR = .95, -4.8


def boards_of(shape):
    """(board, length) of every side of a plan, seen from outside: x from 0 to its length."""
    c = np.array(shapely.geometry.polygon.orient(shape, 1.0).exterior.coords)
    for a, b in zip(c[:-1], c[1:]):
        d = (b - a) / math.dist(a, b)
        yield Frame((*a, 0), (d[1], -d[0], 0)), math.dist(a, b)


def deportation(m, plans):
    pit = COURT.union(STAIR.buffer(.001)).buffer(0)
    flat(m, OUTER.difference(pit), TOP, CONCRETE)
    for F, l in boards_of(OUTER):
        q = box(0, -7.8, l, TOP).difference(gap(F, l))
        m.relief(F, q, -.02, 0, CONCRETE, sides=False)
    for F, l in boards_of(pit):                                            # from inside: the boards look the other way
        G = Frame(tuple(F.at([l, 0], 0)), tuple(-F.n))
        if shapely.LineString([F.at([0, 0], 0)[:2], F.at([l, 0], 0)[:2]]).interpolate(.5, normalized=True).distance(OUTER.exterior) < .3:
            continue                                                       # the way in
        m.relief(G, box(0, FLOOR - .1, l, TOP), -.02, 0, CONCRETE, sides=False)
        for x in np.arange(1.2, l - .3, 1.25):                             # the marks of the formwork
            m.relief(G, box(x - .012, FLOOR, x + .012, TOP), 0, .004, SMOKE, sides=False)
    flat(m, COURT, FLOOR, STONE)
    for k in range(-8, 14, 2):                                             # joints of the paving
        g = shapely.LineString([(-10, k - 14), (30, k + 2)]).buffer(.02).intersection(COURT.buffer(-.02))
        for q in shapely.get_parts(g):
            if q.area > .01:
                flat(m, q, FLOOR + .006, SMOKE)
    # The stairs: 28 steps between walls that lean on one.
    a, b, c, d = (np.array(q) for q in ((6.05, 12.05), (7.32, 12.55), (10.95, 3.3), (9.3, 3.3)))
    for k in range(28):
        t, s = k / 28, (k + 1) / 28
        q = [a + (d - a) * t, b + (c - b) * t, b + (c - b) * s, a + (d - a) * s]
        y = FLOOR * (k + 1) / 28
        flat(m, Polygon(q), y, STONE)
        l = math.dist(q[0], q[1])
        w = (q[1] - q[0]) / l
        m.relief(Frame((*q[0], 0), (w[1], -w[0], 0)), box(0, y, l, y - FLOOR / 28), -.01, 0, STONE, sides=False)
    # The gate stands open against the wall.
    F = next(F for F, l in boards_of(pit) if 9 < l < 10.3 and F.o[0] > 9)
    G = Frame(tuple(F.at([9.4, 0], 0)), tuple(-F.n))
    for x in np.linspace(0, 1.05, 8):
        m.block(G, x - .014, x + .014, -.45, .9, .03, .06, IRON)
    for y in (-.45, .87):
        m.block(G, 0, 1.05, y, y + .035, .03, .06, IRON)
    # To the river: a low opening with a grille, and above it black points like a portcullis.
    F, l = next((F, l) for F, l in boards_of(COURT) if abs(F.o[0] - 14.0) < .1)
    G = Frame(tuple(F.at([l, 0], 0)), tuple(-F.n))
    m.relief(G, box(l / 2 - 1.5, FLOOR + .75, l / 2 + 1.5, FLOOR + 2.35), 0, .01, DARK)
    for x in np.linspace(-1.45, 1.45, 14):
        m.block(G, l / 2 + x - .02, l / 2 + x + .02, FLOOR + .75, FLOOR + 2.35, .01, .06, IRON)
    for y in np.linspace(.75, 2.35, 8):
        m.block(G, l / 2 - 1.5, l / 2 + 1.5, FLOOR + y - .02, FLOOR + y + .02, .01, .06, IRON)
    for x, y, w, h, z in ((-1.35, 2.6, .5, 1.9, .5), (-.6, 2.3, .55, 2.6, .8), (.25, 2.5, .6, 2.2, .55), (1.05, 2.4, .5, 2.7, .85), (-.15, 3.2, .4, 1.3, 1.1)):
        q = np.array([[x - w / 2, y + h], [x + w / 2, y + h * .92], [x + w * .1, y]]) + [l / 2, FLOOR]
        m.relief(G, Polygon(q), z, z + .05, IRON, back=True)
    # The way into the crypt: a crack between two blocks.
    F, l = next((F, l) for F, l in boards_of(COURT) if abs(F.o[0] - 9.3) < .1)
    G = Frame(tuple(F.at([l, 0], 0)), tuple(-F.n))
    x = l / 2
    m.relief(G, box(x - .36, FLOOR, x + .36, FLOOR + 2.7), 0, .012, DARK)
    for e in (-1, 1):
        x0, x1 = sorted((x + e * .36, x + e * 1.75))
        m.block(G, x0, x1, FLOOR, FLOOR + 3.4, 0, .85, CONCRETE)
    m.block(G, x - 1.75, x + 1.75, FLOOR + 2.7, FLOOR + 3.4, 0, .3, CONCRETE)
    # The words on the side of the lawn, dark red and as if scratched in.
    F, l = next((F, l) for F, l in boards_of(OUTER) if abs(F.o[0] + 2.7) < .1)
    FR.letters(m, F, "MARTYRS FRANCAIS", 3.6, .56, .27, .008, .004, .16, CLAY)
    FR.letters(m, F, "DE LA DEPORTATION", 3.6, .17, .27, .008, .004, .16, CLAY)
    FR.letters(m, F, "1945", 11.6, .2, .52, .008, .004, .16, CLAY)
    return OUTER.difference(pit.buffer(.02, join_style="mitre"))


def gap(F, l):
    """The part of an outer wall that the stairs pass through."""
    a, b = F.at([0, 0], 0)[:2], F.at([l, 0], 0)[:2]
    g = LineString([a, b]).buffer(.03).intersection(STAIR)
    if g.area < .005:
        return Polygon()
    t = [shapely.line_locate_point(LineString([a, b]), Point(p)) for p in g.exterior.coords]
    return box(min(t), -9, max(t), 9)


def pit_of():
    """Where the ground is open (Lambert 93)."""
    x, y, *_ = PLACES["deportation"]
    return shapely.affinity.translate(COURT.union(STAIR.buffer(.001)).buffer(0), x, y)


def walks(name):
    """Floor, stairs and walls of the court: quads in Lambert 93."""
    if name != "deportation":
        return np.zeros((0, 4, 3))
    x, y, _, ground, _ = PLACES[name]
    t = shapely.get_coordinates(shapely.get_parts(shapely.constrained_delaunay_triangles(COURT))).reshape(-1, 4, 2)[:, :3]
    out = [np.column_stack([q[[0, 1, 2, 2]], np.full(4, FLOOR)]) for q in t]
    out.append(np.array([(6.05, 12.05, 0), (7.32, 12.55, 0), (10.95, 3.3, FLOOR), (9.3, 3.3, FLOOR)]))
    for F, l in boards_of(COURT.union(STAIR.buffer(.001)).buffer(0)):
        if F.o[1] > 11.9 and l < 1.6:
            continue
        out.append(F.at([[0, FLOOR - .5], [l, FLOOR - .5], [l, TOP + 1.0], [0, TOP + 1.0]], np.zeros(4)))
    return np.array(out) + [x, y, ground]


# --- Mémorial de la Shoah --------------------------------------------------------------------------------------------------------------------

def shoah(m, plans):
    """u: towards the street, the origin at the foot of the white front."""
    deep, half, foot, top = 10.6, 7.15, 4.3, 18.9
    F = FRONT
    m.relief(F, box(-half, foot, half, top), -.4, 0, TRAVERTINE)
    for k in range(1, 15):                                                 # joints of the slabs
        m.relief(F, box(-half, foot + k * 1.0 - .008, half, foot + k * 1.0 + .008), 0, .003, STONE, sides=False)
    for k, l in enumerate(("DEVANT LE MARTYR JUIF INCONNU", "INCLINE TON RESPECT TA PIETE", "POUR TOUS LES MARTYRS", "CHEMINE EN PENSEE AVEC EUX", "LE LONG DE LEUR VOIE DOULOUREUSE", "ELLE TE CONDUIRA AU PLUS HAUT SOMMET", "DE JUSTICE ET DE VERITE")):
        FR.letters(m, F, l, 0, 16.6 - .62 * k, .3, .012, .008, .13, SMOKE)
    for e in (1, -1):                                                      # two triangles of bronze, laid through each other
        p = [np.array([1.0 * math.cos(a), 1.0 * math.sin(a) * 1.05]) for a in (np.array([90, 210, 330]) * e) * math.pi / 180]
        for a, b in zip(p, p[1:] + p[:1]):
            m.relief(F.moved(y=7.6), LineString([a, b]).buffer(.055, cap_style="square"), .14 + .03 * e, .2 + .03 * e, GATE_GREEN, back=True)
    # The ground floor stands back: dark glass, and three gates of iron.
    m.relief(F, box(-half, 0, half, foot), -1.6, -1.5, DARK)
    m.block(F, -half, half, foot - .5, foot, -1.6, 0, SMOKE)
    for x in np.linspace(-half + .25, half - .25, 5):
        m.block(F, x - .22, x + .22, 0, foot - .5, -1.5, -.05, SMOKE)
    for c in (-3.33, 0, 3.33):
        for x in np.arange(-1.2, 1.21, .2):
            m.block(F, c + x - .015, c + x + .015, .1, foot - .55, -1.0, -.96, IRON)
        for y in (.1, 1.2, 2.5, foot - .6):
            m.block(F, c - 1.25, c + 1.25, y, y + .06, -1.02, -.94, IRON)
        for x in (-.8, -.4, .4, .8):
            m.relief(F.moved(x=c + x, y=1.85), Point(0, 0).buffer(.17, 4).difference(Point(0, 0).buffer(.12, 4)), -1.0, -.95, IRON, back=True)
    # The sides: a lattice of stone from top to bottom.
    for G, x0, x1 in ((LEFT, 0, deep), (RIGHT, -deep, 0)):
        W = G.moved(z=half)
        m.relief(W, box(x0, 0, x1, top), -.45, -.4, SMOKE)
        for x0_, x1_, y0, y1 in ((x0, x1, 0, foot), (x0, x1, top - 1.0, top), (x0, x0 + .5, foot, top), (x1 - .5, x1, foot, top)):
            m.block(W, x0_, x1_, y0, y1, -.4, 0, TRAVERTINE)
        n, r = 11, 15
        w, h = (deep - 1.0) / n, (top - 1.0 - foot) / r
        for i in range(n):
            for j in range(r):
                c = Polygon([(0, -h / 2), (w / 2, 0), (0, h / 2), (-w / 2, 0)])
                m.relief(W.moved(x=x0 + .5 + (i + .5) * w, y=foot + (j + .5) * h), c.difference(shapely.affinity.scale(c, .68, .68)), -.3, -.02, TRAVERTINE)
    m.relief(BACK.moved(z=deep), box(-half, 0, half, top), -.3, 0, STONE)
    body = slab(deep / 2, half, o=(-deep / 2, 0))
    m.strip(FRONT, -half, half, [(-.4, top), (0, top), (0, top + .12), (-.4, top + .12)], TRAVERTINE)
    flat(m, Polygon(body), top + .05, CONCRETE)
    m.block(turned(0, (-7.0, 0)), -3.5, 3.5, top, top + 2.2, -1.8, 1.8, STONE)
    # The bronze drum with the names of the camps and of the ghetto of Warsaw.
    o = np.array([8.5, -5.6])
    m.lathe((*o, 0), [(2.2, 0), (2.2, .15), (1.9, .2), (1.88, .5), (2.0, .55), (1.96, 2.6), (2.05, 2.7), (2.05, 2.85), (1.7, 2.9), (1.5, 2.6), (0, 2.6)], 36, GATE_GREEN)
    ring = ("AUSCHWITZ * BELZEC * BERGEN BELSEN * BIRKENAU * ", "BUCHENWALD * CHELMNO * DACHAU * MAIDANEK * ", "MAUTHAUSEN * SOBIBOR * STRUTHOF * TREBLINKA * ")
    for k, line in enumerate(ring):
        for i, c in enumerate(line):
            if c not in " *":
                PD.words(m, turned(-360 * i / len(line) * -1, o).moved(z=1.98 - .012 * k), (c,), 2.05 - .62 * k, .3, out=.02, finish=BRONZE)
    # The wall along the alley, with seven reliefs of bronze, and benches before it; low walls and a railing to the street.
    N = Frame((0, 7.0, 0), (0, -1, 0))                                     # it looks at the court: x = u
    m.relief(N, box(.2, -.4, 24.0, 2.9), -.35, 0, STONE, back=True)
    for y in np.arange(.4, 2.9, .5):
        m.relief(N, box(.2, y - .01, 24, y + .01), 0, .006, SMOKE, sides=False)
    m.block(N, .2, 24.0, 2.9, 3.05, -.42, .07, STONE)
    for k in range(7):
        PD.panel(m, N.moved(x=4.4 + 2.35 * k), .75, 1.35, 2.3, GATE_GREEN, 40 + k, deep=.16)
        if k % 2 == 0:
            m.block(N, 3.6 + 2.35 * k, 5.2 + 2.35 * k, .38, .5, .15, .62, STONE)
            for x in (3.8, 5.0):
                m.block(N, x + 2.35 * k - .1, x + 2.35 * k + .1, -.1, .38, .2, .56, STONE)
    S = Frame((0, -12.9, 0), (0, 1, 0))
    m.relief(S, box(-23.8, -.4, 0, 2.9), -.35, 0, STONE, back=True)
    m.block(S, -23.8, 0, 2.9, 3.05, -.42, .07, STONE)
    G = turned(0, (24.0, 0))
    walls = []
    for v0, v1 in ((-12.9, -2.2), (2.2, 7.3)):
        m.block(G, v0, v1, -.5, 1.0, -.35, 0, STONE)
        m.block(G, v0 - .03, v1 + .03, 1.0, 1.12, -.4, .05, STONE)
        PD.fence(m, [(23.83, v0 + .1), (23.83, v1 - .1)], 1.5, .15, z=1.12)
        walls.append(box(23.6, v0, 24.05, v1))
    for v in (-2.0, 2.0):
        m.block(G, v - .28, v + .28, -.5, 3.0, -.45, .1, STONE)
        walls.append(box(23.5, v - .28, 24.1, v + .28))
        PD.fence(m, [(23.6, v * .86), (21.9, v * .95)], 2.4, .14)            # the leaves of the gate stand open
    return shapely.union_all([box(-deep, -half, 0, half), Polygon(circle(2.2, 20, o=tuple(o))), box(.0, 6.95, 24, 7.4), box(0, -13.3, 23.9, -12.85), *walls])


# --- Tour Jean-sans-Peur ---------------------------------------------------------------------------------------------------------------------

def pointed_(x, y0, spring, r, n=9):
    """An opening with a pointed arch."""
    R = 1.55 * r
    t = np.linspace(0, math.acos((R - r) / R), n)
    right = [(x + r - R + R * math.cos(k), spring + R * math.sin(k)) for k in t]
    return Polygon([(x - r, y0), (x + r, y0), *right, *[(2 * x - p, q) for p, q in right[-2::-1]]]).buffer(0)


def jean_sans_peur(m, plans):
    """u: towards Rue Étienne Marcel. The origin lies in the middle of its front."""
    b, deep, eave = 2.95, 10.3, 23.0
    sides = ((FRONT, -b, b, 0), (LEFT, 0, deep, b), (RIGHT, -deep, 0, b), (BACK, -b, b, deep))
    for i, (F, x0, x1, z) in enumerate(sides):
        F, c = F.moved(z=z), (x0 + x1) / 2
        holes, dark = [], []
        if i == 0:
            door, arch, big = box(-.72, .3, .72, 3.0), pointed_(0, .3, 3.55, 1.05), pointed_(.15, 8.9, 12.4, .95)
            holes = [arch, big, box(-.62, 17.0, .18, 18.3), box(-.65, 19.6, 0, 20.6), box(1.05, 19.7, 1.3, 20.6)]
            m.relief(F, arch, -.75, -.7, STONE)
            m.relief(F, door, -.7, -.6, BROWN)
            m.relief(F, pointed_(0, .3, 3.55, 1.42).difference(arch), 0, .14, STONE)
            m.relief(F, shapely.affinity.scale(arch, .86, .93, origin=(0, .3)).difference(shapely.affinity.scale(arch, .74, .86, origin=(0, .3))), -.7, -.35, STONE)
            m.relief(F, pointed_(.15, 12.0, 12.4, 1.3).difference(pointed_(.15, 11.0, 12.4, .98)), 0, .13, STONE)
            for e in (-1, 1):
                m.block(F, .15 + e * 1.3 - .16, .15 + e * 1.3 + .16, 11.85, 12.05, 0, .16, STONE)
            dark = holes[2:]
        elif i in (1, 2):
            d = 1 if i == 1 else -1                                          # x grows away from the front on one side, towards it on the other
            holes = [pointed_(d * 2.5, 9.2, 12.2, .85)] if i == 1 else []
            dark = [box(d * 2.9 - .4, 17.2, d * 2.9 + .4, 18.4), box(d * 6.6 - .3, 12.0, d * 6.6 + .3, 13.2), box(d * 6.9 - .3, 5.2, d * 6.9 + .3, 6.6), box(d * 3.6 - .28, 3.0, d * 3.6 + .28, 4.6), box(d * 7.8 - .35, 18.0, d * 7.8 + .35, 19.2)]
            holes += dark
        wall(m, F, 0, box(x0, -1.5, x1, 21.2), holes, .7 if i == 0 else .55)
        for h in dark:
            m.relief(F, h, -.5, -.45, DARK)
        # The courses that part the storeys.
        for y, out, high in ((.35, .1, .25), (5.9, .1, .24), (7.9, .08, .2), (8.5, .12, .22), (14.6, .1, .22), (15.6, .16, .3)):
            m.strip(F, x0 - out, x1 + out, [(0, y - high), (out, y - high * .4), (out, y), (0, y + high * .7)], STONE)
        # Stone brackets under a parapet of brick, dark between them.
        n = 4 if i in (0, 3) else 8
        for x in np.linspace(x0 + .25, x1 - .25, n):
            for k, (y0, y1) in enumerate(((20.75, 21.0), (21.0, 21.25), (21.25, 21.5))):
                m.block(F, x - .2, x + .2, y0, y1, 0, .17 * (k + 1), STONE)
        m.relief(F, box(x0 - .5, 21.5, x1 + .5, 22.15), -.1, .52, STONE, back=True)
        m.relief(F, box(x0 - .52, 22.15, x1 + .52, eave), -.1, .54, BRICK, back=True)
        for k in range(1, 6):
            m.relief(F, box(x0 - .52, 22.15 + k * .14 - .012, x1 + .52, 22.15 + k * .14), .54, .543, STONE, sides=False)
    PD.lid(m, slab(deep / 2 + .5, b + .5, o=(-deep / 2, 0)), 21.5, STONE, up=False)
    # Behind the large window: one sees through the corner.
    m.block(turned(0, (0, 0)), -b, b, 8.6, 8.9, -deep, -.3, STONE)
    m.block(turned(0, (0, 0)), -b, b, 14.2, 14.5, -deep, -.3, STONE)
    m.relief(turned(0, (-4.6, 0)), box(-b, 8.8, b, 14.4), -.3, 0, STONE)
    # A steep hipped roof of tiles.
    e, r = eave - .02, 26.6
    a, c = np.array([.5, -deep - .5]), b + .5
    ridge = [(a[0] - 3.6, 0, r), (a[1] + .2, 0, r)]
    f = [[(a[0], -c, e), (a[0], c, e), ridge[0]], [(a[0], c, e), (a[1], c, e), ridge[1], ridge[0]], [(a[1], -c, e), (a[0], -c, e), ridge[0], ridge[1]], [(a[1], c, e), (a[1], -c, e), ridge[1]]]
    for q in f:
        q = np.array(q, float)
        n = np.cross(q[1] - q[0], q[2] - q[0])
        n /= np.linalg.norm(n)
        for k in range(1, len(q) - 1):
            m.add(np.array([q[[0, k, k + 1]]]), np.tile(n, (1, 3, 1)), TILE)
    # What is left of the wall of Philippe Auguste, with the teeth of its stones, and of the houses behind.
    rng = np.random.default_rng(6)
    F = turned(0, (-1.6, 0))
    edge = [(-b, 8.4), (-b, 0)]
    for k in range(9):
        w = 1.5 + .45 * (k % 2) + .2 * rng.random()
        edge += [(-b - w, .9 * k), (-b - w, .9 * (k + 1))] if k < 7 else []
    m.relief(F, Polygon([(-b, 0), *[p for p in edge[2:]], (-b, 8.6)]).buffer(0), -.9, 0, STONE, back=True)
    m.relief(F, Polygon([(-b, 8.4), (-b - 1.9, 6.2), (-b - 1.9, 6.45), (-b, 8.7)]), -1.0, .1, STONE, back=True)
    m.relief(LEFT.moved(z=b - .05), box(deep, 0, deep + 2.3, 19.5), -.4, 0, STONE)
    m.relief(RIGHT.moved(z=b - .05), box(-deep - 2.3, 0, -deep, 19.5), -.4, 0, STONE)
    m.relief(BACK.moved(z=deep + 2.3), box(-b, 0, b, 19.5), -.4, 0, STONE)
    flat(m, box(-deep - 2.3, -b, -deep + .2, b), 19.5, STONE)
    return shapely.union_all([box(-deep - 2.3, -b - .1, 0, b + .1), box(-2.5, -b - 1.9, -1.6, -b)])


FUNCTIONS = {"deportation": deportation, "shoah": shoah, "jean_sans_peur": jean_sans_peur}
PLACES = {
    "deportation": (652478.0, 6861495.0, 0.0, 34.52, ("0000000000164294",)),
    "shoah": (652751.35, 6861849.5, -32.2, 35.95, ("0000000245184670", "0000000316905328")),
    "jean_sans_peur": (652171.77, 6862890.87, -94.5, 33.95, ("0000000245159805",)),
}
MC.PITS.append(pit_of())


def build(name, homes, survey, part=0):
    return PA.placed(PLACES[name], lambda m, plans: FUNCTIONS[name](m, plans), homes, survey, part)
