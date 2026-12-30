"""Palaces of the state for bake.py: the mint, the Hôtel-Dieu, the police headquarters, the ministries along the river and in the Faubourg Saint-Germain, the bank, the court of audit.

Ground plans come from the register, heights from the laser scan, storeys and bays from photos and from what the books on these buildings say. The survey hides the Hôtel de Matignon and the Hôtel de
Beauvau: these are drawn from photos of their courts on the outline in the register. Local coordinates (m): u points out of the main front, v to the left of whoever comes out of it, z up.
"""
import numpy as np
import shapely
from shapely.geometry import LineString, Point, Polygon, box

import churches_parish as CP
import fronts as FR
import louvre as LV
import mansions as HM
from churches import GOLD, SLATE, between, column, pediment, plane, round_top
from fronts import figure, front, gallery, grille, portico, slab, steep, trophy
from louvre import PAINT, balustrade
from mansions import COURT, FLAT, PLAIN, block, chimneys, hip, mansard, whole_of
from notre_dame import DARK, GLASS, IRON, LEAD, STONE, UP, WOOD, Frame
from monuments_south import TURF
from palaces import VERDIGRIS

USES = (CP, FR, HM)
arr = lambda *q: np.array(q, float)
DRAWN = lambda *q: None                      # the kind of a wall that is drawn by hand


def niche_gate(m, F, x, w, y0, high, out=0.0, sides=10, finish=STONE):
    """A half-round hollow with a quarter of a ball on top, as deep as it is wide on both sides of its middle. The wall before it must have the hole (round_top(w, high, x, y0))."""
    r = w / 2
    a = np.linspace(0, np.pi, sides + 1)
    p = [(x + r * np.cos(q), out - r * np.sin(q)) for q in a]
    at = lambda q, y: F.at([q[0], y], q[1])
    c = y0 + high - r
    for (p0, p1, q0, q1) in zip(p[:-1], p[1:], a[:-1], a[1:]):
        plane(m, [at(p1, y0 - 1.5), at(p0, y0 - 1.5), at(p0, c), at(p1, c)][::-1], finish)
    b = np.linspace(0, np.pi / 2, 7)
    for q0, q1 in zip(a[:-1], a[1:]):
        for b0, b1 in zip(b[:-1], b[1:]):
            s = lambda q, t: F.at([x + r * np.cos(t) * np.cos(q), c + r * np.sin(t)], out - r * np.cos(t) * np.sin(q))
            plane(m, [s(q0, b0), s(q1, b0), s(q1, b1), s(q0, b1)], finish)


def court_gate(m, F, x, w, high, top, cols=2, r=.42, out=.9, crown="flat", beam=1.0, half=None, door=WOOD):
    """The gate of a mansion on the street: an arch with tall wooden wings between pairs of columns, a heavy ledge, and what stands on it."""
    half = half or w / 2 + cols * r * 2.7 + .4
    q = round_top(w, high, x, 0, 8)
    m.relief(F, box(x - half, -1.5, x + half, top).difference(q.union(box(x - w / 2, -1.6, x + w / 2, .1))), -1.0, 0, back=True)
    m.relief(F, q.union(box(x - w / 2, -1.0, x + w / 2, .1)), -.62, -.55, door, back=True, sides=False)
    for e in (-1, 1):
        for k in range(4):
            y = .3 + k * (high - w * .5) / 4
            m.relief(F, box(x + e * w * .25 - w * .19, y, x + e * w * .25 + w * .19, y + (high - w * .5) / 4 - .22), -.55, -.47, door)
    m.relief(F, q.buffer(.3).difference(q).intersection(box(x - w, 0, x + w, top)), 0, .12)
    FR.crown(m, F, "mask", x, high + .05, w * .8)
    foot = 1.0
    for e in (-1, 1):
        for k in range(cols):
            c = x + e * (w / 2 + .55 + r * 1.3 + k * r * 2.7)
            m.block(F, c - r * 1.5, c + r * 1.5, -1, foot, 0, out + r * 1.5)
            column(m, F.at([c, foot], out), r, top - beam - foot)
    m.block(F, x - half, x + half, top - beam, top - .3, -1.0, out + r * 1.2)
    m.block(F, x - half - .3, x + half + .3, top - .3, top, -1.3, out + r * 1.2 + .45)
    if crown == "gable":
        pediment(m, F, x, top, half + .2, half * .42, out + .2, out + 1.2)
    elif crown == "arms":
        trophy(m, F, x - half * .72, top, .2, 1.9)
        trophy(m, F, x + half * .72, top, .2, 1.9)
    elif crown == "lions":
        for e in (-1, 1):
            figure(m, F, x + e * half * .66, top, .1, 1.5, "lion_lie", whole=False)


# --- The mint ------------------------------------------------------------------------------------------------------------------------------------

QUAY = dict(pitch=4.25, rows=[dict(y=1.0, high=3.1, wide=1.6, crown="key", frame=.12), dict(y=7.1, high=4.0, wide=1.75, crown="flat"), dict(y=14.0, high=2.6, wide=1.65)],
    rough=[(.4, 5.9, .55)], ledges=[(5.9, .45, .35), (12.6, .25, .15), (19.2, 1.0, 1.15)], between=[dict(kind="panel", y=7.4, high=3.4, wide=.9)])
MIDDLE = dict(bays=5, rows=[dict(y=.05, high=5.0, wide=2.35, top="arch", fill="iron", deep=.7, crown="key"), dict(y=7.1, high=4.2, wide=1.75, crown="gable", rail=1), dict(y=14.0, high=2.6, wide=1.65)],
    rough=[(.4, 5.9, .55)], order=[(6.4, 18.3, 1.15, .85, "round")], ledges=[(5.9, .45, 1.6), (19.3, .9, 1.9), (24.9, .5, .4)], between=[dict(kind="panel", y=20.9, high=2.6, wide=2.2, ends=True)])
WORKS = dict(pitch=4.3, rows=[dict(y=.3, high=4.7, wide=2.5, top="arch", fill="iron", deep=.5), dict(y=7.5, high=2.2, wide=1.5)], rough=[(.3, 6.0, .5)], ledges=[(6.1, .35, .25), (11.7, .8, .7)])
YARD = dict(pitch=4.0, rows=[dict(y=.2, high=4.6, wide=2.0, top="arch", fill="fine", deep=.5), dict(y=6.6, high=1.5, wide=1.3)], ledges=[(5.6, .3, .2), (11.6, .7, .6)], between=[dict(kind="panel", y=1.0, high=3.0, wide=.7)])


