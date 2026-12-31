"""The Louvre as it stood in 1984, without the pyramid, for bake.py. With the Arc du Carrousel.

The ground plan is that of the survey, the heights are those of the laser scan. The fronts are drawn here, one kind for
each time in which the palace was built: bays, floors and orders in the known proportions, not copies stone by stone.
Local coordinates (m): x to the east, y to the north, from O; height above GROUND.
"""
import numpy as np
import shapely
from shapely.geometry import LineString, Point, Polygon, box
from shapely.geometry.polygon import orient

import figures
import sources
from churches import SLATE, between, column, pediment, plane, round_top
import ground as G
from ground import PASSAGES
from notre_dame import DARK, GLASS, IRON, LEAD, STONE, UP, WOOD, Frame, Model, disc, wall

PAINT = 10                                      # painted window bars
O = np.array([651200.0, 6862550.0])
GROUND = 34.0
PARTS = ("flore", "marsan", "carree", "denon", "richelieu", "arch")
WINGS = {"flore": "0000000245160141", "marsan": "0000000245160142", "carree": "0000000245184875", "denon": "0000000245185612", "richelieu": "0000002007491720"}
ARCADES = ("0000000245185607", "0000000245185610", "0000000245185617", "0000000245185620")
at = lambda *p: [(x - O[0], y - O[1]) for x, y in p]

# Pieces of the wings with walls and roofs of their own. Name: wing, outline (None: the rest of the wing), height of the
# walls, roof [(distance from the edge, height)...].
PIECES = {
    "gallery": ("denon", at((651117.5, 6862434), (651323.6, 6862355), (651330, 6862373), (651126.9, 6862453.4), (651126.5, 6862455.2), (651120.1, 6862441)), 20.0, [(.6, 20.3), (3.6, 22.4), (5.6, 25.0), (6.1, 25.2)]),
    # Around the old Cour du Sphinx under its glass roof, and over the stairs of the Victory of Samothrace.
    "sphinx": ("denon", at(*[G.at_gate(((651325.0, 6862450.0), -20.5), *q) for q in ((-14, -63), (16.5, -63), (16.5, -24.5), (-14, -24.5))]), 22.8, [(.6, 23.1), (6.5, 23.4), (13.0, 26.2)]),
    "stairs": ("denon", at(*[G.at_gate(((651325.0, 6862450.0), -20.5), *q) for q in ((16.5, -63), (39.5, -63), (39.5, -17), (16.5, -17))]), 22.8, [(.6, 23.2), (5.5, 25.0), (11.0, 28.0)]),
    "east_end": ("denon", at((651318.5, 6862340), (651380, 6862340), (651380, 6862416), (651345, 6862416)), 21.5, [(.6, 22.0), (3.5, 24.0), (8.5, 27.4)]),
    "states": ("denon", at((651214.5, 6862421.5), (651229.7, 6862459.5), (651255.7, 6862450.5), (651241.7, 6862413.5)), 25.0, [(.8, 26.5), (4.5, 30.0), (9.0, 32.2)]),
    "gates_east": ("denon", at((651090, 6862435), (651117.5, 6862434), (651120.1, 6862441), (651126.5, 6862455.2), (651126.5, 6862462), (651098, 6862472)), 24.6, [(.6, 25.2), (4.0, 29.2), (7.0, 30.2)]),
    "denon": ("denon", None, 25.2, [(.8, 26.0), (4.0, 27.4), (8.5, 28.5)]),
    "library": ("richelieu", at((651306.5, 6862650.5), (651293.5, 6862618.5), (651315.5, 6862609.5), (651328.5, 6862641.5)), 25.0, [(.8, 26.5), (4.5, 31.0), (8.5, 33.3)]),
    "richelieu": ("richelieu", None, 25.0, [(.8, 25.9), (4.0, 27.4), (8.5, 28.4)]),
    "west_wing": ("carree", at((651372, 6862438), (651390.5, 6862432.5), (651429.5, 6862544.5), (651408, 6862540)), 24.6, [(.6, 25.0), (3.8, 26.2), (6.0, 29.4), (8.0, 30.3)]),
    "carree": ("carree", None, 26.6, [(.9, 28.0), (4.0, 28.6), (8.0, 30.2)]),
    "gates_west": ("flore", at((651040, 6862488.8), (651035, 6862470), (651110, 6862440), (651110, 6862480), (651056, 6862483)), 24.6, [(.6, 25.2), (4.0, 29.0), (7.0, 30.2)]),
    "sessions": ("flore", at((650985, 6862509), (651056, 6862483), (651066, 6862505), (650990, 6862535)), 25.4, [(1.0, 26.2), (9.0, 27.0)]),
    "flore": ("flore", None, 20.0, [(.6, 20.6), (3.6, 23.0), (5.6, 25.6), (8.5, 27.2)]),
    "marsan": ("marsan", None, 21.4, [(.6, 21.9), (3.6, 23.0), (6.0, 26.2), (9.5, 28.4)])}

EAST = at((651521.6, 6862351.8), (651578.3, 6862516.2))                  # the colonnade, from end to end
EAST_MIDDLE, EAST_ROW = -.25, -2.2                                         # how far its wall stands before that line in the middle and behind the columns
EAST_ENDS = {-1: (-86.6, -60.9, -.67), 1: (62.15, 87.85, .22)}             # the blocks at both ends: from, to, and how far before the line

# Name: middle, direction of its front, half width, half depth, wing, height of its walls and roof, kind.
PAVILIONS = {
    "flore": ((650885.4, 6862537.8), (.42, .907), 13.4, 11.6, "flore", 29.3, 43.6, "tall"),
    "marsan": ((651017.0, 6862803.8), (.447, .894), 13.6, 11.6, "marsan", 29.0, 43.6, "tall"),
    "clock": ((651403.6, 6862486.25), (.327, .945), 10.2, 12.45, "carree", 33.8, 45.5, "great"),
    "denon": ((651247.2, 6862466.4), (.937, -.349), 11.4, 10.6, "denon", 33.6, 45.6, "great"),
    "richelieu": ((651301.3, 6862603.6), (.937, -.349), 11.4, 10.6, "richelieu", 33.6, 45.6, "great"),
    "turgot": ((651227.4, 6862631.4), (.937, -.349), 8.6, 8.6, "richelieu", 31.8, 39.8, "small"),
    "colbert": ((651370.8, 6862575.2), (.937, -.349), 8.2, 8.2, "richelieu", 31.8, 39.8, "small"),
    "mollien": ((651173.8, 6862494.6), (.937, -.349), 8.6, 8.6, "denon", 31.8, 39.8, "small"),
    "daru": ((651321.4, 6862438.8), (.937, -.349), 8.2, 8.2, "denon", 31.8, 39.8, "small"),
    "library": ((651321.6, 6862656.4), (.894, -.447), 11.0, 9.6, "richelieu", 31.6, 44.2, "tall")}


# --- One bay of a front ---------------------------------------------------------------------------

