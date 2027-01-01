"""Renault Espace 2000 TSE of 1984, the first series. Run as in carkit.py.

Measured in photos of one car from all four corners and of three others. What makes the shape: a wedge in one line from the bumper to the roof, with a bonnet hardly flatter than the windscreen;
three painted slats between square lamps; large windows in black frames; and a second paint, brown or grey, on the roof, the pillars, the panels along the sills and the bumpers (`SECOND`).
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import badges
from audi80 import Way, laid
from classic_wheels import mesh, polar, spin
from family import *
from seats import seats, steering
from talbot1308 import hair, reflector

AXLE, TRACK, RADIUS = 1.290, (.730, .752), .298
FRONT, REAR = 2.122, -2.050
SEAT_AT = (.375, .230, .700)
PLATE_TEXT = "3174 XK 78"
BORDER, SILL = 1.0630, .6350      # between the two paints: the foot of the windows, and the upper edge of the panels along the sills

# How far both ends bend back over the share of their half width, and how far they lean over the height.
BOW_F = Curve((0, 0), (.18, .006), (.36, .030), (.535, .054), (.719, .077), (.850, .097), (.904, .109), (.940, .128), (.965, .150), (.980, .174), (.991, .205), (1, .250))
BOW_B = Curve((0, 0), (.35, .008), (.60, .024), (.80, .044), (.90, .060), (.96, .074), (.985, .088), (1, .110))
HALF_F = Curve((.36, .780), (.60, .806), (.64, .816), (.73, .829), (.80, .835), (.84, .8372), (.90, .8395), (.96, .8408), (1.10, .8408))
HALF_B = Curve((.36, .760), (.60, .806), (.64, .817), (.73, .829), (.82, .836), (.92, .834), (1.0, .826), (1.066, .816), (1.62, .646))
LEAN_F = Curve((.36, .150), (.50, .080), (.60, .050), (.622, .020), (.64, .011), (.80, 0))
LEAN_B = Curve((.36, .140), (.50, .060), (.60, .020), (.64, .004), (.80, 0), (1.0, 0), (1.066, .005), (1.2, .044), (1.35, .092), (1.50, .140), (1.560, .160), (1.580, .174), (1.594, .195), (1.602, .220))

# Heights in the middle of the car, and its half widths: at the widest place of the flank, and at the foot of the windows.
ROOF = Curve((-1.86, 1.592), (-1.83, 1.602), (-1.78, 1.614), (-1.70, 1.625), (-1.60, 1.634), (-1.20, 1.651), (-.70, 1.659), (-.30, 1.661), (0, 1.659), (.20, 1.655), (.40, 1.648), (.50, 1.642), (.60, 1.633), (.70, 1.619), (.80, 1.599), (.83, 1.590))
HOOD = Curve((1.40, 1.248), (1.69, 1.092), (1.84, 1.003), (1.97, .927), (2.02, .897), (2.05, .877), (2.075, .857), (2.095, .836), (2.110, .815), (FRONT, .797))
WIDTH = Curve((-1.95, .836), (-1.75, .855), (-1.5, .868), (-1.3, .877), (-1.08, .884), (-.6, .892), (-.14, .896), (.4, .893), (.886, .884), (1.2, .876), (1.6, .854), (1.75, .845), (1.87, .836))
BELT = Curve((-1.95, .816), (-1.8, .828), (-1.69, .834), (-1.3, .838), (-.5, .841), (.3, .840), (.6, .832), (.8, .827), (1.0, .821), (1.2, .817), (1.4, .809), (1.5, .803), (1.6, .796), (1.9, .770))
EDGE = Curve((-1.90, 1.600), (-1.60, 1.625), (-1.2, 1.640), (0, 1.650), (.40, 1.638), (.55, 1.615), (.66, 1.565), (1.44, 1.107), (1.55, 1.080), (1.9, 1.075))
COWL = .110                        # the bow of the bonnet's rear edge

SCREEN = Windscreen((.618, .714, 1.570, .116, .020), (.745, 1.488, 1.120, .162, .018), (.745, 1.580, COWL), ((.796, 1.107), (.672, 1.565)), .034, (.030, .045), tight=.022, level=(.975, 1.090), back=.45, reach=1.10)


def forward(s):
    return smooth(1.50, FRONT, s)


def aft(s):
    return smooth(-1.60, REAR, s)


def leaning(s):
    return smooth(-1.20, REAR, s)


def true(s):
    """Where the flank of a station lies along the car: both ends bend towards the middle."""
    return s - .250 * forward(s) + .110 * aft(s)


def upper(s):
    """The same at the foot of the windows, where the stations beside the windscreen are bent."""
    return true(s) - (SCREEN.swept(.78, s) if .3 < s < 2.0 else 0)


def pane(y, z):
    """Half width in the plane of the side windows, which is flat."""
    return BELT(y) - .306 * (z - 1.066)


# The bonnet falls in one line, and its curve is the same at every place across the car, only further back: BACK at its joint with the wing (JOINT from the middle). Beyond the joint the wing rolls
# over into the flank, which it reaches along a line as straight as the joint: ROLL, its height over the place along the car. At the foot of the pillar the roll is the shoulder below the windows.
JOINT, BACK = .7155, .079
ROLL = Curve((1.40, 1.050), (1.50, 1.048), (1.56, 1.040), (1.62, 1.015), (1.70, .972), (1.78, .925), (1.85, .884), (1.91, .854), (1.95, .836), (1.98, .823), (2.01, .812), (2.04, .803))
BEVEL = Curve((1.60, .30), (1.85, .30), (1.93, .12), (1.98, -.10), (2.04, -.15))      # how much flatter the roll is than a round one
SPREAD = Curve((0, 0), (.21, .061), (.42, .305), (.62, .548), (.84, .782), (1, 1), (1.16, 1.20))     # the front edge is nearly a V from above, the rear edge an even bow
LEANING = Curve((.82, 0), (.90, .003), (.96, .010), (1.017, .020), (1.045, .034), (1.066, .050), (1.10, .062))    # how far the flank leans in over the height
AROUND_F = Curve(*[(FRONT - BOW_F(r), r * .835) for r in (1, .991, .980, .965, .940, .904, .850, .719, .535, .36, .18, 0)], (1.60, .900))      # the corner of the nose seen from above: half width over the place along the car


def bonnet(x, y):
    u = min(abs(x) / JOINT, 1.16)
    k = smooth(1.70, 2.02, y)
    return HOOD(y + BACK * (u * u * (1 - k) + SPREAD(u) * k))


def side(y, z):
    """Half width of the flank ahead of the doors, above its crease."""
    return min(WIDTH(y), AROUND_F(y)) - LEANING(z - .020 * smooth(1.30, 1.60, y))


def curve_of(y, low_, out):
    """The roll at a place along the car, as the three points of a curve: the joint of the bonnet, the corner and the flank. Each is (half width, height)."""
    fall = (bonnet(JOINT, y) - bonnet(JOINT - .02, y)) / .02
    p, q, r, k = (JOINT, bonnet(JOINT, y)), (out, max(bonnet(JOINT, y) + fall * (out - JOINT), low_ + .002)), (out, low_), BEVEL(y)
    return p, (q[0] + ((p[0] + r[0]) / 2 - q[0]) * k, q[1] + ((p[1] + r[1]) / 2 - q[1]) * k), r


def wing(x, y):
    """Height of the nose at a place seen from above."""
    a = abs(x)
    if a <= JOINT:
        return bonnet(a, y)
    low_ = min(ROLL(y), bonnet(JOINT, y) - .002)
    out = max(side(y, low_), JOINT + .004)
    if a >= out:
        return low_
    p, q, r = curve_of(y, low_, out)
    b, c = 2 * (q[0] - p[0]), p[0] - 2 * q[0] + r[0]
    t = (a - p[0]) / b if abs(c) < 1e-7 else (math.sqrt(max(b * b + 4 * c * (a - p[0]), 0)) - b) / (2 * c)      # where the curve p, q, r has got so far
    return (1 - t) ** 2 * p[1] + 2 * t * (1 - t) * q[1] + t * t * r[1]


def placed(x, s, z):
    return COACH.warp(x, s, z)[1]


FLANK, LID = {}, {}


def meeting(s):
    """Where the flank of a station ends below the roll: (half width, height)."""
    if s not in FLANK:
        y = true(s)
        z = min(ROLL(y), lip(.83, s, bonnet(JOINT, y)) - .012)
        FLANK[s] = side(y, z), z
    return FLANK[s]


def lip(x, s, z):
    """The very front ends level, along the upper edge of the lamps."""
    k = smooth(2.092, FRONT, s)
    return z * (1 - k) + HOOD(FRONT) * k


SECTION = {}


def section(s):
    """The flank of a station from its crease up to half of the roll: (heights, half widths)."""
    if s not in SECTION:
        (x0, z0), line, k = meeting(s), [], smooth(2.092, FRONT, s)
        for z in np.linspace(FOLD(s), z0, 7)[:-1]:
            line.append((z, side(true(s), z)))
        x, z = x0, z0
        most = HALF_WAY(s)
        for u in np.linspace(0, most, 15) if most > .02 else ():
            for _ in range(8):
                y = placed(x, s, z)
                low_ = min(ROLL(y), bonnet(JOINT, y) - .002)
                r, q, p = curve_of(y, low_, max(side(y, low_), JOINT + .004))
                x, z = ((1 - u) ** 2 * p[i] + 2 * u * (1 - u) * q[i] + u * u * r[i] for i in (0, 1))
                w = u / most      # the very front ends level (see `lip`)
                z = lip(x, s, z) * w + (z0 + (z - p[1]) * (1 - k)) * (1 - w)
            line.append((max(z, line[-1][0] + .0004), x))
        SECTION[s] = tuple(zip(*(line if most > .02 else line + [(z0, x0), (z0 + .0004, x0)])))
    return SECTION[s]


def along(s, share_):
    """A row of the flank and the roll: (height, half width). Ahead of the windscreen all rows are spread over both: gathered in one point where the roll begins, they left a dent at the foot of the pillar."""
    zs, xs = section(s)
    z = zs[0] + (zs[-1] - zs[0]) * share_
    return z, float(np.interp(z, zs, xs))


def over(x, s):
    """Height of the nose at a station. Beside its edge it goes straight on: the corner rounds the rest."""
    a, key = abs(x), (round(abs(x), 5), s)
    if key not in LID:
        end = meeting(s)[0] - EDGE_W
        if a > end + 1e-6:
            LID[key] = over(end, s) + (over(end, s) - over(end - .012, s)) / .012 * (a - end)
        else:
            z = HOOD(s)
            for _ in range(10):
                z = .4 * z + .6 * lip(a, s, wing(a, placed(a, s, z)))
            LID[key] = z
    return LID[key]


EDGE_W = .048                                                          # how wide the corner is that the top makes of the roll
HALF_WAY = Curve((1.69, .30), (1.72, .22), (1.763, .11), (1.83, .012))      # how far up the roll the rows of the flank go, over the stations


def rise(s):
    """The upper edge of the flank: level below the windows, and along the bonnet where the roll begins."""
    return 1.060 + .012 * smooth(1.50, 1.69, s) if s < SCREEN.sill else meeting(s)[1]


def FOLD(s):
    """The crease along the flank. Where the nose is lower than that, it stays below the edge."""
    return min(.820, rise(s) - .014)


EVEN = Curve((0, 0), (.33, .316), (.62, .594), (.82, .790), (.93, .893), (1, .950))


def share(q, much, fine=False):
    """A line between the widest place of the flank and the foot of the windows. much: how much of the way in it has gone."""
    def x(s):
        w = WIDTH(true(s))
        if s < SCREEN.sill:
            return w - (w - BELT(upper(s)) - .004) * much
        return along(s, EVEN(q))[1]
    return Line(lambda s: FOLD(s) + (rise(s) - FOLD(s)) * q if s < SCREEN.sill else along(s, EVEN(q))[0], x, 1, fine=fine)


def up(q, fine=False):
    """The plane of the windows, and above the bonnet nothing but a line further in."""
    def z(s):
        return rise(s) + .007 + max(EDGE(upper(s)) - rise(s) - .007, .05) * q if s < SCREEN.sill else along(s, .965 + .035 * q)[0]

    def x(s):
        if s < SCREEN.sill:
            return pane(upper(s), z(s))
        return along(s, .965 + .035 * q)[1]
    return Line(z, x, 1, fine=fine)


def low(z, inward, fine=False, crease=False):
    """The panels along the sills. Beyond the wheels they end inside the bumpers."""
    deep = lambda s: .034 * smooth(1.35, 1.62, abs(true(s))) if z < SILL else 0
    return Line(lambda s: z + (max(.47 - z, 0) * .85 * smooth(1.60, 1.95, abs(s)) if z < SILL else 0), lambda s: WIDTH(true(s)) - inward - deep(s), 1, crease, fine)


def steep(s):
    """How far the roll leans in over 15 cm of height where the rows of the flank end."""
    zs, xs = section(s)
    return min(max((xs[-3] - xs[-1]) / (zs[-1] - zs[-3]), .05), 1.2) * .15


LINES = [low(.360, .066), low(.420, .040, True), low(.500, .018), low(.575, .005, True), low(.606, .002), low(.618, .008, True), low(.630, .0225, False, True), low(.640, .0200), low(.680, .0125, True), low(.730, .007),
         Line(FOLD, lambda s: WIDTH(true(s)), 1, True), share(.33, 0), share(.62, .16, True), share(.82, .36), share(.93, .62, True), share(1, 1), up(0), up(.33, True), up(.66), up(1, True), Line(lambda s: up(1).z(s) + .15, lambda s: up(1).x(s) - (.046 if s < SCREEN.sill else steep(s)), 1)]


def top(x, s):
    a = abs(x)
    if s > 1.2:
        return wing(a, s - forward(s) * BOW_F(min(a / .835, 1)))
    y = s + aft(s) * BOW_B(min(a / .648, 1)) + leaning(s) * LEAN_B(ROOF(s + leaning(s) * .20))
    return ROOF(y) - .010 * (a / .63) ** 2


def corner(s):
    return .026, .030


def warp(x, y, z):
    a = abs(x)
    return x, y - forward(y) * BOW_F(min(a / HALF_F(z), 1)) - smooth(1.80, FRONT, y) * LEAN_F(z) + aft(y) * BOW_B(min(a / HALF_B(z), 1)) + leaning(y) * LEAN_B(z), z


arc = 1 - np.sin(np.linspace(0, math.pi / 2, 9))
STATIONS = [*(REAR + .06 * arc), *np.linspace(-1.960, -1.560, 10), *np.linspace(-1.48, .36, 16), *np.linspace(.44, .82, 5), *np.linspace(1.715, 1.83, 6), *np.linspace(1.86, 1.98, 4), *(FRONT - .120 * (1 - np.sin(np.linspace(0, math.pi / 2, 10))))]
COACH = Coach(STATIONS, LINES, top, corner, [0, .025, .06, .11, .18, .27, .38, .50, .64, .82, 1], warp, .0015, .008, screen=SCREEN)
COACH.valley = "level"
BESIDE_SCREEN = COACH.top, COACH.corner
COACH.top = lambda x, s: BESIDE_SCREEN[0](x, s) if s < SCREEN.sill else over(x, s)


def beside(s):
    """The corner between flank and top. Along the nose it is the last piece of the roll, which ends where the flank begins."""
    if s < SCREEN.sill:
        return BESIDE_SCREEN[1](s)
    x = COACH.flank(s)
    z = COACH.edge(s, x)
    return x(z) - meeting(s)[0] + EDGE_W, max(z - section(s)[0][-1], .002)


COACH.corner = beside
COACH.cols = {None: ([.16, .32, .48, .62, .74, .82, .88, .925, .955, .98, 1], [.18, .36, .54, .68, .80, .86, .905, .94, .965, .982, .9915, .9965, 1]), "far": (0, [.50, .84, .96, 1]), "tiny": (0, [.60, .95, 1])}     # the nose is bowed: without a middle it became a beak over the lamps
COACH.few = {"far": [0, .16, .50, 1], "tiny": [0, .40, 1]}

ARCH_F = [(.924, .330), (.936, .380), (.968, .490), (1.000, .575), (1.030, .640), (1.080, .672), (1.130, .693), (1.200, .705), (1.300, .711), (1.400, .707), (1.470, .695), (1.530, .672), (1.585, .648), (1.630, .600), (1.675, .500), (1.710, .390), (1.715, .330)]
ARCH_B = [(-.926, .330), (-.940, .380), (-.980, .490), (-1.015, .575), (-1.046, .640), (-1.080, .662), (-1.130, .685), (-1.200, .700), (-1.280, .706), (-1.380, .702), (-1.450, .692), (-1.510, .673), (-1.555, .650), (-1.600, .600), (-1.645, .500), (-1.690, .390), (-1.695, .330)]
FRONT_GLASS = [(.8110, 1.0800, .010), (.7240, 1.2000, .5), (.6520, 1.3500, .5), (.5720, 1.5000, .5), (.5380, 1.5700, .020), (.4900, 1.5890, .030), (.4000, 1.5970, .5), (-.0870, 1.5970, .012), (-.0600, 1.0800, .012)]
REAR_GLASS = [(-.2370, 1.0800, .012), (-.2420, 1.5990, .012), (-.9280, 1.5910, .012), (-1.0220, 1.0800, .012)]
QUARTER_GLASS = [(-1.0850, 1.0800, .012), (-.9880, 1.5900, .012), (-1.5480, 1.5830, .018), (-1.5880, 1.4000, .5), (-1.6270, 1.2500, .5), (-1.6720, 1.0800, .012)]
CORNER_GLASS = [(1.3950, 1.0800, .010), (.8580, 1.0800, .010), (.7720, 1.2000, .5), (.7000, 1.3500, .5), (.6240, 1.5000, .5), (.6080, 1.5480, .008), (.8000, 1.4570, .5), (1.0000, 1.3360, .5), (1.2000, 1.2080, .5), (1.3870, 1.0940, .010)]
BACKLIGHT = mirror_x([(0, 1.5620, .5), (.30, 1.5600, .5), (.5600, 1.5420, .040), (.6200, 1.3150, .5), (.6780, 1.0820, .050), (.35, 1.0810, .5), (0, 1.0810, .5)])


# The edge of an arch has no lip. The panel rolls inwards, narrow above the wheel and in a wide curve on the side of the cabin: how far from the opening that begins, and how deep the edge lies behind the panel.
# Both over the place around the arch, in degrees: 0 lies level with the hub on the side of the cabin, 90 right above it.
FOLD_W = Curve((0, .058), (40, .056), (56, .046), (72, .026), (90, .017), (130, .012), (180, .012))
FOLD_D = Curve((0, .050), (40, .048), (56, .038), (72, .024), (90, .018), (130, .014), (180, .014))


def folded(path, middle):
    """Places along the edge of an arch, from the foot beside the cabin on: (the edge of the opening, where the panel begins to roll inwards, how deep the edge lies)."""
    line, out = smooth_line(path, 2), []
    k = next(i for i, p in enumerate(line) if p.y > SILL)
    line = line[:k] + [line[k - 1].lerp(line[k], (z - line[k - 1].y) / (line[k].y - line[k - 1].y)) for z in (.6180, .6300, SILL)] + line[k:]      # the steps of the panel along the sill
    for p in sorted(line[:k + 3], key=lambda p: p.y) + line[k + 3:]:
        a = math.degrees(math.atan2(p.y - .30, (middle - p.x) * math.copysign(1, middle)))
        side_, out_ = Vector((-math.copysign(1, middle), 0)), (p - Vector((middle, .30))).normalized()
        out.append((p, p + side_.lerp(out_, smooth(56, 80, a)).normalized() * FOLD_W(a), FOLD_D(a)))
    return out


class Cabin(Family):
    """The cabin reaches over the front wheels, too: it leaves their wells standing as well."""

    def space(self, arch=None):
        room = super().space(arch)
        cut(room, wheel_houses(self.arches[0], self.inner, CABIN, self.houses))
        return room

    def light(self, level, stations):
        """From afar the arches are as large as their openings."""
        wide, self.arches = self.arches, (ARCH_F, ARCH_B)
        made = super().light(level, stations)
        self.arches = wide
        return made


CAR = Cabin(COACH, [[q for _, q, _ in folded(path, middle)] for path, middle in ((ARCH_F, AXLE), (ARCH_B, -AXLE))], [REAR_GLASS, FRONT_GLASS, QUARTER_GLASS, CORNER_GLASS], SCREEN.outline(), BACKLIGHT, (-1.900, 1.500, .395, None), .470, None, (.024, .034, .030), (None, None, None), .012, .045, lips=(None, None), rubber=(TIRE, TIRE), under=-.95, even=2, bowed=True)


class Bent(Way):
    """A line around an end of the car that draws in with the flank, whose half width over the height is `half`."""

    def __init__(self, line, ahead, lean, half, full):
        super().__init__(line, ahead, lean)
        self.half, self.full = half, full

    def __call__(self, u, z, d=0.0):
        p = super().__call__(u, z, d)
        return Vector((p.x * (1 + (self.half(z) / self.full - 1) * smooth(.60, .95, abs(p.x) / self.full)), p.y, p.z))


FACE = Bent([(x * .835, FRONT - BOW_F(x)) for x in (0, .18, .36, .535, .719, .85, .904, .94, .965, .98, .991, 1)], 1, LEAN_F, HALF_F, .835)
TAILWAY = Bent([(x * .836, REAR + BOW_B(x)) for x in (0, .35, .60, .80, .90, .96, .985, 1)] + [(.840, -1.900)], -1, LEAN_B, HALF_B, .836)
PULLS = ((-.1150, .0470), (-1.0230, -.8640))     # the two handles, along the car
PLATE_HOLLOW = (.255, .672, .791)


def mouth():
    """The opening for lamps and slats below the lip of the bonnet."""
    right = [(0, .7980), (.30, .7980), (.60, .7985), (.7500, .7985), (.7500, .6340), (.60, .6330), (.30, .6320), (0, .6320)]
    return [Vector(p) for p in right] + [Vector((-x, z)) for x, z in reversed(right[1:-1])]


FOOT = [(1.3000, BORDER), (1.3900, 1.0660), (1.4250, 1.0780), (1.4900, 1.0850), (1.5500, 1.0890), (1.6200, 1.0920)]     # the lower edge of the second paint before the corner window


def limit(y):
    """The lower edge of the second paint, from the side."""
    return float(np.interp(y, *zip(*FOOT)))


def feet(hull):
    """The foot of the pillars and the dark panel between bonnet and windscreen, with edges as sharp as the measured ones."""
    for f in (SIDE_R, SIDE_L):
        painted(hull, f, FOOT + [(1.6200, 1.1600), (1.3000, 1.3200)], SECOND)
        painted(hull, f, FOOT + [(1.6200, .9900), (1.3000, .9900)], PAINT)
    xs = np.linspace(-.7900, .7900, 27)
    painted(hull, FROM_TOP, [(x, SCREEN.y(2, x)) for x in xs] + [(.7900, 1.7500), (-.7900, 1.7500)], PAINT)      # the bonnet, right up to its joint
    xs = np.linspace(-.7620, .7620, 25)
    painted(hull, FROM_TOP, [(x, SCREEN.y(2, x)) for x in xs] + [(x, SCREEN.y(1, x) - .030) for x in xs[::-1]], TRIM)


def shell(parts, panes):
    def more(skin):
        x, z0, z1 = PLATE_HOLLOW
        cups = [pocket(skin, SIDE_R, rounded([(a + .004, .8900), (b - .004, .8900), (b - .004, .9600), (a + .004, .9600)], .014, 3), .018, PAINT, .04, draft=.012, lift=.004) for a, b in PULLS]
        return [pocket(skin, FROM_FRONT, mouth(), .080, TIRE, .05, lift=.03), pocket(skin, FROM_BACK, rounded(box_of(-x, x, z0, z1), .012, 3), .022, PAINT, .05, draft=.010, lift=.004)] + both(cups)
    second = lambda c, n, z: c.z < SILL - .001 or (c.z > (BORDER if c.y < 1.30 else 1.075) and c.y < SCREEN.y(1, c.x) + .01)
    dark = [(SECOND, second)]
    skin = CAR.shell(parts, panes, more, dark, feet)
    right = []
    for path, middle in ((ARCH_F, AXLE), (ARCH_B, -AXLE)):
        right += edge_of(skin, path, middle)
    parts += both(right)
    return skin


def edge_of(skin, path, middle):
    """The edge of an arch, rolled inwards in the paint of its panel. On the side of the cabin the sill's panel goes on down beside the wheel."""
    places, out = folded(path, middle), []
    for material, line in ((PAINT, [p for p in places if p[0].y > SILL - 1e-5]), (SECOND, [p for p in places if p[0].y < SILL + 1e-5 and (p[0].x - middle) * middle < 0])):
        rows, back = [], []
        for p, q, deep in line:
            way = (q - p).normalized()
            hit = SIDE_R.shoot(skin, q + way * .004)
            if not hit:
                continue
            at = lambda u, h: Vector((hit[0].x + h, *(p + way * u)))
            w = (q - p).length
            rows.append([at(w + .005, .0003)] + [at(w * (1 - math.sin(a)), .0003 - deep * (1 - math.cos(a))) for a in np.radians((0, 18, 36, 54, 72, 90))])
            back.append([at(0, -deep), at(.001, -deep - .012), at(w * .8, -deep - .050)])
        for grid, m in ((rows, material), (back, TIRE)):
            o = sheet(grid, m, SIDE_R.d)
            finish(o, 50)
            out.append(o)
    return out


