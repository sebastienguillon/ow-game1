"""Renault 25 V6 Injection of 1984, the first series. Run as in carkit.py.

Measured in photos of three cars at once. What makes the shape: a long low bonnet with a soft crease on each side that points at the lamps; wide lamps in one mouth with a painted slat over a
narrow grille; a black band all around the car below the paint; bright lines around the doors' windows; and behind them a rear window that is bent around both corners, with an even strip of paint beside it and a lip that the hatch is pressed into.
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
PLATE_TEXT = "842 FWB 75"

# How far both ends bend back towards the sides: the lip of the bonnet, the lower edge of the hatch, and the hollow for lamps and plate below it.
BOW_TOP = Curve((0, 0), (.15, .002), (.30, .015), (.394, .030), (.45, .043), (.58, .095), (.68, .145), (.757, .195), (.775, .214), (.80, .250))
BOW_TAIL = Curve((0, 0), (.30, .008), (.45, .022), (.55, .038), (.62, .051), (.66, .061), (.70, .076), (.72, .090), (.74, .115), (.755, .145), (.77, .180))
BOW_LOW = Curve((0, .064), (.34, .066), (.50, .070), (.60, .078), (.66, .087), (.70, .098), (.72, .106), (.74, .122), (.755, .148), (.77, .180))
LEAN_F = Curve((.28, .260), (.36, .160), (.45, .070), (.53, .030), (.576, .010), (.597, -.045), (.675, -.024), (.745, -.003), (.757, 0), (.80, .010), (.95, .020))
# The front as it stands, half width against place along the car: the upper and the lower edge of the lamps, and the lower and the upper edge of the bonnet's lip, which leans forward at its corners.
LAMP_TOP = Curve((0, 2.2130), (.15, 2.2110), (.30, 2.1980), (.396, 2.1845), (.45, 2.1725), (.58, 2.1270), (.66, 2.0920), (.70, 2.0615), (.74, 2.0220), (.756, 2.0070), (.80, 1.9600))
LAMP_FOOT = Curve((0, 2.2580), (.15, 2.2560), (.30, 2.2435), (.386, 2.2310), (.45, 2.2180), (.58, 2.1770), (.664, 2.1420), (.72, 2.1080), (.765, 2.0630), (.777, 2.0480), (.80, 2.0180))
LIP_FOOT = Curve((0, 2.2130), (.15, 2.2110), (.30, 2.1980), (.394, 2.1840), (.45, 2.1720), (.58, 2.1280), (.66, 2.0920), (.714, 2.0580), (.7285, 2.0460), (.756, 2.0070), (.80, 1.9600))
LIP_TOP = Curve((0, 2.2110), (.15, 2.2090), (.30, 2.1950), (.394, 2.1800), (.45, 2.1660), (.58, 2.1140), (.66, 2.0670), (.704, 2.0400), (.7285, 2.0250), (.756, 2.0000), (.80, 1.9500))
LEAN_B = Curve((.28, .280), (.36, .200), (.45, .120), (.53, .060), (.575, .020), (.597, .004), (.66, .001), (.745, 0), (.80, .003), (.838, .006), (.852, .003), (.870, -.007), (.890, -.016), (.910, -.018), (1.0, -.018))

# Heights in the middle of the car.
ROOF = Curve((-1.30, 1.312), (-1.21, 1.327), (-1.1, 1.335), (-.9, 1.346), (-.75, 1.355), (-.5, 1.363), (-.35, 1.366), (-.15, 1.363), (.05, 1.357), (.2, 1.351), (.30, 1.346), (.36, 1.343), (1.02, .950))
CROWN = Curve((-1.35, .070), (-1.2, .062), (-1.1, .050), (-.9, .044), (-.5, .046), (-.1, .043), (.05, .046), (.2, .060), (.285, .066), (.6, .066))     # how fast the roof falls towards its edges: it is almost flat, and its edge lies right above the bright line over the doors
HOOD = Curve((1.00, .954), (1.15, .951), (1.30, .945), (1.50, .932), (1.70, .911), (1.90, .880), (2.03, .851), (2.09, .833), (2.14, .812), (2.18, .7955), (FRONT, .7775))
BOOT = Curve((-2.250, .873), (-2.220, .8785), (-2.195, .883), (-2.170, .889), (-2.134, .899), (-2.090, .913), (-2.060, .9235), (-2.045, .926), (-1.5, .926))     # the metal below the rear window, which falls on evenly to the tail
FOOT = Curve((-2.076, 0), (-2.072, .20), (-2.058, .36), (-2.020, .530), (-1.980, .605), (-1.900, .655), (-1.800, .689), (-1.720, .7045), (-1.620, .7130), (-1.500, .7130))     # half width of the window's foot along the car
CREASE_X = Curve((1.00, .435), (1.05, .433), (1.15, .4225), (1.25, .4165), (1.36, .4145), (1.56, .4145), (1.66, .4165), (1.87, .4165), (1.97, .4145), (2.07, .4085), (2.18, .3970))
STEP = .0036

# The flank along the car: its half width low on the doors, and the shoulder: the foot of the windows, the fold along the bonnet, or the joint of the hatch.
WIDTH = Curve((-2.15, .750), (-2.10, .762), (-2.05, .7725), (-1.9, .790), (-1.67, .814), (-1.5, .827), (-1.3, .838), (-1.03, .8475), (-.6, .8625), (-.18, .872), (0, .874), (.4, .870), (.88, .859), (1.02, .853), (1.36, .842), (1.69, .821), (1.9, .797), (2.03, .7795), (2.048, .777), (2.08, .768))
REST_X = Curve((-2.25, .660), (-2.15, .678), (-2.015, .693), (-1.88, .709), (-1.74, .7245), (-1.6, .7355), (-1.4, .750), (-1.2, .762), (-.9, .780), (-.2, .805), (.3, .8065), (.7, .8065), (.9, .803), (1.0, .7955), (1.08, .793), (1.22, .791), (1.31, .788), (1.40, .783), (1.49, .777), (1.58, .770), (1.68, .759), (1.77, .748), (1.855, .736), (1.94, .721), (2.04, .704), (2.10, .693))
REST_Z = Curve((-2.25, .862), (-2.15, .870), (-2.015, .878), (-1.88, .883), (-1.74, .886), (-1.6, .890), (-1.2, .893), (-.2, .8995), (.3, .897), (.6, .896), (.8, .903), (.9, .914), (.95, .919), (1.04, .917), (1.13, .912), (1.22, .905), (1.31, .896), (1.40, .887), (1.49, .877), (1.58, .866), (1.68, .854), (1.77, .841), (1.855, .827), (1.94, .810), (2.04, .789), (2.10, .775))
# A narrow bevel lies above the flank all along the car: its lower edge. And the joint between bonnet and wing, from where a steep strip leads up to the fold.
BEVEL_Z = Curve((-2.25, .834), (-2.15, .842), (-2.015, .849), (-1.88, .8535), (-1.6, .860), (-1.2, .8625), (-.2, .864), (.3, .862), (.6, .857), (.8, .849), (.95, .8435), (1.04, .8355), (1.13, .829), (1.22, .825), (1.32, .821), (1.41, .816), (1.50, .810), (1.59, .802), (1.69, .791), (1.78, .780), (1.87, .770), (1.96, .7625), (2.03, .7595), (2.06, .758))
JOINT_Z = Curve((.86, .858), (.95, .857), (1.04, .848), (1.13, .842), (1.22, .838), (1.32, .834), (1.41, .829), (1.50, .823), (1.59, .815), (1.69, .804), (1.78, .793), (1.87, .782), (1.96, .772), (2.03, .767), (2.06, .7655))
JOINT_X = Curve((.86, .818), (.95, .813), (1.05, .812), (1.30, .8105), (1.5, .800), (1.7, .781), (1.9, .757), (1.97, .745), (2.01, .735), (2.03, .7285), (2.06, .718))
BEYOND = Curve((.90, .0140), (1.5, .0140), (1.9, .0160), (1.97, .0185), (2.01, .0230), (2.03, .0275))     # how far the bevel reaches out from that joint
BELT_X = Curve((-1.80, .724), (-1.6, .7355), (-1.48, .7430), (-1.37, .7545), (-1.26, .7610), (-1.2, .7645), (-.9, .782), (-.25, .804), (.3, .806), (.8, .807), (1.0, .804))
BOTTOM = Curve((-2.25, .420), (-2.05, .380), (-1.9, .330), (-1.72, .260), (-1.62, .210), (1.63, .210), (1.75, .270), (1.9, .320), (2.2, .360))
EDGE = Curve((-1.75, .900), (-1.60, .900), (-1.589, .902), (-1.537, .943), (-1.481, .994), (-1.425, 1.045), (-1.369, 1.096), (-1.313, 1.147), (-1.258, 1.198), (-1.205, 1.249), (-1.150, 1.300), (-1.12, 1.322), (-1.0, 1.336), (-.5, 1.348), (.30, 1.340), (.9, 1.340))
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
    return smooth(-1.585, -1.640, s)


def ahead(s):
    """0 beside the doors, 1 beside the bonnet."""
    return smooth(.84, 1.00, upper(s))


def edge_at(s):
    """(x, z) of the lower edge of the bevel."""
    y, k = upper(s), ahead(s)
    low_, high_ = WIDTH(true(s)), REST_X(y)
    return Vector(((low_ + (high_ - low_) * .54) * (1 - k) + (JOINT_X(y) + BEYOND(y)) * k, BEVEL_Z(y)))


def side_at(s, z):
    """The flank up to the bevel comes in slowly and then faster; beside the bonnet it is almost flat."""
    e = edge_at(s)
    t = min(max((z - BASE) / (e.y - BASE), 0), 1)
    return WIDTH(true(s)) + (e.x - WIDTH(true(s))) * t ** (2.3 - .8 * ahead(s))


def level_at(z, fine=False):
    """A level line, pressed together where the bevel comes down to the lamps."""
    at_ = lambda s: BASE - .003 + (z - BASE + .003) * min(1, (BEVEL_Z(upper(s)) - .018 - BASE) / (.757 - BASE))
    return Line(at_, lambda s: side_at(s, at_(s)), 1, fine=fine)


def share(q, less=0.0, fine=False, crease=False):
    """The share q of the way from the highest level line up to the bevel."""
    def z(s):
        top_ = BEVEL_Z(upper(s))
        low_ = min(.757, top_ - .018)
        return low_ + (top_ - low_) * q - less * (1 - .5 * ahead(s))
    return Line(z, lambda s: side_at(s, z(s)), 1, crease, fine)


def over(beside, along, fine=False, crease=False):
    """A line above the bevel's edge. beside: its share of the way up to the shoulder beside the doors; along: where it lies beside the bonnet (1 = the joint, 2 = the fold)."""
    def at_(s):
        y, k, e = upper(s), ahead(s), edge_at(s)
        rest, joint = Vector((REST_X(y), REST_Z(y))), Vector((JOINT_X(y), JOINT_Z(y)))
        there = e.lerp(joint, along) if along <= 1 else joint.lerp(rest, along - 1)
        return e.lerp(rest, beside).lerp(there, k)
    return Line(lambda s: at_(s).y, lambda s: at_(s).x, 1, crease, fine)


