"""Citroen Ami 8 of 1977: the saloon with the flat twin of the 2CV under a sloping back. Run as in carkit.py.

Measured in nine photos at once, one car of them from Paris. What makes the shape: oval chrome lamps under two brows with the bonnet dipping between them, a grille like a flat smile,
a sunken panel along the whole flank from the front wing to the tail lamps, a skirt that hides half of the rear wheels, a roof with a drip rail that runs down the fastback, and a boot
lid that lies deeper than the two wings beside it.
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
from talbot1308 import LIP, gap, hair, reflector, swab, web

AXLE, TRACK, RADIUS = 1.200, (.630, .610), .300
FRONT, REAR = 1.843, -1.890
SEAT_AT = (.310, -.120, .500)
PLATE_TEXT = "308 BQC 75"

# How far the nose bends back towards its corners, and how far face and tail lean back by the height. Beside the middle the face reaches up higher, to the brows over the lamps.
# The rim of the lamp's bowl was traced in four photos and solved as a line in space: past the grille the face runs almost straight across, and turns the corner only outside the bowl.
BOW = Curve((0, 0), (.20, .003), (.25, .005), (.30, .0095), (.33, .0145), (.365, .0235), (.395, .0310), (.432, .0400), (.468, .0470), (.511, .0545), (.553, .0605), (.60, .0650), (.65, .0665), (.70, .0680), (.76, .0710))
LEAN_F = Curve((.34, .040), (.40, .020), (.45, .009), (.48, .003), (.51, 0), (.62, 0), (.64, .001), (.66, .007), (.675, .018), (.69, .036), (.70, .051), (.717, .082), (.735, .118), (.80, .20))
# Below the lamps the face draws back towards its ends, and the corner of the wing with it.
LEAN_O = Curve((.30, .122), (.34, .112), (.389, .096), (.43, .079), (.467, .067), (.50, .059), (.539, .047), (.57, .027), (.595, .008), (.615, .002), (.63, 0))
LEAN_C = Curve((.30, .135), (.34, .118), (.389, .096), (.43, .076), (.467, .060), (.50, .047), (.539, .034), (.577, .022), (.615, .011), (.65, .003), (.69, 0))
LEAN_B = Curve((.44, .080), (.48, .058), (.515, .042), (.548, .020), (.575, .006), (.604, 0), (.757, 0), (.80, .004), (.84, .009), (.86, .0125), (.90, .0225), (.95, .032))
LIFT = Curve((0, 0), (.10, .006), (.20, .024), (.28, .046), (.32, .058), (.36, .078), (.41, .094), (.45, .103), (.50, .110), (.54, .116), (.60, .118), (.65, .105), (.68, .080), (.72, .040), (.76, .020))

# Heights along the middle: the boot lid, the rear window, the roof. Then the bonnet: its joint at the sides, the edge of its raised middle, and its middle.
CENTRE = Curve((-1.72, .987), (-1.655, 1.031), (-1.50, 1.1445), (-1.35, 1.2545), (-1.25, 1.327), (-1.20, 1.3615), (-1.16, 1.3880), (-1.11, 1.4150), (-1.06, 1.4360), (-1.0, 1.4520), (-.90, 1.4650), (-.75, 1.4720), (-.60, 1.4700), (-.40, 1.4630), (-.19, 1.4500), (.05, 1.4360), (.21, 1.4220), (.32, 1.4040), (.38, 1.3880), (.42, 1.3680), (.44, 1.3560), (.80, .930))
JOINT = Curve((.76, .9140), (.90, .9060), (1.06, .8950), (1.20, .8850), (1.33, .8765), (1.45, .8665), (1.57, .8510), (1.66, .8340), (1.72, .8165), (1.7495, .8020), (1.775, .7900), (1.80, .780))
JOINT_X = Curve((.76, .592), (1.0, .592), (1.20, .588), (1.35, .579), (1.50, .565), (1.65, .544), (1.745, .529), (1.78, .524))
RIDGE = Curve((.76, .9300), (1.0, .9290), (1.15, .9210), (1.30, .9080), (1.43, .8930), (1.55, .8730), (1.65, .8390), (1.72, .8140), (1.7495, .8035), (1.775, .7925), (1.80, .782))
MIDDLE = Curve((.76, .9320), (1.0, .9290), (1.15, .9180), (1.30, .8960), (1.45, .8620), (1.58, .8170), (1.68, .7680), (1.74, .7340), (1.77, .7170), (1.80, .702))
FOLD = Curve((.76, .275), (1.76, .390))

# The flank by the place along the car: its lower edge, the lower crease and the rib, between which the panel is sunken, the edge of the shoulder, the window sills and the drip rail.
BOTTOM = Curve((-1.89, .500), (-1.72, .498), (-1.649, .490), (-1.54, .472), (-1.44, .455), (-1.139, .407), (-.868, .386), (-.50, .368), (-.154, .352), (.05, .338), (.40, .320), (.717, .309), (.80, .312), (.90, .318), (1.55, .335), (1.62, .350), (1.70, .345), (1.86, .335))
LOW = Curve((-1.89, .665), (-1.86, .655), (-1.771, .628), (-1.623, .592), (-1.451, .562), (-1.20, .538), (-.877, .516), (-.50, .496), (-.142, .478), (.064, .471), (.473, .462), (.816, .460), (1.0, .458), (1.20, .464), (1.35, .480), (1.45, .500), (1.517, .521), (1.585, .555), (1.657, .590), (1.70, .612), (1.80, .650))
RIB = Curve((-1.89, .790), (-1.774, .785), (-1.40, .765), (-.978, .741), (-.50, .728), (-.15, .717), (.20, .709), (.471, .699), (.763, .684), (1.0, .690), (1.40, .706), (1.70, .722), (1.80, .728))
SHOULDER = Curve((-1.89, .812), (-1.70, .813), (-1.0, .814), (-.40, .814), (0, .811), (.60, .811), (1.0, .812), (1.40, .806), (1.65, .799), (1.74, .789), (1.80, .780))
SILL = Curve((-1.89, .822), (-1.88, .842), (-1.87, .866), (-1.855, .888), (-1.84, .897), (-1.81, .908), (-1.75, .936), (-1.65, .964), (-1.55, .973), (-1.30, .977), (-1.02, .975), (-.60, .971), (-.226, .964), (.02, .957), (.437, .936), (.62, .924), (.70, .916), (.80, .895), (1.0, .870), (1.20, .853), (1.40, .838), (1.60, .823), (1.70, .8105), (1.755, .7985), (1.80, .790))
RAIL = Curve((-1.90, .855), (-1.78, .937), (-1.65, 1.026), (-1.50, 1.134), (-1.35, 1.234), (-1.20, 1.328), (-1.15, 1.357), (-1.10, 1.3800), (-1.05, 1.3940), (-1.0, 1.4010), (-.85, 1.4050), (-.50, 1.3960), (-.20, 1.3800), (.10, 1.3680), (.30, 1.3600), (.45, 1.3560))
EDGE = Curve((-1.895, .820), (-1.878, .856), (-1.870, .882), (-1.855, .904), (-1.84, .912), (-1.81, .925), *((y, RAIL(y) + .014) for y in (-1.76, -1.65, -1.50, -1.35, -1.20, -1.15, -1.10, -1.05, -1.0, -.85, -.50, -.20, .10, .22)), (.28, 1.366), (.33, 1.325), (.40, 1.236), (.50, 1.110), (.60, .985), (.66, .937), (.70, .925), (.76, .912), *((y, JOINT(y) - .003) for y in (.90, 1.20, 1.45, 1.57, 1.66, 1.72, 1.75)), (1.80, .782))
# Half widths of these lines.
TAPER_F = Curve((1.30, 0), (1.42, .002), (1.50, .005), (1.60, .012), (1.66, .021), (1.70, .031), (1.735, .0445), (1.755, .055), (1.768, .064), (1.776, .073), (1.781, .087), (1.785, .110), (1.790, .150), (1.80, .22), (1.86, .30))
TAPER_B = Curve((-1.892, .220), (-1.889, .196), (-1.880, .162), (-1.865, .135), (-1.845, .109), (-1.81, .077), (-1.75, .046), (-1.68, .026), (-1.55, .009), (-1.40, .001), (-1.30, 0))
taper = lambda y, z: TAPER_F(y + LEAN_C(z)) if y > 1.20 else TAPER_B(y) if y < -1.30 else 0      # in front the corner leans back towards the bumper
FOOT_X = lambda y: float(np.interp(y, [-1.89, -1.4, -.86, -.15, .70, 1.0, 1.6, 1.8], [.735, .735, .722, .738, .704, .708, .728, .732])) - taper(y, BOTTOM(y) + .02)
LOW_X = lambda y: float(np.interp(y, [-1.89, -1.4, -.86, -.15, .70, 1.0, 1.3, 1.8], [.752, .752, .754, .758, .749, .748, .750, .750])) - taper(y, LOW(y))
RIB_X = lambda y: float(np.interp(y, [-1.89, -1.4, -.95, -.15, .70, 1.0, 1.3, 1.8], [.752, .752, .752, .760, .754, .746, .742, .742])) - taper(y, RIB(y)) * .97
SHOULDER_X = Curve((-1.89, .555), (-1.88, .583), (-1.865, .605), (-1.845, .630), (-1.81, .660), (-1.75, .694), (-1.68, .714), (-1.55, .728), (-1.40, .733), (-1.0, .732), (-.20, .732), (.20, .726), (.60, .717), (.90, .705), (1.10, .694), (1.35, .682), (1.55, .674), (1.65, .678), (1.70, .674), (1.73, .663), (1.7475, .643), (1.760, .622), (1.770, .598), (1.778, .565), (1.80, .50))
SILL_X = Curve((-1.89, .548), (-1.80, .546), (-1.65, .544), (-1.30, .578), (-1.02, .606), (-.60, .622), (-.226, .628), (.20, .622), (.62, .611), (.70, .615), (.80, .634), (1.0, .646), (1.20, .645), (1.40, .634), (1.55, .625), (1.65, .620), (1.72, .610), (1.75, .585), (1.765, .555), (1.80, .50))
HANDLES = (-.0990, .8680), (-.9250, .8720)
RAIL_X = .5450

GLASS_AT = Windscreen((.481, .345, 1.331, .095, .014), (.552, .612, .968, .072, .010), (.595, .782, .012), ((.604, .935), (.522, 1.345)), .030, (.045, .055), .020, reach=1.05)

forward = lambda s: smooth(1.30, FRONT, s)
nose, stern = lambda s: smooth(1.48, FRONT, s), lambda s: smooth(REAR + .22, REAR, s)


def leaning(x, z):
    """How far the face lies behind its foremost point."""
    a = abs(x)
    return LEAN_F(z - LIFT(a)) * (1 - .35 * smooth(.20, .40, a)) + smooth(.26, .66, a) * LEAN_O(z)


def back(x, z, s):
    return (forward(s) * BOW(abs(x)) + nose(s) * leaning(x, z) if s > 1.30 else 0) - (stern(s) * LEAN_B(z) if s < REAR + .22 else 0)


def placed(z_of, x_of):
    """The measured lines say how high and how far out something lies at a place along the car. The stations of the mesh are bent at both ends and along the screen: this finds the
    place where each of them meets the line. Returns both as functions of the station."""
    @lru_cache(None)
    def place(s):
        lo, hi = -2.2, 2.2
        for _ in range(40):
            y = (lo + hi) / 2
            x, z = x_of(y), z_of(y)
            if y + back(x, z, s) + GLASS_AT.swept(x, s) * smooth(*GLASS_AT.level, z) < s:
                lo = y
            else:
                hi = y
        return lo
    return lambda s: z_of(place(s)), lambda s: x_of(place(s))


def row(z_of, x_of, n, **how):
    return Line(*placed(z_of, x_of), n, **how)


SUNK = .0085
sunken = lambda z_of: lambda y: SUNK * smooth(.770 + (.687 - z_of(y)) * .33, .748 + (.687 - z_of(y)) * .33, y) * smooth(-1.872, -1.850, y)      # the panel ends in a slanted edge ahead of the front door
wing = lambda y: smooth(.68, .78, y)
high = lambda y: EDGE(y) - SILL(y)
pane_x = lambda z, y: SILL_X(y) - .004 - (z - SILL(y)) * .25
over = lambda t: lambda y: SHOULDER(y) + (SILL(y) - SHOULDER(y)) * t
over_x = lambda t: lambda y: SHOULDER_X(y) + (SILL_X(y) - SHOULDER_X(y)) * t + .010 * 4 * t * (1 - t)
wing_x = lambda t: lambda y: SILL_X(y) + (JOINT_X(y) + .012 - SILL_X(y)) * t + .004 * 4 * t * (1 - t)
cabin_edge = lambda y: RAIL_X - .022 * smooth(-1.76, -1.84, y)


def above(z_of, x_of, t):
    """A line between sill and edge: x_of(z, y) beside the windows, and the share t of the way over the front wing."""
    return z_of, lambda y: (x_of(z_of(y), y) if wing(y) < 1 else 0) * (1 - wing(y)) + (wing_x(t)(y) if wing(y) > 0 else 0) * wing(y)


frame_z = lambda y: SILL(y) + high(y) - min(.062, .55 * high(y))
flare_z = lambda y: EDGE(y) - min(.018, .25 * high(y))
flared = lambda z, y: pane_x(z, y) * smooth(.12, .42, y) + cabin_edge(y) * (1 - smooth(.12, .42, y))
LINES = [row(BOTTOM, lambda y: FOOT_X(y) - .030, 1), row(lambda y: BOTTOM(y) + .012, lambda y: FOOT_X(y) - .008, 1), row(lambda y: BOTTOM(y) + .035, FOOT_X, 2), row(lambda y: LOW(y) - .024, lambda y: LOW_X(y) - .0050, 1),
         row(LOW, LOW_X, 1, crease=True), row(lambda y: LOW(y) + .010, lambda y: LOW_X(y) - sunken(LOW)(y), 4, crease=True, fine=True), row(lambda y: RIB(y) - .0085, lambda y: RIB_X(y) - sunken(RIB)(y), 1, crease=True, fine=True), row(RIB, RIB_X, 3, crease=True),
         row(SHOULDER, SHOULDER_X, 2), row(over(.5), over_x(.5), 2), row(SILL, SILL_X, 1, crease=True), row(*above(lambda y: SILL(y) + (frame_z(y) - SILL(y)) * .5, pane_x, .35), 2), row(*above(frame_z, pane_x, .7), 1, crease=True),
         row(*above(flare_z, flared, .9), 1, crease=True), row(*above(EDGE, flared, 1), 1), row(*above(lambda y: EDGE(y) + .10, lambda z, y: flared(z, y) - .02, 2), 1)]


def over_bonnet(a, y):
    xf, xj = FOLD(y), JOINT_X(y)
    ridge, mid, side = RIDGE(y), MIDDLE(y), JOINT(y)
    if a > xf:
        t = min((a - xf) / (xj - xf), 1.4)
        z = ridge + (side - ridge) * t ** 1.5
    else:
        z = mid + (ridge - mid) * (a / xf) ** 2
    # the fold itself is round
    r = .045
    if abs(a - xf) < r:
        lo, hi = xf - r, xf + r
        z0, z1 = mid + (ridge - mid) * (lo / xf) ** 2, ridge + (side - ridge) * (r / (xj - xf)) ** 1.5
        g0, g1 = 2 * (ridge - mid) * lo / xf ** 2, (side - ridge) * 1.5 * (r / (xj - xf)) ** .5 / (xj - xf)
        t = (a - lo) / (2 * r)
        z = (1 + 2 * t) * (1 - t) ** 2 * z0 + t * (1 - t) ** 2 * g0 * 2 * r + t * t * (3 - 2 * t) * z1 + t * t * (t - 1) * g1 * 2 * r
    return z


def over_roof(a, y):
    """The roof is crowned; along the fastback the pane is flat and the pillars beside it bend over the edge."""
    if y < -1.72:
        return EDGE(y)
    t = min(a / cabin_edge(y), 1.08)
    slope = smooth(-1.02, -1.22, y)
    shape = t ** 2.5 * (1 - slope) + smooth(.84, .985, t) * slope
    return CENTRE(y) + (min(EDGE(y), CENTRE(y) + .04) - CENTRE(y)) * shape if y < .26 else CENTRE(y) - .046 * (a / .53) ** 2.5


def top(x, s):
    a, y, z = min(abs(x), .80), s, .80 if s > 0 else .86
    for _ in range(14 if s > 1.30 or s < REAR + .22 else 1):
        y = s - back(a, z, s)
        z = over_bonnet(a, y) if s > .60 else over_roof(a, y)
    return z


def corner(s):
    slope, bonnet, fin = smooth(-1.02, -1.20, s), smooth(.78, .95, s), smooth(-1.70, -1.80, s)
    return .055 - .028 * slope - .037 * bonnet - .008 * fin, .030 - .010 * slope - .018 * bonnet - .004 * fin


def warp(x, y, z):
    return x, y - back(x, z, y), z


def across(s):
    """Columns of the top, closer together at the fold of the bonnet and beside the rear window."""
    if s > .90:
        return [0, .05, .11, .17, .22, .27, .32, .38, .46, .56, .67, .78, .89, 1]
    return [0, .035, .07, .105, .14, .18, .23, .30, .40, .52, .64, .76, .88, 1]


arc = 1 - np.sin(np.linspace(0, math.pi / 2, 13))
STATIONS = sorted([*(REAR + .150 * arc), *np.linspace(-1.71, -1.22, 17), *np.linspace(-1.19, -.98, 9), *np.linspace(-.90, .06, 12), *np.linspace(.12, .72, 18), .748, .760, .772, .784, .796, .808, .820, .832, .846, *np.linspace(.88, 1.60, 18), *(FRONT - .220 * arc), 1.791, 1.806, 1.817])
COACH = Coach(STATIONS, LINES, top, corner, across, warp, .006, .008, screen=GLASS_AT)
COACH.valley, COACH.drape = "level", 5
COACH.cols = {None: (9, [.13, .26, .37, .46, .54, .62, .71, .80, .88, .95, 1]), "far": (0, [.62, 1]), "tiny": (0, 1)}

ARCH_F = smooth_line([(.795, .215), (.800, .324), (.844, .358), (.863, .397), (.899, .462), (.945, .528), (.999, .588), (1.063, .630), (1.135, .662), (1.208, .671), (1.280, .671), (1.352, .657), (1.406, .632), (1.470, .581), (1.526, .519), (1.565, .443), (1.603, .372), (1.612, .215)], 3)
SKIRT = [Vector(p) for p in ((-.905, .150), (-.908, .386), (-1.00, .396), (-1.10, .408), (-1.20, .421), (-1.30, .437), (-1.40, .453), (-1.485, .468), (-1.500, .150))]      # the rear wheels stand behind the flank: only its lower edge is cut
WELL = smooth_line([(-.880, .150), (-.886, .40), (-.960, .555), (-1.080, .635), (-1.200, .650), (-1.320, .635), (-1.440, .555), (-1.514, .40), (-1.520, .150)], 3)
PANES = [[(.565, .912, .012), (.479, 1.016), (.395, 1.131), (.311, 1.243), (.257, 1.286, .03), (.205, 1.300), (.0, 1.307), (-.150, 1.312), (-.297, 1.312, .010), (-.247, 1.130), (-.200, .975, .008), (.20, .953)],
         [(-.389, 1.318, .010), (-.660, 1.319), (-.949, 1.318, .010), (-.978, 1.120), (-.996, .981, .008), (-.62, .979), (-.273, .972, .008), (-.330, 1.150)],
         [(-1.010, 1.316, .010), (-1.050, 1.308, .02), (-1.105, 1.288), (-1.199, 1.246), (-1.345, 1.153), (-1.470, 1.070), (-1.600, .982, .006), (-1.30, .986), (-1.056, .984, .008), (-1.034, 1.150)]]
REAR_GLASS = mirror_x([(0, 1.3920, .5), (.25, 1.3890, .3), (.4460, 1.3540, .045), (.4920, 1.0360, .012), (.25, 1.0340, .3), (0, 1.0330, .5)])


class Hidden(Family):
    """The rear wheels turn behind the flank, so the wells reach up further inside than the edge of the skirt."""

    def space(self, arch=None):
        return super().space(WELL)


CAR = Hidden(COACH, (ARCH_F, SKIRT), PANES, GLASS_AT.outline(), REAR_GLASS, (-1.60, .70, .300, (-.900, .690)), .46, None, (.012, .030, .026), (None, .0075, None), .012, .05, lip=(.0030, .012), lips=(PAINT, None), rubber=(TIRE, TIRE), under=-.92)
# The boot lid from its joint below the rear window down to its lower edge, as (place, height, half width), and the joints of the doors.
LID = [(-1.6765, 1.0095, .4640), (-1.720, .9760, .4800), (-1.765, .9370, .4960), (-1.800, .8960, .5140), (-1.822, .8620, .5160), (-1.840, .8250, .5130), (-1.8530, .7830, .5070), (-1.8630, .7300, .4980), (-1.8710, .6600, .4840), (-1.8755, .5950, .4720), (-1.8770, .5400, .4620)]
CORNER = Frame((2, 2, 0), (-.7071, .7071, 0), (-.7071, -.7071, 0))      # a drawing board that sees the face and the flank alike
NOSE_JOINT = [(.5400, 1.7490, .8018), (.5685, 1.7500, .7973), (.6012, 1.7498, .7922), (.6322, 1.7485, .7845), (.6575, 1.7463, .7723), (.6748, 1.7432, .7542), (.6880, 1.7396, .7321), (.6970, 1.7358, .7077), (.7010, 1.7305, .6791), (.7020, 1.7240, .6447), (.7010, 1.7165, .6072), (.6980, 1.7085, .5697), (.6950, 1.6990, .5340), (.6930, 1.6875, .5003),
              (.6910, 1.6740, .4668), (.6890, 1.6572, .4306), (.6870, 1.6364, .3891)]
FRONT_JOINT = [(.629, .920), (.660, .878), (.689, .834), (.720, .754), (.733, .680), (.735, .583), (.729, .486), (.721, .414), (.715, .322)]
MIDDLE_JOINT = [(-.231, .962), (-.227, .926), (-.186, .816), (-.154, .718), (-.140, .623), (-.138, .533), (-.142, .478), (-.150, .362)]
REAR_JOINT = [(-1.024, .974), (-1.047, .937), (-1.037, .890), (-1.015, .812), (-.980, .742), (-.933, .684), (-.896, .603), (-.877, .518), (-.866, .398)]
# Outlines of a lamp's chrome bowl and of its glass, and of the grille, from the front.
BOWL = [(.6724, .6926), (.6696, .7134), (.6617, .7326), (.6452, .7489), (.6242, .7615), (.6030, .7690), (.5727, .7738), (.5364, .7769), (.4940, .7788), (.4516, .7788), (.4092, .7770), (.3849, .7710), (.3604, .7580), (.3390, .7378), (.3221, .7140), (.3083, .6861),
        (.3016, .6640), (.3051, .6544), (.3201, .6396), (.3442, .6251), (.3653, .6167), (.3955, .6082), (.4318, .6017), (.4682, .5995), (.5107, .5984), (.5532, .5995), (.5897, .6021), (.6140, .6070), (.6352, .6183), (.6504, .6332), (.6625, .6496), (.6701, .6719)]
BOWL = [(x - .0045 * smooth(.60, .66, x), z) for x, z in BOWL]
LENS = [(.6200, .6395, .022), (.6225, .7535, .022), (.3965, .7535, .022), (.3985, .6385, .022)]
GRILLE = mirror_x([(0, .6360), (.100, .6355), (.190, .6330), (.235, .6285), (.262, .6180), (.295, .5970), (.322, .5670), (.340, .5400), (.352, .5170), (.351, .5030), (.338, .4900), (.300, .4850), (.190, .4760), (.100, .4715), (0, .4700)])
TAIL_JOINT = [(-1.800, .905), (-1.806, .877), (-1.820, .835), (-1.8260, .810), (-1.822, .783), (-1.806, .727), (-1.797, .689), (-1.791, .656), (-1.788, .600), (-1.790, .510)]      # only one of the photographed cars shows it, the one from Paris
CAP = (-1.7140, .8710)


def crisp(hull):
    """The rib and the lower crease are narrow steps between broad panels, which would decide how they are shaded: they would not be seen. Each face there gets its own light."""
    me = hull.data
    normals = [Vector(n.vector) for n in me.corner_normals]
    near, around_ = set(), {}
    for p in me.polygons:
        c = p.center
        if abs(c.x) > .56 and -1.86 < c.y < .86 and p.material_index == 0 and min(abs(c.z - LOW(c.y) - .005), abs(c.z - RIB(c.y) + .004)) < .007:
            near.update(p.vertices)
    for p in me.polygons:
        for v in p.vertices:
            if v in near:
                around_.setdefault(v, []).append(p)
    for p in me.polygons:
        if p.material_index == 0:
            for li, v in zip(p.loop_indices, p.vertices):
                if v in near:
                    normals[li] = sum((q.normal * q.area for q in around_[v] if q.normal.dot(p.normal) > .975), Vector()).normalized()
    me.normals_split_custom_set([tuple(n) for n in normals])


def cups():
    """The openings in the chrome plates of the door handles."""
    return [[Vector((y + a, z + b)) for a, b in ((.0310, .0170), (-.0480, .0180), (-.0550, -.0185), (.0260, -.0185))] for y, z in HANDLES]


def lid_tool():
    """What stands above the boot lid between the two wings: taking it away leaves the lid."""
    cols, verts, faces = [-1, -.996, -.90, -.6, -.3, 0, .3, .6, .90, .996, 1], [], []
    line = [(-1.6740, 1.0150, .4636)] + LID
    fine = smooth_line([Vector(p) for p in line[1:]], 3)
    pts = [Vector(line[0])] + fine
    for p in pts:
        verts += [(p.z * c, p.x, p.y) for c in cols]
    n, m = len(cols), len(pts)
    outer = [(-1.6740, 1.30)] + [(-2.20, 1.30 - .765 * i / (m - 2)) for i in range(m - 1)]
    for (y, z), p in zip(outer, pts):
        verts += [(p.z * c, y, z) for c in cols]
    at_ = lambda layer, i, k: layer * m * n + i * n + k
    for i in range(m - 1):
        for k in range(n - 1):
            faces.append((at_(0, i, k), at_(0, i, k + 1), at_(0, i + 1, k + 1), at_(0, i + 1, k)))
            faces.append((at_(1, i, k), at_(1, i + 1, k), at_(1, i + 1, k + 1), at_(1, i, k + 1)))
        for k in (0, n - 1):
            faces.append((at_(0, i, k), at_(0, i + 1, k), at_(1, i + 1, k), at_(1, i, k)))
    for i in (0, m - 1):
        for k in range(n - 1):
            faces.append((at_(0, i, k), at_(0, i, k + 1), at_(1, i, k + 1), at_(1, i, k)))
    return solid(make("cut", verts, faces, PAINT))


def bays(skin):
    out = [lid_tool()]
    out += both([pocket(skin, FROM_FRONT, badges.grown([Vector(p) for p in BOWL], -.0040), .125, TIRE, .05, inner=False)])
    out.append(pocket(skin, FROM_FRONT, badges.grown([Vector(p) for p in GRILLE], -.0040), .026, TIRE, .05))
    for line in cups():
        out += both([pocket(skin, SIDE_R, line, .013, TIRE, .02, draft=.002, lift=.002)])
    out.append(pocket(skin, SIDE_R, [(CAP[0] + .0440 * math.cos(a), CAP[1] + .0010 + .0370 * math.sin(a)) for a in np.linspace(0, math.tau, 24, endpoint=False)], .030, TIRE, .05, inner=False))
    return out + [prism(WELL, "x", s * .44, s * .728, TRIM) for s in SIDES]


# --- Sides -----------------------------------------------------------------------------------

def visor(skin):
    """The front edge of the roof, which stands out over the windscreen like the peak of a cap."""
    rows = []
    for x in [s * v for s, vs in ((-1, (.524, .522, .515, .500, .44, .36, .27, .18, .09)), (1, (0, .09, .18, .27, .36, .44, .500, .515, .522, .524))) for v in vs]:
        y = .4300 - .0750 * (abs(x) / .52) ** 2 - .022 * smooth(.495, .524, abs(x)) ** 2
        a, b = (FROM_TOP.shoot(skin, (min(abs(x), .515) * (1 if x > 0 else -1), y - d))[0] for d in (.050, .018))
        a.x = b.x = x
        rows.append([a + Vector((0, 0, .0005)), b + Vector((0, .002, .0030)), Vector((x, y + .0010, 1.3755)), Vector((x, y + .0060, 1.3700)), Vector((x, y + .0055, 1.3625)), Vector((x, y - .0020, 1.3590)), Vector((x, y - .040, 1.3570))])
    o = sheet(rows, PAINT, (0, -1, -.4))
    o.data.materials.append(mat(TIRE))
    for i, f in enumerate(o.data.polygons):
        if i % 6 == 5:
            f.material_index = 1
    finish(o, 40)
    return [o]


def rails(skin):
    """The bright drip rail along the edge of the roof, which runs down beside the rear window as far as the wing."""
    ys = [.352, .30, .20, .05, -.20, -.50, -.80, -.95, -1.02, -1.07, -1.11, -1.15, -1.20, -1.28, -1.40, -1.55, -1.68, -1.755, -1.790]
    rows = []
    for i, y in enumerate(ys):
        a, b = ys[max(i - 1, 0)], ys[min(i + 1, len(ys) - 1)]
        t = Vector((0, a - b, RAIL(a) - RAIL(b))).normalized()
        up, m = Vector((0, -t.z, t.y)), Vector((0, y, RAIL(y) + .0060))
        x = cabin_edge(y) + .0110 - .004 * smooth(-1.70, -1.79, y) - .0320 * smooth(.08, .36, y)
        rows.append([m + up * u + Vector((v, 0, 0)) for u, v in ((.0100, x - .0180), (.0085, x - .0030), (.0060, x), (-.0050, x), (-.0075, x - .0030), (-.0080, x - .0260))])
    o = sheet(rows, RIM, (-1, 0, -.2))
    finish(o, 40)
    return [o]


def handle(skin, y, z):
    """A chrome plate with an opening in its rear half, and in that the pull, under which the fingers go."""
    at = on(skin, SIDE_R)
    outer = rounded([(y + a, z + b, .008) for a, b in ((.0560, .0265), (-.0520, .0275), (-.0620, -.0260), (.0460, -.0265))], .008, 3)
    inner = [cup for cup in cups() if abs(cup[0].x - y) < .1][0]
    mid = sum(inner, Vector((0, 0))) / 4

    def onto(p):
        """Where the way from the middle to p leaves the opening."""
        e, best = p - mid, 1
        for a, b in zip(inner, inner[1:] + inner[:1]):
            k = e.cross(b - a)
            if abs(k) > 1e-9:
                t, u = (a - mid).cross(b - a) / k, (a - mid).cross(e) / k
                if 0 < t < best and -1e-6 <= u <= 1 + 1e-6:
                    best = t
        return mid + e * best
    rows = [[at(*p, -.0010), at(*p.lerp(onto(p), .06), .0040), at(*onto(p).lerp(p, .08), .0050), at(*onto(p), .0030), at(*onto(p), -.0110)] for p in outer]
    plate_ = sheet(rows + rows[:1], CHROME, SIDE_R.d)
    finish(plate_, 30)
    a, b, c, d = inner
    pull_ = sheet([[at(*p.lerp(q, t), h) for t, h in ((.02, -.0060), (.05, .0010), (.30, .0036), (.52, .0010), (.56, -.0080))] for p, q in ((a.lerp(b, k), d.lerp(c, k)) for k in (.03, .35, .68, .97))], RIM, SIDE_R.d)
    finish(pull_, 30)
    return [plate_, pull_]


def sides(skin):
    out = visor(skin) + rails(skin)
    # The front door is framed by joints all around; the one behind the front seats is a groove between two frames.
    top_ = [(.256, 1.318), (.134, 1.3235), (0, 1.3260), (-.200, 1.3280), (-.327, 1.3300)]
    front = [(.630, .920), (.565, .9975), (.493, 1.079), (.420, 1.161), (.346, 1.246), (.309, 1.284), (.280, 1.306)]
    out.append(laid(skin, SIDE_R, smooth_line(front + top_, 3), .0060, TIRE, .0026))
    out.append(laid(skin, SIDE_R, [(-.327, 1.330), (-.2170, .968)], .0110, TIRE, .0024))
    out.append(laid(skin, SIDE_R, [(-.255, .966), (-.362, 1.330), (-.968, 1.330), (-1.018, .980)], .0045, TIRE, .0024))
    out.append(laid(skin, SIDE_R, [(-1.037, .982), (-.987, 1.332), (-1.050, 1.3205), (-1.102, 1.300), (-1.225, 1.241), (-1.385, 1.145), (-1.560, 1.024), (-1.640, .972)], .0040, TIRE, .0024))
    # Strips along the window sills, one for each door and one below the last window.
    for a, b, n in ((.6100, -.2230, 9), (-.2310, -1.0150, 8), (-1.0330, -1.6480, 7)):
        line = [(y, SILL(y) + (.0040 if y > .55 else .0010)) for y in np.linspace(a, b, n)]
        out.append(strip(skin, SIDE_R, line, .0145, .0085, RIM, .10))
    # The dividers of the sliding windows.
    for p, q in (((.169, 1.302), (.322, .952)), ((-.666, 1.314), (-.600, .980))):
        glass_x = lambda y, z: SIDE_R.shoot(skin, (y, z))[0].x - .0075
        rows = [[Vector((glass_x(y, z) + d, y + u, z)) for u, d in ((-.0085, -.004), (-.0085, .0040), (.0085, .0040), (.0085, -.004))] for y, z in (Vector(p).lerp(Vector(q), t) for t in (0, .33, .67, 1))]
        o = sheet(rows, TRIM, SIDE_R.d)
        finish(o, 30)
        out.append(o)
    for line in (FRONT_JOINT, MIDDLE_JOINT, REAR_JOINT):
        fine = smooth_line(line, 5)
        for part in ([p for p in fine if p.y > .590], [p for p in fine if p.y < .640]):
            out.append(badges.marked(1)(laid)(skin, SIDE_R, part, .0050, TIRE, .0026))
    # The nose is a panel of its own: its joint runs from the corner of the bonnet around the lamp and down the corner of the wing.
    line = smooth_line([Vector(((Vector(p) - CORNER.o).dot(CORNER.u), (Vector(p) - CORNER.o).dot(CORNER.v))) for p in NOSE_JOINT], 4)
    out.append(badges.marked(1)(laid)(skin, CORNER, line, .0040, TIRE, .0022))
    foot = [Vector((y, BOTTOM(y) + .0450)) for y in (.7200, .50, .20, -.10, -.40, -.70, -.8700)]
    out.append(badges.marked(1)(laid)(skin, SIDE_R, foot, .0040, TIRE, .0026))
    out.append(badges.marked(2)(laid)(skin, SIDE_R, smooth_line(TAIL_JOINT, 3), .0030, TRIM, .0010))
    for y, z in HANDLES:
        out += handle(skin, y, z)
    return out


def mirror():
    """There is one on the driver's side only, on a thin arm that rises from the joint of the door."""
    out = [box((-.7600, .5600, .9700), (.1140, .0200, .0960), CHROME, .0095, 4, rot=(-.16, 0, .12)), box((-.7590, .5490, .9685), (.0980, .0030, .0800), REFLECTOR, .001, 1, rot=(-.16, 0, .12)),
           box((-.7600, .5600, .9700), (.0980, .0140, .0800), REFLECTOR, 0, rot=(-.16, 0, .12))]
    arm = smooth_line([(-.6650, .6220, .8950), (-.6900, .6200, .8980), (-.7220, .6080, .9150), (-.7450, .5850, .9420), (-.7560, .5700, .9600)], 3)
    return out + [tube(arm, .0052, CHROME, 7), turned([(-.004, .0120), (.004, .0115), (.007, .0080), (.008, 0)], 12, CHROME, (-.6660, .6220, .8950), (-1, 0, .3))]


