"""Builds the realistic sedan and exports it as sedan.glb (body, glass and one wheel).

  blender --background --python tools/blender/car.py -- <out dir> [--preview dir] [--shots a,b]

The shape is made from curves in this file, not from any real model. Its size matches the "sedan"
preset in scripts/vehicles/vehicle_factory.gd, so handling and collisions stay the same.
Blender axes: +Y is the front of the car, Z = 0 is the road.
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


# Material ids, read by shaders/car_real.gdshader from UV.x.
PAINT, TRIM, CHROME, HEAD, TAIL, RIM, CABIN, PLATE, TIRE, SEAT, REFLECTOR, INK = range(12)
GLASS = 20

HL, AXLE, WHEEL_R, WHEEL_X, WHEEL_W = 2.3, 1.375, 0.33, 0.79, 0.23
ARCH_R = 0.39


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


# --- The shape -------------------------------------------------------------------------------

TOP_MID = Curve((2.3, .755), (2.15, .80), (1.9, .838), (1.5, .885), (1.0, .945), (.5, .965), (-1.4, 1.0),
                (-1.7, 1.03), (-2.0, 1.05), (-2.24, 1.062), (-2.3, 1.055))
TOP_EDGE = Curve((2.3, .735), (2.1, .765), (1.8, .80), (1.4, .845), (1.0, .872), (.5, .888), (0, .90),
                 (-.8, .925), (-1.4, .955), (-1.9, .975), (-2.3, .965))
BOTTOM = Curve((2.3, .23), (1.9, .185), (1.0, .18), (-1.0, .18), (-1.8, .22), (-2.3, .31))
HALF_W = Curve((2.3, .885), (1.6, .915), (1.0, .915), (0, .92), (-1.4, .92), (-2.3, .865))
# How far the side leans in, by height.
SIDE = Curve((.18, .075), (.24, .038), (.30, .028), (.36, .030), (.46, .022), (.58, .006), (.68, .0), (.76, .002),
             (.785, .008), (.83, .020), (.90, .042), (1.0, .075))
NOSE = Curve((.18, .13), (.25, .055), (.33, .02), (.42, .0), (.52, .002), (.60, .018), (.68, .045), (.74, .085), (.80, .16))
REAR = Curve((.28, .13), (.36, .05), (.46, .008), (.56, .0), (.66, .006), (.70, .035), (.76, .05), (.88, .045),
             (.97, .012), (1.02, .0), (1.06, .02))
ROOF = Curve((1.16, .86), (1.04, .925), (.64, 1.165), (.24, 1.368), (.06, 1.402), (-.3, 1.42), (-.7, 1.402),
             (-.98, 1.35), (-1.36, 1.215), (-1.76, 1.045), (-1.9, .98))
CABIN_W = Curve((1.16, .70), (.8, .752), (.3, .785), (-.5, .785), (-1.1, .745), (-1.7, .665), (-1.9, .63))

FRONT_R, BACK_R = .58, .42


def pnorm(s, t, p):
    n = (s ** p + t ** p) ** (1 / p)
    return (s / n, t / n) if n > 0 else (0.0, 0.0)


def body_point(a, b, c):
    """A point on the unit box (a, b in -1..1, c in 0..1) placed on the car's lower body."""
    s = abs(a)
    front = b >= 0
    r = FRONT_R if front else BACK_R
    y0 = HL - r
    y_lin = abs(b) * HL
    t = max((y_lin - y0) / r, 0.0)
    rho = max(s, t)
    ps, pt = (s, t)
    if t > 0:
        qs, qt = pnorm(s, t, 2.5 if front else 3.0)
        ps, pt = qs * rho, qt * rho
    y_flat = min(y_lin, y0)
    y = y_flat + pt * r
    sgn = 1 if front else -1
    edge, mid, low = TOP_EDGE(sgn * y), TOP_MID(sgn * y), BOTTOM(sgn * y)
    height = edge - low
    # Rounded upper and lower edges.
    up = 1 - .13 / height
    dn = .07 / height
    k = 1.0
    cc = c
    if c > up or (c >= 1.0 and rho > .84):
        r0 = .84
        qr, qc = pnorm(max((rho - r0) / (1 - r0), 0), max((c - up) / (1 - up), 0), 2.2)
        k = (r0 + (1 - r0) * qr) / rho if rho > r0 else 1.0
        cc = up + (1 - up) * qc
    elif c < dn or (c <= 0 and rho > .93):
        r0 = .93
        qr, qc = pnorm(max((rho - r0) / (1 - r0), 0), max((dn - c) / dn, 0), 2.2)
        k = (r0 + (1 - r0) * qr) / rho if rho > r0 else 1.0
        cc = dn - dn * qc
    ps *= k
    y = y_flat + pt * r * k
    y *= sgn
    w = HALF_W(y)
    x = math.copysign(ps * w, a) if a else 0.0
    z = low + cc * (edge - low)
    # Crown of the hood and boot lid, with a soft ridge along each side of the hood.
    top = smooth(.75, 1.0, cc)
    crown = 1 - min(abs(ps), 1.0) ** 2.3
    z += top * (mid - edge) * crown
    if front:
        z += top * .009 * math.exp(-((abs(x) - (.50 + .05 * (1.9 - y))) / .07) ** 2) * smooth(.8, 1.1, y) * (1 - smooth(1.9, 2.2, y))
    side = min(1.0, abs(ps) ** 3)
    lean = SIDE(z)
    # Hollow between the wheels, crease under the door handles, swollen arches.
    mid_y = 1 - smooth(.55, 1.1, abs(y))
    lean += .016 * mid_y * math.exp(-((z - .43) / .085) ** 2)
    for ay in (AXLE, -AXLE):
        d = math.hypot(y - ay, z - WHEEL_R)
        lean -= .015 * math.exp(-((d - ARCH_R) / .13) ** 2) * (1 - smooth(.68, .80, z))
    x -= math.copysign(lean * side, a) if a else 0
    end = min(1.0, max(pt * k, 0)) ** 2
    y -= sgn * end * (NOSE(z) if front else REAR(z))
    return Vector((x, y, z))


