"""The MA 51 of the Paris metro, the articulated train of line 10: built in 1951 and 1952 for line 13, rebuilt from 1974 on, in the blue and white that it wore in 1984.

  blender --background --python tools/blender/ma51.py -- <out dir> [--preview dir] [--shots a,b]

An element has three bodies on four bogies: two of them stand below the joints. A train has two elements, nose to nose. There are three models instead of two: "motor", the end of a train, "trailer", the
short body in the middle of an element, and "inner", an end whose cab became a room for passengers in 1972, because the two elements were never parted again. Every bogie belongs to one of the long
bodies, and "trailer" has none. The joints lie as far from the middle of each body as its bogies (5 m), so Trains can lay every body on the track by these two points, as it does with the cars of the others.
What is not said here is in mp73.py: read that first.

Measured on 2027-01-01 in photos of the element E.010 and of a model (research folder, Metro/MA 51, Notes.md). The doors lie up to 0.3 m beside their real places, so that all three bodies can have them
at the same ones: the game knows a single list for a kind of train.
"""
import math
import os
import sys

import numpy as np
from mathutils import Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import carkit as kit
import mp73 as M
from mp73 import BLIND, BLUE, BUMPER, CAB, DIGIT, DIGITS, FLOOR, GLASS, HEAD, HUB, LETTER, PAINT, RUBBER, SEAT, STEEL, TAIL, TUBE, UNDER, VENT, WALL, WHITE, Shape, figure, frame, round_ring

BACKS = 31                     # Orange red, the backs of some of the seats.
M.LOOKS.update({k: ((.3, .3, .3), 0, .5) for k in range(24, BACKS)})
M.LOOKS[BACKS] = ((.45, .09, .03), 0, .6)
WHERE = 60                     # From here on: the names on the blind, in the order of Trains.ENDS.
ENDS = {8: "BOULOGNE\nPONT DE ST CLOUD", 9: "GARE\nD'AUSTERLITZ"}

END, NOSE = 4.84, 8.31         # from the middle between the bogies to the wall before the joint, and to the nose
M.END, M.NOSE = END, NOSE
M.DOORS = (-3.35, 0.0, 3.35)
DRIVER = 6.35                  # The driver's door is as wide as the others.
M.DOOR_LO, M.DOOR_HI = 1.17, 3.11
M.PANE_W, M.PANE_LO, M.PANE_HI = 1.20, 2.11, 2.97
M.LIT_W, M.LIT_LO, M.LIT_HI = .37, 2.13, 2.97
M.BAR_Z = 2.74
M.GUTTER = False
M.CAB_DOOR = None
M.MF67, M.AXLES, M.WHEEL_R = True, (-6.15, -3.85, 3.85, 6.15), .43
M.ROOM_END = 5.62              # the wall behind the driver
M.NUMBERS, M.NUMBER_Y, M.NUMBER_Z, M.NUMBER_PART = ("E.0", ""), 7.28, 1.44, HUB
M.PITCH = 10.0
M.KIND = "ma51"
# From the wall to the middle of the roof: a round edge, the shelf of the scoops, and a step up to the top.
M.ROOF = [(1.21, 3.20), (1.21, 3.30), (1.195, 3.37), (1.155, 3.41), (1.08, 3.432), (.885, 3.442), (.88, 3.505), (.83, 3.542), (.42, 3.556), (0, 3.56)]
SHELF = 6                      # So many of its points lie before the step.

HALF = 1.12                    # Half the width of the front,
BEND = 5.60                    # from here on the cab gets narrower,
ROUND = .38                    # and this is how round its corners are.
BOW = .035
CAB_END = NOSE - BOW - ROUND
FLAT = HALF - ROUND
U = FLAT + ROUND * math.pi / 2         # Half the width, measured along the front.
TOP = 3.30                     # So high the front goes at its corners.
BOX = [(.72, TOP), (.70, 3.43), (.69, 3.475), (.655, 3.52), (.60, 3.543), (.30, 3.555), (0, 3.558)]     # What rises between the two shelves, seen from ahead,
BOX_BACK = [(.885, TOP), (.885, 3.442), (.88, 3.49), (.865, 3.52), (.83, 3.542), (.42, 3.556), (0, 3.56)]        # and where the roof goes on.
M.TAPER, M.CAB_END, M.FLOOR_END = BEND, CAB_END, CAB_END - .005


