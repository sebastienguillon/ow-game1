"""The war memorials of the towns around the city, for bake.py: fourteen of those that stand on a square or in a cemetery on the map.

Places from the aerial photo and the laser scan, sizes and figures from photos. What was added since 1984 (new forecourts, steles) is left out where it is known.
Local coordinates (m): u towards whoever looks at the front, v to the right of the viewer, z up. The names of the dead are not written anywhere.
"""
import numpy as np
import shapely
from shapely.geometry import Polygon, box

import figures
import fronts as FR
import palaces as PA
import pedestals as PD
from churches_west import TRAVERTINE
from figures import put
from fire_stations import VINE
from monuments import limb
from monuments_south import CONCRETE
from notre_dame import DARK, IRON, STONE, Frame
from pedestals import BACK, FRONT, LEFT, RIGHT, circle, moulded, pedestal, slab, turned
from towers import BROWN, SMOKE

USES = (figures, PD, FR)
GOLD, WHITE, BASALT = 8, 10, 47
arr = lambda *q: np.array(q, float)


def cock(m, at, high, finish=BROWN, turn=0.0):
    """The rooster on top: legs, breast, neck, comb and the sickles of its tail. It looks along u, turned by so many degrees."""
    s, a = high / 1.0, np.radians(turn)
    e, w = arr(np.cos(a), np.sin(a), 0), arr(-np.sin(a), np.cos(a), 0)
    p = lambda u, v, z: arr(*at) + s * (e * u + w * v + arr(0, 0, z))
    for k in (-1, 1):
        limb(m, [p(-.02, k * .08, .3), p(.0, k * .09, .14), p(.02, k * .09, 0)], [.07 * s, .03 * s, .03 * s], finish, 6)
        limb(m, [p(-.06, k * .13, .42), p(-.2, k * .15, .40), p(-.34, k * .09, .42)], [.09 * s, .08 * s, .02 * s], finish, 6)
    limb(m, [p(-.26, 0, .42), p(-.1, 0, .40), p(.08, 0, .46), p(.17, 0, .62), p(.2, 0, .8), p(.23, 0, .88)], [.07 * s, .17 * s, .18 * s, .12 * s, .07 * s, .07 * s], finish, 8)
    limb(m, [p(.24, 0, .88), p(.33, 0, .86)], [.05 * s, .01 * s], finish, 5)
    m.buds(arr(p(.17, 0, .98), p(.23, 0, 1.0), p(.29, 0, .96), p(.29, 0, .79)), np.tile(arr(.045, .03, .06) * s, (4, 1)), finish)
    for k, (h, back) in enumerate(((.95, .5), (.85, .62), (.68, .66), (.5, .6))):
        for v in (-.04, .04):
            limb(m, [p(-.22, 0, .44), p(-.36, v, h * .9), p(-back, v * 1.5, h * .82), p(-back - .1, v * 2, h * .5)], [.05 * s, .06 * s, .05 * s, .01 * s], finish, 5)


def taper(m, a, b, z0, z1, share, finish=STONE, o=(0.0, 0.0), cut=0.0):
    """A block of 2a by 2b that gets narrower to `share` of it."""
    c = np.array(slab(a, b, cut, o).exterior.coords)[:-1]
    t = (c - o) * share + o
    for i in range(len(c)):
        j = (i + 1) % len(c)
        q = arr([*c[i], z0], [*c[j], z0], [*t[j], z1], [*t[i], z1])
        n = np.cross(q[1] - q[0], q[3] - q[0])
        m.quads(q[None], (n / np.linalg.norm(n))[None], finish)
    FR.slab(m, Polygon(t), z1, finish)


def stones(m, shape, z0, z1, finish=STONE, lip=0.0):
    moulded(m, shape, [(0, z0), (0, z1 - (.16 if lip else 0)), *([(lip, z1 - .13), (lip, z1)] if lip else [])], finish)


def said(m, F, lines, y, high, z, finish=BROWN, gap=1.7, lean=0.0):
    """Lines of letters cut into the stone, the first with its middle at y; lean: how far the wall falls back per metre."""
    for k, word in enumerate(lines):
        at = y - k * high * gap
        FR.letters(m, F, word, 0, at - high / 2, high, z + lean * (y - at), .015, .16, finish)