def filler(skin):
    """The cap of the tank: black, in a hollow at the top of the right rear wing, with its lock."""
    at_, nor, _ = SIDE_R.shoot(skin, CAP)
    p = at_ - nor * .0060
    return [turned([(-.0200, .0370), (.0010, .0365), (.0040, .0340), (.0045, .0100), (.0050, 0)], 26, TRIM, p, nor), badges.marked(2)(turned)([(.0050, .0078), (.0085, .0072), (.0090, .0050), (.0080, 0)], 12, CHROME, p, nor)]


# --- Bonnet ----------------------------------------------------------------------------------

def held(o):
    """Marks the skin on both sides of the bonnet's front edge, so that it keeps its shape from 16 m on: flattened, it came up through the joint."""
    marks = o.data.attributes.get("badge") or o.data.attributes.new("badge", "INT", "FACE")
    for p in o.data.polygons:
        c = p.center
        if abs(c.x) < .30 and 1.735 < c.y < 1.795 and c.z > .66:
            marks.data[p.index].value = 3 + (int((c.x + .32) / .08) + (c.z > .7170 + .55 * c.x * c.x)) % 2


def lid(skin, screen):
    """The bonnet with its joints, the grille for the heater behind it, the nozzle and the wipers."""
    ys = (.7900, .90, 1.06, 1.20, 1.33, 1.45, 1.57, 1.66, 1.715, 1.7475)
    out = both([gap(skin, smooth_line([(JOINT_X(y), y) for y in ys], 4), .0062)])
    edge = smooth_line([Vector((x, z - y)) for x, y, z in ((0, 1.7700, .7170), (.070, 1.7702, .7190), (.140, 1.7700, .7260), (.200, 1.7690, .7400), (.260, 1.7675, .7640), (.325, 1.7640, .7910), (.380, 1.7600, .8020), (.460, 1.7540, .8045), (.5290, 1.7485, .8020))], 4)
    # Simplified with the body it collapsed into a black sliver on the bonnet from 16 m on, and less proud than this it sinks into the coarser skin there.
    out.append(badges.marked(1)(laid)(skin, LIP, [(-p.x, p.y) for p in edge[:0:-1]] + [(p.x, p.y) for p in edge], .0062, TIRE, .0036, step=.012, tol=.0002))
    out += both([gap(skin, [(x, .7900 + .004 * (x / .59) ** 2) for x in np.linspace(.2860, .5920, 10)], .0045)])
    frame = [(-.2840, .8060), (.2840, .8060), (.2700, .7490), (-.2700, .7490)]
    out.append(patch("slot", skin, FROM_TOP, rounded([(*p, .010) for p in [(-.2760, .8025), (.2760, .8025), (.2620, .7525), (-.2620, .7525)]], .01, 2), TIRE, .0016, .06))
    out.append(laid(skin, FROM_TOP, rounded([(*p, .012) for p in frame], .01, 2), .0050, PAINT, .0016, closed=True, crown=.0030))
    slats = [laid(skin, FROM_TOP, [(x - .0055, .7530), (x + .0055, .8020)], .0062, PAINT, .0024, step=.05, crown=.0030) for x in np.linspace(-.2500, .2500, 22)]
    out += badges.marked(2)(lambda: slats)()
    p, _, _ = FROM_TOP.shoot(skin, (0, .8480))
    out.append(turned([(-.002, .0070), (.006, .0065), (.010, .0045), (.011, 0)], 8, TIRE, p, (0, -.2, 1)))
    for how in (((.110, .7330), .355, (.530, 1.0140), (.205, 1.0060)), ((-.404, .7050), -.085, (.100, 1.0310), (-.235, 1.0020))):
        out += swab(skin, screen, *how)
    return out


