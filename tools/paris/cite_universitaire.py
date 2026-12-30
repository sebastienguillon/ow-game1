"""The Cité universitaire for bake.py: the houses that nations and foundations built from 1923 on in the park along Boulevard Jourdan, as they stood in 1984. Corbusier's two (`suisse` and `bresil`) are in pioneers.py,
the great house in the middle (`internationale`) is in monuments_ring_south.py.

Ground plans from the register, heights from the laser scan, storeys and bays from photos. Local coordinates (m): u points out of the front named in PLACES, v to the left of whoever comes out of it, z up.
Older houses are drawn with `mansions.block`, those from 1950 on with the equal windows of `high_rises.grid`. `gablet` puts a gable on a wall, with its own roof behind it: plain, stepped or scalloped.
Left out, because they are younger: the houses of Korea, Tunisia (the second one), Île-de-France, the Francophonie, and the red annex of India's. Cambodia's was empty from 1973 on: its shutters are down.
Guessed: the fronts of `cite_tunisie`, `cite_liban` (its slabs) and of whatever looks to the back.
"""
import numpy as np
import shapely
import shapely.affinity
from shapely.geometry import LineString, Point, Polygon, box
from shapely.geometry.polygon import orient

import figures
import fronts as FR
import high_rises as HR
import louvre as LV
import mansions as HM
import pedestals as PD
import pioneers as PN
import town_halls as HV
import town_halls_more as HX
from churches import BLUE, SLATE, TILE, between, column, pediment, plane, round_top
from churches_west import TRAVERTINE
from fire_stations import GATE_GREEN
from fronts import CREAM, figure, letters
from high_rises import Board, dressed, luck, raised
from hospitals import OCHRE
from louvre import CLAY, PAINT, balustrade
from mansions import COURT, FLAT, PLAIN, block, chimneys, hip, whole_of
from monuments import ROSE
from monuments_east import BRICK
from monuments_south import CONCRETE
from monuments_west import RESEDA, shell
from notre_dame import DARK, GLASS, IRON, LEAD, STONE, UP, WOOD, Frame, disc
from palaces import VERDIGRIS
from pedestals import circle, moulded
from pioneers import dressed_front
from town_halls_more import door, steps
from towers import ALUMINIUM, BROWN, SMOKE

USES = (FR, HM, HR, PD, HV, HX, PN)
MIMOSA, SCARLET, VERDURE, MAIZE = 30, 18, 38, 44
UMBER = 46                                   # brown brick
arr = lambda *q: np.array(q, float)


def tiled(m, since, finish=TILE, z=0.0):
    """Slates and sheet metal drawn since then become tiles, but not the flat roofs."""
    sheet = [(i, np.isin(m.f[i], (SLATE, LEAD)) & (m.p[i][:, :, 2].max(axis=1) > z), np.abs(m.n[i][:, 0, 2]) < .985, np.round(m.p[i][:, :, 2].max(axis=1), 1)) for i in range(since, len(m.f))]
    tops = np.unique(np.concatenate([h[mine & slant] for _, mine, slant, h in sheet]))
    for i, mine, slant, h in sheet:
        k = mine & (slant | np.isin(h, tops))
        m.f[i] = np.where(k, finish, m.f[i])


def edges(shape, least=2.5):
    """The outer walls of a ground plan: (frame, length), each looking away from it."""
    for g in shapely.get_parts(shape):
        c = np.array(orient(g.simplify(.3), 1.0).exterior.coords)
        for a, b in zip(c[:-1], c[1:]):
            if np.hypot(*(b - a)) > least:
                yield between(a, b)


def outline(kind, w, high):
    """Half of a gable from its foot to its tip, x > 0."""
    if kind == "step":
        n = max(int(high / .85), 2)
        q = [(w / 2, 0)]
        for k in range(n):
            x, y = w / 2 - k * (w / 2 - .55) / n, (k + 1) * high / n
            q += [(x, y), (w / 2 - (k + 1) * (w / 2 - .55) / n, y)]
        return [*q[:-1], (q[-2][0], high)] if q[-1][1] < high else q
    if kind == "scallop":
        a, b = np.linspace(0, np.pi / 2, 5), np.linspace(0, np.pi / 2, 5)
        r = w * .2
        return [(w / 2, 0), (w / 2, high * .22), *[(w / 2 - (w / 2 - r) * np.sin(t), high * .22 + (high * .78 - r) * (1 - np.cos(t))) for t in a], *[(r * np.cos(t), high - r + r * np.sin(t)) for t in b]]
    return [(w / 2, 0), (w / 2, high * .08), (0, high)]


def gablet(m, F, x, w, y, high, kind="plain", finish=STONE, trim=STONE, cover=SLATE, back=None, hole=(.95, 1.5), at=.5, z=.04, coping=.16, top="flat", fill="win"):
    """A gable that stands on a wall at the height y, with a window and a roof of its own behind it that runs `back` metres into the large one."""
    half = outline(kind, w, high)
    ring = [(x + a, y + b) for a, b in half] + [(x - a, y + b) for a, b in half[::-1]]
    q = Polygon(ring).buffer(0)
    if hole:
        window = round_top(hole[0], hole[1], x, y + at) if top == "arch" else box(x - hole[0] / 2, y + at, x + hole[0] / 2, y + at + hole[1])
        q = q.difference(window)
        FR.filling(m, F, window, x, y + at, hole[0], hole[1], fill, z, .3)
        m.relief(F, window.buffer(.13, join_style="mitre").difference(window), z, z + .06, trim)
    m.relief(F, q, z - .4, z, finish, back=True)
    line = LineString([p for p in ring if p[1] > y + .01] or ring)
    m.relief(F, line.buffer(coping, cap_style="flat", join_style="mitre").intersection(box(x - w, y, x + w, y + high * 2)), z - .5, z + .1, trim, back=True)
    ridge, back = y + high * (.9 if kind == "plain" else .74), back or high * .75
    for e in (-1, 1):
        a, b = F.at(arr((x + e * (w / 2 - .1), y - .1)), z - .3)[0], F.at(arr((x, ridge)), z - .3)[0]
        plane(m, [a, b, b - F.n * back, a - F.n * back], cover)


def gabled(m, shape, eave, w, high, step=6.5, least=5.5, only=None, **more):
    """Gables along all outer walls: one in the middle of a short wall, a row on a long one."""
    for F, l in edges(shape, least):
        if only and not only(F, l):
            continue
        n = max(int(round(l / step)), 1)
        for k in range(n):
            gablet(m, F, -l / 2 + (k + .5) * l / n, min(w, l / n - .3), eave, high, **more)


def overhang(m, shape, y, steps_, out=1.0, cover=TILE, under=WOOD, thick=.22):
    """A roof that reaches out beyond the walls, with a board along its edge and planks below."""
    g = max(shapely.get_parts(shape.simplify(.4)), key=lambda q: q.area).buffer(out, join_style="mitre")
    FR.slab(m, g, y, under, up=False)
    moulded(m, g, [(0, y), (0, y + thick)], under)
    since = len(m.f)
    LV.roof(m, g, [(a, h) for a, h in steps_], y + thick)
    tiled(m, since, cover)


def signs(m, F, text, x, y, high, finish=DARK, z=.0, **more):
    letters(m, F, text, x, y, high, z, .06, high * .16, finish, **more)


part_of = lambda whole, *b: whole.intersection(box(*b))
long = lambda n, u: abs(n[0]) > .7 if u else abs(n[1]) > .7


# --- From the entrance to the west -------------------------------------------------------------------------------------------------------------------

def cite_entree(m, plans, site):
    """The two pavilions at the main gate on Boulevard Jourdan (1936), of pale brick and stone under slates, and the arcade between them that one walks through into the park."""
    whole = whole_of(plans, .4)
    wings = shapely.union_all([whole.intersection(box(-60, 14.5, 9, 60)), whole.intersection(box(-60, -60, 9, -14.6))])
    kind = dict(pitch=3.2, rows=[dict(y=1.1, high=2.6, wide=1.5, top="arch"), dict(y=5.6, high=2.4, wide=1.35, rail=1), dict(y=9.4, high=2.1, wide=1.3), dict(y=12.7, high=1.8, wide=1.3)], finish=CREAM, quoins=.9, chains=.34, base=4.7, rough=[(.2, 4.6, .6)],
                ledges=[(4.7, .35, .25), (8.7, .22, .14), (15.2, .55, .6)], dormers=[dict(kind="stone", y=.35, wide=1.3, high=2.0, every=2, inner=True), dict(kind="round", y=.7, wide=1.0, high=1.4, every=2, start=1, inner=True)])
    block(m, wings, site, kind, 15.7, [(.4, 15.95), (2.9, 20.6), (6.8, 22.4)], court=kind)
    chimneys(m, [(u, v, (0, 1), 2.6) for v in (22.2, -22.2) for u in (-28.5, -17.0, -5.5)], 20, 26.0)
    a, b = -14.62, 14.52
    ground, feet = FR.gallery(m, (-7.8, a), (-7.8, b), [(0, 3.1, 6.2)], 9.0, 5.0, 4.15, .85, ledges=[(6.9, .3, .2), (8.6, .45, .4)], inside=False, rail=.9)
    G, l = between((-12.8, b), (-12.8, a))
    n = max(int(round(l / 4.15)), 1)
    xs = [-l / 2 + (i + .5) * l / n for i in range(n)]
    arches = shapely.union_all([round_top(3.1, 7.7, x, -1.5, 6) for x in xs])
    m.relief(G, box(-l / 2, -1.5, l / 2, 9.0).difference(arches), -.85, 0, STONE, back=True)
    m.ledge(G, -l / 2, l / 2, 8.6, .45, 0, .4)
    balustrade(m, G, -l / 2, l / 2, 9.0, .9, -.05, 4.15)
    LV.flat(m, box(-12.8, a, -7.8, b), 9.0)
    FR.slab(m, box(-12.8, a, -7.8, b), 8.4, STONE, up=False)
    F, l = between((-7.8, a), (-7.8, b))
    for H, way in ((F, 1), (G, -1)):
        for i in range(n + 1):
            x = -l / 2 + i * l / n
            for e in (-1, 1):
                column(m, H.at([np.clip(x + e * .36, -l / 2 + .2, l / 2 - .2), 0], .28), .2, 4.6)
    back = [box(-12.8, -l / 2 + (a + b) / 2 + i * l / n - .52, -11.9, -l / 2 + (a + b) / 2 + i * l / n + .52) for i in range(n + 1)]
    return shapely.union_all([wings, *feet, *back])


def cite_lyon(m, plans, site):
    """Fondation Victor Lyon (1950): red brick with white windows, two storeys higher on the side of the park, and a white stair bay."""
    whole = whole_of(plans, .4)
    kind = dict(pitch=3.4, rows=[dict(y=y, high=1.7, wide=2.0, frame=.14) for y in (.9, 3.9, 6.9, 9.9, 12.9, 15.0)], finish=BRICK, trim=PAINT, ledges=[(.35, .3, .06), (13.8, .3, .12), (16.8, .3, .12)])
    high = part_of(whole, -40, -40, 9, -8.8)
    yard = part_of(whole, -40, -8.9, -13.4, 8.9)
    block(m, whole, site, kind, 14.0, FLAT, [(yard, 3.6, FLAT, dict(PLAIN, finish=BRICK, trim=PAINT)), (high, 17.0, FLAT, dict(kind, rows=[dict(r, y=y) for r, y in zip(kind["rows"], (.9, 3.95, 6.95, 9.95, 12.95))]))], court=None)
    F, l = between((-1.0, -11.7), (-1.0, -8.6))
    F = F.moved(z=.9)
    m.block(F, -1.7, 1.7, -1.0, 18.6, -1.6, 0, PAINT)
    B = Board(m, F)
    for y in np.arange(1.0, 16, 3.05):
        B.flat(-.75, .75, y, y + 2.3, .02, GLASS)
        B.flat(-.04, .04, y, y + 2.3, .04, PAINT)
        FR.railing(m, F, -.9, .9, y, .9, 0, .3)
    G, l = between((0, -14.6), (0, -12.4))
    door(m, G, 0, 1.7, .1, 2.6, WOOD, PAINT)
    return whole


