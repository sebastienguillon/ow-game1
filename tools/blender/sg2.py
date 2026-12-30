"""French forward-control delivery van of the 1970s, the factory's panel van with a short wheelbase: rectangular headlamps in deep bright rims,
framed grille of thin bars, a load door that slides on the right only. Run as in carkit.py.

Traced from fifteen photos solved together, five of them closed vans. What makes the shape: flat sides with pressed lines that all run level, doors that
turn inwards from the first post on, mudguards that go straight on and so stand off them, a nose of three fields that lean back more and more, and a domed
roof whose gutter comes down in an arc to the corner of the screen. The body leans forward by LEAN: all numbers here are those of the level van.
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import badges
from family import *

RED_LAMP = TAIL

AXLE, RADIUS, TRACKS = 1.320, .350, (.818, .815)
LEAN = .0207
SEAT_AT = (.440, 1.290, 1.050)
FLOOR = .72
PLATE_TEXT = "6318 RS 75"


def level(points):
    """Points measured in the side view (y, z) of the van on its wheels, turned level."""
    return [(p[0] - LEAN * p[1], p[1] + LEAN * p[0], *p[2:]) for p in points]


def tilted(objs):
    m = Matrix.Rotation(-math.atan(LEAN), 4, "X")
    for o in objs:
        if o:
            o.data.transform(m)
    return objs


# --- The skin ----------------------------------------------------------------------------------
# Half widths over the height, of the walls and of the doors, whose windows lie deeper. The doors turn inwards from HINGE on.
HINGE = 1.160
WALL = Curve((.38, .972), (.55, .976), (.70, .979), (.95, .984), (1.10, .987), (1.24, .986), (1.36, .979), (1.43, .970), (1.50, .961), (1.70, .946), (1.97, .923), (2.15, .904), (2.30, .884), (2.50, .84))
DOOR = Curve((.38, .972), (.55, .976), (.70, .979), (.95, .984), (1.10, .987), (1.24, .985), (1.36, .977), (1.41, .966), (1.45, .948), (1.485, .934), (1.53, .928), (1.70, .925), (1.95, .919), (2.02, .916), (2.15, .902), (2.30, .884), (2.50, .84))
# The middle of the nose from the foot to the screen's upper edge, without the band between its two creases.
NOSE = Curve((.40, 2.365), (.54, 2.370), (.67, 2.379), (.80, 2.3845), (.95, 2.390), (1.05, 2.388), (1.09, 2.3885), (1.157, 2.385), (1.213, 2.379), (1.262, 2.368), (1.293, 2.353), (1.3235, 2.3427), (1.3705, 2.3166), (1.392, 2.308), (1.415, 2.292),
             (1.428, 2.277), (1.451, 2.243), (1.5619, 2.1916), (1.7425, 2.1209), (1.8941, 2.0517), (1.9948, 1.990), (2.03, 1.965), (2.15, 1.88), (2.50, 1.60))
KEEN = Curve((1.40, 1.0), (1.55, .95), (1.80, .60), (2.02, .37), (2.5, .30))  # how much the screen is bowed, over the height
CUT_A = Curve((.40, .17), (1.20, .18), (1.33, .20), (1.41, .14), (1.46, .050), (2.10, .040))   # how far before the corner its rounding begins, on the nose
CUT_B = Curve((.40, .16), (1.20, .17), (1.33, .20), (1.41, .13), (1.46, .050), (2.10, .045))   # and on the side
STERN = -2.345
GUTTER = [(-2.60, 2.292), (1.003, 2.2937), (1.163, 2.291), (1.268, 2.283), (1.374, 2.2644), (1.454, 2.241), (1.535, 2.2170), (1.610, 2.186), (1.666, 2.1554), (1.717, 2.1214), (1.768, 2.0805), (1.809, 2.037), (1.835, 2.008)]
ARCH = Curve(*GUTTER)
CROWN = [(-2.60, 2.455), (-2.36, 2.459), (-2.28, 2.468), (-2.0, 2.473), (0, 2.474), (.80, 2.470), (1.10, 2.464), (1.33, 2.457), (1.48, 2.446), (1.5625, 2.4244), (1.647, 2.386), (1.73, 2.337), (1.7975, 2.283), (1.8416, 2.232), (1.897, 2.162), (1.9413, 2.105), (1.968, 2.064), (1.977, 2.038)]
ACROSS = Curve((0, 1), (.337, .975), (.562, .922), (.73, .850), (.809, .785), (.876, .663), (.921, .494), (.966, .24), (.988, .09), (1, 0))


def bow(x, z):
    """How far the nose falls back beside its middle."""
    a = x * x
    s = smooth(1.36, 1.45, z)
    return .061 * a * (1 - s) + KEEN(z) * (.13 * a + .14 * a * a) * s


def nose(x, z):
    return NOSE(z) - bow(x, z)


def flank(y, z):
    """Half width of the side without its pressed lines."""
    if y <= HINGE:
        return WALL(z)
    t = y - HINGE
    return DOOR(z) - .100 * t - .022 * t * t


def stern(x, z):
    return STERN - .010 * (1 - min(abs(x) / .9, 1) ** 2) * (1 - smooth(1.0, 2.0, z))


# Columns of the skin: across the nose, around its corner, along the door up to FIXED[0], at fixed places along the wall, around the rear corner, across the tail.
FIXED = [1.50, 1.42, 1.34, 1.26, 1.20, HINGE + .003, HINGE - .003, 1.12, 1.085, 1.05, .80, .35, -.10, -.55, -1.0, -1.45, -1.90, -2.10, -2.14, -2.18, -2.21, -2.25, -2.29]
COLS = (12, 10, 8, len(FIXED), 4, 9)
CORNER_R = .034


def section(z):
    """The outline at the height z, from the middle of the nose along the right side to the middle of the tail."""
    xf = .85
    for _ in range(14):
        xf = flank(nose(xf, z), z)
    yf, a, b = nose(xf, z), CUT_A(z), CUT_B(z)

    def turn(p, q, r, n):
        return [tuple((1 - t) ** 2 * u + 2 * t * (1 - t) * v + t * t * w for u, v, w in zip(p, q, r)) for t in np.linspace(0, 1, n, False)]
    out = [(x, nose(x, z)) for x in np.linspace(0, xf - a, COLS[0], False)] + turn((xf - a, nose(xf - a, z)), (xf, yf), (flank(yf - b, z), yf - b), COLS[1])
    out += [(flank(y, z), y) for y in np.linspace(yf - b, FIXED[0], COLS[2], False)] + [(flank(y, z), y) for y in FIXED]
    xr, r = flank(STERN, z), CORNER_R
    out += turn((flank(STERN + r, z), STERN + r), (xr, stern(xr, z)), (xr - r, stern(xr - r, z)), COLS[4])
    return out + [(k * (xr - r), stern(k * (xr - r), z)) for k in (1, .97, .925, .87, .79, .68, .50, .25, 0)]


LEVELS = np.arange(.36, 2.501, .01)
TABLE = np.array([section(z) for z in LEVELS])
SIDE_A, SIDE_B = sum(COLS[:2]), sum(COLS[:4])
N = TABLE.shape[1]


def ring_at(z):
    """All columns of the bare skin at the height z."""
    k = min(max((z - LEVELS[0]) / .01, 0), len(LEVELS) - 1.001)
    i = int(k)
    return TABLE[i] * (1 - k + i) + TABLE[i + 1] * (k - i)


def roof_at(x, y):
    """Height of the roof far behind its dome."""
    return ARCH(y) + (CROWN_Z(y) - ARCH(y)) * ACROSS(min(abs(x) / .892, 1))


CROWN_Z = Curve(*CROWN)
# The two creases around the nose and along the sides: heights at the middle of the nose, at its corner, on door and wall.
CREASE_1 = Curve((0, 1.2615), (.60, 1.2635), (.80, 1.262), (.95, 1.2465), (6, 1.2465))
CREASE_2 = Curve((0, 1.0700), (.40, 1.0745), (.80, 1.0870), (.95, 1.0880), (1.30, 1.0900), (6, 1.0950))


def top_of(c):
    """Where the body ends under the roof, for the column c."""
    x, y = ring_at(2.03)[c]
    if c < SIDE_A + COLS[2]:
        lo, hi = 1.98, 2.31
        for _ in range(22):
            mid = (lo + hi) / 2
            x, y = ring_at(mid)[c]
            if mid < (ARCH(y) - .003 if y < 1.835 else 2.008 + .029 * (1 - smooth(.40, .80, x)) - .004):
                lo = mid
            else:
                hi = mid
        return lo
    if c <= SIDE_B:
        return ARCH(y) - .003
    lo, hi = 2.20, 2.50
    for _ in range(22):
        mid = (lo + hi) / 2
        if mid < roof_at(ring_at(mid)[c][0], STERN) - .007:
            lo = mid
        else:
            hi = mid
    return lo


HOME = ring_at(.90)
AROUND = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(HOME, axis=0).T))])


def fades(y, a, b, r=.045):
    """1 between a and b, falling to 0 over r at either end."""
    return smooth(a, a + r, y) * (1 - smooth(b - r, b, y))


def relief(c, z):
    """How far the pressings stand out from the bare sheet."""
    q, y = AROUND[c], HOME[c][1]
    c1, c2 = CREASE_1(q), CREASE_2(q)
    front = 1 - smooth(.62, 1.02, q)   # on the nose the band between the creases stands forward as a whole
    d = 0.0
    if c < SIDE_B:
        long = 1 if y > HINGE else fades(y, -2.25, 1.085, .14)
        d = max(d, .0065 * front * smooth(c1 + .003, c1 - .006, z) * smooth(c2 - .009, c2 + .001, z))
        d = max(d, .0042 * (1 - front) * long * smooth(c1 + .003, c1 - .005, z) * smooth(c1 - .055, c1 - .010, z))
        long = (1 - smooth(1.78, 1.90, y)) if y > HINGE else fades(y, -2.17, 1.00, .14)
        d = max(d, .0042 * (1 - front) * long * smooth(c2 + .003, c2 - .005, z) * smooth(c2 - .055, c2 - .010, z))
    if y < HINGE and c <= SIDE_B + 2:
        d = max(d, SWAGE(z))
        d = max(d, .0050 * fades(y, -2.225, 1.125, .03) * smooth(2.123, 2.130, z) * smooth(2.156, 2.148, z))
    return d


SWAGE = Curve((1.38, 0), (1.386, 0), (1.393, .0032), (1.400, .0004), (1.410, .0004), (1.419, .0072), (1.430, .0092), (1.442, .0055), (1.455, 0), (1.47, 0))


def foot_of(c):
    y = HOME[c][1]
    return .540 + .030 * smooth(1.25, 1.55, y) - .029 * smooth(-2.27, -2.335, y) if c < SIDE_B + 4 else .511


def rows_of(c):
    q, y = AROUND[c], HOME[c][1]
    low = foot_of(c)
    c1, c2, end = CREASE_1(q), CREASE_2(q), top_of(c)
    zs = [low, .64, .78, .90, .985, c2 - .055, c2 - .030, c2 - .009, c2 - .004, c2 + .002, c2 + .012, (c2 + c1) / 2, c1 - .055, c1 - .028, c1 - .006, c1 - .001, c1 + .004, c1 + .020, 1.315, 1.371]
    zs += [1.386, 1.393, 1.400, 1.410, 1.419, 1.430, 1.442, 1.455, 1.485, 1.53, 1.67, 1.84, 1.985]
    if end > 2.27:
        zs += [2.123, 2.130, 2.148, 2.156, end]
    else:
        zs += [1.985 + (end - 1.985) * k / 5 for k in range(1, 6)]
    return zs


def skin_point(c, z):
    x, y = ring_at(z)[c]
    d = relief(c, z)
    if d:
        s = ring_at(z)
        t = Vector(s[min(c + 1, N - 1)] - s[max(c - 1, 0)])
        n = Vector((-t.y, t.x)).normalized()
        if n.x * x + n.y * (1 if c < SIDE_A else 0) < 0:
            n = -n
        x, y = x + n.x * d, y + n.y * d
    return Vector((0 if c in (0, N - 1) else x, y, z))


def closed_grid(rows, material=PAINT):
    """The whole body from rows of points of its right half, with a bottom and a lid."""
    n, m = len(rows), len(rows[0])
    verts = [Vector((max(p.x, 0) if 0 < c < m - 1 else 0, p.y, p.z)) for r in rows for c, p in enumerate(r)] + [Vector((-max(p.x, 0), p.y, p.z)) for r in rows for p in r[1:-1]]

    def left(i, c):
        return i * m + c if c in (0, m - 1) else n * m + i * (m - 2) + c - 1
    faces = []
    for i in range(n - 1):
        for c in range(m - 1):
            faces.append([i * m + c, i * m + c + 1, (i + 1) * m + c + 1, (i + 1) * m + c])
            faces.append([left(i, c), left(i + 1, c), left(i + 1, c + 1), left(i, c + 1)])
    for i in (0, n - 1):
        for c in range(m - 1):
            q = list(dict.fromkeys([i * m + c, i * m + c + 1, left(i, c + 1), left(i, c)]))
            faces.append(q if i else q[::-1])
    o = solid(make("shell", verts, faces, material))
    bm = bmesh.new()
    bm.from_mesh(o.data)
    bmesh.ops.dissolve_degenerate(bm, edges=bm.edges, dist=2e-4)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    if bm.calc_volume(signed=True) < 0:   # Blender sometimes turns the whole body inside out, and every cut then goes wrong
        bmesh.ops.reverse_faces(bm, faces=bm.faces)
    bm.to_mesh(o.data)
    bm.free()
    return o


class Shell:
    """Takes the place of a `Coach` for `light`."""

    def hull(self, level_=None, stations=None):
        if not level_:
            rows = [rows_of(c) for c in range(N)]
            return closed_grid([[skin_point(c, rows[c][i]) for c in range(N)] for i in range(len(rows[0]))])
        a, b = COLS[0], SIDE_A + COLS[2]
        cs = [0, 7, a + 2, a + 6, SIDE_A, SIDE_A + 4, b + 2, b + 5, b + 6, SIDE_B, SIDE_B + 5, N - 1] if level_ == "far" else [0, a + 2, SIDE_A, SIDE_A + 4, b + 2, b + 5, SIDE_B, SIDE_B + 5, N - 1]

        def zs(c):
            end = top_of(c)
            low = foot_of(c)
            return [low, .95, 1.255, 1.42, 1.50, 1.985 if end > 2.0 else end - .02, end] if level_ == "far" else [low, 1.255, 1.45, end]
        rows = [zs(c) for c in cs]
        return closed_grid([[skin_point(c, rows[k][i]) for k, c in enumerate(cs)] for i in range(len(rows[0]))])


# --- Openings, in the side view and seen from the front and from behind --------------------------
def offset(line, d):
    """An open line moved to its left by d."""
    pts = [Vector(p[:2]) for p in line]
    out = []
    for i, p in enumerate(pts):
        t = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized()
        out.append(p + Vector((-t.y, t.x)) * d)
    return out


# The front arch from its front tip over the top to the rear foot: outer edge of the mudguard, the crease in it, the opening.
FLARE_O = level([(1.818, .505), (1.800, .575), (1.765, .68), (1.725, .77), (1.675, .85), (1.625, .90), (1.55, .932), (1.45, .952), (1.35, .957), (1.20, .954), (1.10, .946), (1.03, .92), (.97, .87), (.92, .81), (.87, .70), (.84, .60), (.822, .50), (.813, .395)])
FLARE_C = level([(1.803, .512), (1.772, .560), (1.722, .640), (1.672, .720), (1.61, .805), (1.53, .855), (1.42, .880), (1.30, .888), (1.18, .884), (1.10, .868), (1.03, .835), (.985, .780), (.945, .690), (.915, .60), (.888, .50), (.872, .395)])
FLARE_I = level([(1.785, .505), (1.752, .530), (1.715, .625), (1.68, .70), (1.62, .765), (1.55, .805), (1.45, .828), (1.35, .834), (1.20, .832), (1.10, .814), (1.03, .778), (.97, .715), (.925, .630), (.90, .55), (.882, .47), (.872, .395)])
LIP_R = level([(-.862, .560), (-.905, .600), (-.93, .645), (-.97, .735), (-1.02, .805), (-1.08, .866), (-1.15, .897), (-1.25, .914), (-1.35, .919), (-1.45, .912), (-1.53, .892), (-1.60, .853), (-1.65, .795), (-1.70, .705), (-1.735, .620), (-1.765, .580)])
ARCH_R = level([(-.868, .425), (-.900, .465), (-.925, .535), (-.940, .60), (-.97, .69), (-1.02, .77), (-1.08, .83), (-1.15, .86), (-1.25, .88), (-1.35, .885), (-1.45, .875), (-1.55, .85), (-1.60, .815), (-1.65, .76), (-1.70, .66), (-1.752, .580)])
DOOR_LINE = level([(1.196, 1.975), (1.185, .975), (1.28, .965), (1.40, .962), (1.50, .952), (1.60, .915), (1.68, .855), (1.735, .77), (1.785, .65), (1.815, .535), (2.10, .530), (2.110, .75), (2.112, 1.0), (2.105, 1.2), (2.095, 1.28), (2.08, 1.36), (2.05, 1.46), (2.0, 1.60), (1.95, 1.745), (1.90, 1.88), (1.868, 1.968)])
DOOR_GLASS = rounded(level([(1.262, 1.492, .060), (1.958, 1.476, .055), (1.842, 1.905, .070), (1.262, 1.914, .065)]), .06, 7)
SCREEN = rounded(mirror_x([(0, 1.4535, .3), (.30, 1.4530, .3), (.55, 1.4505, .3), (.800, 1.4460, .105), (.796, 1.9990, .105), (.55, 2.0180, .3), (.30, 2.0220, .3), (0, 2.0230, .3)]), .1, 8)
BACK_R = rounded(box_of(.128, .648, 1.495, 2.125), .085, 7)
BACK_L = rounded(box_of(-.612, -.088, 1.495, 2.125), .085, 7)


def inside(z, d=.042):
    """The outline of the space inside at the height z: the bare skin moved inwards by d, on fewer columns. Returns the points and the column of the skin that each belongs to.
    Both corners are drawn anew between the lines beside them. Moving their points inwards folded the rear one over itself, because its radius (34 mm) is smaller than d:
    Blender then cut the room out without its walls, and without an error."""
    s = [Vector(p) for p in ring_at(z)]
    f = SIDE_A + COLS[2]
    runs = [[0, 3, 6, 9, COLS[0]], [SIDE_A, SIDE_A + 4] + [f + i for i in (1, 3, 4, 8, 10, 12, 14, 16, 20)], [SIDE_B + 4, SIDE_B + 7, SIDE_B + 10, N - 1]]   # without the step at the hinge
    ahead_ = .075 * (1 - smooth(.95, 1.10, z))   # room for the headlamps
    lines = []
    for cs, e in zip(runs, (d + ahead_, d, d)):
        line = []
        for i, c in enumerate(cs):
            t = (s[cs[min(i + 1, len(cs) - 1)]] - s[cs[max(i - 1, 0)]]).normalized()
            line.append((s[c] + Vector((t.y, -t.x)) * e, t, c))
        lines.append(line)
    # Between two runs: a bend around the point where their lines meet, as long as the skin's own. What lies beyond it is dropped.
    out = [(p, c) for p, _, c in lines[0][:-1]]
    for one, two, shares in ((lines[0], lines[1], (.25, .5, .75)), (lines[1], lines[2], (.5,))):
        (p, t, c), (q, u, k) = one[-1], two[0]
        m = p + t * ((q - p).cross(u) / t.cross(u))
        before, after = max((m - p).dot(t), .012), max((q - m).dot(u), .012)
        out = [x for x in out if (m - x[0]).dot(t) > before + .004]
        out += [((m - t * before) * (1 - w) ** 2 + m * (2 * w * (1 - w)) + (m + u * after) * w * w, round(c + (k - c) * w)) for w in (0, *shares, 1)]
        out += [(x, k_) for x, _, k_ in two[1:-1] if (x - m).dot(u) > after + .004]
    return out + [(lines[2][-1][0], N - 1)]


def room():
    """The space inside, cut out of the hull: cab and load bay in one, up to 3 or 4 cm below the hull's lid, which slopes down over the cab."""
    heights = (FLOOR, .938, .944, 1.05, 1.15, 1.27, 1.36, 1.41, 1.45, 1.49, 1.70, 1.95)
    first = inside(1.95)
    grid = []
    for z in heights:
        row = inside(z)
        if len(row) != len(first):
            raise RuntimeError(f"The room has {len(row)} columns at the height {z}, not {len(first)}")
        grid.append([Vector((min(q.x, .585) if z < .94 else q.x, q.y, z)) for q, _ in row])   # beside the wheels the floor is narrow
    for t in (.5, 1):
        row = []
        for i, (q, _) in enumerate(first):
            z = 1.95 + ((ARCH(q.y) if q.y < 1.835 else 2.008) - (.045 if q.y > 1.2 else .035) - 1.95) * t
            q = inside(z)[i][0]
            row.append(Vector((q.x, q.y, z)))
        grid.append(row)
    return closed_grid(grid, CABIN)


