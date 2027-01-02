"""Five-door economy car with a tailgate, the 1.1 GTL of 1978 to 1984. Run as in carkit.py.

Every outline below was measured in ten photos at once, with their cameras solved together. What makes the shape: a tall
cabin on a body that rises towards the tail, one crease along the whole side, a flat bonnet between round wings, a grey
frame around lamps and grille, a drip rail that steps down behind the doors, and a sloping tailgate with its hinges outside.
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import badges
from family import *
from seats import seating

# The real wheelbase is 48 mm longer on the right side, because the rear springs lie one behind the other. This is the mean.
AXLE, TRACK, RADIUS = 1.2125, .631, .270
FRONT, REAR = 1.664, -1.848
PLATE_TEXT = "472 DKB 75"
# The middle of the car in side view: tailgate, roof, windscreen, scuttle, bonnet.
CENTRE = Curve((REAR, .470), (-1.845, .490), (-1.826, .545), (-1.775, .680), (-1.715, .820), (-1.660, .930), (-1.628, .990), (-1.612, 1.012), (-1.588, 1.030), (-1.578, 1.055),
               (-1.518, 1.200), (-1.457, 1.345), (-1.440, 1.388), (-1.424, 1.420), (-1.38, 1.453), (-1.30, 1.480), (-1.15, 1.502), (-.90, 1.516), (-.60, 1.520), (-.30, 1.513),
               (-.05, 1.496), (.10, 1.476), (.20, 1.452), (.28, 1.422), (.325, 1.398), (.345, 1.378), (.420, 1.221), (.497, 1.055), (.512, 1.010), (.530, .958), (.550, .945),
               (.70, .931), (1.0, .905), (1.19, .885), (1.32, .858), (1.44, .834), (1.54, .800), (1.60, .775), (1.64, .751), (1.655, .733), (FRONT, .705))
# The side rises towards the tail: its lower edge, the crease and the foot of the windows.
BOTTOM = Curve((REAR, .402), (-1.60, .400), (-1.52, .372), (-.95, .346), (-.77, .342), (.04, .298), (.60, .285), (.76, .282), (1.50, .340), (FRONT, .372))
CREASE = Curve((-1.80, .824), (-1.68, .822), (-.91, .811), (-.29, .788), (.60, .756), (1.54, .703), (FRONT, .694))
BELT = Curve((-1.50, .988), (-.95, .974), (-.30, .955), (.42, .938), (.60, .930), (1.60, .870))
# How far the sides turn in at both ends.
AFT = Curve((-1.81, .215), (-1.77, .180), (-1.72, .148), (-1.66, .114), (-1.60, .084), (-1.55, .063), (-1.50, .045), (-1.45, .029), (-1.40, .018), (-1.32, .006), (-1.22, 0), (0, 0))
FORE = Curve((0, 0), (1.25, 0), (1.40, .006), (1.48, .018), (1.54, .040), (1.58, .065), (1.61, .100), (1.63, .136))


def inwards(y):
    return AFT(y + .040 * smooth(-1.56, -1.70, y)) + FORE(y - .036 * smooth(1.35, FRONT, y))


def side(half):
    """Half the width at a feature line, narrower at both ends."""
    return lambda y: half - inwards(y)


def above(curve, d):
    return lambda y: curve(y) + d


def step(y):
    """The crease stands out 4 mm, and runs out in a point on the front wing and at the tailgate."""
    return .004 * smooth(1.54, 1.10, y) * smooth(-1.795, -1.72, y)


def flank(height):
    """The lower side is widest at the foot of the doors, whatever the height of its edge."""
    return lambda y: WIDEST(height(y)) - inwards(y)


WIDEST = Curve((.30, .742), (.34, .745), (.38, .746), (.44, .7435), (.50, .739), (.55, .734), (.60, .7285))
LINES = [Line(BOTTOM, side(.712), 1), Line(above(BOTTOM, .012), side(.730), 1), Line(above(BOTTOM, .040), flank(above(BOTTOM, .040)), 2), Line(above(BOTTOM, .100), flank(above(BOTTOM, .100)), 2),
         Line(lambda y: max(.500, BOTTOM(y) + .14), flank(lambda y: max(.500, BOTTOM(y) + .14)), 2), Line(.600, side(.7285), 2), Line(lambda y: min(.690, CREASE(y) - .035), side(.7195), 2),
         Line(above(CREASE, -.010), side(.7125), 1, True), Line(above(CREASE, .002), lambda y: .7120 + step(y) - inwards(y), 2, True),
         Line(above(CREASE, .040), side(.7010), 2), Line(lambda y: (CREASE(y) + BELT(y)) / 2 + .014, side(.6770), 2), Line(above(BELT, -.024), side(.6460), 2),
         Line(BELT, side(.6300), 2), Line(above(BELT, .024), side(.6210), 3), Line(1.16, side(.5930), 3), Line(1.36, side(.5625), 2), Line(1.50, side(.5410), 1)]
# The bow of the windscreen: how far its sides lie behind the middle, per square metre of width.
BOW = Curve((.10, 0), (.20, .16), (.27, .20), (.35, .19), (.41, .15), (.445, .12), (.475, .08), (.53, .04), (.56, 0))


def top(x, y):
    a = abs(x)
    z = CENTRE(y + BOW(y) * x * x)
    roof = smooth(.44, .26, y) * smooth(-1.50, -1.38, y)
    z -= roof * (.10 * x * x + .35 * x ** 4)
    # A slight dip in the middle of both ends, so that the end panels are closed below it (`valley`): their rows across a flat top collapse.
    z -= .0008 * smooth(.09, 0, a) * (smooth(REAR + .024, REAR + .003, y) + smooth(FRONT - .024, FRONT - .003, y))
    z -= .005 * smooth(.375, .405, a) * smooth(.02, -.10, y) * smooth(-1.30, -1.16, y)
    # The middle of the bonnet is raised, with a round front end behind the grille and a narrow spine along its middle.
    hood = smooth(.545, .600, y)
    if hood:
        q = ((a / (.285 + .06 * smooth(.80, .55, y))) ** 6 + (max(y - .9, 0) / .640) ** 6) ** (1 / 6)
        z -= hood * (.0075 * smooth(.955, 1.045, q) + .0030 * smooth(.034, .046, a + .03 * smooth(1.28, 1.44, y)) * smooth(1.045, .955, q) + .010 * x * x)
    return z


def corner(y):
    return .052 - .018 * smooth(.20, .30, y) * smooth(.60, .52, y) + .010 * smooth(1.2, 1.5, y)


def warp(x, y, z):
    f, b = smooth(1.35, FRONT, y), smooth(-1.56, -1.70, y)
    y -= f * (.10 * x * x + .035 * smooth(.530, .470, z) + .030 * smooth(.470, .400, z))
    y += b * (.14 * x * x + .040 * smooth(.460, .410, z))
    return x, y, z


STATIONS = [*np.linspace(REAR, -1.66, 16), *np.linspace(-1.645, -1.565, 8), *np.linspace(-1.545, -1.40, 11), *np.linspace(-1.36, -.95, 9), *np.linspace(-.86, .12, 12),
            *np.linspace(.17, .56, 38), *np.linspace(.585, 1.38, 22), *np.linspace(1.41, FRONT, 18)]
COACH = Coach(STATIONS, LINES, top, corner, [0, .05, .11, .18, .25, .30, .36, .42, .46, .50, .54, .60, .72, .85, .925, .955, 1], warp, .020, .016)
COACH.cols, COACH.valley = {None: 9, "far": 0, "tiny": 0}, True

ARCH_F = smooth_line([(1.592, .34), (1.562, .420), (1.507, .492), (1.442, .555), (1.366, .602), (1.285, .625), (1.200, .629), (1.115, .616), (1.036, .585),
                      (.968, .535), (.918, .475), (.885, .415), (.843, .335), (.806, .295), (.790, .25)], 3)
ARCH_B = smooth_line([(-.826, .31), (-.842, .350), (-.870, .386), (-.893, .450), (-.936, .510), (-1.002, .548), (-1.100, .567), (-1.240, .573), (-1.370, .570),
                      (-1.462, .552), (-1.530, .510), (-1.580, .455), (-1.612, .39)], 3)

GLASS_LINES = [[(.450, .938, .055), (.306, 1.182, .3), (.205, 1.320, .070), (-.05, 1.345, .3), (-.258, 1.356, .045), (-.262, 1.160, .3), (-.250, .963, .045)],
               [(-.318, .968, .045), (-.336, 1.361, .050), (-.62, 1.373, .3), (-.956, 1.370, .075), (-.952, 1.170, .3), (-.902, .986, .055)],
               [(-1.003, .991, .055), (-1.022, 1.130, .3), (-1.062, 1.346, .065), (-1.200, 1.350, .3), (-1.318, 1.350, .070), (-1.376, 1.180, .3), (-1.428, 1.002, .070)]]
SCREEN = mirror_x([(0, 1.386, .5), (.30, 1.378, .3), (.506, 1.353, .100), (.540, 1.200, .3), (.558, 1.033, .095), (.30, 1.047, .3), (0, 1.054, .5)])
BACKLIGHT = mirror_x([(0, 1.349, .5), (.24, 1.346, .3), (.372, 1.334, .065), (.394, 1.056, .065), (.24, 1.050, .3), (0, 1.048, .5)])
# The shut line of the tailgate, from its foot up the right side to the middle.
GATE = [(.495, .503), (.493, .700), (.489, .800), (.474, .900), (.472, 1.020), (.466, 1.200), (.456, 1.290), (.425, 1.352), (.33, 1.384), (0, 1.396)]
RECESS = [(-.243, .588), (.243, .588), (.238, .902), (-.238, .902)]
FRAME, LOWEST, HIGHEST = .535, .512, .745    # the grey frame around lamps and grille: half width, foot, top
OPEN, OPEN_LOW, OPEN_HIGH = .312, .533, .692  # the grille in it
LAMP_AT, LAMP_R = (.413, .612), .067
TAIL_LAMP = [(.501, .640), (.500, .735), (.514, .768), (.541, .779), (.566, .768), (.582, .730), (.576, .650), (.564, .600), (.540, .576), (.516, .592)]
HANDLES = ((-.176, .874), (-.812, .887))
FRONT_WING, SPLIT, REAR_EDGE = .597, -.284, -.826   # shut lines at the height of the grey panels

# The drip rail from the foot of the windscreen pillar to the roof.
RAIL_CAB = [(.514, .955), (.476, 1.000), (.426, 1.065), (.384, 1.120), (.345, 1.180), (.305, 1.240), (.255, 1.292), (.200, 1.332), (.130, 1.364), (.060, 1.386)]

# Looks at the rear corner on the right.
CORNER = Frame((.6, -1.6, 0), (1, 1, 0), (-1, 1, 0))

FAMILY = Family(COACH, (ARCH_F, ARCH_B), GLASS_LINES, SCREEN, BACKLIGHT, (-1.40, .46, .375, (-.86, .630)), inner=.50, seal=(.022, .026), round_glass=.05, lip=(.0045, .026))


def across(pts):
    """Completes an open line that is given from the right to the middle."""
    return list(pts) + [(-p[0], p[1]) for p in pts[-2::-1]]


def nose_y(x, z):
    """Where the grey frame's face stands."""
    return FRONT - .006 - .10 * x * x