def monnaie(m, plans, site):
    whole = whole_of(plans)
    parts = [(box(-9.5, -12.6, 2.5, 12.6), 25.4, FLAT, lambda p, n, l: MIDDLE if n[0] > .7 else dict(MIDDLE, bays=0, order=(), between=())), (box(-16.2, -60, .1, 60), 20.2, [(1.0, 20.4), (8.0, 23.6)], None), (box(-120, -60, -87, -30), 18.5, hip(18.5, 22, 6), WORKS),
        (box(-61.5, -6.8, -51.2, 6.8), 14.2, [(.6, 14.5), (4.6, 17.4)], None)]
    pick = lambda p, n, l: QUAY if p[0] > -16.5 else WORKS
    block(m, whole, site, pick, 12.5, hip(12.5, 15.4, 5), parts, court=lambda p, n, l: PLAIN if p[0] < -50 and abs(p[1]) < 6 else dict(QUAY, rows=QUAY["rows"], rough=()) if p[0] > -17.4 and l > 12 else YARD)
    F, l = between((2.27, -12.5), (2.27, 12.5))
    for i, x in enumerate(np.linspace(-l / 2 + .6, l / 2 - .6, 6)):                                         # the six virtues before the attic
        m.block(F, x - .5, x + .5, 20.2, 20.9, -.2, 1.5)
        figure(m, F, x, 20.9, .7, 3.4, "robe", luck=i)
    G, w = between((-51.2, -6.6), (-51.2, 6.6))                                                            # the porch at the end of the court
    portico(m, G, -5.4, 5.4, 4, .75, 7.6, 1.5, .52, 1.5, 0)
    for k in range(4):
        m.block(G, -6.4 - k * .3, 6.4 + k * .3, -.5, .75 - k * .19, 0, 2.6 + k * .34)
    for x in (-3.4, 0, 3.4):
        FR.filling(m, G, round_top(2.0, 4.6, x, .75, 6), x, .75, 2.0, 4.6, "door", .45, .3)
    FR.trophy(m, G, 0, 12.4, .3, 2.2)
    chimneys(m, [(-8, v, (1, 0), 3.4) for v in (-50, -33, -17, 17, 33, 50)], 21, 25.6)
    return whole


# --- The Hôtel-Dieu ------------------------------------------------------------------------------------------------------------------------------

WARD = dict(pitch=3.65, rows=[dict(y=1.0, high=3.2, wide=1.5, top="arch"), dict(y=6.1, high=3.2, wide=1.45, crown="key"), dict(y=11.1, high=3.0, wide=1.45), dict(y=16.1, high=2.7, wide=1.4, top="arch")],
    ledges=[(5.0, .35, .3), (10.1, .25, .15), (15.2, .3, .25), (20.9, .8, .85)], rough=[(.3, 4.9, .5)], dormers=dict(kind="zinc", y=.6, wide=1.0, high=1.2, every=2, start=1, inner=True, z=-1.0))
LODGE = dict(WARD, rows=WARD["rows"][:3], ledges=[(5.0, .35, .3), (10.1, .25, .15), (14.9, .7, .7)])
CLOISTERS = dict(pitch=3.65, rows=[dict(y=.2, high=4.9, wide=2.5, top="arch", fill="iron", deep=.6), dict(y=6.2, high=3.6, wide=2.3, top="arch", deep=.6), dict(y=11.1, high=3.0, wide=1.45), dict(y=16.1, high=2.7, wide=1.4, top="arch")],
    ledges=[(5.5, .35, .35), (10.4, .35, .3), (15.2, .3, .25), (20.9, .8, .85)])


def hoteldieu(m, plans, site):
    whole = whole_of(plans)
    long = box(-180, -64.6, 5, -49.2).union(box(-180, -25.2, 5, -9.8))
    low = [(box(-12, -112, 3, -63.0), 15.8, hip(15.8, 18.4, 5), LODGE), (box(-12, -10.6, 3, 30), 15.8, hip(15.8, 18.4, 5), LODGE), (box(-172, -112, -157, -66), 15.8, hip(15.8, 18.4, 5), LODGE), (box(-172, -14, -157, 30), 15.8, hip(15.8, 18.4, 5), LODGE),
        (box(-16.5, -49.4, 0, -24.6), 9.4, FLAT, None), (box(-137.5, -49.3, -94.2, -25.1), 2.4, FLAT, None), (box(-90.5, -49.3, -46.8, -25.1), 2.4, FLAT, None), (box(-47, -49.3, -38, -25.1), 15.4, FLAT, CLOISTERS)]
    inside = lambda p: -139 < p[0] < -14 and -50.5 < p[1] < -24
    block(m, whole, site, lambda p, n, l: PLAIN if p[0] > -4 and -48.8 < p[1] < -24.8 else CLOISTERS if inside(p) else WARD, 21.8, hip(21.8, 26.2, 7.2), low, court=lambda p, n, l: CLOISTERS if l > 9 else COURT)
    for u0, u1 in ((-134.5, -97), (-87.5, -50)):                                                           # the garden in the court
        for v0, v1 in ((-45.5, -38.8), (-35.4, -28.8)):
            slab(m, box(u0, v0, u1, v1).difference(Point((u0 + u1) / 2, -37.1).buffer(6)), 2.75, TURF)
    F, l = between((-1.6, -49.0), (-1.6, -24.6))                                                           # the way in from the square: three arches under a panel with the name
    holes = [round_top(3.1 if x else 3.5, 6.1 if x else 6.5, x, 0, 8) for x in (-5.6, 0, 5.6)]
    m.relief(F, box(-l / 2, -1.5, l / 2, 9.6).difference(shapely.union_all(holes + [box(x - 1.55, -1.6, x + 1.55, .2) for x in (-5.6, 0, 5.6)])), -.8, .5, back=True)
    for q, x, w, h in zip(holes, (-5.6, 0, 5.6), (3.1, 3.5, 3.1), (6.1, 6.5, 6.1)):
        FR.filling(m, F, q, x, 0, w, h, "iron", .4, .8)
        m.relief(F, q.buffer(.45).difference(q).intersection(box(x - 4, 0, x + 4, 9)), .5, .66)
    for x in (-10.2, 10.2):
        FR.filling(m, F, box(x - .8, 1.4, x + .8, 4.4), x, 1.4, 1.6, 3.0, "win", .55, .1)
    m.ledge(F, -l / 2, l / 2, 7.4, .3, .5, .3)
    m.ledge(F, -l / 2, l / 2, 9.3, .6, .5, .9)
    for x in np.arange(-l / 2 + .6, l / 2, 1.22):
        m.block(F, x - .17, x + .17, 8.6, 9.3, .5, 1.1)
    m.block(F, -5.2, 5.2, 9.9, 11.6, -.6, .5)
    m.ledge(F, -5.4, 5.4, 11.6, .3, .5, .3)
    FR.letters(m, F, "HOTEL DIEU", 0, 10.3, .85, .5)
    chimneys(m, [(u, v, (0, 1), 2.6) for u in (-22, -70, -118, -150) for v in (-57, -17.5)], 24.5, 28.6)
    return whole


