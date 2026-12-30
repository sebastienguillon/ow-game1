"""The statues of the squares for bake.py: riders, marshals, writers, each on its pedestal. The figures come from figures.py, what they stand on from pedestals.py.

Places and sizes were measured on the aerial photo (`lab.py spots`), heights from the shadows or the laser scan. Most statues are lines of tables: RIDERS and STANDING. Those with more to them have a function.
Local coordinates (m): u is the way the statue looks, z up from the ground. What stands there today but not in 1984 is left out: La Fayette on the Cours la Reine, Lyautey, de Gaulle, Churchill.
"""
import math

import numpy as np
import shapely
from shapely.geometry import LineString, Point, Polygon, box

import figures
import lettering as LT
import palaces as PA
import pedestals as PD
import towers as TW
from churches import GOLD
from fire_stations import VINE
from louvre import BRONZE, PAINT
from monuments import ROSE, SCARLET, limb
from churches_west import TRAVERTINE
from churches_west import TRAVERTINE as MARBLE
from monuments_sport import CONCRETE
from notre_dame import STONE, Frame
from palaces import VERDIGRIS
from pedestals import BACK, FRONT, GRANITE, boards, circle, field, group, moulded, panel, pedestal, slab, steps, turned, words

USES = (figures, PD, LT)
REACH = 900.0                    # they are drawn up to here (m)


# --- Riders -------------------------------------------------------------------------------------------------------------------------

def rider(m, name, high, a, b, top, finish=BRONZE, stone=STONE, reliefs=BRONZE, stairs=2, out=.24, text=(), z=0.0, round_=False, shift=-.13, turn=0.0):
    """A rider on a block 2a long and 2b wide, `top` high. high: his size if he stood. Returns the outline of the steps."""
    shape = PD.circle(b, 28, wide=a / b) if round_ else slab(a, b)
    foot, z = steps(m, PD.grown(shape, out + .32), stairs, z=z, finish=stone) if stairs else (PD.grown(shape, out), z)
    pedestal(m, shape, z, top, stone, out, base=.7, cap=.6)
    moulded(m, slab(a * .93, b * .86), [(0, top), (0, top + .16)], finish)
    for k, (F, half) in enumerate(boards(a, b)):
        if reliefs is not None and k in (1, 3) and top - z > 2.4:
            panel(m, F, half - .35, z + 1.0, top - .85, reliefs, k + len(name))
        else:
            field(m, F, half - .28, z + .95, top - .8, stone)
    if text:
        words(m, FRONT.moved(z=a), text, (z + top) / 2 + .1 + .12 * len(text), .2, finish=finish)
    figures.put(m, FRONT, name, 0, top + .16, shift * high, high, finish, turn=turn)
    return foot


RIDERS = {
    #               figure, size, half length and width of the block, height of its top, options
    "foch": ("ride_marshal", 2.75, 3.4, 1.05, 6.6, dict(reliefs=None, text=("FOCH",), stairs=2)),
    "marcel": ("ride_robe", 2.75, 2.45, 1.3, 6.4, dict(finish=VERDIGRIS, reliefs=None, text=("ETIENNE", "MARCEL"))),
    "joffre": ("ride_marshal", 2.7, 2.4, 1.15, 4.4, dict(reliefs=None, text=("JOFFRE",))),
    "albert": ("ride_marshal", 2.65, 2.4, 1.15, 4.6, dict(reliefs=None, stone=GRANITE, text=("ALBERT",))),
    "washington": ("ride_sword", 2.6, 2.3, 1.0, 4.3, dict(finish=VERDIGRIS, stone=ROSE, reliefs=None, text=("WASHINGTON",))),
    # Bartlett, 1908, in the Cour Napoleon until the works for the pyramid; since then on the Cours la Reine. Which way it looked there is a guess.
    "fayette_louvre": ("ride_sword", 2.7, 2.4, 1.15, 4.2, dict(finish=VERDIGRIS, reliefs=None, text=("LA FAYETTE",))),
    "bolivar": ("ride_sword", 2.35, 2.0, 1.0, 3.5, dict(reliefs=None, text=("BOLIVAR",))),
    "jeanne_augustin": ("ride_jeanne_sword", 2.25, 1.8, .9, 2.9, dict(finish=VERDIGRIS, stone=GRANITE, reliefs=None, stairs=1)),
}


def louis14(m, plans):
    """Bosio, 1822: the king on a rearing horse that stands on its hind legs and its tail, two long reliefs, inside a round railing."""
    foot = rider(m, "ride_louis14", 3.0, 2.45, 1.2, 5.2, VERDIGRIS, MARBLE, stairs=3, out=.3, shift=-.05)
    for F, _ in boards(2.45, 1.2)[::2]:
        words(m, F.moved(z=0), ("LVDOVICO", "MAGNO"), 3.3, .17, finish=GOLD)
    ring = circle(7.15, 40)
    moulded(m, ring, [(.16, -.5), (.16, .22), (-.16, .22), (-.16, -.2)], STONE, top=False)
    PD.fence(m, PD.around(ring), 1.25, .16, z=.2, posts=1)
    return ring.buffer(.2).difference(foot).difference(ring.buffer(-.25)).union(foot)


def henri(m, plans):
    """Lemot, 1818, cast from other kings and an emperor: Henri IV between the two arms of the Pont Neuf."""
    rider(m, "ride_henri", 2.75, 2.35, 1.12, 4.1, VERDIGRIS, MARBLE, stairs=3, out=.28)
    yard = slab(4.6, 3.7)
    PD.fence(m, PD.around(yard), 1.5, .15, posts=1)
    moulded(m, yard, [(.14, -.5), (.14, .16), (-.14, .16), (-.14, -.2)], STONE, top=False)
    return yard.buffer(.12)


def louis13(m, plans):
    """Dupaty and Cortot, 1825, in white marble: a tree trunk carries the horse."""
    rider(m, "ride_louis13", 2.7, 2.3, 1.1, 3.1, MARBLE, MARBLE, None, stairs=1, out=.26)
    limb(m, [(.15, .05, 3.2), (.05, .1, 3.8), (.12, 0, 4.5), (.0, .05, 5.0)], (.42, .27, .24, .3), MARBLE, 9)
    m.buds([(.35, .3, 3.4), (-.2, -.3, 3.35), (.2, -.25, 3.7)], (.24, .22, .22), MARBLE)
    yard = slab(4.1, 2.9)
    PD.fence(m, PD.around(yard), 1.3, .15, posts=1)
    moulded(m, yard, [(.12, -.5), (.12, .14), (-.12, .14), (-.12, -.2)], STONE, top=False)
    return yard.buffer(.1)


