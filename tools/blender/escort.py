"""Ford Escort 1.3 GL of 1982, the third series: the five-door car. Run as in carkit.py.

Measured in twelve photos of nine cars at once, with the wheels as a scale. What makes the shape: a hatch that ends in a short deck above the lamps, broad flattened arches, a crease along the shoulder below
the windows, a bonnet with a raised middle, and lamps in three steps between dark ridges. The GL has bright strips all around the side windows and a band on its bumpers.
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import badges
from audi80 import Way, laid
from classic_wheels import mesh, polar, spin
from family import *
from talbot1308 import hair, reflector, swab

AXLE, TRACK, RADIUS = 1.1965, (.695, .715), .285
REAR = -2.005
SEAT_AT = (.340, -.170, .445)
PLATE_TEXT = "482 EGK 75"

# Along the middle, by station: the short deck, the hatch, the roof and the screen.
CENTRE = Curve((REAR, .898), (-1.960, .9015), (-1.900, .9060), (-1.845, .9105), (-1.822, .9130), (-1.800, .9225), (-1.760, .9455), (-1.600, 1.0400), (-1.400, 1.1560), (-1.220, 1.2590), (-1.151, 1.2980), (-1.120, 1.3140), (-1.080, 1.3290), (-1.0, 1.3450), (-.90, 1.3540),
               (-.80, 1.3595), (-.65, 1.3635), (-.50, 1.3650), (-.35, 1.3640), (-.20, 1.3600), (-.05, 1.3510), (.05, 1.3385), (.15, 1.3200))
HOOD = [(.62, .952), (.72, .940), (.80, .930), (.90, .917), (.98, .906), (1.08, .8915), (1.20, .8730), (1.325, .8530), (1.42, .8350), (1.49, .8210), (1.58, .8020), (1.65, .7850), (1.72, .7655), (1.77, .7480), (1.80, .7335), (1.815, .7220), (1.8254, .7080)]
CROWN = Curve((REAR, .030), (-1.80, .032), (-1.72, .060), (-1.65, .095), (-1.40, .135), (-1.15, .138), (-.90, .108), (-.60, .095), (.40, .090))      # how much lower the top is towards the sides, times x squared
DROP = Curve((.70, .034), (.95, .031), (1.20, .0245), (1.47, .0230), (1.72, .0200), (1.862, .0160))      # how much lower the bonnet is at its joints
CREASE_X = Curve((.70, .543), (.80, .534), (1.0, .511), (1.2, .489), (1.4, .467), (1.6, .450))      # the edge of its raised middle
JOINT_X = .638

WIDTH = Curve((-1.945, .674), (-1.935, .714), (-1.912, .744), (-1.88, .762), (-1.85, .771), (-1.80, .780), (-1.70, .7865), (-1.50, .7990), (-1.30, .8080), (-1.0, .8180), (-.60, .8230), (0, .8220), (.67, .8080), (.84, .8060), (1.0, .8030), (1.2, .7980), (1.4, .7900),
              (1.55, .7800), (1.60, .7760), (1.66, .7630), (1.705, .7460), (1.74, .7210), (1.768, .6860), (1.785, .6460), (1.795, .6060))
INWARD = Curve((.250, .110), (.292, .077), (.340, .052), (.398, .030), (.410, .036), (.500, .001), (.515, 0), (.524, .004), (.540, .010), (.650, .0085), (.727, .0115), (.750, .0140), (.785, .0220), (.840, .0480), (.888, .0800), (.904, .0896), (1.0, .128), (1.278, .2392), (1.42, .2960))
CREASE = Curve((REAR, .783), (0, .785), (.40, .775), (.67, .764), (1.0, .757), (1.4, .745), (1.65, .737), (1.75, .720), (1.79, .690))      # the edge along the shoulder
BOTTOM = Curve((-2.0, .385), (-1.85, .360), (-1.55, .325), (-1.45, .300), (-1.0, .262), (.90, .262), (1.45, .262), (1.60, .250), (1.80, .247))
LEAN_S = Curve((.24, .110), (.28, .075), (.33, .060), (.40, .050), (.50, .025), (.535, .002), (.56, .002), (.609, .014), (.684, .033), (.708, .0366), (.80, .0366))      # how far the face leans back over the height
BOW_F = Curve((0, 0), (.2, .006), (.4, .021), (.55, .043), (.60, .053), (.64, .062), (.68, .075), (.74, .095), (.80, .110))      # and how far it bends back towards the corners
BOW_B = Curve((0, 0), (.2, .005), (.4, .022), (.55, .041), (.66, .060), (.70, .072), (.73, .083), (.76, .092), (.82, .100))
LEAN_B = Curve((.36, .030), (.40, .012), (.44, 0), (.7375, 0), (.805, .015), (.885, .033), (.920, .040))      # the hatch above the lamps
STEP = Curve((0, .050), (.35, .044), (.55, .037), (.655, .027), (.73, .015), (.76, .008), (.80, .006))      # below its edge the panel between the lamps lies deeper

SCREEN = Windscreen((.506, .130, 1.296, .035, .018), (.652, .655, .905, .135, .025), (.635, .751, .097), ((.726, .905), (.562, 1.310)), .024, (.045, .040), tight=.014, curl=.8, reach=1.04)


def pulled(s):
    """How much of the lean of the face a station has."""
    return smooth(1.55, FRONT, s)


def station_of(y, z):
    """The station that lies at y at the height z."""
    a, b = y, y + .10
    for _ in range(40):
        m = (a + b) / 2
        a, b = (m, b) if m - pulled(m) * LEAN_S(z) < y else (a, m)
    return a


FRONT = 1.8254 + LEAN_S(.708)
LID = Curve(*[(station_of(y, z), z) for y, z in HOOD])


def nosing(s):
    return smooth(1.25, FRONT, s)


def aft(s):
    return smooth(-1.12, -1.78, s)


def leaning(s):
    return smooth(-1.84, REAR, s)


def true(s):
    """Where the flank of a station lies: both ends bend back towards their corners."""
    if -1.12 <= s <= 1.25:
        return s
    a, b = (s - .20, s) if s > 0 else (s, s + .20)
    for _ in range(40):
        y = (a + b) / 2
        x = WIDTH(y) - .01
        if y + nosing(s) * BOW_F(x) + pulled(s) * .014 - aft(s) * BOW_B(x) < s:
            a = y
        else:
            b = y
    return a


TRUE = {}


def at_true(s):
    if s not in TRUE:
        TRUE[s] = true(s)
    return TRUE[s]


def upper(s):
    """The same just below the windows, where the stations beside the windscreen are bent."""
    return s - SCREEN.swept(.66, s)


def w(inward, ends=0.0):
    """ends: how much further in the flank runs behind the bumpers."""
    def x(s):
        y, a = at_true(s), inward(s) if callable(inward) else inward
        # The panel below the front bumper stands nearly upright.
        a *= 1 - (.72 * smooth(1.500, 1.560, y) if ends > .027 else 0)
        return WIDTH(y) - a - ends * (smooth(-1.520, -1.560, y) + .35 * smooth(1.515, 1.550, y))
    return x


def low(s):
    return BOTTOM(at_true(s))


def on_wing(s):
    return smooth(.62, .86, upper(s))


def lid_at(s):
    return LID(s) - DROP(s)


def crest(s):
    """(x, z) of the edge below the windows, which runs on as the edge of the wing beside the bonnet's joint. On the deck behind the hatch it falls with that."""
    y, k = upper(s), on_wing(s)
    z = min(.888, CENTRE(s) - CROWN(s) * .47 - .012 if s < -1.2 else 9)
    a = Vector((WIDTH(at_true(s)) - INWARD(z), z))
    return a if not k else a.lerp(Vector((min(JOINT_X + .017, WIDTH(at_true(s)) - .032), lid_at(max(y, .66)) - .0040)), k)