def cabin_side(z, y):
    h = max(z - .90, -.06)
    return CABIN_W(y) - .33 * h - .28 * h * abs(h)


def cabin_top(x, y):
    bend = .17 if y > -.3 else -.13
    f = smooth(0, .5, abs(y + .3))
    return ROOF(y + bend * f * x * x) - .11 * x * x


# --- Small mesh toolkit ----------------------------------------------------------------------

MATS = {}


def mat(i):
    if i not in MATS:
        looks = {PAINT: ((.09, .16, .30), .5, .25), TRIM: ((.012, .012, .013), 0, .55), CHROME: ((.7, .7, .7), 1, .12),
                 HEAD: ((.95, .95, 1), 0, .2), TAIL: ((.35, .008, .01), 0, .12), RIM: ((.45, .46, .48), 1, .25),
                 CABIN: ((.02, .02, .022), 0, .8), PLATE: ((.8, .8, .78), 0, .4), TIRE: ((.014, .014, .015), 0, .85),
                 SEAT: ((.05, .045, .04), 0, .7), REFLECTOR: ((.55, .55, .58), 1, .2), INK: ((.02, .03, .12), 0, .5),
                 GLASS: ((.02, .025, .025), 0, .02)}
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
LAMP_FRONT = Frame((.70, 2.06, 0), (1, -.62, 0), (-.62, -1, 0))
LAMP_BACK = Frame((.70, -2.10, 0), (1, .50, 0), (-.50, 1, 0))


def fill(outline, step):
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
    while y < hi[1]:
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


def pocket(skin, frame, outline, depth, material, step=.05, out=.12):
    """A solid that cuts a hollow of the given outline and depth into the skin."""
    v, f, n = fill(outline, step)
    top, bot = [], []
    for p in v:
        h = frame.shoot(skin, p)
        base = h[0] if h else frame.o
        top.append(base - frame.d * out)
        bot.append(base + frame.d * depth)
    m = len(v)
    faces = [list(t) for t in f] + [[i + m for i in reversed(t)] for t in f]
    faces += [[i, (i + 1) % n, (i + 1) % n + m, i + m] for i in range(n)]
    return solid(make("cut", top + bot, faces, material))


def solid(o):
    bm = bmesh.new()
    bm.from_mesh(o.data)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(o.data)
    bm.free()
    return o


def prism(outline, axis, a, b, material):
    """The outline pushed straight through along one axis ("x" or "z")."""
    n = len(outline)
    if axis == "x":
        vs = [(a, p[0], p[1]) for p in outline] + [(b, p[0], p[1]) for p in outline]
    else:
        vs = [(p[0], p[1], a) for p in outline] + [(p[0], p[1], b) for p in outline]
    fs = [list(range(n)), list(range(2 * n - 1, n - 1, -1))] + [[i, i + n, (i + 1) % n + n, (i + 1) % n] for i in range(n)]
    return solid(make("cut", vs, fs, material))


def cut(o, tools):
    for t in tools:
        m = o.modifiers.new("cut", "BOOLEAN")
        m.operation, m.solver, m.object, m.material_mode = "DIFFERENCE", "EXACT", t, "TRANSFER"
        bpy.context.view_layer.objects.active = o
        bpy.ops.object.modifier_apply(modifier=m.name)
    for t in tools:
        bpy.data.objects.remove(t)


def ribbon(skin, frame, line, width, material, offset=.0012, closed=False, step=.03, crown=0.0):
    """A thin strip following a line on the skin: panel gaps, window seals, arch lips."""
    pts = resample(line, step, closed)
    hits = [frame.shoot(skin, p) for p in pts]
    keep = [h for h in hits if h]
    if len(keep) < 2:
        return None
    vs, fs, n = [], [], len(keep)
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
        if (keep[i][0] - keep[j][0]).length > .2:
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


def both(fn):
    """Runs fn for the right side, then the left."""
    return [fn(1), fn(-1)]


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


# --- Body ------------------------------------------------------------------------------------

def lower_body():
    na = 24
    # More rows where the outline turns.
    bs = sorted(set([round(v, 5) for v in np.linspace(-1, -.82, 9)] + [round(v, 5) for v in np.linspace(-.82, .75, 44)]
                    + [round(v, 5) for v in np.linspace(.75, 1, 12)]))
    nb = len(bs) - 1
    av = [math.copysign(abs(t) ** .85, t) for t in np.linspace(-1, 1, na + 1)]
    cv = [0, .06, .12, .20, .30, .41, .52, .62, .70, .77, .83, .88, .94, 1.0]
    nc = len(cv) - 1
    index, verts, faces = {}, [], []

    def v(i, j, k):
        key = (i, j, k)
        if key not in index:
            index[key] = len(verts)
            verts.append(body_point(av[i], bs[j], cv[k]))
        return index[key]

    for j in range(nb):
        for k in range(nc):
            faces.append([v(0, j, k), v(0, j, k + 1), v(0, j + 1, k + 1), v(0, j + 1, k)])
            faces.append([v(na, j, k), v(na, j + 1, k), v(na, j + 1, k + 1), v(na, j, k + 1)])
        for i in range(na):
            faces.append([v(i, j, nc), v(i + 1, j, nc), v(i + 1, j + 1, nc), v(i, j + 1, nc)])
            faces.append([v(i, j, 0), v(i, j + 1, 0), v(i + 1, j + 1, 0), v(i + 1, j, 0)])
    for i in range(na):
        for k in range(nc):
            faces.append([v(i, nb, k), v(i, nb, k + 1), v(i + 1, nb, k + 1), v(i + 1, nb, k)])
            faces.append([v(i, 0, k), v(i + 1, 0, k), v(i + 1, 0, k + 1), v(i, 0, k + 1)])
    return solid(make("body", verts, faces, PAINT))