# --- Nose ------------------------------------------------------------------------------------

BULB = Vector((.5095, .6960))


def ringed(mid, line, n=48):
    """The points of an outline by even angles around a middle."""
    out = []
    for a in np.linspace(0, math.tau, n, endpoint=False):
        e, best = Vector((math.cos(a), math.sin(a))), 0
        for p, q in zip(line, line[1:] + line[:1]):
            p, q = Vector(p) - mid, Vector(q) - mid
            k = e.cross(q - p)
            if abs(k) > 1e-12 and p.cross(q - p) / k > 0 and -1e-5 <= p.cross(e) / k <= 1 + 1e-5:
                best = max(best, p.cross(q - p) / k)
        out.append(mid + e * best)
    return out


def pane(x, z, d):
    """The glass stands almost straight across the car, deep in the bowl at its inner end and just behind the rim at the outer one: from the side one sees nothing of it."""
    return Vector((x, 1.7613 + .0847 * (x - .50) + .1290 * (z - .70) + .0035 * (1 - ((x - .5095) / .113) ** 2) + d, z))


def headlamp(at):
    """A thick square glass that looks straight ahead out of a chrome bowl. No rubber lies between them: the glass has a rounded, clear edge."""
    lens = rounded(LENS, .02, 4)
    ring_ = list(zip(*(ringed(BULB, line, 60) for line in (BOWL, badges.grown(lens, .0095), badges.grown(lens, .0055), lens))))
    rows = []
    for a, b, _, _ in ring_:
        s = pane(*b, -.0240)
        i = a.lerp(b, min(.0060 / max((a - b).length, .012), .5))
        q = at(*i, -.0060)
        # The floor of the bowl is hollow: it falls steeply behind the rim and runs out flat towards the glass.
        m = [Vector((q.x + (s.x - q.x) * t, q.y + (s.y - q.y) * (1 - (1 - t) ** 1.7), q.z + (s.z - q.z) * t)) for t in (.18, .40, .68)]
        rows.append([at(*a, -.0040), at(*a, .0010), at(*a.lerp(i, .5), .0024), at(*i, .0010), q, *m, s, pane(*b.lerp(BULB, .10), -.0250)])
    dish = sheet(rows + rows[:1], CHROME, (0, -1, 0))
    dish.data.materials.append(mat(RIM))
    for i, f in enumerate(dish.data.polygons):
        if i % 9 < 4 or i % 9 > 6:      # the rim, and what lies in the shade of the glass: chrome mirrors nothing but black there
            f.material_index = 1
    finish(dish, 34)
    rows = [[pane(*b, -.0290), pane(*b, -.0200), pane(*m, -.0055), pane(*m.lerp(c, .30), -.0024), pane(*m.lerp(c, .70), -.0005), pane(*c, 0), pane(*c.lerp(BULB, .015), -.0008)] for _, b, m, c in ring_]
    side = sheet(rows + rows[:1], PRESSED, (0, -1, 0))
    finish(side, 50)
    out = [dish, dimmed(side, .55)] + reflector(pane, [Vector(p) for p in lens], BULB, (.122, .076))
    z0, z1 = .6440, .7490
    for x in np.arange(.4060, .6160, .0085):
        out.append(hair(pane, [(x, .7080), (x, z1)], .0014))
    for x in np.arange(.4100, .6140, .0125):
        out.append(hair(pane, [(x, z0), (x, .6800)], .0011))
    return out + [hair(pane, [(.4020, .6820), (.4750, .6820), (.5600, .7010), (.6170, .7030)], .0015), hair(pane, [(.4020, .7060), (.6170, .7070)], .0013)]


