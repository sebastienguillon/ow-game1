"""The MP 73 of the Paris metro, built from 1974 on for line 6: 75 m on rubber tyres, in the blue and white that it wore until about 1992.

  blender --background --python tools/blender/mp73.py -- <out dir> [--preview dir] [--shots a,b]

With --mf67 it is the MF 67 on steel wheels instead (mf67.glb): the same body but for the badge on its nose, with other bogies.

A train is M-N-A-B-M. The three cars in the middle are the same model, and so are both ends (the last one runs backwards). The file has for each of the two
"motor" and "trailer": what one sees close by, "_glass", "_far" and "_tiny". Axes as for the cars: +Y is the front, Z = 0 the top of the rails; the origin lies in
the middle between the two bogies, so that Trains can lay a car on the track by them.

UV.x is the part, for shaders/train.gdshader, which knows the livery: it goes by the height on the body, so every version wears it, and the car of the first class
gets its yellow line. UV.y says which leaf of the doors a corner belongs to, that it turns with a wheel, or which figure of a number it draws (see MARKS).

Measured in the photos and the drawing in the research folder (Metro/MP 73); lengths and heights are those of the RATP.
"""
import math
import os
import sys

import bpy
import numpy as np
from mathutils import Vector
from mathutils.geometry import delaunay_2d_cdt

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import carkit as kit

# The parts, in the order of shaders/train.gdshader.
PAINT, BLUE, WHITE, RUBBER, STEEL, GLASS, UNDER, TIRE, HUB, VENT, HEAD, TAIL, RED, NAVY, WALL, SEAT, TUBE, FLOOR, DIGIT, BLIND, BUMPER, AMBER, CAB, LETTER = range(24)
LOOKS = {PAINT: ((.05, .19, .31), 0, .3), BLUE: ((.05, .19, .31), 0, .3), WHITE: ((.70, .70, .65), 0, .3), RUBBER: ((.015, .015, .016), 0, .7), STEEL: ((.5, .51, .52), 1, .35),
         GLASS: ((.02, .025, .025), 0, .03), UNDER: ((.035, .035, .033), 0, .8), TIRE: ((.02, .02, .02), 0, .9), HUB: ((.22, .24, .23), .4, .5), VENT: ((.02, .022, .025), 0, .6),
         HEAD: ((.9, .88, .8), 0, .1), TAIL: ((.35, .01, .01), 0, .1), RED: ((.55, .02, .02), 0, .3), NAVY: ((.015, .02, .09), 0, .3), WALL: ((.6, .6, .56), 0, .5),
         SEAT: ((.16, .06, .03), 0, .6), TUBE: ((1, 1, .95), 0, .4), FLOOR: ((.06, .055, .05), 0, .8), DIGIT: ((.75, .73, .62), 0, .5), BLIND: ((.7, .68, .58), 0, .5),
         BUMPER: ((.09, .11, .10), 0, .5), AMBER: ((.8, .35, .02), 0, .2), CAB: ((.03, .032, .035), 0, .7), LETTER: ((.76, .55, .04), 0, .4)}
# UV.y: the leaves of the doors, on the right side of the car (1: towards the front, 2: towards the rear) and on the left (3, 4), and what turns with a wheel.
MARKS = {(1, 1): 1, (1, -1): 2, (-1, 1): 3, (-1, -1): 4}
TURNS = 5
# DIGITS + 10 * place + d: a figure d. Every place has all ten of them, one on top of the other, and the shader keeps the right one. Places 0 to 2 are the run number
# behind the windscreen, 3 and 4 the end of the car's number on its flank.
DIGITS = 8

HALF = 1.21                    # half the width
FLOOR_Z, FOOT, BELT = 1.18, 1.02, 2.17
END = 7.245                    # from the middle to an end without a cab,
NOSE = 8.12                    # and to the nose;
CAB_END = NOSE - .20           # so far reaches the wall behind it
DOORS = (-5.625, -1.875, 1.875, 5.625)
DOOR_W, DOOR_LO, DOOR_HI = 1.30, 1.205, 3.20
PANES = (-3.75, 0.0, 3.75)
PANE_W, PANE_LO, PANE_HI = 1.44, 2.23, 3.15
SMALL_W = .36
AXLES = (-5.75, -4.25, 4.25, 5.75)
WHEEL_R = .50
MF67 = "--mf67" in kit.ARGS    # the MF 67 instead, on steel wheels
KIND = "mf67" if MF67 else "mp73"
PITCH = 14.79                  # from the middle of a car to the next
if MF67:
    AXLES, WHEEL_R = (-6.0, -4.0, 4.0, 6.0), .43       # Trains.KINDS has the same
CAB_DOOR, CAB_W = 7.595, .55
WALL_X = 1.12                  # the inner side of the walls
LEAF_X = 1.172                 # the outer side of the door leaves
ROOF = [(1.21, 3.20), (1.206, 3.27), (1.175, 3.33), (1.10, 3.375), (.98, 3.405), (.6, 3.452), (0, 3.485)]
# What its older sisters have otherwise (mp59.py).
SMALL_Y = 6.725                # the pane in the end of a car
LIT_W, LIT_LO, LIT_HI = .40, 2.23, 3.12        # those in the doors
BAR_Z = 2.84                   # the bar across a large pane
TAPER = None                   # from here on the cab gets narrower,
FLOOR_END = NOSE - .13         # and so far reaches the bottom of it
GUTTER = True
ROOM_END = 6.59                # so far reaches the room of the passengers in a car with a cab
NUMBERS = ("M.35", "N.45")     # the first figures of a car's number, with a cab and without,
NUMBER_Y, NUMBER_Z = 6.80, 1.36        # where it stands on one with a cab,
NUMBER_PART = LETTER           # and what it is made of
MODELS = ((True, "motor"), (False, "trailer"))         # with a cab or without


