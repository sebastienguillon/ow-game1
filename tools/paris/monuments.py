"""More monuments for bake.py: the obelisk with the fountains and statues around it, the Madeleine, the dome of the
Invalides, the column on the Place Vendome, the front of the Palais Bourbon that looks over its bridge, and the pylons of the Pont
Alexandre III. In the east, the Monument a la Republique. On the Left Bank, the Pantheon.

As in 1984: no gold on the tip of the obelisk, the bronze dark. Drawn here from their published sizes; places and directions
are those of the survey and the laser scan. Local coordinates (m): x along a side, y to the back, z up from the ground.
"""
import math

import numpy as np
import shapely
from shapely.geometry import Point, Polygon, box

import louvre as LV
import palaces as PA
import towers as TW
from churches import GOLD, between, column, pediment, plane, round_top, tent
from churches_west import order
from louvre import BRONZE
from notre_dame import DARK, GLASS, LEAD, STONE, UP, WOOD, Frame, wall

ROSE = 14                       # granite of Aswan
FRONT, BACK, RIGHT, LEFT = (Frame((0, 0, 0), d) for d in ((0, -1, 0), (0, 1, 0), (1, 0, 0), (-1, 0, 0)))
ALL = (FRONT, RIGHT, BACK, LEFT)

LV.STYLES.update({
    # Two storeys of flat pillars, one above the other.
    "dome": dict(pitch=5.6, floors=[(2.2, 6.4, "arch", None, 1, 2.0), (16.0, 6.2, "arch", None, 1, 1.9)],
        order=[(1.2, 12.0, .95, .4, 0), (14.6, 24.4, .85, .35, 0)], ledges=[(.0, 1.1, .35), (12.1, 1.7, .9), (24.6, 2.0, 1.1)], rail=27.0)})


def steps(m, F, x0, x1, z0, z1, h0, h1, n):
    """Stairs that rise from h0 at z0 (in front of the board) to h1 at z1."""
    for k in range(n):
        z, h = z0 + (z1 - z0) * k / n, h0 + (h1 - h0) * (k + 1) / n
        a, b = F.at(np.array([[x0, h], [x1, h]]), np.array([z, z])), F.at(np.array([[x0, h], [x1, h]]), np.array([z1, z1]))
        m.quads([[a[0], a[1], b[1], b[0]]], [UP], STONE)
        m.relief(F, box(x0, h - (h1 - h0) / n - .02, x1, h), z - .5, z, sides=False)
    for k, (x, G) in enumerate(((x1, 1), (x0, -1))):
        n_ = F.r * G
        c = [F.at([x, h0 - 1.5], z0), F.at([x, h0 - 1.5], z1), F.at([x, h1], z1), F.at([x, h0], z0)]
        m.quads([c], [n_], STONE)


def paint(m, first, finish):
    """Everything that was added since then in one colour."""
    for f in m.f[first:]:
        f[:] = finish


# --- The Place de la Concorde -------------------------------------------------------------------------------

def fountain(m, at):
    """Three basins above each other, with six figures between them and six more in the water."""
    at = np.array(at, float)
    m.lathe(at, [(8.7, -.6), (8.7, .15), (8.3, .2), (8.3, .75), (8.45, .85), (8.0, .95), (7.7, .85), (7.7, .3)], 36)
    m.lathe(at, [(7.75, .62), (0, .625)], 36, GLASS)
    m.lathe(at, [(2.5, .3), (2.5, 1.0), (2.1, 1.2), (1.9, 1.4), (.9, 1.6), (.7, 2.8), (1.0, 3.3), (3.0, 3.75), (3.35, 4.1), (3.3, 4.25), (3.0, 4.1)], 24, BRONZE)
    m.lathe(at, [(3.1, 4.08), (0, 4.085)], 24, GLASS)
    m.lathe(at, [(.7, 4.0), (.55, 4.4), (.45, 5.8), (.7, 6.2), (1.7, 6.6), (1.9, 6.85), (1.75, 6.95), (1.6, 6.8), (.4, 6.85), (.3, 7.6), (.55, 7.9), (.35, 8.3), (0, 8.7)], 18, BRONZE)
    for k in range(6):
        a = k * math.pi / 3 + .3
        e = np.array([math.cos(a), math.sin(a), 0])
        F = Frame(at + e * 1.65, e)
        first = len(m.f)
        m.saint(F, 0, 1.35, 0, 2.4, k)
        paint(m, first, BRONZE)
        F = Frame(at + e * 1.0, e)
        m.statue(F, 0, 4.1, 0, 1.9, BRONZE)
        a += math.pi / 6
        e = np.array([math.cos(a), math.sin(a), 0])
        F = Frame(at + e * 5.7, -e)
        m.statue(F, 0, .4, 0, 2.0, BRONZE)
        m.buds(F.at([[0, .6], [.35, 1.7]], [.3, .7]), np.array([[.7, .7, .4], [.2, .2, .65]]), BRONZE)