def flasher(at):
    """Sidelight and indicator are one block of glass. Its front runs almost straight across the car, so its outer end stands clear of the corner, which draws back there: from the side one sees an orange box."""
    low, high = (lambda x: .4745 + (x - .404) * .030), (lambda x: .5270 + (x - .404) * .028)
    front = lambda x, z: 1.7955 - .158 * (x - .4075) - .090 * (z - .50) + .0030 * (1 - ((x - .532) / .125) ** 2)
    TURN = [(.6520, 0), (.6550, .0010), (.6575, .0045), (.6592, .0110), (.6610, .0260), (.6625, .0420)]      # around the outer end: place and how far behind the front

    def piece(places, material, shut):
        rows = []
        for x, d in places:
            z0, z1, back_ = low(x), high(x), min(at(x, .505, -.004).y, front(x, .505) - d - .002)
            y = lambda z: front(x, z) - d
            rows.append([Vector((x, back_, z0)), Vector((x, y(z0) - .0030, z0)), Vector((x, y(z0), z0 + .0030)), Vector((x, y(.502) + .0008, (z0 + z1) / 2)), Vector((x, y(z1), z1 - .0030)), Vector((x, y(z1) - .0030, z1)), Vector((x, back_, z1))])
        i = 0 if shut < 0 else -1
        rows.insert(0 if shut < 0 else len(rows), [Vector((p.x, rows[i][0].y, p.z)) for p in rows[i]])
        o = sheet(rows, material, (0, -1, 0))
        finish(o, 30)
        return o
    out = [dimmed(piece([(.4075, .0030), (.4095, 0), (.4430, 0), (.4765, 0)], PRESSED, -1), .7), sheet([[Vector((x, front(x, z) - .0040, z)) for z in (.4800, .5240)] for x in (.4125, .4430, .4760)], REFLECTOR, (0, -1, 0)),
           dimmed(piece([(x, 0) for x in (.4785, .5200, .5600, .6000, .6300)] + TURN, AMBER, 1), .8)]
    lines = [dimmed(sheet([[Vector((x + s * .0010, front(x, z) + .0014, z)) for s in (-1, 1)] for z in (low(x) + .004, (low(x) + high(x)) / 2, high(x) - .004)], AMBER, (0, -1, 0)), .5) for x in np.arange(.4840, .6480, .0090)]
    lines += [dimmed(sheet([[Vector((x + s * .0009, front(x, z) + .0014, z)) for s in (-1, 1)] for z in (low(x) + .004, (low(x) + high(x)) / 2, high(x) - .004)], PRESSED, (0, -1, 0)), .42) for x in np.arange(.4150, .4740, .0090)]
    out += badges.marked(2)(lambda: lines)()
    xs = (.4060, .45, .50, .55, .60, .6350, .6640)
    rim_ = [(x, low(x) - .0010) for x in xs] + [(x, high(x) + .0010) for x in xs[::-1]]
    return out + [laid(at.skin, FROM_FRONT, rim_, .0024, TIRE, .0008, closed=True)]


