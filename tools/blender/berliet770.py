"""French turntable ladder of 1980 on a 12-tonne Berliet 770 KB chassis: a wedge-nosed crew cab, a low podium with lockers, and a ladder of 30 m in four sections
that lies over the cab. As the brigade of Paris had its trucks: plain red, a white bumper. Run as in carkit.py.

Traced from seven photos solved together (3 pixels off on average): three of one ladder truck of Orléans, whose podium, turntable and ladder these are, and four of pumpers with
the same cab. The brigade's own EPA 37 carried a ladder by Metz, of which no photo turned up: see the record in the research folder.
What makes the shape: a bonnet that leans forward to a sharp edge above the grille, corners cut off at a slant, a windscreen that leans back as much, a cab narrower than the
podium behind it, and a ladder that reaches 1.4 m ahead of the bumper. The truck stands level on its wheels.
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import badges
from family import *
from sg2 import lever
import jn90
from jn90 import arms, corners, flat_panels, grown, sign, small, studs, wheel_of, window

AXLE, RADIUS, TRACKS = 2.250, .472, (.985, .998)
SEAT_AT = (.560, 2.420, 1.410)
FLOOR = 1.000
PLATE_TEXT = "EPA 37"
ALU = STEEL

# --- The cab's skin ----------------------------------------------------------------------------
HALF = Curve((.57, 1.112), (.90, 1.117), (1.25, 1.119), (1.56, 1.117), (1.61, 1.111), (1.66, 1.098), (1.72, 1.084), (1.80, 1.070), (2.10, 1.028), (2.42, .985), (2.52, .972))
SLANT = Curve((.57, 3.205), (1.55, 3.205), (1.62, 3.200), (1.66, 3.150), (1.72, 3.120), (2.10, 3.010), (2.42, 2.915), (2.52, 2.885))      # where the side ends
CORNER = Curve((.57, 1.046), (1.62, 1.047), (1.66, 1.050), (1.72, 1.044), (2.10, .998), (2.42, .950), (2.52, .936))      # half width of the face
NOSE = Curve((.57, 3.396), (.80, 3.400), (1.03, 3.402), (1.255, 3.394), (1.274, 3.400), (1.288, 3.438), (1.300, 3.446), (1.38, 3.430), (1.515, 3.389), (1.590, 3.363), (1.608, 3.350), (1.625, 3.322),
             (1.650, 3.236), (1.664, 3.208), (1.700, 3.196), (2.10, 3.074), (2.42, 2.976), (2.50, 2.952))
BOW = Curve((.57, .008), (1.60, .010), (1.70, .030), (2.5, .032))
STERN, INNER_STERN, NICHE = .885, .985, .555       # the back wall, its middle, and how far that reaches
GUTTER = Curve((.80, 2.498), (1.30, 2.496), (1.90, 2.482), (2.40, 2.456), (2.95, 2.424))
FACE = 4
SIDES_AT = (2.70, 2.30, 1.90, 1.40)


def nose(x, z):
    return NOSE(z) - BOW(z) * (x / 1.0) ** 2


def flank(y, z):
    return HALF(z) - .014 * max(y - 2.15, 0)


def section(z):
    """The outline at the height z, from the middle of the nose along the right side to the middle of the back."""
    xa, ys = CORNER(z), SLANT(z)
    p1, p2 = Vector((xa, nose(xa, z))), Vector((flank(ys, z), ys))
    out = [(x, nose(x, z)) for x in np.linspace(0, xa - .035, FACE, False)]
    out += [tuple(p) for p in bend((xa - .06, nose(xa - .06, z)), p1, p2, .016, 3)] + [tuple(p) for p in bend(p1, p2, (flank(ys - .06, z), ys - .06), .014, 3)]
    out += [(flank(y, z), y) for y in SIDES_AT]
    w = flank(.9, z)
    out += [tuple(p) for p in bend((w, 1.0), (w, STERN), (w - .1, STERN), .034, 4)]
    return out + [(.76, STERN), (NICHE + .012, STERN), (NICHE, INNER_STERN), (.28, INNER_STERN), (0, INNER_STERN)]


N = len(section(1.2))
SIDE_A = FACE + 6                # the first column of the flank
SIDE_B = SIDE_A + len(SIDES_AT)
ROWS = (.80, 1.03, 1.24, 1.262, 1.276, 1.288, 1.300, 1.38, 1.515, 1.585, 1.608, 1.625, 1.650, 1.666, 1.70, 1.76, 1.95, 2.15, 2.32)


def brow(x):
    return 2.440 - .016 * smooth(.80, .95, abs(x))


def body_of(rows, material=PAINT):
    """A closed body from rows of points of its right half. Its floor and its lid are triangles inside the outline: in strips from side to side, as in `closed_grid` of sg2.py, they
    lay double across the hollow in the back wall, and the cuts left walls standing inside the front windows."""
    n, m = len(rows), len(rows[0])
    k = 2 * m - 2                    # points around
    verts = [p for r in rows for p in [Vector((max(q.x, 0) if 0 < c < m - 1 else 0, q.y, q.z)) for c, q in enumerate(r)] + [Vector((-max(q.x, 0), q.y, q.z)) for q in r[m - 2:0:-1]]]
    faces = [[i * k + c, i * k + (c + 1) % k, (i + 1) * k + (c + 1) % k, (i + 1) * k + c] for i in range(n - 1) for c in range(k)]
    for i in (0, n - 1):
        flat, _, tris, from_, *_ = delaunay_2d_cdt([Vector(verts[i * k + c][:2]) for c in range(k)], [(c, (c + 1) % k) for c in range(k)], [], 1, 1e-7)
        faces += [[i * k + from_[v][0] for v in (t if i else t[::-1])] for t in tris]
    o = solid(make("shell", verts, faces, material))
    bm = bmesh.new()
    bm.from_mesh(o.data)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    if bm.calc_volume(signed=True) < 0:
        bmesh.ops.reverse_faces(bm, faces=bm.faces)
    bm.to_mesh(o.data)
    bm.free()
    return o


def skin_point(c, z):
    x, y = section(z)[c]
    return Vector((max(x, 0), y, z))


def cab_hull(level_=None):
    cs = list(range(N)) if not level_ else [0, FACE + 1, FACE + 4, SIDE_A + 1, SIDE_B + 2, N - 1]
    zs = ROWS if not level_ else (1.276, 1.300, 1.608, 1.666, 2.10)
    rows = [[skin_point(c, z) for c in cs] for z in (.57, *zs)]
    rows.append([skin_point(c, brow(section(2.43)[c][0]) if c < SIDE_A - 4 else GUTTER(section(2.45)[c][1])) for c in cs])
    return body_of(rows)


# --- Openings of the cab ------------------------------------------------------------------------
GLASS_F = rounded([(2.222, 1.768, .05), (3.034, 1.744, .04), (2.886, 2.338, .07), (2.236, 2.384, .07)], .06, 4)
GLASS_R = rounded([(1.195, 1.814), (1.747, 1.812), (1.739, 2.405), (1.193, 2.410)], .075, 5)
SCREEN = rounded(mirror_x([(0, 1.690, .3), (.5, 1.692, .3), (1.000, 1.712, .105), (.914, 2.374, .095), (.45, 2.388, .3), (0, 2.390, .3)]), .1, 6)
BACK_O = rounded(box_of(.620, .925, 1.965, 2.405), .085, 5)
BACK_M = rounded(box_of(.050, .490, 2.075, 2.395), .075, 5)
MASK = box_of(-1.034, 1.034, .590, 1.268)
DOOR_F = [(2.142, 1.192), (3.160, 1.158), (3.176, 1.560), (3.166, 1.625), (3.120, 1.720), (2.950, 2.392, .05), (2.166, 2.448, .03), (2.150, 1.800), (2.142, 1.600)]
DOOR_R = [(1.030, .900), (1.752, .900), (1.872, 1.150), (1.890, 1.200), (1.900, 1.600), (1.906, 1.800), (1.930, 2.462, .03), (1.050, 2.476, .03), (1.034, 1.800), (1.030, 1.600)]
# The front mudguard: pairs of a point on its outer edge and one on its opening, from the front foot to the rear one.
FLARE = [((2.945, .600), (2.805, .600)), ((2.945, .720), (2.802, .720)), ((2.918, .860), (2.778, .830)), ((2.852, .970), (2.728, .925)), ((2.752, 1.065), (2.655, 1.005)), ((2.632, 1.138), (2.565, 1.058)),
         ((2.480, 1.180), (2.460, 1.092)), ((2.340, 1.190), (2.340, 1.104)), ((2.150, 1.192), (2.150, 1.107)), ((1.965, 1.192), (2.072, 1.107)), ((1.918, 1.178), (2.036, 1.092)), ((1.893, 1.142), (2.012, 1.055)),
         ((1.760, .865), (1.866, .845)), ((1.622, .572), (1.708, .572))]
ARCH_F = [(2.830, .52), (2.825, .72), (2.798, .84), (2.745, .94), (2.67, 1.022), (2.57, 1.078), (2.46, 1.112), (2.34, 1.124), (2.07, 1.127), (2.02, 1.108), (1.990, 1.062), (1.848, .845), (1.676, .52)]
STEP_R = [(1.105, .600), (1.655, .600), (1.752, .885), (1.105, .885)]
STEP_F = [(2.90, .640), (3.150, .640), (3.150, .872), (2.90, .872)]


def well(path, inner, outer=1.35):
    line = [(path[0][0], .05)] + [tuple(p[:2]) for p in path] + [(path[-1][0], .05)]
    return [prism(line, "x", s * inner, s * outer, TRIM) for s in SIDES]


def room():
    """The space inside the cab. Over the front wheels the floor is higher and leaves only the middle free below."""
    rows = []
    for z in (FLOOR, 1.146, 1.152, 1.40, 1.60, 1.665, 1.72, 1.95, 2.15, 2.402):
        ahead = .115 if z < 1.60 else .110 if z < 1.62 else .062
        front = min(nose(0, z), 3.31) if z < 1.62 else nose(0, z)
        w = lambda y: flank(y, z) - .045
        xa, ys = CORNER(z) - .072, SLANT(z) - .115
        low = z < 1.149
        ys = min(ys, front - ahead - .01)
        pts = [(0, front - ahead), (.45, front - ahead - BOW(z) * .2), (xa, front - ahead - BOW(z) * .8), (w(ys), ys)]
        # Under the roof the screen leans back further than the first two of these: left where they are, the room folds over itself, and the windows aren't opened.
        pts += [(min(w(y), .50 if low and 1.60 < y < 2.90 else 9), y) for y in (min(2.905, ys - .010), min(2.895, ys - .020), 2.25, 1.61, 1.60, 1.06)]
        a, b = STERN + .045, INNER_STERN + .045
        pts += [(w(.95) - .01, a + .035), (w(.95) - .045, a), (NICHE + .055, a), (NICHE + .045, b), (.28, b), (0, b)]
        rows.append([Vector((x, y, z)) for x, y in pts])
    return body_of(rows, CABIN)


def slope():
    """The surface the windscreen lies in, carried on beyond its edges."""
    line = lambda z: 3.196 - (z - 1.70) * .3055
    o = sheet([[Vector((x, line(z) - .030 * x * x, z)) for z in np.linspace(1.60, 2.50, 13)] for x in np.linspace(-1.1, 1.1, 25)], TIRE, (0, -1, 0))
    skin = Skin(o)
    bpy.data.objects.remove(o)
    return skin


def cab(parts, panes):
    hull = cab_hull()
    skin = Skin(hull)
    blacken(hull, lambda c, n, z: n.z < -.8 and z < .7)
    front = slope()
    cuts = [pocket(front, FROM_FRONT, SCREEN, .085, TRIM, .12)]
    cuts += both([pocket(skin, SIDE_R, grown(GLASS_F, .026), .009, PAINT, .15, draft=.010, lift=.002)])
    for g in (GLASS_F, GLASS_R):
        cuts += hole([tuple(p) for p in g])
    cuts += both([pocket(skin, FROM_BACK, g, .085, TRIM, .20) for g in (BACK_O, BACK_M)])
    cuts += [pocket(skin, FROM_FRONT, MASK, .055, TIRE, .15), room()] + well(ARCH_F, .56)
    cuts += [prism(STEP_R, "x", s * .80, s * 1.3, TRIM) for s in SIDES] + [prism(STEP_F, "x", s * .82, s * 1.3, PAINT) for s in SIDES]
    carve(hull, cuts)
    # The back wall and its hollow are flat right up to their edges.
    normals = [Vector(n.vector) for n in hull.data.corner_normals]
    for f in hull.data.polygons:
        if f.center.y < INNER_STERN + .01 and (f.normal.y < -.97 or abs(f.normal.x) > .95 and abs(f.center.x) < NICHE + .02):
            for i in f.loop_indices:
                normals[i] = f.normal.copy()
    hull.data.normals_split_custom_set([tuple(n) for n in normals])
    lined = sum(f.area for f in hull.data.polygons if hull.data.materials[f.material_index].name == mat(CABIN).name)
    print("LINED", round(lined, 1))
    if lined < 12:
        raise RuntimeError(f"The cut for the room has lost its walls: {lined:.1f} m2 are left.")
    sides = {}
    for f in hull.data.polygons:
        for e in f.edge_keys:
            sides[e] = sides.get(e, 0) + 1
    if any(k != 2 for k in sides.values()):
        raise RuntimeError("The cab has open edges after its cuts: something in its outline or in that of the room folds over itself.")
    parts.append(hull)
    g, seal = glaze(front, FROM_FRONT, SCREEN, .040, None, .20, crown=.007, rubber=TIRE)
    panes.append(g)
    parts += seal
    right = []
    clear = [window(skin, SIDE_R, GLASS_F, right, .009, .024), patch("pane", skin, SIDE_R, grown(GLASS_R, .004), GLASS, -.006, .14)]
    right += [ribbon(skin, SIDE_R, grown(GLASS_R, .010), .030, RIM, .0050, True, .12, .0030), ribbon(skin, SIDE_R, grown(GLASS_R, -.007), .010, TIRE, .0020, True, .20)]
    for g in (BACK_O, BACK_M):
        clear.append(window(skin, FROM_BACK, g, right, 0, .028))
    # The bars across the panes: the fixed strip at the top of the front door's window, and where the crew's slides open.
    right += [ribbon(skin, SIDE_R, [(2.240, 2.262), (2.898, 2.226)], .020, TIRE, .0005, step=.10), ribbon(skin, SIDE_R, [(1.452, 1.822), (1.450, 2.398)], .020, RIM, .0005, step=.10)]
    panes += both(clear)
    parts += both(right)
    return skin


# --- The roof ----------------------------------------------------------------------------------
ROUND = Curve((0, 0), (.02, .42), (.06, .62), (.14, .78), (.30, .91), (.55, .98), (1, 1))
CROWN = Curve((.80, 2.604), (1.40, 2.602), (2.00, 2.590), (2.50, 2.562), (2.95, 2.520))
BACK_RIM = STERN - .020


def edge_at(y):
    return flank(y, 2.45) + .018


def prow(x, side):
    """Where the roof ends ahead: rounded at its corners."""
    over = max(abs(x) - (side - .085), 0)
    return nose(min(abs(x), .95), 2.445) + .024 - (.085 - math.sqrt(max(.085 ** 2 - over ** 2, 0)))


def roof_point(u, t):
    """u from -1 to 1 across the roof, t from the rear to the front."""
    y = 1.0
    for _ in range(3):
        side = edge_at(y)
        x = u * side
        y = BACK_RIM + (prow(x, side) - BACK_RIM) * t
    front = prow(x, side)
    zs = GUTTER(y) + .004 + max(brow(x) - GUTTER(2.95), 0) * smooth(front - .10, front, y)
    crown = CROWN(y) - .058 * (abs(x) / side) ** 2.4
    k = ROUND(min((side - abs(x)) / .095, 1)) * ROUND(min(max(y - BACK_RIM, 0) / .09, 1)) * ROUND(min(max(front - y, 0) / .15, 1))
    return Vector((x, y, zs + .012 + (crown - zs - .012) * k))


def roof(parts, level_=None):
    if level_:
        half = (0, .55, .88, .985, 1) if level_ == "far" else (0, .80, 1)
        ts = (0, .03, .10, .60, .90, .97, 1) if level_ == "far" else (0, .06, .92, 1)
    else:
        half = [0, .30, .56, .76, .88, .945, .976, .992, 1]
        ts = [0, .002, .010, .026, .060, .22, .45, .68, .82, .90, .945, .975, .992, 1]
    us = [-a for a in half[:0:-1]] + list(half)
    rows = [[roof_point(u, t) for u in us] for t in ts]
    top = sheet(rows, PAINT, (0, 0, -1), "roof")
    finish(top, 32)
    parts.append(top)
    # The edge goes straight down and folds back under itself all around.
    n = len(us)
    border = [r[-1] for r in rows][::-1] + rows[0][-2:0:-1] + [r[0] for r in rows] + rows[-1][1:-1]
    low = [p + Vector((0, 0, -.026)) for p in border]
    inner = [Vector((p.x * .97, 1.9 + (p.y - 1.9) * .97, p.z)) for p in low]
    mid = Vector((0, 1.9, 2.4))
    for a, b, m in ((border, low, PAINT), (low, inner, TIRE)) if not level_ else ((border, low, PAINT),):
        o = sheet([a + a[:1], b + b[:1]], m, (0, 0, 1))
        if m == PAINT and sum((f.center - mid).dot(Vector((f.normal.x, f.normal.y, 0))) * f.area for f in o.data.polygons) < 0:
            o.data.flip_normals()
        parts.append(o)


def top_at(x, y):
    """The height of the roof."""
    side = edge_at(y)
    return CROWN(y) - .058 * (abs(x) / side) ** 2.4


# --- Laying things on the cab --------------------------------------------------------------------
BENDS = (1.560, 1.585, 1.610, 1.635, 1.660, 1.690, 1.720, 1.760, 1.800, 2.100)


def bent(line):
    """With a point wherever it crosses a bend of the flank, or the joint sinks into the bulge there."""
    out = []
    for a, b in zip(line, line[1:] + line[:1]):
        out.append(a)
        cuts = sorted((z - a[1]) / (b[1] - a[1]) for z in BENDS if min(a[1], b[1]) + .004 < z < max(a[1], b[1]) - .004)
        out += [(a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t) for t in cuts]
    return out


def doors(parts, skin):
    right = [ribbon(skin, SIDE_R, bent([tuple(p) for p in rounded(line, .012, 3)]), .0085, TIRE, .0022, True, step=.10) for line in (DOOR_F, DOOR_R)]
    p = on(skin, SIDE_R)
    # Handles: long flat blades of bright metal, their push button at the rear end, before a shallow dish.
    for y0, y1, z0, z1 in ((2.175, 2.405, 1.652, 1.622), (1.065, 1.300, 1.676, 1.660)):
        a, b = p(y0, z0, 0), p(y1, z1, 0)
        out, across = Vector((1, 0, 0)), Vector((0, 0, 1))
        right.append(patch("cup", skin, SIDE_R, rounded([(y0 + .05, z0 - .030), (y1 - .05, z1 - .026), (y1 - .05, z1 + .020), (y0 + .05, z0 + .020)], .016, 3), TRIM, .0016, .05))
        right.append(badges.marked(1)(lever)([(a.lerp(b, t) + out * h, w, k) for t, h, w, k in ((0, .004, .030, .010), (.06, .022, .038, .014), (.92, .022, .028, .011), (1, .006, .020, .008))], across, out, RIM))
        right.append(turned([(-.002, .0110), (.007, .0105), (.010, .006), (.010, 0)], 12, CHROME, p(y0 - .030, z0 - .002, 0), (1, 0, 0)))
    # The rail to pull oneself up by, behind the crew's door, and the hinges.
    a, b = p(.965, 1.790, 0), p(.965, 2.070, 0)
    right.append(badges.marked(1)(tube)([a, a + Vector((.045, 0, .012)), b + Vector((.045, 0, -.012)), b], .0105, RIM, 7))
    for y, zs in ((3.186, (1.28, 1.52)), (1.925, (1.32, 1.56))):
        for z in zs:
            right.append(tube([p(y, z - .035, .006), p(y, z + .035, .006)], .0085, PAINT, 6))
    # A small orange marker lamp behind the front door.
    q = p(2.030, 1.290, 0)
    right += [turned([(-.002, .030), (.006, .030), (.008, .025)], 14, TIRE, q, (1, 0, 0)), badges.marked(1)(turned)([(.006, .026), (.014, .020), (.017, 0)], 12, AMBER, q, (1, 0, 0))]
    parts += both(right)
    for s in SIDES:
        side = SIDE_R if s > 0 else SIDE_R.mirrored()
        parts += arms(badges.spot(skin, side, (2.660, 1.420), out=(s, 0, 0), lift=.0015), .300)


def flares(parts):
    """The front mudguards: a red lip around the opening, its front half faced with bright metal, a straight slanting leg behind."""
    rows, trim = [], []
    for o, a in FLARE:
        o, a = Vector(o), Vector(a)
        d, w = a - o, flank(o.x, max(o.y, .6))
        rows.append([Vector((w - .004, *o))] + [Vector((x, *(o + d * t))) for t, x in ((.03, w + .010), (.16, w + .020), (.55, w + .024), (.93, w + .026), (1.0, w + .018), (1.0, .92))])
    n = 9
    for i, (o, a) in enumerate(FLARE[:n]):
        o, a = Vector(o), Vector(a)
        d, w = a - o, flank(o.x, max(o.y, .6))
        t0 = .30 + .55 * smooth(3, n - 1, i)
        trim.append([Vector((x, *(o + d * t))) for t, x in ((t0, w + .020), (t0 + .02, w + .0265), (.95, w + .0285), (1.01, w + .021), (1.02, w - .02))])
    right = [sheet(rows, PAINT, (-1, 0, 0)), badges.marked(1)(sheet)(trim, STEEL, (-1, 0, 0))]
    for end, way in ((rows[0], 1), (rows[-1], -1)):
        e = make("end", end + [Vector((.92, end[0].y, end[0].z))], [list(range(len(end) + 1))], PAINT)
        if e.data.polygons[0].normal.y * way < 0 and abs(e.data.polygons[0].normal.y) > .1:
            e.data.flip_normals()
        right.append(e)
    right.append(sheet([[Vector((x, p[0], p[1])) for x in (.560, .95)] for p in ARCH_F], TRIM, (0, 0, 1)))
    finish(right[0], 40)
    parts += both(right)


def steps(parts):
    """The hollow steps before and behind the wheel: chequer plate at the back of them, a pierced red tread below."""
    right = [sheet([[Vector((.9995, y0, .590)), Vector((.9995, y1, .885))] for y0, y1 in ((1.105, 1.105), (1.420, 1.500), (1.664, 1.760))], ALU, (-1, 0, 0))]
    vs, fs = [], []
    for i in range(9):
        for k in range(5):
            c = Vector((1.0005, 1.140 + .064 * i + (.032 if k % 2 else 0), .622 + .052 * k))
            if c.y > 1.655 + (c.z - .60) * .33 - .03:
                continue
            j = len(vs)
            d, w = Vector((0, .020, .009 * (1 if (i + k) % 2 else -1))), Vector((0, .003, .006))
            vs += [c - d, c + w, c + d, c - w, c + Vector((.0025, 0, 0))]
            fs += [[j, j + 1, j + 4], [j + 1, j + 2, j + 4], [j + 2, j + 3, j + 4], [j + 3, j, j + 4]]
    o = make("studs", vs, fs, RIM)
    if sum(p.normal.x for p in o.data.polygons) < 0:
        o.data.flip_normals()
    right.append(badges.marked(2)(lambda: o)())
    right += [box((1.052, 1.385, .592), (.130, .560, .026), PAINT, .004, 1), box((1.010, 3.030, .640), (.215, .250, .026), PAINT, .004, 1), box((1.112, 3.030, .622), (.010, .250, .062), PAINT, .002, 1)]
    for i in range(6):
        for k in range(3):
            right.append(badges.marked(2)(turned)([(.0003, .0105), (.0006, 0)], 7, TIRE, (.950 + .055 * k, 2.935 + .037 * i, .653), (0, 0, 1)))
    parts += both(right)


# --- The nose ----------------------------------------------------------------------------------
LAMP_AT = (.728, .964, .846, .976)
FRAME_AT = (.692, 1.008, .826, .998)


def grille(parts):
    """Two wide panels of fine bars in the red of the cab, one above the other, each in a frame. The lower one has the headlamps at its ends."""
    face = lambda x, z, d: Vector((x, 3.402 - .008 * x * x + d, z))

    def framed(x0, x1, z0, z1, rim=(.022, .020), depth=.030):
        big, less = box_of(x0, x1, z0, z1), box_of(x0 + rim[0], x1 - rim[0], z0 + rim[1], z1 - rim[1])
        a, b = [Vector(p) for p in rounded(big, .008, 2)], [Vector(p) for p in rounded(less, .004, 2)]
        o = sheet([[face(p.x, p.y, -depth), face(p.x, p.y, -.003), face(*p.lerp(q, .12), 0), face(*p.lerp(q, .9), 0), face(q.x, q.y, -.004), face(q.x, q.y, -depth)] for p, q in zip(a + a[:1], b + b[:1])], PAINT, (0, -1, 0))
        finish(o, 35)
        return o

    def ribs(x0, x1, z0, z1, pitch=.0150):
        """Bars and the dark gaps between them, in one light sheet: its depths get little light."""
        n = round((z1 - z0) / pitch)
        rows, light = [], []
        for i in range(n):
            z = z0 + (z1 - z0) * i / n
            for h, d, l in ((.0, -.020, .10), (.30, -.020, .10), (.36, -.006, .42), (.94, -.006, .58)):
                rows.append([face(x, z + h * (z1 - z0) / n, d) for x in (x0, (x0 + x1) / 2, x1)])
                light += [l] * 3
        o = sheet(rows, PAINT, (0, -1, 0))
        finish(o, 30)
        return dimmed(o, light)
    parts += [framed(-1.030, 1.030, 1.040, 1.262), ribs(-1.009, 1.009, 1.060, 1.243), framed(-1.028, 1.028, .806, 1.030), ribs(-.700, .700, .826, 1.010)]
    parts += both([make("filler", [face(x, z, -.012) for x, z in box_of(.99, 1.012, .820, 1.015)], [[3, 2, 1, 0]], TIRE)])
    right = []
    x0, x1, z0, z1 = LAMP_AT
    outer, opening = rounded(box_of(*FRAME_AT), .008, 2), rounded(box_of(x0 - .008, x1 + .008, z0 - .008, z1 + .008), .040, 5)
    vs, edges = [], []
    for loop in (outer, opening):
        k = len(vs)
        vs += [Vector(p[:2]) for p in loop]
        edges += [(k + i, k + (i + 1) % len(loop)) for i in range(len(loop))]
    v, _, f, *_ = delaunay_2d_cdt(vs, edges, [], 1, 1e-7)
    f = [t for t in f if not badges.within([tuple(p) for p in opening], sum((v[i] for i in t), Vector((0, 0))) / 3)]
    o = make("plate", [face(p.x, p.y, .012) for p in v], f, PAINT)
    if sum(p.normal.y for p in o.data.polygons) < 0:
        o.data.flip_normals()
    right.append(o)
    side = sheet([[face(p[0], p[1], d) for d in (.012, -.014)] for p in outer + outer[:1]], PAINT, (0, -1, 0))
    mid = face(.85, .912, 0)
    if sum((p.center - mid).dot(p.normal) for p in side.data.polygons) < 0:
        side.data.flip_normals()
    right += [side, sheet([[face(p[0], p[1], d) for d in (.012, -.006)] for p in opening + opening[:1]], TIRE, (0, -1, 0))]
    if sum((p.center - mid).dot(p.normal) for p in right[-1].data.polygons) > 0:
        right[-1].data.flip_normals()
    rim, lens = square_lamp(lambda x, z, d: face(x, z, d + .004), box_of(x0, x1, z0, z1), .034, .006, .010, .010, 0, TRIM)
    bpy.data.objects.remove(lens)
    on_glass = lambda x, z, d: face(x, z, d + .009)
    right += [rim, quad_lens(on_glass, box_of(x0 + .006, x1 - .006, z0 + .006, z1 - .006), LAMP, .010, 0, 5)]
    right.append(badges.marked(6)(quad_lens)(lambda x, z, d: face(x, z, d + .009 + .0100 * (1 - abs((x - (x0 + x1) / 2) / (x1 - x0) * 2) ** 6) * (1 - abs((z - (z0 + z1) / 2) / (z1 - z0) * 2) ** 6) + .0004), box_of(x0 + .012, x1 - .012, z0 + .012, z1 - .034), LAMP, 0, 15, 5))
    # What the glass covers: a dark sheet, so that nobody looks into the nose past its rim.
    right.append(make("behind", [face(x, z, -.004) for x, z in box_of(x0 - .012, x1 + .012, z0 - .012, z1 + .012)], [[3, 2, 1, 0]], TIRE))
    for o in right[-1:]:
        if o.data.polygons[0].normal.y < 0:
            o.data.flip_normals()
    parts += both(right)


BERLIET = [([(72, 0), (215, 0), (215, 180), (134, 180), (134, 212), (72, 212)], [(116, 46), (168, 46), (168, 130), (116, 130)]),
           ([(240, 0), (386, 0), (386, 48), (298, 48), (298, 68), (388, 68), (388, 180), (240, 180)], [(292, 104), (332, 104), (332, 134), (292, 134)]),
           ([(413, 0), (476, 0), (476, 128), (518, 128), (518, 72), (578, 72), (578, 182), (499, 182), (482, 164), (470, 182), (413, 182)], None),
           ([(597, 0), (659, 0), (659, 226), (597, 226)], None), ([(680, 0), (742, 0), (742, 186), (680, 186)], None), ([(680, 198), (742, 198), (742, 228), (680, 228)], None),
           ([(768, 0), (938, 0), (938, 48), (832, 48), (832, 66), (940, 66), (940, 180), (768, 180)], [(822, 104), (874, 104), (874, 134), (822, 134)]),
           ([(966, 0), (1042, 0), (1042, 52), (1022, 52), (1022, 136), (1046, 136), (1046, 184), (1022, 184), (1022, 228), (1006, 228), (966, 188)], None)]


@badges.emblem
def berliet_word(place, w, h, metal=RIM, z=.0100):
    """The maker's name in its square letters, on a dark edge."""
    kx, kz = w / 974, h / 228
    out = []
    for outer, inner in BERLIET:
        loops = [[((x - 559) * kx, (y - 114) * kz) for x, y in loop] for loop in (outer, inner) if loop]
        out.append(badges.plate(place, loops, metal, z * .6, z))
        out.append(badges.plate(place, badges.grown(loops[0], .0025), TRIM, 0, z * .7))
    return out


