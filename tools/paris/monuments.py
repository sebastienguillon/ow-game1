"""More monuments for bake.py: the obelisk with the fountains and statues around it, the Madeleine, the dome of the
Invalides, the column on the Place Vendome, the front of the Palais Bourbon that looks over its bridge, and the pylons of the Pont
Alexandre III. In the east, the Monument a la Republique. On the Left Bank, the Pantheon. In the north, the Gare
Saint-Lazare, the Gare du Nord, the Gare de l'Est and the mills of Montmartre.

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
from churches import GOLD, SLATE, between, column, pediment, plane, round_top, tent
from churches_west import order
from louvre import BRONZE
from notre_dame import DARK, GLASS, LEAD, STONE, UP, WOOD, Frame, wall

ROSE = 14                       # granite of Aswan
SCARLET = 18                    # the painted mill on boulevard de Clichy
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


# --- The two stations of the tenth arrondissement -----------------------------------------------------------

def surveyed_plan(plans):
    """Keep the surveyed footprint for collision, closing narrow gaps between survey polygons."""
    g = shapely.union_all(list(plans.values()))
    return g.buffer(.15, join_style="mitre").buffer(-.15, join_style="mitre").simplify(.4)


def lettering(m, word, x, y, out, high, finish, F=FRONT):
    """Draw the names as strokes so that they need no new texture."""
    paths = {
        "A": [[(0, 0), (3, 10), (6, 0)], [(1, 3), (5, 3)]],
        "B": [[(0, 0), (0, 10), (5, 10), (6, 9), (6, 6), (5, 5), (0, 5)], [(5, 5), (6, 4), (6, 1), (5, 0), (0, 0)]],
        "D": [[(0, 0), (0, 10), (4, 10), (6, 8), (6, 2), (4, 0), (0, 0)]],
        "E": [[(6, 10), (0, 10), (0, 0), (6, 0)], [(0, 5), (5, 5)]],
        "G": [[(6, 8), (4, 10), (1, 10), (0, 9), (0, 1), (1, 0), (5, 0), (6, 1), (6, 5), (3, 5)]],
        "I": [[(1, 10), (5, 10)], [(3, 10), (3, 0)], [(1, 0), (5, 0)]],
        "L": [[(0, 10), (0, 0), (6, 0)]],
        "N": [[(0, 0), (0, 10), (6, 0), (6, 10)]],
        "O": [[(0, 2), (0, 8), (2, 10), (4, 10), (6, 8), (6, 2), (4, 0), (2, 0), (0, 2)]],
        "R": [[(0, 0), (0, 10), (5, 10), (6, 9), (6, 6), (5, 5), (0, 5)], [(3, 5), (6, 0)]],
        "S": [[(6, 9), (5, 10), (1, 10), (0, 9), (0, 6), (6, 4), (6, 1), (5, 0), (1, 0), (0, 1)]],
        "T": [[(0, 10), (6, 10)], [(3, 10), (3, 0)]],
        "U": [[(0, 10), (0, 1), (1, 0), (5, 0), (6, 1), (6, 10)]],
        "Z": [[(0, 10), (6, 10), (0, 0), (6, 0)]],
        "'": [[(3, 10), (2, 7)]],
        "-": [[(1, 5), (5, 5)]]}
    for i, letter in enumerate(word):
        for path in paths.get(letter, []):
            line = shapely.LineString((np.array(path) + [(i - (len(word) - 1) / 2) * 9.5 - 3, 0]) * high * .1 + [x, y])
            m.relief(F, line.buffer(high * .063, cap_style="square", join_style="mitre"), out, out + .04, finish, sides=False)


def station_clock(m, x, h, out, r, F=FRONT, finish=BRONZE):
    """The white dial, hour marks and two hands, on a dark bezel."""
    dial = Point(x, h).buffer(r, quad_segs=8)
    m.relief(F, dial.buffer(.18, quad_segs=1), out - .4, out, finish)
    m.relief(F, dial, out, out + .06)
    for i in range(12):
        v = np.array([math.sin(i * math.pi / 6), math.cos(i * math.pi / 6)]) * r
        for start, end in ([(.72, .93), (0, .61)] if i in (2, 10) else [(.72, .93)]):
            line = shapely.LineString([[x, h] + v * s for s in (start, end)])
            m.relief(F, line.buffer(.05, cap_style="square"), out + .06, out + .1, DARK, sides=False)


def fanlight(m, x, sill, r, spring, out, spokes=False):
    """Round-headed glass with a limestone archivolt and iron glazing bars."""
    light = round_top(2 * r, spring - sill + r, x, sill, 12)
    m.relief(FRONT, light, out - .05, out, GLASS, sides=False)
    m.relief(FRONT, light.buffer(.65, join_style="mitre").difference(light), out - .14, out + .4)
    if spokes:
        # Two concentric half rings at the Gare de l'Est.
        half = box(x - r, spring, x + r, spring + r)
        for radius in (.36 * r, .7 * r):
            ring = Point(x, spring).buffer(radius, quad_segs=10)
            m.relief(FRONT, half.intersection(ring.difference(ring.buffer(-.15))), out, out + .17, LEAD)
        for a in np.linspace(.0, math.pi, 17)[1:-1]:
            line = shapely.LineString([(x, spring), (x + r * math.cos(a), spring + r * math.sin(a))])
            m.relief(FRONT, line.buffer(.07, cap_style="flat"), out, out + .13, LEAD)
    else:
        for i in range(-int(r), int(r) + 1):
            if abs(i) >= r:
                continue
            t = .16 if i % 4 == 0 else .045
            m.block(FRONT, x + i - t, x + i + t, sill, spring + math.sqrt(r * r - i * i), out, out + 2 * t, STONE if i % 4 == 0 else LEAD)
        for h in np.arange(sill + 1.8, spring + r, 1.8):
            w = math.sqrt(r * r - max(0, h - spring) ** 2)
            m.block(FRONT, x - w, x + w, h, h + .07, out, out + .08, LEAD)


def train_shed(m, x, half, front, back, eave, peak):
    """Two slopes of glass and zinc, with a raised lantern running along the ridge."""
    section = Polygon([(x - half, -4), (x + half, -4), (x + half, eave), (x, peak), (x - half, eave)])
    m.relief(FRONT, section, -back, -front, back=True)

    def edge(t, y):
        return x + side * half * t, y, peak + .04 + t * (eave - peak)

    for side in (-1, 1):
        for a, b, finish in ((0, .22, LEAD), (.22, .77, TW.SMOKE), (.77, 1, LEAD)):
            plane(m, [edge(a, front), edge(a, back), edge(b, back), edge(b, front)], finish)
        for y in np.arange(front, back - .25, 5):
            plane(m, np.array([edge(.22, y), edge(.22, y + .23), edge(.77, y + .23), edge(.77, y)]) + UP * .07, LEAD)
    wide = half * .105
    m.relief(FRONT, box(x - wide, peak - 1.5, x + wide, peak + .55), -back, -front - .5, BRONZE, back=True)
    tent(m, (x, front + .4), (x, back), wide + .18, peak + .56, peak + 1.12, LEAD)


def station_bays(m, F, a, b, n, sill, h, out, arch=False):
    """Repeated mullioned windows and their stone sills."""
    step = (b - a) / n
    for i in range(n):
        x, r = a + (i + .5) * step, .32 * step
        hole = round_top(2 * r, h, x, sill, 4) if arch else box(x - r, sill, x + r, sill + h)
        m.relief(F, hole, out - .04, out + .06, GLASS, sides=False)
        m.block(F, x - .065, x + .065, sill, sill + h, out, out + .15, LEAD)
        m.block(F, x - r, x + r, sill + h * .65, sill + h * .65 + .13, out, out + .15, LEAD)
        m.block(F, x - r - .17, x + r + .17, sill - .22, sill, out, out + .26)


def gare_du_nord(m, plans):
    """Hittorff's three arches, the northern cities and the great train shed."""
    # The clock is slightly east of the survey origin.
    mid = .85
    train_shed(m, mid, 35, .55, 190, 18.3, 30.1)
    train_shed(m, -46.6, 12.5, 10, 190, 10, 15.3)
    train_shed(m, 56.0, 20.2, 10, 190, 9.7, 17.4)
    for side in (-1, 1):
        x = mid + side * 58
        m.relief(FRONT, box(x - 22.8, -3, x + 22.8, 17.5), -11, .45, back=True)
        station_bays(m, FRONT, x - 22, x + 22, 12, 9.5, 6.13, .45, True)
        m.ledge(FRONT, x - 23, x + 23, 16.4, 1.12, .45, .96)
        pediment(m, FRONT, mid + side * 69.5, 17.52, 11.4, 5.7, 1.2, 11)
    # Main portals and doors at pavement level.
    m.block(FRONT, -79.6, 81.3, -2.5, 8.67, -1.5, .61)
    for a, b, count in ((-79.6, -34.3, 12), (-34.3, 36, 18), (36, 81.3, 12)):
        station_bays(m, FRONT, a, b, count, -.32, 7.65, .61)
        for x in np.linspace(a, b, count + 1):
            m.lathe((x, -1.13, 0), [(.57, -.6), (.57, .41), (.42, .62), (.36, 6.81), (.57, 7.18), (.57, 7.43)], 8)
    m.ledge(FRONT, -79.9, 81.6, 7.42, 1.24, .6, 1.3)
    fanlight(m, mid, 9.32, 10.1, 15.13, -.48)
    station_clock(m, mid, 16.05, .24, 1.32)
    for side in (-1, 1):
        fanlight(m, mid + side * 24.3, 9.31, 4.65, 14.6, -.48)
        p = [(mid + side * 35, 18.3), (mid, 30.1)]
        m.relief(FRONT, shapely.LineString(p).buffer(.48, cap_style="square"), -.7, .85)
    m.block(FRONT, mid - 10.1, mid + 10.1, 7.64, 9.06, 1.41, 2.08)
    lettering(m, "GARE DU NORD", mid, 7.92, 2.09, .86, BRONZE)
    # Nine capitals on the attic and fourteen towns below the arches.
    for i, d in enumerate((-77.1, -62.8, -33, -15.1, 15.1, 33, 62.8, 77.1)):
        x = mid + d
        h = 27.1 if abs(d) < 20 else 21.3 if abs(d) < 40 else 20.1
        m.block(FRONT, x - 3.2, x + 3.2, -3, h, -1.2, 1.63)
        for off in (-2.32, 2.32):
            m.block(FRONT, x + off - .74, x + off + .74, -.9, h - 2.45, 1.6, 2.48)
            m.ledge(FRONT, x + off - 1, x + off + 1, h - 3.4, .73, 2.42, .39)
            m.block(FRONT, x + off - .93, x + off + .93, -.95, 1.3, 1.55, 2.72)
            for shift in (-.58, .58):
                m.lathe(FRONT.at([x + off + shift, h - 3.71], 2.59), [(.38, -.2), (.38, .2), (.24, .26), (0, .28)], 10, STONE, along=FRONT.n)
        m.saint(FRONT, x + (1.8 if d > 0 else -1.8), h + .75, 1.62, 4.24, i, True)
        station_bays(m, FRONT, x - 1.8, x + 1.8, 1, 9.6, 5.6, 1.63, True)
        m.ledge(FRONT, x - 3.55, x + 3.55, h - .64, .93, 1.6, 1.38)
        m.block(FRONT, x - 3.12, x + 3.12, h, h + .75, .2, 2.34)
        lettering(m, "NORD", x, h - 2.08, 1.68, 1.04, BRONZE)
    m.block(FRONT, mid - 1.5, mid + 1.5, 29.63, 30.98, -1.13, 1.32)
    m.saint(FRONT, mid, 30.98, .4, 4.55, 9, True)
    for x in (-27, -24.3, -21.6, -8.75, -6.25, -3.75, -1.25, 1.25, 3.75, 6.25, 8.75, 21.6, 24.3, 27):
        m.block(FRONT, mid + x - .8, mid + x + .8, 8.3, 9.46, -.85, 1.24)
        m.statue(FRONT, mid + x, 9.46, .52, 4.06)
        m.buds(FRONT.at([mid + x + .47, 11.63], .69), (.22, .23, .62))
        m.relief(FRONT, Point(mid + x - .34, 11.1).buffer(.48, quad_segs=3), .87, 1.06)
    # The low western wing alongside the platforms.
    m.relief(FRONT, box(-74.4, -4.5, -59, 11.5), -151, -11, back=True)
    m.relief(FRONT, box(-69.8, -4.5, -59, 11.5), -190, -151, back=True)
    for a, b, x in ((-151, -11, 74.4), (-190, -151, 69.8)):
        station_bays(m, LEFT, a, b, round((b - a) / 4.6), 2.7, 6.8, x, True)
        m.ledge(LEFT, a, b, 10.7, .84, x, .53)
    return surveyed_plan(plans)


