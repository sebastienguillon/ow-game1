"""High-rises, hotels and embassies of the 1960s and 1970s for bake.py: the Tour Albert, the Super-Italie, the Olympiades, the Orgues de Flandre, the Mercuriales, the Galaxie, the hotels, Dauphine, two embassies,
the dome of the Palais des Sports and the gate of the exhibition grounds.

Ground plans from the register, heights from the laser scan, storeys and bays counted in photos. Local coordinates (m): u to the east and v to the north for groups, otherwise u out of the front named in PLACES.
`grid` draws a front of equal windows with some 20 triangles each, `louvre.py`'s kind of front would take three times as many: a tower has 1,500 of them. The Sofitel at the Porte de Sèvres was torn down in 2013:
its outline is read from aerial photos of 2008, its front is invented.
"""
import numpy as np
import shapely
import shapely.affinity
from shapely.geometry import LineString, Point, Polygon, box

import fronts as FR
import lettering as LT
import louvre as LV
import mansions as HM
import monuments_west as MW
import palaces as PA
from churches import BLUE, between, rotate_plan
from fronts import CREAM, letters
from louvre import CLAY, PAINT
from mansions import whole_of
from churches_west import TRAVERTINE
from monuments import ROSE
from monuments_east import BRICK
from monuments_south import CONCRETE
from monuments_west import PANE, shell
from notre_dame import DARK, GLASS, IRON, LEAD, STONE, UP, Frame, orient
from palaces import FLAT
from towers import ALUMINIUM, BROWN, SMOKE

USES = (FR, HM, MW, LT)
arr = lambda *q: np.array(q, float)
CANVAS, VERDIGRIS, LANTERN = 27, 17, 41


class Board:
    """Many rectangles on one wall at once. x to the right of whoever looks at it, y up, z out."""

    def __init__(self, m, F):
        self.m, self.F = m, F

    def quads(self, x, y, z, n, finish):
        x, y, z = np.broadcast_arrays(*(np.asarray(q, float) for q in (x, y, z)))
        if not x.size:
            return
        x, y, z = (q.reshape(-1, 4) for q in (x, y, z))
        self.m.quads(self.F.at(np.stack([x, y], axis=2), z), np.tile(n, (len(x), 1)), finish)

    def flat(self, x0, x1, y0, y1, z, finish):
        x0, x1, y0, y1, z = np.broadcast_arrays(*(np.asarray(q, float) for q in (x0, x1, y0, y1, z)))
        self.quads(np.stack([x0, x1, x1, x0], axis=-1), np.stack([y0, y0, y1, y1], axis=-1), np.stack([z] * 4, axis=-1), self.F.n, finish)

    def side(self, x, y0, y1, z0, z1, way, finish):
        """Upright sides that look to the right (way 1) or to the left (-1)."""
        x, y0, y1, z0, z1 = np.broadcast_arrays(*(np.asarray(q, float) for q in (x, y0, y1, z0, z1)))
        a, b = (z0, z1) if way > 0 else (z1, z0)
        self.quads(np.stack([x] * 4, axis=-1), np.stack([y0, y1, y1, y0], axis=-1), np.stack([a, a, b, b], axis=-1), self.F.r * way, finish)

    def level(self, y, x0, x1, z0, z1, way, finish):
        """Level sides that look up (1) or down (-1)."""
        y, x0, x1, z0, z1 = np.broadcast_arrays(*(np.asarray(q, float) for q in (y, x0, x1, z0, z1)))
        a, b = (x0, x1) if way < 0 else (x1, x0)
        self.quads(np.stack([a, a, b, b], axis=-1), np.stack([y] * 4, axis=-1), np.stack([z0, z1, z1, z0], axis=-1), UP * way, finish)

    def bar(self, x0, x1, y0, y1, z0, z1, finish, ends=True, caps=True):
        self.flat(x0, x1, y0, y1, z1, finish)
        if ends:
            self.side(x1, y0, y1, z0, z1, 1, finish)
            self.side(x0, y0, y1, z0, z1, -1, finish)
        if caps:
            self.level(y1, x0, x1, z0, z1, 1, finish)
            self.level(y0, x0, x1, z0, z1, -1, finish)


def luck(F, *q):
    """A number between 0 and 1 for each window, always the same for the same place."""
    h = np.zeros(np.broadcast_shapes(*(np.shape(k) for k in q)))
    for k, s in zip(q, (12.9898, 78.233, 37.719, 4.581)):
        h = h + np.round(np.asarray(k, float), 1) * s
    h = np.sin(h + round(float(F.o[0]), 1) * 3.17 + round(float(F.o[1]), 1) * 7.71) * 43758.5453
    return h - np.floor(h)


def grid(m, a, b, over, top, s):
    """A wall of equal storeys. s: storey, pitch, y and high of the windows, holes ((middle, width) within a bay), deep, wall, glass, sash and bars, ground (height below the first storey) and how that looks (foot),
    head (wall above the last storey), panel (share, finish): bays closed by a panel; apron (height, finish) below each window; slab (high, out, finish) at every floor; pier (wide, out, finish, every) between the bays;
    balcony (high, out, finish, share); shade: how many windows have a blind drawn; edge: how much stays blind at both ends; least: a shorter wall has no windows; crown (high, out, finish)."""
    F, l = between(a, b)
    B, x = Board(m, F), l / 2 + .005
    wall, glass = s.get("wall", PAINT), s.get("glass", SMOKE)
    ground, head, low = s.get("ground", 0.0), s.get("head", .5), -s.get("below", 1.5)
    k = max(int(round((top - head - ground) / s.get("storey", 3.0))), 1)
    h = (top - head - ground) / k
    floors = ground + np.arange(k) * h
    if over is not None:
        floors = floors[floors > over - h * .55]
        start = over
    else:
        start = ground if ground else low
    if crown := s.get("crown", (.7, .0, None)):
        high, out, finish = crown
        m.strip(F, -x - out, x + out, [(0, top - .02), (out, top), (out, top + high), (-.3, top + high), (-.3, top)], wall if finish is None else finish, ends=out > 0)
    if over is None and ground:
        foot(m, B, x, low, ground, s)
    edge = s.get("edge", 0.0)
    n = int(round((l - 2 * edge) / s.get("pitch", 3.0)))
    if n < 1 or l < s.get("least", 1.6) or not len(floors):
        B.flat(-x, x, start, top, 0, wall)
        return F, l
    p = (l - 2 * edge) / n
    mid = -l / 2 + edge + (np.arange(n) + .5) * p
    y0, high = s.get("y", .9), s.get("high", 1.6)
    high = min(high, h - y0 - .02)
    holes = sorted(s.get("holes", ((0, p * .8),)))
    hx = np.concatenate([mid + (c if len(holes) > 1 else 0) for c, _ in holes])
    hw = np.concatenate([np.full(n, min(w, p * .98)) for _, w in holes])
    o = np.argsort(hx)
    hx, hw = hx[o], hw[o]
    # The wall: a band from the head of one row to the sill of the next, and the piers between the windows.
    lo = np.concatenate([[start], floors + y0 + high])
    hi = np.concatenate([floors + y0, [top]])
    B.flat(-x, x, lo, hi, 0, wall)
    x0, x1 = np.concatenate([[-x], hx + hw / 2]), np.concatenate([hx - hw / 2, [x]])
    ok = x1 - x0 > .005
    Y = floors[:, None] + y0
    B.flat(x0[ok][None], x1[ok][None], Y, Y + high, 0, wall)
    X, W, Y = (np.broadcast_to(q, (len(floors), len(hx))).ravel() for q in (hx[None], hw[None], Y))
    deep = s.get("deep", .22)
    shut = np.zeros(len(X), bool)
    if "panel" in s:
        share, finish = s["panel"]
        shut = share(X, Y) if callable(share) else luck(F, X, Y, 3) < share
        finish = finish if isinstance(finish, (tuple, list)) else (finish,)
        kind = (luck(F, X, Y, 7) * len(finish)).astype(int)
        for i, f in enumerate(finish):
            q = shut & (kind == i)
            B.flat(X[q] - W[q] / 2, X[q] + W[q] / 2, Y[q], Y[q] + high, s.get("panel_at", .03), f)
    X, W, Y = X[~shut], W[~shut], Y[~shut]
    L, R = X - W / 2, X + W / 2
    if deep:
        side = s.get("reveal", wall)
        B.side(L, Y, Y + high, -deep, 0, 1, side)
        B.side(R, Y, Y + high, -deep, 0, -1, side)
        B.level(Y, L, R, -deep, 0, 1, side)
        B.level(Y + high, L, R, -deep, 0, -1, side)
    B.flat(L, R, Y, Y + high, -deep, glass)
    if bars := s.get("bars", 1):
        sash = s.get("sash", PAINT)
        for i in range(1, bars + 1):
            c = L + W * i / (bars + 1)
            B.flat(c - .035, c + .035, Y, Y + high, -deep + .03, sash)
        if s.get("frame", True):
            B.flat(L, R, Y, Y + .06, -deep + .03, sash)
            B.flat(L, R, Y + high - .06, Y + high, -deep + .03, sash)
    if share := s.get("shade", .25):
        q = luck(F, X, Y, 1) < share
        part = .25 + .65 * luck(F, X, Y, 2)
        B.flat(L[q], R[q], Y[q] + high * (1 - part[q]), Y[q] + high, -deep + .015, s.get("shades", CREAM))
    if "apron" in s:
        high_, finish = s["apron"]
        finish = finish if isinstance(finish, (tuple, list)) else (finish,)
        kind = (luck(F, X, Y, 5) * len(finish)).astype(int)
        for i, f in enumerate(finish):
            q = kind == i
            B.flat(L[q], R[q], Y[q] - high_, Y[q] - .04, .015, f)
    if "slab" in s:
        high_, out, finish = s["slab"]
        q = floors if s.get("slabs", "all") == "all" else floors[1:]
        B.bar(-x - out, x + out, q - high_ / 2, q + high_ / 2, 0, out, finish, ends=True)
    if "pier" in s:
        wide, out, finish, *every = s["pier"]
        every = every[0] if every else 1
        c = -l / 2 + edge + np.arange(0, n + 1, every) * p
        c = np.clip(c, -x + wide / 2, x - wide / 2)
        B.bar(c - wide / 2, c + wide / 2, max(start, s.get("pier_from", -9e9)), top, 0, out, finish, caps=False)
    if "balcony" in s:
        high_, out, finish, share, *where = s["balcony"]
        w = p * share
        c = (mid[None] + (where[0] if where else 0) * np.ones((len(floors), 1))).ravel()
        y = np.repeat(floors, n)
        if len(where) > 1:
            q = where[1](c, y)
            c, y = c[q], y[q]
        B.bar(c - w / 2, c + w / 2, y - .15, y + high_, 0, out, finish)
        B.level(y + .02, c - w / 2, c + w / 2, 0, out - .08, 1, finish)
    return F, l


