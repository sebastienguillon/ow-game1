"""The fronts and bell towers of 31 parish churches that had only their sizes at first, drawn after photos; churches_parish.py asks for them by name, as it does for those in
church_fronts.py.

Here every function has a board of its own where the scan has the front, because several of them stand askew to the nave. The heights are those above the street before the door
(the `ground` in PLACES), unlike those in SIZES (see SLOPES).
"""
import math

import numpy as np
import shapely
import shapely.affinity
import shapely.prepared
from shapely.geometry import LineString, Point, Polygon, box

import churches_parish as CP
import church_fronts as Q
import churches_small as CX
import figures
import fronts as FR
from churches import SLATE, TILE, plane, round_top, tent
from churches_west import TRAVERTINE
from fire_stations import GATE_GREEN as GREEN
from monuments import station_clock, steps
from monuments_east import BRICK
from monuments_south import AZURE, CONCRETE
from notre_dame import DARK, GLASS, IRON, LEAD, STONE, UP, WOOD, Frame, disc, pointed, rose, wall
from palaces import VERDIGRIS
from towers import ALUMINIUM, BROWN, SMOKE

CLAY, BRONZE, ROCK, OCHRE, GOLD = CP.CLAY, CP.BRONZE, CP.ROCK, CP.OCHRE, 8
WHITE, BASALT = 10, 47


# --- Tools ------------------------------------------------------------------------------------------------------------------------------------------------------

def board(u, v, a=0.0, front=1):
    """The board of a front at (u, v); a: degrees by which it is turned from the axis of the nave."""
    r = math.radians(a + (0 if front > 0 else 180))
    return Frame((u, v, 0), (math.cos(r), math.sin(r), 0))


def under(F, x0, x1, z0, z1):
    """The piece of the plan below what is drawn from x0 to x1 and from z0 to z1."""
    return Polygon([F.at([x, 0], z)[:2] for x, z in ((x0, z0), (x1, z0), (x1, z1), (x0, z1))])


def sides(m, F, x0, x1, deep, y0, y1, finish=STONE, holes=None):
    """The two sides of a block, `deep` metres behind the board. holes: {0 or 1: what is open in it}, x from the middle of that side."""
    for k, (x, s) in enumerate(((x0, -1), (x1, 1))):
        G = Frame(F.at([x, 0], -deep / 2) * [1, 1, 0], F.r * s)
        wall(m, G, 0, box(-deep / 2, y0, deep / 2, y1), (holes or {}).get(k, []), .4, finish)


def row(m, F, xs, y0, foot, y1, r, z=0.0, finish=STONE, order="doric", fluted=False, base=1.75):
    """Columns, z from the board to their middle, each on a pedestal from y0 to foot."""
    for x in xs:
        if foot > y0:
            m.block(F, x - r * base, x + r * base, y0, foot, 0, z + r * base, finish)
            m.block(F, x - r * base - .08, x + r * base + .08, foot - .18, foot, 0, z + r * base + .08, finish)
        CP.pillar(m, F.at([x, foot], z), r, y1 - foot, finish, order, fluted)


def flat_row(m, F, xs, y0, foot, y1, half, out=.22, finish=STONE, order="doric", fluted=False):
    """Pilasters on pedestals."""
    for x in xs:
        if foot > y0:
            m.block(F, x - half * 1.45, x + half * 1.45, y0, foot, 0, out + .22, finish)
        Q.pilaster(m, F, x, foot, y1, half, out, finish, order, min(half * .9, .45))
        if fluted:
            for k in (-.6, -.2, .2, .6):
                m.block(F, x + k * half - half * .10, x + k * half + half * .10, foot + half * 1.6, y1 - half * 2.6, out, out + .05, finish)


def louvred(m, F, q, z=0.0, deep=.7, slats=LEAD, step=.75, trim=.25, finish=STONE):
    """An opening for the sound of the bells. Returns its hole."""
    x0, y0, x1, y1 = q.bounds
    m.relief(F, q, z - deep, z - deep + .02, DARK, sides=False)
    for y in np.arange(y0 + .25, y1 - step * .4, step):
        s = q.intersection(box(x0, y, x1, y + step * .45))
        if not s.is_empty:
            m.relief(F, s, z - deep + .1, z - .18, slats)
    if trim:
        m.relief(F, q.buffer(trim, join_style="mitre").difference(q), z, z + .12, finish)
    return q


def pane(m, F, q, z=0.0, deep=.45, trim=.25, finish=STONE, n=3, high=1.1, glass=GLASS, bar=IRON, out=.12):
    """Glass with thin bars, n lights wide. Returns its hole."""
    x0, y0, x1, y1 = q.bounds
    m.relief(F, q, z - deep, z - deep + .02, glass, sides=False)
    lines = [box(x - .03, y0, x + .03, y1) for x in np.linspace(x0, x1, n + 1)[1:-1]] + [box(x0, y - .03, x1, y + .03) for y in np.arange(y0 + high, y1 - .3, high)]
    if lines:
        m.relief(F, shapely.union_all(lines).intersection(q), z - deep + .02, z - deep + .08, bar)
    if trim:
        m.relief(F, q.buffer(trim, join_style="mitre").difference(q), z, z + out, finish)
    return q


def ring(m, F, q, wide, out=.2, z=0.0, finish=STONE, above=None):
    """A band around the upper part of an opening; above: from which height on."""
    x0, y0, x1, y1 = q.bounds
    low = above if above is not None else y1 - (x1 - x0) / 2
    m.relief(F, q.buffer(wide, quad_segs=3).difference(q).intersection(box(x0 - 9, low, x1 + 9, y1 + 9)), z, z + out, finish)


def teeth(m, F, a, b, step=.62, size=.2, out=.4, z=0.0, finish=STONE):
    """Small blocks below a slope or a cornice, from a to b."""
    a, b = np.array(a, float), np.array(b, float)
    n = max(int(np.linalg.norm(b - a) / step), 1)
    for i in range(n):
        x, y = a + (b - a) * (i + .5) / n
        m.block(F, x - size * .5, x + size * .5, y - size, y + .02, z, z + out, finish)


def dial(m, F, x, y, r, z=0.0, finish=BROWN):
    """A clock without a face: twelve marks and two hands on the wall."""
    for i in range(12):
        a = i * math.pi / 6
        d = np.array([math.sin(a), math.cos(a)])
        m.relief(F, LineString([np.array([x, y]) + d * r * k for k in (.74, 1.0)]).buffer(r * .07, cap_style="flat"), z, z + .08, finish)
    for a, l in ((5.24, .52), (1.05, .74)):
        m.relief(F, LineString([(x, y), (x + math.sin(a) * r * l, y + math.cos(a) * r * l)]).buffer(r * .05, cap_style="flat"), z + .03, z + .12, finish)


def bell(m, at, r, finish=BROWN):
    m.lathe(np.array(at, float) - [0, 0, r * 2], [(r, 0), (r * .92, r * .15), (r * .66, r * .6), (r * .56, r * 1.3), (r * .3, r * 1.7), (.05, r * 1.8), (.05, r * 2.4)], 10, finish)


def swing(a, b, n=9):
    """Points of a hollow curve from a, high beside the upper storey, down to b, far out: the sides that swing up."""
    t = np.linspace(0, math.pi / 2, n)
    return [(a[0] + (b[0] - a[0]) * (1 - math.cos(k)), a[1] + (b[1] - a[1]) * math.sin(k)) for k in t]


def ramps(m, F, x0, y0, x1, y1, foot, z=0.0, thick=.9, finish=STONE):
    """Both sides that swing up from (x1, y1) to (x0, y0), with a moulding along their edge."""
    for s in (-1, 1):
        c = swing((x0, y0), (x1, y1))
        q = Polygon([(s * x, y) for x, y in ((x0, foot), (x1, foot), *c[::-1])]).buffer(0)
        m.relief(F, q, z - thick, z, finish, back=True)
        m.relief(F, q.difference(q.buffer(-.28)).difference(box(-99, foot, 99, foot + .3)), z, z + .18, finish)


# What the fronts take of the plan --------------------------------------------------------------------------------------------------------------------------------------------

MARGUERITE = under(board(-30.7, -.9, 0, -1), -20, 20, -2.4, 9)
THOMAS = board(26.4, -1.35)
THOMAS_AQUIN = under(THOMAS, -12.3, 12.3, -.9, 3.0)
HAUT_PAS = board(-35.1, 1.95, 0, -1)
HAUT_PAS_ = under(HAUT_PAS, -4.4, 4.4, -1.1, 1.0)
BLANCS = board(25.4, -1.6)
BLANCS_ = under(BLANCS, -9.7, 9.7, -2.1, 1.6)
ELISABETH = board(-23.9, .45, 0, -1)
ELISABETH_ = under(ELISABETH, -11.9, 11.9, -1.4, 1.0)
FERDINAND = Frame((27.9, 2.7, 0), np.array([.978, -.208, 0]) / math.hypot(.978, .208))
FERDINAND_ = under(FERDINAND, -8.2, 8.2, -4.2, 0)
LEON = under(board(28.4, 0), -8.95, 8.95, -3.2, 0).union(box(19.6, -5.4, 27.4, 5.4))
TRAVAIL = board(27.4, -.6)
TRAVAIL_ = shapely.union_all([under(TRAVAIL, -11.1, 11.1, -1.6, 0), under(TRAVAIL, -5.7, 5.7, -2.8, .4), Point(23.4, -12.7).buffer(2.1), Point(23.0, 11.2).buffer(2.1)])

ROSAIRE = board(-22.4, 3.45, 0, -1)
ROSAIRE_ = under(ROSAIRE, -4.15, 4.15, -4.4, 0)
GABRIEL = board(-23.0, .35, 0, -1)
GABRIEL_ = under(GABRIEL, -11.4, 11.4, -1.4, 0).union(under(GABRIEL, -7.25, 7.25, -2.2, 0))
HIPPOLYTE = board(-31.1, .3, 0, -1)
HIPPOLYTE_ = under(HIPPOLYTE, -4.9, 4.9, -2.6, .6)
VINGTS = Frame((29.9, -.75, 0), np.array([.943, -.334, 0]) / math.hypot(.943, .334))              # the avenue runs askew to the nave
VINGTS_ = shapely.union_all([under(VINGTS, -5.4, 5.4, -3.0, .6), under(VINGTS, 5.3, 10.7, -5.4, .9), under(VINGTS, -10.9, -5.4, -1.2, 0)])
JUSTIN = board(-22.4, -.9, 0, -1)
JUSTIN_ = under(JUSTIN, -5.0, 5.0, -1.4, .4)
CLICHY = board(-29.5, -4.15, 0, -1)
CLICHY_ = under(CLICHY, -6.05, 6.05, -5.4, .5)
NEUILLY = board(-26.7, -1.0, 0, -1)
NEUILLY_ = under(NEUILLY, -5.3, 5.3, -2.2, .1)
MONTROUGE = box(-28.0, -4.3, 27.8, 10.0)

MANDE = board(32.15, -.05)
MANDE_ = shapely.union_all([box(26.5, -3.1, 32.4, 3.0), box(27.4, -9.7, 28.9, 9.7)])
CHARENTON = board(24.5, -.3)
CHARENTON_ = under(CHARENTON, -10.1, 10.1, -5.0, 0)
FAMILLE = Frame((23.05, 0, 0), np.array([.9905, .137, 0]) / math.hypot(.9905, .137))              # the street runs askew
FAMILLE_ = shapely.union_all([under(FAMILLE, -5.0, 4.9, -5.6, 0), under(FAMILLE, 4.8, 11.9, -5.6, -.05), Polygon([(16.5, -4), (22.2, -4), (22.2, -8.4), (21.7, -9.9), (20.4, -11.0), (18.8, -11.5), (16.5, -11.6)])])
PONTMAIN = board(25.7, -.95)
PONTMAIN_ = under(PONTMAIN, -4.6, 4.6, -1.6, .1).union(box(20.4, 3.4, 25.7, 8.7))
GRENELLE = board(-34.6, 0, 0, -1)
GRENELLE_ = under(GRENELLE, -10.2, 10.2, -4.9, 0)
GEORGES = board(21.3, -3.7)
GEORGES_ = under(GEORGES, -9.1, 9.7, -2.2, 0).union(box(16.6, -6.2, 21.3, -1.2))
FATIMA = board(-23.7, .1, 0, -1)
FATIMA_ = shapely.union_all([under(FATIMA, -11.1, 11.9, -3.6, 0), box(-24.9, -11.9, -20.4, -8.2), box(-24.0, 14.1, -18.6, 19.5), Point(-18.2, -16.8).buffer(2.8)])
HONORE = board(29.1, 0)
HONORE_ = under(HONORE, -13.6, 13.5, -1.4, 0)
DENYS = board(-35.3, .05, 0, -1)
DENYS_ = shapely.union_all([box(-32.9, -13.0, -31.5, -4.8), box(-32.9, 4.9, -31.5, 12.8)])
NOUVELLE = board(-19.5, .5, -1.8, -1)
NOUVELLE_ = under(NOUVELLE, -12.7, 12.8, -2.7, .2)
GRACE = Frame((36.2, 8.8, 0), np.array([22.7, -.8, 0]) / math.hypot(22.7, .8))
GRACE_TOWER = Frame((-24.8 - 1.56, 12.7 + 1.56, 0), np.array([-1, 1, 0]) / math.sqrt(2))
GRACE_ = shapely.union_all([under(GRACE, -15.2, 7.7, -3.2, 0), under(GRACE_TOWER, -4.2, 4.2, -4.4, 0)])
ASSOMPTION = board(-26.5, .8, 0, -1)
ASSOMPTION_ = under(ASSOMPTION, -5.3, 5.3, -1.2, .1)


# --- Classical ones ---------------------------------------------------------------------------------------------------------------------------------------------


def marguerite(m):
    """1669 on older walls; the plain front with its four flat pillars is from about 1750."""
    F = board(-30.7, -.9, 0, -1)
    holes = [CX.FR_door(m, F, 0, 2.6, .1, 5.7, leaf=BROWN, trim=.34, deep=.5)]
    holes += [CX.FR_door(m, F, s * 4.35, 1.05, .1, 2.8, leaf=DARK, trim=.2, deep=.5) for s in (-1, 1)]
    for s in (-1, 1):                                                                                 # the panels of the large leaves
        for y, h in ((.4, 1.5), (2.1, 1.5), (3.8, 1.7)):
            m.block(F, s * .65 - .48, s * .65 + .48, y, y + h, -.5, -.44, BROWN)
            m.block(F, s * .65 - .34, s * .65 + .34, y + .14, y + h - .14, -.44, -.40, BROWN)
        m.block(F, s * 4.35 - .75, s * 4.35 + .75, 3.15, 3.35, 0, .3)
    m.block(F, -1.85, 1.85, 6.15, 6.4, 0, .34)
    m.relief(F, box(-2.05, .1, 2.05, 7.0).difference(box(-1.85, .0, 1.85, 6.8)), 0, .08)
    wall(m, F, 0, box(-6.3, CP.FOOT, 6.3, 7.4), holes, .6)
    flat_row(m, F, (-5.85, -2.85, 2.85, 5.85), CP.FOOT, 1.15, 7.2, .42, .24)
    CP.beam_on(m, F, -6.35, 6.35, 7.2, 8.55, .30, kind="triglyphs", z_back=-.4)
    CP.hood(m, F, 0, 8.55, 6.95, 2.55, .72, crest=False, thick=1.1)
    for s in (-1, 1):
        teeth(m, F, (s * 6.2, 8.72), (s * .3, 10.86), .62, .2, 1.0)
    teeth(m, F, (-6.6, 8.5), (6.6, 8.5), .62, .2, 1.0)
    sides(m, F, -6.3, 6.3, 2.4, CP.FOOT, 8.55)
    tent(m, F.at([0, 0], -2.4)[:2], F.at([0, 0], .9)[:2], 6.95, 8.6, 11.15, LEAD)
    CP.cross_on(m, *F.at([0, 0], .3)[:2], 11.1, 1.5)
    W = F.moved(z=-.8)
    for x0, x1, x in ((-15.05, -6.3, -9.2), (6.3, 9.45, 7.9)):
        eyes = [shapely.affinity.scale(disc(x, y, .5, 6), .72, 1.0) for y in (2.9, 5.9)]
        for q in eyes:
            m.relief(W, q, -.4, -.38, DARK, sides=False)
            m.relief(W, q.buffer(.1).difference(q), 0, .06)
        wall(m, W, 0, box(x0, CP.FOOT, x1, 7.5), eyes, .5)
        m.block(W, x0, x1, CP.FOOT, 1.05, 0, .12)
        m.relief(W, box(x0 + .5, 1.6, x1 - .5, 6.85).difference(box(x0 + .62, 1.72, x1 - .62, 6.73)), 0, .06)
        m.ledge(W, x0, x1, 7.1, .4, 0, .28)
        sides(m, W, x0, x1, 1.6, CP.FOOT, 7.5)
        CP.LV.flat(m, under(W, x0, x1, -1.6, 0), 7.5)


def marguerite_ends(m, F, w, low, high, st, finish):
    """The ends of the transept, over the garden and the old cemetery: blind windows, and a relief in the gable (by the school of Girardon)."""
    south = F.n[1] < 0
    seg = lambda x, y, w_, h: Polygon([(x - w_ / 2, y), (x + w_ / 2, y), *((x + w_ / 2 * math.cos(a), y + h - .45 + .45 * math.sin(a)) for a in np.linspace(0, math.pi, 9))]).buffer(0)
    holes = [seg(0, y, 2.3, h) for y, h in ((-.1, 3.5), (4.3, 2.9))]
    for q in holes:
        m.relief(F, q, -.3, -.28, sides=False)
        ring(m, F, q, .22, .08, above=q.bounds[1])
    wall(m, F, 0, box(-w, CP.FOOT if low is None else low, w, high), holes, .35, finish)
    for s in (-1, 1):
        Q.quoins(m, F, s * w, .2, high - .6, -s, finish, .55, .95, .95, .06)
        m.block(F, s * 1.85 - .16, s * 1.85 + .16, high - 1.5, high - .55, 0, .4)
    m.ledge(F, -w, w, high - .5, .5, 0, .4, finish)
    tip = {True: 3.6, False: 4.4}[south]
    CP.hood(m, F, 0, high, w + .35, tip, .12, crest=False, thick=.5)
    if south:
        figures.put(m, F, "madonna", 0, high + .35, .22, 2.5, finish, version="light")
        m.buds(F.at([[-1.5, high + .6], [1.5, high + .6], [-.8, high + .45], [.8, high + .45]], .2), (.45, .3, .3), finish)
    else:
        m.block(F, -.9, .9, high + .35, high + 1.25, 0, .3, finish)
        for x, name, turn, tall, y in ((-1.6, "seated_robe", 60, 1.9, .3), (0, "seated_raise", 0, 2.0, 1.0), (1.6, "seated_robe", -60, 1.9, .3)):
            figures.put(m, F, name, x, high + y, .24, tall, finish, turn=turn, version="light")


def marguerite_tower(m, u, v, r):
    """Clad in slate, on a foot of stone, with a small house for a bell on its flat roof."""
    foot, top = 17.4, 29.2
    for d in ((1, 0), (0, 1), (-1, 0), (0, -1)):
        F = Frame((u + d[0] * r, v + d[1] * r, 0), (*d, 0))
        m.relief(F, box(-r, CP.FOOT, r, foot), -.4, 0)
        m.ledge(F, -r, r, foot - .3, .4, 0, .25)
        q = box(-1.0, 21.6, 1.0, 25.4)
        louvred(m, F, q, 0, .4, trim=.12, finish=LEAD)
        wall(m, F, 0, box(-r, foot, r, top), [q], .4, SLATE)
        station_clock(m, 0, 27.1, .16, .9, F)
        m.block(F, -r - .1, r + .1, top - .1, top + .4, -.4, .15)
        m.block(F, -r - .5, r + .5, top + .4, top + .7, -.4, .5)
        teeth(m, F, (-r - .3, top + .42), (r + .3, top + .42), .6, .26, .42)
        m.block(Frame((u + d[0] * .85, v + d[1] * .85, 0), (*d, 0)), -.95, -.65, top + .7, top + 2.9, -.25, .1)
        m.block(Frame((u + d[0] * .85, v + d[1] * .85, 0), (*d, 0)), .65, .95, top + .7, top + 2.9, -.25, .1)
    CP.TW.floor(m, box(u - r - .5, v - r - .5, u + r + .5, v + r + .5), top + .5, top + .72, LEAD)
    CP.TW.floor(m, box(u - 1.25, v - 1.25, u + 1.25, v + 1.25), top + 2.9, top + 3.2, LEAD)
    bell(m, (u, v, top + 2.7), .5)
    m.lathe((u, v, top + 3.2), [(.35, 0), (.05, .5), (.04, 3.6)], 6, IRON)
    Q.figures_cock(m, u, v, top + 6.8, .5)


def thomas_aquin(m):
    """Bullet's church of 1683 got this front in 1769 from Brother Claude, of the Dominicans who lived here."""
    F = THOMAS
    M, A, B = F.moved(z=1.1), F.moved(z=.2), F.moved(z=.6)                                             # the middle, the sides, the storey above
    door, side = round_top(3.3, 7.7, 0, .7, 9), 9.05
    m.relief(M, door, -.9, -.88, CLAY, sides=False)
    ring(m, M, door, .5, .2)
    m.relief(M, door.intersection(box(-9, 6.0, 9, 6.3)), -.88, -.6, CLAY)
    for s in (-1, 1):
        for y, h in ((1.0, 1.7), (2.9, 2.9)):
            m.block(M, s * .8 - .6, s * .8 + .6, y, y + h, -.88, -.80, CLAY)
            m.block(M, s * .8 - .42, s * .8 + .42, y + .18, y + h - .18, -.80, -.74, CLAY)
    figures.relief(m, M, -2.1, 2.1, 8.5, 9.7, luck=3)
    wall(m, M, 0, box(-6.9, CP.FOOT, 6.9, 10.4), [door], .9)
    sides(m, M, -6.9, 6.9, 1.2, CP.FOOT, 10.4)
    for s in (-1, 1):
        q = CX.FR_door(m, A, s * side, 2.3, .7, 4.9, leaf=CLAY, trim=.3)
        wall(m, A, 0, box(min(s * 6.9, s * 12.2), CP.FOOT, max(s * 6.9, s * 12.2), 10.4), [q], .6)
        m.block(A, s * side - 1.6, s * side + 1.6, 5.95, 6.25, 0, .28)
        m.relief(A, box(s * side - 1.35, 6.6, s * side + 1.35, 9.4).difference(box(s * side - 1.2, 6.75, s * side + 1.2, 9.25)), 0, .12)
        figures.relief(m, A, s * side - 1.15, s * side + 1.15, 6.8, 9.2, luck=11 + s)
        row(m, A, [s * 11.6], CP.FOOT, 2.3, 10.4, .48, .55)
        row(m, A, [s * 7.35], CP.FOOT, 2.3, 10.4, .48, .45)
        steps(m, A, s * side - 1.9, s * side + 1.9, 2.4, .0, 0, .7, 4)
        CP.beam_on(m, A, min(s * 6.6, s * 12.25), max(s * 6.6, s * 12.25), 10.4, 12.7, 1.0, z_back=-.6)
    row(m, M, (-5.95, -3.2, 3.2, 5.95), CP.FOOT, 2.3, 10.4, .48, .6)
    CP.beam_on(m, M, -6.9, 6.9, 10.4, 12.7, 1.1, z_back=-1.2)
    for x in np.arange(-5.8, 6.0, 1.45):                                                               # arms and shields in the frieze
        FR.trophy(m, M, x, 11.35, 1.12, .8)
    steps(m, M, -3.3, 3.3, 3.2, .1, 0, .7, 4)
    top, w = 28.0, 6.9
    q = round_top(2.8, 5.6, 0, 14.8, 8)
    pane(m, B, q, 0, .6, .3, n=6, high=.7)
    ring(m, B, q, .75, .2)
    for s in (-1, 1):
        m.block(B, s * 1.4 + (0 if s > 0 else -.75), s * 1.4 + (.75 if s > 0 else 0), 18.9, 19.25, 0, .32)
    FR.trophy(m, B, 0, 21.3, .15, 1.1)
    station_clock(m, 0, 19.0, -.5, .82, B)
    wall(m, B, 0, box(-w, 12.7, w, 22.2), [q], .7)
    sides(m, B, -w, w, 2.0, 12.7, 23.9)
    for s in (-1, 1):                                                                                 # the attic breaks forward below each pair
        m.block(B, min(s * 2.3, s * 6.2), max(s * 2.3, s * 6.2), 12.7, 14.6, 0, 1.2)
        m.block(B, min(s * 2.2, s * 6.3), max(s * 2.2, s * 6.3), 14.35, 14.6, 0, 1.3)
    m.block(B, -2.3, 2.3, 12.7, 13.3, 0, .9)
    for x in np.arange(-1.5, 1.6, .34):
        m.lathe(B.at([x, 13.3], .6), [(.10, 0), (.06, .12), (.11, .32), (.05, .62), (.09, .75)], 6)
    m.block(B, -1.75, 1.75, 14.05, 14.25, .45, .75)
    row(m, B, (-5.5, -3.0, 3.0, 5.5), 14.6, 14.6, 22.0, .42, .65, order="ionic")
    row(m, B, (-6.5, 6.5), 12.7, 14.6, 22.0, .42, .1, order="ionic", base=1.2)
    CP.beam_on(m, B, -6.95, 6.95, 22.0, 23.9, 1.05, kind="plain", z_back=-.8)
    CP.hood(m, B, 0, 23.9, 6.6, top - 23.9, 1.2, crest=False, thick=2.6)
    teeth(m, B, (-6.4, 24.35), (-.3, 27.7), .6, .2, 1.65), teeth(m, B, (6.4, 24.35), (.3, 27.7), .6, .2, 1.65)
    figures.put(m, B, "seated_gown", .1, 24.4, 1.35, 2.1, turn=20, version="light")
    m.buds(B.at([[-1.6, 24.7], [-2.6, 24.6], [1.7, 24.8], [2.7, 24.6]], 1.3), (.5, .3, .3))
    for s in (-1, 1):
        plane(m, B.at(np.array([(s * 6.7, 23.95), (s * 6.7, 23.95), (0, top + .1), (0, top + .1)]), np.array([1.8, -1.4, -1.4, 1.8])), LEAD)
        CP.urn(m, B.at([s * 6.6, 23.9], .9), 2.0)
        m.block(A, s * 11.0 - .75, s * 11.0 + .75, 12.7, 14.4, -.7, .8)
        m.block(A, s * 11.0 - .85, s * 11.0 + .85, 14.2, 14.45, -.8, .9)
        m.lathe(A.at([s * 11.0, 14.45], .05), [(.62, 0), (.62, .25), (.46, .3), (.17, 3.3), (0, 3.6)], 4, STONE, True, math.pi / 4)
    ramps(m, A, 6.7, 18.4, 10.4, 14.3, 12.7, .3)
    CX.cross_of_stone(m, B, 0, top + .5, 3.0, 1.0)
    m.block(B, -.5, .5, top - .2, top + .5, .3, 1.3)


