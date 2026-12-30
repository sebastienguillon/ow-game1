"""Churches for bake.py that no line of sizes can describe: Notre-Dame de l'Assomption, Saint-Joseph des Carmes, the Chapelle expiatoire, Saint-Alexandre-Nevsky,
Saint-Louis d'Antin with the front of the Lycée Condorcet, the Oratoire and the synagogue in Rue de la Victoire.

Ground plans are those of the register, heights those of the laser scan, the fronts are read from photos. They use the tools of churches_parish.py and fronts.py.
Local coordinates (m): u points out of the main front, v to its left (seen from inside), z up from the street.
"""
import math

import numpy as np
import shapely
from shapely.geometry import Point, Polygon, box

import churches_parish as CP
import figures
import fronts as FR
import louvre as LV
import palaces as PA
from churches import GOLD, SLATE, between, plane, round_top, tent
from churches_parish import beam_on, cross_on, hood, pillar, swag
from fronts import figure, filling, slab, walls
from monuments import steps
from monuments import ROSE as TILE_ROSE
from monuments_south import AZURE, TURF
from monuments_west import shell
from notre_dame import DARK, GLASS, IRON, LEAD, STONE, UP, WOOD, Frame, disc, wall
from palaces import FLAT, VERDIGRIS
from towers import frieze

USES = (figures, FR, CP)
GREEN = LV.BRONZE


def around(m, u, v, r, n, turn=0.0):
    """n boards around a round wall, each with its angle."""
    for k in range(n):
        a = turn + 2 * math.pi * k / n
        d = np.array([math.cos(a), math.sin(a), 0])
        yield k, Frame(np.array([u, v, 0]) + d * r, d)


def flat_pillar(m, F, x, w, y0, y1, out, z=0.0, finish=STONE, leaves=True):
    """A pillar in a wall, with the leaves of a Corinthian head."""
    m.block(F, x - w * .62, x + w * .62, y0, y0 + w * .55, z, z + out + .08, finish)
    m.block(F, x - w / 2, x + w / 2, y0 + w * .55, y1 - w * 1.1, z, z + out, finish)
    m.block(F, x - w * .66, x + w * .66, y1 - w * .16, y1, z, z + out + .16, finish)
    if leaves:
        q = np.array([[x + s * w * .32, y1 - w * h] for h in (.86, .5) for s in (-1, 0, 1)])
        m.block(F, x - w * .46, x + w * .46, y1 - w * 1.1, y1 - w * .16, z, z + out, finish)
        m.buds(F.at(q, z + out), (w * .19, w * .12, w * .24), finish)
        m.buds(F.at([[x - w * .56, y1 - w * .28], [x + w * .56, y1 - w * .28]], z + out + .04), (w * .14, w * .12, w * .14), finish)
    else:
        m.block(F, x - w * .56, x + w * .56, y1 - w * .5, y1 - w * .16, z, z + out + .07, finish)


# --- Notre-Dame de l'Assomption, 1676: a dome much too large for its porch, "le sot dôme" ----------------------------------------------------------

def assomption(m, plans):
    whole = shapely.union_all(list(plans.values()))
    u, v, r, c = 2.6, -4.8, 12.0, -4.1                                                           # the dome; the middle of the porch
    front = 13.6
    porch = box(front, c - 6.3, front + 5.0, c + 6.3)
    whole = whole.difference(box(front, -99, 99, 99)).union(box(front - 3, c - 6.3, front, c + 6.3))
    middle = whole.intersection(box(-99, c - 6.3, 99, c + 6.3))
    wings = dict(pitch=4.4, rows=[dict(y=1.0, high=3.0, wide=1.5, fill="door", every=2), dict(y=1.6, high=2.2, wide=1.2, every=2, start=1), dict(y=5.9, high=2.4, wide=1.5, fill="fine")],
        order=[(.8, 9.4, .7, .18, "flat")], ledges=[(4.7, .3, .16), (9.4, .7, .15), (10.6, .6, .55)])
    shell(m, [(whole.difference(middle.buffer(.01)), 11.2, [(.4, 11.4), (1.7, 14.4), (4.0, 14.9)], walls(m, lambda *_: wings)), (middle, 11.2, FLAT, walls(m, lambda *_: dict(ledges=[(10.6, .6, .3)])))])
    F = Frame((front, c, 0), (1, 0, 0))
    base, high, z = 1.45, 8.0, 4.4
    # The porch: twice three columns with a wider gap for the door, two more behind each corner.
    m.block(F, -6.5, 6.5, -1.5, base, -.2, 5.2)
    steps(m, F, -6.9, 6.9, 8.3, 5.2, 0, base, 9)
    for s in (-1, 1):
        for x in (1.75, 3.75, 5.7):
            pillar(m, F.at([s * x, base], z), .47, high)
        for w in (2.45, .35):
            pillar(m, F.at([s * 5.7, base], w), .47, high)
        G = Frame(F.at([s * 6.2, 0], 2.4), F.r * s)
        beam_on(m, G, -2.45, 2.45, base + high, base + high + 1.9, 0, kind="plain", z_back=-.95)
        FR.crown(m, F, "flat", s * 3.7, 5.4, 1.5, .1)
        m.relief(F, box(s * 3.7 - .7, 2.6, s * 3.7 + .7, 5.2), .1, .16, DARK, sides=False)
    beam_on(m, F, -6.2, 6.2, base + high, base + high + 1.9, z + .5, kind="plain", z_back=z - .45)
    slab(m, porch.buffer(-.3), base + high + .1, up=False)
    hood(m, F, 0, base + high + 1.9, 7.0, 2.5, z + .6, thick=.8, crest=False)
    FR.gable_roof(m, (front - .2, c), (front + z + .4, c), 6.7, base + high + 1.9, base + high + 4.35, LEAD, .2)
    q = CP.leaves(m, F, 2.7, 5.0, 0, base, .14, .5, False, GREEN)
    wall(m, F, .12, box(-6.2, base, 6.2, base + high + .3), [q], .5)
    # The drum: garlands, eight tall windows with a niche between any two, and the shell with its forty ribs.
    m.lathe((u, v, 0), [(r + .55, 10.8), (r + .55, 14.0), (r + .8, 14.2), (r + .8, 14.6), (r + .25, 14.8), (r + .25, 17.4), (r + .55, 17.6), (r + .55, 18.0), (r, 18.1), (r, 25.3), (r + .22, 25.4), (r + .22, 25.9), (r + .1, 26.0),
        (r + .1, 26.9), (r + .5, 27.1), (r + 1.0, 27.5), (r + 1.05, 27.9), (r - .1, 28.2)], 48, STONE)
    for k, G in around(m, u, v, r * .998, 32):
        swag(m, G, 0, 16.6, 1.05, .75, .34)
    for k, G in around(m, u, v, r, 16):
        if k % 2:                                                                                # a round niche with a panel of carving above it
            m.relief(G, box(-1.35, 18.6, 1.35, 25.0).difference(box(-1.15, 18.8, 1.15, 24.8)), -.2, .14)
            q = round_top(1.25, 2.6, 0, 20.1, 5)
            m.relief(G, q, 0, .03, DARK, sides=False)
            m.relief(G, q.buffer(.2).difference(q), -.1, .2)
            m.block(G, -.95, .95, 19.7, 19.95, -.1, .32)
            swag(m, G, 0, 24.1, .72, .45, .12)
        else:
            q = box(-1.35, 18.7, 1.35, 24.8)
            m.relief(G, q, -.2, .02, LEAD, sides=False)
            for y in np.arange(19.2, 24.7, .5):
                m.block(G, -1.35, 1.35, y, y + .05, 0, .06, DARK)
            m.relief(G, q.buffer(.3, join_style="mitre").difference(q), -.3, .22)
        for s in (-1, 1):
            H = Frame(np.array([u, v, 0]) + (G.n * math.cos(s * .155) + G.r * math.sin(s * .155)) * r, G.n * math.cos(s * .155) + G.r * math.sin(s * .155))
            m.block(H, -.38, .38, 18.1, 25.4, -.2, .16)
    for k, G in around(m, u, v, r, 64):
        m.buds(G.at([0, 26.45], .12), (.3, .14, .28))
        m.block(G, -.16, .16, 27.1, 27.4, .1, .8)
    top = PA.dome(m, (u, v, 0), r - .1, 28.1, 12.6, 40, LEAD, 84, 40)
    for k, G in around(m, u, v, r, 8, math.pi / 8):                                               # eyes in two rows
        for t, s in ((math.radians(36), 1.0), (math.radians(62), .8)) if k % 2 else ((math.radians(36), 1.0),):
            d = np.array([*(G.n[:2] * (r - .1) * math.cos(t)), 28.1 + 12.6 * math.sin(t)]) + [u, v, 0]
            E = Frame(d, G.n)
            m.relief(E, disc(0, .1, .62 * s, 6), -1.2, .42, LEAD)
            m.relief(E, disc(0, .1, .36 * s, 6), .42, .44, DARK, sides=False)
            m.buds(E.at([0, .85 * s], .2), (.3 * s, .25, .22 * s), LEAD)
    m.lathe((u, v, 40.2), [(2.1, 0), (2.1, .5), (1.7, .7), (1.5, 1.4), (.9, 2.1), (.35, 2.5), (.3, 2.9), (.45, 3.2), (0, 3.6)], 16, LEAD)
    cross_on(m, u, v, 44.0, 3.4)
    return whole.union(porch).union(box(front + 4, c - 6.9, front + 8.3, c + 6.9))


