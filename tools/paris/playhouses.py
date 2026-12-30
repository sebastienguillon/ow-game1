"""The smaller theatres and music halls for bake.py: the boulevards, the gardens of the Champs-Élysées, Montmartre, and the pagoda of the Rue de Babylone.

The great ones (Châtelet, Odéon, Opéra-Comique, Comédie, Rex, Folies, Olympia) are in monuments_theatres.py. Ground plans from the register, heights from the laser scan, fronts from photos.
Local coordinates (m): u points out of the front named in PLACES, v to the left of whoever comes out of it, z up. What isn't in any photo (Trianon, Cigale, Pleyel, Gymnase from close by) follows its neighbours of the same years.
"""
import numpy as np
import shapely
import shapely.affinity
from shapely.geometry import Point, Polygon, box

import fronts as FR
import louvre as LV
import mansions as HM
import town_halls as TH
from churches import SLATE, between, column, pediment, round_top
from fronts import CREAM, GLOW, NEON, disc, figure, letters, portico, slab, steep, trophy
from louvre import CLAY, PAINT, balustrade
from mansions import COURT, FLAT, PLAIN, block, chimneys, hip, immeuble, mansard, whole_of
from metro_roofs import VERDURE
from ministries import DRAWN
from monuments import SCARLET
from monuments_centre import MIMOSA
from monuments_south import AZURE, bars
from monuments_trades import canopy
from monuments_west import PANE
from notre_dame import DARK, GLASS, IRON, LEAD, STONE, WOOD, Frame
from monuments_west import shell
from town_halls import merged

USES = (FR, HM, TH)
arr = lambda *q: np.array(q, float)
GILT, SMOKE = 13, 15                                                             # brass, dark glass


def posters(m, F, xs, y=1.0, wide=1.0, high=1.6, z=.05):
    """Glass cases with bills beside the doors."""
    for k, x in enumerate(xs):
        m.block(F, x - wide / 2 - .08, x + wide / 2 + .08, y - .08, y + high + .08, 0, z, IRON)
        m.relief(F, box(x - wide / 2, y, x + wide / 2, y + high), z, z + .02, (CREAM, MIMOSA, SCARLET, CREAM)[k % 4], sides=False)


def doors(m, F, x0, x1, n, high, z=.12, finish=WOOD, frame=STONE):
    """A row of doors with panes in a wall."""
    w = (x1 - x0) / n
    for k in range(n):
        x = x0 + (k + .5) * w
        m.relief(F, box(x - w * .42, -.3, x + w * .42, high), z - .06, z, finish)
        for e in (-1, 1):
            m.relief(F, box(x + e * w * .2 - w * .15, .9, x + e * w * .2 + w * .15, high - .25), z, z + .02, GLASS, sides=False)


# --- Avenue Montaigne: Perret and Bourdelle, 1913 ----------------------------------------------------------------------------------------------------

def tce(m, plans, site):
    whole = whole_of(plans, .5)
    head = whole.intersection(box(-13.5, -20, 2, 20))
    hall = whole.intersection(box(-77, -30, -18, 14.5))
    side = dict(pitch=6.2, rows=[dict(y=y, high=1.6, wide=1.3, fill="iron", frame=.1) for y in (8.4, 12.2, 16.0, 19.4)], order=[(6.6, 21.6, 1.1, .14, "strip")], ledges=[(5.9, .3, .2), (21.8, .5, .45)], finish=PAINT, trim=PAINT)
    plain = dict(pitch=4.6, rows=[dict(y=y, high=1.6, wide=1.3, frame=0) for y in (4.0, 8.0, 12.0, 16.0)], finish=STONE)
    block(m, whole, site, plain, 19.0, FLAT, [(hall, 28.6, FLAT, dict(PLAIN, ledges=[(28.0, .4, .3)])), (head, 23.0, FLAT, lambda p, n, l: None if n[0] > .8 else side if n[1] > .3 else plain)], court=None)
    F, l = between((.5, -12.3), (.5, 11.8))
    white = PAINT
    wins = [box(x - w / 2, y, x + w / 2, y + h) for x in (-5.4, 0, 5.4) for w, y, h in ((1.9, 8.2, 1.6), (2.3, 11.2, 5.0))]
    way = box(-9.2, -1.6, 9.2, 4.9)
    frieze = box(-8.2, 18.6, 8.2, 21.9)
    m.relief(F, box(-l / 2, -1.5, l / 2, 23.6).difference(shapely.union_all([*wins, way, frieze])), -.5, 0, white, back=True)
    m.relief(F, frieze, -.5, -.42, white, sides=False)
    for k, x in enumerate((-5.5, 0, 5.5)):
        for j, kind in enumerate((("gown_step", "gown_raise", "robe"), ("gown_rest", "youth", "gown_step"), ("robe", "gown_raise", "gown_rest"))[k]):
            figure(m, F, x - 1.55 + j * 1.55, 18.75, -.3, 2.85, kind, white, luck=k * 3 + j, flip=(k + j) % 2 == 1)
        for e in (-1, 1):
            m.relief(F, box(x + e * 2.68 - .1, 18.6, x + e * 2.68 + .1, 21.9), -.42, 0, white)
    for q in wins:
        a, b, c, d = q.bounds
        FR.filling(m, F, q, (a + c) / 2, b, c - a, d - b, "iron", -.35, .2, GILT)
        m.relief(F, q.buffer(.16, join_style="mitre").difference(q), 0, .08, GILT)
    for x in (-11.4, -9.6, -3.3, -2.1, 2.1, 3.3, 9.6, 11.4):
        m.relief(F, box(x - .42, 5.9, x + .42, 17.9), 0, .22, white)
        m.relief(F, box(x - .5, 17.5, x + .5, 17.9), 0, .3, white)
    m.ledge(F, -l / 2 - .1, l / 2 + .1, 18.2, .3, 0, .25, white)
    m.ledge(F, -l / 2 - .4, l / 2 + .4, 23.7, .7, 0, .9, white)
    slab(m, box(-13.5, -12.3, .5, 11.8), 23.9)
    # five doors under a marble roof with gilt letters
    m.relief(F, way, -1.6, -1.5, DARK, sides=False)
    doors(m, F.moved(z=-1.6), -8.6, 8.6, 5, 3.4, .16, GILT)
    for x in np.linspace(-9.2, 9.2, 6):
        m.block(F, x - .35, x + .35, -1.5, 4.9, -1.6, .02, white)
    canopy(m, box(.45, -10.2, 4.3, 9.7), 4.9, .55, PAINT, GLOW)
    letters(m, F, "THEATRE DES CHAMPS ELYSEES", 0, 5.0, .62, 3.86, .06, .14, GILT)
    # the two wings, with a relief above their doors
    for a, b in (((0, -18.6), (0, -12.3)), ((0, 11.8), (0, 18.5))):
        G, l = between(a, b)
        h = [box(x - .7, y, x + .7, y + 1.7) for x in (-1.5, 1.5) for y in (12.2, 15.6, 18.8)]
        r = box(-2.3, 7.4, 2.3, 10.6)
        m.relief(G, box(-l / 2, -1.5, l / 2, 23.0).difference(shapely.union_all([*h, r])), -.4, 0, white, back=True)
        for q in h:
            m.relief(G, q, -.4, -.3, GLASS, sides=False)
        m.relief(G, r, -.4, -.3, white, sides=False)
        for j, kind in enumerate(("gown_raise", "robe", "gown_step")):
            figure(m, G, -1.4 + j * 1.4, 7.5, -.2, 2.75, kind, white, luck=j + 5, flip=j == 2)
        doors(m, G, -2.4, 2.4, 2, 3.2, .12, IRON)
        m.block(G, -3.0, 3.0, 4.2, 4.5, 0, 1.2, white)
        m.ledge(G, -l / 2, l / 2, 23.0, .5, 0, .45, white)
    return whole


# --- The boulevards ----------------------------------------------------------------------------------------------------------------------------------

HAUSSMANN = immeuble((4.6, 7.9, 11.2, 14.4), 17.6, pitch=3.2, rails=(1, 3), crowns=(1, 2), rough=[(4.4, 7.4, .6)], dormers=dict(kind="zinc", y=.5, wide=1.1, high=1.7, z=-.2, every=1, inner=True))


def portemartin(m, plans, site):
    """1873: a great arch over three windows, with Comedy and Drama above."""
    whole = whole_of(plans, .6)
    v0, v1 = 1.2, 19.9
    face = box(-9, v0, 1, v1)
    block(m, whole, site, dict(HAUSSMANN), 18.4, mansard(18.4, 4.0, 1.5, 1.2, 6), [(face, 20.4, [(.4, 20.7), (7, 22.4)], lambda p, n, l: None if n[0] > .8 else PLAIN), (whole.intersection(box(-34, -4, -9, 15)), 24.6, hip(24.6, 30.4, 9), PLAIN)], court=COURT)
    F, l = between((0, v0), (0, v1))
    big = round_top(12.4, 11.0, 0, 6.0, 14)
    below = [round_top(2.4, 4.4, x, .1, 7) for x in (-7.2, -3.6, 0, 3.6, 7.2)]
    out = [box(x - .75, 7.2, x + .75, 10.4) for x in (-7.9, 7.9)]
    m.relief(F, box(-l / 2, -1.5, l / 2, 20.4).difference(shapely.union_all([big, *below, *out])), -.7, 0, back=True)
    m.relief(F, big.buffer(.55).difference(big).intersection(box(-20, 6.0, 20, 30)), 0, .3)
    wins = [round_top(2.9, 6.6, 0, 6.3, 9), box(-5.2, 6.3, -2.6, 9.7), box(2.6, 6.3, 5.2, 9.7)]
    m.relief(F, big.difference(shapely.union_all(wins)), -.7, -.6)
    for q, k in zip(wins, ("iron", "iron", "iron")):
        a, b, c, d = q.bounds
        FR.filling(m, F, q, (a + c) / 2, b, c - a, d - b, k, -.6, .3)
    for x in (-5.9, -1.9, 1.9, 5.9):
        column(m, F.at([x, 6.0], -.35), .3, 4.0)
    for e in (-1, 1):
        m.ledge(F, *sorted((e * 1.7, e * 6.1)), 10.2, .3, -.6, .45)
        pediment(m, F, e * 7.9, 10.7, 1.15, .6, .12, .2)
    pediment(m, F, 0, 13.0, 2.1, 1.0, -.2, .4)
    for x, k in ((-1.5, "seated_robe"), (1.5, "seated_robe"), (0, "gown_raise")):
        figure(m, F, x, 13.9 if x == 0 else 13.5, -.35, 2.0 if x == 0 else 1.6, k, luck=int(x) + 2, flip=x > 0)
    m.buds(F.at([0, 17.5], .3), (.55, .6, .4), STONE)
    for q in below:
        FR.filling(m, F, q, q.centroid.x, .1, 2.4, 4.4, "gate", -.5, .1)
    m.ledge(F, -l / 2, l / 2, 5.4, .5, 0, .5)
    balustrade(m, F, -6.6, 6.6, 5.5, .9, .75, 2.2)
    m.block(F, -6.8, 6.8, 5.2, 5.5, 0, 1.0)
    m.ledge(F, -l / 2 - .1, l / 2 + .1, 19.2, .3, 0, .25)
    m.ledge(F, -l / 2 - .2, l / 2 + .2, 20.4, .8, 0, .8)
    letters(m, F, "THEATRE DE LA PORTE ST MARTIN", 0, 18.25, .55, .02, .08)
    canopy(m, box(.05, v0 + 2.5, 2.4, v1 - 2.5), 4.75, .22, IRON, PANE)
    chimneys(m, [(-7, -9, (1, 0), 2.4), (-7, 1.0, (1, 0), 2.4)], 21, 26.6)
    return whole


