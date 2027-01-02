"""Fiat Ritmo Abarth 130 TC, the three-door hatchback of 1983 and 1984. Run as in carkit.py.

Measured in thirteen photos of seven cars at once. What makes the shape: a wedge with one crease along the whole flank and a soft shoulder that
climbs around the end of the rear window; a nose of black bars with four round lamps standing in them; broad plastic bumpers that grow out of the
lips of the wheel arches; and a flat hatch with a black spoiler at the foot of its window.
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import badges
from classic_wheels import mesh
from family import *

AXLE, TRACK, RADIUS = 1.2205, (.690, .668), .289
FRONT, REAR = 1.985, -1.848
SEAT_AT = (.335, -.140, .440)
PLATE_TEXT = "513 FTC 75"
BOW_F, BOW_B = .165, .080   # how far both ends bend towards the middle, times the square of the distance from it

# The nose leans back above the foot of the grille.
LEAN = Curve((.30, 0), (.53, 0), (.60, .016), (.66, .029), (.705, .041), (.80, .050))


def forward(s):
    return smooth(1.05, 1.80, s)


def aft(s):
    return smooth(-1.00, -1.30, s)


def leaning(s):
    return smooth(1.66, FRONT, s)


def true(s, z=.70, x=.70):
    """Where a point of the station s really lies along the car."""
    return s - forward(s) * BOW_F * x * x - leaning(s) * LEAN(z) + aft(s) * BOW_B * x * x


def station(y, z, x=0.0):
    """The station of a measured point: the other way around."""
    s = y
    for _ in range(12):
        s += y - true(s, z, x)
    return s


def middle(*pts, x=0.0):
    """A line seen from the side, as heights over the stations."""
    return Curve(*[(station(y, z, x), z) for y, z in pts])


JOINT = Curve((.80, .702), (1.00, .701), (1.10, .701), (1.20, .698), (1.30, .693), (1.40, .685), (1.60, .667), (1.70, .656), (1.78, .652), (1.90, .651))   # the bonnet's joints: half width
FALL = Curve((.80, .012), (1.00, .018), (1.20, .025), (1.40, .025), (1.60, .023), (1.80, .018), (FRONT, .004))   # how much lower it lies there than in the middle
# The bonnet, measured along its joints and, at the front, in the middle. It ends in an upright edge as high as two fingers.
HOOD = Curve((.80, .925), *[(station(y, z, JOINT(y)), z + FALL(station(y, z, JOINT(y)))) for y, z in ((1.00, .897), (1.17, .872), (1.326, .850), (1.483, .824), (1.639, .795))],
             *[(station(y, z), z) for y, z in ((1.787, .795), (1.865, .777), (1.912, .7565), (1.930, .7465), (1.938, .7395))], (FRONT, .7305))
# Roof and hatch in one: the hatch, measured at its side, bends down into an upright foot.
RIDGE = Curve((REAR, .772), *[(station(y, z, .60), z) for y, z in ((-1.812, .782), (-1.8075, .793), (-1.8000, .8035), (-1.780, .8245), (-1.744, .857), (-1.690, .900), (-1.598, .968), (-1.514, 1.031), (-1.431, 1.094), (-1.347, 1.159),
              (-1.262, 1.223), (-1.178, 1.282), (-1.135, 1.312), (-1.112, 1.326))], (-1.120, 1.337), (-1.090, 1.344), (-1.045, 1.351), (-.98, 1.357), (-.80, 1.364), (-.60, 1.370), (-.20, 1.374), (.031, 1.374), (.131, 1.371), (.261, 1.362), (.343, 1.347), (.402, 1.325), (.45, 1.300), (.80, 1.0))

BOTTOM = Curve((REAR, .370), (-1.70, .365), (-1.56, .360), (-1.50, .262), (-.90, .262), (.85, .245), (1.45, .245), (1.54, .305), (1.62, .400), (1.72, .455), (FRONT, .460))   # the bumper hides what lies lower in front
SILL = Curve((-.95, .432), (-.87, .429), (-.36, .420), (.21, .413), (.77, .407), (.95, .405))   # the upper edge of the plastic along the sills
SILL_X = Curve((REAR, .640), (-1.80, .662), (-1.70, .690), (-1.50, .722), (-1.20, .744), (-.87, .756), (-.36, .762), (.40, .762), (.80, .760), (1.20, .752), (1.50, .728), (1.70, .706), (1.85, .672), (1.915, .650), (FRONT, .64))
LOW_X = Curve((REAR, .660), (-1.820, .672), (-1.810, .684), (-1.760, .697), (-1.682, .711), (-1.60, .723), (-1.503, .735), (-1.30, .752), (-.90, .765), (-.36, .769), (.775, .769), (1.10, .764), (1.35, .754), (1.514, .740), (1.65, .727), (1.753, .708), (1.85, .678), (1.915, .652), (FRONT, .64))
CREASE = Curve((REAR, .718), (-1.747, .716), (-1.485, .715), (-1.223, .712), (-.593, .710), (-.052, .705), (.775, .704), (1.10, .702), (1.25, .699), (1.41, .693), (1.56, .685), (1.72, .675), (1.836, .667), (FRONT, .660))
CREASE_X = Curve((REAR, .640), (-1.822, .650), (-1.808, .672), (-1.785, .694), (-1.74, .716), (-1.68, .732), (-1.60, .744), (-1.50, .754), (-1.20, .764), (-.60, .771), (-.36, .773), (.775, .773), (1.20, .771), (1.45, .765), (1.60, .754), (1.75, .739), (1.80, .726), (1.836, .704), (1.870, .678), (1.893, .652), (FRONT, .64))
# The shoulder, where the flank begins to roll over: a hand's breadth below the windows, up around the end of the rear one, and along the wings.
SHOULDER = Curve((REAR, .752), (-1.80, .768), (-1.70, .846), (-1.60, .923), (-1.50, .994), (-1.41, 1.040), (-1.314, 1.002), (-1.215, .921), (-1.153, .876), (-1.10, .864), (-.882, .862), (-.36, .857), (.55, .862), (.72, .872), (.90, .868), (1.00, .856), (1.20, .828), (1.40, .797), (1.60, .761), (1.72, .737), (1.80, .718), (1.85, .705), (FRONT, .69))
# From the crease up to there the flank is one smooth sheet: it falls in by LEAN_IN times the height, plus the square of it. So the shoulder can climb around
# the window without denting the metal.
LEAN_IN = Curve((REAR, .20), (-1.80, .30), (-1.70, .25), (-1.60, .16), (-1.50, .105), (-1.40, .075), (-1.30, .060), (-1.20, .053), (-1.00, .040), (-.70, .026), (-.36, .014), (0, .004), (.60, .0), (.72, .006), (1.00, .045), (1.20, .115), (1.40, .215), (1.60, .340), (1.72, .47),
                (1.80, .50), (1.85, .38), (1.90, .02))


def flank_x(y, z):
    d = max(z - CREASE(y), 0)
    return CREASE_X(y) - LEAN_IN(y) * d - .90 * d * d


def SHOULDER_X(y):
    return flank_x(y, SHOULDER(y))


ROLL = Curve((REAR, .060), (-1.55, .060), (-1.41, .030), (-1.314, .032), (-1.153, .044), (-1.05, .048), (.60, .048), (.75, .036), (.95, .030), (1.40, .030), (1.70, .024), (1.85, .012), (FRONT, .008))   # its height


def pane(z, y):
    """Half width in the plane of the side windows, which closes a little towards the tail."""
    return .7105 - (z - .897) * .322 - (.020 * ((-.4 - y) / .8) ** 2 if y < -.4 else 0)


def beside(s):
    """1 along the cabin, 0 along the bonnet, where the shoulder rolls over into the top."""
    return 1 - smooth(.72, .92, s)


def inner_x(s):
    """Half width at the upper end of the roll."""
    y = true(s, SHOULDER(s))
    ahead = SHOULDER_X(y) - .030
    return pane(SHOULDER(y) + ROLL(y), y) * beside(s) + ahead * (1 - beside(s))


def roll(up, across):
    def z(s):
        y = true(s, SHOULDER(s))
        return SHOULDER(y) + ROLL(y) * up

    def x(s):
        y = true(s, SHOULDER(s))
        rolled = SHOULDER_X(y) + (min(inner_x(s), SHOULDER_X(y) - .002) - SHOULDER_X(y)) * across
        # Behind the window the flank runs on up to the hatch: one soft fold (`corner`) lies between them.
        t = smooth(-1.36, -1.50, y)
        return rolled + (flank_x(y, z(s)) - rolled) * t
    return z, x


def bulge(t, fine=False):
    """A line of the flank at the share t of the height between the crease and the shoulder."""
    def z(s):
        y = true(s)
        return CREASE(y) * (1 - t) + SHOULDER(y) * t
    return Line(z, lambda s: flank_x(true(s), z(s)), 2, fine=fine)


def side(z_, x_, dz=0.0, dx=0.0, n=2, crease=False, fine=False, z0=None):
    """A line given by curves over the true length."""
    h = z0 or .56
    return Line(lambda s: (z_(true(s, h)) if callable(z_) else z_) + dz, lambda s: x_(true(s, h)) + dx, n, crease, fine)


def above(z, out=0.0):
    """A line at a fixed height in the plane of the windows."""
    return Line(lambda s: max(z, SHOULDER(true(s)) + ROLL(true(s)) + .02 + (z - 1.0) * .1), lambda s: pane(z, true(s)) * beside(s) + (inner_x(s) - .02 - (z - .95) * .3) * (1 - beside(s)) + out, 2)


low = lambda s: BOTTOM(true(s, .3))
LINES = [side(BOTTOM, SILL_X, 0, -.022, 1), side(BOTTOM, SILL_X, .014, -.008, 1, fine=True), Line(lambda s: max(low(s) + .06, .400), lambda s: SILL_X(true(s, .4)), 2), side(.560, LOW_X, n=3),
         side(CREASE, CREASE_X, -.007, -.0022, 1, True, True, z0=.68), side(CREASE, CREASE_X, 0, 0, 1, True, z0=.68), side(CREASE, CREASE_X, .009, -.0030, 1, fine=True, z0=.68),
         bulge(.33, True), bulge(.68), Line(*roll(0, 0), 1), Line(*roll(.42, .13), 1, fine=True), Line(*roll(.76, .38), 1), Line(*roll(.94, .72), 1, fine=True), Line(*roll(1, 1), 2), above(1.12, .003), above(1.314), above(1.332, -.012), above(1.42, -.012)]


class Screen(Windscreen):
    """The pillar keeps its straight edge, but only close to the screen: further down lies the door, which knows nothing of it."""

    def flank(self, x, y):
        straight, (_, _, zh, _, _), (_, _, zf, _, _) = super().flank(x, y), *self.lines[:2]
        if straight is x:
            return x
        z0 = zh + (zf - zh) * min(max((y - self.head) / (self.foot - self.head), 0), 1)
        return lambda z: x(z) + (straight(z) - x(z)) * smooth(z0 - .12, z0 - .03, z)


GLASS_AT = Screen((.548, .277, 1.309, .125, .015), (.692, .723, .937, .130, .003), (.722, .872, .908, .140, .008), ((.706, .935), (.560, 1.314)), .030, (.030, .040), reach=1.05, curl=.4, tight=.012)


def top(x, s):
    a = min(abs(x), .84)
    if s > .80:
        r = JOINT(true(s, .8, .68))
        return HOOD(s) - FALL(s) * (a / r) ** 2.4
    crown = float(np.interp(s, [-1.12, -.95, -.6, .1, .30, .80], [.010, .035, .060, .062, .055, .050]))
    return RIDGE(s) - crown * a * a


def corner(s):
    f, b = smooth(.80, 1.05, s), smooth(-1.05, -1.20, s)
    nose = smooth(1.65, 1.92, s)
    fold = smooth(-1.36, -1.52, s) * (1 - .6 * smooth(-1.76, REAR, s))
    return .030 * (1 - f - b) + (.050 - .030 * nose) * f + (.020 + .018 * fold) * b, .018 * (1 - f - b) + (.026 - .014 * nose) * f + (.016 + .030 * fold) * b


def warp(x, y, z):
    return x, y - forward(y) * BOW_F * x * x - leaning(y) * LEAN(z) + aft(y) * BOW_B * x * x, z


ACROSS = [0, .06, .13, .21, .29, .37, .46, .56, .67, .78, .89, 1]
arc = np.sin(np.linspace(0, math.pi / 2, 9))
STATIONS = [*(REAR + .090 * (1 - arc)), *np.linspace(-1.735, -1.24, 13), *np.linspace(-1.205, -1.03, 11), *np.linspace(-.98, .08, 12), *np.linspace(.13, .27, 4), *np.linspace(1.00, 1.70, 13), *(FRONT - .240 * (1 - np.sin(np.linspace(0, math.pi / 2, 15))))]
COACH = Coach(STATIONS, LINES, top, corner, ACROSS, warp, .010, .010, screen=GLASS_AT)
COACH.valley = "flat"
COACH.cols = {None: 9, "far": 0, "tiny": 0}

ARCH_F = smooth_line([(1.600, .235), (1.592, .300), (1.577, .380), (1.548, .455), (1.512, .515), (1.472, .553), (1.412, .595), (1.333, .635), (1.255, .648), (1.177, .643), (1.101, .618), (1.025, .569), (.951, .480), (.915, .408), (.873, .273), (.862, .235)], 2)
ARCH_B = smooth_line([(-.900, .235), (-.907, .266), (-.925, .344), (-.967, .437), (-1.032, .521), (-1.112, .573), (-1.199, .589), (-1.277, .586), (-1.355, .567), (-1.433, .535), (-1.492, .480), (-1.530, .415), (-1.555, .345), (-1.572, .235)], 2)
DOOR_GLASS = [(.565, .931, .012), (.300, 1.206, .3), (.248, 1.262, .035), (.157, 1.283, .15), (.03, 1.287, .3), (-.334, 1.287, .010), (-.283, .921, .010), (.488, .911, .035)]
REAR_GLASS = [(-.394, .911, .010), (-.424, 1.284, .012), (-.650, 1.287, .3), (-.905, 1.278, .2), (-.994, 1.270, .05), (-1.040, 1.258, .04), (-1.075, 1.234, .05), (-1.158, 1.155, .3), (-1.240, 1.079, .05), (-1.267, 1.051, .02), (-1.272, 1.028, .02), (-1.261, 1.007, .03), (-1.217, .972, .3), (-1.164, .934, .05), (-1.130, .920, .03), (-1.088, .915, .05)]
BACKLIGHT = mirror_x([(0, 1.313, .5), (.25, 1.310, .3), (.523, 1.296, .040), (.540, 1.19, .3), (.538, 1.03, .06), (.505, .995, .06), (.430, .981, .10), (.2, .982, .3), (0, .983, .5)])
CAR = Family(COACH, (ARCH_F, ARCH_B), [DOOR_GLASS, REAR_GLASS], GLASS_AT.outline(), BACKLIGHT, (-1.60, .70, .250, (-.880, .660)), .46, None, (.012, .030, .028), (None, None), .02, .05, lips=(None, None), rubber=(TIRE, TIRE))

FRONT_DOOR = [(.683, .931), (.693, .919), (.718, .885), (.739, .851), (.759, .797), (.772, .743), (.778, .690), (.780, .650), (.778, .579), (.775, .411), (.759, .240)]
MIDDLE = [(-.386, .906), (-.391, .854), (-.388, .776), (-.384, .702), (-.380, .630), (-.372, .512), (-.363, .418), (-.346, .249)]


def wider(path, d=.018):
    """The arch cut into the skin is a little larger than the opening: whatever the simplified versions make of its edge stays behind the lip."""
    a, b = min(p[0] for p in path), max(p[0] for p in path)
    c, r, top_ = (a + b) / 2, (b - a) / 2, max(p[1] for p in path)
    return [Vector((c + (p[0] - c) * (r + d) / r, p[1] + d * smooth(.25, top_, p[1]))) for p in path]


# --- Black parts of the pressing: painted into it, so that their edges are sharp and nothing floats -----------------------------
PILLAR = [(.689, .925), (.637, .978), (.555, 1.055), (.474, 1.128), (.392, 1.199), (.310, 1.270), (.2665, 1.311), (.345, 1.311), (.420, 1.283), (.86, .945), (.858, .9015), (.825, .898), (.805, .893), (.796, .886), (.785, .879), (.765, .871), (.748, .867), (.718, .885)]
SCUTTLE = [(0, 1.010), (.20, .996), (.40, .960), (.52, .928), (.60, .907), (.66, .886), (.702, .866), (.712, .826), (.721, .805), (.733, .796), (.741, .785), (.745, .764), (.745, .72), (0, .72)]
FRAME = [(.585, .932), (.518, .902), (.170, .908), (.013, .913), (-.222, .915), (-.388, .912), (-.423, 1.305), (-.356, 1.305), (-.162, 1.302), (.152, 1.303), (.227, 1.293), (.248, 1.267), (.289, 1.222), (.477, 1.041)]
GRILLE = mirror_x([(0, .7045), (.20, .705), (.40, .7065), (.55, .7095), (.651, .711), (.6445, .532), (0, .529)])
RECESS = mirror_x([(0, .7345), (.30, .731), (.654, .7185), (.654, .551), (0, .551)])
HANDLE, BEND_F = (-.312, .782), (.500, 1.700)


def circle(at, r, n=24):
    return [Vector((at[0] + r * math.cos(a), at[1] + r * math.sin(a))) for a in np.linspace(0, math.tau, n, endpoint=False)]


def shell(parts, panes):
    """As `Family.shell`, but the foot of the screen lies lower than the bonnet before it: rays from the front would lay its rubber and glass on the bonnet."""
    hull = COACH.hull()
    skin, screen = Skin(hull), behind(hull, lambda x: GLASS_AT.y(1, x) + .015)
    for f in (SIDE_R, SIDE_L):
        painted(hull, f, PILLAR, TIRE)
        painted(hull, f, FRAME, TRIM)
    painted(hull, FROM_TOP, mirror_x(SCUTTLE), TIRE)
    front, rear = rounded(CAR.screen, CAR.round_screen), rounded(CAR.backlight, CAR.round_screen)
    # The screens come first: after the room they can delete the whole body.
    cuts = [pocket(screen, FROM_FRONT, front, .20, TRIM, .09), pocket(skin, FROM_BACK, rear, .20, TRIM, .09), CAR.space(wider(ARCH_B))] + tub(wider(ARCH_F), CAR.inner) + tub(wider(ARCH_B), CAR.inner)
    sides_ = [rounded(line, CAR.round_glass) for line in CAR.glass]
    for line in sides_:
        cuts += hole(line)
    cuts += [pocket(skin, FROM_FRONT, GRILLE, .040, TRIM, .05), pocket(skin, FROM_BACK, RECESS, .016, TRIM, .06)]
    cuts += [pocket(skin, f, circle(HANDLE, .0475), .020, TRIM, .03) for f in (SIDE_R, SIDE_L)]
    # Behind the lamps that turn around the corners: in the light version of 16 m the paint breaks through their glass otherwise. Lined in amber, because
    # a corner of the hollow can come through there, too.
    for line in ([(-1.782, .584), (-1.722, .584), (-1.772, .690), (-1.782, .690)], [(1.872, .547), (1.779, .555), (1.842, .626), (1.872, .626)]):
        cuts += [pocket(skin, f, line, .014, AMBER, .04) for f in (SIDE_R, SIDE_L)]
    carve(hull, cuts, CAR.sill, under=-.9)
    parts.append(hull)
    right = []
    for line in sides_:
        g, seal = glaze(skin, SIDE_R, line, CAR.seal[0], rubber=TIRE)
        panes += both([g])
        right += seal
    for s, f, line, wide in ((screen, FROM_FRONT, front, CAR.seal[1]), (skin, FROM_BACK, rear, CAR.seal[2])):
        g, seal = glaze(s, f, line, wide, None, .12, rubber=TIRE)
        panes.append(g)
        parts += seal
    parts += both(right)
    return skin, screen


# --- Small tools ----------------------------------------------------------------------------------------------------------------
def unlit(o):
    """Its normals look into the car, where no sky is: a slot that stays black in the sun."""
    if o:
        o.data.normals_split_custom_set([tuple(-n.vector) for n in o.data.corner_normals])
    return o


def gap(skin, line, width=.0055, frame=FROM_TOP, proud=.0016, step=.015, material=TIRE):
    """A joint across rounded metal: a little proud and in short steps, or it sinks into the facets."""
    o = ribbon(skin, frame, line, width, material, proud, step=step)
    return unlit(o) if frame is FROM_TOP and material == TIRE else o


def slab(at, us, vs, material, wall=.012, soft=.0015):
    """A piece with a face over the grid us x vs and walls around it. at(u, v, d): the point d ahead of its face. material: a number or a function of (u, v)."""
    us, vs = [us[0], *us, us[-1]], [vs[0], *vs, vs[-1]]
    n, m = len(us), len(vs)
    pts, faces, mats = [], [], []
    for i, u in enumerate(us):
        for k, v in enumerate(vs):
            rim = i in (0, n - 1) or k in (0, m - 1)
            pts.append(Vector(at(u, v, -wall if rim else -soft if i in (1, n - 2) or k in (1, m - 2) else 0)))
    for i in range(n - 1):
        for k in range(m - 1):
            faces.append([i * m + k, i * m + k + 1, (i + 1) * m + k + 1, (i + 1) * m + k])
            mats.append(material((us[i] + us[i + 1]) / 2, (vs[k] + vs[k + 1]) / 2) if callable(material) else material)
    o = mesh(pts, faces, mats)
    u, v = us[n // 2], vs[m // 2]
    out = Vector(at(u, v, .1)) - Vector(at(u, v, 0))
    if sum(p.normal.dot(out) * p.area for p in o.data.polygons) < 0:
        o.data.flip_normals()
    finish(o, 24)
    return o


def grid_of(rows, out, material, inner=None, dark=None):
    """A surface through rows of points; its faces look along `out`, a direction or a function of the middle of a face. inner(i, k): faces that get the material `dark`."""
    n, m = len(rows), len(rows[0])
    faces = [[i * m + k, i * m + k + 1, (i + 1) * m + k + 1, (i + 1) * m + k] for i in range(n - 1) for k in range(m - 1)]
    o = mesh([p for r in rows for p in r], faces, [dark if inner and inner(i, k) else material for i in range(n - 1) for k in range(m - 1)])
    if sum(p.normal.dot(Vector(out(p.center) if callable(out) else out)) * p.area for p in o.data.polygons) < 0:
        o.data.flip_normals()
    return o


def corner_board(skin, axis, side=1):
    """point(angle, z, d) on a corner of the body, seen from an upright axis inside it: 0 degrees looks along the car, 90 sideways."""
    def point(a, z, d=0.0):
        v = Vector((math.sin(math.radians(a)), side * math.cos(math.radians(a)), 0))
        h = skin.hit(Vector((*axis, z)) + v * .6, -v)
        return h[0] + v * d
    return point


def angle(axis, x, y, side=1):
    return math.degrees(math.atan2(x - axis[0], side * (y - axis[1])))


# --- Flanks ---------------------------------------------------------------------------------------------------------------------
LIP_F = [(1.585, .455), (1.548, .512), (1.510, .559), (1.458, .600), (1.371, .650), (1.293, .673), (1.211, .676), (1.130, .665), (1.046, .627), (.971, .565), (.911, .497), (.866, .425), (.846, .34), (.842, .235), (.840, .10)]
LIP_B = [(-.835, .10), (-.838, .235), (-.846, .34), (-.862, .425), (-.894, .457), (-.935, .514), (-.999, .574), (-1.079, .614), (-1.158, .633), (-1.237, .638), (-1.300, .635), (-1.378, .618), (-1.440, .585), (-1.495, .541), (-1.545, .500), (-1.585, .410), (-1.605, .300),
         (-1.612, .235), (-1.614, .10)]
HALF_F = Curve((.86, .796), (.90, .810), (1.0, .826), (1.2, .830), (1.35, .820), (1.472, .800), (1.60, .782))
HALF_B = Curve((-1.60, .765), (-1.5, .780), (-1.4, .800), (-1.2, .8175), (-1.0, .812), (-.90, .795))
PANEL = .7795   # half width of the plastic along the sills


def crossing(line, c, a):
    """Where a ray from c at the angle a crosses a line."""
    d = Vector((math.cos(a), math.sin(a)))
    best = None
    for p, q in zip(line, line[1:]):
        p, q = Vector(p[:2]) - Vector(c), Vector(q[:2]) - Vector(c)
        e = q - p
        k = d.cross(e)
        if abs(k) < 1e-9:
            continue
        r, t = p.cross(e) / k, p.cross(d) / k
        if r > 0 and -.02 <= t <= 1.02 and (best is None or r > best):
            best = r
    return Vector(c) + d * best if best else None


def arch_lip(skin, inner, outer, half, y, n=30, a0=0.0, a1=math.pi, stop=(0.0, math.pi)):
    """The broad plastic lip of a wheel arch: a band that leans out from the flank to its edge and turns into the well.
    stop: the angles between which its inner edge stays, for the level cut where it stands on a bumper."""
    rows = []
    for a in np.linspace(a0, a1, n):
        p, q = crossing(inner, (y, .20), min(max(a, stop[0]), stop[1])), crossing(outer, (y, .20), a)
        x = half(p.x)
        h = SIDE_R.shoot(skin, q)
        far = max(h[0].x if h else 0, PANEL if q.y < SILL(q.x) + .004 and abs(q.x) < .95 else 0)
        e = (q - p).normalized()
        shape = [(p, x - .050), (p, x - .008), (p + e * .0018, x - .0025), (p + e * .006, x), (p.lerp(q, .45), x + (far - x) * .40 + .0025), (p.lerp(q, .85), x + (far - x) * .84 + .002), (q, far + .0025), (q + e * .002, far - .010)]
        rows.append([Vector((x_, v.x, v.y)) for v, x_ in shape])
    return grid_of(rows, lambda c: (.8, (c.y - y) * .4, .5 * (c.z - .2)), TRIM)


def sill(level=None):
    """The plastic along the sills, from lip to lip, a finger proud of the metal and bevelled along its upper edge."""
    rows = []
    for y in (.885, 0, -.880) if level == "far" else (.885, -.880) if level else np.linspace(.862, -.850, 16):
        z = SILL(y)
        shape = [(z + .001, .755), (z, PANEL - .008), (z - .007, PANEL)] + ([] if level else [(.34, PANEL)]) + [(.268, PANEL - .006), (.250, PANEL - .016), (.243, PANEL - .035), (.243, .70)]
        rows.append([Vector((x, y, q)) for q, x in shape])
    return grid_of(rows, (1, 0, 0), TRIM)


def sides(skin):
    """Everything on the right flank that the left one has too."""
    panel = sill()
    out = lines(skin, SIDE_R, FRONT_DOOR[:-3] + [(.777, .500), (.7755, .425)], MIDDLE[:-2] + [(-.365, .440), (-.3635, .427)]) + [panel]
    on_panel = Skin(panel)
    out += [ribbon(on_panel, SIDE_R, line, .0085, TIRE, .0012, step=.04) for line in ([(.775, .4055), (.772, .340), (.764, .262)], [(-.3625, .4185), (-.355, .340), (-.348, .262)])]
    out += [ribbon(on_panel, SIDE_R, line, .0036, RED, .0014, step=.2) for line in ([(.836, .342), (-.34, .355), (-.845, .3625)], [(.836, .306), (-.34, .320), (-.845, .3275)])]
    out += [arch_lip(skin, [(1.602, .10)] + [tuple(p) for p in ARCH_F] + [(.861, .10)], LIP_F, HALF_F, AXLE, 34, math.radians(50.5), math.radians(174), stop=(math.radians(54), math.pi)),
            arch_lip(skin, [(-.899, .10)] + [tuple(p) for p in ARCH_B] + [(-1.573, .10)], LIP_B, HALF_B, -AXLE, 34, math.radians(7), math.radians(131), stop=(0, math.radians(125)))]
    # Windows: a bright strip at the foot of the door's, its quarter light, the drip rail, and the latch and hinges of the rear one.
    out.append(strip(skin, SIDE_R, [(.512, .9035), (.170, .9075), (-.10, .913), (-.285, .9155)], .0085, .0055, RIM, .06))
    glass = [ribbon(skin, SIDE_R, [(.272, 1.222), (.300, 1.010), (.314, .912)], .026, TIRE, .0010, step=.04), ribbon(skin, SIDE_R, [(.272, 1.222), (.300, 1.010), (.314, .912)], .010, TRIM, .0030, step=.04, crown=.002)]
    out += glass
    out.append(strip(skin, SIDE_R, eaves(COACH, [(-1.105, 1.316), (-1.003, 1.326), (-.652, 1.339), (-.388, 1.343), (-.10, 1.344), (.148, 1.343), (.235, 1.340)], .010), .011, .007, TRIM, .05))
    for z in (1.255, .985):
        at, nor, _ = SIDE_R.shoot(skin, (-.388 - (z - .912) * .06, z))
        out.append(box(at + nor * .003, (.008, .034, .020), TRIM, .003, 1, rot=(0, math.atan2(-nor.z, nor.x), 0)))
    out.append(lock(skin, -1.205, 1.090, .012, material=TRIM))
    # The door handle: a pull bar across a round black dish, the lock above it.
    at, nor, _ = SIDE_R.shoot(skin, HANDLE)
    out.append(turned([(-.019, .043), (-.006, .0452), (.0025, .0460), (.0042, .0500), (.0034, .0540), (-.002, .0555)], 28, TIRE, at, nor))
    place = badges.Place(at, nor)
    low, r = -.0186, .0435
    a0 = math.asin(low / r)
    flap = [(r * math.cos(a), r * math.sin(a)) for a in np.linspace(a0, math.pi - a0, 17)] + [(x, low - .0035 * (1 - (x / .0395) ** 2)) for x in (-.026, -.013, 0, .013, .026)]
    out += [badges.plate(place, flap, TRIM, -.018, -.0035), badges.plate(place, [(-.0068, .012), (.0068, .012), (.0068, .030), (-.0068, .030)], TRIM, -.004, -.0031)]
    out.append(turned([(-.006, .0118), (.0005, .0114), (.0015, .0095), (.0012, .003), (-.001, 0)], 12, RIM, place(0, .0345), nor))
    # Side repeater, just above the crease.
    spot = on(skin, SIDE_R)
    q = lambda u, v, d: spot(u, v, d)
    out.append(slab(lambda u, v, d: q(u, v, d + .004), [.813, .848, .883], [.7415, .7585, .7755], TRIM, .008))
    out.append(slab(lambda u, v, d: q(u, v, d + .013 + .002 * math.sin((u - .816) * 800)), list(np.linspace(.816, .880, 9)), [.7445, .7465, .7705, .7725], AMBER, .012, .003))
    return out


def one_sided(skin):
    """The fuel flap on the car's right, the only mirror on the driver's side."""
    out = [gap(skin, circle((-1.289, .803), .074, 32) + circle((-1.289, .803), .074, 32)[:1], .0032, SIDE_R, .0012, material=TRIM), patch("notch", skin, SIDE_R, [(-1.352 + .012 * math.cos(a), .792 + .011 * math.sin(a)) for a in np.linspace(0, math.tau, 12, endpoint=False)], TRIM, .0018, .02)]
    out += mirror(skin)
    return out


MIRROR = Vector((-.822, .330, .983))


def mirror(skin):
    """The black mirror on the driver's door, left in the picture of the front view."""
    c, turn = MIRROR, .16
    # Round in front, cut off flat behind, where the glass lies in it.
    house = box((0, 0, 0), (.138, .150, .096), TRIM, .034, 3, taper=(.95, 1))
    for v in house.data.vertices:
        v.co.y = max(v.co.y - .034, -.041)
    glass = grid_of([[Vector((x, -.0418, z)) for z in (-.036, .036)] for x in np.linspace(-.054, .054, 2)], (0, -1, 0), REFLECTOR)
    place = Matrix.Translation(c) @ Matrix.Rotation(turn, 4, "Z")
    for o in (house, glass):
        o.data.transform(place)
    out = [house, glass]
    foot = [(.448, .913), (.545, .907), (.496, .970), (.452, .976)]
    at = [SIDE_L.shoot(skin, p)[0] for p in foot]
    lift = Vector((-.012, 0, 0))
    n = len(at)
    out.append(solid(make("foot", at + [p + lift for p in at], [list(range(n)), list(range(2 * n - 1, n - 1, -1))] + [[i, i + n, (i + 1) % n + n, (i + 1) % n] for i in range(n)], TIRE)))
    # A thick rubber bellows, which widens into the housing.
    a, b = Vector((-.700, .482, .944)), Vector((-.750, .392, .960))
    long = (b - a).length
    ribs = [(long * i / 14, (.0274 if i % 2 else .0238) - .0001 * i) for i in range(15)]
    bellows = turned(ribs, 11, TIRE, a, (b - a).normalized())
    out.append(bellows)
    neck = turned([(-.080, .0330), (-.055, .0395), (-.034, .0360), (-.014, .0285), (.006, .0262)], 14, TRIM, b, (b - c).normalized())
    finish(neck, 60)
    out.append(neck)
    return out