def face(parts, skin):
    def at(x, z, d):
        h = FROM_FRONT.shoot(skin, (x, z))
        return h[0] + Vector((0, d, 0))
    at.skin = skin
    parts += both(headlamp(at) + flasher(at))
    # The grille: a mesh of dark wire in a bright frame.
    parts.append(laid(skin, FROM_FRONT, GRILLE, .0105, RIM, .0020, closed=True, crown=.0040))
    parts += both([badges.marked(2)(turned)([(.0030, .0060), (.0062, .0050), (.0066, 0)], 8, RIM, at(.3380, .5010, 0), (0, 1, 0))])
    line = [Vector(p) for p in GRILLE]
    turned_ = [Vector((p.y, p.x)) for p in line]
    wires = []
    for z in np.arange(.4790, .6330, .0108):
        a, b = between(line, z)
        xs = np.linspace(a, b, 9)
        wires.append(sheet([[at(x, z + s * .0017, -.0100) for s in (-1, 1)] for x in xs], SLATE, (0, -1, 0)))
    for x in np.arange(-.3400, .3401, .0136):
        a, b = between(turned_, x)
        wires.append(sheet([[at(x + s * .0017, z, -.0105) for s in (-1, 1)] for z in np.linspace(a, b, 3)], SLATE, (0, -1, 0)))
    parts += badges.marked(2)(lambda: wires)()
    parts += badges.chevrons(badges.Place(at(0, .5570, -.0060), (0, 1, 0)), .0800, .600, .400, YELLOW, .0090, .27)
    parts.append(turned([(-.002, .0125), (.0014, .0120), (.0016, 0)], 14, TIRE, at(0, .4510, 0), (0, 1, 0)))      # for the starting handle


