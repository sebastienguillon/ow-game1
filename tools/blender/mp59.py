"""The MP 59 of the Paris metro, the train on rubber tyres of lines 1 and 4 (1963 to 1967), in the blue and white that it wore in 1984. Its older sister for line 11 is the MP 55 (1956): --mp55.

  blender --background --python tools/blender/mp59.py -- <out dir> [--mp55] [--preview dir] [--shots a,b]

It works like mp73.py, whose body it has but for some heights (read that first): "motor" and "trailer", each close by, with "_glass", "_far" and "_tiny". Its own are
the front with the box for the run number on top, a cab that gets narrower towards it, and the roof with its rows of scoops.

Measured on 2027-01-01 in photos (research folder, Metro/MP 59 and MP 55). The scale is the published length of a car, 14.40 m, in a side view of a trailer at Culoz: doors 3.8 m apart, two axles 1.5,
the lower edge at 1.0, the belt at 2.05, the windows from 2.17 to 3.0, the edge of the roof at 3.26 and its top at 3.5 m. Three photos from the front agree that the front is 1.18 times as high as it is wide: it can
be no wider than 2.10 m, while the body has 2.40. The cabs are tapered, which one also sees in the line of the lower edge in two others.
"""
import math
import os
import sys

import numpy as np
from mathutils import Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import carkit as kit
import mp73 as M
from mp73 import BLUE, BUMPER, DIGIT, DIGITS, GLASS, HUB, PAINT, RED, RUBBER, STEEL, TAIL, UNDER, VENT, WHITE, Shape, figure, frame, round_ring

LENS = 30                      # A headlamp of blue glass.
M.LOOKS.update({k: ((.3, .3, .3), 0, .5) for k in range(24, 30)})
M.LOOKS[LENS] = ((.02, .05, .22), 0, .1)

MP55 = "--mp55" in kit.ARGS
NOSE, END = M.NOSE, M.END
M.DOOR_HI = 3.08
M.PANE_W, M.PANE_LO, M.PANE_HI = 1.48, 2.19, 3.0
M.SMALL_Y, M.SMALL_W = 6.83, .30
M.LIT_W, M.LIT_LO, M.LIT_HI = .46, 2.17, 2.95
M.BAR_Z = 2.80
M.GUTTER = False
M.NUMBERS = ("M.30", "N.40")
# From the wall to the middle of the roof: a round edge, the shelf of the scoops, and a step up to the top.
M.ROOF = [(1.21, 3.20), (1.208, 3.235), (1.19, 3.29), (1.145, 3.33), (1.07, 3.355), (.865, 3.362), (.86, 3.44), (.80, 3.49), (.40, 3.505), (0, 3.51)]
SHELF = 5                      # So many of its points lie before the step.

HALF = 1.05                    # Half the width of the front,
BEND = 6.35                    # from here on the cab gets narrower,
ROUND = .08 if MP55 else .17   # and this is how round its corners are.
BOW = .04 if MP55 else .05
CAB_END = NOSE - BOW - ROUND
FLAT = HALF - ROUND
U = FLAT + ROUND * math.pi / 2         # Half the width, measured along the front.
BOX = [(.74, 3.20), (.71, 3.255), (.702, 3.33), (.70, 3.42), (.675, 3.465), (.62, 3.49), (.30, 3.503), (0, 3.507)]         # The box on top, seen from ahead,
BOX_BACK = [(.751, 3.20), (.751, 3.28), (.751, 3.362), (.746, 3.44), (.715, 3.465), (.694, 3.49), (.347, 3.505), (0, 3.51)]         # and where the roof goes on.

M.TAPER, M.CAB_END, M.FLOOR_END = BEND, CAB_END, CAB_END - .005
M.CAB_DOOR, M.CAB_W = 7.57, .50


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


def lean(z):
    """The upper half of the front leans back a little."""
    return 0 if MP55 else float(np.interp(z, (2.1, 2.3, 3.5), (0, .006, .05)))


def face(u, z):
    """What leans back comes forward to the walls again in the corners."""
    x, back = around(u)
    return x, NOSE - back - lean(z) * min(max((U - abs(u)) / (U - FLAT), 0), 1), z


