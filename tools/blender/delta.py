"""Lancia Delta 1300 LX of 1984 (type 831): Giugiaro's five-door wedge with the one-piece bumpers of November 1982. Run as in carkit.py.

Measured in eleven photos of nine cars at once. What makes the shape: flat panels that meet in crisp folds, one below the windows that runs on as the edge of the wing and one halfway down the doors, a narrow ledge from
arch to arch, a face that stands upright below the edge of the bonnet, a wide flat rear pillar with slots beside the door, and bumpers in the colour of the body with a thick black strip.
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import badges
from audi80 import Way, laid
from classic_wheels import mesh, polar, spin
from family import *
from talbot1308 import hair, reflector, swab

AXLE, TRACK, RADIUS = 1.2375, (.700, .700), .275
REAR, FRONT = -1.826, 1.914
SEAT_AT = (.330, -.130, .470)
PLATE_TEXT = "2716 SM 75"

# --- The lines of the body, all over the place along the car ---------------------------------

# Along the middle: the hatch, the roof up to the windscreen, and the bonnet.
CENTRE = Curve((REAR, .9050), (-1.8175, .9210), (-1.800, .9330), (-1.770, .9520), (-1.700, .9965), (-1.600, 1.0560), (-1.490, 1.1180), (-1.380, 1.1775), (-1.250, 1.2460), (-1.170, 1.2900), (-1.130, 1.3130), (-1.105, 1.3255), (-1.080, 1.3335), (-1.040, 1.3390), (-1.000, 1.3420),
               (-.895, 1.3530), (-.610, 1.3635), (-.446, 1.3632), (-.244, 1.3578), (-.041, 1.3475), (.100, 1.3380), (.200, 1.3290), (.350, 1.3120))
LID = Curve((.780, .9250), (.900, .9110), (.985, .9000), (1.045, .8945), (1.286, .8705), (1.466, .8490), (1.586, .8310), (1.705, .8110), (1.800, .7910), (1.855, .7760), (1.885, .7660), (1.900, .7580), (1.910, .7480), (FRONT, .7350))
CROWN = Curve((-1.35, 0), (-1.25, .012), (-1.12, .038), (-1.05, .034), (-1.00, .022), (-.895, .026), (-.61, .034), (-.446, .038), (-.244, .044), (-.041, .052), (.10, .062), (.20, .072), (.35, .088), (.40, .088))         # how much lower the roof is towards the sides, times x squared: it is nearly flat, as six photos agree that look along it
JOINT = [(.780, .7100, .8800), (.886, .7060, .8710), (1.050, .6970, .8560), (1.120, .6940, .8495), (1.352, .6820, .8240), (1.584, .6680, .7970), (1.728, .6620, .7750), (1.800, .6600, .7620), (1.850, .6620, .7500), (1.868, .6630, .7410), (1.880, .6635, .7290)]      # of bonnet and wing: along the car, out, up
CREASE_X = Curve((.90, .4450), (1.00, .4430), (1.20, .4350), (1.50, .4240), (1.864, .4040), (1.93, .4000))      # the pressed line on the bonnet

WIDE = Curve((-1.85, .7450), (-1.78, .7640), (-1.72, .7720), (-1.60, .7820), (-1.45, .7895), (-1.215, .7980), (-.90, .8045), (-.60, .8080), (-.25, .8090), (.20, .8075), (.50, .8044), (.786, .7985), (.95, .7924), (1.10, .7840), (1.25, .7720), (1.40, .7564), (1.55, .7378), (1.70, .7169),
             (1.80, .7020), (1.87, .6912), (1.93, .6816))      # the fold halfway up the side is where the car is widest; ahead of the doors all four lines bend evenly, or the wing mirrors waves
SHOULDER = Curve((-1.85, .7200), (-1.74, .7420), (-1.60, .7530), (-1.345, .7660), (-1.245, .7690), (-.90, .7710), (-.25, .7715), (.50, .7725), (.786, .7722), (.95, .7700), (1.10, .7648), (1.25, .7556), (1.40, .7427), (1.55, .7265), (1.70, .7078), (1.80, .6940), (1.87, .6839), (1.93, .6748))
FOLD_Z = Curve((-1.85, .7170), (-1.245, .7165), (-.70, .7089), (-.25, .7052), (.20, .7018), (.50, .6979), (.77, .6923), (.95, .6874), (1.10, .6827), (1.25, .6774), (1.40, .6714), (1.55, .6646), (1.70, .6566), (1.80, .6506), (1.87, .6461), (1.93, .6419))
SHOULDER_Z = Curve((-1.85, .9140), (-1.245, .9126), (-.70, .9059), (-.25, .8927), (.20, .8745), (.50, .8610), (.77, .8479), (.95, .8379), (1.10, .8279), (1.25, .8157), (1.40, .8008), (1.55, .7829), (1.70, .7617), (1.80, .7457), (1.87, .7325), (1.93, .7200))
LEDGE_Z = Curve((-1.85, .6120), (-1.50, .6105), (-1.40, .6080), (-1.028, .6000), (-.247, .5900), (.798, .5760), (.994, .5725), (1.50, .5685), (1.66, .5667), (1.87, .5630))      # the upper edge of the narrow ledge from arch to arch
LOW = Curve((-1.85, .430), (-1.50, .340), (-1.35, .300), (-1.0, .264), (-.25, .2555), (.75, .2490), (1.05, .2470), (1.42, .265), (1.55, .320), (1.87, .400))
TUCK = Curve((0, 0), (.030, .0015), (.07, .0055), (.15, .0185), (.21, .034), (.258, .051), (.275, .056), (.335, .074), (.40, .090))      # how far the doors draw in below the ledge
SILL_Z = Curve((-1.0, .3160), (-.80, .3135), (-.50, .3100), (-.20, .3050), (.20, .3020), (.75, .2990), (.95, .2970))      # where the doors end

LEAN = Curve((-1.85, .620), (-1.60, .600), (-1.345, .575), (-1.10, .535), (-.90, .490), (-.30, .462), (.25, .458), (.80, .450))      # of the windows and the rear pillar
ABOVE = Curve((-1.35, .0060), (-1.15, .0070), (-.25, .0080), (.40, .0120), (.77, .0220))      # the foot of the windows lies this much higher than the fold below them
WITHIN = Curve((-1.35, .0060), (-1.20, .0180), (-.25, .0210), (.30, .0260), (.70, .0430), (.80, .0480))      # and this much further in

BOW_F = Curve((0, 0), (.20, .0030), (.40, .0130), (.60, .0280), (.663, .0360), (.680, .0440), (.690, .0530), (.700, .0650), (.720, .0900), (.80, .190))      # how far the front bends back towards its corners
BOW_B = Curve((0, 0), (.35, .0040), (.57, .0130), (.66, .0185), (.695, .0235), (.720, .0325), (.742, .0480), (.758, .0680), (.80, .130))

SCREEN = Windscreen((.561, .337, 1.286, .010, .026), (.735, .797, .895, .124, .032), (.706, .886, .871, .099, .029), ((.744, .895), (.572, 1.286)), .030, (.060, .050), tight=.012, curl=.3, reach=1.06)


def nosing(s):
    return smooth(1.50, 1.90, s)


def aft(s):
    return smooth(-1.10, -1.62, s)


TRUE = {}


def true(s):
    """Where the flank of a station lies: both ends bend back towards their corners."""
    if s not in TRUE:
        a, b = s - .15, s + .15
        for _ in range(40):
            y = (a + b) / 2
            x = WIDE(y)
            a, b = (y, b) if y + nosing(s) * BOW_F(x) - aft(s) * BOW_B(x) < s else (a, y)
        TRUE[s] = a
    return TRUE[s]


def station(y, x):
    """The station of which a point x out lies at y."""
    a, b = y - .15, y + .15
    for _ in range(40):
        s = (a + b) / 2
        a, b = (s, b) if s - nosing(s) * BOW_F(x) + aft(s) * BOW_B(x) < y else (a, s)
    return a


def upper(s):
    """The same just below the windows, where the stations beside the windscreen are bent."""
    return true(s) - SCREEN.swept(.745, s)


JOINT_X, JOINT_Z = (Curve(*[(station(row[0], row[1]), row[k]) for row in JOINT]) for k in (1, 2))


def on_wing(s):
    return smooth(.74, .86, upper(s))


def under_bumper(y):
    """Behind the bumpers the flank runs further in."""
    return smooth(1.440, 1.485, y) * .050 + smooth(-1.420, -1.465, y) * .060


def sunk(d):
    """x of a line that lies d below the lower edge of the ledge."""
    return lambda s: WIDE(true(s)) + .0035 - TUCK(d(s) if callable(d) else d) - under_bumper(true(s))


def below(d, n=1, fine=False):
    """A line d below the ledge, unless the bottom rises above it."""
    z = lambda s: max(LEDGE_Z(true(s)) - .017 - d, LOW(true(s)) + .012 + (.30 - d) * .10)
    return Line(z, sunk(lambda s: LEDGE_Z(true(s)) - .017 - z(s)), n, fine=fine)


def door_end(e, x=0.0, fine=False):
    """The edge of the door above the black strip of the sill, and the strip itself."""
    z = lambda s: max(SILL_Z(true(s)) + e, LOW(true(s)) + .008 + e * .05)
    return Line(z, lambda s: sunk(lambda s: LEDGE_Z(true(s)) - .017 - z(s))(s) - x, 1, fine=fine)


def ledge(e, x, fine=False):
    return Line(lambda s: LEDGE_Z(true(s)) + e, lambda s: WIDE(true(s)) + x - under_bumper(true(s)) * (1 if e < -.014 else 0), 1, fine=fine)


def side(t, d=0.0, n=1, fine=False):
    """A line between the fold (t = 0) and a little below the shoulder, or the shoulder itself (1), d metres higher: the panel is as good as flat."""
    def z(s):
        a, b = FOLD_Z(true(s)), SHOULDER_Z(upper(s))
        return b + d if t == 1 else a + (b - .0420 - a) * t

    def x(s):
        a, b = FOLD_Z(true(s)), SHOULDER_Z(upper(s))
        k = (z(s) - a) / (b - a)
        return WIDE(true(s)) * (1 - k) + SHOULDER(upper(s)) * k + .0035 * k * (1 - k)
    return Line(z, x, n, fine=fine)


def foot(s):
    """(x, z) where the plane of the windows begins."""
    y = upper(s)
    return SHOULDER(y) - WITHIN(y), SHOULDER_Z(y) + ABOVE(y)


VENT = Vector((-1.3440, .9200)), Vector((-1.2400, .9170)), Vector((-.9260, 1.2860)), Vector((-1.0180, 1.2840))      # the panel between rear door and rear pillar: rear foot, front foot, front head, rear head


def on_vent(u, v):
    """A place on it: u from its rear edge (0) to its front one (1), v from foot to head. Seen from the side both edges are bowed a little towards the tail."""
    a, b, c, d = VENT
    return a.lerp(b, u).lerp(d.lerp(c, u), v) - Vector(((.0120 - .0060 * u) * 4 * v * (1 - v), 0))


def bulge(y, z):
    """Windows and pillar are not flat from foot to head. Halfway up, two photos from behind and one from the side put the rear pillar some 2 cm further out than a plane would be; the windows are bowed by less than 1 cm."""
    z0, z1 = SHOULDER_Z(y) + ABOVE(y), min(1.290, CENTRE(y) - .015)
    if z <= z0 or z1 <= z0:
        return 0
    v = (z - .92) / .366
    a, b = on_vent(0, v).x, on_vent(1, v).x
    t = min(1, (z - z0) / (z1 - z0))
    return (.0070 + .0140 * smooth(1.75, .55, (y - a) / (b - a))) * 4 * t * (1 - t) * min(1, (z1 - z0) / .37) ** 2


def up(z, n=1, fine=False):
    """The cabin leans in from there. Ahead of it the flank goes on a little beyond the edge of the wing."""
    def high(s):
        return foot(s)[1] if z is None else max(z, foot(s)[1] + .006)

    def x(s):
        (a, b), y, k = foot(s), upper(s), on_wing(s)
        return (a - LEAN(y) * (high(s) - b) + bulge(y, high(s))) * (1 - k) + (SHOULDER(y) - .22 * (high(s) - SHOULDER_Z(y))) * k
    return Line(high, x, n, fine=fine)


LINES = [Line(lambda s: LOW(true(s)), lambda s: sunk(lambda s: LEDGE_Z(true(s)) - .017 - LOW(true(s)))(s) + .004, 1), door_end(-.0240, .0015, True), door_end(-.0205, .0035, True), door_end(-.0060, .0015, True), door_end(-.0030, .0045, True), door_end(0), below(.205, 1, True), below(.150, 1), below(.080, 1, True), below(.030, 1, True),
         below(.0030, 1, True), ledge(-.0170, .0035), ledge(0, -.0085), ledge(.0030, -.0085, True), Line(lambda s: (LEDGE_Z(true(s)) + FOLD_Z(true(s))) / 2, lambda s: WIDE(true(s)) - .0035, 1, True), Line(lambda s: FOLD_Z(true(s)) - .0025, lambda s: WIDE(true(s)) - .0002, 1), Line(lambda s: FOLD_Z(true(s)) + .0025, lambda s: WIDE(true(s)) - .0004, 1, True),
         side(.28, 0, 1, True), side(.60), side(.90, 0, 1, True), side(1, -.0380, 1, True), side(1, -.0300, 1, True), side(1, -.0060, 1, True), side(1), up(None, 1, True), up(.960, 1, True), up(1.02), up(1.10, 1, True), up(1.18, 1), up(1.25, 1, True), up(1.30), up(1.42)]


def lid_z(x, s):
    """The bonnet between the joints: a nearly level middle, and beyond the pressed line a slope down to the wings."""
    a, c, jx, jz = abs(x), CREASE_X(s), JOINT_X(s), JOINT_Z(s)
    z = LID(s) - .0055 * min(a / c, 1) ** 2
    if a > c:
        t = (a - c) / (jx - c)
        step = .0045 * smooth(c, c + .005, a) * smooth(.97, 1.03, s) * smooth(1.895, 1.875, s)
        z -= step * (1 - t) + (z - jz) * (.55 * t + .45 * t * t)
    return z


def top(x, s):
    a = abs(x)
    if s > .6:
        jx = JOINT_X(s)
        return JOINT_Z(s) - .030 * (a - jx) if a >= jx else lid_z(x, s)
    a = min(a, .60)
    return CENTRE(s) - CROWN(s) * a * a - .010 * smooth(-1.25, -1.0, s) * (a / .56) ** 8


CORNER_W = Curve((REAR, .012), (-1.80, .020), (-1.74, .030), (-1.60, .036), (-1.25, .034), (-1.10, .030), (.60, .030))
CORNER_H = Curve((REAR, .010), (-1.80, .018), (-1.74, .028), (-1.60, .034), (-1.25, .032), (-1.10, .030), (.60, .030))
EDGE = {}


def edge(s):
    """(half width, height) where flank and top meet."""
    if s not in EDGE:
        x = COACH.flank(s)
        z = COACH.edge(s, x)
        EDGE[s] = x(z), z
    return EDGE[s]


def corner(s):
    if s < .74:
        return CORNER_W(s), CORNER_H(s)
    x, z = edge(s)
    return max(.018, min(.046, x - JOINT_X(s) - .010)), max(.008, z - SHOULDER_Z(upper(s)) - .002)


def push(z):
    """The tail stands furthest back at the fold: above and below it leans forward."""
    return .0150 * max(0, min(1, (.7160 - z) / .108)) + .0045 * max(0, min(1, (z - .7160) / .161))


def warp(x, y, z):
    a = abs(x)
    back = smooth(REAR + .10, REAR, y)
    return x, y - nosing(y) * BOW_F(a) + aft(y) * BOW_B(a) + back * (.0060 * smooth(.886, .914, z) + .0035 * smooth(.882, .877, z) + push(z) + .038 * smooth(.60, .45, z)) - smooth(1.80, FRONT, y) * .05 * smooth(.56, .44, z), z


def across(s):
    """Where the columns of the top lie: on the bonnet two stand beside the pressed line and one at the joint."""
    if s < .74:
        return [0, .03, .07, .13, .21, .31, .43, .56, .70, .85, 1]
    full = edge(s)[0] - corner(s)[0]
    c, j = CREASE_X(s), min(JOINT_X(s), full - .002)
    xs = [full, j, (j * .7 + c * .3), (j * .35 + c * .65), c + .0050, c, c * .80, c * .55, c * .30, c * .12, 0]
    return [1 - x / full for x in xs]


STATIONS = [REAR, -1.8245, -1.8215, -1.8175, -1.812, -1.805, -1.795, -1.782, -1.766, -1.745, -1.720, *np.linspace(-1.690, -1.250, 11), -1.215, -1.185, -1.160, -1.140, -1.122, -1.105, -1.090, -1.070, -1.045, -1.01, -.96, *np.linspace(-.90, .12, 10), .18,
            1.02, 1.06, 1.12, 1.19, *np.linspace(1.27, 1.63, 7), 1.68, 1.72, 1.755, 1.785, 1.81, 1.83, 1.847, 1.862, 1.875, 1.886, 1.895, 1.902, 1.9075, 1.9115, FRONT]
COACH = Coach(STATIONS, LINES, top, corner, across, warp, .006, .006, bevel=lambda s: .35 * smooth(.74, .60, s), screen=SCREEN)
COACH.valley = "flat"
COACH.cols = {None: ([.30, .60, .80, .88, .93, .965, .985, 1], [.25, .50, .72, .86, .93, .97, 1]), "far": 0, "tiny": 0}

# --- Openings --------------------------------------------------------------------------------

ARCH_F = smooth_line([(.9230, .235), (.9215, .290), (.9340, .372), (.9610, .443), (1.0120, .517), (1.0850, .578), (1.1600, .6120), (1.2350, .6220), (1.3000, .6140), (1.3550, .6005), (1.4100, .5740), (1.4500, .5380), (1.4900, .5020), (1.5250, .4600), (1.5500, .4080), (1.5650, .3500), (1.5720, .290), (1.5720, .235)], 2)
ARCH_B = smooth_line([(-.9000, .235), (-.9030, .300), (-.9150, .380), (-.9460, .455), (-.9900, .5150), (-1.0450, .5720), (-1.1150, .6060), (-1.2000, .6225), (-1.2900, .6245), (-1.3600, .6130), (-1.4100, .5870), (-1.4800, .5350), (-1.5250, .4700), (-1.5500, .400), (-1.5600, .320), (-1.5620, .235)], 2)
TRIM_F = [(.6940, .8660), (.2560, 1.2620), (-.0100, 1.2800), (-.2650, 1.2890), (-.2120, .8960)]      # the outer edge of the bright frames around the side windows
TRIM_B = [(-.3330, 1.2880), (-.6200, 1.2890), (-.9130, 1.2840), (-1.1920, .9215), (-.7500, .9120), (-.2990, .9000)]
GLASS_F, GLASS_B = (badges.grown([Vector(p) for p in line], -.0200) for line in (TRIM_F, TRIM_B))
BACKLIGHT = mirror_x([(0, 1.3060, .5), (.2400, 1.3030, .3), (.4700, 1.2920, .035), (.5430, 1.1400, .5), (.6150, 1.0020, .050), (.3000, 1.0000, .3), (0, 1.0000, .5)])


def wider(path, d=.013):
    """The arch cut into the skin is a little larger than the opening: whatever the simplified versions make of its edge stays behind the lip."""
    a, b = min(p[0] for p in path), max(p[0] for p in path)
    c, r, top_ = (a + b) / 2, (b - a) / 2, max(p[1] for p in path)
    return [Vector((c + (p[0] - c) * (r + d) / r, p[1] + d * smooth(.25, top_, p[1]))) for p in path]


CAR = Family(COACH, (wider(ARCH_F), wider(ARCH_B)), [GLASS_F, GLASS_B], SCREEN.outline(), BACKLIGHT, (-1.520, .800, .300, (-.800, .600)), .46, None, (.015, .030, .026), (None, None), .012, .05, lips=(None, None), rubber=(TIRE, TIRE), under=-.95, bowed=True)

FRONT_JOINT = [(.7700, .8430), (.7880, .6920), (.7980, .5760), (.7990, .5580), (.7970, .4500), (.7880, .3900), (.7700, .3380), (.7480, .2985)]
MIDDLE_JOINT = [(-.2690, .8930), (-.2540, .7040), (-.2470, .5900), (-.2430, .5730), (-.2440, .4500), (-.2460, .3060)]
REAR_JOINT = [(-1.2450, .9130), (-1.2250, .7800), (-1.2150, .7160), (-1.2080, .6500), (-1.2030, .6350)]


def nose(u, v, d):
    """A point on the face of lamps and grille, d ahead of it."""
    return Vector((u, 1.8970 - FACE(abs(u)) - (.7240 - v) * .05 + d, v))


FACE = Curve((0, 0), (.20, .0030), (.39, .0110), (.53, .0190), (.62, .0250), (.68, .0285), (.72, .0330))
LAMP_AT = [(.3680, .5680, .008), (.6190, .5680, .004), (.6190, .7180, .004), (.3925, .7225, .010)]
AMBER_AT = [(.6225, .5680), (.6840, .5660), (.6730, .7170), (.6225, .7180)]
MOUTH = mirror_x([(0, .7275, .5), (.6600, .7230, .010), (.6770, .7230, .006), (.6880, .5640, .004), (0, .5640, .5)])

TAIL_AT = Way([(0, -1.8225), (.20, -1.8210), (.35, -1.8185), (.57, -1.8095), (.66, -1.8040), (.695, -1.7990), (.720, -1.7900), (.742, -1.7745), (.758, -1.7545), (.766, -1.7300), (.770, -1.6950)], -1)
LAMP_IN = Curve((.606, .5670), (.616, .5675), (.716, .5750), (.808, .6010), (.878, .6220))      # the inner edge of the rear lamp, over the height
LAMP_OUT = Curve((.608, .7515), (.714, .7572), (.807, .7525), (.877, .7490))      # and the outer one
LAMP_Z = (.6080, .7140, .8070, .8770)
PLATE_HOLLOW = mirror_x([(0, .8660, .5), (.3290, .8660, .012), (.3270, .7200, .012), (0, .7200, .5)])
GRIPS = (-.1245, .8095), (-1.0670, .8385)


# --- The pressing ----------------------------------------------------------------------------

def paint(hull):
    """The black strip below the doors, and the black bed of the rear lamps."""
    for f in (SIDE_R, SIDE_L):
        ys = np.linspace(.960, -.930, 9)
        painted(hull, f, [(y, SILL_Z(y) - .0012) for y in ys] + [(y, SILL_Z(y) - .0203) for y in ys[::-1]], TIRE)


def shell(parts, panes):
    def more(skin):
        cups = [rounded([(y - .0820, z - .0300), (y + .0820, z - .0300), (y + .0820, z + .0300), (y - .0820, z + .0300)], .012, 3) for y, z in GRIPS]
        return [pocket(skin, FROM_FRONT, rounded(MOUTH, .01), .090, TIRE, .06, lift=.03)] + both([pocket(skin, SIDE_R, [on_vent(u, v) for u, v in ((0, 0), (1, 0), (1, 1), (0, 1))], .0160, PAINT, .05)]) + [pocket(skin, FROM_BACK, rounded(PLATE_HOLLOW, .012, 3), .046, TRIM, .06, draft=.006, lift=.003)] + both([pocket(skin, SIDE_R, line, .018, TRIM, .04, draft=.004, lift=.003) for line in cups])
    dark = [(TIRE, lambda c, n, z: (c.y > 1.46 and c.z < (LEDGE_Z(c.y) - .0005 if c.y < 1.87 else .566) or c.y < -1.43 and c.z < (LEDGE_Z(c.y) - .0005 if c.y > -1.80 else .601)))]
    skin = CAR.shell(parts, panes, more, dark, paint)
    crisp(parts[0])
    right = [*flare(skin, resample([Vector(p) for p in ARCH_F if p[1] > .290 and not (p[0] > 1.3 and p[1] < .560)], .040, False), (1.4400, .5470), (1.4820, .5660)), *flare(skin, resample([Vector(p) for p in ARCH_B if p[1] > .290 and not (p[0] < -1.3 and p[1] < .598)], .040, False), (-1.4090, .5875), (-1.4550, .6070))]
    parts += both(right)
    return skin


def crisp(hull):
    """The pressed line on the bonnet is a step of 4 mm: with the light of the broad panels beside it nobody would see it. It gets that of its own faces."""
    me = hull.data
    normals = [Vector(n.vector) for n in me.corner_normals]
    step = [p.material_index == 0 and .96 < p.center.y < 1.91 and p.normal.z > .3 and -.004 < abs(p.center.x) - CREASE_X(p.center.y) < .009 and p.area < .0070 * max((me.vertices[a].co - me.vertices[b].co).length for a, b in p.edge_keys) for p in me.polygons]
    print("STEP", sum(step))
    for p, k in zip(me.polygons, step):
        if k:
            for li in p.loop_indices:
                normals[li] = p.normal.copy()
    me.normals_split_custom_set([tuple(n) for n in normals])


def flare(skin, path, a, b):
    """The pressed edge of a wheel arch: a flat face that rises out of the flank towards the wheel, broad above and narrow at its foot beside the door.
    Above the bumper it is cut off along the line from `a` to `b`, and the end of the bumper goes on with it."""
    rows, top_ = [], max(p.y for p in path)
    c = (path[0].x + path[-1].x) / 2
    for i, p in enumerate([*path, Vector(a)]):
        t = path[min(i + 1, len(path) - 1)] - path[min(i, len(path)) - 1 if i else 0]
        out = Vector((t.y, -t.x)).normalized() if i < len(path) else (Vector(b) - p).normalized()
        out = -out if out.dot(p - Vector((AXLE if p.x > 0 else -AXLE, .30))) < 0 else out
        k = smooth(.34, top_ - .10, p.y)
        broad, high = (.45 + .55 * k) * (.73 + .37 * smooth(1.05, 1.43, abs(p.x))), (.55 + .45 * k) * min(1, (.8115 - WIDE(p.x)) / .0145)      # from 3 cm beside the door to 4.5 cm beside the bumper, and no further out than the car is wide
        row = []
        for u, h in ((0, -.050), (0, -.006), (0, .0110), (.0015, .0138), (.0045, .0145), (.0385, .0012), (.0410, -.0008)):
            hit = SIDE_R.shoot(skin, p + out * max(u * broad, .0155) if i < len(path) else Vector(a).lerp(b, max(u, .0155) / .0410))
            if hit:
                back = min(u * broad - .0155, 0)
                row.append(hit[0] + Vector((h * high if h > .002 else h, out.x * back, out.y * back)))
        if len(row) == 7:
            rows.append(row)
    o, inner = sheet([row[1:] for row in rows], PAINT, SIDE_R.d), sheet([row[:2] for row in rows], TIRE, SIDE_R.d)      # the metal is folded in by a finger's breadth, behind that it is black
    inner.data.update()
    if sum(f.area * f.normal.dot(Vector((0, f.center.y - (AXLE if c > 0 else -AXLE), f.center.z - .30))) for f in inner.data.polygons) > 0:
        inner.data.flip_normals()       # square to the line of sight, `sheet` can't tell which side is meant: it must face the wheel
    finish(o, 30)
    return [o, inner]


# --- Sides -----------------------------------------------------------------------------------

joint = badges.marked(1)(laid)


def sides(skin):
    out = [joint(skin, SIDE_R, smooth_line([Vector(p) for p in line], 2), .0056, TIRE, .0024) for line in (FRONT_JOINT, MIDDLE_JOINT, REAR_JOINT)]
    out += windows(skin) + slots(skin)
    for y, z in GRIPS:
        out += handle(skin, y, z)
    # The repeater on the wing, with a dark edge.
    at_ = Vector((.9340, .6555))
    for w, h, m, d in ((.0490, .0135, TIRE, .0030), (.0450, .0100, AMBER, .0080)):
        o = patch("repeater", skin, SIDE_R, rounded([(at_.x + a * w, at_.y + b * h) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))], .003, 2), m, d, .03)
        out.append(dimmed(o, .7) if m == AMBER else o)
    return [o for o in out if o]


def frame(skin, line, d, width, material, offset, corners=.012):
    """A strip along the outline of a window, d inside its bright frame."""
    ring_ = [Vector(p) for p in rounded(badges.grown([Vector(p) for p in line], -d), corners, 2)]
    return badges.marked(1)(laid)(skin, SIDE_R, ring_, width, material, offset, closed=True)


def windows(skin):
    """A bright frame around each window, the black gaps beside them, the bar before the small pane and the drip rail."""
    out = []
    for line in (TRIM_F, TRIM_B):
        out.append(frame(skin, line, -.0030, .0070, TIRE, .0026, .014))
    out.append(frame(skin, TRIM_B, .0060, .0120, RIM, .0050, .010))
    # That of the front window ends at the pillar: there the bright strip lies further out, and the edge of the window is black.
    ring_ = resample([Vector(p) for p in rounded(badges.grown([Vector(p) for p in TRIM_F], -.0060), .010, 2)], .02)
    p0, p1 = Vector(TRIM_F[0]), Vector(TRIM_F[1])
    away = (p1 - p0).normalized()
    keep = [abs((p - p0).x * away.y - (p - p0).y * away.x) > .0120 for p in ring_]
    k = next(i for i in range(len(ring_)) if keep[i] and not keep[i - 1])
    ring_ = [p for p, yes in zip(ring_[k:] + ring_[:k], keep[k:] + keep[:k]) if yes]
    def carried(a, b, y):
        """The line from a through b, carried on as far as the strip on the pillar."""
        return a.lerp(b, (y - a.x) / (b.x - a.x))
    low_first = ring_[0].y < ring_[-1].y
    if low_first:
        ring_ = ring_[::-1]
    ring_ = [carried(ring_[3], ring_[2], .2700), *ring_[1:-1], carried(ring_[-4], ring_[-3], .7340)]
    out.append(badges.marked(1)(laid)(skin, SIDE_R, ring_, .0120, RIM, .0050))
    out.append(badges.marked(1)(laid)(skin, SIDE_R, [p0 + away * .012 + Vector((-.0060, -.0070)), p1 - away * .006 + Vector((-.0060, -.0070))], .0210, TIRE, .0034))
    out.append(patch("corner", skin, SIDE_R, [(.2500, 1.2760), (.2560, 1.2620), (.6940, .8660), (.7480, .8610)], TIRE, .0024, .06))
    # In front the frame of the door goes on down the pillar, to the upper end of the joint.
    a, b = Vector((.2620, 1.2750)), Vector((.7640, .8520))
    for w, m, d, e in ((.0230, TIRE, .0026, .0030), (.0165, RIM, .0056, 0)):
        away = (b - a).normalized()
        out.append(badges.marked(1)(laid)(skin, SIDE_R, [a + Vector((-away.y, away.x)) * (.0040 + e), b + Vector((-away.y, away.x)) * (.0020 + e)], w, m, d))
    # The bar that parts the small pane from the large one.
    z = Curve((-.9, .945), (-.89, 1.26))
    at_ = lambda y, v, d: SIDE_R.shoot(skin, (y, v))[0] + Vector((d, 0, 0))
    for dy, w, m, d in ((0, .0290, TIRE, .0016), (.0005, .0170, TRIM, .0046)):
        rows = [[at_(-.8835 + dy + s * w / 2, v, d) for s in (-1, 1)] for v in np.linspace(.9280, 1.2730, 6)]
        out.append(sheet(rows, m, SIDE_R.d))
    # The drip rail: a black strip with a bright cap, from the rear pillar to the windscreen.
    rail_ = [(-1.1330, 1.2970), (-1.0800, 1.3005), (-1.0200, 1.3035), (-.8800, 1.3085), (-.7000, 1.3120), (-.4000, 1.3130), (-.1500, 1.3090), (.0800, 1.2995), (.2400, 1.2860), (.2950, 1.2760)]
    line = smooth_line([Vector((y, min(v, COACH.rim(y) - .0045 - .0135 * smooth(-1.10, -1.00, y)))) for y, v in rail_], 2)
    out += [strip(skin, SIDE_R, [p - Vector((0, .0080)) for p in line], .0120, .0060, TIRE, .05), strip(skin, SIDE_R, line, .0130, .0110, RIM, .05)]
    return out


def slots(skin):
    """The panel between rear door and rear pillar has two long grooves. Their front walls are open below the middle: the stale air leaves the cabin there."""
    section = [(.012, -.010), (.012, -.0015), (.040, .0030), (.100, .0028), (.125, -.0005), (.270, -.0100), (.355, -.0010), (.380, .0028), (.450, .0028), (.475, -.0005), (.610, -.0100), (.690, -.0010), (.715, .0028), (1.000, .0024), (1.030, -.012)]
    vs = (.012, .055, .545, .985)
    proud = lambda u, v: .0085 * smooth(.55, 1, u) * smooth(1.05, .25, v)      # towards its foot the front edge stands out from the door

    found = {}

    def at_(u, v, d):      # laid from edge to edge: on the skin itself the grooves took over its facets
        if v not in found:
            hits = [SIDE_R.shoot(skin, on_vent(x, v)) for x in (0, .5, 1)]
            found[v] = [h[0] for h in hits], sum((h[1] for h in hits), Vector()).normalized()
        (a, m, b), out_ = found[v]
        return a.lerp(b, u) + (m - (a + b) / 2) * 4 * u * (1 - u) + out_ * (d + (proud(u, v) if d > -.0105 or .2 < u < .8 else 0))
    out = []
    for k, (v0, v1) in enumerate(zip(vs, vs[1:])):
        for i, (a, b) in enumerate(zip(section, section[1:])):
            steps = 5 if k else 1      # the pillar is bowed
            out.append(sheet([[at_(u, v, d) for u, d in (a, b)] for v in np.linspace(v0, v1, steps + 1)], TIRE if k == 1 and i in (5, 10) else PAINT, SIDE_R.d))
    o = join("vent", out)
    finish(o, 12)
    return [badges.marked(1)(lambda: o)(), joint(skin, SIDE_R, [on_vent(1.060, .97), *[on_vent(1.060, v) for v in (.8, .6, .4, .2, .02)], on_vent(1.00, -.012), on_vent(-.030, -.012), *[on_vent(-.030, v) for v in (.2, .4, .6, .8, 1)]], .0070, TIRE, .0030)]


def handle(skin, y, z):
    """A dark tray with a flat bright flap in its front half."""
    hit = SIDE_R.shoot(skin, (y, z + .0330))[0]
    low_ = SIDE_R.shoot(skin, (y, z - .0330))[0]
    lean = math.atan2(hit.x - low_.x, hit.z - low_.z)
    c = (hit + low_) / 2
    place = badges.Place(c, Vector((math.cos(lean), 0, -math.sin(lean))), (0, 0, 1))
    w, h = .0885, .0365
    outer, inner_ = rounded([(-w, -h), (w, -h), (w, h), (-w, h)], .015, 4), rounded([(-w + .0090, -h + .0090), (w - .0090, -h + .0090), (w - .0090, h - .0090), (-w + .0090, h - .0090)], .009, 4)
    rows = [[place(*a, -.004), place(*a, .0040), place(*a.lerp(b, .35), .0060), place(*a.lerp(b, .80), .0055), place(*b, -.012)] for a, b in zip(outer + outer[:1], inner_ + inner_[:1])]
    border = badges.marked(1)(sheet)(rows, TRIM, SIDE_R.d)
    finish(border, 40)
    out = [border]
    for x0, x1 in ((-.0200, .0300), (.0325, .0765)):      # the flap and its push button
        out.append(badges.plate(place, rounded([(x0, -.0240), (x1, -.0240), (x1, .0240), (x0, .0240)], .003, 2), RIM, -.012, -.0010))
    return out


def solid_of(rows, material, angle=40):
    """A closed body from rings of points."""
    n = len(rows[0])
    vs = [tuple(v) for row in rows for v in row]
    fs = [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(len(rows) - 1) for j in range(n)] + [tuple(range(n)), tuple((len(rows) - 1) * n + j for j in range(n))]
    o = solid(mesh(vs, fs, [material] * len(fs)))
    finish(o, angle)
    return o


def mirror(skin):
    """A single black mirror, on the driver's door."""
    # Its foot fills the front corner of the window and narrows to the inner end of the housing. Each row: rear and front corner below, front and rear corner above.
    rows = []
    for x, a, b, c, d, r in ((-.6720, (.5550, .8680), (.7280, .8640), (.5920, .9920), (.5620, .9960), .004), (-.7050, (.5520, .8690), (.7180, .8650), (.5900, .9880), (.5560, .9940), .006), (-.7350, (.5480, .8710), (.6900, .8670), (.5920, .9800), (.5520, .9860), .008),
                             (-.7600, (.5450, .8730), (.6600, .8690), (.5950, .9750), (.5490, .9810), .010), (-.7800, (.5400, .8750), (.6280, .8780), (.6020, .9730), (.5430, .9820), .012), (-.7900, (.5340, .8750), (.6080, .8840), (.6060, .9730), (.5340, .9850), .014),
                             (-.8600, (.5210, .8740), (.5950, .8840), (.5950, .9740), (.5210, .9860), .016), (-.9200, (.5150, .8750), (.5810, .8850), (.5810, .9710), (.5150, .9830), .016), (-.9340, (.5200, .8810), (.5680, .8910), (.5680, .9640), (.5200, .9760), .013)):
        rows.append([Vector((x, *p)) for p in rounded([a, b, c, d], r, 2)])
    return [solid_of(rows, TRIM), patch("foot", skin, SIDE_L, [(.7350, .8660), (.5750, .8690), (.5750, .9900), (.5900, .9880)], TRIM, .0070, .06), box((-.8600, .5200, .9300), (.1400, .0040, .0960), REFLECTOR, .001, 1, rot=(0, 0, .16))]


