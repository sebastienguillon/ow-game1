"""Renault 5 GTL of October 1984, the "Supercinq": the three-door car of the launch. Run as in carkit.py.

Measured in seven photos of four cars at once, with the plates as a scale. What makes the shape: the old Renault 5's outline on a longer car, a hatch in one plane between lamps and black pillars that lie on its
bevelled corners, a plain face with square lamps beside thin dark bars, amber flashers around the corner below them, and charcoal bumpers that go on along the doors as a broad band above a painted sill.
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import badges
from audi80 import Way, laid
from classic_wheels import mesh, polar, spin
from family import *
from talbot1308 import hair, reflector, swab

AXLE, TRACK, RADIUS = 1.2035, (.6615, .6455), .275
REAR = -1.740
SEAT_AT = (.325, -.165, .455)
PLATE_TEXT = "418 FRD 75"
DARK = TRIM      # bumpers and flanks: anthracite. PLASTIC comes out pale grey in the sun

# Along the middle: the hatch, the roof, the screen, and the bonnet where it really lies.
CENTRE = Curve((REAR, .600), (-1.734, .625), (-1.729, .645), (-1.7155, .697), (-1.672, .765), (-1.6245, .842), (-1.582, .905), (-1.536, .962), (-1.416, 1.100), (-1.311, 1.215), (-1.227, 1.309), (-1.203, 1.332), (-1.186, 1.343), (-1.164, 1.352), (-1.12, 1.363),
               (-1.0, 1.376), (-.8, 1.386), (-.5, 1.392), (-.3, 1.393), (0, 1.390), (.15, 1.383), (.24, 1.374), (.30, 1.362))
HOOD = [(.78, .9490), (.885, .936), (1.0, .918), (1.1, .901), (1.2, .883), (1.3, .864), (1.4, .8445), (1.5, .824), (1.58, .809), (1.64, .797), (1.68, .788), (1.70, .7825), (1.715, .7765), (1.728, .7680), (1.738, .7570), (1.746, .7430), (1.752, .7280), (1.756, .7110)]     # a wedge as good as straight, and a crisp lip
CROWN = Curve((-1.60, 0), (-1.30, .010), (-1.21, .045), (-1.12, .075), (-.95, .088), (.40, .088))      # how much lower the roof is towards the sides, times x squared
FOLD = Curve((-1.25, 0), (-1.10, .008), (-.95, .012), (.40, .012))
DROP = [(.70, .036), (.82, .035), (1.0, .034), (1.2, .027), (1.4, .0165), (1.52, .0095), (1.62, .0050), (1.70, .0030), (1.80, .0030)]      # how much lower the bonnet is at its joints: at the lip it is straight from side to side

WIDTH = Curve((-1.69, .6060), (-1.662, .6125), (-1.6527, .6165), (-1.6494, .6420), (-1.6443, .6680), (-1.6252, .7010), (-1.5862, .7255), (-1.5367, .7370), (-1.48, .7455), (-1.39, .755), (-1.2, .772), (-1.0, .783), (-.46, .792), (.3, .793), (.75, .790), (1.0, .787), (1.3, .783), (1.45, .779), (1.50, .772), (1.56, .755), (1.62, .727), (1.66, .705), (1.70, .686), (1.73, .672), (1.76, .660))
INWARD = Curve((.250, .110), (.285, .075), (.345, .048), (.40, .025), (.45, .010), (.52, 0), (.60, .003), (.63, .007), (.70, .013), (.778, .023), (.84, .040), (.884, .060), (.95, .082), (1.0, .098), (1.1, .137), (1.2, .175), (1.281, .207), (1.32, .224), (1.40, .262))      # how far the flank leans in, over the height
UPPER = Curve((-1.75, .623), (-1.4, .623), (-.46, .610), (.77, .591), (1.0, .583), (1.8, .583))      # the upper edge of the dark panels
JOINT_X = [(.70, .674), (.82, .668), (.90, .656), (1.0, .644), (1.1, .633), (1.2, .625), (1.3, .618), (1.4, .612), (1.5, .608), (1.6, .606), (1.65, .608), (1.70, .612), (1.72, .615), (1.80, .620)]
EDGE_X = Curve((.70, .684), (.82, .680), (.90, .6765), (1.0, .6735), (1.2, .6660), (1.4, .6590), (1.5, .6565), (1.6, .6560), (1.70, .6560), (1.74, .6565), (1.78, .6600), (1.81, .6640))      # where the top of the wing turns down into the flank
BOTTOM = Curve((-1.75, .370), (-1.45, .350), (-1.35, .310), (-1.0, .287), (.90, .283), (1.40, .290), (1.55, .330), (1.80, .340))
LEAN_S = Curve((.25, .150), (.32, .115), (.40, .070), (.48, .035), (.56, .012), (.60, .014), (.63, .018), (.67, .030), (.71, .046), (.80, .046))      # how far the face leans back over the height
LEAN_F = Curve((.25, .150), (.32, .115), (.40, .070), (.48, .035), (.56, .012), (.60, .014), (.63, .018), (.71, .046), (.745, .055), (.765, .068), (.78, .075), (.80, .080))      # the same for the lamps between bonnet and grille
LEAN_B = Curve((.25, .190), (.33, .160), (.40, .115), (.48, .060), (.56, .020), (.61, 0), (.70, 0))      # behind the bumper the end panel falls away
BOW_F = Curve((0, 0), (.2, .004), (.39, .015), (.53, .036), (.65, .060), (.70, .078), (.74, .115), (.80, .115))      # how far the face bends back towards the corners
BOW_B = .130

SCREEN = Windscreen((.552, .250, 1.328, .050, .036), (.700, .725, .930, .125, .012), (.667, .820, .130), ((.724, .915), (.572, 1.325)), .028, (.045, .040), tight=.014, curl=.8, reach=1.04)


def pulled(s):
    """How much of the lean of the face a station has."""
    return smooth(1.50, FRONT, s)


def station_of(y, z):
    """The station that lies at y at the height z."""
    a, b = y, y + .10
    for _ in range(40):
        m = (a + b) / 2
        a, b = (m, b) if m - pulled(m) * LEAN_S(z) < y else (a, m)
    return a


FRONT = 1.757 + LEAN_S(.7110)
LID = Curve(*[(station_of(y, z), z) for y, z in HOOD])
DROP, JOINT_X = (Curve(*[(station_of(y, .80), v) for y, v in line]) for line in (DROP, JOINT_X))


def nosing(s):
    return smooth(1.30, FRONT, s)


def aft(s):
    return smooth(-1.02, -1.30, s)


def true(s):
    """Where the flank of a station lies: both ends bend back towards their corners."""
    return s - nosing(s) * .080 - pulled(s) * .012 + aft(s) * .070


def upper(s):
    """The same just below the windows, where the stations beside the windscreen are bent."""
    return s - SCREEN.swept(.69, s)


def w(inward, ends=0.0):
    """ends: how much further in the flank runs below the bumpers."""
    return lambda s: WIDTH(true(s)) - (inward(s) if callable(inward) else inward) - ends * (smooth(-1.385, -1.420, true(s)) + smooth(1.475, 1.510, true(s)))


def low(s):
    return BOTTOM(true(s))


def level_at(z, ends=0.0, n=1, fine=False):
    """A line at one height along the car, unless the bottom rises above it."""
    height = lambda s: max(z, low(s) + .014 + (z - .285) * .20)
    return Line(height, w(lambda s: INWARD(height(s)), ends), n, fine=fine)


def on_wing(s):
    return smooth(.68, .86, upper(s))


def beside(s):
    """How far the edge of the wing lies outside the bonnet's joint, and how much lower."""
    e = max(EDGE_X(s) - JOINT_X(s), .009)
    return e, e * .24


def lid_at(s):
    return LID(s) - DROP(s)


