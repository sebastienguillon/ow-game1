"""Builds the rolltop: a small, simple French four-door of the 1970s under one long arch, with a roof of
cloth that rolls back. See carkit.py for how to run it.

Its proportions were measured from photographs of standard cars of the period: separate fenders, a narrow
hood between them, a grille of flat slats in a bright frame, lamps standing on a bar, thin tall wheels.
Its own: the hood with a bright spine, bumpers of two tubes, tall tail lamps, sliding front windows, wheels with
a ring of holes. The maker's chevrons on the grille, a small plate on the lid.
Its size matches the "rolltop" preset in scripts/vehicles/vehicle_factory.gd.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import badges
from carkit import *
from coachwork import decal

AXLE, WHEEL_R, WHEEL_X, WHEEL_W = 1.20, .295, .630, .128
RIM_R = .206

# --- The shape -------------------------------------------------------------------------------
# Seen from the side, as (y, z): y runs forwards from the middle between the axles.

SCREEN_LOW, SCREEN_TOP = (.492, 1.050), (.268, 1.420)
ARCH_FRONT = [(.600, .300), (.604, .60), (.600, .80), (.572, .935), SCREEN_LOW]
ARCH_TOP = [SCREEN_TOP, (.205, 1.466), (.085, 1.516), (-.15, 1.562), (-.46, 1.586), (-.78, 1.574), (-1.04, 1.516), (-1.255, 1.408), (-1.435, 1.262),
            (-1.565, 1.09), (-1.685, .905), (-1.815, .67), (-1.885, .50), (-1.905, .365)]
HOOD = [(1.700, .345), (1.706, .44), (1.698, .56), (1.668, .675), (1.605, .785), (1.495, .880), (1.33, .962), (1.145, 1.010), (.92, 1.036), (.68, 1.048), (.50, 1.052)]
PILLAR = Curve((.30, .606), (.80, .604), (.935, .576), (1.045, .496))        # where the hood's sides end, at height z

WAIST = .905
WAIST_W = Curve((.62, .640), (.3, .656), (-.2, .664), (-.8, .658), (-1.2, .628), (-1.5, .584), (-1.92, .512))
HOOD_W = Curve((.50, .588), (.65, .560), (.9, .492), (1.15, .414), (1.4, .355), (1.6, .315), (1.71, .292))      # at its shoulders
KEEL_W = Curve((.60, .637), (.72, .588), (.88, .500), (1.05, .420), (1.3, .355), (1.5, .325), (1.71, .292))       # low down


def cabin_side(z, y):
    """Half the width of the cabin and its doors."""
    h = z - WAIST
    if h < 0:
        return WAIST_W(y) - .030 * (h / .6) ** 2
    return WAIST_W(y) - .085 * h - .19 * h * h


def hood_side(z, y):
    top = HOOD_Z(y)
    t = min(max((z - .60) / max(top - .60, .02), 0), 1)
    return KEEL_W(y) + (HOOD_W(y) - KEEL_W(y)) * t * t * (3 - 2 * t)


HOOD_Z = Curve(*[(y, z) for y, z in HOOD[3:]])


def out_of(line, middle):
    """The direction square to the line at each of its points, away from `middle`."""
    out = []
    for i, p in enumerate(line):
        t = (line[min(i + 1, len(line) - 1)] - line[max(i - 1, 0)]).normalized()
        n = Vector((-t.y, t.x))
        out.append(n if n.dot(p - Vector(middle)) > 0 else -n)
    return out


def arch(name, line, middle, side, crown, radius, base, levels, columns, lift=None, end=None, corner=(.2, .4, .6, .8)):
    """A body that follows a line seen from the side: a crowned band across the car along the line, and flat
    sides under it that reach down to `base`. Everything else is a function of the point on the line."""
    line = [Vector(p) for p in line]
    normals = out_of(line, middle)
    run = [0.0]
    for a, b in zip(line, line[1:]):
        run.append(run[-1] + (b - a).length)
    rows = []
    for i, (p, n) in enumerate(zip(line, normals)):
        c, r = crown(p), radius(p)
        edge = p - n * c
        low = edge - n * r
        foot = Vector(base(run[i] / run[-1]))
        flat = []
        for k in range(levels + 1):
            q = foot.lerp(low, k / levels)
            if end:
                q = end(p, q)
            flat.append(Vector((side(q.y, q.x), q.x, q.y)))
        x = side(edge.y, edge.x)
        tip, shoulder = Vector((x, edge.x, edge.y)), Vector((x - r, edge.x, edge.y))
        soft = [(1 - t) ** 2 * flat[-1] + 2 * t * (1 - t) * tip + t * t * shoulder for t in corner]
        across = []
        for t in columns:
            q = edge + n * (c * (1 - t * t) + (lift(t, p) if lift else 0))
            across.append(Vector((shoulder.x * t, q.x, q.y)))
        rows.append(flat + soft + across)
    m, n = len(rows[0]), len(rows)
    whole = [r + [Vector((-p.x, p.y, p.z)) for p in reversed(r[:-1])] for r in rows]
    w = len(whole[0])
    o = make(name, [p for r in whole for p in r], [[i * w + k, i * w + k + 1, (i + 1) * w + k + 1, (i + 1) * w + k] for i in range(n - 1) for k in range(w - 1)], PAINT)
    bm = bmesh.new()
    bm.from_mesh(o.data)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4)
    bmesh.ops.dissolve_degenerate(bm, dist=1e-4, edges=bm.edges)
    bm.normal_update()
    c = Vector((0, *middle))
    if sum((f.calc_center_median() - c).dot(f.normal) * f.calc_area() for f in bm.faces) < 0:
        bmesh.ops.reverse_faces(bm, faces=bm.faces)
    bm.to_mesh(o.data)
    bm.free()
    return o


MIDDLE = (-.55, .75)
CABIN_LINE = smooth_line(ARCH_FRONT, 3) + [Vector(SCREEN_LOW).lerp(Vector(SCREEN_TOP), t) for t in (.25, .5, .75)] + smooth_line(ARCH_TOP, 3)


def cabin_crown(p):
    if p.y < 1.03 and p.x > 0:
        return .004
    if p.x > .2:
        return .004 + .020 * smooth(1.40, 1.47, p.y)
    return .024 + .030 * smooth(.2, -.2, p.x) - .014 * smooth(-1.1, -1.6, p.x)


def cabin_round(p):
    if p.x > 0 and p.y < 1.05:
        return .004 + .018 * smooth(.90, 1.05, p.y)
    return .022 + .020 * smooth(.30, .05, p.x)


def cabin(line=CABIN_LINE, levels=10, columns=(1.0, .85, .65, .43, .21, 0), **more):
    return arch("cabin", line, MIDDLE, cabin_side, cabin_crown, cabin_round,
                lambda u: (.600 - 2.495 * u, .300 + .065 * smooth(.62, 1.0, u)), levels, columns, **more)


def hood(line=None, levels=9, columns=(1.0, .93, .84, .74, .66, .635, .54, .445, .42, .30, .20, .125, .100, .05, 0), pressed=True, **more):
    def lift(t, p):
        """Pressed into the sheet: a spine along the middle, and a broad low panel on each side of it."""
        fade = smooth(1.66, 1.54, p.x) * smooth(.52, .60, p.x)
        spine = 1 - min(max((t - .100) / .025, 0), 1)
        panel = min(max((t - .42) / .025, 0), 1) * (1 - min(max((t - .635) / .025, 0), 1))
        return fade * (.012 * spine + .008 * panel)

    def end(p, q):
        """The last sections bend with the pillar and the door."""
        k = smooth(.95, .52, p.x)
        return Vector((q.x + (PILLAR(q.y) - q.x) * k * smooth(1.60, .60, q.x), q.y)) if k else q

    return arch("hood", line or smooth_line(HOOD, 4), (1.0, .5), hood_side, lambda p: .012 + .030 * smooth(.6, 1.3, p.x) + .020 * smooth(1.45, 1.69, p.x),
                lambda p: .016 + .030 * smooth(1.40, 1.68, p.x), lambda u: (1.700 - 1.096 * u, .345 - .045 * smooth(0, .3, u)), levels, columns, lift if pressed else None, end, **more)


# --- Fenders -----------------------------------------------------------------------------------

FENDER = [(1.668, .385), (1.664, .48), (1.632, .60), (1.555, .710), (1.430, .785), (1.255, .815), (1.075, .775), (.930, .678), (.805, .520), (.705, .370), (.655, .285)]


def front_fender(steps=5, across=range(9)):
    """A band over the wheel, like a bicycle's, that rolls down to a lip on the outer side."""
    line = smooth_line(FENDER, steps)
    normals = out_of(line, (1.18, .35))
    n, rows = len(line), []
    for i, (p, d) in enumerate(zip(line, normals)):
        t = i / (n - 1)
        wide = .738 - .050 * smooth(.22, 0, t) - .072 * smooth(.62, 1, t)
        inner = min(hood_side(p.y, p.x) - .03, wide - .14)
        drop = .118 - .045 * smooth(.25, 0, t) - .040 * smooth(.70, 1, t)
        roll = min(.120, (wide - inner) * .5)
        pts = [(inner, -.030), (inner + (wide - roll - inner) * .5, -.004), (wide - roll, .0), (wide - roll * .62, -.006), (wide - roll * .30, -.027),
               (wide - roll * .08, -.063), (wide, -drop + .010), (wide + .003, -drop + .004), (wide - .001, -drop)]
        rows.append([Vector((x, p.x + d.x * a, p.y + d.y * a)) for x, a in (pts[k] for k in across)])
    o = sheet(rows, PAINT, (0, 0, -1), "fender")
    o.data.validate()
    return o