def renaissance(m, plans, site):
    """1873, by Charles de Lalande: the narrow end looks at the arch of the Porte Saint-Martin (-v)."""
    whole = whole_of(plans, .4)
    rows = [dict(y=.6, high=4.6, wide=2.3, top="arch", fill="iron", crown="mask"), dict(y=6.6, high=3.5, wide=1.5, crown="round", rail=1), dict(y=11.6, high=1.7, wide=1.7, top="eye", fill="iron"), dict(y=18.4, high=2.1, wide=1.4, crown="flat")]
    kind = dict(pitch=3.9, rows=rows, rough=[(.4, 5.6, .7)], ledges=[(5.9, .5, .5), (16.9, .9, .9), (21.2, .5, .5)], order=[(6.2, 14.9, .7, .5, "round")], dormers=dict(kind="eye", y=.6, wide=1.3, high=1.6, z=-.3, every=2, start=1))
    end = dict(kind, bays=3, order=[(6.2, 14.9, .75, .6, "rounds")])
    block(m, whole, site, lambda p, n, l: end if n[1] < -.8 else kind, 21.4, [(.4, 21.7), (1.9, 25.4), (6, 26.6)], court=None)
    F, l = between((-14.1, -13.1), (0, -13.2))
    letters(m, F, "THEATRE DE LA RENAISSANCE", 0, 15.5, .62, .52, .08)
    m.relief(F, box(-2.0, 21.4, 2.0, 22.6), -.8, .1, back=True)
    q = FR.segment(6.4, 1.8, 1.7, 0, 22.4)
    m.relief(F, q, -.9, .35, back=True)
    m.relief(F, FR.segment(5.0, 1.2, 1.2, 0, 22.7), .35, .37, STONE)
    trophy(m, F, 0, 22.6, .5, 1.3)
    for e in (-1, 1):
        figure(m, F, e * 1.55, 18.0, .55, 3.4, "caryatid", luck=3, flip=e > 0)
        balustrade(m, F, *sorted((e * 2.6, e * 6.6)), 17.8, .8, .75, 2.0)
    chimneys(m, [(-9, 11.5, (1, 0), 3.0), (-5, -1, (0, 1), 2.4)], 23, 29)
    return whole


def gymnase(m, plans, site):
    """1820, rebuilt inside again and again: a loggia of columns between two flat wings, and a gable."""
    whole = whole_of(plans, .5).intersection(box(-60, -30, .15, 30))                # the second plan is its glass roof
    face = whole.intersection(box(-9, -12.5, 1, 12.5))
    block(m, whole, site, dict(COURT), 14.6, hip(14.6, 19.4, 10), [(face, 14.6, [(.4, 14.9), (6, 17.2)], lambda p, n, l: None if n[0] > .8 else PLAIN)], court=COURT)
    F, l = between((0, -11.9), (0, 11.9))
    tall = [round_top(1.9, 5.0, x, 6.2, 7) for x in (-5.4, -1.8, 1.8, 5.4)]
    side = [box(x - .8, 6.6, x + .8, 10.2) for x in (-9.6, 9.6)]
    ground = [round_top(2.3, 4.2, x, .1, 7) for x in (-9.6, -5.4, -1.8, 1.8, 5.4, 9.6)]
    m.relief(F, box(-l / 2, -1.5, l / 2, 14.6).difference(shapely.union_all([*tall, *side, *ground])), -.7, 0, CREAM, back=True)
    for q in (*tall, *side):
        a, b, c, d = q.bounds
        FR.filling(m, F, q, (a + c) / 2, b, c - a, d - b, "fine", -.55, .2)
    for q in ground:
        FR.filling(m, F, q, q.centroid.x, .1, 2.3, 4.2, "door", -.5, .1)
    for x in (-7.3, -3.6, 0, 3.6, 7.3):
        column(m, F.at([x, 6.0], .45), .36, 6.0)
    m.block(F, -7.9, 7.9, 12.0, 12.9, 0, .95, CREAM)
    m.ledge(F, -l / 2, l / 2, 5.6, .5, 0, .9)
    FR.railing(m, F, -7.7, 7.7, 5.7, .95, .0, .85, slab=False)
    m.ledge(F, -l / 2 - .1, l / 2 + .1, 14.0, .6, 0, .6)
    pediment(m, F, 0, 14.1, 6.0, 2.3, .3, .9)
    trophy(m, F, 0, 14.4, .3, 1.5)
    for x in (-9.6, 9.6):
        FR.crown(m, F, "gable", x, 10.2, 1.6)
    letters(m, F, "THEATRE DU GYMNASE", 0, 12.15, .6, .97, .06, finish=GILT)
    canopy(m, box(.05, -9.4, 2.6, 9.4), 4.6, .3, IRON, PANE)
    return whole


def varietes(m, plans, site):
    """1807: two rows of four columns and a gable, no wider than a house."""
    whole = whole_of(plans, .4)
    block(m, whole, site, dict(COURT), 15.0, hip(15.0, 19.6, 9), [(whole.intersection(box(-14.3, -4.5, 1, 4.5)), 13.6, FLAT, lambda p, n, l: None if n[0] > .8 else PLAIN), (whole.intersection(box(-80, -14, -57, 0)), 18.6, FLAT, dict(COURT))], court=COURT)
    F, l = between((-1.6, -3.75), (-1.6, 3.85))
    m.relief(F, box(-l / 2, -1.5, l / 2, 13.6).difference(shapely.union_all([round_top(1.5, h, x, y, 7) for x in (-2.1, 0, 2.1) for y, h in ((.1, 3.6), (6.4, 3.9))])), -.4, 0, back=True)
    for x in (-2.1, 0, 2.1):
        FR.filling(m, F, round_top(1.5, 3.6, x, .1, 7), x, .1, 1.5, 3.6, "door", -.35, .1)
        FR.filling(m, F, round_top(1.5, 3.9, x, 6.4, 7), x, 6.4, 1.5, 3.9, "fine", -.35, .1)
    G = F.moved(z=1.6)
    for y, high, r in ((0, 4.9, .4), (6.2, 4.6, .34)):
        for x in (-3.3, -1.1, 1.1, 3.3):
            column(m, G.at([x, y], -.45), r, high)
    m.block(G, -l / 2, l / 2, 4.9, 6.2, -2.0, .05)
    m.ledge(G, -l / 2, l / 2, 6.0, .3, 0, .2)
    m.block(G, -l / 2, l / 2, 10.8, 12.0, -2.0, .05)
    m.ledge(G, -l / 2 - .1, l / 2 + .1, 12.0, .35, 0, .4)
    balustrade(m, G, -3.6, 3.6, 6.2, .8, -.35, 2.4)
    pediment(m, G, 0, 12.0, l / 2 + .2, 1.9, .1, 1.6)
    letters(m, G, "THEATRE DES VARIETES", 0, 5.25, .42, .06, .05)
    return whole


def antoine(m, plans, site):
    """1866, the Menus-Plaisirs, white with a frieze of coloured tiles; Antoine's from 1897."""
    whole = whole_of(plans, .5)
    face = whole.intersection(box(-6, -11, 1, 11))
    block(m, whole, site, dict(PLAIN), 14.6, hip(14.6, 18.4, 9), [(face, 12.6, FLAT, lambda p, n, l: None if n[0] > .8 else PLAIN)], court=None)
    F, l = between((0, -9.5), (0, 9.6))
    xs = [-8.0, -5.9, -3.0, -1.0, 1.0, 3.0, 5.9, 8.0]
    tall = [round_top(1.35, 2.9, x, 4.9, 7) for x in xs]
    high = [box(x - w, 9.3, x + w, 11.3) for x, w in ((-7.9, .5), (-5.2, .5), (-1.6, .55), (0, .75), (1.6, .55), (5.2, .5), (7.9, .5))]
    m.relief(F, box(-l / 2, -1.5, l / 2, 12.2).difference(shapely.union_all([*tall, *high, box(-9.0, -1.6, 9.0, 3.9)])), -.5, 0, PAINT, back=True)
    for q in (*tall, *high):
        a, b, c, d = q.bounds
        FR.filling(m, F, q, (a + c) / 2, b, c - a, d - b, "iron", -.4, .15)
    for q in tall:
        m.relief(F, q.buffer(.2).difference(q.buffer(.02)).intersection(box(-20, 6.9, 20, 9)), 0, .08, AZURE)
    for x in (-9.2, -4.55, -4.2, 4.2, 4.55, 9.2):
        column(m, F.at([x, 4.7], .2), .15, 3.3)
        LV.pilaster(m, F, x, .34, 9.0, 11.9, .12)
    m.relief(F, box(-l / 2, 8.15, l / 2, 8.85), 0, .05, VERDURE)
    for k, x in enumerate(np.arange(-9.1, 9.2, .65)):
        m.relief(F, disc(x, 8.5, .19, 3), .05, .08, (SCARLET, MIMOSA, AZURE)[k % 3], sides=False)
    for y, t, o in ((8.05, .16, .22), (9.0, .2, .28), (4.6, .3, .5)):
        m.ledge(F, -l / 2, l / 2, y, t, 0, o, PAINT)
    FR.railing(m, F, -2.6, 2.6, 9.05, .9, 0, .8, slab=True)
    for x in (-6.5, 6.5):
        m.buds(F.at([x, 10.3], .06), (.38, .55, .12), 11)
    gable = Polygon([(-l / 2 - .3, 12.2), (-4.2, 12.2), (0, 14.4), (4.2, 12.2), (l / 2 + .3, 12.2), (l / 2 + .3, 12.6), (4.4, 12.6), (0, 14.9), (-4.4, 12.6), (-l / 2 - .3, 12.6)])
    m.relief(F, gable, -.6, .5, SCARLET, back=True)
    m.relief(F, Polygon([(-4.2, 12.2), (4.2, 12.2), (0, 14.4)]), -.5, .05, PAINT, back=True)
    letters(m, F, "THEATRE ANTOINE", 0, 12.4, .42, .06, .05, finish=AZURE)
    # the ground floor: a dark porch between two cafes
    m.relief(F, box(-9.0, -1.6, 9.0, 3.9), -1.0, -.95, DARK, sides=False)
    for a, b in ((-9.0, -3.2), (3.2, 9.0)):
        for x in np.linspace(a + .8, b - .8, 4):
            m.relief(F, box(x - .62, .5, x + .62, 2.9), -.95, -.85, SMOKE)
            m.block(F, x + .66, x + .78, -1, 3.9, -.95, -.7, WOOD)
        m.block(F, a, b, 3.1, 3.9, -.9, .1, WOOD)
        m.block(F, a, b, -1, .5, -.9, -.6, WOOD)
    m.block(F, -3.2, 3.2, 3.3, 4.7, -.9, .9, IRON)
    letters(m, F, "THEATRE", 0, 4.15, .36, .92, .05, .16, GLOW)
    letters(m, F, "ANTOINE", 0, 3.5, .46, .92, .05, .18, NEON)
    doors(m, F.moved(z=-1.0), -2.8, 2.8, 4, 2.6, .2, IRON)
    return whole