class Shape:
    """Collects faces with their part and mark, and makes one mesh of them."""

    def __init__(self):
        self.verts, self.faces, self.parts, self.marks = [], [], [], []

    def add(self, verts, faces, part, mark=0):
        k = len(self.verts)
        self.verts += [tuple(v) for v in verts]
        self.faces += [tuple(i + k for i in f) for f in faces]
        self.parts += list(part) if isinstance(part, (list, tuple)) else [part] * len(faces)
        self.marks += [mark] * len(faces)

    def quad(self, a, b, c, d, out, part, mark=0):
        """Four corners in a circle; out: the side it is seen from."""
        n = (Vector(b) - Vector(a)).cross(Vector(c) - Vector(a))
        q = (a, b, c, d) if n.dot(Vector(out)) > 0 else (d, c, b, a)
        self.add(q, [(0, 1, 2, 3)], part, mark)

    def box(self, center, size, part, mark=0, skip=""):
        """skip: the sides left out, such as "-z" """
        c, s = Vector(center), Vector(size) / 2
        for k in range(3):
            for way in (-1, 1):
                if ("-" if way < 0 else "+") + "xyz"[k] in skip.split():
                    continue
                i, j = (k + 1) % 3, (k + 2) % 3
                q = []
                for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
                    p = c.copy()
                    p[k] += way * s[k]
                    p[i] += a * s[i]
                    p[j] += b * s[j]
                    q.append(p)
                n = Vector((0, 0, 0))
                n[k] = way
                self.quad(*q, n, part, mark)

    def tube(self, pts, r, part, n=6, mark=0, ends=False):
        o = kit.tube([Vector(p) for p in pts], r, kit.RIM, n)
        self.take(o, part, mark)
        if ends:
            for p, q in ((pts[0], pts[1]), (pts[-1], pts[-2])):
                self.disc(p, Vector(p) - Vector(q), r, n, part, mark)

    def disc(self, at, way, r, n, part, mark=0):
        way = Vector(way).normalized()
        a = way.orthogonal().normalized()
        b = way.cross(a)
        self.add([Vector(at) + (a * math.cos(t) + b * math.sin(t)) * r for t in np.arange(n) * 2 * math.pi / n], [tuple(range(n))], part, mark)

    def spin(self, profile, at, axis, n, part, mark=0):
        """Turns (along the axis, radius) around it. The faces look away from the axis if the profile runs along it."""
        axis = Vector(axis).normalized()
        a = axis.orthogonal().normalized()
        b = axis.cross(a)
        at = Vector(at)
        v = [at + axis * d + (a * math.cos(t) + b * math.sin(t)) * r for d, r in profile for t in np.arange(n) * 2 * math.pi / n]
        f = [(i * n + k, i * n + (k + 1) % n, (i + 1) * n + (k + 1) % n, (i + 1) * n + k) for i in range(len(profile) - 1) for k in range(n)]
        parts = [p for p in (part if isinstance(part, list) else [part] * (len(profile) - 1)) for _ in range(n)]
        keep = [i for i, q in enumerate(f) if len({tuple(round(c, 5) for c in v[k]) for k in q}) > 2]
        self.add(v, [f[i] for i in keep], [parts[i] for i in keep], mark)

    def take(self, o, part, mark=0):
        """What one of the tools of the cars has made."""
        me = o.data
        self.add([o.matrix_world @ v.co for v in me.vertices], [tuple(p.vertices) for p in me.polygons], part, mark)
        bpy.data.objects.remove(o)

    def plate(self, regions, place, out, step=None, mark=0):
        """A sheet cut along rings. regions: (ring of (u, v), part or None for a hole), the later ones on top; place: from there into space; out: the side it is seen
        from; step: a grid of points between, for what is bent or shaded."""
        pts, edges = [], []
        for ring, _ in regions:
            k = len(pts)
            pts += [Vector(p) for p in ring]
            edges += [(k + i, k + (i + 1) % len(ring)) for i in range(len(ring))]
        if step:
            ring = np.array(regions[0][0])
            lo, hi = ring.min(axis=0), ring.max(axis=0)
            nu, nv = (max(int(round((hi[k] - lo[k]) / step[k])), 1) for k in range(2))
            lines = [np.array(r + r[:1]) for r, _ in regions]
            boxes = [(*l.min(axis=0), *l.max(axis=0)) for l in lines]
            for u in np.linspace(lo[0], hi[0], nu + 1)[1:-1]:
                for v in np.linspace(lo[1], hi[1], nv + 1)[1:-1]:
                    clear = min(step) * .3
                    if all(u < b[0] - clear or u > b[2] + clear or v < b[1] - clear or v > b[3] + clear or near((u, v), l) > clear for l, b in zip(lines, boxes)):
                        pts.append(Vector((u, v)))
        v, _, f, _, _, _ = delaunay_2d_cdt(pts, edges, [], 0, 1e-5)
        verts = [Vector(place(*p)) for p in v]
        around = [(min(q[0] for q in ring), min(q[1] for q in ring), max(q[0] for q in ring), max(q[1] for q in ring)) for ring, _ in regions]
        faces, parts = [], []
        for t in f:
            c = sum((v[i] for i in t), Vector((0, 0))) / 3
            part = None
            for (ring, p), b in zip(regions, around):
                if b[0] < c.x < b[2] and b[1] < c.y < b[3] and inside(c, ring):
                    part = p
            if part is None:
                continue
            n = (verts[t[1]] - verts[t[0]]).cross(verts[t[2]] - verts[t[0]])
            if n.length < 1e-10:
                continue
            faces.append(tuple(t) if n.dot(Vector(out)) > 0 else tuple(t[::-1]))
            parts.append(part)
        used = sorted({i for t in faces for i in t})
        new = {i: k for k, i in enumerate(used)}
        self.add([verts[i] for i in used], [tuple(new[i] for i in t) for t in faces], parts, mark)

    def edge(self, ring, a, b, part, mark=0, inwards=True):
        """The band between the same ring in two places; inwards: seen from within the ring."""
        n = len(ring)
        p, q = [Vector(a(*c)) for c in ring], [Vector(b(*c)) for c in ring]
        middle = sum(p, Vector((0, 0, 0))) / n
        i = 0
        out = (p[1] - p[0]).cross(q[0] - p[0])
        turn = (out.dot(middle - p[0]) > 0) == inwards
        faces = [(k, (k + 1) % n, n + (k + 1) % n, n + k) for k in range(n)]
        self.add(p + q, faces if turn else [f[::-1] for f in faces], part, mark)

    def object(self, name):
        me = bpy.data.meshes.new(name)
        me.from_pydata(self.verts, [], self.faces)
        for i in range(len(LOOKS)):
            me.materials.append(kit.mat(i))
        me.polygons.foreach_set("material_index", self.parts)
        me.attributes.new("badge", "INT", "FACE").data.foreach_set("value", self.marks)
        me.update()
        o = bpy.data.objects.new(name, me)
        bpy.context.scene.collection.objects.link(o)
        kit.finish(o, 34)
        return o


def near(p, line):
    a, b = line[:-1], line[1:]
    d = b - a
    t = np.clip(((p - a) * d).sum(axis=1) / np.maximum((d * d).sum(axis=1), 1e-12), 0, 1)
    return np.hypot(*(a + d * t[:, None] - p).T).min()


def inside(p, ring):
    hit = False
    for (a, b), (c, d) in zip(ring, ring[1:] + ring[:1]):
        if (b > p[1]) != (d > p[1]) and p[0] < (c - a) * (p[1] - b) / (d - b) + a:
            hit = not hit
    return hit


