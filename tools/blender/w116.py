"""Mercedes-Benz 450 SEL 6.9 (W116) as it was sold in France in 1979. Run as in carkit.py.

Measured in five photos of one car. What makes the shape: a low, broad nose with an upright chromed grille between lamps that turn the corner, a bonnet whose raised
middle runs out from the shell of that grille, bumpers in two tiers, wide soft lips over the wheels, a drip rail that comes down as a broad bright band behind
the doors, and ribbed tail lamps.
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import badges
from functools import lru_cache
from audi80 import Screen, Way, band_of, gap, laid, leaning, pressed, slot_of, swept
from classic_wheels import mesh, polar, spin
from family import *
from renault20 import headlamp

AXLE, TRACK, RADIUS = 1.480, (.7605, .7525), .308
FRONT, REAR = 2.165, -2.620
SEAT_AT = (.365, -.085, .500)
PLATE_TEXT = "908 CQN 75"

# How far both ends bend back towards the sides.
BOW_F = Curve((0, 0), (.20, .012), (.385, .038), (.60, .058), (.70, .070), (.765, .080), (.86, .102))
BOW_B = Curve((0, 0), (.30, .003), (.69, .014), (.735, .020), (.86, .045))
LEAN_F = Curve((.24, .16), (.285, .090), (.31, .045), (.34, .018), (.40, .004), (.46, 0), (.90, 0))
LEAN_B = Curve((.30, .30), (.33, .26), (.35, .20), (.371, .115), (.398, .060), (.441, .035), (.50, .030), (.60, .030), (.745, .030), (.757, .002), (.77, 0), (.84, .012), (.90, .020))

# Heights: roof, bonnet and boot in the middle, bonnet and boot beside their side joints.
ROOF = Curve((-1.42, 1.316), (-1.33, 1.334), (-1.20, 1.354), (-1.05, 1.371), (-.85, 1.384), (-.60, 1.392), (-.35, 1.394), (-.10, 1.390), (.114, 1.380), (.213, 1.370), (.312, 1.3575), (.407, 1.342), (.60, 1.300))
# Across, the roof is almost flat and turns down in a tight shoulder to the rail: how much lower it is there, .637 from the middle, and the share of that which is an even bow.
DROP = Curve((-1.32, .059), (-1.20, .050), (-1.05, .046), (-.85, .044), (-.60, .0495), (-.30, .050), (0, .047), (.20, .043), (.30, .044))
BOWED = Curve((-1.32, .58), (-1.20, .42), (-1.05, .34), (-.60, .33), (.30, .60))
HOOD = Curve((.70, .950), (1.00, .940), (1.10, .934), (1.30, .925), (1.518, .909), (1.623, .898), (1.728, .888), (1.834, .876), (1.939, .862), (2.023, .850), (2.097, .836), (FRONT, .821))
HOOD_SIDE = Curve((.70, .900), (1.00, .885), (1.09, .878), (1.21, .874), (1.415, .866), (1.775, .851), (1.983, .828), (2.091, .805), (2.131, .785), (2.155, .763), (FRONT, .745))
RAISED = Curve((1.0, .20), (1.2, .22), (1.7, .24), (2.05, .33), (FRONT, .365)), Curve((1.0, .58), (1.2, .56), (1.7, .53), (2.05, .46), (FRONT, .405))
CROWN = Curve((1.0, .09), (1.6, .10), (2.0, .17), (FRONT, .25))
VEE = Curve((1.0, .368), (1.3, .318), (1.6, .270), (1.9, .240), (FRONT, .230))
BOOT = Curve((REAR, .836), (-2.60, .850), (-2.552, .877), (-2.463, .904), (-2.365, .921), (-2.267, .930), (-2.07, .941), (-1.912, .954), (-1.70, .968))
BOOT_SIDE = Curve((REAR, .836), (-2.605, .853), (-2.58, .872), (-2.54, .886), (-2.49, .895), (-2.16, .906), (-2.02, .913), (-1.834, .918), (-1.626, .929), (-1.50, .936))

# The flank along the car: half width at its widest (0.60 m up), the two creases, the foot of the windows, the edge of the roof.
WIDTH = Curve((-2.600, .730), (-2.592, .745), (-2.583, .765), (-2.565, .788), (-2.54, .803), (-2.505, .814), (-2.43, .824), (-2.35, .836), (-2.20, .852), (-2.00, .864), (-1.80, .874), (-1.48, .887), (-1.0, .907), (-.60, .9145), (-.24, .9165), (.30, .9145), (.77, .906), (1.18, .885),
              (1.48, .870), (1.70, .857), (1.85, .841), (1.93, .829), (1.98, .821), (2.02, .810), (2.05, .795), (2.07, .780), (2.085, .765))
LOWER = Curve((-2.60, .769), (-2.505, .771), (-2.153, .779), (-1.826, .783), (-1.30, .785), (-.25, .780), (.793, .766), (1.291, .752), (1.63, .743), (1.91, .735), (2.085, .716))
UPPER = Curve((-2.60, .846), (-2.544, .855), (-2.483, .862), (-2.016, .876), (-1.64, .880), (-1.322, .880), (-.70, .876), (0, .866), (.799, .847), (1.298, .826), (1.639, .811), (1.849, .797), (1.965, .782), (2.02, .762), (2.085, .728))
BELT = Curve((-2.60, .870), (-2.483, .886), (-2.016, .902), (-1.72, .910), (-1.55, .922), (-1.36, .931), (-.79, .925), (-.26, .917), (.35, .904), (.64, .895), (.85, .876), (1.05, .864), (1.298, .853), (1.639, .838), (1.849, .824), (1.965, .808), (2.02, .785), (2.085, .745))
EDGE = Curve((-1.80, .938), (-1.66, .948), (-1.588, .960), (-1.575, .976), (-1.496, 1.060), (-1.380, 1.200), (-1.310, 1.285), (-1.24, 1.322), (-1.10, 1.333), (-.50, 1.337), (0, 1.334), (.15, 1.326), (.33, 1.306), (.70, 1.306))
BOTTOM = Curve((-2.60, .345), (-2.35, .347), (-2.22, .339), (-1.98, .330), (-1.93, .300), (-1.86, .240), (1.86, .240), (1.92, .290), (1.97, .300), (2.08, .280))
# What is missing below the corners of both aprons, in front view.
CORNERS = [(.440, .20), (.440, .2835), (.548, .2935), (.633, .313), (.685, .345), (.751, .368), (.784, .398), (.95, .430), (.95, .20)], [(.700, .20), (.700, .335), (.727, .345), (.760, .371), (.796, .414), (.95, .470), (.95, .20)]


def pane(y, z):
    """Half width in the plane of the side windows, which narrows towards both ends and curls in below the roof."""
    y = min(max(y, -1.75), .62)
    return .7965 - (z - .935) * .385 - (.045 * ((y + .2) / .9) ** 2 if y > -.2 else .010 * ((y + .2) / 1.06) ** 2) - .030 * smooth(-1.26, -1.65, y) - .014 * smooth(1.285, 1.350, z)


def forward(s):
    return smooth(1.45, FRONT, s)


def aft(s):
    return smooth(-1.80, REAR, s)


@lru_cache(None)
def true(s):
    """Where the flank of a station lies along the car: both ends bend towards the middle."""
    lo, hi = -2.8, 2.4
    for _ in range(40):
        y = (lo + hi) / 2
        x = WIDTH(y)
        if y + forward(s) * BOW_F(x) - aft(s) * BOW_B(x) < s:
            lo = y
        else:
            hi = y
    return lo


def wing(s):
    """0 beside the cabin, 1 along the bonnet."""
    return smooth(.70, .92, s)


def boot(s):
    return smooth(-1.56, -1.72, s)


def w(inward):
    return lambda s: WIDTH(true(s)) - inward


def crest(s):
    """How far inside the widest line the upper crease lies."""
    return .063 - .008 * smooth(.70, 1.00, true(s))


def belt_x(s):
    y = true(s)
    t = max(wing(s), boot(s))
    return (pane(y, BELT(y)) + .004) * (1 - t) + (WIDTH(y) - (.100 if y > 0 else .100)) * t


def up(share):
    """Lines in the plane of the windows, or beside bonnet and boot simply further in."""
    def z(s):
        y, t = true(s), max(wing(s), boot(s))
        return BELT(y) + (EDGE(y) - BELT(y)) * share * (1 - t) + .034 * share * t

    def x(s):
        y, t = true(s), max(wing(s), boot(s))
        return (pane(y, z(s)) + .004 * (1 - share)) * (1 - t) + (belt_x(s) - .060 * share) * t
    return z, x


low = lambda s: BOTTOM(true(s))
least = lambda d, z: lambda s: max(low(s) + d, z)
EDGE_Z, EDGE_X = up(1)
LINES = [Line(low, w(.095), 1), Line(lambda s: low(s) + .012, w(.078), 1, fine=True), Line(least(.040, .300), w(.056), 1, fine=True), Line(least(.052, .334), w(.034), 1), Line(least(.075, .362), w(.026), 1, fine=True), Line(least(.125, .430), w(.015), 2),
         Line(least(.175, .500), w(.006), 2, fine=True), Line(.600, w(0), 2), Line(.660, w(.007), 2, fine=True), Line(lambda s: LOWER(true(s)) - .042, w(.019), 1), Line(lambda s: LOWER(true(s)), w(.036), 1, True),
         Line(lambda s: LOWER(true(s)) * .5 + UPPER(true(s)) * .5, lambda s: WIDTH(true(s)) - .036 - (crest(s) - .036) * .36, 2), Line(lambda s: UPPER(true(s)), lambda s: WIDTH(true(s)) - crest(s), 1, True),
         Line(lambda s: UPPER(true(s)) * .52 + BELT(true(s)) * .48, lambda s: (WIDTH(true(s)) - crest(s)) * .60 + belt_x(s) * .40, 1), Line(lambda s: BELT(true(s)), belt_x, 2), Line(*up(.45), 2), Line(*up(.88), 1), Line(EDGE_Z, EDGE_X, 1),
         Line(lambda s: EDGE_Z(s) + .15, lambda s: EDGE_X(s) - .07, 1)]
GLASS_AT = Screen((.606, .344, 1.305, .063, .035), (.760, .780, .903, .190, .036), (.744, .806, .194), ((.796, .905), (.640, 1.310)), .020, (.050, .045), .013, reach=1.04)


def window(a, y):
    """Height in the plane of the rear window, which is bent like a cylinder."""
    z = 1.10
    for _ in range(14):
        z = 1.325 + (y - WINDOW_BOW(z) * a * a + 1.345) / 1.5135
        z = min(max(z, .80), 1.60)
    return z


WINDOW_BOW = Curve((.90, .52), (.95, .52), (.976, .49), (1.06, .447), (1.20, .32), (1.292, .17), (1.40, .15))


def blend(a, b, r, higher):
    """The higher or the lower of two surfaces with a small round between them."""
    d = max(r - abs(a - b), 0) / r
    return max(a, b) + d * d * r * .25 if higher else min(a, b) - d * d * r * .25


def top(x, s):
    a = min(abs(x), .82)
    if s > .62:
        t = smooth(RAISED[0](s), RAISED[1](s), a)
        side = HOOD_SIDE(s) + .040 * (.5184 - a * a)
        fold = .055 * max(a - VEE(s), 0) * (1 - smooth(1.55, 1.95, s))
        return side * t + (max(HOOD(s) - CROWN(s) * a * a, side) - fold) * (1 - t) - .30 * max(a - .735, 0)
    y = s + aft(s) * BOW_B(a)
    lid = BOOT(s) + (BOOT_SIDE(s) - BOOT(s)) * (a / .71) ** 2 - .16 * max(a - .72, 0)
    lid -= .010 * smooth(-2.000, -1.930, y - .52 * a * a)     # a shallow gutter before the foot of the rear window: level with it, the simplifier moves the opening's edge far out over the boot
    t = a / .637
    roof = ROOF(y) - DROP(y) * (BOWED(y) * t * t + (1 - BOWED(y)) * t ** 8)
    if s < -1.0:
        return blend(blend(roof, window(a, y), .020, False), lid, .010, True)
    return roof


def corner(s):
    front, back = smooth(.86, 1.02, s), smooth(-1.52, -1.70, s)
    pillar = smooth(-1.15, -1.30, s) * (1 - back)
    return .022 + .012 * front + .012 * back + .012 * pillar, .012 + .014 * front + .012 * back + .016 * pillar


def warp(x, y, z):
    a, f, b = abs(x), forward(y), aft(y)
    k = smooth(.46, .33, z)     # the apron is evenly round, or its underside folds
    return x, y - f * (BOW_F(a) * (1 - k) + .150 * a * a * k) - smooth(1.85, FRONT, y) * LEAN_F(z) + b * BOW_B(a) + smooth(REAR + .18 + .34 * smooth(.56, .42, z), REAR, y) * LEAN_B(z), z


COLUMNS = .745, .700, .640, .580, .530, .480, .440, .405


def across(s):
    """Columns of the top from the edge to the middle; two of them follow the fold of the bonnet."""
    base = [0, .03, .07, .12, .18, .25, .33, .42, .50, .56, .62, .68, .74, .80, .87, .94, 1]
    if s < .95:
        return base
    x = COACH.flank(s)
    half = x(COACH.edge(s, x)) - corner(s)[0]
    c = VEE(s)
    xs = [half, *(min(v, half * (1 - .02 * (i + 1))) for i, v in enumerate(COLUMNS)), c + (.405 - c) * .60, c + (.405 - c) * .25, c + .004, c - .004, c * .72, c * .46, c * .22, 0]
    return [1 - v / half for v in xs]


arc = 1 - np.sin(np.linspace(0, math.pi / 2, 11))
STATIONS = [*(REAR + .120 * arc), *np.linspace(-2.46, -1.95, 9), *np.linspace(-1.90, -1.60, 13), *np.linspace(-1.575, -1.28, 13), *np.linspace(-1.255, -1.10, 5), *np.linspace(-1.0, .08, 11), *np.linspace(.13, .30, 5), *np.linspace(1.03, 1.93, 13), *(FRONT - .190 * (1 - np.sin(np.linspace(0, math.pi / 2, 15))))]
COACH = Coach(STATIONS, LINES, top, corner, across, warp, .006, .008, screen=GLASS_AT)
COACH.valley = "flat"
COACH.cols = {None: ([.18, .40, .62, .78, .88, .95, 1], [.18, .35, .47, .53, .62, .74, .86, .93, .97, 1]), "far": 0, "tiny": 0}

# Side view (ahead, up).
ARCH_F = [(1.890, .235), (1.887, .350), (1.882, .430), (1.872, .500), (1.846, .551), (1.801, .586), (1.751, .609), (1.671, .636), (1.591, .651), (1.491, .659), (1.391, .656), (1.311, .642), (1.242, .622), (1.192, .598), (1.146, .558), (1.093, .478), (1.026, .346), (.968, .235)]
ARCH_B = [(-1.030, .235), (-1.060, .300), (-1.086, .362), (-1.115, .435), (-1.161, .524), (-1.225, .592), (-1.303, .631), (-1.392, .645), (-1.499, .648), (-1.606, .637), (-1.712, .605), (-1.784, .552), (-1.837, .463), (-1.891, .364), (-1.935, .235)]
ARCH_F, ARCH_B = (smooth_line(a, 2) for a in (ARCH_F, ARCH_B))
FRONT_GLASS = [(.572, .928, .008), (.480, 1.030, .3), (.420, 1.091, .3), (.352, 1.165, .3), (.292, 1.228, .2), (.256, 1.258, .06), (.219, 1.274, .06), (.180, 1.282, .05), (.100, 1.287, .2), (-.028, 1.292, .3), (-.243, 1.297, .012), (-.195, .928, .010)]
REAR_GLASS = [(-.342, .930, .010), (-.342, 1.298, .012), (-.600, 1.299, .3), (-.951, 1.2915, .008), (-.961, .930, .008)]
QUARTER = [(-.988, .930, .008), (-.979, 1.282, .008), (-.990, 1.279, .02), (-1.008, 1.267, .03), (-1.050, 1.229, .1), (-1.126, 1.139, .3), (-1.194, 1.053, .3), (-1.255, .968, .1), (-1.278, .930, .010)]
# The bright frame of the rear window: its outer and its inner edge, point for point, from the middle of the roof to the middle of the boot.
FRAME_OUT = [(0, 1.3320), (.271, 1.3280), (.414, 1.3205), (.510, 1.3135), (.565, 1.3030), (.600, 1.2870), (.630, 1.2600), (.650, 1.2290), (.672, 1.1800), (.706, 1.0600), (.727, .9990), (.740, .9680), (.740, .9520), (.728, .9430), (.690, .9420), (.400, .9440), (0, .9450)]
FRAME_IN = [(0, 1.2970), (.271, 1.2930), (.414, 1.2880), (.505, 1.2805), (.555, 1.2715), (.582, 1.2585), (.6035, 1.2380), (.620, 1.2120), (.640, 1.1700), (.680, 1.0580), (.702, .9980), (.7165, .9730), (.7170, .9630), (.7060, .9560), (.675, .9550), (.400, .9560), (0, .9570)]
BACKLIGHT = mirror_x([(*p, .5 if p[0] == 0 else .004) for p in FRAME_IN])
CAR = Family(COACH, (ARCH_F, ARCH_B), [FRONT_GLASS, REAR_GLASS, QUARTER], GLASS_AT.outline(), BACKLIGHT, (-1.86, .80, .250, (-1.06, .74)), .47, .300, (.016, .020, .022), (None, None), .020, .045, lips=(None, None), rubber=(TIRE, TIRE), under=-.85, bowed=True)

FRAME_F = [(.628, .908), (.592, .926), (.4915, 1.030), (.4295, 1.0945), (.3615, 1.1695), (.301, 1.2335), (.2655, 1.2645), (.229, 1.2825), (.188, 1.2905), (.110, 1.296), (-.028, 1.301), (-.2535, 1.3075), (-.2050, .919)]
FRAME_B = [(-.331, .922), (-.331, 1.3085), (-.600, 1.3085), (-.854, 1.3050), (-.951, 1.2980), (-.981, 1.2950), (-1.012, 1.2785), (-1.055, 1.239), (-1.131, 1.1505), (-1.199, 1.0655), (-1.264, .9735), (-1.290, .926)]
# The rail along the roof goes on from the frame of the windscreen and comes down behind the doors; a thin one along the pillar meets it there.
RAIL_OUT = [(.408, 1.271), (.376, 1.302), (.355, 1.3185), (.307, 1.327), (.246, 1.331), (.180, 1.337), (.112, 1.341), (-.027, 1.346), (-.30, 1.352), (-.60, 1.351), (-.854, 1.349), (-.931, 1.347), (-.993, 1.341), (-1.027, 1.331),
            (-1.062, 1.310), (-1.096, 1.280), (-1.131, 1.246), (-1.200, 1.175), (-1.268, 1.097), (-1.323, 1.024), (-1.362, .951), (-1.366, .925)]
RAIL_IN = [(.388, 1.254), (.351, 1.290), (.317, 1.306), (.286, 1.3135), (.235, 1.3185), (.170, 1.3235), (.112, 1.327), (-.027, 1.332), (-.30, 1.339), (-.60, 1.338), (-.854, 1.336), (-.931, 1.334), (-.979, 1.331), (-1.021, 1.321),
           (-1.055, 1.300), (-1.096, 1.260), (-1.145, 1.205), (-1.199, 1.138), (-1.268, 1.050), (-1.309, .990), (-1.332, .951), (-1.338, .925)]
DRIP_OUT = [(.640, .910), (.605, .955), (.535, 1.036), (.461, 1.117), (.387, 1.194), (.333, 1.254), (.303, 1.288), (.283, 1.306), (.250, 1.322)]
DRIP_IN = [(.625, .910), (.588, .955), (.524, 1.030), (.447, 1.117), (.373, 1.198), (.319, 1.258), (.278, 1.295), (.252, 1.310), (.220, 1.320)]
GAP = [(.612, .910), (.577, .955), (.513, 1.030), (.437, 1.115), (.363, 1.195), (.311, 1.252), (.270, 1.288), (.219, 1.310), (.110, 1.3195), (-.027, 1.325), (-.30, 1.332), (-.60, 1.3315), (-.854, 1.3295), (-.979, 1.325), (-1.022, 1.313), (-1.062, 1.284), (-1.114, 1.232), (-1.172, 1.163), (-1.234, 1.085),
       (-1.290, 1.007), (-1.322, .955), (-1.325, .925)]
FRONT_DOOR = [(.694, .893), (.722, .872), (.743, .835), (.760, .780), (.770, .700), (.773, .640), (.773, .560), (.768, .490), (.742, .362)]
MIDDLE = [(-.272, 1.318), (-.2535, .935), (-.249, .898), (-.243, .764), (-.238, .584), (-.238, .362)]
REAR_DOOR = [(-1.324, .920), (-1.321, .855), (-1.307, .766), (-1.277, .712), (-1.214, .667), (-1.152, .613), (-1.099, .532), (-1.054, .443), (-1.022, .385), (-1.006, .366)]


def wider(path, d=.018):
    """The arch cut into the skin is a little larger than the opening: whatever the simplified versions make of its edge stays behind the lip."""
    a, b = min(p[0] for p in path), max(p[0] for p in path)
    c, r, high = (a + b) / 2, (b - a) / 2, max(p[1] for p in path)
    return [Vector((c + (p[0] - c) * (r + d) / r, p[1] + d * smooth(.25, high, p[1]))) for p in path]


def flare(skin, path, foot, rise=1.0, slim=1.0):
    """The lip over a wheel: folded in at its edge, broad and soft above, and gone where it meets the sill. rise: 1 for 3 cm.
    slim: how wide it is beside the wheel, as a share of its width above."""
    pts, rows = [p for p in resample(smooth_line(path, 2), .050, False) if p[1] > foot], []
    for i, p in enumerate(pts):
        t = pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]
        out = Vector((t.y, -t.x)).normalized()
        k = rise * (.30 + .70 * smooth(.38, .60, p[1]))
        w = slim + (1 - slim) * smooth(.56, .635, p[1])
        row = []
        for u, h in ((0, -.050), (0, .018), (.0025, .0265), (.008, .0300), (.020, .0296), (.036, .0225), (.052, .0120), (.066, .0040), (.080, -.0010)):
            hit = SIDE_R.shoot(skin, p + out * max(u * (.62 + .38 * k / rise) * w, .016 + u * .05))
            if hit:
                back = min(u - .016, 0)
                row.append(hit[0] + Vector((h * k if h > 0 else h, out.x * back, out.y * back)))
        if len(row) == 9:
            rows.append(row)
    o = sheet(rows, PAINT, SIDE_R.d)
    finish(o, 60)
    return o


# The faces that carry the lamps, seen from above.
FACE = Way([(0, 2.127), (.390, 2.127), (.500, 2.117), (.600, 2.106), (.690, 2.094), (.755, 2.082), (.786, 2.065), (.806, 2.040), (.818, 2.005), (.823, 1.965), (.825, 1.920), (.827, 1.860)], 1)
TAILWAY = Way([(0, -2.602), (.286, -2.601), (.50, -2.598), (.690, -2.591), (.733, -2.580), (.766, -2.560), (.791, -2.528), (.806, -2.490), (.812, -2.445), (.815, -2.400), (.818, -2.340)], -1)
LAMP_Z, AMBER_X = (.566, .7285), .7605
TAIL_Z = .6050, .7430


def plate_at(centre, back):
    *board, text = number_plate(centre, back, TRIM, PLATE, (.510, .104), RIM, PLATE_TEXT)
    return board + badges.marked(2)(lambda: [text])()


def shell(parts, panes):
    """As `Family.shell`, but all lamps are cut out of the corners."""
    hull = COACH.hull()
    skin, screen = Skin(hull), behind(hull, lambda x: GLASS_AT.y(1, x) + .010)
    front, rear = rounded(CAR.screen, CAR.round_screen), rounded(CAR.backlight, CAR.round_screen)
    sides_ = [rounded(line, CAR.round_glass) for line in CAR.glass]
    cuts = [CAR.space(wider(ARCH_B))]
    for arch in (wider(ARCH_F), wider(ARCH_B)):
        cuts += tub(arch, CAR.inner)
    for line in sides_:
        cuts += hole(line)
    cuts += [pocket(screen, FROM_FRONT, front, .20, TRIM, .09), pocket(skin, FROM_BACK, rear, .20, TRIM, .09)]
    for s in SIDES:
        low_, high_ = ([(s * x, y) for x, y in ((.388, 2.40), (.98, 2.40), (.98, end), (.800, end), (.760, 2.000), (.388, 2.045))] for end in (1.982, 1.930))
        cuts.append(leaning(low_, high_, .5640, .7340, TIRE))
        low_, high_ = ([(s * x, y) for x, y in ((.286, -2.80), (.98, -2.80), (.98, end), (.800, end), (.760, -2.520), (.286, -2.555))] for end in (-2.426, -2.500))
        cuts.append(leaning(low_, high_, .6010, .7465, TIRE))
        for line, y0, y1 in zip(CORNERS, (2.030, -2.440), (2.40, -2.80)):
            cuts.append(prism([(s * x, z) for x, z in line], "y", y0, y1, TIRE))
    cuts += [pocket(skin, FROM_FRONT, rounded(box_of(-.360, .360, .476, .748), .012, 3), .085, TIRE, .05), pocket(skin, FROM_FRONT, INTAKE, .070, TIRE, .04), pocket(skin, FROM_BACK, rounded(box_of(-.2855, .2855, .5180, .7180), .012, 3), .016, PAINT, .05)]
    blacken(hull, lambda c, n, z: abs(c.y) < 1.10 and z < .3355, TIRE)
    carve(hull, cuts, CAR.sill, CAR.under)
    parts.append(hull)
    right = [flare(skin, ARCH_F, .345), flare(skin, ARCH_B, .345, .42, .30)]
    for line in sides_:
        g, seal = glaze(skin, SIDE_R, line, CAR.seal[0], rubber=TIRE)
        panes += both([g])
        right += seal
    for s, f, line in ((screen, FROM_FRONT, front), (skin, FROM_BACK, rear)):
        g, seal = glaze(s, f, line, .016, None, .12, rubber=TIRE)
        panes.append(g)
        parts += seal
    parts += both(right)
    return skin, screen


INTAKE = rounded(mirror_x([(0, .2935), (.449, .3020), (.580, .3180), (.646, .3420), (.690, .3850), (.690, .4080), (0, .4080)]), .008, 2)


def on_pane(line_out, line_in, profile, material, n=60, skin=None):
    """A bright band between two lines of the side view that stands clear of the skin, as a drip rail does. profile: (share of the way across, how far out)."""
    def even(line):
        line = [Vector(p) for p in smooth_line(line, 3)]
        s = np.cumsum([0] + [(q - p).length for p, q in zip(line, line[1:])])
        return [Vector([float(np.interp(t, s, [p[i] for p in line])) for i in (0, 1)]) for t in np.linspace(0, s[-1], n)]
    rows = []
    for a, b in zip(even(line_out), even(line_in)):
        # In front the pillar is a little wider than the plane of the windows.
        m = a.lerp(b, .5)
        hit = SIDE_R.shoot(skin, m) if skin and m.x > .20 else None
        out = max(hit[0].x - pane(m.x, m.y), 0) if hit else 0
        rows.append([Vector((pane(p.x, p.y) + out + d, p.x, p.y)) for p, d in ((a.lerp(b, t), d) for t, d in profile)])
    return sheet(rows, material, SIDE_R.d)


def pillar(skin):
    """The bright frame beside the windscreen folds around the corner of the pillar: from the glass in front to a line on its side."""
    ahead = Curve((.903, .751), (1.303, .597))
    outer = Curve((.903, .7905), (1.074, .7215), (1.240, .6460), (1.303, .6170))
    behind_ = Curve((.903, .724), (.971, .658), (1.043, .591), (1.112, .523), (1.185, .456), (1.254, .388), (1.292, .351), (1.303, .335))
    rows = []
    for z in np.linspace(.903, 1.303, 15):
        x0, x1 = ahead(z), outer(z) - .003
        front = [FROM_FRONT.shoot(skin, (x0 + (x1 - x0) * t, z)) for t in (0, .30, .60, .85, 1)]
        if not all(front):
            continue
        y0 = front[-1][0].y - .010
        side = [SIDE_R.shoot(skin, (y0 + (behind_(z) - y0) * t, z)) for t in (0, .35, .70, 1)]
        if all(side):
            hits = front + side
            rows.append([hits[0][0] - hits[0][1] * .002] + [h[0] + h[1] * (.0055 + .0045 * smooth(.99, .92, z)) for h in hits] + [hits[-1][0] - hits[-1][1] * .002])
    o = sheet(rows, RIM, (-.7, -.7, 0))
    finish(o, 60)
    return o


def rear_frame():
    """The frame of the rear window stands proud of the glass, with a groove between its two bright edges. It follows the plane of the window and not the skin."""
    def at(x, z, d):
        f = lambda u, v: Vector((u, -1.345 - (1.325 - v) * 1.5135 + WINDOW_BOW(v) * u * u, v))
        n = (f(x + .01, z) - f(x - .01, z)).cross(f(x, z + .01) - f(x, z - .01)).normalized()
        return f(x, z) + n * (d if n.y < 0 else -d)
    a, b = ([Vector(p) for p in smooth_line(line, 2)] for line in (FRAME_OUT, FRAME_IN))
    rows = [[at(*p.lerp(q, t), d) for t, d in ((0, -.004), (.05, .0095), (.28, .0125), (.50, .0085), (.60, .0085), (.70, .0100), (.86, .0070), (1.03, -.004))] for p, q in zip(a, b)]
    half = sheet(rows, RIM, FROM_BACK.d)
    finish(half, 50)
    return both([half])


def handle(skin, y, z):
    """The door handle: a bright bar over a shallow cup, with the lock behind it."""
    p = on(skin, SIDE_R)
    cup = [Vector((y + .010 + .064 * math.cos(t), z - .003 + .0220 * math.copysign(abs(math.sin(t)) ** .8, math.sin(t)))) for t in np.linspace(0, math.tau, 20, False)]
    ys, half, out_ = (.098, .092, .070, .040, 0, -.040, -.066, -.070), (.0070, .0105, .0118, .0125, .0130, .0130, .0125, .0110), (.004, .014, .022, .027, .029, .028, .025, .010)
    grip = [[p(y + a, z + h * u, 0) + Vector((o * k, 0, 0)) for u, k in ((-1, .25), (-1, .80), (-.80, .97), (0, 1), (.80, .97), (1, .80), (1, .25))] for a, h, o in zip(ys, half, out_)]
    parts = [patch("cup", skin, SIDE_R, cup, TRIM, .0010, .02), sheet(grip, CHROME, SIDE_R.d), sheet([[r[0], r[-1]] for r in grip], TRIM, -SIDE_R.d)]
    parts.append(box(p(y - .085, z, .012), (.030, .030, .0290), CHROME, .004, 2))
    at, nor, _ = SIDE_R.shoot(skin, (y - .085, z))
    parts.append(turned([(.024, .0100), (.0290, .0092), (.0290, 0)], 12, TRIM, at, nor))
    return parts


def sides(skin):
    out = [laid(skin, SIDE_R, smooth_line(p, 4), .0050, TIRE) for p in (FRONT_DOOR, MIDDLE, REAR_DOOR, [(.742, .3625), (0, .3625), (-1.006, .3660)])]
    out.append(laid(skin, SIDE_R, smooth_line(GAP, 3), .0095, TIRE, .0016))
    prof = (.35, -.020), (.03, .0060), (.26, .0125), (.40, .0095), (.72, .0110), (.95, .0060), (1, -.010)
    out += [on_pane(RAIL_OUT, RAIL_IN, prof, RIM, 40, skin), on_pane(DRIP_OUT, DRIP_IN, ((0, -.010), (.05, .0050), (.40, .0085), (.90, .0050), (1, -.010)), RIM, 18, skin)]
    for line in (FRAME_F, FRAME_B):
        out.append(laid(skin, SIDE_R, rounded([(*p, .010) for p in line], .010, 2), .0112, RIM, .0022, True, .035, .0030))
    out.append(laid(skin, SIDE_R, [(-.965, 1.296), (-.970, 1.11), (-.9745, .926)], .0270, TIRE, .0016, step=.05))
    out.append(laid(skin, SIDE_R, [(-.965, 1.298), (-.970, 1.11), (-.9745, .922)], .0145, RIM, .0026, step=.05, crown=.0035))
    # The bright strip at the foot of the windows, in pieces between the joints of the doors.
    for a, b in ((.740, -.2435), (-.2560, -1.3340)):
        out.append(strip(skin, SIDE_R, [(y, BELT(y) - .004) for y in np.linspace(a, b, 12)], .0120, .0075, RIM, .10))
    # The moulding with its bright middle, and the bright sill.
    for a, b in ((1.172, .782), (.764, -.2300), (-.2470, -1.170)):
        z = lambda y: .5745 + (1.176 - y) * .0082
        ys = np.linspace(a, b, 10)
        out += [strip(skin, SIDE_R, [(y, z(y)) for y in ys], .0165, .0070, TIRE, .12), strip(skin, SIDE_R, [(y, z(y) + .0010) for y in np.linspace(a - .012 * (a > 1), b, 10)], .0068, .0105, RIM, .12)]
    line = [(y, .3435 + (1.02 - y) * .0025) for y in np.linspace(1.022, -1.078, 14)]
    out += [strip(skin, SIDE_R, line, .0265, .0095, RIM, .20)]
    for y in (-.122, -1.133):
        out += handle(skin, y, .8085 if y > -.5 else .8215)
    return both(out)


def lid(skin, screen):
    """The bonnet with its joints, the bright vents before the screen, and the wipers."""
    g = GLASS_AT
    side = [(.7075, 2.085), (.7110, 1.98), (.7225, 1.80), (.7340, 1.55), (.7460, 1.30), (.7580, 1.05), (.7680, .85), (.7720, .770)]
    out = both([gap(skin, smooth_line(side, 5), .0055), gap(skin, [(.7075, .800), (.7070, .765), (.7065, .738)], .0055, FROM_FRONT)])
    out.append(gap(skin, [(x, g.y(1, x) + .024) for x in np.linspace(-.736, .736, 37)], .0050))
    # A bright strip with a row of slots, along the edge of the bonnet.
    at = lambda x, d: Vector((x, g.y(1, x) + d))
    out.append(laid(skin, FROM_TOP, [at(x, .0445) for x in np.linspace(-.372, .372, 19)], .0270, RIM, .0016, step=.05))
    for i in range(56):
        x = (i - 27.5) * .0131
        out.append(patch("slot", skin, FROM_TOP, [at(x - .0037, .0350), at(x + .0037, .0350), at(x + .0037, .0535), at(x - .0037, .0535)], TIRE, .0022, .05))
    # Both wipers lie towards the right of the car.
    q = on(screen, FROM_FRONT)
    rest = [(.640, .9360), (.560, .9500), (.470, .9640), (.380, .9730), (.290, .9780), (.200, .9790), (.130, .9760)]
    for foot, shift, up_ in (((.060, 1.020), 0, 0), ((-.170, 1.012), -.235, .004)):
        blade = [(x + shift, z + up_ + (.004 if shift else 0)) for x, z in rest]
        at_, nor, _ = FROM_TOP.shoot(skin, foot)
        out.append(turned([(-.004, .0140), (.022, .0135), (.027, .0110), (.029, 0)], 12, STEEL, at_, (0, -.12, 1)))
        start, end = at_ + Vector((0, -.004, .020)), q(blade[3][0], blade[3][1] + .004, .022)
        rows = []
        for t, wide, thick in ((0, .0125, .009), (.12, .0125, .009), (.45, .0085, .007), (.60, .0050, .005), (1, .0035, .004)):
            m, back = start.lerp(end, t) + Vector((0, .010 * math.sin(math.pi * t), .012 * math.sin(math.pi * t))), Vector((0, -.62, .78))
            rows.append([m + back * a * wide + Vector((0, .78, .62)) * b * thick for a, b in ((-1, -.6), (-1, .6), (-.6, 1), (.6, 1), (1, .6), (1, -.6))])
        out.append(sheet(rows, STEEL, (0, -.78, -.62)))
        out += [tube([q(x, z, .007) for x, z in blade], .0040, TIRE, 5), tube([q(x, z + .003, .015) for x, z in blade[1:6]], .0050, STEEL, 5)]
    # The bright frame around the windscreen, and the one around the rear window.
    line = [(x, z) for x, z in rounded(GLASS_AT.outline(.004), .040)]
    out.append(laid(screen, FROM_FRONT, line, .0170, RIM, .0035, True, .035, .0035))
    out += both([pillar(skin)])
    return out + rear_frame()


# The grille: how far ahead its shell stands, over the distance from the middle.
def bow(x):
    a = abs(x) / .355
    return 2.253 - .030 * a - .042 * a * a


GRILLE = Way([(x, bow(x)) for x in (0, .06, .12, .18, .24, .30, .355, .385)], 1)
SHELL = [(0, .4660), (.120, .4670), (.240, .4685), (.330, .4715), (.352, .4760), (.363, .4950), (.3730, .5350), (.3805, .5800), (.3870, .6400), (.3885, .7000), (.3895, .7400), (.3870, .7620), (.3770, .7770), (.3450, .7890), (.2860, .7970), (.2000, .8060), (.1000, .8145), (0, .8180)]
OPENING = [(0, .4740), (.120, .4745), (.240, .4760), (.325, .4790), (.340, .4830), (.3470, .5000), (.3520, .5350), (.3575, .5800), (.3620, .6400), (.3620, .7000), (.3600, .7270), (.3560, .7370), (.3480, .7430), (.3300, .7455), (.2600, .7462), (.1800, .7475), (.0900, .7485), (0, .7490)]


def grille(parts):
    rows = []
    for o, p in zip(SHELL, OPENING):
        o, p = Vector(o), Vector(p)
        above = smooth(.745, .790, o.y)
        back = 2.112 + (.070 - .52 * o.x ** 2) * above
        row = [Vector((o.x, back - .02, o.y))]
        for t, f in ((0, 0), (.06, .30 + .25 * (1 - above)), (.18, .50 + .32 * (1 - above)), (.36, .72 + .20 * (1 - above)), (.62, .90 + .08 * (1 - above)), (.86, 1), (1, .995)):
            m = o.lerp(p, t)
            row.append(Vector((m.x, back + (bow(m.x) - back) * f, m.y)))
        row.append(Vector((p.x, bow(p.x) - .045, p.y)))
        rows.append(row)
    half = sheet(rows, CHROME, (0, -1, -.3))
    finish(half, 40)
    parts += both([half])
    # Fine grey bars before a black sheet, three heavy bright ones, and one upright in the middle.
    ends = np.linspace(-.358, .358, 11)
    us = [math.copysign(GRILLE.of_x(abs(x)), x) for x in ends]
    parts.append(swept(GRILLE, us, [(.472, -.044), (.750, -.044)], TIRE))
    heavy = (.5470, .6130, .6790)
    for a, b in zip((.4775, *heavy), (*heavy, .7470)):
        for z in np.linspace(a, b, 6)[1:-1]:
            parts.append(swept(GRILLE, us[::2], [(z - .0021, -.0200), (z - .0019, -.0085), (z + .0019, -.0085), (z + .0021, -.0200)], STEEL))
    for z in heavy:
        parts.append(swept(GRILLE, us, [(z - .0045, -.018), (z - .0040, -.0035), (z, -.0010), (z + .0040, -.0035), (z + .0045, -.018)], RIM))
    for i in range(33):
        x = (i - 16) * .0216
        if i != 16:
            u = math.copysign(GRILLE.of_x(abs(x)), x)
            parts.append(sheet([[GRILLE(u + d, z, -.0135) for d in (-.0014, .0014)] for z in (.476, .748)], STEEL, (0, -1, 0)))
    parts.append(sheet([[Vector((x, bow(0) + y, z)) for x, y in ((-.0050, -.015), (-.0042, .0030), (0, .0060), (.0042, .0030), (.0050, -.015))] for z in (.472, .61, .751)], RIM, (0, -1, 0)))
    # The badge on the shell and the star above it.
    way = Vector((0, .75, .66)).normalized()
    spot_ = badges.Place(Vector((0, 2.2390, .7830)), way)
    parts += [turned([(-.012, .0165), (.0030, .0160), (.0042, .0140), (.0030, .0125)], 20, RIM, spot_.at, way), turned([(.0024, .0126), (.0028, 0)], 20, STEEL, spot_.at, way)]
    parts += badges.star(spot_, .0095, None, None, .0045)
    parts += badges.standing_star((0, 2.188, .8170), .0345)


def face(parts, skin):
    at = lambda x, z, d: FACE(math.copysign(FACE.of_x(abs(x)), x), z, d)
    flat = lambda u: lambda z: u
    z0, z1 = LAMP_Z
    u1, u2 = FACE.of_x(AMBER_X + .003), lambda z: FACE.of_y(1.990 - .052 * smooth(z0, z1, z))
    right = headlamp(at, rounded(box_of(.3940, .6470, z0, z1), .007, 3), (.532, .6475), .0050)
    # The fog lamp beside it has upright flutes all over its glass.
    us = [FACE.of_x(x) for x in np.linspace(.6505, .7570, 16)]
    fog = swept(FACE, [u for a, b in zip(us, us[1:]) for u in (a, b - (b - a) * .02)], [(z0, -.012), (z0 + .012, -.024), (z1 - .012, -.024), (z1, -.012)], LAMP)
    right += [fog] + [swept(FACE, [a, a + (b - a) * .30, a + (b - a) * .62], [(z0, .0005), (z1, .0005)], PRESSED) for a, b in zip(us, us[1:])]
    right.append(swept(FACE, [FACE.of_x(x) for x in (.6480, .6510)], [(z0, .001), (z1, .001)], TIRE))
    # The indicator turns the corner; ribs run around it.
    right.append(pressed(FACE, flat(u1), u2, z0 + .001, z1 + .004, 5, AMBER, (0, .06, .16, .28, .40, .52, .64, .76, .88, 1), ((0, -.0035), (.12, .0010), (.88, .0010)), False, .0060, .0040))
    right.append(sheet([[FACE(u1 + (u2(z) - u1) * t, z, -.004) for z in (z0, .60, .64, .68, .70, z1)] for t in np.linspace(0, 1, 9)], AMBER, (0, -1, 0)))
    # A bright line over all of it, which comes down behind the indicator.
    us = [*np.linspace(FACE.of_x(.392), FACE.of_x(.755), 7), *np.linspace(FACE.of_x(.768), FACE.of_y(1.932), 9)]
    right.append(swept(FACE, us, [(.7350, -.012), (.7350, .0060), (.7370, .0095), (.7430, .0095), (.7460, .0050), (.7470, -.012)], RIM))
    rows = []
    for z, wide in ((.7480, .008), (.735, .0085), (.70, .0065), (.66, .0050), (.62, .0045), (.575, .0040)):
        u = u2(z)
        rows.append([FACE(u - .001, z, .004), FACE(u + wide * .4, z, .0085), FACE(u + wide, z, .0060), FACE(u + wide + .001, z, -.012)])
    right.append(sheet(rows, RIM, SIDE_R.d))
    right.append(swept(FACE, us, [(.5600, -.012), (.5600, .0035), (.5650, .0035), (.5655, -.012)], TIRE))
    # The little wiper of the lamp.
    pivot, elbow = at(.571, .5350, .010), at(.637, .5770, .018)
    rows = [[at(x_ + dx, z + dz, .006 + d) for dx, dz, d in ((-.004, .006, 0), (-.0025, .004, .005), (.0025, -.004, .005), (.004, -.006, 0))] for x_, z in ((.571, .5350), (.600, .5535), (.637, .5770))]
    right += [turned([(-.02, .0085), (.010, .0085), (.013, 0)], 10, RIM, pivot, (0, 1, 0)), sheet(rows, RIM, (0, -1, 0)), tube([elbow, at(.660, .5795, .013), at(.7280, .5840, .010)], .0036, STEEL, 5), tube([at(.590, .5735, .007), at(.660, .5760, .008), at(.7310, .5800, .007)], .0030, TIRE, 5)]
    parts += both(right)
    grille(parts)
    # Slats in the opening below the bumper.
    p = on(skin, FROM_FRONT)
    for z, half in ((.318, .555), (.334, .610), (.350, .640), (.366, .660), (.382, .670), (.398, .680)):
        rows = [[Vector((x, 2.150 - BOW_F(abs(x)) - LEAN_F(z) - d, z + h)) for d, h in ((.030, -.0015), (0, -.0015), (0, .0015), (.030, .0015))] for x in np.linspace(-half, half, 9)]
        parts.append(sheet(rows, TRIM, (0, -1, 0)))


def tail(parts, skin):
    way, x = TAILWAY, TAILWAY.of_x
    z0, z1 = TAIL_Z
    end = lambda z: way.of_y(-2.432 - .072 * (z - z0) / (z1 - z0))
    flat = lambda u: lambda z: u
    ribs = ((0, -.0085), (.09, -.0085), (.17, 0), (.90, .0010), (.985, -.0085))
    right = []
    for a, b, material, n in ((flat(x(.2920)), flat(x(.3640)), PRESSED, 1), (flat(x(.3650)), flat(x(.4735)), TAIL, 1), (flat(x(.4745)), flat(x(.5815)), TAIL, 1), (flat(x(.5825)), flat(x(.6915)), TAIL, 1), (flat(x(.6925)), end, AMBER, 10)):
        right.append(pressed(way, a, b, z0, z1, 5, material, np.linspace(0, 1, n + 1), ribs, False, .0125, 0))
        right.append(sheet([[way(a(z) + (b(z) - a(z)) * t, z, -.001) for z in (z0 - .001, (z0 + z1) / 2, z1 + .001)] for t in np.linspace(0, 1, n + 1)], material, (0, 1, 0)))
    # The reflector in the middle has a finer pattern.
    right += [swept(way, [x(.4760), x(.5800)], [(z - .0085, .0120), (z, .0136), (z + .0085, .0120)], RED) for z in z0 + (z1 - z0) * (np.arange(5) + .53) / 5]
    parts += both(right)
    # Bright lines above the lamps, below the lid.
    us = [*np.linspace(-x(.690), x(.690), 11)]
    parts.append(swept(way, us, [(.7470, .004), (.7470, .0230), (.7495, .0260), (.7530, .0260), (.7555, .0200)], RIM))
    parts += both([swept(way, [*np.linspace(x(.690), way.of_y(-2.505), 9)], [(.7465, .004), (.7465, .0185), (.7490, .0215), (.7530, .0215), (.7560, .0120)], RIM)])
    # The joints of the lid.
    back = on(skin, FROM_BACK)
    side = [(.7170, -1.690), (.7130, -1.834), (.7060, -2.022), (.6980, -2.300), (.6930, -2.492), (.6915, -2.560), (.6910, -2.590)]
    parts += both([gap(skin, smooth_line(side, 4), .0055, FROM_TOP), gap(skin, [(.6910, .872), (.6905, .840), (.6905, .800), (.6905, .7630)], .0055, FROM_BACK)])
    parts.append(gap(skin, [(x_, .7610) for x_ in np.linspace(-.691, .691, 21)], .0050, FROM_BACK))
    # The strip one lifts the lid by, the panel with the lock below it, and the plate in its hollow.
    ends = np.linspace(-.287, .287, 9)
    parts.append(sheet([[back(u, z, d) for z, d in ((.7675, -.004), (.7675, .0120), (.7700, .0170), (.7770, .0170), (.7810, .0110), (.7820, -.004))] for u in ends], RIM, (0, 1, 0)))
    parts.append(sheet([[Vector((u, -2.602 - d, z - .010 * (1 - smooth(.10, .285, abs(u))) * (z < .73))) for z, d in ((.7290, -.012), (.7300, .012), (.7340, .017), (.7460, .017))] for u in ends], CHROME, (0, 1, 0)))
    parts += [turned([(.0, .0110), (.0200, .0105), (.0210, .0080), (.0195, 0)], 14, CHROME, Vector((0, -2.602, .7340)), (0, -1, 0))]
    parts += straps(parts, Vector((0, -2.5985, .6270)), back=True) + plate_at(Vector((0, -2.5985, .6270)), True)
    parts += badges.star(badges.spot(skin, FROM_BACK, (0, .8330)), .0555, CHROME, None, .005, .075)
    parts.append(badges.word(badges.spot(skin, FROM_BACK, (-.5150, .8120)), "450 SEL", .0290, CHROME, .268, 0, .004, bold=.03, spacing=1.1))
    parts.append(badges.word(badges.spot(skin, FROM_BACK, (.5900, .8120)), "6.9", .0290, CHROME, .104, 0, .004, bold=.03, spacing=1.05))
    for a, b in ((-.6640, -.3680), (.5230, .6570)):
        parts.append(badges.marked(2)(laid)(skin, FROM_BACK, [(a, .7935), (b, .7935)], .0040, RIM, .0025, crown=.0012))
    return parts


# The bumpers from above, from the side of the car to its middle or to the inner end of the upper blades, and their sections: (height, how far inside).
LOW_F = [(.8700, 1.806), (.8740, 1.835), (.8745, 1.880), (.8720, 1.940), (.8640, 2.000), (.8480, 2.055), (.8200, 2.105), (.7800, 2.145), (.7200, 2.180), (.6400, 2.208), (.5000, 2.240), (.3500, 2.266), (.2000, 2.286), (0, 2.298)]
UP_F = [(.8700, 1.775), (.8730, 1.800), (.8740, 1.850), (.8720, 1.920), (.8640, 1.985), (.8480, 2.040), (.8200, 2.090), (.7800, 2.130), (.7200, 2.165), (.6400, 2.193), (.5200, 2.220), (.4500, 2.233), (.4090, 2.239)]
LOW_B = [(.8760, -2.131), (.8860, -2.165), (.8880, -2.240), (.8870, -2.340), (.8800, -2.410), (.8640, -2.465), (.8330, -2.515), (.7850, -2.568), (.7200, -2.616), (.6200, -2.652), (.4800, -2.674), (.3000, -2.688), (.1500, -2.695), (0, -2.697)]
UP_B = [(.8960, -1.797), (.8990, -1.840), (.8960, -1.980), (.8900, -2.130), (.8820, -2.280), (.8700, -2.400), (.8500, -2.480), (.8180, -2.540), (.7700, -2.585), (.7000, -2.622), (.6000, -2.642), (.4500, -2.650), (.3300, -2.650), (.2850, -2.648)]
BLADES = {"low f": (LOW_F, [(.4040, .070), (.4030, .030), (.4060, .012), (.4130, .0045), (.4240, .0020), (.4540, .0020), (.4620, .0040), (.4700, .0085), (.4755, .0190), (.4785, .0700)], (.4225, .4580), .279),
          "up f": (UP_F, [(.5000, .055), (.4995, .020), (.5025, .0080), (.5080, .0040), (.5320, .0030), (.5395, .0050), (.5460, .0110), (.5510, .0240), (.5530, .0550)], (.5055, .5310), .445),
          "low b": (LOW_B, [(.4420, .070), (.4415, .030), (.4440, .012), (.4500, .0050), (.4600, .0020), (.4940, .0020), (.5060, .0050), (.5170, .0120), (.5270, .0260), (.5315, .0700)], (.4610, .4910), 0),
          "up b": (UP_B, [(.5440, .055), (.5435, .020), (.5465, .0080), (.5520, .0035), (.5650, .0020), (.5760, .0025), (.5880, .0070), (.5965, .0180), (.5995, .0550)], (.5480, .5640), .305)}


def inwards(line):
    """The same path INNER further inside, without folds in the corners."""
    s = math.copysign(1, line[-1].y)
    a = [q for q in line if q.x > .5]
    y0, y1 = abs(a[0].y) + .10, min(abs(q.y) for q in line if abs(q.x) < .74)
    return [Vector((p.x - math.copysign(INNER * smooth(.45, .80, abs(p.x)), p.x), p.y - s * INNER * smooth(y0, y1, abs(p.y)))) for p in line]


def blade(name, level=None):
    """One tier of a bumper: bright metal, and a round strip of rubber along it whose ends are pointed. Both ends of the metal are drawn in."""
    half, section, (r0, r1), stop = BLADES[name]
    whole = half[-1][0] == 0
    if level:
        half = [half[i] for i in ((0, 3, 6, 9, -1) if level == "far" else (0, 6, 9, -1))]
        section = [section[i] for i in (0, 2, 4, -3, -1)]
    line = plan(half, 0 if level else 2) if whole else [Vector(p) for p in (half if level else smooth_line(half, 2))]
    inner = inwards(line)
    mid = (section[0][0] + section[-1][0]) / 2
    run = [0.0]
    for p, q in zip(line, line[1:]):
        run.append(run[-1] + (q - p).length)

    def at(p, i, _):
        d = run[i] if whole and run[i] < run[-1] / 2 else run[-1] - run[i] if whole else min(run[i], (run[-1] - run[i]) * 1.6)
        k = min(1.0, .30 + d / .040) if not level else 1
        k = math.sqrt(max(1 - (1 - k) ** 2, 0))
        return [(mid + (z - mid) * (.5 + .5 * k), d_ + (1 - k) * .018 * (d_ < .03)) for z, d_ in section]
    out = [wrap(line, at, CHROME, True, None, inner)]
    finish(out[0], 50)
    # The rubber: half of an oval that stands proud of the metal.
    if level:
        m = (r0 + r1) / 2
        keep = [(p, q) for p, q in zip(line, inner) if abs(p.x) > stop]
        for part in ([keep] if whole and not stop else [keep[:len(keep) // 2], keep[len(keep) // 2:]] if whole else [keep]):
            out.append(sheet([[Vector((p.x + (q.x - p.x) / INNER * d, p.y + (q.y - p.y) / INNER * d, z)) for z, d in ((r0, -.001), (m, -.008), (r1, -.001))] for p, q in part], TIRE, (0, -math.copysign(1, half[-1][1]), 0)))
        return out if whole else both(out)
    oval = [(-1, .004), (-.86, -.0045), (-.45, -.0115), (0, -.0135), (.45, -.0115), (.86, -.0045), (1, .004)]
    m, r = (r0 + r1) / 2, (r1 - r0) / 2
    right = [(p, q) for p, q in zip(line, inner) if p.x >= -1e-6]
    right = right if math.copysign(1, right[0][0].x - right[-1][0].x) > 0 else right[::-1]
    along, rows = 0.0, []
    long_ = sum((b[0] - a[0]).length for a, b in zip(right, right[1:]))
    for i, (p, q) in enumerate(right):
        along += (p - right[i - 1][0]).length if i else 0
        left_ = min(along - .018, abs(p.x) - stop if stop else 1)
        if left_ < .001:
            continue
        k = math.sqrt(max(1 - (1 - min(left_ / .038, 1)) ** 2, 0))
        rows.append([Vector((p.x + (q.x - p.x) / INNER * (d * k + .003 * (1 - k)), p.y + (q.y - p.y) / INNER * (d * k + .003 * (1 - k)), m + r * t * (.25 + .75 * k))) for t, d in oval])
    if stop:
        # A point at the inner end.
        y = float(np.interp(stop, [p.x for p, _ in right[::-1]], [p.y for p, _ in right[::-1]]))
        rows.append([Vector((stop, y, m + r * t * .10)) for t, _ in oval])
    rubber = sheet(rows, TIRE, (0, -math.copysign(1, half[-1][1]), 0))
    finish(rubber, 60)
    return (out + both([rubber])) if whole else both(out + [rubber])


def sleeve(name, x0, x1):
    """The joint of a bumper: a narrow piece of the same section over it."""
    half, section, (r0, r1), _ = BLADES[name]
    line = [p for p in (Vector(p) for p in smooth_line(half, 6))]
    ys = [float(np.interp(x, [p.x for p in line[::-1]], [p.y for p in line[::-1]])) for x in (x0, x1)]
    pts = [Vector((x0, ys[0])), Vector((x1, ys[1]))]
    s = math.copysign(1, ys[0])
    prof = [(z, d - .0015) for z, d in section if z < r0 + .001] , [(z, d - .0015) for z, d in section if z > r1 - .001]
    return [sheet([[Vector((p.x, p.y - s * d, z)) for z, d in q] for p in pts], CHROME, (0, -s, 0)) for q in prof if len(q) > 1]


def bumpers(parts):
    for name in BLADES:
        parts += blade(name)
    parts += both(sleeve("low f", .748, .712) + sleeve("low b", .714, .672))
    parts += plate_at(Vector((0, 2.316, .4140)), False)
    parts.append(box((0, 2.302, .4140), (.30, .024, .060), TRIM, .004, 1))
    # What carries the upper blades, and dark sheets that close what lies behind both tiers.
    parts += both([box((x_, y, z), (.040, .040, .030), TRIM, .004, 1) for x_, y, z in ((.560, 2.190, .4880), (.690, 2.150, .4880), (.430, -2.625, .5370), (.620, -2.615, .5370))])
    # Two pipes side by side on the left, open at their ends, and what one sees of the car's underside.
    for x_ in (-.382, -.440):
        a, b = Vector((x_, -2.300, .322)), Vector((x_, -2.548, .312))
        out = (b - a).normalized()
        parts += [tube([a, b - out * .06], .0235, STEEL, 12), turned([(-.065, .0238), (0, .0238), (0, .0212), (-.050, .0212), (-.050, 0)], 14, STEEL, b, out)]
    parts += [box((0, -2.10, .335), (.96, .56, .10), TIRE, .03, 1), box((0, 1.72, .275), (.86, .58, .09), TIRE, .03, 1), box((0, 2.02, .255), (1.02, .16, .06), TIRE, .02, 1)]


def mirror():
    """A bright housing with round corners on the front of the door's window, its glass towards the driver."""
    out = []
    rows = []
    for x_, s_, y_ in ((.806, .86, .004), (.812, .95, 0), (.846, 1, -.002), (.900, 1, -.012), (.928, .94, -.020), (.938, .78, -.026)):
        ring_ = rounded([(.4640, .9310, .014), (.5470, .9310, .022), (.5530, 1.0340, .028), (.4640, 1.0460, .014)], .014, 3)
        c = Vector((.505, .988))
        rows.append([Vector((x_, c.x + (p.x - c.x) * (.70 + .30 * s_) + y_, c.y + (p.y - c.y) * s_)) for p in ring_])
    n = len(rows[0])
    vs, fs = [v for r in rows for v in r], [[i * n + k, i * n + (k + 1) % n, (i + 1) * n + (k + 1) % n, (i + 1) * n + k] for i in range(len(rows) - 1) for k in range(n)]
    o = solid(make("mirror", vs, fs + [list(range(n)), list(range((len(rows) - 1) * n, len(rows) * n))], CHROME))
    finish(o, 40)
    out.append(o)
    glass = [Vector((x_, .4620 + y_, z)) for x_, y_, z in ((.818, -.0010, .9430), (.924, -.0215, .9470), (.924, -.0215, 1.0290), (.818, -.0010, 1.0330))]
    out.append(make("glass", glass, [[0, 1, 2, 3]], REFLECTOR))
    if out[1].data.polygons[0].normal.y > 0:
        out[1].data.flip_normals()
    foot = rounded([(.448, .910, .008), (.596, .910, .006), (.548, .966, .02), (.532, 1.012, .012), (.452, 1.012, .008)], .008, 3)
    out += [prism(foot, "x", .724, .770, TIRE), box((.788, .506, .968), (.070, .050, .044), TIRE, .010, 2)]
    return out