# --- Saint-Joseph des Carmes, 1620 --------------------------------------------------------------------------------------------------------------------

def carmes_front(m, F, w, high, ridge, st, finish):
    """Four pillars and a door below, a window for the organ between two saints above, scrolls beside it and a gable with a third saint."""
    half, mid, up = 10.3, 6.6, 6.0
    door = box(-1.45, 0, 1.45, 5.3)
    m.relief(F, door, -.7, -.68, WOOD, sides=False)
    m.block(F, -.05, .05, 0, 5.3, -.68, -.6, DARK)
    m.relief(F, door.buffer(.35, join_style="mitre").difference(door).intersection(box(-9, 0, 9, 9)), 0, .2)
    wall(m, F, 0, box(-half, -2.5, half, 8.8), [door], .7)
    m.block(F, -mid, -1.5, -2.5, 8.8, -.2, .25)
    m.block(F, 1.5, mid, -2.5, 8.8, -.2, .25)
    m.block(F, -1.55, 1.55, 5.7, 8.8, -.2, .25)
    for s in (-1, 1):
        for x in (2.7, mid - .55):
            flat_pillar(m, F, s * x, .85, 0, 7.4, .22, .25)
        flat_pillar(m, F, s * (mid + .7), .8, 0, 7.4, .22)
        flat_pillar(m, F, s * (half - .5), .8, 0, 7.4, .22)
        m.relief(F, Polygon([(s * .75, 6.9), (s * 2.0, 6.3), (s * 2.0, 6.05), (s * .75, 6.05)]).buffer(0), .2, .55)      # the broken hood of the door
        m.block(F, min(s * mid, s * half), max(s * mid, s * half), 7.4, 8.8, -.2, .2)
        m.ledge(F, min(s * mid, s * (half + .3)), max(s * mid, s * (half + .3)), 8.35, .5, .2, .55)
    m.block(F, -2.1, 2.1, 5.85, 6.08, .2, .62)
    m.block(F, -mid, mid, 7.4, 8.8, 0, .45)
    m.ledge(F, -mid - .3, mid + .3, 7.75, .14, .45, .12)
    m.ledge(F, -mid - .4, mid + .4, 8.35, .5, .45, .6)
    FR.niche(m, F, 0, 6.35, .95, 2.15, .3, 0, False)
    # Above.
    q = FR.segment(3.5, 4.9, .55, 0, 9.6)
    m.relief(F, q, -.5, -.48, LV.PAINT, sides=False)
    for x in (-1.12, 0, 1.12):                                                                      # its shutters, green
        g = FR.segment(1.0, 4.6 - abs(x) * .28, .3, x, 9.7)
        m.relief(F, g, -.48, -.40, GREEN)
        for y in np.arange(9.9, 13.6, .28):
            m.block(F, x - .44, x + .44, y, y + .05, -.4, -.36, GREEN)
    holes = [q]
    for s in (-1, 1):
        holes.append(FR.niche(m, F, s * 4.2, 10.9, 1.15, 2.6, 0, 1 + (s > 0), False))
        m.relief(F, box(s * 4.2 - .95, 10.5, s * 4.2 + .95, 13.6).difference(holes[-1].buffer(.1)), 0, .16)
        LV.head(m, F, "round", s * 4.2, 13.6, 1.7, .1)
        for x in (2.45, up - .5):
            flat_pillar(m, F, s * x, .7, 8.9, 14.5, .2)
        t = np.linspace(0, 1, 9)                                                                    # the scroll
        m.relief(F, Polygon([(s * up, 8.8), (s * (half - .9), 8.8), *[(s * (half - .9 - 3.4 * k), 9.4 + 3.2 * k ** 2.6) for k in t], (s * up, 12.6)]).buffer(0), -.6, -.05, back=True)
        m.relief(F, disc(s * (half - 1.7), 9.75, .72, 6), -.65, .1, back=True)
        m.buds(F.at([s * (half - 1.7), 9.75], .1), (.3, .3, .14))
        m.block(F, s * half - .55, s * half + .55, 8.8, 9.9, -.7, .3)
        CP.urn(m, F.at([s * half, 9.9], -.2), 1.5)
        cross_on(m, *F.at([s * half, 0], -.2)[:2], 11.4, 1.0)
    wall(m, F, 0, box(-up, 8.7, up, 15.4), holes, .5)
    m.block(F, -up, up, 14.5, 15.4, -.3, .24)
    m.ledge(F, -up - .3, up + .3, 15.0, .45, .24, .5)
    m.block(F, -2.0, 2.0, 14.4, 14.7, .1, .42)
    hood(m, F, 0, 15.4, up + .45, 3.9, .3, thick=.9, crest=False)
    FR.niche(m, F, 0, 16.0, .95, 2.2, .3, 3, False)
    m.block(F, -.4, .4, 19.0, 20.2, -.8, -.1)
    cross_on(m, *F.at([0, 0], -.45)[:2], 20.3, 2.4)


def carmes(m, plans):
    dome = (-1.8, .2, 5.2, 14.0, 27.4, 33.2, 38.0, SLATE, STONE, 8, True, 32, .2)
    out = CP.church(m, plans, [(-18.6, 24.2, .1, 6.1, 15.8, 21.6, "a", "f")], [(None, 9.0, 12.4)], 1, [(-2.0, 5.0, -10.2, 10.3, 15.6, 20.2, "h", "h")], face=carmes_front, style=CP.ROMAN)
    CP.dome(m, *dome)
    m.lathe((-23.4, -4.4, 0), [(1.3 * 1.414, 10), (1.3 * 1.414, 21.5), (1.5 * 1.414, 21.7), (1.5 * 1.414, 22.0)], 4, STONE, True, math.pi / 4)
    for a, b in ((-1, -1), (-1, 1), (1, -1), (1, 1)):                                                # the little belfry
        m.block(Frame((-23.4 + a, -4.4 + b, 0), (1, 0, 0)), -.28, .28, 22.0, 24.6, -.28, .28, STONE)
    m.lathe((-23.4, -4.4, 0), [(1.45 * 1.414, 24.5), (1.55 * 1.414, 24.8), (1.0, 25.9), (.35, 26.6), (.1, 28.3)], 4, LEAD, True, math.pi / 4)
    m.lathe((-23.4, -4.4, 22.5), [(.62, 0), (.5, .5), (.36, 1.1), (.0, 1.3)], 10, GREEN)
    return out


# --- The Chapelle expiatoire, 1826, by Fontaine: a gate, two rows of tombs and a chapel with a green dome -----------------------------------------------------------------

def tombs(m, a, b, deep, n, floor, low):
    """An open row of arches from a to b, each with a small gable, seen from its right side and from behind; the last thing they carry are roofs of stone."""
    F, l = between(a, b)
    step = l / n
    xs = -l / 2 + (np.arange(n) + .5) * step
    w, eave, tip = step * .62, 4.75, 5.95
    zig = Polygon([(-l / 2, -1.5), (l / 2, -1.5), *[p for x in xs[::-1] for p in ((x + step / 2, eave), (x, tip))], (-l / 2, eave)])
    holes = [round_top(w, 3.9 - floor, x, floor, 6) for x in xs]
    for G, s in ((F, 1), (Frame(F.at([0, 0], -deep), -F.n), -1)):
        m.relief(G, zig.difference(shapely.union_all(holes if s > 0 else [round_top(w, 3.9 - low, x, low, 6) for x in xs])), -.55, 0, back=True)
        for x in xs:
            q = round_top(w, 3.9 - low, x, low, 6)
            m.relief(G, q.buffer(.32).difference(q).intersection(box(x - 9, 2.9, x + 9, 9)), 0, .1)
            m.block(G, x - step / 2 - .02, x - w / 2 + .05, 2.72, 2.95, 0, .12)
            m.block(G, x + w / 2 - .05, x + step / 2 + .02, 2.72, 2.95, 0, .12)
            for e in (-1, 1):
                m.relief(G, Polygon([(x + e * (step / 2 + .02), eave), (x, tip + .08), (x, tip - .2), (x + e * (step / 2 + .02), eave - .28)]).buffer(0), -.1, .28)
            m.lathe(G.at([x, tip - .1], .05), [(.2, 0), (.3, .25), (.1, .5), (0, .55)], 6)
        if s < 0:                                                                                     # black railings towards the garden
            for x in xs:
                FR.grille(m, G, x - w / 2, x + w / 2, low, 1.5, -.3)
    for x in xs:                                                                                      # roofs of stone slabs, a ridge over each arch
        for e in (-1, 1):
            c = F.at(np.array([[x + e * step / 2, eave], [x + e * step / 2, eave], [x, tip], [x, tip]]), np.array([.2, -deep - .2, -deep - .2, .2]))
            plane(m, c, STONE)
        m.relief(Frame(F.at([x, 0], -deep / 2), F.n), box(-w * .42, floor, w * .42, floor + 1.0), -.9, .9, back=True)      # the tomb
    slab(m, Polygon(F.at(np.array([[-l / 2, 0], [l / 2, 0], [l / 2, 0], [-l / 2, 0]]), np.array([0, 0, -deep, -deep]))[:, :2]).buffer(0), floor)