@badges.emblem
def berliet_emblem(place, h, metal=RIM, z=.0100):
    """A ring with a stem above and an arrow below: the engine of 1895 seen from ahead, as the maker drew it since 1972."""
    k = h / 412
    at = lambda pts: [(x * k, (y + 26) * k) for x, y in pts]
    ring = lambda r, n=24: [(r * math.cos(a), r * math.sin(a)) for a in np.linspace(0, math.tau, n, False)]
    shapes = [[ring(125), ring(94)], [[(-51, 112), (51, 112), (51, 180), (-51, 180)], [(-15, 124), (15, 124), (15, 160), (-15, 160)]], [[(-130, -112), (0, -232), (130, -112)], [(-52, -138), (0, -186), (52, -138)]]]
    out = []
    for loops in shapes:
        out.append(badges.plate(place, [at(l) for l in loops], metal, z * .6, z))
        out.append(badges.plate(place, [at(l) for l in loops], TRIM, 0, z * .7))
    return out


def nose_parts(parts, skin):
    grille(parts)
    # The dark front of the frame between the grille and the bumper.
    parts += [box((0, 3.330, .700), (2.04, .040, .200), TRIM), box((0, 3.36, .775), (1.90, .05, .05), TIRE)]
    lid = lambda x, z: badges.spot(skin, FROM_FRONT, (x, z), lift=.0005)
    parts += berliet_word(lid(-.530, 1.432), .600, .118) + berliet_emblem(lid(-.910, 1.420), .200)
    plate_ = badges.Place(Vector((-.810, 3.402, 1.150)), (0, 1, 0))
    parts += [sign(plate_, badges.slab_of(.212, .046, .006), TRIM, -.006, .0060), sign(plate_, badges.slab_of(.204, .038, .004), RIM, .004, .0072), small(plate_, "770 KB", .0250, TRIM, .165, .0072, .0084, .03)]
    # Joints: around the bonnet's lid, and its two locks.
    at_ = on(skin, FROM_FRONT)
    parts += both([ribbon(skin, FROM_FRONT, [(1.040, 1.306), (1.040, 1.380), (1.040, 1.515), (1.040, 1.585), (1.038, 1.602)], .0070, TIRE, .0022, step=.05), ribbon(skin, FROM_FRONT, [(x, 1.6045) for x in np.linspace(1.038, 0, 9)], .0070, TIRE, .0026, step=.13, gap=.4),
                   turned([(-.002, .014), (.004, .013), (.007, .008), (.008, 0)], 12, CHROME, at_(.560, 1.560, 0), (0, 1, .3))])
    # Wipers: both rest towards the right of the truck.
    glass_ = on(slope(), FROM_FRONT)
    for hub, mid, a, b in (((.180, 1.655), (.640, 1.788), (.980, 1.768), (.400, 1.790)), ((-.640, 1.650), (-.180, 1.778), (.190, 1.762), (-.430, 1.776))):
        h = FROM_FRONT.shoot(skin, hub)
        parts.append(turned([(-.004, .017), (.012, .016), (.020, .012), (.024, 0)], 12, TIRE, h[0], h[1]))
        arm = [h[0] + h[1] * .018, glass_(hub[0] * .55 + mid[0] * .45, hub[1] * .50 + mid[1] * .50, .040), glass_(*mid, .030)]
        parts.append(lever([(p, w, .007) for p, w in zip(smooth_line(arm, 3), (.018, .017, .016, .014, .013, .012, .011))], (arm[2] - arm[0]).cross(Vector((0, 1, 0))).normalized(), Vector((0, 1, 0)), TIRE))
        blade = [glass_(a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, .012) for t in np.linspace(0, 1, 9)]
        parts += [tube(blade, .0055, TIRE, 6), tube([p + Vector((0, .012 - .009 * abs(2 * t - 1), 0)) for p, t in zip(blade[1:-1], np.linspace(0, 1, 7))], .0040, TRIM, 5)]
    # The lamp on the slanting corner: white over orange, in a black base.
    a, b = Vector((1.047, 3.394)), Vector((1.106, 3.205))
    along = (b - a).normalized()
    out = Vector((-along.y, along.x))
    out = out if out.x > 0 else -out
    c = a.lerp(b, .52)
    turn = math.atan2(along.y, along.x)
    m = Matrix.Translation((c.x + out.x * .016, c.y + out.y * .016, 1.020)) @ Matrix.Rotation(turn, 4, "Z")
    right = [box((0, 0, 0), (.098, .034, .172), TIRE, .010, 1)]
    way = 1 if (Matrix.Rotation(turn, 3, "Z") @ Vector((0, 1, 0))).xy.dot(out) > 0 else -1
    lens = lambda z0, z1, material: badges.marked(1)(box)((0, way * .024, (z0 + z1) / 2), (.082, .034, z1 - z0), material, .009, 1)
    right += [lens(-.077, .020, AMBER), lens(.022, .077, PRESSED)]
    for o in right:
        o.data.transform(m)
    parts += both(right)
    mirrors(parts, skin)
    bumper(parts)