def squeezed(s):
    """Draws in the cab: everything above the wheels ahead of BEND."""
    for o in s:
        o.verts = [(x * (1 - (1 - HALF / M.HALF) * min((y - BEND) / (CAB_END - BEND), 1)), y, z) if y > BEND and z > .9 else (x, y, z) for x, y, z in o.verts]


def around(u):
    """A place along the front: its x, and how far behind the middle it lies."""
    a = abs(u)
    if a <= FLAT:
        return u, BOW * (u / HALF) ** 2
    t = min((a - FLAT) / ROUND, math.pi / 2)
    x = FLAT + ROUND * math.sin(t)
    return math.copysign(x, u), BOW * (x / HALF) ** 2 + ROUND * (1 - math.cos(t))


def off(d):
    """The front, or a place so far before it, square to it at the corners too."""
    def place(u, z):
        x, back = around(u)
        t = min(max((abs(u) - FLAT) / ROUND, 0), math.pi / 2)
        return x + math.copysign(d * math.sin(t), u), NOSE - back + d * math.cos(t), z
    return place


face = off(0)


def doors(cab_end):
    return M.DOORS + ((DRIVER,) if cab_end else ())


def windows(cab_end):
    return [(-4.45, .28), (-1.675, M.PANE_W), (1.675, M.PANE_W)] + ([(4.85, M.PANE_W), (7.50, .30)] if cab_end else [(4.45, .28)])


draw_leaves = M.leaves


def leaves(s, g, side, y):
    """The driver's door is for the driver alone: no mark moves it."""
    marks = M.MARKS
    if y == DRIVER:
        M.MARKS = dict.fromkeys(marks, 0)
    draw_leaves(s, g, side, y)
    M.MARKS = marks


def bent(ring, step=.07):
    """With more points along the front, so that it follows the round corners."""
    out = []
    for (u, z), (a, b) in zip(ring, ring[1:] + ring[:1]):
        n = max(int(math.ceil(abs(a - u) / step)), 1)
        out += [(u + (a - u) * k / n, z + (b - z) * k / n) for k in range(n)]
    return out


def screens(n):
    rings = [frame(0, 1.15, 2.12, 2.945, .08, n)] + [frame(side * 1.018, .605, 2.12, 2.945, .09, n) for side in (-1, 1)]
    return [bent(r) for r in rings] if n > 1 else rings


