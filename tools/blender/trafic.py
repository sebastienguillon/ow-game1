"""Renault Trafic T1000 of the first series, the short panel van with the petrol engine, as sold in 1982 to 1986. Run as in carkit.py.

Measured in ten photos of seven vans at once. What makes the shape: one slope from the grille over the bonnet and the screen up to the roof,
flat walls with creases that run right around the van (a thin ledge, a shallow channel, a step above the sill), a pressed field in each
upper wall, a roof with a thin gutter and soft shoulders, and lamps that lie in one dark band with the grille.
The skin is built from outlines seen from above, one for each height, so that every crease is a true line all around.
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import badges
from classic_wheels import mesh
from family import *

AXLE, TRACK, RADIUS = 1.400, (.780, .760), .315
SEAT_AT = (.470, .930, .925)
PLATE_TEXT = "412 ERN 75"
SOS = False      # the breakdown van of SOS Dépannage (trafic_sos.py)

# --- The skin --------------------------------------------------------------------------------

# Half width along the van at the height of the channel, where it is widest.
PLAN = Curve((-2.13, .8915), (-2.07, .8990), (-1.85, .9230), (-1.30, .9385), (-.70, .9490), (-.20, .9550), (.36, .9570), (1.00, .9540), (1.47, .9435), (1.75, .9300), (1.99, .9020), (2.13, .8750))
# Towards the nose the wall above the belt leans in more.
PINCH = Curve((-.2, 0), (.40, 0), (1.00, .012), (1.50, .014), (1.70, .026), (1.90, .034))
# The section of the wall: height, how far inside PLAN, and how much of that the tail and the nose show too (the creases only).
STEP, LEDGE, GROOVE = .0125, .0052, .0052
SIDE = [(.3450, .062, .050), (.3520, .036, .026), (.3640, .0245, .016), (.3900, .0185, .011), (.4370, .0120, .007), (.5000, .0050, .003), (.5480, .0008, .000), (.5650, .0000, .000), (.5715, .0012, .001),
        (.5890, .0118, STEP - .0008), (.5960, .0130, STEP), (.6500, .0098, STEP - .002), (.7200, .0068, .006), (.8000, .0042, .003), (.8600, .0026, .001), (.8900, .0020, 0), (.8955, .0072, GROOVE), (.9000, .0076, GROOVE),
        (.9240, .0072, GROOVE), (.9285, .0066, GROOVE), (.9325, .0010, 0), (.9700, .0000, 0), (1.0200, .0010, 0), (1.0600, .0022, 0), (1.0800, .0030, 0), (1.0825, .0082, LEDGE), (1.1200, .0105, LEDGE), (1.1700, .0136, LEDGE),
        (1.2200, .0176, LEDGE), (1.2600, .0208, LEDGE), (1.2950, .0255, LEDGE), (1.3330, .0325, LEDGE), (1.3900, .0410, LEDGE), (1.4500, .0510, LEDGE), (1.5200, .0620, LEDGE), (1.6000, .0745, LEDGE), (1.6700, .0855, LEDGE),
        (1.7500, .0985, LEDGE), (1.8000, .1070, LEDGE), (1.8500, .1160, LEDGE), (1.8900, .1240, LEDGE), (1.9180, .1310, LEDGE)]
WALL = [(z, d) for z, d, _ in SIDE]
CREASE = [(z, d) for z, _, d in SIDE]
# The bonnet is crowned, and between it and the foot of the screen lies a shelf, almost level: a hand wide in the middle, two fingers at the sides.
# The middle of the nose, bonnet and screen, and of the tail, over the height; and how far their sides lie behind, times the square of the distance from the middle.
NOSE = Curve((.345, 2.030), (.40, 2.050), (.50, 2.082), (.60, 2.098), (.70, 2.105), (.83, 2.112), (.9125, 2.1065), (.93, 2.104), (.95, 2.100), (.97, 2.094), (1.00, 2.080), (1.05, 2.052), (1.092, 2.022), (1.14, 1.984), (1.19, 1.946), (1.225, 1.915), (1.243, 1.885), (1.2495, 1.830), (1.256, 1.766),
             (1.295, 1.7365), (1.333, 1.7020), (1.40, 1.6360), (1.50, 1.5390), (1.60, 1.4390), (1.70, 1.3375), (1.80, 1.2380), (1.90, 1.1400), (1.96, 1.0830), (2.0, 1.040))
BOW = Curve((.345, .10), (.60, .087), (.83, .088), (.93, .086), (.97, .085), (1.00, .090), (1.05, .114), (1.092, .131), (1.14, .144), (1.19, .159), (1.225, .163), (1.243, .146), (1.2495, .084), (1.256, .010), (1.333, .050), (1.50, .066), (1.70, .085), (1.92, .110), (2.0, .115))
TAIL_AT = Curve((.345, -2.088), (.357, -2.090), (.576, -2.102), (.75, -2.110), (.922, -2.1135), (1.075, -2.1115), (1.20, -2.1020), (1.306, -2.0900), (1.45, -2.0720), (1.60, -2.0510), (1.75, -2.0270), (1.856, -2.0090), (1.95, -1.9905), (2.0, -1.980))
TAIL_BOW = .030


def between_rows(rows, z):
    return float(np.interp(z, [r[0] for r in rows], [r[1] for r in rows]))


def wall(y, z):
    """Half width. The ledge fades out ahead of the door: the wing hasn't got it."""
    d = between_rows(WALL, z)
    if z > 1.081:
        d -= .0052 * smooth(1.480, 1.500, y) * (1 - smooth(1.10, 1.24, z))
    return PLAN(y) - d - PINCH(y) * smooth(1.02, 1.30, z)


def ahead(x, z):
    c = between_rows(CREASE, z) if z < 1.0 else 0
    return NOSE(z) - BOW(z) * x * x - c


def behind_(x, z):
    return TAIL_AT(z) + TAIL_BOW * x * x + between_rows(CREASE, z)


def corners(z):
    """How far the rounding of the corners reaches along the side and across: at the nose, at the tail."""
    up = smooth(1.24, 1.36, z)
    top_ = smooth(1.86, 1.97, z)
    a, b = .105 + (.058 - .105) * up + .040 * top_, .078 + (.034 - .078) * up + .040 * top_
    return (a, b), (.095 + .015 * smooth(1.1, 1.8, z), .072 + .016 * smooth(1.1, 1.8, z))


FRONT_X = [0, .12, .25, .38, .50, .62, .74, .87, 1]
TAIL_X = [1, .84, .66, .5, .34, .17, 0]
ARC = [.12, .26, .42, .58, .74, .88]
FLANK = [.80, .50, .30, .10, -.12, -.34, -.56, -.78, -1.00, -1.22, -1.44, -1.64, -1.80]


def outline(z, level=None):
    """The right half of the van seen from above at one height, from the middle of the nose to the middle of the tail."""
    (af, bf), (at_, bt) = corners(z)
    xs, xt, arc, flank, n = FRONT_X, TAIL_X, ARC, FLANK, 5
    if level:
        xs, xt, arc, flank, n = ([0, .55, 1], [1, .5, 0], [.5], [.80, -.4, -1.70], 2) if level == "far" else ([0, 1], [1, 0], [], [.40], 1)
    y = ahead(.85, z)
    for _ in range(12):
        x = wall(y - .02, z)
        y = ahead(x, z)
    tip = Vector((wall(y, z), y))
    p0, p2 = Vector((x - bf, ahead(x - bf, z))), Vector((wall(y - af, z), y - af))
    out = [Vector((p0.x * u, ahead(p0.x * u, z))) for u in xs]
    out += [(1 - t) ** 2 * p0 + 2 * t * (1 - t) * tip + t * t * p2 for t in arc]
    out += [Vector((wall(v, z), v)) for v in np.linspace(p2.y, flank[0], n + 1)] + [Vector((wall(v, z), v)) for v in flank[1:]]
    y = -2.0
    for _ in range(12):
        x = wall(y, z)
        y = behind_(x, z)
    tip = Vector((x, y))
    q0, q2 = Vector((wall(y + at_, z), y + at_)), Vector((x - bt, behind_(x - bt, z)))
    out += [q0] + [(1 - t) ** 2 * q0 + 2 * t * (1 - t) * tip + t * t * q2 for t in arc]
    out += [Vector((q2.x * u, behind_(q2.x * u, z))) for u in xt]
    return out


def gutter(p):
    """Height of the roof's edge above a point of the outline."""
    x, y = p
    side = float(np.interp(y, [-1.96, -1.88, -1.39, -.88, -.31, .27, .97, 1.08], [1.952, 1.934, 1.932, 1.937, 1.945, 1.954, 1.955, 1.957]))
    if y < -1.88:
        side += (1.974 - .060 * min(abs(x), .80) ** 2 - side) * smooth(-1.88, -1.95, y)
    if y > .97:
        side += .014 * (1 - min(abs(x) / .75, 1) ** 2)
    return side


def lipped(p):
    """How much gutter there is: none over the screen."""
    return 1 - smooth(.95, 1.02, p[1])


RIB_X = [(-.625, -.465), (-.350, -.190), (-.080, .080), (.190, .350), (.465, .625)]
RIB_Y = (-1.735, .780)
RIB_H = .0085
CREST = Curve((-2.02, 1.986), (-1.96, 1.999), (-1.90, 2.0040), (-1.77, 2.0075), (-1.27, 2.0105), (-.90, 2.0125), (-.32, 2.0150), (.27, 2.0150), (.62, 2.0090), (.85, 1.9950), (1.02, 1.9780), (1.10, 1.9700))


def roof(x, y):
    return CREST(y) + .021 * (1 - (x / .72) ** 2)


def shoulder(p):
    """The roof's edge: rows from the gutter inwards, (distance, share of the rise). Over the sides it is round, over the screen a soft bend."""
    front, back = smooth(.90, 1.08, p[1]), smooth(-1.80, -1.97, p[1])
    reach = .115 + .150 * front - .020 * back
    out = []
    for t in (0, .035, .10, .21, .36, .55, .77, 1):
        round_ = math.sqrt(1 - (1 - t) ** 2)
        out.append((t * reach, round_ + (1 - (1 - t) ** 2.6 - round_) * front))
    return out