def off(d):
    def place(u, z):
        x, y, z = face(u, z)
        return x, y + d, z
    return place


def stadium(x, z, w, h, n):
    r = w / 2
    return [(x + r * math.cos(t), z + math.copysign(h / 2 - r, math.sin(t)) + r * math.sin(t)) for t in (np.arange(2 * n) + .5) * math.pi / n]


def screens(n):
    if MP55:
        return [frame(0, 1.01, 2.165, 3.06, .08, n)] + [frame(side * .761, .382, 2.165, 3.045, .09, n) for side in (-1, 1)]
    return [frame(0, 1.77, 2.28, 3.03, .09, n)]


def nose(s, g, level):
    ahead = (0, 1, 0)
    box = BOX if level == 0 else ([BOX[0], BOX[3], BOX[5], BOX[7]])
    board = frame(0, .98 if MP55 else 1.09, 3.155, 3.385, .05 if level == 0 else 0, 4 if level == 0 else 0)
    inner = [(x - (.014 if i > 2 else 0) * (x > 0), z - (.014 if i > 3 else 0)) for i, (x, z) in enumerate(BOX)] if level == 0 else box
    outline = [(U, M.FOOT), (U, 3.20), *inner, *[(-x, z) for x, z in inner[-2::-1]], (-U, 3.20), (-U, M.FOOT)]
    panes = screens(4 if level == 0 else (1 if level == 1 else 0))
    belt = [[(-U, z), (U, z), (U, z + .001), (-U, z + .001)] for z in (2.10,)] if level < 2 else []
    # Lines along both corners, so that they come out round.
    upright = [] if level == 2 else [[(w * q, M.FOOT), (w * q + .0005, M.FOOT), (w * q + .0005, 3.20), (w * q, 3.20)] for w in (-1, 1)
                                    for q in (FLAT + (U - FLAT) * k / (5 if level == 0 else 2) for k in range(5 if level == 0 else 2))]
    s.plate([(outline, PAINT)] + [(r, PAINT) for r in belt + upright] + [(r, None if level == 0 else GLASS) for r in panes] + [(board, None if level == 0 else VENT)], face, ahead, (.25, .3) if level == 0 else None)
    # The box goes on into the roof, with a soft edge around its front.
    back = BOX_BACK if level == 0 else [BOX_BACK[0], BOX_BACK[3], BOX_BACK[5], BOX_BACK[7]]
    rows = [[off(0)(*p) for p in inner], [off(-.016)(*p) for p in box], [(x, CAB_END, z) for x, z in back]] if level == 0 else [[off(0)(*p) for p in box], [(x, CAB_END, z) for x, z in back]]
    for side in (-1, 1):
        for a, b in zip(rows, rows[1:]):
            for i in range(len(a) - 1):
                p = [(side * q[0], q[1], q[2]) for q in (a[i], a[i + 1], b[i + 1], b[i])]
                out = (side * (1 if i < len(a) - 4 else .1), .2, .05 if i < len(a) - 4 else 1)
                s.quad(*p, out, BUMPER if b is rows[-1] and i >= len(a) - 3 and level < 2 else BLUE)
        # The round edge of the roof runs around the corner, and behind it lies the shelf.
        edge = [(M.HALF - x, z) for x, z in M.ROOF[:SHELF]]
        edge = edge if level == 0 else [edge[0], edge[2], edge[4]]
        n = 6 if level == 0 else (3 if level == 1 else 1)
        line = [U - (U - FLAT) * k / n for k in range(n + 1)] + [.66]
        rings = []
        for u in line:
            t = min(max((u - FLAT) / ROUND, 0), math.pi / 2)
            x, y, _ = face(u, 3.2)
            rings.append([(side * (x - min(d, ROUND * .95) * math.sin(t)), y - min(d, ROUND * .95) * math.cos(t) * (1 if u < U else 0), z) for d, z in edge])
        for a, b in zip(rings, rings[1:]):
            for i in range(len(edge) - 1):
                c = Vector(a[i])
                s.quad(a[i], b[i], b[i + 1], a[i + 1], (c.x - side * .6, c.y - CAB_END + .1, .3 + 1.2 * i / len(edge)), BLUE)
        fan = [(side * M.ROOF[SHELF - 1][0] * HALF / M.HALF, CAB_END, M.ROOF[SHELF - 1][1])] + [r[-1] for r in rings]
        fan = [p for p, q in zip(fan, fan[1:] + [(9, 9, 9)]) if (Vector(p) - Vector(q)).length > .002]
        s.add([(side * .60, CAB_END, M.ROOF[SHELF - 1][1])] + fan, [(0, i, i + 1) if side < 0 else (0, i + 1, i) for i in range(1, len(fan))], BLUE)
    # The block that meets the next train, the beam below.
    s.box((0, NOSE - .03, 1.04), (1.02 if MP55 else 1.16, .19, .33), BUMPER, skip="-y")
    s.box((0, NOSE - .22, .26), (2.1, .07, .10), UNDER)
    for x in (-.52, .52):
        s.box((x, NOSE - .92, .40), (.07, 1.4, .09), UNDER)
        s.box((x, NOSE - .22, .33), (.07, .08, .20), UNDER)
    lamps = [(side * .69, 1.845) for side in (-1, 1)]
    if level:
        for x, z in lamps:
            s.plate([(round_ring(x, z + .055, .062, 6), LENS)], off(.012), ahead)
            s.plate([(frame(x, .11, z - .09, z - .035, 0, 0), TAIL)], off(.012), ahead)
        return
    for x, z in lamps:
        rim = stadium(x, z, .175, .27, 9)
        disc, bar = round_ring(x, z + .050, .058, 16), frame(x, .105, z - .092, z - .040, .008, 2)
        s.plate([(rim, STEEL), (disc, None), (bar, None)], off(.022), ahead)
        s.edge(rim, off(.022), off(-.004), STEEL, inwards=False)
        s.edge(disc, off(.022), off(.006), STEEL)
        s.edge(bar, off(.022), off(.008), RUBBER)
        s.plate([(disc, LENS)], lambda u, v: (u, face(u, v)[1] + .020 - 2.6 * ((u - x) ** 2 + (v - z - .05) ** 2), v), ahead, (.035, .035))
        s.plate([(bar, TAIL)], off(.012), ahead)
    for side in (-1, 1):
        x, z = side * .775, 3.17
        s.plate([(round_ring(x, z, .046, 14), STEEL), (round_ring(x, z, .034, 14), VENT)], off(.010), ahead)
        s.edge(round_ring(x, z, .046, 14), off(.010), off(-.004), STEEL, inwards=False)
    k = len(s.verts)
    figure(s, "RATP", (0, face(0, 1.80)[1] + .004, 1.80), ahead, .175, 1.08, WHITE, bold=.45)
    s.verts[k:] = [(x - .30 * (z - 1.80), y, z) for x, y, z in s.verts[k:]]
    # The number in its box, behind a pane.
    s.edge(board, off(0), off(-.03), RUBBER)
    s.plate([(board, VENT)], off(-.03), ahead)
    g.plate([(board, GLASS)], off(-.006), ahead)
    for i in range(3):
        for d in range(10):
            x = .36 - i * .13
            figure(s, str(d), (x, face(x, 3.27)[1] - .027, 3.27), ahead, .235, .70, DIGIT, DIGITS + 10 * i + d)
    # Rubber around the panes, the wiper.
    for r, wide in zip(screens(4), [frame(*q) for q in ([(0, 1.036, 2.152, 3.073, .093, 4)] + [(w * .761, .408, 2.152, 3.058, .103, 4) for w in (-1, 1)] if MP55 else [(0, 1.814, 2.258, 3.052, .11, 4)])]):
        s.plate([(wide, RUBBER), (r, None)], off(.005), ahead)
        s.edge(wide, off(.005), off(-.002), RUBBER, inwards=False)
        s.edge(r, off(.005), off(-.05), RUBBER)
        g.plate([(r, GLASS)], off(-.014), ahead, (.3, .3))
    low = 2.14 if MP55 else 2.25
    s.tube([(.38, NOSE + .012, low), (.20, NOSE + .008, low + .34)], .010, STEEL, 5)
    s.tube([(.245, NOSE + .008, low + .14), (.165, NOSE - .006, low + .58)], .009, RUBBER, 5)
    for x in (-.70, .70):
        s.tube(kit.smooth_line([(x, NOSE - .2, 1.02), (x, NOSE + .01, .95), (x * .98, NOSE + .02, .75), (x * .92, NOSE - .15, .66)], 4), .022, RUBBER, 6)