# --- The barracks of the Cité, headquarters of the police ----------------------------------------------------------------------------------------

BARRACKS = dict(pitch=3.75, rows=[dict(y=.9, high=3.1, wide=2.1, top="arch", fill="iron"), dict(y=5.7, high=3.0, wide=1.5, top="seg", crown="key"), dict(y=10.3, high=2.9, wide=1.45), dict(y=14.7, high=2.4, wide=1.4, top="arch")],
    ledges=[(4.6, .35, .3), (9.3, .25, .2), (13.8, .3, .25), (18.3, .9, .9)], rough=[(.3, 4.6, .46)], dormers=dict(kind="round", y=.3, wide=1.2, high=1.7, z=-.3))
KEEP = dict(BARRACKS, pitch=3.7, ledges=[*BARRACKS["ledges"][:3], (18.0, .5, .4), (21.6, 1.0, 1.1)], rows=[*BARRACKS["rows"], dict(y=19.0, high=1.9, wide=1.2, twin=False)], order=[(4.9, 17.8, .8, .16, "rough")],
    dormers=dict(kind="stone", y=.35, wide=1.35, high=2.4, every=1, inner=True, z=.05))


def prefpolice(m, plans, site):
    whole = whole_of(plans, .4).difference(box(-4.9, -40.6, 2, -28.2))
    towers = [box(-15.4, -57.2, .7, -45.3), box(-15.4, -23.3, .7, -11.9), box(-15.4, -94.5, 1, -81.7), box(-15.4, 12.0, .7, 25.2)]
    parts = [*[(t, 22.6, None, KEEP) for t in towers], (box(-15.5, -45.4, 1, -23.2), 9.0, FLAT, None), (box(-97, -84, -75.0, 34), 26.4, mansard(26.4, 4.2), dict(BARRACKS, rows=[*BARRACKS["rows"], dict(y=19.4, high=2.4, wide=1.4), dict(y=23.0, high=1.8, wide=1.4)], ledges=[*BARRACKS["ledges"][:3], (18.3, .4, .3), (25.4, .9, .9)]))]
    block(m, whole, site, BARRACKS, 19.3, mansard(19.3, 3.4, 1.8, 1.4, 6), parts, court=dict(BARRACKS, dormers=(), rough=()))
    for t in towers:
        steep(m, shapely.box(*t.intersection(whole).buffer(-.2).bounds), 22.8, 31.4, 3.6, 1.1)
    F, l = between((1.1, -40.6), (1.1, -28.2))                                                             # the gate: a deep niche under a gable
    q = round_top(7.6, 13.4, 0, 0, 12)
    m.relief(F, box(-l / 2, -1.5, l / 2, 15.6).difference(q.union(box(-3.8, -1.6, 3.8, .1))), -1.0, 0, back=True)
    niche_gate(m, F, 0, 7.6, 0, 13.4)
    m.relief(F, q.buffer(.7).difference(q).intersection(box(-9, 0, 9, 15)), 0, .2)
    for y in np.arange(.5, 13.6, 1.05):
        for e in (-1, 1):
            m.block(F, min(e * 4.75, e * l / 2), max(e * 4.75, e * l / 2), y, y + .85, 0, .22)
    G = F.moved(z=-3.72)
    FR.filling(m, G, round_top(3.6, 7.2, 0, 0, 8), 0, 0, 3.6, 7.2, "gate", .1, .05)
    m.relief(G, round_top(3.6, 7.2, 0, 0, 8).buffer(.4).difference(round_top(3.6, 7.2, 0, 0, 8)).intersection(box(-4, 0, 4, 9)), -.3, .35)
    m.ledge(F, -l / 2 - .2, l / 2 + .2, 15.0, .7, 0, .8)
    pediment(m, F, 0, 15.7, l / 2 + .5, 3.1, .3, 2.4)
    for v0, v1 in ((-45.4, -40.6), (-28.2, -23.2)):
        H, w = between((-.9, v0), (-.9, v1))
        front(m, *[arr(-.9, v) for v in (v0, v1)], dict(bays=1, rows=[dict(y=1.2, high=3.0, wide=1.7, crown="gable", fill="iron"), dict(y=6.6, high=1.2, wide=1.2)], ledges=[(5.6, .3, .2), (8.4, .6, .5)], rail=1.0, rough=[(.3, 5.4, .5)]), 9.0)
    chimneys(m, [(-7, v, (1, 0), 2.6) for v in (-70, 0)] + [(u, v, (0, 1), 2.6) for u in (-30, -48, -64) for v in (-75, 18)], 21, 26.4)
    return whole


# --- The ministry of foreign affairs on the Quai d'Orsay -----------------------------------------------------------------------------------------

QUAI = dict(pitch=3.65, rows=[dict(y=2.3, high=5.0, wide=1.7), dict(y=10.6, high=3.2, wide=1.6, frame=.24), dict(y=14.6, high=1.1, wide=1.1, top="eye", fill="blind", frame=.3)],
    order=[(1.7, 8.6, .62, .3, "two"), (10.0, 16.4, .55, .26, "two")], ledges=[(1.2, .4, .35), (8.9, .8, .6), (16.8, 1.0, 1.0)], rail=1.25)
WING = dict(QUAI, bays=3, rows=[dict(y=1.6, high=5.9, wide=2.1, top="arch", fill="fine", crown="wreath", only=[1]), dict(y=2.3, high=4.4, wide=1.5, only=[0, 2]), dict(y=10.6, high=3.9, wide=1.8, top="arch", crown="mask", only=[1], rail=1), dict(y=10.6, high=3.2, wide=1.4, only=[0, 2], crown="gable")],
    order=[(1.7, 8.6, .8, .5, "two"), (10.0, 17.2, .7, .4, "two")], ledges=[(1.2, .4, .35), (8.9, .8, .7), (17.6, 1.1, 1.1)])
