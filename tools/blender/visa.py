"""Citroen Visa Club of 1983: the small five-door with the air-cooled flat twin and the second face. Run as in carkit.py.

Measured in nine photos at once, with the lengths and widths of the maker's own form for races (FIA 5773). What makes the shape: a short nose in grey plastic with lamps and
indicators in one unit, a windscreen that is bowed at its foot and straight at the roof, a fine ledge along the whole flank from nose to tail, a broad grey strip below it, a black
plate behind the rear door, a tail as flat as a board under a hatch that rolls over into the roof, and rear wheels half hidden by a nearly straight arch.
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
from talbot1308 import Lens, gap, hair, reflector, swab, web

AXLE, TRACK, RADIUS = 1.215, (.646, .6205), .267
FRONT, REAR = 1.830, -1.702
SEAT_AT = (.325, -.085, .470)
PLATE_TEXT = "4122 GB 33"

# How far the nose bends back towards its corners (times the square of the distance from the middle), and how far face and tail lean back, all by the height.
BOW = Curve((.40, .130), (.55, .130), (.69, .130), (.729, .085), (.76, .062), (1.0, .060))
LEAN_F = Curve((.40, .030), (.48, .008), (.55, 0), (.62, .007), (.66, .013), (.69, .021), (.705, .029), (.720, .044), (.729, .054), (.744, .066), (.76, .088), (.80, .13))
LEAN_B = Curve((.40, .024), (.50, .005), (.56, 0), (.81, 0), (.84, .003), (.87, .008), (.89, .0125), (.91, .0185), (.93, .0270), (.95, .038), (.97, .052))
# Heights along the middle: hatch, roof and windscreen; the bonnet's joint, and how much higher its middle lies.
CENTRE = Curve((-1.700, .840), (-1.690, .888), (-1.680, .915), (-1.664, .947), (-1.640, .978), (-1.609, 1.0085), (-1.549, 1.0645), (-1.446, 1.1575), (-1.336, 1.2430), (-1.240, 1.3075), (-1.196, 1.3335), (-1.165, 1.3490), (-1.12, 1.3650), (-1.04, 1.3800), (-.959, 1.3890), (-.85, 1.3965), (-.744, 1.4020), (-.60, 1.4070),
               (-.423, 1.4100), (-.30, 1.4100), (-.211, 1.4090), (-.062, 1.4045), (.044, 1.3995), (.128, 1.3920), (.17, 1.3860), (.200, 1.3790), (.235, 1.3655), (.26, 1.3480), (.84, .984))
JOINT = Curve((.80, .938), (.955, .9240), (1.0, .9180), (1.10, .9045), (1.20, .8865), (1.35, .8525), (1.46, .8240), (1.60, .7895), (1.685, .7625), (1.743, .7290), (1.775, .710))
RISE = Curve((.90, .0250), (1.60, .0240), (1.70, .0190), (1.76, .0155), (1.80, .0145))
JOINT_X = Curve((.955, .619), (1.10, .6220), (1.20, .6235), (1.35, .6225), (1.46, .6205), (1.60, .6185), (1.69, .6155), (1.75, .6110))
FOLD = Curve((1.10, .415), (1.40, .395), (1.60, .375), (1.765, .356))      # the edges of the bonnet's raised middle, which only show towards the nose

# The flank by the place along the car: its lower edge, the bright lip below the doors, the ledge along the side, and the line of the window sills, which goes on over the wing.
BOTTOM = Curve((-1.702, .43), (-1.60, .43), (-1.52, .41), (-1.47, .36), (-1.40, .335), (-.912, .316), (.851, .265), (1.45, .265), (1.55, .29), (1.62, .35), (1.70, .43), (1.83, .44))
LIP_Z = lambda y: max(.3490 - .0226 * y, BOTTOM(y) + .030)
LEDGE = Curve((-1.702, .8250), (-1.07, .8100), (-.80, .8030), (-.316, .7890), (.067, .7790), (.485, .7660), (.75, .7580), (1.05, .7480), (1.25, .7400), (1.45, .7290), (1.60, .7165), (1.68, .7080), (1.73, .6980), (1.77, .6860))
LEDGE_X = Curve((-1.702, .652), (-1.697, .680), (-1.685, .699), (-1.66, .7125), (-1.60, .7180), (-1.50, .7235), (-1.30, .7315), (-1.07, .7380), (-.60, .7385), (-.21, .7370), (.30, .7335), (.75, .7265), (1.0, .7235), (1.25, .7205), (1.45, .7150), (1.60, .7055), (1.66, .6950), (1.69, .6840), (1.715, .6680), (1.735, .6470), (1.757, .6150))
SILL = Curve((-1.702, .858), (-1.69, .866), (-1.66, .882), (-1.60, .902), (-1.50, .924), (-1.30, .941), (-1.113, .944), (-.813, .936), (-.581, .931), (-.225, .924), (.041, .917), (.256, .910), (.524, .903), (.651, .900), (.75, .892), (.885, .8745), (1.0, .8605), (1.20, .8330), (1.35, .8060), (1.50, .7740), (1.60, .7490), (1.68, .7280), (1.73, .7130), (1.77, .7000))
SILL_X = Curve((-1.702, .640), (-1.690, .662), (-1.66, .6770), (-1.60, .6800), (-1.50, .6820), (-1.30, .6840), (-1.113, .6845), (-.60, .6845), (-.225, .6840), (.30, .6860), (.651, .6880), (.885, .6830), (1.20, .6840), (1.35, .6835), (1.50, .6800), (1.60, .6730), (1.66, .6630), (1.69, .6530), (1.715, .6400), (1.735, .6260), (1.755, .6120))
EDGE = Curve((-1.702, .880), (-1.69, .893), (-1.664, .938), (-1.609, .998), (-1.549, 1.053), (-1.446, 1.147), (-1.336, 1.230), (-1.196, 1.314), (-1.12, 1.340), (-1.04, 1.352), (-.92, 1.360), (-.62, 1.370), (-.37, 1.374), (-.14, 1.371), (.02, 1.364), (.10, 1.358), (.16, 1.353), (.205, 1.349), (.235, 1.343), (.30, 1.2945), (.40, 1.216), (.50, 1.138), (.60, 1.060), (.70, .982),
             (.76, .943), (.80, .935), (.85, .930), (.92, .9225), (1.0, .9125), (1.10, .8990), (1.20, .8810), (1.35, .8470), (1.46, .8185), (1.60, .7840), (1.685, .7570), (1.743, .7235), (1.775, .7050))
EDGE_X = Curve((.76, .672), (.80, .660), (.85, .646), (.92, .630), (1.0, .6300), (1.10, .6320), (1.20, .6335), (1.35, .6325), (1.46, .6305), (1.60, .6285), (1.69, .6255), (1.745, .6200), (1.77, .6050))
# Half widths of the rows below the ledge, and (UPPER) at fixed heights above the sill.
FOOT = Curve((-1.702, .640), (-1.66, .690), (-1.50, .702), (-1.30, .706), (-.866, .7100), (-.19, .7170), (.30, .7110), (.735, .6985), (1.0, .698), (1.25, .705), (1.45, .702), (1.60, .690), (1.70, .672), (1.745, .650), (1.79, .600))
ROW_45 = Curve((-1.702, .645), (-1.697, .670), (-1.66, .7050), (-1.50, .7200), (-1.30, .7250), (-.866, .7280), (-.19, .7370), (.30, .7330), (.735, .7220), (1.0, .7220), (1.25, .7270), (1.45, .7230), (1.60, .7120), (1.68, .7000), (1.73, .6770), (1.765, .6450), (1.785, .6100))
ROW_53 = Curve((-1.702, .650), (-1.697, .680), (-1.685, .698), (-1.66, .7140), (-1.50, .7290), (-1.30, .7370), (-1.07, .7430), (-.60, .7460), (-.20, .7470), (.30, .7430), (.75, .7340), (1.0, .7330), (1.25, .7355), (1.45, .7330), (1.52, .7280), (1.60, .7210), (1.68, .7100), (1.72, .6960), (1.75, .6770), (1.777, .6400), (1.785, .6180))
ROW_62 = Curve((-1.702, .652), (-1.697, .682), (-1.685, .700), (-1.66, .7160), (-1.50, .7310), (-1.30, .7405), (-1.07, .7470), (-.60, .7490), (-.20, .7490), (.30, .7450), (.75, .7355), (1.0, .7340), (1.25, .7350), (1.45, .7310), (1.60, .7215), (1.68, .7070), (1.715, .6910), (1.745, .6650), (1.768, .6320), (1.779, .6100))
ROW_70 = Curve((-1.702, .652), (-1.697, .682), (-1.685, .700), (-1.66, .7145), (-1.50, .7280), (-1.30, .7370), (-1.07, .7440), (-.60, .7450), (-.20, .7440), (.30, .7400), (.75, .7315), (1.0, .7290), (1.25, .7275), (1.45, .7220), (1.60, .7105), (1.66, .6990), (1.70, .6810), (1.735, .6530), (1.757, .6170), (1.762, .6060))
PLACES = (-1.69, -1.55, -1.45, -1.30, -1.20, -1.10, -.80, -.20, .25, .45, .65, .80)
UPPER = {.92: (.662, .676, .680, .684, .685, .685, .685, .685, .687, .689, .690, .682), .95: (.646, .655, .661, .665, .667, .667, .665, .665, .668, .677, .684, .678), 1.00: (.622, .636, .645, .652, .654, .655, .653, .652, .656, .666, .674, .672),
         1.08: (.590, .606, .618, .634, .638, .638, .631, .629, .633, .647, .654, .654), 1.15: (.562, .580, .592, .605, .612, .612, .608, .606, .611, .624, .631, .631), 1.22: (.536, .550, .560, .572, .581, .585, .583, .582, .587, .598, .604, .604),
         1.30: (.500, .507, .513, .522, .532, .543, .553, .554, .559, .564, .568, .568), 1.345: (.470, .478, .484, .490, .500, .512, .532, .534, .538, .544, .548, .548), 1.45: (.380, .388, .394, .40, .41, .42, .43, .43, .43, .44, .44, .44)}
UPPER = {z: Curve(*zip(PLACES, xs)) for z, xs in UPPER.items()}

GLASS_AT = Windscreen((.504, .2349, 1.3587, 0, .0136), (.6567, .7155, .9813, .1247, .0025), (.619, .942, 0), None, .034, (.045, .045), .018, reach=1.05)


@lru_cache(None)
def upper(y):
    return Curve(*((z, c(y)) for z, c in UPPER.items()))


def cabin_x(z, y):
    """Half width beside the windows."""
    return upper(round(max(-1.69, min(y, .80)), 5))(z)


forward = lambda s: smooth(1.35, FRONT, s)
nose, stern = lambda s: smooth(1.62, FRONT, s), lambda s: smooth(REAR + .20, REAR, s)


def placed(z_of, x_of):
    """The measured lines say how high and how far out something lies at a place along the car. The stations of the mesh are bent at the nose and along the screen: this finds the
    place where each of them meets the line. Returns both as functions of the station."""
    @lru_cache(None)
    def place(s):
        lo, hi = -2.2, 2.2
        for _ in range(40):
            y = (lo + hi) / 2
            x, z = x_of(y), z_of(y)
            back = forward(s) * BOW(z) * x * x + nose(s) * LEAN_F(z) - stern(s) * LEAN_B(z) + GLASS_AT.swept(x, s) * smooth(*GLASS_AT.level, z)
            if y + back < s:
                lo = y
            else:
                hi = y
        return lo
    return lambda s: z_of(place(s)), lambda s: x_of(place(s))


def row(z_of, x_of, n, **how):
    return Line(*placed(z_of, x_of), n, **how)


def share(t):
    """A line at the share t of the way from the window sill (the shoulder of the wing) up to the edge. Ahead of the screen the metal between the two is rounded."""
    z = lambda y: SILL(y) + (EDGE(y) - SILL(y)) * t

    def x(y):
        k = smooth(.72, .80, y)
        return (cabin_x(z(y), y) if k < 1 else 0) * (1 - k) + (SILL_X(y) + (EDGE_X(y) - SILL_X(y)) * t + .0065 * 4 * t * (1 - t)) * k
    return z, x


def beyond():
    z, x = share(1)
    return lambda y: z(y) + .10, lambda y: (cabin_x(z(y) + .10, y) if y < .80 else 0) * (1 - smooth(.72, .80, y)) + (x(y) - .105) * smooth(.72, .80, y)


STEP = lambda y: .0085 * smooth(1.77, 1.60, y) * smooth(-1.702, -1.64, y)      # the ledge: the metal above it stands this much further in
over = lambda t: lambda y: LEDGE(y) + .0080 + (SILL(y) - LEDGE(y) - .0080) * t
inner_x = lambda t: lambda y: LEDGE_X(y) - STEP(y) + (SILL_X(y) - LEDGE_X(y) + STEP(y)) * t + .0050 * 4 * t * (1 - t)
LINES = [row(BOTTOM, lambda y: FOOT(y) - .032, 1), row(lambda y: LIP_Z(y) - .008, lambda y: FOOT(y) - .024, 1, crease=True, fine=True), row(LIP_Z, lambda y: FOOT(y) - .002, 1, crease=True), row(lambda y: LIP_Z(y) + .026, FOOT, 2), row(lambda y: max(.455, LIP_Z(y) + .055), ROW_45, 1),
         row(lambda y: .53, ROW_53, 1), row(lambda y: .615, ROW_62, 1), row(lambda y: .665 + .33 * (LEDGE(y) - .70), ROW_70, 2), row(LEDGE, LEDGE_X, 1, crease=True), row(over(0), inner_x(0), 2, crease=True, fine=True), row(over(.5), inner_x(.5), 2), row(SILL, SILL_X, 2),
         row(*share(1 / 3), 2), row(*share(2 / 3), 2), row(*share(1), 1), row(*beyond(), 1)]


def top(x, s):
    a = min(abs(x), .80)
    if s > .60:
        y, z = s, .76
        for _ in range(4):     # what lies at one station has one height at the front edge, although that is bowed
            y = s - forward(s) * BOW(z) * .37 - nose(s) * LEAN_F(z)
            z = JOINT(y) + .008
        xj, xf, k = JOINT_X(y), FOLD(y), .0095 * smooth(1.10, 1.66, y)
        return JOINT(y) + (RISE(y) - k) * (1 - (a / xj) ** 2.3 if a < xj else 1 - (a / xj) ** 3) + k * smooth(xf + .034, xf - .002, a)
    y = s
    for _ in range(3):
        y = s + stern(s) * LEAN_B(CENTRE(y))
    crown = float(np.interp(s, [-1.70, -1.55, -1.336, -1.196, -1.08, -.40, .10, .235], [.008, .016, .032, .055, .066, .062, .060, .0535]))
    return CENTRE(y) - crown * a * a


def corner(s):
    hatch = smooth(-1.02, -1.22, s) * (1 - .55 * smooth(-1.60, REAR, s))
    bonnet = smooth(.78, .95, s)
    return .030 + .018 * hatch - .018 * bonnet, .022 + .024 * hatch - .010 * bonnet


def warp(x, y, z):
    return x, y - forward(y) * BOW(z) * x * x - nose(y) * LEAN_F(z) + stern(y) * LEAN_B(z), z


def across(s):
    """Columns of the top, two of them close to the edges of the bonnet's raised middle."""
    base = [0, .06, .13, .19, .25, .31, .38, .46, .55, .66, .77, .88, 1]
    if s < 1.02:
        return base
    x = COACH.flank(s)
    half = x(COACH.edge(s, x)) - corner(s)[0]
    r = min(max(1 - (FOLD(s - .02) + .018) / half, .12), .60)
    return [0, r * .33, r * .66, r - .036, r - .012, r + .012, r + .036, r + .14, r + .25, .68, .78, .89, 1]


