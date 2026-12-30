"""The fountains for bake.py. Their figures come from figures.py, basins, jets and pedestals from pedestals.py.

Places and sizes were measured on the aerial photo, in the survey and the laser scan. Local coordinates (m): u is the way the front looks, z up from the ground.
The basins of the parks that the city's register knows are drawn by `pools` in bake.py, unless a fountain here covers them.
The gilded figures of the Palmier and the Trocadéro are bright, the bronzes dark, as in 1984. Water runs by day and night.
"""
import math

import numpy as np
import shapely
import shapely.affinity
from shapely.geometry import Point, Polygon, box

import figures
import fronts as FR
import palaces as PA
import pedestals as PD
import towers as TW
from churches import GOLD, SLATE, column, pediment, round_top
from churches_west import TRAVERTINE as MARBLE
from louvre import BRONZE, PAINT
from monuments import ROSE, limb
from notre_dame import DARK, IRON, LEAD, STONE, UP, Frame, disc, wall
from monuments_centre import LEAF, MIMOSA
from monuments_sport import AZURE
from villette import STEEL
from monuments import SCARLET
from pedestals import CAST, FOUR, FRONT, SPRAY, WATER, alcove, basin, boards, bowl, circle, curtain, dolphin, ellipsoid, field, half, jet, lid, lion_head, moulded, panel, pedestal, plume, rim_of, rocks, slab, sphinx, \
    steps, turned, turtle, wing, words

LANTERN = 41                      # the glass of a street lamp
USES = (figures, PD, FR)
REACH = 1100.0


def arc_gable(m, F, x, y, w, rise, z, thick=.7, bar=.45, finish=STONE):
    """A round pediment: a segment with a thick edge."""
    s = FR.segment(w, rise + .02, rise, x, y, 12)
    m.relief(F, s, z - thick, z, finish, back=True)
    m.relief(F, s.difference(shapely.affinity.scale(s, 1 - 2.2 * bar / w, 1 - bar * 1.7 / rise, origin=(x, y))).union(box(x - w / 2, y, x + w / 2, y + bar * .6)), z, z + .35, finish)


def saint_michel(m, plans):
    """Davioud, 1860: the end of a house as a triumphal arch. The archangel stands over the devil, four virtues on columns of red marble, and two winged dragons spout."""
    F, W = FRONT, 7.7
    niche = round_top(4.9, 8.6, 0, 4.7, 10)
    wall(m, F, 0, box(-W, -1, W, 15.4), [niche], .9)
    alcove(m, F, 0, 4.7, 4.9, 8.6, 0.0, STONE, 16)
    m.relief(F, niche.buffer(.5).difference(niche).intersection(box(-4, 6.0, 4, 20)), 0, .22)
    for y in np.arange(5.4, 12.6, .62):                                                          # its rusticated courses
        for e in (-1, 1):
            m.block(F, *sorted((e * 2.52, e * 3.0)), y, y + .5, 0, .30)
    m.relief(F, Polygon([(-.35, 12.7), (.35, 12.7), (.5, 13.9), (-.5, 13.9)]), 0, .55)                 # the keystone with its shell
    ellipsoid(m, F.at([0, 13.2], .5), (.35, .35, .5), STONE)
    # The foot, and four columns on high pedestals.
    m.strip(F, -W - .15, W + .15, [(1.9, -1), (1.9, .6), (1.75, .7), (1.75, 3.3), (1.95, 3.5), (1.95, 3.8), (0, 3.85)])
    for e in (-1, 1):
        for x in (3.62, 6.72):
            m.block(F, e * x - .72, e * x + .72, 3.8, 5.0, 0, 1.75)
            m.ledge(F, e * x - .80, e * x + .80, 4.85, .25, 1.75, .12)
            column(m, F.at([e * x, 5.1], 1.05), .43, 8.2, ROSE)
            m.block(F, e * x - .55, e * x + .55, 5.1, 13.3, -.02, .28)
            m.block(F, e * x - .74, e * x + .74, 13.2, 15.4, 0, 1.75)
            m.ledge(F, e * x - .80, e * x + .80, 14.7, .75, 1.75, .45)
            m.ledge(F, e * x - .78, e * x + .78, 13.7, .18, 1.75, .12)
            m.block(F, e * x - .62, e * x + .62, 15.4, 16.1, .3, 1.7)
            figures.put(m, F, ("gown_rest", "gown_raise", "caryatid", "thinker")[(e > 0) * 2 + (x > 5)], e * x, 16.1, 1.0, 2.75, BRONZE, flip=e > 0)
            lion_head(m, F, e * x, 14.0, 1.75, .5, STONE)
        c = e * 5.17                                                                              # the medallion and the plate between them
        m.relief(F, disc(c, 10.4, .95, 8), 0, .12)
        ring = disc(c, 10.4, .78, 8)
        m.relief(F, ring, .12, .22, BRONZE)
        figures_head = F.moved(z=.22)
        PD.bust(m, figures_head, c, 9.9, .1, .95, ("coat_stand", "gown_rest")[e > 0], BRONZE)
        m.relief(F, box(c - .85, 5.8, c + .85, 7.6).difference(box(c - .75, 5.9, c + .75, 7.5)), 0, .1)
        m.relief(F, box(c - .75, 5.9, c + .75, 7.5), 0, .04, ROSE)
        m.buds(F.at([[c - .5, 11.9], [c, 11.7], [c + .5, 11.9]], .12), (.3, .16, .18))
        G = Frame((0, e * W, 0), (0, e, 0))                                                          # the ends of this front, 1.7 m deep
        m.block(G, -1.6 if e > 0 else -.0, .0 if e > 0 else 1.6, -1, 3.8, -.02, .0)
    m.ledge(F, -W - .1, W + .1, 13.2, .35, 0, .3)
    panel(m, F, 2.7, 13.75, 14.65, STONE, 4, deep=.2)
    for e in (-1, 1):
        panel(m, F.moved(e * 5.17), .72, 13.75, 14.65, STONE, 5 + e, deep=.18)
    m.ledge(F, -W - .2, W + .2, 14.75, .65, 0, .7)
    # The attic with its plate, scrolls beside it, and the round gable with the arms of the city.
    m.block(F, -W, W, 15.4, 16.3, -1.2, .55)
    m.block(F, -5.0, 5.0, 16.3, 21.2, -1.2, .35)
    for e in (-1, 1):
        s = FR.segment(3.0, 1.47, 1.45, e * 6.1, 18.4, 8)
        m.block(F, *sorted((e * 4.7, e * 7.5)), 16.3, 18.4, -1.2, .30)
        m.ledge(F, *sorted((e * 4.6, e * 7.6)), 18.2, .3, .3, .25)
        m.relief(F, s, -1.2, .45, back=True)
        m.relief(F, s.difference(shapely.affinity.scale(s, .74, .68, origin=(e * 6.1, 18.4))), .45, .7)
        m.relief(F, disc(e * 6.1, 18.75, .45, 6), .45, .6)
        for k, x in enumerate((3.75, 4.65)):                                                      # flat pillars
            m.block(F, e * x - .3, e * x + .3, 16.3, 20.6, .35, .55)
            m.block(F, e * x - .38, e * x + .38, 20.2, 20.6, .35, .65)
        limb(m, F.at([[e * 5.1, 20.6], [e * 5.5, 19.9], [e * 5.4, 19.2], [e * 5.0, 19.1]], .2), (.3, .35, .3, .2), STONE, 8)
    m.relief(F, box(-3.1, 17.0, 3.1, 20.1), .35, .47, MARBLE)
    m.relief(F, box(-3.35, 16.8, 3.35, 20.3).difference(box(-3.1, 17.0, 3.1, 20.1)), .35, .6)
    words(m, F.moved(z=.47), ("FONTAINE", "DE L ARCHANGE", "MDCCCLX"), 19.2, .42, finish=BRONZE, gap=1.75)
    m.ledge(F, -5.4, 5.4, 20.7, .7, .35, .6)
    arc_gable(m, F, 0, 21.4, 8.6, 2.9, .6, 1.6, .5)
    shield = Polygon([(-.95, 24.2), (.95, 24.2), (.85, 22.6), (.5, 22.0), (0, 21.7), (-.5, 22.0), (-.85, 22.6)])
    m.relief(F, shield, .7, 1.2)
    m.relief(F, Polygon([(-.6, 22.7), (.6, 22.7), (.4, 22.4), (-.4, 22.4)]).union(Polygon([(-.4, 22.8), (.3, 22.8), (0, 23.6)])), 1.2, 1.3)
    m.lathe(F.at([0, 24.2], .6), [(.75, 0), (.8, .5), (.95, .9), (.5, 1.0), (.2, 1.5), (0, 1.8)], 10, wide=(1, 1))
    for e in (-1, 1):                                                                            # eagles hold it
        ellipsoid(m, F.at([e * 1.7, 22.9], .9), (.38, .38, .75), STONE)
        ellipsoid(m, F.at([e * 1.45, 23.8], 1.05), (.2, .2, .26), STONE)
        wing(m, F, e * 1.9, 22.6, .85, 1.5, e, STONE, 30)
    # The rock, the devil, the archangel.
    rocks(m, [(1.0, 0, 3.8, 1.9, 1.5), (1.3, -.8, 3.6, 1.2, 1.3), (1.4, .9, 3.6, 1.2, 1.2), (.6, .2, 5.0, 1.25, 1.2), (2.0, 0, 3.4, 1.0, 1.0)], STONE, 3)
    figures.put(m, F, "river", .1, 5.75, 1.15, 3.1, BRONZE, turn=10, nod=14)
    figures.put(m, F, "archangel", -.1, 6.7, .75, 4.3, BRONZE)
    # The water runs down over five basins.
    for r, z, a in ((1.7, 3.35, 2.1), (2.6, 2.75, 2.4), (3.6, 2.1, 2.8), (4.7, 1.4, 3.2)):
        g = shapely.affinity.scale(half(r, 18, 1.0), a / r, 1.0, origin=(0, 0))
        g = shapely.affinity.translate(g, 1.7, 0)
        moulded(m, g, [(-.12, z - .75), (-.05, z - .2), (.10, z - .12), (.10, z - .02), (0, z), (-.12, z), (-.12, z - .06)], STONE, top=False)
        lid(m, PD.grown(g, -.12), z - .05, WATER)
        edge = rim_of(PD.grown(g, .13), 2.0)[2:-2:1]
        for i, (p, q) in enumerate(zip(edge[:-1], edge[1:])):
            d = q - p
            G = Frame((*((p + q) / 2), 0), (d[1] / np.hypot(*d), -d[0] / np.hypot(*d), 0))
            PD.falls(m, G, -np.hypot(*d) / 2, np.hypot(*d) / 2, z - .70, z - .02, 0, i, .8)
    pool = shapely.affinity.translate(shapely.affinity.scale(half(6.3, 26, 1.5), .78, 1.0, origin=(0, 0)), 1.5, 0)
    basin(m, pool, .42, .75, .5)
    for e in (-1, 1):                                                                             # the dragons on their blocks
        G = turned(e * 12, (3.4, e * 6.75))
        pedestal(m, slab(1.25, .8, 0, (3.4, e * 6.75)), 0, 1.7, STONE, .15, .4, .3)
        figures.put(m, G, "lion_sit", 0, 1.7, -.1, 2.1, BRONZE, flip=e > 0)
        for s in (-1, 1):
            wing(m, Frame(G.at([s * .32, 0], -.35), G.r * s), 0, 2.7, 0, 1.35, -s, BRONZE, 8)
        limb(m, G.at([[0, 1.9], [e * .5, 2.0], [e * .75, 2.6], [e * .5, 3.1]], np.array([-1.0, -1.35, -1.3, -1.45])), (.12, .10, .08, .12), BRONZE, 7)
        a = G.at([0, 3.25], .85)
        jet(m, a, (4.6, e * 3.6, .5), .25, .035, 9, 1.8)
    solids = [box(-1.0, -W, 1.95, W), pool, *(slab(1.4, .95, 0, (3.4, e * 6.75)) for e in (-1, 1))]
    return shapely.union_all(solids)


def palmier(m, plans):
    """Bralle and Boizot, 1808: a palm of stone with the names of victories, and the first gilded Victory of Paris. Davioud put it on four sphinxes in 1858."""
    pool = circle(6.6, 48)
    moulded(m, circle(7.2, 48), [(0, -.6), (0, .18)], STONE)
    basin(m, pool, .55, 1.05, .8)
    upper = circle(3.95, 40)
    moulded(m, upper, [(-.5, .3), (-.45, 1.3), (-.1, 1.75), (.12, 1.95), (.12, 2.15), (.0, 2.22), (-.35, 2.22), (-.35, 2.1)], STONE, top=False)
    lid(m, circle(3.65, 40), 2.13, WATER)
    curtain(m, 4.08, .8, 2.18, out=.16, share=.45, n=56)
    pedestal(m, slab(1.55, 1.55), 2.1, 3.6, STONE, .2, .3, .3, low=1.0)
    for k in range(4):
        G = turned(45 + 90 * k)
        m.block(G, -.62, .62, .9, 2.55, 1.4, 3.6, STONE)
        m.ledge(G, -.66, .66, 2.4, .2, 3.55, .1, STONE)
        sphinx(m, G, 0, 2.6, 2.55, 2.0, STONE, water=(3.2 - .9, 1.9))
    pedestal(m, slab(1.18, 1.18), 3.6, 6.9, STONE, .24, .45, .5, low=3.5)
    for F, _ in boards(1.18, 1.18):                                                              # an eagle in a wreath
        m.relief(F, disc(0, 5.2, .78, 8).difference(disc(0, 5.2, .60, 8)), 0, .14)
        ellipsoid(m, F.at([0, 5.15], .06), (.16, .16, .34), STONE)
        ellipsoid(m, F.at([.05, 5.55], .10), (.09, .09, .11), STONE)
        for e in (-1, 1):
            wing(m, F, e * .08, 5.05, .06, .48, e, STONE, 40)
    for k in range(4):                                                                             # Prudence, Strength, Justice and Vigilance hold hands
        figures.put(m, turned(45 + 90 * k), ("gown_rest", "caryatid", "thinker", "gown_rest")[k], 0, 6.9, .98, 2.2, STONE, flip=k == 3)
    m.lathe((0, 0, 0), [(1.0, 6.9), (1.0, 7.15), (.86, 7.3), (.80, 7.6), (.80, 9.6), (.72, 18.0)], 24, STONE)
    for k in range(6):                                                                             # the bands with the names, and the scales of the bark between them
        y = 9.3 + 1.5 * k
        r = .80 - .0095 * (y - 9.6) + .02
        m.lathe((0, 0, 0), [(r, y), (r + .05, y + .03), (r + .05, y + .30), (r, y + .33)], 24, STONE)
        for j in range(1, 7):
            a = np.arange(14) * 2 * math.pi / 14 + (j % 2) * math.pi / 14
            m.buds(np.column_stack([r * np.cos(a), r * np.sin(a), np.full(14, y + .33 + .165 * j)]), (.10, .10, .11), STONE)
    for k in range(12):                                                                            # the leaves of the capital
        a = k * math.pi / 6
        c, s = math.cos(a), math.sin(a)
        limb(m, [(c * .72, s * .72, 17.7), (c * .82, s * .82, 18.4), (c * 1.06, s * 1.06, 18.85), (c * 1.12, s * 1.12, 18.6)], (.13, .17, .13, .05), STONE, 5)
    m.lathe((0, 0, 0), [(.7, 17.9), (.85, 18.7), (1.0, 18.8), (1.0, 19.0), (.62, 19.05), (.60, 19.3), (.45, 19.55), (.2, 19.7), (0, 19.72)], 20, STONE)
    figures.put(m, FRONT, "victory", 0, 19.68, .02, 2.35, GOLD)
    return circle(7.0, 32)