def foot(m, B, x, low, ground, s):
    """What stands between the street and the first storey: a wall, glass, or pillars with the hall set back behind them."""
    kind, *q = s.get("foot", ("glass",))
    wall = s.get("wall", PAINT)
    if kind == "wall":
        B.flat(-x, x, low, ground, 0, q[0] if q else wall)
        return
    deep, step, finish = (*q, *(.35, 3.0, wall)[len(q):])
    B.flat(-x, x, low, ground, -deep, s.get("low_glass", GLASS))
    B.level(ground, -x, x, -deep, 0, -1, wall)
    n = max(int(round(2 * x / step)), 1)
    c = np.linspace(-x, x, n + 1)
    w = .3 if kind == "pillars" else .09
    c = np.clip(c, -x + w, x - w)
    B.bar(c - w, c + w, low, ground, -deep if kind == "glass" else -w * 2, -.02 if kind == "pillars" else -deep + .12, finish, caps=False)
    if kind == "glass":
        B.flat(-x, x, min(2.6, ground * .7), min(2.6, ground * .7) + .1, -deep + .1, finish)


def dressed(m, style):
    """The draw function for `shell`; style: a dict or a function of (middle, direction, length)."""
    def draw(a, b, over, top, n):
        s = style((np.asarray(a) + b) / 2, n, float(np.hypot(*(np.asarray(b) - a)))) if callable(style) else style
        if s is not None:
            grid(m, a, b, over, top, s)
    return draw


def tower(m, shape, top, style, core=0.0, high=3.0):
    """A tower with a flat roof and a box of machines on it. shape: ground plan; core: how far that box stands back."""
    boxes = [q for q in shapely.get_parts(shape.buffer(-core, join_style="mitre")) if q.geom_type == "Polygon" and q.area > 12] if core else []
    shell(m, [(shape.difference(shapely.union_all(boxes).buffer(.01, join_style="mitre")) if boxes else shape, top, FLAT, dressed(m, style)), *((q, top + high, FLAT, dressed(m, PLANT)) for q in boxes)])


PLANT = dict(storey=3.0, pitch=2.4, y=.8, high=1.2, holes=((0, 1.6),), deep=.12, glass=DARK, wall=CONCRETE, bars=0, shade=0, head=.4, crown=(.2, 0, None))


def raised(m, shape, y0, y1, style, soffit=CONCRETE):
    """A block that floats from y0 to y1: its walls, its flat roof and its underside."""
    g = orient(shape, 1.0)
    c = np.array(g.exterior.coords)
    for a, b in zip(c[:-1], c[1:]):
        if np.hypot(*(b - a)) > .3:
            s = style if isinstance(style, dict) else style((a + b) / 2, arr(*(np.array([(b - a)[1], -(b - a)[0]]) / np.hypot(*(b - a)))), float(np.hypot(*(b - a))))
            grid(m, a, b, y0, y1, s)
    LV.flat(m, g, y1)
    under(m, g, y0, soffit)


def under(m, g, y, finish):
    t = shapely.get_parts(shapely.constrained_delaunay_triangles(g))
    t = shapely.get_coordinates(t).reshape(-1, 4, 2)[:, 2::-1]
    m.add(np.dstack([t, np.full(t.shape[:2], y)]), np.tile(-UP, (len(t), 1)), finish)


def plate(m, shape, y0, y1, finish):
    """A flat piece with a thickness: a canopy, the edge of a roof."""
    for g in shapely.get_parts(shape):
        g = orient(g, 1.0)
        LV.flat(m, g, y1, finish)
        under(m, g, y0, finish)
        for r in (g.exterior, *g.interiors):
            c = np.array(r.coords)
            for a, b in zip(c[:-1], c[1:]):
                if np.hypot(*(b - a)) > .01:
                    F, l = between(a, b)
                    Board(m, F).flat(-l / 2, l / 2, y0, y1, 0, finish)


def pole(m, a, b, r, finish, sides=6):
    """A round bar from a to b."""
    a, b = arr(*a), arr(*b)
    d = b - a
    l = np.linalg.norm(d)
    d /= l
    e = np.cross(d, UP if abs(d[2]) < .9 else arr(1, 0, 0))
    e /= np.linalg.norm(e)
    f = np.cross(d, e)
    t = np.arange(sides + 1) * 2 * np.pi / sides
    n = np.cos(t)[:, None] * e + np.sin(t)[:, None] * f
    q = np.stack([a + n[:-1] * r, a + n[1:] * r, b + n[1:] * r, b + n[:-1] * r], axis=1)
    m.quads(q, np.stack([n[:-1], n[1:], n[1:], n[:-1]], axis=1), finish)


def rect(c, along, wide, turn=0.0):
    return shapely.affinity.translate(shapely.affinity.rotate(box(-along / 2, -wide / 2, along / 2, wide / 2), turn, origin=(0, 0)), *c)


# --- Tour Albert, Rue Croulebarbe ---------------------------------------------------------------------------------------------------------------------

STEEL = dict(storey=2.87, pitch=1.62, y=.12, high=2.6, holes=((0, 1.5),), deep=.12, wall=ALUMINIUM, glass=GLASS, sash=ALUMINIUM, bars=1, panel=(.42, (PAINT, PAINT, CANVAS)), panel_at=-.05, slab=(.2, .42, CREAM), pier=(.12, .16, ALUMINIUM), shade=.35, head=.2, crown=(.9, .42, CREAM))


def tour_albert(m, plans, site):
    """Édouard Albert, 1960: the first tower of the city, a cage of steel tubes. The sixth floor is open all around. u to the east, v to the north, z from the Rue Croulebarbe."""
    g = plans["0000000241909261"]
    low = plans["0000000241909260"].difference(g.buffer(.05))
    OPEN, LEVEL, TOP = 15.0, 18.7, 64.6
    shell(m, [(g, OPEN, FLAT, dressed(m, dict(STEEL, ground=0.0, below=1.5))), *((q, 9.0, FLAT, dressed(m, dict(STEEL, slab=(.2, .1, CREAM), panel=(.6, CONCRETE)))) for q in shapely.get_parts(low) if q.area > 10)])
    raised(m, g, LEVEL, TOP, STEEL, soffit=DARK)
    c = np.array(orient(g, 1.0).exterior.coords)[:-1]
    ring = LineString([*c, c[0]])
    for t in np.arange(0, ring.length, 1.62 * 1.5):                                  # the tubes, seen on the open floor only
        p = np.array(ring.interpolate(t).coords[0])
        q = p + (np.array(g.centroid.coords[0]) - p) * .035
        m.lathe((*q, OPEN), [(.11, 0), (.11, LEVEL - OPEN)], 6, IRON)
    core = g.buffer(-5.5, join_style="mitre")
    shell(m, [(core, LEVEL, None, dressed(m, dict(PLANT, wall=PAINT, panel=(1.0, PAINT), crown=None)))])
    for k, (u, v, r) in enumerate(((-9, -2, 1.7), (-5, 3, 1.1), (0, -4, 1.4), (4, 2, 1.9), (9, -1, 1.2), (12, 4, 1.0), (-12, 5, 1.0))):     # Lagrange's painted ceiling
        e = shapely.affinity.translate(shapely.affinity.rotate(shapely.affinity.scale(Point(0, 0).buffer(r, 4), 1.7, .7), 40 + 67 * k), *g.centroid.coords[0])
        e = shapely.affinity.translate(e, u * .62 - v * .79, u * .79 + v * .62).intersection(g.buffer(-.6))
        if e.geom_type == "Polygon" and not e.is_empty:
            under(m, orient(e, 1.0), LEVEL - .02, PAINT)
    for a, b in zip(c, np.roll(c, -1, axis=0)):                                       # the cage around the terrace on the roof
        F, l = between(a, b)
        B, n = Board(m, F), max(int(l / 1.62), 1)
        x = np.linspace(-l / 2, l / 2, n + 1)
        B.bar(x - .05, x + .05, TOP + .9, TOP + 3.0, .28, .38, IRON, caps=False)
        B.bar(-l / 2 - .4, l / 2 + .4, TOP + 2.9, TOP + 3.02, .25, .42, IRON)
    shell(m, [(g.buffer(-4.5, join_style="mitre"), TOP + 3.6, FLAT, dressed(m, dict(PLANT, wall=PAINT, crown=(.2, .5, PAINT))))])
    return shapely.union_all([g, low])