def flap_(skin):
    """The square lid over the filler, on the left only."""
    line = rounded([(-1.4480, .8860), (-1.4760, .7460), (-1.6260, .7500), (-1.5960, .8890)], .008, 3)
    lock_ = (-1.5950, .8200)
    at_, nor, _ = SIDE_L.shoot(skin, lock_)
    return [joint(skin, SIDE_L, line, .0044, TIRE, .0024, closed=True), turned([(-.002, .0080), (.0020, .0076), (.0030, .0040), (.0026, 0)], 10, RIM, at_, nor)]


# --- Bonnet, roof and hatch ------------------------------------------------------------------

LIP = Frame((0, 2, 2), (1, 0, 0), (0, -1, -1), (0, -.5, .5))


def lid(skin, screen):
    """The bonnet with its joints and its two rows of slots, the nozzles and the wipers."""
    side_ = [(row[1], row[0]) for row in JOINT[1:-2]]
    out = both([joint(skin, FROM_TOP, smooth_line([Vector(p) for p in side_], 3), .0066, TIRE, .0027, step=.012, tol=.0002)])
    out += both([joint(skin, LIP, [Vector((x, (z - y) * 1.0)) for y, x, z in JOINT[-4:]], .0066, TIRE, .0027, step=.006, tol=.0002)])
    out.append(joint(skin, FROM_TOP, [Vector(SCREEN.between(1, x)) for x in np.linspace(-.7060, .7060, 29)], .0050, TIRE, .0026, step=.012, tol=.0002))
    out += both([joint(skin, FROM_TOP, [Vector((.7060, .8860)), Vector((.7400, .7920)), Vector((.7640, .7720))], .0046, TIRE, .0026, step=.012, tol=.0002)])
    for s in SIDES:      # two blocks of eleven slots before the nozzles
        for i in range(11):
            x = .0720 + i * .0276
            out.append(badges.marked(1)(laid)(skin, FROM_TOP, [Vector((s * (x + .0120), 1.0460)), Vector((s * x, 1.1480))], .0130, TIRE, .0020))
    for x in (-.2530, .2530):
        at_, nor, _ = FROM_TOP.shoot(skin, (x, .9570))
        out.append(box(at_ + nor * .006, (.0150, .0150, .0150), TIRE, .003, 1))
    for how in (((-.5850, .8910), -.3600, (-.0200, .9895), (-.4400, .9640)), ((.0030, .9470), .2200, (.5800, .9490), (.1400, .9990))):
        out += swab(skin, screen, *how)
    return [o for o in out if o]