def cite_deutsch(m, plans, site):
    """The first house (1925): Emile Deutsch de la Meurthe's hall in the middle of its college, with a belfry over the stairs. Rough stone, gables, tall chimneys and slates, like Oxford."""
    whole = whole_of(plans, .5)
    kind = dict(COLLEGE, rows=[dict(y=1.0, high=3.0, wide=1.7, fill="fine", frame=.3), dict(y=5.6, high=2.2, wide=1.6, fill="fine", frame=.3)])
    tower = part_of(whole, -30, 4.6, -17.4, 9.4)
    block(m, whole, site, kind, 9.2, hip(9.2, 14.2, 6.4), [(tower, 21.2, FLAT, dict(kind, rows=[dict(y=y, high=1.7, wide=.8, frame=.25) for y in (1.4, 6.0, 10.4, 14.2)]))], court=kind, bare=9)
    gabled(m, whole.difference(tower.buffer(.1)), 9.0, 4.6, 4.7, 8.0, 5.0, only=lambda F, l: F.n[0] > -.5 or l > 8, trim=STONE, back=4.4, hole=(1.3, 1.6), fill="fine", at=.6)
    u0, v0, u1, v1 = tower.bounds
    u, v, r = (u0 + u1) / 2, (v0 + v1) / 2, min(u1 - u0, v1 - v0) / 2
    m.lathe((u, v, 0), [(r * 1.42, 21.2), (r * 1.42, 22.0), (r * 1.3, 22.0)], 4, STONE, True, np.pi / 4)
    for k in range(4):                                                                              # the open storey of the bells, and the steeple
        F = PD.turned(k * 90, (u, v))
        for e in (-1, 1):
            m.block(F, e * r * .72 - .28, e * r * .72 + .28, 21.6, 25.0, r * .72 - .3, r * .72 + .28)
        m.relief(F.moved(z=r * .98), box(-r * .98, 23.9, r * .98, 25.4).difference(round_top(r * .95, 2.6, 0, 21.8)), -.4, 0)
        FR.dial(m, F.moved(z=r), 0, 19.4, 1.05, .05)
    m.lathe((u, v, 0), [(r * 1.55, 25.3), (r * 1.55, 25.6), (r * 1.2, 26.6), (.12, 35.0), (0, 35.3)], 8, SLATE, True, np.pi / 8)
    m.lathe((u, v, 22.6), [(.55, 0), (.45, .5), (.2, .9), (0, 1.0)], 8, IRON)
    chimneys(m, [(-10, -11.5, (0, 1), 2.0), (-10, 11.5, (0, 1), 2.0), (-14.6, -4.0, (1, 0), 2.0)], 11, 18.0)
    F, l = between((0, -4.0), (0, 4.0))
    door(m, F.moved(z=-.05), 0, 2.0, .6, 3.0)
    steps(m, F, 2.0, .6, .34, 4, x=0)
    return whole


COLLEGE = dict(pitch=2.9, rows=[dict(y=1.0, high=1.8, wide=1.3, fill="fine", frame=.22), dict(y=4.2, high=1.8, wide=1.3, fill="fine", frame=.22), dict(y=7.3, high=1.7, wide=1.3, fill="fine", frame=.22)], ledges=[(.3, .3, .1), (3.7, .22, .12), (6.8, .2, .1)], rough=[(.6, 3.6, .75)], finish=TRAVERTINE, quoins=.8)


def college(m, plans, site, chimney=()):
    """The six student pavilions of 1925 around their garden, joined by low galleries: gables all along the eaves, a tall chimney between each two."""
    whole = whole_of(plans, .5)
    low = [g for g in shapely.get_parts(whole.difference(whole.buffer(-2.4, join_style="mitre").buffer(2.5, join_style="mitre"))) if g.area > 9]
    houses = whole.difference(shapely.union_all(low).buffer(.01)) if low else whole
    houses = shapely.union_all([g for g in shapely.get_parts(houses) if g.area > 30])
    block(m, houses, site, COLLEGE, 9.4, hip(9.4, 14.2, 5.2), court=COLLEGE)
    gabled(m, houses, 9.2, 4.0, 4.3, 5.8, 5.0, trim=STONE, back=3.8, hole=(1.2, 1.5), fill="fine", at=.6)
    for F, l in edges(houses, 9):
        n = max(int(round(l / 5.8)), 1)
        for k in range(1, n, 2) if F.n[0] + F.n[1] > 0 else ():
            a = F.at(arr((-l / 2 + k * l / n, 0)), -3.6)[0]
            FR.chimney(m, a[0], a[1], (F.r[0], F.r[1]), 1.7, 10.5, 17.6)
    if low:
        shell(m, [(shapely.union_all(low), 4.0, FLAT, dressed_front(m, dict(pitch=2.6, rows=[dict(y=.2, high=2.7, wide=1.8, top="arch", fill="fine")], ledges=[(3.6, .3, .2)])))])
    return whole


cite_college_east = cite_college_west = college


def cite_canada(m, plans, site):
    """Maison des étudiants canadiens (1926): a tall middle with small balconies, and two lower wings."""
    whole = whole_of(plans, .4)
    mid = part_of(whole, -17.5, -10.2, 1, 15.8)
    back = part_of(whole, -28, -9.05, -17.5, 15.7)
    annex = part_of(whole, -24, -30, -18, -20.3)
    kind = dict(pitch=3.4, rows=[dict(y=.9, high=2.9, wide=1.9, top="arch", frame=.24), dict(y=5.2, high=1.9, wide=1.2), dict(y=8.1, high=1.7, wide=1.2, rail=1, every=2)], ledges=[(4.3, .3, .2), (10.1, .5, .55)], finish=CREAM, quoins=.7, base=.8)
    tall = dict(kind, rows=[*kind["rows"][:1], dict(y=5.4, high=1.9, wide=1.25), dict(y=8.4, high=2.0, wide=1.25, rail=1), dict(y=11.6, high=2.0, wide=1.25, rail=1, every=2), dict(y=14.6, high=1.8, wide=1.25)], ledges=[(4.4, .3, .2), (17.0, .6, .7)])
    since = len(m.f)
    block(m, whole, site, kind, 10.6, hip(10.6, 14.1, 5.4), [(mid, 17.6, hip(17.6, 20.6, 7), tall), (back, 5.2, FLAT, kind), (annex, 6.2, FLAT, kind)], court=None)
    tiled(m, since)
    F, l = between((0, -6.0), (0, 12.5))
    door(m, F, 0, 1.9, .5, 2.9)
    steps(m, F, 2.6, .5, .34, 3)
    signs(m, F, "MAISON DES ETUDIANTS CANADIENS", 0, 4.76, .34)
    chimneys(m, [(-9, -8.6, (1, 0), 1.6), (-9, 14, (1, 0), 1.6)], 17, 21.5)
    return whole


def cite_argentine(m, plans, site):
    """Casa Argentina (1928): two white houses like those of an estancia, under tiles, with green shutters and small tiled roofs over the arches on the ground."""
    whole = whole_of(plans, .4)
    front_, rear = part_of(whole, -14.4, -20, 1, 20), part_of(whole, -40, -20, -24.1, 20)
    crown = part_of(rear, -40, -5.4, -24, 4.4)
    kind = dict(pitch=3.3, rows=[dict(y=.7, high=2.7, wide=1.8, top="arch", frame=.12), dict(y=4.8, high=1.9, wide=1.1, frame=0, shutters=GATE_GREEN), dict(y=8.2, high=1.9, wide=1.1, frame=0, shutters=GATE_GREEN)], ledges=[(4.1, .2, .1), (11.3, .3, .3)], finish=PAINT, trim=PAINT)
    more = dict(kind, rows=[*kind["rows"], dict(y=11.4, high=1.8, wide=1.1, frame=0, shutters=GATE_GREEN), dict(y=14.2, high=1.6, wide=1.1, frame=0)], ledges=[(4.1, .2, .1), (15.8, .3, .3)])
    since = len(m.f)
    block(m, whole, site, kind, 4.4, FLAT, [(front_, 11.7, hip(11.7, 14.6, 6.8, .3), kind), (crown, 19.0, hip(19.0, 21.9, 6.8, .3), dict(more, rows=[*more["rows"][:-1], dict(y=14.2, high=1.6, wide=1.1, frame=0), dict(y=17.0, high=1.3, wide=1.1, frame=0)])), (rear, 16.2, hip(16.2, 19.1, 6.8, .3), more)], court=None)
    tiled(m, since)
    for a, b, x0, x1 in (((-37.9, 16.9), (-37.9, -16.9), -12, 2), ((-37.9, 16.9), (-37.9, -16.9), 8, 14)):
        F, l = between(a, b)
        c = F.at(arr((x0, 4.35), (x1, 4.35), (x1, 3.75), (x0, 3.75)), arr(0, 0, 1.15, 1.15))
        plane(m, c, TILE)
        m.quads(c[None, ::-1] - UP * .12, -UP[None], WOOD)
        for x in np.arange(x0 + .4, x1, 2.4):
            m.block(F, x - .07, x + .07, 3.35, 3.9, 0, .8, WOOD)
    signs(m, between((0, -16.9), (0, 7.4))[0], "MAISON DE L ARGENTINE", 0, 4.2, .34)
    return whole


def cite_tunisie(m, plans, site):
    """The old house of Tunisia (1953), a white angle of six storeys."""
    whole = whole_of(plans, .4)
    s = dict(storey=3.0, pitch=2.9, y=.9, high=1.5, holes=((0, 1.6),), deep=.2, wall=TRAVERTINE, glass=GLASS, bars=1, shade=.3, head=.7, crown=(.35, .25, TRAVERTINE), slab=(.14, .07, TRAVERTINE))
    shell(m, [(whole, 18.4, FLAT, dressed(m, s))])
    F, l = between((0, -22.1), (0, 22.1))
    m.block(F, -3.2, 3.2, 3.0, 3.3, 0, 2.2, TRAVERTINE)
    for e in (-1, 1):
        m.block(F, e * 2.9 - .15, e * 2.9 + .15, -1, 3.0, 1.7, 2.0, TRAVERTINE)
    m.relief(F, round_top(2.4, 2.8, 0, 0), .0, .03, WOOD)
    return whole


def cite_paye(m, plans, site):
    """The house of the colonies (1951), later Fondation Lucien Paye: a long wing under green copper, a taller one, and an entrance of concrete lattice between carved panels."""
    whole = whole_of(plans, .4)
    high = part_of(whole, -12.1, -27.9, 1, 2.6)
    low = part_of(whole, -30, -23, -21.0, -2)
    s = dict(storey=3.1, pitch=2.7, y=.95, high=1.45, holes=((0, 1.7),), deep=.22, wall=STONE, glass=GLASS, bars=1, shade=.25, head=.6, crown=(.25, .5, STONE), slab=(.16, .09, STONE))
    since = len(m.f)
    shell(m, [(whole.difference(shapely.union_all([high, low]).buffer(.01)), 15.7, hip(15.7, 17.9, 6.1, .2), dressed(m, s)), (high, 21.4, hip(21.4, 23.7, 6.0, .2), dressed(m, s)), (low, 8.6, FLAT, dressed(m, s))])
    tiled(m, since, VERDIGRIS)
    F, l = between((0, -27.8), (0, 2.5))
    B, x0 = Board(m, F.moved(z=.05)), -2.0
    B.flat(-l / 2 + .3, l / 2 - .3, .3, 6.2, -.02, GLASS)
    for x in np.arange(-l / 2 + .3, l / 2 - .2, 1.05):
        B.bar(x - .1, x + .1, .3, 6.2, -.02, .3, STONE, caps=False)
    for y in np.arange(.3, 6.4, .98):
        B.bar(-l / 2 + .3, l / 2 - .3, y - .1, y + .1, -.02, .3, STONE)
    for e in (-1, 1):                                                                                 # work in the colonies, and their legends
        q = box(e * 9.6 - 3.4, 1.6, e * 9.6 + 3.4, 5.4)
        m.relief(F, q, .0, .4)
        m.relief(F, q.difference(q.buffer(-.18, join_style="mitre")), .4, .52)
        for k, (x, name) in enumerate(zip((-2.4, -1.2, 0, 1.2, 2.4), ("gown_rest", "youth", "nymph_urn", "coat_worker" if e < 0 else "youth", "gown_raise"))):
            figures.put(m, F.moved(z=.42), name, e * 9.6 + x, 1.85, .0, 3.1 - .25 * (k % 2), STONE, turn=(k - 2) * 18, flip=k % 2 > 0, flat=.5)
    m.block(F, -2.6, 2.6, 3.6, 3.85, 0, 2.6)
    m.block(F, -.3, .3, 0, 3.6, 2.0, 2.4)
    door(m, F.moved(z=.3), 0, 2.4, 0, 2.9, GATE_GREEN)
    return whole


