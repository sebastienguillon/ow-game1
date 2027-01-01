"""The other trains of the Gare de Lyon in 1984: Corail carriages (VTU, 1975) in two greys with orange doors, and the grey locomotive with the orange zigzag that pulls them (BB 7200 and BB 22200, 1976).

  blender --background --python tools/blender/corail.py -- <out dir> [--preview dir] [--shots a,b]

It uses the tools of mp73.py and tgv.py (read those first), and the same shader: shaders/tgv.gdshader knows its paints, which are numbered from PALE on. The file has four models: "loco", "coach", "bogie_loco" and
"bogie_coach", each as it is close by, with "_glass", and as "_far" and "_tiny". +Y is the front, Z = 0 the top of the rails, and the origin lies in the middle between both bogies.

UV.y, the mark: 5 what turns with a wheel, 8 + 10 * place + d a figure d of the locomotive's number, 30 what only a coach of the first class shows, 31 one of the second.

The coach was measured in a photo from the side (its ten windows stand 2.00 m apart, which gives the published 18.306 m between the bogies), the locomotive in two photos whose cameras were solved together
(research folder, Railway/BB 7200 and BB 22200/solve.py).
"""
import math
import os
import sys

import bpy
import numpy as np
from mathutils import Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import carkit as kit
import mp73 as M
import tgv as T
from mp73 import Shape, frame
from tgv import (BAND, CAB, FLOOR, GLASS, GRILLE, HEAD, HOLE, IS_FIRST, IS_SECOND, LETTER, MASK, RUBBER, STEEL, TAIL, TUBE, TURNS, UNDER, WALL, WHEEL, loft, seat)

# The paints of these trains, and what else they have of their own (the same numbers in tgv.gdshader).
PALE, DUSK, DOOR, LINE, RIBS, CONCRETE, SLATE, ZIGZAG, LEDGE, LOUVRE, MOSS, CURTAIN = range(25, 37)
M.LOOKS.update({PALE: ((.60, .60, .56), 0, .35), DUSK: ((.032, .031, .034), 0, .3), DOOR: ((.70, .12, .02), 0, .35), LINE: ((.30, .55, .22), 0, .4), RIBS: ((.14, .135, .13), 0, .6), CONCRETE: ((.42, .40, .33), 0, .4),
                SLATE: ((.075, .095, .105), 0, .4), ZIGZAG: ((.78, .15, .03), 0, .35), LEDGE: ((.62, .64, .60), 0, .4), LOUVRE: ((.13, .105, .075), .6, .45), MOSS: ((.10, .085, .045), 0, .9), CURTAIN: ((.30, .07, .02), 0, .9)})


class Wall(T.Side):
    """One side of a car, drawn in (y, z). half(y, z) is half the width there."""

    def __init__(self, s, side, half):
        super().__init__(s, side, 0.0)
        self.half = half

    def x(self, y, z):
        return float(self.half(y, z))


# --- The coach ----------------------------------------------------------------------------------------------

LONG = 26.40                   # from buffer to buffer
PIVOT = 9.153                  # from the middle to a bogie
BODY = 13.02                   # and to the wall at its end
RIBBED = 12.15                 # so far go the ribs of its roof, behind which it comes down
SECTION = [(1.345, .70), (1.392, 1.02), (1.4125, 1.35), (1.4125, 1.95), (1.376, 2.60), (1.328, 3.157), (1.305, 3.29), (1.225, 3.45), (1.09, 3.585), (.86, 3.745), (.50, 3.925), (0, 4.02)]
WAIST, BELT, BROW, EAVE = 1.19, 1.93, 3.157, 3.29      # the borders between its greys, and the line for the class under the roof
PITCH = 2.0016
PANES = [PITCH * (4.5 - k) for k in range(10)]
PANE_W, PANE_LO, PANE_HI = 1.43, 2.09, 3.02
DOOR_A, DOOR_B = 11.61, 10.62          # the opening of a door,
DOOR_LO, DOOR_HI = .80, 3.16
DEEP = .24                     # and how far the door lies behind the wall: it opens inwards
SMALL = (12.175, .80)          # the frosted pane of a washroom, at one end of each side
FLOOR_Z, CEILING, INNER = 1.24, 3.34, 1.30


def section(z):
    zs = [p[1] for p in SECTION]
    return float(np.interp(z, zs, [p[0] for p in SECTION]))


def sink(y):
    """How much of the roof's height is left near an end."""
    return float(np.interp(abs(y), [RIBBED, 12.45, 12.70, 12.88, 12.97, BODY], [1, .965, .88, .76, .64, .52]))


def coach(level, name):
    s, g = Shape(), Shape()
    for side in (-1, 1):
        d = Wall(s, side, lambda _, z: section(z))
        low = [(BODY, .78), (BODY - .12, .70)]
        for way in (1, -1):
            cut = [(10.15, .70), (10.15, .99), (8.24, .99), (8.05, .70)]
            low += [(way * y, z) for y, z in (cut if way > 0 else cut[::-1])]
        low += [(-BODY + .12, .70), (-BODY, .78)]
        ring = low + [(-BODY, EAVE), (BODY, EAVE)]
        band = lambda a, b: [(BODY, a), (-BODY, a), (-BODY, b), (BODY, b)]
        regions = [(ring, DUSK), (band(WAIST, BELT), PALE), (band(BROW, EAVE), LINE)]
        fine = 3 if level == 0 else 0
        for y in PANES:
            q = frame(y, PANE_W, PANE_LO, PANE_HI, .10, fine)
            if level == 0:
                regions += [(frame(y, PANE_W, PANE_LO, PANE_HI, .10, 3, .038), RUBBER), (q, None)]
            else:
                regions.append((q, GLASS))
        small = frame(side * SMALL[0], SMALL[1], PANE_LO, PANE_HI, .10, fine)
        regions += ([(frame(side * SMALL[0], SMALL[1], PANE_LO, PANE_HI, .10, 3, .038), RUBBER)] if level == 0 else []) + [(small, WALL)]
        for way in (1, -1):
            a, b = sorted((way * DOOR_A, way * DOOR_B))
            hole = [(a, DOOR_LO), (b, DOOR_LO), (b, DOOR_HI), (a, DOOR_HI)]
            regions.append((hole, None if level < 2 else DOOR))
            if level < 2:
                doorway(s, g, d, way, level)
        s.plate(regions, d.at(), d.out, ((1.2, .25), None, None)[level])
        if level == 0:
            for y in PANES:
                q = frame(y, PANE_W, PANE_LO, PANE_HI, .10, 3)
                g.plate([(q, GLASS)], d.at(-.010), d.out, None)
                s.edge(q, d.at(), lambda u, v: (side * INNER, u, v), WALL)
                # A bright strip under the glass, and the bar below the part that can be let down.
                d.line([(y - PANE_W / 2 + .08, PANE_LO - .016), (y + PANE_W / 2 - .08, PANE_LO - .016)], .016, STEEL, off=.012, step=2)
            for k in (0, 3, 4, 9):
                d.line([(PANES[k] - PANE_W / 2, 2.815), (PANES[k] + PANE_W / 2, 2.815)], .035, STEEL, off=.004, step=2)
            letters(s, d)
            # The seam between the floor and the wall, hatches and labels below it.
            d.line([(8.0, 1.34), (-8.0, 1.34)], .008, step=2)
            for y in (5.9, 2.2, -1.6, -5.2):
                d.outline([(y, .80), (y - .55, .80), (y - .55, .98), (y, .98)], w=.008)
                d.line([(y - .9, .89), (y - 1.3, .89)], .06, LETTER, step=1)
    roof(s, level)
    for way in (1, -1):
        gangway(s, way, level)
    below(s, level)
    if level == 0:
        room(s)
    return T.finish(s, g, level, name)


