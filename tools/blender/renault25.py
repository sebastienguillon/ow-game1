"""Renault 25 V6 Injection of 1984, the first series. Run as in carkit.py.

Measured in photos of three cars at once. What makes the shape: a long low bonnet with a soft crease on each side that points at the lamps; wide lamps in one mouth with a painted slat over a
narrow grille; a black band all around the car below the paint; bright lines around the doors' windows; and behind them a rear window that is bent around both corners, over a small lip on the hatch.
Heights are those of the drawing: `raised` lifts the finished body by `RIDE`.
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import badges
from audi80 import Way, laid, swept
from classic_wheels import mesh, polar, spin
from family import *
from talbot1308 import aerial, hair, reflector, swab

AXLE, TRACK, RADIUS = 1.3615, (.7485, .7305), .298
RIDE = .018   # the body stands this much higher on its wheels than it is drawn
FRONT, REAR = 2.213, -2.250
SEAT_AT = (.370, .060, .480)
PLATE_TEXT = "8421 WB 75"

# How far both ends bend back towards the sides: the lip of the bonnet, the lower edge of the hatch, and the hollow for lamps and plate below it.
BOW_TOP = Curve((0, 0), (.15, .002), (.30, .015), (.394, .030), (.45, .043), (.58, .095), (.68, .145), (.757, .195), (.775, .214), (.80, .250))
BOW_TAIL = Curve((0, 0), (.30, .008), (.45, .022), (.55, .038), (.62, .051), (.66, .061), (.70, .076), (.72, .090), (.74, .115), (.755, .145), (.77, .180))
BOW_LOW = Curve((0, .064), (.34, .066), (.50, .070), (.60, .078), (.66, .087), (.70, .098), (.72, .106), (.74, .122), (.755, .148), (.77, .180))
LEAN_F = Curve((.28, .260), (.36, .160), (.45, .070), (.53, .030), (.576, .010), (.597, -.045), (.675, -.024), (.745, -.003), (.757, 0), (.80, .010), (.95, .020))
LEAN_B = Curve((.28, .280), (.36, .200), (.45, .120), (.53, .060), (.575, .020), (.597, .004), (.66, .001), (.745, 0), (.80, .006), (.866, .015), (1.0, .020))

# Heights in the middle of the car.
ROOF = Curve((-1.30, 1.312), (-1.21, 1.327), (-1.1, 1.335), (-.9, 1.346), (-.75, 1.355), (-.5, 1.363), (-.35, 1.366), (-.15, 1.363), (.05, 1.357), (.2, 1.351), (.30, 1.346), (.36, 1.343), (1.02, .950))
HOOD = Curve((1.00, .954), (1.15, .951), (1.30, .945), (1.50, .932), (1.70, .911), (1.90, .880), (2.03, .851), (2.09, .833), (2.14, .812), (2.18, .795), (2.203, .784), (FRONT, .776))
BOOT = Curve((REAR, .860), (-2.235, .867), (-2.20, .876), (-2.12, .893), (-2.08, .912), (-2.04, .927), (-2.0, .930), (-1.5, .930))
CREASE_X = Curve((1.00, .455), (1.16, .452), (1.40, .440), (1.70, .420), (2.00, .400), (2.20, .388))

# The flank along the car: its half width low on the doors, and the shoulder: the foot of the windows, or the edge beside the bonnet and the hatch.
WIDTH = Curve((-2.15, .750), (-2.10, .762), (-2.05, .7725), (-1.9, .790), (-1.67, .814), (-1.5, .827), (-1.3, .838), (-1.03, .8475), (-.6, .8625), (-.18, .872), (0, .874), (.4, .870), (.88, .859), (1.02, .853), (1.36, .842), (1.69, .821), (1.9, .795), (2.03, .772), (2.08, .757))
REST_X = Curve((-2.25, .655), (-2.18, .667), (-2.105, .687), (-2.0, .703), (-1.8, .722), (-1.6, .736), (-1.4, .750), (-1.2, .762), (-.9, .780), (-.2, .805), (.3, .8065), (.7, .8065), (.9, .803), (1.05, .797), (1.3, .790), (1.6, .783), (1.9, .761), (2.05, .738), (2.10, .725))
REST_Z = Curve((-2.25, .860), (-2.18, .868), (-2.08, .880), (-1.9, .886), (-1.6, .891), (-1.2, .893), (-.2, .8995), (.3, .897), (.6, .896), (.8, .903), (.9, .915), (1.0, .922), (1.05, .922), (1.3, .904), (1.6, .8745), (1.9, .8355), (2.03, .8140), (2.12, .795))
BELT_X = Curve((-1.80, .734), (-1.6, .745), (-1.2, .765), (-.9, .782), (-.25, .804), (.3, .806), (.8, .807), (1.0, .804))
BOTTOM = Curve((-2.25, .420), (-2.05, .380), (-1.9, .330), (-1.72, .260), (-1.62, .210), (1.63, .210), (1.75, .270), (1.9, .320), (2.2, .360))
EDGE = Curve((-1.75, .925), (-1.64, .945), (-1.60, .960), (-1.5, 1.040), (-1.4, 1.125), (-1.3, 1.205), (-1.2, 1.280), (-1.13, 1.318), (-1.0, 1.336), (-.5, 1.348), (.30, 1.340), (.9, 1.340))
BASE, BAND = .600, .503    # from here on up the flank leans in; and where the black band begins


def pane(y, z):
    """Half width in the plane of the side windows, which bulge a little."""
    h = z - .90
    return BELT_X(y) - .36 * h - .37 * h * abs(h)


def forward(s):
    return smooth(1.45, FRONT, s)


def aft(s):
    return smooth(-1.80, REAR, s)


def true(s):
    """Where the flank of a station lies along the car: both ends bend towards the middle."""
    return s - .165 * forward(s) + .155 * aft(s)


def upper(s):
    """The same at the shoulder, which lies further in, and where the stations beside the windscreen are bent."""
    return s - .183 * forward(s) + .065 * aft(s) - (SCREEN.swept(.79, s) if .2 < s < 1.4 else 0)


def wing(s):
    """0 beside the cabin, 1 along the bonnet, where the shoulder rolls over into the top."""
    return smooth(.88, 1.00, upper(s))


def boot(s):
    return smooth(-1.58, -1.70, s)


# How far the flank has come in at the share t of the way up to the shoulder.
SIDE_IN = Curve((0, 0), (.333, .058), (.533, .130), (.667, .210), (.767, .326), (.867, .536), (.933, .754), (1, 1))


def side_at(s, z):
    t = min(max((z - BASE) / (REST_Z(upper(s)) - BASE), 0), 1)
    return WIDTH(true(s)) + (REST_X(upper(s)) - WIDTH(true(s))) * SIDE_IN(t)


def level_at(z, fine=False):
    return Line(z, lambda s: side_at(s, z), 1, fine=fine)


def share(q, fine=False):
    z = lambda s: .757 + (REST_Z(upper(s)) - .757) * q
    return Line(z, lambda s: side_at(s, z(s)), 1, fine=fine)


def belt(s):
    """(x, z) of the foot of the windows' plane. Along bonnet and hatch it only lies further in, above the skin."""
    y, k = upper(s), max(wing(s), boot(s))
    z = REST_Z(y) + .007
    return Vector((pane(y, z) * (1 - k) + (REST_X(y) - .030) * k, z))


def up(q):
    def z(s):
        return belt(s).y + max(EDGE(upper(s)) - belt(s).y, .05) * q

    def x(s):
        k = max(wing(s), boot(s))
        return pane(upper(s), z(s)) * (1 - k) + (belt(s).x - .10 * q) * k
    return z, x


INWARDS = Curve((0, .060), (.060, .046), (.137, .037), (.330, .031), (.360, .029), (.400, .014), (.648, .006), (1, 0))


def low(t, n=1, fine=False):
    """The black band: at the share t of the way from the sill up to the paint. It has a step above the sill."""
    return Line(lambda s: BOTTOM(true(s)) * (1 - t) + BAND * t, lambda s: WIDTH(true(s)) - INWARDS(t), n, fine=fine)