arc = 1 - np.sin(np.linspace(0, math.pi / 2, 13))
STATIONS = sorted([*(REAR + .125 * arc), *np.linspace(-1.55, -1.27, 9), *np.linspace(-1.235, -1.04, 8), *np.linspace(-.97, .06, 13), *np.linspace(.11, 1.00, 25), *np.linspace(1.045, 1.60, 12), *(FRONT - .200 * arc), 1.798, 1.812, 1.821])
COACH = Coach(STATIONS, LINES, top, corner, across, warp, .006, .008, screen=GLASS_AT)
COACH.valley = "flat"
COACH.cols = {None: 8, "far": 0, "tiny": 0}

ARCH_F = smooth_line([(.846, .215), (.850, .330), (.864, .365), (.895, .434), (.940, .512), (.994, .572), (1.049, .608), (1.123, .637), (1.204, .648), (1.290, .640), (1.363, .612), (1.433, .570), (1.488, .514), (1.527, .453), (1.556, .382), (1.577, .309), (1.583, .215)], 3)
ARCH_B = smooth_line([(-.906, .215), (-.912, .316), (-.923, .379), (-.946, .421), (-.985, .4400), (-1.092, .4620), (-1.239, .4930), (-1.386, .5190), (-1.470, .5240), (-1.512, .4980), (-1.530, .400), (-1.536, .215)], 3)
# The outer edge of what is black around the side windows, with the plate behind the rear door, and the three panes on each side.
BLACK_BAND = [(-1.231, .9455), (-1.113, .944), (-.813, .936), (-.581, .934), (-.344, .925), (-.167, .922), (.041, .917), (.256, .910), (.524, .903), (.640, .9000), (.644, .9090), (.583, .971), (.496, 1.053), (.380, 1.164), (.297, 1.236), (.224, 1.296), (.180, 1.322), (.143, 1.336), (.100, 1.344), (.022, 1.350), (-.144, 1.354), (-.366, 1.357), (-.673, 1.354),
              (-.916, 1.347), (-1.000, 1.341), (-1.042, 1.325), (-1.125, 1.253), (-1.216, 1.150), (-1.248, 1.108), (-1.256, 1.066), (-1.244, .990)]