GARDEN = dict(pitch=3.8, rows=[dict(y=1.6, high=5.2, wide=2.1, top="arch", fill="fine", crown="mask"), dict(y=9.6, high=2.9, wide=1.5, crown="flat"), dict(y=14.0, high=2.1, wide=1.4)], ledges=[(8.2, .5, .5), (13.2, .3, .3), (16.8, 1.0, .9)], rail=1.1)
OFFICES = dict(pitch=3.7, rows=[dict(y=.9, high=3.0, wide=1.5), dict(y=5.4, high=3.2, wide=1.5, crown="flat"), dict(y=10.2, high=2.8, wide=1.45), dict(y=14.4, high=2.2, wide=1.4)],
    rough=[(.3, 4.5, .5)], ledges=[(4.5, .4, .35), (9.4, .25, .2), (13.7, .25, .2), (17.8, .8, .8)], dormers=dict(kind="round", y=.5, wide=1.2, high=1.6, every=2, z=-.5))


def quaidorsay(m, plans, site):
    """Two pavilions with stairs on the quay, a long front with two orders of coupled pillars between them, a round bay with a colonnade to the garden, and the wings of offices behind."""
    whole = whole_of(plans, .4)
    main = box(-28.6, -34.5, 3, 33.6)
    bow = Point(-27.4, -.3).buffer(5.3, quad_segs=5)
    parts = [(box(-8.6, 20.9, 3, 33.8), 18.9, FLAT, WING), (box(-8.6, -34.5, 3, -21.6), 18.9, FLAT, WING), (bow.difference(main), 18.6, FLAT, dict(GARDEN, pitch=2.6, rows=[dict(y=1.6, high=5.2, wide=1.7, top="arch", fill="fine"), dict(y=10.0, high=4.4, wide=1.6, top="arch", fill="fine")], order=[(9.4, 16.6, .55, .55, "round")])),
        (main.difference(bow.buffer(.01)), 18.0, [(1.2, 18.2), (5.0, 21.4), (9, 22.4)], None), (box(-40, 20, -28.4, 40).union(box(-40, -34, -28.4, -20)), 17.6, hip(17.6, 21, 5), GARDEN)]
    block(m, whole, site, lambda p, n, l: (QUAI if n[0] > .5 else GARDEN) if p[0] > -30 and p[1] < 38 else OFFICES, 18.6, mansard(18.6, 3.0, 1.7, 1.2, 5.6), parts, court=OFFICES)
    for v0, v1 in ((21.9, 32.0), (-32.9, -22.8)):                                                          # the stairs of the pavilions
        F, l = between((.6, v0), (.6, v1))
        for k in range(9):
            m.block(F, -2.6, 2.6, -1.0, 1.55 - k * .17, 0, 1.3 + k * .34)
        for e in (-1, 1):
            m.block(F, e * 3.0 - .35, e * 3.0 + .35, -1, 1.5, 0, 4.4)
            m.lathe(F.at([e * 3.0, 1.5], 3.9), [(.3, 0), (.3, .5), (.1, .7), (.07, 3.0), (.22, 3.1), (.24, 3.5), (0, 3.7)], 8, IRON)
        for x in (-l * .36, l * .36):
            trophy(m, F, x, 20.0, -.5, 1.9)
    chimneys(m, [(-14, v, (0, 1), 3) for v in (-24, -10, 10, 24)] + [(-150.5, v, (1, 0), 2.6) for v in (-15, 10, 35)] + [(u, 55, (0, 1), 2.6) for u in (-125, -100, -75, -50)], 21, 25.4)
    return whole


# --- The mansions of the Faubourg Saint-Germain --------------------------------------------------------------------------------------------------

LASSAY = dict(pitch=3.35, rows=[dict(y=.75, high=4.3, wide=1.75, top="arch", fill="fine", crown="mask", rail=1, out=.12), dict(y=6.7, high=3.3, wide=1.55, top="seg", crown="key", rail=1, out=.12)],
    rough=[(.3, 5.6, .52)], ledges=[(5.7, .35, .3), (11.0, .75, .8)], rail=1.15)
SALON = dict(LASSAY, rows=[dict(y=.75, high=5.6, wide=1.9, top="arch", fill="fine", crown="mask")], ledges=[(8.8, .7, .7)], rough=[(.3, 8.6, .52)])


def lassay(m, plans, site):
    """The house of the president of the assembly: seventeen windows on two storeys, a balustrade with groups of children. The gallery of festivities links it to the Palais Bourbon."""
    whole = whole_of(plans, .6)
    block(m, whole, site, LASSAY, 11.8, [(1.2, 12.0), (2.4, 14.4), (6.5, 17.2)], [(box(-30, -45, 5, 2.8), 9.6, FLAT, SALON)], court=LASSAY)
    F, l = between((0, 3.0), (-.6, 55.6))
    for i, x in enumerate(np.linspace(-l / 2 + 1.6, l / 2 - 1.6, 9)):
        m.block(F, x - .55, x + .55, 11.8, 13.05, -.7, .1)
        figure(m, F, x - .24, 13.05, -.3, 1.9, "putto", luck=i)
        if i % 2 == 0:
            figure(m, F, x + .3, 13.05, -.3, 1.7, "putto", luck=i + 3, flip=True)
    for i, x in enumerate(np.linspace(-l / 2 + 4, l / 2 - 4, 8)):
        FR.dormer(m, F, x, 12.4, 1.3, 1.3, "round", -1.5, i, LEAD)
    chimneys(m, [(-9, v, (1, 0), 2.6) for v in (10, 22, 36, 48)], 15.5, 19.4)
    return whole


BRIENNE = dict(pitch=2.9, rows=[dict(y=.6, high=3.8, wide=1.6, top="arch", fill="fine", crown="key"), dict(y=6.0, high=3.1, wide=1.45, rail=1, out=.12, crown="mask")], ledges=[(5.2, .35, .3), (9.9, .7, .7)])
STREET = dict(pitch=4.2, rows=[dict(y=1.0, high=2.6, wide=1.35), dict(y=4.9, high=1.9, wide=1.3)], rough=[(.3, 4.1, .5)], ledges=[(4.1, .3, .2), (7.7, .5, .5)], dormers=dict(kind="zinc", y=.3, wide=1.0, high=1.2, every=2, z=-.7))


