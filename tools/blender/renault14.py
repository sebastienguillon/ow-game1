"""Renault 14 TL of 1981: the five-door "pear" with the engine of a Peugeot 104, lying on its back across the nose. Run as in carkit.py.

Measured in photos of six cars at once, with the lengths and widths of the maker's own form for races (FIA 5668). What makes the shape: a body widest at the height of the
hubs' upper edge that leans in all the way up to a narrow roof, one crease along the front wing only, a bonnet with a raised middle that drops to a square face, black frames
around the side windows, a sloping hatch with a sharp fold, and thick dark bumpers.
"""
import os
import sys
from functools import lru_cache
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import badges
import bmesh
from audi80 import laid
from classic_wheels import mesh, spin
from family import *
from talbot1308 import Lens, gap, girdle, hair, reflector, swab, web

AXLE, TRACK, RADIUS = 1.257, (.676, .689), .275
FRONT, REAR = 1.9246, -1.942
UP = lambda y: .0095 + .0035 * y      # heights below count from a line that lies this far above the road, a little more in front: the finished body is lifted by it (`lifted`)
SEAT_AT = (.332, -.115, .455)
PLATE_TEXT = "4817 RH 91"
BOW_F, BOW_B = .100, .145    # how far both ends bend towards the middle, times the square of the distance from it

# How far the face and the tail lean back from their foremost and rearmost points, by the height.
LEAN_F = Curve((.35, .030), (.45, .010), (.534, .001), (.555, 0), (.579, .006), (.619, .012), (.666, .025), (.705, .040), (.739, .057), (.767, .075), (.776, .086), (.80, .105))
LEAN_B = Curve((.40, .030), (.50, .005), (.56, 0), (.725, 0), (.76, .003), (.80, .009), (.82, .014), (.835, .021), (.85, .031), (.87, .046))
# Heights along the middle: roof, rear window and hatch; the bonnet's joint, how much higher the edge of its raised middle lies, and where that edge runs.
CENTRE = Curve((-1.935, .822), (-1.921, .838), (-1.905, .8525), (-1.88, .873), (-1.83, .9115), (-1.7515, .9706), (-1.60, 1.0734), (-1.45, 1.1752), (-1.30, 1.277), (-1.227, 1.3265), (-1.200, 1.338), (-1.175, 1.3455), (-1.13, 1.352), (-1.05, 1.359), (-.923, 1.3675), (-.77, 1.377), (-.62, 1.3835), (-.467, 1.3875), (-.35, 1.3885), (-.20, 1.3870),
               (-.05, 1.380), (.08, 1.3710), (.16, 1.3640), (.205, 1.3565), (.235, 1.3470), (.26, 1.3345), (.79, .943))
JOINT = Curve((.80, .921), (.92, .912), (1.13, .895), (1.26, .8785), (1.40, .860), (1.50, .8445), (1.60, .8245), (1.70, .8000), (1.80, .7710), (1.83, .7610), (1.86, .7500))
RISE = Curve((.92, .022), (1.034, .021), (1.15, .0185), (1.277, .0155), (1.40, .0130), (1.52, .0115), (1.767, .0105), (1.84, .0085))
FOLD = Curve((1.00, .402), (1.30, .390), (1.60, .374), (1.84, .360))
JOINT_X = Curve((.92, .622), (1.13, .625), (1.26, .621), (1.40, .619), (1.50, .611), (1.60, .601), (1.70, .588), (1.80, .580), (1.83, .577))

# The flank, by the place along the car: the height of the lower edge, of the line along window sill and wing, and of the place where it turns into roof, hatch and bonnet.
BOTTOM = Curve((-1.942, .44), (-1.80, .44), (-1.72, .42), (-1.66, .378), (-1.60, .335), (-1.535, .300), (-1.45, .262), (-1.35, .250), (1.35, .250), (1.45, .262), (1.55, .282), (1.60, .302), (1.651, .355), (1.70, .41), (1.75, .44), (1.93, .44))
SILL = Curve((-1.88, .765), (-1.80, .800), (-1.65, .845), (-1.50, .885), (-1.36, .905), (-1.13, .916), (-.82, .922), (-.53, .914), (-.26, .902), (0, .889), (.28, .875), (.586, .862), (.752, .847), (.89, .833), (1.044, .817), (1.199, .801), (1.356, .782), (1.513, .762), (1.672, .738), (1.769, .718), (1.80, .711), (1.85, .700))
SILL_X = Curve((-1.88, .700), (-1.80, .713), (-1.65, .726), (-1.50, .733), (-1.36, .737), (-1.13, .746), (-.82, .757), (-.53, .764), (-.26, .768), (0, .769), (.28, .767), (.586, .757), (.752, .737), (.89, .717), (1.044, .706), (1.199, .696), (1.356, .687), (1.513, .680), (1.672, .671), (1.769, .658), (1.790, .651), (1.814, .628), (1.826, .612), (1.843, .588))
EDGE = Curve((-1.871, .800), (-1.84, .812), (-1.795, .835), (-1.75, .874), (-1.65, .943), (-1.505, 1.041), (-1.36, 1.143), (-1.215, 1.240), (-1.13, 1.297), (-1.05, 1.318), (-.923, 1.325), (-.62, 1.338), (-.315, 1.343), (-.01, 1.335), (.144, 1.322), (.21, 1.309), (.26, 1.293), (.30, 1.265), (.40, 1.192), (.50, 1.119), (.60, 1.046), (.70, .973), (.76, .930),
             (.80, .921), (.85, .914), (.92, .902), (1.13, .885), (1.26, .8685), (1.40, .850), (1.50, .8345), (1.60, .8145), (1.70, .790), (1.80, .761), (1.83, .751))