def doorway(s, g, d, way, level):
    """Steps up to a door that lies behind the wall."""
    side = d.side
    a, b = way * DOOR_A, way * DOOR_B
    ring = [(a, DOOR_LO), (b, DOOR_LO), (b, DOOR_HI), (a, DOOR_HI)]
    # The jambs narrow on their way in.
    ai, bi = way * (DOOR_A - .05), way * (DOOR_B + .16)
    inner = {(a, DOOR_LO): (ai, DOOR_LO), (b, DOOR_LO): (bi, DOOR_LO), (b, DOOR_HI): (bi, DOOR_HI - .05), (a, DOOR_HI): (ai, DOOR_HI - .05)}
    back = lambda u, v: (side * (section(v) - DEEP), inner[(u, v)][0], inner[(u, v)][1])
    s.edge(ring, d.at(), back, DUSK)
    leaf = [(ai, FLOOR_Z - .03), (bi, FLOOR_Z - .03), (bi, DOOR_HI - .05), (ai, DOOR_HI - .05)]
    at = lambda off: (lambda u, v: (side * (section(v) - DEEP + off), u, v))
    c = (ai + bi) / 2
    pane = frame(c, .40, 1.98, 2.88, .09, 3 if level == 0 else 0)
    s.plate([(leaf, DOOR)] + ([(frame(c, .40, 1.98, 2.88, .09, 3, .03), RUBBER)] if level == 0 else []) + [(pane, None if level == 0 else GLASS)], at(.002), (side, 0, 0))
    # What is below the door: the steps.
    s.quad(at(0)(ai, DOOR_LO), at(0)(bi, DOOR_LO), at(0)(bi, FLOOR_Z - .03), at(0)(ai, FLOOR_Z - .03), (side, 0, 0), UNDER)
    if level:
        return
    g.plate([(pane, GLASS)], at(-.012), (side, 0, 0), None)
    for depth, z in ((.20, 1.02), (.06, .81)):
        x = section(z) - DEEP / 2
        s.box((side * x, c, z), (DEEP, abs(bi - ai) + .04, .03), STEEL)
    s.box((side * 1.36, (a + b) / 2, .56), (.24, .80, .025), STEEL)
    for y in (a - way * .06, b + way * .06):
        s.box((side * 1.30, y, .68), (.16, .02, .24), UNDER)
    # Rails to hold on to, the handle, and the class beside the door.
    for y in (a - way * .035, b + way * .05):
        s.tube([(side * (section(z) + .03), y, z) for z in (1.45, 2.0, 2.45)], .014, STEEL, 6)
    s.box((side * (section(1.75) - DEEP + .03), bi - way * .10, 1.75), (.05, .05, .16), STEEL)
    for text, m in (("1", IS_FIRST), ("2", IS_SECOND)):
        k = len(s.verts)
        M.figure(s, text, (side * (section(2.80) + .004), way * (DOOR_B - .32), 2.80), (side, 0, 0), .26, 1.0, LETTER, m, bold=.35)
        for i in range(k, len(s.verts)):
            x, y, z = s.verts[i]
            s.verts[i] = (side * (section(z) + .004), y, z)


def letters(s, d):
    """SNCF in dark letters inside a thin frame, left of the middle, and the number of the car below it."""
    side, size = d.side, .155
    long = (4 * .72 + 3 * .16) * size
    base = side * -2.0 - side * long / 2
    T.word(s, "SNCF", lambda u, v: (side * (section(1.60 + v) + .004), base + side * u, 1.60 + v), (side, 0, 0), size, part=BAND)
    a, b = base - side * .06, base + side * (long + .09)
    d.outline([(a, 1.555), (b, 1.555), (b, 1.80), (a, 1.80)], w=.010, part=BAND)
    d.line([(base, 1.44), (base + side * .62, 1.44)], .045, BAND, step=1)


def roof(s, level):
    """Pale above the line, then grey with ribs along it, and bent down towards both ends."""
    pts = SECTION[6:]
    if level == 2:
        pts = [pts[0], pts[2], pts[4], pts[5]]
    ends = {0: (RIBBED, 12.45, 12.70, 12.88, 12.97, BODY), 1: (RIBBED, 12.70, BODY), 2: (RIBBED, BODY)}[level]
    ys = list(ends[::-1]) + [-y for y in ends]
    for side in (-1, 1):
        rows = [[(side * x, y, EAVE + (z - EAVE) * sink(y)) for x, z in pts] for y in ys]
        n = 1 if level == 2 else 2                  # so many strips are still pale
        loft(s, [r[:n + 1] for r in rows], PALE, lambda m: (m.x, 0, 1))
        loft(s, [r[n:] for r in rows], RIBS, lambda m: (m.x, 0, 1))
        if level == 0:
            # Thirteen ribs across the roof, of which seven lie on each side with the one in the middle.
            zs = [3.36, 3.50, 3.60, 3.70, 3.79, 3.88, 3.965]
            for z in zs:
                p, q = section(z), section(z + .022)
                up = .022
                part = PALE if z < 3.585 else RIBS
                for e in (1, -1):
                    s.quad((side * (p + .002), e * RIBBED, z), (side * (p + up), e * RIBBED, z + up * .6), (side * (q + up), e * RIBBED, z + .022 + up), (side * (q + .002), e * RIBBED, z + .022), (0, e, 0), part)
                s.quad((side * p, RIBBED, z), (side * p, -RIBBED, z), (side * (p + up), -RIBBED, z + up * .6), (side * (p + up), RIBBED, z + up * .6), (side, 0, -.8), part)
                s.quad((side * (p + up), RIBBED, z + up * .6), (side * (p + up), -RIBBED, z + up * .6), (side * q, -RIBBED, z + .030), (side * q, RIBBED, z + .030), (side, 0, 1), part)