def frame(u, w, lo, hi, r=.07, n=4, grow=0.0):
    """A rectangle with round corners: its middle and width along the car, its lower and upper edge."""
    a, b, lo, hi, r = u - w / 2 - grow, u + w / 2 + grow, lo - grow, hi + grow, max(r + grow, .004)
    if n == 0:
        return [(a, lo), (b, lo), (b, hi), (a, hi)]
    out = []
    for cu, cv, t in ((b - r, lo + r, -90), (b - r, hi - r, 0), (a + r, hi - r, 90), (a + r, lo + r, 180)):
        out += [(cu + r * math.cos(math.radians(t + 90 * k / n)), cv + r * math.sin(math.radians(t + 90 * k / n))) for k in range(n + 1)]
    return out


def side_outline(front, back, cab, arches=True):
    """The wall from its lower to its upper edge, with the hollows over the wheels."""
    low = [(back, FOOT)]
    if arches:
        for y in AXLES:
            low += [(y - .56, FOOT), (y - .46, FOOT + .085), (y - .26, FOOT + .14), (y + .26, FOOT + .14), (y + .46, FOOT + .085), (y + .56, FOOT)]
    low.append((front, FOOT))
    return low + [(front, 3.20), (back, 3.20)]


# --- The nose -------------------------------------------------------------------------------

DEPTH = [(1.02, -.07), (1.49, -.07), (1.53, 0), (1.745, 0), (1.79, -.02), (2.12, -.13), (2.16, -.135), (2.35, -.15), (2.9, -.08), (3.42, 0), (3.6, 0)]
SCREEN_X = 1.125


def front_y(x, z):
    """Where the front of the cab is: the windscreen leans back towards its foot, the panel of the lamps forward again, between pillars that stand straighter."""
    d = np.interp(z, *np.array(DEPTH).T)
    pillar = np.clip((abs(x) - SCREEN_X) / .02, 0, 1) if z > 1.76 else 0
    return NOSE + d * (1 - .72 * pillar) - .05 * (x / HALF) ** 2 - .03 * max(abs(x) - 1.14, 0) / .07


def roof_z(x):
    return float(np.interp(abs(x), [p[0] for p in ROOF[::-1]], [p[1] for p in ROOF[::-1]]))


def front_outline(n):
    top = [(x, z) for x, z in ROOF] + [(-x, z) for x, z in ROOF[-2::-1]]
    return [(HALF, FOOT), *top, (-HALF, FOOT)]


def screen_ring(grow=0.0):
    """The windscreen: straight below, round corners above, under the arch of the roof."""
    w = SCREEN_X + grow
    ring = [(-w + .05, 2.35 - grow), (w - .05, 2.35 - grow), (w, 2.40 - grow)]
    ring += [(w - .15 + .15 * math.cos(t), 3.20 + grow + .15 * math.sin(t)) for t in np.linspace(0, 1.25, 5)]
    ring += [(x, roof_z(x) - .062 + grow) for x in (.8, .4, 0, -.4, -.8)]
    ring += [(-w + .15 - .15 * math.cos(t), 3.20 + grow + .15 * math.sin(t)) for t in np.linspace(1.25, 0, 5)]
    return ring + [(-w, 2.40 - grow)]


def round_ring(x, z, r, n):
    return [(x + r * math.cos(t), z + r * math.sin(t)) for t in np.arange(n) * 2 * math.pi / n]


def nose(s, g, level):
    """The front with its lamps. s takes the solid parts, g the panes."""
    ahead = (0, 1, 0)
    face = lambda u, v: (u, front_y(u, v), v)
    off = lambda d: lambda u, v: (u, front_y(u, v) + d, v)
    panel = [(-SCREEN_X, 1.785), (SCREEN_X, 1.785), (SCREEN_X, 2.13), (-SCREEN_X, 2.13)]
    fold = [[(-HALF, z), (HALF, z), (HALF, z + .001), (-HALF, z + .001)] for z in (1.49, 1.53, 1.745)]
    regions = [(front_outline(level), BLUE)] + ([(f, BLUE) for f in fold] if level < 2 else []) + [(panel, WHITE), (screen_ring(), None if level == 0 else GLASS)]
    s.plate(regions, face, ahead, (.2, .16) if level == 0 else ((.6, .4) if level == 1 else None))
    if level == 2:
        s.box((0, NOSE - .02, 1.92), (1.7, .06, .12), HEAD, skip="-y -x +x")
        return
    for side in (-1, 1):
        x = side * .80
        y = front_y(x, 1.92)
        lean = lambda u, v, d: (u, front_y(u, v) + d, v)
        if level == 0:
            bezel, hole = frame(x, .33, 1.822, 2.018, .035, 3), frame(x, .285, 1.843, 1.997, .03, 3)
            s.plate([(bezel, STEEL), (hole, None)], lambda u, v: lean(u, v, .022), ahead)
            s.edge(bezel, lambda u, v: lean(u, v, .022), lambda u, v: lean(u, v, -.004), STEEL, inwards=False)
            s.edge(hole, lambda u, v: lean(u, v, .022), lambda u, v: lean(u, v, .004), RUBBER)
            s.plate([(hole, RUBBER)], lambda u, v: lean(u, v, .004), ahead)
        for out, part in ((.07, TAIL), (-.07, HEAD)):          # the red one outside
            q = x + side * out
            ring = round_ring(q, 1.92, .058, 14 if level == 0 else 6)
            s.plate([(ring, part)], lambda u, v: lean(u, v, .014 - 1.6 * ((u - q) ** 2 + (v - 1.92) ** 2)), ahead, (.04, .04) if level == 0 else None)
            if level == 0:
                rim = round_ring(q, 1.92, .066, 14)
                s.plate([(rim, STEEL), (ring, None)], lambda u, v: lean(u, v, .016), ahead)
    if not MF67:
        # The roundel of the RATP: a red disc in a blue ring, with a blue bar across it.
        n = 28 if level == 0 else 10
        s.plate([(round_ring(0, 1.945, .150, n), WHITE), (round_ring(0, 1.945, .143, n), NAVY), (round_ring(0, 1.945, .108, n), RED)], off(.006), ahead)
        s.plate([(frame(0, .30, 1.912, 1.978, 0, 0), WHITE), (frame(0, .288, 1.918, 1.972, 0, 0), NAVY)], off(.010), ahead)
    # The block that meets the next train, and the beam below.
    s.box((0, NOSE - .02, 1.10), (1.36, .20, .29), BUMPER, skip="-y")
    if not MF67:
        s.box((0, NOSE - .10, .26), (2.3, .07, .10), UNDER)
        for x in (-.52, .52):
            s.box((x, NOSE - .85, .40), (.07, 1.5, .09), UNDER)
            s.box((x, NOSE - .12, .33), (.07, .08, .20), UNDER)
    else:
        s.box((0, NOSE - .55, .86), (.24, 1.0, .22), UNDER)                        # the coupling behind the block
        for x in (-.74, .74):
            s.box((x, NOSE - .95, .33), (.05, .05, .44), UNDER)                    # what pushes stones off the rails
            s.box((x, NOSE - .95, .13), (.12, .03, .14), UNDER)
            s.box((x, NOSE - .95, .72), (.05, .05, .40), UNDER)
    if level == 0:
        if not MF67:
            figure(s, "RATP", (0, front_y(0, 1.945) + .0135, 1.945), (0, 1, 0), .062, 1.0, WHITE, bold=.15)
            for x in (-1.08, 1.08):
                s.box((x, NOSE - .095, .25), (.26, .085, .16), UNDER)
        # Rubber around the screen, a bright trim, the wiper.
        s.plate([(screen_ring(.022), STEEL), (screen_ring(.004), RUBBER), (screen_ring(-.014), None)], off(.006), ahead)
        s.edge(screen_ring(-.014), off(.006), off(-.05), RUBBER)
        g.plate([(screen_ring(-.012), GLASS)], off(-.012), ahead, (.3, .25))
        s.tube([(.46, NOSE - .10, 2.24), (.10, NOSE - .035, 2.72)], .011, STEEL, 5)
        s.tube([(.14, NOSE - .062, 2.47), (.12, NOSE - .01, 2.98)], .010, RUBBER, 5)
        s.box((.46, NOSE - .12, 2.235), (.06, .05, .05), STEEL)
        # Hoses at both sides of the block.
        for x in (-.78, .78):
            s.tube(kit.smooth_line([(x, NOSE - .2, 1.02), (x, NOSE + .02, .95), (x * .98, NOSE + .03, .75), (x * .92, NOSE - .15, .66)], 4), .022, RUBBER, 6)


