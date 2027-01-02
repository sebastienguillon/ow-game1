"""Autobianchi A112 Junior of the sixth series (1982 to 1984): the small three-door car from Milan, as a good many Parisians drove it. Run as in carkit.py.

Measured in nine photos of six cars at once: a blue French Junior from four sides, a dark one of the sixth series from two, an LX from above, and a silver Elite from the side in Paris.
What makes the shape: round headlamps deep in black hoods, into which the wings run as round ridges that stand above the bonnet; a tall upright cabin under a roof with a folded edge all around; a hatch
that is nearly flat in the middle and bends over the shoulders; a fine ledge along the flank below the handle and a second one above the black sill; broad black arches that go over into the bumpers.
"""
import functools
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import badges
from audi80 import Way, laid
from classic_wheels import mesh, polar, spin
from family import *
from talbot1308 import hair, reflector, swab

AXLE, TRACK, RADIUS = 1.019, (.625, .612), .265
FRONT, REAR = 1.587, -1.588
SEAT_AT = (.310, -.090, .440)
PLATE_TEXT = "418 DLX 75"
RESIN = SATIN      # bumpers, arches and sills: in TRIM they turned brownish grey in the sun

# Along the middle: the face below the hatch, the hatch, the fold of the roof over it, the roof, the screen, the bonnet.
CENTRE = Curve((REAR, .738), (-1.585, .7415), (-1.580, .7465), (-1.515, .8070), (-1.460, .8610), (-1.440, .8860), (-1.300, 1.0530), (-1.145, 1.2350), (-1.118, 1.2620), (-1.103, 1.2720), (-1.095, 1.2780), (-1.090, 1.2860), (-1.082, 1.2970), (-1.040, 1.3390), (-1.000, 1.3455), (-.900, 1.3550), (-.720, 1.3640),
               (-.450, 1.3660), (-.180, 1.3610), (.080, 1.3510), (.250, 1.3415), (.340, 1.3300), (.400, 1.3160),
               (.800, .8800), (.925, .8700), (1.060, .8530), (1.135, .8415), (1.310, .8070), (1.458, .7735), (1.530, .7565), (1.565, .7480), (1.580, .7435), (FRONT, .7380))
BONNET = Curve((.50, .8980), (.70, .8865), (.80, .8800), (.925, .8700), (1.060, .8530), (1.135, .8415), (1.310, .8070), (1.458, .7735), (1.530, .7565), (1.565, .7480), (1.580, .7435), (FRONT, .7380))      # its middle, carried on backwards: at the sides it reaches further back
ROOF = Curve((-1.10, 1.3280), (-1.040, 1.3395), (-1.000, 1.3455), (-.900, 1.3550), (-.720, 1.3640), (-.450, 1.3660), (-.180, 1.3610), (.080, 1.3510), (.250, 1.3415), (.340, 1.3300))      # as if it went on behind its rear edge


def brow(s):
    """The slanted face above the hatch, from the gutter up to the edge of the roof."""
    return 1.2865 + (s + 1.0900) * 1.32


def least(a, b, r):
    """The lower of two heights, with the edge between them rounded over r."""
    d = a - b
    return (a + b - math.sqrt(d * d + r * r)) / 2 + r * .25 * max(1 - abs(d) / (4 * r), 0)


# The flank where it stands furthest out, just below the upper ledge, and how much further out the panel below that bulges.
LEDGE_X = Curve((-1.545, .640), (-1.520, .651), (-1.490, .6640), (-1.40, .675), (-1.20, .6890), (-.70, .7020), (-.10, .7065), (.50, .7050), (.75, .6990), (1.00, .6850), (1.20, .6755), (1.35, .6680), (1.44, .6600), (1.480, .6500), (1.505, .6350), (1.524, .6205), (1.54, .6050))
BELLY = Curve((-1.52, .020), (-1.40, .022), (-.38, .0210), (.20, .0170), (.62, .0120), (.90, .0060), (1.37, -.0060), (1.52, 0))
LEDGE_Z = Curve((-1.55, .7300), (-1.50, .7480), (-1.20, .7550), (-.70, .7550), (.50, .7500), (1.00, .7350), (1.45, .7180), (1.53, .7140))
SILL_Z = Curve((-1.50, .4560), (-.70, .4540), (.75, .4480), (1.55, .4480))      # the lower ledge, above the sill
def hatch_y(z):
    """Where the joint of the hatch lies in side view, at a height: a curve through six measured points of it, without their little steps."""
    z = min(max(z, .720), 1.290)
    return ((1.21996 * z - 4.55902) * z + 6.25067) * z - 4.16146


def turned_in(d):
    """How far the cabin turns in towards the hatch, d ahead of its joint."""
    return .0780 * math.exp(-d / .118)


TUMBLE = Curve((-1.10, .2750), (-.80, .2620), (-.40, .2450), (0, .2200), (.30, .2050))      # how far the sides of the cabin lean in
BOTTOM = Curve((REAR, .420), (-1.40, .400), (-1.26, .330), (-.80, .285), (.80, .285), (1.25, .330), (1.40, .400), (FRONT, .420))
# The wing: the joint of the bonnet, the round ridge above it, and where the ridge has turned down into the flank. At the nose ridge and flank are the circle of the headlamp's hood.
JOINT_X = Curve((.62, .541), (.70, .5350), (.90, .5150), (1.10, .4900), (1.30, .4530), (1.45, .4210), (1.55, .3850), (1.60, .3750))
JOINT_DROP = Curve((.60, .018), (.80, .0240), (1.10, .0215), (1.30, .0190), (1.60, .0190))      # how far it lies below the middle
RIDGE_X = Curve((.62, .600), (.90, .5850), (1.10, .5750), (1.30, .5550), (1.45, .5320), (1.53, .5120))
RIDGE_Z = Curve((.60, .8640), (.70, .8620), (.876, .8570), (1.06, .8500), (1.25, .8370), (1.37, .8220), (1.45, .8060), (1.49, .7930), (1.525, .7720))
ROUND = Curve((.62, 1.40), (.80, 1.43), (1.00, 1.55), (1.20, 1.62), (1.35, 1.52), (1.45, 1.45), (1.52, 1.58))      # how full the wing is between its ridge and the ledge: 1 would be a flat slope, 2 a quarter of an ellipse
EYE = Vector((.5120, .6600))      # the middle of the headlamp in front view
HOOD_R = .109

# How far both ends bend back towards their corners, and how far they lean.
BOW_F = Curve((0, 0), (.20, .0070), (.30, .0180), (.384, .0330), (.45, .0410), (.512, .0460), (.56, .0510), (.60, .0560), (.63, .0600), (.66, .0635), (.70, .0680))
LEAN_F = Curve((.38, .110), (.46, .075), (.551, .0320), (.60, .0155), (.66, .0040), (.71, 0), (.75, .001), (.79, .003))
BOW_T = Curve((0, 0), (.35, .0100), (.50, .0190), (.612, .0330), (.64, .0480), (.665, .0720), (.70, .1150))      # the tail below the hatch
BOW_H = Curve((.735, .165), (.80, .215), (.86, .265), (.90, .275), (1.00, .230), (1.10, .165), (1.235, .060), (1.28, 0))      # the hatch over the height, times x squared: nearly straight at the roof, and round at the shoulders
LEAN_T = Curve((.40, .050), (.56, .024), (.70, 0), (.80, 0))


class Screen(Windscreen):
    """Each of its three lines has a bow of its own: the joint runs straight for long and turns late."""
    CURLS = (0, 0, .585)

    def bend(self, k, x):
        a = min(abs(x) / self.lines[k][0], self.reach) ** 2
        return a + (a * a - a) * self.CURLS[k]

    def flank(self, x, y):
        """The edge of the pillar is straight, but only down to its foot: the ridge of the wing begins right ahead of that, further in."""
        t = smooth(self.head - .30, self.head - .04, y) * (1 - smooth(self.foot - .02, self.sill - .01, y))
        (x0, z0), (x1, z1) = self.pillar
        return (lambda z: x(z) + (x0 + (x1 - x0) * (z - z0) / (z1 - z0) - x(z)) * t * smooth(z0 - .010, z0 + .040, z)) if t else x


SCREEN = Screen((.512, .315, 1.283, .085, .027), (.600, .641, .893, .145, .020), (.600, .645, .857, .156, .020), ((.634, .885), (.562, 1.285)), .036, (.055, .050), tight=.016, reach=1.06)


def nosing(s):
    return smooth(1.28, FRONT, s)


def hatch_at(z):
    """Where the middle of the hatch lies at a height."""
    a, b = REAR, -1.095
    for _ in range(18):
        m = (a + b) / 2
        a, b = (m, b) if CENTRE(m) < z else (a, m)
    return a


HATCH_S = Curve(*[(z, hatch_at(z)) for z in (.742, .80, .86, .90, .95, 1.0, 1.06, 1.12, 1.18, 1.235, 1.27)])


def shift(x, s, z):
    """How far a place of the skin lies ahead of (> 0) or behind its station."""
    a, d = abs(x), 0.0
    if s > 1.28:
        d -= nosing(s) * (BOW_F(a) + LEAN_F(z))
    if s < -.70:
        k = smooth(.716, .744, z)
        hatch = BOW_H(z) * a * a * smooth(-.72, min(HATCH_S(max(z, .742)), -1.10), s) if k else 0
        tail_ = (BOW_T(a) + LEAN_T(z)) * smooth(-1.25, REAR, s) if k < 1 else 0
        d += hatch * k + tail_ * (1 - k)
    return d


def warp(x, y, z):
    return x, y + shift(x, y, z), z


def cab(y, z):
    """Half width of the cabin above the shoulder."""
    return .6310 - TUMBLE(y) * (z - .900) - turned_in(y - hatch_y(z)) * (1 - .35 * smooth(.95, 1.23, z))


def side(y, z):
    """Half width of the flank up to the ledge."""
    lo, hi = SILL_Z(y), LEDGE_Z(y)
    b = BELLY(y)
    shape = .30 + .70 * smooth(lo - .06, lo + .09, z) if b > 0 else smooth(lo, .60, z)
    return LEDGE_X(y) + b * shape * (1 - .74 * smooth(hi - .09, hi, z)) - .006 * (1 - smooth(.36, lo - .006, z))


@functools.lru_cache(None)
def true(s, kind, z):
    """Where the flank of a station really lies, and its half width there: both ends bend away from the station, and so does the skin beside the windscreen."""
    x, y = .6, s
    for _ in range(14):
        x = {"side": side, "cab": cab, "ledge": lambda y, z: LEDGE_X(y)}[kind](y, z)
        new = s + shift(x, s, z) - SCREEN.swept(x, s) * smooth(*SCREEN.level, z)
        y = (y + new) / 2
    return y, x


def round_lamp_edge(y, x, z):
    """Around the headlamp the wing is the circle of its hood."""
    circle = EYE.x + math.sqrt(max(.1085 ** 2 - max(z - EYE.y, 0) ** 2, 0))
    return x + (min(circle, x) - x) * smooth(1.46, 1.518, y)


def section(y, t):
    """(x, z) of the shoulder ahead of the doors, at the share t of the way up from the ledge to the foot of the cabin, or to the top of the wing's ridge."""
    k = smooth(.600, .690, y)
    z0 = LEDGE_Z(y) + .004
    x0 = round_lamp_edge(y, LEDGE_X(y) - .002 * (1 - smooth(1.34, 1.43, y)), z0)
    x1, z1 = cab(y, .868) * (1 - k) + (RIDGE_X(y) + .014) * k, .868 * (1 - k) + (RIDGE_Z(y) - .003) * k
    p = ROUND(y)
    d = SHOULDER(t) * (1 - k) + (1 - (1 - t ** p) ** (1 / p)) * k
    return x0 + (x1 - x0) * d, z0 + (z1 - z0) * t


SHOULDER = Curve((0, 0), (.20, .080), (.40, .205), (.58, .385), (.74, .590), (.88, .800), (1, 1))      # the same below the windows: how far in at which share of the height


@functools.lru_cache(None)
def ahead(s, t):
    """(x, z) of such a point for a station, which is swept back beside the windscreen and bends back at the nose, and where it lies."""
    y = s
    for _ in range(14):
        x, z = section(y, t)
        y = (y + s + shift(x, s, z) - SCREEN.swept(x, s) * smooth(*SCREEN.level, z)) / 2
    return Vector((x, z, y))


def on_wing(s):
    """0 where the cabin stands on the flank, 1 where the round ridge of the wing does."""
    return smooth(.600, .690, ahead(s, 1).z) if s > .3 else 0


@functools.lru_cache(None)
def crest(s):
    """(x, z) of the shoulder below the windows. On the wing it is the top of the ridge, and behind the rear pillar the round edge beside the hatch."""
    if s > .3:
        return ahead(s, 1).xy
    a = Vector((true(s, "cab", .868)[1], .868))
    if s < -1.25:
        zh = CENTRE(s)
        b = Vector((.5900 + .012 * smooth(-1.44, -1.56, s), min(.868, zh - .012)))
        a = a.lerp(b, smooth(-1.370, -1.450, s))
        a.y = min(a.y, zh - .012)
    return a