def crease(s):
    return min(CREASE(at_true(s)), crest(s).y - .010)


def level_at(z, ends=0.0, n=1, fine=False, below=.036):
    """A line at one height along the car, unless the bottom rises above it or the shoulder falls below it."""
    height = lambda s: min(max(z, low(s) + .014 + (z - .262) * .20), crease(s) - below)
    return Line(height, w(lambda s: INWARD(height(s)), ends), n, fine=fine)


def share(t, d, fine=False):
    """A point between the crease and the edge below the windows: at the share t of the way up. On the wing the panel is a round roll, and it lies d of the way in; on the doors it is nearly flat."""
    def x(s):
        a, b, k = w(INWARD(.785))(s), crest(s).x, on_wing(s)
        return a + (b - a) * (t ** 1.12 * (1 - k) + d * k)
    return Line(lambda s: crease(s) + (crest(s).y - crease(s)) * t, x, 1, fine=fine)


def up(z, n=2, fine=False):
    """The sides of the cabin lean in from there."""
    def x(s):
        k, c = on_wing(s), crest(s)
        return (WIDTH(at_true(s)) - INWARD(z)) * (1 - k) + (c.x - .25 * (z - c.y)) * k
    return Line(lambda s: z, x, n, fine=fine)


LINES = [Line(low, w(lambda s: INWARD(max(.272, low(s) - .03)), .060), 1), Line(lambda s: low(s) + .010, w(lambda s: INWARD(max(.272, low(s) - .03)) - .010, .056), 1, fine=True), level_at(.340, .050), level_at(.398, .045, 1), level_at(.412, .045, 1, True),
         level_at(.450, .040, 1, True), level_at(.500, .034, 1, True), level_at(.515, .030, 1), level_at(.526, .026, 1, True), level_at(.540, .020, 2), level_at(.600, 0, 1, True, .060), level_at(.650, 0, 1, False, .046), level_at(.690, 0, 1, True, .034), level_at(.727, 0, 1, True, .022), level_at(.7375, 0, 1, False, .011),
         Line(crease, w(lambda s: INWARD(.785)), 1, True), share(.20, .11, True), share(.42, .25), share(.656, .444, True), share(.84, .66),
         Line(lambda s: crest(s).y, lambda s: crest(s).x, 1, True), up(.920, 1), up(1.00, 2, True), up(1.10), up(1.20, 1, True), up(1.278, 1), up(1.32, 1, True), up(1.42, 1)]


def top(x, s):
    a = abs(x)
    if s > .56:      # the bonnet has a raised middle with an edge on both sides that dies out ahead of the wheels
        c, jz, edge = LID(s), lid_at(s), CREASE_X(s) / JOINT_X
        if a >= JOINT_X:
            return jz - .0040 * min((a - JOINT_X) / .017, 1.6) ** 1.5
        t = a / JOINT_X
        folded = .20 * (t / edge) ** 2 if t < edge else .20 + .80 * ((t - edge) / (1 - edge)) ** .92
        even = .45 * t * t + .55 * t ** 6
        k = smooth(1.40, 1.62, s)
        return c - (c - jz) * (folded * (1 - k) + even * k)
    a = min(a, .74)
    return CENTRE(s) - CROWN(s) * a * a


CORNER_W = Curve((REAR, .010), (-1.990, .014), (-1.950, .030), (-1.80, .040), (-1.60, .046), (-1.20, .050), (-1.0, .056), (.45, .056), (.62, .040), (.86, .012), (1.862, .010))
CORNER_H = Curve((REAR, .008), (-1.990, .010), (-1.950, .018), (-1.80, .022), (-1.60, .034), (-1.20, .038), (-1.0, .036), (.45, .036), (.62, .028), (.86, .009), (1.862, .008))


def corner(s):
    return CORNER_W(s), CORNER_H(s)


def sunk(x, z):
    """How far the tail lies ahead of the edge of the hatch."""
    return LEAN_B(z) + STEP(abs(x)) * smooth(.7372, .7272, z) * (1 - .55 * smooth(.50, .42, z))


def warp(x, y, z):
    return x, y - nosing(y) * BOW_F(abs(x)) - pulled(y) * LEAN_S(z) + aft(y) * BOW_B(abs(x)) + leaning(y) * sunk(x, z), z


def across(s):
    """Columns from the corner to the middle. One pair follows the edge on the bonnet."""
    if s < .56:
        return [0, .035, .08, .14, .21, .30, .40, .52, .64, .76, .88, 1]
    half = crest(s).x - CORNER_W(s)
    e = 1 - CREASE_X(s) / half
    return [0, .030, .070, max(.12, e * .62), e - .010, e, e + .010, e + .12, e + .27, e + .45, .5 + (e + .45) / 2, 1]


STATIONS = [REAR, -2.0025, -1.9990, -1.9935, -1.9860, -1.9750, -1.9600, -1.9420, -1.9200, -1.8950, -1.8680, -1.8450, -1.8280, -1.8130, -1.8000, -1.7830, *np.linspace(-1.755, -1.245, 15), *np.linspace(-1.215, -1.080, 7), -1.04, -.99, *np.linspace(-.920, .020, 9), .090,
            *np.linspace(.90, 1.42, 11), *np.linspace(1.465, 1.68, 7), 1.712, 1.742, 1.768, 1.790, 1.808, 1.822, 1.833, 1.841, 1.847, 1.8515, 1.8545, 1.8570, 1.8590, 1.8606, FRONT]
COACH = Coach(STATIONS, LINES, top, corner, across, warp, .008, .005, bevel=lambda s: .55 * smooth(-1.0, -1.3, s) * (1 - smooth(-1.75, -1.95, s)), screen=SCREEN)
COACH.valley = "flat"
COACH.cols = {None: ([.14, .28, .42, .55, .67, .78, .87, .94, 1], [.16, .32, .48, .62, .74, .84, .92, .97, 1]), "far": 0, "tiny": 0}