def gare_de_l_est(m, plans):
    """The two matching gables, each over its own arched gallery."""
    # The passenger halls flank a low glazed court. The forecourt slopes down at the ends.
    m.relief(FRONT, box(-88.8, -6.5, 89.5, 8.53), -43, 16.8, back=True)
    m.relief(FRONT, box(-101, -6, 101.5, 16.8), -42.7, -29.4, back=True)
    m.relief(FRONT, box(-18.5, 8.5, 18.5, 18.4), -6.2, 12.35, back=True)
    station_bays(m, FRONT, -18.5, 18.5, 9, 10.1, 4.65, 12.35, True)
    m.ledge(FRONT, -18.5, 18.5, 17.4, .83, 12.35, .63)
    for x in np.arange(-26.4, 27, 8.8):
        tent(m, (x, 6), (x, 29.5), 4.4, 8.53, 10.7, TW.SMOKE)
    for x in (-81.7, -31.4, 33.25, 82.4):
        # The four office pavilions have a rusticated corner and three upper windows.
        m.relief(FRONT, box(x - 7.07, 8.39, x + 7.07, 18.5), -29.5, 17.6, back=True)
        station_bays(m, FRONT, x - 6, x + 6, 3, 9.54, 4.17, 17.6, True)
        station_bays(m, FRONT, x - 6, x + 6, 3, 14.8, 2.23, 17.6)
        for dx in (-6.36, 6.36):
            for y in np.arange(8.7, 17.75, .85):
                m.block(FRONT, x + dx - .71, x + dx + .71, y, y + .77, 17.45, 17.86)
        m.ledge(FRONT, x - 7.3, x + 7.3, 17.64, .93, 17.56, .89)
        m.rail(FRONT, x - 6.96, x + 6.96, 18.5, .82, 17.28)
        tent(m, (x, -17.45), (x, 29), 7.04, 18.57, 19.98, LEAD, 5)
        m.relief(FRONT, Polygon([(x - 7.04, 18.5), (x + 7.04, 18.5), (x, 19.98)]), 16.8, 17.45, LEAD)
    for x in (-57.3, 57.4):
        train_shed(m, x, 14.85, -1.03, 43, 16.2, 22.9)
        fanlight(m, x, 8.68, 11.46, 8.94, 1.14, True)
        # A dentilled cornice follows the two rakes up to Strasbourg or Verdun.
        for side in (-1, 1):
            line = shapely.LineString([(x, 22.72), (x + side * 15, 15.95)])
            m.relief(FRONT, line.buffer(.52, cap_style="square"), .94, 1.86)
            for dx in np.arange(.42, 15, .95):
                u, h = x + side * dx, 22.56 - dx * .45
                m.block(FRONT, u - .22, u + .22, h - 1.08, h, 1.0, 1.48)
        m.block(FRONT, x - 1.27, x + 1.27, 21.84, 23.45, -.72, 1.35)
        m.saint(FRONT, x, 23.45, .35, 3.11)
    # The recessed doors share an iron and glass canopy along the arcade.
    for a, b in ((-89, -24.4), (26.1, 89.6)):
        pitch = (b - a) / 14
        for i in range(14):
            x = a + pitch * (i + .5)
            door = round_top(3.43, 6.27, x, -.28, 6)
            m.relief(FRONT, door, 16.74, 16.91, TW.SMOKE, sides=False)
            m.relief(FRONT, door.buffer(.26, join_style="mitre").difference(door), 16.79, 17.42)
            for dx in (-.89, 0, .89):
                m.block(FRONT, x + dx - .066, x + dx + .066, -.31, 5.95 - .46 * abs(dx), 16.89, 17.05)
            for h in (2.62, 4.25):
                m.block(FRONT, x - 1.72, x + 1.72, h, h + .14, 16.9, 17.04)
            arch = box(x - pitch * .5, 4.4, x + pitch * .5, 8.52).difference(round_top(pitch - .72, 6.36, x, 0, 6))
            m.relief(FRONT, arch, 17.61, 18.38)
        for x in np.linspace(a, b, 15):
            m.lathe((x, -18, 0), [(.49, -.73), (.51, .42), (.35, .57), (.28, 4.06), (.48, 4.28), (.51, 4.52)], 8)
            m.block(FRONT, x - .07, x + .07, 7.1, 7.35, 18.2, 23.56, BRONZE)
            t = Polygon([(18.35, 5.96), (23.31, 7.29), (18.35, 7.29)])
            m.relief(FRONT.cut(x), t.difference(t.buffer(-.095, join_style="mitre")), -.07, .07, BRONZE, back=True)
        m.ledge(FRONT, a, b, 7.88, .61, 18.38, .65)
        m.rail(FRONT, a, b, 8.53, .84, 18.19, step=1.01)
        m.block(FRONT, a, b, 7.32, 7.46, 18.02, 23.54, TW.SMOKE)
        m.block(FRONT, a, b, 7.16, 7.56, 23.44, 23.68, BRONZE)
        x = (a + b) / 2
        m.block(FRONT, x - 7, x + 7, 6.35, 7.5, 23.45, 23.78, BRONZE)
        lettering(m, "GARE DE L'EST", x, 6.55, 23.78, .77, STONE)
        m.block(FRONT, x - 2.85, x + 2.85, 8.45, 9.54, 16.7, 18.74)
        station_clock(m, x, 9.36, 18.97, 1.23)
    station_bays(m, FRONT, -24.4, 26.1, 11, -.2, 6.5, 16.8, True)
    m.ledge(FRONT, -24.4, 26.1, 7.91, .78, 16.8, 1.35)
    for F, a, b, x in ((LEFT, -28, 17, 88.77), (RIGHT, -17, 28, 89.47)):
        station_bays(m, F, a, b, 10, 9.65, 4.4, x, True)
        station_bays(m, F, a, b, 10, 14.8, 2.23, x)
        station_bays(m, F, a, b, 10, .1, 6.5, x + .05, True)
        m.ledge(F, a, b, 17.64, .93, x, .71)
    return surveyed_plan(plans)