def gangway(s, way, level):
    """The end wall, the rubber tubes around the way to the next car, buffers and hoses."""
    y = way * BODY
    ring = [(x, z) for x, z in SECTION[:7]] + [(x, EAVE + (z - EAVE) * sink(BODY)) for x, z in SECTION[7:]]
    ring[0] = (1.35, .78)
    ring = ring + [(-x, z) for x, z in ring[::-1][1:]]
    door = [(-.38, 1.20), (.38, 1.20), (.38, 3.14), (-.38, 3.14)]
    s.plate([(ring, UNDER), (door, HOLE)], lambda u, v: (u, y, v), (0, way, 0))
    face = way * (LONG / 2 - .01)
    if level == 2:
        s.box((0, way * (BODY + .09), 2.25), (1.50, .18, 2.30), RUBBER)
        return
    n = 12 if level == 0 else 6
    for x in (-.60, .60):
        s.tube([(x, face - way * .09, 1.08), (x, face - way * .09, 3.28)], .09, RUBBER, n)
    s.tube([(-.78, face - way * .09, 3.34), (.78, face - way * .09, 3.34)], .095, RUBBER, n, ends=True)
    s.box((0, face - way * .10, 1.10), (1.3, .17, .08), UNDER)
    for x in (-.878, .878):
        s.box((x, face - way * .012, 1.06), (.62, .03, .34), UNDER)
        s.spin([(0, .10), (.20, .13)] if way > 0 else [(-.20, .13), (0, .10)], (x, y if way > 0 else y, 1.06), (0, 1, 0), 10 if level == 0 else 6, UNDER)
    if level == 0:
        s.box((0, y + way * .10, 1.04), (.10, .20, .10), UNDER)
        for x, drop in ((-.42, .34), (-.30, .46), (.34, .40), (.50, .30)):
            s.tube([(x, y, .98), (x, y + way * .08, .80), (x * .8, face - way * .01, 1.0 - drop)], .022, RUBBER, 6)
        # The signal lamps of a train's end, and a grip at each corner.
        for x in (-1.12, 1.12):
            s.spin([(0, .085), (.02, .085), (.02, .07), (.01, 0)] if way > 0 else [(-.01, 0), (-.02, .07), (-.02, .085), (0, .085)], (x, y, 2.02), (0, 1, 0), 12, [STEEL, STEEL, MASK] if way > 0 else [MASK, STEEL, STEEL])


def below(s, level):
    z = .99
    s.quad((-1.37, BODY, z), (1.37, BODY, z), (1.37, -BODY, z), (-1.37, -BODY, z), (0, 0, -1), UNDER)
    if level == 2:
        s.box((0, 0, .75), (2.3, 15.5, .40), UNDER)
        return
    for way in (1, -1):
        s.quad((-1.34, way * 10.15, .70), (1.34, way * 10.15, .70), (1.38, way * 10.15, .99), (-1.38, way * 10.15, .99), (0, -way, 0), UNDER)
    s.quad((-1.33, 8.05, .72), (1.33, 8.05, .72), (1.33, -8.05, .72), (-1.33, -8.05, .72), (0, 0, -1), UNDER)
    # Chests for the batteries and the air conditioning.
    for y, long, deep in ((5.6, 2.6, .26), (1.9, 3.0, .32), (-2.3, 2.2, .24), (-5.6, 3.1, .30)):
        for side in (-1, 1):
            s.box((side * .82, y, .72 - deep / 2), (.80, long, deep), UNDER, skip="+z")


def room(s):
    """What one sees through the windows: seats on both sides of the way through, racks, lamps, curtains."""
    a, b = 10.30, -10.30
    for side in (-1, 1):
        ring = [(a, FLOOR_Z), (b, FLOOR_Z), (b, CEILING - .22), (a, CEILING - .22)]
        s.plate([(ring, WALL)] + [(frame(y, PANE_W, PANE_LO, PANE_HI, .10, 3), None) for y in PANES], lambda u, v: (side * (INNER if v < 3.1 else INNER - .02), u, v), (-side, 0, 0))
        s.quad((side * 1.27, a, 3.06), (side * .86, a, 3.02), (side * .86, b, 3.02), (side * 1.27, b, 3.06), (0, 0, -1), MOSS)
        s.quad((side * .86, a, 3.02), (side * .86, b, 3.02), (side * .88, b, 3.10), (side * .88, a, 3.10), (-side, 0, 0), STEEL)
        s.quad((side * INNER, a, CEILING - .22), (side * INNER, b, CEILING - .22), (side * .8, b, CEILING), (side * .8, a, CEILING), (-side, 0, -1), WALL)
        s.quad((side * .62, a, CEILING - .012), (side * .62, b, CEILING - .012), (side * .48, b, CEILING - .012), (side * .48, a, CEILING - .012), (0, 0, -1), TUBE)
        for y in PANES:
            for e in (-1, 1):
                u = y + e * (PANE_W / 2 + .05)
                for k in range(3):                     # folds
                    v = u - e * .075 * k
                    s.quad((side * 1.262, v, 2.02), (side * (1.262 - .03 * (-1) ** k), v - e * .075, 2.02), (side * (1.262 - .03 * (-1) ** k), v - e * .075, 3.05), (side * 1.262, v, 3.05), (-side, 0, 0), CURTAIN)
                    s.quad((side * 1.262, v, 2.02), (side * (1.262 - .03 * (-1) ** k), v - e * .075, 2.02), (side * (1.262 - .03 * (-1) ** k), v - e * .075, 3.05), (side * 1.262, v, 3.05), (side, 0, 0), CURTAIN)
    s.quad((-.8, a, CEILING), (.8, a, CEILING), (.8, b, CEILING), (-.8, b, CEILING), (0, 0, -1), WALL)
    s.quad((-INNER, a, FLOOR_Z), (INNER, a, FLOOR_Z), (INNER, b, FLOOR_Z), (-INNER, b, FLOOR_Z), (0, 0, 1), FLOOR)
    for y, way in ((a, -1), (b, 1)):
        for side in (-1, 1):
            s.quad((side * .38, y, FLOOR_Z), (side * INNER, y, FLOOR_Z), (side * INNER, y, CEILING - .03), (side * .38, y, CEILING - .03), (0, way, 0), WALL)
        s.quad((-.38, y, FLOOR_Z), (.38, y, FLOOR_Z), (.38, y, CEILING - .03), (-.38, y, CEILING - .03), (0, way, 0), BAND)
    for mark, part, xs, n, w in ((IS_FIRST, T.FIRST, (-.97, .44, .98), 20, .54), (IS_SECOND, MOSS, (-1.03, -.55, .55, 1.03), 22, .46)):
        span = a - b - .5
        for k in range(n):
            y = a - .25 - span * (k + .5) / n
            for x in xs:
                seat(s, x, y, 1 if k < n / 2 else -1, w, part, mark)


