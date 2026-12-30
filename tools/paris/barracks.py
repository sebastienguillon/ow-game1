"""The offices of a ministry on the Quai Branly for bake.py, as they stood from about 1950 until the museum of 2006 took their place: rows of two and three storeys under low hip roofs of tiles, in a grid
of courts, joined by covered passages of two storeys. branly.py has the plot, the lawns and the trees, and says what all of it was measured from.

Known from the aerial photos and the view from the Eiffel Tower of 1983: where each row stands, its height and its roof, the rows of windows on the sides that look to the south and to the west, the taller block
in the middle, the wing in the east with its bands of windows, the hall with tall piers in the south, the awnings. Made up: the colours, the fronts to the river and in the east, the doors, the posts of the gates.

Local coordinates (m): u along the rows, v towards the river. Rows are given by their walls; the eaves reach EAVES further.
"""
import numpy as np
import shapely
from shapely.geometry import box

import branly
import fronts as FR
import high_rises as HR
import louvre as LV
import mansions as HM
import monuments_west as MW
import palaces as PA
from churches import TILE, between
from fronts import CREAM
from high_rises import Board, grid, luck
from louvre import PAINT
from monuments_south import CONCRETE
from monuments_west import shell
from notre_dame import DARK, GLASS, IRON, LEAD, STONE, UP, WOOD, Frame
from palaces import FLAT

USES = (branly, FR, HR, HM, MW)
arr = lambda *q: np.array(q, float)
LEVEL = 31.95                                                          # the ground, m above the sea
EAVES, SLOPE, EDGE = .45, .445, .16
HIGH, TALL, NEW, LINK = 11.1, 14.3, 13.7, 7.7                             # how high the walls are: three storeys, the block in the middle, the wing in the east, the passages

# Walls: u0, v0, u1, v1.
WEST_ROW, WEST_WING = (-74.05, 30.45, 0.0, 40.85), (-3.15, -7.35, 6.35, 34.0)
EAST_ROW, EAST_WING = (36.0, 29.85, 108.95, 40.35), (30.85, -7.55, 39.35, 34.0)
MIDDLE = (-.15, 33.45, 36.65, 43.75)
SOUTH_1, SOUTH_2, SOUTH_JOIN = (-62.55, -30.85, 5.25, -20.35), (-59.55, -51.05, 5.25, -40.25), (-3.85, -51.05, 5.25, -20.35)
SOUTH_3, SOUTH_4, EAST_JOIN = (30.95, -31.45, 119.55, -20.75), (30.95, -51.85, 120.55, -41.45), (30.95, -51.85, 39.05, -20.75)
# Two storeys: walls, their height, the slope of the roof. Its ridge runs into the wall of a higher wing in the east (1) or in the west (0).
LOW_ROWS = (((-73.55, 10.65, -3.15, 21.55), 7.8, .49, 1), ((-73.55, -8.35, -3.15, 2.45), 7.8, .49, 1), ((39.35, 10.65, 79.05, 21.25), 7.4, SLOPE, 0), ((39.35, -8.45, 79.05, 2.35), 7.4, SLOPE, 0))
WING, WING_NORTH, WING_BACK = (108.95, -9.75, 121.05, 55.0), (108.95, 44.7, 138.4, 55.0), (126.9, -3.6, 133.6, 44.7)          # built after the first photo
HALL = (5.25, -52.2, 30.95, -44.7)
PASSAGES = ((-40, 21.55, -36, 30.45), (-40, 2.45, -36, 10.65), (-40, -20.35, -36, -8.35), (-40, -40.25, -36, -30.85), (72, 21.25, 76.5, 29.85), (72, 2.35, 76.5, 10.65), (72, -20.75, 76.5, -8.45),
    (72, -41.45, 76.5, -31.45), (-3.15, -20.35, .5, -7.35), (35.5, -20.75, 39.05, -7.55), (114.5, -20.75, 118, -9.75))