def frame_line(half, low, high, r, edge=8, turn=8):
    """A rectangle with round corners and points along its edges, seen from the front."""
    out = []
    c = [(-half, low), (half, low), (half, high), (-half, high)]
    for i, p in enumerate(c):
        a, b, d = Vector(c[i - 1]), Vector(p), Vector(c[(i + 1) % 4])
        out += bend(a, b, d, r, turn)
        q, e = b + (d - b).normalized() * r, d + (b - d).normalized() * r
        n = edge if i % 2 == 0 else 2
        out += [q.lerp(e, k / n) for k in range(1, n)]
    return out


def loft(loops, material):
    """A surface through closed outlines of equally many points, seen from the front: each is (outline, how far ahead of the frame's face)."""
    n = len(loops[0][0])
    vs = [(p.x, nose_y(p.x, p.y) + d, p.y) for line, d in loops for p in line]
    fs = [[k * n + i, k * n + (i + 1) % n, (k + 1) * n + (i + 1) % n, (k + 1) * n + i] for k in range(len(loops) - 1) for i in range(n)]
    o = make("loft", vs, fs, material)
    if sum(p.normal.y * p.area for p in o.data.polygons) < 0:
        o.data.flip_normals()
    return o


def slab(point, outline, depth, material, step=.07, foot=-.006, edge=.0):
    """A flat piece with the given outline standing on the skin. edge: how far its face is smaller, for a bevel."""
    v, f, n = fill(outline, step)
    m = len(v)
    mid = sum((Vector(p) for p in v), Vector((0, 0))) / m
    vs = [point(*(Vector(p) - (Vector(p) - mid).normalized() * (edge if i < n else 0)), depth) for i, p in enumerate(v)]
    vs += [point(*p, max(depth - edge, foot + .001)) for p in v[:n]] + [point(*p, foot) for p in v[:n]]
    fs = [list(t) for t in f] + [[a + i, a + (i + 1) % n, b + (i + 1) % n, b + i] for a, b in ((0, m), (m, m + n)) for i in range(n)]
    o = solid(make("slab", vs, fs, material))
    look = Vector(point(*mid, 0)) - Vector(point(*mid, .05))
    if sum(p.normal.dot(look) * p.area for p in o.data.polygons[:len(f)]) > 0:
        o.data.flip_normals()
    return o