def ledge(d, out):
    """The upper ledge: its lower edge stands out, and above it the metal lies further in. It runs out behind the headlamp."""
    def z(s):
        y = true(s, "ledge", .75)[0]
        v = min(LEDGE_Z(y), crest(s).y - .020)
        return v + d

    def x(s):
        y, x_ = true(s, "ledge", .75)
        return round_lamp_edge(y, x_ + out * (1 - smooth(1.34, 1.43, y)), z(s))
    return z, x


def low(s):
    return BOTTOM(s)


def flank(z, n=2, crease=False, fine=False, out=0.0):
    """A line of the flank at a height (a number or a curve over the real place), which stays below the ledge and above the bottom."""
    at_ = lambda s: z(true(s, "ledge", .75)[0]) if callable(z) else z
    height = lambda s: min(max(at_(s), low(s) + .012 + .1 * max(at_(s) - .285, 0)), ledge(-.004, 0)[0](s) - .010 - .25 * max(.745 - at_(s), 0))
    return Line(height, lambda s: true(s, "side", round(height(s), 4))[1] + out, n, crease, fine)


def share(t, tail_, fine=False):
    """A row of the round shoulder between ledge and crest: at the share t of the way up. tail_: how far in it lies beside the hatch, where the shoulder is rounder."""
    (z0, x0) = ledge(.004, -.0020)

    def x(s):
        if s > .3:
            return ahead(s, t).x
        k = SHOULDER(t) + (tail_ - SHOULDER(t)) * smooth(-1.25, -1.44, s)
        return x0(s) * (1 - k) + crest(s).x * k
    return Line(lambda s: ahead(s, t).y if s > .3 else z0(s) * (1 - t) + crest(s).y * t, x, 1, fine=fine)


def up(z, n=2, fine=False):
    """The side of the cabin. Over the wing and the tail these lines lie above the skin and only carry its slope on."""
    def x(s):
        c = crest(s)
        k = max(on_wing(s), smooth(-1.370, -1.450, s))
        return true(s, "cab", z)[1] * (1 - k) + (c.x - (.55 + .9 * on_wing(s)) * (z - c.y)) * k
    return Line(lambda s: z if z > crest(s).y + .01 else crest(s).y + .01 + (z - .88) * .1, x, n, fine=fine)


LINES = [Line(low, lambda s: true(s, "side", .30)[1] - .030, 1), Line(lambda s: low(s) + .010, lambda s: true(s, "side", .30)[1] - .006, 1, fine=True), flank(.398, 1), flank(lambda y: SILL_Z(y) - .0075, 1, True, True, .0044), flank(lambda y: SILL_Z(y) + .0045, 1, True, True, -.0015),
         flank(.500, 2), flank(.565, 2, fine=True), flank(.630, 2), flank(.690, 1), Line(*ledge(-.0045, .0060), 1, True, True), Line(*ledge(.0040, -.0020), 1, True), share(.20, .045, True), share(.40, .130), share(.58, .255, True), share(.74, .430), share(.88, .680, True),
         Line(lambda s: crest(s).y, lambda s: crest(s).x, 1), up(.884, 1, True), up(.902, 1), *(up(z, 1, i % 4 != 2) for i, z in enumerate(np.arange(.925, 1.2501, .025))), up(1.265, 1), up(1.283, 1, True), up(1.300, 1, True), up(1.400, 1)]


GUTTER_X = Curve((-1.10, .5120), (-.80, .5230), (-.40, .5320), (0, .5430), (.20, .5480), (.34, .5490))
GUTTER_Z = Curve((-1.10, 1.2860), (-.80, 1.2960), (-.40, 1.3040), (0, 1.3030), (.15, 1.2990), (.34, 1.2920))


def top(x, s):
    a = abs(x)
    if s > .58:      # the bonnet, its joint, and the ridge of the wing beside it
        y = s - nosing(s) * BOW_F(a)
        jx, c = JOINT_X(y), BONNET(s)
        jz = c - JOINT_DROP(y)
        if a <= jx:
            t = a / jx
            return c - (c - jz) * (.55 * t * t + .45 * t ** 7)
        rx, rz = RIDGE_X(y), RIDGE_Z(y)
        if a >= rx:
            return rz - .18 * (a - rx)      # further out only the rows of the flank count
        t = (a - jx) / (rx - jx)
        return jz + (rz - jz) * (.55 * math.sin(t * math.pi / 2) + .45 * smooth(0, 1, t))
    if s < -1.0875:
        return CENTRE(s)
    # The roof, its face above the hatch, and the slope down to the gutter over the windows, which is a clear fold at the rear and a soft one over the doors.
    soft = .004 + .010 * smooth(-.7, .2, s)
    z = ROOF(min(s, .34)) - .070 * a * a
    if s > .34:
        z += CENTRE(s) - CENTRE(.34)
    if s < -.9:
        z = least(z, brow(s), .003)
    return least(z, side_slope(s) - .84 * a, soft)


def side_slope(s):
    """The slope above the gutter: how high it would be in the middle of the car."""
    return GUTTER_Z(s) + .84 * GUTTER_X(s) + .004


def corner(s):
    """Round beside the hatch, tight along the fold over the windows. The rows of the flank lead to the top of the wing's ridge by themselves."""
    if s > .5:
        return .012, .006
    roof = smooth(-1.100, -1.060, s)
    tail_ = 1 - smooth(-1.46, -1.37, s)
    return .020 - .010 * roof + .014 * tail_, .022 - .010 * roof - .010 * tail_


def across(s):
    """Columns of the top from the corner (0) to the middle (1). On the nose they gather on the slope between ridge and joint."""
    plain = [0, .03, .055, .075, .095, .13, .20, .30, .44, .60, .80, 1]
    k = smooth(.62, .84, s)
    if not k:
        return plain
    y = s - nosing(s) * .045
    edge_ = crest(s).x - .012
    tj = 1 - JOINT_X(y) / edge_
    wing = [0, tj * .20, tj * .42, tj * .64, tj * .84, tj, tj + .025, tj + .08, tj + .20, tj + .38, tj + (1 - tj) * .78, 1]
    wing[9] = min(wing[9], tj + (1 - tj) * .5)
    return [a + (b - a) * k for a, b in zip(plain, wing)]


STATIONS = [REAR, -1.5865, -1.584, -1.580, -1.573, -1.563, -1.550, *np.linspace(-1.533, -1.380, 10), *np.linspace(-1.360, -1.160, 15), -1.143, -1.130, -1.119, -1.110, -1.103, -1.0975, -1.093, -1.0895, -1.086, -1.079, -1.072, -1.066, -1.061, -1.056, -1.051, -1.046, -1.040, -1.028, -1.005, -.975, -.935,
            *np.linspace(-.870, .090, 10), .150, .210, .265, .310, *np.linspace(.820, .980, 9), *np.linspace(1.02, 1.26, 6), *np.linspace(1.305, 1.45, 6), 1.474, 1.495, 1.514, 1.530, 1.544, 1.556, 1.566, 1.574, 1.5795, 1.5835, 1.586, FRONT]
COACH = Coach(STATIONS, LINES, top, corner, across, warp, .0045, .0045, screen=SCREEN)
COACH.valley = "level"      # with "deep" the end panel of the tail had two gaps in it, and the edge below the hatch could not be cut
COACH.cols = {None: ([.25, .50, .68, .80, .88, .94, .975, 1], [.20, .40, .58, .70, .79, .87, .94, 1]), "far": 0, "tiny": 0}

ARCH_F = smooth_line([(.760, .235), (.768, .300), (.780, .400), (.800, .472), (.850, .541), (.900, .583), (.960, .613), (1.020, .628), (1.070, .631), (1.130, .6240), (1.190, .6060), (1.245, .5810), (1.290, .5610), (1.320, .5440), (1.355, .470), (1.380, .350), (1.390, .235)], 2)
ARCH_B = smooth_line([(-.745, .235), (-.750, .300), (-.762, .390), (-.785, .455), (-.830, .525), (-.880, .564), (-.940, .586), (-1.000, .592), (-1.060, .586), (-1.120, .5710), (-1.170, .5480), (-1.208, .5220), (-1.238, .485), (-1.277, .410), (-1.305, .320), (-1.320, .235)], 2)
DOOR_GLASS = [(-.316, .894, .030), (-.316, 1.258, .032), (-.020, 1.2585, .3), (.239, 1.2480, .042), (.509, .894, .028), (.200, .894, .3)]
QUARTER_GLASS = [(-.404, .894, .032), (-.700, .894, .3), (-1.184, .894, .050), (-.958, 1.256, .055), (-.680, 1.2605, .3), (-.404, 1.258, .030)]
BACKLIGHT = mirror_x([(0, 1.2290, .5), (.250, 1.2270, .3), (.4400, 1.2195, .045), (.4790, .9020, .050), (.260, .9075, .3), (0, .9095, .5)])


def wider(path, d=.013):
    """The arch cut into the skin is a little larger than the opening: whatever the simplified versions make of its edge stays behind the lip."""
    a, b = min(p[0] for p in path), max(p[0] for p in path)
    c, r, top_ = (a + b) / 2, (b - a) / 2, max(p[1] for p in path)
    return [Vector((c + (p[0] - c) * (r + d) / r, p[1] + d * smooth(.25, top_, p[1]))) for p in path]


CAR = Family(COACH, (wider(ARCH_F), wider(ARCH_B)), [DOOR_GLASS, QUARTER_GLASS], SCREEN.outline(), BACKLIGHT, (-1.220, .600, .305, (-.700, .520)), .43, None, (.013, .036, .025), (None, None), .010, .05, lips=(None, None), rubber=(TIRE, TIRE), under=-.95)


def crisp(hull):
    """Both ledges of the flank are narrow, and the broad panels beside them would decide how they are shaded: they would not be seen at all. Each strip gets the light of its own faces only."""
    me = hull.data
    normals = [Vector(n.vector) for n in me.corner_normals]

    def strip_of(p):
        """1 and 3 are the lower and the upper ledge, 0, 2 and 4 the panels below, between and above them."""
        c = p.center
        if abs(c.x) < .60 or not .40 < c.z < .80 or not -1.47 < c.y < 1.42 or p.material_index != 0:
            return None
        for k, line, half in ((1, SILL_Z(c.y) - .0015, .0062), (3, LEDGE_Z(c.y) - .0002, .0052)):
            if abs(c.z - line) < half and p.normal.z > (.12 if k == 1 else .30):
                return k
            if c.z < line:
                return k - 1
        return 4
    kind = [strip_of(p) for p in me.polygons]
    near = {v for p, k in zip(me.polygons, kind) if k in (1, 3) for v in p.vertices}
    around_ = {}
    for p, k in zip(me.polygons, kind):
        for v in p.vertices:
            if v in near and k is not None:
                around_.setdefault((v, k), []).append(p)
    for p, k in zip(me.polygons, kind):
        for li, v in zip(p.loop_indices, p.vertices):
            if v in near and k is not None:
                normals[li] = sum((q.normal * q.area for q in around_[v, k] if q.normal.dot(p.normal) > .85), Vector()).normalized()
    me.normals_split_custom_set([tuple(n) for n in normals])


# --- Small tools -----------------------------------------------------------------------------

def block(back, front, material, bevel=.0015, seg=1):
    """A solid between two outlines with four corners each, such as a lamp on the wing or the blocks beside the plate."""
    o = solid(make("block", [Vector(p) for p in (*back, *front)], [[3, 2, 1, 0], [4, 5, 6, 7]] + [[i, (i + 1) % 4, (i + 1) % 4 + 4, i + 4] for i in range(4)], material))
    if bevel:
        bm = bmesh.new()
        bm.from_mesh(o.data)
        bmesh.ops.bevel(bm, geom=bm.edges[:], offset=bevel, segments=seg, profile=.5, affect="EDGES")
        bm.to_mesh(o.data)
        bm.free()
    finish(o, 40)
    return o


def joint(skin, line, width=.0055, frame=SIDE_R, n=4, closed=False, offset=.0020):
    """A joint between two panels. It counts as an emblem, so that it stays whole from 16 m on."""
    return badges.marked(1)(laid)(skin, frame, smooth_line([Vector(p) for p in line], n) if n else line, width, TIRE, offset, closed=closed)


def ridge(rows, material, look, angle=40):
    o = sheet(rows, material, look)
    finish(o, angle)
    return o


# --- Nose ------------------------------------------------------------------------------------

def nose(x, z, d=0.0):
    """The front of the bonnet carried on downwards, d ahead of it."""
    return Vector((x, FRONT - BOW_F(abs(x)) + d, z))


