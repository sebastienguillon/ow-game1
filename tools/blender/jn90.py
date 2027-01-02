"""French fire engine of the early 1980s on a 9-tonne chassis: a crew cab with a black grille, a coachbuilt body with three lockers a side, the pump
in the tail and ladders on a red rack. As the brigade of Paris had it: plain red, blue lamps, a white bumper. Run as in carkit.py.

Traced from six photos of one truck solved together (tools of the kind described in CLAUDE.md; 2 pixels off on average), its Paris dress from two more.
What makes the shape: a cab whose sides lean in above a crease, a nose whose corners are cut off at a slant, doors that lie deeper than the nose in
front of them, wheels that bulge in front and are hollow behind. The truck leans forward by LEAN: all numbers here are those of the level truck,
and `level` turns what was measured beside it.
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import badges
from family import *
from sg2 import capped, closed_grid, lever

AXLE, RADIUS, TRACKS = 1.370, .400, (.848, .990)
LEAN = .019
SEAT_AT = (.560, 1.500, 1.330)
FLOOR = .895
PLATE_TEXT = "FPTL 92"
ALU = STEEL


def level(points):
    """Points measured in the side view (y, z) of the truck on its wheels, turned level."""
    return [(p[0] - LEAN * p[1], p[1] + LEAN * p[0], *p[2:]) for p in points]


def put(x, y, z):
    """A point measured on the truck as it stands on its wheels, turned level."""
    return Vector((x, y - LEAN * z, z + LEAN * y))


def tilted(objs):
    m = Matrix.Rotation(-math.atan(LEAN), 4, "X")
    for o in objs:
        if o:
            o.data.transform(m)
    return objs


# --- The cab's skin ----------------------------------------------------------------------------
HALF = Curve((.84, .985), (.90, .998), (1.02, 1.002), (1.22, 1.004), (1.42, 1.010), (1.52, 1.0135), (1.58, 1.015), (1.60, 1.013), (1.67, 1.004), (1.722, .985), (1.76, .980), (2.26, .954), (2.34, .949), (2.50, .94))
GAP = Curve((.86, 2.365), (1.50, 2.354), (1.745, 2.340), (1.945, 2.312), (2.145, 2.268), (2.34, 2.225))          # where the front door ends and the nose begins
SLANT = Curve((.84, 2.435), (1.50, 2.428), (1.72, 2.400), (1.95, 2.365), (2.15, 2.322), (2.30, 2.282), (2.45, 2.245))  # and where the side ends
CORNER = Curve((.84, .930), (1.55, .930), (1.64, .946), (1.72, .940), (1.95, .925), (2.15, .908), (2.30, .892), (2.45, .870))   # half width of the face
NOSE = Curve((.842, 2.535), (.862, 2.562), (.90, 2.574), (.95, 2.580), (1.29, 2.592), (1.35, 2.593), (1.52, 2.590), (1.55, 2.584), (1.585, 2.567), (1.64, 2.538), (2.02, 2.4563), (2.40, 2.3746), (2.44, 2.362), (2.46, 2.350))
BOW = Curve((.84, .045), (1.54, .045), (1.64, .075), (2.5, .072))
STEP = .034                 # how much the nose stands out beside the doors
GUTTER = 2.340
WEST = [(1.468, 2.315), (.358, 1.213), (.045, .285)]     # the pressed band on the doors and behind them: from, to
BAND = (1.355, 1.515)
COLS = (6, 8)


def nose(x, z):
    return NOSE(z) - BOW(z) * (x / .93) ** 2


def flank(y, z):
    t = max(y - 1.35, 0)
    return HALF(z) - .026 * t - .014 * t * t + (STEP if y > GAP(z) else 0)


def stern(z):
    return -.020 - LEAN * z


def section(z):
    """The outline at the height z, from the middle of the nose along the right side to the middle of the back."""
    xa, ys = CORNER(z), SLANT(z)
    p1, p2 = Vector((xa, nose(xa, z))), Vector((flank(ys, z), ys))
    before = Vector((xa - .06, nose(xa - .06, z)))
    out = [(x, nose(x, z)) for x in np.linspace(0, xa - .035, COLS[0], False)]
    out += [tuple(p) for p in bend(before, p1, p2, .026, 4)] + [tuple(p) for p in bend(p1, p2, (flank(ys - .06, z), ys - .06), .020, 4)]
    g = GAP(z)
    ys_ = [g + .004, g - .004, g - .034, g - .044, 1.95, 1.476, 1.464, 1.34, 1.217, 1.207, .364, .352, .291, .279, .165, .051, .039]
    out += [(flank(y, z), y) for y in ys_]
    r, w = .045, flank(-.02, z)
    out += [tuple(p) for p in bend((w, .02), (w, stern(z)), (w - .1, stern(z)), r, 5)]
    return out + [(k * (w - r), stern(z)) for k in (.95, .70, .40, .10, 0)]


N = len(section(1.2))
SIDE_A = sum(COLS)
SIDE_B = SIDE_A + 17


def brow(x):
    """Height of the nose's upper edge, which the roof takes over: it comes down at the corners."""
    return 2.432 - .088 * smooth(.76, .94, abs(x)) ** 1.4


def top_of(c, x):
    return brow(x) if c <= SIDE_A - 3 else brow(x) - .004 if c < SIDE_A else GUTTER


def dent(c, x, y, z):
    """The pressed band around the cab lies 7 mm deep."""
    k = smooth(BAND[0] - .008, BAND[0] + .008, z) * (1 - smooth(BAND[1] - .008, BAND[1] + .008, z))
    if not k:
        return 0
    if c < COLS[0]:
        return .007 * k
    return .007 * k if SIDE_A < c < SIDE_B and any(a < y < b - (.001 if b < 2 else 0) and (b < 2 or y < GAP(z) - .038) for a, b in WEST) else 0


LAMP_AT = (.671, .889, .950, 1.074)     # the headlamps: from, to, foot and head
ROWS = (.93, 1.15, 1.346, 1.355, 1.364, 1.506, 1.515, 1.524, 1.552, 1.580, 1.605, 1.672, 1.722, 1.76, 1.95, 2.13, 2.30)


def foot_of(c):
    return .862 if c < COLS[0] else .862 + .022 * (c - COLS[0] + 1) / 8 if c < SIDE_A else .876 if c < SIDE_A + 7 else .866


def skin_point(c, z):
    x, y = section(z)[c]
    d = dent(c, x, y, z)
    return Vector((max(x - (d if c >= SIDE_A else 0), 0), y - (d if c < SIDE_A else 0), z))


def cab_hull(level_=None):
    cs = list(range(N)) if not level_ else [0, 4, SIDE_A - 7, SIDE_A - 2, SIDE_A, SIDE_A + 1, SIDE_A + 4, SIDE_A + 8, SIDE_A + 13, SIDE_B + 1, SIDE_B + 3, N - 1] if level_ == "far" else [0, SIDE_A - 7, SIDE_A - 2, SIDE_A + 1, SIDE_A + 5, SIDE_B + 2, N - 1]
    zs = ROWS if not level_ else (.93, 1.55, 1.70, 2.20) if level_ == "far" else (1.55, 1.70)
    grid = [[skin_point(c, foot_of(c)) for c in cs]] + [[skin_point(c, z) for c in cs] for z in zs]
    last = []
    for c in cs:
        x = section(2.42 if c < SIDE_A - 2 else GUTTER)[c][0]
        z = top_of(c, x)
        last.append(skin_point(c, z))
    return closed_grid(grid + [last])


# --- Openings of the cab ------------------------------------------------------------------------
GLASS_F = rounded(level([(1.561, 1.716, .055), (2.304, 1.702, .055), (2.288, 2.216, .055), (1.603, 2.232, .060)]), .06, 4)
GLASS_R = rounded(level([(.439, 1.746, .055), (1.180, 1.732, .055), (1.164, 2.243, .070), (.469, 2.255, .055)]), .06, 4)
GLASS_Q = rounded(level([(.114, 1.748, .075), (.306, 1.744, .055), (.351, 2.258, .055), (.158, 2.262, .080)]), .06, 4)
SCREEN = rounded(mirror_x([(0, 1.646, .3), (.45, 1.644, .3), (.912, 1.640, .130), (.850, 2.366, .100), (.45, 2.399, .3), (0, 2.406, .3)]), .1, 9)
BACK = rounded(box_of(.125, .800, 1.800, 2.130), .06, 4)
MASK = rounded(mirror_x([(0, .913, .3), (.80, .916, .3), (.962, .930, .105), (.962, 1.291, .012), (0, 1.294, .3)]), .1, 7)
DOOR_F = level([(1.440, 1.128, .012), (1.50, 1.120, .02), (1.60, 1.100, .02), (1.70, 1.066, .02), (1.80, 1.006, .02), (1.88, .930, .02), (1.945, .842, .02), (2.376, .842, .010), (2.383, 1.10, .02), (2.383, 1.50, .02), (2.372, 1.70, .02), (2.348, 1.90, .02),
                (2.308, 2.10, .03), (2.252, 2.305, .055), (1.90, 2.310, .02), (1.555, 2.317, .040), (1.512, 2.00, .02), (1.471, 1.70, .02), (1.446, 1.50, .02), (1.446, 1.20, .02)])
DOOR_R = level([(.318, .857, .010), (.730, .860, .06), (.800, .905, .02), (.920, 1.015, .02), (1.055, 1.120, .03), (1.275, 1.124, .012), (1.281, 1.55, .03), (1.294, 1.70, .02), (1.274, 2.00, .02), (1.226, 2.312, .040), (.424, 2.326, .045), (.372, 2.10, .02),
                (.350, 1.90, .02), (.322, 1.60, .02), (.318, 1.40, .02)])
# The front arch as seen from the side: outer edge of the red flare, its opening (up to where the flare is cut off) and the thinner flare behind it.
FLARE_O = level([(1.930, .530), (1.930, .640), (1.922, .735), (1.885, .833), (1.826, .921), (1.747, .990), (1.658, 1.054), (1.560, 1.093), (1.460, 1.108), (1.25, 1.112), (1.070, 1.112)])
FLARE_I = level([(1.872, .530), (1.868, .600), (1.852, .670), (1.820, .752), (1.757, .842), (1.678, .911), (1.580, .970), (1.480, 1.010), (1.383, 1.0246), (1.24, 1.0246), (1.120, 1.0246)])
REAR_O = level([(1.120, 1.030), (1.030, 1.015), (.950, .950), (.880, .868), (.822, .770), (.782, .670), (.757, .560), (.744, .490)])
REAR_I = level([(1.120, 1.000), (1.000, .955), (.930, .885), (.882, .800), (.845, .700), (.820, .600), (.808, .530), (.803, .490)])
ARCH_F = level([(1.890, .52), (1.880, .69), (1.79, .87), (1.68, .965), (1.57, 1.025), (1.46, 1.050), (1.10, 1.050), (1.01, .990), (.93, .915), (.86, .82), (.80, .68), (.770, .49)])