# --- Nose -----------------------------------------------------------------------------------------------------------------------
LAMPS = [((.542, 1.930, .620), .0725), ((.384, 1.958, .619), .0575)]
SLANTED = [(.054, .099), (.018, .063), (-.019, .026), (-.055, -.009), (-.092, -.047)]   # x at the heights .68 and .53


def nose(x, z):
    """The face of the grille, where the body would be."""
    return FRONT - BOW_F * x * x - LEAN(z)


def slant(i, z):
    a, b = SLANTED[i]
    t = (z - .53) / .15
    return b + (a - b) * t - .004 * math.sin(math.pi * t)


def grille():
    out = []
    for z in np.linspace(.5375, .6965, 14):
        x0, x1 = slant(4, z) - .017, slant(0, z) + .017
        deep = lambda x: .001 + .012 * smooth(x0 - .006, x0 + .006, x) * (1 - smooth(x1 - .006, x1 + .006, x))
        blocked = [(-.700, -.638 - (z - .53) * .03), (.638 + (z - .53) * .03, .700)]
        for (cx, _, cz), r in LAMPS:
            r += .0125
            if abs(z - cz) < r:
                h = math.sqrt(r * r - (z - cz) ** 2)
                blocked += [(cx - h, cx + h), (-cx - h, -cx + h)]
        blocked.sort()
        end = blocked[0][1]
        for a, b in blocked[1:]:
            if a - end > .004:
                xs = sorted({*[x for x in np.linspace(end, a, max(2, round((a - end) / .07) + 1))], *[x for x in (x0 - .008, x0 + .008, x1 - .008, x1 + .008) if end < x < a]})
                rows = [[Vector((x, nose(x, z) - deep(x) - d, z + h)) for d, h in ((.022, .0030), (0, .0016), (0, -.0016), (.022, -.0030))] for x in xs]
                out.append(grid_of(rows, (0, 1, .2), TRIM, lambda i, k: k != 1, TIRE))
            end = max(end, b)
    for i in range(5):
        rows = []
        for z in np.linspace(.5335, .7030, 9):
            x = slant(i, z)
            rows.append([Vector((x + u, nose(x, z) - .0025 + d, z)) for u, d in ((-.0040, -.0085), (-.0040, 0), (-.0020, .0030), (.0020, .0030), (.0040, 0), (.0040, -.0085))])
        out.append(grid_of(rows, (0, 1, 0), RIM))
        out.append(grid_of([[Vector((slant(i, z) + u, nose(slant(i, z), z) - .0105, z)) for u in (-.012, .012)] for z in np.linspace(.5335, .7030, 6)], (0, 1, 0), TIRE))
    # The emblems stand on the bars, low on the car's left.
    lean = lambda x, z: Vector((.33 * x, 1, .30)).normalized()
    at = lambda x, z, d: Vector((x, nose(x, z) - .003 + d, z))
    out += badges.abarth(badges.Place(at(-.186, .572, .003), lean(-.186, .572)), .057)
    out += badges.fiat_tiles(badges.Place(at(-.266, .5605, .003), lean(-.266, .56)), .100, .022, rim=TRIM)
    return out