def hood_y(p):
    """The front edge of the headlamp's hood leans forward, and its inner corner comes out to the corner of the bonnet."""
    return 1.535 + .1267 * (p[1] - EYE.y) + .0130 * smooth(.470, .395, p[0]) * smooth(.600, .705, p[1])


def hood_line():
    """The hood in front view: a circle, which the corner of the bonnet pulls out on its inner side."""
    arc = [EYE + HOOD_R * Vector((math.cos(a), math.sin(a))) for a in np.linspace(math.radians(-96), math.radians(113), 27)]
    return arc + smooth_line([arc[-1], (.430, .7450), (.400, .7280), (.3850, .7215)], 3)[1:] + smooth_line([(.3850, .7215), (.392, .700), (.398, .670), (.405, .630), (.425, .585), (.460, .560), arc[0]], 2)[1:-1]


def hood():
    """The black hood: a rounded lip, and from there a smooth funnel down to the glass."""
    line = hood_line()

    def grown(d):
        return [Vector(p) for p in badges.grown(line, d)]

    def at(q, y):
        return Vector((q.x, y, q.y))
    rows = []
    for o, u, p, a, b, c in zip(grown(-.0045), grown(-.0028), line, grown(-.0025), grown(-.0085), grown(-.0115)):
        y, e = hood_y(p), (p - EYE).normalized()
        g = EYE + e * .0800
        mixed = [at(c.lerp(g, t), (y - .0050) * (1 - s) + 1.4990 * s) for t, s in ((.28, .46), (.62, .84))]
        rows.append([at(o, y - .046), at(u, y - .0150), at(p, y - .0110), at(p, y - .0035), at(a, y), at(b, y - .0006), at(c, y - .0050), *mixed, at(g, 1.4990), at(EYE + e * .0785, 1.4900)])
    return ridge(rows + rows[:1], TRIM, (0, -1, 0), 45)


def front_hollow(skin):
    """One dark hollow behind both hoods and the grille between them."""
    edge = [Vector(p) for p in badges.grown(hood_line(), -.008)]
    up_ = [(x, top(x, FRONT) - .0065) for x in (0, .12, .24, .33, .372)]
    return pocket(skin, FROM_FRONT, mirror_x(up_ + [tuple(p) for p in edge[32:26:-1] if p.x > .397] + [tuple(p) for p in edge[26:0:-1]] + [(.455, .5570), (0, .5570)]), .085, TIRE, .05)


HOOD_IN = Curve((.560, .452), (.575, .434), (.585, .425), (.630, .405), (.670, .398), (.700, .392), (.72, .386))      # the inner edge of the hood at a height


def headlamp():
    """A domed clear glass with a few lines pressed into it, before a deep bowl: upright lines above, and below the middle some that spread out."""
    r = .0785

    def at(x, z, d):
        a = Vector((x - EYE.x, z - EYE.y)) / r
        return Vector((x, 1.4940 + .0170 * (1 - min(a.length_squared, 1)) + d, z))
    edge = [EYE + r * Vector((math.cos(a), math.sin(a))) for a in np.linspace(0, math.tau, 40, False)]
    out = [turned([(-.0400, r + .0016), (-.0040, r + .0020), (.0040, r + .0014), (.0060, r + .0004), (.0020, r - .0020)], 32, TRIM, (EYE.x, 1.4940, EYE.y), (0, 1, 0))]
    out += reflector(at, edge, EYE, (.0800, .0800))
    for i, u in enumerate(np.linspace(-.90, .90, 21)):
        half = math.sqrt(1 - u * u) * .97
        foot = -.04 if i % 3 else -.16
        lean = .04 * math.sin(2.4 * i)
        out.append(hair(at, [EYE + r * Vector((u + lean * t, half + (foot - half) * t)) for t in np.linspace(0, 1, 5)], .0013 if i % 2 else .0009))
        if i % 2 == 0 and abs(u) < .85:
            out.append(hair(at, [EYE + r * Vector((u * (.55 + .45 * t), -.20 - (half - .20) * t)) for t in np.linspace(0, 1, 4)], .0012))
    for s in SIDES:
        out.append(hair(at, [EYE + r * Vector((s * u, -.10 - .05 * u)) for u in (.25, .55, .90)], .0016))
    return out


def face(parts, skin):
    parts += both([hood()] + headlamp())
    # The smooth black strip below the bonnet's edge, between the corners of the hoods.
    rows = []
    for x in np.linspace(-.3930, .3930, 15):
        t = min(top(x, FRONT), .7300) - .0028
        rows.append([nose(x * k, z, d) for z, d, k in ((t, -.020, 1), (t, -.0080, 1), (t - .0030, -.0062, 1), (.6940, -.0066, 1.033), (.6912, -.0090, 1.035), (.6905, -.0300, 1.035))])
    parts.append(ridge(rows, TRIM, (0, -1, 0), 35))
    # Seven blades. They are front edges only: deeper upper sides caught the sun through the gaps, which are black in every photo.
    for k in range(7):
        z = .6830 - .0180 * k
        e = HOOD_IN(z) + .006
        parts.append(ridge([[nose(x, z + dz, d - .0190) for dz, d in ((.0042, -.0075), (.0038, -.0016), (.0024, 0), (-.0036, 0), (-.0042, -.0040))] for x in np.linspace(-e, e, 9)], TRIM, (0, -1, 0), 25))
    parts += autobianchi(badges.Place(nose(0, .6275, -.0150), (0, 1, .03)), .0418, .0386, ring=STEEL, sign=STEEL)
    parts += badges.marked(2)(lambda: [badges.stroke(badges.Place(nose(0, .6275, -.0150), (0, 1, .03)), [(.0098 + .0040 * math.sin(v), -.0110 + .0024 * v) for v in np.linspace(0, 7.5, 11)], .0016, TRIM, .0052, .0052)])()      # the small dark flourish on the strip


@badges.emblem
def autobianchi(place, rx, ry, z=.0060, field=TRIM, ring=RIM, sign=RIM):
    """The maker's sign: in an oval ring a triangle and, on its right, an upright strip whose slanted top carries the triangle's side on."""
    k_ = .90 if ring is not None else 1      # inside a ring it stands free

    def at(*pts):
        return [(u * rx * k_, v * ry * k_) for u, v in pts]

    def oval(k, n=28):
        return badges.circle(rx * k, n, ry=ry * k)
    out = [badges.plate(place, oval(.98), field, -.006, z * .5)] if field is not None else []
    if ring is not None:
        w = .0021 / rx
        out.append(badges.plate(place, [oval(1), oval(1 - w)], ring, 0, z))
    return out + [badges.plate(place, at(*p), sign, z * .5, z * .8) for p in (((-.84, -.42), (-.08, -.42), (-.12, .32)), ((.06, -.42), (.46, -.42), (.48, .80), (.06, .44)))]


# --- Bumpers ---------------------------------------------------------------------------------

# The upper edge of the front bumper's face from above, from the wheel to the middle, and the same line 10 cm further in: between the two lies the profile.
BEAM_F = [(.7380, 1.3000), (.7380, 1.3850), (.7310, 1.4330), (.7150, 1.4850), (.6920, 1.5250), (.6600, 1.5720), (.6180, 1.6050), (.5400, 1.6165), (.4440, 1.6230), (.2260, 1.6340), (0, 1.6440)]
CORE_F = [(.6380, 1.3000), (.6380, 1.3600), (.6340, 1.4050), (.6240, 1.4400), (.6070, 1.4700), (.5850, 1.4970), (.5550, 1.5120), (.5000, 1.5200), (.4300, 1.5235), (.2240, 1.5340), (0, 1.5440)]
BEAM_B = [(.7380, -1.1970), (.7400, -1.3300), (.7380, -1.4500), (.7310, -1.4950), (.7120, -1.5250), (.6800, -1.5450), (.6400, -1.5570), (.5630, -1.5670), (.4950, -1.5760), (.2400, -1.6040), (0, -1.6245)]
CORE_B = [(.6380, -1.1970), (.6400, -1.3200), (.6380, -1.3950), (.6320, -1.4230), (.6180, -1.4410), (.5970, -1.4510), (.5700, -1.4580), (.5250, -1.4670), (.4700, -1.4760), (.2350, -1.5040), (0, -1.5245)]
# Both end at the wheel along its arch: how far along the car at a height.
END_F = Curve((.280, 1.4280), (.302, 1.4210), (.350, 1.4100), (.390, 1.3960), (.420, 1.3830), (.460, 1.3620), (.500, 1.3400), (.525, 1.3240), (.5480, 1.3040), (.5700, 1.3200), (.600, 1.3300))
END_B = Curve((.260, 1.4200), (.329, 1.3860), (.356, 1.3430), (.410, 1.2890), (.458, 1.2480), (.490, 1.2260), (.5180, 1.1990), (.5490, 1.2200), (.580, 1.2280))
LIP_D = Curve((0, .0740), (.226, .0590), (.444, .0430), (.540, .0415), (.618, .0500), (.660, .0535), (.692, .0510), (.715, .0555), (.731, .0605), (.738, .0610))      # how far behind the face the lip along the body stands
# The heights of the front one over the place along the car: the edge between its face and the slope above it, the foot of the lip, and the lip's top. Beside the wheel all three run together into the arch.
EDGE_Z = Curve((1.300, .5490), (1.327, .5470), (1.345, .5430), (1.385, .5375), (1.420, .5290), (1.460, .5210), (1.510, .5110), (1.540, .5010), (1.570, .4920), (1.600, .4800), (1.612, .4765))
FOOT_Z = Curve((1.300, .5660), (1.330, .5630), (1.350, .5520), (1.385, .5300), (1.433, .5270), (1.485, .5250), (1.525, .5220), (1.572, .5195), (1.605, .5110), (1.6165, .5050))
LIP_Z = Curve((1.300, .5690), (1.334, .5670), (1.360, .5620), (1.385, .5560), (1.485, .5560), (1.572, .5540), (1.605, .5440), (1.6165, .5372))
LIP_B = Curve((0, .115), (.444, .150), (.540, .155), (.618, .150), (.692, .130), (.738, .110))      # and how far back its upper side reaches


def plate_bed(z):
    """The flat field for the number plate in the front bumper: how far ahead at a height."""
    return 1.6100 + .115 * (z - .413)


def front_profile(o):
    """(height, how far behind the face), from the back of the upper side around the front to the underside."""
    u = smooth(1.590, 1.440, o.y)
    lip, low_ = LIP_D(o.x), 1 - .50 * u
    t, f, l = EDGE_Z(o.y), FOOT_Z(o.y), LIP_Z(o.y)
    slope = lambda d, z: z * (1 - u) + (t + (f - t) * d / lip) * u      # in front a level shelf with a slope before it, at the sides the slope alone
    line = [(l + .0108, LIP_B(o.x)), (l + .0028, lip + .012), (l, lip + .0035), (max(l - .0047, f + .002), lip), (f + .0016, lip - .0010), (f + .0006, lip - .0040), (slope(.034, f), .0340), (slope(.027, f - .0030), .0270), (slope(.0035, t + .0050), .0035), (t, 0), (t - .0023, .0003), (t - .0030, .0005)]
    line += [((t - .0030) * (1 - k) + .4350 * k, .0005 + .0025 * k) for k in (.25, .50, .75)]      # its end follows the wheel at these heights, too
    line += [(.4350, .0030), (.3920, .0110), (.3760, .0190 * low_), (.3630, .0400 * low_), (.3560, .0520 * low_), (.3500, .0460 * low_), (.3020, .0780 * low_), (.2860, .0920 * low_), (.2920, .1650)]
    if abs(o.x) < .2415:
        line[11:19] = [(z, max(d, o.y - plate_bed(z))) for z, d in line[11:19]]
    return line


CREASE_B = Curve((-1.57, .5330), (-1.50, .5330), (-1.40, .5235), (-1.34, .5180), (-1.27, .5130), (-1.197, .5160))      # the edge between its face and its slanted top, at the sides


def rear_profile(o):
    """Behind a round edge with a slope above it. Around the corner it turns into a slanted face above a sharp edge, as wide as the arch that it goes over into."""
    u = smooth(.460, .720, o.x) if o.y < -1.50 else 1
    v = smooth(-1.505, -1.450, o.y)      # 0 as long as a lamp stands above it: there it ends a finger's breadth lower
    c, low_ = CREASE_B(o.y), .3350 - .0120 * smooth(.60, .74, o.x)
    mix = lambda a, b, t: a * (1 - t) + b * t
    edge = [(.5560, .1300, mix(.5530, c + .0420, v), .1300), (.5510, .0520, mix(.5528, c + .0400, v), .0620), (.5370, .0350, mix(.5526, c + .0360, v), .0390), (.5140, .0200, c + .0193, .0215), (.4980, .0075, c + .0040, .0045), (.4870, .0008, c + .0004, .0010), (.4750, 0, c - .0045, 0)]
    return [(mix(z, q, u), mix(d, e, u)) for z, d, q, e in edge] + [(.4300, .0010), (.3900, .0050), (.3720, .0110), (low_ + .010, .0280), (low_, .0400), (low_ + .004, .1400)]


