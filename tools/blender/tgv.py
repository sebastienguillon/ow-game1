"""The TGV Sud-Est of 1981, in its orange: 200 m, two cars that pull and eight articulated ones in between.

  blender --background --python tools/blender/tgv.py -- <out dir> [--preview dir] [--shots a,b]

It uses the tools of mp73.py (read that first), with parts of its own for shaders/tgv.gdshader. Where the skin lies is in tgv_lines.py. The file has five models: "motor" (a car that pulls), "end" (the one behind it,
with a bogie of its own and a room for luggage), "middle" (six of these), "bogie_motor" and "bogie". Each comes as it is close by, with "_glass", and as "_far" and "_tiny".
+Y is the front, Z = 0 the top of the rails. The origin lies in the middle between the two bogies or joints that carry the car, so that Railway lays it on the track by them.

UV.x is the part, UV.y the mark: 1 and 3 a door on the right and on the left side, which comes out of the wall and slides forwards, 5 what turns with a wheel, 8 + 10 * place + d a figure d of the train's number,
30 what only a car of the first class shows, 31 one of the second.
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
import tgv_lines as L
from mp73 import Shape, frame

(ORANGE, WHITE, BAND, ROOF, PANEL, GLASS, RUBBER, STEEL, UNDER, WHEEL, HEAD, TAIL, BOWL, GRILLE, LETTER, MASK, WALL, FIRST, SECOND, FLOOR, TUBE, SPOILER, CAB, HOLE, STRIPED) = range(25)
M.LOOKS = {ORANGE: ((.78, .16, .02), 0, .3), WHITE: ((.72, .71, .67), 0, .35), BAND: ((.055, .055, .06), 0, .2), ROOF: ((.19, .20, .22), 0, .45), PANEL: ((.035, .033, .03), 0, .5), GLASS: ((.02, .022, .025), 0, .03),
           RUBBER: ((.012, .012, .013), 0, .7), STEEL: ((.5, .51, .52), 1, .35), UNDER: ((.045, .04, .035), 0, .8), WHEEL: ((.16, .15, .14), .5, .5), HEAD: ((.9, .9, .85), 0, .1), TAIL: ((.45, .01, .01), 0, .1),
           BOWL: ((.05, .05, .055), 0, .3), GRILLE: ((.05, .05, .052), 0, .6), LETTER: ((.8, .8, .78), 0, .4), MASK: ((.11, .12, .135), 0, .45), WALL: ((.55, .51, .42), 0, .6), FIRST: ((.33, .09, .02), 0, .9),
           SECOND: ((.05, .12, .30), 0, .6), FLOOR: ((.07, .08, .05), 0, .9), TUBE: ((1, 1, .95), 0, .4), SPOILER: ((.13, .13, .14), 0, .4), CAB: ((.03, .03, .032), 0, .7), HOLE: ((.008, .008, .008), 0, .9), STRIPED: ((.8, .8, .78), 0, .4)}
DOOR_R, DOOR_L, TURNS, DIGITS, IS_FIRST, IS_SECOND = 1, 3, 5, 8, 30, 31

MID = (L.PIVOTS[0] + L.PIVOTS[1]) / 2          # from the tip of the nose to the origin of a car that pulls,
MID_END = (L.BOGIE_AT + L.END) / 2             # and from its outer end to that of the next one
OPEN = (1.68, 2.10)            # half an opening for a bogie, at its upper edge and at the foot of the skirts,
OPEN_Z = .92                   # and how high it is
FOOT = .33
DOOR_W, DOOR_LO, DOOR_HI = .92, 1.10, 3.04
PANE_W, PANE_LO, PANE_HI = 1.48, 1.86, 2.47
FLOOR_Z = 1.20
INNER = 1.305                  # the inner side of the walls
CEILING = 3.16
GAP = .07                      # a car ends so far before the joint


def skin(y):
    """Half the width at a height, for a place y that counts from the nose (or None: the straight body)."""
    return L.flank if y > L.CAB else (lambda _, z: L.half(z))


class Side:
    """One side of a car: `shift` is where the nose, or the outer end, lies. Everything is drawn in (y, z), y counted from there."""

    def __init__(self, s, side, shift, motor=False):
        self.s, self.side, self.shift, self.motor = s, side, shift, motor
        self.out = (side, 0, .05)

    def x(self, y, z):
        return float(L.flank(y, z)) if self.motor and y > L.CAB else float(L.half(z))

    def at(self, off=0.0):
        return lambda y, z: (self.side * (self.x(y, z) + off), y + self.shift, z)

    def line(self, pts, w=.014, part=RUBBER, off=.002, step=.16, mark=0):
        """A strip along a line: joints, hatches, seams."""
        for (a, b) in zip(pts[:-1], pts[1:]):
            a, b = np.array(a, float), np.array(b, float)
            d = b - a
            n = np.array([-d[1], d[0]]) / np.hypot(*d) * w / 2
            k = max(int(np.hypot(*d) / step), 1)
            rows = [a + d * i / k for i in range(k + 1)]
            p = self.at(off)
            for q, r in zip(rows[:-1], rows[1:]):
                self.s.quad(p(*(q - n)), p(*(r - n)), p(*(r + n)), p(*(q + n)), self.out, part, mark)

    def outline(self, ring, **kw):
        self.line(list(ring) + [ring[0]], **kw)


def glyph(c):
    """The letters of the railway, as quads in a field of .72 x 1."""
    w, t = .72, .19
    R = lambda a, b, c, d: [(a, b), (c, b), (c, d), (a, d)]
    return {"S": [R(0, 1 - t, w, 1), R(0, .5, t, 1 - t), R(0, .5 - t / 2, w, .5 + t / 2), R(w - t, t, w, .5), R(0, 0, w, t)],
            "N": [R(0, 0, t, 1), R(w - t, 0, w, 1), [(t * .6, 1), (t * 1.7, 1), (w - t * .6, 0), (w - t * 1.7, 0)]],
            "C": [R(0, 0, t, 1), R(t, 1 - t, w, 1), R(t, 0, w, t)],
            "F": [R(0, 0, t, 1), R(t, 1 - t, w, 1), R(t, .5 - t / 2, w * .86, .5 + t / 2)],
            "T": [R(0, 1 - t, w, 1), R(w / 2 - t / 2, 0, w / 2 + t / 2, 1 - t)],
            "G": [R(0, 0, t, 1), R(t, 1 - t, w, 1), R(t, 0, w, t), R(w - t, t, w, .52), R(w * .5, .52 - t, w - t, .52)],
            "V": [[(0, 1), (t * 1.1, 1), (w / 2 + t * .45, 0), (w / 2 - t * .45, 0)], [(w - t * 1.1, 1), (w, 1), (w / 2 + t * .45, 0), (w / 2 - t * .45, 0)]]}[c]


def word(s, text, place, out, size, gap=.16, lean=.22, part=LETTER, wide=1.0):
    """place(u, v): from the lower left corner of the word, in metres to the right and up."""
    u = 0.0
    for c in text:
        for q in glyph(c):
            n = 3 if part == STRIPED else 1
            p = [place((u + (a * wide + lean * b)) * size, b * size) for a, b in q]
            s.quad(*p, out, part)
        u += .72 * wide + gap
    return u * size


def number(side, y, z, height):
    """Two figures of the train's number. All ten stand in each place: the shader keeps the one that is meant."""
    s = side.s
    for place in range(2):
        for d in range(10):
            # Read from left to right, which is forwards on the right side.
            at = y + side.side * (place - .5) * height * .80
            k = len(s.verts)
            x = side.x(y, z) + .004
            M.figure(s, str(d), (side.side * x, at + side.shift, z), (side.side, 0, 0), height * 1.38, 1.0, LETTER, DIGITS + 10 * place + d, bold=1.4)
            for i in range(k, len(s.verts)):
                v = s.verts[i]
                s.verts[i] = (side.side * (side.x(v[1] - side.shift, v[2]) + .004), v[1] + side.side * (v[2] - z) * .20, v[2])


def skirt(y0, y1, holes):
    """The lower edge of a side from y0 (ahead) back to y1, with an opening for each bogie."""
    ring = [(y0, FOOT)]
    for h in holes:
        if y0 > h > y1:
            ring += [(h + OPEN[1], FOOT), (h + OPEN[0], OPEN_Z), (h - OPEN[0], OPEN_Z), (h - OPEN[1], FOOT)]
    return ring + [(y1, FOOT)]