def crest(s):
    """(x, z) of the shoulder below the windows, which runs on as the edge of the wing beside the bonnet's joint. Nothing on the flank rises above the hatch where that comes down to the tail."""
    y, k = upper(s), on_wing(s)
    z = min(.899, CENTRE(s) - .012 if s < -1.2 else 9)
    a = Vector((WIDTH(true(s)) - INWARD(z), z))
    return a if not k else a.lerp(Vector((JOINT_X(y) + beside(y)[0], lid_at(y) - beside(y)[1])), k)


def panel(d):
    """The upper edge of the dark panels, and a line d below it."""
    return lambda s: min(UPPER(true(s)), crest(s).y - .022) - d


def share(t, d, tail):
    """A point of the soft roll between the dark panels and the shoulder: at the share t of the way up, and d of the way in. Beside the rear lamps the flank leans in straighter (tail)."""
    k = lambda s: d + (tail - d) * smooth(-1.18, -1.48, true(s))
    return Line(lambda s: panel(0)(s) * (1 - t) + crest(s).y * t, lambda s: w(.0055)(s) * (1 - k(s)) + crest(s).x * k(s), 1, fine=t not in (.31, .70))


def up(z, n=2, fine=False):
    """The sides of the cabin lean in from the shoulder."""
    def x(s):
        k, c = on_wing(s), crest(s)
        return (WIDTH(true(s)) - INWARD(z)) * (1 - k) + (c.x - .25 * (z - c.y)) * k
    return Line(lambda s: z, x, n, fine=fine)


LINES = [Line(low, w(lambda s: INWARD(max(.285, low(s) - .03)), .080), 1), Line(lambda s: low(s) + .010, w(lambda s: INWARD(max(.285, low(s) - .03)) - .012, .076), 1, fine=True), level_at(.345, .065), level_at(.400, .055, 1, True), level_at(.450, .045, 2),
         level_at(.520, .040, 2, True), Line(panel(.022), w(.0025, .040), 1), Line(panel(0), w(.0055), 1, True), share(.16, .06, .080), share(.31, .145, .205), share(.45, .22, .375), share(.58, .31, .54), share(.70, .44, .69), share(.80, .59, .805), share(.90, .78, .905),
         Line(lambda s: crest(s).y, lambda s: crest(s).x, 1, True), up(.950, 1), up(1.00, 2, True), up(1.10), up(1.20, 1, True), up(1.281, 1), up(1.32, 1, True), up(1.42, 1)]


def top(x, s):
    a = abs(x)
    if s > .6:      # the bonnet falls away to its joints, and the wing beside it goes on over a round edge
        c, jx, jz, (e, low_) = LID(s), JOINT_X(s), lid_at(s), beside(s)
        if a >= jx:
            return jz - low_ * min((a - jx) / e, 1.6) ** 1.5
        t = a / jx
        return c - (c - jz) * (.45 * t * t + .55 * t ** 7)
    a = min(a, .60)
    return CENTRE(s) - CROWN(s) * a * a - FOLD(s) * (a / .50) ** 8


# The bevelled corners beside the hatch, which carry the lamps and the dark pillars.
BEVEL_W = Curve((REAR, .008), (-1.70, .012), (-1.492, .080), (-1.412, .075), (-1.311, .072), (-1.239, .060), (-1.198, .052), (-1.10, .048), (.60, .048), (.90, .018), (1.50, .018), (1.70, .012), (FRONT, .008))
BEVEL_H = Curve((REAR, .008), (-1.70, .012), (-1.492, .100), (-1.412, .075), (-1.311, .068), (-1.239, .055), (-1.198, .048), (-1.10, .046), (.60, .046), (.90, .014), (1.50, .014), (1.70, .010), (FRONT, .008))


# The inner and the outer edge of the rear lamp, of the piece below it and of the dark pillar above, over the height: (height, right, along the car). Between them the corner is round: it stands BULGE proud of the line from edge to edge.
INNER_EDGE = [(.640, .6062, -1.6850), (.680, .6056, -1.6720), (.711, .6047, -1.6595), (.750, .6040, -1.6330), (.800, .6015, -1.6025), (.850, .5965, -1.5740), (.900, .5905, -1.5440), (.950, .5830, -1.5090), (1.000, .5745, -1.4700), (1.100, .5510, -1.3840), (1.200, .5270, -1.2940), (1.305, .5025, -1.1980)]
OUTER_EDGE = [(.640, .7285, -1.5410), (.680, .7245, -1.5370), (.711, .7193, -1.5325), (.750, .7122, -1.5104), (.800, .7032, -1.4816), (.850, .6943, -1.4527), (.900, .6845, -1.4230), (.950, .6752, -1.3950), (1.000, .6662, -1.3665), (1.100, .6290, -1.2965), (1.200, .5940, -1.2270), (1.305, .5560, -1.1550)]
BULGE = .027
INNER_X, INNER_Y, OUTER_X, OUTER_Y = (Curve(*[(row[0], row[k]) for row in edge]) for edge in (INNER_EDGE, OUTER_EDGE) for k in (1, 2))


def rounded_corner(z, u):
    """A place on that corner at a height, at the share u of the way from the inner to the outer edge, and the level direction in which it bulges."""
    a, b = Vector((INNER_X(z), INNER_Y(z))), Vector((OUTER_X(z), OUTER_Y(z)))
    out = Vector(((b - a).y, -(b - a).x)).normalized()
    return a.lerp(b, u) + out * BULGE * (1 - (2 * u - 1) ** 2), out


def proud(x, y, z):
    """How far a place stands outside of the metal below the lamp, which lies 4 mm deeper than the glass."""
    a, b = Vector((INNER_X(z), INNER_Y(z))), Vector((OUTER_X(z), OUTER_Y(z)))
    u = (Vector((x, y)) - a).dot(b - a) / (b - a).length_squared
    at_, out = rounded_corner(z, u)
    return (Vector((x, y)) - at_).dot(out) + .0055


CHAMFER = {}


def chamfer(s):
    """(width, height, how flat) of the corner at a station, so that it lies on the surface of the lamp."""
    if s not in CHAMFER:
        x = COACH.flank(s)
        ze = COACH.edge(s, x)
        place_ = lambda u, v: warp(u, s, v)
        a, b = x(ze), ze
        while a > INNER_X(top(a, s)) - .003:      # inwards to where the hatch ends
            a -= .0005
        while b > .645 and place_(x(b), b)[1] < OUTER_Y(b):      # down the flank to where the lamp ends
            b -= .0005
        foot, head, tip = Vector((x(b), b)), Vector((a, top(a, s))), Vector((x(ze), ze))
        mid, k = (foot + head) / 2, 0.0
        while k < .5 and proud(*place_(*mid.lerp(tip, k))) < 0:
            k += .01
        CHAMFER[s] = max(x(ze) - a, .008), max(ze - b, .008), 1 - 2 * k
    return CHAMFER[s]


def beside_lamp(s):
    """How much the corner of a station is that of the lamp: 0 at the roof and behind the bumper."""
    return smooth(-1.225, -1.290, s) * (1 - smooth(-1.7235, -1.7300, s))


def corner(s):
    k = beside_lamp(s)
    a, b = (BEVEL_W(s), BEVEL_H(s)), chamfer(s) if k else (0, 0)
    return a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k


def bevel(s):
    k, a = beside_lamp(s), .70 * smooth(-1.17, -1.24, s) * (1 - smooth(-1.7235, REAR, s))
    return a + (chamfer(s)[2] - a) * k if k else a


def warp(x, y, z):
    return x, y - nosing(y) * BOW_F(abs(x)) - pulled(y) * LEAN_S(z) + aft(y) * BOW_B * x * x + smooth(-1.62, REAR, y) * LEAN_B(z), z


STATIONS = [REAR, -1.737, -1.7315, -1.726, -1.7227, -1.7194, -1.7143, -1.706, -1.6965, -1.686, -1.674, -1.662, *np.linspace(-1.648, -1.256, 22), *np.linspace(-1.238, -1.112, 11), -1.08, -1.04, *np.linspace(-.980, .080, 10), .140,
            *np.linspace(.97, 1.40, 9), *np.linspace(1.445, 1.60, 5), *np.linspace(1.63, 1.745, 7), 1.758, 1.768, 1.776, 1.782, 1.787, 1.791, 1.7945, 1.7975, 1.800, FRONT]