def hull(level=None):
    """The closed body before anything is cut out of it."""
    if level:
        rows = [.350, .437, .5650, .5890, .92, 1.0, 1.10, 1.236, 1.256, 1.333, 1.60, 1.80] if level == "far" else [.350, .5650, .92, 1.0, 1.240, 1.256, 1.333, 1.80]
    else:
        rows = [z for z, *_ in SIDE if z != 1.26] + [.6280, .950, .985, 1.05, 1.145, 1.195, 1.2350, 1.2433, 1.2475, 1.2512, 1.256]
        rows = sorted(rows)
    loops = []

    def loop(points):
        loops.append([Vector(p) for p in points] + [Vector((-p[0], p[1], p[2])) for p in points[-2:0:-1]])

    top_ = outline(1.94, level)
    edge = [gutter(p) for p in top_]
    for z in rows:
        if z <= 1.80:
            loop([(p.x, p.y, z) for p in outline(z, level)])
        else:
            pts = []
            for i, e in enumerate(edge):
                h = 1.80 + (z - 1.80) * (e - .008 - 1.80) / (1.940 - 1.80)
                p = outline(h, level)[i]
                pts.append((p.x, p.y, h))
            loop(pts)

    def out(i, d, dz):
        """A point of the gutter, d outside the wall."""
        p = outline(edge[i] + dz, level)
        a, b, c = p[max(i - 1, 0)], p[i], p[min(i + 1, len(p) - 1)]
        t = (c - a).normalized()
        n = Vector((t.y, -t.x))
        n = n if n.dot(b) > 0 else -n
        if i in (0, len(p) - 1):
            n = Vector((0, 1 if i == 0 else -1))
        square = 1 + .9 * abs(2 * n.x * n.y) * (b.y < -1.8)   # at the tail its corners are squarer than the body's
        q = b + n * d * square * lipped(b)
        return (q.x, q.y, edge[i] + dz)

    m = len(edge)
    if not level:
        for d, dz in ((0, -.0065), (.0145, -.0055), (.0165, -.0030), (.0165, .0030), (.0130, .0050)):
            loop([out(i, d, dz) for i in range(m)])
    rim = [Vector(out(i, .0130 if not level else .004, .0050)) for i in range(m)]
    spine = lambda p: Vector((0, min(max(p.y, -1.45), .55)))
    ts = range(1, 8) if not level else (3, 7) if level == "far" else (7,)
    if level:
        loop(rim)
    for t in ts:
        pts = []
        for p in rim:
            d, k = shoulder(p)[t]
            q = Vector((p.x, p.y))
            to = spine(p) - q
            q = q + to.normalized() * d
            pts.append((q.x, q.y, p.z + (roof(q.x, q.y) - p.z) * k))
        loop(pts)
    verts = [p for l in loops for p in l]
    n = len(loops[0])
    faces = [[j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i] for j in range(len(loops) - 1) for i in range(n)]
    faces.append(list(range(n))[::-1])
    faces += lid(verts, (len(loops) - 1) * n, n, level)
    o = make("shell", verts, faces, PAINT)
    bm = bmesh.new()
    bm.from_mesh(o.data)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=2e-4)
    bmesh.ops.dissolve_degenerate(bm, edges=bm.edges, dist=2e-4)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(o.data)
    bm.free()
    return o


def lid(verts, first, n, level):
    """The top of the roof inside its shoulders, with five wide raised ribs."""
    ring = [verts[first + i] for i in range(n)]
    pts, edges, heights = [Vector((p.x, p.y)) for p in ring], [(i, (i + 1) % n) for i in range(n)], [p.z for p in ring]
    if not level:
        lo, hi = RIB_Y
        stations = np.linspace(lo + .10, hi - .10, 9)
        for a, b in RIB_X:
            for d, h in ((0, 0), (.0125, RIB_H)):
                loop = [(a + d, y) for y in stations] + [(a + d + .022, hi - d * 2), (b - d - .022, hi - d * 2)] + [(b - d, y) for y in stations[::-1]] + [(b - d - .022, lo + d * 2), (a + d + .022, lo + d * 2)]
                k = len(pts)
                pts += [Vector(p) for p in loop]
                edges += [(k + i, k + (i + 1) % len(loop)) for i in range(len(loop))]
                heights += [roof(*p) + h for p in loop]
        for x in (0, .11, .27, .41, .55, .66):
            for y in (.88, *stations, -1.80):
                for s in (SIDES if x else (1,)):
                    p = Vector((s * x, y))
                    if min((p - q).length for q in pts) > .035:
                        pts.append(p)
                        heights.append(roof(*p) + (RIB_H if lo + .03 < y < hi - .03 and any(a + .0125 < p.x < b - .0125 for a, b in RIB_X) else 0))
    vs, _, fs, orig, *_ = delaunay_2d_cdt(pts, edges, [], 1, 1e-6)
    ids = []
    for i, p in enumerate(vs):
        o = orig[i][0]
        if o < n:
            ids.append(first + o)
        else:
            ids.append(len(verts))
            verts.append(Vector((p.x, p.y, heights[o])))
    return [[ids[i] for i in f] for f in fs]


def reflect(o, source, angle=17):
    """Gives a body its even reflections back after the cuts, as `keep_reflections`, but keeps the creases: a point takes its normal from the faces
    of the uncut skin that belong to the same side of an edge."""
    finish(o, 35)
    bm = bmesh.new()
    bm.from_mesh(source.data)
    bmesh.ops.triangulate(bm, faces=bm.faces)
    bm.normal_update()
    bm.faces.ensure_lookup_table()
    limit = math.cos(math.radians(angle))
    own = [{v: sum((g.normal * g.calc_area() for g in v.link_faces if g.normal.dot(f.normal) > limit), Vector()).normalized() for v in f.verts} for f in bm.faces]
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
            near = co.lerp(p.center, min(.25, .0012 / max((p.center - co).length, 1e-6)))
            best = None
            for loc, _, fi, dist in tree.find_nearest_range(near, .0025):
                k = bm.faces[fi].normal.dot(p.normal) - dist * 60
                if best is None or k > best[0]:
                    best = k, loc, fi
            if best is None or bm.faces[best[2]].normal.dot(p.normal) < .92:
                continue
            vs = bm.faces[best[2]].verts
            w = poly_3d_calc([v.co for v in vs], best[1])
            n = sum((own[best[2]][v] * k for v, k in zip(vs, w)), Vector())
            if n.length > .1:
                normals[li] = n.normalized()
    bm.free()
    me.normals_split_custom_set([tuple(n) for n in normals])


def carved(body, tools, under=-.75):
    blacken(body, lambda c, n, z: n.z < under and c.z < .45 or c.z < .628 and c.y > 1.640)
    source = body.copy()
    source.data = body.data.copy()
    cut(body, tools)
    reflect(body, source)
    bpy.data.objects.remove(source)


def room():
    """The space inside, to be cut out of the body."""
    verts, faces, loops = [], [], 0
    for z in (.640, .90, 1.075, 1.10, 1.262, 1.300, 1.45, 1.60, 1.75, 1.850, 1.905, 1.962):
        lid_ = z > 1.95
        zz = 1.905 if lid_ else z
        front = 1.52 if z < 1.27 else NOSE(zz) - .052
        back = TAIL_AT(zz) + .050
        k = .80 if lid_ else 1
        pts = []
        for y in (front, front - .06, .9, .2, -.6, -1.3, back + .10, back):
            x = min(wall(y, zz + d) for d in (-.02, 0, .02)) - (.045 if z < 1.8 else .055)
            if y in (front, back):
                x -= .07
            bow = BOW(zz) * x * x if z > 1.27 and y > 1.0 else 0
            pts.append((x * k, (y - bow) * (.90 if lid_ else 1), z))
        full = pts + [(-x, y, h) for x, y, h in pts[::-1]]
        verts += full
        n = len(full)
        if loops:
            faces += [((loops - 1) * n + i, (loops - 1) * n + (i + 1) % n, loops * n + (i + 1) % n, loops * n + i) for i in range(n)]
        loops += 1
    faces += [list(range(n)), list(range((loops - 1) * n, loops * n))]
    return solid(make("cut", verts, faces, CABIN))


# --- Openings --------------------------------------------------------------------------------

ARCH_F = smooth_line([(1.790, .320), (1.786, .500), (1.768, .625), (1.735, .690), (1.675, .738), (1.590, .759), (1.460, .764), (1.330, .760), (1.235, .728), (1.165, .672), (1.112, .600), (1.080, .495), (1.056, .400), (1.050, .320)], 2)
ARCH_B = smooth_line([(-1.022, .320), (-1.040, .440), (-1.076, .545), (-1.122, .608), (-1.185, .652), (-1.270, .673), (-1.400, .678), (-1.530, .670), (-1.625, .640), (-1.695, .585), (-1.735, .500), (-1.757, .400), (-1.764, .320)], 2)
DOOR_GLASS = [(.417, 1.311, .030), (.417, 1.862, .050), (.985, 1.862, .060), (1.060, 1.832, .040), (1.231, 1.668, .3), (1.352, 1.518, .012), (1.352, 1.300, .010)]
DIVIDER = [(.972, 1.858), (1.028, 1.306)]
SCREEN = [(0, 1.3480, .5), (.45, 1.3480, .3), (.8265, 1.3480, .115), (.7340, 1.9060, .055), (.40, 1.9210, .3), (0, 1.9270, .5)]
BACK_GLASS = [(.0745, 1.3180, .080), (.5920, 1.3180, .080), (.5780, 1.8440, .085), (.0735, 1.8440, .060)]
BACK_FIELD = [(.0310, 1.2850, .115), (.6320, 1.2850, .115), (.6170, 1.8900, .115), (.0310, 1.8900, .080)]
FIELD = [(.282, 1.2825, .045), (.297, 1.8800, .050), (-1.885, 1.8740, .070), (-1.930, 1.2835, .060)]
FIELD_R = [(.212, 1.2825, .045), (.212, 1.8800, .050), (-1.885, 1.8740, .070), (-1.930, 1.2835, .060)]
PLATE_FIELD = [(.0480, .6200, .040), (.6180, .6200, .040), (.6180, .8480, .055), (.0480, .8480, .055)]
FACE = [(-.8050, .6260), (.8050, .6260), (.8250, .8300), (-.8250, .8300)]
VENT = [(-.2280, 1.0920), (-.4900, 1.0920), (-.4840, 1.1930), (-.2320, 1.1950)]
SIDE_L_ = SIDE_R.mirrored()