# --- The gardens of the Champs-Élysées ---------------------------------------------------------------------------------------------------------------

def ring_of(c, r, n, turn=0.0):
    a = np.radians(turn) + np.arange(n) * 2 * np.pi / n
    return Polygon(np.column_stack([c[0] + r * np.cos(a), c[1] + r * np.sin(a)]))


def marigny(m, plans, site):
    """1883, built by Garnier for a panorama: a blind drum with twelve sides in a ring of foyers."""
    c = (-27.4, 0.0)
    whole = whole_of(plans, .4)
    drum = ring_of(c, 19.9, 12, 15)
    stage = whole.intersection(box(-13.4, -11.0, 1, 11.0)).difference(drum.buffer(.05))
    ring = merged(whole, drum).difference(stage)
    low = dict(bays=3, rows=[dict(y=.2, high=3.5, wide=2.1, fill="door", sill=False), dict(y=4.6, high=1.3, wide=1.5, fill="iron", frame=.08)], order=[(.2, 6.2, .7, .18, "flat")], ledges=[(4.05, .22, .16), (6.4, .5, .5)], rail=.8, finish=CREAM, trim=CREAM)
    high = dict(bays=1, rows=[], order=[(7.4, 14.0, 1.1, .3, "flat")], ledges=[(12.6, .3, .2), (14.6, .8, .7)], finish=CREAM, trim=CREAM)
    back = dict(pitch=4.0, rows=[dict(y=y, high=1.7, wide=1.3) for y in (1.0, 5.0, 9.0)], ledges=[(12.6, .3, .2), (14.6, .6, .5)], finish=CREAM, trim=CREAM)
    shell(m, [(ring.difference(drum), 6.8, FLAT, FR.walls(m, lambda p, n, l: low)), (stage, 15.6, FLAT, FR.walls(m, lambda p, n, l: back)), (drum, 15.2, None, FR.walls(m, lambda p, n, l: high))])
    steep(m, drum, 15.2, 19.6, 14.8, 0, LEAD, over=.3)
    m.lathe((*c, 19.0), [(5.0, 0), (5.0, .6), (4.2, .7), (4.2, 3.4), (5.0, 3.6), (5.0, 4.0), (3.6, 4.7), (1.5, 5.4), (.5, 5.8), (.1, 7.6), (0, 7.6)], 12, LEAD)
    for k in range(12):
        a = np.radians(15 + k * 30)
        m.block(Frame((c[0], c[1], 0), (np.cos(a), np.sin(a), 0)), -.75, .75, 20.1, 22.2, 4.1, 4.28, GLASS)
    # names of composers on the frieze, and the lit sign over the doors
    p = shapely.get_coordinates(shapely.geometry.polygon.orient(drum, 1.0))[:-1]
    names = ["OFFENBACH", "MOLIERE", "BIZET", "GOUNOD", "MARIVAUX", "AUBER", "CORNEILLE", "RACINE", "HEROLD", "MUSSET", "REGNARD", "LULLY"]
    for i in range(12):
        F, l = between(p[i], p[(i + 1) % 12])
        if not stage.buffer(1.5).contains(Point(*F.at([0, 0], .5)[:2])):
            letters(m, F, names[i], 0, 13.2, .62, .02, .07, finish=CREAM)
    # the porch looks to the avenue
    a = np.radians(-60)
    F = Frame((c[0] + 24.05 * np.cos(a), c[1] + 24.05 * np.sin(a), 0), (np.cos(a), np.sin(a), 0))
    o, r, n = arr(*F.o[:2]), F.r[:2], F.n[:2]
    canopy(m, Polygon([o - r * 6, o - r * 6 + n * 3.4, o + r * 6 + n * 3.4, o + r * 6]), 3.9, .5, GILT, GLOW)
    letters(m, F, "THEATRE MARIGNY", 0, 4.6, .6, 3.0, .08, .16, NEON, back=True)
    return whole


def glace(m, plans, site):
    """The skating rink of 1893 (Palais de Glace), since 1981 the Théâtre du Rond-Point: a round hall under a roof of glass, with a temple's porch."""
    c = (-25.6, 0.0)
    whole = whole_of(plans, .4)
    n = 24
    drum = ring_of(c, 20.1, n, 7.5)
    porch = box(-7, -4.6, 0, 4.6)
    back = whole.intersection(box(-70, -19, -38, 19)).difference(drum.buffer(.05))
    side = dict(bays=1, rows=[dict(y=1.2, high=3.4, wide=2.2, fill="cross"), dict(y=7.4, high=3.0, wide=2.6, fill="blind", frame=.12)], order=[(.8, 11.8, .9, .16, "flat")], ledges=[(6.0, .35, .25), (12.0, .35, .25), (13.6, .7, .6)], base=.8, finish=CREAM, trim=CREAM)
    rear = dict(pitch=4.4, rows=[dict(y=1.0, high=3.0, wide=1.6, crown="flat"), dict(y=5.4, high=1.8, wide=1.5)], ledges=[(8.3, .55, .5)], base=.8, finish=CREAM, trim=CREAM)
    front_ = lambda p, n, l: DRAWN(p, n, l) if n[0] > .97 else side
    shell(m, [(back, 9.0, [(.4, 9.3), (6, 10.2)], FR.walls(m, lambda p, n, l: rear)), (drum, 14.0, None, FR.walls(m, front_))])
    i = drum.buffer(.4, join_style="mitre")
    rings = [(20.5, 14.2), (13.6, 18.0), (12.6, 18.1), (5.0, 21.6)]
    m.lathe((*c, 0), [(r, y) for r, y in rings[:2]], n, LEAD)
    m.lathe((*c, 0), [(r, y) for r, y in rings[2:]], n, PANE)
    for k in range(n):
        a = np.radians(k * 360 / n)
        d = arr(np.cos(a), np.sin(a))
        bars(m, arr((*(c + d * 13.4), 18.1)), arr((*(c + d * 5.0), 21.65)), .16, CREAM)
    m.lathe((*c, 0), [(5.3, 21.4), (5.3, 21.9), (3.0, 22.4), (3.0, 24.6), (3.6, 24.8), (3.6, 25.1), (1.6, 26.2), (.4, 26.6), (.1, 28.0), (0, 28.0)], 12, LEAD)
    F, l = between((-6.0, -4.6), (-6.0, 4.6))
    G, _ = between((-5.7, -2.7), (-5.7, 2.7))
    m.relief(G, box(-2.65, -1.5, 2.65, 14.0), -.4, 0, CREAM, back=True)
    m.relief(G, box(-1.5, 0, 1.5, 4.9), .0, .1, WOOD)
    portico(m, F, -4.6, 4.6, 4, .3, 6.6, 5.5, .42, 1.5, 2.1, 3.2)
    m.block(F, -4.9, 4.9, -1.5, .3, -1, 6.2)
    trophy(m, F, 0, 8.2, 5.9, 1.2)
    letters(m, F, "THEATRE DU ROND POINT", 0, 6.95, .42, 5.92, .06, finish=GILT)
    return shapely.union_all([whole.difference(porch), box(-1.0, -4.6, .3, -3.4), box(-1.0, 3.4, .3, 4.6)])


def cardin(m, plans, site):
    """The Théâtre des Ambassadeurs (1929), Pierre Cardin's from 1970 on: a white pavilion among trees."""
    whole = whole_of(plans, .5)
    kind = dict(pitch=4.2, rows=[dict(y=.5, high=4.6, wide=3.0, fill="iron", frame=0, deep=.4)], ledges=[(5.6, .5, .4), (6.9, .3, .25)], order=[(.3, 5.4, .55, .3, "round")], finish=PAINT, trim=PAINT, base=.4)
    ends = dict(bays=3, rows=[dict(y=.5, high=4.4, wide=2.2, fill="iron", frame=0, deep=.4), dict(y=7.0, high=1.9, wide=1.9, fill="cross")], ledges=[(5.6, .5, .4), (9.4, .5, .5)], order=[(.3, 5.4, .55, .2, "flat")], finish=PAINT, trim=PAINT, base=.4)
    end = [(whole.intersection(box(-30, a, 2, b)), 10.0, FLAT, ends) for a, b in ((-40, -25.4), (25.2, 40), (-5.6, 5.0))]
    block(m, whole, site, kind, 7.2, [(.3, 7.3), (4.5, 7.4), (4.6, 9.0), (6, 9.5)], end, court=None)
    for a, b in (((-.5, -5.6), (-.5, 5.0)), ((-23.8, 5.0), (-23.8, -5.6))):
        F, l = between(a, b)
        canopy(m, Polygon(F.at(arr((-2.6, 0), (2.6, 0), (2.6, 0), (-2.6, 0)), arr(0, 0, 3.2, 3.2))[:, :2]).buffer(0), 3.2, .3, PAINT, GLOW)
        letters(m, F, "ESPACE", 0, 5.0, .4, .42, .05, finish=IRON)
        doors(m, F, -1.9, 1.9, 2, 2.6, .3, AZURE)
    return whole