def turned(m, angle, draw):
    """Draws in axes that are turned to the left by this angle (degrees)."""
    a, s = math.radians(angle), type(m)()
    draw(s)
    back = np.array([[math.cos(a), math.sin(a), 0], [-math.sin(a), math.cos(a), 0], [0, 0, 1]])
    for p, n, f in zip(s.p, s.n, s.f):
        m.add(p @ back, n @ back, f)


# The sides of the Gare Saint-Lazare. The streets beside it climb, so the ground floor has its windows high up. And the lower range between
# the two courts: big arched windows, small ones above, a balustrade.
LV.STYLES.update({
    "lazare": dict(pitch=4.8, floors=[(3.7, 2.7, "arch", None, 1, 1.7), (8.9, 3.2, "flat", None, 1, 1.7), (13.4, 2.9, "arch", None, 1, 1.7), (18.95, 1.7, "flat", None, 1, 1.5)],
        order=[(8.3, 17.7, .95, .32, 0)], ledges=[(.0, .9, .2), (7.5, .75, .4), (17.8, .85, .6), (21.6, 1.1, .8)], rail=None),
    "lazare_link": dict(pitch=5.15, floors=[(.2, 4.2, "flat", None, 1, 3.3), (7.7, 5.6, "arch", "", 1, 3.3), (14.5, 1.7, "flat", None, 1, 1.9)],
        order=[(6.9, 13.7, .8, .28, 0)], ledges=[(.0, .5, .2), (5.7, .8, .45), (13.8, .5, .35), (16.7, 1.1, .75)], rail=17.8),
    "lazare_yard": dict(pitch=4.9, floors=[(4.9, 2.7, "arch", None, 1, 1.6)], order=[(.0, 8.4, .8, .22, 0)], ledges=[(.0, .5, .2), (8.4, .9, .5)], rail=None)})


def paired_window(m, F, x):
    """Two floors in one tall recess under a flat arch: two windows on each, and a small balustrade."""
    w, a = 1.4, np.linspace(1, -1, 9)
    hole = Polygon([(x - w, 8.65), (x + w, 8.65), *((x + w * q, 15.55 + .75 * math.sqrt(1 - .82 * q * q)) for q in a)])
    panes = [box(x + e * .8 - .6, y0, x + e * .8 + .6, y1).intersection(hole.buffer(-.1)) for e in (-1, 1) for y0, y1 in ((8.9, 12.1), (13.05, 17))]
    m.relief(F, hole.difference(shapely.union_all(panes)), -.6, -.28)
    m.relief(F, shapely.union_all(panes), -.52, -.5, GLASS, sides=False)
    for e in (-1, 1):
        for x0, x1, y0, y1 in ((x + e * .8 - .05, x + e * .8 + .05, 8.9, 12.1), (x + e * .8 - .05, x + e * .8 + .05, 13.05, 15.9), (x + e * .8 - .6, x + e * .8 + .6, 11.2, 11.3), (x + e * .8 - .6, x + e * .8 + .6, 14.9, 15.0)):
            m.relief(F, box(x0, y0, x1, y1), -.5, -.44, LV.PAINT, sides=False)
    m.rail(F, x - w, x + w, 8.65, .8, -.02, step=.4)
    m.block(F, x - .26, x + .26, 15.95, 16.95, 0, .24)
    m.buds(F.at([x, 16.8], .24), (.3, .28, .5))
    return hole