ARCH_F = smooth_line([(1.5115, .235), (1.5115, .300), (1.5115, .3815), (1.500, .443), (1.473, .512), (1.4346, .566), (1.381, .6046), (1.319, .6277), (1.242, .637), (1.204, .637), (1.127, .629), (1.050, .6008), (.981, .5585), (.919, .5046), (.873, .4508), (.842, .4046),
                      (.815, .3508), (.790, .290), (.774, .235)], 2)
ARCH_B = smooth_line([(-.852, .235), (-.853, .300), (-.856, .397), (-.869, .4508), (-.892, .497), (-.931, .547), (-.992, .597), (-1.0615, .6277), (-1.138, .643), (-1.185, .6446), (-1.254, .637), (-1.331, .612), (-1.392, .574), (-1.446, .520), (-1.485, .474), (-1.510, .428),
                      (-1.527, .397), (-1.545, .330), (-1.560, .235)], 2)
DOOR_F = [(.5821, .8870, .012), (.5292, .9505), (.4456, 1.0158), (.3011, 1.1205), (.1387, 1.2268), (.0874, 1.2601, .04), (.0233, 1.2743), (-.3182, 1.2768, .014), (-.2985, 1.1000), (-.2626, .8955, .014), (.200, .8900)]
DOOR_B = [(-.4221, 1.2760, .014), (-.3942, .8985, .014), (-.800, .9010), (-1.1551, .9030, .014), (-1.0100, 1.1000), (-.8630, 1.2768, .014)]
QUARTER = [(-1.2368, .9040, .012), (-1.5250, .9050, .030), (-1.3850, 1.0100), (-1.1600, 1.1700), (-1.0000, 1.2756, .016), (-.9714, 1.2700, .008), (-1.1000, 1.1000)]
BACKLIGHT = mirror_x([(0, 1.2970, .5), (.250, 1.2950, .3), (.4550, 1.2880, .038), (.5100, 1.1700, .5), (.5500, 1.0600, .5), (.5920, .9170, .040), (.300, .9165, .3), (0, .9170, .5)])


def wider(path, d=.013):
    """The arch cut into the skin is a little larger than the opening: whatever the simplified versions make of its edge stays behind the lip."""
    a, b = min(p[0] for p in path), max(p[0] for p in path)
    c, r, top_ = (a + b) / 2, (b - a) / 2, max(p[1] for p in path)
    return [Vector((c + (p[0] - c) * (r + d) / r, p[1] + d * smooth(.25, top_, p[1]))) for p in path]


CAR = Family(COACH, (wider(ARCH_F), wider(ARCH_B)), [DOOR_F, DOOR_B, QUARTER], SCREEN.outline(), BACKLIGHT, (-1.700, .650, .345, (-.780, .600)), .46, None, (.012, .024, .022), (None, None), .010, .05, lips=(None, None), rubber=(TIRE, TIRE), under=-.95, bowed=True, screen_behind=lambda x: SCREEN.y(1, x) + .005)

JOINTS = [[(.6416, .8784), (.6477, .8261), (.6500, .7740), (.6577, .7585), (.6670, .7046), (.6730, .6354), (.6730, .5740), (.6690, .5120), (.6577, .4510), (.6385, .3890), (.6100, .3000), (.5960, .2700)],
          [(-.3695, 1.3000), (-.3520, 1.1500), (-.3350, .9700), (-.3226, .8895), (-.3182, .8485), (-.3110, .8038), (-.3070, .7508), (-.3030, .6890), (-.3000, .6046), (-.2985, .5200), (-.3040, .4508), (-.3140, .3970), (-.3385, .3280), (-.3600, .2700)],
          [(-.8877, 1.3000), (-.9500, 1.2180), (-1.0800, 1.0480), (-1.1981, .8934), (-1.2000, .8485), (-1.1932, .7965), (-1.1770, .7430), (-1.1420, .6777), (-1.1350, .6660)],
          [(-.8480, .3900), (-.8420, .3300), (-.8400, .2700)]]


def nose(u, v, d):
    """A point on the face, d ahead of it."""
    return Vector((u, FRONT - BOW_F(abs(u)) - LEAN_S(v) + d, v))


MOUTH = mirror_x([(0, .7000, .5), (.4000, .6935, .3), (.6320, .6875, .003), (.6340, .5340, .003), (.3760, .5380, .3), (0, .5430, .5)])


# --- The pressing ----------------------------------------------------------------------------

CUPS = [((-.2090, -.0650), (.7470, .8120)), ((-1.0680, -.9290), (.7550, .8180))]      # behind the door handles


def cup(ys, zs, r=.012):
    return rounded([(ys[0], zs[0]), (ys[1], zs[0]), (ys[1], zs[1]), (ys[0], zs[1])], r, 3)


def shell(parts, panes):
    def more(skin):
        return [pocket(skin, FROM_FRONT, rounded(MOUTH, .01), .075, TIRE, .05, lift=.03)] + both([pocket(skin, SIDE_R, cup(*c), .020, PAINT, .04, draft=.006, lift=.003) for c in CUPS])
    # The underside of the hatch's edge, above the lamps.
    dark = [(TIRE, lambda c, n, z: c.y < -1.86 and .7265 < c.z < .7380 and n.z < -.35)]
    skin = CAR.shell(parts, panes, more, dark)
    parts += both([flare(skin, resample([Vector(p) for p in a if p[1] > foot], .040, False), k) for a, foot, k in ((ARCH_F, .275, 1), (ARCH_B, .275, -1))])
    return skin


def flare(skin, path, k_):
    """The arch is pressed out as a broad flat band, which stands out by 1.6 cm at the opening and ends in an edge at the top; its feet are narrow."""
    rows, high_ = [], .60
    for i, p in enumerate(path):
        t = path[min(i + 1, len(path) - 1)] - path[max(i - 1, 0)]
        out = Vector((t.y, -t.x)).normalized()
        out = -out if out.dot(p - Vector((k_ * AXLE - .015, .30))) < 0 else out
        k = smooth(.30, high_, p[1])
        broad = .34 + .66 * k
        row = []
        for u, h in ((0, -.040), (0, .0125), (.0020, .0155), (.0065, .0168), (.020, .0162), (.024, .0150), (.055, .0085), (.086, .0014), (.091, -.0010)):
            hit = SIDE_R.shoot(skin, p + out * max(u * (broad if u > .02 else 1), .015))
            if hit:
                back = min(u * (broad if u > .02 else 1) - .015, 0)
                row.append(hit[0] + Vector((h * (.35 + .65 * k) if h > .002 else h, out.x * back, out.y * back)))
        if len(row) == 9:
            rows.append(row)
    o = sheet(rows, PAINT, SIDE_R.d)
    finish(o, 40)
    return o


# --- Sides -----------------------------------------------------------------------------------