def haut_pas(m):
    """Gittard, 1675: a wall without a gable, half of a Doric porch, and a tower of 34 m; the second one was never built."""
    F, w = HAUT_PAS, 4.4
    eye = disc(0, 13.2, 1.75, 9)
    m.relief(F, eye, -.6, -.58, GLASS, sides=False)
    web = [LineString([(0, 13.2), (1.75 * math.cos(a), 13.2 + 1.75 * math.sin(a))]).buffer(.04) for a in np.arange(12) * math.pi / 6]
    m.relief(F, shapely.union_all([*web, *[disc(0, 13.2, k, 7).difference(disc(0, 13.2, k - .08, 7)) for k in (.6, 1.2)]]), -.58, -.5, IRON)
    m.relief(F, disc(0, 13.2, 2.35, 9).difference(eye), 0, .14)
    door = CX.FR_door(m, F, 0, 1.9, .5, 5.0, leaf=CLAY, trim=.25, deep=.7)
    m.block(F, -.95, .95, 4.1, 4.35, -.7, -.5, CLAY)
    wall(m, F, 0, box(-w, CP.FOOT, w, 16.3), [eye, door], .7)
    m.ledge(F, -w, w, 16.2, .8, 0, .6)
    m.block(F, -w, w, 15.7, 16.2, 0, .1)
    row(m, F, (-3.5, -2.2, 2.2, 3.5), CP.FOOT, .55, 7.4, .44, .25)
    CP.beam_on(m, F, -4.1, 4.1, 7.4, 8.8, .85, z_back=-.1)
    CP.hood(m, F, 0, 8.8, 4.5, 2.0, 1.0, crest=False, thick=1.0)
    m.relief(F, Polygon([(-4.7, 8.8), (4.7, 8.8), (0, 10.95)]).difference(Polygon([(-4.5, 8.7), (4.5, 8.7), (0, 10.75)])), 0, 1.6, LEAD)
    steps(m, F, -3.0, 3.0, 2.0, .1, 0, .5, 3)
    for e in (-1, 1):                                                                                 # strips at the edges
        m.block(F, e * w - .35, e * w + .35, CP.FOOT, 15.7, 0, .12)


def haut_pas_tower(m, u, v, r):
    for k, d in enumerate(((1, 0), (0, 1), (-1, 0), (0, -1))):
        F = Frame((u + d[0] * r, v + d[1] * r, 0), (*d, 0))
        holes = [louvred(m, F, round_top(1.9, 5.2, 0, 18.8, 6), slats=BROWN), louvred(m, F, box(-.95, 26.8, .95, 30.6), slats=BROWN)]
        if k == 2:                                                                                    # over the street: a door, a round window, a tall one
            door = CX.FR_door(m, F, 0, 1.5, .5, 4.2, leaf=CLAY, trim=.25, deep=.6)
            eye = disc(0, 6.9, .95, 7)
            holes += [door, pane(m, F, round_top(1.7, 4.4, 0, 10.4, 6)), eye]
            m.relief(F, eye, -.5, -.48, GLASS, sides=False)
            m.relief(F, disc(0, 6.9, 1.35, 8).difference(eye), 0, .12)
            steps(m, F, -1.3, 1.3, 1.6, .1, 0, .5, 3)
            m.ledge(F, -r, r, 8.6, .5, 0, .35)
        wall(m, F, 0, box(-r, CP.FOOT, r, 33.6), holes, .6)
        for y, h, out in ((16.2, .8, .6), (25.0, .75, .55), (32.7, .7, .5)):
            m.ledge(F, -r - .1, r + .1, y, h, 0, out)
        m.block(F, -r, r, 33.4, 34.3, -.35, 0)
        for e in (-1, 1):
            m.block(F, e * (r - .5) - .5, e * (r - .5) + .5, CP.FOOT, 32.8, 0, .16)
        station_clock(m, 0, 31.3, .1, .78, F)
    CP.TW.floor(m, box(u - r, v - r, u + r, v + r), 33.4, 33.6, LEAD)
    m.lathe((u, v, 33.6), [(.06, 0), (.03, 4.4)], 5, IRON)


def blancs_manteaux(m):
    """The front that Cartaud drew in 1705 for the Barnabites of the Cité: taken down there by Haussmann and put up here by Baltard in 1863."""
    F = BLANCS
    M, A, B = F.moved(z=.5), F.moved(z=-.9), F
    door = round_top(3.0, 6.4, 0, .5, 9)
    m.relief(M, door, -.8, -.78, CLAY, sides=False)
    fan = shapely.union_all([box(-1.5, 5.35, 1.5, 5.5), *[LineString([(0, 5.4), (1.5 * math.cos(a), 5.4 + 1.5 * math.sin(a))]).buffer(.05) for a in np.linspace(0, math.pi, 5)[1:-1]]]).intersection(door)
    m.relief(M, Point(0, 5.4).buffer(1.4).intersection(box(-9, 5.45, 9, 9)), -.78, -.76, DARK, sides=False)
    m.relief(M, fan, -.76, -.66, CLAY)
    for s in (-1, 1):
        for y, h in ((.75, 1.0), (1.95, 2.2), (4.45, .75)):
            m.block(M, s * .73 - .55, s * .73 + .55, y, y + h, -.78, -.70, CLAY)
            m.block(M, s * .73 - .40, s * .73 + .40, y + .15, y + h - .15, -.70, -.65, CLAY)
    m.relief(M, CX.arch_ring(3.0, 6.4, 0, .5, .5), 0, .24)
    wall(m, M, 0, box(-5.6, CP.FOOT, 5.6, 7.6), [door], .9)
    sides(m, M, -5.6, 5.6, 1.8, CP.FOOT, 9.4)
    flat_row(m, M, (-4.65, -2.55, 2.55, 4.65), CP.FOOT, 1.4, 7.6, .44, .28)
    CP.beam_on(m, M, -5.6, 5.6, 7.6, 9.4, .34, z_back=-1.0)
    steps(m, M, -3.0, 3.0, 2.0, .1, 0, .5, 3)
    for s in (-1, 1):
        x = s * 7.4
        q = CX.FR_door(m, A, x, 1.5, .5, 3.5, leaf=CLAY, trim=.22)
        a, b = min(s * 5.6, s * 9.7), max(s * 5.6, s * 9.7)
        wall(m, A, 0, box(a, CP.FOOT, b, 7.6), [q], .6)
        CP.hood(m, A, x, 4.6, 1.35, .65, .2, crest=False, thick=.3)
        for e in (-1, 1):
            m.block(A, x + e * 1.0 - .12, x + e * 1.0 + .12, 4.0, 4.6, 0, .3)
        m.relief(A, box(x - 1.0, 5.7, x + 1.0, 7.0).difference(box(x - .8, 5.9, x + .8, 6.8)), 0, .14)
        flat_row(m, A, [s * 9.2], CP.FOOT, 1.4, 7.6, .4, .2)
        CP.beam_on(m, A, a, b, 7.6, 9.4, .3, z_back=-.6)
        m.block(A, a, b, 9.4, 13.0, -.5, -.1)                                                         # the attic
        m.ledge(A, a, b, 12.6, .5, -.1, .35)
        steps(m, A, x - 1.3, x + 1.3, 1.6, .1, 0, .5, 3)
        sides(m, A, a, b, 1.2, CP.FOOT, 13.0)
        CP.LV.flat(m, under(A, a, b, -1.2, 0), 13.0)
    w, top = 5.5, 25.6                                                                                # the Corinthian storey
    q = round_top(2.7, 6.4, 0, 11.4, 8)
    pane(m, B, q, 0, .6, .35, n=5, high=.8)
    niches = [round_top(1.1, 3.2, s * 3.3, 13.0, 5) for s in (-1, 1)]
    for s, n in zip((-1, 1), niches):
        m.relief(B, n, -.5, -.48, sides=False)
        m.relief(B, n.buffer(.15, join_style="mitre").difference(n), 0, .1)
    wall(m, B, 0, box(-w, 9.4, w, 20.4), [q, *niches], .7)
    sides(m, B, -w, w, 1.6, 9.4, 22.0)
    row(m, B, (-4.75, -2.3, 2.3, 4.75), 9.4, 10.9, 20.2, .43, .45, order="corinthian")
    CP.beam_on(m, B, -5.45, 5.45, 20.2, 22.2, .95, kind="plain", z_back=-1.0)
    CP.hood(m, B, 0, 22.2, 6.0, top - 22.2, 1.05, thick=2.2)
    for s in (-1, 1):
        plane(m, B.at(np.array([(s * 6.1, 22.25), (s * 6.1, 22.25), (0, top + .1), (0, top + .1)]), np.array([1.6, -1.4, -1.4, 1.6])), LEAD)
    m.block(B, -.6, .6, top - .4, top + 1.2, .1, 1.1)
    CX.cross_of_stone(m, B, 0, top + 1.2, 2.0, .7)


def blancs_tower(m, u, v, r):
    """The bell tower beside the apse: bare white walls, and eight posts of wood on top."""
    for d in ((1, 0), (0, 1), (-1, 0), (0, -1)):
        F = Frame((u + d[0] * r, v + d[1] * r, 0), (*d, 0))
        holes = [pane(m, F, round_top(1.1, 3.6, 0, 17.4, 6), trim=.15), louvred(m, F, box(-1.05, 23.2, -.12, 25.6), trim=0), louvred(m, F, box(.12, 23.2, 1.05, 25.6), trim=0)]
        wall(m, F, 0, box(-r, CP.FOOT, r, 27.0), holes, .45)
        for y in (21.7, 26.5):
            m.ledge(F, -r - .1, r + .1, y, .5, 0, .35)
    k = r * math.sqrt(2)
    m.lathe((u, v, 0), [(k + .3, 27.0), (k * .62, 28.6), (k * .52, 28.9)], 4, SLATE, True, math.pi / 4)
    m.lathe((u, v, 0), [(r * .72, 28.6), (r * .72, 29.0), (0, 29.0)], 8, LEAD, True, math.pi / 8)
    for a in (np.arange(8) + .5) * math.pi / 4:
        d = np.array([math.cos(a), math.sin(a), 0])
        m.block(Frame(np.array([u, v, 0]) + d * r * .6, d), -.11, .11, 29.0, 31.4, -.11, .11, LEAD)
        m.block(Frame(np.array([u, v, 0]) - d * r * .6, d), -.11, .11, 29.0, 31.4, -.11, .11, LEAD)
    m.lathe((u, v, 0), [(r * .66, 31.2), (r * .82, 31.4), (r * .82, 31.6), (r * .4, 32.6), (.1, 34.0)], 8, SLATE, True, math.pi / 8)
    CP.cross_on(m, u, v, 34.0, 2.2)


def elisabeth(m):
    """1646, for the sisters of the Third Order of Saint Francis: two storeys of flat pillars, saints in all niches, and a round pediment."""
    F = ELISABETH
    M, A, B = F.moved(z=.5), F, F.moved(z=.3)
    door = CX.FR_door(m, M, 0, 2.1, .8, 4.3, leaf=CLAY, trim=.28, deep=.9)
    m.block(M, -1.6, 1.6, 5.35, 5.7, 0, .4)
    lun = round_top(2.9, 2.6, 0, 5.7, 8)
    m.relief(M, lun, -.45, -.43, sides=False)
    ring(m, M, lun, .3, .22, above=5.7)
    figures.put(m, M, "seated_gown", 0, 5.75, -.15, 1.75, turn=10, version="light")
    figures.put(m, M, "lie_robe", .3, 6.05, .0, 1.5, turn=90, version="light")
    niches = [round_top(1.5, 4.0, s * 4.35, 3.0, 6) for s in (-1, 1)]
    for s, q in zip((-1, 1), niches):
        m.relief(M, q, -.7, -.68, sides=False)
        m.relief(M, q.buffer(.2, join_style="mitre").difference(q), 0, .14)
        m.block(M, s * 4.35 - .95, s * 4.35 + .95, 2.75, 3.0, -.1, .35)
        m.saint(M, s * 4.35, 3.05, -.28, 3.0, 5 + s)
        m.block(M, s * 4.35 - .7, s * 4.35 + .7, 1.6, 2.3, 0, .08, TRAVERTINE)
    wall(m, M, 0, box(-6.7, CP.FOOT, 6.7, 10.0), [door, lun, *niches], .9)
    sides(m, M, -6.7, 6.7, 1.6, CP.FOOT, 11.9)
    flat_row(m, M, (-6.0, -2.75, 2.75, 6.0), CP.FOOT, 1.4, 9.8, .46, .22, fluted=True)
    CP.beam_on(m, M, -6.7, 6.7, 9.8, 11.9, .3, z_back=-1.0)
    steps(m, M, -3.2, 3.2, 2.6, .1, 0, .8, 5)
    for s in (-1, 1):
        x, a, b = s * 9.15, min(s * 6.7, s * 11.9), max(s * 6.7, s * 11.9)
        low = CX.FR_door(m, A, x, 1.3, .5, 2.4, leaf=CLAY, trim=.15)
        win = box(x - 1.15, 4.2, x + 1.15, 7.6)
        m.relief(A, win, -.4, -.38, DARK, sides=False)
        for k in np.arange(x - 1.0, x + 1.1, .22):
            m.block(A, k - .025, k + .025, 4.2, 7.6, -.12, -.07, IRON)
        for y in np.arange(4.6, 7.6, .75):
            m.block(A, x - 1.15, x + 1.15, y - .03, y + .03, -.14, -.05, IRON)
        m.relief(A, win.buffer(.22, join_style="mitre").difference(win), 0, .14)
        CP.hood(m, A, x, 8.0, 1.75, .85, .2, crest=False, thick=.3)
        wall(m, A, 0, box(a, CP.FOOT, b, 10.0), [low, win], .6)
        flat_row(m, A, [s * 7.3, s * 11.3], CP.FOOT, 1.4, 9.8, .42, .18, fluted=True)
        CP.beam_on(m, A, a, b, 9.8, 11.9, .26, z_back=-.7)
        sides(m, A, a, b, 1.2, CP.FOOT, 12.5)
        m.block(A, a, b, 11.9, 12.5, -.8, .1)
        CP.LV.flat(m, under(A, a, b, -1.2, 0), 12.5)
        for x in (s * 10.2, s * 11.4):
            m.block(A, x - .5, x + .5, 12.5, 13.1, -.75, .25)
            CP.urn(m, A.at([x, 13.1], -.25), 2.1)
    w, top = 6.3, 25.6
    win = box(-1.05, 14.2, 1.05, 18.6)
    pane(m, B, win, 0, .5, .25, n=4, high=.75)
    CP.hood(m, B, 0, 19.0, 1.7, .7, .2, "round", crest=False, thick=.3)
    station_clock(m, 0, 14.95, -.3, .68, B)
    niches = [round_top(1.3, 3.6, s * 4.0, 14.6, 6) for s in (-1, 1)]
    for s, q in zip((-1, 1), niches):
        m.relief(B, q, -.6, -.58, sides=False)
        m.relief(B, q.buffer(.18, join_style="mitre").difference(q), 0, .12)
        m.block(B, s * 4.0 - .8, s * 4.0 + .8, 14.35, 14.6, -.1, .3)
        m.saint(B, s * 4.0, 14.62, -.25, 2.75, 15 + s)
    wall(m, B, 0, box(-w, 11.9, w, 20.4), [win, *niches], .8)
    sides(m, B, -w, w, 1.6, 11.9, 21.8)
    flat_row(m, B, (-5.55, -2.4, 2.4, 5.55), 11.9, 13.4, 20.1, .42, .22, order="corinthian")
    CP.beam_on(m, B, -w, w, 20.1, 21.8, .3, kind="plain", z_back=-1.0)
    m.block(B, -1.9, 1.9, 11.9, 12.4, 0, .7)
    for x in np.arange(-1.6, 1.7, .36):
        m.lathe(B.at([x, 12.4], .42), [(.11, 0), (.07, .14), (.12, .4), (.06, .74), (.10, .9)], 6)
    m.block(B, -1.9, 1.9, 13.3, 13.5, .25, .6)
    CP.hood(m, B, 0, 21.8, 6.9, top - 21.8, .5, "round", thick=1.9, crest=False)
    FR.trophy(m, B, 0, 23.3, .55, 1.9)
    for s in (-1, 1):
        CP.swag(m, B, s * 2.0, 23.9, .95, .4, .55), CP.swag(m, B, s * 3.9, 23.2, .8, .3, .55)
    CX.cross_of_stone(m, B, 0, top + .7, 1.9, .1)
    m.block(B, -.45, .45, top - .2, top + .7, -.5, .4)
    CP.urn(m, B.at([-5.3, 23.2], -.4), 2.3)
    m.block(B, -5.8, -4.8, 21.8, 23.2, -1.0, .2)
    ramps(m, A, w, 18.6, 9.7, 12.7, 11.9, .15)


def neuilly_baptiste(m):
    """Molinos, 1831: the plain front at the end of the avenue's market, up nine steps."""
    F = NEUILLY
    door = CX.FR_door(m, F, 0, 2.2, 1.6, 4.9, leaf=GREEN, trim=.3, deep=.8)
    small = [CX.FR_door(m, F, x, 1.0, 1.6, 2.4, leaf=GREEN, trim=.14, deep=.5) for x in (-3.3, 3.1)]
    m.relief(F, box(-1.9, 1.6, 1.9, 7.2).difference(box(-1.4, 1.5, 1.4, 6.8)), 0, .12)
    for s in (-1, 1):
        m.block(F, s * 1.75 - .2, s * 1.75 + .2, 6.7, 7.4, 0, .5)
    CP.hood(m, F, 0, 7.4, 2.4, .95, .5, crest=False, thick=.6)
    wall(m, F, 0, box(-5.3, CP.FOOT, 5.3, 13.0), [door, *small], .8)
    sides(m, F, -5.3, 5.3, 2.2, CP.FOOT, 13.0)
    m.block(F, -5.35, 5.35, 11.9, 12.05, -.1, .08)
    m.ledge(F, -5.4, 5.4, 12.6, .55, 0, .6)
    CP.hood(m, F, 0, 13.1, 5.95, 2.7, .3, crest=False, thick=1.4)
    tent(m, F.at([0, 0], -2.2)[:2], F.at([0, 0], .5)[:2], 5.95, 13.15, 15.9, LEAD)
    station_clock(m, 0, 14.25, .22, .52, F)
    FR.letters(m, F, "PAROISSE", 0, 11.05, .48, .02, .05, .12, BROWN)
    FR.letters(m, F, "SAINT JEAN BAPTISTE", 0, 10.15, .48, .02, .05, .12, BROWN)
    m.block(F, -.75, .75, 15.6, 16.3, -.5, .3)
    CX.cross_of_stone(m, F, 0, 16.3, 2.0, 0)
    bell(m, F.at([-.55, 16.9], -.4), .3)
    for k in range(9):                                                                                # steps on three sides, with round ends
        r = 1.0 + (8 - k) * .32
        q = shapely.union_all([box(-4.6, 0, 4.6, r), *[shapely.affinity.scale(Point(s * 4.6, 0).buffer(1, quad_segs=5), r * .8, r) for s in (-1, 1)]]).intersection(box(-9, 0, 9, 9))
        FR.slab(m, Polygon([F.at([x, 0], z)[:2] for x, z in q.exterior.coords]), 1.6 * (k + 1) / 9, STONE)
        c = np.array([k_ for k_ in q.exterior.coords if k_[1] > .01])
        for a, b in zip(c[:-1], c[1:]):
            n = np.array([b[1] - a[1], a[0] - b[0]]) * (1 if (b[0] - a[0]) < 0 else -1)
            A = [F.at([a[0], y], a[1]) for y in (1.6 * k / 9 - (.6 if k == 0 else 0), 1.6 * (k + 1) / 9)] + [F.at([b[0], y], b[1]) for y in (1.6 * (k + 1) / 9, 1.6 * k / 9 - (.6 if k == 0 else 0))]
            w = F.r * n[0] + F.n * n[1]
            w = w * np.sign(w @ (F.n * (a[1] + b[1]) / 2 + F.r * (a[0] + b[0]) / 2 * .2)) / np.linalg.norm(w)
            m.quads([A], [w], STONE)


def neuilly_tower(m, u, v, r):
    """The square bell tower behind the dome: four sides of narrow pillars, a tent of zinc."""
    for d in ((1, 0), (0, 1), (-1, 0), (0, -1)):
        F = Frame((u + d[0] * r, v + d[1] * r, 0), (*d, 0))
        slits = [box(x - .22, 15.6, x + .22, 21.4) for x in np.linspace(-r + .75, r - .75, 4)]
        for q in slits:
            m.relief(F, q, -.5, -.48, DARK, sides=False)
        wall(m, F, 0, box(-r, CP.FOOT, r, 22.2), slits, .5)
        for y in (14.6, 22.0):
            m.ledge(F, -r - .1, r + .1, y, .5, 0, .4)
    m.lathe((u, v, 0), [(r * 1.414 + .5, 22.5), (.1, 24.4)], 4, LEAD, True, math.pi / 4)
    m.lathe((u, v, 24.3), [(.08, 0), (.03, 3.4)], 5, IRON)


# --- Of our century, and of the one before ----------------------------------------------------------------------------------------------------------------------------------


def ferdinand(m):
    """Bardon, Théodon and Durand, 1937 to 1957: a wall 25 m high with its bells in rows of small arches, through which one sees the sky."""
    F, T, deep = FERDINAND, TRAVERTINE, 4.2
    fields = [round_top(3.2, y + 3, x, -3, 9) for x, y in ((-3.8, 23.8), (0, 24.4), (3.8, 23.8))]
    three = [(x, e) for x in (-3.8, 0, 3.8) for e in (-.98, 0, .98)]
    lower = [round_top(.76, 2.1, x + e, 16.6, 4) for x, e in three]
    upper = [round_top(.76, 2.1 + (.5 if x == 0 else 0), x + e, 20.3, 4) for x, e in three]
    ends = [round_top(.9, 2.3, s * 7.1, 16.6, 5) for s in (-1, 1)]
    block = Polygon([(-6.0, CP.FOOT), (6.0, CP.FOOT), (6.0, 24.9), (0, 26.2), (-6.0, 24.9)])
    wings = box(-8.2, CP.FOOT, 8.2, 19.4).difference(box(-6.0, -9, 6.0, 30))
    door = round_top(3.2, 4.6, 0, .4, 9)
    panels = [box(x - 1.35, .7, x + 1.35, 2.6) for x in (-3.8, 3.8)]
    wall(m, F, 0, block, fields, .55, T)
    wall(m, F, -.55, shapely.union_all(fields).intersection(box(-9, CP.FOOT, 9, 30)), [*lower, *upper, door, *panels], .75, T)
    wall(m, F, -.2, wings, ends, .8, T)
    G = Frame(F.at([0, 0], -deep), -F.n)                                                                # the same openings in the wall behind
    wall(m, G, 0, block.union(wings).intersection(box(-9, 9.0, 9, 30)), [*lower, *upper, *ends], .6, T)
    for x, y in ((-3.8, 0), (0, 0), (3.8, 0)):
        m.block(F, x - 1.6, x + 1.6, 19.1, 19.75, -.6, -.25, T)                                        # the floor between the two rows
        m.block(F, x - 1.6, x + 1.6, 16.1, 16.5, -.6, -.4, T)
        m.block(F, x - .28, x + .28, 14.9, 15.7, -.6, .1, T)
        bell(m, F.at([x, 18.6], -1.6), .42)
    bell(m, F.at([0, 22.9], -1.6), .55)
    m.block(F, -8.0, 8.0, 16.3, 16.55, -deep, -1.2, T)
    m.block(F, -5.9, 5.9, 19.9, 20.2, -deep, -1.2, T)
    for s in (-1, 1):
        S = Frame(F.at([s * 6.0, 0], -deep / 2) * [1, 1, 0], F.r * s)
        m.relief(S, box(-deep / 2, 19.4, deep / 2, 24.95), -.4, 0, T)
        S = Frame(F.at([s * 8.2, 0], -deep / 2) * [1, 1, 0], F.r * s)
        m.relief(S, box(-deep / 2 + .2, CP.FOOT, deep / 2 - .2, 19.4), -.4, 0, T)
        a, b = sorted((s * 6.0, s * 8.55))
        m.block(F, a, b, 19.4, 19.8, -deep - .3, .15, T)
    m.relief(F, Polygon([(-6.4, 24.85), (0, 26.2), (6.4, 24.85), (6.4, 25.25), (0, 26.6), (-6.4, 25.25)]), -deep - .3, .35, T, back=True)
    CP.cross_on(m, *F.at([0, 0], -.6)[:2], 26.6, 2.6)
    W = F.moved(z=-.55)
    m.block(W, -1.45, 1.45, 5.7, 10.4, 0, .22, T)                                                      # the reliefs
    m.block(W, -.22, .22, 6.6, 10.4, .22, .4, T), m.block(W, -1.35, 1.35, 9.3, 9.65, .22, .4, T)
    figures.put(m, W, "youth", 0, 6.3, .55, 3.3, T, version="light")
    for s in (-1, 1):
        figures.put(m, W, "mourn_stand", s * .95, 5.8, .4, 2.0, T, turn=-s * 40, version="light")
        m.block(W, s * 3.8 - 1.05, s * 3.8 + 1.05, 5.7, 9.9, 0, .22, T)
        figures.put(m, W, "saint_woman" if s > 0 else "king", s * 3.8, 6.4, .42, 3.2, T, version="light")
        for e in (-1, 1):
            figures.put(m, W, "putto", s * 3.8 + e * .7, 5.9, .38, 1.1, T, turn=-e * 30, version="light")
    m.relief(W, door, -2.2, -2.18, BROWN, sides=False)
    m.relief(W, door, -2.2, -.7, T, front=False)
    for x in (-3.8, 3.8):
        m.block(W, x - 1.35, x + 1.35, .7, 2.6, -.5, -.48, DARK)
        for k in np.arange(x - 1.2, x + 1.3, .3):
            m.block(W, k - .03, k + .03, .7, 2.6, -.3, -.24, IRON)
        m.block(W, x - 1.35, x + 1.35, 1.6, 1.68, -.3, -.22, IRON)
    dial(m, F, -7.1, 7.2, .75, -.2)
    steps(m, F, -5.6, 5.6, 1.6, -.1, 0, .4, 3)