# --- Tail ------------------------------------------------------------------------------------

LAMP_IN, LAMP_OUT, LAMP_Z = (lambda z: .4800 + .0340 * (z - .604) / .156), (lambda z: .6170 - .002 * (z - .604) / .156), (.6040, .7600)


def rear_lamp(at):
    def p(s, z, d):
        a, b = LAMP_IN(z), LAMP_OUT(z)
        return at(a + (b - a) * s, z, d)
    z0, z1 = LAMP_Z
    outline = [(s, z0) for s in np.linspace(0, 1, 7)] + [(1, z) for z in np.linspace(z0, z1, 6)[1:]] + [(s, z1) for s in np.linspace(1, 0, 7)[1:]] + [(0, z) for z in np.linspace(z1, z0, 6)[1:-1]]

    def ring_(d, inset):
        ks, zs = inset / .12, inset
        return [p(min(max(s, ks), 1 - ks), min(max(z, z0 + zs), z1 - zs), d) for s, z in outline]
    rings = [ring_(d, i) for d, i in ((-.004, 0), (.0100, 0), (.0135, .0030), (.0125, .0100), (.0040, .0115))]
    frame = sheet([list(r) for r in zip(*rings)] + [[r[0] for r in rings]], RIM, (0, 1, 0))
    finish(frame, 30)
    out = [frame]

    def glass(sa, sb, za, zb, material, d=.0100, light_=.40):
        o = sheet([[p(s, z, d) for z in np.linspace(za, zb, 5)] for s in np.linspace(sa, sb, 6)], material, (0, 1, 0))
        finish(o, 20)
        return dimmed(o, light_)
    k = .0110 / .12
    out += [glass(k, 1 - k, z0 + .0110, .7030, TAIL, light_=.32), glass(k, 1 - k, .7040, z1 - .0110, AMBER, light_=.42), glass(k + .03, .640, .6620, .6990, RED, .0114, .55)]
    fine = [dimmed(sheet([[p(s + e * .0055, z, .0112) for e in (-1, 1)] for z in (z0 + .014, .6600)], TAIL, (0, 1, 0)), .20) for s in np.arange(.14, .90, .055)]
    fine += [dimmed(sheet([[p(s + e * .0055, z, .0112) for e in (-1, 1)] for z in (.7060, z1 - .0130)], AMBER, (0, 1, 0)), .28) for s in np.arange(.14, .90, .055)]
    return out + badges.marked(6)(lambda: fine)()