def head(m, F, kind, x, y, w, z=0.0):
    """What crowns a window: a small gable, a curved one, or a shelf."""
    half = w / 2 + .42
    m.ledge(F, x - half, x + half, y, .24, z, .3)
    if kind == "flat":
        return
    if kind == "round":
        a = np.linspace(-1, 1, 9)
        t = Polygon([(x + half * q, y + .26 + half * .5 * (1 - q * q)) for q in a])
    else:
        t = Polygon([(x - half, y + .26), (x + half, y + .26), (x, y + .26 + half * .62)])
    m.relief(F, t, z, z + .1)
    m.relief(F, t.difference(t.buffer(-.16, join_style="mitre")), z, z + .3)
    m.buds(F.at([x, y + .26 + half * .2], z + .12), (.3, .3, .2))


def opening(m, F, x, w, floor, i, z=0.0):
    """A window of a floor: (sill, height, top, kind of head, bars). Returns its hole."""
    y, high, top, crown, bars = floor
    if top == "arch":
        hole = round_top(w, high, x, y, 6)
    else:
        hole = box(x - w / 2, y, x + w / 2, y + high)
    if bars:
        # Bars are single quads before the glass.
        n = max(int(high / 1.15), 2)
        bars_ = [(x + e * w / 2 - .08, y, x + e * w / 2 + .08, y + high - (w / 2 if e and top == "arch" else 0)) for e in (-1, 0, 1)]
        bars_ += [(x - w / 2, y + k * high / n - .04, x + w / 2, y + k * high / n + .04) for k in range(1, n)]
        q = np.array([[(a, b), (c, b), (c, d), (a, d)] for a, b, c, d in bars_])
        m.quads(F.at(q, np.full(q.shape[:2], z - .33)), np.tile(F.n, (len(q), 1)), PAINT)
        m.relief(F, hole, z - .38, z - .36, GLASS, sides=False)
    else:
        m.relief(F, hole, z - .9, z - .88, DARK, sides=False)
    if crown is not None:
        ring = hole.buffer(.2, join_style="mitre").difference(hole).intersection(box(x - w, y, x + w, y + high + 1))
        m.relief(F, ring, z, z + .09)
        m.block(F, x - w / 2 - .3, x + w / 2 + .3, y - .22, y, z, z + .2)
        if crown:
            head(m, F, ("gable", "round")[i % 2] if crown == "both" else crown, x, y + high + .28, w, z)
    return hole


def pilaster(m, F, x, w, y0, y1, out, z=0.0):
    m.block(F, x - w / 2, x + w / 2, y0, y1, z, z + out)
    m.block(F, x - w / 2 - .1, x + w / 2 + .1, y0, y0 + .5, z, z + out + .1)
    m.block(F, x - w / 2 - .14, x + w / 2 + .14, y1 - .22, y1, z, z + out + .14)
    # Its head: two rows of leaves that lean outwards.
    m.strip(F, x - w / 2 - .02, x + w / 2 + .02, [(z + out, y1 - 1.0), (z + out + .09, y1 - .66), (z + out + .03, y1 - .62), (z + out + .14, y1 - .22)])


def balustrade(m, F, x0, x1, y, high=1.25, z=0.0, step=4.0):
    m.block(F, x0, x1, y, y + .2, z - .34, z + .02)
    m.block(F, x0, x1, y + high - .2, y + high, z - .38, z + .06)
    n = max(int(round((x1 - x0) / step)), 1)
    s = (x1 - x0) / n
    for i in range(n + 1):
        c = min(max(x0 + i * s, x0 + .3), x1 - .3)
        m.block(F, c - .3, c + .3, y + .2, y + high - .2, z - .36, z + .04)
    k = max(int((x1 - x0) / .42), 1)
    x = x0 + (np.arange(k) + .5) * (x1 - x0) / k
    x = x[np.abs((x - x0) / s - np.round((x - x0) / s)) * s > .42]
    if len(x):
        lo, hi, r = np.full(len(x), y + .2), np.full(len(x), y + high - .2), .085
        put = lambda dx, h, dz: F.at(np.column_stack([x + dx, h]), np.full(len(x), z - .16 + dz))
        for (ax, az), (bx, bz), n_ in (((-r, r), (r, r), F.n), ((r, -r), (-r, -r), -F.n), ((r, r), (r, -r), F.r), ((-r, -r), (-r, r), -F.r)):
            m.quads(np.stack([put(ax, lo, az), put(bx, lo, bz), put(bx, hi, bz), put(ax, hi, az)], axis=1), np.tile(n_, (len(x), 1)), STONE)


# --- The kinds of fronts --------------------------------------------------------------------------