def figure(s, text, at, out, height, narrow, part, mark=0, bold=1.0):
    """Letters on a wall that is seen from `out`, their middle at `at`."""
    t = bpy.data.curves.new("t", "FONT")
    t.body, t.size, t.align_x, t.align_y, t.resolution_u, t.offset = text, height, "CENTER", "CENTER", 2, .022 * bold
    made = bpy.data.objects.new("t", t)
    bpy.context.scene.collection.objects.link(made)
    bpy.context.view_layer.update()
    me = bpy.data.meshes.new_from_object(made)
    bpy.data.objects.remove(made)
    me.transform(kit.Matrix.Rotation(math.pi, 4, "Z") @ kit.Matrix.Rotation(math.pi / 2, 4, "X"))           # seen from ahead
    o = bpy.data.objects.new("t", me)
    bpy.context.scene.collection.objects.link(o)
    turn = Vector((0, 1, 0)).rotation_difference(Vector(out)).to_matrix().to_4x4()
    o.data.transform(kit.Matrix.Translation(Vector(at)) @ turn @ kit.Matrix.Diagonal((narrow, 1, 1, 1)))
    s.take(o, part, mark)


def cab_room(s):
    """What one sees through the windscreen: the back wall and the desk."""
    back = 6.62
    for side in (-1, 1):
        hole = frame(CAB_DOOR, .34, LIT_LO, LIT_HI - .02, .06, 4)
        s.plate([([(back, FLOOR_Z), (CAB_END, FLOOR_Z), (CAB_END, 3.25), (back, 3.25)], CAB), (hole, None)], lambda u, v: (side * WALL_X, u, v), (-side, 0, 0))
    # The compartment is dark: walls, floor, ceiling.
    s.quad((-WALL_X, back, FLOOR_Z), (WALL_X, back, FLOOR_Z), (WALL_X, back, 3.25), (-WALL_X, back, 3.25), (0, 1, 0), CAB)
    s.quad((-WALL_X, back - .03, FLOOR_Z), (WALL_X, back - .03, FLOOR_Z), (WALL_X, back - .03, 3.25), (-WALL_X, back - .03, 3.25), (0, -1, 0), WALL)
    s.quad((-WALL_X, back, FLOOR_Z), (WALL_X, back, FLOOR_Z), (WALL_X, NOSE - .2, FLOOR_Z), (-WALL_X, NOSE - .2, FLOOR_Z), (0, 0, 1), FLOOR)
    s.quad((-WALL_X, back, 3.25), (WALL_X, back, 3.25), (WALL_X, NOSE - .1, 3.34), (-WALL_X, NOSE - .1, 3.34), (0, 0, -1), CAB)
    s.box((0, NOSE - .42, 1.75), (2.2, .44, 1.2), CAB, skip="-z")
    s.box((.35, NOSE - .50, 2.42), (.42, .20, .20), CAB, skip="-z")
    s.box((.35, 7.05, 1.62), (.46, .44, .10), SEAT)
    s.box((.35, 6.83, 2.0), (.46, .08, .70), SEAT)


def cab(s):
    """The room, and the run number and the lit blind above the screen."""
    cab_room(s)
    # Behind the upper edge of the screen.
    y = lambda x, z: front_y(x, z) - .06
    s.plate([([(-1.06, 3.08), (1.06, 3.08), (1.06, 3.30), (.8, 3.37), (-.8, 3.37), (-1.06, 3.30)], RUBBER)], lambda u, v: (u, y(u, v), v), (0, 1, 0), (.4, .3))
    for k in range(3):
        # Seen from ahead the first figure is on the left, which is the train's right.
        x = .50 - k * .155
        for d in range(10):
            figure(s, str(d), (x, y(x, 3.22) + .005, 3.22), (0, 1, 0), .30, .72, DIGIT, DIGITS + 10 * k + d)
    s.plate([(frame(-.32, .54, 3.10, 3.335, .01, 1), BLIND)], lambda u, v: (u, y(u, v) + .004, v), (0, 1, 0))
    for x in (-.93, .93):
        s.plate([(round_ring(x, 3.21, .032, 10), AMBER)], lambda u, v: (u, y(u, v) + .006, v), (0, 1, 0))


# --- The body -------------------------------------------------------------------------------

def doors(cab_end):
    return DOORS


def windows(cab_end):
    """Every pane in a wall that is not in a door: middle and width."""
    return [(y, PANE_W) for y in PANES] + [(-SMALL_Y, SMALL_W)] + ([] if cab_end else [(SMALL_Y, SMALL_W)])


