"""Builds the coupe: a sharp-edged fastback in the style of a French sports coupe of the early 1970s.
See carkit.py for how to run it.

Its cues are period ones: a wedge nose with four round lamps in a black grille, a fold along the flank, a
long raked windscreen, louvres behind the side windows and a glass hatch. The maker's lozenge in the grille, the model's name on the tail and in a round badge behind the windows.
Its size matches the "coupe" preset in scripts/vehicles/vehicle_factory.gd.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import badges
from carkit import *
from coachwork import decal, tub

AXLE, WHEEL_R, WHEEL_X, WHEEL_W = 1.22, .293, .69, .175
RIM_R = .184
ARCH_F, ARCH_B = .330, .320
PLATE_TEXT = "4127 YJ 75"

# --- The shape -------------------------------------------------------------------------------

FRONT, BACK = 2.065, -2.085
HALF_W = Curve((2.065, .770), (1.9, .782), (1.6, .797), (1.22, .806), (.6, .812), (0, .814), (-1.22, .810), (-1.7, .790), (-2.085, .752))
FOLD = Curve((2.065, .682), (1.5, .684), (0, .686), (-1.3, .690), (-2.085, .706))         # height of the fold along the flank
EDGE_IN = Curve((2.065, .020), (1.9, .026), (1.5, .040), (1.0, .056), (.7, .066), (-1.4, .066), (-1.9, .050), (-2.085, .040))
EDGE_Z = Curve((2.065, .708), (1.95, .718), (1.6, .755), (1.2, .790), (.8, .818), (.5, .834), (-1.6, .838), (-2.085, .832))
MID_Z = Curve((2.065, .757), (1.95, .787), (1.79, .822), (1.5, .860), (1.2, .886), (.95, .902), (.6, .905), (.4, .89), (-1.0, .86),
              (-1.7, .842), (-2.085, .836))
BOTTOM = Curve((2.065, .338), (1.88, .325), (1.55, .285), (1.45, .285), (.98, .205), (-.98, .205), (-1.45, .300), (-1.6, .312), (-2.085, .365))
NOSE = Curve((.33, .150), (.37, .110), (.45, .075), (.60, .025), (.70, .004), (.757, .0))
REAR = Curve((.36, .110), (.69, .012), (.722, .0), (.76, .022), (.80, .048), (.85, .082))
ROOF = Curve((1.02, .85), (.90, .920), (.58, 1.098), (.27, 1.258), (.16, 1.288), (0, 1.304), (-.31, 1.310), (-.75, 1.300), (-1.0, 1.276),
             (-1.10, 1.244), (-1.39, 1.122), (-1.616, 1.021), (-1.81, .934), (-1.995, .860), (-2.003, .80))
CABIN_W = Curve((1.0, .690), (.77, .712), (.3, .736), (-.2, .742), (-1.1, .742), (-1.6, .730), (-2.03, .700))
CROWN = 2.6         # how flat the hood is across


def cabin_side(z, y):
    h = max(z - .835, -.06)
    return CABIN_W(y) - .40 * h - .22 * h * abs(h)


def cabin_top(x, y):
    front = smooth(-.1, .75, y)
    back = smooth(-.7, -1.2, y)
    return ROOF(y + (.13 + .15 * front) * smooth(-.1, .25, y) * x * x) - (.13 - .08 * back) * x * x


SILL_ROWS = 5       # rows of the cross-section below the bright strip


def flank(y, light=False):
    """Half cross-section from the bottom edge up to the hood, as (x, z). light: its corners alone."""
    w, low, fold, top = HALF_W(y), BOTTOM(y), FOLD(y), EDGE_Z(y)
    edge = w - EDGE_IN(y)
    # Between the wheels the lowest part is a black sill, set back a little.
    sill = 1 - smooth(.90, 1.0, abs(y))
    zs = .300 * sill + (low + .03) * (1 - sill)
    slope = (MID_Z(y) - top) * CROWN / edge
    pts = [(w - .30, low), (w - .085 * sill - .05 * (1 - sill), low), (w - .062 * sill - .036 * (1 - sill), zs - .004),
           (w - .030 - .012 * sill, zs + .002), (w - .006, .47), (w, fold), (edge, top), (edge - .2, top + .2 * slope)]
    if light:
        return [Vector(p) for p in (pts[2], pts[4], pts[5], (edge + .010, top - .018), (edge - .012, top + .002))]
    rows = []
    for i, r, n in ((1, .02, 3), (2, .002, 2), (3, .004, 2), (4, .12, 3), (5, .030, 5), (6, .016, 4)):
        rows += bend(pts[i - 1], pts[i], pts[i + 1], r, n)
    return rows


def bulge(x, y):
    """The raised middle of the hood: two flat lobes with a shallow channel between them."""
    s = abs(x)
    ramp = min(max((1.62 - y) / .12, 0), 1) * smooth(.955, .965, y)
    channel = .65 * smooth(1.13, 1.25, y) * (1 - min(max((s - .055) / .03, 0), 1))
    return .022 * ramp * min(max((.43 - s) / .045, 0), 1) * (1 - channel)


def place(x, y, z):
    """Bows the ends in plan and leans them in profile."""
    q = abs(x) / .72
    f, b = smooth(1.25, 2.0, y), smooth(-1.5, -2.03, y)
    return Vector((x, y - .10 * f * q ** 2.2 - NOSE(z) * f + .045 * b * q ** 2 + REAR(z) * b, z))


def lower_body(across=(0, .066, .072, .104, .112, .30, .468, .478, .532, .542, .66, .78, .88, .95, 1.0), stations=None):
    """stations: a few places along the car for its light versions, each with the corners of the cross-section alone."""
    # Close pairs of rows and columns keep the edges of the hood's raised part crisp.
    across = [-t for t in reversed(across[1:])] + list(across)
    # Stations from nose to tail, as (y, how far the section is drawn in): both ends have a small round.
    r = .040
    ys = [(FRONT - r + r * math.sin(a), r * (1 - math.cos(a))) for a in np.linspace(math.pi / 2, 0, 5)]
    for more in (np.linspace(FRONT - r, 1.66, 7)[1:], (1.625, 1.615, 1.505, 1.495), np.linspace(1.40, .98, 6), (.965, .955), np.linspace(.88, -1.98, 34)):
        ys += [(v, 0) for v in more]
    r = .022
    ys += [(BACK + r - r * math.sin(a), r * (1 - math.cos(a))) for a in np.linspace(0, math.pi / 2, 4)]
    if stations:
        ys = [(y, 0) for y in stations]
    sections = []
    for y, inset in ys:
        rows = flank(y, bool(stations))
        lo, hi = rows[0].y, rows[-1].y
        sections.append((y, inset, [Vector((p.x - inset, p.y + inset * (1 - 2 * (p.y - lo) / (hi - lo)))) for p in rows]))
    m, nx, n = len(sections[0][2]), len(across), len(sections)

    index, verts, faces, black = {}, [], [], []

    def v(j, i, k):
        """Station j, column i, row k; the last row is the top surface."""
        key = (j, i, k)
        if key not in index:
            y, inset, rows = sections[j]
            t, p = across[i], rows[k]
            z = p.y
            if k > 0:
                crown = (MID_Z(y) - inset - rows[-1].y) * (1 - abs(t) ** CROWN)
                z += crown * ((p.y - rows[0].y) / (rows[-1].y - rows[0].y)) ** 3
                if k == m - 1:
                    z += bulge(t * p.x, y)
            index[key] = len(verts)
            verts.append(place(t * p.x, y, z))
        return index[key]

    for j in range(n - 1):
        for k in range(m - 1):
            for i in (0, nx - 1):
                faces.append([v(j, i, k), v(j, i, k + 1), v(j + 1, i, k + 1), v(j + 1, i, k)])
                if not stations and k < SILL_ROWS and abs(sections[j][0]) < 1.0 and abs(sections[j + 1][0]) < 1.0:
                    black.append(len(faces) - 1)
        for i in range(nx - 1):
            for k in (0, m - 1):
                faces.append([v(j, i, k), v(j, i + 1, k), v(j + 1, i + 1, k), v(j + 1, i, k)])
    for j in (0, n - 1):
        for k in range(m - 1):
            for i in range(nx - 1):
                faces.append([v(j, i, k), v(j, i + 1, k), v(j, i + 1, k + 1), v(j, i, k + 1)])
    o = make("body", verts, faces, PAINT)
    o.data.materials.append(mat(TRIM))
    for i in black:
        o.data.polygons[i].material_index = 1
    return solid(o)


def greenhouse(stations=None, side_rows=6, top_rows=7, soft=(.25, .5, .75)):
    ys = list(np.linspace(1.0, .30, 15)) + [.26, .22, .16, .08] + list(np.linspace(0, -.90, 11)) + [-.96, -1.02, -1.06, -1.09, -1.12, -1.16, -1.22]
    ys += list(np.linspace(-1.30, -1.96, 10)) + [-1.995, -2.003]
    z0, rows = .80, []
    for y in stations or ys:
        z = z0
        # Climb the side until it meets the roof.
        while z < 1.5 and cabin_top(cabin_side(z, y), y) > z:
            z += .001
        zc = max(z, z0 + .001)
        xc = cabin_side(zc, y)
        # Soft edge along the roof, crisp edge along the hatch.
        r = min(.055 - .035 * smooth(-.95, -1.12, y), (zc - z0) * .45)
        corner, zs, xt = Vector((xc, 0, zc)), zc - r * .93, xc - r
        side = [Vector((cabin_side(z0 + (zs - z0) * i / side_rows, y), 0, z0 + (zs - z0) * i / side_rows)) for i in range(side_rows + 1)]
        top = [Vector((xt * (1 - i / top_rows), 0, max(cabin_top(xt * (1 - i / top_rows), y), z0))) for i in range(top_rows + 1)]
        arc = [(1 - t) ** 2 * side[-1] + 2 * t * (1 - t) * corner + t * t * top[0] for t in soft]
        half = side + arc + top
        rows.append([Vector((p.x, y, p.z)) for p in half + [Vector((-p.x, 0, p.z)) for p in reversed(half[:-1])]])
    m = len(rows[0])
    faces = [[j * m + i, j * m + i + 1, (j + 1) * m + i + 1, (j + 1) * m + i] for j in range(len(rows) - 1) for i in range(m - 1)]
    o = make("cabin", [p for r in rows for p in r], faces, PAINT)
    bm = bmesh.new()
    bm.from_mesh(o.data)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4)
    bm.normal_update()
    if sum(f.normal.z for f in bm.faces) < 0:
        bmesh.ops.reverse_faces(bm, faces=bm.faces)
    bm.to_mesh(o.data)
    bm.free()
    return o


# --- Outlines ----------------------------------------------------------------------------------

SIDES = (SIDE_R, SIDE_R.mirrored())
CORNER = Frame((.76, 2.0, 0), (-1, 1, 0), (-1, -1, 0))
WINDOW = [(.600, .852, .02), (.178, 1.166, .07), (-.10, 1.180, .3), (-.42, 1.183, .3), (-.900, 1.154, .02), (-.665, .858, .07)]
SCREEN = mirror_x([(0, .884, .5), (.35, .853, .5), (.650, .768, .03), (.480, .246, .045), (.25, .272, .3), (0, .280, .5)])
HATCH = mirror_x([(0, -1.128), (.500, -1.134, .025), (.636, -1.984, .02), (0, -1.984)])
REAR_GLASS = mirror_x([(0, -1.160), (.468, -1.166, .035), (.562, -1.610, .035), (0, -1.614)])
HATCH_LID = mirror_x([(0, -1.632), (.570, -1.630, .01), (.622, -1.976, .01), (0, -1.978)])
LOUVRE = [(-1.082, 1.106, .018), (-.994, .870, .018), (-1.572, .874, .018), (-1.566, .906, .012)]
MASK = mirror_x([(0, .736, .5), (.694, .716, .030), (.738, .600, .10), (.716, .495, .07), (.640, .438, .06), (0, .438, .5)])
MASK_IN = mirror_x([(0, .698, .5), (.664, .682, .030), (.700, .600, .08), (.680, .515, .06), (.618, .474, .05), (0, .474, .5)])
TAIL_LAMP = [(.392, .797), (.674, .797), (.674, .710), (.392, .710)]
BUMPER_IN = mirror_x([(0, .650), (.668, .650, .012), (.650, .520, .04), (.600, .448, .03), (0, .448)])
DOOR = smooth_line([(.732, .838), (.770, .74), (.780, .62), (.764, .46), (.736, .335)], 5) + [(.728, .318), (-.408, .318), (-.421, .331), (-.446, .838)]


def flare(skin, frame, ay, r):
    """The lip around a wheel arch: stands out at the opening and runs out into the flank."""
    a0, a1 = (.0, math.pi - .03) if ay > 0 else (.03, math.pi + .02)
    rings = [(r - .004, -.02), (r - .003, .006), (r + .003, .0085), (r + .034, .0080), (r + .042, .0060), (r + .056, .0002)]
    vs, fs, n, m = [], [], 32, len(rings)
    for i in range(n + 1):
        a = a0 + (a1 - a0) * i / n
        ca, sa = math.cos(a), math.sin(a)
        ends = smooth(0, 4, min(i, n - i))      # the lip dies away at its ends
        for rr, off in rings:
            y = ay + ca * max(rr, r + .004)
            h = frame.shoot(skin, (y, max(WHEEL_R + sa * max(rr, r + .004), .306, BOTTOM(y) + .032)))
            vs.append(Vector((h[0].x - frame.d.x * (off * ends if off > .0005 else off), ay + ca * rr, max(WHEEL_R + sa * rr, BOTTOM(y) + .004))))
    for i in range(n):
        fs += [[i * m + k, i * m + k + 1, (i + 1) * m + k + 1, (i + 1) * m + k] for k in range(m - 1)]
    o = make("flare", vs, fs, PAINT)
    if sum(p.normal.dot(frame.d) * p.area for p in o.data.polygons) > 0:
        o.data.flip_normals()
    return o


# --- Parts -------------------------------------------------------------------------------------

def nose(skin, cuts, glass):
    out = []
    inner = rounded(MASK_IN, .03)
    # The outlines run clockwise seen from the front frame, so "left" is outwards: negative goes inwards.
    mask = rounded(MASK, .03)
    cuts.append(pocket(skin, FROM_FRONT, inner, .085, TRIM, .08))
    out.append(sweep(skin, FROM_FRONT, mask, [(.0, -.02), (.0, .010), (-.004, .018), (-.012, .021), (-.026, .021), (-.033, .016), (-.037, .004), (-.037, -.085)], TRIM, True, .06))
    out.append(sweep(skin, FROM_FRONT, inner, [(.002, .014), (-.001, .019), (-.005, .019), (-.007, .010)], CHROME))
    # Bright strip along the front edge of the hood, down to the corners.
    top = sorted((p for p in resample(mask, .02) if p.y > .622), key=lambda p: math.atan2(p.x, p.y - .55))
    out.append(sweep(skin, FROM_FRONT, top, [(.030, -.040), (.028, .001), (.020, .010), (.008, .016), (-.002, .016), (-.003, .0)], CHROME, False))
    # Steel plates around the lower corners.
    for f in (CORNER, CORNER.mirrored()):
        out.append(patch("corner", skin, f, rounded([(-.088, .612), (.014, .612), (.014, .455), (-.088, .445)], .010), CHROME, .007, .014))
    # Four round lamps in black housings.
    ahead = (0, 1, 0)
    for x in (-.600, -.425, .425, .600):
        at = FROM_FRONT.shoot(skin, (x, .590))[0] - Vector((0, .040, 0))
        out.append(turned([(-.055, .090), (.000, .090), (.004, .086), (.002, .080)], 24, TRIM, at, ahead))
        out.append(turned([(.000, .081), (.010, .081), (.014, .077), (.010, .071)], 24, CHROME, at, ahead))
        out.append(turned([(.010, .072), (-.010, .062), (-.028, .044), (-.038, .022), (-.040, .0)], 24, LAMP, at, ahead))
        out.append(turned([(-.040, .015), (-.012, .015), (-.006, .010), (-.004, .0)], 10, CHROME, at, ahead))
        glass.append(turned([(.010, .072), (.018, .058), (.024, .034), (.026, .0)], 24, GLASS, at, ahead))
    # Grille bars between the lamps.
    for z in np.linspace(.486, .688, 13):
        out.append(tube([FROM_FRONT.shoot(skin, (x, z))[0] - Vector((0, .040, 0)) for x in np.linspace(-.335, .335, 7)], .0048, TRIM, 4))
    out += badges.lozenge(badges.Place(FROM_FRONT.shoot(skin, (0, .588))[0] - Vector((0, .036, 0)), (0, 1, 0)), .082)
    for x in (-.338, .338):
        out.append(box(FROM_FRONT.shoot(skin, (x, .585))[0] - Vector((0, .055, 0)), (.007, .06, .225), TRIM))
    # Overriders.
    for x in (-.355, .355):
        out.append(box(FROM_FRONT.shoot(skin, (x, .455))[0] + Vector((0, .040, .010)), (.044, .080, .150), TRIM, .015, 2, (-.12, 0, 0)))
    # Direction lamps under the bumper, with three slots below.
    for s in (1, -1):
        c, turn = FROM_FRONT.shoot(skin, (s * .540, .408))[0] + Vector((0, .004, 0)), (0, 0, -s * .20)
        out.append(box(c, (.156, .030, .050), CHROME, .008, 1, turn))
        out.append(box(c + Vector((s * .018, .0064, 0)), (.104, .030, .040), AMBER, .007, 1, turn))
        out.append(box(c + Vector((s * -.054, .0208, 0)), (.036, .030, .040), REFLECTOR, .007, 1, turn))
        for z in (.374, .364, .354):
            out.append(ribbon(skin, FROM_FRONT, [(s * .47, z), (s * .61, z)], .0050, TRIM, .001))
    cuts.append(pocket(skin, FROM_FRONT, rounded([(-.24, .425), (.24, .425), (.24, .402), (-.24, .402)], .008), .04, TRIM))
    out += number_plate(FROM_FRONT.shoot(skin, (0, .350))[0] + Vector((0, .030, 0)), False, TRIM, PLATE, (.46, .105), CHROME, label=PLATE_TEXT)
    out.append(box((0, 1.60, .285), (.72, .40, .08), TRIM, .03, 1))
    return out


def rear_bumper(light=False):
    """A steel shell that wraps around the tail, leaning forwards at the bottom."""
    path = [Vector((.786, -1.880))] + bend((.786, -1.880), (.764, -2.082), (0, -2.128), .05, 2 if light else 6)
    path += [Vector((x, -2.082 - .046 * (1 - (x / .764) ** 2))) for x in ((.3,) if light else (.6, .45, .3, .15, 0))]
    path += [Vector((-p.x, p.y)) for p in reversed(path if light else path[:-1])]
    # (height, how far inside the path)
    loop = [(.680, .060), (.686, .012), (.685, .004), (.678, .0), (.600, .0), (.480, .0), (.425, .003), (.392, .012), (.380, .026), (.380, .060)]
    if light:
        loop = [(.682, .060), (.682, .0), (.480, .0), (.380, .026)]
    n, m, vs = len(path), len(loop), []
    for i, p in enumerate(path):
        t = (path[min(i + 1, n - 1)] - path[max(i - 1, 0)]).normalized()
        q = Vector((-t.y, t.x))
        if q.dot(Vector((0, -1.0)) - p) < 0:
            q = -q
        for z, inside in loop:
            c = p + q * inside
            low = max(.50 - z, 0) / .12
            vs.append(Vector((c.x * (1 - .085 * low * low * smooth(-1.95, -2.07, p.y)), c.y + .30 * (.69 - z), z)))
    fs = [[i * m + k, i * m + (k + 1) % m, (i + 1) * m + (k + 1) % m, (i + 1) * m + k] for i in range(n - 1) for k in range(m)]
    return solid(make("bumper", vs, fs + [list(range(m)), list(range((n - 1) * m, n * m))], CHROME))


def tail(skin, cuts):
    out = []
    lamp = rounded(TAIL_LAMP, .012)
    for f in (FROM_BACK, FROM_BACK.mirrored()):
        cuts.append(pocket(skin, f, lamp, .012, TRIM, .06))
        # Clear inside, red in the middle, amber outside.
        for u0, u1, m in ((.397, .478, REFLECTOR), (.480, .574, TAIL), (.576, .669, AMBER)):
            out.append(patch("tail", skin, f, rounded([(u0, .792), (u1, .792), (u1, .715), (u0, .715)], .005), m, .002, .04))
        for z in (.734, .7535, .773):
            out.append(ribbon(skin, f, [(.397, z), (.669, z)], .0035, TRIM, .0030))
        out.append(ribbon(skin, f, lamp, .006, CHROME, .001, True, .04, .002))
    h = FROM_BACK.shoot(skin, (0, .765))
    out.append(turned([(0, .016), (.008, .015), (.010, .010), (.010, 0)], 12, CHROME, h[0], h[1]))

    for x, text, wide in ((-.262, "RENAULT 17", .190), (.330, "TS", .036)):
        out += badges.shadowed(badges.spot(skin, FROM_BACK, (x, .757), True), text, .0215, wide)
    bumper = rear_bumper()
    skin_b = Skin(bumper)

    def face(x, z):
        return FROM_BACK.shoot(skin_b, (x, z))[0]

    inset = pocket(skin_b, FROM_BACK, rounded(BUMPER_IN, .012), .014, TRIM, .08)
    for s in (1, -1):
        out.append(box(face(s * .610, .626) + Vector((0, .002, 0)), (.098, .020, .034), RED, .004, 1, (0, 0, s * .10)))
        # Ribbed panels beside the plate.
        for z in np.linspace(.470, .632, 9):
            end = (.640 if z < .60 else .545) - max(.50 - z, 0) * .8
            out.append(tube([face(s * x, z) + Vector((0, .012, 0)) for x in np.linspace(.28, end, 4)], .0050, TRIM, 4))
        out.append(turned([(0, .010), (.004, .009), (.005, 0)], 8, CHROME, face(s * .40, .415), (0, -1, 0)))
    out += number_plate(face(0, .550) + Vector((0, .002, 0)), True, TRIM, PLATE, (.50, .112), CHROME, label=PLATE_TEXT)
    cut(bumper, [inset])
    out.append(bumper)
    for x in (-.50, -.425):
        out.append(tube([(x, -1.75, .330), (x, -2.075, .330)], .026, RIM, 12))
        out.append(tube([(x, -1.9, .330), (x, -2.0765, .330)], .021, TRIM, 12))
    return out


@badges.marked(1)
def slats(skin, f):
    """The slats of the louvre. They count as emblems, or the simplifier drops the short ones at the back from 16 m on."""
    out, slant = [], -.373
    for i in range(13):
        y, z = -1.026 - i * .0415, .880
        while y + slant * (z - .870) > -1.562 and z < 1.094 + (y + slant * (z - .870) + 1.082) * .4132:
            z += .004
        if z > .895:
            out.append(ribbon(skin, f, [(y + slant * .010, .880), (y + slant * (z - .870), z)], .024, RIM, -.016, False, .10, .009))
    return out


def sides(skin_b, skin_c, body_cuts, cabin_cuts):
    out = []
    louvre = rounded(LOUVRE, .02)
    gutter = smooth_line([(.690, .848), (.605, .908), (.215, 1.176), (.150, 1.197), (-.10, 1.207), (-.42, 1.210), (-.930, 1.176)], 4)
    for f in SIDES:
        # Rain gutter, window seals and the bright bars.
        out.append(sweep(skin_c, f, gutter, [(-.006, .0), (-.006, .006), (.004, .007), (.006, .0)], CHROME, False, .06))
        out.append(ribbon(skin_c, f, rounded(WINDOW, .03), .020, TRIM, .001, True, .05, .002))
        for line, width, material, offset, crown in (
                ([(.312, .850), (.192, 1.164)], .016, CHROME, .004, .005), ([(-.440, .852), (-.420, 1.183)], .030, TRIM, .002, .001),
                ([(-.449, .852), (-.429, 1.183)], .010, CHROME, .004, .003), ([(.655, .851), (-.440, .853)], .012, CHROME, .003, .003)):
            out.append(ribbon(skin_c, f, line, width, material, offset, False, .08, crown))
        # Louvres behind the windows: slats that follow the slant of the front edge.
        cabin_cuts.append(pocket(skin_c, f, louvre, .040, TRIM, .08, .06))
        out.append(sweep(skin_c, f, louvre, [(-.006, .0), (-.005, .006), (.004, .007), (.007, .0), (.007, -.02)], CHROME))
        out += slats(skin_c, f)
        # Door, with its button and the finger hollow behind it.
        out.append(ribbon(skin_b, f, DOOR, .0060, TRIM, .0016))
        h = f.shoot(skin_b, (-.392, .770))
        out.append(turned([(0, .013), (.010, .012), (.013, .008), (.013, 0)], 10, CHROME, h[0], h[1]))
        body_cuts.append(pocket(skin_b, f, rounded([(-.455, .800), (-.455, .725), (-.500, .745), (-.500, .790)], .02), .018, PAINT, .03))
        # Sill strip.
        out.append(sweep(skin_b, f, [(.875, .3105), (-.885, .3105)], [(-.008, .0), (-.007, .005), (.007, .005), (.008, .0)], CHROME, False, .12))
        for ay, r in ((AXLE, ARCH_F), (-AXLE, ARCH_B)):
            out.append(flare(skin_b, f, ay, r))
    # A round badge between the side windows and the louvres.
    for f in SIDES:
        disc = badges.spot(skin_c, f, (-.972, 1.066))
        out += [badges.plate(disc, badges.circle(.036, 32), CHROME, 0, .005), badges.plate(disc, badges.circle(.0325, 32), TRIM, .004, .0056),
                badges.word(disc.moved(-.007, .001), "17", .027, PLATE, .030, .005, .0064, .0), badges.word(disc.moved(.0175, -.0075), "TS", .0095, PLATE, .013, .005, .0064, .0)]
    # Fuel cap, on the left.
    h = SIDES[1].shoot(skin_b, (-1.515, .770))
    out.append(turned([(0, .055), (.006, .055), (.010, .051), (.009, .044), (.004, .041), (.004, .036), (.010, .031), (.015, .018), (.016, 0)], 24, CHROME, h[0], h[1]))
    # Door mirror on a stalk, on the driver's side only.
    out.append(tube([(-.722, .565, .845), (-.775, .572, .895), (-.800, .575, .930)], .0075, CHROME, 7))
    at, look = Vector((-.835, .575, .955)), Vector((.12, -1, 0)).normalized()
    out.append(turned([(-.007, .050), (-.004, .052), (.012, .048), (.026, .030), (.030, .0)], 18, CHROME, at, -look))
    out.append(turned([(.006, .050), (.006, .0)], 18, REFLECTOR, at, look))
    return out


def top_side(skin_b, skin_c, body_cuts, cabin_cuts, glass):
    out = []

    def wider(outline, k, dy, middle):
        """The outline of a window, a little larger."""
        return rounded([(p[0] * k, p[1] + (dy if p[1] > middle else -dy), *p[2:]) for p in outline], .035)

    screen, rear = rounded(SCREEN, .04), rounded(REAR_GLASS, .03)
    glass.append(patch("glass", skin_c, FROM_TOP, screen, GLASS, -.004, .08))
    # The body reaches in under the foot of the screen: without a dark cover its paint shows through the glass.
    out.append(patch("cowl", skin_b, FROM_TOP, mirror_x([(0, .880), (.35, .849), (.632, .770), (.610, .664), (0, .664)]), CABIN, .002, .04))
    glass.append(patch("glass", skin_c, FROM_TOP, rear, GLASS, -.003, .08))
    out.append(ribbon(skin_c, FROM_TOP, screen, .022, TRIM, .0010, True, .04, .001))
    out.append(ribbon(skin_c, FROM_TOP, wider(SCREEN, 1.017, .013, .5), .013, CHROME, .0016, True, .04, .004))
    # Hatch: black around the glass, a black lid below, a bright frame, and a small lip at the end.
    out.append(ribbon(skin_c, FROM_TOP, wider(REAR_GLASS, 1.035, .011, -1.4), .046, SATIN, .0012, True, .05, .001))
    out.append(patch("lid", skin_c, FROM_TOP, rounded(HATCH_LID, .01), SATIN, .005, .05))
    # Hollow behind the lid, or the paint breaks through it in the light versions.
    cabin_cuts.append(pocket(skin_c, FROM_TOP, rounded(mirror_x([(0, -1.650), (.556, -1.648), (.604, -1.962), (0, -1.964)]), .01), .020, SATIN, .08))
    out.append(ribbon(skin_c, FROM_TOP, rounded(HATCH, .02), .015, CHROME, .0020, True, .05, .005))
    lip = [FROM_TOP.shoot(skin_c, (x, -1.975))[0] for x in np.linspace(-.625, .625, 9)]
    out.append(tube([p + Vector((0, -.012, .006)) for p in lip], .012, SATIN, 8))
    # Hood gap, the air slot at its end with fins inside, and the wipers.
    for s in (1, -1):
        gap = smooth_line([(s * .640, 1.955), (s * .655, 1.6), (s * .668, 1.2), (s * .672, .905)])
        out.append(ribbon(skin_b, FROM_TOP, gap, .0060, TRIM, .0016))
    out.append(ribbon(skin_b, FROM_TOP, [(x, .940 - .15 * x * x) for x in np.linspace(-.672, .672, 13)], .0060, TRIM, .0016))
    body_cuts.append(pocket(skin_b, FROM_TOP, rounded([(-.385, 1.030), (.385, 1.030), (.385, .985), (-.385, .985)], .006), .035, TRIM, .08))
    for x in np.linspace(-.35, .35, 15):
        out.append(box(FROM_TOP.shoot(skin_b, (x, 1.007))[0] - Vector((0, 0, .016)), (.004, .044, .024), TRIM))
    for x0, y0, x1, y1 in ((-.10, .885, -.55, .725), (.42, .850, -.02, .800)):
        pts = [FROM_TOP.shoot(skin_c, (x0 + (x1 - x0) * t, y0 + (y1 - y0) * t - .05 * math.sin(math.pi * t))) for t in np.linspace(0, 1, 7)]
        out.append(tube([h[0] + h[1] * .014 for h in pts[2:]], .0055, TRIM, 5))
        out.append(tube([pts[0][0] + pts[0][1] * .012, pts[4][0] + pts[4][1] * .022], .0040, CHROME, 5))
    return out


def interior():
    out = [box((0, .54, .735), (1.24, .42, .20), CABIN, .04, 2, (.06, 0, 0)), box((-.345, .380, .835), (.36, .13, .08), CABIN, .02, 2),
           box((0, .0, .335), (.17, 1.1, .20), CABIN, .03, 2), tube([(0, .20, .43), (0, .15, .54)], .007, CHROME, 6),
           turned([(-.02, .0), (-.012, .017), (.012, .017), (.02, .0)], 8, TRIM, (0, .148, .552), (0, 0, 1))]
    for x in (-.345, .345):
        # Seats in one piece, up to the head.
        out.append(box((x, -.02, .305), (.50, .54, .13), SEAT, .05, 2, (.14, 0, 0)))
        out.append(box((x, -.365, .600), (.48, .13, .60), SEAT, .05, 2, (.36, 0, 0), (.72, .8)))
        out.append(box((x, -.500, .955), (.30, .10, .21), SEAT, .035, 2, (.30, 0, 0), (.86, .9)))
        for s in (1, -1):
            out.append(box((x + s * .215, -.315, .54), (.07, .13, .34), SEAT, .028, 1, (.36, 0, 0)))
    out.append(box((0, -.82, .42), (1.10, .42, .16), SEAT, .05, 2, (.12, 0, 0)))
    out.append(box((0, -1.08, .66), (1.10, .13, .44), SEAT, .05, 2, (.42, 0, 0)))
    out.append(box((0, -1.42, .845), (1.16, .46, .025), CABIN, 0))
    # Steering wheel on the left (the car faces +Y, so its left is -X), with three spokes.
    m = Matrix.Translation((-.345, .255, .690)) @ Matrix.Rotation(math.radians(-64), 4, "X")
    out.append(tube([m @ Vector((math.cos(a) * .185, math.sin(a) * .185, 0)) for a in np.linspace(0, 2 * math.pi, 24, False)], .012, TRIM, 6, True))
    for a in (0, math.pi, -math.pi / 2):
        out.append(tube([m @ Vector((0, 0, -.01)), m @ Vector((math.cos(a) * .18, math.sin(a) * .18, 0))], .009, RIM, 5))
    out.append(tube([m @ Vector((0, 0, .015)), m @ Vector((0, 0, -.20))], .035, CABIN, 10))
    out.append(box((0, .235, 1.195), (.19, .025, .050), TRIM, .01, 1))
    return out


# --- Wheel (centred on its axle; +X is the outer side) ----------------------------------------

def wheel():
    w, r, rim = WHEEL_W * .5, WHEEL_R, RIM_R
    tire = [(-w + .02, rim - .004), (-w + .004, rim + .02), (-w, r - .045), (-w + .010, r - .014), (-w + .026, r - .002),
            (-.034, r), (-.032, r - .008), (-.024, r - .008), (-.022, r), (.022, r), (.024, r - .008), (.032, r - .008), (.034, r),
            (w - .026, r - .002), (w - .010, r - .014), (w, r - .045), (w - .004, rim + .02), (w - .02, rim - .004)]
    parts = [lathe(tire, 24, lambda i: TIRE)]
    barrel = [(w - .020, rim - .004), (w - .010, rim + .001), (w - .007, rim - .006), (w - .022, rim - .012), (w - .026, rim - .018),
              (w - .040, rim - .022), (w - .046, rim - .030), (w - .062, rim - .034), (-w + .04, rim - .036), (-w + .02, rim - .004)]
    parts.append(lathe(barrel, 24, lambda i: RIM))
    parts.append(lathe([(-.045, .0), (-.045, rim - .034), (-.043, rim - .034), (-.043, .095)], 12, lambda i: TRIM))      # one looks at it through the slots, too
    parts.append(lathe([(-.030, .02), (-.030, .105), (-.018, .105), (-.018, .02)], 14, lambda i: REFLECTOR))
    # Pressed steel disc: a ring of nine slots, and six windows that leave six spokes.
    x0, edge = .016, rim - .033
    disc = solid(lathe([(x0 - .010, .0), (x0 - .010, edge), (x0, edge), (x0 + .004, .125), (x0 + .008, .100), (x0 + .012, .050), (x0 + .012, .0)],
                       24, lambda i: RIM))
    holes = []

    def window(a, half_in, half_out, r0, r1, n=1):
        pts = [(math.cos(a + t) * r0, math.sin(a + t) * r0) for t in np.linspace(-half_in, half_in, 2)]
        pts += [(math.cos(a + t) * r1, math.sin(a + t) * r1) for t in np.linspace(half_out, -half_out, 1 + n)]
        holes.append(prism(rounded(pts, .008, n), "x", x0 - .05, x0 + .05, RIM))

    for k in range(9):
        window(math.pi / 2 + k * 2 * math.pi / 9, .22, .22, .1235, .1425, 1)
    for k in range(3):
        a = math.pi / 2 + k * 2 * math.pi / 3
        window(a, .12, .26, .058, .1085, 1)
        a += math.pi / 3
        window(a, .36, .58, .054, .1085, 1)
        # Three wheel nuts, seen through the wide windows.
        parts.append(tube([(x, math.cos(a) * .075, math.sin(a) * .075) for x in (-.03, x0 + .002)], .010, CHROME, 6))
    cut(disc, holes)
    parts.append(disc)
    parts.append(lathe([(x0 + .010, .036), (x0 + .024, .035), (x0 + .028, .031), (x0 + .028, .024), (x0 + .029, .0)], 14, lambda i: RIM))
    for o in parts:
        solid_normals(o)
        finish(o, 40)
    return join("wheel", parts)


# --- Putting it together -----------------------------------------------------------------------

def traffic(level):
    """The car from 68 m on, drawn from the same curves with few points. Halved again and again, the detailed one had lost its flanks and half its nose in `tiny`,
    which casts the shadow of the near car, too."""
    far = level == "far"
    if far:
        body = lower_body((0, .47, .57, .85, 1.0), [FRONT, 2.03, 1.80, 1.56, 1.22, .90, 0, -.90, -1.40, -1.75, -2.04, BACK])
        cab = greenhouse([1.0, .90, .58, .27, .16, 0, -.31, -.75, -1.0, -1.10, -1.39, -1.70, -1.995, -2.003], 3, 3, (.25, .75))
    else:
        body = lower_body((0, .56, 1.0), [FRONT, 1.80, 1.45, .90, -.90, -1.55, BACK])
        cab = greenhouse([1.0, .58, .20, -.31, -1.02, -1.39, -1.995, -2.003], 2, 2, (.5,))
    body.data.materials.append(mat(TRIM))
    for p in body.data.polygons:
        if p.normal.z < -.6 and p.center.z < .45:
            p.material_index = 2
    arches = []
    for ay, r in ((AXLE, ARCH_F), (-AXLE, ARCH_B)):
        arches += tub([(ay + math.cos(a) * r, WHEEL_R + math.sin(a) * r) for a in np.linspace(-.08, math.pi + .08, 11 if far else 7)], .52)
    cut(body, arches)
    parts, k = [body, cab, box((0, 0, .252), (1.46, 1.80, .100), TRIM)], 3 if far else 1      # with its black sill
    # Panes, the black lid of the hatch, and the louvres behind the windows.
    for line, material, r in ((SCREEN, GLASS, .04), (REAR_GLASS, GLASS, .03), (HATCH_LID, SATIN, .01)):
        parts.append(decal(cab, FROM_TOP, rounded([p[:2] for p in line], r, k), material, .008))
    right = [decal(cab, SIDE_R, rounded([p[:2] for p in line], r, k), material, .008) for line, material, r in ((WINDOW, GLASS, .05), (LOUVRE, TRIM, .015))]
    if far:
        right.append(decal(body, SIDE_R, [(.875, .300), (-.885, .300), (-.885, .316), (.875, .316)], RIM, .006))
    # The face: a black band with two lamps on each side and steel plates at its corners.
    parts.append(decal(body, FROM_FRONT, rounded([(x, z + .012 * max(0, 1 - (x / .6) ** 2) * (z > .7)) for x, z in (p[:2] for p in MASK)], .04, k), TRIM, .010))
    right.append(decal(body, CORNER.mirrored(), [(-.080, .608), (.014, .608), (.014, .455), (-.080, .447)], CHROME, .016))
    skin = Skin(body)
    for x in (.425, .600):
        right.append(turned([(.016, .086), (.032, .0)], 10 if far else 7, LAMP, FROM_FRONT.shoot(skin, (x, .590))[0], (0, 1, 0)))
    right.append(decal(body, FROM_FRONT, [(.455, .386), (.625, .386), (.625, .432), (.455, .432)], AMBER, .010))
    parts.append(box(FROM_FRONT.shoot(skin, (0, .350))[0] + Vector((0, .020, 0)), (.46, .030, .105), TRIM))
    # The tail: its lamps, and the bumper with its black panel.
    for u0, u1, m in ((.392, .478, REFLECTOR), (.478, .575, TAIL), (.575, .674, AMBER)):
        right.append(decal(body, FROM_BACK, [(u0, .796), (u1, .796), (u1, .711), (u0, .711)], m, .008))
    bumper = rear_bumper(True)
    parts += [bumper, decal(bumper, FROM_BACK, rounded([p[:2] for p in BUMPER_IN], .012, 1), TRIM, .006)]
    if far:
        right.append(decal(bumper, FROM_BACK, [(.561, .609), (.659, .609), (.655, .643), (.561, .643)], RED, .012))
        parts += [turned([(-.007, .050), (.026, .034), (.030, .0)], 8, CHROME, (-.835, .575, .955), (-.12, 1, 0)), turned([(.006, .050), (.006, .0)], 8, RIM, (-.835, .575, .955), (.12, -1, 0))]
        parts += [tube([(x, -1.75, .330), (x, -2.075, .330)], .026, RIM, 5) for x in (-.50, -.425)]
    right = [o for o in right if o]
    return [o for o in parts if o] + right + mirrored(right)


def build():
    body, cab = lower_body(), greenhouse()
    smooth_body, smooth_cab = body.copy(), cab.copy()
    smooth_body.data, smooth_cab.data = body.data.copy(), cab.data.copy()
    skin_b, skin_c = Skin(body), Skin(cab)
    body_cuts, cabin_cuts = [], []
    glass = [patch("glass", skin_c, f, rounded(WINDOW, .03), GLASS, -.005, .08) for f in SIDES]
    extra = nose(skin_b, body_cuts, glass) + tail(skin_b, body_cuts)
    extra += sides(skin_b, skin_c, body_cuts, cabin_cuts) + top_side(skin_b, skin_c, body_cuts, cabin_cuts, glass) + interior()
    for ay, r in ((AXLE, ARCH_F), (-AXLE, ARCH_B)):
        wider = r + .017      # than the lip over it, or the paint shows below the lip from 16 m on
        arch = [(ay + math.cos(a) * wider, WHEEL_R + math.sin(a) * wider) for a in np.linspace(0, 2 * math.pi, 44, False)]
        body_cuts += [prism(arch, "x", s * .52, s * 1.2, TRIM) for s in (1, -1)]
    room = prism(rounded([(-.655, .66), (.655, .66), (.60, -1.36), (-.60, -1.36)], .16), "z", .235, 2.0, CABIN)
    well = [(-AXLE + math.cos(a) * wider, WHEEL_R + math.sin(a) * wider) for a in np.linspace(0, math.pi, 23)]      # the rear one
    cut(room, wheel_houses(well, .52, CABIN))
    beside_wheels(extra, well, .52)
    body_cuts.append(room)
    cut(body, body_cuts)
    thicken(cab, .03)
    cut(cab, [prism(rounded(WINDOW, .03), "x", -1.3, 1.3, TRIM), prism(rounded(SCREEN, .04), "z", .5, 2.0, TRIM),
              prism(rounded(REAR_GLASS, .03), "z", .5, 2.0, TRIM)] + cabin_cuts)
    trim_hidden(body, lambda f: all(v.co.z > .78 and v.co.y < .95 and v.co.z < cabin_top(v.co.x, v.co.y) - .002 and abs(v.co.x) < cabin_side(v.co.z, v.co.y) for v in f.verts))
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
    run(Spec("coupe", AXLE, WHEEL_R, WHEEL_W, WHEEL_X, RIM_R,
             lambda q: True, .017, traffic, STEEL, far_glass=False), build)