SKIRT = [(-.832, .312), (-.850, .42), (-.893, .56), (-.978, .69), (-1.105, .796), (-1.265, .840), (-1.435, .806), (-1.600, .700), (-1.735, .555), (-1.812, .43), (-1.828, .372)]
SKIRT_W = Curve((-.80, .690), (-1.0, .728), (-1.25, .738), (-1.5, .732), (-1.7, .706), (-1.84, .668))


def rear_fender(steps=4, across=(0, .02, .05, .09, .14, .20, .28, .38, .50, .64, .80, 1.0)):
    """A rounded cover over the upper half of the rear wheel."""
    line = smooth_line(SKIRT, steps)
    n, rows = len(line), []
    a, b = line[0], line[-1]
    for i, p in enumerate(line):
        t = i / (n - 1)
        foot = a.lerp(b, .5 - .5 * math.cos(math.pi * t))
        row = []
        for s in across:
            q = p.lerp(foot, s)
            d = min(((q - u) - (v - u) * min(max((q - u).dot(v - u) / (v - u).length_squared, 0), 1)).length for u, v in zip(line, line[1:]))
            u = min(d / .19, 1)
            low = cabin_side(q.y, q.x) - .004
            row.append(Vector((low + (SKIRT_W(q.x) - low) * (1 - (1 - u) ** 2.3) ** (1 / 2.3), q.x, q.y)))
        last = row[-1]
        row.append(last + Vector((-.014, 0, -.004)))
        rows.append(row)
    return sheet(rows, PAINT, (-1, 0, 0), "fender")