HATCH = [(.5620, .6040), (.5620, .6160), (.5700, .7160), (.5960, .8080), (.6160, .8800), (.6840, .8840), (.6840, .9140), (.6760, .9450), (.6660, .9770), (.6150, 1.0910), (.5650, 1.2020), (.5170, 1.3050)]      # its joint, seen from behind: around the lamp and up beside the window


def hatch(skin):
    above = [Vector(p) for p in HATCH if p[1] > .882]
    out = both([joint(skin, FROM_BACK, smooth_line(above, 3), .0056, TIRE, .0026, step=.012, tol=.0002)])
    p = on(skin, FROM_BACK)
    # A thin bright bead on the seal of the rear window.
    out.append(badges.marked(2)(ribbon)(skin, FROM_BACK, badges.grown([Vector(p[:2]) for p in rounded(BACKLIGHT, .05)], .0065), .0036, STEEL, .0050, True, .035, .0010))
    # The wiper: its pivot stands on the right, and the blade lies along the foot of the glass towards the left. Beside it the shield.
    at_, nor, _ = FROM_BACK.shoot(skin, (.1600, .9790))
    out += [turned([(-.004, .0230), (.0030, .0220), (.0060, .0165), (.0240, .0120), (.0280, .0090), (.0290, 0)], 12, TIRE, at_, nor), tube([at_ + nor * .024, p(.1050, 1.0030, .027), p(-.0100, 1.0300, .027), p(-.2100, 1.0340, .019)], .0058, TIRE, 6),
            tube([p(x, z, .012) for x, z in ((-.4450, 1.0220), (-.3400, 1.0250), (-.2200, 1.0265), (-.1100, 1.0260), (-.0150, 1.0240))], .0046, TIRE, 5), tube([p(x, z, .0190) for x, z in ((-.3700, 1.0270), (-.2200, 1.0300), (-.0800, 1.0285))], .0042, TIRE, 5)]
    out += shield(badges.spot(skin, FROM_BACK, (0, .9530), True), .0640)
    return [o for o in out if o]