def aerial(skin):
    """It stands on the left rear wing, pulled in."""
    at_, _, _ = FROM_TOP.shoot(skin, (-.759, -1.960))
    return [turned([(-.004, .0150), (.004, .0145), (.012, .0100), (.030, .0055), (.034, .0055), (.036, 0)], 12, RIM, at_, Vector((-.20, -.10, 1)))]


def petals(count=15):
    """The cast disc: ribs from the hub to the rim, and a slot between each two of them."""
    x_at = Curve((.066, .0400), (.080, .0440), (.100, .0520), (.120, .0590), (.150, .0640), (.158, .0650))
    verts, faces, materials = [], [], []
    half = math.pi / count
    for k in range(count):
        a0 = 2 * k * half
        start = len(verts)
        outer = [(-1, .0660), (1, .0660), (1, .1580), (-1, .1580)]
        border = [(u * half * .999, r) for u, r in ((-1, .0660), (0, .0660), (1, .0660), (1, .1120), (1, .1385), (1, .1580), (0, .1580), (-1, .1580), (-1, .1385), (-1, .1120))]
        slot = [(u * half, r) for u, r in ((-.30, .1262), (0, .1255), (.30, .1262), (.60, .1310), (.64, .1385), (.56, .1475), (0, .1500), (-.56, .1475), (-.64, .1385), (-.60, .1310))]
        for line, dx, m in ((border, 0, 1), (slot, 0, 1), (slot, -.016, .97)):
            verts += [polar(x_at(r) + dx, .1385 + (r - .1385) * m, a0 + u * m) for u, r in line]
        n = len(border)
        for j in range(2):
            for i in range(n):
                p, q = start + j * n + i, start + j * n + (i + 1) % n
                faces.append((p, q, q + n, p + n))
                materials.append(RIM if j == 0 else TRIM)
        # A narrow rib stands on the metal between two slots.
        b, first = a0 + half, len(verts)
        for r, h, t in ((.0990, -.0010, .0016), (.1060, .0055, .0024), (.1300, .0075, .0026), (.1520, .0070, .0026), (.1580, .0040, .0026)):
            verts += [polar(x_at(r) - .001, r, b - t / r * 1.5), polar(x_at(r) + h, r, b - t / r * .7), polar(x_at(r) + h, r, b + t / r * .7), polar(x_at(r) - .001, r, b + t / r * 1.5)]
        for i in range(4):
            for j in range(3):
                p = first + i * 4 + j
                faces.append((p, p + 1, p + 5, p + 4))
                materials.append(RIM)
    o = mesh(verts, faces, materials)
    if sum(p.normal.x * p.area for p in o.data.polygons) < 0:
        o.data.flip_normals()
    return o