# --- Outlines ----------------------------------------------------------------------------------

SIDES = (SIDE_R, SIDE_R.mirrored())
# (y, z), going around. The front door ends at the post in the middle, the rear one is its mirror image with a tail.
POST = -.262
FRONT_DOOR = [(POST, 1.476), (-.06, 1.466), (.090, 1.424), (.220, 1.336), (.340, 1.196), (.450, 1.030), (.533, .905), (.574, .73), (.574, .345)]
REAR_DOOR = [(POST, 1.476), (-.47, 1.468), (-.68, 1.390), (-.845, 1.238), (-.938, 1.03), (-.952, .87), (-.925, .70), (-.880, .52), (-.838, .345)]
FRONT_PANE = [(-.212, 1.398, .035), (-.030, 1.396, .25), (.165, 1.318, .25), (.300, 1.160, .25), (.408, .975, .055), (-.212, .962, .035)]
REAR_PANE = [(-.312, 1.398, .035), (-.50, 1.392, .25), (-.715, 1.305, .25), (-.850, 1.150, .25), (-.905, .962, .055), (-.312, .962, .035)]
QUARTER = [(-.905, 1.355, .07), (-1.055, 1.390, .12), (-1.225, 1.285, .22), (-1.375, 1.075, .22), (-1.405, .965, .07), (-1.050, .972, .10), (-.965, 1.12, .3)]
SCREEN = mirror_x([(0, 1.402), (.500, 1.402, .045), (.553, 1.092, .045), (0, 1.092)])                  # (x, z)
REAR_GLASS = mirror_x([(0, 1.358), (.395, 1.350, .07), (.462, 1.118, .07), (0, 1.108)])
LID = mirror_x([(0, 1.030), (.522, 1.030, .02), (.405, .452, .03), (0, .452)])
GRILLE = rounded(mirror_x([(0, .530, .2), (.200, .537, .036), (.236, .712, .046), (.120, .761, .2), (0, .777, .2)]), .04)      # (x, z), its frame's outer edge
SLATS = np.linspace(.572, .731, 6).tolist()


# --- Parts -------------------------------------------------------------------------------------

def cloth():
    """The roof: cloth from the windscreen's header over to the frame of the rear window, a finger above the body."""
    line = [p for p in smooth_line(ARCH_TOP, 4) if p.y > 1.035]
    normals = out_of(line, MIDDLE)
    rows = []
    for i, (p, n) in enumerate(zip(line, normals)):
        c = cabin_crown(p)
        edge = p - n * c
        x = cabin_side(edge.y, edge.x) - .016
        half = [(x + .004, -.026), (x + .003, .002), (x - .006, .010), (x - .020, .013)] + [(x * t, .013 + c * (1 - t * t)) for t in (.88, .68, .45, .22, 0)]
        half = [Vector((a, edge.x + n.x * b, edge.y + n.y * b)) for a, b in half]
        rows.append(half + [Vector((-q.x, q.y, q.z)) for q in reversed(half[:-1])])
    out = [sheet(rows, VINYL, (0, 0, -1), "cloth")]
    # Its rolled front edge, and the bright strip that holds the lower end.
    out.append(tube([p + Vector((0, .010, -.006)) for p in rows[0][1:-1]], .015, VINYL, 8))
    out.append(tube([p + Vector((0, -.003, .0)) for p in rows[-1][1:-1]], .008, CHROME, 6))
    return out


def pod(shell, n, at, look):
    """A closed shell, which shows its outside."""
    o = turned(shell, n, PAINT, at, look)
    if sum((p.center - Vector(at)).dot(p.normal) * p.area for p in o.data.polygons) < 0:
        o.data.flip_normals()
    return o


def lamp(at, look, r, depth, glass):
    """A round headlamp in a painted shell that comes to a blunt point behind it."""
    shell = [(-depth, .0), (-depth * .97, r * .28), (-depth * .84, r * .58), (-depth * .60, r * .84), (-depth * .32, r * .98), (-.004, r * 1.03)]
    parts = [pod(shell, 24, at, look)]
    parts.append(turned([(-.010, r * 1.05), (.004, r * 1.08), (.012, r * 1.05), (.014, r * .97), (.008, r * .92)], 24, CHROME, at, look))
    parts.append(turned([(.008, r * .94), (-.016, r * .84), (-.036, r * .58), (-.046, r * .28), (-.048, .0)], 24, LAMP, at, look))
    glass.append(turned([(.008, r * .94), (.018, r * .74), (.025, r * .42), (.027, .0)], 24, GLASS, at, look))
    return parts


def bumper(path, heights, r):
    return [tube([(p.x, p.y, z) for p in path], r, CHROME, 10) for z in heights]


def bow(side_y, corner, middle, n=7):
    """Half of a bumper seen from above, mirrored: around the corner and slightly bowed across."""
    across = [Vector((x, corner[1] + (middle - corner[1]) * (1 - (x / corner[0]) ** 2))) for x in np.linspace(corner[0], 0, n)]
    path = [Vector((corner[0] + .010, side_y))] + bend((corner[0] + .010, side_y), corner, across[1], .07, 6) + across[1:]
    return path + [Vector((-p.x, p.y)) for p in reversed(path[:-1])]


