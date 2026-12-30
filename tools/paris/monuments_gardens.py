"""The statues of the great gardens for bake.py: the Luxembourg with its twenty queens, the Tuileries, the Carrousel with Maillol's women. The figures come from figures.py, what they stand on from pedestals.py.

GARDENS has a line for every statue: where it stands (Lambert 93), where it looks (degrees from the east, or a point), and what it is: a function of this script with its
arguments. LOW has the height of the ground there (m above the sea), taken from the finished map. A landmark is a group of them that lie close together, so that only those near the player cost anything. Places were read from the aerial photo where the sky is open over them, and otherwise from the list of the city's
works in Wikidata (right to about 5 m), set straight along the axis of the garden. What came after 1984 is left out: the works of 1998 to 2000 in the Tuileries, Rodin's bronzes by the Orangerie, Zweig, Mendès France,
the slaves' monument. Maillol's women have moved since: on the lawns of 1984 their places are invented.
"""
import math

import numpy as np
import shapely
from shapely.geometry import LineString, Point, Polygon, box

import figures
import monuments_statues as ST_
import palaces as PA
import pedestals as PD
from churches_west import TRAVERTINE as MARBLE
from louvre import BRONZE
from monuments import ROSE, limb
from notre_dame import IRON, STONE, Frame, Model
from palaces import VERDIGRIS
from pedestals import BACK, FRONT, LEFT, RIGHT, UP, boards, circle, field, group, moulded, pedestal, slab, steps, turned, words
from towers import BROWN

USES = (figures, PD, ST_)
REACH = 700.0


# --- What they are. Each is drawn around the origin, looks along u and returns what one cannot walk through -----------------------------------

def stood(m, name, high, wide=.62, top=1.2, finish=MARBLE, stone=STONE, **more):
    """A figure on a block."""
    return ST_.standing(m, name, high, wide, wide, top, finish, stone, **{"stairs": 0, "out": .1, "plinth": .06, **more})


def lain(m, name, high, top=1.0, finish=MARBLE, stone=STONE, flip=False):
    """A lying figure on a long block, its middle over that of the block."""
    s = high / figures.TALL
    shape = slab(.62 * s, 1.18 * s)
    pedestal(m, shape, 0, top, stone, .1, .3, .25)
    figures.put(m, FRONT, name, .29 * s * (1 if flip else -1), top + .02, 0, high, finish, flip=flip)
    return PD.grown(shape, .1)


def queen(m, name, flip=False, turn=0.0):
    """One of the twenty queens and saints of France, 1843-1848: marble, 2.8 m tall, on a block as high as a man."""
    return stood(m, name, 2.75, .66, 2.15, out=.14, plinth=.09, flip=flip, turn=turn)


def on_column(m, name, flip=False):
    """A small marble on a tall column of coloured stone."""
    moulded(m, slab(.62, .62), [(.1, -.6), (.1, .25), (0, .35), (0, .95), (.08, 1.05), (.08, 1.15), (0, 1.2)], STONE)
    m.lathe((0, 0, 1.2), [(.5, 0), (.5, .1), (.4, .2), (.36, .3), (.35, 1.8), (.31, 4.2), (.31, 4.25), (.36, 4.35)], 20, ROSE)
    moulded(m, slab(.33, .33), [(0, 5.5), (.08, 5.7), (.12, 5.75), (.12, 5.9)], STONE)
    figures.put(m, FRONT, name, 0, 5.9, 0, 1.6, MARBLE, flip=flip)
    return slab(.75, .75)


def headed(m, name, top=1.9, high=.75, finish=MARBLE, stone=STONE, wide=.36, women=(), text=(), low=0.0, other=None):
    """A bust on a stele. women: figures at its foot (name, how far to the viewer's right, forward, z, high, turn)."""
    if women:
        moulded(m, slab(1.15, 1.35), [(.08, -.6), (.08, .3), (0, .38), (0, .5)], stone)
        low = .5
    pedestal(m, slab(wide, wide * 1.05), low, top, stone, .09, .3, .22, low=low if women else None)
    PD.bust(m, FRONT, 0, top + .24 * high / .47, 0, high, name, finish)
    if text:
        words(m, FRONT.moved(z=wide), text, (low + top) / 2 + .06, .11)
    for w, x, y, z, h, turn in women:
        figures.put(m, FRONT, w, x, y, z, h, finish if other is None else other, turn=turn, flip=x > 0)
    return slab(1.25, 1.45) if women else slab(wide + .1, wide + .15)


def group_on(m, rows, a, b, top, finish=BRONZE, stone=STONE, **more):
    """Several figures on one block."""
    pedestal(m, slab(a, b), 0, top, stone, more.get("out", .1), min(.5, top * .3), min(.35, top * .22))
    if top > 1.3:
        for F, half in boards(a, b):
            field(m, F, half - .15, min(.5, top * .3) + .12, top - min(.35, top * .22) - .1, stone)
    moulded(m, slab(a * .94, b * .94), [(0, top), (0, top + .08)], finish)
    group(m, FRONT, [(n, x, top + .06 + y, z, h, *t) for n, x, y, z, h, *t in rows], finish)
    return slab(a + .1, b + .1)


def on_vase(m, high=1.9, top=1.15, wide=.75, stone=STONE):
    """One of the great vases."""
    pedestal(m, slab(wide, wide), 0, top, stone, .1, .3, .25)
    PD.vase(m, (0, 0, top), high, MARBLE)
    return slab(wide + .1, wide + .1)


def silene(m):
    """Dalou, 1885: the drunken Silenus on his donkey, held up by a heap of nymphs and children. Bronze, green all over."""
    moulded(m, slab(1.6, 1.3), [(.12, -.6), (.12, .2), (0, .3), (0, 1.42), (.07, 1.5), (.07, 1.62), (0, 1.66)], STONE)
    z = 1.66
    PD.rocks(m, [(-.7, -.5, z, .8, .45), (.4, .5, z, .85, .4), (.3, -.5, z, .7, .3)], VERDIGRIS, 5)
    figures.put(m, FRONT, "horse_stand", -.15, z + .3, -.2, 1.05, VERDIGRIS, turn=62, nod=-8)
    group(m, FRONT, [("seated_nude", -.2, z + 1.25, -.1, 1.7, 12), ("push", -.95, z + .15, .1, 1.6, 55), ("nymph_urn", .85, z + .2, .15, 1.55, -50), ("youth", .5, z + .15, -.75, 1.65, -130),
        ("putto", -.55, z + .25, .85, 1.5, 25), ("putto", .55, z + .22, .95, 1.4, -35, True), ("gown_step", -.75, z + .15, -.8, 1.55, 140)], VERDIGRIS)
    figures.put(m, FRONT, "seated_nude", .15, z + .12, 1.05, 1.45, VERDIGRIS, nod=48)
    return slab(1.7, 1.4)