def expiatoire(m, plans):
    whole = shapely.union_all(list(plans.values()))
    floor = 3.0
    # The gate, with a round gable at both ends.
    gate = box(13.6, -15.6, 20.2, 15.6)
    plain = lambda *_: dict(ledges=[(0, .8, .12), (7.0, .45, .28)], rows=[])
    shell(m, [(gate.difference(box(0, -4.6, 30, 4.6)), 7.4, None, walls(m, plain)), (box(12.0, -4.6, 21.6, 4.6), 10.0, FLAT, walls(m, lambda *_: dict(ledges=[(0, .8, .12), (6.9, .5, .25), (9.5, .5, .4)])))])
    t = np.linspace(0, math.pi, 9)
    for s in (-1, 1):
        a, b = s * 4.6, s * 10.2
        for k0, k1 in zip(t[:-1], t[1:]):                                                             # a low vault of slabs between the middle and the ends
            p = [(16.9 + 3.5 * math.cos(k), 7.4 + 1.5 * math.sin(k)) for k in (k0, k1)]
            plane(m, [(p[0][0], a, p[0][1]), (p[0][0], b, p[0][1]), (p[1][0], b, p[1][1]), (p[1][0], a, p[1][1])], STONE)
        c = s * 12.9
        for x, d in ((20.2, 1), (13.6, -1)):
            G = Frame((x + d * .25, c, 0), (d, 0, 0))
            q = round_top(5.4, 9.9 - .8, 0, .8, 10)
            m.relief(G, q, -.6, 0, back=True)
            m.relief(G, q.buffer(.3).difference(q.buffer(-.35)).intersection(box(-9, 7.0, 9, 19)), 0, .3)
            m.block(G, -3.0, -2.35, 6.8, 7.25, 0, .3)
            m.block(G, 2.35, 3.0, 6.8, 7.25, 0, .3)
            m.relief(G, disc(0, 7.0, 1.35, 8).difference(disc(0, 7.0, 1.15, 8)), 0, .16)
            m.buds(G.at([0, 7.0], .05), (.55, .7, .2))
            swag(m, G, 0, 6.9, 1.75, 1.5, .1)
        for k0, k1 in zip(t[:-1], t[1:]):
            p = [(c + 3.0 * math.cos(k), 7.2 + 3.0 * math.sin(k)) for k in (k0, k1)]
            plane(m, [(13.3, p[0][0], p[0][1]), (20.5, p[0][0], p[0][1]), (20.5, p[1][0], p[1][1]), (13.3, p[1][0], p[1][1])], STONE)
    F = Frame((21.6, 0, 0), (1, 0, 0))
    q = box(-1.15, 1.3, 1.15, 5.7)
    m.relief(F, q, .02, .06, IRON, sides=False)
    for x in (-.55, .55):
        for y0, y1 in ((1.7, 2.7), (3.0, 5.3)):
            m.relief(F, box(x - .38, y0, x + .38, y1).difference(box(x - .28, y0 + .1, x + .28, y1 - .1)), .06, .12, IRON)
        m.relief(F, disc(x, 2.2, .22, 5), .06, .13, IRON)
    m.relief(F, q.buffer(.32, join_style="mitre").difference(q), 0, .16)
    m.ledge(F, -1.9, 1.9, 6.05, .3, 0, .4)
    m.relief(F, box(-3.6, 7.7, 3.6, 9.2).difference(box(-3.45, 7.85, 3.45, 9.05)), 0, .1)
    m.relief(F, shapely.union_all([box(-l_ / 2, y, l_ / 2, y + .09) for y, l_ in ((8.75, 6.0), (8.5, 6.4), (8.25, 6.2), (8.0, 4.6))]), 0, .03, DARK, sides=False)
    for d in (1, -1):
        G = Frame((21.6 if d > 0 else 12.0, 0, 0), (d, 0, 0))
        hood(m, G, 0, 10.0, 4.9, 2.1, .3, thick=.7)
        for s in (-1, 1):                                                                             # ears of stone on its corners
            m.relief(G, Polygon([(s * 5.0, 10.0), (s * 5.0, 11.3), (s * 4.5, 11.1), (s * 3.9, 10.3), (s * 3.9, 10.0)]).buffer(0), -.6, .5, back=True)
    FR.gable_roof(m, (12.2, 0), (21.6, 0), 4.6, 10.0, 12.0, STONE, .3)
    steps(m, F, -3.4, 3.4, 3.4, 0, 0, 1.3, 7)
    for s in (-1, 1):
        m.block(F, s * 3.75 - .35, s * 3.75 + .35, -1, .95, 0, 3.2)
        for x in (3.6, 5.8, 7.9):
            m.lathe(F.at([s * x, 0 if x > 4 else .95], 2.6 if x < 4 else 1.7), [(.34, 0), (.34, .12), (.22, .2), (.28, .8), (.2, .95), (.12, 1.0), (.1, 1.15), (0, 1.2)], 8, IRON)
    # The raised court, with two lawns, and the tombs on both sides.
    court = box(-31.0, -10.0, 12.2, 10.0)
    lawns = shapely.union_all([box(-7.6, s * 3.6 - 2.4, 8.8, s * 3.6 + 2.4) for s in (-1, 1)])
    slab(m, court.difference(lawns), floor)
    slab(m, lawns, floor + .06, TURF)
    for g in shapely.get_parts(lawns):
        m_ = np.array(g.exterior.coords)
        for a, b in zip(m_[:-1], m_[1:]):
            G, l = between(b, a)
            m.block(G, -l / 2, l / 2, floor, floor + .16, -.1, .1)
    tombs(m, (-29.4, 10.4), (13.4, 10.4), 5.0, 11, floor, 1.0)
    tombs(m, (13.4, -10.4), (-29.4, -10.4), 5.0, 11, floor, 1.0)
    for s in (-1, 1):
        G = Frame((-29.6, s * 12.8, 0), (-1, 0, 0))
        m.relief(G, Polygon([(-2.6, -1.5), (2.6, -1.5), (2.6, 4.75), (0, 5.9), (-2.6, 4.75)]), -.5, 0, back=True)
    G = Frame((-31.0, 0, 0), (-1, 0, 0))
    m.relief(G, box(-10.4, -1.5, 10.4, floor), -.4, 0, back=True)
    # The chapel: a cross of a cube with gables, three round ends and a porch, with the dome above.
    u, r, eave = -25.0, 5.3, 12.2
    body = box(u - 5.4, -5.8, u + 5.4, 5.8)
    stone = lambda *_: dict(ledges=[(3.0, 1.0, .15), (eave - 1.4, .25, .12), (eave - .5, .6, .4)])
    shell(m, [(body, eave, FLAT, walls(m, stone))])
    for d, off, size in (((0, 1, 0), 5.8, 4.0), ((0, -1, 0), 5.8, 4.0), ((-1, 0, 0), 5.4, 4.0)):
        G = Frame(np.array([u, 0, 0]) + np.array(d, float) * off, d)
        hood(m, G, 0, eave, 5.9, 2.3, .3, thick=.7, crest=False)
        a, b = np.array([u, 0]) + np.array(d[:2]) * off, np.array([u, 0])
        FR.gable_roof(m, a, b, 5.6, eave, eave + 2.2, LEAD, .2)
        at = (*(np.array([u, 0]) + np.array(d[:2]) * off), 0)
        m.lathe(at, [(size, -1.5), (size, 9.6), (size + .4, 10.0), (size + .4, 10.4), (size - .1, 10.5)], 24)
        s = np.linspace(0, math.pi / 2, 5)
        m.lathe(at, [(size * math.cos(k) + .01, 10.4 + 1.3 * math.sin(k)) for k in s], 24, VERDIGRIS)
    m.lathe((u, 0, 0), [(r + .4, eave), (r + .4, eave + 2.6), (r + .7, eave + 2.8), (r + .7, eave + 3.1), (r + .1, eave + 3.2), (r + .1, eave + 3.7), (r - .1, eave + 3.7)], 32)
    s = np.linspace(0, math.pi / 2 - .3, 7)
    m.lathe((u, 0, 0), [((r - .1) * math.cos(k), eave + 3.7 + 3.9 * math.sin(k)) for k in s], 32, VERDIGRIS)
    m.lathe((u, 0, eave + 7.3), [(1.7, 0), (1.7, .35), (1.3, .5), (0, .8)], 16, GLASS)
    F = Frame((u + 5.4, 0, 0), (1, 0, 0))
    base = floor + 1.5
    m.block(F, -4.9, 4.9, floor, base, -.1, 5.0)
    steps(m, F, -4.4, 4.4, 8.0, 5.0, floor, base, 9)
    for s in (-1, 1):
        m.block(F, s * 4.7 - .35, s * 4.7 + .35, floor, base, 5.0, 7.6)
        for x in (1.35, 3.95):
            pillar(m, F.at([s * x, base], 4.35), .42, 5.0, order="doric", fluted=False)
        pillar(m, F.at([s * 3.95, base], 2.0), .42, 5.0, order="doric", fluted=False)
        beam_on(m, Frame(F.at([s * 4.5, 0], 2.4), F.r * s), -2.4, 2.4, base + 5.0, base + 6.5, 0, z_back=-.9)
    beam_on(m, F, -4.5, 4.5, base + 5.0, base + 6.5, 4.8, z_back=3.9)
    slab(m, box(u + 5.4, -4.4, u + 10.1, 4.4), base + 5.1, up=False)
    hood(m, F, 0, base + 6.5, 5.1, 1.9, 4.9, thick=.7)
    FR.gable_roof(m, (u + 5.2, 0), (u + 10.2, 0), 4.9, base + 6.5, base + 8.3, LEAD, .15)
    q = box(-1.2, base, 1.2, base + 4.0)
    m.relief(F, q, .02, .05, WOOD, sides=False)
    m.relief(F, q.buffer(.3, join_style="mitre").difference(q), 0, .16)
    return whole.union(gate).union(court).union(box(21.6, -4.1, 25.0, 4.1))