def side_pocket(skin, y, z):
    """The hollow behind a door handle, deeper at the front where the fingers go in."""
    line = rounded([(y - .120, z - .030, .026), (y + .092, z - .030, .010), (y + .120, z + .034, .010), (y - .120, z + .034, .026)], .02)
    return both([pocket(skin, SIDE_R, line, .013, PAINT, .03, draft=.010, lift=.002)])


def front_openings(skin):
    ring = rounded(mirror_x([(0, HIGHEST - .010), (FRAME - .012, HIGHEST - .010, .075), (FRAME - .012, LOWEST + .010, .075), (0, LOWEST + .010)]), .075)
    cuts = [pocket(skin, FROM_FRONT, ring, .045, TRIM, .06)]
    # Louvres of the lower air intake.
    cuts += [pocket(skin, FROM_FRONT, rounded([(s * .008, .440), (s * .204, .440), (s * .206, .498), (s * .008, .498)], .004), .030, TRIM, .04) for s in SIDES]
    return cuts


def openings(skin):
    cuts = front_openings(skin)
    cuts.append(pocket(skin, FROM_BACK, rounded(RECESS, .040), lambda p: .016 + .012 * smooth(.62, .88, p[1]), PAINT, .05, draft=.016, lift=.002))
    for y, z in HANDLES:
        cuts += side_pocket(skin, y, z)
    return cuts