# pitch: width of a bay; floors: (sill, height, top, head, bars) and width; order: (from, to, width, how far out, two of them?);
# ledges: (height, thickness, how far out); rail: height of the balustrade's foot, or None.
STYLES = {
    # Around the Cour Carree: three orders on each other.
    "court": dict(pitch=4.9, floors=[(2.0, 4.9, "arch", None, 1, 2.0), (9.7, 4.7, "flat", "both", 1, 1.75), (18.0, 4.3, "flat", "flat", 1, 1.65)],
        order=[(.6, 7.9, .75, .32, 0), (9.0, 16.0, .7, .3, 0), (17.3, 24.6, .65, .26, 0)], ledges=[(.0, .6, .2), (8.0, .75, .55), (16.2, .75, .55), (24.8, 1.8, .9)], rail=26.6),
    # Its west side: an attic with carved fields instead of the third order.
    "court_west": dict(pitch=4.9, floors=[(2.0, 4.9, "arch", None, 1, 2.0), (9.7, 4.7, "flat", "both", 1, 1.75), (17.9, 2.9, "flat", "", 1, 1.6)],
        order=[(.6, 7.9, .75, .32, 0), (9.0, 16.0, .7, .3, 0), (17.3, 22.4, .5, .16, 0)], ledges=[(.0, .6, .2), (8.0, .75, .55), (16.2, .75, .55), (22.6, 1.4, .7)], rail=None, crest=True),
    # The river side and the north side of the Cour Carree: tall pilasters on a plain ground floor.
    "tall_order": dict(pitch=5.3, floors=[(2.3, 4.1, "flat", "", 1, 1.9), (9.9, 5.6, "arch", "", 1, 1.9), (17.7, 3.0, "flat", "", 1, 1.6)],
        order=[(8.9, 22.6, 1.15, .4, 0)], ledges=[(.0, .8, .25), (7.9, .8, .5), (22.8, .5, .25), (24.7, 1.9, 1.0)], rail=26.6),
    # The short sides of what stands out on the Rue de Rivoli. louvre_parts.on_the_street draws the rest of that front.
    "saint_honore": dict(pitch=9.0, bare=6.0, floors=[(2.0, 4.6, "arch", "", 1, 1.75), (9.9, 4.9, "flat", "gable", 1, 1.75), (18.9, 2.9, "arch", "", 1, 1.5)],
        order=[], ledges=[(.0, .8, .25), (7.9, .9, .5), (17.0, .4, .2), (22.9, .4, .2), (24.7, 1.9, 1.0)], rail=26.6),
    # Towards the Cour Napoleon and the Carrousel, 1857: rich, with columns between the windows.
    "empire": dict(pitch=5.1, floors=[(.5, 5.6, "arch", None, 1, 2.3), (11.2, 4.7, "arch", "both", 1, 1.95), (18.9, 2.9, "flat", "flat", 1, 1.7)],
        order=[(.4, 7.7, .8, .35, 0), (9.9, 17.0, .72, .42, 0), (18.2, 22.4, .6, .28, 0)], ledges=[(.0, .5, .2), (7.9, 1.0, .5), (17.2, .8, .55), (22.7, 1.5, .8)], rail=24.2, dormers=1),
    # The long gallery by the river: a low rough ground floor, small windows, then the gallery itself with its gables.
    "gallery": dict(pitch=5.7, floors=[(1.2, 3.2, "arch", "", 1, 1.7), (6.2, 1.7, "flat", "", 1, 1.6), (10.3, 4.6, "flat", "both", 1, 1.8)],
        order=[(.0, 5.2, 1.0, .22, 0), (9.2, 17.4, .55, .3, 1)], ledges=[(.0, .5, .2), (5.3, .55, .4), (8.3, .7, .45), (17.6, 1.6, .8)], rail=None, dormers=0),
    # The wing of Flore, its copy with one tall order.
    "flore": dict(pitch=5.7, floors=[(1.0, 4.6, "arch", "", 1, 2.0), (7.9, 2.4, "flat", "flat", 1, 1.6), (12.2, 3.6, "flat", "both", 1, 1.7)],
        order=[(6.9, 17.2, .85, .4, 1)], ledges=[(.0, .5, .2), (6.0, .8, .5), (17.4, .5, .3), (18.4, 1.5, .8)], rail=None, dormers=1),
    # The Rue de Rivoli.
    "rivoli": dict(stacks=True, pitch=5.3, floors=[(1.0, 4.8, "arch", "", 1, 2.1), (8.1, 3.9, "flat", "both", 1, 1.7), (14.9, 3.0, "flat", "flat", 1, 1.6)],
        order=[(.3, 6.4, .8, .28, 0), (7.6, 13.4, .62, .3, 1), (14.3, 18.8, .55, .24, 0)], ledges=[(.0, .5, .2), (6.5, .7, .5), (13.6, .6, .45), (19.0, 1.5, .8)], rail=None, dormers=1),
    # The same street further east, a little higher.
    "rivoli_east": dict(stacks=True, pitch=5.3, floors=[(1.0, 5.6, "arch", "", 1, 2.1), (9.6, 4.6, "flat", "both", 1, 1.75), (17.6, 3.4, "flat", "flat", 1, 1.65)],
        order=[(.3, 7.6, .85, .28, 0), (9.0, 15.9, .65, .3, 1), (17.0, 22.6, .6, .24, 0)], ledges=[(.0, .5, .2), (7.8, .8, .5), (16.0, .7, .5), (23.0, 1.9, .9)], rail=None, dormers=1),
    # Over the gates by the river, and the hall beside them.
    "gates": dict(pitch=5.4, floors=[(1.2, 3.2, "arch", "", 1, 1.7), (6.2, 1.7, "flat", "", 1, 1.6), (10.3, 5.2, "arch", "both", 1, 1.9), (18.4, 2.6, "flat", "flat", 1, 1.6)],
        order=[(.0, 5.2, 1.0, .22, 0), (9.2, 17.0, .6, .3, 1), (18.0, 21.8, .55, .22, 1)], ledges=[(.0, .5, .2), (5.3, .55, .4), (8.3, .7, .45), (17.1, .6, .45), (22.4, 2.0, .9)], rail=None),
    # In the small courts.
    "plain": dict(pitch=4.6, floors=[(1.6, 3.8, "arch", "", 1, 1.7), (8.4, 3.9, "flat", "flat", 1, 1.5), (14.6, 2.6, "flat", "", 1, 1.4)], order=[],
        ledges=[(6.6, .5, .3), (13.2, .4, .25)], rail=None)}


def front(m, a, b, name, top, gates=(), low=-1.5, luck=0):
    """A wall from a to b, seen from its right side."""
    s = STYLES[name]
    F, l = between(a, b)
    if l < .25:
        return
    ledges = [q for q in s["ledges"] if q[0] + q[1] <= top + .3]
    if not ledges or ledges[-1][0] < top - 3:
        ledges = ledges + [(top - 1.5, 1.5, .8)]                      # every wall ends in a cornice
    n = int(round(l / s["pitch"])) if l > s.get("bare", 3.2) else 0
    if l > s.get("bare", 2.6) and n == 0:
        n = 1
    holes = []
    along = F.r[:2]
    for g in gates:
        x = float((np.array(g[0]) - F.o[:2]) @ along)
        arch = round_top(g[1], g[2], x, -1.5, 8)
        holes.append(arch)
        m.relief(F, arch.buffer(.45, join_style="mitre").difference(arch).intersection(box(x - 9, 0, x + 9, 20)), 0, .16)
        crown = g[2] - 1.5
        m.relief(F, Polygon([(x - .2, crown), (x + .2, crown), (x + .32, crown + .55), (x - .32, crown + .55)]), 0, .32)
    ways = shapely.union_all(holes).buffer(.55) if holes else None
    free = lambda shape: ways is None or not ways.intersects(shape)
    step = l / max(n, 1)
    cellar = [(-2.3, 1.5, "flat", "", 1, 1.3)] if -5.0 < low < -3.0 and not holes else []        # windows on a light well
    for i in range(n):
        x = -l / 2 + (i + .5) * step
        for y, high, kind, crown, bars, wide in s["floors"] + cellar:
            w = min(wide, step - 1.1)
            if w > .65 and y + high < top - .8 and free(box(x - w / 2, y, x + w / 2, y + high)):
                holes.append(opening(m, F, x, w, (y, high, kind, crown, bars), i + luck))
    wall(m, F, 0, box(-l / 2 - .02, low, l / 2 + .02, top), holes, .36)
    for y0, y1, w, out, two in s["order"]:
        if y1 > top - .5:
            continue
        for i in range(n + 1 if n else 0):
            x = min(max(-l / 2 + i * step, -l / 2 + w / 2), l / 2 - w / 2)
            for q in ((x - w * .75, x + w * .75) if two and 0 < i < n else (x,)):
                if free(box(q - w / 2, y0, q + w / 2, y1)):
                    pilaster(m, F, q, w, y0, y1, out)
    for y, thick, out in ledges:
        if ways is None or not ways.intersects(box(-l / 2, y, l / 2, y + thick)):
            m.ledge(F, -l / 2 - out * .4, l / 2 + out * .4, y, thick, 0, out)
        else:
            rest = LineString([(-l / 2, y + thick / 2), (l / 2, y + thick / 2)]).difference(ways)
            for q in shapely.get_parts(rest):
                m.ledge(F, q.bounds[0], q.bounds[2], y, thick, 0, out)
    if s["rail"] and s["rail"] < top + 1.5:
        balustrade(m, F, -l / 2, l / 2, top, 1.5 if name != "empire" else 1.2, -.05, step if n else 4.0)
    if s.get("crest") and n:
        for i in range(n):
            x = -l / 2 + (i + .5) * step
            m.buds(F.at([[x, top + .3], [x + step * .5, top + .2]], -.1), (.35, .2, .55))
    if s.get("dormers") and n > 1:
        for i in range(n):
            dormer(m, F, -l / 2 + (i + .5) * step, top + (.2 if s["rail"] is None else .6), i)
            if s.get("stacks") and i % 3 == 1 and i < n - 1:
                louvre_parts.stack(m, F, -l / 2 + (i + 1) * step, -3.3, .75, 1.9, top, top + 7.4)