def jeanne(m, plans):
    """Frémiet, 1874: the gilded rider with her banner."""
    rider(m, "ride_jeanne", 2.35, 1.75, .92, 3.0, GOLD, STONE, None, stairs=1, out=.2, text=("JEANNE", "DARC"))
    ring = PD.grown(slab(1.75, .92), 1.05)
    PD.chains(m, np.array(shapely.geometry.polygon.orient(ring).exterior.coords)[:-1], .75, .11)
    return ring


def charlemagne(m, plans):
    """The brothers Rochet, 1878: the emperor on horseback, Roland and Olivier walk beside him."""
    shape = slab(3.0, 2.35, .5)
    foot, z = steps(m, PD.grown(shape, .4), 2, .2)
    pedestal(m, shape, z, 3.3, STONE, .26, .7, .55)
    for F, half in boards(3.0, 2.35):
        field(m, F, half - .8, 1.35, 2.5)
    words(m, FRONT.moved(z=3.0), ("CHARLEMAGNE",), 1.85, .24)
    figures.put(m, FRONT, "ride_charlemagne", 0, 3.3, -.3, 2.95, VERDIGRIS)
    group(m, FRONT, [("knight", 1.45, 3.3, .95, 2.75, 12), ("knight", -1.45, 3.3, .75, 2.75, -14, True)], VERDIGRIS)
    for e in (-1, 1):                                                           # the reins they hold
        limb(m, [(1.75, e * .35, 6.4), (1.6, e * .8, 5.6), (1.15, e * 1.15, 4.9)], (.03, .03, .03), VERDIGRIS, 5)
    return foot


def france(m, plans):
    """Wederkinch, 1930, a gift of the Danish: France rides out, sword first."""
    plate, z = steps(m, circle(3.6, 32), 3, .15, .42)
    shape = PD.circle(1.1, 28, wide=1.9)
    pedestal(m, shape, z, 3.6, STONE, .16, .4, .3)
    figures.put(m, FRONT, "ride_jeanne_sword", 0, 3.6, -.3, 2.7, VERDIGRIS)
    return plate


def _rider(m, name):
    figure, high, a, b, top, more = RIDERS[name]
    return rider(m, figure, high, a, b, top, **more)


# --- On foot -----------------------------------------------------------------------------------------------------------------------

def standing(m, name, high, a, b, top, finish=BRONZE, stone=STONE, stairs=1, out=.18, text=(), round_=False, turn=0.0, back=0.0, rail=0.0, chain=0.0, reliefs=(), plinth=.1, flip=False, reliefs_in=None):
    """A figure on a block. rail, chain: how far around it a railing or chains stand. reliefs: on which sides (0 front, 1 left, 2 back, 3 right)."""
    shape = circle(b, 24, wide=a / b) if round_ else slab(a, b)
    foot, z = steps(m, PD.grown(shape, out + .22), stairs, finish=stone) if stairs else (PD.grown(shape, out), 0.0)
    pedestal(m, shape, z, top, stone, out, base=min(.55, top * .22), cap=min(.42, top * .18))
    if plinth:
        moulded(m, circle(min(a, b) * .82, 20, (-back, 0)) if round_ else slab(a * .84, b * .84), [(0, top), (0, top + plinth)], finish)
    if not round_ and top > 1.4:
        for k, (F, half) in enumerate(boards(a, b)):
            y0, y1 = z + min(.55, top * .22) + .15, top - min(.42, top * .18) - .13
            if k in reliefs:
                panel(m, F, half - .13, y0, y1, finish if reliefs_in is None else reliefs_in, k + len(name))
            elif y1 - y0 > .5:
                field(m, F, half - .13, y0, y1, stone)
    if text:
        size = min(.2, 2 * b * .8 / max(len(w) for w in text) / .8)
        words(m, FRONT.moved(z=a), text, (z + top) / 2 + size * (len(text) - 1) * .85, size, finish=finish if finish != stone else BRONZE)
    figures.put(m, FRONT, name, 0, top + plinth, -back, high, finish, turn=turn, flip=flip)
    if rail:
        yard = PD.grown(shape, rail)
        PD.fence(m, PD.around(yard), 1.05, .15, posts=1)
        return yard.buffer(.06)
    if chain:
        c = np.array(shapely.geometry.polygon.orient(PD.grown(slab(a, b), chain)).exterior.coords)[:-1]
        PD.chains(m, c, .72, .1)
        return Polygon(c).buffer(.1)
    return foot


STANDING = {
    #          figure, size, half depth and width of the block, height of its top, options
    "ney": ("sabre", 2.65, .85, .85, 2.75, dict(rail=1.1, text=("NEY",))),
    "balzac": ("balzac", 2.75, .72, .72, 1.65, dict(stone=GRANITE, stairs=0, out=.05, plinth=.06, text=("BALZAC",))),
    "diderot": ("seated_coat", 2.75, 1.05, .9, 2.15, dict(back=.15, text=("DIDEROT",))),
    "montaigne": ("seated_coat", 2.25, .95, .8, .75, dict(back=.2, stone=GRANITE, stairs=0, out=.05, plinth=.05, turn=8)),
    "beaumarchais": ("coat_wig", 2.45, .8, .8, 2.45, dict(round_=True, text=())),
    "balzac_friedland": ("seated_robe", 2.9, 1.25, 1.1, 2.5, dict(finish=MARBLE, stone=MARBLE, back=.2, text=("BALZAC",))),
    "fayolle": ("marshal", 2.7, 1.05, 1.05, 3.0, dict(text=("FAYOLLE",))),
    "mangin": ("greatcoat", 2.9, 1.3, 1.5, 3.2, dict(reliefs=(1, 3), text=("MANGIN",))),
    "garibaldi": ("soldier", 2.35, .85, .85, 2.7, dict(finish=VERDIGRIS, text=("GARIBALDI",))),
    "franklin": ("seated_wig", 2.4, 1.3, 1.1, 1.9, dict(finish=VERDIGRIS, reliefs=(1, 3), back=.2, stairs=2, text=("FRANKLIN",))),
    "jeanne_marcel": ("maid_armour", 2.2, .8, .8, 2.3, dict(finish=VERDIGRIS, round_=True, rail=1.3)),
    "berlioz": ("coat_stand", 2.5, .8, .8, 1.9, dict(finish=STONE, plinth=.08, text=("BERLIOZ",))),
    "rochambeau": ("coat_wide", 2.75, 1.0, 1.0, 2.9, dict(finish=VERDIGRIS, text=("ROCHAMBEAU",))),
    "sarah": ("seated_gown", 2.6, 1.2, 1.0, 1.6, dict(finish=MARBLE, stone=MARBLE, back=.1, plinth=0.05)),
    "beethoven": ("coat_wide", 2.4, .8, .8, 1.6, dict(finish=STONE)),
}