def station_front(m, F, l):
    """The front of the Gare Saint-Lazare on one of its two courts: seven bays between two pavilions with tall roofs."""
    t = 12.4                                                    # width of a pavilion
    h = l / 2 - t
    pitch = 2 * h / 7
    bays = (np.arange(7) - 3) * pitch
    courses = shapely.union_all([box(-l / 2, y, l / 2, y + .46) for y in np.arange(.75, 6.9, .52)])

    def rough(shape, holes, z):
        """A ground floor of rusticated stone. Its courses stand out a little."""
        wall(m, F, z, shape, holes, .7)
        m.relief(F, courses.intersection(shape).difference(shapely.union_all(holes).buffer(.02)), z, z + .07)
    # Ground floor: seven arches, in 1984 with glass doors.
    doors = [LV.opening(m, F, x, 3.0, (-.3, 6.2, "arch", None, 1), 0) for x in bays]
    rough(box(-h, -1.5, h, 7.6), doors, 0)
    for x in bays:
        m.relief(F, Polygon([(x - .22, 5.75), (x + .22, 5.75), (x + .36, 6.75), (x - .36, 6.75)]), 0, .22)
    m.relief(F, box(-9.0, 6.42, 9.0, 7.62), 0, .1)
    lettering(m, "GARE SAINT-LAZARE", 0, 6.62, .1, .8, DARK, F)
    m.ledge(F, -h, h, 7.62, .7, 0, .42)
    # Two floors behind one order of flat pillars, and an attic with small windows.
    holes = [paired_window(m, F, x) for x in bays]
    for x in bays:
        holes += [LV.opening(m, F, x + e * .95, .85, (18.98, 1.72, "flat", None, 1), 0) for e in (-1, 1) if abs(x) > 1]
    wall(m, F, 0, box(-h, 7.6, h, 22.6), holes, .4)
    for x in (np.arange(8) - 3.5) * pitch:
        x = min(max(x, -h + .5), h - .5)
        LV.pilaster(m, F, x, 1.05, 8.4, 17.75, .32)
        m.block(F, x - .42, x + .42, 18.7, 21.5, 0, .22)
        m.buds(F.at([x, 20.7], .22), (.36, .26, .62))
        m.block(F, x - .55, x + .55, 22.6, 23.35, -.4, .3)
    m.ledge(F, -h, h, 17.8, .85, 0, .65)
    m.ledge(F, -h, h, 21.6, 1.0, 0, .8)
    m.block(F, -h, h, 22.55, 23.1, -.35, .12)
    # The clock in its own small house on the roof, under a curved gable with the arms of the city.
    m.block(F, -2.55, 2.55, 18.6, 25.0, -2.6, .42)
    for e in (-1, 1):
        m.block(F, e * 2.3 - .42, e * 2.3 + .42, 18.7, 24.9, .4, .78)
        m.buds(F.at([e * 2.3, 24.1], .78), (.42, .3, .6))
        m.relief(F, Polygon([(e * 2.5, 22.7), (e * 4.5, 22.7), (e * 4.2, 23.35), (e * 3.2, 23.7), (e * 2.7, 24.9), (e * 2.5, 24.9)]), -.35, .25)
    m.ledge(F, -3.3, 3.3, 24.9, .55, .42, .7)
    bow = Polygon([(3.3 * q, 25.45 + 1.75 * (1 - q * q)) for q in np.linspace(-1, 1, 13)])
    m.relief(F, bow, -2.6, .55)
    m.relief(F, bow.difference(bow.buffer(-.34, join_style="mitre")), .55, 1.1)
    m.relief(F, Polygon([(-.85, 25.2), (.85, 25.2), (.95, 26.7), (.6, 27.4), (-.6, 27.4), (-.95, 26.7)]), .4, 1.05)
    m.buds(F.at([[0, 26.3], [0, 27.75], [-.55, 27.7], [.55, 27.7], [-1.6, 25.95], [1.6, 25.95]], .95), [(.5, .3, .6), (.32, .3, .55), (.28, .28, .4), (.28, .28, .4), (.62, .2, .3), (.62, .2, .3)])
    station_clock(m, 0, 21.9, .5, 1.32, F, LEAD)
    m.lathe(F.at([0, 27], -3.2), [(.09, 0), (.06, 9.5), (0, 9.6)], 5, LEAD)
    # Round windows in the slate, chimneys behind.
    for x in bays:
        if abs(x) > 1:
            eye = Point(x, 25.5).buffer(.62, quad_segs=3)
            m.relief(F, eye.difference(Point(x, 25.5).buffer(.4, quad_segs=3)), -2.6, -.95, LEAD)
            m.relief(F, Point(x, 25.5).buffer(.4, quad_segs=3), -1.2, -1.15, GLASS, sides=False)
    for x in (-2.5, -.52, .52, 2.5):
        m.relief(F, box(x * pitch - 1.0, 26, x * pitch + 1.0, 29.7), -7.0, -5.9, back=True)
        m.relief(F, box(x * pitch - 1.2, 29.7, x * pitch + 1.2, 30.0), -7.2, -5.7, back=True)
    for e in (-1, 1):
        # A pavilion: one great window with three lights, a smaller one in stone above, and a tall roof.
        c, z = e * (h + t / 2), .45
        a, b = c - t / 2, c + t / 2
        gate = LV.opening(m, F, c, 3.4, (-.3, 6.3, "arch", None, 1), 0, z)
        rough(box(a, -1.5, b, 7.6), [gate, *(LV.opening(m, F, c + k * 4.1, 1.1, (3.4, 2.1, "flat", None, 1), 0, z) for k in (-1, 1))], z)
        m.relief(F, Polygon([(c - .24, 5.85), (c + .24, 5.85), (c + .4, 6.9), (c - .4, 6.9)]), z, z + .24)
        m.ledge(F, a, b, 7.62, .7, z, .42)
        great = round_top(4.3, 8.1, c, 8.75, 8)
        panes = [q.intersection(great.buffer(-.12)) for k in (-1, 0, 1) for q in (box(c + k * 1.4 - .55, 8.9, c + k * 1.4 + .55, 12.2), box(c + k * 1.4 - .55, 13.2, c + k * 1.4 + .55, 17))]
        m.relief(F, great.difference(shapely.union_all(panes)), z - .7, z - .3)
        m.relief(F, shapely.union_all(panes), z - .6, z - .58, GLASS, sides=False)
        for k in (-1, 0, 1):
            m.relief(F, shapely.union_all([box(c + k * 1.4 - .05, 8.9, c + k * 1.4 + .05, 12.2), box(c + k * 1.4 - .55, 11.2, c + k * 1.4 + .55, 11.3), box(c + k * 1.4 - .05, 13.2, c + k * 1.4 + .05, 15.8)]), z - .58, z - .5, LV.PAINT, sides=False)
        m.rail(F, c - 2.15, c + 2.15, 8.75, .8, z - .02, step=.43)
        m.relief(F, great.buffer(.5, join_style="mitre").difference(great).intersection(box(a, 14.7, b, 18)), z, z + .16)
        m.block(F, c - .3, c + .3, 16.7, 17.7, z, z + .4)
        m.buds(F.at([[c, 17.3], [c - 1.9, 17.0], [c + 1.9, 17.0]], z + .3), [(.36, .3, .55), (.55, .16, .4), (.55, .16, .4)])
        holes = [great]
        holes += [LV.opening(m, F, c + k * 4.35, .8, (y, high, "flat", None, 1), 0, z) for k in (-1, 1) for y, high in ((9.0, 3.0), (13.5, 1.8))]
        holes += [LV.opening(m, F, c + k * 1.5, .85, (18.98, 1.72, "flat", None, 1), 0, z) for k in (-1, 0, 1)]
        wall(m, F, z, box(a, 7.6, b, 22.6), holes, .5)
        for k in (-5.6, -3.1, 3.1, 5.6):
            LV.pilaster(m, F, c + k, .95, 8.4, 17.75, .3, z)
        for k in (-4.35, 4.35):
            m.relief(F, Point(c + k, 20.1).buffer(.85, quad_segs=4).difference(Point(c + k, 20.1).buffer(.62, quad_segs=4)), z, z + .16)
            m.buds(F.at([c + k, 20.1], z), (.5, .5, .22))
            m.block(F, c + k - 1.2, c + k + 1.2, 12.6, 12.85, z, z + .22)
        for k in (-5.6, -2.9, 2.9, 5.6):
            m.block(F, c + k - .42, c + k + .42, 18.7, 21.5, z, z + .2)
        m.ledge(F, a - .1, b + .1, 17.8, .85, z, .65)
        m.ledge(F, a - .15, b + .15, 21.6, 1.0, z, .85)
        m.relief(F, box(a, 22.6, b, 23.5), z - .4, z + .05, back=True)
        # The round window that stands before the slate.
        eye = Point(c, 25.6)
        m.relief(F, box(c - 2.1, 22.6, c + 2.1, 25.3).union(eye.buffer(1.75, quad_segs=6)).difference(eye.buffer(.95, quad_segs=6)), -3.2, z + .05)
        m.relief(F, eye.buffer(1.75, quad_segs=6).difference(eye.buffer(1.4, quad_segs=6)), z + .05, z + .4)
        m.relief(F, eye.buffer(1.2, quad_segs=6).difference(eye.buffer(.95, quad_segs=6)), z + .05, z + .25)
        m.relief(F, eye.buffer(.95, quad_segs=6), z - .3, z - .28, GLASS, sides=False)
        for k in (-1, 1):
            m.buds(F.at([c + k * 2.0, 24.2], z + .1), (.45, .35, 1.0))
        m.buds(F.at([c, 27.4], z + .2), (.7, .3, .45))
        # Slate up to a small flat hip, with lead along the edges and a finial.
        foot, head = [(a + .3, 23.0, z - .4), (b - .3, 23.0, z - .4), (b - .3, 23.0, -11.8), (a + .3, 23.0, -11.8)], [(a + 2.3, 31.2, -2.2), (b - 2.3, 31.2, -2.2), (b - 2.3, 31.2, -9.7), (a + 2.3, 31.2, -9.7)]
        at = lambda q: F.at([q[0], q[1]], q[2])
        top = at((c, 32.2, -5.95))
        for i in range(4):
            j = (i + 1) % 4
            plane(m, [at(foot[i]), at(foot[j]), at(head[j]), at(head[i])], SLATE)
            plane(m, [at(head[i]), at(head[j]), top], LEAD)
            limb(m, [at(foot[i]), at(head[i])], [.17, .17], LEAD, 5)
            limb(m, [at(head[i]), at(head[j])], [.2, .2], LEAD, 5)
        m.relief(F, box(a, 22.6, b, 23.5), -12.2, -11.8, back=True)
        for u in (a, b):
            m.relief(F.cut(u), box(-12.2, 21.5, z, 23.5), -.2, .2, back=True)
        m.lathe(top, [(.55, -.2), (.3, .3), (.34, .6), (.1, .9), (.1, 1.5), (.26, 1.75), (.1, 2.0), (.04, 2.2), (.03, 5.4), (0, 5.45)], 8, LEAD)
        for k, y in ((-3.6, 26.0), (3.6, 26.0), (-1.9, 28.9), (0, 28.9), (1.9, 28.9)):
            back = z - .4 - (y - 23.0) / 8.2 * 1.85
            m.relief(F, Point(c + k, y).buffer(.55, quad_segs=3).difference(Point(c + k, y).buffer(.33, quad_segs=3)), back - 1.0, back + .35, LEAD)
            m.relief(F, Point(c + k, y).buffer(.33, quad_segs=3), back + .05, back + .1, GLASS, sides=False)