def dormer(m, F, x, y, i, z=-1.0):
    """A stone window on the roof: tall and round, under a small arc or a gable by turns."""
    hole = round_top(1.25, 2.3, x, y + .45, 4)
    m.relief(F, box(x - 1.0, y, x + 1.0, y + 3.1).difference(hole), z - 2.6, z, STONE)
    m.relief(F, hole, z - .3, z - .28, GLASS, sides=False)
    m.relief(F, shapely.union_all([box(x - .05, y + .45, x + .05, y + 2.7), box(x - .62, y + 1.45, x + .62, y + 1.53)]), z - .26, z - .24, PAINT, sides=False)
    for e in (-1, 1):
        m.block(F, x + e * 1.12 - .17, x + e * 1.12 + .17, y, y + 2.9, z - .5, z + .16)
        m.buds(F.at([x + e * 1.5, y + .35], z - .2), (.28, .16, .4))
    m.ledge(F, x - 1.35, x + 1.35, y + 2.95, .3, z, .32)
    a = np.linspace(-1, 1, 7)
    t = Polygon([(x + 1.45 * q, y + 3.25 + .75 * (1 - q * q)) for q in a]) if i % 2 else Polygon([(x - 1.5, y + 3.25), (x + 1.5, y + 3.25), (x, y + 4.15)])
    m.relief(F, t, z - 2.6, z + .25, STONE)


def colonnade(m, a, b, top, low=-1.5):
    """The east front, by itself: pairs of columns before a wall set back, a gable in the middle, a block at each end."""
    F, l = between(a, b)
    deep, order, c0 = 4.2, (8.9, 22.6), louvre_doors.MIDDLE
    half, n = 13.98, 7                                                   # half the width of the middle, bays in each row

    def solid(x0, x1, z, holes, thick_=.36):
        wall(m, F, z, box(x0, low, x1, top), holes, thick_)
        for y, thick, out in ((0, .8, .25), (7.9, .9, .5), (22.8, .5, .25), (24.7, 1.9, 1.0)):
            for q in shapely.get_parts(LineString([(x0 - out * .4, y), (x1 + out * .4, y)]).difference(shapely.union_all([h for h in holes if h.bounds[1] < 0]).buffer(.4))):
                m.ledge(F, q.bounds[0], q.bounds[2], y, thick, z, out)
    for e, (u0, u1, z) in EAST_ENDS.items():
        # A block at the end: one tall window between pilasters in pairs.
        c, wide, inner = (u0 + u1) / 2, u1 - u0, u1 if e < 0 else u0
        s = wide / 23.0
        holes = [opening(m, F, c, 3.2, (9.6, 8.2, "arch", "", 1), 0, z)] + [opening(m, F, c + q * 6.2 * s, 1.9, (2.6, 4.4, "arch", "", 1), 0, z) for q in (-1, 0, 1)]
        for q in (-7.0, 7.0):
            holes.append(opening(m, F, c + q * s, 1.7, (10.0, 4.6, "arch", "gable", 1), 0, z))
        solid(c - wide / 2, c + wide / 2, z, holes)
        for q in (-10.6, -8.95, -5.0, -3.35, 3.35, 5.0, 8.95, 10.6):
            pilaster(m, F, c + q * s, 1.15, *order, .4, z)
        balustrade(m, F, c - wide / 2, c + wide / 2, top, 1.5, z - .05, 5.0)
        # The row of columns, on a wall further back.
        x0, x1 = sorted((c0 + e * half, inner))
        step = (x1 - x0) / n
        R = F.moved(z=EAST_ROW)
        holes = [opening(m, R, x0 + (i + .5) * step, 2.0, (2.6, 4.4, "arch", "", 1), i) for i in range(n)]
        wall(m, R, 0, box(x0, low, x1, order[0]), holes, .36)
        m.ledge(R, x0, x1, 0, .8, 0, .25)
        m.ledge(R, x0, x1, 7.9, .9, 0, .5)
        back = R.moved(z=-deep)
        holes = []
        for i in range(n):
            x = x0 + (i + .5) * step
            holes.append(opening(m, back, x, 2.0, (9.9, 5.6, "arch", "gable", 1), i))
            eye = disc(x, 19.3, 1.15, 5)
            m.relief(back, eye.difference(disc(x, 19.3, .85, 5)), 0, .18)
            m.buds(back.at([x, 19.3], .05), (.5, .6, .3))
        wall(m, back, 0, box(x0, order[0], x1, order[1]), holes, .4)
        for y, up in ((order[0], UP), (order[1], -UP)):
            q = R.at(np.array([[x0, y], [x1, y], [x1, y], [x0, y]]), np.array([.2, .2, -deep, -deep]))
            m.quads([q], [up], STONE)
        for x, way in ((x0, 1), (x1, -1)):
            # The sides of what stands before it.
            z = EAST_MIDDLE if (x - c0) * e < half + .1 else EAST_ENDS[e][2]
            q = F.at(np.array([[x, low], [x, low], [x, top], [x, top]]), np.array([EAST_ROW - deep, z, z, EAST_ROW - deep]))
            m.quads([q], [F.r * way], STONE)
        for i in range(n + 1):
            for q in (-.98, .98):
                x = x0 + i * step + q
                if x0 + .3 < x < x1 - .3:
                    column(m, R.at([x, order[0]], -.75), .58, order[1] - order[0])
            if 0 < i < n:
                pilaster(m, back, x0 + i * step, 1.9, *order, .25)
        wall(m, R, 0, box(x0, order[1], x1, top), [], .4)
        m.ledge(R, x0, x1, 22.8, .5, 0, .25)
        m.ledge(R, x0, x1, 24.7, 1.9, 0, 1.0)
        balustrade(m, R, x0, x1, top, 1.5, -.05, step)
    # The middle: a great door below, the gable above. Its columns stand on four broad piers.
    z, out = EAST_MIDDLE, 1.35
    C = F.moved(x=c0)
    F = C
    louvre_doors.arch(m, C, z=z)
    holes = [louvre_doors.way(), opening(m, F, 0, 3.4, (10.2, 8.2, "arch", "", 1), 0, z)]
    holes += [opening(m, F, q, 1.9, (2.6, 4.4, "arch", "", 1), 0, z) for q in (-8.95, 8.95)] + [opening(m, F, q, 1.8, (10.0, 5.0, "arch", "gable", 1), 0, z) for q in (-8.95, 8.95)]
    solid(-half, half, z, holes, louvre_doors.DEEP)
    for q in (-12.45, -5.5, 5.5, 12.45):
        P = F.moved(x=q, z=z + out)
        m.block(F, q - 1.32, q + 1.32, low, order[0], z, z + out)
        louvre_parts.around(m, P, 0, .8, .25, -1.32, 1.32, out)
        louvre_parts.around(m, P, 7.9, .9, .4, -1.32, 1.32, out)
        flat(m, Polygon([P.at([x, 0], v)[:2] for x, v in ((-1.32, 0), (1.32, 0), (1.32, -out), (-1.32, -out))]).buffer(0), order[0], STONE)
        for k in (-.68, .68):
            column(m, P.at([k, order[0]], -.72), .56, order[1] - order[0])
    m.block(F, -half, half, order[1], 24.7, z, z + out)
    m.quads([F.at(np.array([[-half, order[1]], [half, order[1]], [half, order[1]], [-half, order[1]]]), np.array([z, z, z + out, z + out]))], [-UP], STONE)
    m.ledge(F, -half - .4, half + .4, 24.7, 1.9, z + out, 1.0)
    pediment(m, F, 0, top, half + .9, 5.4, z + out + .2, 3.0)