def spoiler(skin):
    """The flat lip at the rear edge of the roof, in the colour of the body: it goes on level where the hatch falls away."""
    rows_up, rows_low = [], []
    half = .5150
    z_at = lambda x, y: FROM_TOP.shoot(skin, (x, y))[0].z
    for x in (*np.linspace(-half, -.44, 5), *np.linspace(-.36, .36, 9), *np.linspace(.44, half, 5)):
        k, a = smooth(half, .46, abs(x)), abs(x) / half
        z0, ye = z_at(x, -1.000), -1.1580 + .030 * (1 - k) + .010 * a ** 2
        ze = max(z0 - .0005 - .010 * a ** 3 - .010 * (1 - k), z_at(x, max(ye, -1.118)) + .0010 + .009 * k)
        face = .0025 + .0045 * k
        rows_up.append([Vector((x, -.9950, z0 - .0010)), Vector((x, -1.0050, z0 + .0012 * k)), Vector((x, -1.0800, (z0 + ze) / 2 + .0025 * k)), Vector((x, ye + .004, ze)), Vector((x, ye, ze - .0025)), Vector((x, ye, ze - face))])
        rows_low.append([Vector((x, ye, ze - face)), Vector((x, ye + .010, ze - face - .0010)), Vector((x, ye + .036, z_at(x, ye + .036) - .003))])
    a, b = sheet(rows_up, PAINT, (0, 0, -1)), sheet(rows_low, PAINT, (0, 0, 1))
    finish(a, 40)
    finish(b, 40)
    return [a, b]


