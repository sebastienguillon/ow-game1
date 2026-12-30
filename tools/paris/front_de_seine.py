"""The Front de Seine for bake.py: the towers by Raymond Lopez and Henry Pottier's plan of 1967 to 1979 that stand on a slab seven metres above the streets, and François Stahly's chimney among them.
Ground plans come from the register, heights from the laser scan. The fronts follow a view from the Eiffel Tower of 1981, one of 2005, and pictures taken from the streets around (`street.py`); where a tower has been clad anew since (289 and
Beaugrenelle), the two older ones count. The towers of Mars, Évasion 2000 and Panorama and the long blocks are in `tower_blocks.py`.

The register has two of them (241923044 and 241923046) as light buildings, which the map leaves out, and `west.LATER` names the first one: until these models came nothing stood in their places.
Nearly all stand on a waist or a dark base set back below the first floor (`lifted`, `TB.waisted`). The Tour Cristal is of 1990 (`later_cristal`): the slab goes on in its place, which is a guess.
Not known: what the hotel's name looked like in 1984 (none is to be seen on the side towards the Eiffel Tower in 1981), and what stood on the blue panel of Beaugrenelle.
Local coordinates: u to the north-east, along the river, v to the north-west, towards it. z from the streets."""
import numpy as np
import shapely
from shapely.geometry import Point, Polygon, box

import high_rises as HR
import mansions as HM
import tower_blocks as TB
from churches import between
from fronts import CREAM
from high_rises import Board, grid, plate, under
from louvre import CLAY, PAINT
from monuments import SCARLET
from metro_roofs import LAVA
from monuments_north_east import RUBBLE
from monuments_south import AZURE, CONCRETE
from monuments_west import shell
from notre_dame import DARK, GLASS, UP, orient
from palaces import FLAT
from tower_blocks import FLATS, axis_of, boxes, raised, waisted
from towers import ALUMINIUM, BROWN, SMOKE

USES = (TB,)
arr = lambda *q: np.array(q, float)
FOOT = dict(FLATS, wall=CONCRETE, glass=GLASS, storey=5.8, pitch=3.0, y=.15, high=4.2, holes=((0, 2.7),), deep=.3, bars=1, sash=BROWN, shade=0, ground=6.8, foot=("wall",), head=.1, crown=None, below=5.0)      # the hall on the slab
blind = lambda finish, **k: dict(FLATS, wall=finish, least=999, **k)


def by(rest, NE=None, NW=None, SW=None, SE=None):
    """A dress by the side a wall looks to."""
    ways = [(q, n) for q, n in ((NE, (1, 0)), (NW, (0, 1)), (SW, (-1, 0)), (SE, (0, -1))) if q is not None]
    return lambda p, n, l: next((q for q, w in ways if n @ np.array(w) > .75), rest)


def lifted(m, g, low, top, style, inset=2.6, soffit=CONCRETE, foot=FOOT, roof=True):
    """A tower whose first floor begins at `low`, over a base that is set back."""
    g = orient(g, 1.0)
    at = lambda s: [(w, at(q)) for w, q in s] if isinstance(s, list) else {"ground": low, **{k: v for k, v in s.items() if k != "ground"}}
    draw = TB.dress(m, lambda p, n, l: at(style(p, n, l) if callable(style) else style))
    c = np.array(g.exterior.coords)
    for a, b in zip(c[:-1], c[1:]):
        F, l = between(a, b)
        if l > .2:
            draw(a, b, low, top, F.n[:2])
    if roof:
        HR.LV.flat(m, g, top)
    under(m, g, low, soffit)
    if inset:
        core = max(shapely.get_parts(g.buffer(-inset, join_style="mitre")), key=lambda q: q.area)
        shell(m, [(core, low, None, lambda a, b, over, t, n: grid(m, a, b, over, t, foot))])


def walls_of(g):
    c = np.array(orient(g, 1.0).exterior.coords)
    for a, b in zip(c[:-1], c[1:]):
        F, l = between(a, b)
        if l > .2:
            yield F, l


# --- The north, by the Quai de Grenelle -------------------------------------------------------------------------------------------------------------------