def greenhouse():
    ys = list(np.linspace(1.14, .30, 14)) + list(np.linspace(.22, -.90, 14)) + list(np.linspace(-.98, -1.88, 13))
    rows = []
    for y in ys:
        z0 = .84
        side, z = [], z0
        # Climb the side until it meets the roof.
        while z < 1.5:
            x = cabin_side(z, y)
            if cabin_top(x, y) <= z:
                break
            z += .002
        zc = max(z, z0 + .001)
        n_side, n_top = 9, 12
        side = [Vector((cabin_side(z0 + (zc - z0) * i / n_side, y), 0, z0 + (zc - z0) * i / n_side)) for i in range(n_side + 1)]
        xc = side[-1].x
        roof = [Vector((xc * (1 - i / n_top), 0, max(cabin_top(xc * (1 - i / n_top), y), z0))) for i in range(n_top + 1)]
        r = min(.085, (zc - z0) * .45)
        # Round the corner between side and roof.
        p1 = side[-1] + (side[-2] - side[-1]).normalized() * r
        p2 = roof[0] + (roof[1] - roof[0]).normalized() * r
        n1 = [Vector((cabin_side(z0 + (p1.z - z0) * i / 5, y), 0, z0 + (p1.z - z0) * i / 5)) for i in range(6)]
        c = side[-1]
        arc = [(1 - t) ** 2 * p1 + 2 * t * (1 - t) * c + t * t * p2 for t in (.25, .5, .75)]
        top = [Vector((p2.x * (1 - i / 7), 0, max(cabin_top(p2.x * (1 - i / 7), y), z0))) for i in range(8)]
        half = n1 + arc + top
        full = half + [Vector((-p.x, 0, p.z)) for p in reversed(half[:-1])]
        rows.append([Vector((p.x, y, p.z)) for p in full])
    m = len(rows[0])
    verts = [p for r in rows for p in r]
    faces = [[j * m + i, j * m + i + 1, (j + 1) * m + i + 1, (j + 1) * m + i] for j in range(len(rows) - 1) for i in range(m - 1)]
    o = make("cabin", verts, faces, PAINT)
    bm = bmesh.new()
    bm.from_mesh(o.data)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4)
    bm.normal_update()
    if sum(f.normal.z for f in bm.faces) < 0:
        bmesh.ops.reverse_faces(bm, faces=bm.faces)
    bm.to_mesh(o.data)
    bm.free()
    return o


def thicken(o, depth):
    o.data.materials.append(mat(CABIN))
    m = o.modifiers.new("t", "SOLIDIFY")
    m.thickness, m.offset, m.material_offset, m.material_offset_rim = depth, -1, 1, 1
    bpy.context.view_layer.objects.active = o
    bpy.ops.object.modifier_apply(modifier=m.name)


WINDOW_F = [(.80, .952, .03), (.70, 1.03, .3), (.26, 1.272, .12), (.0, 1.303, .3), (-.245, 1.312, .02), (-.225, .965, .02)]
WINDOW_R = [(-.325, .967, .02), (-.345, 1.312, .02), (-.62, 1.30, .3), (-.90, 1.235, .3), (-1.21, 1.075, .06), (-1.13, .995, .05)]
SCREEN_F = [(-.665, .845, .06), (-.35, .945, .5), (.35, .945, .5), (.665, .845, .06), (.515, .275, .07), (.25, .318, .3), (-.25, .318, .3), (-.515, .275, .07)]
SCREEN_R = [(-.52, -.985, .07), (-.25, -1.02, .3), (.25, -1.02, .3), (.52, -.985, .07), (.575, -1.50, .07), (.3, -1.60, .4), (-.3, -1.60, .4), (-.575, -1.50, .07)]
DOORS = [
    [(.80, .905), (.845, .74), (.865, .52), (.85, .34), (.80, .285), (-.20, .275), (-.265, .30), (-.285, .955)],
    [(-1.185, .955), (-1.13, .80), (-1.045, .66), (-.955, .52), (-.915, .36), (-.88, .285), (-.33, .275), (-.275, .30)],
]
LAMP_F = [(-.30, .585, .02), (-.275, .655, .03), (-.05, .688, .2), (.20, .735, .2), (.42, .778, .02), (.30, .69, .12), (.10, .625, .2)]
LAMP_B = [(-.32, .84, .02), (-.33, .925, .025), (.02, .945, .2), (.38, .935, .02), (.33, .88, .08), (.05, .80, .15), (-.12, .795, .1)]
GRILLE = [(-.40, .575, .05), (-.46, .655, .03), (-.30, .672, .1), (.30, .672, .1), (.46, .655, .03), (.40, .575, .05), (.27, .50, .06), (-.27, .50, .06)]
INTAKE = [(-.56, .285, .05), (-.62, .40, .05), (-.36, .43, .1), (.36, .43, .1), (.62, .40, .05), (.56, .285, .05), (.40, .262, .1), (-.40, .262, .1)]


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