def room():
    """The space inside the cab. Beside the front wheels the floor is narrow, up to the top of the arches."""
    rows = []
    for z in (FLOOR, 1.084, 1.090, 1.35, 1.60, 1.70, 1.76, 1.95, 2.13, 2.315):
        w = lambda y: flank(y, z) - .045 - (STEP if y > GAP(z) else 0)
        ahead = .100 if z < 1.62 else .060
        xa, ys = CORNER(z) - .070, SLANT(z) - .115
        pts = [(0, nose(0, z) - ahead), (.45, nose(.45, z) - ahead), (xa, nose(xa, z) - ahead), (w(ys), ys)]
        pts += [(min(w(y), .54 if z < 1.087 and .72 < y < 1.98 else 9), y) for y in (1.985, 1.970, 1.36, .730, .715, .10)]
        a = stern(z) + .045
        pts += [(w(.03) - .01, a + .035), (w(.03) - .045, a), (.40, a), (0, a)]
        rows.append([Vector((x, y, z)) for x, y in pts])
    return closed_grid(rows, CABIN)


def grown(outline, d):
    return [Vector(p) for p in badges.grown([tuple(p) for p in outline], d)]


def window(skin, frame, outline, parts, floor=.012, seal=.024):
    """Glass and rubber in a hollow of the pressing that is `floor` deep."""
    parts.append(ribbon(skin, frame, outline, seal, TIRE, .0022 - floor, True, .11, .0035))
    return patch("pane", skin, frame, grown(outline, .004), GLASS, -floor - .007, .14)


def slope():
    """The surface the windscreen lies in, carried on beyond its edges."""
    o = sheet([[Vector((x, nose(x, z), z)) for z in np.linspace(1.56, 2.46, 13)] for x in np.linspace(-1.0, 1.0, 25)], TIRE, (0, -1, 0))
    skin = Skin(o)
    bpy.data.objects.remove(o)
    return skin


def cab(parts, panes):
    hull = cab_hull()
    skin = Skin(hull)
    blacken(hull, lambda c, n, z: n.z < -.6)
    front = slope()
    cuts = [pocket(front, FROM_FRONT, SCREEN, .085, TRIM, .09)]
    cuts += both([pocket(skin, SIDE_R, grown(g, .030), .012, PAINT, .15, draft=.014, lift=.002) for g in (GLASS_F, GLASS_R)] + [pocket(skin, SIDE_R, grown(GLASS_Q, .016), .008, PAINT, .15, draft=.007, lift=.002)])
    for g in (GLASS_F, GLASS_R, GLASS_Q):
        cuts += hole([tuple(p) for p in g])
    cuts += both([pocket(skin, FROM_BACK, BACK, .085, TRIM, .20)])
    cuts += [pocket(skin, FROM_FRONT, MASK, .034, TIRE, .08)] + both([pocket(skin, FROM_FRONT, rounded(box_of(LAMP_AT[0] - .024, LAMP_AT[1] + .024, LAMP_AT[2] - .022, LAMP_AT[3] + .022), .034, 5), .078, TIRE, .10)]) + [room()] + tub([tuple(p) for p in ARCH_F], .56)
    carve(hull, cuts)
    lined = sum(f.area for f in hull.data.polygons if hull.data.materials[f.material_index].name == mat(CABIN).name)
    print("LINED", round(lined, 1))
    if lined < 9:
        raise RuntimeError(f"The cut for the room has lost its walls: {lined:.1f} m2 are left.")
    parts.append(hull)
    g, seal = glaze(front, FROM_FRONT, SCREEN, .030, None, .12, crown=.006, rubber=TIRE)
    panes.append(g)
    parts += seal
    right = []
    clear = [window(skin, SIDE_R, GLASS_F, right), window(skin, SIDE_R, GLASS_R, right), window(skin, SIDE_R, GLASS_Q, right, .008, .026), window(skin, FROM_BACK, BACK, right, 0)]
    panes += both(clear)
    parts += both(right)
    return skin


# --- The roof ----------------------------------------------------------------------------------
RIBS = (.16, .40, .62)
ROUND = Curve((0, 0), (.02, .42), (.06, .62), (.14, .78), (.30, .91), (.55, .98), (1, 1))


def roof_at(u, y, level_=None):
    """A point of the roof: u from -1 to 1 across it."""
    zs = GUTTER + .004
    side = flank(min(y, 2.21), 2.34) + .016
    x = u * side
    back, front = stern(2.34) - .012, nose(x, 2.432) + .001 if abs(x) < .87 else nose(.87, 2.432) - .45 * (abs(x) - .87)
    crown = 2.478 - .020 * smooth(1.2, 2.3, y) - .070 * (abs(x) / .90) ** 2.3
    edge = ROUND(min((side - abs(x)) / .105, 1)) * ROUND(min(max(y - back, 0) / .10, 1))
    z = zs + (crown - zs) * edge
    t = min(max(front - y, 0) / .15, 1)
    if t < 1:
        low = min(brow(x), z)
        z = low + (z - low) * ROUND(t)
    if not level_ and .12 < y < 2.12:
        for r in RIBS:
            z -= .006 * max(1 - abs(abs(x) - r) / .012, 0) * smooth(.12, .20, y) * (1 - smooth(2.04, 2.12, y))
    return Vector((x, y, z))


def roof(parts, level_=None):
    if level_:
        half = (0, .55, .88, .985, 1) if level_ == "far" else (0, .80, 1)
        ts = (0, .03, .10, .60, .90, .97, 1) if level_ == "far" else (0, .06, .92, 1)
    else:
        w = .965
        half = [0] + [r / w + d for r in RIBS for d in (-.0125, 0, .0125)] + [.78, .87, .92, .955, .978, .992, .998, 1]
        ts = [0, .001, .004, .010, .022, .045, .09, .40, .75, .87, .92, .945, .966, .982, .993, 1]
    us = [-a for a in half[:0:-1]] + list(half)
    back = stern(2.34) - .012
    rows = []
    for t in ts:
        row = []
        for u in us:
            x = u * (flank(2.21, 2.34) + .016)
            front = nose(x, 2.432) + .001 if abs(x) < .87 else nose(.87, 2.432) - .45 * (abs(x) - .87)
            row.append(roof_at(u, back + (front - back) * t, level_))
        rows.append(row)
    top = sheet(rows, PAINT, (0, 0, -1), "roof")
    finish(top, 32)
    parts.append(top)
    if level_:
        return
    # The edge folds back under itself above the doors and at the rear, and shades the dark gutter.
    border = [r[-1] for r in rows if r[-1].y < 2.24][::-1] + rows[0][-2:0:-1] + [r[0] for r in rows if r[0].y < 2.24]
    mid = Vector((0, 1.1, 2.3))

    def inward(p, d):
        v = Vector((p.x, (p.y - .5) * (1 if p.y < .02 else 0), 0)).normalized()
        return Vector((p.x - v.x * d, p.y - v.y * d, p.z))
    low = [p + Vector((0, 0, -.012)) for p in border]
    inner = [inward(p, .022) for p in low]
    for a, b, m, look in ((border, low, PAINT, None), (low, inner, TIRE, (0, 0, 1))):
        o = sheet([a, b], m, look or (0, 0, 1))
        if look is None and sum(f.normal.dot(Vector((f.center.x, (f.center.y - 1.1) * .3, 0))) * f.area for f in o.data.polygons) < 0:
            o.data.flip_normals()
        parts.append(o)
    # The weld between roof and pillar.
    parts += both([ribbon(Skin(top), SIDE_R, [(2.262, 2.352), (2.262, 2.37)], .003, TRIM, .0006)])


# --- Laying things on the cab --------------------------------------------------------------------
def flush(skin, frame, line, width, material=TRIM, lift=.0015, closed=False, r=.02, step=.09):
    """A thin dark joint. A corner may carry its own radius."""
    if closed:
        line = rounded(line, r, 4)
    return ribbon(skin, frame, line, width, material, lift, closed, step=step, gap=max(step * 1.5, .2))


BENDS = (1.495, 1.515, 1.552, 1.580, 1.605, 1.640, 1.672, 1.697, 1.722, 1.760)


def bent(line):
    """With a point wherever it crosses a bend of the doors below their windows, or the joint sinks into the bulge there."""
    out = []
    for a, b in zip(line, line[1:] + line[:1]):
        out.append(a)
        cuts = sorted((z - a[1]) / (b[1] - a[1]) for z in BENDS if min(a[1], b[1]) + .004 < z < max(a[1], b[1]) - .004)
        out += [(a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t) for t in cuts]
    return out


def doors(parts, skin):
    right = [ribbon(skin, SIDE_R, bent([tuple(p) for p in rounded(line, .02, 4)]), .0085, TIRE, .0022, True, step=.10) for line in (DOOR_F, DOOR_R)]
    for y, z in ((1.590, 1.438), (.470, 1.458)):
        (y, z), = level([(y, z)])
        at, nor = SIDE_R.shoot(skin, (y, z))[:2]
        grip = [(-.095, .010, .010, .016), (-.090, .024, .018, .018), (-.05, .026, .018, .021), (.05, .026, .018, .021), (.085, .024, .018, .017), (.094, .012, .010, .010)]
        right += [lever([(at + Vector((h, d, 0)), w, t) for d, w, t, h in grip], Vector((0, 0, 1)), Vector((1, 0, 0)), TIRE), patch("cup", skin, SIDE_R, rounded(box_of(y - .072, y + .070, z - .004, z + .034), .012, 3), TRIM, .0015, .05),
                  turned([(-.002, .0110), (.007, .0105), (.010, .006), (.010, 0)], 12, CHROME, SIDE_R.shoot(skin, (y - .112, z + .004))[0], (1, 0, 0)), box(at + Vector((.004, -.112, .004)), (.012, .030, .034), PAINT, .004, 1)]
    # The oval marker lamp on the pillar between the doors, and the badge.
    (y, z), = level([(1.355, 1.215)])
    at = SIDE_R.shoot(skin, (y, z))[0]
    ring_ = [Vector((at.x, at.y + .026 * math.cos(a), at.z + .047 * math.sin(a))) for a in np.linspace(0, math.tau, 18, False)]
    grow = lambda k, h: [at + (p - at) * k + Vector((h, 0, 0)) for p in ring_ + ring_[:1]]
    right += [sheet([grow(1.0, -.002), grow(1.0, .010), grow(.82, .013)], TIRE, (-1, 0, 0)), sheet([grow(.84, .012), grow(.78, .022), grow(.50, .028), grow(.01, .029)], PRESSED, (-1, 0, 0))]
    parts += both(right)
    for s in SIDES:
        side = SIDE_R if s > 0 else SIDE_R.mirrored()
        (y, z), = level([(2.212, 1.430)])
        place = badges.spot(skin, side, (y, z), out=(s, 0, 0), lift=.004)
        parts += name_plate(place)
        (y, z), = level([(1.925, 1.215)])
        parts += arms(badges.spot(skin, side, (y, z), out=(s, 0, 0), lift=.0015), .235)