# --- Sides -----------------------------------------------------------------------------------

FRONT_JOINT = [(.8630, 1.0660), (.8710, 1.0200), (.8760, .9700), (.8810, .9000), (.8860, .8200), (.8895, .7300), (.8900, .6400)]
MID_JOINT = [(-.1510, 1.0660), (-.1450, .9700), (-.1400, .9000), (-.1375, .8200), (-.1320, .6400)]
REAR_JOINT = [(-1.0470, 1.0660), (-1.0710, 1.0200), (-1.0780, .9700), (-1.0850, .9000), (-1.0830, .8200), (-1.0700, .7700), (-1.0470, .7300), (-1.0200, .6850), (-.9940, .6400)]
PANEL_JOINTS = [[(.8895, .6280), (.8700, .5000), (.8370, .3680)], [(-.1330, .6280), (-.1390, .5000), (-.1430, .3680)], [(-.9880, .6280), (-.9640, .6000), (-.9180, .5000), (-.8650, .3800)]]
POST = [(.8330, 1.0700), (.7460, 1.2000), (.6740, 1.3500), (.5940, 1.5000), (.5560, 1.5800)]      # the black post between the corner window and the door


def sides(skin):
    joint = badges.marked(1)(laid)
    out = [joint(skin, SIDE_R, smooth_line([Vector(p) for p in line], 3), .0055, TIRE, .0026) for line in (FRONT_JOINT, MID_JOINT, REAR_JOINT, *PANEL_JOINTS)]
    # The groove along the whole flank, and the dark line above the panels of the sills.
    out.append(joint(skin, SIDE_R, [(y, .8150 - .0140 * min(max((y - 1.72) / .23, 0), 1) ** 1.5) for y in np.linspace(-1.9000, 1.9500, 42)], .0052, TIRE, .0024))
    out.append(laid(skin, SIDE_R, [(y, .6345) for y in np.linspace(-.9980, .9820, 20)], .0070, TIRE, .0020))
    # Between the windows: black posts, and the painted one in the middle with the joint of the doors.
    out.append(laid(skin, SIDE_R, smooth_line([Vector(p) for p in POST], 3), .0420, TIRE, .0030))
    out.append(laid(skin, SIDE_R, [(-1.0530, 1.0700), (-.9570, 1.6000)], .0560, TIRE, .0030))
    out.append(joint(skin, SIDE_R, [(-.1510, 1.0660), (-.1640, 1.3000), (-.1780, 1.6200)], .0050, TIRE, .0026))
    # A dark strip closes the windows at the foot, from end to end, and the joint of the doors above them.
    out.append(laid(skin, SIDE_R, [(y, 1.0730) for y in np.linspace(-1.6750, 1.4050, 28)], .0150, TIRE, .0026))
    out.append(joint(skin, SIDE_R, smooth_line([Vector(p) for p in ((-1.0000, 1.6210), (-.5000, 1.6250), (0, 1.6250), (.3500, 1.6170), (.4800, 1.6060), (.5500, 1.5880))], 3), .0050, TIRE, .0026))
    for a, b in PULLS:
        out += handle(skin, a, b)
    x = SIDE_R.shoot(skin, (-.0510, .8510))[0].x
    out.append(turned([(-.004, .0125), (.0020, .0120), (.0030, .0100), (.0026, 0)], 12, TIRE, (x, -.0510, .8510), (1, 0, 0)))
    # The pins that hold the bumpers.
    return [o for o in out if o]