def leon(m):
    """Brunet, 1933: pale brick over concrete, with ceramics by Sarrabezolles' friends around the door, and a spire of 49 m that swells in the middle."""
    B, W = OCHRE, TRAVERTINE
    F = board(28.4, 0)
    door = round_top(4.0, 7.0, 0, .7, 10)
    slits = [box(s * x - .13, 3.2, s * x + .13, 4.4) for s in (-1, 1) for x in (4.6,)]
    fields = [box(s * x - .36, 5.0, s * x + .36, 6.9) for s in (-1, 1) for x in (4.1, 5.35, 6.6)]
    gate = [Polygon([(s * 7.0, -9), (s * 8.3, -9), (s * 8.3, 3.4), (s * 8.0, 4.2), (s * 7.3, 4.2), (s * 7.0, 3.4)]).buffer(0) for s in (-1, 1)]
    shape = Polygon([(-8.95, CP.FOOT), (8.95, CP.FOOT), (8.95, 7.3), (3.6, 7.3), (0, 10.4), (-3.6, 7.3), (-8.95, 7.3)])
    wall(m, F, 0, shape, [door, *slits, *fields, *gate], .9, B)
    m.relief(F.moved(z=-.9), shape, 0, 0, B, front=False, sides=False)
    for q in slits:
        m.relief(F, q, -.4, -.38, DARK, sides=False)
    for k, q in enumerate(fields):
        x, y, *_ = q.bounds
        m.relief(F, q, -.2, -.1, CLAY if k % 3 == 1 else B, sides=False)
        for h in np.arange(.15, 1.8, .3):
            m.block(F, x + .1, x + .62, y + h, y + h + .16, -.1, -.02, GOLD if k % 3 != 1 else W)
    m.relief(F, door.buffer(.42, quad_segs=3).difference(door).intersection(box(-9, 5.0, 9, 20)), 0, .16, W)
    for k in range(7):                                                                                # seven saints in red and white around the arch
        x = (k - 3) * .92
        y = 5.0 + math.sqrt(max(3.15 ** 2 - x * x, .1))
        q = round_top(.62, 1.5 - abs(k - 3) * .06, x, y - .55 + abs(k - 3) * .02, 4)
        m.relief(F, q, .0, .05, CLAY)
        figures.put(m, F, figures.one("church", k + 3), x, y - .5, .12, 1.2, W, version="light")
    Q.coping(m, F, (-3.9, 7.1), (0, 10.4), 0, .9, .3, W), Q.coping(m, F, (3.9, 7.1), (0, 10.4), 0, .9, .3, W)
    for s in (-1, 1):
        a, b = sorted((s * 3.6, s * 9.2))
        m.block(F, a, b, 7.15, 7.5, -3.2, .3, W)
        m.block(F, s * 6.85 - .22, s * 6.85 + .22, 3.4, 4.2, -.5, .25, W)
        m.block(F, s * 8.45 - .22, s * 8.45 + .22, 3.4, 4.2, -.5, .25, W)
        S = Frame((26.8, s * 8.95, 0), (0, s, 0))
        side = Polygon([(-1.0, -9), (.9, -9), (.9, 3.4), (.6, 4.2), (-.7, 4.2), (-1.0, 3.4)])
        wall(m, S, 0, box(-1.6, CP.FOOT, 1.6, 7.3), [side], .7, B)
        m.block(Frame((25.3, s * 6.9, 0), (1, 0, 0)), -2.1, 2.1, CP.FOOT, 7.3, -.3, 0, B)
        plane(m, [(25.2, s * 9.2, 7.55), (28.7, s * 9.2, 7.55), (28.7, s * 3.4, 7.55), (25.2, s * 3.4, 7.55)], TILE)
        plane(m, [(25.2, s * 3.9, 7.4), (28.6, s * 3.9, 7.4), (28.6, 0, 10.75), (25.2, 0, 10.75)], TILE)
    CX.cross_of_stone(m, F, 0, 10.7, 1.5, -.2, W)
    m.relief(board(27.45, 0), door, 0, .04, BROWN, sides=False)
    steps(m, F, -8.0, 8.0, 1.8, -.1, 0, .7, 4)
    CP.TW.floor(m, box(25.3, -8.9, 28.3, 8.9), .5, .7, W)
    for k, d in enumerate(((1, 0), (0, 1), (-1, 0), (0, -1))):                                          # the tower
        r = 3.9 if k % 2 == 0 else 5.4
        half = 5.4 if k % 2 == 0 else 3.9
        T = Frame((23.5 + d[0] * r, d[1] * r, 0), (*d, 0))
        holes = []
        if k == 0:
            holes = [pane(m, T, round_top(1.05, 9.6, s * 1.05, 11.6, 5), 0, .5, 0, n=3, high=.7) for s in (-1, 1)]
            m.block(T, -2.0, 2.0, 11.2, 11.5, 0, .3, W)
            for q in holes:
                ring(m, T, q, .22, .1, finish=W)
        slit = [box(x - .1, y, x + .1, y + .9) for y in np.arange(9.5, 21, 3.4) for x in ((-3.7, 3.7) if k % 2 == 0 else (-1.6, 1.6)) if k != 2 or y > 17]
        for q in slit:
            m.relief(T, q, -.35, -.33, DARK, sides=False)
        top = Polygon([(-half, CP.FOOT if k == 0 else 6.0), (half, CP.FOOT if k == 0 else 6.0), (half, 21.6), (half - 1.6, 24.0), (-half + 1.6, 24.0), (-half, 21.6)])
        wall(m, T, 0, top, [*holes, *slit], .5, B)
    m.lathe((23.5, 0, 0), [(5.6, 21.5), (4.1, 24.6)], 8, B, True, math.pi / 8, wide=(.92, 1.12))
    m.lathe((23.5, 0, 0), [(4.15, 24.4), (4.15, 25.0), (3.95, 25.2), (3.95, 30.6), (4.3, 31.0), (4.3, 31.4), (3.8, 31.7), (3.62, 35.0), (3.0, 39.5), (1.9, 44.2), (.7, 48.2), (.2, 49.4), (0, 49.5)], 8, B, True, math.pi / 8)
    for k in range(8):
        a = k * math.pi / 4
        d = np.array([math.cos(a), math.sin(a), 0])
        T = Frame(np.array([23.5, 0, 0]) + d * 3.95 * math.cos(math.pi / 8), d)
        q = round_top(1.5, 3.9, 0, 26.0, 5)
        m.relief(T, q, .0, .02, DARK, sides=False)
        for y in np.arange(26.2, 29.4, .62):
            m.relief(T, q.intersection(box(-2, y, 2, y + .3)), .02, .2, SLATE)
        m.relief(T, q.buffer(.2).difference(q), 0, .16, W)
        for y, r in ((34.0, 3.68), (38.0, 3.22), (41.8, 2.5)):
            S = Frame(np.array([23.5, 0, 0]) + d * r * math.cos(math.pi / 8), d)
            m.block(S, -.08, .08, y, y + .9, -.1, .05, DARK)
        e = np.array([math.cos(a + math.pi / 8), math.sin(a + math.pi / 8), 0])
        m.lathe(np.array([23.5, 0, 0]) + e * 4.05, [(.24, 24.8), (.24, 31.2), (.34, 31.5), (.0, 32.6)], 6, W)
    for s in (-1, 1):                                                                                 # small turrets on the shoulders
        m.lathe((26.4, s * 4.6, 0), [(.85, 20.8), (.85, 23.4), (1.0, 23.6), (0, 25.0)], 6, W, True)
    m.lathe((23.5, 0, 49.4), [(.2, 0), (.06, .4), (.05, 2.6)], 6, IRON)
    Q.figures_cock(m, 23.5, 0, 51.8, .5)


def travail(m):
    """Astruc, 1902, for the workers who built the World's Fair: a frame of iron inside, and this Romanesque front outside."""
    F, T, w = TRAVAIL, TRAVERTINE, 5.0
    P = F.moved(z=.35)                                                                                 # the middle stands ahead
    big = round_top(5.6, 6.1, 0, 0, 12)
    win = round_top(3.0, 4.0, 0, 13.4, 8)
    m.relief(P, win, -.35, -.33, T, sides=False)
    wall(m, P, 0, Polygon([(-w - .7, CP.FOOT), (w + .7, CP.FOOT), (w + .7, 18.9), (0, 21.8), (-w - .7, 18.9)]), [big, win], .8, T)
    sides(m, P, -w - .7, w + .7, 2.0, CP.FOOT, 18.9, T)
    for k, out in ((1.55, .18), (.9, .34)):                                                            # three rings around the porch
        m.relief(P, CX.arch_ring(5.6, 6.1, 0, 0, k, k - .65), 0, out, T)
    m.block(P, -4.6, -2.8, 3.1, 3.45, 0, .3, T), m.block(P, 2.8, 4.6, 3.1, 3.45, 0, .3, T)
    m.relief(P, big, -2.6, -.8, T, front=False)
    B = P.moved(z=-2.6)
    door = Q.lunette(m, B, 0, 2.9, .3, 2.7, 0, T, .3, WOOD, 5, .3)
    wall(m, B, 0, big, [door], .3, T)
    for s in (-1, 1):
        for x in (3.05, 3.7, 4.35):
            Q.column(m, P.at([s * x, .5], .2), .16, 2.6, T)
        Q.column(m, P.at([s * 1.85, 13.7], .18), .15, 2.3, T)
        m.block(P, *sorted((s * 2.8, s * 5.6)), CP.FOOT, .5, 0, .35, T)
    m.relief(P, CX.arch_ring(3.0, 4.0, 0, 13.4, .9, .35), 0, .2, T)
    m.block(P, -2.3, 2.3, 12.9, 13.25, 0, .4, T)
    teeth(m, P, (-2.2, 12.9), (2.2, 12.9), .55, .24, .3, finish=T)
    m.ledge(P, -4.2, 4.2, 10.3, .45, 0, .4, T)
    teeth(m, P, (-4.2, 10.3), (4.2, 10.3), .5, .24, .28, finish=T)
    m.ledge(P, -4.2, 4.2, 8.2, .35, 0, .25, T)
    for s in (-1, 1):
        Q.bumps(m, P, (s * 4.2, 19.0), (s * .4, 21.0), .62, .24, T, .5)
        Q.coping(m, P, (s * 5.0, 18.9), (0, 21.6), 0, .8, .4, T)
        x = s * (w + .05)                                                                             # the piers with their small niches
        m.block(P, x - .65, x + .65, CP.FOOT, 19.0, -.2, .5, T)
        m.block(P, x - .8, x + .8, 18.6, 19.1, -.4, .65, T)
        m.lathe(P.at([x, 19.1], .1), [(.95, 0), (.72, .4), (.2, 2.0), (.0, 2.4)], 4, T, True, math.pi / 4)
        for e in (-1, 1):
            Q.column(m, P.at([x + e * .42, 8.7], .75), .1, 1.6, T)
        m.block(P, x - .62, x + .62, 8.35, 8.7, .3, 1.0, T)
        m.relief(P, Polygon([(x - .75, 10.3), (x + .75, 10.3), (x, 11.3)]), .3, 1.0, T)
        x0, x1 = s * 5.7, s * 11.1                                                                    # the sides
        top = Polygon([(x0, CP.FOOT), (x1, CP.FOOT), (x1, 11.2), (x0, 13.6)])
        arch = round_top(3.6, 4.7, s * 8.3, .4, 8)
        holes = [pane(m, F, round_top(.7, 1.75, s * 7.9 + e * .5, 6.8, 4), 0, .35, .0, n=1) for e in (-1, 1)]
        wall(m, F, 0, top, [arch, *holes], .5, T)
        slit = pane(m, F, round_top(.85, 2.7, s * 8.3, .9, 5), -.5, .3, .18, T, n=1)
        wall(m, F, -.5, arch, [slit], .3, T)
        m.relief(F, CX.arch_ring(3.6, 4.7, s * 8.3, .4, .55), 0, .25, T)
        for e in (-1, 1):
            m.relief(F, CX.arch_ring(.7, 1.75, s * 7.9 + e * .5, 6.8, .22), 0, .14, T)
        m.block(F, min(s * 6.9, s * 9.0), max(s * 6.9, s * 9.0), 6.5, 6.75, 0, .2, T)
        Q.bumps(m, F, (x1, 11.3), (x0, 13.7), .62, .24, T, .5)
        Q.coping(m, F, (x1 + s * .25, 11.1), (x0, 13.6), 0, .8, .4, T)
        m.block(F, *sorted((x1 - s * .65, x1)), CP.FOOT, 11.2, -.2, .35, T)
        m.block(F, min(x1 - s * .75, x1 + s * .1), max(x1 - s * .75, x1 + s * .1), CP.FOOT, 5.0, 0, .75, T)
        m.relief(F, Polygon([(x1 - s * .95, 5.0), (x1 + s * .25, 5.0), (x1 - s * .35, 5.8)]).buffer(0), 0, .9, T)
        sides(m, F, min(x0, x1), max(x0, x1), 1.6, CP.FOOT, 11.2, T)
        u, v = (23.4, -12.7) if s < 0 else (23.0, 11.2)                                                 # the stairs of the galleries
        m.lathe((u, v, 0), [(2.15, CP.FOOT), (2.15, 1.7), (2.0, 1.9), (2.0, 10.9), (2.25, 11.2), (2.25, 11.7), (0, 12.3)], 8, T, True, math.pi / 8)
        for a, y in ((0, 3.0), (0, 7.4), (s * math.pi / 4, 5.2), (s * math.pi / 2, 3.4), (s * math.pi / 2, 8.2)):
            d = np.array([math.cos(a), math.sin(a), 0])
            m.block(Frame(np.array([u, v, 0]) + d * 2.0 * math.cos(math.pi / 8), d), -.14, .14, y, y + 1.2, -.1, .03, DARK)
    CX.cross_of_stone(m, P, 0, 21.9, 1.5, .1, T)
    A = Frame((23.0, 11.2, 0), (1, 0, 0))                                                              # the bell from Sebastopol, in an arch of concrete
    q = round_top(1.7, 2.7, 0, 12.0, 8)
    m.relief(A, q.buffer(.28, quad_segs=3).intersection(box(-9, 12.0, 9, 20)).difference(q), -.4, .4, CONCRETE, back=True)
    bell(m, (23.0, 11.2, 14.4), .62)


def lozenges(m, F, shape, step=.8, size=.24, finish=CLAY, z=.02, odd=True):
    """Bricks of another colour in a pattern of small squares that stand on their corners."""
    x0, y0, x1, y1 = shape.bounds
    room = shapely.prepared.prep(shape.buffer(-size))
    for k, y in enumerate(np.arange(y0 + step / 2, y1, step / 2)):
        for x in np.arange(x0 + step * (.5 if k % 2 and odd else 0), x1, step):
            if room.contains(Point(x, y)):
                m.relief(F, Polygon([(x - size, y), (x, y - size), (x + size, y), (x, y + size)]), 0, z, finish, sides=False)


def rosaire(m):
    """Bardon, about 1911 and 1932: pale brick with patterns in red, roofs with wide eaves of wood, and a tower with a deep arch in it."""
    F, B, W = ROSAIRE, OCHRE, WOOD
    I = F.moved(z=-2.75)
    arch = Polygon([(-2.05, CP.FOOT), (2.05, CP.FOOT), *((2.05 * math.cos(a), 22.4 + 2.05 * math.sin(a)) for a in np.linspace(0, math.pi, 17))])
    wall(m, F, 0, box(-4.15, CP.FOOT, 4.15, 24.2).union(box(-2.8, 24, 2.8, 28.6)), [arch, *(tops := [round_top(.95, 2.7, s * .85, 25.3, 5) for s in (-1, 1)])], 2.75, B)
    for q in tops:
        m.relief(F, q, -.6, -.58, DARK, sides=False)
    eye = disc(0, 16.6, 1.5, 8)
    m.relief(I, eye, -.4, -.38, GLASS, sides=False)
    m.relief(I, disc(0, 16.6, 1.85, 8).difference(eye), 0, .14, B)
    m.relief(I, disc(0, 16.6, 2.0, 8).difference(disc(0, 16.6, 1.85, 8)), 0, .03, CLAY)
    door = CX.FR_door(m, I, 0, 2.6, .2, 3.4, B, WOOD, trim=.1, deep=.4)
    dark = Polygon([(-2.05, 20.6), (2.05, 20.6), (2.05, 22.4), *((2.05 * math.cos(a), 22.4 + 2.05 * math.sin(a)) for a in np.linspace(0, math.pi, 17)[1:-1]), (-2.05, 22.4)])
    wall(m, I, 0, arch, [eye, door, dark], .4, B)
    m.relief(I, dark, -.4, -.38, DARK, sides=False)
    lozenges(m, I, box(-2.05, 13.4, 2.05, 20.2).difference(disc(0, 16.6, 2.2)), .7, .16)
    m.block(F, -2.05, 2.05, 20.2, 20.6, -2.8, -.5, W)                                                  # the balcony of wood below the bells
    for x in np.arange(-1.9, 2.0, .3):
        m.block(F, x - .07, x + .07, 20.6, 21.5, -.7, -.58, W)
    m.block(F, -2.05, 2.05, 21.5, 21.65, -.78, -.5, W)
    for x in np.arange(-1.4, 1.5, .7):
        m.block(F, x - .05, x + .05, 21.6, 22.4 + math.sqrt(4.2 - x * x), -1.6, -1.5, W)
    for x0, x1 in ((-1.7, -1.15), (-.75, .75), (1.15, 1.7)):
        m.relief(I, round_top(x1 - x0, 7.0 if x0 == -.75 else 6.0, (x0 + x1) / 2, 6.4, 5), 0, .02, B)
        m.relief(I, round_top(x1 - x0, 7.0 if x0 == -.75 else 6.0, (x0 + x1) / 2, 6.4, 5).buffer(.12).difference(round_top(x1 - x0, 7.0 if x0 == -.75 else 6.0, (x0 + x1) / 2, 6.4, 5)), 0, .1, B)
    m.lathe(I.at([0, 6.9], .55), [(.25, 0), (.6, .7), (.7, .75), (.7, 1.0), (0, 1.0)], 8, TRAVERTINE, True)
    figures.put(m, I, "madonna", 0, 7.9, .55, 2.9, TRAVERTINE, version="light")
    plane(m, [F.at([x, y], z) for x, y, z in ((-2.05, 4.3, -2.75), (0, 5.3, -2.75), (0, 5.3, .4), (-2.05, 4.3, .4))], W)   # the roof over the door
    plane(m, [F.at([x, y], z) for x, y, z in ((2.05, 4.3, -2.75), (0, 5.3, -2.75), (0, 5.3, .4), (2.05, 4.3, .4))], W)
    m.relief(F, Polygon([(-2.05, 3.9), (2.05, 3.9), (2.05, 4.3), (0, 5.3), (-2.05, 4.3)]), .1, .3, W, back=True)
    FR.letters(m, F, "NOTRE DAME DU ROSAIRE", 0, 4.0, .2, .3, .03, .14, GOLD)
    for s in (-1, 1):
        S = Frame(F.at([s * 4.15, 0], -2.2) * [1, 1, 0], F.r * s)
        m.relief(S, box(-2.2, CP.FOOT, 2.2, 24.2), -.4, 0, B)
        S = Frame(F.at([s * 2.8, 0], -2.2) * [1, 1, 0], F.r * s)
        m.relief(S, box(-2.2, 24, 2.2, 28.6), -.4, 0, B)
        m.block(S, -.09, .09, 25.9, 27.9, 0, .05, CLAY), m.block(S, -.6, .6, 27.1, 27.28, 0, .05, CLAY)     # the cross with a crescent, in red bricks
        m.relief(S, disc(0, 26.7, .95, 7).difference(disc(0, 26.9, .85, 7)).intersection(box(-2, 25, 2, 26.7)), 0, .05, CLAY)
        lozenges(m, S, box(-2.1, 27.9, 2.1, 28.7), .5, .13)
        for z0, z1 in ((.5, -4.9),):                                                                   # small roofs on the shoulders
            a = [F.at([s * x, y], z) for x, y, z in ((2.7, 25.0, z0), (4.95, 23.6, z0), (4.95, 23.6, z1), (2.7, 25.0, z1))]
            plane(m, a, TILE), plane(m, [p - UP * .22 for p in a], W)
            m.relief(F, Polygon([(s * 2.7, 24.7), (s * 4.95, 23.35), (s * 4.95, 23.6), (s * 2.7, 25.0)]).buffer(0), .4, .52, W, back=True)
    R = Frame(F.at([0, 0], -4.4), -F.n)
    m.relief(R, box(-4.15, 9, 4.15, 24.2).union(box(-2.8, 24, 2.8, 28.6)), -.4, 0, B)
    c = F.at([0, 0], -2.2)
    m.lathe(c, [(3.9 * 1.414, 28.45), (3.9 * 1.414, 28.65)], 4, W, True, math.pi / 4, wide=(.86, 1.0))
    CP.TW.floor(m, under(F, -3.9, 3.9, -5.55, 1.15), 28.4, 28.46, W)
    m.lathe(c, [(3.95 * 1.414, 28.65), (.1, 31.0)], 4, TILE, True, math.pi / 4, wide=(.86, 1.0))
    m.lathe(c + UP * 31, [(.06, 0), (.04, 2.6)], 5, IRON)
    m.block(Frame(c, F.n), -.45, .45, 32.6, 32.68, -.03, .03, IRON)


def rosaire_ends(m, F, w, low, high, st, finish):
    lozenges(m, F, box(-w, high - 4.2, w, high), .8, .2)
    m.relief(F, box(-w, CP.FOOT if low is None else low, w, high), -.4, 0, finish)


def gabriel(m):
    """Murcier, 1935: concrete with a coat of plaster; a net of white bars before its window."""
    F, T = GABRIEL, TRAVERTINE
    win, slit = round_top(4.0, 7.0, 0, 7.9, 10), round_top(.9, 1.7, 0, 18.0, 6)
    louvred(m, F, slit, 0, .4, trim=0, step=.35)
    m.relief(F, win, -.6, -.58, DARK, sides=False)
    r = np.random.default_rng(5)
    net = [LineString([(-2.2, y + r.uniform(-.3, .3)), (0, y + r.uniform(-.25, .25)), (2.2, y + r.uniform(-.3, .3))]) for y in np.arange(8.1, 14.9, .27)]
    net += [LineString([(x + r.uniform(-.35, .35), 7.8), (x + r.uniform(-.3, .3), 11.5), (x + r.uniform(-.3, .3), 15.0)]) for x in np.arange(-1.9, 2.0, .3)]
    m.relief(F, shapely.union_all([l.buffer(.045, cap_style="flat") for l in net]).intersection(win), -.5, -.35, T)
    m.block(F, -2.0, 2.0, 9.7, 10.0, -.5, -.05, T)
    door = box(-2.2, .7, 2.2, 5.3)
    m.relief(F, door, -1.6, -1.58, DARK, sides=False)
    for x in (-1.65, -.55, .55, 1.65):
        m.block(F, x - .5, x + .5, .75, 4.0, -1.58, -1.5, BROWN), m.block(F, x - .34, x + .34, 1.6, 3.7, -1.5, -1.48, GLASS)
    shape = Polygon([(-7.25, CP.FOOT), (7.25, CP.FOOT), (7.25, 15.3), (0, 20.9), (-7.25, 15.3)])
    grooves = shapely.union_all([box(s * 3.45 - .07, 0, s * 3.45 + .07, 21) for s in (-1, 1)])
    wall(m, F, 0, shape.difference(grooves), [win, slit, door], .5, T)
    m.relief(F, shape.intersection(grooves), -.25, -.24, CONCRETE, sides=False)
    sides(m, F, -7.25, 7.25, 1.4, CP.FOOT, 15.3, T)
    for s in (-1, 1):
        m.relief(F, Polygon([(s * 7.6, 14.95), (0, 20.85), (0, 21.1), (s * 7.6, 15.2)]).buffer(0), -1.4, .1, LEAD, back=True)
        W = F.moved(z=-.6)
        x = s * 9.35
        q = CX.FR_door(m, W, x, 1.7, .5, 3.1, T, BROWN, trim=.22)
        wall(m, W, 0, box(min(s * 7.25, s * 11.4), CP.FOOT, max(s * 7.25, s * 11.4), 9.0), [q], .5, T)
        m.block(W, x - 1.35, x + 1.35, 4.2, 5.3, 0, .15, T), m.block(W, x - 1.45, x + 1.45, 5.3, 5.5, 0, .3, T)
        a, b = min(s * 7.25, s * 11.4), max(s * 7.25, s * 11.4)
        m.ledge(W, a, b, 8.4, .5, 0, .35, T)
        sides(m, W, a, b, .8, CP.FOOT, 9.0, T)
        CP.LV.flat(m, under(W, a, b, -.8, 0), 9.0)
    bow = Polygon([(-3.7, 0), (3.7, 0), *((3.7 * math.cos(a), 1.7 * math.sin(a) ** .8) for a in np.linspace(0, math.pi, 17)[1:-1])])   # the canopy
    c = np.array([F.at([x, 0], z)[:2] for x, z in bow.exterior.coords])
    CP.TW.floor(m, Polygon(c), 5.4, 6.0, T)
    steps(m, F, -3.2, 3.2, 1.6, .0, 0, .7, 4)
    CP.TW.floor(m, under(F, -2.2, 2.2, -1.6, .05), .5, .7, T)