# Plates are seen from afar, their lettering of 3 cm only from close by.
sign, small = badges.marked(1)(badges.plate), badges.marked(2)(badges.word)


def name_plate(place, w=.250, h=.0620):
    """JN 90 in slanted letters with a dark outline, on a pale plate."""
    return [sign(place, badges.slab_of(w, h, .004), RIM, -.003, .0025), small(place, "JN 90", .0420, TRIM, .182, .0024, .0032, .055, slant=.25), small(place, "JN 90", .0350, SLATE, .172, .0030, .0040, .0, slant=.25)]


@badges.marked(1)
def arms(place, h):
    """The brigade's arms on the front doors, simplified: a brass helmet over the shield of Paris with its silver ship."""
    k = h
    at = lambda pts, y=0.0: [(x * k, (z + y) * k) for x, z in pts]
    shield = [(0, -.50), (.13, -.40), (.205, -.24), (.215, -.02), (.215, .12), (-.215, .12), (-.215, -.02), (-.205, -.24), (-.13, -.40)]
    shell_ = [(-.150, .165), (.165, .165), (.150, .270), (.095, .355), (.015, .390), (-.070, .370), (-.130, .300)]
    crest = [(-.100, .350), (-.020, .425), (.075, .420), (.140, .340), (.175, .230), (.150, .225), (.110, .330), (.050, .385), (-.020, .390)]
    peak = [(-.150, .165), (-.140, .215), (-.235, .150), (-.240, .130)]
    out = [badges.plate(place, badges.grown(at(shield), .035 * k), ENAMEL, 0, .0012), badges.plate(place, at(shield), RED, .0010, .0020)]
    out += [badges.plate(place, at([(-.215, .02), (.215, .02), (.215, .12), (-.215, .12)]), BLUE, .0016, .0026)]
    out += [badges.plate(place, at([(-.145, -.215), (-.085, -.300), (.085, -.300), (.145, -.215), (.09, -.225), (-.09, -.225)]), ENAMEL, .0018, .0028), badges.plate(place, at([(-.010, -.225), (.010, -.225), (.010, -.02), (-.010, -.02)]), ENAMEL, .0018, .0028),
            badges.plate(place, at([(-.095, -.185), (.095, -.185), (.075, -.055), (-.075, -.055)]), ENAMEL, .0018, .0030)]
    for x in (-.15, -.05, .05, .15):
        out.append(badges.plate(place, at(badges.circle(.018, 6, x, .070)), YELLOW, .0024, .0032))
    return out + [badges.plate(place, at(p), YELLOW, 0, z) for p, z in ((shell_, .0020), (crest, .0032), (peak, .0026))]


def flares(parts):
    """The mudguards: a red one with a bright edge around the front half of the wheel, cut off behind its top, and a narrow one that carries on."""
    def walk(line, n):
        pts = [Vector(p) for p in smooth_line(line, 5)]
        way = np.concatenate([[0], np.cumsum([(b - a).length for a, b in zip(pts, pts[1:])])]) / sum((b - a).length for a, b in zip(pts, pts[1:]))
        return [Vector((float(np.interp(t, way, [p.x for p in pts])), float(np.interp(t, way, [p.y for p in pts])))) for t in np.linspace(0, 1, n)]
    wall = lambda y, z: flank(min(y, 2.0), max(z, .90))
    n, right = 19, []
    rows, trim = [], []
    for i, (o, a) in enumerate(zip(walk(FLARE_O, n), walk(FLARE_I, n))):
        d = (a - o)
        row = [Vector((wall(*o) - .003, *o))] + [Vector((x, *(o + d * t))) for t, x in ((.03, wall(*o) + .010), (.10, wall(*o) + .017), (.35, 1.026), (.70, 1.036), (.97, 1.038), (1.0, 1.030), (1.0, .90))]
        rows.append(row)
        t0 = max(1 - .0190 / d.length, .06) if a.y > .72 else .06 + (max(1 - .0190 / d.length, .06) - .06) * smooth(.66, .72, a.y)
        trim.append([Vector((x, *(o + d * t))) for t, x in ((t0 - .02, float(np.interp(t0, (.10, .35, .70, 1), (1.005, 1.026, 1.036, 1.038))) - .002), (t0, 1.0405), (.97, 1.0420), (1.02, 1.036), (1.03, .995))])
    right.append(sheet(rows, PAINT, (-1, 0, 0)))
    right.append(badges.marked(1)(sheet)(trim, RIM, (-1, 0, 0)))
    for end in (rows[0], rows[-1]):     # closed at both ends
        e = make("end", end + [Vector((.90, end[0].y, end[0].z))], [list(range(len(end) + 1))], PAINT)
        if e.data.polygons[0].normal.y * (1 if end is rows[0] else -1) < 0:
            e.data.flip_normals()
        right.append(e)
    rows = []
    for o, a in zip(walk(REAR_O, 16), walk(REAR_I, 16)):
        rows.append([Vector((x, *(o.lerp(a, t)))) for t, x in ((0, .90), (0, .975), (.12, .988), (.5, .996), (.9, .994), (1, .985), (1, .90))])
    right.append(sheet(rows, PAINT, (-1, 0, 0)))
    # The dark sheet over the wheel, between flare and frame.
    line = [Vector(p) for p in smooth_line([(p[0] * 1.0, p[1]) for p in ARCH_F], 3)]
    right.append(sheet([[Vector((x, p.x, p.y)) for x in (.560, .95)] for p in line], TRIM, (0, 0, 1)))
    for o in right[:1] + right[4:5]:
        finish(o, 40)
    parts += both(right)


def steps(parts):
    """The step below each front door in front of a ribbed panel, and the plate behind the wheel for the crew."""
    right = []
    a, b = put(0, 1.965, .60), put(0, 2.362, .60)
    zs = [(.985, .866), (.978, .80), (.940, .745), (.930, .60)]
    ys = np.linspace(a.y - .02, b.y, 25)
    right.append(sheet([[Vector((x - (.006 if i % 3 == 1 and z < .75 else 0), y, z + .012)) for x, z in zs] for i, y in enumerate(ys)], SLATE, (-1, 0, 0)))
    right.append(sheet([[Vector((x + .0015, y, z)) for x, z in ((.985, .878), (.978, .812), (.958, .785))] for y in (a.y - .02, b.y)], PAINT, (-1, 0, 0)))
    right.append(box((.97, b.y + .006, .720), (.110, .010, .330), ALU, .002, 1))
    c = put(0, 2.160, .555)
    right.append(box((.905, c.y, c.z), (.230, .400, .034), ALU, .006, 2))
    for i in range(8):
        for k in range(3):
            right.append(badges.marked(2)(turned)([(.0003, .0135), (.0006, 0)], 8, TIRE, (.830 + .068 * k + .017 * (i % 2), c.y - .172 + .049 * i, c.z + .017), (0, 0, 1)))
    c = put(0, .450, .485)
    right += [box((.900, c.y, c.z), (.230, .560, .022), ALU, .004, 1), box((1.013, c.y, c.z - .012), (.008, .560, .045), ALU, .002, 1), box((.78, c.y + .20, c.z + .09), (.05, .05, .20), TRIM), box((.78, c.y - .20, c.z + .09), (.05, .05, .20), TRIM)]
    right += studs((.795, 1.005), (c.y - .265, c.y + .265), c.z + .011, .046)
    parts += both(right)


def studs(xs, ys, z, step):
    """The raised lozenges of a chequer plate, in one light piece."""
    vs, fs = [], []
    n, m = int((xs[1] - xs[0]) / step), int((ys[1] - ys[0]) / step)
    for i in range(n):
        for k in range(m):
            c = Vector((xs[0] + (i + .5) * step, ys[0] + (k + .5) * step, z))
            d = Vector((.4, .15, 0)) * step if (i + k) % 2 else Vector((-.4, .15, 0)) * step
            w = Vector((-d.y, d.x, 0)) * .34
            j = len(vs)
            vs += [c - d, c + w, c + d, c - w, c + Vector((0, 0, .0022))]
            fs += [[j, j + 1, j + 4], [j + 1, j + 2, j + 4], [j + 2, j + 3, j + 4], [j + 3, j, j + 4]]
    o = make("studs", vs, fs, RIM)
    if sum(p.normal.z for p in o.data.polygons) < 0:
        o.data.flip_normals()
    return [badges.marked(2)(lambda: o)()]


# --- The nose ----------------------------------------------------------------------------------


def face(skin):
    """point(x, z, d) on the skin of the nose, d ahead of it along the truck."""
    return on(skin, FROM_FRONT)


def grille(parts, skin):
    at = face(skin)

    def slat(x0, x1, z, half=.0165, n=2):
        rows = [[at(x, z + c, d) for c, d in ((-half - .004, -.033), (-half, -.012), (-half + .004, -.0065), (half - .006, -.0035), (half, -.0085), (half + .002, -.033))] for x in np.linspace(x0, x1, n)]
        o = sheet(rows, TRIM, (0, -1, 0))
        finish(o, 40)
        return o
    pitch = .0455
    for k in range(8):
        z = .946 + pitch * k
        parts += [slat(-.217, .217, z)] + both([slat(.235, .600, z, n=3)])
    right = [slat(.648, .932, 1.146 + pitch * k) for k in range(3)]
    right.append(sheet([[at(.624 + w, z, d) for w, d in ((-.018, -.033), (-.014, -.018), (.014, -.018), (.018, -.033))] for z in (.920, 1.10, 1.288)], TRIM, (0, -1, 0)))
    # A flat plate around the lamp, and the hollow it lies in.
    x0, x1, z0, z1 = LAMP_AT
    outer = [(.645, .925), (.900, .925, .06), (.948, .965, .05), (.948, 1.121), (.645, 1.121)]
    hole_ = rounded(box_of(x0 - .020, x1 + .020, z0 - .018, z1 + .018), .030, 5)
    lens = rounded(box_of(x0, x1, z0, z1), .026, 5)
    loops = [rounded(outer, .012, 4), hole_]
    vs, edges = [], []
    for loop in loops:
        k = len(vs)
        vs += [Vector(p[:2]) for p in loop]
        edges += [(k + i, k + (i + 1) % len(loop)) for i in range(len(loop))]
    v, _, f, *_ = delaunay_2d_cdt(vs, edges, [], 1, 1e-7)
    inside = [tuple(p) for p in hole_]
    f = [t for t in f if not badges.within(inside, sum((v[i] for i in t), Vector((0, 0))) / 3)]
    o = make("plate", [at(p.x, p.y, -.007) for p in v], f, TRIM)
    if sum(p.normal.y for p in o.data.polygons) < 0:
        o.data.flip_normals()
    right.append(o)
    right.append(sheet([[at(p[0], p[1], d) for d in (-.007, -.034)] for p in loops[0] + loops[0][:1]], TRIM, (0, -1, 0)))
    if sum((p.center - at(.80, 1.02, 0)).dot(p.normal) for p in right[-1].data.polygons) < 0:
        right[-1].data.flip_normals()
    y = put(0, 2.540, .96).y
    right.append(sheet([[at(a.x, a.y, -.007), at(a.x, a.y, -.011), Vector((b.x, y - .002, b.y))] for a, b in zip(hole_ + hole_[:1], lens + lens[:1])], TIRE, (0, -1, 0)))
    right += square_lamp(lambda x, z, d: Vector((x, y + d - .010, z)), box_of(x0 - .002, x1 + .002, z0 - .002, z1 + .002), .026, .006, .009, .009, 18, TIRE, low=4)
    parts += both(right)
    parts += badges.lozenge(badges.Place(at(0, 1.105, -.001), (0, 1, 0)), .275, TRIM, RIM, .011)


