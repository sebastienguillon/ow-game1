"""Tools shared by the scripts that build cars.

A car script describes a shape and calls run(), which exports <name>.glb with these meshes: "body",
"glass", "wheel" (centred on its axle, +X is the outer side), "far" and "tiny" (whole cars for distant traffic).
  blender --background --python tools/blender/<car>.py -- <out dir> [--preview dir] [--shots a,b] [--paint r,g,b]
<out dir> "-" exports nothing. Blender axes: +Y is the front of the car, Z = 0 is the road.
"""
import math, os, sys
import bmesh
import bpy
import numpy as np
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree
from mathutils.geometry import delaunay_2d_cdt

ARGS = sys.argv[sys.argv.index("--") + 1:]
OUT = ARGS[0]


def option(name, default=""):
    return ARGS[ARGS.index(name) + 1] if name in ARGS else default

# Material ids, read by shaders/car.gdshader from UV.x.
PAINT, TRIM, CHROME, HEAD, TAIL, RIM, CABIN, PLATE, TIRE, SEAT, REFLECTOR, INK, AMBER, LAMP, VINYL, ENAMEL, PLASTIC = range(17)
BLUE, RED, YELLOW, GREEN = range(17, 21)  # the enamel of emblems
IVORY, JADE = 21, 22  # the cream half of a two-tone body, as glossy as its paint, and the green of the Paris transport board
BLACK = 23  # the black half of a police car, as glossy as its paint
GLASS = 24
SIGN, FARE_A, FARE_B, FARE_C, SIGN_INK = range(25, 30)  # a taxi's: its box, the lamps of the fares and the letters on the box. They light up (see taxi.py)
LIME, FOREST, ORANGE, CLARET = range(30, 34)  # the buses of 1983: light green band and dark green skirt, as glossy as their paint, and the orange and dark red cloth of blind and seats
PRESSED, STEEL = 34, 35  # clear pressed glass of lamps, with the reflector close behind it, and the silver paint of plain steel wheels
SLATE = 36  # slate grey plastic, between PLASTIC and STEEL: the panels around the lamps of a J9
BEACON = 37  # the blue beacons of a fire engine: they flash while it is on call (Vehicle.on_call)
SATIN = 38  # satin black paint, darker than TRIM: the bonnet and the stripes of a Manta GT/E
# 39 is the tax sticker on the windscreen. No model has it: the game adds it (scripts/vehicles/vignette.gd, tools/vignette.py)
CREAM = 40  # pale leather, without the gloss of ENAMEL: the seats and the trim of a Countach
WALNUT = 41  # polished walnut: the dashboard of a Rolls-Royce Camargue
SECOND = 42  # the second paint of a two-tone car: the shader works it out from the first (roof, pillars and bumpers of a Renault Espace)
POD = 32  # added to a mark in UV.y (badges.py): what turns with headlamps that rise at night (popup.py)


class Spec:
    """What the shared steps need to know about a car (sizes in metres)."""

    def __init__(self, name, axle, wheel_r, wheel_w, wheel_x, rim, inside, lift=.006, far_only=None, disc=RIM, far_glass=True, bright=None, extra=None, popup=None):
        self.name, self.axle, self.wheel_w = name, axle, wheel_w
        self.wheel_r = wheel_r if isinstance(wheel_r, tuple) else (wheel_r, wheel_r)  # wheel radius, in front and at the rear
        self.wheel_x = wheel_x if isinstance(wheel_x, tuple) else (wheel_x, wheel_x)  # how far out the wheels stand, in front and at the rear
        self.rim = rim              # radius of the rim, for the light version
        self.inside = inside        # says if a point is inside the cabin: left out of the light version
        self.lift = lift            # parts lying this close to the body do not shade it (see shade_open_sky)
        self.far_only = far_only    # optional replacement detail for "far" or "tiny" after decimation
        self.disc = disc            # material of the wheel discs, for the light version
        self.far_glass = far_glass  # False: far_only brings its own panes, laid on its simpler shell
        self.bright = bright        # optional: the least open sky at a point, for painted hollows that light themselves
        self.extra = extra          # optional: makes more objects for the file, under names of their own (the bellows of an articulated bus)
        self.popup = popup          # optional, for lamps that rise: the height and the place along the car of their hinge (y, z), by how many degrees they turn, and where the middle of the dipped lamp is then


class Curve:
    """Smooth curve through points that never overshoots them (monotone cubic)."""

    def __init__(self, *pts):
        pts = sorted(pts)
        self.x = np.array([p[0] for p in pts], float)
        self.y = np.array([p[1] for p in pts], float)
        h = np.diff(self.x)
        d = np.diff(self.y) / h
        m = np.zeros(len(pts))
        m[0], m[-1] = d[0], d[-1]
        for i in range(1, len(pts) - 1):
            if d[i - 1] * d[i] > 0:
                w1, w2 = 2 * h[i] + h[i - 1], h[i] + 2 * h[i - 1]
                m[i] = (w1 + w2) / (w1 / d[i - 1] + w2 / d[i])
        self.m = m

    def __call__(self, v):
        x = self.x
        if v <= x[0]:
            return float(self.y[0])
        if v >= x[-1]:
            return float(self.y[-1])
        i = int(np.searchsorted(x, v)) - 1
        h = x[i + 1] - x[i]
        t = (v - x[i]) / h
        return float((1 + 2 * t) * (1 - t) ** 2 * self.y[i] + t * (1 - t) ** 2 * h * self.m[i]
                     + t * t * (3 - 2 * t) * self.y[i + 1] + t * t * (t - 1) * h * self.m[i + 1])


def smooth(a, b, v):
    t = min(max((v - a) / (b - a), 0.0), 1.0)
    return t * t * (3 - 2 * t)

# --- Small mesh toolkit ----------------------------------------------------------------------

MATS = {}