def wall(s, g, side, cab_end, level):
    front = CAB_END if cab_end else END
    out = (side, 0, 0)
    skin = lambda d: lambda u, v: (side * (HALF + d), u, v)
    n = 4 if level == 0 else (1 if level == 1 else 0)
    ring = side_outline(front, -END, cab_end, level < 2 and not MF67)
    openings = [frame(y, DOOR_W, DOOR_LO, DOOR_HI, .07, n) for y in doors(cab_end)]
    panes = [frame(y, w, PANE_LO, PANE_HI, .07, n) for y, w in windows(cab_end)]
    bend = [([(TAPER, FOOT), (TAPER + .001, FOOT), (TAPER + .001, 3.20), (TAPER, 3.20)], PAINT)] if TAPER and cab_end else []
    if level == 0:
        cab_door = [frame(CAB_DOOR, CAB_W, DOOR_LO, DOOR_HI, .06, n)] if cab_end and CAB_DOOR else []
        s.plate([(ring, PAINT)] + bend + [(r, None) for r in openings + panes + cab_door], skin(0), out, (.62, .42))
        inner = lambda u, v: (side * WALL_X, u, v)
        back = ROOM_END if cab_end else END - .06
        s.plate([([(-END + .06, FLOOR_Z), (back, FLOOR_Z), (back, 3.18), (-END + .06, 3.18)], WALL)] + [(frame(y, DOOR_W, FLOOR_Z - .1, DOOR_HI, .02, 1), None) for y in DOORS]
                + [(r, None) for (y, w), r in zip(windows(cab_end), panes) if y < back], inner, (-side, 0, 0), (.9, .7))
        for r in openings:
            s.edge(r, skin(0), lambda u, v: (side * (LEAF_X - .045), u, v), RUBBER)
        for (y, w), r in zip(windows(cab_end), panes):
            s.edge(r, skin(.004), lambda u, v: (side * WALL_X, u, v), STEEL)
            s.plate([(frame(y, w, PANE_LO, PANE_HI, .07, n, .022), STEEL), (r, None)], skin(.005), out)
            s.edge(frame(y, w, PANE_LO, PANE_HI, .07, n, .022), skin(.005), skin(-.003), STEEL, inwards=False)
            glass = lambda u, v: (side * (HALF - .022), u, v)
            g.plate([(frame(y, w, PANE_LO, PANE_HI, .07, n, .002), GLASS)], glass, out)
            if w > 1:
                # The upper third slides down.
                s.box((side * (HALF - .016), y, BAR_Z), (.028, w, .034), STEEL)
                s.box((side * (HALF - .016), y, BAR_Z - .04), (.020, w, .012), RUBBER)
        for y in doors(cab_end):
            leaves(s, g, side, y)
            s.box((side * (HALF + .025), y, 1.187), (.07, 1.36, .036), STEEL)
        if cab_door:
            # The driver's door, in its frame, with a rail at each side.
            r = cab_door[0]
            s.edge(r, skin(0), skin(-.02), RUBBER)
            hole = frame(CAB_DOOR, .34, LIT_LO, LIT_HI - .02, .06, n)
            s.plate([(frame(CAB_DOOR, CAB_W, DOOR_LO, DOOR_HI, .06, n), PAINT), (hole, None)], skin(-.016), out, (.4, .4))
            s.plate([(frame(CAB_DOOR, .34, LIT_LO, LIT_HI - .02, .06, n, .02), RUBBER), (hole, None)], skin(-.012), out)
            s.edge(hole, skin(-.012), skin(-.06), RUBBER)
            g.plate([(hole, GLASS)], skin(-.03), out)
            s.box((side * (HALF + .02), CAB_DOOR, 1.187), (.06, .60, .034), STEEL)
            for y in (CAB_DOOR + .345, CAB_DOOR - .375):
                s.tube([(side * (HALF - .01), y, 1.55), (side * (HALF + .055), y, 1.58), (side * (HALF + .055), y, 2.19), (side * (HALF - .01), y, 2.22)], .013, STEEL, 6)
            s.box((side * (HALF - .005), CAB_DOOR - .20, 2.05), (.03, .035, .12), STEEL)
        # The number of the car, low on its flank, and a gutter below the roof.
        y = NUMBER_Y if cab_end else 0.0
        way = -side                                            # from letter to letter, as one reads them from outside
        title = NUMBERS[0 if cab_end else 1]
        for k, text in enumerate(title):
            figure(s, text, (side * (HALF + .003), y - way * (.13 - .052 * k), NUMBER_Z), (side, 0, 0), .10, .8, NUMBER_PART, bold=.15)
        for k in (0, 1) if title else ():
            for d in range(10):
                figure(s, str(d), (side * (HALF + .003), y - way * (.13 - .052 * (k + len(title))), NUMBER_Z), (side, 0, 0), .10, .8, NUMBER_PART, DIGITS + 10 * (k + 3) + d, .15)
        if GUTTER:
            s.box((side * (HALF + .006), (front - END) / 2, 3.235), (.022, front + END - .1, .014), PAINT)
        return
    s.plate([(ring, PAINT)] + bend + [(r, GLASS) for r in panes] + [(frame(y + k * .335, LIT_W, LIT_LO, LIT_HI, .07, n), GLASS) for y in doors(cab_end) for k in (-1, 1)]
            + ([(frame(CAB_DOOR, .34, LIT_LO, LIT_HI - .02, .06, n), GLASS)] if cab_end and CAB_DOOR else []), skin(0), out, (1.9, 1.1) if level == 1 else None)
    if level == 1:
        for y in doors(cab_end):
            s.box((side * (HALF + .025), y, 1.187), (.07, 1.36, .036), STEEL, skip="%sx -y +y" % ("-" if side > 0 else "+"))
            s.box((side * (HALF + .001), y, 1.70), (.006, .035, .96), RUBBER, skip="%sx -y +y -z +z" % ("-" if side > 0 else "+"))


def leaves(s, g, side, y):
    """Both leaves of a door. They slide away between the two skins of the wall, 0.63 m each (see train.gdshader)."""
    for way in (-1, 1):
        mark = MARKS[side, way]
        a, b = sorted((y + way * .012, y + way * .66))
        middle = y + way * .335
        ring = [(a, DOOR_LO - .01), (b, DOOR_LO - .01), (b, DOOR_HI + .01), (a, DOOR_HI + .01)]
        hole = frame(middle, LIT_W, LIT_LO, LIT_HI, .075, 4)
        outer, inner = (lambda d: lambda u, v: (side * (LEAF_X + d), u, v)), lambda u, v: (side * (LEAF_X - .032), u, v)
        s.plate([(ring, PAINT), (hole, None)], outer(0), (side, 0, 0), (.33, .45), mark)
        s.plate([(ring, WALL), (hole, None)], inner, (-side, 0, 0), None, mark)
        s.edge(hole, outer(.004), inner, STEEL, mark)
        s.plate([(frame(middle, LIT_W, LIT_LO, LIT_HI, .075, 4, .016), STEEL), (hole, None)], outer(.004), (side, 0, 0), None, mark)
        s.edge(ring, outer(0), inner, RUBBER, mark, inwards=False)
        g.plate([(frame(middle, LIT_W, LIT_LO, LIT_HI, .075, 4, .002), GLASS)], outer(-.016), (side, 0, 0), None, mark)
        # The rubber where the two meet, a rail to pull, and the latch.
        s.box((side * (LEAF_X - .012), y + way * .010, (DOOR_LO + DOOR_HI) / 2), (.034, .020, DOOR_HI - DOOR_LO), RUBBER, mark)
        rail = y + way * .085
        s.tube([(side * LEAF_X, rail, 1.58), (side * (LEAF_X + .034), rail, 1.61), (side * (LEAF_X + .034), rail, 2.02), (side * LEAF_X, rail, 2.05)], .010, PAINT, 5, mark)
        s.box((side * (LEAF_X + .012), rail, 2.36), (.03, .05, .14), STEEL, mark)