def concorde(m, plans):
    turn = math.pi / 4
    r = math.sqrt(2)
    # Two steps, a base, the block with the drawings of how the stone was moved, the obelisk.
    m.lathe((0, 0, 0), [(4.6 * r, -1.0), (4.6 * r, .45), (3.4 * r, .46), (3.4 * r, 1.4), (3.1 * r, 1.6), (2.5 * r, 1.65), (2.5 * r, 2.7), (2.2 * r, 3.0)], 4, STONE, True, turn)
    m.lathe((0, 0, 0), [(1.95 * r, 3.0), (1.95 * r, 3.6), (1.7 * r, 3.8), (1.7 * r, 7.6), (1.95 * r, 7.9), (1.95 * r, 8.4), (1.5 * r, 8.6)], 4, ROSE, True, turn)
    m.lathe((0, 0, 0), [(1.21 * r, 8.6), (.77 * r, 29.4), (0, 31.4)], 4, ROSE, True, turn)
    rng = np.random.default_rng(1836)
    for F in ALL:
        for _ in range(26):                                                  # the gilded drawings
            u, v, a, b = rng.uniform(-1.1, 1.1), rng.uniform(4.5, 6.9), *((rng.uniform(.2, .5), .03) if rng.random() < .5 else (.03, rng.uniform(.2, .5)))
            m.relief(F.moved(z=1.7), box(u - a, v - b, u + a, v + b), 0, .015, GOLD, sides=False)
        lean = Frame(F.n * 1.21, F.n)
        for y in np.arange(9.4, 28.6, .62):
            z = -(y - 8.6) * (1.21 - .77) / 20.8
            w = (1.21 + z) * .27
            for c in (-1, 0, 1):
                for _ in range(2):
                    u, v, a, b = c * w * 2.2 + rng.uniform(-.1, .1), y + rng.uniform(0, .3), rng.uniform(.06, w * .7), rng.uniform(.04, .13)
                    m.relief(lean, box(u - a, v - b, u + a, v + b), z - .05, z + .012, DARK, sides=False)
    for x in (-63.9, 63.9):
        fountain(m, (x, 0, .1))
    # Eight statues of towns on little stone houses around the square.
    o, a = np.array(PLACES["concorde"][:2]), math.radians(PLACES["concorde"][2])
    home = np.array([[math.cos(a), math.sin(a)], [-math.sin(a), math.cos(a)]])
    out = [box(-3.4, -3.4, 3.4, 3.4), Point(-63.9, 0).buffer(8.7), Point(63.9, 0).buffer(8.7)]
    for k, (x, y, angle) in enumerate(TOWNS):
        c = home @ (np.array([x, y]) - o)
        b = math.radians(angle) - a
        d = np.array([math.cos(b), math.sin(b), 0])
        n = np.array([-d[1], d[0], 0])
        n = -n if n[:2] @ c > 0 else n                                       # looks at the obelisk
        for w in (n, -n, d, -d):
            F = Frame((*c, 0), w).moved(z=2.2)
            m.relief(F, box(-2.2, -1, 2.2, 5.0), -.4, 0, sides=False)
            m.strip(F, -2.4, 2.4, [(.2, -1), (.2, .8), (0, 1.0)])
            m.ledge(F, -2.2, 2.2, 5.0, .7, 0, .45)
            m.relief(F, round_top(1.3, 3.2, 0, 1.0), 0, .06, DARK if w is n else STONE)
        F = Frame((*c, 0), n)
        TW.floor(m, Polygon([(c + (d * u + n * v)[:2] * 2.3) for u, v in ((-1, -1), (1, -1), (1, 1), (-1, 1))]), 5.4, 5.7, STONE)
        m.block(F, -1.1, 1.1, 5.7, 7.2, -1.2, .3)
        m.saint(F, 0, 6.6, .1, 3.0, k + 1, True)
        out.append(Polygon([(c + (d * u + n * v)[:2] * 2.4) for u, v in ((-1, -1), (1, -1), (1, 1), (-1, 1))]))
    return shapely.union_all(out)


# --- The Madeleine ------------------------------------------------------------------------------------------

def madeleine(m, plans):
    """A temple with fifty-two columns; no window in its walls."""
    X, Y0, Y1, base, high, r = 20.4, -38.0, 50.0, 4.0, 19.5, .98             # columns: half the row in front, first and last of the side
    B = 22.6
    plan = box(-B, Y0 - 2.2, B, Y1 + 2.2)
    TW.floor(m, plan, -2, base, STONE)
    for F, w, d in ((FRONT, B, -(Y0 - 2.2)), (BACK, B, Y1 + 2.2), (RIGHT, None, B), (LEFT, None, B)):
        if w:
            m.ledge(F.moved(z=d), -w, w, base - .7, .6, 0, .25)
    steps(m, FRONT.moved(z=-(Y0 - 2.2)), -17.5, 17.5, 13.5, 0, -.2, base, 14)
    steps(m, BACK.moved(z=Y1 + 2.2), -17.5, 17.5, 6.5, 0, -.2, base, 10)
    for x in (-20, 20):
        m.block(FRONT.moved(z=-(Y0 - 2.2)), x - 2.5, x + 2.5, -1.5, base, 0, 7.5)
        m.block(BACK.moved(z=Y1 + 2.2), x - 2.5, x + 2.5, -1.5, base, 0, 3.5)
        m.saint(FRONT.moved(z=-(Y0 - 2.2)), x, base, 5, 3.4, int(x) + 30)
    across, along = np.linspace(-X, X, 8), np.linspace(Y0, Y1, 18)
    spots = [(x, y) for x in across for y in (Y0, along[1], Y1)] + [(x, y) for x in (-X, X) for y in along[2:-1]]
    for x, y in spots:
        m.block(FRONT.moved(x=x, z=-y), -1.4, 1.4, base, base + .5, -1.4, 1.4)
        column(m, (x, y, base + .5), r, high - .5)
    # The house inside, with niches and saints.
    cx, c0, c1, top = 14.6, along[2] + .8, Y1 - 5.6, base + high
    for F, w, d in ((FRONT, cx, -c0), (BACK, cx, c1), (RIGHT, None, cx), (LEFT, None, cx)):
        F = F.moved(z=d)
        if w:
            door = box(-2.7, base, 2.7, base + 10.4)
            holes = [door] if d == -c0 else []
            wall(m, F, 0, box(-w, base, w, top), holes, .6)
            if holes:
                m.relief(F, door, -.7, -.5, BRONZE, sides=False)
                m.relief(F, door.buffer(.8, join_style="mitre").difference(door).intersection(box(-9, base, 9, 99)), 0, .3)
            continue
        side = 1 if F.r[1] > 0 else -1
        x0, x1 = sorted((side * c0, side * c1))
        spots_ = [side * (a + b) / 2 for a, b in zip(along[2:-2], along[3:-1])]
        holes = [round_top(2.2, 5.6, x, base + 4.5) for x in spots_ if x0 + 2 < x < x1 - 2]
        wall(m, F, 0, box(x0, base, x1, top), holes, .8)
        for k, x in enumerate(x for x in spots_ if x0 + 2 < x < x1 - 2):
            m.relief(F, box(x - 1.2, base + 4.3, x + 1.2, base + 10.4), -.9, -.8, sides=False)
            m.saint(F, x, base + 4.6, -.35, 3.4, k + 5)
    TW.floor(m, box(-X - .6, Y0 - .6, X + .6, Y1 + .6).difference(box(-cx + .1, c0 + .1, cx - .1, c1 - .1)), top - .1, top + .1, STONE)
    # Beam with garlands, cornice, the gables, the roof.
    e = r + .15
    for k, (F, w, d) in enumerate(((FRONT, X + e, -(Y0 - e)), (BACK, X + e, Y1 + e), (RIGHT, None, X + e), (LEFT, None, X + e))):
        F = F.moved(z=d)
        side = 1 if F.r[1] > 0 else -1
        x0, x1 = (-w, w) if w else sorted((side * (Y0 - e), side * (Y1 + e)))
        m.relief(F, box(x0, top, x1, top + 3.1), -.5, 0, sides=False)
        m.ledge(F, x0, x1, top + 1.2, .3, 0, .18)
        TW.frieze(m, F, x0, x1, top + 1.6, top + 2.9, .1, .14, k + 60)
        m.strip(F, x0 - 1.3, x1 + 1.3, [(0, top + 3.1), (.3, top + 3.3), (.4, top + 3.7), (1.4, top + 3.95), (1.5, top + 4.5), (-.6, top + 4.6)])
        if w:
            half, rise = w + 1.2, 6.2
            gable = Polygon([(-half, top + 4.5), (half, top + 4.5), (0, top + 4.5 + rise)])
            m.relief(F, gable, -1.2, -.4, sides=False)
            m.relief(F, gable.difference(gable.buffer(-.75, join_style="mitre")), -.6, 1.35)
            rng, limbs = np.random.default_rng(1833 + k), []
            for x in np.arange(-half + 4.5, half - 4, 1.25):                  # as many figures as fit below the slope
                h = (1 - abs(x) / half) * rise - 1.35
                if h > .8:
                    limbs += TW.body(rng, x, top + 5.1, h, .15)
            TW.carving(m, F.moved(z=-.4), -half + 3, half - 3, top + 5.05, top + 4.4 + rise - .6, limbs, .16)
    ridge, eave, out = top + 4.5 + 6.2, top + 4.55, X + e + 1.3
    for s in (-1, 1):
        plane(m, [(s * out, Y0 - e - 1, eave), (s * out, Y1 + e + 1, eave), (0, Y1 + e + 1, ridge), (0, Y0 - e - 1, ridge)][::s], LEAD)
    return shapely.union_all([plan, box(-17.5, Y0 - 15.7, 17.5, Y0 - 2), box(-22.5, Y0 - 9.7, -17.5, Y0 - 2), box(17.5, Y0 - 9.7, 22.5, Y0 - 2), box(-17.5, Y1, 17.5, Y1 + 8.7)])