LINES = [low(0), low(.060, 1, True), low(.137, 1, True), low(.330), low(.360, 1, True), low(.400), low(.648), Line(BAND, lambda s: WIDTH(true(s)), 1), Line(.576, lambda s: WIDTH(true(s)), 1, True), Line(.597, lambda s: WIDTH(true(s)), 1, True), level_at(.645), level_at(.69, True), level_at(.7385), level_at(.7445, True), level_at(.757),
         share(.25), share(.45, True), share(.62, True), share(.78), share(.90, True), Line(lambda s: REST_Z(upper(s)), lambda s: REST_X(upper(s)), 1, True),
         Line(lambda s: belt(s).y, lambda s: belt(s).x, 2), Line(*up(.40), 2), Line(*up(.75), 1), Line(*up(1), 1), Line(lambda s: up(1)[0](s) + .15, lambda s: up(1)[1](s) - .075, 1)]

SCREEN = Windscreen((.560, .285, 1.325, .080, .018), (.772, .875, .955, .145, -.005), (.795, 1.010, .142), ((.797, .957), (.594, 1.325)), .030, (.022, .045), reach=1.06)


class Bubble:
    """The rear window and its frame: a surface bent around both corners, measured as level curves. At each height it runs from the middle of the car (`MID`) to the side edge of the
    glass (`SIDE`, whose half width is `HALF`) and on around the corner, always along the same curve."""
    MID = [(.80, -2.300), (.86, -2.180), (.90, -2.100), (.928, -2.050), (.943, -2.020), (.994, -1.917), (1.098, -1.709), (1.1915, -1.502), (1.306, -1.274), (1.320, -1.236), (1.330, -1.200), (1.350, -1.090), (1.40, -.80)]
    SIDE = [(.80, -1.790), (.925, -1.630), (.94, -1.609), (1.03, -1.494), (1.12, -1.390), (1.21, -1.296), (1.28, -1.2235), (1.32, -1.180), (1.35, -1.135), (1.40, -1.05)]
    HALF = [(.80, .772), (.94, .706), (1.03, .662), (1.12, .618), (1.21, .576), (1.28, .544), (1.40, .490)]
    TURN = [(0, 0), (.10, .001), (.20, .004), (.42, .020), (.55, .045), (.65, .085), (.73, .145), (.79, .230), (.84, .345), (.88, .470), (.92, .630), (.96, .810), (1, 1), (1.05, 1.17), (1.10, 1.36), (1.20, 1.72), (1.50, 2.80)]

    def __init__(self):
        mid, side, half, turn = (Curve(*c) for c in (self.MID, self.SIDE, self.HALF, self.TURN))
        zs = np.linspace(.80, 1.40, 241)
        self.a, self.y = np.linspace(0, .84, 85), np.linspace(-2.32, -.80, 381)
        table = []
        for a in self.a:
            ys = np.array([mid(z) + (side(z) - mid(z)) * turn(a / half(z)) for z in zs])
            table.append(np.interp(self.y, np.maximum.accumulate(ys), zs))
        self.table = np.array(table)

    def __call__(self, a, y):
        i, j = min(a / .84 * 84, 83.999), min(max((y + 2.32) / 1.52 * 380, 0), 379.999)
        p, q = int(i), int(j)
        i, j, t = i - p, j - q, self.table
        return float((t[p, q] * (1 - j) + t[p, q + 1] * j) * (1 - i) + (t[p + 1, q] * (1 - j) + t[p + 1, q + 1] * j) * i)


GLASS = Bubble()


def highest(a, b, r=.008):
    """The higher of two surfaces with a small round between them."""
    d = max(r - abs(a - b), 0) / r
    return max(a, b) + d * d * r * .25


def top(x, s):
    a = min(abs(x), .84)
    if s > .62:      # the bonnet: almost flat between its creases, beyond them it falls to the edge of the wing
        y = s - forward(s) * BOW_TOP(a)
        r, wide, mid, rest = CREASE_X(y), REST_X(upper(s)), HOOD(s), REST_Z(upper(s))
        ridge = mid + (rest - mid) * .16
        nose = smooth(2.05, FRONT, s)
        if a < r:
            h = mid + (ridge - mid) * (a / r) ** 2
        else:
            t = (a - r) / (wide - r)
            h = ridge + (rest - ridge) * (t + .16 * t * (1 - t)) if t < 1 else rest - (t - 1) * .10
        # The front edge is level from lamp to lamp and rises a little at its corners.
        edge = mid + (rest - mid) * (a / wide) ** 7
        return h * (1 - nose) + edge * nose
    roof = ROOF(s) - (.066 + .020 * smooth(.20, -.30, s)) * a * a
    if s < -.95:
        y = s + aft(s) * BOW_TAIL(a)
        glass = GLASS(a, y)
        k = smooth(-1.86, -2.06, s)
        lid = BOOT(s) + (REST_Z(upper(s)) - BOOT(s)) * (smooth(.63, .735, a) * (1 - k) + min(a / REST_X(upper(s)), 1.1) ** 2 * k)
        return highest(-highest(-roof, -glass, .010), lid)
    return roof


def corner(s):
    front, back = smooth(.86, 1.05, s), smooth(-1.05, -1.20, s)
    tail = smooth(-1.60, -1.75, s)
    side = 1 - max(front, back)
    return .012 + .034 * side + .012 * back * (1 - tail), .012 + .016 * side + .004 * back


def warp(x, y, z):
    a = abs(x)
    k = smooth(.7385, .7445, z)
    return x, y - forward(y) * BOW_TOP(a) - smooth(1.78, FRONT, y) * LEAN_F(z) + aft(y) * (BOW_TAIL(a) * k + BOW_LOW(a) * (1 - k)) + smooth(REAR + .20, REAR, y) * LEAN_B(z), z


def across(s):
    """Columns of the top from the edge to the middle: close together where the rear window turns, or beside the crease of the bonnet."""
    if s < 1.0:
        return [0, .025, .05, .075, .10, .125, .15, .18, .21, .26, .32, .40, .49, .59, .72, .86, 1]
    x = COACH.flank(s)
    half = x(COACH.edge(s, x)) - corner(s)[0]
    c = min(max(1 - CREASE_X(upper(s)) / half, .25), .60)
    return [0, .015, .035, .065, .11, .17, .24, .31, c - .045, c - .018, c - .005, c + .010, c + .035, c + .10, c + .22, c + (1 - c) * .65, 1]


arc = 1 - np.sin(np.linspace(0, math.pi / 2, 9))
STATIONS = [*(REAR + .07 * arc), *np.linspace(-2.155, -1.70, 15), *np.linspace(-1.68, -1.00, 35), *np.linspace(-.94, .06, 11), *np.linspace(.12, 1.25, 22), *np.linspace(1.30, 2.06, 14), *(FRONT - .125 * (1 - np.sin(np.linspace(0, math.pi / 2, 12))))]
COACH = Coach(STATIONS, LINES, top, corner, across, warp, .005, .006, screen=SCREEN)
COACH.valley = "level"
COACH.cols = {None: ([.20, .42, .58, .70, .79, .86, .91, .945, .975, 1], [.14, .28, .40, .50, .59, .68, .76, .84, .90, .95, .98, 1]), "far": 0, "tiny": 0}
COACH.few = {"far": [0, .12, .34, .66, 1], "tiny": [0, .12, .30, .58, 1]}

ARCH_F = [(1.012, .205), (1.012, .320), (1.018, .430), (1.030, .500), (1.050, .570), (1.100, .640), (1.200, .695), (1.350, .718), (1.500, .695), (1.600, .645), (1.650, .590), (1.680, .530), (1.710, .470), (1.720, .400), (1.712, .290), (1.700, .205)]
ARCH_B = [(-1.000, .205), (-1.000, .300), (-1.020, .420), (-1.040, .490), (-1.080, .535), (-1.150, .575), (-1.250, .600), (-1.360, .610), (-1.450, .605), (-1.550, .585), (-1.620, .545), (-1.660, .500), (-1.700, .420), (-1.715, .330), (-1.720, .205)]
SWELL_F = [(1.012, .525), (1.022, .590), (1.060, .670), (1.150, .740), (1.250, .775), (1.360, .790), (1.500, .765), (1.600, .710), (1.670, .630), (1.705, .560), (1.715, .530)]     # the outer edge of the pressing over each arch
SWELL_B = [(-1.022, .505), (-1.050, .550), (-1.100, .620), (-1.220, .670), (-1.360, .680), (-1.500, .665), (-1.630, .600), (-1.680, .540), (-1.695, .510)]
FRONT_GLASS = [(.7850, .9170, .006), (.6200, 1.0400, .5), (.4000, 1.1790, .5), (.2350, 1.2760, .035), (.1700, 1.2985, .035), (.0500, 1.3010, .5), (-.2270, 1.3010, .010), (-.1510, .9170, .006)]
REAR_GLASS = [(-.2850, .9170, .006), (-.3150, 1.3010, .008), (-.8600, 1.2920, .008), (-.8700, .9170, .006)]
QUARTER_GLASS = [(-.8900, .9170, .006), (-.8810, 1.2900, .006), (-.8980, 1.2870, .016), (-1.0000, 1.1920, .5), (-1.1000, 1.0870, .5), (-1.1700, 1.0080, .030), (-1.1920, .9600, .030), (-1.1960, .9170, .006)]
BACKLIGHT = mirror_x([(0, 1.3080, .5), (.25, 1.3050, .5), (.520, 1.2850, .028), (.572, 1.2100, .5), (.660, 1.0300, .5), (.7060, .9380, .024), (.45, .9430, .5), (0, .9440, .5)])