def leaves(m, F, x, y, w, high, luck=0, finish=STONE):
    """Rock and drapery between the figures: lumps, so that nobody floats."""
    r = np.random.default_rng(luck)
    n = 16
    p = F.at(np.column_stack([x + r.uniform(-w, w, n), y + r.uniform(0, high, n)]), .0) + np.outer(r.uniform(-.05, .15, n), F.n)
    m.buds(p, np.column_stack([r.uniform(.18, .34, n), r.uniform(.18, .34, n), r.uniform(.15, .3, n)]), finish)


# --- With figures --------------------------------------------------------------------------------------------------------------------------------------

def wm_montrouge(m, plans):
    """Benet, 1922: a winged Victory with a wreath in each hand over a soldier, another one who reaches up to her."""
    s = STONE
    moulded(m, slab(1.95, 2.35), [(.12, -1.0), (.12, .1), (0, .25), (0, 1.0), (.3, 1.05), (.3, 1.45), (.15, 1.5)], s)
    stones(m, slab(1.0, 1.45, 0, (-.25, 0)), 1.5, 2.55, s, .06)
    taper(m, .72, .98, 2.55, 5.3, .8, s, (-.35, .15))
    stones(m, slab(.55, .78, 0, (-.35, .15)), 5.3, 5.55, s)
    top = FRONT.moved(.15, 5.5, -.3)
    put(m, top, "victory", -.2, 0, .1, 2.65, s)
    put(m, top, "soldier", .52, 0, .12, 1.85, s, turn=12)
    put(m, FRONT, "soldier", -.95, 2.55, .45, 2.0, s, turn=-30, tilt=-14)
    said(m, FRONT, ("1914-1918", "1939-1945"), 2.25, .24, .75, BROWN, 1.5)
    said(m, FRONT.moved(.35), ("LA VILLE", "DE", "MONTROUGE", "A SES", "ENFANTS"), 4.7, .13, .27, BROWN, 1.9, .052)
    return slab(2.1, 2.5)


def wm_saintmande(m, plans):
    """A rock with those who stayed at home and the soldier who leaves them, an obelisk with a rooster, and a Victory of bronze that flies up beside it."""
    s = STONE
    moulded(m, slab(3.1, 3.1, 1.1), [(0, -1), (0, .32), (.12, .36), (.12, .52)], TRAVERTINE)
    moulded(m, slab(1.7, 1.75, .5), [(.35, .5), (.35, .8), (.05, .95), (.05, 1.7), (.2, 1.8), (.2, 2.05), (0, 2.12)], s)
    taper(m, 1.35, 1.35, 2.1, 3.3, .72, s, (0, 0), .4)
    taper(m, .62, .62, 2.9, 7.1, .74, s, (-.1, 0))
    stones(m, slab(.5, .5, 0, (-.1, 0)), 7.05, 7.3, s, .08)
    for k, F in enumerate((FRONT, RIGHT, LEFT, BACK)):
        leaves(m, F, 0, 2.1, 1.2, .8, k, s)
    put(m, FRONT, "gown_rest", -.75, 2.1, 1.35, 1.9, s, turn=-20)
    put(m, FRONT, "seated_gown", .05, 2.1, 1.35, 1.7, s)
    put(m, FRONT, "soldier", .95, 2.15, 1.2, 2.1, s, turn=14)
    put(m, LEFT, "gown_step", .3, 2.1, 1.35, 1.7, s)
    put(m, LEFT, "youth", -.45, 2.1, 1.35, 1.35, s)
    put(m, RIGHT, "mourn_stand", 0, 2.1, 1.35, 1.8, s)
    put(m, LEFT, "victory", .2, 4.5, .75, 2.3, BROWN, turn=25, tilt=12)
    m.block(LEFT, -.15, .45, 4.1, 4.6, .3, 1.1, s)
    cock(m, (-.1, 0, 7.3), 1.0, BROWN)
    said(m, FRONT, ("SAINT MANDE", "A SES ENFANTS"), 1.5, .18, 1.75)
    return slab(3.25, 3.25, 1.1)