def belt(s):
    """(x, z) of the foot of the windows' plane. Along bonnet and hatch it only lies a little further in, above the skin."""
    y, k, b = upper(s), wing(s), boot(s)
    z = REST_Z(y) + .007
    return Vector((pane(y, z) * (1 - k - b) + (REST_X(y) - .030) * k + (REST_X(y) - .002) * b, z))


def up(q):
    def z(s):
        return belt(s).y + max(EDGE(upper(s)) - belt(s).y, .05) * q

    def x(s):
        k, b = wing(s), boot(s)
        return pane(upper(s), z(s)) * (1 - k - b) + (belt(s).x - (.10 if k else .01) * q) * (k + b)
    return z, x


INWARDS = Curve((0, .060), (.060, .046), (.137, .037), (.330, .031), (.360, .029), (.400, .014), (.648, .006), (1, 0))


def low(t, n=1, fine=False):
    """The black band: at the share t of the way from the sill up to the paint. It has a step above the sill."""
    return Line(lambda s: BOTTOM(true(s)) * (1 - t) + BAND * t, lambda s: WIDTH(true(s)) - INWARDS(t), n, fine=fine)


LINES = [low(0), low(.060, 1, True), low(.137, 1, True), low(.330), low(.360, 1, True), low(.400), low(.648), Line(BAND, lambda s: WIDTH(true(s)), 1), Line(.576, lambda s: WIDTH(true(s)), 1, True), Line(.597, lambda s: WIDTH(true(s)), 1, True), level_at(.645), level_at(.69, True), level_at(.7385), level_at(.7445, True), level_at(.757),
         share(.45), share(.80, 0, True), share(1, .0050, True), share(1, 0, False, True), over(.14, .5, True), over(.62, 1, False, True), over(.84, 1.5, True), Line(lambda s: REST_Z(upper(s)), lambda s: REST_X(upper(s)), 1, True),
         Line(lambda s: belt(s).y, lambda s: belt(s).x, 2), Line(*up(.40), 2), Line(*up(.75), 1), Line(*up(1), 1), Line(lambda s: up(1)[0](s) + .15, lambda s: up(1)[1](s) - .075, 1)]

SCREEN = Windscreen((.560, .285, 1.325, .080, .018), (.772, .875, .955, .145, -.005), (.795, 1.010, .142), ((.797, .957), (.594, 1.325)), .030, (.022, .045), reach=1.06)


