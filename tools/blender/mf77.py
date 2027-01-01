"""The MF 77 of the Paris metro, the "white metro" of lines 7, 8 and 13: 77 m on wheels of steel, with sides that bulge, three doors a side, and the off-white and blue of 1978 to 1991.

  blender --background --python tools/blender/mf77.py -- <out dir> [--preview dir] [--shots a,b]

It works like mp73.py, whose tools and axes it shares (read that first): "motor" and "trailer", each close by, with "_glass", "_far" and "_tiny". The parts from FRAME on are its own.

Measured on 2026-12-31 in three photos taken at the works in May 1982 (research folder, Metro/MF 77): the cameras were solved from the doors, the wheels and the published length of a car, 15.48 m.
The doors agree to a tenth of a pixel, and the ends to some 2 cm: whatever is there twice, left and right, tells by itself how far ahead it lies. Inside no photo helped: the blue seats and walls, the pale ceiling and floor and the "lounges" at the ends of the cars
are described, and with six seats to a lounge the seats of a train add up to the 128 that are published.
"""
import math
import os
import sys

import numpy as np
from mathutils import Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import carkit as kit
import mp73 as M
from mp73 import (AMBER, BLIND, BLUE, BUMPER, CAB, DIGIT, DIGITS, FLOOR_Z, GLASS, HEAD, HUB, MARKS, PAINT, RUBBER, STEEL, TAIL, TUBE, UNDER, Shape, figure, frame, round_ring)

FRAME, ROOF_BLUE, CEILING, PANEL, CLOTH, LINO = range(24, 30)
M.LOOKS.update({FRAME: ((.33, .33, .37), 0, .5), ROOF_BLUE: ((.06, .055, .12), 0, .6), CEILING: ((.62, .62, .56), 0, .5), PANEL: ((.06, .13, .30), 0, .5), CLOTH: ((.03, .07, .22), 0, .8), LINO: ((.36, .35, .31), 0, .7),
                PAINT: ((.72, .73, .70), 0, .3), BLUE: ((.045, .05, .30), 0, .3)})
THOUSAND, FIRST = 58, 59       # Marks: the 1 before a number of four figures, and what only the car of the first class shows.
WHERE = 60                     # From here on: the names on the blind, in the order of Trains.ENDS.
ENDS = ("FORT D'AUBERVILLIERS", "MAIRIE D'IVRY", "KREMLIN BICETRE", "BALARD", "CRETEIL PREFECTURE", "ST DENIS BASILIQUE", "GABRIEL PERI", "CHATILLON MONTROUGE")

M.MF67 = True                  # The bogies are those of the MF 67, but closer together.
M.AXLES, M.WHEEL_R = (-5.80, -3.80, 3.80, 5.80), .43       # Trains.KINDS has the same.
BOGIE = 4.80

DOORS = (-4.33, 0.0, 4.33)
LEAF, OPEN = .90, .79          # How wide a leaf is, and half the opening.
DOOR_LO, DOOR_HI = 1.07, 3.052
PANES = (-2.165, 2.165)
PANE_W, PANE_LO, PANE_HI = 1.70, 2.01, 2.915
SMALL_W, SMALL_Y = .70, 6.56   # The pane in the end of a car.
LIT_W, LIT_AT = .50, .465      # Those in the doors: their width, and how far their middle is from the middle of the door.
JOINT = 5.98                   # Here the ends begin, which are of another piece.
BACK, NOSE = 7.39, 7.35        # From the middle of the car to the middle of an end, and of the front.
BOW, FRONT_BOW = .11, .40      # How far their sides lag behind. An end is three flat panels, the front is bowed.
FLAT = .36                     # Half the width of the middle panel.
FOOT = 1.03
WALL = .085                    # The thickness of a wall.
CAB_Y = 5.92                   # The wall behind the driver.
DRIVER, DRIVER_W = 6.36, .50   # The driver's door, between its two rails.
RAILS = (6.05, 6.67)

# Half the width of the body at each height,
SIDE = np.array([(.80, 1.165), (1.03, 1.189), (1.40, 1.224), (1.70, 1.243), (1.79, 1.246), (1.88, 1.243), (2.45, 1.206), (2.77, 1.164), (3.052, 1.121)])
# of the front, and of the other ends.
TIP = np.array([(.80, .74), (.83, .87), (.885, .955), (.97, 1.03), (1.08, 1.075), (1.24, 1.10), (1.52, 1.12), (1.79, 1.13), (2.1, 1.105), (2.6, 1.045), (2.9, 1.005), (3.052, .98)])
BACK_TIP = np.array([(.80, 1.09), (1.03, 1.12), (1.3, 1.144), (1.64, 1.156), (1.79, 1.156), (2.24, 1.14), (2.79, 1.083), (3.052, 1.052)])
# From the walls to the middle of the roof, in the body and at the ends: point for point. The first five are the cover over the doors.
CROWN = [(1.121, 3.052), (1.112, 3.16), (1.093, 3.29), (1.063, 3.39), (1.02, 3.455), (.93, 3.555), (.78, 3.615), (.48, 3.66), (0, 3.675)]
TIP_CROWN = [(.98, 3.052), (.955, 3.16), (.93, 3.23), (.90, 3.29), (.85, 3.345), (.78, 3.395), (.67, 3.445), (.40, 3.485), (0, 3.50)]
BACK_CROWN = [(1.052, 3.052), (1.035, 3.16), (1.012, 3.29), (.982, 3.39), (.94, 3.47), (.87, 3.545), (.77, 3.595), (.48, 3.628), (0, 3.635)]
FOLDS = (1.40, 1.70, 1.88, 2.45, 2.77)
# How far the middle of an end lies behind its foremost point.
NOSE_LEAN = np.array([(.78, .14), (.95, .085), (1.1, .05), (1.35, .015), (1.6, 0), (1.85, 0), (2.1, .025), (2.4, .065), (2.7, .11), (3.05, .165), (3.25, .22), (3.40, .275), (3.46, .32), (3.50, .40)])
BACK_LEAN = np.array([(.80, 0), (3.40, 0), (3.50, .02), (3.58, .06), (3.635, .15)])