def wm_levallois(m, plans):
    """Yrondi, 1927: the dead and the victims of the war under a mourning France, and a worker who breaks a sword over his knee. Two stairs lead up beside a door of bronze."""
    s = STONE
    stones(m, slab(2.6, 2.6), -1, .3, s)
    stones(m, slab(1.75, 2.0, 0, (-.3, 0)), .3, 1.35, s, .1)
    taper(m, 1.45, 1.7, 1.35, 3.2, .9, s, (-.3, 0))
    stones(m, slab(1.45, 1.7, 0, (-.3, 0)), 3.1, 3.4, s, .08)
    m.block(FRONT, -.62, .62, .3, 3.0, 1.1, 1.62, s)
    m.block(FRONT, -.45, .45, .3, 2.75, 1.6, 1.68, DARK)
    for k in range(9):
        m.buds(FRONT.at([[(-1) ** k * .12, .6 + k * .23]], 1.7), arr((.1, .12, .03)), BROWN)
    for e in (-1, 1):
        for i in range(5):
            m.block(FRONT, e * 1.25 - .42, e * 1.25 + .42, -.5, 1.3 - .24 * i, 1.3, 1.65 + .28 * (i + 1), s)
        for x in (.72, 1.78):
            m.block(FRONT, e * x - .11, e * x + .11, -.5, 1.0, 1.3, 2.7, s)
            m.block(FRONT, e * x - .11, e * x + .11, -.5, .5, 2.7, 3.3, s)
    taper(m, 1.0, 1.0, 3.4, 5.6, .5, s, (-.35, 0))
    for k, F in enumerate((FRONT, RIGHT, LEFT, BACK)):
        leaves(m, F, 0, 3.4, 1.0, .9, 10 + k, s)
    put(m, FRONT, "mourn_stand", 0, 5.55, -.35, 2.5, s)
    for name, x, y, z, high, turn in (("mourn_sit", -.7, 3.4, .75, 1.6, -15), ("lie_coat", .3, 3.4, 1.0, 1.7, 0), ("soldier", .8, 4.0, .35, 2.0, 25), ("mourn_crouch", .55, 3.4, .85, 1.5, 20)):
        put(m, FRONT, name, x, y, z, high, s, turn=turn)
    put(m, LEFT, "soldier", .2, 4.1, .6, 2.1, s)
    put(m, RIGHT, "gown_rest", .1, 4.0, .6, 2.0, s)
    put(m, FRONT, "coat_worker", 1.95, 1.35, 1.0, 2.5, s, turn=-18, nod=14)
    m.block(FRONT, 1.45, 2.4, -1, 1.35, .3, 1.5, s)
    return slab(2.7, 2.6).union(box(1.3, -2.0, 3.3, 2.0))


def wm_lilas(m, plans):
    """1925: a woman under a veil stands over the fallen, between two hedges."""
    s = STONE
    stones(m, slab(1.55, 1.55, 0, (.0, 0)), -1, .22, s)
    pedestal(m, slab(.95, 1.35), .2, 1.45, s, .12, .3, .28)
    put(m, FRONT, "mourn_stand", 0, 1.6, -.1, 2.35, s)
    for name, x, z, turn in (("lie_shroud", -.35, .35, 8), ("lie_coat", .5, .3, -10), ("lie_robe", .1, -.55, 175)):
        put(m, FRONT, name, x, 1.42, z, 1.72, s, turn=turn)
    leaves(m, FRONT, 0, 1.4, 1.1, .2, 21, s)
    said(m, FRONT, ("LES LILAS", "A SES ENFANTS", "1914-1918"), 1.02, .11, .95)
    for e in (-1, 1):
        m.block(FRONT, e * 3.0 - 1.4, e * 3.0 + 1.4, -.3, 1.75, -.75, .15, VINE)
        FR.slab(m, box(-.75, e * 3.0 - 1.4, .15, e * 3.0 + 1.4), 1.75, VINE)
        m.block(BACK, -e * 3.0 - 1.4, -e * 3.0 + 1.4, -.3, 1.75, -.15, .75, VINE)
    return slab(1.6, 1.6).union(box(-.8, -4.5, .2, 4.5))