COACH = Coach(STATIONS, LINES, top, corner, [0, .02, .045, .08, .13, .20, .30, .42, .55, .70, .85, 1], warp, .008, .006, bevel=bevel, screen=SCREEN)
COACH.valley = "flat"
COACH.cols = {None: ([.2, .42, .64, .82, .93, 1], [.25, .50, .68, .79, .87, .93, .97, 1]), "far": 0, "tiny": 0}

ARCH_F = smooth_line([(1.512, .235), (1.508, .320), (1.504, .400), (1.498, .470), (1.490, .530), (1.480, .575), (1.445, .600), (1.380, .622), (1.300, .639), (1.200, .645), (1.080, .636), (1.000, .608), (.960, .572), (.920, .500), (.885, .420), (.862, .340), (.852, .235)], 2)
ARCH_B = smooth_line([(-.848, .235), (-.860, .300), (-.895, .380), (-.940, .450), (-.990, .505), (-1.050, .543), (-1.120, .558), (-1.240, .563), (-1.340, .560), (-1.390, .543), (-1.412, .500), (-1.436, .455), (-1.472, .402), (-1.500, .350), (-1.515, .235)], 2)
DOOR_GLASS = [(.632, .895, .010), (.524, 1.010), (.394, 1.148), (.284, 1.250), (.236, 1.279, .05), (.179, 1.2925), (-.100, 1.2910), (-.4105, 1.2860, .014), (-.3790, 1.0870), (-.3465, .8905, .014), (.150, .8920)]
QUARTER_GLASS = [(-.4765, .8990, .010), (-.4850, 1.1000), (-.4880, 1.2890, .014), (-.700, 1.2900), (-.9620, 1.2880, .035), (-1.0100, 1.2470), (-1.1300, 1.0840), (-1.2490, .9170, .030), (-.850, .9000)]
BACKLIGHT = mirror_x([(0, 1.3080, .5), (.230, 1.3060, .3), (.4200, 1.2950, .040), (.4650, 1.1070, .5), (.5080, .9170, .050), (.260, .9130, .3), (0, .9110, .5)])

# Looks at the bevelled rear corner.
CORNER = Frame((.6, -1.6, 0), (1, 1, 0), (-1, 1, 0))
LAMP_B = [(-.0292, .7110), (.1321, .7110), (.2119, 1.0000), (.0714, 1.0000)]      # on that board: inner foot, outer foot, outer head, inner head
POST = [(.0714, 1.0000), (.2119, 1.0000), (.2850, 1.3350), (.2010, 1.3350)]


def wider(path, d=.013):
    """The arch cut into the skin is a little larger than the opening: whatever the simplified versions make of its edge stays behind the lip."""
    a, b = min(p[0] for p in path), max(p[0] for p in path)
    c, r, top_ = (a + b) / 2, (b - a) / 2, max(p[1] for p in path)
    return [Vector((c + (p[0] - c) * (r + d) / r, p[1] + d * smooth(.25, top_, p[1]))) for p in path]


CAR = Family(COACH, (wider(ARCH_F), wider(ARCH_B)), [DOOR_GLASS, QUARTER_GLASS], SCREEN.outline(), BACKLIGHT, (-1.440, .730, .300, (-.780, .600)), .46, None, (.013, .028, .028), (None, None), .010, .05, lips=(None, None), rubber=(TIRE, TIRE), under=-.95, bowed=True)

FRONT_JOINT = [(.7010, .8950), (.7240, .8480), (.7400, .8000), (.7555, .7210), (.7640, .6500), (.7670, .5960), (.7650, .4900), (.7560, .4000), (.7460, .3400), (.7360, .2900)]
REAR_JOINT = [(-.4770, 1.3080), (-.4730, 1.1000), (-.4700, .9000), (-.4680, .7600), (-.4650, .6200), (-.4570, .4800), (-.4480, .3550), (-.4430, .2900)]
GRIP = [(-.4760, .7880), (-.5020, .7900), (-.5170, .7700), (-.5180, .7100), (-.5020, .6850), (-.4760, .6830)]
SILL_LINE = Curve((-.90, .3560), (-.45, .3530), (.30, .3440), (.90, .3340))


def nose(u, v, d):
    """A point on the face, d ahead of it."""
    return Vector((u, FRONT - BOW_F(abs(u)) - LEAN_F(v) + d, v))


LAMP_AT = [(.3940, .6300, .005), (.6690, .6290, .005), (.6465, .7590, .017), (.4040, .7630, .011)]
# The opening under the lip: it ends right beside the glass, and beside the lamps the lip comes down to the bars in a wide bend.
MOUTH = mirror_x([(0, .7175, .5), (.3690, .7165, .007), (.3960, .7662, .030), (.6492, .7620, .020), (.6715, .6262, .004), (0, .6262, .5)])
FOOT = .7165      # where the paint of the hatch ends above its dark foot
PLATE_HOLLOW = mirror_x([(0, .8600, .5), (.2850, .8600, .016), (.3140, .7180, .010), (0, .7180, .5)])


# --- The pressing ----------------------------------------------------------------------------

def paint(hull):
    """The dark band along the doors, the panel under the lamps, the foot of the hatch, and the corners above and below the rear lamps."""
    band = [(y, UPPER(y)) for y in np.linspace(-1.52, 1.10, 15)] + [(y, SILL_LINE(y)) for y in np.linspace(1.10, -1.10, 8)] + [(-1.52, .3560)]
    for f in (SIDE_R, SIDE_L):
        painted(hull, f, band, DARK)
    painted(hull, FROM_FRONT, box_of(-.5340, .5340, .5000, .6285), TRIM)
    painted(hull, FROM_BACK, [(-.6000, FOOT), (.6000, FOOT), (.6250, .5000), (-.6250, .5000)], DARK)
    a, b = LAMP_B[0], LAMP_B[1]
    for f in (CORNER, CORNER.mirrored()):
        painted(hull, f, [(a[0] - .007, a[1] + .004), (b[0] + .0010, b[1] + .004), (b[0] + .0030, .5600), (a[0] - .060, .5600)], DARK)
        painted(hull, f, POST, SATIN)
        painted(hull, f, [(u - .002 if i in (1, 2) else u, v) for i, (u, v) in enumerate(LAMP_B)], TIRE)
    lid_ = [p for p in HATCH if p[1] > FOOT - .001]
    painted(hull, FROM_BACK, mirror_x([(0, FOOT)] + lid_ + [(.4900, 1.3650), (0, 1.3650)]), PAINT)
    for s in SIDES:      # the gap between the hatch and the lamp is black
        gap = [p for p in HATCH if p[1] < 1.01]
        painted(hull, FROM_BACK, [(s * x, z) for x, z in gap] + [(s * (x + .0160), z) for x, z in gap[::-1]], TIRE)


def shell(parts, panes):
    def more(skin):
        hollow = pocket(skin, FROM_BACK, rounded(PLATE_HOLLOW, .012, 3), lambda p: .006 + .044 * (.8600 - p[1]) / .142, PAINT, .05, draft=.010, lift=.003)
        return [pocket(skin, FROM_FRONT, rounded(MOUTH, .01), .080, TIRE, .05, lift=.03), hollow] + both([pocket(skin, SIDE_R, rounded(GRIP, .010, 3), .016, PAINT, .03, draft=.008, lift=.003)])
    # What lies in the shade of the bumpers.
    dark = [(TIRE, lambda c, n, z: (c.y > 1.30 and c.z < .5745 or c.y < -1.43 and c.z < .565))]
    skin = CAR.shell(parts, panes, more, dark, paint)
    front = [Vector(p) for p in ARCH_F if p[1] > .300 and not (p[0] > 1.3 and p[1] < .570)]
    k = next(i for i, p in enumerate(front) if p.x < 1.1 and p.y < UPPER(p.x))
    a_, b_ = front[k - 1], front[k]
    t = (a_.y - UPPER(a_.x)) / ((a_.y - UPPER(a_.x)) - (b_.y - UPPER(b_.x)))
    meet = a_.lerp(b_, t)
    lip_ = flare(skin, resample(front[:k] + [meet], .040, False) + resample([meet] + front[k:], .040, False)[1:], PAINT)
    blacken(lip_, lambda c, n, z: c.y < meet.x + .02 and c.z < UPPER(c.y), DARK)
    right = [lip_, flare(skin, resample([Vector(p) for p in ARCH_B if p[1] > .300], .040, False), DARK)]
    parts += both(right)
    return skin