def build():
    body, cab = lower_body(), greenhouse()
    smooth_body, smooth_cab = body.copy(), cab.copy()
    smooth_body.data, smooth_cab.data = body.data.copy(), cab.data.copy()
    skin_b, skin_c, skin = Skin(body), Skin(cab), Skin(body, cab)
    extra, glass = [], []
    wf, wr = rounded(WINDOW_F, .03), rounded(WINDOW_R, .03)
    sf, sr = rounded(SCREEN_F, .05), rounded(SCREEN_R, .05)

    # Glass first: it lies on the untouched surface, a little below it.
    for outline in (wf, wr):
        for f in (SIDE_R, SIDE_R.mirrored()):
            glass.append(patch("glass", skin_c, f, outline, GLASS, -.006, .08))
            extra.append(ribbon(skin_c, f, outline, .022, TRIM, .001, True, .04, .002))
    for outline in (sf, sr):
        glass.append(patch("glass", skin_c, FROM_TOP, outline, GLASS, -.004, .08))
        extra.append(ribbon(skin_c, FROM_TOP, outline, .028, TRIM, .001, True, .04, .001))
    # Black pillar between the door windows.
    pillar = [(-.235, .962), (-.250, 1.318), (-.340, 1.318), (-.332, .964)]
    for f in (SIDE_R, SIDE_R.mirrored()):
        extra.append(patch("pillar", skin_c, f, pillar, TRIM, .0015, .05))

    # Lamps, grille and intake: hollows with parts inside.
    lf, lb = rounded(LAMP_F, .03), rounded(LAMP_B, .03)
    gr, it = rounded(GRILLE, .04), rounded(INTAKE, .04)
    cuts = []
    for f in (LAMP_FRONT, LAMP_FRONT.mirrored()):
        cuts.append(pocket(skin_b, f, lf, .055, TRIM))
        glass.append(patch("lens", skin_b, f, lf, GLASS, -.001, .05))
        extra.append(ribbon(skin_b, f, lf, .006, TRIM, .0006, True, .03))
        # Two projector lamps and a daytime light strip.
        for u, z, r in ((-.17, .632, .024), (-.075, .648, .024), (.02, .663, .02)):
            h = f.shoot(skin_b, (u, z))
            c = h[0] + f.d * .035
            q = (-f.d).to_track_quat("Z", "Y").to_matrix().to_4x4()
            bm = bmesh.new()
            bmesh.ops.create_uvsphere(bm, u_segments=12, v_segments=8, radius=r)
            bmesh.ops.transform(bm, matrix=Matrix.Translation(c) @ q @ Matrix.Diagonal((1, 1, .55, 1)), verts=bm.verts)
            extra.append(from_bmesh("lamp", bm, HEAD if u < 0 else REFLECTOR))
            ring = [c - f.d * .004 + q.to_3x3() @ Vector((math.cos(a) * r * 1.18, math.sin(a) * r * 1.18, 0)) for a in np.linspace(0, 2 * math.pi, 14, False)]
            extra.append(tube(ring, .0045, REFLECTOR, 5, True))
        strip = [(-.27, .598), (-.10, .612), (.10, .640), (.27, .70), (.36, .752)]
        pts = [f.shoot(skin_b, p) for p in resample(strip, .035, False)]
        extra.append(tube([h[0] + f.d * .012 for h in pts if h], .0055, HEAD, 6))
    cuts.append(pocket(skin_b, FROM_FRONT, gr, .06, TRIM))
    cuts.append(pocket(skin_b, FROM_FRONT, it, .07, TRIM))
    extra += bars(skin_b, FROM_FRONT, lambda z: .27 + (min(z, .655) - .50) * 1.2, (.525, .55, .575, .60, .625, .65), .018, .0065, CHROME)
    extra += bars(skin_b, FROM_FRONT, lambda z: .52 + (min(z, .40) - .285) * .5, (.30, .33, .36, .39), .03, .007, TRIM)
    extra.append(ribbon(skin_b, FROM_FRONT, gr, .014, CHROME, .001, True, .03, .004))
    # Tail lamps: red covers with brighter strips.
    for f in (LAMP_BACK, LAMP_BACK.mirrored()):
        extra.append(patch("tail", skin_b, f, lb, TAIL, .004, .04))
        extra.append(ribbon(skin_b, f, lb, .010, TRIM, .002, True, .03))
        extra.append(ribbon(skin_b, f, [(-.29, .905), (.02, .922), (.33, .915)], .014, REFLECTOR, .006, False, .03, .001))
        extra.append(ribbon(skin_b, f, [(-.27, .853), (-.08, .835), (.06, .835), (.20, .868)], .012, REFLECTOR, .006, False, .03, .001))
    # Bright strip joining the tail lamps, plate recess, lower panel.
    extra.append(ribbon(skin_b, FROM_BACK, [(-.42, .905), (.42, .905)], .016, CHROME, .001, False, .05, .003))
    plate_hole = rounded([(-.30, .70), (-.32, .865), (.32, .865), (.30, .70)], .03)
    cuts.append(pocket(skin_b, FROM_BACK, plate_hole, .025, PAINT))
    under = rounded([(-.62, .355, .03), (-.66, .465, .05), (.66, .465, .05), (.62, .355, .03)], .04)
    cuts.append(pocket(skin_b, FROM_BACK, under, .02, TRIM))
    for x in (-.50, .50):
        h = FROM_BACK.shoot(skin_b, (x, .41))
        extra.append(tube([h[0] + Vector((0, .05, 0)), h[0] + Vector((0, -.018, 0))], .034, CHROME, 14))
        extra.append(tube([h[0] + Vector((0, .02, 0)), h[0] + Vector((0, -.0185, 0))], .028, TRIM, 14))
    # Number plates.
    for f, z, text_y in ((FROM_BACK, .782, 0), (FROM_FRONT, .458, 0)):
        h = f.shoot(skin_b, (0, z))
        back = f is FROM_BACK
        c = h[0] + (Vector((0, .018, 0)) if back else Vector((0, .010, 0)))
        extra.append(box(c, (.44, .012, .115), PLATE, .004, 1))
        extra.append(box(c + Vector((0, .004 if back else -.004, 0)), (.46, .010, .135), TRIM, .004, 1))
        t = bpy.data.curves.new("t", "FONT")
        t.body, t.size, t.align_x, t.align_y, t.resolution_u = "7KR 4127", .095, "CENTER", "CENTER", 1
        to = bpy.data.objects.new("t", t)
        bpy.context.scene.collection.objects.link(to)
        to.rotation_euler = (math.pi / 2, 0, 0 if back else math.pi)
        to.location = c + Vector((0, -.0068 if back else .0068, 0))
        bpy.context.view_layer.update()
        me = bpy.data.meshes.new_from_object(to)
        me.transform(to.matrix_world)
        bpy.data.objects.remove(to)
        me.materials.clear()
        me.materials.append(mat(INK))
        tm = bpy.data.objects.new("plate_text", me)
        bpy.context.scene.collection.objects.link(tm)
        extra.append(tm)

    # Wheel wells and the inside of the car.
    for ay in (AXLE, -AXLE):
        arch = [(ay + math.cos(a) * ARCH_R, WHEEL_R + .012 + math.sin(a) * ARCH_R) for a in np.linspace(0, 2 * math.pi, 40, False)]
        for s in (1, -1):
            cuts.append(prism(arch, "x", s * .56, s * 1.2, TRIM))
        lip = [(ay + math.cos(a) * (ARCH_R + .007), WHEEL_R + .012 + math.sin(a) * (ARCH_R + .007)) for a in np.linspace(math.radians(-22), math.radians(202), 44)]
        for f in (SIDE_R, SIDE_R.mirrored()):
            extra.append(ribbon(skin_b, f, lip, .016, PAINT, .0, False, .05, .005))
    tub = rounded([(-.70, .74, .2), (.70, .74, .2), (.62, -1.44, .2), (-.62, -1.44, .2)], .2)
    cuts.append(prism(tub, "z", .34, 2.0, CABIN))

    # Panel gaps.
    for d in DOORS:
        line = rounded([(*p, .05) for p in d], .05)[6:-6]
        line = [Vector(d[0])] + line + [Vector(d[-1])]
        for f in (SIDE_R, SIDE_R.mirrored()):
            extra.append(ribbon(skin_b, f, line, .0055, TRIM, .0016))
    hood = [(.735, 1.02), (.74, 1.5), (.70, 1.80), (.60, 2.03), (.40, 2.115), (0, 2.145)]
    hood = hood + [(-x, y) for x, y in reversed(hood[:-1])]
    extra.append(ribbon(skin_b, FROM_TOP, smooth_line(hood), .006, TRIM, .0016))
    boot = [(.60, -1.66), (.66, -1.85), (.68, -2.05), (.66, -2.19)]
    for s in (1, -1):
        extra.append(ribbon(skin_b, FROM_TOP, smooth_line([(x * s, y) for x, y in boot]), .0055, TRIM, .0016))
    low = [(-.335, .935), (-.355, .80), (-.345, .695), (-.28, .672), (.28, .672), (.345, .695), (.355, .80), (.335, .935)]
    extra.append(ribbon(skin_b, FROM_BACK, rounded([(*p, .05) for p in low], .05)[6:-6], .0055, TRIM, .0016))
    for f in (SIDE_R, SIDE_R.mirrored()):
        # Bumper joints, fuel flap, sill strip, side repeater line.
        extra.append(ribbon(skin_b, f, [(1.80, .56), (1.86, .62), (1.90, .665)], .005, TRIM, .0016))
        extra.append(ribbon(skin_b, f, [(-1.80, .58), (-1.88, .70), (-1.92, .80)], .005, TRIM, .0016))
        extra.append(ribbon(skin_b, f, [(.90, .225), (-.90, .225)], .05, TRIM, .002, False, .06, .003))
    flap = [(-1.50 + .075 * math.cos(a), .845 + .062 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 28, False)]
    extra.append(ribbon(skin_b, SIDE_R, flap, .004, TRIM, .0016, True, .03))
    # Bright line under the windows.
    sill = [(.86, .945), (.3, .950), (-.4, .957), (-1.12, .980)]
    for f in (SIDE_R, SIDE_R.mirrored()):
        extra.append(ribbon(skin_c, f, smooth_line(sill), .013, CHROME, .002, False, .05, .003))

    # Door handles.
    for s in (1, -1):
        f = SIDE_R if s > 0 else SIDE_R.mirrored()
        for hy, hz in ((-.10, .835), (-.98, .862)):
            h = f.shoot(skin_b, (hy, hz))
            extra.append(box(h[0] + Vector((s * .012, 0, 0)), (.022, .19, .026), PAINT, .009, 2, (0, 0, 0)))
            h2 = f.shoot(skin_b, (hy, hz - .002))
            extra.append(ribbon(skin_b, f, [(hy - .055, hz), (hy + .055, hz)], .042, TRIM, .001, False, .03))
    # Mirrors.
    for s in (1, -1):
        bm = bmesh.new()
        bmesh.ops.create_uvsphere(bm, u_segments=16, v_segments=10, radius=1)
        for v in bm.verts:
            c = v.co
            c.x, c.y, c.z = (math.copysign(abs(c.x) ** .75, c.x), max(c.y, -.12) if c.y < 0 else c.y, math.copysign(abs(c.z) ** .75, c.z))
        bmesh.ops.transform(bm, matrix=Matrix.Translation((s * .945, .70, 1.005)) @ Matrix.Rotation(s * -.12, 4, "Z") @ Matrix.Diagonal((.112, .085, .068, 1)), verts=bm.verts)
        extra.append(from_bmesh("mirror", bm, PAINT))
        extra.append(box((s * .945, .688, 1.005), (.185, .006, .105), REFLECTOR, .002, 1, (0, 0, s * -.12)))
        extra.append(box((s * .815, .715, .965), (.12, .05, .025), TRIM, .008, 1, (0, s * -.25, 0)))
    # Wipers, cowl, shark-fin aerial.
    cowl = rounded([(-.70, .87, .05), (-.36, .975, .4), (.36, .975, .4), (.70, .87, .05), (.68, .80, .05), (-.68, .80, .05)], .05)
    extra.append(patch("cowl", skin_b, FROM_TOP, cowl, TRIM, .004, .07))
    for x0, x1, y1 in ((-.52, .10, .835), (.08, .60, .79)):
        a = FROM_TOP.shoot(skin_c, (x0, .915 - .17 * x0 * x0))
        b = FROM_TOP.shoot(skin_c, (x1, y1))
        if a and b:
            mid = [FROM_TOP.shoot(skin_c, (x0 + (x1 - x0) * t, (.915 - .17 * x0 * x0) * (1 - t) + y1 * t)) for t in np.linspace(0, 1, 7)]
            extra.append(tube([h[0] + h[1] * .012 for h in mid if h], .006, TRIM, 5))
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=12, v_segments=8, radius=1)
    for v in bm.verts:
        v.co = Vector((v.co.x * .019, v.co.y * .072 - max(v.co.z, 0) * .035, v.co.z * .042))
    bmesh.ops.transform(bm, matrix=Matrix.Translation((0, -.80, 1.392)), verts=bm.verts)
    extra.append(from_bmesh("fin", bm, PAINT))

    cut(body, cuts)
    thicken(cab, .03)
    cabin_cuts = [prism(o, "x", -1.3, 1.3, TRIM) for o in (wf, wr)] + [prism(o, "z", .5, 2.0, TRIM) for o in (sf, sr)]
    cut(cab, cabin_cuts)
    trim_hidden(body)
    keep_reflections(body, smooth_body)
    keep_reflections(cab, smooth_cab)
    for o in (smooth_body, smooth_cab):
        bpy.data.objects.remove(o)
    extra += interior()
    for o in extra:
        if o:
            finish(o)
    print("PARTS", count(body), count(cab), sorted(((count(o), o.name) for o in extra if o), reverse=True)[:14])
    car = join("body", [body, cab] + extra)
    pane = join("glass", glass)
    for p in pane.data.polygons:
        p.use_smooth = True
    return car, pane, wheel()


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