def _standing(m, name):
    figure, high, a, b, top, more = STANDING[name]
    return standing(m, figure, high, a, b, top, **more)


def clemenceau(m, plans):
    """Cogné, 1932: he strides over the rocks of the front in his old hat."""
    ground = Polygon([(2.1, -1.2), (2.3, .9), (.8, 1.7), (-1.4, 1.5), (-2.2, .2), (-1.6, -1.5), (.6, -1.8)])
    PD.boulder(m, ground, 1.7, CONCRETE, 11, .3, 5)
    figures.put(m, FRONT, "greatcoat", 0, 1.62, .1, 2.7, BRONZE)
    words(m, turned(0, (1.95, 0)), ("CLEMENCEAU",), .55, .17)
    return ground


def danton(m, plans):
    """Auguste Paris, 1891: he points at the enemy, a volunteer and a boy with a drum at his feet."""
    shape = slab(1.35, 1.6, .25)
    foot, z = steps(m, PD.grown(shape, .4), 2)
    pedestal(m, shape, z, 2.85, STONE, .22, .55, .45)
    words(m, FRONT.moved(z=1.35), ("DANTON",), 1.75, .24)
    for F, half in boards(1.35, 1.6)[1:]:
        field(m, F, half - .4, 1.0, 2.25)
    figures.put(m, FRONT, "coat_point", 0, 2.95, -.2, 3.0, BRONZE)
    moulded(m, slab(1.15, 1.4), [(0, 2.85), (0, 2.95)], BRONZE)
    group(m, FRONT, [("seated_nude", .95, 2.95, .35, 2.3, 38), ("seated_coat", -.95, 2.95, .45, 2.2, -36)], BRONZE)
    limb(m, [(.9, -1.15, 3.0), (.7, -.95, 4.5), (.55, -.8, 5.6)], (.03, .025, .02), BRONZE, 5)                                # a rifle
    m.lathe((.95, .95, 2.95), [(.26, 0), (.28, .05), (.26, .1), (.26, .4), (.28, .45), (.24, .47), (0, .47)], 14, BRONZE)       # the drum
    return foot


def comte(m, plans):
    """Injalbert, 1902: his bust, a mother with her child on the left, a student who thinks on the right."""
    shape = slab(1.0, 2.6)
    foot, z = steps(m, PD.grown(shape, .5), 2, finish=MARBLE)
    moulded(m, shape, [(.1, z), (.1, .75), (0, .85)], MARBLE)
    pedestal(m, slab(.62, .62), .85, 3.3, MARBLE, .14, .4, .35, low=.85)
    words(m, FRONT.moved(z=.62), ("AVGVSTE", "COMTE"), 2.3, .16)
    PD.bust(m, FRONT, 0, 3.55, 0, 1.0, "coat_stand", MARBLE)
    group(m, FRONT, [("madonna", -1.6, .85, .1, 2.35, 18), ("seated_nude", 1.55, .85, .1, 2.4, -24)], MARBLE)
    return foot


def dumas(m, plans):
    """Gustave Doré, 1883: Dumas in his chair high up, three readers in front, d'Artagnan at the back."""
    plate, z = steps(m, slab(2.55, 2.55), 2, .2, .4)
    moulded(m, slab(1.75, 1.75), [(.1, z), (.1, z + .95), (0, z + 1.05)], STONE)
    pedestal(m, slab(1.0, 1.0), z + 1.05, 5.0, STONE, .2, .55, .5, low=z + 1.05)
    words(m, FRONT.moved(z=1.0), ("ALEXANDRE", "DVMAS"), 3.6, .16)
    figures.put(m, FRONT, "seated_coat", 0, 5.0, -.1, 2.8, BRONZE)
    q = z + 1.05
    group(m, FRONT, [("seated_gown", 0, q, 1.4, 1.75, 0), ("seated_coat", -.95, q, 1.3, 1.75, 14), ("coat_worker", .85, q, 1.35, 1.75, -16)], BRONZE)
    group(m, BACK, [("seated_wig", 0, q, 1.35, 2.0, 0)], BRONZE)
    limb(m, BACK.at([(.45, q + 1.1), (.75, q + .6), (1.0, q + .15)], np.array([1.7, 1.6, 1.5])), (.03, .02, .012), BRONZE, 5)
    for F, half in boards(1.0, 1.0)[1::2]:
        field(m, F, half - .2, q + .7, 4.3)
    return plate


def dumas_fils(m, plans):
    """Saint-Marceaux, 1906, marble: the writer in a dressing gown, his heroines around his feet."""
    foot, z = steps(m, circle(2.0, 28), 2, finish=MARBLE)
    moulded(m, circle(1.35, 24), [(.15, z), (.12, .8), (0, .9), (-.15, 2.9), (0, 3.2), (0, 3.4)], MARBLE)
    figures.put(m, FRONT, "seated_robe", 0, 3.4, -.1, 2.5, MARBLE)
    for k, (a, name) in enumerate(((28, "gown_rest"), (-30, "gown_step"), (100, "gown_raise"), (-105, "queen"))):
        F = turned(a)
        figures.put(m, F, name, 0, .85, 1.35, 1.95, MARBLE, flip=k % 2 == 1)
    return foot


def gallieni(m, plans):
    """Jean Boucher, 1926: four women, the towns and lands he served, carry the marshal."""
    foot, z = steps(m, slab(1.35, 1.35), 2)
    moulded(m, slab(1.3, 1.3), [(0, z), (0, z + .3), (-.1, z + .4)], STONE)
    moulded(m, slab(.62, .62), [(0, .7), (0, 2.75)], STONE, top=False)
    moulded(m, slab(1.0, 1.0), [(-.3, 2.7), (.1, 2.85), (.1, 3.05), (0, 3.15)], STONE)
    for k in range(4):
        F = turned(45 + 90 * k)
        figures.put(m, F, "caryatid", 0, .72, .82, 1.85, STONE, flip=k % 2 == 1)
    words(m, FRONT.moved(z=1.35), ("GALLIENI",), .22, .15)
    figures.put(m, FRONT, "marshal", 0, 3.15, -.05, 2.75, STONE)
    return foot