# --- Roofs ----------------------------------------------------------------------------------------

def flat(m, shape, high, finish=LEAD):
    for g in shapely.get_parts(shape):
        if g.geom_type == "Polygon" and g.area > .5:
            t = shapely.get_coordinates(shapely.get_parts(shapely.constrained_delaunay_triangles(g))).reshape(-1, 4, 2)[:, :3]
            m.add(np.dstack([t, np.full(t.shape[:2], high)]), np.tile(UP, (len(t), 1)), finish)


def roof(m, shape, steps, wall_top, clip=None, glass=False):
    """steps: (distance from the edge, height). Cut along lines at the same distance from the edge; where the wing is
    too narrow for the next one, its top is flat. clip: where another roof goes on in its place."""
    left = lambda g: g if clip is None else g.difference(clip)
    far, high = np.array([(0.0, wall_top), *steps]).T
    cuts = sorted({*far[1:], *np.arange(1.5, far[-1], 1.5)})
    cuts = [c for i, c in enumerate(cuts) if c in far or min(abs(c - far)) > .7]
    # Small steps in the walls do not show in the roof: it follows a simpler outline, inside the walls.
    core = shape.simplify(2.2)
    for back in (0, .5, 1, 1.5, 2):
        calm = core.buffer(-back, join_style="mitre", mitre_limit=2)
        if calm.difference(shape).area < .01 * shape.length:
            break
    calm = calm.intersection(shape)
    flat(m, left(shape.difference(calm)), wall_top)
    edge, last = calm.boundary, calm
    for c in cuts:
        inner = calm.buffer(-c, join_style="mitre", mitre_limit=2).simplify(.05)
        for g in shapely.get_parts(left(last.difference(inner))):
            if g.geom_type != "Polygon" or g.area < .05:
                continue
            t = shapely.get_coordinates(shapely.get_parts(shapely.constrained_delaunay_triangles(g))).reshape(-1, 4, 2)[:, :3]
            z = np.interp(shapely.distance(shapely.points(t), edge), far, high)
            p = np.dstack([t, z])
            n = np.cross(p[:, 1] - p[:, 0], p[:, 2] - p[:, 0])
            n *= np.where(n[:, 2:] < 0, -1, 1) / np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9)
            for steep, finish in ((True, GLASS if glass else SLATE), (False, LEAD)):
                k = (n[:, 2] < (.95 if glass else .84)) == steep
                if k.any():
                    m.add(p[k], n[k], finish)
        last = inner
        if inner.is_empty:
            return
    flat(m, left(last), high[-1])


def pavilion(m, c, d, half, deep, foot, eave, top, kind):
    """Rises above the wings: four walls, and a tall roof of slate with a flat top."""
    c, d = np.array(c) - O, np.array(d) / np.hypot(*d)
    s = np.array([d[1], -d[0]])                    # to the front, seen with d to the right
    corners = [c - d * half + s * deep, c + d * half + s * deep, c + d * half - s * deep, c - d * half - s * deep]
    if (d[0] * -s[1] + d[1] * s[0]) < 0:
        corners.reverse()
    rich = kind == "great"
    ring = [*corners, corners[0]]
    for a, b in zip(ring[:-1], ring[1:]):
        F, l = between(a, b)
        holes = []
        n = 3
        w = l / n
        for i in range(n):
            x = (i - 1) * w * .92
            y = foot + (1.4 if eave - foot > 6 else 1.0)
            holes.append(opening(m, F, x, min(w * .42, 2.2), (y, min(eave - y - 2.6, 4.4), "arch", "" if rich else "flat", 1), i))
        wall(m, F, 0, box(-l / 2 - .02, foot - 1, l / 2 + .02, eave), holes, .36)
        for x in (-l / 2 + .7, -l / 6, l / 6, l / 2 - .7):
            if rich:
                # Women of stone carry the cornice.
                for e in (-.55, .55):
                    q = min(max(x + e, -l / 2 + .5), l / 2 - .5)
                    m.block(F, q - .4, q + .4, foot, foot + 1.0, 0, .75)
                    m.statue(F, q, foot + 1.0, .42, eave - foot - 2.4)
            else:
                pilaster(m, F, x, .9, foot + .3, eave - 1.4, .35)
        m.ledge(F, -l / 2 - .5, l / 2 + .5, eave - 1.4, 1.4, 0, 1.0)
        m.ledge(F, -l / 2 - .3, l / 2 + .3, foot - .5, .8, 0, .6)
        # Its gable, before the roof.
        g = l * (.30 if kind != "tall" else .2)
        a_ = np.linspace(-1, 1, 11)
        field = Polygon([(-g, eave), (g, eave), *[(g * q, eave + g * (.32 + .42 * (1 - q * q))) for q in a_[::-1]]]) if rich or kind == "small" else Polygon([(-g, eave), (g, eave), (g, eave + 2.6), (0, eave + 4.0), (-g, eave + 2.6)])
        m.relief(F, field, -2.2, .25)
        m.relief(F, field.difference(field.buffer(-.4, join_style="mitre")), .25, .65)
        room = (lambda q: g * (.32 + .42 * (1 - (q / g) ** 2)) - .6) if rich or kind == "small" else (lambda q: 3.4 - 1.4 * abs(q) / g)
        figures.pediment(m, F, g - .7, eave + .02, room, STONE, int(l * 3 + c[0]) % 11, .27, middle=("seated_gown",), version="tiny")
    # The roof bulges, or goes straight up.
    r = top - eave
    profile = {"great": [(0, 0), (.04, .22), (.12, .46), (.25, .69), (.42, .87), (.56, .95), (.56, 1.0)], "small": [(0, 0), (.07, .30), (.20, .62), (.38, .88), (.50, .96), (.50, 1.0)],
        "tall": [(0, 0), (.02, .06), (.10, .36), (.20, .70), (.30, .94), (.30, 1.0)]}[kind]
    ring = [np.array([c + (q - c) * (1.03 - t) for q in corners]) for t, _ in profile]
    for (p, (_, h0)), (q, (_, h1)) in zip(zip(ring[:-1], profile[:-1]), zip(ring[1:], profile[1:])):
        for i in range(4):
            j = (i + 1) % 4
            if h1 - h0 > .001:
                plane(m, [(*p[i], eave + r * h0), (*p[j], eave + r * h0), (*q[j], eave + r * h1), (*q[i], eave + r * h1)], SLATE if h1 < 1 else LEAD)
        for i in range(4):
            # Lead along the edges.
            e = np.array([[*p[i], eave + r * h0], [*q[i], eave + r * h1]])
            out = (p[i] - c) / np.hypot(*(p[i] - c))
            side = np.array([-out[1], out[0], 0]) * .22
            o3 = np.array([*out, .3]) * .1
            m.quads([[e[0] - side + o3, e[0] + side + o3, e[1] + side + o3, e[1] - side + o3]], [np.array([*out, .4])], LEAD)
    flat(m, Polygon(ring[-1]), top)
    for i in range(4):
        F, l = between(ring[-1][i], ring[-1][(i + 1) % 4])
        teeth = [box(x - .05, top, x + .05, top + .9) for x in np.arange(-l / 2 + .2, l / 2, .55)]
        m.relief(F, shapely.union_all([box(-l / 2, top + .55, l / 2, top + .66), *teeth]), -.04, .04, LEAD, back=True)
    if kind == "tall":
        for e in (-1, 1):
            at_ = c + d * half * .52 * e
            G_ = Frame((*at_, 0), (*s, 0))
            m.block(G_, -1.1, 1.1, eave + 2, top + 1.6, -2.4, 2.4)
            m.ledge(G_, -1.4, 1.4, top + 1.2, .6, 2.4, .3)