PANES = [[(-.170, .938, .008), (.020, .935), (.360, .930), (.470, .924), (.520, .934, .02), (.556, .958, .010), (.475, 1.034), (.372, 1.132), (.293, 1.205), (.210, 1.279, .05), (.160, 1.308), (.115, 1.323), (.020, 1.331), (-.144, 1.334), (-.214, 1.331, .022), (-.243, 1.312, .02), (-.245, 1.290), (-.229, 1.221), (-.195, 1.107)],
         [(-.268, .950, .008), (-.279, .990), (-.355, 1.293), (-.386, 1.334, .03), (-.804, 1.328, .006), (-.806, 1.144), (-.808, .953, .006), (-.550, .951)],
         [(-.846, .954, .006), (-.851, 1.072), (-.847, 1.319, .008), (-.899, 1.306, .02), (-.928, 1.292), (-.977, 1.241), (-1.042, 1.165), (-1.090, 1.108), (-1.110, 1.078, .02), (-1.117, 1.051), (-1.106, .992), (-1.085, .956, .012)]]
REAR_GLASS = mirror_x([(0, 1.3370, .5), (.22, 1.3335, .3), (.432, 1.3235, .040), (.4900, 1.1500, .4), (.5460, .9700, .058), (.28, .9690, .3), (0, .9685, .5)])
BLACK_REAR = mirror_x([(0, 1.3530, .5), (.22, 1.3500, .3), (.459, 1.3380, .045), (.5060, 1.2000, .4), (.5460, 1.0750, .4), (.5930, .9270, .006), (.30, .9255, .3), (0, .9250, .5)])
CAR = Family(COACH, (ARCH_F, ARCH_B), PANES, GLASS_AT.outline(), REAR_GLASS, (-1.52, .67, .275, (-.840, .620)), .45, None, (.012, .034, .026), (None, None, None), .016, .05, lip=(.0030, .014), rubber=(TIRE, TIRE), under=-.95)

FRONT_JOINT = [(.651, .9000), (.700, .846), (.729, .800), (.744, .735), (.755, .660), (.760, .557), (.757, .479), (.746, .401), (.731, .340)]
MIDDLE_JOINT = [(-.224, .924), (-.213, .840), (-.196, .736), (-.189, .623), (-.188, .531), (-.195, .438), (-.200, .362)]
REAR_JOINT = [(-1.114, .945), (-1.054, .806), (-.992, .683), (-.951, .559), (-.906, .466), (-.862, .377)]
HATCH_JOINT = [(.6545, .6880), (.6550, .7450), (.6510, .8220), (.6430, .880), (.6310, .935), (.6150, .989), (.5960, 1.052), (.5740, 1.122), (.5530, 1.190), (.5330, 1.255), (.5140, 1.305), (.4980, 1.342)]
# The nose: where the grey plastic ends towards bonnet and wing (one line in space), the outline of lamps and grille, and the borders of the indicators by the height.
PLASTIC_END = [(0, 1.7650, .7450), (.20, 1.7640, .7440), (.40, 1.7590, .7395), (.611, 1.7430, .7285), (.632, 1.7340, .7240), (.655, 1.7180, .7110), (.673, 1.7060, .6920), (.688, 1.7010, .660), (.700, 1.7070, .620), (.711, 1.7150, .580), (.718, 1.7210, .540), (.722, 1.7250, .500)]
AMBER_OUT = Curve((.550, .6580), (.580, .6540), (.630, .6430), (.670, .6290), (.706, .6130))
AMBER_IN = .5695
LAMP_Z, GRILLE_Z = (.5535, .7045), .5290
LAMP_B, TAIL_END = (.3585, .5300, .6800), -1.6620
DEEP = {TAIL: .30, AMBER: .42, PRESSED: .72}          # how much of the sky's light gets into the glass of the lamps
HANDLES = (-.0815, .840), (-.9370, .863)
STRIP = Curve((-1.65, .664), (-.978, .643), (-.188, .6230), (.015, .618), (.757, .599), (1.014, .595)), Curve((-1.65, .541), (-1.485, .5310), (-1.462, .5480), (-1.440, .5600), (-1.418, .5640), (-.95, .5580), (-.188, .532), (.015, .528), (.759, .515), (1.0, .508))


def crisp(hull):
    """The ledge along the flank is narrow, and the broad panels above and below it would decide how it is shaded: it would not be seen at all. Each of the three gets the light of its own faces."""
    me = hull.data
    normals = [Vector(n.vector) for n in me.corner_normals]

    def level(p):
        c = p.center
        if abs(c.x) < .58 or not -.03 < c.z - LEDGE(c.y) < .05 or p.material_index != 0:
            return None
        return 1 if p.normal.z > .40 and abs(c.z - LEDGE(c.y) - .0040) < .0065 else 0 if c.z < LEDGE(c.y) + .0040 else 2
    kind = [level(p) for p in me.polygons]
    near = {v for p, k in zip(me.polygons, kind) if k == 1 for v in p.vertices}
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


def cups():
    return [rounded([(y - .052, z - .030), (y + .052, z - .030), (y + .046, z + .032), (y - .046, z + .032)], .016, 5) for y, z in HANDLES]