# Without its corners: they showed as creases across the front.
SOFT_LEAN = np.linspace(.70, 3.60, 146)
SOFT_LEAN = (SOFT_LEAN, sum(np.interp(SOFT_LEAN + d, *NOSE_LEAN.T) for d in np.linspace(-.12, .12, 13)) / 13)


def body_x(z):
    return float(np.interp(z, *SIDE.T))


def tip_x(z, front):
    if z <= 3.052:
        return float(np.interp(z, *(TIP if front else BACK_TIP).T))
    crown = TIP_CROWN if front else BACK_CROWN
    return float(np.interp(z, [p[1] for p in crown], [p[0] for p in crown]))


def end_y(x, z, front):
    """How far from the middle of the car an end is at this place."""
    if front:
        return NOSE - float(np.interp(z, *SOFT_LEAN)) - FRONT_BOW * (abs(x) / 1.13) ** 1.7
    return BACK - float(np.interp(z, *BACK_LEAN.T)) - BOW * min(max((abs(x) - FLAT) / (1.12 - FLAT), 0.0), 1.1)


def half(y, z, front):
    """Half the width at a place along the car: the ends are drawn in. front: whether the end ahead has a cab."""
    if abs(y) <= JOINT:
        return body_x(z)
    ahead = front and y > 0
    t = min((abs(y) - JOINT) / (end_y(tip_x(z, ahead), z, ahead) - JOINT), 1.0)
    return body_x(z) + (tip_x(z, ahead) - body_x(z)) * t ** 1.5


def folds(a, b, lo=0.0, hi=9.0):
    """Lines across a sheet that follows the bulge."""
    return [[(a, z), (b, z), (b, z + .001), (a, z + .001)] for z in FOLDS if lo < z < hi]


def rounded(ring, r, n):
    """The ring with its corners rounded; r: a radius for each of them."""
    out = []
    for i, p in enumerate(ring):
        p, a, b = (np.array(q, float) for q in (p, ring[i - 1], ring[(i + 1) % len(ring)]))
        a, b = (a - p) / np.linalg.norm(a - p), (b - p) / np.linalg.norm(b - p)
        k = r[i] / math.tan(math.acos(float(np.clip(a @ b, -1, 1))) / 2)
        for t in np.linspace(0, 1, n + 1):
            out.append(tuple(p + a * k * (1 - t) ** 2 + b * k * t ** 2))
    return out


def grown(ring, k):
    """The ring moved outwards by k (m); its points go round one way or the other."""
    p = np.array(ring, float)
    turn = math.copysign(1, sum(a[0] * b[1] - a[1] * b[0] for a, b in zip(p, np.roll(p, -1, 0))))
    out = []
    for i in range(len(p)):
        e, f = p[i] - p[i - 1], p[(i + 1) % len(p)] - p[i]
        e, f = e / np.linalg.norm(e), f / np.linalg.norm(f)
        m = np.array([e[1] + f[1], -e[0] - f[0]]) * turn
        out.append(tuple(p[i] + m * k / (1 + e @ f)))
    return out


# --- The walls ----------------------------------------------------------------------------------