def cab(skin):
    """What the right side has as far as the rear edge of the front door, on the van too: a bent post in the window and the shut lines."""
    right = [ribbon(skin, SIDE_R, smooth_line([(-.108, 1.346), (-.055, 1.290), (-.012, 1.225), (.030, 1.100), (.050, .950)], 4), .017, TRIM, -.002, crown=.006)]
    front = [(.530, .925), (.552, .895), (.572, .832), (.594, .765), (.605, .700), (.607, .520), (.599, .400), (.588, .312)]
    middle = [(-.292, 1.385), (-.296, 1.20), (-.295, .956), (-.287, .900), (-.281, .800), (-.279, .600), (-.284, .400), (-.288, .345)]
    right += [seam(skin, SIDE_R, line, .0050) for line in (front, middle)]
    # The front wing ends in a slanted joint.
    right.append(seam(skin, SIDE_R, [(.545, .930), (.572, .890), (.618, .830), (.670, .762), (.700, .720), (.780, .600), (.862, .432)], .0042))
    return right


def shell(parts, panes):
    skin = FAMILY.shell(parts, panes, openings)
    right = cab(skin)
    # The edge of the sliding pane in the rear door.
    right += [ribbon(skin, SIDE_R, [(-.638, 1.368), (-.642, .977)], .018, TRIM, -.002, crown=.006), ribbon(skin, SIDE_R, [(-.638, 1.366), (-.642, .980)], .005, RIM, .0045)]
    rear = [(-.840, 1.392), (-.905, 1.382), (-.957, 1.350), (-.987, 1.290), (-.990, 1.175), (-.958, .990), (-.946, .950), (-.920, .830), (-.905, .790), (-.868, .660), (-.838, .480), (-.826, .372)]
    right.append(seam(skin, SIDE_R, rear, .0050))
    right.append(seam(skin, SIDE_R, [(.592, .322), (-.284, .368), (-.826, .392)], .0040, n=0))
    # The roof and the rear wing meet in the crease.
    right += [ribbon(skin, SIDE_R, [(y, CREASE(y) - .003) for y in np.linspace(-.915, -1.46, 8)], .0048, TRIM, .0016, step=.03),
              ribbon(skin, CORNER, [(u, CREASE(-1.46) - .003 + .003 * smooth(.16, -.10, u)) for u in np.linspace(.166, -.146, 12)], .0048, TRIM, .0016, step=.02)]
    # The drip rail: a lip in the colour of the car with a bright edge, from the foot of the windscreen pillar to the tail.
    rail = RAIL_CAB + [(0, 1.397), (-.30, 1.408), (-.60, 1.414), (-.80, 1.412), (-.900, 1.399),
            (-.985, 1.384), (-1.10, 1.378), (-1.34, 1.377), (-1.42, 1.378)]
    rail = smooth_line(rail, 5)
    right += [strip(skin, SIDE_R, rail, .013, .012, PAINT, .03), strip(skin, SIDE_R, rail, .0045, .0145, RIM, .03)]
    # Grey ribbed panels along the foot of the doors and the front wing.
    foot = Curve((-.84, .411), (-.284, .387), (.60, .350), (.84, .338))
    for a, b, r in ((.846, FRONT_WING + .012, (.050, .008)), (FRONT_WING - .014, SPLIT + .012, (.008, .008)), (SPLIT - .012, REAR_EDGE + .008, (.008, .030))):
        n = max(2, int((a - b) / .12))
        ys = np.linspace(a, b, n + 1)
        line = [(y, foot(y)) for y in ys] + [(y, foot(y) + .114) for y in ys[::-1]]
        line = [(*p, r[0] if i in (0, 2 * n + 1) else r[1] if i in (n, n + 1) else .001) for i, p in enumerate(line)]
        right.append(slab(on(skin, SIDE_R), rounded(line, .008, 4), .0105, ENAMEL, .09, edge=.0035))
        for k in range(6):
            in0, in1 = [max(.012, q * (.75 if k in (0, 5) else .35)) for q in r]
            right.append(ribbon(skin, SIDE_R, [(y, foot(y) + .0185 + .0155 * k) for y in np.linspace(a - in0, b + in1, n + 1)], .0042, PLASTIC, .0112, step=.12))
    for y, z in HANDLES:
        right += handle(skin, y, z)
    parts += both(right)
    # The rail across the tail, with the tips standing out at the corners.
    over = smooth_line(across([(.505, 1.379), (.470, 1.386), (.420, 1.399), (.350, 1.407), (.20, 1.412), (0, 1.414)]), 4)
    parts += [strip(skin, FROM_BACK, over, .015, .024, PAINT, .04), strip(skin, FROM_BACK, over, .0050, .0265, RIM, .04)]
    nose(parts, skin)
    # Tailgate.
    parts.append(ribbon(skin, FROM_BACK, smooth_line(across(GATE), 5), .0055, TRIM, .0012, step=.02))
    parts.append(ribbon(skin, FROM_BACK, [(-.495, .503), (.495, .503)], .009, TRIM, .0012, step=.05))
    p, nor, _ = SIDE_R.shoot(skin, (-1.622, .764))
    parts += filler_cap(p, nor)
    return skin