# --- Saint-Alexandre-Nevsky, 1861: a cross with round ends, five towers with tents of stone and golden onions -------------------------------------------------

def onion(m, at, r, high, finish=GOLD):
    m.lathe(at, [(r * .42, -r * .3), (r * .42, 0), (r * .85, high * .10), (r, high * .24), (r * .96, high * .36), (r * .72, high * .52), (r * .36, high * .68), (r * .13, high * .84), (r * .05, high), (0, high)], 12, finish)
    at = np.array(at, float) + UP * high
    m.lathe(at, [(.05, -.1), (.045, r * 1.5), (0, r * 1.5)], 4, finish)
    F = Frame(at, (1, 0, 0))
    for y, w in ((1.15, .30), (.85, .55), (.5, .28)):
        m.block(F, -w * r, w * r, y * r - .04 * r, y * r + .04 * r, -.03, .03, finish)


def tented(m, u, v, half, z0, z1, arches, tent, neck, ball, turn=math.pi / 8, count=1, spots=(.18, .42)):
    """An eight-sided tower from z0 to z1 with arches on every side, round gables, a tent of stone with little dormers, and an onion. arches: (foot, width, height); tent: (radius, foot, tip)."""
    k = 1 / math.cos(math.pi / 8)
    m.lathe((u, v, 0), [(half * k * .9, z0), (half * k * .9, z1)], 8, DARK, True, turn)
    y, w, h = arches
    side_ = half * 2 * math.tan(math.pi / 8)
    for i, F in around(m, u, v, half, 8, turn - math.pi / 8):
        xs = [(j - (count - 1) / 2) * (w + .28) for j in range(count)]
        holes = [round_top(w, h, x, y, 5) for x in xs]
        m.relief(F, box(-side_ / 2 - .01, z0, side_ / 2 + .01, z1).difference(shapely.union_all(holes)), -.32, 0)
        m.relief(F, shapely.union_all([q.buffer(.13) for q in holes]).difference(shapely.union_all(holes)).intersection(box(-9, y + h - w, 9, 99)), 0, .1)
        if count > 1:
            for q in holes:
                m.relief(F, q, -.3, -.28, GLASS, sides=False)
            for x in [(xs[j] + xs[j + 1]) / 2 for j in range(count - 1)] + [xs[0] - w / 2 - .14, xs[-1] + w / 2 + .14]:
                m.lathe(F.at([x, y - .1], .02), [(.17, 0), (.12, .12), (.11, h - w * .55), (.19, h - w * .42), (.19, h - w * .36)], 6)
        r = side_ * .5
        q = Point(0, z1 - .05).buffer(r, quad_segs=6).intersection(box(-9, z1 - .05, 9, 99))                 # its round gable
        m.relief(F, q, -.35, .12, back=True)
        m.relief(F, q.difference(Point(0, z1 - .05).buffer(r * .74, quad_segs=6)), .12, .24)
        m.ledge(F, -side_ / 2, side_ / 2, y - .5, .3, 0, .22)
        m.block(F, -side_ / 2 - .12, -side_ / 2 + .16, z0, z1 + .1, -.2, .14)
        m.block(F, side_ / 2 - .16, side_ / 2 + .12, z0, z1 + .1, -.2, .14)
        m.ledge(F, -side_ / 2 - .05, side_ / 2 + .05, z1 - .12, .22, 0, .28)
        R, a, b = tent                                                                                       # its side of the tent
        for t, s in ((spots[i % 2], 1.0), *(((spots[i % 2] + .36, .7),) if count > 1 else ())):
            z, d = a + (b - a) * t, R * (1 - t) + neck * t
            G = Frame(np.array([u, v, 0]) + F.n * (d - .05) + UP * z, F.n)
            c = side_ * .13 * s + .08
            m.relief(G, Polygon([(-c * 1.5, 0), (c * 1.5, 0), (c * 1.5, c * 2.6), (0, c * 4.2), (-c * 1.5, c * 2.6)]), -.9 * s, .28 * s)
            m.relief(G, round_top(c * 1.5, c * 2.5, 0, .1, 3), .28 * s, .3 * s, DARK, sides=False)
    R, a, b = tent
    m.lathe((u, v, 0), [(R * k, a), (neck * k, b)], 8, STONE, True, turn)
    for i in range(8):                                                                                       # ribs on its corners
        t = turn + i * math.pi / 4
        d = np.array([math.cos(t), math.sin(t), 0])
        m.buds_along(np.array([u, v, 0]) + d * R * k + UP * a, np.array([u, v, 0]) + d * neck * k + UP * b, max((b - a) / 14, .5), .09)
    m.lathe((u, v, 0), [(neck * 1.1, b - .2), (neck * 1.5, b + .15), (neck * 1.05, b + .35), (neck * .95, b + 1.0), (neck * 1.35, b + 1.2), (0, b + 1.25)], 12)
    onion(m, (u, v, b + 1.2), *ball)