def nose(s, g, level, lit):
    """The front. lit: whether it is the end of a train, with its lamps and its blind."""
    ahead = (0, 1, 0)
    box = BOX if level == 0 else [BOX[0], BOX[2], BOX[4], BOX[6]]
    board = frame(0, 1.09, 3.03, 3.335, .05 if level == 0 else 0, 4 if level == 0 else 0)
    inner = [(x - (.014 if i > 2 else 0) * (x > 0), z - (.014 if i > 3 else 0)) for i, (x, z) in enumerate(BOX)] if level == 0 else box
    outline = [(U, M.FOOT), (U, TOP), *inner, *[(-x, z) for x, z in inner[-2::-1]], (-U, TOP), (-U, M.FOOT)]
    panes = screens(4 if level == 0 else (1 if level == 1 else 0))
    lines = [] if level == 2 else [[(-U, z), (U, z), (U, z + .001), (-U, z + .001)] for z in (1.98,)]
    n = {0: 7, 1: 3, 2: 1}[level]
    upright = [[(w * q, M.FOOT), (w * q + .0005, M.FOOT), (w * q + .0005, TOP), (w * q, TOP)] for w in (-1, 1) for q in (FLAT + (U - FLAT) * k / n for k in range(n))]
    s.plate([(outline, PAINT)] + [(r, PAINT) for r in lines + upright] + [(r, None if level == 0 else GLASS) for r in panes] + [(board, None if level == 0 else VENT)], face, ahead,
            (.25, .3) if level == 0 else None)
    # What rises above it goes on into the roof, with a soft edge around its front.
    back = BOX_BACK if level == 0 else [BOX_BACK[0], BOX_BACK[2], BOX_BACK[4], BOX_BACK[6]]
    rows = [[face(*p) for p in inner], [off(-.016)(*p) for p in box], [(x, CAB_END, z) for x, z in back]] if level == 0 else [[face(*p) for p in box], [(x, CAB_END, z) for x, z in back]]
    for side in (-1, 1):
        for a, b in zip(rows, rows[1:]):
            for i in range(len(a) - 1):
                p = [(side * q[0], q[1], q[2]) for q in (a[i], a[i + 1], b[i + 1], b[i])]
                flat = i >= len(a) - 3
                s.quad(*p, (side * (.1 if flat else 1), .2, 1 if flat else .05), BUMPER if b is rows[-1] and flat and level < 2 else BLUE)
        # The round edge of the roof runs around the corner, and behind it lies the shelf.
        edge = [(M.HALF - x, z) for x, z in M.ROOF[1:SHELF - 1]]
        edge = edge if level == 0 else [edge[0], edge[1], edge[3]]
        line = [U - (U - FLAT) * k / n for k in range(n + 1)] + [.69]
        rings = []
        for u in line:
            t = min(max((abs(u) - FLAT) / ROUND, 0), math.pi / 2)
            x, back_by = around(u)
            rings.append([(side * (x - d * math.sin(t)), NOSE - back_by - d * math.cos(t), z) for d, z in edge])
        for a, b in zip(rings, rings[1:]):
            for i in range(len(edge) - 1):
                c = Vector(a[i])
                s.quad(a[i], b[i], b[i + 1], a[i + 1], (c.x - side * .6, c.y - CAB_END + .1, .3 + 1.2 * i / len(edge)), BLUE)
        fan = [(side * (M.ROOF[SHELF - 2][0] * HALF / M.HALF), CAB_END, M.ROOF[SHELF - 2][1])] + [r[-1] for r in rings]
        fan = [p for p, q in zip(fan, fan[1:] + [(9, 9, 9)]) if (Vector(p) - Vector(q)).length > .002]
        s.add([(side * .66, CAB_END, M.ROOF[SHELF - 2][1])] + fan, [(0, i, i + 1) if side < 0 else (0, i + 1, i) for i in range(1, len(fan))], BLUE)
        # The plate at the corner, which carries the number of the cab.
        r = bent([(side * u, z) for u, z in ((.76, .86), (1.06, .86), (1.06, 1.345), (.76, 1.345))], .06 if level == 0 else .1)
        s.plate([(r, BUMPER)], off(.030), ahead, (.06, 2))
        if level < 2:
            s.edge(r, off(.030), off(-.03), BUMPER, inwards=False)
    # The ribs of the bumper between them, and behind it what keeps the element together.
    if level == 0:
        for k in range(4):
            ring = [(x, z) for z in (1.118 + .056 * k, 1.162 + .056 * k) for x in ((-.77, .77) if z < 1.13 + .056 * k else (.77, -.77))]
            s.plate([(ring, BUMPER)], off(.045), ahead, (.2, 1))
            s.edge(ring, off(.045), off(-.01), BUMPER, inwards=False)
        s.plate([([(-.78, 1.02), (.78, 1.02), (.78, 1.345), (-.78, 1.345)], UNDER)], off(.006), ahead, (.2, 1))
    else:
        s.plate([([(-.78, 1.10), (.78, 1.10), (.78, 1.345), (-.78, 1.345)], BUMPER)], off(.040), ahead)
    s.box((0, NOSE - .30, .84), (1.9, .30, .26), UNDER)
    if lit:
        s.box((0, NOSE - .06, .74), (.44, .50, .40), BUMPER if level == 0 else UNDER)            # the coupling
        if level == 0:
            s.spin([(0, .13), (.02, .13), (.02, .09), (-.05, .07), (-.05, 0)], (-.10, NOSE + .19, .74), (0, 1, 0), 16, [HUB, HUB, UNDER, UNDER])
            s.box((.12, NOSE + .20, .74), (.10, .05, .24), HUB)
            s.spin([(-.34, .0), (-.34, .065), (.34, .065), (.34, 0)], (0, NOSE + .10, 1.01), (1, 0, 0), 12, BUMPER)
    # In a photo of 1993 the large lower ones shine red at the end of a train, and on the model of the museum the small upper ones are yellow.
    lamps = [(side * .80, 1.95, .050, HEAD) for side in (-1, 1)]
    signals = [(side * .80, 1.73, .074, TAIL) for side in (-1, 1)]
    if level:
        if lit:
            for x, z, r, part in lamps + signals:
                s.plate([(round_ring(x, z, r, 6), part)], off(.012), ahead)
        return
    for x, z, r, part in lamps + signals + [(side * .83, 3.20, .050, VENT) for side in (-1, 1)]:
        part = part if lit else VENT
        disc, rim = round_ring(x, z, r, 18), round_ring(x, z, r + .016, 18)
        s.plate([(rim, STEEL if z < 2 else BLUE), (disc, None)], off(.020), ahead)
        s.edge(rim, off(.020), off(-.004), STEEL if z < 2 else BLUE, inwards=False)
        s.edge(disc, off(.020), off(.004), STEEL)
        s.plate([(disc, part)], lambda u, v: off(.016 - 1.6 * ((u - x) ** 2 + (v - z) ** 2))(u, v), ahead, (.035, .035))
    k = len(s.verts)
    figure(s, "RATP", (0, face(0, 1.74)[1] + .004, 1.74), ahead, .185, 1.08, WHITE, bold=.45)
    s.verts[k:] = [(x - .30 * (z - 1.74), y, z) for x, y, z in s.verts[k:]]
    for side in (-1, 1):                                                       # D. and two figures
        u = side * .91
        x, y, _ = off(.034)(u, 1.22)
        t = (abs(u) - FLAT) / ROUND
        out = (side * math.sin(t), math.cos(t), 0)
        along = Vector((math.cos(t), -side * math.sin(t), 0)) * -1              # from letter to letter, as one reads them from ahead
        for i, text in enumerate("D."):
            figure(s, text, Vector((x, y, 1.22)) + along * (-.078 + .046 * i), out, .105, .8, LETTER, bold=.2)
        for i in (0, 1):
            for d in range(10):
                figure(s, str(d), Vector((x, y, 1.22)) + along * (.018 + .058 * i), out, .105, .8, LETTER, DIGITS + 10 * (i + 3) + d, .2)
    # The blind behind its pane: where the train goes, and its number.
    s.edge(board, off(0), off(-.03), RUBBER)
    s.plate([(board, VENT)], off(-.03), ahead)
    g.plate([(board, GLASS)], off(-.006), ahead)
    if lit:
        at = lambda x: face(x, 3.2)[1] - .027
        s.plate([(frame(.16, .70, 3.055, 3.31, .01, 1), RUBBER)], off(-.0285), ahead)
        for which, name in ENDS.items():
            for j, word in enumerate(name.split("\n")):
                size = .125 if j == 0 or len(word) < 14 else .10
                figure(s, word, (.16, at(.16), 3.245 - .125 * j), ahead, size, min(.9, .64 / (.62 * size * len(word))), BLIND, WHERE + which, .3)
        for i in range(3):
            for d in range(10):
                x = -.245 - i * .105
                figure(s, str(d), (x, at(x), 3.18), ahead, .215, .62, DIGIT, DIGITS + 10 * i + d)
    # The frames of the panes, and the wiper.
    for r, wide in zip(screens(4), [bent(frame(0, 1.19, 2.10, 2.965, .095, 4))] + [bent(frame(w * 1.018, .645, 2.10, 2.965, .105, 4)) for w in (-1, 1)]):
        s.plate([(wide, WHITE), (r, None)], off(.006), ahead, (.08, .3))
        s.edge(wide, off(.006), off(-.002), WHITE, inwards=False)
        s.edge(r, off(.006), off(-.05), RUBBER)
        g.plate([(r, GLASS)], off(-.014), ahead, (.07, .4))
    if lit:
        s.tube([(.40, NOSE + .012, 2.07), (.26, NOSE + .010, 2.36)], .010, STEEL, 5)
        s.tube([(.30, NOSE + .010, 2.20), (.22, NOSE - .004, 2.66)], .009, RUBBER, 5)
        for x, low in ((-.52, .30), (-.40, .24), (.36, .28), (.50, .36)):
            s.tube(kit.smooth_line([(x, NOSE - .2, .98), (x, NOSE + .03, .84), (x * .97, NOSE + .05, low + .2), (x * .88, NOSE - .10, low)], 4), .022, RUBBER, 6)