def mat(i):
    if i not in MATS:
        paint = tuple(float(v) for v in option("--paint", ".09,.16,.30").split(","))
        looks = {PAINT: (paint, .5, .25), TRIM: ((.012, .012, .013), 0, .55), CHROME: ((.7, .7, .7), 1, .12),
                 HEAD: ((.95, .95, 1), 0, .2), TAIL: ((.35, .008, .01), 0, .12), RIM: ((.45, .46, .48), 1, .25),
                 CABIN: ((.02, .02, .022), 0, .8), PLATE: ((.8, .8, .78), 0, .4), TIRE: ((.014, .014, .015), 0, .85),
                 SEAT: ((.05, .045, .04), 0, .7), REFLECTOR: ((.55, .55, .58), 1, .2), INK: ((.02, .03, .12), 0, .5),
                 AMBER: ((.75, .16, .01), 0, .15), LAMP: ((.8, .8, .8), 1, .12), VINYL: (tuple(v * .5 for v in paint), 0, .6),
                 ENAMEL: ((.52, .51, .47), 0, .35), PLASTIC: ((.05, .051, .054), 0, .55), BLUE: ((.012, .09, .42), 0, .2), RED: ((.30, .012, .016), 0, .2),
                 YELLOW: ((.76, .44, .004), 0, .2), GREEN: ((.01, .16, .05), 0, .2),
                 IVORY: ((.79, .76, .62), 0, .1), JADE: ((.02, .38, .30), 0, .2), BLACK: ((.017, .018, .020), 0, .08), SIGN: ((.80, .77, .68), 0, .35),
                 FARE_A: ((.55, .55, .52), 0, .2), FARE_B: ((.75, .20, .01), 0, .2), FARE_C: ((.012, .03, .30), 0, .2), SIGN_INK: ((.42, .012, .012), 0, .3), GLASS: ((.02, .025, .025), 0, .02),
                 LIME: ((.15, .27, .04), 0, .12), FOREST: ((.020, .070, .036), 0, .12), ORANGE: ((.56, .085, .015), 0, .7), CLARET: ((.30, .012, .016), 0, .7),
                 PRESSED: ((.42, .43, .44), 1, .35), STEEL: ((.28, .285, .29), 1, .4),
                 SLATE: ((.13, .136, .142), 0, .5), BEACON: ((.012, .09, .42), 0, .12), SATIN: ((.010, .010, .011), 0, .36), CREAM: ((.60, .52, .39), 0, .6), WALNUT: ((.150, .058, .020), 0, .22), SECOND: ((.155, .089, .042), 0, .36)}
        col, metal, rough = looks[i]
        m = bpy.data.materials.new(f"m{i}")
        m.use_nodes = True
        b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
        b.inputs["Base Color"].default_value = (*col, 1)
        b.inputs["Metallic"].default_value = metal
        b.inputs["Roughness"].default_value = rough
        if i == PAINT:
            b.inputs["Coat Weight"].default_value = 1
            b.inputs["Coat Roughness"].default_value = .04
        if i == HEAD:
            b.inputs["Emission Color"].default_value = (1, 1, 1, 1)
            b.inputs["Emission Strength"].default_value = 1.5
        if i == GLASS:
            b.inputs["Alpha"].default_value = .45
            m.surface_render_method = "BLENDED"
        MATS[i] = m
    return MATS[i]


def make(name, verts, faces, material, link=True):
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(v) for v in verts], [], faces)
    me.materials.append(mat(material))
    me.update()
    o = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(o)
    return o


def from_bmesh(name, bm, material):
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    me.materials.clear()
    me.materials.append(mat(material))
    for p in me.polygons:
        p.material_index = 0
    o = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(o)
    return o


def rounded(pts, r, n=5):
    """A polygon with its corners rounded. A point may carry its own radius as a third number."""
    out = []
    for i, p in enumerate(pts):
        rr = p[2] if len(p) > 2 else r
        a, b, c = Vector(pts[i - 1][:2]), Vector(p[:2]), Vector(pts[(i + 1) % len(pts)][:2])
        d1, d2 = min(rr, (a - b).length * .48), min(rr, (c - b).length * .48)
        p1, p2 = b + (a - b).normalized() * d1, b + (c - b).normalized() * d2
        for k in range(n + 1):
            t = k / n
            out.append((1 - t) ** 2 * p1 + 2 * t * (1 - t) * b + t * t * p2)
    return out


def bend(a, b, c, r, n):
    """The corner b of the line a-b-c, rounded with n points."""
    a, b, c = Vector(a), Vector(b), Vector(c)
    d1, d2 = min(r, (a - b).length * .48), min(r, (c - b).length * .48)
    p1, p2 = b + (a - b).normalized() * d1, b + (c - b).normalized() * d2
    return [(1 - t) ** 2 * p1 + 2 * t * (1 - t) * b + t * t * p2 for t in np.linspace(0, 1, n).tolist()]


def mirror_x(pts):
    """Completes an outline given for x >= 0, from its middle around to its middle."""
    return list(pts) + [(-p[0], *p[1:]) for p in reversed(pts) if p[0] > 0]


def resample(pts, step, closed=True):
    pts = [Vector(p) for p in pts]
    if closed:
        pts.append(pts[0])
    out = []
    for a, b in zip(pts, pts[1:]):
        n = max(1, int(math.ceil((b - a).length / step)))
        out += [a.lerp(b, k / n) for k in range(n)]
    if not closed:
        out.append(pts[-1])
    return out


class Skin:
    """A finished surface that other parts are laid onto."""

    def __init__(self, *objs):
        self.trees = []
        for o in objs:
            bm = bmesh.new()
            bm.from_mesh(o.data)
            self.trees.append(BVHTree.FromBMesh(bm))
            bm.free()

    def hit(self, origin, direction):
        best = None
        for t in self.trees:
            loc, nor, _, dist = t.ray_cast(origin, direction)
            if loc is not None and (best is None or dist < best[2]):
                best = (loc, nor if nor.dot(direction) < 0 else -nor, dist)
        return best


class Frame:
    """A drawing board in front of the car: (u, v) on the board is shot along `look` onto the skin."""

    def __init__(self, origin, u, look, v=(0, 0, 1)):
        self.o, self.u, self.v, self.d = Vector(origin), Vector(u).normalized(), Vector(v), Vector(look).normalized()

    def shoot(self, skin, p):
        return skin.hit(self.o + self.u * p[0] + self.v * p[1] - self.d * 1.5, self.d)

    def mirrored(self):
        f = Frame.__new__(Frame)
        m = Vector((-1, 1, 1))
        f.o, f.u, f.v, f.d = self.o * m, self.u * m, self.v * m, self.d * m
        return f


SIDE_R = Frame((1.2, 0, 0), (0, 1, 0), (-1, 0, 0))
FROM_TOP = Frame((0, 0, 2), (1, 0, 0), (0, 0, -1), (0, 1, 0))
FROM_FRONT = Frame((0, 3, 0), (1, 0, 0), (0, -1, 0))
FROM_BACK = Frame((0, -3, 0), (1, 0, 0), (0, 1, 0))