def wider(path, d=.013):
    """The arch cut into the skin is a little larger than the opening: whatever the simplified versions make of its edge stays behind the lip."""
    a, b = min(p[0] for p in path), max(p[0] for p in path)
    c, r, top_ = (a + b) / 2, (b - a) / 2, max(p[1] for p in path)
    return [Vector((c + (p[0] - c) * (r + d) / r, p[1] + d * smooth(.25, top_, p[1]))) for p in path]


CAR = Family(COACH, (wider(ARCH_F), wider(ARCH_B)), [FRONT_GLASS, REAR_GLASS, QUARTER_GLASS], SCREEN.outline(), BACKLIGHT, (-1.800, .860, .225, (-.900, .620)), .44, None, (.012, .024, .024), (None, .0120, None), .008, .05, lips=(None, None), rubber=(TIRE, TIRE), under=-.95, even=4)


def raised(*objs):
    """Lifts what is finished to the height at which it stands on its wheels."""
    for o in objs:
        o.data.transform(o.matrix_world.inverted() @ Matrix.Translation((0, 0, RIDE)) @ o.matrix_world)
    return objs


FACE = Way([(0, FRONT), (.15, 2.211), (.30, 2.198), (.394, 2.183), (.45, 2.170), (.58, 2.118), (.68, 2.068), (.72, 2.044), (.745, 2.028), (.760, 2.014), (.769, 1.998), (.775, 1.978), (.781, 1.945)], 1, lambda z: .307 * (z - .750))
TAILWAY = Way([(x, REAR + BOW_LOW(x)) for x in (0, .20, .34, .50, .60, .66, .70, .72, .74, .752)] + [(.7600, -2.082), (.7660, -2.050), (.7730, -2.000)], -1, LEAN_B)
PULLS = ((-.1640, .0030), (-1.1450, -.9780))     # the two handles, along the car


def mouth():
    """The opening for lamps, slats and grille below the lip of the bonnet."""
    right = [Vector(p) for p in ((.15, .7505), (.30, .7505), (.45, .7515), (.58, .7545), (.688, .7580), (.6950, .7000), (.7060, .6015), (.45, .6005), (.20, .6000))]
    return [Vector((0, .7505))] + right + [Vector((0, .6000))] + [Vector((-p.x, p.y)) for p in reversed(right)]


def shell(parts, panes):
    def more(skin):
        cups = [pocket(skin, SIDE_R, rounded([(a - .007, .7170), (b + .007, .7170), (b + .007, .8060), (a - .007, .8060)], .016, 3), .020, PAINT, .04, draft=.012, lift=.004) for a, b in PULLS]
        return [pocket(skin, FROM_FRONT, mouth(), .090, TIRE, .05, lift=.03)] + both(cups)
    dark = [(TIRE, lambda c, n, z: c.z < .598 and (c.y > 2.004 or c.y < -2.128)), (TRIM, SCREEN.scuttle(.735)), (SATIN, lambda c, n, z: c.z < BAND)]
    skin = CAR.shell(parts, panes, more, dark)
    right = []
    for path, edge, much in ((ARCH_F, SWELL_F, .0200), (ARCH_B, SWELL_B, .0160)):
        right += flare(skin, smooth_line([p for p in path if p[1] > .215], 2), smooth_line(edge, 4), much)
    right = both(right)
    parts += right
    return skin, Skin(parts[0], *right)


def flare(skin, path, edge, much):
    """The pressing over a wheel arch: it stands out at the opening and runs into the panel along a crisp line. In the black band below there is only a narrow lip."""
    path, edge = [Vector(p[:2]) for p in path], [Vector(p[:2]) for p in edge]
    way = [0.0]
    for a, b in zip(edge, edge[1:]):
        way.append(way[-1] + (b - a).length)
    upper_ = [p for p in path if p.y > BAND]
    run_ = [0.0]
    for a, b in zip(upper_, upper_[1:]):
        run_.append(run_[-1] + (b - a).length)
    out = []

    def strip_(points, wide, tall, material):
        rows = []
        for i, p in enumerate(points):
            q = wide(i, p)
            k = tall(p)
            row = []
            for t, h in ((0, -.045), (0, .90), (.05, 1), (.22, .99), (.45, .84), (.68, .54), (.88, .18), (1, -.05)):
                r = p.lerp(q, t)
                hit = SIDE_R.shoot(skin, p.lerp(q, max(t, .30)))
                if hit:
                    at_ = hit[0]
                    row.append(Vector((at_.x + (k * h if h > -.04 or t else h), r.x, r.y)))
            if len(row) == 8:
                rows.append(row)
        o = sheet(rows, material, SIDE_R.d)
        finish(o, 40)
        out.append(o)

    def beside(i, p):
        u = run_[i] / run_[-1] * way[-1]
        return Vector([float(np.interp(u, way, [e[j] for e in edge])) for j in (0, 1)])
    strip_(upper_, beside, lambda p: much * (.55 + .45 * smooth(BAND, BAND + .10, p.y)), PAINT)
    mid = (path[0].x + path[-1].x) / 2
    for k in (0, 1):
        foot = [p for p in path if p.y <= BAND and (p.x > mid) == bool(k)]
        if len(foot) > 1:
            strip_(foot, lambda i, p: p + Vector((.026 if p.x > mid else -.026, 0)), lambda p: .0075, SATIN)
    return out


# --- Sides -----------------------------------------------------------------------------------

FRONT_JOINT = [(.852, .857), (.870, .820), (.885, .760), (.892, .680), (.893, .600), (.892, .5120)]
MID_JOINT = [(-.2060, .8920), (-.2090, .8600), (-.2095, .8000), (-.2050, .7200), (-.1980, .6200), (-.1870, .5120)]
REAR_JOINT = [(-1.2170, .8920), (-1.2110, .8000), (-1.2090, .7100), (-1.2060, .6600), (-1.1900, .6330), (-1.1450, .6080), (-1.0950, .5760), (-1.0580, .5330), (-1.0450, .5080)]
LOW_JOINTS = [[(.886, .4970), (.872, .4000), (.853, .3270)], [(-.1960, .4970), (-.2040, .4200), (-.2140, .3270)]]
BRIGHT = [(.8620, .8590), (.8520, .8790), (.8330, .9080), (.8000, .9390), (.7000, 1.0180), (.5000, 1.1490), (.3000, 1.2740), (.2500, 1.3020), (.2000, 1.3200), (.1500, 1.3285), (-.1000, 1.3300), (-.5000, 1.3310), (-.8300, 1.3280), (-.8850, 1.3220), (-.9330, 1.2960), (-1.0000, 1.2230), (-1.0500, 1.1690),
          (-1.1000, 1.1150), (-1.1500, 1.0610), (-1.1900, 1.0140), (-1.2100, .9750), (-1.2185, .9400), (-1.2200, .9070)]


def gap(skin, line, width=.0055, frame=FROM_TOP):
    """A joint across rounded metal: well proud and in short steps, or it sinks into the facets."""
    return laid(skin, frame, line, width, TIRE, .0028, step=.012, tol=.0002)