# --- Tour Super-Italie --------------------------------------------------------------------------------------------------------------------------------

def superitalie(m, plans, site):
    """Novarina, 1974: 35 storeys in a drum with bulging sides, a white band and a dark one for each, and three brown ones at the top. u to the east, v to the north."""
    g = shapely.union_all(list(plans.values()))
    r = g.minimum_rotated_rectangle
    e = np.array(r.exterior.coords)
    d = e[1] - e[0]
    turn, half = np.arctan2(d[1], d[0]), (np.hypot(*d) / 2, np.hypot(*(e[2] - e[1])) / 2)
    c = np.array(r.centroid.coords[0])
    N = 52
    t = np.linspace(0, 2 * np.pi, N, endpoint=False)
    p = 2.9                                                                          # between a circle and a square
    form = np.column_stack([np.sign(np.cos(t)) * np.abs(np.cos(t)) ** (2 / p) * half[0], np.sign(np.sin(t)) * np.abs(np.sin(t)) ** (2 / p) * half[1]])
    s = np.concatenate([[0], np.cumsum(np.hypot(*(np.roll(form, -1, axis=0) - form).T))])
    q = np.linspace(0, s[-1], N, endpoint=False)
    closed = np.vstack([form, form[:1]])
    form = np.column_stack([np.interp(q, s, closed[:, k]) for k in (0, 1)])
    R = arr((np.cos(turn), np.sin(turn)), (-np.sin(turn), np.cos(turn)))
    form = form @ R
    out = np.roll(form, -1, axis=0) - np.roll(form, 1, axis=0)
    out = np.column_stack([out[:, 1], -out[:, 0]]) / np.hypot(*out.T)[:, None]

    def band(steps, finish, start=0, every=1):
        """The outline pulled up along [(out, y)...]."""
        z = arr(*steps)
        i = np.arange(0, N, every)
        for (o0, y0), (o1, y1) in zip(z[:-1], z[1:]):
            j = (i + 1) % N
            a0, a1, b0, b1 = form[i] + out[i] * o0, form[j] + out[j] * o0, form[i] + out[i] * o1, form[j] + out[j] * o1
            rise = arr(y1 - y0, o0 - o1) / max(np.hypot(y1 - y0, o1 - o0), 1e-9)
            na, nb = (np.column_stack([out[w] * rise[0], np.full(len(i), rise[1])]) for w in (i, j))
            m.quads(np.stack([np.column_stack([a0, np.full(len(i), y0)]), np.column_stack([a1, np.full(len(i), y0)]), np.column_stack([b1, np.full(len(i), y1)]), np.column_stack([b0, np.full(len(i), y1)])], axis=1),
                    np.stack([na, nb, nb, na], axis=1), finish)
    floors, h, base = 35, 2.92, 5.2
    band([(-2.0, -1.5), (-2.0, base)], GLASS)
    band([(-2.0, base), (.6, base)], CONCRETE)
    for i in range(0, N, 4):
        w = form[i] - out[i] * .9
        m.lathe((*w, -1.5), [(.5, 0), (.5, base + 1.5)], 8, CONCRETE)
    swell = lambda y: .9 * np.sin(np.pi * np.clip(y / (floors * h), 0, 1)) - .3
    for k in range(floors):
        y, top = base + k * h, k >= floors - 3
        z = swell(k * h) - (.35 * (k - floors + 4) if top else 0)
        wall = BRICK if top else PAINT
        band([(z - .5, y), (z + .05, y + .12), (z + .22, y + .4), (z + .22, y + .95), (z + .05, y + 1.15), (z - .5, y + 1.2)], wall)
        band([(z - .5, y + 1.2), (z - .5, y + h)], SMOKE)
        for i in range(k % 2 * 0, N, 2):                                             # rounded cells: a post between two windows, wider at its foot and at its head
            a = form[i] + out[i] * (z - .38)
            F = Frame((*a, y), (*out[i], 0))
            m.relief(F, Polygon([(-.42, 1.15), (.42, 1.15), (.2, 1.5), (.2, h - .35), (.42, h), (-.42, h), (-.2, h - .35), (-.2, 1.5)]), -.15, .16, wall)
    y = base + floors * h
    z = swell(floors * h) - 1.3
    band([(z - .5, y), (z + .3, y), (z + .3, y + 1.1), (z - .3, y + 1.1), (z - .3, y)], BRICK)
    crown = Polygon(form + out * (z - .3))
    LV.flat(m, crown, y)
    tower(m, crown.buffer(-6), y + 3.2, PLANT)
    m.lathe((*c, y + 3), [(.12, 0), (.05, 9)], 5, IRON)
    return Polygon(form + out * .3)


# --- Les Olympiades -----------------------------------------------------------------------------------------------------------------------------------

RIBS = dict(storey=2.83, pitch=2.9, y=.95, high=1.45, holes=((0, 1.35),), deep=.25, wall=CREAM, glass=SMOKE, bars=1, apron=(.8, (ROSE, CLAY)), pier=(.55, .32, CREAM), shade=.4, ground=4.4, foot=("pillars", 2.2, 5.8), head=1.2, edge=1.6)
GREY = dict(RIBS, wall=CONCRETE, pier=(.5, .3, PAINT), apron=(.8, PAINT), holes=((0, 1.7),))
BLIND = dict(storey=2.83, pitch=1.2, y=.95, high=1.2, holes=((0, .7),), deep=.2, wall=CREAM, glass=SMOKE, bars=0, panel=(lambda x, y: np.abs(x) > .7, CREAM), panel_at=0, pier=(.28, .14, CREAM), shade=0, ground=4.4, foot=("wall",), head=1.2)
LOGGIA = dict(storey=2.83, pitch=5.6, y=.35, high=2.15, holes=((-1.4, 2.5), (1.4, 2.5)), deep=.5, wall=CREAM, glass=SMOKE, bars=2, slab=(.34, .3, CREAM), balcony=(.95, .95, CREAM, .48, 1.4), apron=(.3, BRICK), panel=(lambda x, y: (np.floor(x / 5.6) % 5 == 1), (BRICK, CREAM)), panel_at=.05,
              shade=.45, ground=4.4, foot=("pillars", 3.0, 5.8), head=1.0)
OFFICE = dict(storey=3.2, pitch=1.6, y=.55, high=2.4, holes=((0, 1.52),), deep=.06, wall=BROWN, glass=GLASS, sash=BROWN, bars=0, frame=False, shade=.12, ground=4.4, head=1.0)
ATHENS = {      # house: height above the deck, dress
    "0000000000173892": (87.6, RIBS), "0000000000173895": (87.2, GREY), "0000000000173897": (90.3, RIBS), "0000000000173898": (87.0, RIBS), "0000000000174397": (97.6, GREY), "0000000000174406": (96.7, GREY),
    "0000000000174411": (93.9, RIBS), "0000000000174418": (87.3, GREY), "0000000000174813": (82.7, RIBS), "0000000241911646": (82.7, RIBS), "0000000241911647": (88.1, GREY)}
BARS = {"0000000000173891": 50.5, "0000000000174408": 47.5, "0000000000174410": 42.8, "0000000000174802": 50.0}
PAGODAS = ("0000000000173882", "0000000000173893", "0000000000173887", "0000000000173888")


def pagoda(m, shape, turn):
    """A row of shops under hanging shells of concrete, whose edges turn up like those of a temple."""
    T = arr((np.cos(turn), np.sin(turn)), (-np.sin(turn), np.cos(turn)))
    c = np.array(shape.centroid.coords[0])
    glass = dict(storey=3.3, pitch=2.6, y=.35, high=2.6, holes=((0, 2.4),), deep=.08, wall=DARK, glass=GLASS, sash=BROWN, bars=1, shade=0, head=.3, crown=None)
    inner = shape.buffer(-.9, join_style="mitre")
    shell(m, [(q, 3.6, FLAT, dressed(m, glass)) for q in shapely.get_parts(inner) if q.area > 10])
    local = shapely.affinity.translate(shape, *-c)
    local = shapely.transform(local, lambda q: rotate_plan(q, T))
    x0, y0, x1, y1 = local.bounds
    n = max(int(round((x1 - x0) / 7.2)), 1)
    step = (x1 - x0) / n
    for i in range(n):                                                               # one shell after the other along the row, each hung between two ridges
        a, b = x0 + i * step, x0 + (i + 1) * step
        q = local.intersection(box(a + .05, y0 - 1, b - .05, y1 + 1))
        if q.is_empty or q.area < 4:
            continue
        v0, v1 = q.bounds[1] - 1.7, q.bounds[3] + 1.7
        s, t = np.linspace(0, 1, 9), np.linspace(0, 1, 9)
        S, V = np.meshgrid(s, t, indexing="ij")
        H = 3.75 + 1.25 * (2 * S - 1) ** 2 + 1.15 * np.abs(2 * V - 1) ** 2.6
        P = np.stack([a + (b - a) * S, v0 + (v1 - v0) * V, H], axis=2)
        world = lambda P: np.dstack([P[..., :2] @ T + c, P[..., 2]])
        for lift, way, finish in ((.22, 1, CONCRETE), (0, -1, CREAM)):
            W = world(P + arr(0, 0, lift))
            d0, d1 = np.gradient(W, axis=0), np.gradient(W, axis=1)
            N = np.cross(d0, d1)
            N *= way * np.sign(N[..., 2:]) / np.linalg.norm(N, axis=2)[..., None]
            quad = lambda M: np.stack([M[:-1, :-1], M[1:, :-1], M[1:, 1:], M[:-1, 1:]], axis=2).reshape(-1, 4, 3)
            Q, K = quad(W), quad(N)
            m.quads(Q if way > 0 else Q[:, ::-1], K if way > 0 else K[:, ::-1], finish)
        for line, n_ in ((P[:, 0], -T[1]), (P[::-1, -1], T[1]), (P[0, ::-1], -T[0]), (P[-1], T[0])):          # its edge
            w0 = np.column_stack([line[:, :2] @ T + c, line[:, 2]])
            w1 = w0 + UP * .22
            m.quads(np.stack([w0[:-1], w0[1:], w1[1:], w1[:-1]], axis=1), np.tile((*n_, 0), (len(w0) - 1, 1)), CREAM)