def delacroix(m):
    """Dalou, 1890: the painter's bust over his basin. Time lifts Glory up to him, Apollo claps."""
    shape = box(-2.6, -4.2, 2.6, 4.2)
    PD.basin(m, shape, .4, .55, .36, MARBLE)
    m.block(turned(0, (-2.6, 0)), -4.2, 4.2, -.5, 1.55, -.5, 0, MARBLE)
    m.ledge(turned(0, (-2.6, 0)), -4.3, 4.3, 1.5, .18, -.6, .1, MARBLE)
    for e in (-1, 1):
        pedestal(m, slab(.45, .45, o=(-2.6, e * 4.2)), 0, 1.9, MARBLE, .1, .3, .3)
        PD.lion_head(m, turned(0, (-2.6, 0)), e * 2.2, 1.05, .02, .35, BRONZE, water=(.6, .5))
    for k, (r, h) in enumerate(((1.75, .62), (1.4, .86), (1.05, 1.1))):
        moulded(m, slab(r, r * 1.15, o=(-.3, 0)), [(.03, h - .3 if k else -.4), (.03, h - .04), (0, h)], MARBLE)
    pedestal(m, slab(.52, .55, o=(-.6, 0)), 1.1, 4.3, MARBLE, .16, .55, .45, low=1.1)
    PD.bust(m, turned(0, (-.6, 0)), 0, 4.75, 0, 1.0, "coat_stand", BRONZE)
    group(m, FRONT, [("angel", -.15, 1.95, .35, 1.7, 160), ("push", .35, 1.05, .45, 1.75, -150), ("seated_raise", .95, 1.05, .1, 1.7, -40, True)], BRONZE)
    return shape.union(box(-3.2, -4.7, -2.5, 4.7))


def scheurer(m):
    """Dalou, 1908: an obelisk between Truth and Justice, on steps. Scheurer-Kestner had stood up for Dreyfus."""
    shape = slab(1.15, 1.35)
    foot, z = steps(m, PD.grown(shape, .35), 6, .17, .34)
    pedestal(m, shape, z, z + 1.5, STONE, .12, .3, .25, low=z)
    y = z + 1.5
    pedestal(m, slab(.62, .66), y, y + 2.0, STONE, .12, .35, .35, low=y)
    m.quads(*_spike(.5, .54, y + 2.0, .3, .32, y + 6.6, y + 7.0), STONE)
    figures.put(m, LEFT, "saint_woman", 0, y, .95, 2.15, STONE, nod=6)
    figures.put(m, RIGHT, "gown_rest", 0, y, .95, 2.15, STONE, nod=6, flip=True)
    return foot


def _spike(a, b, z0, a1, b1, z1, tip):
    """An obelisk: four slanted sides and a point."""
    c = lambda a, b, z: np.array([[a, -b, z], [a, b, z], [-a, b, z], [-a, -b, z]], float)
    rings = [c(a, b, z0), c(a1, b1, z1), c(.02, .02, tip)]
    q = np.concatenate([np.stack([p, np.roll(p, -1, axis=0), np.roll(r, -1, axis=0), r], axis=1) for p, r in zip(rings, rings[1:])])
    n = np.cross(q[:, 1] - q[:, 0], q[:, 3] - q[:, 0])
    return q, n / np.linalg.norm(n, axis=1)[:, None]


def _stag(m, F, x, y, z, high, finish, antlers=True, turn=0.0):
    """A slender horse with a short tail makes a deer."""
    figures.put(m, F, "horse_stand", x, y, z, high, finish, turn=turn)
    s = high / figures.TALL
    t = math.radians(turn)
    at = lambda q: F.at([x, y], z) + q[0] * s * (math.cos(t) * F.r - math.sin(t) * F.n) + np.array([0, 0, q[1] * s]) + q[2] * s * (math.sin(t) * F.r + math.cos(t) * F.n)
    p = figures.shape("horse_stand", "light")[0].reshape(-1, 3)
    crown = p[p[:, 1] > p[:, 1].max() - .08].mean(axis=0)
    if antlers:
        for e in (-1, 1):
            beam = [(crown[0] + e * a, crown[1] + b, crown[2] + c) for a, b, c in ((.04, -.02, 0), (.2, .2, -.16), (.42, .5, -.24), (.46, .85, -.1), (.36, 1.1, .06))]
            limb(m, np.array([at(q) for q in beam]), np.array((.05, .045, .038, .03, .012)) * s, finish, 5)
            for k, (a, b, c) in ((1, (.1, .2, .3)), (2, (.16, .22, .26)), (3, (.22, .2, .04)), (3, (-.05, .28, -.12))):
                q = np.array(beam[k])
                limb(m, np.array([at(q), at(q + np.array([e * a, b, c]) * .55), at(q + np.array([e * a * .9, b * 1.25, c]))]), np.array((.034, .026, .008)) * s, finish, 4)


def harde(m):
    """Le Duc, 1885: a stag, his doe and a fawn hold still and listen."""
    moulded(m, slab(1.5, .95), [(.1, -.6), (.1, .15), (0, .22), (0, .95), (.05, 1.0), (0, 1.05)], STONE)
    PD.rocks(m, [(.2, 0, 1.05, .9, .22), (-.7, .1, 1.05, .8, .2)], VERDIGRIS, 3)
    _stag(m, FRONT, 0, 1.2, -.1, 1.42, VERDIGRIS)
    _stag(m, FRONT, -.62, 1.2, .3, .98, VERDIGRIS, False, -14)
    _stag(m, FRONT, .6, 1.2, -.35, .62, VERDIGRIS, False, 30)
    return slab(1.6, 1.05)


def piece(m, F, name, keep, x, y, z, high, finish, turn=0.0, flip=False, deep=1.0, version="whole", origin=(0, 0, 0)):
    """Part of a statue: keep(across, up, forward) says which triangles by their middles, in the figure's own metres (1.72 m tall). origin: what comes to stand at x, y, z. deep: flattened, for masks."""
    p, n = figures.shape(name, version)
    ok = keep(*p.mean(axis=1).T)
    p, n = (p[ok] - np.array(origin, float)) * [1, 1, deep], n[ok] / [1, 1, deep]
    n = n / np.maximum(np.linalg.norm(n, axis=-1, keepdims=True), 1e-9)
    s, e = high / figures.TALL, -1 if flip else 1
    c, d = math.cos(math.radians(turn)), math.sin(math.radians(turn))
    put = lambda a: (a[..., :1] * e * c + a[..., 2:] * d) * F.r + a[..., 1:2] * UP + (a[..., 2:] * c - a[..., :1] * e * d) * F.n
    m.add(F.at([x, y], z) + put(p) * s, put(n), finish)


def face(m, F, name, x, y, z, high, finish, deep=1.0, turn=0.0):
    """A mask, y: its middle. high: from the chin to the hair."""
    piece(m, F, name, lambda a, b, c: (b > 1.52) & (c > .02), x, y, z, high * figures.TALL / .27, finish, turn, deep=deep, version="light", origin=(0, 1.655, .02))


def boar(m, F, x, y, z, long, finish, turn=0.0):
    """It lies on its side."""
    G = turned(turn, (0, 0)) if F is None else F
    p = lambda *q: np.array([G.at([x + a * long, y + b * long], z + c * long) for a, b, c in q])
    r = lambda *q: np.array(q) * long
    limb(m, p((-.44, .14, 0), (-.4, .15, 0), (-.2, .17, 0), (.05, .18, 0), (.22, .16, .02), (.36, .12, .05), (.5, .07, .09), (.52, .07, .09)), r(.03, .11, .17, .19, .16, .11, .05, .03), finish, 10)
    for a, b, c in ((-.3, .16, .22), (-.2, .04, .3), (.12, .14, .24), (.2, .03, .32)):
        limb(m, p((a, b, .08), (a + .03, b * .7, c), (a - .02, .03, c + .1)), r(.07, .035, .02), finish, 6)
    for a in (.1, .2):
        limb(m, p((a + .1, .22, -.02), (a + .06, .32, -.03)), r(.045, .005), finish, 5)
    limb(m, p((.42, .1, .12), (.46, .15, .16)), r(.02, .004), finish, 5)