def brienne(m, plans, site):
    whole = whole_of({k: g for k, g in plans.items() if g.area > 60})
    house = box(-55, 28.6, -22.4, 80).union(box(-55, 17.0, -22.4, 28.6))
    block(m, whole, site, lambda p, n, l: BRIENNE if p[0] < -9 and p[1] > 17 else STREET, 8.2, hip(8.2, 11.4, 4.5), [(house, 10.6, hip(10.6, 16.4, 8), BRIENNE), (box(-12, -33, 2, -18), 17.6, mansard(17.6, 3), dict(STREET, rows=[dict(y=y, high=2.2, wide=1.2) for y in (1, 4.9, 8.6, 12.0, 14.8)])),
        (box(-9, 34.4, 3, 46.0), 6.6, None, DRAWN)], court=lambda p, n, l: BRIENNE if p[1] > 16 else COURT)
    F, l = between((-31.2, 31.0), (-30.6, 55.0))
    portico(m, F, -5.6, 5.6, 4, .6, 4.9, 1.5, .34, .8, 0)                                                   # the porch with its balcony, and the gable above
    balustrade(m, F, -5.6, 5.6, 5.7, .9, 1.75, 2.8)
    for x in np.linspace(-5.4, 5.4, 6):
        LV.pilaster(m, F, x, .5, 6.1, 9.8, .2)
    pediment(m, F, 0, 10.6, 6.2, 2.7, .3, 1.2)
    for k in range(3):
        m.block(F, -6 - k * .35, 6 + k * .35, -.5, .6 - k * .2, 0, 2.3 + k * .36)
    G, w = between((-4.3, 35.0), (-4.3, 46.0))                                                             # the gate on the street
    court_gate(m, G, 0, 3.3, 5.0, 7.4, 1, .36, .55, "arms")
    for e in (-1, 1):
        m.relief(G, box(min(e * 2.9, e * w / 2), -1.5, max(e * 2.9, e * w / 2), 6.4), -.8, .02, back=True)
        m.ledge(G, min(e * 2.9, e * w / 2), max(e * 2.9, e * w / 2), 6.0, .4, 0, .3)
    chimneys(m, [(-38, 34, (1, 0), 2.6), (-38, 52, (1, 0), 2.6), (-36, 66, (0, 1), 2.6)], 14.5, 18.6)
    return whole.difference(box(-9, 38.8, 3, 42.2))


MATIGNON = dict(pitch=3.1, rows=[dict(y=.8, high=3.7, wide=1.45, top="seg", fill="fine", crown="key"), dict(y=6.1, high=3.6, wide=1.45, top="seg", rail=1, out=.15, crown="mask")], ledges=[(5.1, .35, .3), (10.6, .7, .75)], rail=1.1, chains=0)
STABLES = dict(pitch=4.1, rows=[dict(y=.5, high=4.2, wide=1.9, top="arch", fill="fine", crown="mask", deep=.45)], ledges=[(5.9, .5, .45)], rough=[(.4, 5.6, .6)])


def matignon(m, plans, site):
    whole = whole_of(plans, .15)
    house = box(-75, -56, -43.6, -7.0)
    gate = box(-5.6, -31.2, 1, -16.4)
    block(m, whole, site, lambda p, n, l: MATIGNON if p[0] < -43 else STABLES, 6.6, hip(6.6, 10.4, 5), [(house, 11.4, [(1.1, 11.6), (6.5, 14.6), (9, 15)], MATIGNON), (gate, 6.6, None, DRAWN)], court=lambda p, n, l: MATIGNON if p[0] < -43.4 else dict(STABLES, pitch=3.6))
    F, l = between((-48.6, -31.0), (-47.6, -22.2))                                                         # the bay in the middle with its balcony
    b = Point(-49.6, -26.8).buffer(4.3, quad_segs=2).intersection(box(-49.6, -40, -40, 0))
    slab(m, b.buffer(.35), 5.55)
    FR.railing(m, F, -2.5, 2.5, 5.6, 1.0, .9, .5)
    trophy(m, F, -1.7, 12.4, .1, 1.5)
    trophy(m, F, 1.7, 12.4, .1, 1.5)
    G, w = between((-3.2, -31.4), (-3.2, -16.2))
    court_gate(m, G, 0, 3.6, 5.7, 8.3, 2, .36, .8, "arms")
    for e in (-1, 1):
        a, b = sorted((e * 4.1, e * w / 2))
        m.relief(G, box(a, -1.5, b, 7.0), -.9, 0, back=True)
        m.ledge(G, a, b, 6.4, .5, 0, .35)
    chimneys(m, [(-58, v, (1, 0), 2.4) for v in (-44, -33, -20, -11)], 13.4, 17)
    return whole.difference(box(-6, -25.7, 1.5, -21.9))


BEAUVAU = dict(pitch=2.95, rows=[dict(y=.8, high=3.3, wide=1.4, crown="flat"), dict(y=5.6, high=2.9, wide=1.35, crown="key"), dict(y=9.6, high=1.9, wide=1.3)], ledges=[(4.8, .35, .3), (9.0, .25, .2), (12.0, .7, .7)], rail=.9,
    dormers=dict(kind="round", y=.8, wide=1.15, high=1.4, z=-1.1, every=1, inner=True))


def beauvau(m, plans, site):
    """The gate between two pairs of columns on the square, the long court, and the mansion at its end."""
    whole = whole_of(plans, .3)
    tall = box(-36, 25, 48, 95).intersection(whole)
    block(m, whole, site, BEAUVAU, 12.8, mansard(12.8, 2.8, 1.5, 1.2, 6), [(tall, 21.0, mansard(21.0, 3.2), HM.immeuble([4.4, 8.0, 11.6, 15.0, 18.0], 21.0, ground=dict(y=.8, high=2.8, wide=1.4, fill="iron"), rails=()))], court=COURT)
    F, l = between((.1, -12.4), (.1, 12.4))
    for x in (-3, 0, 3):
        FR.filling(m, F, box(x - .9, .3, x + .9, 4.4), x, .3, 1.8, 4.1, "door", .06, .04)
    m.relief(F, box(-5.4, 4.9, 5.4, 5.1), 0, 3.2, IRON, back=True)                                          # a roof of glass and iron over the door
    G, w = between((70.6, -6.4), (70.6, 6.4))
    for e in (-1, 1):
        for k in range(2):
            c = e * (4.0 + k * 1.35)
            m.block(G, c - .62, c + .62, -1, .9, -.62, .62)
            column(m, G.at([c, .9], 0), .42, 5.0)
        a, b = sorted((e * 3.4, e * 6.0))
        m.block(G, a, b, 5.9, 6.7, -.6, .6)
        m.block(G, a - .2, b + .2, 6.7, 7.0, -.85, .85)
        m.relief(G, box(a, -1, b, 5.9), -.5, -.35, back=True)
        trophy(m, G, e * 4.7, 7.0, 0, 1.9)
    grille(m, G, -3.4, 3.4, .1, 4.6, -.1)
    m.relief(G, LineString([(-3.4, 4.7), (-1.6, 5.6), (0, 6.3), (1.6, 5.6), (3.4, 4.7)]).buffer(.07), -.15, 0, GOLD, back=True)
    m.buds(G.at([0, 6.5], -.05), (.45, .1, .5), GOLD)
    return whole.union(box(70, 3.2, 71.3, 6.2)).union(box(70, -6.2, 71.3, -3.2))