def roof(s, cab_end, level):
    """A flat top one step above its edges. In the step lies a duct for the air, behind ribs."""
    front = CAB_END if cab_end else END
    pick = {0: range(10), 1: (0, 1, 3, 5, 6, 7, 9), 2: (0, 5, 9)}[level]
    half = [M.ROOF[i] for i in pick]
    line = half + [(-x, z) for x, z in half[-2::-1]]
    steps = [-END, *([-2.4, 0, 2.4] if level == 0 else []), *([BEND, 6.9] if cab_end else []), front]
    for a, b in zip(steps, steps[1:]):
        for (x0, z0), (x1, z1) in zip(line, line[1:]):
            low, high = min(z0, z1), max(z0, z1)
            step = level < 2 and low > 3.44 and high - low > .03
            top = level < 2 and low > 3.5
            s.quad((x0, a, z0), (x1, a, z1), (x1, b, z1), (x0, b, z0), (x0 + x1, 0, .05) if abs(x0 - x1) < .01 else (x0 + x1, 0, 3), VENT if step and a < 6.8 else (BUMPER if top else BLUE))
    if level:
        return
    last = 6.55 if cab_end else END - .16
    for side in (-1, 1):
        for y in np.linspace(-END + .16, last, int(round((last + END) / .56))):
            p = [(1.09, 3.430), (1.06, 3.495), (.99, 3.545), (.86, 3.557)]
            for e in (-1, 1):
                ring = [(side * x, y + e * .035, z) for x, z in p] + [(side * .86, y + e * .035, 3.43)]
                s.add(ring if e * side > 0 else ring[::-1], [(0, 1, 2, 3, 4)], BLUE)
            for (x0, z0), (x1, z1) in zip(p, p[1:]):
                s.quad((side * x0, y - .035, z0), (side * x1, y - .035, z1), (side * x1, y + .035, z1), (side * x0, y + .035, z0), (side, 0, 1), BLUE)