def cream(m, g, top):
    """165280: a cage of cream concrete. Its columns of windows stand half a storey apart, with upright slits between them, and small arches run along the roof."""
    LOW, g = 13.4, g.minimum_rotated_rectangle
    one = dict(FLATS, pitch=2.72, holes=((0, 1.8),), y=.7, high=1.55, deep=.36, bars=1, sash=ALUMINIUM, frame=False, head=3.6, pier=(.24, .16, CREAM), slab=(.2, .16, CREAM), crown=None)
    half = dict(one, head=2.2)
    slit = dict(one, pitch=1.0, holes=((0, .62),), y=.4, high=2.1, deep=.6, bars=0, pier=(.1, .1, CREAM), shade=0)
    long_ = [(5.5, one), (1.0, slit), (5.5, half), (1.0, slit), (8.2, one), (1.0, slit), (None, half), (1.0, slit), (5.5, one)]
    end = [(4.6, one), (1.0, slit), (None, half), (1.0, slit), (4.6, one)]
    lifted(m, g, LOW, top, lambda p, n, l: long_ if l > 30 else end, soffit=CREAM)
    for F, l in walls_of(g):
        k = int(round(l / 2.72))
        x = (np.arange(k) - (k - 1) / 2) * l / k
        arches = shapely.union_all([Point(q, top + .35).buffer(1.02, quad_segs=3).intersection(box(q - 2, top + .35, q + 2, top + 3)) for q in x])
        m.relief(F, box(-l / 2, top, l / 2, top + 2.1).difference(arches), -.35, 0, CREAM, back=True)
    boxes(m, g, top)


def toothed(m, g, top):
    """165289 as it was before its white skin: brownish concrete that goes in and out like the teeth of a saw, with dark red panels on their short sides."""
    LOW, U, V, N, D = 12.6, 10.3, 18.0, 5, 1.5
    step = 2 * V / N
    line = [q for i in range(N) for q in ((U + .3, -V + i * step), (U + .3 - D, -V + (i + .7) * step))]
    z = 2 * U / 5
    end = [q for i in range(5) for q in ((U - i * z, V + .1), (U - (i + .5) * z, V - .9))]
    half = line + end[1:]
    plan = Polygon(half + [(-u, -v) for u, v in half]).buffer(0)
    net = dict(FLATS, wall=CONCRETE, pitch=1.7, holes=((0, 1.3),), y=.95, high=1.45, deep=.1, bars=1, sash=ALUMINIUM, pier=(.09, .12, CREAM), slab=(.08, .06, CREAM), head=2.0, crown=(.7, .05, CONCRETE), least=1.0, shade=.4)
    red = dict(net, wall=CLAY, pitch=1.1, holes=((0, .6),), pier=(.09, .12, CREAM))
    lifted(m, plan, LOW, top, lambda p, n, l: net if l > 3.5 or abs(p[1]) > V - 1.2 else red)
    boxes(m, plan, top)


def ribbed(m, g, top):
    """165290: sand-coloured ribs from top to bottom, and two broad blind strips on every side."""
    ribs = dict(FLATS, wall=RUBBLE, pitch=1.32, holes=((0, .98),), y=.8, high=1.75, deep=.16, bars=0, glass=SMOKE, pier=(.24, .34, RUBBLE), head=1.6, crown=(.9, .34, RUBBLE), shade=.3)
    bare = blind(RUBBLE, crown=(.9, .34, RUBBLE), head=1.6)
    way = lambda a, b: [(a, ribs), (b, bare), (None, ribs), (b, bare), (a, ribs)]
    g = g.minimum_rotated_rectangle
    lifted(m, g, 12.0, top, lambda p, n, l: way(4.0, 2.7) if l > 30 else way(2.7, 2.4), soffit=RUBBLE)
    boxes(m, g, top)


# --- The middle --------------------------------------------------------------------------------------------------------------------------------------------