class Bubble:
    """The rear window, its frame and the painted strip beside it: a surface bent around both corners, measured as level curves. At each height it runs from the middle of the car (`MID`) to the
    outer edge of the window's bright line (`FRAME`: height, half width, place along the car), and then straight on to the joint of the hatch (`JOINT`). At its foot it turns the corner later (`LOW`)
    than higher up (`TURN`): there the glass is bent evenly from side to side, as its outline in side photos shows."""
    MID = [(.80, -2.300), (.86, -2.180), (.90, -2.100), (.928, -2.050), (.943, -2.0234), (.994, -1.9181), (1.098, -1.7079), (1.198, -1.4955), (1.270, -1.3266), (1.306, -1.2287), (1.326, -1.1777), (1.350, -1.1146), (1.40, -.9786)]
    FRAME = [(.80, .745, -1.860), (.90, .7240, -1.680), (.926, .7150, -1.632), (.935, .7125, -1.617), (.977, .6985, -1.557), (1.021, .6820, -1.500), (1.065, .6655, -1.4535), (1.109, .6475, -1.4085), (1.153, .6275, -1.3625), (1.197, .6065, -1.3150), (1.241, .5825, -1.2635), (1.285, .5500, -1.2120), (1.32, .522, -1.172), (1.35, .490, -1.125), (1.40, .43, -1.03)]
    JOINT = [(.80, .757, -1.740), (.870, .7400, -1.625), (.895, .7350, -1.589), (.943, .7235, -1.537), (.994, .7065, -1.481), (1.045, .6885, -1.425), (1.096, .6695, -1.369), (1.147, .6465, -1.313), (1.198, .6200, -1.258), (1.249, .5910, -1.205), (1.300, .5580, -1.152), (1.32, .543, -1.130), (1.35, .52, -1.09), (1.40, .48, -1.01)]
    TURN = [(0, 0), (.10, .001), (.20, .004), (.42, .045), (.55, .131), (.65, .268), (.73, .418), (.79, .553), (.84, .672), (.88, .766), (.92, .852), (.96, .931), (1, 1)]
    LOW = [(0, 0), (.50, .004), (.74, .080), (.846, .175), (.916, .365), (.9636, .600), (.985, .790), (1, 1)]

    def __init__(self):
        mid, turn, low_ = Curve(*self.MID), Curve(*self.TURN), Curve(*self.LOW)
        frame, joint = ([Curve(*((p[0], p[k]) for p in way)) for k in (1, 2)] for way in (self.FRAME, self.JOINT))
        zs, self.zs = np.linspace(.80, 1.40, 241), (.80, 1.40)
        self.a, self.y = np.linspace(0, .84, 211), np.linspace(-2.32, -.80, 381)
        rows = []
        for z in zs:
            a, y, b, w, m, k = frame[0](z), frame[1](z), joint[0](z), joint[1](z), mid(z), smooth(.926, 1.060, z)
            out = self.a[self.a > a]
            rows.append([*(m + (y - m) * (turn(x / a) * k + low_(x / a) * (1 - k)) for x in self.a[self.a <= a]), *(y + (w - y) * min((x - a) / (b - a), 1) for x in out)])
        rows = np.maximum.accumulate(np.array(rows), 0)
        self.table = np.array([np.interp(self.y, rows[:, i], zs) for i in range(len(self.a))])

    def __call__(self, a, y):
        i, j = min(a / .84 * 210, 209.999), min(max((y + 2.32) / 1.52 * 380, 0), 379.999)
        p, q = int(i), int(j)
        i, j, t = i - p, j - q, self.table
        return float((t[p, q] * (1 - j) + t[p, q + 1] * j) * (1 - i) + (t[p + 1, q] * (1 - j) + t[p + 1, q + 1] * j) * i)

    def meet(self, roof, edge, reach=.16):
        """Moves the glass up or down near its upper edge, so that it meets the roof right there and not some centimetres before or behind: both are almost level, and 1 mm of height is 5 mm along the car."""
        edge = Curve(*edge)
        for i, a in enumerate(self.a):
            y = edge(a)
            off = min(roof(a, y) - self(a, y), 0 if a > .50 else 1)
            self.table[i] += off * np.array([smooth(y - reach, y, v) for v in self.y]) * (1 - smooth(.54, .58, a))


def roof_at(a, s):
    """The roof. Behind the doors its edge is rounder."""
    return ROOF(s) - CROWN(s) * a * a - .022 * (min(a, .60) / .554) ** 10 * smooth(-.92, -1.10, s)


# The outer edge of the rear window's bright line, seen from above: from the middle of its upper edge, which runs straight across the car, around the corner and down to the foot.
AROUND = [(0, -1.1840), (.1775, -1.1840), (.3190, -1.1840), (.4253, -1.1842), (.4605, -1.1850), (.4950, -1.1885), (.5265, -1.1970), (.5515, -1.2125), (.5695, -1.2350)] + [(x, y) for z, x, y in Bubble.FRAME[10:2:-1]] + [(.7147, -1.6315)]
REAR_PANE = Bubble()
REAR_PANE.meet(roof_at, AROUND[:10])


def tail_lip(a, s):
    """The lip along the rear edge: from a crease on it stays almost level while the metal before it falls. It ends in a slanted face, a triangle with its tip 12 cm ahead of the edge."""
    long_ = .072 + .046 * smooth(.25, .64, a)
    return .0205 * min(max((REAR + long_ - s) / long_, 0), 1) ** 1.15 * (1 - min(max((a - .622) / .036, 0), 1))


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
            h = ridge + (rest - ridge) * (t + .05 * t * (1 - t)) if t < 1 else rest - (t - 1) * .10
        # The front edge is level from lamp to lamp and rises a little at its corners.
        edge = mid + (rest - mid) * (a / wide) ** 3
        # The crease is a narrow facet: the field outside lies a little lower.
        step = STEP * min(max((a - r) / .0100 + .5, 0), 1) * (1 - smooth(.55, 1, (a - r) / (wide - r))) * smooth(FRONT, FRONT - .06, s)
        return h * (1 - nose) + edge * nose - step
    roof = roof_at(a, s)
    if s < -.95:
        y = s + aft(s) * BOW_TAIL(a)
        glass, rest = REAR_PANE(a, y), Vector((REST_X(upper(s)), REST_Z(upper(s))))
        # From the foot of the window a strip falls steeply to the joint on the shoulder; behind the window the metal is almost flat.
        foot, k = FOOT(y), smooth(-1.98, -2.10, s)
        t = min(max((a - foot) / max(rest.x - foot, .004), 0), 1)
        lid = BOOT(s) + (rest.y - BOOT(s)) * t ** (1 + k) + tail_lip(a, s)
        return highest(-highest(-roof, -glass, .010), lid, .004)
    return roof


def front_at(a, z):
    """Where the front end lies at the half width a and the height z."""
    bow = lambda w: FRONT - BOW_TOP(a) - LEAN_F(w)
    if z >= .7885:
        return LIP_TOP(a) - LEAN_F(z) + LEAN_F(.7885)
    if z < .5200:
        return bow(z)
    steps = ((.5200, bow(.5200)), (.5450, LAMP_FOOT(a) - .0190), (.6050, LAMP_FOOT(a)), (.7500, LAMP_TOP(a)), (.7570, LIP_FOOT(a)), (.7885, LIP_TOP(a)))
    for (z0, y0), (z1, y1) in zip(steps, steps[1:]):
        if z <= z1:
            return y0 + (y1 - y0) * (z - z0) / (z1 - z0)