def flare(skin, path, material):
    """The folded edge of a wheel arch: it stands out a little, broad at the top and narrow at its feet."""
    rows, pts, high_ = [], path, .60
    for i, p in enumerate(pts):
        t = pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]
        out = Vector((t.y, -t.x)).normalized()
        out = -out if out.dot(p - Vector((1.18 if p.x > 0 else -1.18, .30))) < 0 else out
        k = smooth(.30, high_ - .03, p[1])
        broad = .55 + .45 * k
        row = []
        for u, h in ((0, -.045), (0, .0040), (.0020, .0070), (.006, .0080), (.016, .0070), (.028, .0040), (.040, .0012), (.050, -.0008)):
            hit = SIDE_R.shoot(skin, p + out * max(u * broad, .015))
            if hit:
                back = min(u * broad - .015, 0)
                row.append(hit[0] + Vector((h * (.45 + .55 * k) if h > 0 else h, out.x * back, out.y * back)))
        if len(row) == 8:
            rows.append(row)
    o = sheet(rows, material, SIDE_R.d)
    finish(o, 45)
    return o


# --- Sides -----------------------------------------------------------------------------------

def sides(skin):
    joint = badges.marked(1)(laid)
    out = [joint(skin, SIDE_R, smooth_line([Vector(p) for p in line], 3), .0055, TIRE, .0026) for line in (FRONT_JOINT, REAR_JOINT)]
    # The joint above the dark panels, and the groove below it.
    for a, b in ((.985, .7700), (.7640, -.4620), (-.4680, -1.3850)):
        ys = np.linspace(a, b, max(3, round(abs(a - b) / .06)))
        out.append(joint(skin, SIDE_R, [(y, UPPER(y) + .0005) for y in ys], .0050, TIRE, .0024))
        if b > -1:
            out.append(joint(skin, SIDE_R, [(y, UPPER(y) - .0900) for y in np.linspace(min(a, .9350), b, len(ys))], .0052, TIRE, .0024))
        else:
            out.append(joint(skin, SIDE_R, [(y, UPPER(y) - .0900) for y in np.linspace(a, -1.0050, 9)], .0052, TIRE, .0024))
    # The step between the panels and the sill.
    for a, b in ((.8600, .7520), (.7460, -.4450), (-.4510, -.8780)):
        out.append(laid(skin, SIDE_R, [(y, SILL_LINE(y)) for y in np.linspace(a, b, max(2, round(abs(a - b) / .10)))], .0060, TIRE, .0020))
    out += gutter(skin)
    # The lock, and the dark edge of the door before the hollow for the fingers.
    at_, nor, _ = SIDE_R.shoot(skin, (-.3720, .7780))
    out += [turned([(-.002, .0115), (.0030, .0110), (.0042, .0085), (.0040, .0045)], 14, RIM, at_, nor), turned([(.0040, .0045), (.0044, .0035), (.0040, 0)], 8, TIRE, at_, nor)]
    out.append(badges.marked(1)(laid)(skin, SIDE_R, [(-.4720, .7950), (-.4720, .6780)], .0140, TIRE, .0030))
    return [o for o in out if o]


def gutter(skin):
    """The black drip rail: up the pillar beside the screen and along the edge of the roof to the hatch."""
    pillar = COACH.post(.013, .02, .96, 13)
    roof = [(y, z) for y, z in ((.150, 1.3290), (.050, 1.3330), (-.100, 1.3350), (-.400, 1.3355), (-.700, 1.3330), (-.950, 1.3270), (-1.100, 1.3190), (-1.170, 1.3120))]
    line = smooth_line([Vector(p) for p in pillar] + [Vector((y, min(z, COACH.rim(y) - .016))) for y, z in roof], 2)
    return [strip(skin, SIDE_R, line, .0125, .0065, TIRE, .035)]


def solid_of(rows, material, angle=40):
    """A closed body from rings of points."""
    n = len(rows[0])
    vs = [tuple(v) for row in rows for v in row]
    fs = [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(len(rows) - 1) for j in range(n)] + [tuple(range(n)), tuple((len(rows) - 1) * n + j for j in range(n))]
    o = solid(mesh(vs, fs, [material] * len(fs)))
    finish(o, angle)
    return o


def mirror(skin):
    """A single black mirror, on the driver's door, on a foot in the front corner of the window."""
    rows = []
    for x, y, z, d, h, r in ((.7380, .5480, .9350, .0300, .0460, .3), (.7580, .5380, .9480, .0480, .0760, .6), (.7800, .5300, .9560, .0660, .0960, 1), (.8400, .5200, .9590, .0760, .1060, 1), (.9000, .5060, .9590, .0720, .1000, 1), (.9280, .4980, .9580, .0560, .0800, .9), (.9370, .4940, .9570, .0340, .0560, .5)):
        ring_ = rounded([(-d / 2, -h / 2), (d / 2, -h / 2 + .010), (d / 2, h / 2 - .010), (-d / 2, h / 2)], .018 * r, 2)
        rows.append([Vector((-x, y + p.x, z + p.y)) for p in ring_])
    foot = patch("foot", skin, SIDE_L, [(.6420, .8940), (.5200, .8940), (.5160, .9180), (.5300, .9800), (.5520, .9750)], TIRE, .0070)
    return [o for o in (solid_of(rows, TRIM), box((-.8480, .4820, .9580), (.1420, .0040, .0840), REFLECTOR, .001, 1, rot=(0, 0, .14)), foot) if o]


def filler(skin):
    """The round lid over the filler, in the colour of the body. On the right only."""
    line = [(-1.3850 + .0620 * math.cos(a), .7480 + .0620 * math.sin(a)) for a in np.linspace(0, math.tau, 30, endpoint=False)]
    return [badges.marked(1)(laid)(skin, SIDE_R, line, .0042, TIRE, .0024, closed=True)]


# --- Bonnet, roof and hatch ------------------------------------------------------------------

def seen(x, s):
    """Where a point of the bonnet at a station lies, seen from above."""
    return x, warp(x, s - SCREEN.swept(x, s), top(x, s - SCREEN.swept(x, s)))[1]


def lid(skin, screen):
    """The bonnet with its joints, the nozzles, the wipers and the aerial."""
    joint = badges.marked(1)(laid)
    side = [seen(JOINT_X(s), s) for s in (.952, 1.02, 1.12, 1.22, 1.32, 1.42, 1.52, 1.60, 1.67, 1.72, 1.755, 1.776, 1.784)]
    out = both([joint(skin, FROM_TOP, smooth_line([Vector(p) for p in side], 3), .0058, TIRE, .0028, step=.012, tol=.0002)])
    out.append(joint(skin, FROM_TOP, [Vector(SCREEN.between(1, x)) for x in np.linspace(-.6700, .6700, 29)], .0055, TIRE, .0028, step=.012, tol=.0002))
    # From the bonnet's corner a joint leads back to the foot of the pillar.
    out += both([joint(skin, FROM_TOP, [Vector((.6690, .8200)), Vector((.6900, .7900)), Vector((.7020, .7560))], .0050, TIRE, .0026, step=.012, tol=.0002)])
    for x in (-.1790, .1790):
        at_, nor, _ = FROM_TOP.shoot(skin, (x, .8870))
        out.append(box(at_ + nor * .005, (.0150, .0140, .0130), TIRE, .003, 1))
    for how in (((-.5540, .8330), -.1500, (.0800, 1.0010), (-.4200, .9750)), ((.0790, .8810), .4100, (.6250, .9900), (.1700, .9980))):
        out += swab(skin, screen, *how)
    at_, nor, _ = FROM_TOP.shoot(skin, (0, .2630))
    out += [turned([(-.004, .0180), (.010, .0160), (.022, .0090), (.024, 0)], 12, TIRE, at_, nor), tube([at_ + Vector((0, 0, .015)), at_ + Vector((0, -.4200, .2700))], .0020, TIRE, 5)]
    return [o for o in out if o]