# --- Badges ----------------------------------------------------------------------------------

@badges.emblem
def shield(place, h):
    """Lancia's shield: a bright edge around a blue field, with the wheel and the flag on the lance in it."""
    half = [(0, .50), (.20, .492), (.34, .46), (.43, .40), (.465, .30), (.46, .12), (.42, -.05), (.34, -.22), (.22, -.36), (.10, -.455), (0, -.50)]
    outline = [(x * h, y * h) for x, y in half] + [(-x * h, y * h) for x, y in half[-2:0:-1]]
    small = [(x * .84, y * .84 + .008 * h) for x, y in outline]
    r, c = .345 * h, .09 * h
    out = [badges.plate(place, outline[::-1], RIM, 0, .0035), badges.plate(place, small[::-1], INK, .0030, .0040)]
    out.append(badges.plate(place, badges.circle(r, 20, 0, c), PLATE, .0036, .0046))
    for a in (math.pi / 2, -math.pi / 2, math.pi / 4, 3 * math.pi / 4, -math.pi / 4, -3 * math.pi / 4):
        out.append(badges.stroke(place, [(.20 * r * math.cos(a), c + .20 * r * math.sin(a)), (.96 * r * math.cos(a), c + .96 * r * math.sin(a))], .050 * h, INK, .0042, .0052))
    out.append(badges.plate(place, [(-.36 * h, c - .100 * h), (.36 * h, c - .100 * h), (.36 * h, c + .100 * h), (-.36 * h, c + .100 * h)], INK, .0044, .0058))
    out.append(badges.stroke(place, [(-.27 * h, c), (.27 * h, c)], .060 * h, PLATE, .0052, .0064))
    return out


def slab(x, y, w, h):
    return [(x, y), (x + w, y), (x + w, y + h), (x, y + h)]


# The thin-and-thick letters of the badges, which no font of Blender has. Each is some pieces in a square 1 high: (width, outlines, pen lines with the width at every point).
GLYPHS = {
    "L": (.62, [slab(.10, 0, .15, 1), slab(0, 0, .37, .045), slab(0, .955, .37, .045), slab(.2, 0, .40, .045), [(.50, 0), (.62, 0), (.62, .27), (.59, .27)]], []),
    "X": (.74, [[(.05, 1), (.23, 1), (.69, 0), (.51, 0)], [(.56, 1), (.60, 1), (.17, 0), (.13, 0)], slab(0, .955, .30, .045), slab(.45, .955, .27, .045), slab(.02, 0, .27, .045), slab(.44, 0, .30, .045)], []),
    "A": (.72, [[(.33, 1), (.40, 1), (.66, 0), (.49, 0)], [(.33, 1), (.36, 1), (.12, 0), (.08, 0)], slab(.18, .30, .28, .04), slab(0, 0, .22, .045), slab(.42, 0, .30, .045)], []),
    "N": (.76, [[(.06, 1), (.22, 1), (.68, 0), (.60, 0)], slab(.10, 0, .04, .95), slab(.62, .05, .04, .95), slab(0, .955, .20, .045), slab(0, 0, .25, .045), slab(.51, .955, .25, .045)], []),
    "C": (.64, [[(.57, .66), (.60, .66), (.60, .98), (.57, .98)]], [([(.585, .72), (.52, .90), (.38, .965), (.22, .87), (.145, .50), (.22, .13), (.38, .035), (.52, .09), (.60, .26)], [.03, .04, .05, .11, .16, .11, .05, .04, .03])]),
    "I": (.36, [slab(.105, 0, .15, 1), slab(0, 0, .36, .045), slab(0, .955, .36, .045)], []),
    "1": (.42, [slab(.16, 0, .15, 1), slab(.05, 0, .37, .045), [(.02, .80), (.17, .93), (.17, 1), (.14, 1), (.02, .84)]], []),
    "3": (.60, [], [([(.09, .83), (.18, .94), (.30, .965), (.43, .89), (.455, .75), (.38, .58), (.24, .53)], [.10, .05, .04, .11, .14, .08, .03]), ([(.24, .53), (.40, .48), (.495, .27), (.42, .09), (.28, .035), (.15, .07), (.07, .19)], [.03, .08, .15, .11, .04, .05, .10])]),
    "0": (.62, [], [([(.31, .965), (.17, .84), (.115, .50), (.17, .16), (.31, .035), (.45, .16), (.505, .50), (.45, .84), (.31, .965)], [.04, .10, .15, .10, .04, .10, .15, .10, .04])]),
    "d": (.58, [], [([(.50, .88), (.34, .95), (.20, .84), (.30, .66), (.44, .48), (.46, .26), (.36, .07), (.20, .07), (.11, .24), (.16, .46), (.30, .58)], [.05, .06, .09, .08, .11, .12, .07, .07, .12, .09, .05])]),
}


@badges.marked(2)
def lettering(place, text, height, width, material, z0=0.0, z1=.0030):
    advance = [GLYPHS[c][0] + .06 if c in GLYPHS else .34 for c in text]
    k, x, out = width / (sum(advance) - .06), -width / 2, []
    for c, a in zip(text, advance):
        _, loops, pens = GLYPHS.get(c, (0, [], []))
        at_ = lambda p: (x + p[0] * k, (p[1] - .5) * height)
        out += [badges.plate(place, [at_(p) for p in loop], material, z0, z1) for loop in loops]
        out += [badges.stroke(place, [at_(p) for p in badges.curve2(line, 2)], [w_ * (k + height) / 2 for w_ in np.interp(np.linspace(0, len(pen) - 1, (len(pen) - 1) * 2 + 1), range(len(pen)), pen)], material, z0, z1) for line, pen in pens]
        x += a * k
    return out


def name_plate(place, text, w, h, long_):
    """A blue plate with a bright edge and bright letters."""
    out = badges.marked(1)(lambda: [badges.plate(place, badges.slab_of(w, h, .0035), RIM, 0, .0030), badges.plate(place, badges.slab_of(w - .0050, h - .0050, .0022), INK, .0020, .0036)])()
    return out + lettering(place, text, h * .62, long_, PLATE, .0030, .0044)


# --- Nose ------------------------------------------------------------------------------------

BULB = Vector((.5060, .6420))


def headlamp(panes):
    """One wide clear pane with a pale edge, and behind it the bowl and the fine lines of the pressed glass."""
    outline = rounded(LAMP_AT, .008, 4)
    edge_ = [Vector(p) for p in badges.grown(outline, -.0085)]
    rows = [[nose(*a, -.0400), nose(*a, -.0030), nose(*a.lerp(b, .25), -.0006), nose(*a.lerp(b, .85), -.0010), nose(*b, -.0024)] for a, b in zip(outline + outline[:1], edge_ + edge_[:1])]
    border = dimmed(badges.marked(1)(sheet)(rows, PRESSED, (0, -1, 0)), .75)
    finish(border, 40)
    out = [border] + reflector(nose, edge_, BULB, (.105, .074))
    a, b, c, d = [Vector(p[:2]) for p in LAMP_AT]
    glass = lambda u, z, e: nose(u, z, e - .0010)
    for t in np.linspace(.06, .95, 30):
        low_, high_ = a.lerp(b, t), d.lerp(c, t)
        out.append(hair(glass, [low_.lerp(high_, v) for v in (.10, .50, .93)], .0012))
    for v in (.26, .74):
        out.append(hair(glass, [a.lerp(d, v).lerp(b.lerp(c, v), t) for t in np.linspace(.05, .95, 5)], .0013))
    middle = (a + b + c + d) / 4
    rings = [(0, -.0060), (0, -.0010), (.012, .0010), (.045, .0020), (.20, .0026), (.50, .0032), (.80, .0034), (.97, .0034)]
    pane = badges.marked(7)(sheet)([[nose(*p.lerp(middle, k), e) for k, e in rings] for p in outline + outline[:1]], GLASS, (0, -1, 0))
    finish(pane, 50)
    panes += both([pane])
    return out


def sidelight():
    """The amber indicator beside the lamp: a pressed glass with upright ribs, turned a little around the corner."""
    a, b, c, d = [Vector(p) for p in AMBER_AT]
    grid, n = [], 10
    for i in range(n + 1):
        t = i / n
        low_, high_ = a.lerp(b, t), d.lerp(c, t)
        back = -.0070 * t ** 3
        e = -.003 if i in (0, n) else 0
        grid.append([nose(low_.x, low_.y, -.026)] + [nose(*low_.lerp(high_, v), .0005 + back + e) for v in (0, .03, .35, .65, .97, 1)] + [nose(high_.x, high_.y, -.026)])
    grid = [[nose(p.x, p.z, -.026) for p in grid[0]]] + grid + [[nose(p.x, p.z, -.026) for p in grid[-1]]]
    o = dimmed(badges.marked(1)(sheet)(grid, AMBER, (-.2, -1, 0)), .76)
    finish(o, 35)
    out = [o]
    for t in np.linspace(.10, .92, 8):
        h = hair(lambda u, z, e: nose(u, z, .0014 - .0070 * t ** 3), [a.lerp(b, t).lerp(d.lerp(c, t), v) for v in (.05, .95)], .0024)
        h.data.materials[0] = mat(AMBER)
        h.data.attributes["badge"].data.foreach_set("value", [6] * len(h.data.polygons))
        out.append(dimmed(h, .60))
    return out