def handle(skin, a, b):
    """A flat bright pull over a hollow in the door, with a square button at its rear end."""
    mid = SIDE_R.shoot(skin, ((a + b) / 2, .8060))[0]
    x = mid.x + .0040
    ring_ = rounded([(a, .7560), (b, .7560), (b, .8020), (a, .8020)], .0060, 2)
    inner = [Vector(p) for p in badges.grown(ring_, -.0045)]
    lean = lambda z: (.7790 - z) * .10
    rows = [[Vector((x + lean(p.y) + d, q.x, q.y)) for q, d in ((p, -.024), (p, .0080), (p.lerp(i, .5), .0105), (i, .0095), (i, .0065))] for p, i in zip(ring_ + ring_[:1], inner + inner[:1])]
    frame_ = badges.marked(1)(sheet)(rows, RIM, SIDE_R.d)
    finish(frame_, 30)
    face_ = box((x + .0010, (a + b) / 2, .7790), (.0130, b - a - .008, .0380), RIM, .001, 1, rot=(0, .10, 0))
    split = box((x + .0010, a + .0330, .7790), (.0150, .0030, .0380), TIRE, 0, rot=(0, .10, 0))
    return [frame_, face_, split]


def sides(skin, whole):
    joint_ = badges.marked(1)(laid)
    out = [joint_(whole, SIDE_R, smooth_line([Vector(p) for p in line], 3), .0050, TIRE, .0026) for line in (FRONT_JOINT, MID_JOINT, REAR_JOINT, *LOW_JOINTS)]
    # The bright line over all four doors' windows between two dark ones, and the one below them.
    line = [Vector(p) for p in BRIGHT]
    out += [laid(skin, SIDE_R, line, .0175, RIM, .0036, crown=.0024), laid(skin, SIDE_R, line, .0270, TIRE, .0016)]
    foot = [(y, .9035) for y in np.linspace(-1.2100, .7000, 9)] + [(.8000, .9040), (.8280, .9045)]
    out += [strip(skin, SIDE_R, foot, .0175, .0055, RIM, .3), laid(skin, SIDE_R, [(-1.2150, .8925), (.8350, .8925)], .0050, TIRE, .0020)]
    # The joint between the doors runs on up between their window frames.
    out.append(joint_(skin, SIDE_R, [(-.2060, .9150), (-.2400, 1.1100), (-.2790, 1.3200)], .0050, TIRE, .0026))
    # The moulding along the black band, in one piece for each panel, and the joint of the sill below it.
    for a, b in ((.9880, .8980), (.8870, -.1840), (-.1920, -1.0180)):
        out.append(strip(skin, SIDE_R, [(y, .5030) for y in np.linspace(a, b, max(2, round((a - b) / .12)))], .0110, .0040, TRIM, .3))
    # Behind the door: the joint of the hatch down the pillar, the small panel with the name, and the seam along the shoulder.
    out.append(joint_(skin, SIDE_R, smooth_line([Vector(p) for p in ((-1.1450, 1.2950), (-1.3000, 1.1760), (-1.4500, 1.0460), (-1.5980, .9060))], 3), .0052, TIRE, .0028))
    out += [joint_(skin, SIDE_R, [(-1.5100, .9750), (-1.2290, .9750)], .0042, TIRE, .0026), joint_(skin, SIDE_R, [(-1.5950, .8980), (-1.2250, .8980)], .0046, TIRE, .0026)]
    # The side joint of the bonnet, which reaches over the edge of the wing, and the small panel before the screen's pillar.
    out.append(joint_(skin, SIDE_R, smooth_line([Vector(p) for p in ((.8600, .8590), (1.0200, .8570), (1.2100, .8465), (1.4000, .8350), (1.6000, .8220), (1.8000, .8060), (1.9200, .7920), (1.9900, .7820))], 3), .0056, TIRE, .0028))
    out.append(joint_(skin, SIDE_R, [(.9700, .9200), (.9900, .8960), (1.0200, .8590)], .0050, TIRE, .0028))
    for a, b in PULLS:
        out += handle(skin, a, b)
    return [o for o in out if o]


def flap_of_tank(skin):
    """The lid over the filler, on the right only."""
    line = [Vector(p) for p in ((-1.4080, .8950), (-1.4080, .7750))] + bend((-1.4080, .7750), (-1.4080, .7570), (-1.3900, .7570), .014, 4) + bend((-1.2600, .7570), (-1.2380, .7570), (-1.2380, .7750), .014, 4) + [Vector((-1.2380, .8950))]
    return [badges.marked(1)(laid)(skin, SIDE_R, line, .0042, TIRE, .0026), patch("notch", skin, SIDE_R, rounded([(-1.4260, .8080), (-1.4100, .8080), (-1.4100, .8270), (-1.4260, .8270)], .006, 2), TIRE, .0016)]


@badges.emblem
def injection(place):
    """Bright slanted letters on a black edge, the V and the 6 larger and one a little lower than the other."""
    at_ = lambda x, y: badges.Place(place(x, y, 0), place.out, place.up)
    out = badges.shadowed(at_(.0165, -.0010), "Injection", .0200, .1120, RIM, .030, slant=.22)
    for text, x, y in (("V", -.0640, .0040), ("6", -.0510, -.0050)):
        out += badges.shadowed(at_(x, y), text, .0215, .0165, RIM, .040, slant=.22)
    return out


def names(skin):
    """The version on the panel behind the doors: made once for each side, because a mirror would write backwards."""
    return [o for frame in (SIDE_R, SIDE_L) for o in injection(badges.spot(skin, frame, (-1.3500, .9360)))]


def mirrors(skin):
    """Large black mirrors on a triangle in the corner of the front window."""
    foot = [(.7950, .9170), (.5950, .9170), (.6100, 1.0350)]
    out = []
    hits = [SIDE_R.shoot(skin, p)[0] for p in foot]
    top_ = [h + Vector((.0120, 0, 0)) for h in hits]
    mid = sum(top_, Vector()) / 3
    out.append(mesh([tuple(v) for v in hits + top_ + [mid + Vector((.010, 0, 0))]], [(0, 1, 4, 3), (1, 2, 5, 4), (2, 0, 3, 5), (3, 4, 6), (4, 5, 6), (5, 3, 6)], [TRIM] * 6))
    bm = bmesh.new()
    bm.from_mesh(out[0].data)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(out[0].data)
    bm.free()
    finish(out[0], 30)
    # The housing: rings from its inner end to the outer one, with the glass in its rear opening.
    rows = []
    for x, y, z, d, h, r in ((.8020, .6750, .9560, .0300, .0500, .3), (.8250, .6680, .9660, .0560, .0780, .8), (.8600, .6550, .9780, .0900, .0980, 1), (.9200, .6500, .9860, .1000, .1060, 1), (.9900, .6360, .9860, .0880, .1040, 1), (1.0120, .6260, .9850, .0660, .0880, .9), (1.0200, .6200, .9845, .0400, .0600, .5)):
        ring_ = rounded([(-d / 2, -h / 2), (d / 2, -h / 2 + .012), (d / 2, h / 2 - .012), (-d / 2, h / 2)], .022 * r, 2)
        rows.append([Vector((x, y + p.x, z + p.y)) for p in ring_])
    n = len(rows[0])
    vs = [tuple(v) for row in rows for v in row]
    fs = [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(len(rows) - 1) for j in range(n)] + [tuple(range(n)), tuple((len(rows) - 1) * n + j for j in range(n))]
    o = mesh(vs, fs, [TRIM] * len(fs))
    bm = bmesh.new()
    bm.from_mesh(o.data)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(o.data)
    bm.free()
    finish(o, 40)
    out.append(o)
    out.append(box((.9250, .5985, .9850), (.1450, .0040, .0840), REFLECTOR, .001, 1, rot=(0, 0, -.12)))
    return both(out)


# --- Bonnet, roof and hatch ------------------------------------------------------------------

def lid(skin, screen):
    """The bonnet's rear edge, its two creases, the wipers, the nozzles and the aerial."""
    out = [badges.marked(1)(gap)(skin, [SCREEN.between(1, x) for x in np.linspace(-.7900, .7900, 31)], .0055)]
    out += both([laid(skin, FROM_TOP, [(CREASE_X(y), y) for y in np.linspace(1.20, 2.12, 9)], .0200, PAINT, .0001, crown=.0016)])
    for x in (-.3000, .3000):
        at_, nor, _ = FROM_TOP.shoot(skin, (x, 1.1750))
        out.append(box(at_ + nor * .004, (.0260, .0180, .0090), TRIM, .003, 1))
    for how in (((.1300, 1.1000), .3600, (.6400, .9880), (.1600, .9960)), ((-.5500, 1.0450), -.3100, (-.0200, .9960), (-.5000, .9890))):
        out += swab(skin, screen, *how)
    return [o for o in out if o] + aerial(skin)