def striped(m, g, top):
    """165292: white ribs with dark strips of windows between them, a dark cleft up the middle of the long sides, and a lower part at both ends."""
    strip = dict(FLATS, wall=PAINT, pitch=2.05, holes=((0, 1.25),), y=.95, high=1.5, deep=.16, bars=0, glass=SMOKE, apron=(1.3, SMOKE), pier=(.72, .34, PAINT), head=2.4, crown=(1.0, .34, PAINT), shade=.2)
    cleft = dict(FLATS, wall=ALUMINIUM, pitch=1.6, holes=((0, 1.2),), deep=.3, bars=0, head=2.4, crown=(1.0, 0, ALUMINIUM))
    long_ = [(None, strip), (3.2, cleft), (None, strip)]
    u0, v0, u1, v1 = g.bounds
    main = orient(g.intersection(box(u0, -17.4 + (v0 + v1) / 2, u1, 17.4 + (v0 + v1) / 2)).minimum_rotated_rectangle, 1.0)
    for q in shapely.get_parts(g.difference(main.buffer(.05, join_style="mitre"))):
        if q.area > 15:
            lifted(m, q.minimum_rotated_rectangle.buffer(.05, join_style="mitre"), 12.0, top - 3.1, strip, inset=0, soffit=PAINT)
    lifted(m, main, 12.0, top, lambda p, n, l: long_ if l > 30 else strip, soffit=PAINT)
    boxes(m, main, top)


def hollow(m, g, top):
    """165937: white bands on hollow fronts, a blind white shaft before the middle of both long sides, all on a trunk of brown concrete with slanted ribs."""
    LOW, g = 16.4, g.simplify(.35)
    rows = dict(FLATS, wall=PAINT, pitch=2.35, holes=((0, 2.0),), y=1.0, high=1.35, deep=.22, bars=1, sash=ALUMINIUM, head=1.3, crown=(.8, 0, PAINT), least=1.9, shade=.45, shades=PAINT)
    lifted(m, g, LOW, top, rows, inset=0, soffit=PAINT)
    trunk(m, g, 8.4, LOW, 5.2, RUBBLE)
    mid = np.array(g.centroid.coords[0])
    for way in (-1, 1):
        q = box(-2.3, 7.6, 2.3, 12.2) if way > 0 else box(-2.3, -12.2, 2.3, -7.6)
        q = shapely.affinity.translate(q, *mid)
        lifted(m, orient(q, 1.0), LOW - 3.0, top + 1.6, blind(PAINT, crown=None), inset=0, soffit=PAINT)
    boxes(m, g, top)


def trunk(m, g, y0, y1, inset, finish, step=4.4):
    """The waist under a tower, with ribs that lean out to its edge."""
    waisted(g, y0, y1, inset, m, finish, foot=RUBBLE if finish == RUBBLE else CONCRETE)
    c, mid = np.array(g.exterior.coords), np.array(g.centroid.coords[0])
    a = axis_of(g)
    t = np.array([-a[1], a[0]])
    size = np.ptp(c @ np.stack([a, t]).T, axis=0)
    n = int((size[0] - 2 * inset) / step)
    for i in range(n):
        for e in (-1, 1):
            p = mid + a * (i - (n - 1) / 2) * step
            p, q = (*(p + t * e * (size[1] / 2 - inset - .5)), y0 - 2.6), (*(p + t * e * (size[1] / 2 - 1.3)), y1)
            HR.pole(m, p, q, .5, finish, 4)


def pale(m, g, top):
    """165952: broad piers of sand-coloured concrete at the corners, two strips of pale windows between them at the ends, and a white net along the sides."""
    g = g.minimum_rotated_rectangle
    bare = blind(RUBBLE, crown=(1.0, 0, RUBBLE))
    strip = dict(FLATS, wall=PAINT, pitch=2.3, holes=((0, 2.0),), y=1.0, high=1.35, deep=.3, bars=1, head=2.6, crown=(1.0, 0, RUBBLE), shade=.6, shades=PAINT, edge=.1)
    net = dict(FLATS, wall=PAINT, pitch=2.55, holes=((0, 2.1),), y=.9, high=1.45, deep=.15, bars=1, sash=ALUMINIUM, apron=(.8, (PAINT, ALUMINIUM)), pier=(.3, .22, PAINT, 2), head=2.6, crown=(1.0, 0, RUBBLE))
    lifted(m, g, 13.0, top, lambda p, n, l: [(2.4, bare), (None, net), (2.4, bare)] if l > 28 else [(3.3, bare), (None, strip), (1.3, bare), (None, strip), (3.3, bare)], soffit=RUBBLE)
    boxes(m, g, top)


# --- The south ---------------------------------------------------------------------------------------------------------------------------------------------