def wm_gentilly(m, plans):
    """A pillar with palms at its corners and a rooster on top. Beside it a mother shows her son the names."""
    s = STONE
    moulded(m, slab(1.35, 1.35), [(.12, -1), (.12, .3), (0, .36), (0, .55)], s)
    pedestal(m, slab(.85, .85), .55, 1.75, s, .16, .4, .25)
    taper(m, .66, .66, 1.75, 5.3, .8, s)
    moulded(m, slab(.53, .53), [(0, 5.2), (.05, 5.3), (.05, 5.45), (.2, 5.6), (.2, 5.8), (0, 5.9)], s)
    for F in (FRONT, BACK, LEFT, RIGHT):                                       # palms below the cornice
        for e in (-1, 1):
            limb(m, [F.at([e * .5, 4.6], .56), F.at([e * .47, 5.0], .60), F.at([e * .30, 5.3], .60)], [.03, .1, .02], s, 5)
    cock(m, (0, 0, 5.9), 1.15, BROWN)
    put(m, FRONT, "gown_raise", 1.35, .0, 1.0, 1.85, BROWN, turn=-35)
    put(m, FRONT, "youth", 1.95, .0, 1.15, 1.35, BROWN, turn=-40)
    m.block(FRONT, .9, 2.3, -.6, .06, .6, 1.6, s)
    said(m, FRONT, ("LA VILLE", "DE GENTILLY", "A SES MORTS"), 4.3, .12, .568, BROWN, 1.9, .037)
    PD.chains(m, slab(3.0, 3.0, .9).exterior.coords[:-1], .8, .16, s)
    return slab(1.5, 1.5)


def wm_kremlin(m, plans):
    """France with a helmet, carved from one block, on two round steps."""
    moulded(m, circle(2.0, 28), [(.25, -1), (.25, .28), (0, .3), (0, .62)], WHITE)
    stones(m, slab(.55, .6), .6, 1.0, WHITE)
    put(m, FRONT, "saint_woman", 0, 1.0, 0, 3.3, STONE)
    for e, u in ((-1.6, 3.6), (1.6, 3.6), (0, 3.2)):                           # low stones with the years of the wars
        m.block(turned(0, (u, e)), -.75, .75, -.3, .42, -.35, .3, WHITE)
        FR.slab(m, box(u - .35, e - .75, u + .3, e + .75), .42, WHITE)
        m.block(turned(180, (u, e)), -.75, .75, -.3, .42, -.3, .35, WHITE)
    for u, e, word in ((3.6, -1.6, "1914-1918"), (3.6, 1.6, "1939-1945")):
        said(m, turned(0, (u, e)), (word,), .2, .15, .3)
    return circle(2.3, 20).union(box(2.8, -2.4, 4.0, 2.4))


def wm_vincennes(m, plans):
    """A young woman of stone, seven heads high, and four steles with people from the town's history around her."""
    s = STONE
    moulded(m, slab(.62, .8), [(.14, -1), (.14, .35), (0, .4), (0, 1.75), (-.1, 1.75), (-.1, 1.95)], s)
    put(m, FRONT, "gown_rest", 0, 1.9, 0, 3.4, s)
    for v, u, turn, cast in ((-2.8, -4.5, 12, ("king", "queen")), (2.8, -4.5, -12, ("knight", "gown_rest")), (-4.9, -2.6, 28, ("coat_stand", "soldier")), (4.9, -2.6, -28, ("king_b", "bishop"))):
        F = turned(turn, (u, v))
        moulded(m, shapely.affinity.translate(shapely.affinity.rotate(slab(.42, .88), turn, origin=(0, 0)), u, v), [(0, -.8), (0, .2)], s)
        plate = shapely.affinity.translate(shapely.affinity.rotate(slab(.2, .75), turn, origin=(0, 0)), u, v)
        moulded(m, plate, [(0, .2), (0, 1.75)], s)
        for i, name in enumerate(cast):
            put(m, F, name, (-.33, .33)[i], .24, .17, 1.45, s, version="light", behind=.2, flat=.6)
    for u in np.arange(1.2, 6.0, 1.2):
        FR.slab(m, box(u, -3.4, u + 1.17, 3.4), .025, CONCRETE)
    return slab(.8, 1.0).union(box(-4.9, -3.7, -4.1, -1.9)).union(box(-4.9, 1.9, -4.1, 3.7)).union(box(-3.1, -5.8, -2.1, -4.0)).union(box(-3.1, 4.0, -2.1, 5.8))