def inside(outline, d):
    """The outline (going around with its inside on the left), drawn in by d."""
    n, out = len(outline), []
    for i, p in enumerate(outline):
        t = (Vector(outline[(i + 1) % n]) - Vector(outline[i - 1])).normalized()
        out.append(Vector(p) + Vector((-t.y, t.x)) * d)
    return out


def half_width(outline, z):
    for p, q in zip(outline, outline[1:]):
        if p.x > 0 and min(p.y, q.y) <= z <= max(p.y, q.y) and p.y != q.y:
            return p.x + (q.x - p.x) * (z - p.y) / (q.y - p.y)
    return 0.0


def nose(skin, glass, cuts):
    out = []
    # Grille: six flat slats and two thin uprights in front of a dark hollow, in a bright frame.
    out.append(sweep(skin, FROM_FRONT, GRILLE, [(-.003, -.006), (-.005, .010), (.0, .018), (.010, .020), (.019, .015), (.022, .004), (.022, -.006)], CHROME, True, .05))
    cuts.append(pocket(skin, FROM_FRONT, inside(GRILLE, .014), .055, TRIM, .06))

    def blade(line, high, front, deep):
        """A flat bar through points on the nose. `high` is half its height, in the direction across the line."""
        t = (Vector(line[-1]) - Vector(line[0])).normalized()
        up = Vector((-t.y, 0, t.x)) * high
        rows = []
        for q in line:
            at = FROM_FRONT.shoot(skin, q)[0]
            rows += [at + up + Vector((0, front, 0)), at - up + Vector((0, front, 0)), at - up + Vector((0, front - deep, 0)), at + up + Vector((0, front - deep, 0))]
        m = len(line)
        return solid(make("slat", rows, [[i * 4 + k, i * 4 + (k + 1) % 4, i * 4 + 4 + (k + 1) % 4, i * 4 + 4 + k] for i in range(m - 1) for k in range(4)]
                          + [[0, 1, 2, 3], [m * 4 - 4 + k for k in range(4)]], RIM))

    for z in SLATS:
        w = half_width(GRILLE, z) - .018
        out.append(blade([(x, z) for x in np.linspace(-w, w, 7).tolist()], .0038, .007, .020))
    for x in (-.083, .083):
        out.append(blade([(x, z) for z in (.545, .61, .68, .748)], .0025, .000, .014))
    out += badges.chevrons(badges.Place(FROM_FRONT.shoot(skin, (0, .653))[0] + Vector((0, .006, 0)), (0, 1, .15)), .078, .66, .42)
    # Bright strip on the spine, with a small rounded end.
    spine = [h[0] + h[1] * .003 for h in (FROM_TOP.shoot(skin, (0, y)) for y in np.linspace(1.57, .62, 12))]
    out.append(tube(spine, .0070, CHROME, 6))
    # Lamps on a bar that crosses the hood's nose.
    for s in (1, -1):
        at, look = Vector((s * .425, 1.600, .800)), Vector((s * .02, 1, -.02))
        out += lamp(at, look, .083, .155, glass)
        out.append(tube([(s * .24, 1.515, .690), (s * .40, 1.515, .690), (s * .425, 1.520, .715), (s * .425, 1.525, .745)], .015, TRIM, 8))
        # Amber lamp on the front of the fender.
        out.append(turned([(-.03, .034), (.004, .034), (.008, .031), (.008, .028)], 16, CHROME, (s * .560, 1.640, .600), (s * .10, 1, .28)))
        out.append(turned([(.004, .030), (.018, .024), (.024, .012), (.026, .0)], 16, AMBER, (s * .560, 1.640, .600), (s * .10, 1, .28)))
        # Gap between the hood and the panel below it, and three slots that let the heat out.
        gap = [(.555, 1.000), (.75, .985), (1.00, .955), (1.20, .905), (1.38, .830), (1.50, .750)]
        f = SIDES[0 if s > 0 else 1]
        out.append(ribbon(skin, f, smooth_line(gap, 4), .0065, TRIM, .0014))
        out.append(ribbon(skin, f, [(.566, .925), (.735, .700), (.835, .575)], .0060, TRIM, .0014))
        for k in range(4):
            out.append(ribbon(skin, f, [(.800 + k * .048, .900 - k * .004), (.812 + k * .048, .800 - k * .004)], .014, TRIM, .0016, False, .05))
    # Bumper of two tubes held by two uprights, and the plate on the nose above it.
    path = bow(1.660, (.665, 1.765), 1.835)
    out += bumper(path, (.310, .392), .0165)
    for s in (1, -1):
        out.append(box((s * .285, 1.832, .364), (.034, .040, .180), CHROME, .014, 2))
        out.append(box((s * .285, 1.851, .364), (.018, .014, .140), TRIM, .005, 1))
        out.append(box((s * .285, 1.72, .365), (.03, .20, .05), TRIM))
    out += number_plate(Vector((0, 1.722, .468)), False, TRIM, PLATE, (.44, .100), CHROME, label="2843 ZB 75")
    return out