def lamps():
    """Four round lamps at the ends of black tubes that stand upright in the leaning grille."""
    right = []
    for (x, y, z), r in LAMPS:
        look = Vector((.05, 1, 0)).normalized()
        at = Vector((x, y, z))
        right.append(turned([(-.095, r + .0085), (-.016, r + .0085)], 32, TIRE, at, look))
        right.append(turned([(-.016, r + .0085), (-.002, r + .0075), (.003, r + .005), (.0035, r + .001), (-.004, r - .001)], 32, TIRE, at, look))
        right += headlamp(at, r, look)
    return right


def fluted(rows, material, look, kind=0):
    """Pressed glass: strips a few millimetres wide that differ by a few degrees only, smooth along their length. rows: one row of points along every edge between two
    strips. kind: how the version for 16 to 68 m treats it (`badges.marked`): 0 as a lamp, 1 kept as it is, 2 left out."""
    o, m = sheet(rows, material, look), len(rows[0])
    finish(o, 180)
    for e in o.data.edges:
        if e.vertices[0] // m == e.vertices[1] // m:
            e.use_edge_sharp = True
    if kind:
        o.data.attributes.new("badge", "INT", "FACE").data.foreach_set("value", [kind] * len(o.data.polygons))
    return o


def headlamp(at, r, look):
    """A pale rim of glass and, well behind it, one smooth bowl with its bulb. Flutes pressed into this mirror tear the houses it shows into blocks."""
    side = look.cross(Vector((0, 0, 1))).normalized()
    up = side.cross(look)
    b = r - .0045
    ring_ = lambda q, d: [at + (side * math.cos(a) + up * math.sin(a)) * q + look * d for a in np.linspace(0, math.tau, 33)]
    glass = badges.marked(1)(sheet)([ring_(r, -.0035), ring_(r - .002, .0005), ring_(b, .0010), ring_(b, -.0125)], PRESSED, -look)
    finish(glass, 40)
    bowl = turned([(-.012 - .52 * b * (1 - k * k), b * k) for k in (1, .95, .86, .74, .60, .45, .30, .16)], 32, LAMP, at, look)
    finish(bowl, 80)
    bulb = turned([(-.014 - .52 * b, .0100), (-.0265, .0092), (-.0205, .0070), (-.0185, 0)], 14, LAMP, at, look)
    finish(bulb, 60)
    return [bowl, glass, bulb]