def hatch(skin):
    """Its joint across the roof and along both shoulders, down to the lamps."""
    end = abs(SIDE_R.shoot(skin, (-1.1450, 1.2950))[0].x)
    out = [badges.marked(1)(gap)(skin, smooth_line([Vector((x, -1.1180 - .0040 * (abs(x) / .5) ** 2 - .0230 * smooth(end - .080, end, abs(x)))) for x in np.linspace(-end, end, 25)], 2), .0050)]
    out += both([gap(skin, smooth_line([Vector(p) for p in ((.7420, -1.5980), (.7290, -1.7000), (.7180, -1.8000), (.7050, -1.9200), (.6910, -2.0500), (.6800, -2.1200), (.6720, -2.1560))], 3), .0052),
                 badges.marked(1)(laid)(skin, FROM_BACK, [(.6700, .8690), (.6630, .8080), (.6550, .7480)], .0052, TIRE, .0026)])
    # The bright line round the rubber of the window.
    ring_ = [Vector(p) for p in badges.grown(rounded(BACKLIGHT, CAR.round_screen), .0155)]
    out.append(laid(skin, FROM_BACK, ring_, .0080, RIM, .0056, True, .012, .0014, .0001))
    return [o for o in out if o] + spoiler()


def spoiler():
    """The small painted lip on the rear edge of the hatch: flat above, hollow below, thinner towards its ends."""
    rows = []
    for x in np.linspace(-.6680, .6680, 25):
        a = abs(x)
        t = smooth(.6020, .6680, a)
        fall, bow, thin = .0330 * (a / .6740) ** 2, BOW_TAIL(a) * .90, 1 - .55 * t
        tip, root = -2.2660 + bow + .0560 * t, -2.0800 + .020 * (a / .668) ** 2 - .0150 * t
        top_ = lambda y: float(np.interp(y, (-2.27, -2.20, -2.12, -2.08, -2.05), (.9010, .9055, .9140, .9210, .9260))) - fall
        line = [(root, top_(root) - .012), (root, top_(root) + .0020), (root - .02, top_(root - .02) + .0030)]
        line += [(root + (tip - root) * k, top_(root + (tip - root) * k) + .0030) for k in (.40, .75, .94)]
        line += [(tip, top_(tip) - .0030 * thin), (tip + .0020, top_(tip) - .0130 * thin), (tip + .0200, top_(tip) - .0240 * thin), (tip + .0450, top_(tip) - .0330 * thin), (tip + .0800, top_(tip) - .0370 * thin)]
        rows.append([Vector((x, y, z)) for y, z in line])
    n, m = len(rows), len(rows[0])
    vs = [tuple(v) for r in rows for v in r]
    fs = [(i * m + j, (i + 1) * m + j, (i + 1) * m + j + 1, i * m + j + 1) for i in range(n - 1) for j in range(m - 1)] + [tuple(range(m)), tuple((n - 1) * m + j for j in range(m))]
    o = mesh(vs, fs, [PAINT] * len(fs))
    bm = bmesh.new()
    bm.from_mesh(o.data)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(o.data)
    bm.free()
    if sum(p.normal.z * p.area for p in o.data.polygons if abs(p.normal.z) > .9 and p.center.z > .88) < 0:
        o.data.flip_normals()
    finish(o, 40)
    return [o]


# --- Nose ------------------------------------------------------------------------------------

def cell(way, corners, material, lift=.006, n=6, bulge=.0030, look=(0, -1, 0), rows=(.04, .25, .5, .75, .96)):
    """A piece of glass between four places (distance along the way, height), clockwise from the lower inner one, with edges that go down to the metal."""
    a, b, c, d = [Vector(p) for p in corners]
    grid = []
    for i in range(n + 1):
        t = i / n
        low_, high_ = a.lerp(b, t), d.lerp(c, t)
        e = .55 if i in (0, n) else 1
        rise = lift(t) if callable(lift) else lift
        row = [way(low_.x, low_.y, -.005)]
        row += [way(*low_.lerp(high_, v), (rise + bulge * (1 - (2 * v - 1) ** 2)) * e) for v in rows]
        grid.append(row + [way(high_.x, high_.y, -.005)])
    for i, end in ((0, a.lerp(d, 0)), (n, b)):
        p, q = (a, d) if i == 0 else (b, c)
        row = [way(*p.lerp(q, v), -.005) for v in (0, *rows, 1)]
        grid = [row] + grid if i == 0 else grid + [row]
    o = sheet(grid, material, look)
    finish(o, 35)
    return o


LAMPS = ([(.3920, .6070), (.5260, .6075), (.5220, .7455), (.4005, .7435)], [(.5330, .6075), (.7000, .6090), (.6880, .7525), (.5290, .7460)])


def headlamps():
    """The main beam and the wide low one beside it: a pale border, a deep bowl, and a few lines of the pressed glass."""
    out = []
    at = lambda x, z, d: FACE(FACE.of_x(x), z, d)
    for corners, bulb, size in zip(LAMPS, (Vector((.4600, .6750)), Vector((.6120, .6780))), ((.066, .070), (.088, .076))):
        frame = rounded(corners, .010, 3)
        edge = [Vector(p) for p in badges.grown(frame, -.0070)]
        rows = [[at(*a, -.020), at(*a, .0010), at(*a.lerp(b, .25), .0030), at(*a.lerp(b, .80), .0028), at(*b, .0002)] for a, b in zip(frame + frame[:1], edge + edge[:1])]
        border = badges.marked(1)(sheet)(rows, PRESSED, (0, -1, 0))
        finish(border, 30)
        out += [border] + reflector(at, edge, bulb, size)
        x0, x1 = corners[0][0] + .016, corners[1][0] - .014
        for x in np.arange(x0, x1, .0085):
            t = (x - corners[0][0]) / (corners[1][0] - corners[0][0])
            low_, high_ = Vector(corners[0]).lerp(Vector(corners[1]), t), Vector(corners[3]).lerp(Vector(corners[2]), t)
            out.append(hair(lambda u, z, d: at(u, z, d + .0030), [low_.lerp(high_, v) for v in (.10, .5, .90)], .0014))
        out.append(hair(lambda u, z, d: at(u, z, d + .0030), [Vector(corners[0]).lerp(Vector(corners[3]), .22).lerp(Vector(corners[1]).lerp(Vector(corners[2]), .22), t) for t in np.linspace(.08, .92, 6)], .0016))
    # The clear piece that turns around the corner.
    end = FACE.of_y(2.0050)
    clear = [(FACE.of_x(.7055), .6085), (end, .6150), (end, .7720), (FACE.of_x(.6930), .7540)]
    out.append(cell(FACE, clear, PRESSED, .0045, 9, .0020, (-.4, -.9, 0)))
    a, b, c, d = [Vector(p) for p in clear]
    spot_ = lambda t, v: a.lerp(d, v).lerp(b.lerp(c, v), t)
    within = [[FACE(spot_(t, v).x, spot_(t, v).y, .0062 + .0020 * (1 - (2 * v - 1) ** 2)) for v in (.045, .27, .5, .73, .955)] for t in np.linspace(.09, .93, 8)]
    field = dimmed(sheet(within, PRESSED, (-.4, -.9, 0)), .42)
    finish(field, 35)
    out.append(field)
    under = sheet([[FACE(FACE.of_x(.3920) + (end - FACE.of_x(.3920)) * t, z, d) for z, d in ((.5860, -.004), (.5870, .0030), (.6120, .0030), (.6130, -.004))] for t in np.linspace(0, 1.004, 14)], TIRE, (-.4, -.9, 0))
    finish(under, 30)
    out.append(under)
    line = lambda u, z, e: FACE(u, z, .0070 + .0020 * (1 - (2 * (z - .612) / .150 - 1) ** 2))
    out += [hair(line, [spot_(t, v) for t in (.10, .30, .50, .70, .92)], .0016) for v in np.linspace(.09, .91, 14)]
    out += [hair(line, [spot_(t, v) for v in (.05, .28, .5, .72, .95)], .0016) for t in np.linspace(.14, .88, 12)]
    return out