def leclerc(m, plans):
    """Raymond Martin, 1969: the general with his cane before a long bow of stone, two masts beside it."""
    _, z = steps(m, slab(6.2, 6.9), 1, .14)
    c = np.linspace(-1, 1, 25)
    outer = np.column_stack([-3.4 - .0 * c + 1.6 * c ** 2, c * 5.6])
    wall = LineString(outer).buffer(.32, cap_style="flat")
    TW.floor(m, wall, 0, 4.6, STONE)
    for k in range(3, 22, 1):                                                                   # the names of his battles
        if k % 3 == 0:
            p, q = outer[k], outer[k + 1]
            d = (q - p) / np.hypot(*(q - p))
            F = Frame((*((p + q) / 2 + np.array([d[1], -d[0]]) * .32), 0), (d[1], -d[0], 0))
            for y in np.arange(1.0, 4.2, .42):
                m.block(F, -.55, .55, y, y + .13, 0, .012, BRONZE)
    pedestal(m, slab(.75, .75), z, 1.9, STONE, .08, .25, .2)
    words(m, FRONT.moved(z=.75), ("LECLERC",), 1.0, .17)
    figures.put(m, FRONT, "marshal", 0, 1.9, 0, 3.5, BRONZE)
    solids = [slab(.85, .85), wall]
    for e in (-1, 1):
        m.lathe((1.6, e * 5.6, 0), [(.16, -.3), (.16, .5), (.10, .6), (.05, 13.5), (.09, 13.6), (0, 13.8)], 8, PAINT)
        solids.append(Point(1.6, e * 5.6).buffer(.18))
    return shapely.union_all(solids)


def pasteur(m, plans):
    """Falguière, 1904, in white marble: Pasteur in his chair, around him those he healed, and Death driven off."""
    plate, z = steps(m, slab(3.2, 3.2), 3, .17, .3, finish=STONE)
    moulded(m, circle(2.35, 32), [(.2, z), (.2, z + .25), (0, z + .4), (0, 1.5), (.12, 1.65), (0, 1.75)], MARBLE)
    pedestal(m, circle(1.25, 24), 1.75, 4.0, MARBLE, .18, .4, .4, low=1.75)
    words(m, FRONT.moved(z=1.26), ("PASTEVR",), 2.9, .2)
    figures.put(m, FRONT, "seated_robe", 0, 4.0, -.1, 2.9, MARBLE)
    for k, (a, name, high) in enumerate(((35, "madonna", 2.0), (-38, "gown_step", 2.0), (80, "seated_gown", 2.0), (125, "youth", 1.95), (180, "seated_nude", 2.0), (-85, "seated_robe", 2.0), (-130, "gown_rest", 2.0))):
        figures.put(m, turned(a), name, 0, 1.75, 1.75, high, MARBLE, flip=k % 2 == 1)
    figures.put(m, turned(150), "lion_lie", 0, 1.75, 1.7, .9, MARBLE, turn=80)
    return plate


def alphand(m, plans):
    """Dalou and Formigé, 1899: he stands before a half circle of stone with reliefs of his workers and friends."""
    a = np.radians(np.linspace(112, 248, 29))
    ring = np.column_stack([3.0 + 7.4 * np.cos(a), 7.4 * np.sin(a)])
    line = LineString(ring)
    base, wall = line.buffer(1.0, cap_style="flat"), line.buffer(.36, cap_style="flat")
    TW.floor(m, base, -.5, .45, STONE)
    TW.floor(m, line.buffer(.8, cap_style="flat"), .45, .85, STONE)                                    # a bench
    TW.floor(m, wall, .85, 3.0, STONE)
    TW.floor(m, line.buffer(.5, cap_style="flat"), 3.0, 3.28, STONE)
    for k in range(1, 28, 3):
        if 11 < k < 17:
            continue
        p, q = ring[k], ring[min(k + 2, 28)]
        d = (q - p) / np.hypot(*(q - p))
        n = np.array([-d[1], d[0]])
        n = n if n @ (np.array([3.0, 0]) - (p + q) / 2) > 0 else -n
        F = Frame((*((p + q) / 2 + n * .38), 0), (*n, 0))
        panel(m, F, np.hypot(*(q - p)) / 2 - .05, 1.0, 2.85, STONE, k, deep=.16)
    pedestal(m, slab(.8, .9, o=(-4.2, 0)), .45, 3.9, STONE, .16, .5, .45)
    words(m, FRONT.moved(z=-3.4), ("ALPHAND",), 2.6, .2)
    figures.put(m, FRONT, "coat_worker", 0, 3.9, -4.2, 2.5, STONE)
    return base.union(slab(1.0, 1.1, o=(-4.2, 0)))


def genevieve(m, plans):
    """Landowski, 1928: the patron saint high on her pylon, with the child Paris and its ship before her, looking up the river."""
    for k, (r, z0, z1) in enumerate(((1.75, -9.0, 1.2), (1.5, 1.2, 1.5))):
        moulded(m, circle(r, 8), [(0, z0), (0, z1)], STONE)
    for a, b, o, z0, z1, thin in ((1.35, 1.15, 0, 1.5, 13.9, .80), (.55, .70, -1.35, 1.5, 9.8, .80)):                # the shaft, and a buttress on the side of the bridge
        p, q = slab(a, b, .06, (o, 0)), slab(a * thin, b * thin, .05, (o + (.35 if o else 0), 0))
        ca, cb = (np.array(shapely.geometry.polygon.orient(k).exterior.coords)[:-1] for k in (p, q))
        for c, d, e, f in zip(ca, np.roll(ca, -1, axis=0), np.roll(cb, -1, axis=0), cb):
            n = np.array([d[1] - c[1], c[0] - d[0], 0]) / np.hypot(*(d - c))
            m.quads([[(*c, z0), (*d, z0), (*e, z1), (*f, z1)]], [n], STONE)
        PD.lid(m, q, z1)
    figures.put(m, FRONT, "gown_rest", 0, 13.85, -.10, 4.9, STONE)
    m.block(FRONT, -.55, .55, 13.85, 17.0, -.75, -.35, STONE)
    figures.put(m, FRONT, "putto", 0, 13.85, .62, 3.6, STONE)
    m.block(FRONT, -.45, .45, 13.85, 14.35, .55, 1.0, STONE)
    return circle(1.8, 8)