def innocents(m, plans):
    """Goujon's nymphs of 1549, the oldest fountain of Paris. Since 1788 it stands free, a pavilion with four arches over steps that the water runs down."""
    h = 2.45
    steps(m, circle(9.8, 40), 2, .15, .5)
    basin(m, circle(8.3, 40), .5, .75, .5)
    for k in range(5):                                                                             # the stepped basins on the four sides
        z, a = .62 + .46 * k, 6.2 - .78 * k
        for F in FOUR:
            m.strip(F, -1.75 - .16 * (4 - k), 1.75 + .16 * (4 - k), [(a - .1, z - .7), (a - .1, z - .28), (a + .06, z - .12), (a + .06, z), (a - .04, z + .04), (h, z + .04)], STONE)
            w = 1.6 + .16 * (4 - k)
            PD.falls(m, F, -w, w, z - .42, z, a + .075, k, .8)
            lid(m, Polygon([*F.at(np.array([[-w, 0], [w, 0]]), a - .12)[:, :2], *F.at(np.array([[w, 0], [-w, 0]]), h)[:, :2]]).buffer(0), z + .055, WATER)
    base = 3.0
    moulded(m, slab(h, h), [(.35, 0), (.35, base - .7), (.2, base - .5), (.2, base - .15), (.05, base)], STONE)
    top = 9.3
    for k, F in enumerate(boards(h, h)):
        F = F[0]
        arch = round_top(2.05, 4.4, 0, base + .9, 10)
        wall(m, F, 0, box(-h, base, h, top), [arch], .55)
        m.relief(F.moved(z=-.55), box(-h + .5, base, h - .5, top).difference(arch), -.02, 0, STONE, back=True, front=False, sides=False)
        m.relief(F, arch.buffer(.22).difference(arch).intersection(box(-3, base + 3.3, 3, top)), 0, .1)
        m.block(F, -1.1, 1.1, base + .55, base + .9, -.5, .15)                                      # a parapet
        for e in (-1, 1):
            G = F.moved(z=.02)
            for x in (1.28, 2.2):                                                                  # flat Corinthian pillars, a nymph with her jug between them
                m.block(G, e * x - .17, e * x + .17, base + .35, top - 1.15, 0, .13)
                m.block(G, e * x - .22, e * x + .22, base, base + .35, 0, .2)
                m.relief(G, Polygon([(e * x - .16, top - 1.15), (e * x + .16, top - 1.15), (e * x + .26, top - .7), (e * x - .26, top - .7)]), 0, .24)
            figures.put(m, F, ("nymph_urn", "gown_raise", "gown_rest", "nymph_urn")[(k + (e > 0) * 2) % 4], e * 1.74, base + 1.25, .02, 2.0, STONE, flip=e > 0, version="light")
            m.block(F, e * 1.74 - .26, e * 1.74 + .26, base + .95, base + 1.25, 0, .22)
            ellipsoid(m, F.at([e * .95, base + 5.05], .08), (.24, .12, .16), STONE)                   # Fames in the corners of the arch
        ellipsoid(m, F.at([0, base + 5.35], .16), (.15, .15, .25), STONE)
        m.ledge(F, -h - .1, h + .1, top - .7, .5, 0, .35)
        m.block(F, -h, h, top - .2, top + 1.35, -.4, -.02)                                           # the attic with its relief
        panel(m, F.moved(z=-.02), 1.0, top + .05, top + 1.1, STONE, 11 + k, deep=.12)
        for e in (-1, 1):
            m.block(F, e * 1.75 - .5, e * 1.75 + .5, top + .1, top + 1.05, -.02, .05)
        m.ledge(F, -h - .15, h + .15, top + 1.2, .35, 0, .3)
        pediment(m, F, 0, top + 1.55, h + .2, .95, .12, .7)
    m.lathe((0, 0, 0), [(h - .1, top + 1.6), (h - .15, top + 1.9), (2.0, top + 2.6), (1.35, top + 3.25), (.55, top + 3.65), (.4, top + 3.75), (.4, top + 3.95), (.14, top + 4.1), (.24, top + 4.35), (.08, top + 4.6), (0, top + 5.0)], 28, LEAD)
    lid(m, slab(h - .3, h - .3), base + .02, STONE)
    bowl(m, (0, 0), .95, .8, base + 1.75, .28, STONE)                                               # the bowl in its middle
    m.lathe((0, 0, 0), [(.45, base), (.3, base + .2), (.26, base + 1.0)], 12)
    plume(m, (0, 0, base + 1.7), 1.6, .05)
    lid(m, slab(h - .5, h - .5), top - .3, STONE, up=False)
    return circle(8.3, 32)


def quatre_parties(m, plans):
    """Davioud, Carpeaux, Frémiet and Legrain, 1874: four women, the parts of the world, turn the sphere of the heavens. Eight horses rush out of the water, turtles spray it at them. u: north, towards the Luxembourg."""
    a = np.linspace(math.pi / 2, 3 * math.pi / 2, 28)
    pool = Polygon([(8.3, -9.35), (8.3, 9.35), *zip(9.35 * np.cos(a), 9.35 * np.sin(a))])
    moulded(m, pool, [(.55, -.6), (.55, .14)], STONE)
    basin(m, pool, .5, .62, .38)
    block = circle(2.6, 32)
    moulded(m, block, [(.55, -.4), (.55, .5), (.1, .75), (0, 1.0), (0, 1.75), (.28, 1.95), (.28, 2.15), (.1, 2.25)], STONE)
    curtain(m, 2.92, .4, 2.12, out=.22, share=.7, n=52)
    moulded(m, circle(1.75, 28), [(.1, 2.2), (.1, 2.5), (-.1, 2.7), (-.1, 2.95), (0, 3.1)], STONE)
    for k in range(4):                                                                            # Europe, Asia, Africa, America
        G = turned(45 + 90 * k)
        figures.put(m, G, "nymph_globe", 0, 3.1, .92, 2.05, BRONZE, turn=(14, -14, 22, -8)[k], flip=k % 2 == 1)
        m.buds(G.at([[-.5, 3.2], [.5, 3.2]], 1.1), (.28, .28, .16), BRONZE)
    c = np.array([0, 0, 6.25])
    t = np.linspace(0, 2 * math.pi, 29)
    ellipsoid(m, c, (.52, .52, .52), BRONZE, 16)                                                      # the globe within the rings
    for n, r, w in (((0, 0, 1), 1.28, .10), ((.40, 0, .92), 1.24, .16), ((1, 0, .1), 1.26, .06), ((0, 1, .1), 1.26, .06), ((.7, .7, .1), 1.25, .05), ((.7, -.7, .1), 1.25, .05)):
        n = np.array(n, float) / np.linalg.norm(n)
        e = np.cross(n, [0, 1, 0] if abs(n[1]) < .8 else [1, 0, 0])
        e /= np.linalg.norm(e)
        g = np.cross(n, e)
        ring = c + r * (np.cos(t)[:, None] * e + np.sin(t)[:, None] * g)
        o = np.cos(t)[:, None] * e + np.sin(t)[:, None] * g
        for s in (1, -1):
            q = np.stack([ring[:-1] - n * w + o[:-1] * .02 * s, ring[1:] - n * w + o[1:] * .02 * s, ring[1:] + n * w + o[1:] * .02 * s, ring[:-1] + n * w + o[:-1] * .02 * s], axis=1)
            m.quads(q[:, ::s], np.stack([o[:-1], o[1:], o[1:], o[:-1]], axis=1)[:, ::s] * s, BRONZE)
    for k in range(4):                                                                             # two horses on each side, that end in the fins of fish
        for e in (-1, 1):
            G = turned(90 * k + e * 17 + 45)
            figures.put(m, G, "horse_rear", 0, -.75, 3.55, 1.95, BRONZE, turn=e * 10, flip=e > 0)
        G = turned(90 * k)
        dolphin(m, G, 0, .3, 4.6, 1.3, BRONZE)
        jet(m, G.at([0, .62], 5.15), G.at([0, .4], 7.0), .5, .03)
    for k in range(8):                                                                            # the turtles
        a = 22.5 + 45 * k
        r = 6.9 if abs(((a + 180) % 360) - 180) > 40 else 7.1
        G = turned(a)
        p = G.at([0, .36], r)
        turtle(m, p, a + 180, 1.15, BRONZE)
        q = G.at([0, .75], r - .7)
        jet(m, q, G.at([0, 2.2], 2.5), 1.9, .035, 11, 2.0)
    return pool.buffer(.05)