def wall(s, g, side, cab_end, level):
    out = (side, 0, .05)
    n = 4 if level == 0 else (1 if level == 1 else 0)
    skin = lambda d: lambda u, v: (side * (half(u, v, cab_end) + d), u, v)
    heights = [FOOT, 1.4, 1.79, 2.45, 3.052] if level < 2 else [FOOT, 1.79, 3.052]
    tip = lambda front, way: [(way * end_y(tip_x(z, front), z, front), z) for z in heights]
    ring = tip(False, -1)[::-1] + tip(cab_end, 1)
    lit = [(d + e * LIT_AT, LIT_W, 1.99, 2.92) for d in DOORS for e in (-1, 1)]
    panes = [(y, PANE_W, PANE_LO, PANE_HI) for y in PANES] + [(-SMALL_Y, SMALL_W, PANE_LO, PANE_HI)] + ([] if cab_end else [(SMALL_Y, SMALL_W, PANE_LO, PANE_HI)])
    small = [(e * 5.60, .20, 2.655, 2.825) for e in ((-1,) if cab_end else (-1, 1))]
    bands = [(f, PAINT) for f in folds(-JOINT, JOINT)] if level < 2 else []
    if level:
        shapes = [(frame(y, w + .10, lo - .05, hi + .05, .09, n), FRAME) for y, w, lo, hi in panes] if level == 1 else []
        shapes += [(frame(y, w, lo, hi, .08, n), GLASS) for y, w, lo, hi in panes + lit]
        if cab_end:
            shapes.append((frame(DRIVER, .36, 2.0, 2.93, .06, n), GLASS))
        s.plate([(ring, PAINT)] + bands + shapes, skin(0), out, (1.5, 1.2) if level == 1 else None)
        if level == 1:
            for d in DOORS:
                for y in (d - LEAF, d, d + LEAF):
                    joint(s, side, y, .022, 2)
            for e in (-1, 1):
                joint(s, side, e * JOINT, .018, 2)
        return
    doors = [frame(d, 2 * OPEN, DOOR_LO + .03, DOOR_HI + .001, .02, 1) for d in DOORS]
    door = [frame(DRIVER, DRIVER_W, FOOT + .05, 2.99, .05, n)] if cab_end else []
    bend = lambda p: .08 if p[1] == SMALL_W else .035
    holes = [frame(*p, bend(p), n) for p in panes]
    s.plate([(ring, PAINT)] + bands + [(r, None) for r in doors + holes + door] + [(frame(*p, .02, 1), GLASS) for p in small], skin(0), out, (.6, .5))
    for r in doors:
        s.edge(r, skin(0), skin(-WALL), RUBBER)
    for p, r in zip(panes, holes):
        wide = frame(*p, bend(p), n, .05)
        s.plate([(wide, FRAME), (r, None)], skin(.007), out)
        s.edge(wide, skin(.007), skin(-.003), FRAME, inwards=False)
        s.edge(r, skin(.007), skin(-WALL), FRAME)
        g.plate([(frame(*p, bend(p), n, .002), GLASS)], skin(-.022), out)
        # The upper quarter tips inwards.
        bar = [(p[0] - p[1] / 2, 2.625), (p[0] + p[1] / 2, 2.625), (p[0] + p[1] / 2, 2.655), (p[0] - p[1] / 2, 2.655)]
        s.plate([(bar, FRAME)], skin(-.004), out)
        s.edge(bar, skin(-.004), skin(-.05), FRAME, inwards=False)
    for d in DOORS:
        leaves(s, g, side, d)
        s.box((side * 1.215, d, 1.055), (.07, 2 * OPEN + .1, .03), STEEL)
    for e in (-1, 1):
        joint(s, side, e * JOINT, .016, 6)
    if cab_end:
        r = door[0]
        s.edge(r, skin(0), skin(-.03), RUBBER)
        hole = frame(DRIVER, .36, 2.0, 2.93, .08, n)
        s.plate([(frame(DRIVER, DRIVER_W, FOOT + .05, 2.99, .05, n), PAINT), (hole, None)], skin(-.018), out, (.4, .4))
        s.edge(hole, skin(-.012), skin(-.07), RUBBER)
        g.plate([(hole, GLASS)], skin(-.03), out)
        # The rails at both sides of the driver's door are broad and blue.
        for y in RAILS:
            zs = np.linspace(1.06, 2.20, 6)
            for a, b in zip(zs, zs[1:]):
                for (u0, d0), (u1, d1) in (((y - .04, 0), (y - .04, .06)), ((y - .04, .06), (y + .04, .06)), ((y + .04, .06), (y + .04, 0))):
                    p = [(side * (half(u, z, True) + d), u, z) for u, d, z in ((u0, d0, a), (u1, d1, a), (u1, d1, b), (u0, d0, b))]
                    s.quad(*p, (side * (1 if d0 == d1 else 0), 0 if d0 == d1 else (-1 if u0 < y else 1), 0), BLUE)
            s.quad(*[(side * (half(u, 2.2, True) + d), u, 2.2) for u, d in ((y - .04, 0), (y + .04, 0), (y + .04, .06), (y - .04, .06))], (0, 0, 1), BLUE)
    # The name of the company beside the last doors, slanted, and the number of the car low at its end.
    way = -side
    for e in (-1, 1):
        name(s, side, e * 5.49)
    y = 6.83 if cab_end else 6.98
    for k, text in enumerate("M30" if cab_end else "B30"):
        lay(s, side, text, y - way * (.10 - .042 * k), 1.13, .085, BLUE, 0, cab_end)
    for k in (0, 1):
        for d in range(10):
            lay(s, side, str(d), y - way * (.10 - .042 * (k + 3)), 1.13, .085, BLUE, DIGITS + 10 * (k + 3) + d, cab_end)
    # The cover over the doors, behind which they run, and a joint along it.
    cover(s, side, level)
    # The inner side.
    ends = (-BACK + .30, CAB_Y - .03 if cab_end else BACK - .30)
    ring = [(ends[0], FLOOR_Z), (ends[1], FLOOR_Z), (ends[1], 3.09), (ends[0], 3.09)]
    s.plate([(ring, PANEL)] + [(f, PANEL) for f in folds(*ends, FLOOR_Z)] + [([(ends[0], 2.98), (ends[1], 2.98), (ends[1], 3.09), (ends[0], 3.09)], CEILING)]
            + [(frame(d, 2 * OPEN, FLOOR_Z - .1, DOOR_HI, .02, 1), None) for d in DOORS] + [(r, None) for r in holes], skin(-WALL), (-side, 0, 0), (.9, .7))


def joint(s, side, y, w, steps):
    """A dark line up the wall."""
    zs = (DOOR_LO, 1.40, 1.70, 1.79, 1.88, 2.45, 2.77, DOOR_HI) if steps > 2 else (DOOR_LO, 1.79, DOOR_HI)      # a point wherever the wall bends, or the line sinks into it
    for a, b in zip(zs, zs[1:]):
        s.quad(*[(side * (body_x(z) + .003), u, z) for u, z in ((y - w / 2, a), (y + w / 2, a), (y + w / 2, b), (y - w / 2, b))], (side, 0, 0), RUBBER)


def lay(s, side, text, y, z, height, part, mark, cab_end, narrow=.8, bold=.3):
    """Letters on the wall, which leans."""
    lean = (half(y, z + .05, cab_end) - half(y, z - .05, cab_end)) / .1
    along = (half(y + .05, z, cab_end) - half(y - .05, z, cab_end)) / .1
    figure(s, text, (side * (half(y, z, cab_end) + .004), y, z), (side, -along, -lean), height, narrow, part, mark, bold)


def name(s, side, y):
    """RATP, as the company wrote itself from 1976 on: four slanted capitals that touch each other."""
    k = len(s.verts)
    figure(s, "RATP", (0, 0, 0), (side, 0, 0), .175, 1.15, BLUE, 0, .28)
    for i in range(k, len(s.verts)):
        x, u, v = s.verts[i]
        z = 2.085 + v
        s.verts[i] = (side * (body_x(z) + .004), y + u + side * v * .36, z)