def with_prey(m, beast="lion_walk", prey="ostrich", a=1.55, b=.8, top=1.15, high=1.62, finish=VERDIGRIS):
    """Cain's animals over what they have caught."""
    moulded(m, slab(a, b), [(.1, -.6), (.1, .15), (0, .22), (0, top - .1), (.05, top - .05), (0, top)], STONE)
    PD.rocks(m, [(.55, 0, top, .8, .2), (-.6, 0, top, .8, .18)], finish, 9)
    figures.put(m, FRONT, beast, 0, top + .12, -.15, high, finish)
    if prey == "ostrich":
        PD.ellipsoid(m, (.75, .1, top + .3), (.55, .34, .26), finish)
        limb(m, [(1.15, .15, top + .3), (1.45, .4, top + .22), (1.3, .62, top + .16), (.95, .66, top + .14)], (.09, .06, .05, .08), finish, 6)
        for e in (-1, 1):
            limb(m, [(.4, e * .2, top + .25), (-.2, e * .5, top + .2), (-.75, e * .55, top + .12)], (.1, .06, .04), finish, 5)
    elif prey == "crocodile":
        limb(m, [(1.5, -.5, top + .14), (1.1, -.35, top + .2), (.3, .1, top + .26), (-.6, .4, top + .2), (-1.4, .6, top + .08)], (.07, .16, .3, .2, .03), finish, 7)
    else:                                                                # a peacock for the cubs, its tail spread over the ground
        limb(m, [(.75, -.55, top + .3), (.95, -.4, top + .34), (1.12, -.12, top + .32), (1.15, .1, top + .26)], (.05, .15, .17, .08), finish, 9)
        limb(m, [(.85, -.5, top + .36), (.72, -.72, top + .3), (.85, -.85, top + .22), (.95, -.84, top + .2)], (.07, .04, .05, .01), finish, 6)
        for k in range(6):
            a = math.radians(62 + 13 * k)
            limb(m, [(1.13, .05, top + .3), (1.13 + .45 * math.cos(a), .05 + .4 * math.sin(a), top + .24), (1.13 + .9 * math.cos(a), .05 + .75 * math.sin(a), top + .12)], (.05, .07, .06), finish, 5)
        for e in (-1, 1):
            figures.put(m, FRONT, "lion_lie", e * .5, top + .1, .5, high * .36, finish, turn=e * 40)
    return slab(a + .1, b + .1)


def masks(m):
    """Astruc, 1883: a boy sells the masks of the great men of his day, Hugo's in his hand, the others at his feet."""
    z = 1.75
    pedestal(m, slab(.62, .62), 0, z, STONE, .13, .5, .4)
    moulded(m, circle(.56, 18), [(0, z), (0, z + .1)], BRONZE)
    figures.put(m, FRONT, "groom", 0, z + .35, 0, 1.68, BRONZE, turn=12, flip=True)
    p = figures.shape("groom", "light")[0].reshape(-1, 3)
    x, y, zz = p[p[:, 1].argmax()] * 1.68 / figures.TALL
    c, s = math.cos(math.radians(12)), math.sin(math.radians(12))
    face(m, FRONT, "saint", -x * c + zz * s, z + .35 + y + .06, x * s + zz * c + .02, .3, BRONZE)
    for k, name in enumerate(("coat_worker", "thinker", "coat_stand", "saint", "coat_wide", "thinker", "coat_worker", "saint")):
        a = k * math.pi / 4 + .3
        G = turned(math.degrees(a), (.42 * math.cos(a), .42 * math.sin(a)))
        face(m, G, name, 0, z + .24, 0, .27, BRONZE)
    return slab(.75, .75)


def le_play(m):
    """Allar, 1906: he sits in his armchair and thinks."""
    return stood(m, "seated_coat", 2.3, 1.0, 1.9, BRONZE, back=.15, text=("LE PLAY",), stairs=1)


def sand(m):
    """Sicard, 1904: George Sand sits on a rock with a book, in white marble."""
    moulded(m, slab(1.35, 1.1), [(.1, -.6), (.1, .1), (0, .16), (0, .95), (-.05, 1.0)], STONE)
    words(m, FRONT.moved(z=1.35), ("GEORGE SAND",), .5, .16)
    PD.rocks(m, [(-.2, 0, 1.0, .95, .5), (.6, .2, 1.0, .5, .2)], MARBLE, 2)
    figures.put(m, FRONT, "seated_gown", 0, 1.05, -.25, 2.25, MARBLE)
    return slab(1.45, 1.2)


def verlaine(m):
    """Rodo, 1911: the poet's head on a tall stone, with three women's faces in it."""
    moulded(m, circle(.62, 20), [(.1, -.6), (.1, .15), (0, .22), (-.06, 1.5), (-.02, 2.0), (-.02, 2.6), (-.2, 2.9), (-.25, 3.0)], STONE)
    for a in (0, 120, 240):
        F = turned(a, (.5 * math.cos(math.radians(a)), .5 * math.sin(math.radians(a))))
        m.buds(F.at([0, 1.85], .02), (.17, .24, .14), STONE)
        m.buds(F.at([0, 1.98], -.04), (.24, .26, .14), STONE)
    m.buds((0, 0, 3.3), (.27, .25, .36), STONE)
    PD.bust(m, FRONT, 0, 3.05, 0, .8, "saint", STONE)
    return circle(.7, 12)


def liberty(m):
    """Bartholdi's own small Liberty, cast in 1889 and put up here in 1906. She stood in this lawn until 2012, when the museum took her in."""
    shape = slab(.72, .72)
    foot, _ = steps(m, PD.grown(shape, .25), 1)
    pedestal(m, shape, .16, 2.3, STONE, .16, .5, .4)
    words(m, FRONT.moved(z=.72), ("LIBERTE",), 1.3, .14)
    figures.put(m, FRONT, "liberty", 0, 2.3, 0, PD.tall("liberty", 2.87), VERDIGRIS)
    return foot


def students(m):
    """Watkin, 1956: six young people stand together before the firing squad. For the students who died in the Resistance."""
    moulded(m, box(-1.3, -2.1, 1.3, 2.1), [(0, -.6), (0, .35)], STONE)
    group(m, FRONT, [("youth", -1.25, .35, -.2, 2.3, 14), ("gown_rest", -.55, .35, .25, 2.2, 6), ("coat_worker", .15, .35, -.1, 2.35, 0), ("youth", .8, .35, .3, 2.25, -8, True), ("push", 1.4, .35, -.2, 2.3, -20), ("gown_step", -.1, .35, -.75, 2.2, 0)], BRONZE)
    return box(-1.35, -2.15, 1.35, 2.15)


def effort(m):
    """Roche, 1907: Hercules pushes the rocks aside for the river."""
    PD.boulder(m, Polygon([(-1.4, -1.3), (1.2, -1.5), (1.6, .3), (.7, 1.6), (-1.2, 1.4)]), 1.1, STONE, 4, .3, 4)
    PD.rocks(m, [(-.5, -.9, .9, .8, 1.3), (-.8, .2, .9, .6, .9)], STONE, 8)
    figures.put(m, FRONT, "hercules", .15, .95, .2, 1.9, BRONZE, turn=-35, nod=16)
    return Point(0, 0).buffer(1.7, 4)