def tail(skin):
    out = []
    lid = rounded(LID, .02)
    out.append(ribbon(skin, FROM_BACK, lid, .0070, TRIM, .0014, True, .05))
    for x in (-.085, .085):
        out.append(ribbon(skin, FROM_BACK, [(x * 1.15, 1.000), (x, .640)], .022, PAINT, .0005, False, .06, .006))
    h = FROM_BACK.shoot(skin, (0, .628))
    out.append(turned([(0, .019), (.012, .017), (.018, .010), (.020, .0)], 12, CHROME, h[0], h[1]))
    out.append(box(h[0] + Vector((0, -.026, -.004)), (.085, .012, .017), CHROME, .005, 2, (-.35, 0, 0)))
    out += badges.label(badges.spot(skin, FROM_BACK, (-.335, .672), True), .125, .025, "2 CV 6", PLATE, TRIM, .0155, .080, rim=RIM)
    # Tall lamps beside the lid: red above, amber below, in one bright frame.
    for s in (1, -1):
        c = Vector((s * .452, -1.868, .545))
        turn = (-.33, 0, s * .06)
        m = Matrix.Translation(c) @ Matrix.Rotation(turn[0], 4, "X") @ Matrix.Rotation(turn[2], 4, "Z")
        out.append(box(c, (.076, .050, .182), CHROME, .020, 3, turn))
        out.append(box(m @ Vector((0, -.012, .030)), (.062, .046, .106), TAIL, .016, 2, turn))
        out.append(box(m @ Vector((0, -.011, -.053)), (.062, .046, .056), AMBER, .016, 2, turn))
    out += number_plate(Vector((0, -1.928, .520)), True, TRIM, PLATE, (.44, .100), CHROME, label="2843 ZB 75")
    out.append(box((0, -1.900, .520), (.40, .05, .07), TRIM))
    out.append(box((0, -1.945, .586), (.10, .05, .022), CHROME, .008, 1))
    path = bow(-1.800, (.655, -1.930), -1.985)
    out += bumper(path, (.345, .425), .0165)
    for s in (1, -1):
        out.append(box((s * .300, -1.984, .386), (.032, .038, .150), CHROME, .013, 2))
        out.append(box((s * .300, -1.90, .378), (.03, .17, .045), TRIM))
        out.append(turned([(.0, .026), (.007, .026), (.009, .022), (.010, .0)], 14, REFLECTOR if s > 0 else RED, (s * .52, -1.985, .385), (0, -1, 0)))
        out.append(box((s * .52, -1.968, .385), (.018, .036, .092), TRIM))     # what holds it, between both tubes of the bumper
    out.append(tube([(-.355, .44, .330), (-.36, .3, .235), (-.40, -.9, .235), (-.40, -1.90, .262)], .021, RIM, 10))
    return out


def sides(skin, glass):
    out = []
    for f in SIDES:
        s = -f.d.x
        front, rear = smooth_line(FRONT_DOOR, 4), smooth_line(REAR_DOOR, 4)
        for line in (front, rear):
            out.append(ribbon(skin, f, line, .0100, TRIM, .0014))
        out.append(ribbon(skin, f, [(POST, 1.478), (POST, .345)], .0120, TRIM, .0015))
        out.append(ribbon(skin, f, [(.574, .345), (-.838, .345)], .0100, TRIM, .0014, False, .08))
        # Bright line over both doors, just outside their gap: a gutter for the rain.
        over = [p + (p - Vector((-.262, 1.0))).normalized() * .020 for p in [Vector(p) for p in FRONT_DOOR[-3:0:-1]] + [Vector(p) for p in REAR_DOOR[1:5]]]
        out.append(sweep(skin, f, smooth_line(over, 4), [(-.005, .0), (-.004, .008), (.003, .009), (.005, .0)], CHROME, False, .05))
        # Moulding along the waist, and the dark sill.
        for y0, y1 in ((.518, POST + .012), (POST - .012, -.940)):
            out.append(sweep(skin, f, [(y0, .908), (y1, .908)], [(-.0065, .0), (-.004, .006), (.004, .006), (.0065, .0)], CHROME, False, .15))
        out.append(ribbon(skin, f, [(.598, .321), (-.85, .321)], .038, TRIM, .003, False, .12, .003))
        # Windows: rubber around each, bright around the front one, which slides.
        for pane, bright in ((FRONT_PANE, True), (REAR_PANE, False), (QUARTER, False)):
            line = rounded(pane, .05, 5)
            glass.append(patch("glass", skin, f, line, GLASS, -.008, .09))
            out.append(ribbon(skin, f, line, .026, TRIM, .0016, True, .04, .004))
            if bright:
                out.append(ribbon(skin, f, line, .010, CHROME, .0050, True, .04, .004))
        out.append(ribbon(skin, f, [(.085, .966), (.085, 1.352)], .017, CHROME, .001, False, .10, .005))
        out.append(ribbon(skin, f, [(.055, 1.120), (.055, 1.180)], .018, TRIM, .004, False, .05, .008))
        # Handles: a short bar on a round foot.
        for y in (POST + .085, -.862):
            h = f.shoot(skin, (y, .868))
            out.append(turned([(.0, .024), (.007, .023), (.010, .016), (.022, .009), (.026, .0)], 14, CHROME, h[0], (s, 0, 0)))
            out.append(box(h[0] + Vector((s * .024, .036, .001)), (.012, .100, .015), CHROME, .005, 2))
        # Hinges on the front edge, and a round mirror on an arm.
        base = f.shoot(skin, (.452, .985))[0]
        out.append(box(base + Vector((s * .008, 0, 0)), (.022, .026, .052), CHROME, .006, 1))
        at = Vector((s * .765, .440, 1.055))
        out.append(tube([base + Vector((s * .012, 0, .01)), base + Vector((s * .075, .004, .045)), at + Vector((-s * .01, .012, 0))], .0055, CHROME, 7))
        look = Vector((-s * .15, -1, .03)).normalized()
        out.append(turned([(-.006, .058), (-.003, .060), (.010, .054), (.021, .034), (.025, .0)], 20, CHROME, at, -look))
        out.append(turned([(.005, .058), (.005, .0)], 20, REFLECTOR, at, look))
        # Mud flap behind the front wheel.
        out.append(box((s * .605, .668, .230), (.150, .010, .190), TRIM, .003, 1, (.18, 0, 0)))
    # Fuel cap, on the right.
    h = SIDES[0].shoot(skin, (-1.560, .815))
    out.append(turned([(0, .034), (.016, .034), (.021, .030), (.023, .0)], 18, CHROME, h[0], h[1] + Vector((.4, 0, 0))))
    return out