def held(tool, frame, line, every=1):
    """Keeps the edge of an opening in the version for 16 to 68 m, whose simplifier pulled the wall across the door handle's dish. It can't move a point where three
    marks meet: the side walls of the tool get two marks by turns (4 and 5 in UV.y, which the game does not read), and the body around them has none."""
    line = [Vector(p[:2]) for p in line]
    pieces = [(a, b - a) for a, b in zip(line, line[1:] + line[:1])]

    def mark(f):
        if abs(f.normal.dot(frame.d)) > .9:
            return 0
        q = Vector(((f.center - frame.o).dot(frame.u), (f.center - frame.o).dot(frame.v)))
        away = [(a + d * min(max((q - a).dot(d) / max(d.length_squared, 1e-12), 0), 1) - q).length for a, d in pieces]
        return 4 + away.index(min(away)) // every % 2
    tool.data.attributes.new("badge", "INT", "FACE").data.foreach_set("value", [mark(f) for f in tool.data.polygons])
    return tool


def shell(parts, panes):
    hull = Shell().hull()
    skin = Skin(hull)
    skin.source = hull.copy()
    skin.source.data = hull.data.copy()
    o, line = hollow(skin)
    skin.hollows = [o]
    cuts = both([pocket(skin, FROM_FRONT, line, .055, PAINT, .09)]) + [held(pocket(skin, FROM_BACK, w, cup_depth, PAINT, .08, draft=.024, lift=.003), FROM_BACK, w) for w in CUPS]
    cuts += [held(pocket(skin, SIDE_R, NICHE, .080, TRIM, .05), SIDE_R, NICHE), held(pocket(skin, SIDE_R, DISH, .026, PAINT, .05), SIDE_R, DISH, 2)]
    slope = sheet([[Vector((x, nose(x, z), z)) for z in np.linspace(1.38, 2.10, 13)] for x in np.linspace(-.87, .87, 25)], TIRE, (0, -1, 0))   # carries on above the roof's edge
    screen = Skin(slope)
    bpy.data.objects.remove(slope)
    cuts += [pocket(screen, FROM_FRONT, SCREEN, .085, TRIM, .09)] + [held(pocket(skin, FROM_BACK, w, .085, TRIM, .09), FROM_BACK, w) for w in (BACK_R, BACK_L)]
    cuts += [held(h, SIDE_R, DOOR_GLASS) for h in hole([tuple(p) for p in DOOR_GLASS])] + [room()] + tub(offset(FLARE_I, -.018), .60) + tub(offset(ARCH_R, -.012), .60)
    carve(hull, cuts)
    lined = sum(f.area for f in hull.data.polygons if hull.data.materials[f.material_index].name == mat(CABIN).name)
    if lined < 20:
        raise RuntimeError(f"The cut for the room has lost its walls: {lined:.1f} m2 are left. Look for a fold in `inside`.")
    parts.append(hull)
    for f, line in ((FROM_FRONT, SCREEN), (FROM_BACK, BACK_R), (FROM_BACK, BACK_L)):
        g, seal = glaze(screen if f is FROM_FRONT else skin, f, line, .030 if f is FROM_FRONT else .026, None, .12, crown=.007, rubber=TIRE)
        panes.append(g)
        parts += seal
    g, seal = glaze(skin, SIDE_R, DOOR_GLASS, .020, None, .12, crown=.004, sunk=.012, rubber=TIRE)
    panes += both([g])
    parts += both(seal)
    return skin