def mirrors(parts, skin):
    """Large upright mirrors in a loop of black tube, from the corner of the roof to below the door's window. On the right a bright searchlight beside the screen."""
    side = on(skin, SIDE_R)
    a, e = side(2.930, 2.405, -.004), side(3.080, 1.700, -.004)
    b, c = Vector((1.345, 2.960, 2.235)), Vector((1.345, 2.985, 1.760))
    path = [a]
    for p, q, r in ((a, b, c), (b, c, e)):
        i, o = q + (p - q).normalized() * .055, q + (r - q).normalized() * .055
        path += [i * (1 - t) ** 2 + q * 2 * t * (1 - t) + o * t * t for t in np.linspace(0, 1, 3)]
    path.append(e)
    right = [badges.marked(1)(tube)(path, .0105, TIRE, 6), box(a + Vector((.016, 0, .004)), (.050, .085, .062), TIRE, .014, 1), box(e + Vector((.010, 0, -.004)), (.030, .080, .040), TIRE, .008, 1)]
    m, turn = Vector((1.320, 2.900, 2.005)), -.30
    spin_ = Matrix.Translation(m) @ Matrix.Rotation(turn, 4, "Z")
    ring_ = rounded(box_of(-.095, .095, -.180, .180), .032, 3)
    n = len(ring_)
    grow = lambda k: [(p[0] - math.copysign(k, p[0]), p[1] - math.copysign(k, p[1])) for p in ring_]
    vs = [spin_ @ Vector((p[0], y, p[1])) for k, y in ((.010, -.0215), (.001, -.0205), (0, .004), (.010, .020), (.045, .029)) for p in grow(k)]
    fs = [[j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i] for j in range(4) for i in range(n)] + [list(range(4 * n, 5 * n))]
    o = make("mirror", vs, fs, TRIM)
    if sum((p.center - m).dot(p.normal) for p in o.data.polygons) < 0:
        o.data.flip_normals()
    finish(o, 45)
    glass = make("glass", [spin_ @ Vector((p[0], -.0205, p[1])) for p in grow(.009)], [list(range(n))], REFLECTOR)
    if glass.data.polygons[0].normal.y > 0:
        glass.data.flip_normals()
    right += [o, glass, box(m + Vector((.020, .040, 0)), (.040, .050, .060), TRIM, .004, 1)]
    parts += both(right)
    lamp, look = Vector((1.035, 3.080, 2.365)), Vector((.12, 1, .02)).normalized()
    parts += [turned([(-.115, 0), (-.105, .036), (-.060, .070), (-.004, .082), (.010, .080), (.008, .073)], 16, CHROME, lamp, look),
              turned([(.006, .074), (0, 0)], 16, PRESSED, lamp, look), tube([lamp - look * .06 + Vector((0, 0, .06)), Vector((1.000, 2.960, 2.440)), Vector((.960, 2.900, 2.430))], .010, CHROME, 7)]