def medicis(m, plans):
    """Built for Marie de Médicis about 1630, moved to its long basin by Gisors in 1862. Ottin's Polyphemus, in bronze, looks down on Acis and Galatea in white marble. u: along the water."""
    F, W = FRONT, 6.2
    niche = round_top(3.3, 5.9, 0, 1.6, 10)
    side = [round_top(1.55, 3.3, e * 4.05, 2.3, 6) for e in (-1, 1)]
    wall(m, F, 0, box(-W, -1.2, W, 7.7), [niche, *side], .8)
    alcove(m, F, 0, 1.6, 3.3, 5.9, 0, STONE, 14)
    for e, g in zip((-1, 1), side):
        alcove(m, F, e * 4.05, 2.3, 1.55, 3.3, 0, STONE, 10)
        figures.put(m, F, ("youth", "nymph_urn")[e > 0], e * 4.05, 2.3, -.1, 2.5, STONE, flip=e > 0)           # a faun and a huntress
        m.ledge(F, e * 4.05 - 1.0, e * 4.05 + 1.0, 2.0, .3, 0, .25)
        m.relief(F, box(e * 4.05 - .8, 6.1, e * 4.05 + .8, 7.0), 0, .06)                                     # masks above them
        lion_head(m, F, e * 4.05, 6.55, .05, .8, STONE)
        m.buds(F.at([[e * 4.05 - .75, 6.6], [e * 4.05 + .75, 6.6]], .1), (.3, .2, .16))
    for x in (-5.7, -2.35, 2.35, 5.7):                                                               # columns under a crust of icicles
        m.block(F, x - .62, x + .62, -1.2, 1.5, 0, .95)
        m.ledge(F, x - .66, x + .66, 1.4, .22, .95, .1)
        column(m, F.at([x, 1.6], .5), .40, 6.1)
        g = np.random.default_rng(int(x * 10) + 90)
        for y in np.arange(2.3, 7.0, .52):
            m.lathe(F.at([x, y], .5), [(.42, 0), (.50, .06), (.50, .30), (.42, .36)], 12)
            for a in g.uniform(-1.4, 1.4, 4):
                m.lathe(F.at([x + .47 * math.sin(a), y - .15], .5 + .47 * math.cos(a)), [(0, -.2), (.06, .0), (.07, .2), (0, .3)], 4)
    m.ledge(F, -W - .2, W + .2, 7.7, .35, 0, 1.05)
    m.block(F, -W, W, 7.9, 8.6, -.8, .85)
    for x in np.arange(-W + .5, W, 1.0):
        m.block(F, x - .2, x + .2, 7.95, 8.55, .85, .98)
    m.ledge(F, -W - .35, W + .35, 8.6, .45, 0, 1.45)
    # The arms of the Medici in a broken round gable, a river god on each side.
    m.block(F, -2.9, 2.9, 9.0, 11.6, -.7, .55)
    m.ledge(F, -3.2, 3.2, 11.4, .4, .5, .4)
    arc_gable(m, F, 0, 11.8, 6.2, 1.55, .85, 1.3, .38)
    shield = Point(0, 10.35).buffer(1, quad_segs=8)
    m.relief(F, shapely.affinity.scale(shield, .85, 1.05), .55, .85)
    m.buds(F.at([[-.35, 10.7], [.35, 10.7], [-.42, 10.2], [.42, 10.2], [0, 9.8], [0, 11.0]], .85), (.16, .10, .16))
    m.lathe(F.at([0, 11.35], .75), [(.5, 0), (.55, .25), (.7, .5), (0, .55)], 10)
    for e in (-1, 1):
        for x in (1.75, 2.6):
            m.block(F, e * x - .2, e * x + .2, 9.1, 11.4, .55, .75)
        limb(m, F.at([[e * 1.2, 9.4], [e * 1.45, 10.0], [e * 1.2, 10.9]], .7), (.14, .2, .12), STONE, 6)
        figures.put(m, F, ("river", "river_woman")[e > 0], e * 4.75, 9.05, .55, 2.3, STONE, flip=e > 0)       # the Rhône and the Seine
        m.lathe(F.at([e * W, 9.0], .4), [(.25, 0), (.25, .15), (.12, .3), (.34, .8), (.30, 1.1), (.4, 1.3), (.1, 1.4), (0, 1.8)], 10)
    # The grotto.
    rocks(m, [(.9, 0, .2, 2.0, 1.4), (.5, -.9, .9, 1.2, 1.4), (.4, 1.0, .9, 1.2, 1.3), (-.4, 0, 1.4, 1.5, 2.6), (1.5, -.5, .2, 1.4, .9), (-.7, .6, 2.6, 1.0, 1.3)], STONE, 12)
    figures.put(m, F, "seated_nude", -.05, 4.4, -.35, 3.3, BRONZE, nod=26)
    figures.put(m, F, "river", .55, 1.55, .95, 1.75, MARBLE, turn=8, flip=True)
    figures.put(m, F, "river_woman", -.35, 1.62, 1.35, 1.6, MARBLE, turn=-8)
    for k, (a, b, z) in enumerate(((3.1, 2.7, 1.15), (4.1, 3.4, .75))):                                 # three steps for the water
        m.block(F, -b, b, -.5, z, -.2, a)
        m.block(F, -b + .1, b - .1, z, z + .015, 1.2, a - .02, WATER)
        PD.falls(m, F, -b + .1, b - .1, z - .38, z, a + .03, k, .8)
    # Its back: Leda, from a fountain that stood in Rue du Regard.
    G = Frame((-2.6, 0, 0), (-1, 0, 0))
    m.block(F, -W, W, -1.2, 8.6, -2.6, -2.5)
    for e in (-1, 1):
        m.block(Frame((-1.3, e * W, 0), (0, e, 0)), -1.3, 1.3, -1.2, 8.6, -.1, 0)
    FR.slab(m, box(-2.6, -W, .3, W), 8.62)
    panel(m, G, 1.6, 2.8, 5.4, STONE, 21, deep=.25)
    arc_gable(m, G, 0, 5.9, 4.4, 1.0, .5, .5, .25)
    for e in (-1, 1):
        m.block(G, e * 2.0 - .3, e * 2.0 + .3, -1.2, 5.8, 0, .4)
    bowl(m, (-3.2, 0), 1.0, .8, 1.5, .3, STONE)
    m.lathe((-3.2, 0, 0), [(.5, -.5), (.3, .1), (.28, .8)], 10)
    # Vases on posts along the water, a low railing between them.
    posts = np.arange(5.2, 53.5, 6.0)
    solids = [box(-2.6, -W - .1, 1.6, W + .1), Point(-3.2, 0).buffer(1.0)]
    for e in (-1, 1):
        v = e * 6.05
        for u in posts:
            m.block(FRONT, v - .32, v + .32, -.4, 1.0, u - .32, u + .32)
            m.ledge(FRONT, v - .32, v + .32, .9, .14, u + .32, .08)
            PD.vase(m, (u, v, 1.02), .95, STONE, PD_FLOWER)
        PD.fence(m, [(posts[0], v), (posts[-1], v)], .85, .16)
        solids.append(box(posts[0] - .35, v - .3, posts[-1] + .35, v + .3))
    for v in (-4.0, 4.0):                                                                        # and across its end, with two great bowls
        m.lathe((posts[-1] + 1.2, v, 0), [(.55, -.4), (.55, .3), (.42, .4), (.40, 1.25), (.55, 1.4), (.55, 1.5), (.2, 1.6), (.5, 1.8), (1.0, 2.05), (1.02, 2.15), (.8, 2.1), (0, 2.1)], 16)
        a = np.arange(12) * 2.4
        m.buds(np.column_stack([posts[-1] + 1.2 + .75 * np.sqrt(np.arange(12) / 12) * np.cos(a), v + .75 * np.sqrt(np.arange(12) / 12) * np.sin(a), np.full(12, 2.25)]), (.2, .2, .22), PD_FLOWER)
        solids.append(Point(posts[-1] + 1.2, v).buffer(.6))
    PD.fence(m, [(posts[-1] + 1.2, -3.4), (posts[-1] + 1.2, 3.4)], 1.0, .14)
    solids.append(box(posts[-1] + 1.0, -3.4, posts[-1] + 1.4, 3.4))
    return shapely.union_all(solids)


def moliere(m, plans):
    """Visconti, 1844: Molière sits before a round niche at the corner of two streets, two marble muses unroll the titles of his plays."""
    body = Polygon([(-6.35, -4.15), (-3.9, -3.55), (0, -2.95), (0, 2.85), (-3.9, 3.3), (-6.35, 4.1)])
    c = np.array(shapely.geometry.polygon.orient(body).exterior.coords)
    for p, q in zip(c[:-1], c[1:]):                                                              # the narrow house behind it
        d = (q - p) / np.hypot(*(q - p))
        G, w = Frame((*((p + q) / 2), 0), (d[1], -d[0], 0)), np.hypot(*(q - p)) / 2
        if d[1] > .9 and p[0] > -1:
            continue
        m.block(G, -w, w, -1, 13.2, -.05, 0)
        if abs(d[1]) < .5:
            for y in (.9, 4.5, 9.9, 11.4):
                m.ledge(G, -w, w, y, .3, 0, .16)
            m.block(G, -w + .15, w - .15, 5.3, 9.5, 0, .05)
    F, top = FRONT, 11.6
    niche = round_top(2.7, 5.0, 0, 4.7, 10)
    wall(m, F, 0, box(-2.95, -1, 2.95, top), [niche], .5)
    alcove(m, F, 0, 4.7, 2.7, 5.0, 0, STONE, 14)
    m.relief(F, niche.buffer(.26).difference(niche).intersection(box(-3, 8.2, 3, 12)), 0, .12)
    for e in (-1, 1):
        m.block(F, *sorted((e * 1.42, e * 2.95)), -1, 4.5, 0, .75)
        m.ledge(F, *sorted((e * 1.38, e * 3.0)), 4.3, .3, .75, .12)
        for x in (1.72, 2.6):
            column(m, F.at([e * x, 4.6], .42), .25, 5.5)
            m.block(F, e * x - .3, e * x + .3, 4.6, 10.1, 0, .12)
        m.block(F, *sorted((e * 1.38, e * 2.98)), 10.1, 11.4, 0, .72)
        m.ledge(F, *sorted((e * 1.3, e * 3.1)), 11.0, .55, .72, .35)
        m.buds(F.at([[e * 1.75, 10.6], [e * 2.15, 10.55], [e * 2.55, 10.6]], .74), (.2, .14, .1))
        ellipsoid(m, F.at([e * .95, 9.6], .1), (.28, .16, .3), STONE)                                 # the winged heads above the arch
    m.ledge(F, -3.1, 3.1, 11.1, .5, 0, .5)
    arc_gable(m, F, 0, 11.6, 6.1, 1.9, .45, 1.2, .32)
    m.buds(F.at([[-1.3, 12.3], [-.5, 12.5], [.5, 12.5], [1.3, 12.3]], .5), (.42, .24, .2))
    ellipsoid(m, F.at([0, 12.75], .5), (.3, .24, .42), STONE)
    p = [(*q, 13.2) for q in c[:-1]]
    TW.floor(m, body, 13.0, 13.4, STONE)
    ridge = 15.5
    for (a, b) in zip(c[:-1], c[1:]):
        mid = lambda q: (max(min(q[0], -1.6), -5.2), q[1] * .16)
        n = np.cross([*(b - a), 0], [*(np.array(mid(a)) - a), ridge - 13.4])
        m.quads([[(*a, 13.4), (*b, 13.4), (*mid(b), ridge), (*mid(a), ridge)]], [n / np.linalg.norm(n)], LEAD)
    # The pedestal with its half octagon of water.
    m.block(F, -1.35, 1.35, -1, 4.35, -.3, 1.55, MARBLE)
    m.ledge(F, -1.4, 1.4, 4.2, .4, 1.55, .16, MARBLE)
    field(m, F.moved(z=1.55), 1.05, 2.3, 4.0, MARBLE)
    words(m, F.moved(z=1.55), ("A MOLIERE",), 3.2, .26)
    figures.put(m, F, "seated_wig", 0, 4.75, .55, 2.75, BRONZE)
    for e in (-1, 1):
        m.block(F, *sorted((e * 1.3, e * 2.95)), -1, 2.0, 0, 1.75)
        m.ledge(F, *sorted((e * 1.3, e * 3.0)), 1.85, .25, 1.75, .12)
        figures.put(m, F, ("gown_rest", "nymph_urn")[e > 0], e * 2.12, 2.1, 1.15, 2.3, MARBLE, turn=-e * 30, flip=e > 0)
        m.relief(F.moved(z=1.6), box(min(e * 1.4, e * 1.8), 2.5, max(e * 1.4, e * 1.8), 3.8), -.03, .03, MARBLE, back=True)
    pool = Polygon([(1.4, -2.75), (2.7, -2.75), (4.15, -1.3), (4.15, 1.3), (2.7, 2.75), (1.4, 2.75)])
    moulded(m, pool, [(.25, -.6), (.25, .12), (-.12, .22), (-.1, .45), (.05, .75), (.08, .86), (.08, .95), (-.26, .95), (-.26, .8)], STONE, top=False)
    lid(m, PD.grown(pool, -.25), .82, WATER)
    for x in (-1.6, 0, 1.6):
        lion_head(m, F, x, 1.55, 1.75, .34, STONE, water=(.62, .5))
    return shapely.union_all([box(-6.35, -3, 1.75, 2.95), body, pool.buffer(.2)])


def saisons(m, plans):
    """Bouchardon, 1745: Paris between the Seine and the Marne in white marble, before a small temple; two bent wings with the four seasons in their niches."""
    F = FRONT
    # The middle.
    M = F.moved(z=2.6)
    m.block(F, -3.3, 3.3, -1, 4.7, -2.0, 2.6)
    for y in np.arange(.2, 4.2, .52):
        m.block(M, -3.33, 3.33, y, y + .46, 0, .05)
    m.ledge(M, -3.4, 3.4, 4.45, .4, 0, .25)
    m.block(F, -3.05, 3.05, 4.7, 12.2, -2.0, 1.9)
    H = F.moved(z=1.9)
    hole = box(-.95, 5.2, .95, 10.4)
    m.relief(H, hole, 0, .06, DARK)                                           # the black marble with the inscription
    m.relief(H, hole.buffer(.16, join_style="mitre").difference(hole), 0, .14)
    words(m, H.moved(z=.06), ("DVM", "LVDOVICVS XV", "POPVLI AMOR", "ET PARENS", "FONTEM", "ORNAVIT"), 9.7, .15, finish=GOLD, gap=2.6)
    for x in (-2.62, -1.62, 1.62, 2.62):
        column(m, H.at([x, 4.9], .42), .33, 5.7)
        m.block(H, x - .36, x + .36, 4.9, 10.6, 0, .1)
    m.block(H, -3.1, 3.1, 10.6, 11.5, 0, .72)
    m.ledge(H, -3.2, 3.2, 11.3, .5, .72, .35)
    pediment(m, H, 0, 11.8, 3.4, 1.35, .75, 2.2)
    m.block(F, -2.7, 2.7, 11.8, 13.4, -2.0, 1.0)
    m.ledge(F, -2.8, 2.8, 13.2, .3, 1.0, .2)
    # The marble group on its shelf of icicles.
    m.block(M, -2.95, 2.95, 2.35, 3.2, 0, .95, MARBLE)
    g = np.random.default_rng(4)
    for x in np.arange(-2.9, 2.95, .13):
        l = g.uniform(.25, .6)
        m.relief(M, Polygon([(x - .06, 3.1), (x + .06, 3.1), (x + .02, 3.1 - l), (x - .02, 3.1 - l)]), .95, 1.04, MARBLE)
    m.block(F, -1.5, 1.5, -.5, 2.9, 2.5, 4.0)
    m.ledge(F, -1.6, 1.6, 2.6, .35, 4.0, .16)
    m.lathe(F.at([0, 3.0], 3.05), [(.95, 0), (.95, .2), (.8, .3), (.8, 1.25), (.92, 1.35), (.92, 1.5), (0, 1.5)], 20, MARBLE)
    figures.put(m, F, "seated_gown", 0, 4.5, 2.95, 2.35, MARBLE)
    for e in (-1, 1):
        figures.put(m, F, ("river", "river_woman")[e > 0], e * 1.95, 3.2, 3.0, 2.15, MARBLE, flip=e < 0)
    basin(m, box(3.9, -1.5, 5.1, 1.5), .22, .6, .42)
    for x in (-.8, .8):
        lion_head(m, F, x, 1.6, 4.0, .4, BRONZE, water=(1.1, .55))
    # The wings: each bends forward to the street.
    solids = [box(-2.0, -3.4, 5.1, 3.4)]
    for e in (-1, 1):
        v = np.linspace(3.2, 13.1, 13)
        u = 1.0 + 3.0 * (np.maximum(v - 3.6, 0) / 9.5) ** 2
        p = np.column_stack([u, v * e])
        for a, b in ((0, 3), (3, 5), (5, 8), (8, 10), (10, 12)):
            q0, q1 = (p[a], p[b]) if e > 0 else (p[b], p[a])
            d = (q1 - q0) / np.hypot(*(q1 - q0))
            G, w = Frame((*((q0 + q1) / 2), 0), (d[1], -d[0], 0)), np.hypot(*(q1 - q0)) / 2
            hole = []
            if b - a == 3:                                                                        # a season in its niche, children in relief below
                hole = [round_top(1.5, 3.6, 0, 5.3, 6)]
                alcove(m, G, 0, 5.3, 1.5, 3.6, 0, STONE, 10)
                m.relief(G, hole[0].buffer(.2).difference(hole[0]).intersection(box(-2, 5.3, 2, 12)), 0, .1)
                m.block(G, -.5, .5, 5.3, 5.75, -.6, .1)
                figures.put(m, G, (("youth", "nymph_urn"), ("gown_raise", "putto"))[a > 0][e > 0], 0, 5.75, -.22, (2.2, 3.2)[a > 0 and e > 0], STONE, flip=e < 0)
                panel(m, G, .95, 3.55, 4.65, STONE, 31 + a + e, deep=.12)
            elif a == 3:                                                                          # the arms of the city in a wreath
                m.relief(G, box(-w + .25, 5.4, w - .25, 8.8).difference(box(-w + .35, 5.5, w - .35, 8.7)), 0, .08)
                ellipsoid(m, G.at([0, 7.2], .05), (.36, .14, .5), STONE)
                a_ = np.arange(12) * math.pi / 6
                m.buds(G.at(np.column_stack([.52 * np.cos(a_), 7.1 + .78 * np.sin(a_)]), .08), (.12, .12, .1))
            elif a == 8:                                                                          # a door
                hole = [box(-.62, .1, .62, 2.9)]
                m.relief(G, hole[0], -.3, -.28, PAINT)
                m.ledge(G, -.95, .95, 3.0, .25, 0, .2)
            wall(m, G, 0, box(-w - .02, -1, w + .02, 10.4), hole, .5)
            for y in np.arange(.2, 3.2, .52):
                for s0, s1 in ((-w, -.68), (.68, w)) if a == 8 else ((-w, w),):
                    m.block(G, s0, s1, y, y + .46, 0, .05)
            for y, h, o in ((3.25, .22, .14), (4.75, .25, .16), (9.3, .2, .12), (10.2, .45, .45)):
                m.ledge(G, -w - .05, w + .05, y, h, 0, o)
            for x in (-w + .16, w - .16):
                m.block(G, x - .22, x + .22, 5.0, 9.4, 0, .1)
            m.block(G, -w - .02, w + .02, 10.6, 11.2, -.5, .02)
            back = [tuple(G.at([x, 0], z)[:2]) for x, z in ((-w, 0), (w, 0), (w, -1.6), (-w, -1.6))]
            solids.append(Polygon(back).buffer(.05))
            FR.slab(m, Polygon(back).buffer(0), 11.2, LEAD)
            m.quads([[(*back[2], -1), (*back[3], -1), (*back[3], 11.2), (*back[2], 11.2)]], [-G.n], STONE)
    return shapely.union_all(solids)