def over_the_door(s, level, lit):
    """A box stands out over the driver's door, with what it says: that nobody else may use it."""
    for side in (-1, 1):
        a, b = BEND + .06, BEND + 1.46
        ring = [(1.05, 3.13), (1.218, 3.13), (1.218, 3.32), (1.195, 3.37), (1.155, 3.41), (1.05, 3.425)]
        for (x0, z0), (x1, z1) in zip(ring, ring[1:]):
            s.quad((side * x0, a, z0), (side * x1, a, z1), (side * (x1 - .012), b, z1), (side * (x0 - .012), b, z0), (side * (x0 + x1 - 2), 0, z0 + z1 - 6.5), BLUE)
        for y, d, e in ((a, 0, -1), (b, .012, 1)):
            face_ = [(side * (x - d), y, z) for x, z in ring]
            s.add(face_ if side * e < 0 else face_[::-1], [tuple(range(len(face_)))], BLUE)
        if level == 0 and lit:
            s.box((side * 1.214, a + .75, 3.235), (.012, .62, .105), VENT)
            figure(s, "RESERVE pour le SERVICE", (side * 1.2215, a + .75, 3.235), (side, 0, 0), .062, .62, WHITE, bold=.2)


def bench(s, y, side, way, back):
    """A bench for two with its back towards `way`."""
    x = side * .665
    s.box((x, y + way * .50, 1.555), (.86, .44, .10), SEAT)
    s.box((x, y + way * .735, 1.80), (.84, .055, .50), back)
    s.box((x, y + way * .775, 1.66), (.88, .03, .84), WALL)
    s.box((side * .245, y + way * .62, 1.40), (.03, .32, .22), WALL)
    s.box((side * .245, y + way * .70, 1.24), (.04, .10, .12), WALL)
    s.tube([(side * .235, y + way * .775, 1.60), (side * .235, y + way * .775, 2.16), (side * .30, y + way * .775, 2.22), (side * 1.10, y + way * .775, 2.22)], .015, STEEL, 5)