# --- Pillars and obelisks -------------------------------------------------------------------------------------------------------------------------------

def wm_neuilly(m, plans):
    """1923: an obelisk 13 m high on a block with a bundle of columns at every corner."""
    s = STONE
    for k in range(3):
        stones(m, slab(2.0 - .28 * k, 2.0 - .28 * k), -1 if k == 0 else .22 * k, .22 * (k + 1), s)
    pedestal(m, slab(1.0, 1.0), .6, 4.3, s, .2, .6, .3)
    for a in (-1, 1):
        for b in (-1, 1):
            m.lathe((a * .98, b * .98, 1.1), [(.36, 0), (.36, .25), (.28, .3), (.26, 2.3), (.34, 2.45), (.34, 2.75), (.2, 2.9), (0, 3.0)], 10, s)
            for t in np.arange(0, 6.2, 1.05):
                m.lathe((a * .98 + .26 * np.cos(t), b * .98 + .26 * np.sin(t), 1.1), [(.07, .2), (.07, 2.35), (0, 2.4)], 5, s)
    for z, a in ((4.3, .95), (4.62, .82), (4.94, .7)):
        stones(m, slab(a, a), z, z + .32, s, .04)
    taper(m, .6, .6, 5.26, 11.9, .62, s)
    q = .6 * .62
    for F in (FRONT, BACK, LEFT, RIGHT):
        m.add([F.at([[-q, 11.9], [q, 11.9], [0, 12.9]], [q, q, 0])], np.array([F.n + [0, 0, .35]]) / 1.06, s)
        said(m, F, ("1914", "1918"), 3.3, .3, 1.0)
    return slab(2.1, 2.1)


def wm_clichy(m, plans):
    """The memorial of the southern cemetery: an obelisk with a vase of bronze, and a woman who climbs up to lay down a palm."""
    s = CONCRETE
    stones(m, slab(2.0, 2.0), -1, .25, s)
    stones(m, slab(1.6, 1.6), .25, .5, s)
    pedestal(m, slab(1.0, 1.0), .5, 2.2, s, .15, .4, .25)
    taper(m, .8, .8, 2.2, 6.6, .66, s)
    moulded(m, slab(.53, .53), [(0, 6.5), (.14, 6.65), (.14, 6.85), (0, 6.95)], s)
    m.lathe((0, 0, 6.95), [(.25, 0), (.18, .2), (.42, .55), (.42, .8), (.3, .9), (.34, 1.0), (0, 1.0)], 12, SMOKE)
    m.block(FRONT, -.7, .7, -.5, .95, 1.0, 1.75, s)
    put(m, FRONT, "gown_raise", .1, .95, 1.35, 2.25, BROWN, turn=170)
    m.buds(FRONT.at([[-.35, .75], [.0, .7], [.35, .75]], 1.8), np.tile(arr(.24, .22, .16), (3, 1)), SMOKE)
    return slab(2.1, 2.1)


def wm_pantin(m, plans):
    """A white pylon with France before it, on three steps, with a weeping woman in the relief below."""
    s = WHITE
    moulded(m, slab(1.9, 2.0, .5), [(0, -1), (0, .35), (-.05, .4)], s)
    for k in range(3):
        moulded(m, slab(1.55 - .22 * k, 1.65 - .24 * k, .35), [(0, .3 + .25 * k), (0, .6 + .25 * k), (-.06, .66 + .25 * k)], s)
    pedestal(m, slab(.8, .85), 1.1, 2.9, s, .16, .5, .3)
    put(m, FRONT, "mourn_crouch", 0, 1.62, .83, 1.05, s, flat=.35, behind=0)
    taper(m, .62, .72, 2.9, 7.4, .72, s, (-.1, 0))
    taper(m, .44, .5, 7.4, 7.7, .8, s, (-.1, 0))
    put(m, FRONT, "gown_raise", 0, 2.95, .55, 2.6, s, flat=.8)
    said(m, FRONT, ("1914-1918",), 6.75, .12, .365)
    return slab(1.95, 2.05, .5)