def corner(s):
    front, back = smooth(.86, 1.05, s), smooth(-1.05, -1.20, s)
    side = 1 - max(front, back)
    less = .0085 * front + .008 * back - .005 * smooth(-1.88, -2.04, s)
    return .012 + .006 * side - less, .012 - .002 * side - less


def warp(x, y, z):
    a = abs(x)
    k = smooth(.7385, .7445, z)
    return x, y - forward(y) * BOW_TOP(a) - smooth(1.78, FRONT, y) * (FRONT - BOW_TOP(a) - front_at(a, z)) + aft(y) * (BOW_TAIL(a) * k + BOW_LOW(a) * (1 - k)) + smooth(REAR + .20, REAR, y) * LEAN_B(z), z


def across(s):
    """Columns of the top from the edge to the middle: close together where the rear window turns, or beside the crease of the bonnet."""
    if s < -1.5:
        return [0, .012, .030, .050, .072, .10, .13, .165, .205, .26, .32, .40, .49, .59, .72, .86, 1]
    if s < 1.0:
        return [0, .025, .05, .075, .10, .125, .15, .18, .21, .26, .32, .40, .49, .59, .72, .86, 1]
    x = COACH.flank(s)
    half = x(COACH.edge(s, x)) - corner(s)[0]
    c = min(max(1 - CREASE_X(s - forward(s) * BOW_TOP(.415)) / half, .30), .60)
    e = .0050 / half
    return [0, .012, .035, .075, .13, .20, .28, c - .06, c - e - .012, c - e, c + e, c + e + .012, c + .06, c + .14, c + .26, c + (1 - c) * .68, 1]


arc = 1 - np.sin(np.linspace(0, math.pi / 2, 9))
STATIONS = [*(REAR + .07 * arc), -2.1620, -2.1460, -2.1290, *np.linspace(-2.1060, -1.70, 13), *np.linspace(-1.68, -1.00, 35), *np.linspace(-.94, .06, 11), *np.linspace(.12, 1.25, 22), *np.linspace(1.30, 2.06, 14), *(FRONT - .125 * (1 - np.sin(np.linspace(0, math.pi / 2, 12))))]
COACH = Coach(STATIONS, LINES, top, corner, across, warp, .0035, .0035, screen=SCREEN)
COACH.valley = "level"
COACH.drape = 3
COACH.cols = {None: ([.20, .42, .58, .70, .79, .86, .91, .945, .975, 1], [.14, .28, .40, .50, .59, .68, .76, .83, .885, .93, .97, 1]), "far": 0, "tiny": 0}
COACH.few = {"far": [0, .12, .34, .66, 1], "tiny": [0, .12, .30, .58, 1]}

ARCH_F = [(1.012, .205), (1.012, .320), (1.018, .430), (1.030, .500), (1.050, .570), (1.100, .640), (1.200, .695), (1.350, .718), (1.500, .695), (1.600, .645), (1.650, .590), (1.680, .530), (1.710, .470), (1.720, .400), (1.712, .290), (1.700, .205)]
ARCH_B = [(-1.000, .205), (-1.000, .300), (-1.020, .420), (-1.040, .490), (-1.080, .535), (-1.150, .575), (-1.250, .600), (-1.360, .610), (-1.450, .605), (-1.550, .585), (-1.620, .545), (-1.660, .500), (-1.700, .420), (-1.715, .330), (-1.720, .205)]
SWELL_F = [(1.012, .525), (1.022, .590), (1.060, .670), (1.150, .740), (1.250, .775), (1.360, .790), (1.500, .765), (1.600, .710), (1.670, .630), (1.705, .560), (1.715, .530)]     # the outer edge of the pressing over each arch
SWELL_B = [(-1.022, .505), (-1.050, .550), (-1.100, .620), (-1.220, .670), (-1.360, .680), (-1.500, .665), (-1.630, .600), (-1.680, .540), (-1.695, .510)]
FRONT_GLASS = [(.7850, .9170, .006), (.6200, 1.0400, .5), (.4000, 1.1790, .5), (.2350, 1.2745, .035), (.1850, 1.2855, .035), (.0500, 1.2920, .5), (-.2270, 1.2990, .010), (-.1510, .9170, .006)]
REAR_GLASS = [(-.2850, .9170, .006), (-.3150, 1.2990, .008), (-.8600, 1.2810, .008), (-.8700, .9170, .006)]
QUARTER_GLASS = [(-.8900, .9170, .006), (-.8810, 1.2790, .006), (-.8950, 1.2745, .012), (-.9870, 1.1735, .5), (-1.0860, 1.0640, .5), (-1.1640, .9690, .030), (-1.1780, .9450, .020), (-1.1800, .9170, .006)]


def inside(p, t, d, rise=0.0):
    """A place on the glass, d further in than a point of its edge (t: which way the edge runs there), and so far above it."""
    def normal(x, y, e=.010):
        return Vector((-(REAR_PANE(min(abs(x) + e, .84), y) - REAR_PANE(max(abs(x) - e, 0), y)) / (2 * e), -(REAR_PANE(abs(x), y + e) - REAR_PANE(abs(x), y - e)) / (2 * e), 1)).normalized()
    n = normal(p.x, p.y)
    way = n.cross(t).normalized()
    if way.dot(Vector((0, -1.62, 1.10)) - p) < 0:
        way = -way
    n = normal(*(p + way * .012).xy)      # the glass faces that way, not the roof before it
    way = (way - n * way.dot(n)).normalized()
    q = p + way * max(d, 0)
    return Vector((q.x, q.y, min(REAR_PANE(abs(q.x), q.y), p.z + .002))) + way * min(d, 0) + n * rise


def edge_of_glass(fine=.012):
    """The right half of that edge as points in space, each with the way it runs there, close together only where it bends."""
    line = resample(smooth_line([Vector(p) for p in AROUND], 4), fine, False)
    line = [Vector((p[0], p[1], min(top(p[0], p[1]), REAR_PANE(p[0], p[1])))) for p in line]
    line = [line[0]] + [(a + b * 2 + c) / 4 for a, b, c in zip(line, line[1:], line[2:])] + [line[-1]]
    ways = [(line[min(i + 1, len(line) - 1)] - line[max(i - 1, 0)]).normalized() for i in range(len(line))]
    ways[0] = Vector((1, 0, 0))
    keep = [0]
    for i in range(1, len(line)):
        if i == len(line) - 1 or ways[i].dot(ways[keep[-1]]) < .9985 or (line[i] - line[keep[-1]]).length > .10:
            keep.append(i)
    return [(line[i], ways[i]) for i in keep]


BACKLIGHT = [(q.x, q.z, .5) for q in (inside(p, t, .0135) for p, t in edge_of_glass(.03)) if q.z > .955]
BACKLIGHT = mirror_x(BACKLIGHT + [(.6985, .9440, .008), (.6600, .9430, .5), (.6000, .9390, .5), (.5000, .9360, .5), (.3000, .9360, .5), (0, .9370, .5)])