def cover(s, side, level):
    """The upper edge of the wall in front of the doors' rails: it stands a little proud."""
    a, b = -JOINT - .03, JOINT + .03
    line = [(x + .022, z) for x, z in CROWN[:5]]
    steps = np.linspace(a, b, 7 if level == 0 else 2)
    for u0, u1 in zip(steps, steps[1:]):
        for (x0, z0), (x1, z1) in zip(line, line[1:]):
            s.quad((side * x0, u0, z0), (side * x0, u1, z0), (side * x1, u1, z1), (side * x1, u0, z1), (side, 0, .4), PAINT)
        x, z = line[-1]
        s.quad((side * x, u0, z), (side * x, u1, z), (side * (x - .02), u1, z + .012), (side * (x - .02), u0, z + .012), (0, 0, 1), PAINT)
        s.quad((side * line[0][0], u0, line[0][1]), (side * line[0][0], u1, line[0][1]), (side * 1.06, u1, line[0][1]), (side * 1.06, u0, line[0][1]), (0, 0, -1), RUBBER)
    for u, way in ((a, -1), (b, 1)):
        for (x0, z0), (x1, z1) in zip(line, line[1:]):
            s.quad((side * x0, u, z0), (side * x1, u, z1), (side * (x1 - .05), u, z1), (side * (x0 - .05), u, z0), (0, way, 0), PAINT)
    if level == 0:
        s.quad(*[(side * (1.112 + .0245 - (z - 3.16) * .22), u, z) for u, z in ((a + .1, 3.195), (b - .1, 3.195), (b - .1, 3.203), (a + .1, 3.203))], (side, 0, 0), RUBBER)


def leaves(s, g, side, d):
    """Both leaves of a door. They come out a little and slide in front of the wall (train.gdshader)."""
    for way in (-1, 1):
        mark = MARKS[side, way]
        a, b = sorted((d + way * .010, d + way * LEAF))
        middle = d + way * LIT_AT
        ring = [(a, DOOR_LO), (b, DOOR_LO), (b, DOOR_HI), (a, DOOR_HI)]
        pane = (middle, LIT_W, 1.99, 2.92, .09, 4)
        hole = frame(*pane)
        at = lambda k: lambda u, v: (side * (body_x(v) + k), u, v)
        out = (side, 0, 0)
        s.plate([(ring, PAINT)] + [(f, PAINT) for f in folds(a, b)] + [(hole, None)], at(.010), out, None, mark)
        s.plate([(ring, PANEL)] + [(f, PANEL) for f in folds(a, b)] + [(hole, None)], at(-.026), (-side, 0, 0), None, mark)
        s.edge(hole, at(.013), at(-.026), RUBBER, mark)
        s.plate([(frame(*pane, .014), RUBBER), (hole, None)], at(.013), out, None, mark)
        s.edge(ring, at(.010), at(-.026), RUBBER, mark, inwards=False)
        g.plate([(frame(*pane, .002), GLASS)], at(-.004), out, None, mark)
        # The rubber where the two meet and along their outer edges, and the black latch between the panes.
        zs = [DOOR_LO, 1.40, 1.70, 1.88, 2.45, DOOR_HI]
        for z0, z1 in zip(zs, zs[1:]):
            for u, w in ((d + way * .012, .024), (d + way * (LEAF - .008), .016)):
                s.quad(*[(side * (body_x(z) + .0125), q, z) for q, z in ((u - w / 2, z0), (u + w / 2, z0), (u + w / 2, z1), (u - w / 2, z1))], out, RUBBER, mark)
            # And from inside, or daylight shows between the two.
            s.quad(*[(side * (body_x(z) - .028), q, z) for q, z in ((d, z0), (d + way * .014, z0), (d + way * .014, z1), (d, z1))], (-side, 0, 0), RUBBER, mark)
        u, z = d + way * .115, 2.165
        s.box((side * (body_x(z) + .020), u, z), (.036, .20, .20), RUBBER, mark)
        s.box((side * (body_x(z) - .035), u, z), (.030, .12, .12), STEEL, mark)
        # The yellow line of the first class runs over the doors too: the shader paints it by the height. Its figure stands beside them.
        k = len(s.verts)
        figure(s, "1", (0, 0, 0), out, .30, .8, BLUE, FIRST, .6)
        for i in range(k, len(s.verts)):
            x, q, v = s.verts[i]
            s.verts[i] = (side * (body_x(2.50 + v) + .004), d + way * (LEAF + .075) + q, 2.50 + v)


# --- The roof and the ends ----------------------------------------------------------------------

def roof(s, cab_end, level):
    whole = lambda crown: (lambda half_: half_ + [(-x, z) for x, z in half_[-2::-1]])(crown[::1 if level == 0 else 2])
    line = whole(CROWN)
    n = len(line)
    first = {0: 4, 1: 2, 2: 2}[level]                                        # up to here it is the cover, which is white
    for y0, y1 in zip(*(lambda v: (v, v[1:]))(np.linspace(-JOINT, JOINT, 5 if level == 0 else 2))):
        for i, ((x0, z0), (x1, z1)) in enumerate(zip(line, line[1:])):
            s.quad((x0, y0, z0), (x1, y0, z1), (x1, y1, z1), (x0, y1, z0), (x0 + x1, 0, 3), ROOF_BLUE if first <= i < n - 1 - first else PAINT)
    # The ends are white pieces, drawn in from all sides. The blue runs on over them as far as the last hand's breadth.
    for way in (-1, 1):
        front = cab_end and way > 0
        small = whole(TIP_CROWN if front else BACK_CROWN)
        steps = {0: (0, .3, .6, .91, 1), 1: (0, .91, 1), 2: (0, 1)}[level]
        rows = []
        for t in steps:
            row = []
            for (x0, z0), (x1, z1) in zip(line, small):
                x, z = x0 + (x1 - x0) * t ** 1.5, z0 + (z1 - z0) * t
                row.append((x, way * (JOINT + (end_y(x1, z1, front) - JOINT) * t), z))
            rows.append(row)
        for a, b in zip(rows, rows[1:]):
            for i in range(n - 1):
                s.quad(a[i], a[i + 1], b[i + 1], b[i], (a[i][0] + a[i + 1][0], way * .4, 3), ROOF_BLUE if first <= i < n - 1 - first and (b is not rows[-1] or level == 2) else PAINT)
    if level < 2:
        for side in (-1, 1):
            if level == 1:
                cover(s, side, 1)
    # The sole bar below the walls, dark, and the floor from below.
    for side in (-1, 1):
        far = 6.88
        s.box((side * 1.12, 0, .945), (.13, 2 * far, .17), UNDER, skip="-y +y" if level else "")
        # The legs at the corners.
        for w in (-1, 1):
            if not (cab_end and w > 0):
                s.box((side * 1.055, w * (end_y(1.09, 1.0, False) - .09), .96), (.085, .18, .15), PAINT)