HATCH = [(.6045, .6250), (.6025, .6600), (.5985, FOOT), (.5960, .7900), (.5905, .8500), (.5845, .9000), (.5770, .9500), (.5685, 1.0000), (.5405, 1.1190), (.5120, 1.2350), (.4960, 1.3050)]      # its joint, seen from behind: right beside the glass of the lamps


def hatch(skin):
    joint = badges.marked(1)(laid)
    out = both([joint(skin, FROM_BACK, smooth_line([Vector(p) for p in HATCH], 4), .0060, TIRE, .0028, step=.012, tol=.0002)])
    out.append(joint(skin, FROM_TOP, smooth_line(mirror_x([(.4960, -1.1880), (.4880, -1.1700), (.4600, -1.1640), (.3000, -1.1720), (0, -1.1800)]), 3), .0060, TIRE, .0028, step=.012, tol=.0002))
    p = on(skin, FROM_BACK)
    # The rubber of the rear window has a brown inner edge.
    ring_ = [Vector(q) for q in badges.grown([Vector(q) for q in rounded(BACKLIGHT, .05)], -.0150)]
    out.append(laid(skin, FROM_BACK, ring_, .0060, WALNUT, .0030, closed=True))
    dimmed(out[-1], .35)
    # The wiper, its pivot beside the middle, and the nozzle.
    at_, nor, _ = FROM_BACK.shoot(skin, (-.1400, .8850))
    out += [turned([(-.004, .0170), (.0140, .0160), (.0200, .0120), (.0220, 0)], 12, TIRE, at_, nor), tube([at_ + nor * .018, p(-.0700, .9250, .026), p(.0300, .9640, .022), p(.1900, .9860, .018)], .0055, TIRE, 6),
            tube([p(x, z, .012) for x, z in ((.0080, .9680), (.0900, .9770), (.1900, .9820), (.2900, .9830), (.3800, .9800))], .0046, TIRE, 5)]
    at_, nor, _ = FROM_BACK.shoot(skin, (-.0600, .8850))
    out.append(turned([(-.002, .0070), (.0080, .0060), (.0100, 0)], 8, TIRE, at_, nor))
    # The lock in a dark field, two lamps for the plate in the ledge below it.
    at_ = p(0, .6930, 0)
    out += [box(at_ + Vector((0, -.0010, 0)), (.0460, .0060, .0420), TIRE, .001, 1), turned([(.0030, .0100), (.0060, .0095), (.0060, .0050), (.0050, 0)], 12, RIM, at_, (0, -1, 0))]
    for s in SIDES:
        q = p(s * .1270, .7200, 0)
        out += [box(q + Vector((0, .0200, .0010)), (.0800, .0240, .0070), TIRE, .001, 1), box(q + Vector((0, .0200, .0048)), (.0600, .0140, .0015), LAMP)]
    # Below the lock the edge is cut out for the fingers.
    out.append(badges.plate(badges.spot(skin, FROM_BACK, (0, .6540)), [(-.0560, -.0120), (.0560, -.0120), (.0480, .0090), (-.0480, .0090)], TIRE, -.001, .0012))
    return [o for o in out if o]


# --- Nose ------------------------------------------------------------------------------------

BULB = Vector((.5420, .6930))


def cell(way, corners, material, lift=.006, n=6, bulge=.0030, look=(0, -1, 0), rows=(.04, .25, .5, .75, .96)):
    """A piece of glass between four places (distance along the way, height), clockwise from the lower inner one, with edges that go down to the metal."""
    a, b, c, d = [Vector(p) for p in corners]
    grid = []
    for i in range(n + 1):
        t = i / n
        low_, high_ = a.lerp(b, t), d.lerp(c, t)
        e = .55 if i in (0, n) else 1
        row = [way(low_.x, low_.y, -.005)]
        row += [way(*low_.lerp(high_, v), (lift + bulge * (1 - (2 * v - 1) ** 2)) * e) for v in rows]
        grid.append(row + [way(high_.x, high_.y, -.005)])
    for i, (p, q) in ((0, (a, d)), (n, (b, c))):
        row = [way(*p.lerp(q, v), -.005) for v in (0, *rows, 1)]
        grid = [row] + grid if i == 0 else grid + [row]
    o = sheet(grid, material, look)
    finish(o, 35)
    return o


AROUND = Way([(0, 1.8150), (.2500, 1.8060), (.4200, 1.7870), (.5000, 1.7730), (.5360, 1.7650), (.6000, 1.7480), (.6500, 1.7300), (.6830, 1.7135), (.7050, 1.6900), (.7180, 1.6580), (.7250, 1.6300)], 1)


def headlamp(panes):
    """A square lamp that fills its opening: one clear pane with a pale edge, flush with the lip and the wing, and behind it a deep bowl and the fine lines of the pressed glass."""
    frame = rounded(LAMP_AT, .012, 4)
    edge = [Vector(p) for p in badges.grown(frame, -.0062)]
    rows = [[nose(*a, -.0230), nose(*a, -.0030), nose(*a.lerp(b, .25), -.0004), nose(*a.lerp(b, .85), -.0008), nose(*b, -.0024)] for a, b in zip(frame + frame[:1], edge + edge[:1])]
    border = dimmed(badges.marked(1)(sheet)(rows, PRESSED, (0, -1, 0)), .75)
    finish(border, 40)
    out = [border] + reflector(nose, edge, BULB, (.112, .074))
    a, b, c, d = [Vector(p[:2]) for p in LAMP_AT]
    glass = lambda u, z, e: nose(u, z, e - .0010)
    for t in np.linspace(.07, .93, 26):
        low_, high_ = a.lerp(b, t), d.lerp(c, t)
        out.append(hair(glass, [low_.lerp(high_, v) for v in (.24, .60, .93)], .0013))
    out.append(hair(glass, [a.lerp(d, .24).lerp(b.lerp(c, .24), t) for t in np.linspace(.05, .95, 6)], .0016))
    middle = (a + b + c + d) / 4
    rings = [(0, -.0060), (0, -.0010), (.012, .0010), (.045, .0022), (.20, .0032), (.50, .0042), (.80, .0046), (.97, .0046)]
    pane = badges.marked(7)(sheet)([[nose(*p.lerp(middle, k), e) for k, e in rings] for p in frame + frame[:1]], GLASS, (0, -1, 0))
    finish(pane, 50)
    panes += both([pane])
    return out


def flasher():
    """The amber glass below the lamp, around the corner of the wing."""
    a, b = AROUND.of_x(.5380), AROUND.of_y(1.6460)
    o = dimmed(cell(AROUND, [(a, .5780), (b, .5820), (b - .002, .6265), (a, .6225)], AMBER, .0025, 12, .0016, (-.5, -.85, 0)), .75)
    us = np.linspace(a - .004, b + .004, 12)
    bed = sheet([[AROUND(u, .5780 + .0040 * (u - a) / (b - a) + z, d) for z, d in ((-.0070, -.030), (-.0060, .0005), (.0475, .0005), (.0490, -.030))] for u in us], TIRE, (-.5, -.85, 0))
    finish(bed, 30)
    lines_ = [hair(lambda u, z, d: AROUND(u, z, .0050), [(u, .5820 + .0035 * (u - a) / (b - a)), (u, .6190 + .0035 * (u - a) / (b - a))], .0012) for u in np.linspace(a + .010, b - .012, 16)]
    for h in lines_:
        h.data.materials[0] = mat(AMBER)
        dimmed(h, .45)
    return [o, bed] + lines_