def arcade(m, shape, top=11.0):
    """The open walk before the wings of the Cour Napoleon, with statues of famous men on it."""
    k = np.array(orient(shape.minimum_rotated_rectangle, 1.0).exterior.coords)
    middle = np.array(at((651275, 6862535)))[0]
    sides = [(k[i], k[i + 1]) for i in range(4)]
    a, b = min((q for q in sides if np.hypot(*(q[1] - q[0])) > 20), key=lambda q: np.hypot(*((q[0] + q[1]) / 2 - middle)))
    F, l = between(a, b)
    deep = min(np.hypot(*(q[1] - q[0])) for q in sides)
    n = int(round(l / 5.1))
    s = l / n
    holes = []
    for i in range(n):
        x = -l / 2 + (i + .5) * s
        q = round_top(3.1, 7.2, x, -.02, 6)
        holes.append(q)
        m.relief(F, q.buffer(.3).difference(q).intersection(box(x - 3, 3.5, x + 3, 9)), 0, .15)
        m.relief(F, Polygon([(x - .18, 7.16), (x + .18, 7.16), (x + .28, 7.72), (x - .28, 7.72)]), 0, .3)
    for z, turn in ((0.0, False), (-.95, True)):
        G_ = F.moved(z=z)
        m.relief(G_, box(-l / 2, -1.5, l / 2, 9.6).difference(shapely.union_all(holes)), -.95 if not turn else 0, 0, STONE, front=not turn, sides=not turn)
    back = Frame(F.at([0, 0], -.95), -F.n)
    m.relief(back, shapely.transform(box(-l / 2, -1.5, l / 2, 9.6).difference(shapely.union_all(holes)), lambda c: c * [-1, 1]), -.01, 0, STONE, sides=False)
    for i in range(n + 1):
        x = min(max(-l / 2 + i * s, -l / 2 + .5), l / 2 - .5)
        for y0, y1 in ((0, 8.0),):
            m.block(F, x - .5, x + .5, y0, y0 + 1.2, 0, .75)
            m.lathe(F.at([x, 1.2], .38), [(.36, 0), (.3, .25), (.3, 5.6), (.42, 6.5), (.45, 6.8)], 10)
        m.block(F, x - .55, x + .55, top - .1, top + 1.4, -1.0, .2)
        m.saint(F, x, top + 1.4, -.4, 3.0, i)
    m.ledge(F, -l / 2, l / 2, 8.0, 1.5, 0, .75)
    m.block(F, -l / 2, l / 2, 9.4, top, -deep, 0)
    balustrade(m, F, -l / 2, l / 2, top, 1.2, 0, s)
    ceiling = np.array([F.at([-l / 2, 9.4], -deep), F.at([l / 2, 9.4], -deep), F.at([l / 2, 9.4], 0.0), F.at([-l / 2, 9.4], 0.0)])
    m.quads([ceiling], [-UP], STONE)
    m.quads([ceiling[::-1] + UP * (top - 9.4)], [UP], LEAD)
    for e in (-1, 1):
        E = Frame(F.at([e * l / 2, 0], -deep / 2), F.r * e)
        m.relief(E, box(-deep / 2, -1.5, deep / 2, top), -.6, 0)
    stands = lambda x, w, z0, z1: Polygon(F.at(np.array([[x - w, 0], [x + w, 0], [x + w, 0], [x - w, 0]]), np.array([z1, z1, z0, z0]))[:, :2]).buffer(0)
    return [stands(-l / 2 + i * s, 1.0, -.95, .75) for i in range(n + 1)] + [stands(e * (l / 2 - .3), .3, -deep, 0) for e in (-1, 1)]


def passage(m, a, b, w, high):
    """The inside of a gate: its walls and its vault."""
    a, b = np.array(a), np.array(b)
    d = (b - a) / np.hypot(*(b - a))
    s = np.array([-d[1], d[0]])
    c = shapely.get_coordinates(round_top(w, high, 0, -1.5, 8).exterior)
    c = np.array(sorted({(round(x, 4), round(y, 4)) for x, y in c if y > -1.4}, key=lambda q: np.arctan2(q[1] - 1, q[0])))
    c = np.vstack([[w / 2, -1.5], c, [-w / 2, -1.5]])
    p, q = [np.column_stack([o + s * c[:, :1], c[:, 1]]) for o in (a, b)]
    n = np.column_stack([-(s * c[:, :1]) / (w / 2) * (1.0), np.where(c[:, 1] > high - 1.5 - w / 2, -(c[:, 1] - (high - 1.5 - w / 2)) / (w / 2), 0)])
    n /= np.linalg.norm(n, axis=1)[:, None]
    m.quads(np.stack([p[:-1], p[1:], q[1:], q[:-1]], axis=1), np.stack([n[:-1], n[1:], n[1:], n[:-1]], axis=1), STONE)
    # The same from outside, a little larger. Only what faces the sun throws a shadow: through a slit in the roof it shone right into the gate.
    p, q = p - n * .06, q - n * .06
    m.quads(np.stack([q[:-1], q[1:], p[1:], p[:-1]], axis=1), -np.stack([n[:-1], n[1:], n[1:], n[:-1]], axis=1), STONE)