def pressed(at, us, vs, look, relief=.00012, inset=(0, 0)):
    """A pane of clear pressed glass over at(u, v, d): a plain border, fine flutes inside it, and its edge. us, vs: the flutes' edges and heights."""
    keep = badges.marked(1)(sheet)
    plain = [us[0] - inset[0], *us[::6], us[-1] + inset[0]] if inset[0] else [*us[::6], us[-1]]
    heights = [vs[0] - inset[1], *vs, vs[-1] + inset[1]] if inset[1] else list(vs)
    pane = keep([[at(u, v, -.0006) for v in heights] for u in plain], PRESSED, look)
    ring_ = [(u, heights[0]) for u in plain] + [(plain[-1], v) for v in heights[1:]] + [(u, heights[-1]) for u in plain[-2::-1]] + [(plain[0], v) for v in heights[-2::-1]]
    edge = keep([[at(u, v, -.0006), at(u, v, -.0070)] for u, v in ring_], PRESSED, look)
    for o in (pane, edge):
        finish(o, 40)
    return [fluted([[at(u, v, relief * (1 if i % 2 else -1)) for v in vs] for i, u in enumerate(us)], PRESSED, look, 2), pane, edge]


def indicators(skin):
    """Amber glass that turns around the corner beside the lamps; its rear edge leans."""
    point = corner_board(skin, BEND_F)
    a = [angle(BEND_F, *p) for p in ((.6485, 1.931), (.707, 1.753), (.6985, 1.838), (.6505, 1.906))]
    zs = (.5365, .5455, .6370, .6350)

    def at(u, v, d):
        low, high = a[0] + (a[1] - a[0]) * u, a[3] + (a[2] - a[3]) * u
        z0, z1 = zs[0] + (zs[1] - zs[0]) * u, zs[3] + (zs[2] - zs[3]) * u
        return point(low + (high - low) * v, z0 + (z1 - z0) * v, d)
    right = [slab(lambda u, v, d: at(u, v, d + .0070), [0, .02, .10, .20, .30, .40, .55, .75, .94, .975, 1], [0, .035, .5, .965, 1], AMBER, .016, .002)]
    for u, v in ((.055, .90), (.055, .10), (.86, .52)):
        p = at(u, v, .006)
        right.append(turned([(-.002, .0078), (.0022, .0070), (.0022, .0045), (.0008, .0040), (.0008, 0)], 10, AMBER, p, at(u, v, .1) - p))
    # The joint above the bumper is black.
    right.append(slab(lambda u, v, d: point(u, v, d + .0025), list(np.linspace(a[0] - 4, a[1] + 6, 10)), [.522, .5325], TRIM, .006))
    return right


def face(parts, skin, screen):
    parts += grille() + both(lamps() + indicators(skin))
    parts += scuttle(skin, screen)