def roof(s, y0, y1, level, top=None):
    """From the gutter up to the middle. top: so far inwards only (something stands on the rest)."""
    pts = [tuple(p) for p in L.SECTION[10:]]
    if level == 2:
        pts = [pts[0], pts[2], pts[-1]]
    if top:
        pts = [p for p in pts if p[0] >= top]
    for side in (-1, 1):
        for (a, b), (c, d) in zip(pts[:-1], pts[1:]):
            s.quad((side * a, y0, b), (side * c, y0, d), (side * c, y1, d), (side * a, y1, b), (side * .3, 0, 1), ROOF)
        # The gutter.
        if level == 0:
            s.quad((side * 1.276, y0, 3.245), (side * 1.276, y1, 3.245), (side * 1.262, y1, 3.275), (side * 1.262, y0, 3.275), (side, 0, .4), ROOF)


def end_wall(s, y, way, part=RUBBER, high=3.485):
    ring = [(x, z) for x, z in L.SECTION]
    ring = ring + [(-x, z) for x, z in ring[::-1][1:]]
    s.plate([([(a, b) for a, b in ring], part)], lambda u, v: (u, y, v), (0, way, 0))


# --- The car that pulls ---------------------------------------------------------------------------------

def loft(s, rows, part, out):
    """A skin over rows of points, all with as many. out(p): the side it is seen from. Its faces share their corners: each with its own, they were all shaded flat."""
    verts, faces, known = [], [], {}

    def corner(p):
        key = tuple(round(c, 5) for c in p)
        if key not in known:
            known[key] = len(verts)
            verts.append(Vector(p))
        return known[key]
    for a, b in zip(rows[:-1], rows[1:]):
        for i in range(len(a) - 1):
            keep = list(dict.fromkeys(corner(p) for p in (a[i], a[i + 1], b[i + 1], b[i])))
            if len(keep) < 3:
                continue
            q = [verts[k] for k in keep]
            n = (q[2] - q[0]).cross(q[3] - q[1]) if len(q) == 4 else (q[1] - q[0]).cross(q[2] - q[0])
            if n.length < 1e-9:
                continue
            faces.append(tuple(keep if n.dot(Vector(out(sum(q, Vector()) / len(q)))) > 0 else keep[::-1]))
    s.add(verts, faces, part)


def along(curve, n):
    """n + 1 points along a curve given by some, evenly and smoothly."""
    c = np.array(curve, float)
    d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(c, axis=0), axis=1))]
    t = np.linspace(0, d[-1], n + 1)
    return np.stack([L.smooth(np.c_[d, c[:, k]])(t) for k in range(c.shape[1])], 1)


def both(curve):
    """A line from the middle to the side, carried on from side to side."""
    c = np.array(curve, float)
    return np.r_[c[::-1] * [-1, 1, 1], c[1:]]


def rounded(ring, r, n=3):
    """The ring with round corners."""
    p = [np.array(q, float) for q in ring]
    out = []
    for i in range(len(p)):
        e, f = p[i - 1] - p[i], p[(i + 1) % len(p)] - p[i]
        k = min(r, .45 * np.linalg.norm(e), .45 * np.linalg.norm(f))
        e, f = e / np.linalg.norm(e) * k, f / np.linalg.norm(f) * k
        out += [tuple(p[i] + e * (1 - w) ** 2 + f * w ** 2) for w in np.linspace(0, 1, n + 1)]
    return out


def finer(ring, step):
    out = []
    for (a, b), (c, d) in zip(ring, ring[1:] + ring[:1]):
        k = max(int(math.hypot(c - a, d - b) / step), 1)
        out += [(a + (c - a) * i / k, b + (d - b) * i / k) for i in range(k)]
    return out


LOW = -3.22                    # where the opening of the first bogie cuts the crease above the apron


def foot_of(level):
    """The crease over the apron, along the flank: where the sides end and the apron begins."""
    return [(y, L.HOOD_FOOT[1]) for y in np.linspace(L.HOOD_FOOT[0], LOW, (9, 5, 3)[level])]