def lower_corner(s, side, level):
    """The skin of the front goes on below the walls, and curls in towards the middle."""
    zs = [.83, .885, .97, FOOT] if level == 0 else [.83, FOOT]
    for z0, z1 in zip(zs, zs[1:]):
        for a, b in ((0, .4), (.4, .75), (.75, 1)) if level == 0 else ((0, 1),):
            p = []
            for z, t in ((z0, a), (z0, b), (z1, b), (z1, a)):
                y1 = end_y(tip_x(z, True), z, True)
                y0 = 6.62
                x = tip_x(z, True) + (body_x(1.03) - .03 - tip_x(z, True)) * (1 - t) ** 1.2
                p.append((side * x, y0 + (y1 - y0) * t, z))
            s.quad(*p, (side, .2, -.2), PAINT)


def outline(front, level):
    """The edge of an end, from the lower left all around."""
    if front:
        pts, crown = [(x, z) for z, x in TIP], TIP_CROWN
    else:
        pts, crown = [(x, z) for z, x in BACK_TIP if z > FOOT - .01], BACK_CROWN
    if level:
        pts = pts[::2] if level == 1 else [pts[0], (pts[0][0] if not front else 1.03, 1.0), (1.14, 1.79)][0 if front else 1:]
        crown = crown[::2] if level == 1 else [crown[0], crown[4], crown[6], crown[-1]]
    pts = pts + [p for p in crown if p != pts[-1]]
    if front:
        pts = [(.555, .93), (.555, .80)] + pts if level == 0 else [(.555, .80)] + pts
    return pts + [(-x, z) for x, z in pts[::-1] if x > 0]


def slab(ring, k):
    """The ring drawn in by k (m), roughly: towards its middle."""
    c = (0, sum(p[1] for p in ring) / len(ring))
    return [(x - k * math.copysign(1, x) if abs(x) > .02 else x, z + (k if z < c[1] else -k)) for x, z in ring]