def roof(s, cab_end, level):
    """A flat top one step above its edges, with the scoops in the corner of the step."""
    front = CAB_END if cab_end else END
    half = M.ROOF if level == 0 else ([M.ROOF[i] for i in (0, 2, 4, 5, 6, 7, 9)] if level == 1 else [M.ROOF[i] for i in (0, 3, 7, 9)])
    line = half + [(-x, z) for x, z in half[-2::-1]]
    steps = [-END, *([-3.6, 0, 3.6] if level == 0 else []), *([BEND] if cab_end else []), front]
    flat = len(line) // 2
    for a, b in zip(steps, steps[1:]):
        for i, ((x0, z0), (x1, z1)) in enumerate(zip(line, line[1:])):
            k = min(i, len(line) - 2 - i)                      # the strip, counted from the wall
            step = abs(x0 - x1) < .01 and z0 > 3.3 or abs(x0 - x1) < .01 and z1 > 3.4
            part = VENT if step and a < 6.3 else (BUMPER if k >= flat - (2 if level == 0 else 1) else BLUE)
            s.quad((x0, a, z0), (x1, a, z1), (x1, b, z1), (x0, b, z0), ((x0 + x1), 0, .05) if step else (x0 + x1, 0, 3), part)
    if level:
        return
    n, last = 22, 6.15 if cab_end else END - .35
    for side in (-1, 1):
        for y in np.linspace(-END + .35, last, n):
            # A hood, open on one side: closed towards the front on the right, towards the rear on the left.
            a, b = y + side * .10, y - side * .10
            tall = [(1.09, 3.354), (1.065, 3.425), (.99, 3.468), (.855, 3.474)]
            low = [(1.02, 3.356), (1.0, 3.40), (.95, 3.43), (.855, 3.44)]
            p, q = [(side * x, a, z) for x, z in tall], [(side * x, b, z) for x, z in low]
            for i in range(3):
                s.quad(p[i], p[i + 1], q[i + 1], q[i], (side * (1 if i < 2 else .2), 0, .4 if i < 1 else 1), BLUE)
            s.quad(p[0], p[1], p[2], p[3], (0, side, 0), BLUE)
            s.quad(p[0], p[3], (side * .855, a, 3.355), (side * .97, a, 3.355), (0, side, 0), BLUE)
            s.quad(q[0], q[1], q[2], q[3], (0, -side, 0), VENT)
            s.quad(q[0], q[3], (side * .855, b, 3.355), (side * .97, b, 3.355), (0, -side, 0), VENT)


def build(cab_end, level, name):
    s, g, t, h = Shape(), Shape(), Shape(), Shape()
    for side in (-1, 1):
        M.wall(s, g, side, cab_end, level)
    roof(s, cab_end, level)
    M.end_wall(s, g, -END, -1, level)
    M.below(s, cab_end, level)
    if level == 0:
        M.inside_of(s, cab_end)
    if cab_end:
        if level == 0:
            M.cab_room(s)
        squeezed((s, g))
        nose(t, h, level)
        for o, more in ((s, t), (g, h)):
            k = len(o.verts)
            o.verts, o.faces, o.parts, o.marks = o.verts + more.verts, o.faces + [tuple(i + k for i in f) for f in more.faces], o.parts + more.parts, o.marks + more.marks
    else:
        M.end_wall(s, g, END, 1, level)
    o = s.object(name)
    return (o, g.object(name + "_glass")) if level == 0 else (o,)


M.build, M.KIND = build, "mp55" if MP55 else "mp59"

if __name__ == "__main__":
    M.main()