def handle(skin, a, b):
    """A black flap that covers the upper half of a hollow in the door."""
    x = max(SIDE_R.shoot(skin, (y, .9900))[0].x for y in (a, b))
    lean = SIDE_R.shoot(skin, ((a + b) / 2, .9900))[0].x - SIDE_R.shoot(skin, ((a + b) / 2, .9300))[0].x
    o = badges.marked(1)(box)((x - lean / 2 + .0030, (a + b) / 2, .9600), (.0200, b - a, .0500), TRIM, .0040, 2, rot=(0, math.atan2(lean, .06), 0))
    return [o]


def flap_of_tank(skin):
    """The lid over the filler, on the right only."""
    line = rounded([(-1.3030, .8780), (-1.1250, .8780), (-1.1250, .9920), (-1.3030, .9920)], .020, 4)
    return [badges.marked(1)(laid)(skin, SIDE_R, [Vector(p) for p in line], .0045, TIRE, .0026, True)]


@badges.emblem
def espace(place):
    """Bright letters on a black edge."""
    return badges.shadowed(place, "Espace", .0380, .1380, RIM, .055)


def names(skin):
    """The version on the shoulder behind the last window: outlined letters, made once for each side, because a mirror would write backwards."""
    out = []
    for frame in (SIDE_R, SIDE_L):
        place = badges.spot(skin, frame, (-1.8420, 1.0310))
        out += [badges.word(place, "2000 TSE", .0300, SECOND, .1800, 0, .0014, bold=.060)]
        out += [badges.word(badges.Place(place(0, 0, .0012), place.out, place.up), "2000 TSE", .0300, PAINT, .1800, 0, .0012, bold=-.035)]
    return out