# The roofs over the platforms, across the tracks: [(place, height)], first the low part next to the hall, then the high one.
SHEDS = [[(-65, 19.6), (-40.5, 30.3), (-10.4, 18.0), (5.6, 22.6), (26.5, 14.2), (34.6, 17.4), (44.6, 13.4), (55.0, 17.5), (64.2, 14.2), (69.6, 17.4), (75.6, 14.2), (83.4, 17.5), (92.4, 13.4), (107.0, 18.6), (120.5, 14.4)],
    [(-65, 19.6), (-40.5, 30.3), (-13.2, 18.9), (4.9, 27.6), (25.6, 18.9), (34.0, 24.6), (43.6, 18.9), (67.2, 29.0), (91.6, 18.6), (92.4, 13.8), (107.0, 21.4), (120.5, 14.4)]]


def lazare_sheds(m):
    """The long halls of iron, glass and zinc. Their axes follow the tracks, 19.5 degrees to the left of the building's."""
    start = lambda u: (64.0 - .3338 * u) / .9426                    # the hall for the travellers stands across them
    end = lambda u: min(188.6 + (u + 59.2) * .0512, 196.5)
    west = lambda v: -66.6 + max(0.0, v - 92) * .042                  # their wall follows the Rue de Rome
    cut = 113.0
    for k, line in enumerate(SHEDS):
        for (u0, h0), (u1, h1) in zip(line[:-1], line[1:]):
            if u1 - u0 < 2:
                continue
            up = h1 > h0
            low, high, hl, hh = (u0, u1, h0, h1) if up else (u1, u0, h1, h0)
            t_ = (0, .22, .78, 1) if u1 - u0 > 9 else (0, .3, .85, 1)
            for t0, t1, finish in zip(t_[:-1], t_[1:], (LEAD, TW.SMOKE, LEAD)):
                a, b = low + (high - low) * t0, low + (high - low) * t1
                ha, hb = hl + (hh - hl) * t0, hl + (hh - hl) * t1
                f = lambda u: start(u) if k == 0 else max(cut, start(u))
                g = lambda u: cut if k == 0 else end(u)
                if low == -65 and t0 == 0:
                    plane(m, [(west(f(a)), f(a), ha), (west(g(a)), g(a), ha), (b, g(b), hb), (b, f(b), hb)], finish)
                else:
                    plane(m, [(a, f(a), ha), (a, g(a), ha), (b, g(b), hb), (b, f(b), hb)], finish)
                if finish == TW.SMOKE:
                    for v in np.arange(max(f(a), f(b)) + 2.5, min(g(a), g(b)), 5.0):
                        plane(m, np.array([(a, v, ha), (a, v + .22, ha), (b, v + .22, hb), (b, v, hb)]) + UP * .06, LEAD)
        # A raised lantern along the big ridges.
        for u, h in line:
            if h > 24.5 and (k or h > 30):
                f, g = (start(u) if k == 0 else cut), (cut if k == 0 else end(u))
                m.relief(FRONT, box(u - 1.5, h - 1.2, u + 1.5, h + .5), -g, -f, LEAD, back=True)
                tent(m, (u, f), (u, g), 1.75, h + .5, h + 1.1, LEAD)
    under = lambda line: Polygon([(line[0][0], 4), *line, (line[-1][0], 4)]).buffer(0)
    # Where the roofs step up, and the gables over the tracks: pale boards on iron, dark below. The trains go in there.
    m.relief(FRONT, under(SHEDS[1]).difference(under(SHEDS[0]).buffer(.05)), -cut - .1, -cut, LV.PAINT)
    F, l = between((120.5, end(120.5)), (west(end(-62)), end(-62)))
    along = lambda u: l / 2 - (u - west(end(-62))) / (120.5 - west(end(-62))) * l
    gable = Polygon([(along(max(u, -62.5)), h) for u, h in SHEDS[1]] + [(along(120.5), 3), (along(-62.5), 3)])
    boards = gable.intersection(box(-l, 10.4, l, 40))
    m.relief(F, gable, -.75, -.7, DARK, sides=False)
    m.relief(F, boards, -.4, 0, LV.PAINT, back=True)
    ribs = shapely.union_all([box(x - .07, 10, x + .07, 40) for x in np.arange(-l / 2 + .8, l / 2, 1.6)]).intersection(gable.buffer(-.2))
    m.relief(F, ribs, 0, .06, LEAD, sides=False)
    m.relief(F, box(-l / 2, 9.7, l / 2, 10.7), -.5, .22, LEAD, back=True)
    rim = shapely.LineString([(along(max(u, -62.5)), h) for u, h in SHEDS[1]]).buffer(.34, cap_style="flat", join_style="mitre")
    m.relief(F, rim, -.5, .3, LEAD, back=True)
    for u, h in SHEDS[1]:
        if h < 19.7:
            m.block(F, along(max(u, -62)) - .3, along(max(u, -62)) + .3, 2.5, h, -.4, .26, LEAD)
    # The wall on the Rue de Rome: posts, and arches filled with boards and glass. And the plain one on the other side.
    F, w = between((west(188), 188), (west(92), 92))
    m.relief(F, box(-w / 2, 0, w / 2, 19.9), -.5, -.3, LEAD)
    bay = w / 12
    for i in range(12):
        x = -w / 2 + (i + .5) * bay
        arch = Polygon([(x - bay * .42, 9.6), (x + bay * .42, 9.6), *((x + bay * .42 * q, 15.2 + 3.0 * math.sqrt(1 - q * q)) for q in np.linspace(1, -1, 11))])
        m.relief(F, arch, -.3, -.12, LV.PAINT)
        for q in np.linspace(-.3, .3, 6):
            m.relief(F, box(x + q * bay - .04, 9.6, x + q * bay + .04, 15.2 + 3.0 * math.sqrt(1 - (q / .42) ** 2)), -.12, -.04, LEAD, sides=False)
        m.block(F, x - bay / 2 - .24, x - bay / 2 + .24, 9, 19.9, -.3, .18, LEAD)
    m.ledge(F, -w / 2, w / 2, 19.3, .7, -.3, .6, LEAD)
    F, w = between((120.5, 24), (120.5, 197))
    m.relief(F, box(-w / 2, 2, w / 2, 14.5), -.5, 0, LV.PAINT)
    for x in np.arange(-w / 2, w / 2, 8.6):
        m.block(F, x - .2, x + .2, 3, 14.5, 0, .2, LEAD)