def wm_pre(m, plans):
    """A column of dark granite with eight sides, a palm of gold, and a small panel of mosaic."""
    g = BASALT
    moulded(m, slab(1.25, 1.25, .5), [(0, -.6), (0, .45), (-.12, .55), (-.35, .8), (-.55, 1.3), (-.55, 1.75), (-.42, 1.8), (-.42, 2.0), (-.55, 2.05)], g)
    taper(m, .55, .55, 2.0, 4.7, .74, g, (0, 0), .22)
    moulded(m, slab(.41, .41, .16), [(0, 4.6), (.08, 4.7), (.08, 4.88), (-.1, 4.98)], g)
    for x in (-.07, 0, .07):
        m.block(FRONT, x - .022, x + .022, 3.35 + abs(x) * 2, 4.35, .3, .475, GOLD)
    m.block(FRONT, -.27, .27, 4.35, 4.42, .3, .46, GOLD)
    m.block(FRONT, -.27, .27, 4.5, 4.55, .3, .45, GOLD)
    m.block(FRONT, -.36, .36, .92, 1.68, .4, .86, 22)
    m.block(FRONT, -.27, .27, 1.0, 1.6, .4, .87, DARK)
    said(m, FRONT, ("A", "NOS", "MORTS"), 1.47, .1, .87, GOLD)
    PD.chains(m, slab(2.0, 2.0, .5).exterior.coords[:-1], .75, .09, 11)
    return slab(1.3, 1.3, .5)


# --- Walls ----------------------------------------------------------------------------------------------------------------------------------------------------

def wm_malakoff(m, plans):
    """A wall 9 m long with one relief from end to end: war on the left, peace on the right, and a France who spreads her arms over both."""
    s = STONE
    shape = Polygon([(-4.5, -1), (4.5, -1), (4.5, 1.95), (1.35, 2.75), (1.35, 3.1), (-1.35, 3.1), (-1.35, 2.75), (-4.5, 1.95)])
    m.relief(FRONT, shape, -.35, .15, s)
    m.relief(BACK, shapely.affinity.scale(shape, -1, 1, origin=(0, 0)), .3, .35, s)
    stones(m, box(-.6, -4.9, .55, 4.9), -1, .3, s)
    put(m, FRONT, "angel", 0, .3, .2, 2.7, s, version="light", flat=.5, behind=0)
    for e in (-1, 1):
        for k, (name, x, high) in enumerate((("gown_rest", .8, 2.05), ("youth", 1.25, 1.2), ("soldier", 1.75, 2.0), ("mourn_kneel", 2.4, 1.6), ("gown_step", 2.95, 1.75), ("mourn_sit", 3.5, 1.4), ("mourn_crouch", 4.05, 1.0)) if e < 0 else (("queen", .8, 2.05), ("push", 1.35, 1.5), ("gown_raise", 1.9, 1.85), ("youth", 2.4, 1.5), ("seated_gown", 3.0, 1.45), ("mourn_bend", 3.6, 1.45), ("kneel_spread", 4.1, 1.05))):
            put(m, FRONT, name, e * x, .3, .18, high, s, turn=-e * 25, flip=k % 2 == 0, version="light", flat=.5, behind=0)
    return box(-.65, -4.9, .6, 4.9)