def nevsky(m, plans):
    whole = shapely.union_all(list(plans.values()))
    whole = whole.difference(box(14.4, -9, 40, 9))
    arm, reach, d = 4.7, 10.4, 7.15
    core = shapely.union_all([box(-reach, -arm, reach, arm), box(-arm, -reach, arm, reach), box(-7.4, -7.4, 7.4, 7.4)])
    towers = shapely.union_all([Point(a * d, b * d).buffer(3.0, quad_segs=2) for a in (-1, 1) for b in (-1, 1)])
    low = whole.difference(core.buffer(.02)).difference(towers.buffer(-.4))
    slit = dict(pitch=3.4, rows=[dict(y=3.4, high=3.0, wide=.8, top="arch", fill="iron", frame=.24)], ledges=[(-.2, 1.2, .18), (6.9, .3, .16), (8.0, .6, .45)])
    shell(m, [(low, 8.6, None, walls(m, lambda *_: slit)), (core, 13.4, FLAT, walls(m, lambda *_: dict(ledges=[(12.8, .5, .3)])))])
    CP.lean(m, low, core, 8.6, 11.4, LEAD)
    t = np.linspace(0, math.pi, 13)
    for k, a in enumerate((0, 90, 180, 270)):                                                              # four barrels, with a picture in gold under each
        n = np.array([math.cos(math.radians(a)), math.sin(math.radians(a)), 0]).round(9)
        F = Frame(n * reach, n)
        y, r = 13.2, 4.75
        half = lambda q: Point(0, y).buffer(q, quad_segs=10).intersection(box(-9, y, 9, 99))
        for q, z in ((r, .0), (r - .4, -.18), (r - .75, -.36)):
            m.relief(F, half(q).difference(half(q - .42)), -.9, z, back=True)
        m.relief(F, half(r - 1.1), -.62, -.6, GOLD, sides=False)
        m.relief(F, half(r - 1.1).difference(half(r - 1.35)), -.6, -.55, STONE)
        skin, blue, red = TILE_ROSE, AZURE, LV.CLAY                                                         # somebody who blesses, on a throne
        m.relief(F, box(-1.05, y + .1, 1.05, y + 2.2), -.6, -.57, WOOD, sides=False)
        m.relief(F, Polygon([(-.95, y + .1), (.95, y + .1), (.62, y + 1.6), (.42, y + 2.3), (-.42, y + 2.3), (-.62, y + 1.6)]), -.57, -.52, blue)
        m.relief(F, Polygon([(-.3, y + .1), (.5, y + .1), (.3, y + 2.2), (-.25, y + 2.2)]), -.52, -.48, red)
        m.relief(F, disc(0, y + 2.65, .52, 6), -.57, -.53, STONE)
        m.relief(F, disc(0, y + 2.62, .27, 6), -.53, -.46, skin)
        for s in (-1, 1):
            m.relief(F, disc(s * 2.3, y + .95, .34, 5), -.6, -.53, blue)
        p = np.column_stack([r * np.cos(t), y + r * np.sin(t)])
        for (x0, z0), (x1, z1) in zip(p[:-1], p[1:]):
            c = F.at(np.array([[x0, z0], [x0, z0], [x1, z1], [x1, z1]]), np.array([-.6, -reach + 1, -reach + 1, -.6]))
            plane(m, c, LEAD)
        m.ledge(F, -arm, arm, 12.7, .4, 0, .3)
        m.lathe(F.at([0, y + r - .1], -.3), [(.3, 0), (.18, .3), (.05, .5), (.04, 1.3)], 6, GOLD)
    for a in (-1, 1):
        for b in (-1, 1):
            k = 1 / math.cos(math.pi / 8)
            m.lathe((a * d, b * d, 0), [(3.05 * k, -2.5), (3.05 * k, 1.0), (2.9 * k, 1.1), (2.9 * k, 7.9), (3.2 * k, 8.3), (3.2 * k, 8.7), (2.85 * k, 8.8), (2.85 * k, 12.5), (3.15 * k, 12.9), (3.15 * k, 13.3), (2.6 * k, 13.5), (2.6 * k, 15.4), (2.8 * k, 15.6), (2.8 * k, 15.9), (0, 16.0)],
                8, STONE, True, math.pi / 8)
            for i, F in around(m, a * d, b * d, 2.86, 8):
                m.relief(F, disc(0, 10.6, .55, 6).difference(disc(0, 10.6, .34, 6)), -.05, .14)
                m.relief(F, disc(0, 10.6, .34, 6), 0, .02, DARK, sides=False)
            tented(m, a * d, b * d, 2.05, 15.8, 19.2, (16.4, 1.0, 2.3), (1.95, 19.3, 25.2), .36, (.72, 2.2), spots=(.12, .4))
    m.lathe((0, 0, 0), [(6.1 / math.cos(math.pi / 8), 13.0), (6.1 / math.cos(math.pi / 8), 18.2), (6.4 / math.cos(math.pi / 8), 18.4), (6.4 / math.cos(math.pi / 8), 18.8), (0, 18.9)], 8, STONE, True, math.pi / 8)
    tented(m, 0, 0, 5.55, 18.6, 24.6, (19.5, .98, 4.2), (5.2, 24.7, 36.6), .72, (1.45, 4.3), count=3, spots=(.13, .30))
    # The porch, up nine steps, with a round arch and a small onion.
    F = Frame((19.4, 0, 0), (1, 0, 0))
    q = round_top(3.0, 6.0, 0, 1.4, 8)
    shape = Polygon([(-2.9, -1.5), (2.9, -1.5), (2.9, 6.2), *[(2.9 * math.cos(k), 6.2 + 2.3 * math.sin(k)) for k in t[1:-1]], (-2.9, 6.2)])
    m.relief(F, shape.difference(q), -.6, 0, back=True)
    m.relief(F, q.buffer(.5).difference(q.buffer(.16)).intersection(box(-9, 5.2, 9, 99)), 0, .16)
    for s in (-1, 1):
        m.lathe(F.at([s * 1.8, 1.4], .25), [(.32, 0), (.24, .25), (.22, 3.4), (.4, 3.8), (.42, 4.0)], 10)
        G = Frame((16.4, s * 2.9, 0), (0, s, 0))
        q = round_top(1.6, 3.6, 0, 2.4, 6)
        m.relief(G, box(-3.0, -1.5, 3.0, 6.2).difference(q), -.5, 0, back=True)
        m.ledge(G, -3.0, 3.0, 5.8, .4, 0, .25)
    for k0, k1 in zip(t[:-1], t[1:]):
        c = [F.at([3.2 * math.cos(k), 6.1 + 2.6 * math.sin(k)], z) for k, z in ((k0, .3), (k0, -6.2), (k1, -6.2), (k1, .3))]
        plane(m, c, LEAD)
        c = [F.at([2.5 * math.cos(k), 6.1 + 2.1 * math.sin(k)], z) for k, z in ((k1, -.3), (k1, -6.2), (k0, -6.2), (k0, -.3))]
        plane(m, c, STONE)
    slab(m, box(13.0, -2.9, 19.4, 2.9), 1.4)
    B = Frame((14.42, 0, 0), (1, 0, 0))
    q = round_top(2.6, 4.6, 0, 1.4, 6)
    m.relief(B, box(-2.9, -1, 2.9, 8.5), -.2, 0)
    m.relief(B, q, 0, .06, WOOD, sides=False)
    m.relief(B, q.buffer(.4).difference(q), 0, .18)
    m.lathe(F.at([0, 8.5], -2.2), [(.7, -.4), (.62, .5), (.8, .7), (.8, .9)], 8)
    onion(m, F.at([0, 9.5], -2.2), .8, 2.3)
    steps(m, F, -2.4, 2.4, 3.2, 0, 0, 1.4, 8)
    return whole.union(towers).union(box(13, -3.0, 22.6, 3.0))


# --- The Oratoire: a front of 1745 on Rue Saint-Honoré, a round choir of 1630 on Rue de Rivoli, with Coligny before it ----------------------------------------------------