def long_ends(shape, long_, short):
    """The dress of the two long sides, and that of the ends."""
    e = np.array(shape.minimum_rotated_rectangle.exterior.coords)
    d = np.diff(e, axis=0)[:2]
    l = np.hypot(*d.T)
    along = d[l.argmax()] / l.max()
    return lambda p, n, k: long_ if abs(n @ along) < .5 else short


def olympiades(m, plans, site):
    """Michel Holley, 1969 to 1977: towers named after the cities of the Games, long blocks beside them, and shops under hanging roofs on the deck between. The deck itself is the ground here. u to the east, v to the north."""
    for k, g in plans.items():
        g = g.simplify(.2)
        if k in ATHENS:
            top, s = ATHENS[k]
            tower(m, g, top, long_ends(g, s, dict(BLIND, wall=s["wall"], panel=(BLIND["panel"][0], s["wall"]), pier=(.28, .14, s["wall"]))), core=4.5)
        elif k in BARS:
            parts = [g] if k != "0000000000173891" else [q for q in shapely.get_parts(g)]
            for q in parts:
                shell(m, [(q, BARS[k], FLAT, dressed(m, lambda p, n, l: BLIND if l < 19 else LOGGIA))])
                core = LineString(np.array(q.minimum_rotated_rectangle.exterior.coords)[:2]).centroid
                for w in roof_boxes(q, 15.0, 4.2, 5.2):
                    shell(m, [(w, BARS[k] + 2.4, FLAT, dressed(m, PLANT))])
        elif k in PAGODAS:
            pagoda(m, g, np.radians(109.6))
        else:
            tower(m, g, 32.1, OFFICE)
    return shapely.union_all(list(plans.values()))


def roof_boxes(shape, step, along, wide):
    """Small boxes in a row on a long roof: lifts and vents."""
    e = np.array(shape.minimum_rotated_rectangle.exterior.coords)
    d = np.diff(e, axis=0)[:2]
    l = np.hypot(*d.T)
    a = d[l.argmax()] / l.max()
    c = np.array(shape.minimum_rotated_rectangle.centroid.coords[0])
    n = max(int(l.max() / step), 1)
    out = [rect(c + a * (k - (n - 1) / 2) * step, along, wide, np.degrees(np.arctan2(a[1], a[0]))) for k in range(n)]
    return [q for q in out if shape.buffer(-.5).contains(q)]


# --- Orgues de Flandre --------------------------------------------------------------------------------------------------------------------------------

SCALES = dict(storey=2.9, pitch=2.9, y=.95, high=1.35, holes=((0, 1.5),), deep=.2, wall=PAINT, glass=SMOKE, sash=PAINT, bars=1, shade=.4, ground=4.2, foot=("wall",), head=.9, crown=(1.0, 0, None))
BANDS = dict(storey=2.95, pitch=3.3, y=1.0, high=1.5, holes=((0, 3.0),), deep=.7, wall=PAINT, glass=SMOKE, sash=BROWN, bars=3, shade=.3, ground=4.2, foot=("glass", .8, 3.3, CONCRETE), head=.8, crown=(.9, 0, None), slab=(.5, .28, PAINT))


def flandre(m, plans, site):
    """Martin van Treeck, 1974 to 1980: four towers of white tiles, broken up into many corners, and along the avenue terraces whose tall ends lean out over the way in. u to the east, v to the north."""
    P = {int(k[-6:]): g for k, g in plans.items()}
    solid = lambda *k: orient(Polygon(max(shapely.get_parts(shapely.union_all([P[i].buffer(.1, join_style="mitre") for i in k]).buffer(-.1, join_style="mitre")), key=lambda q: q.area).exterior).simplify(.3), 1.0)
    for g, low, mid, top in ((solid(181857), 85.0, 94.5, 104.3), (solid(252785, 252782), 107.2, 111.0, 118.0), (solid(252784, 252781), 79.0, 86.0, 96.2), (solid(176306), 67.5, 73.0, 83.0)):
        inner, core = (max(shapely.get_parts(g.buffer(-d, join_style="mitre")), key=lambda q: q.area) for d in (2.6, 6.2))
        shell(m, [(g.difference(inner.buffer(.01)), low, FLAT, dressed(m, SCALES)), (inner.difference(core.buffer(.01)), mid, FLAT, dressed(m, SCALES)), (core, top, FLAT, dressed(m, dict(SCALES, panel=(.6, PAINT), panel_at=0)))])
    low = {152390: 24.6, 151877: 25.0, 252788: 24.8, 252787: 24.9, 152381: 13.8, 252790: 9.2, 182084: 26.4, 252780: 60.0, 252779: 45.0}
    lean = (151892, 152372, 676023)
    streetwards = arr(.77, -.63)
    row = [(P[k], h, FLAT, dressed(m, lambda p, n, l: BANDS if abs(n @ streetwards) > .6 else dict(SCALES, deep=.3))) for k, h in low.items() if k in P]
    shell(m, row)
    for k in lean:                                                                   # storey by storey, each a little further out than the one below
        g = orient(P[k].simplify(.6), 1.0)
        floors, h, base = 14, 2.95, 4.2
        cut = lambda t: 6.0 * (1 - np.clip(t, 0, 1)) ** 1.6
        one = dict(BANDS, ground=0.0, head=.02, crown=None, slab=(.3, .2, PAINT))
        end = dict(SCALES, ground=0.0, head=.02, crown=None, holes=((0, 1.0),), pitch=3.6)
        dress = lambda p, n, l: one if abs(n @ streetwards) > .6 else end
        plan = lambda t: max(shapely.get_parts(g.intersection(shapely.affinity.translate(g, *(-streetwards * cut(t))))), key=lambda q: q.area)
        shell(m, [(plan(0), base, None, dressed(m, dict(BANDS, crown=None)))])
        for i in range(floors):
            q, y = plan(i / (floors - 1.0)), base + i * h
            c = np.array(orient(q, 1.0).exterior.coords)
            for a, b in zip(c[:-1], c[1:]):
                l = np.hypot(*(b - a))
                if l > .3:
                    n = arr((b - a)[1], -(b - a)[0]) / l
                    storey(m, a, b, y, h, dress(None, n, l))
            if i:
                rim = q.difference(plan((i - 1) / (floors - 1.0)).buffer(.01))
                for r in shapely.get_parts(rim):
                    if r.geom_type == "Polygon" and r.area > .05:
                        under(m, orient(r, 1.0), y, PAINT)
        top = base + floors * h
        LV.flat(m, g, top)
        core = max(shapely.get_parts(g.buffer(-5.0, join_style="mitre")), key=lambda q: q.area)
        shell(m, [(core, top + 5.6, FLAT, dressed(m, dict(PLANT, wall=PAINT)))])
    return shapely.union_all(list(plans.values()))


def storey(m, a, b, y, h, s):
    """One storey of a front."""
    F, l = between(a, b)
    grid(m, a, b, y, y + h, dict(s, storey=h, ground=y)) if l > 1.6 else Board(m, F).flat(-l / 2 - .01, l / 2 + .01, y, y + h, 0, s.get("wall", PAINT))


# --- Les Mercuriales ----------------------------------------------------------------------------------------------------------------------------------

def rounded(shape, r, quad=3):
    return orient(shape.buffer(-r, join_style="mitre").buffer(r, quad_segs=quad), 1.0)


def mercuriales(m, plans, site):
    """Lagneau, Weill and Dimitrijevic, 1975: two towers of dark glass between the ring road and the motorway. u to the east, v to the north."""
    s = dict(storey=3.3, pitch=1.35, y=.08, high=3.1, holes=((0, 1.27),), deep=0, wall=SMOKE, glass=SMOKE, bars=0, frame=False, shade=.03, shades=DARK, slab=(.3, .05, SMOKE), pier=(.1, .16, ALUMINIUM), ground=6.0, foot=("glass", 1.0, 2.7, DARK), head=.4, crown=(4.6, .12, DARK), below=5.0)
    for g in plans.values():
        g = rounded(Polygon(np.array(g.minimum_rotated_rectangle.exterior.coords)).buffer(-.4, join_style="mitre"), 2.2)
        tower(m, g, 114.6, s, core=6.0, high=5.6)
        c = np.array(g.centroid.coords[0])
        for k, h in ((-6, 16), (5, 11)):
            m.lathe((c[0] + k * .1, c[1] + k, 119.5), [(.14, 0), (.05, h)], 5, IRON)
    return shapely.union_all(list(plans.values()))