# --- The Hôtel de Salm, chancellery of the Legion of Honour --------------------------------------------------------------------------------------

SALM = dict(pitch=3.3, rows=[dict(y=.7, high=3.5, wide=1.45, fill="fine", crown="flat"), dict(y=5.6, high=1.25, wide=1.25, top="eye", fill="blind", frame=.24)], ledges=[(.35, .25, .15), (4.95, .2, .12), (8.3, .75, .75)], rough=[(.6, 4.9, .55)], rail=1.0)
ROUND = dict(bays=1, rows=[dict(y=.5, high=4.1, wide=1.6, top="arch", fill="fine"), dict(y=5.7, high=1.25, wide=1.25, top="eye", fill="blind", frame=.24)], order=[(.4, 8.0, .72, .5, "round")], ledges=[(8.55, .7, 1.2)])
HONOUR = dict(pitch=3.2, rows=[dict(y=.8, high=3.2, wide=1.4, fill="fine"), dict(y=5.0, high=1.6, wide=1.3)], ledges=[(4.4, .25, .2), (8.3, .7, .6)])


def salm(m, plans, site):
    """One storey on the river around a rotunda with a flat dome, a court with a colonnade, and a triumphal arch on the street."""
    whole = whole_of(plans, .12)
    c, r = arr(-1.3, -12.95), 6.9
    drum = Point(c).buffer(r, quad_segs=6)
    lanes = box(-73.2, -30, -35.9, 3.2).intersection(whole)
    south = box(-80, 11.4, -29, 28)
    parts = [(drum.union(box(-8, -19.6, 0, -6.4)), 9.6, FLAT, ROUND), (south, 12.0, hip(12.0, 14.2, 5), dict(HONOUR, rows=[*HONOUR["rows"], dict(y=8.4, high=1.7, wide=1.2)], ledges=[(4.4, .25, .2), (11.2, .7, .6)])),
        (box(-37, -19.6, -29, -6.4), 10.6, FLAT, PLAIN), (box(-80, -30.1, -69.4, 3.6), 5.8, FLAT, PLAIN), (box(-53, -.3, -30.5, 14.4).union(box(-70, -1, -52.8, 2.8)).union(box(-71, -40.5, -30.6, -26.4)), 5.8, FLAT, dict(HONOUR, rows=HONOUR["rows"][:1], ledges=[(5.1, .6, .5)]))]
    block(m, whole, site, lambda p, n, l: SALM if p[0] > -31 else HONOUR, 9.2, [(1.1, 9.4), (7, 11.6)], parts, court=lambda p, n, l: None if -70.2 < p[0] < -35 and -27.2 < p[1] < 1.2 else HONOUR)
    m.lathe((*c, 0), [(r - .5, 9.6), (r - .5, 10.6), (r - .9, 10.7), (r - .95, 11.4), (r - 1.7, 13.1), (r - 3.2, 14.5), (r - 5, 15.3), (.5, 15.6), (.35, 16.2), (0, 16.3)], 28, VERDIGRIS)
    m.lathe((*c, 16.2), [(.07, 0), (.05, 5.4), (0, 5.5)], 6, IRON)
    for a in np.radians(np.arange(-75, 76, 30)):                                                           # statues along the edge of its roof
        d = arr(np.cos(a), np.sin(a))
        F, _ = between(c + d * (r + .2) - arr(-d[1], d[0]), c + d * (r + .2) + arr(-d[1], d[0]))
        m.block(F, -.4, .4, 9.6, 10.2, -.4, .4)
        figure(m, F, 0, 10.2, 0, 2.3, "robe", luck=int(a * 10))
    for (a, b) in (((-69.6, -26.5), (-30.9, -26.5)), ((-30.9, .35), (-69.6, .35))):                        # the colonnades of the court
        gallery(m, arr(*a), arr(*b), [(0, 2.3, -4.7)], 5.8, 2.6, 2.9, .45, ledges=[(5.1, .6, .45)], order=[(.1, 4.8, .5, .35, "round")], inside=dict(pitch=2.9, rows=[dict(y=.6, high=3.2, wide=1.3, fill="fine")]), rail=0)
    front(m, arr(-69.75, -26.4), arr(-69.75, .2), dict(pitch=2.9, rows=[dict(y=.2, high=4.4, wide=1.9, fill="open")], order=[(.1, 4.8, .5, .35, "round")], ledges=[(5.1, .6, .45)]), 5.8, gates=[(.1, 3.4, 5.4, "open")])
    G, w = Frame(arr(-35.85, -13.0, 0), arr(-1, 0, 0)), 12.8
    portico(m, G, -6.2, 6.2, 6, .8, 8.7, 1.7, .46, 1.5, 0)
    for k in range(4):
        m.block(G, -6.4, 6.4, -.5, .8 - k * .2, 0, 2.5 + k * .34)
    for x in (-3.7, 0, 3.7):
        FR.filling(m, G, round_top(1.7, 4.6, x, .8, 6), x, .8, 1.7, 4.6, "fine", .06, .04)
    H = Frame(arr(-73.5, -13.2, 0), arr(-1, 0, 0))                                                          # the triumphal arch
    court_gate(m, H, 0, 3.5, 6.3, 9.0, 1, .44, .8, "arms", 1.2)
    for a, b in (((-73.3, -29.3), (-73.3, -17.2)), ((-73.3, -9.2), (-73.3, 2.6))):
        front(m, arr(*b), arr(*a), dict(pitch=2.2, rows=[], order=[(.6, 4.8, .5, .45, "round")], ledges=[(5.1, .6, .9), (.3, .3, .8)]), 5.8)
    return whole.difference(box(-75.5, -15.0, -69.0, -11.4))