def cite_grece(m, plans, site):
    """Fondation hellénique (1932): white stone with an attic, and a portico of four Ionic columns on the side of the park."""
    whole = whole_of(plans, .3)
    kind = dict(pitch=3.05, rows=[dict(y=.7, high=1.1, wide=1.1, frame=0), dict(y=3.0, high=2.5, wide=1.35), dict(y=6.8, high=2.1, wide=1.25), dict(y=10.1, high=1.9, wide=1.2), dict(y=14.4, high=1.4, wide=1.2, frame=.1)], ledges=[(2.2, .3, .2), (12.7, .35, .3), (13.05, .3, .75), (16.4, .4, .4)], finish=TRAVERTINE, trim=TRAVERTINE, rough=[(.1, 2.2, .7)])
    blind = lambda p, n, l: dict(kind, rows=[]) if abs(n[1]) > .7 and l > 5 else kind
    block(m, whole, site, blind, 16.6, FLAT, court=None)
    F, l = between((-.1, 21.4), (-15.2, 21.4))
    m.block(F, -5.2, 5.2, -1.5, 2.4, 0, 3.0, TRAVERTINE)
    for x in (-3.5, -1.2, 1.2, 3.5):
        column(m, F.at([x, 2.4], 2.4), .42, 7.4, TRAVERTINE)
        m.block(F, x - .62, x + .62, 9.35, 9.8, 1.85, 3.0, TRAVERTINE)
    m.block(F, -4.4, 4.4, 9.8, 11.0, 0, 3.0, TRAVERTINE)
    m.ledge(F, -4.5, 4.5, 11.0, .35, 3.0, .45, TRAVERTINE)
    since = len(m.f)
    pediment(m, F, 0, 11.3, 4.7, 1.7, 3.1, 3.1)
    for i in range(since, len(m.f)):
        m.f[i] = np.where(m.f[i] == STONE, TRAVERTINE, m.f[i])
    m.buds(F.at([[0, 11.95]], [3.2]), arr((.28, .22, .45)), TRAVERTINE)                       # the owl
    q = box(-1.0, 2.5, 1.0, 6.6)
    m.relief(F, q.buffer(.3, join_style="mitre").difference(q), 0, .16, TRAVERTINE)
    m.relief(F, q, 0, .04, CLAY)
    n, w = 7, 1.6
    for k in range(n):                                                                         # steps to both sides of the landing
        for e in (-1, 1):
            m.block(F, e * (5.2 + (k + .5) * .34) - .17, e * (5.2 + (k + .5) * .34) + .17, -1.5, 2.4 * (1 - (k + 1) / (n + 1)), 1.0, 3.0, TRAVERTINE)
    for e in (-1, 1):
        m.lathe(F.at([e * 4.8, 2.4], 2.6), [(.2, 0), (.2, .3), (.42, .7), (.48, 1.2)], 10, GATE_GREEN)
    G, l = between((0, -21.4), (0, 21.4))
    a = F.at([[-5.2 - 2.4, 0], [5.2 + 2.4, 0], [5.2 + 2.4, 0], [-5.2 - 2.4, 0]], arr(0, 0, 3.0, 3.0))[:, :2]
    return whole.union(Polygon(a).buffer(0))


def cite_cuba(m, plans, site):
    """Fondation Rosa Abreu de Grancher (1932), Cuba's: the front of a colonial church on Boulevard Jourdan, with six great men in medallions."""
    whole = whole_of(plans, .4)
    kind = dict(pitch=3.3, rows=[dict(y=.7, high=1.0, wide=1.0, frame=0), dict(y=2.6, high=3.4, wide=1.9, top="arch", fill="iron", frame=.3), dict(y=7.6, high=2.1, wide=1.3, rail=1, out=.5), dict(y=11.1, high=2.1, wide=1.3)], ledges=[(1.9, .3, .2), (6.7, .3, .25), (14.2, .35, .3), (14.55, .3, 1.0)], rail=.9, order=[(1.9, 6.7, .7, .12, "strip")])
    block(m, whole, site, lambda p, n, l: dict(kind, rows=[], order=[], rail=0, ledges=[(1.9, .3, .2), (14.2, .35, .3), (14.55, .3, .8)]) if n[0] > .7 and l > 4 and p[0] > -6 else kind, 15.0, FLAT, court=None)
    F, l = between((0, -9.0), (0, 8.9))
    F0 = F
    F = F.moved(z=-.05)
    top = Polygon([(-l / 2, 14.6), (l / 2, 14.6), (l / 2, 15.6), (4.6, 15.6), *[(3.9 * np.cos(t), 15.8 + 2.6 * np.sin(t)) for t in np.linspace(0, np.pi, 13)], (-4.6, 15.6), (-l / 2, 15.6)])
    m.relief(F, top, -.6, .05, back=True)
    m.relief(F, LineString([(4.6, 15.6), *[(3.9 * np.cos(t), 15.8 + 2.6 * np.sin(t)) for t in np.linspace(0, np.pi, 13)], (-4.6, 15.6)]).buffer(.16), -.7, .3, back=True)
    for e in (-1, 1):
        balustrade(m, F, min(e * 4.8, e * 8.9), max(e * 4.8, e * 8.9), 15.6, .8, -.1, 2)
        for y in (4.0, 8.0, 12.0):
            medallion(m, F, e * 6.3, y, 1.0)
        for x in (1.75, 2.6):                                                                 # the portal: two pairs of columns under a broken gable
            m.block(F, e * x - .42, e * x + .42, .4, 2.0, 0, .95)
            column(m, F.at([e * x, 2.0], .5), .3, 4.0)
            m.lathe(F.at([e * x, 7.1], .5), [(.3, 0), (.18, .3), (.3, .7), (.12, 1.2), (0, 1.5)], 8, STONE)
        m.relief(F, Polygon([(e * 3.2, 6.7), (e * .9, 8.0), (e * .9, 8.45), (e * 3.4, 7.05)]).buffer(0), 0, .9, back=True)
        figure(m, F, e * 1.0, 9.6, .3, 1.3, "putto", luck=e > 0)
    m.block(F, -3.2, 3.2, 6.0, 6.7, 0, 1.0)
    m.ledge(F, -3.3, 3.3, 6.6, .3, 1.0, .25)
    q = box(-1.05, .4, 1.05, 5.4)
    m.relief(F, q.buffer(.2, join_style="mitre").difference(q), 0, .3)
    FR.filling(m, F.moved(z=.3), q, 0, .4, 2.1, 5.0, "iron", 0, .2)
    q = box(-.75, 8.9, .75, 11.3)
    m.relief(F, q.buffer(.35, join_style="mitre").difference(q), 0, .22)
    m.relief(F, q, 0, .03, GLASS)
    FR.railing(m, F, -1.2, 1.2, 8.8, .9, 0, .6)
    pediment(m, F, 0, 11.7, 1.6, .7, .3, .4)
    medallion(m, F, 0, 16.7, 1.0)
    steps(m, F0, 3.4, .4, .36, 3, flat=1.6)
    return whole


def medallion(m, F, x, y, r, finish=STONE):
    """A head in profile in a round frame."""
    q = disc(x, y, r, 6)
    m.relief(F, q.difference(disc(x, y, r * .78, 6)), 0, .2, finish)
    m.relief(F, disc(x, y, r * .8, 6), 0, .05, finish)
    k = r * .62
    head = Polygon([(x - .55 * k, y - k), (x + .7 * k, y - k), (x + .35 * k, y - .45 * k), (x + .42 * k, y - .2 * k), (x + .72 * k, y - .1 * k), (x + .66 * k, y + .15 * k), (x + .8 * k, y + .2 * k), (x + .6 * k, y + .8 * k), (x + .1 * k, y + k), (x - .5 * k, y + .75 * k), (x - .65 * k, y + .1 * k), (x - .4 * k, y - .4 * k)])
    m.relief(F, head, .05, .17, finish)


def cite_asie(m, plans, site):
    """The house of Indochina (1930), later Southeast Asia's: white and yellow walls, tiled eaves that curl up at the corners, and a pagoda roof on the tower at the crossing."""
    whole = whole_of(plans, .4)
    south, north = part_of(whole, -14.7, 17.2, 1, 30), part_of(whole, -14.4, -20.6, 1, -5.4)
    wing = part_of(whole, -40, -20.6, -14.4, 5)
    low = part_of(whole, -14.6, -30, 1, -20.6)
    kind = dict(pitch=2.9, rows=[dict(y=.8, high=1.0, wide=1.5, frame=0), dict(y=3.0, high=1.7, wide=1.5, frame=.1), dict(y=6.1, high=1.6, wide=1.4, frame=.1), dict(y=9.2, high=1.6, wide=1.4, frame=.1), dict(y=12.2, high=1.5, wide=1.4, frame=.1)], ledges=[(2.2, .25, .15), (5.1, .5, .1), (8.2, .5, .1), (11.3, .5, .1), (14.1, .5, .15)], finish=MAIZE, trim=PAINT)
    tall = dict(kind, pitch=1.9, rows=[*(dict(r, wide=.7) for r in kind["rows"]), dict(y=16.4, high=1.4, wide=.8, frame=.1)], finish=PAINT)
    since = len(m.f)
    block(m, whole, site, kind, 14.6, hip(14.6, 17.5, 6.2, .1), [(south, 18.2, None, tall), (north, 21.0, None, dict(tall, rows=[*tall["rows"], dict(y=18.8, high=1.4, wide=.8, frame=.1)], ledges=[*kind["ledges"], (18.0, .5, .15)])), (low, 12.0, FLAT, kind), (wing, 15.0, hip(15.0, 17.2, 6), kind)], court=None, bare=2.4)
    tiled(m, since)
    for g, y, rise in ((south, 15.0, .6), (north, 15.0, .6)):
        curled(m, g, y, 1.0, .9, None)
    curled(m, south, 18.2, 1.1, 1.0, 1.4)
    curled(m, north, 21.0, 1.2, 1.4, 3.2)
    for a, b in (((0.0, -5.6), (0.0, 17.3)),):                                               # red railings on the ground
        F, l = between((-1.7, a[1]), (-1.7, b[1]))
        c = F.at(arr((-l / 2, 5.6), (l / 2, 5.6), (l / 2, 5.15), (-l / 2, 5.15)), arr(0, 0, 1.2, 1.2))
        plane(m, c, TILE)
        for y in (1.0, 1.35, 1.7, 2.05):
            m.block(F, -l / 2, l / 2, y, y + .08, 1.0, 1.08, CLAY)
        for x in np.arange(-l / 2, l / 2, .55):
            m.block(F, x - .04, x + .04, .3, 2.1, 1.0, 1.08, CLAY)
        for x in np.linspace(-l / 2 + .2, l / 2 - .2, 7):
            m.block(F, x - .12, x + .12, 0, 5.2, .95, 1.15, PAINT)
    return whole