def nose_parts(parts, skin):
    grille(parts, skin)
    at = face(skin)
    # Names on the band below the screen: the maker's on the left of the truck, the coachbuilder's on the right.
    z = sum(BAND) / 2
    parts += [o for o in badges.renault_word(badges.spot(skin, FROM_FRONT, (-.575, z), True, .0005), .560, .1010, RIM, .0070)]
    parts += coachbuilder(badges.spot(skin, FROM_FRONT, (.545, z), False, .0035), .420, .118)
    # A black grip under the middle of the screen, the washer's jets, two blind plugs.
    parts += [patch("grip", skin, FROM_FRONT, rounded(box_of(-.098, .100, 1.596, 1.624), .008, 3), TIRE, .0020, .05), tube([at(x, 1.610, .012) for x in (-.085, 0, .085)], .0075, TRIM, 8)]
    parts += [turned([(-.002, .0100), (.004, .0095), (.007, .006), (.008, 0)], 10, TIRE, at(x, 1.602, 0), (0, 1, .3)) for x in (.415, -.405)]
    # Both wipers rest towards the right of the truck.
    on_ = on(slope(), FROM_FRONT)
    for hub, mid, a, b in (((.195, 1.603), (.500, 1.742), (.850, 1.778), (.290, 1.722)), ((-.610, 1.608), (-.310, 1.735), (.110, 1.756), (-.480, 1.724))):
        h = FROM_FRONT.shoot(skin, hub)
        parts.append(turned([(-.004, .017), (.012, .016), (.020, .012), (.024, 0)], 12, TIRE, h[0], h[1]))
        arm = [h[0] + h[1] * .018, on_(hub[0] * .55 + mid[0] * .45, hub[1] * .55 + mid[1] * .45, .034), on_(*mid, .030)]
        parts.append(lever([(p, w, .007) for p, w in zip(smooth_line(arm, 3), (.018, .017, .016, .014, .013, .012, .011))], (arm[2] - arm[0]).cross(Vector((0, 1, 0))).normalized(), Vector((0, 1, 0)), TIRE))
        blade = [on_(a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t + .004 * math.sin(math.pi * t), .012) for t in np.linspace(0, 1, 9)]
        parts += [tube(blade, .0055, TIRE, 6), tube([p + Vector((0, .012 - .009 * abs(2 * t - 1), 0)) for p, t in zip(blade[1:-1], np.linspace(0, 1, 7))], .0040, TRIM, 5)]
    corner_things(parts, skin)
    bumper(parts)


def coachbuilder(place, w, h):
    out = [sign(place, badges.slab_of(w, h, .004), PLATE, -.004, .0030)]
    out.append(small(place.moved(.018, h * .19), "MAHEU", h * .24, INK, w * .40, .0028, .0038, .03, slant=.18))
    out.append(small(place.moved(.036, -h * .20), "LABROSSE", h * .24, INK, w * .52, .0028, .0038, .03, slant=.18))
    return out + [sign(place, badges.slab_of(w * .20, h * .20, .001, 2, -w * .345, -h * .20), BLUE, .0028, .0036)]


def corner_things(parts, skin):
    """Beside the nose: a black vane that keeps the dirt off the doors, and the lamp for turning below it."""
    a, b = put(0, 2.602, 1.33), put(0, 2.470, 1.33)
    p, q = Vector((.972, a.y)), Vector((1.082, b.y))
    along = (q - p).normalized()
    out = Vector((-along.y, along.x))
    if out.x < 0:
        out = -out
    z0, z1 = 1.215, 1.550
    ring_ = [Vector(v) for v in rounded(box_of(-.012, (q - p).length + .012, z0, z1), .022, 4)]
    m = Vector(((q - p).length / 2, (z0 + z1) / 2))

    def at_(v, d):
        g = p + along * v.x + out * (d - .014 * ((v.x - m.x) / m.x) ** 2)
        return Vector((g.x, g.y, v.y))
    rows = [[at_(m + (v - m) * k, d) for v in ring_ + ring_[:1]] for k, d in ((.02, -.006), (.94, -.006), (1, 0), (1, .012), (.95, .021), (.80, .024), (.02, .024))]
    o = sheet(rows, TRIM, Vector((-out.x, -out.y, 0)))
    c = sum((at_(v, .01) for v in ring_), Vector()) / len(ring_)
    if sum((f.center - c).dot(f.normal) * f.area for f in o.data.polygons) < 0:
        o.data.flip_normals()
    finish(o, 45)
    right = [o]
    for z in (z0 + .035, z1 - .004):
        for v in (.35, .65):
            g = p + (q - p) * v
            right.append(box((g.x - out.x * .030, g.y - out.y * .030, z), (.016, .070, .014), TRIM, .003, 1, rot=(0, 0, math.atan2(out.y, out.x) + math.pi / 2)))
    # The lamp: orange, on a black base that wraps around the edge of the nose.
    lo, hi = 1.030, 1.172
    y0, y1 = 2.397, 2.458
    x = lambda y: flank(min(y, 2.42), 1.1) - max(y - 2.43, 0) * .75
    base = [[Vector((x(y) + h * k, y, z)) for y, k in ((y0 - .006, 0), (y0 - .006, 1), (y0, 1), ((y0 + y1) / 2, 1), (y1, 1), (y1 + .006, .9), (y1 + .006, 0))] for z, h in ((lo - .006, 0), (lo - .006, .010), (hi + .006, .010), (hi + .006, 0))]
    right.append(sheet(base, TIRE, (-1, 0, 0)))
    rows = []
    for z, k in ((lo, .2), (lo + .006, .8), (lo + .018, 1), ((lo + hi) / 2, 1.0), (hi - .018, 1), (hi - .006, .8), (hi, .2)):
        rows.append([Vector((x(y) + .009 + h * k, y, z)) for y, h in ((y0, 0), (y0 + .001, .026), (y0 + .010, .036), ((y0 + y1) / 2, .038), (y1 - .010, .034), (y1 - .001, .024), (y1, 0))])
    o = badges.marked(1)(sheet)(rows, AMBER, (-1, 0, 0))
    finish(o, 40)
    right.append(o)
    parts += both(right)
    mirrors(parts, skin)


def mirrors(parts, skin):
    """Large upright mirrors in a loop of black tube, from the corner of the roof to below the door's window."""
    a, b, c, e = put(.925, 2.185, 2.255), put(1.258, 2.325, 2.175), put(1.258, 2.325, 1.745), put(.965, 2.195, 1.690)
    a.x, e.x = flank(a.y, a.z) - .010, flank(e.y, e.z) - .004
    path = [a]
    for p, q, r in ((a, b, c), (b, c, e)):
        i, o = q + (p - q).normalized() * .055, q + (r - q).normalized() * .055
        path += [i * (1 - t) ** 2 + q * 2 * t * (1 - t) + o * t * t for t in np.linspace(0, 1, 6)]
    path.append(e)
    right = [tube(path, .0095, TIRE, 6), box(a + Vector((.010, .020, .004)), (.044, .075, .060), TIRE, .014, 2), box(e + Vector((.008, 0, -.004)), (.026, .062, .034), TIRE, .008, 1)]
    m, turn = put(1.178, 2.300, 1.955), -.42
    spin_ = Matrix.Translation(m) @ Matrix.Rotation(turn, 4, "Z")
    ring_ = rounded(box_of(-.078, .078, -.168, .168), .034, 4)
    n = len(ring_)
    grow = lambda k: [(p[0] - math.copysign(k, p[0]), p[1] - math.copysign(k, p[1])) for p in ring_]
    vs = [spin_ @ Vector((p[0], y, p[1])) for k, y in ((.010, -.0215), (.002, -.0215), (0, -.017), (0, .004), (.006, .016), (.020, .024), (.050, .029)) for p in grow(k)]
    fs = [[j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i] for j in range(6) for i in range(n)] + [list(range(6 * n, 7 * n))]
    o = make("mirror", vs, fs, TRIM)
    if sum((p.center - m).dot(p.normal) for p in o.data.polygons) < 0:
        o.data.flip_normals()
    finish(o, 45)
    glass = make("glass", [spin_ @ Vector((p[0], -.0205, p[1])) for p in grow(.009)], [list(range(n))], REFLECTOR)
    if glass.data.polygons[0].normal.y > 0:
        glass.data.flip_normals()
    right += [o, glass, box(m.lerp(b.lerp(c, .5), .75) + Vector((0, .004, .02)), (.040, .034, .046), RIM, .004, 1)]
    parts += both(right)


BLADE = [(1.028, 2.345), (1.034, 2.440), (1.030, 2.505), (1.004, 2.553), (.950, 2.585), (.860, 2.606), (.60, 2.632), (.30, 2.647), (0, 2.652)]
PROFILE = [(.810, .055), (.806, .024), (.797, .008), (.783, 0), (.635, 0), (.618, .007), (.606, .022), (.602, .055)]


def front_bumper(level_=None):
    path = plan(BLADE, 2) if not level_ else plan([BLADE[i] for i in ((0, 2, 4, 6, 8) if level_ == "far" else (0, 3, 6, 8))], 0)
    prof = PROFILE if not level_ else [PROFILE[i] for i in ((0, 3, 4, 7) if level_ == "far" else (0, 3, 4, 7))]
    o = wrap(path, prof, PLATE)
    if not level_:
        finish(o, 40)
    return o