def bogie_coach(level, name):
    """The Y 32: a frame like a gull's wings, hung low between its wheels, with rubber springs under the car (photo of one in the museum at Mulhouse)."""
    s, g = Shape(), Shape()
    half, R = 1.28, .445
    n = {0: 28, 1: 12, 2: 6}[level]
    wheels(s, half, R, n, level)
    if level == 2:
        s.box((0, 0, .52), (2.0, 2.9, .40), UNDER)
        return T.finish(s, g, 1, name)
    wing = [(1.12, .86), (.74, .86), (.42, .60), (-.42, .60), (-.74, .86), (-1.12, .86), (-1.12, .74), (-.98, .66), (-.62, .36), (-.38, .28), (.38, .28), (.62, .36), (.98, .66), (1.12, .74)]
    for side in (-1, 1):
        for x, way in ((1.07, 1), (.93, -1)):
            s.plate([(wing, WHEEL)], lambda u, v: (side * x, u, v), (side * way, 0, 0))
        s.edge(wing, lambda u, v: (side * 1.07, u, v), lambda u, v: (side * .93, u, v), WHEEL, inwards=False)
        for way in (-1, 1):
            y = way * half
            # The arm from its pivot to the axle box, with the spring on top.
            s.box((side * 1.0, way * 1.05, .43), (.12, .55, .11), WHEEL)
            s.spin([(-.16, 0), (-.16, .13), (.16, .13), (.16, 0)] if side > 0 else [(-.16, 0), (-.16, .13), (.16, .13), (.16, 0)], (side * 1.0, y, R), (1, 0, 0), 14 if level == 0 else 6, UNDER)
            s.spin([(0, .15), (.05, .16), (.08, .13), (.27, .12)], (side * 1.0, y, .57), (0, 0, 1), 12 if level == 0 else 6, [WHEEL, WHEEL, UNDER])
            if level == 0:
                s.disc((side * 1.165, y, R), (side, 0, 0), .09, 10, WHEEL)
                s.disc((side * 1.075, way * .83, .43), (side, 0, 0), .075, 10, STEEL)
        s.spin([(0, .33), (.10, .33), (.13, .30), (.14, .27), (.22, .31), (.26, .26), (.34, .31), (.40, .28)], (side * 1.0, 0, .58), (0, 0, 1), 20 if level == 0 else 8, [WHEEL, WHEEL, UNDER, RUBBER, RUBBER, RUBBER, RUBBER])
        if level == 0:
            s.tube([(side * 1.12, .34, .36), (side * 1.12, .42, .88)], .036, STEEL, 8)
            s.box((side * 1.10, .42, .90), (.10, .10, .08), WHEEL)
    s.box((0, 0, .50), (1.95, .50, .26), UNDER)
    return T.finish(s, g, 1, name)


def wheels(s, half, R, n, level, brakes=True):
    for side in (-1, 1):
        for y in (-half, half):
            axis, at = (side, 0, 0), (side * .735, y, R)
            if level == 0:
                s.spin([(-.055, R + .025), (-.028, R + .022), (-.02, R + .002), (.065, R - .005), (.07, R - .06), (.03, R - .075), (.02, .22), (.05, .19), (.09, .15), (.09, 0)], at, axis, n,
                       [WHEEL, WHEEL, STEEL, WHEEL, WHEEL, WHEEL, WHEEL, WHEEL, WHEEL], TURNS)
                s.spin([(-.055, 0), (-.055, R + .025)], at, axis, n, UNDER)
                for k in range(4):
                    t = k * math.tau / 4 + .3
                    s.disc(Vector((side * (.735 + .0275), y + .62 * R * math.cos(t), R + .62 * R * math.sin(t))), axis, .035, 6, RUBBER, TURNS)
            else:
                s.spin([(-.05, R + .02), (.07, R - .005), (.07, 0)], at, axis, n, WHEEL if level == 1 else UNDER)
    if level == 2:
        return
    for y in (-half, half):
        s.tube([(-.68, y, R), (.68, y, R)], .09, UNDER, 8 if level == 0 else 5)
        if level == 0 and brakes:
            for x in (-.35, .35):
                s.spin([(-.05, 0), (-.05, .31), (.05, .31), (.05, 0)], (x, y, R), (1, 0, 0), 16, WHEEL, TURNS)


# --- The locomotive --------------------------------------------------------------------------------------------

MID = 8.74                     # from the face of a buffer to the middle of it. All measures below count from that face, backwards negative.
LOCO_PIVOT = 4.847
WIDE = 1.476
SEAM = -1.04                   # here the nose sits on the body
GUTTER, LID = 3.41, 3.67


def flank(y, z):
    """Half the width of its body."""
    w = float(np.interp(z, [.87, 2.30, GUTTER], [WIDE, WIDE, 1.425]))
    if z < 1.53 and y > -1.10:
        w -= .10 * min((y + 1.10) / .48, 1.0) ** 1.6
    return w


def face(x, z):
    """How far back the front of the nose lies: it leans forwards up to its crease."""
    middle = float(np.interp(z, [1.50, 2.22, 2.47], [-.445, -.335, -.375]))
    corner = float(np.interp(z, [1.50, 2.22, 2.47], [-.600, -.495, -.525]))
    return middle + (corner - middle) * min(abs(x) / edge_x(z), 1.0) ** 2.4


def edge_x(z):
    return float(np.interp(z, [1.50, 2.22, 2.47], [1.315, 1.290, 1.190]))


def screen(u, v, off=0.0):
    """The windscreen leans the other way. u: -1 to 1 from side to side, v: 0 to 1 up."""
    low = Vector((1.235 * u, -.935 - .095 * u * u, 2.67))
    top = Vector((1.225 * u, -.785 - .105 * u * u, 3.285))
    p = low.lerp(top, v)
    return (p.x, p.y + off, p.z)