def gare_saint_lazare(m, plans):
    """Lisch's station of 1889: a front on the Cour de Rome and its twin on the Cour du Havre, a lower range between them, the glass roof
    of the hall where one waits, and the sheds. The travellers' floor lies 4.4 m above the courts, level with the tracks.
    The scan has the western front under the canvas of a building site: its heights are those of the eastern one."""
    main, middle, hall, _, low = (plans[k] for k in PLACES["gare_saint_lazare"][4])
    front = lambda p, n, court: None if n[1] < -.8 and p[1] < 6 else "lazare"
    side = lambda p, n, court: "lazare"
    back = main.intersection(box(-87.9, 14, 130, 60)).buffer(-1, join_style="mitre").buffer(1, join_style="mitre")
    PA.house(m, [
        (main.intersection(box(-130, -5, -40.6, 13.7)), 22.6, None, front),
        (main.intersection(box(52.0, -5, 130, 13.7)), 22.6, None, front),
        (main.intersection(box(-40.6, -5, 52.0, 13.7)), 17.8, [(1.7, 21.2), (4.6, 22.3)], lambda p, n, court: "lazare_link"),
        (main.intersection(box(-130, 13.7, -87.9, 110)), 22.0, [(2.0, 25.9), (5.0, 27.4)], side),
        (back, 22.0, [(2.0, 25.9), (5.0, 27.0)], side),
        (Polygon(middle.exterior), 15.6, PA.FLAT, lambda p, n, court: "lazare" if n[0] > .8 else None),
        (hall, 13.4, None, lambda p, n, court: "lazare_link" if n[0] > .8 else None),
        (low, 9.3, PA.FLAT, lambda p, n, court: "lazare_yard" if n[0] < 0 or n[1] > .7 else None)])
    for a, b in (((-101.6, 2.3), (-40.6, 1.9)), ((52.3, 1.5), (110.2, 3.3))):
        F, l = between(a, b)
        station_front(m, F, l)
        corners = [F.at([x, 0], z)[:2] for x, z in ((-l / 2 + 8, 0), (l / 2 - 8, 0), (l / 2 - 8, -11.7), (-l / 2 + 8, -11.7))]
        LV.roof(m, Polygon(corners), [(2.2, 27.3), (5.0, 28.3)], 22.6)
    # Over the travellers' hall and the rooms before it: glass.
    line = [(-93, 55.5), (112, 53.8)]
    tent(m, *line, 9.8, 13.4, 16.6, TW.SMOKE)
    for t in np.linspace(0, 1, 42):
        p = np.array(line[0]) + (np.array(line[1]) - line[0]) * t
        for e in (-1, 1):
            plane(m, [(p[0] - .12, p[1] + e * 9.8, 13.47), (p[0] + .12, p[1] + e * 9.8, 13.47), (p[0] + .12, p[1], 16.67), (p[0] - .12, p[1], 16.67)], LEAD)
    m.relief(RIGHT, Polygon([(44.5, 13.3), (63.5, 13.3), (53.9, 16.7)]), 111.4, 111.9)
    for x in np.arange(-78, 100, 26.0):
        tent(m, (x - 9, 23), (x + 9, 23), 6.5, 15.6, 18.2, TW.SMOKE)
        for e in (-1, 1):
            m.relief((LEFT, RIGHT)[e > 0], Polygon([(e * 23 - 6.5, 15.6), (e * 23 + 6.5, 15.6), (e * 23, 18.2)]), e * x + 8.9, e * x + 9, LEAD)
    # Glass canopy along the lower range.
    F, l = between((-40.0, 4.75), (51.6, 4.4))
    m.relief(F, box(-l / 2, 4.75, l / 2, 4.87), .1, 4.6, TW.SMOKE, back=True)
    m.relief(F, box(-l / 2, 4.5, l / 2, 5.1), 4.6, 4.8, LEAD, back=True)
    for x in np.linspace(-l / 2 + .3, l / 2 - .3, 19):
        m.block(F, x - .07, x + .07, 4.72, 5.0, .1, 4.6, LEAD)
        t = Polygon([(.1, 3.3), (4.4, 4.75), (.1, 4.75)])
        m.relief(F.cut(x), t.difference(t.buffer(-.1, join_style="mitre")), -.06, .06, LEAD, back=True)
    # The covered bridge to the Hotel Terminus. The street of the courts passes below.
    G = Frame((5.0, 0, 0), (1, 0, 0))
    for side_, H in ((1, G), (-1, Frame((5.0, 0, 0), (-1, 0, 0)))):
        x0, x1 = (-14.2, 4.6) if side_ > 0 else (-4.6, 14.2)
        n = 6
        holes = [LV.opening(m, H, x0 + (i + .5) * (x1 - x0) / n, 1.9, (6.3, 2.0, "flat", None, 1), 0, 2.4) for i in range(n)]
        wall(m, H, 2.4, box(x0, 5.2, x1, 9.0), holes, .3)
        m.ledge(H, x0, x1, 8.8, .5, 2.4, .35)
        m.ledge(H, x0, x1, 5.2, .5, 2.4, .2)
    TW.floor(m, box(2.6, -14.2, 7.4, 4.6), 5.2, 5.5, STONE)
    tent(m, (5.0, -14.2), (5.0, 4.6), 2.6, 9.3, 10.1, LEAD)
    turned(m, 19.5, lazare_sheds)
    # The iron turret on the corner of the Rue de Rome.
    at = (-120.7, 156.0, 0)
    m.lathe(at, [(3.1, 0), (3.1, 8.9), (3.35, 9.1), (3.35, 9.4), (2.7, 9.6)], 8, STONE, True, math.pi / 8)
    m.lathe(at, [(2.55, 9.4), (2.55, 16.6), (2.75, 16.9), (3.5, 17.6), (3.5, 17.85), (2.2, 17.9), (2.2, 21.2), (2.9, 21.7), (2.9, 22.0)], 8, LV.PAINT, True, math.pi / 8)
    m.lathe(at, [(2.9, 22.0), (2.5, 22.3), (2.3, 23.2), (1.6, 24.2), (.7, 24.75), (.2, 24.9), (.2, 25.3), (.05, 25.5), (.03, 27.5), (0, 27.6)], 16, LEAD)
    for i in range(8):
        a = math.pi / 8 + i * math.pi / 4
        d = np.array([math.cos(a), math.sin(a), 0])
        limb(m, [at + d * 2.62 + UP * 9.4, at + d * 2.62 + UP * 17.2], [.15, .15], LEAD, 6)
        limb(m, [at + d * 2.24 + UP * 17.8, at + d * 2.24 + UP * 21.6], [.1, .1], LEAD, 6)
        limb(m, [at + d * 3.4 + UP * 17.8, at + d * 3.4 + UP * 18.85], [.05, .05], LEAD, 4)
        a += math.pi / 4
        e = np.array([math.cos(a), math.sin(a), 0])
        limb(m, [at + d * 3.4 + UP * 18.85, at + e * 3.4 + UP * 18.85], [.05, .05], LEAD, 4)
        n = (d + e) / np.linalg.norm(d + e)
        W = Frame(at + n * 2.36, n)
        m.relief(W, round_top(1.3, 6.4, 0, 10.0, 6), .02, .06, TW.SMOKE, sides=False)
        for x in (-.32, 0, .32):
            m.block(W, x - .03, x + .03, 10.0, 16.0, .04, .1, LEAD)
        m.relief(Frame(at + n * 2.03, n), box(-.62, 18.8, .62, 21.0), .02, .05, TW.SMOKE, sides=False)
    return surveyed_plan(plans)