def wm_vanves(m, plans):
    """A pylon with a shield of bronze in the wall of the cemetery, with the names on both sides of it."""
    s = STONE
    m.relief(FRONT, Polygon([(-2.65, -1), (2.65, -1), (2.2, 3.7), (-2.2, 3.7)]), -3.4, -.9, s)
    stones(m, box(-3.6, -2.55, -.55, 2.55), 3.68, 3.95, s)
    F = FRONT.moved(0, 2.45, -.9)
    m.relief(F, circle(.95, 32), 0, .09, BASALT)
    m.relief(F, circle(.72, 28), .09, .13, DARK)
    m.relief(F, circle(.42, 24), .13, .19, BROWN)
    m.buds(F.at([[.83 * np.cos(t), .83 * np.sin(t)] for t in np.arange(.5, 6.5, 2.09)], .1), np.tile(arr(.09, .09, .06), (3, 1)), BROWN)
    said(m, FRONT, ("CEUX QUI PIEUSEMENT SONT MORTS POUR LA PATRIE", "ONT DROIT QU A LEUR CERCUEIL LA FOULE VIENNE ET PRIE"), 1.1, .1, -.9)
    for e in (-1, 1):
        m.block(FRONT, *sorted((e * 2.4, e * 8.7)), -1, 2.35, -3, -1.3, TRAVERTINE)
        m.block(FRONT, *sorted((e * 2.4, e * 8.7)), 2.35, 2.5, -3, -1.2, s)
        FR.slab(m, box(-3, min(e * 2.4, e * 8.7), -1.2, max(e * 2.4, e * 8.7)), 2.5, s)
        m.block(FRONT, *sorted((e * 3.4, e * 6.0)), 1.0, 2.0, -1.4, -1.24, BASALT)
    PD.chains(m, [(.9, v) for v in (-6.0, -3.6, -1.2, 1.2, 3.6, 6.0)], .7, .07, IRON, closed=False)
    for v in (-7.2, -4.4, 4.4, 7.2):
        m.lathe((.4, v, 0), [(.05, -.5), (.05, 7.0), (.08, 7.05), (0, 7.15)], 6, WHITE)
    for k in range(5):                                                          # five flags in a fan
        a = np.radians(40 + 25 * k)
        limb(m, [arr(-1.6, .1 * np.cos(a), 4.0), arr(-1.6, -1.3 * np.cos(a), 4.0 + 1.3 * np.sin(a))], [.025, .015], IRON, 5)
        o, d = arr(-1.6, -1.25 * np.cos(a), 4.0 + 1.25 * np.sin(a)), arr(0, -np.cos(a), np.sin(a))
        g = arr(0, 1, 0) * (1 if k > 2 else -1) if k != 2 else arr(0, 1, 0)
        for j, c in enumerate((22, WHITE, 18)):
            p, q = o + g * .22 * j, o + g * .22 * (j + 1)
            r = arr(0, 0, -.5)
            for n in ((1, 0, 0), (-1, 0, 0)):
                m.quads((arr(p, q, q + r, p + r) if n[0] < 0 else arr(p + r, q + r, q, p))[None], arr(n), c)
    return shapely.union_all(list(plans.values()))


def wm_issy(m, plans):
    """A long wall of the 1950s: a figure at its left end, letters of gold, and dark slabs with the names at its foot."""
    s = STONE
    stones(m, box(-.6, -4.1, 1.35, 4.1), -1, .18, s)
    m.block(FRONT, -4.0, 4.0, .1, 2.35, -.45, .15, s)
    m.block(BACK, -4.0, 4.0, .1, 2.35, -.15, .45, s)
    m.block(LEFT, -.15, .45, .1, 2.35, 3.0, 4.0, s)
    m.block(RIGHT, -.45, .15, .1, 2.35, 3.0, 4.0, s)
    FR.slab(m, box(-.45, -4.0, .15, 4.0), 2.35, s)
    moulded(m, box(-.45, -3.4, .32, -1.55), [(0, .1), (0, 2.85)], s)
    put(m, FRONT, "gown_raise", -2.5, .25, .4, 2.45, s, turn=20, flat=.6, behind=.3)
    put(m, FRONT, "mourn_bend", -2.0, .25, .4, 1.8, s, turn=-20, flat=.6, behind=.3)
    said(m, FRONT.moved(1.2), ("A LA MEMOIRE", "DES COMBATTANTS", "ET DE TOUTES LES VICTIMES", "DES GUERRES"), 1.95, .2, .15, GOLD, 1.9)
    for a, b in ((-3.9, -.55), (.55, 3.9)):
        q = arr([.35, a, .62], [1.15, a, .3], [1.15, b, .3], [.35, b, .62])
        m.quads(q[None], arr([.37, 0, .93]), BASALT)
        m.block(FRONT, a, b, .1, .3, 0, 1.15, s)
    return box(-.65, -4.1, 1.4, 4.1)