# --- Square Émile-Chautemps ---------------------------------------------------------------------------------------------------------------------------

def gaite(m, plans, site):
    """1862, by Hittorff and Cusin: five arches of doors, five of a loggia; Offenbach ran it. In 1984 it was empty, waiting for its toys."""
    whole = whole_of(plans, .5)
    face = whole.intersection(box(-13, -9.5, 1, 9.6))
    side = dict(COURT)
    block(m, whole, site, side, 23.6, hip(23.6, 29.6, 11), [(face, 22.6, mansard(22.6, 3.4, 1.4, 1.0, 5), lambda p, n, l: None if n[0] > .8 else PLAIN)], court=COURT)
    F, l = between((0, -9.1), (0, 9.1))
    xs = np.arange(-2, 3) * 3.5
    low = [round_top(2.5, 5.6, x, .1, 8) for x in xs]
    mid = [round_top(2.7, 6.2, x, 7.6, 8) for x in xs]
    eye = [box(x - .55, 16.2, x + .55, 18.0) for x in xs] + [box(x - .55, 19.8, x + .55, 21.4) for x in xs]
    m.relief(F, box(-l / 2, -1.5, l / 2, 22.6).difference(shapely.union_all([*low, *mid, *eye])), -.8, 0, back=True)
    for q in low:
        x = q.centroid.x
        m.relief(F, q, -.7, -.65, CLAY, sides=False)
        for e in (-1, 1):
            m.relief(F, box(x + e * .55 - .38, .9, x + e * .55 + .38, 2.9), -.65, -.6, GLASS, sides=False)
        m.relief(F, q.buffer(-.25).intersection(box(x - 2, 3.4, x + 2, 9)).difference(box(x - .06, 0, x + .06, 9)), -.65, -.6, GLASS, sides=False)
    for q in mid:
        a, b, c, d = q.bounds
        m.relief(F, q, -2.6, -2.5, WOOD, sides=False)
        FR.filling(m, F.moved(z=-2.4), q.buffer(-.25), (a + c) / 2, b, c - a - .5, d - b - .3, "iron", -.1, .1)
        slab(m, Polygon(F.at(arr((a, 0), (c, 0), (c, 0), (a, 0)), arr(-2.6, -2.6, 0, 0))[:, :2]).buffer(0), 7.6)
        for e in (-1, 1):
            m.lathe(F.at([(a + c) / 2 + e * 1.12, 7.6], -.5), [(.24, 0), (.24, .3), (.17, .4), (.15, 3.6), (.26, 3.85), (.26, 4.0), (0, 4.0)], 8, CLAY)
        m.relief(F, q.buffer(.25).difference(q).intersection(box(-20, 11, 20, 20)), 0, .12)
    for q in eye:
        a, b, c, d = q.bounds
        FR.filling(m, F, q, (a + c) / 2, b, c - a, d - b, "win", -.5, .15)
    for x in np.arange(-2.5, 3) * 3.5:
        LV.pilaster(m, F, x, .55, 7.0, 14.6, .2)
        m.buds(F.at([x, 5.0], .1), (.26, .3, .16), STONE)
    m.ledge(F, -l / 2, l / 2, 6.6, .6, 0, .8)
    balustrade(m, F, -l / 2, l / 2, 6.7, .9, .55, 3.5)
    for y, t, o in ((14.9, .5, .5), (19.0, .3, .25), (22.6, .8, .8)):
        m.ledge(F, -l / 2 - .1, l / 2 + .1, y, t, 0, o)
    letters(m, F, "THEATRE DE LA GAITE", 0, 15.45, .5, .02, .08)
    m.block(F, -l / 2, l / 2, -1.5, .1, 0, 1.6)
    return whole


# --- Montmartre and the north -------------------------------------------------------------------------------------------------------------------------

def scallop(w, y0, shoulder, top, x=0.0, ears=.8):
    """A gable of plaster: shoulders that curl up into a round head."""
    a = np.linspace(0, np.pi, 11)
    r = w / 2 - ears
    head = [(x + r * np.cos(k), shoulder + .35 + (top - shoulder - .35) * np.sin(k)) for k in a]
    return Polygon([(x - w / 2, y0), (x + w / 2, y0), (x + w / 2, shoulder), (x + w / 2 - ears * .5, shoulder + .5), *head, (x - w / 2 + ears * .5, shoulder + .5), (x - w / 2, shoulder)]).buffer(0)


def elysee_montmartre(m, plans, site):
    """The dance hall of the cancan (1807); its plaster front of 1897, with a dancer under the round head of the gable. Beside it stands an ordinary white house."""
    whole = whole_of(plans, .5).intersection(box(-60, -30, .05, 30))                # the small plans are its canopies
    house = whole.intersection(box(-13.5, -10.6, 1, 5.4))
    left = whole.intersection(box(-13.5, -17, 1, -10.6))
    white = dict(pitch=3.0, rows=[dict(y=.3, high=3.0, wide=2.3, fill="shop", frame=0), *(dict(y=y, high=1.9, wide=1.1, rail=1) for y in (4.6, 7.7, 10.8))], ledges=[(3.9, .3, .3), (13.4, .4, .4)], finish=PAINT, trim=PAINT)
    low = dict(white, rows=white["rows"][:3], ledges=[(3.9, .3, .3), (9.8, .4, .4)])
    street = dict(pitch=6.4, rows=[dict(y=.3, high=2.8, wide=3.6, fill="shop", frame=0), dict(y=5.2, high=2.2, wide=2.2, fill="cross", frame=.2)], ledges=[(4.1, .25, .5), (9.2, .35, .3)], finish=PAINT, trim=PAINT)
    hall = whole.intersection(box(-50, -30, -18, 8)).difference(house)
    block(m, whole, site, lambda p, n, l: None if n[0] > .4 and p[0] > -4 else street, 9.4, FLAT, [(house, 13.8, mansard(13.8, 1.6, 1.2, .8, 6), white), (left, 10.2, FLAT, low), (hall, 13.4, hip(13.4, 17.4, 12), PLAIN)], court=None)
    F, l = between((0, 5.4), (0, 16.1))
    c = (-2.55, 2.75)
    tall = scallop(5.4, -1.5, 11.2, 15.4, c[0], 1.0)
    small = scallop(5.2, -1.5, 9.2, 11.4, c[1], .7)
    arches = [round_top(3.3, 4.4, c[0], 5.2, 9), round_top(3.6, 4.0, c[1], 5.0, 9)]
    way = box(c[0] - 2.0, -1.6, c[0] + 2.0, 3.6)
    shop = box(c[1] - 2.3, -1.6, c[1] + 2.4, 3.6)
    wall = tall.union(small).buffer(.02).difference(shapely.union_all([*arches, way, shop]))
    m.relief(F, wall, -.6, 0, PAINT, back=True)
    for q, x in zip(arches, c):
        a, b, cc, d = q.bounds
        w = [box(x - 1.35, b + .1, x - .1, b + 2.0), box(x + .1, b + .1, x + 1.35, b + 2.0)]
        m.relief(F, q.difference(shapely.union_all(w)), -.4, -.3, PAINT)
        for e in w:
            FR.filling(m, F, e, e.centroid.x, b + .1, 1.25, 1.9, "win", -.4, .1)
        m.relief(F, q.buffer(.32).difference(q).intersection(box(-9, b + 1.6, 9, 20)), 0, .18, PAINT)
        m.buds(F.at([[x - .8, b + 2.9], [x, b + 3.2], [x + .8, b + 2.9]], -.25), (.42, .3, .14), PAINT)
    for shape in (tall, small):                                            # the raised edge of both heads
        m.relief(F, shape.difference(shape.buffer(-.3)).intersection(box(-9, 8.6, 9, 20)), 0, .22, PAINT)
    figure(m, F, c[0], 10.7, .25, 3.4, "gown_raise", PAINT, luck=2)
    m.buds(F.at([[c[0] - 1.0, 11.4], [c[0] + 1.0, 11.4], [c[0] - 1.1, 12.6], [c[0] + 1.1, 12.6]], .1), (.4, .5, .2), PAINT)
    m.relief(F, way, -1.0, -.95, DARK, sides=False)
    doors(m, F.moved(z=-1.0), c[0] - 1.7, c[0] + 1.7, 2, 3.0, .15, IRON)
    m.relief(F, shop, -.7, -.6, SMOKE)
    canopy(m, box(.03, 5.5, 2.6, 16.0), 4.1, .25, IRON, PANE)
    letters(m, F, "ELYSEE MONTMARTRE", 0, 4.45, .55, 2.3, .08, .16, NEON, back=True)
    # the cut corner
    G, l = between((0, 16.1), (-2.0, 18.6))
    m.relief(G, box(-l / 2, -1.5, l / 2, 9.4).difference(box(-.8, 5.2, .8, 7.6)), -.4, 0, PAINT, back=True)
    FR.filling(m, G, box(-.8, 5.2, .8, 7.6), 0, 5.2, 1.6, 2.4, "cross", -.1, .2)
    m.relief(G, box(-1.1, .1, 1.1, 3.4), 0, .05, SMOKE)
    m.ledge(G, -l / 2, l / 2, 9.4, .35, 0, .3, PAINT)
    return whole