def filler_cap(p, nor):
    return [turned([(-.012, .041), (.004, .041), (.007, .037), (.007, .033), (.020, .031), (.023, .026), (.023, 0)], 22, TRIM, p, nor), turned([(.022, .009), (.0255, .008), (.026, 0)], 10, RIM, p, nor)]


def nose(parts, skin):
    # Bonnet: straight joints beside the wings, which turn down next to the grey frame.
    lid = [(.598, .545), (.590, .80), (.586, 1.10), (.584, 1.36), (.583, 1.50), (.584, 1.575), (.584, 1.612)]
    parts += both([seam(skin, FROM_TOP, lid, .0052)])
    parts += both([seam(skin, FROM_FRONT, [(.585, .770), (.585, .720), (.581, .650), (.573, .590), (.560, .530), (.548, .480), (.545, .420)], .0052)])
    parts.append(seam(skin, FROM_TOP, across([(.598, .541), (.44, .550), (.30, .553), (0, .553)]), .0046))
    # Air inlet of the heater in the scuttle, with fine slats.
    vent = rounded(mirror_x([(0, 1.013), (.312, 1.006, .006), (.292, .957, .006), (0, .962)]), .006)
    ahead = on(skin, FROM_FRONT)
    parts.append(slab(ahead, vent, .007, TRIM, .08, edge=.002))
    for z in np.linspace(.966, 1.002, 5):
        parts.append(tube([ahead(x, z - .02 * x * x, .009) for x in np.linspace(-.285, .285, 9)], .0021, PLASTIC, 4))
    parts += wipers(ahead)


def wipers(ahead):
    """Two arms that rest on the right, each with its blade lying along it."""
    out = []
    for x0, z0, x1, z1 in ((.165, 1.046, .500, 1.195), (-.155, 1.046, .205, 1.238)):
        at = lambda t, side=0: (x0 + (x1 - x0) * t - side * (z1 - z0), z0 + (z1 - z0) * t + side * (x1 - x0))
        out += [turned([(0, .011), (.014, .010), (.018, 0)], 10, TRIM, ahead(x0, z0, 0), (0, .8, .5)), tube([ahead(*at(0), .012), ahead(*at(.25), .022), ahead(*at(.62, .02), .020)], .0048, TRIM, 5)]
        out.append(tube([ahead(*at(t, .02), .011) for t in np.linspace(.28, 1, 8)], .0050, TRIM, 5))
    return out


def handle(skin, y, z):
    """A grey lever that turns on a round button at its rear end, in front of the hollow."""
    p, nor, _ = SIDE_R.shoot(skin, (y, z))
    q = SIDE_R.shoot(skin, (y - .088, z + .003))[0]
    lever = box(p + nor * .017 + Vector((0, .004, .0)), (.012, .176, .024), ENAMEL, .006, 2, rot=(.03, 0, .035), taper=(1, .93))
    return [lever, turned([(-.010, .022), (.010, .022), (.020, .019), (.023, .012), (.023, 0)], 16, ENAMEL, q, nor), turned([(.022, .008), (.025, .007), (.025, 0)], 10, RIM, q, nor)]


def louvres(ahead, material, zs):
    """Thin blades across both halves of the lower intake."""
    return [tube([ahead(s * x, z, -.006) for x in (.008, .075, .14, .205)], .0045, material, 4) for z in zs for s in SIDES]


