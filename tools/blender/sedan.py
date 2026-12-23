"""Builds the sedan: the everyday car and the taxi. See carkit.py for how to run it.

The shape is made from curves in this file, not from any real model. Its size matches the "sedan"
preset in scripts/vehicles/vehicle_factory.gd, so handling and collisions stay the same.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from carkit import *

HL, AXLE, WHEEL_R, WHEEL_X, WHEEL_W = 2.3, 1.375, 0.33, 0.79, 0.23
ARCH_R = 0.39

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

LAMP_FRONT = Frame((.70, 2.06, 0), (1, -.62, 0), (-.62, -1, 0))
LAMP_BACK = Frame((.70, -2.10, 0), (1, .50, 0), (-.50, 1, 0))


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
    for f, z in ((FROM_BACK, .782), (FROM_FRONT, .458)):
        h = f.shoot(skin_b, (0, z))
        back = f is FROM_BACK
        c = h[0] + (Vector((0, .018, 0)) if back else Vector((0, .010, 0)))
        extra += number_plate(c, back, PLATE, INK)

    # Wheel wells and the inside of the car.
    for ay in (AXLE, -AXLE):
        arch = [(ay + math.cos(a) * ARCH_R, WHEEL_R + .012 + math.sin(a) * ARCH_R) for a in np.linspace(0, 2 * math.pi, 40, False)]
        for s in (1, -1):
            cuts.append(prism(arch, "x", s * .56, s * 1.2, TRIM))
        lip = [(ay + math.cos(a) * (ARCH_R + .007), WHEEL_R + .012 + math.sin(a) * (ARCH_R + .007)) for a in np.linspace(math.radians(-22), math.radians(202), 44)]
        for f in (SIDE_R, SIDE_R.mirrored()):
            extra.append(ribbon(skin_b, f, lip, .016, PAINT, .0, False, .05, .005))
    tub = rounded([(-.70, .74, .2), (.70, .74, .2), (.62, -1.44, .2), (-.62, -1.44, .2)], .2)
    cuts.append(prism(tub, "z", .28, 2.0, CABIN))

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

    def hidden(f):
        c = f.calc_center_median()
        return c.z > .8 and -1.85 < c.y < 1.0 and c.z < cabin_top(c.x, c.y) - .012 and abs(c.x) < cabin_side(c.z, c.y) - .02

    trim_hidden(body, hidden)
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

def interior():
    out = []
    dash = box((0, .60, .80), (1.36, .44, .30), CABIN, .06, 2)
    out.append(dash)
    out.append(box((-.36, .42, .935), (.34, .16, .07), CABIN, .025, 2))
    out.append(box((0, .39, .88), (.24, .03, .14), INK, .008, 1, (.25, 0, 0)))
    out.append(box((0, -.02, .40), (.20, .95, .22), CABIN, .03, 2))
    for x in (-.37, .37):
        out.append(box((x, -.02, .385), (.50, .52, .17), SEAT, .05, 2, (.10, 0, 0)))
        out.append(box((x, -.33, .73), (.48, .15, .66), SEAT, .05, 2, (.24, 0, 0), (.84, .8)))
        out.append(box((x, -.435, 1.115), (.25, .09, .17), SEAT, .03, 2, (.16, 0, 0)))
    out.append(box((0, -.86, .50), (1.24, .46, .20), SEAT, .05, 2, (.08, 0, 0)))
    out.append(box((0, -1.12, .78), (1.20, .15, .50), SEAT, .05, 2, (.36, 0, 0)))
    for x in (-.36, .36):
        out.append(box((x, -1.24, 1.055), (.24, .07, .11), SEAT, .03, 2, (.2, 0, 0)))
    out.append(box((0, -1.42, .975), (1.2, .40, .03), CABIN, 0))
    # Steering wheel, on the left (the car faces +Y, so its left is -X).
    m = Matrix.Translation((-.36, .27, .815)) @ Matrix.Rotation(math.radians(-66), 4, "X")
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


if __name__ == "__main__":
    run(Spec("sedan", AXLE, WHEEL_R, WHEEL_W, WHEEL_X, .23,
             lambda q: abs(q.x) < .72 and -1.6 < q.y < .9 and q.z < 1.3), build)