def half_loco(s, g, level):
    """Everything ahead of its middle, in its measures from the buffer. The other half is the same, turned round."""
    fine = level == 0
    ahead = (0, 1, 0)
    # The face with its orange band, which hangs down in the middle where the number stands.
    zs = (1.50, 1.75, 2.05, 2.25, 2.47) if fine else (1.50, 2.05, 2.25, 2.47)
    ring = [(edge_x(z), z) for z in zs]
    ring = ring + [(-x, z) for x, z in ring[::-1]]
    band = [(-edge_x(2.05), 2.05), (-.86, 2.05), (-.58, 1.865), (.58, 1.865), (.86, 2.05), (edge_x(2.05), 2.05), (edge_x(2.25), 2.25), (-edge_x(2.25), 2.25)]
    s.plate([(ring, CONCRETE), (band, ZIGZAG)], lambda x, z: (x, face(x, z), z), ahead, (.16, .14) if fine else (.5, .6) if level == 1 else None)
    for side in (-1, 1):
        # Around the corner to the seam, in strips of one height each, so that the band goes on.
        rows = []
        for z in zs:
            x, y = edge_x(z), face(edge_x(z), z)
            at_seam = (side * flank(SEAM, z), SEAM, z + .13 * max(0, (z - 2.25) / .22))
            rows.append([(side * x, y, z), (side * (x + .035), y - .035, z + .002), tuple(Vector((side * (x + .035), y - .035, z)).lerp(Vector(at_seam), .5) + Vector((side * .018, 0, 0))), at_seam])
        for i in range(len(rows) - 1):
            loft(s, rows[i:i + 2], ZIGZAG if zs[i] == 2.05 else CONCRETE, lambda m: (m.x, .3, 0))
        # The bonnet's side half: from the crease up to the foot of the screen.
        top = rows[-1]
        foot = [screen(side * 1.0, 0), screen(side * 1.0, 0), (side * 1.34, -1.035, 2.655), (side * flank(SEAM, 2.65), SEAM, 2.655)]
        fold = [tuple(Vector(a).lerp(Vector(b), .45) + Vector((0, 0, h))) for a, b, h in zip(top, foot, (.022, .022, .015, 0))]       # the same as in the middle
        loft(s, [top, fold, foot] if level < 2 else [top, foot], CONCRETE, lambda m: (m.x * .3, .3, 1))
    us = np.linspace(-1, 1, 13 if fine else 5)
    crease = [(edge_x(2.47) * u, face(edge_x(2.47) * u, 2.47), 2.47) for u in us]
    foot = [screen(u, 0) for u in us]
    fold = [tuple(Vector(a).lerp(Vector(b), .45) + Vector((0, 0, .022))) for a, b in zip(crease, foot)]
    loft(s, [crease, fold, foot] if level < 2 else [crease, foot], CONCRETE, lambda m: (0, .3, 1))
    # The windscreen: two panes in a dark field, which goes on round both corners to the flanks.
    ring = [(u, 0) for u in us] + [(u, 1) for u in us[::-1]]
    regions = [(ring, SLATE)]
    panes = []
    for side in (-1, 1):
        q = [(side * .125, .07), (side * .965, .07), (side * .965, .94), (side * .125, .94)]
        q = q if side > 0 else q[::-1]
        if fine:
            q = [(q[i][0] + (q[(i + 1) % 4][0] - q[i][0]) * k / 4, q[i][1] + (q[(i + 1) % 4][1] - q[i][1]) * k / 4) for i in range(4) for k in range(4)]
            wide = [(u + math.copysign(.028, u - side * .545) if abs(u - side * .545) > .41 else u, v + (.05 if v > .9 else -.05 if v < .1 else 0)) for u, v in q]
            regions += [(wide, RUBBER), (q, None)]
            panes.append(q)
        else:
            regions.append((q, GLASS))
    s.plate(regions, screen, ahead, None)
    for q in panes:
        g.plate([(q, GLASS)], lambda u, v: screen(u, v, -.012), ahead, None)
        s.edge(q, screen, lambda u, v: screen(u, v, -.06), RUBBER)
    for side in (-1, 1):
        loft(s, [[screen(side, v), (side * 1.345, -1.0 + .06 * v, 2.66 + .63 * v), (side * flank(SEAM, 2.66 + .63 * v), SEAM, 2.655 + .64 * v)] for v in (0, .5, 1)], SLATE, lambda m: (m.x, 1, 0))
    brow(s, us, level)
    for side in (-1, 1):
        side_of(s, g, side, level)
    front(s, level)
    if fine:
        cab_of(s)
        lamps(s)
        plates(s)
        # A rail before the screen, the wipers.
        rail = [(x, face(x, 2.47) - .22 - .10 * abs(x), 2.635) for x in np.linspace(-1.1, 1.1, 9)]
        s.tube(rail, .013, STEEL, 5)
        for x in rail[::2]:
            s.tube([x, (x[0], x[1] + .02, x[2] - .09)], .010, STEEL, 4)
        for side in (-1, 1):
            a, b = Vector(screen(side * .50, 1.0, .05)), Vector(screen(side * .72, .30, .03))
            s.tube([a, b], .012, UNDER, 4)
            s.tube([Vector(screen(side * .80, .62, .022)), Vector(screen(side * .62, .08, .022))], .010, RUBBER, 4)
    elif level == 1:
        for side in (-1, 1):
            for x, z, r, part in ((.79, 1.74, .11, HEAD), (.53, 1.70, .09, TAIL)):
                s.plate([(M.round_ring(side * x, z, r, 6), part)], lambda u, v: (u, face(u, v) + .02, v), ahead)


def plates(s):
    """SNCF in a cast frame on the orange, and the number on a dark plate between the lamps. One reads them from ahead, where the locomotive's right side is on the left."""
    for x0, x1, z0, z1 in ((-.40, .40, 1.905, 2.185), (-.31, .31, 1.615, 1.775)):
        at = lambda off: lambda u, v: (u, face(u, v) + off, v)
        q = frame((x0 + x1) / 2, x1 - x0, z0, z1, .03, 2)
        k = .022 if z0 > 1.8 else .014
        inner = [(u * (1 - 2 * k / (x1 - x0)), (v - (z0 + z1) / 2) * (1 - 2 * k / (z1 - z0)) + (z0 + z1) / 2) for u, v in q]
        s.plate([(q, STEEL), (inner, BAND)], at(.024), (0, 1, 0))
        s.edge(q, at(.024), at(-.004), CONCRETE, inwards=False)
    size = .165
    long = (4 * .72 * 1.05 + 3 * .16) * size
    T.word(s, "SNCF", lambda u, v: (long / 2 - u, face(long / 2 - u, 1.962 + v) + .028, 1.962 + v), (0, 1, 0), size, part=STEEL, wide=1.05)
    for i, text in enumerate("72"):                         # the first two are the same for all of them
        figure(s, text, -.18 + .12 * i, 1.695, .10)
    for place in range(2):
        for d in range(10):
            figure(s, str(d), .06 + .12 * place, 1.695, .10, T.DIGITS + 10 * place + d)


def figure(s, text, x, z, high, mark=0):
    k = len(s.verts)
    M.figure(s, text, (-x, 0, z), (0, 1, 0), high * 1.38, 1.0, STEEL, mark, bold=.3)
    for i in range(k, len(s.verts)):
        a, _, c = s.verts[i]
        s.verts[i] = (a, face(a, c) + .028, c)


def brow(s, us, level):
    """The edge of the roof hangs out over the screen: pale below, then a slope of slate all around, and nearly flat on top."""
    lower = [(1.245 * u, -.745 - .10 * abs(u) ** 3, 3.285) for u in us]
    edge = [(1.27 * u, -.865 - .11 * abs(u) ** 3, 3.45) for u in us]
    lid = [(1.19 * u, -1.005 - .09 * abs(u) ** 3, 3.69 + .03 * (1 - u * u)) for u in us]
    loft(s, [[screen(u, 1) for u in us], lower], SLATE, lambda m: (0, 0, -1))
    loft(s, [lower, edge], LEDGE, lambda m: (0, 1, .3))
    loft(s, [edge, lid], SLATE, lambda m: (0, 1, .6))
    back = [(x, -1.25, z) for x, _, z in lid]
    loft(s, [lid, back], SLATE, lambda m: (0, 0, 1))
    row = [(1.19 * u, -MID, 3.69 + .03 * (1 - u * u)) for u in us]
    loft(s, [back, row], SLATE, lambda m: (0, 0, 1))
    for side in (-1, 1):
        i = -1 if side > 0 else 0
        corner = (side * 1.425, SEAM - .03, GUTTER)
        loft(s, [[lower[i], edge[i]], [(side * flank(SEAM, 3.30), SEAM, 3.295), corner]], LEDGE, lambda m: (m.x, .8, 0))
        s.quad(edge[i], corner, (side * 1.20, -1.25, 3.69), lid[i], (side, .6, .6), SLATE)
        s.quad(corner, (side * 1.425, -MID, GUTTER), (side * 1.19, -MID, 3.69), (side * 1.19, -1.25, 3.69), (side, 0, .8), SLATE)
        s.add([(side * 1.19, -1.25, 3.69), (side * 1.20, -1.25, 3.69), lid[i]], [(0, 1, 2) if side > 0 else (0, 2, 1)], SLATE)