def turned_over(line):
    return [(-p[0], *p[1:]) for p in line][::-1]


def round_(line):
    return rounded([tuple(p) for p in line], .03, 6)


def grown(line, d):
    return [Vector(p) for p in badges.grown([tuple(p[:2]) for p in line], d)]


def cornered(tool, frame, outline):
    """Keeps the corners of a pressed field round in the version for 16 to 68 m, where the simplifier dragged one of them 30 cm along the edge.
    It must follow the border between two marks and can't remove a point where three meet: the sloping wall gets marks of its own, which change three
    times along each corner (6 pieces, see `round_`). They are numbers in UV.y that the game doesn't read (1 is an emblem, 2 lettering)."""
    def away(c, a, b):
        return (a.lerp(b, min(max((c - a).dot(b - a) / (b - a).length_squared, 0), 1)) - c).length

    def mark(p):
        if not .3 < abs(p.normal.dot(frame.d)) < .97:
            return 0
        c = Vector(((p.center - frame.o).dot(frame.u), (p.center - frame.o).dot(frame.v)))
        near = min(range(len(outline)), key=lambda i: away(c, outline[i], outline[(i + 1) % len(outline)]))
        return (4, 4, 5, 5, 4, 4, 3)[near % 7]

    tool.data.attributes.new("badge", "INT", "FACE").data.foreach_set("value", [mark(p) for p in tool.data.polygons])
    return tool


def shell(parts, panes):
    body = hull()
    skin = Skin(body)
    screen = rounded(mirror_x(SCREEN), .03, 7)
    side = round_(DOOR_GLASS)
    backs = [round_(BACK_GLASS), round_(turned_over(BACK_GLASS))]
    # Shallow fields first, then the screens, and the room last.
    tools = [pocket(skin, FROM_BACK, round_(f), .0065, PAINT, .07, draft=.0085, lift=.003) for f in (BACK_FIELD, turned_over(BACK_FIELD))]
    tools += [cornered(pocket(skin, f, round_(line), .0072, PAINT, .10, draft=.0100, lift=.003), f, round_(line)) for f, line in ((SIDE_R, FIELD if SOS else FIELD_R), (SIDE_L_, FIELD))]      # the handset of the SOS van's telephone reaches further forward
    tools += [pocket(skin, FROM_BACK, round_(turned_over(PLATE_FIELD)), .0170, PAINT, .05, draft=.0150, lift=.004)]
    tools += [pocket(skin, FROM_FRONT, grown(screen, .004), .16, TRIM, .10)] + [pocket(skin, FROM_BACK, grown(b, .004), .16, TRIM, .10) for b in backs]
    tools += [pocket(skin, FROM_FRONT, FACE, .115, TRIM, .10)]
    tools += cups(skin) + fans(skin)
    tools += [room()] + tub(ARCH_F, .60) + tub(ARCH_B, .56) + hole(grown(side, .004))
    body.data.attributes.new("badge", "INT", "FACE")
    carved(body, tools)
    parts.append(body)
    inner = Skin(body)
    g, seal = glaze(skin, FROM_FRONT, screen, .0290, None, .10, sunk=.004, rubber=TIRE, crown=.0045)
    panes.append(g)
    parts += seal
    for b in backs:
        low = Frame(FROM_BACK.o + Vector((0, .0065, 0)), FROM_BACK.u, FROM_BACK.d)
        g, seal = glaze(skin, low, b, .0250, None, .10, sunk=.010, rubber=TIRE, crown=.0040)
        if SOS:      # pasted over: the livery is on the paint
            g.data.materials[0] = mat(PAINT)
        (parts if SOS else panes).append(g)
        parts += seal
    g, seal = glaze(skin, SIDE_R, side, .0170, None, .10, sunk=.007, rubber=TIRE, crown=.0025)
    panes += both([g])
    parts += both(seal + [lip(skin, [p for p in a if p[1] > (.560 if p[0] > 1.60 else .352)], rise=.004, width=.024) for a in (ARCH_F, ARCH_B)])
    return skin, inner


# --- Small tools -----------------------------------------------------------------------------