def bays(skin):
    """One hollow for lamps and grille, that of the number plate, and those behind the door handles."""
    z0, z1 = LAMP_Z
    right = [(.352, GRILLE_Z), (.352, z0 - .001)] + [(AMBER_OUT(z) + .0020, z) for z in np.linspace(z0 - .001, z1 + .001, 6)]
    out = [prism([(-x, z) for x, z in right[::-1]] + right, "y", 1.700, 2.3, TIRE)]
    out.append(pocket(skin, FROM_BACK, rounded(box_of(-.303, .303, .5320, .6775), .008, 3), .026, TRIM, .10, draft=.008))
    for line in cups():
        out += both([pocket(skin, SIDE_R, line, .015, PAINT, .025, draft=.009, lift=.002)])
    return out


def colours(hull):
    """What isn't painted: the plastic of the nose, the black around the side windows and the rear window, and the panel between the tail lamps."""
    edge = [(x, z) for x, _, z in PLASTIC_END[:8]] + [(.690, .44)]        # what lies further out belongs to the side, or the doors would get some of it
    painted(hull, FROM_FRONT, [(-x, z) for x, z in edge[:0:-1]] + edge, PLASTIC)
    for frame in (SIDE_R, SIDE_L):
        painted(hull, frame, [(y, z) for _, y, z in PLASTIC_END[4:]] + [(1.735, .44), (1.90, .44), (1.90, .7240)], PLASTIC)
        painted(hull, frame, BLACK_BAND, SATIN)
    painted(hull, FROM_BACK, rounded(BLACK_REAR, .01, 3), SATIN)
    painted(hull, FROM_BACK, box_of(-.360, .360, .40, .6830), PLASTIC)


def frames(skin):
    """The rubber around the doors' frames, the plate over the middle pillar, that behind the rear door, and the bar before the last pane."""
    out = [laid(skin, SIDE_R, [(.640, .9080), (.583, .9685), (.496, 1.0505), (.380, 1.1615), (.297, 1.2335), (.224, 1.2935), (.180, 1.3195), (.143, 1.3335), (.100, 1.3415), (.022, 1.3475), (-.144, 1.3515), (-.232, 1.3520)], .0085, TIRE, .0030, crown=.0020)]
    out.append(laid(skin, SIDE_R, [(-1.240, .9475), (-1.113, .9455), (-.813, .9375), (-.581, .9355), (-.344, .9265), (-.167, .9235), (.041, .9185), (.256, .9115), (.524, .9045), (.640, .9015)], .0050, TIRE, .0016))
    out.append(web(skin, SIDE_R, ((-.1910, .930), (-.2850, 1.312)), ((-.2470, .932), (-.3420, 1.318)), ((0, -.002), (.07, .0050), (.93, .0050), (1, -.002)), TRIM, 8))
    out.append(web(skin, SIDE_R, ((-.8130, .952), (-.8110, 1.336)), ((-.8400, .952), (-.8420, 1.332)), ((0, -.002), (.12, .0040), (.88, .0040), (1, -.002)), TRIM, 6))
    # The plate: a flat rim along the door and a step down to its outer edge.
    inside = [(-.945, 1.3440), (-.995, 1.3080), (-1.075, 1.2080), (-1.129, 1.1470), (-1.155, 1.1040), (-1.156, 1.0500), (-1.145, .9910), (-1.120, .9470)]
    step_ = [(-1.000, 1.3380), (-1.030, 1.3050), (-1.119, 1.2050), (-1.193, 1.1220), (-1.205, 1.0790), (-1.204, 1.0400), (-1.196, .9950), (-1.186, .9480)]
    outer = [(-1.036, 1.3280), (-1.052, 1.3150), (-1.128, 1.2490), (-1.215, 1.1500), (-1.246, 1.1080), (-1.253, 1.0660), (-1.243, .9950), (-1.232, .9480)]
    rows = []
    for p, q, r in zip(*([Vector(v) for v in line] for line in (inside, step_, outer))):
        row_ = []
        for v, d in ((p, -.002), (p.lerp(q, .10), .0065), (q.lerp(p, .06), .0065), (q, .0030), (r.lerp(q, .08), .0030), (r, -.002)):
            h = SIDE_R.shoot(skin, v)
            row_.append(h[0] + h[1] * d)
        rows.append(row_)
    o = sheet(rows, TRIM, SIDE_R.d)
    finish(o, 26)
    out.append(o)
    out.append(laid(skin, SIDE_R, [v for v in inside], .0060, TIRE, .0026))
    return out


def handle(skin, y, z):
    """A slim black pull across a hollow in the paint, with the lock hanging from its rear end."""
    a, b = (SIDE_R.shoot(skin, (v, z))[0] for v in (y - .083, y + .083))
    turn = math.atan2(b.x - a.x, b.y - a.y)
    p, nor, _ = SIDE_R.shoot(skin, (y, z - .001))
    lean = -math.atan2(nor.z, nor.x)
    out = [box(p + nor * .0130, (.013, .1680, .0230), SATIN, .0035, 2, rot=(0, lean, -turn))]
    for v in (y + .074, y - .074):
        q, n, _ = SIDE_R.shoot(skin, (v, z - .001))
        out.append(box(q + n * .0050, (.018, .0190, .0210), SATIN, .003, 1, rot=(0, lean, -turn)))
    q, n, _ = SIDE_R.shoot(skin, (y - .0690, z - .0240))
    return out + [box(q + n * .0080, (.022, .0270, .0270), SATIN, .003, 1, rot=(0, lean, -turn)), turned([(.0180, .0098), (.0225, .0092), (.0230, .0070), (.0222, 0)], 14, CHROME, q, n)]


def mouldings(skin):
    """The broad plastic strip along the flank, cut where the doors open. Its last piece reaches down to the bumper."""
    top_, foot = STRIP
    slant = lambda y0, y1: lambda t: y0 + (y1 - y0) * t       # an end that isn't upright: its place along the car from the foot (0) to the top (1)
    arch = lambda t: .9250 + .0790 * t
    pieces = [(slant(.7640, .7625), arch, 8), (slant(-.1820, -.1835), slant(.7540, .7525), 13), (slant(-.9440, -.9780), slant(-.1940, -.1955), 13), (slant(-1.6540, -1.6540), slant(-.9540, -.9880), 26)]
    out = []
    for back, front, n in pieces:
        rows = []
        for i in range(n + 1):
            k = i / n
            row_ = []
            for t, d in ((0, -.002), (0, .0070), (.045, .0100), (.5, .0108), (.955, .0100), (1, .0070), (1, -.002)):
                y = back(t) + (front(t) - back(t)) * k
                z = foot(y) + (top_(y) - foot(y)) * t
                h = SIDE_R.shoot(skin, (y, z))
                row_.append(h[0] + h[1] * d)
            rows.append(row_)
        # both ends are closed: the last rows go down to the metal
        shut = lambda r, s: [r[0]] + [p + Vector((-.011, s * .0004, 0)) for p in r[1:-1]] + [r[-1]]
        o = sheet([shut(rows[0], -1)] + rows + [shut(rows[-1], 1)], PLASTIC, SIDE_R.d)
        finish(o, 30)
        out.append(o)
    # A seam in the strip of the rear door, right behind the joint.
    out.append(laid(skin, SIDE_R, [(-.2420, .5360), (-.2430, .6220)], .0035, TRIM, .0116, step=.05))
    return out