RAILED = (4, 6, 9, 10)                                                    # one walks on the roof of these
FLATS = (((-10, -40.25, -3.85, -30.85), 8.3), ((-36, -40.25, -32, -36.2), 12.4), ((78.5, -41.45, 119.55, -31.45), 4.3), ((109.4, -67.4, 121.1, -51.85), 4.5))          # sheds and stairs with flat roofs

ROW = dict(storey=3.2, pitch=3.08, y=.9, high=1.5, holes=((0, 1.25),), deep=.2, wall=PAINT, glass=GLASS, sash=PAINT, bars=1, ground=1.4, head=.1, foot=("wall", STONE), edge=.3, crown=None, shade=.18)
TWO = dict(ROW, ground=1.1, head=0.0)
MAIN = dict(ROW, storey=4.07, y=1.0, ground=2.5, head=0.0)
WIDE = dict(ROW, storey=3.0, ground=1.6, head=.1, y=.95, high=1.4)
BANDS = dict(WIDE, pitch=1.5, holes=((0, 1.42),), bars=0, edge=.2, shade=.3)
PASSAGE = dict(ROW, storey=3.35, ground=.95, pitch=1.9, holes=((0, 1.3),), y=1.0, high=1.3, head=.05, least=3.0)
SHED = dict(ROW, storey=3.2, ground=.9, y=1.1, high=1.2, pitch=3.2, holes=((0, 1.6),), head=.1)

# Doors stand between two windows: u, v near the wall, on a side that looks this way.
DOORS = ((-55, 41, 0, 1), (-20, 41, 0, 1), (62, 40, 0, 1), (92, 40, 0, 1), (6.4, 20, 1, 0), (6.4, -3, 1, 0), (30.8, 20, -1, 0), (30.8, -3, -1, 0), (-55, 10, 0, -1), (-20, -9, 0, -1), (-60, 22, 0, 1), (55, 10, 0, -1), (55, -9, 0, -1),
    (-50, -20, 0, 1), (-25, -31, 0, -1), (5.3, -35, 1, 0), (31, -35, -1, 0), (60, -20, 0, 1), (100, -20, 0, 1), (-45, -52, 0, -1), (-15, -52, 0, -1), (60, -52, 0, -1), (95, -52, 0, -1), (109, 30, -1, 0), (109, 4, -1, 0), (121, 20, 1, 0))


# --- Roofs -----------------------------------------------------------------------------------------------------------------------------------------