def bumper(front, level=None):
    outer, inner, prof, end = (BEAM_F, CORE_F, front_profile, END_F) if front else (BEAM_B, CORE_B, rear_profile, END_B)
    a, b = [Vector(p) for p in outer], [Vector(p) for p in inner]
    if not level:
        a, b = smooth_line(a, 3), smooth_line(b, 3)
    else:
        keep = (0, 2, 4, 6, 8, 10) if level == "far" else (0, 3, 5, 10)
        a, b = [a[i] for i in keep], [b[i] for i in keep]
    pairs = list(zip(a, b))
    if front and not level:      # the edges of the field for the plate
        for x in (.2420, .2410):
            i = next(i for i, (p, _) in enumerate(pairs) if p.x < x)
            (p, q), (r, s) = pairs[i - 1], pairs[i]
            t = (p.x - x) / (p.x - r.x)
            pairs.insert(i, (p.lerp(r, t), q.lerp(s, t)))
    sign, start, most = (1, 1.300, 1.460) if front else (-1, 1.197, 1.440)
    half = []
    for p, q in pairs:
        row, line = [], prof(p)
        if level:
            pick = ((0, 3, 7, 9, 16, 19, 22, 23) if level == "far" else (0, 3, 9, 18, 23)) if front else ((0, 2, 4, 6, 9, 11, 12) if level == "far" else (0, 2, 5, 11, 12))
            line = [line[i] for i in pick]
        for z, d in line:
            r = p + (q - p) * d / .10
            y = abs(r.y)
            if y < most:
                e = end(z)
                y = e + (y - start) * (most - e) / (most - start)
            row.append(Vector((r.x, sign * y, z)))
        half.append(row)
    rows = half + [[Vector((-v.x, v.y, v.z)) for v in r] for r in half[-2::-1]]
    n, m = len(rows), len(rows[0])
    faces = [[i * m + k, i * m + (k + 1) % m, (i + 1) * m + (k + 1) % m, (i + 1) * m + k] for i in range(n - 1) for k in range(m)]
    o = solid(make("bumper", [v for r in rows for v in r], faces + [list(range(m)), list(range((n - 1) * m, n * m))], RESIN))
    if not level:
        finish(o, 34 if front else 52)
    return o


def flasher():
    """An amber glass let into the face of the bumper and its slanted upper edge."""
    face_y = Curve(*[(p[0], p[1]) for p in BEAM_F[:4:-1]])
    foot, bend_, head = ((.4590, .4450), (.5800, .4460)), ((.4500, .4880), (.5730, .4930)), ((.4650, .5060), (.5870, .5130))
    lines = ((foot, .0050), (bend_, .0060), (head, .0050))

    def at(line, t, d):
        x, z = Vector(line[0]).lerp(Vector(line[1]), t)
        return Vector((x, face_y(x) - .0005 - max(z - .4880, 0) * 1.10 + d, z))
    ts = np.linspace(0, 1, 7)
    glass = dimmed(ridge([[at(line, t, d) for t in ts] for line, d in lines], AMBER, (0, -1, 0), 80), [1.0] * 14 + [.78] * 7)      # held back any further, its face shows the grey street that it mirrors. The bend is soft
    # Its four edges, down into the bumper.
    sides_ = [[at(foot, t, .0050) for t in ts], [at(head, t, .0050) for t in ts], [at(line, 0, d) for line, d in lines], [at(line, 1, d) for line, d in lines]]
    back = Vector((0, .014, 0))
    edges = [dimmed(sheet([line, [p - back for p in line]], AMBER, look), .25 if look[2] < 0 else .55) for line, look in zip(sides_, ((0, 0, 1), (0, 0, -1), (1, 0, 0), (-1, 0, 0)))]
    ribs = [dimmed(ridge([[at(line, t + k * .010, d + .0007) for k in (-1, 1)] for line, d in lines], AMBER, (0, -1, 0), 80), [.84] * 4 + [.66] * 2) for t in np.linspace(.07, .93, 13)]
    return [glass] + edges + badges.marked(6)(lambda: ribs)()


def tilted_plate(centre, back, lean, size):
    """A French number plate, leaning with what it is screwed to."""
    *board, text = number_plate(Vector((0, 0, 0)), back, TRIM, PLATE, size, label=PLATE_TEXT)
    turn = Matrix.Translation(centre) @ Matrix.Rotation(lean, 4, "X")
    for o in board + [text]:
        o.data.transform(turn)
    return board + badges.marked(2)(lambda: [text])()


def bumpers(parts, skin):
    parts += [bumper(True), bumper(False)] + both(flasher())
    parts += tilted_plate(Vector((0, 1.6190, .4130)), False, -.115, (.4550, .0960))


# --- Letters ---------------------------------------------------------------------------------

# Capitals with thick and thin strokes and fine serifs, which no font of Blender has: (width, outlines, pen lines with their width at every point), 1 high.
SERIF = {
    "A": (.80, [], [([(.10, .02), (.37, 1)], .055), ([(.37, 1.02), (.66, .02)], .150), ([(.20, .33), (.56, .33)], .050), ([(0, .02), (.22, .02)], .040), ([(.50, .02), (.80, .02)], .040)]),
    "I": (.34, [], [([(.17, 0), (.17, 1)], .145), ([(.02, .98), (.32, .98)], .040), ([(.02, .02), (.32, .02)], .040)]),
    "J": (.44, [], [([(.28, 1), (.28, .26), (.25, .09), (.15, .02), (.05, .10)], [.145, .145, .110, .060, .110]), ([(.13, .98), (.43, .98)], .040)]),
    "N": (.84, [], [([(.14, 0), (.14, .97)], .055), ([(.13, .99), (.70, .02)], .150), ([(.70, 0), (.70, 1)], .055), ([(.01, .98), (.20, .98)], .040), ([(.02, .02), (.26, .02)], .040), ([(.58, .98), (.82, .98)], .040)]),
    "O": (.82, [[(.41 + .39 * math.cos(a), .50 + .52 * math.sin(a)) for a in np.linspace(0, math.tau, 20, endpoint=False)], [(.41 + .235 * math.cos(a), .50 + .465 * math.sin(a)) for a in np.linspace(0, math.tau, 20, endpoint=False)]], []),
    "R": (.80, [], [([(.17, 0), (.17, 1)], .145), ([(.17, .97), (.42, .96), (.56, .87), (.58, .74), (.53, .60), (.40, .52), (.17, .51)], [.050, .070, .130, .145, .130, .070, .050]), ([(.36, .52), (.66, .02)], .150), ([(.02, .98), (.20, .98)], .040), ([(.02, .02), (.32, .02)], .040), ([(.58, .02), (.79, .02)], .040)]),
    "U": (.80, [], [([(.17, 1), (.17, .32), (.24, .09), (.41, .02), (.57, .09), (.63, .30), (.63, 1)], [.145, .145, .110, .060, .060, .055, .055]), ([(.02, .98), (.32, .98)], .040), ([(.52, .98), (.74, .98)], .040)]),
    "1": (.42, [], [([(.22, 0), (.22, 1)], .135), ([(.05, .80), (.22, .98)], .055), ([(.06, .02), (.38, .02)], .040)]),
    "2": (.60, [], [([(.09, .74), (.13, .91), (.28, .98), (.43, .90), (.46, .73), (.36, .48), (.06, .05)], [.110, .080, .055, .120, .145, .110, .055]), ([(.05, .05), (.53, .05)], .100), ([(.53, .03), (.56, .26)], .040)]),
    " ": (.36, [], [])}


@badges.marked(2)
def serif(place, text, height, width, material, z):
    """Flat letters, as they are printed on the plates of the car."""
    long = sum(SERIF[c][0] for c in text) + .07 * (len(text) - 1)
    k, x, out = width / long, -long / 2, []

    def at(p):
        return ((x + p[0]) * k, (p[1] - .5) * height)
    for c in text:
        wide, loops, lines = SERIF[c]
        if loops:
            out.append(badges.plate(place, [[at(p) for p in loop] for loop in loops], material, z, z))
        for line, pen in lines:
            out.append(badges.stroke(place, [at(p) for p in line], [w * k for w in pen] if isinstance(pen, list) else pen * k, material, z, z))
        x += wide + .07
    return out


# --- Sides -----------------------------------------------------------------------------------

def least_light(p):
    """The hollows below the handles light themselves: the sky alone left them black. And points of the skin that lie hidden under an arch, a bumper, the sill or the lock drew dark blots around it: they get what their neighbours have."""
    if abs(p.x) > .66 and -.33 < p.y < -.21 and .752 < p.z < .800:
        return .50
    if abs(p.x) > .47 and PANEL_Z[0] - .004 < p.z < PANEL_Z[1] + .004 and HATCH_W(p.z) < abs(p.x) + p.y and p.y < PANEL_Y(p.z) + .004:      # under the panel in the rear pillar
        return .84
    if p.y < -1.43 and abs(p.x) > .580 and .7175 < p.z < .7480:      # above the tail lamps, beside the joint of the hatch
        return .80
    if p.y < -1.45 and abs(p.x) < .14 and .745 < p.z < .880:      # around the lock of the hatch
        return .99
    if abs(p.x) > .69 and abs(p.y) < .75 and .390 < p.z < .470:
        return .80
    if abs(p.x) > .60 and (p.y < -1.22 and .490 < p.z < .575 or p.y > 1.28 and .490 < p.z < .590):
        return .86 if p.y < 0 else .79
    if abs(p.x) > .655 and .54 < p.z < .74:
        for line in (OUTER_F, OUTER_B):
            q = min(line, key=lambda v: (v[0] - p.y) ** 2 + (v[1] - p.z) ** 2)
            if p.z > q[1] - .027 and math.hypot(q[0] - p.y, q[1] - p.z) < .070:
                return .80 if p.y > 0 else .86
    return 0


def evenly(path, ts):
    """Points of a line at shares of its length."""
    pts = [Vector(p) for p in path]
    along = [0.0]
    for a, b in zip(pts, pts[1:]):
        along.append(along[-1] + (b - a).length)
    return [Vector([float(np.interp(t * along[-1], along, [p[i] for p in pts])) for i in range(len(pts[0]))]) for t in ts]


# The black arches: their outer edges, from the sill over the wheel to the bumper. Each goes over into the bumper in a short ribbed piece.
OUTER_F = smooth_line([(.700, .290), (.705, .405), (.730, .465), (.770, .520), (.800, .550), (.850, .595), (.900, .630), (.960, .656), (1.020, .669), (1.070, .674), (1.120, .670), (1.180, .656), (1.240, .629), (1.290, .601), (1.318, .5840), (1.340, .5700)], 3)
INNER_F = [(.7665, .290)] + [p for p in ARCH_F if .767 < p[0] < 1.305 and p[1] > .295] + [(1.318, .5480)]
OUTER_B = smooth_line([(-.685, .290), (-.690, .400), (-.710, .435), (-.740, .490), (-.780, .535), (-.830, .578), (-.880, .610), (-.930, .628), (-.980, .637), (-1.030, .639), (-1.080, .634), (-1.140, .617), (-1.190, .591), (-1.226, .5650), (-1.238, .5500)], 3)
INNER_B = [(-.750, .290)] + [p for p in ARCH_B if -.751 > p[0] > -1.200 and p[1] > .295] + [(-1.214, .5190)]
FLARE_F = Curve((.700, .7250), (1.020, .7290), (1.240, .7355), (1.300, .7390), (1.340, .7395))
FLARE_B = Curve((.680, .7340), (1.020, .7360), (1.180, .7400), (1.250, .7412))


def flare(skin, outer, inner, out):
    """A broad plastic arch: a small step up from the paint, then one face that slopes out to the edge of the well (seen from ahead and from behind, where its end goes over into the slanted top of the bumper)."""
    ts = [*np.linspace(0, .935, 25), .944, .953, .962, .971, .980, .989, 1]
    ribs = {.944: 1, .962: 1, .980: 1, .953: -1, .971: -1, .989: -1}
    rows = []
    for t, a, b in zip(ts, evenly(outer, ts), evenly(inner, ts)):
        hit = SIDE_R.shoot(skin, a)
        x0, x1 = hit[0].x, out(abs(a.x))
        rib, d = .0014 * ribs.get(t, 0), x1 - x0
        rows.append([Vector((x, *a.lerp(b, k))) for k, x in ((-.03, x0 - .0050), (0, x0 + .0020), (.05, x0 + .17 * d + rib), (.30, x0 + .44 * d + rib), (.60, x0 + .74 * d + rib), (.88, x1 - .0010 + rib), (.96, x1 - .0015 + rib), (1, x1 - .0060), (1.015, x1 - .0600))])
    for i, k in ((0, 0), (-1, len(rows))):
        rows.insert(k, [Vector((min(p.x, rows[i][0].x) - .004, p.y, p.z)) for p in rows[i]])
    return ridge(rows, RESIN, (-1, 0, 0), 34)