def solid_of(rows, material, angle=40):
    """A closed body from rings of points."""
    n = len(rows[0])
    vs = [tuple(v) for row in rows for v in row]
    fs = [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(len(rows) - 1) for j in range(n)] + [tuple(range(n)), tuple((len(rows) - 1) * n + j for j in range(n))]
    o = mesh(vs, fs, [material] * len(fs))
    bm = bmesh.new()
    bm.from_mesh(o.data)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(o.data)
    bm.free()
    finish(o, angle)
    return o


def mirrors(skin):
    """Large square mirrors on a black foot in the corner of the front window."""
    rows = []
    for x, y, z, d, h, r in ((.8080, .7700, 1.1300, .0300, .0560, .3), (.8300, .7560, 1.1420, .0500, .0880, .6), (.8560, .7440, 1.1500, .0780, .1080, 1), (.9200, .7300, 1.1520, .0920, .1160, 1), (.9950, .7080, 1.1520, .0880, .1120, 1), (1.0260, .6960, 1.1510, .0700, .1000, .9), (1.0360, .6900, 1.1500, .0420, .0740, .5)):
        ring_ = rounded([(-d / 2, -h / 2), (d / 2, -h / 2 + .010), (d / 2, h / 2 - .010), (-d / 2, h / 2)], .020 * r, 2)
        rows.append([Vector((x, y + p.x, z + p.y)) for p in ring_])
    out = [solid_of(rows, TRIM), box((.9400, .6800, 1.1520), (.1480, .0040, .0900), REFLECTOR, .001, 1, rot=(0, 0, -.13))]
    foot = [(.8000, 1.0700), (.6600, 1.0700), (.6900, 1.1450), (.7560, 1.1720)]
    out.append(patch("foot", skin, SIDE_R, foot, TRIM, .0080))
    return both([o for o in out if o])