def louvois(m, plans):
    """Visconti and Klagmann, 1844, cast iron: four rivers, the Seine, the Loire, the Saône and the Garonne, between two bowls; cupids ride on dolphins below."""
    a = np.arange(8) * math.pi / 4 + math.pi / 8
    pool = Polygon(np.column_stack([np.cos(a), np.sin(a)]) * 6.0)
    moulded(m, pool, [(.5, -.6), (.5, .16)], STONE)
    basin(m, pool, .5, .72, .48)
    pedestal(m, slab(.95, .95, .2), 0, 1.5, STONE, .25, .5, .3, low=-.2)
    for k in range(4):
        G = turned(90 * k)
        dolphin(m, G, 0, .55, 1.55, 1.35, BRONZE)
        figures.put(m, G, "putto", 0, 1.35, .95, 1.75, BRONZE, flip=k % 2 == 1)
        jet(m, G.at([0, .85], 2.15), G.at([0, .5], 4.2), .25, .03)
    m.lathe((0, 0, 0), [(.7, 1.4), (.55, 1.7), (.5, 2.4), (.8, 2.8)], 16, BRONZE)
    bowl(m, (0, 0), 2.75, .75, 3.35, .8, BRONZE, ribs=24)
    curtain(m, 2.78, .5, 3.32, out=.5, share=.22, n=44)
    for k in range(12):
        lion_head(m, turned(30 * k), 0, 3.12, 2.72, .26, BRONZE)
    m.lathe((0, 0, 0), [(.95, 3.2), (.95, 3.55), (.8, 3.65), (.78, 4.1), (.92, 4.2), (.92, 4.35), (0, 4.36)], 20, BRONZE)
    for k in range(4):
        figures.put(m, turned(45 + 90 * k), ("gown_rest", "caryatid", "nymph_urn", "gown_raise")[k], 0, 4.36, .42, 2.25, BRONZE)
    m.lathe((0, 0, 0), [(.3, 4.3), (.25, 6.0), (.4, 6.7)], 12, BRONZE)
    bowl(m, (0, 0), 1.25, .42, 7.0, .3, BRONZE, ribs=14)
    curtain(m, 1.27, 3.4, 6.98, out=.75, share=.3, n=26, luck=3)
    ellipsoid(m, (0, 0, 7.45), (.36, .36, .36), BRONZE)
    m.lathe((0, 0, 0), [(.2, 6.9), (.16, 7.1)], 8, BRONZE)
    plume(m, (0, 0, 7.75), .5, .04)
    return PD.grown(pool, .1)


def malraux(m, plans):
    """Davioud, 1874: a nymph of bronze high over a bowl of marble, before the Comédie-Française."""
    pool = circle(5.35, 40)
    moulded(m, pool, [(.45, -.6), (.45, .15)], STONE)
    basin(m, pool, .5, .7, .46)
    m.lathe((0, 0, 0), [(1.25, -.2), (1.25, .8), (.95, 1.0), (.8, 1.4), (1.0, 1.75)], 16, STONE, True)
    bowl(m, (0, 0), 2.0, .6, 2.25, .95, MARBLE, ribs=18)
    curtain(m, 2.02, .48, 2.22, out=.4, share=.25, n=36)
    m.lathe((0, 0, 0), [(.85, 2.1), (.85, 2.5), (.7, 2.6), (.68, 3.6), (.85, 3.75), (.85, 3.95), (.5, 4.05)], 16, MARBLE)
    for k in range(4):                                                                            # children around the shaft
        figures.put(m, turned(90 * k + 45), "putto", 0, 2.5, .82, 2.05, BRONZE, flip=k % 2 == 1)
        lion_head(m, turned(90 * k), 0, 3.1, .68, .32, BRONZE, water=(1.0, .9))
    m.lathe((0, 0, 0), [(.5, 4.0), (.42, 4.4), (.36, 6.0), (.5, 6.15), (.55, 6.35), (0, 6.36)], 16, MARBLE)
    figures.put(m, FRONT, "nymph_urn", 0, 6.36, 0, 2.1, BRONZE)
    return PD.grown(pool, .1)


def eboue(m, plans):
    """The second Château d'eau, Davioud, 1874: two bowls over steps, eight lions of bronze spout into the round basin."""
    pool = circle(13.6, 56)
    moulded(m, pool, [(.3, -.6), (.3, .15)], STONE)
    basin(m, pool, .6, .75, .5)
    for k in range(8):
        G = turned(22.5 + 45 * k)
        m.block(G, -.85, .85, -.3, 2.0, 5.0, 9.6)
        m.ledge(G, -.92, .92, 1.8, .3, 9.6, .14)
        m.strip(G, -1.15, 1.15, [(11.0, -.3), (11.0, .75), (10.2, 1.0), (9.7, 1.6), (9.6, 1.9)])
        figures.put(m, G, "lion_sit", 0, 2.1, 8.6, 2.35, BRONZE, flip=k % 2 == 1)
        a = G.at([.12 * (1 if k % 2 else -1), 3.75], 9.25)
        jet(m, a, G.at([0, .5], 12.4), .15, .07, 9, 2.2)
    for k in range(4):                                                                            # steps between the lions, water runs over them
        a = 6.9 - .75 * k
        z = .62 + .42 * k
        moulded(m, circle(a, 40), [(0, z - .5), (0, z - .08), (.06, z - .05), (.06, z), (0, z)], STONE)
        moulded(m, circle(a - .05, 40), [(0, z), (-.02, z + .02)], WATER)
        curtain(m, a + .07, z - .42, z, out=.04, share=.7, n=80, luck=k)
    m.lathe((0, 0, 0), [(1.6, 1.8), (1.6, 2.3), (1.1, 2.5), (.9, 3.3), (1.2, 3.8)], 20, STONE)
    for k in range(8):
        a = math.radians(22.5 + 45 * k)
        m.lathe((1.95 * math.cos(a), 1.95 * math.sin(a), 1.8), [(.26, 0), (.26, .2), (.18, .3), (.16, 1.7), (.26, 1.85), (.26, 2.0)], 10, STONE)
    bowl(m, (0, 0), 3.0, .75, 4.45, 1.2, STONE, ribs=28)
    curtain(m, 3.03, 1.9, 4.42, out=.35, share=.35, n=60)
    m.lathe((0, 0, 0), [(.75, 4.3), (.75, 4.7), (.5, 4.9), (.38, 5.6), (.45, 6.5), (.6, 6.8)], 16, STONE)
    bowl(m, (0, 0), 1.35, .5, 7.15, .5, STONE, ribs=16)
    curtain(m, 1.37, 4.5, 7.12, out=.4, share=.35, n=30, luck=9)
    m.lathe((0, 0, 0), [(.3, 7.0), (.2, 7.4), (.35, 7.8), (.1, 8.2), (0, 8.25)], 12, STONE)
    plume(m, (0, 0, 8.2), 1.2, .06)
    return PD.grown(pool, .1)


def vosges_fountain(m, plans):
    """Ménager, 1825 to 1829: four alike in the lawns of the Place des Vosges, two bowls of lava stone, and sixteen lions who spout into the round basin."""
    pool = circle(3.62, 36)                                                                       # covers the pool that parks.py lays there
    basin(m, pool, .45, .3, .2)
    foot = circle(.6, 8)
    moulded(m, foot, [(.06, -.1), (.06, .42), (.02, .47), (.02, .82), (0, .86)], STONE)
    m.lathe((0, 0, 0), [(.56, .86), (.57, .96), (.47, 1.02), (.34, 1.2), (.29, 1.42), (.36, 1.5), (.36, 1.56)], 16, STONE)
    bowl(m, (0, 0), 1.46, .58, 2.1, .36, STONE, .1, 32, ribs=32)
    for k in range(16):
        lion_head(m, turned(22.5 * k), 0, 1.98, 1.38, .17, STONE, water=(1.68, .75))
    m.lathe((0, 0, 0), [(.25, 1.95), (.25, 2.3), (.2, 2.36), (.17, 2.46), (.24, 2.56), (.24, 2.74), (.14, 2.86), (.14, 2.96), (.23, 3.05), (.23, 3.1)], 14, STONE)
    bowl(m, (0, 0), .78, .4, 3.48, .23, STONE, .06, 24, ribs=20)
    curtain(m, .8, 2.06, 3.46, out=.1, share=.3, n=44)
    m.lathe((0, 0, 0), [(.12, 3.38), (.1, 3.85), (.16, 3.93), (.16, 3.98), (0, 3.98)], 10, STONE)
    plume(m, (0, 0, 3.96), 1.0, .05)
    return PD.grown(pool, .1)


def hugo(m, plans):
    """The jets of the Place Victor-Hugo. The poet himself went to the furnace in 1942."""
    pool = circle(9.5, 48)
    moulded(m, pool, [(.35, -.6), (.35, .14)], STONE)
    basin(m, pool, .6, .62, .40)
    for k in range(6):
        a = k * math.pi / 3
        o = (2.9 * math.cos(a), 2.9 * math.sin(a))
        m.lathe((*o, 0), [(.5, -.1), (.35, .5), (.5, .8)], 12, STONE)
        bowl(m, o, 1.15, .45, 1.15, .4, STONE, n=20)
        plume(m, (*o, 1.1), 7.5, .06)
    m.lathe((0, 0, 0), [(.7, -.1), (.5, .7), (.8, 1.1)], 16, STONE)
    bowl(m, (0, 0), 1.7, .55, 1.55, .6, STONE)
    plume(m, (0, 0, 1.5), 9.5, .08)
    return PD.grown(pool, .1)


def rondpoint(m, plans):
    """The six basins of the Rond-Point with the fountains of glass and gilded bronze that Max Ingrand made in 1958."""
    solids = []
    for x, y in ((-8.3, 44.5), (24.4, 42.5), (45.8, 17.9), (26.4, -25.4), (-6.8, -23.4), (-27.9, 1.8)):
        pool = circle(4.9, 36, (x, y))
        basin(m, pool, .4, .5, .3)
        solids.append(PD.grown(pool, .1))
        m.lathe((x, y, 0), [(.45, 0), (.3, .5), (.12, .7), (.10, 6.0), (.16, 6.1), (.05, 6.5), (0, 6.6)], 10, GOLD)
        for k in range(6):
            a = k * math.pi / 3
            d = np.array([math.cos(a), math.sin(a), 0])
            o = np.array([x, y, 0])
            limb(m, [o + UP * 6.0, o + d * .7 + UP * 5.6, o + d * 1.35 + UP * 4.7], (.05, .05, .05), GOLD, 5)
            limb(m, [o + UP * 3.0, o + d * 1.35 + UP * 3.0], (.03, .03), GOLD, 4)
            for j in range(12):                                                                    # strings of cut glass
                m.buds(o + d * 1.35 + UP * (4.6 - .33 * j), (.07, .07, .15), SPRAY)
            e = np.array([math.cos(a + math.pi / 6), math.sin(a + math.pi / 6), 0])
            jet(m, o + e * .5 + UP * .3, o + e * 3.4 + UP * .3, 2.3, .03, 9)
    return shapely.union_all(solids)