def athena(m, plans):
    """Drivier, 1931, gilded: once the goddess on the stairs of the museum of the colonies, since 1935 above the cascade of the Porte Dorée."""
    pool = circle(4.3, 40)
    PD.basin(m, pool, .4, .5, .3, STONE)
    for k in range(5):                                                                            # steps the water runs down before her
        a = 3.3 - .42 * k
        m.block(FRONT, -1.5, 1.5, 0, .55 + .26 * k, -.6, a, STONE)
        m.block(FRONT, -1.44, 1.44, .55 + .26 * k, .57 + .26 * k, -.6, a - .03, PD.WATER)
        PD.falls(m, FRONT, -1.44, 1.44, .30 + .26 * k, .56 + .26 * k, a + .015, k)
    pedestal(m, slab(1.0, 1.05), .3, 4.6, GRANITE, .16, .5, .35, low=-.5)
    figures.put(m, FRONT, "athena", 0, 4.6, 0, 4.5, GOLD)
    figures.put(m, FRONT, "victory", .95, 6.4, .55, .95, GOLD)
    return pool


def zouave(m, plans):
    """Dieboldt, 1856: by his boots, knees and beard the city reads its floods. u: out of the pier, upstream."""
    m.block(FRONT, -1.15, 1.15, -4.0, -.3, -1.6, 1.0, STONE)
    m.ledge(FRONT, -1.25, 1.25, -.35, .35, -1.6, 2.8, STONE)
    m.block(FRONT, -1.25, 1.25, 0, 5.8, -1.9, -1.0, STONE)
    figures.put(m, FRONT, "zouave", 0, 0, 0, 5.0, STONE)
    return Polygon()


def garnier(m, plans):
    """Puech, 1898: the bust of the sailor and explorer above three figures of the Mekong."""
    foot, z = steps(m, circle(1.35, 24), 2)
    moulded(m, circle(1.05, 20), [(.1, z), (.1, .7), (0, .8), (-.35, 1.2), (-.45, 3.0), (-.3, 3.25), (-.32, 3.4)], STONE)
    PD.bust(m, FRONT, 0, 3.6, 0, 1.15, "marshal", BRONZE)
    for k, name in enumerate(("gown_rest", "nymph_urn", "gown_step")):
        figures.put(m, turned(120 * k + 20), name, 0, .8, .62, 1.75, VERDIGRIS, flip=k == 1)
    return foot


def pinel(m, plans):
    """Ludovic Durand, 1885: the doctor breaks the chains of the mad."""
    shape = slab(1.5, 1.7, .3)
    foot, z = steps(m, PD.grown(shape, .4), 2)
    pedestal(m, shape, z, 2.5, STONE, .2, .5, .4)
    words(m, FRONT.moved(z=1.5), ("PHILIPPE PINEL",), 1.6, .17)
    group(m, FRONT, [("coat_wig", 0, 2.5, -.3, 2.6, 0), ("seated_gown", -.95, 2.5, .3, 2.1, 30), ("seated_raise", .95, 2.5, .35, 2.1, -34)], BRONZE)
    return foot


def mickiewicz(m, plans):
    """Bourdelle, 1929: the poet as a pilgrim on a column with reliefs, the Epic of Poland with her sword halfway up."""
    foot, z = steps(m, circle(2.4, 28), 3)
    moulded(m, circle(1.5, 20), [(.15, z), (.15, 1.0), (0, 1.1), (0, 2.9), (.12, 3.0), (.12, 3.2), (-.1, 3.3)], STONE)
    for k in range(6):
        panel(m, turned(k * 60, ).moved(z=1.47), .6, 1.25, 2.75, BRONZE, k)
    moulded(m, circle(.85, 16), [(0, 3.3), (-.05, 8.2), (.2, 8.6), (.2, 8.9), (0, 9.0)], STONE)
    figures.put(m, FRONT, "maid_armour", 0, 4.6, .85, 2.4, BRONZE)
    figures.put(m, FRONT, "coat_wide", 0, 9.0, 0, 3.0, BRONZE)
    limb(m, FRONT.at([(.75, 9.0), (.72, 10.4), (.7, 12.0)], np.array([.3, .3, .3])), (.035, .03, .03), BRONZE, 5)
    return foot


def barye(m, plans):
    """Bernier, 1894: the tall base for the sculptor of animals. Its bronzes went to the furnace in 1942, the four groups of stone stayed."""
    foot, z = steps(m, slab(2.6, 2.0), 3)
    moulded(m, slab(2.3, 1.7), [(.12, z), (.12, 1.2), (0, 1.35)], STONE)
    pedestal(m, slab(1.4, 1.1), 1.35, 6.6, STONE, .24, .7, .7, low=1.35)
    panel(m, FRONT.moved(z=1.4), .8, 3.4, 5.4, STONE, 3)
    for F, half in boards(1.4, 1.1)[1:]:
        field(m, F, half - .3, 2.5, 5.6)
    for e, name in ((-1, "lion_sit"), (1, "seated_nude")):
        figures.put(m, FRONT.moved(x=e * .95, z=1.75), name, 0, 1.35, 0, 1.35, STONE, turn=e * 20)
    return foot


def serpollet(m, plans):
    """Jean Boucher, 1911: a steam car breaks out of the stone, the crowd cheers and one man just gets away."""
    foot, z = steps(m, slab(1.6, 2.0), 1)
    PD.boulder(m, box(-1.5, -1.8, 1.3, 1.8), 2.6, STONE, 4, .15, 5)
    F = FRONT.moved(z=1.1)
    m.block(F, -.55, .55, .75, 1.35, -.4, 1.0, STONE)                                           # the bonnet
    m.block(F, -.62, .62, 1.3, 1.42, -.4, .2, STONE)
    for e in (-1, 1):
        m.relief(Frame(F.at([e * .78, .62], .75), (0, float(e), 0)), Point(0, 0).buffer(.42, quad_segs=6), -.14, .04, STONE, back=True)       # a wheel
    group(m, FRONT, [("coat_wide", 0, 1.6, .75, 1.7, 0), ("coat_worker", -1.05, .9, 1.0, 1.7, 30), ("gown_raise", 1.0, 1.0, .9, 1.65, -24), ("seated_nude", .2, z, 2.0, 1.5, 60)], STONE)
    return foot.union(box(-1, -1, 2.3, 1))