def banded(m, g, top):
    """241923044: brown bands and rows of windows that bend inwards, pale fins at both ends, on slanted pillars of concrete."""
    LOW, g = 15.6, g.buffer(-.8, join_style="mitre").buffer(.8, join_style="mitre").simplify(.35)
    rows = dict(FLATS, wall=RUBBLE, pitch=2.9, holes=((0, 2.82),), y=1.2, high=1.5, deep=.35, bars=2, head=2.6, crown=(.5, 0, RUBBLE), least=1.0, shade=.55, shades=PAINT, slab=(.14, .12, RUBBLE))
    lifted(m, g, LOW, top, rows, inset=0, soffit=RUBBLE)
    trunk(m, g, 7.6, LOW, 5.4, CONCRETE, step=5.4)
    a = axis_of(g)
    c = np.array(g.exterior.coords)
    mid = np.array(g.centroid.coords[0])
    for F, l in walls_of(g):
        if abs(F.n[:2] @ a) > .8:
            v = (F.o[:2] - mid) @ np.array([-a[1], a[0]])
            for x in (-l / 2 + .45, l / 2 - .45):
                if abs(v + x * F.r[:2] @ np.array([-a[1], a[0]])) < 9:                 # not at the corners of the tower
                    m.block(F, x - .4, x + .4, LOW - .3, top + .4, -.3, .55, CONCRETE)
    boxes(m, g, top)


def chequered(m, g, top):
    """241923248: a frame of grey concrete without windows, and in it upright white panels and dark windows side by side, never the same in two storeys."""
    g = g.minimum_rotated_rectangle
    bare = blind(CONCRETE, crown=(.6, 0, CONCRETE), head=4.0)
    field = dict(FLATS, storey=3.2, wall=CONCRETE, pitch=1.22, holes=((0, 1.12),), y=.1, high=2.98, deep=.14, bars=0, glass=SMOKE, panel=(.5, PAINT), panel_at=.02, head=4.0, crown=(.6, 0, CONCRETE), shade=.2, slab=(.12, .06, PAINT))
    lifted(m, g, 13.0, top - 3.0, lambda p, n, l: [(4.4, bare), (None, field), (4.4, bare)] if l > 30 else [(3.6, bare), (None, field), (4.4, bare)], soffit=CONCRETE)
    shell(m, [(g.buffer(-3.4, join_style="mitre"), top, FLAT, lambda a, b, over, t, n: grid(m, a, b, top - 3.2, t, blind(CONCRETE, crown=(.4, 0, None))))])
    boxes(m, g.buffer(-4), top)


def arched(m, g, top):
    """241923046: every window in a deep niche of beige concrete with a pointed head, all alike on all four sides."""
    g, LOW = g.minimum_rotated_rectangle, 12.6
    HEAD, ST = 1.5, 2.83
    niche = dict(FLATS, storey=ST, wall=RUBBLE, pitch=2.76, holes=((0, 2.06),), y=.42, high=2.02, deep=.62, bars=1, sash=ALUMINIUM, head=HEAD, crown=(.7, .3, RUBBLE), slab=(.16, .32, RUBBLE), pier=(.3, .2, RUBBLE), shade=.4)
    lifted(m, g, LOW, top, niche, soffit=RUBBLE)
    for F, l in walls_of(g):
        n, k = int(round(l / 2.76)), int(round((top - HEAD - LOW) / ST))
        X, Y = (q.ravel() for q in np.meshgrid((np.arange(n) - (n - 1) / 2) * l / n, LOW + np.arange(k) * (top - HEAD - LOW) / k + .42))
        for s in (-1, 1):                                                              # the two halves of the pointed head
            q = np.stack([np.stack([X + s * x, Y + y], axis=1) for x, y in (((1.03, 1.3), (1.03, 2.02), (.12, 2.02)) if s > 0 else ((1.03, 1.3), (.12, 2.02), (1.03, 2.02)))], axis=1)
            m.add(F.at(q, np.zeros(q.shape[:2]) - .02), np.tile(F.n, (len(q), 1)), RUBBLE)
        Board(m, F).bar(X - 1.0, X + 1.0, Y + .52, Y + .6, -.3, -.22, PAINT, ends=False)
    boxes(m, g, top)