def wheel():
    """The cast wheel with fifteen slots, five bolts around a cap with the star, and a broad tyre."""
    t = .1080
    tire = [(.080, .187), (.094, .206), (t, .238), (.105, .262), (.095, .285), (.078, .301), (.046, RADIUS), (.042, .303), (.034, .303), (.030, RADIUS), (-.030, RADIUS), (-.034, .303), (-.042, .303), (-.046, RADIUS), (-.078, .301), (-t, .240), (-.080, .187)]
    parts = [spin([(x, r, TIRE if i else None) for i, (x, r) in enumerate(tire)], 24), petals(),
             spin([(.0360, .0600, None), (.0360, .1600, TIRE)], 15),
             spin([(.0650, .1575, None), (.0700, .1660, RIM), (.0730, .1740, RIM), (.0850, .1775, RIM), (.0880, .1850, RIM), (.0870, .1915, RIM), (.0780, .1925, RIM), (-.078, .188, TRIM), (-.078, 0, TRIM)], 30),
             spin([(.0600, 0, None), (.0595, .0300, STEEL), (.0560, .0425, STEEL), (.0440, .0440, STEEL), (.0385, .0450, TRIM), (.0385, .0640, RIM), (.0400, .0672, RIM)], 20)]
    for i in range(5):
        a = math.tau * i / 5
        parts.append(spin([(.0380, .0085, None), (.0480, .0080, TRIM), (.0480, 0, TRIM)], 6, (.0545 * math.cos(a), .0545 * math.sin(a))))
    for o in parts:
        finish(o, 34)
    return join("wheel", parts + badges.star(badges.Place((.0592, 0, 0), (1, 0, 0)), .0330, None, None, .0022))