def wider(path, d=.013):
    """The arch cut into the skin is a little larger than the opening: whatever the simplified versions make of its edge stays behind the lip."""
    a, b = min(p[0] for p in path), max(p[0] for p in path)
    c, r, top_ = (a + b) / 2, (b - a) / 2, max(p[1] for p in path)
    return [Vector((c + (p[0] - c) * (r + d) / r, p[1] + d * smooth(.25, top_, p[1]))) for p in path]


CAR = Family(COACH, (wider(ARCH_F), wider(ARCH_B)), [FRONT_GLASS, REAR_GLASS, QUARTER_GLASS], SCREEN.outline(), BACKLIGHT, (-1.800, .860, .225, (-.900, .620)), .44, None, (.012, .024, .024), (None, .0095, None), .008, .05, lips=(None, None), rubber=(TIRE, TIRE), under=-.95, even=4)


def raised(*objs):
    """Lifts what is finished to the height at which it stands on its wheels."""
    for o in objs:
        o.data.transform(o.matrix_world.inverted() @ Matrix.Translation((0, 0, RIDE)) @ o.matrix_world)
    return objs


FACE = Way([(0, FRONT), (.15, 2.211), (.30, 2.198), (.394, 2.183), (.45, 2.170), (.58, 2.118), (.68, 2.068), (.72, 2.044), (.745, 2.028), (.760, 2.014), (.769, 1.998), (.775, 1.978), (.781, 1.945)], 1, lambda z: .307 * (z - .750))
TAILWAY = Way([(x, REAR + BOW_LOW(x)) for x in (0, .20, .34, .50, .60, .66, .70, .72, .74, .752)] + [(.7600, -2.082), (.7660, -2.050), (.7730, -2.000)], -1, LEAN_B)
PULLS = ((-.1640, .0030), (-1.1450, -.9780))     # the two handles, along the car


# The glass of a lamp, seen from the front: its upper and its lower edge, its inner and outer end (at the foot, at the top), and what parts the main beam from the corner.
GLASS_TOP = Curve((.3965, .7475), (.55, .7490), (.66, .7510), (.7395, .7585))
GLASS_FOOT = Curve((.387, .6045), (.664, .6065), (.7655, .6080))
GLASS_IN, GLASS_OUT, PARTED = (.3870, .3965), (.7655, .7395), (.6640, .6600)


def lens(x, z, d=0.0):
    """A place on the lamps' glass, d in front of it: it lies flush in the front end."""
    def y(a, w):
        return LAMP_TOP(a) + (LAMP_FOOT(a) - LAMP_TOP(a)) * (.7500 - w) / .1450
    a, e = abs(x), .004
    n = Vector(((y(a - e, z) - y(a + e, z)) / (2 * e), 1, (y(a, z - e) - y(a, z + e)) / (2 * e))).normalized()
    p = Vector((a, y(a, z), z)) + n * d
    return Vector((math.copysign(p.x, x), p.y, p.z))


def field(left, right, low_, high_, r, n=12):
    """An outline on the glass between two lines (half width at the foot, at the top), drawn in from its lower and upper edge."""
    a, b = Vector((left[0], GLASS_FOOT(left[0]) + low_)), Vector((right[0], GLASS_FOOT(right[0]) + low_))
    c, d = Vector((right[1], GLASS_TOP(right[1]) - high_)), Vector((left[1], GLASS_TOP(left[1]) - high_))
    run_ = lambda x0, x1, line, e: [Vector((x, line(x) + e)) for x in np.linspace(x0, x1, n + 1)[1:-1] if min(abs(x - x0), abs(x - x1)) > r * 1.2]
    return bend(d, a, b, r, 3) + run_(a.x, b.x, GLASS_FOOT, low_) + bend(a, b, c, r, 3) + bend(b, c, d, r, 3) + run_(c.x, d.x, GLASS_TOP, -high_) + bend(c, d, a, r, 3)


def mouth():
    """The opening for lamps, slats and grille below the lip of the bonnet. Outside it ends right beside the lamps' glass: what is left there is the bevel at the front of the wing."""
    right = [Vector(p) for p in ((.15, .7505), (.30, .7505), (.45, .7512), (.58, .7528), (.67, .7550), (.7425, .7612), (.7685, .6055), (.60, .6012), (.20, .6000))]
    return [Vector((0, .7505))] + right + [Vector((0, .6000))] + [Vector((-p.x, p.y)) for p in reversed(right)]


SHELF = .9250     # the height of the panel over the boot, as high as the foot of the rear window


def below_glass(d, wide=False):
    """The space below the rear window, seen from above: d inwards from the edge of the glass, and in front as far as the bench. wide: there it reaches from wall to wall."""
    def foot(x, z):
        low_, high_ = -2.20, -1.30
        for _ in range(30):
            y = (low_ + high_) / 2
            low_, high_ = (y, high_) if REAR_PANE(x, y) < z else (low_, y)
        return x, y + d
    if wide:
        half = [(.7150, -1.2550), (.7080, -1.5400), (.7000, -1.7000)]
    else:
        half = [(q.x, q.y) for q in (inside(p, t, d) for p, t in edge_of_glass(.03)) if -1.630 < q.y < -1.270]
        half.insert(0, (half[0][0] - .012, -1.2550))
    half += [foot(x - d * k, z) for x, z, k in ((.6900, .9440, .6), (.6600, .9430, .5), (.6000, .9390, .4), (.5000, .9360, .2), (.3000, .9360, 0), (.1000, .9365, 0))]
    return half + [(-x, y) for x, y in half[::-1]]