def nose(s, g, level):
    n = (12, 6, 3)[level]
    at = lambda y: y + MID
    # How the cover's columns are spread, from the middle to the seam at the flank.
    xs = np.r_[np.linspace(0, .78, n + 1), np.linspace(.78, .94, max(n // 3, 1) + 1)[1:], .967]
    xs = np.r_[-xs[::-1], xs[1:]]
    back = lambda x: -(.303 + .282 * (abs(x) / .967) ** 2)
    # The bonnet: between both creases, from the cover's seam up to the glass.
    crease = [(float(L.crease_x(t)), -t) for t in np.linspace(.585, 3.72, (22, 9, 4)[level])]
    foot = [(x, -y) for x, y, _ in both(along(L.FOOT[:7], n))]
    foot = [(x, y) for x, y in foot if y > -3.70]
    ring = crease + foot[::-1] + [(-x, y) for x, y in crease[::-1]] + [(x, back(x)) for x in xs[1:-1]]
    regions = [(ring, ORANGE)]
    for side in (-1, 1):
        q = [(side * x, y) for x, y in L.LENS]
        if level == 0:
            q = rounded(q, .035)
            regions += [(finer(ringed(q, .020), .06), RUBBER), (finer(q, .06), None)]
        else:
            regions.append((q, BOWL))
            if level == 1:
                for (x, y, r), part in zip(L.LAMPS, (HEAD, TAIL)):
                    regions.append(([(side * x + r * math.cos(t), y + r * math.sin(t)) for t in np.arange(6) * math.pi / 3], part))
    place = lambda off=0.0: (lambda x, y: (x, at(y), float(L.top(x, y)) + off))
    s.plate(regions, place(), (0, .5, 1), ((.12, .12), (.3, .35), (.6, 1.0))[level])
    # The cover before the coupling. Its last column lies on the seam at the flank, whose upper end is the corner of the bonnet.
    fy = lambda x: -float(L.front(min(abs(x), 1.0)))

    def seam(x, z):
        y = np.interp(z, [L.HOOD_FOOT[1], 1.468], [L.HOOD_FOOT[0], -.585])
        return (math.copysign(float(L.flank(y, z)), x), at(y), z)
    last = (0, len(xs) - 1)
    upper = [(x, at(back(x)), float(L.top(x, back(x)))) for x in xs]
    edge = [upper[i] if i in last else (x, at(fy(x)), float(L.lip(x))) for i, x in enumerate(xs)]
    inner = [tuple(np.array(a) * .55 + np.array(b) * .45 + [0, 0, .012 * (1 - abs(x) / .967)]) for x, a, b in zip(xs, upper, edge)]
    chin = [seam(x, L.HOOD_FOOT[1]) if i in last else (x, at(fy(x) - .03), float(L.chin(x))) for i, x in enumerate(xs)]
    half = [seam(x, 1.14) if i in last else (x, at(fy(x) + .012 * (1 - abs(x))), (float(L.lip(x)) + float(L.chin(x))) / 2) for i, x in enumerate(xs)]
    loft(s, [upper, inner, edge] if level == 0 else [upper, edge], ORANGE, lambda m: (0, .4, 1))
    loft(s, [edge, half, chin] if level == 0 else [edge, chin], ORANGE, lambda m: (m.x, 1, 0))
    for side in (-1, 1):
        # Dark behind that seam.
        s.quad((side * .90, at(-.50), .84), (side * .95, at(-.85), .84), (side * .93, at(-.85), 1.44), (side * .90, at(-.50), 1.38), (side, .3, 0), HOLE)
    # The apron goes back below it to a neck, and on along both flanks to the opening of the bogie. Under its edge hangs the plough, which ends where the apron does.
    sides = foot_of(level)[1:]
    top, neck, blade = list(chin), [], []
    for x in xs:
        k = abs(x) / .967
        y = -.41 - .64 * k ** 2.6
        neck.append((.86 * k * np.sign(x), at(y), .47))
        blade.append((.97 * k * np.sign(x), at(y + .13 - .02 * k), .215))
    for side in (-1, 1):
        tops, necks, blades = [], [], []
        for i, (y, z) in enumerate(sides):
            k = (i + 1) / len(sides)
            b = -1.05 + (-2.80 + 1.05) * k
            zb = .47 - .03 * k
            x = float(L.flank(b, zb))
            tops.append((side * float(L.flank(y, z)), at(y), z))
            necks.append((side * x, at(b), zb))
            blades.append((side * (x + .11 * (1 - k)), at(b + .11 * (1 - k)), .215 + (zb - .215) * k ** 1.4))
        if side > 0:
            top, neck, blade = top + tops, neck + necks, blade + blades
        else:
            top, neck, blade = tops[::-1] + top, necks[::-1] + neck, blades[::-1] + blade
    loft(s, [top, neck], ORANGE, lambda m: (m.x * (1 if m.y < at(-.9) else .5), 1 if m.y > at(-.9) else 0, -.4))
    inwards = lambda row, w, dz: [(x * w, y - .02, z + dz) for x, y, z in row]
    loft(s, [inwards(neck, .985, .02), blade], SPOILER, lambda m: (m.x, .6, .3))
    if level < 2:
        loft(s, [blade, [(x * .8, y - .12, z + .10) for x, y, z in blade]], UNDER, lambda m: (0, 0, -1))
    # The glass around the cab, and the roof above it.
    m = (16, 8, 4)[level]
    foot, head = both(along(L.FOOT, m)), both(along(L.HEAD, m))
    flip = lambda row: [(x, at(-y), z) for x, y, z in row]
    fl, hl = flip(foot), flip(head)
    total = len(foot) - 1

    def band(u, v, off=0.0):
        """u: along the band from side to side (0 to 1), v: up."""
        k = min(max(u, 0.0), 1.0) * total
        i = min(int(k), total - 1)
        p = (Vector(fl[i]).lerp(Vector(fl[i + 1]), k - i)).lerp(Vector(hl[i]).lerp(Vector(hl[i + 1]), k - i), v)
        if off:
            a, b = Vector(fl[i]), Vector(fl[i + 1])
            n_ = (b - a).cross(Vector(hl[i]) - a).normalized()
            if n_.dot(Vector((p.x, 1.2, .5))) < 0:
                n_.negate()
            p += n_ * off
        return tuple(p)
    edge_ = [(0, 0), *[(k / (2 * m), 0) for k in range(1, 2 * m)], (1, 0), (1, 1), *[(k / (2 * m), 1) for k in range(2 * m - 1, 0, -1)], (0, 1)]
    regions = [(edge_, MASK)]
    spots = []
    for side in (-1, 1):
        for (a, b), lo, hi, (sa, sb) in PANES_CAB:
            # Between these places, the lower and the upper edge.
            q = [(a[0], lo), (b[0], lo), (b[1], hi), (a[1], hi)]
            q = [(.5 + side * (u - .5), v) for u, v in q]
            spots.append(q)
            if level == 0:
                regions += [(q, None)]
            else:
                regions.append((q, GLASS))
    s.plate(regions, band, (0, .6, .4), (.04, .25) if level == 0 else None)
    if level == 0:
        for q in spots:
            ring = []
            for (a, b), (c, d) in zip(q, q[1:] + q[:1]):
                for k in range(6):
                    ring.append((a + (c - a) * k / 6, b + (d - b) * k / 6))
            g.plate([(ring, GLASS)], lambda u, v: band(u, v, -.012), (0, .6, .4), (.04, .3))
            s.edge(ring, lambda u, v: band(u, v, .002), lambda u, v: band(u, v, -.05), RUBBER)
        # The ledge of the bonnet below the screens.
        ledge = [(x * 1.008, y + .05, z - .012) for x, y, z in fl]
        loft(s, [[(x, y, z + .004) for x, y, z in fl], [(x, y, z + .012) for x, y, z in ledge]], ORANGE, lambda p: (0, .2, 1))
    cab_roof(s, hl, level)
    if level == 0:
        lamps(s, g, place=lambda x, y, off=0.0: (x, at(y), float(L.top(x, y)) + off))
        front_of(s, at, fy)
        cab_room(s, at, fl, hl)
        # The joint behind the cover.
        for (x0, y0, z0), (x1, y1, z1) in zip(upper[:-1], upper[1:]):
            s.quad((x0, y0 - .008, z0 + .008), (x1, y1 - .008, z1 + .008), (x1, y1 + .008, z1 + .002), (x0, y0 + .008, z0 + .002), (0, .4, 1), HOLE)


# The panes around the cab, in shares along the band (0 and 1 are its two ends, .5 the middle): (at the foot, at the head) of the inner and of the outer end, then the lower and the upper edge.
PANES_CAB = [(((.535, .538), (.722, .665)), .07, .92, (0, 0)), (((.752, .700), (.835, .818)), .08, .92, (0, 0)), (((.872, .862), (.965, .962)), .08, .93, (0, 0))]


def mix(rows, u):
    k = u * (len(rows) - 1)
    i = min(int(k), len(rows) - 2)
    return np.array(rows[i]) * (1 - (k - i)) + np.array(rows[i + 1]) * (k - i)


def ringed(ring, w):
    """The ring grown by w."""
    p = np.array(ring, float)
    turn = math.copysign(1, sum(a[0] * b[1] - a[1] * b[0] for a, b in zip(p, np.roll(p, -1, 0))))
    out = []
    for i in range(len(p)):
        e, f = p[i] - p[i - 1], p[(i + 1) % len(p)] - p[i]
        e, f = e / np.linalg.norm(e), f / np.linalg.norm(f)
        n = np.array([e[1] + f[1], -e[0] - f[0]]) * turn
        out.append(tuple(p[i] + n * w / max(1 + e @ f, .4)))
    return out


def cab_roof(s, head, level):
    """Orange over the glass, then grey up to the middle: as round at the front as at the sides, but drawn out."""
    rise = np.array([(1.268 - x, z - 3.26) for x, z in L.SECTION[10:]])
    far = Vector((0, MID - 5.6, 0))
    rows = []
    steps = {0: (0, .06, .13, .22, .35, .5, .7, .88, 1), 1: (0, .1, .3, .6, 1), 2: (0, .3, 1)}[level]
    gutter = [(x * .982, y - (.10 if abs(x) < 1.1 else .10 * max(0, (1.25 - abs(x)) / .15)), 3.255 if level < 2 else z + .07) for x, y, z in head]
    loft(s, [head, gutter], ORANGE, lambda m: (m.x, 1, .4))
    for t in steps:
        row = []
        for x, y, z in gutter:
            # Towards a line in the middle of the roof, which begins behind the front.
            target = Vector((0, min(y - .95 * (1 - abs(x) / 1.268), MID - 4.1), 3.485))
            a = abs(x) / 1.268
            d = t * 1.268
            k = .55 + .45 * a                      # flatter at the front, and as high everywhere in the middle
            z_ = 3.255 + float(np.interp(d * (k + (1 - k) * t), rise[:, 0], rise[:, 1]))
            p = Vector((x, y, 0)).lerp(Vector((0, target.y, 0)), t)
            row.append((p.x, p.y, z_))
        rows.append(row)
    loft(s, rows, ROOF, lambda m: (m.x * .2, .2, 1))


def lamps(s, g, place):
    """Behind the glass, which leans back, is a dark box with a level floor and two lamps that look straight ahead."""
    near = np.array([(.245, -.465), (.285, -.435), (.955, -.745), (.985, -.775), (1.065, -1.115)])
    for side in (-1, 1):
        ring = finer(rounded([(side * x, y) for x, y in L.LENS], .035), .06)
        floor = lambda x, y: float(L.top(abs(x), np.interp(abs(x), near[:, 0], near[:, 1]))) - .05
        under = lambda x, y: (x, place(x, y)[1], min(floor(x, y), place(x, y, -.03)[2]))
        g.plate([(ring, GLASS)], lambda u, v: place(u, v, -.004), (0, .5, 1), (.09, .09))
        s.edge(ring, lambda u, v: place(u, v), under, BOWL)
        s.plate([(ring, BOWL)], under, (0, .5, 1), (.09, .09))
        for (x, y, r), part in zip(L.LAMPS, (HEAD, TAIL)):
            way = Vector((0, 1, 0))
            # Seen from ahead it lies there, but it stands as far back as the glass above it asks.
            c = Vector(place(side * x, y, -.005))
            high = lambda: max(c.z + r * math.sin(t) - float(L.top(abs(c.x + r * math.cos(t)), c.y - MID)) for t in np.arange(12) * math.pi / 6)
            while high() > -.012 and c.y > place(x, y - .15)[1]:
                c.y -= .005
            c.z -= max(high() + .012, 0)
            s.spin([(.0, 0), (.02, r * .5), (.008, r * .88)], c, way, 18, part)
            s.spin([(.008, r * .88), (.018, r * .93), (.0, r), (-.10, r * .9)], c, way, 18, [STEEL, STEEL, BOWL])


def front_of(s, at, fy):
    """The slats between the lamps, the grille with the name of the railway, and the joint in the cover."""
    a, b, c, d = L.SLATS
    w = (b - a) / 15
    for k in range(7):
        x = a + w * (2 * k + 1)
        ys = np.linspace(c + .03, d - .03, 4)
        for y0, y1 in zip(ys[:-1], ys[1:]):
            # The slats lean, as the lamps beside them do.
            p = lambda x, y: (x, at(y), float(L.top(x, y)) + .003)
            s.quad(p(x, y0), p(x + w, y0), p(x + w, y1), p(x, y1), (0, .5, 1), HOLE)
    xs = np.linspace(-.80, .80, 17)
    zs = (.925, 1.20)
    wall = lambda x, z, off: (x, at(fy(x)) + .012 + off, z)
    for x0, x1 in zip(xs[:-1], xs[1:]):
        s.quad(wall(x0, zs[0], .003), wall(x1, zs[0], .003), wall(x1, zs[1], .003), wall(x0, zs[1], .003), (0, 1, 0), GRILLE)
        for k in range(6):
            z = zs[0] + (zs[1] - zs[0]) * k / 5
            s.quad(wall(x0, z - .006, .012), wall(x1, z - .006, .012), wall(x1, z + .006, .012), wall(x0, z + .006, .012), (0, 1, .2), SPOILER)
    # Read from ahead: its first letter is on the train's right.
    size = .155
    word(s, "SNCF", lambda u, v: wall(.46 - u, .985 + v, .018), (0, 1, 0), size, gap=.34, wide=1.45, part=ROOF)
    # The joint down the middle of the cover, and the lever that hangs out of it.
    down = [(-.303, 1.522), (-.167, 1.440), (-.004, 1.318), (.030, 1.300), (.034, 1.19), (.034, .93), (.0, .86)]
    for (y0, z0), (y1, z1) in zip(down[:-1], down[1:]):
        s.quad((-.007, at(y0), z0), (.007, at(y0), z0), (.007, at(y1), z1), (-.007, at(y1), z1), (0, 1, .5), HOLE)
    s.tube([(-.05, at(-.06), .90), (-.055, at(-.01), .80), (-.07, at(.03), .70)], .012, STEEL, 6)


def cab_room(s, at, foot, head):
    """What one sees through the glass: a wall behind the driver, a desk, a seat."""
    back = -4.84
    s.quad((-1.3, at(back), 1.5), (1.3, at(back), 1.5), (1.3, at(back), 3.3), (-1.3, at(back), 3.3), (0, 1, 0), CAB)
    s.quad((-1.32, at(back), 2.05), (1.32, at(back), 2.05), (1.0, at(-2.9), 2.45), (-1.0, at(-2.9), 2.45), (0, 0, 1), CAB)
    s.box((0, at(-3.05), 2.45), (1.7, .5, .32), CAB)
    s.box((0, at(-4.05), 2.35), (.52, .12, .75), PANEL)
    s.box((0, at(-3.85), 2.02), (.52, .5, .12), PANEL)
    # Its ceiling, and its walls up to the glass.
    loft(s, [[(x * .97, max(y - .05, at(back)), 3.17) for x, y, z in head], [(x * .97, at(back), 3.17) for x, y, z in head]], CAB, lambda m: (0, 0, -1))
    loft(s, [[(x * .975, max(y - .04, at(back)), z - .01) for x, y, z in foot], [(x * .96, max(y - .05, at(back)), 2.0) for x, y, z in foot]], CAB, lambda m: (-m.x, -.3 if abs(m.x) < 1.2 else 0, 0))


def motor_side(s, g, side, level):
    d = Side(s, side, MID, True)
    rear = -L.MOTOR + GAP
    holes = [-L.PIVOTS[0], -L.PIVOTS[1]]
    low = skirt(-3.05, rear, holes)
    # The apron ends at the opening of the front bogie, which is cut at a slant.
    low = low[2:]
    crease = [(-t, float(L.crease_z(t))) for t in np.linspace(3.72, .585, (20, 9, 4)[level])]
    ring = crease + foot_of(level) + low + [(rear, L.ORANGE), (-4.86, L.ORANGE), (-4.86, 2.632), (-3.8, 2.642)]
    W, B, N = L.WHITE, L.BAND, L.LINE
    white = [(-.643, 1.322), (-1.0, 1.375), (-1.403, 1.428), (-2.1, 1.497), (-2.9, 1.553), (-3.74, W[1]), (rear, W[1]), (rear, W[0]), (-3.7, W[0]), (-.676, W[0])]
    band = [(-5.72, B[0]), (rear, B[0]), (rear, B[1]), (-6.155, B[1])]
    line = [(-5.63, B[0]), (-5.72, B[0]), (-6.155, B[1]), (rear, B[1]), (rear, N[1]), (-6.09, N[1])]
    regions = [(ring, ORANGE), (white, WHITE), (band, BAND), (line, WHITE)]
    regions += [([(-7.75, 1.62), (-16.35, 1.62), (-16.35, 2.575), (-7.75, 2.575)], PANEL), ([(-20.08, 1.62), (-20.76, 1.62), (-20.76, 2.50), (-20.08, 2.50)], PANEL)]
    place = d.at()
    s.plate(regions, place, d.out, ((.17, .13), (.8, .4), None)[level])
    if level == 2:
        return
    if level == 0:
        # The joints between the pieces of the nose, hatches, the door of the driver with its rails.
        d.line([(-.585, 1.468), (-.707, .828)], .018)
        d.line([(L.SEAM, float(L.crease_z(-L.SEAM)) - .004), (-1.36, .83)], .013)
        d.line([(L.CAB, 2.64), (L.CAB, .93)], .013)
        d.outline([(-1.49, 1.85), (-2.26, 2.20), (-2.26, 1.235), (-1.49, 1.235)], w=.010)
        d.outline([(-2.68, 1.60), (-3.0, 1.60), (-3.0, 1.30), (-2.68, 1.30)], w=.010)
        d.outline([(-4.06, 2.45), (-4.70, 2.45), (-4.70, 1.345), (-4.06, 1.345)], w=.009)
        d.line([(-5.58, 1.28), (-5.58, 3.07), (-5.98, 3.07), (-6.12, 2.70)], .010)
        d.line([(-5.58, 1.28), (-6.10, 1.28)], .010)
        d.line([(-2.2, 1.0), (-3.3, 1.0)], .008)
        d.line([(-7.1, .97), (-16.9, .97)], .008)
        for y in (-7.9, -9.6, -11.3, -13.0, -14.7):
            d.line([(y, .97), (y - .12, .40)], .008)
        for y in (-5.46, -6.22):
            d.line([(y, 1.25), (y, 2.58)], .055, HOLE)
            s.tube([(side * (L.half(z) + .035), y + MID, z) for z in (1.27, 1.6, 2.0, 2.56)], .014, STEEL, 6)
        d.line([(-10.9, 1.33), (-11.35, 1.33)], .12, PANEL, step=.5)
        for y in np.arange(-7.75, -16.4, -1.0755):
            d.line([(y, 1.62), (y, 2.575)], .012, BAND, off=.004)
        d.line([(-7.75, 1.61), (-16.35, 1.61)], .02, STEEL, off=.004, step=1.0)
        number(d, -4.38, 2.0, .205)
        # "TGV" on the dark band; it reads forwards on the right side.
        size = .66
        long = 3 * .72 * 1.0 * size + 2 * .16 * size + .22 * size
        base = -18.15 - side * long / 2
        word(s, "TGV", lambda u, v: (side * (L.half(1.76 + v) + .004), base + side * u + MID, 1.76 + v), (side, 0, 0), size, part=STRIPED)
        k = len(s.verts)
        M.figure(s, "Paris-Sud-Est", (side * (float(L.flank(-2.45, .90)) + .004), -2.45 + MID, .895), (side, 0, 0), .085, 1.0, LETTER, bold=.1)
        for i in range(k, len(s.verts)):
            x, y, z = s.verts[i]
            s.verts[i] = (side * (float(L.flank(y - MID, z)) + .004), y, z)
    else:
        size = .66
        base = -18.15 - side * 1.0
        word(s, "TGV", lambda u, v: (side * (L.half(1.76 + v) + .01), base + side * u + MID, 1.76 + v), (side, 0, 0), size, part=STRIPED)


def fairing(s, level):
    """What stands on the roof: the wedge behind the cab, the fans behind their louvres, the box with the current collector."""
    at = lambda y: y + MID
    n, m = ((10, 8), (5, 4), (2, 2))[level]
    us = np.linspace(-1, 1, 2 * n + 1)
    hs = np.array([(0, 0), (.1, .30), (.25, .60), (.6, .87), (1, 1)])
    rows = []
    for r in np.linspace(0, 1, m + 1) ** 1.3:
        row = []
        for u in us:
            a = abs(u)
            base = Vector((1.17 * math.copysign(a ** .9, u), -4.50 - 1.05 * a ** 2.6, 3.475 - .085 * a ** 3))
            top = Vector((1.05 * u, -6.50, 3.915 - .01 * a))
            h = float(np.interp(r, hs[:, 0], hs[:, 1])) * (1 - a ** 3) + r * a ** 3
            p = base.lerp(top, r)
            p.z = base.z + (top.z - base.z) * h
            row.append((p.x, at(p.y), p.z))
        rows.append(row)
    loft(s, rows, ROOF, lambda q: (q.x * .3, .6, 1))
    for side in (-1, 1):
        q = [(1.17, -5.55, 3.39), (1.05, -6.50, 3.905), (1.17, -6.55, 3.39)]
        q = [(side * x, at(y), z) for x, y, z in q]
        s.add(q if (Vector(q[1]) - Vector(q[0])).cross(Vector(q[2]) - Vector(q[0])).x * side > 0 else q[::-1], [(0, 1, 2)], ROOF)
        # The louvres, between fins.
        a, b = -6.50, -12.75
        s.quad((side * 1.155, at(a), 3.395), (side * 1.155, at(b), 3.395), (side * 1.02, at(b), 3.86), (side * 1.02, at(a), 3.86), (side, 0, .3), PANEL)
        if level == 0:
            for k in range(10):
                y = a + (b - a) * k / 9 - .03 * (1 if k == 0 else -1 if k == 9 else 0)
                c = [(side * 1.175, at(y), 3.395), (side * 1.175, at(y - .07), 3.395), (side * 1.04, at(y - .07), 3.87), (side * 1.04, at(y), 3.87)]
                s.quad(*c, (side, 0, .3), ROOF)
                i = [(x - side * .045, yy, z) for x, yy, z in c]
                s.quad(c[0], i[0], i[3], c[3], (0, 1, 0), ROOF)
                s.quad(c[1], i[1], i[2], c[2], (0, -1, 0), ROOF)
            for k in range(9):
                z = 3.43 + k * .048
                x = 1.155 - (z - 3.395) * .29
                s.quad((side * (x + .012), at(a), z), (side * (x + .012), at(b), z), (side * (x - .004), at(b), z + .016), (side * (x - .004), at(a), z + .016), (side, 0, .8), SPOILER)
        # The box behind them.
        c, e = b, -L.MOTOR + GAP
        s.quad((side * 1.165, at(c), 3.395), (side * 1.165, at(e), 3.395), (side * 1.09, at(e), 3.68), (side * 1.09, at(c), 3.68), (side, 0, .3), ROOF)
    s.quad((-1.02, at(-6.5), 3.86), (1.02, at(-6.5), 3.86), (1.02, at(-12.75), 3.86), (-1.02, at(-12.75), 3.86), (0, 0, 1), PANEL)
    s.quad((-1.09, at(-12.75), 3.68), (1.09, at(-12.75), 3.68), (1.09, at(-L.MOTOR + GAP), 3.68), (-1.09, at(-L.MOTOR + GAP), 3.68), (0, 0, 1), ROOF)
    s.quad((-1.02, at(-12.75), 3.86), (1.02, at(-12.75), 3.86), (1.09, at(-12.75), 3.68), (-1.09, at(-12.75), 3.68), (0, -1, .2), PANEL)
    s.quad((-1.09, at(-L.MOTOR + GAP), 3.68), (1.09, at(-L.MOTOR + GAP), 3.68), (1.165, at(-L.MOTOR + GAP), 3.395), (-1.165, at(-L.MOTOR + GAP), 3.395), (0, -1, 0), RUBBER)
    # The round hood over the last of the fans.
    hood = [(.78, 3.70), (.74, 3.84), (.62, 3.93), (.35, 3.975), (0, 3.985)]
    if level == 2:
        hood = [hood[0], hood[2], hood[-1]]
    ring = hood + [(-x, z) for x, z in hood[::-1][1:]]
    loft(s, [[(x * k, at(y), 3.68 + (z - 3.68) * h) for x, z in ring] for y, k, h in ((-9.6, .85, .62), (-10.7, 1, 1), (-15.2, 1, 1), (-15.9, .96, .5))], ROOF, lambda q: (q.x, 0, 1))
    if level < 2:
        pantograph(s, at, level)


WIRE = 5.40                                      # The contact wire above the rails (catenary.py).


def pantograph(s, at, level):
    """The current collector for the old lines is up, because they have a wire everywhere here. The one for the new line lies folded behind it."""
    for y0 in (-17.45, -19.75):
        stand(s, at, y0, level)
    raised(s, at, -17.45, level)
    folded(s, at, -19.75, level)


def stand(s, at, y0, level, wide=.62, z=3.68):
    """Four insulators on the roof and the frame on top."""
    for x in (-.55, .55):
        for y in (y0 - wide, y0 + wide):
            s.spin([(0, .055), (.06, .075), (.12, .05), (.18, .07), (.22, .05)], (x, at(y), z), (0, 0, 1), 8 if level == 0 else 4, WALL)
        s.box((x, at(y0), z + .25), (.06, 2 * wide + .16, .05), UNDER)
    if level == 0:
        for y in (y0 - wide, y0 + wide):
            s.box((0, at(y), z + .25), (1.1, .06, .05), UNDER)


def raised(s, at, y0, level, z=3.68):
    """One arm with a knee that points forwards, and the bow on top (photos of 1982 at La Plaine and of 1989 at Lyon)."""
    many = 7 if level == 0 else 4
    foot, knee, head = (y0 + .15, z + .30), (y0 + .93, z + .94), (y0 - .25, WIRE - .17)
    s.tube([(-.14, at(foot[0]), foot[1]), (.14, at(foot[0]), foot[1])], .075, UNDER, many, ends=True)
    s.tube([(0, at(foot[0]), foot[1]), (0, at(knee[0]), knee[1])], .055, UNDER, many)
    s.tube([(-.11, at(knee[0]), knee[1]), (.11, at(knee[0]), knee[1])], .075, UNDER, many, ends=True)
    fork = tuple(knee[k] + (head[k] - knee[k]) * .72 for k in (0, 1))
    s.tube([(0, at(knee[0]), knee[1]), (0, at(fork[0]), fork[1])], .034, UNDER, many)
    for x in (-.30, .30):
        s.tube([(0, at(fork[0]), fork[1]), (x, at(head[0]), head[1])], .024, UNDER, 5 if level == 0 else 3)
    if level == 0:
        # The rods that keep the knee and the bow in order, and the springs at the foot.
        s.tube([(.07, at(foot[0] - .22), foot[1]), (.07, at(knee[0] - .10), knee[1] - .07)], .014, UNDER, 5)
        s.tube([(-.07, at(knee[0] + .02), knee[1] - .09), (-.07, at(head[0] + .06), head[1] - .10)], .012, UNDER, 5)
        for x in (-.2, .2):
            s.tube([(x, at(foot[0] - .75), foot[1] + .02), (x, at(foot[0] - .08), foot[1] + .02)], .035, STEEL, 6)
    s.tube([(-.62, at(head[0]), head[1]), (.62, at(head[0]), head[1])], .018, UNDER, 5 if level == 0 else 3)
    bow = [(-.95, -.33), (-.86, -.19), (-.74, -.08), (-.58, -.02), (0, 0), (.58, -.02), (.74, -.08), (.86, -.19), (.95, -.33)]
    for y in ((-.17, .17) if level == 0 else (0,)):
        s.tube([(x, at(head[0] + y), WIRE - .016 + h) for x, h in (bow if level == 0 else bow[::2])], .016, UNDER, 5 if level == 0 else 3)
    if level == 0:
        for x in (-.58, .58):
            s.box((x, at(head[0]), WIRE - .10), (.05, .38, .10), UNDER)


def folded(s, at, y0, level, z=3.68):
    s.tube([(0, at(y0 - .7), z + .29), (0, at(y0 + .75), z + .34)], .045, UNDER, 7 if level == 0 else 4)
    for x in (-.28, .28):
        s.tube([(x * .4, at(y0 + .7), z + .35), (x, at(y0 - .55), z + .38)], .018, UNDER, 5 if level == 0 else 3)
    for y in (y0 - .66, y0 - .48):
        s.tube([(-.80, at(y), z + .32), (-.62, at(y), z + .40), (.62, at(y), z + .40), (.80, at(y), z + .32)], .018, UNDER, 5 if level == 0 else 3)


def below(s, y0, y1, holes, level):
    """The floor from below, between the openings for the bogies."""
    s.quad((-1.37, y0, OPEN_Z), (1.37, y0, OPEN_Z), (1.37, y1, OPEN_Z), (-1.37, y1, OPEN_Z), (0, 0, -1), UNDER)
    if level == 2:
        return
    edges = [y0] + [h + k * 2.0 for h in holes for k in (1, -1)] + [y1]
    for a, b in zip(edges[::2], edges[1::2]):
        if a - b > .5:
            s.quad((-1.10, a, FOOT + .04), (1.10, a, FOOT + .04), (1.10, b, FOOT + .04), (-1.10, b, FOOT + .04), (0, 0, -1), UNDER)
            for y, way in ((a, 1), (b, -1)):
                s.quad((-1.12, y, FOOT + .02), (1.12, y, FOOT + .02), (1.36, y, OPEN_Z), (-1.36, y, OPEN_Z), (0, way, 0), UNDER)


def motor(level, name):
    s, g = Shape(), Shape()
    nose(s, g, level)
    for side in (-1, 1):
        motor_side(s, g, side, level)
    roof(s, -4.84 + MID, -L.MOTOR + GAP + MID, level, None if level == 2 else 0.0)
    fairing(s, level)
    end_wall(s, -L.MOTOR + GAP + MID, -1)
    below(s, -2.6 + MID, -L.MOTOR + GAP + MID, [-p + MID for p in L.PIVOTS], level)
    return finish(s, g, level, name)


# --- The cars for passengers -------------------------------------------------------------------------------

def coach(level, name, end):
    """end: the one behind a car that pulls."""
    s, g = Shape(), Shape()
    long = L.END if end else L.PITCH
    shift = MID_END if end else L.PITCH / 2
    first, last = -GAP, -long + GAP
    door = -6.50 if end else -2.78
    panes = [-(8.0 if end else 4.88) - 2.18 * k for k in range(6)]
    holes = [-L.BOGIE_AT, -long] if end else [0.0, -long]
    W, B, N = L.WHITE, L.BAND, L.LINE
    for side in (-1, 1):
        d = Side(s, side, shift)
        low = []
        if end:
            low = skirt(first, last, [holes[0]])[:-1]
        else:
            low = [(first, OPEN_Z), (-OPEN[0], OPEN_Z), (-OPEN[1], FOOT)]
        low += [(-long + OPEN[1], FOOT), (-long + OPEN[0], OPEN_Z), (last, OPEN_Z)]
        ring = low + [(last, L.ORANGE), (first, L.ORANGE)]
        regions = [(ring, ORANGE), ([(first, W[0]), (last, W[0]), (last, W[1]), (first, W[1])], WHITE), ([(first, B[0]), (last, B[0]), (last, B[1]), (first, B[1])], BAND),
                   ([(first, N[0]), (last, N[0]), (last, N[1]), (first, N[1])], WHITE)]
        leaf = [(door + DOOR_W / 2, DOOR_LO), (door - DOOR_W / 2, DOOR_LO), (door - DOOR_W / 2, DOOR_HI), (door + DOOR_W / 2, DOOR_HI)]
        if end:
            regions.append(([(-.55, 1.66), (-1.25, 1.66), (-1.25, 2.53), (-.55, 2.53)], PANEL))
        for y in panes:
            q = frame(y, PANE_W, PANE_LO, PANE_HI, .09, 3 if level == 0 else 0)
            if level == 0:
                regions += [(frame(y, PANE_W, PANE_LO, PANE_HI, .09, 3, .025), RUBBER), (q, None)]
            else:
                regions.append((q, GLASS))
        if level == 0:
            regions.append((leaf, None))
        elif level == 1:
            regions.append((frame(door, .34, PANE_LO, PANE_HI, .0, 0), GLASS))
        s.plate(regions, d.at(), d.out, ((1.1, .2), None, None)[level])
        if level == 0:
            leaves(s, g, d, door)
            windows(s, g, d, panes)
            details(s, d, end, door)
    roof(s, first + shift, last + shift, level)
    for y, way in ((first, 1), (last, -1)):
        end_wall(s, y + shift, way)
    # The bellows at the joints.
    for y, way in ((-long, -1),) if end else ((0, 1), (-long, -1)):
        s.box((0, y + shift + way * -.02, 1.95), (2.35, 2 * GAP + .02, 2.55), RUBBER)
    below(s, first + shift, last + shift, [h + shift for h in holes] if end else [0.0 + shift, -long + shift], level)
    if end:
        cover(s, shift, level)
    if level == 0:
        for k in range(3):
            s.box((0, shift - long * (.3 + .2 * k), 3.50), (.5, .9, .06), ROOF)
        room(s, shift, long, door, panes, end)
    return finish(s, g, level, name)


def cover(s, shift, level):
    """Over the cables from the car that pulls."""
    a, b = -GAP, -3.35
    for side in (-1, 1):
        s.quad((side * 1.165, a + shift, 3.395), (side * 1.165, b + shift, 3.395), (side * 1.07, b + .22 + shift, 3.74), (side * 1.07, a + shift, 3.74), (side, 0, .3), ROOF)
        if level < 2:
            s.quad((side * 1.158, -.75 + shift, 3.44), (side * 1.158, -1.75 + shift, 3.44), (side * 1.098, -1.75 + shift, 3.66), (side * 1.098, -.75 + shift, 3.66), (side, 0, .3), PANEL)
    s.quad((-1.07, a + shift, 3.74), (1.07, a + shift, 3.74), (1.07, b + .22 + shift, 3.74), (-1.07, b + .22 + shift, 3.74), (0, 0, 1), ROOF)
    s.quad((-1.165, b + shift, 3.395), (1.165, b + shift, 3.395), (1.07, b + .22 + shift, 3.74), (-1.07, b + .22 + shift, 3.74), (0, -1, .3), ROOF)
    s.quad((-1.165, a + shift, 3.395), (1.165, a + shift, 3.395), (1.07, a + shift, 3.74), (-1.07, a + shift, 3.74), (0, 1, 0), RUBBER)


def leaves(s, g, d, door):
    """The door: one leaf with the stripes of the wall, and the way in behind it."""
    side = d.side
    mark = DOOR_R if side > 0 else DOOR_L
    a, b = door + DOOR_W / 2 - .008, door - DOOR_W / 2 + .008
    lo, hi = DOOR_LO + .008, DOOR_HI - .008
    W, B, N = L.WHITE, L.BAND, L.LINE
    rows = [(lo, W[1], WHITE), (W[1], B[1], BAND), (B[1], N[1], WHITE), (N[1], hi, ORANGE)]
    pane = frame(door, .34, PANE_LO, PANE_HI, .06, 3)
    regions = [([(a, lo), (b, lo), (b, hi), (a, hi)], ORANGE)] + [([(a, p), (b, p), (b, q), (a, q)], part) for p, q, part in rows]
    s.plate(regions + [(frame(door, .34, PANE_LO, PANE_HI, .06, 3, .022), RUBBER), (pane, None)], d.at(), d.out, (.5, .2), mark)
    s.plate([([(a, lo), (b, lo), (b, hi), (a, hi)], WALL), (pane, None)], lambda u, v: (side * (d.x(u, v) - .045), u + d.shift, v), (-side, 0, 0), (.5, .4), mark)
    s.edge([(a, lo), (b, lo), (b, hi), (a, hi)], d.at(), d.at(-.045), RUBBER, mark, inwards=False)
    g.plate([(pane, GLASS)], d.at(-.010), d.out, None, mark)
    s.edge(pane, d.at(), d.at(-.045), RUBBER, mark)
    # The opening, seen from outside when it is open.
    ring = [(a + .008, DOOR_LO), (b - .008, DOOR_LO), (b - .008, DOOR_HI), (a + .008, DOOR_HI)]
    s.edge(ring, d.at(-.001), lambda u, v: (side * INNER, u + d.shift, v), STEEL)
    # A handle beside it, and the class.
    d.line([(b - .10, 1.45), (b - .10, 2.05)], .03, STEEL, off=.018, step=1)
    for text, m in (("1", IS_FIRST), ("2", IS_SECOND)):
        M.figure(s, text, (side * (L.half(2.18) + .004), b - .195 + d.shift, 2.18), (side, 0, 0), .19, 1.0, LETTER, m, bold=.35)


def windows(s, g, d, panes):
    for y in panes:
        q = frame(y, PANE_W, PANE_LO, PANE_HI, .09, 3)
        g.plate([(q, GLASS)], d.at(-.008), d.out, None)
        s.edge(q, d.at(), lambda u, v: (d.side * INNER, u + d.shift, v), WALL)


def details(s, d, end, door):
    """Joints of the panels, vents in the skirts."""
    last = -(L.END if end else L.PITCH) + OPEN[1] + .05
    front = -L.BOGIE_AT - OPEN[1] if end else -OPEN[1]
    d.line([(front - .1, .97), (last, .97)], .008, step=2)
    y = front - 1.2
    while y > last:
        d.line([(y, .97), (y, .36)], .008, step=.3)
        y -= 1.9
    for k in range(7):
        d.line([(front - 3.0 - k * .16, .88), (front - 3.0 - k * .16, .55)], .07, HOLE, step=.4)
    if end:
        d.outline([(-2.45, 1.16), (-3.40, 1.16), (-3.40, 3.02), (-2.45, 3.02)], w=.010)       # the door for the luggage
    d.line([(door + .46, DOOR_LO - .05), (door - .46, DOOR_LO - .05)], .035, STEEL, off=.05, step=1)                # its step


def room(s, shift, long, door, panes, end):
    """What one sees through the windows: seats, racks, the lamps in the ceiling."""
    a, b = door + .75, -long + .35          # from the lobby to the far wall
    ins = door - .62
    at = lambda y: y + shift
    for side in (-1, 1):
        ring = [(a, FLOOR_Z), (b, FLOOR_Z), (b, CEILING - .25), (a, CEILING - .25)]
        holes = [(frame(y, PANE_W, PANE_LO, PANE_HI, .09, 3), None) for y in panes]
        doorway = [(door + DOOR_W / 2, FLOOR_Z), (door - DOOR_W / 2, FLOOR_Z), (door - DOOR_W / 2, 2.90), (door + DOOR_W / 2, 2.90)]
        s.plate([(ring, WALL)] + holes + [(doorway, None)], lambda u, v: (side * INNER, at(u), v), (-side, 0, 0))
        # The racks over the windows, and the lamps in the middle.
        s.quad((side * INNER, at(ins - .1), 2.60), (side * .92, at(ins - .1), 2.66), (side * .92, at(b), 2.66), (side * INNER, at(b), 2.60), (0, 0, -1), BAND)
        s.quad((side * .92, at(ins - .1), 2.66), (side * .92, at(b), 2.66), (side * .98, at(b), 2.76), (side * .98, at(ins - .1), 2.76), (-side, 0, 0), STEEL)
        s.quad((side * INNER, at(a), CEILING - .25), (side * INNER, at(b), CEILING - .25), (side * .9, at(b), CEILING), (side * .9, at(a), CEILING), (-side, 0, -1), WALL)
        s.quad((side * .16, at(ins), 3.10), (side * .16, at(b), 3.10), (side * .10, at(b), CEILING), (side * .10, at(ins), CEILING), (side, 0, -.3), TUBE)
    s.quad((-.16, at(ins), 3.10), (.16, at(ins), 3.10), (.16, at(b), 3.10), (-.16, at(b), 3.10), (0, 0, -1), WALL)
    s.quad((-.9, at(a), CEILING), (.9, at(a), CEILING), (.9, at(b), CEILING), (-.9, at(b), CEILING), (0, 0, -1), WALL)
    s.quad((-INNER, at(a), FLOOR_Z), (INNER, at(a), FLOOR_Z), (INNER, at(b), FLOOR_Z), (-INNER, at(b), FLOOR_Z), (0, 0, 1), FLOOR)
    s.box((0, at(door), CEILING - .02), (.5, .5, .03), TUBE)
    # Walls across: behind the lobby, and at the end.
    for y, way, gap in ((a, -1, 0), (ins, 1, .42), (ins, -1, .42), (b, 1, .40)):
        top = CEILING - .03
        for side in (-1, 1):
            s.quad((side * gap, at(y), FLOOR_Z), (side * INNER, at(y), FLOOR_Z), (side * INNER, at(y), top), (side * gap, at(y), top), (0, way, 0), WALL)
        if gap:
            s.quad((-gap, at(y), 3.0), (gap, at(y), 3.0), (gap, at(y), top), (-gap, at(y), top), (0, way, 0), WALL)
            if y == b:
                s.quad((-gap, at(y) - .02, FLOOR_Z), (gap, at(y) - .02, FLOOR_Z), (gap, at(y) - .02, 3.0), (-gap, at(y) - .02, 3.0), (0, way, 0), BAND)
    # Seats: three to a row in the first class and four in the second, half of them facing each way.
    for mark, part, xs, n, w in ((IS_FIRST, FIRST, (-.98, .42, .98), 12, .52), (IS_SECOND, SECOND, (-1.03, -.56, .56, 1.03), 15, .44)):
        room_ = ins - .25 - (b + .2)
        for k in range(n):
            y = ins - .25 - room_ * (k + .5) / n
            way = 1 if k < n / 2 else -1
            for x in xs:
                seat(s, x, at(y), way, w, part, mark)


def seat(s, x, y, way, w, part, mark):
    """way: 1 looks forwards."""
    z = FLOOR_Z
    s.box((x, y + way * .06, z + .38), (w, .46, .14), part, mark, "-z")
    # The back leans.
    f, b = y - way * .15, y - way * .30
    for side in (-1, 1):
        q = [(x + side * w / 2, f, z + .40), (x + side * w / 2, f - way * .12, z + 1.14), (x + side * w / 2, b - way * .06, z + 1.14), (x + side * w / 2, b, z + .40)]
        s.quad(*q, (side, 0, 0), part, mark)
    lo, hi = z + .40, z + 1.14
    A = lambda yy, zz: [(x - w / 2, yy, zz), (x + w / 2, yy, zz)]
    p, q, r, t = A(f, lo), A(f - way * .12, hi), A(b - way * .06, hi), A(b, lo)
    s.quad(p[0], p[1], q[1], q[0], (0, way, .2), part, mark)
    s.quad(q[0], q[1], r[1], r[0], (0, 0, 1), part, mark)
    s.quad(r[0], r[1], t[1], t[0], (0, -way, 0), part, mark)
    s.box((x, y, z + .16), (w * .5, .3, .30), UNDER, mark, "-z +z")


# --- The bogies --------------------------------------------------------------------------------------------

def bogie(level, name, pulls):
    """3 m between its axles, its frame outside the wheels, coil springs over the axle boxes, and long dampers against swaying."""
    s, g = Shape(), Shape()
    n = {0: 28, 1: 12, 2: 6}[level]
    R = .46
    for side in (-1, 1):
        for y in (-1.5, 1.5):
            axis, at = (side, 0, 0), (side * .735, y, R)
            if level == 0:
                s.spin([(-.055, .485), (-.028, .482), (-.02, .462), (.065, .455), (.07, .40), (.03, .385), (.02, .22), (.05, .19), (.09, .15), (.09, 0)], at, axis, n, [WHEEL, WHEEL, STEEL, WHEEL, WHEEL, WHEEL, WHEEL, WHEEL, WHEEL], TURNS)
                s.spin([(-.055, 0), (-.055, .485)], at, axis, n, UNDER)
                for k in range(5):
                    t = k * math.tau / 5 + .3
                    s.disc(Vector((side * (.735 + .0275), y + .30 * math.cos(t), R + .30 * math.sin(t))), axis, .035, 6, RUBBER, TURNS)
            else:
                s.spin([(-.05, .48), (.07, .455), (.07, 0)] if level == 1 else [(-.05, .46), (.07, .46), (.07, 0)], at, axis, n, WHEEL if level == 1 else UNDER)
    if level == 2:
        s.box((0, 0, .58), (2.0, 3.6, .45), UNDER)
        return finish(s, g, 1, name)
    s.box((0, 0, .66), (1.20, 1.2, .36), UNDER)
    for y in (-1.5, 1.5):
        s.tube([(-.68, y, R), (.68, y, R)], .09, UNDER, 8 if level == 0 else 5)
        if level == 0 and not pulls:
            for x in (-.42, -.14, .14, .42):                        # the discs of the brakes
                s.spin([(-.04, 0), (-.04, .32), (.04, .32), (.04, 0)], (x, y, R), (1, 0, 0), 16, WHEEL, TURNS)
        elif level == 0:
            s.box((0, y * .62, .62), (1.05, .62, .52), UNDER)
    for side in (-1, 1):
        x = side * 1.0
        s.box((x, 0, .60), (.17, 1.5, .26), UNDER)
        for way in (-1, 1):
            y = way * 1.5
            s.box((x, way * .92, .72), (.17, .42, .22), UNDER)
            s.box((x, y, .88), (.17, .95, .14), UNDER)
            s.box((x + side * .03, y, R), (.25, .30, .28), UNDER)
            if level:
                continue
            s.disc((x + side * .156, y, R), (side, 0, 0), .10, 12, WHEEL)
            for e in (-1, 1):
                s.spin([(-.16, .085), (.16, .085)], (x, y + e * .28, .66), (0, 0, 1), 10, WHEEL)
                for k in range(4):
                    s.spin([(-.018, .098), (.018, .098)], (x, y + e * .28, .55 + k * .07), (0, 0, 1), 10, HOLE)
                s.spin([(-.175, 0), (-.175, .11), (-.14, .11)], (x, y + e * .28, .66), (0, 0, 1), 10, UNDER)
            s.box((side * .735, y - way * .54, R), (.10, .07, .34), UNDER)
        if level == 0:
            # The damper, a pale tube along the frame, and the spring that carries the car.
            s.tube([(side * 1.14, -.95, .50), (side * 1.14, .30, .50)], .055, STEEL, 10, ends=True)
            s.tube([(side * 1.14, .30, .50), (side * 1.14, .95, .50)], .032, UNDER, 8)
            s.box((side * 1.10, .97, .52), (.16, .08, .20), UNDER)
            s.box((side * 1.10, -.97, .52), (.16, .08, .20), UNDER)
            s.spin([(-.16, .17), (.16, .17)], (side * .98, 0, .88), (0, 0, 1), 14, WHEEL)
        else:
            s.box((side * 1.14, 0, .50), (.10, 1.9, .10), WHEEL)
    return finish(s, g, 1, name)


# Which way the straight walls lean at a height: half the width changes by so much per metre. The heights are the borders of the stripes, where every triangle ends.
LEANS = np.array([(FOOT, .60), (L.WHITE[0], 0), (L.WHITE[1], 0), (L.BAND[1], -.08), (L.LINE[1], -.12), (L.ORANGE, -.30)])


def even_walls(o, end):
    """Gives the straight walls the slope of their cross-section. Worked out from the triangles, which lie as the windows and doors ask for, it made waves of whatever they mirror. end: where the walls begin (y)."""
    me = o.data
    normals = [Vector(c.vector) for c in me.corner_normals]
    for p in me.polygons:
        if abs(p.normal.x) < .8:
            continue
        side = math.copysign(1, p.normal.x)
        for k in p.loop_indices:
            x, y, z = me.vertices[me.loops[k].vertex_index].co
            if x * side > 1.1 and y < end and abs(x * side - float(L.half(z))) < .015:
                normals[k] = Vector((side, 0, -float(np.interp(z, LEANS[:, 0], LEANS[:, 1])))).normalized()
    me.normals_split_custom_set(normals)


def finish(s, g, level, name):
    o = s.object(name)
    return (o, g.object(name + "_glass")) if level == 0 else (o,)


def light_of(name):
    def light(p):
        """The least light inside: lit day and night."""
        if name in ("end", "middle") and abs(p.x) < INNER + .03 and p.z > FLOOR_Z - .01:
            return .80
        return .35 if name == "motor" and p.z > 1.9 and abs(p.x) < 1.3 and -5.2 + MID < p.y < -3.4 + MID else .10
    return light


def paints():
    """The materials for pictures in Blender."""
    for i, (color, metal, rough) in M.LOOKS.items():
        m = bpy.data.materials.new("m%d" % i)
        m.use_nodes = True
        b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
        b.inputs["Base Color"].default_value = (*color, 1)
        b.inputs["Metallic"].default_value, b.inputs["Roughness"].default_value = metal, rough
        if i == GLASS:
            b.inputs["Alpha"].default_value = .35
            m.surface_render_method = "BLENDED"
        if i == TUBE:
            b.inputs["Emission Color"].default_value = (1, 1, .95, 1)
            b.inputs["Emission Strength"].default_value = 4
        kit.MATS[i] = m


def export(objects, light, name, walls=None):
    """light(name of an object): the least light at a place on it. walls: the models with the walls of `even_walls`, and where these begin."""
    for o in objects:
        if not o.name.endswith("_glass"):
            kit.shade_open_sky(o, .006, bright=light(o.name) if "_far" not in o.name and "_tiny" not in o.name else None)
        if walls and o.name.split("_")[0] in walls:
            even_walls(o, walls[o.name.split("_")[0]])
        kit.tag(o)
    bpy.ops.object.select_all(action="DESELECT")
    for o in objects:
        o.select_set(True)
    path = os.path.join(kit.OUT, name)
    bpy.ops.export_scene.gltf(filepath=path, export_format="GLB", use_selection=True, export_yup=True, export_animations=False, export_vertex_color="ACTIVE",
                              export_materials="PLACEHOLDER", export_apply=False)
    print("DONE", os.path.getsize(path) // 1024, "KB")


def main():
    bpy.ops.wm.read_homefile(use_empty=True)
    kit.MATS.clear()
    paints()
    objects = []
    for name, make in (("motor", motor), ("end", lambda l, n: coach(l, n, True)), ("middle", lambda l, n: coach(l, n, False)), ("bogie_motor", lambda l, n: bogie(l, n, True)), ("bogie", lambda l, n: bogie(l, n, False))):
        made = [o for level, tail in enumerate(("", "_far", "_tiny")) for o in make(level, name + tail)]
        print("TRIS", name, [(o.name, kit.count(o)) for o in made])
        objects += made
    if "--preview" in kit.ARGS:
        pictures(objects, kit.option("--preview"), kit.option("--shots", "front,side,nose").split(","))
        return
    export(objects, light_of, "tgv.glb", {"motor": L.CAB + MID - .01, "end": 99, "middle": 99})


def pictures(objects, folder, shots):
    """A look at the shapes: a car that pulls, and the two behind it."""
    end = -(L.MOTOR - MID) - MID_END
    joint = end - (L.END - MID_END)
    place = {"motor": [0], "end": [end], "middle": [joint - L.PITCH / 2, joint - L.PITCH * 1.5], "bogie_motor": [7.0, -7.0], "bogie": [end + MID_END - L.BOGIE_AT, joint, joint - L.PITCH]}
    views = {"front": ((5.5, 19.5, 2.2), (.2, 9.0, 2.0), 42), "side": ((15, 6, 2.4), (0, 4.5, 2.1), 30), "nose": ((2.6, 15.6, 3.0), (.2, 10.2, 1.7), 38), "face": ((0, 20, 2.0), (0, 10, 2.0), 55), "high": ((7, 16, 9), (0, 3, 3), 34),
             "rear": ((6, -14, 3.0), (0, -10, 2.2), 30), "coach": ((9, -19, 2.3), (0, -19, 2.1), 28), "door": ((3.8, -15.2, 2.2), (1.2, -16.9, 2.0), 30), "brow": ((4.2, 13.5, 4.6), (.5, 7.0, 3.1), 50), "chin": ((4.6, 14.2, 1.0), (.6, 9.9, .75), 50), "inside": ((.0, -18.4, 2.75), (0, -24, 2.2), 20), "bogie": ((3.6, 9.2, .9), (1, 6.8, .7), 34), "long": ((12, 20, 4), (0, -12, 2), 40)}
    look_at(objects, place, views, folder, shots, "tgv")


def look_at(objects, place, views, folder, shots, title):
    """Pictures of a train put together. place: where each model stands along it; views: where the camera stands, what it looks at, and its lens."""
    scene = bpy.context.scene
    scene.render.engine = "BLENDER_EEVEE"
    world = bpy.data.worlds.new("w")
    world.use_nodes = True
    world.node_tree.nodes["Background"].inputs[0].default_value = (.7, .75, .8, 1)
    scene.world = world
    sun = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN"))
    sun.data.energy = 3
    sun.rotation_euler = (math.radians(50), 0, math.radians(130))
    scene.collection.objects.link(sun)
    tail = "_far" if "--far" in kit.ARGS else "_tiny" if "--tiny" in kit.ARGS else ""
    for o in objects:
        base = o.name.replace("_glass", "")
        o.hide_render = True
        if base.endswith(tail) and (tail or not base.endswith(("_far", "_tiny"))):
            for y in place.get(base[:len(base) - len(tail)] if tail else base, []):
                c = o.copy()
                c.location.y = y
                c.hide_render = False
                scene.collection.objects.link(c)
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
    scene.collection.objects.link(cam)
    scene.camera = cam
    scene.view_settings.view_transform = "Standard"
    scene.render.resolution_x, scene.render.resolution_y = 1280, 860
    for name in shots:
        pos, look, lens = views[name]
        cam.location = pos
        cam.rotation_euler = (Vector(look) - Vector(pos)).to_track_quat("-Z", "Y").to_euler()
        cam.data.lens, cam.data.clip_start, cam.data.clip_end = lens, .05, 200
        scene.render.filepath = os.path.join(folder, "%s_%s%s.png" % (title, name, tail))
        bpy.ops.render.render(write_still=True)


if __name__ == "__main__":
    main()