def curled(m, g, y, out, rise, top, cover=TILE, thick=.2):
    """Eaves of tiles around a tower whose corners curl up. top: how high the roof rises above them, None for a mere skirt."""
    x0, y0, x1, y1 = g.bounds
    c, a, b = arr((x0 + x1) / 2, (y0 + y1) / 2), (x1 - x0) / 2, (y1 - y0) / 2
    t = np.linspace(-1, 1, 9)
    lift = rise * np.abs(t) ** 3 * .75
    for F_u, F_v, p, q in ((arr(1, 0), arr(0, 1), a, b), (arr(0, 1), arr(-1, 0), b, a), (arr(-1, 0), arr(0, -1), a, b), (arr(0, -1), arr(1, 0), b, a)):
        outer = np.array([[*(c + F_u * (p + out) + F_v * (s * (q + out))), y + l_] for s, l_ in zip(t, lift)])
        k = .0 if top is None else .55 * min(a, b) + out
        inner = np.array([[*(c + F_u * (p - k) + F_v * (s * (q - k if top is not None else q))), y + (.75 if top is None else top)] for s in t])
        steps_ = [outer, outer * .55 + inner * .45 - UP * .16 * (1 if top is None else top), inner]
        for e, f in zip(steps_[:-1], steps_[1:]):
            quad = np.stack([e[:-1], e[1:], f[1:], f[:-1]], axis=1)
            n = np.cross(quad[:, 1] - quad[:, 0], quad[:, 3] - quad[:, 0])
            n /= np.linalg.norm(n, axis=1)[:, None]
            n = np.where(n[:, 2:] < 0, -n, n)
            m.quads(quad, n, cover)
        under = np.stack([outer[:-1], outer[1:], np.array([[*(c + F_u * p + F_v * (s * q)), y + .05] for s in t])[1:], np.array([[*(c + F_u * p + F_v * (s * q)), y + .05] for s in t])[:-1]], axis=1)
        m.quads(under[:, ::-1] - UP * thick, np.tile(-UP, (len(under), 1)), PAINT)
        rim = np.stack([outer[:-1] - UP * thick, outer[1:] - UP * thick, outer[1:], outer[:-1]], axis=1)
        m.quads(rim, np.tile([*F_u, 0], (len(rim), 1)), PAINT)
    if top is not None:
        k = .55 * min(a, b) + out
        LV.flat(m, box(c[0] - (a - k), c[1] - (b - k), c[0] + (a - k), c[1] + (b - k)), y + top)
        for s in (-1, 1):
            m.lathe((c[0], c[1] + s * (b - k), y + top), [(.3, 0), (.3, .3), (.14, .6), (.2, .9), (0, 1.3)], 8, PAINT)
        m.block(Frame((c[0], c[1], 0), (1, 0, 0)), -(b - k), b - k, y + top, y + top + .35, -.15, .15, PAINT)


def cite_hollande(m, plans, site):
    """Collège néerlandais, by Willem Dudok (1938): smooth pale blocks around a court, long bands of windows and a slender tower."""
    P = {k[-6:]: g for k, g in plans.items()}
    whole = whole_of(plans, .3)
    tower = box(-12.9, -16.2, -8.3, -8.0)
    front_ = part_of(whole, -14.4, -8.2, -3.9, 20)
    east = part_of(whole, -8.35, -13, -1.6, -8.0).union(part_of(whole, -4.0, -13, 0.2, 14))
    rear = part_of(whole, -50, -20, -37.9, 13.8)
    court = box(-29.4, -5.2, -14.6, 6.6)
    north = part_of(whole, -50, 13.6, -14.4, 20)
    low = part_of(whole, -38, -20, -12.8, -13.4)
    cream = dict(finish=CREAM, trim=CREAM)
    band = dict(storey=3.4, pitch=1.35, y=1.1, high=1.45, holes=((0, 1.2),), deep=.15, wall=CREAM, glass=GLASS, sash=PAINT, bars=1, shade=.2, head=.7, crown=(.3, .12, CREAM), ground=1.5, foot=("wall", UMBER))
    shell(m, [(court.intersection(whole), 4.4, FLAT, dressed(m, band)), (front_, 24.9, FLAT, dressed(m, lambda p, n, l: dict(band, storey=25, y=11.0, high=8.5, pitch=1.9, holes=((0, 1.35),), bars=0, edge=2.0) if n[0] > .7 and l > 9 else dict(band, edge=1.5))), (rear, 9.6, FLAT, dressed(m, band)),
              (east, 18.2, FLAT, dressed(m, dict(band, edge=1.0))), (north, 19.7, FLAT, dressed(m, dict(band, edge=2.0))), (low, 6.6, FLAT, dressed(m, band)),
              (whole.difference(shapely.union_all([tower, front_, east, rear, court, north, low]).buffer(.01)), 17.7, FLAT, dressed(m, band)), (tower, 32.0, FLAT, dressed(m, lambda p, n, l: dict(band, storey=40, y=3, high=27, pitch=l, holes=((l * .3, .9),), bars=0) if n[0] > .7 else dict(band, storey=40, panel=(1.0, CREAM), panel_at=0)))])
    F, l = between((-8.2, -16.2), (-8.2, -8))
    m.block(F, -4.0, 6.0, 3.2, 3.6, 6.0, 9.4, CREAM)
    steps(m, between((-.2, -17.6), (-.2, -11.8))[0], 2.6, .9, .34, 5, CONCRETE)
    return whole


def cite_provinces(m, plans, site):
    """Three houses that share one number in the register: the Maison des Provinces de France (1933), brick and slate around a court, Armenia's (1930) to its left and Monaco's (1937) to its right, seen from the park."""
    P = {k[-6:]: g for k, g in plans.items()}
    whole = whole_of(plans, .4)
    hall = P["914978"] if "914978" in P else part_of(whole, -29, -9, -15, 14)
    armen, monaco = part_of(whole, -60, -70, 9, -44.6), part_of(whole, -60, 43.0, 9, 80)
    link = part_of(whole, -60, -44.7, 9, -31.4)
    mine = whole.difference(shapely.union_all([armen, monaco, link, hall]).buffer(.02))
    main = shapely.union_all([part_of(mine, -60, -32, 9, -16.6), part_of(mine, -60, 17.0, 9, 33), part_of(mine, -60, -32, -31.0, 33)])
    rest = mine.difference(main.buffer(.02))
    brick = dict(pitch=2.9, rows=[dict(y=1.2, high=2.4, wide=1.3, frame=.2), *(dict(y=y, high=1.9, wide=1.25, frame=.0) for y in (5.4, 8.7, 12.0, 15.3)), dict(y=18.4, high=1.4, wide=1.25, frame=0)], finish=OCHRE, trim=BRICK, quoins=.8, chains=.32, ledges=[(4.6, .25, .12), (17.7, .25, .15), (20.3, .4, .5)], base=4.6)
    block(m, main, site, brick, 20.7, [(.35, 20.95), (2.6, 26.0), (6.9, 28.2)], court=None)
    gabled(m, main, 20.5, 4.4, 6.2, 5.2, 9, only=lambda F, l: l < 18 or F.n[0] > .7, kind="scallop", finish=OCHRE, trim=STONE, back=3.4, hole=(1.3, 1.9), coping=.22)
    for F, l in edges(main, 18):
        for x in np.arange(-l / 2 + 4, l / 2 - 3, 5.8):
            FR.dormer(m, F, x, 21.0, 1.3, 2.0, "zinc", -.5, 0, STONE)
    chimneys(m, [(u, v, (0, 1), 1.8) for v in (-24.4, 24.8) for u in (-3.4, -16, -28)], 25, 31.0)
    block(m, hall, site, dict(pitch=3.4, rows=[dict(y=.7, high=5.4, wide=2.0, fill="fine")], ledges=[(7.2, .4, .4)], order=[(.2, 7.2, .8, .3, "strip")], rail=.9), 8.6, FLAT, court=None)
    if rest.area > 9:
        block(m, rest, site, dict(brick, rows=brick["rows"][:1], ledges=[(4.6, .25, .2)]), 5.2, FLAT, court=None)
    # Armenia: a steep gable to the park, rough stone and an arched porch.
    stone = dict(pitch=3.0, rows=[dict(y=1.0, high=2.4, wide=1.3, top="arch"), *(dict(y=y, high=1.9, wide=1.15) for y in (4.6, 7.8, 11.0, 14.2))], ledges=[(3.9, .3, .2), (16.6, .4, .45)], rough=[(.2, 3.8, .7)])
    since = len(m.f)
    block(m, armen, site, stone, 17.1, hip(17.1, 20.4, 6.2), court=None)
    block(m, link, site, dict(stone, rows=stone["rows"][:2], ledges=[(8.4, .3, .3)]), 9.4, FLAT, court=None)
    tiled(m, since)
    u, v0, v1 = armen.bounds[2], -57.6, -45.4
    F, l = between((-7.2, v0), (-7.2, v1))
    gablet(m, F, 0, l - .8, 16.6, 6.4, "plain", STONE, STONE, TILE, 9.0, (1.4, 2.6), 1.0, top="arch", z=.3)
    m.relief(F, box(-l / 2 + .4, -1.5, l / 2 - .4, 16.7), -.4, .28)
    for y in (4.6, 7.8, 11.0, 14.2):
        for x in (-3.6, 0, 3.6):
            FR.filling(m, F, box(x - .6, y, x + .6, y + 1.9), x, y, 1.2, 1.9, "win", .33, .02)
            m.relief(F, box(x - .8, y - .2, x + .8, y + 2.1).difference(box(x - .6, y, x + .6, y + 1.9)), .28, .4)
    q = round_top(1.8, 2.7, 0, .3)
    m.relief(F, Polygon([(-1.9, -1), (1.9, -1), (1.9, 3.0), (0, 4.6), (-1.9, 3.0)]).difference(q), -.2, 1.6, back=True)
    m.relief(F, q, .3, .42, WOOD)
    for e in (-1, 1):
        plane(m, F.at(arr((0, 4.75), (e * 2.15, 2.95), (e * 2.15, 2.95), (0, 4.75)), arr(1.8, 1.8, .2, .2)), TILE)
    # Monaco: a palace of stone with a taller corner.
    pale = dict(pitch=3.3, rows=[dict(y=1.0, high=2.6, wide=1.4, top="arch"), dict(y=5.2, high=2.2, wide=1.3, crown="flat"), dict(y=8.8, high=2.1, wide=1.3), dict(y=12.2, high=1.9, wide=1.3), dict(y=15.5, high=1.5, wide=1.2)], ledges=[(4.2, .35, .25), (14.8, .25, .15), (17.7, .55, .85)], rough=[(.2, 4.1, .75)], quoins=.8, finish=TRAVERTINE)
    since = len(m.f)
    corner = part_of(monaco, -60, 40, -26.4, 80)
    block(m, monaco, site, pale, 18.4, hip(18.4, 21.4, 7.2), [(corner, 21.8, hip(21.8, 25.2, 6.6), dict(pale, rows=[*pale["rows"], dict(y=18.8, high=1.6, wide=1.2)], ledges=[*pale["ledges"][:-1], (17.7, .3, .2), (21.1, .55, .85)]))], court=None)
    tiled(m, since)
    F, l = between((monaco.intersection(box(-30, 50, 9, 58)).bounds[2], 49.0), (monaco.intersection(box(-30, 50, 9, 58)).bounds[2], 59.0))
    door(m, F, 0, 1.8, .3, 2.9)
    return whole


# --- To the east -------------------------------------------------------------------------------------------------------------------------------------

def cite_usa(m, plans, site):
    """Fondation des Etats-Unis (1930): ochre brick with white arches and bands, bay windows at the corners, and a low hall for concerts in the court."""
    whole = whole_of(plans, .4)
    main, hall = part_of(whole, -12.7, -28.0, 1, 27.6), part_of(whole, -22.8, -16.3, -12.6, 9.3)
    white = dict(finish=OCHRE, trim=PAINT)
    kind = dict(white, pitch=2.9, rows=[dict(y=.9, high=2.5, wide=1.6, top="arch", frame=.32), *(dict(y=y, high=1.8, wide=1.35, frame=.1) for y in (4.7, 7.9, 11.1)), dict(y=14.4, high=2.1, wide=1.35, top="arch", frame=.3)], ledges=[(.3, .3, .08), (3.95, .5, .06), (13.6, .55, .06), (17.3, .45, .45)])
    block(m, whole, site, kind, 17.8, FLAT, [(main, 17.8, [(.35, 18.05), (1.5, 20.9), (5.9, 24.6)], dict(kind, dormers=dict(kind="zinc", y=.5, wide=1.5, high=1.7, every=1, inner=True))), (hall, 7.7, FLAT, dict(white, pitch=3.0, rows=[dict(y=.8, high=4.6, wide=2.1, fill="fine", frame=.3)], ledges=[(6.7, .6, .35)], rail=1.0))], court=None)
    F, l = between((0, -27), (0, 27))
    x = 0.0
    for a in (-6, -2, 2, 6):
        m.block(F, a - .35, a + .35, 0, 4.4, 0, .5, PAINT)
    m.block(F, -6.6, 6.6, 4.4, 5.3, 0, .8, PAINT)
    for a in (-4, 0, 4):
        q = box(a - 1.0, .8, a + 1.0, 3.9)
        m.relief(F, q, .0, .06, GATE_GREEN)
        FR.flat_quads(m, F, [(a - .7, 1.4, a - .1, 3.6), (a + .1, 1.4, a + .7, 3.6)], .08, GLASS)
    signs(m, F, "FONDATION DES ETATS UNIS", 0, 4.6, .46, z=.8)
    steps(m, F, 6.4, .8, .36, 5, flat=1.4)
    return whole