def hipped(m, r, top, hips=(True, True), drop=0.0, slope=SLOPE, finish=TILE, cap=TILE):
    """A roof over the walls r: two slopes, and a hip at each end that `hips` names; the other ends run into another roof. The eaves have a gutter and a soffit."""
    (u0, v0, u1, v1), e = r, EAVES
    turned = v1 - v0 > u1 - u0
    if turned:                                                          # as if it ran along u
        u0, v0, u1, v1 = v0, -u1, v1, -u0
    to = (lambda p: np.stack([-p[..., 1], p[..., 0], p[..., 2]], axis=-1)) if turned else (lambda p: p)
    half, mid = (v1 - v0) / 2 + e, (v0 + v1) / 2
    a0, a1 = u0 - (e if hips[0] else 0), u1 + (e if hips[1] else 0)
    foot, ridge = top + EDGE - drop, top + EDGE - drop + slope * half
    r0, r1 = a0 + (half if hips[0] else 0), a1 - (half if hips[1] else 0)
    k = 1 / np.hypot(1, slope)
    south, north = arr([a0, mid - half, foot], [a1, mid - half, foot], [r1, mid, ridge], [r0, mid, ridge]), arr([a1, mid + half, foot], [a0, mid + half, foot], [r0, mid, ridge], [r1, mid, ridge])
    m.quads(to(np.stack([south, north])), to(arr([0, -slope, 1], [0, slope, 1]) * k), finish)
    ends = [(a, way, tip) for a, way, tip, hip in ((a0, -1, r0, hips[0]), (a1, 1, r1, hips[1])) if hip]
    for a, way, tip in ends:
        t = arr([a, mid - half * way, foot], [a, mid + half * way, foot], [tip, mid, ridge])
        m.add(to(t[None]), to(arr([slope * way, 0, 1]) * k), finish)
    # Gutters, and boards below the eaves.
    F = Frame((0, 0, 0), (0, -1, 0))
    for y, way in ((mid - half, -1), (mid + half, 1)):
        q = arr([a0, y, top - .02], [a1, y, top - .02], [a1, y, foot], [a0, y, foot])
        m.quads(to(q[None] if way < 0 else q[None, ::-1]), to(arr([0, way, 0])), LEAD)
        q = arr([a0, y, top - .02], [a1, y, top - .02], [a1, y - e * way, top - .02], [a0, y - e * way, top - .02])
        m.quads(to(q[None, ::-1] if way < 0 else q[None]), to(-UP[None]), PAINT)
    for a, way, _ in ends:
        q = arr([a, mid - half, top - .02], [a, mid + half, top - .02], [a, mid + half, foot], [a, mid - half, foot])
        m.quads(to(q[None] if way > 0 else q[None, ::-1]), to(arr([way, 0, 0])), LEAD)
        q = arr([a, mid - half, top - .02], [a, mid + half, top - .02], [a - e * way, mid + half, top - .02], [a - e * way, mid - half, top - .02])
        m.quads(to(q[None, ::-1] if way > 0 else q[None]), to(-UP[None]), PAINT)
    # Tiles along the ridge and the hips.
    lines = [((r0, mid, ridge), (r1, mid, ridge))] + [((tip, mid, ridge), (a, mid + s * half, foot)) for a, _, tip in ends for s in (-1, 1)]
    for p, q in lines:
        p, q = arr(*p), arr(*q)
        d = (q - p) / max(np.linalg.norm(q - p), 1e-6)
        if np.linalg.norm(q - p) < .3:
            continue
        side = np.cross(d, UP)
        side /= np.linalg.norm(side)
        up = np.cross(side, d)
        c = [(-.13, -.06), (-.07, .07), (.07, .07), (.13, -.06)]
        for (x0, y0), (x1, y1) in zip(c[:-1], c[1:]):
            n = up * (x1 - x0) - side * (y1 - y0)
            m.quads(to(np.stack([p + side * x0 + up * y0, q + side * x0 + up * y0, q + side * x1 + up * y1, p + side * x1 + up * y1])[None][:, ::-1]), to(n[None] / np.linalg.norm(n)), cap)


# --- Walls -----------------------------------------------------------------------------------------------------------------------------------------

def bays(l, top, s):
    """Where grid() puts the windows: their middles, the floors, and the width of a bay."""
    n = int(round((l - 2 * s["edge"]) / s["pitch"]))
    k = max(int(round((top - s["head"] - s["ground"]) / s["storey"])), 1)
    p = (l - 2 * s["edge"]) / max(n, 1)
    return -l / 2 + s["edge"] + (np.arange(n) + .5) * p, s["ground"] + np.arange(k) * (top - s["head"] - s["ground"]) / k, p


def awnings(B, x, y, w, share):
    """Blinds of cloth that swing out over the lower part of a window."""
    F = B.F
    on = luck(F, x, y, 9) < share
    x, y, long = x[on], y[on], .45 + .4 * luck(F, x, y, 8)[on]
    if not len(x):
        return
    fall, out = long * .92, .15 + long * .75
    n = F.n * fall.mean() + UP * out.mean()
    n /= np.linalg.norm(n)
    x0, x1 = x - w / 2, x + w / 2
    X, Y, Z = np.stack([x0, x1, x1, x0], axis=1), np.stack([y - fall, y - fall, y, y], axis=1), np.stack([out, out, np.full(len(x), .04), np.full(len(x), .04)], axis=1)
    pale = luck(F, x, y, 7) < .8
    for some, finish in ((pale, PAINT), (~pale, CREAM)):
        B.quads(X[some], Y[some], Z[some], n, finish)
        B.quads(X[some][:, ::-1], Y[some][:, ::-1], Z[some][:, ::-1], -n, finish)