def tail(parts, skin, body):
    """skin: the pressing before it was cut; body: the finished one, with the boot lid at its place."""
    parts += both(rear_lamp(on(skin, FROM_BACK)))
    at, above_ = on(body, FROM_BACK), on(skin, FROM_BACK)
    side = [(w - .0045, z) for _, z, w in LID]
    parts += both([gap(body, smooth_line(side, 3), .0065, FROM_BACK)])
    parts.append(gap(body, [(x, 1.0125) for x in np.linspace(-.4560, .4560, 17)], .0065, FROM_BACK))
    parts.append(gap(body, [(x, .5440) for x in np.linspace(-.4600, .4600, 13)], .0060, FROM_BACK))
    # A bright moulding above the plate, two hinges and the handle.
    parts.append(strip(body, FROM_BACK, [(x, .7765) for x in np.linspace(-.4920, .4920, 13)], .0135, .0110, RIM, .2))
    for s in SIDES:
        rows = []
        for z, half, d in ((1.0370, .0100, .0040), (1.0360, .0110, .0100), (1.0150, .0110, .0120), (.9900, .0125, .0090), (.9760, .0125, .0070), (.9730, .0110, .0010)):
            c = (above_ if z > 1.0 else at)(s * .2800, z, 0)
            rows.append([c + Vector((x, -d * k, d * k * .8)) for x, k in ((-half, 0), (-half * .85, 1), (0, 1.25), (half * .85, 1), (half, 0))])
        o = sheet(rows, CHROME, (0, 1, -.5))
        finish(o, 40)
        parts.append(o)
    p = at(0, .6240, 0)
    parts += [turned([(-.004, .0190), (.0040, .0185), (.0075, .0165), (.0080, .0120)], 20, RIM, p, (0, -1, 0)), turned([(.0060, .0120), (.0110, .0110), (.0115, 0)], 16, CHROME, p, (0, -1, 0)), box(at(0, .5990, .0070), (.0200, .0180, .0240), CHROME, .006, 2)]
    parts += [badges.emblem(badges.word)(badges.spot(body, FROM_BACK, (.3250, .8230), True), "ami 8", .0280, YELLOW, .1330, 0, .0035, bold=.03)]
    *board, text = number_plate(at(0, .6890, .0060), True, TRIM, PLATE, (.5000, .0850), PLATE, label=PLATE_TEXT)
    parts += board + badges.marked(2)(lambda: [text])()


# --- Bumpers ---------------------------------------------------------------------------------

BEAM_F = [(.7030, 1.590), (.7000, 1.650), (.6930, 1.705), (.6780, 1.742), (.6420, 1.773), (.6000, 1.797), (.5000, 1.851), (.4000, 1.886), (.2000, 1.900), (0, 1.905)]
BEAM_B = [(.6900, -1.690), (.6880, -1.760), (.6780, -1.820), (.6500, -1.868), (.6000, -1.896), (.5000, -1.921), (.4000, -1.934), (.2000, -1.936), (0, -1.936)]
SECTION_F = [(.3600, .0400), (.3540, .0160), (.3530, .0060), (.3570, .0010), (.3880, 0), (.3900, .0045), (.3930, .0045), (.3950, 0), (.4180, .0030), (.4270, .0110), (.4320, .0420), (.4250, .0420)]
SECTION_B = [(.4380, .0400), (.4320, .0160), (.4310, .0060), (.4350, .0010), (.4640, 0), (.4660, .0045), (.4690, .0045), (.4710, 0), (.4940, .0030), (.5020, .0110), (.5070, .0440), (.5000, .0440)]


def bumper(front, level=None):
    half, prof = (BEAM_F, SECTION_F) if front else (BEAM_B, SECTION_B)
    end, low = abs(half[0][1]), prof[2][0]
    if level:
        half = [half[i] for i in ((0, 3, 5, 7, 9) if front else (0, 3, 5, 8))]
        prof = [prof[i] for i in (0, 3, 8, 10)]
        line = plan(half, 0)
    else:
        line = plan(half, 2)

    def shape(p, i, n):
        t = 1 - smooth(end, end + .085, abs(p.y))
        return [(z + t * (.030 * smooth(low + .045, low, z) + (.006 if front else 0)), d) for z, d in prof]
    o = wrap(line, shape, CHROME)
    if not level:
        finish(o, 30)
    return o