def cite_mexique(m, plans, site):
    """Maison du Mexique (1953): a slab of pale stone with ribbons of windows, a strip of black and orange panes at both ends, and a hall whose wall carries figures cut like those of old codices."""
    P = {k[-6:]: g for k, g in plans.items()}
    slab = P["237891"]
    ribbon = dict(storey=3.15, pitch=2.9, y=.95, high=1.35, holes=((0, 2.72),), deep=.18, wall=TRAVERTINE, glass=GLASS, sash=DARK, bars=1, shade=.3, head=.9, crown=(.2, 0, None), ground=4.4, foot=("glass", .5, 2.9, TRAVERTINE))
    hall = dict(storey=4.4, pitch=2.4, y=.3, high=3.3, holes=((0, 2.2),), deep=.15, wall=TRAVERTINE, glass=GLASS, sash=DARK, bars=0, shade=0, head=.5, crown=(.4, .2, TRAVERTINE))
    blind = dict(storey=30, pitch=99, wall=TRAVERTINE, crown=(.2, 0, None))
    parts = [(slab, 20.6, FLAT, dressed(m, lambda p, n, l: blind if l < 9 else ribbon)), (P["237896"], 7.6, FLAT, dressed(m, lambda p, n, l: dict(hall, ground=3.6, storey=4, holes=((0, .01),), foot=("glass", .8, 2.4, TRAVERTINE)))),
             (P["237897"], 11.9, FLAT, dressed(m, dict(ribbon, ground=3.0)))] + [(P[k], h, FLAT, dressed(m, hall)) for k, h in (("237895", 5.1), ("912518", 4.8), ("237894", 4.7)) if k in P]
    shell(m, parts)
    for F, l in edges(slab, 4):
        if l < 9:
            B = Board(m, F)
            x = l / 2 - 1.6
            for k, y in enumerate(np.arange(5.0, 20.2, 1.02)):
                B.flat(x - .8, x + .8, y, y + .98, .02, SCARLET if k % 3 == 2 else GLASS)
            B.bar(x - .95, x - .8, 4.8, 20.4, 0, .1, DARK, caps=False)
            B.bar(x + .8, x + .95, 4.8, 20.4, 0, .1, DARK, caps=False)
            if F.n[0] > 0:
                signs(m, F, "MEXICO", -.95, 17.8, .72)
    for F, l in edges(P["237896"], 9):                                                                    # the frieze
        for k, x in enumerate(np.arange(-l / 2 + 1.0, l / 2 - .8, 1.15)):
            y = 4.4 + .25 * (k % 3)
            for q in (disc(x, y + 2.0, .28, 3), box(x - .34, y + .7, x + .34, y + 1.7), box(x - .36, y, x - .1, y + .7), box(x + .1, y, x + .36, y + .7), box(x + .3, y + 1.3, x + .7, y + 1.5)):
                m.relief(F, q, .0, .05, ROSE, sides=False)
    return shapely.union_all(list(P.values())).buffer(.05).buffer(-.05)


def cite_franco(m, plans, site):
    """Collège franco-britannique (1937): dark red brick, white windows and one pointed gable beside the other."""
    whole = whole_of(plans, .5)
    kind = dict(pitch=2.9, rows=[dict(y=y, high=1.7, wide=1.5, frame=.13, fill="fine") for y in (1.0, 4.4, 7.7, 11.0, 14.2)], ledges=[(.4, .3, .1), (3.6, .22, .07), (16.9, .3, .3)], finish=UMBER, trim=PAINT)
    west = part_of(whole, -70, -40, -46.4, 40)
    since = len(m.f)
    block(m, whole, site, kind, 17.3, hip(17.3, 22.0, 6.2), [(west, 17.3, hip(17.3, 24.8, 7.2), kind)], court=kind)
    gabled(m, whole, 17.0, 5.6, 5.0, 6.4, 5.0, finish=UMBER, trim=PAINT, back=4.6, hole=(1.5, 1.6), at=.8, coping=.2, fill="fine")
    tiled(m, since, BROWN)
    F, l = between((-46.0, 8.0), (-22.0, 8.0))
    F = F.moved(z=.25)
    q = round_top(2.4, 4.0, 0, .9)
    m.relief(F, box(-3.0, -1, 3.0, 6.4).difference(q), -.3, .3, UMBER)
    m.relief(F, q.buffer(.4).difference(q).intersection(box(-3, .9, 3, 9)), .2, .42, PAINT)
    m.relief(F, q, .0, .1, IRON)
    m.block(F, -3.1, 3.1, 6.4, 6.7, -.3, .5, PAINT)
    steps(m, F.moved(z=.3), 2.6, .9, .36, 6, UMBER)
    for u, v in ((-54.4, -14), (-54.4, 0), (-54.4, 13), (-14, -10), (-14, 6)):
        FR.chimney(m, u, v, (0, 1), 2.1, 20, 27.0, finish=UMBER)
    return whole


def cite_belgique(m, plans, site):
    """Fondation Biermans-Lapôtre (1927), of Belgium and Luxembourg: brick and stone, stepped gables, and a clock between two turrets."""
    whole = whole_of(plans, .4)
    kind = dict(pitch=3.0, rows=[dict(y=1.0, high=2.6, wide=1.5, top="arch"), *(dict(y=y, high=2.0, wide=1.3) for y in (5.4, 8.8, 12.1)), dict(y=15.3, high=1.8, wide=1.3)], ledges=[(4.5, .35, .22), (14.6, .25, .15), (17.4, .3, .2), (18.0, .5, .6)], finish=BRICK, quoins=.9, chains=.26, base=4.5, rough=[(.2, 4.4, .6)], dormers=dict(kind="stone", y=.4, wide=1.35, high=2.1, every=2, inner=True))
    block(m, whole, site, kind, 18.6, [(.4, 18.85), (2.6, 23.6), (6.6, 26.4)], court=kind)
    for a, b, w in (((-9.8, -7.0), (-9.8, 6.0), 7.4), ((-24.3, 6.0), (-24.3, -7.0), 7.4)):
        F, l = between(a, b)
        front_ = a[0] > -20
        F = F.moved(z=.5)
        stone = STONE if front_ else BRICK
        m.relief(F, box(-w / 2, 14.6, w / 2, 19.0), -1.2, .0, STONE, back=True)
        gablet(m, F, 0, w, 19.0, 7.6, "step", BRICK, STONE, SLATE, 6.0, (1.7, 2.6), 1.2 if not front_ else .4, top="arch", coping=.13, z=0)
        if front_:
            FR.dial(m, F, 0, 23.7, 1.15, .06)
            m.block(F, -w / 2, w / 2, 14.3, 14.6, -.6, 1.2)
            balustrade(m, F, -w / 2, w / 2, 14.6, .9, 1.1, 2.4)
            for e in (-1, 1):
                at = F.at(arr((e * (w / 2 + .6), 0)), -.2)[0]
                m.lathe((at[0], at[1], 0), [(.1, 12.6), (.95, 14.4), (1.15, 14.6), (1.15, 20.6), (1.4, 20.8), (1.4, 21.1), (.7, 23.4), (.06, 26.4), (0, 26.6)], 12, STONE)
                m.lathe((at[0], at[1], 0), [(1.45, 21.1), (.75, 23.4), (.08, 26.5)], 12, SLATE)
        q = round_top(2.6, 4.4, 0, .5)
        m.relief(F, box(-3.4, -1, 3.4, 6.6).difference(q), -.6, .35)
        m.relief(F, q.buffer(.45).difference(q).intersection(box(-3, .5, 3, 9)), .3, .5)
        FR.filling(m, F, q, 0, .5, 2.6, 4.4, "door", .3, .3)
        for e in (-1, 1):
            figure(m, F, e * 2.35, 1.6, .45, 2.9, "gown_rest", luck=e > 0)
        m.ledge(F, -3.5, 3.5, 6.6, .4, .35, .35)
        steps(m, F.moved(z=.35), 2.6, .5, .36, 3)
    gabled(m, whole, 18.4, 6.4, 7.0, 13, 11, only=lambda F, l: l < 15, kind="step", finish=BRICK, trim=STONE, back=5.0, hole=(1.4, 2.2), at=1.0, coping=.12, top="arch", z=.25)
    return whole


def cite_espagne(m, plans, site):
    """Colegio de España (1935): four towers with an open storey and four pinnacles each, after the palace of Monterrey in Salamanca."""
    whole = whole_of(plans, .4)
    kind = dict(pitch=3.0, rows=[dict(y=1.0, high=2.2, wide=1.3, top="arch"), *(dict(y=y, high=1.9, wide=1.1) for y in (4.7, 7.9, 11.1, 14.3)), dict(y=17.6, high=1.5, wide=1.1)], ledges=[(3.9, .3, .2), (16.9, .25, .15), (20.3, .5, .55)])
    towers = [part_of(whole, *b) for b in ((-35.1, -21, -25.8, -11.8), (-35.1, 8.4, -25.8, 17.8), (-11.3, -21, -2.0, -11.8), (-11.3, 8.4, 1, 21.2))]
    loggia = dict(kind, rows=[*kind["rows"][:-1], dict(y=17.6, high=1.5, wide=1.1), dict(y=20.9, high=2.3, wide=1.5, top="arch", frame=.2)], ledges=[*kind["ledges"][:2], (20.0, .35, .3), (23.7, .5, .55)], pitch=2.7, rail=.9)
    block(m, whole, site, kind, 20.8, hip(20.8, 23.9, 4.6), [(g, 24.2, FLAT, loggia) for g in towers], court=None, bare=2.4)
    for g in towers:
        x0, y0, x1, y1 = g.bounds
        for u in (x0 + .3, x1 - .3):
            for v in (y0 + .3, y1 - .3):
                m.lathe((u, v, 24.2), [(.5, 0), (.5, 1.2), (.32, 1.3), (.22, 1.8), (.34, 2.1), (.12, 3.0), (.2, 3.2), (0, 3.6)], 4, STONE, True, np.pi / 4)
    F, l = between((-2.3, -11.0), (-2.3, 8.0))
    q = round_top(2.2, 3.6, 0, .5)
    m.relief(F, box(-2.6, 0, 2.6, 6.0).difference(q), 0, .3)
    m.relief(F, q, 0, .08, WOOD)
    for e in (-1, 1):
        column(m, F.at([e * 1.9, .5], .55), .24, 4.4)
    m.ledge(F, -2.8, 2.8, 5.0, .4, .5, .35)
    m.relief(F, box(-1.4, 6.0, 1.4, 8.6), 0, .22)
    figures_shield(m, F, 0, 7.3, 1.0)
    steps(m, F, 2.8, .5, .36, 3)
    return whole


def figures_shield(m, F, x, y, r, finish=STONE):
    q = Polygon([(x - r * .7, y + r * .9), (x + r * .7, y + r * .9), (x + r * .7, y - r * .1), (x, y - r), (x - r * .7, y - r * .1)])
    m.relief(F, q, .22, .36, finish)
    m.relief(F, box(x - .04, y - r * .8, x + .04, y + r * .9).union(box(x - r * .7, y, x + r * .7, y + .08)), .36, .4, finish)