def fill(outline, step, inner=True):
    pts = resample(outline, step)
    n = len(pts)
    lo = [min(p[i] for p in pts) for i in (0, 1)]
    hi = [max(p[i] for p in pts) for i in (0, 1)]

    def inside(q):
        c = False
        for i in range(n):
            a, b = pts[i], pts[i - 1]
            if (a[1] > q[1]) != (b[1] > q[1]) and q[0] < (b[0] - a[0]) * (q[1] - a[1]) / (b[1] - a[1]) + a[0]:
                c = not c
        return c

    more = []
    y = lo[1] + step * .5
    row = 0
    while inner and y < hi[1]:
        x = lo[0] + step * (.5 if row % 2 else 1.0)
        while x < hi[0]:
            q = Vector((x, y))
            if inside(q) and min((q - p).length for p in pts) > step * .55:
                more.append(q)
            x += step
        y += step * .866
        row += 1
    v, _, f, *_ = delaunay_2d_cdt([Vector(p) for p in pts] + more, [(i, (i + 1) % n) for i in range(n)], [], 1, 1e-6)
    return v, [list(t) for t in f], n


def patch(name, skin, frame, outline, material, offset=.002, step=.05, flip=False):
    """A sheet with the given outline lying on the skin, `offset` above it."""
    v, f, _ = fill(outline, step)
    co = []
    for p in v:
        h = frame.shoot(skin, p)
        co.append(h[0] + h[1] * offset if h else Vector((0, 0, -9)))
    o = make(name, co, f, material)
    bm = bmesh.new()
    bm.from_mesh(o.data)
    bmesh.ops.delete(bm, geom=[x for x in bm.verts if x.co.z < -1], context="VERTS")
    bm.normal_update()
    if sum(x.normal.dot(frame.d) for x in bm.faces) > 0:
        bmesh.ops.reverse_faces(bm, faces=bm.faces)
    bm.to_mesh(o.data)
    bm.free()
    return o


def pocket(skin, frame, outline, depth, material, step=.05, out=.12, inner=True, draft=0.0, lift=0.0):
    """A solid that cuts a hollow of the given outline and depth into the skin. Its floor follows the skin, or without `inner` points
    only spans the outline: evenly dark, where something stands on it. depth: a number, or a function of the point on the board.
    draft: how much smaller the floor is than the opening on every side, for a pressing with sloping walls.
    lift: how far outside the skin the slope starts. Exactly on the skin (0) it leaves slivers, which can spoil the next cuts."""
    v, f, n = fill(outline, step, inner)
    top, bot, edge = [], [], []
    lo, hi = [Vector((f(p[0] for p in v), f(p[1] for p in v))) for f in (min, max)]
    mid, half = (lo + hi) / 2, (hi - lo) / 2
    for p in v:
        h = frame.shoot(skin, p)
        base = h[0] if h else frame.o
        top.append(base - frame.d * out)
        if draft:
            edge.append(base - frame.d * lift)
            p = [m + (c - m) * (1 - draft / r) for c, m, r in zip(p, mid, half)]
            h = frame.shoot(skin, p)
            base = h[0] if h else base
        bot.append(base + frame.d * (depth(p) if callable(depth) else depth))
    m = len(v)
    faces = [list(t) for t in f] + [[i + m for i in reversed(t)] for t in f]
    rings = [0, 2 * m, m] if draft else [0, m]
    faces += [[i + a, (i + 1) % n + a, (i + 1) % n + b, i + b] for a, b in zip(rings, rings[1:]) for i in range(n)]
    return solid(make("cut", top + bot + edge[:n], faces, material))


def solid(o):
    bm = bmesh.new()
    bm.from_mesh(o.data)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(o.data)
    bm.free()
    return o


def prism(outline, axis, a, b, material):
    """The outline pushed straight through along one axis ("x", "y" or "z")."""
    n = len(outline)
    if axis == "x":
        vs = [(a, p[0], p[1]) for p in outline] + [(b, p[0], p[1]) for p in outline]
    elif axis == "y":
        vs = [(p[0], a, p[1]) for p in outline] + [(p[0], b, p[1]) for p in outline]
    else:
        vs = [(p[0], p[1], a) for p in outline] + [(p[0], p[1], b) for p in outline]
    fs = [list(range(n)), list(range(2 * n - 1, n - 1, -1))] + [[i, i + n, (i + 1) % n + n, (i + 1) % n] for i in range(n)]
    return solid(make("cut", vs, fs, material))


def cut(o, tools):
    """Takes the tools away from `o`. Blender can get that wrong without an error: it deletes the whole body, or leaves a piece of a tool standing."""
    uncut, area = Skin(o).trees[0], sum(f.area for f in o.data.polygons)
    for t in tools:
        m = o.modifiers.new("cut", "BOOLEAN")
        m.operation, m.solver, m.object, m.material_mode = "DIFFERENCE", "EXACT", t, "TRANSFER"
        bpy.context.view_layer.objects.active = o
        bpy.ops.object.modifier_apply(modifier=m.name)
    for t in tools:
        bpy.data.objects.remove(t)
    if sum(f.area for f in o.data.polygons) < .3 * area:
        raise RuntimeError("A cut has deleted the body: apply the tools one by one, or change their order (the screens before the room).")
    for v in o.data.vertices:
        near, normal, _, distance = uncut.find_nearest(v.co)
        if distance > .004 and (v.co - near).dot(normal) > .7 * distance:
            raise RuntimeError(f"A cut has left a piece of its tool {distance * 100:.1f} cm outside the body, at {[round(c, 2) for c in v.co]}: give that pocket some lift.")