def nose(s, g, level):
    ahead = (0, 1, .1)
    off = lambda d: lambda u, v: (u, end_y(u, v, True) + d, v)
    mask = [(1.0, 1.636), (1.065, 1.66), (1.088, 1.72), (1.093, 1.79), (1.07, 2.1), (1.008, 2.6), (.965, 2.9), (.935, 3.05), (.90, 3.18), (.845, 3.29), (.75, 3.375), (.60, 3.425), (.36, 3.45)]
    if level:
        mask = mask[::2]
    mask = mask + [(-x, z) for x, z in mask[::-1]]
    screen = [(1.035, 2.045), (.96, 2.56), (.885, 3.075), (-.885, 3.075), (-.96, 2.56), (-1.035, 2.045)]
    glass = [(.967, 2.075), (.906, 2.565), (.845, 3.055), (-.845, 3.055), (-.906, 2.565), (-.967, 2.075)]
    blind = stadium(0, 3.250, .705, .143, 7 if level == 0 else 2)
    regions = [(outline(True, level), PAINT)]
    if level < 2:
        regions += [([(-1.3, z), (1.3, z), (1.3, z + .001), (-1.3, z + .001)], PAINT) for z in ((.95, 1.1, 1.25, 1.4, 1.55) if level == 0 else ())]
        regions += [(mask, BLUE)]
        if level == 0:
            regions += [([(-1.06, z), (1.06, z), (1.06, z + .001), (-1.06, z + .001)], BLUE) for z in (1.72, 1.96)]
    else:
        regions += [(mask, BLUE)]
    if level == 0:
        regions += [(screen, None), (blind, None)] + [(round_ring(x, 1.867, .094, 20), None) for x in (-.785, -.558, .558, .785)]
    else:
        regions += [(screen, GLASS), (blind, RUBBER)]
    s.plate(regions, off(0), ahead, (.2, .16) if level == 0 else ((.5, .5) if level == 1 else None))
    # The block that meets the next train.
    s.box((0, NOSE - .06, .995), (1.134, .22, .30), BUMPER, skip="-y")
    if level:
        for side in (-1, 1):
            s.box((side * .67, end_y(.67, 1.867, True) + .004, 1.867), (.34, .01, .11), HEAD if level == 2 else FRAME, skip="-y -x +x -z +z")
            if level == 1:
                for x, part in ((side * .785, TAIL), (side * .558, HEAD)):
                    s.plate([(round_ring(x, 1.867, .066, 6), part)], off(.012), ahead)
            lower_corner(s, side, level)
        return
    for side in (-1, 1):
        lower_corner(s, side, level)
        for x, part in ((side * .785, TAIL), (side * .558, HEAD)):            # the red one outside
            n = 20
            rim, bowl, lens = round_ring(x, 1.867, .098, n), round_ring(x, 1.867, .066, n), round_ring(x, 1.867, .056, n)
            s.plate([(rim, STEEL), (bowl, None)], off(.008), ahead)
            s.edge(rim, off(.008), off(-.004), STEEL, inwards=False)
            s.edge(bowl, off(.008), off(-.045), STEEL)
            s.plate([(bowl, RUBBER), (lens, part)], off(-.040), ahead)
    # The pane lies behind the mask, with broad blue bevels at its sides.
    deep = lambda u, v: (u, end_y(u, v, True) - .035, v)
    for i in range(6):
        k = (i + 1) % 6
        a, b, c, d = off(0)(*screen[i]), off(0)(*screen[k]), deep(*glass[k]), deep(*glass[i])
        cuts = 6 if abs(screen[i][0] - screen[k][0]) > .5 else 1
        for j in range(cuts):
            t0, t1 = j / cuts, (j + 1) / cuts
            mix = lambda p, q, t: (p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t)
            s.quad(off(0)(*mix(screen[i], screen[k], t0)), off(0)(*mix(screen[i], screen[k], t1)), deep(*mix(glass[i], glass[k], t1)), deep(*mix(glass[i], glass[k], t0)),
                   (-(screen[i][0] + screen[k][0]), 1.2, 2 * (2.56 - (screen[i][1] + screen[k][1]) / 2)), BLUE)
    inner = slab(glass, .016)
    fine = lambda ring: [(ring[i][0] + (ring[(i + 1) % len(ring)][0] - ring[i][0]) * k / 6, ring[i][1] + (ring[(i + 1) % len(ring)][1] - ring[i][1]) * k / 6) for i in range(len(ring)) for k in range(6)]
    s.plate([(fine(glass), RUBBER), (fine(inner), None)], deep, ahead)
    s.edge(fine(inner), deep, lambda u, v: (u, end_y(u, v, True) - .09, v), RUBBER)
    g.plate([(fine(slab(glass, .012)), GLASS)], lambda u, v: (u, end_y(u, v, True) - .045, v), ahead, (.25, .25))
    # The wiper stands on a knob below the pane.
    y = end_y(0, 1.90, True)
    s.spin([(-.01, .045), (.02, .045), (.045, .028), (.05, 0)], (0, y, 1.90), (0, 1, 0), 12, RUBBER)
    s.tube([(0, y + .04, 1.90), (.085, end_y(.085, 2.23, True) + .02, 2.23)], .011, RUBBER, 5)
    s.tube([(.06, end_y(.06, 2.20, True) - .012, 2.20), (.43, end_y(.43, 2.80, True) - .022, 2.80)], .011, STEEL, 5)
    # The blind: a long hole with round ends, a lamp in each, the number and the end of the line between them.
    n = 7
    s.plate([(stadium(0, 3.250, .727, .165, n), STEEL), (stadium(0, 3.250, .700, .138, n), None)], off(.008), ahead)
    s.edge(stadium(0, 3.250, .727, .165, n), off(.008), off(-.004), STEEL, inwards=False)
    s.edge(stadium(0, 3.250, .700, .138, n), off(.008), off(-.055), STEEL)
    back = off(-.050)
    s.plate([(stadium(0, 3.250, .705, .143, n), FRAME), (frame(0, 1.04, 3.135, 3.365, .01, 1), RUBBER)], back, ahead, (.25, .2))
    for x in (-.60, .60):
        s.plate([(round_ring(x, 3.25, .045, 12), AMBER)], off(-.044), ahead)
    for k, x in enumerate((.335, .205, .07)):
        for d in range(10):
            board(s, str(d), x, 3.25, .255, .62, DIGIT, DIGITS + 10 * k + d)
    board(s, "1", .43, 3.25, .255, .62, DIGIT, THOUSAND)
    for i, text in enumerate(ENDS):
        words = text.split(" ", 1)
        # Two lines, as wide as the field allows.
        for j, word in enumerate(words):
            size = .105
            board(s, word, -.255, 3.305 - .11 * j, size, min(.85, .46 / (.62 * size * len(word))), BLIND, WHERE + i)
    # The number of the car, in small figures.
    for x in (-.80, .80):
        s.tube(kit.smooth_line([(x, NOSE - .4, .98), (x, NOSE - .22, .86), (x * .98, NOSE - .25, .70), (x * .92, NOSE - .40, .62)], 4), .022, RUBBER, 6)
    s.box((0, NOSE - .55, .86), (.24, 1.0, .22), UNDER)
    for x in (-.74, .74):
        s.box((x, NOSE - 1.0, .33), (.05, .05, .44), UNDER)
        s.box((x, NOSE - 1.0, .13), (.12, .03, .14), UNDER)
        s.box((x, NOSE - 1.0, .72), (.05, .05, .40), UNDER)


def board(s, text, x, z, height, narrow, part, mark):
    """Letters on the blind, which leans and is bowed."""
    k = len(s.verts)
    figure(s, text, (0, 0, 0), (0, 1, 0), height, narrow, part, mark, .5)
    for i in range(k, len(s.verts)):
        u, _, v = s.verts[i]
        s.verts[i] = (x + u, end_y(x + u, z + v, True) - .041, z + v)


def stadium(x, z, w, r, n):
    """A slot with round ends: half its width and its height."""
    out = []
    for e in (1, -1):
        out += [(x + e * (w - r + r * math.cos(t)), z + e * r * math.sin(t)) for t in np.linspace(-math.pi / 2, math.pi / 2, n)]
        if n > 4:
            out += [(x + e * (w - r) * k, z + e * r) for k in (.5, 0, -.5)]
    return out