def sill(skin):
    """The black cladding between the arches, with three grooves along it. The piece on the door stands a little further out."""
    line = [(.4100, -.0050), (.4092, .0040), (.4050, .0092), (.3980, .0110), (.3830, .0112), (.3805, .0070), (.3760, .0070), (.3735, .0114), (.3620, .0116), (.3595, .0074), (.3550, .0074), (.3525, .0114), (.3380, .0110), (.3355, .0068), (.3310, .0068), (.3285, .0104), (.3020, .0060), (.2880, -.0030), (.2840, -.0300)]
    rows = []
    for y, more in ((.745, 0), (.6245, 0), (.6235, .0080), (.45, .0080), (.20, .0080), (-.10, .0080), (-.3805, .0080), (-.3815, 0), (-.55, 0), (-.735, 0)):
        rows.append([Vector((side(y, .400) + d + (more if 0 < i < 18 else 0), y, z)) for i, (z, d) in enumerate(line)])
    return ridge(rows, RESIN, (-1, 0, .2), 30)


RAIL = [(.6130, .8560), (.5450, .9485), (.4800, 1.0390), (.4470, 1.0880), (.3900, 1.1605), (.3500, 1.2080), (.3250, 1.2430), (.3020, 1.2690), (.2720, 1.2860), (.2350, 1.2935), (.1500, 1.2970), (0, 1.3005), (-.200, 1.3020), (-.400, 1.3015), (-.600, 1.2975), (-.800, 1.2920), (-1.000, 1.2845), (-1.0550, 1.2815)]


def gutter(skin):
    """The dark bead from the foot of the pillar up and over the windows, around the corner and across above the hatch."""
    line = []
    for p in smooth_line([Vector(p) for p in RAIL], 2):
        hit = SIDE_R.shoot(skin, (p.x, p.y - .007 * smooth(1.24, 1.28, p.y)))
        k = smooth(-.60, -.90, p.x)      # towards the rear corner it goes straight on, as measured from above
        line.append((Vector((hit[0].x * (1 - k) + (.5230 + (p.x + .80) * .0330) * k, p.x, p.y)), Vector((1, 0, 0))))
    line += [(Vector((.5140, -1.0760, 1.2812)), Vector((.95, -.30, 0))), (Vector((.5105, -1.0890, 1.2810)), Vector((.72, -.70, 0))), (Vector((.5015, -1.0955, 1.2810)), Vector((.35, -.94, 0)))]
    line += [(Vector((x, -1.0945 - .0035 * min(x / .25, 1) * (1 if x < .45 else .5), 1.2810)), Vector((0, -1, 0))) for x in (.485, .40, .25, .12, 0)]
    rows = []
    for i, (p, out) in enumerate(line):
        t = (line[min(i + 1, len(line) - 1)][0] - line[max(i - 1, 0)][0]).normalized()
        out = (out - t * out.dot(t)).normalized()
        up_ = t.cross(out)
        rows.append([p + up_ * u + out * v for u, v in ((.0062, -.0080), (.0056, .0050), (.0030, .0082), (-.0026, .0082), (-.0052, .0050), (-.0060, -.0060))])
    return ridge(rows, TRIM, (-1, .6, -.2), 50)


REAR_JOINT = [(-.2900, 1.2960), (-.3130, 1.2900), (-.3320, 1.2760), (-.3470, 1.2500), (-.3550, 1.1500), (-.3520, .9500), (-.3500, .8700), (-.3620, .8350), (-.3810, .7900), (-.3850, .7450), (-.3840, .6000), (-.3830, .4500), (-.3810, .4080)]
FRONT_JOINT = [(.6040, .8560), (.6110, .8220), (.6190, .7780), (.6235, .7450), (.6220, .6900), (.6180, .5500), (.6155, .4510), (.6145, .4080)]
# The rear pillar, from three photos, on a board that stands at 45 degrees and sees both the side and the tail: x + y at a height. The joint of the hatch, the crease
# ahead of the slots, and (in side view) the front edge of the painted panel, which begins at the joint of the hatch and ends there.
TURNED = Frame((1.2, -1.2, 0), (1, 1, 0), (-1, 1, 0))
HATCH_W = Curve((.8745, -.8034), (.897, -.7930), (.940, -.7714), (.980, -.7497), (1.020, -.7269), (1.060, -.7036), (1.100, -.6802), (1.140, -.6573), (1.180, -.6354), (1.220, -.6150), (1.256, -.5985))
CREASE_W = Curve((.860, -.7784), (.897, -.7564), (.940, -.7313), (.980, -.7084), (1.020, -.6861), (1.060, -.6641), (1.100, -.6427), (1.140, -.6217), (1.180, -.6012), (1.220, -.5812), (1.250, -.5664))
PANEL_Y = Curve((.8960, -1.2380), (.8985, -1.2285), (.9030, -1.2215), (.9100, -1.2130), (.940, -1.1900), (.980, -1.1622), (1.020, -1.1348), (1.060, -1.1077), (1.100, -1.0810), (1.140, -1.0547), (1.180, -1.0287), (1.2150, -1.0050), (1.2310, -.9960), (1.2355, -.9970), (1.2375, -1.0040))
PANEL_Z = (.8965, 1.2370)
PANEL_ROWS = [PANEL_Z[0] + d for d in (0, .002, .006, .013)] + np.linspace(PANEL_Z[0] + .045, PANEL_Z[1] - .045, 8).tolist() + [PANEL_Z[1] - d for d in (.022, .006, .002, 0)]
SLOTS = [((-.7490, .9290), (-.7040, 1.0065)), ((-.6950, 1.0230), (-.6515, 1.1030)), ((-.6455, 1.1210), (-.6050, 1.2010))]      # (x + y, height) of both ends: the cabin breathes through them
CUP = [(-.3150, .7990), (-.2320, .7990), (-.2320, .7740), (-.2400, .7630), (-.2580, .7607), (-.2900, .7612), (-.3080, .7680), (-.3150, .7800)]      # the hollow below the handle


def hollows(skin):
    """What is pressed into the sides: the room for the fingers below the handle."""
    return both([pocket(skin, SIDE_R, rounded(CUP, .007, 3), .0090, PAINT, .03, draft=.0008, lift=.003)])


def vent(skin):
    """The panel in the rear pillar is a piece of its own, which stands a little proud: a narrow strip that faces the rear and holds the three slots, a crease, and a broad face.
    Both are sheets of their own, so that the crease stays sharp."""
    def shot(frame, p, high):
        at_, nor, _ = frame.shoot(skin, p)
        return at_ + nor * high
    (z0, z1), last = PANEL_Z, len(PANEL_ROWS) - 1
    strip_, face_ = [], []
    for i, z in enumerate(PANEL_ROWS):
        edge = i in (0, last)      # the upper and the lower edge turn down to the body
        rear_, crease = (shot(TURNED, (w * .7071, z), -.0010 if edge else h) for w, h in ((HATCH_W(z) + .0045, .0004), (CREASE_W(z), .0045)))
        strip_.append([rear_, crease])
        y0, y1 = crease.y, PANEL_Y(z)
        face_.append([crease] + [shot(SIDE_R, (y0 + (y1 - y0) * t - back, z), -.0010 if edge else h) for t, back, h in ((.25, 0, .0040), (.5, 0, .0033), (.75, 0, .0026), (1, .0015, .0020), (1, 0, -.0010))])
    out = [ridge(strip_, PAINT, (-1, 1, 0), 60), ridge(face_, PAINT, (-1, 0, 0), 60)]
    # The slots lie on the strip, which is flat from side to side.
    zs, pairs = PANEL_ROWS[1:-1], strip_[1:-1]

    def on_strip(p):
        k = next((k for k in range(1, len(zs) - 1) if zs[k] > p.y), len(zs) - 1)
        t = (p.y - zs[k - 1]) / (zs[k] - zs[k - 1])
        a, b = (pairs[k - 1][i].lerp(pairs[k][i], t) for i in (0, 1))
        nor = (b - a).cross(pairs[k][0] - pairs[k - 1][0]).normalized()
        w0, w1 = ((q.x + q.y) * .7071 for q in (a, b))
        return a.lerp(b, (p.x - w0) / (w1 - w0)) + (nor if nor.x > 0 else -nor) * .0011
    for a, b in SLOTS:
        a, b = Vector((a[0] * .7071, a[1])), Vector((b[0] * .7071, b[1]))
        way = (b - a).normalized()
        w = Vector((-way.y, way.x)) * .0036
        rows = [(a, .55), (a + way * .0016, 1), (a.lerp(b, .25), 1), (a.lerp(b, .5), 1), (a.lerp(b, .75), 1), (b - way * .0016, 1), (b, .55)]
        out.append(dimmed(sheet([[on_strip(q + w * k), on_strip(q - w * k)] for q, k in rows], TIRE, (-1, 1, 0)), .22))
    badges.marked(1)(lambda: out)()      # all of it: simplified with the body, the strip would come up through the slots from 16 m on
    # A fine joint runs around the other three sides of it.
    ends = []
    for z, d in ((z0, -.0012), (z1, .0012)):
        ends.append(Vector((shot(TURNED, (CREASE_W(z) * .7071, z), 0).y, z + d)))
        out.append(joint(skin, [Vector((HATCH_W(z) * .7071 + .003, z + d)), Vector((CREASE_W(z) * .7071, z + d))], .0026, TURNED, n=0, offset=.0012))
    line = [ends[0]] + [Vector((PANEL_Y(z) + .0010, min(max(z, z0 - .0012), z1 + .0012))) for z in [z0 - .0012] + PANEL_ROWS[1:-1] + [z1 + .0012]] + [ends[1]]
    out.append(joint(skin, line, .0024, n=0, offset=.0012))
    return out


def slab_on(skin, frame, y0, y1, z0, z1, high, material, slant=.0015, bevel=.0012):
    """A small flat block on the flank, such as the lamp on the wing."""
    at = on(skin, frame)
    return block([at(y, z, -.004) for y, z in ((y0, z0), (y1, z0), (y1, z1), (y0, z1))], [at(y, z, high) for y, z in ((y0 + slant, z0 + slant), (y1 - slant, z0 + slant), (y1 - slant, z1 - slant), (y0 + slant, z1 - slant))], material, bevel)


def handle(skin):
    """A black housing like a cut stone, with a bright plate to pull in its face and the lock at its front end."""
    at = on(skin, SIDE_R)
    x1 = max(at(y, z, 0).x for y in (-.355, -.193) for z in (.789, .835)) + .0240
    base = [at(y, z, -.005) for y, z in ((-.3550, .7890), (-.1930, .7890), (-.1930, .8350), (-.3550, .8350))]
    face_ = [Vector((x1, y, z)) for y, z in ((-.3230, .7905), (-.2100, .7905), (-.2100, .8150), (-.3150, .8150))]
    out = [block(base, face_, TRIM, .0022, 2), box((x1 + .0006, -.2790, .8022), (.0040, .0720, .0175), RIM, .0015, 1)]
    spot_ = Vector((x1 - .0030, -.2190, .8030))
    return out + [turned([(0, .0105), (.0050, .0100), (.0058, .0075)], 16, TIRE, spot_, (1, 0, 0)), turned([(.0052, .0078), (.0066, .0066), (.0068, 0)], 14, RIM, spot_, (1, 0, 0))]


def windows(skin):
    """What belongs to the side windows: the pale bar of the front one, and the hinges and the catch of the rear one, which opens at its rear edge."""
    at = on(skin, SIDE_R)

    def bar(y0, y1, z0, z1, low_, high, material):
        zs = np.linspace(z0, z1, 5)
        return ridge([[at(y0, z, low_), at(y0, z, high), at(y1, z, high), at(y1, z, low_)] for z in zs], material, (-1, 0, 0), 30)
    out = [bar(.2150, .2270, .8950, 1.2480, -.012, .0010, RIM), bar(.2080, .2155, .8950, 1.2480, -.012, -.0030, TIRE), bar(.2265, .2340, .8950, 1.2480, -.012, -.0030, TIRE)]
    # A low black moulding closes the front corner of the quarter light.
    wedge = [(.3860, .8990), (.3880, .9095), (.4650, .9290), (.4785, .9300), (.5000, .8990)]
    out.append(make("wedge", [at(y, z, -.0015) for y, z in wedge], [[4, 3, 2, 1, 0]], TIRE))
    for z in (1.2000, .9500):
        out.append(slab_on(skin, SIDE_R, -.4380, -.4020, z - .0160, z + .0160, .0060, TRIM, .003, .002))
    p, nor, _ = SIDE_R.shoot(skin, (-1.0950, 1.0200))
    return out + [turned([(-.010, .0150), (.0000, .0145), (.0020, .0110), (.0022, 0)], 16, TRIM, p, nor)]