# --- The Pantheon, from the rue Soufflot -------------------------------------------------------------------

def pantheon_dome(m):
    at = np.zeros(3)
    # A gallery runs right round the drum. Keep daylight between the shafts even at a distance.
    m.lathe(at, [(17.2, 24), (17.2, 33.3), (17.7, 33.8), (17.7, 34.6), (11.9, 34.6),
                 (11.9, 50.5), (16.9, 50.5), (16.9, 52.3), (17.6, 52.7), (17.6, 53.3), (12.6, 53.3),
                 (12.6, 58.8), (13.3, 59.4), (13.3, 60), (12.7, 60)], 64, flat=True)
    m.lathe(at, [(16.5, 53.3), (12.6, 54.2)], 48, LEAD)
    for k in range(32):
        a = (k + .5) * math.pi / 16
        e = np.array([math.cos(a), math.sin(a), 0])
        column(m, e * 15.65 + UP * 34.6, .76, 15.9)
        if k % 2:
            continue
        F = Frame(e * 12.6, e)
        m.strip(F, -.65, .65, [(3.1, 53.4), (2.9, 54.5), (1.3, 56.0), (.6, 58.9), (-.2, 59)])
        a += math.pi / 16
        e = np.array([math.cos(a), math.sin(a), 0])
        for r, y, h in ((11.9, 36.8, 10.6), (12.6, 54.5, 3.6)):
            F = Frame(e * r, e)
            q = box(-.95, y, .95, y + h)
            m.relief(F, q, -.1, .05, GLASS, sides=False)
            m.relief(F, q.buffer(.24, join_style="mitre").difference(q), -.15, .26)
    PA.dome(m, at, 12.8, 60, 14, 16, LEAD, 77, 48)
    # The stone lantern and its iron cross.
    m.lathe(at, [(3.4, 73.3), (3.4, 75.4), (3.9, 75.8), (3.9, 76.3), (2.3, 76.3)], 24, flat=True)
    m.lathe(at, [(2.3, 76.2), (2.3, 82.4)], 16, DARK)
    for a in np.arange(8) * math.pi / 4:
        column(m, (3 * math.cos(a), 3 * math.sin(a), 76.3), .34, 6)
    m.lathe(at, [(2.2, 82.3), (3.6, 82.3), (3.8, 83), (3.8, 83.5), (3.1, 83.5)], 24)
    m.lathe(at, [(3.2, 83.5), (2.8, 84.9), (1.5, 86), (.55, 86.4), (.55, 87), (0, 87)], 16, LEAD)
    cross = box(-.17, 86.8, .17, 91.2).union(box(-1.5, 89.5, 1.5, 89.85))
    m.relief(FRONT, cross, -.17, .17, BRONZE, back=True)


def pantheon(m, plans):
    # The walled-up windows leave great stretches of bare masonry between the pilasters.
    plan = shapely.union_all([box(-18, -45, 18, 43), box(-40.8, -18, 40.8, 18),
                              box(-41.5, -10, 41.5, 10), box(-25.5, 33, 25.5, 43), box(-16, 43, 16, 50)])
    ring = np.array(shapely.orient_polygons(plan).exterior.coords)
    for a, b in zip(ring, ring[1:]):
        F, w = between(a, b)
        l, r = -w / 2, w / 2
        m.relief(F, box(l, -3, r, 25.4), -.1, 0, sides=False)
        m.strip(F, l, r, [(.45, -2.7), (.45, 1.8), (.2, 2.2), (.2, 3.4), (0, 3.6)])
        m.ledge(F, l, r, 19.5, .65, 0, .66)
        m.ledge(F, l - .75, r + .75, 22.9, 1.25, 0, 1.1)
        if w > 6:
            for x in (l + 1.25, r - 1.25):
                m.block(F, x - .9, x + .9, 3.4, 19.6, 0, .35)
                m.ledge(F, x - 1, x + 1, 18.75, .8, .32, .36)
    LV.flat(m, plan, 25.4)
    tent(m, (0, -44), (0, 41), 12, 25.35, 32.7, LEAD, 7)
    for s in (-1, 1):
        tent(m, (0, 0), (s * 38, 0), 12, 25.35, 32.7, LEAD, 6)
    pantheon_dome(m)

    # Three bronze doors behind the deep portico.
    F = FRONT.moved(z=45)
    for x, w, h in ((-10, 1.6, 9.6), (0, 2.6, 13.2), (10, 1.6, 9.6)):
        m.block(F, x - w, x + w, 1.8, h, 0, .55, BRONZE)
        for side in (-1, 1):
            u = x + side * w * .5
            for y in np.linspace(2, h, 5)[:-1]:
                m.block(F, u - .4 * w, u + .4 * w, y, y + (h - 2) / 4 - .22, .55, .65, DARK)
            u = x + side * (w + .4)
            m.block(F, u - .4, u + .4, 1.8, h, 0, .85)
        m.ledge(F, x - w - 1, x + w + 1, h, 1, 0, 1.15)
    m.relief(FRONT, box(-20, -3, 20, 1.8), 44.9, 61.6, back=True)
    steps(m, FRONT, -20, 20, 66.4, 61.6, -.2, 1.8, 10)
    for x in np.arange(-17.5, 18, 5):
        for y in (-60, -54.5, -49):
            if y != -49 or abs(x) > 3:
                column(m, (x, y, 1.8), .98, 17.8)
    m.relief(FRONT, box(-19.1, 19.6, 19.1, 24.3), 44.8, 61.5, back=True)
    F = FRONT.moved(z=61.5)
    m.ledge(F, -19.4, 19.4, 20.6, .5, 0, .55)
    m.ledge(F, -20.5, 20.5, 23.1, 1.1, 0, 1.2)
    # David d'Angers' crowded pediment.
    gable = Polygon([(-20.5, 24.3), (20.5, 24.3), (0, 32.7)])
    m.relief(F, gable, -17.5, 0, LEAD, front=False, back=True)
    m.relief(F, gable, -.1, 0, sides=False)
    m.relief(F, gable.difference(gable.buffer(-.85, join_style="mitre")), -.2, 1.25)
    rng, figures = np.random.default_rng(1837), []
    for x in np.arange(-14, 15, 1.4):
        figures += TW.body(rng, x, 25.1, 6.35 - abs(x) * .38, .14)
    TW.carving(m, F, -15.5, 15.5, 25, 31.7, figures, .17)
    return plan.union(box(-20, -66.4, 20, -44.9))