def arch(m, shape):
    """The Arc du Carrousel: three ways through, eight columns of red marble, a chariot on top."""
    k = np.array(orient(shape.minimum_rotated_rectangle, 1.0).exterior.coords)
    c = k[:4].mean(axis=0)
    e = max(((k[1] - k[0]), (k[2] - k[1])), key=lambda q: np.hypot(*q))
    e = e / np.hypot(*e)
    half, deep = 9.0, 2.9
    ways = [round_top(4.4, 8.2, 0, -1.5, 8)] + [round_top(2.7, 5.8, x, -1.5, 6) for x in (-5.6, 5.6)]
    body = box(-half, -1.5, half, 10.6).difference(shapely.union_all(ways))
    for n in (np.array([e[1], -e[0]]), np.array([-e[1], e[0]])):
        F = Frame((*c, 0), (*n, 0)).moved(z=deep)
        m.relief(F, body, -deep, 0)
        for q in ways:
            m.relief(F, q.buffer(.3).difference(q).intersection(box(-9, 1, 9, 9)), 0, .12)
        for x in (-7.9, -3.2, 3.2, 7.9):
            m.block(F, x - .7, x + .7, -1.5, 1.6, 0, 1.6)
            column(m, F.at([x, 1.6], .85), .45, 7.4, CLAY)
            m.block(F, x - .6, x + .6, 9.0, 10.6, 0, 1.5)
            m.block(F, x - .5, x + .5, 11.6, 12.0, 0, 1.3)
            m.saint(F, x, 12.0, .7, 2.3, int(x + 9))
        for x in (-5.6, 5.6):
            m.relief(F, box(x - 1.5, 6.0, x + 1.5, 8.3), 0, .1)
            m.buds(F.at([[x - .7, 7.1], [x, 7.2], [x + .7, 7.1]], .12), (.3, .3, .8))
        m.ledge(F, -half, half, 10.6, 1.0, 0, 1.0)
        m.relief(F, box(-half + .6, 11.6, half - .6, 14.4), -deep, -.4)
        m.ledge(F, -half + .5, half - .5, 14.2, .5, -.4, .4)
        E = Frame((*c, 0), (*(e if n @ [e[1], -e[0]] > 0 else -e), 0)).moved(z=half)
        m.relief(E, box(-deep, -1.5, deep, 10.6), -.4, 0)
        m.ledge(E, -deep, deep, 10.6, 1.0, 0, 1.0)
        m.relief(E, box(-deep + .4, 11.6, deep - .4, 14.7), -1.0, -.6)
    flat(m, Polygon([c + e * x * (half + .8) + np.array([-e[1], e[0]]) * y * (deep + .8) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))]).buffer(0), 11.6, STONE)
    flat(m, Polygon([c + e * x * (half - .6) + np.array([-e[1], e[0]]) * y * (deep - .3) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))]).buffer(0), 14.7, STONE)
    # Four horses, a chariot and its driver.
    F = Frame((*c, 0), (e[1], -e[0], 0))
    for x in (-2.1, -.7, .7, 2.1):
        m.buds(F.at([[x, 16.6], [x, 17.3], [x, 17.9]], [[0.2], [1.3], [1.75]][0][0] + np.array([0, .9, 1.35])), np.array([[.42, 1.15, .6], [.28, .4, .75], [.2, .45, .25]]), BRONZE)
        for z in (-.6, 1.0):
            for q in (-.2, .2):
                m.lathe(F.at([x + q, 14.7], z), [(.09, 0), (.13, 1.5)], 5, BRONZE)
    m.block(F, -.9, .9, 15.4, 16.6, -2.4, -1.2, BRONZE)
    m.statue(F, 0, 15.6, -1.8, 2.9, BRONZE)
    long = lambda x, w: LineString([c + e * x - F.n[:2] * 6, c + e * x + F.n[:2] * 6]).buffer(w / 2, cap_style="flat")
    return shape.minimum_rotated_rectangle.difference(shapely.union_all([long(0, 4.4), long(5.6, 2.7), long(-5.6, 2.7)]))


CLAY, BRONZE = 11, 12


# --- All of it ------------------------------------------------------------------------------------

def survey():
    """The ground plans of the survey, by the ends of their names."""
    wanted = {**{v: k for k, v in WINGS.items()}, **{k: k for k in ARCADES}}
    out, near = {}, []
    for g, p in sources.layer("batiment"):
        name = p["cleabs"][-16:]
        for poly in g["coordinates"] if g["type"] == "MultiPolygon" else [g["coordinates"]]:
            q = Polygon([c[:2] for c in poly[0]], [[c[:2] for c in r] for r in poly[1:]])
            if name in wanted:
                out[wanted[name]] = shapely.transform(q, lambda c: c - O).buffer(0)
            elif p["nature"] == "Arc de triomphe" and q.distance(Point(651058.5, 6862617.5)) < 5:
                out["arch"] = shapely.union(out.get("arch", Polygon()), shapely.transform(q, lambda c: c - O))        # the survey has its halves
    return out


def pieces(plan):
    """The wings, cut into the pieces of PIECES. Small holes are the middles of pavilions; the big ones are courts."""
    wings = {}
    for k in WINGS:
        g = plan[k].buffer(.06, join_style="mitre")
        wings[k] = Polygon(g.exterior, [r for r in g.interiors if Polygon(r).area > 500 or k == "richelieu" and Polygon(r).area > 400])
    out, taken = {}, {k: [] for k in WINGS}
    for name, (wing, shape, _, _) in PIECES.items():
        if shape is None:
            g = wings[wing].difference(shapely.union_all(taken[wing])) if taken[wing] else wings[wing]
        else:
            g = wings[wing].intersection(Polygon(shape))
            g = g.difference(shapely.union_all(taken[wing])) if taken[wing] else g
            taken[wing].append(Polygon(shape))
        out[name] = shapely.union_all([q for q in shapely.get_parts(g) if q.geom_type == "Polygon" and q.area > 12])
    return wings, out


def style_of(name, mid, n, court):
    """Which kind of front stands there. n: the direction it looks to."""
    river, street, east = n @ [-.34, -.94] > .75, n @ [.447, .894] > .8, n @ [.94, -.34] > .75
    if court == "carree":
        return "court_west" if name == "west_wing" else "court"
    if court:
        return "plain"
    if name == "carree":
        if n @ [.955, -.30] > .8 and LineString(EAST).distance(Point(mid)) < 4:          # not the short sides of what stands out of the other fronts
            return "colonnade"
        u, v = louvre_parts.where(mid)
        return "saint_honore" if v > 60 and u < 61 else "tall_order"
    if name == "west_wing":
        return "empire"
    if name in ("gallery", "east_end"):
        return "gallery"
    if name in ("gates_east", "gates_west"):
        return "gates" if river else "empire"
    if name == "flore":
        return "flore"
    if name == "sessions":
        return "gates"
    if name == "marsan":
        return "rivoli"
    if name in ("richelieu", "library") and street:
        return "rivoli_east"
    return "empire"


def lowest(at, a, b):
    """How far down a wall must reach, m from GROUND: there are moats and light wells along the palace."""
    d = (b - a) / max(np.hypot(*(b - a)), .01)
    s = np.arange(0, np.hypot(*(b - a)) + .5, 1.0)[:, None, None]
    q = a + d * s + np.array([d[1], -d[0]]) * np.array([.3, 1.2, 2.5])[None, :, None]
    return float(np.clip(at(q.reshape(-1, 2) + O).min() - GROUND - .8, -8.0, -1.5))