def trim_hidden(o):
    """Darkens what sits under the windscreens and thins out the flat underside."""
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
        elif f.normal.z > .5 and c.z > .8 and -1.85 < c.y < 1.0 and c.z < cabin_top(c.x, c.y) - .012 and abs(c.x) < cabin_side(c.z, c.y) - .02:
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


def keep_reflections(o, source):
    """Cutting holes disturbs the shading around them: takes the normals back from the uncut shape."""
    finish(o, 35)
    src = source.data
    for p in src.polygons:
        p.use_smooth = True
    bm = bmesh.new()
    bm.from_mesh(src)
    bmesh.ops.triangulate(bm, faces=bm.faces)
    bm.normal_update()
    bm.verts.ensure_lookup_table()
    bm.faces.ensure_lookup_table()
    tree = BVHTree.FromBMesh(bm)
    from mathutils.interpolate import poly_3d_calc
    me = o.data
    paint = [i for i, m in enumerate(me.materials) if m.name == "m0"]
    normals = [Vector(n.vector) for n in me.corner_normals]
    for p in me.polygons:
        if p.material_index not in paint:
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


def interior():
    out = []
    dash = box((0, .60, .80), (1.36, .44, .30), CABIN, .06, 2)
    out.append(dash)
    out.append(box((-.36, .42, .935), (.34, .16, .07), CABIN, .025, 2))
    out.append(box((0, .39, .88), (.24, .03, .14), INK, .008, 1, (.25, 0, 0)))
    out.append(box((0, -.02, .48), (.20, .95, .20), CABIN, .03, 2))
    for x in (-.37, .37):
        out.append(box((x, -.02, .50), (.50, .52, .17), SEAT, .05, 2, (.10, 0, 0)))
        out.append(box((x, -.33, .82), (.48, .15, .62), SEAT, .05, 2, (.24, 0, 0), (.84, .8)))
        out.append(box((x, -.435, 1.175), (.25, .09, .16), SEAT, .03, 2, (.16, 0, 0)))
    out.append(box((0, -.86, .50), (1.24, .46, .20), SEAT, .05, 2, (.08, 0, 0)))
    out.append(box((0, -1.12, .78), (1.20, .15, .50), SEAT, .05, 2, (.36, 0, 0)))
    for x in (-.36, .36):
        out.append(box((x, -1.24, 1.055), (.24, .07, .11), SEAT, .03, 2, (.2, 0, 0)))
    out.append(box((0, -1.42, .975), (1.2, .40, .03), CABIN, 0))
    # Steering wheel, on the left (the car faces +Y, so its left is -X).
    m = Matrix.Translation((-.36, .27, .895)) @ Matrix.Rotation(math.radians(-66), 4, "X")
    ring = [m @ Vector((math.cos(a) * .18, math.sin(a) * .18, 0)) for a in np.linspace(0, 2 * math.pi, 24, False)]
    out.append(tube(ring, .015, TRIM, 7, True))
    out.append(tube([m @ Vector((-.17, 0, 0)), m @ Vector((.17, 0, 0))], .016, TRIM, 6))
    out.append(tube([m @ Vector((0, 0, .015)), m @ Vector((0, 0, -.20))], .045, CABIN, 10))
    out.append(box((0, .20, 1.31), (.20, .025, .055), TRIM, .01, 1))
    return out