def sides(skin):
    joint = badges.marked(1)(laid)
    out = [joint(skin, SIDE_R, smooth_line([Vector(p) for p in line], 3), .0055, TIRE, .0026) for line in JOINTS]
    # The pillar between the doors is satin black up to the gutter, the bar before the fixed pane in the rear door as well.
    out.append(patch("pillar", skin, SIDE_R, [(-.2700, .9010), (-.3060, 1.1000), (-.3260, 1.2890), (-.4150, 1.2890), (-.4060, 1.1000), (-.3870, .9010)], SATIN, .0014, .05))
    p = on(skin, SIDE_R)
    bar = sheet([[p(y + dy, z, d) for dy, d in ((-.0110, -.010), (-.0100, .0010), (.0100, .0010), (.0110, -.010))] for y, z in ((-.8830, .9000), (-.8890, 1.0800), (-.8960, 1.2760))], TIRE, SIDE_R.d)
    finish(bar, 30)
    out.append(bar)
    out += trim(skin) + gutter(skin)
    for (y0, y1), (z0, z1) in CUPS:
        # A black pull bar across the upper half of the cup.
        ym, zm = (y0 + y1) / 2, z1 - .024
        at_ = (p(y0 - .008, zm, 0) + p(y1 + .008, zm, 0)) / 2
        out.append(box(at_ + Vector((-.0010, 0, 0)), (.0200, y1 - y0 - .010, .0350), TRIM, .0050, 2, rot=(0, .24, 0)))
    at_, nor, _ = SIDE_R.shoot(skin, (-.2300, .7560))
    out += [turned([(-.002, .0125), (.0030, .0120), (.0042, .0095), (.0040, .0055)], 14, TIRE, at_, nor), turned([(.0040, .0060), (.0050, .0045), (.0046, 0)], 10, RIM, at_, nor)]
    # The black strip on the ridge along the doors has a bright upper edge.
    for a, b in ((.8300, .6790), (.6660, -.2920), (-.3050, -.8330)):
        out.append(strip(skin, SIDE_R, [(a, .5095), (b, .5095)], .0250, .0085, TRIM, .10))
        q = [p(y, .5190, .0092) for y in np.linspace(a - .003, b + .003, max(2, round((a - b) / .16)))]
        out.append(tube(q, .0026, RIM, 5))
    return [o for o in out if o]


def trim(skin):
    """The bright strips of the GL around the side windows: along their foot, up both pillars and below the gutter."""
    foot = [(.6120, .8890), (.5200, .8830), (.3000, .8820), (0, .8835), (-.3220, .8865), (-.8000, .8890), (-1.2000, .8895), (-1.5500, .8890), (-1.6000, .8895)]
    front = COACH.post(.0150, .02, .93, 13)
    front = [Vector((q[0] - .0100, q[1] - .0080)) for q in front]
    head = [Vector((y, z)) for y, z in ((.0600, 1.2910), (.0100, 1.2940), (-.1500, 1.2960), (-.3700, 1.2965), (-.6500, 1.2955), (-.8800, 1.2940), (-.9900, 1.2915))]
    back = [Vector((y, z)) for y, z in ((-1.0350, 1.2690), (-1.1900, 1.1680), (-1.4150, 1.0080), (-1.5750, .9010))]
    k = sum(1 for q in front if q.x > .1100)
    out = [laid(skin, SIDE_R, smooth_line([Vector(q) for q in foot], 3), .0170, RIM, .0022, crown=.0030), laid(skin, SIDE_R, smooth_line(front[:k] + head, 3), .0170, RIM, .0022, crown=.0030), laid(skin, SIDE_R, smooth_line(back, 2), .0180, RIM, .0022, crown=.0030)]
    # Two strips on the pillar behind the rear door, on both sides of its joint.
    for a, b in ((-.0150, .0125), (.0165, .0125)):
        out.append(laid(skin, SIDE_R, [Vector((y - a, z)) for y, z in ((-.9080, 1.2860), (-.9500, 1.2300), (-1.0800, 1.0600), (-1.2030, .8980))], b, RIM, .0022, crown=.0026))
    return out


def gutter(skin):
    """The black drip rail: up the pillar beside the screen and along the edge of the roof to the hatch."""
    pillar = COACH.post(.0040, .02, .96, 13)
    roof = [(y, z) for y, z in ((.0400, 1.3060), (-.0800, 1.3110), (-.3500, 1.3140), (-.6500, 1.3125), (-.8800, 1.3090), (-1.0100, 1.3010), (-1.0550, 1.2960))]
    line = smooth_line([Vector(p) for p in pillar] + [Vector((y, min(z, COACH.rim(y) - .008))) for y, z in roof], 2)
    return [strip(skin, SIDE_R, line, .0100, .0065, TIRE, .035)]


def solid_of(rows, material, angle=40):
    """A closed body from rings of points."""
    n = len(rows[0])
    vs = [tuple(v) for row in rows for v in row]
    fs = [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(len(rows) - 1) for j in range(n)] + [tuple(range(n)), tuple((len(rows) - 1) * n + j for j in range(n))]
    o = solid(mesh(vs, fs, [material] * len(fs)))
    finish(o, angle)
    return o


def mirror(skin):
    """A black mirror on the driver's door. Its neck goes into a triangle in the front corner of the window."""
    rows = []
    for x, y, z, d, h, r in ((.7250, .5060, .9240, .0420, .0460, .3), (.7700, .5000, .9330, .0400, .0480, .3), (.7880, .4880, .9450, .0520, .0820, .6), (.8080, .4755, .9500, .0660, .1000, 1), (.8700, .4680, .9540, .0720, .1100, 1), (.9280, .4551, .9550, .0660, .1080, 1), (.9500, .4424, .9550, .0480, .0860, .8)):
        ring_ = rounded([(-d / 2, -h / 2), (d / 2, -h / 2 + .010), (d / 2, h / 2 - .010), (-d / 2, h / 2)], .018 * r, 2)
        rows.append([Vector((-x, y + p.x, z + p.y)) for p in ring_])
    foot = patch("foot", skin, SIDE_L, [(.5900, .8890), (.4300, .8890), (.4120, .9000), (.3900, 1.0400), (.4150, 1.0360)], TIRE, .0070)
    return [o for o in (solid_of(rows, TRIM), box((-.8740, .4310, .9540), (.1380, .0040, .0840), REFLECTOR, .001, 1, rot=(0, 0, .168)), foot) if o]


def filler(skin):
    """The round black cap of the filler, on the right only."""
    at_, nor, _ = SIDE_R.shoot(skin, (-1.5720, .6600))
    return [turned([(-.004, .0480), (.0040, .0475), (.0080, .0440), (.0085, .0360)], 24, TRIM, at_, nor), turned([(.0085, .0360), (.0060, .0330), (.0060, .0160), (.0120, .0140), (.0125, 0)], 20, TRIM, at_, nor)]