# --- The dome of the Invalides ------------------------------------------------------------------------------

def dome(m, plans):
    whole = shapely.union_all([g.buffer(.05) for g in plans.values()])
    whole = shapely.union_all([Polygon(g.exterior) for g in shapely.get_parts(whole)])
    PA.house(m, [(whole, 28.0, LV_FLAT, lambda mid, n, court: None if court else "dome")])
    front = min(y for x, y in shapely.get_coordinates(shapely.segmentize(whole.exterior, 1.0)) if abs(x) < 7)
    F = FRONT.moved(z=-front)
    door = box(-1.7, 1.2, 1.7, 8.2)
    m.relief(F, door, 0, .06, WOOD)
    m.relief(F, door.buffer(.5, join_style="mitre").difference(door).intersection(box(-9, 1.2, 9, 20)), 0, .25)
    steps(m, F, -7, 7, 5.5, 0, -.3, 1.2, 8)
    order(m, F, (-8.2, -5.6, -3.0, 3.0, 5.6, 8.2), 1.2, 10.8, .62, 1.3, -9.2, 9.2, 2.2, .8)
    order(m, F, (-6.6, -3.2, 3.2, 6.6), 14.6, 9.8, .58, 1.1, -7.6, 7.6, 2.2, .8)
    pediment(m, F, 0, 26.8, 8.2, 4.2, 1.7, 2.2)
    for x in (-11.5, 11.5):
        m.saint(F, x, 14.2, .7, 3.0, int(x) + 20)
    at = np.zeros(3)
    m.lathe(at, [(17.2, 27.0), (17.2, 29.5), (16.6, 30.0), (16.4, 31.0)], 48)
    # The drum: pairs of columns between the windows, a low storey above them.
    m.lathe(at, [(13.6, 30.5), (13.6, 43.4), (13.9, 43.5)], 48)
    n = 12
    for i in range(n):
        a = (i + .5) * 2 * math.pi / n + math.pi / 2
        e = np.array([math.cos(a), math.sin(a), 0])
        G = Frame(e * 13.6, e)
        q = round_top(2.3, 7.6, 0, 32.4)
        m.relief(G, q, -.1, .04, GLASS)
        m.relief(G, q.buffer(.35).difference(q), -.1, .35)
        G = Frame(e * 13.0, e)
        q = round_top(2.1, 5.0, 0, 47.6)
        m.relief(G, q, -.1, .04, GLASS)
        m.relief(G, q.buffer(.35).difference(q), -.1, .3)
        a += math.pi / n
        e = np.array([math.cos(a), math.sin(a), 0])
        G = Frame(e * 15.4, e)
        for x in (-.95, .95):
            column(m, G.at([x, 31.0], 0), .55, 11.6)
        m.block(G, -1.9, 1.9, 30.4, 31.0, -1.8, .9)
        m.block(G, -1.9, 1.9, 42.6, 44.6, -1.9, .75)
        G = Frame(e * 13.0, e)
        m.relief(Frame(G.at([.8, 0], 0), G.r), Polygon([(0, 45.6), (2.6, 45.6), (2.4, 47.0), (1.0, 49.5), (.5, 53.0), (0, 53.4)]), -1.6, 0, back=True)      # scrolls lean against it
        m.saint(G, 0, 45.6, 2.7, 2.7, i)
    m.lathe(at, [(14.2, 42.6), (14.3, 44.2), (15.2, 44.7), (15.3, 45.3), (14.0, 45.6), (13.0, 45.8), (13.0, 53.2), (13.3, 53.4), (13.9, 54.2), (13.9, 54.7), (12.9, 55.0)], 48)
    line = np.array([(13.4, 55.0), (13.35, 57.0), (12.95, 60.0), (12.1, 62.8), (10.7, 65.6), (9.0, 68.0), (7.0, 70.1), (5.2, 71.5), (3.9, 72.3)])
    m.lathe(at, [tuple(q) for q in line], 48, LEAD)
    PA.along(m, at, line, n, .55, .28, GOLD, math.pi / 2)
    PA.along(m, at, line[1:7], n, 1.25, .12, GOLD, math.pi / 2 + math.pi / n)
    PA.along(m, at, line[2:5], n, .7, .3, GOLD, math.pi / 2 + math.pi / n)
    m.lathe(at, [(4.2, 72.0), (4.4, 73.0), (3.9, 73.2), (3.9, 74.2), (3.6, 74.2)], 24, GOLD)
    m.lathe(at, [(3.7, 73.2), (0, 73.3)], 16, LEAD)
    m.lathe(at, [(2.1, 73.0), (2.1, 84.4)], 12, DARK)
    for k in range(4):
        a = k * math.pi / 2 + math.pi / 4
        e = np.array([math.cos(a), math.sin(a), 0])
        for q in (-.55, .55):
            column(m, Frame(e * 2.7, e).at([q, 73.3], 0), .3, 10.7, GOLD)
    m.lathe(at, [(3.2, 84.0), (3.4, 84.8), (2.6, 85.2), (2.2, 87.0), (1.3, 88.2), (1.0, 88.6), (.75, 92.0), (.12, 101.5), (.3, 102.0), (.3, 102.5), (.05, 102.8)], 12, GOLD)
    m.block(FRONT, -.08, .08, 102.6, 105.6, -.08, .08, GOLD)
    m.block(FRONT, -.75, .75, 104.2, 104.4, -.08, .08, GOLD)
    return whole


LV_FLAT = PA.FLAT


# --- The column of the Place Vendome ------------------------------------------------------------------------