def door(m, F, x, high=2.45, wide=1.35):
    B = Board(m, F)
    B.bar(x - wide / 2 - .16, x + wide / 2 + .16, -1.5, high + .16, 0, .1, STONE)
    B.flat(x - wide / 2, x + wide / 2, .12, high, .11, WOOD)
    B.flat(x - wide / 2 + .2, x - .1, 1.0, high - .2, .12, GLASS)
    B.flat(x + .1, x + wide / 2 - .2, 1.0, high - .2, .12, GLASS)
    B.bar(x - wide / 2 - .24, x + wide / 2 + .24, high + .22, high + .36, 0, 1.15, CONCRETE)
    B.bar(x - wide / 2 - .3, x + wide / 2 + .3, -1.5, .12, .1, 1.0, STONE)


def wall(m, style, share=.0, cords=(), pipes="many", tall=None):
    """The draw function for shell(). share: how many windows have an awning on a side that looks to the south; cords: heights of string courses; pipes: from the gutters, "many", at the "ends" or none;
    tall: half the width of a place in the middle where main_front() has windows of its own."""
    def draw(a, b, over, top, n):
        l = float(np.hypot(*(b - a)))
        s = style((a + b) / 2, n, l) if callable(style) else style
        if over is not None and (top - over < 5 or l < 14) or l < 2.2:
            F, l = between(a, b)
            B = Board(m, F)
            B.flat(-l / 2 - .005, l / 2 + .005, -1.5 if over is None else over, top, 0, s["wall"])
            if over is None:
                B.flat(-l / 2 - .005, l / 2 + .005, -1.5, s["ground"], .02, STONE)
            return
        F, l = grid(m, a, b, over, top, s)
        B = Board(m, F)
        mid, floors, p = bays(l, top, s)
        low = -9.0 if over is None else over
        floors = floors[floors > low - 1.0]
        w = s["holes"][0][1]
        if len(mid) and l >= s.get("least", 1.6):
            X, Y = (q.ravel() for q in np.meshgrid(mid, floors + s["y"]))
            B.bar(X - w / 2 - .06, X + w / 2 + .06, Y - .08, Y, 0, .07, STONE)
            if n[1] < -.5 and share:
                ok = (np.abs(X) > tall) | (Y > 10) if tall else np.ones(len(X), bool)
                awnings(B, X[ok], Y[ok] + s["high"] + .05, w + .1, share)
        if over is None:
            B.bar(-l / 2, l / 2, s["ground"] - .12, s["ground"], 0, .05, STONE, ends=False)
        for y in cords:
            B.bar(-l / 2, l / 2, y - .09, y + .09, 0, .09, STONE, ends=False)
        if pipes and l > 9:
            x = -l / 2 + s["edge"] + p * np.arange(0, len(mid) + 1)
            x = np.clip(x[::max(int(round(18 / p)), 1)] if pipes == "many" else x[[0, -1]], -l / 2 + .25, l / 2 - .25)
            B.bar(x - .05, x + .05, max(low, -.3), top, 0, .13, LEAD, caps=False)
        for u, v, x, y in DOORS:
            if (x, y) == (round(float(n[0])), round(float(n[1]))) and abs((arr(u, v) - a) @ n) < 1.2 and 1 < (at := (arr(u, v) - a) @ (b - a) / l) < l - 1 and top > 6 and over is None:
                k = np.clip(round((at - s["edge"]) / p), 1, len(mid) - 1)
                door(m, F, -l / 2 + s["edge"] + p * k + (.35 if pipes == "many" and k % max(int(round(18 / p)), 1) == 0 else 0))
    return draw