# --- Bonnet, roof and hatch ------------------------------------------------------------------

def lid(skin):
    """The bonnet's joints, the vents, the wipers and the nozzles."""
    joint = badges.marked(1)(laid)
    out = [joint(skin, FROM_TOP, [Vector(SCREEN.between(1, x)) for x in np.linspace(-.7450, .7450, 31)], .0060, TIRE, .0028, step=.012, tol=.0002)]
    side = [(.7150, 1.5950), (.7150, 1.7500), (.7150, 1.8800), (.7145, 1.9600), (.7130, 2.0180)]
    out += both([joint(skin, FROM_TOP, smooth_line([Vector(p) for p in side], 3), .0060, TIRE, .0028, step=.012, tol=.0002)])
    for x in (-.2790, .2790):
        at_, nor, _ = FROM_TOP.shoot(skin, (x, 1.6300))
        out.append(box(at_ + nor * .004, (.0220, .0160, .0100), TIRE, .003, 1))
    # The vents, on the right only: two fields of two slots each.
    for x0, x1 in ((.0360, .2290), (.2430, .4360)):
        for t in (.30, .62):
            line = [Vector(SCREEN.between(t, x)) for x in np.linspace(x0, x1, 6)]
            out.append(laid(skin, FROM_TOP, line, .0130, TIRE, .0016))
    out += wipers(skin)
    # The aerial, right behind the screen.
    at_, nor, _ = FROM_TOP.shoot(skin, (0, .7300))
    out += [turned([(-.004, .0200), (.010, .0180), (.022, .0100), (.024, 0)], 12, TIRE, at_, nor), tube([at_ + Vector((0, 0, .015)), at_ + Vector((0, -.4500, .2600))], .0022, TIRE, 5)]
    return [o for o in out if o]


def on_screen(x, t):
    """A point on the glass: t = 0 at its foot, 1 at its head."""
    a, b = Vector((x, SCREEN.y(1, x), SCREEN.z(1, x))), Vector((x, SCREEN.y(0, x), SCREEN.z(0, x)))
    return a.lerp(b, t)


def wipers(skin):
    """One turns in the middle and one at the left end: both rest along the foot of the glass."""
    out = []
    for (x, y), side, elbow, ends in (((-.0540, 1.6130), 1, .3200, (.0600, .6500)), ((-.6450, 1.5380), 1, -.3000, (-.5600, .0100))):
        at_, nor, _ = FROM_TOP.shoot(skin, (x, y))
        out.append(turned([(-.006, .0170), (.022, .0160), (.030, .0120), (.032, 0)], 12, TIRE, at_, nor))
        out.append(tube([at_ + nor * .024, on_screen((x + elbow) / 2, .035) + Vector((0, 0, .030)), on_screen(elbow, .085) + Vector((0, 0, .022))], .0065, TIRE, 6))
        out.append(tube([on_screen(u, .045 + .055 * math.sin(math.pi * (u - ends[0]) / (ends[1] - ends[0]))) + Vector((0, 0, .0120)) for u in np.linspace(*ends, 9)], .0065, TIRE, 5))
    return out


def roof(skin):
    """The dark grooves between the roof and the sides, and the joint before the hatch."""
    out = both([badges.marked(1)(laid)(skin, FROM_TOP, smooth_line([Vector(p) for p in ((.6300, -1.7150), (.6330, -1.2000), (.6340, -.6000), (.6330, 0), (.6300, .3500), (.6260, .5200))], 4), .0110, TIRE, .0026, tol=.0002)])
    end = .6480
    out.append(badges.marked(1)(laid)(skin, FROM_TOP, [Vector((x, -1.7150)) for x in np.linspace(-end, end, 25)], .0060, TIRE, .0028, step=.012, tol=.0002))
    at_, nor, _ = FROM_TOP.shoot(skin, (0, -1.8100))
    out.append(box(at_ + nor * .006, (.0200, .0260, .0140), TIRE, .003, 1))
    return [o for o in out if o]


def hatch(skin):
    """Its joint down both corners, over the lamps and along their inner sides, the crease, the handle and the wiper."""
    joint = badges.marked(1)(laid)
    line = [(.6440, 1.5700), (.6670, 1.5000), (.7230, 1.3500), (.7720, 1.2000), (.8120, 1.0700)] + bend((.8130, .9900), (.8130, .9630), (.7900, .9630), .012, 3) + bend((.6950, .9630), (.6700, .9630), (.6700, .9400), .010, 3) + [(.6660, .7800), (.6620, .6460)]
    out = both([joint(skin, FROM_BACK, [Vector(p) for p in line], .0060, TIRE, .0028, step=.012, tol=.0002),
                joint(skin, FROM_BACK, [(.2600, .8150), (.4500, .8150), (.6580, .8150)], .0045, TIRE, .0024)])
    # The handle: a black field with a hollow, and the lock beside it.
    out += [box((0, -2.0530, .8740), (.1600, .0200, .0660), TRIM, .0050, 2), box((-.0150, -2.0632, .8780), (.1000, .0040, .0340), TIRE, .001, 1), turned([(0, .0090), (.0030, .0085), (.0030, 0)], 10, STEEL, (.0580, -2.0630, .8720), (0, -1, 0))]
    at_, nor, _ = FROM_BACK.shoot(skin, (0, .9970))
    out.append(turned([(-.004, .0190), (.018, .0180), (.026, .0140), (.028, 0)], 12, TIRE, at_, nor))
    way = lambda x, z, d: Vector((x, REAR + LEAN_B(z) + BOW_B(abs(x) / HALF_B(z)) - d, z))
    out.append(tube([at_ + nor * .022, way(-.1200, 1.0700, .034), way(-.3000, 1.1250, .022)], .0060, TIRE, 6))
    out.append(tube([way(x, 1.1000 + (-.05 - x) * .115, .0140) for x in np.linspace(-.0800, -.5400, 7)], .0060, TIRE, 5))
    return [o for o in out if o]


# --- Nose ------------------------------------------------------------------------------------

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


LAMP_AT = [(.4640, .6360), (.7080, .6380), (.7100, .7960), (.4520, .7950)]


def headlamps():
    """A square lamp with a pale border, a deep bowl and the lines of the pressed glass; a clear strip beside it and the amber flasher around the corner."""
    out = []
    at = lambda x, z, d: FACE(FACE.of_x(x), z, d)
    frame = rounded(LAMP_AT, .010, 3)
    edge = [Vector(p) for p in badges.grown(frame, -.0080)]
    rows = [[at(*a, -.020), at(*a, .0010), at(*a.lerp(b, .25), .0032), at(*a.lerp(b, .80), .0030), at(*b, .0002)] for a, b in zip(frame + frame[:1], edge + edge[:1])]
    border = badges.marked(1)(sheet)(rows, PRESSED, (0, -1, 0))
    finish(border, 30)
    out += [border] + reflector(at, edge, Vector((.5800, .7180)), (.096, .076))
    a, b, c, d = [Vector(p) for p in LAMP_AT]
    glass = lambda u, z, e: at(u, z, e + .0030)
    for t in np.linspace(.07, .93, 26):
        low_, high_ = a.lerp(b, t), d.lerp(c, t)
        out.append(hair(glass, [low_.lerp(high_, v) for v in (.08, .36, .66)], .0014))
    for v in (.36, .66):
        out.append(hair(glass, [a.lerp(d, v).lerp(b.lerp(c, v), t) for t in np.linspace(.06, .94, 6)], .0016))
    u = FACE.of_x
    clear = [(u(.7200), .6370), (u(.7460), .6370), (u(.7480), .7960), (u(.7220), .7960)]
    out.append(dimmed(cell(FACE, clear, PRESSED, .0040, 3, .0016), .55))
    end = FACE.of_y(1.9520)
    amber = [(u(.7540), .6300), (end + .0350, .6280), (end, .7950), (u(.7560), .7950)]
    out.append(dimmed(cell(FACE, amber, AMBER, .0045, 10, .0020, (-.4, -.9, 0)), .80))
    # The dark bed of all three.
    rows = [[FACE(q, z, d) for z, d in ((.6200, -.006), (.6230, .0022), (.6400, .0022), (.6410, -.006))] for q in np.linspace(u(.4520), end + .0350, 14)]
    under = sheet(rows, TIRE, (-.4, -.9, 0))
    finish(under, 30)
    out.append(under)
    return out