def gavarni(m, plans):
    """Puech and Guillaume, 1904: the bust of the draughtsman on a column, and around it the people he drew: a lorette, a harlequin, a dandy."""
    foot, z = steps(m, circle(3.3, 32), 2, .16, .4)
    PD.fence(m, PD.around(circle(3.05, 28)), .95, .16, z=z)
    pool = circle(1.75, 28)
    basin(m, pool, .28, .95, .75)
    pedestal(m, slab(.85, .85, .2), z, 1.9, STONE, .16, .4, .3)
    for k in range(4):
        lion_head(m, turned(90 * k), 0, 1.35, .85, .36, BRONZE, water=(.5, .38))
    m.lathe((0, 0, 0), [(.72, 1.9), (.66, 2.1), (.56, 2.3), (.50, 5.0), (.62, 5.15), (.70, 5.35), (.70, 5.5), (0, 5.52)], 20, STONE)
    for k, name in enumerate(("gown_rest", "coat_wide", "nymph_urn", "coat_stand")):
        figures.put(m, turned(90 * k + 45), name, 0, 1.95, .50, 1.75, STONE, flip=k > 1)
    PD.bust(m, FRONT, 0, 5.75, 0, 1.0, "coat_stand", STONE)
    return foot


def mars(m, plans):
    """Bralle and Beauvallet, 1808: Hygieia gives the god of war to drink. A block of stone in a little round square of arcades."""
    h = 1.95
    moulded(m, slab(h, h), [(.12, -.6), (.12, .5), (0, .6), (-.05, 3.0), (.12, 3.2), (.12, 3.4), (-.18, 3.55)], STONE, top=False)
    b = h - .25
    moulded(m, slab(b, b), [(.06, 3.4), (.06, 3.7), (0, 3.8), (0, 7.4), (.1, 7.5), (.1, 7.65), (.5, 8.1), (.5, 8.35), (.1, 8.5), (-1.2, 8.75)], STONE)
    for k, (F, _) in enumerate(boards(b, b)):
        for e in (-1, 1):
            m.block(F, e * (b - .2) - .2, e * (b - .2) + .2, 3.8, 7.4, 0, .1)
        if k in (0, 2):
            m.block(F, -1.1, 1.1, 3.8, 4.1, 0, .2)
            figures.put(m, F, "gown_rest", -.5, 4.1, .02, 2.75, STONE, turn=-35)
            figures.put(m, F, "knight", .5, 4.1, .02, 2.6, STONE, turn=30)
        else:                                                                                     # a vase with dancers
            m.lathe(F.at([0, 4.4], .05), [(.4, 0), (.4, .12), (.14, .3), (.35, .55), (.72, 1.2), (.75, 1.7), (.45, 2.05), (.6, 2.25), (.6, 2.35), (0, 2.36)], 16, STONE, wide=(.45, 1.0) if abs(F.n[0]) > .5 else (1.0, .45))
    G = FRONT.moved(z=h)
    lion_head(m, G, 0, 1.75, 0, .6, BRONZE, water=(1.0, .55))
    pool = shapely.affinity.translate(shapely.affinity.scale(half(1.35, 16, .5), .85, 1.0, origin=(0, 0)), h + .1, 0)
    basin(m, pool, .22, .75, .55)
    return slab(h + .12, h + .12).union(pool)


def vierge(m, plans):
    """Vigoureux, 1845, behind Notre-Dame: a Gothic canopy on three sides over the Virgin, archangels pour the water into two basins."""
    a = np.arange(3) * 2 * math.pi / 3 + math.pi / 3
    tri = lambda r, turn=0.0: Polygon(np.column_stack([np.cos(a + turn), np.sin(a + turn)]) * r)
    pool = circle(3.1, 6)
    foot, _ = steps(m, circle(3.6, 6), 2, .15, .35)
    basin(m, pool, .35, .95, .7)
    moulded(m, circle(1.9, 6), [(0, 0), (0, 1.5), (.18, 1.7), (.18, 1.85), (-.15, 1.95)], STONE)
    lid(m, circle(1.7, 6), 1.93, WATER)
    core = shapely.intersection(tri(1.9), circle(1.35, 6))
    moulded(m, shapely.convex_hull(core), [(.1, 1.6), (.1, 2.1), (0, 2.2), (0, 4.2), (.15, 4.35), (.15, 4.6)], STONE, soft=False)
    for k in range(3):
        G = turned(120 * k)
        M = G.moved(z=.98)
        pointed_gable(m, M, 2.2, 5.0)
        figures.put(m, G, "angel", 0, 2.2, 1.12, 1.55, STONE, flip=k == 1)
        lion_head(m, G, 0, 1.75, 1.65, .3, STONE, water=(.95, .6))
        P = turned(120 * k + 60)
        o = P.at([0, 0], 1.22)
        for d in ((0, 0), (.16, 0), (-.08, .14), (-.08, -.14)):                                       # clustered shafts
            m.lathe((o[0] + d[0], o[1] + d[1], 0), [(.10, 4.5), (.07, 4.75), (.065, 9.0), (.12, 9.2), (.12, 9.35)], 6, STONE)
        m.pinnacle((o[0], o[1], 9.3), .42, 2.6)
        # an open arch with a crocketed gable between two of them
        A = G.moved(z=.62)
        arch = PD_pointed(1.55, .1, 1.7, 0, 7.6)
        shape = Polygon([(-1.08, 7.6), (1.08, 7.6), (1.08, 9.3), (0, 11.4), (-1.08, 9.3)]).difference(arch)
        m.relief(A, shape, -.09, .09, back=True)
        for e in (-1, 1):
            m.buds_along(A.at([e * 1.08, 9.35], 0), A.at([0, 11.45], 0), .3, .10)
        m.buds(A.at([0, 11.6], 0), (.13, .13, .26))
    m.lathe((0, 0, 0), [(.9, 9.2), (.75, 9.5), (.55, 10.8), (.42, 11.6), (.46, 11.7), (.30, 13.0), (.05, 16.4), (0, 16.5)], 6, STONE, True)
    for k in range(6):
        t = k * math.pi / 3
        e = np.array([math.cos(t), math.sin(t), 0])
        m.buds_along(e * .42 + UP * 11.8, e * .06 + UP * 16.0, .42, .09)
    m.buds((0, 0, 16.6), (.2, .2, .32))
    figures.put(m, FRONT, "madonna", 0, 4.6, 0, 2.6, STONE)
    return foot


def PD_pointed(w, spring, high, x, y):
    from notre_dame import pointed
    return pointed(w, spring, high, x, y)


def pointed_gable(m, F, y0, y1):
    """A blind arch with its gable on one side of the shaft."""
    arch = PD_pointed(1.0, .9, 1.7, 0, y0)
    m.relief(F, Polygon([(-.62, y0), (.62, y0), (.62, y0 + 1.4), (0, y0 + 2.5), (-.62, y0 + 1.4)]).difference(arch), 0, .12)
    for e in (-1, 1):
        m.buds_along(F.at([e * .62, y0 + 1.45], .08), F.at([0, y0 + 2.55], .08), .22, .06)


def moncey(m, plans):
    """Doublemard and Guillaume, 1869: the old marshal defends the Barrière de Clichy in 1814, the City of Paris with her eagle behind him, a dying student at his feet."""
    foot, z = steps(m, circle(4.0, 48), 4, .3, .42, finish=STONE)
    m.lathe((0, 0, 0), [(3.55, z), (3.5, z + .5), (3.2, z + .8), (2.95, z + 1.0), (2.85, 4.4), (3.05, 4.55), (3.05, 4.75), (2.8, 4.85), (2.7, 6.9), (2.95, 7.1), (3.3, 7.5), (3.3, 7.85), (2.9, 8.0), (0, 8.02)], 48, STONE)
    for k in range(12):                                                                            # the frieze of the fighting around it
        G = turned(30 * k)
        if k % 3:
            panel(m, G.moved(z=2.72), .70, 4.95, 6.75, STONE, 51 + k, deep=.2, frame=STONE)
        else:
            m.relief(G.moved(z=2.74), disc(0, 5.85, .62, 6).difference(disc(0, 5.85, .48, 6)), 0, .14)
            ellipsoid(m, G.at([0, 5.85], 2.76), (.2, .2, .3), STONE)
    words(m, FRONT.moved(z=2.92), ("MONCEY",), 3.2, .34)
    F = FRONT
    put = lambda name, x, y, out, high, turn=0, **more: figures.put(m, F, name, x, y, out, high, BRONZE, turn=turn, **more)
    rocks(m, [(0, 0, 7.9, 2.0, .9), (-.6, .3, 8.5, 1.3, 1.0), (.6, -1.0, 8.0, 1.0, .9)], BRONZE, 7)
    put("sabre", -.1, 9.1, .75, 3.5)
    put("gown_raise", .25, 9.4, -.55, 4.1)
    put("river", .2, 8.65, 1.75, 2.7, turn=8)
    put("soldier", -1.6, 8.5, .1, 2.8, turn=-50)
    put("seated_nude", 1.7, 8.3, -.3, 2.8, turn=70)
    limb(m, [(-.5, .5, 9.5), (-.6, .75, 14.6)], (.05, .05), BRONZE, 6)                               # the banner and its eagle
    for e in (-1, 1):
        wing(m, FRONT, .75 + e * .1, 14.7, -.6, .75, e, BRONZE, 25)
    ellipsoid(m, (-.6, .75, 14.9), (.16, .16, .28), BRONZE)
    return foot


def _marly(m, side):
    """Coustou, 1745, put up here in 1795: a groom holds back a rearing horse."""
    pedestal(m, slab(2.35, 1.25), 0, 3.35, STONE, .22, .55, .5)
    for F, w in boards(2.35, 1.25):
        field(m, F, w - .3, 1.0, 2.7)
    m.block(FRONT, -1.05, 1.05, 3.35, 3.55, -2.05, 2.05, MARBLE)
    rocks(m, [(-.25, 0, 3.5, .62, 1.0), (-.9, .1, 3.5, .5, .6), (.3, 0, 3.5, .5, .7)], MARBLE, 5)
    figures.put(m, FRONT, "horse_rear", 0, 3.5, -.35, 2.55, MARBLE, flip=side < 0)
    figures.put(m, FRONT, "groom", -side * .85, 3.5, .55, 2.5, MARBLE, turn=side * 40, flip=side < 0)
    return slab(2.6, 1.5)


marly_north = lambda m, plans: _marly(m, 1)
marly_south = lambda m, plans: _marly(m, -1)


def gaillon(m, plans):
    """Visconti, 1828: a boy with a trident on a dolphin, two bowls in a round niche between columns, on the front of an old hotel."""
    F = FRONT
    niche = round_top(2.5, 4.9, 0, .9, 8)
    wall(m, F.moved(z=.55), 0, box(-2.7, -1, 2.7, 8.3), [niche], .5)
    alcove(m, F.moved(z=.55), 0, .9, 2.5, 4.9, 0, STONE, 12)
    for k in range(7):                                                                             # the shell
        t = math.pi * (k + .5) / 7
        limb(m, F.moved(z=.55).at([[0, 4.5], [.9 * math.cos(t), 4.55 + .9 * math.sin(t)]], np.array([-1.0, -.35])), (.05, .15), STONE, 5)
    for e in (-1, 1):
        G = Frame((0, e * 2.7, 0), (0, e, 0))
        m.block(G, *((-.6, 0) if e > 0 else (0, .6)), -1, 8.3, -.05, 0)
        m.block(F, e * 2.0 - .5, e * 2.0 + .5, -1, .9, .55, 1.6)
        m.ledge(F, e * 2.0 - .52, e * 2.0 + .52, .75, .2, 1.6, .1)
        column(m, F.at([e * 2.0, .95], 1.1), .32, 5.0)
        m.block(F, e * 2.0 - .5, e * 2.0 + .5, 5.95, 6.9, .55, 1.55)
        m.ledge(F, e * 2.0 - .55, e * 2.0 + .55, 6.6, .4, 1.55, .25)
        PD.vase(m, F.at([e * 2.0, 8.6], 1.0), 1.1, BRONZE)
        ellipsoid(m, F.at([e * 1.0, 5.5], .6), (.25, .12, .22), STONE)
    m.block(F, -1.5, 1.5, 5.95, 6.9, .55, .9)
    panel(m, F.moved(z=.9), 1.3, 6.1, 6.6, STONE, 61, deep=.06, people=False)
    m.ledge(F, -2.7, 2.7, 6.65, .4, .55, .5)
    m.block(F, -2.6, 2.6, 7.0, 8.4, 0, 1.35)
    m.relief(F.moved(z=1.35), box(-1.6, 7.25, 1.6, 8.05), 0, .05, MARBLE)
    m.ledge(F, -2.65, 2.65, 8.25, .3, 1.35, .15)
    basin(m, box(.3, -1.55, 2.2, 1.55), .25, .55, .4)
    m.lathe(F.at([0, .3], .75), [(.5, 0), (.3, .3), (.28, .9), (.45, 1.3)], 12)
    bowl(m, F.at([0, 0], .75), 1.05, .4, 2.0, .35, STONE, ribs=14)
    m.lathe(F.at([0, 1.9], .75), [(.3, 0), (.17, .3), (.2, 1.0), (.3, 1.15)], 10)
    bowl(m, F.at([0, 0], .75), .6, .25, 3.3, .22, STONE, n=20)
    curtain(m, .61, 1.98, 3.28, tuple(F.at([0, 0], .75)[:2]), .12, .35, 18)
    curtain(m, 1.06, .42, 1.98, tuple(F.at([0, 0], .75)[:2]), .15, .35, 26, 2)
    dolphin(m, F, 0, 3.3, .85, .55, MARBLE)
    figures.put(m, F, "putto", 0, 3.45, .7, 1.75, MARBLE)
    limb(m, F.at([[-.42, 3.6], [-.30, 4.95]], np.array([1.0, .75])), (.02, .02), BRONZE, 5)
    return box(0, -2.7, 1.7, 2.7).union(box(.3, -1.6, 2.25, 1.6))