def bumpers(parts, skin):
    parts += [bumper(True), bumper(False)]
    # In front the plate stands in a bright tray between two rubbers that lean outwards.
    tray = [(-.3430, .4310), (.3430, .4310), (.3240, .3080), (-.3240, .3080)]
    inside = [(-.3330, .4200), (.3330, .4200), (.3150, .3190), (-.3150, .3190)]
    rows = [[Vector((p[0], 1.8880, p[1])), Vector((p[0], 1.9260, p[1])), Vector((p[0] * .992, 1.9285, p[1] + (.003 if p[1] < .37 else -.003))), Vector((q[0], 1.9270, q[1])), Vector((q[0], 1.9180, q[1]))] for p, q in zip(tray, inside)]
    o = sheet(rows + rows[:1], RIM, (0, -1, 0))
    finish(o, 30)
    parts += [o, sheet([[Vector((x * k, 1.9185, z)) for x, z in ((-.3330, .4200), (-.3150, .3190))] for k in (1, .33, -.33, -1)], RIM, (0, -1, 0))]
    *board, text = number_plate(Vector((0, 1.9270, .3700)), False, TRIM, PLATE, (.4500, .0800), label=PLATE_TEXT)
    parts += board + badges.marked(2)(lambda: [text])()
    parts += both([box((.3560, 1.9020, .3850), (.0400, .0900, .1720), TIRE, .015, 3, rot=(-.05, .145, 0)), box((.4550, -1.9420, .4800), (.0400, .0880, .1520), TIRE, .015, 3, rot=(.04, 0, 0))])
    # The lamps of the rear plate stand on the bumper, shining forward and up onto the plate.
    for s in SIDES:
        parts += [box((s * .1350, -1.9080, .5290), (.0860, .0360, .0300), CHROME, .006, 2), box((s * .1350, -1.8905, .5310), (.0560, .0030, .0180), LAMP)]
    # What closes the view below: gearbox and front axle, the tank, the silencer and its pipe on the left.
    # The flat chassis that the body stands on: without it one sees the bench from below, between the skirts and in both wheel wells.
    parts += [prism([(.740, .262), (.740, .330), (-.878, .394), (-.878, .286)], "x", -.655, .655, TIRE), prism([(-.870, .300), (-.870, .398), (-1.520, .420), (-1.520, .330)], "x", -.4370, .4370, TIRE)]
    parts += [box((0, 1.22, .285), (.46, .70, .12), TIRE, .03, 1), box((0, 1.20, .300), (1.05, .10, .07), TIRE, .02, 1), box((0, -1.20, .300), (1.05, .10, .07), TIRE, .02, 1), box((.12, -1.560, .400), (.70, .42, .15), TIRE, .03, 1)]
    parts.append(tube([(-.200, -1.150, .300), (-.200, -1.500, .315)], .0550, STEEL, 12))
    pipe = [Vector(q) for q in ((-.200, -1.480, .315), (-.215, -1.620, .335), (-.245, -1.760, .352), (-.250, -1.920, .356))]
    parts += [badges.marked(1)(tube)(smooth_line(pipe, 2), .0170, STEEL, 12), turned([(.0010, .0165), (.0014, .0145), (.0008, 0)], 12, TIRE, pipe[-1], (pipe[-1] - pipe[-2]).normalized())]


def interior(parts):
    cabin(parts, SEAT_AT, [-2.10], .350, .900, .555, shelf=(-1.355, .950, .40), pod=.170, pleats=6)
    CAR.beside_wheels(parts, WELL)
    parts += looking_glass(.235, 1.268, (0, 1.342))


# --- From afar -------------------------------------------------------------------------------

ROUGH_F = [(.795, .215), (.803, .335), (.899, .462), (.999, .588), (1.170, .668), (1.330, .662), (1.470, .581), (1.565, .443), (1.612, .215)]


def traffic(level):
    far = level == "far"
    stations = [REAR, -1.86, -1.80, -1.655, -1.35, -1.14, -.95, .10, .28, .50, .72, 1.00, 1.40, 1.66, 1.77, FRONT] if far else [REAR, -1.84, -1.66, -1.15, -.95, .24, .70, 1.40, 1.74, FRONT]
    k, arches = 3 if far else 6, [ROUGH_F if far else [ROUGH_F[i] for i in (0, 1, 3, 4, 5, 7, 8)], [tuple(SKIRT[i]) for i in ((0, 1, 4, 7, 8) if far else (0, 1, 7, 8))]]
    arches = [[p for p in a[:-1] for _ in range(k)] + a[-1:] for a in arches]
    few = [[p[:2] for p in line] for line in PANES]
    glass = [[few[0][i] for i in (0, 3, 4, 6, 8, 10)], [few[1][i] for i in (0, 2, 4, 6)], [few[2][i] for i in (0, 2, 4, 6, 8)]]
    parts, hull = light(COACH, level, stations, arches, [], ((FROM_FRONT, GLASS_AT.outline(.024)), (FROM_BACK, REAR_GLASS)), CAR.inner + .01, .300)
    parts += both([decal(hull, SIDE_R, p, GLASS, .008) for p in glass])
    bowl = [BOWL[i] for i in ((0, 3, 5, 10, 13, 16, 20, 25, 29) if far else (0, 4, 10, 16, 20, 27))]
    right = [decal(hull, FROM_FRONT, bowl, RIM, .006), decal(hull, FROM_FRONT, box_of(.396, .622, .640, .754), LAMP, .012), decal(hull, FROM_FRONT, [(.472, .479), (.650, .485), (.650, .537), (.472, .528)], AMBER, .008), decal(hull, FROM_FRONT, [(.404, .477), (.470, .479), (.470, .528), (.404, .525)], PRESSED, .008),
             decal(hull, FROM_BACK, [(.482, .606), (.616, .606), (.615, .703), (.500, .703)], TAIL, .008), decal(hull, FROM_BACK, [(.501, .705), (.615, .705), (.615, .758), (.513, .758)], AMBER, .008)]
    if far:
        right += [decal(hull, SIDE_R, [(-1.64, .9640), (-1.02, .9700), (-.226, .9590), (.600, .9220), (.606, .9360), (-.226, .9740), (-1.02, .9850), (-1.64, .9790)], RIM, .010)]
    parts += both(right)
    parts += [decal(hull, FROM_FRONT, [GRILLE[i] for i in ((0, 3, 6, 8, 11, 14, 17, 20, 22, 25) if far else (0, 3, 8, 11, 14, 17, 20, 25))], TRIM, .006)]
    if not far:         # it casts the shadow of the near car as well: across the sunken panel its long faces would lie outside the real skin, and shade it in patches
        for o in parts:
            for v in (o.data.vertices if o else ()):
                v.co.x *= .985
    return [o for o in parts if o] + [bumper(True, level), bumper(False, level), box((0, REAR - .006, .689), (.50, .012, .085), TRIM), box((0, 1.925, .370), (.45, .012, .080), TRIM)]


def build():
    parts, panes = [], []
    skin = CAR.shell(parts, panes, bays, [(TIRE, lambda c, n, z: z < BOTTOM(c.y) + .003)])
    crisp(parts[0])
    held(parts[0])
    body = Skin(parts[0])
    parts += both(sides(skin)) + mirror() + lid(skin, skin) + filler(skin)
    face(parts, skin)
    tail(parts, skin, body)
    bumpers(parts, skin)
    interior(parts)
    return done(parts, panes, wheel())


def bright(p):
    """What stands in a hollow of the paint gets some light from its walls. So does the bowl around a headlamp: right beside the glass the sky was asked from a place inside the glass, and black tiles stood below it."""
    x = abs(p.x)
    if .5990 < p.z < .7780 and 1.70 < p.y:
        a, b = between([Vector(q) for q in BOWL], p.z)
        if a < x < b and not (LENS[3][0] < x < LENS[0][0] and LENS[3][1] < p.z < LENS[1][1]):
            return .55
    return .35 if abs(p.x) > .60 and any(abs(p.y - y) < .07 and abs(p.z - z) < .034 for y, z in HANDLES) else 0


def wheel():
    """The grey steel wheel with its shallow chrome cap, which a single nut holds."""
    t = .0625
    tire = [(.046, .206), (.058, .222), (t, .246), (.060, .270), (.050, .289), (.030, RADIUS)]
    parts = [spin([(x, r, TIRE if i else None) for i, (x, r) in enumerate(tire + [(-x, r) for x, r in tire[::-1]])], 28),
             spin([(.0340, 0, None), (.0340, .0100, RIM), (.0290, .0125, RIM), (.0250, .0140, TRIM), (.0230, .0180, CHROME), (.0225, .0600, CHROME), (.0190, .0830, CHROME), (.0100, .1010, CHROME), (.0040, .1080, CHROME)], 22),
             spin([(.0040, .1060, None), (.0060, .1160, STEEL), (.0160, .1300, STEEL), (.0190, .1460, STEEL), (.0150, .1580, STEEL), (-.0100, .1660, STEEL), (-.0120, .1760, STEEL), (.0300, .1840, STEEL), (.0400, .1900, STEEL), (.0440, .1970, STEEL), (.0520, .2070, STEEL), (.0470, .2085, STEEL), (-.050, .206, TRIM), (-.050, 0, TRIM)], 28)]
    for o in parts:
        finish(o, 34)
    return join("wheel", parts)


if __name__ == "__main__":
    run(Spec("ami8", AXLE, RADIUS, .125, TRACK, .206, lambda p: True, lift=.016, far_only=traffic, disc=STEEL, far_glass=False, bright=bright), build)