def oratoire(m, plans):
    gate = plans.pop("0000000245185051", None)
    style = dict(CP.CLASSIC, pitch=5.4, low=(2.1, 4.6), high=(2.2, 5.0), butt=(1.0, 1.1))
    face = CP.orders([(6.7, 0, 12.6), (4.9, 12.6, 23.4)], 27.6, mids=["door", "window"], door=(3.0, 7.0), ends="urns", scrolls=True, stairs=.5, fluted=False)
    out = CP.church(m, plans, [(-30.0, 8.4, .8, 6.0, 24.4, 32.8, "f", "a")], [(box(-99, -99, -14.0, 0), 5.4, 7.6), (None, 11.8, 14.6)], -1, [(-8.0, 5.7, -10.0, 11.4, 24.4, 32.0, "h", "h")],
        rounds=[(17.4, .8, 6.9, 14.0, 21.0)], face=face, style=style, body=box(-30.2, -99, 99, 99))
    # Buttresses with scrolls and pinnacles along the choir.
    for s, edge in ((-1, -9.9), (1, 11.2)):
        for u in (-1.0, 3.6, 8.2, 12.6):
            v = edge - s * .3
            F = Frame((u, v, 0), (1, 0, 0))
            m.block(F, -.6, .6, 11.0, 14.0, -.5, .5)
            urn_ = np.array([u, v, 14.0])
            m.lathe(urn_, [(.75, 0), (.75, .3), (.4, .45), (.4, 1.2), (.6, 1.4), (.25, 2.2), (.1, 3.2), (0, 3.3)], 8)
            G = Frame((u, 0, 0), (1, 0, 0))
            t = np.linspace(0, 1, 8)
            wall_v = .8 + s * 6.0
            top = [(-(v + (wall_v - v) * k), 13.4 + 7.6 * k ** 1.9) for k in t]
            bottom = [(-(v + (wall_v - v) * k), 12.0 + 6.0 * k ** 2.4) for k in t[::-1]]
            m.relief(G, Polygon([(-q[0] * -1, q[1]) for q in top + bottom]).buffer(0), -.35, .35, back=True)
    # Two stairs with little lanterns where the choir begins to bend, and dormers on the round roof behind it.
    for s in (-1, 1):
        c = (12.4, .8 + s * 6.6)
        m.lathe((*c, 0), [(1.45, 8), (1.45, 27.0), (1.75, 27.3), (1.75, 27.7), (1.2, 27.8), (1.2, 28.4)], 12)
        for a in np.arange(6) * math.pi / 3:
            m.lathe((c[0] + 1.0 * math.cos(a), c[1] + 1.0 * math.sin(a), 28.4), [(.2, 0), (.16, .15), (.15, 2.2), (.24, 2.4)], 6)
        m.lathe((*c, 30.7), [(1.35, 0), (1.45, .25), (1.0, .4), (.9, 1.2), (.35, 1.9), (.22, 3.0), (.3, 3.2), (0, 3.9)], 12)
        for a in (0, 1.1, -1.1):
            F = Frame(np.array([*c, 0]) + np.array([math.cos(a), math.sin(a), 0]) * 1.43, (math.cos(a), math.sin(a), 0))
            for y in (12.5, 17.5, 22.5):
                m.relief(F, box(-.18, y, .18, y + 1.5), 0, .03, DARK, sides=False)
    for a in (-1.1, 0, 1.1):
        d = np.array([math.cos(a), math.sin(a), 0])
        FR.dormer(m, Frame(np.array([17.4, .8, 0]) + d * 5.6, d), 0, 14.7, 1.2, 2.0, "round")
    m.lathe((17.4, .8, 20.6), [(.8, 0), (.8, .3), (.3, .7), (.25, 1.6), (0, 1.9)], 10, STONE)
    # Coligny, 1889, by Crauk, between two women, under a gable on two columns.
    F = Frame((24.7, .8, 0), (1, 0, 0))
    m.block(F, -3.4, 3.4, -1.5, .25, -1.2, 3.0)
    m.block(F, -3.1, 3.1, .25, 2.4, -1.2, 2.2)
    m.ledge(F, -3.1, 3.1, 2.15, .25, 2.2, .2)
    m.relief(F, box(-2.4, .7, 2.4, 1.9), 2.2, 2.23, DARK, sides=False)
    m.block(F, -2.9, 2.9, 2.4, 8.0, -1.2, .1)
    m.relief(F, box(-1.25, 3.4, 1.25, 7.5), .1, .13, LV.PAINT, sides=False)
    for s in (-1, 1):
        pillar(m, F.at([s * 1.85, 3.3], .75), .27, 4.4)
        m.block(F, s * 1.85 - .45, s * 1.85 + .45, 2.4, 3.3, 0, 1.25)
        m.relief(F, box(s * 1.35 - .13, 3.4, s * 1.35 + .13, 7.5), .1, .24)
        figure(m, F, s * 2.3, 2.4, 1.55, 2.0, "seated_gown", CP.TRAVERTINE, whole=True, flip=s > 0)
    beam_on(m, F, -2.4, 2.4, 7.7, 8.8, 1.15, kind="plain", z_back=-1.0)
    m.relief(F, box(-1.9, 8.08, 1.9, 8.34), 1.17, 1.19, DARK, sides=False)
    hood(m, F, 0, 8.8, 2.8, 1.2, 1.2, "round", thick=1.6)
    m.block(F, -.75, .75, 2.4, 3.5, .1, 1.5)
    figure(m, F, 0, 3.5, .75, 3.0, "knight", CP.TRAVERTINE, whole=True)
    out = out.union(box(24, -3.0, 27.8, 4.6))
    # The gallery on the street: arches on all sides below a terrace.
    if gate is not None:
        c = np.array(shapely.geometry.polygon.orient(gate.minimum_rotated_rectangle, 1.0).exterior.coords)[:-1]
        k = max(range(4), key=lambda i: np.hypot(*(c[(i + 1) % 4] - c[i])) + (c[(i + 1) % 4] + c[i])[0])           # the long side towards the street
        c = np.roll(c, -k, axis=0)
        piers = []
        for i in range(4):
            a, b = c[i], c[(i + 1) % 4]
            F, l = between(a, b)
            n = 6 if l > 10 else 1
            step = l / n
            xs = -l / 2 + (np.arange(n) + .5) * step
            w = min(2.6, step - 1.1)
            holes = [round_top(w, 5.0 + 1.5, x, -1.5, 7) for x in xs]
            m.relief(F, box(-l / 2, -1.5, l / 2, 6.3).difference(shapely.union_all(holes)), -.8, 0, back=True)
            m.relief(F, shapely.union_all([q.buffer(.25).difference(q) for q in holes]).intersection(box(-99, 3.7, 99, 9)), 0, .08)
            for j in range(n + 1):
                x0, x1 = max(-l / 2 + j * step - (step - w) / 2, -l / 2), min(-l / 2 + j * step + (step - w) / 2, l / 2)
                m.block(F, x0 - .06, x1 + .06, 3.4, 3.68, -.86, .1)
                piers.append(PA.stands(F, x0, x1, -.8, 0))
            m.ledge(F, -l / 2 - .3, l / 2 + .3, 5.95, .5, 0, .5)
            for x in np.arange(-l / 2 + .3, l / 2, .75):
                m.block(F, x - .12, x + .12, 5.6, 5.95, 0, .35)
            LV.balustrade(m, F, -l / 2, l / 2, 6.45, 1.05, .1, 3.0)
            for x in xs[::2] if n > 1 else ():                                                                      # lanterns
                m.lathe(F.at([x, 3.9], -1.9), [(.05, 1.4), (.05, .75), (.24, .62), (.17, .05), (.06, 0)], 6, IRON)
        slab(m, Polygon(c), 6.4)
        slab(m, Polygon(c), 5.7, up=False)
        out = shapely.union_all([out, *piers])
    return out


# --- The synagogue in Rue de la Victoire, 1874, by Aldrophe ------------------------------------------------------------------------------------------------------

def petals(x, y, r, n=8):
    """A wheel of round openings around a small one."""
    q = [disc(x + r * .64 * math.cos(k), y + r * .64 * math.sin(k), r * .27, 4) for k in np.arange(n) * 2 * math.pi / n]
    return shapely.union_all([*q, disc(x, y, r * .26, 4)])


def lights(m, F, x, y, w, high, n, z):
    """A big round arch with n narrow windows and a wheel in it. Returns the hole."""
    hole = round_top(w, high, x, y, 9)
    step = w / n
    r = w * .27
    inner = shapely.union_all([*[round_top(step - .28, high - w * .62, x + (i - (n - 1) / 2) * step, y + .15, 4) for i in range(n)], petals(x, y + high - w * .36, r)])
    m.relief(F, hole.difference(inner), z - .55, z - .25)
    m.relief(F, hole, z - .62, z - .6, GLASS, sides=False)
    m.relief(F, disc(x, y + high - w * .36, r * 1.12, 8).difference(disc(x, y + high - w * .36, r, 8)), z - .25, z - .12)
    for i in range(1, n):
        m.lathe(F.at([x + (i - n / 2) * step, y + .1], z - .2), [(.16, 0), (.1, .15), (.1, high - w * .62 - .9), (.18, high - w * .62 - .6)], 8)
    for d, out in ((.0, .14), (.28, .28)):
        m.relief(F, hole.buffer(.28 + d).difference(hole.buffer(d)).intersection(box(x - 9, y + high - w / 2, x + 9, y + 99)), z, z + out)
    return hole