# --- Bonnet, roof and hatch ------------------------------------------------------------------

def seen(x, s):
    """Where a point of the bonnet at a station lies, seen from above."""
    return x, warp(x, s - SCREEN.swept(x, s), top(x, s - SCREEN.swept(x, s)))[1]


def lid(skin, screen):
    """The bonnet with its joints, the slots below the screen, the nozzles, the wipers and the aerial."""
    joint = badges.marked(1)(laid)
    side = [seen(JOINT_X, s) for s in (.870, .96, 1.06, 1.16, 1.26, 1.36, 1.46, 1.55, 1.63, 1.70, 1.755, 1.795, 1.825, 1.842, 1.852, 1.857)]
    out = both([joint(skin, FROM_TOP, smooth_line([Vector(p) for p in side], 3), .0056, TIRE, .0028, step=.012, tol=.0002)])
    out.append(joint(skin, FROM_TOP, [Vector(SCREEN.between(1, x)) for x in np.linspace(-.6380, .6380, 29)], .0055, TIRE, .0028, step=.012, tol=.0002))
    # From the bonnet's corner a joint leads back to the foot of the pillar.
    out += both([joint(skin, FROM_TOP, [Vector((.6380, .7500)), Vector((.6500, .7200)), Vector((.6640, .6850))], .0050, TIRE, .0026, step=.012, tol=.0002)])
    for x in (-.2400, .2400):
        at_, nor, _ = FROM_TOP.shoot(skin, (x, .8060))
        out.append(box(at_ + nor * .004, (.0180, .0150, .0110), TIRE, .003, 1))
    # Two groups of slanting slots in the bonnet.
    for k in range(16):
        for s in SIDES:
            x = s * (.0280 + .0150 * k)
            y = .9440 - .10 * x * x
            out.append(badges.marked(6)(laid)(skin, FROM_TOP, [Vector((x + s * .0040, y + .0440)), Vector((x - s * .0040, y - .0440))], .0062, TIRE, .0016, step=.03))
    for how in (((-.5500, .7950), -.1300, (.0600, .9900), (-.4300, .9620)), ((.0300, .8330), .3500, (.5700, .9850), (.1200, .9900))):
        out += swab(skin, screen, *how)
    at_, nor, _ = FROM_TOP.shoot(skin, (-.5900, .9300))
    out += [turned([(-.004, .0140), (.006, .0130), (.012, .0080), (.014, 0)], 12, TIRE, at_, nor), tube([at_ + Vector((0, 0, .010)), at_ + Vector((-.0100, -.3000, .6000))], .0018, RIM, 5)]
    return [o for o in out if o]


HATCH = [(.6870, .7360), (.6830, .7700), (.6760, .8300), (.6690, .8720), (.6660, .8800), (.6560, .8880), (.6470, .9000), (.6020, 1.0000), (.5520, 1.1200), (.4990, 1.2400), (.4920, 1.2900)]      # its joint, seen from behind


def back(u, v, d=0.0):
    """A point on the hatch below the window, or on the panel between the lamps, d behind it."""
    return Vector((u, REAR + BOW_B(abs(u)) + sunk(u, v) - d, v))


def hatch(skin):
    joint = badges.marked(1)(laid)
    low_ = both([joint(skin, FROM_BACK, smooth_line([Vector(p) for p in HATCH[:4]], 3), .0058, TIRE, .0028, step=.012, tol=.0002)])
    deck = both([joint(skin, FROM_TOP, smooth_line([Vector(p) for p in ((.6690, -1.9450), (.6680, -1.9300), (.6600, -1.8200), (.6520, -1.7200), (.6440, -1.6840), (.6250, -1.6000), (.5960, -1.4900), (.5520, -1.3150), (.5010, -1.1150), (.4900, -1.0750))], 4), .0060, TIRE, .0028, step=.012, tol=.0002)])
    out = low_ + deck
    out.append(joint(skin, FROM_TOP, smooth_line(mirror_x([(.4900, -1.0750), (.4750, -1.0660), (.3000, -1.0800), (0, -1.0900)]), 3), .0060, TIRE, .0028, step=.012, tol=.0002))
    p = on(skin, FROM_BACK)
    # A thin bright line in the rubber of the rear window.
    ring_ = [Vector(q) for q in badges.grown([Vector(q) for q in rounded(BACKLIGHT, .05)], -.0100)]
    out.append(laid(skin, FROM_BACK, ring_, .0055, RIM, .0052, closed=True))
    # The wiper: its pivot stands in the deck beside the middle, the blade rests along the lower edge of the glass.
    at_, nor, _ = FROM_TOP.shoot(skin, (.0150, -1.8450))
    out += [turned([(-.004, .0170), (.0140, .0160), (.0190, .0120), (.0210, 0)], 12, TIRE, at_, nor), tube([at_ + nor * .017, p(.1500, .9330, .026), p(.2700, .9560, .022), p(.3500, .9640, .018)], .0055, TIRE, 6),
            tube([p(x, z, .012) for x, z in ((.1600, .9480), (.2500, .9520), (.3500, .9560), (.4400, .9570), (.5200, .9560))], .0046, TIRE, 5)]
    at_, nor, _ = FROM_TOP.shoot(skin, (.2100, -1.8600))
    out.append(turned([(-.002, .0080), (.0060, .0070), (.0090, 0)], 8, TIRE, at_, nor))
    # The button of the lock.
    at_, nor, _ = FROM_BACK.shoot(skin, (0, .8050))
    out += [turned([(-.002, .0190), (.0060, .0180), (.0080, .0140), (.0070, .0110)], 18, TIRE, at_, nor), turned([(.0070, .0110), (.0120, .0100), (.0120, 0)], 14, TRIM, at_, nor), turned([(.0122, .0050), (.0128, .0040), (.0126, 0)], 10, RIM, at_, nor)]
    # ESCORT in outlined letters, 1.3 GL in full ones.
    place = badges.spot(skin, FROM_BACK, (-.5560, .7880), True)
    out += badges.shadowed(place, "ESCORT", .0240, .1660, RIM, bold=.010)
    place = badges.spot(skin, FROM_BACK, (-.3960, .7890), True)
    out += badges.shadowed(place, "1.3 GL", .0290, .1220, RIM, bold=.012)
    out += badges.ford(badges.spot(skin, FROM_BACK, (.5650, .8060), True), .0950)
    return [o for o in out if o]


# --- Nose ------------------------------------------------------------------------------------

LAMP_AT = [(.3820, .5440), (.6260, .5390), (.6225, .6820), (.4070, .6850)]
BULB = Vector((.5150, .6110))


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


AROUND = Way([(.5500, FRONT - BOW_F(.55) - .014), (.6000, FRONT - BOW_F(.60) - .014), (.6460, 1.7850), (.6860, 1.7680), (.7120, 1.7480), (.7330, 1.7220), (.7460, 1.7000), (.7560, 1.6760)], 1, lambda z: LEAN_S(z) - .014)