# --- Montmartre ---------------------------------------------------------------------------------------------

def sails(m, high, out, length, angle, finish):
    """Two crossed stocks on a short axle. Each carries a lattice to one side of the timber."""
    for i in range(4):
        a = math.radians(angle + 90 * i)
        d = np.array([math.cos(a), math.sin(a)])
        e = np.array([-d[1], d[0]])

        def slat(a, b, u, v, depth, color):
            p = Polygon([(0, high) + x * d + y * e for x, y in ((a, u), (b, u), (b, v), (a, v))])
            m.relief(FRONT, p, out - depth, out + depth, color, back=True)

        slat(0, length, -.11, .11, .13, finish)
        width = .20 * length
        for y in (.5 * width, width):
            slat(.23 * length, length, y - .045, y + .045, .06, finish)
        for x in np.linspace(.23 * length, length, 11):
            slat(x - .046, x + .046, -.23, width + .12, .048, finish)
        if finish == SCARLET:
            pts = np.linspace(.18 * length, length, 16)[:, None] * d + [0, high]
            m.buds(FRONT.at(pts, out + .14), (.081, .081, .081), STONE)
    limb(m, [(0, -out + 2.2, high), (0, -out - .24, high)], [.32, .39], TW.ALUMINIUM, 12)
    m.relief(FRONT, Point(0, high).buffer(.29, 4), out + .22, out + .5, GOLD if finish == SCARLET else WOOD)