def grille():
    """Two black bays with upright fins in a broad bright frame, whose middle bar widens upwards to carry the shield."""
    outer = [(-.3590, .5700, .006), (.3590, .5700, .006), (.3840, .7240, .006), (-.3840, .7240, .006)]
    out = []
    bays = []
    for s in SIDES:
        bay = [(.0085, .5795, .008), (.3500, .5795, .010), (.3745, .7150, .012), (.0560, .7150, .022), (.0190, .6680, .030)]
        bays.append([Vector(p) for p in rounded([(s * p[0], p[1], p[2]) for p in (bay if s > 0 else bay[::-1])], .01, 4)])
    edge_ = [Vector(p) for p in rounded(outer, .006, 3)]
    vs, edges = [], []
    for loop in [edge_] + bays:
        n = len(vs)
        line = resample(loop, .05)
        vs += [Vector(p[:2]) for p in line]
        edges += [(n + i, n + (i + 1) % len(line)) for i in range(len(line))]
    v, _, f, *_ = badges.delaunay_2d_cdt(vs, edges, [], 1, 1e-7)
    f = [t for t in f if not any(badges.within(loop, sum((v[i] for i in t), Vector((0, 0))) / 3) for loop in bays)]
    face_ = make("frame", [nose(p.x, p.y, .0010) for p in v], [list(t) for t in f], RIM)
    if sum(p.normal.y * p.area for p in face_.data.polygons) < 0:
        face_.data.flip_normals()
    finish(face_, 30)
    out.append(face_)
    for loop, inside in [(edge_, False)] + [(bay, True) for bay in bays]:      # its rounded outer and inner edges
        rows = [[nose(*p, .0010), nose(*p, -.0060)] for p in loop + loop[:1]]
        o = sheet(rows, RIM, (0, -1, 0))
        deep = sheet([[nose(*p, -.0060), nose(*p, -.0260)] for p in loop + loop[:1]], TIRE, (0, -1, 0))
        # Both sides are seen: the outer wall from outside, the inner one from within the bay.
        mid = sum(loop, Vector((0, 0))) / len(loop)
        turn = sum(f_.normal.dot(Vector((mid.x - f_.center.x, 0, mid.y - f_.center.z))) * f_.area for f_ in o.data.polygons)
        if (turn < 0) == inside:
            o.data.flip_normals()
            deep.data.flip_normals()
        finish(o, 30)
        finish(deep, 30)
        out += badges.marked(1)(lambda: [o, deep])()
    for s in SIDES:
        back = [(.004, .578), (.352, .578), (.376, .716), (.020, .716)]
        out.append(sheet([[nose(s * p[0], p[1], -.0240) for p in pair] for pair in (back[:2], back[:1:-1])], TIRE, (0, -1, 0)))
        bay = bays[0 if s < 0 else 1]
        for x in np.arange(.0160, .3720, .0140):      # the fins lean with the sides of the frame
            zs = [z for z in np.linspace(.5810, .7140, 14) if badges.within(bay, Vector((s * (x + (z - .584) * .18 * x / .35), z)))]
            if len(zs) < 2:
                continue
            lean = lambda z: s * (x + (z - .584) * .18 * x / .35)
            z0, z1 = zs[0] - .004, zs[-1] + .004
            out.append(badges.marked(2)(sheet)([[nose(lean(z) + dx, z, d_) for dx, d_ in ((-.0026, -.022), (-.0016, -.0070), (.0016, -.0070), (.0026, -.022))] for z in (z0, z1)], TRIM, (0, -1, 0)))
    place = badges.Place(nose(0, .6930, .0015), (0, 1, .05), (0, -.05, 1))
    out += shield(place, .0640)
    out += lettering(badges.Place(nose(-.2560, .6120, -.0070), (-.03, 1, .05), (0, -.05, 1)), "LX", .0420, .0640, RIM, 0, .0060)
    return out


def face(parts, panes):
    right = headlamp(panes) + sidelight()
    parts += both(right) + grille()


# --- Tail ------------------------------------------------------------------------------------

def on_lamp(u, z, d):
    """A place on the lamp, u from its inner (0) to its outer edge (1), d in front of the tail."""
    a, b = TAIL_AT.of_x(LAMP_IN(z)), TAIL_AT.of_x(LAMP_OUT(z))
    return TAIL_AT(a + (b - a) * u, z, d) + Vector((0, push(z), 0))


def rear_lamp():
    """Red, amber, red: the glass lies on the corner of the tail in a black bed. The inner part of the lowest field is a reflector with a pattern of points."""
    look, out = Vector((-.35, 1, 0)), []
    z0, z1, z2, z3 = LAMP_Z
    at_ = on_lamp
    us = [0, .15, .30, .45, .56, .66, .75, .83, .90, .96, 1]
    bed = badges.marked(1)(sheet)([[at_(u, z, d) for z, d in ((z0 - .0055, -.012), (z0 - .0050, .0030), (z1, .0030), (z2, .0030), (z3 + .0050, .0030), (z3 + .0055, -.012))] for u in (-.030, *us, 1.028)], TIRE, look)
    finish(bed, 40)
    out.append(bed)
    for a, b, m, light_ in ((z0, z1 - .0018, TAIL, .42), (z1 + .0018, z2 - .0018, AMBER, .36), (z2 + .0018, z3, TAIL, .40)):
        zs = np.linspace(a, b, 4)
        rows = [[at_(u, zs[0] if j == 0 else zs[-1] if j == 5 else zs[j - 1], .0010 if j in (0, 5) or i in (0, len(us) - 1) else .0095) for j in range(6)] for i, u in enumerate([-.002, *us[1:-1], 1.0])]
        rows = [rows[0]] + [[p for p in [at_(.012, z, .0090) for z in (a, *zs, b)]]] + rows[1:-1] + [[at_(.988, z, .0090) for z in (a, *zs, b)]] + [rows[-1]]
        for row, k in zip(rows, range(len(rows))):
            if 0 < k < len(rows) - 1:
                row[0] = row[0] + (row[0] - row[1]).normalized() * .0
        o = badges.marked(1)(sheet)(rows, m, look)
        finish(o, 35)
        out.append(dimmed(o, light_))
        for t in np.linspace(.06, .96, 24):      # fine upright ribs
            h = hair(lambda u, z, e: at_(u, z, .0102), [(t, a + .004), (t, b - .004)], .0085)
            h.data.materials[0] = mat(m)
            h.data.attributes["badge"].data.foreach_set("value", [6] * len(h.data.polygons))
            out.append(dimmed(h, light_ * .70))
    # The reflector, paler than the rest.
    o = badges.marked(1)(sheet)([[at_(u + (.03 if z < .65 else 0) * (u > .2), z, .0106) for z in (z0 + .004, .650, z1 - .006)] for u in (.02, .22, .42)], TAIL, look)
    out.append(dimmed(o, .70))
    return out


def rear(parts, skin):
    parts += both(rear_lamp()) + hatch(skin)
    p = on(skin, FROM_BACK)
    # The black frame around the plate, and a tall clear reversing lamp at either end of the hollow.
    outer, inner_ = rounded(mirror_x([(0, .8790, .5), (.3460, .8790, .014), (.3440, .7090, .014), (0, .7090, .5)]), .012, 3), rounded(PLATE_HOLLOW, .012, 3)
    rows = [[p(a.x, a.y, -.002), p(a.x, a.y, .0060), p(*a.lerp(b, .25), .0085), p(*a.lerp(b, .85), .0080), p(*b, 0) + Vector((0, .010, 0))] for a, b in zip([Vector(q) for q in outer + outer[:1]], [Vector(q) for q in inner_ + inner_[:1]])]
    border = badges.marked(1)(sheet)(rows, TRIM, (0, 1, 0))
    finish(border, 35)
    parts.append(border)
    for s in SIDES:
        y = lambda x: p(.3200 * s, .79, 0).y + .0020 + (.3240 - x) * .12
        zs = (.7220, .7250, .7940, .8610, .8640)
        glass_ = sheet([[Vector((s * x, y(x) + (.0030 if z in (zs[0], zs[-1]) else 0) - .0009 * (i % 2), z)) for z in zs] for i, x in enumerate(np.linspace(.2790, .3240, 12))], PRESSED, (0, 1, 0))
        finish(glass_, 20)
        parts.append(dimmed(badges.marked(1)(lambda: glass_)(), .80))
        parts.append(sheet([[Vector((s * x, y(x) + e, z)) for z in (zs[0], zs[-1])] for x, e in ((.2785, .035), (.2790, .0035), (.3240, .0035))], REFLECTOR, (0, 1, 0)))
    c = Vector((0, p(0, .79, 0).y + .0300, .7900))
    board = number_plate(c, True, TRIM, PLATE, (.5200, .1100), label=PLATE_TEXT)
    parts += board[:-1] + badges.marked(2)(lambda: [board[-1]])()
    # The grip with its lock below the plate.
    place = badges.spot(skin, FROM_BACK, (-.0090, .6560))
    parts += badges.marked(1)(lambda: [badges.plate(place, badges.slab_of(.1550, .0620, .007), TRIM, -.002, .0060), badges.plate(place, badges.slab_of(.0900, .0340, .004, 3, -.0190, -.0030), TIRE, .0050, .0064), badges.plate(place, badges.slab_of(.0900, .0100, .003, 3, -.0190, .0160), TRIM, .0060, .0110)])()
    parts.append(turned([(.0050, .0095), (.0085, .0090), (.0090, .0045), (.0085, 0)], 12, RIM, place(.0500, -.0040), place.out))
    parts += name_plate(badges.spot(skin, FROM_BACK, (-.4570, .6420)), "LANCIA d", .1650, .0320, .1400)
    parts += name_plate(badges.spot(skin, FROM_BACK, (.4450, .6400)), "LX 1300", .1650, .0320, .1400)
    parts.append(joint(skin, FROM_BACK, [(x, .6080) for x in np.linspace(-.64, .64, 9)], .0100, TIRE, .0024))


# --- Bumpers ---------------------------------------------------------------------------------

# Their upper edge and their foot, seen from above, from the right-hand end to the middle: as many points in both.
BEAM_F = [(.7640, 1.4945), (.7615, 1.5300), (.7570, 1.5800), (.7395, 1.6800), (.7260, 1.7600), (.7190, 1.8200), (.7155, 1.8700), (.7125, 1.9050), (.7070, 1.9290), (.6960, 1.9450), (.6660, 1.9535), (.5600, 1.9610), (.4000, 1.9670), (.2000, 1.9710), (0, 1.9720)]
FOOT_F = [(.7200, 1.5800), (.7170, 1.5980), (.7100, 1.6350), (.7000, 1.6750), (.6830, 1.7150), (.6650, 1.7420), (.6520, 1.7580), (.6380, 1.7720), (.6200, 1.7850), (.5950, 1.7970), (.5600, 1.8080), (.4800, 1.8190), (.3500, 1.8250), (.1700, 1.8290), (0, 1.8300)]
BEAM_B = [(.7830, -1.4670), (.7815, -1.5000), (.7800, -1.5800), (.7775, -1.6700), (.7755, -1.7300), (.7725, -1.7700), (.7680, -1.8110), (.7605, -1.8370), (.7455, -1.8545), (.7240, -1.8645), (.6900, -1.8705), (.5600, -1.8760), (.4000, -1.8800), (.2000, -1.8825), (0, -1.8830)]
FOOT_B = [(.7275, -1.5780), (.7235, -1.5920), (.7205, -1.6080), (.7180, -1.6380), (.7130, -1.6740), (.7020, -1.7080), (.6920, -1.7240), (.6800, -1.7340), (.6640, -1.7420), (.6430, -1.7480), (.6000, -1.7530), (.5100, -1.7580), (.3650, -1.7620), (.1800, -1.7650), (0, -1.7660)]
FOOT_BZ = Curve((1.530, .352), (1.558, .342), (1.583, .332), (1.607, .328), (1.635, .343), (1.655, .365), (1.670, .384), (1.685, .400), (1.710, .405))      # how high the foot of the rear one lies, over its way to the tail: behind the wheels a round tongue hangs down, as two photos agree