BLADE = [(1.044, 3.330), (1.044, 3.482), (1.030, 3.504), (.60, 3.508), (0, 3.510)]
PROFILE = [(.776, .050), (.774, .012), (.766, .002), (.752, 0), (.606, 0), (.592, .002), (.586, .012), (.584, .050)]


def front_bumper(level_=None):
    o = wrap(plan(BLADE, 0), PROFILE if not level_ else [PROFILE[i] for i in (0, 3, 4, 7)], PLATE)
    if not level_:
        finish(o, 40)
    return o


def bumper(parts):
    blade = front_bumper()
    parts.append(blade)
    own = Skin(blade)
    at = on(own, FROM_FRONT)
    slot = rounded(box_of(-.135, .135, .632, .736), .018, 4)
    parts += [patch("slot", own, FROM_FRONT, slot, TIRE, .0012, .10), ribbon(own, FROM_FRONT, slot, .0070, PLATE, .0018, True, .05, .0024), tube([at(-.028, .632, .004), at(-.028, .736, .004)], .010, TRIM, 6)]
    for x in (-.46, .40):
        for z in (.640, .722):
            parts.append(turned([(-.002, .0130), (.0028, .0120), (.0055, .0070), (.0060, 0)], 10, PLATE, at(x, z, 0), (0, 1, 0)))
    parts += plate_of(badges.Place(at(.755, .682, .009), (0, 1, 0)), .500, .108)
    # Fog lamps hang below it, on brackets.
    right = []
    for z, d, size, m, r in ((.505, 0, (.190, .070, .100), TRIM, .014), (.505, .038, (.168, .016, .078), LAMP, .006)):
        right.append((badges.marked(1)(box) if m == LAMP else box)((.785, 3.400 + d, z), size, m, r, 1))
    right.append(box((.785, 3.390, .570), (.040, .030, .060), TRIM))
    parts += both(right)


@badges.marked(1)
def plate_of(place, w, h):
    """The brigade's own number plate, white on black: the kind of engine and its number."""
    return [badges.plate(place, badges.slab_of(w, h, .008), TIRE, -.004, .0010), badges.stroke(place, badges.slab_of(w - .010, h - .010, .006), .0030, PLATE, .0008, .0018, True), badges.word(place, PLATE_TEXT, h * .60, PLATE, w * .66, .0008, .0022, .012)]


# --- The podium ----------------------------------------------------------------------------------
W, DECK, SILL, TAIL_Y = 1.245, 1.238, .395, -4.190
ARCH_B = [(-1.600, .385), (-1.865, 1.005), (-1.890, 1.040), (-1.945, 1.060), (-2.200, 1.064), (-2.455, 1.060), (-2.510, 1.040), (-2.535, 1.005), (-2.870, .385)]
SHUTTERS = [(-3.650, -3.053, .420, 1.090), (-1.444, -.857, .410, 1.065)]
JACKS = (-3.905, -.170)
NOTCH = (-.730, -.410)          # the gap with a step in it, on the right


def around(level_=None):
    """Its outline from above, against the clock."""
    half = [(1.10, .870), (W, .660)] + ([(W, TAIL_Y)] if level_ else [tuple(p) for p in bend((W, TAIL_Y + .2), (W, TAIL_Y), (W - .2, TAIL_Y), .030, 4)])
    return [(-x, y) for x, y in half] + half[::-1]


def podium(parts):
    hull = prism(around(), "z", SILL, DECK, PAINT)
    skin = Skin(hull)
    blacken(hull, lambda c, n, z: n.z < -.6)
    cuts = both([pocket(skin, SIDE_R, box_of(*s), .020, TRIM, .5) for s in SHUTTERS]) + [pocket(skin, SIDE_R, [(.340 + .055 * math.cos(a), .955 + .115 * math.sin(a)) for a in np.linspace(0, math.tau, 18, False)], .10, TIRE, .2)]
    cuts += both([pocket(skin, FROM_BACK, rounded(box_of(.722, .778, .860, 1.130), .027, 5), .08, TIRE, .2)]) + well(ARCH_B, .60)
    cuts += [box((s * 1.15, y, .43), (.52, .300, .310), TRIM) for s in SIDES for y in JACKS] + [box((1.06, sum(NOTCH) / 2, .90), (.52, NOTCH[1] - NOTCH[0], 1.40), PAINT)]
    carve(hull, cuts)
    flat_panels(hull)
    parts.append(hull)
    right = []
    # Roller shutters of bright slats, each with its bar to pull at.
    for y0, y1, z0, z1 in SHUTTERS:
        n = 16
        rows = []
        for i in range(n):
            z = z0 + (z1 - z0) * i / n
            rows += [[Vector((W - .013 + d, y, z + h * (z1 - z0) / n)) for y in (y0 + .012, y1 - .012)] for h, d in ((.02, 0), (.20, .005), (.80, .005), (.98, 0))]
        o = sheet(rows, RIM, (-1, 0, 0))
        finish(o, 60)
        right += [o, sweep(skin, SIDE_R, rounded(box_of(y0, y1, z0, z1), .004, 1), [(-.010, -.001), (-.010, .004), (.008, .004), (.010, -.016)], RIM, True, .7)]
        right += [badges.marked(1)(box)((W + .008, (y0 + y1) / 2, z0 + .045), (.018, .150, .022), RIM, .005, 1)] + [box((W, (y0 + y1) / 2 + d, z0 + .045), (.020, .016, .020), RIM) for d in (-.06, .06)]
    # A bright bead around the wheel arch, flaps behind the wheels, the jacks with their feet drawn up.
    line = rounded([(p[0], p[1]) for p in ARCH_B], .02, 1)
    pts = [Vector((W + .001, p[0], p[1])) for p in ARCH_B]
    right.append(badges.marked(1)(tube)(pts, .0105, RIM, 6))
    right.append(sheet([[Vector((x, p[0], p[1])) for x in (.600, W - .01)] for p in ARCH_B], TRIM, (0, 0, 1)))
    right.append(box((1.00, -2.905, .400), (.42, .010, .360), TIRE, .002, 1))
    for y in JACKS:
        right += [box((1.080, y, .475), (.110, .110, .235), TRIM, .008, 1), box((1.120, y, .345), (.200, .240, .026), TRIM, .004, 1), box((1.226, y, .400), (.022, .250, .270), SLATE, .003, 1)]
    # Lamps and reflectors on the side.
    right += [turned([(0, .030), (.006, .029), (.009, .022), (.010, 0)], 14, ORANGE, (W, -.780, 1.010), (1, 0, 0)), badges.marked(1)(box)((W + .008, -3.960, 1.110), (.018, .040, .090), RED, .006, 1)]
    parts += both([o for o in right if o])
    deck(parts)
    tail(parts, skin)
    # The step in the gap, with a toothed edge.
    c = sum(NOTCH) / 2
    parts += [box((1.020, c, .418), (.420, NOTCH[1] - NOTCH[0], .030), RIM, .003, 1), box((1.232, c, .420), (.012, NOTCH[1] - NOTCH[0], .050), RIM, .002, 1)] + studs((.830, 1.220), (NOTCH[0] + .01, NOTCH[1] - .01), .4335, .070)
    return skin


def deck(parts, level_=None):
    """The top of the podium, of chequer plate with a bright edge. On the right it leaves out the gap with the step."""
    left = [(-W, TAIL_Y), (-W, .660), (-1.10, .870)]
    right = [(1.10, .870), (W, .660), (W, NOTCH[1]), (.80, NOTCH[1]), (.80, NOTCH[0]), (W, NOTCH[0]), (W, TAIL_Y)]
    ring_ = left + right
    v, _, f, *_ = delaunay_2d_cdt([Vector(p) for p in ring_], [(i, (i + 1) % len(ring_)) for i in range(len(ring_))], [], 1, 1e-7)
    o = make("deck", [Vector((p.x, p.y, DECK + .008)) for p in v], [list(t) for t in f], ALU)
    if sum(p.normal.z for p in o.data.polygons) < 0:
        o.data.flip_normals()
    parts.append(o)
    pts = [Vector(p) for p in ring_]
    n, rows = len(pts), []
    turning = sum(a.cross(b) for a, b in zip(pts, pts[1:] + pts[:1]))
    for i, p in enumerate(pts):
        a, b = (p - pts[i - 1]).normalized(), (pts[(i + 1) % n] - p).normalized()
        q = Vector((a.y + b.y, -a.x - b.x)) * (1 if turning > 0 else -1)
        q = q / max(q.dot(Vector((a.y, -a.x)) * (1 if turning > 0 else -1)), .3)
        rows.append([Vector((p.x + q.x * d, p.y + q.y * d, z)) for d, z in ((.0015, DECK - .040), (.0075, DECK - .040), (.0075, DECK + .010), (-.004, DECK + .012), (-.030, DECK + .011))])
    edge = sheet(rows + rows[:1], RIM, (0, 0, -1))
    parts.append(badges.marked(1)(lambda: edge)() if not level_ else edge)
    if level_:
        return
    parts += studs((-W + .03, W - .03), (TAIL_Y + .03, -3.20), DECK + .008, .115) + studs((-W + .03, -.95), (-3.20, .62), DECK + .008, .115) + studs((1.0, W - .03), (-3.20, -.76), DECK + .008, .115) + studs((.70, W - .03), (-.38, .62), DECK + .008, .115) + studs((-.90, .66), (-.60, .62), DECK + .008, .130)
    # It fills the hollow in the back of the cab, too.
    parts.append(box((0, .925, 1.020), (NICHE * 2 - .01, .118, .420), PAINT))