def hippolyte(m):
    """Astruc, 1909 to 1924, given by the family of the Panhard works across the street: rubble and white stone."""
    F, R = HIPPOLYTE, ROCK
    eye, door = disc(0, 13.4, 2.15, 10), pointed(3.4, 3.6, 5.9, 0, 1.4, 8)
    m.relief(F, eye, -.5, -.48, GLASS, sides=False)
    m.relief(F, eye.difference(rose(0, 13.4, 2.1, 12)), -.48, -.25)
    m.relief(F, disc(0, 13.4, 2.65, 10).difference(eye), 0, .16)
    gaps = [box(s * 3.35 - .85, 1.2, s * 3.35 + .85, 5.0) for s in (-1, 1)]
    shape = Polygon([(-4.9, CP.FOOT), (4.9, CP.FOOT), (4.9, 17.4), (0, 22.4), (-4.9, 17.4)])
    wall(m, F, 0, shape, [eye, door, *gaps], .7, R)
    for k in (.55, 1.1):                                                                               # two rings around the porch
        m.relief(F, pointed(3.4 + k * 2, 3.6, 5.9 + k * 1.15, 0, 1.4, 8).difference(pointed(3.4 + k * 2 - 1.1, 3.6, 5.9 + k * 1.15 - .63, 0, 1.4, 8)), 0, .32 - k * .18)
    B = F.moved(z=-2.3)
    m.relief(B, box(-4.3, 0, 4.3, 8), 0, .02, R, sides=False)
    m.relief(B, box(-1.3, 1.4, 1.3, 4.6), .02, .08, WOOD), m.block(B, -1.5, 1.5, 4.6, 4.9, .02, .25)
    m.block(B, -.05, .05, 1.4, 4.6, .08, .12, DARK)
    for s in (-1, 1):
        m.block(B, s * 3.3 - .7, s * 3.3 + .7, 1.4, 3.9, .02, .1, WOOD)
        m.block(F, s * 3.35 - 1.2, s * 3.35 + 1.2, 5.0, 5.5, -.1, .2)
        m.block(F, s * 2.25 - .28, s * 2.25 + .28, CP.FOOT, 5.0, -.7, .25)
        m.block(F, s * 4.55 - .38, s * 4.55 + .38, CP.FOOT, 5.0, -.7, .1)
        Q.quoins(m, F, s * 4.9, 5.6, 17.0, -s, STONE, .6, 1.0, .62, .06)
        for y in np.arange(17.4, 21.9, .55):                                                          # the white stones climb the gable in steps
            x = (22.4 - y) / 1.02
            a, b = sorted((s * max(x - 1.25, 0), s * x))
            m.relief(F, Polygon([(a, y - .0), (b, y - .0), (b, y + .55), (a, y + .55)]).intersection(shape), 0, .07)
        Q.coping(m, F, (s * 5.2, 17.2), (0, 22.35), 0, .8, .35)
        m.block(F, s * 5.05 - .3, s * 5.05 + .3, CP.FOOT, 16.6, -.4, .6), m.lathe(F.at([s * 5.05, 16.6], .1), [(.62, 0), (0, 1.2)], 4, STONE, True, math.pi / 4)
    sides(m, F, -4.9, 4.9, 2.6, 5.0, 17.4, R)
    m.relief(F, disc(0, 18.7, .95, 9), 0, .12)
    dial(m, F, 0, 18.7, .8, .12, GOLD)
    m.block(F, -4.3, 4.3, 9.6, 9.9, 0, .3)
    CX.cross_of_stone(m, F, 0, 22.6, 1.5, 0)
    CP.TW.floor(m, under(F, -4.3, 4.3, -2.3, 0), 1.2, 1.4, STONE)
    for x in (-4.9, 4.9):
        m.relief(Frame(F.at([x, 0], -1.4) * [1, 1, 0], F.r * np.sign(x)), box(-1.2, CP.FOOT, 1.2, 5.6), -.4, 0, R)
    steps(m, F, -4.4, 4.4, 2.4, .1, 0, 1.4, 8)


def hippolyte_tower(m, u, v, r):
    """The bell tower has a roof like a house, with its gables over the street and the choir."""
    R, eave, tip = ROCK, 27.0, 31.4
    for k, d in enumerate(((-1, 0), (0, 1), (1, 0), (0, -1))):
        F = Frame((u + d[0] * r, v + d[1] * r, 0), (*d, 0))
        whole, holes = pointed(2.3, 5.4, 7.2, 0, 19.0, 7), []
        for s in (-1, 1):
            for y, h in ((19.0, 2.7), (22.2, 3.4)):
                q = pointed(.9, h * .7, h, s * .56, y, 5) if y > 20 else box(s * .56 - .45, y, s * .56 + .45, y + h)
                holes.append(louvred(m, F, q, -.2, .5, trim=0, step=.5))
        m.relief(F, whole.difference(shapely.union_all(holes)), -.6, -.2)
        m.relief(F, whole.buffer(.35, join_style="mitre").difference(whole), 0, .1)
        slits = [box(-.2, y, .2, y + 1.5) for y in (8.5, 13.5)]
        for q in slits:
            m.relief(F, q, -.4, -.38, DARK, sides=False), m.relief(F, q.buffer(.3, join_style="mitre").difference(q), 0, .06)
        low = []
        if k == 0:
            low = [pointed(1.5, 2.6, 3.6, 0, .5, 6)]
            m.relief(F, low[0], -.5, -.48, WOOD, sides=False)
            m.relief(F, low[0].intersection(box(-2, 2.9, 2, 9)), -.48, -.3)
            m.relief(F, pointed(2.3, 2.6, 4.3, 0, .5, 6).difference(low[0]), 0, .2)
        shape = box(-r, CP.FOOT, r, eave)
        if k % 2 == 0:
            shape = shape.union(Polygon([(-r, eave - .01), (r, eave - .01), (0, tip)]))
        wall(m, F, 0, shape, [whole, *slits, *low], .6, R)
        for s in (-1, 1):
            Q.quoins(m, F, s * r, 5.0, eave - .4, -s, STONE, .6, .95, .6, .06)
            m.block(F, s * (r - .32) - .32, s * (r - .32) + .32, CP.FOOT, 17.0, 0, .55), m.strip(F, s * (r - .32) - .32, s * (r - .32) + .32, [(.55, 17.0), (0, 18.0)])
            if k % 2 == 0:
                Q.coping(m, F, (s * (r + .3), eave - .3), (0, tip - .05), 0, .7, .4)
        for y in (6.4, 18.2):
            m.ledge(F, -r, r, y, .4, 0, .3)
    tent(m, (u + r, v), (u - r, v), r + .45, eave - .35, tip + .1, SLATE)
    CP.cross_on(m, u - r + .3, v, tip + .2, 1.6)


def quinze_vingts(m):
    """Vaudremer, 1903: buff brick, a carved band under the gable, and a tower whose steep roof carries an open lantern."""
    F, B = VINGTS, OCHRE
    door = round_top(2.9, 5.3, 0, .3, 9)
    m.relief(F, door, -.9, -.88, BROWN, sides=False)
    m.block(F, -1.45, 1.45, 3.6, 3.85, -.88, -.7, BROWN), m.block(F, -.05, .05, .3, 3.6, -.88, -.8, DARK)
    for a in np.linspace(.35, math.pi - .35, 6):
        m.relief(F, LineString([(.3 * math.cos(a), 4.0 + .3 * math.sin(a)), (1.4 * math.cos(a), 4.0 + 1.4 * math.sin(a))]).buffer(.05), -.88, -.8, BROWN)
    m.relief(F, CX.arch_ring(2.9, 5.3, 0, .3, 1.0), 0, .35)
    for a in np.linspace(0, math.pi, 15):
        m.buds(F.at([1.75 * math.cos(a), 4.15 + 1.75 * math.sin(a)], .38), (.12, .12, .12)), m.buds(F.at([2.35 * math.cos(a), 4.15 + 2.35 * math.sin(a)], .38), (.1, .1, .1))
    wins = [round_top(1.05, h, x, 9.2, 6) for x, h in ((-1.55, 4.0), (0, 5.2), (1.55, 4.0))]
    for q in wins:
        pane(m, F, q, 0, .4, 0, n=3, high=.6)
        m.block(F, q.bounds[0] - .15, q.bounds[2] + .15, 8.95, 9.2, 0, .2)
    band = shapely.union_all([q.buffer(.75, quad_segs=3) for q in wins])
    m.relief(F, band.difference(shapely.union_all([q.buffer(.45, quad_segs=3) for q in wins])).intersection(box(-9, 12.2, 9, 20)), 0, .22)
    m.relief(F, shapely.union_all([q.buffer(.18) for q in wins]).difference(shapely.union_all(wins)).intersection(box(-9, 12.2, 9, 20)), 0, .08)
    gable = lambda x: 17.0 - abs(x) * .5
    shape = Polygon([(-5.4, CP.FOOT), (5.4, CP.FOOT), (5.4, gable(5.4)), (0, 17.0), (-5.4, gable(5.4))])
    wall(m, F, 0, shape, [door, *wins], .6, B)
    m.block(F, -5.4, -1.45, CP.FOOT, 1.6, 0, .12), m.block(F, 1.45, 5.4, CP.FOOT, 1.6, 0, .12)
    for s in (-1, 1):
        q = Polygon([(s * 5.4, gable(5.4) - .75), (0, 16.25), (0, 17.0), (s * 5.4, gable(5.4))]).buffer(0)
        m.relief(F, q, 0, .14)
        for x in np.arange(.5, 5.2, .55):
            m.buds(F.at([s * x, gable(x) - .38], .16), (.17, .17, .1))
        Q.coping(m, F, (s * 5.6, gable(5.6)), (0, 17.0), 0, .8, .4)
    m.block(F, -.6, .6, 16.7, 17.6, -.5, .45), m.buds(F.at([0, 17.8], 0), (.45, .3, .35))
    m.ledge(F, -5.4, 5.4, 7.7, .4, 0, .25)
    FR.letters(m, F, "SAINT ANTOINE", 0, 8.35, .42, .0, .05, .13, BROWN)
    circle = disc(3.95, 11.4, 1.15, 9)
    m.relief(F, circle.difference(disc(3.95, 11.4, 1.06, 9)).union(disc(3.95, 11.4, .74, 8).difference(disc(3.95, 11.4, .66, 8))), .25, .33, IRON, back=True)
    dial(m, F, 3.95, 11.4, 1.1, .25, IRON)
    sides(m, F, -5.4, 5.4, 3.0, 9.0, gable(5.4), B)
    e = [F.at([x, y], z) for x, y, z in ((-5.6, gable(5.6) + .2, 0), (0, 17.2, 0), (5.6, gable(5.6) + .2, 0))]
    b = [np.array(q, float) for q in ((27.4, -7.2, 13.4), (27.4, -.2, 17.3), (27.4, 6.8, 13.4))]
    plane(m, [e[0], e[1], b[1], b[0]], TILE), plane(m, [e[1], e[2], b[2], b[1]], TILE)
    L = F.moved(z=-.6)                                                                                 # the low wing on the left
    holes = [pane(m, L, round_top(.8, 2.0, x, y, 5), trim=.1, n=2, high=.6) for x, y in ((-9.6, 5.0), (-8.2, 5.0), (-6.8, 5.0), (-9.6, 1.6), (-6.8, 1.6))]
    wall(m, L, 0, box(-10.9, CP.FOOT, -5.4, 9.0), holes, .5, B)
    m.ledge(L, -10.9, -5.4, 8.7, .4, 0, .3), Q.tracery(m, L, -10.9, -5.4, 9.1, .9, .1)
    sides(m, L, -10.9, -5.4, .6, CP.FOOT, 9.0, B)
    CP.LV.flat(m, under(L, -10.9, -5.4, -.6, 0), 9.0)
    r, c = 2.7, F.at([8.0, 0], -2.7)                                                                    # the tower
    for k, d in enumerate((F.n, F.r, -F.n, -F.r)):
        T = Frame(c + d * r, d)
        holes = [louvred(m, T, round_top(1.15, 2.4, s * .95, 20.4, 5), 0, .6, step=.6, trim=0) for s in (-1, 1)] + [louvred(m, T, box(s * .95 - .57, 17.8, s * .95 + .57, 19.9), 0, .6, step=.6, trim=0) for s in (-1, 1)]
        for s in (-1, 1):
            ring(m, T, round_top(1.15, 2.4, s * .95, 20.4, 5), .3, .16)
        if k == 0:
            big = pane(m, T, round_top(2.2, 4.2, -.4, 3.0, 8), 0, .5, 0, n=4, high=.6)
            ring(m, T, big, .5, .3)
            m.block(T, -2.7, 1.2, 8.2, 8.8, -.1, .8), m.block(T, -2.5, 1.0, 7.8, 8.2, -.1, .5)
            Q.tracery(m, T, -2.7, 1.2, 8.8, .9, .75)
            holes += [big, *[box(-.9, y, -.4, y + 1.8) for y in (10.4, 13.6)]]
            for y in (10.4, 13.6):
                m.relief(T, box(-.9, y, -.4, y + 1.8), -.4, -.38, DARK, sides=False)
        wall(m, T, 0, box(-r, CP.FOOT, r, 24.4), holes, .6)
        m.ledge(T, -r, r, 16.6, .45, 0, .3)
        teeth(m, T, (-r, 24.2), (r, 24.2), .55, .28, .5), m.block(T, -r - .3, r + .3, 24.2, 24.6, -.3, .55)
        S = Frame(c + d * 2.45, d)                                                                     # a dormer on each side of the spire
        m.block(S, -.62, .62, 26.0, 27.6, -1.4, .0, SLATE), m.relief(S, box(-.45, 26.1, .45, 27.5), 0, .02, DARK, sides=False)
        m.relief(S, Polygon([(-.95, 27.4), (.95, 27.4), (0, 29.4)]), -2.0, .3, SLATE)
        m.relief(S, Polygon([(-.55, 27.6), (.55, 27.6), (0, 28.9)]), .3, .32, WOOD, sides=False)
    a = math.atan2(F.n[1], F.n[0]) + math.pi / 4
    q = math.sqrt(2)
    m.lathe(c, [(3.5 * q, 24.5), (2.95 * q, 25.6), (1.9 * q, 30.6), (1.15 * q, 34.6), (.85 * q, 36.2)], 4, SLATE, True, a)
    m.lathe(c, [(1.15, 36.0), (1.15, 36.5), (0, 36.6)], 8, LEAD, True, a)
    for k in range(8):
        d = np.array([math.cos(a + k * math.pi / 4), math.sin(a + k * math.pi / 4), 0])
        m.block(Frame(c + d * .85, d), -.1, .1, 36.4, 39.2, -.1, .1, LEAD)
    m.lathe(c, [(.9, 39.0), (1.2, 39.2), (1.2, 39.4), (.5, 40.6), (.12, 43.4), (.05, 44.6)], 8, SLATE, True, a)
    Q.figures_cock(m, *c[:2], 44.4, .55)
    t = F.at([9.3, 0], -.1)                                                                            # the stairs in their round turret
    m.lathe(t, [(.1, 5.6), (.95, 7.0), (.95, 18.6), (1.15, 18.8), (1.15, 19.0), (.9, 19.1), (.9, 21.2), (1.15, 21.4), (1.15, 21.7), (.9, 22.4), (.5, 22.9), (0, 23.1)], 12)
    for a in np.arange(8) * math.pi / 4:
        d = F.n * math.cos(a) + F.r * math.sin(a)
        m.relief(Frame(t + d * .9, d), round_top(.32, 1.6, 0, 19.3, 3), -.05, .02, DARK, sides=False)


def justin(m):
    """The front of 1882 to 1897: a great arch over the rose and the door, white stone."""
    F, T = JUSTIN, TRAVERTINE
    big, eye = round_top(7.0, 13.9, 0, .0, 12), disc(0, 10.9, 1.55, 9)
    tip = 18.9
    shape = Polygon([(-5.0, CP.FOOT), (5.0, CP.FOOT), (5.0, 14.6), (0, tip), (-5.0, 14.6)])
    wall(m, F, 0, shape, [big], .8, T)
    for k, out in ((.5, .2), (1.0, .1)):
        m.relief(F, CX.arch_ring(7.0, 13.9, 0, 0, k, k - .5), 0, out, T)
    B = F.moved(z=-.8)
    door = Q.lunette(m, B, 0, 2.7, .3, 4.3, 0, T, .4, CLAY, None, .7)
    lun = round_top(2.1, 1.5, 0, 4.95, 7)
    m.relief(B, lun, -.6, -.5, DARK, sides=False)
    for x in np.arange(-.8, .9, .4):
        m.block(B, x - .06, x + .06, 4.95, 5.0 + math.sqrt(max(1.05 ** 2 - x * x, .05)), -.5, -.42, T)
    pane(m, B, eye, 0, .4, 0)
    petals = shapely.union_all([shapely.affinity.rotate(round_top(.5, .95, 0, 11.35, 4), k * 45, origin=(0, 10.9)) for k in range(8)] + [disc(0, 10.9, .3, 5)])
    m.relief(B, eye.difference(petals), -.3, -.1, T)
    m.relief(B, disc(0, 10.9, 1.95, 9).difference(eye), 0, .2, T)
    wall(m, B, 0, big, [door, eye], .4, T)
    for s in (-1, 1):
        for x in (1.75, 2.25):
            Q.column(m, B.at([s * x, .3], .2), .14, 4.2, T)
        Q.column(m, F.at([s * 3.35, 1.2], -.3), .2, 9.2, T)
        m.block(F, s * 3.3 - .4, s * 3.3 + .4, CP.FOOT, 1.2, -.7, .1, T), m.block(F, s * 3.3 - .5, s * 3.3 + .5, 10.3, 10.7, -.7, .15, T)
        Q.bumps(m, F, (s * 4.6, 14.7), (s * .4, 18.4), .85, .3, T, .65)
        Q.coping(m, F, (s * 5.2, 14.4), (0, tip), 0, .8, .35, T)
        m.block(F, s * 4.7 - .4, s * 4.7 + .4, CP.FOOT, 8.0, 0, .55, T), m.strip(F, s * 4.7 - .4, s * 4.7 + .4, [(.55, 8.0), (.25, 9.2)], T)
        m.block(F, s * 4.7 - .4, s * 4.7 + .4, 8.0, 14.0, 0, .25, T)
    m.relief(B, CX.arch_ring(2.7, 5.9, 0, .3, 1.25, .8), 0, .3, T)
    sides(m, F, -5.0, 5.0, 1.4, CP.FOOT, 14.6, T)
    CX.cross_of_stone(m, F, 0, tip + .2, 1.7, 0, T)
    steps(m, F, -2.6, 2.6, .9, -.7, 0, .3, 2)


def justin_tower(m, u, v, r):
    T, top = TRAVERTINE, 26.6
    for k, d in enumerate(((-1, 0), (0, 1), (1, 0), (0, -1))):
        F = Frame((u + d[0] * r, v + d[1] * r, 0), (*d, 0))
        holes = [louvred(m, F, round_top(1.35, 5.4, s * 1.0, 19.4, 6), 0, .7, finish=T, trim=.0) for s in (-1, 1)]
        for s in (-1, 1):
            m.relief(F, CX.arch_ring(1.35, 5.4, s * 1.0, 19.4, .3), 0, .2, T)
            m.block(F, s * (r - .5) - .5, s * (r - .5) + .5, CP.FOOT, 17.2, 0, .4, T), m.strip(F, s * (r - .5) - .5, s * (r - .5) + .5, [(.4, 17.2), (0, 18.2)], T)
            m.block(F, s * (r - .35) - .35, s * (r - .35) + .35, 18.4, top - 1.0, 0, .15, T)
        Q.column(m, F.at([0, 19.4], .1), .16, 4.7, T)
        eye = disc(0, 15.2, .85, 7)
        m.relief(F, eye, -.4, -.38, DARK, sides=False)
        m.relief(F, eye.difference(shapely.union_all([disc(.38 * math.cos(a), 15.2 + .38 * math.sin(a), .3, 4) for a in np.arange(4) * math.pi / 2])), -.3, -.1, T)
        m.relief(F, disc(0, 15.2, 1.15, 7).difference(eye), 0, .14, T)
        row_ = [pane(m, F, round_top(.62, 1.9, x, 9.6, 4), 0, .35, .12, T, 1) for x in (-1.05, 0, 1.05)]
        low = pane(m, F, round_top(1.2, 2.7, 0, 3.2, 5), 0, .4, .2, T, 2)
        wall(m, F, 0, box(-r, CP.FOOT, r, top), [*holes, eye, *row_, low], .6, T)
        for y in (7.6, 13.0, 18.2):
            m.ledge(F, -r, r, y, .4, 0, .3, T)
        Q.bumps(m, F, (-r + .3, top - .25), (r - .3, top - .25), .6, .22, T, .4)
        m.block(F, -r - .35, r + .35, top - .35, top + .05, -.3, .4, T)
    CX.slate_spire(m, u, v, r + .15, top, 39.6, SLATE)


def clichy(m):
    """1898 to 1908: the porch of a bell tower that was to be 63 m high and stops at 20."""
    F, T, w = CLICHY, TRAVERTINE, 6.05
    P = F.moved(z=.45)
    door = round_top(2.5, 5.2, 0, .4, 9)
    m.relief(P, door, -2.6, -2.58, BROWN, sides=False), m.relief(P, door, -2.6, -.9, T, front=False)
    m.block(P, -1.25, 1.25, 3.2, 3.45, -2.58, -2.4, BROWN), m.block(P, -.04, .04, .4, 3.2, -2.58, -2.5, DARK)
    porch = Polygon([(-2.9, CP.FOOT), (2.9, CP.FOOT), (2.9, 7.0), (0, 9.8), (-2.9, 7.0)])
    wall(m, P, 0, porch, [door], .9, T)
    m.relief(P, CX.arch_ring(2.5, 5.2, 0, .4, .7), 0, .3, T)
    for s in (-1, 1):
        m.relief(P, Polygon([(s * 3.3, 6.75), (s * 3.3, 7.35), (0, 10.4), (0, 9.7)]).buffer(0), -.4, .4, T)
        for x in (.7, 1.5, 2.3):
            m.block(P, s * x - .16, s * x + .16, 9.55 - x * .95 - .55, 9.75 - x * .95, 0, .32, T)
        m.block(P, s * 2.55 - .5, s * 2.55 + .5, 5.9, 6.5, 0, .35, T), m.block(P, s * 2.95 - .55, s * 2.95 + .55, 6.5, 7.0, -.3, .5, T)
        m.block(P, s * 1.95 - .55, s * 1.95 + .55, 4.0, 4.4, 0, .3, T)
        m.block(P, s * 2.1 - .75, s * 2.1 + .75, CP.FOOT, 1.4, 0, .2, T)
        Q.column(m, P.at([s * 2.05, 1.4], .1), .2, 2.6, T)
    m.block(P, -.35, .35, 10.2, 11.3, -.4, .35, T)
    holes = [pane(m, F, round_top(.52, 2.3, s * 4.5, 4.4, 4), 0, .4, .0, T, 1) for s in (-1, 1)] + [pane(m, F, box(s * 4.5 - .26, 2.3, s * 4.5 + .26, 3.7), 0, .4, .0, T, 1) for s in (-1, 1)]
    wall(m, F, 0, box(-w, CP.FOOT, w, 9.0), [door, *holes], .6, T)
    teeth(m, F, (-w, 8.5), (-3.2, 8.5), .62, .34, .5, finish=T), teeth(m, F, (3.2, 8.5), (w, 8.5), .62, .34, .5, finish=T)
    U = F.moved(z=-.45)
    field = box(-1.9, 10.6, 1.9, 18.2)
    slits = [box(s * 3.9 - .24, y, s * 3.9 + .24, y + h) for s in (-1, 1) for y, h in ((10.6, 2.8), (14.2, 2.6))]
    for q in slits:
        m.relief(U, q, -.4, -.38, DARK, sides=False)
    m.relief(U, field, -.3, -.28, CONCRETE, sides=False)
    wall(m, U, 0, box(-5.5, 9.0, 5.5, 19.4), [field, *slits], .5)
    m.block(F, -w - .15, w + .15, 8.5, 9.0, -.6, .55, T), m.strip(F, -w, w, [(.5, 9.0), (-.45, 9.6)], T)
    for s in (-1, 1):
        S = Frame(F.at([s * w, 0], -2.7) * [1, 1, 0], F.r * s)
        door = CX.FR_door(m, S, -.6 * s, 1.1, .3, 3.0, T, WOOD, trim=0) if s > 0 else box(0, -9, .1, -8.9)
        wins = [pane(m, S, round_top(.55, 2.3, x, 4.6, 4), 0, .4, .0, T, 1) for x in (-1.1, 1.1)]
        wall(m, S, 0, box(-2.7, CP.FOOT, 2.7, 9.0), [door, *wins], .5, T)
        teeth(m, S, (-2.7, 8.5), (2.7, 8.5), .62, .34, .5, finish=T), m.block(S, -2.85, 2.85, 8.5, 9.0, -.6, .55, T), m.strip(S, -2.8, 2.8, [(.5, 9.0), (-.5, 9.6)], T)
        V = S.moved(z=-.55)
        slits = [round_top(.5, h, x, y, 3) for x in (-1.0, 1.0) for y, h in ((10.6, 2.8), (14.2, 2.4))]
        for q in slits:
            m.relief(V, q, -.4, -.38, DARK, sides=False)
        wall(m, V, 0, box(-2.7, 9.0, 2.3, 19.4) if s < 0 else box(-2.3, 9.0, 2.7, 19.4), slits, .5)
        m.ledge(V, -2.7, 2.7, 18.6, .7, 0, .5)
    for x in (-4.95, -2.4, 2.4, 4.95):                                                                 # its piers stop where the bells were to begin
        m.block(U, x - .5, x + .5, 9.0, 18.4, 0, .35)
    m.ledge(U, -5.5, 5.5, 18.6, .7, 0, .5)
    R = Frame(F.at([0, 0], -5.4), -F.n)
    m.relief(R, box(-5.5, 9.0, 5.5, 19.4), -.4, 0)
    CP.LV.flat(m, under(U, -5.5, 5.5, -4.95, 0), 19.4)
    steps(m, P, -1.8, 1.8, .9, -.1, 0, .4, 3)