def slats(parts):
    """Three painted slats between the lamps, and the black rhomb across the middle one."""
    end = lambda z: .4440 + (.7950 - z) * .080
    at = lambda x, z, d: FACE(math.copysign(FACE.of_x(abs(x)), x), z, d)
    ts = (-1, -.8, -.6, -.4, -.2, 0, .2, .4, .6, .8, 1)
    for low_, high_ in ((.7480, .7860), (.6960, .7360), (.6400, .6840)):
        m = low_ + (high_ - low_) * .45
        rows = [[at(end(z) * t, z, d) for z, d in ((high_, -.050), (high_, -.0220), (high_ - .0030, -.0180), (m + .0040, -.0010), (m - .0020, .0004), (low_ + .0040, -.0050), (low_, -.0090), (low_ + .0010, -.050))] for t in ts]
        o = sheet(rows, PAINT, (0, -1, 0))
        finish(o, 25)
        parts.append(o)
        # Their ends are closed, or one looks into them beside the lamps.
        for k in (0, -1):
            cap = mesh([tuple(v) for v in rows[k]], [tuple(range(len(rows[k])))], [PAINT])
            if (cap.data.polygons[0].normal.x > 0) != (k == -1):
                cap.data.flip_normals()
            parts.append(cap)
    place = badges.Place(FACE(0, .7100, .0040), Vector((0, 1, -.05)).normalized(), Vector((0, .05, 1)).normalized())
    parts += badges.lozenge(place, .0640, TRIM, TIRE, .0100)


# --- Tail ------------------------------------------------------------------------------------

def rear_lamp():
    """Red, amber, white and red one above the other, with a reflector in the lowest field."""
    way, back = TAILWAY, (0, 1, 0)
    inner, outer = way.of_x(.6800), lambda z: way.of_x(.8190)
    out = []
    n = lambda z0, z1: [(inner, z0), (outer(z0), z0), (outer(z1), z1), (inner, z1)]
    for z0, z1, material, light in ((.8715, .9520, TAIL, .55), (.8215, .8705, AMBER, .55), (.7785, .8205, PRESSED, 1), (.6840, .7775, TAIL, .55)):
        # Each field is simplified by itself from 16 m on, or the dark bed comes through the white one.
        o = badges.marked(1)(cell)(way, n(z0, z1), material, .0105, 7, .0006, back, (.03, .5, .97))
        out.append(dimmed(o, light) if light < 1 else o)
    out += [hair(lambda u, z, d: way(u, z, .0118), [(u, .7810), (u, .8180)], .0011) for u in np.linspace(inner + .006, outer(.8) - .008, 20)]
    out += [dimmed(hair(lambda u, z, d: way(u, z, .0118), [(u, .8240), (u, .8680)], .0014), .40) for u in np.linspace(inner + .008, outer(.85) - .008, 14)]
    out.append(dimmed(cell(way, [(way.of_x(.6930), .7000), (way.of_x(.7900), .7000), (way.of_x(.7900), .7360), (way.of_x(.6930), .7360)], AMBER, .0130, 3, .0002, back, (.05, .95)), .40))
    # The dark bed, and below it the painted step.
    us = np.linspace(inner - .010, outer(.8) + .006, 8)
    o = sheet([[way(u, z, d) for z, d in ((.6750, -.004), (.6760, .0050), (.7600, .0050), (.8600, .0050), (.9590, .0050), (.9600, -.004))] for u in us], TIRE, back)
    finish(o, 30)
    out.append(o)
    return out


def rear(parts, skin):
    parts += both(rear_lamp())
    x, z0, z1 = PLATE_HOLLOW
    *board, text = number_plate(Vector((0, REAR + .0080, .7300)), True, TRIM, PLATE, (.4900, .1050), label=PLATE_TEXT)
    parts += board + badges.marked(2)(lambda: [text])()
    parts += both([box((.1300, REAR + .0040, .7880), (.0720, .0260, .0120), TRIM, .002, 1)])
    parts += espace(badges.spot(skin, FROM_BACK, (.5530, .8760)))


# --- Bumpers ---------------------------------------------------------------------------------

BEAM_F = [(.8480, 1.5800), (.8475, 1.7000), (.8440, 1.8200), (.8350, 1.9250), (.8180, 1.9900), (.7880, 2.0320), (.7400, 2.0560), (.6000, 2.0900), (.4500, 2.1160), (.3000, 2.1370), (.1500, 2.1510), (0, 2.1550)]
CORE_F = [(.7480, 1.5800), (.7475, 1.6980), (.7440, 1.8120), (.7370, 1.8980), (.7280, 1.9380), (.7130, 1.9560), (.6900, 1.9680), (.5750, 1.9930), (.4320, 2.0180), (.2880, 2.0380), (.1440, 2.0510), (0, 2.0550)]
BEAM_B = [(.8620, -1.5600), (.8600, -1.7000), (.8540, -1.8300), (.8420, -1.9300), (.8200, -2.0030), (.7880, -2.0470), (.7400, -2.0670), (.6960, -2.0750), (.6740, -2.0780), (.4500, -2.0920), (.2200, -2.0990), (0, -2.1000)]
CORE_B = [(.7620, -1.5600), (.7600, -1.6980), (.7540, -1.8220), (.7430, -1.9080), (.7300, -1.9500), (.7120, -1.9660), (.6900, -1.9720), (.6810, -1.9760), (.6640, -1.9785), (.4430, -1.9920), (.2170, -1.9990), (0, -2.0000)]
# (height, how far inside the plan) for the end of the car and for its side; behind, the middle lies deeper between two shelves.
END_F = [(.6340, .1000), (.6300, .0700), (.6160, .0360), (.6010, .0110), (.5900, .0020), (.5750, 0), (.5000, .0110), (.4400, .0420), (.4000, .0760), (.3820, .0950), (.3800, .1300)]
SIDE_F = [(.6300, .0550), (.6270, .0240), (.6190, .0080), (.6090, .0015), (.5980, 0), (.5800, .0010), (.5000, .0160), (.4300, .0430), (.3800, .0720), (.3500, .0900), (.3480, .1300)]
END_B = [(.6400, .0650), (.6370, .0420), (.6240, .0200), (.6080, .0050), (.5960, .0004), (.5800, 0), (.5000, .0070), (.4900, .0085), (.4600, .0220), (.4300, .0420), (.4000, .0700), (.3780, .1000), (.3760, .1400)]
MID_B = [(.6370, .0850), (.6350, .0560), (.6300, .0500), (.6060, .0380), (.5980, .0360), (.5940, .0400), (.5060, .0560), (.4990, .0480), (.4900, .0060), (.4780, 0), (.4300, .0240), (.3860, .0800), (.3840, .1400)]
SIDE_B = [(.6330, .0550), (.6300, .0240), (.6200, .0080), (.6090, .0015), (.5980, 0), (.5800, .0010), (.5200, .0130), (.4900, .0220), (.4600, .0330), (.4300, .0460), (.3950, .0640), (.3560, .0840), (.3540, .1300)]