def scuttle(skin, screen):
    """The black grating in front of the screen with the two wipers, both turning to the car's right."""
    edge = Curve(*[(x, y) for x, y in SCUTTLE[:7]])
    out = [gap(skin, [(x, edge(abs(x))) for x in np.linspace(-.702, .702, 50)], .0085, FROM_TOP, .0014)] + both([gap(skin, [(.702, .862), (.699, .80), (.695, .742)], .0035, FROM_TOP, .0010, step=.03)])
    for i in range(83):
        x = -.612 + i * .0157
        if abs(x - .01) < .045 or abs(x + .465) < .034 or x > .675:
            continue
        y = edge(abs(x))
        out.append(unlit(ribbon(skin, FROM_TOP, [(x, y - .012), (x, y - float(np.interp(abs(x), (0, .5, .67), (.105, .095, .072))))], .0112, TIRE, .0016, step=.06)))
    glass, black = on(screen, FROM_FRONT), on(skin, FROM_TOP)
    for (px, py), (tx, tz), (ax, az), (bx, bz) in (((.010, .955), (.343, .977), (.546, .961), (.144, .981)), ((-.465, .893), (-.118, .986), (.099, .977), (-.265, .980))):
        foot, tip = black(px, py, .012), glass(tx, tz, .022)
        out.append(turned([(-.010, .015), (.006, .015), (.012, .010), (.013, 0)], 12, TRIM, black(px, py, .006), (0, .25, 1)))
        knee = foot.lerp(tip, .18) + Vector((0, .006, .012))
        out += [tube([foot + Vector((0, 0, .004)), knee, foot.lerp(tip, .6) + Vector((0, .010, .010)), tip], .0042, TRIM, 5)]
        out.append(tube([glass(ax + (bx - ax) * t, az + (bz - az) * t, .012) for t in np.linspace(0, 1, 7)], .0040, TRIM, 5))
        out.append(tube([glass(ax + (bx - ax) * t, az + (bz - az) * t, .017) for t in (.25, .5, .75)], .0045, TRIM, 4))
    return out


# --- Bumpers --------------------------------------------------------------------------------------------------------------------
class Bumper:
    """A thick plastic skin from wheel arch to wheel arch over a grid: along its outline, and from the ledge at the body down to where it turns under.
    Its section changes from the middle (`mid`) to the sides (`side`): rows of (height, how far inside the outline). end: where each height stops at the arch."""

    def __init__(self, front, outline, mid, side, end, along):
        self.front, self.mid, self.side, self.end, self.along = front, mid, side, end, along
        pts = [Vector(p) for p in outline]
        line = smooth_line([Vector((-pts[1].x, pts[1].y))] + pts, 10)[10:]
        long = [0]
        for a, b in zip(line, line[1:]):
            long.append(long[-1] + (b - a).length)
        self.line, self.long = line, np.array(long)
        self.xs, self.ys = np.array([p.x for p in line]), np.array([p.y for p in line])
        self.turn = self.at_y(along[0])

    def at_x(self, x):
        k = int(np.argmax(self.xs > .69)) or len(self.xs)
        return float(np.interp(x, self.xs[:k], self.long[:k]))

    def at_y(self, y):
        s = 1 if self.front else -1
        return float(np.interp(-s * y, -s * self.ys, self.long))

    def point(self, t, d):
        i = min(max(int(np.searchsorted(self.long, t)) - 1, 0), len(self.line) - 2)
        a, b = self.line[i], self.line[i + 1]
        p = a.lerp(b, (t - self.long[i]) / (self.long[i + 1] - self.long[i]))
        i0, i1 = max(i - 4, 0), min(i + 5, len(self.line) - 1)
        e = (self.line[i1] - self.line[i0]).normalized() if i > 4 else Vector((1, 0))
        n = Vector((-e.y, e.x))
        return p + (n if n.dot(p) < 0 else -n) * d

    def build(self, columns, rows=None, hollow=None, dark=TRIM, flare=.016, fading=(), ledge=99):
        """columns: lengths along the right half, from the middle. hollow(x, z, row): extra depth, or 0. fading: rows of a crease that ends before the arch.
        ledge: from this row on the section of the middle ends right behind the corner."""
        rows = rows or range(len(self.mid))
        ends = (self.side[fading[0] - 1], self.side[fading[-1] + 1]) if fading else None
        columns = sorted(columns)
        total = self.long[-1]
        grid, marks = [], []
        for s, t in [(-1, t) for t in reversed(columns[1:] if columns[0] == 0 else columns)] + [(1, t) for t in columns]:
            w = smooth(*self.along, self.point(t, 0).y) if t > self.turn else 0
            row, mark = [], []
            quick = smooth(self.along[0] - .015, self.along[0] + .070, self.point(t, 0).y) if t > self.turn - .03 else 0
            for k in rows:
                (z0, d0), (z1, d1) = self.mid[k], self.side[k]
                z, d = z0 + (z1 - z0) * w, d0 + (d1 - d0) * (max(w, quick) if k >= ledge else w)
                stop = self.at_y(self.end(z1))
                u = t if t <= self.turn else self.turn + (t - self.turn) * (stop - self.turn) / (total - self.turn)
                near = smooth(stop - .075, stop, u) if t > self.turn else 0
                flared = lambda d: d - flare * near * smooth(.0, .02, d)
                d = flared(d)
                if k in fading:
                    # The crease runs out before the arch.
                    (za, da), (zb, db) = ((z_, flared(d_)) for z_, d_ in ends)
                    d += (da + (db - da) * (z - za) / (zb - za) - d) * smooth(stop - .10, stop - .03, u) * (t > self.turn)
                p = self.point(u, d)
                extra = hollow(self.point(t, 0).x, k) if hollow else 0
                if extra:
                    p = self.point(u, d + extra)
                row.append(Vector((s * p.x, p.y, z)))
                mark.append(bool(extra))
            grid.append(row)
            marks.append(mark)
        # At the arch the skin turns inwards, so that it has a thickness.
        for i in (0, -1):
            back = [p - Vector((math.copysign(.040, p.x), 0, 0)) for p in grid[i]]
            grid.insert(0 if i == 0 else len(grid), back)
            marks.insert(0 if i == 0 else len(marks), [False] * len(back))
        middle_ = Vector((0, 1.2 if self.front else -1.2, .40))   # from here its faces look outwards
        lit = lambda i, k: marks[i][k] or marks[i + 1][k] or marks[i][k + 1] or marks[i + 1][k + 1]
        o = grid_of(grid, lambda c: Vector((c.x, c.y - middle_.y, (c.z - .40) * .3)), TRIM, lit if hollow else None, dark)
        finish(o, 32)
        return o


FRONT_BUMPER = Bumper(True, [(0, 2.0615), (.25, 2.053), (.45, 2.033), (.60, 2.0015), (.659, 1.978), (.694, 1.956), (.721, 1.920), (.737, 1.860), (.750, 1.780), (.761, 1.700), (.780, 1.600), (.800, 1.520), (.815, 1.470)],
                      [(.546, .080), (.5445, .034), (.542, .014), (.5365, .005), (.529, .001), (.522, 0), (.505, .0002), (.440, .0028), (.4275, .0045), (.4245, .0055), (.4235, .0095), (.4215, .0105), (.4115, .022), (.4095, .0235), (.4060, .029), (.4040, .031), (.345, .068), (.308, .0855), (.306, .087), (.2915, .093), (.2895, .0935), (.262, .092), (.246, .096), (.234, .108), (.230, .125), (.240, .220)],
                      [(.550, .050), (.5495, .030), (.5475, .0125), (.542, .0045), (.535, .001), (.528, 0), (.512, .0002), (.440, .002), (.4145, .0033), (.4115, .0040), (.4105, .0075), (.4085, .0085), (.401, .012), (.400, .013), (.396, .016), (.394, .017), (.345, .036), (.308, .045), (.306, .0455), (.2915, .0475), (.2895, .048), (.262, .047), (.246, .049), (.234, .055), (.230, .065), (.240, .110)],
                      Curve((.235, 1.600), (.300, 1.592), (.380, 1.577), (.455, 1.548), (.515, 1.500), (.545, 1.470)), (1.930, 1.600))
REAR_BUMPER = Bumper(False, [(0, -1.9525), (.30, -1.947), (.50, -1.928), (.62, -1.897), (.686, -1.872), (.715, -1.828), (.729, -1.764), (.745, -1.682), (.761, -1.602), (.772, -1.530), (.783, -1.470)],
                     [(.552, .100), (.5525, .052), (.5515, .028), (.547, .012), (.5385, .0035), (.530, .0006), (.523, 0), (.459, .0012), (.4555, .0022), (.4540, .0068), (.4515, .0078), (.410, .0200), (.3725, .0330), (.3685, .0332), (.3505, .0140), (.3470, .0132), (.3445, .0160), (.3435, .024), (.345, .100)],
                     [(.535, .060), (.5365, .034), (.535, .018), (.530, .0075), (.520, .002), (.511, .0004), (.504, 0), (.4205, .0008), (.4170, .0018), (.4155, .0058), (.4130, .0066), (.375, .0100), (.3380, .0130), (.3340, .0132), (.3150, .0135), (.3100, .0140), (.3070, .017), (.3055, .024), (.307, .070)],
                     Curve((.300, -1.648), (.416, -1.595), (.537, -1.525)), (-1.860, -1.560))
HOLES = ((0, .3845, .045, 15, 19), (.3920, .5570, .064, 13, 17))   # intake and fog lamps: from x to x, depth, from row to row


def front_hollow(x, k):
    for a, b, d, k0, k1 in HOLES:
        if a <= abs(x) < b and k0 <= k <= k1:
            return d
    return 0


def registration(at, back):
    """A French number plate, whose figures stay on in the version for 16 to 68 m: pale parts as small as these would be dropped one by one."""
    *board, text = number_plate(at, back, TRIM, PLATE, (.470, .100), label=PLATE_TEXT)
    return board + badges.marked(1)(lambda: [text])()