def jacques_montrouge(m):
    """Rouvière, 1934 to 1940: a box of ribs in concrete, 22 m high; its tower of 80 m was only ever a model."""
    C, x0, y0, x1, y1, top = CONCRETE, *MONTROUGE.bounds, 21.6
    for k, (F, l) in enumerate(((Frame(((x0 + x1) / 2, y0, 0), (0, -1, 0)), x1 - x0), (Frame(((x0 + x1) / 2, y1, 0), (0, 1, 0)), x1 - x0), (Frame((x1, (y0 + y1) / 2, 0), (1, 0, 0)), y1 - y0), (Frame((x0, (y0 + y1) / 2, 0), (-1, 0, 0)), y1 - y0))):
        h, wide = l / 2, 3.2
        grids = [box(s * (h - .7 - wide / 2) - wide / 2, 9.0, s * (h - .7 - wide / 2) + wide / 2, 20.2) for s in (-1, 1)]
        foot = [box(x - .55, 7.2, x + .55, 8.5) for x in np.arange(-h + 5.2, h - 5.0, 1.55)] if k < 2 else []
        for q in grids:
            pane(m, F, q, 0, .5, 0, C, 4, .82, bar=C)
        for q in foot:
            m.relief(F, q, -.4, -.38, DARK, sides=False)
        doors = []
        if k == 2:
            doors = [box(x - 1.0, .3, x + 1.0, 4.4) for x in (-2.6, 0, 2.6)]
            for q in doors:
                m.relief(F, q, -.8, -.78, BROWN, sides=False)
            m.block(F, -4.2, 4.2, 4.9, 5.3, 0, 1.4, C)
            light_ = [box(-.45, 7.0, .45, 19.8), box(-2.0, 14.6, 2.0, 15.6)]                              # a cross of glass over the doors
            q = shapely.union_all(light_)
            pane(m, F, q, 0, .5, 0, C, 4, .7, bar=C), m.relief(F, q.buffer(.25, join_style="mitre").difference(q), 0, .3, C)
            doors.append(q)
            steps(m, F, -4.2, 4.2, 1.2, .1, 0, .3, 2)
        wall(m, F, 0, box(-h, CP.FOOT, h, top), [*grids, *foot, *doors], .5, C)
        for x in np.arange(-h + 4.4, h - 4.2, 1.55 if k != 2 else .9):
            if k == 2 and abs(x) < 2.6:
                continue
            m.block(F, x - .13, x + .13, 6.9 if k < 2 else 5.4, 20.9, -.1, .62, C)
        for x in (-h + .35, h - .35):
            m.block(F, x - .35, x + .35, CP.FOOT, top, 0, .3, C)
        m.block(F, -h - .3, h + .3, 20.9, 21.7, -.4, .75, C)
        for y in (12.0, 15.6):
            m.block(F, -h + 4.0, h - 4.0, y, y + .12, 0, .1, C)
    CP.LV.roof(m, MONTROUGE, [(5.0, 23.0)], top)
    W = Frame((29.4, -11.8, 0), (1, 0, 0))
    m.block(W, -2.9, 2.9, 2.2, 5.7, -1.2, 0, C)
    for k, t in enumerate(("EGLISE", "SAINT JACQUES", "LE MAJEUR")):
        FR.letters(m, W, t, 0, 4.6 - k * .85, .5, .0, .06, .14, BROWN)


def scaled(m, u, v, r, foot, tip, n, finish=STONE, out=.16, sides=4):
    """A pyramid laid of rows of stone, each a step behind the one below."""
    k = 1 / math.cos(math.pi / sides)
    ring_ = []
    for i in range(n):
        a, b = r * (1 - i / n), r * (1 - (i + 1) / n)
        y = foot + (tip - foot) * i / n
        ring_ += [(a * k, y), ((b + out * (a > .4)) * k, y + (tip - foot) / n)]
    m.lathe((u, v, 0), [*ring_, (0, tip)], sides, finish, True, math.pi / sides)


def saint_mande(m):
    """1885, the tower and the front of 1910: Romanesque, its spire laid of stone like the scales of a fish."""
    u, v, r = 29.4, -.05, 2.75
    zigzag = lambda F, x0, x1, y, z: m.relief(F, LineString([(x, y + (.28 if i % 2 else 0)) for i, x in enumerate(np.arange(x0, x1 + .01, .3))]).buffer(.05), z, z + .1)
    for k, d in enumerate(((1, 0), (0, 1), (-1, 0), (0, -1))):
        F = Frame((u + d[0] * r, v + d[1] * r, 0), (*d, 0))
        low = CP.FOOT if k != 2 else 12.0
        holes = [q for x in (-.62, .62) if k != 2 for q in [round_top(.9, 7.0, x, 11.7, 6)]]
        for q in holes:                                                                               # tall blind arches, slabs with holes in the front ones
            x = (q.bounds[0] + q.bounds[2]) / 2
            m.relief(F, q, -.35, -.33, sides=False)
            if k == 0:
                for y in np.arange(12.1, 18.0, .42):
                    for e in (-.2, .2):
                        m.block(F, x + e - .11, x + e + .11, y, y + .26, -.33, -.325, DARK)
            m.relief(F, CX.arch_ring(.9, 7.0, x, 11.7, .28), 0, .16)
        if k != 2:
            Q.column(m, F.at([0, 11.8], .0), .15, 6.2)
            m.block(F, -1.5, 1.5, 11.3, 11.65, 0, .3)
            m.relief(F, disc(0, 20.2, 1.05, 9).difference(disc(0, 20.2, .74, 8)), 0, .18)
            station_clock(m, 0, 20.2, .06, .72, F)
        if k == 0:
            door = Q.lunette(m, F, 0, 2.5, .15, 4.1, 0, STONE, .55, CLAY, None, .7)
            figures.put(m, F, "seated_robe", -.62, 4.75, -.3, 1.15, turn=25, version="light")
            figures.put(m, F, "queen", 0, 4.75, -.3, 1.15, version="light")
            figures.put(m, F, "seated_robe", .62, 4.75, -.3, 1.15, turn=-25, version="light")
            FR.letters(m, F, "AD JESUM PER MARIAM", 0, 4.42, .13, .02, .04, .14, BROWN)
            FR.letters(m, F, "ET JOSEPH ECCL PATR", 0, 4.22, .13, .02, .04, .14, BROWN)
            holes.append(door)
            for s in (-1, 1):
                Q.column(m, F.at([s * 1.62, .3], .2), .17, 4.0)
                q = round_top(.5, 1.5, s * .7, 9.2, 5)
                m.relief(F, q, -.4, -.38, DARK, sides=False)
                m.relief(F, CX.arch_ring(.5, 1.5, s * .7, 9.2, .2), 0, .12)
                holes.append(q)
            zigzag(F, -1.9, 1.9, 8.0, 0)
            m.ledge(F, -2.1, 2.1, 8.5, .35, 0, .3)
            m.block(F, -2.1, 2.1, CP.FOOT, .3, 0, .5)
        wall(m, F, 0, box(-r, low, r, 22.0), holes, .5)
        for s in (-1, 1):                                                                             # buttresses at the corners
            for a, b, out in ((low, 9.0, .5), (9.0, 16.4, .28)):
                if b > a and k != 2:
                    m.block(F, s * (r - .33) - .43, s * (r - .33) + .43, a, b, 0, out)
                    plane(m, F.at(np.array([(s * (r - .33) - .43, b), (s * (r - .33) + .43, b), (s * (r - .33) + .43, b + .5), (s * (r - .33) - .43, b + .5)]), np.array([out, out, 0, 0])), STONE)
        teeth(m, F, (-r, 21.9), (r, 21.9), .5, .24, .32)
        m.block(F, -r - .4, r + .4, 21.95, 22.35, -.4, .42)
        q2 = [round_top(1.15, 3.1, x, 23.1, 6) for x in (-.8, .8)]
        G = F.moved(z=-.2)
        for q in q2:
            louvred(m, G, q, 0, .7, LEAD, .5, 0)
            m.relief(G, CX.arch_ring(1.15, 3.1, (q.bounds[0] + q.bounds[2]) / 2, 23.1, .25), 0, .15)
        Q.column(m, G.at([0, 23.0], .05), .17, 2.5)
        wall(m, G, 0, box(-r + .2, 22.3, r - .2, 27.0), q2, .7)
        zigzag(G, -1.5, 1.5, 26.5, 0)
        teeth(m, G, (-r + .2, 26.95), (r - .2, 26.95), .45, .22, .3)
        m.block(G, -r - .1, r + .1, 26.95, 27.2, -.4, .32)
        D = Frame((u + d[0] * 1.95, v + d[1] * 1.95, 0), (*d, 0))                                       # a small house in each side of the pyramid
        q = round_top(.42, 1.0, 0, 29.0, 4)
        m.relief(D, q, 0, .02, DARK, sides=False)
        m.relief(D, Polygon([(-.55, 28.2), (.55, 28.2), (.55, 30.0), (0, 30.9), (-.55, 30.0)]).difference(q), -1.2, .1)
        m.lathe(D.at([0, 30.8], -.1), [(.2, 0), (.1, .3), (.2, .5), (0, .7)], 5)
    scaled(m, u, v, r + .05, 27.2, 34.8, 20, out=.12)
    CX.cross_of_stone(m, Frame((u, v, 0), (1, 0, 0)), 0, 34.6, 1.5, -.1)
    W = board(28.8, 0)
    for s in (-1, 1):
        q = pane(m, W, round_top(1.1, 2.3, s * 6.3, 3.0, 6), 0, .5, 0, n=2, high=.6)
        m.relief(W, CX.arch_ring(1.1, 2.3, s * 6.3, 3.0, .45), 0, .18)
        a, b = (s * 9.6, 7.3), (s * 2.8, 10.8)
        wall(m, W, 0, Polygon([(a[0], CP.FOOT), (b[0], CP.FOOT), b, a]).buffer(0), [q], .5)
        Q.bumps(m, W, (s * 9.5, 7.3), (s * 3.9, 10.2), .72, .27, STONE, .62)
        Q.coping(m, W, (s * 9.85, 7.15), b, 0, .9, .35)
        m.block(W, *sorted((s * 9.0, s * 9.7)), CP.FOOT, 7.3, -1.3, .15)
        m.block(W, *sorted((s * 2.8, s * 9.7)), CP.FOOT, .9, 0, .18)
        c = (28.2, s * 3.75, 0)                                                                       # a little turret on each shoulder
        m.lathe(c, [(.55, 9.4), (.95, 10.4), (.95, 10.8), (.4, 10.8), (.4, 12.5)], 8)
        for a_ in np.arange(8) * math.pi / 4:
            m.lathe(np.array(c) + [.72 * math.cos(a_), .72 * math.sin(a_), 0], [(.11, 10.8), (.08, 11.0), (.08, 12.2), (.14, 12.45)], 5)
        m.lathe(c, [(.9, 12.45), (1.0, 12.6), (1.0, 12.8), (.6, 13.5), (.12, 14.0), (.16, 14.2), (0, 14.4)], 8)
        plane(m, [(27.3, s * 9.6, 7.35), (28.8, s * 9.6, 7.35), (28.8, s * 2.8, 10.85), (27.3, s * 2.8, 10.85)], SLATE)


def pierre_charenton(m):
    """1857 to 1859, by Naissant: pale stone, medallions, and the words of the Republic over the porch."""
    F, w = CHARENTON, 5.0
    arch = round_top(3.9, 7.1, 0, .4, 11)
    eye = disc(0, 15.7, .85, 8)
    m.relief(F, eye, -.4, -.38, DARK, sides=False)
    m.relief(F, shapely.union_all([box(-.85, 15.62, .85, 15.78), box(-.08, 14.85, .08, 16.55)]).intersection(eye), -.38, -.1)
    m.relief(F, disc(0, 15.7, 1.15, 8).difference(eye), 0, .15)
    win = [pane(m, F, round_top(.68, 2.35, s * 1.2, 10.7, 6), 0, .4, 0, n=2, high=.6) for s in (-1, 1)]
    blind = round_top(.95, 2.35, 0, 10.7, 6)
    m.relief(F, blind, -.4, -.38, sides=False)
    figures.put(m, F, "bishop", 0, 10.95, -.05, 1.85, version="light")
    m.block(F, -.4, .4, 10.6, 10.95, -.2, .3)
    for x in (-1.2, 0, 1.2):
        m.relief(F, CX.arch_ring(.9, 2.45, x, 10.7, .28), 0, .2)
    for x in (-1.8, -.6, .6, 1.8):
        m.block(F, x - .13, x + .13, 10.6, 12.6, 0, .18)
    wall(m, F, 0, Polygon([(-w, CP.FOOT), (w, CP.FOOT), (w, 16.0), (0, 18.9), (-w, 16.0)]), [arch, eye, *win, blind], .7)
    for s in (-1, 1):
        Q.coping(m, F, (s * (w + .35), 15.85), (0, 18.85), 0, .9, .4)
        m.block(F, *sorted((s * (w - .55), s * w)), 10.6, 15.9, 0, .15)
        m.block(F, *sorted((s * (w - .65), s * (w + .15))), 14.9, 15.9, -.3, .28)
        figures.relief(m, F, *sorted((s * (w - .55), s * w)), 15.0, 15.7, luck=3 + s)
    m.ledge(F, -w, w, 10.15, .4, 0, .35)
    teeth(m, F, (-2.6, 10.1), (2.6, 10.1), .5, .22, .28)
    for x in (-1.4, 0, 1.4):
        FR.trophy(m, F, x, 9.8, .05, .42)
    FR.letters(m, F, "REPUBLIQUE FRANCAISE", 0, 9.08, .33, 0, .06, .13)
    FR.letters(m, F, "LIBERTE EGALITE FRATERNITE", 0, 8.76, .21, 0, .06, .13)
    m.relief(F, CX.arch_ring(3.9, 7.1, 0, .4, 1.05), 0, .16)
    m.relief(F, CX.arch_ring(3.9, 7.1, 0, .4, 1.15, 1.0), 0, .3)
    for a in np.linspace(.12, math.pi - .12, 15):                                                      # leaves on the ring
        m.buds([F.at([2.48 * math.cos(a), 5.55 + 2.48 * math.sin(a)], .2)], (.26, .12, .26))
    for s in (-1, 1):
        m.block(F, *sorted((s * 1.95, s * 3.1)), CP.FOOT, 4.8, 0, .2)
        m.block(F, *sorted((s * 1.85, s * 3.2)), 4.75, 5.2, -.3, .32)
        for x in (2.2, 2.5, 2.8):
            m.block(F, s * x - .04, s * x + .04, 1.0, 4.4, .2, .25)
    m.relief(F, arch, -4.4, -.7, front=False)                                                          # the porch and the door in it
    B = F.moved(z=-4.4)
    door = CX.FR_door(m, B, 0, 1.75, .4, 3.35, leaf=WOOD, trim=.0, deep=.3)
    m.block(B, -.04, .04, .4, 3.75, -.3, -.2, WOOD)
    for s in (-1, 1):
        for y, r in ((1.0, .3), (2.0, .3)):
            m.relief(B, disc(s * .45, y, r, 6).difference(disc(s * .45, y, r - .08, 6)), -.3, -.22, WOOD)
        m.block(B, s * .45 - .3, s * .45 + .3, 2.5, 3.55, -.3, -.24, WOOD)
        m.block(B, s * 1.1 - .2, s * 1.1 + .2, .4, 3.9, 0, .2)
        m.block(F, *sorted((s * 1.8, s * 1.88)), .4, 2.6, -1.6, -.2, IRON)                               # the gate stands open
    m.block(B, -1.5, 1.5, 3.9, 4.6, 0, .25), m.block(B, -1.65, 1.65, 4.6, 4.8, 0, .4)
    CP.hood(m, B, 0, 4.8, 1.55, 1.0, .3, crest=False, thick=.3)
    wall(m, B, 0, arch, [door], .3)
    CP.TW.floor(m, under(F, -1.95, 1.95, -4.4, 0), .15, .4, STONE)
    steps(m, F, -4.4, 4.4, 1.6, .0, 0, .4, 3)
    for s in (-1, 1):
        x0, x1 = s * w, s * 10.1
        slit = pane(m, F, round_top(.55, 2.2, s * 7.1, 3.1, 5), 0, .4, 0, n=2, high=.5)
        niches = [round_top(.95, 2.3, s * x, 3.1, 6) for x in (5.6, 8.6)]
        for k, (x, q) in enumerate(zip((5.6, 8.6), niches)):
            m.relief(F, q, -.45, -.43, sides=False)
            m.saint(F, s * x, 3.12, -.1, 1.75, 20 + k + s)
        for x in (5.6, 7.1, 8.6):
            m.relief(F, CX.arch_ring(1.05, 2.4, s * x, 3.1, .3), 0, .16)
        for x, y in ((6.1, 8.3), (7.4, 7.7), (8.7, 7.0)):
            m.relief(F, disc(s * x, y, .45, 7).difference(disc(s * x, y, .33, 7)), 0, .1)
            m.relief(F, disc(s * x, y, .3, 6), 0, .06, CLAY)
        wall(m, F, 0, Polygon([(x0, CP.FOOT), (x1, CP.FOOT), (x1, 8.3), (x0, 10.4)]).buffer(0), [slit, *niches], .6)
        Q.coping(m, F, (x1 + s * .3, 8.1), (x0, 10.35), 0, 1.0, .4)
        m.ledge(F, *sorted((x0 - s * 1.6, x1)), 2.35, .3, 0, .2)
        m.block(F, *sorted((x0 - s * 1.6, x1)), CP.FOOT, 1.2, 0, .15)
        m.block(F, *sorted((x1 - s * .6, x1)), CP.FOOT, 8.2, 0, .14)
        m.block(F, *sorted((x1 - s * .7, x1 + s * .12)), 7.3, 8.2, -.3, .28)
        m.block(F, *sorted((x0 - s * .1, x0 + s * .5)), 8.5, 9.9, 0, .4)
        sides(m, F, *sorted((x0, x1)), 4.6, CP.FOOT, 8.3)
        plane(m, F.at(np.array([(x1, 8.3), (x1, 8.3), (x0, 10.4), (x0, 10.4)]), np.array([-.6, -4.7, -4.7, -.6])), LEAD)
    CX.cross_of_stone(m, F, 0, 18.9, 1.5, -.1)
    m.relief(F, disc(0, 19.75, .55, 7).difference(disc(0, 19.75, .4, 7)), -.2, .02, back=True)


def charenton_tower(m, u, v, r):
    """The bell tower beside the choir, under a slender spire of slate."""
    for k, d in enumerate(((1, 0), (0, 1), (-1, 0), (0, -1))):
        F = Frame((u + d[0] * r, v + d[1] * r, 0), (*d, 0))
        q = [round_top(.95, 2.7, x, 19.6, 6) for x in (-.58, .58)]
        for h in q:
            louvred(m, F, h, 0, .5, LEAD, .5, 0)
        m.relief(F, round_top(2.7, 4.2, 0, 19.6, 8).difference(round_top(2.2, 3.95, 0, 19.6, 8)), 0, .18)
        slit = box(-.2, 14.0, .2, 15.4)
        m.relief(F, slit, -.4, -.38, DARK, sides=False)
        top = Polygon([(-r, CP.FOOT), (r, CP.FOOT), (r, 23.0), *((r * .86 * math.cos(a), 23.0 + 1.15 * math.sin(a)) for a in np.linspace(0, math.pi, 9)), (-r, 23.0)])
        wall(m, F, 0, top.buffer(0), [*q, slit], .5)
        m.ledge(F, -r - .1, r + .1, 18.6, .5, 0, .35)
        m.relief(F, LineString([(r * .9 * math.cos(a), 23.05 + 1.2 * math.sin(a)) for a in np.linspace(0, math.pi, 9)]).buffer(.12, cap_style="flat"), -.1, .25)
        for s in (-1, 1):
            m.block(F, s * (r - .3) - .3, s * (r - .3) + .3, CP.FOOT, 22.9, 0, .15)
            m.block(F, *sorted((s * r * .8, s * (r + .2))), 22.8, 23.15, -.2, .3)
        D = Frame((u + d[0] * r * .48, v + d[1] * r * .48, 0), (*d, 0))
        m.relief(D, round_top(.45, 1.1, 0, 27.6, 4), 0, .1, DARK)
        m.relief(D, Polygon([(-.45, 28.6), (.45, 28.6), (0, 29.7)]), -.6, .25, SLATE, back=True)
    CP.TW.floor(m, box(u - r, v - r, u + r, v + r), 22.9, 23.0, LEAD)
    k = math.sqrt(2)
    m.lathe((u, v, 0), [((r + .3) * k, 23.1), (r * .72 * k, 24.9), (r * .5 * k, 27.4), (.1, 34.4)], 4, SLATE, True, math.pi / 4)
    CP.cross_on(m, u, v, 34.3, 2.6)


def famille(m):
    """Barbier, 1910 to 1914, for the workers of the new quarter: dark rubble trimmed with pale stone, church and parsonage under one roof."""
    F, R, T = FAMILLE, ROCK, TRAVERTINE
    M = F
    bells = [round_top(.95, h, s * .66, 16.9, 6) for s in (-1, 1) for h in (3.7,)]
    for q in bells:
        louvred(m, M, q, 0, .6, LEAD, .55, 0)
    m.relief(M, round_top(3.1, 5.0, 0, 16.9, 9).difference(shapely.union_all([*bells, round_top(2.5, 4.65, 0, 16.0, 9)])), 0, .12, T)
    m.relief(M, round_top(2.5, 4.65, 0, 16.9, 9).difference(shapely.union_all(bells)), 0, .05, T)
    m.block(M, -1.6, 1.6, 16.6, 16.9, 0, .25, T)
    win = pane(m, M, round_top(1.05, 2.5, 0, 9.9, 6), 0, .4, 0, T, n=2, high=.7)
    m.relief(M, round_top(2.5, 3.5, 0, 9.7, 8).difference(win).difference(box(-1.0, 9, -.62, 11.5)).difference(box(.62, 9, 1.0, 11.5)), 0, .16, T)
    for s in (-1, 1):
        Q.column(m, M.at([s * .8, 9.9], .12), .14, 1.7, T)
        m.block(M, s * 1.05 - .5, s * 1.05 + .5, 9.3, 9.75, 0, .3, T)
    arch = round_top(4.7, 5.0, 0, .2, 12)
    P = M.moved(z=1.0)                                                                                 # the porch stands ahead under a gable of its own
    porch = Polygon([(-4.7, CP.FOOT), (4.7, CP.FOOT), (4.7, 5.2), (0, 9.7), (-4.7, 5.2)])
    wall(m, P, 0, porch, [arch], .9, R)
    m.relief(P, CX.arch_ring(4.7, 5.0, 0, .2, 1.0), 0, .14, BASALT)
    m.relief(P, arch, -3.4, -.9, R, front=False)
    B = P.moved(z=-3.4)
    door = CX.FR_door(m, B, 0, 2.4, .3, 3.0, T, WOOD, trim=.3, deep=.3)
    wall(m, B, 0, arch, [door], .3, R)
    m.block(P, -.55, .55, 7.2, 8.3, 0, .12, T)
    for x in (-.25, .25):
        for y in (7.5, 8.0):
            m.block(P, x - .16, x + .16, y - .05, y + .05, .12, .15, CLAY), m.block(P, x - .05, x + .05, y - .16, y + .16, .12, .15, CLAY)
    for s in (-1, 1):
        Q.coping(m, P, (s * 5.1, 4.95), (0, 9.75), 0, 1.0, .3, T, high=.4)
        m.block(P, *sorted((s * 4.4, s * 5.1)), 4.5, 5.1, -1.0, .3, T)
        m.lathe(P.at([s * 2.75, 0], -.3), [(.42, -1), (.42, .4), (.34, .5), (.34, 2.0), (.55, 2.5), (.55, 2.8)], 8, T)
        plane(m, P.at(np.array([(s * 4.9, 5.2), (s * 4.9, 5.2), (0, 9.9), (0, 9.9)]), np.array([.2, -1.1, -1.1, .2])), T)
    sides(m, P, -4.7, 4.7, 1.0, CP.FOOT, 5.2, R)
    shape = Polygon([(-4.95, CP.FOOT), (4.95, CP.FOOT), (4.95, 14.6), (3.2, 17.6), (3.2, 20.4), (0, 24.6), (-3.2, 20.4), (-3.2, 17.6), (-4.95, 14.6)])
    wall(m, M, 0, shape, [win, *bells, round_top(4.9, 5.1, 0, -1.6, 12)], .7, R)
    for s in (-1, 1):
        Q.coping(m, M, (s * 3.6, 20.0), (0, 24.5), 0, .7, .3, T, high=.4)
        Q.coping(m, M, (s * 5.3, 14.3), (s * 3.2, 17.7), 0, .7, .3, T, high=.4)
        for y in np.arange(.2, 13.8, 1.1):                                                            # pale stones here and there at the corner
            m.block(M, *sorted((s * 4.95, s * (4.3 - .3 * (int(y * 3) % 2)))), y, y + .5, 0, .05, T)
        S = Frame(M.at([s * 3.2, 0], -2.6) * [1, 1, 0], M.r * s)                                        # its sides: three arches for the bells
        q = [round_top(.95, 2.0, x, 17.9, 6) for x in (-1.45, 0, 1.45)]
        for h in q:
            louvred(m, S, h, 0, .5, LEAD, .55, 0)
            m.relief(S, CX.arch_ring(.95, 2.0, (h.bounds[0] + h.bounds[2]) / 2, 17.9, .28), 0, .12, T)
        wall(m, S, 0, box(-2.6, 15.0, 2.6, 20.5), q, .5, R)
        teeth(m, S, (-2.6, 20.45), (2.6, 20.45), .65, .28, .4, finish=T)
        S = Frame(M.at([s * 4.95, 0], -2.6) * [1, 1, 0], M.r * s)
        q = round_top(.6, 1.5, 0, 11.6, 5)
        m.relief(S, q, -.4, -.38, DARK, sides=False)
        wall(m, S, 0, box(-2.6, CP.FOOT, 2.6, 14.7), [q], .5, R)
        m.relief(S, CX.arch_ring(.6, 1.5, 0, 11.6, .25), 0, .1, T)
        teeth(m, S, (-2.6, 14.6), (2.6, 14.6), .7, .28, .4, finish=T)
        plane(m, M.at(np.array([(s * 5.4, 14.6), (s * 5.4, 14.6), (s * 3.1, 17.7), (s * 3.1, 17.7)]), np.array([.0, -5.4, -5.4, .0])), SLATE)
    back = M.moved(z=-5.2)
    m.relief(back, shape.intersection(box(-9, 12, 9, 30)), -.3, 0, R, front=False, back=True)
    tent(m, M.at([0, 0], -5.4)[:2], M.at([0, 0], -.2)[:2], 3.65, 20.2, 24.5, SLATE)
    CP.cross_on(m, *M.at([0, 0], -.3)[:2], 24.5, 1.9)
    e = np.array([(16.5, -11.6), (18.8, -11.5), (20.4, -11.0), (21.7, -9.9), (22.2, -8.4), (22.2, -4.6)])   # the round end of the aisle, on the left
    for i, (a, b) in enumerate(zip(e[:-1], e[1:])):
        G, l = CP.between(a, b)
        q = [round_top(.45, h, l / 2 + x, 1.4, 5) for x, h in ((-.62, 1.6), (0, 2.1), (.62, 1.6))] if i == 4 else []
        for h in q:
            m.relief(G, h, -.4, -.38, GLASS, sides=False)
        wall(m, G, 0, box(0, CP.FOOT, l, 7.2), q, .5, R)
        if q:
            m.relief(G, round_top(2.5, 2.9, l / 2, 1.1, 9).difference(shapely.union_all(q)), 0, .12, T)
        teeth(m, G, (0, 7.15), (l, 7.15), .7, .28, .4, finish=T)
        plane(m, [(*(a + G.n[:2] * .45), 7.1), (*(b + G.n[:2] * .45), 7.1), (16.9, -4.3, 14.6)], SLATE)
    plane(m, [(22.65, -4.6, 7.1), (18.2, -4.6, 13.9), (16.9, -4.3, 14.6)], SLATE)
    W = F.moved(z=-.05)                                                                                # the parsonage, on the right
    x0, x1, x2 = 4.95, 8.4, 11.9
    low = [round_top(.85, 2.1, x, .5, 5) for x in (6.6, 7.6)] + [round_top(1.0, 1.8, x, 4.4, 5) for x in (6.4, 7.55)] + [round_top(.8, 1.8, 10.3, 4.6, 5)]
    for q in low:
        m.relief(W, q, -.3, -.28, GLASS, sides=False)
        x, y = (q.bounds[0] + q.bounds[2]) / 2, q.bounds[1]
        m.relief(W, q.difference(shapely.union_all([box(x - .34, y + .1, x - .05, y + 1.3), box(x + .05, y + .1, x + .34, y + 1.3)])), -.28, -.2, WHITE)
        m.relief(W, CX.arch_ring(q.bounds[2] - q.bounds[0], q.bounds[3] - y, x, y, .26), 0, .12, T)
        m.block(W, x - .6, x + .6, y - .2, y, 0, .2, T)
    gate = round_top(1.9, 2.4, 10.4, .0, 8)
    m.relief(W, gate, -1.2, -1.18, DARK, sides=False)
    m.relief(W, CX.arch_ring(1.9, 2.4, 10.4, .0, .55), 0, .12, BASALT)
    wall(m, W, 0, box(x0, CP.FOOT, x2, 7.2), [*low, gate], .5, R)
    teeth(m, W, (x0, 7.15), (x2, 7.15), .75, .26, .35, finish=T)
    S = Frame(W.at([x2, 0], -2.8) * [1, 1, 0], W.r)
    wall(m, S, 0, box(-2.8, CP.FOOT, 2.8, 7.2), [], .4, R)
    a = [W.at([x, y], z) for x, y, z in ((x0, 7.15, .5), (x2 + .4, 7.15, .5), (x2 + .4, 7.15, -5.8), (x0, 14.4, -5.8), (x0, 14.2, -4.2), (x0 + 1.4, 12.8, -4.2))]
    plane(m, [a[0], a[1], a[5], a[4]], SLATE), plane(m, [a[1], a[2], a[3], a[5]], SLATE), plane(m, [a[5], a[3], a[4]], SLATE)
    for x, z, y in ((8.0, -2.4, 13.0), (9.6, -3.2, 12.0)):
        FR.chimney(m, *W.at([x, 0], z)[:2], tuple(W.r[:2]), 1.0, 8.5, y, .5, 2, BRICK)