def family(m):
    """Daillion, 1889: the joys of the family, in marble."""
    return group_on(m, [("seated_gown", -.15, 0, -.1, 2.0, 0), ("coat_worker", .75, 0, -.25, 2.05, -30), ("putto", -.8, 0, .45, 1.9, 25), ("putto", .45, 0, .75, 1.7, -10, True)], 1.2, 1.3, 1.0, MARBLE)


def watteau(m):
    """Gauquié, 1896: a lady offers flowers to the painter's silver bust, on a round bench."""
    base = Polygon(PD.half(2.0, 18, .4))
    moulded(m, base, [(.05, -.6), (.05, .15), (0, .2)], MARBLE)
    pedestal(m, slab(.4, .42, o=(-.2, 0)), .2, 2.6, MARBLE, .1, .4, .35, low=.2)
    PD.bust(m, turned(0, (-.2, 0)), 0, 3.0, 0, .85, "coat_wig", VERDIGRIS)
    group(m, FRONT, [("gown_raise", .85, .2, .3, 1.8, -35)], MARBLE)
    PD.vase(m, (.2, -.95, .2), .7, MARBLE)
    return base


def fabre(m):
    """Marqueste, 1903: the novelist's head over a shepherdess with her goat."""
    moulded(m, slab(1.0, 1.2), [(.08, -.6), (.08, .3), (0, .4), (0, .7)], MARBLE)
    pedestal(m, slab(.42, .45, o=(-.4, 0)), .7, 3.4, MARBLE, .12, .4, .4, low=.7)
    PD.bust(m, turned(0, (-.4, 0)), 0, 3.85, 0, .9, "saint", MARBLE)
    figures.put(m, FRONT, "gown_step", -.5, .7, .35, 1.8, BRONZE)
    _stag(m, FRONT, .6, .7, .2, .55, BRONZE, False, 25)
    return slab(1.1, 1.3)


def banville(m):
    """Roulleau, 1892: the poet's bust on a tall slab."""
    return headed(m, "coat_wide", 2.7, .95, BRONZE, STONE, .55, text=("BANVILLE",))


def leconte(m):
    """Puech, 1898: a winged Muse puts her arms around the poet's bust."""
    moulded(m, slab(1.2, 1.4), [(.1, -.6), (.1, .3), (0, .4), (0, .9)], MARBLE)
    pedestal(m, slab(.5, .5, o=(-.2, .2)), .9, 2.6, MARBLE, .08, .3, .3, low=.9)
    PD.bust(m, turned(0, (-.2, .2)), 0, 3.0, 0, 1.0, "saint", MARBLE)
    figures.put(m, FRONT, "angel", .75, .95, .25, 1.95, MARBLE, turn=-40)
    return slab(1.3, 1.5)


def dispute(m, a="gown_step", b="youth", finish=BRONZE):
    """Two figures that turn to each other."""
    return group_on(m, [(a, -.42, 0, 0, 1.9, 35), (b, .42, 0, .05, 1.95, -35)], .75, .95, 1.1, finish)


def mouth_of_truth(m):
    """Blanchard, 1871: a girl puts her hand into the mouth of the stone face."""
    pedestal(m, slab(.75, .75), 0, 1.1, STONE, .1, .3, .3)
    G = FRONT.moved(z=-.3)
    m.relief(G, Point(.32, 1.62).buffer(.5, 7), 0, .2, MARBLE)
    m.block(G, -.1, .74, 1.1, 1.3, -.08, .24, MARBLE)
    face(m, G, "saint", .3, 1.62, .15, .6, MARBLE, .8)
    figures.put(m, FRONT, "gown_step", -.3, 1.1, .15, 1.85, MARBLE, turn=30)
    return slab(.85, .85)


# --- The Tuileries ---------------------------------------------------------------------------------------------------------------------------

def pegasus(m, fame=False):
    """Coysevox, 1702: Fame and Mercury, each on a winged horse that leaps over a heap of arms, high above the gate."""
    shape = slab(1.75, 1.0)
    moulded(m, shape, [(.3, -2.5), (.3, .5), (.12, .62), (.12, .8), (0, .9), (0, 4.2), (.1, 4.3), (.1, 4.42), (.28, 4.6), (.32, 4.75), (.32, 4.95), (.1, 5.05)], STONE)
    for F, half in boards(1.75, 1.0):
        field(m, F, half - .25, 1.15, 3.9, STONE)
    z = 5.05
    moulded(m, slab(1.55, .8), [(0, z), (0, z + .22)], MARBLE)
    PD.rocks(m, [(.35, 0, z + .2, .7, .6), (-.3, .1, z + .2, .5, .5)], MARBLE, 6)
    for k, a in enumerate((-40, 15, 60)):                                 # flags and shields under the belly
        d = np.array([math.cos(math.radians(90 + a)), math.sin(math.radians(90 + a))])
        m.relief(RIGHT.moved(z=.12 + .06 * k), LineString([(-.1, z + .3), (-.1 + d[0] * 1.1, z + .3 + d[1] * .8)]).buffer(.05), -.03, .03, MARBLE, back=True)
    s = 1.95
    if fame:
        figures.put(m, FRONT, "horse_rear", 0, z + .2, -.35, s, MARBLE)
        figures.put(m, FRONT, "seated_raise", 0, z + 1.6, -.45, 1.55, MARBLE)
        limb(m, FRONT.at([(-.1, z + 2.75), (-.25, z + 3.0), (-.45, z + 3.35)], .1), (.025, .03, .1), MARBLE, 6)
    else:
        figures.put(m, FRONT, "ride_louis13", 0, z + .2, -.35, s, MARBLE, nod=-14)
    for e in (-1, 1):
        PD.wing(m, turned(90 * e, (.05, e * .28)), 0, z + 1.75, .02, 1.15, e, MARBLE, 20)
    return PD.grown(shape, .3)


def rivers(m, one=False, luck=0):
    """Two rivers lean against each other with their children (the Seine and the Marne, the Loire and the Loiret), or one lies there alone (the Nile, the Tiber). They lie across, their faces along u."""
    a, b = 1.15, 2.05 if not one else 1.9
    moulded(m, slab(a, b), [(.18, -.6), (.18, .2), (.05, .32), (0, .4), (0, 1.0), (.1, 1.12), (.1, 1.28), (0, 1.34)], STONE)
    for F, half in boards(a, b):
        field(m, F, half - .2, .5, .95, STONE)
    z = 1.34
    PD.rocks(m, [(-.3, -.2, z, .7, .45), (-.35, .5, z, .55, .4)], MARBLE, luck)
    if one:
        figures.put(m, FRONT, "river", .39 * (1 if luck % 2 == 0 else -1), z + .08, .05, 2.5, MARBLE, flip=luck % 2 == 0)
        for k in range(5):
            figures.put(m, FRONT, "putto", -1.2 + .55 * k, z + .05 + (.5 if k % 2 else 0), .45 if not k % 2 else -.35, 1.15, MARBLE, turn=40 * (k % 3 - 1), flip=k % 2 == 0)
    else:
        figures.put(m, FRONT, "river", -.6, z + .1, .1, 1.72, MARBLE, flip=True)
        figures.put(m, FRONT, "river_woman", .66, z + .1, .1, 1.72, MARBLE)
        figures.put(m, FRONT, "putto", -.1, z + .35, .45, 1.5, MARBLE, turn=-10)
        figures.put(m, FRONT, "putto", .55, z + .5, -.5, 1.5, MARBLE, turn=30, flip=True)
    return PD.grown(slab(a, b), .18)