def shell(parts, panes):
    def more(skin):
        cups = [pocket(skin, SIDE_R, rounded([(a - .007, .7170), (b + .007, .7170), (b + .007, .8060), (a - .007, .8060)], .016, 3), .020, PAINT, .04, draft=.012, lift=.004) for a, b in PULLS]
        # Without the last one the body stood solid beside and behind the panel over the boot, with the ragged edges of two cuts that one saw through the rear window.
        return [pocket(skin, FROM_FRONT, mouth(), .090, TIRE, .05, lift=.03)] + both(cups) + [prism(below_glass(.045), "z", SHELF - .012, 1.090, CABIN)]
    panel = SCREEN.scuttle(.735)
    dark = [(TIRE, lambda c, n, z: c.z < .603 and (c.y > 1.90 and n.y > .5 and abs(c.x) < .766 or c.y < -2.128 and c.z < .598)), (TRIM, lambda c, n, z: False), (SATIN, lambda c, n, z: c.z < BAND or panel(c, n, z))]     # TRIM for no face at all: without its place in the list the cuts give a fifth of the cabin's walls that material
    skin = CAR.shell(parts, panes, more, dark)
    for o in parts:      # The bright line of the windscreen: as a mirror it showed the blue of the sky. It runs up both pillars and across the top, not along the foot.
        if mat(CHROME) in list(o.data.materials):
            o.data.materials[list(o.data.materials).index(mat(CHROME))] = mat(RIM)
            bm = bmesh.new()
            bm.from_mesh(o.data)
            bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.calc_center_median().y > 0 and f.calc_center_median().z < .985 and abs(f.calc_center_median().x) < .672], context="FACES")
            bm.to_mesh(o.data)
            bm.free()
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
BRIGHT = [(.8620, .8590), (.8520, .8790), (.8330, .9080), (.8000, .9390), (.7000, 1.0180), (.5790, 1.1040), (.4520, 1.1850), (.3600, 1.2450), (.3200, 1.2690), (.2900, 1.2845), (.2600, 1.2975), (.2280, 1.3085), (.1910, 1.3165), (.1390, 1.3228), (.0880, 1.3262), (-.0150, 1.3303), (-.1200, 1.3325),
          (-.3000, 1.3340), (-.5000, 1.3308), (-.7250, 1.3250), (-.7900, 1.3226), (-.8500, 1.3192), (-.8780, 1.3160), (-.8960, 1.3110), (-.9110, 1.3035), (-.9270, 1.2920), (-.9515, 1.2690), (-1.0005, 1.2155), (-1.0505, 1.1618), (-1.0995, 1.1070), (-1.1485, 1.0490), (-1.1870, 1.0025),
          (-1.2020, .9820), (-1.2105, .9660), (-1.2150, .9450), (-1.2170, .9070)]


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
    # Behind the door: the small panel with the name, and the seam along the shoulder.
    out += [joint_(skin, SIDE_R, [(-1.5150, .9615), (-1.2290, .9615)], .0042, TIRE, .0026), joint_(skin, SIDE_R, [(-1.5950, .8915), (-1.2250, .8945)], .0046, TIRE, .0026)]
    # The joint between bonnet and wing, which runs below the fold down to the lamps, and the small panel before the screen's pillar.
    out.append(laid(skin, SIDE_R, [Vector((y, JOINT_Z(y))) for y in (*np.linspace(.8600, 1.96, 19), 2.0000, 2.0300)], .0056, TIRE, .0028, step=.03))
    out.append(joint_(skin, SIDE_R, [(.9700, .9180), (.9900, .8940), (1.0200, .8530)], .0050, TIRE, .0028))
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
    return [o for frame in (SIDE_R, SIDE_L) for o in injection(badges.spot(skin, frame, (-1.3470, .9275)))]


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

def intake(skin):
    """The fine slats in the black panel below the windscreen, between the folds of the bonnet."""
    vs, fs = [], []
    for x in np.linspace(-.4500, .4500, 51):
        foot, joint = SCREEN.between(0, x)[1], SCREEN.between(1, x)[1]
        for t in (.50, .72, .94):
            at_, nor, _ = FROM_TOP.shoot(skin, (x, foot + (joint - foot) * t))
            vs += [at_ + nor * .0030 + Vector((s * .0035, 0, 0)) for s in (-1, 1)]
        n = len(vs)
        fs += [(n - 6, n - 5, n - 3, n - 4), (n - 4, n - 3, n - 1, n - 2)]
    return mesh([tuple(v) for v in vs], fs, [TRIM] * len(fs))


def lid(skin, screen):
    """The bonnet's rear edge, the slats before it, the wipers, the nozzles and the aerial."""
    out = [badges.marked(1)(gap)(skin, [SCREEN.between(1, x) for x in np.linspace(-.7900, .7900, 31)], .0055), badges.marked(2)(intake)(skin), patch("foot", skin, FROM_TOP, SCREEN.band(-.04, .09, -.6900, .6900, 40), SATIN, .0022, .035)]     # the last one: the rubber goes over into the black panel without a line of paint
    for s in SIDES:      # the even ends of the panel: the faces of the body under it end in steps
        out.append(patch("end", skin, FROM_TOP, [SCREEN.between(k, s * x) for k, x in ((.04, .6400), (.04, .7240), (.30, .7480), (.60, .7640), (1.0, .7780), (1.0, .6400), (.50, .6400))], SATIN, .0020, .035))
    for x in (-.3000, .3000):
        at_, nor, _ = FROM_TOP.shoot(skin, (x, 1.1750))
        out.append(box(at_ + nor * .004, (.0260, .0180, .0090), TRIM, .003, 1))
    # Both pivots stand at the left end of their blades, one in the middle of the car and one at the driver's corner, so that arms and blades lie flat along the foot of the glass.
    for how in (((.0200, 1.0800), .4300, (.7000, .9880), (.1900, .9800)), ((-.6600, .9700), -.2300, (.0300, .9950), (-.4700, .9800))):
        out += swab(skin, screen, *how)
    return [o for o in out if o] + aerial(skin)


LID = [(0, -1.1290), (.1070, -1.1280), (.1780, -1.1256), (.2490, -1.1222), (.3190, -1.1183), (.3560, -1.1163), (.3920, -1.1147), (.4280, -1.1140), (.4630, -1.1150), (.4975, -1.1195), (.5295, -1.1293), (.5558, -1.1458)]     # its joint across the roof, seen from above
LID = [(x, y, roof_at(x, y)) for x, y in LID] + [(.5722, -1.1636, 1.2753), (.5856, -1.1914, 1.2558), (.5980, -1.2182, 1.2349), (.6099, -1.2431, 1.2125)] + [(x, y, z - .0015) for z, x, y in Bubble.JOINT[7:1:-1]]     # and on down the pillar


class Along:
    """A drawing board for a line that runs over the edge of the roof and down the side: (distance along it, 0) is shot from outside towards the middle of the car."""
    def __init__(self, line):
        self.line, self.d = line, Vector((0, 0, -1))
        self.at = np.concatenate([[0], np.cumsum([(b - a).length for a, b in zip(line, line[1:])])])

    def shoot(self, skin, p):
        q = Vector([float(np.interp(p[0], self.at, [v[k] for v in self.line])) for k in range(3)])
        way = (Vector((0, q.y, .75)) - q).normalized()
        return skin.hit(q - way * .20, way)


def hatch(skin):
    """Its joint across the roof and along both shoulders, down to the lamps, and the bright frame of its window."""
    line = smooth_line([Vector(p) for p in LID], 3)
    board = Along([Vector((-p.x, p.y, p.z)) for p in reversed(line[1:])] + line)
    out = [badges.marked(1)(gap)(skin, [Vector((0, 0)), Vector((board.at[-1], 0))], .0050, board)]
    shoulder = [Vector((REST_X(y) - .0035, y)) for y in np.linspace(-1.5980, -2.1500, 12)]
    out += both([gap(skin, shoulder + [Vector((.6700, -2.1780))], .0052), badges.marked(1)(laid)(skin, FROM_BACK, [(.6620, .8620), (.6610, .8300), (.6550, .7480)], .0052, TIRE, .0026)])
    # The bright line round the rubber of the window, in one piece up both sides and across the top. It lies on the glass's side of the edge where the roof ends, and meets the one along the foot in a sharp corner.
    half = [[inside(p, t, d, h) for d, h in ((-.0030, -.0060), (-.0022, .0036), (.0040, .0058), (.0102, .0044), (.0110, -.0040))] for p, t in edge_of_glass()]
    frame_ = sheet([[Vector((-p.x, p.y, p.z)) for p in row] for row in reversed(half[1:])] + half, RIM, (0, .5, -1))
    finish(frame_, 40)
    out.append(frame_)
    foot = [Vector((y, .9262 + .0062 * smooth(-1.99, -1.90, y))) for y in np.linspace(-1.9950, -1.6220, 24)]
    out += both([laid(skin, SIDE_R, foot, .0130, RIM, .0056, False, .012, .0014, .0001)])
    out.append(laid(skin, FROM_BACK, [Vector((x, .9292 - .0014 * smooth(.40, .59, abs(x)))) for x in np.linspace(-.5950, .5950, 41)], .0120, RIM, .0056, False, .012, .0014, .0001))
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