def gap(skin, line, width=.0060, frame=SIDE_R, proud=.0010, step=.006, off=.0004, material=TIRE):
    """A joint: a thin dark strip that follows every crease it crosses, with no more points than that takes."""
    hits = [h for h in (frame.shoot(skin, p) for p in resample([Vector(p[:2]) for p in line], step, False)) if h]

    def thin(a, b):
        if b - a < 2:
            return [a, b]
        p, along = hits[a][0], (hits[b][0] - hits[a][0]).normalized()
        k = max(range(a, b + 1), key=lambda i: (hits[i][0] - p).cross(along).length)
        return [a, b] if (hits[k][0] - p).cross(along).length < off and (hits[b][0] - p).length < .45 else thin(a, k)[:-1] + thin(k, b) if a < k < b else thin(a, (a + b) // 2)[:-1] + thin((a + b) // 2, b)

    keep = [hits[i] for i in thin(0, len(hits) - 1)]
    rows = []
    for i, (p, nor, _) in enumerate(keep):
        along = keep[min(i + 1, len(keep) - 1)][0] - keep[max(i - 1, 0)][0]
        side = along.cross(frame.d).normalized() * width / 2
        out = -frame.d if abs(nor.dot(frame.d)) > .5 else nor
        rows.append([p - side + out * proud, p + side + out * proud])
    return sheet(rows, material, frame.d)


def weld(skin, line, frame):
    """The faint ridge of a joint that was filled and painted over."""
    return sweep(skin, frame, line, [(-.0055, -.0006), (-.0010, .0013), (.0010, .0013), (.0055, -.0006)], PAINT, False, .05)


def screw(at, look, r=.0085):
    return turned([(-.003, r * 1.5), (.0005, r * 1.45), (.0010, r), (.0040, r * .8), (.0045, 0)], 10, RIM, at, look)


def pane_of(point, x0, x1, z0, z1, material, d, ribs=0, dome=.003, relief=.00012, kind=0, rows=1):
    """Flat pressed glass between four edges (functions of the height, or numbers), with fine upright flutes."""
    a, b = (e if callable(e) else (lambda z, e=e: e) for e in (x0, x1))
    us = np.linspace(0, 1, 2 * ribs + 1 if ribs else 7)
    zs = np.linspace(z0, z1, rows + 1)
    grid = [[point(a(z) + (b(z) - a(z)) * u, z, d + dome * (1 - abs(2 * u - 1) ** 4) + (relief * (1 if i % 2 else -1) if ribs else 0)) for z in zs] for i, u in enumerate(us)]
    o = badges.marked(kind)(sheet)(grid, material, point(a(z0), z0, 0) - point(a(z0), z0, .05))
    finish(o, 1.5 if ribs else 40)
    return o


# --- The sides -------------------------------------------------------------------------------

BELT = 1.262
FRONT_SEAM = [(1.640, BELT), (1.560, BELT + .001), (1.4985, BELT - .002), (1.4950, 1.220), (1.4830, 1.080), (1.4710, .925), (1.4650, .845)]
ARCH_SEAM = [(1.4650, .845), (1.3700, .845), (1.2650, .832), (1.1750, .787), (1.1050, .721), (1.0580, .648), (1.0250, .582), (1.0010, .505), (.9870, .443)]
DOOR_FOOT = [(.9870, .4400), (.3560, .4340)]
DOOR_BACK = [(.3780, 1.9120), (.3690, 1.500), (.3630, 1.280), (.3620, 1.085), (.3620, .930), (.3570, .592), (.3560, .4340)]
DOOR_TOP = [(.3780, 1.9120), (.9500, 1.9170), (1.0050, 1.9100), (1.0420, 1.8880), (1.0850, 1.8470), (1.2170, 1.7070), (1.3790, 1.5330), (1.5180, 1.3700), (1.6120, 1.2660)]
SLIDE_FRONT = [(.2480, 1.9080), (.2420, 1.500), (.2390, 1.280), (.2360, 1.082), (.2340, .923), (.2360, .592), (.2350, .3560)]
SLIDE_BACK = [(-.6890, 1.9080), (-.6940, 1.500), (-.6980, 1.288), (-.7010, 1.080), (-.7020, .926), (-.7070, .589), (-.7070, .3560)]
SLIDE_FOOT = [(.2350, .3620), (-.7070, .3620)]
RAIL = [(.900, 1.9470), (.960, 1.9480), (1.013, 1.9430), (1.057, 1.9210), (1.101, 1.8800), (1.232, 1.7460), (1.394, 1.5720), (1.533, 1.4070), (1.655, 1.2720)]
HANDLES = {"front": (.371, .563, 1.1645), "slide": (-.656, -.466, 1.1600)}
CUP = .068


def cups(skin):
    """The hollows behind the door handles."""
    out = []
    for name, frame in (("front", SIDE_R), ("front", SIDE_L_), ("slide", SIDE_R)):
        a, _, z = HANDLES[name]
        out.append(pocket(skin, frame, rounded([(a + .076, z - .0365), (a + .168, z - .0365), (a + .170, z + .0360), (a + .074, z + .0360)], .024, 5), .0170, PAINT, .03, draft=.0100, lift=.003))
    return out


def handle(skin, frame, name):
    """A black grip across its hollow, with a round button at the end towards the door's edge."""
    a, b, z = HANDLES[name]
    s = 1 if frame is SIDE_R else -1
    at, nor = frame.shoot(skin, (a + .010, z))[:2]
    out_ = Vector((s, 0, 0))
    base = lambda y, d, dz=0.0: Vector((at.x + s * d, y, z + dz))
    out = [box(base((a + b) / 2 + .008, .0230), (.0150, b - a - .030, .0340), TIRE, .0050, 2), box(base(a + .0230, .0130), (.0300, .0460, .0400), TIRE, .0060, 2), box(base(b - .0130, .0120), (.0260, .0260, .0375), TIRE, .0060, 2),
           turned([(-.004, .0125), (.004, .0120), (.0055, .0100), (.0055, 0)], 14, RIM, base(a + .0220, .0275), out_)]
    # The lock lies below, under the ledge.
    spot_ = {"front": (.414, 1.0600), "slide": (-.610, 1.0560)}[name]
    p, q = frame.shoot(skin, spot_)[:2]
    return out + [turned([(-.002, .0145), (.003, .0140), (.0045, .0100)], 16, TIRE, p, q), turned([(.0030, .0105), (.0055, .0095), (.0060, 0)], 12, RIM, p, q)]


def sides(skin):
    right = [gap(skin, line, .0052) for line in (FRONT_SEAM, ARCH_SEAM, DOOR_FOOT, DOOR_BACK)] + [gap(skin, DOOR_TOP, .0050)]
    # The gutter runs on down the pillar, with a dark line under it.
    right.append(sweep(skin, SIDE_R, RAIL, [(-.0060, -.003), (-.0055, .0125), (-.0020, .0160), (.0030, .0150), (.0065, .0110), (.0075, -.002)][::1], PAINT, False, .03))
    right.append(gap(skin, [(y, z - .0115) for y, z in RAIL[1:-1] + [(1.630, 1.2990)]], .0070, proud=.0012))
    # The fixed pane in front, and the black triangle that carries the mirror.
    bar = [SIDE_R.shoot(skin, p)[0] for p in DIVIDER]
    n = 6
    right.append(sheet([[bar[0].lerp(bar[1], i / n) + Vector((d, u, 0)) for u, d in ((-.0130, -.010), (-.0120, -.0005), (.0120, -.0005), (.0130, -.010))] for i in range(n + 1)], TIRE, (-1, 0, 0)))
    tri = [(1.3700, 1.2720), (1.6330, 1.2720), (1.5470, 1.3700), (1.4400, 1.4900), (1.3700, 1.5080)]
    right.append(patch("sail", skin, SIDE_R, rounded(tri, .012, 3), TIRE, .0045, .05))
    right.append(ribbon(skin, SIDE_R, rounded(tri, .012, 3), .0110, TIRE, .0020, True, .04, .0035))
    parts = both(right)
    # Behind the door the sides differ: a sliding door on the right, one welded wall on the left.
    parts += [gap(skin, line, .0074) for line in (SLIDE_FRONT, SLIDE_BACK, SLIDE_FOOT)]
    parts += [weld(skin, line, SIDE_L_) for line in ([(.236, 1.262), (.236, 1.090)], [(.235, 1.072), (.234, .940)], [(.234, .885), (.236, .600)], [(.236, .560), (.236, .380)],
                                                     [(-.688, 1.870), (-.698, 1.300)], [(-.700, 1.262), (-.703, 1.090)], [(-.703, 1.072), (-.704, .940)], [(-.705, .885), (-.711, .600)], [(-.712, .560), (-.713, .380)])]
    for f in (SIDE_R, SIDE_L_):
        parts += [weld(skin, line, f) for line in ([(-1.843, 1.262), (-1.845, 1.090)], [(-1.845, 1.072), (-1.847, .940)], [(-1.848, .885), (-1.851, .600)])]
        parts += handle(skin, f, "front")
        # The plug of the side lamp on each wing.
        parts.append(badges.plate(badges.spot(skin, f, (1.788, .9080), out=(1 if f is SIDE_R else -1, .12, 0)), badges.slab_of(.050, .0270, .004), TIRE, -.004, .0060))
    parts += handle(skin, SIDE_R, "slide")
    # The rail of the sliding door in its painted cover, with a slot below, and the arm that runs in it.
    y0, y1 = -1.812, -.760
    parts.append(sweep(skin, SIDE_R, [(y0, 1.2165), (y1, 1.2165)], [(-.0455, -.012), (-.0455, .0170), (-.0425, .0200), (-.0035, .0215), (0, .0235), (.0035, .0215), (.0425, .0200), (.0455, .0170), (.0455, -.012)], PAINT, False, .12))
    parts.append(gap(skin, [(y0, 1.2655), (y1, 1.2655)], .0040))
    at0, at1 = (SIDE_R.shoot(skin, (y, 1.2165))[0] for y in (y0, y1))
    parts += [box(at0 + Vector((.0060, -.005, 0)), (.0420, .0160, .0980), TIRE, .003, 1)]
    parts.append(patch("slot", skin, SIDE_R, [(y0 - .010, 1.1410), (y1 + .010, 1.1410), (y1 + .010, 1.1740), (y0 - .010, 1.1740)], TIRE, .0010, .10))
    parts.append(ribbon(skin, SIDE_R, [(y0 - .010, 1.1400), (y1 + .010, 1.1400)], .0060, PAINT, .0030, step=.12, crown=.002))
    at = SIDE_R.shoot(skin, (-.690, 1.2130))[0]
    parts += [box(at + Vector((.0130, 0, 0)), (.0420, .1580, .0860), TIRE, .006, 2), box(at + Vector((.0080, -.010, -.050)), (.0300, .100, .030), TIRE, .004, 1)]
    # The filler cap on the left, between the door and the weld.
    at, out = SIDE_L_.shoot(skin, (.300, .768))[:2]
    parts += [turned([(-.004, .0440), (.0035, .0430), (.0055, .0400), (.0020, .0370)], 28, TIRE, at, out), turned([(.0010, .0375), (.0060, .0350), (.0085, .0310), (.0088, 0)], 28, TIRE, at, out), box(at + out * .0120, (.0100, .0100, .0520), TIRE, .003, 1)]
    # T1000 on the left wing only.
    parts += badges.trafic_payload(badges.spot(skin, SIDE_L_, (1.609, .8625), True, out=(-1, .06, 0)), .180, .0450)
    for s in SIDES:
        # Mirrors: a deep black shell on a short foot.
        shell_ = [[(-.092, .034), (.092, .034)], [(-.095, -.030), (.095, -.030)]]
        c = Vector((s * 1.000, 1.4180, 1.3840))
        rows = []
        for w, h, d in ((.072, .070, .052), (.087, .085, .036), (.091, .089, .010), (.091, .089, -.030), (.0870, .0850, -.034), (.0850, .0830, -.026)):
            rows.append([c + Vector((s * p[0], d + .10 * p[0] * 1, p[1])) for p in badges.slab_of(2 * w, 2 * h, .020, 3)])
        rows = [r + r[:1] for r in rows]
        o = sheet(rows, TIRE, (0, 1, 0))
        solid_normals(o)
        parts += [o, make("back", [c + Vector((s * p[0], .052 + .10 * p[0], p[1])) for p in badges.slab_of(.144, .140, .020, 3)], [list(range(16))], TIRE), make("glass", [c + Vector((s * p[0], -.0270 + .10 * p[0], p[1])) for p in badges.slab_of(.1705, .1665, .018, 3)], [list(range(16))], REFLECTOR)]
        if parts[-2].data.polygons[0].normal.y < 0:
            parts[-2].data.flip_normals()
        if parts[-1].data.polygons[0].normal.y > 0:
            parts[-1].data.flip_normals()
        parts += [box((s * .905, 1.462, 1.360), (.080, .066, .100), TIRE, .014, 2, rot=(0, 0, s * .25))]
    return parts


# --- The nose --------------------------------------------------------------------------------

def lamp_at(x, z, d=0.0):
    """A point on the face that lamps and grille belong to, d ahead of it. It leans back a little towards its foot."""
    return Vector((x, 2.1010 - .0590 * x * x - .080 * (.822 - z) + d, z))


class Bend:
    """A drawing board bent around a corner: (angle in degrees around an upright axis, height). 0 looks along the van, 90 sideways."""

    def __init__(self, x, y, side):
        self.x, self.y, self.side = x, y, side

    def on(self, skin):
        def point(a, z, d=0.0):
            a = math.radians(a)
            v = Vector((math.sin(a), self.side * math.cos(a), 0))
            h = skin.hit(Vector((self.x, self.y, z)) + v * .5, -v)
            return h[0] + h[1] * d
        return point

    def of(self, p):
        return math.degrees(math.atan2(p[0] - self.x, self.side * (p[1] - self.y)))


HEAD_X, HEAD_Z = (.5150, .7970), (.6460, .8190)
WINDOW = [(.5920, .6830), (.6500, .6750), (.7680, .6680), (.7860, .6910), (.7890, .8070), (.5750, .8070), (.5690, .7400), (.5740, .7060)]
SLATS = np.linspace(.8060, .6400, 7)


def limits(line, x):
    zs = [p.y + (q.y - p.y) * (x - p.x) / (q.x - p.x) for p, q in zip(line, line[1:] + line[:1]) if abs(q.x - p.x) > 1e-7 and min(p.x, q.x) - 1e-7 <= x <= max(p.x, q.x) + 1e-7]
    return min(zs), max(zs)


def headlamp():
    """One glass: a broad smoky border with a bright rim, and set into it the clear window with the bowl behind."""
    (x0, x1), (z0, z1) = HEAD_X, HEAD_Z
    foot = lambda x: z0 + .010 * (x - x0) / (x1 - x0) - .004   # the lower edge rises a little outwards
    window = [Vector(p) for p in WINDOW]
    marks = sorted({x0, x1, *(p.x for p in window)})
    xs = [x0]
    for a, b in zip(marks, marks[1:]):
        n = 2 * max(1, round((b - a) / .0060))
        xs += [a + (b - a) * (k + 1) / n for k in range(n)]
    points, faces = [], []
    for i, (a, b) in enumerate(zip(xs, xs[1:])):
        d = [.0060 + .00010 * (1 if k % 2 else -1) for k in (i, i + 1)]
        if a > .5689 and b < .7891:
            la, ha = limits(window, a + 1e-6)
            lb, hb = limits(window, b - 1e-6)
            strips = [((foot(a), la), (foot(b), lb)), ((ha, z1), (hb, z1))]
        else:
            strips = [((foot(a), z1), (foot(b), z1))]
        for (la, ha), (lb, hb) in strips:
            faces.append([len(points) + k for k in range(4)])
            points += [lamp_at(a, la, d[0]), lamp_at(b, lb, d[1]), lamp_at(b, hb, d[1]), lamp_at(a, ha, d[0])]
    border = mesh(points, faces, [STEEL] * len(faces))
    if sum(p.normal.y * p.area for p in border.data.polygons) < 0:
        border.data.flip_normals()
    bm = bmesh.new()
    bm.from_mesh(border.data)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
    bm.to_mesh(border.data)
    bm.free()
    finish(border, 1.5)
    border.data.attributes.new("badge", "INT", "FACE").data.foreach_set("value", [2] * len(border.data.polygons))
    # What stays of it from 16 m on.
    plain = [badges.marked(1)(sheet)([[lamp_at(x, z, .0052) for z in zs] for x in np.linspace(a, b, 4)], STEEL, (0, -1, 0)) for a, b, zs in ((x0, .573, (z0, z1)), (.573, .788, (z0 + .004, .6770)), (.788, x1, (z0 + .006, z1)), (.573, .788, (.807, z1)))]
    rim = [(x, foot(x)) for x in np.linspace(x0, x1, 7)] + [(x, z1) for x in np.linspace(x1, x0, 7)]
    off = lambda x, z, k, d: lamp_at(x + math.copysign(k, x - .65), z + math.copysign(k, z - .73), d)
    frame = sheet([[off(x, z, -.0072, .0056), off(x, z, -.0055, .0078), off(x, z, -.0010, .0078), off(x, z, .0008, .0055), off(x, z, .0010, -.0300)] for x, z in rim + rim[:1]], PRESSED, (0, -1, 0))
    finish(frame, 30)
    out = [border, *plain, frame]
    c = Vector((.6830, .7430))
    bowl = rounded([(.5880, .6880, .020), (.7650, .6735, .016), (.7815, .6950, .020), (.7840, .8020, .012), (.5800, .8020, .012), (.5750, .7300, .030)], .02, 5)
    angles = sorted([math.atan2(p.y - c.y, p.x - c.x) for p in window] + [math.pi * (k / 18 - 1) for k in range(36)])

    def ring_(line, d, share=1.0, inset=0.0):
        row = []
        for a in angles:
            e, best = Vector((math.cos(a), math.sin(a))), None
            for p, q in zip(line, list(line[1:]) + [line[0]]):
                p, q = Vector(p[:2]) - c, Vector(q[:2]) - c
                k = e.x * (q - p).y - e.y * (q - p).x
                if abs(k) > 1e-12:
                    t, u = (p.x * (q - p).y - p.y * (q - p).x) / k, (p.x * e.y - p.y * e.x) / k
                    if t > 0 and -1e-6 <= u <= 1 + 1e-6:
                        best = t if best is None else min(best, t)
            at_ = c + e * (best * share - inset)
            row.append(lamp_at(at_.x, at_.y, d))
        return row + row[:1]

    step = sheet([ring_(window, .0060), ring_(window, .0085, 1, .0020), ring_(window, .0082, 1, .0036), ring_(window, -.0030, 1, .0046)], PRESSED, (0, -1, 0))
    # The bowl is cut off flat by the edge of the window. It is smooth: flutes would tear the houses it mirrors into stairs.
    bowl_at = lambda x, z: -.0700 + .0520 * (((x - c.x) / .125) ** 2 + ((z - c.y) / .085) ** 2)
    house = sheet([ring_(window, -.0030, 1, .0046), ring_(bowl, -.0150), [p + Vector((0, bowl_at(p.x, p.z) + .0150, 0)) for p in ring_(bowl, -.0150)]], PRESSED, (0, -1, 0))
    n, m, verts = 17, 11, []
    for x in np.linspace(min(p[0] for p in bowl) + .0004, max(p[0] for p in bowl) - .0004, n):
        lo, hi = limits([Vector(p[:2]) for p in bowl], x)
        verts += [lamp_at(x, z, bowl_at(x, z)) for z in np.linspace(lo, hi, m)]
    faces = [(i * m + k, i * m + k + 1, (i + 1) * m + k + 1, (i + 1) * m + k) for i in range(n - 1) for k in range(m - 1)]
    dish = make("dish", verts, faces, LAMP)
    if sum(p.normal.y * p.area for p in dish.data.polygons) < 0:
        dish.data.flip_normals()
    finish(step, 30)
    finish(house, 30)
    finish(dish, 80)
    out += [step, house, dish, turned([(-.004, .0110), (.018, .0108), (.024, .0080), (.0260, 0)], 14, LAMP, lamp_at(c.x, c.y, -.0700), (0, 1, .1))]
    return out


CORNER_F = Bend(.735, 1.905, 1)


def side_lamp(skin):
    """The indicator around the corner, with a narrow clear strip between it and the headlamp."""
    board = CORNER_F.on(skin)
    zs = (.6330, .6800, .7250, .7700, .8160)
    of = lambda f, p: CORNER_F.of(f.shoot(skin, p)[0])
    a0, a1 = of(FROM_FRONT, (.8030, .72)), of(FROM_FRONT, (.8330, .72))
    rear = Curve(*[(z, of(SIDE_R, (y, z))) for z, y in zip(zs, (1.9110, 1.9330, 1.9520, 1.9700, 1.9870))])
    foot, head = .6330, .8140
    dark = sheet([[board(a, z, .0012) for a in np.linspace(a0 - 3.0, rear(z) + 1.6, 14)] for z in (.6260, .6330, .6600, .6950, .7300, .7650, .8000, .8210)], TIRE, (-1, -1, 0))

    def piece(left, right, material, ribs, d, kind=0):
        us = np.linspace(0, 1, 2 * ribs + 1)
        flutes = [[board(left(z) + (right(z) - left(z)) * u, z, d + .0040 * (1 - abs(2 * u - 1) ** 6) + (.00035 if material == PRESSED else .00010) * (1 if i % 2 else -1)) for z in (foot + .003, .68, .725, .77, head - .003)] for i, u in enumerate(us)]
        o = badges.marked(2 if material == PRESSED else 0)(sheet)(flutes, material, (-1, -1, 0))
        finish(o, 1.5)
        ring_ = [(u, foot + .003, foot) for u in us[::3]] + [(1, z, z) for z in (.68, .725, .77)] + [(u, head - .003, head) for u in us[::-3]] + [(0, z, z) for z in (.77, .725, .68)]
        ring_.append(ring_[0])
        row = lambda u, z, lift, off: board(left(z) + (right(z) - left(z)) * u + off * (u - .5) * 1.2, z, lift)
        edge = badges.marked(1 if material == PRESSED else 0)(sheet)([[row(u, a, d + .0040 * (1 - abs(2 * u - 1) ** 6), 0), row(u, b, -.002, 1)] for u, a, b in ring_], material, (-1, -1, 0))
        finish(edge, 40)
        out = [o, edge]
        if material == PRESSED:
            out.append(badges.marked(1)(sheet)([[board(left(z) + (right(z) - left(z)) * u, z, d + .0022) for z in (foot + .003, .725, head - .003)] for u in us[::2]], material, (-1, -1, 0)))
        return out
    return [dark] + piece(lambda z: a0, lambda z: a1 - .4, PRESSED, 5, .0070) + piece(lambda z: a1, rear, AMBER, 14, .0085)


def face(parts, skin):
    # The grille: seven blades that show their upper sides, in a hollow from lamp to lamp.
    for z in SLATS:
        parts.append(sheet([[lamp_at(x, z + dz, d + (.0140 * (1 - (x / .507) ** 2) if d > -.04 else 0)) for dz, d in ((.0085, -.0420), (.0020, -.0020), (-.0010, .0015), (-.0050, .0005), (-.0060, -.0060), (.0020, -.0420))] for x in np.linspace(-.5070, .5070, 15)], TRIM, (0, -1, .3)))
    for s in SIDES:
        parts.append(sheet([[lamp_at(s * (.5060 + u), z, d) for u, d in ((0, -.045), (0, -.0010), (.0040, -.0010), (.0040, -.045))] for z in (.632, .72, .826)], TRIM, (0, -1, 0)))
    at_ = lamp_at(0, .7390, .0265)
    parts += [box(at_ + Vector((0, -.018, 0)), (.040, .036, .050), TRIM, 0)] + badges.lozenge(badges.Place(at_, (0, 1, -.08)), .112, TRIM, RIM, .011)
    parts += both(headlamp() + side_lamp(skin))
    # Dark behind and between them, over and under.
    for z0, z1, d in ((.8160, .8330, -.0060), (.6260, .6430, -.0100)):
        parts.append(sheet([[lamp_at(x, z, d) for z in (z0, z1)] for x in np.linspace(-.806, .806, 13)], TIRE, (0, -1, 0)))
    for s in SIDES:
        parts.append(sheet([[lamp_at(s * x, z, -.0060) for z in (.626, .73, .833)] for x in (.7930, .8080)], TIRE, (0, -1, 0)))
    # Joints of the bonnet and of the panel below it.
    side = [(.8248, 1.2335), (.8240, 1.2000), (.8240, 1.0000), (.8230, .9600), (.8190, .9330), (.8110, .9120)]
    shelf = [Vector((x, NOSE(z) - BOW(z) * x * x, z)) for x, z in ((.8290, 1.2562), (.8285, 1.2512), (.8275, 1.2475), (.8262, 1.2433), (.8250, 1.2350), (.8245, 1.2300))]   # it runs over the shelf first
    parts += both([sheet([[p + Vector((-.0030, .0006, .0010)), p + Vector((.0030, .0006, .0010))] for p in shelf], TIRE, (0, -.4, -1)), gap(skin, side, .0060, FROM_FRONT), gap(skin, [(.8110, .9120), (.8190, .8960), (.8230, .8600), (.8265, .8290)], .0050, FROM_FRONT)])
    parts += [gap(skin, [(x, .9125) for x in np.linspace(-.8110, .8110, 25)], .0070, FROM_FRONT, .0022), sheet([[Vector((x, NOSE(1.256) - BOW(1.256) * x * x + dy, 1.256 + dz)) for dy, dz in ((.0060, .0004), (.0010, .0014), (-.0024, .0048))] for x in np.linspace(-.8290, .8290, 17)], TIRE, (0, -1, -1))]
    # The black mesh of the air intake, on the left of the bonnet only.
    vent = [Vector(p) for p in VENT]
    parts.append(patch("vent", skin, FROM_FRONT, vent, TIRE, .0016, .05))
    for t in np.linspace(.08, .92, 9):
        a, b = vent[0].lerp(vent[3], t), vent[1].lerp(vent[2], t)
        parts.append(ribbon(skin, FROM_FRONT, [a.lerp(b, .03), a.lerp(b, .97)], .0040, TRIM, .0020, step=.14, crown=.0022))
    parts.append(ribbon(skin, FROM_FRONT, vent, .0060, TIRE, .0022, True, .10, .0020))
    # The maker's plate, low on the right.
    at_, nor = FROM_FRONT.shoot(skin, (.5970, 1.0245))[:2]
    along = (FROM_FRONT.shoot(skin, (.740, 1.0245))[0] - FROM_FRONT.shoot(skin, (.454, 1.0245))[0]).normalized()
    here = badges.Place(at_, nor, nor.cross(along) if nor.cross(along).z > 0 else along.cross(nor))
    here = badges.Place(here.at, here.out, here.up, skin)
    parts += badges.renault_plate(here, .3450, .0680, RIM, TRIM)
    # Washer jets and two wipers, which lie towards the van's right.
    p = on(skin, FROM_FRONT)
    for x in (.312, -.302):
        q, nor = FROM_FRONT.shoot(skin, (x, 1.3120))[:2]
        parts.append(turned([(-.003, .0110), (.006, .0100), (.010, .0060), (.0105, 0)], 10, TIRE, q, (0, .5, .87)))
    for foot, a, b in (((.010, 1.3080), (.785, 1.3920), (.285, 1.3860)), ((-.605, 1.3080), (.165, 1.4020), (-.325, 1.3950))):
        hub, nor = FROM_FRONT.shoot(skin, foot)[:2]
        mid = Vector(a).lerp(Vector(b), .52) + Vector((0, .017))
        parts += [turned([(-.004, .0190), (.012, .0170), (.020, .0110), (.0215, 0)], 14, TIRE, hub, nor), tube([p(*foot, .018), p(foot[0] + (mid.x - foot[0]) * .30, foot[1] + (mid.y - foot[1]) * .42, .026), p(mid.x, mid.y, .024)], .0062, TIRE, 6)]
        parts.append(tube([p(a[0] + (b[0] - a[0]) * t, a[1] + .017 + (b[1] - a[1]) * t, .014) for t in np.linspace(0, 1, 7)], .0066, TIRE, 5))
        parts.append(tube([p(a[0] + (b[0] - a[0]) * t, a[1] + .017 + (b[1] - a[1]) * t, .022) for t in (.16, .34, .52, .70, .86)], .0042, TIRE, 5))


# --- Bumpers ---------------------------------------------------------------------------------

BEAM = [(.9380, 1.625), (.9390, 1.760), (.9340, 1.880), (.9190, 1.965), (.8960, 2.030), (.8580, 2.080), (.8060, 2.110), (.7250, 2.130), (.5500, 2.157), (.3000, 2.182), (0, 2.193)]
SECTION = [(.6260, .080), (.6240, .056), (.6140, .0190), (.6060, .0065), (.5960, .0010), (.5800, 0), (.5080, .0030), (.4300, .0280), (.4150, .0360), (.4080, .0480), (.4120, .080)]


def bumper(level=None):
    half, prof = BEAM, SECTION
    if level:
        half = [BEAM[i] for i in ((0, 3, 5, 7, 10) if level == "far" else (0, 4, 6, 10))]
        prof = [SECTION[i] for i in ((0, 3, 5, 7, 9) if level == "far" else (0, 4, 7, 9))]
    line = plan(half, 0 if level else 3)
    o = wrap(line, prof, TRIM, inner=[Vector((p.x * (.915 if p.y < 1.99 else .905), p.y - .1 * smooth(1.90, 2.09, p.y))) for p in line])
    # The ends are cut aslant along the arch.
    for v in o.data.vertices:
        t = 1 - smooth(1.625, 1.90, v.co.y)
        if abs(v.co.x) > .80:
            v.co.y += t * (max(0, .592 - v.co.z) * .96 + max(0, .500 - v.co.z) ** 2 * 7)
    return o


def plate_of(at, back, size):
    """A number plate whose figures stay together in the version for 16 to 68 m."""
    *board, text = number_plate(at, back, TRIM, PLATE, size, label=PLATE_TEXT)
    return board + badges.marked(1)(lambda: [text])()


def bumpers(parts):
    beam = bumper()
    cuts = [prism(rounded([(a, .5440), (b, .5440), (b, .5800), (a, .5800)], .006, 2), "y", 2.100, 2.300, TIRE) for a, b in ((.2050, .3820), (.0080, .1860), (-.1870, -.0100), (-.3820, -.2050))]
    cut(beam, cuts)
    finish(beam, 32)
    parts.append(beam)
    front = Skin(beam)
    for s in SIDES:
        for x, z in ((.490, .5600), (.510, .4800)):
            at, nor = FROM_FRONT.shoot(front, (s * x, z))[:2]
            parts.append(screw(at, nor))
        at, nor = (SIDE_R if s > 0 else SIDE_L_).shoot(front, (1.760, .5480))[:2]
        parts.append(screw(at, nor))
        # The joint of the end cap, which bends with the corner.
        line = [(s * x, z) for x, z in ((.796, .6200), (.792, .6000), (.791, .5500), (.792, .5000), (.797, .4500), (.803, .4180))]
        parts.append(gap(front, line, .0040, FROM_FRONT, .0014))
    parts += plate_of(Vector((0, 2.1990, .4460)), False, (.450, .092))
    parts += [box((0, 1.950, .445), (1.560, .260, .040), TRIM, .010, 1), box((0, 1.850, .390), (.900, .240, .130), TRIM, .030, 1)]
    # Black corner pieces at the tail.
    path = [(.7020, -2.1300), (.7600, -2.1340), (.8300, -2.1290), (.8850, -2.1040), (.9180, -2.0580), (.9280, -2.0050), (.9300, -1.9400), (.9310, -1.8700)]
    line = [Vector(p) for p in smooth_line(path, 3)]
    inner = [Vector((p.x - .1 * (.15 + .85 * smooth(-2.12, -1.98, p.y)), p.y + .1 * (1 - smooth(-2.05, -1.97, p.y)))) for p in line]
    prof = [(.5900, .045), (.5880, .020), (.5820, .0060), (.5700, 0), (.4750, .0005), (.4600, .0030), (.3780, .0110), (.3640, .0190), (.3600, .045)]
    end = wrap(line, prof, TRIM, inner=inner)
    for v in end.data.vertices:
        t = smooth(-2.02, -1.88, v.co.y)
        v.co.y -= t * max(0, .575 - v.co.z) * .56
        v.co.y -= .016 * smooth(-1.96, -1.87, v.co.y) * smooth(.562, .586, v.co.z)
    finish(end, 32)
    cap_ = Skin(end)
    right = [end]
    for x, z in ((.770, .5350), (.770, .4050)):
        at, nor = FROM_BACK.shoot(cap_, (x, z))[:2]
        right.append(screw(at, nor))
    for y, z in ((-1.950, .5300), (-1.985, .4150)):
        at, nor = SIDE_R.shoot(cap_, (y, z))[:2]
        right.append(screw(at, nor))
    parts += both(right)


# --- The tail --------------------------------------------------------------------------------

def tail_at(x, z, d=0.0):
    """A point on the even tail, d behind it."""
    return Vector((x, TAIL_AT(z) + TAIL_BOW * x * x - d, z))


FIELDS = ((.7885, .8730, TAIL), (.7375, .7870, AMBER), (.6885, .7360, PRESSED), (.5985, .6870, RED))
LAMP_X = (.7420, .8830)
FANS = [[(-.1930, 1.1560), (-.1360, 1.2270), (-.1050, 1.2080), (-.0550, 1.2060), (-.0540, 1.1110), (-.1000, 1.1060)], [(.0330, 1.2000), (.1330, 1.2300), (.1850, 1.1590), (.1440, 1.1230), (.0900, 1.1050), (.0330, 1.1040)]]
PADS = [(-.6350, -.0450, .5480, .3800), (.0260, .6480, .5520, .3830)]


def fans(skin):
    """The hollows for the hand on both rear doors."""
    return [pocket(skin, FROM_BACK, rounded(f, .010, 3), .0110, PAINT, .04, draft=.0110, lift=.003) for f in FANS]


def tail(parts, skin):
    parts.append(gap(skin, [(0, 1.9420), (0, 1.60), (0, 1.0750), (0, .9220), (0, .5760), (0, .3560)], .0085, FROM_BACK))
    right = [gap(skin, [(.6500, 1.9290), (.6640, 1.50), (.6730, 1.0760), (.6730, .9230), (.6700, .5790), (.6690, .3560)], .0085, FROM_BACK)]
    parts.append(gap(skin, [(x, 1.9440 - .034 * x * x) for x in np.linspace(-.650, .650, 13)], .0060, FROM_BACK))
    # Hinges with their pins.
    for x, z, w, h in ((.6930, 1.7400, .1060, .0800), (.7030, .9790, .1160, .0780)):
        at_ = tail_at(x, z, .0080)
        lean = -math.atan((TAIL_AT(z + .05) - TAIL_AT(z - .05)) / .1)
        right += [box(at_, (w, .0260, h), PAINT, .0050, 2, rot=(lean, 0, .03)), box(at_ + Vector((w * .22, -.0145, 0)), (.0040, .0030, h * .50), TRIM, 0, rot=(lean, 0, 0)), box(at_ + Vector((w * .28, -.0130, 0)), (.0160, .0060, h * .46), PAINT, .002, 1, rot=(lean, 0, 0))]
    at_, nor = FROM_BACK.shoot(skin, (.8200, .9810))[:2]
    right.append(turned([(-.004, .0140), (.006, .0135), (.012, .0100), (.014, .0050), (.0142, 0)], 12, TIRE, at_, nor))
    # The lamps lie around the corner: four fields one above the other, their glass bent forward along the side, in a thin gasket.
    x0, x1 = LAMP_X
    turn = [(x1 - .0220, .0150), (x1 - .0140, .0143), (x1 - .0070, .0118), (x1 - .0022, .0070), (x1, .0010), (x1 + .0004, -.0420)]
    section = [(x0, .0020), (x0, .0110), (x0 + .004, .0150), (.790, .0175), (.830, .0175)] + turn[:-1]
    ring_ = [tuple(p) for p in resample([Vector(p) for p in badges.slab_of(x1 - x0 + .0064, .2836, .010, 3, (x0 + x1) / 2, .7355)], .016, True)]
    lie = lambda x, z, d: FROM_BACK.shoot(skin, (x, z))[0] + Vector((0, -d, 0))
    right.append(sheet([[lie(x, z, -.004), lie(x, z, .0022), lie(x + (.8125 - x) * .08, z + (.7355 - z) * .04, .0030)] for x, z in ring_ + ring_[:1]], TIRE, (0, 1, 0)))
    right.append(sheet([[tail_at(x, z, d) for z in (.6000, .8715)] for x, d in ((x0 + .001, .0085), (x1 - .024, .0125), (x1 - .009, .0085), (x1 - .003, .0010), (x1 - .002, -.0300))], TIRE, (0, 1, 0)))   # dark between the fields
    for z0, z1, m in FIELDS:
        ribs = 12 if m in (AMBER, PRESSED) else 0
        kind = 2 if m == PRESSED else 0
        a, b = z0 + .0006, z1 - .0006
        right.append(pane_of(tail_at, x0 + .004, x1 - .0220, a, b, m, .0150, ribs, .0025, .00050 if m == PRESSED else .00012, kind, 1 if ribs else 3))
        if m == PRESSED:
            right.append(pane_of(tail_at, x0 + .004, x1 - .0220, a, b, m, .0140, 0, .0025, kind=1))
        for line, look in ((turn, (-1, 1, 0)), (section[:3], (1, 1, 0))):
            o = badges.marked(1 if m == PRESSED else 0)(sheet)([[tail_at(x, z, d) for z in (a, b)] for x, d in line], m, look)
            finish(o, 50)
            right.append(o)
    for z, m, up in ((FIELDS[0][1] - .0006, TAIL, -1), (FIELDS[-1][0] + .0006, RED, 1)):
        right.append(sheet([[tail_at(x, z, d), lie(x, z, -.004)] for x, d in section], m, (0, 0, up)))
    # The reflector at the foot of the lamp.
    right.append(sheet([[tail_at(x, z, .0208 if 0 < i < 3 and 0 < k < 3 else .0168) for k, z in enumerate((.6040, .6065, .6335, .6360))] for i, x in enumerate((.7560, .7590, .8490, .8520))], RED, (0, 1, 0)))
    parts += both(right)
    # The plate in its hollow, with two black lamps under the upper edge.
    parts += plate_of(tail_at(-.3410, .7220, -.0060), True, (.500, .100))
    for x in (-.4900, -.2150):
        parts += [box(tail_at(x, .8330, .0010), (.0880, .0300, .0200), TIRE, .0060, 2), box(tail_at(x, .8230, .0060), (.0560, .0260, .0120), TIRE, .0040, 1), box(tail_at(x, .8160, .0050), (.0420, .0160, .0040), PLATE, .001, 1)]
    # The handle on the right door, long and black, its lock beside it.
    top_, low = tail_at(.0700, 1.2440, .0270), tail_at(.0590, 1.1080, .0230)
    lean = math.atan2(top_.y - low.y, top_.z - low.z)
    parts += [box(top_.lerp(low, .5), (.0250, .0140, .1650), TIRE, .0050, 2, rot=(-lean, -.075, 0)), box(tail_at(.0710, 1.2420, .0100), (.0400, .0400, .0440), TIRE, .0070, 2), box(tail_at(.0590, 1.1040, .0100), (.0240, .0280, .0200), TIRE, .0050, 1)]
    at_, nor = FROM_BACK.shoot(skin, (.1210, 1.2550))[:2]
    parts += [turned([(-.002, .0145), (.003, .0140), (.0045, .0100)], 16, TIRE, at_, nor), turned([(.0030, .0105), (.0055, .0095), (.0060, 0)], 12, RIM, at_, nor)]
    # The names. The SOS van has none at the back.
    if not SOS:
        parts += badges.renault_plate(badges.spot(skin, FROM_BACK, (-.4780, .9680), True, out=(0, -1, 0)), .2960, .0540, TRIM, RIM, TRIM)
        parts += badges.trafic_word(badges.spot(skin, FROM_BACK, (.5370, .9730), True, out=(0, -1, 0)), .1880, .0540)
    # Ribbed rubber pads at the foot of the doors.
    for a, b, z1, z0 in PADS:
        k = .030
        line = rounded([(a + k * .5, z0), (b - k * .5, z0), (b, z1), (a, z1)], .020, 3)
        parts.append(patch("pad", skin, FROM_BACK, line, TIRE, .0060, .08))
        parts.append(ribbon(skin, FROM_BACK, line, .0100, TIRE, .0040, True, .06, .0070))
        for z in np.linspace(z0 + .022, z1 - .020, 6):
            parts.append(sweep(skin, FROM_BACK, [(a + .022, z), (b - .022, z)], [(-.0095, .004), (-.0070, .0125), (.0070, .0125), (.0095, .004)], TIRE, False, .12))


BEACON, AERIAL = (.050, .870), (0, .100)


def on_call(parts, skin):
    """What the SOS van carries on its roof: an orange beacon on a white foot, and a long whip aerial."""
    x, y = BEACON
    z = FROM_TOP.shoot(skin, BEACON)[0].z
    parts += [turned([(-.012, .078), (.012, .077), (.018, .070), (.052, .062), (.055, .058)], 24, IVORY, (x, y, z), (0, 0, 1)), turned([(.053, .064), (.060, .064), (.062, .060)], 24, TRIM, (x, y, z), (0, 0, 1)),
              turned([(.060, .060), (.180, .055), (.196, .050), (.205, .038), (.207, 0)], 24, AMBER, (x, y, z), (0, 0, 1))]
    x, y = AERIAL
    z = FROM_TOP.shoot(skin, AERIAL)[0].z
    parts += [turned([(-.004, .017), (.010, .013), (.030, .006), (.032, 0)], 12, TRIM, (x, y, z), (0, -.1, 1)), tube([(x, y, z + .010), (x, y - .030, z + .300), (x, y - .090, z + .700)], .0026, TRIM, 5)]


def underneath(parts):
    """What one sees below the sills: beams, the axles and the exhaust, which ends under the floor."""
    parts += [box((0, .150, .325), (1.100, 1.700, .060), TRIM, .010, 1), box((0, -1.400, .300), (1.300, .070, .060), TRIM, .010, 1), box((0, 1.400, .300), (1.100, .160, .080), TRIM, .020, 1)]
    parts += both([box((.560, -.20, .315), (.070, 3.200, .070), TRIM, 0)])
    parts.append(tube([(-.250, .60, .290), (-.280, -.60, .280), (-.300, -1.70, .285), (-.300, -1.960, .275)], .0210, TRIM, 9))
    parts.append(box((-.270, -.30, .280), (.200, .560, .090), TRIM, .040, 2))


# --- Cab and wheels --------------------------------------------------------------------------

def interior(parts):
    x, y, z = SEAT_AT
    # Dashboard: a deep shelf up to the screen, a hood over the dials, a lower shelf for papers.
    parts += [box((0, 1.500, 1.190), (1.620, .330, .150), CABIN, .035, 3), box((-x, 1.400, 1.285), (.440, .190, .085), TRIM, .026, 3), box((-x, 1.303, 1.282), (.380, .006, .056), INK, .003, 1), box((.300, 1.338, 1.180), (.620, .010, .026), TRIM, .003, 1),
              box((0, 1.420, 1.040), (1.560, .150, .150), CABIN, .020, 2), box((0, 1.350, .860), (.360, .250, .320), CABIN, .030, 2)]
    for k in (-x, x):
        parts += [box((k, y + .020, z - .070), (.500, .500, .130), SEAT, .045, 3, rot=(.06, 0, 0)), box((k, y, z - .210), (.420, .420, .170), TRIM, .010, 1)]
        for i in range(6):
            u = (i - 2.5) * .078
            parts.append(box((k + u, y - .205, z + .245), (.0790, .100, .480), SEAT, .017, 2, rot=(.200, 0, 0)))
            parts.append(box((k + u, y + .030, z - .012), (.0790, .420, .036), SEAT, .014, 1, rot=(.06, 0, 0)))
        parts += [box((k, y - .240, z + .235), (.500, .090, .530), SEAT, .035, 3, rot=(.200, 0, 0)), box((k, y - .335, z + .620), (.270, .090, .150), SEAT, .035, 3, rot=(.12, 0, 0))]
        parts += [tube([(k + d, y - .300, z + .480), (k + d, y - .330, z + .580)], .008, RIM, 6) for d in (-.070, .070)]
    steering(parts, SEAT_AT, [.15, math.pi - .15, math.pi * 1.5])
    # The floor over the load bay with its wheel boxes.
    parts += [box((0, -.90, .652), (1.720, 2.20, .010), CABIN, 0)] + both([box((.720, -1.400, .760), (.260, .780, .230), CABIN, .040, 2)])
    parts += looking_glass(1.060, 1.830, (0, 1.930))
    for s in SIDES:
        parts.append(box((s * .420, 1.030, 1.905), (.560, .150, .014), PLATE, .005, 1, rot=(-.55, 0, 0)))


SLOTS = 8


def wheel():
    """The plain silver wheel: a stout round ring pressed around four bolts and an open hub, with eight short slots outside it."""
    t = .0875
    tire = [(.064, .1930), (.080, .2080), (t, .2350), (.0860, .2640), (.0770, .2900), (.0640, .3050), (.0480, .3130), (.0290, RADIUS), (.0260, .3100), (.0200, .3100), (.0170, RADIUS)]
    parts = [spin([(x, r, TIRE if i else None) for i, (x, r) in enumerate(tire + [(-x, r) for x, r in tire[::-1] if r not in (.2350,)])], 24)]
    rim = [(.0180, 0, None), (.0180, .0290, TIRE), (.0400, .0300, TIRE), (.0420, .0330, STEEL), (.0400, .0480, STEEL), (.0180, .0600, STEEL), (.0130, .0700, STEEL), (.0140, .0960, STEEL), (.0290, .1050, STEEL), (.0370, .1130, STEEL),
           (.0380, .1210, STEEL), (.0330, .1290, STEEL), (.0230, .1350, STEEL), (.0150, .1430, STEEL)]
    parts.append(spin(rim, 32))
    well = [(.0040, .1690, None), (.0060, .1730, STEEL), (.0400, .1770, STEEL), (.0580, .1830, STEEL), (.0720, .1880, STEEL), (.0755, .1930, STEEL), (.0720, .1965, STEEL), (.0600, .1950, STEEL), (-.0640, .1900, TRIM), (-.0640, 0, TRIM)]
    parts.append(spin(well, 32))
    # The band with the slots.
    rs, vs, fs, ms = (.1430, .1490, .1650, .1690), [], [], []
    xs = (.0150, .0120, .0060, .0040)
    n = SLOTS * 4
    sector = 360 / SLOTS
    angles = [k * sector + a for k in range(SLOTS) for a in (0, 14.0, 22.5, 31.0)]
    for x, r in zip(xs, rs):
        vs += [polar(x, r, math.radians(a)) for a in angles]
    for j in range(3):
        for i in range(n):
            if j == 1 and i % 4 in (1, 2):
                continue
            fs.append((j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i))
            ms.append(STEEL)
    for k in range(SLOTS):
        ring_ = [n + k * 4 + i for i in (1, 2, 3)] + [2 * n + k * 4 + i for i in (3, 2, 1)]
        base = len(vs)
        vs += [(vs[i][0] - .012, vs[i][1], vs[i][2]) for i in ring_]
        for i in range(6):
            fs.append((ring_[i], ring_[(i + 1) % 6], base + (i + 1) % 6, base + i))
            ms.append(STEEL)
        fs.append(tuple(range(base, base + 6)))
        ms.append(TIRE)
    band = mesh(vs, fs, ms)
    bm = bmesh.new()
    bm.from_mesh(band.data)
    for f in bm.faces:
        if f.normal.x < -.3:
            f.normal_flip()
    bm.to_mesh(band.data)
    bm.free()
    parts.append(band)
    for i in range(4):
        _, y, z = polar(0, .0790, (i + .5) * math.tau / 4)
        parts.append(spin([(.0330, 0, None), (.0320, .0060, RIM), (.0290, .0095, RIM), (.0130, .0110, TRIM)], 6, (y, z)))
    for o in parts:
        finish(o, 34)
        o.data.transform(Matrix.Rotation(.07, 4, "X"))   # or the baked shade gets a dark line where the rings are closed
    return join("wheel", parts)


# --- The light versions ----------------------------------------------------------------------

def traffic(level):
    far = level == "far"
    body = hull(level)
    blacken(body, lambda c, n, z: n.z < -.6 and c.z < .45)
    step = 3 if far else 6
    tools = []
    for a in (ARCH_F, ARCH_B):
        a = [Vector(p) for p in a]
        tools += tub(a[::step] + ([a[-1]] if (len(a) - 1) % step else []), .60)
    cut(body, tools)
    k = 2 if far else 1
    parts = [body]
    flat = lambda frame, line, material, d=.006: parts.append(decal(body, frame, line, material, d))
    flat(FROM_FRONT, rounded(mirror_x([(0, 1.336, .5), (.845, 1.336, .10), (.752, 1.915, .05), (0, 1.938, .5)]), .05, k), GLASS)
    for s, f in ((1, SIDE_R), (-1, SIDE_L_)):
        flat(FROM_BACK, rounded([(s * x, z) for x, z in ((.062, 1.306), (.605, 1.306), (.590, 1.856), (.062, 1.856))][::s], .06, k), TRIM if SOS else GLASS)
        if SOS:
            flat(FROM_BACK, rounded([(s * x, z) for x, z in ((.084, 1.328), (.583, 1.328), (.569, 1.834), (.084, 1.834))][::s], .05, k), PAINT, .012)
        flat(f, [(.420, 1.305), (.420, 1.862), (1.010, 1.862), (1.360, 1.510), (1.610, 1.280)], GLASS)
        flat(FROM_FRONT, [(s * x, z) for x, z in box_of(.515, .800, .644, .820)], HEAD, .006)
        flat(FROM_FRONT, [(s * x, z) for x, z in box_of(.803, .905, .630, .818)], AMBER, .007)
        flat(f, [(1.911, .633), (2.075, .633), (2.075, .816), (1.987, .816)], AMBER, .007)
        for z0, z1, m in FIELDS:
            flat(FROM_BACK, [(s * x, z) for x, z in box_of(.742, .884, z0 - .001, z1 + .001)], m, .008)
        if far:
            flat(f, [(1.460, .640), (1.475, .640), (1.505, 1.262), (1.490, 1.262)], TRIM, .004)
            flat(f, [(.350, .440), (.362, .440), (.372, 1.900), (.360, 1.900)], TRIM, .004)
        parts.append(box((s * 1.010, 1.420, 1.384), (.200, .070, .195), TRIM))
    flat(FROM_FRONT, box_of(-.512, .512, .630, .828), TRIM, .005)
    flat(FROM_FRONT, [(.0, .683), (.043, .739), (.0, .795), (-.043, .739)], RIM, .010)
    flat(FROM_FRONT, VENT, TRIM, .006)
    if far:
        flat(FROM_FRONT, box_of(-.812, .812, .907, .917), TRIM, .004)
        flat(FROM_BACK, box_of(-.006, .006, .36, 1.94), TRIM, .004)
        flat(FROM_FRONT, box_of(.425, .769, .998, 1.051), RIM, .006)
        for a, b in ((-1.812, -1.300), (-1.300, -.760)):
            flat(SIDE_R, [(a, 1.141), (b, 1.141), (b, 1.172), (a, 1.172)], TRIM, .010)
    for a, b, z1, z0 in PADS:
        flat(FROM_BACK, box_of(a, b, z0, z1), TRIM, .007)
    flat(FROM_BACK, box_of(-.591, -.091, .672, .772), TRIM, .006)
    if SOS:
        x, y = BEACON
        parts.append(turned([(-.02, .070), (.056, .062)], 8 if far else 5, IVORY, (x, y, 2.005), (0, 0, 1)))
        parts.append(turned([(.056, .060), (.200, .050), (.205, 0)], 8 if far else 5, AMBER, (x, y, 2.005), (0, 0, 1)))
    parts += [bumper(level), box((0, 2.200, .446), (.450, .012, .092), TRIM)]
    path = [(.7020, -2.1300), (.8700, -2.1240), (.9280, -2.0300), (.9310, -1.8900)]
    line = [Vector(p) for p in path]
    parts += both([wrap(line, [(.590, .040), (.575, 0), (.365, .012), (.360, .040)], TRIM, inner=[Vector((.72, -2.03)), Vector((.80, -2.03)), Vector((.835, -1.99)), Vector((.835, -1.89))])])
    return [o for o in parts if o]


def build():
    parts, panes = [], []
    skin, inner = shell(parts, panes)
    parts += sides(skin)
    face(parts, skin)
    tail(parts, skin)
    bumpers(parts)
    if SOS:
        on_call(parts, skin)
    underneath(parts)
    interior(parts)
    for o in parts:
        if o and len(o.data.polygons) > 3 and not any(p.use_smooth for p in o.data.polygons):
            finish(o, 40)
    return done([o for o in parts if o], panes, wheel())


def export(sos=False):
    global SOS, PLATE_TEXT
    SOS, PLATE_TEXT = (True, "128 DMJ 75") if sos else (False, "412 ERN 75")
    run(Spec("trafic_sos" if sos else "trafic", AXLE, RADIUS, .175, TRACK, .195, lambda p: True, lift=.016, far_only=traffic, disc=STEEL, far_glass=False,
             # The bowls of the headlamps, the hollow for the plate and those behind the handles light themselves.
             bright=lambda p: .45 if .60 < abs(p.x) < .80 and 1.98 < p.y < 2.075 and .66 < p.z < .815 else .60 if -.63 < p.x < -.04 and p.y < -2.07 and .61 < p.z < .86 else .60 if abs(p.x) > .86 and 1.12 < p.z < 1.21 and (.42 < p.y < .56 or -.60 < p.y < -.46) else 0), build)


if __name__ == "__main__":
    export()