def vendome(m, plans):
    turn, r = math.pi / 4, math.sqrt(2)
    m.lathe((0, 0, 0), [(4.2 * r, -1), (4.2 * r, .3), (3.7 * r, .31), (3.7 * r, .7), (3.2 * r, .71), (3.2 * r, 1.1)], 4, STONE, True, turn)
    m.lathe((0, 0, 0), [(3.0 * r, 1.1), (3.0 * r, 2.0), (2.75 * r, 2.2), (2.75 * r, 5.8), (3.1 * r, 6.1), (3.15 * r, 6.6), (2.4 * r, 6.8)], 4, BRONZE, True, turn)
    for k, F in enumerate(ALL):
        G = F.moved(z=2.75)
        first = len(m.f)
        TW.frieze(m, G, -2.6, 2.6, 2.4, 5.6, .12, .12, 70 + k)
        paint(m, first, BRONZE)
        e = (F.n + F.r) * 2.45
        m.buds(e + UP * np.array([[7.2], [7.9]]), np.array([[.55, .55, .6], [.25, .25, .3]]), BRONZE)
    m.lathe((0, 0, 0), [(2.35, 6.7), (2.35, 7.3), (2.1, 7.6), (1.86, 7.8), (1.62, 35.0), (1.75, 35.2), (2.0, 35.8)], 24, BRONZE)
    # The band of pictures that winds up the shaft.
    turns, per = 22, 26
    a = np.arange(turns * per + 1) * 2 * math.pi / per
    y = 8.0 + 26.8 * np.arange(len(a)) / (len(a) - 1)
    rad = 1.86 - .24 * (y - 7.8) / 27.2
    out = np.column_stack([np.cos(a), np.sin(a), np.zeros(len(a))])
    p, q = out * rad[:, None] + UP * y[:, None], out * (rad + .1)[:, None] + UP * (y + .02)[:, None]
    q2 = q + UP * .13
    m.quads(np.stack([q[:-1], q[1:], q2[1:], q2[:-1]], axis=1), np.stack([out[:-1], out[1:], out[1:], out[:-1]], axis=1), BRONZE)
    m.quads(np.stack([q2[:-1], q2[1:], p[1:] + UP * .13, p[:-1] + UP * .13], axis=1), np.tile(UP, (len(a) - 1, 1)), BRONZE)
    m.quads(np.stack([p[:-1], p[1:], q[1:], q[:-1]], axis=1), np.tile(-UP, (len(a) - 1, 1)), BRONZE)
    rng = np.random.default_rng(1810)
    b = a[:-1] + .1
    high = rng.uniform(.26, .36, len(b))
    m.buds(np.column_stack([np.cos(b), np.sin(b), np.zeros(len(b))]) * (rad[:-1] + .03)[:, None] + UP * (y[:-1] + .62)[:, None], np.column_stack([np.full(len(b), .12), np.full(len(b), .12), high]), BRONZE)
    m.lathe((0, 0, 0), [(2.0 * r * .95, 35.7), (2.05 * r * .95, 36.3), (1.6 * r, 36.35)], 4, BRONZE, True, turn)
    for F in ALL:
        m.block(F, -1.9, 1.9, 37.2, 37.3, 1.82, 1.9, BRONZE)
        for x in np.arange(-1.9, 1.95, .38):
            m.block(F, x - .02, x + .02, 36.3, 37.2, 1.84, 1.88, BRONZE)
    m.lathe((0, 0, 0), [(1.15, 36.3), (1.15, 38.9), (1.25, 39.0), (1.0, 39.7), (.6, 40.2), (.6, 40.6)], 14, BRONZE)
    first = len(m.f)
    m.saint(FRONT, 0, 40.5, 0, 3.7, 3)
    paint(m, first, BRONZE)
    return box(-4.2, -4.2, 4.2, 4.2)


# --- The Palais Bourbon, from the river -----------------------------------------------------------------------

def bourbon(m, plans):
    """Twelve columns above a wide flight of steps, in front of the house of the survey."""
    F = Frame((0, 0, 0), (0, 1, 0))
    w, top = 21.0, 13.6
    TW.floor(m, box(-w, -.5, w, 4.2), -5, 0, STONE)
    steps(m, F, -15.5, 15.5, 14.5, 4.2, -4.4, 0, 16)
    m.relief(F, box(-w, 0, w, top + 2.6), -.2, .25, sides=False)
    for x in (-9.6, 0, 9.6):
        q = box(x - 1.1, 0, x + 1.1, 5.6)
        m.relief(F, q, .25, .3, WOOD)
        m.relief(F, q.buffer(.35, join_style="mitre").difference(q).intersection(box(-99, 0, 99, 99)), .25, .5)
    for k, x in enumerate((-14.4, -4.8, 4.8, 14.4)):
        TW.frieze(m, F.moved(z=.25), x - 2.6, x + 2.6, 7.2, 10.6, .12, .16, 80 + k)
    order(m, F, np.linspace(-w + 1.4, w - 1.4, 12), 0, top - 2.2, .72, 2.9, -w, w, 2.6, .8)
    TW.floor(m, box(-w, 0, w, 4), top - .3, top, STONE)
    t = Polygon([(-w - .5, top + .4), (w + .5, top + .4), (0, top + 6.6)])
    m.relief(F, t, 0, 3.0)
    m.relief(F, t.difference(t.buffer(-.8, join_style="mitre")), 3.0, 4.2)
    rng, limbs = np.random.default_rng(1842), []
    for x in np.arange(-w + 4.5, w - 4, 1.2):
        h = (1 - abs(x) / (w + .5)) * 6.2 - 1.4
        if h > .7:
            limbs += TW.body(rng, x, top + 1.25, h, .15)
    TW.carving(m, F.moved(z=3.0), -w + 3, w - 3, top + 1.2, top + 6.0, limbs, .16)
    for s in (-1, 1):
        plane(m, [(s * (w + .8), 4.4, top + .3), (s * (w + .8), -4.0, top + .3), (0, -4.0, top + 6.9), (0, 4.4, top + 6.9)][::s], LEAD)
        m.block(F, s * 18.2 - 2.7, s * 18.2 + 2.7, -6, .2, 4.2, 12.0)
        m.saint(F, s * 18.2, .2, 9.5, 3.2, 5 + s)
    return shapely.union_all([box(-w, .1, w, 4.2), box(-15.5, 4, 15.5, 14.5), box(-20.9, 4, -15.5, 12), box(15.5, 4, 20.9, 12)])


# --- The Pont Alexandre III --------------------------------------------------------------------------------

def limb(m, points, radii, finish, n=8):
    """A tube through points, of another width at each."""
    c, r = np.array(points, float), np.array(radii, float)
    d = np.gradient(c, axis=0)
    d /= np.linalg.norm(d, axis=1)[:, None]
    e = np.cross(d, UP if abs(d[:, 2]).mean() < .8 else np.array([1.0, 0, 0]))
    e /= np.linalg.norm(e, axis=1)[:, None]
    for k in range(1, len(e)):                                               # no twist
        e[k] = e[k] if e[k] @ e[k - 1] > 0 else -e[k]
    g = np.cross(d, e)
    a = np.arange(n + 1) * 2 * math.pi / n
    out = np.cos(a)[None, :, None] * e[:, None] + np.sin(a)[None, :, None] * g[:, None]
    p = c[:, None] + out * r[:, None, None]
    put = lambda q: np.stack([q[:-1, :-1], q[:-1, 1:], q[1:, 1:], q[1:, :-1]], axis=2).reshape(-1, 4, 3)
    m.quads(put(p), put(out), finish)
    for k, s in ((0, -1), (-1, 1)):
        tip = np.repeat((c[k] + s * d[k] * r[k] * .6)[None], n, axis=0)
        m.add(np.stack([p[k, :-1], p[k, 1:], tip], axis=1), np.stack([out[k, :-1], out[k, 1:], np.tile(s * d[k], (n, 1))], axis=1), finish)