def grille(parts):
    """Two painted slats below the lip, and under them five dark bars with bright edges."""
    end = lambda z: .3945 - (.7450 - z) * .060
    at = lambda x, z, d: FACE(math.copysign(FACE.of_x(abs(x)), x), z, d)
    ts = (-1, -.8, -.55, -.28, 0, .28, .55, .8, 1)
    for low_, high_ in ((.7145, .7470), (.6795, .7090)):
        rows = [[at(end(z) * t, z, d) for z, d in ((high_, -.030), (high_, -.0050), (high_ - .0020, -.0020), (low_ + .0030, -.0020), (low_, -.0060), (low_, -.030))] for t in ts]
        o = sheet(rows, PAINT, (0, -1, 0))
        finish(o, 35)
        parts.append(o)
    for i in range(5):
        z = .6690 - .0143 * i
        rows = [[at(end(z) * t, z + e, d) for e, d in ((.0040, -.045), (.0040, -.0080), (.0022, -.0050), (-.0040, -.0070), (-.0046, -.045))] for t in ts]
        o = sheet(rows, TRIM, (0, -1, 0))
        finish(o, 30)
        parts.append(o)
        o = badges.marked(1)(sheet)([[at(end(z) * t, z + e, d) for e, d in ((.0046, -.0100), (.0040, -.0058), (.0018, -.0042), (.0010, -.0052))] for t in ts], RIM, (0, -1, 0))
        finish(o, 40)
        parts.append(o)
    place = badges.Place(FACE(0, .6410, -.0020), Vector((0, 1, -.30)).normalized(), Vector((0, .30, 1)).normalized())
    parts += badges.lozenge(place, .0860, TRIM, STEEL, .0100)


# --- Tail ------------------------------------------------------------------------------------

def rear_lamp():
    """Three red ribs over a bright line, below it amber outside and white inside, in two steps. All of it turns around the corner."""
    way, back, corner_ = TAILWAY, (0, 1, 0), (-.35, .9, 0)
    inner, part, end = way.of_x(.3430), way.of_x(.4840), lambda z: way.of_y(-2.1040 - .27 * (z - .574))
    out = []

    def rib(us, z0, z1, material, look, rise=0):
        """One rib: a slanted face, and the narrow ledge above it."""
        rows = []
        for k, u in enumerate(us):
            up_ = lambda z: z + rise * k / (len(us) - 1)
            e = .0060 + .0050 * smooth(us[-1] + .001, us[-1] - .060, u) if material != PRESSED else .0110
            rows.append([way(u, up_(z), d) for z, d in ((z0, .0030), (z0 + .0006, e - .0020), (z0 + (z1 - z0) * .55, e + .0022), (z1 - .0040, e + .0048), (z1 - .0012, e + .0040), (z1, .0030))])
        o = sheet(rows, material, look)
        finish(o, 24)
        return o
    n = lambda a, b, count: list(np.linspace(a, b, count))
    for low_, high_ in ((.6455, .6745), (.6750, .7045), (.7050, .7350)):
        out.append(dimmed(rib(n(inner, part - .0008, 4), low_, high_, TAIL, back), .55))
        out.append(dimmed(rib(n(part + .0008, end((low_ + high_) / 2), 12), low_, high_, TAIL, corner_), .55))
    for low_, high_ in ((.5740, .6050), (.6055, .6360)):
        out.append(rib(n(inner, part - .0012, 4), low_, high_, PRESSED, back))
        out.append(dimmed(rib(n(part + .0004, end((low_ + high_) / 2), 12), low_, high_, AMBER, corner_, .002), .55))
    # The flutes of the white field.
    out += [hair(lambda u, z, d: way(u, z, .0150), [(u, .5790), (u, .6000)], .0011) for u in np.linspace(inner + .006, part - .008, 18)]
    out += [hair(lambda u, z, d: way(u, z, .0150), [(u, .6100), (u, .6310)], .0011) for u in np.linspace(inner + .006, part - .008, 18)]
    # What lies behind the grooves and below the lamps, so that no metal shows in them; and the bright line.
    us = np.linspace(inner - .003, end(.574) + .003, 14)
    o = sheet([[way(min(u, end(min(max(z, .574), .736)) + .004), z, d) for z, d in ((.5420, -.004), (.5440, .0040), (.5740, .0040), (.6400, .0040), (.7370, .0040), (.7385, -.004))] for u in us], TIRE, corner_)
    finish(o, 30)
    out.append(o)
    out.append(badges.marked(1)(sheet)([[way(u, .6408 + e, d) for e, d in ((-.0038, .006), (-.0030, .0165 - .0050 * smooth(us[-5], us[-1], u)), (.0030, .0165 - .0050 * smooth(us[-5], us[-1], u)), (.0038, .006))] for u in np.linspace(inner, end(.641), 13)], RIM, corner_))
    return out


def rear(parts, skin):
    parts += both(rear_lamp())
    # The black panel between the lamps, and on it the number plate.
    us = [TAILWAY.of_x(x) for x in (0, .12, .24, .3380)]
    us = [-u for u in reversed(us[1:])] + us
    o = sheet([[TAILWAY(u, z, d) for z, d in ((.5700, -.004), (.5700, .0045), (.6000, .0055), (.6550, .0055), (.7100, .0055), (.7380, .0045), (.7380, -.004))] for u in us], TRIM, (0, 1, 0))
    finish(o, 30)
    parts.append(o)
    *board, text = number_plate(TAILWAY(0, .6520, .0120), True, TRIM, PLATE, (.5200, .1100), label=PLATE_TEXT)
    parts += board + badges.marked(2)(lambda: [text])()
    parts += both([box(TAILWAY(TAILWAY.of_x(.1700), .7290, .0160), (.0700, .0220, .0100), TRIM, .002, 1)])
    # RENAULT 25 on its dark plate, with the V6 in a bright field of its own, and the square emblem in the middle.
    place = badges.spot(skin, FROM_BACK, (-.5180, .8010))
    parts += [badges.plate(place, badges.slab_of(.2350, .0360, .003), TRIM, -.002, .0036)]
    on = lambda x, z=.0032: badges.Place(place(x, 0, z), place.out, place.up)
    parts += badges.renault_word(on(-.0500), .1170, .0240, RIM, .0020)
    parts.append(badges.word(on(.0320), "25", .0240, RIM, .0350, 0, .0020, bold=.05))
    parts += [badges.marked(1)(badges.plate)(on(.0830), badges.slab_of(.0540, .0270, .002), RIM, 0, .0012), badges.word(on(.0830, .0040), "V6", .0215, TRIM, .0390, 0, .0012, bold=.05, slant=.15)]
    place = badges.spot(skin, FROM_BACK, (0, .8240))
    parts += square(place)
    # The wiper, which lies along the foot of the glass.
    at_, nor, _ = FROM_TOP.shoot(skin, (-.0300, -2.0350))
    parts.append(turned([(-.004, .0170), (.016, .0160), (.024, .0120), (.026, 0)], 12, TIRE, at_, nor))
    glass = lambda x, y, d: Vector((x, y, GLASS(abs(x), y) + d))
    parts.append(tube([at_ + nor * .020, glass(.0600, -2.0150, .030), glass(.2400, -1.9880, .024)], .0055, TIRE, 6))
    parts.append(tube([glass(x, -2.0050 + .055 * (x - .02) ** 2 + .030 * (x - .02), .0120) for x in np.linspace(.0200, .4900, 9)], .0055, TIRE, 5))
    return parts


@badges.emblem
def square(place, a=.0230):
    """The maker's rhomb on a square bright plate."""
    out = [badges.plate(place, badges.slab_of(a * 2, a * 2, .003), RIM, -.002, .0040)]
    ring_ = [(0, .0190), (.0125, 0), (0, -.0190), (-.0125, 0)]
    return out + [badges.stroke(place, [(x * k, y * k) for x, y in ring_], .0026, TRIM, .0038, .0052, True) for k in (.95, .55)]


# --- Bumpers ---------------------------------------------------------------------------------