def bumpers(parts):
    b = FRONT_BUMPER
    xs = [0, .07, .14, .21, .28, .335, .3830, .3860, .3905, .3935, .435, .475, .515, .5555, .5585, .600, .640]
    rest = [t for t in np.linspace(b.at_x(.640), b.long[-1], 24)[1:]]
    parts.append(b.build([b.at_x(x) for x in xs] + rest, hollow=front_hollow, fading=(8, 9, 10, 11)))
    # Three blades in the intake, clear fluted fog lamps beside it.
    for z in (.3745, .3475, .3205):
        rows = [[Vector((x, b.point(b.at_x(abs(x)), 0).y - d, z + h)) for d, h in ((.105, .0035), (.054 + (.3745 - z) * .60, .0022), (.054 + (.3745 - z) * .60, -.0030), (.105, -.0040))] for x in np.linspace(-.3825, .3825, 11)]
        parts.append(grid_of(rows, (0, 1, 0), TRIM))
    c = [Vector(p) for p in ((.396, 1.950, .3115), (.549, 1.9175, .3115), (.552, 1.9625, .4065), (.396, 1.996, .4065))]
    out = Vector((.12, 1, -.3)).normalized()

    def fog(u, v, d):
        return c[0].lerp(c[1], u).lerp(c[3].lerp(c[2], u), v) + out * d
    # A bevelled border and, behind its window, a mirrored trough that is steep at the ends, with the small bulb in it. It stays dark at night, because these lamps
    # are off in ordinary driving.
    keep = badges.marked(1)(sheet)
    u0, u1, v0, v1 = .050, .950, .085, .915
    rect = lambda a, b, e, g: [(a, e), ((a + b) / 2, e), (b, e), (b, g), ((a + b) / 2, g), (a, g), (a, e)]
    rings = [[fog(u, v, d) for u, v in rect(a, 1 - a, e, 1 - e)] for a, e, d in ((0, 0, -.012), (0, 0, -.0045), (.010, .017, -.0010))] + [[fog(u, v, d) for u, v in rect(u0, u1, v0, v1)] for d in (.0015, -.0060)]
    border = keep(rings, STEEL, -out)
    finish(border, 25)
    side_ = lambda t: math.copysign(abs(t) ** .8, t)
    deep = lambda s, t: -.0050 - .0270 * (1 - abs(s) ** 3.2) * (1 - abs(t) ** 2.6)
    trough = sheet([[fog(u0 + (u1 - u0) * (1 + s) / 2, v0 + (v1 - v0) * (1 + t) / 2, deep(s, t)) for t in map(side_, np.linspace(-1, 1, 11))] for s in map(side_, np.linspace(-1, 1, 15))], REFLECTOR, -out)
    finish(trough, 80)
    bulb = turned([(-.0300, .0075), (-.0165, .0070), (-.0125, .0045), (-.0115, 0)], 12, REFLECTOR, fog(.5, .52, 0), out)
    finish(bulb, 60)
    # The moulded lines of the glass: hairlines, left out from 16 m on.
    lines_ = [badges.marked(2)(sheet)([[fog(u, v - .006, -.0016), fog(u, v + .006, -.0016)] for u in (a, b)], PRESSED, -out) for v, a, b in ((.36, .36, .64), (.50, .24, .76), (.62, .30, .70), (.74, .16, .44))]
    parts += both([border, trough, bulb, *lines_])
    parts += registration(Vector((0, 2.0705, .4215)), False)
    b = REAR_BUMPER
    xs = [0, .08, .16, .212, .223, .235, .29, .341, .352, .363, .43, .51, .58, .640]
    rest = [t for t in np.linspace(b.at_x(.640), b.long[-1], 20)[1:]]
    tail_ = b.build([b.at_x(x) for x in xs] + rest, flare=0, ledge=11)
    for v in tail_.data.vertices:
        # The ledge along its lower edge rises over the exhaust.
        if v.co.x < 0 and v.co.z < .371 and v.co.y < -1.80:
            v.co.z += .010 * smooth(-.364, -.341, v.co.x) * (1 - smooth(-.236, -.211, v.co.x))
    parts.append(tail_)
    # A notch for a screw in the ledge on either side.
    y0 = b.point(b.at_x(.444), 0).y
    at_ = lambda x, z: Vector((.444 + x, y0 + float(np.interp(z, (.3505, .3685, .3725, .41), (.0140, .0332, .0330, .020))) - .0010, z))
    low_ = [(.013 * math.cos(q), .3620 + .0105 * math.sin(q)) for q in np.linspace(math.pi, math.tau, 9)]
    face_ = [make("notch", [at_(*p) for p in ring_], [list(range(len(ring_)))], TIRE) for ring_ in (low_ + [(.013, .3683), (-.013, .3683)], [(-.013, .3687), (.013, .3687), (.011, .3755), (-.011, .3755)])]
    for o in face_:
        if o.data.polygons[0].normal.y > 0:
            o.data.flip_normals()
    parts += both([arch_band(Skin(tail_)), *face_]) + exhaust()


def arch_band(bumper):
    """The rear bumper ends in a band of its own along the arch, which goes on where the lip above it is cut off level."""
    at_bumper, at_wheel = Curve((.300, -1.648), (.416, -1.595), (.537, -1.525)), Curve((.300, -1.580), (.349, -1.566), (.433, -1.530), (.537, -1.457))
    edge = Curve((.300, .776), (.35, .784), (.43, .792), (.537, .797))
    rows = []
    for z in np.linspace(.300, .5365, 9):
        yb, yw, xw = at_bumper(z), at_wheel(z), edge(z)
        h = SIDE_R.shoot(bumper, (yb - .012, min(max(z, .312), .520)))
        xb = h[0].x if h else .75
        rows.append([Vector((x, y, z)) for y, x in ((yb + .001, xb - .030), (yb + .001, xb + .0005), (yb + .005, xb + .0045), (yb + (yw - yb) * .35, xb + (xw - xb) * .33), (yb + (yw - yb) * .7, xb + (xw - xb) * .70), (yw - .004, xw), (yw, xw - .003), (yw, xw - .050))])
    low_, top_ = ([Vector((min(p.x, deep) if deep < .74 else p.x - .025, p.y, p.z + d)) for p in r] for r, deep, d in ((rows[0], .75, -.003), (rows[-1], .70, .003)))
    rim_ = [Vector((p.x - .004, p.y, p.z + .0028)) for p in rows[-1]]
    o = grid_of([low_] + rows + [rim_, top_], lambda c: Vector((1, .3 * (c.y + 1.56), 0)), TRIM)
    finish(o, 40)
    return o


def exhaust():
    """An oval pipe that ends just behind the bumper's edge."""
    n, at = 20, Vector((-.299, 0, .306))
    ring_ = lambda y, r: [at + Vector((r * .043 * math.cos(a), y, r * .0262 * math.sin(a))) for a in np.linspace(0, math.tau, n + 1)]
    from_middle = lambda c: Vector((c.x - at.x, 0, c.z - at.z))
    out = [grid_of([ring_(-1.62, .90), ring_(-1.8830, 1.0)], from_middle, STEEL), grid_of([ring_(-1.8830, 1.0), ring_(-1.8895, .985), ring_(-1.8895, .91)], lambda c: from_middle(c) * .1 + Vector((0, -.1, 0)), RIM),
           grid_of([ring_(-1.8895, .91), ring_(-1.87, .89), ring_(-1.76, .80)], lambda c: -from_middle(c), TIRE)]
    return out + [tube([(-.299, -1.64, .306), (-.299, -1.50, .300), (-.24, -1.30, .290), (-.10, -1.0, .27)], .026, TRIM, 8), box((-.08, -1.60, .330), (.62, .20, .11), TIRE, .045, 3)]


# --- Tail -----------------------------------------------------------------------------------------------------------------------
HATCH_SIDE = [(.505, 1.330), (.530, 1.270), (.554, 1.200), (.587, 1.090), (.607, 1.010), (.622, .940), (.640, .880), (.651, .800), (.651, .7215)]
LAMP_LOW = [(.353, -1.8425, .5755), (.600, -1.8300, .5725), (.683, -1.8205, .5735), (.7145, -1.682, .5665)]
LAMP_TOP = [(.353, -1.8455, .7125), (.601, -1.8285, .7075), (.678, -1.8090, .6975), (.7005, -1.760, .6975)]


def lid(skin):
    return both([gap(skin, [(JOINT(y), y) for y in np.linspace(.868, 1.868, 40)]), gap(skin, HATCH_SIDE, .0065, FROM_BACK)])


def tail_lamps(skin):
    """Seen from the middle: red with ribs; red over white; red; amber, which turns around the corner."""
    fields = [(.353, .4415), (.4415, .5240), (.5240, .6065), (.6065, .664)]
    marks, kinds = [], []
    for i, (a, b) in enumerate(fields):
        n = (9, 8, 3, 2)[i]
        xs = list(np.linspace(a, b, n + 1))
        marks += xs if not marks else xs[1:]
        kinds += [i] * n
    cols = []

    def rear(line, x):
        a, b = (line[0], line[1]) if x < line[1][0] else (line[1], line[2])
        return Vector(a).lerp(Vector(b), (x - a[0]) / (b[0] - a[0]))
    for x in marks:
        cols.append((rear(LAMP_LOW, x), rear(LAMP_TOP, x)))
    for t in range(1, 5):
        p = []
        for line in (LAMP_LOW, LAMP_TOP):
            a, b, c = rear(line, .664), Vector(line[2]), Vector(line[3])
            q = b + (c - b).normalized() * .015
            k = t / 4
            v = a.lerp(b, k).lerp(b.lerp(q, k), k)
            # Around the corner the glass stands a little proud of the metal.
            way = Vector((math.sin(k * 1.2), -math.cos(k * 1.2), 0))
            h = skin.hit(v + way * .1, -way)
            p.append(v + way * max((h[0] - v).dot(way) + .0060, 0) if h else v)
        cols.append(tuple(p))
        kinds.append(3)
    a, b = cols[-1]
    for t in np.linspace(0, 1, 7)[1:]:
        pair = []
        for p in (a.lerp(Vector(LAMP_LOW[3]), t), b.lerp(Vector(LAMP_TOP[3]), t)):
            # Along the flank it stands a little proud of the metal.
            h = SIDE_R.shoot(skin, (p.y, p.z))
            pair.append(Vector((max(p.x, h[0].x + .0075) if h else p.x, p.y, p.z)))
        cols.append(tuple(pair))
        kinds.append(3)
    n = len(cols)
    normal = []
    for i in range(n):
        e = cols[min(i + 1, n - 1)][0] + cols[min(i + 1, n - 1)][1] - cols[max(i - 1, 0)][0] - cols[max(i - 1, 0)][1]
        normal.append(Vector((-e.y, e.x, 0)).normalized() * -1)
    if normal[0].y > 0:
        normal = [-v for v in normal]

    def at(u, v, d):
        i = int(round(u))
        kind = kinds[min(i, n - 2)]
        rib = .0005 * (i % 2) if kind == 0 or i > n - 11 else 0
        line = -.0022 if abs(v - .485) < .002 else 0
        return cols[i][0].lerp(cols[i][1], v) + normal[i] * (d + rib + line)

    def colour(u, v):
        k = kinds[min(int(u), n - 2)]
        return AMBER if k == 3 else (RED if v > .492 else PRESSED) if k == 1 else TAIL
    # Below it lies a black foot, which ends in a point beyond the glass.
    foot = [(Vector((.286, cols[0][0].y - .003, .5755)), Vector((.286, cols[0][0].y - .003, .5755)))] + cols
    ahead = [normal[0]] + normal
    right = [slab(lambda u, v, d: foot[int(u)][0] + ahead[int(u)] * (d + .001) + Vector((0, 0, -.0245 * (1 - v) - .0012)), list(range(n + 1)), [0, .06, .94, 1], TRIM, .020, .002), slab(at, list(range(n)), [0, .03, .470, .485, .500, .578, .97, 1], colour, .020, .003)]
    # From 16 m on the amber corner keeps its shape, or the paint beside it breaks through.
    amber = [k for k, m in enumerate(right[1].data.materials) if m == mat(AMBER)]
    right[1].data.attributes.new("badge", "INT", "FACE").data.foreach_set("value", [1 if q.material_index in amber else 0 for q in right[1].data.polygons])
    # The reversing lamp: the lower half of the second field.
    white = lambda u, v, d: rear(LAMP_LOW, .4430 + .0795 * v).lerp(rear(LAMP_TOP, .4430 + .0795 * v), .030 + .440 * u) + Vector((.10, -1, 0)).normalized() * (d + .0022)
    right += pressed(white, list(np.linspace(0, 1, 25)), [0, 1], (0, 1, 0), .00006)   # its flutes lie level
    # Thin dark lines part the fields.
    for x in (.4415, .5240, .6065):
        right.append(sheet([[rear(LAMP_LOW, x + s).lerp(rear(LAMP_TOP, x + s), q) + Vector((.10, -1, 0)).normalized() * .0021 for q in (.03, .97)] for s in (-.0009, .0009)], CLARET, (0, 1, 0)))
    for x, z in ((.369, .700), (.364, .595), (.533, .643)):
        p = rear(LAMP_LOW, x).lerp(rear(LAMP_TOP, x), (z - .575) / .135)
        right.append(turned([(-.002, .0050), (.0030, .0046), (.0030, 0)], 8, RIM, p, (0, -1, 0)))
    for z in (.688, .586):
        i = n - 7
        p = at(i, (z - .573) / .125, 0)
        right.append(turned([(-.002, .0050), (.0030, .0046), (.0030, 0)], 8, RIM, p, normal[i]))
    return right