def sides(skin):
    out = [flare(skin, OUTER_F, INNER_F, FLARE_F), flare(skin, OUTER_B, INNER_B, FLARE_B), sill(skin), gutter(skin)] + handle(skin) + windows(skin)
    out += [joint(skin, REAR_JOINT), joint(skin, FRONT_JOINT)]
    out += vent(skin)
    # The lamp on the wing.
    out += [slab_on(skin, SIDE_R, .6840, .7860, .6870, .7140, .0020, TIRE), dimmed(slab_on(skin, SIDE_R, .6860, .7840, .6890, .7120, .0095, AMBER, .0025, .002), .85)]
    return out


def flank_things(skin):
    """What is different on the two sides: the plates on the wings read from left to right on both, the filler flap is on the right, the mirror on the left."""
    out = []
    for frame in (SIDE_R, SIDE_L):
        place = badges.spot(skin, frame, (1.3730, .6630))
        out.append(badges.marked(1)(badges.plate)(place, [(-.0430, -.0135), (.0430, -.0135), (.0430, .0135), (-.0430, .0135)], TRIM, -.002, .0044))
        out += serif(place.moved(0, -.0015), "JUNIOR", .0112, .0435, PLATE, .0048)
        out += badges.marked(2)(lambda: [badges.stroke(place, [(-.0400, .0085), (.0400, .0085)], .0008, STEEL, .0048, .0048)])()
    flap_ = rounded([(-.7250, .5780, .025), (-.5750, .5780, .025), (-.5750, .7000, .025), (-.7250, .7000, .025)], .025, 4)
    out.append(joint(skin, flap_, .0038, n=0, closed=True, offset=.0016))
    # Where a finger gets behind it: a wider gap, and a shallow dent before it.
    out.append(patch("notch", skin, SIDE_R, [(-.7265, .6300), (-.7215, .6350), (-.7200, .6400), (-.7215, .6450), (-.7265, .6500), (-.7280, .6400)], TIRE, .0018, .02))
    out.append(dimmed(patch("dent", skin, SIDE_R, [(-.7410, .6400), (-.7360, .6340), (-.7260, .6300), (-.7260, .6500), (-.7360, .6460)], PAINT, .0006, .02), .62))
    return out + mirror(skin)


def mirror(skin):
    """One black mirror, on the driver's door. Its shell is wide at the top and narrow below, runs forward to a rounded nose, and stands on a neck that grows out of a plate at the front edge of the door, under the window."""
    def loft(rings):
        n = len(rings[0])
        faces = [[i * n + k, i * n + (k + 1) % n, (i + 1) * n + (k + 1) % n, (i + 1) * n + k] for i in range(len(rings) - 1) for k in range(n)]
        o = solid(make("loft", [v for r in rings for v in r], faces + [list(range(n)), list(range((len(rings) - 1) * n, len(rings) * n))], TRIM))
        finish(o, 42)
        return o

    def frame(y, x0, x1, z0, z1, cut_, r):
        """A section of the shell, seen from ahead: x0 at its foot and x1 at its outer edge, whose lower part runs inwards by cut_."""
        pts = rounded([(-x0, z1), (-x1, z1 - .004), (-x1 + .003, z0 + .052), (-x1 + cut_, z0 + .004), (-x0 - .020, z0), (-x0, z0 + .030)], r, 2)
        return [Vector((p[0], y + .10 * (abs(p[0]) - .76), p[1])) for p in pts]
    shell = loft([frame(.4460, .6520, .7990, .8850, .9920, .034, .014), frame(.4520, .6490, .8020, .8820, .9950, .034, .016), frame(.4920, .6500, .7970, .8830, .9930, .036, .020), frame(.5240, .6540, .7800, .8880, .9840, .034, .022), frame(.5430, .6620, .7560, .8970, .9660, .024, .018)])
    face_ = [v + Vector((0, -.0015, 0)) for v in frame(.4460, .6590, .7920, .8920, .9850, .032, .012)]
    glass = make("glass", face_, [list(range(len(face_)))], REFLECTOR)
    if glass.data.polygons[0].normal.y > 0:
        glass.data.flip_normals()

    # The neck: ovals from the plate on the door up into the shell.
    def oval(y, z, a, b, lean):
        return [Vector((y + a * math.cos(w) + lean * b * math.sin(w), z + b * math.sin(w))) for w in np.linspace(0, math.tau, 14, False)]
    edge = [SIDE_L.shoot(skin, p) for p in oval(.5520, .8530, .0430, .0320, -.15)]
    neck = [[p - n * .004 for p, n, _ in edge], [p + n * .009 for p, n, _ in edge]]
    neck += [[Vector((x, p.x, p.y)) for p in oval(*o)] for x, o in ((-.6800, (.5440, .8680, .0370, .0300, -.15)), (-.6960, (.5260, .8900, .0330, .0290, -.10)), (-.7100, (.5060, .9180, .0290, .0270, 0)))]
    return [shell, glass, loft(neck)]


# --- Bonnet and roof -------------------------------------------------------------------------

def lid(skin):
    """The bonnet with its joints and the black vent, the wipers and their two jets, the aerial."""
    edge = [Vector((JOINT_X(y) - .0035, y - nosing(y) * BOW_F(JOINT_X(y)))) for y in (1.5850, 1.56, 1.52, 1.46, 1.38, 1.30, 1.20, 1.10, 1.00, .90, .80, .73)]
    back = [Vector(SCREEN.between(1, x)[:2]) for x in (.5180, .5000, .46, .40, .32, .22, .11, 0)]
    half = smooth_line(edge + back, 3)
    out = [joint(skin, half + [Vector((-p.x, p.y)) for p in half[-2::-1]], .0050, FROM_TOP, 0)]
    # The vent: ribs along the car over a dark hole, and a plain strip on the right.
    at = on(skin, FROM_TOP)
    out.append(patch("vent", skin, FROM_TOP, [(-.1000, .9120), (.1370, .9120), (.1370, 1.0620), (-.1000, 1.0620)], TIRE, .0010, .05))
    bars_ = []
    for x, w in [(x, .0027) for x in np.linspace(-.0955, .1020, 16)] + [(.1235, .0130)]:
        bars_.append(ridge([[at(x + u * w, y, h * k) for u, h in ((-1, 0), (-.75, .0075), (.75, .0075), (1, 0))] for y, k in ((.9125, .1), (.9160, 1), (1.0560, 1), (1.0615, .1))], SATIN, (0, 0, -1), 30))
    out += badges.marked(1)(lambda: bars_)()
    for how in (((.0690, .7880), .3270, (.5310, .9470), (.2100, .9790)), ((-.3700, .7360), -.1170, (.1140, .9850), (-.2200, .9840))):
        out += swab(skin, skin, *how)
    for x, y in ((.1860, .7840), (-.2300, .7720)):
        p, _, _ = FROM_TOP.shoot(skin, (x, y))
        out.append(turned([(-.004, .0080), (.0060, .0075), (.0110, .0050), (.0120, 0)], 10, TIRE, p, (0, 0, 1)))
    p, _, _ = FROM_TOP.shoot(skin, (0, .2230))
    lean = Vector((0, -.74, .672))
    return out + [turned([(-.004, .0120), (.0030, .0115), (.0100, .0075), (.0160, .0045), (.0170, 0)], 12, TRIM, p, (0, -.25, 1)), tube([p + lean * .010, p + lean * .46], .0016, STEEL, 4)]


# --- Tail ------------------------------------------------------------------------------------

LAMP_X0, LAMP_X1 = .3780, .6050      # the lamp begins beside the block and turns amber
LAMP_Z = (.5710, .7035)
LAMP_Y = Curve((.33, -1.5900), (.37, -1.5880), (.45, -1.5830), (.5385, -1.5730), (.57, -1.5670), (.61, -1.5570), (.63, -1.5500))      # the face of its glass at the upper edge: three photos agree on it to 3 mm


def lamp_y(x, z):
    """The glass stands more upright than the body around it."""
    return LAMP_Y(x) + .0085 * (LAMP_Z[1] - z) / (LAMP_Z[1] - LAMP_Z[0])


def lamp_end(z):
    """Where the amber ends around the corner of the car: further forward at its foot."""
    return -1.4700 + .0140 * (LAMP_Z[1] - z) / (LAMP_Z[1] - LAMP_Z[0])


class Corner:
    """The tail from the lamps' inner edge around the corner of the car, as the skin has it. t: 0 at the inner edge, 1 where the red goes over into amber, 2 at the outer edge; z: the height; d: how far it stands out."""
    ZS = (.540, .565, .600, .640, .680, .712, .726)

    def __init__(self, skin):
        self.rows = []
        for z in self.ZS:
            line = [skin.hit(Vector((.400, -1.250, z)), Vector((math.cos(a), math.sin(a), 0))) for a in np.radians(np.linspace(-100, -12, 60))]
            ps = [Vector((h[0].x, h[0].y)) for h in line]
            along = [0.0]
            for a, b in zip(ps, ps[1:]):
                along.append(along[-1] + (b - a).length)
            marks = [float(np.interp(x, [p.x for p in ps[:45]], along[:45])) for x in (LAMP_X0, LAMP_X1)] + [float(np.interp(lamp_end(z), [p.y for p in ps], along))]
            self.rows.append((ps, along, marks))

    def flat(self, k, t):
        ps, along, marks = self.rows[k]
        i = 0 if t < 1 else 1
        s = marks[i] + (marks[i + 1] - marks[i]) * (t - i)
        p, q, r = (Vector((float(np.interp(s + e, along, [v.x for v in ps])), float(np.interp(s + e, along, [v.y for v in ps])))) for e in (-.006, 0, .006))
        w = (r - p).normalized()
        return q, Vector((w.y, -w.x))

    def __call__(self, t, z, d=0.0):
        k = min(max(sum(z > v for v in self.ZS) - 1, 0), len(self.ZS) - 2)
        u = (z - self.ZS[k]) / (self.ZS[k + 1] - self.ZS[k])
        (p, n), (q, m) = self.flat(k, t), self.flat(k + 1, t)
        r = p.lerp(q, u)
        if t <= 1:
            r.y = lamp_y(r.x, z) + .0103
        else:      # around the corner it goes over into the body
            s = self.flat(k, 1)[0].lerp(self.flat(k + 1, 1)[0], u)
            r.y += (lamp_y(s.x, z) + .0103 - s.y) * (1 - smooth(1, 1.9, t))
        r += n.lerp(m, u).normalized() * d
        return Vector((r.x, r.y, z))


FOLD_Z, GAP_Z, SHELF_Z = .7450, .7235, .7165


def lip_line(skin):
    """The sharp edge along the lower end of the hatch and around the corners of the car, seen from above: places on the right with the way out of the body there."""
    ps = [FROM_BACK.shoot(skin, (x, FOLD_Z))[0] for x in (0, .08, .16, .24, .31, .37)]
    ps += [skin.hit(Vector((.400, -1.250, FOLD_Z)), Vector((math.cos(a), math.sin(a), 0)))[0] for a in np.radians(np.linspace(-90, -36, 28))]
    ps = [p.xy for p in ps]
    for _ in range(4):      # without the small waves that the skin has at the corner of the hatch
        ps = ps[:1] + [(a + b * 2 + c) / 4 for a, b, c in zip(ps, ps[1:], ps[2:])] + ps[-1:]
    ways = [(ps[min(i + 1, len(ps) - 1)] - ps[max(i - 1, 0)]).normalized() for i in range(len(ps))]
    return [(p, Vector((t.y, -t.x))) for p, t in zip(ps, ways)]


def tail_lip(skin):
    """Below that edge the metal of the hatch goes straight down for 2 cm, and then there is the gap, and a painted ledge in front of it, which the lamps stand on.
    Around the corner the same edge runs on over the lamp and comes to nothing behind it."""
    line = lip_line(skin)
    along_ = [0.0]
    for (p, _), (q, _) in zip(line, line[1:]):
        along_.append(along_[-1] + (q - p).length)
    start = min(range(len(line)), key=lambda i: abs(line[i][0].x - .5860))
    zs = (SHELF_Z, .7200, .7235, .7270, .7310, .7360, .7410, .7450, .7700)

    def wall(i):
        """How far out the cut stands at each height: upright below the hatch. Beyond its joint it leans out like the flank below the ledge, and at its end it goes over into the skin."""
        p, n = line[i]
        lean, w = .0220 * smooth(along_[start] - .010, along_[start] + .090, along_[i]), smooth(along_[-1] - .045, along_[-1] - .006, along_[i])
        row = []
        for z in zs:
            h = skin.hit(Vector((*(p + n * .3), z)), Vector((-n.x, -n.y, 0)))
            row.append((-.0006 + max(FOLD_Z - z, 0) * lean * 10) * (1 - w) + w * (max((h[0].xy - p).dot(n), 0) + .0016))
        return row

    def along(line, shape, outer, heights, material):
        rows = [[Vector((*(p + n * outer), z)) for z in (heights[0], heights[-1])] + [Vector((*(p + n * d), z)) for d, z in zip(d_[::-1], heights[::-1])] for (p, n), d_ in zip(line, shape)]
        rows = [[Vector((-v.x, v.y, v.z)) for v in r] for r in rows[:0:-1]] + rows
        n, m = len(rows), len(rows[0])
        faces = [[i * m + k, i * m + (k + 1) % m, (i + 1) * m + (k + 1) % m, (i + 1) * m + k] for i in range(n - 1) for k in range(m)]
        return solid(make("lip", [v for r in rows for v in r], faces + [list(range(m)), list(range((n - 1) * m, n * m))], material))
    gap = [(p, n) for p, n in line if p.x < .572]
    return [along(line, [wall(i) for i in range(len(line))], .055, zs, PAINT), along(gap, [(-.0100, -.0100)] * len(gap), .0100, (.7085, GAP_Z), TIRE)]