def wing(m):
    """The wing of the 1950s or 1960s in the east: bands of windows along its top storey, and along all of them in the south."""
    plain = wall(m, WIDE, .12)

    def draw(a, b, over, top, n):
        l = float(np.hypot(*(b - a)))
        upper = WIDE["ground"] + 3 * (top - WIDE["head"] - WIDE["ground"]) / 4
        if over is None and n[1] < -.5 and l < 20:
            plain(a, b, None, upper + WIDE["head"], n)
            return grid(m, a, b, upper, top, BANDS)
        if over is not None or n[0] > -.5 or l < 30:
            return plain(a, b, over, top, n)
        d = (b - a) / l                                                      # the front to the west, from north to south
        cut = lambda v: a + d * (a[1] - v)
        plain(a, cut(20.6), None, upper + WIDE["head"], n)
        grid(m, a, cut(20.6), upper, top, BANDS)
        grid(m, cut(20.6), cut(-5.6), None, top, BANDS)
        F, w = between(cut(-5.6), b)
        Board(m, F).flat(-w / 2, w / 2, -1.5, top, 0, PAINT)
        Board(m, F).flat(-w / 2, w / 2, -1.5, WIDE["ground"], .02, STONE)
    return draw


def main_front(m):
    """The block in the middle: a string course, and tall windows of a great room on the first floor, to the court and to the river."""
    plain = wall(m, MAIN, .15, cords=(5.75, 9.9), pipes="ends", tall=7.0)

    def draw(a, b, over, top, n):
        plain(a, b, over, top, n)
        l = float(np.hypot(*(b - a)))
        if over is not None or l < 20:
            return
        F, l = between(a, b)
        B = Board(m, F)
        mid, floors, p = bays(l, top, MAIN)
        c = np.argsort(np.abs(mid))[:5 if n[1] > 0 else 4]
        x = mid[c]
        B.bar(x - .95, x + .95, 5.85, 9.35, 0, .06, STONE)
        B.flat(x - .72, x + .72, 5.95, 9.15, .07, GLASS)
        for o in (-.72, -.03, .66):
            B.flat(x + o, x + o + .06, 5.95, 9.15, .08, PAINT)
        for y in (5.95, 8.2, 9.09):
            B.flat(x - .72, x + .72, y, y + .06, .08, PAINT)
        for x_ in x:
            FR.railing(m, F, x_ - .8, x_ + .8, 5.95, .9, z=.06, out=.12, slab=False)
        x = np.sort(mid[np.argsort(np.abs(mid))[:3]])                             # three doors below, with a slab over them
        B.bar(x - 1.05, x + 1.05, -1.5, 4.9, 0, .12, STONE)
        B.flat(x - .8, x + .8, .5, 4.6, .13, GLASS)
        for o in (-.8, -.04, .72):
            B.flat(x + o, x + o + .08, .5, 4.6, .14, IRON)
        for y in (.5, 2.9, 4.52):
            B.flat(x - .8, x + .8, y, y + .1, .14, IRON)
        x0, x1 = x[0] - 1.6, x[-1] + 1.6
        B.bar([x0], [x1], [5.05], [5.3], 0, 2.4, CONCRETE)
        for k in range(3):
            B.bar([x0 + .2], [x1 - .2], [-1.5], [.5 - .16 * k], .12, 1.9 + .35 * k, STONE)
    return draw