def bumper(parts):
    blade = front_bumper()
    parts.append(blade)
    own = Skin(blade)
    at = on(own, FROM_FRONT)
    slot = rounded(box_of(-.172, .172, .667, .750), .024, 5)
    parts += [patch("slot", own, FROM_FRONT, slot, TIRE, .0012, .10), ribbon(own, FROM_FRONT, slot, .0060, PLATE, .0018, True, .05, .0020)]
    for x in (.28, .72):
        for z in (.650, .748):
            for s in SIDES:
                if s > 0 and x < .9:
                    continue        # behind the number plate
                parts.append(turned([(-.002, .0130), (.0028, .0120), (.0055, .0070), (.0060, 0)], 10, PLATE, at(s * x, z, 0), (0, 1, 0)))
    c = at(.600, .706, .009)
    n = (at(.45, .706, 0) - at(.75, .706, 0)).normalized()
    look = Vector((-n.y, n.x, 0)) if n.x > 0 else Vector((n.y, -n.x, 0))
    parts += plate_of(badges.Place(c, look if look.y > 0 else -look), .470, .108)
    # What one sees between the bumper and the cab: the dark front of the frame.
    parts += [box((0, 2.40, .800), (1.76, .060, .170), TRIM, .010, 1)] + both([box((.42, 2.44, .720), (.080, .360, .120), TRIM, .006, 1)])


@badges.marked(1)
def plate_of(place, w, h):
    """The brigade's own number plate, white on black: the kind of engine and its number."""
    return [badges.plate(place, badges.slab_of(w, h, .008), TIRE, -.004, .0010), badges.stroke(place, badges.slab_of(w - .010, h - .010, .006), .0030, PLATE, .0008, .0018, True), badges.word(place, PLATE_TEXT, h * .60, PLATE, w * .74, .0008, .0022, .012)]


# --- On the roof of the cab ----------------------------------------------------------------------
def on_the_roof(parts):
    top = lambda x, y: roof_at(x / (flank(min(y, 2.21), 2.34) + .016), y, True)
    up = Vector((0, 0, 1))
    for s in SIDES:
        c = top(s * .755, 2.035) + Vector((0, 0, -.006))
        parts += [turned([(-.010, .083), (.012, .083), (.022, .076), (.030, .070)], 16, PAINT, c, up), turned([(.026, .070), (.034, .073), (.046, .073), (.054, .068)], 16, TRIM, c, up)]
        parts.append(badges.marked(1)(turned)([(.052, .069), (.064, .0685), (.066, .0620), (.170, .0560), (.200, .0500), (.212, .0330), (.215, 0)], 16, BEACON, c, up))
    # A searchlight inboard of the lamp on the right, and the aerial of the radio.
    c = top(.555, 2.110)
    lamp = c + Vector((0, .030, .135))
    look = Vector((.10, 1, .06)).normalized()
    parts += [turned([(-.004, .034), (.010, .032), (.014, .018), (.070, .014)], 14, TRIM, c, up), tube([c + up * .060, lamp - look * .050 - up * .020], .012, TRIM, 8),
              turned([(-.092, 0), (-.090, .030), (-.070, .060), (-.030, .083), (-.004, .088), (.008, .088), (.012, .084), (.008, .079)], 20, TRIM, lamp, look), turned([(.006, .080), (-.020, .066), (-.040, .040), (-.050, .012), (-.050, 0)], 18, REFLECTOR, lamp, look)]
    c = top(0, 2.060)
    parts += [turned([(-.004, .020), (.012, .016), (.030, .007), (.032, 0)], 10, TRIM, c, up), tube([c + Vector((0, -.004 * i, .02 + .18 * i)) for i in range(4)], .0030, TRIM, 5)]


# --- The body ----------------------------------------------------------------------------------
W = 1.112                       # half its width
TOP, DECK = 1.952, 2.290        # where the red ends, and the platform on the lean-in sides
FRONT = -.275
ARCH_B = [(-1.985, .560), (-1.915, .640), (-1.835, .770), (-1.735, .878), (-1.635, .935), (-1.525, .960), (-1.400, .969), (-1.280, .960), (-1.165, .922), (-1.070, .858), (-1.000, .780), (-.940, .682), (-.895, .605), (-.860, .540)]


def tail(z):
    """Where the body ends: its back leans forward."""
    return -2.7975 - (z - .607) * -.0593


def bay(z, w=None, back=True):
    w = W if w is None else w
    f, t = FRONT - LEAN * z, tail(z)
    out = [(0, f), (.5, f)] + [tuple(p) for p in bend((w - .2, f), (w, f), (w, f - .2), .016, 3)]
    out += [(w, y) for y in (-.60, -.84, -1.05, -1.40, -1.75, -2.00, -2.40)]
    return out + [tuple(p) for p in bend((w, t + .2), (w, t), (w - .2, t), .024, 4)] + [(x, t) for x in (.80, .53, .25, 0)]


def bay_hull(level_=None):
    n = len(bay(1))
    zs = (.80, 1.20, 1.60, TOP) if not level_ else (TOP,)
    cs = list(range(n)) if not level_ else [0, 3, 8, 15, n - 1]
    foot = [Vector((x, y, .569 + (.040 * min(max(-1.98 - y, 0) / .80, 1)))) for x, y in bay(.59)]
    rows = [foot] + [[Vector((x, y, z)) for x, y in bay(z)] for z in zs]
    return closed_grid([[r[c] for c in cs] for r in rows])


def upper(level_=None):
    """The bright box on top: its sides lean in."""
    rows = []
    for z, w in ((TOP, W + .002), (DECK - .006, 1.002), (DECK, .994)) if not level_ else ((TOP, W + .002), (DECK, 1.0)):
        ring_ = bay(z, w)
        rows.append([Vector((x, y + (.004 if y > -.5 else -.004 if y < -2.5 else 0), z)) for x, y in ring_])
    if level_:
        rows = [[r[c] for c in (0, 3, 15, len(rows[0]) - 1)] for r in rows]
    return closed_grid(rows, ALU)


PUMP = rounded(mirror_x([(0, .655, .02), (.505, .655, .012), (.505, 1.262, .012), (0, 1.262, .02)]), .012, 3)
LOCKERS = [(-2.588, -2.030, .801, (-2.475, 1.375)), (-1.900, -1.088, 1.047, (-1.350, 1.500)), (-.925, -.352, .894, (-.800, 1.400))]


def dish(y, z):
    return rounded(box_of(y - .056, y + .056, z - .106, z + .076), .055, 6)


def slab(skin, frame, outline, thick, material, inset=.0035, step=.12):
    """A flat piece with a rounded edge that lies on the skin."""
    ring_ = [Vector(p[:2]) for p in outline]
    p = on(skin, frame)
    small = grown(ring_, -inset)
    rows = [[p(a.x, a.y, -.001), p(a.x, a.y, thick - inset * .8), p(b.x, b.y, thick)] for a, b in zip(ring_ + ring_[:1], small + small[:1])]
    side = sheet(rows, material, frame.d)
    c = p(sum(q.x for q in ring_) / len(ring_), sum(q.y for q in ring_) / len(ring_), 0)
    if sum((f.center - c - frame.d * (f.center - c).dot(frame.d)).dot(f.normal) * f.area for f in side.data.polygons) < 0:
        side.data.flip_normals()
    return [side, patch("slab", skin, frame, small, material, thick, step)]


def flat_panels(o):
    """The shade of the underside must not creep up the flat sides: every large face mirrors as the plane it is."""
    me = o.data
    normals = [Vector(n.vector) for n in me.corner_normals]
    for p in me.polygons:
        if p.area > .01:
            for i in p.loop_indices:
                normals[i] = p.normal.copy()
    me.normals_split_custom_set([tuple(n) for n in normals])


def body(parts):
    hull = bay_hull()
    skin = Skin(hull)
    blacken(hull, lambda c, n, z: n.z < -.6)
    cuts = [pocket(skin, FROM_BACK, PUMP, .66, TRIM, .30)]
    cuts += both([pocket(skin, SIDE_R, dish(*spot_), .026, PAINT, .06, draft=.022, lift=.002) for *_, spot_ in LOCKERS]) + tub(ARCH_B, .62)
    carve(hull, cuts)
    flat_panels(hull)
    parts.append(hull)
    box_ = upper()
    finish(box_, 30)
    parts.append(box_)
    lid = Skin(box_)
    right = []
    # Joints and hinges of the lockers, a bright sill under each and a bright moulding along the top.
    for y0, y1, z, _ in LOCKERS:
        right.append(flush(skin, SIDE_R, [(y0, z), (y0, TOP - .012), (y1, TOP - .012), (y1, z)], .0060, TIRE, .0016, step=.4))
        right.append(sweep(skin, SIDE_R, [(y0 - .010, z - .012), (y1 + .010, z - .012)], [(-.010, -.001), (-.010, .008), (-.004, .012), (.008, .012), (.012, .002)], RIM, False, .5))
    right.append(flush(skin, SIDE_R, [(-1.452, 1.047), (-1.452, TOP - .012)], .0050, TIRE, .0016, step=.4))
    for y, zs in ((-2.030, (1.795, .985)), (-1.900, (1.795, 1.215)), (-1.088, (1.795, 1.215)), (-.352, (1.780, 1.045))):
        for z in zs:
            right.append(box((W + .004, y - .010, z), (.016, .034, .105), PAINT))
            right.append(tube([(W + .011, y, z - .054), (W + .011, y, z + .054)], .0065, PAINT, 5))
    for *_, (y, z) in LOCKERS:
        right.append(lever([(Vector((W + h, y + d, z + .022)), w, t) for d, w, t, h in ((-.041, .008, .005, .000), (-.037, .015, .008, .001), (-.012, .019, .010, .003), (.012, .019, .010, .003), (.037, .015, .008, .001), (.041, .008, .005, .000))], Vector((0, 0, 1)), Vector((1, 0, 0)), CHROME))
        right.append(turned([(-.030, .013), (-.004, .012)], 10, CHROME, (W, y, z + .022), (1, 0, 0)))
    right.append(sweep(skin, SIDE_R, [(-2.700, TOP), (-.325, TOP)], [(-.014, -.001), (-.014, .009), (-.006, .013), (.010, .013), (.016, .002)], RIM, False, .6))
    parts += both(right)
    for y in (-.95, -1.72):         # where two sheets of the bright side meet, with their rivets
        parts += both([ribbon(lid, SIDE_R, [(y, TOP + .022), (y, DECK - .012)], .0055, TRIM, .0010, step=.2, gap=.4)])
    for y in np.arange(-2.62, -.34, .19):
        h = SIDE_R.shoot(lid, (float(y), TOP + .034))
        if h:
            parts += both([badges.marked(2)(turned)([(0, .0060), (.0022, .0045), (.0026, 0)], 6, TRIM, h[0], h[1])])
    # A low rail around the platform, and what stands on it: the top of the tank with its lid, the bend of the overflow and a valve.
    line = [(.965, -2.690), (.965, -.345)]
    parts += both([tube([(x, y, DECK + .040) for x, y in line], .0100, RIM, 6)] + [tube([(.965, y, DECK - .004), (.965, y, DECK + .040)], .0085, RIM, 4) for y in (-2.66, -1.92, -1.13, -.38)])
    parts.append(tube([(-.965, -2.690, DECK + .040), (.965, -2.690, DECK + .040)], .0100, RIM, 6))
    tank = [(-.52, DECK - .01), (.52, DECK - .01), (.50, DECK + .035), (.36, DECK + .068), (-.36, DECK + .068), (-.50, DECK + .035)]
    parts += [prism(tank, "y", -2.40, -.42, PAINT), box((0, -.86, DECK + .072), (.42, .46, .012), PAINT, .004, 1)]
    parts.append(tube([(.16 * math.cos(t), -1.30, DECK + .070 + .150 * math.sin(t)) for t in np.linspace(math.pi, 0, 8)], .045, PAINT, 8))
    parts += [turned([(0, .055), (.020, .055), (.024, .020), (.070, .018)], 12, PAINT, (.10, -.78, DECK + .078), (0, 0, 1)), tube([(.10 + .045 * math.cos(a), -.78 + .045 * math.sin(a), DECK + .150) for a in np.linspace(0, math.tau, 12, False)], .007, RED, 5, True)]
    return skin, lid