def wm_clichy_wall(m, plans):
    """The memorial of the second war: a thick column with drawings cut into it, before two walls that bend forward."""
    s = WHITE
    post = circle(.95, 24, (0, 0), 1.25)
    stones(m, post, -1, 5.6, s)
    for e in (-1, 1):
        t = np.linspace(0, 1, 9)
        line = np.column_stack([-.5 + 1.0 * t ** 2 - .35 * np.sin(np.pi * t), e * (1.0 + 3.9 * t)])
        wall = shapely.LineString(line).buffer(.2, cap_style="flat")
        c = np.array(shapely.geometry.polygon.orient(wall, 1.0).exterior.coords)
        for a, b in zip(c[:-1], c[1:]):
            d = (b - a) / max(np.hypot(*(b - a)), 1e-6)
            m.block(Frame((*((a + b) / 2), 0), (d[1], -d[0], 0)), -np.hypot(*(b - a)) / 2, np.hypot(*(b - a)) / 2, -1, 2.7, -.02, 0, s)
        FR.slab(m, wall, 2.7, s)
    said(m, FRONT, ("1939", "1945"), 1.7, .3, 1.17, BROWN, 1.4)
    r = np.random.default_rng(3)
    for y in np.arange(2.3, 5.2, .55):                                          # the outlines of faces and hands
        x = r.uniform(-.35, .35)
        t = np.linspace(-.5, 3.4, 9)
        p = np.column_stack([x + .3 * np.cos(t), y + .24 * np.sin(t)])
        limb(m, [FRONT.at([a, b], 1.19 * np.sqrt(max(1 - (a / .95) ** 2, .05))) for a, b in p], [.02] * 9, CONCRETE, 4)
    stones(m, Polygon([(1.6, -3.6), (2.5, 0), (1.6, 3.6), (.9, 4.6), (-.6, 5.0), (-.6, -5.0), (.9, -4.6)]), -1, .12, s)
    PD.fence(m, [(1.5, -3.5), (2.2, -1.8), (2.4, 0), (2.2, 1.8), (1.5, 3.5)], .7, z=.1)
    return post.union(box(-.95, -5, .8, 5))


#       place, direction of u (degrees from the east), height of its ground, the register's numbers
PLACES = {
    "wm_montrouge": (649979.3, 6857675.8, -108.0, 74.5, ("0000000240211638",)),
    "wm_saintmande": (657289.5, 6860519.3, 0.0, 50.1, ()),
    "wm_levallois": (647828.0, 6867121.0, -60.0, 35.15, ()),
    "wm_lilas": (656860.3, 6864878.5, 0.0, 104.25, ()),
    "wm_gentilly": (652151.2, 6857450.2, -45.0, 47.45, ()),
    "wm_kremlin": (652817.8, 6857248.7, -109.6, 66.85, ()),
    "wm_vincennes": (658845.2, 6860703.5, -90.0, 52.10, ()),
    "wm_neuilly": (646813.0, 6864831.0, -72.0, 37.0, ()),
    "wm_clichy": (648893.0, 6866534.5, 45.0, 33.7, ()),
    "wm_pantin": (657156.8, 6865230.2, -80.0, 81.21, ()),
    "wm_pre": (656500.9, 6865278.6, 100.0, 66.5, ()),
    "wm_malakoff": (648712.8, 6857963.1, 60.5, 67.88, ()),
    "wm_vanves": (647915.4, 6858217.5, -142.5, 64.0, ("0000000240630425",)),
    "wm_issy": (646638.2, 6858606.4, -64.4, 34.10, ()),
    "wm_clichy_wall": (649618.7, 6867281.7, -70.0, 31.36, ()),
}


def build(name, homes, survey, part=0):
    return PA.placed(PLACES[name], globals()[name], homes, survey, part)