def screens(skin, glass):
    out = []
    for frame, line in ((FROM_FRONT, rounded(SCREEN, .04)), (FROM_BACK, rounded(REAR_GLASS, .06))):
        glass.append(patch("glass", skin, frame, line, GLASS, -.006, .12))
        front = frame is FROM_FRONT
        out.append(ribbon(skin, frame, line, .030, TRIM, .0020 if front else .016, True, .05, .005))
        if not front:
            out.append(ribbon(skin, frame, line, .010, CHROME, .021, True, .05, .003))
    # Flap for fresh air under the windscreen, and the wipers at its lower edge.
    out.append(ribbon(skin, FROM_FRONT, [(-.50, 1.068), (.50, 1.068)], .0050, TRIM, .0014, False, .1))
    for x0, x1 in ((-.10, -.44), (.36, .02)):
        a, b = FROM_FRONT.shoot(skin, (x0, 1.082)), FROM_FRONT.shoot(skin, (x1, 1.150))
        p, q = a[0] + a[1] * .014, b[0] + b[1] * .014
        out.append(tube([a[0], p, p.lerp(q, .5) + a[1] * .004, q], .0045, RIM, 5))
        out.append(tube([p.lerp(q, .30) - a[1] * .008, q + (q - p) * .12 - a[1] * .008], .0050, TRIM, 5))
        out.append(turned([(0, .013), (.014, .012), (.017, .0)], 10, CHROME, a[0], a[1]))
    return out


def underside():
    out = [box((0, -.62, .312), (1.20, 2.42, .030), TRIM), box((0, 1.10, .345), (.50, 1.00, .16), TRIM, .03, 1), box((0, .80, .265), (.42, .5, .07), TRIM, .02, 1)]
    for y, back in ((AXLE, .52), (-AXLE, .55)):
        # The arms that carry the wheels, and the axle pins.
        for s in (1, -1):
            d = -1 if y > 0 else 1
            out.append(tube([(s * .46, y + d * back, .275), (s * .50, y + d * .20, .270), (s * .53, y, WHEEL_R)], .024, TRIM, 7))
            out.append(tube([(s * .20 if y > 0 else s * .53, y, WHEEL_R + .02), (s * .58, y, WHEEL_R)], .022, TRIM, 7))
    for s in (1, -1):
        # Housings over the rear wheels, inside.
        out.append(box((s * .490, -AXLE, .47), (.030, .74, .40), CABIN))
        out.append(box((s * .555, -AXLE, .672), (.130, .74, .016), CABIN))
    return out


def interior():
    out = [box((0, .49, .72), (1.16, .06, .50), CABIN, .02, 1), box((0, .430, .925), (1.14, .20, .030), CABIN, .010, 1),
           tube([(-.57, .335, .915), (.57, .335, .915)], .013, CABIN, 7), box((-.345, .380, .985), (.20, .10, .085), CABIN, .02, 2)]
    # Front seats: a cushion and a back of cloth stretched over a bent tube.
    for x in (-.315, .315):
        out.append(box((x, -.065, .465), (.50, .47, .100), VINYL, .035, 2, (.10, 0, 0)))
        out.append(box((x, -.340, .735), (.49, .085, .53), VINYL, .035, 2, (.24, 0, 0), (.90, .8)))
        for s in (1, -1):
            out.append(tube([(x + s * .20, .14, .33), (x + s * .22, .14, .425), (x + s * .22, -.24, .400), (x + s * .20, -.24, .33)], .010, RIM, 6))
    out.append(box((0, -.895, .465), (1.02, .47, .110), VINYL, .035, 2, (.10, 0, 0)))
    out.append(box((0, -1.150, .735), (1.02, .090, .50), VINYL, .035, 2, (.27, 0, 0), (.96, .8)))
    out.append(box((0, -1.40, .83), (1.04, .42, .016), CABIN))
    # Steering wheel on the left (the car faces +Y, so its left is -X), with two spokes.
    m = Matrix.Translation((-.315, .215, .905)) @ Matrix.Rotation(math.radians(-56), 4, "X")
    out.append(tube([m @ Vector((math.cos(a) * .195, math.sin(a) * .195, 0)) for a in np.linspace(0, 2 * math.pi, 26, False)], .0105, TRIM, 6, True))
    for a in (-.35, math.pi + .35):
        out.append(tube([m @ Vector((0, 0, -.02)), m @ Vector((math.cos(a) * .19, math.sin(a) * .19, 0))], .009, TRIM, 5))
    out.append(tube([m @ Vector((0, 0, .005)), m @ Vector((0, 0, -.26))], .022, CABIN, 10))
    # Gear lever: a rod with a ball out of the dashboard.
    out.append(tube([(-.06, .40, .895), (-.06, .235, .890), (-.06, .205, .915)], .007, CHROME, 6))
    out.append(turned([(-.02, .0), (-.012, .017), (.012, .017), (.02, .0)], 10, TRIM, (-.06, .200, .925), (0, 0, 1)))
    out.append(box((0, .185, 1.385), (.17, .020, .048), TRIM, .008, 1))
    return out