def winged_horse(m, F, y, finish):
    """It rears up, led by a winged woman with a trumpet. F: the way it looks, y: what it stands on."""
    at = lambda q: F.at(np.array(q, float)[:, :2] + [0, y], np.array(q, float)[:, 2])                  # sideways, up, forward
    limb(m, at([(0, 1.75, -1.25), (0, 2.0, -.85), (0, 2.45, -.1), (0, 3.0, .6), (0, 3.35, .95)]), (.42, .66, .60, .66, .45), finish, 10)
    limb(m, at([(0, 3.1, .8), (0, 3.9, 1.3), (0, 4.6, 1.5), (0, 4.85, 1.6)]), (.56, .40, .28, .24), finish)
    limb(m, at([(0, 4.8, 1.5), (0, 4.6, 1.95), (0, 4.25, 2.3)]), (.27, .21, .13), finish)
    limb(m, at([(0, 4.95, 1.35), (0, 4.3, .95), (0, 3.6, .45)]), (.10, .22, .14), finish, 6)                      # mane
    limb(m, at([(0, 2.1, -1.35), (0, 2.0, -1.85), (0, 1.3, -2.1), (0, .5, -2.0)]), (.12, .22, .26, .06), finish, 6)
    for s in (-1, 1):
        limb(m, at([(s * .30, 2.0, -.9), (s * .36, 1.25, -.65), (s * .36, .72, -1.15), (s * .36, .12, -1.0), (s * .36, 0, -.85)]), (.42, .24, .13, .10, .15), finish)
        up = .35 if s > 0 else 0
        limb(m, at([(s * .30, 2.9, .8), (s * .34, 2.95 + up, 1.55), (s * .34, 2.3 + up, 1.75), (s * .34, 2.0 + up, 1.5)]), (.30, .17, .11, .13), finish)
        # A wing: its arm, and feathers that hang on it from both sides.
        arm = np.array([(s * .45, 3.1, .35), (s * .85, 4.1, .35), (s * 1.15, 5.0, -.1), (s * 1.35, 5.7, -.75)])
        limb(m, at(arm), (.22, .20, .15, .06), finish, 6)
        along = np.linspace(0, 1, 12)
        root = np.column_stack([np.interp(along * 3, range(4), arm[:, k]) for k in range(3)])
        tip = root + np.column_stack([s * (.1 + .25 * along), -.25 + 1.0 * along ** 1.5, -(1.3 + .75 * along)])
        side = np.array([0, .19, .06])
        a, b = at(root - side), at(root + side)
        c, d = at(tip + side * .4), at(tip - side * .8)
        n = np.cross(b - a, d - a)
        n /= np.linalg.norm(n, axis=1)[:, None]
        q = np.stack([a, b, c, d], axis=1)
        m.quads(q + n[:, None] * .03, n, finish)
        m.quads(q[:, ::-1] - n[:, None] * .03, -n, finish)
    first = len(m.f)
    m.saint(F, 1.25, y, .35, 3.1, 1)
    limb(m, at([(1.35, 2.3, .35), (1.3, 3.0, .75), (1.2, 3.5, 1.0)]), (.13, .10, .08), finish, 6)
    limb(m, at([(1.2, 3.35, .8), (1.2, 3.85, 1.5), (1.2, 4.0, 1.72)]), (.03, .06, .17), finish, 6)
    paint(m, first, finish)


def alexandre(m, plans):
    """The four pylons at the ends of the bridge."""
    o, a = np.array(PLACES["alexandre"][:2]), math.radians(PLACES["alexandre"][2])
    home = np.array([[math.cos(a), math.sin(a)], [-math.sin(a), math.cos(a)]])
    out = []
    for i, p in enumerate(PYLONS):
        c = home @ (np.array(p) - o)
        away = 1 if i < 2 else -1                                            # from the river
        F = Frame((*c, 0), (0, away, 0))
        m.block(F, -2.95, 2.95, -7, .9, -4.1, 2.6)
        m.lathe(F.at([0, 0], 2.6), [(2.75, -7), (2.75, .9), (2.9, 1.0), (2.9, 1.25), (2.6, 1.35), (2.45, 1.5), (2.45, 2.5), (2.65, 2.7), (2.65, 2.95), (0, 3.0)], 24)
        first = len(m.f)
        m.block(F, -.95, .95, 2.9, 4.4, 2.3, 4.25)                           # a woman on a throne
        m.saint(F, 0, 3.6, 3.15, 3.5, i + 1, True)
        for s in (-1, 1):
            limb(m, F.at([[s * .3, 4.75], [s * .4, 4.75], [s * .42, 4.5], [s * .36, 3.6], [s * .34, 2.95]], [3.0, 4.4, 4.8, 4.75, 4.7]), (.34, .36, .3, .26, .34), STONE)
        m.block(F, -1.1, 1.1, 4.4, 6.3, 2.2, 2.6)
        paint(m, first, STONE)
        W, z0 = 2.75, -1.1                                                   # half the width; the middle of the shaft
        G = [Frame(F.at([0, 0], z0), n) for n in (F.n, F.r, -F.n, -F.r)]
        for k, H in enumerate(G):
            m.block(H, -W, W, .9, 4.4, 0, W)
            m.ledge(H, -W, W, .9, .5, W, .2)
            m.ledge(H, -W, W, 4.1, .5, W, .25)
            m.block(H, -W + .95, W - .95, 4.4, 13.2, 0, W - .75)
            panel = box(-1.15, 5.3, 1.15, 11.5)
            m.relief(H, panel.difference(panel.buffer(-.18, join_style="mitre")), W - .75, W - .65)
            line = np.linspace(-1.2, 1.2, 15)                                # a garland between the capitals
            m.buds(H.at(np.column_stack([line, 12.75 - .7 * (1 - (line / 1.2) ** 2)]), np.full(15, W - .68)), (.17, .17, .17))
            m.buds(H.at([[0, 12.35]], [W - .6]), (.35, .45, .2))
            column(m, H.at([W - .55, 4.65], W - .55), .47, 8.55)
            m.block(H, -W, W, 13.2, 14.3, 0, W - .05)
            m.relief(H, box(-W + .5, 13.45, W - .5, 14.05), W - .05, W)
            m.ledge(H, -W, W, 14.3, .9, W - .05, .65)
            m.block(H, -W + .25, W - .25, 15.2, 16.4, 0, W - .25)
            m.ledge(H, -W + .25, W - .25, 16.3, .45, W - .25, .25)
            m.buds(H.at([[W - .4, 15.6]], [W - .4]), (.4, .4, .8))
        TW.floor(m, Polygon([F.at([x, 0], z)[:2] for x, z in ((-W, z0 - W), (W, z0 - W), (W, z0 + W), (-W, z0 + W))]), 15.0, 15.3, STONE)
        TW.floor(m, Polygon([F.at([x, 0], z)[:2] for x, z in ((-2.5, z0 - 2.5), (2.5, z0 - 2.5), (2.5, z0 + 2.5), (-2.5, z0 + 2.5))]), 16.5, 16.8, STONE)
        m.lathe(F.at([0, 0], z0), [(2.0, 16.7), (1.95, 17.1), (1.6, 17.35), (0, 17.45)], 12, GOLD, wide=(.85, 1.15), along=F.n)
        winged_horse(m, F.moved(z=z0 - .1), 17.35, GOLD)
        out.append(Polygon([F.at([x, 0], z)[:2] for x, z in ((-2.95, -4.1), (2.95, -4.1), (2.95, 2.6), (2.0, 4.6), (0, 5.3), (-2.0, 4.6), (-2.95, 2.6))]))
    return shapely.union_all(out)