def face(parts, skin, colour=ENAMEL, bright=None):
    """Lamps and grille in their frame. bright: another material for its raised edge."""
    # A narrow raised edge, a flat face for the lamps and a step into the grille.
    rim = lambda d: frame_line(FRAME - d, LOWEST + d, HIGHEST - d, .085 - d)
    mouth = lambda d: frame_line(OPEN + d, OPEN_LOW - d, OPEN_HIGH + d, .006 + d)
    loops = [(rim(0), -.050), (rim(0), .003), (rim(.0025), .0075), (rim(.0065), .0085), (rim(.0105), .0065), (rim(.012), -.001), (mouth(.003), -.001), (mouth(0), -.004), (mouth(0), -.034)]
    parts += [loft(loops[:6], bright), loft(loops[5:], colour)] if bright is not None else [loft(loops, colour)]
    for z in np.linspace(OPEN_LOW + .012, OPEN_HIGH - .012, 8):
        parts.append(tube([(x, nose_y(x, z) - .012, z) for x in np.linspace(-OPEN, OPEN, 9)], .0030, colour, 4))
    for x in np.linspace(-OPEN + .040, OPEN - .040, 9):
        parts.append(tube([(x, nose_y(x, 0) - .015, z) for z in (OPEN_LOW, OPEN_HIGH)], .0028, colour, 4))
    parts += badges.lozenge(badges.Place((0, nose_y(0, 0) - .006, .614), (0, 1, 0)), .066)
    x, z = LAMP_AT
    parts += both(round_lamp((x, nose_y(x, z) + .003, z), LAMP_R, LAMP, RIM, .017, 11, .005, (.05, 1, .01)))
    ahead = on(skin, FROM_FRONT)
    parts += louvres(ahead, PAINT, (.452, .464, .476, .488))
    # Lamps for turning (outside) and for the side.
    right = [slab(ahead, rounded([(.440, .431), (.572, .431), (.572, .499), (.440, .499)], .008), .012, TRIM, .06)]
    for x0, x1, m in ((.445, .503, PLATE), (.506, .567, AMBER)):
        right.append(quad_lens(lambda u, v, d: ahead(u, v, d + .013), box_of(x0, x1, .436, .494), m, .010, 4, 4, 8))
    parts += both(right)


def clip(outline, low, high):
    """The part of an outline between two heights."""
    for z, s in ((low, 1), (high, -1)):
        out = []
        for a, b in zip(outline, outline[1:] + outline[:1]):
            p, q = (a[1] - z) * s, (b[1] - z) * s
            if p >= 0:
                out.append(a)
            if (p > 0) != (q > 0) and abs(p - q) > 1e-9:
                out.append(a.lerp(b, p / (p - q)))
        outline = out
    return outline


def tail_lamp(back, face_y, shift=(0, 0), colours=(TAIL, AMBER, TAIL)):
    """A tall lens that grows out of the sloping corner. face_y(p): where its face stands, nearly upright. colours: from below."""
    line = [p + Vector(shift) for p in smooth_line([Vector(p) for p in TAIL_LAMP + TAIL_LAMP[:1]], 4)[:-1]]
    out = [slab(back, [p + (p - Vector((.541, .680)) - Vector(shift)).normalized() * .007 for p in line], .006, TRIM, .05)]
    for low, high, m in zip((.55, .6400, .7080), (.6385, .7065, .79), colours):
        o = clip(line, low + shift[1], high + shift[1])
        n, mid = len(o), sum(o, Vector((0, 0))) / len(o)
        loops = [[back(*p, .002) for p in o], [Vector((p.x, face_y(p) + .012, p.y)) for p in o]]
        for share, d in ((.96, .006), (.86, .002), (.60, .0), (.30, -.001)):
            loops.append([Vector((p.x, face_y(p) + d, p.y)) for p in [mid.lerp(p, share) for p in o]])
        vs = [v for ring_ in loops for v in ring_] + [Vector((mid.x, face_y(mid) - .001, mid.y))]
        fs = [[k * n + i, k * n + (i + 1) % n, (k + 1) * n + (i + 1) % n, (k + 1) * n + i] for k in range(5) for i in range(n)] + [[5 * n + i, 5 * n + (i + 1) % n, 6 * n] for i in range(n)]
        lens = make("lens", vs, fs, m)
        if sum(p.normal.y * p.area for p in lens.data.polygons) > 0:
            lens.data.flip_normals()
        out.append(lens)
    return out


def square_plate(parts, back, z, lamp, lean):
    """A square plate in the hollow, lit from above."""
    c = back(0, z, 0) + Vector((0, .008, 0))
    top_, low = PLATE_TEXT.split(" ", 1)
    plate = [box((0, 0, 0), (.290, .010, .200), TRIM, .004, 1), lettering(top_, Vector((0, -.0062, .046)), True, PLATE, .100), lettering(low, Vector((0, -.0062, -.046)), True, PLATE, min(.088, .44 / len(low)))]
    for o in plate:
        o.data.transform(Matrix.Translation(c) @ Matrix.Rotation(lean, 4, "X"))
    parts += plate
    at = back(0, lamp, 0)
    parts += [box(at + Vector((0, .002, 0)), (.078, .052, .024), TRIM, .006, 2, rot=(lean, 0, 0)), box(at + Vector((0, -.006, -.013)), (.056, .026, .004), LAMP, .001, 1, rot=(lean, 0, 0))]