def fayette_washington(m, plans):
    """Bartholdi, 1895: the two shake hands under their flags."""
    shape = slab(1.1, 1.5)
    foot, z = steps(m, PD.grown(shape, .4), 2)
    pedestal(m, shape, z, 2.7, STONE, .2, .5, .4)
    for F, half in boards(1.1, 1.5):
        field(m, F, half - .2, 1.05, 2.15)
    group(m, FRONT, [("coat_wide", -.62, 2.7, 0, 2.6, 28), ("coat_wide", .62, 2.7, 0, 2.6, -28, True)], VERDIGRIS)
    limb(m, FRONT.at([(.3, 2.7), (.28, 4.6), (.26, 6.2)], np.array([-.5, -.55, -.6])), (.04, .035, .03), VERDIGRIS, 6)
    t = np.linspace(0, 1, 6)
    for k in range(5):
        limb(m, FRONT.at(np.column_stack([.26 - .75 * t, 6.05 - .3 * k - .5 * t ** 1.4]), -.6 + .12 * np.sin(5 * t + k)), np.full(6, .12), VERDIGRIS, 5)
    return foot


def steinlen(m, plans):
    """Vannier, 1936: a couple under a tree in relief, over a small basin."""
    PD.basin(m, box(.2, -2.2, 2.6, 2.2), .3, .55, .4)
    m.block(FRONT, -1.9, 1.9, -.4, 3.3, -.5, .3, STONE)
    m.ledge(FRONT, -2.0, 2.0, 3.25, .25, -.5, .95, STONE)
    group(m, FRONT, [("gown_rest", -.45, .85, .35, 2.1, 20), ("coat_worker", .5, .85, .35, 2.15, -20)], STONE)
    limb(m, FRONT.at([(1.35, .6), (1.30, 1.7), (1.05, 2.5), (.5, 2.95)], .36), (.16, .13, .10, .06), STONE, 7)      # the tree
    return box(-.5, -2.2, 2.6, 2.2)


def writers(m, plans):
    """The monuments of the Parc Monceau, marble busts and dreaming women: Maupassant, Musset, Gounod, Thomas, Chopin."""
    out = []
    for k, (x, y, angle, low, name, women) in enumerate(GARDEN):
        o, a = local("writers", x, y), angle - PLACES["writers"][2]
        z = low - PLACES["writers"][3]
        F = turned(a, o, z)
        t = np.radians(a)
        d = np.array([np.cos(t), np.sin(t)])
        r = np.array([-d[1], d[0]])
        base = Polygon([o + d * u + r * v for u, v in ((-.8, -1.5), (1.1, -1.5), (1.1, 1.5), (-.8, 1.5))])
        moulded(m, base, [(.15, z - .6), (.15, z + .2), (0, z + .3), (0, z + .75), (-.06, z + .8)], MARBLE)
        up = Polygon([o + d * u + r * v for u, v in ((-.65, -.45), (.2, -.45), (.2, .45), (-.65, .45))])
        pedestal(m, up, z + .8, z + 2.7, MARBLE, .12, .3, .3, low=z + .8)
        PD.bust(m, F, 0, 2.95, -.2, .85, name, MARBLE)
        for i, (figure, side, turn) in enumerate(women):
            figures.put(m, F, figure, side, .8, .45, 1.85, MARBLE, turn=turn, flip=side > 0)
        out.append(PD.grown(base, .15))
    return shapely.union_all(out)


GARDEN = (          # x, y (Lambert 93), the way it looks, the height of the ground, whose head, the figures below
    (649388.1, 6864652.3, 200, 45.5, "coat_stand", [("seated_gown", .85, -20)]),
    (649189.3, 6864565.1, -60, 43.9, "seated_robe", [("seated_gown", -.9, 14), ("gown_rest", .95, -20)]),
    (649372.5, 6864552.4, 150, 46.8, "coat_wide", [("gown_step", -.95, 16), ("putto", .9, -10), ("gown_raise", .35, 0)]),
    (649380.2, 6864596.8, 170, 45.6, "coat_wide", [("seated_raise", .9, -25)]),
    (649101.5, 6864588.1, -30, 43.6, "youth", [("seated_gown", -.9, 22), ("angel", .95, -18)]),
)


def fellah(m, plans):
    """Beauvallet, 1806: an Egyptian with two jugs in the gate of a temple, on the wall of the hospital."""
    slope = Polygon([(-1.75, -.3), (1.75, -.3), (1.45, 4.6), (-1.45, 4.6)])
    niche = Polygon([(-.82, .95), (.82, .95), (.68, 3.6), (-.68, 3.6)])
    m.relief(FRONT, slope.difference(niche), 0, .55, STONE)
    m.relief(FRONT, niche.buffer(.1), .02, .08, STONE)                                       # the house behind has a shop
    m.strip(FRONT, -1.6, 1.6, [(.55, 4.6), (.62, 4.65), (.6, 4.75), (.68, 5.0), (.95, 5.3), (.95, 5.42), (0, 5.45)], STONE)
    for e in (-1, 1):                                                                             # the winged sun
        m.relief(FRONT, Polygon([(e * .1, 4.95), (e * 1.2, 5.12), (e * 1.25, 5.02), (e * .2, 4.8)]).buffer(.02), .6, .8, STONE)
    m.block(FRONT, -.95, .95, .45, .95, 0, .75, STONE)
    figures.put(m, FRONT, "youth", 0, .95, .32, 2.35, STONE)
    for e in (-1, 1):
        m.lathe(FRONT.at([e * .5, 1.85], .32), [(.06, 0), (.14, .12), (.15, .28), (.07, .42), (.1, .5), (0, .5)], 10, STONE)
        PD.jet(m, FRONT.at([e * .5, 1.88], .45), FRONT.at([e * .55, .5], 1.0), .02)
    PD.basin(m, box(.6, -1.2, 1.9, 1.2), .2, .5, .36)
    return box(.0, -1.75, 1.9, 1.75)