def side_of(s, g, side, level):
    d = Wall(s, side, flank)
    mid = -MID
    ring = [(-.62, .87), (-1.41, .87), (-2.50, 1.10), (mid, 1.10), (mid, GUTTER), (SEAM, GUTTER), (SEAM, 3.295), (SEAM, 2.655), (SEAM, 1.50), (-.62, 1.50)]
    grille = [(-4.37, 2.07), (mid, 2.07), (mid, 3.135), (-4.37, 3.135)]
    zigzag = [(-2.68, 3.30), (-3.09, 3.13), (-4.16, 2.06), (SEAM, 2.05), (SEAM, 2.25), (-3.46, 2.31)]
    top = [(-2.68, 3.30), (mid, 3.30), (mid, 3.13), (-3.09, 3.13)]
    dark = [(SEAM, 2.655), (-3.17, 2.655), (-2.60, 3.30), (SEAM, 3.30)]
    low = [(-.62, .87), (-1.41, .87), (-2.50, 1.10), (mid, 1.10), (mid, 1.14), (-.62, 1.14)]
    pane = frame(-2.30, .40, 2.64, 3.14, .05, 3 if level == 0 else 0)
    regions = [(ring, CONCRETE), (low, SLATE), (dark, SLATE), (top, ZIGZAG), (zigzag, ZIGZAG), ([(mid, 3.30), (SEAM, 3.30), (SEAM, GUTTER), (mid, GUTTER)], LEDGE), (grille, LOUVRE)]
    if level == 0:
        regions += [(frame(-2.30, .40, 2.64, 3.14, .05, 3, .03), RUBBER), (pane, None)]
    elif level == 1:
        regions.append((pane, GLASS))
    s.plate(regions, d.at(), d.out, ((1.0, .35), (2.0, .8), None)[level])
    if level:
        return
    g.plate([(pane, GLASS)], d.at(-.012), d.out, None)
    s.edge(pane, d.at(), d.at(-.07), RUBBER)
    # The driver's door, its rails and steps.
    d.outline([(-2.04, 3.27), (-2.56, 3.27), (-2.56, 1.56), (-2.04, 1.56)], w=.014)
    for y in (-1.99, -2.61):
        s.tube([(side * (flank(y, z) + o), y, z) for z, o in ((1.24, .005), (1.28, .05), (1.9, .05), (2.79, .05), (2.83, .005))], .014, STEEL, 6)
    for z, x in ((1.22, 1.44), (.80, 1.42), (.45, 1.40)):
        s.box((side * x, -2.30, z), (.16, .46, .03), UNDER)
    for y in (-2.08, -2.52):
        s.box((side * 1.37, y, .78), (.05, .03, .70), UNDER)
    d.outline([(-2.14, 1.44), (-2.46, 1.44), (-2.46, 1.28), (-2.14, 1.28)], w=.012, part=HOLE)
    d.line([(SEAM, 1.50), (SEAM, 3.28)], .012)
    # Blades across the openings for the air, in a frame.
    for y in np.arange(-4.37, mid + .01, -.0874):
        d.line([(y, 2.09), (y, 3.115)], .026, HOLE, off=.003, step=2)
    d.outline([(-4.37, 2.07), (mid - .0, 2.07), (mid - .0, 3.135), (-4.37, 3.135)][:2], w=.03, part=STEEL, off=.008, step=2)
    d.line([(-4.37, 3.135), (mid, 3.135)], .03, STEEL, off=.008, step=2)
    d.line([(-4.37, 2.06), (-4.37, 3.145)], .03, STEEL, off=.008, step=2)
    # The gutter, rings for lifting, the plate of its builder, the small number at the foot.
    d.line([(SEAM, GUTTER), (mid, GUTTER)], .022, LEDGE, off=.012, step=2)
    for y in (-1.45, -5.65):
        s.spin([(-.01, .09), (.015, .10), (.015, .075), (-.01, .065)], (side * (flank(y, 1.42) + .01), y, 1.42), (side, 0, 0), 14, STEEL)
    d.line([(-3.24, 1.42), (-3.48, 1.42)], .11, GRILLE, off=.008, step=1)
    # SNCF in a thin frame on one end of a side and the number on its other end: each half has one of them, and is turned round for the other half.
    if side > 0:
        size = .20
        long = (4 * .72 + 3 * .16) * size
        T.word(s, "SNCF", lambda u, v: (flank(-5, 1.5) + .004, -5.15 + u, 1.50 + v), (1, 0, 0), size, part=BAND)
        d.outline([(-5.22, 1.45), (-5.15 + long + .11, 1.45), (-5.15 + long + .11, 1.75), (-5.22, 1.75)], w=.012, part=BAND)
    else:
        at = lambda u: (-flank(-5, 1.6) - .004, -4.70 - u, 1.60)
        M.figure(s, "BB-72", at(.17), (-1, 0, 0), .20, .8, BAND, bold=.2)
        for place in range(2):
            for k in range(10):
                M.figure(s, str(k), at(.44 + .095 * place), (-1, 0, 0), .20, .8, BAND, T.DIGITS + 10 * place + k, bold=.2)
    d.line([(-2.72, 1.50), (-2.84, 1.50)], .25, SLATE, off=.003, step=1)
    # What holds the springs: three posts in front of each bogie.
    for y in (-3.02, -3.89 - .5, -4.75 - .5):
        s.box((side * 1.30, y, .95), (.16, .30, .42), SLATE)