def rails(skin):
    """The drip rails, white as the roof on top and black below, which end in the air beside the hatch."""
    path = [(.644, .9130, None), (.586, .9760, None), (.500, 1.0580, None), (.384, 1.1690, None), (.301, 1.2415, None), (.229, 1.3040, None), (.184, 1.3310, None), (.145, 1.3470, None), (.100, 1.3560, None), (.022, 1.3630, None), (-.144, 1.3680, None), (-.366, 1.3715, None), (-.673, 1.3680, None),
            (-.916, 1.3600, .5480), (-1.060, 1.3520, .5460), (-1.130, 1.3455, .5440), (-1.166, 1.3400, .5420), (-1.184, 1.3345, .5400)]
    rows = []
    for i, (y, z, x) in enumerate(path):
        h = SIDE_R.shoot(skin, (y, z - .006))
        p = h[0].copy()
        reach = .0085 + .0075 * smooth(.62, .20, y)
        out_ = max(p.x + reach, x or 0)
        inner = min(p.x - .004, SIDE_R.shoot(skin, (y, z + .003))[0].x - .002) if y > -1.14 else p.x - .004
        q = path[min(i + 1, len(path) - 1)], path[max(i - 1, 0)]
        t = Vector((0, q[1][0] - q[0][0], q[1][1] - q[0][1])).normalized()
        up = Vector((0, -t.z, t.y)) if t.y > 0 else Vector((0, t.z, -t.y))
        m = Vector((0, y, z))
        rows.append([Vector((a, 0, 0)) + m + up * u for a, u in ((p.x - .004, -.0110), (out_ - .0020, -.0090), (out_, -.0060), (out_, -.0015), (out_ - .0035, .0015), (inner, .0060))])
    # The front end lies close to the metal, the rear end is closed by a black cap.
    o = sheet(rows + [[rows[-1][0].lerp(rows[-1][-1], k / 5) + Vector((0, -.001, 0)) for k in range(6)]], PAINT, SIDE_R.d)
    o.data.materials.append(mat(TIRE))
    for i, f in enumerate(o.data.polygons):
        if i % 5 == 0 or i >= 5 * (len(rows) - 1):
            f.material_index = 1
    finish(o, 40)
    return [o]


def sides(skin):
    out = frames(skin) + mouldings(skin)
    # The lower parts of the joints between the doors and the line along the sill count as emblems: with the body, the simplified version drops them.
    foot = [Vector((y, LIP_Z(y) + .0075)) for y in (.8480, .60, .30, 0, -.30, -.60, -.9080)]
    for line in (FRONT_JOINT, MIDDLE_JOINT, REAR_JOINT):
        fine = smooth_line(line, 5)
        for part in ([p for p in fine if p.y > .590], [p for p in fine if p.y < .640]):
            out.append(badges.marked(1)(laid)(skin, SIDE_R, part, .0050, TIRE, .0028))
    out.append(badges.marked(1)(laid)(skin, SIDE_R, foot, .0040, TRIM, .0022))
    for y, z in HANDLES:
        out += handle(skin, y, z)
    # The panel before the windscreen reaches down over the wing as far as the door.
    out.append(gap(skin, smooth_line([(.6190, .9500), (.6340, .9300), (.6520, .9090), (.6680, .8930)], 3), .0045, FROM_TOP, .010))
    out.append(gap(skin, smooth_line([(.900, .8830), (.885, .8860), (.862, .8885), (.766, .8940), (.652, .9000)], 3), .0045, SIDE_R, .015))
    out.append(gap(skin, smooth_line(HATCH_JOINT, 4), .0070, FROM_BACK))
    return out


def lid(skin, screen):
    """The bonnet with its joints, the slots behind it, the nozzle and the single wiper."""
    ys = (.944, 1.02, 1.13, 1.26, 1.40, 1.50, 1.60, 1.69, 1.742)
    out = both([gap(skin, smooth_line([(JOINT_X(y), y) for y in ys], 4), .0058)])
    out.append(gap(skin, [(x, .9400) for x in np.linspace(-.6190, .6190, 25)], .0050))
    edge = smooth_line([Vector((x, y)) for x, y, _ in PLASTIC_END[:4]], 4)
    out.append(gap(skin, [(-p.x, p.y - .001) for p in edge[:0:-1]] + [(p.x, p.y - .001) for p in edge], .0038))
    slots = []
    for k in range(9):
        x = .0610 + .0375 * k
        slots.append(patch("slot", skin, FROM_TOP, rounded([(x - .0095, .8750), (x + .0095, .8750), (x + .0125, .9190), (x - .0065, .9190)], .003, 2), TIRE, .0014, .05))
    out += badges.marked(2)(lambda: both(slots))()
    at_, _, _ = FROM_TOP.shoot(skin, (0, 1.060))
    out.append(turned([(-.002, .0080), (.006, .0075), (.010, .0045), (.011, 0)], 8, TIRE, at_, (0, -.2, 1)))
    return out + swab(skin, screen, (0, .8890), .270, (.612, 1.052), (.170, 1.006))


def mirror():
    """There is one on the driver's side only: a black housing on a foot below the window."""
    back, front = [(.716, .958), (.706, 1.058), (.832, 1.064), (.838, .962)], [(.728, .970), (.722, 1.044), (.818, 1.050), (.824, .974)]
    rows = []
    for line, y, r in ((back, .366, .016), (back, .396, .016), (front, .452, .014)):
        rows.append([Vector((p.x, y + .10 * (p.x - .77), p.y)) for p in rounded(line, r, 3)])
    n = len(rows[0])
    o = solid(make("mirror", [v for r in rows for v in r], [[i * n + k, i * n + (k + 1) % n, (i + 1) * n + (k + 1) % n, (i + 1) * n + k] for i in range(2) for k in range(n)] + [list(range(n)), list(range(2 * n, 3 * n))], SATIN))
    finish(o, 40)
    glass_ = make("glass", [Vector((p.x, .3650 + .10 * (p.x - .77), p.y)) for p in rounded([(.724, .966), (.715, 1.051), (.824, 1.056), (.829, .969)], .010, 3)], [list(range(16))], REFLECTOR)
    if glass_.data.polygons[0].normal.y > 0:
        glass_.data.flip_normals()
    foot = box((.703, .424, .9050), (.050, .088, .046), SATIN, .010, 2)
    arm = box((.742, .420, .9420), (.040, .046, .060), SATIN, .010, 2, rot=(0, .35, 0))
    out = [o, glass_, foot, arm]
    for part in out:
        part.data.transform(Matrix.Scale(-1, 4, (1, 0, 0)))
        part.data.flip_normals()
    return out


# --- Nose ------------------------------------------------------------------------------------

BULB = Vector((.4650, .6330))


def headlamp(at):
    z0, z1 = LAMP_Z
    line = [(.3535, z0 + .0020), (AMBER_IN - .0020, z0 + .0020), (AMBER_IN - .0020, z1 - .0020), (.3535, z1 - .0020)]
    frame = rounded([(*p, .010) for p in line], .01, 3)
    edge = rounded([(*p, .006) for p in badges.grown([Vector(p) for p in line], -.0050)], .006, 3)
    rows = [[at(*a, -.026), at(*a, -.0040), at(*a.lerp(b, .3), -.0015), at(*a.lerp(b, .8), -.0015), at(*b, -.0036)] for a, b in zip(frame, edge)]
    border = badges.marked(1)(sheet)(rows + rows[:1], PRESSED, (0, -1, 0))
    finish(border, 30)
    deep = lambda x, z, d: at(x, z, d - .0036)
    out = [border] + reflector(deep, edge, BULB, (.112, .088))
    for x in np.arange(.366, .560, .0085):       # flutes in a band below, and a fan across the middle
        out.append(hair(deep, [(x, z0 + .0090), (x, z0 + .0260)], .0012))
    for x in np.arange(.392, .546, .0096):
        out.append(hair(deep, [(x + (x - .465) * .10, .6000), (x, .6640)], .0010))
    return out + [hair(deep, [(.362, z), (.562, z)], .0014) for z in (z0 + .0300, .6690)]