# --- Three with a name --------------------------------------------------------------------------------------------------------------------------------------

def totem(m, g, top):
    """The Tour Totem, Andrault and Parat 1979: around a shaft of raw concrete hang boxes of dark glass, each three storeys high, with folded fronts and a gap between them where the arms that carry them come out."""
    FIRST, N = 15.0, 8
    STEP = (top - FIRST) / N
    GAP = 1.15
    glass = dict(FLATS, storey=(STEP - GAP) / 3, pitch=1.4, y=.06, high=(STEP - GAP) / 3 - .1, holes=((0, 1.3),), deep=.03, wall=BROWN, glass=GLASS, bars=0, frame=False, slab=(.1, .05, ALUMINIUM), pier=(.08, .1, ALUMINIUM), shade=.08, head=.06, crown=None, least=.9)
    core = Polygon([(-12.0, -10.2), (-4.4, -10.2), (-4.4, -8.4), (4.4, -8.4), (4.4, -10.2), (12.0, -10.2), (12.0, 10.2), (4.4, 10.2), (4.4, 8.4), (-4.4, 8.4), (-4.4, 10.2), (-12.0, 10.2)])
    shell(m, [(core, top + .8, FLAT, lambda a, b, over, t, n: grid(m, a, b, over, t, blind(CONCRETE, crown=None)))])
    corner = [(4.6, 9.8), (12.4, 9.8), (13.2, 9.0), (15.6, 12.2), (13.0, 14.8), (11.2, 13.4), (8.6, 15.6), (6.2, 13.6), (4.6, 13.6)]
    tip = [(11.8, -3.9), (14.9, -4.2), (21.0, 1.9), (15.0, 8.2), (11.8, 5.6)]
    clusters = [([(u * i, v * j) for u, v in corner], 0.0, (i * .55, j)) for i in (-1, 1) for j in (-1, 1)] + [([(u * i, v) for u, v in tip], STEP * .36, (i, 0)) for i in (-1, 1)]
    for ring, shift, way in clusters:
        q = orient(Polygon(ring), 1.0)
        way = np.array(way, float) / np.hypot(*way)
        for i in range(N + (shift > 0)):
            y0, y1 = FIRST + i * STEP - (STEP - shift if shift else 0), FIRST + (i + 1) * STEP - GAP - (STEP - shift if shift else 0)
            y0, y1 = max(y0, FIRST), min(y1, top - .2)
            if y1 - y0 < 2.5:
                continue
            raised(m, q, y0, y1, dict(glass, ground=y0, storey=(y1 - y0) / max(round((y1 - y0) / glass["storey"]), 1)), soffit=DARK)
            F = HR.Frame((*q.centroid.coords[0], 0), (*way, 0))
            for x in (-2.6, 2.6):                                                       # the arms, thick at the shaft
                W = HR.Frame(F.at([x, 0], 0), F.r)
                s = 1 if np.dot(W.r, F.n) > 0 else -1
                m.relief(W, Polygon([(-3.6 * s, y0 - 1.9), (3.0 * s, y0 - .45), (3.0 * s, y0), (-3.6 * s, y0)]), -.3, .3, CONCRETE, back=True)
    for j in (-1, 1):                                                                  # the balconies in the cleft of the long sides
        for i in range(N):
            y = FIRST + (i + .62) * STEP
            q = box(-4.3, 8.4, 4.3, 12.0) if j > 0 else box(-4.3, -12.0, 4.3, -8.4)
            plate(m, q, y - .3, y, CONCRETE)
            plate(m, q.difference(box(-4.15, -11.85, 4.15, 11.85)), y, y + 1.1, PAINT)
        plate(m, box(-4.4, 11.0, 4.4, 11.8) if j > 0 else box(-4.4, -11.8, 4.4, -11.0), top + .2, top + 1.0, CONCRETE)
    for i in (-1, 1):
        for j in (-1, 1):                                                              # the legs
            m.lathe((i * 9.0, j * 11.6, 0), [(1.25, -4.0), (1.25, FIRST - 1.5)], 10, CONCRETE)
    shell(m, [(box(-4.6, -6.2, 4.6, 6.2), top + 3.2, FLAT, lambda a, b, over, t, n: grid(m, a, b, over, t, blind(CONCRETE, crown=None)))])
    return shapely.union_all([core, *(Polygon(r) for r, *_ in clusters)])