def waldeck(m):
    """Marqueste, 1909: the Republic crowns Waldeck-Rousseau's bust before a tall wall."""
    m.block(FRONT, -2.0, 2.0, -.6, .5, -1.0, 1.3, STONE)
    m.block(FRONT, -1.5, 1.5, .5, 4.4, -.9, -.2, STONE)
    m.ledge(FRONT, -1.6, 1.6, 4.35, .3, -.95, .05, STONE)
    pedestal(m, slab(.4, .42), .5, 2.3, STONE, .08, .3, .3, low=.5)
    PD.bust(m, FRONT, 0, 2.7, 0, .95, "coat_stand", MARBLE)
    group(m, FRONT, [("gown_raise", -1.0, .5, .25, 2.25, 25), ("coat_worker", 1.0, .5, .3, 2.1, -30), ("putto", .5, .5, .8, 1.8, -10)], MARBLE)
    return box(-1.05, -2.05, 1.35, 2.05)


def perrault(m):
    """Pech, 1908: three children dance around the bust of the teller of tales; Puss in Boots stands by."""
    moulded(m, slab(1.3, 1.3, .3), [(.1, -.6), (.1, .3), (0, .4), (0, .8)], STONE)
    pedestal(m, slab(.42, .42), .8, 2.6, MARBLE, .1, .35, .3, low=.8)
    PD.bust(m, FRONT, 0, 3.0, 0, .9, "coat_wig", MARBLE)
    for a in (-60, 60, 180):
        F = turned(a, (.75 * math.cos(math.radians(a)), .75 * math.sin(math.radians(a))))
        figures.put(m, F, "putto", 0, .8, 0, 2.0, MARBLE, turn=70)
    figures.put(m, FRONT, "groom", 0, .8, .95, .75, MARBLE)
    return slab(1.4, 1.4, .3)


def ferry(m):
    """Michel, 1910: Ferry stands on his pillar in a frock coat, the Republic beside him and a teacher with a child below."""
    shape = slab(1.5, 1.8)
    foot, z = steps(m, PD.grown(shape, .3), 2)
    pedestal(m, shape, z, 1.5, STONE, .14, .4, .3, low=-.5)
    pedestal(m, slab(.75, .75, o=(-.3, 0)), 1.5, 3.9, STONE, .14, .45, .4, low=1.5)
    words(m, turned(0, (.45, 0)), ("JULES FERRY",), 2.8, .15)
    figures.put(m, turned(0, (-.3, 0)), "coat_stand", 0, 3.9, 0, 2.45, MARBLE)
    group(m, FRONT, [("gown_raise", -1.15, 1.5, .1, 2.1, 20), ("seated_gown", 1.05, 1.5, .25, 1.95, -20), ("putto", .45, 1.5, 1.0, 1.9, -30)], MARBLE)
    return foot


def cain(m):
    """Landowski, 1906: Cain's sons, the shepherd, the poet and the smith, walk side by side."""
    return group_on(m, [("youth", -.95, 0, .1, 2.5, 6), ("thinker", 0, 0, -.1, 2.55, 0), ("coat_worker", .95, 0, .15, 2.5, -6)], 1.0, 1.75, 1.2, BRONZE)


def centaur(m):
    """Marqueste, 1892: the centaur Nessus carries Dejanira off."""
    pedestal(m, slab(1.25, .8), 0, 1.25, STONE, .1, .4, .3)
    piece(m, FRONT, "horse_walk", lambda a, b, c: b < 1.36 - .6 * (c - .5), 0, 1.25, -.15, 1.45, MARBLE)
    piece(m, FRONT, "hercules", lambda a, b, c: (b > .9) & ((a > -.3) | (b > 1.05)), 0, 1.25 + 1.02, .4, 1.6, MARBLE, turn=-20, origin=(-.05, .9, .03))
    piece(m, FRONT, "seated_raise", lambda a, b, c: b > .06, .1, 1.25 + .62, -.42, 1.4, MARBLE, turn=62)
    return slab(1.35, .9)


def fight(m, a="youth", b="push", finish=MARBLE, top=1.25):
    """Two who wrestle: Theseus and the Minotaur, Alexander and the lion, Cain and his brother."""
    return group_on(m, [(a, -.2, 0, .1, 2.0, 25), (b, .32, 0, -.1, 1.75, -60, True)], .85, .85, top, finish)


def with_child(m, a="gown_rest", b="putto", finish=MARBLE, top=1.25):
    return group_on(m, [(a, -.15, 0, -.1, 2.05, 5), (b, .5, 0, .3, 1.85, -20)], .8, .85, top, finish)


def rhino(m):
    """Cain, 1882: a rhinoceros with a tiger under him and another on his back."""
    top = 1.5
    pedestal(m, slab(1.9, 1.0), 0, top, STONE, .12, .45, .35)
    PD.rocks(m, [(.7, 0, top, 1.0, .25), (-.8, 0, top, 1.0, .22)], VERDIGRIS, 12)
    z = top + .2
    limb(m, [(-1.45, 0, z + .95), (-1.3, 0, z + 1.0), (-.7, 0, z + 1.02), (0, 0, z + .98), (.6, 0, z + 1.05), (.95, 0, z + 1.0), (1.35, 0, z + .8), (1.75, 0, z + .62), (1.85, 0, z + .6)], (.1, .42, .56, .58, .54, .42, .32, .2, .06), VERDIGRIS, 12)
    for u, v in ((-1.05, -.3), (-1.05, .3), (.6, -.3), (.6, .3)):
        limb(m, [(u, v, z + .9), (u + .08, v, z + .45), (u, v, z + .1), (u + .05, v, z)], (.26, .17, .15, .17), VERDIGRIS, 8)
    limb(m, [(1.68, 0, z + .75), (1.8, 0, z + 1.05), (1.78, 0, z + 1.3)], (.12, .07, .01), VERDIGRIS, 7)
    limb(m, [(1.4, 0, z + .98), (1.45, 0, z + 1.18)], (.08, .01), VERDIGRIS, 6)
    for e in (-1, 1):
        limb(m, [(1.1, e * .2, z + 1.15), (1.05, e * .3, z + 1.4)], (.1, .02), VERDIGRIS, 5)
    figures.put(m, FRONT, "lion_walk", .3, z + 1.25, -.5, 1.0, VERDIGRIS, nod=14)
    limb(m, [(.2, .35, z + .1), (.6, .2, z + .16), (1.1, 0, z + .18), (1.45, -.15, z + .16), (1.65, -.3, z + .2), (1.8, -.38, z + .16)], (.1, .2, .22, .17, .15, .07), VERDIGRIS, 9)
    for e, q in ((-1, .5), (1, 1.3)):
        limb(m, [(q, .1, z + .16), (q + .1, .5, z + .1), (q + .35, .72, z + .05)], (.12, .08, .06), VERDIGRIS, 6)
    return slab(2.0, 1.1)