def ladder(parts, y0, y1, x, w, z0, z1, material, rail=(.026, .072), rung=.0125, step=.285):
    """Two rails and their rungs, lying from y0 to y1."""
    a, b = Vector((x, y0, z0)), Vector((x, y1, z1))
    tilt = math.atan2(z1 - z0, y1 - y0)
    for s in SIDES:
        parts.append(box((a + b) / 2 + Vector((s * w / 2, 0, 0)), (rail[0], (b - a).length, rail[1]), material, .004, 1, rot=(tilt, 0, 0)))
    n = int((b - a).length / step)
    for i in range(n):
        p = a.lerp(b, (i + .5) / n)
        parts.append(tube([p - Vector((w / 2, 0, 0)), p + Vector((w / 2, 0, 0))], rung, material, 6))


LADDERS = [(-2.55, 1.25, .285, .43, 2.655, 2.735, RIM), (-2.42, 1.02, .285, .36, 2.725, 2.800, RIM), (-2.62, 1.05, -.345, .34, 2.655, 2.730, YELLOW)]


def rack(parts, level_=None):
    """Two red gantries, one over the tail and one just behind the cab, with the ladders on them: a sliding one of aluminium and a wooden one with hooks."""
    n = 6 if not level_ else 3
    for y, z in ((-.47, 2.668), (-2.18, 2.632)):
        parts.append(tube([(-.70, y, DECK - .01), (-.62, y, z), (.62, y, z), (.70, y, DECK - .01)], .0185, PAINT, n))
        if level_ != "tiny":
            for x, h in ((-.565, .20), (-.115, .24), (.030, .31), (.545, .31)):
                parts.append(tube([(x, y, z), (x, y, z + h)], .0145, PAINT, n))
    if level_:
        for y0, y1, x, w, z0, z1, m in LADDERS[::2]:
            tilt = math.atan2(z1 - z0, y1 - y0)
            for s in SIDES:
                parts.append(box((x + s * w / 2, (y0 + y1) / 2, (z0 + z1) / 2 + .03), (.030, y1 - y0, .10), IVORY if m == YELLOW else m, 0, rot=(tilt, 0, 0)))
            if level_ == "far":
                for i in range(7):
                    t = (i + .5) / 7
                    parts.append(box((x, y0 + (y1 - y0) * t, z0 + (z1 - z0) * t + .02), (w, .030, .022), IVORY if m == YELLOW else m))
        return
    for y0, y1, x, w, z0, z1, m in LADDERS:
        wood = m == YELLOW
        ladder(parts, y0, y1, x, w, z0, z1, IVORY if wood else m, (.030, .064) if wood else (.026, .078 if w > .4 else .064), .015 if wood else .0125, .30)
    for s in SIDES:                 # the hooks of the wooden one
        p = Vector((-.345 + s * .17, 1.05, 2.735))
        parts.append(tube([p, p + Vector((0, .10, .01)), p + Vector((0, .16, -.02)), p + Vector((0, .17, -.09)), p + Vector((0, .15, -.13))], .009, TRIM, 6))
    parts.append(tube([(-.70, -2.18, 2.50), (.70, -2.18, 2.50)], .0125, PAINT, 6))


# --- The tail ----------------------------------------------------------------------------------
def rear(parts, skin, lid):
    whole = Skin.__new__(Skin)
    whole.trees = skin.trees + lid.trees
    look, up = Vector((0, -1, 0)), Vector((0, 0, 1))
    at = on(whole, FROM_BACK)
    # The bright flap over the pump, hinged at the top, with a catch on either side.
    hatch = rounded(box_of(-.520, .520, 1.262, 2.205), .010, 2)
    parts += slab(whole, FROM_BACK, hatch, .014, ALU)
    parts += [tube([at(x - .055, 2.212, .012), at(x + .055, 2.212, .012)], .0070, TRIM, 6) for x in (-.29, .03, .30)]
    for s in SIDES:
        parts += [box(at(s * .535, 1.330, .022), (.120, .020, .026), RIM, .005, 1), box(at(s * .520, 1.330, .036), (.030, .014, .044), RIM, .004, 1)]
    # Left: number plate, a small locker, the coachbuilder's plate. Right: a ladder to the platform before a bright sheet.
    parts += plate_of(badges.Place(at(-.815, 1.795, .006), look), .470, .108)
    parts.append(tube([at(-.93, 1.872, .030), at(-.70, 1.872, .030)], .010, TRIM, 6))
    line = rounded(box_of(-1.020, -.628, 1.300, 1.655), .010, 2)
    parts += slab(skin, FROM_BACK, line, .005, PAINT) + [flush(skin, FROM_BACK, grown(line, .004), .006, TIRE, .0016, True, step=.3), box(at(-.655, 1.470, .012), (.022, .012, .050), CHROME, .004, 1)]
    parts.append(tube([at(-1.02, 1.680, .008), at(-.63, 1.680, .008)], .006, RIM, 6))
    parts += tail_plate(badges.Place(at(-.785, 1.152, .002), look), .380, .072)
    sheet_ = rounded(box_of(.560, 1.045, .830, 1.925), .012, 2)
    parts += slab(skin, FROM_BACK, sheet_, .004, ALU, .002)
    for z in (1.900, 1.605, 1.290, .960):
        a, b = at(.590, z, .004), at(1.020, z, .004)
        out = look * .085
        path = [a, a + out * .75] + [a + out * .97 + Vector((.018, 0, 0)), b + out * .97 - Vector((.018, 0, 0))] + [b + out * .75, b]
        parts.append(tube(path, .0125, CHROME, 6))
    # Lamps on the corners: orange over red, in a black frame.
    right = []
    for z0, z1, m in ((1.320, 1.388, AMBER), (1.225, 1.314, TAIL), (1.105, 1.219, TAIL)):
        y = tail(1.25)
        lens = [[Vector((1.140 + (.044 - e) * a, y - .062 + d, z)) for a, d in ((-1, .012), (-.94, .002), (0, -.003), (.94, .002), (1, .012))] for z, e in ((z0 + .002, .003), (z0 + .008, 0), ((z0 + z1) / 2, 0), (z1 - .008, 0), (z1 - .002, .003))]
        o = badges.marked(1)(sheet)(lens, m, (0, 1, 0))
        finish(o, 50)
        right.append(o)
    right += [box((1.140, tail(1.25) - .024, 1.246), (.096, .070, .300), TIRE, .006, 1), box((1.10, tail(1.25) + .02, 1.246), (.03, .06, .20), TRIM)]
    # Round red reflectors on stalks under the corners, and a white one on the side.
    c = Vector((1.105, -2.84, .515))
    right += [tube([(1.105, -2.80, .66), c + Vector((0, .01, .05))], .008, TRIM, 6), turned([(-.018, .040), (.004, .046), (.008, .042)], 16, TIRE, c, look), badges.marked(1)(turned)([(.004, .042), (.010, .036), (.012, 0)], 16, RED, c, look)]
    parts += both(right)
    pump(parts, look, up)
    # The white beam below, a narrow platform of chequer plate for the crew to stand on, and what holds them.
    y = tail(.62)
    parts.append(box((0, y - .050, .548), (2.360, .090, .180), PLATE, .008, 2))
    parts.append(box((0, y - .205, .632), (2.250, .250, .026), ALU, .004, 1))
    parts += studs((-1.115, 1.115), (y - .322, y - .098), .645, .056)
    parts.append(box((0, y - .328, .622), (2.250, .008, .050), PLATE, .002, 1))
    for x in (-1.00, -.34, .34, 1.00):
        parts.append(prism([(y - .095, .610), (y - .310, .610), (y - .300, .590), (y - .095, .490)], "x", x - .012, x + .012, PLATE))
    for x in (-.93, -.14, .14, .93):
        for z in (.505, .590):
            parts.append(turned([(0, .0140), (.006, .0135), (.009, .008), (.009, 0)], 6, PLATE, (x, y - .0945, z), look))
    parts += [tube([(0, y - .06, .455), (0, y - .15, .455)], .030, TRIM, 10), turned([(-.004, .028), (-.004, .050), (.020, .050), (.030, .030), (.030, 0)], 12, TRIM, (0, y - .15, .455), look)]


def tail_plate(place, w, h):
    out = [sign(place, [(-w / 2, h * .5), (-w / 2, -h * .22), (-w * .30, -h * .44), (0, -h * .5), (w * .30, -h * .44), (w / 2, -h * .22), (w / 2, h * .5)], PLATE, -.001, .0030)]
    return out + [small(place.moved(0, h * .13), "MAHEU-LABROSSE", h * .36, TRIM, w * .86, .0028, .0040, .02), small(place.moved(0, -h * .27), "LYON", h * .20, TRIM, w * .18, .0028, .0040, .02)]


def wheel_of(c, r, look, material=RED, n=12):
    """A valve's hand wheel: rim, hub and spokes."""
    look = Vector(look).normalized()
    s = look.cross(Vector((0, 0, 1)) if abs(look.z) < .9 else Vector((1, 0, 0))).normalized()
    u = s.cross(look)
    out = [tube([c + (s * math.cos(a) + u * math.sin(a)) * r for a in np.linspace(0, math.tau, n, False)], r * .15, material, 5, True), turned([(-.008, r * .28), (.008, r * .24), (.010, 0)], 6, material, c, look)]
    return out + [box(c, (r * 1.8, .006, .008), material, 0, rot=(0, 0, 0)) if abs(look.y) > .9 else tube([c - s * r * .95, c + s * r * .95], r * .09, material, 4)]


def coupling(c, r, look=(0, -1, 0), long=.05):
    """An outlet with its bright ring, dark inside."""
    c, look = Vector(c), Vector(look).normalized()
    out = [turned([(-long, r * .82), (-.012, r * .86), (-.010, r * 1.05), (.012, r * 1.05), (.016, r * .98), (.014, r * .80), (-.004, r * .76)], 14, RIM, c, look), turned([(-.004, r * .78), (-.004, 0)], 10, TIRE, c, look)]
    for a in (.5, .5 + math.pi):     # the two lugs
        s = look.cross(Vector((0, 0, 1))).normalized()
        out.append(box(c + (s * math.cos(a) + Vector((0, 0, 1)) * math.sin(a)) * r * 1.06, (.020, .020, .020), RIM, .003, 1))
    return out