def cuvier(m, plans):
    """Vigoureux and Feuchère, 1846: Natural History among her animals, at the corner of a house. A lion beside her; the crocodile turns its head, as no crocodile can."""
    F, w = FRONT, 3.05
    body = Polygon([(0, -w), (0, w), (-4.3, -2.3), (-1.1, -5.0), (.25, -3.35)]).buffer(0)
    niche = round_top(2.6, 4.7, 0, 4.0, 8)
    wall(m, F, 0, box(-w, -1, w, 18.6), [niche, *(box(-.6, y, .6, y + 2.1) for y in (12.0, 15.4))], .5)
    alcove(m, F, 0, 4.0, 2.6, 4.7, 0, STONE, 12)
    for y in (12.0, 15.4):
        m.relief(F, box(-.6, y, .6, y + 2.1), -.32, -.3, PAINT)
        for a, b in ((-.52, -.04), (.04, .52)):
            for c, d in ((y + .1, y + .7), (y + .78, y + 1.36), (y + 1.44, y + 2.0)):
                m.relief(F, box(a, c, b, d), -.3, -.29, 2, sides=False)
        m.relief(F, box(-.85, y - .1, .85, y + 2.35).difference(box(-.6, y, .6, y + 2.1)), 0, .1)
        FR.railing(m, F, -.75, .75, y, .9, .1, .15)
    for e in (-1, 1):                                                                              # Ionic pillars, with fishes and shells
        m.block(F, e * 2.05 - .34, e * 2.05 + .34, 3.6, 9.0, 0, .35)
        m.lathe(F.at([e * 2.05, 9.0], .2), [(.36, -.1), (.5, .1), (.5, .3), (.42, .35)], 10)
        m.buds(F.at(np.array([[e * 2.05, y] for y in np.arange(4.4, 8.6, .7)]), .37), (.14, .22, .08))
    m.block(F, -2.6, 2.6, 9.3, 10.1, 0, .4)
    m.ledge(F, -2.75, 2.75, 9.95, .4, .4, .4)
    words(m, F.moved(z=.4), ("A GEORGES CVVIER",), 9.6, .24)
    m.block(F, -2.5, 2.5, 10.4, 11.4, 0, .3)
    m.ledge(F, -2.6, 2.6, 11.3, .25, .3, .2)
    for e in (-1, 1):
        wing(m, F, e * .1, 8.5, .42, .85, e, BRONZE, 45)                                             # an eagle over the niche
    ellipsoid(m, F.at([0, 8.75], .45), (.14, .14, .28), BRONZE)
    # The drum with heads of beasts, the rock, she and her lion.
    drum = half(2.45, 20, .1)
    moulded(m, drum, [(.25, -.6), (.25, .5), (0, .7), (0, 2.6), (.12, 2.7), (.12, 3.0), (.3, 3.2), (.3, 3.5), (0, 3.6)], STONE)
    for k in range(7):
        G = turned(-72 + 24 * k)
        lion_head(m, G, 0, 2.85, 2.5, .42, STONE)
        m.relief(G.moved(z=2.42), round_top(.62, 1.25, 0, .6, 5), 0, .08) if k % 2 else None
        if k % 2:
            lion_head(m, G, 0, 1.25, 2.48, .4, BRONZE, water=(.65, .45))
    rocks(m, [(.9, 0, 3.4, 1.1, .9), (1.2, -.9, 3.4, .8, .6), (1.2, .9, 3.4, .8, .7), (.2, 0, 3.7, 1.0, 1.1)], STONE, 21)
    figures.put(m, F, "seated_gown", -.05, 4.35, .35, 2.75, STONE)
    figures.put(m, turned(40, F.at([.95, 0], .6)[:2]), "lion_lie", 0, 4.1, 0, 1.15, STONE)
    limb(m, F.at([[-1.6, 3.75], [-.9, 3.8], [-.3, 3.72], [.4, 3.85], [.8, 4.0], [.55, 4.15]], np.array([1.4, 1.75, 1.9, 1.9, 1.75, 1.5])), (.05, .14, .18, .16, .12, .05), STONE, 8)
    pool = half(3.45, 22, .1)
    basin(m, pool, .3, .75, .55)
    # The corner of the house above and beside it.
    c = np.array(shapely.geometry.polygon.orient(body).exterior.coords)
    for p, q in zip(c[:-1], c[1:]):
        d = (q - p) / np.hypot(*(q - p))
        if d[1] > .99:
            continue
        G, l = Frame((*((p + q) / 2), 0), (d[1], -d[0], 0)), np.hypot(*(q - p)) / 2
        m.block(G, -l, l, -1, 18.6, -.05, 0)
        m.ledge(G, -l, l, 18.2, .5, 0, .4)
    m.ledge(F, -w, w, 18.2, .5, 0, .4)
    FR.slab(m, body.buffer(.1), 18.7, LEAD)
    inner = shapely.affinity.scale(body, .62, .62, origin=(-2.6, -1.2))
    for (a, b), (e, f) in zip(zip(c[:-1], c[1:]), zip(*(lambda q: (q[:-1], q[1:]))(np.array(shapely.affinity.scale(shapely.geometry.polygon.orient(body), .62, .62, origin=(-2.6, -1.2)).exterior.coords)))):
        n = np.cross([*(b - a), 0], [*(e - a), 3.4])
        m.quads([[(*a, 18.7), (*b, 18.7), (*f, 22.1), (*e, 22.1)]], [n / np.linalg.norm(n)], SLATE)
    FR.slab(m, inner, 22.1, LEAD)
    return shapely.union_all([body, pool.buffer(.05)])


# --- Place Igor-Stravinsky, 1983 -----------------------------------------------------------------------------------------------------

GAY = (SCARLET, MIMOSA, AZURE, PAINT, LEAF)                 # Niki de Saint Phalle's colours


def patched(m, points, radii, colors, n=9, bands=2):
    """A fat tube in many colours, each piece in the next one."""
    c, r = np.array(points, float), np.array(radii, float)
    t = np.linspace(0, len(c) - 1, (len(c) - 1) * 3 + 1)
    c = np.column_stack([np.interp(t, np.arange(len(c)), c[:, k]) for k in range(3)])
    for _ in range(2):                                                                             # rounder than the points
        c[1:-1] = (c[:-2] + 2 * c[1:-1] + c[2:]) / 4
    r = np.interp(t, np.arange(len(r)), r)
    for k, i in enumerate(range(0, len(c) - 1, bands)):
        j = min(i + bands, len(c) - 1)
        limb(m, c[i:j + 1], r[i:j + 1], colors[k % len(colors)], n)