def tail(parts, skin):
    back = on(skin, FROM_BACK)
    parts += both(tail_lamp(back, lambda p: -1.772 - .030 * (.76 - p[1]) / .17 + .54 * max(p[0] - .545, 0)))
    square_plate(parts, back, .700, .850, -.36)
    # The handle at the foot of the tailgate, and the two hinges on the rail.
    p, nor, _ = FROM_BACK.shoot(skin, (0, .546))
    parts += [turned([(-.004, .020), (.004, .019), (.008, .012), (.020, .011), (.022, 0)], 16, CHROME, p, nor), box(p + nor * .024 + Vector((0, 0, -.004)), (.024, .012, .052), CHROME, .005, 2, rot=(-.36, 0, 0))]
    for s in SIDES:
        a = back(s * .368, 1.404, .024)
        parts += [box(a + Vector((0, .010, -.018)), (.044, .030, .066), PAINT, .010, 3, rot=(-.30, 0, 0)), box(a + Vector((0, .024, .012)), (.044, .050, .014), PAINT, .006, 2, rot=(.35, 0, 0))]
    parts += badges.label(badges.spot(skin, FROM_BACK, (-.318, .930), True), .216, .026, "RENAULT 4 GTL", PLATE, TRIM, .0150, .188)


PLAN_F = [(.708, 1.552), (.711, 1.585), (.702, 1.622), (.668, 1.657), (.580, 1.683), (.400, 1.700), (.200, 1.710), (0, 1.713)]
PLAN_B = [(.698, -1.640), (.700, -1.700), (.686, -1.748), (.648, -1.788), (.560, -1.826), (.400, -1.858), (.200, -1.878), (0, -1.884)]


def bumper(front, level=None):
    """A pressed blade with a round face, open at the back."""
    half, low, high = (PLAN_F, .310, .394) if front else (PLAN_B, .412, .498)
    if level:
        half = [half[i] for i in ((0, 2, 4, 7) if level == "far" else (0, 3, 7))]
        return wrap(plan(half, 0), [(high - .004, .050), (high - .006, .004), (low + .006, .004), (low + .004, .050)], ENAMEL)
    path = plan(half, 4)
    long = [0]
    for a, b in zip(path, path[1:]):
        long.append(long[-1] + (b - a).length)
    mid = (low + high) / 2

    def profile(p, i, n):
        # Both ends close in a round tip.
        t = min(1, min(long[i], long[-1] - long[i]) / .040 + .06)
        k = math.sqrt(1 - (1 - t) ** 2)
        return [(mid + (z - mid) * k, d) for z, d in ((high - .004, .050), (high, .020), (high - .003, .010), (high - .012, .003), (high - .028, 0),
                                                      (low + .032, 0), (low + .014, .003), (low + .004, .010), (low, .020), (low + .004, .050))]
    return wrap(path, profile, ENAMEL)


def bumpers(parts, ends=(True, False)):
    for front in ends:
        beam = bumper(front)
        parts.append(beam)
        skin, frame = Skin(beam), FROM_FRONT if front else FROM_BACK
        f, s = on(skin, frame), 1 if front else -1
        z = .352 if front else .455
        for k in SIDES:
            # Black rubber horns, and a bolt near each end.
            y = f(k * .297, z, 0).y
            parts.append(box((k * .297, y - s * .012, z), (.044, .070, .134), TRIM, .012, 3))
            q, nor, _ = frame.shoot(skin, (k * .560, z + .004))
            parts.append(turned([(-.002, .010), (.003, .009), (.005, 0)], 12, RIM, q, nor))
        parts += [box((k * .297, 1.62 if front else -1.74, z), (.040, .16 if front else .24, .040), TRIM) for k in SIDES]
    parts += number_plate(Vector((0, 1.722, .352)), False, TRIM, PLATE, (.470, .092), label=PLATE_TEXT)
    if False in ends:   # the exhaust pipe on the left
        parts.append(tube([(-.39, -1.27, .382), (-.40, -1.40, .300), (-.47, -1.62, .318), (-.49, -1.80, .310)], .017, PLASTIC, 10))


def interior(parts):
    seating(parts, .300, -.170, .505, -.830)
    FAMILY.beside_wheels(parts)
    parts += [box((0, .400, .880), (1.12, .22, .15), CABIN, .040, 3), box((-.300, .318, .950), (.40, .16, .085), TRIM, .024, 3), box((0, .300, .800), (1.02, .10, .030), TRIM, .010, 2),
              box((0, -.19, .384), (1.36, 1.26, .02), CABIN), box((0, -1.24, .640), (1.12, .48, .02), CABIN),
              tube([(0, .33, .845), (0, .13, .850)], .008, CHROME), turned([(-.020, .012), (-.010, .023), (.012, .022), (.020, 0)], 12, TRIM, (0, .125, .850), (0, -1, 0))]
    parts += looking_glass(.265, 1.325, (0, 1.375))


def mirrors(round_=3):
    right = [tube([(.640, .405, .918), (.668, .402, .940), (.690, .398, .965)], .011, TRIM, 7), box((.742, .392, .992), (.150, .052, .104), TRIM, .016, round_, rot=(0, 0, -.12)),
             box((.738, .3645, .992), (.130, .004, .086), REFLECTOR, .002, 1, rot=(0, 0, -.12))]
    return both(right)