def headlamps(panes):
    """One pane of glass from the slats to the wing, flush with the bonnet's lip. What lies behind it: a pale border all around, the fluted bowl of the main beam with the long low window of its bulb,
    a thin pale wall, and the corner with its pattern of small cells."""
    out = []
    frame = field(GLASS_IN, GLASS_OUT, 0, 0, .0100, 16)
    edge = [Vector(p) for p in badges.grown(frame, -.0095)]
    rows = [[lens(*a, -.0200), lens(*a, -.0022), lens(*a.lerp(b, .22), .0004), lens(*a.lerp(b, .80), .0002), lens(*b, -.0022)] for a, b in zip(frame + frame[:1], edge + edge[:1])]
    border = badges.marked(1)(sheet)(rows, PRESSED, (0, -1, 0))
    finish(border, 30)
    # The wall between the two, with a dark line down its middle.
    way = lambda v, e: Vector((PARTED[0] + (PARTED[1] - PARTED[0]) * v + e, 0))
    high = lambda v, e: lens(way(v, e).x, GLASS_FOOT(.664) + .004 + (GLASS_TOP(.66) - GLASS_FOOT(.664) - .008) * v, -.0022 if abs(e) > .0060 else .0002)
    wall = dimmed(badges.marked(1)(sheet)([[high(v, e) for e in (-.0075, -.0055, .0045, .0065)] for v in np.linspace(0, 1, 6)], PRESSED, (0, -1, 0)), .55)
    finish(wall, 30)
    out += [border, wall, sheet([[high(v, e) + Vector((0, .0010, 0)) for e in (-.0018, .0002)] for v in np.linspace(.02, .98, 6)], TRIM, (0, -1, 0))]
    # The main beam.
    left, right = tuple(x + .0092 for x in GLASS_IN), tuple(x - .0070 for x in PARTED)
    main = field(left, right, .0092, .0092, .0060, 10)
    bulb = Vector((.5350, .6700))
    out += reflector(lens, main, bulb, (.150, .088))
    place = lambda t, v: Vector((left[0] + (right[0] - left[0]) * t, GLASS_FOOT(left[0] + (right[0] - left[0]) * t) + .0100)).lerp(Vector((left[1] + (right[1] - left[1]) * t, GLASS_TOP(left[1] + (right[1] - left[1]) * t) - .0100)), v)
    for t in np.linspace(.03, .97, 32):
        lean = .030 * math.sin((t - .5) * math.pi)
        out.append(hair(lens, [place(t + lean * (v - .5), v) for v in (.02, .5, .98)], .0015))
    for v, a, b, w in ((.075, .01, .99, .0022), (.24, .04, .40, .0014), (.27, .60, .96, .0014)):
        out.append(hair(lens, [place(t, v) for t in np.linspace(a, b, 6)], w))
    for v in (.10, .23, .36):      # the maker's marks in the middle
        out.append(hair(lens, [place(.47, v), place(.53, v)], .0090))
    # The corner.
    left, right = tuple(x + .0060 for x in PARTED), tuple(x - .0090 for x in GLASS_OUT)
    place_ = lambda t, v: Vector((left[0] + (right[0] - left[0]) * t, GLASS_FOOT(left[0] + (right[0] - left[0]) * t) + .0080)).lerp(Vector((left[1] + (right[1] - left[1]) * t, GLASS_TOP(left[1] + (right[1] - left[1]) * t) - .0080)), v)
    cells = dimmed(sheet([[lens(*place_(t, v), -.0026) for v in np.linspace(0, 1, 5)] for t in np.linspace(0, 1, 6)], PRESSED, (-.4, -.9, 0)), .42)
    finish(cells, 35)
    out.append(cells)
    at = lambda x, z, d: lens(x, z, d)
    out += [hair(at, [place_(t, v) for t in (.01, .34, .67, .99)], .0017) for v in np.linspace(.04, .96, 17)]
    out += [hair(at, [place_(t, v) for v in (.01, .34, .67, .99)], .0017) for t in np.linspace(.05, .95, 10)]
    # The glass itself.
    ts, vs = (0, .012, .03, .10, .20, .32, .44, .56, .68, .76, .84, .91, .96, .985, 1), (0, .025, .07, .25, .5, .75, .93, .975, 1)
    along = lambda t, v: Vector((GLASS_IN[0] + (GLASS_OUT[0] - GLASS_IN[0]) * t, GLASS_FOOT(GLASS_IN[0] + (GLASS_OUT[0] - GLASS_IN[0]) * t))).lerp(Vector((GLASS_IN[1] + (GLASS_OUT[1] - GLASS_IN[1]) * t, GLASS_TOP(GLASS_IN[1] + (GLASS_OUT[1] - GLASS_IN[1]) * t))), v)
    rise = lambda k: float(np.interp(min(k, 1 - k), (0, .025, .07), (-.0050, .0005, .0030)))
    pane = badges.marked(7)(sheet)([[lens(*along(t, v), min(rise(v), rise(min(t, 1 - t) * 2.2)) + .0022 * (1 - (2 * v - 1) ** 2)) for v in vs] for t in ts], GLASS, (0, -1, 0))
    finish(pane, 50)
    panes += both([pane])
    return out


def grille(parts):
    """Two painted slats below the lip, and under them five dark bars with bright edges."""
    end = lambda z: .3885 - (.7450 - z) * .066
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
    parts += rear_wiper(skin)
    return parts