def headlamp():
    """The large lamp: a pale fluted edge on both sides, a deep bowl, and the fine lines of the pressed glass."""
    frame = rounded(LAMP_AT, .010, 3)
    mid, edge = [Vector(p) for p in badges.grown(frame, -.0040)], [Vector(p) for p in badges.grown(frame, -.0125)]
    rows = [[nose(*a, -.030), nose(*a, .0010), nose(*b, .0014)] for a, b in zip(frame + frame[:1], mid + mid[:1])]
    seal = sheet(rows, TIRE, (0, -1, 0))
    rows = [[nose(*a, .0012), nose(*a.lerp(b, .3), .0034), nose(*b, .0010)] for a, b in zip(mid + mid[:1], edge + edge[:1])]
    border = badges.marked(1)(sheet)(rows, PRESSED, (0, -1, 0))
    for o in (seal, border):
        finish(o, 30)
    out = [seal, border] + reflector(nose, edge, BULB, (.125, .084))
    a, b, c, d = [Vector(p) for p in LAMP_AT]
    glass = lambda u, z, e: nose(u, z, e + .0030)
    for t in np.linspace(.08, .92, 26):
        low_, high_ = a.lerp(b, t), d.lerp(c, t)
        out.append(hair(glass, [low_.lerp(high_, v) for v in (.30, .60, .92)], .0014))
    out.append(hair(glass, [a.lerp(d, .30).lerp(b.lerp(c, .30), t) for t in np.linspace(.06, .94, 6)], .0016))
    return out




def flasher():
    """The amber glass that turns around the corner. Its upper corner is cut off along the wing."""
    u0, u1 = AROUND.of_x(.6340), AROUND.of_y(1.7050)
    u2, u3 = AROUND.of_y(1.7100), AROUND.of_y(1.7560)

    def ends(u):
        t = (u - u0) / (u1 - u0)
        return .5385 + .0215 * smooth(.35, 1, t), .6835 - .0035 * min((u - u0) / (u3 - u0), 1) - .0480 * max(0, (u - u3) / (u2 - u3)) ** 1.05
    us = [u0, *np.linspace(u0 + .004, u3, 6), *np.linspace(u3, u1 - .003, 6)[1:], u1]
    rows, bed = [], []
    for i, u in enumerate(us):
        a, b = ends(u)
        e = -.002 if i in (0, len(us) - 1) else .0045
        rows.append([AROUND(u, a, -.004)] + [AROUND(u, a + (b - a) * v, e + (.0012 * math.sin(math.pi * v) if e > 0 else 0)) for v in (.03, .25, .5, .75, .97)] + [AROUND(u, b, -.004)])
        g = -.0050 if i == 0 else .0050 if i == len(us) - 1 else 0
        bed.append([AROUND(u + g, z, d) for z, d in ((a - .0060, -.012), (a - .0050, .0014), (b + .0050, .0014), (b + .0060, -.012))])
    o, frame = sheet(rows, AMBER, (-.5, -.85, 0)), sheet(bed, TIRE, (-.5, -.85, 0))
    finish(o, 35)
    finish(frame, 30)
    dimmed(o, .75)
    lines_ = [hair(lambda u, z, d: AROUND(u, z, .0064), [(u, ends(u)[0] + .008), (u, ends(u)[1] - .008)], .0013) for u in np.linspace(u0 + .010, u1 - .012, 15)]
    for h in lines_:
        h.data.materials[0] = mat(AMBER)
        h.data.attributes["badge"].data.foreach_set("value", [6] * len(h.data.polygons))
        dimmed(h, .45)
    return [o, frame] + lines_


def face(parts, skin):
    parts += both(headlamp() + flasher())
    # Eight broad satin slats, each leaning over the next, between the lamps.
    foot, head, n = .5480, .6970, 8
    pitch = (head - foot) / n
    for k in range(n):
        z = foot + pitch * (k + .5)
        half = .3740 + .0215 * (z - .5440) / .1410
        us = np.linspace(-half, half, 13)
        h = pitch / 2
        sag = lambda u: -.0045 * (abs(u) / .40) ** 2 * (z - .5) / .2
        slat = sheet([[nose(u, z + dz + sag(u), d) for dz, d in ((h * .62, -.040), (h * .58, -.0150), (h * .20, -.0100), (-h * .55, -.0030), (-h * .72, -.0055), (-h * .72, -.040))] for u in us], TRIM, (0, -1, 0))
        finish(slat, 25)
        parts.append(slat)
    parts += both([sheet([[nose(x + .0215 * (z - .5440) / .1410, z, d) for z in (.5440, .6200, .6900)] for x, d in ((.3700, -.030), (.3702, -.0030), (.3780, -.0030), (.3785, -.030))], TRIM, (0, -1, 0))])
    place = badges.Place(nose(0, .6090, -.0010), Vector((0, 1, .25)).normalized(), Vector((0, -.25, 1)).normalized())
    parts += badges.ford(place, .1120, .0060)


# --- Tail ------------------------------------------------------------------------------------

LAMPS = Way([(0, -1.9760), (.3000, -1.9680), (.3490, -1.9640), (.4500, -1.9590), (.5500, -1.9500), (.6550, -1.9330), (.7000, -1.9200), (.7260, -1.9060), (.7420, -1.8900), (.7510, -1.8720), (.7570, -1.8500)], -1)
TIERS = ((.5880, .6310), (.6385, .6795), (.6870, .7290))


def rear_lamp():
    """Five fields in each of three steps between dark ridges; the outermost, amber one goes around the corner."""
    look, out = Vector((.35, 1, 0)), []
    end, ax = LAMPS.of_y(-1.8780), LAMPS.of_x
    inner = lambda z: ax(.3440 + .0110 * (z - .588) / .141)
    for k, (z0, z1) in enumerate(TIERS):
        for a, b, m, light_ in ((inner(z0) + .010, ax(.4460), TAIL, .44), (ax(.4475), ax(.4990), PRESSED, .95), (ax(.5005), ax(.5390), TAIL, .66), (ax(.5400), ax(.6540), TAIL, .34), (ax(.6555), end - .004, AMBER, .62)):
            us = np.linspace(a, b, 9 if m == AMBER else 3 if b - a < .06 else 5)
            # Every step leans outwards towards its foot.
            prof = [(z0, .002), (z0 + .0015, .0160), (z0 + .0040, .0175), (z1 - .0040, .0105), (z1 - .0010, .0085), (z1, .002)]
            o = badges.marked(1)(sheet)([[LAMPS(u, z, d) for z, d in prof] for u in us], m, look)
            finish(o, 30)
            out.append(dimmed(o, light_))
            for u in np.linspace(a + .004, b - .004, max(3, round((b - a) / .0085))):
                h = hair(lambda u_, v, e: LAMPS(u_, z0 + .004 + (z1 - z0 - .008) * v, .0181 - .0070 * v), [(u, .06), (u, .94)], .0024)
                h.data.materials[0] = mat(m)
                h.data.attributes["badge"].data.foreach_set("value", [6] * len(h.data.polygons))
                out.append(dimmed(h, light_ * .8))
    us = [inner(.588) - .002, *np.linspace(ax(.40), end, 14)]
    bed = sheet([[LAMPS(u + (.0110 * (z - .588) / .141 if i == 0 else 0), z, d) for z, d in ((.5800, -.030), (.5810, .0085), (.6350, .0100), (.6835, .0100), (.7345, .0085), (.7355, -.030))] for i, u in enumerate(us)], TIRE, look)
    ends_ = [sheet([[LAMPS(u + (.0110 * (z - .588) / .141 if i == 0 else 0), z, d) for z in (.5810, .6500, .7345)] for d in (-.030, .0090)], TIRE, k) for i, u, k in ((0, us[0], Vector((1, .1, 0))), (1, us[-1], Vector((0, -1, 0))))]
    white = sheet([[LAMPS(u, z, .0100) for z in (.590, .728)] for u in (ax(.4475), ax(.4990))], REFLECTOR, look)
    for o in [bed] + ends_:
        finish(o, 30)
    return out + [bed, white] + ends_