def trianon(m, plans, site):
    """1894: a pale front of three storeys with a terrace, before a hall for a thousand."""
    whole = whole_of(plans, .5)
    kind = dict(pitch=3.8, rows=[dict(y=.3, high=3.3, wide=2.8, fill="shop", frame=0), dict(y=5.0, high=2.6, wide=1.5, top="arch", fill="fine", crown="key"), dict(y=8.6, high=1.7, wide=1.2)], ledges=[(4.2, .35, .35), (8.0, .22, .16), (11.0, .5, .5)], finish=CREAM, trim=PAINT)
    mid = dict(bays=3, rows=[dict(y=.2, high=3.4, wide=2.6, fill="door", frame=0), dict(y=5.0, high=4.4, wide=2.1, top="arch", fill="fine", crown="mask", rail=2, out=.9)], order=[(4.6, 10.8, .6, .35, "round")], ledges=[(4.2, .35, .6), (11.2, .5, .5), (12.8, .5, .5)], finish=CREAM, trim=PAINT)
    head = whole.intersection(box(-13.4, -20, 1, 20))
    centre = box(-13.4, -7.4, .02, 5.4)
    block(m, whole, site, PLAIN, 16.4, hip(16.4, 21.6, 14), [(centre, 13.2, FLAT, lambda p, n, l: mid if n[0] > .8 else PLAIN), (head.difference(centre), 11.4, [(.4, 11.7), (6, 13.4)], kind)], court=None)
    F, l = between((.02, -7.4), (.02, 5.4))
    pediment(m, F, 0, 13.2, 3.4, 1.3, .1, .8)
    letters(m, F, "TRIANON", 0, 11.45, .8, .45, .1, .16, NEON, back=True)
    canopy(m, box(.03, -7.0, 2.4, 5.0), 3.7, .3, IRON, GLOW)
    return whole


def cigale(m, plans, site):
    """1887, the music hall of Mistinguett; a cinema in 1984."""
    whole = whole_of(plans, .5)
    kind = dict(pitch=3.5, rows=[dict(y=.3, high=3.2, wide=2.7, fill="shop", frame=0), dict(y=5.2, high=2.4, wide=1.4, crown="flat"), dict(y=8.6, high=1.8, wide=1.4)], ledges=[(4.2, .35, .3), (11.4, .5, .5)], finish=CREAM, trim=PAINT)
    face = box(-9.8, -14.1, .02, 7.2).intersection(whole.buffer(.05))
    house = whole.intersection(box(-9.8, 7.2, 1, 20))
    block(m, whole, site, PLAIN, 11.4, hip(11.4, 15.4, 10), [(house, 16.0, FLAT, immeuble((4.4, 7.3, 10.2, 13.0), 16.0, pitch=3.3, rails=(0, 3), wide=1.1)), (face, 12.0, FLAT, lambda p, n, l: None if n[0] > .8 else PLAIN)], court=None)
    F, l = between((.02, -14.1), (.02, 7.2))
    wins = [box(x - .6, 6.0, x + .6, 9.4) for x in np.linspace(-6.6, 6.6, 7)]
    way = box(-8.4, -1.6, 8.4, 3.8)
    arch = FR.segment(13.0, 14.6, 1.6, 0, 0)
    m.relief(F, box(-l / 2, -1.5, l / 2, 12.0).union(box(-6.5, 11, 6.5, 13.0)).union(arch.intersection(box(-7, 11, 7, 20))).difference(shapely.union_all([*wins, way])), -.6, 0, CREAM, back=True)
    for q in wins:
        FR.filling(m, F, q, q.centroid.x, 6.0, 1.2, 3.4, "iron", -.4, .15)
    for x in (-7.8, 7.8):
        m.relief(F, box(x - .5, 4.8, x + .5, 11.4), 0, .25, PAINT)
        FR.crown(m, F, "wreath", x, 10.4, 1.4, .25, PAINT)
    m.ledge(F, -l / 2, l / 2, 11.6, .4, 0, .4, PAINT)
    letters(m, F, "LA CIGALE", 0, 12.3, 1.1, .1, .12, .16, NEON)
    m.relief(F, way, -1.6, -1.5, DARK, sides=False)
    doors(m, F.moved(z=-1.6), -6.6, 6.6, 5, 3.0, .2, IRON)
    posters(m, F, (-9.4, 9.4), 1.0, 1.3, 2.0)
    canopy(m, box(.03, -12.6, 2.6, 5.7), 3.8, .7, SCARLET, GLOW)
    return whole


def bataclan(m, plans, site):
    """1864: a Chinese pagoda for coffee and concerts. It lost its great roof in 1950; the paint is bright here, as it was made and as it is again."""
    whole = whole_of(plans, .5)
    red, gold, cream = SCARLET, MIMOSA, CREAM
    block(m, whole, site, PLAIN, 10.6, hip(10.6, 13.4, 13), [(whole.intersection(box(-1.5, -20, 1, 20)), 10.6, FLAT, lambda p, n, l: None if n[0] > .8 else PLAIN)], court=None)
    F, l = between((.02, -13.4), (.02, 13.5))
    xs = np.linspace(-10.2, 10.2, 5)
    tall = [round_top(2.5, 3.9, x, 6.1, 9) for x in xs]
    slim = [round_top(.8, 2.6, x, 6.6, 6) for x in (xs[:-1] + xs[1:]) / 2]
    gate, cafe = round_top(2.7, 3.9, -10.6, -.1, 9), box(-7.6, -1.6, 12.4, 3.7)
    m.relief(F, box(-l / 2, -1.5, l / 2, 5.4).difference(gate.union(cafe)), -.5, 0, STONE, back=True)
    m.relief(F, box(-l / 2, 5.4, l / 2, 11.2).difference(shapely.union_all([*tall, *slim])), -.5, 0, gold, back=True)
    for q in tall:
        a, b, c, d = q.bounds
        FR.filling(m, F, q, (a + c) / 2, b, c - a, d - b, "iron", -.4, .15, red)
        m.relief(F, q.buffer(.24).difference(q), 0, .12, red)
        m.relief(F, q.buffer(.5).difference(q.buffer(.3)).intersection(box(-20, 5.4, 20, 20)), 0, .07, VERDURE)
        m.buds(F.at([(a + c) / 2, 10.55], .1), (.3, .25, .14), GILT)
    for q in slim:
        a, b, c, d = q.bounds
        FR.filling(m, F, q, (a + c) / 2, b, c - a, d - b, "iron", -.3, .12, red)
        for x in (a - .32, c + .32):
            m.relief(F, box(x - .16, 5.8, x + .16, 10.6), 0, .16, red)
    m.ledge(F, -l / 2 - .1, l / 2 + .1, 5.7, .35, 0, .3, red)
    m.ledge(F, -l / 2 - .3, l / 2 + .3, 11.4, .55, 0, .6, red)
    for x in (-l / 2 + .5, l / 2 - .5):
        m.relief(F, box(x - .5, 5.7, x + .5, 12.0), -.4, .3, red, back=True)
        m.buds(F.at([x, 12.3], 0), (.34, .4, .34), GILT)
    FR.filling(m, F, gate, -10.6, -.1, 2.7, 3.9, "gate", -.35, .1)
    m.relief(F, gate.buffer(.25).difference(gate).intersection(box(-20, 0, 20, 9)), 0, .1, red)
    # the cafe under its blind
    m.relief(F, cafe, -.6, -.55, SMOKE, sides=False)
    for x in np.linspace(-7.6, 12.4, 9):
        m.block(F, x - .07, x + .07, -1, 3.7, -.6, -.3, WOOD)
    v = F.at(arr((-7.4, 4.5), (12.2, 4.5), (12.2, 3.1), (-7.4, 3.1)), arr(.02, .02, 2.6, 2.6))
    nrm = np.cross(v[1] - v[0], v[3] - v[0]); nrm /= np.linalg.norm(nrm); nrm *= np.sign(nrm[2])
    m.quads([v[::-1] if nrm @ np.cross(v[1] - v[0], v[2] - v[0]) < 0 else v], [nrm], VERDURE)
    m.quads([v if nrm @ np.cross(v[1] - v[0], v[2] - v[0]) < 0 else v[::-1]], [-nrm], VERDURE)
    m.block(F, -7.4, 12.2, 2.75, 3.1, 2.55, 2.62, VERDURE)
    letters(m, F, "BATACLAN", 2.4, 2.8, .26, 2.63, .02, .16, MIMOSA)
    # two pale storeys set back, with their curved eaves, and the square head
    lower = Polygon([(-1.6, -10.4), (-1.6, 9.0), (-11.6, 9.0), (-11.6, -10.4)])
    upper = Polygon([(-3.6, -5.4), (-3.6, 4.0), (-10, 4.0), (-10, -5.4)])
    a = dict(bays=5, rows=[dict(y=12.8, high=1.9, wide=1.9, fill="cross", frame=.14, only=[0, 1, 3, 4])], finish=cream, trim=red)
    b = dict(bays=3, rows=[dict(y=19.0, high=1.9, wide=1.2, fill="win", frame=.2)], finish=cream, trim=red, ledges=[(21.6, .3, .4)])
    shell(m, [(lower, 16.4, None, FR.walls(m, lambda p, n, l: a if n[0] > .8 else dict(PLAIN, finish=cream), low=10.6)), (upper, 21.8, FLAT, FR.walls(m, lambda p, n, l: b if n[0] > .8 else dict(PLAIN, finish=cream), low=16.0))])
    steep(m, lower, 16.2, 19.0, 4.2, 0, SLATE, bulge=((0, 0), (.4, .14), (.75, .48), (1, 1)), over=1.0)
    G, l = between((-1.6, -10.4), (-1.6, 9.0))
    m.relief(G, disc(0, 14.0, 1.75, 8), 0, .1, SCARLET)
    m.relief(G, box(-.75, 13.2, .75, 14.9), .1, .14, GLASS, sides=False)
    m.relief(G, disc(0, 14.0, 1.75, 8).difference(disc(0, 14.0, 1.45, 8)), .1, .2, GILT)
    m.relief(G, box(-9.7, 11.0, 9.7, 11.4).union(box(-9.7, 15.6, 9.7, 15.9)), 0, .1, MIMOSA)
    q = FR.segment(3.6, 2.2, .9, 0, 16.4)
    m.relief(G, q, -1.6, .55, cream, back=True)
    m.relief(G, disc(0, 17.4, .55, 6), .55, .62, DARK)
    return whole