def synagogue(m, plans):
    whole = shapely.union_all(list(plans.values()))
    face, c, half, mid = 38.4, -.6, 14.7, 9.3
    y0, r = 22.3, 9.3
    main = box(-10.6, c - mid, face - .7, c + mid)
    apse = Polygon([(-10.6 + 8.0 * math.cos(k), c + 8.4 * math.sin(k)) for k in np.radians(np.linspace(90, 270, 11))])
    main = main.union(apse.buffer(.01))
    body = whole.difference(box(face - .7, -99, 99, 99)).difference(main)
    tall = dict(pitch=5.2, rows=[dict(y=2.6, high=4.4, wide=1.6, top="arch", fill="iron"), dict(y=11.0, high=6.6, wide=1.9, top="arch", fill="iron")], ledges=[(8.8, .4, .2), (22.0, .7, .4)])
    high = dict(pitch=5.2, rows=[], ledges=[(21.7, .6, .35)])
    shell(m, [(body, 22.8, FLAT, walls(m, lambda *_: tall)), (main, y0, None, walls(m, lambda *_: high))])
    t = np.linspace(0, math.pi, 17)
    for u0, u1, q, y in ((20.4, face - .4, r, y0), (-10.8, 20.4, r - .35, y0 - .5)):
        p = np.column_stack([c + q * np.cos(t), y + q * np.sin(t)])
        for (v0, z0), (v1, z1) in zip(p[:-1], p[1:]):
            plane(m, [(u0, v0, z0), (u1, v0, z0), (u1, v1, z1), (u0, v1, z1)], LEAD)
        m.relief(Frame((u0, c, 0), (-1, 0, 0)), Polygon(np.column_stack([q * np.cos(t), y + q * np.sin(t)])), -.3, 0)
    fan = np.radians(np.linspace(90, 270, 11))
    for k0, k1 in zip(fan[:-1], fan[1:]):
        plane(m, [(-10.6 + 8.3 * math.cos(k0), c + 8.7 * math.sin(k0), y0), (-10.6 + 8.3 * math.cos(k1), c + 8.7 * math.sin(k1), y0), (-10.6, c, 30.6), (-10.6, c, 30.6)], LEAD)
    # The front: three doors, three great arches with a wheel in each, a row of small arches, and the round gable.
    F = Frame((face, c, 0), (1, 0, 0))
    holes, pitch = [], 5.7
    for x in (-pitch, 0, pitch):
        q = round_top(3.3, 6.6, x, 0, 8)
        holes.append(q)
        m.relief(F, q, -1.2, -1.18, WOOD, sides=False)
        m.relief(F, q.intersection(box(-99, 4.4, 99, 9)), -1.18, -1.1, STONE)
        m.relief(F, petals(x, 5.35, .9, 6), -1.1, -1.08, GLASS, sides=False)
        FR.grille(m, F, x - 1.65, x + 1.65, .1, 2.6, -.25)
        m.relief(F, q.buffer(.75).difference(q.buffer(.3)).intersection(box(-99, 4.6, 99, 99)), 0, .2)
        holes.append(lights(m, F, x, 9.9, 4.1, 7.3, 3, 0))
        for i in range(4):                                                                                  # the row of small arches above
            q = round_top(.95, 1.9, x + (i - 1.5) * 1.42, 19.5, 5)
            holes.append(q)
            m.relief(F, q, -.5, -.48, DARK, sides=False)
        for i in range(5):
            m.lathe(F.at([x + (i - 2) * 1.42, 19.3], .1), [(.24, 0), (.15, .2), (.15, 1.2), (.26, 1.45), (.26, 1.6)], 8)
    for x in (-pitch * 1.5, -pitch / 2, pitch / 2, pitch * 1.5):                                            # fat columns between the arches
        m.block(F, x - .62, x + .62, 9.0, 10.0, 0, .75)
        pillar(m, F.at([x, 10.0], .3), .42, 5.1, fluted=False)
        m.block(F, x - .6, x + .6, 15.1, 15.5, 0, .7)
        m.block(F, x - .5, x + .5, -1.5, 8.4, 0, .3)
    big = Point(0, 21.9).buffer(mid + .1, quad_segs=14).intersection(box(-99, 21.9, 99, 99))
    wheel = petals(0, 26.0, 2.7, 10)
    m.relief(F, disc(0, 26.0, 2.75, 10), -.62, -.6, GLASS, sides=False)
    wall(m, F, 0, box(-mid, -2.5, mid, 21.95).union(big), [*holes, disc(0, 26.0, 2.7, 10)], .6)
    m.relief(F, disc(0, 26.0, 2.7, 10).difference(wheel), -.45, -.15)
    for a, b, z in ((3.35, 2.95, .2), (3.0, 2.68, .35)):
        m.relief(F, disc(0, 26.0, a, 10).difference(disc(0, 26.0, b, 10)), 0, z)
    ring = lambda a, b: Point(0, 21.9).buffer(a, quad_segs=14).difference(Point(0, 21.9).buffer(b, quad_segs=14)).intersection(box(-99, 21.9, 99, 99))
    m.relief(F, ring(mid + .45, mid - .35), -.6, .5, back=True)
    m.relief(F, ring(mid - 1.6, mid - 1.85), 0, .2)
    for k in np.linspace(.12, math.pi - .12, 26):                                                           # letters in the round band
        m.relief(F, shapely.affinity.rotate(box(-.16, -.3, .16, .3).difference(box(-.05, -.3, .09, .12)), math.degrees(k) - 90, origin=(0, 0)).__class__(shapely.affinity.translate(shapely.affinity.rotate(box(-.16, -.3, .16, .3).difference(box(-.05, -.3, .09, .12)), math.degrees(k) - 90, origin=(0, 0)), (mid - .98) * math.cos(k), 21.9 + (mid - .98) * math.sin(k))), 0, .05, DARK, sides=False)
    # The tables of the law on its top.
    m.block(F, -1.1, 1.1, 31.3, 32.0, -.7, .6)
    for s in (-1, 1):
        m.relief(F, round_top(.75, 1.5, s * .4, 32.0, 5), -.3, .3, back=True)
        m.lathe(F.at([s * 1.35, 31.2], 0), [(.3, 0), (.3, .5), (.15, .7), (0, 1.0)], 8)
    for y, t_, out in ((8.4, .55, .7), (18.0, .5, .55), (21.6, .5, .5)):
        m.ledge(F, -mid - .1, mid + .1, y, t_, 0, out)
        for x in np.arange(-mid + .2, mid, .62):
            m.block(F, x - .14, x + .14, y - .4, y, 0, out * .6)
    m.ledge(F, -mid, mid, 17.4, .22, 0, .2)
    for s in (-1, 1):                                                                                        # the two sides
        w = (half - mid)
        G = F.moved(z=-.5)
        x = s * (mid + w / 2)
        hs = [lights(m, G, x, 10.2, 3.0, 5.6, 2, 0)]
        q = round_top(1.7, 3.6, x, 0, 6)
        hs.append(q)
        m.relief(G, q, -.5, -.48, WOOD, sides=False)
        m.relief(G, q.buffer(.3).difference(q), 0, .15)
        hs.append(disc(x, 6.4, .95, 6))
        m.relief(G, disc(x, 6.4, .95, 6), -.5, -.48, GLASS, sides=False)
        m.relief(G, disc(x, 6.4, .95, 6).difference(petals(x, 6.4, 1.0, 6)), -.4, -.2)
        m.relief(G, disc(x, 6.4, 1.25, 6).difference(disc(x, 6.4, .95, 6)), 0, .18)
        for k in (-1, 0, 1):
            q = round_top(.8, 2.0, x + k * 1.2, 19.0, 5)
            hs.append(q)
            m.relief(G, q, -.4, -.38, GLASS, sides=False)
        wall(m, G, 0, box(x - w / 2, -2.5, x + w / 2, 23.2), hs, .55)
        for y, t_, out in ((8.4, .55, .5), (18.0, .4, .35), (21.7, .6, .6)):
            m.ledge(G, x - w / 2 - .1, x + w / 2 + .1, y, t_, 0, out)
        for k in np.arange(x - w / 2 + .3, x + w / 2, .62):
            m.block(G, k - .14, k + .14, 21.3, 21.7, 0, .4)
        for k in (-1, 0, 1):
            m.block(G, x + k * w * .42 - .4, x + k * w * .42 + .4, 22.3, 24.0, -.6, .35)
            m.lathe(G.at([x + k * w * .42, 24.0], -.1), [(.6, 0), (.6, .15), (.1, .6), (0, .7)], 4, STONE, True, math.pi / 4)
        E = Frame((face - .35, c + s * half, 0), (0, s, 0))
        m.relief(E, box(-.35, -2.5, .35, 23.2), -.1, 0)
        E = Frame((face - .3, c - s * mid, 0), (0, -s, 0))
        m.relief(E, box(-.3, -2.5, .3, 22), -.1, 0)
    return whole


# --- Saint-Louis d'Antin and the Lycée Condorcet: Brongniart's convent of 1782 -----------------------------------------------------------------------------------------

def temple_front(m, F, half, eave, tip, attic, door, church=True):
    """A plain wall of even stones with a door between two niches, below a gable, with a second wall above and behind it."""
    base = 1.6 if church else .2
    q = box(-door / 2, base, door / 2, base + 4.4)
    holes = [q]
    m.relief(F, q, -.6, -.58, WOOD, sides=False)
    m.block(F, -.05, .05, base, base + 3.4, -.58, -.5, DARK)
    m.relief(F, q.buffer(.3, join_style="mitre").difference(q).intersection(box(-9, base, 9, 99)), 0, .15)
    for s in (-1, 1):
        n = round_top(1.25, 3.0, s * half * .58, base + 1.2, 6)
        holes.append(n)
        m.relief(F, n, -.5, -.48, STONE, sides=False)
        m.block(F, s * door * .62 - .16, s * door * .62 + .16, base + 4.0, base + 5.0, 0, .45)
    wall(m, F, 0, box(-half, -2.5, half, eave), holes, .6)
    m.block(F, -door * .8, door * .8, base + 5.0, base + 5.25, 0, .75)
    hood(m, F, 0, base + 5.25, door * .8, .85, .6, "round", thick=.6, crest=False)
    beam_on(m, F, -half, half, eave - 1.5, eave, .05, kind="plain", z_back=-.4)
    hood(m, F, 0, eave, half + .4, tip - eave, .35, thick=.6, crest=False)
    B = F.moved(z=-1.0)
    m.relief(B, box(-half, eave - 1, half, attic), -.5, 0)
    m.ledge(B, -half - .2, half + .2, attic - .5, .5, 0, .5)
    if church:
        steps(m, F, -3.4, 3.4, 3.6, 0, 0, base, 9)
        cross_on(m, *F.at([0, 0], -.1)[:2], tip + .4, 1.6)