def face(parts, skin, panes):
    parts += both(headlamp(panes) + flasher())
    # Six slim bars before a black hollow. Their ends follow the edge of the lamps.
    end = lambda z: .3760 + (z - .6300) * .060
    ts = np.linspace(-1, 1, 11)
    for z in np.linspace(.6385, .7075, 6):
        bar = sheet([[nose(end(z) * t, z + dz, d) for dz, d in ((.0026, -.036), (.0026, -.0070), (.0016, -.0042), (-.0024, -.0032), (-.0036, -.0070), (-.0036, -.020))] for t in ts], TRIM, (0, -1, 0))
        finish(bar, 25)
        parts.append(bar)
    # Small plates close the ends of two gaps, and a narrow post carries the bars beside each lamp.
    plates = [sheet([[nose(x, z, -.0080) for z in (low_, low_ + .0110)] for x in (.3440, .3760)], TRIM, (0, -1, 0)) for low_ in (.6685, .6823)]
    parts += both(plates + [sheet([[nose(end(z) + x, z, d) for z in (.6290, .6700, .7150)] for x, d in ((-.0040, -.030), (-.0038, -.0060), (.0010, -.0060), (.0014, -.040))], TRIM, (0, -1, 0))])
    place = badges.Place(nose(0, .6710, -.0020), Vector((0, 1, .36)).normalized(), Vector((0, -.36, 1)).normalized())
    parts += badges.lozenge(place, .0740, TRIM, STEEL, .0100)


# --- Tail ------------------------------------------------------------------------------------

OUT = Vector((.589, -.667, .457)).normalized()      # the way the lamp faces


def on_lamp(u, v, d):
    """A place on the lamp: its share of the way from the inner to the outer edge and from the foot to the head, and how far it stands out. The glass lies 6 to 7 mm out, level with the wing beside it."""
    z = .711 + .289 * v
    at_, _ = rounded_corner(z, u)
    return Vector((at_.x, at_.y, z)) + OUT * (d - .0058)


def rear_lamp(white):
    """Four fields one above the other on the bevelled corner: red, amber, red, and the last one white on the right and red on the left. Along the outer edge the glass is red all the way."""
    look, out, side_ = CORNER.d, [], .815
    fields = [(.022, .978, .697, .988, TAIL, .55), (.022, side_ - .006, .512, .688, AMBER, .60), (side_, .978, .512, .688, TAIL, .55), (.022, .978, .308, .503, TAIL, .60)]
    fields += [(.022, side_ - .006, .012, .299, PRESSED, .95), (side_, .978, .012, .299, TAIL, .55)] if white else [(.022, side_ - .006, .012, .299, RED, .60), (side_, .978, .012, .299, TAIL, .55)]
    for u0, u1, v0, v1, m, light_ in fields:
        us, vs = np.linspace(u0, u1, 3 if u1 - u0 < .3 else 8), np.linspace(v0, v1, 4)
        low_ = lambda grid: [[on_lamp(u, vs[0], .001) for u in us]] + grid + [[on_lamp(u, vs[-1], .001) for u in us]]
        o = badges.marked(1)(sheet)(low_([[on_lamp(u, v, .0066) for u in us] for v in (v0 + .004, *vs[1:-1], v1 - .004)]), m, look)
        finish(o, 35)
        out.append(dimmed(o, light_))
        # The fine ribs of the glass stand upright.
        for t in np.linspace(.07, .93, 13):
            if not u0 + .01 < t < u1 - .01:
                continue
            h = hair(lambda u, v, e: on_lamp(u, v, .0074), [(t, v0 + (v1 - v0) * k) for k in (.06, .94)], .012)
            h.data.materials[0] = mat(m)
            h.data.attributes["badge"].data.foreach_set("value", [6] * len(h.data.polygons))      # flutes of a lamp, no lettering
            out.append(dimmed(h, light_ * .8))
        if m == PRESSED:
            out.append(sheet([[on_lamp(u, v, .0048) for v in (v0, v1)] for u in us], REFLECTOR, look))
    # The dark bed that shows in the joints.
    us = np.linspace(-.004, 1.004, 9)
    bed = sheet([[on_lamp(u, v, d) for v, d in ((-.006, -.020), (-.004, .0044), (.33, .0044), (.66, .0044), (1.004, .0044), (1.006, -.020))] for u in us], TIRE, look)
    ends_ = [sheet([[on_lamp(u, v, d) for v in (-.004, .5, 1.004)] for d in (-.020, .0044)], TIRE, k * CORNER.u) for u, k in ((-.004, 1), (1.004, -1))]
    for o in [bed] + ends_:
        finish(o, 30)
    return out + [bed] + ends_


def slab(x, y, w, h):
    return [(x, y), (x + w, y), (x + w, y + h), (x, y + h)]


# The letters of the name on the tail have heavy stems and slab serifs, which no font of Blender has. Each is some pieces in a square 1 high: (width, outlines, pen lines with the width at every point).
STEM = [slab(.07, 0, .24, 1), slab(0, 0, .38, .11), slab(0, .89, .38, .11)]
GLYPHS = {
    "R": (.84, STEM + [[(.36, .52), (.57, .52), (.77, 0), (.52, 0)], slab(.50, 0, .34, .11)], [([(.25, .945), (.46, .945), (.60, .87), (.65, .73), (.60, .59), (.46, .51), (.25, .51)], [.11, .11, .17, .22, .17, .11, .11])]),
    "E": (.72, STEM + [slab(.25, .89, .44, .11), [(.60, .68), (.69, .68), (.69, 1), (.54, 1)], slab(.25, .46, .26, .10), slab(.45, .36, .08, .30), slab(.25, 0, .47, .11), [(.57, 0), (.72, 0), (.72, .33), (.63, .33)]], []),
    "N": (.90, [slab(.12, 0, .09, .95), slab(0, 0, .33, .11), slab(.69, .05, .09, .95), slab(.57, .89, .33, .11), [(0, 1), (.32, 1), (.78, .10), (.78, 0), (.66, 0), (.12, .89), (0, .89)]], []),
    "A": (.92, [[(.36, 1), (.45, 1), (.19, .05), (.09, .05)], [(.36, 1), (.58, 1), (.84, .05), (.59, .05)], slab(.22, .28, .42, .09), slab(0, 0, .30, .11), slab(.50, 0, .42, .11)], []),
    "U": (.84, [slab(.07, .28, .24, .72), slab(0, .89, .38, .11), slab(.61, .28, .09, .72), slab(.50, .89, .34, .11)], [([(.19, .30), (.22, .15), (.32, .07), (.45, .05), (.57, .11), (.645, .20), (.655, .30)], [.24, .21, .15, .11, .10, .09, .09])]),
    "L": (.70, STEM + [slab(.25, 0, .45, .11), [(.54, 0), (.70, 0), (.70, .36), (.61, .36)]], []),
    "T": (.80, [slab(.28, 0, .24, 1), slab(.20, 0, .40, .11), slab(0, .89, .80, .11), [(0, .66), (.08, .66), (.17, 1), (0, 1)], [(.72, .66), (.80, .66), (.80, 1), (.63, 1)]], []),
    "5": (.68, [[(.12, .84), (.60, .84), (.63, 1), (.12, 1)], slab(.12, .50, .08, .42)], [([(.14, .54), (.30, .62), (.48, .55), (.55, .34), (.47, .13), (.28, .045), (.08, .12)], [.08, .12, .19, .24, .19, .10, .14])]),
    "G": (.86, [slab(.64, .66, .08, .32), slab(.52, .05, .22, .38), slab(.43, .36, .43, .10)], [([(.67, .76), (.57, .91), (.42, .955), (.24, .84), (.14, .50), (.24, .16), (.42, .05), (.60, .09)], [.07, .10, .10, .20, .25, .20, .10, .11])]),
}