EDGE_X = Curve((.76, .727), (.80, .700), (.85, .668), (.92, .632), (1.13, .635), (1.26, .631), (1.40, .629), (1.50, .621), (1.60, .611), (1.70, .598), (1.80, .589), (1.83, .586))
# Half widths of the rows below the window sill, and (UPPER) at fixed heights above it.
ROW_1 = Curve((-1.87, .655), (-1.80, .690), (-1.70, .700), (-1.65, .706), (-1.537, .712), (-1.30, .752), (-.92, .773), (-.50, .769), (-.22, .7675), (.20, .7675), (.50, .768), (.76, .769), (.95, .765), (1.257, .745), (1.45, .712), (1.55, .688), (1.588, .674), (1.63, .673), (1.70, .672), (1.74, .667), (1.797, .652), (1.835, .635), (1.87, .610), (1.885, .598))
ROW_2 = Curve((-1.87, .665), (-1.80, .702), (-1.70, .723), (-1.65, .730), (-1.537, .746), (-1.257, .779), (-.92, .795), (-.50, .7895), (-.22, .7875), (.20, .787), (.50, .787), (.76, .787), (.95, .784), (1.257, .772), (1.40, .759), (1.50, .738), (1.588, .717), (1.65, .700), (1.70, .690), (1.74, .681), (1.797, .662), (1.835, .643), (1.87, .617), (1.885, .600))
ROW_3 = Curve((-1.87, .670), (-1.80, .708), (-1.65, .751), (-1.537, .775), (-1.257, .802), (-1.12, .813), (-.92, .8145), (-.50, .8085), (-.22, .806), (.20, .805), (.50, .8045), (.786, .804), (.95, .797), (1.257, .790), (1.40, .775), (1.50, .755), (1.588, .735), (1.65, .717), (1.74, .690), (1.797, .669), (1.835, .648), (1.86, .630), (1.88, .608), (1.889, .597))
ROW_4 = Curve((-1.871, .693), (-1.862, .703), (-1.85, .709), (-1.81, .726), (-1.75, .743), (-1.65, .766), (-1.537, .788), (-1.40, .803), (-1.257, .813), (-1.12, .821), (-.90, .8215), (-.50, .818), (-.22, .8165), (.20, .816), (.50, .816), (.786, .8145), (.95, .808), (1.10, .8045), (1.257, .801), (1.40, .7865), (1.50, .7655), (1.588, .7465), (1.65, .731), (1.74, .702), (1.797, .678), (1.835, .653), (1.850, .640), (1.866, .624), (1.878, .610), (1.886, .598))
ROW_5 = Curve((-1.871, .695), (-1.865, .704), (-1.852, .711), (-1.81, .727), (-1.75, .745), (-1.65, .769), (-1.537, .790), (-1.40, .806), (-1.257, .8155), (-1.12, .822), (-.90, .8215), (-.50, .8195), (-.22, .819), (.20, .8185), (.50, .8175), (.786, .814), (.95, .8085), (1.10, .806), (1.257, .8025), (1.40, .788), (1.50, .769), (1.588, .749), (1.65, .733), (1.74, .701), (1.797, .675), (1.828, .648), (1.843, .632), (1.860, .613), (1.872, .598))
ROW_6 = Curve((-1.871, .695), (-1.865, .704), (-1.852, .711), (-1.80, .7265), (-1.65, .762), (-1.50, .787), (-1.36, .800), (-1.13, .808), (-.82, .810), (-.26, .808), (0, .809), (.28, .807), (.586, .803), (.752, .798), (.89, .792), (1.044, .785), (1.199, .780), (1.356, .770), (1.513, .750), (1.60, .734), (1.672, .717), (1.769, .681), (1.789, .669), (1.823, .639), (1.838, .624), (1.855, .603), (1.863, .592))
ROW_7 = Curve((-1.871, .690), (-1.860, .702), (-1.80, .722), (-1.65, .746), (-1.50, .766), (-1.36, .773), (-1.13, .779), (-.82, .786), (-.26, .790), (0, .790), (.28, .789), (.586, .783), (.752, .772), (.89, .760), (1.044, .747), (1.199, .737), (1.356, .727), (1.513, .714), (1.672, .695), (1.769, .669), (1.790, .660), (1.818, .633), (1.832, .617), (1.850, .592))
PLACES = (-1.87, -1.80, -1.65, -1.50, -1.36, -1.215, -1.12, -.25, .25, .50, .75, .80)
UPPER = {.80: (.700, .713, .738, .768, .780, .784, .787, .794, .790, .780, .766, .760), .85: (.690, .710, .724, .748, .760, .766, .772, .782, .776, .765, .740, .735), .92: (.680, .697, .701, .715, .726, .738, .745, .762, .755, .744, .7285, .727),
         1.00: (.660, .680, .674, .682, .692, .703, .711, .724, .720, .713, .705, .704), 1.10: (.640, .650, .642, .645, .655, .660, .670, .686, .682, .677, .672, .672), 1.20: (.610, .620, .610, .610, .620, .622, .632, .648, .644, .640, .636, .636),
         1.30: (.580, .585, .575, .575, .585, .582, .587, .594, .594, .597, .598, .598), 1.36: (.550, .555, .545, .540, .545, .535, .530, .530, .530, .540, .545, .545), 1.46: (.45, .45, .44, .43, .43, .42, .41, .40, .40, .42, .43, .43)}
UPPER = {z: Curve(*zip(PLACES, xs)) for z, xs in UPPER.items()}

GLASS_AT = Windscreen((.567, .260, 1.3085, 0, .026), (.693, .761, .943, .032, 0), (.622, .920, .085), None, .034, (.050, .055), .018, reach=1.06)


@lru_cache(None)
def upper(y):
    return Curve(*((z, c(y)) for z, c in UPPER.items()))


def cabin_x(z, y):
    """Half width beside the windows, which narrows towards the tail and the screen."""
    return upper(round(max(-1.87, min(y, .80)), 5))(z)


forward, aft = lambda s: smooth(1.45, FRONT, s), lambda s: smooth(-.95, -1.27, s)
nose, stern = lambda s: smooth(1.70, FRONT, s), lambda s: smooth(REAR + .22, REAR, s)


def placed(z_of, x_of):
    """The measured lines say how high and how far out something lies at a place along the car. The stations of the mesh are bent at both ends and along the screen: this finds the
    place where each of them meets the line. Returns both as functions of the station."""
    @lru_cache(None)
    def place(s):
        lo, hi = -2.2, 2.2
        for _ in range(40):
            y = (lo + hi) / 2
            x, z = x_of(y), z_of(y)
            back = forward(s) * BOW_F * x * x + nose(s) * LEAN_F(z) - aft(s) * BOW_B * x * x - stern(s) * LEAN_B(z) + GLASS_AT.swept(x, s) * smooth(*GLASS_AT.level, z)
            if y + back < s:
                lo = y
            else:
                hi = y
        return lo
    return lambda s: z_of(place(s)), lambda s: x_of(place(s))


def row(z_of, x_of, n, **how):
    return Line(*placed(z_of, x_of), n, **how)


def share(t):
    """A line at the share t of the way from the window sill (the wing's crease) up to the edge. Ahead of the screen the metal between the two is a flat slope."""
    z = lambda y: SILL(y) + (EDGE(y) - SILL(y)) * t

    def x(y):
        k = smooth(.735, .80, y)
        return (cabin_x(z(y), y) if k < 1 else 0) * (1 - k) + (SILL_X(y) + (EDGE_X(y) - SILL_X(y)) * t + .0030 * 4 * t * (1 - t)) * k
    return z, x


def beyond():
    z, x = share(1)
    return lambda y: z(y) + .10, lambda y: (cabin_x(z(y) + .10, y) if y < .80 else 0) * (1 - smooth(.735, .80, y)) + (x(y) - .105) * smooth(.735, .80, y)


part = lambda t: lambda y: .625 + (SILL(y) - .625) * t
LINES = [row(BOTTOM, lambda y: ROW_1(y) - .020, 1), row(lambda y: max(BOTTOM(y) + .012, .322), ROW_1, 1), row(lambda y: max(BOTTOM(y) + .040, .400), ROW_2, 2), row(lambda y: max(BOTTOM(y) + .075, .490), ROW_3, 2), row(lambda y: .575, ROW_4, 1), row(lambda y: .625, ROW_5, 2),
         row(part(.36), ROW_6, 2), row(part(.70), ROW_7, 3), row(SILL, SILL_X, 2, crease=True), row(*share(1 / 3), 2), row(*share(2 / 3), 2), row(*share(1), 1), row(*beyond(), 1)]