# --- Wheel (centred on its axle; +X is the outer side) ----------------------------------------

def wheel():
    w, r = WHEEL_W * .5, WHEEL_R
    rim = .235
    tire = [(-w + .025, rim - .004), (-w + .004, rim + .02), (-w, r - .045), (-w + .012, r - .016), (-w + .035, r - .002),
            (-.058, r), (-.056, r - .009), (-.046, r - .009), (-.044, r), (-.006, r), (-.004, r - .009), (.004, r - .009),
            (.006, r), (.044, r), (.046, r - .009), (.056, r - .009), (.058, r),
            (w - .035, r - .002), (w - .012, r - .016), (w, r - .045), (w - .004, rim + .02), (w - .025, rim - .004)]
    parts = [lathe(tire, 36, lambda i: TIRE)]
    barrel = [(w - .025, rim - .006), (w - .016, rim), (w - .012, rim - .008), (w - .030, rim - .018), (w - .055, rim - .024),
              (-w + .05, rim - .034), (-w + .025, rim - .004)]
    parts.append(lathe(barrel, 36, lambda i: RIM))
    parts.append(lathe([(-.028, .02), (-.028, .165), (-.016, .165), (-.016, .02)], 20, lambda i: REFLECTOR))
    parts.append(lathe([(-.08, .0), (-.08, rim - .035)], 16, lambda i: TRIM))
    parts.append(box((-.015, .0, .128), (.075, .13, .075), TRIM, .012, 1, (.9, 0, 0)))
    hub = [(.02, .062), (.058, .060), (.070, .046), (.073, .030), (.076, .028), (.078, .0)]
    parts.append(lathe(hub, 16, lambda i: RIM if i < 3 else TRIM))
    for k in range(5):
        a = 2 * math.pi * k / 5
        for d in (-1, 1):
            # Twin spokes, wide at the hub, slim and curved towards the edge.
            rows = []
            for t in np.linspace(0, 1, 5):
                rad = .048 + (rim - .020 - .048) * t
                ang = a + d * (.30 - .10 * t) * (1 - .35 * t)
                half = .0150 - .0035 * t
                front = .070 + .022 * math.sin(t * math.pi * .55) - .004 * t
                c = Vector((0, math.cos(ang) * rad, math.sin(ang) * rad))
                side = Vector((0, -math.sin(ang), math.cos(ang)))
                rows.append([c + side * half + Vector((front - .010, 0, 0)), c + side * half * .55 + Vector((front, 0, 0)),
                             c - side * half * .55 + Vector((front, 0, 0)), c - side * half + Vector((front - .010, 0, 0)),
                             c - side * half * .9 + Vector((front - .042, 0, 0)), c + side * half * .9 + Vector((front - .042, 0, 0))])
            n = 6
            vs = [p for row in rows for p in row]
            fs = [[i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j] for i in range(len(rows) - 1) for j in range(n)]
            parts.append(solid(make("spoke", vs, fs + [list(range(n)), list(range(4 * n + n - 1, 4 * n - 1, -1))], RIM)))
        parts.append(tube([(.055, math.cos(a + .63) * .036, math.sin(a + .63) * .036), (.076, math.cos(a + .63) * .036, math.sin(a + .63) * .036)], .007, CHROME, 6))
    for o in parts:
        solid_normals(o)
        finish(o, 40)
    return join("wheel", parts)