# --- The roof ----------------------------------------------------------------------------------
def walk(line, n):
    """Points at equal shares of the length of a line, as a function."""
    pts = [Vector(p) for p in smooth_line(line, 6)]
    way = np.concatenate([[0], np.cumsum([(b - a).length for a, b in zip(pts, pts[1:])])])
    way /= way[-1]
    return lambda t: Vector((float(np.interp(t, way, [p.x for p in pts])), float(np.interp(t, way, [p.y for p in pts]))))


START = 1.003
SIDEWAYS = walk([(START, ARCH(START))] + GUTTER[2:], 6)
OVER = walk([(START, CROWN_Z(START))] + [p for p in CROWN if p[0] > START + .02], 6)
A_LIP = Curve((0, 1), (.42, .99), (.60, .83), (.84, .26), (.95, .05), (1, 0))
B_LIP = Curve((0, 1), (.36, .955), (.48, .925), (.72, .815), (.83, .74), (.91, .63), (.96, .43), (.985, .22), (1, 0))


def hoop(u, y=None, s=None, lift=0.0):
    """A point of the roof: u from -1 to 1 across it, at y behind the dome or at the share s of the way over it."""
    a = abs(u)
    if s is None:
        e, c, k = Vector((y, ARCH(y))), Vector((y, CROWN_Z(y))), 0
    else:
        e, c, k = SIDEWAYS(s), OVER(s), s
    m = k * k * k
    z = e.y + (c.y - e.y) * (ACROSS(a) * (1 - m) + A_LIP(a) * m)
    y_ = e.x + (c.x - e.x) * B_LIP(a)
    x = a * (flank(min(e.x, 1.84), e.y) + .010)
    if lift:
        z += lift * (1 - smooth(.925, .955, a))
    return Vector((math.copysign(x, u), y_, z))


LAPS = (-1.485, -.645, .190, .985)
NOTCHES = [y - .050 for y in (-2.22, -1.94, -1.665, -1.38, -1.10, -.83, -.55, -.28, 0, .28, .56, .83, 1.045)]
END = STERN - .012


def roof(parts, level_=None):
    def both_ways(half):
        return [-a for a in half[:0:-1]] + list(half)
    if level_:
        us = both_ways((0, .50, .80, .93, 1) if level_ == "far" else (0, .75, 1))
        rows = [[hoop(u, y) for u in us] for y in ((END, -2.28, START) if level_ == "far" else (END, START))]
        rows += [[hoop(u, s=s) for u in us] for s in (.25, .45, .62, .80, .92, 1)]
    else:
        us = both_ways((0, .20, .40, .56, .68, .76, .82, .865, .90, .927, .953, .972, .987, 1))
        ys = [(END, 0), (END + .004, 0), (END + .014, 0), (END + .035, 0)]
        ys += [(y + d, lift) for y in NOTCHES for d, lift in ((-.024, 0), (-.013, -.0075), (.013, -.0075), (.024, 0)) if y + d < START]
        rows = [[hoop(u, y, lift=lift) - Vector((0, 0, (.010 if k == 0 else .003 if k == 1 else 0))) for u in us] for k, (y, lift) in enumerate(ys)]
        rows += [[hoop(u, s=s) for u in us] for s in (.01, .07, .15, .23, .31, .38, .45, .51, .57, .63, .69, .75, .81, .86, .905, .945, .975, .992, 1)]
    top = sheet(rows, PAINT, (0, 0, -1), "roof")
    finish(top, 35)
    parts.append(top)
    if not level_:
        for y in LAPS:   # a narrow step where one sheet lies over the next
            line = [hoop(u, y) for u in us]
            out = [Vector((-(b.z - a.z), 0, b.x - a.x)).normalized() for a, b in zip(line[:1] + line, line[1:] + line[-1:])]
            parts.append(sheet([[p + n * h + Vector((0, d, 0)) for p, n in zip(line, out)] for d, h in ((-.0040, .0001), (-.0036, .0022), (.0040, .0022), (.0180, .0001))], PAINT, (0, 0, -1)))
            finish(parts[-1], 60)
    n = len(us)
    border = rows[0] + [r[-1] for r in rows[1:-1]] + rows[-1][::-1] + [r[0] for r in rows[-2:0:-1]]
    k = len(border)
    mid = Vector((0, 0, 2.2))

    def inward(p, d):
        v = Vector((p.x, p.y - (.6 if p.y > 0 else -1.5) if p.y > 1.2 or p.y < -2.0 else 0, 0)).normalized()
        return Vector((p.x - v.x * d, p.y - v.y * d, p.z))
    low = [p + Vector((0, 0, -.011)) for p in border]
    inner = [inward(p, .020) + Vector((0, 0, .001)) for p in low]
    ring_ = [[i, i + k, (i + 1) % k + k, (i + 1) % k] for i in range(k)]
    for name, vs, m in (("fold", border + low, PAINT), ("under", low + inner, TIRE)):
        o = make(name, vs, ring_, m)
        want = (lambda f: f.normal.dot(Vector((f.center.x, f.center.y * .4, 0)))) if name == "fold" else (lambda f: -f.normal.z)
        if sum(want(f) * f.area for f in o.data.polygons) < 0:
            o.data.flip_normals()
        parts.append(o)
    if not level_:   # a collar inside the wall: from 16 m on roof and wall are simplified, and the sky showed between them at the tail
        sides_ = [i for i in range(k) if border[i].y < 1.0]
        first = next(i for i in sides_ if (i - 1) % k not in sides_)
        run_ = [inward(border[(first + i) % k], .024) for i in range(len(sides_))]
        o = sheet([[p + Vector((0, 0, h)) for h in (-.055, .004)] for p in run_], PAINT, (0, 1, 0))
        if sum(f.normal.dot(Vector((f.center.x, f.center.y * .4, 0))) * f.area for f in o.data.polygons) < 0:
            o.data.flip_normals()
        parts.append(o)


# --- Laying things on ---------------------------------------------------------------------------
def put(x, y, z, d=0.0):
    """A point measured on the van as it stands on its wheels (d: further ahead), turned level."""
    return Vector((x, y + d - LEAN * z, z + LEAN * y))


def ahead(points, y=2.40):
    """Points seen from the front (x, z), or from behind with the y of the tail, turned level."""
    return [(p[0], p[1] + LEAN * y, *p[2:]) for p in points]


def aft(points):
    return ahead(points, -2.36)


def wall_at(y, z, lift=0.0, side=1):
    return Vector((side * (flank(y, z) + lift), y, z))


def soft(a, b, r):
    """The smaller of two numbers, rounded where they meet."""
    return min(a, b) - max(r - abs(a - b), 0) ** 2 / (4 * r)


def plateau(place, u0, u1, v0, v1, r, lift, nu=14, nv=5, edge=.009, material=PAINT):
    """A pressed field with round corners that stands `lift` above the sheet around it. place(u, v, height) puts it on the car."""
    turn = [(r * (1 - math.sin(t)), r * (1 - math.cos(t))) for t in np.linspace(0, math.pi / 2, 6)]
    rows = [(v0 + dv, du) for du, dv in turn] + [(v, 0) for v in np.linspace(v0 + r, v1 - r, nv)[1:-1]] + [(v1 - dv, du) for du, dv in turn[::-1]]
    grid = [[(u0 + du + (u1 - u0 - 2 * du) * t, v) for t in np.linspace(0, 1, nu)] for v, du in rows]
    line = grid[0] + [g[-1] for g in grid[1:-1]] + grid[-1][::-1] + [g[0] for g in grid[-2:0:-1]]
    n, skirt = len(line), []
    for i, (u, v) in enumerate(line):
        a, b = line[i - 1], line[(i + 1) % n]
        t = Vector((b[0] - a[0], b[1] - a[1])).normalized()
        skirt.append([place(u + t.y * d * edge, v - t.x * d * edge, h * lift) for d, h in ((1.0, -.20), (.70, .28), (.34, .80), (0, 1))])
    out = [sheet([[place(u, v, lift) for u, v in row] for row in grid], material, (-1, 0, 0)), sheet(skirt + skirt[:1], material, (-1, 0, 0))]
    face = place((u0 + u1) / 2, (v0 + v1) / 2, .05) - place((u0 + u1) / 2, (v0 + v1) / 2, 0)
    for o in out:
        if sum(p.normal.dot(face) * p.area for p in o.data.polygons) < 0:
            o.data.flip_normals()
        finish(o, 60)
    return out


def capped(rows, material, look):
    """A sheet with both of its ends closed."""
    out = [sheet(rows, material, look)]
    mid = sum((p for r in rows for p in r), Vector()) / sum(len(r) for r in rows)
    for r in (rows[0], rows[-1]):
        e = make("end", r, [list(range(len(r)))], material)
        if e.data.polygons[0].normal.dot(sum(r, Vector()) / len(r) - mid) < 0:
            e.data.flip_normals()
        out.append(e)
    return out


def lever(line, across, out, material=CHROME):
    """A flat lever with rounded edges: points with their width and thickness."""
    n, vs = 10, []
    for p, w, h in line:
        for a in np.linspace(0, math.tau, n, False):
            c, k = math.cos(a), math.sin(a)
            vs.append(p + across * (w / 2 * math.copysign(abs(c) ** .7, c)) + out * (h / 2 * math.copysign(abs(k) ** .8, k)))
    m = len(line)
    o = solid(make("lever", vs, [[i * n + k, i * n + (k + 1) % n, (i + 1) * n + (k + 1) % n, (i + 1) * n + k] for i in range(m - 1) for k in range(n)] + [list(range(n)), list(range((m - 1) * n, m * n))], material))
    finish(o, 50)
    return o


def letters(text, center, back, width, height):
    """Lettering drawn out to the size it has on French plates."""
    o = lettering(text, center, back, PLATE, height)
    vs = o.data.vertices
    lo, hi = [Vector([f(v.co[i] for v in vs) for i in range(3)]) for f in (min, max)]
    for v in vs:
        v.co = (center.x + ((v.co.x - lo.x) / (hi.x - lo.x) - .5) * width, v.co.y, center.z + ((v.co.z - lo.z) / (hi.z - lo.z) - .5) * height)
    return badges.marked(1)(lambda: o)()


# --- Mudguards, sills and pressed fields ---------------------------------------------------------
OUTER = Curve((.80, .9905), (1.10, .9905), (1.28, .988), (1.42, .981), (1.60, .970), (1.70, .963), (1.83, .954))
STRIP_Z = .557


def mudguard(side):
    """It stands off the door like a shelf: out from the sheet, a round shoulder, a flat band up to a fine ridge, and in again to the opening."""
    lines = [walk(q, 5) for q in (FLARE_O, FLARE_C, FLARE_I)]
    ts = [t for t in np.linspace(0, 1, 34)]
    if side < 0:   # here the wall ends higher up
        ts = [t for t in ts if t < .5 or lines[1](t).y > .572] + [next(t for t in np.linspace(.5, 1, 200) if lines[1](t).y < .550)]
    rows = []
    for t in ts:
        o, c, i = (f(t) for f in lines)
        u, v = (c - o).length, (i - c).length
        row = []
        for a, b, f, d, h in ((o, c, 0, 0, None), (o, c, 0, .0015, -.022), (o, c, 0, .005, -.0085), (o, c, 0, .012, -.0025), (o, c, 0, .024, 0), (o, c, 1, -.012, .0002), (o, c, 1, -.0045, .0040), (o, c, 1, .0015, .0044),
                              (c, i, 0, .0085, -.0010), (c, i, 1, -.012, -.0055), (c, i, 1, -.003, -.0090), (c, i, 1, 0, -.0150), (c, i, 1, .001, -.050)):
            p = a.lerp(b, f) + (b - a).normalized() * d
            skin_x = flank(p.x, p.y)
            x = skin_x - .001 if h is None else max(OUTER(p.x) + h, skin_x - .001) if h > -.02 else OUTER(p.x) + h
            if h == -.022:
                x = max(x, skin_x - .001)
            row.append(Vector((side * x, p.x, p.y)))
        rows.append(row)
    out = sheet(rows, PAINT, (-side, 0, 0))
    finish(out, 40)
    # Its front end is closed below, where it meets the step.
    e = [Vector(p) for p in rows[0]] + [Vector((side * (flank(rows[0][-1].y, rows[0][-1].z) - .02), rows[0][-1].y, rows[0][-1].z)), Vector((side * (flank(rows[0][0].y, rows[0][0].z) - .02), rows[0][0].y, rows[0][0].z))]
    end = make("end", e, [list(range(len(e)))], PAINT)
    if end.data.polygons[0].normal.y < 0:
        end.data.flip_normals()
    return [out, end]