# --- Place d'Italie: the Galaxie -----------------------------------------------------------------------------------------------------------------------

def galaxie(m, plans, site):
    """1973 to 1977: four towers and a long block around a garden on the roof of the shops, and the many-cornered Chéops across the avenue. u to the east, v to the north."""
    P = {int(k[-6:]): g for k, g in plans.items()}
    warm = dict(RIBS, wall=CREAM, pier=(.45, .5, CREAM), apron=(.85, BROWN), pitch=3.1, holes=((0, 1.9),), foot=("wall",), below=4.0)
    pale = dict(LOGGIA, wall=PAINT, slab=(.34, .3, PAINT), balcony=(.95, .95, PAINT, .48, 1.4), panel=(lambda x, y: np.floor(x / 5.6) % 4 == 1, (BROWN, CREAM)), foot=("wall",), below=4.0)
    for k, top, s in ((911091, 93.5, warm), (911092, 90.2, pale), (911094, 92.6, warm), (245306, 90.2, pale)):
        tower(m, P[k].simplify(.2), top, s, core=5.0)
    shell(m, [(P[909199], 45.8, FLAT, dressed(m, lambda p, n, l: dict(BLIND, foot=("wall",)) if l < 19 else pale))])
    for w in roof_boxes(P[909199], 26.0, 12.0, 6.0):
        shell(m, [(w, 52.6, FLAT, dressed(m, PLANT))])
    tower(m, orient(P[909202].simplify(.5), 1.0), 96.6, dict(SCALES, wall=CREAM, slab=(.4, .25, CREAM), holes=((0, 1.7),), below=4.0), core=6.5)
    # The shops: closed walls of concrete above, glass below, the front on the square a little richer.
    shops = dict(storey=5.6, pitch=3.0, y=.6, high=4.4, holes=((0, 2.8),), deep=.15, wall=CONCRETE, glass=BROWN, bars=0, shade=0, panel=(.86, (CONCRETE, CREAM)), panel_at=.1, pier=(.35, .4, CONCRETE), ground=4.4, foot=("glass", 1.2, 3.0, CONCRETE), head=.5, below=6.0, crown=(1.1, .1, CONCRETE))
    tall = shapely.union_all([P[k] for k in (911091, 911092, 911094, 909199) if k in P]).buffer(.02)
    shell(m, [(q, 11.0, FLAT, dressed(m, shops)) for g in (P[909200], P[155151]) for q in shapely.get_parts(g.difference(tall)) if q.area > 20])
    return shapely.union_all(list(plans.values()))


# --- Préfecture, Boulevard Morland --------------------------------------------------------------------------------------------------------------------

def morland(m, plans, site):
    """Laprade, 1957 to 1964: a tower of pale stone between two long wings, under a roof of copper that stands far out. u towards the arsenal's basin, v to the Boulevard Morland."""
    P = {int(k[-6:]): g for k, g in plans.items()}
    s = dict(storey=3.2, pitch=2.05, y=.75, high=2.0, holes=((0, 1.25),), deep=.38, wall=TRAVERTINE, glass=GLASS, sash=PAINT, bars=1, frame=False, shade=.3, pier=(.34, .16, TRAVERTINE), slab=(.16, .1, TRAVERTINE), ground=4.6, foot=("wall",), head=1.3, crown=(.5, .5, TRAVERTINE))
    plain = lambda k: Polygon(np.array(P[k].minimum_rotated_rectangle.exterior.coords))
    body = plain(197911)
    wings = [orient(P[k].simplify(1.0).difference(body.buffer(.02)), 1.0) for k in (197912, 197922)]
    shell(m, [(body, 46.4, FLAT, dressed(m, s)), *((q, 31.0, FLAT, dressed(m, s)) for w in wings for q in shapely.get_parts(w) if q.area > 30)])
    # The top storey stands back behind pillars, under the wide roof.
    up = orient(body.buffer(-2.2, join_style="mitre"), 1.0)
    shell(m, [(up, 51.6, None, dressed(m, dict(storey=5.0, pitch=2.05, y=.3, high=4.3, holes=((0, 1.6),), deep=.2, wall=TRAVERTINE, glass=GLASS, bars=1, shade=.2, head=.1, ground=46.4, crown=None)))])
    c = np.array(orient(body.buffer(-.5, join_style="mitre"), 1.0).exterior.coords)
    for a, b in zip(c[:-1], c[1:]):
        F, l = between(a, b)
        n = int(round(l / 4.1))
        Board(m, F).bar(np.linspace(-l / 2, l / 2, n + 1)[:-1] + .0, np.linspace(-l / 2, l / 2, n + 1)[:-1] + .5, 46.4, 51.6, -.5, 0, TRAVERTINE, caps=False)
    plate(m, body.buffer(1.6, join_style="mitre"), 51.6, 52.3, TRAVERTINE)
    plate(m, body.buffer(1.9, join_style="mitre"), 52.3, 52.75, VERDIGRIS)
    shell(m, [(body.buffer(-6, join_style="mitre"), 55.2, FLAT, dressed(m, PLANT))])
    hall = [q for k in (294926, 294927) for q in shapely.get_parts(P[k].simplify(.8).difference(shapely.union_all([body, *wings]).buffer(.05))) if q.area > 30]
    link = P[294927].centroid
    shell(m, [(q, 20.2 if q.distance(link) < 6 else 6.0, FLAT, dressed(m, dict(s, ground=1.2 if q.distance(link) >= 6 else 4.6, pier=(.34, .1, TRAVERTINE), high=2.3))) for q in hall])
    return shapely.union_all([body, *wings, *hall])


# --- Hotels -------------------------------------------------------------------------------------------------------------------------------------------

def plm(m, plans, site):
    """Hôtel PLM Saint-Jacques, Gravereaux 1972: a white wall 107 m long with 800 rooms behind it. u to the boulevard."""
    g = orient(shapely.union_all(list(plans.values())).simplify(.3), 1.0)
    s = dict(storey=2.95, pitch=3.65, y=.45, high=1.95, holes=((-.55, 1.35), (.95, 1.35)), deep=.35, wall=PAINT, glass=SMOKE, sash=ALUMINIUM, bars=0, frame=True, shade=.35, slab=(.1, .06, ALUMINIUM), pier=(.5, .42, PAINT), ground=9.0, foot=("glass", 1.6, 3.65, ALUMINIUM), head=.7, crown=(1.0, .15, PAINT), edge=.6)
    end = dict(s, panel=(lambda x, y: np.abs(x) > 1.4, PAINT), panel_at=0, pier=(.12, .06, PAINT))
    shell(m, [(g, 52.6, FLAT, dressed(m, lambda p, n, l: end if abs(n[1]) > .7 else s))])
    for a, b in ((-40, -30), (-12, 10), (27, 41)):
        shell(m, [(box(-19, a, -4, b).intersection(g.buffer(-.3)), 56.2, FLAT, dressed(m, dict(PLANT, wall=PAINT)))])
    plate(m, box(-.5, -8, 6.0, 8), 4.6, 5.1, PAINT)
    for v in (-7, 0, 7):
        m.lathe((5.2, v, 0), [(.16, 0), (.16, 4.6)], 8, ALUMINIUM)
    LT.on_roof(m, g, 53.5, "archivo", "PLM SAINT-JACQUES", 2.0, (0,), FR.NEON, foot=1.3, gap=.14)
    LT.word(m, between((6.0, -8), (6.0, 8))[0], "archivo", "HOTEL PLM SAINT-JACQUES", 0, 4.68, .34, 0, .04, DARK, gap=.12)
    return g