def hall(m):
    """A single high room behind tall piers, on the side of Rue de l'Université."""
    u0, v0, u1, v1 = HALL

    def draw(a, b, over, top, n):
        F, l = between(a, b)
        B = Board(m, F)
        if n[1] > -.5 or over is not None:
            return grid(m, a, b, over, top, dict(TWO, pitch=3.1, y=1.6, high=3.4, storey=6.0, ground=.9, head=.2, holes=((0, 1.5),))) if l > 9 else B.flat(-l / 2, l / 2, -1.5 if over is None else over, top, 0, PAINT)
        x, deep = np.linspace(-l / 2 + .22, l / 2 - .22, 9), 1.9
        B.bar(x - .22, x + .22, .3, 6.9, -.42, 0, PAINT, caps=False)
        B.flat(x - .22, x + .22, .3, 6.9, -.42, PAINT)
        B.flat([-l / 2], [l / 2], [6.9], [top], 0, PAINT)
        B.flat([-l / 2], [l / 2], [-1.5], [.3], 0, STONE)
        B.level([.3], [-l / 2], [l / 2], -deep, 0, 1, STONE)
        B.level([6.9], [-l / 2], [l / 2], -deep, 0, -1, PAINT)
        B.side([-l / 2], [.3], [6.9], -deep, 0, 1, PAINT)
        B.side([l / 2], [.3], [6.9], -deep, 0, -1, PAINT)
        B.flat([-l / 2], [l / 2], [.3], [6.9], -deep, GLASS)
        bars = np.linspace(-l / 2, l / 2, 17)
        B.flat(bars - .05, bars + .05, .3, 6.9, -deep + .03, IRON)
        for y in (2.6, 4.7):
            B.flat([-l / 2], [l / 2], [y], [y + .1], -deep + .03, IRON)
        for k in range(2):
            B.bar([-l / 2 + 6], [l / 2 - 6], [-1.5], [.15 - .15 * k], 0, .4 + .35 * k, STONE)
    shed = [(u0 - .1, v0 - .55, 7.3), (u1 + .1, v0 - .55, 7.3), (u1 + .1, v1 + .3, 8.7), (u0 - .1, v1 + .3, 8.7)]
    q = arr(*shed)
    n = np.cross(q[1] - q[0], q[3] - q[0])
    n /= np.linalg.norm(n)
    m.quads(np.stack([q + UP * .16, q[::-1]]), np.stack([n, -n]), LEAD)
    for a, b in zip(q, np.roll(q, -1, axis=0)):
        side = np.cross(b - a, UP)
        m.quads(np.stack([a, b, b + UP * .16, a + UP * .16])[None], side[None] / np.linalg.norm(side), LEAD)
    for x, y0, y1, way in ((u0, 7.15, 8.6, -1), (u1, 7.15, 8.6, 1)):                       # its ends below the slope
        c = arr([x, v0, y0], [x, v1, y0], [x, v1, y1], [x, v0, y0 + .12])
        m.quads(c[None] if way > 0 else c[None, ::-1], arr([way, 0, 0]), PAINT)
    F, l = between((u1, v1), (u0, v1))
    Board(m, F).flat([-l / 2], [l / 2], [7.15], [8.6], 0, PAINT)
    return draw


# --- All of it -------------------------------------------------------------------------------------------------------------------------------------