def atelier(m, plans, site):
    """1822, Dullin's from 1922 on. The gable looks to the square (-v)."""
    whole = whole_of(plans, .4)
    kind = dict(pitch=5.4, rows=[dict(y=1.2, high=2.6, wide=1.5), dict(y=6.4, high=2.4, wide=1.4)], ledges=[(5.2, .2, .15), (10.6, .4, .4)], order=[(5.4, 10.4, .5, .12, "flat")], finish=CREAM, trim=PAINT)
    block(m, whole, site, lambda p, n, l: None if n[1] < -.8 else kind, 10.9, hip(10.9, 14.2, 8), (), court=None)
    F, l = between((-15.9, -8.2), (.1, -8.2))
    wide = [round_top(2.5, 4.1, x, 5.7, 9) for x in (-3.0, 0, 3.0)]
    side = [box(x - .6, 6.4, x + .6, 8.9) for x in (-6.4, 6.4)]
    m.relief(F, Polygon([(-l / 2, -1.5), (l / 2, -1.5), (l / 2, 10.9), (0, 14.0), (-l / 2, 10.9)]).difference(shapely.union_all([*wide, *side])), -.5, 0, CREAM, back=True)
    for q in (*wide, *side):
        a, b, c, d = q.bounds
        FR.filling(m, F, q, (a + c) / 2, b, c - a, d - b, "fine", -.4, .15)
    for q in wide:
        m.buds(F.at([q.centroid.x, 10.15], .08), (.36, .34, .16), PAINT)
        m.relief(F, q.buffer(.2).difference(q).intersection(box(-9, 7, 9, 12)), 0, .1, PAINT)
    pediment(m, F, 0, 11.0, l / 2 + .2, 3.0, .15, .8)
    m.buds(F.at([0, 12.0], .1), (.9, .55, .15), PAINT)
    # the porch: three arches with a terrace on them
    P = F.moved(z=1.75)
    low = [round_top(1.9, 3.4, x, .05, 8) for x in (-2.4, 0, 2.4)]
    m.relief(P, box(-3.7, -1.5, 3.7, 4.6).difference(shapely.union_all(low)), -1.75, 0, CREAM)
    for q in low:
        FR.filling(m, P, q, q.centroid.x, .05, 1.9, 3.4, "door", -.5, .1)
    slab(m, Polygon(P.at(arr((-3.7, 0), (3.7, 0), (3.7, 0), (-3.7, 0)), arr(0, 0, -1.75, -1.75))[:, :2]).buffer(0), 4.6)
    m.ledge(P, -3.8, 3.8, 4.6, .3, 0, .25, PAINT)
    FR.railing(m, P, -3.6, 3.6, 4.6, .9, -.3, .2, slab=False)
    posters(m, F, (-5.6, 5.6), 1.0, 1.0, 1.7)
    letters(m, P, "THEATRE DE L'ATELIER", 0, 4.0, .34, .02, .05, finish=IRON)
    return whole.union(Polygon(F.at(arr((-3.7, 0), (3.7, 0), (3.7, 0), (-3.7, 0)), arr(0, 0, 1.75, 1.75))[:, :2]).buffer(0))


def bouffes(m, plans, site):
    """1876: a house of flats like any other, with a round theatre in its court. Peter Brook found it in 1974, burnt out."""
    whole = whole_of(plans, .4)
    flats = immeuble((4.7, 8.0, 11.2, 14.3), 17.4, pitch=3.25, rails=(1, 3), each=(0, 2), crowns=(1,), rough=[(4.5, 7.6, .6)], dormers=dict(kind="stone", y=.5, wide=1.1, high=1.7, z=-.2, every=1, inner=True))
    c = (-22.5, .5)
    drum = Point(*c).buffer(9.8, quad_segs=6).intersection(whole)
    rear = whole.intersection(Polygon([(-15, -6), (-15, 25), (-40, 25), (-40, -9.5), (-24, -9.5)])).difference(drum)
    block(m, whole, site, flats, 18.0, mansard(18.0, 3.6, 1.4, 1.0, 5), [(drum, 16.6, None, PLAIN), (rear, 16.4, FLAT, dict(COURT))], court=dict(COURT, rows=COURT["rows"][:4]))
    m.lathe((*c, 0), [(10.0, 16.6), (10.0, 17.0), (4.6, 19.0), (4.6, 21.0), (5.0, 21.2), (0, 23.4)], 24, LEAD)
    F, l = between((-18.8, -24.8), (0, -9.9))
    m.relief(F, box(-3.0, -.2, 3.0, 4.0), .0, .25, SCARLET)
    doors(m, F, -2.4, 2.4, 3, 2.8, .36, WOOD)
    letters(m, F, "BOUFFES DU NORD", 0, 3.25, .46, .26, .05, finish=CREAM)
    chimneys(m, [(-4, 0, (1, 0), 2.4), (-22, -19, (1, 1), 2.4), (-32, -16, (0, 1), 2.4)], 20, 25.4)
    return whole


def palroyal(m, plans, site):
    """The Théâtre du Palais-Royal (1784, Victor Louis); iron galleries of 1880 climb its front, to get out by in a fire. v = 6..8 is the Rue de Montpensier's side."""
    whole = whole_of(plans, .4)
    kind = dict(pitch=3.4, rows=[dict(y=.2, high=3.6, wide=1.9, top="arch", fill="door"), dict(y=5.0, high=2.4, wide=1.3), dict(y=8.4, high=2.4, wide=1.3), dict(y=11.8, high=2.2, wide=1.3)], ledges=[(4.4, .3, .2), (14.9, .5, .5)], finish=CREAM, trim=PAINT)
    block(m, whole, site, kind, 15.6, mansard(15.6, 3.0, 1.4, 1.2, 6), (), court=None)
    for a, b in (((-2.9, 7.7), (-22.0, 7.35)), ((0, -5.8), (0, 5.8))):
        F, l = between(a, b)
        for y in (4.55, 8.0, 11.4):
            FR.railing(m, F, -l / 2 + .2, l / 2 - .2, y, .95, .0, 1.1, slab=False)
            m.block(F, -l / 2 + .2, l / 2 - .2, y - .1, y, 0, 1.12, IRON)
        k = max(2, int(l / 3.8))
        for x in np.linspace(-l / 2 + .3, l / 2 - .3, k + 1):
            m.lathe(F.at([x, 0], 1.05), [(.12, 0), (.12, .5), (.06, .6), (.05, 13.6), (.12, 13.8), (0, 13.9)], 6, IRON)
        m.block(F, -l / 2 + .1, l / 2 - .1, 13.7, 13.85, 0, 1.2, PANE)
        letters(m, F, "THEATRE DU PALAIS ROYAL" if l > 14 else "PALAIS ROYAL", 0, 7.35, .4, 1.14, .05, .16, GILT, back=True)
    chimneys(m, [(-10, 0, (0, 1), 2.4), (-24, 0, (0, 1), 2.4)], 18, 22.6)
    return whole


def mogador(m, plans, site):
    """1913: an English music hall behind a front in the taste of Louis XVI."""
    whole = whole_of(plans, .5)
    face = whole.intersection(box(-6.5, -9.2, 3, 9.2))
    hall = whole.intersection(box(-56, -9, -31, 40))
    block(m, whole, site, dict(COURT), 15.6, FLAT, [(face, 16.6, FLAT, lambda p, n, l: None if n[0] > .8 else PLAIN), (hall, 18.0, hip(18.0, 21.6, 12), dict(COURT))], court=COURT)
    F, l = between((-.95, -8.8), (1.05, 8.8))
    way = box(-6.6, -1.6, 6.6, 3.7)
    big = [round_top(1.8, 3.4, x, 5.4, 8) for x in (-6.0, 6.0)] + [box(x - .8, 5.2, x + .8, 8.2) for x in (-2.6, 0, 2.6)]
    up = [box(x - .6, 10.0, x + .6, 11.6) for x in (-6.0, -2.6, 0, 2.6, 6.0)]
    m.relief(F, box(-l / 2, -1.5, l / 2, 16.6).difference(shapely.union_all([way, *big, *up])), -.6, 0, back=True)
    for q in (*big, *up):
        a, b, c, d = q.bounds
        FR.filling(m, F, q, (a + c) / 2, b, c - a, d - b, "fine", -.45, .15)
    for x in (-4.3, -1.3, 1.3, 4.3):
        column(m, F.at([x, 4.8], .35), .3, 7.4)
    m.block(F, -4.9, 4.9, 12.2, 13.0, 0, .75)
    m.ledge(F, -l / 2, l / 2, 4.4, .4, 0, .75)
    balustrade(m, F, -4.7, 4.7, 13.0, .8, .5, 3.0)
    for y, t, o in ((13.0, .4, .4), (16.6, .7, .7)):
        m.ledge(F, -l / 2 - .1, l / 2 + .1, y, t, 0, o)
    trophy(m, F, 0, 13.0, .15, 1.8)
    m.relief(F, way, -1.6, -1.5, DARK, sides=False)
    doors(m, F.moved(z=-1.6), -6.0, 6.0, 5, 2.9, .2, WOOD)
    canopy(m, Polygon(F.at(arr((-7.4, 0), (7.4, 0), (7.4, 0), (-7.4, 0)), arr(.02, .02, 2.6, 2.6))[:, :2]).buffer(0), 3.7, .6, IRON, GLOW)
    letters(m, F, "MOGADOR", 0, 3.75, .46, 2.52, .06, .16, NEON)
    for e in (1, -1):
        P = Frame(F.at([-7.9, 0], .95), F.r * e)
        m.relief(P, box(-.75, 5.2, .75, 13.6), 0, .16, IRON)
        letters(m, P, "MOGADOR", 0, 12.4, .8, .16, .08, .17, NEON, down=True)
    return whole


