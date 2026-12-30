"""French standard city bus of 1965 to 1989 (SAVIEM SC 10) in the green and cream of Paris, as delivered in 1977: closed body, two doors. Run as in carkit.py.

Measured in five photos of one bus, their cameras solved together: they agree within 2 cm. What makes the shape: upright sides around a plan that
narrows ahead of the front axle and ends in a bowed face, a windscreen that is a cylinder lying on its side (upright below, curving back above), set into
that face behind a ledge, so that its pillars are arcs, tall corner panes at both ends, and a peak over the screen with the line's number.
The body is a grid around the plan, not a `Coach`: its rows follow the colours of the livery, so no edge between two paints needs a sticker.
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import badges
from family import *

AXLE, TRACK, RADIUS = 2.790, 1.035, .488
SEAT_AT = (.560, 4.020, 1.190)
FLOOR = .660
LINE, FLEET, PLATE_TEXT = "31", "7412", "482 QFA 75"
AHEAD, ASTERN = Frame((0, 5, 0), (1, 0, 0), (0, -1, 0)), Frame((0, -5, 0), (1, 0, 0), (0, 1, 0))
SIDE_L = SIDE_R.mirrored()
# The plan at the waist, from the middle of the front around the right side to the middle of the back.
KINK = 4.140      # ahead of it the sides run in
NOSE = [(0, 5.350), (.30, 5.345), (.55, 5.318), (.68, 5.278), (.80, 5.215), (.90, 5.135), (.97, 5.045), (1.008, 4.960), (1.031, 4.880)]
TAIL_END = [(1.250, -4.950), (1.228, -5.110), (1.170, -5.235), (1.080, -5.318), (.960, -5.378), (.800, -5.418), (.500, -5.450), (0, -5.470)]
SCREEN_Y = Curve((1.440, 5.190), (1.520, 5.212), (1.640, 5.234), (1.780, 5.238), (1.920, 5.228), (2.044, 5.205), (2.150, 5.168), (2.230, 5.120), (2.290, 5.060), (2.345, 4.965), (2.400, 4.880))
TOP = 2.475
# Heights where the paint changes: two cream stripes on the green, cream from the waist up. In front the cream reaches down to the lamps.
STRIPES = (.503, .594, 1.156, 1.241, 1.327)
SWOOP = Curve((.56, .940), (.80, .940), (.90, .958), (.97, 1.000), (1.008, 1.070), (1.031, 1.152))
SLANT = (4.750, 4.825)   # where the dark band under the waist begins, at its top and its foot


def bowed(half, n):
    """A line from the middle to the side as a soft curve, level where it meets its mirror image."""
    whole = smooth_line([(-x, y) for x, y in half[:0:-1]] + list(half), n)
    return [Vector((max(p.x, 0), p.y)) for p in whole[(len(half) - 1) * n:]]


def outline(step=.60, soft=2, side=()):
    """The right half of the plan, seen from above, from the middle of the front to the middle of the back."""
    nose = bowed(NOSE, soft) if soft else [Vector(p) for p in NOSE]
    tail = bowed(TAIL_END[::-1], soft)[::-1] if soft else [Vector(p) for p in TAIL_END]
    marks = sorted({KINK + .02, KINK - .02, *side}, reverse=True)
    ys = [y for y in marks if y > KINK] + [KINK] + [y for y in marks if y < KINK]
    y = 3.360
    while y > -4.80:
        ys.append(y)
        y -= step
    line = [(1.031, 4.880), (1.232, KINK), (1.250, 3.360), (1.250, -4.950)]

    def across(y):
        for a, b in zip(line, line[1:]):
            if b[1] <= y <= a[1]:
                return a[0] + (b[0] - a[0]) * (a[1] - y) / (a[1] - b[1])
    return nose + [Vector((across(y), y)) for y in ys] + tail


def upper(x, y):
    """Above the waist the corners of the face stand out a little more."""
    if y < 4.80:
        return x, y
    k = .034 * smooth(.62, .85, x) * (1 - smooth(.95, 1.031, x))
    return x + k * .55, y + k


def place(p, z, inset=0.0):
    """A point of the plan at the height z. The sides lean in by 3 cm above the waist."""
    x, y = p
    rise = smooth(1.375, 1.460, z)
    ux, uy = upper(x, y)
    x, y = x + (ux - x) * rise, y + (uy - y) * rise
    x *= 1 - .022 * smooth(1.40, 2.60, z)
    if y > 4.4:
        limit = SCREEN_Y(max(z, 1.44))
        if z < 1.44:
            limit += (5.42 - limit) * (1 - smooth(1.380, 1.44, z))
        soft = .012
        y = (y + limit - math.sqrt((y - limit) ** 2 + soft * soft)) / 2 + soft / 2 * smooth(0, .1, abs(y - limit))
    if inset:
        x, y = max(x - inset, 0) if x > 1e-6 else 0, y - inset * max(-1, min(1, y / 4.6))
    return Vector((x, y, z))


def heights(p):
    """The rows of the grid at a point of the plan, each with the paint of the band above it."""
    a, b, c, d, w = STRIPES
    front = p.y > 4.868
    if front:
        c = SWOOP(p.x)
        d = c + (w - c) * .5
    return [.262, .380, a, b, b + (c - b) * .5, c, d, w]


UPPER_ROWS = [1.375, 1.410, 1.440, 1.540, 1.680, 1.820, 1.950, 2.050, 2.140, 2.230, 2.290, 2.345, 2.400, TOP]


def body(level=None):
    """The closed box below the roof."""
    half = outline() if not level else outline(9, 0 if level == "far" else 0)
    if level:
        keep = (0, 2, 4, 6, 8) if level == "far" else (0, 3, 5, 8)
        nose, rest = [half[i] for i in keep], half[len(NOSE):-len(TAIL_END)]
        back = half[-len(TAIL_END):]
        rest = [p for p in rest if abs(p.y - KINK) < .001]
        half = nose + rest + [back[i] for i in ((0, 2, 4, 7) if level == "far" else (0, 3, 7))]
    ring = half + [Vector((-p.x, p.y)) for p in half[-2:0:-1]]
    up = UPPER_ROWS if not level else [1.440, 1.780, 2.050, 2.230, TOP] if level == "far" else [1.440, 2.050, TOP]
    rows = [[place((abs(p.x), p.y), z) * Vector((-1 if p.x < 0 else 1, 1, 1)) for z in heights(Vector((abs(p.x), p.y))) + up] for p in ring]
    n, m = len(ring), len(rows[0])
    verts = [v for r in rows for v in r]
    faces, paint = [], []
    for i in range(n):
        j = (i + 1) % n
        y = (ring[i].y + ring[j].y) / 2
        for k in range(m - 1):
            faces.append((i * m + k, j * m + k, j * m + k + 1, i * m + k + 1))
            green = k in (0, 1, 3, 4) or (k == 2 and y > 4.95) or (k == 6 and y < 4.80)      # the lower stripe stops at the front bumper
            paint.append(PAINT if green else IVORY)
    faces += [[i * m for i in range(n)][::-1], [i * m + m - 1 for i in range(n)]]
    paint += [TRIM, IVORY]
    o = make("shell", verts, faces, PAINT)
    for material in (IVORY, TRIM):
        o.data.materials.append(mat(material))
    for f, p in zip(o.data.polygons, paint):
        f.material_index = (PAINT, IVORY, TRIM).index(p)
    bm = bmesh.new()
    bm.from_mesh(o.data)
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(o.data)
    bm.free()
    return o


def room():
    """The space inside, to be cut out of the box."""
    half = outline(3.0, 1)
    ring = half + [Vector((-p.x, p.y)) for p in half[-2:0:-1]]
    zs = [FLOOR, 1.30, 1.44, 1.64, 1.88, 2.05, 2.18, 2.29, 2.375]
    verts = [place((abs(p.x), p.y), z, .055) * Vector((-1 if p.x < 0 else 1, 1, 1)) for p in ring for z in zs]
    n, m = len(ring), len(zs)
    faces = [(i * m + k, (i + 1) % n * m + k, (i + 1) % n * m + k + 1, i * m + k + 1) for i in range(n) for k in range(m - 1)]
    walls = len(faces)
    faces += [[i * m for i in range(n)][::-1], [i * m + m - 1 for i in range(n)]]
    o = make("cut", verts, faces, ENAMEL)
    o.data.materials.append(mat(CABIN))
    for i, f in enumerate(o.data.polygons):
        f.material_index = 1 if i == walls or i < walls and i % (m - 1) == 0 else 0
    return solid(o)


# --- Openings --------------------------------------------------------------------------------

LOW, HIGH = 1.520, 2.415
# From tail to nose: (rear edge, front edge, has a sliding upper half) of the rubber around each side window.
RIGHT = [(-5.146, -4.416, True), (-4.372, -2.830, True), (-2.781, -2.015, True), (.028, 1.400, True), (1.433, 2.769, True), (2.803, 3.327, False)]
LEFT = [(-5.146, -4.416, True), (-4.372, -2.830, True), (-2.781, -1.412, False), (-1.380, -.005, True), (.028, 1.400, False), (1.433, 2.769, True), (2.803, 4.108, False)]
CAB = (4.190, 4.846)
LEAVES_MID = [(-1.696, -1.462), (-1.369, -1.097), (-.887, -.646), (-.563, -.288)]
LEAVES_FRONT = [(3.499, 3.762), (3.869, 4.071), (4.292, 4.521), (4.619, 4.838)]
LEAVES_LOW = [(3.848, 4.050), (4.270, 4.501), (4.604, 4.823)]
SCREEN = [(-.800, 1.452), (0, 1.447), (.800, 1.452), (.836, 1.490), (.842, 1.600), (.842, 1.750), (.850, 1.900), (.870, 2.010), (.900, 2.100), (.935, 2.180), (.950, 2.250), (.925, 2.310), (.860, 2.338), (.60, 2.345), (0, 2.345)]
BACK_GLASS = rounded([(-.836, 1.516), (.836, 1.516), (.836, 2.415), (-.836, 2.415)], .130, 6)
CORNER_F = Frame((.950, 5.080, 0), (-.72, .69, 0), (-.69, -.72, 0))
CORNER_B = Frame((1.060, -5.300, 0), (.80, .60, 0), (-.60, .80, 0))


def slot(a, b, low, high, r, n=4):
    return rounded([(a, low), (b, low), (b, high), (a, high)], r, n)


def tall(a, b, low, high):
    """A pane with round ends, as in the leaves of the doors."""
    return slot(a, b, low, high, (b - a) * .49, 5)


def inner(line, d):
    return [Vector(p) for p in badges.grown([tuple(p) for p in line], -d)]


def through(line, side, depth=.90):
    return prism(line, "x", side * depth, side * 1.40, TRIM)


def pane(skin, frame, line, parts, panes, rim=None, step=.30, rubber=.024, sunk=.012):
    """Glass in black rubber, which starts at the outline. rim: width of the bright frame inside it."""
    seal = inner(line, rubber / 2)
    panes.append(patch("pane", skin, frame, inner(line, rubber * .6), GLASS, -sunk, step))
    flat = frame in (SIDE_R, SIDE_L)      # thirty narrow ones: rounded, they would take as many triangles as the roof
    parts.append(ribbon(skin, frame, seal, rubber, TRIM, .004 if flat else .002, True, step, 0 if flat else .006, 9))
    if rim:
        parts.append(ribbon(skin, frame, inner(line, rubber + rim / 2), rim, RIM, -.001, True, step, .004, 9))


def screen_line():
    right = [p for p in SCREEN if p[0] >= 0]
    return smooth_line(right, 2)[:-1] + [Vector((0, 2.345))] + [Vector((-p[0], p[1])) for p in smooth_line(right, 2)[-2:0:-1]]


def corner_pane():
    """Between the arched pillar and the upright one: drawn on a board square to the corner."""
    def u(x, y):
        return (Vector((x, y, 0)) - CORNER_F.o).dot(CORNER_F.u)
    a, b = u(.868, 5.228), u(1.020, 4.918)
    return rounded([(b, 1.462), (a - .01, 1.462), (a, 1.600), (a, 1.780), (a - .012, 1.920), (a - .050, 2.060), (a - .110, 2.180), (b + .085, 2.290), (b, 2.290)], .075, 5)


GRILLE = rounded(box_of(-.500, .500, .590, 1.002), .006, 2)
ARCHES = [[(s * AXLE + .600, .250)] + [(s * AXLE + .600 * math.cos(a), RADIUS + .600 * math.sin(a)) for a in np.linspace(0, math.pi, 21)] + [(s * AXLE - .600, .250)] for s in (1, -1)]


def shell(parts, panes):
    hull = body()
    skin = Skin(hull)
    cuts = [room()]
    for a in ARCHES:
        line = [(a[0][0], .05)] + list(a) + [(a[-1][0], .05)]
        cuts += [prism(line, "x", s * .62, s * 1.40, TRIM) for s in SIDES]
    right = [slot(a, b, LOW, HIGH, .115) for a, b, _ in RIGHT]
    left = [slot(a, b, LOW, HIGH, .115) for a, b, _ in LEFT]
    cab = slot(*CAB, 1.505, 2.392, .105)
    doors = [tall(a, b, 1.540, 2.378) for a, b in LEAVES_MID + LEAVES_FRONT] + [tall(a, b, .428, 1.238) for a, b in LEAVES_LOW]
    cuts += [through(inner(w, .014), 1) for w in right + doors] + [through(inner(w, .014), -1) for w in left + [cab]]
    screen, corner = screen_line(), corner_pane()
    back = [Vector((p[0], p[1])) for p in slot(-.235, .232, 1.506, 2.418, .125)]
    cuts += [pocket(skin, AHEAD, inner(screen, .012), .20, TRIM, .12), pocket(skin, ASTERN, inner(BACK_GLASS, .014), .20, TRIM, .25)]
    for frame, line in ((CORNER_F, corner), (CORNER_B, back)):
        one = pocket(skin, frame, inner(line, .012), .16, TRIM, .10)
        cuts += [one] + mirrored([one])
    cuts.append(pocket(skin, AHEAD, GRILLE, .110, TRIM, .15))
    bowls = [pocket(skin, AHEAD, rounded(box_of(.592, .838, .652, .905), .028, 3), .062, PAINT, .06, draft=.022, lift=.004)]
    cuts += bowls + mirrored(bowls)
    original = hull.copy()
    original.data = hull.data.copy()
    cut(hull, cuts)
    keep_reflections(hull, original, crisp=True)
    bpy.data.objects.remove(original)
    parts.append(hull)
    for line, (_, _, slides) in zip(right, RIGHT):
        pane(skin, SIDE_R, line, parts, panes, .022 if slides else None)
    for line in doors:
        pane(skin, SIDE_R, line, parts, panes, None, .3, .020)
    for line, (_, _, slides) in zip(left, LEFT):
        pane(skin, SIDE_L, line, parts, panes, .022 if slides else None)
    pane(skin, SIDE_L, cab, parts, panes, .034)
    pane(skin, AHEAD, screen, parts, panes, None, .09, .030)
    pane(skin, ASTERN, BACK_GLASS, parts, panes, .026, .16, .034)
    for frame, line in ((CORNER_F, corner), (CORNER_B, back)):
        a, b = [], []
        pane(skin, frame, line, a, b, None, .08, .024)
        parts += both(a)
        panes += both(b)
    return skin


# --- Roof ------------------------------------------------------------------------------------

# The section of the roof from the gutter to the middle, as far as the front doors: how far in, and the height. The side view shows only its height;
# how round it is comes from the outline in the quarter photos.
SECTION = [(0.000, 2.462), (0.020, 2.510), (0.041, 2.561), (0.048, 2.607), (0.083, 2.668), (0.146, 2.725), (0.243, 2.780), (0.375, 2.830), (0.546, 2.873), (0.748, 2.905), (0.986, 2.925), (1.250, 2.931)]
STERN = [0, 0, .002, .004, .011, .030, .069, .160, .335, .610, .920, 1.250]      # how far in at the same heights over the rear window, where it is fuller


def brow(x, z):
    """How far the face over the screen reaches forwards: bowed, and leaning out a little."""
    return 5.220 - .029 * (x / .925) ** 2 + .112 * (z - 2.44)


def section(y, wide):
    """The section at y, whose half width there is `wide`. Ahead of the front doors the roof is boxier and falls towards the screen."""
    k = max(0, (y - 4.20) / .992) ** .57
    old = [(wide * (1 - t / 1.25), z) for t, z in SECTION]
    if k <= 0:
        return old
    lean, r, crown = .032, .167, .032
    top = 2.795
    shoulder, flat = top - crown - r, wide - lean - r
    new = [(wide, 2.462), (wide - lean * .3, 2.505), (wide - lean * .65, 2.550)]
    new += [(flat + r * math.cos(a), shoulder + r * math.sin(a)) for a in (0, .33, .66, 1.0, 1.30, math.pi / 2)]
    new += [(flat * s, top - crown * s * s) for s in (.66, .33, 0)]
    return [(p[0] + (q[0] - p[0]) * k, p[1] + (q[1] - p[1]) * k) for p, q in zip(old, new)]


def gutter(level=None):
    """The edge of the roof from the front right corner around the back to the middle."""
    flank = [(.916, 5.192), (1.034, 4.880), (1.234, KINK), (1.256, 3.360)]
    pts = []
    if not level:
        for a, b, n in ((flank[0], flank[1], 4), (flank[1], flank[2], 8), (flank[2], flank[3], 3)):
            pts += [Vector(a).lerp(Vector(b), k / n) for k in range(n)]
        pts += [Vector((1.256, y)) for y in np.linspace(3.360, -4.60, 6)]
        pts += bowed([(0, -5.478), (.50, -5.458), (.80, -5.426), (.965, -5.386), (1.085, -5.326), (1.175, -5.243), (1.234, -5.115), (1.256, -4.95)], 2)[::-1]
    else:
        pts = [Vector(p) for p in flank[:3]] + [Vector((1.256, 3.0))]
        pts += [Vector(p) for p in ([(1.256, -4.95), (1.175, -5.243), (.80, -5.426), (0, -5.478)] if level == "far" else [(1.256, -4.95), (.965, -5.386), (0, -5.478)])]
    return pts


def vault(level=None):
    """The roof as rows from the gutter to the middle line. Behind, they fan out from a hub on that line."""
    keep = range(len(SECTION)) if not level else (0, 3, 4, 6, 8, 11) if level == "far" else (0, 3, 4, 7, 11)
    hub, rows = -4.10, []
    for p in gutter(level):
        if p.y >= hub:
            row = [Vector((x, p.y, z)) for x, z in section(p.y, p.x)]
            if p.y > 4.60:      # the front edge is bowed
                k = smooth(4.60, 5.19, p.y)
                for q in row:
                    q.y += k * (brow(q.x, q.z) - 5.192)
        else:
            c = Vector((0, hub))
            back = smooth(0, 1, (hub - p.y) / (c - p).length)
            row = []
            for (t, z), full in zip(SECTION, STERN):
                q = p.lerp(c, min(((t + (full - t) * min(1, 2 * back)) / 1.25) ** (1 - .10 * back), 1))
                row.append(Vector((q.x, q.y, z)))
        rows.append([row[i] for i in keep])
    return rows


BLOCK = [(3.182, 2.529), (4.151, 2.518), (3.985, 2.668), (3.094, 2.668), (3.094, 2.607)]      # the wide end of the green band


def roof(parts, level=None):
    rows = vault(level)
    band = 3 if not level else 1
    full = rows + [[Vector((-q.x, q.y, q.z)) for q in r] for r in rows[-2::-1]]
    n, m = len(full), len(full[0])
    verts = [q for r in full for q in r]
    faces = [(i * m + k, (i + 1) * m + k, (i + 1) * m + k + 1, i * m + k + 1) for i in range(n - 1) for k in range(m - 1)]
    o = make("roof", verts, faces, IVORY)
    o.data.materials.append(mat(PAINT))
    for f in o.data.polygons:
        i, k = divmod(f.index, m - 1)
        f.material_index = int(k == band and max(full[i][0].y, full[i + 1][0].y) < 3.37)
    bm = bmesh.new()
    bm.from_mesh(o.data)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4)
    bmesh.ops.dissolve_degenerate(bm, edges=bm.edges, dist=1e-4)
    if not level:      # cut along the edges of the block, so that no sticker has to lie on the curve
        ring = [Vector((0, *p)) for p in BLOCK]
        middle = sum(ring, Vector()) / len(ring)
        for a, b in zip(ring, ring[1:] + ring[:1]):
            near = [f for f in bm.faces if abs(f.calc_center_median().x) > .9 and any(2.9 < v.co.y < 4.3 for v in f.verts) and min(v.co.z for v in f.verts) < 2.70]
            geom = list({e for f in near for e in f.edges}) + list({v for f in near for v in f.verts}) + near
            bmesh.ops.bisect_plane(bm, geom=geom, plane_co=a, plane_no=(b - a).cross(Vector((1, 0, 0))), dist=1e-5)
        for f in bm.faces:
            c = f.calc_center_median()
            c.x = 0
            if all((b - a).cross(c - a).x * (b - a).cross(middle - a).x > 0 for a, b in zip(ring, ring[1:] + ring[:1])):
                f.material_index = 1
    bm.normal_update()
    if sum(f.normal.z * f.calc_area() for f in bm.faces) < 0:
        bmesh.ops.reverse_faces(bm, faces=bm.faces)
    bm.to_mesh(o.data)
    bm.free()
    finish(o, 50)
    parts.append(o)
    return o, rows


@badges.emblem
def line_number(place, height, width):
    """Marked as an emblem, not as lettering, so that it can still be read from across the street."""
    return badges.word.__wrapped__(place, LINE, height, PLATE, width, z1=.0010)


def peak(parts, skin, rows):
    """The face over the screen: the rolled edge of the roof, a pressed panel with the number of the line, and the lip below it."""
    rim = rows[0]
    side = rim + [Vector((-q.x, q.y, q.z)) for q in rim[-2::-1]]
    n = len(side)

    def ringed(k, d):
        out = []
        for i, q in enumerate(side):
            a, b = side[max(i - 1, 0)], side[min(i + 1, n - 1)]
            t = Vector((b.x - a.x, b.z - a.z)).normalized()
            x, z = q.x - t.y * k, max(q.z + t.x * k, 2.440)
            out.append(Vector((x, brow(x, z) + d, z)))
        return out
    loops = [ringed(k, d) for k, d in ((0, 0), (.004, .009), (.013, .012), (.021, .006), (.030, -.014), (.040, -.018))]
    vs = [p for r in loops for p in r]
    fs = [(j * n + i, j * n + i + 1, (j + 1) * n + i + 1, (j + 1) * n + i) for j in range(len(loops) - 1) for i in range(n - 1)]
    o = make("rim", vs, fs, IVORY)
    if sum(f.normal.y * f.area for f in o.data.polygons) < 0:
        o.data.flip_normals()
    finish(o, 40)
    parts.append(o)
    # The panel with its lower corners rounded, the band below it, and the lip.
    edge = [p for p in loops[-1] if p.x > 1e-4]
    xs = sorted({round(p.x, 4) for p in edge} | set(np.linspace(0, edge[0].x - .07, 7).round(4).tolist()) | {round(edge[0].x - v, 4) for v in (.004, .015, .032, .052)})
    line = sorted((p.x, p.z) for p in loops[-1] if p.x > -1e-4)

    def high(x):
        for a, b in zip(line, line[1:]):
            if a[0] <= x <= b[0]:
                return a[1] + (b[1] - a[1]) * (x - a[0]) / max(b[0] - a[0], 1e-6)
        return line[-1][1]

    def foot(x):
        r, c = .060, edge[0].x - .060
        return 2.466 + (r - math.sqrt(max(r * r - (x - c) ** 2, 0)) if x > c else 0)
    xs = [-x for x in xs[:0:-1]] + xs
    panel = [[Vector((x, brow(x, z) - .018, z)) for z in (foot(abs(x)), max(foot(abs(x)), high(abs(x))))] for x in xs]
    face = sheet(panel, IVORY, (0, -1, 0))
    # Open behind the blind: in the light versions the cream would break through it.
    low, high_, wide = 2.502, 2.694, .625
    at = lambda x, *zs: [Vector((x, brow(x, z) - .018, z)) for z in zs]
    rows = [at(-wide, foot(wide), high(wide))] + [q for q in panel if abs(q[0].x) < wide] + [at(wide, foot(wide), high(wide))]
    parts += [sheet(some, IVORY, (0, -1, 0)) for some in (
        [q for q in panel if q[0].x < -wide] + rows[:1], rows[-1:] + [q for q in panel if q[0].x > wide],
        [q[:1] + at(q[0].x, low) for q in rows], [at(q[0].x, high_) + q[1:] for q in rows])]
    under = [[Vector((x, brow(x, z) + d, z)) for z, d in ((foot(abs(x)), -.018), (foot(abs(x)) - .005, -.004), (2.449, -.002), (2.446, .012), (2.436, .017), (2.424, .015), (2.417, .004))] for x in xs]
    parts.append(sheet(under, IVORY, (0, -1, 0)))
    for s in SIDES:      # the ends of the lip
        end = [p * Vector((s, 1, 1)) for p in under[-1]]
        parts.append(sheet([end, [Vector((s * .930, p.y - .030, p.z)) for p in end]], IVORY, (-s, 0, 0)))
    # The ceiling of the peak, back to the screen.
    soffit = [[Vector((x * (1 + .10 * t), brow(x, 2.417) + .004 + (4.86 - brow(x, 2.417)) * t, 2.417 + .008 * t)) for t in (0, .5, 1)] for x in np.linspace(-.930, .930, 9)]
    parts.append(sheet(soffit, IVORY, (0, 0, 1)))
    for s, edge_ in ((-1, soffit[0]), (1, soffit[-1])):      # and its sides, up to the edge of the roof
        parts.append(sheet([[q, Vector((q.x, q.y, 2.470))] for q in edge_], IVORY, (-s, 0, 0)))
    # The blind.
    whole = face
    face = Skin(whole)
    bpy.data.objects.remove(whole)
    window = rounded(box_of(-.655, .655, 2.472, 2.724), .070, 5)
    parts.append(patch("blind", face, AHEAD, window, TRIM, .003, .12))
    parts.append(ribbon(face, AHEAD, inner(window, .012), .024, TIRE, .004, True, .12, .006, 9))
    spot = badges.Place((0, brow(0, 2.598) - .018 + .0045, 2.598), (0, 1, -.112))
    parts.append(line_number(spot.moved(-.420, 0, -.006), .155, .190))
    parts.append(badges.word(spot.moved(.130, .036, .0005), "Gare de l'Est", .062, PLATE, .500, z1=.0010))
    parts.append(badges.word(spot.moved(.130, -.054, .0005), "Etoile", .062, PLATE, .225, z1=.0010))
    x = -.768
    parts.append(badges.word(badges.Place((x, brow(x, 2.541) - .0175, 2.541), (-.055, 1, -.112)), FLEET, .076, TRIM, .166, z1=.0012))


def top_of(parts, skin):
    o, rows = roof(parts)
    peak(parts, skin, rows)
    # The gutter.
    path = [Vector((q.x, q.y)) for q in [r[0] for r in rows]]
    whole = path + [Vector((-q.x, q.y)) for q in path[-2::-1]]
    parts.append(wrap(whole, [(2.476, .003), (2.476, -.008), (2.468, -.012), (2.458, -.008), (2.456, .030)], IVORY))
    # The air outlet above the rear window: a lid that rises from the roof, open to the back.
    xs = np.linspace(-.60, .60, 7)
    crown = lambda x: 2.925 + .022 * (1 - (x / .60) ** 2)
    lid = [[Vector((x, y, z)) for y, z in ((-5.225, crown(x) - .012), (-5.235, crown(x)), (-5.200, crown(x) + .004), (-4.70, 2.905))] for x in xs]
    parts += [sheet(lid, IVORY, (0, 0, -1)), sheet([[Vector((x, -5.215, 2.74)), Vector((x, -5.205, crown(x)))] for x in xs], ENAMEL, (0, 1, 0))]
    parts += [sheet([[Vector((s * .60, -5.230, 2.74)), Vector((s * .60, -5.230, 2.940))], [Vector((s * .60, -4.70, 2.74)), Vector((s * .60, -4.70, 2.905))]], IVORY, (-s, 0, 0)) for s in SIDES]
    parts += [box((0, y, 2.938), (.62, .62, .040), IVORY, .015, 1) for y in (-1.40, 1.90)]


# --- Doors and flanks ------------------------------------------------------------------------

def post(skin, path, width, thick=.016, frame=SIDE_R):
    return strip(skin, frame, path, width, thick, TRIM, .5)


def doors(parts, skin):
    """Leaves that fold in pairs, with rubber along every edge."""
    down = .345
    for y, w in ((-1.776, .022), (-1.416, .042), (-1.050, .092), (-.934, .092), (-.605, .042), (-.216, .050)):
        parts.append(post(skin, [(y, 2.405), (y, .300)], w, .020 if w > .09 else .014))
    parts.append(post(skin, [(-.992, .820), (-.992, .300)], .250, .028))
    parts.append(post(skin, [(3.428, 2.385), (3.428, .985), (3.486, .800), (3.486, .310)], .106, .022))
    for y, w in ((3.804, .040), (4.114, .048), (4.226, .088), (4.566, .044), (4.880, .054)):
        parts.append(post(skin, [(y, 2.372), (y - .010, .330)], w, .020 if w > .05 else .014))
    parts += [post(skin, [(a, 2.415), (b, 2.415)], .022) for a, b in ((-1.787, -.192),)] + [post(skin, [(a, 2.388), (b, 2.378)], .018) for a, b in ((3.375, 4.140), (4.185, 4.905))]
    parts += [strip(skin, SIDE_R, [(a, .300), (b, .300)], .040, .020, RIM, .5) for a, b in ((3.470, 4.132), (4.178, 4.886))]
    parts.append(strip(skin, SIDE_R, [(-1.787, .282), (-.192, .282)], .034, .018, TRIM, .5))
    for y in (-1.416, -.605, 3.806, 4.566):
        for z in (2.060, 1.356):
            at, nor = SIDE_R.shoot(skin, (y, z))[:2]
            turn = math.atan2(nor.y, nor.x)
            parts += [box(at + nor * .016, (.012, .082, .088), ENAMEL, rot=(0, 0, turn)), box(at + nor * .024, (.016, .018, .094), ENAMEL, rot=(0, 0, turn))]
    for y in (-1.660, -1.110, -.870, -.262, 3.505, 4.055, 4.300, 4.842):
        at, nor = SIDE_R.shoot(skin, (y, 1.350))[:2]
        parts.append(turned([(0, .017), (.014, .015), (.018, 0)], 10, TRIM, at, nor))
    # Fold-back handles for getting in, and the button beside the front door.
    at, nor = SIDE_R.shoot(skin, (4.940, 1.175))[:2]
    cup = lambda r: [(r * .52 * math.cos(a), r * math.sin(a)) for a in np.linspace(0, math.tau, 20, False)]
    where = badges.Place(at, nor)
    parts += [badges.plate(where, [(x, y) for x, y in cup(.062)], ENAMEL, 0, .006), turned([(.004, .017), (.012, .015), (.018, 0)], 12, RED, at, nor)]


def board(skin, frame, a, b, low, high, texts):
    """A sign with the stops of the line, black on yellow, in clips under the windows. texts: (share of the length, height above the middle, size, words)."""
    side = 1 if frame is SIDE_R else -1
    y, z = (a + b) / 2, (low + high) / 2
    at = frame.shoot(skin, (y, z))[0]
    x = side * 1.262
    parts = [box((x, y, z), (.018, b - a, high - low), YELLOW, .002, 1)] + [box((x, e, z), (.026, .040, high - low + .012), TRIM) for e in (a, b)]
    on_it = badges.Place((x + side * .0092, y, z), (side, 0, 0))
    for share, up, size, words in texts:
        parts.append(badges.word(on_it.moved((share - .5) * (b - a), up), words, size, TRIM, None, z0=.0008, z1=.0008, fine=1))
    return parts


def frame_of(point, a, b, low, high, wide=.048):
    """The aluminium frame for a poster. point(u, v, d) puts it on the body."""
    bars_ = []
    for line in ([(a, low), (b, low)], [(b, low), (b, high)], [(b, high), (a, high)], [(a, high), (a, low)]):
        p, q = [Vector(point(*c, .010)) for c in line]
        t = (q - p).normalized()
        out = Vector(point(*line[0], .06)) - Vector(point(*line[0], .01))
        s = out.cross(t).normalized() * wide / 2
        n = out.normalized() * .014
        p, q = p - t * wide / 2, q + t * wide / 2
        vs = [p - s, p + s, p + s * .8 + n, p - s * .8 + n, q - s, q + s, q + s * .8 + n, q - s * .8 + n]
        bars_.append(solid(make("bar", vs, [(0, 1, 2, 3), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], RIM)))
    return bars_


def waist(parts):
    """The ribbed bright moulding around the body, between the doors and the frames."""
    half = outline(3.0)
    # Ribs of bright metal on black: (height, how far inside).
    prof = [(1.327, .010), (1.329, -.011), (1.340, -.012), (1.343, -.007), (1.347, -.014), (1.358, -.014), (1.362, -.007), (1.365, -.012), (1.376, -.011), (1.378, .010)]
    dark = {0: TRIM, 3: TRIM, 6: TRIM}

    def piece(y0, y1, side):
        line = [half[i] for i in range(len(half)) if y1 < half[i].y < y0]
        ends = []
        for y in (y0, y1):
            for p, q in zip(half, half[1:]):
                if min(p.y, q.y) <= y <= max(p.y, q.y) and abs(p.y - q.y) > 1e-6:
                    ends.append(p.lerp(q, (y - p.y) / (q.y - p.y)))
                    break
        line = [ends[0]] + line + ends[1:]
        return [Vector((side * p.x, p.y)) for p in line]
    front = [p for p in half if p.y > 4.915]
    parts.append(wrap([Vector((-p.x, p.y)) for p in front[::-1]] + front[1:], prof, RIM, bands=dark))
    for side, spans in ((1, ((3.372, -.180), (-1.795, -5.15))), (-1, ((4.915, -5.15),))):
        for a, b in spans:
            parts.append(wrap(piece(a, b, side), prof, RIM, bands=dark))
    tail = [p for p in half if p.y < -5.15]
    for side, stop in ((1, .625), (-1, .535)):
        line = [Vector((side * p.x, p.y)) for p in tail if p.x > stop]
        parts.append(wrap(line + [Vector((side * stop, -5.449))], prof, RIM, bands=dark))


def flanks(parts, skin):
    r, l = on(skin, SIDE_R), on(skin, SIDE_L)
    for k, a in enumerate(ARCHES):
        path = [(p[0], max(p[1], .268)) for p in a]
        parts += both([lip(skin, path, rise=.026, width=.030, inner=.03, material=TRIM, step=.09)])
    # Joints between the panels.
    low = lambda ys, frame: [seam(skin, frame, [(y, .268), (y, 1.320)], .007, n=0, step=.06) for y in ys]
    parts += low((-5.156, -4.367, 1.415), SIDE_R) + low((-5.156, -4.367, -1.400, .010, 1.415, 4.140, 4.905), SIDE_L)
    for f in (SIDE_R, SIDE_L):
        parts += [seam(skin, f, [(y, 1.115), (y, 1.320)], .007, n=0, step=.06) for y in (-2.790, 2.790)]
        parts.append(seam(skin, f, [(-5.156, 1.385), (-5.156, 2.420)], .007, n=0, step=.06))
    parts += [seam(skin, SIDE_L, [(y, 1.385), (y, 2.410)], .007, n=0, step=.06) for y in (4.140, 4.905)] + [seam(skin, SIDE_L, [(3.420, .812), (4.895, .812)], .010, n=0, step=.06)]
    # Bars of the sliding windows.
    for f, windows in ((SIDE_R, RIGHT), (SIDE_L, LEFT)):
        s = 1 if f is SIDE_R else -1
        for a, b, slides in windows:
            if slides:
                parts.append(tube([Vector((s * 1.246, y, 2.040)) for y in (a + .004, b - .004)], .013, RIM, 8))
    mid = SIDE_L.shoot(skin, (4.42, 1.95))[0]
    ends = [SIDE_L.shoot(skin, (4.400, z))[0] for z in (1.545, 2.350)]
    parts.append(tube([e + Vector((.012, 0, 0)) for e in ends], .013, RIM, 6))
    # Frames for posters between the axles, the tank's cap, the lamps on the sides.
    for p in (r, l):
        parts += frame_of(p, -.166, 1.776, .632, 1.345)
        parts += [quad_lens(lambda u, v, d, q=p: q(u, v, d + .010), box_of(a, a + .110, z, z + .050) if p is r else [(a + .110, z), (a, z), (a, z + .050), (a + .110, z + .050)], AMBER, .010, 0, 3, 4) for a, z in ((3.220, 1.086), (-3.550, 1.080))]
    for f in (SIDE_R, SIDE_L):
        for a, z in ((3.275, 1.111), (-3.495, 1.105)):
            parts.append(ribbon(skin, f, slot(a - .072, a + .072, z - .040, z + .040, .012, 2), .018, TRIM, .010, True, .3, .004, 9))
    at = SIDE_R.shoot(skin, (1.903, .734))[0]
    parts += [turned([(0, .092), (.008, .090), (.010, .078), (-.002, .072)], 24, RIM, at, (1, 0, 0)), turned([(.001, .074), (.002, 0)], 24, TRIM, at, (1, 0, 0))]
    parts.append(box((1.262, 3.090, 1.170), (.020, .330, .046), RIM, .008, 2))
    parts.append(box((1.255, 3.050, 1.455), (.010, .060, .036), TRIM, .004, 1))
    for f, y0, y1 in ((SIDE_R, -4.330, -3.420), (SIDE_R, 1.930, 2.170), (SIDE_R, -2.140, -1.800), (SIDE_L, -4.330, -3.420)):
        parts.append(strip(skin, f, [(y0, .612), (y1, .612)], .016, .012, RIM, .5))
    # Air for the driver.
    parts += [strip(skin, SIDE_L, [(3.760, z), (4.010, z)], .010, .008, TRIM, .3) for z in np.linspace(1.005, 1.125, 6)]
    # Where the line goes.
    way = [(.150, 0, .058, "Malesherbes"), (.375, 0, .058, "Ternes"), (.62, .020, .050, "Charles de Gaulle"), (.505, -.034, .050, "Etoile"), (.92, 0, .105, LINE)]
    parts += board(skin, SIDE_R, .008, 1.400, 1.386, 1.520, way) + board(skin, SIDE_R, 1.424, 2.812, 1.386, 1.520, way)
    parts += board(skin, SIDE_R, -3.410, -1.985, 1.384, 1.518, [(.07, 0, .105, LINE), (.265, .012, .056, "Gare de l'Est"), (.52, .012, .056, "Gare du Nord"), (.80, .022, .050, "Barbès"), (.835, -.034, .050, "Rochechouart")])
    parts += board(skin, SIDE_L, .008, 1.400, 1.386, 1.520, [(.07, 0, .105, LINE), (.32, .012, .056, "Gare de l'Est"), (.68, .012, .056, "Gare du Nord")]) + board(skin, SIDE_L, -1.404, -.012, 1.386, 1.520, way)
    parts += [box((s * .92, y, .245), (.30, .020, .24), TRIM, .004, 1) for s in SIDES for y in (-3.50, 2.10)]


# --- Face and tail ---------------------------------------------------------------------------

def grown_plan(points, d):
    """A path outside the plan by d."""
    out = []
    for i, p in enumerate(points):
        a, b = points[max(i - 1, 0)], points[min(i + 1, len(points) - 1)]
        t = (b - a).normalized()
        q = Vector((-t.y, t.x))
        if q.dot(p) < 0:
            q = -q
        out.append(p + q * d)
    return out


def bumper(front, level=None):
    """A pressed blade with three ribs, in the colour of the body."""
    pts = NOSE if front else TAIL_END[::-1]
    pts = [p for p in pts if p[0] < (.985 if front else 1.14)] + [(.985, 5.012) if front else (1.135, -5.268)]
    if level:
        pts = [pts[i] for i in (0, 3, 5, len(pts) - 1)]
    half = [Vector(p) for p in (smooth_line(pts, 2) if not level else pts)]
    path = [Vector((p.x, p.y)) for p in half[::-1]] + [Vector((-p.x, p.y)) for p in half[1:]]
    if level:
        prof = [(.584, -.004), (.578, -.042), (.400, -.048), (.386, -.004)]
    else:
        prof = [(.584, 0), (.587, -.026), (.570, -.046), (.554, -.040), (.547, -.025), (.518, -.024), (.508, -.038), (.488, -.038), (.478, -.024), (.442, -.026), (.432, -.043), (.415, -.051), (.396, -.042), (.384, 0)]
    return wrap(path, prof, PAINT)


def face(parts, skin):
    ahead = on(skin, AHEAD)
    # The bonnet with the maker's name, the grille with the sign of the Paris transport board.
    for x in (-.566, .566):
        parts.append(seam(skin, AHEAD, [(x, .600), (x, 1.322)], .009, n=0, step=.06))
    parts += both([seam(skin, AHEAD, [(.990, .600), (.990, 1.050), (.990, 1.322)], .009, n=0, step=.06)])
    for x, letter in zip((.360, .216, .072, -.052, -.176, -.338), "SAVIEM"):
        parts.append(badges.word(badges.spot(skin, AHEAD, (x, 1.160)), letter, .052, TRIM, None, z1=.010, bold=.05))
    for x in (-.425, .440):
        parts.append(box(ahead(x, 1.178, .018), (.044, .036, .132), TRIM, .008, 1))
    parts.append(box(ahead(0, 1.178, .014), (.070, .028, .020), TRIM, .005, 1))
    frame = [(-.027, -.004), (-.027, .010), (.024, .010), (.024, -.030)]
    parts.append(sweep(skin, AHEAD, box_of(-.532, .532, .612, .992), frame, RIM, True, .12))
    for z in np.linspace(.622, .972, 13):
        parts.append(tube([ahead(x, z, -.008) for x in (-.504, -.25, 0, .25, .504)], .0046, RIM, 4))
    for x in np.linspace(-.462, .462, 21):
        parts.append(tube([ahead(x, .592, -.003), ahead(x, 1.000, -.003)], .0042, RIM, 4))
    parts += roundel(badges.Place(ahead(-.012, .800, .006), (0, 1, 0)), .083)
    # Lamps in square hollows. Amber beacons on cream stalks.
    lamp = Vector((.742, 5.248, .777))
    right = round_lamp(lamp, .086, LAMP, CHROME, .024, 10, .012)
    right.append(turned([(-.075, .070), (-.055, .099), (-.012, .101)], 28, CHROME, lamp, (0, 1, 0)))
    foot = Vector(ahead(.792, 1.105, 0))
    look = Vector((.28, 1, 0)).normalized()
    right += [turned([(-.050, .046), (.012, .047), (.036, .042), (.046, .036)], 20, IVORY, foot, look),
              turned([(.044, .037), (.060, .034), (.076, .024), (.092, .017), (.098, 0)], 16, AMBER, foot, look)]
    right += [turned([(0, .013), (.012, .012), (.014, 0)], 10, CHROME, SIDE_R.shoot(skin, (4.952, .928))[0], SIDE_R.shoot(skin, (4.952, .928))[1])]
    parts += both(right)
    parts.append(bumper(True))
    parts += [box((0, 5.360, .330), (.180, .060, .075), PAINT, .010, 1), box((0, 5.386, .330), (.110, .020, .034), TRIM, .004, 1)]
    parts += number_plate(Vector((.075, 5.404, .490)), False, PLATE, TRIM, (.520, .110), label=PLATE_TEXT)
    # Two wipers with double arms, their blades parked upright beside each other.
    for foot, mid, tip, low in (((.432, 1.405), (.010, 1.950), (-.050, 2.170), (.088, 1.660)), ((-.432, 1.405), (-.296, 2.030), (-.352, 2.215), (-.215, 1.740))):
        hub = Vector(ahead(*foot, .012))
        parts += [box(hub, (.060, .050, .040), TRIM, .010, 1, rot=(.5, 0, 0))]
        for d in (0, .030):
            parts.append(tube([hub + Vector((d, .012, .010)), Vector(ahead(foot[0] * .7 + mid[0] * .3 + d, foot[1] * .7 + mid[1] * .3, .052)), Vector(ahead(foot[0] * .25 + mid[0] * .75 + d, foot[1] * .25 + mid[1] * .75, .040)), Vector(ahead(mid[0] + d * .4, mid[1], .026))], .0045, RIM, 5))
        line = [Vector(ahead(low[0] + (tip[0] - low[0]) * t, low[1] + (tip[1] - low[1]) * t, .013)) for t in np.linspace(0, 1, 8)]
        parts += [tube(line, .008, TRIM, 5), tube([line[1] + Vector((0, .006, 0)), line[4] + Vector((0, .024, 0)), line[6] + Vector((0, .006, 0))], .005, TRIM, 4)]


@badges.emblem
def roundel(place, r):
    """The sign of the Paris transport board: a ring, and the Seine that crosses it as a face in profile."""
    nose = [(-1.16, .42), (-1.10, .50), (-.86, .44), (-.62, .30), (-.36, .20), (-.12, .14), (-.02, .02), (.02, -.10), (.13, -.17), (.10, -.27), (.19, -.33), (.17, -.44), (.10, -.62), (.06, -.86), (.10, -1.10), (.18, -1.34)]
    return [badges.plate(place, [badges.circle(r, 40), badges.circle(r * .62, 32)[::-1]], JADE, 0, .006), badges.stroke(place, [(x * r, y * r) for x, y in nose], r * .17, BLUE, .004, .009)]


def tail(parts, skin):
    back = on(skin, ASTERN)
    parts += [seam(skin, ASTERN, [(x, .596), (x, 1.320)], .007, n=0, step=.06) for x in (-.848, .848)] + [seam(skin, ASTERN, [(x, 1.385), (x, 2.420)], .007, n=0, step=.06) for x in (-.848, .848)]
    parts += frame_of(back, -.488, .570, .628, 1.440)
    # Lamps: amber over two reds, in a bright frame.
    right = [ribbon(skin, ASTERN, rounded(box_of(.898, 1.012, .588, .886), .010, 2), .012, RIM, .016, True, .05, .004)]
    point = lambda u, v, d: back(u, v, d + .010)
    for a, b, m in ((.792, .878, AMBER), (.694, .782, TAIL), (.596, .684, TAIL)):
        right.append(quad_lens(point, box_of(.904, 1.006, a, b), m, .010, 6, 3))
    right += [ribbon(skin, ASTERN, [(.904, z), (1.006, z)], .012, RIM, .014, step=.03) for z in (.688, .787)]
    parts += both(right)
    parts.append(bumper(False))
    parts += number_plate(Vector((-.165, back(-.165, .708, .012).y, .708)), True, YELLOW, TRIM, (.520, .104), label=PLATE_TEXT)
    parts.append(badges.word(badges.spot(skin, ASTERN, (-.660, .742), True), FLEET, .095, PLATE, .250, z1=.0012))
    grip = [back(x, .975, d) for x, d in ((.610, .004), (.622, .034), (.770, .040), (.915, .034), (.927, .004))]
    parts.append(tube(grip, .011, RIM, 6))
    parts.append(box(back(.770, 1.205, .010), (.080, .016, .056), ENAMEL, .006, 2))
    parts.append(box((0, -5.30, .330), (1.20, .10, .10), TRIM, .010, 1))
    parts.append(tube([(-.75, -4.70, .270), (-.75, -5.36, .262), (-.75, -5.47, .250)], .038, RIM, 10))


def mirrors(parts):
    """Plates on bent rods, with their backs to the front."""
    for s in SIDES:
        at = Vector((s * 1.125, 5.050, 2.150))
        plate_ = rounded([(-.150, -.170), (.150, -.170), (.166, .170), (-.166, .170)], .045, 4)
        rows = []
        for k, y in ((.96, -.016), (1, -.010), (1, .008), (.94, .020), (.5, .030)):
            rows.append([Vector((at.x + p[0] * k, at.y + y, at.z + p[1] * k)) for p in plate_])
        n = len(plate_)
        o = make("mirror", [p for r in rows for p in r], [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(len(rows) - 1) for i in range(n)] + [[(len(rows) - 1) * n + i for i in range(n)], [i for i in range(n)][::-1]], ENAMEL)
        solid_normals(o)
        parts.append(o)
        parts.append(make("glass", [Vector((at.x + p[0] * .92, at.y - .0175, at.z + p[1] * .92)) for p in plate_], [list(range(n))], REFLECTOR))
        if parts[-1].data.polygons[0].normal.y > 0:
            parts[-1].data.flip_normals()
        parts.append(ribbon(Skin(o), AHEAD, inner([Vector((at.x + p[0], at.z + p[1])) for p in plate_], .004), .012, TRIM, .002, True, .3, .004))
        top = Vector((s * 1.020, 4.925, 2.335))
        parts += [tube(smooth_line([top, top + Vector((s * .010, .090, .030)), Vector((s * 1.100, 5.090, 2.372)), Vector((s * 1.130, 5.096, 2.300)), Vector((s * 1.128, 5.092, 2.080))], 3), .010, TRIM, 6),
                  box(top, (.050, .050, .070), TRIM, .010, 1), turned([(0, .046), (.012, .040), (.020, .020), (.022, 0)], 14, RIM, at + Vector((0, .026, .010)), (0, 1, 0))]


# --- Inside ----------------------------------------------------------------------------------

def bench(x, y, wide, way=1):
    """A seat shell on a foot, facing forwards (way = 1) or back."""
    z = FLOOR
    return [box((x, y, z + .420), (wide, .420, .060), RED, .020, 1), box((x, y - way * .215, z + .700), (wide, .055, .520), RED, .020, 1, rot=(way * .15, 0, 0)),
            box((x, y, z + .200), (.050, .300, .400), TRIM)]


def housing(y):
    """The tin over a wheel: a dark tunnel from outside, a hump between the seats from inside."""
    turns = np.linspace(-.18, math.pi + .18, 15)
    out = []
    for r, material, k in ((.602, TRIM, 1), (.630, CABIN, -1)):
        arc = [Vector((0, y + r * math.cos(a), RADIUS + r * math.sin(a))) for a in turns]
        inner_, outer = .625 if k > 0 else .595, 1.205
        tunnel = make("housing", [p + Vector((x, 0, 0)) for p in arc for x in (inner_, outer)], [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(len(arc) - 1)], material)
        middle = Vector((.9, y, RADIUS))
        if sum((middle - p.center).dot(p.normal) for p in tunnel.data.polygons) * k < 0:
            tunnel.data.flip_normals()
        finish(tunnel, 40)
        wall = make("housing", [p + Vector((inner_, 0, 0)) for p in arc], [list(range(len(arc)))], material)
        if wall.data.polygons[0].normal.x * k < 0:
            wall.data.flip_normals()
        out += [tunnel, wall]
    return out


def interior(parts):
    x, y, z = SEAT_AT
    parts += [box((-x, y, z - .032), (.480, .440, .120), SEAT, .045, 2), box((-x, y - .235, z + .260), (.460, .110, .560), SEAT, .045, 2, rot=(.16, 0, 0)), box((-x, y, (z + FLOOR) / 2 - .06), (.300, .300, z - FLOOR - .10), TRIM, .01, 1)]
    wheel = Matrix.Translation((-x, y + .420, z + .270)) @ Matrix.Rotation(.62, 4, "X")
    items = [tube([(.240 * math.cos(a), .240 * math.sin(a), 0) for a in np.linspace(0, math.tau, 24, False)], .015, TRIM, 5, True), turned([(-.40, .035), (-.03, .035), (.010, .050), (.020, 0)], 14, TRIM, (0, 0, 0), (0, 0, 1))]
    items += [box((.12 * math.cos(a), .12 * math.sin(a), 0), (.235, .030, .020), TRIM, .006, 1, rot=(0, 0, a)) for a in (math.pi / 2, math.pi * 7 / 6, math.pi * 11 / 6)]
    for o in items:
        o.data.transform(wheel)
    parts += items
    # Dashboard, the hump of the engine beside the driver, the wall behind the driver with its rail.
    parts += [box((-.04, 4.930, 1.180), (1.62, .300, .420), CABIN, .060, 2), box((-x, 4.850, 1.440), (.560, .200, .120), TRIM, .035, 1), box((-x, 4.746, 1.440), (.480, .008, .080), INK, .004, 1),
              box((.080, 4.480, .920), (.620, .900, .520), CABIN, .080, 2), box((-.690, 3.560, 1.250), (.960, .030, 1.180), ENAMEL, .008, 1), box((-.200, 3.700, 1.150), (.030, .300, .980), ENAMEL, .008, 1),
              box((.250, 3.950, 1.260), (.200, .260, .340), TRIM, .020, 2)]
    # Seats in pairs on the left, singly or in pairs on the right, a bench across the back.
    for s, wide, ys in ((-1, .840, (2.95, 2.16, 1.37, .58, -.21, -1.00, -1.79, -3.40, -4.16)), (1, .840, (2.62, 1.84, 1.06, .28, -2.40, -3.40, -4.16))):
        for v in ys:
            parts += bench(s * (1.170 - wide / 2), v, wide)
    parts += bench(0, -4.980, 2.10)
    for s, ys in ((-1, (2.70, 1.10, -.48, -2.06, -3.70)), (1, (2.30, .80, -.02, -2.10, -3.70))):
        parts += [tube([(s * .345, v, FLOOR), (s * .345, v, 2.375)], .016, RIM, 6) for v in ys]
    parts += [tube([(s * .345, 3.30, 2.200), (s * .345, -4.60, 2.200)], .015, RIM, 6) for s in SIDES]
    parts += [w for sg in SIDES for w in both(housing(sg * AXLE))]
    # Its two rows of lamps.
    parts += [box((s * .60, v, 2.368), (.10, 1.10, .022), PLATE) for s in SIDES for v in (2.6, .9, -.8, -2.5, -4.1)]


def wheel():
    """A steel disc with ten nuts around a tall hub, in a truck's tyre."""
    t = .138
    tire = [(.108, .302), (.124, .318), (t, .350), (t + .004, .390), (.132, .436), (.116, .462), (.094, .480), (.062, RADIUS), (.058, .478), (.048, .478), (.044, RADIUS), (.012, RADIUS), (.008, .478)]
    side = [(x, r, TIRE if i else None) for i, (x, r) in enumerate(tire)]
    side += [(-x, r, TIRE) for x, r in tire[::-1]]
    parts = [spin(side, 24),
             spin([(.146, 0, None), (.146, .052, RIM), (.138, .064, RIM), (.110, .068, RIM), (.104, .106, RIM), (.070, .112, RIM), (.066, .194, RIM), (.050, .222, RIM), (.030, .252, RIM), (.056, .276, RIM), (.104, .284, RIM), (.118, .292, RIM), (.116, .304, RIM), (.104, .306, RIM), (-.108, .300, TRIM), (-.108, 0, TRIM)], 24)]
    for i in range(10):
        _, y, z = polar(0, .166, i * math.tau / 10)
        parts.append(spin([(.094, 0, None), (.094, .013, RIM), (.066, .015, RIM)], 6, (y, z)))
        _, y, z = polar(0, .236, (i + .5) * math.tau / 10)
        if i % 2 == 0:
            parts.append(spin([(.0425, 0, None), (.0425, .016, TIRE)], 7, (y, z)))
    for o in parts:
        finish(o, 34)
    return join("wheel", parts)