# --- Place de la Republique ---------------------------------------------------------------------------------

def marianne(m, base):
    """The bronze on top, 9.5 m from the hem of the gown to the Phrygian cap."""
    at = np.array([0, 0, base])
    # Folds hang from the belt. The left foot, a step forward, lifts the hem.
    m.lathe(at, [(1.35, 0), (1.29, .45), (1.15, 2.2), (1.22, 4.1), (.94, 5.2), (1.25, 6.4), (1.27, 7.05),
        (.61, 7.55), (.38, 7.65), (.38, 8.15)], 16, BRONZE, wide=(1, .72))
    t = np.linspace(0, 1, 5)
    for a in np.arange(16) * math.pi / 8:
        edge = max(0, np.cos(a + 1.0)) ** 6
        x = (1.33 - .35 * t) * np.cos(a + .23 * t)
        y = (.96 - .27 * t) * np.sin(a + .23 * t) - edge * (.6 - .55 * t)
        limb(m, at + np.column_stack([x, y, .14 + 5.25 * t]), (.24, .20, .18, .16, .08), BRONZE, 6)
    m.lathe(at, [(1.02, 5.0), (1.1, 5.08), (1.05, 5.35), (.96, 5.4)], 16, BRONZE, wide=(1, .76))
    put = lambda p, widths: limb(m, at + p, widths, BRONZE)
    for i in range(3):
        put([(-1.16, -.25, 7.14), (-.54, -.84, 6.8 - .22 * i), (.48, -.85, 6.35 - .25 * i), (1.14, -.1, 6.1 - .25 * i)], (.23, .15, .16, .23))
    # Hair, face, nose and the forward-folded tip of the cap.
    m.lathe(at + [0, .23, 0], [(.48, 7.37), (.71, 7.86), (.68, 8.43), (.55, 8.75), (0, 8.93)], 12, BRONZE)
    m.lathe(at + [0, -.21, 0], [(.13, 7.78), (.36, 7.89), (.52, 8.28), (.51, 8.74), (0, 9)], 12, BRONZE)
    m.buds(at + [0, -.71, 8.25], (.10, .16, .21), BRONZE)
    for s in (-1, 1):
        put([(.05 * s, -.72, 8.45), (.23 * s, -.71, 8.5), (.39 * s, -.57, 8.42)], (.04, .075, .04))
        put([(.51 * s, -.19, 8.58), (.57 * s, -.25, 8.26), (.61 * s, -.18, 7.79), (.48 * s, -.36, 7.52)], (.09, .12, .15, .12))
    put([(-.18, -.62, 8.06), (0, -.68, 8.04), (.18, -.62, 8.06)], (.015, .048, .015))
    m.lathe(at, [(.68, 8.55), (.74, 8.72), (.59, 9.12), (.25, 9.35), (0, 9.41)], 12, BRONZE, wide=(1, 1.12))
    put([(0, 0, 9.02), (0, -.38, 9.16), (-.08, -.71, 9.05), (-.08, -.83, 8.88)], (.4, .34, .24, .1))
    # The left hand rests on a tablet, the right holds up an olive branch.
    F = FRONT.moved(y=base)
    m.relief(F, box(.68, 1.85, 2.18, 5.05), -.02, .44, BRONZE, back=True)
    m.relief(F, box(.77, 1.94, 2.09, 4.96).difference(box(.87, 2.04, 1.99, 4.86)), .44, .53, BRONZE)
    put([(1.0, 0, 7), (1.53, .05, 6.57), (1.75, -.08, 5.85), (1.61, -.49, 5.22), (1.31, -.54, 5.12)], (.46, .42, .29, .2, .24))
    put([(-.96, 0, 7), (-1.68, -.14, 7.24), (-2.28, -.45, 7.62), (-3.05, -.68, 8.55), (-3.27, -.72, 8.81)], (.46, .39, .28, .18, .24))
    put([(-3.13, -.7, 8.46), (-3.47, -.75, 9.27), (-3.88, -.72, 9.93)], (.07, .06, .04))
    for i in range(7):
        p = np.array([-3.39 - .078 * i, -.74, 9.06 + .134 * i])
        d = np.array([.32 if i % 2 else -.47, .04, .35])
        put([p, p + d * .6, p + d], (.035, .12, .016))


def lion(m):
    """The lion guarding the ballot box, on the side facing the centre of Paris."""
    m.block(FRONT, -3.0, 3.0, -.8, .83, 4.0, 8.52)
    m.block(FRONT, -2.7, 2.7, .83, 1.16, 4.0, 8.3)
    m.block(FRONT, -2.4, 2.4, 1.16, 1.34, 5.5, 8.16, BRONZE)
    m.block(FRONT, -2.0, -1.05, 1.34, 2.3, 7.1, 8.08, BRONZE)
    m.block(FRONT, -2.08, -.97, 2.28, 2.44, 7.02, 8.16, BRONZE)
    limb(m, [(1.69, -7.06, 2.43), (.95, -7.18, 2.54), (.16, -7.26, 2.52), (-.76, -7.33, 2.72), (-1.2, -7.38, 3.38)],
        (.41, .61, .49, .75, .53), BRONZE, 12)
    for s in (-1, 1):
        y = -7.26 + .32 * s
        limb(m, [(1.2, y, 2.65), (1.05, y, 2.22), (1.42, y, 1.78), (1.36, y, 1.46), (1.13, y, 1.44)], (.32, .3, .15, .11, .16), BRONZE)
        x, floor = (-.66, 1.44) if s == 1 else (-1.35, 2.52)
        limb(m, [(-.72, y, 2.9), (-.55, y, 2.44), (x, y, floor), (x - .27, y, floor)], (.29, .19, .12, .16), BRONZE)
    limb(m, [(1.54, -7.05, 2.65), (2.03, -7.28, 2.25), (2.17, -7.51, 1.69), (1.96, -7.88, 1.48)], (.095, .07, .06, .14), BRONZE)
    m.lathe((-1.03, -7.3, 3.33), [(.3, -.9), (.67, -.32), (.72, .24), (.52, .68), (.16, .84), (0, .87)], 12, BRONZE)
    limb(m, [(-1.13, -7.45, 3.65), (-1.51, -7.73, 3.53), (-1.68, -7.88, 3.39)], (.43, .32, .21), BRONZE)
    m.buds([(-1.58, -7.36, 3.91), (-1, -7.85, 3.91)], (.15, .13, .23), BRONZE)
    for a in np.arange(12) * math.pi / 6:
        m.buds((-1.04 + .6 * math.cos(a), -7.3 + .6 * math.sin(a), 3.26), (.22, .21, .68), BRONZE)