def end_wall(s, g, way, level):
    """An end without a cab: a door for the staff in the middle panel, and a pane in both of the others, which stand back a little."""
    ahead = (0, way, 0)
    off = lambda d: lambda u, v: (u, way * (end_y(u, v, False) + d), v)
    fold = [([(e * FLAT, 0), (e * FLAT + .001, 0), (e * FLAT + .001, 9), (e * FLAT, 9)], PAINT) for e in (-1, 1)]
    corners = [(.47, 2.055), (.985, 2.055), (.845, 2.945), (.47, 2.945)]
    n = 4 if level == 0 else 1
    small = rounded(corners, (.02, .11, .07, .02), n)
    big = rounded(grown(corners, .065), (.03, .17, .13, .03), n)
    both = lambda ring: [[(e * x, z) for x, z in ring] for e in (-1, 1)]
    door = [(-.25, 2.05), (.25, 2.05), (.25, 2.925), (-.25, 2.925)]
    if level:
        shapes = [(r, FRAME) for r in both(big)] + [(r, GLASS) for r in both(small) + [door]] if level == 1 else []
        s.plate([(outline(False, level), PAINT)] + (fold if level == 1 else []) + shapes, off(0), ahead)
        return
    rows = [([(-1.3, z), (1.3, z), (1.3, z + .001), (-1.3, z + .001)], PAINT) for z in (1.64, 3.40, 3.50, 3.58)]
    s.plate([(outline(False, 0), PAINT)] + fold + rows + [(r, None) for r in both(small) + [door]], off(0), ahead)
    flat = lambda u, v: (u, way * (BACK - .30), v)
    for r, wide in zip(both(small), both(big)):
        s.plate([(wide, FRAME), (r, None)], off(.007), ahead)
        s.edge(wide, off(.007), off(-.003), FRAME, inwards=False)
        s.edge(r, off(.007), off(-.10), FRAME)
        s.edge(r, off(-.10), flat, PANEL)
        g.plate([(r, GLASS)], off(-.02), ahead)
    s.edge(door, off(0), off(-.03), RUBBER)
    s.edge(door, off(-.03), flat, PANEL)
    g.plate([(door, GLASS)], off(-.02), ahead)
    line = lambda x0, x1, z0, z1, part=RUBBER, d=.003: s.quad(*[off(d)(u, z) for u, z in ((x0, z0), (x1, z0), (x1, z1), (x0, z1))], ahead, part)
    for x in (-.308, .308):
        for z0, z1 in ((1.17, 2.0), (2.0, 3.056)):
            line(x - .005, x + .005, z0, z1)
        s.tube([off(0)(x * 1.17, 2.02), off(.06)(x * 1.17, 2.05), off(.06)(x * 1.17, 2.97), off(0)(x * 1.17, 3.0)], .012, STEEL, 6)
    line(-.308, .308, 3.048, 3.064)
    # The number of the car on a plate over the door, and the lever.
    line(-.19, .19, 3.215, 3.305, FRAME)
    line(-.165, .165, 3.235, 3.285, RUBBER, .005)
    s.box((.22 * way, way * (BACK + .02), 1.865), (.12, .04, .025), STEEL)
    # The step, with an upright at each end.
    s.box((0, way * (BACK + .035), 1.115), (.86, .09, .075), PAINT)
    for x in (-.41, .41):
        s.box((x, way * (BACK + .03), 1.22), (.04, .07, .17), PAINT)
    ring = [(half(BACK - .30, z, False) - .03, z) for z in (FLOOR_Z, 1.40, 1.79, 2.45, 3.05)] + [(.75, 3.33)]
    s.plate([(ring + [(-x, z) for x, z in ring[::-1]], PANEL)] + [(r, None) for r in both(small) + [door]], flat, (0, -way, 0), (.6, .6))
    # The coupling, with its hoses.
    s.box((0, way * (BACK - .1), .82), (.30, .42, .26), UNDER)
    for x in (-.55, .55, .72):
        s.tube(kit.smooth_line([(x, way * (BACK - .3), 1.0), (x, way * (BACK - .02), .92), (x, way * (BACK + .06), .70)], 3), .02, RUBBER, 5)


# --- Inside ---------------------------------------------------------------------------------------

def inside_of(s, cab_end):
    a, b = -BACK + .30, CAB_Y - .03 if cab_end else BACK - .30
    w = lambda z: body_x(z) - WALL
    s.quad((-w(FLOOR_Z), a, FLOOR_Z), (w(FLOOR_Z), a, FLOOR_Z), (w(FLOOR_Z), b, FLOOR_Z), (-w(FLOOR_Z), b, FLOOR_Z), (0, 0, 1), LINO)
    ceiling = [(w(3.05), 3.08), (.98, 3.20), (.80, 3.28), (.55, 3.315), (0, 3.33)]
    ceiling += [(-x, z) for x, z in ceiling[-2::-1]]
    steps = np.linspace(a, b, 6)
    for y0, y1 in zip(steps, steps[1:]):
        for (x0, z0), (x1, z1) in zip(ceiling, ceiling[1:]):
            s.quad((x0, y0, z0), (x1, y0, z1), (x1, y1, z1), (x0, y1, z0), (-(x0 + x1), 0, -3), CEILING)
    for x in (-.60, .60):
        n = 9
        for k in range(n):
            s.box((x, a + (b - a) * (k + .5) / n, 3.29), (.12, (b - a) / n - .05, .05), TUBE, skip="+z")
    # Benches for two, face to face. Two seats fold down from the back of each, towards the doors.
    for y in PANES:
        for side in (-1, 1):
            for way in (-1, 1):
                x = side * .665
                cushion(s, (x, y + way * .50, 1.545), (.86, .42, .09))
                cushion(s, (x, y + way * .74, 1.86), (.86, .07, .62))
                s.box((x, y + way * .52, 1.34), (.72, .10, .33), UNDER)
                for q in (.45, .88):
                    cushion(s, (side * q, y + way * .80, 1.79), (.39, .045, .40))
                s.tube([(side * .235, y + way * .76, FLOOR_Z), (side * .235, y + way * .76, 3.30)], .016, STEEL, 6)
    for d in DOORS:
        s.tube([(0, d, FLOOR_Z), (0, d, 3.33)], .018, STEEL, 6)
        # The map of the line over the door.
        for side in (-1, 1):
            s.box((side * (w(3.0) - .012), d, 3.115), (.02, 1.3, .10), CEILING)
    # The lounges: a sofa for three along both walls.
    for way in ((-1,) if cab_end else (-1, 1)):
        y = way * 6.36
        for side in (-1, 1):
            cushion(s, (side * .855, y, 1.535), (.46, 1.40, .10))
            cushion(s, (side * 1.055, y, 1.80), (.10, 1.40, .44))
            s.box((side * .93, y, 1.33), (.24, 1.32, .31), UNDER)
            s.quad((side * .62, way * 5.63, 1.45), (side * 1.13, way * 5.63, 1.45), (side * 1.13, way * 5.63, 2.02), (side * .72, way * 5.63, 2.02), (0, -way, 0), PANEL)
            s.quad((side * .62, way * 5.645, 1.45), (side * 1.13, way * 5.645, 1.45), (side * 1.13, way * 5.645, 2.02), (side * .72, way * 5.645, 2.02), (0, way, 0), PANEL)
            s.tube([(side * .66, way * 5.64, FLOOR_Z), (side * .66, way * 5.64, 3.29)], .016, STEEL, 6)