def pontmain(m):
    """The church of a building site of the Cardinal, about 1930: pale brick with red patterns, bells in a square tower with an eight-sided lantern."""
    F, B, W, w = PONTMAIN, OCHRE, CONCRETE, 4.45
    door = round_top(1.85, 3.7, 0, 0, 9)
    m.relief(F, door, -1.0, -.98, WOOD, sides=False)
    m.block(F, -.04, .04, 0, 3.6, -.98, -.9, DARK)
    for s in (-1, 1):
        for y in (.3, 1.5):
            m.block(F, s * .46 - .32, s * .46 + .32, y, y + 1.0, -.98, -.93, WOOD)
    slits = [pane(m, F, round_top(.5, 2.4, s * 3.4, .9, 5), 0, .4, 0, W, n=1, high=.6) for s in (-1, 1)]
    lancets = [pane(m, F, round_top(.44, h, x, 6.5, 5), -.12, .4, 0, W, n=1, high=.6) for x, h in ((-1.74, 2.7), (-.87, 3.3), (0, 4.0), (.87, 3.3), (1.74, 2.7))]
    group = shapely.union_all([round_top(1.06, h, x, 6.35, 7) for x, h in ((-1.74, 3.3), (-.87, 3.95), (0, 4.75), (.87, 3.95), (1.74, 3.3))]).buffer(.01).buffer(-.01)
    m.relief(F, group.difference(shapely.union_all(lancets)), -.4, -.10, W)
    m.relief(F, group.buffer(.2, join_style="mitre").difference(group).intersection(box(-9, 9.2, 9, 20)), 0, .16, W)
    eye = disc(0, 12.9, .36, 7)
    m.relief(F, eye, -.35, -.33, GLASS, sides=False)
    m.relief(F, disc(0, 12.9, .72, 9).difference(eye), 0, .1, W)
    top = Polygon([(-w, CP.FOOT), (w, CP.FOOT), (w, 12.6), (0, 17.4), (-w, 12.6)])
    wall(m, F, 0, top, [door, *slits, group, eye], .5, B)
    m.relief(F, box(-w, CP.FOOT, w, 2.75).difference(shapely.union_all([door, *slits])), 0, .06, W)
    m.block(F, -w, w, 2.6, 2.78, 0, .14, W)
    arches = shapely.union_all([round_top(4.8, 2.95, 0, 2.75, 14), *[round_top(2.3, 1.35, s * 3.3, 2.75, 9) for s in (-1, 1)]]).intersection(box(-w, 0, w, 9))   # arches of red brick
    arches = arches.union(Point(0, 3.05).buffer(2.45).intersection(box(-9, 2.75, 9, 9)))
    m.relief(F, arches.difference(shapely.union_all([door, *slits])), 0, .1, CLAY)
    for r in (1.95, 1.65, 1.35, 1.12):
        m.relief(F, disc(0, 3.0, r, 9).difference(disc(0, 3.0, r - .06, 9)).intersection(box(-9, 2.75, 9, 9)), .1, .13, BROWN)
    m.relief(F, CX.arch_ring(1.85, 3.7, 0, 0, .22), .1, .18, W)
    stripes = box(-w + .35, 2.8, w - .35, 8.7).difference(shapely.union_all([arches, group.buffer(.22), box(-2.5, 5.9, 2.5, 8.7)]))
    for x in np.arange(-w + .5, w - .3, .42):
        q = box(x - .09, 0, x + .09, 9).intersection(stripes)
        if not q.is_empty:
            m.relief(F, q, 0, .02, CLAY, sides=False)
    m.block(F, -w, -2.45, 8.75, 8.95, 0, .12, W), m.block(F, 2.45, w, 8.75, 8.95, 0, .12, W)
    field = shapely.prepared.prep(top.buffer(-.55).intersection(box(-9, 9.1, 9, 20)).difference(shapely.union_all([group.buffer(.35), disc(0, 12.9, .8)])))
    for j, y in enumerate(np.arange(9.4, 17, .5)):                                                     # a net of small crosses and slanted bars
        for i, x in enumerate(np.arange(-4.0, 4.1, .5)):
            if field.contains(Point(x, y)):
                if (i + j) % 4 == 0:
                    q = shapely.union_all([box(x - .17, y - .05, x + .17, y + .05), box(x - .05, y - .17, x + .05, y + .17)])
                else:
                    e = 1 if (i + j) % 2 else -1
                    q = LineString([(x - .17 * e, y - .17), (x + .17 * e, y + .17)]).buffer(.06, cap_style="flat") if (i + j) % 4 != 2 else box(x - .2, y - .05, x + .2, y + .05)
                m.relief(F, q, 0, .02, CLAY, sides=False)
    m.block(F, -2.6, 2.6, 6.0, 6.35, -.05, .4, W)
    m.lathe(F.at([0, 5.5], .15), [(.1, 0), (.35, .5)], 8, W)
    figures.put(m, F, "madonna", 0, 6.4, .2, 2.4, AZURE, version="light")
    for s in (-1, 1):
        Q.coping(m, F, (s * (w + .35), 12.3), (0, 17.35), 0, .7, .3, W, high=.35)
        x = s * (w - .08)
        m.block(F, x - .27, x + .27, CP.FOOT, 9.0, 0, .55, W), m.block(F, x - .27, x + .27, 9.0, 12.5, 0, .2, W)
        m.block(F, x - .34, x + .34, 8.9, 9.15, 0, .65, W)
    sides(m, F, -w, w, 1.6, CP.FOOT, 12.6, B)
    m.block(F, -.3, .3, 17.3, 17.9, -.5, .2, W)
    m.relief(F, shapely.union_all([box(-.45, 18.2, .45, 18.6), box(-.2, 17.85, .2, 19.0)]), -.3, .1, 25, back=True)
    steps(m, F, -1.5, 1.5, 1.0, -.1, .1, .1, 1)


def pontmain_tower(m, u, v, r):
    B, W = OCHRE, CONCRETE
    for k, d in enumerate(((1, 0), (0, 1), (-1, 0), (0, -1))):
        F = Frame((u + d[0] * r, v + d[1] * r, 0), (*d, 0))
        bells = [round_top(.95, 4.9, x, 15.6, 6) for x in (-1.5, 0, 1.5)]
        for q in bells:
            louvred(m, F, q, 0, .5, BROWN, .42, 0)
            m.block(F, q.bounds[0] - .12, q.bounds[2] + .12, 15.35, 15.6, 0, .15, W)
        slits = [box(-.2, y, .2, y + 1.7) for y in (7.0, 12.0)] if k != 2 else []
        for q in slits:
            m.relief(F, q, -.35, -.33, DARK, sides=False)
            m.relief(F, q.buffer(.22, join_style="mitre").difference(q), 0, .08, W)
        wall(m, F, 0, box(-r, CP.FOOT, r, 21.4), [*bells, *slits], .5, B)
        m.relief(F, box(-r, 19.4, r, 21.4).difference(shapely.union_all(bells)), 0, .05, W)
        for x in (-r + .3, -1.15, 1.15, r - .3):
            m.block(F, x - .12, x + .12, 1.0, 15.0, 0, .06, B)
        for y, out in ((21.3, .3), (21.6, .55), (21.85, .8)):
            m.block(F, -r - out, r + out, y, y + .28, -.4, out, W)
        m.block(F, -r - .85, r + .85, 22.1, 22.2, -.4, .85, SLATE)
    CP.TW.floor(m, box(u - r - .8, v - r - .8, u + r + .8, v + r + .8), 22.0, 22.2, SLATE)
    k = 1 / math.cos(math.pi / 8)
    for i in range(8):
        a = i * math.pi / 4
        d = np.array([math.cos(a), math.sin(a), 0])
        G = Frame(np.array([u, v, 0]) + d * 2.0, d)
        q = round_top(.8, 2.0, 0, 23.0, 6)
        m.relief(G, q, -.3, -.28, DARK, sides=False)
        wall(m, G, 0, box(-2.0 * math.tan(math.pi / 8), 22.1, 2.0 * math.tan(math.pi / 8), 26.0), [q], .3, W)
    m.lathe((u, v, 0), [(2.0 * k, 25.8), (2.5 * k, 26.1), (2.5 * k, 26.4), (.12, 28.8), (.2, 29.0), (0, 29.2)], 8, SLATE, True, math.pi / 8)
    CP.cross_on(m, u, v, 29.0, 1.7)


def baptiste_grenelle(m):
    """1828, for a new quarter of workers: a wide porch of three arches, and a tower that ends in a little spire of stone."""
    F, G, T = GRENELLE, GRENELLE.moved(z=-4.5), TRAVERTINE
    arches = [round_top(3.4, 6.7, x, 1.3, 10) for x in (-4.0, 0, 4.0)]
    gap = shapely.union_all([*arches, box(-5.7, 1.3, 5.7, 6.1)])
    wall(m, F, 0, box(-10.2, CP.FOOT, 10.2, 9.0), [gap], .8)
    for x in (-4.0, 0, 4.0):
        m.relief(F, CX.arch_ring(3.4, 6.7, x, 1.3, .3), 0, .12)
    for x in (-2.0, 2.0):
        m.block(F, x - .55, x + .55, 1.3, 1.75, -.95, .15)
        CP.pillar(m, F.at([x, 1.75], -.4), .37, 4.05, STONE, "doric")
        m.block(F, x - .5, x + .5, 5.8, 6.1, -.9, .1)
    for s in (-1, 1):
        m.block(F, *sorted((s * 5.45, s * 6.5)), 5.75, 6.1, -.8, .12)
        m.block(F, *sorted((s * 9.7, s * 10.2)), CP.FOOT, 8.8, 0, .1)
        sides_ = Frame(F.at([s * 5.7, 0], -2.4) * [1, 1, 0], -F.r * s)                                  # the ends of the porch, with a door each
        q = CX.FR_door(m, sides_, 0, 1.3, 1.3, 2.9, leaf=CLAY, trim=.2, deep=.2)
        m.block(sides_, -.95, .95, 4.55, 4.8, 0, .35)
        wall(m, sides_, 0, box(-1.7, 1.2, 1.7, 8.6), [q], .2)
    for y in (2.6, 3.7, 4.8, 7.2, 8.1):                                                                # joints
        for s in (-1, 1):
            m.block(F, *sorted((s * 6.4, s * 9.7)), y, y + .05, 0, .012, DARK)
    for y, h, out in ((8.6, .3, .2), (8.9, .5, .45), (9.4, .5, .7)):
        m.block(F, -10.2 - out, 10.2 + out, y, y + h, -.6, out)
    sides(m, F, -10.2, 10.2, 4.7, CP.FOOT, 9.4)
    CP.TW.floor(m, under(F, -10.4, 10.4, -4.6, .3), 9.6, 9.92, LEAD)
    CP.TW.floor(m, under(F, -5.7, 5.7, -4.0, -.7), 8.5, 8.6, T)
    B = F.moved(z=-4.0)
    door = round_top(2.35, 4.9, 0, 1.3, 9)
    m.relief(B, door, -.4, -.38, DARK, sides=False)
    for s in (-1, 1):
        m.block(B, s * .58 - .5, s * .58 + .5, 1.35, 4.7, -.38, -.3, BROWN)
        m.block(B, s * .58 - .36, s * .58 + .36, 2.4, 4.4, -.3, -.29, GLASS)
        q = round_top(1.9, 4.2, s * 3.9, 2.1, 8)
        m.relief(B, q, -.5, -.48, T, sides=False)
        m.block(B, *sorted((s * 1.5, s * 2.95)), 4.9, 5.2, 0, .12), m.block(B, *sorted((s * 4.85, s * 5.7)), 4.9, 5.2, 0, .12)
    for a in np.linspace(0, math.pi, 7)[1:-1]:
        m.relief(B, LineString([(0, 5.0), (1.15 * math.cos(a), 5.0 + 1.15 * math.sin(a))]).buffer(.05), -.38, -.3, BROWN)
    m.block(B, -1.17, 1.17, 4.8, 5.05, -.4, -.25, BROWN)
    m.relief(B, CX.arch_ring(2.35, 4.9, 0, 1.3, .35), 0, .1)
    wall(m, B, 0, box(-5.7, 1.2, 5.7, 8.6), [door, *[round_top(1.9, 4.2, s * 3.9, 2.1, 8) for s in (-1, 1)]], .5, T)
    CP.TW.floor(m, under(F, -5.7, 5.7, -4.0, 0), .9, 1.3, STONE)
    steps(m, F, -6.6, 6.6, 2.7, .0, 0, 1.3, 8)
    w = 6.3                                                                                           # the front of the nave above it, in white plaster
    niche = round_top(1.3, 2.6, 0, 9.2, 7)
    m.relief(G, niche, -.5, -.48, T, sides=False)
    wall(m, G, 0, box(-w, 8.8, w, 13.9), [niche], .6, T)
    sides(m, G, -w, w, 3.0, 8.8, 14.4)
    m.block(G, -w - .1, w + .1, 13.4, 13.7, -.3, .1)
    m.ledge(G, -w, w, 13.7, .4, 0, .4)
    CP.hood(m, G, 0, 14.1, w + .5, 2.6, .3, crest=False, thick=.9)
    station_clock(m, 0, 15.1, .14, .52, G)
    m.relief(G, disc(0, 15.1, .72, 9).difference(disc(0, 15.1, .55, 9)), 0, .16)
    CX.cross_of_stone(m, G, 0, 16.6, .9, .0)
    H = G.moved(z=-1.0)                                                                               # steps climb behind the pediment to the tower
    for i in range(4):
        x = 5.0 - i * .9
        m.block(H, -x, x, 14.6 + i * .55, 15.2 + i * .55, -4.0, 0)
        FR.slab(m, under(H, -x, x, -4.0, 0), 15.2 + i * .55, STONE)
    u, v, top = -27.2, .1, 25.6
    for k, d in enumerate(((1, 0), (0, 1), (-1, 0), (0, -1))):
        A = Frame((u + d[0] * 2.5, v + d[1] * 2.5, 0), (*d, 0))
        m.relief(A, box(-2.5, 14.0, 2.5, 18.6), -.3, 0)
        for x in np.arange(-2.3, 2.4, .46):                                                            # brackets under the walk around the bells
            m.block(A, x - .13, x + .13, 18.0, 18.7, 0, .32)
        m.block(A, -2.9, 2.9, 18.6, 19.5, -.3, .4), m.block(A, -3.0, 3.0, 19.4, 19.6, -.4, .5)
        P = Frame((u + d[0] * 1.95, v + d[1] * 1.95, 0), (*d, 0))
        q = [round_top(.95, 3.6, x, 20.5, 6) for x in (-.6, .6)]
        for h in q:
            louvred(m, P, h, 0, .5, LEAD, .55, 0)
        m.block(P, -1.15, 1.15, 20.2, 20.5, 0, .15)
        for x in (-1.15, 0, 1.15):
            Q.column(m, P.at([x, 20.5], .05), .11, 2.7)
        wall(m, P, 0, box(-1.95, 19.4, 1.95, top), q, .5)
        teeth(m, P, (-1.9, 25.55), (1.9, 25.55), .42, .2, .3)
        m.block(P, -2.25, 2.25, 25.5, 25.9, -.3, .3)
        for x in (-1.9, -.65, .65, 1.9):
            m.block(P, x - .3, x + .3, 25.9, 26.4, -.2, .3)
        a = math.pi / 4 + k * math.pi / 2                                                             # buttresses on the corners
        n = np.array([math.cos(a), math.sin(a), 0])
        E = Frame(np.array([u, v, 0]) + n * 2.6, n)
        m.block(E, -.42, .42, 19.4, 23.4, -.4, .75), m.block(E, -.36, .36, 23.4, 25.2, -.4, .4)
        plane(m, E.at(np.array([(-.42, 23.4), (.42, 23.4), (.42, 24.0), (-.42, 24.0)]), np.array([.75, .75, .3, .3])), STONE)
    CP.TW.floor(m, box(u - 2.9, v - 2.9, u + 2.9, v + 2.9), 19.4, 19.55, STONE)
    CP.TW.floor(m, box(u - 2.1, v - 2.1, u + 2.1, v + 2.1), 25.7, 25.9, STONE)
    prof = [(1.95, 25.9), (1.7, 26.5), (1.5, 27.6), (1.58, 27.65), (1.55, 27.8), (1.28, 29.2), (1.36, 29.25), (1.32, 29.4), (1.05, 31.0), (1.12, 31.05), (1.08, 31.2), (.78, 33.2), (1.0, 33.4), (1.0, 33.7), (.75, 33.8), (.75, 34.2), (0, 35.2)]
    m.lathe((u, v, 0), prof, 8, STONE, True, math.pi / 8)
    for k in range(4):
        a = k * math.pi / 2
        E = Frame((u + math.cos(a) * 1.42, v + math.sin(a) * 1.42, 0), (math.cos(a), math.sin(a), 0))
        m.relief(E, shapely.union_all([box(-.28, 28.25, .28, 28.45), box(-.1, 28.05, .1, 28.65)]), -.1, .06, DARK)
    CX.cross_of_stone(m, Frame((u, v, 0), (1, 0, 0)), 0, 35.0, 1.3, -.08)


def georges(m):
    """1873 by Douillard: the tower stands in the middle of the front, over the door with the saint and his dragon."""
    F, r = GEORGES, 2.55
    door = Q.lunette(m, F, 0, 2.35, .35, 4.2, 0, STONE, .35, CLAY, None, .8)
    figures.put(m, F, "ride_jeanne_sword", -.1, 4.68, -.42, .98, turn=75, version="light")
    m.buds(F.at([[.55, 4.75], [.8, 4.8], [.3, 4.72]], -.3), (.25, .15, .14))
    ringed = CX.arch_ring(2.35, 5.9, 0, .0, .9, .35)
    m.relief(F, ringed, 0, .3)
    m.relief(F, CX.arch_ring(2.35, 5.9, 0, .0, 1.15, .95), 0, .42)
    slits = []
    for s in (-1, 1):
        Q.column(m, F.at([s * 1.42, .9], .28), .14, 3.6)
        m.block(F, *sorted((s * 1.18, s * 2.6)), CP.FOOT, .95, 0, .6)
        m.block(F, *sorted((s * 1.65, s * 2.6)), .95, 6.45, 0, .42)
        m.block(F, *sorted((s * 1.55, s * 2.68)), 4.55, 4.75, 0, .5)
        m.block(F, *sorted((s * 1.8, s * 2.75)), 6.4, 6.65, 0, .52)
        m.block(F, *sorted((s * 1.85, s * 2.6)), 6.6, 10.6, 0, .25)
        m.block(F, *sorted((s * 1.75, s * 2.7)), 10.2, 11.1, 0, .4)
        x = s * 3.85
        q = pane(m, F, round_top(.42, 2.4, x, 2.6, 5), 0, .3, 0, n=1, high=.5)
        m.relief(F, CX.arch_ring(.42, 2.4, x, 2.6, .5, .28), 0, .2)
        slits.append(q)
        Q.coping(m, F, (s * 2.1, 6.5), (0, 8.7), 0, .1, .55, high=.3)
    m.relief(F, Polygon([(-2.3, 6.4), (2.3, 6.4), (0, 8.7)]), 0, .3)
    for a in (90, 210, 330):                                                                          # a trefoil in the gable
        m.relief(F, disc(.2 * math.cos(math.radians(a)), 7.35 + .2 * math.sin(math.radians(a)), .24, 5).difference(disc(.2 * math.cos(math.radians(a)), 7.35 + .2 * math.sin(math.radians(a)), .16, 5)), .3, .36)
    CX.cross_of_stone(m, F, 0, 8.7, 1.3, .1)
    m.block(F, -4.7, 4.7, 10.85, 11.1, 0, .22), m.block(F, -4.7, 4.7, CP.FOOT, .9, 0, .2)
    steps(m, F, -1.25, 1.25, .8, .0, 0, .35, 2)
    front_ = Polygon([(-4.7, CP.FOOT), (4.7, CP.FOOT), (4.7, 16.0), (0, 18.8), (-4.7, 16.0)])
    wall(m, F, 0, front_, [door, *slits, box(-r, 12, r, 30)], .6)
    for s in (-1, 1):
        Q.coping(m, F, (s * 5.0, 15.9), (s * r, 17.4), 0, .8, .3)
        x0, x1 = s * 4.7, s * (9.1 if s < 0 else 9.7)
        c = (x0 + x1) / 2
        eye = disc(c, 7.0, .55, 8)
        m.relief(F, eye, -.35, -.33, GLASS, sides=False)
        m.relief(F, disc(c, 7.0, .95, 9).difference(eye), 0, .16)
        q = pane(m, F, round_top(.8, 2.6, c, 2.5, 6), 0, .35, 0, n=2, high=.6)
        m.relief(F, CX.arch_ring(.8, 2.6, c, 2.5, .55, .3), 0, .22)
        m.block(F, c - .75, c + .75, 2.2, 2.5, 0, .2)
        wall(m, F, 0, Polygon([(x0, CP.FOOT), (x1, CP.FOOT), (x1, 8.3), (x0, 11.6)]).buffer(0), [eye, q], .6)
        Q.coping(m, F, (x1 + s * .2, 8.2), (x0, 11.6), 0, .8, .35)
        teeth(m, F, (x1, 8.35), (x0, 11.5), .5, .22, .22)
        m.block(F, *sorted((x1 - s * .8, x1)), CP.FOOT, 8.0, 0, .25)
        m.block(F, *sorted((x0, x1)), CP.FOOT, .9, 0, .2)
        sides(m, F, *sorted((x0, x1)), 1.8, CP.FOOT, 8.3)
        plane(m, F.at(np.array([(x1, 8.3), (x1, 8.3), (x0, 11.6), (x0, 11.6)]), np.array([-.6, -2.3, -2.3, -.6])), SLATE)
    u, v = F.at([0, 0], -r)[:2]
    for k, d in enumerate(((1, 0), (0, 1), (-1, 0), (0, -1))):
        T = Frame((u + d[0] * r, v + d[1] * r, 0), (*d, 0))
        q = [round_top(.85, 2.9, x, 19.2, 6) for x in (-.55, .55)]
        for h in q:
            louvred(m, T, h, 0, .5, LEAD, .5, 0)
        m.relief(T, round_top(2.4, 4.0, 0, 19.2, 8).difference(round_top(1.95, 3.75, 0, 19.2, 8)), 0, .16)
        Q.column(m, T.at([0, 19.2], .0), .14, 2.3)
        m.block(T, -1.35, 1.35, 18.85, 19.2, 0, .3)
        wall(m, T, 0, box(-r, 11.0 if k == 0 else 14.0, r, 24.4), q, .5)
        for s in (-1, 1):
            m.block(T, s * (r - .3) - .3, s * (r - .3) + .3, 11.0 if k == 0 else 14.0, 23.6, 0, .2)
        m.ledge(T, -r, r, 17.9, .4, 0, .3)
        teeth(m, T, (-r, 24.0), (r, 24.0), .5, .24, .35)
        m.block(T, -r - .4, r + .4, 24.0, 24.45, -.4, .45)
        D = Frame((u + d[0] * 1.45, v + d[1] * 1.45, 0), (*d, 0))
        m.relief(D, box(-.2, 27.2, .2, 27.8), 0, .3, DARK, back=True)
        m.relief(D, Polygon([(-.35, 27.8), (.35, 27.8), (0, 28.3)]), -.4, .42, SLATE, back=True)
    k = math.sqrt(2)
    m.lathe((u, v, 0), [((r + .6) * k, 24.45), (r * .8 * k, 25.7), (r * .52 * k, 28.0), (.1, 32.2)], 4, SLATE, True, math.pi / 4)
    m.lathe((u, v, 32.0), [(.16, 0), (.2, .2), (.05, .5), (.04, 3.8)], 6, IRON)
    m.block(Frame((u, v, 0), (1, 0, 0)), -.6, .6, 34.7, 34.8, -.04, .04, IRON)