def solid_normals(o):
    bm = bmesh.new()
    bm.from_mesh(o.data)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(o.data)
    bm.free()


# --- Finishing -------------------------------------------------------------------------------

def shade_open_sky(o, rays=48):
    """Stores how much sky each corner sees (0..1) in the vertex colour: soft contact shadows for free."""
    bm = bmesh.new()
    bm.from_mesh(o.data)
    floor = [bm.verts.new(p) for p in ((-3, -4, 0), (3, -4, 0), (3, 4, 0), (-3, 4, 0))]
    bm.faces.new(floor)
    bmesh.ops.triangulate(bm, faces=bm.faces)
    tree = BVHTree.FromBMesh(bm)
    bm.free()
    rng = np.random.default_rng(7)
    d = rng.normal(size=(rays, 3))
    d /= np.linalg.norm(d, axis=1)[:, None]
    dirs = [Vector(v) for v in d]
    me = o.data
    cache = {}
    vals = np.ones((len(me.loops), 4), np.float32)
    nor = me.corner_normals
    for p in me.polygons:
        for li in p.loop_indices:
            vi = me.loops[li].vertex_index
            n = Vector(nor[li].vector)
            key = (vi, round(n.x, 1), round(n.y, 1), round(n.z, 1))
            if key not in cache:
                start = me.vertices[vi].co + n * .006
                got = tot = 0.0
                for q in dirs:
                    c = q.dot(n)
                    q2 = q if c > 0 else -q
                    c = abs(c)
                    tot += c
                    if tree.ray_cast(start, q2, 1.2)[0] is None:
                        got += c
                cache[key] = got / tot
            vals[li, :3] = cache[key]
    att = me.color_attributes.new("sky", "BYTE_COLOR", "CORNER")
    att.data.foreach_set("color_srgb", vals.ravel())
    me.color_attributes.active_color = att