def nikko(m, g, top):
    """The Hôtel Nikko, Penven and Le Bail 1976: 1,068 windows, each at the bottom of a red funnel with round corners in a net of pale concrete."""
    LOW, HEAD, EDGE, DEEP = 13.6, 3.2, .75, .5
    g = orient(g.simplify(.6), 1.0)
    n = int(round((top - HEAD - LOW) / 2.86))
    h = (top - HEAD - LOW) / n

    def ring(w, t, r):
        """Twelve points of a rectangle with round corners, from the lower right one on."""
        a = np.radians([-90, -45, 0, 0, 45, 90, 90, 135, 180, 180, 225, 270])
        c = np.repeat([(1, -1), (1, 1), (-1, 1), (-1, -1)], 3, axis=0) * [w / 2 - r, t / 2 - r]
        return c + np.stack([np.cos(a), np.sin(a)], axis=1) * r
    for F, l in walls_of(g):
        B = Board(m, F)
        x = l / 2 + .005
        k = int(round((l - 2 * EDGE) / 3.62))
        if k < 1:
            B.flat(-x, x, LOW, top, 0, CLAY)
            continue
        p = (l - 2 * EDGE) / k
        out, in_ = ring(p - .34, h - .3, .62), ring(1.75, 1.16, .26)
        X, Y = (q.ravel() for q in np.meshgrid((np.arange(k) - (k - 1) / 2) * p, LOW + (np.arange(n) + .5) * h))
        C = np.stack([X, Y], axis=1)[:, None]
        put = lambda q, z: F.at(C + q[None], np.full((len(X), len(q)), z))
        o, i = put(out, 0.0), put(in_, -DEEP)
        for a in range(12):                                                            # the funnel
            b = (a + 1) % 12
            q = np.stack([o[:, a], o[:, b], i[:, b], i[:, a]], axis=1)
            e = out[b] - out[a]
            side = (F.r * -e[1] + UP * e[0]) * 1.0
            side = side / max(np.linalg.norm(side), 1e-9) * .8 + F.n * .6
            m.quads(q, np.tile(side, (len(q), 1)), CLAY if side @ UP > .4 else SCARLET)
        t = np.stack([np.stack([i[:, 0], i[:, a], i[:, a + 1]], axis=1) for a in range(1, 11)], axis=1).reshape(-1, 3, 3)
        m.add(t, np.tile(F.n, (len(t), 1)), SMOKE)
        for a, s in enumerate(((1, -1), (1, 1), (-1, 1), (-1, -1))):                      # the net: what is left between the corners
            corner = np.array(s) * [(p - .34) / 2, (h - .3) / 2]
            for b in range(2):
                q = np.stack([put(corner[None], 0.0)[:, 0], o[:, a * 3 + b + 1], o[:, a * 3 + b]], axis=1)
                m.add(q, np.tile(F.n, (len(q), 1)), CREAM)
        for y in LOW + np.arange(n + 1) * h:
            B.flat(-x + EDGE, x - EDGE, y - .15, y + .15, 0, CREAM)
        for c in (np.arange(k + 1) - k / 2) * p:
            B.flat(max(c - .17, -x + EDGE), min(c + .17, x - EDGE), LOW + .15, top - HEAD - .15, 0, CREAM)
        B.flat(np.array([-x, x - EDGE]), np.array([-x + EDGE, x]), LOW - .15, top - HEAD + .15, 0, CLAY)
        B.flat(-x, x, top - HEAD + .15, top - .5, 0, CLAY)
        m.strip(F, -x, x, [(0, top - .5), (.12, top - .5), (.12, top + .7), (-.3, top + .7), (-.3, top)], CREAM)
    HR.LV.flat(m, g, top)
    under(m, g, LOW - .15, CONCRETE)
    core = g.buffer(-2.8, join_style="mitre")
    shell(m, [(core, LOW - .15, None, lambda a, b, over, t, n: grid(m, a, b, over, t, FOOT))])
    boxes(m, g, top)