def tail_recess(skin):
    """The dark hollow for the plate, and a shallower one behind each lamp."""
    line = mirror_x([(0, .7040), (.3640, .7040), (.3660, .7035), (.6500, .7010), (.6500, .5640), (0, .5480)])
    return pocket(skin, FROM_BACK, line, lambda p: .028 if abs(p[0]) < .365 else .014, TIRE, .05)


def rear_lamp(skin):
    """Red with a pale field for reversing in it, and amber around the corner of the car, in a black frame."""
    way = Corner(skin)
    z0, z1 = LAMP_Z
    look = (-.5, 1, 0)
    ts = [-.045, 0, .25, .5, .75, 1, 1.2, 1.4, 1.55, 1.7, 1.85, 2, 2.16]
    out_ = lambda t: .0035 * smooth(1.6, 2.1, t)      # the body bulges there between two points of the frame
    over = lambda t: .0030 * math.exp(-((t - 1.05) / .25) ** 2)      # and here the painted ledge reaches over its upper edge
    frame = ridge([[way(t, z0 - .0130, -.006), way(t, z0 - .0120, .0035 + out_(t)), way(t, z0 - .0020, .0045 + out_(t)), *(way(t, z0 + (z1 - z0) * k, .0045 + out_(t)) for k in (.33, .67)), way(t, z1 + .0010, .0075 + out_(t) + over(t)), way(t, z1 + .0080, .0066 + out_(t) + over(t)), way(t, z1 + .0090, -.012)] for t in ts], TRIM, look, 30)
    end = ridge([[way(2.16, z, .0080 if .3 < k < .7 else .0070) for z, k in ((z0 - .0120, 0), (z0 - .0020, .5), (z1 + .0010, .5), (z1 + .0080, 0))], [way(2.19, z, -.006) for z in (z0 - .0120, z0 - .0020, z1 + .0010, z1 + .0080)]], TRIM, (-1, 0, 0), 30)
    out = [frame, end]
    high = lambda t: z1

    def cell(a, b, za, zb, material, light_, ribs=0):
        n = max(2, round((b - a) * 6))
        zs = lambda t: np.linspace(za, zb if zb else high(t), 5)
        plain = dimmed(sheet([[way(t, z, .0105) for z in zs(t)] for t in np.linspace(a, b, n + 1)], material, look), light_)
        finish(plain, 25)
        fine = []
        if ribs:
            # Deep flutes tear the mirrored houses into blocks: these are drawn by the light from column to column.
            fine = [dimmed(sheet([[way(t, z, .0111) for z in zs(t)] for t in np.linspace(a + .012, b - .012, ribs * 2 + 1)], material, look), [light_ * (1.12 if k % 2 else .80) for k in range(ribs * 2 + 1) for _ in range(5)])]
            finish(fine[0], 40)
        if material == AMBER:      # around the corner of the car: thinned out like the other lamps, it let the frame behind it through from 16 m on
            badges.marked(1)(lambda: [plain])()
        return [plain] + badges.marked(6)(lambda: fine)()
    a, b = .3000, .6900
    out += cell(0, a, z0, None, TAIL, .66) + cell(a, b, .6360, None, TAIL, .80) + cell(a, b, z0, .6350, PRESSED, .95, 9) + cell(b, 1, z0, None, TAIL, .62) + cell(1.01, 2, z0, None, AMBER, .64, 14)
    out.append(sheet([[way(t, z, .0085) for z in (z0 + .004, .6340)] for t in (a, b)], REFLECTOR, look))
    # The rim of the glass.
    edge = [(t, z0) for t in np.linspace(0, 2, 11)] + [(2, z) for z in (.61, .66)] + [(t, high(t)) for t in np.linspace(2, 0, 11)] + [(0, z) for z in (.66, .61)]
    rows = [[way(t, z, .0040), way(t, z, .0105)] for t, z in edge]
    rim_ = make("rim", [p for r in rows for p in r], [[2 * i, 2 * i + 1, 2 * j + 1, 2 * j] for i, j in ((i, (i + 1) % len(rows)) for i in range(len(rows)))], RED)
    mid = sum((r[0] for r in rows), Vector()) / len(rows)
    if sum((p.center - mid).dot(p.normal) * p.area for p in rim_.data.polygons) < 0:
        rim_.data.flip_normals()
    rim_.data.materials.append(mat(AMBER))
    for p in rim_.data.polygons:
        if p.center.x > LAMP_X1 + .002:
            p.material_index = 1
    return out + [dimmed(rim_, .5)]


HATCH = [(.5620, .8745), (.5725, .8540), (.5790, .8000), (.5800, .7530), (.5760, .7450)]      # the lower end of its joint, from behind: above that see HATCH_W


def filler(seal):
    """The bright strip that is pressed into the middle of the rubber around the rear window. The rubber has three points in every row: both edges and the crown between them."""
    points = [v.co.copy() for v in seal.data.vertices]
    rows = []
    for i in range(0, len(points), 3):
        a, p, b = points[i:i + 3]
        nor = (a - b).cross(points[(i + 4) % len(points)] - p).normalized()
        nor = nor if nor.y < 0 else -nor
        rows.append([p + (q - p).normalized() * d + nor * h for q, d, h in ((a, .0027, -.0006), (a, .0016, .0012), (b, .0016, .0012), (b, .0027, -.0006))])
    return ridge(rows + rows[:1], TRIM, (0, 1, 0), 60)


def rear(parts, skin):
    upper = [Vector((HATCH_W(z) * .7071, z)) for z in np.linspace(1.258, .885, 20)]
    lower = [Vector(((p.x + p.y) * .7071, p.z)) for p in (FROM_BACK.shoot(skin, q)[0] for q in smooth_line([Vector(q) for q in HATCH], 4))]
    # Over the lower edge it runs on down to the gap.
    p, n = min(lip_line(skin), key=lambda q: abs(q[0].x - .5760))
    w = Vector((-n.y, n.x))
    down = badges.marked(1)(sheet)([[Vector((*(p + n * d + w * k * .0024), z)) for k in (-1, 1)] for z, d in ((FOLD_Z + .0008, .0004), (FOLD_Z - .0020, .0012), (GAP_Z, .0012))], TIRE, (0, 1, 0))
    parts += both(rear_lamp(skin) + [joint(skin, upper + lower, .0048, TURNED, n=0), down])
    # Two black blocks stand beside the plate and hold the lamps for it.
    parts += both([block([(.2950, -1.5550, .5560), (.3640, -1.5550, .5560), (.3640, -1.5550, .7070), (.2950, -1.5550, .7070)], [(.2990, -1.6110, .5700), (.3560, -1.6110, .5700), (.3560, -1.6110, .6860), (.2990, -1.6110, .6860)], TRIM, .0040, 2), dimmed(box((.2975, -1.5900, .6250), (.0050, .0120, .0340), LAMP), .40)])
    parts += tilted_plate(Vector((0, -1.5660, .6215)), True, .110, (.4550, .0960))
    at = on(skin, FROM_BACK)
    # The ribbed metal grip, which hangs out from under the lower edge of the hatch.
    ys = [(-1.5700, .7462), (-1.5865, .7435)] + [(-1.5885 - .0110 * t + .0007 * (i % 2), .7412 - .0215 * t) for i, t in enumerate(np.linspace(0, 1, 9))] + [(-1.5985, .7175), (-1.5700, .7200)]
    grip = [[Vector((x, y, z)) for y, z in ys] for x in (-.1100, .0300)]
    parts += [ridge(grip, PLASTIC, (0, 1, 0), 20), make("end", grip[0][:2] + grip[0][-3:], [[0, 1, 2, 3, 4]], PLASTIC), make("end", grip[1][:2] + grip[1][-3:], [[4, 3, 2, 1, 0]], PLASTIC)]
    p, nor, _ = FROM_BACK.shoot(skin, (0, .8000))
    parts += badges.marked(1)(lambda: [turned([(-.004, .0150), (.0030, .0145), (.0050, .0115), (.0140, .0105), (.0160, .0085)], 18, TRIM, p, nor), turned([(.0150, .0088), (.0168, .0070), (.0160, 0)], 14, RIM, p, nor)])()
    p, nor, _ = FROM_BACK.shoot(skin, (-.1640, .8590))
    parts.append(turned([(-.002, .0095), (.0030, .0085), (.0040, .0050), (.0036, 0)], 14, STEEL, p, nor))
    # The name.
    place = badges.spot(skin, FROM_BACK, (.4165, .7720))
    line = [(-.0745, -.0145), (.0745, -.0145), (.0745, .0145), (-.0745, .0145)]
    parts += badges.marked(1)(lambda: [badges.plate(place, line, TRIM, -.003, .0034), badges.stroke(place, [(x * .975, y * .87) for x, y in line], .0016, RIM, .0034, .0042, True)])()
    parts += autobianchi(place.moved(-.0585, 0, .0034), .0100, .0110, .0010, None, PLATE, PLATE) + serif(place.moved(.0135, 0), "A112 JUNIOR", .0125, .1040, PLATE, .0040)


# --- Below and inside ------------------------------------------------------------------------

def below(parts):
    """What closes the view from below, and the exhaust, which ends on the left under the bumper."""
    parts += [box((0, 1.10, .305), (.64, .60, .09), TIRE, .03, 1), box((0, 1.00, .285), (1.02, .10, .07), TIRE, .02, 1), box((0, -1.019, .285), (1.00, .10, .07), TIRE, .02, 1), box((.100, -1.240, .310), (.62, .40, .14), TIRE, .03, 1)]
    # The wall in front of each front wheel leans with the end of the bumper and stays 1 cm ahead of it: upright it stood out behind it and hung below it, as a fin.
    parts += both([block(*([(x, y + d, z) for x, y, z in ((.2700, 1.4460, .2960), (.6900, 1.4460, .2960), (.6900, 1.3340, .5400), (.2700, 1.3340, .5400))] for d in (0, .018)), TIRE, 0)])
    middle = Vector((-.3650, -1.3400, .2850))
    parts += [turned([(-.2000, 0), (-.2000, .0500), (-.1900, .0570), (.0900, .0570), (.0970, .0500), (.0970, 0)], 18, TIRE, middle, (0, -1, 0))]
    path = [Vector(p) for p in ((-.3900, -1.4300, .2840), (-.3980, -1.5000, .2860), (-.4000, -1.5700, .2900))]
    mouth = lathe([(-.0300, 0), (-.0300, .0200), (0, .0205), (0, .0185), (-.0280, .0178), (-.0280, 0)], 14, lambda i: STEEL if i == 2 else TIRE)
    solid_normals(mouth)
    look = (path[-1] - path[-2]).normalized()
    mouth.data.transform(Matrix.Translation(path[-1] + look * .0300) @ look.to_track_quat("X", "Z").to_matrix().to_4x4())
    finish(mouth, 40)
    parts += [badges.marked(1)(tube)(path, .0200, TIRE, 14), badges.marked(1)(lambda: mouth)()]


