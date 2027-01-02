"""Builds the landau: a long, square-cut American luxury four-door in the style of the early 1980s.
See carkit.py for how to run it.

Its proportions were measured from photographs of a real car of the period: an upright radiator grille
with the hood's ridges running into it, paired square lamps, lamp towers on the ends of the fenders, a
padded roof with a narrow window behind the doors, and heavy bumpers. The maker's star stands on the grille.
Its size matches the "landau" preset in scripts/vehicles/vehicle_factory.gd.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import badges
from carkit import *
from coachwork import decal

AXLE, WHEEL_R, WHEEL_X, WHEEL_W = 1.490, .340, .785, .205
RIM_R = .222

# --- The shape -------------------------------------------------------------------------------

FRONT, BACK = 2.515, -2.765         # ends of the fenders; the bumpers reach further
NOSE_Y, TAIL_Y = 2.468, -2.700      # the faces between them
BOTTOM = Curve((2.52, .372), (1.95, .350), (1.84, .335), (1.05, .275), (-1.05, .275), (-1.80, .325), (-1.95, .340), (-2.77, .378))
LOW_W = Curve((2.52, .880), (2.2, .905), (1.9, .922), (1.1, .938), (-.3, .955), (-1.1, .950), (-1.9, .936), (-2.4, .908), (-2.77, .880))
MOULD_W = Curve((2.52, .890), (2.2, .918), (1.9, .936), (1.1, .955), (-.3, .976), (-1.1, .970), (-1.9, .952), (-2.4, .922), (-2.77, .890))
MOULD_Z = Curve((2.52, .500), (1.5, .493), (-.3, .491), (-1.5, .494), (-2.77, .512))
TRIM_Z = Curve((2.52, .728), (.8, .729), (-1.2, .723), (-1.8, .713), (-2.77, .702))
FOLD_W = Curve((2.52, .874), (2.2, .900), (1.6, .918), (.8, .926), (-.3, .936), (-1.2, .934), (-1.9, .922), (-2.4, .894), (-2.77, .867))
FOLD_Z = Curve((2.52, .842), (1.6, .872), (.82, .889), (-.27, .897), (-1.2, .894), (-1.75, .892), (-2.56, .874), (-2.77, .867))
EDGE_X = Curve((2.52, .850), (2.2, .872), (1.6, .886), (.82, .893), (-1.3, .895), (-1.8, .864), (-2.3, .850), (-2.77, .834))
EDGE_Z = Curve((2.52, .893), (2.34, .902), (1.63, .927), (.82, .952), (-1.2, .958), (-1.45, .962), (-1.8, .990), (-2.2, .982), (-2.58, .957), (-2.77, .951))
GAP_X = Curve((2.52, .797), (2.41, .795), (.80, .757), (.60, .755), (-1.6, .770), (-1.9, .782), (-2.77, .795))
GAP_Z = Curve((2.52, .868), (2.41, .873), (2.0, .904), (1.6, .926), (.8, .957), (.4, .945), (-1.6, .945), (-1.8, .998), (-2.2, .992), (-2.45, .974), (-2.70, .940), (-2.77, .932))
# The raised middle of the hood: a ridge from each shoulder of the grille, spreading towards the windscreen.
RIDGE_X = Curve((2.52, .350), (2.41, .352), (.90, .500), (.6, .52), (-1.6, .45), (-2.77, .45))
RIDGE_Z = Curve((2.52, .932), (2.41, .937), (1.88, .967), (1.10, .988), (.94, .985), (.8, .984), (.4, .945), (-1.6, .945), (-1.8, 1.020), (-2.2, 1.016), (-2.45, .998), (-2.70, .950), (-2.77, .940))
FOOT_X = Curve((2.52, .372), (2.41, .385), (2.2, .410), (.90, .585), (.6, .60), (-1.6, .62), (-2.77, .62))
FOOT_Z = Curve((2.52, .872), (2.41, .880), (2.0, .919), (1.6, .944), (1.10, .971), (.94, .979), (.8, .980), (.4, .945), (-1.6, .945), (-1.8, 1.014), (-2.2, 1.009), (-2.45, .991), (-2.70, .947), (-2.77, .938))
CROWN = Curve((2.52, .008), (.9, .014), (.4, 0), (-1.6, 0), (-1.8, .006), (-2.77, .006))

BELT, EAVE = .957, 1.385            # heights between which the windows stand
COVER = -.386                       # the padded cover starts here
BELT_W = Curve((.95, .835), (.75, .850), (.30, .872), (-.28, .887), (-1.2, .896), (-1.6, .893), (-1.85, .885))
EAVE_W = Curve((.45, .675), (.25, .690), (.0, .708), (-.35, .722), (-1.04, .722), (-1.45, .705))
ROOF_Z = Curve((.40, 1.404), (.30, 1.414), (.15, 1.424), (0, 1.430), (-.5, 1.434), (-1.0, 1.427), (-1.3, 1.418), (-1.45, 1.410))


def flank(y, light=()):
    """Half cross-section from the middle of the floor around to the middle of the top, as (x, z). light: the numbers of the corners that make up a light version."""
    low = BOTTOM(y)
    pts = [(0, low), (LOW_W(y) - .03, low), (LOW_W(y), low + .014), (MOULD_W(y), MOULD_Z(y)), (FOLD_W(y) + .022, TRIM_Z(y)),
           (FOLD_W(y), FOLD_Z(y)), (EDGE_X(y), EDGE_Z(y)), (GAP_X(y), GAP_Z(y)), (FOOT_X(y), FOOT_Z(y)), (RIDGE_X(y), RIDGE_Z(y)),
           (RIDGE_X(y) * .5, RIDGE_Z(y) + CROWN(y) * .75), (0, RIDGE_Z(y) + CROWN(y))]
    if light:
        return [Vector(pts[i]) for i in light]
    rows = [Vector(pts[0])]
    for i, r, n in ((1, .01, 2), (2, .008, 2), (3, .05, 3), (4, .06, 3), (5, .010, 4), (6, .012, 4), (7, .02, 2), (8, .05, 4), (9, .012, 4), (10, 0, 1)):
        rows += bend(pts[i - 1], pts[i], pts[i + 1], r, n) if n > 1 else [Vector(pts[i])]
    return rows + [Vector(pts[-1])]


def lower_body(stations=None, light=()):
    r = .010
    ys = [(FRONT - r + r * math.sin(a), r * (1 - math.cos(a))) for a in np.linspace(math.pi / 2, 0, 4)]
    for more in (np.linspace(FRONT - r, .90, 26)[1:], (.85, .80, .75, .6, .4), np.linspace(.2, -1.4, 13), (-1.5, -1.6, -1.65, -1.7, -1.75, -1.8, -1.85), np.linspace(-1.9, BACK + r, 14)):
        ys += [(float(v), 0) for v in more]
    ys += [(BACK + r - r * math.sin(a), r * (1 - math.cos(a))) for a in np.linspace(0, math.pi / 2, 4)[1:]]
    verts, faces, m = [], [], 0
    for y, inset in [(y, 0) for y in stations] if stations else ys:
        half = flank(y, light)
        lo, hi = half[0].y, half[-1].y
        half = [Vector((max(p.x - inset, 0) if p.x > 0 else 0, p.y + inset * (1 - 2 * (p.y - lo) / (hi - lo)))) for p in half]
        loop = half + [Vector((-p.x, p.y)) for p in reversed(half[1:-1])]
        m = len(loop)
        verts += [(p.x, y, p.y) for p in loop]
    n = len(stations or ys)
    faces = [[j * m + i, j * m + (i + 1) % m, (j + 1) * m + (i + 1) % m, (j + 1) * m + i] for j in range(n - 1) for i in range(m)]
    faces += [[j * m + i for i in range(m)] for j in (0, n - 1)]
    return solid(make("body", verts, faces, PAINT))


def front_wall(z, q=0.0):
    """Where the windscreen stands at height z; q goes from 0 in the middle to 1 at the corner."""
    h = z - BELT
    return .930 - 1.32 * h - (.130 - .06 * h) * q * q


def rear_wall(z, q=0.0):
    h = z - BELT
    return -1.862 + .860 * h + .045 * q * q


def side_wall(z, y):
    h = min(max((z - BELT) / (EAVE - BELT), -.2), 1)
    return BELT_W(y) + (EAVE_W(y) - BELT_W(y)) * h + .010 * math.sin(math.pi * max(h, 0))


def roof(x, y):
    return ROOF_Z(y) - .022 * (x / .7) ** 2


def around(z, d):
    """Half outline of the greenhouse at height z, from the middle of the windscreen to the middle of the rear window,
    drawn in by d."""
    f, b = Vector((side_wall(z, front_wall(z, 1)) - d, front_wall(z, 1) - d)), Vector((side_wall(z, rear_wall(z, 1)) - d, rear_wall(z, 1) + d))
    pts = [Vector((f.x * q, front_wall(z, q) - d)) for q in (0, .2, .4, .6, .75, .88)]
    side = [Vector((side_wall(z, y) - d, y)) for y in [f.y + (b.y - f.y) * t for t in np.linspace(.04, .955, 22).tolist()]]
    back = [Vector((b.x * q, rear_wall(z, q) + d)) for q in (.87, .7, .5, .25, 0)]
    return pts + bend(pts[-1], f, side[0], .030, 4) + side + bend(side[-1], b, back[0], .060, 6) + back


def greenhouse(levels=8, edge=(22, 45, 68, 90), inwards=(.86, .66, .42, .16), columns=None):
    """columns: which points of the outline a light version keeps."""
    rings = [[Vector((p.x, p.y, z)) for p in around(z, 0)] for z in np.linspace(.92, EAVE, levels).tolist()]
    for a in edge:
        s, c = math.sin(math.radians(a)), math.cos(math.radians(a))
        rings.append([Vector((p.x, p.y, EAVE + (roof(p.x, p.y) - EAVE) * s)) for p in around(EAVE, .034 * (1 - c))])
    if columns:
        rings = [[r[i] for i in columns] for r in rings]
    mid, rim = Vector((0, -.60)), rings[-1]
    for k in inwards:
        flat = [mid + (p.to_2d() - mid) * k for p in rim]
        rings.append([Vector((p.x, p.y, roof(p.x, p.y))) for p in flat])
    whole = [r + [Vector((-p.x, p.y, p.z)) for p in reversed(r[1:-1])] for r in rings]
    m = len(whole[0])
    verts = [p for r in whole for p in r] + [Vector((0, mid.y, roof(0, mid.y)))]
    faces = [[j * m + i, j * m + (i + 1) % m, (j + 1) * m + (i + 1) % m, (j + 1) * m + i] for j in range(len(whole) - 1) for i in range(m)]
    faces += [[(len(whole) - 1) * m + i, (len(whole) - 1) * m + (i + 1) % m, len(verts) - 1] for i in range(m)]
    o = make("cabin", verts, faces, PAINT)
    if sum(p.normal.z * p.area for p in o.data.polygons) < 0:
        o.data.flip_normals()
    # The padded cover takes the rear half of the roof and everything behind the rear doors.
    o.data.materials.append(mat(VINYL))
    bm = bmesh.new()
    bm.from_mesh(o.data)
    for at, normal in (((0, COVER, 0), (0, 1, 0)), ((0, -1.197, BELT), (0, 1, -.36))):
        bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], dist=1e-5, plane_co=at, plane_no=normal)
    for f in bm.faces:
        c = f.calc_center_median()
        if c.y < COVER and (c.z > EAVE or c.y < -1.197 + .36 * (c.z - BELT)):
            f.material_index = 1
    bm.to_mesh(o.data)
    bm.free()
    return o


# --- Outlines ----------------------------------------------------------------------------------

SIDES = (SIDE_R, SIDE_R.mirrored())
# Side windows from front to rear as (y, z), going around.
FRONT_PANE = [(.618, .968, .01), (.170, 1.328, .03), (-.257, 1.333, .02), (-.206, .972, .01)]
FRONT_FRAME = [(.718, .954, .004), (.196, 1.381, .02), (-.340, 1.386, .008), (-.274, .954, .004)]
REAR_PANE = [(-.468, 1.332, .02), (-.989, 1.327, .02), (-1.104, .974, .01), (-.405, .972, .01)]
REAR_FRAME = [(-.432, 1.386, .008), (-1.030, 1.380, .012), (-1.183, .954, .004), (-.364, .954, .004)]
OPERA = [(-1.103, 1.345), (-1.192, 1.337), (-1.328, .995), (-1.231, .992)]


def on_screen(q, z):
    return (side_wall(z, front_wall(z, 1)) * q, front_wall(z, q))


def on_rear(q, z):
    return (side_wall(z, rear_wall(z, 1)) * q, rear_wall(z, q))


def hood(x, y):
    """Height of the hood."""
    pts = [(0, RIDGE_Z(y) + CROWN(y)), (RIDGE_X(y) * .5, RIDGE_Z(y) + CROWN(y) * .75), (RIDGE_X(y), RIDGE_Z(y)), (FOOT_X(y), FOOT_Z(y)), (GAP_X(y), GAP_Z(y)), (EDGE_X(y), EDGE_Z(y))]
    return float(np.interp(abs(x), *zip(*pts)))


def on_hood(q, up=0.0):
    """Height at which the windscreen comes out of the hood, or a little above it."""
    z = .97
    for _ in range(8):
        z = hood(*on_screen(q, z))
    return z + up


def pane_outline(at, z_top, z_low, q_top, q_low, r):
    """Outline of the windscreen or the rear window, seen from above.  z_low is a height or a function of q."""
    top = [at(q, z_top) for q in np.linspace(0, q_top, 5)]
    low = [at(q, z_low(q) if callable(z_low) else z_low) for q in np.linspace(q_low, 0, 9)]
    pts = [(*p, .2) for p in top[:-1]] + [(*top[-1], r), (*low[0], r)] + [(*p, .2) for p in low[1:]]
    return mirror_x(pts)


# The lower edge of the windscreen and its bright strip follow the hood, which ends just before them.
SCREEN = pane_outline(on_screen, 1.362, lambda q: on_hood(q, .027), .945, .955, .03)
SCREEN_EDGE = pane_outline(on_screen, 1.378, lambda q: on_hood(q, .0105), .985, .985, .03)
REAR_GLASS = pane_outline(on_rear, 1.335, 1.090, .775, .765, .035)
REAR_EDGE = pane_outline(on_rear, 1.350, 1.075, .800, .790, .045)

ARCHES = ((AXLE, .405, .388), (-AXLE, .386, .379))      # (centre, half length, height)


def arch_at(arch, a, grow=0.0):
    """Point of the wheel opening at angle a (0 = front), moved outwards by grow. A little squarer than a circle."""
    y, half, high = arch
    c, s = math.cos(a), math.sin(a)
    k = (abs(c) ** 2.3 + abs(s) ** 2.3) ** (-1 / 2.3)
    return Vector((y + c * k * (half + grow), .335 + s * k * (high + grow)))


# --- More tools ----------------------------------------------------------------------------------

def bumper_path(side_y, corner, mid_y, x_from=0.0, start=None):
    """Half of a bumper seen from above: along the side, around the corner and to x_from; the whole of it for 0."""
    def across(x):
        return corner[1] + (mid_y - corner[1]) * (1 - (abs(x) / corner[0]) ** 1.6)
    xs = [x for x in (.80, .60, .40, .20, 0) if x > x_from] + ([x_from] if x_from else [])
    xs = xs if x_from or xs[-1] == 0 else xs + [0]
    path = [Vector((start or corner[0] + .012, side_y))] + bend((corner[0] + .012, side_y), corner, (.80, across(.80)), .045, 6)
    path += [Vector((x, across(x))) for x in xs]
    if not x_from:
        path += [Vector((-p.x, p.y)) for p in reversed(path[:-1])]
    return path


def tower(skin, y0, y1, z0, z1, x_in, grow, material, ribs=False):
    """A block around the end of a fender, as wide as the fender is at each height: the corner lamps. For the right side."""
    rows = []
    front = 1 if y1 > y0 else -1
    for z in np.linspace(z0, z1, 5).tolist():
        x = SIDE_R.shoot(skin, (y0, z))[0].x + grow
        rows.append([Vector((x_in, y0, z)), Vector((x, y0, z))] + [Vector((p.x, p.y, z)) for p in bend((x, y0), (x - .004, y1), (x_in, y1), .014, 5)] + [Vector((x_in, y1, z))])
    m = len(rows[0])
    fs = [[i * m + k, i * m + (k + 1) % m, (i + 1) * m + (k + 1) % m, (i + 1) * m + k] for i in range(4) for k in range(m)]
    o = [solid(make("tower", [p for r in rows for p in r], fs + [list(range(m)), list(range(4 * m, 5 * m))], material))]
    if ribs:
        for t in np.linspace(.12, .88, 7):
            o.append(box((x_in + (rows[2][1].x - x_in) * t, y1 + front * .0012, (z0 + z1) / 2), (.0045, .004, z1 - z0 - .012), RIM))
    # Bright frame: along the side, the front edge below and above, and down the inner edge.
    for z in (z0, z1):
        r = rows[0] if z == z0 else rows[-1]
        o.append(tube([r[1]] + r[2:7] + [r[-1]], .0042, CHROME, 6))
    o.append(tube([r[1] for r in rows], .0045, CHROME, 6))
    o.append(tube([r[-1] for r in rows], .0045, CHROME, 6))
    return o


def flare(skin, frame, arch, light=False):
    """The raised brow around a wheel opening with its bright lip. It dies away towards the moulding."""
    out, n = [], 8 if light else 40
    a0 = math.asin(.40 / 1.0) * .62
    for material, rings in ((PAINT, [(.008, .026), (.055, .022), (.100, -.006)]), (RIM, [(-.010, -.03), (-.008, .034), (.014, .034)])) if light else (
                            (PAINT, [(.010, .012), (.012, .028), (.050, .026), (.057, .022), (.092, .0005)]),
                            (CHROME, [(-.006, -.03), (-.007, .028), (-.004, .034), (.006, .035), (.012, .031), (.013, .020)])):
        m, vs = len(rings), []
        for i in range(n + 1):
            a = a0 + (math.pi - 2 * a0) * i / n
            for grow, off in rings:
                p = arch_at(arch, a, grow)
                h = frame.shoot(skin, arch_at(arch, a, max(grow, .02)))
                t = smooth(.40, .62, p.y)
                k = off * (.35 + .65 * t) if off > .001 and material == CHROME else (off * t if off > .001 else off)
                vs.append(Vector((h[0].x - frame.d.x * (k + (.0008 if material == PAINT else 0)), p.x, p.y)))
        fs = [[i * m + k, i * m + k + 1, (i + 1) * m + k + 1, (i + 1) * m + k] for i in range(n) for k in range(m - 1)]
        o = make("flare", vs, fs, material)
        if sum(p.normal.dot(frame.d) * p.area for p in o.data.polygons) > 0:
            o.data.flip_normals()
        out.append(o)
    return out


# --- Parts -------------------------------------------------------------------------------------

def header(x0, x1):
    """The painted face between the grille and the lamp tower, with the shelf behind the bumper."""
    profile = [(2.405, .872), (2.425, .869), (2.445, .860), (2.459, .845), (2.466, .826), (2.468, .80), (2.468, .612), (2.474, .601), (2.488, .597), (2.60, .590)]
    rows = []
    for t in (0, .03, .07, .13, .22, .5, 1):
        x = x0 + (x1 - x0) * t
        k = .030 * (1 - smooth(0, .15, t))         # it swings forward to meet the grille
        rows.append([Vector((x, y + k * smooth(.90, .80, z) * (1 if y < 2.48 else 0), z)) for y, z in profile])
    return sheet(rows, PAINT, (0, -1, -.4), "header")


GRILLE = (.345, .585, .920, .024)   # half width, bottom, top at the corners, how much higher the middle is


def grille_front(x):
    return 2.508 + .032 * (1 - abs(x) / GRILLE[0])


def nose(skin):
    side, out = [], []
    side.append(header(.385, .812))
    # Pair of square lamps in one bright frame.
    cx, cz, w, h = .598, .731, .404, .160
    y = NOSE_Y
    for dx, dz, sx, sz in ((0, h / 2 - .010, w, .020), (0, -h / 2 + .012, w, .024), (w / 2 - .008, 0, .016, h), (-w / 2 + .008, 0, .016, h)):
        side.append(box((cx + dx, y + .006, cz + dz), (sx, .030, sz), CHROME, .004, 1))
    side.append(box((cx, y - .002, cz), (w - .02, .010, h - .03), TRIM))
    for s in (1, -1):
        c = (cx + s * .0935, y + .007, cz + .001)
        side.append(box(c, (.166, .014, .106), TRIM, .006, 1))
        # The lens: upright flutes on a slightly bulging square.
        lens = [[Vector((c[0] + u * .076, c[1] + .0075 + .007 * (1 - u ** 4) * (1 - v ** 4) + (.0016 if k % 2 else 0), c[2] + v * .046)) for v in (-1, -.8, 0, .8, 1)] for k, u in enumerate(np.linspace(-1, 1, 25).tolist())]
        side.append(sheet(lens, LAMP, (0, -1, 0), "lens"))
    for z in np.linspace(cz - .045, cz + .045, 7):
        side.append(box((cx, y + .006, z), (.016, .010, .005), RIM))
    side.append(box((.598, y + .002, .640), (.42, .008, .006), CHROME))
    side += tower(skin, 2.449, 2.522, .600, .846, .814, .004, REFLECTOR, True)
    out += side + mirrored(side)
    # The grille: a bright shell with a low peak in the middle, and upright bars behind it.
    (hw, z0, z1, peak), plan = GRILLE, grille_front
    xs = [-hw, -hw + .024, -.16, 0, .16, hw - .024, hw]
    top = []
    for x in xs:
        up = z1 + peak * (1 - abs(x) / hw)
        p = plan(x)
        top.append([Vector((x, 2.440, up + .012)), Vector((x, p - .020, up + .003)), Vector((x, p - .006, up - .004)), Vector((x, p, up - .014)), Vector((x, p, up - .050)), Vector((x, p - .008, up - .056)), Vector((x, p - .04, up - .058))])
    out.append(sheet(top, CHROME, (0, -1, -1), "shell"))
    for s in (1, -1):
        rows = [[Vector((s * x, yy, z)) for x, yy in ((hw + .003, 2.44), (hw + .002, plan(hw) - .006), (hw - .004, plan(hw)), (hw - .020, plan(hw - .02)), (hw - .024, plan(hw - .024) - .005), (hw - .024, 2.46))] for z in (z0, .75, z1 - .004)]
        out.append(sheet(rows, CHROME, (-s, -1, 0), "shell"))
    out.append(sheet([[Vector((x, plan(x) - .030, z)) for z in (z0, z1 - .03)] for x in (-.33, 0, .33)], TRIM, (0, -1, 0)))
    for x in np.linspace(-.310, .310, 33).tolist():
        zt = z1 + peak * (1 - abs(x) / hw) - .054
        out.append(box((x, plan(x) - .017, (z0 + zt) / 2 + .004), (.0060, .024, zt - z0 - .008), RIM))
        out.append(box((x, plan(x) + .030, .5975), (.0060, .110, .008), RIM))
    out.append(box((0, 2.54, .5905), (.68, .13, .006), TRIM))
    # The star on top of the grille, and the name on the shell.
    out += badges.standing_lincoln((0, 2.478, z1 + peak + .003), .078)
    out.append(badges.word(badges.Place((-.262, plan(.262), z1 + peak * .24 - .032), (-.0925, 1, 0), (-.07, 0, 1)), "LINCOLN", .0150, INK, .115, -.004, .0012, .02, 1.15, .2))
    return out


def front_bumper():
    path = bumper_path(2.405, (.945, 2.598), 2.650)
    out = [rail(path, [(.590, .12), (.587, .050), (.576, .014), (.566, .003), (.535, .0), (.480, .0), (.468, .002), (.385, .012), (.369, .026), (.369, .10)], CHROME, 0)]
    band = bumper_path(2.468, (.945, 2.598), 2.650)
    out.append(rail(band, [(.527, .004), (.525, -.007), (.520, -.010), (.489, -.010), (.484, -.007), (.482, .004)], TRIM, 0))
    out.append(rail(band[1:-1], [(.509, -.006), (.509, -.0118), (.501, -.0118), (.501, -.006)], PLATE, 0))
    for s in (1, -1):
        y = 2.598 + .052 * (1 - (.342 / .945) ** 1.6)
        out.append(box((s * .342, y - .002, .478), (.046, .050, .172), CHROME, .008, 2))
        out.append(box((s * .342, y + .017, .478), (.030, .024, .160), TRIM, .007, 2))
        out.append(box((s * .62, 2.36, .345), (.30, .10, .05), TRIM))
    out.append(box((0, 2.33, .350), (1.7, .20, .10), TRIM, .02, 1))
    return out


def tail(skin):
    out, side = [], []
    side += tower(skin, -2.704, -2.772, .604, .866, .802, .004, TAIL)
    # Bright line inside each lamp, and the shelf behind the bumper.
    out += side + mirrored(side)
    y = TAIL_Y
    out.append(box((0, -2.735, .594), (1.80, .19, .012), PAINT, .004, 1))
    back = lambda x, z, bend=False: badges.Place((x, y - .001, z), (0, -1, 0))
    out += badges.lincoln(back(0, .857), .076)
    for x, text, wide in ((-.640, "Lincoln", .115), (.625, "Town Car", .135)):
        out += badges.shadowed(back(x, .853), text, .021, wide, slant=.35, bold=.0)
    # Wide bright recess with three red panels.
    out.append(box((0, y - .006, .712), (1.55, .012, .180), CHROME))
    out.append(box((0, y - .010, .797), (1.572, .026, .020), CHROME, .005, 2))
    rows = [[Vector((x, yy, z)) for yy, z in ((y - .008, .660), (y - .012, .652), (y - .034, .628), (y - .036, .614), (y - .02, .606))] for x in (-.786, .786)]
    out.append(sheet(rows, CHROME, (0, 1, -.5)))
    for s in (1, -1):
        out.append(box((s * .779, y - .010, .706), (.014, .026, .196), CHROME, .004, 1))
    for x0, x1, m in ((-.722, -.249, TAIL), (-.236, .236, RED), (.249, .722, TAIL)):
        c, w = (x0 + x1) / 2, x1 - x0
        out.append(box((c, y - .012, .7105), (w, .012, .100), TRIM, .003, 1))
        out.append(box((c, y - .016, .7105), (w - .010, .012, .090), m, .003, 1))
        for z in (.6735, .7475):
            out.append(box((c, y - .0221, z), (w - .034, .0012, .0022), PLATE))
        for sx in (1, -1):
            out.append(box((c + sx * (w / 2 - .017), y - .0221, .7105), (.0022, .0012, .076), PLATE))
    # Bumper with the number plate and the reversing lamps in it.
    path = bumper_path(-2.660, (.945, -2.858), -2.896)
    bumper = rail(path, [(.602, .13), (.600, .055), (.590, .014), (.579, .003), (.545, .0), (.455, .0), (.443, .002), (.385, .010), (.357, .024), (.357, .11)], CHROME, 0)
    skin_r = Skin(bumper)
    holes = [pocket(skin_r, FROM_BACK, rounded([(-.172, .507), (.172, .507), (.172, .352), (-.172, .352)], .006), .030, TRIM, .08)]
    for s in (1, -1):
        holes.append(pocket(skin_r, FROM_BACK, rounded([(s * .280 - .075, .463), (s * .280 + .075, .463), (s * .280 + .075, .386), (s * .280 - .075, .386)], .008), .012, TRIM, .08))
        at = FROM_BACK.shoot(skin_r, (s * .280, .425))[0]
        out.append(box(at + Vector((0, .008, 0)), (.134, .012, .060), REFLECTOR, .005, 2))
        band = bumper_path(-2.712, (.945, -2.858), -2.896, .195)
        band = [Vector((p.x * s, p.y)) for p in band]
        out.append(rail(band, [(.514, .004), (.512, -.007), (.507, -.010), (.466, -.010), (.461, -.007), (.459, .004)], TRIM, 0))
        out.append(rail(band[1:], [(.491, -.006), (.491, -.0118), (.483, -.0118), (.483, -.006)], PLATE, 0))
    cut(bumper, holes)
    out.append(bumper)
    out += number_plate(Vector((0, -2.878, .431)), True, PLATE, INK, (.305, .135), CHROME)
    out.append(box((0, -2.62, .345), (1.6, .10, .06), TRIM))
    for x in (.56, .62):
        out.append(tube([(x, -2.06, .378), (x, -2.2, .285), (x, -2.80, .270)], .024, RIM, 10))
    return out


DOOR_GAPS = ([(.774, .945), (.822, .889), (.832, .80), (.828, .68), (.806, .50), (.738, .300)],
             [(-.283, .950), (-.265, .895), (-.260, .80), (-.262, .68), (-.292, .50), (-.312, .300)],
             [(-1.158, .952), (-1.182, .897), (-1.206, .82), (-1.224, .755), (-1.216, .718), (-1.175, .697), (-1.115, .655), (-1.077, .600), (-1.052, .50), (-1.034, .300)])


def sides(skin_b, skin_c, cabin_cuts, glass):
    out = []
    bead = [(-.0085, .0), (-.007, .0055), (.0, .008), (.007, .0055), (.0085, .0)]
    for f in SIDES:
        # Doors, the joints of the fender ends, and the fuel door on the left.
        for line in DOOR_GAPS:
            out.append(ribbon(skin_b, f, smooth_line(line, 4), .0065, TRIM, .0014))
        out.append(ribbon(skin_b, f, [(2.336, .905), (2.336, .515)], .0045, TRIM, .0022, False, .025))
        out.append(ribbon(skin_b, f, [(-2.560, .960), (-2.560, .515)], .0045, TRIM, .0022, False, .025))
        # Thin bright line on the middle of the doors, and the heavier moulding below it, broken at the gaps.
        for y0, y1 in ((1.19, .836), (.822, -.254), (-.268, -1.212), (-1.800, -2.572)):
            out.append(sweep(skin_b, f, [(y0, TRIM_Z(y0)), (y1, TRIM_Z(y1))], [(-.0065, .0), (-.005, .005), (.005, .005), (.0065, .0)], CHROME, False, .15))
        for y0, y1 in ((2.333, 1.878), (1.098, .812), (.800, -.288), (-.300, -1.050), (-1.060, -1.122), (-1.856, -2.578)):
            line = [(y0, MOULD_Z(y0)), (y1, MOULD_Z(y1))]
            out.append(sweep(skin_b, f, [(a, b + .003) for a, b in line], bead, CHROME, False, .12))
            out.append(ribbon(skin_b, f, [(a, b - .013) for a, b in line], .0045, CHROME, .003, False, .15))
        out.append(sweep(skin_b, f, [(1.028, .300), (-1.030, .300)], [(-.020, .0), (-.018, .010), (-.004, .011), (.0, .014), (.010, .014), (.012, .0)], CHROME, False, .15))
        for arch in ARCHES:
            out += flare(skin_b, f, arch)
        # Low lamps: amber and clear ahead of the front wheel, red behind the rear one.
        for y0, y1, z0, z1, parts in ((2.238, 1.942, .398, .470, ((2.222, 2.118, AMBER), (2.112, 1.958, REFLECTOR))), (-2.328, -2.538, .433, .466, ((-2.336, -2.530, RED),))):
            out.append(patch("lamp", skin_b, f, [(y0, z1), (y1, z1), (y1, z0), (y0, z0)], CHROME, .006, .05))
            out.append(ribbon(skin_b, f, [(y0, z1), (y1, z1), (y1, z0), (y0, z0)], .008, CHROME, .005, True, .1, .004))
            for a, b, m in parts:
                e = .010 if m != RED else .007
                out.append(patch("lamp", skin_b, f, [(a, z1 - e), (b, z1 - e), (b, z0 + e), (a, z0 + e)], m, .0085, .05))
        # Door handles: a bright frame around a dark hollow, with the lock next to the front one.
        for y in (-.090, -1.022):
            r = rounded([(y + .070, .876), (y - .070, .876), (y - .070, .808), (y + .070, .808)], .010, 3)
            out.append(patch("handle", skin_b, f, r, CHROME, .005, .05))
            out.append(ribbon(skin_b, f, r, .010, CHROME, .004, True, .05, .006))
            out.append(patch("handle", skin_b, f, rounded([(y + .056, .841), (y - .056, .841), (y - .056, .820), (y + .056, .820)], .004, 2), TRIM, .0065, .05))
        out.append(patch("lock", skin_b, f, rounded([(-.182, .872), (-.222, .872), (-.222, .840), (-.182, .840)], .004, 2), CHROME, .005, .05))
        # Windows: bright frames with black seals, and the bar of the little pane.
        for pane, frame in ((FRONT_PANE, FRONT_FRAME), (REAR_PANE, REAR_FRAME)):
            inner = [Vector(p) for p in rounded(pane, .01, 3)]
            mid = [Vector(p[:2]) for p in pane]
            line = [Vector(p[:2]).lerp(Vector(q[:2]), .66) for p, q in zip(pane, frame)]
            line = [(*p, .012) for p in line]
            out.append(ribbon(skin_c, f, rounded(line, .012, 3), .028, CHROME, .0030, True, .08, .005))
            out.append(ribbon(skin_c, f, inner, .034, TRIM, .0022, True, .08, .002))
            glass.append(patch("glass", skin_c, f, inner, GLASS, -.006, .12))
        out.append(ribbon(skin_c, f, [(.345, .968), (.290, 1.226)], .020, TRIM, .002, False, .08, .003))
        out.append(ribbon(skin_c, f, [(-.955, .970), (-.884, 1.332)], .030, TRIM, .002, False, .08, .003))
        # The coach lamp on the post, in its bright frame, halfway between the frames of the windows.
        lamp = [(-.3465, 1.288), (-.3855, 1.288), (-.3515, 1.075), (-.3125, 1.075)]
        out += [patch("pillar", skin_c, f, lamp, RIM, .0035, .1), ribbon(skin_c, f, rounded(lamp, .003, 2), .006, CHROME, .004, True, .08, .002)]
        opera = rounded(OPERA, .018, 4)
        glass.append(patch("glass", skin_c, f, opera, GLASS, -.012, .12))
        out.append(ribbon(skin_c, f, opera, .016, VINYL, .0020, True, .08, .007))
        # Mirror: a square bright box on a short foot.
        s = -f.d.x
        out.append(box((s * 1.005, .318, 1.030), (.165, .075, .098), CHROME, .010, 2, (0, 0, s * .10)))
        out.append(box((s * 1.005, .2805, 1.030), (.148, .006, .082), REFLECTOR, .004, 1, (0, 0, s * .10)))
        out.append(tube([(s * .905, .345, .925), (s * .945, .335, .955), (s * .975, .322, .992)], .013, CHROME, 8))
        out.append(box((s * .915, .345, .924), (.040, .130, .022), CHROME, .008, 1))
    out.append(ribbon(skin_b, SIDES[1], rounded([(-1.787, .876), (-1.957, .876), (-1.957, .727), (-1.787, .727)], .03), .0050, TRIM, .0012, True))
    return out


def roof_cover(skin_b):
    """The soft bead around the lower edge of the padded cover, and the bright band where it starts."""
    out = []
    # Lower edge: where the cabin comes out of the fender.
    half = []
    for i in range(len(around(1.0, 0))):
        for z in np.arange(.94, 1.06, .004).tolist():
            p = around(z, 0)[i]
            h = FROM_TOP.shoot(skin_b, p)
            if h and h[0].z < z:
                break
        if p.y < -1.17:
            half.append(Vector((p.x, p.y, z + .004)))
    line = half + [Vector((-p.x, p.y, p.z)) for p in reversed(half[:-1])]
    out.append(tube(line, .011, VINYL, 7))
    # Bright band over the roof, joining the tops of the door posts.
    band = [(side_wall(z, COVER), COVER, z) for z in (1.372, EAVE)] + [(x, COVER, roof(x, COVER)) for x in (.685, .5, .25, 0)]
    pts = [Vector(p) + Vector((0, 0, .002)) for p in band]
    pts += [Vector((-p.x, p.y, p.z)) for p in reversed(pts[:-1])]
    out.append(sheet([[p + Vector((0, d, h)) for d, h in ((.022, -.002), (.018, .003), (-.018, .003), (-.022, -.002))] for p in pts], CHROME, (0, 0, -1)))
    return out


def top_side(skin_b, skin_c, glass):
    out = []
    screen, rear = rounded(SCREEN, .04), rounded(REAR_GLASS, .03)
    glass.append(patch("glass", skin_c, FROM_TOP, screen, GLASS, -.005, .10))
    glass.append(patch("glass", skin_c, FROM_TOP, rear, GLASS, -.005, .10))
    out.append(ribbon(skin_c, FROM_TOP, screen, .024, TRIM, .0012, True, .06, .001))
    out.append(ribbon(skin_c, FROM_TOP, rounded(SCREEN_EDGE, .04), .022, RIM, .0026, True, .06, .004))
    out.append(ribbon(skin_c, FROM_TOP, rear, .024, TRIM, .0014, True, .06, .001))
    out.append(ribbon(skin_c, FROM_TOP, rounded(REAR_EDGE, .04), .022, VINYL, .0026, True, .06, .007))
    # Hood and boot gaps, aerial. The wipers rest out of sight below the edge of the hood.
    for s in (1, -1):
        out.append(ribbon(skin_b, FROM_TOP, [(s * GAP_X(y), y) for y in np.linspace(2.415, .84, 9)], .0065, TRIM, .0014, False, .06))
        out.append(ribbon(skin_b, FROM_TOP, [(s * GAP_X(y), y) for y in np.linspace(-1.86, -2.70, 6)], .0060, TRIM, .0014, False, .06))
    out.append(ribbon(skin_b, FROM_TOP, [(x, on_screen(x / .84, on_hood(x / .84))[1] + .007) for x in np.linspace(-.752, .752, 21).tolist()], .0120, TRIM, .0014, False, .06))
    front = [(.80, 2.412), (.42, 2.412), (.392, 2.418), (.385, 2.438), (.340, 2.446), (0, 2.452)]
    front += [(-x, y) for x, y in reversed(front[:-1])]
    out.append(ribbon(skin_b, FROM_TOP, front, .0060, TRIM, .0014, False, .05))
    base = FROM_TOP.shoot(skin_b, (-.815, -2.020))[0]
    out.append(turned([(0, .016), (.012, .015), (.020, .007), (.030, .005)], 10, CHROME, base, (0, 0, 1)))
    out.append(tube([base, base + Vector((.01, -.055, .74))], .0030, CHROME, 5))
    return out


def interior():
    out = [box((0, .60, .800), (1.50, .50, .24), VINYL, .04, 2, (.05, 0, 0)), box((-.38, .400, .885), (.42, .12, .08), CABIN, .02, 2),
           box((0, .348, .800), (1.40, .012, .10), RIM, .003, 1), box((0, .10, .30), (.24, 1.0, .12), CABIN, .03, 2)]
    # Front bench in two halves, with armrests and headrests.
    for x in (-.37, .37):
        out.append(box((x, .00, .395), (.70, .58, .19), VINYL, .06, 2, (.10, 0, 0)))
        out.append(box((x, -.335, .700), (.70, .17, .60), VINYL, .06, 2, (.26, 0, 0), (.94, .8)))
        out.append(box((x, -.420, 1.080), (.29, .10, .16), VINYL, .04, 2, (.18, 0, 0)))
        out.append(box((x * .16, -.14, .66), (.10, .34, .09), VINYL, .03, 1))
    out.append(box((0, -1.02, .435), (1.46, .54, .20), VINYL, .06, 2, (.10, 0, 0)))
    out.append(box((0, -1.37, .735), (1.46, .17, .58), VINYL, .06, 2, (.32, 0, 0)))
    out.append(box((0, -1.66, .985), (1.44, .36, .025), VINYL, 0))
    for s in (1, -1):
        out.append(box((s * .815, -.18, .70), (.05, 1.9, .42), VINYL, .015, 1))
        out.append(box((s * .765, .10, .74), (.07, .44, .06), VINYL, .02, 1))
    # Steering wheel on the left (the car faces +Y, so its left is -X).
    m = Matrix.Translation((-.38, .235, .785)) @ Matrix.Rotation(math.radians(-62), 4, "X")
    out.append(tube([m @ Vector((math.cos(a) * .192, math.sin(a) * .192, 0)) for a in np.linspace(0, 2 * math.pi, 24, False)], .012, VINYL, 6, True))
    for a in (.15, math.pi - .15):
        out.append(tube([m @ Vector((0, 0, -.012)), m @ Vector((math.cos(a) * .188, math.sin(a) * .188, 0))], .012, RIM, 5))
    out.append(box(m @ Vector((0, 0, -.008)), (.13, .09, .03), VINYL, .012, 1, (math.radians(-62), 0, 0)))
    out.append(tube([m @ Vector((0, 0, .0)), m @ Vector((0, 0, -.22))], .034, CABIN, 10))
    out.append(box((0, .275, 1.318), (.24, .025, .055), TRIM, .01, 1))
    return out


# --- Wheel (centred on its axle; +X is the outer side) ----------------------------------------

def wheel():
    w, r, rim = WHEEL_W * .5, WHEEL_R, RIM_R
    tire = [(-w + .022, rim - .004), (-w + .004, rim + .02), (-w, r - .060), (-w + .012, r - .016), (-w + .030, r - .002),
            (-.036, r), (-.034, r - .008), (-.026, r - .008), (-.024, r), (.024, r), (.026, r - .008), (.034, r - .008), (.036, r),
            (w - .030, r - .002), (w - .012, r - .016),
            (w, r - .060), (w - .0016, .2495), (w - .0004, .2480), (w - .0020, .2330), (w - .0040, .2315), (w - .016, rim - .004)]
    parts = [lathe(tire, 24, lambda i: PLATE if i in (17,) else TIRE)]
    # The cover: a polished outer ring, twenty-four fins and a brushed middle with a low cone.
    ring = [(w - .020, rim - .002), (w - .006, rim + .001), (w - .003, rim - .004), (w - .006, rim - .013), (w - .014, rim - .020), (w - .022, rim - .023), (w - .034, rim - .024)]
    parts.append(lathe(ring, 24, lambda i: CHROME if i < 3 else RIM))
    x0 = w - .022
    parts.append(lathe([(x0 - .016, .0), (x0 - .016, rim - .02)], 12, lambda i: TRIM))
    parts.append(lathe([(x0 - .016, .139), (x0 - .002, .139), (x0 + .002, .134), (x0 + .006, .090), (x0 + .007, .083), (x0 + .012, .080), (x0 + .019, .040), (x0 + .021, .0)], 18, lambda i: RIM))
    vs, fs = [], []
    for k in range(24):
        a = 2 * math.pi * k / 24
        c, s = math.cos(a), math.sin(a)
        b = len(vs)
        for rad, half, x in ((.136, .0078, x0 - .001), (.166, .0110, x0 + .001), (.200, .0128, x0 + .001)):
            for dx, t in ((-.014, -half), (-.0015, -half), (.001, 0), (-.0015, half), (-.014, half)):
                vs.append((x + dx, c * rad - s * t, s * rad + c * t))
        fs += [[b + i * 5 + j, b + i * 5 + j + 1, b + (i + 1) * 5 + j + 1, b + (i + 1) * 5 + j] for i in range(2) for j in range(4)]
    fins = make("fins", vs, fs, RIM)
    if sum(p.normal.x * p.area for p in fins.data.polygons) < 0:
        fins.data.flip_normals()
    parts.append(fins)
    parts.append(lathe([(-w + .022, rim - .004), (-w + .05, rim - .02), (-w + .05, .05), (-w + .05, .0)], 12, lambda i: TRIM))
    for o in parts:
        if o is not fins:
            solid_normals(o)
        finish(o, 40)
    # Open discs and rings show the side that faces out.
    for o in parts[1:4]:
        if sum(p.normal.x * p.area for p in o.data.polygons) < 0:
            o.data.flip_normals()
    if sum(p.normal.x * p.area for p in parts[5].data.polygons) > 0:
        parts[5].data.flip_normals()
    return join("wheel", parts)


# --- Putting it together -----------------------------------------------------------------------

def quad(x0, x1, z0, z1, y, material, back=False):
    """An upright sheet across the car."""
    return sheet([[Vector((x, y, z)) for z in (z0, z1)] for x in (x0, x1)], material, (0, 1 if back else -1, 0))


def traffic(level):
    """The car from 68 m on, drawn from the same curves with few points: halved again and again, the detailed one had lost its lamps, and the bonnet came through them."""
    far = level == "far"
    corners = (0, 1, 2, 3, 5, 6, 7, 8, 9, 11) if far else (0, 2, 3, 5, 6, 9, 11)
    body = lower_body([FRONT, 2.40, 1.95, 1.50, 1.00, .80, .40, -.30, -1.10, -1.60, -1.80, -2.20, -2.55, BACK] if far else [FRONT, 1.95, .95, .40, -1.10, -1.60, -1.80, BACK], corners)
    body.data.materials.append(mat(TRIM))
    for p in body.data.polygons:
        p.material_index = int(p.normal.z < -.6 and p.center.z < .45)
    # The front and the rear between the fenders step back from their tips; the bumpers have room below.
    cuts = [prism([(-.812, NOSE_Y), (.812, NOSE_Y), (.812, 2.8), (-.812, 2.8)], "z", .40, 1.2, PAINT), prism([(-.798, TAIL_Y), (.798, TAIL_Y), (.798, -3.1), (-.798, -3.1)], "z", .40, 1.2, PAINT),
            prism([(2.43, .2), (2.85, .2), (2.85, .598), (2.43, .598)], "x", -1.2, 1.2, TRIM), prism([(-2.655, .2), (-3.0, .2), (-3.0, .600), (-2.655, .600)], "x", -1.2, 1.2, TRIM)]
    for arch in ARCHES:
        line = [arch_at(arch, a) for a in np.linspace(.30, math.pi - .30, 9 if far else 6)]
        line += [Vector((arch[0] - arch[1] - .035, .20)), Vector((arch[0] + arch[1] + .035, .20))]
        cuts += [prism(line, "x", s * .55, s * 1.2, TRIM) for s in (1, -1)]
    cut(body, cuts)
    # Of the outline's 43 points: the bow of the windscreen, its corner, the side, the corner behind and the rear window.
    n = len(around(1.0, 0))
    cab = greenhouse(3, (45, 90), (.55,), [0, 3, 6, 9, 16, 24, 31, 33, 35, 37, 40, n - 1]) if far else greenhouse(2, (60,), (.6,), [0, 4, 7, 20, 31, 34, 37, n - 1])
    k, skin = 2 if far else 1, Skin(body)
    parts, right = [body, cab], []
    for edge, line, material in ((SCREEN_EDGE, SCREEN, RIM), (REAR_EDGE, REAR_GLASS, VINYL)):
        if far:
            parts.append(decal(cab, FROM_TOP, rounded([p[:2] for p in edge[::2]], .04, k), material, .006))
        parts.append(decal(cab, FROM_TOP, rounded([p[:2] for p in line[::2]], .04, k), GLASS, .012))
    for frame, pane in ((FRONT_FRAME, FRONT_PANE), (REAR_FRAME, REAR_PANE)):
        if far:
            right.append(decal(cab, SIDE_R, [(p[0] + (q[0] - p[0]) * .5, max(p[1] + (q[1] - p[1]) * .5, .960)) for p, q in zip(pane, frame)], RIM, .006))
        right.append(decal(cab, SIDE_R, [p[:2] for p in pane], GLASS, .012))
    right.append(decal(cab, SIDE_R, OPERA, GLASS, .012))
    # The grille: a bright shell with its low peak, dark inside, with fewer and wider bars.
    hw, z0, z1, peak = GRILLE
    line = [(-hw, .614), (hw, .614), (hw, z1), (0, z1 + peak), (-hw, z1)]      # its lower corners clear of the bumper, or the baked sky blackens them
    shell = prism(line, "y", 2.440, grille_front(hw), CHROME)
    parts += [shell, quad(-.318, .318, z0 + .008, .868, 2.516, TRIM)]
    count_, wide = (12, .013) if far else (7, .020)
    parts += [quad(x - wide, x + wide, z0 + .008, .866, 2.522, RIM) for x in np.linspace(-.295, .295, count_).tolist()]
    # Two square lamps in a bright frame, and the lamps that wrap around the ends of the fenders.
    right += [quad(.396, .800, .651, .811, NOSE_Y + .012, CHROME), quad(.412, .784, .668, .796, NOSE_Y + .016, TRIM)]
    right += [quad(x - .078, x + .078, .682, .782, NOSE_Y + .022, LAMP) for x in (.5045, .6915)]
    for y0, y1, z, h, x0, material in ((2.449, FRONT + .008, .723, .246, .814, REFLECTOR), (-2.704, BACK - .008, .735, .262, .802, TAIL)):
        x1 = SIDE_R.shoot(skin, (y0, z))[0].x + .006
        right.append(box(((x0 + x1) / 2, (y0 + y1) / 2, z), (x1 - x0, abs(y1 - y0), h), material))
    # The tail: three red panels in a bright recess.
    parts.append(quad(-.786, .786, .612, .808, TAIL_Y - .010, CHROME, True))
    parts += [quad(a, b, .664, .757, TAIL_Y - .018, m, True) for a, b, m in ((-.722, -.249, TAIL), (-.236, .236, RED), (.249, .722, TAIL))]
    # Bumpers with their black bands, and the painted shelf behind each.
    for y, corner, mid, top, low, band in ((2.405, 2.598, 2.650, .590, .369, (.482, .527)), (-2.660, -2.858, -2.896, .602, .357, (.459, .514))):
        s = 1 if y > 0 else -1
        half = [Vector((.957, y)), Vector((.950, corner - .035 * s)), Vector((.900, corner + .003 * s))] + ([Vector((.45, (corner + 2 * mid) / 3))] if far else [])
        path = half + [Vector((-p.x, p.y)) for p in reversed(half)]
        parts.append(rail(path, [(top, .030), (top - .014, .006), (low + .10, .0), (low + .008, .014), (low, .030)], CHROME, 0))
        parts.append(rail(path, [(band[1], .010), (band[1] - .002, -.008), (band[0] + .002, -.008), (band[0], .010)], TRIM, 0))
        shelf = make("shelf", [Vector((p.x * .972, p.y - .024 * s * (abs(p.y) > abs(y) + .1), top - .001)) for p in path], [list(range(len(path)))], PAINT)
        if shelf.data.polygons[0].normal.z < 0:
            shelf.data.flip_normals()
        parts.append(shelf)
    parts.append(quad(-.165, .165, .358, .502, -2.908, PLATE, True))
    if far:
        for f in SIDES:
            for arch in ARCHES:
                parts += flare(skin, f, arch, True)
        for y0, y1 in ((2.333, 1.915), (1.060, -1.090), (-1.900, -2.578)):
            right.append(decal(body, SIDE_R, [(y0, MOULD_Z(y0) - .012), (y1, MOULD_Z(y1) - .012), (y1, MOULD_Z(y1) + .012), (y0, MOULD_Z(y0) + .012)], RIM, .008))
        right.append(decal(body, SIDE_R, [(1.028, .290), (-1.030, .290), (-1.030, .314), (1.028, .314)], RIM, .006))
        right += [decal(body, SIDE_R, [(2.238, .398), (1.945, .398), (1.945, .470), (2.238, .470)], AMBER, .008), decal(body, SIDE_R, [(-2.328, .433), (-2.538, .433), (-2.538, .466), (-2.328, .466)], RED, .008)]
        right.append(tube([Vector((side_wall(z, COVER), COVER, z)) + Vector((.004, 0, 0)) for z in (.965, 1.372)] + [Vector((x, COVER, roof(x, COVER) + .004)) for x in (.665, .33, 0)], .014, RIM, 4))
    right.append(box((1.005, .318, 1.030), (.165, .075, .098), CHROME))
    right = [o for o in right if o]
    return [o for o in parts if o] + right + mirrored(right)


def build():
    body, cab = lower_body(), greenhouse()
    skin_b, skin_c = Skin(body), Skin(cab)
    smooth_body, smooth_cab = body.copy(), cab.copy()
    smooth_body.data, smooth_cab.data = body.data.copy(), cab.data.copy()
    glass, cabin_cuts = [], []
    extra = nose(skin_b) + front_bumper() + tail(skin_b) + sides(skin_b, skin_c, cabin_cuts, glass) + top_side(skin_b, skin_c, glass) + interior()
    extra += roof_cover(skin_b)
    # The front and the rear between the fenders step back from their tips, and the bumpers have room below.
    cuts = [prism([(s * .385, 2.41), (s * .812, 2.41), (s * .812, 2.8), (s * .385, 2.8)], "z", .40, 1.2, PAINT) for s in (1, -1)]
    cuts.append(prism([(-.40, 2.455), (.40, 2.455), (.40, 2.9), (-.40, 2.9)], "z", .41, 1.21, PAINT))
    cuts.append(prism([(-.798, TAIL_Y), (.798, TAIL_Y), (.798, -3.1), (-.798, -3.1)], "z", .40, 1.2, PAINT))
    cuts.append(prism([(2.43, .2), (2.85, .2), (2.85, .598), (2.43, .598)], "x", -1.2, 1.2, TRIM))
    cuts.append(prism([(-2.655, .2), (-3.0, .2), (-3.0, .600), (-2.655, .600)], "x", -1.2, 1.2, TRIM))
    for arch in ARCHES:
        a0 = .30
        line = [arch_at(arch, a) for a in np.linspace(a0, math.pi - a0, 34)]
        line += [Vector((arch[0] - arch[1] - .035, .20)), Vector((arch[0] + arch[1] + .035, .20))]
        cuts += [prism(line, "x", s * .55, s * 1.2, TRIM) for s in (1, -1)]
    well = [arch_at(ARCHES[1], a) for a in np.linspace(.05, math.pi - .05, 24)]
    for back, low in ((-.98, .30), (-1.52, .75)):
        room = prism(rounded([(-.80, .70), (.80, .70), (.80, back), (-.80, back)], .10), "z", low, 2.0, CABIN)
        cut(room, wheel_houses(well, .55, CABIN))
        cuts.append(room)
    beside_wheels(extra, well, .55)
    cut(body, cuts)
    thicken(cab, .03)
    windows = [prism(rounded(p, .01, 3), "x", -1.3, 1.3, TRIM) for p in (FRONT_PANE, REAR_PANE)] + [prism(rounded(OPERA, .018, 4), "x", -1.3, 1.3, VINYL)]
    cut(cab, windows + [prism(rounded(SCREEN, .04), "z", .5, 2.0, TRIM), prism(rounded(REAR_GLASS, .03), "z", .5, 2.0, TRIM)])

    def under_glass(f):
        c = f.calc_center_median()
        return c.z > .80 and rear_wall(c.z, min(abs(c.x) / .88, 1)) + .01 < c.y < front_wall(c.z, min(abs(c.x) / .84, 1)) - .01 and abs(c.x) < side_wall(c.z, c.y) - .005

    trim_hidden(body, under_glass)
    keep_reflections(body, smooth_body, True)
    keep_reflections(cab, smooth_cab, True)
    for o in (smooth_body, smooth_cab):
        bpy.data.objects.remove(o)
    extra = [o for o in extra if o]
    for o in extra:
        finish(o)
    print("PARTS", count(body), count(cab), sorted(((count(o), o.name) for o in extra), reverse=True)[:14])
    car, pane = join("body", [body, cab] + extra), join("glass", glass)
    for p in pane.data.polygons:
        p.use_smooth = True
    return car, pane, wheel()


if __name__ == "__main__":
    run(Spec("landau", AXLE, WHEEL_R, WHEEL_W, WHEEL_X, RIM_R,
             lambda q: True, .017, traffic, STEEL, far_glass=False), build)