def tail(parts, skin):
    back = on(skin, FROM_BACK)
    right = tail_lamps(skin)
    # Black blocks beside the plate, whose lamps shine on it from both sides.
    rows = []
    for x, d in ((.2845, -.020), (.2845, .010), (.2875, .013), (.3490, .011), (.3520, .008), (.3520, -.020)):
        rows.append([Vector((x, REAR + BOW_B * x * x - d - e, z)) for z, e in ((.5765, -.02), (.5765, -.003), (.5800, 0), (.7150, 0), (.7185, -.003), (.7205, -.02))])
    right.append(grid_of(rows, (0, -1, 0), TRIM))
    right.append(box((.2835, REAR + .006, .648), (.004, .012, .070), PLATE, .001, 1))
    # The strip between the lamps and the bumper runs on around the corner.
    point = corner_board(skin, (.560, -1.700), -1)
    right.append(slab(lambda u, v, d: point(u, v, d + .004), list(np.linspace(angle((.56, -1.70), .652, -1.81, -1), angle((.56, -1.70), .7155, -1.673, -1), 10)), [.5460, .5505, .5640, .5655], TRIM, .008))
    parts += both(right)
    plate = registration(Vector((0, REAR + .003, .6505)), True)
    parts += plate
    parts.append(lock(skin, 0, .7775, .0135, FROM_BACK, TIRE))
    spot = lambda x, z: badges.Place(back(x, z, .0015), Vector((.16 * x, -1, 0)))
    parts += badges.fiat_abarth(spot(-.462, .7585), .222, .028) + badges.ritmo_130(spot(.5095, .7660), .241, .0345)
    spoiler(parts, skin)
    wash(parts, skin)


# Sections of the spoiler: foot on the hatch (x, z), lip (x, y, z), and the front edge of its flat top (x, y, z), from which it drops to the hatch.
SPOILER = [((0, .873), (0, -1.752, .955), (0, -1.718, .9505)), ((.15, .873), (.15, -1.751, .955), (.15, -1.717, .9505)), ((.30, .873), (.30, -1.747, .955), (.30, -1.713, .9505)), ((.395, .873), (.400, -1.7405, .9535), (.395, -1.708, .949)),
           ((.435, .876), (.436, -1.734, .956), (.428, -1.700, .952)), ((.470, .883), (.472, -1.723, .963), (.462, -1.684, .961)), ((.515, .896), (.522, -1.707, .9745), (.510, -1.656, .977)), ((.550, .909), (.562, -1.694, .983), (.548, -1.630, .987)),
           ((.570, .917), (.590, -1.685, .987), (.572, -1.614, .990)), ((.584, .922), (.606, -1.678, .987), (.586, -1.606, .9905)), ((.592, .926), (.614, -1.671, .986), (.594, -1.603, .990)), ((.596, .928), (.6175, -1.662, .985), (.598, -1.602, .989))]


def spoiler(parts, skin, light=None):
    """The black blade at the foot of the rear window: a hollow face up to a sharp lip, flat behind it, its ends turned up beside the glass and cut off blunt."""
    back = on(skin, FROM_BACK)
    chosen = [SPOILER[i] for i in {"far": (0, 3, 7, 10), "tiny": (0, 4, 10)}[light]] if light else SPOILER
    side_of = Curve(*sorted((z, x) for x, z in HATCH_SIDE))
    out = Vector((0, -1, 0))
    rows = []
    for s, (f, l, e) in [(-1, v) for v in reversed(chosen[1:])] + [(1, v) for v in chosen]:
        lip_, foot, top_ = Vector((s * l[0], l[1], l[2])), back(s * f[0], f[1], 0), Vector((s * e[0], e[1], e[2]))
        base = FROM_TOP.shoot(skin, (s * (e[0] - .001), e[1] + .010))[0]
        k = 1 - l[0] / .75
        if light:
            rows.append([foot + out * .004, lip_, top_, base])
            continue
        rows.append([foot - out * .004, foot + out * .006, foot.lerp(lip_, .35) - out * .010 * k, foot.lerp(lip_, .70) - out * .008 * k, lip_ - Vector((0, -.0005, .010)), lip_ - Vector((0, 0, .003)), lip_ + Vector((0, .0025, 0)),
                     lip_ + Vector((0, .008, .0008)), lip_.lerp(top_, .5) + Vector((0, 0, .001)), top_ + Vector((0, -.006, .0004)), top_ + Vector((0, .0005, -.004)), base - Vector((0, 0, .006))])
    for i in (0, -1):
        # The end is a flat wall down to the hatch.
        r = rows[i]
        rows.insert(0 if i == 0 else len(rows), [r[0].lerp(r[-1], min(max((p - r[0]).dot(r[-1] - r[0]) / (r[-1] - r[0]).length_squared, 0), 1)) for p in r])
    o = grid_of(rows, lambda c: (0, -1, .6), TRIM)
    finish(o, 42)
    parts.append(o)


def wash(parts, skin):
    """Wiper and washer of the rear window."""
    p = on(skin, FROM_BACK)
    foot = Vector((-.060, -1.660, .960))
    parts.append(turned([(-.012, .019), (.008, .019), (.017, .013), (.019, 0)], 14, TRIM, foot, (0, -.35, 1)))
    elbow, tip = p(-.262, 1.026, .026), p(-.302, 1.102, .018)
    parts.append(tube([foot + Vector((0, 0, .014)), foot.lerp(elbow, .2) + Vector((0, -.008, .010)), elbow, tip], .0052, TRIM, 6))
    parts.append(tube([p(-.233 - .150 * t, 1.005 + .220 * t, .013) for t in np.linspace(0, 1, 7)], .0050, TRIM, 5))
    h = FROM_TOP.shoot(skin, (0, -1.085))[0]
    parts.append(box(h + Vector((0, 0, .004)), (.022, .028, .014), TRIM, .004, 2))