def beaugrenelle(m, g, top):
    """The Tour Beaugrenelle, 1979: slabs of different heights around a shaft. Two sides have balconies, the others hardly more than a double row of small windows. On top the blue panel and the orange ball of the view of 1981."""
    BASE = 9.5
    bay = dict(FLATS, wall=CREAM, pitch=5.4, holes=((0, 4.9),), y=.05, high=2.3, deep=1.05, bars=3, ground=BASE, head=1.0, crown=(1.0, 0, None), balcony=(1.0, .3, PAINT, .985), pier=(.24, 1.1, CREAM), shade=.2, least=2.4)
    pills = dict(FLATS, wall=CREAM, pitch=7.4, holes=((-.8, .85), (.8, .85)), y=1.1, high=.95, deep=.14, bars=0, ground=BASE, head=1.4, crown=(1.0, 0, None), shade=.1, least=5.0)
    parts = [(box(-12.6, -12.4, 4.6, 6.0), 93.7), (box(-9.3, 6.0, 4.6, 12.4), 88.7), (box(4.6, -1.6, 13.2, 9.6), 88.7), (box(4.6, -9.7, 13.2, -1.6), 77.5), (box(-14.4, 2.9, -9.3, 11.9).difference(box(-12.6, -12.4, 4.6, 6.0)), 77.5)]
    dress = by(pills, NW=bay)

    def style(p, n, l):
        if n[1] < -.75:                                                                # to the south-east: balconies on one half of the shaft, the other half is blind
            return [(None, dict(bay, head=6.4)), (6.0, dict(pills, pitch=5.0))] if l > 12 else bay
        return dress(p, n, l)
    shell(m, [(q, t, FLAT, TB.dress(m, style)) for q, t in parts])
    # A slot in every parapet, twice in each bay.
    for F, l in walls_of(shapely.union_all([q for q, _ in parts])):
        if abs(F.n[1]) > .75:
            at = F.at([0, 0], 0)[:2] - F.n[:2] * 1.0
            t = next((t for q, t in parts if q.buffer(.05).contains(Point(*at))), 0)
            south = F.n[1] < -.75 and l > 12
            head, w = (6.4, l - 6.0) if south else (1.0, l)
            k, c = int(round((t - head - BASE) / 2.83)), max(int(round(w / 5.4)), 1)
            if t:
                y = BASE + np.arange(k) * (t - head - BASE) / k
                X, Y = (q.ravel() for q in np.meshgrid(((np.arange(2 * c) - c + .5) * w / c / 2) - (l - w) / 2, y))
                Board(m, F).flat(X - .85, X + .85, Y + .42, Y + .64, .312, DARK)
    shaft = Board(m, HR.Frame((4.6, 0, 0), (1, 0, 0)))
    shaft.bar(-7.6, 1.6, 87.9, 95.2, 0, .35, AZURE)                                       # the panel, towards the Eiffel Tower
    HR.pole(m, (9.4, 5.7, 88.7), (9.4, 5.7, 90.4), .5, CREAM, 8)
    a = np.linspace(-np.pi / 2, np.pi / 2, 13)
    m.lathe((9.4, 5.7, 92.4), np.stack([np.cos(a) * 2.3, np.sin(a) * 2.3], axis=1), 20, LAVA)
    boxes(m, parts[0][0], 93.7)
    return shapely.union_all([q for q, _ in parts])