def roof(s, cab_end, level):
    """The shell above the walls, with the dark louvres of the air ducts along both edges."""
    front = CAB_END if cab_end else END
    half = ROOF if level == 0 else (ROOF[::2] if level == 1 else [ROOF[0], ROOF[3], ROOF[-1]])
    line = half + [(-x, z) for x, z in half[-2::-1]]
    steps = [-END, *([-4, 0, 4] if level == 0 else []), *([front - .9] if cab_end and level == 0 else []), front]
    for (a, b) in zip(steps, steps[1:]):
        for (x0, z0), (x1, z1) in zip(line, line[1:]):
            # At the nose the shell follows the bow of the front.
            y = lambda x, z, at: front_y(x, min(z, 3.42)) if cab_end and at == front else at
            s.quad((x0, a, z0), (x1, a, z1), (x1, y(x1, z1, b), z1), (x0, y(x0, z0, b), z0), (x0 + x1, 0, 3), BLUE)
    if cab_end:
        # The strip of the wall up to the front, which stands a little ahead of it.
        for side in (-1, 1):
            cuts = [FOOT, 1.49, 1.53, 1.745, 1.79, 2.35, 2.9, 3.20] if level < 2 else [FOOT, 3.20]
            for z0, z1 in zip(cuts, cuts[1:]):
                s.quad((side * HALF, front, z0), (side * HALF, front, z1), (side * HALF, front_y(HALF, z1), z1), (side * HALF, front_y(HALF, z0), z0), (side, 0, 0), BLUE)
    if level == 2:
        return
    ahead = front - (1.0 if cab_end else .12)
    n = 12 if level == 0 else 1
    long = (ahead + END - .12) / n
    for side in (-1, 1):
        for k in range(n):
            y = -END + .12 + (k + .5) * long
            x0, x1 = side * .72, side * 1.0
            size = long - (.045 if n > 1 else 0)
            for (xa, za), (xb, zb) in (((x0, 3.43), (x0, 3.492)), ((x0, 3.492), (side * .93, 3.468)), ((side * .93, 3.468), (x1, 3.40))):
                s.quad((xa, y - size / 2, za), (xb, y - size / 2, zb), (xb, y + size / 2, zb), (xa, y + size / 2, za), (side * (1 if xa != xb else -1), 0, 1.5 if xa != xb else 0), VENT)
            if level == 0:
                for e in (-1, 1):
                    s.quad((x0, y + e * size / 2, 3.42), (x1, y + e * size / 2, 3.39), (side * .93, y + e * size / 2, 3.468), (x0, y + e * size / 2, 3.492), (0, e, 0), VENT)


def end_wall(s, g, y, way, level):
    """An end without a cab: a flat wall with a door that only the staff opens, and a window in it."""
    ring = [(-HALF, FOOT), (HALF, FOOT)] + [(x, z) for x, z in ROOF[::1 if level == 0 else 3]] + [(-x, z) for x, z in ROOF[::1 if level == 0 else 3][-2::-1]]
    hole = frame(0, .50, 2.20, 3.10, .06, 4 if level == 0 else 0)
    s.plate([(ring, PAINT)] + ([(hole, None if level == 0 else GLASS)] if level < 2 else []), lambda u, v: (u, y, v), (0, way, 0), (.6, .6) if level == 0 else None)
    if level:
        return
    at = lambda d: lambda u, v: (u, y + way * d, v)
    s.plate([(frame(0, .50, 2.20, 3.10, .06, 4, .02), RUBBER), (hole, None)], at(.004), (0, way, 0))
    s.edge(hole, at(.004), at(-.06), RUBBER)
    g.plate([(hole, GLASS)], at(-.02), (0, way, 0))
    s.plate([([(-WALL_X, FLOOR_Z), (WALL_X, FLOOR_Z), (WALL_X, 3.18), (1.02, 3.265), (.75, 3.31), (0, 3.325), (-.75, 3.31), (-1.02, 3.265), (-WALL_X, 3.18)], WALL), (hole, None)], at(-.06), (0, -way, 0), (.6, .6))
    # The joint of the door, a handle, the coupling with its hoses.
    for x in (-.36, .36):
        s.box((x, y + way * .002, 2.16), (.012, .008, 1.96), RUBBER, skip="-y" if way > 0 else "+y")
    s.box((.27, y + way * .02, 2.05), (.03, .04, .12), STEEL)
    s.box((0, y + way * .06, .82), (.30, .20, .26), UNDER)
    for x in (-.55, .55, .72):
        s.tube(kit.smooth_line([(x, y - way * .1, 1.02), (x, y + way * .1, .92), (x, y + way * .15, .72)], 3), .02, RUBBER, 5)


# --- Inside -------------------------------------------------------------------------------

def inside_of(s, cab_end):
    back = ROOM_END if cab_end else END - .06
    a, b = -END + .06, back
    s.quad((-WALL_X, a, FLOOR_Z), (WALL_X, a, FLOOR_Z), (WALL_X, b, FLOOR_Z), (-WALL_X, b, FLOOR_Z), (0, 0, 1), FLOOR)
    ceiling = [(WALL_X, 3.18), (1.02, 3.265), (.75, 3.31), (0, 3.325), (-.75, 3.31), (-1.02, 3.265), (-WALL_X, 3.18)]
    steps = np.linspace(a, b, 5)
    for y0, y1 in zip(steps, steps[1:]):
        for (x0, z0), (x1, z1) in zip(ceiling, ceiling[1:]):
            s.quad((x0, y0, z0), (x1, y0, z1), (x1, y1, z1), (x0, y1, z0), (-(x0 + x1), 0, -3), WALL)
    for x in (-.58, .58):
        n = 9
        for k in range(n):
            y = a + (b - a) * (k + .5) / n
            s.box((x, y, 3.292), (.13, (b - a) / n - .06, .05), TUBE, skip="+z")
    # Benches for two, face to face, between the doors, and a pole in the middle of each platform.
    for y in PANES:
        for side in (-1, 1):
            for way in (-1, 1):
                x = side * .665
                s.box((x, y + way * .50, 1.545), (.86, .42, .09), SEAT)
                s.box((x, y + way * .74, 1.80), (.86, .07, .58), SEAT)
                s.box((x, y + way * .50, 1.32), (.10, .34, .36), UNDER)
                s.tube([(side * .235, y + way * .74, 1.55), (side * .235, y + way * .74, 2.18), (side * .30, y + way * .74, 2.24), (side * 1.10, y + way * .74, 2.24)], .014, STEEL, 5)
    for y in DOORS:
        s.tube([(0, y, FLOOR_Z), (0, y, 3.32)], .018, STEEL, 6)
        for side in (-1, 1):
            # Flap seats beside the door, folded up.
            for way in (-1, 1):
                s.box((side * .84, y + way * .845, 1.80), (.42, .05, .42), SEAT)