def hilton(m, plans, site):
    """Hôtel Hilton, Dufau 1966: ten storeys of white frames in a T beside the Eiffel Tower. u to the avenue."""
    g = orient(plans["0000000241923313"].simplify(.3), 1.0)
    bar, arm = box(-14.6, -41.5, 0, 41.5), box(-62.2, 11.9, -14.4, 26.1)
    low = [q for q in shapely.get_parts(g.difference(shapely.union_all([bar, arm]).buffer(.05))) if q.area > 8]
    s = dict(storey=2.95, pitch=3.75, y=.6, high=1.75, holes=((0, 2.9),), deep=.3, wall=PAINT, glass=SMOKE, sash=ALUMINIUM, bars=2, shade=.35, slab=(.26, .22, PAINT), pier=(.22, .3, PAINT), ground=4.6, foot=("glass", 1.4, 3.75, PAINT), head=.6, crown=(.9, .3, PAINT))
    end = dict(s, panel=(1.0, PAINT), panel_at=0, pier=(.05, .02, PAINT), bars=0)
    north = lambda p, n, l: l > 14 and n[1] < -.7 and p[1] < -40                                            # towards the Eiffel Tower: drawn below
    dress = lambda p, n, l: dict(s, least=999) if north(p, n, l) else end if l < 15.5 else s
    shell(m, [(bar, 34.4, FLAT, dressed(m, dress)), (arm, 36.8, FLAT, dressed(m, dress)), *((q, 4.2, FLAT, dressed(m, dict(s, ground=0.0, storey=4.0, high=3.0, slab=(.2, .05, PAINT)))) for q in low)])
    shell(m, [(box(-13.0, 8, -4.5, 27), 40.4, FLAT, dressed(m, dict(PLANT, wall=PAINT))), (box(-12.0, -22, -6.5, -12), 38.0, FLAT, dressed(m, PLANT))])
    plate(m, box(-1, 10.5, 6.5, 20), 4.2, 4.8, PAINT)
    for v in (11.5, 19):
        m.lathe((5.8, v, 0), [(.15, 0), (.15, 4.2)], 8, ALUMINIUM)
    F, l = between((-14.6, -41.5), (0, -41.5))                                                               # that end as a view from the tower shows it in 1981: a slot, a few windows, the name under the roof
    B, floors = Board(m, F), 4.6 + np.arange(9) * (34.4 - .6 - 4.6) / 10
    for x0, x1 in ((-3.5, .25), (4.75, 6.1), (3.3, 4.2)):
        B.flat(np.full(9, x0), np.full(9, x1), floors + 1.0, floors + (2.3 if x1 - x0 > 1 else 1.9), .02, SMOKE)
    B.flat(-1.65, -1.55, floors + 1.0, floors + 2.3, .04, PAINT)
    m.relief(F, box(2.35, 4.6, 2.95, 33.2), .0, .02, DARK, sides=False)
    LT.word(m, F, "jost", "HILTON", -3.0, 31.6, 1.45, 0, .2, ALUMINIUM, fit=5.8)
    LT.word(m, F, "jost", "HILTON", -3.0, 31.6, 1.45, .2, .006, LANTERN, sides=False, fit=5.8)
    LT.word(m, between((6.5, 10.5), (6.5, 20))[0], "jost", "PARIS HILTON", 0, 4.31, .38, 0, .04, DARK, gap=.2)
    return shapely.union_all([g])


GAITE = tuple("0000002322758" + k for k in ("689", "691", "692", "693", "694", "695"))


def sheraton(m, plans, site):
    """Hôtel Sheraton Montparnasse, Dufau 1974, which was called Montparnasse Park Hotel from 1982 to 1986: 950 rooms in a stack of white blades that end at different heights. u to the east, v to the north."""
    g = plans["0000000241908011"]
    foot_ = plans["0000000253237124"]
    s = dict(storey=3.0, pitch=2.5, y=.3, high=2.5, holes=((0, .95),), deep=.75, wall=PAINT, glass=SMOKE, sash=ALUMINIUM, bars=0, frame=False, shade=.3, pier=(.42, .5, PAINT), ground=16.0, foot=("wall",), head=1.4, crown=(1.8, 0, PAINT))
    e = np.array(g.minimum_rotated_rectangle.exterior.coords)
    d = np.diff(e, axis=0)[:2]
    l = np.hypot(*d.T)
    a = d[l.argmax()] / l.max()
    c = np.array(g.minimum_rotated_rectangle.centroid.coords[0])
    T = arr(a, (-a[1], a[0]))
    band = lambda x0, x1: Polygon(arr((x0, -40), (x1, -40), (x1, 40), (x0, 40)) @ T + c)
    parts = []
    for x0, x1, top in ((-60, -31, 92.5), (-31, -10, 98.0), (-10, 14, 104.6), (14, 31, 98.0), (31, 60, 92.5)):
        parts += [(q, top, FLAT, dressed(m, s)) for q in shapely.get_parts(g.intersection(band(x0, x1))) if q.area > 6]
    base = dict(storey=4.2, pitch=3.2, y=.8, high=2.4, holes=((0, 2.9),), deep=.5, wall=PAINT, glass=SMOKE, bars=1, shade=.1, slab=(.5, .3, PAINT), head=.6, crown=(1.0, .2, PAINT), below=4.0)
    high = foot_.intersection(shapely.affinity.translate(g, *(-T[1] * 30)).buffer(6)).buffer(0)
    lower = foot_.difference(high.buffer(.02))
    parts += [(q, 13.2, FLAT, dressed(m, base)) for q in shapely.get_parts(high.difference(g.buffer(.02))) if q.area > 20]
    parts += [(q, 5.2, FLAT, dressed(m, base)) for q in shapely.get_parts(lower.difference(g.buffer(.02))) if q.area > 20]
    # The Centre Gaité beside it was rebuilt in 2020: a low shopping centre with gardens on top until then, and offices on that. After an aerial photo of 2008.
    mall = shapely.union_all([plans[k] for k in GAITE]).buffer(1.5, join_style=2).buffer(-1.5, join_style=2).difference(shapely.union_all([g, foot_]).buffer(.05))
    mall = max(shapely.get_parts(mall), key=lambda q: q.area).simplify(.3)
    offices_ = Polygon(arr((58.6, 2), (81, -14), (56.5, -45), (32, -22))).intersection(mall.buffer(-1.5))
    halls = Polygon(arr((16, 24.5), (30, 42.5), (56, 22), (57, 3), (44, -11), (33, 4))).intersection(mall.buffer(-1.5)).difference(offices_.buffer(.02))
    shop = dict(base, foot=("glass", .5, 3.2, ALUMINIUM), ground=4.6)
    parts += [(offices_, 23.5, FLAT, dressed(m, dict(base, storey=3.6, high=1.9))), (halls, 15.0, FLAT, dressed(m, base)),
              (mall.difference(shapely.union_all([offices_, halls]).buffer(.02)), 8.6, FLAT, dressed(m, shop))]
    shell(m, parts)
    n = arr(-a[1], a[0])
    for e in (-1, 1):                                                                # back to back on the roof, to be read from both avenues
        F = Frame((*(c + a * 2.0 + n * e * 1.5), 0), (*(n * e), 0))
        LT.stand(m, F, "jost", "PARK HOTEL", 0, 107.0, 2.3, finish=PAINT, gap=.18)
        LT.stand(m, F, "jost", "MONTPARNASSE", 0, 110.2, 2.3, finish=PAINT, gap=.12)
    x = LT.length("jost", "MONTPARNASSE", 2.3, gap=.12) / 2 + 1.4
    m.block(F, -x, x, 105.5, 113.3, -1.6, -1.4, BROWN)                          # a board between them, or neither can be read
    return shapely.union_all([g, foot_, mall])


def sofitel(m, plans, site):
    """Hôtel Sofitel at the Porte de Sèvres, 1972, torn down in 2013: two slabs side by side on a flat base. Offices stand there today; outline after an aerial photo of 2008, height after its shadow, the front is invented. u to the east, v to the north."""
    whole = shapely.union_all(list(plans.values())).buffer(.3).buffer(-.3)
    d = arr(.53, .848)                                                               # along both slabs, to the north-east
    T = arr(d, (-d[1], d[0]))
    put = lambda x0, x1, y0, y1: Polygon(arr((x0, y0), (x1, y0), (x1, y1), (x0, y1)) @ T + arr(2.0, -18.0))
    A, B = put(-27, 29, -2, 13.5), put(-50, 6, -13, -2.02)
    base = Polygon(arr((-27, 23), (0, 8), (18, -10), (-18, -57), (-66, -38)))
    base = base.union(put(-6, 30, -28, -2)).intersection(whole.buffer(12)).difference(shapely.union_all([A, B]).buffer(.02))
    s = dict(storey=2.9, pitch=3.6, y=.75, high=1.6, holes=((0, 2.9),), deep=.35, wall=CREAM, glass=SMOKE, sash=BROWN, bars=1, shade=.35, slab=(.62, .3, CREAM), pier=(.3, .12, BROWN), ground=9.5, foot=("wall",), head=.8, crown=(1.2, .3, CREAM), below=6.0)
    end = dict(s, panel=(lambda x, y: np.abs(x) > 1.2, CREAM), panel_at=0, slab=(.12, .06, BROWN), pier=(.1, .05, CREAM))
    dress = lambda p, n, l: end if l < 18 else s
    shell(m, [(A, 72.0, FLAT, dressed(m, dress)), (B, 66.0, FLAT, dressed(m, dress)), *((q, 9.0, FLAT, dressed(m, dict(s, ground=0.0, storey=4.4, high=2.4, slab=(.8, .25, CREAM)))) for q in shapely.get_parts(base) if q.area > 30)])
    shell(m, [(put(-10, 12, 2, 10), 76.0, FLAT, dressed(m, dict(PLANT, wall=CREAM))), (put(-30, -16, -11, -4), 69.6, FLAT, dressed(m, PLANT))])
    LT.on_roof(m, A, 73.0, "archivo", "SOFITEL", 2.6, (148, 58), FR.NEON, foot=1.3, gap=.2)
    LT.on_roof(m, B, 67.0, "archivo", "SOFITEL", 2.6, (-32,), FR.NEON, foot=1.3, gap=.2)
    return shapely.union_all([A, B, base])


# --- Porte de Versailles ------------------------------------------------------------------------------------------------------------------------------