def wheel():
    w = .0675
    tire = [(.050, .178), (.063, .190), (w, .211), (.0655, .232), (.060, .250), (.052, .261), (.045, .267), (.033, RADIUS), (.031, .262), (.025, .262), (.023, RADIUS)]
    parts = [spin([(x, r, TIRE if i else None) for i, (x, r) in enumerate(tire + [(-x, r) for x, r in reversed(tire)])], 24),
             # A domed middle with a dark cap, and a flat ring with ten oval holes.
             spin([(.064, 0, None), (.064, .025, TRIM), (.058, .033, TRIM), (.050, .036, RIM), (.045, .056, RIM), (.034, .082, RIM), (.026, .096, RIM)], 30),
             vents(.026, .096, .134, 10, .40, RIM, .42),
             spin([(.026, .134, None), (.022, .147, RIM), (.030, .155, RIM), (.052, .161, RIM), (.059, .170, RIM), (.055, .180, RIM), (-.055, .177, TRIM), (-.055, 0, TRIM)], 30)]
    for i in range(3):
        _, y, z = polar(0, .062, i * math.tau / 3 + .5)
        parts.append(spin([(.058, 0, None), (.057, .009, TRIM), (.036, .012, TRIM)], 6, (y, z)))
    for o in parts:
        finish(o, 34)
    return join("wheel", parts)


def light_nose(parts, hull, level, colour):
    """Frame, grille and lamps of the light versions. Returns what the right side has, to be mirrored."""
    k = 3 if level == "far" else 1
    parts.append(decal(hull, FROM_FRONT, rounded(mirror_x([(0, HIGHEST), (FRAME, HIGHEST), (FRAME, LOWEST), (0, LOWEST)]), .075, k), colour, .005))
    parts.append(decal(hull, FROM_FRONT, box_of(-OPEN, OPEN, OPEN_LOW, OPEN_HIGH), TRIM, .009))
    x, z = LAMP_AT
    n = 9 if level == "far" else 6
    lamp = [(x + (LAMP_R + .004) * math.cos(t), z + (LAMP_R + .004) * math.sin(t)) for t in np.linspace(0, math.tau, n, False)]
    right = [decal(hull, FROM_FRONT, lamp, LAMP, .010), decal(hull, FROM_FRONT, box_of(.445, .567, .436, .496), AMBER, .006)]
    if level == "far":
        for z in np.linspace(OPEN_LOW + .025, OPEN_HIGH - .025, 4):
            parts.append(decal(hull, FROM_FRONT, box_of(-OPEN, OPEN, z - .006, z + .006), PLASTIC if colour == TRIM else colour, .012))
        parts.append(decal(hull, FROM_FRONT, mirror_x([(0, 1.013), (.312, 1.006), (.292, .957), (0, .962)]), TRIM, .006))
        right.append(box((.742, .392, .992), (.150, .052, .104), TRIM))
    return right


def traffic(level):
    if level == "far":
        stations = [REAR, -1.80, -1.72, -1.612, -1.578, -1.457, -1.40, -1.22, -.80, -.20, .16, .30, .50, .55, .90, 1.36, 1.53, 1.62, FRONT]
    else:
        stations = [REAR, -1.72, -1.60, -1.440, -1.25, -.40, .20, .34, .54, 1.30, 1.54, FRONT]
    parts, hull = FAMILY.light(level, stations)
    right = light_nose(parts, hull, level, ENAMEL)
    for low, high, m in ((.57, .640, TAIL), (.640, .707, AMBER), (.707, .782, TAIL)) if level == "far" else ((.57, .782, TAIL),):
        right.append(decal(hull, FROM_BACK, box_of(.500, .580, low, high), m, .012))
    foot = lambda y: .350 + (.60 - y) * .043
    right.append(decal(hull, SIDE_R, [(.846, foot(.846)), (-.822, foot(-.822)), (-.822, foot(-.822) + .114), (.846, foot(.846) + .114)], ENAMEL, .007))
    if level == "tiny":     # Without its third side window it would look like the van.
        right.append(decal(hull, SIDE_R, rounded(GLASS_LINES[2], .02, 1), GLASS))
    if level == "far":
        right.append(decal(hull, SIDE_R, [(-.30, 1.0), (-.264, 1.0), (-.264, 1.34), (-.30, 1.34)], PAINT, .012))
    parts += both(right)
    parts += [bumper(front, level) for front in (True, False)]
    return parts + [box((0, 1.722, .352), (.470, .012, .092), TRIM), box(on(Skin(hull), FROM_BACK)(0, .700, .006), (.290, .010, .200), TRIM, rot=(-.36, 0, 0))]


def build():
    parts, panes = [], []
    skin = shell(parts, panes)
    face(parts, skin)
    tail(parts, skin)
    bumpers(parts)
    interior(parts)
    parts += mirrors()
    return done(parts, panes, wheel())


if __name__ == "__main__":
    run(Spec("renault4", AXLE, RADIUS, .135, TRACK, .178, lambda p: True, lift=.016, far_only=traffic, disc=RIM, far_glass=False), build)