def inside_of(s, cab_end, lit):
    X = M.WALL_X
    a, b = -END + .06, (M.ROOM_END if lit else CAB_END) if cab_end else END - .06
    parts = [a, 0, b] if b < BEND + .1 else [a, 0, BEND, b]
    for y0, y1 in zip(parts, parts[1:]):
        s.quad((-X, y0, M.FLOOR_Z), (X, y0, M.FLOOR_Z), (X, y1, M.FLOOR_Z), (-X, y1, M.FLOOR_Z), (0, 0, 1), FLOOR)
        ceiling = [(X, 3.18), (1.02, 3.265), (.75, 3.31), (0, 3.325), (-.75, 3.31), (-1.02, 3.265), (-X, 3.18)]
        for (x0, z0), (x1, z1) in zip(ceiling, ceiling[1:]):
            s.quad((x0, y0, z0), (x1, y0, z1), (x1, y1, z1), (x0, y1, z0), (-(x0 + x1), 0, -3), WALL)
    # Two rows of lamps, and slats across them.
    for x in (-.62, .62):
        n = int(round((b - a) / 1.45))
        for k in range(n):
            y = a + (b - a) * (k + .5) / n
            s.box((x, y, 3.282), (.17, (b - a) / n - .08, .05), TUBE, skip="+z")
            s.box((x - .11, y, 3.262), (.02, (b - a) / n, .09), BUMPER, skip="+z")
            s.box((x + .11, y, 3.262), (.02, (b - a) / n, .09), BUMPER, skip="+z")
            for e in np.linspace(-.5, .5, 7)[:-1]:
                s.box((x, y + e * (b - a) / n, 3.25), (.22, .014, .05), BUMPER, skip="+z -x +x")
    bays = [-1.675, 1.675] + ([4.85] if cab_end else [])
    for y in bays:
        for side in (-1, 1):
            bench(s, y, side, -1, BACKS if side * y < 0 else SEAT)
            bench(s, y, side, 1, SEAT)
    for y in M.DOORS:
        s.tube([(0, y, M.FLOOR_Z), (0, y, 3.32)], .018, STEEL, 6)
    # Flap seats beside the doors, folded up: on the backs of the benches, and on the walls at the ends.
    for y, way in [(d, w) for d in M.DOORS for w in (-1, 1)]:
        edge = y + way * (.835 if abs(y + way * .9) < 3.9 or way * y < 0 else 9)
        for side in (-1, 1):
            if abs(edge) < 9:
                for x in (.46, .87):
                    s.box((side * x, edge, 1.80), (.37, .05, .40), SEAT)
    for y, way in [(a, 1)] + ([] if cab_end else [(b, -1)]):
        for side in (-1, 1):
            for x in (.60, 1.0):
                s.box((side * x, y + way * .05, 1.80), (.36, .06, .42), SEAT)


def cab_room(s):
    """Behind the windscreen: the wall with its door and its ladder, the desk, the seat."""
    X, back = M.WALL_X, M.ROOM_END + .03
    for side in (-1, 1):
        ring = [(back, M.FLOOR_Z), (CAB_END, M.FLOOR_Z), (CAB_END, 3.25), (back, 3.25)]
        s.plate([(ring, CAB), (frame(DRIVER, M.DOOR_W, M.FLOOR_Z - .1, M.DOOR_HI, .02, 1), None), (frame(7.50, .30, M.PANE_LO, M.PANE_HI, .07, 4), None)], lambda u, v: (side * X, u, v), (-side, 0, 0), (.9, .7))
    hole = frame(0, .46, 2.15, 2.95, .05, 2)
    wall = [(-X, M.FLOOR_Z), (X, M.FLOOR_Z), (X, 3.18), (.75, 3.31), (-.75, 3.31), (-X, 3.18)]
    s.plate([(wall, CAB), (hole, None)], lambda u, v: (u, back, v), (0, 1, 0))
    s.plate([(wall, WALL), (hole, None)], lambda u, v: (u, back - .05, v), (0, -1, 0), (.6, .6))
    s.edge(hole, lambda u, v: (u, back, v), lambda u, v: (u, back - .05, v), STEEL)
    for y0, y1 in ((back, CAB_END), (CAB_END, NOSE - .16)):
        s.quad((-X, y0, M.FLOOR_Z), (X, y0, M.FLOOR_Z), (X * (1 if y1 < NOSE - .2 else .85), y1, M.FLOOR_Z), (-X * (1 if y1 < NOSE - .2 else .85), y1, M.FLOOR_Z), (0, 0, 1), FLOOR)
        s.quad((-X, y0, 3.25), (X, y0, 3.25), (X * (1 if y1 < NOSE - .2 else .8), y1, 3.22), (-X * (1 if y1 < NOSE - .2 else .8), y1, 3.22), (0, 0, -1), CAB)
    s.box((0, NOSE - .34, 1.62), (1.66, .46, .90), CAB, skip="-z")
    s.box((.30, NOSE - .34, 2.11), (.52, .34, .08), BUMPER, skip="-z")
    for x in (-.62, .06, .58):
        s.spin([(0, .05), (.10, .05), (.13, .02), (.13, 0)], (x, NOSE - .36, 2.07), (0, 0, 1), 10, CAB)
    s.box((0, 7.10, 1.62), (.42, .40, .06), SEAT)
    s.box((0, 6.90, 1.95), (.42, .05, .40), BACKS)
    s.tube([(0, 7.10, M.FLOOR_Z), (0, 7.10, 1.6)], .03, STEEL, 6)


