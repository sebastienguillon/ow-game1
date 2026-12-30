"""Audi 80 GL 1.6, the four-door saloon of the 1983 model year (type 81, "B2", before its new face of 1984). Run as in carkit.py.

Measured in photos of eight cars at once. What makes the shape: flat panels between a few straight lines, one sharp crease from the indicator to the tail
lamp, six side windows in bright frames under a dark drip rail that comes down behind them, a bonnet that hangs over the flat band of grille and lamps,
and a high, short tail with two lamps beside the plate.
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import badges
from classic_wheels import mesh
from family import *

AXLE, TRACK, RADIUS = 1.2705, (.700, .710), .286
FRONT, REAR = 2.095, -2.180
SEAT_AT = (.350, -.080, .450)
PLATE_TEXT = "8142 SG 69"

# How far both ends bend back towards the sides, over the distance from the middle: the edge of the bonnet, the face with the lamps below it, the tail.
BOW_TOP = Curve((0, 0), (.15, .001), (.30, .008), (.45, .024), (.60, .057), (.64, .071), (.70, .106), (.735, .140), (.80, .215))
BOW_FACE = Curve((0, .045), (.20, .047), (.369, .054), (.50, .064), (.636, .080), (.68, .092), (.71, .110), (.735, .140), (.80, .215))
BOW_TAIL = Curve((0, 0), (.44, .002), (.55, .009), (.64, .024), (.70, .043), (.746, .064), (.80, .100))
LEAN_F = Curve((.24, .16), (.285, .100), (.31, .058), (.34, .030), (.40, .014), (.50, 0), (.90, 0))
LEAN_B = Curve((.28, .26), (.34, .195), (.355, .175), (.385, .130), (.41, .098), (.43, .073), (.50, .046), (.59, .033), (.655, .021), (.79, .003), (.83, .005), (.87, .013), (.90, .020), (.95, .020))

# Heights in the middle of the car and at the side joint of the bonnet, where the ends are not yet bent.
ROOF = Curve((-1.140, 1.319), (-1.12, 1.327), (-1.08, 1.338), (-1.03, 1.346), (-.957, 1.352), (-.837, 1.3585), (-.715, 1.363), (-.594, 1.3655), (-.472, 1.3655), (-.35, 1.364), (-.228, 1.361), (-.07, 1.355), (.05, 1.348), (.166, 1.340), (.26, 1.329), (.333, 1.319), (.90, .900))
HOOD = Curve((.70, .926), (.80, .908), (.84, .899), (.887, .889), (1.00, .873), (1.20, .856), (1.40, .838), (1.61, .819), (1.78, .802), (1.90, .790), (2.00, .780), (2.045, .772), (2.070, .762), (2.085, .750), (FRONT, .729))
RAISED = Curve((.80, .0115), (1.10, .0115), (1.45, .0092), (1.70, .0056), (1.85, .0020), (1.95, 0))
WING_DROP = Curve((.76, .020), (.90, .036), (1.20, .033), (1.40, .027), (1.60, .022), (1.80, .017), (2.00, .010), (FRONT, .008))
BOOT = Curve((REAR, .858), (-2.172, .872), (-2.160, .884), (-2.145, .893), (-2.125, .899), (-2.10, .9035), (-2.00, .913), (-1.90, .922), (-1.80, .933), (-1.70, .943), (-1.60, .950), (-1.40, .960))

# The flank along the car: half widths and heights of its lines.
WIDTH = Curve((-2.114, .752), (-2.096, .756), (-2.00, .768), (-1.80, .782), (-1.60, .790), (-1.40, .797), (-1.15, .804), (-.80, .811), (-.30, .8155), (0, .8160), (.40, .811), (.80, .8025), (1.00, .7975), (1.20, .790), (1.40, .781), (1.60, .771), (1.80, .756), (1.90, .742), (1.955, .7345))
CREASE = Curve((-2.114, .759), (-2.0, .764), (-1.80, .764), (-1.60, .763), (-1.40, .761), (-1.15, .758), (-.80, .752), (-.50, .749), (-.20, .745), (.10, .740), (.40, .7345), (.70, .7295), (.90, .7215), (1.20, .7075), (1.40, .699), (1.60, .6905), (1.80, .681), (1.955, .673))
BOTTOM = Curve((-2.114, .424), (-2.00, .415), (-1.85, .403), (-1.73, .386), (-1.655, .370), (-1.58, .210), (-.90, .203), (.90, .203), (1.52, .210), (1.60, .336), (1.70, .330), (1.82, .320), (1.955, .318))
SHOULDER = Curve((-2.114, .869), (-1.90, .886), (-1.70, .900), (-1.50, .908), (-1.36, .902), (-1.29, .889), (-1.08, .887), (-.225, .866), (.457, .847), (.72, .842), (.95, .838), (1.20, .824), (1.40, .811), (1.60, .795), (1.80, .775), (1.955, .745))
SHOULDER_X = Curve((-2.114, .688), (-1.90, .715), (-1.70, .734), (-1.50, .743), (-1.36, .752), (-1.08, .7585), (-.225, .762), (.457, .757), (.72, .753), (.95, .748), (1.20, .742), (1.40, .737), (1.60, .730), (1.80, .718), (1.955, .7055))
BELT = Curve((-2.114, .888), (-1.90, .908), (-1.70, .926), (-1.55, .952), (-1.36, .948), (-1.29, .919), (-1.056, .912), (-.245, .8965), (.567, .871), (.72, .866), (.95, .860), (1.20, .846), (1.40, .832), (1.60, .815), (1.80, .794), (1.955, .762))
EDGE = Curve((-2.114, .905), (-1.80, .930), (-1.62, .956), (-1.54, .974), (-1.45, 1.036), (-1.30, 1.144), (-1.20, 1.215), (-1.10, 1.283), (-1.05, 1.310), (-.95, 1.324), (-.50, 1.336), (-.10, 1.328), (.15, 1.320), (.30, 1.312), (.70, 1.312))


def pane(y, z):
    """Half width in the plane of the side windows."""
    return .725 - (z - .906) * .4355 - (.010 * ((y + .2) / .9) ** 2 if y > -.2 else .003 * ((y + .2) / 1.1) ** 2)


def forward(s):
    return smooth(1.45, FRONT, s)


def aft(s):
    return smooth(-1.75, REAR, s)


def true(s):
    """Where the flank of a station lies along the car: both ends bend towards the middle."""
    return s - .140 * forward(s) + .066 * aft(s)


def wing(s):
    """0 beside the cabin, 1 along the bonnet, where the shoulder rolls over into the top."""
    return smooth(.80, .95, s)


def boot(s):
    return smooth(-1.56, -1.66, s)


def w(inward, nose=0.0):
    return lambda s: WIDTH(true(s)) - inward - nose * smooth(1.60, FRONT, s)


def belt_x(s):
    y = true(s)
    x = pane(y, BELT(y)) + .003
    x += (.7005 - x) * smooth(-1.30, -1.38, y)
    out = SHOULDER_X(y) - (.030 if y > 0 else .034)
    t = max(wing(s), boot(s))
    return x * (1 - t) + out * t


def up(share):
    """Lines in the plane of the windows, or beside bonnet and boot simply further in."""
    def z(s):
        y = true(s)
        return BELT(y) + (EDGE(y) - BELT(y)) * share * (1 - wing(s)) + .05 * share * wing(s)

    def x(s):
        y, t = true(s), max(wing(s), boot(s))
        return (pane(y, z(s)) + .004 * share) * (1 - t) + (belt_x(s) - .060 * share) * t
    return z, x


def bulge(t, d):
    """A point of the flank between crease and shoulder: at the share t of the way up, and d of the way in."""
    return (lambda s: CREASE(true(s)) * (1 - t) + SHOULDER(true(s)) * t), (lambda s: WIDTH(true(s)) * (1 - d) + SHOULDER_X(true(s)) * d)


low = lambda s: BOTTOM(true(s))
crease = lambda d: lambda s: CREASE(true(s)) + d
EDGE_Z, EDGE_X = up(1)
LINES = [Line(low, w(.086, .040), 1), Line(lambda s: low(s) + .012, w(.072, .034), 1, fine=True), Line(lambda s: max(low(s) + .035, .305), w(.060, .024), 1), Line(lambda s: max(low(s) + .070, .342), w(.043, .014), 2),
         Line(lambda s: max(low(s) + .110, .420), w(.018, .004), 1), Line(lambda s: max(low(s) + .150, .500), w(.004), 2), Line(.600, w(-.003), 2), Line(crease(-.008), w(.0006), 1, True, fine=True), Line(crease(0), w(0), 1, True),
         Line(crease(.010), w(.0048), 1, fine=True), Line(*bulge(.52, .48), 2), Line(lambda s: SHOULDER(true(s)), lambda s: SHOULDER_X(true(s)), 1), Line(lambda s: SHOULDER(true(s)) + .009, lambda s: SHOULDER_X(true(s)) - .008, 1, fine=True),
         Line(lambda s: BELT(true(s)), belt_x, 2), Line(*up(.45), 2), Line(*up(.88), 1), Line(EDGE_Z, EDGE_X, 1), Line(lambda s: EDGE_Z(s) + .15, lambda s: EDGE_X(s) - .07, 1)]


class Screen(Windscreen):
    """The pillar keeps its straight edge, but only close to the screen: further down lies the door, which knows nothing of it."""

    def flank(self, x, y):
        straight, (_, _, zh, _, _), (_, _, zf, _, _) = super().flank(x, y), *self.lines[:2]
        if straight is x:
            return x
        z0 = zh + (zf - zh) * min(max((y - self.head) / (self.foot - self.head), 0), 1)
        return lambda z: x(z) + (straight(z) - x(z)) * smooth(z0 - .15, z0 - .04, z)


GLASS_AT = Screen((.528, .288, 1.304, .045, .015), (.710, .737, .911, .095, .015), (.710, .777, .095), ((.730, .911), (.560, 1.304)), .026, (.050, .040), reach=1.05)
RIDGE = .465   # a soft line along the bonnet, which fades just before its front edge


def window(a, y):
    """Height in the plane of the rear window."""
    t = (-1.130 - (y - .19 * a * a)) / .495
    return 1.326 - .351 * t - .074 * a * a * (1 - t) + .004 * max(0, 4 * t * (1 - t))


def highest(a, b, r=.008):
    """The higher of two surfaces with a small round between them."""
    d = max(r - abs(a - b), 0) / r
    return max(a, b) + d * d * r * .25


def top(x, s):
    a = min(abs(x), .80)
    if s > .62:
        z = HOOD(s) + .030 * (.4225 - a * a) + RAISED(s) * min(max((.65 - a) / (.65 - RIDGE), 0), 1)
        return z - WING_DROP(s) * max(a - .65, 0) / .095 * (1 + .5 * max(a - .65, 0) / .095) / 1.5
    y = s + aft(s) * BOW_TAIL(a)
    lid = BOOT(s) + .035 * (.4160 - a * a) - .010 * smooth(-1.62, -1.85, s) * (max(a - .645, 0) / .04) ** 1.5
    roof = ROOF(y) - .050 * a * a - (.12 + .16 * smooth(-.65, -1.05, y)) * a ** 4
    if s < -1.0:
        k = smooth(-1.02, -1.15, y - .19 * a * a)
        roof = roof * (1 - k) + window(a, y) * k if y > -1.15 else window(a, y)
        return highest(roof, lid)
    return roof


def corner(s):
    front, back = smooth(.86, 1.02, s), smooth(-1.45, -1.62, s)
    return .024 + .014 * front + .020 * back + .008 * smooth(-1.05, -1.2, s) * (1 - back), .018 + .006 * front + .010 * back


def warp(x, y, z):
    a, f, b = abs(x), forward(y), aft(y)
    k = smooth(.716, .702, z)
    # Both aprons reach further down between the wheels than at the corners.
    z -= .020 * (1 - smooth(.45, .64, a)) * smooth(1.80, 2.06, y) * smooth(.46, .34, z) + .042 * (1 - smooth(.48, .64, a)) * smooth(-1.90, -2.12, y) * smooth(.52, .42, z)
    lean = LEAN_F(z) * (1 - .6 * smooth(.45, .72, a))
    return x, y - f * (BOW_TOP(a) * (1 - k) + BOW_FACE(a) * k) - smooth(1.75, FRONT, y) * lean + b * BOW_TAIL(a) + smooth(REAR + .20, REAR, y) * LEAN_B(z), z


def across(s):
    """Columns of the top from the edge to the middle, two of them beside the ridge of the bonnet."""
    base = [0, .05, .11, .18, .26, .36, .39, .48, .59, .72, .86, 1]
    if s < .95:
        return base
    x = COACH.flank(s)
    half = x(COACH.edge(s, x)) - corner(s)[0]
    r, j = min(max(1 - RIDGE / half, .20), .60), min(max(1 - .655 / half, .02), .12)
    return [0, j, j + (r - j) * .33, j + (r - j) * .66, r - .026, r - .008, r + .010, r + .06, r + .17, .72, .86, 1]


arc = 1 - np.sin(np.linspace(0, math.pi / 2, 11))
STATIONS = [*(REAR + .090 * arc), *np.linspace(-2.06, -1.72, 9), *np.linspace(-1.69, -1.48, 11), *np.linspace(-1.45, -1.20, 9), *np.linspace(-1.175, -.99, 11), *np.linspace(-.93, .06, 12), *np.linspace(.12, .96, 22), *np.linspace(1.01, 1.88, 14), *(FRONT - .170 * (1 - np.sin(np.linspace(0, math.pi / 2, 14))))]
COACH = Coach(STATIONS, LINES, top, corner, across, warp, .006, .008, screen=GLASS_AT)
COACH.valley = "flat"
COACH.cols = {None: ([.18, .40, .62, .78, .88, .95, 1], [.18, .40, .62, .78, .86, .92, .965, 1]), "far": 0, "tiny": 0}

ARCH_F = [(1.625, .235), (1.603, .369), (1.562, .463), (1.506, .542), (1.431, .599), (1.344, .628), (1.258, .637), (1.172, .626), (1.086, .590), (1.013, .530), (.953, .447), (.915, .375), (.891, .292), (.872, .235)]
ARCH_B = [(-.850, .235), (-.865, .320), (-.890, .360), (-.924, .425), (-.975, .497), (-1.036, .558), (-1.10, .598), (-1.18, .621), (-1.27, .629), (-1.352, .623), (-1.435, .598), (-1.506, .556), (-1.555, .506), (-1.600, .446), (-1.637, .375), (-1.665, .290), (-1.675, .235)]
FRONT_GLASS = [(.606, .884, .008), (.532, .970, .3), (.446, 1.050, .3), (.348, 1.130, .2), (.287, 1.184, .06), (.245, 1.215, .06), (.210, 1.236, .05), (.170, 1.246, .05), (.128, 1.250, .1), (-.222, 1.259, .012), (-.190, .904, .010)]
REAR_GLASS = [(-.319, .909, .010), (-.303, 1.031, .1), (-.307, 1.130, .1), (-.322, 1.256, .012), (-.823, 1.254, .012), (-.860, 1.142, .1), (-.895, 1.078, .1), (-.936, 1.013, .1), (-.998, .924, .010)]
QUARTER = [(-1.084, .932, .008), (-1.019, 1.043, .1), (-.960, 1.145, .1), (-.911, 1.246, .008), (-.936, 1.246, .02), (-.970, 1.227, .03), (-1.034, 1.175, .1), (-1.130, 1.093, .1), (-1.245, 1.000, .02), (-1.273, .971, .015), (-1.274, .950, .015), (-1.250, .932, .015)]
BACKLIGHT = mirror_x([(0, 1.316, .5), (.25, 1.312, .3), (.495, 1.298, .042), (.643, .984, .042), (.30, .982, .3), (0, .982, .5)])
CAR = Family(COACH, (ARCH_F, ARCH_B), [FRONT_GLASS, REAR_GLASS, QUARTER], GLASS_AT.outline(), BACKLIGHT, (-1.62, .66, .235, (-.875, .72)), .45, .306, (.012, .026, .028), (None, None), .020, .045, lips=(None, None), rubber=(TIRE, TIRE))

FRONT_DOOR = [(.704, .865), (.748, .841), (.769, .807), (.785, .761), (.797, .727), (.800, .667), (.800, .568), (.797, .489), (.797, .315)]
MIDDLE = [(-.250, .895), (-.238, .870), (-.226, .822), (-.243, .746), (-.243, .649), (-.243, .577), (-.237, .480), (-.232, .398), (-.224, .315)]
REAR_DOOR = [(-1.078, .909), (-1.077, .883), (-1.087, .830), (-1.101, .760), (-1.100, .685), (-1.066, .662), (-1.012, .633), (-.964, .588), (-.932, .539), (-.915, .475), (-.908, .416), (-.885, .318)]
POST = [(-.281, 1.290), (-.261, 1.19), (-.248, 1.06), (-.248, .950), (-.250, .897)]
BEHIND = [(-.850, 1.283), (-.877, 1.216), (-.920, 1.135), (-.943, 1.090), (-.995, 1.010), (-1.063, .910)]
RAIL_OUT = [(.719, .875), (.645, .988), (.552, 1.075), (.447, 1.165), (.358, 1.235), (.286, 1.273), (.215, 1.294), (.105, 1.300), (-.10, 1.304), (-.35, 1.307), (-.59, 1.306), (-.84, 1.305), (-.908, 1.303), (-.957, 1.295), (-1.0, 1.275), (-1.02, 1.262), (-1.15, 1.149), (-1.27, 1.047), (-1.325, 1.0), (-1.342, .965), (-1.337, .933), (-1.318, .913)]
RAIL_IN = [(.690, .880), (.607, .985), (.504, 1.075), (.405, 1.156), (.31, 1.224), (.249, 1.263), (.196, 1.279), (.075, 1.285), (-.10, 1.288), (-.35, 1.2905), (-.59, 1.289), (-.85, 1.286), (-.909, 1.285), (-.95, 1.276), (-.985, 1.255), (-1.008, 1.238), (-1.164, 1.106), (-1.25, 1.034), (-1.295, .990), (-1.309, .955), (-1.309, .935), (-1.296, .9155)]
FRAMES = [[(.640, .876), (.635, .908), (.590, .975), (.460, 1.092), (.380, 1.163), (.300, 1.223), (.255, 1.249), (.210, 1.262), (.160, 1.269), (.050, 1.274), (-.080, 1.278), (-.240, 1.280), (-.206, .900)],
          [(-.300, .905), (-.282, 1.031), (-.286, 1.130), (-.299, 1.278), (-.828, 1.273), (-.850, 1.216), (-.880, 1.150), (-.914, 1.088), (-.955, 1.024), (-1.026, .918)]]
QUARTER_TRIM = [(-.862, 1.263), (-.912, 1.262), (-.950, 1.252), (-.990, 1.225), (-1.041, 1.181), (-1.151, 1.090), (-1.253, 1.003), (-1.284, .974), (-1.288, .954), (-1.274, .933), (-1.247, .921), (-1.080, .917)]


class Way:
    """A line around the nose or the tail, seen from above: (distance along it from the middle of the car, height) and how far ahead of it."""

    def __init__(self, half, ahead, lean=lambda z: 0.0):
        line = [Vector(p) for p in smooth_line([(-half[1][0], half[1][1])] + half, 6)]
        self.line, self.ahead, self.lean = line[6:], ahead, lean
        self.along = [0.0]
        for a, b in zip(self.line, self.line[1:]):
            self.along.append(self.along[-1] + (b - a).length)

    def of_x(self, x):
        return float(np.interp(x, [p.x for p in self.line], self.along))

    def of_y(self, y):
        """The place around the corner that lies so far along the car."""
        line = [(abs(p.y), u) for p, u in zip(self.line, self.along)][::-1]
        return float(np.interp(abs(y), [a for a, _ in line], [u for _, u in line]))

    def __call__(self, u, z, d=0.0):
        k, a = (1 if u >= 0 else -1), abs(u)
        p = [float(np.interp(a, self.along, [q[i] for q in self.line])) for i in (0, 1)]
        q = [[float(np.interp(a + e, self.along, [q[i] for q in self.line])) for i in (0, 1)] for e in (-.008, .008)]
        t = Vector((q[1][0] - q[0][0], q[1][1] - q[0][1])).normalized()
        out = Vector((-t.y, t.x))
        if out.y * self.ahead < 0:
            out = -out
        return Vector((k * (p[0] + out.x * d), p[1] + out.y * d - self.ahead * self.lean(z), z))


FACE = Way([(0, 2.055), (.20, 2.053), (.369, 2.045), (.50, 2.034), (.636, 2.019), (.68, 2.006), (.71, 1.987), (.729, 1.960), (.735, 1.930)], 1, lambda z: (.71 - z) * .04)
TAILWAY = Way([(0, -2.180), (.25, -2.180), (.44, -2.178), (.55, -2.171), (.64, -2.156), (.70, -2.137), (.735, -2.118), (.752, -2.098), (.758, -2.070), (.763, -2.040)], -1, lambda z: LEAN_B(z))


# Drawing boards that look down at the bonnet's lip and at the edge of the boot at 45 degrees: a joint runs around either in one piece.
LIP, SILL = Frame((0, 2, 2), (1, 0, 0), (0, -1, -1), (0, -.5, .5)), Frame((0, -2, 2), (1, 0, 0), (0, 1, -1), (0, .5, .5))


def pressed(way, a, b, z0, z1, n, material, cross=(0, .05, .95, 1), groove=((0, 0), (.5, .0004)), upright=True, lift=.003, bulge=.003):
    """Pressed glass between two lines a(z) and b(z) on such a board, with n fine flutes or, if not upright, n ribs across it.
    groove: (share of the pitch, how far out)."""
    rows = []
    for t, out in [((i + p) / n, d) for i in range(n) for p, d in groove] + [(1, groove[0][1])]:
        row = []
        for s in cross:
            h, v = (t, s) if upright else (s, t)
            z = z0 + (z1 - z0) * v
            row.append(way(a(z) + (b(z) - a(z)) * h, z, lift + out + bulge * (1 - abs(2 * h - 1) ** 10) * (1 - abs(2 * v - 1) ** 6)))
        rows.append(row)
    o = sheet(rows, material, (0, -way.ahead, 0))
    finish(o, 14)
    return o


def clear(way, a, b, z0, z1, n, lift, bulge, relief=.00018):
    """Clear glass over a lamp, with n upright flutes so flat that one only guesses them. They are marked like lettering, which the version for 16 to
    68 m leaves out; smooth glass marked like an emblem lies right behind them and stays."""
    def at(h, v, d=0.0):
        z = z0 + (z1 - z0) * v
        return way(a(z) + (b(z) - a(z)) * h, z, lift + d + bulge * (1 - abs(2 * h - 1) ** 10) * (1 - abs(2 * v - 1) ** 6))
    hs, vs = np.linspace(0, 1, 2 * n + 1), (0, .12, .88, 1)
    pale = lambda kind, ds: badges.marked(kind)(sheet)([[at(hs[i], v, d) for v in vs] for i, d in ds], PRESSED, (0, -way.ahead, 0))
    fine, plain = pale(2, [(k, relief * (1 if k % 2 else -1)) for k in range(2 * n + 1)]), pale(1, [(k, -.0008) for k in sorted({*range(0, 2 * n, 8), 2 * n})])
    finish(fine, 1.5)
    finish(plain, 40)
    return [fine, plain]


LENS, BULB = (.3775, .6275, .5845, .6995), Vector((.487, .642))
# Where the pressed pattern of the glass changes: between the upright flutes above and the finer ones below, and above the plain foot.
UPPER = Curve((.3775, .655), (.470, .650), (.500, .637), (.545, .629), (.6275, .652))
LOWER = Curve((.3775, .595), (.430, .604), (.500, .608), (.560, .603), (.6275, .591))


def bowl(x, z):
    """How deep the reflector lies: a round dish towards the grille, and a smaller hollow beside it towards the indicator."""
    dish = -.060 + .046 * ((x - BULB.x) ** 2 + (z - BULB.y) ** 2) / .095 ** 2
    side = -.030 + .013 * ((x - .600) / .035) ** 2 - .17 * (z - BULB.y)
    k = .0014
    return min(-k * math.log(math.exp(-dish / k) + math.exp(-min(side, .02) / k)), -.010)


def headlamp():
    """A narrow satin frame, behind it a deep bowl that mirrors by day and shines at night, and in front of that only a few lines of the pressed glass."""
    at = lambda x, z, d: FACE(FACE.of_x(x), z, d)
    x0, x1, z0, z1 = LENS
    frame, edge = (rounded([(a, c), (b, c), (b, d), (a, d)], r, 3) for a, b, c, d, r in ((.3670, .6360, .5770, .7075, .011), (x0, x1, z0, z1, .009)))
    rows = [[at(*a, -.020), at(*a, .0040), at(*a.lerp(b, .30), .0066), at(*a.lerp(b, .80), .0060), at(*b, .0032)] for a, b in zip(frame, edge)]
    border = badges.marked(1)(sheet)(rows + rows[:1], PRESSED, (0, -1, 0))
    finish(border, 30)
    angles = sorted({round(math.atan2(p.y - BULB.y, p.x - BULB.x), 5) for p in edge} | {round(math.pi * (k / 20 - 1), 5) for k in range(40)})

    def ring_(depth, share=1.0, inset=0.0):
        row = []
        for a in angles:
            e, best = Vector((math.cos(a), math.sin(a))), []
            for p, q in zip(edge, edge[1:] + edge[:1]):
                p, q = p - BULB, q - BULB
                k = e.cross(q - p)
                if abs(k) > 1e-12 and p.cross(q - p) / k > 0 and -1e-5 <= p.cross(e) / k <= 1 + 1e-5:
                    best.append(p.cross(q - p) / k)
            p = BULB + e * (min(best) * share - inset)
            row.append(at(p.x, p.y, depth(p.x, p.y)))
        return row + row[:1]
    lip = sheet([ring_(lambda x, z: .0032), ring_(lambda x, z: -.0050, 1, .0012)], PRESSED, (0, -1, 0))
    wall = sheet([ring_(lambda x, z: -.0050, 1, .0012), ring_(lambda x, z: min(-.0075, bowl(x, z) / 2), 1, .0020), ring_(bowl, 1, .0028)], LAMP, (0, -1, 0))
    dish = sheet([ring_(bowl, r, .0028 * r) for r in (1, .94, .87, .79, .70, .60, .48, .35, .20, .05)], LAMP, (0, -1, 0))
    finish(lip, 30)
    # The floor of the bowl is the darker band that one sees below.
    wall.data.materials.append(mat(STEEL))
    for p in wall.data.polygons:
        if p.normal.z > .6:
            p.material_index = len(wall.data.materials) - 1
    finish(wall, 30)
    finish(dish, 80)
    out = [border, lip, wall, dish, turned([(-.006, .0092), (.016, .0090), (.021, .0064), (.0230, 0)], 12, LAMP, at(BULB.x, BULB.y, -.0590), (0, 1, 0))]
    # The pattern of the glass, as hairlines.
    def hair(points, width):
        grid = []
        for i, p in enumerate(points):
            a, b = points[max(i - 1, 0)], points[min(i + 1, len(points) - 1)]
            n = Vector((a[1] - b[1], b[0] - a[0])).normalized() * width / 2
            grid.append([at(p[0] - n.x, p[1] - n.y, .0022), at(p[0] + n.x, p[1] + n.y, .0022)])
        return badges.marked(2)(sheet)(grid, PRESSED, (0, -1, 0))
    for x in np.arange(x0 + .007, x1 - .003, .0082):
        out.append(hair([(x, UPPER(x)), (x, z1 - .0008)], .0012))
    for x in np.arange(x0 + .009, x1 - .003, .0123):
        out.append(hair([(x, LOWER(x)), (x, UPPER(x))], .0009))
    out += [hair([(x, line(x)) for x in np.linspace(x0 + .0006, x1 - .0006, 9)], .0011) for line in (UPPER, LOWER)]
    return out


def leaning(low, high, z0, z1, material):
    """A block between two outlines seen from above, one at each height."""
    n = len(low)
    return solid(make("block", [(*p, z0) for p in low] + [(*p, z1) for p in high], [list(range(n)), list(range(n, 2 * n))] + [[i, (i + 1) % n, n + (i + 1) % n, n + i] for i in range(n)], material))


def swept(way, us, profile, material, closed=False):
    """A bar along such a line: its profile is (height, how far ahead)."""
    prof = list(profile) + (list(profile[:1]) if closed else [])
    return sheet([[way(u, z, d) for z, d in prof] for u in us], material, (0, -way.ahead, 0))


def laid(skin, frame, line, width, material, offset=.0012, closed=False, step=.015, crown=0.0, tol=.00035):
    """A thin strip on the skin, as `ribbon` lays it, but with points only where it bends by more than `tol`. A straight joint cut into short pieces
    looks no better, and the version for 16 to 68 m cannot simplify it: it dents wheel arches and bumpers instead."""
    hits = [h for h in (frame.shoot(skin, p) for p in resample(line, min(step, .015), closed)) if h]
    if len(hits) < 2:
        return None
    if closed:
        hits.append(hits[0])
    ats, nors, last = [h[0] for h in hits], [h[1] for h in hits], len(hits) - 1

    def straight(i, j):
        t = ats[j] - ats[i]
        long_ = t.length
        if long_ > .40 or long_ < 1e-6 or nors[i].dot(nors[j]) < .992:
            return False
        for k in range(i + 1, j):
            q = ats[k] - ats[i]
            s = q.dot(t) / long_ ** 2
            if (q - t * s).length > tol or nors[k].dot(nors[i].lerp(nors[j], s).normalized()) < .996:
                return False
        return True
    keep = [0]
    while keep[-1] < last:
        i = j = keep[-1] + 1
        while i < last and (ats[i + 1] - ats[i]).length < .1 and straight(keep[-1], i + 1):
            i = j = i + 1
        keep.append(j)
    n, vs, fs, cols = len(keep), [], [], 3 if crown else 2
    for i, k in enumerate(keep):
        before = keep[i - 1] if i else keep[-2] if closed else k
        after = keep[i + 1] if i < n - 1 else keep[1] if closed else k
        ways = [(b - a).normalized() for a, b in ((ats[before], ats[k]), (ats[k], ats[after])) if (b - a).length > 1e-6]
        t = sum(ways, Vector()).normalized()
        side = t.cross(nors[k]).normalized() * width * .5 / max(t.dot(ways[0]), .7)
        vs += [ats[k] - side + nors[k] * offset] + ([ats[k] + nors[k] * (offset + crown)] if crown else []) + [ats[k] + side + nors[k] * offset]
        if i < n - 1 and (ats[keep[i + 1]] - ats[k]).length < (.1 if keep[i + 1] == k + 1 else 1):
            fs += [[i * cols + c, i * cols + c + 1, (i + 1) * cols + c + 1, (i + 1) * cols + c] for c in range(cols - 1)]
    o = make("line", vs, fs, material)
    if sum(p.normal.dot(frame.d) * p.area for p in o.data.polygons) > 0:
        o.data.flip_normals()
    return o


def wider(path, d=.014):
    """The arch cut into the skin is a little larger than the opening: whatever the simplified versions make of its edge stays behind the flare."""
    a, b = min(p[0] for p in path), max(p[0] for p in path)
    c, r, top_ = (a + b) / 2, (b - a) / 2, max(p[1] for p in path)
    return [Vector((c + (p[0] - c) * (r + d) / r, p[1] + d * smooth(.25, top_, p[1]))) for p in path]


def flare(skin, path):
    """The rolled edge of a wheel arch: it stands out by 2.5 cm and is broadest at the top."""
    rows, pts, high = [], resample(smooth_line(path, 3), .034, False), max(p[1] for p in path)
    for i, p in enumerate(pts):
        t = pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]
        out = Vector((t.y, -t.x)).normalized()
        k = smooth(.30, high - .02, p[1])
        row = []
        for u, h in ((0, -.060), (0, .010), (.0025, .0170), (.008, .0195), (.020, .0170), (.032, .0095), (.041, .0035), (.052, -.0008)):
            hit = SIDE_R.shoot(skin, p + out * max(u, .016))
            if hit:
                back = min(u - .016, 0)
                row.append(hit[0] + Vector((h * (.45 + .55 * k) if h > 0 else h, out.x * back, out.y * back)))
        if len(row) == 8:
            rows.append(row)
    return sheet(rows, PAINT, SIDE_R.d)


def plate(centre, back):
    """The number plate, white on black. Its characters are marked as lettering: the version for 16 to 68 m would drop half of them."""
    *board, text = number_plate(centre, back, TRIM, PLATE, (.470, .100), label=PLATE_TEXT)
    return board + badges.marked(2)(lambda: [text])()


def shell(parts, panes):
    """As `Family.shell`, but the whole band of grille and lamps is cut out of the nose, and the tail lamps out of the corners behind."""
    hull = COACH.hull()
    skin, screen = Skin(hull), behind(hull, lambda x: GLASS_AT.y(1, x) + .012)
    front, rear = rounded(CAR.screen, CAR.round_screen), rounded(CAR.backlight, CAR.round_screen)
    sides_ = [rounded(line, CAR.round_glass) for line in CAR.glass]
    cuts = [CAR.space(wider(ARCH_B))]
    for arch in (wider(ARCH_F), wider(ARCH_B)):
        cuts += [prism([(arch[0][0], .05), *arch, (arch[-1][0], .05)], "x", s * CAR.inner, s * 1.2, TIRE) for s in SIDES]
    for line in sides_:
        cuts += hole(line)
    cuts += [pocket(screen, FROM_FRONT, front, .20, TRIM, .09), pocket(skin, FROM_BACK, rear, .20, TRIM, .09)]
    nose = mirror_x([(0, 2.30), (.95, 2.30), (.95, 1.9525), (.705, 1.9525), (.655, 1.962), (0, 1.975)])
    cuts.append(prism([p[:2] for p in nose], "z", .5605, .7215, TRIM))
    for s in SIDES:
        low_, high_ = ([(s * x, y - d * (x > .69) * (y > -2.2)) for x, y in ((.287, -2.30), (.95, -2.30), (.95, -2.0960), (.715, -2.0960), (.660, -2.112), (.287, -2.125))] for d in (0, .0125))
        cuts.append(leaning(low_, high_, .650, .7985, TRIM))
    cuts.append(pocket(skin, FROM_FRONT, rounded(INTAKE, .012, 3), .10, TIRE, .03))
    # The belly between the wheels and the foot of the rear apron are black; the front apron is painted down to its edge.
    blacken(hull, lambda c, n, z: c.z < .40 and (abs(c.x) < .5 and abs(abs(c.y) - AXLE) < .46 or c.y < -1.9 and n.z < -.5), TIRE)
    carve(hull, cuts, CAR.sill, under=-.85)
    parts.append(hull)
    right = [flare(skin, [p for p in a if p[1] > foot or abs(p[0]) < 1.27 and p[1] > .262]) for a, foot in ((ARCH_F, .340), (ARCH_B, .375))]
    for line in sides_:
        panes += both([glaze(skin, SIDE_R, line, 0)[0]])
        right.append(laid(skin, SIDE_R, line, CAR.seal[0], TRIM, .0015, True, crown=.003))
    for s, f, line, wide in ((screen, FROM_FRONT, front, CAR.seal[1]), (skin, FROM_BACK, rear, CAR.seal[2])):
        panes.append(glaze(s, f, line, 0, None, .12)[0])
        parts.append(laid(s, f, line, wide, TIRE, .0015, True, crown=.003))
        # The bright filler strip of the GL lies in the middle of the rubber.
        parts.append(laid(s, f, line, .0085, RIM, .0052, True, .035, .0014))
    parts += both(right)
    return skin, screen


INTAKE = [(-.387, .344), (.387, .344), (.452, .392), (.452, .425), (-.452, .425), (-.452, .392)]


def gap(skin, line, width=.0055, frame=FROM_TOP, step=.02):
    """A joint across rounded metal: a little proud and in short steps, or it sinks into the facets."""
    return laid(skin, frame, line, width, TIRE, .0016, step=step)


def moulding(skin, line, height, thick, material, base=TIRE):
    """The bright strips of the GL: a rounded bar on a dark base that shows as a thin edge below it."""
    line = [Vector(p) for p in line]
    return [strip(skin, SIDE_R, [p - Vector((0, .0022)) for p in line], height + .0035, thick * .55, base, .10), strip(skin, SIDE_R, line, height, thick, material, .10)]


def between_lines(a, b, n=44):
    """The middle of two lines, and their distance, at even shares of their lengths."""
    def even(line):
        line = [Vector(p) for p in smooth_line(line, 4)]
        s = np.cumsum([0] + [(q - p).length for p, q in zip(line, line[1:])])
        return [Vector([float(np.interp(t, s, [p[i] for p in line])) for i in (0, 1)]) for t in np.linspace(0, s[-1], n)]
    a, b = even(a), even(b)
    return [(p + q) / 2 for p, q in zip(a, b)], [(p - q).length for p, q in zip(a, b)]


def band_of(skin, a, b, profile, material, n=44):
    """A moulding between two lines of the side view. profile: (share of the way from a to b, how far out)."""
    mid, wide = between_lines(a, b, n)
    rows = []
    for i, p in enumerate(mid):
        t = (mid[min(i + 1, n - 1)] - mid[max(i - 1, 0)]).normalized()
        out = Vector((t.y, -t.x))
        hit = SIDE_R.shoot(skin, p)
        if hit:
            row = []
            for share, d in profile:
                q = p + out * (.5 - share) * wide[i]
                h = SIDE_R.shoot(skin, q)
                h = h if h and abs(h[0].x - hit[0].x) < .04 else hit
                row.append(Vector((h[0].x, q.x, q.y)) + hit[1] * d)
            rows.append(row)
    return sheet(rows, material, SIDE_R.d)


def sides(skin):
    out = [laid(skin, SIDE_R, smooth_line(p, 5), .0045, TRIM) for p in (FRONT_DOOR, MIDDLE, REAR_DOOR, [(.797, .316), (0, .317), (-.885, .320)])]
    out += [laid(skin, SIDE_R, smooth_line(p, 4), .0065, TIRE) for p in (POST, BEHIND)]
    out.append(band_of(skin, RAIL_OUT, RAIL_IN, ((0, -.002), (.04, .007), (.30, .0105), (.62, .009), (.96, .006), (1, -.002)), PLASTIC))
    for f in FRAMES:
        line = badges.grown([tuple(p) for p in rounded(f, .012, 2)], -.006)
        out.append(laid(skin, SIDE_R, line, .0105, RIM, .0022, True, .035, .0028))
    out.append(laid(skin, SIDE_R, smooth_line(QUARTER_TRIM, 3), .0105, RIM, .0022, step=.03, crown=.0028))
    out.append(laid(skin, SIDE_R, [(-.886, 1.252), (-.935, 1.140), (-.995, 1.035), (-1.068, .925)], .026, TIRE, .0020, step=.03, crown=.0015))
    # Bright strips at the foot of the windows.
    for a, b in (((.566, .875), (-.242, .9005)), ((-.254, .9005), (-1.050, .9165))):
        out.append(strip(skin, SIDE_R, [Vector(a).lerp(Vector(b), t) for t in np.linspace(0, 1, 14)], .012, .007, RIM, .08))
    # The waist strip with its dark lower edge, and the bright one on the sills.
    for a, b, n in (((.982, .5695), (.812, .5720), 4), ((.788, .5722), (-.232, .5745), 12), ((-.254, .5750), (-.952, .5835), 10)):
        out += moulding(skin, [Vector(a).lerp(Vector(b), t) for t in np.linspace(0, 1, n)], .0125, .0085, CHROME)
    for bent in ([(1.562, .5660), (1.66, .5660), (1.75, .5645), (1.85, .5612), (1.928, .5555)], [(-1.546, .5895), (-1.68, .5912), (-1.82, .5920), (-1.96, .5910), (-2.082, .5880)]):
        out += moulding(skin, smooth_line(bent, 3), .0125, .0085, CHROME)
    line = [Vector((.905, .3075)).lerp(Vector((-.905, .3105)), t) for t in np.linspace(0, 1, 16)]
    out += [strip(skin, SIDE_R, [p - Vector((0, .008)) for p in line], .020, .005, TIRE, .10), strip(skin, SIDE_R, line, .010, .009, RIM, .10)]
    # Where the rear pillar was joined to the wing: a groove, and the soft edge above it.
    out.append(gap(skin, [(-1.348, .958), (-1.45, .957), (-1.545, .954)], .0038, SIDE_R))
    out.append(laid(skin, SIDE_R, [(-1.352, .968), (-1.45, .967), (-1.530, .964)], .016, PAINT, -.0004, step=.03, crown=.0026))
    for front, rear, lock_ in (((.028, .802), (-.205, .812), True), ((-.817, .822), (-1.050, .830), False)):
        out += handle(skin, Vector(front), Vector(rear), lock_)
    return out


def handle(skin, a, b, lock_):
    """A bright bar over a cup pressed into the door, with a black block behind it that holds the lock of the front door."""
    mid = a.lerp(b, .42)
    oval = [mid + Vector((.056 * math.copysign(abs(math.cos(t)) ** .6, math.cos(t)), -.004 + .023 * math.copysign(abs(math.sin(t)) ** .7, math.sin(t)))) for t in np.linspace(0, math.tau, 22, False)]
    out = [patch("cup", skin, SIDE_R, oval, PAINT, .0008, .02), laid(skin, SIDE_R, oval, .0030, TRIM, .0012, True, .012)]
    out.append(patch("shade", skin, SIDE_R, [mid + (p - mid) * .90 for p in oval if p.y > mid.y - .006], TRIM, .0016, .02))
    p, q = (SIDE_R.shoot(skin, v) for v in (a, b))

    def along(t, d, h):
        return p[0].lerp(q[0], t) + p[1] * d + Vector((0, 0, h))
    out.append(sheet([[along(t, d * k, h) for h, d in ((-.0095, .010), (-.0095, .021), (-.0070, .025), (.0070, .025), (.0095, .021), (.0095, .010))] for t, k in ((.055, 1), (.06, 1), (.3, 1.05), (.55, 1.05), (.76, 1), (.765, 1))], CHROME, SIDE_R.d))
    for t0, t1, d1 in ((-.01, .058, .023), (.763, 1.0, .026)):
        m, half = (t0 + t1) / 2, (b - a).length * (t1 - t0) / 2
        out.append(box(along(m, d1 / 2 - .001, 0), (d1, half * 2, .023), TIRE, .004, 2))
    if lock_:
        out.append(turned([(-.002, .0072), (.0015, .0070), (.0025, .0050), (.0022, 0)], 12, CHROME, along(.885, .0255, 0), (1, 0, 0)))
    return out


def lid(skin, screen):
    """The bonnet with its joint, two groups of slots, the wipers and their nozzles."""
    g = GLASS_AT
    # Around the lip in front: (x, height less the distance ahead).
    out = both([gap(skin, smooth_line([(.659, -1.120), (.658, -1.155), (.6555, -1.203), (.651, -1.238), (.6455, -1.263), (.6415, -1.294)], 4), .0060, LIP, .010)])
    side = [(.6582, 1.935), (.660, 1.85), (.659, 1.60), (.659, 1.30), (.661, 1.05), (.664, .95), (.668, .900), (.660, .887)]
    out += both([gap(skin, smooth_line(side, 5), .0060)])
    seal = lambda x: g.y(1, x) + .036
    rear = [(.660, .887), (.520, .8855), (.490, .882), (.468, .850), (.446, seal(.446) + .002)]
    out += both([gap(skin, smooth_line(rear, 4), .0055)])
    out.append(gap(skin, [(x, seal(x)) for x in np.linspace(-.440, .440, 23)], .0055))
    out += both([gap(skin, smooth_line([(.752, .752), (.736, .787), (.710, .803), (.682, .812), (.672, .850), (.668, .893)], 4), .0045)])
    p = on(skin, FROM_TOP)
    # The two groups are not mirrored: all slots slant the same way, and the left group lies further out.
    for x0, jet in ((.426, (.200, .980)), (-.212, (-.321, .974))):
        for i in range(14):
            x = x0 - .0222 * i
            out.append(patch("slot", skin, FROM_TOP, slot_of(Vector((x, .908)), Vector((x - .012, .992)), .0074), TIRE, .0010, .05))
        at_, nor, _ = FROM_TOP.shoot(skin, jet)
        out.append(turned([(-.002, .0095), (.004, .0095), (.0075, .0070), (.009, 0)], 10, TIRE, at_, nor))
    # Both wipers lie towards the right of the car: blades that rise to the middle, on arms that are broad at their foot.
    q = on(screen, FROM_FRONT)
    rest = [(.654, .934), (.610, .947), (.561, .958), (.490, .970), (.416, .977), (.340, .981), (.268, .982), (.196, .972)]
    for foot, shift, up_ in (((-.012, .850), 0, 0), ((-.508, .826), -.620, .004)):
        blade = [(x + shift, z + up_) for x, z in rest]
        at_, nor, _ = FROM_TOP.shoot(skin, foot)
        out.append(turned([(-.004, .0165), (.030, .0160), (.036, .0135), (.038, 0)], 14, TIRE, at_, (0, -.12, 1)))
        start, end = at_ + Vector((0, -.004, .026)), q(blade[4][0] + .02, blade[4][1] + .004, .024)
        rows = []
        for t, wide, thick in ((0, .0135, .010), (.12, .0135, .010), (.30, .0085, .008), (.42, .0050, .006), (1, .0035, .004)):
            m, back = start.lerp(end, t) + Vector((0, .012 * math.sin(math.pi * t), .010 * math.sin(math.pi * t))), Vector((0, -.62, .78))
            rows.append([m + back * a * wide + Vector((0, .78, .62)) * b * thick for a, b in ((-1, -.6), (-1, .6), (-.6, 1), (.6, 1), (1, .6), (1, -.6))])
        out.append(sheet(rows, TIRE, (0, -.78, -.62)))
        out += [tube([q(x, z, .007) for x, z in blade], .0042, TIRE, 5), tube([q(x, z + .003, .016) for x, z in blade[1:7]], .0052, TIRE, 5)]
    return out


def slot_of(a, b, wide):
    """A narrow slot with round ends, seen from above."""
    t = (b - a).normalized()
    n = Vector((-t.y, t.x)) * wide / 2
    return [a + n, a - t * wide * .35, a - n, b - n, b + t * wide * .35, b + n]


def mirror():
    """The black mirror on the right door: a housing with a bevelled upper edge, swept back, on a foot in the corner of the window."""
    rows = []
    for x, t, small in ((.762, 0, 0), (.770, .05, 0), (.890, .85, 0), (.9080, .97, .001), (.9150, 1, .009)):
        yf, yr, low_, high = .606 - .082 * t - small, .497 - .014 * t + small, .880 + .016 * t + small, .995 - small
        rows.append([Vector((x, y, z)) for y, z in ((yr, low_ + .004), (yr - .003, low_ + .014), (yr - .003, high - .010), (yr + .002, high), (yf - .030, high), (yf - .012, high - .007), (yf, high - .026), (yf + .001, low_ + .012), (yf - .006, low_ + .001), (yr + .006, low_))])
    n = len(rows[0])
    vs, fs = [v for r in rows for v in r], [[i * n + k, i * n + (k + 1) % n, (i + 1) * n + (k + 1) % n, (i + 1) * n + k] for i in range(len(rows) - 1) for k in range(n)]
    out = [solid(make("mirror", vs, fs + [list(range(n)), list(range((len(rows) - 1) * n, len(rows) * n))], TIRE))]
    face_ = [Vector((x, .497 - .014 * (x - .762) / .153 - .0042, z)) for x, z in ((.776, .895), (.898, .905), (.898, .983), (.776, .983))]
    out.append(make("glass", face_, [[0, 1, 2, 3]], REFLECTOR))
    if out[1].data.polygons[0].normal.y > 0:
        out[1].data.flip_normals()
    foot = rounded([(.520, .884), (.650, .872, .010), (.661, .897, .010), (.634, .940, .02), (.604, .994, .006), (.520, .994)], .004, 3)
    out.append(prism(foot, "x", .690, .764, TIRE))
    return out


def aerial(skin):
    """It stands on the left rear wing, before the corner of the boot lid, and leans back."""
    at_, _, _ = FROM_TOP.shoot(skin, (-.668, -1.590))
    lean = Vector((.02, -.36, .93)).normalized()
    return [turned([(-.004, .0135), (.006, .0130), (.016, .0085), (.026, .0060), (.028, 0)], 12, TIRE, at_, Vector((-.12, -.1, 1))), tube([at_ + lean * .02, at_ + lean * .78], .0017, RIM, 4), turned([(-.004, .0030), (.004, .0030), (.005, 0)], 6, RIM, at_ + lean * .78, lean)]


SIGNAL_Z = .5735, .7055
RING, STEP = .038, .0555   # the outer radius of the four rings and the distance between them


def face(parts, skin):
    u1, u2 = FACE.of_x(.636), FACE.of_y(1.9565)
    right = []
    # The headlamp, and the indicator that turns around the corner.
    flat = lambda u: lambda z: u
    right += headlamp()
    right.append(pressed(FACE, flat(u1 + .003), flat(u2), *SIGNAL_Z, 22, AMBER, lift=.0015, bulge=.0045))
    right.append(swept(FACE, np.linspace(u1 - .001, u2 + .003, 8), [(.562, -.016), (.7215, -.016)], TIRE))
    # Thin strips of dull metal close the band above and below, in three pieces.
    um = FACE.of_x(.363)
    for z0, z1 in ((.7085, .7158), (.5630, .5700)):
        prof = [(z0, -.030), (z0, .006), (z0 + .0015, .0078), (z1 - .0015, .0078), (z1, .006), (z1, -.030)]
        right.append(swept(FACE, [*np.linspace(um + .0015, FACE.of_x(.64), 6), *np.linspace(FACE.of_x(.665), u2, 9)], prof, PLASTIC))
        right.append(swept(FACE, np.linspace(0, um - .0015, 5), prof, PLASTIC))
    parts += both(right)
    # The grille: fine black bars, and the four rings.
    ends = np.linspace(-um + .002, um - .002, 9)
    zs = np.linspace(.5765, .7045, 15)
    for z in zs:
        parts.append(swept(FACE, ends, [(z - .0022, -.022), (z - .0020, -.0010), (z - .0008, .0008), (z + .0012, .0008), (z + .0022, -.0010), (z + .0026, -.022)], PLASTIC))
    parts.append(swept(FACE, ends, [(.560, -.0215), (.722, -.0215)], TIRE))
    parts += badges.audi_rings(badges.Place(FACE(0, .646, .0008), (0, 1, -.04)), RING, STEP)
    chrome(parts, True)
    parts += both([gap(skin, [(.622, .405), (.619, .36), (.617, .322)], .0040, FROM_FRONT)])
    # Between the bright strip and the bumper shows a narrow dark gap with painted tabs in it, wider ones towards the sides; then the openings with the
    # tow hooks beside the intake.
    parts.append(laid(skin, FROM_FRONT, [(-.577, .5275), (0, .5275), (.577, .5275)], .0175, TIRE, .0010, step=.03))
    tabs = [(.1015 + .095 * k, .0175) for k in range(-5, 3)] + [(s * x, h) for s in SIDES for x, h in ((.445, .0375), (.5225, .0125))]
    for x, h in tabs:
        parts.append(patch("tab", skin, FROM_FRONT, [(x - h + .004, .5205), (x + h - .004, .5205), (x + h, .5308), (x - h, .5308)], PAINT, .0024, .06))
    eye = rounded([(.466, .364), (.545, .362), (.558, .372), (.556, .387), (.482, .3895)], .008, 3)
    front = on(skin, FROM_FRONT)
    hook = [front(x, z, d) for x, z, d in ((.474, .3715, -.004), (.482, .3680, .010), (.500, .3655, .0165), (.520, .3655, .0165), (.540, .3680, .011), (.552, .3730, -.004))]
    parts += both([patch("eye", skin, FROM_FRONT, eye, TIRE, .0012, .03), tube(smooth_line(hook, 2), .0068, PAINT, 7)])
    # The rolled lip below the intake.
    parts.append(laid(skin, FROM_FRONT, smooth_line([(-.470, .4040), (-.4565, .3910), (-.395, .3405), (-.372, .3375), (0, .3375), (.372, .3375), (.395, .3405), (.4565, .3910), (.470, .4040)], 3), .015, PAINT, -.0006, step=.03, crown=.0050))


def chrome(parts, front):
    """The bright strip above each bumper, with a piece of its own around each corner."""
    way, joint, z0, z1, lift = (FACE, .640, .5320, .5570, .010) if front else (TAILWAY, .692, .5680, .5915, .0125)
    end = way.of_y(1.934 if front else -2.088)
    u = way.of_x(joint)
    low, back_ = (.0070, .0055) if front else (.003, .003)   # the lower edge of the front one is bent under
    prof = lambda d: [(z0 - .001, -.012), (z0, lift + d - back_), (z0 + low, lift + d), (z1 - .003, lift + d), (z1, lift + d - .004), (z1 + .001, -.012)]
    parts.append(swept(way, np.linspace(-u + .0002, u - .0002, 21), prof(0), CHROME))
    parts += both([swept(way, [*np.linspace(u - .0002, end - .004, 11), end], prof(.0012), CHROME)])
    parts += both([box(way(end, (z0 + z1) / 2, .003), (.012, .004, z1 - z0), CHROME)])


def tail(parts, skin):
    way = TAILWAY
    inner = lambda z: way.of_x(.284 + (z - .653) / .144 * .007)
    end = lambda z: way.of_y(-2.0985 - .012 * smooth(.66, .79, z))
    x = way.of_x
    right = []

    def ribs(z0, z1, a, b, material, n, cols):
        """Glass with fine lines across it, between two lines that are functions of the height."""
        return pressed(way, a, b, z0, z1, n, material, (0, *np.linspace(.03, .97, cols), 1), ((0, -.0009), (.20, 0), (.80, 0)), False, .0045, .0030)
    flat = lambda u: lambda z: u
    zs = .653, .7115, .7240, .7965
    right += clear(way, inner, flat(x(.4385)), zs[2], zs[3], 28, .0045, .0030)
    right += [ribs(zs[2], zs[3], flat(x(.4405)), end, AMBER, 6, 9),
              ribs(zs[0], zs[1], inner, flat(x(.4480)), TAIL, 5, 3), ribs(zs[0], zs[1], flat(x(.4545)), flat(x(.5950)), TAIL, 5, 3), ribs(zs[0], zs[1], flat(x(.6015)), end, TAIL, 5, 7)]
    back_ = [[way(inner(z) + (end(z) - inner(z)) * i / 16, z, -.0060) for z in (.6505, .68, .718, .76, .7985)] for i in range(17)]
    right.append(badges.marked(2)(sheet)(back_, TIRE, (0, 1, 0)))  # not in the version for 16 to 68 m, where it would come through the simplified glass
    parts += both(right)
    back = on(skin, FROM_BACK)
    # The lid: along the wings, across below its rear face, and down beside the lamps to the bumper.
    line = [(.640, -.613), (.640, -.757), (.640, -.980), (.640, -1.089), (.6405, -1.161), (.6420, -1.209), (.6460, -1.285), (.6500, -1.350)]
    parts += both([gap(skin, smooth_line(line, 5), .0058, SILL, .012), gap(skin, [(.700, .649), (.700, .592)], .0045, FROM_BACK)])
    parts.append(gap(skin, [(x_, .8035) for x_ in np.linspace(-.6505, .6505, 25)], .0055, FROM_BACK))
    at_, nor, _ = FROM_BACK.shoot(skin, (0, .870))
    parts += [turned([(-.002, .0185), (.004, .0180), (.006, .0150), (.0045, .0125)], 24, TIRE, at_, nor), turned([(.003, .0130), (.0075, .0122), (.0085, .0100), (.0060, .0070), (.0060, 0)], 20, CHROME, at_, nor)]
    parts.append(box(at_ + nor * .0062, (.0022, .002, .0090), TRIM))
    parts += plate(back(0, .7265, .010), True)
    parts += badges.audi_80(badges.spot(skin, FROM_BACK, (-.4875, .8415)))
    parts += badges.audi_gl(badges.spot(skin, FROM_BACK, (.5865, .8350)))
    chrome(parts, False)


BEAM_F = [(.772, 1.655), (.790, 1.668), (.797, 1.70), (.796, 1.76), (.792, 1.84), (.786, 1.93), (.778, 1.985), (.764, 2.024), (.735, 2.055), (.690, 2.074), (.600, 2.0965), (.450, 2.123), (.300, 2.141), (.150, 2.150), (0, 2.152)]
BEAM_B = [(.796, -1.655), (.815, -1.669), (.8235, -1.702), (.823, -1.80), (.819, -1.90), (.813, -2.00), (.806, -2.09), (.7985, -2.155), (.786, -2.1805), (.764, -2.1935), (.700, -2.2035), (.600, -2.211), (.450, -2.220), (.300, -2.226), (.150, -2.230), (0, -2.231)]
# (height, how far inside the plan): the undercut foot, the upright face, a groove, and the ledge that rises to the body.
SECTION_F = [(.420, .125), (.4115, .085), (.402, .042), (.455, .0145), (.497, 0), (.5035, .0025), (.5045, .0085), (.5090, .0090), (.5120, .0125), (.5225, .040), (.5285, .125)]
SECTION_B = [(.446, .125), (.4375, .090), (.4355, .050), (.489, .0155), (.541, 0), (.5475, .0025), (.5485, .0085), (.5530, .0090), (.5560, .0125), (.5650, .040), (.5690, .125)]
CREASES = 2, 3, 5, 6, 7, 8


def inside(line, ends):
    a, b = ends
    return [Vector((p.x - math.copysign(INNER * min(1, abs(p.x) / .72), p.x), p.y - math.copysign(INNER * smooth(a, b, abs(p.y)), p.y))) for p in line]


def bumper(front, level=None):
    """A dark grey skin with a narrow ledge along its upper edge; both ends are cut at a slant."""
    half, ends, prof = (BEAM_F, (1.86, 2.06), SECTION_F) if front else (BEAM_B, (1.96, 2.18), SECTION_B)
    z1 = prof[-1][0]
    if level:
        half = [half[i] for i in ((1, 4, 7, 9, -1) if level == "far" else (1, 7, 9, -1))]
        prof = [prof[i] for i in (0, 2, 3, 5, 8, 10)]
        line = plan(half, 0)
    else:
        line = plan(half, 3)
    rows = [[Vector((p.x + (q.x - p.x) / INNER * d, p.y + (q.y - p.y) / INNER * d, z)) for z, d in prof] for p, q in zip(line, inside(line, ends))]
    n, m = len(rows), len(prof)
    o = solid(make("bumper", [v for r in rows for v in r], [[i * m + k, i * m + (k + 1) % m, (i + 1) * m + (k + 1) % m, (i + 1) * m + k] for i in range(n - 1) for k in range(m)] + [list(range(m)), list(range((n - 1) * m, n * m))], PLASTIC))
    if not level:
        # Round along its length, but with sharp edges between ledge, groove, face and foot.
        finish(o, 32)
        for e in o.data.edges:
            i, k = sorted(v % m for v in e.vertices)
            if i == k and i in CREASES:
                e.use_edge_sharp = True
    for v in o.data.vertices:
        y = abs(v.co.y)
        k = 1 - smooth(1.65, 1.78, y)
        v.co.y += math.copysign(k * (z1 - v.co.z) * (-.33 if front else .45), v.co.y)
    return [o]


def bumpers(parts):
    parts += bumper(True) + bumper(False)
    # Plates and boxes that close what lies behind them.
    parts += [box((0, 1.98, .465), (1.20, .13, .07), TIRE, .012, 1), box((0, -2.07, .505), (1.20, .16, .07), TIRE, .012, 1)]
    parts += plate(Vector((0, 2.164, .452)), False)
    parts += [box((-.003, -2.196, .585), (.106, .054, .030), TIRE, .003, 2, taper=(.50, .70)), box((-.003, -2.219, .583), (.050, .008, .012), REFLECTOR, .001, 1, rot=(-.35, 0, 0))]
    # The exhaust: one straight pipe, open at its end.
    a, b = Vector((-.250, -1.660, .3065)), Vector((-.374, -2.050, .291))
    out = (b - a).normalized()
    parts += [tube([a, b - out * .07], .0212, PLASTIC, 12), turned([(-.075, .0215), (0, .0215), (0, .0188), (-.055, .0188), (-.055, 0)], 14, PLASTIC, b, out)]
    # What one sees of tank and engine below the aprons.
    parts += [box((0, -1.76, .365), (.88, .34, .11), TIRE, .03, 1), box((0, 1.36, .275), (.76, .46, .09), TIRE, .03, 1)]
    parts.append(sheet([[FACE(u, .3475, d) for d in (-.11, -.016)] for u in np.linspace(-.384, .384, 7)], TIRE, (0, 0, -1)))
    for z in (.357, .370, .383, .396):
        w_ = .385 + (z - .344) * 1.3
        parts.append(swept(FACE, np.linspace(-w_, w_, 9), [(z - .0015, -.045), (z + .0015, -.045), (z + .0015, -.085)], TRIM))


SPOKE = Curve((.0820, .0738), (.090, .0750), (.100, .0742), (.115, .0708), (.130, .0660), (.142, .0600), (.1515, .0500))
VALLEY = Curve((.0820, .0738), (.090, .0750), (.097, .0722), (.108, .0668), (.120, .0608), (.1382, .0490), (.1438, .0420))
# One of the eight openings: (along the circle, distance from the hub), from the middle of its outer side round to the middle of its inner side.
OPENING = [(0, .1382), (.0125, .1380), (.0228, .1364), (.0297, .1322), (.0316, .1250), (.0280, .1150), (.0205, .1060), (.0100, .1014), (0, .1006)]
SECTOR = [(0, .1436), (.33, .1452), (.62, .1496), (1, .1512), (1, .1300), (1, .1050), (1, .0820), (.5, .0820), (0, .0820)]


def pressing():
    """The pressed disc: broad metal between eight flat openings with rolled edges, which lie on the slope between the spokes."""
    count, verts, faces = 8, [], []
    half = math.pi / count
    around = lambda line: [Vector(p) for p in line] + [Vector((-p[0], p[1])) for p in line[-2:0:-1]]
    hole_, border = around(OPENING), around([(u * half * r, r) for u, r in SECTOR])
    n = len(hole_)
    lip = []
    for i, p in enumerate(hole_):
        t = (hole_[(i + 1) % n] - hole_[i - 1]).normalized()
        lip.append(p + Vector((-t.y, t.x)) * .0042)

    def height(p):
        w = 1 - smooth(.35, .95, abs(p.x) / (p.y * half))
        return SPOKE(p.y) + (VALLEY(p.y) - SPOKE(p.y)) * w
    if sum(p.cross(q) for p, q in zip(hole_, hole_[1:] + hole_[:1])) > 0:
        lip = [p * 2 - q for p, q in zip(hole_, lip)]
    rings = [[(p, height(p)) for p in border], [(p, height(p) + .0010) for p in lip], [(p, height(p) - .0016) for p in hole_], [(Vector((p.x * .97, .1180 + (p.y - .1180) * .97)), height(p) - .0070) for p in hole_]]
    for k in range(count):
        start = len(verts)
        for line in rings:
            verts += [polar(x, p.y, k * 2 * half + p.x / p.y) for p, x in line]
        for r in range(len(rings) - 1):
            for i in range(n):
                j, a = (i + 1) % n, start + r * n
                faces.append((a + i, a + j, a + n + j, a + n + i))
    o = mesh(verts, faces, [STEEL] * len(faces))
    if sum(p.normal.x * p.area for p in o.data.polygons) < 0:
        o.data.flip_normals()
    bm = bmesh.new()
    bm.from_mesh(o.data)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
    bm.to_mesh(o.data)
    bm.free()
    return o


def wheel():
    """The steel wheel of the GL: a pressed disc with eight openings close to its wavy edge, a silver dish around it, a bright ring on the rim and a
    large flat cap, which stands a centimetre proud of the rim."""
    t = .083
    tire = [(.063, .176), (.075, .195), (t, .218), (.081, .242), (.073, .265), (.060, .279), (.046, .2835), (.031, RADIUS), (.028, .281), (.022, .281), (.019, RADIUS),
            (-.019, RADIUS), (-.022, .281), (-.028, .281), (-.031, RADIUS), (-.060, .279), (-t, .220), (-.063, .176)]
    parts = [spin([(x, r, TIRE if i else None) for i, (x, r) in enumerate(tire)], 24), pressing(),
             spin([(.0360, .0800, None), (.0360, .1470, TIRE)], 16),
             spin([(.0375, .1410, None), (.0425, .1525, STEEL), (.0510, .1555, STEEL), (.0585, .1590, STEEL), (.0635, .1655, STEEL), (.0700, .1690, CHROME), (.0745, .1740, CHROME), (.0752, .1795, CHROME), (.0715, .1828, CHROME),
                   (-.060, .180, TRIM), (-.060, 0, TRIM)], 32),
             spin([(.0700, .0788, None), (.0736, .0822, TRIM)], 32),
             spin([(.0826, 0, None), (.0826, .0285, RIM), (.0813, .0298, RIM), (.0826, .0312, RIM), (.0826, .0690, RIM), (.0842, .0722, RIM), (.0836, .0758, RIM), (.0800, .0784, RIM), (.0690, .0790, RIM)], 24)]
    for o in parts:
        finish(o, 34)
    out = join("wheel", parts + badges.audi_rings(badges.Place((.0826, 0, 0), (1, 0, 0)), .0070, .0103, z=.0010, n=12, thick=.0018, flat=True))
    return out


def interior(parts):
    cabin(parts, SEAT_AT, [math.radians(a) for a in (0, 180, 215, 325)], .330, .860, .660, shelf=(-1.40, .925, .42))
    CAR.beside_wheels(parts, wider(ARCH_B))
    parts += looking_glass(.200, 1.232, (0, 1.300))


ROUGH_F = [(1.625, .235), (1.592, .410), (1.500, .555), (1.375, .626), (1.140, .626), (1.010, .535), (.925, .400), (.872, .235)]
ROUGH_B = [(-.850, .235), (-.905, .400), (-1.005, .535), (-1.140, .618), (-1.385, .618), (-1.510, .555), (-1.622, .410), (-1.675, .235)]


def traffic(level):
    far = level == "far"
    stations = [REAR, -2.12, -2.02, -1.70, -1.57, -1.35, -1.12, -1.00, -.30, .10, .56, .90, 1.25, 1.60, 1.90, 2.04, FRONT] if far else [REAR, -2.08, -1.60, -1.12, -.95, .10, .90, 1.60, 2.00, FRONT]
    # `Family.light` would leave out most points of the arches and end them in a spike: these are flat on top.
    k, arches = 3 if far else 6, [ROUGH_F, ROUGH_B] if far else [ROUGH_F[:1] + ROUGH_F[2:6] + ROUGH_F[7:], ROUGH_B[:1] + ROUGH_B[2:6] + ROUGH_B[7:]]
    arches = [[p for p in a[:-1] for _ in range(k)] + a[-1:] for a in arches]
    parts, hull = light(COACH, level, stations, arches, CAR.glass if far else CAR.glass[:2], ((FROM_FRONT, CAR.screen), (FROM_BACK, CAR.backlight)), CAR.inner + .01, CAR.sill)
    parts += [decal(hull, FROM_FRONT, box_of(-.366, .366, .562, .718), TRIM, .004), decal(hull, FROM_FRONT, box_of(-.115, .115, .620, .672), RIM, .007), decal(hull, FROM_BACK, box_of(-.235, .235, .677, .777), TRIM, .004)]
    right = [decal(hull, FROM_FRONT, box_of(.369, .633, .574, .710), LAMP, .005), decal(hull, FROM_FRONT, box_of(.637, .730, .574, .710), AMBER, .005), decal(hull, SIDE_R, box_of(1.915, 2.05, .574, .710), AMBER, .004),
             decal(hull, SIDE_R, box_of(-2.20, -2.070, .652, .718), TAIL, .004), decal(hull, SIDE_R, box_of(-2.20, -2.070, .720, .797), AMBER, .004),
             decal(hull, FROM_BACK, box_of(.285, .748, .652, .718), TAIL, .005), decal(hull, FROM_BACK, box_of(.288, .438, .720, .797), PRESSED, .005), decal(hull, FROM_BACK, box_of(.440, .748, .720, .797), AMBER, .005)]
    if far:
        right += [decal(hull, SIDE_R, [(.80, .5655), (-.90, .5765), (-.90, .5895), (.80, .5785)], RIM, .006)]
    parts += both(right)
    return [o for o in parts if o] + bumper(True, level) + bumper(False, level) + [box((0, 2.136, .452), (.47, .012, .100), TRIM)]


def build():
    parts, panes = [], []
    skin, screen = shell(parts, panes)
    parts += both(sides(skin)) + lid(skin, screen)
    flap_ = rounded([(-1.414, .786), (-1.572, .788), (-1.574, .913), (-1.414, .912)], .014, 3)
    parts.append(gap(skin, flap_ + flap_[:1], .0045, SIDE_R))
    # The hollow for a finger at its rear edge.
    parts.append(patch("notch", skin, SIDE_R, [(-1.5735 + .0135 * math.sin(t), .852 + .0185 * math.cos(t)) for t in np.linspace(0, math.pi, 9)], TIRE, .0014, .03))
    face(parts, skin)
    tail(parts, skin)
    bumpers(parts)
    interior(parts)
    parts += both(mirror()) + aerial(skin)
    return done(parts, panes, wheel())


if __name__ == "__main__":
    run(Spec("audi80", AXLE, RADIUS, .166, TRACK, .185, lambda p: True, lift=.016, far_only=traffic, disc=STEEL, far_glass=False), build)