def barracks(m, plans):
    rows = shapely.union_all([box(*r) for r in (WEST_ROW, WEST_WING, EAST_ROW, EAST_WING)]).difference(box(*MIDDLE))
    south = [shapely.union_all([box(*r) for r in q]) for q in ((SOUTH_1, SOUTH_2, SOUTH_JOIN), (SOUTH_3, SOUTH_4, EAST_JOIN))]
    parts = [(rows, HIGH, None, wall(m, ROW, .22)), (box(*MIDDLE), TALL, None, main_front(m)), (south[0], HIGH, None, wall(m, ROW, .22)), (south[1], HIGH, None, wall(m, ROW, .62)),
        *((box(*r), top, None, wall(m, TWO, .3)) for r, top, _, _ in LOW_ROWS), (box(*WING).union(box(*WING_NORTH)), NEW, None, wing(m)), (box(*WING_BACK), HIGH, None, wall(m, ROW)),
        (box(*HALL), 7.15, None, hall(m)), *((box(*r), LINK, FLAT, wall(m, PASSAGE, pipes=None)) for r in PASSAGES), *((box(*r), top, FLAT, wall(m, SHED, pipes=None)) for r, top in FLATS)]
    shell(m, parts, .05)
    middle = lambda r: ((r[0] + r[2]) / 2, (r[1] + r[3]) / 2)
    # Where two roofs meet, the lower one runs on below the ridge of the other.
    hipped(m, (*WEST_ROW[:2], middle(WEST_WING)[0], WEST_ROW[3]), HIGH, (True, False))
    hipped(m, (*WEST_WING[:3], middle(WEST_ROW)[1]), HIGH, (True, False), .012)
    hipped(m, (middle(EAST_WING)[0], *EAST_ROW[1:]), HIGH, (False, False))
    hipped(m, (*EAST_WING[:3], middle(EAST_ROW)[1]), HIGH, (True, False), .012)
    hipped(m, MIDDLE, TALL)
    hipped(m, SOUTH_1, HIGH), hipped(m, SOUTH_2, HIGH, cap=PAINT), hipped(m, SOUTH_3, HIGH), hipped(m, SOUTH_4, HIGH)
    hipped(m, (SOUTH_JOIN[0], middle(SOUTH_2)[1], SOUTH_JOIN[2], middle(SOUTH_1)[1]), HIGH, (False, False), .012)
    hipped(m, (EAST_JOIN[0], middle(SOUTH_4)[1], EAST_JOIN[2], middle(SOUTH_3)[1]), HIGH, (False, False), .012)
    for r, top, slope, east in LOW_ROWS:
        hipped(m, r, top, (bool(east), not east), slope=slope)
    hipped(m, WING, NEW, slope=.32)
    hipped(m, (middle(WING)[0], *WING_NORTH[1:]), NEW, (False, True), .012, .32)
    hipped(m, WING_BACK, HIGH, (True, False))
    # Chimneys, all on the last two rows and at the end of the wing.
    for u, v, along, wide in ((79.0, -29.7, (1, 0), 1.2), (99.8, -29.7, (1, 0), 1.2), (104.2, -29.7, (1, 0), 1.4), (109.2, -29.9, (1, 0), 1.8), (114.6, -30.6, (0, 1), 1.2),
            (79.2, -47.3, (1, 0), 1.2), (97.8, -46.6, (1, 0), 1.2), (99.8, -48.3, (1, 0), 1.0), (107.6, -48.1, (1, 0), 1.4), (101.4, -49.9, (1, 0), 1.0)):
        FR.chimney(m, u, v, along, wide, 11.6, 14.6)
    FR.chimney(m, 115.0, -5.1, (0, 1), 1.0, 14.6, 16.9)
    for k in np.linspace(5, 32, 6):                                                # small skylights in the roof towards the river
        F = Frame((k, 41.0, TALL + EDGE + SLOPE * (MIDDLE[3] + EAVES - 41.0) + .05), (0, 1, 0))
        q = F.at(arr([-.4, -.3], [.4, -.3], [.4, .3], [-.4, .3]), arr(.62, .62, -.72, -.72))
        n = np.cross(q[1] - q[0], q[2] - q[0])
        m.quads(q[None], n[None] / np.linalg.norm(n), LEAD)
    for k in RAILED:
        u0, v0, u1, v1 = PASSAGES[k]
        for u, way in ((u0 + .12, -1), (u1 - .12, 1)):
            F, l = between(*(((u, v1), (u, v0)) if way < 0 else ((u, v0), (u, v1))))
            B, x = Board(m, F), np.linspace(-l / 2 + .1, l / 2 - .1, int(l / 1.6) + 2)
            B.bar(x - .02, x + .02, LINK, LINK + 1.0, -.02, .02, IRON, caps=False)
            B.flat(x - .02, x + .02, LINK, LINK + 1.0, -.02, IRON)
            for y in (.5, .98):
                for z in (.015, -.015):
                    B.flat([-l / 2], [l / 2], [LINK + y], [LINK + y + .04], z, IRON)
    outline = shapely.geometry.Polygon(branly.PLOT)
    for u, v, wide in branly.GATES:                                                      # posts beside each of them
        at = outline.exterior.project(shapely.Point(u, v))
        for s in (-1, 1):
            c = arr(*outline.exterior.interpolate(at + s * (wide / 2 + .35)).coords[0])
            d = arr(*outline.exterior.interpolate(at + s * (wide / 2 + .35) + .1).coords[0]) - c
            F = Frame((*c, 0), (d[1] / .1, -d[0] / .1, 0))
            m.relief(F, box(-.35, -1.2, .35, 2.5), -.35, .35, PAINT, back=True)
            m.relief(F, box(-.43, 2.5, .43, 2.66), -.43, .43, STONE, back=True)
    return shapely.union_all([p[0] for p in parts])


PLACES = {"barracks": (*branly.ORIGIN, branly.TURN, LEVEL, ())}
AGAINST = ()


def build(name, homes, survey, part=None):
    return PA.placed(PLACES[name], globals()[name], homes, survey, part or 0)