def cite_suede(m, plans, site):
    """Maison des étudiants suédois (1931): a small manor of pale plaster with blue shutters under a high roof of brown tiles."""
    whole = whole_of(plans, .3)
    body = part_of(whole, -20, -9, -2.0, 9)
    kind = dict(pitch=2.9, rows=[dict(y=.5, high=2.5, wide=1.25, frame=.1, shutters=BLUE), *(dict(y=y, high=1.9, wide=1.15, frame=.1) for y in (4.6, 7.9, 11.2))], ledges=[(.0, .4, .08), (14.0, .55, .5)], finish=CREAM, trim=PAINT, dormers=dict(kind="round", y=1.0, wide=1.5, high=1.6, every=2, start=1, inner=True))
    since = len(m.f)
    block(m, whole, site, kind, 14.6, [(.45, 14.85), (3.6, 19.8), (7.4, 21.0)], [(whole.difference(body.buffer(.01)), 3.9, FLAT, dict(kind, dormers=()))], court=None)
    tiled(m, since, BROWN, 14.5)
    F, l = between((-.1, -4.4), (-.1, 4.4))
    door(m, F, 0, 1.4, .3, 2.7, BLUE, PAINT)
    FR.railing(m, F, -l / 2, l / 2, 4.0, .9, 0, .05, ends=False, slab=False)
    signs(m, between((-2.1, -8), (-2.1, 8))[0], "SUEDE", 0, 7.15, .45)
    steps(m, F, 1.6, .3, .34, 2)
    chimneys(m, [(-11, -4.6, (1, 0), 1.6), (-11, 4.6, (1, 0), 1.6)], 19, 22.0)
    return whole


def cite_danemark(m, plans, site):
    """Fondation danoise (1932): brown brick, white windows, and a roof whose eaves hang far over them."""
    whole = whole_of(plans, .3)
    kind = dict(bays=7, pitch=3.1, rows=[dict(y=y, high=2.0, wide=1.35, frame=.17) for y in (1.0, 4.6, 8.0, 11.4, 14.8)], finish=UMBER, trim=PAINT, ledges=[(.2, .35, .05)])
    side = dict(kind, bays=2, rows=[dict(r, wide=1.1) for r in kind["rows"]])
    block(m, whole, site, lambda p, n, l: kind if l > 16 else side, 18.2, None, court=None)
    overhang(m, whole, 18.0, [(1.0, 18.9), (8.1, 23.0)], 1.1)
    F, l = between((0, -11), (0, 11))
    door(m, F, 0, 1.5, .55, 2.9, PAINT, PAINT)
    steps(m, F, 2.2, .55, .36, 4)
    m.relief(F, disc(0, 4.35, .62, 6), 0, .08, PAINT)
    m.relief(F, Polygon([(-.25, 4.2), (.1, 4.15), (.35, 4.5), (.05, 4.42), (-.1, 4.65), (-.12, 4.38)]), .08, .1, IRON)
    for x in (-l / 2 + l / 7 * 2.5, l / 2 - l / 7 * 2.5):
        gablet(m, F.moved(z=-1.6), x, 2.2, 19.0, 1.7, "plain", PAINT, PAINT, TILE, 3.0, (1.1, .75), .25, coping=.12)
    for v, e in ((11.0, 1), (-11.0, -1)):                                                    # balconies between two walls
        G, l = between((-4.6, v), (-9.4, v)) if e > 0 else between((-9.4, v), (-4.6, v))
        for y in (4.4, 7.8, 11.2, 14.6, 17.8):
            m.block(G, -l / 2, l / 2, y - .2, y + .8, 0, 1.1, PAINT)
        B = Board(m, G)
        B.flat(-l / 2 + .3, l / 2 - .3, .4, 18.0, .03, GLASS)
        gablet(m, G.moved(z=.9), 0, 5.4, 18.4, 2.6, "plain", PAINT, PAINT, TILE, 4.0, (1.4, 1.0), .4, coping=.14)
    return whole


def cite_norvege(m, plans, site):
    """Maison de Norvège (1954): brown brick under a flat roof, with a rounded stair tower."""
    P = {k[-6:]: g for k, g in plans.items()}
    whole = whole_of(plans, .3)
    kind = dict(pitch=3.0, rows=[dict(y=y, high=1.6, wide=1.6, frame=.1) for y in (1.1, 4.2, 7.3, 10.4, 13.4)], finish=UMBER, trim=PAINT, ledges=[(15.8, .3, .4)])
    low = P.get("912626", Polygon())
    block(m, whole, site, lambda p, n, l: kind, 16.1, FLAT, [(low.intersection(whole), 4.2, FLAT, dict(kind, rows=[dict(y=.4, high=2.8, wide=2.4)], ledges=[(3.8, .35, .5)]))] if low.area > 5 else [], court=None)
    m.lathe((-7.0, 21.0, 0), [(2.6, -1), (2.6, 17.6), (0, 17.6)], 16, UMBER)
    for k in range(4):
        F = PD.turned(100 - k * 26, (-7.0, 21.0)).moved(z=2.6)
        m.relief(F, box(-.35, 1.2 + k * 3.8, .35, 3.6 + k * 3.8), -.3, .05, GLASS)
    return whole.union(circle(2.6, 12, (-7.0, 21.0)))


def cite_agro(m, plans, site):
    """The house of the Institut agronomique (1928): white plaster, a band of ochre brick below the eaves and white pointed gables in a roof of slates."""
    whole = whole_of(plans, .4)
    kind = dict(pitch=3.0, rows=[dict(y=1.0, high=2.0, wide=1.2, frame=.0), *(dict(y=y, high=1.8, wide=1.2, frame=0, rail=0) for y in (4.4, 7.6, 10.8)), dict(y=13.9, high=1.7, wide=1.2, frame=0)], ledges=[(.0, .5, .08), (3.7, .25, .12), (13.2, .3, .22), (16.4, .35, .5)], finish=PAINT, trim=PAINT, dormers=dict(kind="zinc", y=.45, wide=1.3, high=1.9, every=2, start=1, inner=True))
    porch = part_of(whole, -34, -14, -25.9, 4.8)
    since = len(m.f)
    block(m, whole, site, kind, 16.7, [(.4, 16.95), (1.9, 20.6), (6.4, 22.8)], [(porch, 7.8, FLAT, kind)], court=None)
    for F, l in edges(whole.difference(porch.buffer(.1)), 5):
        n = int(l / 3.0)
        for i in range(n):                                                                       # brick beside the windows of the last storey
            x = -l / 2 + (i + .5) * l / n
            m.relief(F, box(x - l / n / 2 + .1, 13.55, x - .72, 16.3).union(box(x + .72, 13.55, x + l / n / 2 - .1, 16.3)), 0, .05, OCHRE)
        gablet(m, F, 0, 5.0, 16.5, 5.4, "scallop" if l > 12 else "plain", PAINT, PAINT, SLATE, 3.6, (1.2, 1.7), .9, coping=.14)
    F, l = between((-30.9, 4.5), (-30.9, -9.9))
    door(m, F, 0, 1.8, .2, 2.8)
    chimneys(m, [(-9.5, 14, (1, 0), 1.6), (-9.5, -14, (1, 0), 1.6), (-22, 0, (0, 1), 1.6)], 21, 26.0)
    return whole


def cite_japon(m, plans, site):
    """Maison du Japon (1929): white walls between grey timbers, under gabled roofs that stand one above the other like those of a castle."""
    P = {k[-6:]: g for k, g in plans.items()}
    whole = whole_of(plans, .3)
    tall, arm = part_of(whole, -25, -14, -11.4, 14), part_of(whole, -11.4, -14, .3, -.3)
    kind = dict(pitch=2.9, rows=[dict(y=y, high=1.5, wide=1.9, frame=.12) for y in (1.2, 4.6, 7.8, 11.0, 14.1, 17.2)], ledges=[(y, .28, .05) for y in (.4, 3.5, 6.7, 9.9, 13.0, 16.1, 19.4)], order=[(.4, 19.5, .3, .05, "strip")], finish=PAINT, trim=BROWN)
    side = dict(kind, order=[(.4, 13.2, .3, .05, "strip")], ledges=kind["ledges"][:5])
    rest = whole.difference(shapely.union_all([tall, arm]).buffer(.01))
    block(m, whole, site, dict(kind, order=(), rows=[dict(y=.5, high=2.4, wide=2.0, frame=.12)], ledges=[(3.4, .25, .05), (5.7, .3, .3)]), 6.2, FLAT, [(tall, 21.2, None, kind), (arm, 15.4, None, side)], court=None)
    def roof(a, b, half, eave, ridge, over=1.3, ends=(True, True)):
        a, b = arr(*a), arr(*b)
        d = (b - a) / np.hypot(*(b - a))
        FR.gable_roof(m, a - d * (1.0 if ends[0] else 0), b + d * (1.0 if ends[1] else 0), half, eave, ridge, SLATE, over)
        for at, way, on in ((a, -d, ends[0]), (b, d, ends[1])):
            if not on:
                continue
            F = Frame((*at, 0), (*way, 0))
            m.relief(F, Polygon([(-half, eave - .3), (half, eave - .3), (0, ridge - .1)]), -.3, .02, PAINT, back=True)
            for s in (-1, 1):                                                                 # boards along the slopes, beams that stick out under them
                x1, y1 = s * (half + over), eave - (ridge - eave) * over / half
                m.relief(F.moved(z=1.0), LineString([(0, ridge + .05), (x1, y1 + .05)]).buffer(.16, cap_style="flat"), -.12, .02, BROWN, back=True)
                for t in (.15, .5, .85):
                    m.block(F, s * half * t - .1, s * half * t + .1, ridge - (ridge - eave) * t - .45, ridge - (ridge - eave) * t - .2, 0, 1.0, BROWN)
            m.relief(F, box(-half * .82, eave + .1, half * .82, eave + .35).union(box(-.12, eave, .12, ridge - .4)), .02, .08, BROWN)
            w = min(half * .5, 1.6)
            m.relief(F, box(-w, eave + .6, w, eave + 1.7), .0, .05, GLASS)
        for s in (-1, 1):                                                                    # planks under the eaves
            n = arr(-d[1], d[0]) * s
            lo = eave - (ridge - eave) * over / half
            q = np.array([[*(a + n * half), eave - .12], [*(b + n * half), eave - .12], [*(b + n * (half + over)), lo - .12], [*(a + n * (half + over)), lo - .12]])
            k = np.cross(q[1] - q[0], q[3] - q[0])
            q = q if k[2] < 0 else q[::-1]
            m.quads(q[None], np.array([k / np.linalg.norm(k) * (1 if k[2] < 0 else -1)]), BROWN)
    roof((-17.9, -13.5), (-17.9, 13.6), 6.6, 21.4, 26.8)
    roof((-13.0, -7.0), (-.1, -7.0), 6.5, 15.6, 20.2, ends=(False, True))
    F, l = between((-.15, -13.6), (-.15, -.8))
    skirt = lambda F, x0, x1, y, out: (plane(m, F.at(arr((x0, y + .7), (x1, y + .7), (x1 + out * .6, y), (x0 - out * .6, y)), arr(0, 0, out, out)), SLATE), m.quads(F.at(arr((x0, y + .1), (x0 - out * .6, y - .08), (x1 + out * .6, y - .08), (x1, y + .1)), arr(0, out, out, 0))[None], -UP[None], BROWN))
    skirt(F, -l / 2, l / 2, 9.6, 1.5)
    m.block(F, -3.2, 3.2, 6.7, 11.8, 0, 1.3, PAINT)                                             # the bay in the middle, with a gable of its own
    for y in (7.2, 9.6):
        FR.flat_quads(m, F, [(x - .85, y, x + .85, y + 1.4) for x in (-2, 0, 2)], 1.32, GLASS)
        m.block(F, -3.25, 3.25, y - .5, y - .3, 0, 1.36, BROWN)
    roof((-.3, -7.2), (1.2, -7.2), 3.3, 11.8, 14.3, .9, ends=(False, True))
    a = F.at(arr((0, 0)), 0)[0]
    for x in (-2.0, 2.0):                                                                    # the porch
        m.block(F, x - .22, x + .22, -1, 3.4, 2.2, 2.64, BROWN)
    m.block(F, -2.5, 2.5, 3.2, 3.6, 0, 2.8, BROWN)
    roof((-.2, a[1]), (2.6, a[1]), 2.6, 3.7, 5.6, .8, ends=(False, True))
    door(m, F, 0, 2.6, .3, 2.5, WOOD, BROWN)
    steps(m, F, 2.4, .3, .4, 2, flat=2.8)
    return whole