def fatima(m):
    """Billard, 1950 to 1954, on the old fortifications: rough stone laid in courses over concrete, with a bell tower that is seen from afar."""
    F, R, T = FATIMA, ROCK, TRAVERTINE
    big = Polygon([(-2.2, .9), (2.2, .9), (2.2, 12.2), *((2.2 * math.cos(a), 12.2 + 1.3 * math.sin(a)) for a in np.linspace(0, math.pi, 11)[1:-1]), (-2.2, 12.2)])
    holes = [big]
    for s in (-1, 1):
        for i in range(8):
            q = box(s * 3.35 - .24, 3.9 + i * .92, s * 3.35 + .24, 4.4 + i * .92)
            holes.append(q)
        gate = round_top(1.0, 2.4, s * 3.5, .9, 7)
        m.relief(F, gate, -.7, -.68, WOOD, sides=False)
        holes.append(gate)
        for x in (-.42, 0, .42):
            holes.append(box(s * 5.9 + x - .13, 1.9, s * 5.9 + x + .13, 3.1))
        for y in (16.8, 17.9):
            holes.append(box(s * .52 - .3, y, s * .52 + .3, y + .6))
    for q in holes:
        if q.area < 1.0:
            m.relief(F, q, -.35, -.33, DARK, sides=False)
    outline = Polygon([(-11.1, CP.FOOT), (8.3, CP.FOOT), (8.3, 13.0), (0, 20.9), (-9.6, 11.8), (-11.1, 11.8)])
    wall(m, F, 0, outline, holes, .7, R)
    fan = shapely.union_all([LineString([(2.2 * math.cos(a), 12.2 + 1.3 * math.sin(a)), (3.3 * math.cos(a), 12.2 + 2.5 * math.sin(a))]).buffer(.09, cap_style="flat") for a in np.linspace(.05, math.pi - .05, 17)])
    m.relief(F, fan, 0, .08, R)                                                                        # stones on edge around the arch
    for y in np.arange(1.5, 20, 1.15):                                                                 # some courses stand out
        q = box(-11.1, y, 8.3, y + .12).intersection(outline.buffer(-.1)).difference(shapely.union_all([h.buffer(.05) for h in holes]).union(fan))
        for g in shapely.get_parts(q):
            if g.area > .02:
                m.relief(F, g, 0, .06, R)
    m.relief(F, Polygon([(8.5, 12.85), (0, 20.95), (-9.8, 11.75), (-9.8, 12.05), (0, 21.3), (8.5, 13.2)]), -3.6, .15, TILE, back=True)
    m.relief(F, big, -2.6, -.7, R, front=False)
    B = F.moved(z=-2.6)
    slits = [box(x - .22, 4.9, x + .22, 12.4) for x in (-1.6, -.8, 0, .8, 1.6)]
    for q in slits:
        m.relief(B, q, -.4, -.38, GLASS, sides=False)
        for y in np.arange(5.6, 12.4, .7):
            m.block(B, q.bounds[0], q.bounds[2], y - .03, y + .03, -.38, -.3, IRON)
    door = box(-1.5, .9, 1.5, 3.9)
    m.relief(B, door, -.4, -.38, BROWN, sides=False)
    for x in (-.75, 0, .75):
        m.block(B, x - .03, x + .03, .9, 3.9, -.38, -.3, DARK)
    m.relief(B, box(-1.8, .9, 1.8, 4.2).difference(door), 0, .2, T)
    wall(m, B, 0, big, [*slits, door], .4, R)
    CP.TW.floor(m, under(F, -2.2, 2.2, -2.6, .05), .7, .9, STONE)
    steps(m, F, -5.2, 5.2, 2.4, .0, 0, .9, 6)
    sides(m, F, -11.1, 8.3, 3.4, CP.FOOT, 11.8, R)
    u, v = -22.9, -10.1                                                                               # the pier on the right corner, with an open lantern
    for d in ((1, 0), (0, 1), (-1, 0), (0, -1)):
        P = Frame((u + d[0] * 1.75, v + d[1] * 1.75, 0), (*d, 0))
        m.relief(P, box(-1.75, CP.FOOT, 1.75, 14.4), -.4, 0, R)
        for x in (-1.1, 0, 1.1):
            m.block(P, x - .3, x + .3, CP.FOOT, 13.6 + (.5 if x == 0 else 0), 0, .22, R)
        L = Frame((u + d[0] * .95, v + d[1] * .95, 0), (*d, 0))
        q = round_top(.6, 1.3, 0, 14.9, 5)
        m.relief(L, q, -.3, -.28, DARK, sides=False)
        wall(m, L, 0, box(-.95, 14.4, .95, 16.4), [q], .3, R)
    CP.TW.floor(m, box(u - 1.75, v - 1.75, u + 1.75, v + 1.75), 14.2, 14.4, R)
    m.lathe((u, v, 0), [(1.55, 16.3), (1.55, 16.7), (1.2, 16.7), (1.2, 17.1), (.8, 17.1), (.8, 17.5), (.35, 17.5), (.3, 17.9), (.1, 18.2)], 4, R, True, math.pi / 4)
    m.buds([(u, v, 18.6)], (.3, .3, .3), GOLD)
    c = Point(-18.2, -16.8)                              # the baptistery
    for i in range(10):
        a = (i + .5) * math.pi / 5
        d = np.array([math.cos(a), math.sin(a), 0])
        P = Frame(np.array([c.x, c.y, 0]) + d * 2.6, d)
        h = 2.6 * math.tan(math.pi / 10)
        q = [box(x - .17, 1.4, x + .17, 4.2) for x in (-.28, .28)] if i % 2 == 0 else []
        for k in q:
            m.relief(P, k, -.3, -.28, GLASS, sides=False)
        wall(m, P, 0, box(-h, CP.FOOT, h, 5.0), q, .3, R)
    m.lathe((c.x, c.y, 0), [(2.7, 4.95), (3.2, 5.0), (3.2, 5.2), (.15, 7.6), (.1, 8.4)], 10, VERDIGRIS, True)
    CP.cross_on(m, c.x, c.y, 8.2, .9)
    W = Frame((-19.8, -13.2, 0), (-1, 0, 0))
    m.block(W, -2.4, 2.4, CP.FOOT, 3.4, -.7, 0, R)


def fatima_tower(m, u, v, r):
    """A square with its corners pushed out like the points of a star, and long ribs in the hollows between them."""
    R = ROCK
    pts = []
    for i in range(4):
        a = math.pi / 4 + i * math.pi / 2
        n, t = np.array([math.cos(a), math.sin(a)]), np.array([-math.sin(a), math.cos(a)])
        tip, back = n * 3.55, n * 2.05
        pts += [back - t * .85, tip - t * .85, tip + t * .85, back + t * .85]
    shape = Polygon([(u + p[0], v + p[1]) for p in pts]).buffer(0)
    top = 38.6
    c = np.array(shape.exterior.coords)[::-1] if not shape.exterior.is_ccw else np.array(shape.exterior.coords)
    for a, b in zip(c[:-1], c[1:]):
        G, l = CP.between(a, b)
        m.relief(G, box(0, CP.FOOT, l, top), -.3, 0, R)
        if l > 1.4:
            for y in np.arange(1.2, top, 1.2):                                                        # the courses
                m.block(G, 0, l, y, y + .1, -.05, .05, R)
    CP.TW.floor(m, shape, top - .2, top, R)
    for i in range(4):                                                                                # ribs and slits between the points
        a = i * math.pi / 2
        d = np.array([math.cos(a), math.sin(a), 0])
        G = Frame(np.array([u, v, 0]) + d * 2.0, d)
        m.block(G, -.95, .95, CP.FOOT, 39.6, -1.0, .1, R)
        for x in (-.7, 0, .7):
            m.block(G, x - .13, x + .13, CP.FOOT, 39.4, .1, .35, R)
        for x in (-.35, .35):
            m.block(G, x - .14, x + .14, 26.0, 38.2, .1, .13, DARK)
            for y in np.arange(26.4, 38, .9):
                m.block(G, x - .14, x + .14, y, y + .3, .13, .2, R)
    m.lathe((u, v, 0), [(2.25, 38.4), (2.25, 40.2), (1.8, 40.4), (1.8, 41.0), (0, 41.0)], 8, R, True, math.pi / 8)
    for a in np.arange(4) * math.pi / 2:
        G = Frame((u + math.cos(a) * .3, v + math.sin(a) * .3, 0), (math.cos(a), math.sin(a), 0))
        m.block(G, -.3, .3, 41.0, 42.4, -.3, .3, TRAVERTINE)
    CX.cross_of_stone(m, Frame((u, v, 0), (-1, 0, 0)), 0, 42.2, 5.0, -.12, TRAVERTINE)


def honore_nouvelle(m):
    """1896, with a frame of iron by Eiffel's pupils inside; buff brick striped with white stone, saints of ceramic, three bells in the gable."""
    F, B, W = HONORE, OCHRE, TRAVERTINE
    Y = lambda y: 1.2 + y * .94
    X = (-7.7, -3.42, 0, 3.42, 7.7)
    holes = []
    for x in X:
        h = Y(4.05) - Y(0)
        q = round_top(1.75, h, x, Y(0), 8)
        m.relief(F, q, -.5, -.48, DARK, sides=False)
        m.block(F, x - .88, x + .88, Y(3.05), Y(3.2), -.48, -.38, CLAY)
        for e in (-.86, -.03, .8):
            m.block(F, x + e, x + e + .07, Y(0), Y(3.1), -.48, -.38, CLAY)
        for a in np.linspace(0, math.pi, 5)[1:-1]:
            m.relief(F, LineString([(x, Y(3.15)), (x + .85 * math.cos(a), Y(3.15) + .82 * math.sin(a))]).buffer(.04), -.48, -.38, CLAY)
        ring(m, F, q, .5, .08, finish=B)
        m.relief(F, q.buffer(.56, quad_segs=3).difference(q.buffer(.5, quad_segs=3)).intersection(box(x - 3, q.bounds[3] - .88, x + 3, 99)), 0, .13, W)
        holes.append(q)
    wins = [pane(m, F, round_top(1.5, Y(12.5) - Y(8.9), x, Y(8.9), 8), 0, .4, 0, n=3, high=.7) for x in (-3.42, 3.42)] + [pane(m, F, round_top(1.5, Y(13.8) - Y(8.9), 0, Y(8.9), 8), 0, .4, 0, n=3, high=.7)]
    for q in wins:
        ring(m, F, q, .45, .08, finish=W)
        m.block(F, q.bounds[0] - .3, q.bounds[2] + .3, q.bounds[1] - .22, q.bounds[1], 0, .2, W)
    holes += wins
    p = 5.2
    bells = [round_top(.95, 2.0 + (.5 if x == 0 else 0), x, Y(15.8), 6) for x in (-1.3, 0, 1.3)]
    shape = Polygon([(-10.4, CP.FOOT), (10.4, CP.FOOT), (10.4, Y(8.7)), (p, Y(8.7)), (p, Y(13.0)), (2.1, Y(14.9)), (2.1, Y(18.3)), (0, Y(19.4)), (-2.1, Y(18.3)), (-2.1, Y(14.9)), (-p, Y(13.0)), (-p, Y(8.7)), (-10.4, Y(8.7))])
    wall(m, F, 0, shape, [*holes, *bells], .7, B)
    m.relief(F.moved(z=-.7), shape.intersection(box(-p, Y(8.5), p, 40)).difference(shapely.union_all(bells)), -.1, 0, B, front=False, back=True)
    for q in bells:
        x = (q.bounds[0] + q.bounds[2]) / 2
        bell(m, F.at([x, q.bounds[3] - .35], -.35), .3)
        m.block(F, x - .48, x + .48, q.bounds[3] - .5, q.bounds[3] - .4, -.4, -.3, WOOD)
        ring(m, F, q, .22, .08, finish=W)
    stripes = [box(-13.4, y, 13.4, y + .13) for y in np.arange(Y(.9), Y(4.7), .55)] + [box(-10.4, y, 10.4, y + .13) for y in np.arange(Y(9.6), Y(14.6), .55)]
    clear = shapely.union_all([*[q.buffer(.58, quad_segs=3) for q in holes], *[box(s * x - .35, 0, s * x + .35, 40) for x in (1.65, 5.1, 10.2) for s in (-1, 1)]])
    for q in stripes:
        for g in shapely.get_parts(q.intersection(shape.buffer(-.15)).difference(clear)):
            if g.area > .02:
                m.relief(F, g, 0, .025, W)
    for s in (-1, 1):                                                                                 # the piers
        for x, top in ((1.65, Y(15.3)), (p, Y(13.2)), (10.2, Y(8.9))):
            m.block(F, s * x - .32, s * x + .32, CP.FOOT, top - .3, 0, .3, B)
            m.block(F, s * x - .36, s * x + .36, CP.FOOT, Y(.45), 0, .4, W)
            for y in (Y(6.0), Y(8.4)):
                if y < top - .6:
                    m.block(F, s * x - .36, s * x + .36, y, y + .55, 0, .36, W)
            m.block(F, s * x - .42, s * x + .42, top - .35, top, -.5, .42, W)
        CP.urn(m, F.at([s * 10.2, Y(8.9)], .0), 1.0)
        Q.coping(m, F, (s * (p + .3), Y(12.95)), (s * 2.0, Y(14.95)), 0, .8, .3, W, high=.35)
        Q.coping(m, F, (s * 2.45, Y(18.15)), (0, Y(19.4)), 0, .8, .3, W, high=.35)
        a, b = sorted((s * 10.4, s * 13.5))                                                            # the low wings
        q = pane(m, F, round_top(.6, 1.35, s * 11.9, Y(2.4), 5), 0, .3, .12, W, n=1)
        wall(m, F, 0, Polygon([(s * 10.4, CP.FOOT), (s * 13.5, CP.FOOT), (s * 13.5, Y(5.0)), (s * 10.4, Y(7.0))]).buffer(0), [q], .5, B)
        Q.coping(m, F, (s * 13.7, Y(4.9)), (s * 10.4, Y(7.0)), 0, .7, .3, W, high=.35)
        sides(m, F, a, b, 1.2, CP.FOOT, Y(5.0), B)
        sides(m, F, *sorted((s * p, s * 10.4)), 1.2, Y(5), Y(8.7), B)
        for y in np.arange(Y(.9), Y(4.5), .55):
            for g in shapely.get_parts(box(a + .1, y, b - .1, y + .13).difference(q.buffer(.15))):
                m.relief(F, g, 0, .025, W)
    m.block(F, -13.5, 13.5, CP.FOOT, Y(.4), 0, .12, W)
    m.block(F, -10.4, 10.4, Y(4.8), Y(5.0), 0, .16, W)
    m.block(F, -10.4, 10.4, Y(8.45), Y(8.7), 0, .25, W)
    for i, x in enumerate(X):
        w = 1.35 if abs(x) < 5 else 1.7
        m.block(F, x - w, x + w, Y(5.25), Y(6.0), 0, .08, W)
        if abs(x) > 5:
            m.relief(F, shapely.union_all([box(x - .3, Y(5.55), x + .3, Y(5.7)), box(x - .08, Y(5.35), x + .08, Y(5.9))]), .08, .11, CLAY)
            for e in (-1, 1):
                m.buds(F.at([[x + e * k, Y(5.62) + .06 * (-1) ** j] for j, k in enumerate((.6, .85, 1.1, 1.35))], .09), (.14, .03, .09), GREEN)
        else:
            m.block(F, x - 1.1, x + 1.1, Y(5.6), Y(5.66), .08, .1, BROWN)
        for j, e in enumerate((-1.0, 0, 1.0)):                                                         # three saints of ceramic each
            q = round_top(.72, 1.85, x + e, Y(6.2), 5)
            m.relief(F, q, .0, .03, W)
            m.relief(F, q.buffer(.1, quad_segs=2).difference(q), 0, .12, W)
            figures.put(m, F, figures.one("church", i * 3 + j), x + e, Y(6.2), .14, 1.6, (AZURE, CLAY, W, BROWN)[(i * 3 + j) % 4], version="light")
    CX.cross_of_stone(m, F, 0, Y(19.4), .9, -.2, W)
    steps(m, F, -13.8, 13.8, 6.0, 3.4, 0, 1.2, 8)
    CP.TW.floor(m, under(F, -13.8, 13.8, -.3, 3.5), 1.0, 1.2, W)


def denys_sacrement(m):
    """Godde, 1835: four Ionic columns on Rue de Turenne, and Feuchère's Faith, Hope and Charity above them."""
    F = DENYS
    deep, floor, y0, y1 = 8.4, .95, 10.5, 12.5
    row(m, F, (-5.85, -1.95, 1.95, 5.85), CP.FOOT, floor, y0, .58, -.75, order="ionic")
    CP.beam_on(m, F, -6.6, 6.6, y0, y1, 0, kind="plain", z_back=-1.5)
    for s in (-1, 1):                                                                                 # the beam goes back to the wall, and the pillars there
        G = Frame(F.at([s * 6.6, 0], -deep / 2) * [1, 1, 0], F.r * s)
        m.block(G, -deep / 2, deep / 2, y0, y1, -1.4, 0)
        m.ledge(G, -deep / 2, deep / 2, y1 - .35, .4, 0, .5)
        I = Frame(F.at([s * 4.95, 0], -deep / 2) * [1, 1, 0], -F.r * s)
        m.relief(I, box(-deep / 2, .8, deep / 2, y0 + .1), -.4, 0)
        m.block(F, *sorted((s * 4.95, s * 5.6)), .9, y0, -2.9, -2.2)
    CP.hood(m, F, 0, y1, 7.15, 4.6, .35, crest=False, thick=1.0)
    teeth(m, F, (-6.7, y1 + .42), (-.4, 16.75), .55, .2, .3), teeth(m, F, (6.7, y1 + .42), (.4, 16.75), .55, .2, .3)
    tent(m, F.at([0, 0], -deep)[:2], F.at([0, 0], .4)[:2], 7.2, y1 + .08, 17.2, LEAD)
    figures.put(m, F, "seated_raise", 0, y1 + .35, .5, 3.3, version="light")
    figures.put(m, F, "seated_gown", -1.75, y1 + .3, .5, 2.3, turn=-35, version="light"), figures.put(m, F, "seated_gown", 1.75, y1 + .3, .5, 2.3, turn=35, version="light")
    figures.put(m, F, "river", -3.7, y1 + .35, .5, 1.3, version="light"), figures.put(m, F, "river_woman", 3.7, y1 + .35, .5, 1.3, version="light", flip=True)
    CX.cross_of_stone(m, F, 0, 17.4, 1.8, -.2)
    B = F.moved(z=-deep + .1)
    door = CX.FR_door(m, B, 0, 2.2, floor, 5.2, leaf=CLAY, trim=.35, deep=.4)
    lun = round_top(2.6, 2.4, 0, 7.4, 8)
    m.relief(B, lun, -.2, -.18, sides=False)
    ring(m, B, lun, .2, .1, above=7.4)
    dial(m, B, 0, 8.5, .75, -.18)
    niches = [round_top(1.1, 2.6, s * 3.3, 6.6, 6) for s in (-1, 1)]
    for s, q in zip((-1, 1), niches):
        m.relief(B, q, -.4, -.38, sides=False)
        m.saint(B, s * 3.3, 6.62, -.12, 2.1, 7 + s)
    m.block(B, -1.7, 1.7, 6.5, 6.8, 0, .35)
    wall(m, B, 0, box(-4.95, .8, 4.95, y0 + .1), [door, lun, *niches], .4)
    CP.TW.floor(m, under(F, -4.95, 4.95, -deep, -1.4), y0, y0 + .1, STONE)
    steps(m, F, -6.7, 6.7, 1.5, .0, 0, floor, 5)
    CP.TW.floor(m, under(F, -6.7, 6.7, -deep, 0), .5, floor, STONE)
    W = F.moved(z=-2.45)
    for s in (-1, 1):
        a, b = sorted((s * 4.95, s * 12.95))
        q = box(s * 9.0 - .65, 4.55, s * 9.0 + .65, 7.3)
        m.relief(W, q, -.7, -.68, sides=False)
        m.saint(W, s * 9.0, 4.6, -.3, 2.45, 12 + s)
        wall(m, W, 0, box(a, CP.FOOT, b, 12.1), [q], .7)
        for y in np.arange(.9, 3.9, .55):                                                              # large stones with open joints
            for k, x in enumerate(np.arange(a, b, 1.3)):
                x_ = x + (.65 if int(round(y / .55)) % 2 else 0)
                m.block(W, max(a, x_ - .65) + .03, min(b, x_ + .65) - .03, y, y + .5, 0, .07)
        m.block(W, a, b, CP.FOOT, .85, 0, .16)
        m.ledge(W, a, b, 4.1, .35, 0, .2)
        m.ledge(W, a, b, 10.3, .55, 0, .5)
        m.block(W, a, b, 11.95, 12.15, -.4, .08)
        sides(m, W, a, b, 1.4, CP.FOOT, 12.1)
        CP.LV.flat(m, under(W, a, b, -1.4, 0), 11.9)


def bonne_nouvelle(m):
    """Godde, 1830: two Doric columns between square pillars, in the middle of a plain front."""
    F = NOUVELLE
    P, y0, y1 = F.moved(z=.2), 9.3, 11.6
    row(m, P, (-1.45, 1.45), CP.FOOT, .85, y0, .58, -.75, order="doric")
    for s in (-1, 1):
        m.block(P, *sorted((s * 3.95, s * 5.3)), CP.FOOT, y0, -1.4, 0)
        m.block(P, *sorted((s * 3.85, s * 5.4)), y0 - .45, y0 - .1, -1.5, .1)
        I = Frame(P.at([s * 3.95, 0], -1.2) * [1, 1, 0], -P.r * s)
        m.relief(I, box(-1.2, .5, 1.2, y0), -.3, 0)
        a, b = sorted((s * 5.3, s * 12.75))
        m.relief(F, box(a, CP.FOOT, b, 11.0), -.5, 0)
        for y in np.arange(.75, 4.4, .55):
            for x in np.arange(a, b, 1.4):
                x_ = x + (.7 if int(round(y / .55)) % 2 else 0)
                m.block(F, max(a, x_ - .7) + .03, min(b, x_ + .7) - .03, y, y + .5, 0, .06)
        m.block(F, a, b, CP.FOOT, .7, 0, .14)
        m.ledge(F, a, b, 4.6, .4, 0, .22)
        m.ledge(F, a, b, 10.45, .6, 0, .5)
        sides(m, F, a, b, 2.4, CP.FOOT, 11.0)
        CP.LV.flat(m, under(F, a, b, -2.6, 0), 10.95)
    CP.beam_on(m, P, -5.4, 5.4, y0, y1, 0, kind="triglyphs", z_back=-1.5)
    CP.hood(m, P, 0, y1, 6.0, 4.2, .4, crest=False, thick=1.2)
    tent(m, P.at([0, 0], -4.5)[:2], P.at([0, 0], .4)[:2], 6.0, y1 + .05, 15.8, LEAD)
    teeth(m, P, (-5.6, y1 + .4), (-.4, 15.3), .5, .18, .35), teeth(m, P, (5.6, y1 + .4), (.4, 15.3), .5, .18, .35)
    sides(m, P, -5.4, 5.4, 2.4, y0, y1)
    B = P.moved(z=-2.35)
    door = CX.FR_door(m, B, 0, 2.0, .85, 4.5, leaf=DARK, trim=.35, deep=.3)
    for x in np.arange(-.8, .9, .2):                                                                   # an iron gate before the door
        m.block(B, x - .02, x + .02, .9, 4.3, -.12, -.06, IRON)
    m.relief(B, disc(0, 3.6, .55, 7).difference(disc(0, 3.6, .48, 7)), -.12, -.06, IRON)
    m.block(B, -1.55, 1.55, 5.7, 6.0, 0, .3)
    wall(m, B, 0, box(-3.95, .5, 3.95, y0), [door], .35)
    CP.TW.floor(m, under(P, -3.95, 3.95, -2.4, -1.4), y0 - .1, y0, STONE)
    CP.TW.floor(m, under(P, -3.95, 3.95, -2.4, 0), .5, .85, STONE)
    steps(m, P, -3.9, 3.9, 1.2, .0, 0, .85, 5)
    S = Frame((-16.4, -12.5, 0), (0, -1, 0))                                                          # a side door in the street
    m.relief(S, box(-.75, .3, .75, 3.6), 0, .18, CLAY)
    m.relief(S, box(-.95, .3, .95, 3.8).difference(box(-.75, .2, .75, 3.6)), 0, .24)