def cushion(s, at, size):
    """A box with its upper edges taken off a little, all of it cloth over foam."""
    x, y, z = (v / 2 for v in size)
    k = min(x, y, z) * .7
    c = Vector(at)
    rows = [((x, y), -z), ((x, y), z - k), ((x - k, y - k), z)]
    for ((x0, y0), z0), ((x1, y1), z1) in zip(rows, rows[1:]):
        for i in range(4):
            sx, sy = ((1, -1), (1, 1), (-1, 1), (-1, -1))[i]
            tx, ty = ((1, -1), (1, 1), (-1, 1), (-1, -1))[(i + 1) % 4]
            s.quad(c + Vector((sx * x0, sy * y0, z0)), c + Vector((tx * x0, ty * y0, z0)), c + Vector((tx * x1, ty * y1, z1)), c + Vector((sx * x1, sy * y1, z1)), (sx + tx, sy + ty, .5), CLOTH)
    s.quad(c + Vector((-x + k, -y + k, z)), c + Vector((x - k, -y + k, z)), c + Vector((x - k, y - k, z)), c + Vector((-x + k, y - k, z)), (0, 0, 1), CLOTH)


def cab(s):
    """What one sees through the windscreen."""
    w = 1.10
    for side in (-1, 1):
        hole = frame(DRIVER, .36, 2.0, 2.93, .08, 4)
        s.plate([([(CAB_Y, FLOOR_Z), (6.80, FLOOR_Z), (6.66, 3.05), (CAB_Y, 3.05)], CAB), (hole, None)], lambda u, v: (side * (half(u, v, True) - .07), u, v), (-side, 0, 0), (.4, .4))
    s.quad((-w, CAB_Y, FLOOR_Z), (w, CAB_Y, FLOOR_Z), (w, CAB_Y, 3.33), (-w, CAB_Y, 3.33), (0, 1, 0), CAB)
    s.plate([([(-1.15, FLOOR_Z), (1.15, FLOOR_Z), (1.17, 1.79), (1.05, 3.05), (.75, 3.33), (-.75, 3.33), (-1.05, 3.05), (-1.17, 1.79)], PANEL)], lambda u, v: (u, CAB_Y - .03, v), (0, -1, 0))
    s.quad((-w, CAB_Y, FLOOR_Z), (w, CAB_Y, FLOOR_Z), (w * .9, 6.95, FLOOR_Z), (-w * .9, 6.95, FLOOR_Z), (0, 0, 1), CAB)
    s.quad((-w, CAB_Y, 3.09), (w, CAB_Y, 3.09), (w * .8, 6.80, 3.09), (-w * .8, 6.80, 3.09), (0, 0, -1), CAB)
    s.box((0, 6.76, 1.62), (1.7, .34, .84), CAB, skip="-z")
    # The cupboard with its rows of switches on the driver's right, a screen of dials, the seat.
    s.box((.82, 6.42, 2.35), (.34, .50, .78), CAB, skip="-z")
    for i in range(3):
        for j in range(5):
            s.box((.72 + i * .10, 6.672, 2.10 + j * .13), (.06, .006, .07 if j > 2 else .04), FRAME, skip="-y")
    s.box((-.1, 6.80, 2.10), (.60, .20, .16), CAB, skip="-z")
    s.box((-.1, 6.32, 1.62), (.48, .44, .10), UNDER)
    s.box((-.1, 6.10, 1.98), (.46, .09, .66), UNDER)


# --- Below ----------------------------------------------------------------------------------------

def below(s, cab_end, level):
    if level < 2:
        s.quad((-1.12, -7.2, FOOT + .10), (1.12, -7.2, FOOT + .10), (1.12, 7.2, FOOT + .10), (-1.12, 7.2, FOOT + .10), (0, 0, -1), UNDER)
    for middle in (-BOGIE, BOGIE):
        M.steel_bogie(s, middle, level)
    s.box((0, 0, .66), (2.1, 5.2, .56), UNDER)
    if level == 0:
        for side in (-1, 1):
            for y, w in ((-1.85, 1.3), (-.45, 1.2), (.85, 1.1), (1.95, .9)):
                s.box((side * 1.055, y, .67), (.02, w, .42), UNDER)
                for e in (-1, 1):
                    s.box((side * 1.07, y + e * w * .36, .84), (.02, .05, .03), HUB)
            if cab_end:
                for y in (DRIVER - .18, DRIVER + .18):
                    s.tube([(side * 1.13, y, .88), (side * 1.13, y, .46)], .014, UNDER, 5)
                for z in (.48, .72):
                    s.box((side * 1.13, DRIVER, z), (.10, .38, .02), UNDER)


def build(cab_end, level, name):
    s, g = Shape(), Shape()
    for side in (-1, 1):
        wall(s, g, side, cab_end, level)
    roof(s, cab_end, level)
    end_wall(s, g, -1, level)
    if cab_end:
        nose(s, g, level)
    else:
        end_wall(s, g, 1, level)
    below(s, cab_end, level)
    if level == 0:
        inside_of(s, cab_end)
        if cab_end:
            cab(s)
    o = s.object(name)
    return (o, g.object(name + "_glass")) if level == 0 else (o,)


def light_inside(p):
    """The least daylight and lamplight at a point: the compartment is lit all day, the cab is not."""
    if p.z > FLOOR_Z - .01 and abs(p.x) < body_x(p.z) - WALL + .02 and abs(p.y) < BACK - .28:
        return .30 if p.y > CAB_Y - .01 else .78
    return .16 if p.z < FOOT else 0.0


M.build, M.KIND, M.light_inside = build, "mf77", light_inside
M.PITCH = 15.48

if __name__ == "__main__":
    M.main()