def cog(m, o, axis, r, spokes=6, finish=IRON, w=.05):
    """One of Tinguely's black wheels."""
    n = np.array(axis, float) / np.linalg.norm(axis)
    e = np.cross(n, UP if abs(n[2]) < .8 else [1, 0, 0])
    e /= np.linalg.norm(e)
    g = np.cross(n, e)
    o = np.array(o, float)
    a = np.linspace(0, 2 * math.pi, 21)
    limb(m, o + r * (np.cos(a)[:, None] * e + np.sin(a)[:, None] * g), np.full(21, w), finish, 6)
    for k in range(spokes // 2):
        d = math.cos(k * 2 * math.pi / spokes) * e + math.sin(k * 2 * math.pi / spokes) * g
        limb(m, [o - d * r, o + d * r], (w * .6, w * .6), finish, 5)
    limb(m, [o - n * .16, o + n * .16], (w * 1.8, w * 1.8), finish, 7)


def stravinsky(m, plans):
    """Jean Tinguely and Niki de Saint Phalle, 1983: seven black machines and nine painted figures turn and spray in a shallow basin."""
    pool = slab(17.7, 8.5)
    moulded(m, pool, [(0, -.6), (0, .30), (.05, .36), (.05, .42), (-.75, .42), (-.75, .2)], STEEL, top=False)
    lid(m, PD.grown(pool, -.72), .32, WATER)
    feet = [(-14.5, -5), (-14, 3.5), (-10.5, -1), (-9.5, 5), (-7, -5.5), (-5, 1.5), (-2.5, -3), (-1, 5), (1.5, 0), (3.5, -5.5), (5, 3.5), (7.5, -1.5), (9.5, 5), (10.5, -5), (13, 0), (15, 5)]
    names = ("bird", "key", "spiral", "frog", "elephant", "diagonal", "fox", "heart", "firebird", "death", "snake", "ragtime", "lips", "nightingale", "hat", "life")
    for (x, y), name in zip(feet, names):
        o = np.array([x, y, .3])
        q = lambda *pts: [o + p for p in pts]
        m.lathe(o, [(.62, -.2), (.55, .1), (.3, .35), (0, .4)], 12, IRON)
        spray = [((0, 0, 2.6), (2.2, .6, 0))]
        if name == "firebird":                                                                    # the largest: golden, with a crown of rays
            patched(m, q((0, 0, .3), (0, .15, 1.0), (0, -.1, 1.8), (0, 0, 2.5)), (.30, .42, .36, .20), (MIMOSA, SCARLET, MIMOSA, AZURE), 10)
            ellipsoid(m, o + [0, 0, 2.8], (.42, .42, .42), MIMOSA, 14)
            for k in range(11):
                a = math.radians(-50 + 28 * k)
                d = np.array([0, math.cos(a), math.sin(a)])
                limb(m, q([0, 0, 2.8] + d * .4, [0, 0, 2.8] + d * 1.05), (.12, .02), GAY[k % 4], 6)
            for e in (-1, 1):
                patched(m, q((0, e * .3, 1.7), (.1, e * 1.0, 2.1), (.1, e * 1.5, 1.7), (.1, e * 2.0, 2.2)), (.20, .28, .20, .06), GAY, 8)
        elif name == "snake":
            t = np.linspace(0, 1, 8)
            patched(m, q(*np.column_stack([-1.6 + 3.2 * t, .5 * np.sin(t * 9), .9 + .8 * np.sin(t * 11 + 1)])), np.linspace(.12, .30, 8), GAY, 9, 1)
            ellipsoid(m, q((1.7, .2, 1.1))[0], (.38, .30, .26), SCARLET, 12)
        elif name == "spiral":
            t = np.linspace(0, 4.5 * math.pi, 30)
            patched(m, q(*np.column_stack([.62 * np.cos(t), .62 * np.sin(t), .4 + 2.5 * t / t[-1]])), np.linspace(.20, .10, 30), GAY, 8, 3)
        elif name == "elephant":
            ellipsoid(m, o + [0, 0, 1.1], (.95, .75, .72), AZURE, 14)
            for e in (-1, 1):
                ellipsoid(m, o + [.35, e * .85, 1.35], (.14, .55, .60), (MIMOSA, SCARLET)[e > 0], 12)
                ellipsoid(m, o + [.75, e * .35, 1.45], (.10, .13, .13), PAINT, 8)
            patched(m, q((.85, 0, 1.1), (1.5, 0, .9), (1.9, 0, 1.4), (2.0, 0, 2.1)), (.30, .22, .16, .12), (AZURE, PAINT, SCARLET), 9)
            spray = [((2.0, 0, 2.2), (3.6, 0, 0))]
        elif name == "heart":
            for e in (-1, 1):
                limb(m, q((0, 0, .5), (0, e * .55, 1.3), (0, e * .62, 1.9), (0, e * .30, 2.15), (0, 0, 1.75)), (.18, .42, .42, .32, .25), SCARLET, 12)
        elif name == "lips":
            for e, z in ((1, 1.35), (-1, 1.0)):
                limb(m, q((0, -1.0, 1.18), (.15, -.45, z + .16 * e), (.2, 0, z + .08 * e), (.15, .45, z + .16 * e), (0, 1.0, 1.18)), (.06, .24, .22, .24, .06), SCARLET, 10)
        elif name == "hat":
            patched(m, q((0, 0, .5), (0, 0, 1.1), (.1, 0, 1.8), (.45, 0, 2.6)), (.85, .55, .30, .06), (MIMOSA, AZURE, SCARLET, PAINT), 14)
            ellipsoid(m, o + [.5, 0, 2.7], (.16, .16, .16), SCARLET)
        elif name in ("bird", "nightingale"):
            c = (SCARLET, MIMOSA, AZURE) if name == "bird" else (LEAF, MIMOSA, PAINT, SCARLET)
            patched(m, q((-.9, 0, .8), (-.3, 0, 1.1), (.3, 0, 1.4), (.7, 0, 2.0)), (.10, .48, .50, .28), c, 11)
            ellipsoid(m, o + [.8, 0, 2.3], (.32, .28, .28), c[1], 12)
            limb(m, q((1.05, 0, 2.3), (1.45, 0, 2.2)), (.12, .02), MIMOSA, 6)
            for e in (-1, 1):
                limb(m, q((.1, e * .45, 1.4), (-.3, e * 1.1, 1.8), (-.8, e * 1.25, 1.6)), (.12, .24, .05), c[0], 8)
        elif name == "death":
            ellipsoid(m, o + [0, 0, 1.9], (.42, .36, .46), PAINT, 14)
            for e in (-1, 1):
                ellipsoid(m, o + [.34, e * .15, 1.95], (.10, .10, .12), IRON, 8)
            limb(m, q((0, 0, .3), (0, 0, 1.5)), (.07, .07), IRON, 6)
            cog(m, o + [-.3, .3, 1.0], (0, 1, .2), .6)
        else:                                                                                     # the black machines: wheels, rods, a nozzle that swings
            k = names.index(name)
            g = np.random.default_rng(k)
            limb(m, q((0, 0, .2), (.05, 0, 1.6), (.2, 0, 2.1)), (.09, .08, .06), IRON, 7)
            cog(m, o + [0, .22, 1.45], (0, 1, 0), g.uniform(.55, .85), 8)
            cog(m, o + [.45, -.2, .95], (.2, 1, 0), g.uniform(.35, .5), 6)
            cog(m, o + [-.5, .1, 1.1], (.5, 1, .2), g.uniform(.3, .45), 6)
            if name == "key":                                                                     # a treble clef
                t = np.linspace(0, 1, 26)
                a = 2.6 * math.pi * t
                r = .12 + .55 * t
                p = np.column_stack([r * np.cos(a) * .9, np.zeros(26), 1.35 + r * np.sin(a) * .9])
                limb(m, q(*p), np.full(26, .07), IRON, 6)
                limb(m, q((0, 0, .5), (.12, 0, 1.6), (.3, 0, 2.7), (.0, 0, 3.1), (-.2, 0, 2.5), (.1, 0, 1.9)), np.full(6, .07), IRON, 6)
            elif name == "diagonal":
                limb(m, q((-1.5, 0, .7), (1.6, 0, 2.5)), (.06, .05), IRON, 6)
                cog(m, o + [1.3, .1, 2.3], (0, 1, 0), .5)
            else:
                a = g.uniform(0, 6.28, 4)
                for j, t in enumerate(a):
                    limb(m, q((0, 0, 1.2 + .2 * j), (.8 * math.cos(t), .6 * math.sin(t), 1.5 + .3 * j), (1.3 * math.cos(t), 1.0 * math.sin(t), 1.2 + .4 * j)), (.05, .045, .03), IRON, 5)
        for p, e in spray:
            jet(m, o + p, o + e, .5, .02, 8)
    return pool.buffer(.05)


# --- The gardens of the Trocadéro, 1937 ------------------------------------------------------------------------------------------------

def varsovie(m, plans):
    """Carlu, Boileau and Azéma with the engineers Expert, 1937: from the head of a long basin twenty cannons shoot towards the Seine, columns and arcs of water stand along its sides."""
    canal, end = box(-36.5, -12.4, 53.6, 12.1), shapely.affinity.translate(Polygon(half(19.6, 30)), 53.4, 0)
    low = shapely.union(canal, end).buffer(0)
    arms = shapely.union_all([box(-46.3, -30.3, -36.4, 30.0), box(-64.4, -24.4, -52.4, -11.9), box(-64.4, 11.6, -52.4, 23.4), box(-57.4, -12.2, -52.4, 11.9), box(-52.5, -16.3, -46, 16.3)])
    z0, z1 = -.05, 4.0                                                                             # above the lawns beside the canal; above the canal
    ring = low.difference(low.buffer(-.8, join_style="mitre"))
    TW.floor(m, ring, -2.6, z0 + .42, STONE)
    lid(m, low.buffer(-.78), z0 + .2, WATER)
    # The head: a terrace of water, that runs over its front in three steps.
    TW.floor(m, arms.difference(arms.buffer(-.7, join_style="mitre")), -2.0, z1 + .45, STONE)
    TW.floor(m, arms.buffer(-.65, join_style="mitre"), -1.0, z1 + .1, STONE)
    lid(m, arms.buffer(-.68, join_style="mitre"), z1 + .3, WATER)
    F = FRONT.moved(z=-36.45)
    for k in range(3):
        a, z = 1.5 + 1.5 * k, z1 - .9 - 1.0 * k
        m.block(F, -12.3, 12.0, -1, z, 0, a)
        m.block(F, -12.2, 11.9, z, z + .02, 0, a - .03, WATER)
        PD.falls(m, F, -12.2, 11.9, z - 1.0, z, a, k, .8)
    PD.falls(m, F, -12.2, 11.9, z1 - .9, z1 + .4, .02, 7, .8)
    # The battery.
    deck = box(-50.0, -6.5, -38.0, 6.5)
    TW.floor(m, deck, z1, z1 + 1.5, STONE)
    for j in range(2):
        for v in np.linspace(-5.4, 5.4, 10):
            u = -39.5 - 5.0 * j
            limb(m, [(u - 2.6, v, z1 + 1.5), (u, v, z1 + 3.2)], (.20, .17), PAINT, 8)
            m.block(FRONT, v - .12, v + .12, z1 + 1.4, z1 + 2.6, u - 1.2, u - .9, PAINT)
            if j == 0:
                jet(m, (u, v, z1 + 3.2), (12.0 + 4 * math.cos(v), v * 1.15, z0 + .2), 9.0, .07, 15, 3.6)
    # Columns of foam on the terrace, small ones along both sides of the canal, arcs over it.
    for e in (-1, 1):
        for u, v, h in ((-41.4, 27, 4.5), (-41.4, 23, 5.5), (-41.4, 19, 6.5), (-41.4, 15, 7.5), (-49.5, 14, 6.5), (-58.4, 14, 4.0), (-58.4, 21, 4.0)):
            m.lathe((u, e * v, z1), [(.9, 0), (1.2, .5), (1.2, .65), (0, .66)], 16, STONE)
            plume(m, (u, e * v, z1 + .6), h, .10)
        for u in np.arange(-30, 52, 5.8):
            plume(m, (u, e * 10.2, z0 + .2), 3.4, .05)
        for u in np.arange(-27, 50, 11.6):
            jet(m, (u, e * 11.0, z0 + .3), (u, e * 2.2, z0 + .2), 3.6, .05, 11, 2.0)
        # Two groups of animals in gilded bronze: horses with a dog by Guyot, a bull with a deer by Jouve.
        o = np.array([-60.5, e * 17.5, 0])
        B = turned(0, o[:2])
        pedestal(m, slab(1.9, 1.3, 0, o[:2]), z1 + .2, z1 + 1.5, STONE, .1, .3, .25, low=z1 - 1)
        if e > 0:
            figures.put(m, B, "horse_stand", -.45, z1 + 1.5, 0, 2.3, GOLD, turn=8)
            figures.put(m, B, "horse_walk", .55, z1 + 1.5, -.1, 2.4, GOLD, turn=-6)
        else:
            _bull(m, B, z1 + 1.5, 1.3)
    walls = [low.buffer(.05), arms.buffer(.05), box(-36.5, -12.4, -31.5, 12.1)]
    return shapely.union_all(walls).buffer(.01)


def _bull(m, F, z, s):
    p = lambda *q: np.array([F.at([a * s, z + b * s], c * s) for a, b, c in q])
    r = lambda *q: np.array(q) * s
    limb(m, p((0, 1.15, -1.2), (0, 1.18, -.8), (0, 1.12, -.1), (0, 1.25, .6), (0, 1.45, 1.0), (0, 1.35, 1.35)), r(.28, .42, .44, .50, .42, .26), GOLD, 12)
    limb(m, p((0, 1.40, 1.25), (0, 1.25, 1.6), (0, 1.02, 1.9)), r(.26, .22, .14), GOLD, 10)
    for e in (-1, 1):
        limb(m, p((e * .12, 1.45, 1.45), (e * .42, 1.52, 1.5), (e * .55, 1.80, 1.62)), r(.08, .06, .015), GOLD, 7)
        limb(m, p((e * .16, 1.38, 1.38), (e * .38, 1.30, 1.34)), r(.08, .02), GOLD, 6)
        limb(m, p((e * .24, .95, .75), (e * .24, .5, .80), (e * .24, .05, .78)), r(.19, .10, .11), GOLD, 8)
        limb(m, p((e * .24, 1.0, -1.0), (e * .25, .55, -.85), (e * .25, .05, -1.05)), r(.26, .11, .11), GOLD, 8)
    limb(m, p((0, 1.4, -1.45), (.08, 1.0, -1.65), (.05, .5, -1.6)), r(.05, .04, .08), GOLD, 6)


def golden_figures(m, plans):
    """Eight women in gilded bronze on the terrace between the two halves of the Palais de Chaillot: Flora, Pomona, the Morning, Youth, the Countryside, the Gardens, the Birds, the Fruit."""
    solids = []
    for k, (u, e) in enumerate((u, e) for u in (-16.0, -5.3, 5.3, 16.0) for e in (-1, 1)):
        G = turned(-90 * e, (u, e * 22.3))
        shape = slab(.62, .62, 0, (u, e * 22.3))
        moulded(m, shape, [(0, -.5), (0, 1.25), (-.05, 1.3)], STONE)
        figures.put(m, G, ("gown_rest", "nymph_urn", "gown_raise", "caryatid", "gown_step", "nymph_globe", "nymph_urn", "gown_rest")[k], 0, 1.3, 0, 2.3, GOLD, flip=k > 3)
        solids.append(shape.buffer(.02))
    return shapely.union_all(solids)


# --- The Place de la Concorde --------------------------------------------------------------------------------------------------------

def _sea(m, x, y, luck):
    """One of Hittorff's two fountains, 1840: three basins, six figures who sit around the shaft on ships' bows, and six nereids and tritons in the water, whose fish spout."""
    at = np.array([x, y, 0.0])
    rim = circle(8.45, 48, (x, y))
    basin(m, rim, .55, 1.12, .78)
    moulded(m, PD.grown(rim, .22), [(0, -.6), (0, .14), (-.18, .2)], STONE, top=False)
    F_ = lambda a, r: Frame(at + np.array([math.cos(a), math.sin(a), 0]) * r, (math.cos(a), math.sin(a), 0))
    for k in range(36):                                                                             # round fields in the wall, and a post with a pine cone after every sixth
        a = (k + .5) * math.pi / 18
        F = F_(a, 8.45)
        if k % 6 == 0:
            m.block(F, -.62, .62, .2, 1.12, -.5, .16)
            m.block(F, -.70, .70, 1.12, 1.22, -.62, .24)
            m.lathe(F.at([0, 1.22], -.19), [(.62, 0), (.60, .08), (.36, .16), (.22, .26), (.24, .32), (.20, .55), (.08, .72), (0, .76)], 10, BRONZE)
        else:
            m.relief(F, box(-.60, .30, .60, .92).difference(disc(0, .61, .22, 6)), -.03, .04)
    # The foot: six bows with their scrolls, and a green ledge between them.
    m.lathe(at, [(2.55, .3), (2.55, .95), (2.35, 1.10), (1.55, 1.25), (1.35, 1.5), (.95, 1.55), (.78, 1.8), (.72, 3.2), (.95, 3.35)], 24, BRONZE)
    for k in range(12):                                                                             # the flutes of the shaft
        a = k * math.pi / 6
        d = np.array([math.cos(a), math.sin(a), 0])
        limb(m, [at + d * .78 + UP * 1.7, at + d * .74 + UP * 3.2], (.085, .085), BRONZE, 5)
    sitting = ("seated_nude", "seated_gown", "seated_raise") if luck else ("seated_gown", "seated_nude", "seated_raise")
    for k in range(6):
        a = k * math.pi / 3 + math.pi / 6
        F = F_(a, 0.0)
        for e in (-1, 1):                                                                          # the hull runs out into a scroll
            limb(m, F.at([[e * .55, .75], [e * .42, .80], [e * .20, .95], [0, 1.30]], np.array([2.2, 2.75, 3.15, 3.45])), (.34, .30, .22, .13), BRONZE, 7)
        limb(m, F.at([[0, 1.25], [0, 1.55], [0, 1.62], [0, 1.45], [0, 1.35]], np.array([3.40, 3.50, 3.30, 3.16, 3.30])), (.13, .12, .10, .08, .05), BRONZE, 7)
        lion_head(m, F, 0, .82, 3.08, .42, BRONZE)
        m.block(F, -.50, .50, 1.1, 1.62, .7, 1.5, BRONZE)
        figures.put(m, F, sitting[k % 3], 0, 1.12, 1.35, 2.35, BRONZE, flip=k > 2)
        G = F_(a + math.pi / 6, 0.0)
        dolphin(m, G, 0, 1.0, 1.75, 1.0)
        jet(m, G.at([0, 1.25], 2.2), G.at([0, .8], 4.1), .25, .03, 6, 1.6)
    # The large bowl with its masks, the four children with their swans, the small bowl, the cone.
    bowl(m, at, 3.35, 1.0, 4.25, .95, BRONZE, .16, 48, True, 24)
    for k in range(12):
        a = k * math.pi / 6
        F = F_(a, 3.2)
        ellipsoid(m, F.at([0, 3.92], .06), (.13, .13, .17), BRONZE)
    curtain(m, 3.35, .8, 4.2, (x, y), .35, .13, 56, luck)
    m.lathe(at, [(.75, 4.1), (.62, 4.5), (.42, 4.8), (.38, 6.0), (.55, 6.25)], 12, BRONZE)
    for k in range(4):
        F = F_(k * math.pi / 2 + .4, 0.0)
        figures.put(m, F, "putto", 0, 4.25, .75, 1.75, BRONZE, flip=k % 2 == 1)
        G = F_(k * math.pi / 2 + .4 + math.pi / 4, 0.0)
        limb(m, G.at([[0, 4.3], [0, 4.55], [0, 4.95], [0, 5.25], [0, 5.2]], np.array([.75, 1.0, .92, 1.02, 1.18])), (.20, .24, .09, .08, .03), BRONZE, 6)
        for e in (-1, 1):
            wing(m, G, e * .16, 4.45, .95, .7, e, BRONZE, 20)
    bowl(m, at, 1.90, .62, 6.95, .5, BRONZE, .10, 36, True, 18)
    curtain(m, 1.90, 4.25, 6.9, (x, y), .18, .11, 40, luck + 5)
    m.lathe(at, [(.62, 6.9), (.55, 7.2), (.30, 7.3), (.26, 7.55), (.62, 7.72), (.70, 7.85), (.55, 7.95), (.30, 8.0)], 14, BRONZE)
    m.lathe(at, [(.30, 7.98), (.38, 8.15), (.36, 8.4), (.22, 8.65), (0, 8.8)], 10, BRONZE)
    plume(m, at + UP * 8.75, .55, .05)
    for k in range(6):                                                                               # those in the water; the fish in their arms spouts up into the large bowl
        a = k * math.pi / 3
        F = Frame(at + np.array([math.cos(a), math.sin(a), 0]) * 5.75, (-math.cos(a), -math.sin(a), 0))
        figures.put(m, F, "nymph_urn" if k % 2 else "hercules", 0, -.15, 0, 2.75, BRONZE, flip=k > 2)
        for e in (-1, 1):                                                                          # the tail of one of them
            limb(m, F.at([[0, .75], [e * .35, .95], [e * .75, .85], [e * .95, 1.25], [e * 1.15, 1.5]], np.array([-.1, -.35, -.45, -.4, -.35])), (.26, .24, .17, .10, .03), BRONZE, 7)
        dolphin(m, F.moved(z=.42), 0, 1.15, 0, .95)
        jet(m, F.at([0, 2.15], .55), at + np.array([math.cos(a), math.sin(a), 0]) * 2.6 + UP * 4.25, 1.55, .035, 9, 1.9)
    return PD.grown(rim, .22)


def concorde_fountains(m, plans):
    return shapely.union_all([_sea(m, x, 0.0, k) for k, x in enumerate((-63.9, 63.9))])


# The eight towns: where their houses stand, which way their doors look (degrees from the east).
TOWNS = {"LILLE": (650312.26, 6863119.82, 181.4), "STRASBOURG": (650313.35, 6863082.2, 181.4), "LYON": (650235.96, 6862925.31, 125.5),
         "MARSEILLE": (650205.38, 6862903.20, 125.5), "BORDEAUX": (650083.53, 6862963.31, 1.5), "NANTES": (650082.64, 6863000.90, 1.5),
         "BREST": (650159.89, 6863157.81, -54.2), "ROUEN": (650190.59, 6863179.84, -54.2)}


def concorde_towns(m, plans):
    """Gabriel's eight guard houses of 1755 at the ends of the balustrades, with the towns that Hittorff put on them in 1838."""
    x0, y0, turn = PLACES["concorde_towns"][:3]
    solids = []
    for k, (name, (x, y, angle)) in enumerate(TOWNS.items()):
        a = math.radians(turn)
        dx, dy = x - x0, y - y0
        o = (dx * math.cos(a) + dy * math.sin(a), -dx * math.sin(a) + dy * math.cos(a))
        b, h = 2.35, 4.55
        plan = slab(b, b, 0, o)
        plan = shapely.affinity.rotate(plan, angle - turn, origin=o)
        moulded(m, plan, [(.22, -.8), (.22, .95), (.16, 1.05), (0, 1.12)], STONE, top=False)
        door = box(-.72, .05, .72, 3.0)
        for j in range(4):
            F = turned(angle - turn + 90 * j, o).moved(z=b)
            holes = [door] if j == 0 else []
            wall(m, F, 0, box(-b, 1.0 if j else -.5, b, h), holes, .35)
            if j == 0:                                                                                # a door with panels, below a hood on two brackets
                G = F.moved(z=.23)
                m.block(G, -1.05, -.72, 0, 1.12, -.25, 0)
                m.block(G, .72, 1.05, 0, 1.12, -.25, 0)
                m.relief(F, door, -.36, -.30, CAST, sides=False)
                for e in (-1, 1):
                    for y0_, y1_ in ((.25, .95), (1.1, 1.75), (1.9, 2.8)):
                        m.relief(F, box(e * .37 - .26, y0_, e * .37 + .26, y1_).difference(box(e * .37 - .18, y0_ + .08, e * .37 + .18, y1_ - .08)), -.30, -.26, CAST)
                m.relief(F, door.buffer(.24, join_style="mitre").difference(door).intersection(box(-9, 1.1, 9, 9)), 0, .10)
            elif j in (1, 3):                                                                       # a medallion in a wreath
                ring = shapely.affinity.scale(disc(0, 2.55, 1.0, 10), .78, 1.0, origin=(0, 2.55))
                m.relief(F, ring.difference(shapely.affinity.scale(ring, .84, .87, origin=(0, 2.55))), 0, .13)
                PD.bust(m, F.moved(z=.02), 0, 2.05, .05, 1.05, "gown_rest", STONE)
                m.buds(F.at([[.78 * math.sin(t), 2.55 + math.cos(t)] for t in np.linspace(.25, 2 * math.pi - .25, 22)], .12), (.13, .13, .07), STONE)
            else:
                m.relief(F, box(-.95, 1.3, .95, 3.4).difference(box(-.85, 1.4, .85, 3.3)), 0, .05)
            for e in (-1, 1):                                                                      # corners cut in courses
                m.block(F, *sorted((e * b, e * (b - .55))), 1.12, h - .45, 0, .07)
                m.block(F, e * 1.30 - .13, e * 1.30 + .13, 3.45, 4.15, 0, .34)
                m.block(F, e * 1.30 - .10, e * 1.30 + .10, 3.10, 3.45, 0, .18)
            t = np.linspace(-1, 1, 15)                                                               # the hood: a flat arch over the middle of each side
            w = 1.72
            arch = Polygon([*np.column_stack([t * w, 4.12 + .86 * (1 - t ** 2)]), *np.column_stack([t[::-1] * (w - .02), 3.94 + .72 * (1 - t[::-1] ** 2)])]).buffer(0)
            m.relief(F, Polygon([*np.column_stack([t * w, 4.1 + .80 * (1 - t ** 2)]), (w, 3.9), (-w, 3.9)]).buffer(0), -.4, .06, STONE, back=True)
            m.relief(F, arch, 0, .55, STONE, back=True)
            for e in (-1, 1):
                m.ledge(F, *sorted((e * w, e * (b + .0))), 4.1, .24, 0, .34)
        # The roof climbs in a hollow curve to the block with the name, carved with garlands; there she sits, a wall for a crown.
        c = lambda r, z: np.column_stack([shapely.affinity.rotate(slab(r, r, 0, o), angle - turn, origin=o).exterior.coords[:4], np.full(4, z)])
        rings = [c(b + .1, 4.30), c(b - .25, 4.55), c(1.75, 4.85), c(1.45, 5.30), c(1.36, 5.75), c(1.36, 6.25), c(1.50, 6.34), c(1.50, 6.50), c(1.38, 6.52)]
        for A, B in zip(rings[:-1], rings[1:]):
            q = np.stack([A, np.roll(A, -1, axis=0), np.roll(B, -1, axis=0), B], axis=1)
            n = np.cross(q[:, 1] - q[:, 0], q[:, 2] - q[:, 0])
            if (n[:, :2] * (q[:, 0, :2] - o)).sum() < 0:
                q, n = q[:, ::-1], -n
            m.quads(q, n / np.linalg.norm(n, axis=1)[:, None], STONE)
        lid(m, Polygon(rings[-1][:, :2]), 6.52)
        F = turned(angle - turn, o)
        words(m, F.moved(z=1.36), (name,), 5.92, .24, .012, STONE)
        for j in range(4):
            G = turned(angle - turn + 90 * j, o).moved(z=1.40)
            m.buds(G.at([[t * 1.0, 5.62 - .22 * (1 - t ** 2)] for t in np.linspace(-1, 1, 11)], .02), (.12, .10, .09), STONE)
        m.block(F, -.85, .85, 6.5, 7.05, -.95, .45)
        for e in (-1, 1):
            limb(m, F.at([[e * .95, 6.68], [e * .95, 6.68]], np.array([-.7, .75])), (.2, .2), STONE, 8)            # cannon and rudders lie beside her
        figures.put(m, F, "seated_gown", 0, 6.55, -.15, 3.15, STONE, flip=k % 2 == 1)
        p = figures.shape("seated_gown")[0].reshape(-1, 3) * (3.15 / figures.TALL)
        top = p[p[:, 1] > p[:, 1].max() - .22]
        head = F.at([top[:, 0].mean() * (-1 if k % 2 else 1), 6.55 + top[:, 1].max() - .15], -.15 + top[:, 2].mean())
        m.lathe(head, [(.17, -.05), (.20, .0), (.20, .16), (.17, .16), (.17, .1), (0, .1)], 8, STONE)
        solids.append(shapely.affinity.rotate(slab(b + .22, b + .22, 0, o), angle - turn, origin=o))
    return shapely.union_all(solids)


# In the axes of the square, read from the shadows in the photo of 2008; the pedestals stand in the survey.
ROSTRAL = [(u * e, v * s) for u, v in ((122.9, 24.6), (112.7, 73.9), (98.9, 81.5)) for e in (-1, 1) for s in (-1, 1)] + [(30.6, 86.2), (-28.9, 86.1), (17.0, -84.3), (-13.2, -83.9), (51.3, -84.2), (-49.1, -84.5)]


def concorde_columns(m, plans):
    """Hittorff's columns of cast iron with the bows of ships, 1838: a lantern hangs on either side."""
    solids = []
    for u, v in ROSTRAL:
        o = (u, v)
        turn = 0.0 if abs(abs(u) - 122.9) > 1 else 90.0
        if abs(abs(u) - 112.7) < 1 or abs(abs(u) - 98.9) < 1:
            turn = math.degrees(math.atan2(-7.6 * math.copysign(1, u * v), 13.8))
        shape = shapely.affinity.rotate(slab(.74, .74, 0, o), turn, origin=o)
        pedestal(m, shape, 0, 2.05, STONE, .10, .35, .30, -.6)
        at = np.array([u, v, 0.0])
        m.lathe(at, [(.62, 2.05), (.62, 2.18), (.52, 2.30), (.56, 2.40), (.44, 2.50), (.42, 4.55), (.50, 4.62), (.50, 4.76), (.36, 4.86), (.30, 7.75), (.36, 7.82), (.33, 7.90), (.36, 8.1), (.52, 8.35), (.56, 8.5), (.40, 8.52), (.22, 8.62),
                         (.26, 8.8), (.40, 8.95), (.40, 9.05), (.18, 9.15), (.12, 9.3), (.19, 9.45), (.12, 9.62), (0, 9.7)], 16, CAST)
        for k in range(12):
            d = np.array([math.cos(k * math.pi / 6), math.sin(k * math.pi / 6), 0])
            limb(m, [at + d * .345 + UP * 4.9, at + d * .295 + UP * 7.7], (.045, .04), CAST, 4)
        F = turned(turn - 90, o)
        for e in (-1, 1):
            H = Frame(at, F.r * e)
            for z, s in ((3.05, 1.0), (5.35, .72)):                                                     # bows, one pair above the other
                for q in (-1, 1):
                    limb(m, H.at([[q * .17 * s, z], [q * .15 * s, z + .02], [q * .08 * s, z + .10 * s], [0, z + .38 * s]], np.array([.25, .55, .85, 1.06]) * (.45 + .55 * s)), np.array([.20, .18, .13, .06]) * s, CAST, 6)
                limb(m, H.at([[0, z - .12 * s], [0, z - .14 * s]], np.array([.6, 1.12]) * (.45 + .55 * s)), np.array([.09, .03]) * s, CAST, 5)
            limb(m, H.at([[0, 4.65], [0, 4.45], [0, 4.55], [0, 4.80]], np.array([.40, .75, 1.10, 1.22])), (.05, .05, .045, .04), CAST, 6)       # the arm and its lantern
            c = H.at([0, 4.80], 1.22)
            m.lathe(c, [(.05, 0), (.14, .06), (.16, .12)], 6, CAST)
            m.lathe(c, [(.16, .12), (.27, .66)], 6, LANTERN)
            for k in range(6):
                d = np.array([math.cos(k * math.pi / 3), math.sin(k * math.pi / 3), 0])
                limb(m, [c + d * .165 + UP * .12, c + d * .275 + UP * .66], (.014, .014), CAST, 4)
            m.lathe(c, [(.31, .66), (.31, .72), (.18, .88), (.07, .98), (.09, 1.05), (0, 1.16)], 6, CAST)
        solids.append(shapely.affinity.rotate(slab(.84, .84, 0, o), turn, origin=o))
    return shapely.union_all(solids)


# --- Where they stand ---------------------------------------------------------------------------------------------------------------

PD_FLOWER = 18                    # scarlet, as geraniums are
PLACES = {          # x, y (Lambert 93), the way it looks (degrees from the east), the ground (m above the sea)
    "saint_michel": (651841.9, 6861659.6, 56.1, 34.7), "palmier": (652108.8, 6862138.2, -98.0, 36.2), "innocents": (652166.7, 6862487.1, -21.0, 35.6), "quatre_parties": (651325.8, 6860320.5, 90.0, 55.7),
    "medicis": (651513.0, 6861093.2, 177.8, 44.3), "moliere": (651336.2, 6863035.8, 50.4, 36.0), "saisons": (650479.2, 6861838.6, 57.0, 35.3), "louvois": (651408.4, 6863308.3, 72.0, 36.5),
    "malraux": (651213.9, 6862831.9, 150.0, 33.95), "eboue": (655653.2, 6860120.0, 0.0, 51.1), "hugo": (647576.6, 6863530.7, 0.0, 58.1), "rondpoint": (649385.0, 6863429.0, 0.0, 33.3),
    "stravinsky": (652419.4, 6862356.7, 62.0, 36.45), "varsovie": (647904.8, 6862585.1, -45.0, 40.45), "golden_figures": (647772.0, 6862717.0, -45.3, 60.7),
    "gavarni": (651415.2, 6864468.7, -110.0, 41.4), "mars": (648816.8, 6862263.2, 117.0, 32.1), "vierge": (652405.4, 6861587.8, -60.0, 35.6), "moncey": (650677.1, 6865044.0, 95.0, 59.4),
    "marly_north": (650056.0, 6863156.0, -26.0, 33.0), "marly_south": (650034.8, 6863105.5, -26.0, 32.7), "gaillon": (651168.0, 6863427.0, -90.0, 33.2), "cuvier": (652665.0, 6860632.9, -135.0, 41.8),
    "concorde_fountains": (650197.9, 6863041.4, 63.4, 33.0), "concorde_towns": (650197.9, 6863041.4, 63.4, 32.8), "concorde_columns": (650197.9, 6863041.4, 63.4, 32.8),
    **{"vosges_fountain_" + k: (x, y, a, g) for k, x, y, a, g in (("nw", 653428.4, 6861951.4, -15.0, 35.56), ("ne", 653480.5, 6861938.0, -15.0, 35.63), ("sw", 653414.7, 6861899.5, -15.0, 35.75), ("se", 653466.5, 6861885.9, -15.0, 35.60))},
}
AGAINST = {"saint_michel"}                 # as wide and as high as the house behind: its windows must go (laid_bare in bake.py)
HOUSES = {"moliere": ("0000000253245830",), "saisons": ("0000000241934283", "0000000241934291"), "cuvier": ("0000000241932566",)}          # what the survey has there
PLACES = {k: (*v, HOUSES.get(k, ())) for k, v in PLACES.items()}


def build(name, homes, survey, part=0):
    return PA.placed(PLACES[name], vosges_fountain if name.startswith("vosges_") else globals()[name], homes, survey, part)