def bumper(front, level=None):
    """The painted skin around an end of the car from one wheel arch to the other, whose ends follow the arches."""
    half, core, end, side = (BEAM_F, CORE_F, END_F, SIDE_F) if front else (BEAM_B, CORE_B, END_B, SIDE_B)
    middle = MID_B
    if level:
        keep = (0, 3, 5, 6, 8, 11) if front else (0, 3, 5, 7, 8, 11)
        pick = ((0, 4, 6, 9, 10) if front else (0, 4, 6, 11, 12)) if level == "far" else ((0, 4, 10) if front else (0, 5, 12))
        half, core, end, side, middle = [half[i] for i in keep], [core[i] for i in keep], [end[i] for i in pick], [side[i] for i in pick], [middle[i] for i in pick]

    def shape(p, i, count):
        a = abs(p.x)
        k = smooth(.8250, .7300, a)
        last = middle if not front and a < .686 else end
        ps = [(za + (zb - za) * k, da + (db - da) * k) for (za, da), (zb, db) in zip(side, last)]
        if front:       # its lower edge falls from the corner to the wheel
            deep = (.50 - float(np.interp(p.y, (1.66, 1.83, 1.95), (.330, .364, .380)))) / (.50 - ps[-2][0])
            ps = [(z if z > .50 else .50 - (.50 - z) * deep, d) for z, d in ps]
        return ps
    n = 0 if level else 2
    o = wrap(plan(half, n), shape, SECOND, inner=plan(core, n))
    # Both ends run down along the arch: the lower they are, the further they lie from the wheel.
    for v in o.data.vertices:
        y = abs(v.co.y)
        v.co.y += math.copysign(max(.615 - v.co.z, 0) * .46 * (1 - smooth(1.56, 1.92, y)), v.co.y)
    if not level:
        finish(o, 32)
    return o


def bumpers(parts, skin):
    parts += [bumper(True), bumper(False)]
    # The dark gap between each bumper and the body.
    for front, half, core in ((True, BEAM_F, CORE_F), (False, BEAM_B, CORE_B)):
        o = wrap(plan(half, 1), [(.6420, .0400), (.6420, .0800), (.6100, .0800), (.6100, .0400)], TIRE, inner=plan(core, 1))
        parts.append(o)
    # The number plate in its hollow, with the shades of the hollow above and beside it.
    parts.append(box((0, 2.1450, .4970), (.5300, .0240, .1160), TIRE, .003, 1))
    *board, text = number_plate(Vector((0, 2.1590, .4960)), False, TRIM, PLATE, (.4900, .1000), label=PLATE_TEXT)
    parts += board + badges.marked(2)(lambda: [text])()
    # The spoiler below it, with the lamps for fog: an upright face below a shelf that goes back under the bumper, and a strip of rubber along its foot.
    half = [(.7980, 1.7050), (.8040, 1.8000), (.8020, 1.8900), (.7850, 1.9440), (.7500, 1.9760), (.7000, 1.9930), (.6000, 2.0210), (.4000, 2.0800), (.2000, 2.1150), (0, 2.1280)]
    core = [(.6980, 1.7050), (.7040, 1.7930), (.7030, 1.8550), (.6990, 1.8780), (.6900, 1.8960), (.6700, 1.9000), (.5750, 1.9250), (.3740, 1.9840), (.1880, 2.0160), (0, 2.0280)]
    drop = lambda x: float(np.interp(x, (0, .40, .60, .72, .80), (.2820, .2700, .2560, .2620, .2840)))
    ridge = lambda x: float(np.interp(x, (0, .36, .63, .70, .80), (.3750, .3720, .3570, .3420, .3360)))
    shape = lambda p, i, n: [(ridge(abs(p.x)) + .0120, .0850), (ridge(abs(p.x)) + .0040, .0140), (ridge(abs(p.x)) - .0020, .0090), (drop(abs(p.x)) + .0140, .0015), (drop(abs(p.x)) + .0100, .0005), (drop(abs(p.x)), .0040), (drop(abs(p.x)), .0850)]
    o = wrap(plan(half, 2), shape, SECOND, inner=plan(core, 2), bands={3: TIRE, 4: TIRE, 5: TIRE})
    finish(o, 32)
    parts.append(o)
    # What one sees through the slit between the two.
    parts.append(wrap(plan(BEAM_F, 1), [(.4600, .0980), (.4600, .1150), (.3200, .1150), (.3200, .0980)], TIRE, inner=plan(CORE_F, 1)))
    parts += both(fog_lamp())
    for y, x, z in ((1.7000, .8330, .5340), (-1.7130, .8480, .5440)):
        parts += both([turned([(-.010, .0085), (.0030, .0080), (.0045, .0050), (.0050, 0)], 8, TIRE, (x, y, z), (1, 0, 0))])


def fog_lamp():
    """A yellow lamp in a dark opening of the spoiler: a pale edge around ribbed glass."""
    x0, x1, z0, z1 = .4660, .5940, .2840, .3730
    front = lambda x: float(np.interp(x, (.40, .60), (2.078, 2.021))) + .004
    at = lambda x, z, d: Vector((x + d * .27, front(x) + d - .020 * (z - z0) / (z1 - z0), z))
    out = []
    ring_ = [Vector(p) for p in rounded(box_of(x0, x1, z0, z1), .012, 3)]
    inner = [Vector(p) for p in badges.grown(ring_, -.0070)]
    for material, a, b, d in ((TIRE, badges.grown(ring_, .0140), ring_, .0010), (RIM, ring_, inner, .0050)):
        a, b = [Vector(p) for p in a], [Vector(p) for p in b]
        o = badges.marked(1)(sheet)([[at(*p, -.040), at(*p, d), at(*q, d), at(*q, -.004)] for p, q in zip(a + a[:1], b + b[:1])], material, (0, -1, 0))
        finish(o, 30)
        out.append(o)
    x0, x1, z0_, z1_ = x0 + .006, x1 - .006, z0 + .006, z1 - .006
    face = lambda u, z, e: at(u, z, .0040 + .0040 * (1 - ((2 * z - z0_ - z1_) / (z1_ - z0_)) ** 2) + e)
    o = sheet([[face(u, z, 0) for z in np.linspace(z0_, z1_, 6)] for u in np.linspace(x0, x1, 5)], YELLOW, (0, -1, 0))
    finish(o, 40)
    out.append(o)
    # Upright flutes: with the green between them the glass is lemon and not the gold of an emblem.
    for i, u in enumerate(np.linspace(x0 + .004, x1 - .004, 24)):
        flute = hair(lambda p, z, e: face(p, z, .0012), [(u, z) for z in np.linspace(z0_ + .003, z1_ - .003, 5)], .0017)
        flute.data.materials[0] = mat(LIME if i % 2 else PRESSED)
        out.append(flute)
    return out


def underneath(parts):
    """Engine and gearbox, the axles, the floor, the tank, and the silencer with its pipe on the left."""
    parts += [box((0, 1.480, .330), (.92, .60, .18), TIRE, .03, 1), box((0, 1.29, .285), (1.20, .10, .06), TIRE, .02, 1), box((0, 0, .335), (1.50, 1.75, .050), TIRE, .02, 1), tube([(-.66, -1.29, .300), (.66, -1.29, .300)], .0350, TIRE, 10),
              box((0, -.74, .300), (.80, .46, .13), TIRE, .03, 1), box((0, -1.75, .400), (1.30, .40, .10), TIRE, .03, 1)]
    parts.append(tube([(-.1000, 1.10, .2500), (-.1000, -.45, .2500), (-.4700, -.60, .2700), (-.4800, -1.00, .3000)], .0220, STEEL, 8))
    parts.append(tube([(-.4300, -1.5600, .3300), (-.4300, -1.9000, .3300)], .0700, TRIM, 14))
    pipe = [Vector(q) for q in ((-.5000, -1.8600, .3200), (-.5600, -1.9200, .3100), (-.5900, -1.9800, .3060), (-.6050, -2.0600, .3000))]
    parts += [badges.marked(1)(tube)(smooth_line(pipe, 2), .0260, STEEL, 14), turned([(.0010, .0252), (.0014, .0225), (.0008, 0)], 14, TIRE, pipe[-1], (pipe[-1] - pipe[-2]).normalized())]