# Both ends turn out like the lip of the wheel arch above them. Solved in space from three or four photos each, which agree to 2 mm: the outer edge of that lip (how far out,
# and how far from the middle of the car) and the fold where it leaves the side, all over the height.
LIP_F = (Curve((.262, .7000), (.300, .7180), (.330, .7340), (.360, .7470), (.390, .7560), (.420, .7620), (.450, .7700), (.480, .7770), (.510, .7830), (.5415, .7880)),
         Curve((.262, 1.5700), (.275, 1.5600), (.300, 1.5550), (.330, 1.5530), (.360, 1.5510), (.390, 1.5450), (.420, 1.5380), (.450, 1.5290), (.480, 1.5170), (.510, 1.4990), (.5415, 1.4660)))
LIP_B = (Curve((.338, .7310), (.360, .7410), (.390, .7540), (.420, .7650), (.450, .7750), (.480, .7830), (.510, .7870), (.540, .7930), (.5745, .7975)),
         Curve((.338, 1.5630), (.360, 1.5570), (.390, 1.5480), (.420, 1.5390), (.450, 1.5290), (.480, 1.5150), (.510, 1.4950), (.540, 1.4670), (.5745, 1.4260)))
FOLD_F = Curve((.262, 1.5920), (.340, 1.5900), (.380, 1.5835), (.420, 1.5730), (.460, 1.5480), (.500, 1.5230), (.540, 1.4945))
FOLD_B = Curve((.332, 1.5820), (.360, 1.5740), (.390, 1.5640), (.420, 1.5530), (.450, 1.5430), (.480, 1.5310), (.510, 1.5170), (.540, 1.4970), (.580, 1.4600))
# The front one below its upper edge: the height, and how far the surface has gone over to the foot, across the car and on the flanks. Across the car it has an edge below the strip, and from
# there the underside runs back to the lip. On the flanks it runs in to a soft fold above the lip, which stands out again.
DOWN_F = [(.5390, .010, .030), (.5100, .028, .105), (.4460, .070, .38), (.4320, .092, .46), (.4250, .127, .50), (.3900, .437, .72), (.3600, .690, .96), (.3350, .859, 1.16), (.3150, .930, 1.22), (.2900, .965, 1.15), (.2720, .979, 1.05), (.2605, .990, 1.00)]
# The one behind, in shares of the height. On the flanks it leans in evenly, across the car it has a fold below the strip.
DOWN_B = [(.985, .006), (.94, .018), (.83, .055), (.585, .270), (.36, .560), (.20, .810), (.09, .940), (.02, 1.0)]
FACE_B = [(.985, .012), (.94, .025), (.50, .040), (.33, .070), (.285, .110), (.20, .330), (.10, .640), (.02, .930)]
# The shelf above, from its hidden inner side to the edge: how far in and how high. Broad and flat across the car, a steep narrow strip on the flanks.
SHELF_F = [(.110, .0000), (.100, .0130), (.050, .0125), (.020, .0095), (.008, .0052)], [(.045, -.0200), (.032, .0185), (.0110, .0180), (.0062, .0135), (.0025, .0070)]
SHELF_B = [(.110, .0100), (.100, .0240), (.050, .0195), (.020, .0125), (.008, .0060)], [(.045, -.0150), (.034, .0190), (.0105, .0185), (.0060, .0135), (.0025, .0065)]


def loft(rows, material, caps=True):
    """A closed body from rings of points along a path."""
    n, m = len(rows), len(rows[0])
    fs = [[i * m + k, i * m + (k + 1) % m, (i + 1) * m + (k + 1) % m, (i + 1) * m + k] for i in range(n - 1) for k in range(m)]
    return solid(make("bumper", [v for r in rows for v in r], fs + ([list(range(m)), list(range((n - 1) * m, n * m))] if caps else []), material))


def paths(front, n):
    """Points of the upper edge, the way in from there, and points of the foot, from the right-hand end around to the left one."""
    beam, foot_ = (plan(line, n) for line in ((BEAM_F, FOOT_F) if front else (BEAM_B, FOOT_B)))
    ways = []
    for i in range(len(beam)):
        t = beam[min(i + 1, len(beam) - 1)] - beam[max(i - 1, 0)]
        q = Vector((-t.y, t.x)).normalized()
        ways.append(-q if q.dot(-beam[i]) < 0 else q)
    return beam, ways, foot_


def within(p, front, d):
    """A point of the shelf, `d` in from the edge. Square to the edge the shelf would fold over itself in the tight corners."""
    (cx, cy), x, y = (.7240, 1.9520) if front else (.7640, 1.8700), abs(p.x), abs(p.y)
    x, y = (v - d * min(max((v - c) / .2 + 1, 0), 1) for v, c in ((x, cx), (y, cy)))
    return Vector((math.copysign(x, p.x), math.copysign(y, p.y)))


def some(line, level):
    """The points that a bumper needs from afar."""
    half = (0, 5, 7, 9, 12, 14) if level == "far" else (0, 6, 9, 14)
    return [line[i] for i in (*half, *(28 - i for i in half[-2::-1]))]


def high(front, p):
    """The upper edge, which in front drops a little around the corner."""
    return .5435 + .0045 * smooth(.72, .50, abs(p.x)) if front else .5830


def turned_out(front, row, z0, z1, edge_, hand):
    """The end of a bumper, from its inner side to the fold in the side: a lip that turns out towards the wheel, with an edge 4 mm thick. `row` is the first section behind the fold, `edge_` the place
    of the upper edge in it."""
    (lx, ly), fold, sign = LIP_F if front else LIP_B, FOLD_F if front else FOLD_B, 1 if front else -1
    zb, zt = (.2620, .5415) if front else (.3380, .5745)
    out = [[], [], [], [], []]
    for i, v in enumerate(row):
        far_in, last = 0, i - len(row) + 4
        if i < edge_:      # the shelf ends in a line that falls to the tip of the lip
            far_in, z = abs(row[edge_].x) - abs(v.x), zt + .0015 * min(1, (v.z - z0) / .012) if v.z > z0 else zt - .020
        elif last < 0:
            z = zb + (zt - zb) * (v.z - z1) / (z0 - z1)
        else:
            far_in, z = ((.004, zb - .001), (.012, zb + .002), (.034, zb + .020), (.045, zt - .080))[last]
        h = min(max(z, zb), zt)
        x, y = lx(h) - min(far_in, .040), ly(h)
        fold_ = Vector((abs(v.x), fold(v.z) if i >= edge_ else abs(v.y) - .0040, v.z))
        lip = Vector((x + .0005, y + .0045, z))
        for k, p in enumerate((Vector((lx(h) - .045, y + .002, z)), Vector((x - .0040, y - .0008, z)), Vector((x, y, z)), lip, fold_.lerp(lip, .14))):
            out[k].append(Vector((p.x * hand, p.y * sign, p.z)))
    return out


def bumper(front, level=None):
    """One painted piece from wheel to wheel: a soft shelf above, a straight face, below the black strip drawn in to a rolled lower edge, and the lip of the wheel arch at either end."""
    beam, ways, foot_ = paths(front, 0 if level else 2)
    if level:
        beam, ways, foot_ = (some(line, level) for line in (beam, ways, foot_))
    rows, heights = [], []
    at_ = lambda v, z: Vector((v.x, v.y, z))
    for p, q, f in zip(beam, ways, foot_):
        z0, z1 = high(front, p), (.2680 - .0100 * smooth(.66, .40, abs(f.x))) if front else FOOT_BZ(abs(f.y))
        if front:
            k, flank = smooth(1.70, 1.90, p.y), smooth(1.88, 1.78, p.y)
            down = [(z + (z1 - .258) * max(0, 1 - (z - .258) / .08), a * k + b * (1 - k)) for z, a, b in DOWN_F]
        else:
            k, flank = smooth(-1.74, -1.85, p.y), smooth(-1.80, -1.70, p.y)
            down = [(z1 + (z0 - z1) * (h + (h2 - h) * k), t + (t2 - t) * k) for (h, t), (h2, t2) in zip(DOWN_B, FACE_B)]
        shelf = [(d + (d2 - d) * flank, e + (e2 - e) * flank) for (d, e), (d2, e2) in zip(*(SHELF_F if front else SHELF_B))]
        if level:
            shelf, down = [shelf[1], shelf[4]], [down[i] for i in (((1, 5, 8) if front else (1, 3, 5)) if level == "far" else ((5,) if front else (3,)))]
        row = [at_(within(p, front, d), z0 + e) for d, e in shelf] + [at_(p, z0)] + [at_(p.lerp(f, t), z) for z, t in down]
        if level:
            row += [at_(f, z1), at_(f + q * .040, z1 + .020), at_(within(p, front, .110), z0 - .100)]
        else:
            row += [at_(f + q * .004, z1 - .001), at_(f + q * .012, z1 + .001), at_(f + q * .034, z1 + .020), at_(within(p, front, .110 - .060 * flank), z0 - .080)]
        rows.append(row)
        heights.append((z0, z1))
    # Each place of the first section moves along to where the fold is (from afar: to the edge of the lip), and what follows a little less.
    edge_, (z0, z1), half = len(shelf), heights[0], len(rows) // 2
    line = (LIP_F if front else LIP_B)[1] if level else FOLD_F if front else FOLD_B
    begin = [abs(v.y) for v in rows[0]]
    goal = [line(min(v.z, z0)) + (0 if level else .0040) - y for v, y in zip(rows[0], begin)]
    if not level:
        goal[:edge_] = [goal[edge_] - .0050] * edge_
        goal[-4:] = [goal[-5]] * 4
    for row in rows[:half] + rows[half + 1:]:
        for v, e, y in zip(row, goal, begin):
            v.y += e * max(1 - abs(abs(v.y) - y) / .20, 0) * (1 if front else -1)
    if not level:
        rows = turned_out(front, rows[0], z0, z1, edge_, 1) + rows + turned_out(front, rows[-1], z0, z1, edge_, -1)[::-1]
    o = loft(rows, PAINT)
    if not level:
        finish(o, 20)
        blacken(o, lambda c, n, z: abs(c.x) > .60 and (-.8 if front else .8) * n.y > .4 and abs(c.y) < 1.66, TIRE)      # its ends look into the wheel wells
    return o