def arch_lip(side):
    """The band around the rear opening."""
    a, b = walk(LIP_R, 5), walk(ARCH_R[2:], 5)
    rows = []
    for t in np.linspace(0, 1, 26):
        o, i = a(t), b(t)
        n = (i - o).normalized()
        rows.append([Vector((side * (flank(o.x, max(p.y, .40)) + h), p.x, p.y)) for p, h in ((o, -.001), (o + n * .003, .0045), (o + n * .008, .0085), (o + n * .013, .0095), (i - n * .010, .0095), (i - n * .003, .0080), (i, .0035), (i + n * .001, -.040))])
    out = sheet(rows, PAINT, (-side, 0, 0))
    finish(out, 40)
    return out


def bead_along(points, half, high, side=1):
    """A rounded ridge along a line of the side: (y, z)."""
    prof = [(-half, -.001), (-half * .72, high * .55), (-half * .3, high), (half * .3, high), (half * .72, high * .55), (half, -.001)]
    rows = [[wall_at(y, z + c, h, side) for c, h in prof] for y, z in points]
    out = capped(rows, PAINT, (-side, 0, 0))
    finish(out[0], 60)
    return out


def sides(parts, skin):
    fields = []
    for s in SIDES:
        fields += plateau(lambda y, z, h: wall_at(y, z, h, s), -2.132, .948, 1.518, 2.069, .092, .0048, 24, 7, .010)
        parts += mudguard(s)
        parts.append(arch_lip(s))
        for y0, y1 in ((-.853, .855), (-2.300, -1.785)):
            parts += bead_along([(y, STRIP_Z) for y in np.linspace(y0, y1, 9)], .016, .0075, s)
    parts += fields
    laid = Skin(*fields, skin.source)
    bpy.data.objects.remove(skin.source)
    # The cab's doors.
    ring_ = rounded([(*p, .012) for p in DOOR_LINE], .012, 2)
    parts += both([joint(skin, ring_, .0065, TRIM, .0012, True)])
    # Above them the cab meets the bay: a joint that was filled and painted over. As a dark line it would look dashed from a few metres.
    parts += both([sweep(skin, SIDE_R, [(HINGE + .008, 2.030), (HINGE + .008, 2.286)], [(-.0055, -.0006), (-.0010, .0013), (.0010, .0013), (.0055, -.0006)], PAINT, False, .06)])
    # A small gutter over each door.
    rain = [(1.128 + .710 * t, 2.0145 - .0110 * t) for t in np.linspace(0, 1, 10)]
    prof = [(-.0085, -.001), (-.0085, .0125), (-.0045, .0150), (.0010, .0135), (.0085, .0020), (.0090, -.001)]
    parts += both(capped([[Vector((flank(y - (.012 if k == 0 and c < 0 else 0), z) + h, y - (.012 if k == 0 and c < 0 else 0), z + c)) for c, h in prof] for k, (y, z) in enumerate(rain)], PAINT, (-1, 0, 0)))
    handles(parts, skin)
    hinges(parts, skin)
    # The step below each door.
    step_ = rounded([(.800, 1.798, .01), (.950, 1.798, .012), (.948, 1.860, .03), (.904, 2.112, .025), (.800, 2.112, .01)], .02, 3)
    slab_ = prism(step_, "z", .531, .565, PAINT)
    parts += both([slab_])
    load_door(parts, laid)
    # Right: a panel below the ridge, a little deeper, carries on down to the frame. The filler lies behind an arched opening ahead of the rear wheel.
    ys = np.linspace(-.862, .860, 14)
    begins = lambda z: float(np.interp(z, (.402, .425, .465, .535, .56), (-.858, -.868, -.900, -.925, -.932)))
    rows = [[wall_at(y if i else begins(z), z, h) for z, h in ((.548, -.0070), (.500, -.0070), (.460, -.0075), (.418, -.0080), (.406, -.0110), (.402, -.018), (.402, -.060))] for i, y in enumerate(ys)]
    sill = capped(rows, PAINT, (-1, 0, 0))
    finish(sill[0], 40)
    parts += sill
    foot = Vector((.925, -.712, .792))
    look = Vector((.55, 0, .83)).normalized()
    parts += [turned([(-.060, .024), (0, .024), (.002, .029), (.010, .030)], 18, TIRE, foot, look), turned([(.008, .031), (.010, .034), (.022, .034), (.027, .030)], 18, RED, foot, look),
              turned([(.027, .030), (.031, .022), (.032, 0)], 18, TIRE, foot, look), box(foot + look * .034, (.012, .046, .012), TIRE, .004, 2)]


NICHE = [(-.7800, .733), (-.6430, .733)] + [(-.7115 + .0685 * math.cos(t), .842 + .0710 * math.sin(t)) for t in np.linspace(0, math.pi, 13)]
DISH = rounded(box_of(.530, .664, 1.218, 1.380), .064, 8)