def vauban(m, plans):
    """Bouchard, 1960: Vauban in stone among the gabions of a siege, on a slanted block with the plan of one of his fortresses."""
    moulded(m, slab(1.5, 1.5), [(0, -.6), (0, .06)], STONE)
    moulded(m, slab(1.17, 1.17), [(0, .06), (-.09, 1.0), (-.1, 1.0), (-.2, 3.2)], STONE)
    F = Frame((1.0, 0, 0), (1, 0, 0))
    LT.word(m, F, "cinzel", "VAUBAN", 0, 2.68, .27, -.06, .075, PD.GRANITE)
    LT.word(m, F, "cinzel", "1633 - 1707", 0, 2.42, .15, -.06, .085, PD.GRANITE)
    a = np.arange(16) * math.pi / 8                                                  # the star of the ramparts
    star = lambda r: Polygon(np.column_stack([r * np.where(np.arange(16) % 2, .72, 1) * np.sin(a), 1.62 + r * np.where(np.arange(16) % 2, .72, 1) * np.cos(a)]))
    for r in (.56, .44, .3):
        m.relief(F.moved(z=.05), star(r).difference(star(r - .035)), -.05, .02, STONE)
    m.relief(F.moved(z=.05), box(-.13, 1.49, .13, 1.75).difference(shapely.union_all([box(-.13 + .09 * k, 1.49, -.11 + .09 * k, 1.75) for k in range(4)])), -.05, .02, STONE)
    first = len(m.p)
    PD.boulder(m, Polygon([(.96, -.9), (.97, .9), (-.9, .92), (-.95, -.92)]), .4, STONE, 5, .1, 3)
    PD.boulder(m, Polygon([(-.02, -.7), (.0, .5), (-.8, .75), (-.85, -.75)]), 1.25, STONE, 9, .2, 4)
    for u, v, r, high in ((.28, .62, .27, 1.35), (-.35, -.68, .25, 1.0)):                      # the gabions, baskets full of earth
        m.lathe((u, v, .3), [(q, high * k / 16) for k in range(17) for q in (r * (.98 + .06 * (k % 2)),)] + [(0, high)], 14, STONE)
    for k in range(first, len(m.p)):
        m.p[k] = m.p[k] + np.array([0, 0, 3.12])
    figures.put(m, FRONT, "coat_wide", 0, 3.55, .12, 2.75, STONE)
    return slab(1.5, 1.5)


def grasse(m, plans):
    """Landowski, 1931: Admiral de Grasse before a relief of bronze, on which his sailors haul in the ropes and bring up a gun, crowded about by the crew on the deck above."""
    W, H, y0 = 2.62, 3.2, .52
    moulded(m, box(-.52, -W - .12, .06, W + .12), [(0, -.9), (0, y0)], STONE)
    outer = Polygon([(-W - .12, 0), (W + .12, 0), (W + .12, H - .04), (-.35, H + .12), (-W - .12, H - .12)])
    inner = Polygon([(-W, y0), (W, y0), (W, H - .16), (-.35, H), (-W, H - .24)])
    B = Frame((-.1, 0, 0), (1, 0, 0))
    m.relief(B, outer.difference(inner), -.42, .1, STONE, back=True)
    m.relief(B, inner, -.42, 0, VERDIGRIS, back=True)
    at = lambda *q: [tuple(B.at([x, y], z)) for x, y, z in q]
    m.relief(B, Polygon([(-.35, 2.55), (W, 2.5), (W, 2.68), (-.35, 2.74)]), 0, .1, VERDIGRIS)                                # the edge of the deck, the crew above it
    rng = np.random.default_rng(1722)
    for x in np.arange(-.25, W - .1, .2):
        PD.ellipsoid(m, tuple(B.at([x, 2.83 + .05 * rng.random()], .03)), (.09, .085, .11), VERDIGRIS, 7)
    for k in range(7):                                                                                                      # the shrouds
        limb(m, at((-2.45 + .3 * k, 2.88, .03), (-1.75 + .3 * k, 1.75, .03)), (.022, .022), VERDIGRIS, 5)
    for x, turn, high, z in ((-2.3, 62, 1.92, .1), (-1.85, 58, 1.9, .14), (-1.4, 64, 1.95, .1), (-.95, 70, 1.9, .1)):       # they pull
        figures.put(m, B, "push", x, y0 + .06, z, high, VERDIGRIS, turn=turn, flat=.45, behind=.0, version="light")
    limb(m, at((-2.2, 1.5, .2), (-1.2, 1.62, .24), (-.3, 1.42, .2)), (.03, .03, .03), VERDIGRIS, 6)
    figures.put(m, B, "push", .55, y0 + .06, .08, 1.85, VERDIGRIS, turn=60, flat=.4, behind=.0, version="light")
    limb(m, at((.7, 1.05, .16), (1.35, 1.3, .2), (1.75, 1.32, .2)), (.17, .15, .13), VERDIGRIS, 10)                         # the gun on its carriage
    m.relief(B, Polygon([(.75, .8), (2.5, .8), (2.5, 1.02), (2.2, 1.2), (1.6, 1.2), (.8, 1.0)]), 0, .14, VERDIGRIS)
    for x in (1.0, 1.55, 2.2):
        m.relief(B, Point(x, .72).buffer(.14, 5), 0, .19, VERDIGRIS)
    figures.put(m, B, "push", 1.95, y0 + .06, .16, 1.95, VERDIGRIS, turn=-60, flip=True, flat=.45, behind=.0, version="light")
    limb(m, at((.85, .75, .3), (2.0, 1.45, .34)), (.035, .035), VERDIGRIS, 6)
    moulded(m, box(.42, -.55, 1.2, .55), [(0, -.9), (0, .34)], STONE)                                                       # himself
    LT.word(m, Frame((1.2, 0, 0), (1, 0, 0)), "cinzel", "DE GRASSE. 1722-1788", 0, .13, .085, 0, .006, PD.GRANITE, fit=1.0)
    moulded(m, box(.48, -.48, 1.12, .48), [(0, .34), (0, .42)], VERDIGRIS)
    figures.put(m, FRONT, "coat_wig", 0, .42, .8, 2.0, VERDIGRIS)
    return box(-.52, -W - .12, 1.2, W + .12)