# --- Wheel (centred on its axle; +X is the outer side) ----------------------------------------

def wheel():
    w, r, rim = WHEEL_W * .5, WHEEL_R, RIM_R
    tire = [(-w + .014, rim - .006), (-w + .003, rim + .016), (-w, r - .040), (-w + .007, r - .013), (-w + .020, r - .002),
            (-.024, r), (-.022, r - .007), (-.016, r - .007), (-.014, r), (.014, r), (.016, r - .007), (.022, r - .007), (.024, r),
            (w - .020, r - .002), (w - .007, r - .013), (w, r - .040), (w - .003, rim + .016), (w - .014, rim - .006)]
    parts = [lathe(tire, 24, lambda i: TIRE)]
    # One pressed disc: rolled edge, deep well, a raised ring that carries the holes, and a bright cap.
    disc = [(w - .014, rim - .006), (w - .004, rim - .001), (w - .003, rim - .007), (w - .010, rim - .014), (w - .024, rim - .020), (w - .032, rim - .030),
            (w - .030, rim - .044), (w - .016, rim - .062), (w - .012, rim - .078), (w - .013, rim - .098), (w - .018, rim - .112), (w - .018, .060)]
    parts.append(lathe(disc, 24, lambda i: ENAMEL))
    x0 = w - .018
    parts.append(lathe([(x0 - .002, .070), (x0 + .004, .070), (x0 + .012, .064), (x0 + .024, .044), (x0 + .031, .020), (x0 + .032, .0)], 18, lambda i: CHROME))
    parts.append(lathe([(-w + .014, rim - .006), (-w + .03, rim - .022), (-w + .035, .06), (-w + .035, .0)], 24, lambda i: TRIM))
    # Eight round holes: dark discs lying on the slope of the ring.
    for k in range(8):
        a = 2 * math.pi * (k + .5) / 8
        c, s = math.cos(a), math.sin(a)
        at = Vector((w - .0232, c * (rim - .053), s * (rim - .053)))
        look = Vector((.79, c * .62, s * .62))
        parts.append(turned([(.0016, .0165), (.0020, .0)], 8, TRIM, at, look))
    for o in parts[:4]:
        solid_normals(o)
    for o in parts:
        finish(o, 40)
    for o, out in ((parts[1], 1), (parts[2], 1), (parts[3], -1)):
        if sum(p.normal.x * p.area for p in o.data.polygons) * out < 0:
            o.data.flip_normals()
    return join("wheel", parts)


def plain_front(level):
    """Stands in for the grille and the number plates at a distance."""
    nose_at = Curve(*[(z, y) for y, z in HOOD[:5]])
    line = inside(GRILLE, .001)[::3]

    def ring(k, ahead):
        pts = [(x * k, .653 + (z - .653) * k) for x, z in line + line[:1]]
        return [Vector((x, nose_at(z) - .10 * x * x + ahead, z)) for x, z in pts]

    out = [sheet([ring(1.03, .020), ring(.89, .026)], CHROME, (0, -1, 0)), sheet([ring(.91, .024), ring(.02, .024)], TRIM, (0, -1, 0))]
    for z in SLATS[::2] + SLATS[-1:]:
        w = half_width(GRILLE, z) - .02
        out.append(sheet([[Vector((x, nose_at(z + d) - .10 * x * x + .029, z + d)) for d in (-.007, .007)] for x in (-w, 0, w)], RIM, (0, -1, 0)))
    for y, z, look in ((1.732, .468, -1), (-1.938, .520, 1)):
        out.append(sheet([[Vector((x, y, z + d)) for d in (-.050, .050)] for x in (-.22, .22)], TRIM, (0, look, 0)))
    return out