# --- For traffic in the distance -------------------------------------------------------------

def traffic(level):
    far = level == "far"
    hull = body(level)
    step = 4 if far else 10
    tools = []
    for a in ARCHES:
        line = [(a[0][0], .05)] + list(a[1:-1:step]) + [(a[-1][0], .05)]
        tools += [prism(line, "x", s * .70, s * 1.40, TRIM) for s in SIDES]
    cut(hull, tools)
    parts = [hull]
    o, rows = roof(parts, level)
    parts += [decal(o, f, BLOCK, PAINT, .008) for f in (SIDE_R, SIDE_L)]
    k = 2 if far else 1
    flat = lambda a, b, lo, hi, f: decal(hull, f, slot(a, b, lo, hi, .10, k) if far else box_of(a, b, lo, hi), GLASS, .008)
    if far:
        parts += [flat(a + .02, b - .02, LOW + .02, HIGH - .02, SIDE_R) for a, b, _ in RIGHT] + [flat(a + .02, b - .02, LOW + .02, HIGH - .02, SIDE_L) for a, b, _ in LEFT] + [flat(*CAB, 1.53, 2.37, SIDE_L)]
        parts += [decal(hull, SIDE_R, tall(a, b, 1.55, 2.37)[::3], GLASS, .008) for a, b in LEAVES_MID + LEAVES_FRONT] + [decal(hull, SIDE_R, tall(a, b, .44, 1.23)[::3], GLASS, .008) for a, b in LEAVES_LOW]
        posts = [(-1.050, .092), (-.934, .092), (3.445, .106), (4.114, .048), (4.226, .088), (4.880, .054), (-1.776, .022), (-.216, .050)]
    else:
        parts += [flat(-5.12, -2.02, LOW + .02, HIGH - .02, SIDE_R), flat(.05, 3.30, LOW + .02, HIGH - .02, SIDE_R), flat(-5.12, 4.08, LOW + .02, HIGH - .02, SIDE_L), flat(*CAB, 1.53, 2.37, SIDE_L)]
        parts += [decal(hull, SIDE_R, box_of(a, b, 1.56, 2.36), GLASS, .008) for a, b in ((-1.68, -1.12), (-.86, -.30), (3.52, 4.06), (4.31, 4.83))]
        posts = [(-.992, .20), (3.445, .106), (4.170, .16)]
    parts += [decal(hull, SIDE_R, box_of(y - w / 2, y + w / 2, .30, 2.38), TRIM, .012) for y, w in posts]
    screen = [(-.80, 1.46), (.80, 1.46), (.84, 1.80), (.92, 2.14), (.86, 2.33), (-.86, 2.33), (-.92, 2.14), (-.84, 1.80)]
    parts += [decal(hull, AHEAD, screen, GLASS, .008), decal(hull, ASTERN, box_of(-.80, .80, 1.55, 2.38), GLASS, .008)]
    def u(x, y):
        return (Vector((x, y, 0)) - CORNER_F.o).dot(CORNER_F.u)
    a, b = u(.875, 5.225), u(1.015, 4.930)
    parts += both([decal(hull, CORNER_F, [(b, 1.48), (a, 1.48), (a, 1.85), (b + .06, 2.27), (b, 2.27)], GLASS, .008), decal(hull, CORNER_B, box_of(-.21, .21, 1.53, 2.39), GLASS, .008)])
    # The peak: its face, the blind, its ceiling.
    rim = rows[0]
    side = rim + [Vector((-q.x, q.y, q.z)) for q in rim[-2::-1]]
    n = len(side)
    parts.append(make("face", side, [list(range(n))], IVORY))
    if parts[-1].data.polygons[0].normal.y < 0:
        parts[-1].data.flip_normals()
    parts.append(make("soffit", [(-.925, 5.232, 2.412), (.925, 5.232, 2.412), (1.03, 4.86, 2.416), (-1.03, 4.86, 2.416)], [(0, 1, 2, 3)], IVORY))
    if parts[-1].data.polygons[0].normal.z > 0:
        parts[-1].data.flip_normals()
    parts.append(box((-.014, 5.236, 2.617), (1.26, .012, .270), TRIM))
    parts.append(box((.40, 5.244, 2.617), (.19, .004, .16), PLATE))
    if far:
        parts.append(box((-.13, 5.244, 2.617), (.50, .004, .11), PLATE))
    # Grille, lamps, bumpers, frames, signs.
    parts.append(decal(hull, AHEAD, box_of(-.505, .505, .60, 1.0), TRIM, .008))
    if far:
        parts += [decal(hull, AHEAD, box_of(-.50, .50, z - .006, z + .006), RIM, .012) for z in np.linspace(.66, .94, 5)]
    ring = [(.742 + .098 * math.cos(a), .777 + .098 * math.sin(a)) for a in np.linspace(0, math.tau, 10 if far else 6, False)]
    right = [turned([(0, .098), (.002, .094), (.003, 0)], 10 if far else 6, LAMP, (.742, 5.262, .777), (0, 1, 0)), turned([(-.03, .098), (0, .098)], 10 if far else 6, RIM, (.742, 5.262, .777), (0, 1, 0))]
    right.append(box((.800, 5.245, 1.105), (.074, .10, .074), AMBER))
    right += [decal(hull, ASTERN, box_of(.898, 1.012, a, b), m, .010) for a, b, m in ((.790, .884, AMBER), (.590, .790, TAIL))]
    parts += both(right) + [bumper(True, level), bumper(False, level)]
    for y0, y1, s in ((.008, 2.812, 1), (-3.410, -1.985, 1), (-1.404, 1.400, -1)):
        parts.append(box((s * 1.262, (y0 + y1) / 2, 1.452), (.018, y1 - y0, .134), YELLOW))
    for z in ((1.352,),):
        for f, spans in ((SIDE_R, ((-5.10, -1.80), (-.18, 3.36))), (SIDE_L, ((-5.10, 4.88),))):
            parts += [decal(hull, f, box_of(a, b, 1.329, 1.377), RIM, .008) for a, b in spans]
        parts += [decal(hull, AHEAD, box_of(-1.0, 1.0, 1.329, 1.377), RIM, .008), decal(hull, ASTERN, box_of(-1.15, 1.15, 1.329, 1.377), RIM, .008)]
    parts += [box((s * 1.125, 5.050, 2.150), (.320, .036, .340), ENAMEL) for s in SIDES]
    parts += [box((-.165, -5.468, .708), (.520, .012, .104), YELLOW), box((.075, 5.404, .490), (.520, .012, .110), PLATE)]
    if far:
        parts.append(box((0, -4.62, 2.935), (1.16, .80, .11), IVORY))
    return [p for p in parts if p]


def build():
    parts, panes = [], []
    skin = shell(parts, panes)
    top_of(parts, skin)
    waist(parts)
    doors(parts, skin)
    flanks(parts, skin)
    face(parts, skin)
    tail(parts, skin)
    mirrors(parts)
    interior(parts)
    return done(parts, panes, wheel())


def bright(p):
    """Small things on the large cream panels (stalks, window bars, frames, hatches) must not blacken them."""
    if p.y > (5.05 if abs(p.x) > .60 else 5.20) and 1.0 < p.z < 1.32 or p.z > 2.70:
        return .80
    return .80 if 1.37 < p.z < 2.43 and p.y < 4.80 and (abs(p.x) > 1.205 or p.y < -5.32) else 0


if __name__ == "__main__":
    run(Spec("sc10", AXLE, RADIUS, .276, TRACK, .304, lambda p: True, lift=.016, far_only=traffic, disc=RIM, far_glass=False, bright=bright), build)