BEAM_F = [(.8250, 1.6900), (.8240, 1.7800), (.8190, 1.8800), (.8130, 1.9700), (.8050, 2.0450), (.7880, 2.1050), (.7550, 2.1530), (.6800, 2.1900), (.5800, 2.2250), (.4500, 2.2570), (.3000, 2.2860), (.1500, 2.3030), (0, 2.3090)]
CORE_F = [(.7250, 1.6900), (.7240, 1.7800), (.7190, 1.8780), (.7130, 1.9600), (.7070, 2.0220), (.6980, 2.0600), (.6830, 2.0830), (.6350, 2.1000), (.5480, 2.1300), (.4250, 2.1600), (.2850, 2.1870), (.1430, 2.2030), (0, 2.2090)]
BEAM_B = [(.8190, -1.6750), (.8175, -1.8000), (.8120, -1.9200), (.8030, -2.0200), (.7920, -2.1000), (.7700, -2.1650), (.7350, -2.2000), (.6800, -2.2250), (.5800, -2.2530), (.4500, -2.2800), (.3000, -2.3050), (.1500, -2.3200), (0, -2.3250)]
CORE_B = [(.7190, -1.6750), (.7175, -1.8000), (.7120, -1.9180), (.7040, -2.0100), (.6960, -2.0720), (.6860, -2.1070), (.6700, -2.1230), (.6330, -2.1360), (.5480, -2.1580), (.4270, -2.1830), (.2850, -2.2060), (.1430, -2.2200), (0, -2.2250)]
# (height, how far inside the plan) for the end of the car and for its side.
END_F = [(.6020, .0900), (.5980, .0420), (.5880, .0340), (.5740, .0150), (.5640, .0100), (.4740, .0100), (.4640, .0300), (.4400, .0750), (.4180, .1150), (.3860, .1700), (.3830, .2000)]
SIDE_F = [(.5960, .0600), (.5915, .0300), (.5870, .0100), (.5780, .0015), (.5500, 0), (.4850, .0010), (.4640, .0030), (.4400, .0080), (.4180, .0140), (.3860, .0240), (.3830, .0600)]
END_B = [(.5760, .1100), (.5640, .0820), (.5480, .0550), (.5320, .0160), (.5230, .0100), (.4430, .0100), (.4340, .0200), (.4000, .0750), (.3700, .1250), (.3380, .1800), (.3350, .2100)]
SIDE_B = [(.5640, .0600), (.5600, .0300), (.5545, .0100), (.5460, .0015), (.5250, 0), (.4600, .0010), (.4340, .0030), (.4000, .0080), (.3700, .0150), (.3380, .0260), (.3350, .0600)]


def rim_of(front, y):
    """Height of the bumper's upper edge along the side: from the wheel arch it rises towards the lamps."""
    return float(np.interp(abs(y), (1.69, 1.98, 2.020, 2.050), (.5270, .5530, .5600, .6020))) if front else float(np.interp(abs(y), (1.675, 1.99, 2.068, 2.098), (.5050, .5270, .5360, .5760)))


def bumper(front, level=None):
    """The black skin around an end of the car from one wheel arch to the other: upright on the side, drawn in below in the middle."""
    half, core, end, side = (BEAM_F, CORE_F, END_F, SIDE_F) if front else (BEAM_B, CORE_B, END_B, SIDE_B)
    if level:
        keep = (0, 3, 5, 6, 8, 10, 12) if level == "far" else (0, 4, 6, 9, 12)
        pick = (0, 2, 5, 9, 10) if level == "far" else (0, 5, 10)
        half, core, end, side = [half[i] for i in keep], [core[i] for i in keep], [end[i] for i in pick], [side[i] for i in pick]
    n = 0 if level else 2
    high_, low_ = end[0][0], end[-1][0]

    def shape(p, i, count):
        k = smooth(.7900, .6600, abs(p.x))
        top_ = rim_of(front, p.y) if abs(p.x) > .75 else high_
        return [(low_ + (za + (zb - za) * k - low_) * (top_ - low_) / (high_ - low_), a + (b - a) * k) for (za, a), (zb, b) in zip(side, end)]
    o = wrap(plan(half, n), shape, SATIN, inner=plan(core, n))
    if not level:
        finish(o, 32)
    return o


def ribs(front):
    """Three broad pads one above the other, around both corners. In front they leave the middle to the number plate."""
    way = Way([(x, y) for x, y in reversed(BEAM_F if front else BEAM_B)], 1 if front else -1)
    a, b = way.of_x(.2560) if front else 0, way.of_y(2.0300 if front else -2.0450)
    levels = ((.5375, .5655), (.5060, .5345), (.4745, .5030)) if front else ((.4980, .5235), (.4710, .4965), (.4445, .4695))
    look, out = (0, -1, 0) if front else (0, 1, 0), []

    def pad(us, z0, z1):
        rows = [[way(u, z0 + e if e >= 0 else z1 + e, d * k) for e, d in ((0, -.014), (0, -.0030), (.0030, .0004), (-.0030, .0004), (-.00001, -.0030), (-.00001, -.014))] for u, k in us]
        o = sheet(rows, SATIN, look)
        finish(o, 30)
        return o
    turn = [u for u in way.along if a + .02 < u < b - .02]
    fine = sorted({*turn, *[(p + q) / 2 for p, q in zip(turn, turn[1:]) if q - p > .04]})
    half = [(a, 1), *[(u, 1) for u in fine], (b - .004, 1), (b, 1)]
    for z0, z1 in levels:
        if front:
            out += both([pad(half, z0, z1)])
        else:
            whole = [(-u, k) for u, k in reversed(half[1:])] + half
            c = way.of_x(.4450)
            for lo, hi in ((-9, -c - .002), (-c + .002, c - .002), (c + .002, 9)):
                us = [(u, k) for u, k in whole if lo < u < hi]
                out.append(pad(([(lo, 1)] if lo > -9 else []) + us + ([(hi, 1)] if hi < 9 else []), z0, z1))
    if front:
        end_ = way.of_x(.2360)
        out += both([pad([(end_, 1), (way.of_x(.2530), 1)], .4745, .5655)])
    return out, way