def wheel_houses(path, inner, material, thick=.022):
    """The room that the rear wheel wells and their walls take up in the cabin. path: the rear arch, from foot to foot. inner: how far in the wells reach (see `tub`).
    Take it away from what hollows out the cabin: where the floor lies lower than the arch the well would be open, and one saw the seats and the street through it."""
    pts = [Vector(p[:2]) for p in (path if path[0][0] > path[-1][0] else path[::-1])]      # from the front to the rear
    ways = [(pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized() for i in range(len(pts))]
    line = [p + Vector((t.y, -t.x)) * thick for p, t in zip(pts, ways)]
    return [prism([(line[0].x, .05), *map(tuple, line), (line[-1].x, .05)], "x", s * (inner - thick), s * 1.2, material) for s in (-1, 1)]


def beside_wheels(parts, path, inner, thick=.026):
    """Cuts the bench to the width between the wheel houses, or it stands in both wells."""
    low, high, top = min(p[0] for p in path), max(p[0] for p in path), max(p[1] for p in path) + thick
    for o in parts:
        at_, material = [o.matrix_world @ v.co for v in o.data.vertices], next((m for m in (SEAT, VINYL, CREAM) if o.data.materials[0] == mat(m)), None)
        if material and max(p.x for p in at_) > inner - thick and min(p.y for p in at_) < high and max(p.y for p in at_) > low and min(p.z for p in at_) < top:
            cut(o, wheel_houses(path, inner, material, thick))


def cut_body(hull, tools):
    """Keep the original wing reflections across wheel tubs and cabin cutouts."""
    original = hull.copy()
    original.data = hull.data.copy()
    cut(hull, tools)
    keep_reflections(hull, original)
    bpy.data.objects.remove(original)


def ribbon(skin, frame, line, width, material, offset=.0012, closed=False, step=.03, crown=0.0, gap=.2, even=0):
    """A thin strip following a line on the skin: panel gaps, window seals, arch lips. It is left out where two points lie more than `gap` apart.
    even: how often its tilt is averaged along the line. A wide one on a sharply bent skin follows every facet otherwise, and its edges look torn."""
    pts = resample(line, step, closed)
    hits = [frame.shoot(skin, p) for p in pts]
    keep = [h for h in hits if h]
    if len(keep) < 2:
        return None
    vs, fs, n = [], [], len(keep)
    for _ in range(even):
        near = [(keep[i - 1] if i or closed else keep[0], keep[(i + 1) % n] if i < n - 1 or closed else keep[-1]) for i in range(n)]
        keep = [(p, (a[1] + nor * 2 + b[1]).normalized(), d) for (p, nor, d), (a, b) in zip(keep, near)]
    cols = 3 if crown else 2
    for i, (p, nor, _) in enumerate(keep):
        a = keep[i - 1][0] if i or closed else p
        b = keep[(i + 1) % n][0] if i < n - 1 or closed else p
        side = (b - a).cross(nor).normalized() * width * .5
        vs.append(p - side + nor * offset)
        if crown:
            vs.append(p + nor * (offset + crown))
        vs.append(p + side + nor * offset)
    for i in range(n if closed else n - 1):
        j = (i + 1) % n
        if (keep[i][0] - keep[j][0]).length > gap:
            continue
        for c in range(cols - 1):
            fs.append([i * cols + c, i * cols + c + 1, j * cols + c + 1, j * cols + c])
    o = make("line", vs, fs, material)
    bm = bmesh.new()
    bm.from_mesh(o.data)
    bm.normal_update()
    if sum(x.normal.dot(keep[min(x.verts[0].index // cols, n - 1)][1]) for x in bm.faces) < 0:
        bmesh.ops.reverse_faces(bm, faces=bm.faces)
    bm.to_mesh(o.data)
    bm.free()
    return o


def box(center, size, material, bevel=.0, seg=2, rot=None, taper=None):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1)
    for v in bm.verts:
        v.co = Vector((v.co.x * size[0], v.co.y * size[1], v.co.z * size[2]))
        if taper and v.co.z > 0:
            v.co.x *= taper[0]
            v.co.y *= taper[1]
    if bevel:
        bmesh.ops.bevel(bm, geom=bm.edges[:], offset=bevel, segments=seg, profile=.5, affect="EDGES")
    m = Matrix.Translation(center)
    if rot:
        m = m @ Matrix.Rotation(rot[0], 4, "X") @ Matrix.Rotation(rot[1], 4, "Y") @ Matrix.Rotation(rot[2], 4, "Z")
    bmesh.ops.transform(bm, matrix=m, verts=bm.verts)
    return from_bmesh("box", bm, material)


def tube(points, r, material, n=8, closed=False):
    pts = [Vector(p) for p in points]
    vs, fs, m = [], [], len(pts)
    for i, p in enumerate(pts):
        a = pts[i - 1] if i or closed else p
        b = pts[(i + 1) % m] if i < m - 1 or closed else p
        t = (b - a).normalized()
        s = t.orthogonal().normalized() if abs(t.x) < .9 else t.cross(Vector((0, 0, 1))).normalized()
        s = t.cross(Vector((0, 0, 1)) if abs(t.z) < .9 else Vector((1, 0, 0))).normalized()
        u = t.cross(s)
        vs += [p + (s * math.cos(2 * math.pi * k / n) + u * math.sin(2 * math.pi * k / n)) * r for k in range(n)]
    for i in range(m if closed else m - 1):
        j = (i + 1) % m
        fs += [[i * n + k, i * n + (k + 1) % n, j * n + (k + 1) % n, j * n + k] for k in range(n)]
    if not closed:
        fs += [list(range(n)), [(m - 1) * n + k for k in reversed(range(n))]]
    return solid(make("tube", vs, fs, material))


def lathe(profile, n, material_of, axis_x=0.0):
    """Turns (x along the axle, radius) around the axle."""
    vs, fs, mats = [], [], []
    m = len(profile)
    for k in range(n):
        a = 2 * math.pi * k / n
        vs += [(axis_x + p[0], p[1] * math.cos(a), p[1] * math.sin(a)) for p in profile]
    for k in range(n):
        j = (k + 1) % n
        for i in range(m - 1):
            fs.append([k * m + i, k * m + i + 1, j * m + i + 1, j * m + i])
            mats.append(material_of(i))
    o = make("lathe", vs, fs, TRIM)
    o.data.materials.clear()
    used = sorted(set(mats))
    for u in used:
        o.data.materials.append(mat(u))
    for p, u in zip(o.data.polygons, mats):
        p.material_index = used.index(u)
    return o


def sweep(skin, frame, line, profile, material, closed=True, step=.04):
    """A moulding along a line on the skin. The profile is given as (to the left of the line, towards the viewer)."""
    keep = [(p, h[0]) for p in resample(line, step, closed) for h in [frame.shoot(skin, p)] if h]
    n, m, out = len(keep), len(profile), -frame.d
    vs, fs = [], []
    for i, (p, at) in enumerate(keep):
        a = keep[i - 1][0] if i or closed else p
        b = keep[(i + 1) % n][0] if i < n - 1 or closed else p
        t = (b - a).normalized()
        vs += [at + (frame.u * -t.y + frame.v * t.x) * c[0] + out * c[1] for c in profile]
    for i in range(n if closed else n - 1):
        j = (i + 1) % n
        fs += [[i * m + k, i * m + k + 1, j * m + k + 1, j * m + k] for k in range(m - 1)]
    o = make("moulding", vs, fs, material)
    me = o.data
    mid = [sum((vs[i * m + k] for k in range(m)), Vector()) / m for i in range(n)]
    if sum((p.center - mid[p.vertices[0] // m]).dot(p.normal) * p.area for p in me.polygons) < 0:
        me.flip_normals()
    return o


def sheet(rows, material, look, name="sheet"):
    """A surface through a grid of points, facing against `look`."""
    n, m = len(rows), len(rows[0])
    o = make(name, [p for r in rows for p in r], [[i * m + k, i * m + k + 1, (i + 1) * m + k + 1, (i + 1) * m + k] for i in range(n - 1) for k in range(m - 1)], material)
    if sum(p.normal.dot(Vector(look)) * p.area for p in o.data.polygons) > 0:
        o.data.flip_normals()
    return o


def rail(path, loop, material, back, slant=None):
    """A closed bar that follows a path seen from above. `loop` holds (height, how far inside the path)."""
    n, m, vs = len(path), len(loop), []
    for i, p in enumerate(path):
        t = (path[min(i + 1, n - 1)] - path[max(i - 1, 0)]).normalized()
        q = Vector((-t.y, t.x))
        if q.dot(Vector((0, back)) - p) < 0:
            q = -q
        vs += [Vector((p.x + q.x * d, p.y + q.y * d, z)) for z, d in loop]
    fs = [[i * m + k, i * m + (k + 1) % m, (i + 1) * m + (k + 1) % m, (i + 1) * m + k] for i in range(n - 1) for k in range(m)]
    return solid(make("rail", vs, fs + [list(range(m)), list(range((n - 1) * m, n * m))], material))


def mirrored(objs):
    """The same parts for the other side of the car."""
    out = []
    for o in objs:
        c = o.copy()
        c.data = o.data.copy()
        c.data.transform(Matrix.Scale(-1, 4, (1, 0, 0)))
        c.data.flip_normals()
        bpy.context.scene.collection.objects.link(c)
        out.append(c)
    return out


def turned(profile, n, material, at, look):
    """A turned part (see lathe) whose axis points along `look`."""
    o = lathe(profile, n, lambda i: material)
    solid_normals(o)
    # An open shell (a lamp's bowl, a ring) shows the side that faces along the axis.
    if sum(p.normal.x * p.area for p in o.data.polygons) < 0:
        o.data.flip_normals()
    q = Vector(look).normalized().to_track_quat("X", "Z").to_matrix().to_4x4()
    o.data.transform(Matrix.Translation(at) @ q)
    return o


def join(name, objs):
    objs = [o for o in objs if o]
    bpy.ops.object.select_all(action="DESELECT")
    for o in objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    bpy.ops.object.join()
    o = objs[0]
    o.name = o.data.name = name
    return o

def thicken(o, depth):
    o.data.materials.append(mat(CABIN))
    m = o.modifiers.new("t", "SOLIDIFY")
    m.thickness, m.offset, m.material_offset, m.material_offset_rim = depth, -1, 1, 1
    bpy.context.view_layer.objects.active = o
    bpy.ops.object.modifier_apply(modifier=m.name)


def bars(skin, frame, half_width_at, zs, depth, r, material):
    """Horizontal bars set back inside an opening."""
    out = []
    for z in zs:
        w = half_width_at(z)
        pts = []
        for u in np.linspace(-w, w, 15):
            h = frame.shoot(skin, (u, z))
            if h:
                pts.append(h[0] + frame.d * depth)
        out.append(tube(pts, r, material, 6))
    return out

def number_plate(center, back, paper, ink, size=(.44, .115), edge=TRIM, label="7KR 4127"):
    """A number plate facing forwards, or backwards with `back`."""
    s = -1 if back else 1
    parts = [box(center, (size[0], .012, size[1]), paper, .004, 1),
             box(center + Vector((0, -.004 * s, 0)), (size[0] + .02, .010, size[1] + .02), edge, .004, 1)]
    return parts + [lettering(label, center + Vector((0, .0068 * s, 0)), back, ink, min(.095, size[0] * (1.435 / len(label))))]


def straps(parts, at, back=False, xs=(-.13, .13), drop=0.0, reach=.14, size=(.026, .022)):
    """What holds a number plate that stands clear of the car: two flat straps from its rear side to what the photos leave it before, the apron or the bumper. Give it the parts without
    the plate. at: the middle of the plate; drop: how far below that the straps lie. Where nothing stands behind within `reach`, they rise from its upper edge to the bumper above."""
    points, faces = [], []
    for o in filter(None, parts):
        base = len(points)
        points += [o.matrix_world @ v.co for v in o.data.vertices]
        faces += [tuple(base + i for i in f.vertices) for f in o.data.polygons]
    tree, s, out = BVHTree.FromPolygons(points, faces), -1 if back else 1, []
    for x in xs:
        start = Vector(at) + Vector((x, -.007 * s, -drop))
        hit = tree.ray_cast(start, Vector((0, -s, 0)), reach)[0]
        if hit:
            out.append(box((start + hit) / 2, (size[0], abs(start.y - hit.y) + .010, size[1]), TIRE))
            continue
        hit = tree.ray_cast(start, Vector((0, 0, 1)), reach)[0]
        if not hit:
            raise RuntimeError(f"nothing to hold the plate at {tuple(at)}")
        out.append(box((start + hit) / 2, (size[0], .005, hit.z - start.z + .010), TIRE))
    return out


def lettering(label, center, back, ink, height):
    t = bpy.data.curves.new("t", "FONT")
    t.body, t.size, t.align_x, t.align_y, t.resolution_u = label, height, "CENTER", "CENTER", 2
    to = bpy.data.objects.new("t", t)
    bpy.context.scene.collection.objects.link(to)
    to.rotation_euler = (math.pi / 2, 0, 0 if back else math.pi)
    to.location = center
    bpy.context.view_layer.update()
    me = bpy.data.meshes.new_from_object(to)
    me.transform(to.matrix_world)
    bpy.data.objects.remove(to)
    me.materials.clear()
    me.materials.append(mat(ink))
    me.attributes.new("badge", "INT", "FACE").data.foreach_set("value", [2] * len(me.polygons))
    text = bpy.data.objects.new("plate_text", me)
    bpy.context.scene.collection.objects.link(text)
    return text


def smooth_line(pts, n=8):
    """A soft curve through the points (Catmull-Rom)."""
    p = [Vector(q) for q in pts]
    p = [p[0] * 2 - p[1]] + p + [p[-1] * 2 - p[-2]]
    out = []
    for i in range(1, len(p) - 2):
        for k in range(n):
            t = k / n
            out.append(.5 * ((2 * p[i]) + (p[i + 1] - p[i - 1]) * t + (2 * p[i - 1] - 5 * p[i] + 4 * p[i + 1] - p[i + 2]) * t * t
                             + (3 * p[i] - p[i - 1] - 3 * p[i + 1] + p[i + 2]) * t ** 3))
    out.append(p[-2])
    return out

def trim_hidden(o, hidden):
    """Darkens what sits under the windscreens (the faces `hidden` says yes to) and thins out the flat underside."""
    names = [m.name for m in o.data.materials]
    if "m6" not in names:
        o.data.materials.append(mat(CABIN))
    if "m1" not in names:
        o.data.materials.append(mat(TRIM))
    names = [m.name for m in o.data.materials]
    cabin, trim = names.index("m6"), names.index("m1")
    bm = bmesh.new()
    bm.from_mesh(o.data)
    bm.normal_update()
    under = []
    for f in bm.faces:
        c = f.calc_center_median()
        if f.normal.z < -.9 and c.z < .4:
            f.material_index = trim
            under.append(f)
        elif f.normal.z > .5 and hidden(f):
            f.material_index = cabin
    edges = {e for f in under for e in f.edges}
    verts = {v for f in under for v in f.verts}
    bmesh.ops.dissolve_limit(bm, angle_limit=math.radians(6), verts=list(verts), edges=list(edges), delimit={"MATERIAL"})
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4])
    bm.to_mesh(o.data)
    bm.free()


def finish(o, angle=38):
    for p in o.data.polygons:
        p.use_smooth = True
    o.data.set_sharp_from_angle(angle=math.radians(angle))


def keep_reflections(o, source, crisp=False, but=None):
    """Cutting holes disturbs the shading around them: takes the normals back from the uncut shape.
    With `crisp`, large faces decide the shading, so flat panels stay flat up to their narrow rounded edges.
    "round" is for bodies that bend everywhere: the smaller a face, the more it says about the slope at its corner. Large faces there drew ripples along the flanks of dark cars.
    but(centre, normal): narrow faces that say nothing about the panels beside them, such as the inner side of a lip that dies out."""
    finish(o, 35)
    src = source.data
    for p in src.polygons:
        p.use_smooth = True
    bm = bmesh.new()
    bm.from_mesh(src)
    bmesh.ops.triangulate(bm, faces=bm.faces)
    bm.normal_update()
    def corner(f, v):
        return next(loop for loop in f.loops if loop.vert == v).calc_angle()

    if crisp:
        for v in bm.verts:
            # The flat floor doesn't count, or the lower edge of a painted skirt turns down with it and shines like a mirror.
            around = [f for f in v.link_faces if f.normal.z > -.97 and not (but and but(f.calc_center_median(), f.normal))] or v.link_faces
            # The angle at the corner counts too, or a four-sided face weighs twice where the line that halves it ends: along the crease over the Testarossa's strakes two points
            # leant up more than their neighbours, and each caught the sun as a white splinter.
            v.normal = sum((f.normal * (corner(f, v) / max(f.calc_area(), 1e-6) if crisp == "round" else f.calc_area()) for f in around), Vector()).normalized()
    bm.verts.ensure_lookup_table()
    bm.faces.ensure_lookup_table()
    tree = BVHTree.FromBMesh(bm)
    from mathutils.interpolate import poly_3d_calc
    me = o.data
    paint = [i for i, m in enumerate(me.materials) if m.name in ("m0", f"m{BLACK}", f"m{SATIN}", f"m{SECOND}")]
    normals = [Vector(n.vector) for n in me.corner_normals]
    for p in me.polygons:
        if p.material_index not in paint or but and but(p.center, p.normal):
            continue
        for li in p.loop_indices:
            co = me.vertices[me.loops[li].vertex_index].co
            loc, _, fi, dist = tree.find_nearest(co)
            if loc is None or dist > .002:
                continue
            vs = bm.faces[fi].verts
            w = poly_3d_calc([v.co for v in vs], loc)
            n = sum((v.normal * k for v, k in zip(vs, w)), Vector()).normalized()
            if n.dot(p.normal) > .7:
                normals[li] = n
    bm.free()
    me.normals_split_custom_set([tuple(n) for n in normals])


def solid_normals(o):
    bm = bmesh.new()
    bm.from_mesh(o.data)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(o.data)
    bm.free()


# --- Finishing -------------------------------------------------------------------------------

def panel_spans(me):
    """Longest painted triangle touching each vertex, in metres.

    Use the exported triangles, including the diagonals inside a boot or bonnet
    end cap. The same corner can belong to a small bevel and a very wide panel.
    """
    spans = np.zeros(len(me.vertices))
    paint = {i for i, m in enumerate(me.materials) if m in (MATS.get(PAINT), MATS.get(BLACK), MATS.get(SATIN), MATS.get(SECOND))}
    if not paint:
        return spans
    for tri in me.loop_triangles:
        if tri.material_index not in paint:
            continue
        a, b, c = (me.vertices[i].co for i in tri.vertices)
        size = max((a-b).length, (b-c).length, (c-a).length)
        for i in tri.vertices:
            spans[i] = max(spans[i], size)
    return spans


def dimmed(o, light):
    """Coloured or fluted glass is deep, though it is drawn as a plain sheet: at most so much sky (0..1) reaches it.
    light: a number, a list with one for every point, or a function of the point."""
    points = o.data.vertices
    values = [1 - v for v in (light if isinstance(light, list) else [light(p.co) if callable(light) else light for p in points])]
    assert len(values) == len(points), "one value for every point"
    o.data.attributes.new("dim", "FLOAT", "POINT").data.foreach_set("value", values)
    return o


def raised(popup):
    """The turn that takes the lamps of a car from closed to open."""
    at = Matrix.Translation((0, popup[0], popup[1]))
    return at @ Matrix.Rotation(math.radians(popup[2]), 4, "X") @ at.inverted()


def hinge(popup):
    """Two empty objects that tell the game how the lamps turn (Look._load_car): "popup" stands on the hinge, turned as far as they do, and "popup_lamp" in the dipped lamp."""
    out = []
    for name, at, turn in (("popup", (0, *popup[:2]), math.radians(popup[2])), ("popup_lamp", popup[3], 0)):
        o = bpy.data.objects.new(name, None)
        o.location, o.rotation_euler = at, (turn, 0, 0)
        bpy.context.scene.collection.objects.link(o)
        out.append(o)
    return out


def shade_open_sky(o, lift, rays=48, bright=None, popup=None):
    """Stores how much sky each corner sees (0..1) in the vertex colour: soft contact shadows for free.
    It looks from `lift` metres above the surface. bright: the least value at a point (see Spec). Points that `dimmed` has marked get less.
    Lamps that rise (`popup`) get the light of the pose in which they see more, up or closed (a closed lid is a piece of the bonnet), all the rest that of a car with its lamps closed."""
    marks = o.data.attributes.get("badge")
    pods = {i for p in o.data.polygons for i in p.vertices if marks.data[p.index].value >= POD} if popup and marks else set()
    up = raised(popup) if pods else None
    bm = bmesh.new()
    bm.from_mesh(o.data)
    far = max(4, max(abs(v.co.y) for v in o.data.vertices) + .6)
    floor = [bm.verts.new(p) for p in ((-3, -far, 0), (3, -far, 0), (3, far, 0), (-3, far, 0))]
    bm.faces.new(floor)
    bmesh.ops.triangulate(bm, faces=bm.faces)
    tree = BVHTree.FromBMesh(bm)
    if pods:
        bm.verts.ensure_lookup_table()
        for i in pods:
            bm.verts[i].co = up @ bm.verts[i].co
        open_tree = BVHTree.FromBMesh(bm)
    bm.free()
    rng = np.random.default_rng(7)
    d = rng.normal(size=(rays, 3))
    d /= np.linalg.norm(d, axis=1)[:, None]
    dirs = [Vector(v) for v in d]
    me = o.data
    spans = panel_spans(me)
    dim = me.attributes.get("dim")
    cache = {}
    vals = np.ones((len(me.loops), 4), np.float32)
    nor = me.corner_normals
    for p in me.polygons:
        for li in p.loop_indices:
            vi = me.loops[li].vertex_index
            n = Vector(nor[li].vector)
            key = (vi, round(n.x, 1), round(n.y, 1), round(n.z, 1))
            if key not in cache:
                poses = [(me.vertices[vi].co, n, tree)]
                if vi in pods:
                    poses.append((up @ me.vertices[vi].co, up.to_3x3() @ n, open_tree))
                cache[key] = 0.0
                for at, n, around in poses:
                    start = at + n * lift
                    # A sample inside a lamp or bumper cannot represent the whole
                    # panel. Fade out local contacts as the sample spacing grows,
                    # keeping the ground's contribution even on distant meshes.
                    broad = smooth(.055, .16, spans[vi])
                    got = tot = 0.0
                    for q in dirs:
                        c = q.dot(n)
                        q2 = q if c > 0 else -q
                        c = abs(c)
                        tot += c
                        if broad and start.z + 1.2 * q2.z <= 0:
                            continue
                        if broad == 1 or around.ray_cast(start, q2, 1.2)[0] is None:
                            got += c
                        else:
                            got += c * broad
                    # Decimation can leave a zero-area corner with no normal.
                    cache[key] = max(cache[key], got / tot if tot > 1e-6 else 1.0)
                if bright:
                    cache[key] = max(cache[key], bright(at))
                if dim:
                    cache[key] = min(cache[key], 1 - dim.data[vi].value)
            vals[li, :3] = cache[key]
    att = me.color_attributes.new("sky", "BYTE_COLOR", "CORNER")
    att.data.foreach_set("color_srgb", vals.ravel())
    me.color_attributes.active_color = att


def tag(o):
    """Writes the material id into UV.x and leaves one material on the mesh. In the game UV.y is 1 for emblems and 2 for lettering, 6 for flutes that are only drawn close by (badges.py), else 0, and `POD` more for lamps that rise."""
    me = o.data
    ids = [int(m.name.split(".")[0][1:]) for m in me.materials]
    for uv in list(me.uv_layers):
        me.uv_layers.remove(uv)
    layer = me.uv_layers.new(name="UVMap")
    badge = me.attributes.get("badge")
    for p in me.polygons:
        v = 1.0 - (badge.data[p.index].value if badge else 0)  # glTF flips V
        for li in p.loop_indices:
            layer.data[li].uv = (float(ids[p.material_index]), v)
    one = bpy.data.materials.get("car") or bpy.data.materials.new("car")
    me.materials.clear()
    me.materials.append(one)
    for p in me.polygons:
        p.material_index = 0


def drop_pieces(o, test):
    """Removes the loose pieces of a mesh that `test`, given their vertices, says yes to."""
    bm = bmesh.new()
    bm.from_mesh(o.data)
    seen, gone = set(), []
    for v in bm.verts:
        if v in seen:
            continue
        stack, piece = [v], []
        seen.add(v)
        while stack:
            q = stack.pop()
            piece.append(q)
            for e in q.link_edges:
                w = e.other_vert(q)
                if w not in seen:
                    seen.add(w)
                    stack.append(w)
        if test(piece):
            gone += piece
    bmesh.ops.delete(bm, geom=gone, context="VERTS")
    bm.to_mesh(o.data)
    bm.free()


def far_copy(spec, car, pane, target=2300, wheel_sides=10, name="far"):
    """The whole car in one light mesh, for traffic in the distance."""
    parts = []
    for o in (car, pane):
        c = o.copy()
        c.data = o.data.copy()
        bpy.context.scene.collection.objects.link(c)
        parts.append(c)
    # Small parts vanish at a distance: drop loose pieces under 12 cm, except lamps.
    lamps = [i for i, m in enumerate(car.data.materials) if m in (MATS.get(TAIL), MATS.get(AMBER), MATS.get(LAMP))]

    def dropped(piece):
        size = max(max(q.co[i] for q in piece) - min(q.co[i] for q in piece) for i in range(3))
        if not piece[0].link_faces or all(spec.inside(q.co) for q in piece):
            return True
        return (size < .12 or len(piece) < 60 and size < .5) and piece[0].link_faces[0].material_index not in lamps

    drop_pieces(parts[0], dropped)
    # The glass of a lamp would hide it, as glass is opaque here.
    drop_pieces(parts[1], lambda piece: max((q.co - piece[0].co).length for q in piece) < .2)
    if not spec.far_glass:
        parts[1].data.clear_geometry()
    parts[0].data.normals_split_custom_set([(0, 0, 0)] * len(parts[0].data.loops))
    wheel_budget = 4 * wheel_sides * 14
    if name == "tiny":
        # Also lighten glass for tiny (>105 m) meshes so glass doesn't eat the whole budget.
        mg = parts[1].modifiers.new("dg", "DECIMATE")
        mg.ratio = min(1.0, max(0.15, 180.0 / max(count(parts[1]), 1)))
        bpy.context.view_layer.objects.active = parts[1]
        bpy.ops.object.modifier_apply(modifier=mg.name)
    m = parts[0].modifiers.new("d", "DECIMATE")
    m.ratio = min(1.0, max(0.015, (target - wheel_budget - count(parts[1])) / max(count(parts[0]), 1)))
    bpy.context.view_layer.objects.active = parts[0]
    bpy.ops.object.modifier_apply(modifier=m.name)
    if spec.far_only:
        parts += spec.far_only(name)
    for x in (1, -1):
        for y in (spec.axle, -spec.axle) if spec.axle else (0,):
            r, w, rim = spec.wheel_r[y < 0], spec.wheel_w * .5, spec.rim
            t = lathe([(-w, rim), (-w, r - .02), (-w + .03, r), (w - .03, r), (w, r - .02), (w, rim)], wheel_sides, lambda i: TIRE)
            d = lathe([(w - .03, rim), (w - .05, .12), (w - .02, 0)], wheel_sides, lambda i: spec.disc)
            for o in (t, d):
                solid_normals(o)
            if sum(p.normal.x * p.area for p in d.data.polygons) < 0:
                d.data.flip_normals()
            for o in (t, d):
                o.data.transform(Matrix.Translation((x * spec.wheel_x[y < 0], y, r)) @ (Matrix.Rotation(math.pi, 4, "Z") if x < 0 else Matrix()))
                parts.append(o)
    for o in parts:
        finish(o, 40)
    far = join(name, parts)
    # Decimation may leave duplicate faces. Remove them before baking the
    # per-corner light and material data so the glTF exporter needn't repair it.
    far.data.validate()
    return far


def count(o):
    return sum(len(p.vertices) - 2 for p in o.data.polygons)


def preview(name, folder, shots, length):
    scene = bpy.context.scene
    scene.render.engine = "BLENDER_EEVEE"
    world = bpy.data.worlds.new("w")
    world.use_nodes = True
    nt = world.node_tree
    sky = nt.nodes.new("ShaderNodeTexSky")
    try:
        sky.sun_elevation = math.radians(38)
        sky.sun_rotation = math.radians(-140)
        sky.sun_disc = False
    except AttributeError:
        pass
    nt.links.new(sky.outputs[0], nt.nodes["Background"].inputs[0])
    nt.nodes["Background"].inputs[1].default_value = .25
    scene.world = world
    sun = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN"))
    sun.data.energy = 3.5
    sun.data.angle = .01
    sun.rotation_euler = (math.radians(48), 0, math.radians(140))
    scene.collection.objects.link(sun)
    g = make("floor", [(-30, -30, 0), (30, -30, 0), (30, 30, 0), (-30, 30, 0)], [[0, 1, 2, 3]], CABIN)
    g.data.materials[0] = bpy.data.materials.new("floor")
    g.data.materials[0].use_nodes = True
    fb = next(n for n in g.data.materials[0].node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    fb.inputs["Base Color"].default_value = (.12, .12, .12, 1)
    # Dark buildings around, so the paint has something to mirror.
    for x in (-14, 14):
        for i in range(-2, 3):
            box((x, i * 11, 4), (8, 9.5, 8 + (i % 2) * 3), SEAT, 0)
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
    scene.collection.objects.link(cam)
    scene.camera = cam
    scene.view_settings.view_transform = "AgX"
    views = {"front": ((3.4, 5.0, 1.45), (0, .25, .62), 48), "side": ((6.6, 0, 1.2), (0, 0, .68), 48),
             "back": ((-3.4, -5.0, 1.6), (0, -.25, .66), 48), "nose": ((.9, 5.2, .95), (0, 1.8, .6), 70),
             "top": ((2.6, 2.6, 3.6), (0, 0, .7), 40), "wheel": ((2.8, 2.0, .6), (.8, 1.35, .42), 60),
             "tail": ((-1.4, -5.0, 1.15), (0, -2.0, .72), 70), "cabin": ((2.5, 1.3, 1.55), (0, .1, .95), 50),
             "sign": ((.62, 1.85, 1.66), (0, .2, 1.47), 75), "signback": ((-.75, -1.45, 1.75), (0, .2, 1.45), 70), "wing": ((2.2, 1.5, .95), (.84, .87, .68), 110),
             # From far away, nearly without perspective: for judging proportions.
             "flatside": ((-24, 0, .8), (0, 0, .66), 170), "flatfront": ((0, 24, .8), (0, 0, .66), 300),
             "flatback": ((0, -24, .8), (0, 0, .66), 300)}
    scene.render.resolution_x, scene.render.resolution_y = 1280, 720
    for s in shots:
        pos, look, lens = views[s]
        cam.location = pos
        cam.rotation_euler = (Vector(look) - Vector(pos)).to_track_quat("-Z", "Y").to_euler()
        cam.data.lens, cam.data.clip_start = lens * min(1, 4.2 / length), 18 if s.startswith("flat") else .1
        scene.render.filepath = os.path.join(folder, f"{name}_{s}.png")
        bpy.ops.render.render(write_still=True)


def run(spec, build):
    """Builds the car, renders the wanted pictures and exports the model."""
    bpy.ops.wm.read_homefile(use_empty=True)
    MATS.clear()
    car, pane, wh = build()
    print("TRIS body", count(car), "glass", count(pane), "wheel", count(wh), "total", count(car) + count(pane) + 4 * count(wh))
    print("SIZE", tuple(round(v, 3) for v in car.dimensions))
    if "--preview" in ARGS:
        spots = []
        for x in (1, -1):
            for y in (spec.axle, -spec.axle) if spec.axle else (0,):
                w = wh.copy()
                w.location = (x * spec.wheel_x[y < 0], y, spec.wheel_r[y < 0])
                if x < 0:
                    w.rotation_euler = (0, 0, math.pi)
                bpy.context.scene.collection.objects.link(w)
                spots.append(w)
        wh.hide_render = True
        known = set(bpy.data.objects)
        preview(spec.name, option("--preview"), option("--shots", "front,side,back,nose").split(","), car.dimensions.y)
        for o in spots + [o for o in bpy.data.objects if o not in known]:
            bpy.data.objects.remove(o)
    if OUT != "-":
        far = far_copy(spec, car, pane)
        tiny = far_copy(spec, car, pane, 850, 8, "tiny")
        print("FAR", count(far), "TINY", count(tiny))
        more = spec.extra() if spec.extra else []
        for o in (car, wh, far, tiny, *more):
            shade_open_sky(o, spec.lift, bright=spec.bright, popup=spec.popup)
        for o in (car, pane, wh, far, tiny, *more):
            tag(o)
        bpy.ops.object.select_all(action="DESELECT")
        for o in (car, pane, wh, far, tiny, *more, *(hinge(spec.popup) if spec.popup else [])):
            o.hide_render = False
            o.select_set(True)
        os.makedirs(OUT, exist_ok=True)
        path = os.path.join(OUT, spec.name + ".glb")
        bpy.ops.export_scene.gltf(filepath=path, export_format="GLB", use_selection=True, export_yup=True, export_animations=False,
                                  export_vertex_color="ACTIVE", export_materials="PLACEHOLDER", export_apply=False)
        print("DONE", os.path.getsize(path) // 1024, "KB")