def two_lions(m, prey=True):
    """Cain, 1882: lion and lioness over a boar."""
    top = 1.5
    pedestal(m, slab(1.7, 1.15), 0, top, STONE, .12, .45, .35)
    PD.rocks(m, [(.6, 0, top, 1.0, .25), (-.8, 0, top, .9, .22)], VERDIGRIS, 15)
    figures.put(m, FRONT, "lion_walk", -.45, top + .15, -.25, 1.6, VERDIGRIS, turn=14)
    figures.put(m, FRONT, "lion_lie", .55, top + .15, -.1, 1.35, VERDIGRIS, turn=-18)
    boar(m, FRONT, -.05, top + .1, 1.05, 1.25, VERDIGRIS)
    return slab(1.8, 1.25)


def hunt(m):
    """Mercié, 1888: a hunter comes home with his catch and his dog."""
    return group_on(m, [("hercules", 0, 0, 0, 2.5, 0)], .85, .85, 1.6, BRONZE)


def exedra(m):
    """A round platform of 1799 with a curved bench of marble, at the head of a long pool. It opens along u."""
    ring = Point(0, 0).buffer(4.6, 24)
    moulded(m, Polygon(circle(4.6, 40)), [(0, -.6), (0, .16)], MARBLE)
    seat = ring.buffer(-.1).difference(Point(0, 0).buffer(3.75, 24)).intersection(box(-6, -6, .4, 6))
    back = ring.buffer(-.1).difference(Point(0, 0).buffer(4.22, 24)).intersection(box(-6, -6, .4, 6))
    for shape, z in ((seat, .6), (back, 1.12)):
        for g in shapely.get_parts(shape):
            _upright(m, g, .1, z, MARBLE)
    for e in (-1, 1):
        figures.put(m, FRONT, "lion_sit", e * 4.05, .16, .55, .8, MARBLE)
    return back


def _upright(m, g, z0, z1, finish):
    g = shapely.geometry.polygon.orient(g.simplify(.01), 1.0)
    c = np.array(g.exterior.coords)
    a, b = c[:-1], c[1:]
    d = b - a
    l = np.hypot(*d.T)
    a, b, d = a[l > .001], b[l > .001], d[l > .001] / l[l > .001, None]
    f = lambda q, z: np.column_stack([q, np.full(len(q), z)])
    m.quads(np.stack([f(a, z0), f(b, z0), f(b, z1), f(a, z1)], axis=1), np.column_stack([d[:, 1], -d[:, 0], np.zeros(len(d))]), finish)
    PD.lid(m, g, z1, finish)


def maillol(m, name, high=1.75, low=.25, turn=0.0, nod=0.0, lying=False):
    """One of Maillol's women: heavy, calm, dark bronze, right on the lawn."""
    long = name.startswith("river")
    a, b = (.55, 1.32 if long else 1.0) if lying else (.5, .5)
    moulded(m, slab(a, b), [(0, -.5), (0, low)], STONE)
    figures.put(m, FRONT, name, -.29 * high / figures.TALL if long else 0, low, 0, high, BROWN, turn=turn, nod=nod)
    return slab(a + .02, b + .02)


# --- Where they stand -------------------------------------------------------------------------------------------------------------------------

POOL, TURN = (651359.5, 6860968.0), math.radians(-2.7)                # the great basin of the Luxembourg and its axis, as in parks.py


def lux(u, v):
    """A place in the parterre of the Luxembourg: east and north of the basin."""
    return POOL[0] + u * math.cos(TURN) - v * math.sin(TURN), POOL[1] + u * math.sin(TURN) + v * math.cos(TURN)


ROWS = ((62, 78, 0), (64, 64, 0), (72, 50, 1), (97, 23, 1), (98, -20, 1), (80, -47, 1), (57, -60, 0), (57, -76, 0), (57, -106, 0), (50.5, -121, 0))          # from the palace southwards, both sides alike; 1: it looks at the basin


def queens(side, names):
    return [(*lux(side * u, v), lux(0, 0) if to else lux(0, v), queen, dict(name=n[0], flip=n[1], turn=n[2])) for (u, v, to), n in zip(ROWS, names)]