def face(parts, skin):
    at = on(skin, FROM_FRONT)
    z0, z1 = LAMP_Z
    right = headlamp(at)
    # The indicator stands in the same unit as the lamp and ends in a slanted edge.
    zs = np.linspace(z0 + .0020, z1 - .0020, 9)
    amber = sheet([[at(AMBER_IN + .0010 + (AMBER_OUT(z) - .0020 - AMBER_IN) * k / 10, z, -.0015 if 0 < k < 10 and 0 < i < 8 else -.0040) for i, z in enumerate(zs)] for k in range(11)], AMBER, (0, -1, 0))
    finish(amber, 14)
    right.append(dimmed(amber, .85))
    flutes = [dimmed(sheet([[at(AMBER_IN + (AMBER_OUT(z) - AMBER_IN) * k + s_ * .0009, z, -.0004) for s_ in (-1, 1)] for z in np.linspace(z0 + .005, z1 - .005, 6)], AMBER, (0, -1, 0)), .50) for k in np.linspace(.10, .90, 11)]
    right += badges.marked(2)(lambda: flutes)()
    rows = [[at(AMBER_OUT(z) - .0030, z, -.030), at(AMBER_OUT(z) - .0024, z, -.0010), at(AMBER_OUT(z) + .0006, z, .0004), at(AMBER_OUT(z) + .0030, z, -.0010)] for z in np.linspace(z0 - .001, z1 + .001, 9)]
    right.append(sheet(rows, TRIM, (-1, -1, 0)))
    parts += both(right)
    # The grille: five bright bars and a broader one above, all bent back at both ends, before a dark panel with ribs, and a grey lip below.
    def y_of(x, z, d):
        a = abs(x)
        return at(0, z, 0).y - BOW(z) * a * a + d + (.0125 if a < .3165 else .0125 - .0235 * (a - .3165) / (.3490 - .3165))

    def rod(z, high, thick, material, out=0.0):
        rows = []
        for x in (-.3495, -.3165, -.21, -.105, 0, .105, .21, .3165, .3495):
            rows.append([Vector((x, y_of(x, z, d + out), z + h)) for h, d in ((-high / 2, -thick), (-high / 2, -.0016), (-high * .22, 0), (high * .22, 0), (high / 2, -.0016), (high / 2, -thick))])
        o = sheet(rows, material, (0, -1, 0))
        finish(o, 34)
        return o
    parts += [rod(.6870, .0125, .016, RIM, .0010)] + [rod(z, .0056, .014, RIM) for z in (.6560, .6270, .5985, .5700)] + [rod(.5405, .0130, .020, PLASTIC, .0015)]
    parts.append(sheet([[Vector((x, y_of(x, z, -.036), z)) for z in (GRILLE_Z, .62, z1)] for x in (-.349, -.3165, -.15, 0, .15, .3165, .349)], TIRE, (0, -1, 0)))
    ribs = [box((x, y_of(x, .615, -.017), .614), (.0030, .026, .145), TRIM) for x in (-.2700, -.1620, -.0540, .0540, .1620, .2700)]
    parts += badges.marked(2)(lambda: ribs)()
    parts += badges.chevrons(badges.Place(Vector((0, y_of(0, .614, .0010), .6140)), (0, 1, .16)), .0740, .560, .400, RIM, .0110)


# --- Tail ------------------------------------------------------------------------------------

def around(skin, z, x0, y1, n):
    """Points of the skin at one height, from x0 on the tail round the corner to y1 on the flank, at even distances."""
    c, line = Vector((.600, -1.600, z)), []
    for x in np.linspace(x0, .600, 9):
        line.append(skin.hit(Vector((x, -3, z)), Vector((0, 1, 0)))[:2])
    for a in np.linspace(.02, math.pi / 2, 46):
        e = Vector((math.sin(a), -math.cos(a), 0))
        line.append(skin.hit(c + e, -e)[:2])
    line = [h for h in line if h[0].y < y1 or h[0].x < .60]
    line.append(skin.hit(Vector((2, y1, z)), Vector((-1, 0, 0)))[:2])
    at_ = np.cumsum([0] + [(q[0] - p[0]).length for p, q in zip(line, line[1:])])
    out = []
    for u in np.linspace(0, at_[-1], n):
        i = min(int(np.searchsorted(at_, u, "right")) - 1, len(line) - 2)
        t = (u - at_[i]) / max(at_[i + 1] - at_[i], 1e-9)
        out.append((line[i][0].lerp(line[i + 1][0], t), line[i][1].lerp(line[i + 1][1], t).normalized()))
    return out


class Lamp(Lens):
    def __init__(self, skin, z0, z1, x0, y1, n=41):
        self.z0, self.high, self.ahead, self.n, self.rows = z0, z1 - z0, -1, n, {}
        self.row = lambda z: around(skin, z, x0, y1, n)


def tail(parts, skin):
    x0, z0, z1 = LAMP_B
    glass = Lamp(skin, z0, z1, x0, TAIL_END)
    long, proud = glass.line(.5)[1], .0140
    s, t = (lambda x: (x - x0) / long), (lambda z: (z - z0) / (z1 - z0))

    def piece(xa, xb, za, zb, material, cols, end=None, out=0.0, flutes=4):
        zs = np.linspace(0, 1, flutes + 1)
        o = glass.field(s(xa) if xa else .004, end or s(xb), t(za), t(zb), material, cols, list(zs), lambda i, k: proud + out - (.0010 if k in (0, flutes) else 0))
        finish(o, 14)
        return dimmed(o, DEEP.get(material, .8))
    mid, last = .6035, .996
    # Above all is red; below it goes from dark red over the clear lamp to amber, which turns the corner.
    right = [piece(0, 0, mid, z1 - .0020, TAIL, 23, last), piece(0, .4530, z0 + .0020, mid, TAIL, 5), piece(.4530, .5540, z0 + .0020, mid, PRESSED, 7), piece(.5540, 0, z0 + .0020, mid, AMBER, 15, last)]
    right.append(glass.field(s(.4580), s(.5490), t(z0 + .0060), t(mid - .0040), PRESSED, 5, 3, lambda i, k: proud - .0040))
    right.append(piece(.4830, .5250, .6170, .6680, RED, 3, None, .0016, 2))
    right.append(glass.band([Vector(p) for p in [(a, 0) for a in np.linspace(0, 1, 22)] + [(1, b) for b in (.25, .5, .75)] + [(a, 1) for a in np.linspace(1, 0, 22)] + [(0, b) for b in (.75, .5, .25)]], ((0, -.004), (0, proud - .0015), (.0016, proud - .0002)), RED))
    parts += both(right)
    at = on(skin, FROM_BACK)
    # Joints of the hatch: over the roof, and across above the lamps.
    parts.append(gap(skin, [(x, -1.1530 + .02 * x * x) for x in np.linspace(-.498, .498, 23)], .0060))
    parts.append(laid(skin, FROM_BACK, [(x, .6875) for x in np.linspace(-.6545, .6545, 25)], .0060, TIRE, .0014))
    # The round lock, the wiper beside the middle, badges and number plate.
    p = at(0, .7840, 0)
    parts += [turned([(-.004, .0215), (.0050, .0208), (.0070, .0175), (.0062, .0130)], 24, TRIM, p, (0, -1, 0)), turned([(.0060, .0130), (.0085, .0118), (.0088, .0060), (.0070, 0)], 18, CHROME, p, (0, -1, 0))]
    q, foot = lambda x, z, d: at(x, z, 0) + SIDE_OUT * d, at(-.1500, .9500, 0)
    parts.append(turned([(-.004, .0190), (.010, .0180), (.016, .0140), (.022, .0120), (.024, 0)], 14, TIRE, foot, SIDE_OUT))
    a, b, joint = Vector((-.0450, 1.0460)), Vector((.4180, 1.0740)), Vector((.1650, 1.0640))
    start, end = foot + SIDE_OUT * .020, q(joint.x, joint.y, .026)
    parts += [tube([start, start.lerp(end, .30) + SIDE_OUT * .006, start.lerp(end, .7) + SIDE_OUT * .004, end], .0052, TIRE, 6), tube([q(*a.lerp(b, k), .010) for k in np.linspace(0, 1, 6)], .0042, TIRE, 5), tube([q(*a.lerp(b, k), .020) for k in np.linspace(.12, .88, 5)], .0045, TIRE, 5)]
    left = badges.spot(skin, FROM_BACK, (-.5430, .7255), True)
    parts += badges.label(left, .1660, .0385, "VISA Club", PLATE, TRIM, .0225, .145, bold=.015)
    right_ = badges.spot(skin, FROM_BACK, (.5330, .7275), True)
    parts += [badges.plate(right_, badges.slab_of(.1950, .0385, .0046), TRIM, 0, .003), badges.word(right_.moved(-.0215), "CITRO\u00cbN", .0225, PLATE, .1330, .0028, .0038, bold=.015)] + badges.chevrons(right_.moved(.0720, .0005), .0250, .50, .45, PLATE, .0085)
    *board, text = number_plate(at(0, .6060, .0040), True, TRIM, PLATE, (.4500, .1000), label=PLATE_TEXT)
    parts += board + badges.marked(2)(lambda: [text])()