def republique(m, plans):
    """The twelve reliefs on the base, three seated figures around the column, and four flagstaffs (removed in 1988)."""
    at = (0, 0, 0)
    m.lathe(at, [(7.1, -1), (7.1, .54), (6.76, .58), (6.76, 1.08), (6.5, 1.21), (6.45, 3.28), (6.83, 3.55),
        (6.83, 3.85), (6.55, 3.98), (4.38, 3.98), (4.08, 4.35), (3.77, 4.43), (3.74, 5.45), (3.29, 5.88),
        (2.83, 6.07), (2.76, 12.77), (2.98, 12.89), (3.16, 13.3), (3.16, 13.62), (2.58, 13.7),
        (2.49, 14.68), (2.64, 14.78), (2.64, 15.16), (0, 15.19)], 48)
    for k in range(12):
        a = (k + .5) * math.pi / 6
        n = np.array([math.sin(a), -math.cos(a), 0])
        F = Frame(n * 6.5, n)
        first = len(m.f)
        m.block(F, -1.35, 1.35, 1.43, 3.04, -.27, 0, BRONZE)
        TW.frieze(m, F, -1.3, 1.3, 1.48, 2.93, .12, .12, 1883 + k)
        paint(m, first, BRONZE)
        # A scalloped garland below the cornice.
        t = np.linspace(-1, 1, 9)
        m.buds(Frame(n * 2.76, n).at(np.column_stack([t * .72, 12.02 + .46 * t ** 2]), -.08 * t ** 2), (.17, .17, .19), BRONZE)
    for k, a in enumerate((math.pi / 3, math.pi, -math.pi / 3)):
        n = np.array([math.sin(a), -math.cos(a), 0])
        F = Frame(n * 3.64, n)
        m.block(F, -1.37, 1.37, 3.94, 5.94, -1.25, .79)
        m.ledge(F, -1.43, 1.43, 5.72, .36, .79, .2)
        m.saint(F, 0, 4.32, .24, 6.24, k + 1)
        for side in (-1, 1):
            limb(m, F.at([[side * .42, 6.55], [side * .53, 6.53], [side * .62, 5.87], [side * .66, 4.42], [side * .66, 4.18]],
                [.35, 1.6, 1.97, 2.03, 2.4]), (.66, .64, .54, .38, .32), STONE)
            limb(m, F.at([[side * .68, 8.98], [side * .95, 7.93], [side * .63, 7.18]],
                [.23, .6, 1.34]), (.27, .23, .18), STONE)
    # The city's arms, a ship in relief on a shield.
    shield = Polygon([(-.79, 11.76), (.79, 11.76), (.71, 10.77), (.48, 10.47), (0, 10.25), (-.48, 10.47), (-.71, 10.77)])
    m.relief(FRONT, shield, 2.58, 2.84, BRONZE)
    m.relief(FRONT, shield.difference(shield.buffer(-.07)), 2.84, 2.91)
    for q in [[(-.59, 10.94), (.61, 10.94), (.34, 10.66), (-.27, 10.66)], [(-.42, 11), (.31, 11), (.07, 11.58)]]:
        m.relief(FRONT, Polygon(q), 2.84, 2.92)
    lion(m)
    m.lathe(at, [(1.95, 15.15), (1.95, 15.48), (1.75, 15.58), (0, 15.58)], 24, BRONZE)
    marianne(m, 15.56)
    solids = [Point(0, 0).buffer(7.1, quad_segs=8), box(-3, -8.52, 3, -4)]
    for x in (-7.8, 7.8):
        for y in (-7.8, 7.8):
            m.lathe((x, y, 0), [(.72, -1.5), (.72, .62), (.6, .69), (.58, 1.22), (.41, 1.35), (.3, 2.92),
                (.42, 3.33), (.42, 3.5), (.23, 3.75), (.09, 23.88), (.27, 24.16), (.17, 24.51), (0, 25)], 12, BRONZE)
            solids.append(Point(x, y).buffer(.72, quad_segs=3))
    return shapely.union_all(solids)


# --- All of them --------------------------------------------------------------------------------------------

# The statues of the towns: place, direction of a side.
TOWNS = [(650083.4, 6862963.2, 0), (650082.5, 6863000.9, 0), (650205.3, 6862903.0, -34.7), (650235.8, 6862925.2, -34.7), (650160.0, 6863157.7, -34.7), (650190.5, 6863179.8, -34.7), (650312.1, 6863119.8, 0), (650313.3, 6863082.2, 0)]
# The pylons of the bridge, two on the right bank and two on the left.
PYLONS = [(649669.7, 6862913.9), (649621.0, 6862912.1), (649658.8, 6862777.5), (649609.9, 6862776.3)]
#         middle, direction of x (degrees from the east), level of the ground, houses of the survey they replace
PLACES = {
    "concorde": (650197.9, 6863041.4, 63.4, 33.0, ()),
    "madeleine": (650446.5, 6863546.4, -26.5, 35.4, ("0000000000158567",)),
    "dome": (649556.6, 6861884.5, -4.8, 38.7, ("0000000253244903", "0000000253244904")),
    "vendome": (650809.4, 6863258.5, 54.0, 33.5, ()),
    "bourbon": (650021.0, 6862683.5, -25.3, 38.5, ()),
    "alexandre": (649639.9, 6862845.0, 1.8, 34.8, ()),
    "pantheon": (652015.5, 6860881.4, -108.72, 58.4, ("0000000241930812", "0000000253232436")),
    "republique": (653332.5, 6863240.9, -42.3, 37.2, ("0000000000159108",))}


def build(name, homes, survey, part=0):
    return PA.placed(PLACES[name], globals()[name], homes, survey, part)