# --- The Bank of France, the Court of Audit, the Caisse des Dépôts, the ministry of war -----------------------------------------------------------------

BANK = dict(pitch=4.15, rows=[dict(y=1.1, high=3.1, wide=1.6, top="arch", fill="iron", crown="key"), dict(y=6.2, high=3.4, wide=1.5, crown="flat"), dict(y=11.2, high=2.7, wide=1.45), dict(y=15.4, high=2.2, wide=1.4)], rough=[(.3, 5.2, .52)], ledges=[(5.3, .4, .35), (10.4, .25, .2), (14.6, .25, .2), (19.1, .8, .8)],
    dormers=dict(kind="zinc", y=.6, wide=1.1, high=1.4, z=-.8, every=2))


def banque(m, plans, site):
    """The bank in the Hôtel de Toulouse and its blocks around. The survey hides its roofs: they follow the register's height. The old gate is on Rue La Vrillière."""
    whole = whole_of(plans, .5)
    old = dict(BANK, rows=[dict(BANK["rows"][0], only=[k for k in range(28) if k not in (6, 7, 8)]), *BANK["rows"][1:]], bays=28)
    block(m, whole, site, lambda p, n, l: old if 110 < l < 120 and n[0] < 0 else BANK, 19.9, mansard(19.9, 3.0, 1.7, 1.0, 6), court=COURT)
    a, b = arr(-174.2, 59.3), arr(-249.6, -29.1)
    d = (b - a) / np.hypot(*(b - a))
    c = a + d * 31.1
    F, l = between(c - d * 8, c + d * 8)
    if whole.contains(Point(c + F.n[:2] * 1.5)):
        F, l = between(c + d * 8, c - d * 8)
    q = round_top(3.2, 5.0, 0, 0, 9)
    m.relief(F, box(-3.4, -1.5, 3.4, 6.2).difference(q.union(box(-1.6, -1.6, 1.6, .1))), .0, .3)
    FR.filling(m, F, q, 0, 0, 3.2, 5.0, "door", .3, .15)
    m.relief(F, q.buffer(.55).difference(q).intersection(box(-3, 0, 3, 6)), .3, .5)
    FR.crown(m, F, "mask", 0, 5.2, 2.6, .4)
    for e in (-1, 1):
        FR.filling(m, F, box(e * 4.9 - .75, 0, e * 4.9 + .75, 3.0), e * 4.9, 0, 1.5, 3.0, "door", .2, .1)
        m.ledge(F, e * 4.9 - 1.0, e * 4.9 + 1.0, 3.1, .3, 0, .4)
        for x in (3.0, 6.3):
            m.relief(F, Polygon([(e * x - .3, 5.2), (e * x + .3, 5.2), (e * x + .3, 6.3), (e * x - .3, 6.3)]), 0, 1.0)
    m.block(F, -7.4, 7.4, 6.2, 6.5, 0, 1.4)
    balustrade(m, F, -7.4, 7.4, 6.5, .95, 1.2, 2.5)
    m.relief(F, box(-3.6, 5.4, 3.6, 6.15), .3, .62, DARK)
    FR.letters(m, F, "BANQUE DE FRANCE", 0, 5.58, .42, .62, .03, finish=GOLD)
    pediment(m, F, 0, 19.9, 7.2, 2.8, .3, 1.6)
    trophy(m, F, 0, 20.0, .3, 1.9)
    chimneys(m, [(u, 48.5, (0, 1), 2.6) for u in (-20, -50, -80, -120, -150)] + [(u, -46, (0, 1), 2.6) for u in (-20, -50, -80, -120)], 21, 26)
    return whole


AUDIT = dict(pitch=4.3, rows=[dict(y=1.1, high=4.4, wide=2.2, top="arch", fill="fine", crown="key"), dict(y=8.0, high=3.8, wide=1.8, crown="both", rail=1), dict(y=13.6, high=3.4, wide=1.75, crown="flat"), dict(y=19.8, high=2.2, wide=1.6)],
    rough=[(.3, 6.4, .6)], order=[(7.4, 18.0, .95, .35, "flat")], ledges=[(6.5, .55, .5), (18.0, .9, .9), (22.8, .6, .6)], dormers=dict(kind="stone", y=.4, wide=1.3, high=1.9, z=-.3, every=1, inner=True))
AUDIT_YARD = dict(AUDIT, order=(), rough=(), dormers=None, rows=[AUDIT["rows"][0], dict(AUDIT["rows"][1], crown=None, rail=0), AUDIT["rows"][2], AUDIT["rows"][3]])


def comptes(m, plans, site):
    """The Court of Audit on Rue Cambon, of 1912: its older palace on the Quai d'Orsay burned in 1871."""
    whole = whole_of(plans, .4)
    mid = box(-9, -22.7, 2, -9.7)
    middle = dict(AUDIT, bays=3, rows=[dict(y=.05, high=5.6, wide=2.6, top="arch", fill="gate", crown="mask", only=[1]), dict(AUDIT["rows"][0], only=[0, 2]), *AUDIT["rows"][1:]], order=[(7.4, 18.0, .95, .7, "round")], dormers=None)
    block(m, whole, site, AUDIT, 23.6, mansard(23.6, 4.4, 2.0, 1.6, 6), [(mid, 25.2, mansard(25.2, 4.0, 1.8, 1.0, 4), middle), (box(-90, -40, -52, 8), 21.6, mansard(21.6, 3.4, 1.7, 1.2, 5), AUDIT_YARD)], court=AUDIT_YARD)
    F, l = between((1.35, -22.7), (1.35, -9.7))
    pediment(m, F, 0, 25.2, 6.7, 2.9, .3, 1.6)
    for k, x in enumerate((-2.4, 2.4)):
        figure(m, F, x, 25.5, .5, 2.0, "seated_robe", luck=k, flip=x > 0)
    for v in (-6.0, -30.6):                                                                                # the stair towers in the court
        for k in range(8):
            t0, t1 = (k + .5) * np.pi / 4, (k + 1.5) * np.pi / 4
            front(m, arr(-39.4 + 2.6 * np.cos(t0), v + 2.6 * np.sin(t0)), arr(-39.4 + 2.6 * np.cos(t1), v + 2.6 * np.sin(t1)), dict(bays=1, rows=[dict(y=y, high=2.6, wide=1.0, top="arch") for y in (2.5, 8, 13.5, 19)], ledges=[(6.5, .4, .3), (22.8, .6, .6)]), 25.0)
        m.lathe((-39.4, v, 25.0), [(2.9, 0), (2.6, 1.6), (1.7, 3.0), (.5, 3.9), (.4, 4.6), (0, 5.6)], 12, SLATE)
    chimneys(m, [(-7, v, (1, 0), 2.6) for v in (-37, 5)] + [(-30, v, (0, 1), 2.6) for v in (-38, 3)], 27, 33)
    return whole