def front(s, level):
    """Below the nose: the beam with buffers, hoses and treads, and the plough."""
    fine = level == 0
    xs = np.linspace(-1, 1, 9 if fine else 5)
    row = lambda z, w, y: [(w * u, y - .06 * abs(u) ** 4, z) for u in xs]
    rows = [(1.50, 1.376, -.545), (1.37, 1.376, -.555), (1.14, 1.376, -.575), (.87, 1.376, -.60)]
    for (a, part), (b, _) in zip([(rows[0], ZIGZAG), (rows[1], CONCRETE), (rows[2], SLATE)], [(r, 0) for r in rows[1:]]):
        loft(s, [row(*a), row(*b)], part, lambda m: (0, 1, 0))
    # From the beam's upper edge in to the foot of the nose.
    loft(s, [row(1.50, 1.376, -.545), [(edge_x(1.5) * u, face(edge_x(1.5) * u, 1.5), 1.50) for u in xs]], CONCRETE, lambda m: (0, 0, -1 if m.y > -.5 else 1))
    s.box((0, -1.35, .58), (2.3, .06, .74), UNDER)                     # or one looks in under it and out behind the first axle
    s.quad((-1.37, -.62, .87), (1.37, -.62, .87), (1.37, -2.5, .95), (-1.37, -2.5, .95), (0, 0, -1), UNDER)
    for x in (-.878, .878):
        if fine:
            s.spin([(0, .20), (.03, .20), (.03, .135), (.33, .135), (.33, .105), (.50, .105)], (x, -.58, 1.06), (0, 1, 0), 14, [UNDER, UNDER, UNDER, UNDER, STEEL])
            plate = frame(x, .60, .88, 1.24, .12, 4)
            s.plate([(plate, UNDER)], lambda u, v: (u, -.015 - .10 * (u - x) ** 2, v), (0, 1, 0), (.12, .2))
            s.plate([(plate, UNDER)], lambda u, v: (u, -.055, v), (0, -1, 0))
            s.edge(plate, lambda u, v: (u, -.015 - .10 * (u - x) ** 2, v), lambda u, v: (u, -.055, v), UNDER, inwards=False)
        else:
            s.box((x, -.035, 1.06), (.60, .05, .36), UNDER)
            s.box((x, -.30, 1.06), (.24, .52, .24), UNDER)
    low = [(-1.22, -.95, .42), (-1.02, -.52, .40), (-.5, -.30, .40), (.5, -.30, .40), (1.02, -.52, .40), (1.22, -.95, .42)]
    foot = [(x * 1.03, y + .10, .14) for x, y, _ in low]
    loft(s, [low, foot], UNDER, lambda m: (m.x * .4, 1, .2))
    loft(s, [low, foot], UNDER, lambda m: (-m.x * .4, -1, -.2))
    if not fine:
        return
    # Treads under the lamps and before the corners.
    for x, w in ((-1.06, .60), (0, .34), (1.06, .60)):
        y = face(x, 1.5) + .05
        s.box((x, y, 1.535), (w, .24, .028), STEEL)
    for side in (-1, 1):
        s.box((side * 1.47, -.95, 1.535), (.14, .55, .028), STEEL)
        s.tube([(side * 1.25, -.50, 1.30), (side * 1.25, -.44, 1.24), (side * 1.25, -.46, .55), (side * 1.19, -.50, .45), (side * 1.13, -.50, .58), (side * 1.12, -.58, .95)], .026, RUBBER, 6)
        for x, drop in ((.33, .50), (.50, .42)):
            s.tube([(side * x, -.58, 1.30), (side * x, -.45, 1.34), (side * (x - .03), -.36, 1.20), (side * (x - .05), -.38, drop)], .024, RUBBER, 6)
        s.box((side * 1.16, -.50, 1.66), (.09, .10, .15), LEDGE)
    s.box((0, -.56, 1.06), (.95, .03, .44), SLATE)
    s.box((0, -.42, 1.04), (.07, .28, .12), WHEEL)
    s.tube([(0, -.30, 1.03), (0, -.25, .86), (0, -.27, .62)], .035, WHEEL, 6)
    for x in (-.07, .07):
        s.tube([(x, -.32, 1.0), (x, -.27, .68)], .018, WHEEL, 5)


def lamps(s):
    """On each side a white lamp and a red one in bright rings, on a common panel."""
    for side in (-1, 1):
        at = lambda x, z, off: (side * x, face(x, z) + off, z)
        pod = [(.79 + .145 * math.cos(t), 1.74 + .145 * math.sin(t)) for t in np.linspace(-1.9, 1.75, 9)] + [(.53 + .125 * math.cos(t), 1.70 + .125 * math.sin(t)) for t in np.linspace(1.75, 4.4, 7)]
        s.plate([(pod, CONCRETE)], lambda u, v: at(u, v, .035), (0, 1, 0))
        s.edge(pod, lambda u, v: at(u, v, .035), lambda u, v: at(u, v, -.01), CONCRETE, inwards=False)
        for x, z, r, part in ((.79, 1.74, .100, HEAD), (.53, 1.70, .080, TAIL)):
            y = face(x, z)
            s.spin([(.03, r + .028), (.075, r + .022), (.075, r), (.055, r)], (side * x, y, z), (0, 1, 0), 18, STEEL)
            s.spin([(.055, r), (.070, r * .6), (.074, 0)], (side * x, y, z), (0, 1, 0), 18, part)


def cab_of(s):
    """The little one sees of the cab: desk, seats, the wall behind them."""
    back = -3.0
    s.quad((-1.36, back, 1.5), (1.36, back, 1.5), (1.36, back, 3.38), (-1.36, back, 3.38), (0, 1, 0), CAB)
    s.quad((-1.36, back, 3.36), (1.36, back, 3.36), (1.18, -.88, 3.28), (-1.18, -.88, 3.28), (0, 0, -1), CAB)
    s.quad((-1.20, -1.0, 2.62), (1.20, -1.0, 2.62), (1.20, -1.55, 2.48), (-1.20, -1.55, 2.48), (0, 0, 1), CAB)
    s.quad((-1.20, -1.55, 2.48), (1.20, -1.55, 2.48), (1.20, -1.55, 1.6), (-1.20, -1.55, 1.6), (0, -1, 0), CAB)
    s.quad((-1.36, -1.0, 1.60), (1.36, -1.0, 1.60), (1.36, back, 1.60), (-1.36, back, 1.60), (0, 0, 1), CAB)
    for side in (-1, 1):
        s.quad((side * 1.40, -1.08, 1.6), (side * 1.40, back, 1.6), (side * 1.38, back, 2.62), (side * 1.38, -1.08, 2.62), (-side, 0, 0), CAB)
        s.box((side * .62, -2.25, 2.10), (.50, .48, .12), CAB)
        s.box((side * .62, -2.50, 2.50), (.48, .10, .72), CAB)


def on_the_roof(s, level):
    """Louvres for the brake's resistors in the middle, cables and insulators, a collector at each end. Here 0 is the middle."""
    at = lambda y: y
    for y0, y1, w, z in ((3.2, -3.2, .78, 3.93),):
        for side in (-1, 1):
            s.quad((side * (w + .10), y0, 3.69), (side * (w + .10), y1, 3.69), (side * w, y1, z), (side * w, y0, z), (side, 0, .2), LOUVRE)
            if level == 0:
                for y in np.arange(y0, y1 - .01, -.64):
                    s.box((side * (w + .05), y, 3.81), (.10, .05, .25), SLATE)
                for k in range(5):
                    h = 3.72 + k * .045
                    s.quad((side * (w + .105 - k * .019), y0, h), (side * (w + .105 - k * .019), y1, h), (side * (w + .075 - k * .019), y1, h + .02), (side * (w + .075 - k * .019), y0, h + .02), (side, 0, .8), SLATE)
        s.quad((-w, y0, z), (w, y0, z), (w, y1, z), (-w, y1, z), (0, 0, 1), SLATE)
        for y, way in ((y0, 1), (y1, -1)):
            s.quad((-w - .10, y, 3.69), (w + .10, y, 3.69), (w, y, z), (-w, y, z), (0, way, 0), SLATE)
    if level == 2:
        return
    flip = lambda y: -y
    z = 3.71
    for turn, y0 in ((at, -4.85), (flip, -4.85)):
        T.stand(s, turn, y0, level, z=z)
    T.raised(s, at, -4.85, level, z=z)                     # the one at the rear is up
    T.folded(s, flip, -4.85, level, z=z)
    if level == 0:
        s.tube([(.35, 5.6, 3.98), (.35, 3.2, 4.02), (.35, -3.2, 4.02), (.35, -5.6, 3.98)], .018, WHEEL, 6)
        for y in (3.6, 1.2, -1.2, -3.6):
            s.spin([(0, .05), (.06, .07), (.10, .05), (.16, .065), (.22, .03)], (.35, y, 3.80 if abs(y) < 3.2 else z), (0, 0, 1), 8, WALL)
        for side in (-1, 1):
            # Its horns.
            for x in (-.16, .10):
                s.spin([(0, .03), (.20, .035), (.32, .085)] if side > 0 else [(-.32, .085), (-.20, .035), (0, .03)], (x * side, side * (MID - 1.55), 3.83), (0, 1, 0), 10, UNDER)
            s.box((0, side * (MID - 1.58), 3.76), (.40, .12, .10), UNDER)