def steering_wheel(parts):
    """The black wheel with its two broad pale spokes, which hang a little, and the maker's sign on a round boss."""
    x, y, z = SEAT_AT
    turn = Matrix.Translation((-x, y + .312, z + .338)) @ Matrix.Rotation(1.16, 4, "X")
    items = [tube([(.177 * math.cos(a), .177 * math.sin(a), 0) for a in np.linspace(0, math.tau, 36, False)], .0125, TRIM, 8, True), turned([(-.167, .0430), (-.0310, .0370), (.0020, .0400)], 18, TRIM, (0, 0, 0), (0, 0, 1))]
    for s in SIDES:
        arm = [(s * .020, .034), (s * .052, .024), (s * .168, .006), (s * .166, -.046), (s * .060, -.038), (s * .020, -.040)]
        place = badges.Place((0, 0, .0020), (0, 0, 1), (0, 1, 0))
        items.append(badges.plate(place, arm if s > 0 else arm[::-1], RIM, -.0040, 0))
        items += [badges.plate(place, [(s * .074, y0 - s * 0), (s * .156, y0 - .012), (s * .156, y0 - .021), (s * .074, y0 - .011)][::int(s)], TIRE, 0, .0006) for y0 in (.0120, -.0080)]
    items += [turned([(-.006, .0330), (.0100, .0320), (.0150, .0270), (.0140, 0)], 20, TRIM, (0, 0, 0), (0, 0, 1))]
    items += autobianchi(badges.Place((0, 0, .0140), (0, 0, 1), (0, 1, 0)), .0220, .0220, .0020, None, None, RIM)
    for o in items:
        o.data.transform(turn)
    parts += items


def interior(parts):
    """A black moulded dashboard with a square cowl before the driver and two round vents in its middle, plain seats without head restraints, and a bench."""
    x, y, z = SEAT_AT
    n = len(parts)
    seats(parts, SEAT_AT, 6, .010)
    for o in parts[n + 2:n + 5] + parts[n + 7:n + 10]:      # the Junior has no head restraints
        bpy.data.objects.remove(o)
    del parts[n + 7:n + 10], parts[n + 2:n + 5]
    # Without them the backs end at .958 (measured through the side windows of the silver car), and the bench behind at .985.
    for o in (parts[n], parts[n + 2]):
        o.data.transform(Matrix.Translation((0, 0, z - .021)) @ Matrix.Diagonal((1, 1, 1.105, 1)) @ Matrix.Translation((0, 0, .021 - z)))
    bpy.data.objects.remove(parts[n + 5])
    parts[n + 5] = box((0, -.9700, .7000), (1.240, .1450, .5900), SEAT, .0550, 3, rot=(.239, 0, 0))
    steering_wheel(parts)
    half, foot_, high = .555, .500, .862
    parts += [box((0, foot_ + .110, high - .100), (half * 2, .220, .170), CABIN, .040, 3), box((0, foot_ + .020, high - .215), (half * 1.94, .130, .080), TRIM, .020, 2),
              box((-x, foot_ + .030, high + .014), (.400, .200, .085), TRIM, .020, 3), box((-x, foot_ - .0710, high + .012), (.340, .004, .058), INK, .003, 1), box((0, foot_ + .040, high - .290), (.230, .150, .220), CABIN, .020, 2), box((0, -.320, .315), (1.20, 2.0, .020), CABIN)]
    for dx in (-.085, .085):
        parts.append(turned([(0, .0400), (.0030, .0395), (.0045, .0320), (.0020, .0310), (.0015, 0)], 18, PLATE if dx * 10 > 9 else TRIM, (-x + dx, foot_ - .0735, high + .012), (0, -1, 0)))
    for dx in (-.060, .060):
        parts.append(turned([(0, .0420), (.0080, .0400), (.0100, .0320), (.0040, .0300), (.0040, 0)], 20, TRIM, (.040 + dx, foot_ - .0050, high - .060), (0, -1, .1)))
    parts.append(box((0, -1.1750, .8800), (half * 1.80, .330, .020), CABIN, .008, 1))
    CAR.beside_wheels(parts)
    parts += looking_glass(.1700, 1.2250, (0, 1.3130))


# --- Wheels ----------------------------------------------------------------------------------

def wheel():
    """A plain steel wheel, 4.50 B 13, silver. Its disc swells out as far as the edge of the rim: a flat plate with the four bolts, a round ridge around it, then it falls back to the rim, with ten small slots and a longer slit outside each.
    How far out and how large each of these rings is was fitted in three photos at once, with the edge of the rim as the measure. 135 SR 13."""
    # Under 1,680 triangles, so that from 16 m on the game draws it with half of them: with a quarter its disc was an octagon without slots.
    tyre = [(.0600, .1790, None), (.0668, .2080, TIRE), (.0665, .2400, TIRE), (.0490, .2610, TIRE), (.0250, RADIUS, TIRE), (-.0250, RADIUS, TIRE), (-.0490, .2610, TIRE), (-.0675, .2300, TIRE), (-.0600, .1780, TIRE), (-.0560, 0, TRIM)]
    rim_ = [(.0270, .1480, None), (.0480, .1560, STEEL), (.0510, .1630, STEEL), (.0575, .1670, STEEL), (.0605, .1740, STEEL), (.0640, .1762, STEEL), (.0640, .1800, STEEL)]
    side = 22
    plate = mesh([polar(.0680, .0882, math.tau * i / side) for i in range(side)], [tuple(range(side))], [STEEL])
    parts = [spin(tyre, 24), spin(rim_, 24), plate, spin([(.0662, .0900, None), (.0690, .0975, STEEL), (.0575, .1115, STEEL)], side)]
    # The joint around the plate carries two marks by turns, which hold its corners: without them it is a hexagon from 16 m on.
    for odd in (0, 1):
        line = lambda: [mesh([polar(x, r, math.tau * i / side) for i in range(side + 1) for x, r in ((.0680, .0882), (.0662, .0900))], [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(side) if i // 2 % 2 == odd], [TIRE] * sum(i // 2 % 2 == odd for i in range(side)))]
        parts += badges.marked(3 + odd)(line)()
    for o in parts:      # the baked sky has a dark streak where a row of corners lies exactly level with the axle
        o.data.transform(Matrix.Rotation(math.radians(3.1), 4, "X"))
    # The slotted part has six columns for each slot: how far each is moved (in columns) in the rows of the slots and of the slits.
    rs = [(.0570, .1070), (.0562, .1255), (.0532, .1358), (.0468, .1428), (.0395, .1478), (.0270, .1500)]
    verts, faces, mats, n, m = [], [], [], 60, len(rs)
    for i in range(n):
        for q, (x, r) in enumerate(rs):
            k = i % 6
            wide = {1: .05, 3: -.05}.get(k, 0) if q in (1, 2) else {0: .5, 1: .2, 3: -.2, 4: -.5}.get(k, 0) if q in (3, 4) else 0
            verts.append(polar(x, r, math.tau * (i + wide) / n))
    for i in range(n):
        j = (i + 1) % n
        for q in range(m - 1):
            faces.append((i * m + q, i * m + q + 1, j * m + q + 1, j * m + q))
            mats.append(TIRE if q == 1 and i % 6 in (1, 2) or q == 3 and i % 6 in (0, 1, 2, 3) else STEEL)
    parts.append(mesh(verts, faces, mats))
    # The same for the corners of the ten slots, where three marks meet. Not for the slits too: then nothing is left for the tyre, which gets twelve corners.
    parts[-1].data.attributes.new("badge", "INT", "FACE").data.foreach_set("value", [(3 if mats[k] == TIRE else 4) if k % (m - 1) == 1 else 0 for k in range(len(faces))])
    for a in (45, 135, 225, 315):
        c = Vector(polar(.0684, .0490, math.radians(a)))
        parts += [dimmed(turned([(.0002, .0155), (.0002, 0)], 12, TIRE, c, (1, 0, 0)), .6), dimmed(turned([(.0008, .0098), (.0008, 0)], 6, PLASTIC, c, (1, 0, 0)), .5)]      # a bolt deep in its hole
    for o in parts:
        finish(o, 34)
    return join("wheel", parts + [turned([(-.002, .0215), (.0055, .0200), (.0060, 0)], 12, TIRE, (.0680, 0, 0), (1, 0, 0))] + autobianchi(badges.Place((.0740, 0, 0), (1, 0, 0)), .0150, .0150, .0012, None, None, STEEL))


# --- From afar -------------------------------------------------------------------------------

def traffic(level):
    far = level == "far"
    stations = [REAR, -1.50, -1.32, -1.165, -1.050, -.95, -.10, .90, 1.44, 1.54, FRONT] if far else [REAR, -1.50, -1.34, -1.09, -.97, .90, 1.30, 1.50, FRONT]
    panes = [DOOR_GLASS, [(y if y > -1.10 else -1.150, z if y > -1.10 else .905, r) for y, z, r in QUARTER_GLASS]]      # behind that the coarse skin turns in, and its paint stood in the glass
    parts, hull = light(COACH, level, stations, CAR.arches, panes, ((FROM_FRONT, CAR.screen), (FROM_BACK, CAR.backlight)), CAR.inner + .01)
    arch = lambda outer, inner: [outer[0]] + [p for p in outer[3:-3:7 if far else 8]] + [outer[-1]] + [p for p in inner[::-8 if far else -9]]
    eye_ = [EYE + .104 * Vector((math.cos(a), math.sin(a))) for a in np.linspace(0, math.tau, 10 if far else 8, False)]
    lamp = [EYE + .080 * Vector((math.cos(a), math.sin(a))) for a in np.linspace(0, math.tau, 10 if far else 8, False)]
    more = 0 if far else .014      # the coarsest nose bulges between its corners
    right = [decal(hull, SIDE_R, [(.70, .290), (.70, .408), (-.700, .408), (-.700, .290)], RESIN, .010), decal(hull, FROM_FRONT, eye_, TIRE, .007 + more), decal(hull, FROM_FRONT, lamp, LAMP, .014 + more),
             decal(hull, FROM_BACK, box_of(.372, .600, .565, .710), TAIL, .012), decal(hull, FROM_BACK, box_of(.606, .655, .565, .710), AMBER, .012), decal(hull, SIDE_R, [(-1.60, .565), (-1.455, .565), (-1.468, .710), (-1.60, .710)], AMBER, .010), decal(hull, FROM_BACK, box_of(.440, .540, .566, .632), PRESSED, .016)]
    if far:
        right += [decal(hull, SIDE_R, arch(OUTER_F, INNER_F), RESIN, .016), decal(hull, SIDE_R, arch(OUTER_B, INNER_B), RESIN, .016)]
    parts += both(right)
    parts += [decal(hull, FROM_FRONT, box_of(-.400, .400, .560, .728), TIRE, .005 + more), decal(hull, FROM_BACK, box_of(-.368, .368, .548, .732), TIRE, .005)]
    if far:
        parts.append(box((-.7250, .4900, .9400), (.1450, .0700, .1050), TRIM))
    return [o for o in parts if o] + [bumper(True, level), bumper(False, level), box((0, 1.6210, .4130), (.455, .012, .096), TRIM, rot=(-.115, 0, 0)), box((0, -1.5700, .6215), (.455, .012, .096), TRIM)]


def build():
    parts, panes = [], []
    dark = [(TIRE, lambda c, n, z: c.z < .400), (TIRE, lambda c, n, z: abs(c.y) > 1.50 and c.z < .535)]

    def paint(hull):
        painted(hull, FROM_BACK, [(-.6720, .380), (.6720, .380), (.6720, .5560), (-.6720, .5560)], TIRE)      # below the lamps, behind the bumper
        # Under the plates on the wings, the tail lamps and the rubbers of both screens, or the paint comes through them from 16 m on.
        for side in (SIDE_R, SIDE_L):
            painted(hull, side, [(1.3730 + u, .6630 + v) for u, v in ((-.0415, -.0120), (.0415, -.0120), (.0415, .0120), (-.0415, .0120))], TIRE)
            painted(hull, side, [(-1.6200, .5500), (-1.4400, .5500), (-1.4520, .7110), (-1.6200, .7110)], TIRE)      # behind the amber of the tail lamps
        painted(hull, FROM_FRONT, badges.grown(rounded(CAR.screen, CAR.round_screen), .0130), TIRE)
        painted(hull, FROM_BACK, badges.grown(rounded(CAR.backlight, CAR.round_screen), .0090), TIRE)
    skin = CAR.shell(parts, panes, lambda skin: [front_hollow(skin)] + tail_lip(skin) + [tail_recess(skin)] + hollows(skin), dark, paint)
    crisp(parts[0])
    at = on(skin, SIDE_R)

    def in_cup(p):
        """The hollow below the handle lies in the shade of the hand's breadth of plastic above it."""
        if not (-.318 < p.y < -.229 and .757 < p.z < .803):
            return 1
        return .52 if abs(p.x) < at(p.y, p.z, -.0035).x else 1
    dimmed(parts[0], in_cup)
    parts.append(filler(parts[2]))
    parts += both([o for o in sides(skin) if o]) + flank_things(skin) + lid(skin)
    face(parts, skin)
    rear(parts, skin)
    bumpers(parts, skin)
    below(parts)
    interior(parts)
    inside = sum(p.area for o in parts for p in o.data.polygons if o.data.materials[p.material_index].name == mat(CABIN).name)
    print("CABIN", round(inside, 2))
    return done(parts, panes, wheel())


if __name__ == "__main__":
    run(Spec("a112", AXLE, RADIUS, .135, TRACK, .179, lambda p: True, lift=.014, far_only=traffic, disc=STEEL, far_glass=False, bright=least_light), build)