def top(x, s):
    a = min(abs(x), .80)
    if s > .60:
        y, z = s, .76
        for _ in range(4):     # what lies at one station has one height at the front edge, although that is bowed
            y = s - forward(s) * BOW_F * .336 - nose(s) * LEAN_F(z)
            z = JOINT(y) + .010
        xj, xf, k, rise = JOINT_X(y), FOLD(y), smooth(1.00, 1.14, y), RISE(y)
        folded = min((xj - a) / (xj - xf), 1) + (.14 * (1 - (a / xf) ** 2) if a < xf else 0)
        return JOINT(y) + rise * (folded * k + 1.35 * (1 - (a / xj) ** 2) * (1 - k))
    y = s
    for _ in range(3):
        y = s + stern(s) * LEAN_B(CENTRE(y))
    crown = float(np.interp(s, [-1.90, -1.7515, -1.60, -1.227, -1.00, -.35, .10, .26], [.010, 0, .018, .0646, .100, .118, .108, .092]))
    return CENTRE(y) - crown * a * a


def corner(s):
    hatch = smooth(-1.05, -1.25, s) * (1 - .55 * smooth(-1.80, REAR, s))
    bonnet = smooth(.80, .95, s)
    return .034 + .012 * hatch - .022 * bonnet, .026 + .020 * hatch - .014 * bonnet


def warp(x, y, z):
    return x, y - forward(y) * BOW_F * x * x - nose(y) * LEAN_F(z) + aft(y) * BOW_B * x * x + stern(y) * LEAN_B(z), z


def across(s):
    """Columns of the top, two of them close to the edge of the bonnet's raised middle."""
    base = [0, .06, .13, .16, .185, .21, .29, .39, .50, .62, .75, .88, 1]
    if s < 1.02:
        return base
    x = COACH.flank(s)
    half = x(COACH.edge(s, x)) - corner(s)[0]
    r = min(max(1 - FOLD(s - forward(s) * BOW_F * .15) / half, .12), .60)
    return [0, r * .33, r * .66, r - .012, r - .001, r + .012, r + .08, r + .18, .56, .66, .77, .88, 1]


arc = 1 - np.sin(np.linspace(0, math.pi / 2, 14))
STATIONS = sorted([*(REAR + .130 * arc), *np.linspace(-1.79, -1.27, 14), *np.linspace(-1.235, -1.05, 9), *np.linspace(-.98, .10, 13), *np.linspace(.15, 1.00, 26), *np.linspace(1.045, 1.70, 14), *(FRONT - .200 * arc), 1.892, 1.907, 1.9145])
COACH = Coach(STATIONS, LINES, top, corner, across, warp, .006, .008, screen=GLASS_AT)
COACH.valley = "flat"
COACH.cols = {None: 8, "far": 0, "tiny": 0}

ARCH_F = smooth_line([(.900, .215), (.902, .309), (.911, .377), (.943, .473), (1.013, .581), (1.119, .637), (1.255, .657), (1.395, .627), (1.495, .564), (1.560, .476), (1.588, .393), (1.588, .323), (1.575, .215)], 4)
ARCH_B = smooth_line([(-.926, .215), (-.930, .310), (-.945, .386), (-.968, .444), (-1.008, .496), (-1.066, .539), (-1.139, .571), (-1.212, .591), (-1.285, .592), (-1.359, .580), (-1.430, .554), (-1.491, .514), (-1.531, .466), (-1.550, .420), (-1.552, .368), (-1.541, .320), (-1.530, .215)], 3)
# Outer edges of the black frames, and the three panes on each side.
BLACK_BAND = [(-1.128, .915), (-.821, .922), (-.526, .914), (-.279, .904), (-.017, .889), (.280, .875), (.586, .8635), (.746, .850), (.728, .932), (.627, 1.006), (.520, 1.092), (.373, 1.206), (.273, 1.275), (.229, 1.290), (.197, 1.295), (.122, 1.300), (-.012, 1.304), (-.316, 1.304), (-.484, 1.301), (-.617, 1.296), (-.692, 1.293), (-.766, 1.286),
              (-.837, 1.271), (-.874, 1.255), (-.908, 1.233), (-.979, 1.172), (-1.051, 1.108), (-1.108, 1.056), (-1.125, 1.036), (-1.134, 1.006), (-1.136, .968)]
PANES = [[(-.178, .908), (-.017, .893), (.280, .880), (.580, .871, .005), (.601, .971, .012), (.511, 1.040), (.363, 1.152), (.288, 1.205), (.214, 1.255, .05), (.157, 1.263), (-.013, 1.274), (-.235, 1.277, .012)],
         [(-.308, .909, .012), (-.335, 1.275, .012), (-.539, 1.272), (-.688, 1.265), (-.824, 1.252, .006), (-.801, .927, .006), (-.560, .920)],
         [(-.828, .927, .006), (-.853, 1.241, .010), (-.911, 1.205), (-.982, 1.143), (-1.085, 1.042, .03), (-1.101, 1.018), (-1.105, .969), (-1.107, .926, .012)]]
REAR_GLASS = mirror_x([(0, 1.3125, .5), (.25, 1.3085, .3), (.512, 1.2955, .040), (.606, .9865, .010), (.30, .9870, .3), (0, .9875, .5)])
CAR = Family(COACH, (ARCH_F, ARCH_B), PANES, GLASS_AT.outline(), REAR_GLASS, (-1.66, .70, .275, (-.900, .665)), .46, None, (.012, .034, .034), (None, None, None), .016, .05, lip=(.0035, .016), rubber=(TIRE, TIRE), under=-.95)

FRONT_JOINT = [(.747, .850), (.761, .789), (.777, .717), (.787, .643), (.786, .584), (.778, .514), (.764, .427), (.744, .334)]
MIDDLE_JOINT = [(-.259, .901), (-.247, .843), (-.236, .793), (-.224, .706), (-.215, .632), (-.210, .573), (-.210, .495), (-.212, .431), (-.220, .336)]
REAR_JOINT = [(-1.130, .915), (-1.129, .822), (-1.125, .737), (-1.120, .672), (-1.108, .648), (-1.083, .632), (-1.046, .610), (-1.002, .580), (-.959, .540), (-.923, .497), (-.899, .439), (-.882, .383), (-.870, .338)]
HATCH_JOINT = [(-1.132, 1.300), (-1.171, 1.263), (-1.215, 1.237), (-1.360, 1.142), (-1.506, 1.041), (-1.650, .942), (-1.751, .874), (-1.795, .838), (-1.808, .815), (-1.816, .786), (-1.821, .728)]
# The black band of the face with lamps and grille, and where it ends beside the indicators, by the height. The lamps at the tail, and where they end.
BAND = .5665, .7385
AMBER_END = Curve((.560, 1.799), (.589, 1.797), (.66, 1.789), (.70, 1.790), (.745, 1.794))
AMBER_SIDE = Curve((.578, .6155), (.7285, .5865))      # the slanted border between headlamp and indicator
DEEP = {TAIL: .30, AMBER: .42, PRESSED: .72}          # how much of the sky's light gets into the glass of the lamps
LAMP_B, TAIL_END = (.3555, .5750, .7235), -1.8125
HANDLES = (-.146, .813), (-.994, .838)