def fusilles_cascade(m, plans):
    """In memory of the 35 young men shot there on 16 August 1944: a round pillar with their names between crosses of Lorraine, in the wood behind the great cascade."""
    r = .92
    m.lathe((0, 0, 0), [(3.1, -.5), (3.1, .06), (2.2, .24), (1.35, .4), (r + .1, .46), (r + .1, .56), (r, .6), (r, 2.95), (r - .06, 3.02), (0, 3.12)], 40, TRAVERTINE)
    for k in range(4):
        F = turned(k * 90, (r * .985 * math.cos(k * math.pi / 2), r * .985 * math.sin(k * math.pi / 2)))
        m.relief(F, shapely.union_all([box(-.07, .95, .07, 2.75), box(-.2, 2.35, .2, 2.48), box(-.32, 1.98, .32, 2.12)]), -.1, .09, TRAVERTINE)
        G = turned(45 + k * 90, (r * math.cos(math.pi / 4 + k * math.pi / 2), r * math.sin(math.pi / 4 + k * math.pi / 2)))
        rng = np.random.default_rng(k)
        for j in range(17):                                                                                                 # the names, too small to read
            w = .12 + .09 * rng.random()
            m.relief(G, box(-.24, 1.05 + j * .095, -.24 + 2 * w, 1.09 + j * .095), -.05, .006, PD.GRANITE, sides=False)
    ring = [(5.0 * math.cos(t), 5.0 * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 37)]
    PD.fence(m, ring, .85, .16, finish=PD.CAST, tips=False, posts=3)
    for e in (-1, 1):                                                                                                       # bowls with flowers beside it
        m.lathe((1.5, e * 8.2, 0), [(.28, -.2), (.28, .12), (.2, .2), (.5, .35), (.72, .62), (.76, .72), (.68, .72), (.6, .66), (0, .66)], 20, CONCRETE)
        for t in np.arange(14) * 2.4:
            q = .55 * math.sqrt((t / 2.4 + .5) / 14)
            PD.ellipsoid(m, (1.5 + q * math.cos(t), e * 8.2 + q * math.sin(t), .78), (.12, .12, .1), (VINE, SCARLET, MARBLE)[int(t / 2.4) % 3], 6)
    return shapely.union_all([circle(5.05, 36), *(circle(.76, 12, (1.5, e * 8.2)) for e in (-1, 1))])


# --- Where they stand --------------------------------------------------------------------------------------------------------------

def local(name, x, y):
    X, Y, angle = PLACES[name][:3]
    a = math.radians(angle)
    return np.array([(x - X) * math.cos(a) + (y - Y) * math.sin(a), -(x - X) * math.sin(a) + (y - Y) * math.cos(a)])


PLACES = {          # x, y (Lambert 93), the way it looks (degrees from the east), the ground (m above the sea)
    "louis14": (651668.4, 6863059.0, 187, 38.1), "henri": (651646.2, 6862102.0, -29, 38.8), "louis13": (653446.7, 6861919.3, -102.7, 36.1), "jeanne": (651007.6, 6862856.3, -107, 33.9),
    "charlemagne": (652169.5, 6861655.0, -155, 35.4), "foch": (647713.7, 6862773.4, -38, 60.75), "marcel": (652462.5, 6861932.4, -114, 34.25), "joffre": (648840.9, 6861654.7, 135, 36.25),
    "albert": (649987.6, 6862947.2, -5, 33.05), "washington": (648200.4, 6862976.8, 8, 47.8), "bolivar": (649689.3, 6862937.2, 0, 34.2), "jeanne_augustin": (650084.3, 6864151.9, -78, 34.0),
    "fayette_louvre": (651203.4, 6862561.6, 159.5, 33.94),
    "france": (647747.2, 6861984.0, 32, 35.5),
    "ney": (651290.6, 6860203.6, -90, 56.6), "balzac": (650789.0, 6860462.0, -100, 52.2), "diderot": (651160.0, 6861694.3, -65, 35.8), "montaigne": (651868.5, 6861297.5, -100, 41.3),
    "beaumarchais": (653560.9, 6861688.3, -95, 35.2), "balzac_friedland": (648809.0, 6864077.0, -60, 49.0), "fayolle": (649595.4, 6861729.0, -98, 39.3), "mangin": (649557.5, 6861370.4, -90, 37.2),
    "garibaldi": (648770.4, 6861155.0, -45, 36.5), "franklin": (647646.8, 6862646.6, 159, 63.0), "jeanne_marcel": (652807.1, 6860000.3, 90, 39.7), "berlioz": (650857.9, 6865006.6, -135, 59.3),
    "rochambeau": (648406.5, 6863148.7, -90, 45.8), "sarah": (649463.5, 6864896.3, 57, 45.8),
    "clemenceau": (649702.2, 6863200.6, 60, 33.2), "danton": (651506.7, 6861560.8, 62, 35.3), "comte": (651719.6, 6861171.4, 155, 45.7), "dumas": (649362.4, 6865000.0, -123, 44.75),
    "dumas_fils": (649493.0, 6864907.2, -123, 46.35), "gallieni": (649499.4, 6861738.2, -113, 39.3), "leclerc": (650437.0, 6858103.0, -98, 71.8), "pasteur": (649483.1, 6861024.1, -88, 36.55),
    "alphand": (647917.0, 6863979.0, -84, 53.4), "genevieve": (652694.9, 6861328.9, -27, 34.6), "athena": (656538.2, 6859608.6, 180, 44.8), "zouave": (648794.95, 6862865.6, 3.1, 30.6),
    "garnier": (651321.0, 6860225.8, -100, 56.55), "pinel": (653225.0, 6860238.8, -60, 36.1), "mickiewicz": (649008.8, 6862924.2, 95, 32.8), "barye": (653011.0, 6861304.8, 118, 35.5),
    "serpollet": (647787.9, 6864452.3, -20, 40.4), "fayette_washington": (648139.9, 6863375.7, -45, 61.05), "steinlen": (651418.0, 6865699.0, 180, 92.4), "writers": (649250.0, 6864600.0, 0, 45.0),
    "fellah": (650187.6, 6861172.4, 125, 37.0), "vauban": (649415.2, 6862209.35, 25.5, 34.95), "grasse": (647739.8, 6862457.75, 51.3, 48.75), "fusilles_cascade": (644560.0, 6862667.3, 150, 39.7),
}
PLACES = {k: (*v, ()) for k, v in PLACES.items()}


def build(name, homes, survey, part=0):
    make = globals().get(name) or (lambda m, plans: _rider(m, name) if name in RIDERS else _standing(m, name))
    return PA.placed(PLACES[name], make, homes, survey, part)