DEPOSIT = dict(pitch=4.2, rows=[dict(y=.9, high=3.9, wide=1.7, top="arch", fill="fine", crown="key"), dict(y=7.0, high=4.3, wide=1.7, crown="flat"), dict(y=13.0, high=2.8, wide=1.6)], rough=[(.3, 5.8, .6)], ledges=[(6.0, .5, .4), (12.3, .3, .25), (16.9, .5, .45), (19.6, .8, .8)], order=[(6.7, 16.7, .8, .25, "flat")], rail=1.0)
DEPOSIT_YARD = dict(DEPOSIT, order=(), rough=(), rail=0, rows=[*DEPOSIT["rows"], dict(y=17.4, high=1.5, wide=1.4)])


def cdc(m, plans, site):
    """The savings bank of the state, on the quay, on the ground of the Hôtel de Belle-Isle, which burned in 1871: two blocks with a court between them behind a screen of columns."""
    whole = whole_of(plans, .5)
    screen = box(-5.4, -14.8, .4, 17.0)
    block(m, whole, site, lambda p, n, l: DEPOSIT if p[0] > -24 and n[0] > .5 or abs(p[1]) > 50 or p[0] < -77 else DEPOSIT_YARD, 20.4, mansard(20.4, 2.4, 1.6, .8, 6), [(screen, 7.2, FLAT, dict(pitch=3.1, rows=[dict(y=.1, high=4.6, wide=1.7, top="arch", fill="iron", deep=.6)], order=[(.0, 5.5, .7, .55, "round")], ledges=[(6.2, .9, .9)], rail=.9))], court=DEPOSIT_YARD)
    chimneys(m, [(-9, v, (1, 0), 2.6) for v in (-42, -24, 26, 42)], 21, 26)
    return whole


WAR = dict(pitch=3.9, rows=[dict(y=1.0, high=3.2, wide=1.7, top="arch", fill="iron", crown="key"), dict(y=6.0, high=3.3, wide=1.55, crown="flat"), dict(y=10.8, high=2.6, wide=1.5), dict(y=14.4, high=1.6, wide=1.4)], rough=[(.3, 5.0, .5)], ledges=[(5.1, .4, .35), (10.0, .25, .2), (13.8, .25, .2), (16.7, .7, .75)],
    dormers=dict(kind="round", y=.4, wide=1.2, high=1.6, z=-.4, every=2, inner=True))


def defense(m, plans, site):
    """The ministry of war along Boulevard Saint-Germain, of 1877, with the clock in the pavilion in the middle of its long front."""
    whole = whole_of(plans, .6)
    a, b = arr(-33.4, -93.5), arr(-25.7, -79.3)
    d = (b - a) / np.hypot(*(b - a))
    n = arr(d[1], -d[0])                                                                                   # to the boulevard
    tower = Polygon([a + n * .6, b + n * .6, b - n * 13, a - n * 13])
    block(m, whole, site, WAR, 17.4, mansard(17.4, 2.8, 1.6, 1.2, 5.5), [(tower, 20.6, None, dict(WAR, bays=3, rows=[dict(y=.05, high=4.6, wide=2.6, top="arch", fill="gate", crown="mask", only=[1]), dict(WAR["rows"][0], only=[0, 2]), *WAR["rows"][1:3]], order=[(5.6, 16.4, .9, .5, "round")], ledges=[(5.1, .4, .35), (16.7, .8, 1.0), (20.0, .7, .8)], dormers=None))],
        court=dict(COURT, rows=COURT["rows"][:4]))
    steep(m, tower.intersection(whole).convex_hull.simplify(.8), 20.6, 27.4, 3.4, .9)
    c = (a + b) / 2 + n * .7
    F, l = between(c - d * 4, c + d * 4)
    m.relief(F, box(-2.2, 17.4, 2.2, 23.2), -2.5, .5)
    FR.dial(m, F, 0, 20.7, 1.5, .5)
    m.ledge(F, -2.5, 2.5, 23.2, .5, .5, .45)
    pediment(m, F, 0, 23.7, 2.6, 1.3, .4, 2.0)
    for e in (-1, 1):
        figure(m, F, e * 3.0, 17.6, .6, 2.4, "seated_robe", luck=e + 1, flip=e > 0)
    chimneys(m, [(-7, v, (1, 0), 2.6) for v in (-24, 0, 20)] + [(u, -90, (0, 1), 2.6) for u in (-65, -95)], 19, 24)
    return whole


#       place, direction of u, height of its ground, ids of the houses it replaces
PLACES = {
    "monnaie": (651514.5, 6862059.5, 48.4, 33.8, ("0000000241937821", "0000000241937989", "0000000241937990")),
    "hoteldieu": (652215.5, 6861725.7, -115.3, 34.8, ("0000000245184815", "0000000245184810")),
    "prefpolice": (652121.3, 6861801.1, -21.5, 35.5, ("0000000245184451",)),
    "quaidorsay": (649830.2, 6862704.9, 84.1, 32.6, ("0000000253248625",)),
    "lassay": (649942.1, 6862682.2, 80.0, 33.4, ("0000000309676160",)),
    "brienne": (650018.5, 6862399.3, -112.0, 32.5, ("0000000253246134", "0000000241935100", "0000000241935096")),
    "matignon": (650147.3, 6861849.6, 68.6, 35.9, ("0000000241934026",)),
    "beauvau": (649890.1, 6863754.7, -116.0, 33.2, ("0000000245172525",)),
    "banque": (651504.6, 6862844.7, -110.1, 35.15, ("0000000245182218",)),
    "comptes": (650542.5, 6863218.0, -29.6, 32.3, ("0000000245198988",)),
    "cdc": (650732.8, 6862395.1, 64.8, 34.2, ("0000000241935506",)),
    "defense": (650187.0, 6862453.3, 59.8, 32.4, ("0000000253246138",)),
    "salm": (650444.4, 6862526.6, 63.4, 33.5, ("0000000241935750",))}


def build(name, homes, survey, part=None):
    return HM.sited(PLACES[name], globals()[name], homes, survey, part)