def joint(skin, line, width, material, lift=.0011, closed=False, tol=.00025, bridge=0):
    """A thin dark strip along a line on the side. It is read every 3 mm and keeps the points where a crease bends it, so that no crease breaks through.
    bridge: how many of these steps it spans over a hollow (3 mm deep here), as the wall itself does once it is simplified from 16 m on."""
    hits = [h for h in (SIDE_R.shoot(skin, p) for p in resample(line, .003, closed)) if h]
    pts, n = [h[0] for h in hits], len(hits)
    if bridge:
        far = [p.x for p in pts]
        for i, p in enumerate(pts):
            p.x = max(far[a] + (far[b] - far[a]) * (i - a) / max(b - a, 1) for a in range(max(i - bridge, 0), i + 1) for b in range(i, min(a + bridge, n - 1) + 1))
    keep = {0, n - 1}
    todo = [(0, n // 2), (n // 2, n - 1)] if closed else [(0, n - 1)]
    keep.add(n // 2)
    while todo:
        a, b = todo.pop()
        d = (pts[b] - pts[a]).normalized()
        far, k = max((((pts[i] - pts[a]) - d * (pts[i] - pts[a]).dot(d)).length, i) for i in range(a, b + 1))
        if far > tol and a < k < b:
            keep.add(k)
            todo += [(a, k), (k, b)]
    rows = []
    for i in sorted(keep):
        near = [hits[j % n] if closed else hits[min(max(j, 0), n - 1)] for j in range(i - 8, i + 9)]
        nor = sum((h[1] for h in near), Vector()).normalized()
        a, b = (pts[i - 2], pts[(i + 2) % n]) if closed else (pts[max(i - 2, 0)], pts[min(i + 2, n - 1)])
        side = (b - a).cross(nor).normalized() * width / 2
        rows.append([pts[i] - side + nor * lift, pts[i] + side + nor * lift])
    return sheet(rows + rows[:1] if closed else rows, material, (-1, 0, 0))


def handles(parts, skin):
    # The cab's doors: a round head with the lock, and a lever that hangs down from it.
    at_, nor = SIDE_R.shoot(skin, (1.232, 1.376))[:2]
    down = Vector((0, .004, -1)).normalized()
    back_ = Vector((0, 1, 0))
    line = [(-.020, .010, .008, .0190), (-.016, .022, .013, .0195), (0, .028, .015, .0205), (.018, .026, .014, .0215), (.040, .021, .012, .0225), (.080, .0185, .010, .0235), (.118, .0175, .009, .0225), (.138, .016, .008, .0195), (.147, .010, .006, .0170), (.149, .003, .003, .0160)]
    right = [turned([(-.004, .0215), (.004, .0215), (.009, .0180), (.014, .0120), (.018, .0115)], 20, CHROME, at_, nor), lever([(at_ + down * d + nor * h, w, t) for d, w, t, h in line], back_, nor),
             turned([(.0275, .0085), (.0290, .0070), (.0285, 0)], 14, TRIM, at_, nor)]
    parts += both(right)


def hinges(parts, skin):
    """Two outside hinges per door: the block over the joint and, ahead of it, a fairing like half a drop."""
    right = []
    for y0, tip, z in ((2.0720, 2.2170, 1.3560), (2.0990, 2.2500, .7170)):
        rows = []
        for t in (0, .04, .14, .30, .48, .66, .82, .93, 1):
            y = y0 + .050 + (tip - y0 - .050) * t
            half, high = .0330 * math.sqrt(max(1 - t ** 2.0, .0004)), .0190 * (1 - t) ** .6 + .0004
            row = []
            for a in np.linspace(-math.pi / 2, math.pi / 2, 9):
                h = SIDE_R.shoot(skin, (y, z + half * math.sin(a)))
                row.append(h[0] + h[1] * (high * math.cos(a) ** .7 - .0010))
            rows.append(row)
        o = sheet(rows, PAINT, (-1, 0, 0))
        finish(o, 60)
        right.append(o)
        h = SIDE_R.shoot(skin, (y0 + .028, z))
        turn = math.atan2(h[1].y, h[1].x)
        right += [box(h[0] + h[1] * .008, (.030, .052, .068), PAINT, .004, 2, rot=(0, 0, turn)), tube([h[0] + h[1] * .022 + Vector((-.004 * h[1].y, .004, d)) for d in (-.036, .036)], .0085, PAINT, 10),
                  box(h[0] + h[1] * .0225 + Vector((h[1].y * .010, -.010, 0)), (.004, .003, .069), TRIM, 0, 1, rot=(0, 0, turn))]
    parts += both(right)


LOAD_Y = (-.095, .767)


def load_door(parts, laid):
    """The load bay's door on the right, flush in the wall, and the hood over its rail."""
    y0, y1 = LOAD_Y
    parts += [joint(laid, [(y0, .430), (y0, 2.262)], .0055, TRIM, .0022, bridge=26), joint(laid, [(y1, .430), (y1, 2.262)], .0085, TIRE, .0022, bridge=26)]
    for y, w in ((y0, .0055), (y1, .0085)):   # over the panel below the ridge
        parts.append(sheet([[wall_at(y + d, z, h) for d in (-w / 2, w / 2)] for z, h in ((.548, -.0055), (.500, -.0055), (.418, -.0065), (.404, -.0100))], TIRE, (-1, 0, 0)))
    # The hood: it slopes away from the wall, and its ends run round to the wall in a bend.
    prof = [(2.3050, .0125), (2.3010, .0260), (2.2860, .0480), (2.2620, .0530), (2.2500, .0510), (2.2485, .0470), (2.2560, .0450), (2.2900, .0340), (2.2960, .001)]
    bend = [(.050 * (1 - math.cos(t)), math.sin(t)) for t in np.linspace(0, math.pi / 2, 7)]
    ys = [(-1.062 + e, k) for e, k in bend] + [(y, 1) for y in np.linspace(-.90, .64, 8)] + [(.812 - e, k) for e, k in bend[::-1]]
    hood = sheet([[Vector((WALL(2.25) + .002 + (d - .002) * k, y, z)) for z, d in prof] for y, k in ys], PAINT, (-1, 0, -.2))
    finish(hood, 40)
    parts.append(hood)
    for y in (-.62, .12, .62):
        parts.append(turned([(-.002, .0065), (.003, .006), (.0045, .003), (.0045, 0)], 8, PAINT, (WALL(2.25) + .0505, y, 2.273), (1, 0, .2)))
    # The handle: an upright lever under a crossbar, in a hollow dish.
    c = Vector((flank(.6, 1.29), .597, 1.296))
    rim = [Vector((flank(p[0], p[1]), p[0], p[1])) for p in DISH]
    rows = [[wall_at(c.y + (p.y - c.y) * k, c.z + (p.z - c.z) * k, h) for p in rim + rim[:1]] for k, h in ((1.045, .0008), (1.02, .0032), (.985, .0025), (.93, -.0060), (.80, -.0150), (.55, -.0190), (.20, -.0200), (.01, -.0200))]
    o = sheet(rows, PAINT, (-1, 0, 0))
    finish(o, 60)
    parts.append(badges.marked(1)(lambda: o)())   # simplified apart from 16 m on: with the body it folded up
    out, along = Vector((1, 0, 0)), Vector((0, 1, 0))
    top_ = Vector((c.x - .002, .600, 1.344))
    parts += badges.marked(1)(lambda: [turned([(-.020, .013), (.004, .013), (.010, .010)], 16, CHROME, top_, out),
              lever([(top_ + Vector((h, 0, -d)), w, t) for d, w, t, h in ((-.014, .008, .008, .012), (-.010, .017, .013, .013), (.006, .020, .014, .0155), (.035, .017, .011, .0170), (.072, .017, .010, .0165), (.095, .015, .009, .0140), (.104, .009, .006, .0120), (.106, .003, .003, .0110))], along, out),
              lever([(top_ + Vector((.0150, y, .001)), w, t) for y, w, t in ((-.026, .004, .004), (-.024, .011, .009), (-.010, .013, .011), (.010, .013, .011), (.024, .011, .009), (.026, .004, .004))], Vector((0, 0, 1)), out)])()
    parts += weights(laid)


def weights(laid):
    """The white field with weights and sizes that the law asks for. It follows the pressings of the wall. From 16 m on only the field is left."""
    y0, y1, z0, z1 = .845, 1.020, 1.110, 1.236

    def field(a, b, low, high, lift, material, ny):
        zs = sorted({low, high} | {z for z in (1.1905, 1.2185, 1.2405) if low < z < high})
        rows = [[SIDE_R.shoot(laid, (y, z))[0] + Vector((lift, 0, 0)) for z in zs] for y in np.linspace(a, b, ny)]
        return sheet(rows, material, (-1, 0, 0))
    out = [badges.marked(1)(field)(y0, y1, z0, z1, .0024, PLATE, 9)]
    for k, (a, b) in enumerate(((.05, .90), (.05, .62), (.05, .78), (.05, .70), (.05, .86))):
        z = z1 - .018 - k * .0225
        for u0, u1 in ((a, a + (b - a) * .30), (a + (b - a) * .36, b)):
            out.append(badges.marked(2)(field)(y0 + (y1 - y0) * u0, y0 + (y1 - y0) * u1, z - .0045, z + .0045, .0031, INK, 4))
    return out


# --- Nose --------------------------------------------------------------------------------------
def hollow_edges(x):
    """Foot and head of the hollow around a headlamp, over x."""
    top_ = 1.0135 - .055 * (1 - math.sqrt(max(1 - max((.565 - x) / .070, 0) ** 2, 0)))
    return float(np.interp(x, (.46, .50, .596, .71, .80), (.6920, .6800, .6690, .6530, .6530))), top_


def hollow(skin):
    """A pressing that runs out towards the side: its head slopes, its inner wall is steeper. Returns the sheet and its outline."""
    fine = (0, .0025, .007, .014, .022, .031, .041, .053)
    zs = [("low", d) for d in fine[:6]] + [("mid", t) for t in (.18, .36, .54, .72, .90)] + [("high", d) for d in fine[::-1]]
    grid, border = [], []
    x_out = .800
    for i, u in enumerate(list(fine) + list(np.linspace(.075, 1, 10))):
        row = []
        for kind, d in zs:
            t = d / .34 if kind == "low" else 1 - d / .34 if kind == "high" else None
            low, high = hollow_edges(.60)
            z_ = low + d if kind == "low" else high - d if kind == "high" else low + .035 + (high - low - .095) * d
            x_in = .4620 + (.500 - .462) * (z_ - low) / (high - low)
            x = x_in + (u if i < len(fine) else fine[-1] + (x_out - x_in - fine[-1]) * u)
            low, high = hollow_edges(x)
            z = low + d if kind == "low" else high - d if kind == "high" else low + .035 + (high - low - .095) * d
            deep = .0345 * max(1 - (x - .50) / (x_out - .50), 0) if x > .50 else .0345
            a, b, c = (x - x_in) * 1.25, (high - z) * .72, (z - low) * 1.05
            dent = max(soft(soft(a, soft(b, c, .006), .006), deep, .008), 0) if min(a, b, c) > 0 else 0
            h = FROM_FRONT.shoot(skin, (x, z))
            row.append(h[0] - Vector((0, dent, 0)) + h[1] * (.0004 if dent < .0002 else 0))
        grid.append(row)
    o = sheet(grid, PAINT, (0, -1, 0))
    bm = bmesh.new()
    bm.from_mesh(o.data)
    gone = [f for f in bm.faces if .545 < f.calc_center_median().x < .755 and .755 < f.calc_center_median().z < .875]
    bmesh.ops.delete(bm, geom=gone, context="FACES")
    bm.to_mesh(o.data)
    bm.free()
    finish(o, 60)
    line = [g[0] for g in grid] + grid[-1][1:-1] + [g[-1] for g in grid[::-1]] + grid[0][-2:0:-1]
    mid = sum(line, Vector()) / len(line)
    return o, [((p.x - mid.x) * .990 + mid.x, (p.z - mid.z) * .988 + mid.z) for p in line]


LAMP_C = (.6510, .7615)   # the middle of the right-hand headlamp's glass


def frame_at(x, z, d):
    """A headlamp looks straight ahead: d metres before its front edge."""
    return put(x, 2.4110, z, d)


def rounded_box(x0, x1, z0, z1, r, n=6):
    return [Vector(p) for p in rounded([(x0, z0), (x1, z0), (x1, z1), (x0, z1)], r, n)]


def headlamp(side):
    """A deep bright housing, its head sloping, in front of a hollow. Both lamps are the same part, so the slot for the screwdriver lies on the right of the van twice."""
    at_ = lambda x, z, d: frame_at(side * x, z, d)
    rings = [(-.078, .500, .795, .688, .871, .050), (-.045, .4975, .7975, .6845, .8635, .051), (-.024, .5010, .7940, .6830, .8500, .050), (-.010, .5085, .7885, .6825, .8350, .044), (-.003, .5160, .7830, .6840, .8260, .038), (0, .5215, .7780, .6870, .8215, .034),
             (-.0004, .5290, .7730, .6960, .8195, .032), (-.0030, .5320, .7705, .7000, .8185, .031)]
    loops = [[at_(p.x, p.y, d) for p in rounded_box(*q)] for d, *q in rings]
    out = [sheet([r + r[:1] for r in loops], CHROME, (0, -1, 0))]
    finish(out[0], 60)
    # The glass: a pale rim, then clear, so that one sees the bowl far behind it with the bulb in the middle.
    glass = rounded_box(.5395, .7630, .7090, .8135, .026)
    step = rounded_box(.5320, .7705, .7000, .8185, .031)
    inner = rounded_box(.5440, .7585, .7135, .8090, .024)
    c = Vector(LAMP_C)
    lip_ = sheet([[at_(p.x, p.y, d) for p in q + q[:1]] for q, d in ((step, -.0040), (glass, -.0030), (inner, -.0060))], PRESSED, (0, -1, 0))
    wall = sheet([[at_(p.x, p.y, d) for p in q + q[:1]] for q, d in ((inner, -.0060), (inner, -.0190))], PRESSED, (0, -1, 0))
    bowl = sheet([[at_(c.x + (p.x - c.x) * r, c.y + (p.y - c.y) * r, -.0190 - .054 * (1 - r * r)) for p in inner + inner[:1]] for r in (1, .93, .84, .72, .55, .38, .24, .10)], LAMP, (0, -1, 0))
    finish(lip_, 30)
    finish(wall, 60)
    finish(bowl, 80)
    out += [lip_, wall, bowl, turned([(-.004, .0100), (.018, .0098), (.024, .0070), (.0260, 0)], 14, LAMP, at_(c.x, c.y, -.0720), (0, 1, .05))]
    # What is moulded in the glass: fine upright lines above and below the middle, and an arc.
    lines = [[(.590 + .0062 * k, .7900), (.590 + .0062 * k, .8060)] for k in range(13)] + [[(.6250 + .0062 * k, .7170), (.6250 + .0062 * k, .7330)] for k in range(12)] + [[(.6180, .7360), (.6420, .7440), (.6700, .7440), (.7000, .7350)], [(.5860, .7560), (.5860, .8060)]]
    for line in lines:
        for p, q in zip(line, line[1:]):
            p, q = Vector(p), Vector(q)
            w = Vector((p.y - q.y, q.x - p.x)).normalized() * .00045
            out.append(badges.marked(2)(sheet)([[at_(*(p.lerp(q, t) + w * s), -.0062) for s in (-1, 1)] for t in (0, 1)], LAMP, (0, -1, 0)))   # LAMP: PRESSED would stay dark at night
    for x in (.5245, .7790):
        out.append(turned([(-.002, .0048), (.0018, .0042), (.0026, .0018), (.0026, 0)], 10, RIM, at_(x, .7560, -.0008), (0, 1, 0)))
    x = .7800 if side > 0 else .5240
    out.append(badges.marked(2)(sheet)([[at_(x + w, z, .0004 if side * w > 0 else -.0006) for w in (-.0022, .0022)] for z in (.7080, .7430)], TIRE, (0, -1, 0)))
    return out


def grille_at(x, z, d=0.0):
    """The front of the grille's frame, for heights as measured."""
    return put(x, 2.442 - .061 * x * x - .10 * max(0, .87 - z), z, d)


GRILLE = rounded(mirror_x([(0, .5965, .3), (.428, .5965, .028), (.4705, .800, .3), (.4905, .9695, .046), (0, .9695, .3)]), .1, 6)
OPENING = rounded(mirror_x([(0, .6125, .3), (.4120, .6125, .010), (.4290, .770, .3), (.4455, .9255, .016), (0, .9255, .3)]), .1, 5)
BARS = [.907, .893, .878, .862, .846, .830, .815, .800, .784, .769, .753, .738, .722, .706, .691, .676, .660, .644, .629]


def opening_half(z):
    return float(np.interp(z, (.6125, .770, .9255), (.4120, .4290, .4455)))


def grille(parts):
    ring_ = [Vector(p[:2]) for p in GRILLE]
    n = len(ring_)
    norm = []
    for i in range(n):
        t = (ring_[(i + 1) % n] - ring_[i - 1]).normalized()
        norm.append(Vector((-t.y, t.x)))
    if (ring_[0] + norm[0] * .01 - Vector((0, .78))).length > (ring_[0] - Vector((0, .78))).length:
        norm = [-q for q in norm]
    rim = [[grille_at(*(p + q * u), d) for u, d in ((0, -.060), (0, -.0065), (.0010, -.0030), (.0032, -.0008), (.0065, 0))] for p, q in zip(ring_, norm)]
    o = sheet(rim + rim[:1], PAINT, (0, -1, 0))
    finish(o, 50)
    parts.append(o)
    # Its flat front with the opening.
    flat = [tuple(p + q * .0065) for p, q in zip(ring_, norm)]
    loops, vs, edges = [resample(flat, .05), [Vector(p[:2]) for p in resample(OPENING, .04)]], [], []
    loops[0] = [Vector(p) for p in flat]
    for loop in loops:
        k = len(vs)
        vs += [Vector(p) for p in loop]
        edges += [(k + i, k + (i + 1) % len(loop)) for i in range(len(loop))]
    v, _, f, *_ = delaunay_2d_cdt(vs, edges, [], 1, 1e-7)
    hole_ = [tuple(p) for p in loops[1]]
    f = [t for t in f if not badges.within(hole_, sum((v[i] for i in t), Vector((0, 0))) / 3)]
    o = make("frame", [grille_at(p.x, p.y) for p in v], f, PAINT)
    if sum(p.normal.y for p in o.data.polygons) < 0:
        o.data.flip_normals()
    parts.append(o)
    o = sheet([[grille_at(p.x, p.y, d) for d in (0, -.0225)] for p in loops[1] + loops[1][:1]], PAINT, (0, 1, 0))
    if sum((p.center - put(0, 2.44, .77)).dot(p.normal) * p.area for p in o.data.polygons) > 0:
        o.data.flip_normals()
    finish(o, 40)
    parts.append(o)
    parts.append(sheet([[grille_at(x * opening_half(z), z, -.0215) for z in (.6125, .690, .770, .850, .9255)] for x in np.linspace(-1, 1, 11)], TIRE, (0, -1, 0)))
    for x in np.arange(-.4375, .438, .0125):   # the wire mesh behind the bars
        top_ = .9255 if abs(x) < .43 else .9100
        parts.append(sheet([[grille_at(x + w, z, -.0195) for w in (-.0007, .0007)] for z in (max(.6125, .6125 + (abs(x) - .412) * 9.3), top_)], TRIM, (0, -1, 0)))
    for z in BARS:
        w = opening_half(z)
        rows = [[grille_at(x * w, z + c, d) for c, d in ((-.0024, -.016), (-.0028, -.0045), (-.0020, -.0034), (.0020, -.0034), (.0028, -.0045), (.0024, -.016))] for x in np.linspace(-1, 1, 9)]
        o = sheet(rows, PAINT, (0, -1, 0))
        finish(o, 50)
        parts.append(o)
    # The bright moulding wraps around the frame's edge, down either side and over the top.
    k = min(range(n), key=lambda i: (ring_[i] - Vector((.428, .625))).length)
    order = [(i + k) % n for i in range(n)]
    if ring_[order[6]].y < ring_[order[0]].y:
        order = order[::-1]
    path = [i for i in order if ring_[i].y > .618]
    rows = [[grille_at(*(ring_[i] - norm[i] * u), d) for u, d in ((-.001, -.0330), (.0026, -.0320), (.0042, -.0230), (.0042, -.0130), (.0028, -.0050), (.0004, -.0028), (-.0022, -.0012))] for i in path]
    o = sheet(rows, CHROME, (0, -1, 0))
    if sum(p.normal.dot(p.center - put(0, 2.42, .78)) * p.area for p in o.data.polygons) < 0:
        o.data.flip_normals()
    finish(o, 60)
    parts.append(o)
    for x, z in ((.452, .9330), (.152, .9490), (.4460, .767), (.4130, .6050), (.132, .6045)):
        for s in SIDES:
            at_ = grille_at(s * x, z)
            parts.append(turned([(-.001, .0060), (.0016, .0055), (.0030, .0030), (.0030, 0)], 10, RIM, at_, (0, 1, 0)))
    look = Vector((0, 1, -LEAN))
    parts += badges.saviem([(u, w, badges.Place(grille_at(-u, .8645, -.0034), look)) for u, w in ((-.349, .068), (-.204, .076), (-.054, .074), (.0685, .023), (.1945, .065), (.3525, .085))], .0490)
    parts += badges.lozenge(badges.Place(grille_at(0, .7365, -.0034), look), .091, TRIM, RIM, .0075)
    parts += badges.sg2(badges.Place(grille_at(-.300, .6500, -.0034), look), .150)


def indicators(parts, skin):
    """A glass wrapped around the corner in a black rubber frame: orange over white, bent in the middle."""
    c = [put(*p) for p in ((.779, 2.339, 1.162), (.881, 2.235, 1.151), (.873, 2.258, 1.059), (.802, 2.339, 1.063))]
    mid = sum(c, Vector()) / 4
    u = (c[1] - c[0])
    u = Vector((u.x, u.y, 0)).normalized()
    board = Frame((mid.x, mid.y, 0), u, (-Vector((-u.y, u.x, 0)) if u.x < 0 else Vector((u.y, -u.x, 0))))
    if board.d.dot(mid) > 0:
        board.d = -board.d
    flat = [((p - board.o).dot(board.u), p.z) for p in c]
    line = rounded([(*p, .010) for p in flat], .01, 4)
    laid = lambda a, b, d: (lambda h: h[0] - board.d * d)(board.shoot(skin, (a, b)))
    m = sum((Vector(p) for p in flat), Vector((0, 0))) / 4
    rows = []
    for k, d in ((1.10, -.002), (1.10, .0085), (1.075, .0120), (1.02, .0125), (.975, .0095), (.96, .002)):
        rows.append([laid(m.x + (p[0] - m.x) * k, m.y + (p[1] - m.y) * (k if k < 1 else 1 + (k - 1) * 1.25), d) for p in line + line[:1]])
    o = sheet(rows, TIRE, board.d)
    finish(o, 40)
    right = [o]
    a, b, e, f = [Vector(p) for p in flat]   # head inside, head outside, foot outside, foot inside
    share = .40
    for t0, t1, material in ((0, share - .004, PRESSED), (share + .004, 1, AMBER)):
        grid = []
        for i, s in enumerate(np.linspace(.015, .985, 19)):
            low, high = f.lerp(e, s), a.lerp(b, s)
            h = .0100 + .0100 * (1 - abs(2 * s - 1) ** 1.2) + .00004 * (i % 2)
            col = []
            for k, t in enumerate((t0, t0 + .02, (t0 + t1) / 2, t1 - .02, t1)):
                p = low.lerp(high, t)
                col.append(laid(p.x, p.y, h - (.003 if (k == 0 and t0 == 0) or (k == 4 and t1 == 1) else 0)))
            grid.append(col)
        o = badges.marked(1)(sheet)(grid, material, board.d)
        finish(o, 30)
        right.append(o)
    grid = [[laid(*f.lerp(e, s).lerp(a.lerp(b, s), t), .0095 + .0100 * (1 - abs(2 * s - 1) ** 1.2)) for t in (share - .006, share + .006)] for s in np.linspace(.015, .985, 10)]
    right.append(sheet(grid, TIRE, board.d))
    parts += both(right)


def screen_things(parts, skin):
    """Wipers, both resting towards the left of the van, and the washer's jets."""
    point = lambda x, z, d: on(skin, FROM_FRONT)(x, z + .0455, d)
    for hub, tip, a, b in (((.297, 1.384), (-.052, 1.4930), (.094, 1.4750), (-.233, 1.4990)), ((-.287, 1.384), (-.620, 1.5030), (-.465, 1.4930), (-.784, 1.5060))):
        h = FROM_FRONT.shoot(skin, (hub[0], hub[1] + .0455))
        up = h[1]
        arm = [h[0] + up * .016, point(hub[0] * .80 + tip[0] * .20, hub[1] * .80 + tip[1] * .20, .040), point(hub[0] * .45 + tip[0] * .55, hub[1] * .45 + tip[1] * .55, .042), point(*tip, .026)]
        side = (arm[2] - arm[1]).cross(Vector((0, 1, 0))).normalized()
        parts += [turned([(-.004, .015), (.009, .014), (.016, .012), (.022, .008), (.023, 0)], 14, RIM, h[0], up),
                  lever([(p, w, .005) for p, w in zip(smooth_line(arm, 3), (.013, .013, .012, .011, .010, .009, .008, .008, .007, .007))], side, Vector((0, 1, 0)), RIM)]
        blade = [point(a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t + .003 * math.sin(math.pi * t), .013) for t in np.linspace(0, 1, 9)]
        parts += [tube(blade, .0040, TIRE, 6), tube([p + Vector((0, .010 - .008 * abs(2 * t - 1), .002)) for p, t in zip(blade[1:-1], np.linspace(0, 1, 7))], .0034, TRIM, 5)]
    for x in (.415, -.415):
        h = FROM_FRONT.shoot(skin, (x, 1.3255 + .048))
        parts.append(turned([(-.002, .0095), (.003, .0090), (.0075, .0055), (.0085, 0)], 10, RIM, h[0], h[1]))


BLADE = [(.912, 2.166), (.913, 2.230), (.906, 2.300), (.883, 2.368), (.840, 2.424), (.772, 2.460), (.700, 2.4755), (.550, 2.4840), (.400, 2.4905), (.200, 2.4980), (0, 2.5005)]
PROFILE = [(.6860, .0640), (.6620, .0260), (.6490, .0090), (.6390, .0020), (.6280, 0), (.5160, 0), (.5080, .0022), (.5020, .0080), (.5000, .0160), (.5010, .0300), (.5080, .0300), (.6400, .0300), (.6800, .0680)]


def front_bumper(level_=None):
    half = [(x, y - .0108) for x, y in BLADE]
    path = plan(half, 3) if not level_ else plan([half[i] for i in ((0, 2, 4, 5, 7, 10) if level_ == "far" else (0, 4, 6, 10))], 0)
    prof = PROFILE if not level_ else [PROFILE[i] for i in ((0, 3, 5, 8) if level_ == "far" else (0, 4, 8))]
    o = wrap(path, prof, BLACK)
    if not level_:
        finish(o, 40)
    return o


def bumper(parts):
    blade = front_bumper()
    parts.append(blade)
    own = Skin(blade)
    face = on(own, FROM_FRONT)
    # Three pieces, bolted to the frame.
    for s in SIDES:
        parts.append(ribbon(own, FROM_FRONT, [(s * .735, .505), (s * .735, .652)], .0035, TIRE, .0010, step=.012))
        for x, z in ((.568, .5490), (.290, .5970), (.292, .5380)):
            if s < 0 and x < .56:
                continue   # behind the number plate
            parts.append(turned([(-.002, .0115), (.0030, .0108), (.0062, .0070), (.0072, 0)], 14, BLACK, face(s * x, z, 0), (0, 1, 0)))
        h = own.hit(Vector((s * 1.2, 2.268, .5250)), Vector((-s, 0, 0)))
        parts.append(turned([(-.002, .0115), (.0030, .0108), (.0062, .0070), (.0072, 0)], 14, BLACK, h[0], h[1]))
        # The flange runs back to the nose, and the arms to the frame.
        parts.append(box((s * .46, 2.30, .555), (.070, .300, .090), TRIM, .004, 1))
    # The slot for the starting handle.
    slot = rounded(box_of(-.030, .085, .5450, .6020), .008, 3)
    parts += [patch("slot", own, FROM_FRONT, slot, TIRE, .0010, .05), sheet([[face(p[0] + (p[0] - .0275) * k, p[1] + (p[1] - .5735) * k * 2, d) for k, d in ((0, .0005), (.03, .0035), (.07, .0005))] for p in slot + slot[:1]], BLACK, (0, -1, 0))]
    at_ = Vector((-.345, 2.4990, .5400))
    parts += number_plate(at_, False, TRIM, PLATE, (.455, .094), label=PLATE_TEXT)[:2] + [letters(PLATE_TEXT, at_ + Vector((0, .0068, 0)), False, .425, .070)]


def nose_parts(parts, skin):
    parts += both(skin.hollows)
    for s in SIDES:
        parts += headlamp(s)
    grille(parts)
    indicators(parts, skin)
    screen_things(parts, skin)
    bumper(parts)


# --- Mirrors -----------------------------------------------------------------------------------
def mirrors(parts, skin):
    """A large upright mirror in a loop of tube, from the corner of the roof down to the foot of the door's window."""
    a, b, c, e = put(.851, 1.816, 1.962), put(1.110, 1.940, 1.921), put(1.111, 1.947, 1.545), put(.906, 1.880, 1.442)
    a.x = flank(a.y, a.z) - .002
    e.x = flank(e.y, e.z) + .004
    path = [a]
    for p, q, r in ((a, b, c), (b, c, e)):
        i, o = q + (p - q).normalized() * .042, q + (r - q).normalized() * .042
        path += [i * (1 - t) ** 2 + q * 2 * t * (1 - t) + o * t * t for t in np.linspace(0, 1, 6)]
    path.append(e)
    right = [tube(path, .0080, RIM, 9)]
    h = SIDE_R.shoot(skin, (a.y, a.z - .004))
    right += [box(h[0] + Vector((.012, 0, 0)), (.034, .040, .058), RIM, .010, 3), turned([(-.004, .0070), (.004, .0066), (.006, 0)], 8, TRIM, h[0] + Vector((.029, 0, -.014)), (1, 0, 0))]
    h = SIDE_R.shoot(skin, (e.y, e.z))
    right += [box(h[0] + h[1] * .005 + Vector((0, 0, -.004)), (.018, .062, .022), RIM, .005, 2), turned([(-.002, .0075), (.006, .0070), (.009, .0030), (.009, 0)], 10, RIM, h[0] + h[1] * .010 + Vector((0, .018, -.004)), (1, 0, 0))]
    # The mirror stands behind the tube, held by two clips.
    m, turn = put(1.064, 1.922, 1.7135), -.17
    spin_ = Matrix.Translation(m) @ Matrix.Rotation(turn, 4, "Z")
    ring_ = rounded(box_of(-.0755, .0755, -.1640, .1640), .036, 6)
    n = len(ring_)
    grow = lambda k: [(p[0] - math.copysign(k, p[0]), p[1] - math.copysign(k, p[1])) for p in ring_]
    vs = [spin_ @ Vector((p[0], y, p[1])) for k, y in ((.004, -.0095), (.0005, -.0080), (0, -.0030), (.0005, .0010)) for p in grow(k)]
    fs = [[j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i] for j in range(3) for i in range(n)]
    rim = make("rim", vs, fs, TIRE)
    if sum((p.center - m).dot(p.normal) for p in rim.data.polygons) < 0:
        rim.data.flip_normals()
    right.append(rim)
    k = [spin_ @ Vector((p[0], y, p[1])) for d, y in ((.0005, .0010), (.006, .0060), (.020, .0100), (.040, .0115)) for p in grow(d)]
    shell_ = make("back", k, [[j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i] for j in range(3) for i in range(n)] + [list(range(3 * n, 4 * n))], STEEL)
    if sum(p.normal.y * p.area for p in shell_.data.polygons) < 0:
        shell_.data.flip_normals()
    finish(shell_, 50)
    right.append(shell_)
    glass = make("glass", [spin_ @ Vector((p[0], -.0092, p[1])) for p in grow(.0045)], [list(range(n))], REFLECTOR)
    if glass.data.polygons[0].normal.y > 0:
        glass.data.flip_normals()
    right.append(glass)
    for z in (1.650, 1.845):
        p = Vector((float(np.interp(z, [c.z, b.z], [c.x, b.x])), float(np.interp(z, [c.z, b.z], [c.y, b.y])), z))
        right += [box(p + Vector((-.006, -.008, 0)), (.030, .026, .022), RIM, .004, 2)]
    parts += both(right)


# --- Tail --------------------------------------------------------------------------------------
CUPS = [rounded(aft([(x0, .766, .05), (x1, .766, .05), (x1, 1.084, .05), (x0, 1.084, .05)]), .05, 6) for x0, x1 in ((.144, .622), (-.593, -.133))]


def cup_depth(p):
    return .012 + .022 * smooth(.735, 1.010, p[1])


def rear(parts, skin):
    back = on(skin, FROM_BACK)
    w = .7455
    line = lambda pts, lift=.0014: [ribbon(skin, FROM_BACK, aft(pts), .0070, TRIM, lift, step=.05)]
    for s in SIDES:
        parts += line([(s * w, .560), (s * w, 2.338), (s * (w - .015), 2.353)])
    parts += line([(-w + .015, 2.353), (w - .015, 2.353)]) + line([(0, .560), (0, 2.353)], .0030)
    # A gutter over the doors.
    prof = [(-.0095, 0), (-.0095, .0130), (-.0050, .0160), (.0020, .0140), (.0095, .0030), (.0100, 0)]
    parts += capped([[Vector(back(x + (math.copysign(.012, x) if abs(x) > .7 and c > 0 else 0) * -1, 2.3745 - .0488 + c, h - .001)) for c, h in prof] for x in (-.786, -.60, -.40, -.20, 0, .20, .40, .60, .776)], PAINT, (0, 1, 0))
    # Three hinges on either side, a leaf on the door and one on the post.
    for s in SIDES:
        for z0, z1 in ((2.205, 2.265), (1.309, 1.367), (.760, .820)):
            z, high = (z0 + z1) / 2 - .0488, z1 - z0
            y = back(s * w, z, 0).y
            parts += [box((s * .698, y - .0025, z), (.082, .0090, high), PAINT, .0020, 1), box((s * .800, y - .0030, z), (.092, .0100, high * 1.04), PAINT, .0025, 1),
                      tube([Vector((s * .7470, y - .0070, z + d)) for d in (-high * .56, high * .56)], .0075, PAINT, 8)]
            for x in (.785, .832):
                for d in (-.016, .016):
                    parts.append(turned([(0, .0036), (.0012, .0030), (.0016, 0)], 6, TRIM, (s * x, y - .0078, z + d), (0, -1, 0)))
    # The upright handle on the right-hand door.
    at_ = Vector(back(.080, 1.400 - .0488, 0))
    look, up = Vector((0, -1, 0)), Vector((0, 0, 1))
    base = rounded(box_of(-.0165, .0165, -.030, .030), .016, 6)
    rows = [[at_ + Vector((p[0] * k, -d, p[1] * k)) for p in base + base[:1]] for k, d in ((1, -.001), (1, .004), (.86, .009), (.55, .012), (.01, .0125))]
    o = sheet(rows, CHROME, (0, 1, 0))
    finish(o, 50)
    parts += [o, turned([(.008, .0105), (.030, .0090), (.042, .0100)], 14, CHROME, at_, look),
              lever([(at_ + up * d + look * h, a, t) for d, a, t, h in ((-.056, .004, .004, .037), (-.052, .013, .009, .0385), (-.030, .016, .012, .0420), (0, .021, .016, .0440), (.030, .016, .012, .0420), (.052, .013, .009, .0385), (.056, .004, .004, .037))], Vector((1, 0, 0)), look),
              turned([(.050, .0060), (.0530, .0050), (.0530, 0)], 12, TRIM, at_, look)]
    # The number plate in the hollow of the left-hand door, and its lamp.
    c = Vector((-.3630 + .020, 0, .908 - .0488))
    y = back(c.x, c.z, 0).y + .006
    parts += [box((c.x, y, c.z), (.284, .010, .208), RIM, .003, 1), box((c.x, y - .0030, c.z), (.272, .010, .196), TRIM, .003, 1)]
    a, b = PLATE_TEXT.split(" ", 1)
    parts += [letters(t, Vector((c.x, y - .0088, c.z + dz)), True, wide, .074) for t, wide, dz in ((a, .205, .047), (b, .238, -.047))]
    z = 1.062 - .0488
    y = back(-.370, z + .030, 0).y
    parts += [box((-.370, y - .020, z + .004), (.074, .056, .040), TIRE, .010, 3), box((-.370, y - .026, z - .0165), (.052, .030, .004), REFLECTOR, .001, 1), tube([(-.400, y - .010, z + .018), (-.420, y - .004, z + .034), (-.425, y + .004, z + .046)], .0030, TIRE, 5)]
    # A lamp for turning over one for tail and brakes on either corner, a reflector below, and a rubber block that saves them from a wall.
    right = []
    for z, r, material in ((.785, .0400, AMBER), (.687, .0385, RED_LAMP)):
        at_ = Vector((.9120, back(.900, z - .0488, 0).y, z - .0488))
        right += [turned([(-.012, r + .0040), (.005, r + .0040), (.0075, r + .0020), (.0075, r - .001)], 26, TIRE, at_, look),
                  badges.marked(1)(turned)([(.006, r), (.030, r * .985), (.0385, r * .95), (.0420, r * .87), (.0425, r * .84), (.0445, r * .83), (.0440, r * .79), (.0440, r * .60), (.0448, r * .30), (.0450, 0)], 26, material, at_, look)]
        finish(right[-1], 40)
        right += [turned([(.040, .0040), (.0455, .0036), (.0462, 0)], 8, RIM, at_ + Vector((-.012, 0, -.014)), look)]
    at_ = Vector((.9120, back(.900, .597 - .0488, 0).y, .597 - .0488))
    right += [turned([(-.012, .0295), (.010, .0290), (.0135, .0265), (.0120, .0230)], 22, TIRE, at_, look), badges.marked(1)(turned)([(.0110, .0235), (.0130, .0180), (.0135, 0)], 22, RED, at_, look)]
    y = back(.844, .70 - .0488, 0).y
    right += [box((.844, y - .021, .6965 - .0488), (.054, .058, .243), TIRE, .006, 2)]
    for z in (.722, .610):
        right.append(turned([(.0004, .0130), (.0010, .0125), (.0008, .0090), (-.004, .0085), (-.004, 0)], 14, TRIM, (.844, y - .0502, z - .0488), look))
    parts += both(right)


# --- Underneath and inside -----------------------------------------------------------------------
def underneath(parts):
    parts += [box((0, .10, .470), (.84, 4.10, .110), TRIM, .010, 1), box((0, .02, .520), (1.60, 4.10, .030), TRIM, 0, 1), box((0, 1.45, .400), (.52, .70, .160), TRIM, .030, 1)]
    parts += [tube([(-.80, -AXLE - LEAN * RADIUS, RADIUS - LEAN * AXLE), (.80, -AXLE - LEAN * RADIUS, RADIUS - LEAN * AXLE)], .045, TRIM, 10), turned([(-.11, .05), (-.08, .115), (0, .135), (.08, .115), (.11, .05)], 12, TRIM, (.02, -AXLE, RADIUS - LEAN * AXLE), (1, 0, 0)),
              tube([(-.74, AXLE, RADIUS + .02), (.74, AXLE, RADIUS + .02)], .040, TRIM, 8)]
    for s in SIDES:
        parts.append(tube([(s * .46, y, .430 - .085 * (1 - ((y + AXLE) / .62) ** 2)) for y in np.linspace(-AXLE - .62, -AXLE + .62, 7)], .024, TRIM, 6))
    parts.append(tube([(-.24, .70, .365), (-.24, -.62, .365), (-.30, -.78, .368), (-.55, -.94, .370), (-.80, -1.027, .368), (-.835, -1.035, .366)], .0215, RIM, 10))
    parts.append(turned([(-.30, .0), (-.30, .070), (.30, .070), (.30, 0)], 12, TRIM, (-.24, .05, .372), (0, 1, 0)))


def interior(parts):
    x, y, z = SEAT_AT
    # The front of the cab: a shelf under the screen, the driver's instruments on a bright panel, the engine under its cover between the seats.
    shelf = [(-.80, 1.90), (.80, 1.90), (.79, 2.02), (.70, 2.09), (.40, 2.150), (0, 2.170), (-.40, 2.150), (-.70, 2.09), (-.79, 2.02)]
    parts += [prism(shelf, "z", 1.330, 1.372, CABIN), box((0, 1.915, 1.235), (1.58, .030, .230), CABIN, .008, 1), box((x, 1.868, 1.180), (.560, .090, .018), CABIN, .006, 1)]
    pod = Matrix.Translation((-x, 1.862, 1.330)) @ Matrix.Rotation(-.30, 4, "X")
    items = [box((0, .030, 0), (.520, .080, .165), CABIN, .018, 3), box((0, -.0118, 0), (.486, .004, .136), STEEL, .0015, 1)]
    for u, v, r in ((-.150, 0, .052), (0, .002, .052), (.128, .034, .025), (.190, .034, .025), (.128, -.032, .025), (.190, -.032, .025)):
        items += [turned([(-.002, r), (.004, r), (.0045, r * .93), (.0015, r * .90)], 20, RIM, (u, -.0140, v), (0, -1, 0)), turned([(.0018, r * .92), (.0018, 0)], 18, TIRE, (u, -.0140, v), (0, -1, 0)),
                  badges.marked(2)(box)((u + r * .22, -.0166, v + r * .20), (r * .75, .0006, .0022), PLATE, 0, 1, rot=(0, .8, 0))]
    for o in items:
        o.data.transform(pod)
    parts += items
    parts += [box((0, 1.330, .930), (.390, .980, .330), CABIN, .050, 3), box((0, 1.130, 1.098), (.350, .330, .040), TRIM, .012, 2)]
    for k in (-x, x):
        parts += [box((k, y - .020, z - .045), (.440, .470, .130), SEAT, .045, 3), box((k, y - .020, z - .180), (.360, .400, .150), TRIM, .010, 1), box((k, y - .262, z + .235), (.430, .110, .470), SEAT, .045, 3, rot=(.16, 0, 0))]
    # A large wheel that lies nearly flat on its long column, with the gear lever beside it.
    m = Matrix.Translation((-x, y + .375, z + .300)) @ Matrix.Rotation(.62, 4, "X")
    items = [tube([(.215 * math.cos(a), .215 * math.sin(a), 0) for a in np.linspace(0, math.tau, 40, False)], .0125, TRIM, 8, True), turned([(-.42, .022), (-.070, .024), (-.055, .042), (-.004, .046), (.012, .036), (.016, 0)], 18, TRIM, (0, 0, 0), (0, 0, 1))]
    for a in (math.radians(25), math.radians(155), math.radians(270)):
        items.append(tube([(.03 * math.cos(a), .03 * math.sin(a), -.010), (.208 * math.cos(a), .208 * math.sin(a), 0)], .0085, TRIM, 6))
    items += [tube([(.02, .02, -.110), (.150, .060, -.090), (.250, .080, -.060)], .0050, RIM, 6), turned([(-.018, .010), (0, .015), (.012, .012), (.016, 0)], 12, TRIM, (.255, .081, -.058), (1, .3, .1)), tube([(-.02, .02, -.080), (-.140, .060, -.060), (-.190, .070, -.050)], .0045, TRIM, 6)]
    for o in items:
        o.data.transform(m)
    parts += items
    # The wall between cab and load bay, ribs along the walls behind.
    wall = [(s * (WALL(h) - .046), h) for s, h in [(1, h) for h in (.95, 1.30, 1.60, 1.90, 2.20, 2.27)] + [(-1, h) for h in (2.27, 2.20, 1.90, 1.60, 1.30, .95)]] + [(-.58, .95), (-.58, .73), (.58, .73), (.58, .95)]
    parts.append(prism(wall, "y", .915, .930, CABIN))
    for s in SIDES:
        for y_ in (.40, -.18, -.76, -1.34, -1.92):
            parts.append(sheet([[Vector((s * (WALL(h) - .044 - d), y_ + e, h)) for e, d in ((-.030, 0), (-.022, .022), (.022, .022), (.030, 0))] for h in (.95, 1.30, 1.62, 1.95, 2.24)], CABIN, (s, 0, 0)))
    parts += looking_glass(1.985, 1.900, (0, 2.000))


# --- Wheels ------------------------------------------------------------------------------------
def wheel():
    """A steel wheel for split tyres: a wide flat lip, a deep well, a rounded crown around a flat middle with five nuts, and a black cap that reaches almost to the lip."""
    t = .0925
    tire = [(.070, .212), (.080, .219), (.0895, .238), (t, .262), (.0905, .288), (.084, .308), (.074, .326), (.066, .338), (.054, .3455), (.034, .3492), (.029, .3440), (.023, .3440), (.020, RADIUS), (-.010, RADIUS), (-.013, .3440), (-.019, .3440), (-.024, .3492), (-.052, .3440), (-.074, .322), (-t, .280), (-.088, .235), (-.066, .210)]
    rim = [(.068, .2175), (.0790, .2215), (.0825, .2190), (.0815, .2120), (.0760, .2050), (.0720, .1980), (.0560, .1940), (.0540, .1760), (.0500, .1690), (.0220, .1640)]
    disc = [(.0200, .1660), (.0220, .1600), (.0320, .1550), (.0400, .1490), (.0425, .1420), (.0410, .1350), (.0340, .1260), (.0275, .1180), (.0265, .0680), (.0180, .0660)]
    parts = [spin([(x, r, TIRE if i else None) for i, (x, r) in enumerate(tire)], 24)]
    parts += [spin([(x, r, STEEL if i else None) for i, (x, r) in enumerate(q)], 28) for q in (rim[::-1], disc[::-1])]
    parts.append(spin([(.020, 0, None), (.020, .070, TIRE)], 16))
    parts.append(spin([(.0745, 0, None), (.0740, .0230, TRIM), (.0700, .0320, TRIM), (.0600, .0365, TRIM), (.0400, .0380, TRIM), (.0390, .0480, TRIM), (.0300, .0520, TRIM), (.0190, .0540, TRIM)], 20))
    parts.append(spin([(-.060, 0, None), (-.060, .205, TRIM)], 16))
    parts.append(spin([(-.068, .2200, None), (-.062, 0, TIRE)], 16))   # closes the inner side: one looks at it from behind and from below
    for i in range(5):
        _, a, b = polar(0, .0960, (i + .5) * math.tau / 5)
        parts.append(spin([(.0560, 0, None), (.0555, .0050, STEEL), (.0450, .0052, STEEL), (.0445, .0110, STEEL), (.0300, .0118, STEEL), (.0290, .0165, STEEL), (.0262, .0170, STEEL)], 6, (a, b)))
    _, a, b = polar(0, .1800, 2.9)
    parts.append(spin([(.0860, 0, None), (.0860, .0036, TRIM), (.0480, .0046, TRIM)], 6, (a, b)))   # the valve
    for o in parts:
        finish(o, 34)
    return join("wheel", parts)


# --- Light versions ------------------------------------------------------------------------------
def traffic(level_):
    far = level_ == "far"
    parts, hull = light(Shell(), level_, None, (offset(FLARE_I, -.004), ARCH_R), [DOOR_GLASS], ((FROM_FRONT, SCREEN), (FROM_BACK, BACK_R), (FROM_BACK, BACK_L)), .56)
    roof(parts, level_)
    right = []
    # The mudguards stand off the doors here too.
    lines = [walk(q, 4) for q in (FLARE_O, FLARE_I)]
    rows = []
    for t in np.linspace(0, .96, 9 if far else 5):
        o, i = lines[0](t), lines[1](t)
        x = OUTER(o.x)
        rows.append([Vector((flank(o.x, o.y) - .004, o.x, o.y)), Vector((x, *o.lerp(i, .10))), Vector((x - .008, i.x, i.y))])
    right.append(sheet(rows, PAINT, (-1, 0, 0)))
    n = 2 if far else 1
    box_ = lambda x0, x1, z0, z1, r, d: [frame_at(p.x, p.y, d) for p in rounded_box(x0, x1, z0, z1, r, n)]
    loops = [box_(.500, .795, .688, .868, .050, -.075), box_(.520, .779, .686, .822, .034, 0), box_(.540, .762, .708, .813, .026, -.002)] if far else [box_(.500, .795, .688, .868, .050, -.075), box_(.535, .766, .704, .816, .026, 0)]
    right.append(sheet([r + r[:1] for r in loops], CHROME, (0, -1, 0)))
    o = make("lens", [p + Vector((0, .001, 0)) for p in loops[-1]], [list(range(len(loops[-1])))], LAMP)
    if o.data.polygons[0].normal.y < 0:
        o.data.flip_normals()
    right.append(o)
    corner = Frame((.835, 2.285, 0), (.70, -.714, 0), (-.714, -.70, 0))
    right += [decal(hull, corner, box_of(-.070, .070, 1.148, 1.206), AMBER, .010), decal(hull, corner, box_of(-.060, .060, 1.108, 1.148), PRESSED, .010)]
    right += [decal(hull, FROM_BACK, box_of(.880, .944, .700, .776), AMBER, .012), decal(hull, FROM_BACK, box_of(.880, .944, .600, .676), RED_LAMP, .012), decal(hull, FROM_BACK, box_of(.818, .870, .528, .770), TIRE, .010)]
    m = put(1.064, 1.922, 1.7135)
    right.append(box(m, (.150, .022, .326), STEEL))
    if far:
        right.append(tube([put(.851, 1.816, 1.962), put(1.110, 1.940, 1.921), put(1.111, 1.947, 1.545), put(.906, 1.880, 1.442)], .008, RIM, 3))
        right += [decal(hull, FROM_BACK, box_of(.7405, .7495, .52, 2.30), TRIM, .004)]
        right.append(sheet([[wall_at(y, z, d) for z, d in ((1.398, .001), (1.421, .0100), (1.436, .0090), (1.456, .001))] for y in (-2.30, -.60, 1.150)], PAINT, (-1, 0, 0)))   # the line pressed along the walls
        parts += [decal(hull, FROM_BACK, box_of(-.0045, .0045, .52, 2.30), TRIM, .004)]
        parts += [decal(hull, SIDE_R, [(y + .005, .55), (y - .005, .55), (y - .005, 2.25), (y + .005, 2.25)], TRIM, .004) for y in LOAD_Y]
        right += [decal(hull, SIDE_R, [(1.194, .96), (1.184, .96), (1.184, 1.975), (1.194, 1.975)], TRIM, .004)]
        joint = [p for p in DOOR_LINE if p[0] > 1.86 and p[1] > .54]
        right += [ribbon(Skin(hull), SIDE_R, joint[::2], .010, TRIM, .005, step=.4)]
        parts += [sheet([[Vector((WALL(2.25) + d, y, z)) for d, z in ((.006, 2.302), (.050, 2.270), (.046, 2.250), (.002, 2.252))] for y in (-1.055, .803)], PAINT, (-1, 0, 0))]
    # The panel below the ridge on the right.
    parts.append(sheet([[wall_at(y, z, h) for z, h in ((.56, -.006), (.402, -.012), (.402, -.080))] for y in (-.862, .862)], PAINT, (-1, 0, 0)))
    # The grille's frame, its dark field and its bars.
    outline = [(-.428, .597), (.428, .597), (.4885, .950), (.455, .9735), (-.455, .9735), (-.4885, .950)] if far else [(-.428, .597), (.428, .597), (.485, .9735), (-.485, .9735)]
    parts += [sheet([[grille_at(x, z, d) for d in (-.055, 0)] for x, z in outline + outline[:1]], PAINT, (0, -1, 0))]
    o = parts[-1]
    if sum((p.center - put(0, 2.42, .78)).dot(p.normal) * p.area for p in o.data.polygons) < 0:
        o.data.flip_normals()
    us = (-1, 0, 1)
    parts.append(sheet([[grille_at(u * float(np.interp(z, (.597, .950, .9735), (.428, .4885, .455 if far else .485))), z) for z in (.597, .770, .950, .9735)] for u in us], PAINT, (0, -1, 0)))
    parts.append(sheet([[grille_at(u * opening_half(z), z, .003) for z in (.6125, .770, .9255)] for u in us], TIRE, (0, -1, 0)))
    if far:
        for z in BARS[1::3]:
            parts.append(sheet([[grille_at(u * opening_half(z), z + d, .006) for d in (-.010, .010)] for u in us], PAINT, (0, -1, 0)))
        parts.append(sheet([[grille_at(u * .36, z, .008) for z in (.845, .884)] for u in us], RIM, (0, -1, 0)))
        parts.append(sheet([[grille_at(x, z, .008) for x, z in ((-.034, .7365), (0, .782))], [grille_at(x, z, .008) for x, z in ((0, .691), (.034, .7365))]], RIM, (0, -1, 0)))
    parts += [front_bumper(level_), box((-.345, 2.496, .540), (.475, .012, .112), TRIM), decal(hull, FROM_BACK, box_of(-.484, -.202, .755, .963), TRIM, .006)]
    if far:
        parts += [box((0, -.02, .480), (.90, 4.30, .120), TRIM)]
    parts += both(right)
    return tilted([p for p in parts if p])


def least_light(p):
    """The least value of the baked shade at a point: hollows light themselves, which the bake does not know (see Spec)."""
    r = math.hypot(p.y, p.z)
    if 0 < p.x < .12 and r < .224:   # the disc of the wheel
        return .58 if .150 < r < .200 else .66 if .050 < r < .070 else .84
    if p.y > 2.28 and .45 < abs(p.x) < .82 and .60 < p.z < .98:
        return .80
    if p.y < -2.29 and abs(p.x) < .64 and .74 < p.z < 1.10:
        return .72
    if p.x > .93 and .50 < p.y < .70 and 1.18 < p.z < 1.40:
        return .7
    if p.x > .88 and .74 < p.y < .90 and 2.18 < p.z < 2.34:   # the end of the hood over the door's rail
        return .8
    if .80 < p.x < .91 and -1.10 < p.y < .84 and p.z > 2.275:   # the ends of the roof's grooves behind that hood
        return .88
    return 0


def build():
    parts, panes = [], []
    skin = shell(parts, panes)
    roof(parts)
    sides(parts, skin)
    nose_parts(parts, skin)
    mirrors(parts, skin)
    rear(parts, skin)
    underneath(parts)
    interior(parts)
    parts = [p for p in parts if p]
    tilted(parts + panes)
    return done(parts, panes, wheel())


if __name__ == "__main__":
    run(Spec("sg2", AXLE, RADIUS, .185, TRACKS, .220, lambda p: True, lift=.016, far_only=traffic, disc=STEEL, far_glass=False, bright=least_light), build)