# --- Below ---------------------------------------------------------------------------------

def wheel(s, side, y, level):
    n = {0: 28, 1: 12, 2: 6}[level]
    x = side * .99
    axis = (side, 0, 0)
    at = (x, y, WHEEL_R)
    if level == 0:
        s.spin([(-.15, .40), (-.15, .455), (-.135, .488), (-.10, .50), (.10, .50), (.135, .488), (.15, .455), (.152, .40), (.145, .315)], at, axis, n, TIRE, TURNS)
        # The hub with its slots and its cap.
        s.spin([(.145, .315), (.125, .29), (.085, .265), (.075, .17), (.115, .155), (.150, .145), (.158, .10), (.158, 0)], at, axis, n, HUB, TURNS)
        for k in range(8):
            t = k * math.pi / 4 + .2
            q = Vector((x + side * .0855, y + .215 * math.cos(t), WHEEL_R + .215 * math.sin(t)))
            s.disc(q, axis, .026, 6, RUBBER, TURNS)
        s.spin([(-.15, 0), (-.15, .40)], at, (side, 0, 0), n, UNDER)
        # The steel wheel beside it, for when a tyre goes flat, and its flange.
        s.spin([(-.36, .0), (-.36, .49), (-.33, .49), (-.33, .455), (-.23, .45), (-.23, 0)], (x, y, WHEEL_R), axis, 20, [UNDER, HUB, UNDER, UNDER, UNDER])
        return
    s.spin([(-.15, .3), (-.15, .5), (.15, .5), (.15, .3), (.12, 0)] if level == 1 else [(-.1, .5), (.15, .5), (.15, 0)], at, axis, n, [TIRE, TIRE, TIRE, HUB] if level == 1 else [TIRE, TIRE])


def steel_bogie(s, middle, level):
    """The bogie of an MF 67: its frame lies outside the wheels, with an axle box and two springs at each of them, and a shoe on both sides that slides along the third rail."""
    axles = [y for y in AXLES if y * middle > 0]
    n = {0: 28, 1: 12, 2: 6}[level]
    for side in (-1, 1):
        for y in axles:
            axis, at = (side, 0, 0), (side * .735, y, WHEEL_R)
            if level == 0:
                s.spin([(-.055, .455), (-.028, .452), (-.02, .432), (.065, .425), (.07, .37), (.03, .355), (.02, .20), (.05, .17), (.09, .13), (.09, 0)], at, axis, n, [HUB, HUB, STEEL, HUB, HUB, HUB, HUB, HUB, HUB], TURNS)
                s.spin([(-.055, 0), (-.055, .455)], at, axis, n, UNDER)
                # A few holes in the wheel, by which one sees it turn.
                for k in range(4):
                    t = k * math.pi / 2 + .3
                    s.disc(Vector((side * (.735 + .0275), y + .275 * math.cos(t), WHEEL_R + .275 * math.sin(t))), axis, .035, 6, RUBBER, TURNS)
            else:
                s.spin([(-.05, .45), (.07, .43), (.07, 0)] if level == 1 else [(-.05, .44), (.07, .44), (.07, 0)], at, axis, n, [HUB, HUB] if level == 1 else [UNDER, UNDER])
    if level == 2:
        s.box((0, middle, .55), (1.9, 2.9, .5), UNDER)
        return
    s.box((0, middle, .60), (1.24, 1.0, .34), UNDER)                               # the motor lies across the middle
    s.box((0, middle, .86), (2.0, .46, .24), UNDER)
    for side in (-1, 1):
        x = side * .985
        s.box((x, middle, .50), (.16, 1.25, .24), UNDER)
        for y in axles:
            way = 1 if y > middle else -1
            s.box((x, middle + way * .74, .60), (.16, .34, .20), UNDER)            # up over the axle
            s.box((x, y, .74), (.16, .80, .15), UNDER)
            s.box((x + side * .035, y, WHEEL_R), (.24, .27, .27), UNDER)           # the axle box
            if level:
                continue
            s.disc((x + side * .156, y, WHEEL_R), (side, 0, 0), .095, 12, HUB)
            for e in (-1, 1):
                s.spin([(-.12, .075), (.12, .075)], (x, y + e * .235, .56), (0, 0, 1), 10, HUB)
                s.spin([(-.125, 0), (-.125, .092), (-.10, .092)], (x, y + e * .235, .56), (0, 0, 1), 10, UNDER)
            s.box((side * .735, y - way * .50, WHEEL_R), (.10, .07, .34), UNDER)   # the block of the brake
        # The shoe on its beam of wood, between the axles.
        s.box((side * 1.07, middle, .33), (.05, 1.1, .11), CAB)
        s.box((side * 1.13, middle, .27), (.10, .20, .10), UNDER)
        s.box((side * 1.14, middle, .165), (.14, .30, .035), HUB)
        if level == 0:
            for e in (-1, 1):
                s.box((side * 1.05, middle + e * .48, .43), (.05, .06, .20), UNDER)
            s.tube(kit.smooth_line([(side * 1.12, middle + .1, .30), (side * 1.08, middle + .35, .46), (side * .98, middle + .42, .80)], 3), .018, RUBBER, 5)