def tail(parts, skin):
    look = Vector((0, -1, 0))
    at = lambda x, z, d=0.0: Vector((x, TAIL_Y - d, z))
    parts += plate_of(badges.Place(at(0, 1.045, .004), look), .500, .108)
    parts += [tube([at(-.16, 1.122, .030), at(.16, 1.122, .030)], .010, TRIM, 6), box(at(0, 1.122, .012), (.24, .040, .010), TRIM)]
    right = []
    # Two upright slots with a red lever each, through which the beams of the jacks are locked.
    ring_ = rounded(box_of(.722, .778, .860, 1.130), .027, 5)
    right.append(ribbon(skin, FROM_BACK, ring_, .016, RIM, .0025, True, .05, .0020))
    right.append(badges.marked(1)(tube)([at(.750, .985, -.090), at(.750, .985, .050), at(.815, .965, .075), at(.865, .950, .080)], .011, PAINT, 6))
    # Lamps: an upright block of three, a square one for the fog and reversing, and a round reflector below.
    right.append(box((1.125, TAIL_Y - .012, .750), (.120, .024, .262), TIRE, .008, 1))
    for z0, z1, m in ((.792, .872, AMBER), (.706, .786, TAIL), (.628, .700, PRESSED)):
        lens = [[at(1.125 + (.050 - e) * a, z, .022 + d) for a, d in ((-1, 0), (-.94, .014), (0, .020), (.94, .014), (1, 0))] for z, e in ((z0, .004), (z0 + .006, 0), ((z0 + z1) / 2, 0), (z1 - .006, 0), (z1, .004))]
        o = badges.marked(1)(sheet)(lens, m, (0, 1, 0))
        finish(o, 50)
        right.append(o)
    right += [box((.965, TAIL_Y - .010, .742), (.150, .020, .106), TIRE, .008, 1), badges.marked(1)(box)((.965, TAIL_Y - .022, .742), (.130, .022, .086), RED, .008, 1)]
    c = at(1.150, .560, 0)
    right += [turned([(-.002, .046), (.006, .046), (.010, .042)], 16, TIRE, c, look), badges.marked(1)(turned)([(.006, .042), (.012, .036), (.014, 0)], 16, RED, c, look)]
    parts += both(right)
    # The white beam, and before it a short ladder that folds down to climb the podium.
    parts.append(box((0, TAIL_Y - .032, .485), (2 * W, .060, .090), PLATE, .008, 2))
    x0, x1, y = -.840, .980, TAIL_Y - .165
    for z in (.800, .492):
        parts.append(badges.marked(1)(box)(((x0 + x1) / 2, y, z), (x1 - x0, .060, .034), RIM, .008, 1))
    for x in (-.60, -.215, .170, .555):
        parts.append(tube([(x, y, .492), (x, y, .800)], .0130, STEEL, 6))
    for x in (-.40, .42):
        parts.append(box((x, TAIL_Y - .075, .640), (.050, .160, .050), TRIM, .006, 1))
        parts.append(tube([(x, y + .02, .52), (x, y + .02, .78)], .014, TRIM, 6))
    parts.append(tube([(-.10, y + .01, .81), (-.08, y + .02, .900), (.32, y + .02, .880), (.36, y + .01, .81)], .0085, RIM, 6))
    parts += [tube([(0, TAIL_Y + .10, .40), (0, TAIL_Y - .10, .40)], .028, TRIM, 10), turned([(-.004, .028), (-.004, .050), (.020, .050), (.030, .030), (.030, 0)], 12, TRIM, (0, TAIL_Y - .10, .40), look)]


# --- The turntable ---------------------------------------------------------------------------------
PIVOT = -2.350                      # around which it turns
FOOT = (-3.720, 2.800)               # around which the ladder rises


def hood(level_=None):
    """The red cover of the pumps ahead of the ladder's foot. Its front is a prow, its lid rises to the rear, and on its right half stands a raised cover with a black mouth, through which the rams come up."""
    half = [(.560, -2.820), (.560, -1.250), (.085, -.775)]
    ring_ = half + [(-x, y) for x, y in half[::-1]]
    top = lambda y: 1.905 + .075 * max(-1.25 - y, 0) / 1.57
    n = len(ring_)
    vs = [Vector((x, y, 1.300)) for x, y in ring_] + [Vector((x, y, top(y))) for x, y in ring_]
    o = make("hood", vs, [[i, (i + 1) % n, n + (i + 1) % n, n + i] for i in range(n)] + [list(range(n))[::-1], [n + i for i in range(n)]], PAINT)
    out = [o]
    if level_:
        out.append(prism([(-2.60, 1.94), (-1.40, 1.92), (-1.55, 2.10), (-2.60, 2.11)], "x", -.20, .44, PAINT))
        return out
    finish(o, 5)
    # The lid lies on it with a brim that is folded down.
    brim = [(x * 1.028, y + (.016 if y > -2.8 else 0)) for x, y in ring_]
    rows = [[Vector((x, y, top(y) + dz)) for x, y in brim] for dz in (-.040, -.036)]
    rows.append([Vector((x, y, top(y) + .006)) for x, y in brim])
    rows.append([Vector((x * .985, y - (.008 if y > -2.8 else 0), top(y) + .012)) for x, y in brim])
    k = len(brim)
    vs = [p for r in rows for p in r]
    lid = make("lid", vs, [[j * k + i, j * k + i + 1, (j + 1) * k + i + 1, (j + 1) * k + i] for j in range(3) for i in range(k - 1)] + [[3 * k + i for i in range(k)]], PAINT)
    finish(lid, 5)
    out.append(lid)
    # The raised cover.
    foot = [(.548, -2.75), (.548, -1.33), (.300, -1.075), (-.260, -1.60), (-.300, -2.75)]
    head = [(.420, -2.75), (.420, -1.58), (.300, -1.470), (-.120, -1.86), (-.150, -2.75)]
    vs = [Vector((x, y, top(y) + .010)) for x, y in foot] + [Vector((x, y, 2.112)) for x, y in head]
    o = make("cover", vs, [[i, i + 1, 6 + i, 5 + i] for i in range(4)] + [[5, 6, 7, 8, 9]], PAINT)
    finish(o, 5)
    out.append(o)
    mouth = [(.350, -2.70), (.350, -1.62), (.285, -1.560), (-.060, -1.88), (-.090, -2.70)]
    out += [make("mouth", [Vector((x, y, 2.1145)) for x, y in mouth], [[0, 1, 2, 3, 4]], TIRE), badges.marked(1)(prism)([(-1.500, 2.105), (-1.760, 2.300), (-1.840, 2.300), (-1.840, 2.270), (-1.780, 2.260), (-1.580, 2.105)], "x", .300, .335, PAINT)]
    for o in out:
        if o.data.polygons and o.name.startswith("mouth") and o.data.polygons[0].normal.z < 0:
            o.data.flip_normals()
    # A small black funnel on a stem before it.
    out += [tube([(.020, -1.000, 1.90), (.020, -1.000, 2.010)], .010, TIRE, 6), badges.marked(1)(turned)([(-.030, 0), (-.030, .016), (.030, .042), (.046, .044), (.046, .034), (.030, 0)], 12, TIRE, (.020, -1.000, 2.035), (0, 0, 1))]
    return out


def turntable(parts, level_=None):
    """The hood of the pumps ahead, the fork that carries the ladder, its raising frame with two rams, and the operator's place on the left."""
    parts += hood(level_)
    n = 24 if not level_ else 8
    if level_ != "tiny":
        parts.append(turned([(0, .860), (.075, .860), (.075, 0)], n, TRIM, (0, PIVOT, DECK), (0, 0, 1)))
    # The fork: two plates that carry the axle of the ladder.
    fork = [(-2.600, 1.330), (-2.640, 1.960), (-3.180, 2.600), (-3.640, 2.640), (-3.900, 2.420), (-4.020, 1.330)]
    for s in SIDES:
        parts.append(prism(fork, "x", s * .500, s * .600, PAINT))
    parts.append(box((0, -3.30, 1.360), (1.70, 1.44, .060), PAINT, 0 if level_ else .008, 1))
    frame = [(-3.980, 2.360), (-3.300, 2.330), (-2.650, 2.385), (-1.850, 2.600), (-1.750, 2.645), (-3.980, 2.645)]
    parts.append(prism(frame, "x", -.415, .415, PAINT))
    parts.append(prism([(-2.700, 2.375), (-1.150, 2.360), (-.860, 2.380), (-.480, 2.520), (-.480, 2.630), (-2.700, 2.630)], "x", -.280, .280, PAINT))
    parts.append(prism([(-4.070, 2.440), (-3.980, 2.270), (-3.420, 2.270), (-3.420, 2.700), (-4.070, 2.700)], "x", -.492, .492, PAINT))
    # What closes the fork below: a sheet with a wide opening above it.
    low = [(-.500, 1.350), (.500, 1.350), (.500, 2.270), (.452, 2.120), (.380, 1.860), (.300, 1.740), (-.250, 1.720), (-.340, 1.780), (-.440, 2.080), (-.500, 2.270)]
    if not level_:
        parts.append(prism(low, "y", -3.985, -3.940, PAINT))
    if level_:
        parts += [box((0, -3.960, 1.555), (1.00, .04, .41), PAINT), box((0, -3.900, 2.020), (1.00, .04, .52), TRIM)]
        parts.append(box((-.80, -3.52, 1.670), (.44, 1.02, .460), PAINT))
        parts.append(box((-.80, -3.83, 2.270), (.44, .14, .50), SEAT))
        parts.append(box((.980, -2.680, 1.850), (.40, 1.00, .90), STEEL))
        parts.append(turned([(-.125, 0), (-.125, RADIUS), (.125, RADIUS), (.125, .31)], 10 if level_ == "far" else 7, TIRE, (1.02, -1.690, 1.830), (1, 0, 0)))
        parts.append(turned([(0, .31), (-.05, 0)], 8 if level_ == "far" else 6, PAINT, (1.13, -1.690, 1.830), (1, 0, 0)))
        if level_ == "far":
            parts.append(box((-.80, -3.33, 2.72), (.36, .06, .58), TRIM))
        return
    # The bright cradle under the ladder's foot, with its rivets, and the ears of the axle.
    parts.append(box((0, -2.890, 2.668), (.800, 2.260, .050), RIM, .004, 1))
    right = [box((.402, -2.600, 2.655), (.012, 1.660, .100), RIM, .002, 1)]
    for y in np.arange(-3.34, -1.80, .16):
        right.append(badges.marked(2)(turned)([(0, .0085), (.003, .0065), (.004, 0)], 6, TRIM, (.408, float(y), 2.632), (1, 0, 0)))
    right += [turned([(-.045, 0), (-.045, .095), (.045, .095), (.052, 0)], 14, PAINT, (.400, *FOOT), (1, 0, 0)), prism([(-3.860, 2.60), (-3.580, 2.60), (-3.625, 2.81), (-3.815, 2.81)], "x", .360, .440, PAINT)]
    parts += both(right)
    # The rams, close together in the shade below the frame.
    for x in (.020, .240):
        a, b = Vector((x, -2.560, 1.900)), Vector((x, -1.960, 2.500))
        m = a.lerp(b, .58)
        parts += [tube([a, m], .080, PAINT, 12), tube([m, m + (b - a).normalized() * .03], .088, PAINT, 12), tube([m, b], .046, CHROME, 10)]
    # Behind: the rail one holds on to, and what hangs in the dark between the plates.
    y = -4.070
    parts += [tube([(-.225, y - .000, 2.540), (-.225, y - .046, 2.540), (.225, y - .046, 2.540), (.225, y - .000, 2.540)], .0125, RIM, 7), box((0, -3.40, 1.80), (.98, .12, .96), TRIM), turned([(-.505, .13), (.505, .13)], 14, TRIM, (0, -3.62, 2.02), (1, 0, 0))]
    parts += [tube([(x, -3.74, 1.60), (x + .04, -3.80, 1.90), (x - .03, -3.74, 2.32)], .016, m_, 6) for x, m_ in ((-.24, TIRE), (-.12, SLATE), (.16, TIRE), (.29, TIRE))]
    # The winch's drum ahead.
    parts += [turned([(-.075, 0), (-.075, .088), (.075, .088), (.080, .070), (.060, .062), (.060, 0)], 18, PAINT, (.440, -1.300, 2.235), (1, .25, 0)), box((.34, -1.42, 2.27), (.10, .26, .07), PAINT, .006, 1), box((.360, -1.58, 2.170), (.060, .060, .160), PAINT), box((.360, -1.36, 2.150), (.050, .050, .170), PAINT)]
    # Lamps, plugs and joints on the sides of the hood.
    parts += [turned([(0, .034), (.006, .033), (.010, .026), (.011, 0)], 14, m_, (-.560, y_, z_), (-1, 0, 0)) for y_, z_, m_ in ((-1.42, 1.80, SLATE), (-1.57, 1.83, TRIM), (-1.73, 1.81, SLATE), (-1.91, 1.81, SLATE), (-2.11, 1.76, TRIM), (-1.51, 1.65, TRIM))]
    parts += [turned([(0, .024), (.008, .023), (.010, 0)], 12, ORANGE, (.560, y_, z_), (1, 0, 0)) for y_, z_ in ((-1.42, 1.79), (-1.56, 1.44))] + [box((.563, -1.40, 1.43), (.008, .20, .020), TRIM, .003, 1)]
    operator(parts)
    basket(parts)
    spare(parts)