def casino(m, plans, site):
    """The Casino de Paris: its front of 1922 swings up over a great window like a sun."""
    whole = whole_of(plans, .5)
    face = whole.intersection(box(-5.0, -15, 1, 15))
    block(m, whole, site, PLAIN, 11.6, hip(11.6, 15.6, 14), [(face, 11.8, FLAT, lambda p, n, l: None if n[0] > .8 else PLAIN)], court=None)
    F, l = between((.05, -14.3), (.05, 14.3))
    c = 3.4                                                                     # the sun's place, a little to the right
    x = np.linspace(-l / 2, l / 2, 41)
    crest = 12.4 + 5.0 * np.exp(-((x - c) / 6.6) ** 2)
    wall = Polygon([(-l / 2, -1.5), (l / 2, -1.5), *zip(x[::-1], crest[::-1])])
    sun = round_top(10.4, 6.4, c, 5.0, 16)
    small = [round_top(2.9, 4.0, -6.6, 5.0, 9), box(-13.2, 5.6, -11.6, 7.8), box(-13.2, 9.2, -11.6, 11.2), box(11.4, 5.6, 13.0, 7.8)]
    slots = [box(-11.0 + k * 1.02, 9.9 + k * .32, -10.4 + k * 1.02, 11.5 + k * .42) for k in range(8)]
    way = box(-10.4, -1.6, 12.2, 3.9)
    m.relief(F, wall.difference(shapely.union_all([sun, *small, *slots, way])), -.7, 0, CREAM, back=True)
    m.relief(F, wall.difference(wall.buffer(-.35)).intersection(box(-20, 11.0, 20, 30)), 0, .3, CREAM)
    m.relief(F, sun, -.6, -.55, SMOKE, sides=False)
    for k in np.linspace(0, np.pi, 11)[1:-1]:                                    # its rays
        d = arr(np.cos(k), np.sin(k))
        p, q = arr(c, 5.0) + d * 1.2, arr(c, 5.0) + d * 7
        m.relief(F, shapely.LineString([p, q]).buffer(.06).intersection(sun), -.55, -.42, GILT)
    for r in (1.2, 2.6, 4.0):
        m.relief(F, disc(c, 5.0 + 1.0, r + .06, 10).difference(disc(c, 6.0, r - .06, 10)).intersection(sun), -.55, -.42, GILT)
    m.relief(F, sun.buffer(1.7).difference(sun.buffer(.25)).intersection(box(-20, 5.0, 20, 20)), 0, .12, CREAM)
    m.relief(F, sun.buffer(.25).difference(sun).intersection(box(-20, 5.0, 20, 20)), 0, .25, GILT)
    text = "CASINO DE PARIS"
    for i, t in enumerate(text):
        k = np.pi * (1 - (i + .5) / len(text)) * .92 + .04 * np.pi
        if t != " ":
            start = len(m.p)
            q = shapely.union_all([shapely.LineString([((int(s[j]) - 2) * .15, (int(s[j + 1]) - 3) * .15) for j in range(0, len(s), 2)]).buffer(.075, quad_segs=2) for s in FR.STROKES[t].split()])
            q = shapely.affinity.translate(shapely.affinity.rotate(q, np.degrees(k) - 90, origin=(0, 0)), c + 6.2 * np.cos(k), 6.2 + 6.2 * np.sin(k))
            m.relief(F, q, .12, .2, SCARLET)
    for q in (*small, *slots):
        a, b, cc, d = q.bounds
        FR.filling(m, F, q, (a + cc) / 2, b, cc - a, d - b, "iron", -.4, .12, SCARLET if q in small else IRON)
    m.relief(F, way, -2.2, -2.1, DARK, sides=False)
    doors(m, F.moved(z=-2.2), -8.4, 10.4, 7, 2.9, .2, IRON)
    for a in (-10.4, -3.2, 5.0, 12.2):
        m.block(F, a - .35, a + .35, -1.5, 3.9, -2.2, .05, CREAM)
    canopy(m, box(.06, -13.5, 3.0, 13.6), 3.9, .9, SCARLET, GLOW)
    letters(m, F, "CASINO DE PARIS", .8, 4.05, .6, 2.96, .06, .16, NEON)
    return whole


def athenee(m, plans, site):
    """1896: the theatre's iron bow window between ordinary houses. Jouvet played here from 1934 to 1951."""
    whole = whole_of(plans, .4)
    flats = immeuble((4.8, 8.2, 11.5, 14.7), 17.8, pitch=3.2, rails=(1, 3), each=(0, 2), crowns=(1, 2), rough=[(4.6, 7.8, .6)], dormers=dict(kind="stone", y=.5, wide=1.2, high=1.8, z=-.2, every=1, inner=True))
    v0, v1 = 3.4, 12.6
    face = whole.intersection(box(-6, v0, 1, v1))
    block(m, whole, site, flats, 18.4, mansard(18.4, 4.2, 1.5, 1.2, 5.5), [(face, 20.2, mansard(20.2, 4.4, 1.6, 1.0, 5), lambda p, n, l: None if n[0] > .8 else PLAIN)], court=COURT)
    F, l = between((-.05, v0), (-.05, v1))
    low = [round_top(2.3, 3.9, x, .05, 8) for x in (-3.0, 0, 3.0)]
    bow = round_top(6.6, 9.0, 0, 6.6, 12)
    top = [box(x - .55, 17.0, x + .55, 19.0) for x in (-3.0, -1.0, 1.0, 3.0)]
    m.relief(F, box(-l / 2, -1.5, l / 2, 20.2).difference(shapely.union_all([*low, bow, *top])), -.6, 0, back=True)
    for q in low:
        FR.filling(m, F, q, q.centroid.x, .05, 2.3, 3.9, "door", -.5, .1)
        m.buds(F.at([q.centroid.x + 1.5, 3.7], .1), (.3, .32, .16), STONE)
    for q in top:
        FR.filling(m, F, q, q.centroid.x, 17.0, 1.1, 2.0, "win", -.4, .15)
    # the bow of glass and iron
    a = np.linspace(0, np.pi, 9)
    p = np.column_stack([-3.3 * np.cos(a), 1.5 * np.sin(a)])
    for (x0, z0), (x1, z1) in zip(p[:-1], p[1:]):
        q0, q1 = F.at([x0, 0], z0), F.at([x1, 0], z1)
        G, w = between(q0[:2], q1[:2])
        h = 12.0
        m.relief(G, box(-w / 2, 6.6, w / 2, h), -.05, 0, GLASS, sides=False)
        grid = [box(-w / 2, 6.6, -w / 2 + .1, h), box(w / 2 - .1, 6.6, w / 2, h), box(-.03, 6.6, .03, h), *(box(-w / 2, y, w / 2, y + .1) for y in (6.6, 7.7, 9.2, 10.7, h - .12))]
        m.relief(G, shapely.union_all(grid), 0, .08, GILT)
        m.quads([arr(F.at([x0, h], 0), F.at([x1, h], 0), (*q1[:2], h), (*q0[:2], h))], [arr(0, 0, 1)], LEAD)
    m.relief(F, bow, -.5, -.45, DARK, sides=False)
    fan = bow.intersection(box(-5, 12.0, 5, 20))                            # the arch over it: rings and spokes
    m.relief(F, fan, -.3, -.25, GLASS, sides=False)
    ribs = [disc(0, 12.3, r, 12).difference(disc(0, 12.3, r - .1, 12)) for r in (1.0, 2.1)] + [bow.difference(bow.buffer(-.16))]
    ribs += [shapely.affinity.rotate(box(.9, 12.25, 4.6, 12.35), a, origin=(0, 12.3)) for a in (30, 60, 90, 120, 150)] + [box(-4, 12.0, 4, 12.15)]
    m.relief(F, shapely.union_all(ribs).intersection(fan), -.25, -.12, GILT)
    m.relief(F, bow.buffer(.3).difference(bow), 0, .2)
    m.buds(F.at([0, 15.95], .2), (.5, .5, .3), STONE)
    m.ledge(F, -l / 2, l / 2, 5.6, .4, 0, .5)
    m.block(F, -4.0, 4.0, 6.2, 6.5, 0, 1.9)
    FR.railing(m, F, -4.0, 4.0, 6.5, .95, 0, 1.9, slab=False)
    canopy(m, Polygon(F.at(arr((-4.2, 0), (4.2, 0), (4.2, 0), (-4.2, 0)), arr(.02, .02, 2.4, 2.4))[:, :2]).buffer(0), 4.7, .16, IRON, PANE)
    letters(m, F, "ATHENEE", 0, 4.9, .5, 2.3, .06, .16, GILT, back=True)
    m.ledge(F, -l / 2 - .1, l / 2 + .1, 20.2, .6, 0, .7)
    m.ledge(F, -l / 2, l / 2, 16.3, .3, 0, .3)
    chimneys(m, [(-4, -9, (1, 0), 2.4), (-4, 2.6, (1, 0), 2.4), (-22, -6, (1, 0), 2.4), (-20, 24, (1, 0), 2.4)], 21, 27.6)
    return whole


def pleyel(m, plans, site):
    """1927: a concert hall in a tower of offices. A flat front of stone with three tall bays of glass, set back in steps."""
    whole = whole_of(plans, .8)
    rows = [dict(y=y, high=2.0, wide=2.3, fill="iron", frame=.08) for y in (6.6, 10.0, 13.4, 16.8, 20.2)]
    kind = dict(pitch=3.7, rows=[dict(y=.3, high=4.2, wide=2.9, fill="shop", frame=0), *rows], ledges=[(5.4, .5, .5), (22.9, .6, .5)])
    head = whole.intersection(box(-3.4, -20, 1, 20))
    second = whole.intersection(box(-18, -14, -3.4, 20))
    hall = whole.intersection(box(-62, -20, -18, 40))
    step = dict(pitch=3.7, rows=[dict(y=y, high=2.0, wide=2.3, fill="iron", frame=.08) for y in (23.9, 27.4)], ledges=[(30.2, .5, .4)])
    block(m, whole, site, dict(COURT), 25.0, FLAT, [(head, 23.4, FLAT, lambda p, n, l: None if n[0] > .8 else kind), (second, 30.6, FLAT, step), (hall, 28.6, FLAT, dict(COURT))], court=COURT)
    F, l = between((0, -18.7), (0, 18.7))
    tall = [box(x - 1.75, 6.4, x + 1.75, 19.4) for x in (-4.3, 0, 4.3)]
    way = box(-6.6, -1.6, 6.6, 4.6)
    side = [box(x - 1.1, y, x + 1.1, y + 2.1) for x in (-16.4, -12.9, -9.4, 9.4, 12.9, 16.4) for y in (6.6, 10.0, 13.4, 16.8, 20.2)]
    shop = [box(x - 1.45, .3, x + 1.45, 4.2) for x in (-16.4, -12.9, -9.4, 9.4, 12.9, 16.4)]
    m.relief(F, box(-l / 2, -1.5, l / 2, 23.4).difference(shapely.union_all([*tall, way, *side, *shop])), -.7, 0, back=True)
    for q in (*side, *shop):
        a, b, c, d = q.bounds
        FR.filling(m, F, q, (a + c) / 2, b, c - a, d - b, "iron", -.4, .1)
    for q in tall:
        a, b, c, d = q.bounds
        m.relief(F, q, -.7, -.6, GLASS, sides=False)
        m.relief(F, shapely.union_all([box(x - .05, b, x + .05, d) for x in np.linspace(a, c, 5)] + [box(a, y - (.4 if k % 2 else .05), c, y + .05) for k, y in enumerate(np.arange(b + 1.7, d, 1.7))]), -.6, -.45, GILT)
        m.relief(F, q.buffer(.35, join_style="mitre").difference(q), 0, .18)
    m.ledge(F, -l / 2, l / 2, 5.4, .5, 0, .4)
    m.ledge(F, -l / 2 - .1, l / 2 + .1, 23.4, .5, 0, .5)
    letters(m, F, "PLEYEL", 0, 20.5, 1.5, .02, .14, .15, GILT)
    m.relief(F, way, -2.0, -1.9, DARK, sides=False)
    doors(m, F.moved(z=-2.0), -6.2, 6.2, 6, 3.2, .2, GILT)
    canopy(m, box(.02, -7.6, 3.0, 7.6), 4.6, .5, GILT, GLOW)
    return whole