def cups():
    return [rounded([(y - .078, z - .046), (y + .078, z - .046), (y + .078, z + .046), (y - .078, z + .046)], .034, 5) for y, z in HANDLES]


def bays(skin):
    z0, z1 = BAND
    out = [prism([(2.3, z0), *[(AMBER_END(z), z) for z in np.linspace(z0, z1, 9)], (2.3, z1)], "x", -1.2, 1.2, TIRE), prism([(2.3, z0 + .0004), (1.735, z0 + .0004), (1.735, z1 - .0004), (2.3, z1 - .0004)], "x", -.585, .585, TIRE)]
    x0, z0, z1 = LAMP_B
    for s in SIDES:
        out.append(prism([(s * x, y) for x, y in ((x0 - .003, -2.3), (.95, -2.3), (.95, TAIL_END), (.690, TAIL_END), (.655, -1.850), (x0 - .003, -1.905))], "z", z0 - .002, z1 + .002, TIRE))
    for line in cups():
        out += both([pocket(skin, SIDE_R, line, .021, PAINT, .025, draft=.008, lift=.002)])
    return out


def colours(hull):
    """What is black on the pressing itself: the frames around the side windows with the plates for the mirrors, and the panel between the tail lamps."""
    for frame in (SIDE_R, SIDE_L):
        painted(hull, frame, BLACK_BAND, SATIN)
    painted(hull, FROM_BACK, [(-.690, .40), (.690, .40), (.690, .7255), (-.690, .7255)], TRIM)


def frames(skin):
    """The rubber around the doors' frames, the plate over the middle pillar, and the bar before the last pane."""
    line = [Vector(p) for p in BLACK_BAND]
    out = [laid(skin, SIDE_R, line[7:] + line[:1], .0080, TIRE, .0022, crown=.0020), laid(skin, SIDE_R, line[:8], .0050, TIRE, .0016)]
    out.append(web(skin, SIDE_R, ((-.2120, .905), (-.2830, 1.298)), ((-.2700, .905), (-.3020, 1.298)), ((0, -.001), (.08, .0050), (.92, .0050), (1, -.001)), SATIN, 10))
    out += [laid(skin, SIDE_R, p, .0045, TIRE, .0016) for p in ([(-.2050, .905), (-.2760, 1.301)], [(-.2765, .905), (-.3075, 1.300)], [(.584, .867), (.607, .971), (.621, .988)])]
    out.append(web(skin, SIDE_R, ((-.8060, .924), (-.8300, 1.250)), ((-.8230, .924), (-.8470, 1.243)), ((0, -.002), (.1, .0040), (.9, .0040), (1, -.002)), TIRE, 10))
    return out


def handle(skin, y, z, lock_):
    """A chrome bar across a painted hollow, with a round button above its rear end."""
    at_, nor, _ = SIDE_R.shoot(skin, (y, z - .013))
    a, b = (SIDE_R.shoot(skin, (v, z - .013))[0] for v in (y - .070, y + .070))
    turn = math.atan2(b.x - a.x, b.y - a.y)
    lean = -math.atan2(nor.z, nor.x)
    out = [box(at_ + nor * .0010 , (.012, .1480, .0290), CHROME, .0045, 3, rot=(0, lean, -turn))]
    at_, nor, _ = SIDE_R.shoot(skin, (y - .048, z + .0235))
    out += [turned([(-.024, .0175), (-.0060, .0170), (-.0030, .0150), (-.0040, .0125)], 20, TIRE, at_, nor), turned([(-.010, .0125), (-.0010, .0120), (.0010, .0095), (.0005, 0)], 20, CHROME, at_, nor)]
    if lock_:
        out += [turned([(-.002, .0125), (.0020, .0120), (.0030, .0090), (.0022, 0)], 16, RIM, *SIDE_R.shoot(skin, lock_)[:2])]
    return out


def sides(skin):
    out = frames(skin)
    # The lower half of the joint between the doors and the line along the sill count as emblems: with the body, the simplified version drops them.
    front, middle, rear = (smooth_line(p, 5) for p in (FRONT_JOINT, MIDDLE_JOINT, REAR_JOINT))
    half = min(range(len(middle)), key=lambda i: abs(middle[i].y - .60))
    foot = [Vector((y, .3365)) for y in (.735, .40, .10, -.222, -.50, -.855)]
    out += [laid(skin, SIDE_R, line, .0050, TIRE, .0024) for line in (front, middle[:half + 1], rear)]
    out += [badges.marked(1)(laid)(skin, SIDE_R, line, .0050, TIRE, .0030) for line in (middle[half:], foot)]
    for (y, z), lock_ in zip(HANDLES, ((-.155, .751), None)):
        out += handle(skin, y, z, lock_)
    # From the screen's corner over the wing to the mirror's plate, and the hatch.
    out.append(gap(skin, smooth_line([(.622, .920), (.632, .865), (.650, .800), (.668, .770), (.690, .753), (.712, .742), (.727, .732)], 3), .0036, FROM_TOP, .010))
    out.append(joggle(skin))
    out.append(gap(skin, smooth_line(HATCH_JOINT, 4), .0070, SIDE_R))
    return out