def operator(parts):
    """The seat on the left, over a console with chamfered corners, its levers, and a red hood with a mirror beside the ladder."""
    con = prism([(-.560, 1.880), (-1.020, 1.880), (-1.020, 1.640), (-.900, 1.440), (-.560, 1.440)], "y", -4.020, -3.080, PAINT)
    cut(con, [prism([(-4.10, 1.30), (-3.80, 1.30), (-4.10, 1.66)], "x", -1.2, -.5, PAINT), prism([(-3.00, 1.30), (-3.32, 1.30), (-3.00, 1.62)], "x", -1.2, -.5, PAINT)])
    finish(con, 5)
    parts.append(con)
    parts += [box((-1.024, -3.62, 1.80), (.006, .030, .090), PLATE, .001, 1), box((-.800, -3.012, 1.760), (.250, .154, .230), TRIM, .010, 1), box((-.790, -2.93, 1.545), (.330, .420, .022), TRIM, .004, 1)]
    for i in range(5):
        x = -.895 + .047 * i
        parts += [tube([(x, -3.010, 1.86), (x, -2.985, 1.955)], .0055, CHROME, 5), turned([(-.010, .008), (0, .015), (.014, .011), (.018, 0)], 8, TIRE, (x, -2.983, 1.955), (0, .2, 1))]
        parts.append(turned([(0, .013), (.012, .012), (.014, 0)], 8, RIM, (x, -2.935, 1.70), (0, 1, 0)))
    # The seat.
    parts += [box((-.790, -3.560, 1.985), (.460, .440, .110), SEAT, .030, 2), box((-.790, -3.830, 2.270), (.440, .105, .500), SEAT, .034, 2, rot=(.16, 0, 0)), box((-.790, -3.580, 1.905), (.30, .30, .06), TRIM)]
    parts += [tube([(-.790 + s * .245, -3.80, 2.10), (-.790 + s * .245, -3.50, 2.12)], .014, TRIM, 6) for s in SIDES]
    # The hood and the mirror.
    parts += [prism([(-3.415, 2.985), (-2.730, 2.930), (-2.730, 2.945), (-3.415, 3.035)], "x", -.960, -.640, PAINT), box((-.630, -3.390, 2.700), (.070, .055, .620), PAINT, .004, 1), prism([(-3.415, 2.985), (-3.415, 2.800), (-3.395, 2.800), (-2.950, 2.950)], "x", -.660, -.645, PAINT)]
    m = Matrix.Translation((-.810, -3.230, 2.690)) @ Matrix.Rotation(-.62, 4, "Z")
    shell_ = box((0, 0, 0), (.330, .045, .500), TRIM, .014, 2)
    pane = make("glass", [Vector((x, -.0235, z)) for x, z in box_of(-.140, .140, -.225, .225)], [[0, 1, 2, 3]], REFLECTOR)
    if pane.data.polygons[0].normal.y > 0:
        pane.data.flip_normals()
    for o in (shell_, pane):
        o.data.transform(m)
    parts += [shell_, pane]
    parts += [turned([(-.080, 0), (-.070, .040), (-.030, .072), (.020, .078), (.050, .070), (.060, 0)], 14, TIRE, (-.470, -2.080, 2.560), (0, 1, 0)), tube([(-.47, -2.10, 2.62), (-.40, -2.10, 2.70)], .012, TRIM, 6)]


def basket(parts):
    """The fireman's stand on the right, of galvanised sheet: a ladder up to it, a desk with two sticks, and the hoops that lead onto the big ladder."""
    x0, x1, ya, yb, z0 = .780, 1.180, -3.180, -2.175, 1.400
    parts += [prism([tuple(p) for p in rounded([(x0, ya), (x1, ya), (x1, yb), (x0, yb)], .06, 3)], "z", z0, 2.300, STEEL), box(((x0 + x1) / 2, (ya + yb) / 2, 2.305), (x1 - x0 + .010, yb - ya + .010, .020), RIM, .003, 1)]
    parts += [box((.965, -3.480, 1.395), (.42, .62, .030), PAINT, .004, 1)]
    r = .0145
    top, low = 2.580, 1.420
    bars = [[(1.160, -3.760, low), (1.160, -3.760, top)], [(.820, -3.760, low), (.820, -3.760, top)], [(1.170, -3.200, low), (1.170, -3.200, top)], [(1.175, -2.095, low), (1.175, -2.095, 2.520)], [(.800, -2.095, 2.30), (.800, -2.095, 2.520)],
            [(.820, -3.760, top), (1.160, -3.760, top), (1.170, -3.200, top), (1.175, -2.095, 2.520), (.800, -2.095, 2.520)], [(1.185, -3.19, 1.860), (1.185, -2.10, 1.860)], [(1.160, -3.760, 1.98), (1.170, -3.200, 1.98)]]
    bars += [[(.820, -3.760, z), (1.160, -3.760, z)] for z in (1.500, 1.785, 2.070, 2.355)]
    # What steadies the ladder's foot.
    bars += [[(.98, -3.170, 2.300), (.98, -3.200, 2.560), (.62, -3.560, 2.960), (.405, -3.800, 3.190)], [(.99, -2.950, 2.300), (.99, -2.950, 2.540), (.66, -3.230, 2.860), (.410, -3.420, 3.020)], [(.80, -2.50, 2.300), (.80, -2.50, 2.52), (.62, -2.72, 2.84), (.41, -2.92, 3.17)]]
    parts += [badges.marked(1)(tube)(b, r, RIM, 6) for b in bars]
    parts += [box((.975, -2.780, 2.375), (.300, .460, .110), SLATE, .012, 1), box((.975, -2.780, 2.330), (.340, .560, .030), TRIM, .004, 1)]
    for y in (-2.90, -2.66):
        parts += [turned([(0, .034), (.020, .028), (.040, .012), (.085, .010)], 10, TIRE, (.975, y, 2.425), (0, 0, 1)), turned([(-.018, 0), (-.012, .018), (.012, .020), (.024, 0)], 10, TIRE, (.975, y, 2.525), (0, 0, 1))]
    parts += [turned([(0, .080), (.010, .085), (.030, .070), (.034, 0)], 16, TIRE, (x1 + .001, -2.90, 1.93), (1, 0, 0))]
    # Hoops of black tube.
    for y, line in ((-4.000, [(.400, 3.215), (.620, 3.175), (1.120, 3.085), (1.215, 3.040), (1.245, 2.950), (1.245, 2.760), (1.215, 2.690), (1.030, 2.590)]), (-3.150, [(.400, 3.235), (.560, 3.215), (.850, 3.130), (.930, 3.080), (.950, 2.990), (.935, 2.800), (.890, 2.690), (.790, 2.560)])):
        parts.append(badges.marked(1)(tube)([(x, y + (.10 if x < .5 else 0), z) for x, z in line], .0125, TIRE, 7))


def spare(parts):
    """The spare wheel stands on the right."""
    c = Vector((1.020, -1.690, DECK + .115 + RADIUS))
    m = Matrix.Translation(c)
    o = wheel(False, True)
    o.name = "spare"
    o.data.transform(m)
    parts += [o, box((.86, c.y, 1.80), (.10, .24, 1.02), TRIM, .010, 1), box((1.0, c.y, DECK + .060), (.30, .34, .110), TRIM, .010, 1)]


# --- The ladder --------------------------------------------------------------------------------------
# Four sections, one inside the other: half width, foot and head of the sides, from where to where.
SECTIONS = [(.380, 2.695, 3.228, -4.000, 4.330), (.326, 2.748, 3.206, -3.950, 4.385), (.276, 2.800, 3.184, -3.900, 4.440), (.228, 2.850, 3.162, -3.850, 4.820)]


class Bars:
    """Many straight bars in one light piece, without the ends that nobody sees."""

    def __init__(self):
        self.vs, self.fs = [], []

    def add(self, a, b, w, h, side=(1, 0, 0), n=4):
        a, b = Vector(a), Vector(b)
        t = (b - a).normalized()
        s = Vector(side)
        s = (s - t * s.dot(t)).normalized()
        u = t.cross(s)
        ring_ = [(1, 1), (-1, 1), (-1, -1), (1, -1)] if n == 4 else [(1.1, .8), (-1.1, .8), (0, -1.2)]
        j = len(self.vs)
        self.vs += [p + s * (x * w / 2) + u * (z * h / 2) for p in (a, b) for x, z in ring_]
        self.fs += [[j + k, j + (k + 1) % n, j + n + (k + 1) % n, j + n + k] for k in range(n)]

    def done(self, material):
        return make("bars", self.vs, self.fs, material)