def interior(parts):
    """Three rows of single seats, the deep dashboard and the wheel."""
    x, y, z = SEAT_AT
    for (dx, dy, dz) in ((0, 0, 0), (-.020, -.900, .010), (-.075, -1.560, .020)):
        row = []
        seats(row, (x + dx, y + dy, z + dz), 5)
        parts += row[:10]
        for o in row[10:]:
            bpy.data.objects.remove(o)
        # The box that each seat stands on.
        parts += both([box((x + dx, y + dy + .02, (z + dz + .22) / 2), (.42, .40, z + dz - .42), CABIN, .02, 1)])
    steering(parts, SEAT_AT, [math.pi / 2 + a for a in (-1.20, 1.20, math.pi - .55, math.pi + .55)])
    foot, high = .900, 1.040
    parts += [box((0, foot + .22, high - .115), (1.500, .44, .20), CABIN, .040, 3), box((0, 1.38, high - .010), (1.440, .52, .030), CABIN, .008, 1), box((-x, foot + .02, high + .020), (.470, .24, .090), TRIM, .026, 3),
              box((-x, foot - .102, high + .018), (.411, .006, .058), INK, .004, 1), box((0, foot + .02, high - .34), (.26, .30, .42), CABIN, .020, 2), box((0, foot - .140, high - .30), (.22, .006, .13), TRIM, .004, 1)]
    for i in range(3):
        parts.append(turned([(0, .036), (.003, .036), (.004, .030), (.002, 0)], 18, RIM if i == 1 else TRIM, (-x + (i - 1) * .125, foot - .104, high + .018), (0, -1, 0)))
    parts += [tube([(0, .46, .400), (0, .40, .660)], .009, RIM), turned([(-.021, .014), (-.012, .025), (.013, .024), (.023, 0)], 14, TRIM, (0, .40, .660), (0, -.26, 1))]
    CAR.beside_wheels(parts)
    parts += looking_glass(.700, 1.500, (0, 1.575))


def wheel():
    """Light alloy: four long windows at the rim, a round hole between each two of them, and four nuts, each in a hollow of its own."""
    t = .0975
    tire = [(.0760, .204), (.0940, .224), (t, .250), (.0930, .272), (.0800, .2880), (.0480, RADIUS)]
    parts = [spin([(x, r, TIRE if i else None) for i, (x, r) in enumerate(tire + [(-x, r) for x, r in tire[:0:-1]] + [(.003 - tire[0][0], tire[0][1] - .006)])], 30)]
    parts.append(spin([(.0540, .1660, None), (.0580, .1740, RIM), (.0660, .1830, RIM), (.0800, .1890, RIM), (.0850, .2030, RIM), (.0700, .2070, RIM), (-.0700, .2070, TRIM), (-.0700, 0, TRIM)], 32))
    # The disc: rings of points, four times a window, a bridge, a hole's field and a bridge.
    turns = []
    for i in range(4):
        a = math.tau * (i / 4)
        turns += [(a - .37, 1), (a - .12, 1), (a + .12, 1), (a + .37, 0), (a + math.pi / 4, 0)]
    rs = ((0, .0720), (.045, .0730), (.092, .0710), (.1290, .0680), (.1580, .0610), (.1670, .0550))
    verts, faces, mats = [], [], []
    for a, _ in turns:
        verts += [polar(x, r, a) for r, x in rs]
    m, count = len(rs), len(turns)
    for i in range(count):
        j = (i + 1) % count
        for q in range(m - 1):
            faces.append((i * m + q, i * m + q + 1, j * m + q + 1, j * m + q) if q else (i * m, i * m + 1, j * m + 1))
            mats.append(TIRE if q == 3 and turns[i][1] else RIM)
    disc = mesh(verts, faces, mats)
    if sum(p.normal.x * p.area for p in disc.data.polygons) < 0:
        disc.data.flip_normals()
    parts.append(disc)

    def spot_(r, a, size, x, material, n=8, tall=None):
        """A small round thing on the disc: a dark hole, or a cone."""
        c = Vector(polar(x, r, a))
        ring_ = [c + Vector((0, math.cos(b) * size, math.sin(b) * size)) for b in np.linspace(0, math.tau, n, False)]
        o = mesh([tuple(c + Vector((tall or 0, 0, 0)))] + [tuple(p) for p in ring_], [(0, 1 + k, 1 + (k + 1) % n) for k in range(n)], [material] * n)
        if sum(p.normal.x for p in o.data.polygons) < 0:
            o.data.flip_normals()
        return o
    for i in range(4):
        a = math.tau * i / 4
        parts.append(spot_(.1270, a + math.pi / 4, .0195, .0692, TIRE, 10))
        parts += [spot_(.0640, a + .18, .0215, .0738, STEEL, 10), spot_(.0640, a + .18, .0095, .0744, CHROME, 6, .0070)]
    for o in parts:
        finish(o, 30)
    return join("wheel", parts)


# --- From afar -------------------------------------------------------------------------------

def traffic(level):
    far = level == "far"
    stations = [REAR, -1.98, -1.62, -1.20, -.40, .45, 1.85, 2.03, FRONT] if far else [REAR, -1.62, -.40, .45, 1.90, FRONT]
    parts, hull = CAR.light(level, stations)
    blacken(hull, lambda c, n, z: z < SILL + .008 or (c.z > limit(c.y) and c.y < SCREEN.y(1, c.x) + .01), SECOND)
    parts.append(decal(hull, FROM_FRONT, box_of(-.450, .450, .640, .790), TIRE, .008))
    for low_, high_ in (((.7480, .7860), (.6960, .7360), (.6440, .6840)) if far else ((.6480, .7780),)):
        parts.append(decal(hull, FROM_FRONT, box_of(-.446, .446, low_, high_), PAINT, .012))
    right = [decal(hull, FROM_FRONT, [(.455, .640), (.750, .640), (.750, .792), (.455, .792)], LAMP, .010), decal(hull, FROM_FRONT, [(.756, .640), (.806, .640), (.812, .792), (.756, .792)], AMBER, .012), decal(hull, FROM_BACK, box_of(.680, .812, .684, .952), TAIL, .010)]
    if far:
        right.append(decal(hull, FROM_BACK, box_of(.680, .812, .778, .820), PRESSED, .013))
        parts += both([box((.945, .720, 1.152), (.180, .090, .110), TRIM)])
    parts += both([o for o in right if o])
    parts = [o for o in parts if o] + [bumper(True, level), bumper(False, level), box((0, 2.158, .496), (.49, .012, .100), TRIM), box((0, -2.055, .730), (.49, .012, .105), TRIM)]
    if far:
        o = wrap(mirror_x([(.812, 1.750), (.790, 1.965), (.600, 2.021), (.300, 2.100), (0, 2.128)]), [(.400, .06), (.270, 0), (.270, .10)], SECOND)
        parts.append(o)
    return parts


def bright(p):
    """The hollows below the handles and around the number plate are lit by their own walls."""
    if abs(p.x) > .82 and .880 < p.z < .97 and (-.13 < p.y < .06 or -1.04 < p.y < -.85):
        return .62
    if p.y < REAR + .04 and abs(p.x) < .27 and .66 < p.z < .80:
        return .60
    if p.y > 2.02 and abs(p.x) < .49 and .63 < p.z < .80:
        return .50
    return 0


def build():
    parts, panes = [], []
    skin = shell(parts, panes)
    whole = Skin(parts[0])
    parts += both(sides(skin)) + flap_of_tank(skin) + names(skin) + mirrors(skin) + lid(skin) + roof(skin) + hatch(skin)
    parts += both(headlamps())
    slats(parts)
    rear(parts, skin)
    bumpers(parts, whole)
    underneath(parts)
    interior(parts)
    inside = sum(p.area for o in parts for p in o.data.polygons if o.data.materials[p.material_index].name == mat(CABIN).name)
    print("CABIN", round(inside, 2))
    return done(parts, panes, wheel())


if __name__ == "__main__":
    run(Spec("espace", AXLE, RADIUS, .195, TRACK, .190, lambda p: True, lift=.014, far_only=traffic, disc=RIM, far_glass=False, bright=bright), build)