def palaissports(m, plans, site):
    """Pierre Dufau, 1960: a dome 65 m wide of 1,100 aluminium panels, each folded into a pyramid. Origin in the middle, u to the east, v to the north."""
    whole = shapely.union_all(list(plans.values()))
    ring = orient(Point(0, 0).buffer(39.0, 12), 1.0)
    s = dict(storey=3.6, pitch=5.1, y=.5, high=2.6, holes=((0, 4.6),), deep=.12, wall=ALUMINIUM, glass=GLASS, sash=PAINT, bars=3, shade=0, panel=(.7, (PAINT, CANVAS)), panel_at=-.04, pier=(.24, .2, ALUMINIUM), ground=3.8, foot=("glass", .5, 2.5, ALUMINIUM), head=.5, crown=(.8, .3, PAINT))
    shell(m, [(ring, 8.2, FLAT, dressed(m, s))])
    # The dome: rings of rhombs, each a pyramid with a hollow in the middle.
    R0, Y0, Y1 = 32.6, 8.2, 28.4
    ball = (R0 ** 2 + (Y1 - Y0) ** 2) / (2 * (Y1 - Y0))
    ends = np.arcsin(R0 / ball) if Y1 - Y0 < ball else np.pi - np.arcsin(R0 / ball)
    K, N = 13, 40
    at = lambda i, j, lift=0.0: np.stack([(ball + lift) * np.sin(ends * (1 - i / K)) * np.cos((j + .5 * (i % 2)) * 2 * np.pi / N), (ball + lift) * np.sin(ends * (1 - i / K)) * np.sin((j + .5 * (i % 2)) * 2 * np.pi / N),
                                          np.broadcast_to(Y1 - ball + (ball + lift) * np.cos(ends * (1 - i / K)), np.shape(j))], axis=-1)
    m.lathe((0, 0, 0), [(R0 + .5, Y0), (R0 + .5, Y0 + .9), (R0 - .1, Y0 + .9)], 40, PAINT)
    j = np.arange(N)
    tri = []
    for i in range(0, K - 2):
        o = i % 2
        a, b, c, d = at(i, j), at(i + 1, j + o), at(i + 2, j), at(i + 1, j - 1 + o)
        mid = (a + b + c + d) / 4
        out = mid - arr(0, 0, Y1 - ball)
        out /= np.linalg.norm(out, axis=1)[:, None]
        rad = np.linalg.norm(mid - arr(0, 0, Y1 - ball), axis=1)[:, None]
        mid = mid + out * (ball - rad + .55 * (1 - i / K) + .1)
        tri += [np.stack(q, axis=1) for q in ((a, b, mid), (b, c, mid), (c, d, mid), (d, a, mid))]
        if i == 0:
            tri.append(np.stack([at(0, j), at(0, j + 1), at(1, j)], axis=1))
    for i in (K - 2, K - 1):
        o = i % 2
        a, b = at(i, j), at(i, j + 1)
        if i == K - 2:
            tri.append(np.stack([a, b, at(K - 1, j + o)], axis=1))
        else:
            tri.append(np.stack([a, b, np.tile(arr(0, 0, Y1 + .1), (N, 1))], axis=1))
    q = np.concatenate(tri)
    n = np.cross(q[:, 1] - q[:, 0], q[:, 2] - q[:, 0])
    ok = np.linalg.norm(n, axis=1) > 1e-6
    q, n = q[ok], n[ok] / np.linalg.norm(n[ok], axis=1)[:, None]
    away = (n * (q.mean(axis=1) - arr(0, 0, Y1 - ball))).sum(axis=1) < 0
    q[away], n[away] = q[away][:, ::-1], -n[away]
    m.add(q, n, ALUMINIUM)
    # The doors towards the square, under a canopy and two boards for posters.
    for t in (12, 62):
        r = np.radians(t)
        o = arr(np.cos(r), np.sin(r))
        F = Frame((*(o * 39.0), 0), (*o, 0))
        for g in (box(-9, 4.2, -.6, 9.6), box(.6, 4.2, 9, 9.6)):
            m.relief(F, g, 0, .5, IRON, back=True)
            m.relief(F, g.buffer(-.25), .5, .54, BLUE if g.bounds[0] < 0 else CLAY, sides=False)
        plate(m, Polygon([F.at(arr((x, 0)), z)[0][:2] for x, z in ((-10, -.3), (10, -.3), (10, 3.6), (-10, 3.6))]), 3.4, 3.8, PAINT)
    return ring.union(whole.intersection(Point(0, 0).buffer(41)))


def expo(m, plans):
    """The gate of the exhibition grounds, 1937: a tower of brown stone with a mast, and two long walls with doors. u to the east, v to the north."""
    o = arr(29.0, -15.5)
    m.lathe((*o, 0), [(2.9, 0), (2.9, 5.4), (2.5, 5.6), (2.5, 6.2)], 4, ROSE, True, np.radians(16))
    y, r = 6.2, 2.05
    for k in range(5):
        m.lathe((*o, y), [(r, 0), (r, 2.3), (r + .32, 2.35), (r + .32, 2.75), (r - .1, 2.8)], 4, ROSE, True, np.radians(16))
        y, r = y + 2.8, r - .16
    m.lathe((*o, y), [(r, 0), (r - .3, .8), (.5, 1.1), (.3, 2.4), (.0, 2.5)], 8, TRAVERTINE)
    m.lathe((*o, y + 2.3), [(.09, 0), (.05, 8.2)], 6, PAINT)
    a = arr(*o, y + 9.9)
    m.quads([[a, a + arr(1.5, -.5, -.1), a + arr(1.5, -.5, -1.1), a + arr(0, 0, -1.0)], [a + arr(0, 0, -1.0), a + arr(1.5, -.5, -1.1), a + arr(1.5, -.5, -.1), a]], [arr(.3, .95, 0), arr(-.3, -.95, 0)], CLAY)
    out = [Point(*o).buffer(3.0, 2)]
    for a, b in (((-13.7, 11.9), (-37.0, 26.0)), ((52.0, -29.5), (32.0, -17.4))):
        F, l = between(arr(*a), arr(*b))
        n = max(int(l / 3.4), 1)
        x = -l / 2 + (np.arange(n) + .5) * l / n
        holes = shapely.union_all([box(q - .95, .0, q + .95, 3.1) for q in x])
        wall = box(-l / 2, -1.0, l / 2, 6.4).difference(holes)
        m.relief(F, wall, -1.4, 0, ROSE, back=True)
        for q in x:
            m.relief(F, box(q - .95, 0, q + .95, 3.1), -.8, -.7, IRON, back=True, sides=False)
        B = Board(m, F)
        B.bar(-l / 2 - .2, l / 2 + .2, 6.0, 6.5, -1.6, .25, TRAVERTINE)
        B.bar(-l / 2 - .1, l / 2 + .1, 3.7, 3.9, 0, .18, TRAVERTINE)
        Board(m, Frame(F.at(arr((0, 0)), -1.4), -F.n)).bar(-l / 2 - .2, l / 2 + .2, 6.0, 6.5, 0, .25, TRAVERTINE)
        m.quads([F.at(arr((-l / 2, 6.5), (l / 2, 6.5), (l / 2, 6.5), (-l / 2, 6.5)), arr(.25, .25, -1.6, -1.6))], [UP], TRAVERTINE)
        out.append(Polygon([F.at(arr((q, 0)), z)[0][:2] for q, z in ((-l / 2, .2), (l / 2, .2), (l / 2, -1.5), (-l / 2, -1.5))]))
    return shapely.union_all(out)


# --- Université Dauphine ------------------------------------------------------------------------------------------------------------------------------

def dauphine(m, plans, site):
    """Jacques Carlu, 1959, for NATO: an A of pale stone whose point, a hollow front of tall windows, looks at the Porte Dauphine. The curved wing at its foot and the one in the court are later. u to the east, v to the north."""
    P = {int(k[-6:]): g for k, g in plans.items()}
    g = orient(max(shapely.get_parts(P[247534].buffer(.05, join_style="mitre")), key=lambda q: q.area).simplify(.5), 1.0)
    TOP = 24.3
    s = dict(storey=3.45, pitch=3.0, y=.85, high=1.75, holes=((0, 1.7),), deep=.3, wall=TRAVERTINE, glass=GLASS, sash=PAINT, bars=1, shade=.3, apron=(.75, CREAM), pier=(.34, .12, TRAVERTINE), ground=3.2, foot=("wall", CONCRETE), head=1.1, crown=(.6, .45, TRAVERTINE), below=6.0)
    arc = arr((59.4, 70.5), (55.1, 72.3), (51.2, 74.2), (47.4, 76.5), (43.3, 79.4), (39.2, 82.8))      # the hollow front, bay by bay
    line = LineString(arc)
    g = orient(max(shapely.get_parts(g.difference(Polygon([*arc, (52, 95), (70, 80)]))), key=lambda q: q.area), 1.0)
    core = Polygon([(2, 22), (22, 12), (38, 52), (30, 57)])
    shell(m, [(g.difference(core.buffer(.01)), TOP, FLAT, dressed(m, lambda p, n, l: None if line.distance(Point(p)) < .3 else s)), (core.intersection(g), TOP + 3.2, FLAT, dressed(m, PLANT)),
              *((P[k], 5.0, FLAT, dressed(m, dict(s, ground=0.0, high=2.4, storey=4.4))) for k in (247533, 164061, 164099) if k in P)])
    for a, b in zip(arc[:-1], arc[1:]):
        F, l = between(a, b)
        hole = box(-l * .32, 4.2, l * .32, TOP - 3.0)
        m.relief(F, box(-l / 2 - .02, -6, l / 2 + .02, TOP + .75).difference(hole), -1.1, 0, TRAVERTINE, back=True)
        B = Board(m, F)
        x0, y0, x1, y1 = hole.bounds
        B.flat(x0, x1, y0, y1, -1.0, GLASS)
        k = np.linspace(y0, y1, 7)[1:-1]
        B.bar(x0, x1, k - .55, k + .1, -1.0, -.7, DARK, ends=False)
        B.bar(np.linspace(x0, x1, 4)[1:-1] - .04, np.linspace(x0, x1, 4)[1:-1] + .04, y0, y1, -1.0, -.66, ALUMINIUM, caps=False)
        B.bar(-l / 2 - .1, l / 2 + .1, TOP + .45, TOP + .8, -.1, .2, TRAVERTINE, ends=False)
    for a, b, word, x in ((arc[2], arc[0], "UNIVERSITE", 0), (arc[3], arc[2], "PARIS", 0), (arc[5], arc[3], "DAUPHINE", 0)):
        F, l = between(b, a)
        letters(m, F, word, x, TOP - 2.0, .95, .25 if len(word) > 5 else .06, .06, .15, CLAY)
    return shapely.union_all([g, *(P[k] for k in (247533, 164061, 164099) if k in P)])