SIDE_OUT = Vector((0, -.80, .60)).normalized()        # away from the hatch's upper half


# --- Bumpers ---------------------------------------------------------------------------------

BEAM_F = [(.7365, 1.440), (.7365, 1.520), (.7340, 1.600), (.7270, 1.665), (.7195, 1.710), (.7070, 1.748), (.6850, 1.778), (.6500, 1.798), (.5900, 1.814), (.4500, 1.836), (.2500, 1.853), (0, 1.860)]
BEAM_B = [(.7350, -1.480), (.7355, -1.560), (.7325, -1.640), (.7250, -1.700), (.7140, -1.745), (.6950, -1.777), (.6650, -1.795), (.6000, -1.804), (.4000, -1.808), (0, -1.810)]
# (height, how far inside the plan), from below up over the face to the ledge. In front there are two grooves; the edge below follows the arch.
SECTION_F = [(.312, .160), (.298, .105), (.300, .086), (.330, .058), (.370, .034), (.4055, .0170), (.4085, .0190), (.4115, .0145), (.440, .0060), (.4745, .0012), (.4775, .0050), (.4805, .0006), (.505, 0), (.5195, .0025), (.5290, .0110), (.5480, .0420), (.5480, .1200)]
SECTION_B = [(.400, .180), (.3790, .070), (.3790, .036), (.3860, .0250), (.4400, .0100), (.5000, .0010), (.5220, 0), (.5320, .0035), (.5390, .0140), (.5420, .0400), (.5420, .1200)]
END_F, END_B = Curve((.29, 1.587), (.31, 1.582), (.411, 1.555), (.496, 1.502), (.514, 1.488), (.57, 1.440)), Curve((.37, -1.532), (.40, -1.529), (.482, -1.511), (.517, -1.482), (.55, -1.470))


def bumper(front, level=None):
    half, prof, end = (BEAM_F, SECTION_F, END_F) if front else (BEAM_B, SECTION_B, END_B)
    a, b = (1.70, 1.830) if front else (1.70, 1.795)
    if level:
        half = [half[i] for i in (((0, 3, 5, 7, 11) if front else (0, 3, 5, 9)) if level == "far" else ((0, 4, 7, 11) if front else (0, 5, 9)))]
        prof = [prof[i] for i in ((0, 2, 5, 12, 15) if front else (0, 2, 6, 9))]
        line = plan(half, 0)
    else:
        line = plan(half, 2)
    rows, y0 = [], abs(half[0][1])
    for p in line:
        k = smooth(a, b, abs(p.y))
        inward = Vector((-math.copysign(min(1, abs(p.x) / .60) * (1 - .45 * k), p.x) * (.40 + .60 * k), -math.copysign(k, p.y)))
        slant, low = 1 - smooth(y0, y0 + .17, abs(p.y)), (.020 * smooth(.66, .30, abs(p.x)) if front else 0)
        rows.append([Vector((p.x + inward.x * d, p.y + inward.y * d + slant * (end(z) - half[0][1]), z - low * smooth(.40, .31, z) + (.012 * smooth(1.76, 1.60, abs(p.y)) * smooth(.50, .548, z) if front else 0))) for z, d in prof])
    n, m = len(rows), len(prof)
    o = solid(make("bumper", [v for r in rows for v in r], [[i * m + k, i * m + (k + 1) % m, (i + 1) * m + (k + 1) % m, (i + 1) * m + k] for i in range(n - 1) for k in range(m)] + [list(range(m)), list(range((n - 1) * m, n * m))], PLASTIC))
    if not level:
        finish(o, 40)
        for e in o.data.edges:
            i, k = sorted(v % m for v in e.vertices)
            if i == k and i in ((5, 6, 7, 9, 10, 11) if front else (2, 7)):
                e.use_edge_sharp = True
    return o


def bumpers(parts, skin):
    ahead, behind_ = bumper(True), bumper(False)
    painted(ahead, FROM_FRONT, [(-.306, .3180), (.306, .3180), (.284, .3850), (-.284, .3850)], TIRE)       # the opening for the air
    parts += [ahead, behind_]
    on_, back = Skin(ahead), Skin(behind_)
    parts.append(laid(on_, FROM_FRONT, [(-.309, .3160), (.309, .3160)], .0060, PLASTIC, .0050, crown=.003))
    p = FROM_FRONT.shoot(on_, (0, .4420))[0]
    *board, text = number_plate(p + Vector((0, .0070, 0)), False, TRIM, PLATE, (.4500, .0880), label=PLATE_TEXT)
    parts += board + badges.marked(2)(lambda: [text])()
    # At the rear two small square covers.
    square = rounded([(.5440, .4500), (.5860, .4500), (.5860, .4900), (.5440, .4900)], .005, 2)
    cover = laid(back, FROM_BACK, square, .0024, TRIM, .0010, closed=True)
    parts += badges.marked(2)(lambda: both([cover]))()
    # What closes the view behind the bumpers, the engine, the tank and the box of the exhaust, and its pipe on the left.
    parts += [box((0, 1.655, .430), (1.18, .20, .17), TIRE, .012, 1), box((0, -1.590, .455), (1.18, .20, .14), TIRE, .012, 1), box((0, 1.24, .275), (.62, .56, .10), TIRE, .03, 1), box((.10, -1.42, .370), (.60, .30, .11), TIRE, .03, 1)]
    parts.append(tube([(-.10, -1.560, .345), (-.36, -1.600, .345)], .070, PLASTIC, 14))
    pipe = [Vector(p) for p in ((-.340, -1.600, .352), (-.420, -1.640, .350), (-.480, -1.700, .347), (-.530, -1.765, .344))]
    out = (pipe[-1] - pipe[-2]).normalized()
    parts += [badges.marked(1)(tube)(smooth_line(pipe, 2), .0190, PLASTIC, 12), turned([(.0010, .0185), (.0014, .0165), (.0008, 0)], 14, TIRE, pipe[-1], out)]


# --- Wheel and cabin -------------------------------------------------------------------------