def chimney(m, plans, site):
    """François Stahly's chimney of the heating plant: 130 m of white concrete with round edges, a little narrower at the top, where tall slots let the smoke out."""
    TOP, SLOT, N = 130.0, 119.0, 24
    t = np.arange(N) * 2 * np.pi / N
    s = lambda q, k: np.sign(q) * np.abs(q) ** k
    line = np.stack([s(np.cos(t), .62) * 2.75, s(np.sin(t), .62) * 4.5], axis=1)                 # broad towards the Seine and the Eiffel Tower: v
    n = np.roll(line, -1, 0) - np.roll(line, 1, 0)
    n = np.stack([n[:, 1], -n[:, 0], np.zeros(N)], axis=1)
    n /= np.linalg.norm(n, axis=1)[:, None]
    wide = lambda y: 1 - .12 * np.clip(y / TOP, 0, 1)
    at = lambda y, f=1.0: np.column_stack([line * wide(y) * f, np.full(N, y)])

    def skin(y0, y1, f=1.0, finish=PAINT, which=slice(None), way=1):
        a, b = at(y0, f), at(y1, f)
        q = np.stack([a, np.roll(a, -1, 0), np.roll(b, -1, 0), b], axis=1)[which]
        k = np.stack([n, np.roll(n, -1, 0), np.roll(n, -1, 0), n], axis=1)[which]
        m.quads(q if way > 0 else q[:, ::-1], k * way, finish)
    for y0, y1 in ((-6.0, 30.0), (30.0, 75.0), (75.0, SLOT)):
        skin(y0, y1)
    for y in (SLOT, SLOT + 3.6, SLOT + 7.2, TOP - .7):                                     # rings between the tiers of slots
        skin(y, y + (.7 if y > TOP - 1 else .35))
    skin(SLOT, TOP - .4, .84, DARK)
    for i in range(N):                                                                  # and posts between the slots
        p = at(SLOT)[i]
        F = HR.Frame((*p[:2], 0), n[i])
        m.block(F, -.17, .17, SLOT, TOP - .4, -.7, .0, PAINT)
    for y, way in ((TOP, 1), (SLOT + .36, 1)):
        q = Polygon(at(y)[:, :2])
        HR.LV.flat(m, q.difference(Polygon(at(y, .8)[:, :2])) if y == TOP else q, y, PAINT)
    HR.LV.flat(m, Polygon(at(TOP, .84)[:, :2]), TOP - .5, DARK)
    return Polygon(line)


# --- What stands where -------------------------------------------------------------------------------------------------------------------------------------
# name: (the middle in Lambert 93, the height of the streets, {house in the register: (height of its roof, how it is drawn)})
GROUPS = {
    "seine": (647459.8, 6861196.8, 31.9, {"165292": (94.6, striped), "165937": (94.6, hollow), "165952": (94.6, pale)}),
    "seine_north": (647524.8, 6861338.6, 31.9, {"165280": (94.7, cream), "165289": (94.4, toothed), "165290": (94.4, ribbed)}),
    "seine_south": (647221.1, 6861083.6, 31.9, {"241923044": (94.6, banded), "241923248": (94.7, chequered), "241923046": (94.6, arched)}),
    "tour_totem": (647444.3, 6861366.4, 31.9, {"165278": (97.6, totem)}),
    "hotel_nikko": (647436.9, 6861306.4, 31.9, {"165279": (94.8, nikko)}),
    "tour_beaugrenelle": (647395.9, 6861111.9, 31.9, {"165948": (93.7, beaugrenelle)}),
}
PLACES = {k: (x, y, 51.0, z, tuple(i.zfill(16) for i in t)) for k, (x, y, z, t) in GROUPS.items()}
PLACES["seine_chimney"] = (647612.0, 6861402.6, 51.0, 31.4, ())
PLACES["later_cristal"] = (647275.9, 6861177.9, 51.0, 31.0, ("0000000000165938",))


def group(name):
    def make(m, plans, site):
        out = []
        for k, (top, draw) in GROUPS[name][3].items():
            g = plans[k.zfill(16)]
            mid = np.array(g.minimum_rotated_rectangle.centroid.coords[0]) if len(GROUPS[name][3]) > 1 else np.zeros(2)
            start = len(m.p)
            q = draw(m, orient(shapely.affinity.translate(g, *-mid), 1.0), top)                 # each around its own middle
            for i in range(start, len(m.p)):
                m.p[i] = m.p[i] + arr(*mid, 0)
            out.append(g if q is None else shapely.union_all([shapely.affinity.translate(q, *mid), g]))
        return shapely.union_all(out)
    return make


def cristal(m, plans, site):
    """The end of the slab where the Tour Cristal has stood since 1990."""
    g = orient(plans["0000000000165938"].minimum_rotated_rectangle, 1.0)
    shell(m, [(g, 7.0, FLAT, lambda a, b, over, t, n: grid(m, a, b, over, t, blind(CONCRETE, crown=(1.0, .1, CONCRETE))))])
    return g


def build(name, homes, survey, part=0):
    return HM.sited(PLACES[name], chimney if name == "seine_chimney" else cristal if name == "later_cristal" else group(name), homes, survey, part)