@badges.marked(2)
def lettering(place, text, height, width, material, z1=.0030):
    advance = [GLYPHS[c][0] + .05 if c in GLYPHS else .24 for c in text]
    k, x, out = width / (sum(advance) - .05), -width / 2, []
    for c, a in zip(text, advance):
        _, loops, pens = GLYPHS.get(c, (0, [], []))
        at_ = lambda p: (x + p[0] * k, (p[1] - .5) * height)
        out += [badges.plate(place, [at_(p) for p in loop], material, 0, z1) for loop in loops]
        out += [badges.stroke(place, [at_(p) for p in line], [w_ * (k + height) / 2 for w_ in pen], material, 0, z1) for line, pen in pens]
        x += a * k
    return out


def rear(parts, skin):
    parts += rear_lamp(True)
    left = rear_lamp(False)
    parts += mirrored(left)
    for o in left:
        bpy.data.objects.remove(o)
    parts += hatch(skin)
    lean = -math.atan2(.055, .138)
    c = Vector((0, on(skin, FROM_BACK)(0, .7900, 0).y + .0180, .7900))
    board = number_plate(Vector((0, 0, 0)), True, TRIM, PLATE, (.5000, .1000), label=PLATE_TEXT)
    board = board[:-1] + badges.marked(2)(lambda: [board[-1]])()
    for o in board:
        o.data.transform(Matrix.Translation(c) @ Matrix.Rotation(lean, 4, "X"))
    parts += board
    # The name stands in bright letters on the dark foot of the hatch.
    parts += lettering(badges.spot(skin, FROM_BACK, (-.3975, .6830), True), "RENAULT 5 GTL", .0310, .3250, RIM)


# --- Bumpers ---------------------------------------------------------------------------------

BEAM_F = [(.7570, 1.4400), (.7560, 1.5160), (.7505, 1.6200), (.7430, 1.6800), (.7370, 1.7020), (.7290, 1.7230), (.7180, 1.7400), (.6930, 1.7620), (.6500, 1.7830), (.6000, 1.7960), (.5000, 1.8090), (.4000, 1.8160), (.2500, 1.8230), (0, 1.8270)]
CORE_F = [(.6570, 1.4400), (.6560, 1.5120), (.6510, 1.6050), (.6450, 1.6480), (.6400, 1.6600), (.6330, 1.6710), (.6250, 1.6790), (.6080, 1.6880), (.5750, 1.6960), (.5350, 1.7030), (.4500, 1.7120), (.3620, 1.7180), (.2280, 1.7250), (0, 1.7280)]
BEAM_B = [(.7560, -1.3500), (.7570, -1.4600), (.7530, -1.5250), (.7440, -1.5750), (.7290, -1.6150), (.7080, -1.6480), (.6800, -1.6770), (.6400, -1.7030), (.5900, -1.7220), (.5300, -1.7350), (.4200, -1.7465), (.2500, -1.7560), (0, -1.7620)]
CORE_B = [(.6570, -1.3500), (.6570, -1.4600), (.6530, -1.5120), (.6470, -1.5450), (.6380, -1.5680), (.6250, -1.5835), (.6080, -1.5975), (.5850, -1.6110), (.5550, -1.6240), (.5100, -1.6360), (.4080, -1.6472), (.2440, -1.6562), (0, -1.6620)]


def ribs(z0, d0, z1, d1, n=5):
    """Fine grooves around the foot of a bumper: points of its section between two others."""
    out = []
    for i in range(n):
        for t, e in ((0, 0), (.62, 0), (.68, .0035), (.94, .0035)):
            k = (i + t) / n
            out.append((z0 + (z1 - z0) * k, d0 + (d1 - d0) * k + e))
    return out


# (height, how far inside the plan)
SECTION_F = [(.5715, .0900), (.5715, .0180), (.5695, .0070), (.5645, .0018), (.5560, 0), (.5000, .0002), (.4880, 0), (.4855, .0038), (.4810, .0038), (.4785, 0), (.4500, .0020), (.4180, .0070)] + ribs(.4130, .0085, .3630, .0285) + [(.3590, .0305), (.3300, .0430), (.3020, .0640), (.2840, .0920), (.2790, .1100), (.2790, .1500)]
SECTION_B = [(.6420, .1100), (.6420, .0480), (.6395, .0300), (.6345, .0225), (.6270, .0180), (.6150, .0140), (.5850, .0070), (.5620, .0030), (.5550, .0035), (.5530, .0065), (.5480, .0065), (.5455, .0005), (.5400, 0), (.5000, .0045), (.4760, .0110)] + ribs(.4720, .0125, .4360, .0250, 3) + [(.4320, .0270), (.4100, .0430), (.3930, .0620), (.3850, .0850), (.3850, .1500)]
# How much further in (or out) the upper edge lies than the groove, over the distance from the middle: in front the face leans back a little.
EDGE_F = Curve((0, .009), (.30, .008), (.42, .010), (.52, .013), (.60, .014), (.66, .011), (.71, .003), (.74, 0), (.80, 0))
EDGE_B = Curve((0, -.004), (.30, -.002), (.50, .001), (.65, .001), (.72, -.003), (.745, -.009), (.757, -.015))


END_F = Curve((.29, 1.665), (.330, 1.632), (.345, 1.618), (.361, 1.600), (.416, 1.552), (.482, 1.507), (.562, 1.447), (.590, 1.440))      # where the front bumper ends before the wheel, over the height
END_B = Curve((.385, -1.600), (.392, -1.565), (.405, -1.535), (.422, -1.512), (.478, -1.455), (.532, -1.400), (.589, -1.349), (.642, -1.350))      # and the rear one behind it


def bumper(front, level=None):
    half, core, prof = (BEAM_F, CORE_F, SECTION_F) if front else (BEAM_B, CORE_B, SECTION_B)
    if level:
        keep = ((0, 2, 4, 6, 7, 9, 11, 13) if front else (0, 2, 4, 6, 8, 10, 12)) if level == "far" else ((0, 3, 6, 8, 13) if front else (0, 4, 7, 12))
        pick = ((0, 2, 6, 11, -3, -1) if level == "far" else (0, 2, 11, -1)) if front else ((0, 4, 7, 13, -3, -1) if level == "far" else (0, 4, 13, -1))
        half, core, prof = [half[i] for i in keep], [core[i] for i in keep], [prof[i] for i in pick]
    n = 0 if level else 2

    def shape(p, i, count):
        """The upper edge has a curve of its own, and on the sides the foot is less deep and has no ribs."""
        k = smooth(.5600, .7300, abs(p.x))
        out = []
        for j, (z, d) in enumerate(prof):
            d += (EDGE_F if front else EDGE_B)(abs(p.x)) * (smooth(.490, .565, z) if front else smooth(.520, .605, z)) * (1 if d < .06 else 0)
            if front and not level and .360 < z < .414:
                flat = .0085 + (.4130 - z) * .40
                d = flat + max(d - flat, 0) * (1 - smooth(.500, .600, abs(p.x)))
            if not front and not level and .434 < z < .473:
                flat = .0125 + (.4720 - z) * .347
                d = flat + max(d - flat, 0) * (1 - smooth(.600, .650, abs(p.x)))
            if front and z < .45:
                d *= 1 - .35 * k
            if not front:      # beside the dark panels the upper edge is a little lower
                z -= .0160 * smooth(.700, .755, abs(p.x)) * smooth(.560, .625, z)
            else:
                z += .0100 * smooth(.40, .74, abs(p.x)) + .0220 * k * smooth(.400, .310, z)
            out.append((z, d))
        return out
    o = wrap(plan(half, n), shape, DARK, inner=plan(core, n))
    for v in o.data.vertices:      # the ends lean away from the wheel towards their feet
        if front and v.co.y < 1.70:
            v.co.y = 1.70 - (1.70 - v.co.y) * (1.70 - END_F(v.co.z)) / .26
        elif not front and v.co.y > -1.66:
            v.co.y = -1.66 + (v.co.y + 1.66) * (END_B(v.co.z) + 1.66) / .31
    if not level:
        finish(o, 30)
    return o