def pump(parts, look, up):
    """The pump in its bay: the red casing with ribs, the capped intake below, outlets with their valves to both sides."""
    y = -2.62
    c = Vector((-.020, y + .22, .955))
    parts += [turned([(-.06, .225), (.05, .225), (.085, .205), (.105, .150), (.125, .100), (.16, .085), (.17, .070), (.17, 0)], 20, RED, c, look), tube([(-.32, y + .16, .845), (-.20, y + .15, .845), (-.09, y + .14, .845)], .052, RED, 12)]
    for a in np.linspace(-.5, 3.6, 9):
        d = Vector((math.cos(a), 0, math.sin(a)))
        parts.append(tube([c + d * .100 + look * .110, c + d * .218 + look * .060], .0085, RED, 5))
    # The intake with its cap, the funnel and the big valve over it.
    m = Vector((-.040, y - .110, .735))
    parts += [turned([(-.16, .072), (-.02, .078), (.004, .104), (.030, .106), (.044, .100), (.048, .088), (.044, .070), (.052, .030), (.052, 0)], 20, RIM, m, look)]
    m = Vector((-.040, y + .020, .935))
    parts += [turned([(-.050, .068), (.012, .070), (.030, .050), (.070, .026), (.100, .024)], 16, RIM, m, up), tube([m + up * .09, m + up * .17], .011, RIM, 6)] + wheel_of(m + up * .165, .068, up, ORANGE)
    # Outlets.
    for x, z, r in ((-.415, .960, .050), (-.190, .970, .048)):
        parts += coupling((x, y - .040, z), r) + [tube([(x, y + .02, z), (x, y + .03, z + .13)], .030, RED, 10), tube([(x, y + .03, z + .12), (x, y + .03, z + .195)], .010, RIM, 6)] + wheel_of(Vector((x, y + .03, z + .185)), .040, up, RIM, 9)
    parts += coupling((.350, y - .050, 1.000), .068) + [tube([(.35, y + .02, 1.0), (.31, y + .08, 1.05), (.20, y + .14, 1.02)], .050, RED, 10), tube([(.31, y - .01, 1.075), (.19, y - .01, 1.075)], .012, RIM, 6)] + wheel_of(Vector((.180, y - .01, 1.075)), .042, (1, 0, 0), RIM, 9)
    parts += [tube([(-.51, y + .10, 1.12), (.51, y + .10, 1.12)], .022, RED, 8), box((0, y + .16, 1.225), (.98, .05, .05), TRIM, .004, 1)]
    for x in (.20, .29):
        parts += [turned([(-.01, .036), (.012, .036), (.014, .031)], 16, CHROME, (x, y - .02, .895), look), turned([(.011, .032), (.011, 0)], 14, PLATE, (x, y - .02, .895), look), badges.marked(2)(box)((x + .006, y - .0325, .901), (.022, .001, .003), TIRE, 0, 1, rot=(0, .8, 0))]
    parts += both([box((.440, y - .115, .705), (.130, .010, .090), ALU, .002, 1)])


# --- Below and inside ----------------------------------------------------------------------------
def underneath(parts):
    ya, yb = AXLE - LEAN * RADIUS, -AXLE - LEAN * RADIUS
    za, zb = RADIUS + LEAN * AXLE, RADIUS - LEAN * AXLE
    parts += both([box((.400, -.15, .560), (.070, 5.10, .150), TRIM)])
    parts += [box((0, 1.45, .700), (.66, 1.50, .300), TRIM, .040, 1), box((0, .30, .560), (.46, .90, .260), TRIM, .040, 1), box((0, -1.50, .580), (1.60, 2.20, .030), TRIM)]
    parts += [tube([(-.70, ya, za - .02), (.70, ya, za - .02)], .045, TRIM, 8), tube([(-.80, yb, zb), (.80, yb, zb)], .060, TRIM, 8), turned([(-.17, .07), (-.11, .155), (0, .175), (.11, .155), (.17, .07)], 12, TRIM, (.02, yb, zb), (0, 1, 0)), tube([(0, .20, .50), (0, yb, zb + .02)], .040, TRIM, 8)]
    for s in SIDES:
        for y, z, h in ((ya, za, .62), (yb, zb, .66)):
            parts.append(tube([(s * .43, y + d, z + .065 + .06 * (d / h) ** 2) for d in np.linspace(-h, h, 5)], .030, TRIM, 4))
        parts.append(box((s * .985, -2.270, .455), (.235, .010, .300), TIRE, .002, 1))
    # Right: the air tank lies along the frame between cab and body. Left: the box of the batteries, and the exhaust under the crew's door.
    parts += [turned([(-.31, 0), (-.305, .090), (-.285, .118), (.285, .118), (.305, .090), (.31, 0)], 12, TRIM, (.800, .050, .715), (0, 1, 0)), box((.800, .20, .715), (.262, .030, .262), TRIM, .010, 1), box((.800, -.12, .715), (.262, .030, .262), TRIM, .010, 1)]
    parts += [box((.600, y, .625), (.420, .036, .080), TRIM) for y in (.20, -.12)]
    parts += [prism([(.285, .775), (.655, .780), (.655, .690), (.585, .590), (.375, .590), (.285, .660)], "x", -.930, -.560, PAINT), turned([(-.10, .05), (.26, .05)], 12, TRIM, (-.62, -.05, .60), (0, 1, 0)), box((-.70, .06, .70), (.36, .30, .20), TRIM, .03, 1)]
    parts += [box((-.550, y, .610), (.340, .036, .055), TRIM) for y in (-.04, .16)]
    parts += [tube([(-.21, .62, .50), (-.42, .58, .448), (-.50, .48, .446), (-.52, -.10, .44), (-.62, -.42, .43), (-.90, -.50, .42), (-1.02, -.51, .41)], .036, TRIM, 9)]


def interior(parts):
    x, y, z = SEAT_AT
    # A dash as wide as the cab: dark, with the dials on a slanted board before the driver.
    parts += [box((0, 2.330, 1.560), (1.76, .300, .060), CABIN, .020, 2), box((0, 2.300, 1.420), (1.76, .200, .250), CABIN, .020, 2), box((.30, 2.190, 1.470), (.90, .012, .050), TRIM, .003, 1)]
    pod = Matrix.Translation((-x, 2.170, 1.510)) @ Matrix.Rotation(-.55, 4, "X")
    items = [box((0, .030, 0), (.620, .070, .190), TRIM, .010, 2)]
    for u, v, r in ((-.105, -.004, .062), (.020, .040, .028), (.092, .040, .028), (.020, -.040, .028), (.092, -.040, .028), (.180, .010, .036)):
        items += [turned([(-.002, r), (.003, r), (.0035, r * .93)], 12, RIM, (u, -.0060, v), (0, -1, 0)), turned([(.0016, r * .94), (.0016, 0)], 12, TIRE, (u, -.0060, v), (0, -1, 0)), badges.marked(2)(box)((u + r * .2, -.0084, v + r * .2), (r * .8, .0006, .003), PLATE, 0, 1, rot=(0, .8, 0))]
    for o in items:
        o.data.transform(pod)
    parts += items
    # The engine under its cover between the front seats, as far as the crew's bench.
    parts += [box((0, 1.420, 1.110), (.560, 1.160, .400), CABIN, .060, 3), box((0, 1.330, 1.330), (.36, .60, .050), TRIM, .020, 2), tube([(-.18, 1.70, 1.28), (-.20, 1.72, 1.50), (-.19, 1.70, 1.60)], .010, TRIM, 6), turned([(-.02, .014), (0, .022), (.018, .016), (.022, 0)], 10, TRIM, (-.19, 1.70, 1.60), (0, 0, 1))]
    for k, w in ((-x, .50), (x, .60)):
        parts += [box((k, y, z - .055), (w, .490, .140), SEAT, .045, 3, rot=(.05, 0, 0)), box((k, y - .285, z + .275), (w - .02, .120, .600), SEAT, .045, 3, rot=(.17, 0, 0)), box((k, y, z - .210), (w * .8, .380, .180), TRIM, .010, 1)]
    # The crew's bench along the back wall.
    parts += [box((0, .225, 1.300), (1.76, .400, .120), SEAT, .035, 2), box((0, .010, 1.560), (1.76, .070, .360), SEAT, .025, 2), box((0, .220, 1.080), (1.74, .330, .330), CABIN)]
    parts.append(tube([(-.84, 1.10, 1.92), (.84, 1.10, 1.92)], .014, RIM, 7))      # a rail to hold on to
    # A large wheel, nearly flat, on a steep column.
    m = Matrix.Translation((-x, y + .500, z + .320)) @ Matrix.Rotation(.50, 4, "X")
    items = [tube([(.235 * math.cos(a), .235 * math.sin(a), 0) for a in np.linspace(0, math.tau, 24, False)], .0145, TRIM, 5, True), turned([(-.40, .024), (-.080, .028), (-.060, .046), (-.010, .050), (.010, .040), (.014, 0)], 16, TRIM, (0, 0, 0), (0, 0, 1))]
    for s in SIDES:
        items.append(box((s * .125, .012, -.008), (.220, .062, .020), TRIM, .008, 2))
    items.append(tube([(.02, .02, -.100), (-.140, .060, -.070), (-.230, .075, -.050)], .0060, TRIM, 6))
    for o in items:
        o.data.transform(m)
    parts += items
    parts += looking_glass(2.180, 2.200, (0, 2.290))
    for s in SIDES:                 # sun visors
        parts.append(box((s * .48, 2.235, 2.270), (.46, .020, .130), SEAT, .006, 1, rot=(-.6, 0, 0)))


# --- Wheels ------------------------------------------------------------------------------------
TREAD = [(.076, .247), (.094, .264), (.1065, .305), (.1040, .345), (.090, .382), (.072, .3955), (.048, RADIUS), (.040, .390), (.030, RADIUS), (-.030, RADIUS), (-.040, .390), (-.048, RADIUS), (-.088, .384), (-.1065, .320), (-.092, .255)]