# --- Two embassies ------------------------------------------------------------------------------------------------------------------------------------

def russie(m, plans, site):
    """The Soviet embassy, Pokrovski 1977: two storeys of concrete blades that stand out over a wall of tall windows, around two courts. u to the east, v to the north."""
    P = {int(k[-6:]): g for k, g in plans.items()}
    ring = shapely.union_all([P[k] for k in (164148, 906338, 906344) if k in P]).buffer(.4, join_style="mitre").buffer(-.4, join_style="mitre")
    ring = max(shapely.get_parts(ring), key=lambda q: q.area).simplify(.5)
    outer = Polygon(ring.exterior)
    low = outer.buffer(-3.0, join_style="mitre")
    yards = [Polygon(r).buffer(.01) for r in ring.interiors if Polygon(r).area > 60]
    LOW, UP_ = 12.2, 20.3
    blades = dict(storey=11.0, pitch=2.6, y=1.4, high=9.0, holes=((0, 1.15),), deep=.7, wall=CONCRETE, glass=SMOKE, sash=BROWN, bars=0, frame=False, shade=.15, pier=(.7, .55, CONCRETE), head=.2, crown=None)
    upper = dict(storey=6.6, pitch=1.45, y=.9, high=5.4, holes=((0, .95),), deep=.9, wall=CONCRETE, glass=SMOKE, bars=0, frame=False, shade=.2, pier=(.42, .5, CONCRETE), slab=(.9, .55, CONCRETE), head=.5, ground=LOW + .9, crown=(.9, .5, CONCRETE))
    shell(m, [(low.difference(shapely.union_all(yards)) if yards else low, LOW + .5, None, dressed(m, blades))])
    c = np.array(orient(outer.simplify(.8), 1.0).exterior.coords)
    for a, b in zip(c[:-1], c[1:]):
        if np.hypot(*(b - a)) > .4:
            grid(m, a, b, LOW, UP_, upper)
    over = outer.difference(low)
    for q in shapely.get_parts(over):
        if q.geom_type == "Polygon" and q.area > .1:
            under(m, orient(q, 1.0), LOW, CONCRETE)
    LV.flat(m, outer.difference(shapely.union_all(yards)) if yards else outer, UP_)
    for y in yards:                                                                  # the walls of the courts
        d = np.array(orient(y, -1.0).exterior.coords)
        for a, b in zip(d[:-1], d[1:]):
            if np.hypot(*(b - a)) > .4:
                grid(m, a, b, LOW + .5, UP_, dict(upper, slab=(.6, .2, CONCRETE), pier=(.42, .2, CONCRETE), crown=None))
    for a, b in zip(c[:-1], c[1:]):                                                  # brackets under the upper storeys
        F, l = between(a, b)
        if l < 14:
            continue
        n = int(l / 5.2)
        x = -l / 2 + (np.arange(n) + .5) * l / n
        Board(m, F).bar(x - .35, x + .35, LOW - 1.1, LOW, -3.0, -.4, CONCRETE)
    if 164147 in P:
        shell(m, [(P[164147].simplify(.4), 11.4, FLAT, dressed(m, dict(blades, head=.4, high=8.0, crown=(.6, .2, CONCRETE))))])
    return outer


def australie(m, plans, site):
    """Harry Seidler with Nervi and Breuer, 1977: two quarter rings back to back, an S of concrete with deep hoods over its windows, open under the first storey. u to the east, v to the north."""
    P = {int(k[-6:]): g for k, g in plans.items()}
    s = dict(storey=3.25, pitch=3.1, y=.95, high=1.55, holes=((0, 2.55),), deep=.55, wall=CONCRETE, glass=SMOKE, sash=BROWN, bars=1, shade=.3, reveal=CONCRETE, pier=(.34, .75, CONCRETE), slab=(.75, .75, CONCRETE), ground=5.6, foot=("pillars", 3.4, 6.2, CONCRETE), head=.6, crown=(.9, .1, CONCRETE), below=5.0)
    end = dict(s, pitch=6.0, holes=((-1.2, 2.2),), panel=(lambda x, y: np.abs(x) > 4, CONCRETE), panel_at=0, pier=(.02, .01, CONCRETE), slab=(.05, .02, CONCRETE), balcony=(1.0, 1.0, CONCRETE, .5), foot=("wall",))
    for k, top in ((923222, 32.4), (923223, 32.0)):
        g = orient(P[k].simplify(.3), 1.0)
        c = np.array(g.exterior.coords)
        l = np.hypot(*np.diff(c, axis=0).T)
        corners = [(a, b) for a, b, q in zip(c[:-1], c[1:], l) if q > 13.5]

        def dress(p, n, k_, corners=corners):
            return end if any(LineString([a, b]).distance(Point(p)) < .5 for a, b in corners) else s
        tower(m, g, top, dress, core=7.0, high=2.6)
    shell(m, [(P[923221].simplify(.3).difference(shapely.union_all([P[923222], P[923223]]).buffer(.05)), 6.4, FLAT, dressed(m, dict(s, ground=0.0, slab=(.4, .3, CONCRETE), panel=(.5, CONCRETE), panel_at=0, foot=("wall",))))])
    return shapely.union_all(list(plans.values()))


PLACES = {
    "tour_albert": (652370.0, 6859380.0, 0.0, 38.0, ("0000000241909261", "0000000241909260")),
    "superitalie": (652946.0, 6858176.0, 0.0, 55.4, ("0000000241909792",)),
    "olympiades": (653440.0, 6858510.0, 0.0, 60.3, (*ATHENS, *BARS, *PAGODAS, "0000000000174409")),
    "flandre": (654090.0, 6865720.0, 0.0, 49.3, ("0000000245181857", "0000000253252785", "0000000253252782", "0000000253252784", "0000000253252781", "0000000245176306", "0000000000151892", "0000000000152372", "0000000309676023", "0000000000152390", "0000000000151877",
                                                 "0000000253252788", "0000000253252787", "0000000000152381", "0000000253252790", "0000000245182084", "0000000253252780", "0000000253252779", "0000000245181768")),
    "mercuriales": (657100.0, 6863210.0, 0.0, 86.0, ("0000000245953256", "0000000245953257")),
    "galaxie": (652720.0, 6858940.0, 0.0, 62.2, ("0000000241911091", "0000000241911092", "0000000241911094", "0000000253245306", "0000000241909199", "0000000241909202", "0000000241909200", "0000002496155151")),
    "morland": (653251.3, 6861246.1, -51.8, 34.5, ("0000000245197911", "0000000245197912", "0000000245197922", "0000002207294926", "0000002207294927")),
    "plm": (651553.9, 6859273.4, 66.7, 47.4, ("0000000000172305",)),
    "hilton": (648107.2, 6861967.4, 135.3, 33.0, ("0000000241923313", "0000000241923640", "0000000241923674")),
    "sheraton": (650150.0, 6860050.0, 0.0, 61.7, ("0000000241908011", "0000000253237124", *GAITE)),
    "sofitel": (646970.0, 6859390.0, 0.0, 32.0, ("0000002011651970", "0000002011651932", "0000002011651919", "0000002496154862")),
    "palaissports": (647609.0, 6859427.0, 0.0, 35.6, ("0000000000171960",)),
    "expo": (647700.0, 6859365.0, 0.0, 38.6, ()),
    "dauphine": (646710.0, 6863590.0, 0.0, 46.9, ("0000000253247534", "0000000253247533", "0000000245164061", "0000000245164099", "0000002496154134", "0000000245164086")),
    "russie": (646469.0, 6863164.0, 0.0, 50.3, ("0000000245164147", "0000000245164148", "0000000316906338", "0000000316906344")),
    "australie": (647941.0, 6861919.0, 0.0, 33.5, ("0000000241923222", "0000000241923223", "0000000241923221")),
}
SITED = tuple(k for k in PLACES if k != "expo")


def build(name, homes, survey, part=0):
    return HM.sited(PLACES[name], globals()[name], homes, survey, part) if name in SITED else PA.placed(PLACES[name], globals()[name], homes, survey, part)