def bumpers(parts):
    parts += [bumper(True), bumper(False)]
    *board, text = number_plate(Vector((0, 1.8290, .4310)), False, TRIM, PLATE, (.5200, .1060), label=PLATE_TEXT)
    parts += board + badges.marked(2)(lambda: [text])() + [box((0, 1.8050, .4260), (.4600, .0440, .0860), TRIM, .002, 1)]
    # What closes the view below: engine and front axle, the rear axle, the tank, the silencer and its pipe on the left.
    parts += [box((0, 1.20, .300), (.66, .62, .10), TIRE, .03, 1), box((0, 1.19, .290), (1.10, .10, .07), TIRE, .02, 1), box((0, -1.200, .300), (1.06, .10, .07), TIRE, .02, 1), box((.16, -1.42, .360), (.62, .34, .11), TIRE, .03, 1)]
    parts.append(box((-.4250, -1.3600, .3000), (.1700, .3400, .1180), STEEL, .045, 3))
    pipe = [Vector(q) for q in ((-.4320, -1.4800, .3100), (-.4300, -1.5550, .3100), (-.4230, -1.6150, .3020), (-.4130, -1.6550, .2800), (-.4060, -1.6800, .2470))]
    parts += [badges.marked(1)(tube)(smooth_line(pipe, 2), .0210, STEEL, 14), turned([(.0010, .0205), (.0014, .0180), (.0008, 0)], 14, TIRE, pipe[-1], (pipe[-1] - pipe[-2]).normalized())]


def interior(parts):
    cabin(parts, SEAT_AT, [math.pi * 3 / 2, math.pi / 6, math.pi * 5 / 6], .350, .910, .640, shelf=(-1.280, .890, .36), pleats=5)
    CAR.beside_wheels(parts)
    parts += looking_glass(.170, 1.262, (0, 1.352))


def wheel():
    """The steel wheel of the launch in its silver paint: eight long slots near the rim, a raised middle with four nuts."""
    t, n = .0725, 40
    tire = [(.0600, .176), (t, .205), (t, .234), (.0660, .253), (.0480, .2705), (.0300, RADIUS)]
    parts = [spin([(x, r, TIRE if i else None) for i, (x, r) in enumerate(tire + [(-x, r) for x, r in tire[:0:-1]] + [(.003 - tire[0][0], tire[0][1] - .006)])], 28)]
    rs, xs = (.0560, .1010, .1080, .1230, .1480, .1540), (.0505, .0500, .0420, .0390, .0370, .0360)
    verts, faces, mats = [], [], []
    for i in range(n):
        a, k = math.tau * i / n, i % 5
        end = 1 if k in (1, 4) else 0      # the slots have round ends
        for q, (r, x) in enumerate(zip(rs, xs)):
            r += (.0060 if q == 3 else -.0060 if q == 4 else 0) * end
            verts.append((x, r * math.cos(a), r * math.sin(a)))
    m = len(rs)
    for i in range(n):
        j = (i + 1) % n
        for q in range(m - 1):
            faces.append((i * m + q, i * m + q + 1, j * m + q + 1, j * m + q))
            mats.append(TIRE if q == 3 and i % 5 in (1, 2, 3) else STEEL)
    parts.append(mesh(verts, faces, mats))
    
    # In the middle a raised cross with round ends, and a nut in a dark hole in each of them.
    ring_ = [polar(0, .0690 + .0110 * math.cos(4 * a), a + math.pi / 4) for a in np.linspace(0, math.tau, 32, endpoint=False)]
    verts = [(x, p[1] * k, p[2] * k) for x, k in ((.0495, 1.03), (.0570, .97)) for p in ring_] + [(.0575, 0, 0)]
    parts.append(mesh(verts, [(i, (i + 1) % 32, 32 + (i + 1) % 32, 32 + i) for i in range(32)] + [(32 + i, 32 + (i + 1) % 32, 64) for i in range(32)], [STEEL] * 64))
    for i in range(4):
        a = math.tau * (i + .5) / 4
        at_ = (.0572, .0540 * math.cos(a), .0540 * math.sin(a))
        parts += [turned([(.0004, .0135), (.0008, .0120), (.0008, 0)], 10, TIRE, at_, (1, 0, 0)), turned([(.0010, .0085), (.0050, .0080), (.0055, 0)], 6, STEEL, at_, (1, 0, 0))]
    parts.append(spin([(.0360, .1540, None), (.0420, .1600, STEEL), (.0520, .1660, STEEL), (.0640, .1715, STEEL), (.0660, .1785, STEEL), (-.0560, .1780, TRIM), (-.0560, 0, TRIM)], 28))
    for o in parts:
        finish(o, 34)
    return join("wheel", parts)


# --- From afar -------------------------------------------------------------------------------

def traffic(level):
    far = level == "far"
    stations = [REAR, -1.69, -1.60, -1.45, -1.225, -1.02, -.10, 1.05, 1.40, 1.62, 1.75, FRONT] if far else [REAR, -1.66, -1.52, -1.225, -1.08, 1.05, 1.50, 1.74, FRONT]
    parts, hull = CAR.light(level, stations)
    blacken(hull, lambda c, n, z: (c.y < -1.40 and c.z < .38 and n.z < .5) or (c.y < -1.52 and c.z < .64 and abs(n.x) < .5))
    band = [(y, UPPER(y)) for y in (-1.44, -.46, .99)] + [(.99, .340), (-1.02, .354), (-1.44, .354)]
    right = [decal(hull, SIDE_R, band, DARK, .008), decal(hull, FROM_FRONT, [(.3940, .6320), LAMP_AT[1][:2], (.6480, .7540), (.4030, .7570)], LAMP, .012), decal(hull, FROM_FRONT, box_of(.538, .700, .578, .622), AMBER, .012), decal(hull, CORNER, POST, SATIN, .008)]
    for v0, v1, m in ((.70, 1, TAIL), (.50, .70, AMBER), (0, .50, TAIL)):
        right.append(dimmed(sheet([[on_lamp(u, v, .014) for v in (v0, v1)] for u in ((0, .25, .6, 1) if far else (0, .35, 1))], m, CORNER.d), .55))
    right.append(decal(hull, CORNER, [(-.065, .590), (.134, .590), (.1321, .711), (-.0292, .711)], DARK, .013))
    parts += both(right)
    parts += [decal(hull, FROM_FRONT, box_of(-.394, .394, .628, .712), TRIM, .010), decal(hull, FROM_FRONT, box_of(-.536, .536, .565, .628), TRIM, .010), decal(hull, FROM_BACK, [(-.603, FOOT), (.603, FOOT), (.614, .590), (-.614, .590)], DARK, .008)]
    if far:
        parts.append(box((-.848, .515, .958), (.170, .070, .095), TRIM))
    return [o for o in parts if o] + [bumper(True, level), bumper(False, level), box((0, 1.830, .431), (.52, .012, .106), TRIM), box((0, -1.668, .790), (.50, .012, .100), TRIM, rot=(-.38, 0, 0))]


def build():
    parts, panes = [], []
    skin = shell(parts, panes)
    parts += both(sides(skin)) + mirror(skin) + filler(skin) + lid(skin, skin)
    face(parts, skin, panes)
    rear(parts, skin)
    bumpers(parts)
    interior(parts)
    inside = sum(p.area for o in parts for p in o.data.polygons if o.data.materials[p.material_index].name == mat(CABIN).name)
    print("CABIN", round(inside, 2))
    return done(parts, panes, wheel())


def bright(p):
    """The bumpers' ends leave no dark blots on the flanks, and the hollow behind the door is painted."""
    if abs(p.x) > .60 and p.z > .55 and (p.y > 1.42 or p.y < -1.34):
        return .70
    if abs(p.x) > .62 and p.z > .66:
        return .45
    if p.y < -1.55 and p.z > .69:
        return .55
    return 0


if __name__ == "__main__":
    run(Spec("supercinq", AXLE, RADIUS, .145, TRACK, .190, lambda p: True, lift=.014, far_only=traffic, disc=STEEL, far_glass=False, bright=bright), build)