def front_room(s):
    """The cab that became a room: its front from inside."""
    inwards = (0, -1, 0)
    walls = lambda u, v: off(-.07)(u, v)
    w = U - .002
    s.plate([([(-w, M.FLOOR_Z), (w, M.FLOOR_Z), (w, 3.2), (-w, 3.2)], WALL)] + [(r, None) for r in screens(4)], walls, inwards, (.09, .4))
    X = M.WALL_X * HALF / M.HALF
    for z, out, part in ((M.FLOOR_Z, 1, FLOOR), (3.2, -1, WALL)):
        rim = [walls(u, z) for u in np.linspace(-w, w, 21)]
        pts = [(-X, CAB_END, z)] + rim + [(X, CAB_END, z)]
        n = len(pts)
        s.add(pts, [tuple(range(n)) if out < 0 else tuple(range(n))[::-1]], part)
    s.box((0, NOSE - .22, 1.66), (1.5, .24, .88), WALL, skip="-z")


def below(s, cab_end, level):
    front = CAB_END - .005 if cab_end else END
    if level < 2:
        s.quad((-M.HALF, -END, M.FOOT + .145), (M.HALF, -END, M.FOOT + .145), (M.HALF, front, M.FOOT + .145), (-M.HALF, front, M.FOOT + .145), (0, 0, -1), UNDER)
    for side in (-1, 1):
        s.box((side * 1.15, (front - END) / 2, .972), (.07, front + END - .06, .10), UNDER, skip="+z")
    if cab_end:
        for middle in (-5.0, 5.0):
            M.steel_bogie(s, middle, level)
    s.box((0, 0, .77), (2.06, 5.9 if cab_end else 6.6, .40), UNDER)
    if level:
        return
    for side in (-1, 1):
        for y, w in ((-2.1, 1.3), (-.5, 1.5), (1.15, 1.4), (2.3, .7)):
            s.box((side * 1.035, y, .76), (.02, w, .32), UNDER)
            for e in (-1, 1):
                s.box((side * 1.05, y + e * w * .36, .88), (.02, .05, .03), HUB)
        for k in range(4):                                                     # the grey ribs of an intake
            s.box((side * 1.16, .9, .905 + .042 * k), (.08, 2.3, .026), BUMPER)


def build(cab_end, level, name):
    lit = name.startswith("motor")
    s, g, t, h = Shape(), Shape(), Shape(), Shape()
    for side in (-1, 1):
        M.wall(s, g, side, cab_end, level)
    roof(s, cab_end, level)
    M.end_wall(s, g, -END, -1, level)
    if level == 0:
        inside_of(s, cab_end, lit)
        if lit:
            cab_room(s)
        if cab_end:
            for side in (-1, 1):                                               # the plate under the number
                s.box((side * (M.HALF + .001), M.NUMBER_Y - side * -.03, M.NUMBER_Z), (.004, .36, .135), VENT)
    if cab_end:
        squeezed((s, g))
        if level == 0 and not lit:
            front_room(s)
        nose(t, h, level, lit)
        if level < 2:
            over_the_door(t, level, lit)
        for o, more in ((s, t), (g, h)):
            k = len(o.verts)
            o.verts, o.faces, o.parts, o.marks = o.verts + more.verts, o.faces + [tuple(i + k for i in f) for f in more.faces], o.parts + more.parts, o.marks + more.marks
    else:
        M.end_wall(s, g, END, 1, level)
    below(s, cab_end, level)
    o = s.object(name)
    return (o, g.object(name + "_glass")) if level == 0 else (o,)


def light_of(name):
    dark = M.ROOM_END + .01 if name == "motor" else 99
    return lambda p: ((.30 if p.y > dark else .75) if abs(p.x) < M.WALL_X + .06 and p.z > M.FLOOR_Z - .01 and p.y < NOSE - .06 else (.16 if p.z < M.FOOT else 0.0))


M.doors, M.windows, M.leaves, M.build, M.light_of = doors, windows, leaves, build, light_of
M.MODELS = ((True, "motor"), (False, "trailer"), (True, "inner"))

if __name__ == "__main__":
    M.main()