def lattice(level_=None):
    """The sides of zigzag bars between two rails, and the rungs."""
    out = []
    for i, (w, z0, z1, y0, y1) in enumerate(SECTIONS):
        if level_ and i in (1, 2):
            continue
        bars, n = Bars(), 4 if not level_ and i == 0 else 3
        count_ = 14 if not level_ or level_ == "far" and i == 0 else 10 if i == 0 else 0
        pitch = (y1 - y0) / max(count_, 1)
        thin = 1 if i == 0 else .82
        for s in SIDES:
            x = s * w
            bars.add((x, y0, z1), (x, y1, z1), .040 * thin, .044 * thin, n=4)
            bars.add((x, y0, z0 + .018), (x, y1, z0 + .018), .046 * thin, .042, n=4)
            if i == 0 and not level_:
                bars.add((x * .985, y0, z0 + .066), (x * .985, y1, z0 + .066), .036, .030)
            for k in range(count_):
                y = y0 + (k + .5) * pitch
                for d in SIDES:
                    bars.add((x, y + d * .016, z1 - .012), (x, y + d * pitch * .46, z0 + .055), .026 * thin, .036 * thin * (1 if not level_ else 1.25), n=n)
        if level_ != "tiny" and (i == 0 or not level_):
            step = .300 if not level_ else .90
            for k in range(int((y1 - y0) / step)):
                y = y0 + (k + .6) * step
                bars.add((-w, y, z0 + .030), (w, y, z0 + .030), .030, .024, (0, 0, 1), n)
        out.append(bars.done(RIM if i == 0 else STEEL))
    return [badges.marked(2 if i == 2 else 1)(lambda o=o: o)() for i, o in enumerate(out)] if not level_ else out


def ladder(parts):
    parts += lattice()
    # The faces of the four heads, each with the steps in which the next one slides.
    for (w, z0, z1, y0, y1), t in zip(SECTIONS, (.028, .024, .024, .030)):
        shape = mirror_x([(0, z0 - .030), (w - .070, z0 - .030), (w + .018, z0 + .036), (w + .018, z0 + .096), (w - .030, z0 + .096), (w - .062, z0 + .046), (0, z0 + .046)])
        parts.append(badges.marked(1)(prism)([p[:2] for p in shape], "y", y1, y1 + t, RIM))
        for s in SIDES:
            parts.append(badges.marked(1)(box)((s * w, y1 - .012, (z0 + z1) / 2), (.030, .036, z1 - z0), RIM))
    right = [turned([(-.016, 0), (-.016, .110), (.016, .110), (.016, .028), (.026, 0)], 16, RIM, (.420, 3.930, 2.830), (1, 0, 0)), turned([(-.012, 0), (-.012, .078), (.012, .078), (.012, 0)], 12, TIRE, (.402, 3.620, 3.040), (1, 0, 0)), prism([(3.52, 3.065), (3.86, 3.075), (3.86, 3.010), (3.52, 3.005)], "x", .404, .412, RIM)]
    # A blue lamp on a bracket on either side.
    c = Vector((.500, 3.060, 2.742))
    right += [box(c + Vector((-.020, .06, -.010)), (.190, .420, .014), RIM, .003, 1), turned([(0, .066), (.036, .066), (.040, .060)], 12, TIRE, c, (0, 0, 1)), badges.marked(1)(turned)([(.036, .060), (.120, .058), (.178, .051), (.194, .034), (.196, 0)], 12, BEACON, c, (0, 0, 1)), box((.452, 3.32, 2.800), (.10, .110, .060), RIM, .004, 1)]
    # Hooks at the very top of the ladder, on which it is hung or a hose is laid.
    y = SECTIONS[3][4]
    for z in (3.060, 2.840):
        right.append(prism([(y, z - .060), (y + .110, z - .050), (y + .135, z + .010), (y + .120, z + .055), (y + .100, z + .052), (y + .102, z + .010), (y + .075, z - .004), (y + .062, z + .055), (y, z + .055)], "x", .206, .232, RIM))
    # White boxes, cables and the pipe along the lower rail.
    right += [box((.416, -2.480, 2.835), (.050, .090, .210), PLATE, .010, 1), tube([(.415, -2.62, 2.84), (.425, -2.60, 2.74), (.425, -2.52, 2.70), (.415, -2.46, 2.74)], .010, TIRE, 6)]
    parts += both(right)
    parts.append(tube([(.404, -2.20, 2.820), (.402, -2.05, 2.775), (.402, -1.60, 2.775), (.402, .60, 2.775)], .011, TRIM, 6))
    parts.append(tube([(.405, 3.36, 3.16), (.430, 3.44, 3.00), (.420, 3.38, 2.80), (.405, 3.20, 2.73)], .009, TIRE, 6))
    parts += [prism([(4.03, 2.665), (4.11, 2.665), (4.105, 2.50), (4.07, 2.465), (4.035, 2.50)], "x", -.014, .014, RIM), box((0, 4.030, 2.690), (.050, .150, .070), RIM), turned([(-.016, .020), (.016, .020), (.016, 0)], 10, TIRE, (0, 4.07, 2.51), (1, 0, 0))]
    # Drums with cable at its foot: white discs, red between them.
    for x, y, z in ((-.560, -3.990, 3.000), (.585, -3.930, 2.985)):
        parts += [turned([(-.060, 0), (-.060, .146), (.060, .146), (.060, 0)], 16, PLATE, (x, y, z), (1, 0, 0)), turned([(-.057, .140), (-.054, .152), (.054, .152), (.057, .140)], 16, PAINT, (x, y, z), (1, 0, 0))]
        parts += [turned([(-.064, 0), (-.064, .040), (.064, .040), (.064, 0)], 12, TIRE, (x, y, z), (1, 0, 0)), box((x * .84, y + .02, z - .02), (abs(x) * .34, .040, .050), RIM, .004, 1)]
    # Where the cable runs in at the rear, and the plate that ties both sides together there.
    parts += [box((0, -4.000, 2.905), (.80, .030, .050), RIM, .004, 1), box((-.408, -3.955, 2.860), (.022, .090, .330), RIM), box((.408, -3.955, 2.860), (.022, .090, .330), RIM), box((0, -3.985, 3.215), (.76, .040, .034), RIM, .004, 1), tube([(-.12, -4.0, 2.90), (-.12, -4.03, 3.05), (-.10, -3.9, 3.14)], .008, TIRE, 5), tube([(.14, -4.0, 2.90), (.14, -4.03, 3.02), (.12, -3.9, 3.12)], .008, TIRE, 5)]
    # It lies on a cradle on the roof of the cab.
    z = top_at(0, 1.45)
    parts += [box((0, 1.450, z + .012), (.860, .140, .040), STEEL, .005, 1)] + both([box((.400, 1.450, 2.668), (.090, .120, .046), TIRE, .006, 1), box((.300, 1.450, (z + 2.66) / 2), (.05, .08, .08), STEEL)])


# --- Below and inside ----------------------------------------------------------------------------
def underneath(parts):
    y, z = AXLE, RADIUS
    parts += both([box((.430, -.35, .690), (.075, 7.30, .200), TRIM)])
    parts += [box((0, 2.35, .800), (.78, 1.60, .340), TRIM), box((0, 1.10, .700), (.50, 1.00, .300), TRIM), box((0, -1.60, .640), (1.18, 4.80, .030), TRIM)]
    parts += [tube([(-.80, y, z - .03), (.80, y, z - .03)], .055, TRIM, 8), tube([(-.80, -y, z), (.80, -y, z)], .078, TRIM, 8)] + [box((s * .46, yy, z + .040), (.100, .130, .120), TRIM) for s in SIDES for yy in (y, -y)]
    parts += [turned([(-.20, .09), (-.13, .185), (0, .205), (.13, .185), (.20, .09)], 12, TRIM, (.02, -y, z), (0, 1, 0)), tube([(0, .60, .62), (0, -y, z + .03)], .045, TRIM, 8)]
    for s in SIDES:
        for yy, h in ((y, .72), (-y, .78)):
            parts.append(tube([(s * .46, yy + d, z + .075 + .08 * (d / h) ** 2) for d in np.linspace(-h, h, 5)], .036, TRIM, 4))
    # Left: the tank and the batteries behind the cab. Right: the jars for the air. The exhaust leaves on the left, ahead of the rear wheels.
    parts += [turned([(-.34, 0), (-.335, .100), (-.31, .130), (.31, .130), (.335, .100), (.34, 0)], 12, TRIM, (.700, .45, .620), (0, 1, 0)), box((-.70, .45, .630), (.40, .62, .32), TRIM, .03, 1)]
    parts += [tube([(-.24, 1.60, .56), (-.52, 1.40, .50), (-.62, 1.20, .47), (-.62, -.60, .45), (-.74, -1.02, .43), (-1.02, -1.18, .41), (-1.16, -1.20, .40)], .044, TRIM, 9), turned([(-.42, 0), (-.41, .105), (.41, .105), (.42, 0)], 12, TRIM, (-.62, -.02, .480), (0, 1, 0))]


def interior(parts):
    x, y, z = SEAT_AT
    # A dash as wide as the cab: dark, with a slanted board of dials before the driver.
    parts += [box((0, 3.075, 1.615), (1.94, .230, .060), CABIN, .018, 1), box((0, 3.090, 1.460), (1.92, .160, .260), CABIN), box((.32, 2.985, 1.560), (.90, .012, .040), RIM, .003, 1)]
    pod = Matrix.Translation((-x, 2.960, 1.590)) @ Matrix.Rotation(-.70, 4, "X")
    items = [box((0, .030, 0), (.560, .070, .180), TRIM, .010, 1)]
    for u, v, r in ((-.100, .004, .056), (.030, .004, .056), (.140, .040, .026), (.140, -.032, .026), (-.205, .010, .030)):
        items += [turned([(-.002, r), (.004, r), (.0045, r * .90)], 14, RIM, (u, -.0060, v), (0, -1, 0)), turned([(.0016, r * .92), (.0016, 0)], 12, TIRE, (u, -.0060, v), (0, -1, 0)), badges.marked(2)(box)((u + r * .2, -.0084, v + r * .2), (r * .8, .0006, .003), PLATE, 0, 1, rot=(0, .8, 0))]
    for o in items:
        o.data.transform(pod)
    parts += items
    # The engine under its padded cover between the front seats.
    parts += [box((0, 2.300, 1.200), (.600, 1.260, .420), CABIN, .050, 1), box((0, 2.120, 1.425), (.36, .50, .050), SEAT, .016, 1), tube([(-.16, 2.64, 1.36), (-.20, 2.68, 1.58), (-.19, 2.64, 1.70)], .010, TRIM, 6), turned([(-.02, .014), (0, .022), (.018, .016), (.022, 0)], 10, TRIM, (-.19, 2.64, 1.70), (0, 0, 1))]
    for k, w in ((-x, .50), (x, .56)):
        parts += [box((k, y, z - .055), (w, .490, .140), SEAT, .038, 2, rot=(.05, 0, 0)), box((k, y - .285, z + .265), (w - .02, .120, .580), SEAT, .038, 2, rot=(.17, 0, 0)), box((k, y, z - .190), (w * .8, .380, .150), TRIM, .010, 1)]
    # The crew's bench along the back wall, and a rail to hold on to.
    parts += [box((0, 1.260, 1.400), (1.90, .400, .110), SEAT, .024, 1), box((0, 1.066, 1.660), (1.90, .060, .300), SEAT, .018, 1), box((0, 1.260, 1.170), (1.88, .340, .360), CABIN)]
    parts.append(tube([(-1.0, 2.02, 2.02), (1.0, 2.02, 2.02)], .014, RIM, 7))
    # A large flat wheel on a steep column.
    m = Matrix.Translation((-x, y + .470, z + .310)) @ Matrix.Rotation(.46, 4, "X")
    items = [tube([(.240 * math.cos(a), .240 * math.sin(a), 0) for a in np.linspace(0, math.tau, 24, False)], .0145, TRIM, 5, True), turned([(-.42, .030), (-.080, .034), (-.060, .050), (-.010, .052), (.010, .040), (.014, 0)], 16, TRIM, (0, 0, 0), (0, 0, 1))]
    for s in SIDES:
        items.append(box((s * .130, -.004, -.006), (.220, .030, .012), RIM, .004, 1))
    items.append(tube([(.02, .02, -.100), (-.140, .060, -.070), (-.230, .075, -.050)], .0060, TRIM, 6))
    for o in items:
        o.data.transform(m)
    parts += items
    parts += looking_glass(2.800, 2.310, (0, 2.415))
    for s in SIDES:                 # sun visors
        parts.append(box((s * .48, 2.824, 2.350), (.46, .020, .120), SEAT, .006, 1, rot=(-.5, 0, 0)))