def interior(parts):
    cabin(parts, SEAT_AT, [math.radians(a) for a in (90, 180, 270, 0)], .350, .905, .700, shelf=(-1.500, .905, .36), bench=-.300)
    for x_ in (-.36, .36):
        parts += [box((x_, -1.420, 1.010), (.270, .100, .150), SEAT, .045, 3, rot=(.20, 0, 0)), box((x_, -1.425, .905), (.05, .03, .10), TRIM)]
    CAR.beside_wheels(parts, wider(ARCH_B))
    parts += looking_glass(.235, 1.255, (0, 1.325))


ROUGH_F = [(1.890, .235), (1.870, .500), (1.750, .620), (1.590, .662), (1.390, .662), (1.200, .612), (1.090, .478), (.968, .235)]
ROUGH_B = [(-1.030, .235), (-1.150, .515), (-1.260, .620), (-1.392, .656), (-1.600, .652), (-1.740, .600), (-1.840, .463), (-1.935, .235)]


def traffic(level):
    far = level == "far"
    stations = [REAR, -2.57, -2.42, -1.95, -1.66, -1.24, -1.02, -.30, .16, .97, 1.96, 2.10, FRONT] if far else [REAR, -2.50, -1.90, -1.62, -1.24, -1.0, .16, .97, 1.89, 2.06, FRONT]
    k, arches = 3 if far else 6, [ROUGH_F, ROUGH_B] if far else [a[:1] + a[2:6] + a[7:] for a in (ROUGH_F, ROUGH_B)]
    arches = [[p for p in a[:-1] for _ in range(k)] + a[-1:] for a in arches]
    side = [(-.342, .930), (-.342, 1.298), (-.985, 1.285), (-1.050, 1.229), (-1.278, .930)]
    rear = mirror_x([(0, 1.297), (.505, 1.2805), (.6035, 1.238), (.7165, .968), (0, .957)])
    parts, hull = light(COACH, level, stations, arches, [[p[:2] for p in FRONT_GLASS if p[:2] in ((.572, .928), (.292, 1.228), (.219, 1.274), (-.243, 1.297), (-.195, .928))], side], ((FROM_FRONT, CAR.screen), (FROM_BACK, rear)), CAR.inner + .01, CAR.sill)
    parts += [decal(hull, FROM_BACK, box_of(-.265, .265, .567, .688), TRIM, .006)]
    right = [decal(hull, FROM_FRONT, box_of(.392, .650, *LAMP_Z), LAMP, .005), decal(hull, FROM_FRONT, box_of(.652, .756, *LAMP_Z), PRESSED, .005), decal(hull, FROM_FRONT, box_of(.760, .800, *LAMP_Z), AMBER, .005), decal(hull, SIDE_R, box_of(1.955, 2.058, *LAMP_Z), AMBER, .005),
             decal(hull, FROM_BACK, box_of(.292, .364, *TAIL_Z), PRESSED, .006), decal(hull, FROM_BACK, box_of(.365, .691, *TAIL_Z), TAIL, .006), decal(hull, FROM_BACK, box_of(.692, .785 if far else .800, *TAIL_Z), AMBER, .006), decal(hull, SIDE_R, box_of(-2.566 if far else -2.580, -2.465, *TAIL_Z), AMBER, .005)]
    if far:
        right += [decal(hull, SIDE_R, [(1.022, .331), (-1.078, .335), (-1.078, .360), (1.022, .357)], RIM, .006), decal(hull, SIDE_R, [(1.17, .568), (-1.17, .587), (-1.17, .601), (1.17, .582)], TIRE, .006),
                  on_pane(RAIL_OUT, RAIL_IN, ((0, .012), (1, .012)), RIM, 9), box((.872, .506, .988), (.120, .070, .090), REFLECTOR)]
    parts += both(right)
    # The grille as a block with a dark front.
    line = [(-.388, .47), (.388, .47), (.388, .765), (.300, .797), (0, .816), (-.300, .797), (-.388, .765)]
    parts += [prism(line, "y", 2.10, 2.205, CHROME), prism([(-.330, .490), (.330, .490), (.330, .742), (-.330, .742)], "y", 2.12, 2.212, TRIM)]
    for name in BLADES:
        if far or name.startswith("low"):
            parts += blade(name, level)
    return [o for o in parts if o] + [box((0, 2.312, .414), (.51, .012, .104), TRIM)]


def build():
    parts, panes = [], []
    skin, screen = shell(parts, panes)
    parts += sides(skin) + lid(skin, screen)
    flap_ = rounded([(-1.800, .8900), (-1.984, .8860), (-1.984, .7900), (-1.800, .7900)], .020, 3)
    parts.append(gap(skin, flap_ + flap_[:1], .0045, SIDE_R))
    face(parts, skin)
    tail(parts, skin)
    bumpers(parts)
    interior(parts)
    parts += both(mirror()) + aerial(skin)
    return done([o for o in parts if o], panes, wheel())


if __name__ == "__main__":
    run(Spec("w116", AXLE, RADIUS, .215, TRACK, .1925, lambda p: True, lift=.016, far_only=traffic, disc=RIM, far_glass=False), build)