def rear(parts, skin):
    parts += both(rear_lamp())
    parts += hatch(skin)
    c = Vector((0, back(0, .6430).y - .0150, .6430))
    board = number_plate(c, True, TRIM, PLATE, (.5150, .1080), label=PLATE_TEXT)
    parts += board[:-1] + badges.marked(2)(lambda: [board[-1]])()


# --- Bumpers ---------------------------------------------------------------------------------

BEAM_F = [(.7900, 1.5150), (.7900, 1.5400), (.7900, 1.6200), (.7880, 1.7000), (.7810, 1.7750), (.7650, 1.8280), (.7380, 1.8620), (.7000, 1.8840), (.6200, 1.8950), (.4000, 1.9060), (.2000, 1.9130), (0, 1.9150)]
CORE_F = [(.6900, 1.5150), (.6900, 1.5380), (.6900, 1.6120), (.6880, 1.6850), (.6830, 1.7350), (.6740, 1.7630), (.6600, 1.7760), (.6400, 1.7840), (.5900, 1.7930), (.3900, 1.8060), (.1950, 1.8130), (0, 1.8150)]
BEAM_B = [(.8120, -1.5050), (.8120, -1.5600), (.8110, -1.7000), (.8040, -1.8300), (.7900, -1.9200), (.7620, -1.9700), (.7150, -1.9980), (.6000, -2.0170), (.4500, -2.0300), (.2200, -2.0410), (0, -2.0450)]
CORE_B = [(.7120, -1.5050), (.7120, -1.5570), (.7110, -1.6900), (.7050, -1.7950), (.6960, -1.8550), (.6800, -1.8830), (.6550, -1.9000), (.5700, -1.9170), (.4300, -1.9300), (.2150, -1.9410), (0, -1.9450)]
# (height, how far inside the plan): a sloping ledge, the upper face, the band, and the foot drawn in below it.
SECTION_F = [(.5360, .0980), (.5330, .0560), (.5240, .0360), (.5100, .0260), (.5020, .0235), (.4960, .0230), (.4930, .0100), (.4900, .0030), (.4860, 0), (.4460, .0010), (.4400, .0045), (.4360, .0150), (.4300, .0190), (.4170, .0230), (.4130, .0290), (.4130, .0980)]
SECTION_B = [(.5830, .0980), (.5800, .0600), (.5680, .0440), (.5460, .0330), (.5360, .0300), (.5290, .0290), (.5260, .0120), (.5230, .0030), (.5190, 0), (.4840, .0010), (.4780, .0045), (.4740, .0150), (.4690, .0190), (.4590, .0230), (.4550, .0290), (.4550, .0980)]


def bumper(front, level=None):
    half, core, prof = (BEAM_F, CORE_F, SECTION_F) if front else (BEAM_B, CORE_B, SECTION_B)
    if level:
        keep = ((0, 3, 4, 5, 7, 8, 11) if front else (0, 3, 4, 5, 6, 7, 10)) if level == "far" else ((0, 4, 7, 11) if front else (0, 4, 6, 10))
        pick = (0, 2, 5, 8, 10, -1) if level == "far" else (0, 3, 9, -1)
        half, core, prof = [half[i] for i in keep], [core[i] for i in keep], [prof[i] for i in pick]
    n = 0 if level else 2
    o = wrap(plan(half, n), prof, TRIM, inner=plan(core, n))
    if not level:
        finish(o, 30)
    # Their ends lean: they follow the arches.
    for v in o.data.vertices:
        if front:
            v.co.y += smooth(1.61, 1.515, v.co.y) * (.0080 + .0340 * (.5360 - v.co.z) / .123)
        else:
            v.co.y -= smooth(-1.60, -1.505, v.co.y) * (.0650 * (.5830 - v.co.z) / .128)
    return o


def bumpers(parts):
    parts += [bumper(True), bumper(False)]
    *board, text = number_plate(Vector((0, 1.9160, .4300)), False, TRIM, PLATE, (.5150, .1040), label=PLATE_TEXT)
    parts += board + badges.marked(2)(lambda: [text])()
    # Two housings on the rear bumper light the plate.
    for s in SIDES:
        parts += [box((s * .1340, -1.9900, .5880), (.0640, .0340, .0180), TRIM, .004, 1), box((s * .1340, -1.9800, .5975), (.0460, .0160, .0016), LAMP)]
    # What closes the view below: engine and front axle, the rear axle, the tank, the silencer and its pipe on the left.
    parts += [box((0, 1.20, .300), (.66, .62, .10), TIRE, .03, 1), box((0, 1.19, .290), (1.16, .10, .07), TIRE, .02, 1), box((0, -1.195, .290), (1.16, .10, .07), TIRE, .02, 1), box((.10, -1.42, .350), (.66, .34, .12), TIRE, .03, 1)]
    parts += [box((0, 1.700, .4600), (1.10, .16, .06), TIRE, .01, 1), box((0, -1.860, .5000), (1.10, .18, .06), TIRE, .01, 1)]      # the irons of the bumpers
    parts.append(tube([(-.3300, -1.6400, .3500), (-.4900, -1.6400, .3500)], .0560, STEEL, 14))
    pipe = [Vector(q) for q in ((-.4000, -1.6500, .3450), (-.4000, -1.7600, .3450), (-.4050, -1.8800, .3480), (-.4250, -1.9600, .3300), (-.4650, -2.0300, .2950))]
    parts += [badges.marked(1)(tube)(smooth_line(pipe, 3), .0180, STEEL, 12), turned([(.0010, .0170), (.0014, .0150), (.0008, 0)], 12, TIRE, pipe[-1], (pipe[-1] - pipe[-2]).normalized())]
    # The towing eye on the right.
    eye = [Vector((.5200 + .0330 * math.cos(a), -1.9500 - .0260 * math.sin(a), .3900)) for a in np.linspace(0, math.tau, 13)]
    parts.append(badges.marked(1)(tube)(eye, .0055, TIRE, 6))