def bumpers(parts):
    front, way = ribs(True)
    back, way_b = ribs(False)
    parts += [bumper(True), bumper(False)] + front + back
    # The chrome strips on both upper edges.
    for half, core, z, d, end, look in ((BEAM_F, CORE_F, .5970, .034, .024, (0, -1, 0)), (BEAM_B, CORE_B, .5600, .064, .024, (0, 1, 0))):
        rows = []
        for p, c in zip(plan(half, 3), plan(core, 3)):
            k = smooth(.7900, .6600, abs(p.x))
            if abs(p.y) < (2.040 if half is BEAM_F else 2.092):
                continue
            q = (c - p).normalized()
            # Around the corner the strip lies closer to the bumper's face than in the middle.
            at_ = p + q * (d * k + end * (1 - k))
            rows.append([Vector((at_.x - q.x * e, at_.y - q.y * e, z + h)) for h, e in ((-.0055, -.012), (-.0055, .0030), (-.0025, .0060), (.0025, .0060), (.0055, .0030), (.0055, -.012))])
        o = badges.marked(1)(sheet)(rows, RIM, look)
        finish(o, 40)
        parts.append(o)
    # The amber flashers sit in the ribs.
    a, b = way.of_x(.6180), way.of_x(.5010)
    lens_ = dimmed(cell(way, [(b, .5170), (a, .5170), (a, .5510), (b, .5510)], AMBER, .0040, 5, .0020), .60)
    ring_ = [Vector(p) for p in rounded([(b - .005, .5120), (a + .005, .5120), (a + .005, .5560), (b - .005, .5560)], .004, 2)]
    inner = [Vector(p) for p in badges.grown(ring_, -.0055)]
    seat = sheet([[way(p.x, p.y, -.006), way(p.x, p.y, .0030), way(q.x, q.y, .0030), way(q.x, q.y, -.004)] for p, q in zip(ring_ + ring_[:1], inner + inner[:1])], TIRE, (0, -1, 0))
    parts += both([lens_, seat])
    # The air intake below the plate: a dark opening with two bars.
    low_ = lambda z: float(np.interp(z, [q[0] for q in reversed(END_F)], [q[1] for q in reversed(END_F)]))
    face_ = lambda x, z, d: way(math.copysign(way.of_x(abs(x)), x), z, d - low_(z))
    wide = lambda z: float(np.interp(z, (.392, .460), (.4200, .3200)))
    ts = np.linspace(-1, 1, 11)
    parts.append(sheet([[face_(wide(z) * t, z, .0020) for z in (.3930, .4180, .4400, .4590)] for t in ts], TIRE, (0, -1, 0)))
    for z in (.4130, .4380):
        o = sheet([[face_((wide(z) - .012) * t, z + e, d) for e, d in ((.0035, .001), (.0030, .0090), (-.0030, .0090), (-.0035, .001))] for t in ts], TRIM, (0, -1, 0))
        finish(o, 30)
        parts.append(o)
    # The spoiler under it.
    half = [(.7990, 1.7150), (.8010, 1.8500), (.7970, 1.9600), (.7800, 2.0450), (.7430, 2.0950), (.6700, 2.1300), (.5500, 2.1580), (.3000, 2.1860), (0, 2.1960)]
    o = wrap(plan(half, 2), [(.3920, .0560), (.3880, .0300), (.3700, .0200), (.3200, .0040), (.3050, 0), (.2900, .0030), (.2850, .0100), (.2850, .0560)], TRIM)
    finish(o, 32)
    parts.append(o)
    *board, text = number_plate(Vector((0, 2.3200, .5150)), False, TRIM, PLATE, (.5200, .1100), label=PLATE_TEXT)
    parts += board + badges.marked(2)(lambda: [text])()
    # What closes the view below: engine and gearbox, the axles, the tank, the silencer and its pipe on the left.
    parts += [box((0, 1.500, .300), (.90, .62, .16), TIRE, .03, 1), box((0, 1.36, .270), (1.20, .10, .06), TIRE, .02, 1), box((0, .55, .225), (.26, 1.30, .07), TIRE, .02, 1), tube([(-.62, -1.36, .290), (.62, -1.36, .290)], .0350, TIRE, 10),
              box((0, -1.62, .330), (.60, .36, .16), TIRE, .03, 1)]
    parts += both([box((.700, 0, .2150), (.090, 1.90, .040), TIRE, .010, 1)])
    parts.append(tube([(-.0500, 1.10, .1900), (-.0500, -.90, .2000), (-.3000, -1.20, .3400), (-.4300, -1.50, .3300)], .0220, STEEL, 8))
    parts.append(tube([(-.5000, -1.5200, .3100), (-.5000, -1.9500, .3150)], .0700, TRIM, 14))
    pipe = [Vector(q) for q in ((-.5000, -1.9400, .3150), (-.5300, -2.0400, .3180), (-.5500, -2.1200, .3280), (-.5520, -2.2100, .3280))]
    parts += [badges.marked(1)(tube)(smooth_line(pipe, 2), .0270, STEEL, 14), turned([(.0010, .0262), (.0014, .0235), (.0008, 0)], 14, TIRE, pipe[-1], (pipe[-1] - pipe[-2]).normalized())]


def interior(parts):
    cabin(parts, SEAT_AT, [math.pi / 2 + a for a in (-1.20, 1.20, math.pi - .55, math.pi + .55)], .470, .920, .700, rear=-.92, shelf=(-1.560, .880, .62), pleats=6, bench=-.04)
    CAR.beside_wheels(parts)
    parts += looking_glass(.330, 1.255, (0, 1.325))


def wheel():
    """Light alloy: five long windows at the rim and five round holes between them, and five nuts, each in a hollow of its own."""
    t = .0975
    tire = [(.0760, .206), (.0940, .226), (t, .250), (.0930, .272), (.0800, .2880), (.0480, RADIUS)]
    parts = [spin([(x, r, TIRE if i else None) for i, (x, r) in enumerate(tire + [(-x, r) for x, r in tire[:0:-1]] + [(.003 - tire[0][0], tire[0][1] - .006)])], 30)]
    parts.append(spin([(.0560, .1600, None), (.0600, .1720, RIM), (.0700, .1850, RIM), (.0800, .1900, RIM), (.0850, .2040, RIM), (.0700, .2080, RIM), (-.0700, .2080, TRIM), (-.0700, 0, TRIM)], 32))
    # The disc: rings of points, five times a window, a bridge, a hole's field and a bridge.
    turns = []
    for i in range(5):
        a = math.tau * (i / 5)
        turns += [(a - .30, 1), (a - .10, 1), (a + .10, 1), (a + .30, 0), (a + math.pi / 5, 0)]
    rs = ((0, .0760), (.040, .0760), (.090, .0740), (.1170, .0700), (.1530, .0620), (.1610, .0570))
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
    for i in range(5):
        a = math.tau * i / 5
        parts.append(spot_(.1270, a + math.pi / 5, .0195, .0705, TIRE, 10))
        parts += [spot_(.0590, a + .22, .0215, .0764, STEEL, 10), spot_(.0590, a + .22, .0100, .0770, CHROME, 6, .0070)]
    for o in parts:
        finish(o, 30)
    return join("wheel", parts)


# --- From afar -------------------------------------------------------------------------------

def traffic(level):
    far = level == "far"
    stations = [REAR, -2.12, -1.90, -1.64, -1.45, -1.20, -1.0, .10, 1.05, 1.60, FRONT] if far else [REAR, -2.10, -1.64, -1.22, -1.0, .10, 1.05, 1.70, FRONT]
    parts, hull = CAR.light(level, stations)
    blacken(hull, lambda c, n, z: c.z < BAND, SATIN)
    parts.append(decal(hull, FROM_FRONT, [(-.392, .602), (.392, .602), (.394, .676), (-.394, .676)], TIRE, .008))
    parts.append(decal(hull, FROM_BACK, box_of(-.338, .338, .575, .736), TRIM, .008))
    right = [decal(hull, FROM_FRONT, [(.392, .606), (.735, .608), (.725, .754), (.400, .745)], LAMP, .010), decal(hull, FROM_BACK, box_of(.343, .735, .642, .735), TAIL, .010), decal(hull, FROM_BACK, box_of(.484, .735, .576, .640), AMBER, .010), decal(hull, FROM_BACK, box_of(.343, .482, .576, .640), PRESSED, .010)]
    if far:
        right += [decal(hull, SIDE_R, [(.830, .894), (.830, .913), (-1.215, .913), (-1.215, .894)], RIM, .012)]
        parts += [decal(hull, FROM_FRONT, box_of(-.385, .385, z - .003, z + .003), RIM, .012) for z in (.622, .658)]
        parts += both([box((.925, .650, .985), (.170, .090, .100), TRIM)])
    parts += both([o for o in right if o])
    parts = [o for o in parts if o] + [bumper(True, level), bumper(False, level), box((0, 2.320, .515), (.52, .012, .108), TRIM), box((0, -2.197, .652), (.52, .012, .108), TRIM)]
    rows = []
    for x in (-.660, -.48, 0, .48, .660):
        y, z = -2.264 + BOW_TAIL(abs(x)) * .9, .9030 - .0330 * (x / .660) ** 2
        rows.append([Vector((x, y + b, z + h)) for b, h in ((.150, .008), (0, 0), (.002, -.014), (.070, -.040))])
    parts.append(sheet(rows, PAINT, (0, .8, -.6)))
    if far:
        parts.append(box((0, 2.080, .335), (1.36, .180, .100), TRIM))
    return list(raised(*parts))


def bright(p):
    """The hollows below the handles are lit by their own walls."""
    z = p.z - RIDE
    if abs(p.x) > .80 and .710 < z < .81 and (-.18 < p.y < .02 or -1.16 < p.y < -.96):
        return .62
    return 0


def build():
    parts, panes = [], []
    skin, whole = shell(parts, panes)
    parts += both(sides(skin, whole)) + flap_of_tank(skin) + names(skin) + mirrors(skin) + lid(skin, skin) + hatch(skin)
    parts += both(headlamps())
    grille(parts)
    rear(parts, skin)
    bumpers(parts)
    interior(parts)
    inside = sum(p.area for o in parts for p in o.data.polygons if o.data.materials[p.material_index].name == mat(CABIN).name)
    print("CABIN", round(inside, 2))
    body, glass, w = done(parts, panes, wheel())
    raised(body, glass)
    return body, glass, w


if __name__ == "__main__":
    run(Spec("renault25", AXLE, RADIUS, .195, TRACK, .190, lambda p: True, lift=.014, far_only=traffic, disc=RIM, far_glass=False, bright=bright), build)