def black_strip(front, level=None):
    """The thick rubber strip, with a bevelled upper edge. It ends on the flanks before the wheels."""
    beam, ways, foot_ = paths(front, 0 if level else 2)
    if level:
        beam, ways, foot_ = (some(line, level) for line in (beam, ways, foot_))
    stop = 1.7820 if front else -1.7170
    rows = []
    keep = [i for i, p in enumerate(beam) if abs(p.y) > abs(stop) + .004]
    for i in [keep[0] - 1, *keep, keep[-1] + 1]:
        p, q, f = beam[i], ways[i], foot_[i]
        if i < keep[0] or i > keep[-1]:
            a = beam[i + 1] if i < keep[0] else beam[i - 1]
            p = p.lerp(a, (stop - p.y) / (a.y - p.y))
        k = smooth(1.78, 1.91, p.y) if front else smooth(-1.72, -1.84, p.y)      # across the car it is a little narrower than on the flanks
        z0, z1 = (.5230 + .0060 * k, .4265 + .0195 * k) if front else (.5680 + .0070 * k, .4730 + .0150 * k)
        lean = .0150 - .0080 * k if front else .0167 - .0107 * k      # it follows the sides, which lean in
        section = [(.5 * (z0 + z1), .030), (z0 - .001, .030), (z0, .0015), (z0 - .0010, -.0095), (z0 - .0055, -.0130), (z0 - .0090, -.0140), ((z0 + z1) / 2, -.0120), (z1 + .0080, -.0080), (z1 + .0010, -.0030), (z1, .0080), (z1, .030)]
        if level:
            section = [(z0, .020), (z0, -.0140), (z1, -.0090), (z1, .020)]
        end = i in (keep[0] - 1, keep[-1] + 1)
        rows.append([Vector(((p + q * (d + (.006 if end and d < 0 and not level else 0) + lean * (z0 - z) / (z0 - z1))).x, (p + q * (d + lean * (z0 - z) / (z0 - z1))).y + (.0030 * (z0 - z) / .09 * (1 if front else -1)), z)) for z, d in section])
    o = loft(rows, TRIM)
    if not level:
        finish(o, 35)
    return o


def bumpers(parts):
    parts += [bumper(True), bumper(False), black_strip(True), black_strip(False)]
    # The middle of the front strip stands further out, with a stepped end, and carries the plate.
    block = []
    for x in (-.2700, -.2640, 0, .2640, .2700):
        k = 1 if abs(x) < .268 else 0
        y = 1.9750 - .0025 * (x / .27) ** 2
        block.append([Vector((x, y + d, z)) for z, d in ((.5290, -.010), (.5290, .0070 + .003 * k), (.5180, .0150 + .005 * k), (.4700, .0140 + .005 * k), (.4260, .0090 + .005 * k), (.4130, .0020 + .004 * k), (.4130, -.030))])
    o = loft(block, TRIM)
    finish(o, 30)
    parts.append(o)
    *board, text = number_plate(Vector((0, 1.9975, .4690)), False, TRIM, PLATE, (.5200, .1100), label=PLATE_TEXT)
    parts += board + badges.marked(2)(lambda: [text])()
    # What closes the view below: engine and front axle, the rear axle, the tank, the silencer and its pipe on the right.
    parts += [box((0, 1.24, .300), (.66, .66, .10), TIRE, .03, 1), box((0, 1.235, .290), (1.10, .10, .07), TIRE, .02, 1), box((0, -1.235, .300), (1.10, .10, .07), TIRE, .02, 1), box((-.12, -1.465, .375), (.80, .34, .11), TIRE, .03, 1)]
    # Under the rear bumper the sheet that closes the boot, in the colour of the body.
    rows = []
    for x in (-.6050, -.5950, -.5600, *np.linspace(-.48, .42, 7), .5000, .5300, .5380):
        ahead = .070 * (smooth(-.50, -.605, x) if x < 0 else smooth(.46, .538, x)) ** 2
        rows.append([Vector((x, y + ahead, z)) for y, z in ((-1.7000, .4600), (-1.6860, .3850), (-1.6740, .3320), (-1.6690, .3240), (-1.6610, .3215), (-1.6300, .3250))])
    valance = sheet(rows, PAINT, (0, 1, 0))
    finish(valance, 40)
    parts.append(valance)
    # The pipe, cut off at a slant.
    c, ring_ = (.6270, .0250), [math.tau * i / 16 for i in range(16)]
    rows = [[Vector((c[0] + c[1] * math.cos(a), y - lean * math.sin(a), z + c[1] * math.sin(a))) for a in ring_] for y, z, lean in ((-1.5000, .3740, 0), (-1.6000, .3640, .002), (-1.7000, .3540, .004), (-1.7700, .3485, .010), (-1.8570, .3460, .027))]
    end = sheet([[p_ + Vector((0, -.0010, 0)) for p_ in rows[-1]] + [rows[-1][0] + Vector((0, -.0010, 0))], [Vector((c[0], -1.8580, .3460)).lerp(p_, .88) + Vector((0, -.0010, 0)) for p_ in rows[-1] + rows[-1][:1]]], STEEL, (0, 1, 0))
    hole_ = sheet([[Vector((c[0], -1.8580, .3460)).lerp(p_, .88) + Vector((0, -.0010, 0)) for p_ in rows[-1] + rows[-1][:1]], [Vector((c[0], -1.8590, .3460))] * 17], TIRE, (0, 1, 0))
    parts += badges.marked(1)(lambda: [solid_of(rows, STEEL), end, hole_])()


def interior(parts):
    cabin(parts, SEAT_AT, [math.pi * 3 / 2, math.pi / 6, math.pi * 5 / 6], .410, .880, .655, shelf=(-1.330, .880, .40), pleats=5)
    CAR.beside_wheels(parts)
    parts += looking_glass(.220, 1.235, (0, 1.305))


# --- Wheels ----------------------------------------------------------------------------------

SLOTS = 20


def wheel():
    """The Cromodora alloys of the LX: a domed disc close behind the edge of the rim, with twenty small square holes around it, four sunk bolts and a round cap that stands out.
    Fewer than 1,680 triangles, or the game takes three quarters of them away 16 m from the player, and the holes with them."""
    t = .0800
    tire = [(.0660, .1765), (t - .001, .198), (t - .002, .236), (.0640, .2640), (.0420, .2735), (.020, RADIUS)]
    parts = [spin([(x, r, TIRE if i else None) for i, (x, r) in enumerate(tire + [(-x, r) for x, r in tire[:1:-1]] + [(-tire[0][0], tire[0][1] - .006)])], 26)]
    parts.append(spin([(.0735, .0300, None), (.0694, .0720, RIM), (.0648, .1055, RIM), (.0634, .1230, RIM), (.0560, .1415, RIM)], 30))
    parts[-1].data.transform(Matrix.Rotation(math.pi / 30, 4, "X"))      # a row of points at the height of the hub mirrored the horizon as a dark line
    # The holes are loose sheets on the disc. Cut into it they vanished from 16 m on, because the simplifier takes away first what costs no height.
    verts, faces = [], []
    for i in range(SLOTS):      # a hole is narrower than the bridge beside it
        faces.append((i * 4, i * 4 + 1, i * 4 + 2, i * 4 + 3))
        for x, r, a in ((.0656, .1055, 0), (.0642, .1230, 0), (.0642, .1230, .44), (.0656, .1055, .44)):
            a = math.tau * (i + a) / SLOTS
            verts.append((x, r * math.cos(a), r * math.sin(a)))
    parts.append(mesh(verts, faces, [TIRE] * SLOTS))
    # The cap: a black ring around a brass-coloured disc with the shield, here three dark strokes, and the bolts in their round wells. From the middle outwards, or it looks inwards and is black.
    parts.append(dimmed(spin([(.0828, 0, None), (.0826, .0170, CREAM), (.0824, .0178, TIRE), (.0814, .0255, TIRE), (.0715, .0325, TIRE)], 18), .9))
    strokes = [(-.0062, -.0036, -.0095, .0095), (.0036, .0062, -.0095, .0095), (-.0036, .0036, -.0016, .0016)]
    parts.append(mesh([(.0834, y, z) for a, b, c, d in strokes for y, z in ((a, c), (b, c), (b, d), (a, d))], [(i, i + 1, i + 2, i + 3) for i in (0, 4, 8)], [TIRE] * 3))
    for i in range(4):
        a = math.tau * (i + .5) / 4
        at_, slope = (.0719, .0500 * math.cos(a), .0500 * math.sin(a)), Vector((1, .115 * math.cos(a), .115 * math.sin(a)))
        parts += [turned([(.0002, .0180), (.0012, .0158), (.0012, 0)], 10, TIRE, at_, slope), turned([(.0014, .0112), (.0036, .0100), (.0038, 0)], 6, STEEL, at_, slope)]
    parts.append(spin([(.0440, .1220, None), (.0440, .1470, TIRE), (.0545, .1540, STEEL), (.0575, .1620, RIM), (.0640, .1665, STEEL), (.0725, .1735, RIM), (.0705, .1780, RIM), (-.0620, .1775, TRIM), (-.0620, 0, TRIM)], 28))
    for o in parts:
        finish(o, 34)
    return join("wheel", parts)


# --- From afar -------------------------------------------------------------------------------

def traffic(level):
    far = level == "far"
    stations = [REAR, -1.74, -1.60, -1.40, -1.13, -1.00, -.30, 1.05, 1.45, 1.70, 1.84, FRONT] if far else [REAR, -1.74, -1.45, -1.11, -1.0, 1.05, 1.60, 1.84, FRONT]
    parts, hull = CAR.light(level, stations)
    blacken(hull, lambda c, n, z: (c.y < -1.43 and c.z < .46 and n.z < .5) or (c.y > 1.46 and c.z < .44))
    right = [decal(hull, FROM_FRONT, [p[:2] for p in LAMP_AT], LAMP, .012), decal(hull, FROM_FRONT, AMBER_AT, AMBER, .012)]
    for a, b, m in ((LAMP_Z[0], LAMP_Z[1], TAIL), (LAMP_Z[1], LAMP_Z[2], AMBER), (LAMP_Z[2], LAMP_Z[3], TAIL)):
        right.append(dimmed(sheet([[on_lamp(u, z, .014) for z in (a, b)] for u in ((0, .5, .80, 1) if far else (0, .7, 1))], m, Vector((-.35, 1, 0))), .55))
    parts += both(right)
    parts += [decal(hull, FROM_FRONT, [(-.386, .566), (.386, .566), (.400, .722), (-.400, .722)], TRIM, .010), decal(hull, FROM_BACK, box_of(-.34, .34, .712, .870), TRIM, .010)]
    if far:
        parts.append(box((-.848, .555, .925), (.190, .070, .098), TRIM))
    return [o for o in parts if o] + [bumper(True, level), bumper(False, level), black_strip(True, level), black_strip(False, level), box((0, 1.994, .469), (.52, .012, .11), TRIM)]


def build():
    parts, panes = [], []
    skin = shell(parts, panes)
    parts += both(sides(skin)) + mirror(skin) + flap_(skin) + lid(skin, skin) + spoiler(skin)
    face(parts, panes)
    rear(parts, skin)
    bumpers(parts)
    interior(parts)
    inside = sum(p.area for o in parts for p in o.data.polygons if o.data.materials[p.material_index].name == mat(CABIN).name)
    print("CABIN", round(inside, 2))
    parts[:] = [o for o in parts if o]
    return done(parts, panes, wheel())


def bright(p):
    return 0


if __name__ == "__main__":
    run(Spec("delta", AXLE, RADIUS, .160, TRACK, .1775, lambda p: True, lift=.014, far_only=traffic, disc=STEEL, far_glass=False, bright=bright), build)