def interior(parts):
    cabin(parts, SEAT_AT, [0, math.pi], .345, .905, .650, shelf=(-1.480, .880, .40), pleats=5)
    CAR.beside_wheels(parts)
    parts += looking_glass(.085, 1.235, (0, 1.330))


def wheel():
    """The steel wheel of the GL in its silver paint: five long slots near the rim between raised spokes, and a flat cap with the nuts in four round holes."""
    t, n = .0775, 40
    tire = [(.0620, .184), (t, .214), (t, .243), (.0700, .264), (.0520, .2805), (.0320, RADIUS)]
    parts = [spin([(x, r, TIRE if i else None) for i, (x, r) in enumerate(tire + [(-x, r) for x, r in tire[:0:-1]] + [(.003 - tire[0][0], tire[0][1] - .006)])], 28)]
    rs = (.0740, .0830, .1040, .1270, .1400, .1560)
    low_, high_ = (.0430, .0420, .0360, .0330, .0330, .0380), (.0470, .0490, .0480, .0420, .0360, .0380)
    verts, faces, mats = [], [], []
    for i in range(n):
        a, k = math.tau * i / n, i % 8
        end = 1 if k in (2, 6) else 0      # the slots have round ends; the spokes between them stand out
        for q, r in enumerate(rs):
            r += (.0050 if q == 2 else -.0050 if q == 3 else 0) * end
            x = high_[q] if k in (0, 1, 7) else low_[q]
            verts.append((x, r * math.cos(a), r * math.sin(a)))
    m = len(rs)
    for i in range(n):
        j = (i + 1) % n
        for q in range(m - 1):
            faces.append((i * m + q, i * m + q + 1, j * m + q + 1, j * m + q))
            mats.append(TIRE if q == 2 and i % 8 in (2, 3, 4, 5) else STEEL)
    parts.append(mesh(verts, faces, mats))
    parts.append(spin([(.0600, 0, None), (.0600, .0300, STEEL), (.0590, .0700, STEEL), (.0560, .0745, STEEL), (.0400, .0760, STEEL)], 20))
    for i in range(4):
        a = math.tau * (i + .5) / 4
        at_ = (.0600, .0480 * math.cos(a), .0480 * math.sin(a))
        parts += [turned([(.0002, .0125), (.0006, .0110), (.0006, 0)], 10, TIRE, at_, (1, 0, 0)), turned([(.0008, .0070), (.0030, .0065), (.0034, 0)], 6, STEEL, at_, (1, 0, 0))]
    parts.append(spin([(.0380, .1560, None), (.0420, .1620, STEEL), (.0660, .1740, STEEL), (.0680, .1830, STEEL), (-.0580, .1820, TRIM), (-.0580, 0, TRIM)], 26))
    for o in parts:
        finish(o, 34)
    return join("wheel", parts)


# --- From afar -------------------------------------------------------------------------------

def traffic(level):
    far = level == "far"
    stations = [REAR, -1.95, -1.83, -1.45, -1.12, -.90, -.10, 1.00, 1.45, 1.70, 1.82, FRONT] if far else [REAR, -1.83, -1.13, -.95, 1.00, 1.55, 1.80, FRONT]
    parts, hull = CAR.light(level, stations)
    corners = [nose(u, v, .012) for u, v in LAMP_AT]
    right = [sheet([[corners[0], corners[3]], [corners[1], corners[2]]], LAMP, (0, -1, 0))]
    us = (AROUND.of_x(.632), AROUND.of_x(.712), AROUND.of_y(1.7050))
    right.append(dimmed(sheet([[AROUND(u, z, .012) for z in zs] for u, zs in zip(us, ((.539, .683), (.545, .678), (.560, .630)))], AMBER, (-.5, -.85, 0)), .55))
    end = LAMPS.of_y(-1.8780)
    for a, b, m, k in ((LAMPS.of_x(.349), LAMPS.of_x(.445), TAIL, .50), (LAMPS.of_x(.445), LAMPS.of_x(.500), REFLECTOR, .80), (LAMPS.of_x(.500), LAMPS.of_x(.655), TAIL, .45), (LAMPS.of_x(.655), end, AMBER, .55)):
        mids = (a, LAMPS.of_x(.726), b) if m == AMBER else (a, b)
        right.append(dimmed(sheet([[LAMPS(u, z, .022) for z in (.584, .732)] for u in mids], m, (.35, 1, 0)), k))
    if far:
        right.append(decal(hull, SIDE_R, [(-.266, .900), (-.316, 1.285), (-.420, 1.285), (-.390, .900)], SATIN, .008))
        right.append(decal(hull, SIDE_R, [(.600, .872), (-1.58, .879), (-1.58, .897), (.600, .894)], RIM, .009))
        right.append(decal(hull, SIDE_R, [(.830, .497), (-.830, .497), (-.830, .522), (.830, .522)], TRIM, .014))
    parts += both(right)
    parts.append(decal(hull, FROM_FRONT, mirror_x([(0, .700), (.396, .693), (.374, .540), (0, .543)]), TRIM, .010))
    if far:
        parts.append(box((-.870, .465, .953), (.180, .068, .104), TRIM))
    return [o for o in parts if o] + [bumper(True, level), bumper(False, level), box((0, 1.919, .430), (.515, .012, .104), TRIM), box((0, back(0, .643).y - .010, .643), (.515, .012, .108), TRIM)]


def build():
    parts, panes = [], []
    skin = shell(parts, panes)
    parts += both(sides(skin)) + mirror(skin) + filler(skin) + lid(skin, skin)
    face(parts, skin)
    rear(parts, skin)
    bumpers(parts)
    interior(parts)
    inside = sum(p.area for o in parts for p in o.data.polygons if o.data.materials[p.material_index].name == mat(CABIN).name)
    print("CABIN", round(inside, 2))
    return done(parts, panes, wheel())


def bright(p):
    """The bumpers' ends leave no dark blots on the flanks, and the cups behind the handles are painted."""
    if abs(p.x) > .60 and p.z > .55 and (p.y > 1.46 or p.y < -1.46):
        return .70
    if abs(p.x) > .62 and p.z > .66:
        return .45
    if p.y < -1.80 and .57 < p.z < .75:
        return .50
    return 0


if __name__ == "__main__":
    run(Spec("escort", AXLE, RADIUS, .155, TRACK, .190, lambda p: True, lift=.014, far_only=traffic, disc=STEEL, far_glass=False, bright=bright), build)