def moulin_rouge(m, plans):
    """The cabaret on Place Blanche. The hall, lobby and round corner tower share one survey polygon.
    The lettering and starry marquee are invented, like the shop fronts on the boulevard."""
    plan = surveyed_plan(plans)
    base = plan.difference(box(11.9, -10, 23, -5.3))
    TW.floor(m, base, -2, 6.93, LV.PAINT)
    TW.floor(m, plan.intersection(box(-30, 7, 11.9, 32)), 6.93, 10.83, TW.ALUMINIUM)
    hall = plan.intersection(box(-30, 32, 60, 81))
    TW.floor(m, hall, 6.93, 22.3, STONE)
    TW.floor(m, hall, 22.3, 22.64, LEAD)
    for x in (-7, 8, 24, 37):
        tent(m, (x, 38), (x, 60), 5, 22.65, 24, LEAD)
        m.relief(FRONT, Polygon([(x - 5, 22.6), (x + 5, 22.6), (x, 24)]), -60, -38, GLASS, back=True)

    # The round bay to the east of the entrance.
    corner = plan.intersection(box(11.9, -5.3, 23, 32))
    TW.floor(m, corner, 6.93, 16.3, STONE)
    at = (15.68, -5.3, 0)
    m.lathe(at, [(3.53, -.8), (3.53, 16.2), (3.85, 16.6), (3.24, 16.9), (3.18, 18.1), (0, 18.25)], 18, LV.PAINT, True)
    for h in (3.48, 7.12, 10.83, 14.54):
        m.lathe(at, [(3.5, h), (3.7, h + .14), (3.7, h + .3), (3.49, h + .34)], 18, SCARLET, True)
    for angle in range(-60, 61, 20):
        t = math.radians(angle)
        F = Frame(at, (math.sin(t), -math.cos(t), 0))
        station_bays(m, F, -.6, .6, 1, .10, 3.06, 3.56)
        for h in (4.39, 8.10, 11.81):
            m.block(F, -.44, .44, h, h + 2.12, 3.42, 3.58, TW.SMOKE)
            m.block(F, -.44, .44, h + 1.53, h + 1.61, 3.55, 3.62, STONE)

    # Dark mirrors, brass doors and red piers below a projecting canopy.
    m.block(FRONT, -11.12, 10.39, -1.1, 6.89, 6.25, 6.91, SCARLET)
    for x in np.arange(-8.8, 9.0, 2.2):
        m.block(FRONT, x - .98, x + .98, -.28, 3.55, 6.87, 6.98, GOLD)
        for s in (-1, 1):
            u = x + s * .47
            m.block(FRONT, u - .425, u + .425, .18, 2.78, 6.94, 7.02, GLASS)
            m.block(FRONT, u - .425, u + .425, 2.90, 3.43, 6.94, 7.02, TW.SMOKE)
            if abs(x) < 6:
                m.block(FRONT, u - .4, u + .4, 1.06, 1.15, 7, 7.13, GOLD)
        if abs(x) > 6:
            # Little fans in the poster cases.
            m.block(FRONT, x - .79, x + .79, .58, 2.62, 7, 7.09, DARK)
            for i, t in enumerate(np.linspace(-1.22, 1.22, 11)):
                a = np.array([x, 1.42])
                d = np.array([np.sin(t), np.cos(t)])
                point = a + .78 * d
                side = np.array([-d[1], d[0]]) * .09
                m.relief(FRONT, Polygon([a, point + side, point + .24 * d, point - side]), 7.1, 7.14, GOLD if i % 2 else SCARLET, sides=False)
    m.block(FRONT, -10.69, 10.24, 3.55, 4.12, 6.52, 8.79, DARK)
    m.block(FRONT, -10.83, 10.38, 4.11, 4.28, 6.52, 8.93, GOLD)
    m.block(FRONT, -10.69, 10.24, 4.3, 6.49, 6.88, 7.1, DARK)
    for h, z in ((3.83, 8.81), (4.45, 7.12), (6.32, 7.12)):
        m.buds_along((-10.50, -z, h), (10.10, -z, h), .34, (.09, .09, .09), GOLD)
    lettering(m, "BAL DE NUIT", 0, 4.79, 7.12, 1.19, STONE)
    for x in (-8.38, 8.38):
        a = np.arange(16) * math.pi / 8
        star = Polygon(np.column_stack([np.sin(a), np.cos(a)]) * np.tile([.81, .29], 8)[:, None] + [x, 5.4])
        m.relief(FRONT, star, 7.1, 7.21, SCARLET)
        m.buds((x, -7.24, 5.4), (.21, .12, .21), GOLD)

    # A tapered drum, gold hoops and a conical cap above the terrace.
    m.lathe((0, 0, 0), [(3.78, 6.8), (3.78, 7.6), (3.36, 7.8), (2.60, 14.6), (2.88, 14.8), (2.88, 15.1),
                         (.44, 17.5), (.08, 17.9), (0, 18.4)], 24, SCARLET, True)
    for z, r in ((7.57, 3.79), (10.04, 3.15), (13.77, 2.73), (15.0, 2.91)):
        m.lathe((0, 0, z), [(r - .16, -.14), (r + .04, 0), (r + .04, .12), (r - .16, .15)], 24, GOLD)
    for angle in range(0, 360, 45):
        t = math.radians(angle)
        F = Frame((0, 0, 0), (math.sin(t), -math.cos(t), 0))
        m.relief(F, round_top(.93, 1.88, 0, 10.93), 2.67, 3.10, GOLD)
        m.relief(F, round_top(.68, 1.61, 0, 11.07), 3.10, 3.13, GLASS, sides=False)
        m.block(F, -.05, .05, 11.07, 12.69, 3.09, 3.16, GOLD)
    m.buds((0, 0, 18.23), (.26, .26, .37), GOLD)
    sails(m, 14.54, 4.36, 7.5, 35, SCARLET)
    return plan


def radet(m, plans):
    """The wooden post mill above the corner of Rue Lepic and Rue Girardon."""
    plan = surveyed_plan(plans)
    TW.floor(m, plan, -1.6, 4.66, STONE)
    TW.floor(m, plan.buffer(.16, join_style="mitre"), 4.66, 4.94, LEAD)
    for side in shapely.get_parts(shapely.orient_polygons(plan)):
        ring = list(side.exterior.coords)
        for a, b in zip(ring, ring[1:]):
            F, w = between(a, b)
            if w < 1.7 or F.n[1] > .1:
                continue
            station_bays(m, F, -w / 2, w / 2, max(1, round(w / 2.3)), -.28, 3.29, .04, True)
            m.strip(F, -w / 2, w / 2, [(.89, 2.81), (.89, 3.07), (.0, 3.48)], BRONZE)
    m.block(FRONT, -3.47, 3.24, 3.52, 4.55, 3.41, 3.99, WOOD)
    lettering(m, "LE RADET", -.12, 3.71, 3.99, .65, STONE)
    m.lathe((0, 0, 4.81), [(1.03, 0), (1.03, .48), (.66, .54), (.66, 3.8)], 8, WOOD, True)
    for F in ALL:
        limb(m, [F.at([0, 4.94], 2.82), F.at([0, 7.28], .42)], (.29, .25), TW.BROWN, 4)
        m.block(F, -2.61, 2.61, 7.36, 7.81, 2.04, 2.57, WOOD)
    TW.floor(m, box(-2.41, -2.45, 2.41, 2.45), 7.65, 13.35, TW.BROWN)
    for F in ALL:
        for z in np.arange(8.0, 13.3, .46):
            m.block(F, -2.42, 2.42, z - .04, z, 2.35, 2.50, WOOD)
        for x in (-2.32, 2.32):
            m.block(F, x - .12, x + .12, 7.75, 13.36, 2.26, 2.55, WOOD)
        if F is not FRONT:
            m.block(F, -.71, .71, 9.73, 11.3, 2.39, 2.55, STONE)
            m.block(F, -.56, .56, 9.86, 11.16, 2.55, 2.59, DARK)
            m.block(F, -.06, .06, 9.86, 11.16, 2.56, 2.64, STONE)
    gable = Polygon([(-2.42, 13.32), (2.42, 13.32), (0, 15.26)])
    m.relief(FRONT, gable, -2.45, 2.45, WOOD, back=True)
    tent(m, (0, -2.81), (0, 2.81), 2.78, 13.09, 15.37, LEAD)
    sails(m, 12.93, 3.61, 7.84, 55, WOOD)
    return plan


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
    "moulin_rouge": (651033.3, 6865110.4, -19.2, 62.65, ("0000002008287590", "0000002496154729")),
    "radet": (651390.6, 6865468.5, 26.5, 108.52, ("0000000245181607", "0000000245181608", "0000000245181609")),
    "gare_du_nord": (652685.0, 6864650.0, -17.90, 52.75, ("0000000253251654", "0000000245196200", "0000000253251658")),
    "gare_de_l_est": (653000.0, 6864260.0, -21.92, 45.85, ("0000000000155816", "0000000000155817", "0000000000155829", "0000000000155821",
        "0000000000155830", "0000000227879890", "0000000227879891", "0000000227879893", "0000000227879894", "0000000227879895")),
    "pantheon": (652015.5, 6860881.4, -108.72, 58.4, ("0000000241930812", "0000000253232436")),
    "republique": (653332.5, 6863240.9, -42.3, 37.2, ("0000000000159108",)),
    "gare_saint_lazare": (650514.0, 6864209.0, 10.4, 33.7, ("0000000054036020", "0000000000156615", "0000002496154714", "0000000253248719", "0000002011659724"))}


def build(name, homes, survey, part=0):
    return PA.placed(PLACES[name], globals()[name], homes, survey, part)