def build(at):
    """Triangles (Lambert 93, m above the sea), normals, finishes, the part each belongs to, and what stands on the ground.
    at: gives the height of the ground at points."""
    plan = survey()
    plan["carree"] = louvre_doors.straighten(plan["carree"])
    wings, parts = pieces(plan)
    full = parts
    parts = {k: g.difference(louvre_parts.ZONE) for k, g in parts.items()}
    whole = shapely.union_all(list(wings.values()), grid_size=.01).difference(louvre_parts.ZONE)
    cut = louvre_parts.ZONE.boundary.buffer(.05)
    m = Model()
    F, _ = between(*EAST)
    colonnade_ = Polygon([F.at([louvre_doors.MIDDLE + x, 0], z)[:2] for x, z in ((-15, -3.5), (15, -3.5), (15, 2), (-15, 2))])
    tree = {k: shapely.prepared.prep(g.buffer(.05)) for k, g in parts.items()}
    where = lambda q: next((k for k, g in tree.items() if g.contains(Point(q))), None)
    for g in shapely.get_parts(whole):
        g = orient(g.simplify(.75), 1.0)
        for r, ring in enumerate((g.exterior, *g.interiors)):
            court = "" if r == 0 else ("carree" if ring.length > 400 and Polygon(ring).area > 9000 else "small")
            c = np.array(ring.coords)
            # Cut where the pieces change.
            for a, b in zip(c[:-1], c[1:]):
                l = np.hypot(*(b - a))
                if l < .1:
                    continue
                d = (b - a) / l
                n = np.array([d[1], -d[0]])
                door = louvre_doors.front_at(a, b)
                if door:
                    m.part = PARTS.index("carree")
                    louvre_doors.front(m, door, PIECES["west_wing" if door in ("clock", "west") else "carree"][2], lowest(at, a, b))
                    continue
                if colonnade_.contains(Point((a + b) / 2)) and abs(n @ between(*EAST)[0].n[:2]) < .5:
                    continue                    # the sides of the piers under its columns
                if cut.contains(LineString([a, b])):
                    # Against one of the gates: a bare wall.
                    name = where((a + b) / 2 - n * 1.2) or "marsan"
                    m.part = PARTS.index(PIECES[name][0])
                    F, _ = between(a, b)
                    m.relief(F, box(-l / 2, -1.5, l / 2, PIECES[name][2]), -.02, 0, sides=False)
                    continue
                t = np.linspace(0, l, max(int(l), 1) * 2 + 1)
                names = [where(a + d * (q0 + q1) / 2 - n * 1.2) for q0, q1 in zip(t[:-1], t[1:])]
                start = 0
                for i in range(1, len(names) + 1):
                    if i < len(names) and (names[i] == names[start] or names[i] is None or (t[i] - t[start]) < 3 or l - t[i] < 3):
                        continue
                    name = names[start] or next((q for q in names if q), None) or "richelieu"
                    p, q = a + d * t[start], a + d * t[i]
                    start = i
                    m.part = PARTS.index(PIECES[name][0])
                    kind = style_of(name, (p + q) / 2, n, court)
                    if kind == "colonnade":
                        continue
                    u, v = louvre_parts.where((p + q) / 2)
                    if name == "carree" and not court and np.hypot(*(q - p)) > 14 and (v > 60 or v < -60 and abs(u) > 55 and np.hypot(*(q - p)) < 25) and abs(n @ louvre_parts.CARREE.V) > .9:
                        louvre_parts.on_the_street(m, p, q, PIECES[name][2], [], lowest(at, p, q))
                        continue
                    front(m, p, q, kind, PIECES[name][2], (), lowest(at, p, q), len(m.p))
    m.part = PARTS.index("carree")
    colonnade(m, *(np.array(q) for q in EAST), PIECES["carree"][2], lowest(at, *(np.array(q) for q in EAST)))
    louvre_parts.gables(m, PIECES["carree"][2])
    louvre_doors.draw(m)
    for name, g in parts.items():
        wing, _, top, steps = PIECES[name]
        m.part = PARTS.index(wing)
        # The roofs beside the Pavillon de Rohan go on into its own.
        roof(m, full[name], steps, top, louvre_parts.ZONE) if name in ("marsan", "richelieu") else roof(m, g, steps, top, glass=name == "sphinx")
        # Where a higher piece meets a lower one, its wall shows.
        inner = g.boundary.difference(whole.boundary.buffer(.3))
        for q in shapely.get_parts(shapely.line_merge(inner) if inner.geom_type == "MultiLineString" else inner):
            if q.geom_type == "LineString":
                c = np.array(q.coords)
                for a, b in zip(c[:-1], c[1:]):
                    F, l = between(a, b)
                    if l > .3:
                        m.relief(F, box(-l / 2, 12, l / 2, top), -.01, 0, STONE, back=True, sides=False)
    for name, (c, d, half, deep, wing, eave, top, kind) in PAVILIONS.items():
        m.part = PARTS.index(wing)
        foot = {"flore": 21.0, "marsan": 22.0, "clock": 25.0}.get(name, 25.6)
        pavilion(m, c, d, half, deep, foot, eave, top, kind)
    piers = [louvre_parts.draw(m, PARTS.index)]
    for k in ARCADES:
        m.part = PARTS.index("denon" if plan[k].centroid.y < 0 else "richelieu")
        piers += arcade(m, plan[k])
    m.part = PARTS.index("arch")
    gate = arch(m, plan["arch"])
    p, n, f, k = (np.concatenate(q) for q in (m.p, m.n, m.f, m.k))
    ok = np.linalg.norm(np.cross(p[:, 1] - p[:, 0], p[:, 2] - p[:, 0]), axis=1) > 1e-7
    p, n, f, k = p[ok], n[ok], f[ok], k[ok]
    ways = [LineString([a - (b - a) * .3, b + (b - a) * .3]).buffer(w / 2 + .05, cap_style="flat") for a, b, w in [(a, b, louvre_doors.WIDE) for a, b in louvre_doors.passages()] + [(np.array(a) - O, np.array(b) - O, w - .1) for a, b, w in PASSAGES]]
    ground = shapely.union_all([whole, *piers]).difference(shapely.union_all(ways))
    lift = lambda g: shapely.transform(g, lambda c: c + O)
    return p + [*O, GROUND], n, f, k, lift(ground), lift(gate)


import louvre_parts          # at the end, because these use what stands above
import louvre_doors

USES = (louvre_parts, louvre_doors)

if __name__ == "__main__":
    import time
    t0 = time.time()
    area = (650600, 6862200, 651700, 6862900)
    heights = sources.heights("MNT", area)
    p, n, f, k, ground, _ = build(lambda q: heights[((area[3] - q[:, 1]) * 2).astype(int), ((q[:, 0] - area[0]) * 2).astype(int)])
    print("%d triangles in %.1f s" % (len(p), time.time() - t0), {PARTS[i]: int((k == i).sum()) for i in range(len(PARTS))}, "top", p[..., 2].max() - GROUND, "ground %.0f m2" % ground.area)