# --- The pagoda ---------------------------------------------------------------------------------------------------------------------------------------

def pagode(m, plans, site):
    """1896: a ballroom in the shape of a Japanese temple, a present of the director of the Bon Marché to his wife; a cinema from 1931 on, with a garden before it."""
    whole = whole_of(plans, .3)
    body = box(-8.8, -20.4, -.2, 5.0)
    rest = shapely.union_all([g for g in shapely.get_parts(whole.difference(box(-8.8, -20.7, 3, 6))) if g.area > 15])
    c = -8.5
    red, dark = CLAY, WOOD
    top = 5.4

    def wall(a, b):
        F, l = between(a, b)
        n = max(2, int(round(l / 2.6)))
        xs = np.linspace(-l / 2, l / 2, n + 1)
        m.relief(F, box(-l / 2, -1.5, l / 2, top), -.3, 0, dark, back=True)
        m.block(F, -l / 2, l / 2, -1.5, .45, 0, .25)
        for x in xs:
            m.lathe(F.at([x, .45], .16), [(.2, 0), (.17, .1), (.16, top - 1.1), (.24, top - .95), (.24, top - .8), (0, top - .8)], 8, red)
        for p, q in zip(xs[:-1], xs[1:]):
            x, w = (p + q) / 2, (q - p) / 2 - .32
            m.relief(F, box(x - w, 1.5, x + w, 3.7), 0, .03, GLASS, sides=False)
            m.relief(F, shapely.union_all([box(x - w, y, x + w, y + .07) for y in (1.5, 2.2, 2.9, 3.63)] + [box(x + w * e - .035, 1.5, x + w * e + .035, 3.7) for e in (-.96, -.5, 0, .5, .96)]), .03, .08, red)
            m.relief(F, box(x - w, .6, x + w, 1.3), 0, .06, VERDURE)
            m.relief(F, box(x - w, 3.95, x + w, 4.5), 0, .06, GILT)
            m.buds(F.at([x, 4.75], .12), (.3, .18, .2), GILT)
        m.block(F, -l / 2 - .1, l / 2 + .1, 4.95, 5.25, -.1, .35, red)
    k = shapely.get_coordinates(shapely.geometry.polygon.orient(body, 1.0))
    for a, b in zip(k[:-1], k[1:]):
        wall(a, b)

    def tiled(shape, eave, high, inset, over, finish=SLATE):
        last = steep(m, shape, eave, high, inset, 0, finish, bulge=((0, 0), (.3, .1), (.55, .3), (.8, .62), (1, 1)), over=over)
        edge = shape.buffer(over, join_style="mitre")
        q = shapely.get_coordinates(shapely.geometry.polygon.orient(edge, 1.0))[:-1]
        slab(m, edge, eave - .12, red, up=False)
        mid = q.mean(0)
        for i in range(len(q)):
            F, l = between(q[i], q[(i + 1) % len(q)])
            m.relief(F, box(-l / 2, eave - .12, l / 2, eave + .1), -.1, .04, GILT)
            d = (q[i] - mid) / np.hypot(*(q[i] - mid))                              # the corners curl up
            for t in range(4):
                p = q[i] + d * (.1 + t * .16)
                m.buds(arr(*p, eave + .08 + .1 * t * t), (.13, .13, .13 + t * .03), GILT)
        return last
    last = tiled(body, top, 10.4, 3.9, 1.25)
    a, b = last.min(0), last.max(0)
    u = (a[0] + b[0]) / 2
    F, l = between((u + .25, a[1]), (u + .25, b[1]))                                 # the ridge with its fishes
    m.relief(F, box(-l / 2, 10.2, l / 2, 11.0), -.5, 0, SLATE, back=True)
    m.relief(F, box(-l / 2, 10.9, l / 2, 11.1), -.55, .05, GILT, back=True)
    for e in (-1, 1):
        x = e * (l / 2 - .2)
        m.relief(F, Polygon([(x - .35, 11.0), (x + .35, 11.0), (x + .2 * e + .15, 12.0), (x + .5 * e, 12.8), (x + .1 * e, 12.5), (x - .25 * e, 11.7)]).buffer(0), -.4, -.1, GILT, back=True)
    # the turret
    t = box(-6.5, c - 2.1, -2.3, c + 2.1)
    k = shapely.get_coordinates(shapely.geometry.polygon.orient(t, 1.0))
    for a, b in zip(k[:-1], k[1:]):
        G, l = between(a, b)
        m.relief(G, box(-l / 2, 8.0, l / 2, 12.6), -.2, 0, red, back=True)
        for x in (-1.05, 0, 1.05):
            m.relief(G, box(x - .4, 10.9, x + .4, 12.2), 0, .05, GLASS)
        m.relief(G, box(-l / 2, 10.5, l / 2, 10.7).union(box(-l / 2, 12.3, l / 2, 12.55)), 0, .15, GILT)
    tiled(t, 12.6, 15.0, 2.0, 1.1)
    m.lathe((-4.4, c, 14.9), [(.4, 0), (.4, .25), (.2, .35), (.34, .8), (.1, 1.2), (.16, 1.4), (.03, 2.2), (0, 2.2)], 8, GILT)
    # the porch under its bell-shaped gable
    F, l = between((1.5, c - 3.2), (1.5, c + 3.2))
    x = np.linspace(-3.9, 3.9, 25)
    y = 5.3 + 2.3 * np.exp(-(x / 1.75) ** 2) + .25 * (np.abs(x) / 3.9) ** 4
    up, down = np.column_stack([x, y]), np.column_stack([x, y - .42])
    m.relief(F, Polygon([*down, *up[::-1]]).buffer(0), -6.2, .7, SLATE, back=True)
    m.relief(F, Polygon([*(down - [0, .12]), *(up + [0, .1])[::-1]]).buffer(0), .7, .86, GILT, back=True)
    m.relief(F, Polygon([(-2.9, 4.9), (2.9, 4.9), *[(p, q) for p, q in down[::-1] if abs(p) < 2.9]]).buffer(0), -.2, .1, red)
    m.buds(F.at([[0, 6.3], [-.7, 5.7], [.7, 5.7]], .2), (.5, .4, .25), GILT)
    for q in (-3.0, 3.0):
        m.lathe(F.at([q, -.2], .1), [(.34, 0), (.34, .5), (.24, .7), (.22, 4.6), (.36, 4.8), (.36, 5.2), (0, 5.2)], 8, red)
        m.lathe(F.at([q * .55, -.2], -.6), [(.22, 0), (.2, 5.0), (0, 5.0)], 8, red)
    m.block(F, -3.3, 3.3, 4.6, 5.0, -1.6, .35, red)
    m.relief(F, round_top(2.4, 4.0, 0, .3, 9), -1.75, -1.6, dark, back=True)
    m.relief(F, round_top(1.9, 3.5, 0, .5, 9), -1.6, -1.55, GLASS, sides=False)
    m.relief(F, shapely.union_all([box(q - .04, .5, q + .04, 4.0) for q in (-.5, 0, .5)] + [box(-.95, q, .95, q + .07) for q in (1.4, 2.4, 3.2)]).intersection(round_top(1.9, 3.5, 0, .5, 9)), -1.55, -1.48, red)
    for k in range(3):
        m.block(F, -2.2, 2.2, -1.5, .3 - .15 * k, -1.7, .4 + .35 * k)
    # what lies behind: a plain house with a flat roof
    block(m, rest, site, dict(COURT, rows=COURT["rows"][:2]), 8.0, FLAT, (), court=None)
    return body.union(rest).union(box(-.5, c - 3.3, 1.3, c - 1.5)).union(box(-.5, c + 1.5, 1.3, c + 3.3))


#       place, direction of u, height of its ground, ids of the houses it replaces
PLACES = {
    "tce": (648882.8, 6863068.3, -52.8, 31.2, ("0000000245166341",)),
    "portemartin": (652820.8, 6863404.2, -103.2, 37.6, ("0000000245193848",)),
    "renaissance": (652788.4, 6863411.8, -103.1, 36.9, ("0000000245193716",)),
    "gymnase": (652235.3, 6863608.2, -96.5, 40.6, ("0000000245193997", "0000000245194000")),
    "varietes": (651746.4, 6863694.8, 75.4, 37.5, ("0000000245183408",)),
    "antoine": (652701.1, 6863589.7, 159.2, 35.3, ("0000000253249778",)),
    "marigny": (649681.4, 6863394.4, -26.2, 32.4, ("0000000245171643",)),
    "glace": (649477.0, 6863285.5, -26.3, 32.4, ("0000000245171635",)),
    "cardin": (650027.4, 6863267.8, 63.8, 32.23, ("0000000245171553",)),
    "gaite": (652582.4, 6863172.4, 69.2, 34.6, ("0000000245194859", "0000000245194858")),
    "elysee_montmartre": (651858.1, 6864970.7, -73.9, 67.5, ("0000000245179240", "0000000245191914", "0000000245191913")),
    "trianon": (651824.2, 6864961.0, -74.1, 67.1, ("0000000253248031",)),
    "cigale": (651613.6, 6864900.6, -74.0, 64.8, ("0000000245191872",)),
    "bataclan": (653848.4, 6862746.6, 47.0, 36.1, ("0000000245187119",)),
    "atelier": (651773.2, 6865015.9, -74.2, 74.65, ("0000000245179265", "0000000245179266", "0000000245179267")),
    "bouffes": (652978.9, 6865099.9, 94.3, 55.3, ("0000000245176393",)),
    "palroyal": (651415.9, 6863121.2, 69.7, 33.9, ("0000000245182421",)),
    "mogador": (650948.4, 6864135.7, 16.3, 33.4, ("0000000245200383",)),
    "casino": (650865.2, 6864469.3, -158.5, 40.45, ("0000000253248726",)),
    "athenee": (650796.0, 6863763.7, 172.2, 34.1, ("0000000245200049",)),
    "pleyel": (648732.2, 6864329.5, -125.0, 47.4, ("0000000253247050",)),
    "pagode": (649828.3, 6861503.2, 97.7, 36.3, ("0000000241926194",))}


def build(name, homes, survey, part=None):
    return HM.sited(PLACES[name], globals()[name], homes, survey, part)