GARDENS = {
    "lux_queens_west": queens(-1, (("queen", 0, 8), ("saint_woman", 0, -10), ("gown_rest", 1, 0), ("queen", 1, -12), ("gown_step", 1, 10), ("queen", 0, 0), ("gown_rest", 0, -8), ("saint_woman", 1, 12), ("queen", 1, 6), ("gown_raise", 0, 0))),
    "lux_queens_east": queens(1, (("saint_woman", 1, 10), ("queen", 1, -8), ("gown_step", 0, 0), ("saint_woman", 0, 0), ("queen", 0, 12), ("gown_rest", 1, 8), ("gown_raise", 1, -12), ("gown_step", 1, 0), ("queen", 1, -6), ("gown_rest", 0, 10))),
    # On the lawns of the parterre and along the foot of its terraces.
    "lux_parterre": [
        (651303.5, 6860970.3, POOL, on_column, dict(name="gown_rest")), (651415.6, 6860965.0, POOL, on_column, dict(name="youth", flip=True)),
        (651354.3, 6860869.0, 87, stood, dict(name="gown_step", high=1.9, wide=.6, top=1.3)), (651357.2, 6860919.0, 87, scheurer, {}),
        (*lux(-78, 13), POOL, stood, dict(name="gown_step", high=1.9)), (*lux(-78, -13), POOL, stood, dict(name="gown_rest", high=1.9, flip=True)),
        (*lux(78, 13), POOL, stood, dict(name="thinker", high=1.9)), (*lux(78, -13), POOL, stood, dict(name="coat_worker", high=1.9)),
        (*lux(-46, 37.5), POOL, stood, dict(name="athena", high=1.75)), (*lux(-46, -37.5), POOL, stood, dict(name="nymph_urn", high=1.85)),
        (*lux(46, 37.5), POOL, stood, dict(name="youth", high=1.95)), (*lux(46, -37.5), POOL, stood, dict(name="hercules", high=1.9)),
        (*lux(-27, -133), 87, stood, dict(name="lion_lie", high=1.35, wide=.95, top=.95)), (*lux(27, -133), 87, stood, dict(name="lion_lie", high=1.35, wide=.95, top=.95, flip=True)),
    ],
    # Under the trees between the parterre and the Boulevard Saint-Michel.
    "lux_east": [
        (651440.0, 6860887.0, 170, masks, {}), (651463.0, 6861065.0, -100, stood, dict(name="saint", high=2.1, wide=.7, top=1.9, finish=BRONZE)), (651427.0, 6861143.0, -150, stood, dict(name="gown_rest", high=1.9)),
        (651434.0, 6861088.0, -120, stood, dict(name="nymph_urn", high=1.9, top=.5, finish=BRONZE)), (651471.0, 6861132.0, -110, students, {}), (651471.0, 6861165.0, -90, headed, dict(name="coat_wide", top=2.2, finish=BRONZE, text=("MURGER",))),
        (651500.0, 6861131.0, 180, banville, {}), (651551.0, 6861042.0, 175, stood, dict(name="groom", high=1.8, wide=.6, top=1.5, finish=BRONZE)), (651558.0, 6860998.0, 180, dispute, {}),
        (651539.0, 6860997.0, 180, leconte, {}), (651543.0, 6860931.0, 170, sand, {}), (651557.0, 6860931.0, 175, mouth_of_truth, {}),
        (651528.0, 6860898.0, 175, headed, dict(name="coat_worker", top=2.3, high=.6, wide=.45, text=("STENDHAL",))), (651527.0, 6860875.0, 175, headed, dict(name="saint", top=1.8, high=.95, text=("FLAUBERT",))),
        (651549.0, 6860876.6, 180, stood, dict(name="gown_rest", high=2.05, top=1.3)),
    ],
    # The garden in the English manner, along Rue Guynemer.
    "lux_west": [
        (651063.0, 6861051.3, 40, silene, {}), (651074.0, 6861084.0, 25, stood, dict(name="saint_woman", high=1.95, wide=.55, top=1.35)), (651072.5, 6861017.0, 10, verlaine, {}),
        (651088.0, 6861002.0, 60, headed, dict(name="coat_stand", top=2.0, women=(("gown_step", .9, .5, .35, 1.7, -30),))), (651067.0, 6861153.5, -130, headed, dict(name="coat_wide", top=1.7, high=.9, finish=BRONZE, text=("BEETHOVEN",))),
        (651084.0, 6861150.0, -110, effort, {}), (651070.0, 6860944.0, 20, headed, dict(name="coat_stand", top=2.4, high=.85, wide=.5, stone=STONE, text=("BRANLY",))), (651155.0, 6861085.5, 90, stood, dict(name="gown_raise", high=1.7, wide=.5, top=.9, finish=BRONZE)),
        (651236.0, 6861111.0, -87, delacroix, {}), (651287.0, 6861122.0, -60, stood, dict(name="seated_robe", high=2.2, wide=.95, top=1.3)), (651288.0, 6861144.0, -60, stood, dict(name="seated_robe", high=2.2, wide=.95, top=1.3, flip=True)),
        (651310.0, 6861155.0, -90, stood, dict(name="coat_worker", high=1.8, wide=.5, top=1.2, finish=BRONZE)), (651324.0, 6861111.0, 180, stood, dict(name="gown_rest", high=1.9, top=1.1)),
    ],
    "lux_south_west": [
        (651037.0, 6860915.0, 60, liberty, {}), (651028.0, 6860869.0, 0, headed, dict(name="saint", top=1.9, women=(("gown_rest", -.9, .5, .35, 1.75, 25),))), (651065.0, 6860868.0, 45, stood, dict(name="groom", high=1.75, wide=.6, top=1.2)),
        (651094.0, 6860835.0, 80, headed, dict(name="youth", top=2.0, high=.7, finish=BRONZE, text=("CHOPIN",))), (651138.0, 6860801.0, 90, stood, dict(name="coat_wide", high=2.1, wide=.6, top=1.6)), (651127.0, 6860808.0, 90, stood, dict(name="push", high=1.7, wide=.55, top=.6, finish=BRONZE)),
        (651142.0, 6860777.0, -130, watteau, {}), (651104.0, 6860779.0, -45, headed, dict(name="saint", top=1.9, high=.85, finish=BRONZE, text=("HEREDIA",))), (651167.0, 6860767.0, 200, headed, dict(name="saint", top=2.0, women=(("putto", .7, .5, .6, 1.9, -20),))),
        (651064.0, 6860755.5, 160, family, {}), (651057.0, 6860722.5, -70, headed, dict(name="thinker", top=2.2, high=.9, wide=.45, text=("SAINTE", "BEUVE"))), (651188.0, 6860702.5, 95, headed, dict(name="coat_stand", top=2.0, high=.8, text=("BAUDELAIRE",))),
        (651233.0, 6860724.0, 130, fabre, {}), (651285.0, 6860800.0, 180, le_play, {}), (651292.0, 6860744.0, 150, with_prey, {}), (651253.5, 6860770.3, -80, harde, {}),
    ],
    # The Tuileries, from the Concorde to the Louvre. West: the two horsemen of the gate and the four groups of rivers.
    "tui_gate": [
        (650303.2, 6863009.5, 153, pegasus, {}), (650288.2, 6862980.5, 153, pegasus, dict(fame=True)), (650231.5, 6862869.0, -150, stood, dict(name="lion_lie", high=1.45, wide=.95, top=1.1)), (650234.3, 6862854.0, -150, stood, dict(name="lion_lie", high=1.45, wide=.95, top=1.1, flip=True)),
        (650372.2, 6862975.5, -20, rivers, dict(luck=1)), (650358.0, 6862946.0, 0, rivers, dict(luck=2)), (650395.7, 6862982.5, -70, rivers, dict(one=True, luck=3)), (650366.6, 6862922.5, 20, rivers, dict(one=True, luck=4)),
    ],
    "tui_basin": [
        *((x, y, (650416.0, 6862934.0), stood, dict(name=n, high=2.45, wide=.75, top=1.75, out=.14, flip=f)) for x, y, n, f in ((650459.0, 6862975.0, "saint_woman", 0), (650462.0, 6862964.0, "gown_raise", 0), (650473.0, 6862919.0, "knight", 0),
            (650458.0, 6862897.0, "coat_wide", 1), (650443.0, 6862886.0, "gown_step", 1), (650422.0, 6862886.0, "nymph_urn", 0), (650413.0, 6862875.0, "saint_woman", 1), (650452.0, 6862988.0, "saint", 0))),
        (650487.0, 6863034.6, -34, waldeck, {}), (650540.0, 6862974.0, 200, perrault, {}), (650496.0, 6862997.0, 160, stood, dict(name="youth", high=2.0, top=1.3)),
        (650627.5, 6863007.5, -115, rhino, {}), (650648.0, 6862997.2, -115, two_lions, {}),
    ],
    # The two pools under the trees with their runners, between them the great avenue.
    "tui_pools": [
        (650678.0, 6862845.5, -26, exedra, {}), (650645.0, 6862779.0, -26, exedra, {}),
        (650708.5, 6862836.0, 153, stood, dict(name="gown_step", high=1.9, wide=.55, top=.95)), (650705.0, 6862827.5, 153, stood, dict(name="groom", high=1.9, wide=.55, top=.95)),
        (650676.0, 6862768.5, 153, stood, dict(name="gown_raise", high=1.9, wide=.55, top=.95)), (650672.0, 6862761.0, 153, stood, dict(name="genius", high=1.9, wide=.55, top=.95)),
        (650678.0, 6862845.5, -26, stood, dict(name="youth", high=1.75, wide=.5, top=1.1)), (650645.0, 6862779.0, -26, stood, dict(name="gown_rest", high=1.75, wide=.5, top=1.1)),
        (650714.0, 6862770.0, 64, stood, dict(name="hercules", high=2.45, wide=.8, top=1.7)), (650729.0, 6862797.0, -116, stood, dict(name="marshal", high=2.45, wide=.8, top=1.7)), (650669.0, 6862676.0, 64, stood, dict(name="gown_step", high=2.3, wide=.75, top=1.6)),
        (650774.0, 6862883.0, 200, stood, dict(name="gown_step", high=2.0, top=1.4, finish=BRONZE)),
    ],
    # Around the round basin before the palace that is no more.
    "tui_round": [
        *((x, y, (650796.0, 6862748.0), on_vase, {}) for x, y in ((650766.0, 6862777.0), (650792.0, 6862787.0), (650819.0, 6862777.0), (650833.0, 6862747.5), (650818.5, 6862717.5), (650787.0, 6862709.5), (650761.0, 6862726.0), (650755.0, 6862753.0))),
        *((x, y, (650796.0, 6862748.0), f, k) for x, y, f, k in ((650754.0, 6862783.0, fight, dict(a="youth", b="youth")), (650780.0, 6862792.5, stood, dict(name="gown_step", high=2.24, top=1.4)), (650803.0, 6862794.0, centaur, {}),
            (650826.0, 6862781.0, fight, dict(a="hercules", b="push")), (650839.0, 6862763.0, with_child, dict(a="gown_raise", b="gown_rest")), (650841.0, 6862743.0, fight, dict(a="thinker", b="push")), (650830.0, 6862714.5, with_child, dict(a="saint_woman", b="gown_rest")),
            (650808.5, 6862704.5, stood, dict(name="saint", high=2.37, top=1.4)), (650784.5, 6862703.5, fight, dict(a="saint", b="youth")), (650764.0, 6862714.5, fight, dict(a="youth", b="lion_sit")), (650751.0, 6862731.0, stood, dict(name="soldier", high=2.17, top=1.4)),
            (650748.0, 6862749.0, with_child, dict(a="gown_rest")))),
    ],
    "tui_east": [
        (650904.5, 6862764.5, 200, with_prey, dict(prey="crocodile")), (650845.5, 6862645.5, 150, with_prey, dict(prey="peacock", high=1.5)), (650754.5, 6862638.0, 60, lain, dict(name="river_woman", high=1.7, top=.9)),
        (650886.0, 6862711.5, 64, stood, dict(name="nymph_urn", high=2.18, top=1.3)), (650877.0, 6862691.5, -116, stood, dict(name="gown_step", high=2.02, top=1.3)), (650957.0, 6862826.0, 200, hunt, {}), (650928.0, 6862838.0, -116, ferry, {}),
        (650791.5, 6862599.0, 64, cain, {}),
    ],
    # The lawns of the Carrousel, where Malraux had Maillol's women set out in 1964, and the two stone figures beside the arch.
    "carrousel_statues": [
        (651088.5, 6862633.5, -26, stood, dict(name="victory", high=2.3, wide=1.0, top=2.6, finish=STONE, stairs=1)), (651064.0, 6862583.5, -26, stood, dict(name="gown_raise", high=2.8, wide=1.0, top=2.6, finish=STONE, stairs=1)),
        *((x, y, a, maillol, dict(name=n, **k)) for x, y, a, n, k in (
            (650972.0, 6862700.0, 154, "gown_rest", {}), (650988.0, 6862738.0, 200, "seated_nude", dict(lying=True, high=1.9)), (651007.0, 6862757.0, 240, "nymph_globe", {}), (651021.0, 6862699.0, 190, "river_woman", dict(lying=True, high=2.1)),
            (651039.0, 6862731.0, 220, "gown_step", {}), (651062.0, 6862728.0, 200, "youth", {}), (651004.0, 6862680.0, 154, "nymph_urn", {}),
            (650944.0, 6862641.0, 154, "gown_raise", {}), (650926.0, 6862603.0, 110, "seated_gown", dict(lying=True, high=1.9)), (650960.0, 6862599.0, 130, "river", dict(lying=True, high=2.1)), (650978.0, 6862583.0, 100, "gown_rest", dict(nod=10)),
            (650976.0, 6862566.0, 120, "nymph_globe", {}), (650990.0, 6862612.0, 150, "push", {}), (651010.0, 6862586.0, 160, "gown_step", {}))),
    ],
}