def cite_italie(m, plans, site):
    """Maison de l'Italie (1958): plain pale walls under low roofs of tiles, with a loggia on old columns brought from Italy."""
    whole = whole_of(plans, .4)
    long_, mid = part_of(whole, -48, -4, -23.9, 9), part_of(whole, -23.95, -14, -9.6, 14)
    kind = dict(pitch=3.0, rows=[dict(y=.8, high=2.3, wide=1.4, top="arch", frame=.0), *(dict(y=y, high=1.7, wide=1.2, frame=.0) for y in (4.6, 7.8, 11.0, 14.2)), dict(y=17.0, high=1.3, wide=1.2, frame=0)], ledges=[(3.7, .18, .08)], finish=PAINT, trim=STONE)
    since = len(m.f)
    block(m, whole, site, dict(kind, ledges=[*kind["ledges"], (16.6, .35, .45)]), 17.0, hip(17.0, 18.6, 5.6, .4), [(long_, 17.0, hip(17.0, 18.7, 5.6, .4), dict(kind, ledges=[*kind["ledges"], (16.6, .35, .45)])), (mid, 19.4, hip(19.4, 22.3, 7, .4), dict(kind, ledges=[*kind["ledges"], (19.0, .35, .45)]))], court=None)
    tiled(m, since)
    F, l = between((-46.0, -2.9), (-24.6, -2.9))
    n, deep = 6, 3.4
    p = l / n
    xs = [-l / 2 + i * p for i in range(n + 1)]
    m.relief(F.moved(z=deep), box(-l / 2 - .3, .5, l / 2 + .3, 5.0).difference(shapely.union_all([round_top(p - .5, 4.0, x + p / 2, .45, 7) for x in xs[:-1]])).intersection(box(-99, 2.9, 99, 9)), -.4, 0, PAINT, back=True)
    c = F.at(arr((-l / 2 - .6, 5.9), (l / 2 + .6, 5.9), (l / 2 + .6, 4.9), (-l / 2 - .6, 4.9)), arr(0, 0, deep + .4, deep + .4))
    plane(m, c, TILE)
    m.quads(c[None, ::-1] - UP * .15, -UP[None], WOOD)
    m.block(F, -l / 2 - .5, l / 2 + .5, -1, .45, 0, deep + .3, STONE)
    for x in xs:
        column(m, F.at([x, .45], deep - .2), .2, 2.5, PD.GRANITE if int(round(x)) % 3 else TRAVERTINE)
    signs(m, between((-.05, -6.7), (-.05, 4.5))[0], "ITALIA", 0, 13.1, .6)
    G, l = between((0, -6.7), (0, 4.5))
    door(m, G, 0, 1.8, .3, 2.8)
    q = F.at([[-l / 2, 0], [l / 2, 0]], arr(0, 0))
    ground = Polygon(F.at(arr((-11.2, 0), (11.2, 0), (11.2, 0), (-11.2, 0)), arr(0, 0, deep + .3, deep + .3))[:, :2]).buffer(0)
    return whole.union(ground)


def cite_iaa(m, plans, site):
    """The house of the food industries' school (1960): long bands of windows and a brown stair tower."""
    whole = whole_of(plans, .3)
    low = part_of(whole, -50, -12, -28, -6.9)
    s = dict(storey=3.05, pitch=1.55, y=1.0, high=1.45, holes=((0, 1.42),), deep=.16, wall=TRAVERTINE, glass=GLASS, bars=0, shade=.3, head=.8, crown=(.25, .15, TRAVERTINE), slab=(.12, .05, TRAVERTINE))
    end = dict(storey=30, pitch=99, wall=TRAVERTINE, crown=(.25, .15, TRAVERTINE))
    shell(m, [(whole.difference(low.buffer(.01)), 13.0, FLAT, dressed(m, lambda p, n, l: s if l > 11 else end)), (low, 5.2, FLAT, dressed(m, dict(s, storey=4.2, y=.4, high=3.2)))])
    F, l = between((-28.4, -5.6), (-24.6, -5.1))
    m.block(F, -1.9, 1.9, -1, 14.6, -1, 1.3, BROWN)
    Board(m, F).flat(-.5, .5, .2, 13.2, 1.32, GLASS)
    return whole


def cite_inde(m, plans, site):
    """Maison de l'Inde (1968): a white frame filled with brown brick, green balconies like the squares of a chessboard, and a hall on pillars before it."""
    P = {k[-6:]: g for k, g in plans.items()}
    slab, hall = P["912622"].simplify(.4), P["912620"]
    s = dict(storey=3.05, pitch=2.85, y=.1, high=2.6, holes=((-.55, 1.45),), deep=.25, wall=CLAY, glass=GLASS, bars=1, shade=.35, slab=(.3, .35, PAINT), pier=(.24, .35, PAINT), crown=(.8, .35, PAINT), head=.1, ground=3.4, foot=("pillars", 1.2, 5.7, PAINT),
             balcony=(1.0, 1.0, RESEDA, .55, -.15, lambda x, y: (np.round(x / 2.85) + np.round(y / 3.05)) % 2 == 0))
    end = dict(s, pitch=99, wall=PAINT, slab=(.02, .01, PAINT), pier=(.01, .01, PAINT), balcony=(.01, .01, PAINT, .01), crown=(.8, .1, PAINT))
    shell(m, [(slab, 22.2, FLAT, dressed(m, lambda p, n, l: s if l > 16 else end)), (P["912621"], 4.7, FLAT, dressed(m, dict(storey=4.7, pitch=2.4, y=.4, high=3.2, holes=((0, 2.1),), wall=PAINT, glass=GLASS, bars=0, shade=0, crown=(.3, .1, PAINT))))])
    beyond = slab.buffer(.05)
    up = max(shapely.get_parts(hall.buffer(-.6, join_style="mitre").buffer(.6, join_style="mitre").difference(beyond)), key=lambda g: g.area).simplify(.5)
    skin = dict(storey=4.6, pitch=1.7, y=.5, high=3.4, holes=((0, 1.35),), deep=.3, wall=BROWN, glass=GLASS, sash=PAINT, bars=1, shade=.7, shades=CREAM, head=.35, crown=(.4, .3, BROWN), ground=3.6)
    raised(m, up, 3.6, 8.9, skin)
    core = up.buffer(-1.8, join_style="mitre")
    shell(m, [(core, 3.7, None, dressed(m, dict(storey=3.6, pitch=2.2, y=.1, high=3.2, holes=((0, 2.1),), wall=IRON, glass=GLASS, bars=0, shade=0, head=.1, crown=None)))])
    c = np.array(orient(up, 1.0).exterior.coords)[:-1]
    for q in c:
        g = arr(*up.centroid.coords[0])
        q = q + (g - q) / np.hypot(*(g - q)) * .7
        m.lathe((*q, -1), [(.2, 0), (.2, 4.7)], 8, PAINT)
    for F, l in edges(up, 9):
        if F.n[0] > .5:
            signs(m, F, "MAISON DE L INDE", 0, 3.75, .5, PAINT, z=.32)
    return shapely.union_all([slab, core, P["912621"]])


def cite_maroc(m, plans, site):
    """Maison du Maroc (1953): two plain houses under roofs of green tiles, joined by glass halls around a court of mosaics."""
    P = {k[-6:]: g for k, g in plans.items()}
    s = dict(storey=3.0, pitch=2.75, y=.95, high=1.45, holes=((0, 1.5),), deep=.2, wall=TRAVERTINE, glass=GLASS, bars=1, shade=.35, head=.6, crown=(.2, .45, TRAVERTINE), slab=(.1, .05, TRAVERTINE))
    glass = dict(storey=4.4, pitch=1.6, y=.4, high=3.2, holes=((0, 1.45),), deep=.12, wall=PAINT, glass=GLASS, bars=0, shade=0, head=.5, crown=(.35, .6, PAINT))
    east = P["912617"]
    end = east.bounds[2] - 18.9
    high, bar = part_of(east, end, -99, 99, 99), part_of(east, -99, -99, end - .01, 99)
    since = len(m.f)
    shell(m, [(P["912616"], 14.6, hip(14.6, 16.5, 5.6, .1), dressed(m, s)), (high, 24.4, hip(24.4, 28.6, 9, .1), dressed(m, s)), (bar, 19.7, hip(19.7, 22.7, 6, .1), dressed(m, s)), (P["912615"], 4.9, hip(4.9, 8.8, 6.8, .2), dressed(m, glass)), (P["912577"], 4.3, FLAT, dressed(m, glass))])
    tiled(m, since, VERDURE)
    F, l = between((-.05, 2.9), (-.05, 10.6))
    q = Polygon([*[(1.25 * np.cos(t) * (1.08 if .1 < t < 3.04 else .82), 2.2 + 1.3 * np.sin(t)) for t in np.linspace(-.35, np.pi + .35, 15)], (-1.0, 0), (1.0, 0)]).buffer(0)
    m.relief(F, box(-2.1, 0, 2.1, 4.5).difference(q), .05, .5, PAINT)
    m.relief(F, q, .05, .2, WOOD)
    m.relief(F, box(-2.1, 4.0, 2.1, 4.5), .5, .56, VERDURE)
    return shapely.union_all(list(P.values())).buffer(.06).buffer(-.06)


def cite_portugal(m, plans, site):
    """The house of the Gulbenkian foundation (1967), later Portugal's: grey concrete, windows in pairs in frames that stand out."""
    P = {k[-6:]: g for k, g in plans.items()}
    s = dict(storey=3.1, pitch=3.0, y=1.0, high=1.15, holes=((-.68, .95), (.68, .95)), deep=.12, wall=CONCRETE, glass=GLASS, bars=0, shade=.3, head=.9, crown=(.3, .1, CONCRETE), slab=(.1, .06, CONCRETE), reveal=PAINT)
    glass = dict(storey=5, pitch=1.6, y=.4, high=3.7, holes=((0, 1.5),), deep=.12, wall=CONCRETE, glass=GLASS, bars=0, shade=0, head=.4, crown=(.5, .5, CONCRETE))
    body = P["912598"].simplify(.4)
    shell(m, [(body, 15.9, FLAT, dressed(m, lambda p, n, l: s if l > 8 else dict(s, pitch=99))), (P["912597"], 5.0, FLAT, dressed(m, glass))])
    for F, l in edges(body, 8):
        n = int(round(l / 3.0))
        for i in range(n):
            x = -l / 2 + (i + .5) * l / n
            for k in range(5):
                y = k * 3.0 + 1.0
                m.relief(F, box(x - 1.35, y - .14, x + 1.35, y + 1.3).difference(box(x - 1.16, y, x + 1.16, y + 1.15)), .0, .18, PAINT)
    return whole_of(plans, .3)


# --- Beside the ring road ----------------------------------------------------------------------------------------------------------------------------