def turned(s, k):
    """Once more everything from the k-th point on, turned round."""
    n = len(s.verts)
    first = next(i for i, f in enumerate(s.faces) if min(f) >= k) if k else 0
    s.verts += [(-x, -y, z) for x, y, z in s.verts[k:n]]
    faces, parts, marks = s.faces[first:], s.parts[first:], s.marks[first:]
    s.faces += [tuple(i - k + n for i in f) for f in faces]
    s.parts += parts
    s.marks += marks


def loco(level, name):
    s, g = Shape(), Shape()
    half_loco(s, g, level)
    for shape in (s, g):
        shape.verts = [(x, y + MID, z) for x, y, z in shape.verts]
        turned(shape, 0)
    on_the_roof(s, level)
    # Between the bogies.
    if level < 2:
        for y, way in ((2.2, 1), (-2.2, -1)):
            s.box((0, y, .84), (2.5, .10, .50), UNDER)
        s.box((0, 0, .86), (2.2, 4.4, .46), UNDER)
        for side in (-1, 1):
            s.tube([(side * 1.05, 1.55, .62), (side * 1.05, -1.55, .62)], .27, SLATE, 16 if level == 0 else 6, ends=True)
            if level == 0:
                for y in (-1.0, 1.0):
                    s.tube([(side * 1.05, y - .03, .62), (side * 1.05, y + .03, .62)], .285, UNDER, 16)
    else:
        s.box((0, 0, .75), (2.5, 4.6, .60), UNDER)
    s.quad((-1.45, 6.4, 1.10), (1.45, 6.4, 1.10), (1.45, -6.4, 1.10), (-1.45, -6.4, 1.10), (0, 0, -1), UNDER)
    return T.finish(s, g, level, name)


def bogie_loco(level, name):
    """One motor for both axles, big wheels, the frame outside them with a pair of coils beside each axle."""
    s, g = Shape(), Shape()
    half, R = 1.40, .625
    n = {0: 30, 1: 12, 2: 7}[level]
    wheels(s, half, R, n, level, False)
    if level == 2:
        s.box((0, 0, .72), (2.1, 3.6, .55), UNDER)
        return T.finish(s, g, 1, name)
    s.box((0, 0, .80), (1.25, 2.6, .60), UNDER)
    for side in (-1, 1):
        x = side * 1.04
        s.box((x, 0, .70), (.18, 1.5, .28), UNDER)
        s.box((x, 0, .98), (.16, 3.9, .12), UNDER)
        for way in (-1, 1):
            y = way * half
            s.box((x + side * .02, y, R), (.26, .34, .34), UNDER)
            if level:
                continue
            s.disc((x + side * .156, y, R), (side, 0, 0), .13, 12, WHEEL)
            for e in (-1, 1):
                for k in range(6):
                    s.spin([(-.018, .105), (.018, .105)], (x + side * .03, y + e * .31, .52 + k * .068), (0, 0, 1), 10, STEEL if k % 2 else WHEEL)
                s.spin([(-.20, .07), (.22, .07)], (x + side * .03, y + e * .31, .70), (0, 0, 1), 8, HOLE)
                s.spin([(-.03, 0), (-.03, .13), (.02, .13), (.02, 0)], (x + side * .03, y + e * .31, .47), (0, 0, 1), 10, UNDER)
            s.box((side * .735, y + way * .74, .42), (.10, .08, .46), UNDER)
            s.tube([(side * .735, y + way * .74, .95), (side * .735, y + way * .68, .18)], .02, STEEL, 6)
        if level == 0:
            s.tube([(side * 1.17, -.60, .78), (side * 1.17, .60, .78)], .05, STEEL, 8, ends=True)
            for y in (-.45, .45):
                s.spin([(0, .15), (.06, .15), (.07, .12), (.13, .15), (.14, .12), (.20, .15), (.21, .12), (.27, .15)], (side * 1.05, y, .84), (0, 0, 1), 12, RUBBER)
    return T.finish(s, g, 1, name)


MODELS = (("loco", loco), ("coach", coach), ("bogie_loco", bogie_loco), ("bogie_coach", bogie_coach))


def light_of(name):
    def light(p):
        """The least light inside: lit day and night. And what the baked sky makes too dark: the steps of a door."""
        if name == "coach" and abs(p.x) < INNER + .03 and p.z > FLOOR_Z - .01 and abs(p.y) < 10.35:
            return .80
        if name == "coach" and 10.5 < abs(p.y) < 11.7 and abs(p.x) > 1.0:
            return .55
        return .10
    return light


def main():
    bpy.ops.wm.read_homefile(use_empty=True)
    kit.MATS.clear()
    T.paints()
    objects = []
    for name, make in MODELS:
        made = [o for level, tail in enumerate(("", "_far", "_tiny")) for o in make(level, name + tail)]
        print("TRIS", name, [(o.name, kit.count(o)) for o in made])
        objects += made
    if "--preview" in kit.ARGS:
        pictures(objects, kit.option("--preview"), kit.option("--shots", "front,side,coach").split(","))
        return
    T.export(objects, light_of, "corail.glb")


def pictures(objects, folder, shots):
    """A locomotive with two coaches behind it."""
    first = -MID - LONG / 2
    place = {"loco": [0], "coach": [first, first - LONG], "bogie_loco": [LOCO_PIVOT, -LOCO_PIVOT], "bogie_coach": [first + k * PIVOT - n * LONG for k in (1, -1) for n in (0, 1)]}
    views = {"front": ((4.6, 17.5, 2.3), (.3, 7.4, 1.9), 42), "side": ((16, 4, 2.4), (0, 1.5, 2.0), 30), "face": ((0, 22, 2.0), (0, 8, 2.2), 75), "high": ((7, 15, 8), (0, 3, 3), 34), "nose": ((3.0, 12.6, 2.6), (.5, 8.0, 2.1), 38),
             "flank": ((5.0, 9.5, 2.2), (1.4, 5.2, 2.0), 32), "coach": ((9, first + 2, 2.3), (0, first, 2.1), 24), "door": ((3.9, first + 8.9, 2.2), (1.3, first + 11.2, 2.0), 30), "gap": ((4.5, -11.5, 2.5), (.8, -8.9, 2.1), 30),
             "roof": ((6, first + 20, 7), (0, first + 8, 3.4), 34), "end": ((3.5, first - LONG * 1.5 - 5.0, 2.4), (0, first - LONG * 1.5 + .2, 2.1), 34), "inside": ((0, first + 9.9, 2.75), (0, first, 2.2), 20), "bogie": ((3.4, first + PIVOT + .8, .9), (1, first + PIVOT, .65), 34),
             "bogie2": ((3.6, LOCO_PIVOT + 1.2, .9), (1, LOCO_PIVOT, .75), 30), "long": ((12, 20, 4), (0, -12, 2), 40)}
    T.look_at(objects, place, views, folder, shots, "corail")


if __name__ == "__main__":
    main()