def below(s, cab_end, level):
    front = FLOOR_END if cab_end else END
    if level < 2:
        s.quad((-HALF, -END, FOOT + .145), (HALF, -END, FOOT + .145), (HALF, front, FOOT + .145), (-HALF, front, FOOT + .145), (0, 0, -1), UNDER)
    for middle in (-5.0, 5.0):
        if MF67:
            steel_bogie(s, middle, level)
            continue
        for side in (-1, 1):
            for k in (-.75, .75):
                wheel(s, side, middle + k, level)
        if level == 2:
            s.box((0, middle, .55), (1.2, 2.6, .8), UNDER)
            continue
        # The frame of the bogie, its motors, and the horizontal wheels that lean on the guide bars, under their hats.
        s.box((0, middle, .62), (.86, 2.5, .34), UNDER)
        s.box((0, middle, .92), (1.3, .5, .3), UNDER)
        if level:
            for e in (-1, 1):
                s.box((0, middle + e * 1.45, .25), (2.3, .42, .22), UNDER)
            continue
        for side in (-1, 1):
            s.box((side * .46, middle, .60), (.12, 2.7, .20), UNDER)
            s.box((side * 1.02, middle, .47), (.30, .34, .03), HUB)
            s.box((side * .93, middle, .33), (.10, .22, .26), UNDER)
            for e in (-1, 1):
                q = (side * .97, middle + e * 1.45, 0)
                s.spin([(.14, .0), (.14, .235), (.17, .262), (.27, .262), (.30, .235)], q, (0, 0, 1), 20, TIRE)
                s.spin([(.318, .268), (.355, .262), (.47, .09), (.475, 0)], q, (0, 0, 1), 20, HUB)
                s.box((side * .72, middle + e * 1.42, .56), (.34, .20, .10), UNDER)
        for e in (-1, 1):
            s.box((0, middle + e * 1.42, .56), (1.2, .16, .20), UNDER)
    # The boxes with the electrics and the compressor.
    s.box((0, .1, .70), (2.1, 5.6, .62), UNDER)
    if level == 0:
        for side in (-1, 1):
            for y, w in ((-1.95, 1.3), (-.55, 1.2), (.75, 1.1), (2.0, 1.1)):
                s.box((side * 1.055, y, .72), (.02, w, .46), UNDER)
                for e in (-1, 1):
                    s.box((side * 1.07, y + e * w * .36, .92), (.02, .05, .03), HUB)
        if cab_end:
            for side in (-1, 1):
                # Steps up to the driver's door.
                for y in (CAB_DOOR - .18, CAB_DOOR + .18):
                    s.tube([(side * 1.13, y, 1.10), (side * 1.13, y, .52)], .014, UNDER, 5)
                for z in (.54, .80):
                    s.box((side * 1.13, CAB_DOOR, z), (.10, .38, .02), UNDER)


def build(cab_end, level, name):
    s, g = Shape(), Shape()
    for side in (-1, 1):
        wall(s, g, side, cab_end, level)
    roof(s, cab_end, level)
    end_wall(s, g, -END, -1, level)
    if cab_end:
        nose(s, g, level)
    else:
        end_wall(s, g, END, 1, level)
    below(s, cab_end, level)
    if level == 0:
        inside_of(s, cab_end)
        if cab_end:
            cab(s)
    o = s.object(name)
    return (o, g.object(name + "_glass")) if level == 0 else (o,)


def light_inside(p):
    """The least daylight and lamplight at a point: the compartment is lit all day, the cab is not."""
    if abs(p.x) < WALL_X + .06 and p.z > FLOOR_Z - .01:
        return .30 if p.y > 6.6 else .75
    return .16 if p.z < FOOT else 0.0


def light_of(name):
    """The same for each of the models."""
    return light_inside


def main():
    bpy.ops.wm.read_homefile(use_empty=True)
    kit.MATS.clear()
    for i, (color, metal, rough) in LOOKS.items():
        m = bpy.data.materials.new("m%d" % i)
        m.use_nodes = True
        b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
        b.inputs["Base Color"].default_value = (*color, 1)
        b.inputs["Metallic"].default_value, b.inputs["Roughness"].default_value = metal, rough
        if i == GLASS:
            b.inputs["Alpha"].default_value = .3
            m.surface_render_method = "BLENDED"
        if i == TUBE:
            b.inputs["Emission Color"].default_value = (1, 1, .95, 1)
            b.inputs["Emission Strength"].default_value = 4
        kit.MATS[i] = m
    objects = []
    for cab_end, name in MODELS:
        made = [*build(cab_end, 0, name), *build(cab_end, 1, name + "_far"), *build(cab_end, 2, name + "_tiny")]
        print("TRIS", name, [kit.count(o) for o in made])
        objects += made
    if "--preview" in kit.ARGS:
        pictures(objects, kit.option("--preview"), kit.option("--shots", "front,side,bogie,inside").split(","))
        return
    for o in objects:
        if not o.name.endswith("_glass"):
            kit.shade_open_sky(o, .006, bright=light_of(o.name) if "_" not in o.name else None)
        kit.tag(o)
    bpy.ops.object.select_all(action="DESELECT")
    for o in objects:
        o.select_set(True)
    path = os.path.join(kit.OUT, KIND + ".glb")
    bpy.ops.export_scene.gltf(filepath=path, export_format="GLB", use_selection=True, export_yup=True, export_animations=False, export_vertex_color="ACTIVE",
                              export_materials="PLACEHOLDER", export_apply=False)
    print("DONE", os.path.getsize(path) // 1024, "KB")


def pictures(objects, folder, shots):
    """A look at the shapes, without the livery: that is in the shader."""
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
    place = {"motor": 0, "motor_glass": 0, "trailer": -PITCH, "trailer_glass": -PITCH}
    for o in objects:
        o.hide_render = o.name not in place
        o.location.y = place.get(o.name, 0)
    if "--far" in kit.ARGS:
        for o in objects:
            o.hide_render = not o.name.endswith("_far")
            o.location.y = -PITCH if o.name.startswith("trailer") else 0
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
    scene.collection.objects.link(cam)
    scene.camera = cam
    scene.view_settings.view_transform = "Standard"
    views = {"front": ((5.2, 14.6, 2.0), (.15, 6.4, 2.0), 50), "side": ((16, 1, 2.3), (0, 1, 2.0), 30), "flat": ((0, 60, 2.2), (0, 0, 2.2), 420), "nose": ((-2.2, 11, 2.6), (0, 8, 2.2), 45),
             "bogie": ((3.4, 7.4, .9), (.6, 5.0, .7), 40), "inside": ((0, -6.6, 2.7), (0, 2, 2.1), 22), "door": ((3.4, 3.4, 2.3), (1.0, 1.9, 2.2), 45), "top": ((5, 12, 8), (0, 2, 3), 40),
             "face": ((-1.1, 12.6, 2.9), (-.1, 8, 2.25), 50), "gap": ((3.5, -5.6, 2.2), (.5, -7.4, 1.9), 40)}
    scene.render.resolution_x, scene.render.resolution_y = 1280, 860
    for name in shots:
        pos, look, lens = views[name]
        cam.location = pos
        cam.rotation_euler = (Vector(look) - Vector(pos)).to_track_quat("-Z", "Y").to_euler()
        cam.data.lens, cam.data.clip_start, cam.data.clip_end = lens, .05, 200
        scene.render.filepath = os.path.join(folder, KIND + "_%s.png" % name)
        bpy.ops.render.render(write_still=True)


if __name__ == "__main__":
    main()