def traffic(level):
    """The car from 68 m on, drawn from the same curves with few points. Halved again and again, the detailed one with its many panels had lost its
    bonnet and half its fenders in `tiny`, which casts the shadow of the near car, too."""
    far = level == "far"

    def few(line, steps, every):
        line = smooth_line(line, steps)
        return line[:-1:every] + line[-1:]

    front = [Vector(p) for p in ARCH_FRONT[:1] + ARCH_FRONT[3:]] if far else [Vector(p) for p in (ARCH_FRONT[0], SCREEN_LOW)]
    roof = [Vector(p) for i, p in enumerate(ARCH_TOP) if far or i in (0, 2, 4, 6, 7, 9, 11, 13)]
    cloth_at = lambda t, p: .012 * (p.x < .25 and p.y > 1.035)
    body = cabin(front + roof, 3 if far else 2, (1.0, .55, 0) if far else (1.0, 0), lift=cloth_at, corner=(.25, .75) if far else (.5,))
    body.data.materials.append(mat(VINYL))
    for p in body.data.polygons:
        p.material_index = int(abs(p.normal.x) < .35 and p.center.z > 1.02 and p.center.y < .26)
    bonnet = hood(few(HOOD, 2, 2 if far else 4), 3 if far else 2, (1.0, .5, 0), False, corner=(.25, .75) if far else (.5,))
    for v in bonnet.data.vertices:
        v.co.y -= .05 * smooth(.66, .61, v.co.y)      # into the cabin: no slit between them
    parts = [body, bonnet, box((0, -.62, .312), (1.16, 2.42, .030), TRIM), box((0, 1.10, .345), (.50, 1.00, .16), TRIM)] + plain_front(level)
    for frame, line in ((FROM_FRONT, rounded(SCREEN, .04, 1)), (FROM_BACK, rounded(REAR_GLASS, .06, 2 if far else 1))):
        parts.append(decal(body, frame, line, GLASS, .008))
    right = [front_fender(1, (0, 2, 4, 6, 8) if far else (0, 2, 5, 8)), rear_fender(1, (0, .06, .18, .45, 1.0) if far else (0, .09, .28, 1.0))]
    if far:
        right.append(sheet([[v.co.copy() for v in right[0].data.vertices[k:k + 5]] for k in range(0, len(right[0].data.vertices), 5)], TRIM, (0, 0, 1)))      # its inner side
    ahead = [(y - .035 * smooth(.10, .30, y), z, *more) for y, z, *more in FRONT_PANE]      # clear of the pillar's rounded edge
    right += [decal(body, SIDE_R, rounded(pane, .05, 3 if far else 2), GLASS, .008) for pane in (ahead, REAR_PANE, QUARTER)]
    right.append(decal(body, SIDE_R, [(-.85, .302), (.598, .302), (.598, .345), (-.85, .345)], TRIM, .004))
    at, look, r, n = Vector((.425, 1.600, .800)), Vector((.02, 1, -.02)), .083, 10 if far else 6
    right += [pod([(-.155, .0), (-.093, r * .84), (.004, r * 1.06)], n, at, look), turned([(.004, r * 1.06), (.012, r * .92)], n, CHROME, at, look), turned([(.012, r * .92), (.020, .0)], n, LAMP, at, look),
              turned([(.0, .034), (.024, .0)], 6, AMBER, (.560, 1.640, .600), (.10, 1, .28))]
    turn = (-.33, 0, .06)
    right += [box((.452, -1.868 + d, z), (.066, .056, h), m, rot=turn) for m, d, z, h in ((TAIL, -.021, .572, .112), (AMBER, .006, .492, .062))]
    if far:
        right += [turned([(-.005, .060), (.022, .0)], 8, CHROME, (.765, .440, 1.055), (.15, 1, -.03)), turned([(.005, .060), (.006, .0)], 8, RIM, (.765, .440, 1.055), (-.15, -1, .03))]
    for y0, y1, y2, zs in ((1.660, 1.765, 1.835, (.310, .392)), (-1.800, -1.930, -1.985, (.345, .425))):
        path = [(.672, y0), (.655, y1), (.34, y1 + (y2 - y1) * .74), (0, y2)]
        path += [(-x, y) for x, y in reversed(path[:-1])]
        for z in zs:
            parts.append(tube([(x, y, z) for x, y in path], .0165, CHROME, 4) if far else sheet([[(x, y, z + d) for d in (-.017, .017)] for x, y in path], CHROME, (0, -1 if y0 > 0 else 1, 0)))
    return [o for o in parts + right + mirrored([o for o in right if o]) if o]


# --- Putting it together -----------------------------------------------------------------------

def build():
    cab, bonnet = cabin(), hood()
    skin_c, skin_h = Skin(cab), Skin(bonnet)
    smooth_cab = cab.copy()
    smooth_cab.data = cab.data.copy()
    glass = []
    openings = []
    extra = nose(skin_h, glass, openings) + tail(skin_c) + sides(skin_c, glass) + screens(skin_c, glass) + interior() + underside()
    top = cloth()
    wings = [front_fender(), rear_fender()]
    for o in wings:
        thicken(o, .010)
    wings += mirrored(wings)
    cut(bonnet, openings)
    finish(bonnet, 26)      # keeps the edges of its ribs
    thicken(cab, .028)
    holes = [prism(rounded(p, .05, 5), "x", -1.3, 1.3, TRIM) for p in (FRONT_PANE, REAR_PANE, QUARTER)]
    holes += [prism(rounded(SCREEN, .04), "y", .05, 1.0, TRIM), prism(rounded(REAR_GLASS, .06), "y", -1.0, -2.2, TRIM)]
    opening = [(-AXLE + math.cos(a) * .350, WHEEL_R + math.sin(a) * .360) for a in np.linspace(0, 2 * math.pi, 28, False)]
    holes += [prism(opening, "x", s * .42, s * 1.0, TRIM) for s in (1, -1)]
    cut(cab, holes)
    cut(top[0], [prism(rounded(REAR_GLASS, .06), "y", -1.0, -2.2, TRIM)])
    keep_reflections(cab, smooth_cab, True)
    bpy.data.objects.remove(smooth_cab)
    extra = [o for o in extra + top + wings if o]
    for o in extra:
        finish(o)
    extra.append(bonnet)
    print("PARTS", count(cab), sorted(((count(o), o.name) for o in extra), reverse=True)[:14])
    car, pane = join("body", [cab] + extra), join("glass", glass)
    for p in pane.data.polygons:
        p.use_smooth = True
    return car, pane, wheel()


if __name__ == "__main__":
    run(Spec("rolltop", AXLE, WHEEL_R, WHEEL_W, WHEEL_X, RIM_R, lambda p: True, .012, traffic, ENAMEL, far_glass=False), build)