def condorcet(m, plans):
    school = plans["0000000309676155"]
    nave = plans["0000000245201643"].buffer(.35, join_style="mitre")
    south = nave.intersection(box(-99, -99, 20.0, 99))
    strip = school.intersection(box(12.0, 5, 20.0, 30.9))
    low = school.difference(nave.buffer(.02)).intersection(box(-999, -999, -17.4, 5.2).union(box(-999, -999, -64, 45)))                  # two storeys to the west and the south
    corner = school.intersection(box(12.0, 30.9, 21.2, 60)).intersection(box(10.8, 0, 99, 99))
    rest = school.difference(strip.buffer(.02)).difference(corner.buffer(.02)).difference(nave).difference(low.buffer(.02)).intersection(box(-999, -999, 12.8, 999))
    plain = dict(pitch=3.6, rows=[dict(y=1.0, high=2.8, wide=1.4), dict(y=5.9, high=2.6, wide=1.4), dict(y=10.4, high=2.3, wide=1.3)], ledges=[(4.8, .3, .15), (9.4, .25, .12), (13.9, .6, .45)])
    two = dict(plain, rows=plain["rows"][:2], ledges=[(4.8, .3, .15), (9.4, .6, .45)])
    court = dict(pitch=3.4, rows=[dict(y=6.6, high=2.4, wide=1.3), dict(y=10.4, high=2.3, wide=1.3)], ledges=[(9.4, .25, .12), (13.9, .6, .45)])
    side_ = dict(pitch=6.0, rows=[dict(y=8.4, high=3.6, wide=2.6, top="arch", fill="iron", sill=False)], ledges=[(-.2, 1.0, .12), (13.9, .6, .45)])
    inside = box(-17.2, 5.4, 12.9, 31.2)
    pick = lambda q, n, l: court if inside.buffer(.5).contains(Point(q)) else plain
    shell(m, [(south, 14.5, None, walls(m, lambda q, n, l: None if n[0] > .9 else side_)), (rest, 14.5, [(.4, 14.8), (3.2, 17.9), (5.0, 18.6)], walls(m, pick)), (low, 10.0, [(.4, 10.3), (3.2, 12.4), (5.0, 12.9)], walls(m, lambda q, n, l: two)), (corner, 14.5, [(.4, 14.8), (4.4, 15.9)], walls(m, lambda q, n, l: None if n[0] > .9 and l > 6 else plain)),
        (strip, 11.4, FLAT, walls(m, lambda q, n, l: None if n[0] > .9 else court))])
    x0, y0, x1, y1 = south.bounds
    v = (y0 + y1) / 2
    for end, hip in ((x0, 0), (19.8, 5.5)):
        tent(m, ((x0 + 19.8) / 2, v), (end, v), (y1 - y0) / 2 + .2, 14.5, 18.1, SLATE, hip)
    m.relief(Frame((x0 + .1, v, 0), (-1, 0, 0)), Polygon([(-5.6, 14.4), (5.6, 14.4), (0, 18.1)]), -.3, 0)
    m.lathe((-13.5, v, 0), [(1.0, 16.5), (1.0, 20.2), (1.2, 20.4), (.8, 20.8), (.1, 22.2)], 8, SLATE)
    F = Frame((20.95, -.45, 0), (1, 0, 0))
    temple_front(m, F, 5.75, 10.4, 12.6, 14.6, 2.6)
    for s in (-1, 1):
        m.relief(Frame((20.4, -.45 + s * 5.75, 0), (0, s, 0)), box(-.6, -2.5, .6, 10.4), -.2, 0)
    y0, y1 = 30.75, 42.6
    G = Frame((21.7, (y0 + y1) / 2, 0), (1, 0, 0))
    temple_front(m, G, (y1 - y0) / 2, 10.4, 12.6, 14.6, 2.4, church=False)
    for s in (-1, 1):
        m.relief(Frame((21.0, G.o[1] + s * (y1 - y0) / 2, 0), (0, s, 0)), box(-.8, -2.5, .8, 10.4), -.2, 0)
    # The wall between them: courses of stone, two carved panels, and the gate with its four columns.
    a, b = (19.95, 5.2), (20.35, 30.75)
    F, l = between(a, b)
    q = round_top(3.0, 5.4, 0, 0, 8)
    m.relief(F, q, -.8, -.78, WOOD, sides=False)
    m.relief(F, q.buffer(.32).difference(q).intersection(box(-9, 0, 9, 9)), 0, .16)
    holes = [q]
    for s in (-1, 1):
        for x in (4.8, 10.6):
            n = round_top(1.2, 2.8, s * x, 1.8, 6)
            holes.append(n)
            m.relief(F, n, -.5, -.48, STONE, sides=False)
        panel = box(s * 7.7 - 1.9, 5.6, s * 7.7 + 1.9, 7.2)
        m.relief(F, panel.buffer(.15, join_style="mitre").difference(panel), 0, .12)
        frieze(m, F, s * 7.7 - 1.85, s * 7.7 + 1.85, 5.62, 7.15, .12, .09, 3 + s)
        for x in (2.25, 3.35):
            pillar(m, F.at([s * x, .3], .9), .36, 4.6, order="doric", fluted=False)
        m.block(F, s * 2.8 - 1.1, s * 2.8 + 1.1, -1.5, .3, 0, 1.45)
        beam_on(m, F, s * 2.8 - 1.0, s * 2.8 + 1.0, 4.9, 6.2, 1.25, z_back=-.1)
    wall(m, F, 0, box(-l / 2, -2.5, l / 2, 11.4), holes, .6)
    m.ledge(F, -l / 2, l / 2, 7.9, .3, 0, .2)
    m.ledge(F, -l / 2, l / 2, 10.8, .6, 0, .55)
    # The cloister: a flat roof on sturdy columns without feet, all around the court.
    ring = inside.intersection(school.buffer(6, join_style="mitre")).difference(school).difference(nave)
    inner = box(-13.4, 9.6, 9.0, 27.2)
    slab(m, ring.difference(inner), 6.1)
    slab(m, ring.difference(inner), 5.0, up=False)
    c = np.array(shapely.geometry.polygon.orient(inner, 1.0).exterior.coords)[::-1]
    for a, b in zip(c[:-1], c[1:]):
        F, l = between(a, b)
        m.block(F, -l / 2 - .5, l / 2 + .5, 4.9, 5.9, -1.0, 0)
        m.ledge(F, -l / 2, l / 2, 5.7, .45, 0, .35)
        n = int(round(l / 2.9))
        for i in range(n):
            pillar(m, F.at([-l / 2 + (i + .5) * l / n, 0], -.5), .45, 4.9, order="doric", fluted=False)
    return school.union(nave).union(box(20.5, -3.9, 24.6, 3.0)).union(box(19, 2, 21.4, 43).intersection(box(0, 14.0, 99, 21.6)))


#       place, direction of u, height of its ground, ids of the houses it replaces
PLACES = {
    "assomption": (650521.0, 6863262.0, -25.0, 32.05, ("0000000245199187",)),
    "carmes": (650857.0, 6861150.0, -82.0, 39.1, ("0000000241935019",)),
    "expiatoire": (650348.0, 6863957.0, 5.0, 32.15, ("0000000000157259", "0000000000157258")),
    "nevsky": (648806.9, 6864401.9, 129.5, 45.2, ("0000000245164852",)),
    "oratoire": (651576.0, 6862604.0, -128.0, 34.5, ("0000000000161078", "0000000000161506", "0000000000161068", "0000000000161073", "0000000245185051")),
    "synagogue": (651328.0, 6864155.0, -91.5, 32.25, ("0000000245192027",)),
    "condorcet": (650713.0, 6864046.0, -2.0, 32.6, ("0000000245201643", "0000000309676155"))}


def build(name, homes, survey, part=0):
    CP.FOOT = -2.5
    return PA.placed(PLACES[name], globals()[name], homes, survey, part)