def rear_wiper(skin):
    """Its pivot stands on the metal left of the middle; a long arm with a bend reaches to the blade, which lies low on the right half of the glass."""
    def on_glass(x, y, d):
        e = .010
        n = Vector((-(REAR_PANE(abs(x + e), y) - REAR_PANE(abs(x - e), y)) / (2 * e), -(REAR_PANE(abs(x), y + e) - REAR_PANE(abs(x), y - e)) / (2 * e), 1)).normalized()
        return Vector((x, y, REAR_PANE(abs(x), y))) + n * d, n
    at_, up, _ = FROM_TOP.shoot(skin, (-.3400, -2.0840))
    out = [turned([(-.004, .0190), (.003, .0185), (.007, .0140), (.034, .0130), (.039, .0100), (.040, 0)], 12, TIRE, at_, up)]
    elbow, joint = on_glass(-.1220, -2.0100, .024), on_glass(.2450, -1.9760, .034)
    start, rows = at_ + up * .031, []
    for c, n, wide, thick in ((start + Vector((-.014, -.005, 0)), up, .0110, .0075), (start, up, .0120, .0085), (start.lerp(elbow[0], .50), up, .0115, .0075), (start.lerp(elbow[0], .62), up, .0065, .0050), (*elbow, .0055, .0040), (*joint, .0050, .0040)):
        way = (elbow[0] - start).normalized() if len(rows) < 4 else (joint[0] - elbow[0]).normalized()
        side = n.cross(way).normalized()
        rows.append([c + side * u * wide + n * v * thick for u, v in ((-1, -.6), (-1, .6), (-.6, 1), (.6, 1), (1, .6), (1, -.6))])
    out.append(sheet(rows, TIRE, -up))
    blade = [(x, -1.9860 + (x + .0150) * .046) for x in np.linspace(-.0150, .5050, 9)]
    bow = [.0110, .0200, .0260, .0300, .0310, .0300, .0260, .0200, .0110]
    return out + [tube([on_glass(x, y, .0060)[0] for x, y in blade], .0045, TIRE, 5), tube([on_glass(x, y, d)[0] for (x, y), d in zip(blade, bow)], .0055, TIRE, 5)]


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
    return float(np.interp(abs(y), (1.69, 1.988, 2.030, 2.040, 2.056), (.5265, .5480, .5505, .5640, .6020))) if front else float(np.interp(abs(y), (1.675, 1.99, 2.050, 2.073, 2.098), (.5010, .5190, .5225, .5430, .5760)))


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
    """Three broad pads one above the other, around both corners, where they end in a slant. In front they leave the middle to the number plate."""
    way = Way([(x, y) for x, y in reversed(BEAM_F if front else BEAM_B)], 1 if front else -1)
    a, end = way.of_x(.2560) if front else 0, (lambda z: way.of_y(2.0650 + .43 * (z - .4860))) if front else (lambda z: way.of_y(-2.1020 - .31 * (z - .4445)))
    b = end(.5655 if front else .5235)
    levels = ((.5375, .5655), (.5060, .5345), (.4745, .5030)) if front else ((.4980, .5235), (.4710, .4965), (.4445, .4695))
    look, out = (0, -1, 0) if front else (0, 1, 0), []

    def pad(us, z0, z1):
        at_ = lambda u, z: u(z) if callable(u) else u
        rows = [[way(at_(u, z0 + e if e >= 0 else z1 + e), z0 + e if e >= 0 else z1 + e, d * k) for e, d in ((0, -.014), (0, -.0030), (.0030, .0004), (-.0030, .0004), (-.00001, -.0030), (-.00001, -.014))] for u, k in us]
        o = sheet(rows, SATIN, look)
        finish(o, 30)
        return o
    turn = [u for u in way.along if a + .02 < u < b - .02]
    fine = sorted({*turn, *[(p + q) / 2 for p, q in zip(turn, turn[1:]) if q - p > .04]})
    half = [(a, 1), *[(u, 1) for u in fine], (lambda z: end(z) - .004, 1), (end, 1)]
    for z0, z1 in levels:
        if front:
            out += both([pad(half, z0, z1)])
        else:
            whole = [((lambda z, u=u: -u(z)) if callable(u) else -u, k) for u, k in reversed(half[1:])] + half
            mid = lambda u: u(.50) if callable(u) else u
            c = way.of_x(.4450)
            for lo, hi in ((-9, -c - .002), (-c + .002, c - .002), (c + .002, 9)):
                us = [(u, k) for u, k in whole if lo < mid(u) < hi]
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
    cabin(parts, SEAT_AT, [math.pi / 2 + a for a in (-1.20, 1.20, math.pi - .55, math.pi + .55)], .470, .920, .700, rear=-.92, pleats=6, bench=-.04)
    parts.append(prism(below_glass(.040, True), "z", SHELF - .010, SHELF, CABIN))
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
    stations = [REAR, -2.19, -2.05, -1.64, -1.45, -1.184, -1.0, .10, 1.05, 1.60, FRONT] if far else [REAR, -2.18, -1.64, -1.19, -1.0, .10, 1.05, 1.70, FRONT]
    parts, hull = CAR.light(level, stations)
    blacken(hull, lambda c, n, z: c.z < BAND, SATIN)
    parts.append(decal(hull, FROM_FRONT, [(-.392, .602), (.392, .602), (.394, .676), (-.394, .676)], TIRE, .008))
    parts.append(decal(hull, FROM_BACK, box_of(-.338, .338, .575, .736), TRIM, .008))
    right = [decal(hull, FROM_FRONT, [(.389, .605), (.752, .608), (.728, .754), (.397, .747)], LAMP, .010), decal(hull, FROM_BACK, box_of(.343, .735, .642, .735), TAIL, .010), decal(hull, FROM_BACK, box_of(.484, .735, .576, .640), AMBER, .010), decal(hull, FROM_BACK, box_of(.343, .482, .576, .640), PRESSED, .010)]
    if far:
        right += [decal(hull, SIDE_R, [(.830, .894), (.830, .913), (-1.215, .913), (-1.215, .894)], RIM, .012)]
        parts += [decal(hull, FROM_FRONT, box_of(-.385, .385, z - .003, z + .003), RIM, .012) for z in (.622, .658)]
        parts += both([box((.925, .650, .985), (.170, .090, .100), TRIM)])
    parts += both([o for o in right if o])
    parts = [o for o in parts if o] + [bumper(True, level), bumper(False, level), box((0, 2.320, .515), (.52, .012, .108), TRIM), box((0, -2.197, .652), (.52, .012, .108), TRIM)]
    if far:
        parts.append(wrap(plan([(.7990, 1.7150), (.7800, 2.0450), (.6700, 2.1300), (.3000, 2.1860), (0, 2.1960)], 0), [(.3920, .0560), (.3050, 0), (.2850, .0560)], TRIM))
    return list(raised(*parts))


def bright(p):
    """The hollows below the handles are lit by their own walls. And the paint beside the wheel arches and above the bumpers keeps its light: corners of the skin that lie under them drew dark wedges into it."""
    z, a = p.z - RIDE, abs(p.y)
    if abs(p.x) > .80 and .710 < z < .81 and (-.18 < p.y < .02 or -1.16 < p.y < -.96):
        return .62
    if abs(p.x) > .70 and z < .82:
        front = p.y > 0
        if a > (1.735 if front else 1.725):
            if z > rim_of(front, p.y) - .070 and a < (1.99 if front else 2.05):
                return .62
        elif z > BAND + .010:
            middle, half, high = (1.366, .354, .718) if front else (-1.360, .360, .610)
            if math.hypot((p.y - middle) / (half + .018), (z - .25) / (high + .018 - .25)) > 1 and a > (1.00 if front else .98):
                return .62
    return 0


def build():
    parts, panes = [], []
    skin, whole = shell(parts, panes)
    parts += both(sides(skin, whole)) + flap_of_tank(skin) + names(skin) + mirrors(skin) + lid(skin, skin) + hatch(skin)
    parts += both(headlamps(panes))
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