def nouvelle_tower(m, u, v, r):
    """The tower beside the choir, older than the church: a bell storey under curved cornices, a small dome of lead."""
    for k, d in enumerate(((1, 0), (0, 1), (-1, 0), (0, -1))):
        F = Frame((u + d[0] * r, v + d[1] * r, 0), (*d, 0))
        eyes = [box(x - .25, y, x + .25, y + .75) for x, y in ((-1.2, 8.2), (1.2, 8.2), (0, 12.2))]
        for q in eyes:
            m.relief(F, q, -.35, -.33, DARK, sides=False)
        wall(m, F, 0, box(-r, CP.FOOT, r, 14.6), eyes, .4)
        m.ledge(F, -r, r, 14.3, .5, 0, .35)
        G = F.moved(z=-.15)
        q = louvred(m, G, round_top(1.9, 5.3, 0, 16.0, 8), 0, .6, LEAD, .55, .28)
        w = r - .15
        top = Polygon([(-w, 14.7), (w, 14.7), (w, 21.6), *((w * .8 * math.cos(a), 21.6 + 1.0 * math.sin(a)) for a in np.linspace(0, math.pi, 11)), (-w, 21.6)]).buffer(0)
        wall(m, G, 0, top, [q], .6)
        for s in (-1, 1):
            m.block(G, s * (w - .42) - .3, s * (w - .42) + .3, 14.8, 21.5, 0, .12)
            m.block(G, *sorted((s * w * .75, s * (w + .4))), 21.4, 21.8, -.3, .45)
        m.relief(G, LineString([(w * .82 * math.cos(a), 21.65 + 1.1 * math.sin(a)) for a in np.linspace(0, math.pi, 11)]).buffer(.18, cap_style="flat"), -.2, .5)
    k = math.sqrt(2)
    m.lathe((u, v, 0), [(r * .98 * k, 21.7), (r * .9 * k, 22.4), (r * .66 * k, 23.6), (r * .42 * k, 24.3), (r * .36 * k, 24.6)], 4, LEAD, True, math.pi / 4)
    m.lathe((u, v, 0), [(.95, 24.4), (.95, 24.8), (.8, 24.85)], 8, STONE, True)
    for a in np.arange(8) * math.pi / 4:
        m.lathe((u + .7 * math.cos(a), v + .7 * math.sin(a), 0), [(.11, 24.8), (.11, 26.4)], 5)
    m.lathe((u, v, 0), [(.95, 26.4), (.95, 26.65), (.7, 26.9), (.25, 27.6), (.12, 28.1), (.18, 28.3), (0, 28.5)], 8, LEAD)
    CP.cross_on(m, u, v, 28.4, 1.6)
    C = Frame((u, v - r - 1.5, 0), (-1, 0, 0))                                                          # the clock hangs over the street
    m.block(C, -.55, .55, 16.4, 17.5, -.12, .12, WOOD)
    station_clock(m, 0, 16.95, .13, .48, C), station_clock(m, 0, 16.95, .13, .48, Frame((u, v - r - 1.5, 0), (1, 0, 0)))
    m.block(Frame((u, v - r - .8, 0), (1, 0, 0)), -.9, 1.0, 17.55, 17.65, -.04, .04, IRON)


def ribbed(m, F, x0, x1, top, y0=0.0, step=.5, finish=CONCRETE):
    """A skin of folded aluminium: top is a height, or a function of x."""
    high = top if callable(top) else lambda x: top
    m.relief(F, Polygon([(x0, y0), (x1, y0), (x1, high(x1)), (x0, high(x0))]), -.25, 0, finish)
    for x in np.arange(x0 + step / 2, x1, step):
        m.block(F, x - .1, x + .1, y0, high(x) - .05, 0, .09, finish)


def eloi(m, plans):
    """Leboucher, 1968, for the quarter of the metalworkers: a skin of aluminium, a triangle under one steep roof, and a mast for the bells."""
    whole = shapely.union_all(list(plans.values())).buffer(.05)
    P, slope = [(-6.4, -15.2), (29.0, -15.2), (5.0, 20.4), (-6.4, 20.4)], lambda q: 8.2 + (q[1] + 15.2) * .3
    inner = Polygon(P)
    for i, (a, b) in enumerate(zip(P, [*P[1:], P[0]])):
        F, l = CP.between(a, b)
        along = lambda x, a=np.array(a), b=np.array(b), l=l: a + (b - a) * (x / l + .5)
        top = lambda x, along=along: slope(along(x))
        low = 5.6 if i == 3 else 0.0
        glass = 6.4 if i == 3 else 0
        x1 = l / 2
        ribbed(m, F, -l / 2 + glass, x1, top, low) if i != 2 else ribbed(m, F, -l / 2, x1, top, low)
        if glass:                                                                                     # the tall window at the high end
            q = Polygon([(-l / 2, low), (-l / 2 + glass, low), (-l / 2 + glass, top(-l / 2 + glass)), (-l / 2, top(-l / 2))])
            m.relief(F, q, -.1, -.08, SMOKE, sides=False)
            for x in np.linspace(-l / 2, -l / 2 + glass, 7):
                m.block(F, x - .06, x + .06, low, top(x), -.08, .08, IRON)
            for y in np.arange(low + 1.9, 18.6, 1.9):
                x_ = min(-l / 2 + glass, max(-l / 2, next((x for x in np.linspace(-l / 2 + glass, -l / 2, 40) if top(x) > y), -l / 2)))
                m.block(F, -l / 2, x_, y - .05, y + .05, -.08, .06, IRON)
        m.relief(F, Polygon([(-l / 2, top(-l / 2) - .1), (l / 2, top(l / 2) - .1), (l / 2, top(l / 2) + .35), (-l / 2, top(-l / 2) + .35)]), -.3, .22, IRON, back=True)
        for x in (-l / 2, l / 2):
            m.block(F, x - .15, x + .15, low, top(x), -.2, .2, IRON)
        if i in (0, 1):
            m.block(F, -l / 2, l / 2, 3.5, 4.6, 0, .06, SMOKE)
            for y in (3.35, 4.6):
                m.block(F, -l / 2, l / 2, y, y + .2, 0, .16, IRON)
    plane(m, [(*p, slope(p) + .1) for p in P], CONCRETE)
    left = whole.difference(inner.buffer(.1)).buffer(-.3).buffer(.3, join_style="mitre")
    for g in shapely.get_parts(left):
        if g.area < 8:
            continue
        c = np.array(shapely.geometry.polygon.orient(g.simplify(.3)).exterior.coords)
        for a, b in zip(c[:-1], c[1:]):
            F, l = CP.between(a, b)
            if l < .3 or inner.buffer(.6).contains(Point((a + b) / 2)):
                continue
            box_ = (a[0] + b[0]) / 2 < -14.0
            ribbed(m, F, -l / 2, l / 2, 5.0 if box_ else 4.0)
            if not box_ and l > 1.2:                                                                  # a strip of windows under the edge of the roof
                m.block(F, -l / 2, l / 2, 4.0, 5.3, -.2, -.05, SMOKE)
                for x in np.linspace(-l / 2, l / 2, max(int(l / .75), 1) + 1):
                    m.block(F, x - .05, x + .05, 4.0, 5.3, -.1, .08, IRON)
                m.block(F, -l / 2, l / 2, 3.85, 4.05, -.1, .14, IRON)
            m.block(F, -l / 2, l / 2, 5.0 if box_ else 5.2, 5.5 if box_ else 5.75, -.3, .16, IRON)
            m.block(F, -l / 2, l / 2, CP.FOOT, .35, 0, .12, CONCRETE)
            if box_ and F.n[0] < -.9 and l > 6:                                                       # a dark cross on the parish hall
                m.block(F, 3.2, 3.36, .6, 3.9, .09, .2, IRON), m.block(F, 2.4, 4.16, 2.9, 3.06, .09, .2, IRON)
        CP.TW.floor(m, g, 5.1, 5.3, LEAD)
    D = Frame((-13.25, 17.0, 0), (-1, 0, 0))                                                          # the way in
    m.block(D, -1.2, 1.2, .1, 2.6, .05, .14, DARK), m.block(D, -1.3, 1.3, 2.6, 3.2, .05, .3, WHITE)
    for x in (-1.2, 0, 1.2):
        m.block(D, x - .05, x + .05, .1, 2.6, .14, .2, IRON)
    u, v, h = -7.3, 15.4, .38                                                                          # the mast
    for du in (-h, h):
        for dv in (-h, h):
            m.block(Frame((u + du, v + dv, 0), (1, 0, 0)), -.06, .06, 5.2, 29.6, -.06, .06, IRON)
    for d in ((1, 0), (0, 1), (-1, 0), (0, -1)):
        G = Frame((u + d[0] * h, v + d[1] * h, 0), (*d, 0))
        for y in np.arange(5.8, 25.2, .55):
            m.block(G, -h, h, y, y + .06, -.03, .03, IRON)
        for y in (25.4, 29.4):
            m.block(Frame((u + d[0] * .55, v + d[1] * .55, 0), (*d, 0)), -.6, .6, y, y + .25, -.08, .08, IRON)
        for x in (-.52, .52):
            m.block(Frame((u + d[0] * .52, v + d[1] * .52, 0), (*d, 0)), x - .05, x + .05, 25.4, 29.6, -.05, .05, IRON)
    for y in (26.9, 28.3, 29.3):
        bell(m, (u, v, y), .33)
    m.block(Frame((u, v, 0), (-1, 0, 0)), -.07, .07, 29.6, 31.8, -.07, .07, IRON), m.block(Frame((u, v, 0), (-1, 0, 0)), -.55, .55, 30.9, 31.04, -.07, .07, IRON)
    return whole


def salette(m):
    """Colboc and Philippe, 1965: a shell of folded concrete with strips of glass between its folds, on a low white building in a court."""
    c, n = np.array([-1.0, 1.2, 0]), 16
    prof = [(5.0, 10.4), (8.0, 9.9), (11.0, 9.0), (14.0, 7.7), (15.6, 6.9)]
    for k in range(n):
        a = 2 * math.pi * k / n
        w = math.pi / n
        ray = lambda r, t, y: c + [r * math.cos(t), r * math.sin(t), y]
        for (y0, r0), (y1, r1) in zip(prof[:-1], prof[1:]):
            for s in (-1, 1):                                                                         # each fold: two slopes that meet in a hollow, a raised edge beside the glass
                e, i = a + s * w * .84, a
                for t0, t1, d0, d1 in ((e, i, .0, .75),):
                    plane(m, [ray(r0 + .55 - d0, t0, y0), ray(r0 + .55 - d1, t1, y0), ray(r1 + .55 - d1, t1, y1), ray(r1 + .55 - d0, t0, y1)], CONCRETE)
                g = a + s * w * .97
                plane(m, [ray(r0 + .55, e, y0), ray(r0 - .1, g, y0), ray(r1 - .1, g, y1), ray(r1 + .55, e, y1)], CONCRETE)
            b = a + w
            plane(m, [ray(r0 - .08, b - w * .06, y0), ray(r0 - .08, b + w * .06, y0), ray(r1 - .08, b + w * .06, y1), ray(r1 - .08, b - w * .06, y1)], AZURE)
        y, r = prof[-1]
        for s in (-1, 1):
            plane(m, [ray(r + .55, a + s * w * .84, y), ray(r - .2, a, y), ray(0, a, 17.2)], LEAD)
            plane(m, [ray(r + .55, a + s * w * .84, y), ray(r - .1, a + s * w, y), ray(0, a, 17.2)], LEAD)
    m.block(Frame(c, (0, -1, 0)), -.08, .08, 17.0, 21.6, -.08, .08, BROWN), m.block(Frame(c, (0, -1, 0)), -.75, .75, 20.2, 20.36, -.08, .08, BROWN)
    F = Frame((3.7, -15.85, 0), (0, -1, 0))                                                            # the front in the court
    m.block(F, -15.3, 15.2, 3.8, 5.25, 0, .3, WHITE)
    x0, x1 = -14.8, -9.6
    m.relief(F, box(x0, .6, x1, 3.8), 0, .05, DARK, sides=False)
    m.block(F, x0 - .4, x0, CP.FOOT, 3.9, 0, 1.6, WHITE), m.block(F, x1, x1 + .3, CP.FOOT, 3.9, 0, 1.6, WHITE), m.block(F, x0 - .4, x1 + .3, 3.75, 5.3, 0, 1.6, WHITE)
    m.block(F, x0, x1, 2.55, 2.95, .05, .4, WHITE)
    FR.letters(m, F, "N D DE LA SALETTE", (x0 + x1) / 2, 2.63, .22, .4, .03, .14, BROWN)
    for x in np.linspace(x0, x1, 6):
        m.block(F, x - .05, x + .05, .6, 3.75, .05, .15, IRON)
    steps(m, F, x0, x1 + 1.6, 2.6, .0, 0, .6, 4)
    for x in (-7.9, 1.6, 9.2):
        m.block(F, x - .55, x + .55, .1, 2.4, 0, .06, DARK), m.block(F, x - .62, x + .62, 2.4, 2.5, 0, .1, IRON)
    A = Frame((-3.6, -14.6, 0), (0, -1, 0))                                                           # a bell under an arch on the edge of the roof
    q = round_top(1.1, 2.2, 0, 5.1, 8)
    m.relief(A, q.buffer(.13).difference(q).intersection(box(-9, 5.1, 9, 9)), -.12, .12, IRON, back=True)
    bell(m, (-3.6, -14.6, 6.9), .34)
    CP.cross_on(m, -3.6, -14.6, 7.3, .7)


def grace_passy(m):
    """The new hall of 1956 behind an older portal on Rue de l'Annonciation, and the tower of the village church of 1846 on its little square."""
    F, W = GRACE, GRACE.moved(z=-.25)
    lun = round_top(3.1, 3.05, 0, 4.65, 10)
    hole = box(-3.25, .3, 3.25, 5.55)
    B = F.moved(z=-1.7)
    door = CX.FR_door(m, B, 0, 2.5, .35, 4.2, leaf=DARK, trim=.12, deep=.2)
    for x in (-.62, .62):
        for y in (1.9, 2.7, 3.5):
            m.block(B, x - .4, x - .05, y, y + .65, -.2, -.12, GLASS), m.block(B, x + .05, x + .4, y, y + .65, -.2, -.12, GLASS)
    for s in (-1, 1):
        m.block(B, *sorted((s * 1.75, s * 3.1)), .35, 4.4, -.1, .05, DARK)
        m.block(B, s * 1.5 - .16, s * 1.5 + .16, .35, 5.2, 0, .2)
        I = Frame(F.at([s * 3.25, 0], -.85) * [1, 1, 0], -F.r * s)
        m.relief(I, box(-.85, .3, .85, 5.6), -.3, 0)
        CP.pillar(m, F.at([s * 1.95, .45], -.1), .35, 5.1, STONE, "ionic", False)
        m.block(F, s * 1.95 - .5, s * 1.95 + .5, CP.FOOT, .45, -.6, .4)
        m.block(F, *sorted((s * 1.65, s * 4.3)), 5.55, 6.2, -.5, .3)                                   # the carved beam beside the arch
        figures.relief(m, F, *sorted((s * 2.6, s * 4.15)), 5.65, 6.1, luck=3 + s)
        m.block(F, *sorted((s * 3.25, s * 4.25)), 4.85, 5.55, -.2, .22)
        for y0, y1, o in ((CP.FOOT, 1.0, .3), (1.0, 7.9, .16)):
            m.block(F, s * 5.65 - .46, s * 5.65 + .46, y0, y1, 0, o)
        FR.trophy(m, F, s * 5.65, 7.35, .18, .6)
        m.block(F, s * 5.65 - .6, s * 5.65 + .6, 7.9, 8.2, 0, .3), m.block(F, s * 5.65 - .8, s * 5.65 + .8, 8.2, 8.7, 0, .55)
    m.relief(F, lun, -.35, -.33, sides=False)
    for k, o in ((.55, .26), (.2, .34)):
        ring(m, F, lun, k, o, above=6.15)
    figures.put(m, F, "kneel_spread", -.75, 6.2, -.05, .95, turn=75, version="light"), figures.put(m, F, "mourn_kneel", .75, 6.2, -.05, .95, turn=-75, version="light")
    m.block(F, -.2, .2, 6.15, 6.75, -.33, .0)
    m.block(F, -1.55, 1.55, 5.55, 6.12, -.4, .12)
    FR.letters(m, F, "SPIRITUS SANCTUS SUPERVENIET IN TE", 0, 5.88, .15, .12, .02, .14, BROWN)
    FR.letters(m, F, "ET VIRTUS ALTISSIMI OBUMBRABIT TIBI", 0, 5.65, .15, .12, .02, .14, BROWN)
    wall(m, B, 0, box(-3.25, .3, 3.25, 5.7), [door], .2)
    CP.TW.floor(m, under(F, -3.25, 3.25, -1.7, 0), 5.5, 5.6, STONE)
    CP.TW.floor(m, under(F, -3.25, 3.25, -1.7, 0), .1, .35, STONE)
    steps(m, F, -3.2, 3.2, .7, .0, 0, .35, 2)
    niche = round_top(1.7, 3.4, 0, 12.0, 8)
    m.relief(F, niche, -.7, -.68, sides=False)
    figures.put(m, F, "madonna", 0, 12.05, -.1, 2.4, version="light")
    for s in (-1, 1):
        m.lathe(F.at([s * 1.35, 0], .25), [(.1, 10.9), (.34, 11.7), (.34, 12.0)], 8)
        CP.pillar(m, F.at([s * 1.35, 12.0], .25), .2, 3.5, STONE, "ionic", False)
    CP.beam_on(m, F, -1.75, 1.75, 15.5, 16.1, .55, kind="plain", z_back=0)
    CP.hood(m, F, 0, 16.1, 1.95, .95, .6, crest=False, thick=.5)
    m.lathe(F.at([0, 0], .1), [(.1, 10.8), (.5, 11.8), (.5, 12.0)], 8)
    shape = Polygon([(-7.6, CP.FOOT), (7.6, CP.FOOT), (7.6, 17.0), (0, 23.2), (-7.6, 17.0)])
    wall(m, F, 0, shape, [hole, lun, niche], .5)
    m.ledge(F, -7.6, 7.6, 9.7, .35, 0, .25)
    for s in (-1, 1):
        Q.coping(m, F, (s * 8.0, 16.6), (0, 23.1), 0, .8, .45)
    q = disc(-11.2, 6.2, .85, 8)                                                                      # the lower part beside it, with a round window
    m.relief(W, q, -.4, -.38, GLASS, sides=False)
    m.relief(W, disc(-11.2, 6.2, 1.25, 9).difference(q), 0, .16)
    m.relief(W, shapely.union_all([box(-12.05, 6.15, -10.35, 6.25), box(-11.25, 5.35, -11.15, 7.05)]).intersection(q), -.38, -.25, LEAD)
    wall(m, W, 0, Polygon([(-15.1, CP.FOOT), (-7.6, CP.FOOT), (-7.6, 16.4), (-15.1, 14.6)]), [q], .5)
    m.ledge(W, -15.1, -7.6, 8.3, .5, 0, .4)
    m.block(W, -15.1, -7.6, 7.6, 7.75, 0, .08)
    Q.coping(m, W, (-15.4, 14.5), (-7.6, 16.4), 0, .8, .3)
    m.block(W, -15.1, -7.6, CP.FOOT, 1.0, 0, .15)
    sides(m, W, -15.1, -7.6, 2.9, CP.FOOT, 14.6)
    CP.LV.flat(m, under(W, -15.1, -7.6, -3.0, 0), 14.5)
    # The tower of the village church stands askew at the corner of the square, 4.5 m higher.
    T, g = GRACE_TOWER, 4.5
    gate = round_top(2.3, 5.2, 0, g, 9)
    m.relief(T, gate, -.5, -.48, SMOKE, sides=False)
    m.block(T, -.04, .04, g, g + 4.9, -.48, -.42, DARK)
    for s in (-1, 1):
        for y, h in ((.3, 1.2), (1.8, 1.9)):
            m.block(T, s * .58 - .42, s * .58 + .42, g + y, g + y + h, -.48, -.42, SMOKE)
        e = box(s * 3.35 - .25, g + 6.5, s * 3.35 + .25, g + 7.4)
        m.relief(T, e, -.3, -.28, DARK, sides=False)
        m.relief(T, e.buffer(.15, join_style="mitre").difference(e), 0, .1)
        wall(m, T.moved(z=-.3), 0, box(*sorted((s * 2.2, s * 4.2))[:1], g - 3, sorted((s * 2.2, s * 4.2))[1], g + 7.9), [e], .3)
        m.block(T, s * 1.95 - .3, s * 1.95 + .3, g - 2, g + 8.0, 0, .2)
        m.block(T, *sorted((s * 2.1, s * 4.4)), g + 7.9, g + 8.3, -3.6, -.1)
        m.block(T, *sorted((s * 2.2, s * 4.25)), g - 2, g + .8, -.4, -.2)
    ring(m, T, gate, .5, .16)
    m.block(T, -.3, .3, g + 5.1, g + 6.0, 0, .35)
    CX.cross_of_stone(m, T, 0, g + 6.0, .9, .1)
    wall(m, T, 0, box(-2.2, g - 3, 2.2, g + 8.2), [gate], .5)
    m.ledge(T, -2.3, 2.3, g + 7.8, .5, 0, .35)
    for x in (-1.2, -.4, .4, 1.2):
        m.block(T, x - .3, x + .3, g + 6.95, g + 7.6, 0, .06)
    sides(m, T.moved(z=-.3), -4.2, 4.2, 3.4, g - 3, g + 7.9)
    R_ = under(T, -4.4, 4.4, -3.9, -.1)
    CP.TW.floor(m, R_, g + 7.9, g + 8.25, LEAD)
    c = T.at([0, 0], -2.2) * [1, 1, 0]
    for k in range(4):
        d = np.array([T.n, T.r, -T.n, -T.r][k])
        A = Frame(c + d * 2.05, d)
        win = pane(m, A, round_top(.8, 1.75, 0, g + 9.7, 6), 0, .4, 0, n=1, high=.5)
        ring(m, A, win, .35, .14, above=g + 9.7)
        m.block(A, -.95, .95, g + 9.3, g + 9.6, 0, .25)
        station_clock(m, 0, g + 13.0, .1, .62, A)
        m.relief(A, disc(0, g + 13.0, .85, 9).difference(disc(0, g + 13.0, .64, 9)), 0, .14)
        up = [q_ for x in (-.52, .52) for q_ in (round_top(.78, 1.7, x, g + 17.4, 6), box(x - .39, g + 15.9, x + .39, g + 16.9))]
        for q_ in up:
            louvred(m, A, q_, 0, .5, BROWN, .42, 0)
        wall(m, A, 0, box(-2.05, g + 7.8, 2.05, g + 20.0), [win, *up], .45)
        m.ledge(A, -2.05, 2.05, g + 14.7, .55, 0, .35)
        for s in (-1, 1):
            Q.pilaster(m, A, s * 1.55, g + 15.4, g + 19.3, .26, .16, STONE, "doric", .2)
        m.block(A, -2.05, 2.05, g + 19.3, g + 19.5, 0, .2)
        m.ledge(A, -2.05, 2.05, g + 19.6, .6, 0, .5)
    m.lathe(c, [(2.5 * 1.414, g + 20.1), (1.6 * 1.414, g + 20.5), (.08, g + 26.0)], 4, SLATE, True, math.atan2(T.n[1], T.n[0]) + math.pi / 4)
    CP.cross_on(m, c[0], c[1], g + 25.9, 1.8)


def assomption_passy(m):
    """The chapel of the Ladies of the Assumption, from the end of the 19th century: a small baroque front in a quiet yard."""
    F, T, w = ASSOMPTION, TRAVERTINE, 5.3
    door = CX.FR_door(m, F, 0, 2.0, .5, 4.1, T, GREEN, trim=.3, deep=.4)
    for s in (-1, 1):                                                                                  # small panes in the upper halves
        for y in np.arange(1.9, 4.4, .5):
            for x in (.22, .5, .78):
                m.block(F, s * x - .11, s * x + .11, y, y + .4, -.4, -.33, GLASS)
        m.lathe(F.at([s * 1.45, 4.3], .15), [(.05, 0), (.22, .4), (.25, .8)], 6, T)
    m.block(F, -1.75, 1.75, 5.05, 5.4, 0, .5, T)
    CP.hood(m, F, 0, 5.4, 1.7, .5, .3, crest=False, thick=.3, finish=T)
    win = pane(m, F, round_top(1.8, 2.3, 0, 6.2, 6), 0, .4, .2, T, n=3, high=.6)
    niches, ovals = [], []
    for s in (-1, 1):
        q = round_top(.95, 2.3, s * 3.5, 1.9, 6)
        niches.append(q)
        m.relief(F, q, -.45, -.43, T, sides=False)
        m.saint(F, s * 3.5, 1.95, -.15, 1.75, 31 + s, T)
        CP.hood(m, F, s * 3.5, 4.45, .85, .4, .2, "round", T, .25, False)
        o = shapely.affinity.scale(disc(s * 3.5, 6.2, .42, 6), 1, 1.35)
        ovals.append(o)
        m.relief(F, o, -.2, -.18, T, sides=False)
        m.relief(F, o.buffer(.14).difference(o), 0, .12, T)
        for k, y in enumerate(np.arange(.6, 8.3, .55)):
            m.block(F, *sorted((s * w, s * (w - (.8 if k % 2 else .55)))), y, y + .5, 0, .08, T)
    wall(m, F, 0, box(-w, CP.FOOT, w, 9.8), [door, win, *niches, *ovals], .5, T)
    row(m, F, (-2.25, 2.25), CP.FOOT, 1.4, 8.4, .4, .2, T, "corinthian")
    flat_row(m, F, (-4.55, 4.55), CP.FOOT, 1.4, 8.4, .3, .14, T, "corinthian")
    CP.beam_on(m, F, -w, w, 8.4, 9.8, .35, T, "plain", -.6)
    CP.hood(m, F, 0, 9.8, w + .5, 2.6, .55, crest=False, thick=1.2, finish=T)
    m.relief(F, shapely.affinity.scale(disc(0, 10.9, .5, 7), 1.3, 1), 0, .5, T)
    steps(m, F, -1.9, 1.9, 1.2, .0, 0, .5, 3)
    CX.cross_of_stone(m, F, 0, 12.4, 1.1, 0, T)
    sides(m, F, -w, w, 1.2, CP.FOOT, 9.8, T)