def cite_allemagne(m, plans, site):
    """Maison Heinrich Heine (1956): a slab with loggias on both sides, a blind end with one strip of windows, and two low glass halls before it."""
    P = {k[-6:]: g for k, g in plans.items()}
    slab = P["912594"].intersection(box(-99, -9, -12.8, 9)).simplify(.3)
    walk = P["912594"].intersection(box(-12.8, -9, 9, 9))
    s = dict(storey=2.85, pitch=2.75, y=.15, high=2.3, holes=((0, 2.3),), deep=.7, wall=TRAVERTINE, glass=GLASS, sash=PAINT, bars=2, shade=.3, head=.4, ground=2.9, foot=("glass", .6, 2.75, TRAVERTINE), crown=(.25, .05, TRAVERTINE), balcony=(.85, .1, RESEDA, .8))
    blind = dict(storey=40, pitch=99, wall=TRAVERTINE, crown=(.25, .05, TRAVERTINE))
    glass = dict(storey=4.6, pitch=1.9, y=.35, high=3.5, holes=((0, 1.75),), deep=.1, wall=PAINT, glass=GLASS, bars=0, shade=0, head=.4, crown=(.4, .5, PAINT))
    shell(m, [(slab, 17.3, FLAT, dressed(m, lambda p, n, l: s if abs(n[1]) > .8 and l > 4 else blind)), (P["912592"], 4.8, FLAT, dressed(m, glass)), (P["912593"], 4.8, FLAT, dressed(m, glass))])
    F, l = between((-12.9, -5.4), (-12.9, 5.3))
    B = Board(m, F)
    y = 3.4 + np.arange(5) * 2.75
    B.flat(-.75, .75, y, y + 1.9, .02, GLASS)
    B.bar(-.95, -.75, 3.2, 17.0, 0, .08, PAINT, caps=False)
    B.bar(.75, .95, 3.2, 17.0, 0, .08, PAINT, caps=False)
    signs(m, F, "MAISON HEINRICH HEINE", 3.1, 3.5, .27)
    LV.flat(m, walk, 3.1)                                                                      # a covered way to the door
    moulded(m, box(-12.9, -1.0, 0, 1.0), [(0, 2.85), (0, 3.1)], PAINT)
    FR.slab(m, box(-12.9, -1.0, 0, 1.0), 2.85, PAINT, up=False)
    for u in (-.4, -4.4, -8.4):
        for v in (-.85, .85):
            m.lathe((u, v, -1), [(.07, 0), (.07, 3.9)], 6, PAINT)
    return shapely.union_all([slab, P["912592"], P["912593"]])


def cite_cambodge(m, plans, site):
    """Maison du Cambodge (1957): pale stone, bands of windows, wide flat eaves, and four corner blocks a little higher. Closed after the riots of 1973, it stood empty for thirty years."""
    P = {k[-6:]: g for k, g in plans.items()}
    whole = whole_of(plans, .4)
    s = dict(storey=3.0, pitch=2.7, y=1.0, high=1.45, holes=((0, 1.9),), deep=.22, wall=STONE, glass=DARK, bars=1, shade=.85, shades=BROWN, head=1.0, ground=4.0, foot=("glass", .8, 2.7, STONE), crown=(.3, .9, STONE), slab=(.2, .1, STONE))
    low = P["912590"].difference(P["912591"])
    towers = [part_of(P["912591"], *b) for b in ((-21.6, 14.6, -13.8, 26), (-21.6, -26, -13.8, -14.0))]
    ends = [part_of(P["912591"], *b) for b in ((-13.8, 11.2, 1, 26), (-13.8, -26, 1, -10.5))]
    body = P["912591"].difference(shapely.union_all([*towers, *ends]).buffer(.01))
    shell(m, [(body, 16.1, FLAT, dressed(m, s)), *((g, 19.4, FLAT, dressed(m, s)) for g in towers), *((g, 13.2, FLAT, dressed(m, lambda p, n, l: dict(s, ground=1.0, foot=("wall",), pitch=2.4, holes=((0, 1.1),)))) for g in ends), (low, 6.0, FLAT, dressed(m, dict(s, ground=0, storey=5, y=.6, high=3.4)))])
    F, l = between((-11.0, -10.5), (-11.0, 11.2))
    for x in np.linspace(-9, 9, 7):
        m.block(F, x - .25, x + .25, -1, 3.8, 2.2, 2.7)
    m.block(F, -10, 10, 3.8, 4.4, 0, 3.0)
    signs(m, F, "MAISON DU CAMBODGE", 0, 4.6, .6)
    steps(m, F, 5, .5, .4, 3, flat=2.2)
    return whole


def cite_metiers(m, plans, site):
    """Maison des Arts et Métiers (1950): eight storeys of small windows in a chequer of grey and pink stone, high above the ring road."""
    whole = whole_of(plans, .4)
    high = part_of(whole, -26.1, -23.2, -4.0, 25.7)
    lows = [g for g in shapely.get_parts(whole.intersection(box(-40, -40, -26.1, 40))) if g.area > 6]
    s = dict(storey=3.0, pitch=2.8, y=1.0, high=1.5, holes=((0, 1.25),), deep=.25, wall=TRAVERTINE, glass=GLASS, bars=1, shade=.35, head=.9, crown=(.3, .12, TRAVERTINE))
    def wall(a, b, over, top, n):
        F, l = HR.grid(m, a, b, over, top, s)
        k, j = int(round(l / 2.8)), int(round((top - .9) / 3.0))
        if k < 1:
            return
        p, h, B = l / k, (top - .9) / j, Board(m, F)
        x0, y0, x1, y1 = [], [], [], []
        for i in range(k):
            c = -l / 2 + (i + .5) * p
            for q in range(j):
                for (u0, u1, v0, v1) in ((-p / 2, -.66, 0, 1.0), (-p / 2, -.66, 1.0, 1.75), (-p / 2, -.66, 1.75, 2.5), (.66, p / 2, 0, 1.0), (.66, p / 2, 1.0, 1.75), (.66, p / 2, 1.75, 2.5), (-.66, .66, 2.55, h)):
                    x0.append(c + u0), x1.append(c + u1), y0.append(q * h + v0), y1.append(q * h + v1)
        x0, x1, y0, y1 = map(np.array, (x0, x1, y0, y1))
        g = (luck(F, x0, y0, 11) < .34) & (y0 > (over or -9))
        B.flat(x0[g] + .02, x1[g] - .02, y0[g] + .02, y1[g] - .02, .012, ROSE)
    shell(m, [(whole.difference(shapely.union_all([high, *lows]).buffer(.01)), 23.5, FLAT, wall), (high, 26.8, FLAT, wall), *((g, 11.6, FLAT, wall) for g in lows)])
    F, l = between((-4.2, -10.8), (-4.2, 14.5))
    door(m, F, 0, 2.6, .3, 3.0, IRON, TRAVERTINE)
    m.block(F, -3, 3, 3.6, 3.9, 0, 1.6, TRAVERTINE)
    steps(m, F, 3, .3, .4, 2)
    return whole


def cite_liban(m, plans, site):
    """Maison du Liban (1965): two pale slabs of seven and five storeys, and a hall between them with panes of red, blue and yellow."""
    P = {k[-6:]: g for k, g in plans.items()}
    s = dict(storey=2.95, pitch=2.8, y=1.0, high=1.4, holes=((0, 1.9),), deep=.18, wall=TRAVERTINE, glass=GLASS, bars=1, shade=.35, head=.8, crown=(.3, .06, TRAVERTINE), ground=1.0, foot=("wall",))
    end = dict(s, pitch=99)
    pick = lambda p, n, l: s if l > 14 else end
    hall = max(shapely.get_parts(P["912600"].intersection(box(-24.1, 5.4, -10, 30))), key=lambda g: g.area)
    glass = dict(storey=5, pitch=1.5, y=.3, high=3.6, holes=((0, 1.42),), deep=.12, wall=PAINT, glass=GLASS, bars=2, shade=0, head=.6, crown=(.4, .2, PAINT))
    shell(m, [(P["912601"], 19.4, FLAT, dressed(m, pick)), (P["912600"].difference(hall.buffer(.01)), 14.2, FLAT, dressed(m, pick)), (hall, 6.6, FLAT, dressed(m, glass)), (P["912599"], 5.0, FLAT, dressed(m, glass))])
    F, l = between((-14.0, 6.2), (-12.2, 28.9))
    q = [(x, y) for x in np.arange(-l / 2 + .8, l / 2 - 1, 1.5) for y in (.5, 1.7, 2.9)]
    for k, (x, y) in enumerate(q):
        c = (k * 7 + k // 5) % 11
        if c < 4:
            m.relief(F, box(x, y, x + 1.35, y + 1.0), -.1, .02, (SCARLET, BLUE, MIMOSA, PAINT)[c], sides=False)
    return whole_of(plans, .3)


#       place, direction of u, height of its ground, ids of the houses it replaces
PLACES = {
    "cite_entree": (651432.1, 6857988.7, 70.7, 72.01, ("0000000241912575",)),
    "cite_lyon": (651282.6, 6857961.6, 70.9, 76.16, ("0000000241912539", "0000002479050424")),
    "cite_deutsch": (651165.7, 6857980.4, -108.8, 79.43, ("0000000241904315",)),
    "cite_college_east": (651230.0, 6858014.0, -19.0, 77.37, ("0000000241904316",)),
    "cite_college_west": (651140.0, 6858046.0, -19.0, 77.6, ("0000000241904307",)),
    "cite_canada": (651306.5, 6858032.9, 71.0, 76.11, ("0000000241904314",)),
    "cite_argentine": (651375.1, 6858008.3, 70.3, 73.62, ("0000000241904313",)),
    "cite_tunisie": (651045.6, 6858124.3, 71.1, 78.07, ("0000000241904190", "0000000241904209")),
    "cite_paye": (651028.8, 6858056.8, 161.0, 79.16, ("0000000241904673",)),
    "cite_grece": (650968.4, 6858054.1, 160.8, 78.60, ("0000000241913740",)),
    "cite_cuba": (650873.8, 6858113.0, 70.9, 76.65, ("0000000241914960",)),
    "cite_asie": (650816.8, 6858110.4, 165.3, 75.50, ("0000000241913670",)),
    "cite_hollande": (650857.9, 6858190.0, 71.3, 75.54, ("0000000241915121", "0000000241915122")),
    "cite_provinces": (650934.7, 6858114.0, -109.0, 77.39, ("0000000241905237", "0000000241914978")),
    "cite_usa": (651518.1, 6857959.9, 71.1, 67.94, ("0000000241912619", "0000000241912618")),
    "cite_mexique": (651503.0, 6857895.6, 81.1, 69.49, ("0000000253237891", "0000000253237896", "0000000253237897", "0000000253237895", "0000000241912518", "0000000253237894")),
    "cite_franco": (651598.0, 6857842.4, -19.1, 65.59, ("0000000241912579",)),
    "cite_belgique": (651589.2, 6857897.7, -109.0, 65.61, ("0000000241912580",)),
    "cite_espagne": (651618.8, 6857807.9, -125.9, 66.68, ("0000000241912581",)),
    "cite_suede": (651670.6, 6857806.8, 65.8, 65.36, ("0000000241912528",)),
    "cite_danemark": (651726.4, 6857807.2, 28.8, 64.12, ("0000000241912574",)),
    "cite_norvege": (651703.7, 6857771.6, 57.9, 66.26, ("0000000241912627", "0000000241912626")),
    "cite_agro": (651654.4, 6857889.6, 126.6, 63.60, ("0000000241912583",)),
    "cite_japon": (651680.9, 6857861.7, 118.8, 64.29, ("0000000241912625", "0000000241912624", "0000000241912623")),
    "cite_italie": (651704.0, 6857908.8, 119.3, 62.19, ("0000000241912582",)),
    "cite_iaa": (651745.6, 6857844.2, -108.6, 63.01, ("0000000241912573",)),
    "cite_inde": (651758.1, 6857823.3, 121.1, 62.86, ("0000000241912622", "0000000241912620", "0000000241912621")),
    "cite_maroc": (651809.2, 6857883.7, 78.9, 60.62, ("0000000241912616", "0000000241912615", "0000000241912577", "0000000241912617")),
    "cite_portugal": (651768.0, 6857664.0, 152.1, 65.08, ("0000000241912598", "0000000241912597")),
    "cite_allemagne": (651231.9, 6857747.4, 70.7, 77.18, ("0000000241912594", "0000000241912592", "0000000241912593")),
    "cite_cambodge": (651278.0, 6857710.5, 71.0, 76.49, ("0000000241912591", "0000000241912590")),
    "cite_metiers": (651042.6, 6857731.7, 44.4, 80.51, ("0000000241912589", "0000000241912585", "0000000241912588")),
    "cite_liban": (651426.3, 6857698.9, 85.0, 74.91, ("0000000241912599", "0000000241912600", "0000000241912601"))}


def build(name, homes, survey, part=None):
    return HM.sited(PLACES[name], globals()[name], homes, survey, part)