def wheel(rear_=False):
    """Pressed steel in the red of the body, with eight slots and six nuts. In front the disc bulges out as far as the tyre. Behind it is the same wheel
    turned around, its disc deep inside, and the second tyre stands next to it (the object `wheel_rear`)."""
    parts = [spin([(x, r, TIRE if i else None) for i, (x, r) in enumerate(TREAD)], 24)]
    if not rear_:
        disc = [(.100, .062, PAINT), (.106, .070, PAINT), (.107, .134, PAINT), (.101, .154, PAINT), (.052, .212, PAINT), (.050, .222, PAINT), (.074, .232, PAINT), (.0860, .241, RIM), (.0880, .249, RIM), (.076, .253, RIM)]
        parts.append(spin([(.100, .062, None)] + disc[1:], 24))
        parts += [spin([(.050, 0, None), (.050, .058, TRIM), (.100, .062, TRIM)], 16), spin([(.092, 0, None), (.090, .018, STEEL), (.078, .030, STEEL), (.050, .034, TRIM)], 10)]
        nuts, slot, away = (.107, .104), (.0785, .1835), (.756, .654)
    else:
        disc = [(-.052, .100, PAINT), (-.050, .148, PAINT), (-.062, .176, PAINT), (-.066, .196, PAINT), (-.040, .212, PAINT), (.040, .220, PAINT), (.070, .230, PAINT), (.0870, .244, PAINT), (.0870, .252, PAINT), (.074, .255, PAINT)]
        parts.append(spin([(-.052, .060, None)] + disc, 24))
        parts += [spin([(.034, 0, None), (.034, .040, STEEL), (.028, .056, STEEL), (.016, .066, STEEL), (-.052, .072, STEEL)], 14), spin([(-.150, .32, None), (-.165, RADIUS - .01, TIRE), (-.330, RADIUS - .01, TIRE), (-.345, .32, TIRE), (-.345, 0, TIRE)], 16)]
        nuts, slot, away = (-.050, .118), (-.0630, .185), (1, 0)
    for i in range(6):
        _, a, b = polar(0, nuts[1], (i + .5) * math.tau / 6)
        parts.append(spin([(nuts[0] + .018, 0, None), (nuts[0] + .018, .0115, STEEL), (nuts[0] - .004, .0130, STEEL)], 6, (a, b)))
    for i in range(8):
        t = i * math.tau / 8
        _, a, b = polar(0, slot[1], t)
        look = Vector((away[0], a / slot[1] * away[1], b / slot[1] * away[1]))
        parts.append(turned([(.0012, .0245), (.0012, 0)], 8, TIRE, (slot[0], a, b), look))
    if not rear_:
        parts.append(spin([(-.085, .27, None), (-.085, 0, TRIM)], 14))
    for o in parts:
        finish(o, 34)
    return join("wheel_rear" if rear_ else "wheel", parts)


# --- Light versions ------------------------------------------------------------------------------
def traffic(level_):
    far = level_ == "far"
    hull = cab_hull(level_)
    blacken(hull, lambda c, n, z: n.z < -.6)
    line = ARCH_F[::2] + ARCH_F[-1:] if far else ARCH_F[::4] + ARCH_F[-1:]
    cut(hull, tub([tuple(p[:2]) for p in line], .56))
    parts = [hull] + both([decal(hull, SIDE_R, corners(g, far), GLASS) for g in (GLASS_F, GLASS_R, GLASS_Q)])
    parts.append(decal(hull, FROM_FRONT, corners(SCREEN, far), GLASS))
    parts.append(decal(hull, FROM_FRONT, corners(MASK, far), TIRE))
    roof(parts, level_)
    # The body with its bright top.
    low = bay_hull(level_)
    blacken(low, lambda c, n, z: n.z < -.6)
    arch = ARCH_B[::2] + ARCH_B[-1:] if far else [ARCH_B[i] for i in (0, 3, 6, 10, 13)]
    cut(low, tub(arch, .62))
    parts += [low, upper(level_)]
    parts += [decal(low, FROM_BACK, box_of(-.505, .505, .665, 1.262), TRIM), box((0, tail(1.6) - .004, 1.735), (1.04, .020, .945), ALU)]
    if far:
        right = [decal(low, SIDE_R, [(y + .005, z), (y - .005, z), (y - .005, TOP - .01), (y + .005, TOP - .01)], TRIM, .004) for y, z in ((-2.03, .80), (-1.90, 1.05), (-1.088, 1.05), (-.352, .90))]
        right += [decal(low, SIDE_R, box_of(y0, y1, z - .022, z), RIM, .004) for y0, y1, z, _ in LOCKERS]
        right += [ribbon(Skin(hull), SIDE_R, [DOOR_F[i][:2] for i in (0, 5, 6, 7, 10, 12)] + [(2.255, 2.27), (1.553, 2.28)] + [DOOR_F[i][:2] for i in (16, 18, 0)], .012, TRIM, .005, step=.22, gap=.6), ribbon(Skin(hull), SIDE_R, [DOOR_R[i][:2] for i in (0, 1, 4, 5, 7)] + [(1.230, 2.28), (.415, 2.28)] + [DOOR_R[i][:2] for i in (12, 0)], .012, TRIM, .005, step=.22, gap=.6)]
        parts += both([o for o in right if o])
        parts.append(decal(low, FROM_BACK, box_of(.560, 1.045, .830, 1.925), ALU))
    # The inner tyres of the twins.
    parts += both([turned([(-.105, 0), (-.105, RADIUS - .01), (.105, RADIUS - .01), (.105, .26)], 10 if far else 7, TIRE, (.745, *put(0, -AXLE, RADIUS).yz), (1, 0, 0))])
    parts += both([turned([(0, 0), (0, .28), (.02, .28)], 8 if far else 6, TRIM, (TRACKS[0] - .100, *put(0, AXLE, RADIUS).yz), (1, 0, 0))])
    # Flares.
    outer, inner = (FLARE_O[::2], FLARE_I[::2]) if far else ([FLARE_O[i] for i in (0, 4, 8, 10)], [FLARE_I[i] for i in (0, 4, 8, 10)])
    rows = [[Vector((.97, *o)), Vector((1.032, *Vector(o).lerp(Vector(i), .3))), Vector((1.036, *i))] for o, i in zip(outer, inner)]
    right = [sheet(rows, PAINT, (-1, 0, 0))]
    right.append(sheet([[Vector((.985, *o)), Vector((.99, *i))] for o, i in zip(REAR_O[::3 if far else 7], REAR_I[::3 if far else 7])], PAINT, (-1, 0, 0)))
    # Lamps, mirrors, vanes.
    x0, x1, z0, z1 = LAMP_AT
    y = nose(.78, 1.0) + .002
    right += [box(((x0 + x1) / 2, y, (z0 + z1) / 2), (x1 - x0 + .02, .012, z1 - z0 + .02), LAMP), box((1.028, 2.420, 1.10), (.060, .060, .140), AMBER), box((1.028, 2.510, 1.382), (.030, .190, .335), TRIM, 0, rot=(0, 0, .68)),
              box(put(1.178, 2.300, 1.955), (.156, .045, .336), TRIM, 0, rot=(0, 0, -.42))]
    if far:
        a, b, c, e = put(.925, 2.185, 2.255), put(1.258, 2.325, 2.175), put(1.258, 2.325, 1.745), put(.945, 2.195, 1.690)
        right.append(tube([a, b, c, e], .010, TRIM, 3))
    right += [box((1.140, tail(1.25) - .040, 1.354), (.090, .075, .070), AMBER), box((1.140, tail(1.25) - .040, 1.212), (.090, .075, .214), TAIL)]
    top = lambda x_, y_: roof_at(x_ / (flank(min(y_, 2.21), 2.34) + .016), y_, True)
    c = top(.755, 2.035)
    right.append(turned([(-.01, .070), (.19, .052), (.215, 0)], 7 if far else 4, BEACON, c, (0, 0, 1)))
    right.append(box((.905, *put(0, 2.160, .555).yz), (.220, .400, .034), ALU))
    if far:
        right += [box((.900, *put(0, .450, .505).yz), (.230, .560, .030), ALU)]
        parts += [box((.555, 2.140, top(.555, 2.11).z + .135), (.16, .09, .16), RIM), sheet([[Vector((x_, nose(x_, z) + .004, z)) for z in (1.385, 1.486)] for x_ in (-.855, -.295)], RIM, (0, -1, 0)), sheet([[Vector((x_, nose(x_, z) + .004, z)) for z in (1.376, 1.494)] for x_ in (.335, .755)], PLATE, (0, -1, 0)),
                  sheet([[Vector((x_, nose(0, 1.1) + .006, z)) for x_, z in ((-.105, 1.105), (0, 1.242))], [Vector((x_, nose(0, 1.1) + .006, z)) for x_, z in ((0, .968), (.105, 1.105))]], RIM, (0, -1, 0))]
    parts += both(right)
    rack(parts, level_)
    y = tail(.62)
    parts += [front_bumper(level_), box((0, y - .050, .548), (2.360, .090, .180), PLATE), box((0, y - .205, .632), (2.250, .250, .030), ALU), box((.600, 2.628, .706), (.470, .030, .108), TIRE, 0, rot=(0, 0, -.075)), box((0, .35, .640), (.94, 4.00, .240), TRIM)]
    return tilted([p for p in parts if p])


def corners(outline, far):
    """A rounded outline with one point per corner, or two from closer by: those that lie furthest out."""
    pts = [Vector(p[:2]) for p in outline]
    ways = [(-1, -.3), (-.3, -1), (.3, -1), (1, -.3), (1, .3), (.3, 1), (-.3, 1), (-1, .3)] if far else [(-1, -1), (1, -1), (1, 1), (-1, 1)]
    size = Vector((max(p.x for p in pts) - min(p.x for p in pts), max(p.y for p in pts) - min(p.y for p in pts)))
    return [max(pts, key=lambda p: p.x / size.x * a + p.y / size.y * b) for a, b in ways]


def least_light(p):
    """The least value of the baked shade at a point: hollows light themselves, which the bake does not know (see Spec)."""
    r = math.hypot(p.y, p.z)
    if abs(p.x) < .36 and r < .256 and abs(p.y) < .3 and abs(p.z) < .3 and p.z < .3:      # the discs of the wheels
        return .62 if r > .20 else .72
    if p.y < -2.0 and abs(p.x) < .52 and .62 < p.z < 1.36:           # the pump in its bay
        return .42
    if p.y > 2.45 and .60 < abs(p.x) < .95 and .85 < p.z < 1.10:
        return .75
    if abs(p.x) > 1.05 and 1.2 < p.z < 1.65 and p.y < -.6:             # the dishes behind the lockers' handles
        return .74
    return 0


def build():
    parts, panes = [], []
    skin = cab(parts, panes)
    roof(parts)
    doors(parts, skin)
    flares(parts)
    steps(parts)
    nose_parts(parts, skin)
    on_the_roof(parts)
    own, lid = body(parts)
    rack(parts)
    rear(parts, own, lid)
    underneath(parts)
    interior(parts)
    parts = [p for p in parts if p]
    empty = [o.name for o in parts + panes if not o.data.polygons]
    if empty:
        raise RuntimeError(f"Parts without faces: {empty}")
    tilted(parts + panes)
    return done(parts, panes, wheel())


if __name__ == "__main__":
    run(Spec("jn90", AXLE, RADIUS, .213, TRACKS, .250, lambda p: True, lift=.016, far_only=traffic, disc=PAINT, far_glass=False, bright=least_light, extra=lambda: [wheel(True)]), build)