def tag(o):
    """Writes the material id into UV.x and leaves one material on the mesh."""
    me = o.data
    ids = [int(m.name.split(".")[0][1:]) for m in me.materials]
    for uv in list(me.uv_layers):
        me.uv_layers.remove(uv)
    layer = me.uv_layers.new(name="UVMap")
    for p in me.polygons:
        for li in p.loop_indices:
            # glTF flips V, and only U carries information here.
            layer.data[li].uv = (float(ids[p.material_index]), 1.0)
    one = bpy.data.materials.get("car") or bpy.data.materials.new("car")
    me.materials.clear()
    me.materials.append(one)
    for p in me.polygons:
        p.material_index = 0


def far_copy(car, pane, wh, target=4200):
    """The whole car in one light mesh, for traffic in the distance."""
    parts = []
    for o in (car, pane):
        c = o.copy()
        c.data = o.data.copy()
        bpy.context.scene.collection.objects.link(c)
        parts.append(c)
    # Small parts vanish at a distance: drop loose pieces under 12 cm.
    bm = bmesh.new()
    bm.from_mesh(parts[0].data)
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
        size = max(max(q.co[i] for q in piece) - min(q.co[i] for q in piece) for i in range(3))
        inside = all(abs(q.co.x) < .72 and -1.6 < q.co.y < .9 and q.co.z < 1.3 for q in piece)
        if size < .12 or inside or len(piece) < 60 and size < .5:
            gone += piece
    bmesh.ops.delete(bm, geom=gone, context="VERTS")
    bm.to_mesh(parts[0].data)
    bm.free()
    parts[0].data.normals_split_custom_set([(0, 0, 0)] * len(parts[0].data.loops))
    m = parts[0].modifiers.new("d", "DECIMATE")
    m.ratio = min(1.0, (target - 4 * 260 - count(pane)) / count(parts[0]))
    bpy.context.view_layer.objects.active = parts[0]
    bpy.ops.object.modifier_apply(modifier=m.name)
    for x in (1, -1):
        for y in (AXLE, -AXLE):
            r, w, rim = WHEEL_R, WHEEL_W * .5, .23
            t = lathe([(-w, rim), (-w, r - .02), (-w + .03, r), (w - .03, r), (w, r - .02), (w, rim)], 14, lambda i: TIRE)
            d = lathe([(w - .03, rim), (w - .05, .12), (w - .02, 0)], 14, lambda i: RIM)
            for o in (t, d):
                solid_normals(o)
                o.data.transform(Matrix.Translation((x * WHEEL_X, y, WHEEL_R)) @ (Matrix.Rotation(math.pi, 4, "Z") if x < 0 else Matrix()))
                parts.append(o)
    for o in parts:
        finish(o, 40)
    return join("far", parts)


def count(o):
    return sum(len(p.vertices) - 2 for p in o.data.polygons)


def preview(folder, shots):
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
             "tail": ((-1.4, -5.0, 1.15), (0, -2.0, .72), 70), "cabin": ((2.5, 1.3, 1.55), (0, .1, .95), 50)}
    scene.render.resolution_x, scene.render.resolution_y = 1280, 720
    for s in shots:
        pos, look, lens = views[s]
        cam.location = pos
        cam.rotation_euler = (Vector(look) - Vector(pos)).to_track_quat("-Z", "Y").to_euler()
        cam.data.lens = lens
        scene.render.filepath = os.path.join(folder, f"car_{s}.png")
        bpy.ops.render.render(write_still=True)


def main():
    bpy.ops.wm.read_homefile(use_empty=True)
    MATS.clear()
    car, pane, wh = build()
    print("TRIS body", count(car), "glass", count(pane), "wheel", count(wh), "total", count(car) + count(pane) + 4 * count(wh))
    print("SIZE", tuple(round(v, 3) for v in car.dimensions))
    if "--preview" in ARGS:
        spots = []
        for x in (1, -1):
            for y in (AXLE, -AXLE):
                w = wh.copy()
                w.location = (x * WHEEL_X, y, WHEEL_R)
                if x < 0:
                    w.rotation_euler = (0, 0, math.pi)
                bpy.context.scene.collection.objects.link(w)
                spots.append(w)
        wh.hide_render = True
        known = set(bpy.data.objects)
        preview(option("--preview"), option("--shots", "front,side,back,nose").split(","))
        for o in spots + [o for o in bpy.data.objects if o not in known]:
            bpy.data.objects.remove(o)
    if OUT != "-":
        far = far_copy(car, pane, wh)
        print("FAR", count(far))
        for o in (car, wh, far):
            shade_open_sky(o)
        for o in (car, pane, wh, far):
            tag(o)
        bpy.ops.object.select_all(action="DESELECT")
        for o in (car, pane, wh, far):
            o.hide_render = False
            o.select_set(True)
        os.makedirs(OUT, exist_ok=True)
        path = os.path.join(OUT, "sedan.glb")
        bpy.ops.export_scene.gltf(filepath=path, export_format="GLB", use_selection=True, export_yup=True, export_animations=False,
                                  export_vertex_color="ACTIVE", export_materials="PLACEHOLDER", export_apply=False)
        print("DONE", os.path.getsize(path) // 1024, "KB")


if __name__ == "__main__":
    main()