@badges.marked(2)
def pressed(skin, frame, line, steps):
    """A line pressed into the metal, which fades out at both ends. steps: (how far beside the line, how far out)."""
    points = [h for h in (frame.shoot(skin, p) for p in resample(line, .020)) if h]
    rows, n = [], len(points)
    for i, (p, _, _) in enumerate(points):
        nor = sum((points[min(max(i + k, 0), n - 1)][1] for k in (-2, -1, 0, 1, 2)), Vector()).normalized()
        side = nor.cross(points[min(i + 1, n - 1)][0] - points[max(i - 1, 0)][0]).normalized()
        side = side if side.dot(Vector((-1, 0, .3))) > 0 else -side
        k = min(1, i / 3, (n - 1 - i) / 3)
        rows.append([p + side * u + nor * (d * k if d > 0 else d - .0004 * (1 - k)) for u, d in steps])
    o = sheet(rows, PAINT, -points[n // 2][1])
    finish(o, 24)
    return o


def joggle(skin):
    """The crease along the front wing: the metal above it stands a little proud."""
    return pressed(skin, SIDE_R, [Vector((y, SILL(y))) for y in np.linspace(.772, 1.762, 30)], ((.0300, -.0004), (.0050, .0021), (.0012, .0024), (-.0012, .0003), (-.0055, .0013), (-.0160, -.0004)))


def rails(skin):
    """The black drip rails, which lie on the roof itself."""
    path = [(.262, .5380), (.221, .5290), (.144, .5270), (0, .5240), (-.20, .5215), (-.45, .5200), (-.70, .5190), (-.923, .5175), (-1.06, .5160), (-1.128, .5150)]
    rows = []
    for i, (y, x) in enumerate(path):
        p, k = FROM_TOP.shoot(skin, (x, y))[0], .5 if i in (0, len(path) - 1) else 1
        rows.append([p + Vector((u, 0, h)) for u, h in ((.0110, -.0080), (.0100, .0060 * k), (.0060, .0095 * k), (-.0050, .0090 * k), (-.0085, .0050 * k), (-.0090, -.0060))])
    o = sheet(rows, TIRE, (0, 0, -1))
    finish(o, 40)
    return [o]


def lid(skin, screen):
    """The bonnet with its joints, the grating behind it, the nozzles and both wipers."""
    ys = (.920, 1.02, 1.13, 1.26, 1.40, 1.50, 1.60, 1.70, 1.80, 1.826)
    out = both([gap(skin, smooth_line([(JOINT_X(y), y) for y in ys], 4), .0060), gap(skin, [(.5765, .7575), (.5768, .7480), (.5775, .7400)], .0060, FROM_FRONT, .006)])
    out.append(gap(skin, [(x, .9205 + .085 * (1 - (x / .622) ** 2)) for x in np.linspace(-.622, .622, 33)], .0055))
    out += both([pressed(skin, FROM_TOP, [Vector((FOLD(y), y)) for y in np.linspace(.985, 1.790, 26)], ((.0200, -.0004), (.0024, .0026), (-.0024, .0026), (-.0200, -.0004)))])
    grid = [(.256, .846), (.496, .839), (.527, .945), (.279, .938)]
    out.append(patch("slot", skin, FROM_TOP, rounded(grid, .008), TIRE, .0012, .05))
    slats = [laid(skin, FROM_TOP, [Vector(grid[0]).lerp(Vector(grid[3]), t) + Vector((.006, 0)), Vector(grid[1]).lerp(Vector(grid[2]), t) - Vector((.006, 0))], .0050, SATIN, .0022, step=.05, crown=.0030) for t in np.linspace(.09, .91, 8)]
    out += badges.marked(2)(lambda: slats)()
    for spot in ((.308, 1.034), (-.286, 1.030)):
        at_, _, _ = FROM_TOP.shoot(skin, spot)
        out.append(turned([(-.002, .0075), (.006, .0070), (.010, .0040), (.011, 0)], 8, TIRE, at_, (0, -.2, 1)))
    out += swab(skin, screen, (.099, .854), .340, (.600, 1.008), (.180, .993)) + swab(skin, screen, (-.415, .843), -.180, (.080, .993), (-.340, .982))
    return out


def mirrors(skin):
    """Black housings on the plates in the corners of the front windows."""
    back, front = [(.722, .892), (.716, .982), (.884, .984), (.886, .926)], [(.732, .905), (.728, .970), (.868, .972), (.872, .936)]
    rows = []
    for line, y, r in ((back, .558, .014), (back, .585, .014), (front, .634, .012)):
        rows.append([Vector((p.x, y + .10 * (p.x - .80), p.y)) for p in rounded(line, r, 3)])
    n = len(rows[0])
    o = solid(make("mirror", [v for r in rows for v in r], [[i * n + k, i * n + (k + 1) % n, (i + 1) * n + (k + 1) % n, (i + 1) * n + k] for i in range(2) for k in range(n)] + [list(range(n)), list(range(2 * n, 3 * n))], SATIN))
    finish(o, 40)
    glass_ = make("glass", [Vector((p.x, .5570 + .10 * (p.x - .80), p.y)) for p in rounded([(.730, .901), (.725, .975), (.876, .977), (.878, .932)], .010, 3)], [list(range(16))], REFLECTOR)
    if glass_.data.polygons[0].normal.y > 0:
        glass_.data.flip_normals()
    arm = box((.722, .632, .922), (.050, .052, .046), SATIN, .010, 2)
    return [o, glass_, arm]


# --- Nose ------------------------------------------------------------------------------------

BULB = Vector((.4850, .6530))
BARS = [.7185 - .01325 * k for k in range(11)]


def headlamp(at):
    line = [(.3635, .5785), (AMBER_SIDE(.5785) - .0030, .5785), (AMBER_SIDE(.7280) - .0030, .7280), (.3590, .7280)]
    frame = rounded([(*p, .010) for p in line], .01, 3)
    edge = rounded([(*p, .006) for p in badges.grown([Vector(p) for p in line], -.0060)], .006, 3)
    rows = [[at(*a, -.026), at(*a, -.0085), at(*a.lerp(b, .3), -.0062), at(*a.lerp(b, .8), -.0062), at(*b, -.0085)] for a, b in zip(frame, edge)]
    border = badges.marked(1)(sheet)(rows + rows[:1], PRESSED, (0, -1, 0))
    finish(border, 30)
    deep = lambda x, z, d: at(x, z, d - .0085)
    out = [border] + reflector(deep, edge, BULB, (.125, .088))
    right = lambda z: AMBER_SIDE(z) - .0110
    for x in np.arange(.372, .604, .0074):       # flutes above, and below a fan that spreads towards the foot
        if x < right(.690):
            out.append(hair(deep, [(x, .664), (min(x, right(.720)), .720)], .0013))
    for x in np.arange(.378, .600, .0105):
        out.append(hair(deep, [(x + (x - .485) * .10, .5870), (x, .655)], .0010))
    return out + [hair(deep, [(.368, z), (right(z), z)], .0011) for z in (.6595, .624)]


def face(parts, skin):
    at = on(skin, FROM_FRONT)
    right = headlamp(at)
    # The indicator turns around the corner over a sharp ridge; a black frame goes round it on three sides.
    z0, z1 = .5775, .7285
    glass = Lens(skin, z0, z1, AMBER_SIDE, lambda z: AMBER_END(z) + .0085, 1, 41)
    right.append(glass.field(0, 1, 0, 1, AMBER, 17, 7, lambda i, k: -.0022 if 0 < i < 16 and 0 < k < 6 else -.0040))
    finish(right[-1], 14)
    dimmed(right[-1], .85)
    right += badges.marked(2)(lambda: [dimmed(glass.field(0, .97, t - .006, t + .006, AMBER, 9, 2, lambda i, k: -.0016), .55) for t in np.linspace(.08, .92, 13)])()
    path = [(AMBER_SIDE(.7285) - .004, .7335, 0), (.612, .7335, 0), (.632, .7325, 0)] + [(None, z, 1) for z in (.7335, .7290, .7200, .700, .670, .640, .610, .5920, .5800, .5730)] + [(.655, .5722, 0), (.640, .5720, 0), (.612, .5720, 0)]
    rows = []
    for x, z, side_ in path:
        p, nor = (SIDE_R.shoot(skin, (AMBER_END(z) + .0040, z)) if side_ else FROM_FRONT.shoot(skin, (x, z)))[:2]
        rows.append((p, nor))
    strip_, n = [], len(rows)
    for i, (p, _) in enumerate(rows):
        nor = sum((rows[k][1] * w_ for k, w_ in ((max(i - 1, 0), 1), (i, 2), (min(i + 1, n - 1), 1))), Vector()).normalized()
        t = (rows[min(i + 1, n - 1)][0] - rows[max(i - 1, 0)][0]).normalized()
        side = nor.cross(t).normalized()
        strip_.append([p + side * u + nor * d for u, d in ((-.0060, -.010), (-.0055, .0030), (-.0030, .0042), (.0030, .0042), (.0055, .0030), (.0060, -.010))])
    o = sheet(strip_, TIRE, (0, -1, 0))
    finish(o, 40)
    right.append(o)
    parts += both(right)
    # Rubber below the bonnet's edge and the ledge under lamps and grille; between the lamps black slats with pointed ends, some of them right over a closed panel.
    for z, wide, d in ((.7335, .0100, -.0035), (.5720, .0110, -.0010)):
        xs = np.linspace(-.612, .612, 25)
        rows = [[at(x, z - wide / 2, -.030), at(x, z - wide / 2, d), at(x, z + wide / 2, d), at(x, z + wide / 2, -.030)] for x in xs]
        parts.append(sheet(rows, TIRE, (0, -1, 0)))
        finish(parts[-1], 30)
    parts.append(sheet([[at(x, z, -.036) for z in (.570, .620, .680, .738)] for x in np.linspace(-.375, .375, 9)], TIRE, (0, -1, 0)))
    parts.append(sheet([[at(x, z, -.0120) for z in (.6880, .7100, .7300)] for x in np.linspace(-.3600, .3600, 9)], TIRE, (0, -1, 0)))
    for z in BARS:
        xs = [-.3690, -.3560, *np.linspace(-.27, .27, 7), .3560, .3690]
        rows = []
        for i, x in enumerate(xs):
            k = .15 if i in (0, len(xs) - 1) else 1
            rows.append([at(x, z, 0) + Vector((0, d * (1 if d < -.02 else k) - .012 * (1 - k), h * k)) for h, d in ((-.0046, -.030), (-.0036, -.0080), (-.0014, -.0050), (.0026, -.0056), (.0044, -.0105), (.0050, -.030))])
        parts.append(sheet(rows, SATIN, (0, -1, 0)))
        finish(parts[-1], 30)
    parts += badges.lozenge(badges.Place(at(0, .6730, -.0035), (0, 1, .30)), .062)


# --- Tail ------------------------------------------------------------------------------------

def tail(parts, skin):
    x0, z0, z1 = LAMP_B
    glass = Lens(skin, z0, z1, x0, TAIL_END - .0015, -1, 45)
    long, high = glass.line(.5)[1], z1 - z0
    s, t = (lambda x: (x - x0) / long), (lambda z: (z - z0) / high)
    grooves = lambda a, b: [a + (b - a) * k / 5 for k in range(6)]

    def piece(xa, xb, za, zb, material, cols, end=None, lift=.0012):
        zs = grooves(za, zb)
        o = glass.field(s(xa) if xa else 0, end or s(xb), t(za), t(zb), material, cols, [(z - za) / (zb - za) for z in zs], lambda i, k: lift + (.0008 if 0 < k < 5 else 0))
        finish(o, 14)
        return dimmed(o, DEEP[material])
    last = 1 - .0015 / long
    red = 1 - .0015 / long
    right = [piece(x0 + .0015, .5015, .6525, z1 - .0070, PRESSED, 11), piece(.5015, 0, .6525, z1 - .0070, AMBER, 13, last), piece(x0 + .0015, 0, z0 + .0010, .6525, TAIL, 17, red)]
    # A pale edge above the glass, the bright square of the reflector, and what lies behind the clear field.
    right.append(glass.field(.004, last, t(z1 - .0070), 1, STEEL, 17, 2, lambda i, k: .0012 - .0040 * k))
    right.append(glass.field(s(.4630), s(.5460), t(.5925), t(.6255), RED, 5, 3, lambda i, k: .0040))
    parts += both(right)
    at = on(skin, FROM_BACK)
    # Joints of the hatch: over the roof and across above the lamps.
    parts.append(gap(skin, [(x, -1.1745 + BOW_B * x * x) for x in np.linspace(-.560, .560, 25)], .0065))
    parts.append(laid(skin, FROM_BACK, [(x, .7262) for x in np.linspace(-.700, .700, 25)], .0055, TIRE, .0010))
    nor = Vector((0, -1, .28)).normalized()
    p = at(-.017, .7925, 0)
    parts += [turned([(-.004, .0190), (.0060, .0182), (.0105, .0150), (.0115, .0095), (.0085, .0085)], 24, CHROME, p, nor), turned([(.0080, .0088), (.0120, .0080), (.0125, 0)], 16, RIM, p, nor), box(p + Vector((0, -.0060, -.0190)), (.0215, .0100, .0200), CHROME, .0040, 3)]
    parts += badges.label(badges.spot(skin, FROM_BACK, (-.4800, .7640), True), .160, .0300, "RENAULT 14 TL", RIM, TRIM, .0190, .144, bold=.01)
    # The number plate on the dark panel, with its frame, and the lamps that light it from the bumper.
    *board, text = number_plate(at(0, .6530, .0085), True, TRIM, PLATE, (.500, .1000), label=PLATE_TEXT)
    parts += board + badges.marked(2)(lambda: [text])()
    # Bright pieces at the lower corners of the rear window.
    parts += both([ribbon(skin, FROM_BACK, [(.578, .9860), (.6040, .9860), (.5985, 1.0080)], .0080, RIM, .0042, step=.01)])


# --- Bumpers ---------------------------------------------------------------------------------

BEAM_F = [(.7200, 1.706), (.7160, 1.735), (.7070, 1.768), (.6930, 1.812), (.6730, 1.856), (.6420, 1.895), (.5960, 1.926), (.5300, 1.948), (.3900, 1.968), (.2000, 1.980), (0, 1.984)]
BEAM_B = [(.7880, -1.732), (.7840, -1.760), (.7690, -1.812), (.7440, -1.862), (.7080, -1.904), (.6560, -1.940), (.5700, -1.978), (.4500, -2.008), (.3300, -2.029), (.1500, -2.042), (0, -2.045)]
# (height, how far inside the plan), from the drawn-in foot up over the face to the ledge.
SECTION_F = [(.380, .150), (.352, .128), (.342, .114), (.348, .100), (.385, .066), (.428, .030), (.462, .0095), (.492, .0030), (.517, 0), (.5315, .0035), (.5395, .0130), (.5425, .0400), (.5425, .1000)]
SECTION_B = [(.420, .190), (.378, .160), (.366, .146), (.372, .128), (.402, .080), (.438, .0500), (.4490, .0440), (.4530, .0150), (.4600, .0110), (.5200, .0035), (.5540, 0), (.5660, .0040), (.5720, .0140), (.5740, .0400), (.5740, .1200)]
NUMBER = .165, .419, .205, .036      # middle, half width and half height of the number on the front bumper
CREASES = {True: (2, 11), False: (2, 5, 6, 7, 13)}


def bumper(front, level=None):
    half, prof = (BEAM_F, SECTION_F) if front else (BEAM_B, SECTION_B)
    a, b = (1.78, 1.950) if front else (1.80, 1.985)
    if level:
        half = [half[i] for i in ((0, 3, 6, 10) if level == "far" else (0, 4, 10))]
        prof = [prof[i] for i in ((0, 3, 6, 8, 11) if front else (0, 3, 8, 10, 13))]
        line = plan(half, 0)
    else:
        line = plan(half, 2)
    rows = []
    for p in line:
        k = smooth(a, b, abs(p.y))
        inward = Vector((-math.copysign(min(1, abs(p.x) / .60) * (1 - .35 * k), p.x) * (.42 + .58 * k), -math.copysign(k, p.y)))
        slant = 1 - smooth(abs(half[0][1]), abs(half[0][1]) + .15, abs(p.y))
        rows.append([Vector((p.x + inward.x * d, p.y + inward.y * d + math.copysign(slant * (z - (.540 if front else .557)) * (.17 if front else .16), p.y) , z)) for z, d in prof])
    n, m = len(rows), len(prof)
    o = solid(make("bumper", [v for r in rows for v in r], [[i * m + k, i * m + (k + 1) % m, (i + 1) * m + (k + 1) % m, (i + 1) * m + k] for i in range(n - 1) for k in range(m)] + [list(range(m)), list(range((n - 1) * m, n * m))], TRIM))
    if not level:
        finish(o, 40)
        for e in o.data.edges:
            i, k = sorted(v % m for v in e.vertices)
            if i == k and i in CREASES[front]:
                e.use_edge_sharp = True
    return o


@badges.marked(2)
def painted_number(skin):
    """In front the number is painted on the bumper itself, below the middle and nearer to the right, in a thin frame."""
    x, z, w, h = NUMBER
    line = [Vector(p) for p in ((x - w, z - h), (x + w, z - h), (x + w, z + h), (x - w, z + h))]
    frame = [laid(skin, FROM_FRONT, [a, b], .0034, PLATE, .0010, step=.03) for a, b in zip(line, line[1:] + line[:1])]
    return frame + [badges.word(badges.spot(skin, FROM_FRONT, (x, z), True), PLATE_TEXT, h * 1.48, PLATE, w * 1.84, 0, .0012, bold=.03)]


def bumpers(parts, skin):
    for front in (True, False):
        beam = bumper(front)
        parts.append(beam)
        on_, ahead = Skin(beam), 1 if front else -1
        # Rubber between bumper and body, and a bright bolt at each end.
        parts += girdle(skin, 1.700 if front else -1.735, ahead, ((.5300 if front else .5450, .0030), (.5470 if front else .5720, .0015)), TIRE)
        h = SIDE_R.shoot(on_, (1.780, .477) if front else (-1.816, .508))
        parts += both([turned([(-.002, .0100), (.0020, .0095), (.0030, .0070), (.0026, 0)], 12, RIM, h[0], h[1])])
        if front:
            parts += painted_number(on_)
    # What closes the view behind the bumpers, the tank and the engine from below, and the exhaust.
    parts += [box((0, 1.735, .435), (1.16, .20, .17), TIRE, .012, 1), box((0, -1.780, .465), (1.20, .22, .15), TIRE, .012, 1), box((0, -1.62, .345), (.86, .30, .12), TIRE, .03, 1), box((0, 1.32, .275), (.74, .46, .10), TIRE, .03, 1)]
    pipe = [Vector(p) for p in ((-.440, -1.560, .300), (-.465, -1.700, .318), (-.480, -1.780, .316), (-.490, -1.885, .306))]
    out = (pipe[-1] - pipe[-2]).normalized()
    parts += [badges.marked(1)(tube)(smooth_line(pipe, 2), .0190, PLASTIC, 12), turned([(.0010, .0185), (.0014, .0165), (.0008, 0)], 14, TIRE, pipe[-1], out)]


# --- Wheel and cabin -------------------------------------------------------------------------

def pressing():
    """The pressed disc: three large openings in which the nuts stand, and a small three-sided one in each spoke between them."""
    around = lambda line: list(line) + [(-u, r) for u, r in line[-2:0:-1]]
    large = around([(0, .1120), (17, .1120), (24.5, .1090), (27.5, .1010), (28.5, .080), (29, .0590), (24, .0480), (10, .0450), (0, .0450)])
    small = around([(0, .1110), (6, .1110), (10.5, .1080), (11, .1010), (8, .0880), (5.5, .0790), (3, .0755), (1.5, .0745), (0, .0745)])
    edge_l = around([(0, .1310), (18, .1310), (30, .1310), (40, .1310), (40, .0950), (40, .0600), (40, .0270), (15, .0270), (0, .0270)])
    edge_s = around([(0, .1310), (8, .1310), (20, .1310), (20, .0950), (20, .0600), (20, .0270), (10, .0270), (4, .0270), (0, .0270)])
    high = Curve((.027, .0400), (.045, .0405), (.080, .0385), (.110, .0370), (.122, .0335), (.131, .0260))
    verts, faces, kinds = [], [], []
    for k in range(6):
        slot, edge = (small, edge_s) if k % 2 else (large, edge_l)
        turn, start, n = 60 * k, len(verts), len(slot)
        mid = Vector((0, .0785 if not k % 2 else .0960))
        near = [(u * (1.13 if k % 2 else 1.09), mid.y + (r - mid.y) * (1.13 if k % 2 else 1.09)) for u, r in slot]
        for line, drop in ((edge, 0), (near, .0006), (slot, .0030), (slot, .0140)):
            for u, r in line:
                a = math.radians(turn + u + 90)
                verts.append((high(r) - drop + (.0016 if line is near else 0), math.cos(a) * r, math.sin(a) * r))
        for j in range(3):
            for i in range(n):
                a, b = start + j * n + i, start + j * n + (i + 1) % n
                faces.append((a, b, b + n, a + n))
                kinds.append(TRIM if j == 2 else STEEL)
    o = mesh(verts, faces, kinds)
    if sum(p.normal.x * p.area for p in o.data.polygons) < 0:
        o.data.flip_normals()
    bm = bmesh.new()
    bm.from_mesh(o.data)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
    bm.to_mesh(o.data)
    bm.free()
    return o


def wheel():
    """The silver steel wheel of the TL, with its black cap and three nuts."""
    t = .074
    tire = [(.057, .175), (.069, .193), (t, .218), (.070, .248), (.056, .267), (.028, RADIUS), (.024, .2685), (.019, RADIUS)]
    parts = [spin([(x, r, TIRE if i else None) for i, (x, r) in enumerate(tire + [(-x, r) for x, r in tire[::-1]])], 28), pressing(),
             spin([(.0160, 0, None), (.0160, .0660, TRIM), (.0200, .1000, TRIM), (.0200, .1290, TIRE)], 18),
             spin([(.0505, 0, None), (.0505, .0190, TRIM), (.0485, .0245, TRIM), (.0380, .0285, TRIM)], 20),
             spin([(.0260, .1310, None), (.0120, .1420, STEEL), (.0130, .1490, STEEL), (.0480, .1560, STEEL), (.0560, .1610, STEEL), (.0590, .1690, STEEL), (.0640, .1735, RIM), (.0630, .1775, RIM), (.0570, .1790, RIM),
                   (-.060, .178, TRIM), (-.060, 0, TRIM)], 28)]
    for k in range(3):
        a = math.radians(120 * k + 90)
        parts.append(turned([(-.004, .0098), (.0200, .0092), (.0225, .0060), (.0225, 0)], 6, RIM, (.0165, math.cos(a) * .0560, math.sin(a) * .0560), (1, 0, 0)))
    for o in parts:
        finish(o, 34)
    return join("wheel", parts)


def interior(parts, skin):
    cabin(parts, SEAT_AT, [-.20, math.pi + .20], .330, .880, .655, shelf=(-1.33, .915, .40), pod=.235, pleats=6)
    CAR.beside_wheels(parts)
    parts += looking_glass(.165, 1.245, (0, 1.322))


def filler(skin):
    """The round black cap on the right rear wing, with ribs across it."""
    at_, nor, _ = SIDE_R.shoot(skin, (-1.537, .644))
    out = [turned([(-.004, .0480), (.0050, .0480), (.0080, .0455), (.0070, .0425), (.0052, .0410)], 32, TRIM, at_, nor), turned([(.0050, .0420), (.0060, .0400), (.0060, 0)], 32, TRIM, at_, nor), turned([(.0050, .0165), (.0125, .0155), (.0135, .0120), (.0125, 0)], 20, TRIM, at_, nor)]
    up = nor.cross(Vector((0, 1, 0))).normalized()
    along = up.cross(nor).normalized()
    ribs = []
    for v in (-.0290, -.0205, -.0120, .0120, .0205, .0290):
        h = math.sqrt(.0400 ** 2 - v * v) - .001
        ribs.append(sheet([[at_ + along * u + up * (v + w_) + nor * d for w_, d in ((-.0022, .0058), (-.0010, .0092), (.0010, .0092), (.0022, .0058))] for u in (-h, h)], TRIM, -nor))
    return out + badges.marked(2)(lambda: ribs)()


# --- From afar -------------------------------------------------------------------------------

ROUGH_F = [(.900, .215), (.915, .400), (1.013, .581), (1.180, .650), (1.330, .648), (1.480, .575), (1.575, .435), (1.580, .215)]
ROUGH_B = [(-.926, .215), (-.945, .390), (-1.040, .522), (-1.200, .590), (-1.350, .583), (-1.480, .522), (-1.548, .400), (-1.535, .215)]


def lifted(parts):
    """Heights were measured from a line a little above the road."""
    for o in parts:
        for v in o.data.vertices:
            v.co.z += UP(v.co.y)
        o.data.update()
    return parts


def traffic(level):
    far = level == "far"
    stations = [REAR, -1.925, -1.83, -1.53, -1.23, -1.10, -.92, -.30, .26, .92, 1.58, 1.80, 1.90, FRONT] if far else [REAR, -1.91, -1.53, -1.20, -.92, .15, .92, 1.58, 1.88, FRONT]
    k, arches = 3 if far else 6, [ROUGH_F, ROUGH_B] if far else [a[:1] + a[2:6] + a[7:] for a in (ROUGH_F, ROUGH_B)]
    arches = [[p for p in a[:-1] for _ in range(k)] + a[-1:] for a in arches]
    few = [[p[:2] for p in line] for line in PANES]
    glass = [[few[0][i] for i in (0, 3, 4, 8, 11)], [few[1][i] for i in (0, 1, 4, 5)], [few[2][i] for i in (0, 1, 4, 7)]]
    parts, hull = light(COACH, level, stations, arches, [], ((FROM_FRONT, GLASS_AT.outline(.024)), (FROM_BACK, REAR_GLASS)), CAR.inner + .01, .322)
    band = [BLACK_BAND[i] for i in ((0, 2, 5, 7, 8, 13, 17, 21, 24, 28) if far else (0, 7, 8, 13, 20, 24, 28))]
    parts += both([decal(hull, SIDE_R, band, SATIN, .006)] + [decal(hull, SIDE_R, p, GLASS, .010) for p in glass])
    z0, z1 = BAND
    parts += [decal(hull, FROM_FRONT, box_of(-.352, .352, z0, z1), TRIM, .004), decal(hull, FROM_BACK, box_of(-.345, .345, .560, .7255), TRIM, .004)]
    right = [decal(hull, FROM_FRONT, [(.358, z0 + .006), (.608, z0 + .006), (.584, z1 - .004), (.358, z1 - .004)], LAMP, .006), decal(hull, FROM_FRONT, [(.614, .574), (.667, .574), (.645, .735), (.590, .735)], AMBER, .006),
             decal(hull, SIDE_R, [(1.90, .574), (1.90, .735), (1.796, .735), (1.796, .574)], AMBER, .004), decal(hull, SIDE_R, box_of(-1.95, -1.818, .575, .650), TAIL, .004), decal(hull, SIDE_R, box_of(-1.95, -1.818, .652, .724), AMBER, .004),
             decal(hull, FROM_BACK, box_of(.356, .502, .652, .724), PRESSED, .006), decal(hull, FROM_BACK, box_of(.502, .700, .652, .724), AMBER, .006), decal(hull, FROM_BACK, box_of(.356, .700, .575, .652), TAIL, .006)]
    parts += both(right)
    if not far:         # it casts the shadow of the near car as well: across the waist of the flank its long faces would lie outside the real skin, and shade it in patches
        for o in parts:
            for v in (o.data.vertices if o else ()):
                v.co.x *= .985
    return lifted([o for o in parts if o] + [bumper(True, level), bumper(False, level), box((0, at_back(), .653), (.50, .012, .100), TRIM)])


def at_back():
    return REAR - .008


def build():
    parts, panes = [], []
    skin = CAR.shell(parts, panes, bays, [(TIRE, lambda c, n, z: z < .3235 and -.96 < c.y < .93)], colours)
    screen = skin
    parts += both(sides(skin) + rails(skin) + mirrors(skin)) + lid(skin, screen) + filler(skin)
    face(parts, skin)
    tail(parts, skin)
    bumpers(parts, skin)
    interior(parts, skin)
    lifted(parts + panes)
    return done(parts, panes, wheel())


if __name__ == "__main__":
    run(Spec("renault14", AXLE, RADIUS, .145, TRACK, .176, lambda p: True, lift=.016, far_only=traffic, disc=STEEL, far_glass=False), build)