def pressing():
    """The pressed disc with ten oval openings around the hub cap."""
    hole_ = [(8.0 * math.cos(a), .1270 + .0100 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 14, endpoint=False)]
    edge = [(18, .1270), (18, .1430), (9, .1430), (4.5, .1430), (0, .1430), (-4.5, .1430), (-9, .1430), (-18, .1430), (-18, .1270), (-18, .0800), (-6, .0800), (0, .0800), (6, .0800), (18, .0800)]
    edge = [edge[(i) % 14] for i in range(14)]
    high = Curve((.075, .0215), (.088, .0262), (.105, .0290), (.127, .0290), (.137, .0255), (.143, .0200))
    verts, faces, kinds = [], [], []
    for k in range(10):
        start, n = len(verts), 14
        near = [(u * 1.12, .1270 + (r - .1270) * 1.16) for u, r in hole_]
        ring_ = sorted(range(14), key=lambda i: math.atan2((edge[i][1] - .1270) * 60, edge[i][0]) % (2 * math.pi))
        for line, drop in (([edge[i] for i in ring_], 0), (near, .0006), (hole_, .0030), (hole_, .0120)):
            for u, r in line:
                a = math.radians(36 * k + u + 90)
                verts.append((high(r) - drop, math.cos(a) * r, math.sin(a) * r))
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
    """The silver steel wheel with its large chrome cap, which has the lid of the hub in its middle."""
    t = .067
    tire = [(.050, .174), (.062, .190), (t, .213), (.064, .238), (.052, .258), (.027, RADIUS), (.023, .2605), (.018, RADIUS)]
    parts = [spin([(x, r, TIRE if i else None) for i, (x, r) in enumerate(tire + [(-x, r) for x, r in tire[::-1]])], 28), pressing(),
             spin([(.0120, .0700, None), (.0120, .1450, TIRE)], 18),
             spin([(.0560, 0, None), (.0560, .0120, CHROME), (.0540, .0150, CHROME), (.0480, .0165, TRIM), (.0470, .0200, RIM), (.0465, .0350, CHROME), (.0430, .0550, CHROME), (.0360, .0720, CHROME), (.0270, .0815, CHROME), (.0220, .0820, CHROME)], 24),
             spin([(.0200, .1430, None), (.0080, .1490, STEEL), (.0090, .1520, STEEL), (.0400, .1560, STEEL), (.0480, .1610, STEEL), (.0510, .1690, STEEL), (.0560, .1730, RIM), (.0555, .1775, RIM), (.0500, .1785, RIM), (-.054, .177, TRIM), (-.054, 0, TRIM)], 28)]
    for o in parts:
        finish(o, 34)
    return join("wheel", parts)


def interior(parts, skin):
    cabin(parts, SEAT_AT, [-.20, math.pi + .20], .330, .900, .620, shelf=(-1.27, .905, .36), pod=.225, pleats=6)
    CAR.beside_wheels(parts)
    parts += looking_glass(.150, 1.265, (0, 1.345))


def filler(skin):
    """The round black cap on the right rear wing, across the upper edge of the strip."""
    at_, nor, _ = SIDE_R.shoot(skin, (-1.4900, .6560))
    return [turned([(-.002, .0470), (.0145, .0465), (.0180, .0435), (.0175, .0250), (.0150, .0220), (.0145, 0)], 28, TRIM, at_, nor)]


# --- From afar -------------------------------------------------------------------------------

ROUGH_F = [(.846, .215), (.862, .365), (.960, .540), (1.120, .640), (1.290, .642), (1.450, .558), (1.550, .400), (1.580, .215)]
ROUGH_B = [(-.906, .215), (-.930, .400), (-1.000, .445), (-1.150, .478), (-1.330, .512), (-1.470, .524), (-1.525, .440), (-1.536, .215)]


def traffic(level):
    far = level == "far"
    stations = [REAR, -1.69, -1.62, -1.42, -1.20, -1.08, -.92, .85, 1.20, 1.55, 1.74, FRONT] if far else [REAR, -1.67, -1.17, -.92, .15, .85, 1.55, 1.77, FRONT]
    k, arches = 3 if far else 6, [ROUGH_F, ROUGH_B] if far else [a[:1] + a[2:6] + a[7:] for a in (ROUGH_F, ROUGH_B)]
    arches = [[p for p in a[:-1] for _ in range(k)] + a[-1:] for a in arches]
    few = [[p[:2] for p in line] for line in PANES]
    glass = [[few[0][i] for i in (0, 3, 5, 8, 9, 13, 15)], [few[1][i] for i in (0, 2, 4, 6)], [few[2][i] for i in (0, 2, 4, 8, 9, 11)]]
    parts, hull = light(COACH, level, stations, arches, [], ((FROM_FRONT, GLASS_AT.outline(.024)), (FROM_BACK, REAR_GLASS)), CAR.inner + .01, .322)
    band = [BLACK_BAND[i] for i in ((0, 4, 9, 14, 17, 24, 26, 28) if far else (0, 9, 15, 24, 28))]
    parts += both([decal(hull, SIDE_R, band, SATIN, .006)] + [decal(hull, SIDE_R, p, GLASS, .010) for p in glass])
    z0, z1 = LAMP_Z
    top_, foot = STRIP
    strip_ = [(-1.65, foot(-1.65)), (-1.47, foot(-1.47)), (-1.42, foot(-1.42)), (.930, foot(.93)), (1.000, top_(1.0)), (-1.65, top_(-1.65))]
    parts += both([decal(hull, SIDE_R, strip_, PLASTIC, .008)])
    parts += [decal(hull, FROM_FRONT, mirror_x([(0, .7440), (.605, .7280), (.650, .7050), (.690, .6300), (.700, .5400), (0, .5300)]), PLASTIC, .005), decal(hull, FROM_FRONT, box_of(-.349, .349, .535, .700), TRIM, .009), decal(hull, FROM_BACK, box_of(-.357, .357, .5300, .6830), TRIM, .005)]
    right = [decal(hull, FROM_FRONT, box_of(.354, AMBER_IN, z0, z1), LAMP, .010), decal(hull, FROM_FRONT, [(AMBER_IN + .003, z0), (.655, z0), (.612, z1), (AMBER_IN + .003, z1)], AMBER, .010),
             decal(hull, SIDE_R, box_of(-1.76, TAIL_END, .605, .680), TAIL, .006), decal(hull, SIDE_R, box_of(-1.76, TAIL_END, .530, .603), AMBER, .006),
             decal(hull, FROM_BACK, box_of(.360, .702, .605, .680), TAIL, .008), decal(hull, FROM_BACK, box_of(.360, .452, .530, .603), TAIL, .008), decal(hull, FROM_BACK, box_of(.453, .553, .530, .603), PRESSED, .008), decal(hull, FROM_BACK, box_of(.554, .702, .530, .603), AMBER, .008)]
    parts += both(right)
    if far:
        parts += [decal(hull, FROM_BACK, [(x, z) for x, z in ((-.590, .927), (.590, .927), (.459, 1.338), (-.459, 1.338))], SATIN, .003)]
    else:         # it casts the shadow of the near car as well: across the waist of the flank its long faces would lie outside the real skin, and shade it in patches
        for o in parts:
            for v in (o.data.vertices if o else ()):
                v.co.x *= .985
    return [o for o in parts if o] + [bumper(True, level), bumper(False, level), box((0, REAR - .010, .606), (.46, .012, .100), TRIM)]


def build():
    parts, panes = [], []
    skin = CAR.shell(parts, panes, bays, [(TIRE, lambda c, n, z: z < BOTTOM(c.y) + .003)], colours)
    crisp(parts[0])
    parts += both(sides(skin) + rails(skin)) + mirror() + lid(skin, skin) + filler(skin)
    face(parts, skin)
    tail(parts, skin)
    bumpers(parts, skin)
    interior(parts, skin)
    return done(parts, panes, wheel())


def bright(p):
    """The cups behind the door handles are painted, and so is the sill, where single points right below the doors' edge came out black."""
    if abs(p.x) > .63 and .26 < p.z < .42 and -.93 < p.y < .87:
        return .50
    return .42 if .64 < abs(p.x) < .74 and any(abs(p.y - y) < .058 and abs(p.z - z) < .036 for y, z in HANDLES) else 0


if __name__ == "__main__":
    run(Spec("visa", AXLE, RADIUS, .134, TRACK, .176, lambda p: True, lift=.016, far_only=traffic, disc=STEEL, far_glass=False, bright=bright), build)