def behind_the_cab(parts):
    """Two extinguishers in the corners of the hollow, and the black hoses beside them."""
    for x in (-.430, .620):
        c = Vector((x, .785, DECK + .02))
        parts += [turned([(0, .078), (.460, .078), (.520, .060), (.550, .024), (.575, .022)], 12, PAINT, c, (0, 0, 1)), turned([(.570, .024), (.590, .026), (.600, .012), (.640, .010)], 10, TIRE, c, (0, 0, 1)),
                  box(c + Vector((0, -.030, .625)), (.020, .110, .016), TIRE, .004, 1), badges.marked(2)(box)(c + Vector((0, -.078, .27)), (.075, .004, .150), PLATE, .001, 1), turned([(0, .081), (.030, .081)], 12, RIM, c + Vector((0, 0, .36)), (0, 0, 1))]
        parts.append(tube([c + Vector((.02, 0, .60)), c + Vector((-.06, .02, .68)), c + Vector((-.105, .02, .50)), c + Vector((-.095, .01, .22))], .011, TIRE, 6))
    # On the wall between them: a ledge below the windows, a slot to lift the lid by, and two dark grips.
    parts += [box((0, .975, 1.900), (NICHE * 2 - .02, .050, .022), PAINT, .004, 1), box((.060, .980, 1.545), (.250, .012, .034), TIRE, .003, 1)]
    parts += [box((x, .980, 1.975), (.300, .014, .040), TIRE, .012, 1) for x in (-.270, .270)]
    parts.append(box((0, .960, 1.330), (NICHE * 2 - .02, .060, .180), PAINT, .010, 1))


# --- Wheels ------------------------------------------------------------------------------------
TREAD = [(.086, .312), (.106, .332), (.1250, .378), (.1225, .420), (.106, .452), (.086, .4655), (.058, RADIUS), (.048, .460), (.036, RADIUS), (-.036, RADIUS), (-.048, .460), (-.058, RADIUS), (-.102, .452), (-.1250, .385), (-.108, .318)]


def wheel(rear_=False, spare_=False):
    """Pressed steel in the red of the body, with eight nuts and eight oval holes. In front the disc bulges out. Behind it is the same wheel turned around, its disc
    deep inside, and the second tyre stands next to it (the object `wheel_rear`). The spare one shows its hollow side, too, but stands alone."""
    n = 24 if not spare_ else 18
    parts = [spin([(x, r, TIRE if i else None) for i, (x, r) in enumerate(TREAD)], n)]
    if not rear_ and not spare_:
        disc = [(.070, .072, PAINT), (.078, .088, PAINT), (.080, .160, PAINT), (.073, .184, PAINT), (.034, .258, PAINT), (.032, .270, PAINT), (.060, .282, PAINT), (.0800, .296, PAINT), (.0900, .306, PAINT), (.0880, .314, PAINT), (.076, .318, PAINT)]
        parts.append(spin([(.070, .050, None)] + disc, n))
        parts += [spin([(.118, 0, None), (.118, .040, PAINT), (.106, .056, PAINT), (.070, .062, PAINT)], 14)]
        nuts, slot, away = (.079, .128), (.0535, .2210), (.88, .475)
    else:
        disc = [(-.052, .110, PAINT), (-.050, .165, PAINT), (-.064, .196, PAINT), (-.070, .240, PAINT), (-.050, .258, PAINT), (.040, .270, PAINT), (.074, .286, PAINT), (.0920, .303, PAINT), (.0900, .313, PAINT), (.078, .318, PAINT)]
        parts.append(spin([(-.052, .060, None)] + disc, n))
        nuts, slot, away = (-.050, .138), (-.0672, .218), (1, 0)
        if rear_:
            parts += [spin([(.036, 0, None), (.036, .050, PAINT), (.028, .072, PAINT), (.010, .086, PAINT), (-.052, .094, PAINT)], 16), spin([(-.170, .36, None), (-.185, RADIUS - .012, TIRE), (-.420, RADIUS - .012, TIRE), (-.435, .36, TIRE), (-.435, 0, TIRE)], 16)]
        else:
            parts.append(spin([(-.056, 0, None), (-.056, .064, TIRE)], 12))
    for i in range(8):
        _, a, b = polar(0, nuts[1], (i + .5) * math.tau / 8)
        parts.append(spin([(nuts[0] + .022, 0, None), (nuts[0] + .022, .0130, STEEL), (nuts[0] - .004, .0150, STEEL)], 6, (a, b)))
        t = i * math.tau / 8
        d, e = Vector((0, *polar(0, 1, t)[1:])), Vector((0, *polar(0, 1, t + math.pi / 2)[1:]))
        look = (Vector((away[0], 0, 0)) + d * away[1]).normalized()
        across = look.cross(e).normalized()
        c = Vector((slot[0], 0, 0)) + d * slot[1] + look * .0014
        o = make("hole", [c + e * (.037 * math.cos(q)) + across * (.021 * math.sin(q)) for q in np.linspace(0, math.tau, 10, False)], [list(range(10))], TIRE)
        if o.data.polygons[0].normal.dot(look) < 0:
            o.data.flip_normals()
        parts.append(o)
    if not rear_:
        parts.append(spin([(-.085, .33, None), (-.085, 0, TRIM)], 14))
    for o in parts:
        finish(o, 34)
    return join("wheel_rear" if rear_ else "wheel", parts)


# --- Light versions ------------------------------------------------------------------------------
def traffic(level_):
    far = level_ == "far"
    hull = cab_hull(level_)
    blacken(hull, lambda c, n, z: n.z < -.8 and z < .7)
    cut(hull, well(ARCH_F if far else [ARCH_F[i] for i in (0, 3, 6, 9, 12)], .56))
    parts = [hull] + both([decal(hull, SIDE_R, corners(g, far), GLASS) for g in (GLASS_F, GLASS_R)])
    parts.append(decal(hull, FROM_FRONT, corners(SCREEN, far), GLASS))
    parts += both([decal(hull, FROM_BACK, corners(g, False), GLASS) for g in (BACK_O, BACK_M)[:2 if far else 1]])
    parts.append(decal(hull, FROM_FRONT, box_of(-1.02, 1.02, .600, .800), TIRE))
    roof(parts, level_)
    # The grille: a darker red, between dark lines.
    for z in (.812, 1.034, 1.262) if far else (1.034,):
        parts.append(box((0, 3.402, z), (2.04, .012, .016 if far else .030), TRIM))
    parts += [front_bumper(level_), box((.765, 3.516, .682), (.500, .012, .108), TIRE)]
    low = prism(around(level_), "z", SILL, DECK, PAINT)
    blacken(low, lambda c, n, z: n.z < -.6)
    cut(low, well(ARCH_B if far else [ARCH_B[i] for i in (0, 2, 6, 8)], .60) + ([box((1.06, sum(NOTCH) / 2, .90), (.52, NOTCH[1] - NOTCH[0], 1.40), PAINT)] if far else []))
    parts.append(low)
    if far:
        deck(parts, level_)
    else:
        parts.append(prism(around(level_), "z", DECK - .03, DECK + .010, ALU))
    right = [decal(low, SIDE_R, box_of(*s), RIM, .006) for s in SHUTTERS]
    right += [turned([(-.120, 0), (-.120, RADIUS - .012), (.120, RADIUS - .012), (.120, .32)], 10 if far else 7, TIRE, (.695, -AXLE, RADIUS), (1, 0, 0)), turned([(0, 0), (0, .33), (.02, .33)][:3 if far else 2], 8 if far else 6, TRIM, (TRACKS[0] - .100, AXLE, RADIUS), (1, 0, 0))]
    pairs = [FLARE[i] for i in ((0, 2, 4, 6, 9, 11, 13) if far else (0, 3, 6, 10, 13))]
    right.append(sheet([[Vector((1.10, *o)), Vector((1.138, *Vector(o).lerp(Vector(a), .2))), Vector((1.140, *a))] for o, a in pairs], PAINT, (-1, 0, 0)))
    x0, x1, z0, z1 = LAMP_AT
    right += [box(((x0 + x1) / 2, 3.408, (z0 + z1) / 2), (x1 - x0, .016, z1 - z0), LAMP), box((1.090, 3.300, 1.000), (.070, .080, .130), AMBER), box((1.320, 2.900, 2.005), (.190, .045, .360), TRIM, 0, rot=(0, 0, -.30))]
    right += [box((1.125, TAIL_Y - .016, .832), (.100, .034, .080), AMBER), box((1.045, TAIL_Y - .016, .740), (.260, .034, .090), TAIL)]
    right.append(turned([(0, .066), (.19, .050), (.196, 0)], 7 if far else 4, BEACON, (.500, 3.060, 2.742), (0, 0, 1)))
    if far:
        right += [tube([(.98, 2.93, 2.405), (1.345, 2.960, 2.235), (1.345, 2.985, 1.760), (1.07, 3.08, 1.70)], .012, TRIM, 3), box((1.052, 1.385, .592), (.130, .560, .026), PAINT)]
        right += [turned([(-.060, 0), (-.060, .150), (.060, .150), (.060, 0)], 8, PLATE, (.570, -3.960, 2.990), (1, 0, 0))]
        parts += [decal(hull, FROM_FRONT, box_of(-.825, -.235, 1.385, 1.480), RIM, .006), decal(hull, FROM_FRONT, [(-.910, 1.330), (-.850, 1.420), (-.885, 1.510), (-.935, 1.510), (-.970, 1.420)], RIM, .006)]
        parts += [box((.070, TAIL_Y - .165, z), (1.82, .060, .034), RIM) for z in (.800, .492)]
        right.append(tube([(.40, -4.0, 3.215), (1.20, -4.0, 3.060), (1.245, -4.0, 2.760), (1.03, -4.0, 2.590)], .014, TRIM, 3))
        right = [o for o in right if o]
    parts += both(right)
    parts += [box((0, TAIL_Y - .032, .485), (2 * W, .060, .090), PLATE), box((0, TAIL_Y - .006, 1.045), (.500, .014, .108), TIRE), box((0, -.35, .640), (.94, 7.30, .240), TRIM)]
    turntable(parts, level_)
    parts += lattice(level_)
    return [p for p in parts if p]


def least_light(p):
    """The least value of the baked shade at a point: hollows light themselves, which the bake does not know (see Spec)."""
    r = math.hypot(p.y, p.z)
    if abs(p.x) < .5 and r < .33 and abs(p.y) < .34 and abs(p.z) < .34:      # the discs of the wheels
        return .62 if r > .26 else .72
    if abs(p.x) > .88 and math.hypot(p.y + 1.690, p.z - 1.825) < .33:        # and that of the spare one
        return .60
    if .85 < abs(p.x) < 1.10 and .585 < p.z < .90 and (1.09 < p.y < 1.77 or 2.88 < p.y < 3.17):      # the hollow steps
        return .62
    if p.y > 3.36 and .69 < abs(p.x) < 1.01 and .82 < p.z < 1.0:
        return .75
    return 0


def build():
    parts, panes = [], []
    skin = cab(parts, panes)
    roof(parts)
    doors(parts, skin)
    flares(parts)
    steps(parts)
    nose_parts(parts, skin)
    behind_the_cab(parts)
    podium(parts)
    turntable(parts)
    ladder(parts)
    underneath(parts)
    interior(parts)
    parts = [p for p in parts if p]
    empty = [o.name for o in parts + panes if not o.data.polygons]
    if empty:
        raise RuntimeError(f"Parts without faces: {empty}")
    return done(parts, panes, wheel())


if __name__ == "__main__":
    run(Spec("berliet770", AXLE, RADIUS, .254, TRACKS, .314, lambda p: True, lift=.016, far_only=traffic, disc=PAINT, far_glass=False, bright=least_light, extra=lambda: [wheel(True)]), build)