LOW = {
    "lux_queens_west": (45.23, 45.53, 45.85, 45.89, 46.39, 47.01, 47.78, 47.83, 47.85, 47.82),
    "lux_queens_east": (45.67, 45.99, 46.51, 47.45, 48.25, 48.82, 48.82, 48.99, 49.25, 48.99),
    "lux_parterre": (45.08, 45.54, 46.69, 45.82, 44.92, 45.19, 45.47, 45.80, 44.36, 45.60, 44.51, 45.81, 47.77, 47.77),
    "lux_east": (49.44, 45.90, 43.08, 43.31, 43.77, 43.81, 45.36, 48.62, 49.35, 49.37, 50.12, 50.52, 50.58, 50.95, 51.09),
    "lux_west": (41.79, 41.60, 41.90, 42.67, 40.97, 40.63, 42.00, 42.34, 42.73, 43.23, 43.00, 43.16, 43.20),
    "lux_south_west": (41.21, 42.10, 42.34, 43.09, 43.94, 43.57, 44.81, 44.56, 44.99, 44.38, 45.47, 47.57, 47.31, 47.39, 48.18, 46.74),
    "tui_gate": (32.54, 32.63, 33.18, 33.03, 32.57, 32.55, 32.09, 32.05),
    "tui_basin": (32.11, 32.12, 32.12, 32.18, 32.07, 32.12, 32.01, 32.34, 32.22, 32.26, 32.14, 33.58, 33.60),
    "tui_pools": (32.08, 32.52, 32.49, 32.57, 32.57, 32.57, 32.08, 32.52, 33.09, 32.88, 33.30, 32.42),
    "tui_round": (33.08, 33.06, 33.05, 33.06, 33.08, 33.07, 33.09, 33.05, 33.23, 33.27, 33.14, 33.13, 33.18, 33.15, 33.11, 33.24, 33.11, 33.10, 33.36, 33.33),
    "tui_east": (33.51, 33.52, 33.35, 33.22, 33.36, 32.73, 33.01, 34.40),
    "carrousel_statues": (35.05, 35.02, 34.29, 35.50, 35.13, 34.48, 34.55, 34.73, 34.55, 34.30, 35.26, 34.41, 34.62, 34.73, 34.63, 35.13),
}


def _middle(name):
    q = np.array([row[:2] for row in GARDENS[name]])
    return tuple(np.round(q.mean(axis=0), 1))


PLACES = {name: (*_middle(name), 0.0, float(np.round(np.mean(LOW[name]), 2)), ()) for name, rows in GARDENS.items()}


def laid_out(m, rows, heights, place):
    """Draws every row of a group (x, y, look, function, settings) at its height, in the group's own frame. Returns their plans. monuments_tombs.py uses it too."""
    X, Y, _, ground, _ = place
    out = []
    for (x, y, look, what, more), low in zip(rows, heights):
        a = math.atan2(look[1] - y, look[0] - x) if isinstance(look, tuple) else math.radians(look)
        q = Model()
        plan = what(q, **more)
        c, s = math.cos(a), math.sin(a)
        R = np.array([[c, s, 0], [-s, c, 0], [0, 0, 1.0]])                    # rows are the axes of the statue
        for p, n, f in zip(q.p, q.n, q.f):
            m.p.append(p @ R + [x - X, y - Y, low - ground])
            m.n.append(n @ R)
            m.f.append(f)
            m.k.append(np.full(len(p), m.part))
        out.append(shapely.transform(plan, lambda e: e @ R[:2, :2] + [x - X, y - Y]))
    return shapely.union_all(out)


def draw(m, name):
    return laid_out(m, GARDENS[name], LOW[name], PLACES[name])


def build(name, homes, survey, part=0):
    return PA.placed(PLACES[name], lambda m, plans: draw(m, name), homes, survey, part)