# --- Wheels ---------------------------------------------------------------------------------------------------------------------
def wheel():
    """A slightly domed disc with a soft edge, four round bites out of it and four deep pockets for the bolts. It stands in the drum of a stepped rim: between
    both lies a channel of bare metal, and the bites have walls of metal before it gets dark behind them."""
    t = .0925
    tire = [(.0755, .1845), (.0875, .203), (t, .224), (.0900, .252), (.0825, .271), (.069, .2835), (.036, RADIUS), (.031, .283), (.026, RADIUS), (-.060, .2870), (-.084, .268), (-t, .224)]
    floor, drum, dark = .0360, .1625, .0170
    parts = [spin([(x, r, TIRE if i else None) for i, (x, r) in enumerate(tire)], 24),
             spin([(-.02, .1540, None), (.0100, .1590, TIRE), (floor, drum, STEEL), (.0650, .1715, STEEL), (.0705, .1738, RIM), (.0735, .1838, RIM), (.0790, .1860, RIM), (.0765, .1884, RIM)], 24), spin([(-.0195, 0, None), (-.0195, .1545, TIRE)], 12),
             spin([(-.070, .2350, None), (-.064, 0, TIRE)], 12)]   # closes the inner side: one looks at it from behind and from below
    dome = lambda r: .0880 - .0240 * (r / .138) ** 2.4
    R, bite, bite_at, pocket_r, pocket_at, soft = .1380, .0480, .1420, .0225, .0490, .0036
    d = bite_at
    half = math.acos((R * R + d * d - bite * bite) / (2 * R * d))
    inner = math.acos((bite * bite + d * d - R * R) / (2 * bite * d))
    points, faces, mats = [], [], []

    def outline(R, bite):
        """The disc's edge, and for each point whether it lies on a bite."""
        half, inner = math.acos((R * R + d * d - bite * bite) / (2 * R * d)), math.acos((bite * bite + d * d - R * R) / (2 * bite * d))
        ring_ = []
        for q in range(4):
            c = q * math.pi / 2
            ring_ += [Vector((R * math.cos(a), R * math.sin(a))) for a in np.linspace(c + half, c + math.pi / 2 - half, 6)]
            c += math.pi / 2
            m = Vector((d * math.cos(c), d * math.sin(c)))
            ring_ += [m + Vector((math.cos(c + math.pi - a), math.sin(c + math.pi - a))) * bite for a in np.linspace(-inner, inner, 9)[1:-1]]
        return ring_

    def face(ps, want, material):
        """A face that looks along want."""
        n = (ps[1] - ps[0]).cross(ps[-1] - ps[0])
        ps = ps if n.dot(want) > 0 else ps[::-1]
        faces.append(list(range(len(points), len(points) + len(ps))))
        points.extend(ps)
        mats.append(material)
    at = lambda p, x: Vector((x, p.x, p.y))
    level = lambda p: dome(p.length)
    edge_, rim_ = outline(R, bite), outline(R - soft, bite + soft)
    holes = [[Vector((pocket_at * math.cos(c) + pocket_r * math.cos(a), pocket_at * math.sin(c) + pocket_r * math.sin(a))) for a in np.linspace(0, math.tau, 12, endpoint=False)] for c in np.linspace(math.pi / 4, math.pi * 7 / 4, 4)]
    loops, vs, edges = [rim_] + holes, [], []
    for loop in loops:
        n = len(vs)
        vs += loop
        edges += [(n + i, n + (i + 1) % len(loop)) for i in range(len(loop))]
    extra = [Vector((r * math.cos(a), r * math.sin(a))) for r, k, o in ((.086, 16, 0), (.112, 16, math.pi / 16)) for a in np.linspace(0, math.tau, k, endpoint=False) + o]
    extra = [p for p in extra if badges.within([tuple(q) for q in rim_], p) and min((p - q).length for loop in loops for q in loop) > .009] + [Vector((0, 0))]
    v, _, f, *_ = delaunay_2d_cdt(vs + extra, edges, [], 1, 1e-7)
    ahead = Vector((1, 0, 0))
    for g in f:
        if sum(badges.within([tuple(q) for q in loop], tuple(sum((v[i] for i in g), Vector((0, 0))) / 3)) for loop in loops) % 2:
            face([at(v[i], level(v[i])) for i in g], ahead, RIM)
    low = lambda p: level(p) - .0024
    n = len(edge_)
    for i in range(n):
        a, b, e, g = edge_[i], edge_[(i + 1) % n], rim_[i], rim_[(i + 1) % n]
        away = (a + b - e - g)
        away = Vector((0, away.x, away.y)).normalized()
        face([at(e, level(e)), at(g, level(g)), at(b, low(b)), at(a, low(a))], ahead + away * .5, RIM)
        arm = i % 13 < 5   # the disc's own edge; the others lie on a bite
        end = floor if arm else dark
        face([at(a, low(a)), at(b, low(b)), at(b, end), at(a, end)], away, STEEL)
        if arm:   # the floor of the channel
            k = drum / R
            face([at(a, floor), at(b, floor), at(b * k, floor), at(a * k, floor)], ahead, STEEL)
            for p, w in ((a, i % 13 == 0), (b, i % 13 == 4)):
                if w:   # and the wall it shows to the bite beside it
                    m = min((Vector((math.cos(c), math.sin(c))) for c in np.arange(4) * math.pi / 2), key=lambda c: -c.dot(p))
                    face([at(p, floor), at(p * k, floor), at(p * k, dark), at(p, dark)], at(m * p.length - p, 0), STEEL)
    for hole_ in holes:
        c = sum(hole_, Vector((0, 0))) / 12
        for a, b in zip(hole_, hole_[1:] + hole_[:1]):
            face([at(a, level(a)), at(b, level(b)), at(b, .0520), at(a, .0520)], at(c * 2 - a - b, 0), RIM)
        face([at(p, .0520) for p in hole_], ahead, STEEL)
    disc = mesh([tuple(p) for p in points], faces, mats)
    bm = bmesh.new()
    bm.from_mesh(disc.data)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6)
    bm.to_mesh(disc.data)
    bm.free()
    parts.append(disc)
    for c in np.linspace(math.pi / 4, math.pi * 7 / 4, 4):
        parts.append(spin([(.0815, 0, None), (.0815, .0085, RIM), (.0790, .0120, RIM), (.054, .0125, RIM)], 6, (pocket_at * math.cos(c), pocket_at * math.sin(c))))
    parts += badges.abarth_cap(badges.Place((.0876, 0, 0), (1, 0, 0)), .0266)
    for o in parts:
        finish(o, 36)
        o.data.transform(Matrix.Rotation(.07, 4, "X"))   # or the baked shade gets a dark line where the rings are closed
    return join("wheel", parts)


# --- All of it ------------------------------------------------------------------------------------------------------------------
def interior(parts):
    cabin(parts, SEAT_AT, [math.pi / 2, math.pi * 7 / 6, math.pi * 11 / 6], .330, .900, .640, shelf=(-1.36, .930, .36))
    CAR.beside_wheels(parts, wider(ARCH_B))
    parts += looking_glass(.215, 1.245, (0, 1.315))


def build():
    parts, panes = [], []
    skin, screen = shell(parts, panes)
    parts += both(sides(skin)) + one_sided(skin) + lid(skin)
    face(parts, skin, screen)
    tail(parts, skin)
    bumpers(parts)
    interior(parts)
    return done(parts, panes, wheel())


def least(p):
    """The arch lips stand far out and would darken whole patches of the flank above them, because the sky is only sampled at its few corners.
    So would the bumper the amber corner of the tail lamps, from 16 m on."""
    if p.y < -1.66 and .560 < p.z < .71 and abs(p.x) > .600:
        return .62
    return .74 if .50 < p.z < .86 and abs(abs(p.x) - flank_x(p.y, p.z)) < .005 else 0


def patch_of(points, material):
    """One flat face that looks ahead."""
    o = make("patch", [Vector(p) for p in points], [[0, 1, 2, 3]], material)
    if o.data.polygons[0].normal.y < 0:
        o.data.flip_normals()
    return o


def alike(hull):
    """Splits the warped quads of the left side along the same diagonals as those of the right, or the paint breaks through the mirrored windows there."""
    me = hull.data
    me.calc_loop_triangles()
    key = lambda p: (round(abs(p.x), 4), round(p.y, 4), round(p.z, 4))
    quads, half = {}, {}
    for t in me.loop_triangles:
        half.setdefault(t.polygon_index, []).append({key(me.vertices[i].co) for i in t.vertices})
    for q in me.polygons:
        if len(q.vertices) == 4 and q.center.x > .05:
            a, b = half[q.index]
            quads[frozenset(a | b)] = a & b
    bm = bmesh.new()
    bm.from_mesh(me)
    for f in list(bm.faces):
        if len(f.verts) == 4 and f.calc_center_median().x < -.05:
            ends = quads.get(frozenset(key(v.co) for v in f.verts), ())
            pair = [v for v in f.verts if key(v.co) in ends]
            if len(pair) == 2 and not any(set(e.verts) == set(pair) for e in f.edges):
                bmesh.utils.face_split(f, *pair)
    bm.to_mesh(me)
    bm.free()


def traffic(level):
    """The car in the distance: the shell on a few stations, its black parts as decals, and simple versions of bumpers, lips and spoiler."""
    far = level == "far"
    stations = [REAR, -1.79, -1.66, -1.36, -1.12, -.90, .10, .84, 1.20, 1.60, 1.85, FRONT] if far else [REAR, -1.78, -1.45, -1.10, -.90, .85, 1.80, FRONT]
    parts, hull = CAR.light(level, stations)
    alike(hull)
    skin = Skin(hull)
    parts += [decal(hull, FROM_FRONT, GRILLE, TRIM, .004), decal(hull, FROM_BACK, box_of(-.353, .353, .560, .727), TRIM, .004), decal(hull, FROM_TOP, mirror_x(SCUTTLE[:7] + [(.724, .74), (0, .86)]), TIRE, .004),
              decal(hull, FROM_FRONT, [(SLANTED[4][1], .535), (SLANTED[0][1], .535), (SLANTED[0][0], .69), (SLANTED[4][0], .69)], TRIM, .006)]
    right = [decal(hull, FROM_FRONT, circle((x, z), r, 8 if far else 5), LAMP, .008) for (x, _, z), r in LAMPS]
    right += [decal(hull, FROM_FRONT, [(.6485, .537), (.690, .540), (.690, .637), (.650, .637)], AMBER, .005), decal(hull, SIDE_R, [(1.93, .537), (1.753, .545), (1.838, .637), (1.93, .637)], AMBER, .005), decal(hull, FROM_BACK, box_of(.353, .6065, .575, .710), TAIL, .006), decal(hull, FROM_BACK, box_of(.6065, .690, .575, .700), AMBER, .006),
              decal(hull, SIDE_R, [(-1.90, .572), (-1.700, .568), (-1.765, .698), (-1.90, .700)], AMBER, .005),
              decal(hull, SIDE_R, PILLAR[:7] + [(.880, .904), (.748, .867), (.718, .885)], TIRE, .005), decal(hull, SIDE_R, [(-.283, .915), (-.400, .912), (-.430, 1.290), (-.330, 1.290)], TRIM, .007)]
    if far:
        right.append(decal(hull, FROM_BACK, box_of(.4415, .5240, .575, .640), PRESSED, .009))
    # The lips of the arches lie flat on the skin: as bands that lean out they stood open above the wheels.
    for inner, outer, y, a0, a1, n in ((ARCH_F, LIP_F, AXLE, 42, 173, 4), (ARCH_B, LIP_B, -AXLE, 7, 158, 5)):
        foot = Vector((y, .20))
        rays = [(crossing([tuple(p) for p in inner], (y, .20), a).lerp(foot, .22), crossing(outer, (y, .20), a).lerp(foot, -.03)) for a in np.radians(np.linspace(a0, a1, n + far))]
        right += [decal(hull, SIDE_R, [p[0], q[0], q[1], p[1]], TRIM, .004) for p, q in zip(rays, rays[1:])]
    right += [sill(level)]
    spoiler(parts, skin, level)
    for b, rows in ((FRONT_BUMPER, (1, 3, 7, 12, 17, 23)), (REAR_BUMPER, (1, 3, 8, 13, 15))):
        xs = (0, .40, .640) if far else (0, .640)
        parts.append(b.build([b.at_x(x) for x in xs] + [t for t in np.linspace(b.at_x(.640), b.long[-1], 5 if far else 4)[1:]], rows if far else rows[1:3] + rows[4:]))
    if far:
        parts.append(patch_of([(-.38, 2.002, .310), (.38, 2.002, .310), (.38, 2.020, .400), (-.38, 2.020, .400)], TRIM))
    if far:
        parts.append(box(MIRROR, (.138, .082, .096), TRIM))
    return [o for o in parts + both([o for o in right if o]) if o]


if __name__ == "__main__":
    run(Spec("ritmo", AXLE, RADIUS, .185, TRACK, .186, lambda p: True, lift=.016, far_only=traffic, disc=RIM, far_glass=False, bright=least), build)
